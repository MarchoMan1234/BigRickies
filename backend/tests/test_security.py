"""Security hardening tests for Big Rickie's admin API.

Covers: brute-force lockout, upload magic-byte validation, builtin id validation,
security headers, CORS preflight, and light regression on core endpoints.

IMPORTANT: These tests intentionally trigger the lockout (per-IP). The suite
clears the `login_attempts` collection at the start and end of each relevant
test to avoid leaving the environment locked.
"""
import io
import os
import uuid
import pytest
import requests
from PIL import Image
from pymongo import MongoClient
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/")
PASSCODE = os.environ.get("ADMIN_PASSCODE", "rickiespressurewashing2026")
MONGO_URL = os.environ["MONGO_URL"]
DB_NAME = os.environ["DB_NAME"]

HDR_OK = {"X-Admin-Passcode": PASSCODE}
HDR_BAD = {"X-Admin-Passcode": "wrong-passcode"}


@pytest.fixture(scope="module")
def mongo_db():
    c = MongoClient(MONGO_URL)
    yield c[DB_NAME]
    c.close()


@pytest.fixture(autouse=True)
def clear_lockout(mongo_db):
    mongo_db.login_attempts.delete_many({})
    yield
    mongo_db.login_attempts.delete_many({})


# ---------- Regression / basic ----------
def test_root_reachable():
    r = requests.get(f"{BASE_URL}/api/")
    assert r.status_code == 200


def test_create_quote_still_works():
    payload = {
        "name": "TEST_Security User", "phone": "0400000000",
        "suburb": "Bendigo", "service": "House wash",
    }
    r = requests.post(f"{BASE_URL}/api/quotes", json=payload)
    assert r.status_code == 201, r.text
    assert r.json()["name"] == payload["name"]


def test_admin_login_success():
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": PASSCODE})
    assert r.status_code == 200
    assert r.json() == {"ok": True}


def test_admin_login_wrong_passcode_401():
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": "nope"})
    assert r.status_code == 401


def test_admin_quotes_wrong_header_401():
    r = requests.get(f"{BASE_URL}/api/admin/quotes", headers=HDR_BAD)
    assert r.status_code == 401


def test_admin_quotes_correct_header_200():
    r = requests.get(f"{BASE_URL}/api/admin/quotes", headers=HDR_OK)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


# ---------- Brute force lockout ----------
def test_lockout_after_5_failed_login_attempts(mongo_db):
    # 5 wrong attempts -> each 401
    for i in range(5):
        r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": f"bad{i}"})
        assert r.status_code == 401, f"attempt {i}: {r.status_code} {r.text}"
    # 6th attempt (even with correct passcode) -> 429
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": PASSCODE})
    assert r.status_code == 429, r.text
    assert "Too many failed attempts" in r.json().get("detail", "")
    # Also verify admin route with wrong header returns 429 during lockout
    r2 = requests.get(f"{BASE_URL}/api/admin/quotes", headers=HDR_BAD)
    assert r2.status_code == 429


def test_successful_login_clears_counter(mongo_db):
    # 3 wrong attempts
    for i in range(3):
        r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": f"x{i}"})
        assert r.status_code == 401
    # Correct login should clear counter
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": PASSCODE})
    assert r.status_code == 200
    # 4 more wrong attempts should still return 401 (not 429)
    for i in range(4):
        r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": f"y{i}"})
        assert r.status_code == 401, f"expected 401 at attempt {i}, got {r.status_code}"
    # 5th wrong attempt -> 401 and triggers lockout
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": "z"})
    assert r.status_code == 401
    # Next attempt -> 429
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": PASSCODE})
    assert r.status_code == 429


def test_lockout_cleared_via_db(mongo_db):
    for i in range(5):
        requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": f"bad{i}"})
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": PASSCODE})
    assert r.status_code == 429
    mongo_db.login_attempts.delete_many({})
    r = requests.post(f"{BASE_URL}/api/admin/login", json={"passcode": PASSCODE})
    assert r.status_code == 200


# ---------- Upload magic-byte validation ----------
def _jpeg_bytes(size=(10, 10)):
    buf = io.BytesIO()
    Image.new("RGB", size, (200, 100, 50)).save(buf, format="JPEG")
    return buf.getvalue()


def _png_bytes(size=(10, 10)):
    buf = io.BytesIO()
    Image.new("RGB", size, (10, 20, 30)).save(buf, format="PNG")
    return buf.getvalue()


def test_upload_text_masquerading_as_jpeg_rejected():
    files = {"file": ("fake.jpg", b"this is plain text, not an image", "image/jpeg")}
    data = {"title": "TEST bad", "sub": "x"}
    r = requests.post(f"{BASE_URL}/api/admin/gallery", headers=HDR_OK, files=files, data=data)
    assert r.status_code == 400, r.text
    assert r.json().get("detail") == "File is not a valid image"


def test_upload_png_bytes_as_jpeg_rejected():
    files = {"file": ("tricky.jpg", _png_bytes(), "image/jpeg")}
    data = {"title": "TEST mismatch", "sub": "x"}
    r = requests.post(f"{BASE_URL}/api/admin/gallery", headers=HDR_OK, files=files, data=data)
    assert r.status_code == 400, r.text
    assert r.json().get("detail") == "File is not a valid image"


def test_upload_valid_jpeg_succeeds_and_delete():
    files = {"file": ("real.jpg", _jpeg_bytes(), "image/jpeg")}
    data = {"title": "TEST_valid_upload", "sub": "TEST sub"}
    r = requests.post(f"{BASE_URL}/api/admin/gallery", headers=HDR_OK, files=files, data=data)
    assert r.status_code == 201, r.text
    photo_id = r.json()["id"]
    # cleanup
    d = requests.delete(f"{BASE_URL}/api/admin/gallery/{photo_id}", headers=HDR_OK)
    assert d.status_code == 204


# ---------- Builtin id validation ----------
def test_patch_builtin_bad_id_422():
    r = requests.patch(
        f"{BASE_URL}/api/admin/gallery/builtin/bad.id$",
        headers=HDR_OK,
        json={"title": "x"},
    )
    assert r.status_code == 422, r.text


def test_patch_builtin_valid_id_restores_rickie():
    r = requests.patch(
        f"{BASE_URL}/api/admin/gallery/builtin/rickie",
        headers=HDR_OK,
        json={"title": "Rickie himself", "sub": "The bloke who turns up to every job"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body.get("title") == "Rickie himself"
    assert body.get("sub") == "The bloke who turns up to every job"


def test_hide_builtin_bad_id_422():
    r = requests.post(
        f"{BASE_URL}/api/admin/gallery/builtin/Invalid_ID/hide",
        headers=HDR_OK,
    )
    assert r.status_code == 422, r.text


# ---------- Security headers ----------
def test_security_headers_on_public_endpoint():
    r = requests.get(f"{BASE_URL}/api/gallery")
    assert r.status_code == 200
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert r.headers.get("Referrer-Policy")
    assert r.headers.get("Strict-Transport-Security")


def test_cache_control_on_admin_endpoint():
    r = requests.get(f"{BASE_URL}/api/admin/quotes", headers=HDR_OK)
    assert r.status_code == 200
    # Ingress may append additional directives; ensure no-store is present.
    assert "no-store" in (r.headers.get("Cache-Control") or "").lower()


def test_cors_preflight_no_credentials_with_wildcard():
    r = requests.options(
        f"{BASE_URL}/api/quotes",
        headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    # Preflight should succeed
    assert r.status_code in (200, 204), r.text
    assert r.headers.get("Access-Control-Allow-Origin") == "*"
    # Credentials must NOT be true when wildcard is used
    assert r.headers.get("Access-Control-Allow-Credentials", "").lower() != "true"

"""Tests for quote submission + async email notification flow."""
import os
import time
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://bendigo-exterior-pro.preview.emergentagent.com").rstrip("/")
ADMIN_PASSCODE = "rickiespressurewashing2026"
HDR = {"X-Admin-Passcode": ADMIN_PASSCODE}


@pytest.fixture
def cleanup_ids():
    ids = []
    yield ids
    for qid in ids:
        try:
            requests.delete(f"{BASE_URL}/api/admin/quotes/{qid}", headers=HDR, timeout=10)
        except Exception:
            pass


def _find_quote(qid):
    r = requests.get(f"{BASE_URL}/api/admin/quotes", headers=HDR, timeout=15)
    assert r.status_code == 200, r.text
    for q in r.json():
        if q["id"] == qid:
            return q
    return None


def test_create_quote_returns_201_fast_and_gets_notified(cleanup_ids):
    payload = {
        "name": "TEST Email Flow",
        "phone": "0400000001",
        "email": "test-noreply@example.com",
        "suburb": "Bendigo",
        "service": "House Washing",
        "property_type": "Residential",
        "message": "TEST automated regression",
    }
    t0 = time.time()
    r = requests.post(f"{BASE_URL}/api/quotes", json=payload, timeout=15)
    elapsed = time.time() - t0
    assert r.status_code == 201, r.text
    assert elapsed < 3.0, f"POST /api/quotes took {elapsed:.2f}s (should be non-blocking)"
    body = r.json()
    assert body["name"] == payload["name"]
    assert body["status"] == "new"
    qid = body["id"]
    cleanup_ids.append(qid)

    # Poll admin list for notified=True (async task)
    notified = None
    for _ in range(15):
        q = _find_quote(qid)
        assert q is not None, "Quote missing from admin list"
        notified = q.get("notified")
        if notified is True:
            break
        time.sleep(1)
    assert notified is True, f"Quote {qid[:8]} was not notified within 15s (notified={notified})"


def test_create_quote_no_email_no_message_still_notifies(cleanup_ids):
    payload = {
        "name": "TEST Minimal",
        "phone": "0400000002",
        "suburb": "Kangaroo Flat",
        "service": "Driveway Cleaning",
    }
    r = requests.post(f"{BASE_URL}/api/quotes", json=payload, timeout=15)
    assert r.status_code == 201, r.text
    qid = r.json()["id"]
    cleanup_ids.append(qid)

    notified = None
    for _ in range(15):
        q = _find_quote(qid)
        assert q is not None
        notified = q.get("notified")
        if notified is True:
            break
        time.sleep(1)
    assert notified is True, f"Minimal quote {qid[:8]} not notified (notified={notified})"


def test_admin_status_change_and_delete(cleanup_ids):
    payload = {"name": "TEST Status", "phone": "0400000003", "suburb": "Bendigo", "service": "House Washing"}
    r = requests.post(f"{BASE_URL}/api/quotes", json=payload, timeout=15)
    assert r.status_code == 201
    qid = r.json()["id"]

    # status change
    r2 = requests.patch(f"{BASE_URL}/api/admin/quotes/{qid}/status", headers=HDR, json={"status": "contacted"}, timeout=10)
    assert r2.status_code == 200, r2.text
    assert r2.json()["status"] == "contacted"

    # delete
    r3 = requests.delete(f"{BASE_URL}/api/admin/quotes/{qid}", headers=HDR, timeout=10)
    assert r3.status_code == 204

    # verify gone
    q = _find_quote(qid)
    assert q is None

    # cleanup no-op if 404
    cleanup_ids.append(qid)

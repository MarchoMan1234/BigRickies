"""Backend API tests for gallery/admin-photo feature."""
import io
import os
import pytest
import requests
from PIL import Image

BASE_URL = os.environ['REACT_APP_BACKEND_URL'].rstrip('/')
API = f"{BASE_URL}/api"
PASSCODE = "rickiespressurewashing2026"
ADMIN_H = {"X-Admin-Passcode": PASSCODE}
BUILTIN_IDS = ["driveway-half", "trailer-close", "surface-clean", "hero-driveway", "trailer", "rickie"]


def _jpeg_bytes(size=(200, 150), color=(200, 80, 40)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="JPEG", quality=80)
    return buf.getvalue()


@pytest.fixture(scope="module", autouse=True)
def cleanup_after():
    yield
    # Ensure hidden builtins is empty and any TEST photos removed
    for bid in BUILTIN_IDS:
        requests.delete(f"{API}/admin/gallery/builtin/{bid}/hide", headers=ADMIN_H)
    r = requests.get(f"{API}/gallery")
    if r.status_code == 200:
        for p in r.json():
            if p.get("title", "").startswith("TEST "):
                requests.delete(f"{API}/admin/gallery/{p['id']}", headers=ADMIN_H)


class TestPublicGallery:
    def test_list_gallery_shape(self):
        r = requests.get(f"{API}/gallery")
        assert r.status_code == 200
        arr = r.json()
        assert isinstance(arr, list)
        for p in arr:
            assert "id" in p and "title" in p and "sub" in p
            assert p["url"] == f"/api/gallery/{p['id']}/image"

    def test_hidden_builtins_initial(self):
        r = requests.get(f"{API}/gallery/hidden-builtins")
        assert r.status_code == 200
        assert isinstance(r.json(), list)


class TestGalleryUpload:
    def test_upload_requires_auth(self):
        files = {"file": ("t.jpg", _jpeg_bytes(), "image/jpeg")}
        r = requests.post(f"{API}/admin/gallery", files=files, data={"title": "TEST No Auth", "sub": "x"})
        assert r.status_code == 401

    def test_upload_rejects_non_image(self):
        files = {"file": ("t.txt", b"hello", "text/plain")}
        r = requests.post(f"{API}/admin/gallery", files=files, data={"title": "TEST bad", "sub": ""}, headers=ADMIN_H)
        assert r.status_code == 400

    def test_upload_empty_title(self):
        files = {"file": ("t.jpg", _jpeg_bytes(), "image/jpeg")}
        r = requests.post(f"{API}/admin/gallery", files=files, data={"title": "", "sub": ""}, headers=ADMIN_H)
        # Form(...) requires it non-null; empty string passes -> then 422 by our check
        assert r.status_code in (422,)

    def test_upload_and_fetch_and_delete(self):
        img = _jpeg_bytes()
        files = {"file": ("t.jpg", img, "image/jpeg")}
        r = requests.post(f"{API}/admin/gallery", files=files, data={"title": "TEST Upload", "sub": "caption"}, headers=ADMIN_H)
        assert r.status_code == 201, r.text
        photo = r.json()
        assert photo["title"] == "TEST Upload"
        assert photo["sub"] == "caption"
        assert photo["url"] == f"/api/gallery/{photo['id']}/image"
        pid = photo["id"]

        # image bytes
        r_img = requests.get(f"{API}/gallery/{pid}/image")
        assert r_img.status_code == 200
        assert r_img.headers["Content-Type"].startswith("image/")
        assert len(r_img.content) > 0

        # appears in list
        listing = requests.get(f"{API}/gallery").json()
        assert any(p["id"] == pid for p in listing)

        # PATCH title
        rp = requests.patch(f"{API}/admin/gallery/{pid}", json={"title": "TEST Renamed", "sub": "new"}, headers=ADMIN_H)
        assert rp.status_code == 200
        assert rp.json()["title"] == "TEST Renamed"

        # DELETE
        rd = requests.delete(f"{API}/admin/gallery/{pid}", headers=ADMIN_H)
        assert rd.status_code == 204
        # image now 404
        assert requests.get(f"{API}/gallery/{pid}/image").status_code == 404
        # absent from list
        listing2 = requests.get(f"{API}/gallery").json()
        assert not any(p["id"] == pid for p in listing2)


class TestBuiltinHide:
    def test_hide_requires_auth(self):
        r = requests.post(f"{API}/admin/gallery/builtin/rickie/hide")
        assert r.status_code == 401
        r2 = requests.delete(f"{API}/admin/gallery/builtin/rickie/hide")
        assert r2.status_code == 401

    def test_hide_and_restore(self):
        r = requests.post(f"{API}/admin/gallery/builtin/rickie/hide", headers=ADMIN_H)
        assert r.status_code == 200
        assert "rickie" in r.json()
        # GET hidden reflects
        assert "rickie" in requests.get(f"{API}/gallery/hidden-builtins").json()
        # Idempotent
        r2 = requests.post(f"{API}/admin/gallery/builtin/rickie/hide", headers=ADMIN_H)
        assert r2.status_code == 200
        # Restore
        rd = requests.delete(f"{API}/admin/gallery/builtin/rickie/hide", headers=ADMIN_H)
        assert rd.status_code == 200
        assert "rickie" not in rd.json()

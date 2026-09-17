"""Backend API tests for Big Rickie's Pressure Washing."""
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://bendigo-exterior-pro.preview.emergentagent.com').rstrip('/')
API = f"{BASE_URL}/api"
PASSCODE = "rickiespressurewashing2026"
ADMIN_H = {"X-Admin-Passcode": PASSCODE}


# ---------- Quotes creation ----------
class TestQuotes:
    def test_create_quote_valid(self):
        payload = {
            "name": "TEST Alice",
            "phone": "0400000001",
            "suburb": "Bendigo",
            "service": "Driveway Cleaning",
            "email": "alice@test.com",
            "property_type": "Residential",
            "message": "Test message",
        }
        r = requests.post(f"{API}/quotes", json=payload)
        assert r.status_code == 201, r.text
        data = r.json()
        assert data["id"]
        assert data["status"] == "new"
        assert data["created_at"]
        assert data["name"] == "TEST Alice"
        pytest.quote_id = data["id"]

    @pytest.mark.parametrize("missing", ["name", "phone", "suburb", "service"])
    def test_create_quote_missing_required(self, missing):
        payload = {"name": "TEST X", "phone": "0400", "suburb": "Bendigo", "service": "Wash"}
        payload.pop(missing)
        r = requests.post(f"{API}/quotes", json=payload)
        assert r.status_code == 422


# ---------- Admin login ----------
class TestAdminLogin:
    def test_login_ok(self):
        r = requests.post(f"{API}/admin/login", json={"passcode": PASSCODE})
        assert r.status_code == 200
        assert r.json() == {"ok": True}

    def test_login_wrong(self):
        r = requests.post(f"{API}/admin/login", json={"passcode": "wrong"})
        assert r.status_code == 401


# ---------- Admin quotes list ----------
class TestAdminQuotes:
    def test_list_requires_header(self):
        r = requests.get(f"{API}/admin/quotes")
        assert r.status_code == 401

    def test_list_wrong_header(self):
        r = requests.get(f"{API}/admin/quotes", headers={"X-Admin-Passcode": "nope"})
        assert r.status_code == 401

    def test_list_sorted_newest_first(self):
        r = requests.get(f"{API}/admin/quotes", headers=ADMIN_H)
        assert r.status_code == 200
        arr = r.json()
        assert isinstance(arr, list)
        assert len(arr) >= 1
        # sorted desc by created_at
        times = [x["created_at"] for x in arr]
        assert times == sorted(times, reverse=True)

    def test_list_filter_status_new(self):
        r = requests.get(f"{API}/admin/quotes?status=new", headers=ADMIN_H)
        assert r.status_code == 200
        arr = r.json()
        assert all(q["status"] == "new" for q in arr)


# ---------- Status update + delete ----------
class TestAdminQuoteMutations:
    def _create(self):
        r = requests.post(f"{API}/quotes", json={
            "name": "TEST Mutator", "phone": "0400000002",
            "suburb": "Kangaroo Flat", "service": "House Wash"
        })
        assert r.status_code == 201
        return r.json()["id"]

    def test_update_status_contacted(self):
        qid = self._create()
        r = requests.patch(f"{API}/admin/quotes/{qid}/status",
                           json={"status": "contacted"}, headers=ADMIN_H)
        assert r.status_code == 200
        assert r.json()["status"] == "contacted"
        # verify via GET list
        r2 = requests.get(f"{API}/admin/quotes?status=contacted", headers=ADMIN_H)
        assert any(q["id"] == qid for q in r2.json())
        # cleanup
        requests.delete(f"{API}/admin/quotes/{qid}", headers=ADMIN_H)

    def test_update_status_invalid(self):
        qid = self._create()
        r = requests.patch(f"{API}/admin/quotes/{qid}/status",
                           json={"status": "banana"}, headers=ADMIN_H)
        assert r.status_code == 422
        requests.delete(f"{API}/admin/quotes/{qid}", headers=ADMIN_H)

    def test_update_status_unknown_id(self):
        r = requests.patch(f"{API}/admin/quotes/does-not-exist/status",
                           json={"status": "contacted"}, headers=ADMIN_H)
        assert r.status_code == 404

    def test_delete_then_delete_again(self):
        qid = self._create()
        r = requests.delete(f"{API}/admin/quotes/{qid}", headers=ADMIN_H)
        assert r.status_code == 204
        r2 = requests.delete(f"{API}/admin/quotes/{qid}", headers=ADMIN_H)
        assert r2.status_code == 404

    def test_delete_requires_admin(self):
        r = requests.delete(f"{API}/admin/quotes/whatever")
        assert r.status_code == 401


# ---------- Cleanup ----------
def teardown_module(module):
    r = requests.get(f"{API}/admin/quotes", headers=ADMIN_H)
    if r.status_code == 200:
        for q in r.json():
            if q.get("name", "").startswith("TEST "):
                requests.delete(f"{API}/admin/quotes/{q['id']}", headers=ADMIN_H)

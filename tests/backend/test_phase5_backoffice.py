import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_ROOT = Path(__file__).resolve().parents[2] / "backend"
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app  # noqa: E402


def test_admin_operations_routes_are_registered() -> None:
    schema = app.openapi()
    paths = set(schema["paths"].keys())
    expected = {
        "/api/v1/admin/overview",
        "/api/v1/admin/customers",
        "/api/v1/admin/customers/{customer_id}",
        "/api/v1/admin/conversations",
        "/api/v1/admin/conversations/{conversation_id}",
        "/api/v1/admin/trips",
        "/api/v1/admin/suppliers",
        "/api/v1/admin/suppliers/{supplier_id}",
        "/api/v1/admin/bookings",
        "/api/v1/admin/analytics",
        "/api/v1/admin/audit-logs",
        "/api/v1/admin/users",
    }
    assert expected.issubset(paths)


def test_admin_endpoints_enforce_authentication() -> None:
    client = TestClient(app)
    for path in (
        "/api/v1/admin/overview",
        "/api/v1/admin/customers",
        "/api/v1/admin/conversations",
        "/api/v1/admin/trips",
        "/api/v1/admin/suppliers",
        "/api/v1/admin/bookings",
        "/api/v1/admin/analytics",
        "/api/v1/admin/audit-logs",
        "/api/v1/admin/users",
    ):
        resp = client.get(path)
        assert resp.status_code == 401, f"{path} returned {resp.status_code}"

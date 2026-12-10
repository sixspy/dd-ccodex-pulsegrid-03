import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("PULSEGRID_DB", str(tmp_path / "pulse.sqlite"))
    monkeypatch.setenv("PULSEGRID_HMAC_KEY", "unit-test-hmac-key-pulsegrid")
    monkeypatch.setenv("PULSEGRID_DEMO", "0")
    from pulsegrid.app import create_app

    application = create_app()
    with TestClient(application) as test_client:
        yield test_client
    application.state.store.close()


@pytest.fixture()
def auth(client):
    response = client.post("/api/gate/login", json={"badge": "grid01", "pin": "grid01"})
    assert response.status_code == 200, response.text
    token = response.json()["token"]
    return {"Authorization": f"Bearer {token}"}

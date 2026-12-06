"""Exercise the actual response schema and fail-closed API routes."""

from fastapi.testclient import TestClient
import pytest

from api import routes
from main import app


client = TestClient(app)


@pytest.mark.parametrize("prefer_qiskit", [False, True])
def test_execute_acceptance_and_rejection(prefer_qiskit, monkeypatch):
    if prefer_qiskit and routes.QiskitBB84Protocol is None:
        pytest.skip("Qiskit unavailable")
    monkeypatch.setattr(routes, "QISKIT_AVAILABLE", prefer_qiskit)
    endpoint = "/api/protocol/execute"
    accepted = client.post(endpoint, json={}).json()
    assert accepted["success"] and accepted["security"]["accepted"]
    assert accepted["key"]["length"] == len(accepted["key"]["binary"]) == 256
    assert accepted["security"]["extractable_bits"] >= accepted["key"]["length"]
    rejected = client.post(endpoint, json={"loss_rate": 1}).json()
    assert rejected["key"] is None
    assert rejected["security"]["qber"] is None
    assert rejected["security"]["phase_error_upper"] is None
    assert rejected["security"]["rejection_reason"] == "insufficient_sample"
    assert rejected["transmission"]["final_key_bits"] == 0
    assert not rejected["success"]


@pytest.mark.parametrize("config", [
    {"channel_error_rate": -0.1}, {"basis_z_probability": 1},
    {"parameter_failure": 0}, {"key_length": 1024, "transmission_multiplier": 256},
])
def test_invalid_configuration(config):
    response = client.post("/api/protocol/execute", json=config)
    assert response.status_code == 422
    assert "key" not in response.json()


def test_batch_counts_rejections_and_unavailable_qber():
    response = client.post("/api/protocol/batch", json={"runs": 2, "config": {"loss_rate": 1}})
    assert response.status_code == 200
    batch = response.json()
    assert batch["successful_runs"] == 0
    assert batch["failed_runs"] == 2
    assert batch["summary"]["averages"]["qber"] is None
    assert all(not run["success"] and run["key"] is None for run in batch["results"])

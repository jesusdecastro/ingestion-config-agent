"""Integration tests for React IDE full stack."""

import json
from time import sleep

import pytest
import requests

PYTHON_BRIDGE_URL = "http://localhost:8000"
NODE_API_URL = "http://localhost:3000"
REACT_APP_URL = "http://localhost:5173"


class TestPythonBridge:
    """Test Python bridge endpoints."""

    def test_health_check(self):
        """Python bridge health endpoint responds."""
        response = requests.get(f"{PYTHON_BRIDGE_URL}/health", timeout=5)
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_chat_endpoint(self):
        """Chat endpoint processes messages."""
        payload = {"message": "test", "context": "{}"}
        response = requests.post(
            f"{PYTHON_BRIDGE_URL}/agent/chat", json=payload, timeout=10
        )
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "proposal" in data

    def test_validate_json(self):
        """Validation endpoint validates JSON."""
        payload = {"content": '{"test": "value"}', "format": "json"}
        response = requests.post(
            f"{PYTHON_BRIDGE_URL}/agent/validate", json=payload, timeout=10
        )
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data
        assert "errors" in data

    def test_validate_invalid_json(self):
        """Validation catches invalid JSON."""
        payload = {"content": "{invalid json", "format": "json"}
        response = requests.post(
            f"{PYTHON_BRIDGE_URL}/agent/validate", json=payload, timeout=10
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is False
        assert len(data["errors"]) > 0

    def test_validate_odcs_contract(self):
        """Validation uses ODCS Pydantic models."""
        payload = {"content": '{"dataContractId": "test"}', "format": "json"}
        response = requests.post(
            f"{PYTHON_BRIDGE_URL}/agent/validate", json=payload, timeout=10
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is False
        assert any("metadata" in err for err in data["errors"])
        assert any("scheduling" in err for err in data["errors"])


class TestNodeAPI:
    """Test Node.js API endpoints."""

    def test_health_check(self):
        """API health endpoint responds."""
        response = requests.get(f"{NODE_API_URL}/health", timeout=5)
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_chat_endpoint(self):
        """API chat endpoint proxies to Python bridge."""
        payload = {"message": "test message", "context": "{}"}
        response = requests.post(
            f"{NODE_API_URL}/api/agent/chat", json=payload, timeout=15
        )
        assert response.status_code == 200
        data = response.json()
        assert "response" in data

    def test_validate_endpoint(self):
        """API validate endpoint proxies to Python bridge."""
        payload = {"content": '{"test": "value"}', "format": "json"}
        response = requests.post(
            f"{NODE_API_URL}/api/agent/validate", json=payload, timeout=15
        )
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data


class TestReactApp:
    """Test React application."""

    def test_app_loads(self):
        """React app serves HTML."""
        response = requests.get(REACT_APP_URL, timeout=5)
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")


class TestFullStack:
    """Test complete stack integration."""

    def test_chat_flow(self):
        """Complete chat flow: React -> API -> Python."""
        # Simulate chat request
        payload = {
            "message": "Add a customer_id field",
            "context": '{"metadata": {}}',
        }
        response = requests.post(
            f"{NODE_API_URL}/api/agent/chat", json=payload, timeout=15
        )
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert isinstance(data["response"], str)

    def test_validation_flow(self):
        """Complete validation flow: React -> API -> Python."""
        # Simulate validation request
        contract = {
            "metadata": {
                "dataContractId": "test-contract",
                "version": "1.0.0",
                "owner": "test-team",
            },
            "scheduling": {"frequency": "daily"},
            "technical_ingestion": {"format": "json"},
            "functional_ingestion": {"description": "test"},
        }
        payload = {"content": json.dumps(contract), "format": "json"}
        response = requests.post(
            f"{NODE_API_URL}/api/agent/validate", json=payload, timeout=15
        )
        assert response.status_code == 200
        data = response.json()
        assert "valid" in data

    def test_error_handling(self):
        """Error handling across stack."""
        # Invalid request to API
        response = requests.post(f"{NODE_API_URL}/api/agent/chat", json={}, timeout=10)
        assert response.status_code == 400

    def test_all_services_running(self):
        """All three services are accessible."""
        services = [
            (PYTHON_BRIDGE_URL, "Python Bridge"),
            (NODE_API_URL, "Node API"),
            (REACT_APP_URL, "React App"),
        ]

        for url, name in services:
            try:
                response = requests.get(f"{url}/health", timeout=5)
                assert response.status_code == 200, f"{name} not responding"
            except requests.exceptions.ConnectionError:
                pytest.fail(f"{name} not running at {url}")

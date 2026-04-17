import requests
import uuid

BASE_URL = "http://localhost:8002"
AUTH_USERNAME = "sfaiq206@gmail.com"
AUTH_PASSWORD = "Password123"
TIMEOUT = 30


def test_postauthregister():
    # Headers and endpoint for registration
    register_url = f"{BASE_URL}/auth/register"
    headers = {"Content-Type": "application/json"}

    # Generate unique user info for successful registration
    unique_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    valid_user_data = {
        "name": "Test User",
        "email": unique_email,
        "password": "StrongPass123"
    }
    # Register user with valid data - should succeed with 201 and user_id
    try:
        response = requests.post(
            register_url,
            json=valid_user_data,
            timeout=TIMEOUT
        )
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"
        json_resp = response.json()
        assert "user_id" in json_resp and isinstance(json_resp["user_id"], (str, int)), "Missing or invalid user_id in response"
    finally:
        # Clean up: delete the created user if API for delete user existed;
        # Since no delete user endpoint specified, no cleanup code here
        pass

    # Attempt to register with an existing email - should return 409
    existing_user_data = {
        "name": "Existing User",
        "email": AUTH_USERNAME,  # Known existing email from credentials
        "password": "AnyPass123"
    }
    response_conflict = requests.post(
        register_url,
        json=existing_user_data,
        timeout=TIMEOUT
    )
    assert response_conflict.status_code == 409, f"Expected 409, got {response_conflict.status_code}"


test_postauthregister()
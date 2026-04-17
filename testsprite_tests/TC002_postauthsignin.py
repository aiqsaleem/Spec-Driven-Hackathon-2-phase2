import requests
from requests.auth import HTTPBasicAuth

BASE_URL = "http://localhost:8002"
TIMEOUT = 30

def test_postauthsignin():
    signin_url = f"{BASE_URL}/auth/sign-in"
    valid_credentials = {
        "email": "sfaiq206@gmail.com",
        "password": "Password123"
    }
    invalid_credentials = {
        "email": "sfaiq206@gmail.com",
        "password": "WrongPassword!"
    }

    headers = {
        "Content-Type": "application/json"
    }

    # Test valid sign-in
    try:
        response = requests.post(signin_url, json=valid_credentials, headers=headers, timeout=TIMEOUT)
    except requests.RequestException as e:
        assert False, f"Request failed during valid sign-in test: {e}"

    assert response.status_code == 200, f"Expected status 200 for valid sign-in, got {response.status_code}"
    try:
        data = response.json()
    except ValueError:
        assert False, "Response is not valid JSON for valid sign-in"

    assert "token" in data and isinstance(data["token"], str) and len(data["token"]) > 0, "JWT token missing or invalid in valid sign-in response"
    assert "user_id" in data, "user_id missing in valid sign-in response"
    assert "name" in data, "name missing in valid sign-in response"
    assert "email" in data and data["email"] == valid_credentials["email"], "email missing or does not match in valid sign-in response"
    assert "expires_at" in data, "expires_at missing in valid sign-in response"

    # Test invalid password sign-in
    try:
        response_invalid = requests.post(signin_url, json=invalid_credentials, headers=headers, timeout=TIMEOUT)
    except requests.RequestException as e:
        assert False, f"Request failed during invalid sign-in test: {e}"

    assert response_invalid.status_code == 401, f"Expected status 401 for invalid password, got {response_invalid.status_code}"

test_postauthsignin()
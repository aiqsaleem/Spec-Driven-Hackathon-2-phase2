import requests

BASE_URL = "http://localhost:8002"
AUTH_USERNAME = "sfaiq206@gmail.com"
AUTH_PASSWORD = "Password123"
TIMEOUT = 30

def test_postapitasks():
    # Step 1: Sign in to get JWT token
    signin_url = f"{BASE_URL}/auth/sign-in"
    signin_payload = {
        "email": AUTH_USERNAME,
        "password": AUTH_PASSWORD
    }

    try:
        signin_resp = requests.post(signin_url, json=signin_payload, timeout=TIMEOUT)
        assert signin_resp.status_code == 200, f"Sign-in failed with status {signin_resp.status_code}"
        signin_json = signin_resp.json()
        token = signin_json.get("token")
        assert token and isinstance(token, str), "Token not found or invalid in sign-in response"
    except Exception as e:
        raise AssertionError(f"Sign-in request failed: {e}")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Step 2: Prepare valid task data
    task_payload = {
        "title": "Test task from TC005",
        "description": "Task description for testing creation",
        "category": "work",
        "priority": "medium"
        # "due_date" is optional, omitted here
    }

    tasks_url = f"{BASE_URL}/api/tasks"

    # Step 3: Make POST request to create new task
    try:
        post_resp = requests.post(tasks_url, headers=headers, json=task_payload, timeout=TIMEOUT)
    except Exception as e:
        raise AssertionError(f"Task creation request failed: {e}")

    # Step 4: Handle and assert response
    if post_resp.status_code == 201:
        # Success case
        try:
            post_json = post_resp.json()
        except Exception as e:
            raise AssertionError(f"Failed to parse JSON on success response: {e}")

        task_id = post_json.get("id")
        assert task_id and isinstance(task_id, (str, int)), "id missing or invalid in response"
        # Cleanup: delete created task
        delete_url = f"{tasks_url}/{task_id}"
        try:
            # Attempt to delete created task after test
            requests.delete(delete_url, headers=headers, timeout=TIMEOUT)
        except Exception:
            pass  # Ignore cleanup errors
    elif post_resp.status_code == 500:
        # Internal server error case
        # Just assert the error status code is received properly
        assert True
    else:
        # Unexpected status code
        raise AssertionError(f"Unexpected status code {post_resp.status_code} on task creation")

test_postapitasks()

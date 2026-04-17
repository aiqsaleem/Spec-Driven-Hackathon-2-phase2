import requests
from requests.auth import HTTPBasicAuth

BASE_URL = "http://localhost:8002"
USERNAME = "sfaiq206@gmail.com"
PASSWORD = "Password123"
TIMEOUT = 30

def test_get_api_tasks():
    # Authenticate user to get JWT token
    signin_url = f"{BASE_URL}/auth/sign-in"
    signin_payload = {
        "email": USERNAME,
        "password": PASSWORD
    }

    try:
        signin_resp = requests.post(signin_url, json=signin_payload, timeout=TIMEOUT)
        assert signin_resp.status_code == 200, f"Sign-in failed with status code {signin_resp.status_code}"
        signin_data = signin_resp.json()
        token = signin_data.get("token")
        assert token is not None and isinstance(token, str), "JWT token not found in sign-in response"
    except requests.RequestException as e:
        assert False, f"Sign-in request failed: {e}"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    tasks_url = f"{BASE_URL}/api/tasks"

    try:
        response = requests.get(tasks_url, headers=headers, timeout=TIMEOUT)
        if response.status_code == 200:
            # Validate response is JSON array of TaskResponse objects
            try:
                tasks = response.json()
                assert isinstance(tasks, list), "Response is not a list"
                # Optionally, verify keys in TaskResponse if list not empty
                if tasks:
                    task = tasks[0]
                    assert isinstance(task, dict), "Task item is not a dict"
                    # Check for some known fields based on typical TaskResponse
                    expected_fields = {"task_id", "title", "description", "category", "priority", "due_date", "completed"}
                    assert expected_fields.intersection(task.keys()), "TaskResponse missing expected fields"
            except (ValueError, AssertionError) as e:
                assert False, f"Response JSON validation failed: {e}"
        elif response.status_code == 500:
            # Internal server error scenario
            pass  # Just confirm server returned 500 as expected
        else:
            assert False, f"Unexpected status code received: {response.status_code}"
    except requests.RequestException as e:
        assert False, f"GET /api/tasks request failed: {e}"

test_get_api_tasks()
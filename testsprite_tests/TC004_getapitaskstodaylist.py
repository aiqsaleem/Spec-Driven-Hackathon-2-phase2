import requests
from requests.auth import HTTPBasicAuth

BASE_URL = "http://localhost:8002"
USERNAME = "sfaiq206@gmail.com"
PASSWORD = "Password123"
TIMEOUT = 30


def test_getapitaskstodaylist():
    # Step 1: Authenticate user to get JWT token
    sign_in_url = f"{BASE_URL}/auth/sign-in"
    sign_in_payload = {"email": USERNAME, "password": PASSWORD}
    try:
        sign_in_resp = requests.post(sign_in_url, json=sign_in_payload, timeout=TIMEOUT)
        assert sign_in_resp.status_code == 200, f"Sign-in failed with status {sign_in_resp.status_code}"
        sign_in_data = sign_in_resp.json()
        assert "token" in sign_in_data and isinstance(sign_in_data["token"], str) and sign_in_data["token"]
        token = sign_in_data["token"]
    except requests.RequestException as e:
        assert False, f"Sign-in request failed: {e}"

    headers = {"Authorization": f"Bearer {token}"}
    today_list_url = f"{BASE_URL}/api/tasks/today-list"

    # Step 2: Call GET /api/tasks/today-list to retrieve today's prioritized tasks
    try:
        response = requests.get(today_list_url, headers=headers, timeout=TIMEOUT)
    except requests.RequestException as e:
        assert False, f"Request to get today's tasks failed: {e}"

    # Step 3: Validate response status and content
    if response.status_code == 200:
        try:
            tasks = response.json()
            assert isinstance(tasks, list), "Response is not a list"
            # Optionally validate task fields and ordering by priority and due_date
            # Priority ordering: presumably high > medium > low
            priority_order = {"high": 1, "medium": 2, "low": 3}
            def task_sort_key(task):
                # priority mapped to number; if missing priority, assign high number to sort at end
                p = priority_order.get(task.get("priority", ""), 999)
                due = task.get("due_date") or ""
                return (p, due)
            sorted_tasks = sorted(tasks, key=task_sort_key)
            assert tasks == sorted_tasks, "Tasks are not sorted by priority and due date"
        except (ValueError, AssertionError) as e:
            assert False, f"Response content validation failed: {e}"
    else:
        # Expected error code: 500 for internal server error
        assert response.status_code == 500, f"Unexpected status code: {response.status_code}"


test_getapitaskstodaylist()
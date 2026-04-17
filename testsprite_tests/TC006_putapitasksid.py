import requests
from requests.auth import HTTPBasicAuth
import datetime

BASE_URL = "http://localhost:8002"
AUTH_CREDENTIALS = ("sfaiq206@gmail.com", "Password123")
TIMEOUT = 30


def authenticate():
    url = f"{BASE_URL}/auth/sign-in"
    payload = {"email": AUTH_CREDENTIALS[0], "password": AUTH_CREDENTIALS[1]}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    response.raise_for_status()
    token = response.json().get("token")
    assert token and isinstance(token, str), "Authentication failed, no token received"
    headers = {"Authorization": f"Bearer {token}"}
    return headers


def create_task(headers, completed=False):
    url = f"{BASE_URL}/api/tasks"
    due_date = (datetime.datetime.utcnow() + datetime.timedelta(days=5)).isoformat() + "Z"
    payload = {
        "title": "Test task for update",
        "description": "Task created for testing update endpoint",
        "category": "work",
        "priority": "medium",
        "due_date": due_date
    }
    response = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)
    assert response.status_code == 201, f"Failed to create task, status: {response.status_code}"
    task_id = response.json().get("id")
    assert task_id, "Created task has no id"
    return task_id


def delete_task(headers, task_id):
    url = f"{BASE_URL}/api/tasks/{task_id}"
    resp = requests.delete(url, headers=headers, timeout=TIMEOUT)
    if resp.status_code == 200:
        return True
    if resp.status_code in (403, 404):
        return False
    resp.raise_for_status()


def update_task(headers, task_id, data):
    url = f"{BASE_URL}/api/tasks/{task_id}"
    return requests.put(url, headers=headers, json=data, timeout=TIMEOUT)


def patch_task_complete(headers, task_id, completed=True):
    url = f"{BASE_URL}/api/tasks/{task_id}/complete"
    payload = {"completed": completed}
    return requests.patch(url, headers=headers, json=payload, timeout=TIMEOUT)


def test_putapitasksid():
    headers = authenticate()

    task_id = None
    completed_task_id = None
    try:
        task_id = create_task(headers, completed=False)

        update_data = {
            "title": "Updated Task Title",
            "description": "Updated description",
            "completed": False,
            "category": "personal",
            "priority": "high",
            "due_date": (datetime.datetime.utcnow() + datetime.timedelta(days=10)).isoformat() + "Z"
        }
        resp = update_task(headers, task_id, update_data)
        assert resp.status_code == 200, f"Expected 200 on updating task but got {resp.status_code}"
        resp_json = resp.json()
        assert resp_json.get("title") == update_data["title"]
        assert resp_json.get("description") == update_data["description"]
        assert resp_json.get("completed") == update_data["completed"]
        assert resp_json.get("category") == update_data["category"]
        assert resp_json.get("priority") == update_data["priority"]

        patch_resp = patch_task_complete(headers, task_id, completed=True)
        assert patch_resp.status_code == 200, f"Expected 200 on patch complete but got {patch_resp.status_code}"
        completed_task_id = task_id

        update_data_completed = {
            "title": "Attempt update on completed task",
            "description": "Should fail with 403",
            "completed": True,
            "category": "work",
            "priority": "low",
            "due_date": (datetime.datetime.utcnow() + datetime.timedelta(days=15)).isoformat() + "Z"
        }
        resp_403 = update_task(headers, completed_task_id, update_data_completed)
        assert resp_403.status_code == 403, f"Expected 403 editing completed task but got {resp_403.status_code}"

        non_existent_id = "00000000-0000-0000-0000-000000000000"
        resp_404 = update_task(headers, non_existent_id, update_data)
        assert resp_404.status_code == 404, f"Expected 404 for non-existent task but got {resp_404.status_code}"

    finally:
        if task_id:
            try:
                delete_task(headers, task_id)
            except Exception:
                pass


test_putapitasksid()

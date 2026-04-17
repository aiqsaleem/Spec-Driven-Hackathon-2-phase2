import requests

BASE_URL = "http://localhost:8002"
USERNAME = "sfaiq206@gmail.com"
PASSWORD = "Password123"
TIMEOUT = 30

def test_delete_api_tasks_id():
    # Authenticate and get JWT token
    auth_resp = requests.post(
        f"{BASE_URL}/auth/sign-in",
        json={"email": USERNAME, "password": PASSWORD},
        timeout=TIMEOUT
    )
    assert auth_resp.status_code == 200, f"Sign-in failed: {auth_resp.text}"
    token = auth_resp.json().get("token")
    assert token is not None, f"Token missing in sign-in response: {auth_resp.text}"
    headers = {"Authorization": f"Bearer {token}"}

    task_id = None
    completed_task_id = None
    try:
        # Create a new task (not completed)
        create_resp = requests.post(
            f"{BASE_URL}/api/tasks",
            headers=headers,
            json={
                "title": "Test task for deletion",
                "description": "A task created to test deletion",
                "category": "work",
                "priority": "medium"
            },
            timeout=TIMEOUT
        )
        assert create_resp.status_code == 201, f"Task creation failed: {create_resp.text}"
        task_json = create_resp.json()
        assert "id" in task_json, f"id missing in task creation response: {create_resp.text}"
        task_id = task_json["id"]

        # Create another task that will be completed
        create_completed_resp = requests.post(
            f"{BASE_URL}/api/tasks",
            headers=headers,
            json={
                "title": "Test completed task for deletion",
                "description": "This task will be marked completed to test forbidden deletion",
                "category": "personal",
                "priority": "low"
            },
            timeout=TIMEOUT
        )
        assert create_completed_resp.status_code == 201, f"Completed task creation failed: {create_completed_resp.text}"
        completed_task_json = create_completed_resp.json()
        assert "id" in completed_task_json, f"id missing in completed task creation response: {create_completed_resp.text}"
        completed_task_id = completed_task_json["id"]

        # Mark the second task as completed
        complete_resp = requests.patch(
            f"{BASE_URL}/api/tasks/{completed_task_id}/complete",
            headers=headers,
            json={"completed": True},
            timeout=TIMEOUT
        )
        assert complete_resp.status_code == 200, f"Marking task completed failed: {complete_resp.text}"

        # 1) Delete the non-completed task - expect 200
        delete_resp = requests.delete(
            f"{BASE_URL}/api/tasks/{task_id}",
            headers=headers,
            timeout=TIMEOUT
        )
        assert delete_resp.status_code == 200, f"Deleting uncompleted task failed: {delete_resp.text}"

        # 2) Attempt to delete the completed task - expect 403
        delete_completed_resp = requests.delete(
            f"{BASE_URL}/api/tasks/{completed_task_id}",
            headers=headers,
            timeout=TIMEOUT
        )
        assert delete_completed_resp.status_code == 403, f"Deleting completed task should be forbidden but got: {delete_completed_resp.status_code}"

        # 3) Attempt to delete a non-existent task - expect 404
        fake_task_id = "00000000-0000-0000-0000-000000000000"
        delete_nonexistent_resp = requests.delete(
            f"{BASE_URL}/api/tasks/{fake_task_id}",
            headers=headers,
            timeout=TIMEOUT
        )
        assert delete_nonexistent_resp.status_code == 404, f"Deleting non-existent task should return 404 but got: {delete_nonexistent_resp.status_code}"

    finally:
        # Clean up: delete completed task forcibly if it still exists and deletion not allowed via API
        if completed_task_id:
            # Try to get the completed task to check existence
            get_resp = requests.get(
                f"{BASE_URL}/api/tasks/{completed_task_id}",
                headers=headers,
                timeout=TIMEOUT
            )
            if get_resp.status_code == 200:
                # Attempt to delete completed task again (may return 403), ignore failure here
                requests.delete(
                    f"{BASE_URL}/api/tasks/{completed_task_id}",
                    headers=headers,
                    timeout=TIMEOUT
                )

test_delete_api_tasks_id()
import requests

BASE_URL = "http://localhost:8002"
TIMEOUT = 30


def test_patchapitasksidcomplete():
    # Step 1: Sign in to get JWT token
    signin_url = f"{BASE_URL}/auth/sign-in"
    signin_payload = {
        "email": "sfaiq206@gmail.com",
        "password": "Password123"
    }
    try:
        signin_resp = requests.post(signin_url, json=signin_payload, timeout=TIMEOUT)
        assert signin_resp.status_code == 200, f"Sign-in failed with status {signin_resp.status_code}"
        token = signin_resp.json().get("token")
        assert token, "JWT token not found in sign-in response"
    except requests.RequestException as e:
        assert False, f"Sign-in request failed: {e}"

    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Create a new task to toggle completion status
    create_task_url = f"{BASE_URL}/api/tasks"
    task_payload = {
        "title": "Temporary task for patch complete test",
        "description": "Task to test toggling completion status",
        "category": "work",
        "priority": "medium"
    }
    task_id = None
    try:
        create_resp = requests.post(create_task_url, json=task_payload, headers=headers, timeout=TIMEOUT)
        assert create_resp.status_code == 201, f"Task creation failed with status {create_resp.status_code}"
        json_response = create_resp.json()
        task_id = json_response.get("id")
        assert task_id, "Created task_id not found"

        patch_complete_url = f"{BASE_URL}/api/tasks/{task_id}/complete"

        # Toggle completion to True
        patch_payload = {"completed": True}
        patch_resp = requests.patch(patch_complete_url, json=patch_payload, headers=headers, timeout=TIMEOUT)
        assert patch_resp.status_code == 200, f"Patching completion to True failed with status {patch_resp.status_code}"
        patch_data = patch_resp.json()
        assert isinstance(patch_data, dict)
        assert patch_data.get("completed") is True

        # Toggle completion to False
        patch_payload = {"completed": False}
        patch_resp = requests.patch(patch_complete_url, json=patch_payload, headers=headers, timeout=TIMEOUT)
        assert patch_resp.status_code == 200, f"Patching completion to False failed with status {patch_resp.status_code}"
        patch_data = patch_resp.json()
        assert isinstance(patch_data, dict)
        assert patch_data.get("completed") is False

    finally:
        # Cleanup: Delete the task if created
        if task_id:
            delete_url = f"{BASE_URL}/api/tasks/{task_id}"
            try:
                requests.delete(delete_url, headers=headers, timeout=TIMEOUT)
            except requests.RequestException:
                pass  # Ignore deletion errors in cleanup

    # Step 3: Attempt to toggle completion on a non-existent task and expect 404
    fake_task_id = "00000000-0000-0000-0000-000000000000"
    patch_fake_url = f"{BASE_URL}/api/tasks/{fake_task_id}/complete"
    patch_payload = {"completed": True}
    try:
        patch_resp = requests.patch(patch_fake_url, json=patch_payload, headers=headers, timeout=TIMEOUT)
        assert patch_resp.status_code == 404, f"Expected 404 for non-existent task, got {patch_resp.status_code}"
    except requests.RequestException as e:
        assert False, f"Patch request for non-existent task failed: {e}"


test_patchapitasksidcomplete()

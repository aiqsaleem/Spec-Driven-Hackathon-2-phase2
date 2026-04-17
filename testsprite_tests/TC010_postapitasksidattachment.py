import requests
import io

BASE_URL = "http://localhost:8002"
AUTH_USERNAME = "sfaiq206@gmail.com"
AUTH_PASSWORD = "Password123"
TIMEOUT = 30


def test_postapitasksidattachment():
    # Authenticate user and get JWT token
    signin_url = f"{BASE_URL}/auth/sign-in"
    signin_payload = {"email": AUTH_USERNAME, "password": AUTH_PASSWORD}
    signin_resp = requests.post(signin_url, json=signin_payload, timeout=TIMEOUT)
    assert signin_resp.status_code == 200, f"Sign-in failed: {signin_resp.text}"
    token = signin_resp.json().get("token")
    assert token, "Token not found in sign-in response"

    headers = {"Authorization": f"Bearer {token}"}

    # Create a new task to attach files to
    task_url = f"{BASE_URL}/api/tasks"
    task_payload = {
        "title": "Test task for attachment",
        "description": "Task created for attachment upload test",
        "category": "work",
        "priority": "medium"
    }
    task_resp = requests.post(task_url, json=task_payload, headers=headers, timeout=TIMEOUT)
    assert task_resp.status_code == 201, f"Task creation failed: {task_resp.text}"
    task_resp_json = task_resp.json()
    assert "id" in task_resp_json, f"id not found in task creation response: {task_resp_json}"
    task_id = task_resp_json["id"]

    attachment_url = f"{BASE_URL}/api/tasks/{task_id}/attachment"

    try:
        # 1) Valid file upload <= 10MB should return 200 with file metadata
        # Create a small in-memory file (e.g. 1 KB)
        small_file_content = b"x" * 1024
        files = {"file": ("small_file.txt", io.BytesIO(small_file_content), "text/plain")}
        resp = requests.post(attachment_url, headers=headers, files=files, timeout=TIMEOUT)
        assert resp.status_code == 200, f"Valid file upload failed: {resp.text}"
        json_resp = resp.json()
        # Check presence of file metadata keys (at least filename and size)
        assert "filename" in json_resp or "file_name" in json_resp or "name" in json_resp, "Filename metadata missing"
        assert "size" in json_resp or "file_size" in json_resp, "File size metadata missing"

        # 2) Invalid file or size >10MB should return 400
        # Create in-memory file > 10MB
        large_file_content = b"x" * (10 * 1024 * 1024 + 1)  # 10MB+1 byte
        files = {"file": ("large_file.txt", io.BytesIO(large_file_content), "text/plain")}
        resp = requests.post(attachment_url, headers=headers, files=files, timeout=TIMEOUT)
        assert resp.status_code == 400, f"Large file upload did not return 400: {resp.status_code}, {resp.text}"

        # Also try invalid file type (e.g. binary data with unsupported mime type)
        invalid_content = b"\x00\x01\x02\x03\x04"
        files = {"file": ("invalid_file.exe", io.BytesIO(invalid_content), "application/x-msdownload")}
        resp = requests.post(attachment_url, headers=headers, files=files, timeout=TIMEOUT)
        assert resp.status_code == 400, f"Invalid file type upload did not return 400: {resp.status_code}, {resp.text}"

        # 3) Upload attachment to non-existent task returns 404
        non_existing_task_id = "00000000-0000-0000-0000-000000000000"
        url_nonexistent = f"{BASE_URL}/api/tasks/{non_existing_task_id}/attachment"
        files = {"file": ("small_file.txt", io.BytesIO(small_file_content), "text/plain")}
        resp = requests.post(url_nonexistent, headers=headers, files=files, timeout=TIMEOUT)
        assert resp.status_code == 404, f"Attachment upload to non-existent task did not return 404: {resp.status_code}, {resp.text}"

    finally:
        # Clean up: delete the created task
        del_url = f"{BASE_URL}/api/tasks/{task_id}"
        del_resp = requests.delete(del_url, headers=headers, timeout=TIMEOUT)
        # No assertion on delete to ensure cleanup happens but still ignore if delete fails


test_postapitasksidattachment()

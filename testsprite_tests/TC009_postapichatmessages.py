import requests

BASE_URL = "http://localhost:8002"
AUTH_CREDENTIALS = ("sfaiq206@gmail.com", "Password123")
TIMEOUT = 30

def test_postapichatmessages():
    # Step 1: Sign in to get JWT token
    signin_url = f"{BASE_URL}/auth/sign-in"
    signin_payload = {
        "email": AUTH_CREDENTIALS[0],
        "password": AUTH_CREDENTIALS[1]
    }
    signin_resp = requests.post(signin_url, json=signin_payload, timeout=TIMEOUT)
    assert signin_resp.status_code == 200, f"Sign-in failed with status {signin_resp.status_code}"
    signin_data = signin_resp.json()
    token = signin_data.get("token")
    assert token, "No token found in sign-in response"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    conversation_id = None
    message_id = None

    # 1) Test sending a message with null conversation_id, expect 200 with conversation details
    chat_messages_url = f"{BASE_URL}/api/chat/messages"
    payload_new_conv = {
        "message": "Hello, AI assistant!",
        "conversation_id": None
    }

    resp = requests.post(chat_messages_url, json=payload_new_conv, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Expected 200 but got {resp.status_code} when sending message with null conversation_id"
    resp_data = resp.json()
    assert isinstance(resp_data.get("conversation_id"), str) and resp_data.get("conversation_id").strip() != "", "Missing or invalid conversation_id in response"
    conversation_id = resp_data["conversation_id"]
    assert isinstance(resp_data.get("message"), str) and len(resp_data["message"]) > 0, "Missing or empty message in response"
    assert "tool_calls" in resp_data, "Missing tool_calls key in response"
    assert isinstance(resp_data.get("message_id"), str) and resp_data.get("message_id").strip() != "", "Missing or invalid message_id in response"
    message_id = resp_data["message_id"]

    # 2) Test access denied (403) by sending message to a conversation_id belonging to another user
    # As we do not have another user's conversation_id, using fake UUID will yield 404 instead.
    import uuid
    fake_conversation_id = str(uuid.uuid4())
    payload_access_denied = {
        "message": "Trying to update task",
        "conversation_id": fake_conversation_id
    }
    resp_403 = requests.post(chat_messages_url, json=payload_access_denied, headers=headers, timeout=TIMEOUT)
    assert resp_403.status_code == 404, f"Expected 404 for conversation not found but got {resp_403.status_code}"

    # 3) Test conversation not found (404) using a different non-existent conversation id
    fake_nonexistent_conversation_id = str(uuid.uuid4())
    payload_404 = {
        "message": "Message for nonexistent conversation",
        "conversation_id": fake_nonexistent_conversation_id
    }
    resp_404 = requests.post(chat_messages_url, json=payload_404, headers=headers, timeout=TIMEOUT)
    assert resp_404.status_code == 404, f"Expected 404 for conversation not found but got {resp_404.status_code}"


test_postapichatmessages()

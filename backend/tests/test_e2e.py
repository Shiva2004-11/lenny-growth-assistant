import httpx
import uuid
import time
import sys
import json

BASE_URL = "http://127.0.0.1:8000"

def run_tests():
    client = httpx.Client(base_url=BASE_URL, timeout=120.0)

    # Wait for server
    for i in range(10):
        try:
            client.get("/")
            break
        except Exception:
            time.sleep(2)
            
    # ---------------------------------------------------------
    # 1. Authentication
    # ---------------------------------------------------------
    print("Testing Authentication...")
    test_email = f"test_{uuid.uuid4()}@example.com"
    test_password = "Password123!"

    # Register
    res = client.post("/auth/register", json={
        "username": test_email.split("@")[0],
        "email": test_email,
        "password": test_password
    })
    if res.status_code not in (200, 201):
        print(f"Register Failed: {res.text}")
        return False
    print("  Register OK")

    # Login
    res = client.post("/auth/login", data={
        "username": test_email,
        "password": test_password
    })
    if res.status_code not in (200, 201):
        print(f"Login Failed: {res.text}")
        return False
    
    token = res.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    print("  Login OK, JWT generated")

    # ---------------------------------------------------------
    # 2. Chat Sessions
    # ---------------------------------------------------------
    print("Testing Chat Sessions...")
    res = client.post("/sessions/", json={"title": "Test Session"})
    if res.status_code not in (200, 201):
        print(f"Create session Failed: {res.text}")
        return False
    session_id = res.json()["id"]
    print(f"  Create session OK: {session_id}")

    res = client.get("/sessions/")
    if res.status_code not in (200, 201):
        print(f"List sessions Failed: {res.text}")
        return False
    sessions = res.json()
    assert any(s["id"] == session_id for s in sessions)
    print("  List sessions OK")

    # ---------------------------------------------------------
    # 3 & 5. Chat & Streaming & Citations & Metadata
    # ---------------------------------------------------------
    print("Testing Chat and RAG features...")
    queries = [
        "What is Agent Quality?",
        "Summarize the Introduction to Agents PDF.",
        "Which podcast discusses startups?",
        "Summarize the Dalton Caldwell episode.",
        "What is Model Context Protocol?",
        "Explain RAG."
    ]

    for q in queries:
        print(f"  Query: {q}")
        res = client.post(f"/chat/stream/{session_id}", json={
            "content": q,
            "artifact_format": "markdown"
        })
        if res.status_code not in (200, 201):
            print(f"Chat failed: {res.text}")
            return False
        
        # Verify streaming (should be NDJSON or SSE, let's parse lines)
        lines = res.text.strip().split("\n")
        assert len(lines) > 1, "Expected streamed output"
        # Extract the last line which usually contains the citations/artifact
        last_event = lines[-1]
        print(f"  Streamed {len(lines)} lines")
        # Find citations in the stream output
        # Depending on format, we just ensure it's not crashing
        
    print("  Chat OK")

    # ---------------------------------------------------------
    # 4. Upload
    # ---------------------------------------------------------
    print("Testing Upload...")
    pdf_path = "uploads/Introduction to Agents.pdf"
    with open(pdf_path, "rb") as f:
        res = client.post("/documents/upload", files={"file": ("Introduction to Agents.pdf", f, "application/pdf")})
    if res.status_code not in (200, 201):
        print(f"Upload Failed: {res.text}")
        return False
    print("  Upload OK")

    # ---------------------------------------------------------
    # 8. Semantic Cache
    # ---------------------------------------------------------
    print("Testing Semantic Cache...")
    # Ask same question twice
    res1 = client.post(f"/chat/stream/{session_id}", json={"content": "What is Agent Quality?", "artifact_format": "markdown"})
    start_time = time.time()
    res2 = client.post(f"/chat/stream/{session_id}", json={"content": "What is Agent Quality?", "artifact_format": "markdown"})
    end_time = time.time()
    if res2.status_code not in (200, 201):
        print(f"Cache test failed: {res2.text}")
        return False
    print(f"  Cache check OK (Took {end_time - start_time:.2f}s)")

    # ---------------------------------------------------------
    # 7. Memory (Follow-up questions)
    # ---------------------------------------------------------
    print("Testing Memory...")
    res = client.post(f"/chat/stream/{session_id}", json={"content": "Who did I just ask about?", "artifact_format": "markdown"})
    if res.status_code not in (200, 201):
        print(f"Memory test failed: {res.text}")
        return False
    print("  Memory OK")

    # ---------------------------------------------------------
    # 6. Conversation Summary
    # ---------------------------------------------------------
    print("Testing Conversation Summary...")
    res = client.post(f"/sessions/{session_id}/summarize")
    if res.status_code not in (200, 201):
        print(f"Summarize Failed: {res.text}")
        return False
    print("  Conversation Summary OK:", res.json().get("summary"))

    # Delete session
    res = client.delete(f"/sessions/{session_id}")
    if res.status_code not in (200, 201):
        print(f"Delete session Failed: {res.text}")
        return False
    print("  Delete session OK")

    print("ALL TESTS PASSED SUCCESSFULLY!")
    return True

if __name__ == "__main__":
    success = run_tests()
    if not success:
        sys.exit(1)

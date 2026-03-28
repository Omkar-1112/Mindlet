"""
test_tasks_chat.py — Automated integration tests for /tasks and /chat endpoints.
Run from the backend directory with the FastAPI server running:
    python test_tasks_chat.py
"""
import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8000/api/v1"

# ── 1. Create a fresh test user ────────────────────────────────────────────────
test_user = f"test_{uuid.uuid4().hex[:8]}"
register_payload = {
    "user_id": test_user,
    "username": test_user,
    "email": f"{test_user}@mindlet.test",
    "password": "TestPass123!"
}
print(f"\n{'='*60}")
print(f"  MindLet — AI Endpoint Tests")
print(f"{'='*60}")
print(f"\n[1] Registering test user: {test_user}")
r = requests.post(f"{BASE_URL}/auth/register", json=register_payload)
assert r.status_code == 200, f"Register failed: {r.text}"
print(f"    ✓ Registered")

# ── 2. Login ───────────────────────────────────────────────────────────────────
print(f"\n[2] Logging in...")
r = requests.post(f"{BASE_URL}/auth/login", data={"username": test_user, "password": "TestPass123!"})
assert r.status_code == 200, f"Login failed: {r.text}"
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print(f"    ✓ Token obtained: {token[:16]}...")

# ── 3. Complete onboarding so user has a role/goal ─────────────────────────────
print(f"\n[3] Completing onboarding (role=Developer, primary_goal=Build production apps)...")
onboarding_payload = {
    "role": "Developer",
    "primary_goal": "Build production-ready mobile apps",
    "primary_tech_stack": "React Native",
    "distraction_apps": ["Social Media", "YouTube"],
    "task_preference": "Deep Work Blocks",
    "task_duration": "45 minutes"
}
r = requests.post(f"{BASE_URL}/auth/complete-onboarding", json=onboarding_payload, headers=headers)
assert r.status_code == 200, f"Onboarding failed: {r.text}"
print(f"    ✓ Onboarding completed")

# ── 4. Test GET /tasks/profile ─────────────────────────────────────────────────
print(f"\n[4] Testing GET /tasks/profile...")
r = requests.get(f"{BASE_URL}/tasks/profile", headers=headers)
assert r.status_code == 200, f"Profile fetch failed: {r.text}"
profile = r.json()
assert "role" in profile,  "Missing 'role' field in profile"
assert "goal" in profile,  "Missing 'goal' field in profile"
assert "xp"   in profile,  "Missing 'xp' field in profile"
assert "level" in profile, "Missing 'level' field in profile"
print(f"    ✓ Profile: role={profile['role']}, goal={profile['goal']}, XP={profile['xp']}, Level={profile['level']}")

# ── 5. Test POST /tasks/generate ───────────────────────────────────────────────
print(f"\n[5] Testing POST /tasks/generate (LLM generates tasks for Developer role)...")
r = requests.post(f"{BASE_URL}/tasks/generate", json={}, headers=headers)
assert r.status_code == 200, f"Task generation failed: {r.text}"
gen_data = r.json()
tasks = gen_data.get("tasks", [])
assert len(tasks) >= 3, f"Expected ≥3 tasks, got {len(tasks)}"
for t in tasks:
    assert "title"    in t, f"Task missing 'title': {t}"
    assert "duration" in t, f"Task missing 'duration': {t}"
    assert "type"     in t, f"Task missing 'type': {t}"
print(f"    ✓ Generated {len(tasks)} tasks:")
for t in tasks:
    print(f"      — [{t['type']}] {t['title']} ({t['duration']})")

# ── 6. Test GET /tasks/daily ───────────────────────────────────────────────────
print(f"\n[6] Testing GET /tasks/daily...")
r = requests.get(f"{BASE_URL}/tasks/daily", headers=headers)
assert r.status_code == 200, f"Daily tasks fetch failed: {r.text}"
daily = r.json().get("tasks", [])
assert len(daily) >= 1, "No tasks found after generation"
task_id = daily[0]["id"]
print(f"    ✓ Retrieved {len(daily)} tasks. Using task_id={task_id} for completion test.")

# ── 7. Test PATCH /tasks/{task_id}/complete ────────────────────────────────────
print(f"\n[7] Testing PATCH /tasks/{task_id}/complete...")
r = requests.patch(f"{BASE_URL}/tasks/{task_id}/complete", json={}, headers=headers)
assert r.status_code == 200, f"Task completion failed: {r.text}"
complete_resp = r.json()
assert "xp" in complete_resp, "Response missing 'xp' after completion"
print(f"    ✓ Task completed! XP after: {complete_resp['xp']}, Level: {complete_resp.get('level', '?')}")
assert complete_resp["xp"] == 25, f"Expected 25 XP, got {complete_resp['xp']}"

# ── 8. Test POST /chat/coach ───────────────────────────────────────────────────
print(f"\n[8] Testing POST /chat/coach (context-aware LLM reply)...")
r = requests.post(f"{BASE_URL}/chat/coach", json={"message": "What should I do now?"}, headers=headers)
assert r.status_code == 200, f"Chat failed: {r.text}"
reply = r.json().get("reply", "")
assert len(reply) > 10, f"AI reply too short or empty: '{reply}'"
print(f"    ✓ AI Coach replied: \"{reply[:120]}{'...' if len(reply)>120 else ''}\"")

# ── 9. Summary ─────────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"  All 8 tests passed ✓")
print(f"{'='*60}\n")

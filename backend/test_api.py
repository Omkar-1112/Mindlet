import requests
import json
import uuid

BASE_URL = "http://127.0.0.1:8000/api/v1"

# 1. Register a new test user to get a token
test_user = f"test_user_{uuid.uuid4().hex[:6]}"
register_data = {
    "user_id": test_user,
    "username": test_user,
    "email": f"{test_user}@example.com",
    "password": "testpassword123"
}

print(f"Registering new user: {test_user}...")
response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
print(response.json())

# 2. Login to get token
login_data = {
    "username": test_user,
    "password": "testpassword123"
}
response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
token = response.json().get("access_token")
headers = {"Authorization": f"Bearer {token}"}
print(f"Logged in, got token: {token[:10]}...")

# 3. Simulate completing an AI intervention successfully
validate_payload = {
    "user_id": test_user,
    "task_title": "Focus Reset: Take 3 Deep Breaths",
    "selected_option": "A",
    "correct_option": "A",
    "success": True
}
print("\nSubmitting completed task for validation...")
val_response = requests.post(f"{BASE_URL}/interventions/validate", json=validate_payload, headers=headers)
print("Validation Response:", val_response.json())

# 4. Check Gamification Profile (XP, Level, Missions) via Analytics
print("\nChecking User Gamification Profile...")
analytics_response = requests.get(f"{BASE_URL}/analytics/user/{test_user}", headers=headers)
print("Analytics Profile:", json.dumps(analytics_response.json(), indent=2))

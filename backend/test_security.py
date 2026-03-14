import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"
TEST_USER_ID = f"test_user_{int(datetime.utcnow().timestamp())}"
TEST_PASSWORD = "secure_password123"

def run_tests():
    print(f"--- Testing Mindlet API Security ---")
    
    # 1. Register User
    print(f"1. Registering user: {TEST_USER_ID}")
    register_payload = {
        "user_id": TEST_USER_ID,
        "password": TEST_PASSWORD,
        "profile": "Test Profile"
    }
    r = requests.post(f"{BASE_URL}/auth/register", json=register_payload)
    print(f"Register Response: {r.status_code}")
    if r.status_code != 200:
        print(r.text)
        return
        
    # 2. Login
    print(f"\n2. Logging in as: {TEST_USER_ID}")
    login_payload = {
        "username": TEST_USER_ID,
        "password": TEST_PASSWORD
    }
    r = requests.post(f"{BASE_URL}/auth/login", data=login_payload)
    print(f"Login Response: {r.status_code}")
    if r.status_code != 200:
        print(r.text)
        return
        
    token = r.json().get("access_token")
    print(f"Received Token: {token[:20]}...")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    # 3. Test Protected Endpoint
    print("\n3. Testing Protected Analytics Endpoint")
    r = requests.get(f"{BASE_URL}/analytics/user/{TEST_USER_ID}", headers=headers)
    print(f"Analytics Response: {r.status_code}")
    if r.status_code == 200:
        print("SUCCESS! Data:", json.dumps(r.json(), indent=2))
        
    # 4. Test Unprotected Access (Should Fail)
    print("\n4. Testing Unprotected Access (Expecting 401)")
    try:
        r_unprotected = requests.get(f"{BASE_URL}/analytics/user/{TEST_USER_ID}")
        if r_unprotected.status_code == 401:
            print("SUCCESS! Endpoint is protected.\n")
        else:
            print(f"FAIL! Expected 401, got {r_unprotected.status_code}")
    except Exception as e:
        print(f"Error testing unprotected access: {e}")

    print("5. Testing AI Coach Insights Endpoint")
    try:
        r_insights = requests.get(f"{BASE_URL}/analytics/user/{TEST_USER_ID}/weekly_insights", headers=headers)
        print(f"Insights Response: {r_insights.status_code}")
        if r_insights.status_code == 200:
            print(f"SUCCESS! Data: {json.dumps(r_insights.json(), indent=2)}\n")
        else:
            print(f"Failed with response: {r_insights.text}")
    except Exception as e:
        print(f"Error testing insights endpoint: {e}")

if __name__ == "__main__":
    run_tests()

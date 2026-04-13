"""
Test script to verify the complete authentication flow
"""
import requests
import json

def test_auth_flow():
    base_url = "http://localhost:8000"

    print("Testing complete authentication flow...")
    print(f"Base URL: {base_url}")
    print("-" * 50)

    # Step 1: Register a user
    print("\n1. Testing registration...")
    try:
        response = requests.post(
            f"{base_url}/auth/register",
            json={
                "email": "test@example.com",
                "password": "test1234",
                "full_name": "Test User"
            },
            headers={"Content-Type": "application/json"},
            timeout=10
        )

        print(f"Registration Status Code: {response.status_code}")
        if response.status_code in [200, 201]:
            data = response.json()
            token = data.get('access_token')
            print(f"[OK] Registration successful!")
            print(f"Token: {token[:50]}..." if token else "No token received")
        else:
            print(f"[FAIL] Registration failed: {response.text}")
            return False

    except Exception as e:
        print(f"[FAIL] Registration error: {e}")
        return False

    # Step 2: Login with the same user
    print("\n2. Testing login...")
    try:
        response = requests.post(
            f"{base_url}/auth/login",
            json={
                "email": "test@example.com",
                "password": "test1234"
            },
            headers={"Content-Type": "application/json"},
            timeout=10
        )

        print(f"Login Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            print(f"[OK] Login successful!")
            print(f"Token: {token[:50]}..." if token else "No token received")
        else:
            print(f"[FAIL] Login failed: {response.text}")
            return False

    except Exception as e:
        print(f"[FAIL] Login error: {e}")
        return False

    # Step 3: Test accessing protected chat endpoint
    print("\n3. Testing chat endpoint with authentication...")
    try:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }

        response = requests.post(
            f"{base_url}/chat",
            json={"message": "Hello, I need help"},
            headers=headers,
            timeout=15
        )

        print(f"Chat Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Chat request successful!")
            print(f"Response: {data.get('response', '')[:100]}...")
        else:
            print(f"[FAIL] Chat request failed: {response.text}")

    except Exception as e:
        print(f"[FAIL] Chat request error: {e}")
        return False

    print("\n✅ Authentication flow test completed!")
    return True

if __name__ == "__main__":
    test_auth_flow()

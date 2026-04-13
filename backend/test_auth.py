"""
Quick test script to verify authentication endpoints work
"""
import requests
import json

def test_register():
    base_url = "http://localhost:8000"
    
    print("Testing /auth/register endpoint...")
    print(f"Base URL: {base_url}")
    print("-" * 50)
    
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
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code in [200, 201]:
            data = response.json()
            print(f"\n[OK] Registration successful!")
            print(f"Token: {data.get('access_token', 'N/A')[:50]}...")
            return True
        else:
            print(f"\n[FAIL] Registration failed")
            return False
            
    except requests.exceptions.Timeout:
        print("[FAIL] Request timed out - backend might be hanging")
        return False
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to backend. Is the server running?")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False

if __name__ == "__main__":
    test_register()



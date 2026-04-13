"""
Quick test script for chat endpoint
"""
import requests
import json

def test_chat():
    base_url = "http://localhost:8000"
    
    print("Testing chat endpoint...")
    print("=" * 50)
    
    # First, try to register/login
    try:
        # Register a test user
        register_response = requests.post(
            f"{base_url}/auth/register",
            json={
                "email": "test_chat@example.com",
                "password": "test1234"
            },
            timeout=5
        )
        
        if register_response.status_code == 201:
            token_data = register_response.json()
            token = token_data.get('access_token')
            print(f"[OK] Registered test user")
        else:
            # Try login instead
            login_response = requests.post(
                f"{base_url}/auth/login",
                json={
                    "email": "test_chat@example.com",
                    "password": "test1234"
                },
                timeout=5
            )
            if login_response.status_code == 200:
                token_data = login_response.json()
                token = token_data.get('access_token')
                print(f"[OK] Logged in test user")
            else:
                print(f"[FAIL] Could not authenticate: {login_response.status_code}")
                return
    except Exception as e:
        print(f"[FAIL] Authentication error: {e}")
        return
    
    # Test chat endpoint
    try:
        chat_response = requests.post(
            f"{base_url}/chat",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            json={
                "message": "Hello, I'm feeling anxious"
            },
            timeout=15  # Increased timeout for new features
        )
        
        print(f"Status Code: {chat_response.status_code}")
        
        if chat_response.status_code == 200:
            data = chat_response.json()
            print(f"[OK] Chat endpoint working!")
            print(f"Response: {data.get('response', '')[:100]}...")
            print(f"Intent: {data.get('intent')}")
            print(f"Confidence: {data.get('confidence')}")
        else:
            print(f"[FAIL] Chat failed: {chat_response.status_code}")
            print(f"Response: {chat_response.text}")
            
    except requests.exceptions.Timeout:
        print("[FAIL] Request timed out - backend might be slow or hanging")
    except Exception as e:
        print(f"[FAIL] Error: {e}")

if __name__ == "__main__":
    test_chat()



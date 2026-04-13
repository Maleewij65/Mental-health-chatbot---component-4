"""
Test script to verify backend is accessible
"""
import requests
import sys

def test_backend():
    base_url = "http://localhost:8000"
    
    print("Testing backend connection...")
    print(f"Base URL: {base_url}")
    print("-" * 50)
    
    # Test 1: Health endpoint
    try:
        print("\n[1] Testing /health endpoint...")
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print(f"[OK] Health check passed: {response.json()}")
        else:
            print(f"[FAIL] Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to backend. Is the server running?")
        print("       Run: python main.py")
        return False
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        return False
    
    # Test 2: Chat endpoint
    try:
        print("\n[2] Testing /chat endpoint...")
        response = requests.post(
            f"{base_url}/chat",
            json={"user_id": "test123", "message": "hello"},
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Chat endpoint working!")
            print(f"     Response: {data.get('response', '')[:50]}...")
            print(f"     Intent: {data.get('intent', 'N/A')}")
            print(f"     Mood Score: {data.get('mood_score', 'N/A')}")
        else:
            print(f"[FAIL] Chat endpoint failed: {response.status_code}")
            print(f"       Response: {response.text}")
            return False
    except Exception as e:
        print(f"[FAIL] Error testing chat: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("[OK] All tests passed! Backend is working correctly.")
    print("=" * 50)
    print("\nFor Android Emulator:")
    print("  - App should connect to: http://10.0.2.2:8000")
    print("  - Make sure backend is running: python main.py")
    print("\nFor Physical Device:")
    print("  - Find your IP: ipconfig (Windows) or ifconfig (Mac/Linux)")
    print("  - Update baseUrl in api_service.dart to your IP")
    
    return True

if __name__ == "__main__":
    success = test_backend()
    sys.exit(0 if success else 1)










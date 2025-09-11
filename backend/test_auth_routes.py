# test_auth_routes.py
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"

async def test_auth_endpoints():
    """Test all authentication endpoints"""
    print("Testing Authentication Routes...")
    
    async with httpx.AsyncClient() as client:
        
        # Test health endpoint
        print("\n1. Testing health endpoint...")
        response = await client.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print(f"✅ Health check: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
        
        # Test user registration
        print("\n2. Testing user registration...")
        register_data = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "testPassword123"
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/auth/register",
            json=register_data
        )
        
        if response.status_code == 201:
            user_data = response.json()
            print(f"✅ Registration successful: {user_data['email']}")
        else:
            print(f"❌ Registration failed: {response.status_code}, {response.text}")
            return
        
        # Test duplicate registration (should fail)
        print("\n3. Testing duplicate registration...")
        response = await client.post(
            f"{BASE_URL}/api/v1/auth/register",
            json=register_data
        )
        
        if response.status_code == 409:
            print("✅ Correctly rejected duplicate registration")
        else:
            print(f"❌ Duplicate registration should have failed: {response.status_code}")
        
        # Test user login
        print("\n4. Testing user login...")
        login_data = {
            "email": "test@example.com",
            "password": "testPassword123"
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/auth/login",
            json=login_data
        )
        
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data["access_token"]
            refresh_token = token_data["refresh_token"]
            print(f"✅ Login successful, expires in: {token_data['expires_in']} seconds")
        else:
            print(f"❌ Login failed: {response.status_code}, {response.text}")
            return
        
        # Test wrong password
        print("\n5. Testing login with wrong password...")
        wrong_login = {
            "email": "test@example.com",
            "password": "wrongPassword"
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/auth/login",
            json=wrong_login
        )
        
        if response.status_code == 401:
            print("✅ Correctly rejected wrong password")
        else:
            print(f"❌ Wrong password should have failed: {response.status_code}")
        
        # Test get current user (protected endpoint)
        print("\n6. Testing /auth/me endpoint...")
        headers = {"Authorization": f"Bearer {access_token}"}
        
        response = await client.get(
            f"{BASE_URL}/api/v1/auth/me",
            headers=headers
        )
        
        if response.status_code == 200:
            user_profile = response.json()
            print(f"✅ Profile retrieved: {user_profile['email']}")
        else:
            print(f"❌ Profile retrieval failed: {response.status_code}, {response.text}")
        
        # Test /auth/me without token
        print("\n7. Testing /auth/me without token...")
        response = await client.get(f"{BASE_URL}/api/v1/auth/me")
        
        if response.status_code == 403:  # FastAPI returns 403 for missing auth
            print("✅ Correctly rejected request without token")
        else:
            print(f"❌ Should have rejected request without token: {response.status_code}")
        
        # Test token refresh
        print("\n8. Testing token refresh...")
        refresh_data = {"refresh_token": refresh_token}
        
        response = await client.post(
            f"{BASE_URL}/api/v1/auth/refresh",
            json=refresh_data
        )
        
        if response.status_code == 200:
            new_token_data = response.json()
            print("✅ Token refreshed successfully")
        else:
            print(f"❌ Token refresh failed: {response.status_code}, {response.text}")
        
        # Test logout
        print("\n9. Testing logout...")
        response = await client.post(
            f"{BASE_URL}/api/v1/auth/logout",
            headers=headers
        )
        
        if response.status_code == 200:
            logout_data = response.json()
            print(f"✅ Logout successful: {logout_data['message']}")
        else:
            print(f"❌ Logout failed: {response.status_code}, {response.text}")
        
        # Test Helsinki-NLP translation endpoint
        print("\n10. Testing Helsinki-NLP translation...")
        translate_data = {
            "text": "नमस्ते",
            "save": False
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/translate",
            json=translate_data
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Translation successful: {result['translation']}")
            print(f"✅ Analysis tokens: {len(result['analysis'])}")
        else:
            print(f"❌ Translation failed: {response.status_code}, {response.text}")
        
        # Test translation with authentication (save=True)
        print("\n11. Testing authenticated translation with save...")
        translate_data_auth = {
            "text": "गुरु नमस्कार",
            "save": True
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/translate",
            json=translate_data_auth,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Authenticated translation successful: {result['translation']}")
            print("✅ Translation saved to history")
        else:
            print(f"❌ Authenticated translation failed: {response.status_code}, {response.text}")
        
        # Test translation save without authentication (should fail)
        print("\n12. Testing translation save without authentication...")
        translate_data_no_auth = {
            "text": "धन्यवाद",
            "save": True
        }
        
        response = await client.post(
            f"{BASE_URL}/api/v1/translate",
            json=translate_data_no_auth
        )
        
        if response.status_code == 401:
            print("✅ Correctly rejected save request without authentication")
        else:
            print(f"❌ Should have rejected save without authentication: {response.status_code}")
        
        # Test translation service health
        print("\n13. Testing translation service health...")
        response = await client.get(f"{BASE_URL}/api/v1/translate/health")
        
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Translation service health: {health_data['status']}")
            print(f"   Model: {health_data.get('model', 'N/A')}")
            print(f"   Available: {health_data.get('available', False)}")
        else:
            print(f"❌ Translation service health check failed: {response.status_code}")
        
        # Test supported languages
        print("\n14. Testing supported languages...")
        response = await client.get(f"{BASE_URL}/api/v1/translate/supported-languages")
        
        if response.status_code == 200:
            languages_data = response.json()
            print(f"✅ Supported language pairs: {len(languages_data.get('supported_pairs', []))}")
            print(f"   Default: {languages_data.get('default_source', 'N/A')} → {languages_data.get('default_target', 'N/A')}")
        else:
            print(f"❌ Supported languages check failed: {response.status_code}")
        
        print("\n🎉 All authentication and translation route tests completed!")


if __name__ == "__main__":
    print("Make sure the server is running with: uvicorn app.main:app --reload")
    print("Then run this test...")
    asyncio.run(test_auth_endpoints())

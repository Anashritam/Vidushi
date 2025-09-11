# test_auth_service.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import asyncio
import uuid
from app.db.session import AsyncSessionLocal
from app.services.auth_service import AuthService
from app.schemas.user import UserCreate


async def test_auth_service():
    """Test the authentication service"""
    print("Testing Authentication Service...")
    
    async with AsyncSessionLocal() as db:
        # Test user registration
        print("\n1. Testing user registration...")
        test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
        
        try:
            user = await AuthService.register(
                email=test_email,
                name="Test User",
                password="testPassword123",
                db=db
            )
            print(f"✅ User registered: {user.email} (ID: {user.id})")
        except Exception as e:
            print(f"❌ Registration failed: {e}")
            return
        
        # Test duplicate registration (should fail)
        print("\n2. Testing duplicate registration...")
        try:
            await AuthService.register(
                email=test_email,
                name="Duplicate User",
                password="anotherPassword123",
                db=db
            )
            print("❌ Duplicate registration should have failed")
        except Exception as e:
            print(f"✅ Correctly prevented duplicate registration: {type(e).__name__}")
        
        # Test authentication with correct credentials
        print("\n3. Testing authentication (correct credentials)...")
        try:
            auth_user = await AuthService.authenticate(
                email=test_email,
                password="testPassword123",
                db=db
            )
            print(f"✅ Authentication successful: {auth_user.email}")
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return
        
        # Test authentication with wrong password
        print("\n4. Testing authentication (wrong password)...")
        try:
            await AuthService.authenticate(
                email=test_email,
                password="wrongPassword",
                db=db
            )
            print("❌ Authentication should have failed")
        except Exception as e:
            print(f"✅ Correctly rejected wrong password: {type(e).__name__}")
        
        # Test token creation
        print("\n5. Testing token creation...")
        try:
            tokens = AuthService.create_tokens(user.id)
            print(f"✅ Tokens created:")
            print(f"   Access token: {tokens.access_token[:50]}...")
            print(f"   Refresh token: {tokens.refresh_token[:50]}...")
            print(f"   Expires in: {tokens.expires_in} seconds")
        except Exception as e:
            print(f"❌ Token creation failed: {e}")
            return
        
        # Test token refresh
        print("\n6. Testing token refresh...")
        try:
            refreshed = await AuthService.refresh_access_token(
                refresh_token=tokens.refresh_token,
                db=db
            )
            print(f"✅ Token refreshed:")
            print(f"   New access token: {refreshed.access_token[:50]}...")
        except Exception as e:
            print(f"❌ Token refresh failed: {e}")
        
        # Test get user by ID
        print("\n7. Testing get user by ID...")
        try:
            retrieved_user = await AuthService.get_user_by_id(user.id, db)
            if retrieved_user:
                print(f"✅ User retrieved: {retrieved_user.email}")
            else:
                print("❌ User not found")
        except Exception as e:
            print(f"❌ Get user failed: {e}")
        
        print("\n🎉 Auth service tests completed!")


if __name__ == "__main__":
    asyncio.run(test_auth_service())

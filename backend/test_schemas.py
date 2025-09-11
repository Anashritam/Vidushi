# test_schemas.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime
import uuid
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.schemas.auth import LoginInput, Token, RefreshInput, RefreshOutput, RegisterOutput


def test_user_schemas():
    """Test user schema validation"""
    print("Testing User Schemas...")
    
    # Test UserCreate
    user_create_data = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "password": "securePassword123"
    }
    user_create = UserCreate(**user_create_data)
    print(f"✅ UserCreate: {user_create.model_dump()}")
    
    # Test UserRead
    user_read_data = {
        "id": uuid.uuid4(),
        "name": "John Doe",
        "email": "john.doe@example.com",
        "is_active": True,
        "created_at": datetime.utcnow()
    }
    user_read = UserRead(**user_read_data)
    print(f"✅ UserRead: {user_read.model_dump()}")
    
    # Test UserUpdate
    user_update_data = {"name": "Jane Doe"}
    user_update = UserUpdate(**user_update_data)
    print(f"✅ UserUpdate: {user_update.model_dump()}")
    
    print()


def test_auth_schemas():
    """Test authentication schema validation"""
    print("Testing Auth Schemas...")
    
    # Test LoginInput
    login_data = {
        "email": "john.doe@example.com",
        "password": "securePassword123"
    }
    login_input = LoginInput(**login_data)
    print(f"✅ LoginInput: {login_input.model_dump()}")
    
    # Test Token
    token_data = {
        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.test",
        "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.refresh",
        "token_type": "bearer",
        "expires_in": 900
    }
    token = Token(**token_data)
    print(f"✅ Token: {token.model_dump()}")
    
    # Test RefreshInput
    refresh_input_data = {
        "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.refresh"
    }
    refresh_input = RefreshInput(**refresh_input_data)
    print(f"✅ RefreshInput: {refresh_input.model_dump()}")
    
    # Test RefreshOutput
    refresh_output_data = {
        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.new_access",
        "expires_in": 900
    }
    refresh_output = RefreshOutput(**refresh_output_data)
    print(f"✅ RefreshOutput: {refresh_output.model_dump()}")
    
    print()


def test_validation_errors():
    """Test validation error cases"""
    print("Testing Validation Errors...")
    
    # Test invalid email
    try:
        UserCreate(name="John", email="invalid-email", password="password123")
        print("❌ Should have failed for invalid email")
    except Exception as e:
        print(f"✅ Correctly caught invalid email: {type(e).__name__}")
    
    # Test short password
    try:
        UserCreate(name="John", email="john@example.com", password="short")
        print("❌ Should have failed for short password")
    except Exception as e:
        print(f"✅ Correctly caught short password: {type(e).__name__}")
    
    # Test short name
    try:
        UserCreate(name="J", email="john@example.com", password="password123")
        print("❌ Should have failed for short name")
    except Exception as e:
        print(f"✅ Correctly caught short name: {type(e).__name__}")
    
    print()


if __name__ == "__main__":
    test_user_schemas()
    test_auth_schemas()
    test_validation_errors()
    print("🎉 All schema tests completed!")

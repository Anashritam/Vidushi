# test_security.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.core.security import (
    hash_password, 
    verify_password, 
    create_access_token, 
    create_refresh_token, 
    decode_token,
    get_token_subject,
    verify_token_type
)
import uuid

def test_password_hashing():
    """Test password hashing and verification"""
    print("Testing password hashing...")
    
    password = "test123"
    hashed = hash_password(password)
    
    print(f"Original password: {password}")
    print(f"Hashed password: {hashed}")
    
    # Verify correct password
    is_valid = verify_password(password, hashed)
    print(f"Password verification (correct): {is_valid}")
    
    # Verify incorrect password
    is_invalid = verify_password("wrong123", hashed)
    print(f"Password verification (incorrect): {is_invalid}")
    
    assert is_valid == True
    assert is_invalid == False
    print("✅ Password hashing tests passed!\n")

def test_jwt_tokens():
    """Test JWT token creation and decoding"""
    print("Testing JWT tokens...")
    
    user_id = str(uuid.uuid4())
    print(f"Test user ID: {user_id}")
    
    # Create access token
    access_token = create_access_token(user_id)
    print(f"Access token: {access_token[:50]}...")
    
    # Create refresh token
    refresh_token = create_refresh_token(user_id)
    print(f"Refresh token: {refresh_token[:50]}...")
    
    # Decode access token
    access_payload = decode_token(access_token)
    print(f"Access token payload: {access_payload}")
    
    # Decode refresh token
    refresh_payload = decode_token(refresh_token)
    print(f"Refresh token payload: {refresh_payload}")
    
    # Test subject extraction
    subject = get_token_subject(access_token)
    print(f"Extracted subject: {subject}")
    
    # Test token type verification
    is_access = verify_token_type(access_token, "access")
    is_refresh = verify_token_type(refresh_token, "refresh")
    
    print(f"Access token type verification: {is_access}")
    print(f"Refresh token type verification: {is_refresh}")
    
    assert subject == user_id
    assert is_access == True
    assert is_refresh == True
    assert access_payload["type"] == "access"
    assert refresh_payload["type"] == "refresh"
    print("✅ JWT token tests passed!\n")

if __name__ == "__main__":
    test_password_hashing()
    test_jwt_tokens()
    print("🎉 All security tests completed successfully!")

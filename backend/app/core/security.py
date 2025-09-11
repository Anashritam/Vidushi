from datetime import datetime, timedelta
from typing import Any, Dict, Optional, Union
from uuid import UUID

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT algorithm
ALGORITHM = "HS256"


def hash_password(plain_password: str) -> str:
    """
    Hash a plain text password using bcrypt.
    
    Args:
        plain_password: The plain text password to hash
        
    Returns:
        The hashed password string
    """
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a hashed password.
    
    Args:
        plain_password: The plain text password to verify
        hashed_password: The stored hashed password
        
    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: Union[str, UUID], expires_minutes: Optional[int] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        subject: The subject (usually user ID) to encode in the token
        expires_minutes: Token expiry in minutes (uses default if not provided)
        
    Returns:
        Encoded JWT token string
    """
    if expires_minutes is None:
        expires_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
    
    # Convert UUID to string if necessary
    subject_str = str(subject) if isinstance(subject, UUID) else subject
    
    to_encode = {
        "exp": expire,
        "sub": subject_str,
        "type": "access"
    }
    
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(subject: Union[str, UUID], expires_minutes: Optional[int] = None) -> str:
    """
    Create a JWT refresh token.
    
    Args:
        subject: The subject (usually user ID) to encode in the token
        expires_minutes: Token expiry in minutes (uses default if not provided)
        
    Returns:
        Encoded JWT token string
    """
    if expires_minutes is None:
        expires_minutes = settings.REFRESH_TOKEN_EXPIRE_MINUTES
    
    expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
    
    # Convert UUID to string if necessary
    subject_str = str(subject) if isinstance(subject, UUID) else subject
    
    to_encode = {
        "exp": expire,
        "sub": subject_str,
        "type": "refresh"
    }
    
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Dict[str, Any]:
    """
    Decode and validate a JWT token.
    
    Args:
        token: The JWT token to decode
        
    Returns:
        Dictionary containing the token payload
        
    Raises:
        JWTError: If token is invalid, expired, or malformed
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        raise JWTError(f"Token validation failed: {str(e)}")


def get_token_subject(token: str) -> Optional[str]:
    """
    Extract the subject from a JWT token.
    
    Args:
        token: The JWT token
        
    Returns:
        The subject string if valid, None if invalid
    """
    try:
        payload = decode_token(token)
        return payload.get("sub")
    except JWTError:
        return None


def verify_token_type(token: str, expected_type: str) -> bool:
    """
    Verify that a token is of the expected type (access/refresh).
    
    Args:
        token: The JWT token to verify
        expected_type: Expected token type ("access" or "refresh")
        
    Returns:
        True if token type matches, False otherwise
    """
    try:
        payload = decode_token(token)
        return payload.get("type") == expected_type
    except JWTError:
        return False


def is_token_expired(token: str) -> bool:
    """
    Check if a token is expired.
    
    Args:
        token: The JWT token to check
        
    Returns:
        True if expired, False if still valid
    """
    try:
        payload = decode_token(token)
        exp_timestamp = payload.get("exp")
        if exp_timestamp:
            exp_datetime = datetime.fromtimestamp(exp_timestamp)
            return datetime.utcnow() > exp_datetime
        return True  # No expiry means invalid
    except JWTError:
        return True  # Invalid token is considered expired

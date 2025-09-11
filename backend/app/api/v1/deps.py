# backend/app/api/v1/deps.py
from typing import AsyncGenerator
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError

from app.db.session import get_db
from app.core.security import decode_token, verify_token_type
from app.models.user import User
from app.services.auth_service import get_current_user_by_id

# Security scheme for JWT tokens
security = HTTPBearer()


async def get_database() -> AsyncGenerator[AsyncSession, None]:
    """
    Database dependency for FastAPI routes.
    Yields an async database session.
    """
    async for session in get_db():
        yield session


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_database)
) -> User:
    """
    Dependency to get current user from Authorization Bearer token.
    
    Args:
        credentials: HTTP authorization credentials containing the Bearer token
        db: Database session
        
    Returns:
        Current authenticated user
        
    Raises:
        HTTPException: If token is invalid, expired, or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Get the token from credentials
        token = credentials.credentials
        
        # Verify it's an access token
        if not verify_token_type(token, "access"):
            raise credentials_exception
        
        # Decode the token to get user ID
        payload = decode_token(token)
        user_id_str = payload.get("sub")
        
        if user_id_str is None:
            raise credentials_exception
            
        # Convert to UUID
        try:
            user_id = UUID(user_id_str)
        except ValueError:
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception
    
    # Get user from database
    user = await get_current_user_by_id(user_id, db)
    if user is None:
        raise credentials_exception
        
    return user


# Optional dependency for endpoints that work with or without auth
async def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_database)
) -> User | None:
    """
    Optional dependency to get current user (returns None if not authenticated).
    Useful for endpoints that work differently for authenticated vs anonymous users.
    """
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None

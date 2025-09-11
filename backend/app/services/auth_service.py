from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_token_type,
    get_token_subject,
)
from app.core.config import settings
from app.models.user import User
from app.models.token import RefreshToken  # Optional for rotation
from app.schemas.user import UserCreate, UserRead
from app.schemas.auth import Token, RefreshOutput


class AuthenticationError(Exception):
    """Custom exception for authentication errors"""
    pass


class AuthService:
    """Authentication service handling user registration, login, and token management"""

    @staticmethod
    async def register(email: str, name: str, password: str, db: AsyncSession) -> User:
        """
        Register a new user with email uniqueness check and password hashing.

        Args:
            email: User's email address
            name: User's full name
            password: Plain text password
            db: Database session

        Returns:
            Created User model

        Raises:
            HTTPException: If email already exists (409) or on unexpected failure (500)
        """
        # Fast path: pre-check for existing email (uses unique index)
        result = await db.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered",
            )

        # Create and persist user
        new_user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            is_active=True,
            created_at=datetime.utcnow(),
        )
        db.add(new_user)
        try:
            await db.commit()
            await db.refresh(new_user)
            return new_user
        except IntegrityError:
            # Race-condition safe handling: unique constraint still guarantees no duplicates
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered",
            )
        except Exception:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user account",
            )

    @staticmethod
    async def authenticate(email: str, password: str, db: AsyncSession) -> Optional[User]:
        """
        Authenticate user with email and password.

        Returns:
            User model if authentication successful

        Raises:
            HTTPException: 401 if invalid, 500 on unexpected errors
        """
        try:
            result = await db.execute(select(User).where(User.email == email))
            user = result.scalar_one_or_none()

            # Existence and active check
            if not user or not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password",
                )

            # Password verification
            if not verify_password(password, user.password_hash):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password",
                )

            return user

        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication failed",
            )

    @staticmethod
    def create_tokens(user_id: UUID) -> Token:
        """
        Create access and refresh tokens for a user.

        Returns:
            Token payload with access_token, refresh_token, token_type, expires_in (seconds)
        """
        access_token = create_access_token(
            subject=user_id,
            expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )
        refresh_token = create_refresh_token(
            subject=user_id,
            expires_minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES,
        )
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    @staticmethod
    async def refresh_access_token(refresh_token: str, db: AsyncSession) -> RefreshOutput:
        """
        Refresh access token using a valid refresh token (stateless MVP).

        Returns:
            RefreshOutput with new access token (and same refresh token)
        """
        try:
            # Validate token type
            if not verify_token_type(refresh_token, "refresh"):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type",
                )

            # Extract subject
            user_id_str = get_token_subject(refresh_token)
            if not user_id_str:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token",
                )

            # Convert to UUID
            try:
                user_id = UUID(user_id_str)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid user identifier in token",
                )

            # Check user still active
            result = await db.execute(
                select(User).where(User.id == user_id, User.is_active == True)  # noqa: E712
            )
            user = result.scalar_one_or_none()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive",
                )

            # Issue new access token
            new_access_token = create_access_token(
                subject=user_id,
                expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
            )

            return RefreshOutput(
                access_token=new_access_token,
                refresh_token=refresh_token,  # same token for MVP
                token_type="bearer",
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            )

        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to refresh token",
            )

    @staticmethod
    async def get_user_by_id(user_id: UUID, db: AsyncSession) -> Optional[User]:
        """
        Get user by ID for token validation.
        """
        try:
            result = await db.execute(
                select(User).where(User.id == user_id, User.is_active == True)  # noqa: E712
            )
            return result.scalar_one_or_none()
        except Exception:
            return None

    # Optional: rotating refresh token flow using DB-backed RefreshToken
    @staticmethod
    async def refresh_with_rotation(refresh_token: str, db: AsyncSession) -> RefreshOutput:
        """
        Refresh access token with refresh token rotation and persistence.

        Note:
        - Requires a RefreshToken table and rotation policy.
        - Use in production; for MVP, prefer refresh_access_token (stateless).
        """
        try:
            if not verify_token_type(refresh_token, "refresh"):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type",
                )

            payload = decode_token(refresh_token)
            user_id = UUID(payload["sub"])

            # Check that a matching, not-revoked, not-expired refresh token exists
            # This assumes you persist a hash of the refresh token.
            token_hash = hash_password(refresh_token)
            result = await db.execute(
                select(RefreshToken).where(
                    RefreshToken.user_id == user_id,
                    RefreshToken.token_hash == token_hash,
                    RefreshToken.revoked_at.is_(None),
                    RefreshToken.expires_at > datetime.utcnow(),
                )
            )
            stored_token = result.scalar_one_or_none()
            if not stored_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Refresh token not found or revoked",
                )

            # Ensure user still active
            user = await AuthService.get_user_by_id(user_id, db)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive",
                )

            # Revoke old refresh token
            stored_token.revoked_at = datetime.utcnow()

            # Create new tokens
            new_access_token = create_access_token(
                subject=user_id,
                expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
            )
            new_refresh_token = create_refresh_token(
                subject=user_id,
                expires_minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES,
            )

            # Store new refresh token hash
            new_token_record = RefreshToken(
                user_id=user_id,
                token_hash=hash_password(new_refresh_token),
                expires_at=datetime.utcnow() + timedelta(
                    minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES
                ),
                created_at=datetime.utcnow(),
            )
            db.add(new_token_record)

            await db.commit()

            return RefreshOutput(
                access_token=new_access_token,
                refresh_token=new_refresh_token,
                token_type="bearer",
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            )

        except HTTPException:
            await db.rollback()
            raise
        except Exception:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to refresh token",
            )


# Convenience functions for thin routers

auth_service = AuthService()


async def register_user(user_data: UserCreate, db: AsyncSession) -> User:
    """Convenience function for user registration"""
    return await auth_service.register(
        email=user_data.email,
        name=user_data.name,
        password=user_data.password,
        db=db,
    )


async def authenticate_user(email: str, password: str, db: AsyncSession) -> Optional[User]:
    """Convenience function for user authentication"""
    return await auth_service.authenticate(email, password, db)


def create_user_tokens(user_id: UUID) -> Token:
    """Convenience function for token creation"""
    return auth_service.create_tokens(user_id)


async def refresh_user_token(refresh_token: str, db: AsyncSession) -> RefreshOutput:
    """Convenience function for token refresh (stateless)"""
    return await auth_service.refresh_access_token(refresh_token, db)


async def get_current_user_by_id(user_id: UUID, db: AsyncSession) -> Optional[User]:
    """Convenience function for getting current user"""
    return await auth_service.get_user_by_id(user_id, db)

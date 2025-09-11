# backend/app/api/v1/routes/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_database, get_current_user
from app.schemas.user import UserCreate, UserRead
from app.schemas.auth import (
    LoginInput, 
    Token, 
    RefreshInput, 
    RefreshOutput, 
    RegisterOutput,
    ErrorResponse,
    MessageResponse
)
from app.services.auth_service import (
    register_user,
    authenticate_user,
    create_user_tokens,
    refresh_user_token
)

router = APIRouter()


@router.post(
    "/register",
    response_model=RegisterOutput,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse, "description": "Email already registered"},
        400: {"model": ErrorResponse, "description": "Validation error"},
    },
    summary="Register new user",
    description="Create a new user account with email, name, and password. Email must be unique."
)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_database)
) -> RegisterOutput:
    """
    Register a new user account.
    
    - **name**: User's full name (2-100 characters)
    - **email**: Valid email address (must be unique)
    - **password**: Password (8-128 characters)
    
    Returns the created user data (without password).
    """
    try:
        # Use auth service to register user
        user = await register_user(user_data, db)
        
        # Convert SQLAlchemy model to Pydantic model for response
        return RegisterOutput.model_validate(user)
        
    except HTTPException:
        # Re-raise HTTP exceptions from service layer
        raise
    except Exception as e:
        # Catch any unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@router.post(
    "/login",
    response_model=Token,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
        400: {"model": ErrorResponse, "description": "Validation error"},
    },
    summary="User login",
    description="Authenticate user with email and password. Returns access and refresh tokens."
)
async def login(
    login_data: LoginInput,
    db: AsyncSession = Depends(get_database)
) -> Token:
    """
    Authenticate user and return JWT tokens.
    
    - **email**: User's email address
    - **password**: User's password
    
    Returns:
    - **access_token**: Short-lived token for API access
    - **refresh_token**: Long-lived token for getting new access tokens
    - **token_type**: Always "bearer"
    - **expires_in**: Access token expiry time in seconds
    """
    try:
        # Authenticate user
        user = await authenticate_user(login_data.email, login_data.password, db)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Create tokens
        tokens = create_user_tokens(user.id)
        return tokens
        
    except HTTPException:
        # Re-raise HTTP exceptions from service layer
        raise
    except Exception as e:
        # Catch any unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post(
    "/refresh",
    response_model=RefreshOutput,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid or expired refresh token"},
        400: {"model": ErrorResponse, "description": "Validation error"},
    },
    summary="Refresh access token",
    description="Get a new access token using a valid refresh token."
)
async def refresh_token(
    refresh_data: RefreshInput,
    db: AsyncSession = Depends(get_database)
) -> RefreshOutput:
    """
    Refresh access token using refresh token.
    
    - **refresh_token**: Valid refresh token received from login
    
    Returns:
    - **access_token**: New access token
    - **refresh_token**: Refresh token (same or new if rotation enabled)
    - **token_type**: Always "bearer"
    - **expires_in**: New access token expiry time in seconds
    """
    try:
        # Use auth service to refresh token
        new_tokens = await refresh_user_token(refresh_data.refresh_token, db)
        return new_tokens
        
    except HTTPException:
        # Re-raise HTTP exceptions from service layer
        raise
    except Exception as e:
        # Catch any unexpected errors
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token refresh failed"
        )


@router.get(
    "/me",
    response_model=UserRead,
    responses={
        401: {"model": ErrorResponse, "description": "Invalid or expired access token"},
    },
    summary="Get current user profile",
    description="Get the profile information of the currently authenticated user."
)
async def get_me(
    current_user: UserRead = Depends(get_current_user)
) -> UserRead:
    """
    Get current user profile.
    
    Requires valid access token in Authorization header:
    `Authorization: Bearer <access_token>`
    
    Returns the current user's profile information.
    """
    # Convert SQLAlchemy model to Pydantic model for response
    return UserRead.model_validate(current_user)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="User logout",
    description="Logout user (client-side token removal for stateless JWT)"
)
async def logout(
    current_user: UserRead = Depends(get_current_user)
) -> MessageResponse:
    """
    Logout user.
    
    For stateless JWT tokens, this is primarily a client-side operation.
    The client should remove the tokens from storage.
    
    In production with token rotation/blacklisting, this endpoint
    would revoke the refresh token in the database.
    """
    # For stateless JWT, logout is handled client-side
    # In production, you might want to blacklist the refresh token
    return MessageResponse(message="Successfully logged out")

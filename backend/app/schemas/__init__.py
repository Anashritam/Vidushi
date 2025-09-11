# backend/app/schemas/__init__.py
from .auth import (
    LoginInput,
    Token,
    RefreshInput,
    RefreshOutput,
    RegisterOutput,
    ErrorResponse,
    MessageResponse,
)
from .user import (
    UserCreate,
    UserRead,
    UserUpdate,
    UserBase,
)

__all__ = [
    # Auth schemas
    "LoginInput",
    "Token",
    "RefreshInput",
    "RefreshOutput",
    "RegisterOutput",
    "ErrorResponse",
    "MessageResponse",
    # User schemas
    "UserCreate",
    "UserRead",
    "UserUpdate",
    "UserBase",
]

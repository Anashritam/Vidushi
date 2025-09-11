from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    """Base user model with common fields"""
    name: str = Field(..., min_length=2, max_length=100, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")


class UserCreate(UserBase):
    """Schema for user registration/creation"""
    password: str = Field(
        ..., 
        min_length=8, 
        max_length=128, 
        description="User password (8-128 characters)",
        examples=["mySecurePassword123"]
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "password": "mySecurePassword123"
            }
        }
    )


class UserRead(UserBase):
    """Schema for reading user data (excludes password)"""
    id: UUID = Field(..., description="User's unique identifier")
    is_active: bool = Field(..., description="Whether the user account is active")
    created_at: datetime = Field(..., description="When the user account was created")

    model_config = ConfigDict(
        from_attributes=True,  # For SQLAlchemy model conversion
        json_schema_extra={
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "John Doe",
                "email": "john.doe@example.com",
                "is_active": True,
                "created_at": "2025-01-18T00:00:00Z"
            }
        }
    )


class UserUpdate(BaseModel):
    """Schema for updating user data (all fields optional)"""
    name: Optional[str] = Field(None, min_length=2, max_length=100, description="User's full name")
    email: Optional[EmailStr] = Field(None, description="User's email address")
    is_active: Optional[bool] = Field(None, description="Whether the user account is active")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Jane Doe",
                "email": "jane.doe@example.com",
                "is_active": True
            }
        }
    )

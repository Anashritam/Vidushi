from pydantic import BaseModel, Field, constr
from typing import List, Optional, Any
from datetime import datetime


class TranslationCreate(BaseModel):
    """Schema for creating a new translation request"""
    text: constr(min_length=1, max_length=10000) = Field(
        ..., 
        description="Input text to translate, max 10,000 characters"
    )
    save: bool = Field(
        default=False, 
        description="Whether to save the translation to history"
    )


class TokenAnalysisItem(BaseModel):
    """Schema for individual token analysis"""
    token: str = Field(..., description="The token text")
    length: int = Field(..., description="Length of the token")
    is_alpha: bool = Field(..., description="Whether token contains only alphabetic characters")
    is_digit: bool = Field(default=False, description="Whether token contains only digits")
    lang_hint: Optional[str] = Field(default=None, description="Detected language hint (sa/en/hi)")
    token_type: str = Field(default="word", description="Type of token (word, punctuation, number)")


class TranslationResponse(BaseModel):
    """Schema for translation API response"""
    translation: str = Field(..., description="The translated/processed text")
    analysis: List[TokenAnalysisItem] = Field(..., description="Per-token analysis")


class TranslationRead(BaseModel):
    """Schema for reading saved translations from database"""
    id: str = Field(..., description="Translation unique identifier")
    user_id: Optional[str] = Field(None, description="ID of user who created this translation")
    input_text: str = Field(..., description="Original input text")
    output_text: str = Field(..., description="Translated/processed output text")
    analysis: Any = Field(..., description="JSON analysis data")
    source_lang: str = Field(default="sa", description="Source language code")
    target_lang: str = Field(default="en", description="Target language code")
    created_at: datetime = Field(..., description="When the translation was created")

    class Config:
        from_attributes = True  # For SQLAlchemy model compatibility


class TranslationList(BaseModel):
    """Schema for paginated translation list response"""
    items: List[TranslationRead] = Field(..., description="List of translations")
    total: int = Field(..., description="Total number of translations")
    page: int = Field(default=1, description="Current page number")
    size: int = Field(default=10, description="Page size")
    pages: int = Field(..., description="Total number of pages")


# Export schemas for easy importing
__all__ = [
    "TranslationCreate",
    "TranslationResponse", 
    "TranslationRead",
    "TranslationList",
    "TokenAnalysisItem"
]

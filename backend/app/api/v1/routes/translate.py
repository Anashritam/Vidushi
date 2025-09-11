from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.translation import TranslationCreate, TranslationResponse
from app.api.v1.deps import get_current_user_optional, get_database
from app.models.user import User
from app.services.translateservice import translate_service, TranslateService

router = APIRouter()

@router.post("/translate", response_model=TranslationResponse)
async def translate_text(
    request: TranslationCreate,
    source_lang: str = Query(default="sa", description="Source language code"),
    target_lang: str = Query(default="en", description="Target language code"),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_database)
) -> TranslationResponse:
    """
    Translate Sanskrit text to English using Helsinki-NLP model.
    
    - **text**: Sanskrit text to translate (max 10,000 characters)
    - **save**: Whether to save translation to history (requires authentication)
    - **source_lang**: Source language (default: 'sa' for Sanskrit)
    - **target_lang**: Target language (default: 'en' for English)
    
    Returns:
    - **translation**: The translated text
    - **analysis**: Token analysis with grammatical information
    """
    try:
        # Validate input size
        TranslateService.validate_input_size(request.text)
        
        # Get user ID for saving (only if user is authenticated)
        user_id = str(current_user.id) if current_user else None
        
        # Check if save is requested but user is not authenticated
        if request.save and not current_user:
            raise HTTPException(
                status_code=status.HTTP401_UNAUTHORIZED,
                detail="Authentication required to save translations"
            )
        
        # Translate with Helsinki-NLP model
        result = await translate_service.translate(
            db=db,
            user_id=user_id,
            text=request.text,
            save=request.save,
            source_lang=source_lang,
            target_lang=target_lang
        )
        
        return TranslationResponse(
            translation=result["translation"],
            analysis=result["analysis"]
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (like validation errors, auth errors)
        raise
    except Exception as e:
        # Handle unexpected errors
        raise HTTPException(
            status_code=status.HTTP500_INTERNAL_SERVER_ERROR,
            detail=f"Translation service error: {str(e)}"
        )

@router.get("/translate/health")
async def translation_service_health():
    """
    Check if the translation service is available.
    
    Returns service status and model information.
    """
    try:
        # Try to initialize the model manager to check if service is available
        await translate_service.model_manager.load_model()
        
        return {
            "status": "healthy",
            "model": "Helsinki-NLP/opus-mt-sa-en",
            "service": "translation",
            "available": True
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "model": "Helsinki-NLP/opus-mt-sa-en",
            "service": "translation", 
            "available": False,
            "error": str(e)
        }

@router.get("/translate/supported-languages")
async def get_supported_languages():
    """
    Get list of supported language pairs for translation.
    
    Returns available source and target languages.
    """
    return {
        "supported_pairs": [
            {
                "source": "sa",
                "source_name": "Sanskrit",
                "target": "en", 
                "target_name": "English",
                "model": "Helsinki-NLP/opus-mt-sa-en"
            }
        ],
        "default_source": "sa",
        "default_target": "en"
    }

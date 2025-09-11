import re
import json
import uuid
import asyncio
import logging
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime
from fastapi import HTTPException, status

# Helsinki-NLP model imports
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from app.schemas.translation import TokenAnalysisItem
from app.models.translation import Translation
from app.core.config import settings

logger = logging.getLogger(__name__)

class ModelManager:
    """Singleton class to manage Helsinki-NLP model loading and caching"""
    _instance = None
    _model = None
    _tokenizer = None
    _model_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def load_model(self):
        """Load the Helsinki-NLP model and tokenizer"""
        if self._model_loaded:
            return
            
        try:
            logger.info(f"Loading model: {settings.TRANSLATION_MODEL}")
            
            # Load in executor to avoid blocking
            loop = asyncio.get_event_loop()
            
            def _load():
                tokenizer = AutoTokenizer.from_pretrained(
                    settings.TRANSLATION_MODEL,
                    cache_dir=settings.MODEL_CACHE_DIR
                )
                model = AutoModelForSeq2SeqLM.from_pretrained(
                    settings.TRANSLATION_MODEL,
                    cache_dir=settings.MODEL_CACHE_DIR
                )
                
                # Move to specified device
                device = torch.device(settings.MODEL_DEVICE)
                model = model.to(device)
                
                return tokenizer, model
            
            self._tokenizer, self._model = await loop.run_in_executor(None, _load)
            self._model_loaded = True
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise HTTPException(
                status_code=status.HTTP503_SERVICE_UNAVAILABLE,
                detail=f"Translation service unavailable: {str(e)}"
            )
    
    async def translate_text(self, text: str) -> str:
        """Translate text using the loaded model"""
        await self.load_model()
        
        try:
            loop = asyncio.get_event_loop()
            
            def _translate():
                # Tokenize input
                inputs = self._tokenizer(
                    text,
                    return_tensors="pt",
                    padding=True,
                    truncation=True,
                    max_length=settings.MODEL_MAX_LENGTH
                ).to(self._model.device)
                
                # Generate translation
                with torch.no_grad():
                    outputs = self._model.generate(
                        inputs["input_ids"],
                        max_length=settings.MODEL_MAX_LENGTH,
                        num_beams=settings.MODEL_NUM_BEAMS,
                        early_stopping=True,
                        temperature=0.7,
                        do_sample=False
                    )
                
                # Decode output
                translated = self._tokenizer.decode(outputs[0], skip_special_tokens=True)
                return translated.strip()
            
            # Run translation with timeout
            result = await asyncio.wait_for(
                loop.run_in_executor(None, _translate),
                timeout=settings.MODEL_TIMEOUT
            )
            
            return result
            
        except asyncio.TimeoutError:
            logger.error("Translation timeout")
            raise HTTPException(
                status_code=status.HTTP408_REQUEST_TIMEOUT,
                detail="Translation request timed out"
            )
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP500_INTERNAL_SERVER_ERROR,
                detail=f"Translation failed: {str(e)}"
            )

class TranslateService:
    """Translation service with Helsinki-NLP integration"""
    
    # Keep existing hardcoded lookup for language hints
    COMMON_TERMS_LOOKUP = {
        # Sanskrit terms
        "namaste": "sa",
        "namaskar": "sa", 
        "dhanyavad": "sa",
        "guru": "sa",
        "yoga": "sa",
        "dharma": "sa",
        "karma": "sa",
        # English terms
        "hello": "en",
        "world": "en",
        "good": "en",
        # Add more as needed
    }
    
    def __init__(self):
        self.model_manager = ModelManager()
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """Deterministic text normalization"""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text.strip())
    
    @staticmethod
    def tokenize(text: str) -> List[str]:
        """Simple tokenization for analysis"""
        if not text:
            return []
        tokens = [token for token in text.split() if token.strip()]
        return tokens
    
    @classmethod
    def analyze_tokens(cls, tokens: List[str]) -> List[TokenAnalysisItem]:
        """Generate deterministic analysis for tokens"""
        analysis = []
        
        for token in tokens:
            token_lower = token.lower()
            lang_hint = cls.COMMON_TERMS_LOOKUP.get(token_lower)
            
            # Determine token type
            if token.isalpha():
                token_type = "word"
            elif token.isdigit():
                token_type = "number"
            elif re.match(r'[^\w\s]', token):
                token_type = "punctuation"
            else:
                token_type = "mixed"
            
            item = TokenAnalysisItem(
                token=token,
                length=len(token),
                isalpha=token.isalpha(),
                isdigit=token.isdigit(),
                langhint=lang_hint,
                tokentype=token_type
            )
            analysis.append(item)
        
        return analysis
    
    @staticmethod
    async def save_translation(
        db: AsyncSession,
        user_id: Optional[str],
        input_text: str,
        output_text: str,
        analysis: List[TokenAnalysisItem],
        source_lang: str = "sa",
        target_lang: str = "en"
    ) -> Translation:
        """Save translation to database"""
        try:
            # Convert analysis to serializable format
            analysis_serializable = []
            for item in analysis:
                if hasattr(item, 'model_dump'):  # Pydantic v2
                    analysis_serializable.append(item.model_dump())
                elif hasattr(item, 'dict'):  # Pydantic v1
                    analysis_serializable.append(item.dict())
                else:
                    analysis_serializable.append(dict(item))
            
            translation = Translation(
                id=uuid.uuid4(),
                user_id=uuid.UUID(user_id) if user_id else None,
                input_text=input_text,
                output_text=output_text,
                analysis=analysis_serializable,
                source_lang=source_lang,
                target_lang=target_lang,
                created_at=datetime.utcnow()
            )
            
            db.add(translation)
            await db.commit()
            await db.refresh(translation)
            return translation
            
        except SQLAlchemyError as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save translation: {str(e)}"
            )
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP500_INTERNAL_SERVER_ERROR,
                detail="Failed to save translation"
            )
    
    async def translate(
        self,
        db: AsyncSession,
        user_id: Optional[str],
        text: str,
        save: bool = False,
        source_lang: str = "sa",
        target_lang: str = "en"
    ) -> Dict[str, Any]:
        """Main translation method with Helsinki-NLP integration"""
        try:
            # Step 1: Normalize input
            normalized_text = self.normalize_text(text)
            
            # Step 2: Tokenize for analysis
            tokens = self.tokenize(normalized_text)
            
            # Step 3: Generate analysis (keep deterministic for UI)
            analysis = self.analyze_tokens(tokens)
            
            # Step 4: Translate using Helsinki-NLP model
            try:
                translated_text = await self.model_manager.translate_text(normalized_text)
            except HTTPException:
                # Re-raise HTTP exceptions
                raise
            except Exception as e:
                logger.warning(f"Model translation failed, using fallback: {e}")
                # Fallback to normalized input
                translated_text = normalized_text
            
            # Step 5: Optional persistence
            if save and user_id:
                await self.save_translation(
                    db=db,
                    user_id=user_id,
                    input_text=text,
                    output_text=translated_text,
                    analysis=analysis,
                    source_lang=source_lang,
                    target_lang=target_lang
                )
            
            return {
                "translation": translated_text,
                "analysis": [
                    item.model_dump() if hasattr(item, 'model_dump') 
                    else item.dict() if hasattr(item, 'dict') 
                    else dict(item) 
                    for item in analysis
                ]
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Translation processing failed: {e}")
            raise HTTPException(
                status_code=status.HTTP500_INTERNAL_SERVER_ERROR,
                detail=f"Translation processing failed: {str(e)}"
            )
    
    @classmethod
    def validate_input_size(cls, text: str, max_chars: int = 10000) -> None:
        """Validate input text size"""
        if len(text) > max_chars:
            raise HTTPException(
                status_code=status.HTTP413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Input text exceeds maximum length of {max_chars} characters"
            )

# Create service instance
translate_service = TranslateService()

# Export for easy importing
__all__ = ["TranslateService", "translate_service"]

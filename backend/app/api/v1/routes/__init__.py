from fastapi import APIRouter
from .auth import router as auth_router
from .translate import router as translate_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["authentication"])
api_router.include_router(translate_router, prefix="/translate", tags=["translation"])

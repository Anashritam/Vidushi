from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.api.v1.routes import api_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description="Vidushi Sanskrit Translation API with Helsinki-NLP",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    # Health check endpoint
    @app.get("/api/health", tags=["health"])
    async def health():
        return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}
    
    return app

app = create_app()

@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup"""
    try:
        logger.info("Starting Vidushi Translation API...")
        
        # Pre-load translation model
        from app.services.translateservice import translate_service
        logger.info("Initializing Helsinki-NLP translation model...")
        await translate_service.model_manager.load_model()
        logger.info("Model initialization completed")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        # Don't prevent startup, but log the error
        logger.warning("API starting without pre-loaded model")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logger.info("Shutting down Vidushi Translation API...")

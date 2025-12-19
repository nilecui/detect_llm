"""
FastAPI application entry point for LLM text detection service.
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import nltk

from .core.config import settings
from .api.endpoints import detection

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="LLM Text Detection API",
    description="API for detecting AI-generated text from multiple LLMs (GPT, Gemini, Qwen, etc.)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
origins = settings.CORS_ORIGINS.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting LLM Text Detection API...")

    # Download NLTK data if needed
    try:
        nltk.data.find('tokenizers/punkt')
        logger.info("NLTK punkt tokenizer already available")
    except LookupError:
        logger.info("Downloading NLTK punkt tokenizer...")
        nltk.download('punkt', quiet=True)

    # Preload model
    try:
        from .models.detector import get_detector
        logger.info("Preloading detection model...")
        detector = get_detector()
        logger.info(f"Model loaded successfully: {detector.model_path}")
    except Exception as e:
        logger.error(f"Failed to preload model: {str(e)}")

    logger.info("API startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down LLM Text Detection API...")


# Include routers
app.include_router(
    detection.router,
    prefix="/api/v1",
    tags=["detection"]
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "LLM Text Detection API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

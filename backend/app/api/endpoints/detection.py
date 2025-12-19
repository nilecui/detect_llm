"""
API endpoints for AI text detection.
"""
import logging
from fastapi import APIRouter, HTTPException, status

from ...schemas.request import DetectionRequest
from ...schemas.response import (
    DetectionResult,
    ModelsResponse,
    ModelInfo,
    HealthResponse
)
from ...services.detection_service import DetectionService
from ...models.detector import get_detector
from ...core.config import MODELS

logger = logging.getLogger(__name__)

router = APIRouter()
detection_service = DetectionService()


@router.post("/detect", response_model=DetectionResult)
async def detect_ai_text(request: DetectionRequest):
    """
    Detect AI-generated text in the provided input.

    Args:
        request: DetectionRequest containing text and optional model selection

    Returns:
        DetectionResult with sentence-level analysis and overall scores

    Raises:
        HTTPException: If processing fails
    """
    try:
        logger.info(f"Analyzing text of length: {len(request.text)} chars")

        result = await detection_service.analyze_text(
            text=request.text,
            model_name=request.model or "roberta-base"
        )

        logger.info(f"Analysis complete. Overall score: {result.overall_score}")
        return result

    except Exception as e:
        logger.error(f"Error during detection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Detection failed: {str(e)}"
        )


@router.get("/models", response_model=ModelsResponse)
async def get_available_models():
    """
    Get list of available detection models.

    Returns:
        ModelsResponse with list of available models
    """
    models = [
        ModelInfo(
            id="roberta-base",
            name="RoBERTa Base OpenAI Detector",
            description="Fast, accurate detection for GPT-2/GPT-3 style text",
            default=True
        ),
        ModelInfo(
            id="roberta-large",
            name="RoBERTa Large OpenAI Detector",
            description="More accurate but slower detection",
            default=False
        )
    ]

    return ModelsResponse(models=models)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify service is running.

    Returns:
        HealthResponse with service status
    """
    try:
        # Try to get detector to verify model is loaded
        detector = get_detector()
        model_loaded = detector is not None

        return HealthResponse(
            status="healthy",
            model_loaded=model_loaded
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthResponse(
            status="unhealthy",
            model_loaded=False
        )

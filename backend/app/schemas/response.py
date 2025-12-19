"""
Response schemas for the LLM detection API.
"""
from pydantic import BaseModel, Field
from typing import List, Literal


class SentenceResult(BaseModel):
    """Result for a single sentence."""

    text: str = Field(..., description="The sentence text")
    confidence: float = Field(..., description="AI-generated probability (0-100)")
    start_index: int = Field(..., description="Character position in original text")
    end_index: int = Field(..., description="End character position in original text")
    label: Literal["human", "ai-low", "ai-medium", "ai-high"] = Field(
        ..., description="Classification label"
    )


class DetectionResult(BaseModel):
    """Complete detection result."""

    overall_score: float = Field(..., description="Overall AI probability (0-100)")
    overall_label: Literal["human", "mixed", "ai"] = Field(
        ..., description="Overall classification"
    )
    sentence_count: int = Field(..., description="Total number of sentences")
    ai_sentence_count: int = Field(..., description="Number of AI-generated sentences")
    sentences: List[SentenceResult] = Field(..., description="Per-sentence results")
    model_used: str = Field(..., description="Detection model used")
    processing_time: float = Field(..., description="Processing time in seconds")


class ModelInfo(BaseModel):
    """Information about a detection model."""

    id: str = Field(..., description="Model identifier")
    name: str = Field(..., description="Model display name")
    description: str = Field(..., description="Model description")
    default: bool = Field(..., description="Whether this is the default model")


class ModelsResponse(BaseModel):
    """Response for available models."""

    models: List[ModelInfo] = Field(..., description="List of available models")


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Service status")
    model_loaded: bool = Field(..., description="Whether detection model is loaded")

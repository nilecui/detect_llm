"""
Request schemas for the LLM detection API.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional


class DetectionRequest(BaseModel):
    """Request schema for text detection."""

    text: str = Field(..., description="Text to analyze for AI-generated content")
    model: Optional[str] = Field(
        default="roberta-base",
        description="Model to use for detection"
    )

    @validator('text')
    def validate_text(cls, v):
        """Validate text input."""
        if not v or not v.strip():
            raise ValueError("Text cannot be empty")
        if len(v) > 50000:
            raise ValueError("Text exceeds maximum length of 50,000 characters")
        return v

    @validator('model')
    def validate_model(cls, v):
        """Validate model name."""
        if v and v not in ["roberta-base", "roberta-large"]:
            raise ValueError(f"Invalid model: {v}. Choose from: roberta-base, roberta-large")
        return v

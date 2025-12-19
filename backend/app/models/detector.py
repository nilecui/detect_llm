"""
ML model wrapper for AI text detection.
Uses RoBERTa-based models from Hugging Face.
"""
import logging
from typing import List
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from functools import lru_cache

from ..core.config import settings, MODELS

logger = logging.getLogger(__name__)


class RoBERTaDetector:
    """Wrapper for RoBERTa-based AI text detection model."""

    def __init__(self, model_name: str = "roberta-base"):
        """
        Initialize the detector with specified model.

        Args:
            model_name: Model identifier (e.g., "roberta-base", "roberta-large")
        """
        self.model_name = model_name
        self.model_path = MODELS.get(model_name, MODELS["roberta-base"])

        logger.info(f"Loading model: {self.model_path}")

        # Load tokenizer and model
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            cache_dir=settings.MODEL_CACHE_DIR
        )
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_path,
            cache_dir=settings.MODEL_CACHE_DIR
        )

        # Set device (GPU if available, otherwise CPU)
        self.device = "cuda" if torch.cuda.is_available() and settings.USE_GPU else "cpu"
        self.model.to(self.device)
        self.model.eval()  # Set to evaluation mode

        logger.info(f"Model loaded successfully on device: {self.device}")

    def detect_batch(self, sentences: List[str]) -> List[float]:
        """
        Detect AI-generated text for a batch of sentences.

        Args:
            sentences: List of sentences to analyze

        Returns:
            List of probabilities (0-1) where 1.0 = AI-generated
        """
        if not sentences:
            return []

        # Tokenize all sentences in the batch
        inputs = self.tokenizer(
            sentences,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        ).to(self.device)

        # Run inference
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Get probabilities using softmax
            probs = torch.softmax(outputs.logits, dim=-1)
            # Extract AI-generated probability (class 1)
            ai_probs = probs[:, 1].cpu().numpy()

        return ai_probs.tolist()

    def detect_single(self, text: str) -> float:
        """
        Detect AI-generated text for a single sentence.

        Args:
            text: Text to analyze

        Returns:
            Probability (0-1) where 1.0 = AI-generated
        """
        results = self.detect_batch([text])
        return results[0] if results else 0.0


# Singleton pattern for model caching
_detector_instance = None


@lru_cache(maxsize=1)
def get_detector(model_name: str = "roberta-base") -> RoBERTaDetector:
    """
    Get or create detector instance (singleton pattern).

    Args:
        model_name: Model identifier

    Returns:
        RoBERTaDetector instance
    """
    global _detector_instance
    if _detector_instance is None or _detector_instance.model_name != model_name:
        _detector_instance = RoBERTaDetector(model_name)
    return _detector_instance

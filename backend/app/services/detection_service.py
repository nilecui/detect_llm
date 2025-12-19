"""
Detection service orchestrating the full AI text detection pipeline.
"""
import time
import logging
from typing import Literal

from ..models.detector import get_detector
from ..schemas.response import DetectionResult, SentenceResult
from ..core.config import settings
from .text_processor import TextProcessor

logger = logging.getLogger(__name__)


class DetectionService:
    """Orchestrates the AI text detection pipeline."""

    def __init__(self):
        """Initialize detection service."""
        self.text_processor = TextProcessor()

    def classify_confidence(self, confidence: float) -> Literal["human", "ai-low", "ai-medium", "ai-high"]:
        """
        Classify confidence score into label.

        Args:
            confidence: Confidence score (0-100)

        Returns:
            Classification label
        """
        if confidence >= settings.AI_HIGH_THRESHOLD:
            return "ai-high"
        elif confidence >= settings.AI_MEDIUM_THRESHOLD:
            return "ai-medium"
        elif confidence >= settings.AI_LOW_THRESHOLD:
            return "ai-low"
        else:
            return "human"

    def classify_document(self, overall_score: float) -> Literal["human", "mixed", "ai"]:
        """
        Classify overall document based on score.

        Args:
            overall_score: Overall document score (0-100)

        Returns:
            Document classification
        """
        if overall_score >= settings.AI_HIGH_THRESHOLD:
            return "ai"
        elif overall_score >= settings.AI_LOW_THRESHOLD:
            return "mixed"
        else:
            return "human"

    def calculate_overall_score(self, sentence_results: list) -> float:
        """
        Calculate weighted overall score based on sentence length.

        Args:
            sentence_results: List of SentenceResult objects

        Returns:
            Weighted overall score (0-100)
        """
        if not sentence_results:
            return 0.0

        # Calculate total characters
        total_chars = sum(len(s.text) for s in sentence_results)

        if total_chars == 0:
            return 0.0

        # Calculate weighted sum
        weighted_sum = sum(
            (len(s.text) / total_chars) * s.confidence
            for s in sentence_results
        )

        return weighted_sum

    async def analyze_text(self, text: str, model_name: str = "roberta-base") -> DetectionResult:
        """
        Analyze text for AI-generated content.

        Args:
            text: Text to analyze
            model_name: Model to use for detection

        Returns:
            DetectionResult with complete analysis
        """
        start_time = time.time()

        # Get detector instance
        detector = get_detector(model_name)

        # Split text into sentences
        sentence_positions = self.text_processor.split_sentences(text)

        if not sentence_positions:
            # Handle empty or invalid text
            return DetectionResult(
                overall_score=0.0,
                overall_label="human",
                sentence_count=0,
                ai_sentence_count=0,
                sentences=[],
                model_used=detector.model_path,
                processing_time=time.time() - start_time
            )

        # Extract sentence texts and filter valid ones
        valid_sentences = []
        valid_positions = []

        for sent_text, start_idx, end_idx in sentence_positions:
            if self.text_processor.is_valid_sentence(sent_text):
                valid_sentences.append(sent_text)
                valid_positions.append((sent_text, start_idx, end_idx))

        if not valid_sentences:
            return DetectionResult(
                overall_score=0.0,
                overall_label="human",
                sentence_count=0,
                ai_sentence_count=0,
                sentences=[],
                model_used=detector.model_path,
                processing_time=time.time() - start_time
            )

        # Create batches for efficient processing
        batches = self.text_processor.create_batches(
            valid_sentences,
            batch_size=settings.BATCH_SIZE
        )

        # Process each batch
        all_probabilities = []
        for batch in batches:
            batch_probs = detector.detect_batch(batch)
            all_probabilities.extend(batch_probs)

        # Create sentence results
        sentence_results = []
        for (sent_text, start_idx, end_idx), probability in zip(valid_positions, all_probabilities):
            # Convert probability (0-1) to confidence percentage (0-100)
            confidence = probability * 100

            sentence_result = SentenceResult(
                text=sent_text,
                confidence=round(confidence, 2),
                start_index=start_idx,
                end_index=end_idx,
                label=self.classify_confidence(confidence)
            )
            sentence_results.append(sentence_result)

        # Calculate overall score
        overall_score = self.calculate_overall_score(sentence_results)

        # Count AI sentences
        ai_sentence_count = sum(
            1 for s in sentence_results
            if s.confidence >= settings.AI_LOW_THRESHOLD
        )

        # Calculate processing time
        processing_time = time.time() - start_time

        return DetectionResult(
            overall_score=round(overall_score, 2),
            overall_label=self.classify_document(overall_score),
            sentence_count=len(sentence_results),
            ai_sentence_count=ai_sentence_count,
            sentences=sentence_results,
            model_used=detector.model_path,
            processing_time=round(processing_time, 3)
        )

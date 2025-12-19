"""
Text preprocessing and sentence tokenization service.
"""
import re
import logging
from typing import List, Tuple
import nltk

logger = logging.getLogger(__name__)


class TextProcessor:
    """Handles text preprocessing and sentence segmentation."""

    def __init__(self):
        """Initialize text processor."""
        # Ensure NLTK data is available
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            logger.info("Downloading NLTK punkt tokenizer...")
            nltk.download('punkt', quiet=True)

    def normalize_text(self, text: str) -> str:
        """
        Normalize text by cleaning whitespace and unicode.

        Args:
            text: Raw text input

        Returns:
            Normalized text
        """
        # Normalize unicode
        text = text.strip()
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        return text

    def split_sentences(self, text: str) -> List[Tuple[str, int, int]]:
        """
        Split text into sentences with their positions.

        Args:
            text: Input text

        Returns:
            List of tuples (sentence_text, start_index, end_index)
        """
        # Normalize text first
        normalized = self.normalize_text(text)

        # Use NLTK's sentence tokenizer
        sentences = nltk.sent_tokenize(normalized)

        # Find positions of each sentence in original text
        sentence_positions = []
        search_start = 0

        for sentence in sentences:
            # Skip empty or whitespace-only sentences
            if not sentence.strip():
                continue

            # Find sentence position in normalized text
            start_idx = normalized.find(sentence, search_start)
            if start_idx == -1:
                # Fallback: use approximate position
                start_idx = search_start
            end_idx = start_idx + len(sentence)

            sentence_positions.append((sentence, start_idx, end_idx))
            search_start = end_idx

        return sentence_positions

    def create_batches(self, sentences: List[str], batch_size: int = 16) -> List[List[str]]:
        """
        Create batches of sentences for efficient processing.

        Args:
            sentences: List of sentences
            batch_size: Number of sentences per batch

        Returns:
            List of sentence batches
        """
        batches = []
        for i in range(0, len(sentences), batch_size):
            batch = sentences[i:i + batch_size]
            batches.append(batch)
        return batches

    def is_valid_sentence(self, sentence: str) -> bool:
        """
        Check if sentence is valid for analysis.

        Args:
            sentence: Sentence text

        Returns:
            True if valid, False otherwise
        """
        # Remove whitespace
        cleaned = sentence.strip()

        # Must have at least some content
        if len(cleaned) < 3:
            return False

        # Must contain at least one alphanumeric character
        if not re.search(r'[a-zA-Z0-9]', cleaned):
            return False

        return True

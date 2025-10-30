"""
Generic LLM-based summarization module.
This module provides a clean interface for text summarization that can be
plugged with different LLM providers (OpenAI, Gemini, Mistral, LLaMA, etc.)
"""
from typing import Dict, List, Optional
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class BaseSummarizer(ABC):
    """Abstract base class for text summarization."""
    
    @abstractmethod
    def summarize(self, text: str, max_length: Optional[int] = None) -> str:
        """
        Generate a summary of the input text.
        
        Args:
            text: Input text to summarize
            max_length: Maximum length of summary (optional)
        
        Returns:
            Summary text
        """
        pass
    
    @abstractmethod
    def extract_action_items(self, text: str) -> List[str]:
        """
        Extract action items from meeting transcript.
        
        Args:
            text: Meeting transcript text
        
        Returns:
            List of action items
        """
        pass
    
    @abstractmethod
    def extract_key_points(self, text: str) -> List[str]:
        """
        Extract key points from text.
        
        Args:
            text: Input text
        
        Returns:
            List of key points
        """
        pass


class SimpleSummarizer(BaseSummarizer):
    """
    Simple extractive summarizer using basic text processing.
    This is a placeholder implementation that doesn't require any API keys.
    Replace this with your preferred LLM implementation.
    """
    
    def summarize(self, text: str, max_length: Optional[int] = None) -> str:
        """
        Generate a simple extractive summary.
        
        Note: This is a placeholder. Replace with actual LLM implementation.
        """
        logger.info("Generating summary (using placeholder implementation)")
        
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        if not sentences:
            return "No content to summarize."
        
        # Simple extractive approach: take first few sentences
        num_sentences = min(5, len(sentences))
        summary = '. '.join(sentences[:num_sentences]) + '.'
        
        if max_length and len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        logger.info(f"Summary generated: {len(summary)} characters")
        return summary
    
    def extract_action_items(self, text: str) -> List[str]:
        """
        Extract action items using simple keyword matching.
        
        Note: This is a placeholder. Replace with actual LLM implementation.
        """
        logger.info("Extracting action items (using placeholder implementation)")
        
        action_keywords = [
            'will', 'should', 'need to', 'must', 'have to',
            'action item', 'to do', 'task', 'follow up'
        ]
        
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        action_items = []
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in action_keywords):
                action_items.append(sentence)
        
        logger.info(f"Extracted {len(action_items)} action items")
        return action_items[:10]  # Limit to top 10
    
    def extract_key_points(self, text: str) -> List[str]:
        """
        Extract key points using simple heuristics.
        
        Note: This is a placeholder. Replace with actual LLM implementation.
        """
        logger.info("Extracting key points (using placeholder implementation)")
        
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        # Simple heuristic: select sentences with important keywords
        important_keywords = [
            'important', 'key', 'critical', 'main', 'primary',
            'decision', 'agreed', 'concluded', 'summary'
        ]
        
        key_points = []
        for sentence in sentences:
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in important_keywords):
                key_points.append(sentence)
        
        # If no sentences with keywords, take evenly distributed sentences
        if not key_points and sentences:
            step = max(1, len(sentences) // 5)
            key_points = sentences[::step][:5]
        
        logger.info(f"Extracted {len(key_points)} key points")
        return key_points[:8]  # Limit to top 8


class OpenAISummarizer(BaseSummarizer):
    """
    OpenAI GPT-based summarizer.
    Uncomment and configure when you want to use OpenAI.
    """
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI summarizer.
        
        Args:
            api_key: OpenAI API key
            model: Model name (e.g., gpt-3.5-turbo, gpt-4)
        """
        self.api_key = api_key
        self.model = model
        # Uncomment when using:
        # import openai
        # openai.api_key = self.api_key
    
    def summarize(self, text: str, max_length: Optional[int] = None) -> str:
        """Generate summary using OpenAI GPT."""
        # Placeholder - implement with actual OpenAI API call
        raise NotImplementedError("OpenAI summarizer not configured")
    
    def extract_action_items(self, text: str) -> List[str]:
        """Extract action items using OpenAI GPT."""
        raise NotImplementedError("OpenAI summarizer not configured")
    
    def extract_key_points(self, text: str) -> List[str]:
        """Extract key points using OpenAI GPT."""
        raise NotImplementedError("OpenAI summarizer not configured")


# Global summarizer instance
_summarizer_instance: Optional[BaseSummarizer] = None


def initialize_summarizer(summarizer_type: str = "simple", **kwargs) -> BaseSummarizer:
    """
    Initialize the global summarizer instance.
    
    Args:
        summarizer_type: Type of summarizer ('simple', 'openai', etc.)
        **kwargs: Additional arguments for the summarizer
    
    Returns:
        Initialized summarizer instance
    """
    global _summarizer_instance
    
    if summarizer_type == "simple":
        _summarizer_instance = SimpleSummarizer()
    elif summarizer_type == "openai":
        _summarizer_instance = OpenAISummarizer(**kwargs)
    else:
        raise ValueError(f"Unknown summarizer type: {summarizer_type}")
    
    logger.info(f"Initialized summarizer: {summarizer_type}")
    return _summarizer_instance


def get_summarizer() -> BaseSummarizer:
    """Get the global summarizer instance."""
    global _summarizer_instance
    if _summarizer_instance is None:
        _summarizer_instance = SimpleSummarizer()
    return _summarizer_instance


def summarize_text(text: str, max_length: Optional[int] = None) -> str:
    """
    Convenience function to summarize text.
    
    Args:
        text: Input text to summarize
        max_length: Maximum length of summary
    
    Returns:
        Summary text
    """
    summarizer = get_summarizer()
    return summarizer.summarize(text, max_length)


def extract_action_items(text: str) -> List[str]:
    """
    Convenience function to extract action items.
    
    Args:
        text: Meeting transcript text
    
    Returns:
        List of action items
    """
    summarizer = get_summarizer()
    return summarizer.extract_action_items(text)


def extract_key_points(text: str) -> List[str]:
    """
    Convenience function to extract key points.
    
    Args:
        text: Input text
    
    Returns:
        List of key points
    """
    summarizer = get_summarizer()
    return summarizer.extract_key_points(text)


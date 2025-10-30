"""
BERTopic-based topic modeling module.
"""
from typing import List, Dict, Optional
from bertopic import BERTopic
import logging
import numpy as np

logger = logging.getLogger(__name__)


class TopicModeler:
    """Handles topic extraction using BERTopic."""
    
    def __init__(self, min_topic_size: int = 2, nr_topics: Optional[int] = None):
        """
        Initialize the topic modeler.
        
        Args:
            min_topic_size: Minimum number of documents for a topic
            nr_topics: Number of topics to extract (None for automatic)
        """
        self.min_topic_size = min_topic_size
        self.nr_topics = nr_topics
        self.model = None
        logger.info(f"Initializing topic modeler (min_topic_size={min_topic_size})")
    
    def _initialize_model(self):
        """Initialize or reset the BERTopic model."""
        try:
            self.model = BERTopic(
                min_topic_size=self.min_topic_size,
                nr_topics=self.nr_topics,
                verbose=False,
                calculate_probabilities=False  # Faster without probabilities
            )
            logger.info("BERTopic model initialized")
        except Exception as e:
            logger.error(f"Error initializing BERTopic model: {e}")
            raise
    
    def extract_topics(self, text: str, min_segment_length: int = 50) -> Dict:
        """
        Extract topics from text by splitting into segments.
        
        Args:
            text: Input text to analyze
            min_segment_length: Minimum length of text segments
        
        Returns:
            Dictionary with topics and their information
        """
        logger.info("Extracting topics from text")
        
        # Split text into segments (sentences or paragraphs)
        segments = self._split_into_segments(text, min_segment_length)
        
        if len(segments) < self.min_topic_size:
            logger.warning(f"Not enough segments ({len(segments)}) for topic modeling. "
                         f"Minimum required: {self.min_topic_size}")
            return {
                'topics': [],
                'segments': segments,
                'message': 'Not enough content for topic modeling'
            }
        
        try:
            # Initialize model
            self._initialize_model()
            
            # Fit the model and extract topics
            topics, _ = self.model.fit_transform(segments)
            
            # Get topic information
            topic_info = self.model.get_topic_info()
            
            # Build result
            result = self._build_topic_result(topics, segments, topic_info)
            
            logger.info(f"Extracted {len(result['topics'])} topics from {len(segments)} segments")
            return result
            
        except Exception as e:
            logger.error(f"Error during topic extraction: {e}")
            return {
                'topics': [],
                'segments': segments,
                'error': str(e)
            }
    
    def _split_into_segments(self, text: str, min_length: int) -> List[str]:
        """
        Split text into segments for topic modeling.
        
        Args:
            text: Input text
            min_length: Minimum segment length
        
        Returns:
            List of text segments
        """
        # Split by sentences first
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        segments = []
        current_segment = []
        current_length = 0
        
        for sentence in sentences:
            current_segment.append(sentence)
            current_length += len(sentence)
            
            if current_length >= min_length:
                segments.append('. '.join(current_segment) + '.')
                current_segment = []
                current_length = 0
        
        # Add remaining segment
        if current_segment:
            segments.append('. '.join(current_segment) + '.')
        
        return segments
    
    def _build_topic_result(
        self, 
        topics: List[int], 
        segments: List[str], 
        topic_info
    ) -> Dict:
        """
        Build structured topic result.
        
        Args:
            topics: List of topic assignments
            segments: Text segments
            topic_info: BERTopic topic information
        
        Returns:
            Structured topic dictionary
        """
        # Group segments by topic
        topic_segments = {}
        for topic_id, segment in zip(topics, segments):
            if topic_id not in topic_segments:
                topic_segments[topic_id] = []
            topic_segments[topic_id].append(segment)
        
        # Build topic list (excluding outliers topic -1)
        topics_list = []
        for _, row in topic_info.iterrows():
            topic_id = row['Topic']
            
            # Skip outlier topic
            if topic_id == -1:
                continue
            
            # Get top words for this topic
            topic_words = self.model.get_topic(topic_id)
            if not topic_words:
                continue
            
            # Format topic
            top_words = [word for word, _ in topic_words[:5]]
            topic_name = ', '.join(top_words)
            
            topics_list.append({
                'id': int(topic_id),
                'name': topic_name,
                'keywords': top_words,
                'count': int(row['Count']),
                'segments': topic_segments.get(topic_id, [])
            })
        
        # Sort by count (most common first)
        topics_list.sort(key=lambda x: x['count'], reverse=True)
        
        return {
            'topics': topics_list,
            'num_topics': len(topics_list),
            'num_segments': len(segments),
            'segments': segments
        }


# Global topic modeler instance
_modeler_instance = None


def get_topic_modeler(min_topic_size: int = 2) -> TopicModeler:
    """Get or create topic modeler instance."""
    global _modeler_instance
    if _modeler_instance is None:
        _modeler_instance = TopicModeler(min_topic_size=min_topic_size)
    return _modeler_instance


def extract_topics_from_text(text: str, min_segment_length: int = 50) -> Dict:
    """
    Convenience function to extract topics from text.
    
    Args:
        text: Input text
        min_segment_length: Minimum segment length
    
    Returns:
        Topics dictionary
    """
    modeler = get_topic_modeler()
    return modeler.extract_topics(text, min_segment_length)


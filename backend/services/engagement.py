"""
Engagement metrics and speaker analysis service.
This module provides engagement statistics and analysis for meetings.
"""
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class EngagementAnalyzer:
    """Analyzes engagement metrics from meeting transcripts."""
    
    def __init__(self):
        """Initialize engagement analyzer."""
        logger.info("Initializing engagement analyzer")
    
    def analyze_engagement(self, transcript: str, segments: Optional[List[Dict]] = None) -> Dict:
        """
        Analyze engagement metrics from transcript.
        
        Args:
            transcript: Full meeting transcript
            segments: Optional list of transcript segments with timestamps
        
        Returns:
            Dictionary with engagement statistics
        """
        logger.info("Analyzing engagement metrics")
        
        if not transcript:
            return self._empty_engagement()
        
        # Basic metrics from transcript
        words = transcript.split()
        word_count = len(words)
        char_count = len(transcript)
        sentence_count = len([s for s in transcript.split('.') if s.strip()])
        
        # Calculate speaking rate (words per minute)
        # This is a placeholder - enhance with actual timing if available
        avg_speaking_rate = 150  # typical speaking rate
        estimated_duration_minutes = word_count / avg_speaking_rate if word_count > 0 else 0
        
        # Segment-based analysis
        if segments:
            segment_stats = self._analyze_segments(segments)
        else:
            # Generate mock segments for analysis
            segment_stats = self._generate_mock_segments(transcript, word_count)
        
        engagement_stats = {
            'word_count': word_count,
            'char_count': char_count,
            'sentence_count': sentence_count,
            'avg_words_per_sentence': word_count / sentence_count if sentence_count > 0 else 0,
            'speaking_rate_wpm': avg_speaking_rate,
            'estimated_duration_minutes': estimated_duration_minutes,
            'segments': segment_stats,
            'engagement_score': self._calculate_engagement_score(word_count, sentence_count),
        }
        
        logger.info(f"Engagement analysis complete: {word_count} words, "
                   f"{sentence_count} sentences, "
                   f"score: {engagement_stats['engagement_score']:.1f}")
        
        return engagement_stats
    
    def _analyze_segments(self, segments: List[Dict]) -> List[Dict]:
        """
        Analyze individual segments for engagement patterns.
        
        Args:
            segments: List of transcript segments
        
        Returns:
            List of segment statistics
        """
        segment_stats = []
        
        for i, segment in enumerate(segments):
            text = segment.get('text', '')
            words = text.split()
            word_count = len(words)
            
            # Calculate segment metrics
            start_time = segment.get('start', i * 30)  # Default 30s segments
            end_time = segment.get('end', start_time + 30)
            duration = end_time - start_time
            
            segment_stats.append({
                'segment_id': i,
                'start_time': start_time,
                'end_time': end_time,
                'duration': duration,
                'word_count': word_count,
                'words_per_second': word_count / duration if duration > 0 else 0,
                'engagement_level': self._estimate_segment_engagement(word_count, duration),
            })
        
        return segment_stats
    
    def _generate_mock_segments(self, transcript: str, total_words: int) -> List[Dict]:
        """
        Generate mock segment data for visualization.
        
        Args:
            transcript: Full transcript text
            total_words: Total word count
        
        Returns:
            List of mock segment statistics
        """
        # Split transcript into chunks
        words = transcript.split()
        segment_size = 50  # words per segment
        num_segments = min(20, (total_words // segment_size) + 1)
        
        segments = []
        for i in range(num_segments):
            start_idx = i * segment_size
            end_idx = min(start_idx + segment_size, total_words)
            segment_words = end_idx - start_idx
            
            # Simulate timing (assume 2 words per second average)
            start_time = start_idx * 0.5
            end_time = end_idx * 0.5
            duration = end_time - start_time
            
            segments.append({
                'segment_id': i,
                'start_time': start_time,
                'end_time': end_time,
                'duration': duration,
                'word_count': segment_words,
                'words_per_second': segment_words / duration if duration > 0 else 0,
                'engagement_level': self._estimate_segment_engagement(segment_words, duration),
            })
        
        return segments
    
    def _estimate_segment_engagement(self, word_count: int, duration: float) -> str:
        """
        Estimate engagement level for a segment.
        
        Args:
            word_count: Number of words in segment
            duration: Duration in seconds
        
        Returns:
            Engagement level: 'high', 'medium', or 'low'
        """
        if duration == 0:
            return 'low'
        
        words_per_second = word_count / duration
        
        # Typical speaking rate is 2-3 words per second
        if words_per_second >= 2.5:
            return 'high'
        elif words_per_second >= 1.5:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_engagement_score(self, word_count: int, sentence_count: int) -> float:
        """
        Calculate overall engagement score (0-100).
        
        Args:
            word_count: Total word count
            sentence_count: Total sentence count
        
        Returns:
            Engagement score
        """
        # Simple scoring based on content volume
        # Can be enhanced with more sophisticated metrics
        
        if word_count == 0:
            return 0.0
        
        # Base score from word count (more words = more engagement)
        word_score = min(100, (word_count / 10) * 5)
        
        # Sentence variety score
        avg_words_per_sentence = word_count / sentence_count if sentence_count > 0 else 0
        sentence_score = min(100, (avg_words_per_sentence / 20) * 100)
        
        # Combined score
        engagement_score = (word_score * 0.7) + (sentence_score * 0.3)
        
        return min(100, max(0, engagement_score))
    
    def _empty_engagement(self) -> Dict:
        """Return empty engagement statistics."""
        return {
            'word_count': 0,
            'char_count': 0,
            'sentence_count': 0,
            'avg_words_per_sentence': 0,
            'speaking_rate_wpm': 0,
            'estimated_duration_minutes': 0,
            'segments': [],
            'engagement_score': 0,
        }
    
    def get_speaker_stats(self, transcript: str) -> Dict:
        """
        Get speaker statistics (placeholder for future speaker diarization).
        
        Args:
            transcript: Meeting transcript
        
        Returns:
            Dictionary with speaker statistics
        """
        # Placeholder implementation
        # In future, integrate with speaker diarization (e.g., pyannote.audio)
        
        return {
            'speakers': [],
            'speaker_count': 0,
            'message': 'Speaker diarization not implemented yet. Enable it for detailed speaker analytics.',
        }


# Global analyzer instance
_analyzer_instance = None


def get_engagement_analyzer() -> EngagementAnalyzer:
    """Get or create engagement analyzer instance."""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = EngagementAnalyzer()
    return _analyzer_instance


def analyze_engagement(
    transcript: str,
    segments: Optional[List[Dict]] = None
) -> Dict:
    """
    Convenience function to analyze engagement.
    
    Args:
        transcript: Meeting transcript
        segments: Optional transcript segments
    
    Returns:
        Engagement statistics
    """
    analyzer = get_engagement_analyzer()
    return analyzer.analyze_engagement(transcript, segments)


def get_speaker_statistics(transcript: str) -> Dict:
    """
    Convenience function to get speaker stats.
    
    Args:
        transcript: Meeting transcript
    
    Returns:
        Speaker statistics
    """
    analyzer = get_engagement_analyzer()
    return analyzer.get_speaker_stats(transcript)


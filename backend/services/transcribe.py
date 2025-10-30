"""
Whisper-based audio transcription module.
"""
import whisper
import os
import ssl
import urllib.request
from typing import Dict, Optional
import logging

# Disable SSL verification for model downloads (local development)
ssl._create_default_https_context = ssl._create_unverified_context

logger = logging.getLogger(__name__)


class WhisperTranscriber:
    """Handles audio transcription using OpenAI's Whisper model."""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize the Whisper transcriber.
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        logger.info(f"Initializing Whisper transcriber with model size: {model_size}")
    
    def load_model(self):
        """Load the Whisper model lazily."""
        if self.model is None:
            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully")
    
    def transcribe_audio(
        self, 
        audio_path: str, 
        language: Optional[str] = None
    ) -> Dict:
        """
        Transcribe an audio file to text.
        
        Args:
            audio_path: Path to the audio file
            language: Optional language code (e.g., 'en', 'es')
        
        Returns:
            Dictionary containing transcript and metadata
        """
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        self.load_model()
        
        logger.info(f"Transcribing audio file: {audio_path}")
        
        # Transcribe with Whisper
        result = self.model.transcribe(
            audio_path,
            language=language,
            fp16=False  # Use FP32 for better compatibility
        )
        
        # Extract segments with timestamps
        segments = []
        for segment in result.get('segments', []):
            segments.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'].strip()
            })
        
        transcription_result = {
            'text': result['text'].strip(),
            'language': result.get('language', 'unknown'),
            'segments': segments,
            'duration': segments[-1]['end'] if segments else 0
        }
        
        logger.info(f"Transcription complete. Language: {transcription_result['language']}, "
                   f"Duration: {transcription_result['duration']:.2f}s")
        
        return transcription_result


# Singleton instance
_transcriber_instance = None


def get_transcriber(model_size: str = "base") -> WhisperTranscriber:
    """Get or create a singleton transcriber instance."""
    global _transcriber_instance
    if _transcriber_instance is None:
        _transcriber_instance = WhisperTranscriber(model_size)
    return _transcriber_instance


def transcribe_audio_file(audio_path: str, language: Optional[str] = None) -> Dict:
    """
    Convenience function to transcribe an audio file.
    
    Args:
        audio_path: Path to the audio file
        language: Optional language code
    
    Returns:
        Transcription result dictionary
    """
    transcriber = get_transcriber()
    return transcriber.transcribe_audio(audio_path, language)


#!/usr/bin/env python3
"""
Create a test audio file using text-to-speech.
This is useful for testing the system without real meeting recordings.
"""
import subprocess
import sys
import os
from pathlib import Path


def create_test_audio_macos(output_file: str, text: str):
    """Create audio using macOS 'say' command."""
    temp_file = output_file.replace('.mp3', '.aiff')
    
    try:
        # Generate audio using say
        print(f"Generating audio with macOS 'say' command...")
        subprocess.run(['say', '-o', temp_file, text], check=True)
        
        # Convert to MP3 using ffmpeg
        print(f"Converting to MP3...")
        subprocess.run([
            'ffmpeg', '-i', temp_file, '-acodec', 'libmp3lame',
            '-y', output_file
        ], check=True, capture_output=True)
        
        # Remove temp file
        os.remove(temp_file)
        
        print(f"✅ Created: {output_file}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        return False
    except FileNotFoundError:
        print("❌ Error: 'say' or 'ffmpeg' command not found")
        return False


def create_test_audio_gtts(output_file: str, text: str):
    """Create audio using gTTS (Google Text-to-Speech) library."""
    try:
        from gtts import gTTS
        
        print(f"Generating audio with gTTS...")
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(output_file)
        
        print(f"✅ Created: {output_file}")
        return True
        
    except ImportError:
        print("❌ gTTS not installed. Install with: pip install gTTS")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Main function."""
    print("=" * 60)
    print("Create Test Audio File")
    print("=" * 60)
    print()
    
    # Sample meeting text
    text = """
    Good morning everyone. Welcome to our project planning meeting.
    Today we need to discuss three main topics.
    First, we need to review the current project timeline and make sure we're on track.
    Second, we should assign action items for the next sprint.
    And third, we need to discuss the budget allocation for the coming quarter.
    Let's start with the timeline review.
    Based on our progress, we're slightly behind schedule on the backend development.
    We need to allocate more resources to that area.
    For action items, John will work on the API documentation.
    Sarah will handle the database optimization.
    And Mike will focus on the frontend components.
    Regarding the budget, we need to approve the additional spending for cloud infrastructure.
    This is critical for our deployment strategy.
    Does anyone have questions or concerns about these points?
    Alright, let's proceed with these plans and reconvene next week.
    Thank you everyone for your time and contributions.
    """
    
    # Output path
    output_dir = Path(__file__).parent.parent / "data" / "sample_audio"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = str(output_dir / "test_meeting.mp3")
    
    print(f"Output file: {output_file}")
    print()
    
    # Try macOS say first, then gTTS
    if sys.platform == 'darwin':
        print("Using macOS text-to-speech...")
        success = create_test_audio_macos(output_file, text)
    else:
        print("Using gTTS (Google Text-to-Speech)...")
        success = create_test_audio_gtts(output_file, text)
    
    if success:
        print()
        print("=" * 60)
        print("Next steps:")
        print(f"1. Upload the file: python scripts/test_upload.py {output_file}")
        print(f"2. Or use the dashboard: http://localhost:8501")
        print("=" * 60)
    else:
        print()
        print("Alternative methods:")
        print("1. Install gTTS: pip install gTTS")
        print("2. Record audio with your microphone")
        print("3. Use an existing audio file")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()


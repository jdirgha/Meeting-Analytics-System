#!/usr/bin/env python3
"""
Test script to upload a sample meeting to the API.
"""
import requests
import sys
import os
from pathlib import Path

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")


def test_upload(audio_file_path: str, title: str = "Test Meeting"):
    """
    Upload an audio file to the meeting analytics API.
    
    Args:
        audio_file_path: Path to the audio file
        title: Meeting title
    """
    if not os.path.exists(audio_file_path):
        print(f"❌ Error: File not found: {audio_file_path}")
        return False
    
    print(f"📤 Uploading: {audio_file_path}")
    print(f"📝 Title: {title}")
    print(f"🌐 API: {API_BASE_URL}")
    print()
    
    try:
        with open(audio_file_path, 'rb') as f:
            files = {'file': (os.path.basename(audio_file_path), f)}
            data = {'title': title}
            
            print("⏳ Uploading and processing... (this may take a few minutes)")
            response = requests.post(
                f"{API_BASE_URL}/meetings/upload",
                files=files,
                data=data,
                timeout=600
            )
        
        if response.status_code == 200:
            result = response.json()
            print()
            print("✅ Success!")
            print()
            print(f"Meeting ID: {result.get('meeting_id')}")
            
            data = result.get('data', {})
            print(f"Duration: {data.get('duration', 0)/60:.1f} minutes")
            print(f"Language: {data.get('language', 'N/A')}")
            print(f"Topics Found: {len(data.get('topics', []))}")
            print(f"Action Items: {len(data.get('action_items', []))}")
            print()
            print(f"Summary Preview:")
            summary = data.get('summary', 'No summary')
            print(f"  {summary[:200]}...")
            print()
            print(f"🌐 View in dashboard: http://localhost:8501")
            
            return True
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Error: Request timeout (processing took too long)")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API")
        print("   Make sure the backend is running at", API_BASE_URL)
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_api_health():
    """Test if the API is reachable."""
    try:
        response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API is healthy")
            return True
        else:
            print(f"⚠️  API returned status: {response.status_code}")
            return False
    except:
        print("❌ Cannot connect to API")
        return False


def main():
    """Main function."""
    print("=" * 60)
    print("Meeting Analytics - Test Upload Script")
    print("=" * 60)
    print()
    
    # Test API health
    if not test_api_health():
        print()
        print("Please ensure the backend API is running:")
        print("  docker-compose -f docker/docker-compose.yml up -d")
        print("  or")
        print("  python -m backend.api.main")
        sys.exit(1)
    
    print()
    
    # Get file path from command line or use default
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        title = sys.argv[2] if len(sys.argv) > 2 else "Test Meeting"
    else:
        # Look for sample audio
        sample_dir = Path(__file__).parent.parent / "data" / "sample_audio"
        audio_files = list(sample_dir.glob("*.mp3")) + list(sample_dir.glob("*.wav"))
        
        if audio_files:
            audio_file = str(audio_files[0])
            title = f"Test Meeting - {audio_files[0].stem}"
            print(f"No file specified, using: {audio_file}")
        else:
            print("Usage: python test_upload.py <audio_file> [title]")
            print()
            print("Example:")
            print("  python test_upload.py meeting.mp3 'Team Standup'")
            print()
            print("Or place audio files in: data/sample_audio/")
            sys.exit(1)
    
    print()
    
    # Upload
    success = test_upload(audio_file, title)
    
    print()
    print("=" * 60)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()


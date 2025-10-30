"""
FastAPI routes for meeting management.
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import logging
from datetime import datetime
import shutil

from backend.services.storage import (
    get_db_session,
    create_meeting,
    get_meeting_by_id,
    get_all_meetings,
    delete_meeting,
    search_meetings
)
from backend.services.transcribe import transcribe_audio_file
from backend.services.summarize import summarize_text, extract_action_items, extract_key_points
from backend.services.topics import extract_topics_from_text
from backend.services.engagement import analyze_engagement

logger = logging.getLogger(__name__)

router = APIRouter()


def get_db():
    """Dependency to get database session."""
    session = get_db_session()
    try:
        yield session
    finally:
        session.close()


@router.post("/meetings/upload")
async def upload_meeting(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    language: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Upload an audio file and process it.
    
    This endpoint:
    1. Saves the audio file
    2. Transcribes it using Whisper
    3. Generates summary and extracts action items
    4. Performs topic modeling
    5. Stores everything in the database
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Generate filename and path
        data_dir = os.getenv("DATA_DIR", "./data/uploads")
        os.makedirs(data_dir, exist_ok=True)
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        file_path = os.path.join(data_dir, filename)
        
        # Save uploaded file
        logger.info(f"Saving uploaded file: {filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Set default title
        if not title:
            title = f"Meeting {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"
        
        # Step 1: Transcribe audio
        logger.info(f"Transcribing audio: {filename}")
        transcription_result = transcribe_audio_file(file_path, language)
        transcript = transcription_result['text']
        detected_language = transcription_result.get('language', language or 'en')
        duration = transcription_result.get('duration', 0.0)
        
        # Step 2: Generate summary and extract insights
        logger.info("Generating summary and extracting insights")
        summary = summarize_text(transcript)
        action_items = extract_action_items(transcript)
        key_points = extract_key_points(transcript)
        
        # Step 3: Extract topics
        logger.info("Extracting topics")
        topics_result = extract_topics_from_text(transcript)
        topics = topics_result.get('topics', [])
        
        # Step 4: Analyze engagement
        logger.info("Analyzing engagement metrics")
        engagement_stats = analyze_engagement(
            transcript,
            transcription_result.get('segments')
        )
        
        # Step 5: Store in database
        logger.info("Storing meeting in database")
        meeting = create_meeting(
            session=db,
            title=title,
            audio_path=file_path,
            transcript=transcript,
            summary=summary,
            action_items=action_items,
            key_points=key_points,
            topics=topics,
            language=detected_language,
            duration=duration,
            extra_data={
                'original_filename': file.filename,
                'file_size': os.path.getsize(file_path),
                'segments_count': len(transcription_result.get('segments', [])),
                'engagement_stats': engagement_stats
            }
        )
        
        logger.info(f"Meeting processed successfully: {meeting.id}")
        
        return {
            "success": True,
            "meeting_id": meeting.id,
            "message": "Meeting uploaded and processed successfully",
            "data": meeting.to_dict()
        }
        
    except Exception as e:
        logger.error(f"Error processing meeting: {e}")
        
        # Cleanup file if it was saved
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings")
async def list_meetings(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get list of all meetings with pagination."""
    try:
        meetings = get_all_meetings(db, limit=limit, offset=offset)
        
        return {
            "success": True,
            "count": len(meetings),
            "meetings": [meeting.to_dict() for meeting in meetings]
        }
    except Exception as e:
        logger.error(f"Error fetching meetings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings/{meeting_id}")
async def get_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """Get a specific meeting by ID."""
    try:
        meeting = get_meeting_by_id(db, meeting_id)
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        return {
            "success": True,
            "data": meeting.to_dict()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching meeting {meeting_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/meetings/{meeting_id}")
async def remove_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """Delete a meeting by ID."""
    try:
        # Get meeting first to remove audio file
        meeting = get_meeting_by_id(db, meeting_id)
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Delete audio file if it exists
        if meeting.audio_path and os.path.exists(meeting.audio_path):
            try:
                os.remove(meeting.audio_path)
                logger.info(f"Deleted audio file: {meeting.audio_path}")
            except Exception as e:
                logger.warning(f"Could not delete audio file: {e}")
        
        # Delete from database
        success = delete_meeting(db, meeting_id)
        
        if success:
            return {
                "success": True,
                "message": f"Meeting {meeting_id} deleted successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Meeting not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting meeting {meeting_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings/search/{query}")
async def search(query: str, limit: int = 50, db: Session = Depends(get_db)):
    """Search meetings by title or content."""
    try:
        meetings = search_meetings(db, query, limit=limit)
        
        return {
            "success": True,
            "query": query,
            "count": len(meetings),
            "meetings": [meeting.to_dict() for meeting in meetings]
        }
    except Exception as e:
        logger.error(f"Error searching meetings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/meetings/{meeting_id}/reanalyze")
async def reanalyze_meeting(meeting_id: int, db: Session = Depends(get_db)):
    """Reanalyze an existing meeting (regenerate summary, topics, etc.)."""
    try:
        meeting = get_meeting_by_id(db, meeting_id)
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        # Regenerate analysis
        logger.info(f"Reanalyzing meeting {meeting_id}")
        
        summary = summarize_text(meeting.transcript)
        action_items = extract_action_items(meeting.transcript)
        key_points = extract_key_points(meeting.transcript)
        topics_result = extract_topics_from_text(meeting.transcript)
        topics = topics_result.get('topics', [])
        
        # Update meeting
        meeting.summary = summary
        meeting.action_items = action_items
        meeting.key_points = key_points
        meeting.topics = topics
        
        db.commit()
        db.refresh(meeting)
        
        return {
            "success": True,
            "message": "Meeting reanalyzed successfully",
            "data": meeting.to_dict()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reanalyzing meeting {meeting_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/meetings/live/save")
async def save_live_meeting(
    title: str = Form(...),
    transcript: str = Form(...),
    segments: str = Form(...),
    duration: float = Form(...),
    language: Optional[str] = Form("en"),
    db: Session = Depends(get_db)
):
    """
    Save a completed live meeting recording.
    
    This endpoint is called after a live recording session completes
    to save the transcript and generate analytics.
    """
    try:
        import json
        
        logger.info(f"Saving live meeting: {title}")
        
        # Parse segments JSON
        try:
            segments_data = json.loads(segments)
        except:
            segments_data = []
        
        # Generate summary and analysis
        summary = summarize_text(transcript)
        action_items = extract_action_items(transcript)
        key_points = extract_key_points(transcript)
        
        # Extract topics
        topics_result = extract_topics_from_text(transcript)
        topics = topics_result.get('topics', [])
        
        # Analyze engagement
        engagement_stats = analyze_engagement(transcript, segments_data)
        
        # Create meeting record
        meeting = create_meeting(
            session=db,
            title=title,
            audio_path=None,  # No audio file for live recordings
            transcript=transcript,
            summary=summary,
            action_items=action_items,
            key_points=key_points,
            topics=topics,
            language=language,
            duration=duration,
            extra_data={
                'source': 'live_recording',
                'segments_count': len(segments_data),
                'engagement_stats': engagement_stats
            }
        )
        
        logger.info(f"Live meeting saved successfully: {meeting.id}")
        
        return {
            "success": True,
            "message": "Live meeting saved successfully",
            "data": meeting.to_dict()
        }
        
    except Exception as e:
        logger.error(f"Error saving live meeting: {e}")
        raise HTTPException(status_code=500, detail=str(e))


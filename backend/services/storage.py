"""
PostgreSQL database storage and CRUD operations.
"""
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional, Dict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and CRUD operations."""
    
    def __init__(self, database_url: str):
        """
        Initialize database manager.
        
        Args:
            database_url: PostgreSQL connection URL
        """
        self.database_url = database_url
        self.engine = None
        self.SessionLocal = None
        logger.info("Initializing database manager")
    
    def initialize(self):
        """Initialize database connection and session factory."""
        try:
            self.engine = create_engine(
                self.database_url,
                pool_pre_ping=True,
                pool_size=10,
                max_overflow=20
            )
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            logger.info("Database connection initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    def get_session(self) -> Session:
        """Get a new database session."""
        if self.SessionLocal is None:
            self.initialize()
        return self.SessionLocal()
    
    def create_tables(self):
        """Create all database tables."""
        from backend.models.meeting import Base
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


def initialize_database(database_url: str) -> DatabaseManager:
    """
    Initialize the global database manager.
    
    Args:
        database_url: PostgreSQL connection URL
    
    Returns:
        DatabaseManager instance
    """
    global _db_manager
    _db_manager = DatabaseManager(database_url)
    _db_manager.initialize()
    return _db_manager


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    if _db_manager is None:
        raise RuntimeError("Database manager not initialized. Call initialize_database() first.")
    return _db_manager


def get_db_session() -> Session:
    """Get a new database session."""
    return get_db_manager().get_session()


# CRUD Operations

def create_meeting(
    session: Session,
    title: str,
    audio_path: str,
    transcript: str,
    summary: str,
    action_items: List[str],
    key_points: List[str],
    topics: List[Dict],
    language: str = "en",
    duration: float = 0.0,
    extra_data: Optional[Dict] = None
) -> 'Meeting':
    """
    Create a new meeting record.
    
    Args:
        session: Database session
        title: Meeting title
        audio_path: Path to audio file
        transcript: Full transcript text
        summary: Meeting summary
        action_items: List of action items
        key_points: List of key points
        topics: List of topic dictionaries
        language: Language code
        duration: Meeting duration in seconds
        extra_data: Additional metadata
    
    Returns:
        Created Meeting object
    """
    from backend.models.meeting import Meeting
    
    try:
        meeting = Meeting(
            title=title,
            audio_path=audio_path,
            transcript=transcript,
            summary=summary,
            action_items=action_items,
            key_points=key_points,
            topics=topics,
            language=language,
            duration=duration,
            extra_data=extra_data or {},
            created_at=datetime.utcnow()
        )
        
        session.add(meeting)
        session.commit()
        session.refresh(meeting)
        
        logger.info(f"Created meeting: {meeting.id} - {title}")
        return meeting
        
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Error creating meeting: {e}")
        raise


def get_meeting_by_id(session: Session, meeting_id: int) -> Optional['Meeting']:
    """
    Get a meeting by ID.
    
    Args:
        session: Database session
        meeting_id: Meeting ID
    
    Returns:
        Meeting object or None
    """
    from backend.models.meeting import Meeting
    
    try:
        meeting = session.query(Meeting).filter(Meeting.id == meeting_id).first()
        return meeting
    except SQLAlchemyError as e:
        logger.error(f"Error fetching meeting {meeting_id}: {e}")
        return None


def get_all_meetings(
    session: Session,
    limit: int = 100,
    offset: int = 0
) -> List['Meeting']:
    """
    Get all meetings with pagination.
    
    Args:
        session: Database session
        limit: Maximum number of results
        offset: Number of results to skip
    
    Returns:
        List of Meeting objects
    """
    from backend.models.meeting import Meeting
    
    try:
        meetings = (
            session.query(Meeting)
            .order_by(desc(Meeting.created_at))
            .limit(limit)
            .offset(offset)
            .all()
        )
        return meetings
    except SQLAlchemyError as e:
        logger.error(f"Error fetching meetings: {e}")
        return []


def update_meeting(
    session: Session,
    meeting_id: int,
    **kwargs
) -> Optional['Meeting']:
    """
    Update a meeting record.
    
    Args:
        session: Database session
        meeting_id: Meeting ID
        **kwargs: Fields to update
    
    Returns:
        Updated Meeting object or None
    """
    from backend.models.meeting import Meeting
    
    try:
        meeting = session.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            logger.warning(f"Meeting {meeting_id} not found")
            return None
        
        for key, value in kwargs.items():
            if hasattr(meeting, key):
                setattr(meeting, key, value)
        
        session.commit()
        session.refresh(meeting)
        
        logger.info(f"Updated meeting: {meeting_id}")
        return meeting
        
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Error updating meeting {meeting_id}: {e}")
        raise


def delete_meeting(session: Session, meeting_id: int) -> bool:
    """
    Delete a meeting record.
    
    Args:
        session: Database session
        meeting_id: Meeting ID
    
    Returns:
        True if deleted, False otherwise
    """
    from backend.models.meeting import Meeting
    
    try:
        meeting = session.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            logger.warning(f"Meeting {meeting_id} not found")
            return False
        
        session.delete(meeting)
        session.commit()
        
        logger.info(f"Deleted meeting: {meeting_id}")
        return True
        
    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Error deleting meeting {meeting_id}: {e}")
        raise


def search_meetings(
    session: Session,
    query: str,
    limit: int = 50
) -> List['Meeting']:
    """
    Search meetings by title or transcript content.
    
    Args:
        session: Database session
        query: Search query
        limit: Maximum number of results
    
    Returns:
        List of matching Meeting objects
    """
    from backend.models.meeting import Meeting
    
    try:
        search_pattern = f"%{query}%"
        meetings = (
            session.query(Meeting)
            .filter(
                (Meeting.title.ilike(search_pattern)) |
                (Meeting.transcript.ilike(search_pattern))
            )
            .order_by(desc(Meeting.created_at))
            .limit(limit)
            .all()
        )
        return meetings
    except SQLAlchemyError as e:
        logger.error(f"Error searching meetings: {e}")
        return []


#!/usr/bin/env python3
"""
Database initialization script.

This script creates all necessary database tables for the Meeting Analytics System.
"""
import sys
import os
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.core.storage import initialize_database, get_db_manager
from backend.models.meeting import Base

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def init_database(database_url: str = None):
    """
    Initialize the database and create all tables.
    
    Args:
        database_url: PostgreSQL connection URL (optional, uses env var if not provided)
    """
    # Get database URL
    if not database_url:
        database_url = os.getenv(
            "DATABASE_URL",
            "postgresql://meeting_user:meeting_pass@localhost:5432/meeting_analytics"
        )
    
    logger.info(f"Initializing database...")
    logger.info(f"Database URL: {database_url.split('@')[1] if '@' in database_url else 'Not specified'}")
    
    try:
        # Initialize database manager
        logger.info("Connecting to database...")
        db_manager = initialize_database(database_url)
        
        # Create all tables
        logger.info("Creating database tables...")
        db_manager.create_tables()
        
        # Test connection
        logger.info("Testing database connection...")
        session = db_manager.get_session()
        session.execute("SELECT 1")
        session.close()
        
        logger.info("✅ Database initialized successfully!")
        logger.info("Tables created:")
        logger.info("  - meetings")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        return False


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Initialize Meeting Analytics Database")
    parser.add_argument(
        "--database-url",
        type=str,
        help="PostgreSQL connection URL (default: from DATABASE_URL env var)"
    )
    
    args = parser.parse_args()
    
    success = init_database(args.database_url)
    
    if success:
        print("\n✅ Database initialization complete!")
        print("\nYou can now start the backend API:")
        print("  python -m backend.api.main")
        sys.exit(0)
    else:
        print("\n❌ Database initialization failed!")
        print("\nPlease check the error messages above and ensure:")
        print("  1. PostgreSQL is running")
        print("  2. Database credentials are correct")
        print("  3. Database exists or user has CREATE DATABASE privilege")
        sys.exit(1)


if __name__ == "__main__":
    main()


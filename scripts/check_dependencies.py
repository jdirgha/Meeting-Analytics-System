#!/usr/bin/env python3
"""
Check if all required dependencies are installed and working.
"""
import sys
import subprocess


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    required = (3, 10)
    
    if version >= required:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} "
              f"(requires {required[0]}.{required[1]}+)")
        return False


def check_command(command: str, friendly_name: str = None) -> bool:
    """Check if a command is available."""
    friendly_name = friendly_name or command
    try:
        subprocess.run(
            [command, '--version'],
            capture_output=True,
            check=True
        )
        print(f"✅ {friendly_name}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"❌ {friendly_name} not found")
        return False


def check_python_package(package: str, friendly_name: str = None) -> bool:
    """Check if a Python package is installed."""
    friendly_name = friendly_name or package
    try:
        __import__(package)
        print(f"✅ {friendly_name}")
        return True
    except ImportError:
        print(f"❌ {friendly_name} not installed")
        return False


def check_database():
    """Check database connection."""
    try:
        import psycopg2
        print(f"✅ PostgreSQL driver (psycopg2)")
        return True
    except ImportError:
        print(f"❌ PostgreSQL driver not installed")
        return False


def main():
    """Main function."""
    print("=" * 60)
    print("Meeting Analytics - Dependency Check")
    print("=" * 60)
    print()
    
    all_ok = True
    
    # System dependencies
    print("System Dependencies:")
    all_ok &= check_python_version()
    all_ok &= check_command('ffmpeg', 'FFmpeg')
    all_ok &= check_command('psql', 'PostgreSQL client')
    print()
    
    # Core Python packages
    print("Core Python Packages:")
    all_ok &= check_python_package('fastapi', 'FastAPI')
    all_ok &= check_python_package('uvicorn', 'Uvicorn')
    all_ok &= check_python_package('sqlalchemy', 'SQLAlchemy')
    all_ok &= check_database()
    print()
    
    # ML/AI packages
    print("ML/AI Packages:")
    all_ok &= check_python_package('whisper', 'OpenAI Whisper')
    all_ok &= check_python_package('bertopic', 'BERTopic')
    all_ok &= check_python_package('sentence_transformers', 'Sentence Transformers')
    print()
    
    # Dashboard packages
    print("Dashboard Packages:")
    all_ok &= check_python_package('streamlit', 'Streamlit')
    all_ok &= check_python_package('plotly', 'Plotly')
    all_ok &= check_python_package('pandas', 'Pandas')
    print()
    
    # Summary
    print("=" * 60)
    if all_ok:
        print("✅ All dependencies are installed!")
        print()
        print("Next steps:")
        print("1. Initialize database: python scripts/init_db.py")
        print("2. Start backend: python -m backend.api.main")
        print("3. Start dashboard: streamlit run dashboard/app.py")
    else:
        print("❌ Some dependencies are missing")
        print()
        print("To install missing dependencies:")
        print("1. pip install -r requirements.txt")
        print("2. pip install -r requirements-dashboard.txt")
        print()
        print("For system dependencies:")
        print("- macOS: brew install postgresql ffmpeg")
        print("- Ubuntu: sudo apt-get install postgresql ffmpeg")
    print("=" * 60)
    
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()


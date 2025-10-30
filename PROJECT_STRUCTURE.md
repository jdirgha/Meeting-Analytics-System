# Meeting Analytics System - Project Structure

## Complete File Tree

```
meeting-analytics/
│
├── README.md                          # Comprehensive documentation
├── SETUP_GUIDE.md                     # Quick setup instructions
├── PROJECT_STRUCTURE.md               # This file
├── Makefile                           # Convenient make commands
├── requirements.txt                   # Backend Python dependencies
├── requirements-dashboard.txt         # Dashboard Python dependencies
├── .env.example                       # Environment variables template
├── .gitignore                         # Git ignore rules
│
├── backend/                           # Backend API services
│   ├── __init__.py
│   │
│   ├── api/                          # FastAPI application
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app initialization & startup
│   │   ├── routes.py                 # REST API endpoints
│   │   └── websocket.py              # WebSocket handlers for real-time updates
│   │
│   ├── core/                         # Core business logic
│   │   ├── __init__.py
│   │   ├── transcribe.py             # Whisper ASR transcription
│   │   ├── summarize.py              # LLM summarization wrapper
│   │   ├── topics.py                 # BERTopic topic modeling
│   │   └── storage.py                # Database CRUD operations
│   │
│   └── models/                       # Database models
│       ├── __init__.py
│       └── meeting.py                # SQLAlchemy Meeting model
│
├── dashboard/                         # Streamlit UI
│   └── app.py                        # Dashboard application
│
├── docker/                           # Docker configuration
│   ├── Dockerfile.backend            # Backend container
│   ├── Dockerfile.dashboard          # Dashboard container
│   └── docker-compose.yml            # Multi-container orchestration
│
├── scripts/                          # Utility scripts
│   ├── init_db.py                    # Database initialization
│   ├── test_upload.py                # Test file upload
│   ├── create_test_audio.py          # Generate test audio
│   └── check_dependencies.py         # Check system dependencies
│
└── data/                             # Data storage
    ├── uploads/                      # Uploaded audio files
    │   └── .gitkeep
    └── sample_audio/                 # Sample/test audio files
        └── .gitkeep
```

## Module Descriptions

### Backend API (`backend/api/`)

**main.py**
- FastAPI application initialization
- Middleware configuration (CORS)
- Startup/shutdown event handlers
- Database initialization
- Health check endpoint

**routes.py**
- POST `/api/v1/meetings/upload` - Upload and process audio
- GET `/api/v1/meetings` - List all meetings
- GET `/api/v1/meetings/{id}` - Get meeting details
- DELETE `/api/v1/meetings/{id}` - Delete meeting
- GET `/api/v1/meetings/search/{query}` - Search meetings
- POST `/api/v1/meetings/{id}/reanalyze` - Reprocess meeting

**websocket.py**
- WebSocket endpoint for real-time transcript streaming
- Connection management
- Message broadcasting

### Core Logic (`backend/core/`)

**transcribe.py**
- `WhisperTranscriber` class for audio transcription
- Lazy model loading
- Segment-level timestamps
- Language detection

**summarize.py**
- `BaseSummarizer` abstract class
- `SimpleSummarizer` - Extractive summarization (no API keys)
- `OpenAISummarizer` - GPT-based summarization (commented)
- Pluggable interface for any LLM provider
- Action item extraction
- Key point extraction

**topics.py**
- `TopicModeler` class using BERTopic
- Text segmentation for analysis
- Topic clustering and naming
- Keyword extraction

**storage.py**
- `DatabaseManager` for connection pooling
- CRUD operations: create, read, update, delete
- Search functionality
- Session management

### Database Models (`backend/models/`)

**meeting.py**
- `Meeting` SQLAlchemy model
- Fields: id, title, audio_path, transcript, summary, topics, etc.
- JSON fields for flexible data storage
- Timestamps for auditing
- `to_dict()` serialization method

### Dashboard (`dashboard/`)

**app.py**
- Multi-page Streamlit application
- Pages:
  - Overview dashboard with metrics and analytics
  - Upload page for new meetings
  - Detail view for individual meetings
- Interactive visualizations with Plotly
- Real-time API communication

### Docker (`docker/`)

**Dockerfile.backend**
- Python 3.10 slim base
- System dependencies (FFmpeg, PostgreSQL client)
- Python package installation
- Backend code and scripts

**Dockerfile.dashboard**
- Python 3.10 slim base
- Dashboard-specific dependencies
- Streamlit configuration

**docker-compose.yml**
- PostgreSQL service (port 5432)
- Backend API service (port 8000)
- Dashboard service (port 8501)
- Volume mounts for data persistence
- Health checks
- Network configuration

### Scripts (`scripts/`)

**init_db.py**
- Database connection testing
- Table creation
- Initial setup validation

**test_upload.py**
- API health check
- File upload testing
- Result display

**create_test_audio.py**
- Generate test audio using TTS
- macOS `say` command support
- gTTS library support

**check_dependencies.py**
- System dependency verification
- Python package checking
- Database driver validation

## Data Flow

```
1. User uploads audio file
   ↓
2. API saves file to data/uploads/
   ↓
3. Whisper transcribes audio → transcript
   ↓
4. Summarizer generates → summary, action items, key points
   ↓
5. BERTopic extracts → topics and themes
   ↓
6. All data stored in PostgreSQL
   ↓
7. Dashboard displays results
```

## API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint with API info |
| GET | `/health` | Health check |
| POST | `/api/v1/meetings/upload` | Upload and process audio |
| GET | `/api/v1/meetings` | List meetings |
| GET | `/api/v1/meetings/{id}` | Get meeting details |
| DELETE | `/api/v1/meetings/{id}` | Delete meeting |
| GET | `/api/v1/meetings/search/{query}` | Search meetings |
| POST | `/api/v1/meetings/{id}/reanalyze` | Reanalyze meeting |
| WS | `/ws/transcribe/{id}` | Real-time transcript stream |
| WS | `/ws/status` | System status updates |

## Database Schema

### meetings table

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key (auto-increment) |
| title | VARCHAR(255) | Meeting title |
| audio_path | VARCHAR(512) | Path to audio file |
| language | VARCHAR(10) | Language code (e.g., 'en') |
| duration | FLOAT | Duration in seconds |
| transcript | TEXT | Full transcript |
| summary | TEXT | Generated summary |
| action_items | JSON | Array of action items |
| key_points | JSON | Array of key points |
| topics | JSON | Topic modeling results |
| metadata | JSON | Additional metadata |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update time |

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | postgresql://... | PostgreSQL connection URL |
| HOST | 0.0.0.0 | Backend host |
| PORT | 8000 | Backend port |
| DATA_DIR | ./data/uploads | Audio file storage |
| SUMMARIZER_TYPE | simple | Summarization provider |
| WHISPER_MODEL_SIZE | base | Whisper model size |
| API_BASE_URL | http://localhost:8000/api/v1 | API URL for dashboard |
| LOG_LEVEL | INFO | Logging level |

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Uvicorn** - ASGI server
- **SQLAlchemy** - ORM for database
- **psycopg2** - PostgreSQL driver
- **Whisper** - Speech recognition
- **BERTopic** - Topic modeling
- **Sentence Transformers** - Embeddings

### Frontend
- **Streamlit** - Dashboard framework
- **Plotly** - Interactive visualizations
- **Pandas** - Data manipulation

### Infrastructure
- **PostgreSQL** - Relational database
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

## Quick Commands

```bash
# Check dependencies
make check

# Install dependencies
make install

# Setup database
make setup-db

# Start with Docker (easiest)
make docker-up

# Start manually
make start-backend    # Terminal 1
make start-dashboard  # Terminal 2

# Test
make create-test      # Create test audio
make test-upload      # Upload test file

# Stop Docker
make docker-down

# View help
make help
```

## Port Reference

- **8000**: Backend API
- **8501**: Streamlit Dashboard
- **5432**: PostgreSQL Database (Docker)

## Key Features Implementation

✅ Audio Upload & Storage
✅ Whisper Transcription
✅ LLM Summarization (Pluggable)
✅ Topic Modeling (BERTopic)
✅ Action Item Extraction
✅ Key Point Extraction
✅ RESTful API
✅ WebSocket Support
✅ PostgreSQL Storage
✅ Streamlit Dashboard
✅ Docker Support
✅ Health Checks
✅ Search Functionality
✅ Reanalysis Feature

## Next Steps After Setup

1. ✅ Run dependency check: `make check`
2. ✅ Initialize database: `make setup-db`
3. ✅ Start services: `make docker-up`
4. ✅ Create test audio: `make create-test`
5. ✅ Upload test file: `make test-upload`
6. ✅ View dashboard: http://localhost:8501

---

**Full documentation:** README.md  
**Quick setup:** SETUP_GUIDE.md


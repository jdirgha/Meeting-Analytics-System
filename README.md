# Meeting Analytics System

A comprehensive meeting analytics platform built with React and FastAPI. This system automatically transcribes audio recordings, extracts insights, identifies discussion topics, and presents everything through an interactive dashboard.

## Features

- **Audio Transcription**: Converts meeting audio to text using OpenAI's Whisper ASR
- **Live Recording**: Real-time transcription with microphone input
- **Topic Modeling**: Identifies and clusters discussion themes using BERTopic
- **Smart Summarization**: Generates summaries and extracts action items using LLM
- **Engagement Analytics**: Analyzes speaking patterns and engagement metrics
- **Modern UI**: Material UI dashboard with interactive visualizations using Recharts
- **Real-time Updates**: WebSocket support for streaming transcription
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Database Storage**: SQLite for local development, PostgreSQL for production
- **Docker Support**: Containerized deployment with Docker Compose

## Architecture

```
meeting-analytics/
├── frontend/                   # React + Material UI Dashboard
│   ├── src/
│   │   ├── layout/            # Sidebar, Topbar
│   │   ├── pages/             # Dashboard, MeetingList, MeetingDetail, LiveMeeting
│   │   ├── components/        # SummaryCard, Charts, TranscriptViewer
│   │   ├── api/               # Axios API client
│   │   ├── App.jsx            # Main app component
│   │   └── index.jsx          # Entry point
│   ├── package.json
│   └── vite.config.js
│
├── backend/                    # FastAPI Backend
│   ├── api/
│   │   ├── main.py            # FastAPI application
│   │   ├── routes.py          # REST API endpoints
│   │   └── websocket.py       # WebSocket handlers for live transcription
│   ├── services/              # Business logic
│   │   ├── transcribe.py      # Whisper transcription
│   │   ├── summarize.py       # LLM summarization
│   │   ├── topics.py          # BERTopic modeling
│   │   ├── engagement.py      # Engagement metrics
│   │   └── storage.py         # Database operations
│   └── models/
│       └── meeting.py         # SQLAlchemy ORM models
│
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── docker-compose.yml
│   └── nginx.conf
│
├── scripts/                    # Utility scripts
└── data/                       # Data storage
```

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- FFmpeg (for audio processing)

### Local Development Setup

#### Backend

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install FFmpeg
brew install ffmpeg  # macOS
# or
sudo apt install ffmpeg  # Linux

# Start backend (uses SQLite by default)
python3 -m backend.api.main
```

The backend will start on http://localhost:8000

#### Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will start on http://localhost:3001

### Docker Setup

```bash
# Start all services
docker-compose -f docker/docker-compose.yml up -d

# Check status
docker-compose -f docker/docker-compose.yml ps

# View logs
docker-compose -f docker/docker-compose.yml logs -f
```

Access the application:
- Dashboard: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Usage

### Upload Meeting Recording

1. Navigate to the Meetings page
2. Click "Upload Meeting" 
3. Enter a title and select an audio/video file
4. Wait for processing (transcription, summarization, topic extraction)
5. View results in the meeting detail page

### Live Meeting Recording

1. Navigate to "Live Meeting" in the sidebar
2. Enter a meeting title
3. Click "Start Recording" and allow microphone access
4. Speak naturally - transcript appears in real-time
5. Click "Stop Recording" when finished
6. Save the meeting to generate analytics

### View Analytics

The Meeting Detail page provides:

**Transcript Panel:**
- Full searchable transcript with timestamps
- Word and character counts
- Segment navigation

**Analytics Panel:**
- Summary with action items and key points
- Topic distribution visualization
- Engagement timeline showing speaking patterns

### Dashboard Overview

- Total meetings count and aggregate statistics
- Recent meetings timeline
- Top discussion topics across all meetings
- Quick access to recent meetings

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint with API info |
| GET | `/health` | Health check |
| POST | `/api/v1/meetings/upload` | Upload and process audio file |
| POST | `/api/v1/meetings/live/save` | Save completed live recording |
| GET | `/api/v1/meetings` | List all meetings (with pagination) |
| GET | `/api/v1/meetings/{id}` | Get meeting details |
| DELETE | `/api/v1/meetings/{id}` | Delete meeting |
| GET | `/api/v1/meetings/search/{query}` | Search meetings by content |
| POST | `/api/v1/meetings/{id}/reanalyze` | Reprocess meeting analysis |
| WS | `/ws/transcribe/{id}` | Real-time transcript stream |
| WS | `/ws/live/{id}` | Live audio streaming and transcription |
| WS | `/ws/status` | System status updates |

### Example API Usage

```bash
# Upload a meeting
curl -X POST "http://localhost:8000/api/v1/meetings/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@meeting.mp3" \
  -F "title=Team Standup"

# Get all meetings
curl "http://localhost:8000/api/v1/meetings?limit=10&offset=0"

# Get specific meeting
curl "http://localhost:8000/api/v1/meetings/1"

# Search meetings
curl "http://localhost:8000/api/v1/meetings/search/project%20deadline"
```

## Tech Stack

### Frontend
- React 18
- Material UI 5
- React Router 6
- Recharts for data visualization
- Axios for HTTP requests
- Vite as build tool

### Backend
- FastAPI
- Uvicorn ASGI server
- SQLAlchemy ORM
- SQLite (development) / PostgreSQL (production)
- OpenAI Whisper for speech recognition
- BERTopic for topic modeling
- Sentence Transformers for embeddings

## Database Schema

### meetings table

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| title | VARCHAR(255) | Meeting title |
| audio_path | VARCHAR(512) | Path to audio file (null for live recordings) |
| language | VARCHAR(10) | Language code |
| duration | FLOAT | Duration in seconds |
| transcript | TEXT | Full transcript |
| summary | TEXT | Generated summary |
| action_items | JSON | Array of action items |
| key_points | JSON | Array of key points |
| topics | JSON | Topic modeling results |
| extra_data | JSON | Engagement stats, file info, etc. |
| created_at | TIMESTAMP | Creation time |
| updated_at | TIMESTAMP | Last update time |

## Configuration

### Environment Variables

**Backend:**
```env
DATABASE_URL=sqlite:///./meeting_analytics.db
DATA_DIR=./data/uploads
SUMMARIZER_TYPE=simple
WHISPER_MODEL_SIZE=base
HOST=0.0.0.0
PORT=8000
```

**Frontend:**
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
```

### Whisper Model Selection

Available models (set via `WHISPER_MODEL_SIZE`):

- **tiny**: Fastest, lowest accuracy (1GB RAM)
- **base**: Good balance, recommended (1GB RAM)
- **small**: Better accuracy (2GB RAM)
- **medium**: High accuracy (5GB RAM)
- **large**: Best accuracy (10GB RAM)

### Database Configuration

By default, the system uses SQLite for easy local development. To use PostgreSQL:

```bash
# Setup PostgreSQL
brew services start postgresql  # macOS
sudo systemctl start postgresql  # Linux

# Create database and user
psql postgres -c "CREATE DATABASE meeting_analytics;"
psql postgres -c "CREATE USER meeting_user WITH PASSWORD 'your_password';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE meeting_analytics TO meeting_user;"

# Update environment variable
export DATABASE_URL="postgresql://meeting_user:your_password@localhost:5432/meeting_analytics"
```

### Custom LLM Integration

The system uses a pluggable summarization interface. Default is simple extractive summarization (no API keys required).

To integrate your own LLM (OpenAI, Gemini, Claude, etc.):

1. Edit `backend/services/summarize.py`
2. Create a new class inheriting from `BaseSummarizer`
3. Implement `summarize()`, `extract_action_items()`, and `extract_key_points()` methods
4. Register in `initialize_summarizer()` function

Example:

```python
class CustomLLMSummarizer(BaseSummarizer):
    def __init__(self, api_key: str):
        self.api_key = api_key
        # Initialize your LLM client
    
    def summarize(self, text: str, max_length: Optional[int] = None) -> str:
        # Call your LLM API
        return summary
    
    def extract_action_items(self, text: str) -> List[str]:
        # Extract action items using LLM
        return action_items
```

## Development

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start dev server with hot reload
npm start

# Build for production
npm run build

# Preview production build
npm run preview
```

### Backend Development

```bash
# Start with auto-reload
python3 -m backend.api.main

# Or use uvicorn directly
uvicorn backend.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Troubleshooting

### SSL Certificate Error

If you encounter SSL certificate errors when downloading Whisper models, the system automatically bypasses SSL verification for local development.

### FFmpeg Not Found

Install FFmpeg:
```bash
brew install ffmpeg  # macOS
sudo apt install ffmpeg  # Linux
```

### Port Already in Use

If port 3001 or 8000 is already in use, you can change the ports:

**Frontend:** Edit `vite.config.js`
```javascript
server: {
  port: 3002,  // Change to desired port
  // ...
}
```

**Backend:** Edit environment variable or command line
```bash
PORT=8001 python3 -m backend.api.main
```

### WebSocket Connection Failed

Make sure:
1. Backend is running on port 8000
2. Frontend proxy is configured correctly in `vite.config.js`
3. Check browser console for detailed error messages
4. Microphone permissions are granted for live recording

### Database Issues

If you encounter database errors:
```bash
# For SQLite (delete and recreate)
rm meeting_analytics.db
python3 -m backend.api.main  # Will recreate tables automatically

# For PostgreSQL (check connection)
psql meeting_analytics -U meeting_user
```

### Out of Memory

Use a smaller Whisper model:
```env
WHISPER_MODEL_SIZE=tiny
```

## Processing Pipeline

```
Audio Input → Whisper Transcription → Text Segmentation →
LLM Summarization → Topic Modeling (BERTopic) → 
Engagement Analysis → Database Storage
```

## Deployment

### Docker Deployment

```bash
# Build all services
docker-compose -f docker/docker-compose.yml build

# Start services
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Stop services
docker-compose -f docker/docker-compose.yml down
```

### AWS Deployment

1. Launch EC2 instance (t2.large or larger recommended)

2. Install Docker:
```bash
sudo yum update -y
sudo yum install docker -y
sudo systemctl start docker
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

3. Deploy application:
```bash
git clone <your-repo-url>
cd meeting-analytics
docker-compose -f docker/docker-compose.yml up -d
```

4. Configure Security Group:
- Port 3000 (Frontend)
- Port 8000 (Backend API)
- Port 5432 (PostgreSQL - internal only)

## Roadmap

Future improvements planned:
- Speaker diarization (identify individual speakers)
- Sentiment analysis
- Multi-file batch processing
- Calendar integration
- Export to PDF/Word
- Meeting comparison
- Advanced search filters
- Mobile responsive improvements

## License

This project is provided as-is for educational and commercial use.

## Acknowledgments

Built with:
- OpenAI Whisper for speech-to-text
- BERTopic for topic modeling
- FastAPI for backend framework
- React and Material UI for frontend
- SQLAlchemy for database ORM

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review application logs
3. Check API documentation at http://localhost:8000/docs

---

Built with Python, React, and open-source AI models.

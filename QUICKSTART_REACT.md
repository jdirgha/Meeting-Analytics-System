# Meeting Analytics - Quick Start with React Dashboard 🚀

Get up and running with the modern React + Material UI dashboard in **5 minutes**!

## ⚡ Fastest Way: Docker

### 1. Start All Services

```bash
cd /Users/dirghajivani/Desktop/meeting
docker-compose -f docker/docker-compose.yml up -d
```

### 2. Wait for Services (30-60 seconds)

```bash
docker-compose -f docker/docker-compose.yml ps
```

You should see:
- ✅ `meeting_analytics_db` - Running
- ✅ `meeting_analytics_backend` - Running
- ✅ `meeting_analytics_frontend` - Running

### 3. Access the Dashboard

**Frontend (React)**: http://localhost:3000  
**Backend API**: http://localhost:8000  
**API Docs**: http://localhost:8000/docs

### 4. Upload Your First Meeting

1. Open http://localhost:3000
2. Click **"Meetings"** in the sidebar
3. Click **"Upload Meeting"** button
4. Enter a title and select an audio file
5. Wait 1-3 minutes for processing
6. View the results!

---

## 💻 Local Development Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 13+
- FFmpeg

### Backend Setup (Terminal 1)

```bash
# Install Python dependencies
pip install -r requirements.txt

# Setup PostgreSQL
brew services start postgresql  # macOS
psql postgres -c "CREATE DATABASE meeting_analytics;"
psql postgres -c "CREATE USER meeting_user WITH PASSWORD 'meeting_pass';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE meeting_analytics TO meeting_user;"

# Initialize database
python scripts/init_db.py

# Start backend
python -m backend.api.main
```

**Backend running at**: http://localhost:8000

### Frontend Setup (Terminal 2)

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

**Frontend running at**: http://localhost:3000

---

## 🎨 Dashboard Features

### Pages

#### 1. **Dashboard** (`/dashboard`)
- Overview metrics (meetings, duration, topics, actions)
- Recent meetings timeline
- Top discussion topics chart
- Quick access to recent meetings

#### 2. **Meetings List** (`/meetings`)
- Table of all meetings
- Upload new meetings
- Search and filter
- Delete meetings

#### 3. **Meeting Detail** (`/meetings/:id`)
- **Left Panel**: Full searchable transcript
- **Right Panel**:
  - Summary with action items and key points
  - Topic distribution bar chart
  - Engagement timeline chart

### Navigation
- **Sidebar**: Dashboard, Meetings
- **Topbar**: Upload button, menu toggle

---

## 📊 Features Overview

| Feature | Description |
|---------|-------------|
| 🎙️ **Transcription** | Automatic speech-to-text using Whisper |
| 📝 **Summarization** | AI-generated summaries and action items |
| 🏷️ **Topic Modeling** | Identify discussion themes with BERTopic |
| 📈 **Engagement** | Speaking patterns and engagement metrics |
| 🔍 **Search** | Search across all meetings and transcripts |
| 📊 **Visualizations** | Interactive charts with Recharts |
| ⚡ **Real-time** | WebSocket support for live updates |
| 🌙 **Modern UI** | Beautiful Material UI components |

---

## 🧪 Test with Sample Audio

### Create Test Audio (macOS)

```bash
# Generate test audio
say "This is a test meeting about our quarterly planning session" -o test.aiff
ffmpeg -i test.aiff test.mp3

# Upload via command line
curl -X POST "http://localhost:8000/api/v1/meetings/upload" \
  -F "file=@test.mp3" \
  -F "title=Test Meeting"
```

### Or Use Python Script

```bash
# Generate test audio
python scripts/create_test_audio.py

# Upload it
python scripts/test_upload.py data/sample_audio/test_meeting.mp3
```

---

## 🔧 Configuration

### Frontend Environment

Create `frontend/.env`:
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
```

### Backend Environment

Edit `.env`:
```env
DATABASE_URL=postgresql://meeting_user:meeting_pass@localhost:5432/meeting_analytics
WHISPER_MODEL_SIZE=base  # tiny, base, small, medium, large
SUMMARIZER_TYPE=simple
```

---

## 🎯 Common Tasks

### Upload Meeting via UI
1. Go to http://localhost:3000/meetings
2. Click "Upload Meeting"
3. Fill in title and select file
4. Click "Upload"

### View Meeting Analysis
1. Click on any meeting from the list
2. Or go directly: http://localhost:3000/meetings/{id}

### Search Meetings
1. Use the search box in the meetings list
2. Or via API: `GET /api/v1/meetings/search/{query}`

### Delete Meeting
1. Click the delete icon in the meetings list
2. Or from the meeting detail page
3. Confirm deletion

---

## 🐳 Docker Commands

```bash
# Start
docker-compose -f docker/docker-compose.yml up -d

# Stop
docker-compose -f docker/docker-compose.yml down

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Restart specific service
docker-compose -f docker/docker-compose.yml restart frontend

# Rebuild
docker-compose -f docker/docker-compose.yml up -d --build
```

---

## 🔍 Troubleshooting

### Frontend won't start

**Check backend is running:**
```bash
curl http://localhost:8000/health
```

**Check environment variables:**
```bash
cat frontend/.env
```

### Backend connection error

**Verify API URL in browser console:**
- Open DevTools → Network tab
- Should see requests to `http://localhost:8000/api/v1`

**Fix CORS issues:**
Backend allows all origins by default in development. Check `backend/api/main.py` CORS settings.

### Upload fails

**Check file format:**
Supported: MP3, WAV, MP4, M4A, OGG, FLAC

**Check file size:**
Large files may timeout. Increase timeout in `frontend/src/api/client.js`:
```javascript
timeout: 900000, // 15 minutes
```

### Database connection error

```bash
# Check PostgreSQL is running
brew services list | grep postgresql

# Test connection
psql meeting_analytics -U meeting_user
```

---

## 📱 Tech Stack

### Frontend
- React 18
- Material UI 5
- React Router 6
- Recharts
- Axios
- Vite

### Backend
- FastAPI
- Whisper (OpenAI)
- BERTopic
- SQLAlchemy
- PostgreSQL

---

## 🎉 You're Ready!

Your Meeting Analytics Dashboard is running! Try these next:

1. ✅ Upload a meeting
2. ✅ View the transcript
3. ✅ Check the topics
4. ✅ Review action items
5. ✅ Explore engagement metrics

**Need more help?** Check the full README.md

---

**Enjoy your modern meeting analytics dashboard! 🎤📊✨**


# Meeting Analytics System - Quick Start 🚀

Welcome! This guide will get you running in **5 minutes** using Docker.

## ⚡ Fastest Method (Docker)

### Step 1: Start Services

```bash
cd /Users/dirghajivani/Desktop/meeting
docker-compose -f docker/docker-compose.yml up -d
```

Wait 30-60 seconds for services to initialize.

### Step 2: Access the System

Open your browser:
- **Dashboard**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

### Step 3: Test with Sample Audio

**Option A: Create test audio (macOS)**
```bash
# Generate test audio
say "This is a test meeting about project planning" -o test.aiff
ffmpeg -i test.aiff test.mp3

# Upload via dashboard
# Go to http://localhost:8501 → Upload Meeting → Select test.mp3
```

**Option B: Use Python script**
```bash
# Create test audio
python scripts/create_test_audio.py

# Upload it
python scripts/test_upload.py data/sample_audio/test_meeting.mp3
```

### Step 4: View Results

1. Go to http://localhost:8501
2. Click on your meeting
3. Explore:
   - 📝 Summary
   - 📄 Transcript
   - 🏷️ Topics
   - ✅ Action Items
   - 🔑 Key Points

### Stop Services

```bash
docker-compose -f docker/docker-compose.yml down
```

---

## 🛠️ Alternative: Local Development

### Prerequisites
- Python 3.10+
- PostgreSQL
- FFmpeg

### Quick Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt
pip install -r requirements-dashboard.txt

# 2. Setup PostgreSQL
brew services start postgresql  # or: sudo systemctl start postgresql
psql postgres -c "CREATE DATABASE meeting_analytics;"
psql postgres -c "CREATE USER meeting_user WITH PASSWORD 'meeting_pass';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE meeting_analytics TO meeting_user;"

# 3. Initialize database
python scripts/init_db.py

# 4. Start backend (Terminal 1)
python -m backend.api.main

# 5. Start dashboard (Terminal 2)
streamlit run dashboard/app.py
```

---

## 📊 What You Can Do

✅ **Upload audio files** (MP3, WAV, MP4, M4A, OGG, FLAC)  
✅ **Auto-transcribe** using Whisper AI  
✅ **Extract topics** with BERTopic  
✅ **Generate summaries** with LLM  
✅ **Find action items** automatically  
✅ **Search meetings** by content  
✅ **View analytics** and visualizations  

---

## 🔧 Configuration

### Change Whisper Model (for accuracy vs speed)

Edit `.env`:
```env
WHISPER_MODEL_SIZE=base  # Options: tiny, base, small, medium, large
```

- **tiny**: Fastest, least accurate
- **base**: Good balance (default)
- **small**: Better accuracy
- **medium**: High accuracy
- **large**: Best accuracy (slowest)

### Add Your Own LLM

The summarization is pluggable! See `backend/core/summarize.py` to add:
- OpenAI GPT
- Google Gemini
- Anthropic Claude
- Mistral
- Local LLaMA

---

## 📚 Key Files

| File | Description |
|------|-------------|
| `README.md` | Full documentation |
| `SETUP_GUIDE.md` | Detailed setup guide |
| `PROJECT_STRUCTURE.md` | Architecture overview |
| `Makefile` | Convenient commands |

---

## 🎯 Common Commands

```bash
# Using Makefile
make docker-up          # Start with Docker
make docker-down        # Stop Docker services
make docker-logs        # View logs
make check              # Check dependencies
make install            # Install dependencies
make setup-db           # Initialize database
make create-test        # Create test audio
make test-upload        # Test upload

# Manual
docker-compose -f docker/docker-compose.yml up -d
docker-compose -f docker/docker-compose.yml logs -f
python scripts/create_test_audio.py
python scripts/test_upload.py <file>
```

---

## ❓ Troubleshooting

### "Port already in use"
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### "Database connection failed"
```bash
# Start PostgreSQL
brew services start postgresql      # macOS
sudo systemctl start postgresql     # Linux

# Check status
brew services list | grep postgresql
```

### "FFmpeg not found"
```bash
# Install FFmpeg
brew install ffmpeg                 # macOS
sudo apt-get install ffmpeg         # Ubuntu
```

### Docker services won't start
```bash
# Check Docker is running
docker ps

# View logs
docker-compose -f docker/docker-compose.yml logs

# Rebuild
docker-compose -f docker/docker-compose.yml up -d --build
```

---

## 🎉 You're Ready!

1. ✅ Services running: `docker-compose -f docker/docker-compose.yml up -d`
2. ✅ Dashboard: http://localhost:8501
3. ✅ Upload a meeting and explore!

For more details, see:
- **Full documentation**: `README.md`
- **Architecture**: `PROJECT_STRUCTURE.md`
- **API docs**: http://localhost:8000/docs

---

**Questions?** Check the troubleshooting section or review the logs.

**Enjoy analyzing your meetings! 🎤📊**


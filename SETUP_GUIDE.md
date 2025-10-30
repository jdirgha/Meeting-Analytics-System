# Meeting Analytics System - Quick Setup Guide

## 🚀 Fastest Way to Get Started (Docker)

### Prerequisites
- Docker Desktop installed
- 8GB+ RAM available
- 5GB+ free disk space

### Steps

1. **Navigate to project directory**
```bash
cd meeting-analytics
```

2. **Start all services**
```bash
docker-compose -f docker/docker-compose.yml up -d
```

3. **Wait for services to start** (30-60 seconds)
```bash
docker-compose -f docker/docker-compose.yml ps
```

4. **Access the application**
- Dashboard: http://localhost:8501
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Test the System

1. Open the dashboard at http://localhost:8501
2. Click "📤 Upload Meeting"
3. Create a test audio file:
   ```bash
   # macOS
   say "This is a test meeting about project planning. We need to assign tasks and set deadlines." -o test.aiff
   ffmpeg -i test.aiff test.mp3
   ```
4. Upload `test.mp3` with title "Test Meeting"
5. Wait for processing (1-2 minutes)
6. View results in the dashboard!

### Stop Services
```bash
docker-compose -f docker/docker-compose.yml down
```

---

## 💻 Local Development Setup

### Prerequisites
- Python 3.10+
- PostgreSQL 13+
- FFmpeg

### Quick Steps

1. **Install dependencies**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dashboard.txt
```

2. **Setup PostgreSQL**
```bash
# Start PostgreSQL
brew services start postgresql  # macOS
# or
sudo systemctl start postgresql  # Linux

# Create database
psql postgres -c "CREATE DATABASE meeting_analytics;"
psql postgres -c "CREATE USER meeting_user WITH PASSWORD 'meeting_pass';"
psql postgres -c "GRANT ALL PRIVILEGES ON DATABASE meeting_analytics TO meeting_user;"
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env if needed
```

4. **Initialize database**
```bash
python scripts/init_db.py
```

5. **Start backend** (Terminal 1)
```bash
python -m backend.api.main
```

6. **Start dashboard** (Terminal 2)
```bash
streamlit run dashboard/app.py
```

7. **Access application**
- Dashboard: http://localhost:8501
- API: http://localhost:8000/docs

---

## 🔧 Configuration Options

### Whisper Model Size

Edit `.env`:
```env
WHISPER_MODEL_SIZE=base  # Options: tiny, base, small, medium, large
```

- **tiny**: Fastest, lowest accuracy (~1GB RAM)
- **base**: Good balance (recommended) (~1GB RAM)
- **small**: Better accuracy (~2GB RAM)
- **medium**: High accuracy (~5GB RAM)
- **large**: Best accuracy (~10GB RAM)

### Database Connection

Edit `.env`:
```env
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

---

## 🎯 Common Commands

### Docker

```bash
# Start services
docker-compose -f docker/docker-compose.yml up -d

# Stop services
docker-compose -f docker/docker-compose.yml down

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Restart a service
docker-compose -f docker/docker-compose.yml restart backend

# Rebuild after code changes
docker-compose -f docker/docker-compose.yml up -d --build
```

### Local Development

```bash
# Backend
python -m backend.api.main

# Dashboard
streamlit run dashboard/app.py

# Initialize database
python scripts/init_db.py

# Check database
psql meeting_analytics -c "SELECT * FROM meetings;"
```

---

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] API responds at http://localhost:8000/health
- [ ] API docs load at http://localhost:8000/docs
- [ ] Dashboard loads at http://localhost:8501
- [ ] Can upload a test audio file
- [ ] Transcription completes successfully
- [ ] Can view meeting in dashboard
- [ ] Topics are extracted
- [ ] Summary is generated

---

## 🆘 Troubleshooting

### Port Already in Use

```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in .env
PORT=8001
```

### Database Connection Failed

```bash
# Check if PostgreSQL is running
brew services list | grep postgresql  # macOS
sudo systemctl status postgresql      # Linux

# Test connection
psql meeting_analytics -U meeting_user
```

### Whisper Model Download Slow

First-time use downloads models (~1-3GB). Wait or:
```bash
# Pre-download models
python -c "import whisper; whisper.load_model('base')"
```

### Docker Out of Memory

Increase Docker memory:
- Docker Desktop → Settings → Resources → Memory → 8GB+

---

## 📚 Next Steps

1. ✅ Complete setup using this guide
2. 📤 Upload your first meeting
3. 📊 Explore the dashboard features
4. 🔧 Customize configuration for your needs
5. 📖 Read the full README.md for advanced features

---

**Need help?** Check the Troubleshooting section in README.md or review logs for error messages.


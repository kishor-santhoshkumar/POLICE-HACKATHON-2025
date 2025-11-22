# Running TOR Network Analyzer Without Docker

Since Docker is not installed on your system, here's how to run the project manually.

## Current Status

✅ **Frontend is running**: http://localhost:8081/

⚠️ **Backend needs to be started manually**

## Option 1: Install Docker (Recommended)

### Install Docker Desktop for Windows

1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop/
2. Install and restart your computer
3. Open PowerShell and run:
   ```bash
   docker-compose up
   ```

This is the easiest way to run the complete system.

## Option 2: Run Backend Manually (Advanced)

### Prerequisites

1. **Python 3.11+**
   - Download from: https://www.python.org/downloads/
   - Make sure to check "Add Python to PATH" during installation

2. **PostgreSQL 15+**
   - Download from: https://www.postgresql.org/download/windows/
   - During installation, set password: `forensic_pass_dev`
   - Create database: `tor_analyzer`

### Step 1: Install Python Dependencies

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Set Environment Variables

```bash
set DATABASE_URL=postgresql://forensic_user:forensic_pass_dev@localhost:5432/tor_analyzer
set CORS_ORIGINS=http://localhost:8081,http://localhost:8080
```

### Step 3: Create PostgreSQL Database

Open PostgreSQL command line (psql):

```sql
CREATE DATABASE tor_analyzer;
CREATE USER forensic_user WITH PASSWORD 'forensic_pass_dev';
GRANT ALL PRIVILEGES ON DATABASE tor_analyzer TO forensic_user;
```

### Step 4: Start Backend

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend will be available at: http://localhost:8000

## Option 3: Frontend Only (Demo Mode)

You can explore the frontend UI without the backend:

✅ **Frontend is already running**: http://localhost:8081/

**What works:**
- UI navigation
- Component interactions
- Visual design

**What doesn't work:**
- Data upload (needs backend)
- Correlation analysis (needs backend)
- PDF report generation (needs backend)
- Real statistics (needs backend)

## Current Frontend Status

The frontend is running and accessible at:
- **Local**: http://localhost:8081/
- **Network**: http://192.168.1.57:8081/

You can:
1. Open the URL in your browser
2. Explore the UI design
3. See the TN Police branding
4. View component layouts

To make it fully functional, you need to either:
- Install Docker and run `docker-compose up`
- Or manually set up Python + PostgreSQL and run the backend

## Quick Test (Frontend Only)

1. Open: http://localhost:8081/
2. You'll see:
   - ✅ TN Police branded header
   - ✅ Statistics dashboard (will show loading or 0s)
   - ✅ Data upload section
   - ✅ Network graph placeholder
   - ✅ Correlation results panel
   - ✅ Footer with disclaimers

3. Try clicking buttons:
   - "New Case" - Opens dialog (won't save without backend)
   - "Run Sample Investigation" - Will show error (needs backend)
   - "Run Analysis" - Will show error (needs backend)

## Recommended Next Steps

### For Full Functionality:

**Option A: Install Docker** (Easiest)
1. Install Docker Desktop
2. Restart computer
3. Run: `docker-compose up`
4. Access: http://localhost:8080

**Option B: Manual Setup** (Advanced)
1. Install Python 3.11+
2. Install PostgreSQL 15+
3. Follow "Option 2" steps above
4. Frontend: http://localhost:8081
5. Backend: http://localhost:8000

### For UI Preview Only:

Just open http://localhost:8081/ in your browser and explore the interface!

## Troubleshooting

### Frontend Port Already in Use

If you see "Port 8081 is in use", the frontend will automatically try the next available port. Check the terminal output for the actual port.

### Cannot Access Frontend

Make sure the npm dev server is running. Check the terminal for:
```
✓ VITE v5.4.19  ready in 5000 ms
➜  Local:   http://localhost:8081/
```

### Backend Connection Errors

If you see "Failed to fetch" errors in the browser console, it means the backend is not running. This is expected without Docker or manual backend setup.

## Summary

**Current State:**
- ✅ Frontend: Running on http://localhost:8081/
- ❌ Backend: Not running (requires Docker or manual setup)
- ❌ Database: Not running (requires Docker or manual setup)

**To Get Full Functionality:**
- Install Docker Desktop (recommended)
- Or manually set up Python + PostgreSQL

**To Preview UI:**
- Just open http://localhost:8081/ now!

---

**Note**: The frontend is fully integrated with the backend API. Once you start the backend (via Docker or manually), all features will work automatically.

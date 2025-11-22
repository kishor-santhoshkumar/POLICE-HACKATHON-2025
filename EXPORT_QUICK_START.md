# Export System - Quick Start Guide

## 🚀 System is Building

The Docker containers are currently rebuilding to install matplotlib for graph export functionality.

## ⏱️ Wait Time

The build will take approximately 3-5 minutes. You'll know it's ready when you see:
```
backend-1   | INFO:     Application startup complete.
frontend-1  | VITE ready in XXX ms
```

## 📋 Once Build Completes

### Step 1: Access Application
Open browser: **http://localhost:8080**

### Step 2: Run Sample Investigation
1. Click **"Run Sample Investigation"** button
2. Wait for success message (creates demo case with data)
3. Click **"Run Analysis"** button  
4. Wait 2-3 seconds for correlation to complete

### Step 3: See Export Options
After correlation completes, you'll see 6 new export buttons in the right sidebar:

```
Export Options:
┌──────────────┬──────────────┐
│ PDF Report   │ Graph PNG    │
├──────────────┼──────────────┤
│ Graph SVG    │ Results JSON │
├──────────────┼──────────────┤
│ Timeline JSON│ Timeline CSV │
└──────────────┴──────────────┘
```

### Step 4: Test Each Export

1. **PDF Report** - Click to download full forensic report
2. **Graph PNG** - Click to download network graph as image
3. **Graph SVG** - Click to download scalable vector graph
4. **Results JSON** - Click to download complete correlation data
5. **Timeline JSON** - Click to download timeline data
6. **Timeline CSV** - Click to download timeline for Excel

All files will be named with the case ID for easy organization.

## 🎯 What Each Export Contains

### PDF Report
- Complete forensic analysis
- Correlation results with confidence scores
- Network topology information
- Case metadata and chain of custody

### Graph PNG/SVG
- Visual network topology
- Color-coded nodes:
  - **Green**: Origin IPs and Entry relays
  - **Blue**: Middle relays
  - **Orange**: Exit relays and Destinations
- Directional arrows showing traffic flow
- Legend and case ID

### Results JSON
- All correlation candidates with scores
- Timing, bandwidth, and repeat analysis
- Entry and exit flow information
- Execution metadata

### Timeline JSON
- Chronological flow events
- Timestamps and time deltas
- Source/destination IPs
- Protocol and packet information

### Timeline CSV
- Same as Timeline JSON but in CSV format
- Opens directly in Excel or Google Sheets
- Easy to filter and analyze

## 🔍 Verify Build Status

Run this command to check if containers are running:
```powershell
docker ps
```

You should see 3 containers:
- `tor-shadow-whisper-main-backend-1`
- `tor-shadow-whisper-main-frontend-1`
- `tor-shadow-whisper-main-postgres-1`

## 🐛 Troubleshooting

### Build Taking Too Long?
Check build progress:
```powershell
docker-compose logs backend
```

### Backend Won't Start?
Look for matplotlib import errors:
```powershell
docker-compose logs backend | Select-String "matplotlib"
```

### Frontend Not Loading?
Check frontend logs:
```powershell
docker-compose logs frontend
```

### Need to Rebuild?
```powershell
docker-compose down
docker-compose up --build
```

## ✅ Success Indicators

You'll know everything is working when:
1. ✅ Browser loads at http://localhost:8080
2. ✅ "Run Sample Investigation" button works
3. ✅ "Run Analysis" completes successfully
4. ✅ Export buttons appear in sidebar
5. ✅ Clicking export buttons downloads files
6. ✅ Downloaded files open correctly

## 📞 Need Help?

If exports aren't working:
1. Check browser console (F12) for errors
2. Check backend logs for Python errors
3. Verify correlation completed successfully
4. Ensure case ID is valid

## 🎓 For Training

This export system enables Tamil Nadu Police forensic investigators to:
- Generate official reports for case files
- Export evidence for court proceedings
- Share data with other agencies
- Archive investigations
- Analyze data in Excel/custom tools
- Create presentations with graph images

All exports maintain proper chain of custody with case IDs, investigator names, and timestamps.

---

**The system is currently building. Please wait 3-5 minutes, then follow the steps above!**

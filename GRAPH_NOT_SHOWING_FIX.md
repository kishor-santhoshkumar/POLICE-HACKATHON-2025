# Graph Not Showing - Complete Fix Guide

## Current Situation
✅ Backend is working (returns graph data successfully)
✅ Frontend is running
❌ Graph is not displaying in the browser

## Root Cause
The frontend code was updated with the case ID tracking fix, but **Docker hasn't picked up the changes yet**.

## Solution: Restart Frontend Container

### Option 1: Quick Restart (RECOMMENDED)
```batch
restart_frontend.bat
```

### Option 2: Full Restart
```batch
docker-compose restart
```

### Option 3: Rebuild Everything (if above doesn't work)
```batch
docker-compose down
docker-compose up --build
```

## After Restarting

### Step 1: Refresh Browser
1. Go to http://localhost:8080
2. Press **Ctrl+Shift+R** (hard refresh) to clear cache
3. Open browser console (F12)

### Step 2: Run Sample Investigation
1. Click **"Run Sample Investigation"** button
2. Wait for success message
3. Note the case ID that appears in "Current Case:" field

### Step 3: Run Correlation
1. Click **"Run Analysis"** button
2. Wait 2-3 seconds for completion
3. You should see correlation results appear

### Step 4: Check Console
You should see these debug messages in the browser console:
```
[NetworkGraph] Debug: { 
  correlationResultsCount: 5, 
  currentCase: "DEMO-...", 
  correlationCaseId: "DEMO-...", 
  hasMatchingResults: true 
}
[NetworkGraph] Fetching graph for case: DEMO-...
[NetworkGraph] Graph data received: { nodes: [...], edges: [...] }
```

### Step 5: Graph Should Appear!
The network graph should now display with:
- Green nodes (entry/origin)
- Blue nodes (middle)
- Orange nodes (exit)
- Animated particles flowing between nodes

## Troubleshooting

### Issue: Console shows "hasMatchingResults: false"
**Cause:** Case ID mismatch
**Fix:** Click "Run Analysis" again for the current case

### Issue: Console shows "correlationResultsCount: 0"
**Cause:** No correlation results yet
**Fix:** Click "Run Analysis" button

### Issue: Console shows errors about API calls
**Cause:** Backend might not be responding
**Fix:** Check backend is running: `curl http://localhost:8000/health`

### Issue: No console messages at all
**Cause:** Old code still loaded
**Fix:** 
1. Hard refresh browser (Ctrl+Shift+R)
2. Clear browser cache
3. Restart frontend container

### Issue: Graph data received but not rendering
**Cause:** Possible React rendering issue
**Fix:** Check browser console for React errors

## Verify Backend Has Data

Run this to check if backend has graph data:
```powershell
curl "http://localhost:8000/api/graph/DEMO-1763823962102"
```

Should return JSON with nodes and edges.

## What Was Fixed

The code now tracks which case the correlation results belong to:
- `correlationCaseId` stores the case ID when correlation completes
- `NetworkGraph` only fetches graph when `correlationCaseId === currentCase`
- This prevents showing wrong data or no data due to case mismatch

## Still Not Working?

If after all these steps the graph still doesn't show:

1. **Check browser console** - Copy any error messages
2. **Check network tab** - See if API calls are being made
3. **Check backend logs** - Look for errors in Docker logs
4. **Verify data exists** - Use curl to check backend endpoints

Then share the error messages so we can debug further!

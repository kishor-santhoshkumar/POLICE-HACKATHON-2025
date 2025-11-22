# Debug Instructions - Why Graph is Not Showing

## Current Status
✅ Backend is running (http://localhost:8000)
✅ Frontend is running (http://localhost:8080)
✅ There are 6 cases in the database
✅ There are 6 completed correlation jobs with 5 candidates each
✅ Graph data EXISTS for case "DEMO-1763823532162" (9 nodes, 4 edges)

## The Problem
The graph is not showing because of a **case ID mismatch**. The frontend is trying to fetch graph data for one case, but the correlation results belong to a different case.

## How to Fix It - STEP BY STEP

### Step 1: Open Browser Console
1. Open your browser (http://localhost:8080)
2. Press F12 to open Developer Tools
3. Go to the "Console" tab

### Step 2: Check What's Happening
Look for console messages that say:
```
[NetworkGraph] Debug: { correlationResultsCount: X, currentCase: "...", correlationCaseId: "...", hasMatchingResults: true/false }
```

### Step 3: The Fix
You need to make sure the correlation results match the current case:

**Option A: Start Fresh (RECOMMENDED)**
1. Click "Run Sample Investigation" button
   - This creates a NEW demo case
   - Sets it as the current case
   - Uploads sample data
2. Wait for the success message
3. Click "Run Analysis" button
   - This runs correlation for the NEW case
   - Stores results with the case ID
4. Wait for correlation to complete
5. Graph should appear!

**Option B: Use Existing Case**
1. Look at "Current Case:" field in the UI
2. Note the case ID (e.g., "DEMO-1763823532162")
3. Click "Run Analysis" for that case
4. Wait for completion
5. Graph should appear!

### Step 4: Verify in Console
After running correlation, you should see:
```
[NetworkGraph] Debug: { 
  correlationResultsCount: 5, 
  currentCase: "DEMO-1763823532162", 
  correlationCaseId: "DEMO-1763823532162", 
  hasMatchingResults: true 
}
[NetworkGraph] Fetching graph for case: DEMO-1763823532162
[NetworkGraph] Graph data received: { nodes: [...], edges: [...] }
```

## Common Issues

### Issue 1: "hasMatchingResults: false"
**Cause:** Current case doesn't match correlation results case
**Fix:** Click "Run Analysis" for the current case

### Issue 2: "correlationResultsCount: 0"
**Cause:** No correlation has been run yet
**Fix:** Click "Run Analysis"

### Issue 3: "currentCase: null"
**Cause:** No case is selected
**Fix:** Click "Run Sample Investigation" or create a new case

### Issue 4: Graph data received but not showing
**Cause:** Possible rendering issue
**Fix:** Check browser console for errors

## Quick Test
Run this in PowerShell to see what graph data exists:
```powershell
curl "http://localhost:8000/api/graph/DEMO-1763823532162"
```

If you see JSON with nodes and edges, the backend is working fine!

## What Changed
I added case ID tracking so the frontend knows which case the correlation results belong to. Now it only shows the graph when:
- Correlation results exist
- Current case is selected
- Correlation results match the current case

This prevents the mismatch issue where you had results for one case but were viewing another case.

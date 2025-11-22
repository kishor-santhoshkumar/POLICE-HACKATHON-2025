# Export System Implementation Complete

## What Was Added

### Backend (Python/FastAPI)
1. **New Export Router** (`backend/routers/export.py`)
   - `/api/export/{case_id}/graph/png` - Export graph as PNG image
   - `/api/export/{case_id}/graph/svg` - Export graph as SVG vector
   - `/api/export/{case_id}/results.json` - Export complete correlation results
   - `/api/export/{case_id}/timeline.json` - Export timeline as JSON
   - `/api/export/{case_id}/timeline.csv` - Export timeline as CSV

2. **Graph Exporter Service** (`backend/services/graph_exporter.py`)
   - Uses NetworkX + Matplotlib to render graphs
   - Generates PNG (raster) and SVG (vector) formats
   - Color-coded nodes (green=origin/entry, blue=middle, orange=exit/dest)
   - Includes legend and title

3. **Dependencies Added**
   - matplotlib==3.8.2 (for graph rendering)

### Frontend (React/TypeScript)
1. **API Client Updates** (`src/api/client.ts`)
   - Added 5 new export functions
   - All return Blob for file download

2. **Correlation Results Component** (`src/components/CorrelationResults.tsx`)
   - New "Export Options" section with 6 buttons:
     - PDF Report (existing)
     - Graph PNG
     - Graph SVG
     - Results JSON
     - Timeline JSON
     - Timeline CSV
   - Helper function `downloadBlob()` for file downloads
   - Loading states for each export type

## How to Use

### Step 1: Rebuild Backend (to install matplotlib)
```bash
docker-compose down
docker-compose up --build
```

### Step 2: Run Sample Investigation
1. Open browser at http://localhost:8080
2. Click "Run Sample Investigation"
3. Click "Run Analysis"
4. Wait for correlation to complete

### Step 3: Export Data
You'll see 6 export buttons in the Correlation Results panel:

1. **PDF Report** - Full forensic report with all details
2. **Graph PNG** - Network graph as PNG image (good for presentations)
3. **Graph SVG** - Network graph as SVG (scalable, good for printing)
4. **Results JSON** - Complete correlation data (for further analysis)
5. **Timeline JSON** - Flow timeline data (for custom visualization)
6. **Timeline CSV** - Flow timeline (opens in Excel/Google Sheets)

## File Formats

### PNG/SVG Graph
- Shows complete TOR circuit paths
- Color-coded nodes
- Includes legend
- Case ID in title

### Results JSON Structure
```json
{
  "case_id": "DEMO-...",
  "investigator": "...",
  "case_description": "...",
  "analysis_timestamp": "...",
  "correlation_results": {
    "candidates": [...],
    "total_flows_analyzed": 123,
    "execution_time_ms": 456
  },
  "metadata": {...}
}
```

### Timeline JSON Structure
```json
{
  "case_id": "DEMO-...",
  "base_timestamp": "...",
  "total_events": 50,
  "duration_ms": 12345,
  "events": [
    {
      "event_type": "flow_start",
      "timestamp": "...",
      "delta_ms": 0,
      "src_ip": "...",
      "dst_ip": "...",
      "protocol": "TCP",
      "packet_count": 10,
      "byte_count": 1500
    }
  ]
}
```

### Timeline CSV Format
```csv
event,timestamp,delta_ms,src_ip,dst_ip,protocol,packet_count,byte_count
flow_start,2025-11-22T...,0,192.168.1.100,93.184.216.34,TCP,10,1500
```

## Testing Checklist

- [ ] Backend starts without errors
- [ ] Frontend shows export buttons after correlation
- [ ] PDF Report downloads
- [ ] Graph PNG downloads and displays
- [ ] Graph SVG downloads and opens
- [ ] Results JSON downloads with valid data
- [ ] Timeline JSON downloads with valid data
- [ ] Timeline CSV downloads and opens in Excel
- [ ] No CORS errors in browser console
- [ ] All files have correct names (case_id_*.ext)

## Troubleshooting

### Backend won't start
- Run: `docker-compose logs backend`
- Check if matplotlib installed correctly
- Rebuild: `docker-compose up --build`

### Export buttons not showing
- Refresh browser (Ctrl+Shift+R)
- Check correlation completed successfully
- Open browser console for errors

### Graph export fails
- Check backend logs for matplotlib errors
- Ensure correlation results exist
- Verify case_id is correct

### CSV doesn't open in Excel
- Check file encoding (should be UTF-8)
- Verify MIME type is "text/csv"
- Try opening with text editor first

## Next Steps

The export system is now complete and integrated. Users can:
1. Generate PDF reports for official documentation
2. Export graphs for presentations and analysis
3. Export raw data (JSON/CSV) for custom processing
4. Share results with other investigators
5. Archive case data for long-term storage

All exports include the case ID in the filename for easy organization.

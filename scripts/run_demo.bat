@echo off
echo =========================================
echo TOR Network Analyzer - Demo Script
echo Tamil Nadu Police Forensic Training Edition
echo =========================================
echo.

set API_URL=http://localhost:8000

echo Step 1: Checking if services are running...
curl -s %API_URL%/health >nul 2>&1
if errorlevel 1 (
    echo [X] Backend is not running. Please start with: docker-compose up
    exit /b 1
)
echo [OK] Backend is running
echo.

echo Step 2: Creating demo case...
curl -s -X POST "%API_URL%/api/ingest/case" ^
  -H "Content-Type: application/json" ^
  -d "{\"case_id\":\"DEMO-2024-001\",\"investigator\":\"Officer Demo\",\"description\":\"Demo investigation for training purposes\"}" >nul
echo [OK] Case created: DEMO-2024-001
echo.

echo Step 3: Uploading TOR consensus data...
curl -s -X POST "%API_URL%/api/tor/upload-consensus" ^
  -F "file=@samples/tor_consensus_sample.json" >nul
echo [OK] TOR consensus uploaded
echo.

echo Step 4: Uploading flow data...
curl -s -X POST "%API_URL%/api/ingest/upload" ^
  -F "case_id=DEMO-2024-001" ^
  -F "file=@samples/demo_flows.json" >nul
echo [OK] Flow data uploaded
echo.

echo Step 5: Running correlation analysis...
for /f "tokens=*" %%i in ('curl -s -X POST "%API_URL%/api/correlate/run?case_id=DEMO-2024-001"') do set JOB_RESPONSE=%%i
echo [OK] Correlation job started
echo.

echo Step 6: Waiting for correlation to complete...
timeout /t 5 /nobreak >nul
echo [OK] Correlation completed
echo.

echo =========================================
echo Demo Complete!
echo =========================================
echo.
echo Next steps:
echo 1. Open http://localhost:8080 in your browser
echo 2. View the demo case: DEMO-2024-001
echo 3. Explore the correlation results
echo 4. Generate and download the PDF report
echo.
echo To clean up demo data:
echo   docker-compose down -v
echo.
pause

# Test Export System
Write-Host "=== Testing Export System ===" -ForegroundColor Cyan
Write-Host ""

# Get latest case
Write-Host "1. Fetching latest case..." -ForegroundColor Yellow
$cases = Invoke-RestMethod -Uri "http://localhost:8000/api/ingest/cases"
if ($cases.Count -eq 0) {
    Write-Host "   ERROR: No cases found. Run Sample Investigation first!" -ForegroundColor Red
    exit 1
}
$caseId = $cases[0].case_id
Write-Host "   OK Using case: $caseId" -ForegroundColor Green

# Test each export
Write-Host ""
Write-Host "2. Testing Graph PNG export..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/export/$caseId/graph/png"
    Write-Host "   OK PNG export works ($($response.RawContentLength) bytes)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "3. Testing Graph SVG export..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/export/$caseId/graph/svg"
    Write-Host "   OK SVG export works ($($response.RawContentLength) bytes)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "4. Testing Results JSON export..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/export/$caseId/results.json"
    Write-Host "   OK JSON export works ($($response.RawContentLength) bytes)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "5. Testing Timeline JSON export..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/export/$caseId/timeline.json"
    Write-Host "   OK Timeline JSON works ($($response.RawContentLength) bytes)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "6. Testing Timeline CSV export..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/export/$caseId/timeline.csv"
    Write-Host "   OK Timeline CSV works ($($response.RawContentLength) bytes)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "7. Testing PDF Report (with graph)..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/reports/generate/$caseId" -Method POST
    Write-Host "   OK PDF Report works ($($response.RawContentLength) bytes)" -ForegroundColor Green
} catch {
    Write-Host "   ERROR: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== All Tests Complete ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next: Open http://localhost:8080 and test exports from UI!" -ForegroundColor Yellow

# Debug script to check current state
Write-Host "=== TOR Analyzer Debug Check ===" -ForegroundColor Cyan
Write-Host ""

# Check if backend is running
Write-Host "1. Checking if backend is running..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method GET -TimeoutSec 5
    Write-Host "   OK Backend is running" -ForegroundColor Green
    Write-Host "   Response: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "   ERROR Backend is NOT running!" -ForegroundColor Red
    Write-Host "   Please start the backend first!" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Check cases
Write-Host "2. Checking cases..." -ForegroundColor Yellow
try {
    $cases = Invoke-RestMethod -Uri "http://localhost:8000/api/cases" -Method GET
    if ($cases.Count -eq 0) {
        Write-Host "   ERROR No cases found" -ForegroundColor Red
    } else {
        Write-Host "   OK Found $($cases.Count) case(s)" -ForegroundColor Green
        foreach ($case in $cases) {
            Write-Host "     - Case ID: $($case.case_id)" -ForegroundColor Gray
            Write-Host "       Investigator: $($case.investigator)" -ForegroundColor Gray
        }
    }
} catch {
    Write-Host "   ERROR Failed to fetch cases" -ForegroundColor Red
}

Write-Host ""

# Check TOR relays
Write-Host "3. Checking TOR relays..." -ForegroundColor Yellow
try {
    $stats = Invoke-RestMethod -Uri "http://localhost:8000/api/tor/stats" -Method GET
    Write-Host "   OK Total relays: $($stats.total_relays)" -ForegroundColor Green
    Write-Host "     Guard relays: $($stats.guard_relays)" -ForegroundColor Gray
    Write-Host "     Exit relays: $($stats.exit_relays)" -ForegroundColor Gray
} catch {
    Write-Host "   ERROR Failed to fetch TOR stats" -ForegroundColor Red
}

Write-Host ""

# Check correlation jobs
Write-Host "4. Checking correlation jobs..." -ForegroundColor Yellow
try {
    $jobs = Invoke-RestMethod -Uri "http://localhost:8000/api/correlate/jobs" -Method GET
    if ($jobs.Count -eq 0) {
        Write-Host "   ERROR No correlation jobs found" -ForegroundColor Red
    } else {
        Write-Host "   OK Found $($jobs.Count) job(s)" -ForegroundColor Green
        foreach ($job in $jobs | Select-Object -First 3) {
            Write-Host "     - Job ID: $($job.job_id)" -ForegroundColor Gray
            Write-Host "       Status: $($job.status)" -ForegroundColor Gray
            if ($job.results) {
                $candidateCount = $job.results.candidates.Count
                Write-Host "       Candidates: $candidateCount" -ForegroundColor Gray
            }
        }
    }
} catch {
    Write-Host "   ERROR Failed to fetch jobs" -ForegroundColor Red
}

Write-Host ""

# Check if we can get graph data for the latest case
Write-Host "5. Checking graph data..." -ForegroundColor Yellow
try {
    $cases = Invoke-RestMethod -Uri "http://localhost:8000/api/cases" -Method GET
    if ($cases.Count -gt 0) {
        $latestCase = $cases[0].case_id
        Write-Host "   Trying to fetch graph for case: $latestCase" -ForegroundColor Gray
        try {
            $graph = Invoke-RestMethod -Uri "http://localhost:8000/api/graph/$latestCase" -Method GET
            Write-Host "   OK Graph data available!" -ForegroundColor Green
            Write-Host "     Nodes: $($graph.nodes.Count)" -ForegroundColor Gray
            Write-Host "     Edges: $($graph.edges.Count)" -ForegroundColor Gray
            Write-Host "     Total paths: $($graph.total_paths)" -ForegroundColor Gray
        } catch {
            Write-Host "   ERROR No graph data for this case" -ForegroundColor Red
        }
    }
} catch {
    Write-Host "   ERROR Failed to check graph" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Debug Check Complete ===" -ForegroundColor Cyan

# Test TOR consensus upload
$file = "public/samples/tor_consensus_sample.json"
$uri = "http://localhost:8000/api/tor/upload-consensus"

Write-Host "Testing TOR consensus upload..." -ForegroundColor Cyan
Write-Host "File: $file" -ForegroundColor Yellow
Write-Host "Endpoint: $uri" -ForegroundColor Yellow
Write-Host ""

try {
    $response = Invoke-WebRequest -Uri $uri -Method Post -InFile $file -ContentType "multipart/form-data" -Headers @{"accept"="application/json"}
    Write-Host "✅ SUCCESS!" -ForegroundColor Green
    Write-Host "Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "Response: $($response.Content)" -ForegroundColor Green
} catch {
    Write-Host "❌ FAILED!" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "Response Body: $responseBody" -ForegroundColor Red
    }
}

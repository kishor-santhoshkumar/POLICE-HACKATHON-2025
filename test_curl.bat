@echo off
echo Testing TOR consensus upload with curl...
curl -X POST "http://localhost:8000/api/tor/upload-consensus" ^
  -H "accept: application/json" ^
  -F "file=@public/samples/tor_consensus_sample.json"
echo.
echo Done!
pause

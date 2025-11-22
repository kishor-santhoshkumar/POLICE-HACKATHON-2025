@echo off
echo Restarting frontend container to pick up code changes...
docker-compose restart frontend
echo.
echo Frontend restarted! Wait 10 seconds for it to start up, then refresh your browser.
echo.
echo If the graph still doesn't show:
echo 1. Open browser console (F12)
echo 2. Click "Run Sample Investigation"
echo 3. Click "Run Analysis"
echo 4. Check console for debug messages
pause

#!/bin/bash

echo "========================================="
echo "TOR Network Analyzer - Demo Script"
echo "Tamil Nadu Police Forensic Training Edition"
echo "========================================="
echo ""

API_URL="http://localhost:8000"

echo "Step 1: Checking if services are running..."
if ! curl -s "$API_URL/health" > /dev/null; then
    echo "❌ Backend is not running. Please start with: docker-compose up"
    exit 1
fi
echo "✅ Backend is running"
echo ""

echo "Step 2: Creating demo case..."
CASE_RESPONSE=$(curl -s -X POST "$API_URL/api/ingest/case" \
  -H "Content-Type: application/json" \
  -d '{
    "case_id": "DEMO-2024-001",
    "investigator": "Officer Demo",
    "description": "Demo investigation for training purposes"
  }')
echo "✅ Case created: DEMO-2024-001"
echo ""

echo "Step 3: Uploading TOR consensus data..."
curl -s -X POST "$API_URL/api/tor/upload-consensus" \
  -F "file=@samples/tor_consensus_sample.json" > /dev/null
echo "✅ TOR consensus uploaded"
echo ""

echo "Step 4: Uploading flow data..."
curl -s -X POST "$API_URL/api/ingest/upload" \
  -F "case_id=DEMO-2024-001" \
  -F "file=@samples/demo_flows.json" > /dev/null
echo "✅ Flow data uploaded"
echo ""

echo "Step 5: Running correlation analysis..."
JOB_RESPONSE=$(curl -s -X POST "$API_URL/api/correlate/run?case_id=DEMO-2024-001")
JOB_ID=$(echo $JOB_RESPONSE | grep -o '"job_id":"[^"]*' | cut -d'"' -f4)
echo "✅ Correlation job started: $JOB_ID"
echo ""

echo "Step 6: Waiting for correlation to complete..."
sleep 5

RESULTS=$(curl -s "$API_URL/api/correlate/$JOB_ID/results")
STATUS=$(echo $RESULTS | grep -o '"status":"[^"]*' | cut -d'"' -f4)

if [ "$STATUS" == "completed" ]; then
    echo "✅ Correlation completed successfully"
    echo ""
    echo "Step 7: Displaying results..."
    echo "$RESULTS" | python3 -m json.tool
    echo ""
    
    echo "Step 8: Generating forensic report..."
    curl -s -X POST "$API_URL/api/reports/generate/DEMO-2024-001" \
      -o "demo_report.pdf"
    echo "✅ Report generated: demo_report.pdf"
    echo ""
else
    echo "⚠️  Correlation status: $STATUS"
    echo "Results: $RESULTS"
fi

echo "========================================="
echo "Demo Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Open http://localhost:8080 in your browser"
echo "2. View the demo case: DEMO-2024-001"
echo "3. Explore the correlation results"
echo "4. Review the generated PDF report"
echo ""
echo "To clean up demo data:"
echo "  docker-compose down -v"
echo ""

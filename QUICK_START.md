# 🚀 TOR Network Analyzer - Quick Start Guide

## ⚡ 5-Minute Setup

### 1. Start the System

```bash
docker-compose up
```

Wait for all services to start:
- ✅ PostgreSQL (port 5432)
- ✅ Backend API (port 8000)
- ✅ Frontend (port 8080)

### 2. Open the Application

Open your browser: **http://localhost:8080**

### 3. Run Sample Investigation

Click the **"Run Sample Investigation"** button in the top-right of the Data Sources panel.

This will automatically:
1. Create a demo case
2. Upload sample TOR data
3. Upload sample flow data

### 4. Run Correlation Analysis

In the **"Correlation Analysis"** panel on the right:
1. Click **"Run Analysis"**
2. Wait 5-10 seconds for completion
3. View the ranked origin IP candidates

### 5. Explore Results

- **Probable Origin IPs**: Click to expand and see score breakdown
- **Network Graph**: Interactive visualization of TOR paths
- **Statistics**: Real-time dashboard metrics

### 6. Generate Report

Click **"PDF Report"** button to download the forensic report.

---

## 🎯 Manual Workflow

### Step 1: Create a Case

1. Click **"New Case"** button
2. Enter:
   - Case ID: `CASE-2024-001`
   - Investigator: Your name
   - Description: Case details
3. Click **"Create Case"**

### Step 2: Upload TOR Data

**Option A: Upload File**
- Click **"Upload File"** in TOR Consensus section
- Select `samples/tor_consensus_sample.json`

**Option B: Fetch Live Data**
- Click the download icon button
- Fetches real TOR relay data from Onionoo

### Step 3: Upload Flow Data

1. Click **"Upload File"** in Network Flow Data section
2. Select `samples/demo_flows.json` or your own PCAP file
3. Wait for upload confirmation

### Step 4: Run Correlation

1. Click **"Run Analysis"** in Correlation panel
2. Status will show: pending → running → completed
3. Results appear automatically

### Step 5: Review Results

**Probable Origin IPs:**
- Ranked by confidence score
- Click to expand for detailed breakdown
- Shows timing, bandwidth, and pattern scores

**Network Graph:**
- Green nodes = Entry points
- Blue nodes = Middle relays
- Orange nodes = Exit points
- Toggle "Top Path Only" for focused view

### Step 6: Generate Report

1. Click **"PDF Report"** button
2. Report downloads automatically
3. Contains:
   - Case metadata
   - Ranked candidates
   - Score breakdowns
   - Methodology
   - Legal disclaimers

---

## 🔧 Troubleshooting

### Backend Not Starting

```bash
# Check logs
docker-compose logs backend

# Restart services
docker-compose restart
```

### Frontend Not Loading

```bash
# Check if backend is healthy
curl http://localhost:8000/health

# Restart frontend
docker-compose restart frontend
```

### No Correlation Results

**Check:**
1. ✅ TOR relays uploaded (see Statistics panel)
2. ✅ Flow data uploaded for current case
3. ✅ Case is selected (shown in Data Sources panel)
4. ✅ Correlation job status is "completed"

### Database Issues

```bash
# Reset database
docker-compose down -v
docker-compose up
```

---

## 📊 Understanding Results

### Confidence Score

The confidence percentage represents the **probability** that the identified IP is the origin, based on:

- **Timing Score** (40%): How well timestamps align
- **Bandwidth Score** (20%): Relay capacity matching
- **Size Score** (30%): Flow size similarity
- **Repeat Score** (10%): Pattern frequency

### Score Interpretation

| Confidence | Interpretation | Action |
|------------|----------------|--------|
| 80-100% | High probability | Priority investigation |
| 60-79% | Medium probability | Further analysis needed |
| 40-59% | Low probability | Corroborate with other evidence |
| <40% | Very low | Likely false positive |

### Important Notes

⚠️ **This is probabilistic analysis, not proof**
- Results must be corroborated
- Legal authorization required
- Chain of custody maintained
- TOR encryption not broken

---

## 🎓 Sample Data

### Included Files

1. **`samples/tor_consensus_sample.json`**
   - 5 sample TOR relays
   - Mix of Guard, Middle, and Exit nodes
   - Various countries and bandwidths

2. **`samples/demo_flows.json`**
   - 8 sample network flows
   - Simulated TOR circuit traffic
   - Entry → Middle → Exit → Destination

### Creating Your Own Data

**TOR Consensus Format:**
```json
{
  "relays": [
    {
      "fingerprint": "ABC123...",
      "nickname": "MyRelay",
      "or_addresses": ["1.2.3.4:9001"],
      "flags": ["Guard", "Fast", "Stable"],
      "bandwidth": 10485760,
      "country": "US",
      "uptime": 2592000,
      "first_seen": "2024-01-01T00:00:00Z",
      "last_seen": "2024-01-15T00:00:00Z"
    }
  ]
}
```

**Flow Data Format:**
```json
{
  "flows": [
    {
      "src_ip": "192.168.1.100",
      "dst_ip": "1.2.3.4",
      "src_port": 54321,
      "dst_port": 9001,
      "protocol": "TCP",
      "first_seen": "2024-01-15T14:30:00Z",
      "last_seen": "2024-01-15T14:35:00Z",
      "packet_count": 1250,
      "byte_count": 1048576,
      "tcp_flags": "SA"
    }
  ]
}
```

---

## 🔐 Security Reminders

### Before Using This Tool

✅ Obtain proper legal authorization
✅ Document chain of custody
✅ Maintain investigation confidentiality
✅ Follow local laws and regulations
✅ Consult legal counsel

### This Tool Does NOT

❌ Break TOR encryption
❌ Deanonymize users without evidence
❌ Provide definitive proof
❌ Replace proper investigation procedures

### This Tool DOES

✅ Perform statistical correlation
✅ Use public TOR directory data
✅ Analyze user-supplied network logs
✅ Generate probabilistic candidates
✅ Maintain audit trails

---

## 📞 Support

### Documentation

- **Full Docs**: `docs/README.md`
- **API Docs**: http://localhost:8000/docs
- **Project Status**: `PROJECT_STATUS.md`
- **Integration Details**: `INTEGRATION_COMPLETE.md`

### Common Questions

**Q: Can I use real PCAP files?**
A: Yes, upload .pcap or .pcapng files in the Flow Data section.

**Q: How long does correlation take?**
A: Typically 5-10 seconds for small datasets, longer for large ones.

**Q: Can I export the graph?**
A: Currently only PDF reports. Graph export is a planned feature.

**Q: Is this production-ready?**
A: This is a training/educational tool. Production use requires additional security hardening.

---

## 🎯 Next Steps

After completing the quick start:

1. **Read Full Documentation**: `docs/README.md`
2. **Understand Methodology**: See PDF report methodology section
3. **Review Limitations**: `docs/README.md` limitations section
4. **Practice with Samples**: Try different sample data
5. **Consult Legal Team**: Before using in real investigations

---

**Version**: 1.0.0  
**For**: Tamil Nadu Police Forensic Training Division  
**Status**: Ready for Training Use

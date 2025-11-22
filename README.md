# TOR Network Analyzer - Forensic Training Edition

## 🚨 Important Notice

**This tool is for educational and authorized forensic training purposes only.**

This system uses publicly available TOR directory data and investigator-supplied network logs. It performs statistical correlation analysis and does NOT attempt to break TOR encryption or deanonymize users outside legal authorization.

**For authorized law enforcement personnel only.**

---

## 📋 Overview

The TOR Network Analyzer is a comprehensive forensic analysis platform designed for the Tamil Nadu Police to support lawful digital forensic training. The system correlates network traffic flows with public TOR relay data to identify probable origin candidates in network investigations.

### Key Features

- ✅ TOR topology collection from public sources
- ✅ PCAP and flow data ingestion
- ✅ AI-powered correlation engine with Bayesian scoring
- ✅ Interactive network graph visualization
- ✅ Timeline analysis
- ✅ Forensic PDF report generation
- ✅ Complete audit trail and chain of custody
- ✅ Sample data for training demonstrations

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- 4GB RAM minimum
- 10GB disk space

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd tor-network-analyzer

# Start all services
docker-compose up
```

This will start:
- **PostgreSQL** database on port 5432
- **Backend API** on port 8000
- **Frontend** dashboard on port 8080

### Access the Application

- **Frontend Dashboard**: http://localhost:8080
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

---

## 🎯 Quick Demo

Run the automated demo to see the system in action:

```bash
chmod +x scripts/run_demo.sh
./scripts/run_demo.sh
```

This will:
1. Create a demo case
2. Upload sample TOR consensus data
3. Upload sample flow data
4. Run correlation analysis
5. Generate a forensic PDF report

---

## 📖 Usage Guide

### 1. Create a Case

```bash
curl -X POST http://localhost:8000/api/ingest/case \
  -H "Content-Type: application/json" \
  -d '{
    "case_id": "CASE-2024-001",
    "investigator": "Officer Name",
    "description": "Investigation description"
  }'
```

### 2. Upload TOR Consensus Data

```bash
curl -X POST http://localhost:8000/api/tor/upload-consensus \
  -F "file=@samples/tor_consensus_sample.json"
```

Or fetch live data:

```bash
curl -X POST http://localhost:8000/api/tor/fetch-live
```

### 3. Upload Network Flow Data

```bash
curl -X POST http://localhost:8000/api/ingest/upload \
  -F "case_id=CASE-2024-001" \
  -F "file=@samples/demo_flows.json"
```

### 4. Run Correlation Analysis

```bash
curl -X POST "http://localhost:8000/api/correlate/run?case_id=CASE-2024-001"
```

### 5. Get Results

```bash
curl http://localhost:8000/api/correlate/{job_id}/results
```

### 6. Generate Forensic Report

```bash
curl -X POST http://localhost:8000/api/reports/generate/CASE-2024-001 \
  -o forensic_report.pdf
```

---

## 🏗️ Architecture

### Backend (Python + FastAPI)

- **TOR Collector**: Fetches and stores public TOR relay data
- **PCAP Parser**: Processes network captures using Scapy
- **Correlation Engine**: Bayesian-inspired scoring algorithm
- **Graph Service**: NetworkX-based path analysis
- **Report Generator**: ReportLab PDF generation

### Frontend (React + TypeScript)

- **Data Upload**: File upload with chain of custody
- **Network Graph**: Interactive D3-based visualization
- **Timeline View**: Temporal event analysis
- **Results Dashboard**: Ranked candidate display
- **Report Generator**: PDF export functionality

### Database (PostgreSQL)

- TOR relay metadata and history
- Case management
- Flow records
- Correlation jobs
- Audit logs

---

## 📊 Correlation Methodology

The system uses a multi-factor scoring model:

### 1. Temporal Correlation (40%)
- Time window analysis between entry and exit events
- Configurable latency model
- Sliding window approach

### 2. Flow Characteristics (30%)
- Packet size similarity
- Packet count patterns
- Protocol matching

### 3. Relay Properties (20%)
- Bandwidth capacity
- Uptime and stability
- Role flags (Guard/Exit)

### 4. Pattern Repetition (10%)
- Historical frequency
- Session correlation

### Scoring Formula

```
Prior = bandwidth_weight × 0.7 + 0.3
Likelihood = timing_score × 0.4 + size_score × 0.3 + repeat_score × 0.3
Confidence = Prior × Likelihood
```

---

## ⚠️ Limitations

### Technical Limitations

- **Probabilistic**: Results are correlations, not definitive proof
- **False Positives**: May identify innocent IPs
- **False Negatives**: May miss actual origins
- **Time Sensitive**: Requires synchronized timestamps
- **Data Dependent**: Quality depends on input completeness

### TOR-Specific Limitations

- Does NOT break TOR encryption
- Limited effectiveness against TOR's design
- Cannot detect bridge relay usage
- Cannot analyze obfuscated traffic
- Guard rotation affects accuracy

### Legal Requirements

- Requires proper legal authorization
- Must maintain chain of custody
- Results need corroboration
- Must respect privacy laws

---

## 🔒 Security & Ethics

### Audit Trail

All actions are logged:
- User ID and action type
- Resource accessed
- Timestamp and IP address

### Chain of Custody

All evidence is:
- SHA-256 hashed
- Timestamped
- Linked to investigator
- Stored with metadata

### Ethical Guidelines

1. ✅ Use only with legal authorization
2. ✅ Maintain investigation confidentiality
3. ✅ Follow local laws and regulations
4. ✅ Document all steps
5. ✅ Consult legal counsel

---

## 🧪 Testing

### Run Unit Tests

```bash
cd backend
pytest tests/
```

### Run Integration Tests

```bash
cd backend
pytest tests/integration/
```

### Run Demo Script

```bash
./scripts/run_demo.sh
```

---

## 📚 Documentation

- [Full Documentation](docs/README.md)
- [API Reference](http://localhost:8000/docs)
- [Methodology](docs/methodology.md)
- [Limitations](docs/limitations.md)
- [Testing Guide](docs/testing.md)

---

## 🛠️ Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Development

```bash
npm install
npm run dev
```

---

## 📦 Technology Stack

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy
- PostgreSQL
- Scapy
- NetworkX
- ReportLab

### Frontend
- React 18
- TypeScript
- Vite
- shadcn/ui
- Tailwind CSS
- D3.js / react-force-graph

### Infrastructure
- Docker & Docker Compose
- PostgreSQL 15

---

## 📄 License

This software is provided for authorized law enforcement use only.
Unauthorized use, distribution, or modification is prohibited.

---

## 👥 Support

For technical support or questions:
- **Email**: forensics@tnpolice.gov.in
- **Documentation**: `/docs`
- **API Docs**: http://localhost:8000/docs

---

## 🙏 Acknowledgments

- TOR Project for public relay data
- Open source community
- Tamil Nadu Police for requirements

---

**Version**: 1.0.0  
**Developed for**: Tamil Nadu Police Forensic Training Division  
**Last Updated**: January 2024

# TOR Network Analyzer - Forensic Training Edition

## Overview

The TOR Network Analyzer is an educational forensic analysis tool designed for the Tamil Nadu Police to support lawful digital forensic training. This system performs statistical correlation analysis between network traffic flows and public TOR relay data to identify probable origin candidates in network investigations.

**IMPORTANT:** This tool is for educational and authorized forensic training purposes only. It uses publicly available TOR directory data and investigator-supplied network logs. It does NOT attempt to break TOR encryption or deanonymize users outside legal authorization.

## Architecture

### Components

1. **Backend API** (Python + FastAPI)
   - TOR topology collector
   - PCAP/flow ingestion engine
   - Correlation analysis engine
   - Graph generation service
   - PDF report generator

2. **Frontend Dashboard** (React + TypeScript)
   - Data upload interface
   - Network visualization
   - Correlation results display
   - Timeline view
   - Report generation

3. **Databases**
   - PostgreSQL: Metadata, flows, cases, audit logs
   - Neo4j (optional): Graph relationships

## Prerequisites

- Docker & Docker Compose
- 4GB RAM minimum
- 10GB disk space

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd tor-network-analyzer
```

### 2. Start All Services

```bash
docker-compose up
```

This will start:
- PostgreSQL database on port 5432
- Backend API on port 8000
- Frontend dashboard on port 8080

### 3. Access the Application

Open your browser and navigate to:
```
http://localhost:8080
```

API documentation available at:
```
http://localhost:8000/docs
```

## Usage Guide

### Step 1: Create a Case

1. Navigate to the "Data Sources" panel
2. Click "Create New Case"
3. Enter:
   - Case ID (unique identifier)
   - Investigator name
   - Case description
4. Click "Create Case"

### Step 2: Upload TOR Consensus Data

1. Use the sample file: `samples/tor_consensus_sample.json`
2. Or fetch live data using the "Fetch Live TOR Data" button
3. Upload via the "Upload TOR Consensus" section

### Step 3: Upload Network Flow Data

1. Use the sample file: `samples/demo_flows.json`
2. Or upload your own PCAP file (.pcap, .pcapng)
3. Or upload flow data in JSON format
4. Select the case ID
5. Click "Upload"

### Step 4: Run Correlation Analysis

1. Click "Run Correlation" button
2. Select the case ID
3. Wait for analysis to complete (status will update)
4. View results in the "Probable Origin IPs" panel

### Step 5: Generate Forensic Report

1. Navigate to "Forensic Report Generator"
2. Select the case
3. Click "Generate PDF Report"
4. Download the comprehensive forensic report

## Demo Mode

Click the "Run Sample Investigation" button to automatically:
1. Load sample TOR consensus data
2. Load sample flow data
3. Run correlation analysis
4. Display results

## API Endpoints

### TOR Topology

- `GET /api/tor/relays` - List TOR relays
- `GET /api/tor/relay/{fingerprint}` - Get relay details
- `POST /api/tor/upload-consensus` - Upload consensus file
- `POST /api/tor/fetch-live` - Fetch live relay data
- `GET /api/tor/stats` - Get relay statistics

### Data Ingestion

- `POST /api/ingest/case` - Create new case
- `POST /api/ingest/upload` - Upload PCAP/flow data
- `GET /api/ingest/cases` - List all cases
- `GET /api/ingest/case/{case_id}/flows` - Get case flows

### Correlation

- `POST /api/correlate/run` - Start correlation job
- `GET /api/correlate/{job_id}/results` - Get job results
- `GET /api/correlate/jobs` - List all jobs

### Graph

- `GET /api/graph/{case_id}` - Get graph data
- `GET /api/graph/{case_id}/paths` - Get probable paths

### Reports

- `POST /api/reports/generate/{case_id}` - Generate PDF report
- `GET /api/reports/list/{case_id}` - List available reports

## Methodology

### Correlation Algorithm

The system uses a Bayesian-inspired scoring model that considers:

1. **Temporal Correlation** (40% weight)
   - Time window analysis between entry and exit events
   - Configurable latency model
   - Sliding window approach

2. **Flow Characteristics** (30% weight)
   - Packet size similarity
   - Packet count patterns
   - Protocol matching

3. **Relay Properties** (20% weight)
   - Bandwidth capacity
   - Uptime and stability
   - Role flags (Guard/Exit)

4. **Pattern Repetition** (10% weight)
   - Historical frequency
   - Session correlation

### Scoring Formula

```
Prior = bandwidth_weight × 0.7 + 0.3
Likelihood = timing_score × 0.4 + size_score × 0.3 + repeat_score × 0.3
Confidence = Prior × Likelihood
```

## Limitations

### Technical Limitations

1. **Probabilistic Nature**: Results are statistical correlations, not definitive proof
2. **False Positives**: System may identify innocent IPs as candidates
3. **False Negatives**: May miss actual origin IPs
4. **Time Sensitivity**: Requires synchronized timestamps
5. **Data Quality**: Depends on completeness of input data

### TOR-Specific Limitations

1. **Encryption**: Does not break TOR encryption
2. **Timing Attacks**: Limited effectiveness against TOR's design
3. **Guard Rotation**: TOR clients rotate guards periodically
4. **Bridge Relays**: Cannot detect bridge relay usage
5. **Pluggable Transports**: Cannot analyze obfuscated traffic

### Legal Limitations

1. **Authorization Required**: Must have legal authority to analyze traffic
2. **Chain of Custody**: Must maintain proper evidence handling
3. **Corroboration Needed**: Results must be verified with additional evidence
4. **Privacy Considerations**: Must respect privacy laws and regulations

## Security & Ethics

### Audit Trail

All actions are logged in the `audit_logs` table:
- User ID
- Action type
- Resource accessed
- Timestamp
- IP address

### Chain of Custody

All uploaded files are:
- SHA-256 hashed
- Timestamped
- Linked to investigator
- Stored with metadata

### Ethical Guidelines

1. Use only with proper legal authorization
2. Maintain confidentiality of investigation data
3. Follow local laws and regulations
4. Document all investigative steps
5. Consult legal counsel before taking action

## Testing

### Unit Tests

```bash
cd backend
pytest tests/
```

### Integration Tests

```bash
cd backend
pytest tests/integration/
```

### End-to-End Demo

```bash
./scripts/run_demo.sh
```

## Troubleshooting

### Backend Not Starting

```bash
docker-compose logs backend
```

Check database connection and migrations.

### Frontend Not Loading

```bash
docker-compose logs frontend
```

Verify API_URL environment variable.

### No Correlation Results

1. Verify TOR relays are loaded
2. Check flow data is uploaded
3. Ensure timestamps are valid
4. Review correlation job status

## Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Development

```bash
npm install
npm run dev
```

### Database Migrations

```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Production Deployment

### Security Checklist

- [ ] Change default database passwords
- [ ] Enable HTTPS/TLS
- [ ] Configure firewall rules
- [ ] Set up authentication/authorization
- [ ] Enable audit logging
- [ ] Regular security updates
- [ ] Backup strategy
- [ ] Access control policies

### Environment Variables

```bash
DATABASE_URL=postgresql://user:pass@host:5432/db
CORS_ORIGINS=https://your-domain.com
SECRET_KEY=your-secret-key
```

## Support & Contact

For technical support or questions:
- Email: forensics@tnpolice.gov.in
- Documentation: /docs
- API Docs: http://localhost:8000/docs

## License

This software is provided for authorized law enforcement use only.
Unauthorized use, distribution, or modification is prohibited.

## Acknowledgments

- TOR Project for public relay data
- Open source community for tools and libraries
- Tamil Nadu Police for requirements and feedback

---

**Version:** 1.0.0  
**Last Updated:** 2024-01-15  
**Developed for:** Tamil Nadu Police Forensic Training Division

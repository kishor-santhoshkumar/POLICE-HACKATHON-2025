from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional
import uuid
from datetime import datetime
import time

from database import get_db
from models import Case, Flow, CorrelationJob, TorRelay, AuditLog
from schemas import CorrelationJobResponse, CorrelationResults, CorrelationCandidate
from services.correlation_engine import CorrelationEngine

router = APIRouter()

def run_correlation_task(job_id: str, case_id: int, db_url: str):
    """Background task to run correlation"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        job = db.query(CorrelationJob).filter(CorrelationJob.job_id == job_id).first()
        job.status = "running"
        db.commit()
        
        start_time = time.time()
        
        # Get case flows
        case = db.query(Case).filter(Case.id == case_id).first()
        flows = db.query(Flow).filter(Flow.case_id == case_id).all()
        
        # Get TOR relays
        relays = db.query(TorRelay).all()
        
        # Convert to dicts
        flows_data = [
            {
                "src_ip": f.src_ip,
                "dst_ip": f.dst_ip,
                "src_port": f.src_port,
                "dst_port": f.dst_port,
                "protocol": f.protocol,
                "first_seen": f.first_seen,
                "last_seen": f.last_seen,
                "packet_count": f.packet_count,
                "byte_count": f.byte_count
            }
            for f in flows
        ]
        
        relays_data = [
            {
                "fingerprint": r.fingerprint,
                "ip_address": r.ip_address,
                "nickname": r.nickname,
                "role_flags": r.role_flags,
                "bandwidth": r.bandwidth,
                "country": r.country
            }
            for r in relays
        ]
        
        # Run correlation
        engine = CorrelationEngine()
        candidates = engine.correlate_flows(flows_data, relays_data)
        
        execution_time = (time.time() - start_time) * 1000
        
        # Format results
        results = {
            "candidates": [
                {
                    "rank": idx + 1,
                    "origin_ip": c["origin_ip"],
                    "confidence": c["confidence"],
                    "timing_score": c["timing_score"],
                    "bandwidth_score": c["bandwidth_score"],
                    "repeat_score": c["repeat_score"],
                    "prior_score": c["prior_score"],
                    "entry_flow": {
                        "src_ip": c["entry_flow"]["src_ip"],
                        "dst_ip": c["entry_flow"]["dst_ip"],
                        "first_seen": c["entry_flow"]["first_seen"].isoformat()
                    },
                    "exit_flow": {
                        "src_ip": c["exit_flow"]["src_ip"],
                        "dst_ip": c["exit_flow"]["dst_ip"],
                        "first_seen": c["exit_flow"]["first_seen"].isoformat()
                    }
                }
                for idx, c in enumerate(candidates)
            ],
            "total_flows_analyzed": len(flows),
            "execution_time_ms": execution_time,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        job.status = "completed"
        job.completed_at = datetime.utcnow()
        job.results = results
        db.commit()
        
        # Audit log
        audit = AuditLog(
            user_id=case.investigator,
            action="CORRELATION_COMPLETED",
            resource_type="correlation_job",
            resource_id=job_id,
            details={"candidates_found": len(candidates)},
            ip_address="system"
        )
        db.add(audit)
        db.commit()
        
    except Exception as e:
        job.status = "failed"
        job.error_message = str(e)
        job.completed_at = datetime.utcnow()
        db.commit()
    finally:
        db.close()

@router.post("/run", response_model=CorrelationJobResponse)
async def run_correlation(
    case_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start correlation analysis for a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Check if flows exist
    flow_count = db.query(Flow).filter(Flow.case_id == case.id).count()
    if flow_count == 0:
        raise HTTPException(status_code=400, detail="No flows found for this case")
    
    # Create job
    job_id = str(uuid.uuid4())
    job = CorrelationJob(
        job_id=job_id,
        case_id=case.id,
        status="pending"
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Start background task
    import os
    db_url = os.getenv("DATABASE_URL", "postgresql://forensic_user:forensic_pass_dev@localhost:5432/tor_analyzer")
    background_tasks.add_task(run_correlation_task, job_id, case.id, db_url)
    
    return job

@router.get("/{job_id}/results")
async def get_correlation_results(job_id: str, db: Session = Depends(get_db)):
    """Get correlation results for a job"""
    job = db.query(CorrelationJob).filter(CorrelationJob.job_id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return {
        "job_id": job.job_id,
        "status": job.status,
        "created_at": job.created_at,
        "completed_at": job.completed_at,
        "results": job.results,
        "error_message": job.error_message
    }

@router.get("/jobs")
async def list_jobs(limit: int = 20, db: Session = Depends(get_db)):
    """List all correlation jobs"""
    jobs = db.query(CorrelationJob).order_by(CorrelationJob.created_at.desc()).limit(limit).all()
    return jobs
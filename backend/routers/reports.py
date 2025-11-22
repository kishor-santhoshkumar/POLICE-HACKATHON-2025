from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime
import os

from database import get_db
from models import Case, Flow, CorrelationJob, TorRelay
from services.report_generator import generate_forensic_report

router = APIRouter()

@router.post("/generate/{case_id}")
async def generate_report(case_id: str, db: Session = Depends(get_db)):
    """Generate forensic PDF report for a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get correlation results
    job = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).first()
    
    if not job or not job.results:
        raise HTTPException(status_code=404, detail="No correlation results found for this case")
    
    # Get flows
    flows = db.query(Flow).filter(Flow.case_id == case.id).all()
    
    # Generate report
    report_data = {
        "case": {
            "case_id": case.case_id,
            "investigator": case.investigator,
            "description": case.description,
            "created_at": case.created_at.isoformat(),
            "status": case.status
        },
        "flows": {
            "total": len(flows),
            "file_hashes": list(set([f.file_hash for f in flows]))
        },
        "correlation": {
            "job_id": job.job_id,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "candidates": job.results.get("candidates", []),
            "execution_time_ms": job.results.get("execution_time_ms", 0)
        }
    }
    
    # Generate PDF
    output_path = f"/tmp/forensic_report_{case_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    generate_forensic_report(report_data, output_path)
    
    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename=f"TN_Police_Forensic_Report_{case_id}.pdf"
    )

@router.get("/list/{case_id}")
async def list_reports(case_id: str, db: Session = Depends(get_db)):
    """List available reports for a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get all completed correlation jobs
    jobs = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).all()
    
    return {
        "case_id": case_id,
        "available_reports": len(jobs),
        "jobs": [
            {
                "job_id": job.job_id,
                "completed_at": job.completed_at.isoformat() if job.completed_at else None,
                "candidates_found": len(job.results.get("candidates", [])) if job.results else 0
            }
            for job in jobs
        ]
    }

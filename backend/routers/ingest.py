from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import hashlib
import json
from datetime import datetime

from database import get_db
from models import Case, Flow, AuditLog
from schemas import CaseCreate, CaseResponse, FlowResponse
from services.pcap_parser import parse_pcap_file, parse_flow_json

router = APIRouter()

@router.post("/case", response_model=CaseResponse)
async def create_case(case: CaseCreate, db: Session = Depends(get_db)):
    """Create a new forensic case"""
    existing = db.query(Case).filter(Case.case_id == case.case_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Case ID already exists")
    
    db_case = Case(**case.dict())
    db.add(db_case)
    db.commit()
    db.refresh(db_case)
    
    # Audit log
    audit = AuditLog(
        user_id=case.investigator,
        action="CREATE_CASE",
        resource_type="case",
        resource_id=case.case_id,
        details={"description": case.description},
        ip_address="system"
    )
    db.add(audit)
    db.commit()
    
    return db_case

@router.post("/upload")
async def upload_pcap(
    case_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload PCAP or flow JSON file"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    try:
        content = await file.read()
        file_hash = hashlib.sha256(content).hexdigest()
        
        # Determine file type and parse
        flows_data = []
        if file.filename.endswith('.json'):
            flows_data = parse_flow_json(content)
        elif file.filename.endswith('.pcap') or file.filename.endswith('.pcapng'):
            # Save temporarily and parse
            temp_path = f"/tmp/{file_hash}.pcap"
            with open(temp_path, "wb") as f:
                f.write(content)
            flows_data = parse_pcap_file(temp_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type. Use .pcap, .pcapng, or .json")
        
        # Store flows
        flows_added = 0
        for flow_data in flows_data:
            flow = Flow(
                case_id=case.id,
                file_hash=file_hash,
                **flow_data
            )
            db.add(flow)
            flows_added += 1
        
        db.commit()
        
        # Audit log
        audit = AuditLog(
            user_id=case.investigator,
            action="UPLOAD_PCAP",
            resource_type="flow",
            resource_id=case_id,
            details={"filename": file.filename, "hash": file_hash, "flows": flows_added},
            ip_address="system"
        )
        db.add(audit)
        db.commit()
        
        return {
            "message": f"Successfully uploaded and parsed {flows_added} flows",
            "file_hash": file_hash,
            "flows_count": flows_added
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.get("/cases")
async def list_cases(db: Session = Depends(get_db)):
    """List all cases"""
    cases = db.query(Case).all()
    return cases

@router.get("/case/{case_id}/flows")
async def get_case_flows(case_id: str, limit: int = 100, db: Session = Depends(get_db)):
    """Get flows for a specific case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    flows = db.query(Flow).filter(Flow.case_id == case.id).limit(limit).all()
    return flows

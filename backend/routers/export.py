from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
import json
import io
import csv
from datetime import datetime

from database import get_db
from models import Case, Flow, CorrelationJob
from services.graph_exporter import export_graph_png, export_graph_svg

router = APIRouter()

@router.get("/{case_id}/graph/png")
async def export_graph_png_endpoint(case_id: str, db: Session = Depends(get_db)):
    """Export graph as PNG image"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get latest correlation job
    job = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).first()
    
    if not job or not job.results:
        raise HTTPException(status_code=404, detail="No correlation results found")
    
    # Generate PNG
    png_bytes = export_graph_png(job.results, case_id)
    
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={
            "Content-Disposition": f"attachment; filename={case_id}_graph.png"
        }
    )

@router.get("/{case_id}/graph/svg")
async def export_graph_svg_endpoint(case_id: str, db: Session = Depends(get_db)):
    """Export graph as SVG vector image"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get latest correlation job
    job = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).first()
    
    if not job or not job.results:
        raise HTTPException(status_code=404, detail="No correlation results found")
    
    # Generate SVG
    svg_content = export_graph_svg(job.results, case_id)
    
    return Response(
        content=svg_content,
        media_type="image/svg+xml",
        headers={
            "Content-Disposition": f"attachment; filename={case_id}_graph.svg"
        }
    )

@router.get("/{case_id}/results.json")
async def export_results_json(case_id: str, db: Session = Depends(get_db)):
    """Export complete correlation results as JSON"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get latest correlation job
    job = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).first()
    
    if not job or not job.results:
        raise HTTPException(status_code=404, detail="No correlation results found")
    
    # Build complete export data
    export_data = {
        "case_id": case_id,
        "investigator": case.investigator,
        "case_description": case.description,
        "analysis_timestamp": job.completed_at.isoformat() if job.completed_at else None,
        "correlation_results": job.results,
        "metadata": {
            "job_id": job.job_id,
            "created_at": job.created_at.isoformat(),
            "total_candidates": len(job.results.get("candidates", [])),
            "execution_time_ms": job.results.get("execution_time_ms"),
            "total_flows_analyzed": job.results.get("total_flows_analyzed")
        }
    }
    
    return Response(
        content=json.dumps(export_data, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename={case_id}_results.json"
        }
    )

@router.get("/{case_id}/timeline.json")
async def export_timeline_json(case_id: str, db: Session = Depends(get_db)):
    """Export timeline data as JSON"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get flows for timeline
    flows = db.query(Flow).filter(Flow.case_id == case.id).order_by(Flow.first_seen).all()
    
    if not flows:
        raise HTTPException(status_code=404, detail="No flow data found")
    
    # Build timeline events
    events = []
    base_time = flows[0].first_seen if flows else datetime.utcnow()
    
    for flow in flows:
        delta_ms = int((flow.first_seen - base_time).total_seconds() * 1000)
        events.append({
            "event_type": "flow_start",
            "timestamp": flow.first_seen.isoformat(),
            "delta_ms": delta_ms,
            "src_ip": flow.src_ip,
            "dst_ip": flow.dst_ip,
            "protocol": flow.protocol,
            "packet_count": flow.packet_count,
            "byte_count": flow.byte_count
        })
    
    timeline_data = {
        "case_id": case_id,
        "base_timestamp": base_time.isoformat(),
        "total_events": len(events),
        "duration_ms": events[-1]["delta_ms"] if events else 0,
        "events": events
    }
    
    return Response(
        content=json.dumps(timeline_data, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f"attachment; filename={case_id}_timeline.json"
        }
    )

@router.get("/{case_id}/timeline.csv")
async def export_timeline_csv(case_id: str, db: Session = Depends(get_db)):
    """Export timeline data as CSV"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get flows for timeline
    flows = db.query(Flow).filter(Flow.case_id == case.id).order_by(Flow.first_seen).all()
    
    if not flows:
        raise HTTPException(status_code=404, detail="No flow data found")
    
    # Build CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        "event",
        "timestamp",
        "delta_ms",
        "src_ip",
        "dst_ip",
        "protocol",
        "packet_count",
        "byte_count"
    ])
    
    # Data rows
    base_time = flows[0].first_seen
    for flow in flows:
        delta_ms = int((flow.first_seen - base_time).total_seconds() * 1000)
        writer.writerow([
            "flow_start",
            flow.first_seen.isoformat(),
            delta_ms,
            flow.src_ip,
            flow.dst_ip,
            flow.protocol,
            flow.packet_count,
            flow.byte_count
        ])
    
    csv_content = output.getvalue()
    output.close()
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={case_id}_timeline.csv"
        }
    )

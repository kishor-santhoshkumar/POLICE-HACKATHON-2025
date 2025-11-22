from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import json
import requests

from database import get_db
from models import TorRelay
from schemas import TorRelayResponse, TorRelayCreate

router = APIRouter()

@router.get("/relays", response_model=List[TorRelayResponse])
async def get_relays(
    role: Optional[str] = None,
    country: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get TOR relays with optional filters"""
    query = db.query(TorRelay)
    
    if role:
        # Use JSON contains operator for PostgreSQL
        from sqlalchemy import cast, String
        query = query.filter(cast(TorRelay.role_flags, String).contains(role))
    if country:
        query = query.filter(TorRelay.country == country)
    
    relays = query.limit(limit).all()
    return relays

@router.get("/relay/{fingerprint}", response_model=TorRelayResponse)
async def get_relay(fingerprint: str, db: Session = Depends(get_db)):
    """Get specific relay by fingerprint"""
    relay = db.query(TorRelay).filter(TorRelay.fingerprint == fingerprint).first()
    if not relay:
        raise HTTPException(status_code=404, detail="Relay not found")
    return relay

@router.post("/upload-consensus")
async def upload_consensus(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload TOR consensus JSON file"""
    try:
        content = await file.read()
        data = json.loads(content)
        
        # Handle both list and dict formats
        if isinstance(data, list):
            relays_list = data
        elif isinstance(data, dict):
            relays_list = data.get("relays", [])
        else:
            raise ValueError("Invalid JSON format. Expected list or dict with 'relays' key")
        
        relays_added = 0
        for relay_data in relays_list:
            # Parse dates, handling 'Z' suffix
            first_seen_str = relay_data.get("first_seen", datetime.utcnow().isoformat())
            last_seen_str = relay_data.get("last_seen", datetime.utcnow().isoformat())
            
            # Remove 'Z' suffix if present and replace with +00:00
            first_seen_str = first_seen_str.replace("Z", "+00:00")
            last_seen_str = last_seen_str.replace("Z", "+00:00")
            
            relay = TorRelay(
                fingerprint=relay_data.get("fingerprint"),
                ip_address=relay_data.get("or_addresses", [""])[0].split(":")[0] if relay_data.get("or_addresses") else "",
                nickname=relay_data.get("nickname"),
                role_flags=relay_data.get("flags", []),
                bandwidth=relay_data.get("bandwidth", 0),
                country=relay_data.get("country", ""),
                uptime=relay_data.get("uptime", 0),
                first_seen=datetime.fromisoformat(first_seen_str),
                last_seen=datetime.fromisoformat(last_seen_str)
            )
            
            existing = db.query(TorRelay).filter(TorRelay.fingerprint == relay.fingerprint).first()
            if not existing:
                db.add(relay)
                relays_added += 1
        
        db.commit()
        return {"message": f"Successfully imported {relays_added} relays", "total": relays_added}
    
    except Exception as e:
        import traceback
        error_detail = f"Error processing file: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)  # Log to console
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")

@router.post("/fetch-live")
async def fetch_live_relays(db: Session = Depends(get_db)):
    """Fetch live TOR relay data from Onionoo API"""
    try:
        response = requests.get("https://onionoo.torproject.org/details", timeout=30)
        response.raise_for_status()
        data = response.json()
        
        relays_added = 0
        for relay_data in data.get("relays", [])[:100]:  # Limit to 100 for demo
            relay = TorRelay(
                fingerprint=relay_data.get("fingerprint"),
                ip_address=relay_data.get("or_addresses", [""])[0].split(":")[0] if relay_data.get("or_addresses") else "",
                nickname=relay_data.get("nickname"),
                role_flags=relay_data.get("flags", []),
                bandwidth=relay_data.get("observed_bandwidth", 0),
                country=relay_data.get("country", ""),
                uptime=0,
                first_seen=datetime.fromisoformat(relay_data.get("first_seen", datetime.utcnow().isoformat()).replace("Z", "+00:00")),
                last_seen=datetime.fromisoformat(relay_data.get("last_seen", datetime.utcnow().isoformat()).replace("Z", "+00:00"))
            )
            
            existing = db.query(TorRelay).filter(TorRelay.fingerprint == relay.fingerprint).first()
            if not existing:
                db.add(relay)
                relays_added += 1
        
        db.commit()
        return {"message": f"Successfully fetched {relays_added} relays from Onionoo", "total": relays_added}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching relays: {str(e)}")

@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get TOR relay statistics"""
    from sqlalchemy import cast, String
    
    total = db.query(TorRelay).count()
    guards = db.query(TorRelay).filter(cast(TorRelay.role_flags, String).contains("Guard")).count()
    exits = db.query(TorRelay).filter(cast(TorRelay.role_flags, String).contains("Exit")).count()
    
    return {
        "total_relays": total,
        "guard_relays": guards,
        "exit_relays": exits,
        "last_updated": datetime.utcnow().isoformat()
    }

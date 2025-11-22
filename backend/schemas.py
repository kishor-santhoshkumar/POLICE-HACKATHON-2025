from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class TorRelayBase(BaseModel):
    fingerprint: str
    ip_address: str
    nickname: Optional[str] = None
    role_flags: List[str] = []
    bandwidth: int = 0
    country: Optional[str] = None
    uptime: int = 0

class TorRelayCreate(TorRelayBase):
    first_seen: datetime
    last_seen: datetime

class TorRelayResponse(TorRelayBase):
    id: int
    first_seen: datetime
    last_seen: datetime
    timestamp: datetime
    
    class Config:
        from_attributes = True

class CaseCreate(BaseModel):
    case_id: str
    investigator: str
    description: str

class CaseResponse(BaseModel):
    id: int
    case_id: str
    investigator: str
    description: str
    created_at: datetime
    status: str
    
    class Config:
        from_attributes = True

class FlowCreate(BaseModel):
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    first_seen: datetime
    last_seen: datetime
    packet_count: int
    byte_count: int
    tcp_flags: Optional[str] = None
    ja3_fingerprint: Optional[str] = None

class FlowResponse(FlowCreate):
    id: int
    case_id: int
    file_hash: str
    
    class Config:
        from_attributes = True

class CorrelationJobResponse(BaseModel):
    id: int
    job_id: str
    case_id: int
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    results: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True

class CorrelationCandidate(BaseModel):
    rank: int
    origin_ip: str
    confidence: float
    timing_score: float
    bandwidth_score: float
    repeat_score: float
    prior_score: float
    entry_relay: Optional[Dict[str, Any]] = None
    path: List[Dict[str, Any]] = []

class CorrelationResults(BaseModel):
    job_id: str
    case_id: str
    candidates: List[CorrelationCandidate]
    total_flows_analyzed: int
    execution_time_ms: float
    timestamp: datetime

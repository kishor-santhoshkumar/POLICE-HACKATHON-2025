from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class TorRelay(Base):
    __tablename__ = "tor_relays"
    
    id = Column(Integer, primary_key=True, index=True)
    fingerprint = Column(String, unique=True, index=True)
    ip_address = Column(String, index=True)
    nickname = Column(String)
    role_flags = Column(JSON)  # ["Guard", "Exit", "Fast", etc.]
    bandwidth = Column(Integer)
    country = Column(String)
    uptime = Column(Integer)
    first_seen = Column(DateTime)
    last_seen = Column(DateTime)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
class Case(Base):
    __tablename__ = "cases"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, unique=True, index=True)
    investigator = Column(String)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="active")
    
    flows = relationship("Flow", back_populates="case")
    correlation_jobs = relationship("CorrelationJob", back_populates="case")

class Flow(Base):
    __tablename__ = "flows"
    
    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"))
    src_ip = Column(String, index=True)
    dst_ip = Column(String, index=True)
    src_port = Column(Integer)
    dst_port = Column(Integer)
    protocol = Column(String)
    first_seen = Column(DateTime, index=True)
    last_seen = Column(DateTime)
    packet_count = Column(Integer)
    byte_count = Column(Integer)
    tcp_flags = Column(String)
    ja3_fingerprint = Column(String, nullable=True)
    file_hash = Column(String)
    
    case = relationship("Case", back_populates="flows")

class CorrelationJob(Base):
    __tablename__ = "correlation_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"))
    status = Column(String, default="pending")  # pending, running, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    results = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    
    case = relationship("Case", back_populates="correlation_jobs")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String)
    action = Column(String)
    resource_type = Column(String)
    resource_id = Column(String)
    details = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String)

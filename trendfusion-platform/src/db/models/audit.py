# Audit Log Table Definition
from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.sql import func
from src.db.base import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Who did it?
    user_id = Column(String, index=True, nullable=True) # Auth0 ID
    
    # What did they do?
    endpoint = Column(String, index=True)
    method = Column(String) # GET/POST
    
    # What was the content? (Crucial for IP review)
    # Text is stored for searchability. In prod, encrypt PII.
    input_payload = Column(Text, nullable=True) 
    output_payload = Column(Text, nullable=True)
    
    # Performance/Cost metadata
    status_code = Column(Integer)
    process_time_ms = Column(Float)
    
    # Trace ID for linking with Datadog/Splunk
    trace_id = Column(String, index=True, nullable=True)
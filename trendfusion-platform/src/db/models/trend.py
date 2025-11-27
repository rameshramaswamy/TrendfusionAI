from sqlalchemy import Column, Integer, String, Date, Float
from sqlalchemy.sql import func
from src.db.base import Base

class TrendHistory(Base):
    __tablename__ = "trend_history"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, server_default=func.current_date(), index=True)
    topic = Column(String, index=True)
    growth_score = Column(Integer)
    source = Column(String)
    
    # We can query: SELECT topic, AVG(growth_score) FROM trend_history GROUP BY topic
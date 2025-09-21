from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
class JobDescription(Base):
    __tablename__ = "job_descriptions"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    location = Column(String, nullable=True)
    raw_text = Column(Text, nullable=False)
    parsed_data = Column(JSON, nullable=True)  
    must_have_skills = Column(JSON, nullable=True)
    good_to_have_skills = Column(JSON, nullable=True) 
    qualifications = Column(JSON, nullable=True)  
    experience_required = Column(String, nullable=True)  
    job_type = Column(String, nullable=True)  
    description = Column(Text, nullable=True)
    responsibilities = Column(JSON, nullable=True)  
    benefits = Column(JSON, nullable=True)  
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_active = Column(String, default="active")  
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    evaluations = relationship("Evaluation", back_populates="job_description")

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String, nullable=False)  # PDF, DOCX
    
    # Parsed content
    raw_text = Column(Text, nullable=True)
    parsed_data = Column(JSON, nullable=True)  # Structured parsed data
    
    # Student information
    student_name = Column(String, nullable=True)
    student_email = Column(String, nullable=True)
    student_phone = Column(String, nullable=True)
    location = Column(String, nullable=True)
    
    # Extracted information
    skills = Column(JSON, nullable=True)  # List of skills
    education = Column(JSON, nullable=True)  # Education details
    experience = Column(JSON, nullable=True)  # Work experience
    projects = Column(JSON, nullable=True)  # Projects
    certifications = Column(JSON, nullable=True)  # Certifications
    
    # Metadata
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    evaluations = relationship("Evaluation", back_populates="resume")

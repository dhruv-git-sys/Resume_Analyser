from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Evaluation(Base):
    __tablename__ = "evaluations"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_description_id = Column(Integer, ForeignKey("job_descriptions.id"), nullable=False)
    
    # Scores
    relevance_score = Column(Float, nullable=False)  # 0-100
    hard_match_score = Column(Float, nullable=True)  # 0-100
    semantic_match_score = Column(Float, nullable=True)  # 0-100
    
    # Verdict
    verdict = Column(String, nullable=False)  # High, Medium, Low
    
    # Detailed analysis
    missing_skills = Column(JSON, nullable=True)  # List of missing skills
    missing_certifications = Column(JSON, nullable=True)  # List of missing certifications
    missing_projects = Column(JSON, nullable=True)  # List of missing project types
    missing_education = Column(JSON, nullable=True)  # Missing education requirements
    
    # Matched elements
    matched_skills = Column(JSON, nullable=True)  # List of matched skills
    matched_experience = Column(JSON, nullable=True)  # Matched experience details
    matched_education = Column(JSON, nullable=True)  # Matched education
    
    # Feedback and suggestions
    improvement_suggestions = Column(Text, nullable=True)
    strengths = Column(JSON, nullable=True)  # List of strengths
    weaknesses = Column(JSON, nullable=True)  # List of areas for improvement
    
    # Analysis details
    analysis_details = Column(JSON, nullable=True)  # Detailed analysis breakdown
    processing_time = Column(Float, nullable=True)  # Time taken for analysis
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    resume = relationship("Resume", back_populates="evaluations")
    job_description = relationship("JobDescription", back_populates="evaluations")

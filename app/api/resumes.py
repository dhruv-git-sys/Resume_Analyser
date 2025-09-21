from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import os
import uuid
from datetime import datetime

from app.core.database import get_db
from app.models.resume import Resume
from app.models.evaluation import Evaluation
from app.api.dependencies import get_current_active_user
from app.services.resume_parser import ResumeParser
from app.services.evaluation_engine import EvaluationEngine

router = APIRouter(prefix="/resumes", tags=["resumes"])


class ResumeResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    student_name: Optional[str]
    student_email: Optional[str]
    student_phone: Optional[str]
    location: Optional[str]
    created_at: datetime
    relevance_score: Optional[float] = None
    verdict: Optional[str] = None

    class Config:
        from_attributes = True


class ResumeUpload(BaseModel):
    student_name: Optional[str] = None
    student_email: Optional[str] = None
    student_phone: Optional[str] = None
    location: Optional[str] = None


@router.post("/upload", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    student_name: Optional[str] = Form(None),
    student_email: Optional[str] = Form(None),
    student_phone: Optional[str] = Form(None),
    location: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Upload a resume file"""
    # Validate file type
    if not file.filename.lower().endswith(('.pdf', '.docx', '.doc')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are allowed"
        )
    
    # Check file size (10MB limit)
    file_size = 0
    content = await file.read()
    file_size = len(content)
    
    if file_size > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 10MB limit"
        )
    
    # Create upload directory if it doesn't exist
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        buffer.write(content)
    
    # Determine file type
    file_type = "PDF" if file_extension.lower() == '.pdf' else "DOCX"
    
    # Create database record
    db_resume = Resume(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        file_type=file_type,
        student_name=student_name,
        student_email=student_email,
        student_phone=student_phone,
        location=location,
        uploaded_by=current_user.id
    )
    
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    
    return db_resume


@router.get("/", response_model=List[ResumeResponse])
def get_resumes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get list of resumes with optional filtering"""
    query = db.query(Resume)
    
    # Apply filters
    if search:
        query = query.filter(
            Resume.student_name.ilike(f"%{search}%") |
            Resume.student_email.ilike(f"%{search}%") |
            Resume.original_filename.ilike(f"%{search}%")
        )
    
    if location:
        query = query.filter(Resume.location.ilike(f"%{location}%"))
    
    # Get resumes with latest evaluation scores
    resumes = query.offset(skip).limit(limit).all()
    
    # Add evaluation scores
    result = []
    for resume in resumes:
        resume_dict = {
            "id": resume.id,
            "filename": resume.filename,
            "original_filename": resume.original_filename,
            "file_size": resume.file_size,
            "file_type": resume.file_type,
            "student_name": resume.student_name,
            "student_email": resume.student_email,
            "student_phone": resume.student_phone,
            "location": resume.location,
            "created_at": resume.created_at,
            "relevance_score": None,
            "verdict": None
        }
        
        # Get latest evaluation
        latest_evaluation = db.query(Evaluation).filter(
            Evaluation.resume_id == resume.id
        ).order_by(Evaluation.created_at.desc()).first()
        
        if latest_evaluation:
            resume_dict["relevance_score"] = latest_evaluation.relevance_score
            resume_dict["verdict"] = latest_evaluation.verdict
        
        result.append(resume_dict)
    
    return result


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get a specific resume by ID"""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Get latest evaluation
    latest_evaluation = db.query(Evaluation).filter(
        Evaluation.resume_id == resume.id
    ).order_by(Evaluation.created_at.desc()).first()
    
    resume_dict = {
        "id": resume.id,
        "filename": resume.filename,
        "original_filename": resume.original_filename,
        "file_size": resume.file_size,
        "file_type": resume.file_type,
        "student_name": resume.student_name,
        "student_email": resume.student_email,
        "student_phone": resume.student_phone,
        "location": resume.location,
        "created_at": resume.created_at,
        "relevance_score": latest_evaluation.relevance_score if latest_evaluation else None,
        "verdict": latest_evaluation.verdict if latest_evaluation else None
    }
    
    return resume_dict


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Delete a resume"""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Delete file from filesystem
    if os.path.exists(resume.file_path):
        os.remove(resume.file_path)
    
    # Delete from database
    db.delete(resume)
    db.commit()
    
    return {"message": "Resume deleted successfully"}


@router.post("/{resume_id}/parse")
def parse_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Parse a resume to extract structured data"""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    try:
        # Parse resume
        parser = ResumeParser()
        parsed_data = parser.parse_resume(resume.file_path, resume.file_type)
        
        # Update resume with parsed data
        resume.raw_text = parsed_data.get("raw_text", "")
        resume.parsed_data = parsed_data
        resume.student_name = parsed_data.get("contact_info", {}).get("name", resume.student_name)
        resume.student_email = parsed_data.get("contact_info", {}).get("email", resume.student_email)
        resume.student_phone = parsed_data.get("contact_info", {}).get("phone", resume.student_phone)
        
        # Extract structured data
        sections = parsed_data.get("sections", {})
        resume.skills = sections.get("skills", [])
        resume.education = sections.get("education", [])
        resume.experience = sections.get("experience", [])
        resume.projects = sections.get("projects", [])
        resume.certifications = sections.get("certifications", [])
        
        db.commit()
        
        return {"message": "Resume parsed successfully", "parsed_data": parsed_data}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error parsing resume: {str(e)}"
        )

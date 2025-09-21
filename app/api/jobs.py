from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.models.job_description import JobDescription
from app.models.evaluation import Evaluation
from app.api.dependencies import get_current_active_user
from app.services.job_parser import JobDescriptionParser

router = APIRouter(prefix="/jobs", tags=["job descriptions"])


class JobDescriptionResponse(BaseModel):
    id: int
    title: str
    company: str
    location: Optional[str]
    is_active: str
    created_at: datetime
    must_have_skills: Optional[List[str]] = None
    good_to_have_skills: Optional[List[str]] = None
    experience_required: Optional[str] = None

    class Config:
        from_attributes = True


class JobDescriptionCreate(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    raw_text: str


class JobDescriptionUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    raw_text: Optional[str] = None
    is_active: Optional[str] = None


@router.post("/", response_model=JobDescriptionResponse)
def create_job_description(
    job: JobDescriptionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Create a new job description"""
    db_job = JobDescription(
        title=job.title,
        company=job.company,
        location=job.location,
        raw_text=job.raw_text,
        uploaded_by=current_user.id,
        is_active="active"
    )
    
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    return db_job


@router.post("/upload", response_model=JobDescriptionResponse)
async def upload_job_description(
    file: UploadFile = File(...),
    title: str = Form(...),
    company: str = Form(...),
    location: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Upload a job description file"""
    # Validate file type
    if not file.filename.lower().endswith(('.txt', '.pdf', '.docx', '.doc')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only TXT, PDF, and DOCX files are allowed"
        )
    
    # Read file content
    content = await file.read()
    raw_text = content.decode('utf-8')
    
    # Create job description
    db_job = JobDescription(
        title=title,
        company=company,
        location=location,
        raw_text=raw_text,
        uploaded_by=current_user.id,
        is_active="active"
    )
    
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    return db_job


@router.get("/", response_model=List[JobDescriptionResponse])
def get_job_descriptions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    company: Optional[str] = Query(None),
    is_active: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get list of job descriptions with optional filtering"""
    query = db.query(JobDescription)
    
    # Apply filters
    if search:
        query = query.filter(
            JobDescription.title.ilike(f"%{search}%") |
            JobDescription.company.ilike(f"%{search}%") |
            JobDescription.raw_text.ilike(f"%{search}%")
        )
    
    if company:
        query = query.filter(JobDescription.company.ilike(f"%{company}%"))
    
    if is_active:
        query = query.filter(JobDescription.is_active == is_active)
    
    jobs = query.offset(skip).limit(limit).all()
    
    # Add parsed data if available
    result = []
    for job in jobs:
        job_dict = {
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "is_active": job.is_active,
            "created_at": job.created_at,
            "must_have_skills": job.must_have_skills,
            "good_to_have_skills": job.good_to_have_skills,
            "experience_required": job.experience_required
        }
        result.append(job_dict)
    
    return result


@router.get("/{job_id}", response_model=JobDescriptionResponse)
def get_job_description(
    job_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get a specific job description by ID"""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "is_active": job.is_active,
        "created_at": job.created_at,
        "must_have_skills": job.must_have_skills,
        "good_to_have_skills": job.good_to_have_skills,
        "experience_required": job.experience_required
    }


@router.put("/{job_id}", response_model=JobDescriptionResponse)
def update_job_description(
    job_id: int,
    job_update: JobDescriptionUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Update a job description"""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Update fields
    if job_update.title is not None:
        job.title = job_update.title
    if job_update.company is not None:
        job.company = job_update.company
    if job_update.location is not None:
        job.location = job_update.location
    if job_update.raw_text is not None:
        job.raw_text = job_update.raw_text
    if job_update.is_active is not None:
        job.is_active = job_update.is_active
    
    db.commit()
    db.refresh(job)
    
    return job


@router.delete("/{job_id}")
def delete_job_description(
    job_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Delete a job description"""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Delete related evaluations
    db.query(Evaluation).filter(Evaluation.job_description_id == job_id).delete()
    
    # Delete job description
    db.delete(job)
    db.commit()
    
    return {"message": "Job description deleted successfully"}


@router.post("/{job_id}/parse")
def parse_job_description(
    job_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Parse a job description to extract structured data"""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    try:
        # Parse job description
        parser = JobDescriptionParser()
        parsed_data = parser.parse_job_description(job.raw_text)
        
        # Update job with parsed data
        job.parsed_data = parsed_data
        job.must_have_skills = parsed_data.get("must_have_skills", [])
        job.good_to_have_skills = parsed_data.get("good_to_have_skills", [])
        job.qualifications = parsed_data.get("qualifications", [])
        job.experience_required = parsed_data.get("experience_required", "")
        job.job_type = parsed_data.get("job_type", "")
        job.description = parsed_data.get("parsed_data", {}).get("description", "")
        job.responsibilities = parsed_data.get("responsibilities", [])
        job.benefits = parsed_data.get("benefits", [])
        
        db.commit()
        
        return {"message": "Job description parsed successfully", "parsed_data": parsed_data}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error parsing job description: {str(e)}"
        )

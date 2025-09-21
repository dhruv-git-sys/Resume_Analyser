from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.models.evaluation import Evaluation
from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.api.dependencies import get_current_active_user
from app.services.evaluation_engine import EvaluationEngine

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


class EvaluationResponse(BaseModel):
    id: int
    resume_id: int
    job_description_id: int
    relevance_score: float
    verdict: str
    hard_match_score: Optional[float]
    semantic_match_score: Optional[float]
    missing_skills: Optional[List[str]]
    missing_certifications: Optional[List[str]]
    missing_projects: Optional[List[str]]
    missing_education: Optional[List[str]]
    matched_skills: Optional[List[str]]
    improvement_suggestions: Optional[str]
    strengths: Optional[List[str]]
    weaknesses: Optional[List[str]]
    processing_time: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


class EvaluationRequest(BaseModel):
    resume_id: int
    job_description_id: int


class BatchEvaluationRequest(BaseModel):
    job_description_id: int
    resume_ids: List[int]


@router.post("/", response_model=EvaluationResponse)
def create_evaluation(
    evaluation: EvaluationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Create a new evaluation for a resume against a job description"""
    # Check if resume exists
    resume = db.query(Resume).filter(Resume.id == evaluation.resume_id).first()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Check if job description exists
    job = db.query(JobDescription).filter(JobDescription.id == evaluation.job_description_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Check if evaluation already exists
    existing_evaluation = db.query(Evaluation).filter(
        Evaluation.resume_id == evaluation.resume_id,
        Evaluation.job_description_id == evaluation.job_description_id
    ).first()
    
    if existing_evaluation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Evaluation already exists for this resume and job combination"
        )
    
    try:
        # Prepare data for evaluation
        resume_data = {
            "id": resume.id,
            "file_path": resume.file_path,
            "file_type": resume.file_type,
            "raw_text": resume.raw_text or "",
            "parsed_data": resume.parsed_data or {},
            "sections": {
                "skills": resume.skills or [],
                "education": resume.education or [],
                "experience": resume.experience or [],
                "projects": resume.projects or [],
                "certifications": resume.certifications or []
            }
        }
        
        job_data = {
            "id": job.id,
            "raw_text": job.raw_text,
            "parsed_data": job.parsed_data or {},
            "must_have_skills": job.must_have_skills or [],
            "good_to_have_skills": job.good_to_have_skills or [],
            "qualifications": job.qualifications or [],
            "experience_required": job.experience_required or "",
            "responsibilities": job.responsibilities or []
        }
        
        # Run evaluation
        evaluation_engine = EvaluationEngine()
        evaluation_result = evaluation_engine.evaluate_resume_against_job(resume_data, job_data)
        
        # Create evaluation record
        db_evaluation = Evaluation(
            resume_id=evaluation.resume_id,
            job_description_id=evaluation.job_description_id,
            relevance_score=evaluation_result["relevance_score"],
            verdict=evaluation_result["verdict"],
            hard_match_score=evaluation_result.get("hard_match", {}).get("total_score"),
            semantic_match_score=evaluation_result.get("semantic_match", {}).get("overall_score"),
            missing_skills=evaluation_result.get("missing_elements", {}).get("skills", []),
            missing_certifications=evaluation_result.get("missing_elements", {}).get("certifications", []),
            missing_projects=evaluation_result.get("missing_elements", {}).get("projects", []),
            missing_education=evaluation_result.get("missing_elements", {}).get("education", []),
            matched_skills=evaluation_result.get("matched_elements", {}).get("skills", []),
            improvement_suggestions=evaluation_result.get("feedback", {}).get("overall_feedback", ""),
            strengths=evaluation_result.get("feedback", {}).get("strengths", []),
            weaknesses=evaluation_result.get("feedback", {}).get("weaknesses", []),
            analysis_details=evaluation_result.get("analysis_details", {}),
            processing_time=evaluation_result.get("processing_time")
        )
        
        db.add(db_evaluation)
        db.commit()
        db.refresh(db_evaluation)
        
        return db_evaluation
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating evaluation: {str(e)}"
        )


@router.post("/batch", response_model=List[EvaluationResponse])
def create_batch_evaluations(
    batch_request: BatchEvaluationRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Create evaluations for multiple resumes against a job description"""
    # Check if job description exists
    job = db.query(JobDescription).filter(JobDescription.id == batch_request.job_description_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Check if all resumes exist
    resumes = db.query(Resume).filter(Resume.id.in_(batch_request.resume_ids)).all()
    if len(resumes) != len(batch_request.resume_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more resumes not found"
        )
    
    # Prepare job data
    job_data = {
        "id": job.id,
        "raw_text": job.raw_text,
        "parsed_data": job.parsed_data or {},
        "must_have_skills": job.must_have_skills or [],
        "good_to_have_skills": job.good_to_have_skills or [],
        "qualifications": job.qualifications or [],
        "experience_required": job.experience_required or "",
        "responsibilities": job.responsibilities or []
    }
    
    # Prepare resume data
    resume_data_list = []
    for resume in resumes:
        resume_data = {
            "id": resume.id,
            "file_path": resume.file_path,
            "file_type": resume.file_type,
            "raw_text": resume.raw_text or "",
            "parsed_data": resume.parsed_data or {},
            "sections": {
                "skills": resume.skills or [],
                "education": resume.education or [],
                "experience": resume.experience or [],
                "projects": resume.projects or [],
                "certifications": resume.certifications or []
            }
        }
        resume_data_list.append(resume_data)
    
    try:
        # Run batch evaluation
        evaluation_engine = EvaluationEngine()
        batch_results = evaluation_engine.batch_evaluate(resume_data_list, job_data)
        
        # Create evaluation records
        evaluations = []
        for result in batch_results:
            if "error" not in result["evaluation"]:
                db_evaluation = Evaluation(
                    resume_id=result["resume_id"],
                    job_description_id=batch_request.job_description_id,
                    relevance_score=result["evaluation"]["relevance_score"],
                    verdict=result["evaluation"]["verdict"],
                    hard_match_score=result["evaluation"].get("hard_match", {}).get("total_score"),
                    semantic_match_score=result["evaluation"].get("semantic_match", {}).get("overall_score"),
                    missing_skills=result["evaluation"].get("missing_elements", {}).get("skills", []),
                    missing_certifications=result["evaluation"].get("missing_elements", {}).get("certifications", []),
                    missing_projects=result["evaluation"].get("missing_elements", {}).get("projects", []),
                    missing_education=result["evaluation"].get("missing_elements", {}).get("education", []),
                    matched_skills=result["evaluation"].get("matched_elements", {}).get("skills", []),
                    improvement_suggestions=result["evaluation"].get("feedback", {}).get("overall_feedback", ""),
                    strengths=result["evaluation"].get("feedback", {}).get("strengths", []),
                    weaknesses=result["evaluation"].get("feedback", {}).get("weaknesses", []),
                    analysis_details=result["evaluation"].get("analysis_details", {}),
                    processing_time=result["evaluation"].get("processing_time")
                )
                
                db.add(db_evaluation)
                evaluations.append(db_evaluation)
        
        db.commit()
        
        # Refresh all evaluations
        for evaluation in evaluations:
            db.refresh(evaluation)
        
        return evaluations
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating batch evaluations: {str(e)}"
        )


@router.get("/", response_model=List[EvaluationResponse])
def get_evaluations(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    resume_id: Optional[int] = Query(None),
    job_description_id: Optional[int] = Query(None),
    verdict: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None),
    max_score: Optional[float] = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get evaluations with optional filtering"""
    query = db.query(Evaluation)
    
    # Apply filters
    if resume_id:
        query = query.filter(Evaluation.resume_id == resume_id)
    
    if job_description_id:
        query = query.filter(Evaluation.job_description_id == job_description_id)
    
    if verdict:
        query = query.filter(Evaluation.verdict == verdict)
    
    if min_score is not None:
        query = query.filter(Evaluation.relevance_score >= min_score)
    
    if max_score is not None:
        query = query.filter(Evaluation.relevance_score <= max_score)
    
    evaluations = query.offset(skip).limit(limit).all()
    return evaluations


@router.get("/{evaluation_id}", response_model=EvaluationResponse)
def get_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get a specific evaluation by ID"""
    evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluation not found"
        )
    
    return evaluation


@router.get("/job/{job_id}/top-resumes", response_model=List[EvaluationResponse])
def get_top_resumes_for_job(
    job_id: int,
    limit: int = Query(10, ge=1, le=100),
    min_score: float = Query(60.0, ge=0, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get top resumes for a specific job based on relevance score"""
    evaluations = db.query(Evaluation).filter(
        Evaluation.job_description_id == job_id,
        Evaluation.relevance_score >= min_score
    ).order_by(Evaluation.relevance_score.desc()).limit(limit).all()
    
    return evaluations


@router.get("/resume/{resume_id}/evaluations", response_model=List[EvaluationResponse])
def get_resume_evaluations(
    resume_id: int,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Get all evaluations for a specific resume"""
    evaluations = db.query(Evaluation).filter(
        Evaluation.resume_id == resume_id
    ).order_by(Evaluation.created_at.desc()).limit(limit).all()
    
    return evaluations


@router.delete("/{evaluation_id}")
def delete_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user)
):
    """Delete an evaluation"""
    evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
    
    if not evaluation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluation not found"
        )
    
    db.delete(evaluation)
    db.commit()
    
    return {"message": "Evaluation deleted successfully"}

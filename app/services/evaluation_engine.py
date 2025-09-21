from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import time

from .resume_parser import ResumeParser
from .job_parser import JobDescriptionParser
from .hard_matcher import HardMatcher
from .semantic_matcher import SemanticMatcher

logger = logging.getLogger(__name__)


class EvaluationEngine:
    def __init__(self):
        """Initialize the evaluation engine with all components"""
        self.resume_parser = ResumeParser()
        self.job_parser = JobDescriptionParser()
        self.hard_matcher = HardMatcher()
        self.semantic_matcher = SemanticMatcher()
    
    def evaluate_resume_against_job(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Main method to evaluate resume against job description"""
        start_time = time.time()
        
        try:
            # Parse resume if not already parsed
            if "parsed_data" not in resume_data:
                resume_parsed = self.resume_parser.parse_resume(
                    resume_data["file_path"], 
                    resume_data["file_type"]
                )
                resume_data.update(resume_parsed)
            
            # Parse job description if not already parsed
            if "parsed_data" not in job_data:
                job_parsed = self.job_parser.parse_job_description(job_data["raw_text"])
                job_data.update(job_parsed)
            
            # Calculate hard match score
            hard_match_result = self.hard_matcher.calculate_hard_match_score(resume_data, job_data)
            
            # Calculate semantic match score
            semantic_match_result = self.semantic_matcher.calculate_semantic_similarity(resume_data, job_data)
            
            # Calculate hybrid score
            hybrid_score = self._calculate_hybrid_score(hard_match_result, semantic_match_result)
            
            # Determine verdict
            verdict = self._determine_verdict(hybrid_score)
            
            # Generate feedback
            feedback = self._generate_feedback(hard_match_result, semantic_match_result, resume_data, job_data)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Prepare evaluation result
            evaluation_result = {
                "relevance_score": hybrid_score,
                "verdict": verdict,
                "hard_match": hard_match_result,
                "semantic_match": semantic_match_result,
                "missing_elements": self._extract_missing_elements(hard_match_result, job_data),
                "matched_elements": self._extract_matched_elements(hard_match_result, resume_data),
                "feedback": feedback,
                "processing_time": round(processing_time, 2),
                "evaluation_timestamp": datetime.utcnow().isoformat(),
                "analysis_details": {
                    "resume_parsed": True,
                    "job_parsed": True,
                    "hard_match_available": "error" not in hard_match_result,
                    "semantic_match_available": "error" not in semantic_match_result
                }
            }
            
            return evaluation_result
            
        except Exception as e:
            logger.error(f"Error in evaluation engine: {e}")
            return {
                "relevance_score": 0,
                "verdict": "Low",
                "error": str(e),
                "processing_time": time.time() - start_time,
                "evaluation_timestamp": datetime.utcnow().isoformat()
            }
    
    def _calculate_hybrid_score(self, hard_match: Dict[str, Any], semantic_match: Dict[str, Any]) -> float:
        """Calculate hybrid score combining hard and semantic matches"""
        try:
            # Get individual scores
            hard_score = hard_match.get("total_score", 0)
            semantic_score = semantic_match.get("overall_score", 0)
            
            # Weighted combination (60% hard match, 40% semantic match)
            weights = {
                "hard_match": 0.6,
                "semantic_match": 0.4
            }
            
            # Calculate weighted score
            hybrid_score = (hard_score * weights["hard_match"] + 
                           semantic_score * weights["semantic_match"])
            
            # Ensure score is between 0 and 100
            hybrid_score = max(0, min(100, hybrid_score))
            
            return round(hybrid_score, 2)
            
        except Exception as e:
            logger.error(f"Error calculating hybrid score: {e}")
            return 0.0
    
    def _determine_verdict(self, score: float) -> str:
        """Determine verdict based on score"""
        if score >= 80:
            return "High"
        elif score >= 60:
            return "Medium"
        else:
            return "Low"
    
    def _extract_missing_elements(self, hard_match: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract missing elements from hard match results"""
        missing = {
            "skills": [],
            "certifications": [],
            "projects": [],
            "education": []
        }
        
        # Missing skills
        if "must_have_skills" in hard_match:
            missing["skills"] = hard_match["must_have_skills"].get("missing", [])
        
        # Missing education (if education match failed)
        if "education_match" in hard_match:
            edu_match = hard_match["education_match"]
            if not edu_match.get("matched", False):
                missing["education"] = job_data.get("qualifications", [])
        
        # Missing experience (if experience match failed)
        if "experience_match" in hard_match:
            exp_match = hard_match["experience_match"]
            if not exp_match.get("matched", False):
                missing["experience"] = [job_data.get("experience_required", "")]
        
        return missing
    
    def _extract_matched_elements(self, hard_match: Dict[str, Any], resume_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract matched elements from hard match results"""
        matched = {
            "skills": [],
            "education": [],
            "experience": []
        }
        
        # Matched skills
        if "must_have_skills" in hard_match:
            matched["skills"] = hard_match["must_have_skills"].get("matched", [])
        
        # Matched education
        if "education_match" in hard_match:
            edu_match = hard_match["education_match"]
            if edu_match.get("matched", False):
                matched["education"] = resume_data.get("sections", {}).get("education", [])
        
        # Matched experience
        if "experience_match" in hard_match:
            exp_match = hard_match["experience_match"]
            if exp_match.get("matched", False):
                matched["experience"] = resume_data.get("sections", {}).get("experience", [])
        
        return matched
    
    def _generate_feedback(self, hard_match: Dict[str, Any], semantic_match: Dict[str, Any], 
                          resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized feedback for the student"""
        feedback = {
            "strengths": [],
            "weaknesses": [],
            "suggestions": [],
            "overall_feedback": ""
        }
        
        # Analyze strengths
        strengths = self._analyze_strengths(hard_match, semantic_match)
        feedback["strengths"] = strengths
        
        # Analyze weaknesses
        weaknesses = self._analyze_weaknesses(hard_match, semantic_match, job_data)
        feedback["weaknesses"] = weaknesses
        
        # Generate suggestions
        suggestions = self._generate_suggestions(hard_match, semantic_match, job_data)
        feedback["suggestions"] = suggestions
        
        # Generate overall feedback
        overall_feedback = self._generate_overall_feedback(feedback, hard_match, semantic_match)
        feedback["overall_feedback"] = overall_feedback
        
        return feedback
    
    def _analyze_strengths(self, hard_match: Dict[str, Any], semantic_match: Dict[str, Any]) -> List[str]:
        """Analyze strengths from match results"""
        strengths = []
        
        # Hard match strengths
        if hard_match.get("total_score", 0) > 70:
            strengths.append("Strong technical skills match with job requirements")
        
        if hard_match.get("must_have_skills", {}).get("score", 0) > 80:
            strengths.append("Excellent match with must-have skills")
        
        if hard_match.get("education_match", {}).get("matched", False):
            strengths.append("Education qualifications meet job requirements")
        
        if hard_match.get("experience_match", {}).get("matched", False):
            strengths.append("Sufficient work experience for the role")
        
        # Semantic match strengths
        if semantic_match.get("overall_score", 0) > 70:
            strengths.append("Strong semantic alignment with job description")
        
        return strengths
    
    def _analyze_weaknesses(self, hard_match: Dict[str, Any], semantic_match: Dict[str, Any], 
                           job_data: Dict[str, Any]) -> List[str]:
        """Analyze weaknesses from match results"""
        weaknesses = []
        
        # Hard match weaknesses
        if hard_match.get("total_score", 0) < 50:
            weaknesses.append("Low overall match with job requirements")
        
        if hard_match.get("must_have_skills", {}).get("score", 0) < 50:
            missing_skills = hard_match.get("must_have_skills", {}).get("missing", [])
            if missing_skills:
                weaknesses.append(f"Missing key skills: {', '.join(missing_skills[:5])}")
        
        if not hard_match.get("education_match", {}).get("matched", False):
            weaknesses.append("Education qualifications don't meet job requirements")
        
        if not hard_match.get("experience_match", {}).get("matched", False):
            weaknesses.append("Insufficient work experience for the role")
        
        # Semantic match weaknesses
        if semantic_match.get("overall_score", 0) < 50:
            weaknesses.append("Low semantic alignment with job description")
        
        return weaknesses
    
    def _generate_suggestions(self, hard_match: Dict[str, Any], semantic_match: Dict[str, Any], 
                             job_data: Dict[str, Any]) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        # Skill-based suggestions
        missing_skills = hard_match.get("must_have_skills", {}).get("missing", [])
        if missing_skills:
            suggestions.append(f"Learn and gain experience with: {', '.join(missing_skills[:3])}")
        
        # Education suggestions
        if not hard_match.get("education_match", {}).get("matched", False):
            qualifications = job_data.get("qualifications", [])
            if qualifications:
                suggestions.append(f"Consider pursuing: {qualifications[0]}")
        
        # Experience suggestions
        if not hard_match.get("experience_match", {}).get("matched", False):
            suggestions.append("Gain more relevant work experience through internships or projects")
        
        # Project suggestions
        suggestions.append("Work on projects that demonstrate the required skills")
        suggestions.append("Update your resume to highlight relevant achievements")
        suggestions.append("Consider getting relevant certifications")
        
        return suggestions
    
    def _generate_overall_feedback(self, feedback: Dict[str, Any], hard_match: Dict[str, Any], 
                                  semantic_match: Dict[str, Any]) -> str:
        """Generate overall feedback message"""
        score = (hard_match.get("total_score", 0) + semantic_match.get("overall_score", 0)) / 2
        
        if score >= 80:
            return "Excellent match! Your profile strongly aligns with the job requirements. You have a high chance of being shortlisted."
        elif score >= 60:
            return "Good match with room for improvement. Focus on the suggested areas to increase your chances of selection."
        elif score >= 40:
            return "Moderate match. Consider working on the identified gaps to better align with the job requirements."
        else:
            return "Low match. Significant improvements needed in skills, experience, or education to meet job requirements."
    
    def batch_evaluate(self, resumes: List[Dict[str, Any]], job_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluate multiple resumes against a job description"""
        results = []
        
        for resume in resumes:
            try:
                evaluation = self.evaluate_resume_against_job(resume, job_data)
                results.append({
                    "resume_id": resume.get("id"),
                    "evaluation": evaluation
                })
            except Exception as e:
                logger.error(f"Error evaluating resume {resume.get('id')}: {e}")
                results.append({
                    "resume_id": resume.get("id"),
                    "evaluation": {"error": str(e), "relevance_score": 0, "verdict": "Low"}
                })
        
        return results

import re
from typing import Dict, List, Tuple, Any
from difflib import SequenceMatcher
import logging

logger = logging.getLogger(__name__)


class HardMatcher:
    def __init__(self):
        self.skill_synonyms = {
            "python": ["python", "py", "python3", "python 3"],
            "javascript": ["javascript", "js", "ecmascript"],
            "java": ["java", "jvm", "jdk"],
            "react": ["react", "reactjs", "react.js"],
            "angular": ["angular", "angularjs", "angular.js"],
            "vue": ["vue", "vuejs", "vue.js"],
            "node": ["node", "nodejs", "node.js"],
            "sql": ["sql", "mysql", "postgresql", "postgres", "oracle", "sqlite"],
            "mongodb": ["mongodb", "mongo", "nosql"],
            "aws": ["aws", "amazon web services", "amazon aws"],
            "docker": ["docker", "containerization", "containers"],
            "kubernetes": ["kubernetes", "k8s", "kube"],
            "git": ["git", "github", "gitlab", "bitbucket"],
            "linux": ["linux", "unix", "ubuntu", "centos", "debian"],
            "windows": ["windows", "win", "microsoft windows"],
            "macos": ["macos", "mac", "apple", "osx"]
        }
    
    def calculate_hard_match_score(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate hard match score between resume and job description"""
        try:
            # Extract skills from both resume and job
            resume_skills = self._extract_resume_skills(resume_data)
            job_must_have = job_data.get("must_have_skills", [])
            job_good_to_have = job_data.get("good_to_have_skills", [])
            
            # Calculate skill matches
            must_have_matches = self._match_skills(resume_skills, job_must_have)
            good_to_have_matches = self._match_skills(resume_skills, job_good_to_have)
            
            # Calculate education matches
            education_match = self._match_education(resume_data, job_data)
            
            # Calculate experience match
            experience_match = self._match_experience(resume_data, job_data)
            
            # Calculate keyword matches
            keyword_match = self._match_keywords(resume_data, job_data)
            
            # Calculate overall hard match score
            total_score = self._calculate_overall_score(
                must_have_matches, good_to_have_matches, 
                education_match, experience_match, keyword_match
            )
            
            return {
                "total_score": total_score,
                "must_have_skills": {
                    "matched": must_have_matches["matched"],
                    "missing": must_have_matches["missing"],
                    "score": must_have_matches["score"]
                },
                "good_to_have_skills": {
                    "matched": good_to_have_matches["matched"],
                    "missing": good_to_have_matches["missing"],
                    "score": good_to_have_matches["score"]
                },
                "education_match": education_match,
                "experience_match": experience_match,
                "keyword_match": keyword_match
            }
            
        except Exception as e:
            logger.error(f"Error calculating hard match score: {e}")
            return {"total_score": 0, "error": str(e)}
    
    def _extract_resume_skills(self, resume_data: Dict[str, Any]) -> List[str]:
        """Extract skills from resume data"""
        skills = []
        
        # Get skills from parsed sections
        sections = resume_data.get("sections", {})
        if "skills" in sections:
            skills.extend(sections["skills"])
        
        # Also extract skills from raw text using keyword matching
        raw_text = resume_data.get("raw_text", "").lower()
        for skill, synonyms in self.skill_synonyms.items():
            for synonym in synonyms:
                if synonym in raw_text:
                    skills.append(skill.title())
        
        # Remove duplicates and clean
        skills = list(set([skill.strip() for skill in skills if skill.strip()]))
        return skills
    
    def _match_skills(self, resume_skills: List[str], job_skills: List[str]) -> Dict[str, Any]:
        """Match resume skills with job requirements"""
        if not job_skills:
            return {"matched": [], "missing": [], "score": 100}
        
        matched = []
        missing = []
        
        for job_skill in job_skills:
            job_skill_lower = job_skill.lower().strip()
            is_matched = False
            
            for resume_skill in resume_skills:
                resume_skill_lower = resume_skill.lower().strip()
                
                # Exact match
                if resume_skill_lower == job_skill_lower:
                    matched.append(job_skill)
                    is_matched = True
                    break
                
                # Synonym match
                if self._is_synonym_match(resume_skill_lower, job_skill_lower):
                    matched.append(job_skill)
                    is_matched = True
                    break
                
                # Fuzzy match
                if self._is_fuzzy_match(resume_skill_lower, job_skill_lower):
                    matched.append(job_skill)
                    is_matched = True
                    break
            
            if not is_matched:
                missing.append(job_skill)
        
        # Calculate score
        score = (len(matched) / len(job_skills)) * 100 if job_skills else 100
        
        return {
            "matched": matched,
            "missing": missing,
            "score": round(score, 2)
        }
    
    def _is_synonym_match(self, skill1: str, skill2: str) -> bool:
        """Check if two skills are synonyms"""
        for skill, synonyms in self.skill_synonyms.items():
            if skill1 in synonyms and skill2 in synonyms:
                return True
            if skill1 == skill and skill2 in synonyms:
                return True
            if skill2 == skill and skill1 in synonyms:
                return True
        return False
    
    def _is_fuzzy_match(self, skill1: str, skill2: str) -> bool:
        """Check if two skills are fuzzy matches"""
        # Calculate similarity ratio
        similarity = SequenceMatcher(None, skill1, skill2).ratio()
        
        # Consider it a match if similarity is above 0.8
        return similarity >= 0.8
    
    def _match_education(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Match education requirements"""
        resume_education = resume_data.get("sections", {}).get("education", [])
        job_qualifications = job_data.get("qualifications", [])
        
        if not job_qualifications:
            return {"matched": True, "score": 100, "details": "No education requirements specified"}
        
        # Extract degree levels from resume
        resume_degrees = []
        for edu in resume_education:
            if isinstance(edu, dict) and "degree" in edu:
                resume_degrees.append(edu["degree"].lower())
            elif isinstance(edu, str):
                resume_degrees.append(edu.lower())
        
        # Check for degree matches
        matched_degrees = []
        for qualification in job_qualifications:
            qual_lower = qualification.lower()
            for degree in resume_degrees:
                if any(keyword in degree for keyword in ["bachelor", "master", "phd", "diploma", "certificate"]):
                    if any(keyword in qual_lower for keyword in ["bachelor", "master", "phd", "diploma", "certificate"]):
                        matched_degrees.append(qualification)
                        break
        
        score = (len(matched_degrees) / len(job_qualifications)) * 100 if job_qualifications else 100
        
        return {
            "matched": len(matched_degrees) > 0,
            "score": round(score, 2),
            "details": f"Matched {len(matched_degrees)} out of {len(job_qualifications)} qualifications"
        }
    
    def _match_experience(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Match experience requirements"""
        resume_experience = resume_data.get("sections", {}).get("experience", [])
        job_experience_req = job_data.get("experience_required", "")
        
        if not job_experience_req:
            return {"matched": True, "score": 100, "details": "No experience requirements specified"}
        
        # Extract years from job requirements
        years_match = re.search(r'(\d+)\s*years?', job_experience_req.lower())
        if not years_match:
            return {"matched": True, "score": 100, "details": "No specific years requirement found"}
        
        required_years = int(years_match.group(1))
        
        # Calculate experience from resume
        resume_years = self._calculate_resume_experience(resume_experience)
        
        # Calculate score based on experience match
        if resume_years >= required_years:
            score = 100
        elif resume_years >= required_years * 0.7:  # 70% of required experience
            score = 80
        elif resume_years >= required_years * 0.5:  # 50% of required experience
            score = 60
        else:
            score = 30
        
        return {
            "matched": resume_years >= required_years * 0.5,
            "score": score,
            "details": f"Resume has {resume_years} years, job requires {required_years} years"
        }
    
    def _calculate_resume_experience(self, experience_list: List[Dict[str, str]]) -> int:
        """Calculate total years of experience from resume"""
        total_years = 0
        
        for exp in experience_list:
            if isinstance(exp, dict) and "duration" in exp:
                duration = exp["duration"]
                # Extract years from duration string
                years_match = re.search(r'(\d+)\s*years?', duration.lower())
                if years_match:
                    total_years += int(years_match.group(1))
                else:
                    # If no years found, assume 1 year per experience
                    total_years += 1
        
        return total_years
    
    def _match_keywords(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Match keywords between resume and job description"""
        resume_text = resume_data.get("raw_text", "").lower()
        job_text = job_data.get("raw_text", "").lower()
        
        # Extract important keywords from job description
        job_keywords = self._extract_keywords(job_text)
        
        # Count matches in resume
        matched_keywords = []
        for keyword in job_keywords:
            if keyword in resume_text:
                matched_keywords.append(keyword)
        
        score = (len(matched_keywords) / len(job_keywords)) * 100 if job_keywords else 100
        
        return {
            "matched_keywords": matched_keywords,
            "total_keywords": len(job_keywords),
            "score": round(score, 2)
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Remove common stop words
        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by",
            "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "do", "does", "did",
            "will", "would", "could", "should", "may", "might", "must", "can", "this", "that", "these", "those"
        }
        
        # Extract words (alphanumeric only)
        words = re.findall(r'\b[a-zA-Z]+\b', text)
        
        # Filter out stop words and short words
        keywords = [word.lower() for word in words if word.lower() not in stop_words and len(word) > 3]
        
        # Count frequency and return most common
        word_freq = {}
        for word in keywords:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top 20 most frequent keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:20]]
    
    def _calculate_overall_score(self, must_have: Dict, good_to_have: Dict, 
                               education: Dict, experience: Dict, keywords: Dict) -> float:
        """Calculate overall hard match score"""
        # Weighted scoring
        weights = {
            "must_have_skills": 0.4,  # 40% weight
            "good_to_have_skills": 0.2,  # 20% weight
            "education": 0.15,  # 15% weight
            "experience": 0.15,  # 15% weight
            "keywords": 0.1  # 10% weight
        }
        
        total_score = (
            must_have["score"] * weights["must_have_skills"] +
            good_to_have["score"] * weights["good_to_have_skills"] +
            education["score"] * weights["education"] +
            experience["score"] * weights["experience"] +
            keywords["score"] * weights["keywords"]
        )
        
        return round(total_score, 2)

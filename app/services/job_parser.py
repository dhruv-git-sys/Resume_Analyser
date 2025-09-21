import re
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class JobDescriptionParser:
    def __init__(self):
        self.skill_keywords = {
            "programming": ["python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "php", "ruby", "swift", "kotlin"],
            "web": ["html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring", "laravel"],
            "database": ["sql", "mysql", "postgresql", "mongodb", "redis", "oracle", "sqlite", "cassandra"],
            "cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins", "ci/cd"],
            "data": ["pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "spark", "hadoop", "kafka"],
            "mobile": ["android", "ios", "react native", "flutter", "xamarin"],
            "devops": ["git", "docker", "kubernetes", "jenkins", "ansible", "terraform", "prometheus", "grafana"]
        }
    
    def parse_job_description(self, text: str) -> Dict[str, Any]:
        """Parse job description and extract structured information"""
        try:
            # Clean text
            cleaned_text = self._clean_text(text)
            
            # Extract basic information
            basic_info = self._extract_basic_info(cleaned_text)
            
            # Extract skills
            skills = self._extract_skills(cleaned_text)
            
            # Extract qualifications
            qualifications = self._extract_qualifications(cleaned_text)
            
            # Extract experience requirements
            experience_required = self._extract_experience_requirements(cleaned_text)
            
            # Extract responsibilities
            responsibilities = self._extract_responsibilities(cleaned_text)
            
            # Extract benefits
            benefits = self._extract_benefits(cleaned_text)
            
            # Extract job type
            job_type = self._extract_job_type(cleaned_text)
            
            return {
                "raw_text": text,
                "cleaned_text": cleaned_text,
                "basic_info": basic_info,
                "must_have_skills": skills["must_have"],
                "good_to_have_skills": skills["good_to_have"],
                "qualifications": qualifications,
                "experience_required": experience_required,
                "responsibilities": responsibilities,
                "benefits": benefits,
                "job_type": job_type,
                "parsed_data": {
                    "title": basic_info.get("title", ""),
                    "company": basic_info.get("company", ""),
                    "location": basic_info.get("location", ""),
                    "description": basic_info.get("description", "")
                }
            }
            
        except Exception as e:
            logger.error(f"Error parsing job description: {e}")
            raise
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize job description text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s@.-]', ' ', text)
        
        return text.strip()
    
    def _extract_basic_info(self, text: str) -> Dict[str, str]:
        """Extract basic job information"""
        info = {
            "title": "",
            "company": "",
            "location": "",
            "description": ""
        }
        
        lines = text.split('\n')
        
        # Extract title (usually first line or first few words)
        if lines:
            first_line = lines[0].strip()
            if len(first_line.split()) <= 6:  # Reasonable title length
                info["title"] = first_line
        
        # Extract company name (look for patterns)
        company_patterns = [
            r'at\s+([A-Z][a-zA-Z\s&]+)',
            r'company:\s*([A-Z][a-zA-Z\s&]+)',
            r'([A-Z][a-zA-Z\s&]+)\s+is\s+hiring'
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info["company"] = match.group(1).strip()
                break
        
        # Extract location
        location_patterns = [
            r'location:\s*([A-Za-z\s,]+)',
            r'based\s+in\s+([A-Za-z\s,]+)',
            r'([A-Za-z\s,]+)\s+location'
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info["location"] = match.group(1).strip()
                break
        
        # Extract description (first paragraph or section)
        desc_section = self._extract_section_after_keyword(text, "description")
        if desc_section:
            info["description"] = desc_section[:500]  # Limit description length
        
        return info
    
    def _extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills and categorize them as must-have or good-to-have"""
        must_have_skills = []
        good_to_have_skills = []
        
        # Look for explicit skill sections
        skills_section = self._extract_section_after_keyword(text, "skills")
        if not skills_section:
            skills_section = self._extract_section_after_keyword(text, "requirements")
        
        if skills_section:
            # Extract skills from the section
            skills = self._parse_skills_from_text(skills_section)
            
            # Categorize based on keywords
            for skill in skills:
                if any(keyword in skill.lower() for keyword in ["required", "must", "essential", "mandatory"]):
                    must_have_skills.append(skill)
                elif any(keyword in skill.lower() for keyword in ["preferred", "nice to have", "bonus", "plus"]):
                    good_to_have_skills.append(skill)
                else:
                    # Default to must-have if not specified
                    must_have_skills.append(skill)
        
        # Also extract skills from the entire text
        all_skills = self._extract_skills_from_entire_text(text)
        
        # Merge and deduplicate
        must_have_skills.extend(all_skills)
        must_have_skills = list(set(must_have_skills))
        
        return {
            "must_have": must_have_skills,
            "good_to_have": good_to_have_skills
        }
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from a specific text section"""
        skills = []
        
        # Split by common delimiters
        skill_lines = re.split(r'[,\n•\-\*]', text)
        
        for line in skill_lines:
            line = line.strip()
            if line and len(line) > 1:
                # Clean up the skill
                skill = re.sub(r'[^\w\s#+.-]', '', line).strip()
                if skill and len(skill) > 1:
                    skills.append(skill)
        
        return skills
    
    def _extract_skills_from_entire_text(self, text: str) -> List[str]:
        """Extract skills from entire job description using keyword matching"""
        found_skills = []
        text_lower = text.lower()
        
        for category, skills in self.skill_keywords.items():
            for skill in skills:
                if skill in text_lower:
                    found_skills.append(skill.title())
        
        return found_skills
    
    def _extract_qualifications(self, text: str) -> List[str]:
        """Extract education and qualification requirements"""
        qualifications = []
        
        # Look for education section
        education_section = self._extract_section_after_keyword(text, "education")
        if not education_section:
            education_section = self._extract_section_after_keyword(text, "qualifications")
        
        if education_section:
            # Extract degree patterns
            degree_patterns = [
                r'(Bachelor|Master|PhD|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|B\.?Tech|M\.?Tech)',
                r'(Diploma|Certificate|Associate)',
                r'(High School|Secondary School)'
            ]
            
            for pattern in degree_patterns:
                matches = re.findall(pattern, education_section, re.IGNORECASE)
                qualifications.extend(matches)
        
        # Also look for degree requirements in the entire text
        degree_keywords = ["degree", "bachelor", "master", "phd", "diploma", "certificate"]
        for keyword in degree_keywords:
            if keyword in text.lower():
                # Extract the sentence containing the keyword
                sentences = re.split(r'[.!?]', text)
                for sentence in sentences:
                    if keyword in sentence.lower():
                        qualifications.append(sentence.strip())
        
        return list(set(qualifications))
    
    def _extract_experience_requirements(self, text: str) -> str:
        """Extract experience level requirements"""
        experience_patterns = [
            r'(\d+)\s*[-+]?\s*years?\s*of\s*experience',
            r'(\d+)\s*[-+]?\s*years?\s*in\s*[a-zA-Z\s]+',
            r'(\d+)\s*[-+]?\s*years?\s*relevant\s*experience',
            r'entry\s*level',
            r'junior\s*level',
            r'senior\s*level',
            r'mid\s*level'
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return ""
    
    def _extract_responsibilities(self, text: str) -> List[str]:
        """Extract job responsibilities"""
        responsibilities = []
        
        # Look for responsibilities section
        resp_section = self._extract_section_after_keyword(text, "responsibilities")
        if not resp_section:
            resp_section = self._extract_section_after_keyword(text, "duties")
        
        if resp_section:
            # Split by bullet points or line breaks
            resp_lines = re.split(r'[,\n•\-\*]', resp_section)
            
            for line in resp_lines:
                line = line.strip()
                if line and len(line) > 10:  # Skip very short lines
                    responsibilities.append(line)
        
        return responsibilities
    
    def _extract_benefits(self, text: str) -> List[str]:
        """Extract job benefits"""
        benefits = []
        
        # Look for benefits section
        benefits_section = self._extract_section_after_keyword(text, "benefits")
        if not benefits_section:
            benefits_section = self._extract_section_after_keyword(text, "perks")
        
        if benefits_section:
            # Split by bullet points or line breaks
            benefit_lines = re.split(r'[,\n•\-\*]', benefits_section)
            
            for line in benefit_lines:
                line = line.strip()
                if line and len(line) > 5:
                    benefits.append(line)
        
        return benefits
    
    def _extract_job_type(self, text: str) -> str:
        """Extract job type (full-time, part-time, contract, etc.)"""
        job_types = ["full-time", "part-time", "contract", "internship", "freelance", "remote", "hybrid"]
        
        text_lower = text.lower()
        for job_type in job_types:
            if job_type in text_lower:
                return job_type.title()
        
        return "Full-time"  # Default
    
    def _extract_section_after_keyword(self, text: str, keyword: str) -> str:
        """Extract text after a specific keyword"""
        pattern = rf"{re.escape(keyword)}[:\s]*(.*?)(?=\n\s*[A-Z][a-z]+:|$)"
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        return match.group(1).strip() if match else ""

import os
import re
import fitz  # PyMuPDF
import pdfplumber
from docx import Document
import docx2txt
from typing import Dict, List, Optional, Any
import spacy
from spacy.matcher import Matcher
import logging

logger = logging.getLogger(__name__)


class ResumeParser:
    def __init__(self):
        # Load spaCy model for NLP processing
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Initialize matcher for pattern matching
        if self.nlp:
            self.matcher = Matcher(self.nlp.vocab)
            self._add_patterns()
    
    def _add_patterns(self):
        """Add patterns for extracting resume sections"""
        if not self.nlp:
            return
            
        # Email pattern
        email_pattern = [{"TEXT": {"REGEX": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"}}]
        self.matcher.add("EMAIL", [email_pattern])
        
        # Phone pattern
        phone_pattern = [{"TEXT": {"REGEX": r"(\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}"}}]
        self.matcher.add("PHONE", [phone_pattern])
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF using PyMuPDF and pdfplumber"""
        text = ""
        
        # Try PyMuPDF first
        try:
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        except Exception as e:
            logger.warning(f"PyMuPDF failed: {e}")
        
        # If PyMuPDF fails or text is empty, try pdfplumber
        if not text.strip():
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
            except Exception as e:
                logger.error(f"pdfplumber failed: {e}")
        
        return text.strip()
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        text = ""
        
        # Try python-docx first
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            logger.warning(f"python-docx failed: {e}")
        
        # If python-docx fails, try docx2txt
        if not text.strip():
            try:
                text = docx2txt.process(file_path)
            except Exception as e:
                logger.error(f"docx2txt failed: {e}")
        
        return text.strip()
    
    def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text from file based on type"""
        if file_type.lower() == "pdf":
            return self.extract_text_from_pdf(file_path)
        elif file_type.lower() in ["docx", "doc"]:
            return self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s@.-]', ' ', text)
        
        # Remove page numbers and headers/footers
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        
        return text.strip()
    
    def extract_contact_info(self, text: str) -> Dict[str, Optional[str]]:
        """Extract contact information from resume text"""
        contact_info = {
            "email": None,
            "phone": None,
            "name": None
        }
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact_info["email"] = email_match.group()
        
        # Extract phone
        phone_pattern = r'(\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact_info["phone"] = phone_match.group()
        
        # Extract name (usually the first line or first few words)
        lines = text.split('\n')
        if lines:
            # Look for name in first few lines
            for line in lines[:5]:
                line = line.strip()
                if len(line.split()) >= 2 and len(line.split()) <= 4:
                    # Check if it looks like a name (contains letters, not just numbers/symbols)
                    if re.match(r'^[A-Za-z\s]+$', line):
                        contact_info["name"] = line
                        break
        
        return contact_info
    
    def extract_sections(self, text: str) -> Dict[str, List[str]]:
        """Extract different sections from resume text"""
        sections = {
            "skills": [],
            "education": [],
            "experience": [],
            "projects": [],
            "certifications": []
        }
        
        # Convert to lowercase for pattern matching
        text_lower = text.lower()
        
        # Extract skills section
        skills_keywords = ["skills", "technical skills", "core competencies", "technologies"]
        for keyword in skills_keywords:
            if keyword in text_lower:
                skills_section = self._extract_section_after_keyword(text, keyword)
                if skills_section:
                    sections["skills"] = self._parse_skills(skills_section)
                    break
        
        # Extract education section
        education_keywords = ["education", "academic", "qualifications", "degree"]
        for keyword in education_keywords:
            if keyword in text_lower:
                education_section = self._extract_section_after_keyword(text, keyword)
                if education_section:
                    sections["education"] = self._parse_education(education_section)
                    break
        
        # Extract experience section
        experience_keywords = ["experience", "work experience", "employment", "career"]
        for keyword in experience_keywords:
            if keyword in text_lower:
                experience_section = self._extract_section_after_keyword(text, keyword)
                if experience_section:
                    sections["experience"] = self._parse_experience(experience_section)
                    break
        
        # Extract projects section
        projects_keywords = ["projects", "project experience", "portfolio"]
        for keyword in projects_keywords:
            if keyword in text_lower:
                projects_section = self._extract_section_after_keyword(text, keyword)
                if projects_section:
                    sections["projects"] = self._parse_projects(projects_section)
                    break
        
        # Extract certifications section
        cert_keywords = ["certifications", "certificates", "certifications and licenses"]
        for keyword in cert_keywords:
            if keyword in text_lower:
                cert_section = self._extract_section_after_keyword(text, keyword)
                if cert_section:
                    sections["certifications"] = self._parse_certifications(cert_section)
                    break
        
        return sections
    
    def _extract_section_after_keyword(self, text: str, keyword: str) -> str:
        """Extract text after a specific keyword"""
        pattern = rf"{re.escape(keyword)}[:\s]*(.*?)(?=\n\s*[A-Z][a-z]+:|$)"
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        return match.group(1).strip() if match else ""
    
    def _parse_skills(self, skills_text: str) -> List[str]:
        """Parse skills from skills section text"""
        skills = []
        
        # Split by common delimiters
        skill_lines = re.split(r'[,\n•\-\*]', skills_text)
        
        for line in skill_lines:
            line = line.strip()
            if line and len(line) > 1:
                # Clean up the skill
                skill = re.sub(r'[^\w\s#+.-]', '', line).strip()
                if skill:
                    skills.append(skill)
        
        return list(set(skills))  # Remove duplicates
    
    def _parse_education(self, education_text: str) -> List[Dict[str, str]]:
        """Parse education information"""
        education = []
        lines = education_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 5:  # Skip very short lines
                # Look for degree patterns
                degree_patterns = [
                    r'(Bachelor|Master|PhD|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|B\.?Tech|M\.?Tech)',
                    r'(Diploma|Certificate|Associate)',
                    r'(High School|Secondary School)'
                ]
                
                for pattern in degree_patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        education.append({
                            "degree": line,
                            "institution": "",
                            "year": ""
                        })
                        break
        
        return education
    
    def _parse_experience(self, experience_text: str) -> List[Dict[str, str]]:
        """Parse work experience information"""
        experience = []
        lines = experience_text.split('\n')
        
        current_job = {}
        for line in lines:
            line = line.strip()
            if line:
                # Look for job title patterns
                if any(keyword in line.lower() for keyword in ['developer', 'engineer', 'analyst', 'manager', 'consultant', 'intern']):
                    if current_job:
                        experience.append(current_job)
                    current_job = {"title": line, "company": "", "duration": ""}
                elif current_job and not current_job.get("company"):
                    current_job["company"] = line
                elif current_job and not current_job.get("duration"):
                    # Look for date patterns
                    if re.search(r'\d{4}', line):
                        current_job["duration"] = line
        
        if current_job:
            experience.append(current_job)
        
        return experience
    
    def _parse_projects(self, projects_text: str) -> List[Dict[str, str]]:
        """Parse project information"""
        projects = []
        lines = projects_text.split('\n')
        
        current_project = {}
        for line in lines:
            line = line.strip()
            if line:
                if not current_project.get("title"):
                    current_project["title"] = line
                elif not current_project.get("description"):
                    current_project["description"] = line
                else:
                    if current_project:
                        projects.append(current_project)
                    current_project = {"title": line, "description": ""}
        
        if current_project:
            projects.append(current_project)
        
        return projects
    
    def _parse_certifications(self, cert_text: str) -> List[str]:
        """Parse certifications"""
        certifications = []
        lines = cert_text.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 3:
                certifications.append(line)
        
        return certifications
    
    def parse_resume(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Main method to parse resume and extract all information"""
        try:
            # Extract raw text
            raw_text = self.extract_text(file_path, file_type)
            cleaned_text = self.clean_text(raw_text)
            
            # Extract contact information
            contact_info = self.extract_contact_info(cleaned_text)
            
            # Extract sections
            sections = self.extract_sections(cleaned_text)
            
            # Combine all information
            parsed_data = {
                "raw_text": raw_text,
                "cleaned_text": cleaned_text,
                "contact_info": contact_info,
                "sections": sections,
                "file_info": {
                    "file_path": file_path,
                    "file_type": file_type
                }
            }
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Error parsing resume {file_path}: {e}")
            raise

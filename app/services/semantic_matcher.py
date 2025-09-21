import numpy as np
from typing import Dict, List, Any, Optional
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import logging
import os
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class SemanticMatcher:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize semantic matcher with sentence transformer model"""
        try:
            self.model = SentenceTransformer(model_name)
            self.model_name = model_name
        except Exception as e:
            logger.error(f"Failed to load sentence transformer model: {e}")
            self.model = None
        
        # Initialize ChromaDB for vector storage
        try:
            self.chroma_client = chromadb.Client(Settings(
                persist_directory="./chroma_db",
                anonymized_telemetry=False
            ))
            self.collection = self.chroma_client.get_or_create_collection(
                name="resume_job_embeddings"
            )
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            self.chroma_client = None
            self.collection = None
    
    def calculate_semantic_similarity(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate semantic similarity between resume and job description"""
        try:
            if not self.model:
                return {"error": "Model not available", "score": 0}
            
            # Extract text sections for comparison
            resume_sections = self._extract_resume_sections(resume_data)
            job_sections = self._extract_job_sections(job_data)
            
            # Calculate similarities for different sections
            similarities = {}
            
            # Overall similarity
            overall_similarity = self._calculate_text_similarity(
                resume_data.get("raw_text", ""), 
                job_data.get("raw_text", "")
            )
            similarities["overall"] = overall_similarity
            
            # Skills similarity
            if resume_sections.get("skills") and job_sections.get("skills"):
                skills_similarity = self._calculate_skills_similarity(
                    resume_sections["skills"], 
                    job_sections["skills"]
                )
                similarities["skills"] = skills_similarity
            
            # Experience similarity
            if resume_sections.get("experience") and job_sections.get("responsibilities"):
                exp_similarity = self._calculate_experience_similarity(
                    resume_sections["experience"], 
                    job_sections["responsibilities"]
                )
                similarities["experience"] = exp_similarity
            
            # Education similarity
            if resume_sections.get("education") and job_sections.get("qualifications"):
                edu_similarity = self._calculate_education_similarity(
                    resume_sections["education"], 
                    job_sections["qualifications"]
                )
                similarities["education"] = edu_similarity
            
            # Calculate weighted overall score
            overall_score = self._calculate_weighted_score(similarities)
            
            return {
                "overall_score": overall_score,
                "similarities": similarities,
                "embeddings_generated": True
            }
            
        except Exception as e:
            logger.error(f"Error calculating semantic similarity: {e}")
            return {"error": str(e), "score": 0}
    
    def _extract_resume_sections(self, resume_data: Dict[str, Any]) -> Dict[str, str]:
        """Extract relevant sections from resume data"""
        sections = resume_data.get("sections", {})
        
        extracted = {}
        
        # Skills section
        if "skills" in sections and sections["skills"]:
            if isinstance(sections["skills"], list):
                extracted["skills"] = " ".join(sections["skills"])
            else:
                extracted["skills"] = str(sections["skills"])
        
        # Experience section
        if "experience" in sections and sections["experience"]:
            if isinstance(sections["experience"], list):
                exp_text = []
                for exp in sections["experience"]:
                    if isinstance(exp, dict):
                        exp_text.append(f"{exp.get('title', '')} at {exp.get('company', '')}")
                    else:
                        exp_text.append(str(exp))
                extracted["experience"] = " ".join(exp_text)
            else:
                extracted["experience"] = str(sections["experience"])
        
        # Education section
        if "education" in sections and sections["education"]:
            if isinstance(sections["education"], list):
                edu_text = []
                for edu in sections["education"]:
                    if isinstance(edu, dict):
                        edu_text.append(edu.get("degree", ""))
                    else:
                        edu_text.append(str(edu))
                extracted["education"] = " ".join(edu_text)
            else:
                extracted["education"] = str(sections["education"])
        
        # Projects section
        if "projects" in sections and sections["projects"]:
            if isinstance(sections["projects"], list):
                proj_text = []
                for proj in sections["projects"]:
                    if isinstance(proj, dict):
                        proj_text.append(f"{proj.get('title', '')} - {proj.get('description', '')}")
                    else:
                        proj_text.append(str(proj))
                extracted["projects"] = " ".join(proj_text)
            else:
                extracted["projects"] = str(sections["projects"])
        
        return extracted
    
    def _extract_job_sections(self, job_data: Dict[str, Any]) -> Dict[str, str]:
        """Extract relevant sections from job data"""
        extracted = {}
        
        # Skills
        must_have = job_data.get("must_have_skills", [])
        good_to_have = job_data.get("good_to_have_skills", [])
        all_skills = must_have + good_to_have
        if all_skills:
            extracted["skills"] = " ".join(all_skills)
        
        # Responsibilities
        responsibilities = job_data.get("responsibilities", [])
        if responsibilities:
            extracted["responsibilities"] = " ".join(responsibilities)
        
        # Qualifications
        qualifications = job_data.get("qualifications", [])
        if qualifications:
            extracted["qualifications"] = " ".join(qualifications)
        
        return extracted
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        if not text1.strip() or not text2.strip():
            return 0.0
        
        try:
            # Generate embeddings
            embeddings1 = self.model.encode([text1])
            embeddings2 = self.model.encode([text2])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(embeddings1, embeddings2)[0][0]
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Error calculating text similarity: {e}")
            return 0.0
    
    def _calculate_skills_similarity(self, resume_skills: str, job_skills: str) -> float:
        """Calculate similarity between skills sections"""
        return self._calculate_text_similarity(resume_skills, job_skills)
    
    def _calculate_experience_similarity(self, resume_experience: str, job_responsibilities: str) -> float:
        """Calculate similarity between experience and responsibilities"""
        return self._calculate_text_similarity(resume_experience, job_responsibilities)
    
    def _calculate_education_similarity(self, resume_education: str, job_qualifications: str) -> float:
        """Calculate similarity between education and qualifications"""
        return self._calculate_text_similarity(resume_education, job_qualifications)
    
    def _calculate_weighted_score(self, similarities: Dict[str, float]) -> float:
        """Calculate weighted overall semantic score"""
        weights = {
            "overall": 0.4,
            "skills": 0.3,
            "experience": 0.2,
            "education": 0.1
        }
        
        total_score = 0
        total_weight = 0
        
        for section, similarity in similarities.items():
            if section in weights:
                total_score += similarity * weights[section]
                total_weight += weights[section]
        
        if total_weight == 0:
            return 0.0
        
        # Convert to percentage (0-100)
        return round((total_score / total_weight) * 100, 2)
    
    def store_embeddings(self, resume_id: int, job_id: int, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> bool:
        """Store embeddings in ChromaDB for future use"""
        try:
            if not self.collection:
                return False
            
            # Generate embeddings for resume and job
            resume_text = resume_data.get("raw_text", "")
            job_text = job_data.get("raw_text", "")
            
            if not resume_text or not job_text:
                return False
            
            # Create unique IDs
            resume_doc_id = f"resume_{resume_id}"
            job_doc_id = f"job_{job_id}"
            
            # Generate embeddings
            resume_embedding = self.model.encode([resume_text])[0].tolist()
            job_embedding = self.model.encode([job_text])[0].tolist()
            
            # Store in ChromaDB
            self.collection.add(
                documents=[resume_text, job_text],
                embeddings=[resume_embedding, job_embedding],
                ids=[resume_doc_id, job_doc_id],
                metadatas=[
                    {"type": "resume", "resume_id": resume_id, "job_id": job_id},
                    {"type": "job", "resume_id": resume_id, "job_id": job_id}
                ]
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error storing embeddings: {e}")
            return False
    
    def find_similar_resumes(self, job_data: Dict[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
        """Find similar resumes for a given job description"""
        try:
            if not self.collection or not self.model:
                return []
            
            job_text = job_data.get("raw_text", "")
            if not job_text:
                return []
            
            # Generate query embedding
            query_embedding = self.model.encode([job_text])[0].tolist()
            
            # Search for similar documents
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                where={"type": "resume"}
            )
            
            similar_resumes = []
            if results["ids"] and results["ids"][0]:
                for i, doc_id in enumerate(results["ids"][0]):
                    similarity = results["distances"][0][i] if results["distances"] else 0
                    metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                    
                    similar_resumes.append({
                        "resume_id": metadata.get("resume_id"),
                        "similarity": 1 - similarity,  # Convert distance to similarity
                        "document": results["documents"][0][i] if results["documents"] else ""
                    })
            
            return similar_resumes
            
        except Exception as e:
            logger.error(f"Error finding similar resumes: {e}")
            return []
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return {
            "model_name": self.model_name,
            "model_loaded": self.model is not None,
            "chromadb_available": self.collection is not None
        }

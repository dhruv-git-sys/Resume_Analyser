#!/usr/bin/env python3
"""
Test script to verify the Resume Analyzer installation
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import fastapi
        print("✓ FastAPI imported successfully")
    except ImportError as e:
        print(f"✗ FastAPI import failed: {e}")
        return False
    
    try:
        import sqlalchemy
        print("✓ SQLAlchemy imported successfully")
    except ImportError as e:
        print(f"✗ SQLAlchemy import failed: {e}")
        return False
    
    try:
        import pydantic
        print("✓ Pydantic imported successfully")
    except ImportError as e:
        print(f"✗ Pydantic import failed: {e}")
        return False
    
    try:
        import spacy
        print("✓ spaCy imported successfully")
    except ImportError as e:
        print(f"✗ spaCy import failed: {e}")
        return False
    
    try:
        import nltk
        print("✓ NLTK imported successfully")
    except ImportError as e:
        print(f"✗ NLTK import failed: {e}")
        return False
    
    try:
        import sentence_transformers
        print("✓ Sentence Transformers imported successfully")
    except ImportError as e:
        print(f"✗ Sentence Transformers import failed: {e}")
        return False
    
    try:
        import chromadb
        print("✓ ChromaDB imported successfully")
    except ImportError as e:
        print(f"✗ ChromaDB import failed: {e}")
        return False
    
    return True

def test_spacy_model():
    """Test if spaCy model is available"""
    print("\nTesting spaCy model...")
    
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("✓ spaCy English model loaded successfully")
        return True
    except OSError:
        print("✗ spaCy English model not found. Run: python -m spacy download en_core_web_sm")
        return False
    except Exception as e:
        print(f"✗ Error loading spaCy model: {e}")
        return False

def test_app_structure():
    """Test if the app structure is correct"""
    print("\nTesting app structure...")
    
    required_files = [
        "app/__init__.py",
        "app/main.py",
        "app/core/config.py",
        "app/core/database.py",
        "app/models/__init__.py",
        "app/models/user.py",
        "app/models/resume.py",
        "app/models/job_description.py",
        "app/models/evaluation.py",
        "app/services/__init__.py",
        "app/services/resume_parser.py",
        "app/services/job_parser.py",
        "app/services/hard_matcher.py",
        "app/services/semantic_matcher.py",
        "app/services/evaluation_engine.py",
        "app/api/__init__.py",
        "app/api/auth.py",
        "app/api/resumes.py",
        "app/api/jobs.py",
        "app/api/evaluations.py",
        "app/api/dependencies.py",
        "templates/dashboard.html",
        "requirements.txt",
        "README.md"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("✗ Missing files:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        return False
    else:
        print("✓ All required files present")
        return True

def test_database_connection():
    """Test database connection"""
    print("\nTesting database connection...")
    
    try:
        from app.core.database import engine
        from app.core.config import settings
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print("✓ Database connection successful")
            return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False

def main():
    """Main test function"""
    print("Resume Analyzer Installation Test")
    print("=" * 40)
    
    # Change to project directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Add project root to Python path
    sys.path.insert(0, str(project_root))
    
    tests = [
        test_imports,
        test_spacy_model,
        test_app_structure,
        test_database_connection
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! The installation is ready.")
        print("\nTo start the application, run:")
        print("  python run.py")
        print("\nOr with uvicorn directly:")
        print("  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

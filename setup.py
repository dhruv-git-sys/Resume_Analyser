#!/usr/bin/env python3
"""
Setup script for Resume Analyzer Application
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed:")
        print(f"  Error: {e.stderr}")
        return False

def main():
    """Main setup function"""
    print("Resume Analyzer Setup")
    print("=" * 30)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("✗ Python 3.8 or higher is required")
        return 1
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Create virtual environment if it doesn't exist
    if not Path("venv").exists():
        print("\nCreating virtual environment...")
        if not run_command("python -m venv venv", "Virtual environment creation"):
            return 1
    else:
        print("✓ Virtual environment already exists")
    
    # Determine activation script based on OS
    if os.name == 'nt':  # Windows
        activate_script = "venv\\Scripts\\activate"
        pip_command = "venv\\Scripts\\pip"
        python_command = "venv\\Scripts\\python"
    else:  # Unix-like
        activate_script = "source venv/bin/activate"
        pip_command = "venv/bin/pip"
        python_command = "venv/bin/python"
    
    # Install requirements
    print("\nInstalling Python packages...")
    if not run_command(f"{pip_command} install --upgrade pip", "Pip upgrade"):
        return 1
    
    if not run_command(f"{pip_command} install -r requirements.txt", "Package installation"):
        return 1
    
    # Download spaCy model
    print("\nDownloading spaCy English model...")
    if not run_command(f"{python_command} -m spacy download en_core_web_sm", "spaCy model download"):
        print("Warning: spaCy model download failed. You may need to run this manually.")
    
    # Create necessary directories
    print("\nCreating necessary directories...")
    directories = ["uploads", "chroma_db", "logs"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    # Create .env file if it doesn't exist
    if not Path(".env").exists():
        print("\nCreating .env file...")
        with open(".env", "w") as f:
            f.write("""# Database Configuration
DATABASE_URL=sqlite:///./resume_analyzer.db

# OpenAI Configuration (Add your API key)
OPENAI_API_KEY=your_openai_api_key_here

# LangSmith Configuration (Optional)
LANGCHAIN_TRACING_V2=false
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=resume-analyzer

# Application Configuration
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload Configuration
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./uploads
""")
        print("✓ Created .env file")
    else:
        print("✓ .env file already exists")
    
    # Initialize database
    print("\nInitializing database...")
    if not run_command(f"{python_command} -c \"from app.core.database import engine, Base; Base.metadata.create_all(bind=engine)\"", "Database initialization"):
        return 1
    
    # Run installation test
    print("\nRunning installation test...")
    if not run_command(f"{python_command} test_installation.py", "Installation test"):
        print("Warning: Some tests failed. Check the output above.")
    
    print("\n" + "=" * 30)
    print("Setup completed!")
    print("\nTo start the application:")
    print(f"  {activate_script}")
    print("  python run.py")
    print("\nOr with uvicorn directly:")
    print(f"  {activate_script}")
    print("  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    print("\nThe application will be available at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print("Dashboard: http://localhost:8000/dashboard")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

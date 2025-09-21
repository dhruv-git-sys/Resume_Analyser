# Resume Analyzer - AI-Powered Resume Evaluation System

An intelligent resume evaluation system built for Innomatics Research Labs to automate and streamline the resume screening process.

## Features

- **Automated Resume Parsing**: Extract text and structured data from PDF and DOCX files
- **Job Description Analysis**: Parse and analyze job requirements
- **Hybrid Scoring System**: Combines hard matching (keywords, skills) with semantic matching (AI embeddings)
- **Relevance Scoring**: Generate 0-100 relevance scores with High/Medium/Low verdicts
- **Missing Elements Detection**: Identify gaps in skills, education, experience, and certifications
- **Personalized Feedback**: Provide actionable improvement suggestions for students
- **Web Dashboard**: User-friendly interface for placement team
- **Batch Processing**: Evaluate multiple resumes against job descriptions
- **Search & Filter**: Advanced filtering and search capabilities

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL/SQLite
- **AI/ML**: LangChain, OpenAI GPT, Sentence Transformers, ChromaDB
- **Text Processing**: spaCy, NLTK, PyMuPDF, python-docx
- **Frontend**: HTML5, Bootstrap 5, JavaScript
- **Database**: PostgreSQL (production) / SQLite (development)

## Installation

### Prerequisites

- Python 3.8+
- pip
- PostgreSQL (for production)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Resume_Analyser
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download spaCy model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   # Edit .env with your configuration
   ```

6. **Initialize database**
   ```bash
   python -c "from app.core.database import engine, Base; Base.metadata.create_all(bind=engine)"
   ```

7. **Run the application**
   ```bash
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database Configuration
DATABASE_URL=sqlite:///./resume_analyzer.db
# For PostgreSQL: postgresql://username:password@localhost/resume_analyzer

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# LangSmith Configuration (Optional)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=resume-analyzer

# Application Configuration
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload Configuration
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_DIR=./uploads
```

## Usage

### Web Interface

1. Open your browser and navigate to `http://localhost:8000`
2. Access the dashboard at `http://localhost:8000/dashboard`
3. Use the sidebar to navigate between different sections:
   - **Dashboard**: Overview and statistics
   - **Resumes**: Manage uploaded resumes
   - **Job Descriptions**: Manage job postings
   - **Evaluations**: View and manage evaluations
   - **Upload**: Upload new files

### API Endpoints

The application provides a RESTful API with the following main endpoints:

#### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user info

#### Resumes
- `POST /resumes/upload` - Upload resume file
- `GET /resumes/` - List resumes with filtering
- `GET /resumes/{id}` - Get specific resume
- `POST /resumes/{id}/parse` - Parse resume content
- `DELETE /resumes/{id}` - Delete resume

#### Job Descriptions
- `POST /jobs/` - Create job description
- `POST /jobs/upload` - Upload job description file
- `GET /jobs/` - List job descriptions
- `GET /jobs/{id}` - Get specific job description
- `PUT /jobs/{id}` - Update job description
- `POST /jobs/{id}/parse` - Parse job description
- `DELETE /jobs/{id}` - Delete job description

#### Evaluations
- `POST /evaluations/` - Create single evaluation
- `POST /evaluations/batch` - Create batch evaluations
- `GET /evaluations/` - List evaluations with filtering
- `GET /evaluations/{id}` - Get specific evaluation
- `GET /evaluations/job/{job_id}/top-resumes` - Get top resumes for job
- `GET /evaluations/resume/{resume_id}/evaluations` - Get resume evaluations
- `DELETE /evaluations/{id}` - Delete evaluation

### API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Architecture

### Core Components

1. **Resume Parser** (`app/services/resume_parser.py`)
   - Extracts text from PDF/DOCX files
   - Parses structured data (skills, education, experience)
   - Handles contact information extraction

2. **Job Parser** (`app/services/job_parser.py`)
   - Analyzes job descriptions
   - Extracts requirements and skills
   - Identifies must-have vs good-to-have skills

3. **Hard Matcher** (`app/services/hard_matcher.py`)
   - Keyword-based matching
   - Skills, education, and experience matching
   - Fuzzy matching for similar terms

4. **Semantic Matcher** (`app/services/semantic_matcher.py`)
   - AI-powered semantic understanding
   - Embedding-based similarity
   - Context-aware matching

5. **Evaluation Engine** (`app/services/evaluation_engine.py`)
   - Combines hard and semantic matching
   - Generates relevance scores and verdicts
   - Provides detailed feedback and suggestions

### Database Schema

- **Users**: User authentication and management
- **Resumes**: Resume files and parsed data
- **Job Descriptions**: Job postings and requirements
- **Evaluations**: Evaluation results and scores

## Deployment

### Docker Deployment

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   RUN python -m spacy download en_core_web_sm
   
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Build and run**
   ```bash
   docker build -t resume-analyzer .
   docker run -p 8000:8000 resume-analyzer
   ```

### Production Deployment

1. **Set up PostgreSQL database**
2. **Configure environment variables**
3. **Set up reverse proxy (nginx)**
4. **Configure SSL certificates**
5. **Set up monitoring and logging**

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please contact the development team or create an issue in the repository.

## Roadmap

- [ ] Advanced analytics and reporting
- [ ] Integration with ATS systems
- [ ] Mobile application
- [ ] Advanced AI modelsa# 🎯 Resume Analyzer - AI-Powered Resume Evaluation System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![AI](https://img.shields.io/badge/AI-Powered-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**An intelligent resume evaluation system built for Innomatics Research Labs to automate and streamline the resume screening process.**

[🚀 Quick Start](#-quick-start) • [📖 Documentation](#-documentation) • [🔧 API Reference](#-api-reference) • [🤝 Contributing](#-contributing)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Database Schema](#-database-schema)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
- [License](#-license)
- [Support](#-support)

---

## 🎯 Overview

The Resume Analyzer is a comprehensive AI-powered system designed to solve the manual, inconsistent, and time-consuming resume evaluation process at Innomatics Research Labs. With 18-20 job requirements weekly and thousands of applications per posting, this system provides:

- **Automated Resume Evaluation** against job requirements at scale
- **Relevance Scoring** (0-100) with High/Medium/Low suitability verdicts
- **Gap Analysis** highlighting missing skills, certifications, or projects
- **Personalized Feedback** for student improvement
- **Web-based Dashboard** for placement team management
- **Batch Processing** capabilities for handling large volumes

### 🎯 Business Problem Solved

**Before:** Manual resume review leading to delays, inconsistent judgments, and high workload for placement staff.

**After:** Automated, consistent, and scalable evaluation system that provides actionable insights and reduces processing time by 80-90%.

---

## ✨ Features

### 🔍 **Core Evaluation Engine**
- **Hybrid Scoring System**: Combines hard matching (keywords, skills) with semantic matching (AI embeddings)
- **Intelligent Parsing**: Extracts structured data from PDF/DOCX resumes and job descriptions
- **Relevance Scoring**: Generates 0-100 scores with contextual verdicts
- **Missing Elements Detection**: Identifies gaps in skills, education, experience, and certifications
- **Personalized Feedback**: Provides actionable improvement suggestions for students

### 📊 **Advanced Analytics**
- **Batch Processing**: Evaluate multiple resumes against job descriptions simultaneously
- **Search & Filter**: Advanced filtering by score, location, skills, and more
- **Performance Metrics**: Track evaluation accuracy and processing times
- **Export Capabilities**: Generate reports and export evaluation data

### 🎨 **User Interface**
- **Modern Dashboard**: Responsive web interface for placement team
- **Drag & Drop Upload**: Easy file upload with progress tracking
- **Real-time Updates**: Live evaluation status and results
- **Mobile Responsive**: Works seamlessly on all devices

### 🔐 **Security & Authentication**
- **JWT Authentication**: Secure user authentication and authorization
- **Role-based Access**: Admin and user role management
- **File Security**: Secure file upload and storage
- **API Security**: Rate limiting and input validation

---

## 🏗️ Architecture

### System Architecture Diagram

```mermaid
graph TB
    A[Web Dashboard] --> B[FastAPI Backend]
    B --> C[Authentication Layer]
    B --> D[API Endpoints]
    D --> E[Resume Parser]
    D --> F[Job Parser]
    D --> G[Evaluation Engine]
    G --> H[Hard Matcher]
    G --> I[Semantic Matcher]
    H --> J[Keyword Matching]
    H --> K[Skills Matching]
    I --> L[AI Embeddings]
    I --> M[Vector Database]
    G --> N[Scoring Algorithm]
    N --> O[Database]
    O --> P[PostgreSQL/SQLite]
    O --> Q[ChromaDB]
```

### Component Overview

| Component | Description | Technology |
|-----------|-------------|------------|
| **Frontend** | Web dashboard and user interface | HTML5, Bootstrap 5, JavaScript |
| **Backend API** | RESTful API and business logic | FastAPI, Python 3.8+ |
| **Database** | Data persistence and storage | PostgreSQL (prod), SQLite (dev) |
| **AI Engine** | Semantic analysis and embeddings | LangChain, OpenAI, Sentence Transformers |
| **File Processing** | Resume and document parsing | PyMuPDF, python-docx, spaCy |
| **Vector Store** | Embedding storage and similarity search | ChromaDB |
| **Authentication** | User management and security | JWT, PassLib |

---

## 🛠️ Tech Stack

### Backend Technologies
- **Framework**: FastAPI 0.104+
- **Language**: Python 3.8+
- **Database**: PostgreSQL 13+ / SQLite 3
- **ORM**: SQLAlchemy 2.0+
- **Authentication**: JWT with PassLib
- **File Processing**: PyMuPDF, pdfplumber, python-docx

### AI/ML Technologies
- **LLM Integration**: LangChain, OpenAI GPT
- **Embeddings**: Sentence Transformers
- **Vector Database**: ChromaDB
- **NLP Processing**: spaCy, NLTK
- **Similarity Search**: FAISS, scikit-learn

### Frontend Technologies
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome 6
- **JavaScript**: Vanilla ES6+
- **Responsive Design**: Mobile-first approach

### Infrastructure
- **Containerization**: Docker, Docker Compose
- **Web Server**: Uvicorn
- **Reverse Proxy**: Nginx (production)
- **Monitoring**: Health checks, logging

---

## 🚀 Installation

### Prerequisites

- **Python**: 3.8 or higher
- **pip**: Latest version
- **Git**: For cloning the repository
- **PostgreSQL**: 13+ (for production)
- **Memory**: Minimum 4GB RAM (8GB recommended for AI processing)

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/resume-analyzer.git
   cd resume-analyzer
   ```

2. **Run the setup script**
   ```bash
   python setup.py
   ```
   This will:
   - Create a virtual environment
   - Install all dependencies
   - Download required AI models
   - Initialize the database
   - Create necessary directories

3. **Start the application**
   ```bash
   python run.py
   ```

4. **Access the application**
   - **Dashboard**: http://localhost:8000/dashboard
   - **API Docs**: http://localhost:8000/docs
   - **Health Check**: http://localhost:8000/health

### Manual Installation

If you prefer manual installation:

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Initialize database**
   ```bash
   python -c "from app.core.database import engine, Base; Base.metadata.create_all(bind=engine)"
   ```

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
DATABASE_URL=sqlite:///./resume_analyzer.db
# For PostgreSQL: postgresql://username:password@localhost/resume_analyzer

# OpenAI Configuration (Required for AI features)
OPENAI_API_KEY=your_openai_api_key_here

# LangSmith Configuration (Optional for monitoring)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_PROJECT=resume-analyzer

# Application Configuration
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload Configuration
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_DIR=./uploads

# Application Settings
APP_NAME=Resume Analyzer
DEBUG=true
```

### Configuration Options

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABASE_URL` | Database connection string | `sqlite:///./resume_analyzer.db` | No |
| `OPENAI_API_KEY` | OpenAI API key for AI features | None | Yes |
| `SECRET_KEY` | JWT secret key | Random | Yes |
| `MAX_FILE_SIZE` | Maximum file upload size (bytes) | 10485760 | No |
| `UPLOAD_DIR` | Directory for file uploads | `./uploads` | No |

---

## 📖 Usage

### Web Interface

1. **Access the Dashboard**
   - Navigate to http://localhost:8000/dashboard
   - Use the sidebar to navigate between sections

2. **Upload Resumes**
   - Go to the "Upload" section
   - Drag and drop or select PDF/DOCX files
   - Fill in student information
   - Click "Upload Resume"

3. **Add Job Descriptions**
   - Navigate to "Job Descriptions"
   - Click "Add Job" or use the upload form
   - Enter job details and requirements
   - Save the job description

4. **Run Evaluations**
   - Go to "Evaluations" section
   - Select a job description
   - Choose resumes to evaluate
   - Click "Run Batch Evaluation"

5. **View Results**
   - Review evaluation scores and verdicts
   - Click on individual evaluations for detailed analysis
   - Export results or generate reports

### API Usage

#### Authentication

```python
import requests

# Register a new user
response = requests.post("http://localhost:8000/auth/register", json={
    "username": "admin",
    "email": "admin@innomatics.com",
    "password": "secure_password",
    "full_name": "Admin User"
})

# Login
response = requests.post("http://localhost:8000/auth/login", data={
    "username": "admin",
    "password": "secure_password"
})
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
```

#### Upload Resume

```python
# Upload resume file
files = {"file": open("resume.pdf", "rb")}
data = {
    "student_name": "John Doe",
    "student_email": "john@email.com",
    "location": "Hyderabad"
}
response = requests.post("http://localhost:8000/resumes/upload", 
                        files=files, data=data, headers=headers)
```

#### Create Job Description

```python
# Create job description
job_data = {
    "title": "Software Engineer",
    "company": "Tech Corp",
    "location": "Hyderabad",
    "raw_text": "We are looking for a Python developer with 3+ years experience..."
}
response = requests.post("http://localhost:8000/jobs/", 
                        json=job_data, headers=headers)
```

#### Run Evaluation

```python
# Create evaluation
evaluation_data = {
    "resume_id": 1,
    "job_description_id": 1
}
response = requests.post("http://localhost:8000/evaluations/", 
                        json=evaluation_data, headers=headers)
```

---

## 📚 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/register` | Register new user |
| `POST` | `/auth/login` | Login user |
| `GET` | `/auth/me` | Get current user info |

### Resume Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/resumes/upload` | Upload resume file |
| `GET` | `/resumes/` | List resumes with filtering |
| `GET` | `/resumes/{id}` | Get specific resume |
| `POST` | `/resumes/{id}/parse` | Parse resume content |
| `DELETE` | `/resumes/{id}` | Delete resume |

### Job Description Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/jobs/` | Create job description |
| `POST` | `/jobs/upload` | Upload job description file |
| `GET` | `/jobs/` | List job descriptions |
| `GET` | `/jobs/{id}` | Get specific job description |
| `PUT` | `/jobs/{id}` | Update job description |
| `POST` | `/jobs/{id}/parse` | Parse job description |
| `DELETE` | `/jobs/{id}` | Delete job description |

### Evaluation Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/evaluations/` | Create single evaluation |
| `POST` | `/evaluations/batch` | Create batch evaluations |
| `GET` | `/evaluations/` | List evaluations with filtering |
| `GET` | `/evaluations/{id}` | Get specific evaluation |
| `GET` | `/evaluations/job/{job_id}/top-resumes` | Get top resumes for job |
| `GET` | `/evaluations/resume/{resume_id}/evaluations` | Get resume evaluations |
| `DELETE` | `/evaluations/{id}` | Delete evaluation |

### Interactive API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🗄️ Database Schema

### Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o{ Resume : uploads
    User ||--o{ JobDescription : creates
    Resume ||--o{ Evaluation : evaluated_in
    JobDescription ||--o{ Evaluation : evaluates
    
    User {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string full_name
        boolean is_active
        boolean is_admin
        datetime created_at
        datetime updated_at
    }
    
    Resume {
        int id PK
        string filename
        string original_filename
        string file_path
        int file_size
        string file_type
        text raw_text
        json parsed_data
        string student_name
        string student_email
        string student_phone
        string location
        json skills
        json education
        json experience
        json projects
        json certifications
        int uploaded_by FK
        datetime created_at
        datetime updated_at
    }
    
    JobDescription {
        int id PK
        string title
        string company
        string location
        text raw_text
        json parsed_data
        json must_have_skills
        json good_to_have_skills
        json qualifications
        string experience_required
        string job_type
        text description
        json responsibilities
        json benefits
        int uploaded_by FK
        string is_active
        datetime created_at
        datetime updated_at
    }
    
    Evaluation {
        int id PK
        int resume_id FK
        int job_description_id FK
        float relevance_score
        string verdict
        float hard_match_score
        float semantic_match_score
        json missing_skills
        json missing_certifications
        json missing_projects
        json missing_education
        json matched_skills
        text improvement_suggestions
        json strengths
        json weaknesses
        json analysis_details
        float processing_time
        datetime created_at
        datetime updated_at
    }
```

### Table Descriptions

#### Users Table
Stores user authentication and profile information.

#### Resumes Table
Contains resume files and extracted structured data including skills, education, and experience.

#### Job Descriptions Table
Stores job postings with parsed requirements and skill specifications.

#### Evaluations Table
Holds evaluation results including scores, verdicts, and detailed analysis.

---

## 🚀 Deployment

### Docker Deployment

1. **Build the Docker image**
   ```bash
   docker build -t resume-analyzer .
   ```

2. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Application: http://localhost:8000
   - Database: localhost:5432

### Production Deployment

1. **Set up PostgreSQL database**
   ```bash
   # Create database
   createdb resume_analyzer
   
   # Create user
   createuser -P resume_user
   ```

2. **Configure environment variables**
   ```bash
   export DATABASE_URL="postgresql://resume_user:password@localhost/resume_analyzer"
   export OPENAI_API_KEY="your_api_key"
   export SECRET_KEY="your_secret_key"
   ```

3. **Set up reverse proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

4. **Deploy with systemd**
   ```bash
   # Create service file
   sudo nano /etc/systemd/system/resume-analyzer.service
   
   # Start service
   sudo systemctl enable resume-analyzer
   sudo systemctl start resume-analyzer
   ```

### Cloud Deployment

#### AWS Deployment
- Use AWS RDS for PostgreSQL
- Deploy on EC2 with Application Load Balancer
- Use S3 for file storage
- Configure CloudFront for CDN

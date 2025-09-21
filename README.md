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
- [ ] Advanced AI models
- [ ] Multi-language support
- [ ] Real-time notifications
- [ ] Advanced filtering and search
- [ ] Export functionality

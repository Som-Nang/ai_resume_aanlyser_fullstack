# Local AI Resume Analyzer - Architecture & Design

## System Architecture

### High-Level Overview

```
┌─────────────────┐
│  User Interface │ (Web/CLI)
└────────┬────────┘
         │
    ┌────v─────┐
    │ Flask API │
    └────┬─────┘
         │
    ┌────v──────────────────────────────────┐
    │       Processing Pipeline              │
    │  ┌─────────────────────────────────┐  │
    │  │ 1. PDF Text Extraction (pdfplumber) │
    │  └─────────────────────────────────┘  │
    │              ↓                         │
    │  ┌─────────────────────────────────┐  │
    │  │ 2. OCR Detection & Processing    │  │
    │  │    (pytesseract if needed)       │  │
    │  └─────────────────────────────────┘  │
    │              ↓                         │
    │  ┌─────────────────────────────────┐  │
    │  │ 3. Resume Analysis (Ollama)      │  │
    │  │    - ATS Score Calculation       │  │
    │  │    - Keyword Extraction          │  │
    │  │    - Risk Detection              │  │
    │  └─────────────────────────────────┘  │
    │              ↓                         │
    │  ┌─────────────────────────────────┐  │
    │  │ 4. Response Formatting & Return  │  │
    │  └─────────────────────────────────┘  │
    └────────┬──────────────────────────────┘
             │
    ┌────────v──────────┐
    │   Ollama Service   │ (Local LLM)
    │  llama3/mistral    │
    └────────────────────┘
```

### Component Breakdown

#### 1. **PDF Extraction Layer** (`src/core/pdf_extractor.py`)

- **Purpose**: Extract text from PDF resumes
- **Process**:
  - First attempt: text-based extraction using `pdfplumber`
  - Detection: Check if extracted text is sufficient (>500 chars = text-based)
  - Fallback: If insufficient, trigger OCR with `pytesseract`
  - OCR: Convert pages to images → OCR → aggregate text
- **Advantages**: Smart fallback prevents unnecessary OCR (slow)

#### 2. **Ollama Integration** (`src/services/ollama_client.py`)

- **Purpose**: Interface with local Ollama models
- **Process**:
  - Health check: Verify Ollama service running
  - Model validation: Check if model available locally
  - Model pull: Auto-download model if missing
  - Generation: Call model via CLI subprocess
- **Privacy**: All processing stays local, no cloud calls

#### 3. **Resume Analysis Engine** (`src/services/resume_analyzer.py`)

- **Purpose**: Analyze resume against job description
- **Process**:
  - Build analysis prompt with context
  - Send to Ollama for intelligent analysis
  - Parse response into structured format
  - Extract scores, keywords, and recommendations
- **Output Format**: Strictly formatted for consistency

#### 4. **Flask Web API** (`src/api/routes.py`, `app.py`)

- **Purpose**: HTTP interface for analysis
- **Endpoints**:
  - `POST /api/analyze`: Main analysis endpoint
  - `GET /api/health`: System health check
  - `GET /api/status`: Ollama & model status
- **Security**: File upload validation, CORS enabled

### Data Flow

```
User Input
    ↓
[Resume PDF] → PDFExtractor → Resume Text
[Job Desc]   → (validation)   ↓
[Company]                  ResumeAnalyzer
[Job Title]                     ↓
                           Ollama LLM
                                ↓
                          Response Parser
                                ↓
                          JSON Output
```

## Python Libraries

### Core Dependencies

| Library           | Purpose               | Why                                 | Version |
| ----------------- | --------------------- | ----------------------------------- | ------- |
| **Flask**         | Web framework         | Lightweight, perfect for local apps | 3.0.0   |
| **pdfplumber**    | PDF text extraction   | Excellent for text-based PDFs       | 0.10.3  |
| **pytesseract**   | OCR engine            | Wrapper for Tesseract OCR           | 0.3.10  |
| **Pillow**        | Image processing      | Required for OCR image conversion   | 10.1.0  |
| **Flask-CORS**    | CORS support          | Allow cross-origin requests         | 4.0.0   |
| **python-dotenv** | Environment variables | Configuration management            | 1.0.0   |
| **pydantic**      | Data validation       | Type-safe models (optional)         | 2.5.0   |

### Installation

```bash
pip install -r requirements.txt
```

### Optional: Tesseract OCR

For OCR support (Linux):

```bash
sudo apt-get install tesseract-ocr
export TESSERACT_PATH=/usr/bin/tesseract
```

For macOS:

```bash
brew install tesseract
```

For Windows:
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Project Structure

```
ai_resume/
├── app.py                    # Main Flask application
├── cli.py                    # CLI interface for standalone use
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── .github/
│   └── copilot-instructions.md
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   └── pdf_extractor.py      # PDF text extraction
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ollama_client.py      # Ollama interface
│   │   └── resume_analyzer.py    # Analysis engine
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py             # Flask routes
│   └── utils/
│       ├── __init__.py
│       └── config.py             # Configuration management
├── uploads/                  # Temporary file storage
├── tests/                    # Unit tests
└── docs/                     # Documentation
```

## Configuration

### Environment Variables (`.env`)

```env
# Ollama
OLLAMA_MODEL=llama3
OLLAMA_HOST=http://localhost:11434

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key

# Upload
MAX_FILE_SIZE=50000000
ALLOWED_EXTENSIONS=pdf

# Tesseract (OCR)
TESSERACT_PATH=/usr/bin/tesseract
```

## Prompt Structure for Ollama

### System Prompt

```
You are an expert ATS specialist with 15+ years recruiting experience.
Analyze a resume against a job description for ATS optimization.

RULES:
1. Be concise and professional
2. Focus ONLY on ATS optimization
3. Do NOT rewrite the resume
4. Use bullet points
5. Provide actionable feedback
```

### Analysis Template

The system extracts key information:

- **ATS Match Score** (0-100%): Keyword coverage & match quality
- **Missing Keywords**: Critical terms not in resume
- **Strengths**: Well-matched sections
- **Weaknesses**: Format/content risks for ATS
- **Improvement Suggestions**: Specific, actionable fixes
- **Final Summary**: 2-3 sentence readiness assessment

### Example Output Format

```
ATS_MATCH_SCORE: 78%
MISSING_KEYWORDS:
- Machine Learning
- AWS
- Agile/Scrum

STRENGTHS:
- Strong Python experience
- Leadership background
- Clear project descriptions

WEAKNESSES:
- Inconsistent date formatting
- Missing certifications section
- Limited cloud experience mentioned

IMPROVEMENT_SUGGESTIONS:
- Add AWS/cloud technologies to skills
- Standardize all dates to MM/YYYY format
- Expand cloud-related projects

FINAL_SUMMARY: Good foundation with strong software engineering background, but needs cloud platform experience highlighted. Consider restructuring to emphasize ML skills.
```

## Security & Privacy

### Privacy Guarantees

✅ **Zero Cloud Calls**: All processing stays on local machine
✅ **No Data Sharing**: Resumes never leave your computer
✅ **Offline-First**: Works without internet connection
✅ **Local Models**: Ollama runs locally with open-source models

### File Handling

- Uploaded files stored in temporary `uploads/` folder
- Files deleted immediately after processing
- No persistent storage of resume content
- Clean file paths with secure filenames

## Performance Considerations

### Optimization Strategies

1. **Smart OCR Detection**: Only triggers if text extraction insufficient
2. **Text Truncation**: Process first 2000 chars of resume/job desc (faster)
3. **Model Selection**: `llama3` (7B) or `mistral` (7B) for speed
4. **Caching**: Reuse Ollama model after first load

### Typical Processing Time

- Text extraction: 1-5 seconds
- LLM analysis: 15-30 seconds (depends on model)
- Total: 20-40 seconds per resume

### System Requirements

- **RAM**: 8GB minimum (more for better performance)
- **Disk**: 5-10GB for model files
- **CPU**: Any modern processor
- **Network**: None required (after Ollama setup)

## Extending the System

### Adding More Analysis

Edit `resume_analyzer.py` to add custom analysis fields:

```python
def analyze(self, ...):
    # Add more sections to the prompt
    analysis["custom_field"] = parsed_value
    return analysis
```

### Using Different Models

```python
analyzer = ResumeAnalyzer(ollama_model="mistral")
# or
analyzer = ResumeAnalyzer(ollama_model="neural-chat")
```

### Integrating with Frontend

The Flask API is RESTful and can connect to any frontend:

- React/Vue web app
- Python Tkinter GUI
- Mobile app (via API)

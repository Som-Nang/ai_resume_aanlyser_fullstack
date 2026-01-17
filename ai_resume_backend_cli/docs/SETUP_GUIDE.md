# Local AI Resume Analyzer - Setup & Usage Guide

## Quick Start

### Prerequisites

- Python 3.8+
- Ollama (https://ollama.ai)
- Tesseract OCR (optional, for scanned PDFs)

### Installation

1. **Clone or download the project**

```bash
cd /home/somnang/Desktop/ai_resume
```

2. **Install Python dependencies**

```bash
pip install -r requirements.txt
```

3. **Set up environment variables**

```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Install Ollama**

```bash
# Download from https://ollama.ai
# Follow installation instructions for your OS
```

5. **Pull Ollama model**

```bash
ollama pull llama3
# or
ollama pull mistral
```

### Running the Application

#### Option 1: Web API (Recommended)

```bash
# Start Flask server
python app.py

# Server runs at http://localhost:5000
# API endpoints at http://localhost:5000/api/*
```

#### Option 2: CLI Tool

```bash
# Analyze a resume
python cli.py \
  --resume resume.pdf \
  --job "job_description.txt" \
  --company "Acme Corp" \
  --title "Software Engineer"

# Save results to JSON
python cli.py \
  --resume resume.pdf \
  --job "job description text here" \
  --company "Company" \
  --title "Title" \
  --output results.json
```

## API Usage

### Endpoint: POST /api/analyze

Analyze a resume against a job description.

**Request:**

```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "resume=@resume.pdf" \
  -F "job_description=Senior Software Engineer with 5+ years..." \
  -F "company_name=Acme Corp" \
  -F "job_title=Senior Software Engineer"
```

**Response:**

```json
{
  "status": "success",
  "data": {
    "company_name": "Acme Corp",
    "job_title": "Senior Software Engineer",
    "ats_match_score": 78,
    "missing_keywords": ["Machine Learning", "AWS", "Docker"],
    "strengths": [
      "Strong Python experience",
      "Leadership background",
      "Clear project descriptions"
    ],
    "weaknesses": [
      "Inconsistent date formatting",
      "Limited cloud experience",
      "No certifications section"
    ],
    "improvement_suggestions": [
      "Add AWS/cloud technologies",
      "Standardize date format to MM/YYYY",
      "Expand cloud-related projects"
    ],
    "final_summary": "Good foundation with strong engineering background. Consider highlighting cloud platform experience and adding AWS certifications."
  }
}
```

### Endpoint: GET /api/health

Health check endpoint.

```bash
curl http://localhost:5000/api/health
```

### Endpoint: GET /api/status

Get system status (Ollama availability, model status).

```bash
curl http://localhost:5000/api/status
```

## Python API Usage

### Direct Python Usage

```python
from src.core.pdf_extractor import PDFExtractor
from src.services.resume_analyzer import ResumeAnalyzer

# Extract resume text
extractor = PDFExtractor()
resume_text = extractor.extract_text("resume.pdf")

# Analyze resume
analyzer = ResumeAnalyzer(ollama_model="llama3")
results = analyzer.analyze(
    resume_text=resume_text,
    job_description="Job description here...",
    company_name="Company Name",
    job_title="Job Title"
)

# Access results
print(f"ATS Score: {results['ats_match_score']}%")
print(f"Missing Keywords: {results['missing_keywords']}")
```

## Configuration

### .env File

```env
# Ollama Configuration
OLLAMA_MODEL=llama3              # Model: llama3, mistral, neural-chat
OLLAMA_HOST=http://localhost:11434

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=change-this-in-production

# Upload Configuration
MAX_FILE_SIZE=50000000          # 50MB in bytes
ALLOWED_EXTENSIONS=pdf

# Tesseract Configuration (for OCR)
TESSERACT_PATH=/usr/bin/tesseract
```

## Troubleshooting

### Issue: "Ollama service not accessible"

**Solution:**

1. Ensure Ollama is installed: `ollama --version`
2. Start Ollama service: `ollama serve`
3. Check connection: `ollama list`

### Issue: "Model not found: llama3"

**Solution:**

```bash
# Download the model
ollama pull llama3

# Verify installation
ollama list
```

### Issue: "Tesseract not found" (for OCR)

**Solution for Linux:**

```bash
sudo apt-get install tesseract-ocr
```

**Solution for macOS:**

```bash
brew install tesseract
```

**Solution for Windows:**

1. Download installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location
3. Update `.env` with path: `C:\Program Files\Tesseract-OCR\tesseract.exe`

### Issue: "PDF extraction returns empty text"

**Solutions:**

1. Ensure PDF is not corrupted: Try opening in PDF reader
2. For scanned PDFs: Ensure Tesseract installed
3. Check PDF permissions: File should be readable
4. Try with a different PDF

### Issue: Slow analysis (>60 seconds)

**Solutions:**

1. **Use smaller model**: `OLLAMA_MODEL=mistral` (faster than llama3)
2. **Reduce context**: System only uses first 2000 chars
3. **Check system resources**: Ensure 8GB+ RAM available
4. **GPU acceleration**: Configure Ollama to use GPU if available

## Performance Benchmarks

### Text-based PDF Resume

- Extraction: 1-2 seconds
- Analysis: 15-25 seconds (llama3), 10-15 seconds (mistral)
- **Total**: 20-30 seconds

### Scanned PDF Resume

- Extraction: 3-5 seconds (OCR required)
- Analysis: 15-25 seconds
- **Total**: 25-35 seconds

### System Requirements

| Component | Minimum | Recommended |
| --------- | ------- | ----------- |
| RAM       | 8GB     | 16GB        |
| Disk      | 5GB     | 20GB        |
| CPU       | 4 cores | 8+ cores    |
| GPU       | N/A     | NVIDIA/AMD  |

## Advanced Usage

### Custom Analysis Prompts

Edit `src/services/resume_analyzer.py` to customize analysis:

```python
def _build_analysis_prompt(self, ...):
    system_prompt = """
    [Your custom system prompt here]
    """
    # Customize prompt as needed
```

### Using Different Ollama Models

```python
# Faster inference (7B model)
analyzer = ResumeAnalyzer(ollama_model="mistral")

# Larger model (13B - slower but more accurate)
analyzer = ResumeAnalyzer(ollama_model="neural-chat")

# Custom model
analyzer = ResumeAnalyzer(ollama_model="your-custom-model")
```

### Batch Analysis

```python
import json

resumes = [
    {"path": "resume1.pdf", "job_desc": "...", "company": "...", "title": "..."},
    {"path": "resume2.pdf", "job_desc": "...", "company": "...", "title": "..."},
]

results = []
for resume_info in resumes:
    extractor = PDFExtractor()
    text = extractor.extract_text(resume_info["path"])

    analyzer = ResumeAnalyzer()
    analysis = analyzer.analyze(
        resume_text=text,
        job_description=resume_info["job_desc"],
        company_name=resume_info["company"],
        job_title=resume_info["title"]
    )
    results.append(analysis)

# Save all results
with open("batch_results.json", "w") as f:
    json.dump(results, f, indent=2)
```

## Docker Deployment (Optional)

Create `Dockerfile`:

```dockerfile
FROM python:3.10

WORKDIR /app

# Install Tesseract
RUN apt-get update && apt-get install -y tesseract-ocr

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

Build and run:

```bash
docker build -t resume-analyzer .
docker run -p 5000:5000 resume-analyzer
```

## Next Steps

1. **Run a test analysis**: Use included sample files
2. **Customize prompts**: Edit analysis prompts in `resume_analyzer.py`
3. **Integrate with UI**: Connect API to web/desktop frontend
4. **Scale processing**: Implement queue system for multiple requests
5. **Add monitoring**: Log all analyses for insights

## Support & Issues

For issues or questions:

1. Check troubleshooting section above
2. Review logs in console output
3. Check Ollama status: `ollama list`
4. Verify file formats and paths

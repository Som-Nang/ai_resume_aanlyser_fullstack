# Local AI Resume Analyzer

🚀 **Privacy-First Resume Analysis** | Run Completely Offline | No Cloud APIs

A local Python application that analyzes resumes against job descriptions for ATS (Applicant Tracking System) optimization using open-source LLMs via Ollama.

## ✨ Features

- ✅ **100% Local & Private** - All processing stays on your machine
- ✅ **No Cloud APIs** - Zero external data sharing
- ✅ **Smart PDF Extraction** - Text-based + OCR support for scanned PDFs
- ✅ **ATS Score Calculation** - Intelligent matching algorithm
- ✅ **Keyword Analysis** - Missing keywords identification
- ✅ **Risk Detection** - ATS formatting issues
- ✅ **Web API** - Flask-based REST API
- ✅ **CLI Tool** - Command-line interface for automation
- ✅ **Modular Architecture** - Clean, extensible code

## 🎯 Output

```
ATS Match Score: 78%

Missing Keywords:
• Machine Learning
• AWS
• Kubernetes

Strengths:
• Strong Python background
• Leadership experience
• Clear descriptions

Weaknesses:
• Limited cloud platform mentions
• Inconsistent formatting
• No certifications listed

Improvement Suggestions:
• Add AWS/cloud experience
• Standardize date formatting
• Include relevant certifications

Final Summary: Strong engineering foundation. Focus on highlighting cloud platform experience and adding AWS certifications to improve match score.
```

## 🛠️ Quick Start

### Prerequisites

- Python 3.8+
- Ollama (https://ollama.ai)
- 8GB RAM minimum

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy environment template
cp .env.example .env

# 3. Install Ollama and pull model
ollama pull llama3

# 4. Run the application
python app.py
```

### First Analysis

#### Via Web API

```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "resume=@your_resume.pdf" \
  -F "job_description=Job description text" \
  -F "company_name=Company Name" \
  -F "job_title=Job Title"
```

#### Via CLI

```bash
python cli.py \
  --resume sample-resume.pdf \
  --job sample_job_description.txt \
  --company "Company" \
  --title "Position Title"
```

#### Via Python API

```python
from src.core.pdf_extractor import PDFExtractor
from src.services.resume_analyzer import ResumeAnalyzer

# Extract resume text
extractor = PDFExtractor()
resume_text = extractor.extract_text("resume.pdf")

# Analyze
analyzer = ResumeAnalyzer()
results = analyzer.analyze(
    resume_text=resume_text,
    job_description="Job description...",
    company_name="Company",
    job_title="Position"
)

print(f"ATS Score: {results['ats_match_score']}%")
```

## 📁 Project Structure

```
ai_resume/
├── app.py                      # Flask application
├── cli.py                      # CLI interface
├── requirements.txt            # Python dependencies
├── .env.example               # Environment config
├── src/
│   ├── core/
│   │   └── pdf_extractor.py      # PDF → Text extraction
│   ├── services/
│   │   ├── ollama_client.py      # Ollama LLM interface
│   │   └── resume_analyzer.py    # Analysis engine
│   ├── api/
│   │   └── routes.py             # Flask routes
│   └── utils/
│       └── config.py             # Configuration
├── docs/
│   ├── ARCHITECTURE.md           # System design
│   ├── SETUP_GUIDE.md            # Setup instructions
│   └── API.md                    # API documentation
├── tests/                       # Unit tests
├── uploads/                     # Temp files (ignored)
└── examples.py                  # Usage examples
```

## 📚 Documentation

- [Architecture Guide](docs/ARCHITECTURE.md) - System design & components
- [Setup Guide](docs/SETUP_GUIDE.md) - Installation & configuration
- [API Documentation](docs/SETUP_GUIDE.md#api-usage) - REST endpoints
- [Examples](examples.py) - Code examples

## 🔧 Configuration

Edit `.env` to customize:

```env
# Model selection
OLLAMA_MODEL=llama3              # llama3, mistral, neural-chat
OLLAMA_HOST=http://localhost:11434

# Flask
FLASK_ENV=development
SECRET_KEY=your-secret-key

# Upload settings
MAX_FILE_SIZE=50000000          # 50MB
ALLOWED_EXTENSIONS=pdf

# OCR (optional)
TESSERACT_PATH=/usr/bin/tesseract
```

## 🚀 API Endpoints

| Method | Endpoint       | Purpose                                |
| ------ | -------------- | -------------------------------------- |
| POST   | `/api/analyze` | Analyze resume against job description |
| GET    | `/api/health`  | Health check                           |
| GET    | `/api/status`  | Ollama & model status                  |

### POST /api/analyze

**Request:**

```
resume (file)          - PDF resume
job_description (text) - Job description
company_name (text)    - Company name
job_title (text)       - Job title
```

**Response:**

```json
{
  "status": "success",
  "data": {
    "ats_match_score": 78,
    "missing_keywords": [...],
    "strengths": [...],
    "weaknesses": [...],
    "improvement_suggestions": [...],
    "final_summary": "..."
  }
}
```

## 💻 Usage Examples

### Web API (Recommended)

```bash
# Start server
python app.py

# Make requests to http://localhost:5000/api/analyze
```

### Command Line

```bash
# Single analysis
python cli.py -r resume.pdf -j job.txt -c "Acme" -t "Engineer"

# Save results
python cli.py -r resume.pdf -j job.txt -o results.json
```

### Python API

```python
from src.services.resume_analyzer import ResumeAnalyzer

analyzer = ResumeAnalyzer(ollama_model="llama3")
results = analyzer.analyze(resume_text, job_description, "Company", "Title")
```

### Batch Processing

```python
resumes = ["resume1.pdf", "resume2.pdf", "resume3.pdf"]
job_desc = "Senior Engineer..."

for resume_path in resumes:
    extractor = PDFExtractor()
    text = extractor.extract_text(resume_path)

    analyzer = ResumeAnalyzer()
    results = analyzer.analyze(text, job_desc, "Company", "Title")
    print(f"{resume_path}: {results['ats_match_score']}%")
```

## 🔒 Privacy & Security

- ✅ **Fully Local** - No internet required after setup
- ✅ **No Data Transmission** - Resumes never leave your machine
- ✅ **No Tracking** - No analytics or logging
- ✅ **Open Source** - Transparent, auditable code
- ✅ **Offline-First** - Works without internet

## 📊 Performance

| Metric                | Time       | Notes                     |
| --------------------- | ---------- | ------------------------- |
| PDF extraction (text) | 1-2s       | Fast for standard PDFs    |
| PDF extraction (OCR)  | 3-5s       | Slower for scanned PDFs   |
| LLM analysis          | 15-25s     | Depends on model & system |
| **Total**             | **20-35s** | Per resume analysis       |

### System Requirements

| Component | Minimum | Recommended           |
| --------- | ------- | --------------------- |
| RAM       | 8GB     | 16GB                  |
| Disk      | 5GB     | 20GB                  |
| CPU       | 4 cores | 8+ cores              |
| GPU       | N/A     | Optional (NVIDIA/AMD) |

## 🛠️ Troubleshooting

**Ollama not found?**

```bash
# Install Ollama from https://ollama.ai
# Verify: ollama --version
# Start service: ollama serve
```

**Model not available?**

```bash
# Download model
ollama pull llama3
# Verify: ollama list
```

**Tesseract errors?**

```bash
# Linux
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Windows
# Download from https://github.com/UB-Mannheim/tesseract/wiki
```

**Slow performance?**

- Use faster model: `OLLAMA_MODEL=mistral`
- Add more RAM
- Enable GPU acceleration in Ollama

See [Setup Guide](docs/SETUP_GUIDE.md#troubleshooting) for more solutions.

## 🎓 Learning Resources

- [PDF Extraction (pdfplumber)](https://github.com/jsvine/pdfplumber)
- [OCR with Tesseract](https://github.com/UB-Mannheim/tesseract)
- [Ollama Models](https://ollama.ai)
- [Flask Documentation](https://flask.palletsprojects.com)
- [ATS Best Practices](https://www.indeed.com/resumes)

## 🚀 Next Steps

1. **Run examples**: `python examples.py`
2. **Test with your resume**: Upload and analyze
3. **Customize prompts**: Edit `resume_analyzer.py`
4. **Integrate UI**: Connect to web/desktop frontend
5. **Scale processing**: Add queue system for batch jobs

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- [ ] Web UI (React/Vue frontend)
- [ ] Advanced filtering options
- [ ] Support more document formats (DOCX, TXT)
- [ ] Performance optimizations
- [ ] Integration tests
- [ ] Docker setup

## 📞 Support

For issues, questions, or suggestions:

1. Check [troubleshooting guide](docs/SETUP_GUIDE.md#troubleshooting)
2. Review [architecture documentation](docs/ARCHITECTURE.md)
3. Check application logs
4. Verify Ollama is running: `ollama list`

---

**Made with ❤️ for privacy-conscious job seekers**

_Analyze your resume with complete privacy. No cloud. No tracking. Just you, your resume, and local AI._

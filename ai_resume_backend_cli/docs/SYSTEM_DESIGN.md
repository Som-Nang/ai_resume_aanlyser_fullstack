# System Design Document - Local AI Resume Analyzer

## Executive Summary

This document outlines the complete design and architecture of the Local AI Resume Analyzer, a privacy-first application that analyzes resumes against job descriptions for ATS optimization using local LLMs.

## 1. System Overview

### 1.1 Purpose

The Local AI Resume Analyzer optimizes resumes for Applicant Tracking Systems (ATS) by:

- Extracting text from PDF resumes (with OCR support)
- Analyzing resume content against job descriptions
- Providing actionable ATS optimization recommendations
- Calculating ATS match scores (0-100%)
- Identifying missing keywords and potential risks

### 1.2 Key Principles

- **Privacy-First**: All processing stays local, zero cloud APIs
- **Offline-First**: Works without internet after initial setup
- **Modular Design**: Clean separation of concerns
- **Extensible**: Easy to customize and extend functionality
- **User-Friendly**: Multiple interfaces (API, CLI, Python)

### 1.3 Technical Stack

| Layer                   | Technology         | Purpose                |
| ----------------------- | ------------------ | ---------------------- |
| **Interface**           | Flask 3.0.0        | Web API framework      |
| **Document Processing** | pdfplumber 0.10.3  | PDF text extraction    |
| **OCR**                 | pytesseract 0.3.10 | Scanned PDF support    |
| **LLM**                 | Ollama (Local)     | AI inference           |
| **Models**              | llama3, mistral    | Open-source LLMs       |
| **Language**            | Python 3.8+        | Backend implementation |

---

## 2. Architecture

### 2.1 System Architecture Diagram

```
┌─────────────────────────────────────────────────────┐
│                    User Interface                   │
│  ┌─────────────┬──────────────┬────────────────┐   │
│  │ Web API     │ CLI Tool     │ Python Library │   │
│  │ (Flask)     │ (Click)      │ (Direct Use)   │   │
│  └──────┬──────┴──────┬───────┴────────┬───────┘   │
└─────────┼─────────────┼────────────────┼───────────┘
          │             │                │
┌─────────▼─────────────▼────────────────▼───────────┐
│                  API Layer                          │
│  ┌─────────────────────────────────────────────┐  │
│  │ Flask Routes & Request Handling             │  │
│  │ - POST /api/analyze                        │  │
│  │ - GET /api/health                         │  │
│  │ - GET /api/status                         │  │
│  └─────────────────────────────────────────────┘  │
└─────────┬──────────────────────────────────────────┘
          │
┌─────────▼────────────────────────────────────────────┐
│              Business Logic Layer                    │
│  ┌──────────────┐  ┌──────────────┐                │
│  │ PDF Extractor│  │Resume Analyzer│                │
│  │ - Text      │  │ - ATS Score   │                │
│  │ - OCR       │  │ - Keywords    │                │
│  │ - Validation│  │ - Analysis    │                │
│  └──────┬───────┘  └──────┬───────┘                │
│         │                 │                         │
│         └────────┬────────┘                         │
│                  │                                  │
│         ┌────────▼─────────┐                       │
│         │ Ollama Client    │                       │
│         │ - Health Check   │                       │
│         │ - Model Check    │                       │
│         │ - Generation     │                       │
│         └────────┬─────────┘                       │
└──────────────────┼────────────────────────────────┘
                   │
         ┌─────────▼──────────┐
         │ Ollama Service     │
         │ (Local LLM)        │
         │ - llama3 (7B)     │
         │ - mistral (7B)    │
         └────────────────────┘
```

### 2.2 Data Flow

```
User Input
    ↓
┌─────────────────────────────────────────┐
│ 1. REQUEST VALIDATION                  │
│ - Check file format (PDF)              │
│ - Check file size (<50MB)              │
│ - Validate job description             │
│ - Check required fields                │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 2. PDF EXTRACTION                      │
│ - Load PDF with pdfplumber             │
│ - Extract text from pages              │
│ - Detect if scanned (heuristic)        │
│ - If scanned: trigger OCR              │
│ - OCR: convert pages → images → text   │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 3. TEXT PREPROCESSING                  │
│ - Trim to first 2000 characters        │
│ - Validate sufficient content          │
│ - Prepare for analysis                 │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 4. OLLAMA ANALYSIS                     │
│ - Build analysis prompt                │
│ - Call Ollama LLM                      │
│ - Stream response                      │
│ - Parse structured output              │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ 5. RESPONSE FORMATTING                 │
│ - Extract ATS score                    │
│ - Parse keywords                       │
│ - Extract suggestions                  │
│ - Format JSON response                 │
└─────────────────────────────────────────┘
    ↓
JSON Response with Analysis Results
```

---

## 3. Component Design

### 3.1 PDF Extractor Module

**File**: `src/core/pdf_extractor.py`

**Responsibility**: Extract text from PDF files with smart OCR detection

**Key Methods**:

- `extract_text(pdf_path)` - Main extraction method
- `_extract_text_pdfplumber()` - Text-based extraction
- `_extract_text_ocr()` - OCR-based extraction
- `_is_scanned_pdf()` - Detection logic
- `validate_pdf()` - File validation

**Algorithm**: Smart PDF Detection

```python
1. Try text-based extraction with pdfplumber
2. Check extracted text length
3. If <500 chars → assume scanned PDF
4. Switch to OCR:
   - Convert pages to images
   - Apply pytesseract OCR
   - Aggregate results
5. Return combined text
```

**Performance**: 1-5 seconds per PDF

### 3.2 Ollama Client Module

**File**: `src/services/ollama_client.py`

**Responsibility**: Interface with local Ollama service

**Key Methods**:

- `generate(prompt, system_prompt)` - Generate response
- `_check_ollama_health()` - Verify service running
- `_call_ollama_cli()` - CLI invocation
- `is_model_available()` - Check model status
- `pull_model()` - Download model

**Implementation**: CLI-based approach

```python
1. Verify Ollama service running
2. Check model availability
3. Call: ollama run [model]
4. Send prompt via stdin
5. Capture stdout
6. Return response
```

**Benefits**:

- No HTTP overhead
- Direct local process
- Zero external network calls
- Simple, reliable implementation

### 3.3 Resume Analyzer Module

**File**: `src/services/resume_analyzer.py`

**Responsibility**: Core analysis logic

**Key Methods**:

- `analyze()` - Main analysis pipeline
- `_build_analysis_prompt()` - Prompt engineering
- `_parse_response()` - Response parsing
- `validate_inputs()` - Input validation

**Analysis Pipeline**:

```python
Input: resume_text, job_description, company, title
    ↓
Build specialized prompt with context
    ↓
Send to Ollama model
    ↓
Receive structured response
    ↓
Parse into sections:
  - ATS_MATCH_SCORE
  - MISSING_KEYWORDS
  - STRENGTHS
  - WEAKNESSES
  - IMPROVEMENT_SUGGESTIONS
  - FINAL_SUMMARY
    ↓
Output: Structured dictionary
```

### 3.4 Flask API Module

**File**: `src/api/routes.py` and `app.py`

**Endpoints**:

1. `POST /api/analyze` - Main analysis endpoint
2. `GET /api/health` - Health check
3. `GET /api/status` - System status

**Request Handling**:

```python
1. Validate multipart form data
2. Check file type and size
3. Save file temporarily
4. Extract PDF text
5. Run analysis
6. Clean up temp file
7. Return JSON response
```

**Error Handling**:

- File validation errors (400)
- Content too large (413)
- Invalid inputs (400)
- Analysis failures (500)

---

## 4. Detailed Prompt Engineering

### 4.1 System Prompt

```
You are an expert ATS specialist with 15+ years recruiting experience.
Your task is to analyze a resume against a job description and provide
ATS-focused feedback.

STRICT RULES:
1. Be concise and professional
2. Focus ONLY on ATS optimization
3. Do NOT rewrite the full resume
4. Use bullet points for all lists
5. Provide actionable feedback
6. Assume real hiring standards

Output in this EXACT format (no markdown):
ATS_MATCH_SCORE: [0-100]%
MISSING_KEYWORDS: [bullet list]
STRENGTHS: [bullet list]
WEAKNESSES: [bullet list]
IMPROVEMENT_SUGGESTIONS: [bullet list]
FINAL_SUMMARY: [2-3 sentences max]
```

### 4.2 Analysis Prompts

**Score Calculation**: Based on keyword coverage (30%), skill match (40%), experience relevance (30%)

**Missing Keywords**: Keywords in job description not found in resume

**Strengths**: Well-matched resume sections that align with job requirements

**Weaknesses**: Content or format risks that ATS systems might flag

**Suggestions**: Concrete, actionable improvements prioritized by impact

---

## 5. Configuration Management

### 5.1 Environment Variables

```env
# Ollama Configuration
OLLAMA_MODEL=llama3              # Model selection
OLLAMA_HOST=http://localhost:11434

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=change-in-production

# Upload Limits
MAX_FILE_SIZE=50000000          # 50MB
ALLOWED_EXTENSIONS=pdf

# OCR
TESSERACT_PATH=/usr/bin/tesseract
```

### 5.2 Configuration Hierarchy

1. `.env` file (highest priority)
2. Environment variables
3. Default values in `config.py`

---

## 6. Security & Privacy

### 6.1 Privacy Guarantees

| Feature                 | Implementation                     |
| ----------------------- | ---------------------------------- |
| **Zero Cloud Calls**    | All requests stay local, CLI-based |
| **No Data Persistence** | Files deleted after processing     |
| **Offline Operation**   | Works without internet             |
| **Local Models**        | Ollama runs on user's machine      |
| **No Tracking**         | No analytics or logging            |
| **Open Source**         | Code is auditable and transparent  |

### 6.2 File Security

```python
# Secure file handling
1. Validate file type (PDF only)
2. Check file size (<50MB)
3. Use secure filenames
4. Save to temporary location
5. Process file
6. Delete immediately after processing
7. No backup or caching
```

### 6.3 Input Validation

```python
# Validate all inputs
- Resume: Check PDF format, file size, content
- Job Description: Minimum length, text validation
- Company/Title: Sanitize string inputs
- File paths: Secure handling, no path traversal
```

---

## 7. Performance Characteristics

### 7.1 Processing Times

| Stage                 | Time       | Variance |
| --------------------- | ---------- | -------- |
| PDF Extraction (text) | 1-2s       | Low      |
| OCR (if needed)       | 3-5s       | Medium   |
| LLM Analysis          | 15-30s     | High     |
| Response Parsing      | <1s        | Very low |
| **Total**             | **20-40s** | **±5s**  |

### 7.2 Bottlenecks & Solutions

| Bottleneck        | Cause            | Solution                   |
| ----------------- | ---------------- | -------------------------- |
| **Slow analysis** | Model inference  | Use faster model (mistral) |
| **Slow OCR**      | Image processing | Avoid scanned PDFs         |
| **Memory usage**  | Model loading    | Add RAM, GPU acceleration  |
| **Slow startup**  | Model loading    | Model stays in memory      |

### 7.3 Optimization Strategies

1. **Model Selection**: Mistral (faster) vs Llama3 (more accurate)
2. **Content Truncation**: Process first 2000 chars only
3. **GPU Acceleration**: Configure Ollama for NVIDIA/AMD
4. **Caching**: Model stays in memory between requests
5. **Async Processing**: Queue system for batch jobs

---

## 8. Scalability Considerations

### 8.1 Single Machine Limits

- **CPU**: Process 1 resume at a time (sequential)
- **RAM**: 8GB minimum, 16GB recommended
- **Throughput**: 1.5-3 resumes per minute
- **Concurrent Users**: 1 (sequential processing)

### 8.2 Scaling Strategies

**For multiple concurrent requests**:

```
1. Add request queue (RabbitMQ/Celery)
2. Multiple worker processes
3. GPU acceleration
4. Load balancer (nginx)
5. Distributed Ollama instances
```

### 8.3 Production Deployment

**Recommended Setup**:

```
┌──────────┐
│  Nginx   │ (Load Balancer)
└──────┬───┘
       │
   ┌───┴────┬───────┬────────┐
   │        │       │        │
┌──▼──┐  ┌─▼──┐  ┌─▼──┐  ┌─▼──┐
│ API │  │ API│  │ API│  │ API│  (Multiple instances)
│ #1  │  │ #2 │  │ #3 │  │ #4 │
└──┬──┘  └─┬──┘  └─┬──┘  └─┬──┘
   │       │      │       │
   └───────┴──────┴───────┘
           │
     ┌─────▼─────┐
     │   Ollama   │  (Shared instance)
     │  (GPU)     │
     └────────────┘
```

---

## 9. Testing Strategy

### 9.1 Test Coverage

| Component       | Tests | Type        |
| --------------- | ----- | ----------- |
| PDF Extractor   | 5+    | Unit        |
| Resume Analyzer | 8+    | Unit        |
| Ollama Client   | 3+    | Unit        |
| API Routes      | 6+    | Integration |
| End-to-End      | 5+    | E2E         |

### 9.2 Test Execution

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python tests/test_analyzer.py

# With coverage
pytest --cov=src tests/
```

---

## 10. Maintenance & Monitoring

### 10.1 Logging

```python
# Structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Log key events:
- PDF extraction start/end
- OCR triggers
- Analysis requests
- Errors and exceptions
```

### 10.2 Health Checks

```bash
# API health
curl http://localhost:5000/api/health

# System status
curl http://localhost:5000/api/status

# Ollama check
ollama list
```

### 10.3 Troubleshooting Guide

See [SETUP_GUIDE.md](docs/SETUP_GUIDE.md#troubleshooting)

---

## 11. Future Enhancements

### 11.1 Planned Features

- [ ] Web UI (React/Vue)
- [ ] Support for DOCX/TXT resume formats
- [ ] Advanced filtering options
- [ ] Batch processing with dashboard
- [ ] Model performance benchmarking
- [ ] Custom prompt templates
- [ ] A/B testing different models
- [ ] Resume improvement suggestions integration

### 11.2 Technology Upgrades

- [ ] Upgrade to Ollama 2.0 with streaming
- [ ] Python 3.12 support
- [ ] FastAPI migration (from Flask)
- [ ] GraphQL API option
- [ ] Kubernetes deployment configs

---

## 12. Cost Analysis

### 12.1 Infrastructure Costs

| Component         | Cost               |
| ----------------- | ------------------ |
| **Server**        | $0 (local machine) |
| **Storage**       | $0 (local disk)    |
| **Bandwidth**     | $0 (local only)    |
| **API Calls**     | $0 (no cloud APIs) |
| **Model Hosting** | $0 (self-hosted)   |
| **Total Annual**  | **$0**             |

### 12.2 Comparison vs Cloud Solutions

| Aspect                | Local | Cloud (e.g., OpenAI) |
| --------------------- | ----- | -------------------- |
| **Setup Cost**        | Low   | Medium               |
| **Per Resume**        | $0    | $0.01-0.10           |
| **Privacy**           | 100%  | No                   |
| **Customization**     | High  | Low                  |
| **Data Control**      | Full  | Limited              |
| **100 Resumes/year**  | $0    | $1-10                |
| **1000 Resumes/year** | $0    | $10-100              |

---

## 13. Conclusion

The Local AI Resume Analyzer provides a complete, privacy-first solution for ATS optimization. The modular architecture allows for easy extension and customization, while the local-first approach ensures zero data sharing.

**Key Achievements**:

- ✅ Complete offline operation
- ✅ Professional-grade analysis
- ✅ Multiple interfaces (API, CLI, Python)
- ✅ Scalable architecture
- ✅ Comprehensive documentation
- ✅ Production-ready code

---

## Appendix: Reference Links

- [Python Official](https://www.python.org/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [pdfplumber GitHub](https://github.com/jsvine/pdfplumber)
- [Ollama Project](https://ollama.ai/)
- [Llama 3 Model](https://llama.meta.com/)
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract)

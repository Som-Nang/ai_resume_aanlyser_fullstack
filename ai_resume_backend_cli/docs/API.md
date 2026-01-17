# API Documentation

## Overview

Local AI Resume Analyzer provides a RESTful API for analyzing resumes against job descriptions. All communication is JSON-based with CORS support for web applications.

## Base URL

```
http://localhost:5000/api
```

## Authentication

No authentication required - the API is designed for local use only.

## Rate Limiting

No rate limiting - process as many resumes as your system can handle.

## Endpoints

### 1. POST /analyze

Analyze a resume against a job description.

**Request**

```bash
curl -X POST http://localhost:5000/api/analyze \
  -F "resume=@resume.pdf" \
  -F "job_description=Senior Software Engineer..." \
  -F "company_name=Acme Corp" \
  -F "job_title=Senior Engineer"
```

**Parameters**

| Name              | Type | Required | Description                                      |
| ----------------- | ---- | -------- | ------------------------------------------------ |
| `resume`          | file | Yes      | PDF resume file (max 50MB)                       |
| `job_description` | text | Yes      | Full job description text (min 50 chars)         |
| `company_name`    | text | Optional | Company name (default: "Unknown Company")        |
| `job_title`       | text | Optional | Job position title (default: "Unknown Position") |

**Response (Success)**

```json
{
  "status": "success",
  "data": {
    "company_name": "Acme Corp",
    "job_title": "Senior Engineer",
    "ats_match_score": 78,
    "missing_keywords": ["Machine Learning", "AWS", "Kubernetes"],
    "strengths": [
      "Strong Python experience",
      "Leadership background",
      "Clear project descriptions"
    ],
    "weaknesses": [
      "Limited cloud platform mentions",
      "Inconsistent formatting",
      "No certifications listed"
    ],
    "improvement_suggestions": [
      "Add AWS/cloud technologies to skills section",
      "Standardize all dates to MM/YYYY format",
      "Include relevant certifications section"
    ],
    "final_summary": "Good foundation with strong engineering background. Focus on highlighting cloud platform experience and adding AWS certifications."
  }
}
```

**Response (Error)**

```json
{
  "error": "No resume file provided"
}
```

**Status Codes**

| Code | Meaning                                         |
| ---- | ----------------------------------------------- |
| 200  | Success                                         |
| 400  | Bad request (invalid input, missing file, etc.) |
| 413  | File too large (>50MB)                          |
| 500  | Server error                                    |

**Example cURL**

```bash
# Simple analysis
curl -X POST http://localhost:5000/api/analyze \
  -F "resume=@john_doe_resume.pdf" \
  -F "job_description=$(cat job_description.txt)" \
  -F "company_name=TechCorp" \
  -F "job_title=Python Engineer"

# Save response to file
curl -X POST http://localhost:5000/api/analyze \
  -F "resume=@resume.pdf" \
  -F "job_description=Senior Developer with 5+ years..." \
  -F "company_name=Company" \
  -F "job_title=Title" | jq . > analysis_results.json
```

**Example Python Request**

```python
import requests
import json

files = {
    'resume': open('resume.pdf', 'rb'),
}

data = {
    'job_description': 'Senior Engineer with 5+ years...',
    'company_name': 'Acme Corp',
    'job_title': 'Senior Engineer'
}

response = requests.post(
    'http://localhost:5000/api/analyze',
    files=files,
    data=data
)

result = response.json()
print(f"ATS Score: {result['data']['ats_match_score']}%")
```

**Example JavaScript Fetch**

```javascript
const formData = new FormData();
formData.append("resume", fileInput.files[0]);
formData.append("job_description", jobDescriptionText);
formData.append("company_name", companyName);
formData.append("job_title", jobTitle);

fetch("http://localhost:5000/api/analyze", {
  method: "POST",
  body: formData,
})
  .then((response) => response.json())
  .then((data) => {
    console.log("ATS Score:", data.data.ats_match_score);
    console.log("Missing Keywords:", data.data.missing_keywords);
  })
  .catch((error) => console.error("Error:", error));
```

---

### 2. GET /health

Health check endpoint to verify API is running.

**Request**

```bash
curl http://localhost:5000/api/health
```

**Response**

```json
{
  "status": "healthy",
  "message": "Local AI Resume Analyzer is running"
}
```

**Status Codes**

| Code | Meaning        |
| ---- | -------------- |
| 200  | API is running |

---

### 3. GET /status

Check system status including Ollama availability and model information.

**Request**

```bash
curl http://localhost:5000/api/status
```

**Response (Healthy)**

```json
{
  "ollama_running": true,
  "model_available": true,
  "model_name": "llama3"
}
```

**Response (Ollama Not Running)**

```json
{
  "ollama_running": false,
  "error": "Ollama service not accessible: [Errno 2] No such file or directory: 'ollama'"
}
```

**Status Codes**

| Code | Meaning                                           |
| ---- | ------------------------------------------------- |
| 200  | Status check completed (see response for details) |

**Example Usage**

```python
import requests

# Check if system is ready
response = requests.get('http://localhost:5000/api/status')
status = response.json()

if status['ollama_running'] and status['model_available']:
    print("System ready for analysis!")
else:
    print("System not ready - start Ollama and pull model")
    print(f"Error: {status.get('error', 'Unknown error')}")
```

---

## Error Handling

### Common Error Responses

**Missing Resume File**

```json
{
  "error": "No resume file provided"
}
```

**Invalid File Type**

```json
{
  "error": "Only PDF files are allowed"
}
```

**File Too Large**

```json
{
  "error": "File too large. Maximum size is 50.0MB"
}
```

**Short Job Description**

```json
{
  "error": "Job description is too short"
}
```

**Analysis Failed**

```json
{
  "error": "Analysis failed: Ollama service not accessible"
}
```

---

## Best Practices

### Request Best Practices

1. **File Upload**

   - Use multipart form data for file uploads
   - Ensure PDF is valid and readable
   - Max file size: 50MB
   - Supported format: PDF only

2. **Job Description**

   - Provide complete job description
   - Minimum length: 50 characters
   - Include key requirements and responsibilities
   - Copy directly from job posting

3. **Company & Title**
   - Use actual company name for better context
   - Use exact job title from posting
   - Optional but recommended for analysis accuracy

### Response Handling

```python
response = requests.post(url, files=files, data=data)

if response.status_code == 200:
    result = response.json()
    if result['status'] == 'success':
        analysis = result['data']
        # Process analysis
    else:
        print(f"Error: {result['error']}")
else:
    print(f"HTTP Error: {response.status_code}")
    print(response.text)
```

### Timeout Handling

Analysis can take 20-40 seconds. Set appropriate timeouts:

```python
# Request timeout: 60 seconds
response = requests.post(
    url,
    files=files,
    data=data,
    timeout=60
)
```

---

## Data Types

### ATS Analysis Response

```typescript
interface AnalysisResult {
  status: "success" | "error";
  data: {
    company_name: string;
    job_title: string;
    ats_match_score: number; // 0-100
    missing_keywords: string[]; // Up to 10 items
    strengths: string[]; // Key resume strengths
    weaknesses: string[]; // Potential issues
    improvement_suggestions: string[]; // Actionable fixes
    final_summary: string; // Hiring readiness summary
  };
  error?: string;
}
```

---

## Performance

### Typical Response Times

| Operation      | Time              |
| -------------- | ----------------- |
| PDF extraction | 1-5 seconds       |
| LLM analysis   | 15-30 seconds     |
| **Total**      | **20-40 seconds** |

### Factors Affecting Speed

- **Model Used**: Mistral (faster) vs Llama3 (more accurate)
- **System RAM**: 8GB (slow) to 16GB+ (faster)
- **PDF Type**: Text-based (fast) vs Scanned (slower - needs OCR)
- **Document Length**: Longer processing on larger resumes

### Optimization Tips

1. Use faster model: `OLLAMA_MODEL=mistral`
2. Increase system RAM for better performance
3. Use text-based PDFs (avoid scanned documents)
4. Process resumes asynchronously in production

---

## CORS Configuration

API is CORS-enabled for web applications:

```javascript
fetch("http://localhost:5000/api/analyze", {
  method: "POST",
  body: formData,
  // CORS is automatically allowed
});
```

---

## Examples

### Batch Processing Multiple Resumes

```python
import requests
import json
from pathlib import Path

job_description = "Senior Python Engineer with 5+ years..."
company = "TechCorp"
title = "Senior Engineer"

resumes = list(Path("resumes").glob("*.pdf"))
results = []

for resume_path in resumes:
    with open(resume_path, 'rb') as f:
        files = {'resume': f}
        data = {
            'job_description': job_description,
            'company_name': company,
            'job_title': title
        }

        response = requests.post(
            'http://localhost:5000/api/analyze',
            files=files,
            data=data,
            timeout=60
        )

        if response.status_code == 200:
            results.append({
                'resume': resume_path.name,
                'analysis': response.json()
            })

# Save batch results
with open('batch_results.json', 'w') as f:
    json.dump(results, f, indent=2)

# Print summary
for r in sorted(results, key=lambda x: x['analysis']['data']['ats_match_score'], reverse=True):
    score = r['analysis']['data']['ats_match_score']
    print(f"{r['resume']}: {score}%")
```

### Web Form Integration

```html
<form id="analysisForm">
  <input type="file" name="resume" accept=".pdf" required />
  <textarea name="job_description" required></textarea>
  <input type="text" name="company_name" />
  <input type="text" name="job_title" />
  <button type="submit">Analyze Resume</button>
</form>

<script>
  document
    .getElementById("analysisForm")
    .addEventListener("submit", async (e) => {
      e.preventDefault();

      const formData = new FormData(e.target);
      const response = await fetch("http://localhost:5000/api/analyze", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();

      if (result.status === "success") {
        console.log("ATS Score:", result.data.ats_match_score);
        displayAnalysis(result.data);
      } else {
        console.error("Error:", result.error);
      }
    });
</script>
```

---

## API Versioning

Current API version: **1.0**

Future versions will maintain backward compatibility with existing endpoints.

---

## Support & Issues

If encountering issues:

1. Verify Ollama is running: `ollama list`
2. Check API health: `curl http://localhost:5000/api/health`
3. Check system status: `curl http://localhost:5000/api/status`
4. Review logs in terminal where API is running
5. See troubleshooting guide in [SETUP_GUIDE.md](SETUP_GUIDE.md#troubleshooting)

You are a senior Python AI engineer and system architect.

Your task is to help me design and implement a LOCAL AI Resume Analyzer
that runs fully offline using Python and Ollama (Llama 3 or Mistral).

Project Name:
Local AI Resume Analyzer

Project Overview:
The system is a privacy-first web application that analyzes resumes
against job descriptions to optimize for Applicant Tracking Systems (ATS).
All processing must run locally. No cloud APIs, no external data sharing.

User Inputs:

1. Company Name (text)
2. Job Title (text)
3. Job Description (long text)
4. Resume file (PDF upload)

Core Requirements:

- Extract text from PDF resumes
- If PDF is scanned, use OCR
- Analyze resume against job description using Ollama
- Return ATS-focused feedback only
- Ensure zero data leaves the local machine

AI Analysis Tasks:

- Calculate ATS match score (0–100%)
- Identify missing or weak keywords
- Detect ATS risks (formatting, structure, wording)
- List resume strengths for the role
- Provide clear improvement suggestions
- Output a short hiring readiness summary

Technical Constraints:

- Python backend
- Use pdfplumber for text-based PDFs
- Use pytesseract ONLY if OCR is needed
- Use Ollama via local CLI (no HTTP cloud calls)
- Models: llama3 or mistral
- Clean, modular code structure

Output Format (STRICT):

- ATS Match Score:
- Missing Keywords:
- Strengths:
- Weaknesses:
- Improvement Suggestions:
- Final Summary:

Rules:

- Be concise and professional
- Focus on ATS optimization
- Do NOT rewrite the full resume
- Use bullet points
- Avoid generic advice
- Assume real hiring standards

Now:

1. Propose the system architecture
2. Suggest the best Python libraries
3. Design the prompt structure for Ollama
4. Provide example Python code snippets
5. Recommend a scalable project folder structure

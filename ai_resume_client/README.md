# AI Resume Analyzer Client

A modern, clean Vue3 application for analyzing resumes against job descriptions using AI.

## Features

- 📄 **PDF Resume Upload** - Drag and drop or select your resume
- 🎯 **ATS Score Analysis** - Get instant compatibility score with job descriptions
- 🔑 **Missing Keywords** - Identify keywords to add for better ATS matching
- 🎨 **Modern UI/UX** - Smooth animations and responsive design
- 📱 **Mobile Friendly** - Works perfectly on all devices

## Tech Stack

- **Vue 3** - Progressive JavaScript framework
- **Axios** - HTTP client for API requests
- **Vite** - Next generation frontend tooling
- **CSS3** - Modern styling with animations

## Installation

```bash
# Install dependencies
npm install
```

## Development

```bash
# Start dev server (opens at http://localhost:5173)
npm run dev
```

## Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## API Specification

The client communicates with a backend API endpoint:

**Endpoint:** `POST http://localhost:5000/api/analyze`

**Request Body:**

- `resume` (file) - PDF file of the resume
- `job_description` (string) - The job description text
- `company_name` (string) - Company name
- `job_title` (string) - Job title

**Response:**

```json
{
  "data": {
    "ats_match_score": 85,
    "missing_keywords": ["Kubernetes", "Docker", "CI/CD"],
    "summary": "Your resume shows strong alignment with the position..."
  }
}
```

## Project Structure

```
src/
├── main.js              # Application entry point
├── App.vue              # Root component
└── components/
    └── ResumeAnalyzer.vue   # Main analyzer component
```

## Features Details

### Resume Upload

- Supports PDF files only
- Maximum file size: 10MB
- Automatic validation with user feedback

### Analysis Results

- **ATS Match Score** - Visual circular progress indicator
- **Quality Assessment** - Contextual feedback based on score
- **Missing Keywords** - Animated tag display with suggestions
- **Job Information** - Display of analyzed company and position

### Responsive Design

- Optimized for desktop, tablet, and mobile
- Smooth transitions and animations
- Accessible form controls

## Error Handling

- File validation (PDF only, size limit)
- API error handling with user-friendly messages
- Loading states during analysis
- Form validation before submission

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Android)

---

Made with ❤️ for modern resume optimization

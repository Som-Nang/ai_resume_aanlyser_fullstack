<template>
  <div class="analyzer-container">
    <div v-if="!showResults" class="form-section">
      <div class="header">
        <h1 class="title">AI Resume Analyzer</h1>
        <p class="subtitle">
          Match your resume against job descriptions with AI
        </p>
      </div>

      <form @submit.prevent="handleSubmit" class="form">
        <!-- Resume Upload -->
        <div class="form-group">
          <label for="resume" class="label">Upload Resume (PDF)</label>
          <div class="file-input-wrapper">
            <input
              id="resume"
              ref="fileInput"
              type="file"
              accept=".pdf"
              @change="handleFileChange"
              class="file-input"
              required
            />
            <div class="file-input-display">
              <svg
                class="upload-icon"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
              >
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                <polyline points="17 8 12 3 7 8"></polyline>
                <line x1="12" y1="3" x2="12" y2="15"></line>
              </svg>
              <span class="file-name">{{ fileName || 'Choose PDF file' }}</span>
            </div>
          </div>
          <p class="input-hint">Supported format: PDF only</p>
        </div>

        <!-- Company Name -->
        <div class="form-group">
          <label for="company_name" class="label">Company Name</label>
          <input
            id="company_name"
            v-model="formData.company_name"
            type="text"
            placeholder="e.g., Acme Corp"
            class="input"
            required
          />
        </div>

        <!-- Job Title -->
        <div class="form-group">
          <label for="job_title" class="label">Job Title</label>
          <input
            id="job_title"
            v-model="formData.job_title"
            type="text"
            placeholder="e.g., Senior Engineer"
            class="input"
            required
          />
        </div>

        <!-- Job Description -->
        <div class="form-group">
          <label for="job_description" class="label">Job Description</label>
          <textarea
            id="job_description"
            v-model="formData.job_description"
            placeholder="Paste the job description here..."
            class="textarea"
            rows="8"
            required
          ></textarea>
        </div>

        <!-- Submit Button -->
        <button
          type="submit"
          class="btn btn-primary"
          :disabled="isLoading"
          :class="{ 'is-loading': isLoading }"
        >
          <span v-if="isLoading" class="spinner"></span>
          <span>{{ isLoading ? 'Analyzing...' : 'Analyze Resume' }}</span>
        </button>

        <!-- Error Message -->
        <div v-if="error" class="error-message" :class="{ show: error }">
          <svg class="error-icon" viewBox="0 0 24 24" fill="currentColor">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="12" y1="8" x2="12" y2="12"></line>
            <line x1="12" y1="16" x2="12.01" y2="16"></line>
          </svg>
          {{ error }}
        </div>
      </form>
    </div>

    <!-- Results Section -->
    <div v-else class="results-section">
      <button @click="resetForm" class="btn-back">
        <svg
          class="back-icon"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
        >
          <path d="M19 12H5M12 19l-7-7 7-7"></path>
        </svg>
        Back
      </button>

      <div class="results-header">
        <h2 class="results-title">Analysis Results</h2>
      </div>

      <!-- Header Card with Company and Position -->
      <div class="header-card">
        <div class="header-content">
          <div class="job-details">
            <h3 class="job-company">
              {{ results.company_name || formData.company_name }}
            </h3>
            <p class="job-position">
              {{ results.job_title || formData.job_title }}
            </p>
          </div>
          <div class="quick-score">
            <span
              class="score-badge"
              :class="`badge-${getScoreClass(results.ats_match_score)}`"
            >
              {{ results.ats_match_score }}%
            </span>
          </div>
        </div>
      </div>

      <!-- ATS Score Card -->
      <div class="score-card">
        <div class="score-content">
          <div class="score-display">
            <div class="score-circle">
              <svg class="score-svg" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="45" class="score-bg"></circle>
                <circle
                  cx="50"
                  cy="50"
                  r="45"
                  class="score-progress"
                  :style="{ '--score-percentage': results.ats_match_score }"
                ></circle>
              </svg>
              <div class="score-value">
                <span class="percentage">{{ results.ats_match_score }}%</span>
                <span class="label">ATS Match</span>
              </div>
            </div>
            <div class="score-info">
              <h3>Resume Quality Score</h3>
              <p
                :class="`score-description ${getScoreClass(
                  results.ats_match_score
                )}`"
              >
                {{ getScoreDescription(results.ats_match_score) }}
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Executive Summary -->
      <div v-if="results.final_summary" class="summary-card">
        <div class="summary-header">
          <svg
            class="summary-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
          >
            <path
              d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"
            ></path>
            <polyline points="13 2 13 9 20 9"></polyline>
          </svg>
          <h3 class="card-title">Executive Summary</h3>
        </div>
        <p class="summary-text">{{ results.final_summary }}</p>
      </div>

      <!-- Strengths Section -->
      <div
        v-if="results.strengths && results.strengths.length > 0"
        class="strengths-card"
      >
        <div class="section-header strengths-header">
          <svg class="section-icon" viewBox="0 0 24 24" fill="currentColor">
            <path
              d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"
            ></path>
          </svg>
          <h3 class="card-title">Strengths</h3>
        </div>
        <div class="items-grid">
          <div
            v-for="(strength, index) in results.strengths"
            :key="`strength-${index}`"
            class="item-card strength-item"
            :style="{ '--delay': `${index * 0.1}s` }"
          >
            <div class="item-icon strength-icon">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path
                  d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"
                ></path>
              </svg>
            </div>
            <p class="item-text">{{ strength }}</p>
          </div>
        </div>
      </div>

      <!-- Weaknesses Section -->
      <div
        v-if="results.weaknesses && results.weaknesses.length > 0"
        class="weaknesses-card"
      >
        <div class="section-header weaknesses-header">
          <svg class="section-icon" viewBox="0 0 24 24" fill="currentColor">
            <path
              d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"
            ></path>
          </svg>
          <h3 class="card-title">Areas for Improvement</h3>
        </div>
        <div class="items-grid">
          <div
            v-for="(weakness, index) in results.weaknesses"
            :key="`weakness-${index}`"
            class="item-card weakness-item"
            :style="{ '--delay': `${index * 0.1}s` }"
          >
            <div class="item-icon weakness-icon">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path
                  d="M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z"
                ></path>
              </svg>
            </div>
            <p class="item-text">{{ weakness }}</p>
          </div>
        </div>
      </div>

      <!-- Missing Keywords -->
      <div
        v-if="results.missing_keywords && results.missing_keywords.length > 0"
        class="keywords-card"
      >
        <div class="section-header keywords-header">
          <svg class="section-icon" viewBox="0 0 24 24" fill="currentColor">
            <path
              d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"
            ></path>
          </svg>
          <h3 class="card-title">Missing Keywords</h3>
        </div>
        <p class="card-subtitle">
          Add these keywords to improve your ATS score
        </p>
        <div class="keywords-list">
          <span
            v-for="(keyword, index) in results.missing_keywords"
            :key="`keyword-${index}`"
            class="keyword-tag"
            :style="{ '--delay': `${index * 0.05}s` }"
          >
            {{ keyword }}
          </span>
        </div>
      </div>

      <!-- Improvement Suggestions -->
      <div
        v-if="
          results.improvement_suggestions &&
          results.improvement_suggestions.length > 0
        "
        class="suggestions-card"
      >
        <div class="section-header suggestions-header">
          <svg class="section-icon" viewBox="0 0 24 24" fill="currentColor">
            <path
              d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm3.5-9c.83 0 1.5-.67 1.5-1.5S16.33 8 15.5 8 14 8.67 14 9.5s.67 1.5 1.5 1.5zm-7 0c.83 0 1.5-.67 1.5-1.5S9.33 8 8.5 8 7 8.67 7 9.5 7.67 11 8.5 11zm3.5 6.5c2.33 0 4.31-1.46 5.11-3.5H6.89c.8 2.04 2.78 3.5 5.11 3.5z"
            ></path>
          </svg>
          <h3 class="card-title">Improvement Suggestions</h3>
        </div>
        <div class="suggestions-list">
          <div
            v-for="(suggestion, index) in results.improvement_suggestions"
            :key="`suggestion-${index}`"
            class="suggestion-item"
            :style="{ '--delay': `${index * 0.1}s` }"
          >
            <div class="suggestion-number">{{ index + 1 }}</div>
            <div class="suggestion-content">
              <p class="suggestion-text">{{ suggestion }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import axios from 'axios';

const fileInput = ref(null);
const fileName = ref('');
const isLoading = ref(false);
const showResults = ref(false);
const error = ref('');

const formData = ref({
  company_name: '',
  job_title: '',
  job_description: '',
  resume: null,
});

const results = ref({
  ats_match_score: 0,
  missing_keywords: [],
  final_summary: '',
  company_name: '',
  job_title: '',
  strengths: [],
  weaknesses: [],
  improvement_suggestions: [],
});

const handleFileChange = (event) => {
  const file = event.target.files?.[0];
  if (file) {
    if (file.type !== 'application/pdf') {
      error.value = 'Please select a PDF file';
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      error.value = 'File size must be less than 10MB';
      return;
    }
    formData.value.resume = file;
    fileName.value = file.name;
    error.value = '';
  }
};

const handleSubmit = async () => {
  if (!formData.value.resume) {
    error.value = 'Please select a resume file';
    return;
  }

  error.value = '';
  isLoading.value = true;

  try {
    const form = new FormData();
    form.append('resume', formData.value.resume);
    form.append('job_description', formData.value.job_description);
    form.append('company_name', formData.value.company_name);
    form.append('job_title', formData.value.job_title);

    const response = await axios.post(
      'http://localhost:5000/api/analyze',
      form,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );

    if (response.data && response.data.data) {
      results.value = {
        ats_match_score: response.data.data.ats_match_score || 0,
        missing_keywords: response.data.data.missing_keywords || [],
        final_summary: response.data.data.final_summary || '',
        company_name: response.data.data.company_name || '',
        job_title: response.data.data.job_title || '',
        strengths: response.data.data.strengths || [],
        weaknesses: response.data.data.weaknesses || [],
        improvement_suggestions:
          response.data.data.improvement_suggestions || [],
      };
      showResults.value = true;
    }
  } catch (err) {
    error.value =
      err.response?.data?.message ||
      'Failed to analyze resume. Please try again.';
    console.error('API Error:', err);
  } finally {
    isLoading.value = false;
  }
};

const resetForm = () => {
  formData.value = {
    company_name: '',
    job_title: '',
    job_description: '',
    resume: null,
  };
  fileName.value = '';
  showResults.value = false;
  error.value = '';
  if (fileInput.value) {
    fileInput.value.value = '';
  }
};

const getScoreClass = (score) => {
  if (score >= 80) return 'excellent';
  if (score >= 60) return 'good';
  if (score >= 40) return 'fair';
  return 'poor';
};

const getScoreDescription = (score) => {
  if (score >= 80)
    return 'Excellent match! Your resume aligns very well with this position.';
  if (score >= 60)
    return 'Good match. Consider adding the missing keywords to improve further.';
  if (score >= 40)
    return 'Fair match. Review the suggestions and update your resume accordingly.';
  return 'Needs improvement. Focus on adding the recommended keywords and skills.';
};
</script>

<style scoped>
.analyzer-container {
  animation: fadeIn 0.6s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Form Section */
.form-section {
  background: white;
  border-radius: 20px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideUp 0.6s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.header {
  text-align: center;
  margin-bottom: 40px;
}

.title {
  font-size: 32px;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 10px;
}

.subtitle {
  font-size: 16px;
  color: #718096;
}

/* Form Groups */
.form-group {
  margin-bottom: 28px;
  animation: slideInUp 0.6s ease-out;
  animation-fill-mode: both;
}

.form-group:nth-child(1) {
  animation-delay: 0.1s;
}
.form-group:nth-child(2) {
  animation-delay: 0.2s;
}
.form-group:nth-child(3) {
  animation-delay: 0.3s;
}
.form-group:nth-child(4) {
  animation-delay: 0.4s;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(15px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.label {
  display: block;
  margin-bottom: 10px;
  font-weight: 600;
  color: #2d3748;
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.input,
.textarea {
  width: 100%;
  padding: 14px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  font-family: inherit;
  transition: all 0.3s ease;
  background: #f7fafc;
}

.input:focus,
.textarea:focus {
  outline: none;
  border-color: #2d2d2d;
  background: white;
  box-shadow: 0 0 0 3px rgba(45, 45, 45, 0.1);
}

.textarea {
  resize: vertical;
  min-height: 120px;
}

.input-hint {
  font-size: 12px;
  color: #a0aec0;
  margin-top: 6px;
}

/* File Input */
.file-input-wrapper {
  position: relative;
}

.file-input {
  position: absolute;
  opacity: 0;
  width: 100%;
  height: 100%;
  cursor: pointer;
}

.file-input-display {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: 2px dashed #cbd5e0;
  border-radius: 10px;
  background: #f7fafc;
  cursor: pointer;
  transition: all 0.3s ease;
}

.file-input-wrapper:hover .file-input-display {
  border-color: #2d2d2d;
  background: white;
  box-shadow: 0 0 0 3px rgba(45, 45, 45, 0.1);
}

.upload-icon {
  width: 20px;
  height: 20px;
  color: #2d2d2d;
  flex-shrink: 0;
}

.file-name {
  color: #2d3748;
  font-size: 14px;
}

/* Buttons */
.btn {
  padding: 14px 32px;
  border: none;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.btn-primary {
  width: 100%;
  background: linear-gradient(135deg, #2d2d2d 0%, #1a1a1a 100%);
  color: white;
  margin-top: 10px;
  animation: slideInUp 0.6s ease-out 0.5s both;
  border: 2px solid #ffffff;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(45, 45, 45, 0.5);
  background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%);
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-primary.is-loading {
  position: relative;
}

.spinner {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Error Message */
.error-message {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  background: #fed7d7;
  border: 2px solid #fc8181;
  border-radius: 10px;
  color: #c53030;
  font-size: 14px;
  margin-top: 16px;
  animation: slideInUp 0.3s ease-out;
}

.error-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

/* Results Section */
.results-section {
  animation: fadeIn 0.6s ease-out;
}

.btn-back {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: rgba(255, 255, 255, 0.2);
  border: 2px solid white;
  border-radius: 10px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 30px;
}

.btn-back:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateX(-4px);
}

.back-icon {
  width: 20px;
  height: 20px;
}

.results-header {
  text-align: center;
  margin-bottom: 40px;
}

.results-title {
  font-size: 28px;
  font-weight: 700;
  color: white;
}

/* Results Section */
.results-section {
  animation: fadeIn 0.6s ease-out;
}

.btn-back {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: rgba(255, 255, 255, 0.2);
  border: 2px solid white;
  border-radius: 10px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 30px;
}

.btn-back:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateX(-4px);
}

.back-icon {
  width: 20px;
  height: 20px;
}

.results-header {
  text-align: center;
  margin-bottom: 40px;
}

.results-title {
  font-size: 28px;
  font-weight: 700;
  color: white;
}

/* Header Card */
.header-card {
  background: white;
  border-radius: 16px;
  padding: 24px 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.6s ease-out;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

@media (max-width: 600px) {
  .header-content {
    flex-direction: column;
    gap: 20px;
  }
}

.job-details {
  flex: 1;
}

.job-company {
  font-size: 20px;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 4px;
}

.job-position {
  font-size: 14px;
  color: #718096;
  font-weight: 500;
}

.quick-score {
  display: flex;
  align-items: center;
}

.score-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 80px;
  height: 80px;
  border-radius: 50%;
  font-size: 24px;
  font-weight: 700;
  color: white;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
}

.score-badge.badge-excellent {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}

.score-badge.badge-good {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
}

.score-badge.badge-fair {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.score-badge.badge-poor {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

/* Score Card */
.score-card {
  background: white;
  border-radius: 16px;
  padding: 40px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.6s ease-out 0.1s both;
}

.score-content {
  display: flex;
  gap: 40px;
  align-items: center;
}

@media (max-width: 768px) {
  .score-card {
    padding: 30px;
  }

  .score-content {
    flex-direction: column;
    gap: 30px;
  }
}

.score-display {
  display: flex;
  gap: 30px;
  align-items: center;
  flex: 1;
}

@media (max-width: 600px) {
  .score-display {
    flex-direction: column;
  }
}

.score-circle {
  position: relative;
  width: 140px;
  height: 140px;
  flex-shrink: 0;
}

.score-svg {
  width: 100%;
  height: 100%;
  transform: rotate(-90deg);
}

.score-bg {
  fill: none;
  stroke: #e2e8f0;
  stroke-width: 8;
}

.score-progress {
  fill: none;
  stroke: url(#scoreGradient);
  stroke-width: 8;
  stroke-linecap: round;
  stroke-dasharray: 283;
  stroke-dashoffset: calc(283 - (283 * var(--score-percentage)) / 100);
  transition: stroke-dashoffset 1.5s ease-out;
}

.score-value {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.percentage {
  font-size: 32px;
  font-weight: 700;
  color: #1a202c;
}

.label {
  font-size: 12px;
  color: #718096;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.score-info {
  flex: 1;
}

.score-info h3 {
  font-size: 20px;
  font-weight: 700;
  color: #1a202c;
  margin-bottom: 12px;
}

.score-description {
  font-size: 15px;
  color: #4a5568;
  line-height: 1.6;
}

.score-description.excellent {
  color: #059669;
  font-weight: 500;
}

.score-description.good {
  color: #2563eb;
  font-weight: 500;
}

.score-description.fair {
  color: #d97706;
  font-weight: 500;
}

.score-description.poor {
  color: #dc2626;
  font-weight: 500;
}

/* Summary Card */
.summary-card {
  background: white;
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.6s ease-out 0.2s both;
  border-left: 4px solid #2d2d2d;
}

.summary-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.summary-icon {
  width: 24px;
  height: 24px;
  color: #2d2d2d;
  flex-shrink: 0;
}

.summary-text {
  font-size: 15px;
  color: #4a5568;
  line-height: 1.8;
  font-weight: 500;
}

/* Section Headers */
.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.section-icon {
  width: 24px;
  height: 24px;
  flex-shrink: 0;
}

.strengths-header .section-icon {
  color: #2d2d2d;
}

.weaknesses-header .section-icon {
  color: #666666;
}

.keywords-header .section-icon {
  color: #2d2d2d;
}

.suggestions-header .section-icon {
  color: #555555;
}

/* Strengths and Weaknesses Cards */
.strengths-card,
.weaknesses-card {
  background: white;
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.6s ease-out;
  animation-fill-mode: both;
}

.strengths-card {
  animation-delay: 0.3s;
  border-top: 4px solid #2d2d2d;
}

.weaknesses-card {
  animation-delay: 0.4s;
  border-top: 4px solid #666666;
}

.card-title {
  font-size: 18px;
  font-weight: 700;
  color: #1a202c;
  margin: 0;
}

.card-subtitle {
  font-size: 14px;
  color: #718096;
  margin-bottom: 20px;
}

/* Items Grid */
.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}

@media (max-width: 768px) {
  .items-grid {
    grid-template-columns: 1fr;
  }
}

.item-card {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: #f7fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  transition: all 0.3s ease;
  animation: slideInUp 0.5s ease-out;
  animation-fill-mode: both;
  animation-delay: var(--delay);
}

.item-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
}

.strength-item:hover {
  border-color: #2d2d2d;
  background: #f5f5f5;
}

.weakness-item:hover {
  border-color: #666666;
  background: #f9f9f9;
}

.item-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border-radius: 50%;
}

.strength-icon {
  background: #e8e8e8;
  color: #2d2d2d;
}

.weakness-icon {
  background: #e0e0e0;
  color: #666666;
}

.item-icon svg {
  width: 16px;
  height: 16px;
}

.item-text {
  font-size: 14px;
  color: #2d3748;
  margin: 0;
  line-height: 1.5;
}

/* Keywords Card */
.keywords-card {
  background: white;
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.6s ease-out 0.5s both;
  border-top: 4px solid #2d2d2d;
}

.keywords-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.keyword-tag {
  display: inline-block;
  padding: 8px 16px;
  background: linear-gradient(135deg, #2d2d2d 0%, #1a1a1a 100%);
  color: white;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  animation: scaleIn 0.4s ease-out;
  animation-fill-mode: both;
  animation-delay: var(--delay);
  transition: all 0.3s ease;
}

.keyword-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(45, 45, 45, 0.4);
}

@keyframes scaleIn {
  from {
    opacity: 0;
    transform: scale(0.8);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

/* Suggestions Card */
.suggestions-card {
  background: white;
  border-radius: 16px;
  padding: 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.6s ease-out 0.6s both;
  border-top: 4px solid #555555;
}

.suggestions-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestion-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: #f7fafc;
  border-radius: 12px;
  border-left: 4px solid #555555;
  animation: slideInUp 0.5s ease-out;
  animation-fill-mode: both;
  animation-delay: var(--delay);
}

.suggestion-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  min-width: 32px;
  background: linear-gradient(135deg, #2d2d2d 0%, #1a1a1a 100%);
  color: white;
  border-radius: 50%;
  font-weight: 700;
  font-size: 14px;
}

.suggestion-content {
  flex: 1;
  display: flex;
  align-items: center;
}

.suggestion-text {
  font-size: 14px;
  color: #2d3748;
  margin: 0;
  line-height: 1.6;
}

/* Animation Delays */
@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(15px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Responsive */
@media (max-width: 768px) {
  .score-card {
    padding: 30px 20px;
  }

  .summary-card,
  .strengths-card,
  .weaknesses-card,
  .keywords-card,
  .suggestions-card {
    padding: 20px;
  }

  .header-card {
    padding: 20px;
  }
}
</style>

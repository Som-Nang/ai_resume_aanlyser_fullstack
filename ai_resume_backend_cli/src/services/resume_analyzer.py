"""
Resume Analyzer Service
Analyzes resume against job description using Ollama
"""

import json
import re
import logging
from typing import Dict, List, Any
from src.services.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class ResumeAnalyzer:
    """Analyze resume against job description for ATS optimization"""

    def __init__(self, ollama_model: str = "llama3"):
        """
        Initialize analyzer with Ollama client
        
        Args:
            ollama_model: Model to use for analysis
        """
        self.ollama = OllamaClient(model=ollama_model)
        self.output_format = """
[ATS_MATCH_SCORE]
[MISSING_KEYWORDS]
[STRENGTHS]
[WEAKNESSES]
[IMPROVEMENT_SUGGESTIONS]
[FINAL_SUMMARY]
"""

    def analyze(
        self,
        resume_text: str,
        job_description: str,
        company_name: str,
        job_title: str
    ) -> Dict[str, Any]:
        """
        Analyze resume against job description
        
        Args:
            resume_text: Extracted resume text
            job_description: Full job description
            company_name: Company name
            job_title: Job title
            
        Returns:
            Analysis results with ATS score and recommendations
        """
        try:
            # Generate analysis prompt
            prompt = self._build_analysis_prompt(
                resume_text,
                job_description,
                company_name,
                job_title
            )
            
            # Get analysis from Ollama
            response = self.ollama.generate(prompt)
            
            # Parse response
            analysis = self._parse_response(response)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            raise

    def _build_analysis_prompt(
        self,
        resume_text: str,
        job_description: str,
        company_name: str,
        job_title: str
    ) -> str:
        """Build the analysis prompt for Ollama"""
        
        system_prompt = """You are an expert ATS (Applicant Tracking System) specialist 
with 15+ years of recruiting experience. Your task is to analyze a resume against a job 
description and provide ATS-focused feedback.

STRICT RULES:
1. Be concise and professional
2. Focus ONLY on ATS optimization
3. Do NOT rewrite the full resume
4. Use bullet points for all lists
5. Provide actionable feedback
6. Assume real hiring standards

ALWAYS output in this EXACT format:
ATS_MATCH_SCORE: [0-100]%
MISSING_KEYWORDS:
- keyword1
- keyword2
- keyword3
STRENGTHS:
- strength1
- strength2
- strength3
WEAKNESSES:
- weakness1
- weakness2
- weakness3
IMPROVEMENT_SUGGESTIONS:
- suggestion1
- suggestion2
- suggestion3
FINAL_SUMMARY: [2-3 sentences max]

Important: Each section header must be on its own line, followed by bullet points on new lines starting with "- "."""

        user_prompt = f"""Analyze this resume for the position below:

COMPANY: {company_name}
JOB TITLE: {job_title}

JOB DESCRIPTION:
{job_description[:2000]}

RESUME:
{resume_text[:20000]}

Provide ATS analysis in the specified format."""

        return f"{system_prompt}\n\n{user_prompt}"

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """
        Parse Ollama response into structured format
        
        Args:
            response: Raw response from Ollama
            
        Returns:
            Structured analysis dictionary
        """
        result = {
            "ats_match_score": 0,
            "missing_keywords": [],
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [],
            "final_summary": ""
        }
        
        try:
            lines = response.split('\n')
            current_section = None
            summary_lines = []
            
            for i, line in enumerate(lines):
                original_line = line
                line = line.strip()
                if not line:
                    continue
                
                # Detect section headers (case-insensitive)
                if "ATS_MATCH_SCORE:" in line.upper():
                    current_section = "ats_match_score"
                    score_text = re.sub(r'ATS_MATCH_SCORE:\s*', '', line, flags=re.IGNORECASE).strip()
                    score_match = re.search(r'\d+', score_text)
                    if score_match:
                        result["ats_match_score"] = int(score_match.group())
                    continue
                
                elif "MISSING_KEYWORDS:" in line.upper():
                    current_section = "missing_keywords"
                    continue
                
                elif "STRENGTHS:" in line.upper():
                    current_section = "strengths"
                    continue
                
                elif "WEAKNESSES:" in line.upper():
                    current_section = "weaknesses"
                    continue
                
                elif "IMPROVEMENT_SUGGESTIONS:" in line.upper():
                    current_section = "improvement_suggestions"
                    continue
                
                elif "FINAL_SUMMARY:" in line.upper():
                    current_section = "final_summary"
                    summary_text = re.sub(r'FINAL_SUMMARY:\s*', '', line, flags=re.IGNORECASE).strip()
                    if summary_text:
                        summary_lines.append(summary_text)
                    continue
                
                # Extract content based on current section
                if current_section and current_section != "final_summary":
                    # Match various bullet formats: -, *, •, numbers (1., 2., etc.)
                    bullet_match = re.match(r'^[\s]*[-*•]\s+(.+)$', original_line)
                    if not bullet_match:
                        bullet_match = re.match(r'^[\s]*\d+[\.\)]\s+(.+)$', original_line)
                    
                    if bullet_match:
                        bullet_text = bullet_match.group(1).strip()
                        if bullet_text and isinstance(result[current_section], list):
                            result[current_section].append(bullet_text)
                    elif current_section == "ats_match_score" and line and not any(sep in line for sep in [':', '-', '*', '•']):
                        # Try to extract score from non-formatted line
                        score_match = re.search(r'\d+', line)
                        if score_match and result["ats_match_score"] == 0:
                            result["ats_match_score"] = int(score_match.group())
                
                elif current_section == "final_summary":
                    if line and not re.match(r'^(MISSING|STRENGTHS|WEAKNESSES|IMPROVEMENT|ATS_MATCH)', line.upper()):
                        summary_lines.append(line)
            
            # Join summary lines
            if summary_lines:
                result["final_summary"] = " ".join(summary_lines).strip()
        
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            logger.error(f"Response content: {response[:500]}")
            result["final_summary"] = response[:500]  # Fallback to raw response
        
        return result

    def validate_inputs(
        self,
        resume_text: str,
        job_description: str
    ) -> bool:
        """
        Validate input lengths and content
        
        Args:
            resume_text: Resume text
            job_description: Job description text
            
        Returns:
            True if inputs are valid
        """
        if not resume_text or len(resume_text.strip()) < 100:
            logger.error("Resume text is too short")
            return False
        
        if not job_description or len(job_description.strip()) < 100:
            logger.error("Job description is too short")
            return False
        
        return True

"""
Flask API Routes
Main application endpoints for resume analysis
"""

from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import logging
import os

from src.core.pdf_extractor import PDFExtractor
from src.services.resume_analyzer import ResumeAnalyzer

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/api')

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "message": "Local AI Resume Analyzer is running"
    }), 200


@api_bp.route('/analyze', methods=['POST'])
def analyze_resume():
    """
    Main analysis endpoint
    
    Expects:
        - resume (file): PDF resume file
        - job_description (form): Job description text
        - company_name (form): Company name
        - job_title (form): Job title
    """
    try:
        # Validate request
        if 'resume' not in request.files:
            return jsonify({"error": "No resume file provided"}), 400
        
        file = request.files['resume']
        job_description = request.form.get('job_description')
        company_name = request.form.get('company_name', 'Unknown Company')
        job_title = request.form.get('job_title', 'Unknown Position')
        
        # Validate inputs
        if not file or file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "Only PDF files are allowed"}), 400
        
        if not job_description or len(job_description.strip()) < 50:
            return jsonify({"error": "Job description is too short"}), 400
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        file.save(filepath)
        
        try:
            # Extract text from PDF
            logger.info(f"Extracting text from {filename}")
            extractor = PDFExtractor()
            resume_text = extractor.extract_text(filepath)
            
            # Analyze resume
            logger.info(f"Analyzing resume for {company_name} - {job_title}")
            analyzer = ResumeAnalyzer()
            
            if not analyzer.validate_inputs(resume_text, job_description):
                return jsonify({"error": "Resume or job description is too short"}), 400
            
            analysis = analyzer.analyze(
                resume_text=resume_text,
                job_description=job_description,
                company_name=company_name,
                job_title=job_title
            )
            
            return jsonify({
                "status": "success",
                "data": {
                    "company_name": company_name,
                    "job_title": job_title,
                    "ats_match_score": analysis.get("ats_match_score", 0),
                    "missing_keywords": analysis.get("missing_keywords", []),
                    "strengths": analysis.get("strengths", []),
                    "weaknesses": analysis.get("weaknesses", []),
                    "improvement_suggestions": analysis.get("improvement_suggestions", []),
                    "final_summary": analysis.get("final_summary", "")
                }
            }), 200
        
        finally:
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Cleaned up temporary file: {filename}")
    
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500


@api_bp.route('/status', methods=['GET'])
def get_status():
    """
    Get system status
    
    Returns:
        - Ollama connection status
        - Available models
        - System health
    """
    try:
        from src.services.ollama_client import OllamaClient
        
        ollama = OllamaClient()
        is_healthy = ollama._check_ollama_health()
        model_available = ollama.is_model_available()
        
        return jsonify({
            "ollama_running": is_healthy,
            "model_available": model_available,
            "model_name": ollama.model
        }), 200
    
    except Exception as e:
        logger.error(f"Status check error: {e}")
        return jsonify({
            "ollama_running": False,
            "error": str(e)
        }), 200


@api_bp.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({
        "error": f"File too large. Maximum size is {MAX_FILE_SIZE / 1024 / 1024}MB"
    }), 413


@api_bp.errorhandler(500)
def internal_error(error):
    """Handle internal server error"""
    logger.error(f"Internal error: {error}")
    return jsonify({
        "error": "Internal server error"
    }), 500

"""
Main Flask Application
Local AI Resume Analyzer
"""

from flask import Flask, render_template
from flask_cors import CORS
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Create and configure Flask application"""
    
    app = Flask(__name__)
    
    # Configuration
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['JSON_SORT_KEYS'] = False
    
    # Enable CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Create uploads directory
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from src.api.routes import api_bp
    app.register_blueprint(api_bp)
    
    # Home route (if using HTML UI)
    @app.route('/')
    def index():
        """Home page"""
        return {
            "message": "Local AI Resume Analyzer API",
            "endpoints": {
                "analyze": "/api/analyze (POST)",
                "health": "/api/health (GET)",
                "status": "/api/status (GET)"
            }
        }
    
    @app.route('/docs')
    def docs():
        """API documentation"""
        return """
        <html>
        <head>
            <title>Resume Analyzer API Docs</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                h1 { color: #333; }
                .endpoint { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }
                code { background: #eee; padding: 2px 5px; border-radius: 3px; }
            </style>
        </head>
        <body>
            <h1>Local AI Resume Analyzer API</h1>
            
            <h2>Endpoints</h2>
            
            <div class="endpoint">
                <h3>POST /api/analyze</h3>
                <p>Analyze a resume against a job description</p>
                <p><strong>Parameters:</strong></p>
                <ul>
                    <li><code>resume</code> (file): PDF resume file</li>
                    <li><code>job_description</code> (text): Job description</li>
                    <li><code>company_name</code> (text): Company name</li>
                    <li><code>job_title</code> (text): Job title</li>
                </ul>
                <p><strong>Response:</strong> JSON with ATS analysis results</p>
            </div>
            
            <div class="endpoint">
                <h3>GET /api/health</h3>
                <p>Health check endpoint</p>
                <p><strong>Response:</strong> System health status</p>
            </div>
            
            <div class="endpoint">
                <h3>GET /api/status</h3>
                <p>Get system status (Ollama availability, model status)</p>
                <p><strong>Response:</strong> System and Ollama status</p>
            </div>
        </body>
        </html>
        """
    
    logger.info("Flask application initialized successfully")
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)

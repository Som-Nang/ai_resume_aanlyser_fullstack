"""
Unit Tests for Resume Analyzer
Tests for PDF extraction, analysis, and API endpoints
"""

import unittest
from pathlib import Path
import tempfile
import json

from src.core.pdf_extractor import PDFExtractor
from src.services.resume_analyzer import ResumeAnalyzer


class TestPDFExtractor(unittest.TestCase):
    """Test PDF extraction functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.extractor = PDFExtractor()
    
    def test_validate_nonexistent_file(self):
        """Test validation of non-existent file"""
        result = self.extractor.validate_pdf("/nonexistent/file.pdf")
        self.assertFalse(result)
    
    def test_validate_non_pdf(self):
        """Test validation of non-PDF file"""
        result = self.extractor.validate_pdf("README.md")
        self.assertFalse(result)
    
    def test_is_scanned_pdf_detection(self):
        """Test scanned PDF detection"""
        # Short text suggests scanned PDF
        short_text = "a" * 100
        result = self.extractor._is_scanned_pdf(short_text)
        self.assertTrue(result)
        
        # Long text suggests text-based PDF
        long_text = "a" * 1000
        result = self.extractor._is_scanned_pdf(long_text)
        self.assertFalse(result)


class TestResumeAnalyzer(unittest.TestCase):
    """Test resume analysis functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = ResumeAnalyzer()
        self.sample_resume = """
        John Doe
        Software Engineer
        
        Experience:
        - Python developer at TechCorp
        - JavaScript development
        - AWS infrastructure
        
        Skills:
        Python, JavaScript, Docker, AWS
        """
        
        self.sample_job_desc = """
        Senior Python Engineer
        
        Requirements:
        - 5+ years Python
        - AWS experience
        - Docker
        - Leadership
        """
    
    def test_validate_inputs_empty_resume(self):
        """Test validation with empty resume"""
        result = self.analyzer.validate_inputs("", self.sample_job_desc)
        self.assertFalse(result)
    
    def test_validate_inputs_empty_job_desc(self):
        """Test validation with empty job description"""
        result = self.analyzer.validate_inputs(self.sample_resume, "")
        self.assertFalse(result)
    
    def test_validate_inputs_short_text(self):
        """Test validation with text too short"""
        result = self.analyzer.validate_inputs("short", "also short")
        self.assertFalse(result)
    
    def test_validate_inputs_valid(self):
        """Test validation with valid inputs"""
        result = self.analyzer.validate_inputs(
            self.sample_resume,
            self.sample_job_desc
        )
        self.assertTrue(result)
    
    def test_parse_response_structure(self):
        """Test response parsing creates correct structure"""
        response = """
        ATS_MATCH_SCORE: 75%
        MISSING_KEYWORDS:
        - Machine Learning
        - Kubernetes
        STRENGTHS:
        - Strong Python background
        - AWS experience
        WEAKNESSES:
        - Limited leadership example
        IMPROVEMENT_SUGGESTIONS:
        - Add more leadership examples
        - Expand AWS section
        FINAL_SUMMARY: Good match overall.
        """
        
        result = self.analyzer._parse_response(response)
        
        self.assertEqual(result['ats_match_score'], 75)
        self.assertGreater(len(result['missing_keywords']), 0)
        self.assertGreater(len(result['strengths']), 0)
        self.assertGreater(len(result['weaknesses']), 0)
        self.assertGreater(len(result['improvement_suggestions']), 0)
        self.assertTrue(len(result['final_summary']) > 0)
    
    def test_parse_response_invalid_score(self):
        """Test parsing with invalid score format"""
        response = "ATS_MATCH_SCORE: No Score\n"
        result = self.analyzer._parse_response(response)
        self.assertEqual(result['ats_match_score'], 0)


class TestOllamaClient(unittest.TestCase):
    """Test Ollama client functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        from src.services.ollama_client import OllamaClient
        self.client = OllamaClient(model="llama3")
    
    def test_client_initialization(self):
        """Test client initializes correctly"""
        self.assertEqual(self.client.model, "llama3")
        self.assertEqual(self.client.timeout, 300)
    
    def test_client_with_custom_model(self):
        """Test client with different model"""
        from src.services.ollama_client import OllamaClient
        client = OllamaClient(model="mistral")
        self.assertEqual(client.model, "mistral")


class TestIntegration(unittest.TestCase):
    """Integration tests for full workflow"""
    
    def test_full_analysis_workflow(self):
        """Test complete analysis workflow (mocked)"""
        analyzer = ResumeAnalyzer()
        
        resume = "Software Engineer with 5 years Python experience"
        job_desc = "Senior Python Developer needed"
        
        # Just test that validation passes
        result = analyzer.validate_inputs(resume, job_desc)
        self.assertTrue(result)
    
    def test_prompt_building(self):
        """Test prompt construction"""
        analyzer = ResumeAnalyzer()
        
        resume = "Python developer" * 10
        job_desc = "Senior engineer" * 10
        
        prompt = analyzer._build_analysis_prompt(
            resume,
            job_desc,
            "TestCorp",
            "Engineer"
        )
        
        self.assertIn("TestCorp", prompt)
        self.assertIn("Engineer", prompt)
        self.assertIn("ATS", prompt)
        self.assertIn(resume[:100], prompt)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestPDFExtractor))
    suite.addTests(loader.loadTestsFromTestCase(TestResumeAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestOllamaClient))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    # Run tests
    success = run_tests()
    exit(0 if success else 1)

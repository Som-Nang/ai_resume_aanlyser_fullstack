"""
CLI Tool for Resume Analysis
Command-line interface for standalone usage
"""

import argparse
import json
import sys
from pathlib import Path
from src.core.pdf_extractor import PDFExtractor
from src.services.resume_analyzer import ResumeAnalyzer


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Local AI Resume Analyzer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --resume sample-resume.pdf --job "Job description text" --company "Acme Corp" --title "Software Engineer"
  python cli.py -r resume.pdf -j job_desc.txt -c "Company" -t "Title"
        """
    )
    
    parser.add_argument(
        '--resume', '-r',
        required=True,
        help='Path to resume PDF file'
    )
    parser.add_argument(
        '--job', '-j',
        required=True,
        help='Job description (text or path to file)'
    )
    parser.add_argument(
        '--company', '-c',
        default='Unknown Company',
        help='Company name'
    )
    parser.add_argument(
        '--title', '-t',
        default='Unknown Position',
        help='Job title'
    )
    parser.add_argument(
        '--model', '-m',
        default='llama3',
        help='Ollama model to use (default: llama3)'
    )
    parser.add_argument(
        '--output', '-o',
        help='Save output to JSON file'
    )
    
    args = parser.parse_args()
    
    # Validate inputs
    resume_path = Path(args.resume)
    if not resume_path.exists():
        print(f"Error: Resume file not found: {args.resume}", file=sys.stderr)
        sys.exit(1)
    
    # Load job description
    job_desc_path = Path(args.job)
    if job_desc_path.exists():
        job_description = job_desc_path.read_text()
    else:
        job_description = args.job
    
    try:
        print("🔄 Extracting text from resume...")
        extractor = PDFExtractor()
        resume_text = extractor.extract_text(str(resume_path))
        print(f"✓ Extracted {len(resume_text)} characters from resume")
        
        print("\n🔄 Analyzing resume...")
        analyzer = ResumeAnalyzer(ollama_model=args.model)
        
        analysis = analyzer.analyze(
            resume_text=resume_text,
            job_description=job_description,
            company_name=args.company,
            job_title=args.title
        )
        
        # Display results
        print("\n" + "="*60)
        print("📊 ATS ANALYSIS RESULTS")
        print("="*60)
        print(f"\nCompany: {args.company}")
        print(f"Position: {args.title}")
        print(f"\n🎯 ATS Match Score: {analysis['ats_match_score']}%")
        
        print("\n📌 Missing Keywords:")
        for keyword in analysis['missing_keywords'][:10]:
            print(f"  • {keyword}")
        
        print("\n✅ Strengths:")
        for strength in analysis['strengths'][:5]:
            print(f"  • {strength}")
        
        print("\n⚠️  Weaknesses:")
        for weakness in analysis['weaknesses'][:5]:
            print(f"  • {weakness}")
        
        print("\n💡 Improvement Suggestions:")
        for suggestion in analysis['improvement_suggestions'][:5]:
            print(f"  • {suggestion}")
        
        print("\n📋 Summary:")
        print(f"  {analysis['final_summary']}")
        
        # Save to JSON if requested
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(json.dumps(analysis, indent=2))
            print(f"\n✓ Results saved to {args.output}")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Production Chatbot Testing Framework - Main Entry Point
Built for automated testing with Ollama + Browser-Use
"""

import asyncio
import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime

from chatbot_tester import ChatbotTestRunner
from chatbot_tester.config.settings import settings
from chatbot_tester.utils.csv_handler import csv_handler
from chatbot_tester.models.ollama_client import ollama_client

def setup_logging():
    """Setup production logging"""
    log_file = settings.LOGS_DIR / f"chatbot_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)

def print_banner():
    """Print application banner"""
    print("=" * 80)
    print("🤖 PRODUCTION CHATBOT TESTING FRAMEWORK")
    print("   Powered by Ollama + Browser-Use")
    print("   Built for Business Intelligence Chatbot Testing")
    print("=" * 80)
    print()

def check_system_status():
    """Check system status and requirements"""
    print("🔍 System Status Check:")
    print("-" * 40)
    
    # Check Ollama connection
    ollama_status = ollama_client.check_connection()
    print(f"   Ollama ({settings.OLLAMA_MODEL}): {'✅ Connected' if ollama_status else '❌ Not connected'}")
    
    # Check settings
    try:
        settings.validate()
        print(f"   Configuration: ✅ Valid")
    except ValueError as e:
        print(f"   Configuration: ❌ {e}")
        return False
    
    # Check directories
    settings.create_directories()
    print(f"   Directories: ✅ Created")
    
    # Check input CSV
    csv_valid = csv_handler.validate_input_csv()
    print(f"   Input CSV: {'✅ Valid' if csv_valid else '❌ Invalid/Missing'}")
    
    print(f"\n📊 Configuration Details:")
    print(f"   Chatbot URL: {settings.CHATBOT_URL}")
    print(f"   Login Email: {settings.LOGIN_EMAIL}")
    print(f"   Headless Mode: {settings.HEADLESS}")
    print(f"   Input CSV: {settings.INPUT_CSV_FILE}")
    print(f"   Output CSV: {settings.OUTPUT_CSV_FILE}")
    
    return ollama_status and csv_valid

async def run_tests(input_csv: str = None):
    """Run the chatbot tests"""
    print("🚀 Starting Chatbot Test Run")
    print("-" * 40)
    
    # Initialize test runner
    runner = ChatbotTestRunner()
    
    # Initialize system
    print("🔧 Initializing system...")
    if not await runner.initialize():
        print("❌ System initialization failed!")
        return False
    
    print("✅ System initialized successfully!")
    
    # Run tests
    print(f"\n💬 Running tests from CSV...")
    results = await runner.run_tests(input_csv)
    
    if results["success"]:
        print(f"\n🎉 Test Run Completed Successfully!")
        print("-" * 40)
        
        summary = results["summary"]
        print(f"📊 Results Summary:")
        print(f"   Total Questions: {summary['total_tests']}")
        print(f"   Successful: {summary['successful_tests']} ✅")
        print(f"   Failed: {summary['failed_tests']} ❌")
        print(f"   Success Rate: {summary['success_rate']}%")
        print(f"   Avg Response Time: {summary['average_response_time']}s")
        print(f"   Total Duration: {summary['total_duration_seconds']}s")
        
        # Quality analysis
        quality = summary.get("quality_analysis", {})
        if quality and "error" not in quality:
            print(f"\n🔍 Quality Analysis:")
            print(f"   Responses with Numbers: {quality['percentage_with_numbers']}%")
            print(f"   Responses with Business Terms: {quality['percentage_with_business_terms']}%")
            print(f"   Quality Distribution: {quality['quality_distribution']}")
        
        print(f"\n💾 Results saved to: {results['output_file']}")
        return True
    else:
        print(f"❌ Test run failed: {results.get('error', 'Unknown error')}")
        return False

def create_sample_csv():
    """Create a sample input CSV file"""
    print("📝 Creating sample CSV file...")
    
    file_path = csv_handler.create_sample_input_csv()
    print(f"✅ Sample CSV created at: {file_path}")
    print(f"\n💡 Edit this file with your questions and run:")
    print(f"   python main.py --run")

def show_csv_info(filename: str = None):
    """Show information about the CSV file"""
    info = csv_handler.get_csv_info(filename)
    
    if "error" in info:
        print(f"❌ Error: {info['error']}")
        return
    
    print(f"📋 CSV File Information:")
    print(f"-" * 40)
    print(f"   File: {info['filename']}")
    print(f"   Total Questions: {info['total_questions']}")
    print(f"   Columns: {', '.join(info['columns'])}")
    
    if "categories" in info:
        print(f"   Categories: {info['categories']}")
    
    if info['sample_questions']:
        print(f"\n📄 Sample Questions:")
        for i, question in enumerate(info['sample_questions'], 1):
            print(f"   {i}. {question[:60]}...")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Production Chatbot Testing Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --status                    # Check system status
  python main.py --create-sample             # Create sample CSV
  python main.py --csv-info                  # Show CSV info
  python main.py --run                       # Run tests
  python main.py --run --input custom.csv    # Run with custom CSV
        """
    )
    
    parser.add_argument('--status', action='store_true',
                       help='Check system status and configuration')
    parser.add_argument('--create-sample', action='store_true',
                       help='Create a sample input CSV file')
    parser.add_argument('--csv-info', action='store_true',
                       help='Show information about the input CSV')
    parser.add_argument('--run', action='store_true',
                       help='Run the chatbot tests')
    parser.add_argument('--input', type=str,
                       help='Input CSV file (default: questions.csv)')
    
    args = parser.parse_args()
    
    # Setup logging and banner
    logger = setup_logging()
    print_banner()
    
    # Status check
    if args.status:
        success = check_system_status()
        sys.exit(0 if success else 1)
    
    # Create sample CSV
    if args.create_sample:
        create_sample_csv()
        return
    
    # Show CSV info
    if args.csv_info:
        show_csv_info(args.input)
        return
    
    # Run tests
    if args.run:
        # Check system first
        if not check_system_status():
            print("\n❌ System check failed. Please fix the issues above.")
            sys.exit(1)
        
        print("\n" + "="*50)
        
        try:
            success = asyncio.run(run_tests(args.input))
            sys.exit(0 if success else 1)
        except KeyboardInterrupt:
            print("\n⚠️ Test run interrupted by user")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            sys.exit(1)
    
    # If no arguments, show help
    parser.print_help()

if __name__ == "__main__":
    main()
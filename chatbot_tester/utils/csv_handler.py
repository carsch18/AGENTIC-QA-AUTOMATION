"""
CSV Input/Output Handler for Production Testing
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..config.settings import settings

logger = logging.getLogger(__name__)

class CSVHandler:
    """Handle CSV input and output operations"""
    
    def __init__(self):
        self.questions_dir = settings.QUESTIONS_DIR
        self.answers_dir = settings.ANSWERS_DIR
        
    def load_questions(self, filename: str = None) -> List[Dict[str, Any]]:
        """Load questions from CSV file"""
        filename = filename or settings.INPUT_CSV_FILE
        file_path = self.questions_dir / filename
        
        if not file_path.exists():
            logger.error(f"Input CSV file not found: {file_path}")
            raise FileNotFoundError(f"CSV file not found: {file_path}")
        
        try:
            df = pd.read_csv(file_path)
            
            # Validate required column
            if 'question' not in df.columns:
                raise ValueError("CSV must contain a 'question' column")
            
            # Convert to list of dictionaries
            questions = df.to_dict('records')
            
            # Add row numbers for tracking
            for i, question in enumerate(questions):
                question['row_id'] = i + 1
                
            logger.info(f"✅ Loaded {len(questions)} questions from {filename}")
            return questions
            
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def save_results(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """Save test results to CSV file"""
        if not results:
            logger.warning("No results to save")
            return ""
        
        # Generate filename with timestamp if not provided
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"results_{timestamp}.csv"
        
        file_path = self.answers_dir / filename
        
        try:
            df = pd.DataFrame(results)
            df.to_csv(file_path, index=False)
            
            logger.info(f"✅ Results saved to {file_path}")
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
            raise
    
    def create_sample_input_csv(self, filename: str = "sample_questions.csv"):
        """Create a sample input CSV file"""
        sample_data = [
            {
                "question": "What were the total sales for Q3 2023?",
                "category": "sales",
                "priority": "high",
                "expected_type": "numerical"
            },
            {
                "question": "What was our marketing spend breakdown by channel last quarter?",
                "category": "marketing", 
                "priority": "medium",
                "expected_type": "breakdown"
            },
            {
                "question": "How did our conversion rates compare to industry benchmarks?",
                "category": "performance",
                "priority": "high", 
                "expected_type": "comparison"
            },
            {
                "question": "What are our top 5 expense categories this year?",
                "category": "costs",
                "priority": "medium",
                "expected_type": "list"
            },
            {
                "question": "Can you provide a summary of our business performance this year?",
                "category": "general",
                "priority": "low",
                "expected_type": "summary"
            }
        ]
        
        file_path = self.questions_dir / filename
        df = pd.DataFrame(sample_data)
        df.to_csv(file_path, index=False)
        
        logger.info(f"✅ Sample CSV created at {file_path}")
        return str(file_path)
    
    def validate_input_csv(self, filename: str = None) -> bool:
        """Validate input CSV format"""
        filename = filename or settings.INPUT_CSV_FILE
        file_path = self.questions_dir / filename
        
        if not file_path.exists():
            logger.error(f"CSV file not found: {file_path}")
            return False
        
        try:
            df = pd.read_csv(file_path)
            
            # Check required columns
            required_columns = ['question']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                logger.error(f"Missing required columns: {missing_columns}")
                return False
            
            # Check for empty questions
            empty_questions = df['question'].isna().sum()
            if empty_questions > 0:
                logger.warning(f"Found {empty_questions} empty questions")
            
            logger.info(f"✅ CSV validation passed. {len(df)} questions found.")
            return True
            
        except Exception as e:
            logger.error(f"CSV validation error: {e}")
            return False
    
    def get_csv_info(self, filename: str = None) -> Dict[str, Any]:
        """Get information about the CSV file"""
        filename = filename or settings.INPUT_CSV_FILE
        file_path = self.questions_dir / filename
        
        if not file_path.exists():
            return {"error": "File not found"}
        
        try:
            df = pd.read_csv(file_path)
            
            info = {
                "filename": filename,
                "total_questions": len(df),
                "columns": list(df.columns),
                "sample_questions": df['question'].head(3).tolist() if 'question' in df.columns else []
            }
            
            # Add category breakdown if category column exists
            if 'category' in df.columns:
                info["categories"] = df['category'].value_counts().to_dict()
            
            return info
            
        except Exception as e:
            return {"error": str(e)}

# Global CSV handler instance
csv_handler = CSVHandler()
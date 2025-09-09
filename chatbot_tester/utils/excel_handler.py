"""
Excel Input Handler for Questions
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class ExcelHandler:
    """Handle Excel input operations for questions"""
    
    def __init__(self):
        self.questions_dir = Path("QUESTIONS")
        self.questions_dir.mkdir(exist_ok=True)
        
    def load_questions_from_excel(self, filename: str) -> List[Dict[str, Any]]:
        """Load questions from Excel file"""
        file_path = self.questions_dir / filename
        
        if not file_path.exists():
            logger.error(f"Excel file not found: {file_path}")
            raise FileNotFoundError(f"Excel file not found: {file_path}")
        
        try:
            # Try to read Excel file
            if filename.endswith('.xlsx') or filename.endswith('.xls'):
                df = pd.read_excel(file_path)
            elif filename.endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                raise ValueError("File must be .xlsx, .xls, or .csv format")
            
            logger.info(f"📊 Loaded Excel file with {len(df)} rows and columns: {list(df.columns)}")
            
            # Convert to list of dictionaries
            questions = []
            for index, row in df.iterrows():
                question_data = {
                    "row_number": index + 1,
                    "question_id": f"q_{index + 1:03d}"
                }
                
                # Add all columns from Excel
                for col in df.columns:
                    question_data[col.lower().replace(' ', '_')] = row[col]
                
                questions.append(question_data)
            
            logger.info(f"✅ Successfully loaded {len(questions)} questions from {filename}")
            return questions
            
        except Exception as e:
            logger.error(f"Error loading Excel file: {e}")
            raise
    
    def get_excel_info(self, filename: str) -> Dict[str, Any]:
        """Get information about the Excel file"""
        file_path = self.questions_dir / filename
        
        if not file_path.exists():
            return {"error": "File not found"}
        
        try:
            if filename.endswith('.xlsx') or filename.endswith('.xls'):
                df = pd.read_excel(file_path)
            elif filename.endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                return {"error": "Unsupported file format"}
            
            info = {
                "filename": filename,
                "total_rows": len(df),
                "columns": list(df.columns),
                "sample_data": df.head(3).to_dict('records') if len(df) > 0 else []
            }
            
            return info
            
        except Exception as e:
            return {"error": str(e)}
    
    def list_excel_files(self) -> List[str]:
        """List all Excel files in the QUESTIONS directory"""
        excel_files = []
        for file_path in self.questions_dir.iterdir():
            if file_path.suffix.lower() in ['.xlsx', '.xls', '.csv']:
                excel_files.append(file_path.name)
        return excel_files

# Global Excel handler instance
excel_handler = ExcelHandler()
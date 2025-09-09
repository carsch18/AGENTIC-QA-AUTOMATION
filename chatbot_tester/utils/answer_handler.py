"""
Answer Output Handler for CSV Storage
"""

import pandas as pd
import logging
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class AnswerHandler:
    """Handle CSV output operations for answers"""
    
    def __init__(self):
        self.answers_dir = Path("ANSWERS")
        self.answers_dir.mkdir(exist_ok=True)
        
    def save_answers_to_csv(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """Save chatbot answers to structured CSV file"""
        
        if not results:
            logger.warning("No results to save")
            return ""
        
        # Generate filename with timestamp if not provided
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chatbot_answers_{timestamp}.csv"
        
        # Ensure .csv extension
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        file_path = self.answers_dir / filename
        
        try:
            # Structure the data for CSV output
            structured_results = []
            
            for result in results:
                structured_result = {
                    # Basic info
                    "question_id": result.get("question_id", ""),
                    "row_number": result.get("row_number", ""),
                    "timestamp": result.get("timestamp", ""),
                    
                    # Question details
                    "question": result.get("question", ""),
                    
                    # Answer details
                    "chatbot_answer": result.get("response", ""),
                    "answer_length": len(result.get("response", "")),
                    
                    # Performance metrics
                    "success": result.get("success", False),
                    "response_time_seconds": result.get("response_time_seconds", 0),
                    "conversation_id": result.get("conversation_id", ""),
                    
                    # Quality analysis
                    "contains_numbers": result.get("analysis", {}).get("contains_numbers", False),
                    "contains_business_terms": result.get("analysis", {}).get("contains_business_terms", False),
                    "response_quality": result.get("analysis", {}).get("response_quality", ""),
                    "confidence_level": result.get("analysis", {}).get("confidence_level", ""),
                    
                    # Insights and issues
                    "key_insights": "; ".join(result.get("analysis", {}).get("key_insights", [])),
                    "potential_issues": "; ".join(result.get("analysis", {}).get("potential_issues", [])),
                    
                    # Error handling
                    "error_message": result.get("error", ""),
                    "agent_errors": "; ".join(result.get("agent_errors", [])),
                }
                
                # Add any original Excel columns
                original_data = result.get("original_data", {})
                for key, value in original_data.items():
                    if key not in structured_result:
                        structured_result[f"original_{key}"] = value
                
                structured_results.append(structured_result)
            
            # Create DataFrame and save to CSV
            df = pd.DataFrame(structured_results)
            df.to_csv(file_path, index=False, encoding='utf-8')
            
            logger.info(f"✅ Answers saved to {file_path}")
            logger.info(f"📊 Saved {len(structured_results)} answers with {len(df.columns)} columns")
            
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Error saving answers to CSV: {e}")
            raise
    
    def create_summary_report(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """Create a summary report CSV"""
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_summary_{timestamp}.csv"
        
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        file_path = self.answers_dir / filename
        
        try:
            # Calculate summary statistics
            total_questions = len(results)
            successful_questions = sum(1 for r in results if r.get("success", False))
            failed_questions = total_questions - successful_questions
            
            # Response time statistics
            response_times = [r.get("response_time_seconds", 0) for r in results if r.get("success", False)]
            avg_response_time = sum(response_times) / len(response_times) if response_times else 0
            min_response_time = min(response_times) if response_times else 0
            max_response_time = max(response_times) if response_times else 0
            
            # Quality statistics
            with_numbers = sum(1 for r in results if r.get("analysis", {}).get("contains_numbers", False))
            with_business_terms = sum(1 for r in results if r.get("analysis", {}).get("contains_business_terms", False))
            
            # Quality distribution
            quality_counts = {}
            for result in results:
                quality = result.get("analysis", {}).get("response_quality", "unknown")
                quality_counts[quality] = quality_counts.get(quality, 0) + 1
            
            # Create summary data
            summary_data = [
                {"metric": "Total Questions", "value": total_questions},
                {"metric": "Successful Responses", "value": successful_questions},
                {"metric": "Failed Responses", "value": failed_questions},
                {"metric": "Success Rate (%)", "value": round(successful_questions / total_questions * 100, 2) if total_questions > 0 else 0},
                {"metric": "Average Response Time (s)", "value": round(avg_response_time, 2)},
                {"metric": "Min Response Time (s)", "value": round(min_response_time, 2)},
                {"metric": "Max Response Time (s)", "value": round(max_response_time, 2)},
                {"metric": "Responses with Numbers", "value": with_numbers},
                {"metric": "Responses with Business Terms", "value": with_business_terms},
                {"metric": "% with Numbers", "value": round(with_numbers / total_questions * 100, 2) if total_questions > 0 else 0},
                {"metric": "% with Business Terms", "value": round(with_business_terms / total_questions * 100, 2) if total_questions > 0 else 0},
            ]
            
            # Add quality distribution
            for quality, count in quality_counts.items():
                summary_data.append({"metric": f"Quality: {quality}", "value": count})
            
            # Save summary
            df = pd.DataFrame(summary_data)
            df.to_csv(file_path, index=False)
            
            logger.info(f"✅ Summary report saved to {file_path}")
            return str(file_path)
            
        except Exception as e:
            logger.error(f"Error creating summary report: {e}")
            raise
    
    def list_answer_files(self) -> List[str]:
        """List all CSV files in the ANSWERS directory"""
        csv_files = []
        for file_path in self.answers_dir.iterdir():
            if file_path.suffix.lower() == '.csv':
                csv_files.append(file_path.name)
        return sorted(csv_files, reverse=True)  # Most recent first

# Global answer handler instance
answer_handler = AnswerHandler()
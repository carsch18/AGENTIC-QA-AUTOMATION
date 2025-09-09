"""
Production Test Runner - Main Orchestrator
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from .browser_agent import BrowserAgent
from ..utils.csv_handler import csv_handler
from ..models.ollama_client import ollama_client
from ..config.settings import settings

logger = logging.getLogger(__name__)

class ChatbotTestRunner:
    """Production-ready test runner for chatbot testing"""
    
    def __init__(self):
        self.browser_agent = BrowserAgent()
        self.results: List[Dict[str, Any]] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        
    async def initialize(self) -> bool:
        """Initialize the test runner"""
        try:
            # Validate settings
            settings.validate()
            settings.create_directories()
            
            # Check Ollama connection
            if not ollama_client.check_connection():
                logger.error("❌ Ollama connection failed")
                return False
            
            # Initialize browser agent
            if not await self.browser_agent.initialize():
                logger.error("❌ Browser initialization failed")
                return False
            
            # Login to chatbot
            if not await self.browser_agent.login():
                logger.error("❌ Login failed")
                return False
            
            logger.info("✅ Test runner initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"❌ Initialization failed: {e}")
            return False
    
    async def run_tests(self, input_csv: str = None) -> Dict[str, Any]:
        """Run all tests from CSV file"""
        self.start_time = datetime.now()
        
        try:
            # Load questions from CSV
            questions = csv_handler.load_questions(input_csv)
            total_questions = len(questions)
            
            logger.info(f"🚀 Starting test run with {total_questions} questions")
            
            # Process each question
            for i, question_data in enumerate(questions, 1):
                question = question_data.get('question', '').strip()
                
                if not question:
                    logger.warning(f"⚠️ Skipping empty question at row {question_data.get('row_id', i)}")
                    continue
                
                logger.info(f"📝 Processing question {i}/{total_questions}")
                
                # Ask question and get response
                result = await self.browser_agent.ask_question(question)
                
                # Add original question data to result
                result.update({
                    "row_id": question_data.get('row_id', i),
                    "original_data": question_data
                })
                
                # Add to results
                self.results.append(result)
                
                # Delay between questions
                if i < total_questions:
                    await asyncio.sleep(settings.DELAY_BETWEEN_QUESTIONS)
                
                # Reset conversation every 5 questions to avoid context pollution
                if i % 5 == 0:
                    await self.browser_agent.reset_conversation()
                    await asyncio.sleep(2)
            
            self.end_time = datetime.now()
            
            # Generate summary
            summary = self._generate_summary()
            
            # Save results
            output_file = await self._save_results()
            
            logger.info(f"🎉 Test run completed! Results saved to: {output_file}")
            
            return {
                "success": True,
                "summary": summary,
                "output_file": output_file,
                "total_questions": total_questions,
                "results": self.results
            }
            
        except Exception as e:
            logger.error(f"❌ Test run failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "results": self.results
            }
        finally:
            await self.browser_agent.close()
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generate test run summary"""
        if not self.results:
            return {"error": "No results to summarize"}
        
        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results if r.get('success', False))
        failed_tests = total_tests - successful_tests
        
        # Calculate average response time
        response_times = [r.get('response_time_seconds', 0) for r in self.results if r.get('success', False)]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Analyze response quality
        quality_analysis = self._analyze_response_quality()
        
        # Calculate duration
        duration = (self.end_time - self.start_time).total_seconds() if self.start_time and self.end_time else 0
        
        return {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": failed_tests,
            "success_rate": round(successful_tests / total_tests * 100, 2) if total_tests > 0 else 0,
            "average_response_time": round(avg_response_time, 2),
            "total_duration_seconds": round(duration, 2),
            "quality_analysis": quality_analysis,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None
        }
    
    def _analyze_response_quality(self) -> Dict[str, Any]:
        """Analyze overall response quality"""
        successful_results = [r for r in self.results if r.get('success', False)]
        
        if not successful_results:
            return {"error": "No successful responses to analyze"}
        
        # Count responses with numbers
        with_numbers = sum(1 for r in successful_results 
                          if r.get('analysis', {}).get('contains_numbers', False))
        
        # Count responses with business terms
        with_business_terms = sum(1 for r in successful_results 
                                 if r.get('analysis', {}).get('contains_business_terms', False))
        
        # Quality distribution
        quality_counts = {}
        for result in successful_results:
            quality = result.get('analysis', {}).get('response_quality', 'unknown')
            quality_counts[quality] = quality_counts.get(quality, 0) + 1
        
        # Confidence distribution
        confidence_counts = {}
        for result in successful_results:
            confidence = result.get('analysis', {}).get('confidence_level', 'unknown')
            confidence_counts[confidence] = confidence_counts.get(confidence, 0) + 1
        
        return {
            "responses_with_numbers": with_numbers,
            "responses_with_business_terms": with_business_terms,
            "quality_distribution": quality_counts,
            "confidence_distribution": confidence_counts,
            "percentage_with_numbers": round(with_numbers / len(successful_results) * 100, 2),
            "percentage_with_business_terms": round(with_business_terms / len(successful_results) * 100, 2)
        }
    
    async def _save_results(self) -> str:
        """Save results to CSV file"""
        try:
            # Flatten results for CSV
            flattened_results = []
            
            for result in self.results:
                flat_result = {
                    "row_id": result.get('row_id', ''),
                    "question": result.get('question', ''),
                    "response": result.get('response', ''),
                    "success": result.get('success', False),
                    "response_time_seconds": result.get('response_time_seconds', 0),
                    "timestamp": result.get('timestamp', ''),
                    "conversation_id": result.get('conversation_id', ''),
                    "error": result.get('error', ''),
                }
                
                # Add analysis fields
                analysis = result.get('analysis', {})
                flat_result.update({
                    "contains_numbers": analysis.get('contains_numbers', False),
                    "contains_business_terms": analysis.get('contains_business_terms', False),
                    "response_quality": analysis.get('response_quality', ''),
                    "confidence_level": analysis.get('confidence_level', ''),
                    "key_insights": '; '.join(analysis.get('key_insights', [])),
                    "potential_issues": '; '.join(analysis.get('potential_issues', []))
                })
                
                # Add original CSV columns
                original_data = result.get('original_data', {})
                for key, value in original_data.items():
                    if key not in flat_result:
                        flat_result[f"original_{key}"] = value
                
                flattened_results.append(flat_result)
            
            # Save to CSV
            output_file = csv_handler.save_results(flattened_results, settings.OUTPUT_CSV_FILE)
            return output_file
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
            raise
    
    def get_status(self) -> Dict[str, Any]:
        """Get current test runner status"""
        return {
            "browser_agent_status": self.browser_agent.get_status(),
            "tests_completed": len(self.results),
            "is_running": self.start_time is not None and self.end_time is None,
            "start_time": self.start_time.isoformat() if self.start_time else None
        }
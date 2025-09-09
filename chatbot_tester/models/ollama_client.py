"""
Ollama LLM Client for Browser-Use Integration
"""

import requests
import json
import logging
from typing import Dict, Any, Optional
from ..config.settings import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    """Client for interacting with Ollama LLM"""
    
    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model or settings.OLLAMA_MODEL
        self.session = requests.Session()
        
    def check_connection(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            # Check if Ollama is running
            response = self.session.get(f"{self.base_url}/api/tags")
            if response.status_code != 200:
                logger.error(f"Ollama not accessible at {self.base_url}")
                return False
            
            # Check if model is available
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            
            if self.model not in model_names:
                logger.error(f"Model {self.model} not found. Available models: {model_names}")
                return False
            
            logger.info(f"✅ Ollama connection successful. Model {self.model} is available.")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            return False
    
    def generate_response(self, prompt: str, system_prompt: str = None) -> Optional[str]:
        """Generate response using Ollama"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }
            
            if system_prompt:
                payload["system"] = system_prompt
            
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return None
    
    def create_browser_use_task(self, question: str) -> str:
        """Create a browser-use task for asking chatbot questions"""
        task = f"""
You are testing a business intelligence chatbot. Your task is to:

1. Find the chat input field on the webpage
2. Type this exact question: "{question}"
3. Send the message (click send button or press enter)
4. Wait for the chatbot's complete response to appear
5. Extract the full response text

Important guidelines:
- Wait for the response to fully load before extracting
- Get the complete response, not partial text
- If there are loading indicators, wait for them to disappear
- Return only the chatbot's response text, nothing else
- If the chatbot shows an error, return the error message

Question to ask: {question}
"""
        return task
    
    def analyze_response(self, question: str, response: str) -> Dict[str, Any]:
        """Analyze chatbot response quality"""
        analysis_prompt = f"""
Analyze this chatbot response for a business intelligence question.

Question: {question}
Response: {response}

Provide analysis in this exact JSON format:
{{
    "contains_numbers": true/false,
    "contains_business_terms": true/false,
    "response_quality": "excellent/good/fair/poor",
    "confidence_level": "high/medium/low",
    "key_insights": ["insight1", "insight2"],
    "potential_issues": ["issue1", "issue2"]
}}

Only return the JSON, nothing else.
"""
        
        analysis_result = self.generate_response(analysis_prompt)
        
        if analysis_result:
            try:
                return json.loads(analysis_result)
            except json.JSONDecodeError:
                logger.warning("Could not parse analysis JSON")
                return {
                    "contains_numbers": False,
                    "contains_business_terms": False,
                    "response_quality": "unknown",
                    "confidence_level": "low",
                    "key_insights": [],
                    "potential_issues": ["Analysis parsing failed"]
                }
        
        return {
            "contains_numbers": False,
            "contains_business_terms": False,
            "response_quality": "unknown",
            "confidence_level": "low",
            "key_insights": [],
            "potential_issues": ["Analysis failed"]
        }

# Global Ollama client instance
ollama_client = OllamaClient()
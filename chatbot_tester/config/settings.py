"""
Production Configuration Management
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Production settings configuration"""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    QUESTIONS_DIR = PROJECT_ROOT / "QUESTIONS"
    ANSWERS_DIR = PROJECT_ROOT / "ANSWERS"
    LOGS_DIR = PROJECT_ROOT / "data" / "logs"
    
    # Client configuration
    CHATBOT_URL: str = os.getenv("CHATBOT_URL", "")
    LOGIN_EMAIL: str = os.getenv("LOGIN_EMAIL", "")
    LOGIN_PASSWORD: str = os.getenv("LOGIN_PASSWORD", "")
    
    # Ollama configuration
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "qwen:4b")
    
    # Browser settings
    HEADLESS: bool = os.getenv("HEADLESS", "false").lower() == "true"
    BROWSER_TIMEOUT: int = int(os.getenv("BROWSER_TIMEOUT", "60"))
    
    # CSV file settings
    INPUT_CSV_FILE: str = os.getenv("INPUT_CSV_FILE", "questions.csv")
    OUTPUT_CSV_FILE: str = os.getenv("OUTPUT_CSV_FILE", "results.csv")
    
    # Testing settings
    DELAY_BETWEEN_QUESTIONS: int = int(os.getenv("DELAY_BETWEEN_QUESTIONS", "3"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required settings"""
        required_fields = [
            ("CHATBOT_URL", cls.CHATBOT_URL),
            ("LOGIN_EMAIL", cls.LOGIN_EMAIL), 
            ("LOGIN_PASSWORD", cls.LOGIN_PASSWORD)
        ]
        
        missing = [name for name, value in required_fields if not value]
        
        if missing:
            raise ValueError(f"Missing required settings: {', '.join(missing)}")
        
        return True
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories"""
        for directory in [cls.QUESTIONS_DIR, cls.ANSWERS_DIR, cls.LOGS_DIR]:
            directory.mkdir(parents=True, exist_ok=True)

# Global settings instance
settings = Settings()
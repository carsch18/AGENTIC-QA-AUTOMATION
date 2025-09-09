import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Chatbot web interface settings
    CHATBOT_URL = os.getenv('CHATBOT_URL', 'https://your-client-chatbot.com')
    CHATBOT_TIMEOUT = int(os.getenv('CHATBOT_TIMEOUT', '60'))
    
    # Browser-use settings
    BROWSER = os.getenv('BROWSER', 'chromium')  # chromium, firefox, webkit
    HEADLESS = os.getenv('HEADLESS', 'False').lower() == 'true'
    
    # Test data paths
    TEST_DATA_DIR = 'test_data'
    RESULTS_DIR = 'test_results'
    SCREENSHOTS_DIR = 'screenshots'
    
    # Validation settings
    SIMILARITY_THRESHOLD = float(os.getenv('SIMILARITY_THRESHOLD', '0.8'))
    
    # AI Agent settings for browser-use
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Browser-use specific settings
    MAX_ACTIONS_PER_STEP = int(os.getenv('MAX_ACTIONS_PER_STEP', '10'))
    SAVE_CONVERSATION_HISTORY = os.getenv('SAVE_CONVERSATION_HISTORY', 'True').lower() == 'true'
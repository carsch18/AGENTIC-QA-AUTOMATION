"""
Production-Ready Chatbot Testing Framework
Built for automated testing of business intelligence chatbots
"""

__version__ = "1.0.0"
__author__ = "AI Product Testing Team"

from .core.test_runner import ChatbotTestRunner
from .core.browser_agent import BrowserAgent
from .utils.csv_handler import CSVHandler

__all__ = [
    "ChatbotTestRunner",
    "BrowserAgent", 
    "CSVHandler"
]
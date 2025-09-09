"""
Production Browser Agent with Login and Chatbot Interaction
"""

import asyncio
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from browser_use import Agent, BrowserSession, BrowserProfile
from browser_use.llm.base import BaseChatModel

from ..models.ollama_client import ollama_client
from ..config.settings import settings

logger = logging.getLogger(__name__)

class OllamaLLM(BaseChatModel):
    """Browser-use compatible Ollama LLM wrapper"""
    
    def __init__(self, model: str = None):
        self.model = model or settings.OLLAMA_MODEL
        self.client = ollama_client
        
    async def ainvoke(self, messages):
        """Async invoke for browser-use compatibility"""
        # Convert messages to a single prompt
        prompt = self._messages_to_prompt(messages)
        
        # Generate response using Ollama
        response = self.client.generate_response(prompt)
        
        # Return in expected format
        class Response:
            def __init__(self, completion):
                self.completion = completion
        
        return Response(response or "I couldn't generate a response.")
    
    def _messages_to_prompt(self, messages) -> str:
        """Convert browser-use messages to Ollama prompt"""
        prompt_parts = []
        
        for message in messages:
            if hasattr(message, 'content'):
                if isinstance(message.content, str):
                    prompt_parts.append(message.content)
                elif isinstance(message.content, list):
                    # Handle multimodal content
                    for content_part in message.content:
                        if hasattr(content_part, 'text'):
                            prompt_parts.append(content_part.text)
        
        return "\n".join(prompt_parts)

class BrowserAgent:
    """Production browser agent for chatbot testing"""
    
    def __init__(self):
        self.browser_session: Optional[BrowserSession] = None
        self.llm = OllamaLLM()
        self.is_logged_in = False
        self.conversation_count = 0
        
    async def initialize(self):
        """Initialize browser session"""
        try:
            # Create browser profile
            browser_profile = BrowserProfile(
                headless=settings.HEADLESS,
                window_size={'width': 1280, 'height': 1024},
                traces_dir=str(settings.LOGS_DIR),
                user_data_dir=None,  # Use temporary profile
            )
            
            # Create browser session
            self.browser_session = BrowserSession(browser_profile=browser_profile)
            await self.browser_session.start()
            
            logger.info("✅ Browser session initialized")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize browser: {e}")
            return False
    
    async def login(self) -> bool:
        """Login to the chatbot website"""
        if not self.browser_session:
            logger.error("Browser session not initialized")
            return False
        
        try:
            # Navigate to login page
            page = await self.browser_session.get_current_page()
            await page.goto(settings.CHATBOT_URL)
            await page.wait_for_load_state('networkidle')
            
            # Create login task for browser-use agent
            login_task = f"""
            You need to login to this website with the following credentials:
            Email: {settings.LOGIN_EMAIL}
            Password: {settings.LOGIN_PASSWORD}
            
            Steps to follow:
            1. Look for email/username input field and enter the email
            2. Look for password input field and enter the password  
            3. Find and click the login/sign in button
            4. Wait for the page to load after login
            5. Confirm that login was successful (look for dashboard, chat interface, or user profile)
            
            If you encounter any errors or the login fails, report what went wrong.
            """
            
            # Create agent for login
            login_agent = Agent(
                task=login_task,
                llm=self.llm,
                browser_session=self.browser_session
            )
            
            logger.info("🔐 Attempting to login...")
            
            # Execute login
            history = await login_agent.run(max_steps=8)
            
            # Check if login was successful
            await asyncio.sleep(3)  # Wait for page to settle
            
            # Simple check - if URL changed or we can find chat interface
            current_url = page.url
            if current_url != settings.CHATBOT_URL:
                self.is_logged_in = True
                logger.info("✅ Login successful - URL changed")
            else:
                # Try to find chat interface elements
                chat_indicators = [
                    'input[placeholder*="message"]',
                    'input[placeholder*="chat"]', 
                    'textarea[placeholder*="message"]',
                    '.chat-input',
                    '#chat-input'
                ]
                
                for selector in chat_indicators:
                    try:
                        element = await page.query_selector(selector)
                        if element:
                            self.is_logged_in = True
                            logger.info("✅ Login successful - Chat interface found")
                            break
                    except:
                        continue
            
            if not self.is_logged_in:
                logger.error("❌ Login may have failed - no clear success indicators")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Login failed: {e}")
            return False
    
    async def ask_question(self, question: str) -> Dict[str, Any]:
        """Ask a question to the chatbot and get response"""
        if not self.browser_session or not self.is_logged_in:
            return {
                "success": False,
                "error": "Not logged in or browser not initialized",
                "question": question,
                "response": "",
                "timestamp": datetime.now().isoformat()
            }
        
        start_time = time.time()
        
        try:
            # Create chatbot interaction task
            chat_task = ollama_client.create_browser_use_task(question)
            
            # Create agent for chatbot interaction
            chat_agent = Agent(
                task=chat_task,
                llm=self.llm,
                browser_session=self.browser_session
            )
            
            logger.info(f"💬 Asking question {self.conversation_count + 1}: {question[:50]}...")
            
            # Execute question
            history = await chat_agent.run(max_steps=10)
            
            # Extract response
            final_result = history.final_result()
            errors = history.errors()
            
            end_time = time.time()
            response_time = end_time - start_time
            
            if final_result:
                response_text = str(final_result).strip()
                
                # Analyze response using Ollama
                analysis = ollama_client.analyze_response(question, response_text)
                
                result = {
                    "success": True,
                    "question": question,
                    "response": response_text,
                    "response_time_seconds": round(response_time, 2),
                    "timestamp": datetime.now().isoformat(),
                    "conversation_id": self.conversation_count + 1,
                    "analysis": analysis,
                    "agent_errors": errors if errors else []
                }
                
                self.conversation_count += 1
                logger.info(f"✅ Response received in {response_time:.2f}s")
                
                return result
            else:
                return {
                    "success": False,
                    "error": "No response received from chatbot",
                    "question": question,
                    "response": "",
                    "response_time_seconds": round(response_time, 2),
                    "timestamp": datetime.now().isoformat(),
                    "agent_errors": errors if errors else []
                }
                
        except Exception as e:
            end_time = time.time()
            response_time = end_time - start_time
            
            logger.error(f"❌ Error asking question: {e}")
            
            # Take screenshot for debugging
            await self.take_screenshot(f"error_question_{int(time.time())}")
            
            return {
                "success": False,
                "error": str(e),
                "question": question,
                "response": "",
                "response_time_seconds": round(response_time, 2),
                "timestamp": datetime.now().isoformat(),
                "agent_errors": [str(e)]
            }
    
    async def take_screenshot(self, filename: str) -> str:
        """Take screenshot for debugging"""
        try:
            if not self.browser_session:
                return ""
            
            page = await self.browser_session.get_current_page()
            screenshot_path = settings.LOGS_DIR / f"{filename}.png"
            
            await page.screenshot(path=str(screenshot_path), full_page=True)
            logger.info(f"📸 Screenshot saved: {screenshot_path}")
            
            return str(screenshot_path)
            
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return ""
    
    async def reset_conversation(self):
        """Reset chatbot conversation if needed"""
        try:
            if not self.browser_session:
                return
            
            # Try to find and click new chat/reset button
            reset_task = """
            Look for a button or option to start a new conversation or clear the chat.
            Common text includes: "New Chat", "Clear", "Reset", "Start Over", "New Conversation".
            If you find such an option, click it. If not, just refresh the page.
            """
            
            reset_agent = Agent(
                task=reset_task,
                llm=self.llm,
                browser_session=self.browser_session
            )
            
            await reset_agent.run(max_steps=3)
            await asyncio.sleep(2)
            
            logger.info("🔄 Conversation reset attempted")
            
        except Exception as e:
            logger.warning(f"Could not reset conversation: {e}")
    
    async def close(self):
        """Close browser session"""
        try:
            if self.browser_session:
                await self.browser_session.close()
                self.browser_session = None
                self.is_logged_in = False
                
            logger.info("🔒 Browser session closed")
            
        except Exception as e:
            logger.error(f"Error closing browser: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status"""
        return {
            "browser_initialized": self.browser_session is not None,
            "logged_in": self.is_logged_in,
            "conversations_completed": self.conversation_count,
            "ollama_connected": ollama_client.check_connection()
        }
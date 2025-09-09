#!/usr/bin/env python3
"""
Production Setup Script for Chatbot Testing Framework
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Error: {e.stderr}")
        return False

def check_ollama():
    """Check if Ollama is running and qwen:4b is available"""
    print("🤖 Checking Ollama setup...")
    
    # Check if Ollama is running
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            
            if "qwen:4b" in model_names:
                print("✅ Ollama is running and qwen:4b is available")
                return True
            else:
                print(f"⚠️ Ollama is running but qwen:4b not found")
                print(f"   Available models: {model_names}")
                print(f"   Run: ollama pull qwen:4b")
                return False
        else:
            print("❌ Ollama is not responding")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        print("   Make sure Ollama is installed and running")
        print("   Install: https://ollama.ai/")
        return False

def setup_environment():
    """Setup the production environment"""
    print("🚀 Production Chatbot Testing Framework Setup")
    print("=" * 60)
    
    # Check Python version
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python 3.11+ required, but you have {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor} is compatible")
    
    # Install browser-use from local repo if available
    browser_use_path = Path("browser-use")
    if browser_use_path.exists():
        print("📦 Installing browser-use from local repository...")
        if not run_command(f"pip install -e {browser_use_path}", "Installing browser-use"):
            return False
    else:
        print("📦 Installing browser-use from PyPI...")
        if not run_command("pip install browser-use>=0.5.0", "Installing browser-use"):
            return False
    
    # Install other requirements
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        return False
    
    # Install playwright browsers
    if not run_command("playwright install", "Installing Playwright browsers"):
        return False
    
    # Check Ollama
    if not check_ollama():
        print("\n⚠️ Ollama setup incomplete. Please:")
        print("   1. Install Ollama: https://ollama.ai/")
        print("   2. Run: ollama pull qwen:4b")
        print("   3. Verify: ollama list")
    
    # Create directories
    for directory in ["data/input", "data/output", "data/logs"]:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    print("\n🎉 Setup completed!")
    print("\n📝 Next steps:")
    print("1. Edit .env file with your chatbot URL and credentials")
    print("2. Create your questions CSV file")
    print("3. Run: python main.py --status")
    print("4. Run: python main.py --create-sample")
    print("5. Run: python main.py --run")
    
    return True

if __name__ == "__main__":
    try:
        success = setup_environment()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Setup interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)
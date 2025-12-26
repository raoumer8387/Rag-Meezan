#!/usr/bin/env python3
"""
Simple installation script for Meezan Bank RAG Chatbot
This script installs dependencies one by one to avoid conflicts
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a single package"""
    try:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ Successfully installed {package}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def main():
    print("🏦 Meezan Bank RAG Chatbot - Installation Script")
    print("=" * 50)
    
    # Core packages first
    core_packages = [
        "requests==2.31.0",
        "numpy==1.24.3",
        "python-dotenv==1.0.0",
        "httpx==0.25.2",
    ]
    
    # Web scraping packages
    scraping_packages = [
        "selenium==4.15.2",
        "webdriver-manager==4.0.1",
        "beautifulsoup4==4.12.2",
    ]
    
    # ML packages
    ml_packages = [
        "sentence-transformers==2.2.2",
        "faiss-cpu==1.7.4",
    ]
    
    # API packages
    api_packages = [
        "fastapi==0.104.1",
        "uvicorn==0.24.0",
        "pydantic==2.5.0",
        "python-multipart==0.0.6",
        "jinja2==3.1.2",
    ]
    
    # LLM packages
    llm_packages = [
        "openai==1.3.7",
    ]
    
    all_packages = [
        ("Core packages", core_packages),
        ("Web scraping packages", scraping_packages),
        ("Machine learning packages", ml_packages),
        ("API packages", api_packages),
        ("LLM packages", llm_packages),
    ]
    
    failed_packages = []
    
    for category, packages in all_packages:
        print(f"\n📦 Installing {category}...")
        for package in packages:
            if not install_package(package):
                failed_packages.append(package)
    
    print("\n" + "=" * 50)
    if failed_packages:
        print(f"❌ Installation completed with {len(failed_packages)} failures:")
        for package in failed_packages:
            print(f"   - {package}")
        print("\nYou can try installing failed packages manually:")
        print("pip install <package_name>")
    else:
        print("✅ All packages installed successfully!")
        print("\nNext steps:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenRouter API key to .env")
        print("3. Run: python main.py")
    
    return len(failed_packages) == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
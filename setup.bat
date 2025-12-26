@echo off
echo 🏦 Meezan Bank RAG Chatbot - Windows Setup
echo ================================================

echo.
echo 📦 Upgrading pip...
python.exe -m pip install --upgrade pip

echo.
echo 📦 Installing core dependencies...
python.exe -m pip install requests numpy python-dotenv httpx

echo.
echo 📦 Installing web scraping tools...
python.exe -m pip install selenium webdriver-manager beautifulsoup4

echo.
echo 📦 Installing machine learning packages...
python.exe -m pip install sentence-transformers faiss-cpu

echo.
echo 📦 Installing API framework...
python.exe -m pip install fastapi uvicorn pydantic python-multipart jinja2

echo.
echo 📦 Installing LLM packages...
python.exe -m pip install openai

echo.
echo ✅ Installation complete!
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Add your OpenRouter API key to .env  
echo 3. Run: python main.py
echo.
pause
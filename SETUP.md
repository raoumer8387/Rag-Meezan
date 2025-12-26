# Quick Setup Guide

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/raoumer8387/Rag-Meezan.git
cd Rag-Meezan
```

### 2. Install Dependencies
```bash
# Windows
.\setup.bat

# Or manually
pip install -r requirements.txt
```

### 3. Configure API Key
```bash
# Copy environment template
cp .env.example .env

# Edit .env file and add your OpenRouter API key:
# OPENROUTER_API_KEY=your_api_key_here
```

### 4. Run the Application
```bash
# Complete pipeline (scraping → processing → vector DB → web server)
python main.py

# Or run individual steps
python main.py --step scrape    # Scrape Meezan Bank data
python main.py --step process   # Process text into chunks
python main.py --step vector    # Build vector database
python main.py --step api       # Start web server only
```

### 5. Access the Chatbot
- Open your browser and go to: http://localhost:8000
- Start asking questions about Meezan Bank!

## 🔑 API Key Setup

1. Get your OpenRouter API key from: https://openrouter.ai/
2. Copy `.env.example` to `.env`
3. Add your key: `OPENROUTER_API_KEY=sk-or-v1-your-key-here`

## 📋 System Requirements

- Python 3.8+
- Internet connection (for scraping and API calls)
- 500MB free disk space
- Windows/Linux/macOS

## 🆘 Troubleshooting

**Import Errors**: Run `pip install -r requirements.txt`
**API Errors**: Check your OpenRouter API key in `.env`
**No Data**: Run `python main.py --step scrape` first

## 📞 Support

For issues or questions, please open an issue on GitHub.
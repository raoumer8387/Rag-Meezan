# Meezan Bank RAG Chatbot

A production-ready Retrieval-Augmented Generation (RAG) chatbot for Meezan Bank that scrapes product information and provides intelligent responses using vector search and LLM integration.

## 🏗️ Architecture

```
User Query → Vector Search → Context Retrieval → LLM Response → User
     ↑                                                           ↓
Web Scraping → Text Processing → Vector Database → RAG Pipeline → FastAPI
```

## 🚀 Features

- **Web Scraping**: Selenium-based scraping of Meezan Bank website
- **Text Processing**: Intelligent chunking with overlap and deduplication
- **Vector Database**: FAISS-based similarity search with sentence transformers
- **RAG Pipeline**: Context-aware responses using OpenAI GPT
- **REST API**: FastAPI backend with CORS support
- **Web Interface**: Single-page chatbot UI
- **Production Ready**: Error handling, logging, and configuration management

## 📋 Requirements

- Python 3.8+
- Chrome browser (for Selenium)
- OpenAI API key (optional, for best results)

## 🛠️ Installation

1. **Clone and setup**:
```bash
git clone <repository>
cd meezan-bank-chatbot
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. **Run the complete pipeline**:
```bash
python main.py
```

## 🎯 Usage

### Quick Start
```bash
# Run everything (scraping → processing → vector DB → API)
python main.py

# Skip scraping if data exists
python main.py --skip-scrape

# Run specific steps
python main.py --step scrape
python main.py --step process
python main.py --step vector
python main.py --step test
python main.py --step api
```

### Individual Components

**Web Scraping**:
```bash
python scraper.py
```

**Text Processing**:
```bash
python text_processor.py
```

**Vector Database**:
```bash
python vector_db.py
```

**Test RAG Pipeline**:
```bash
python rag_pipeline.py
```

**Start API Server**:
```bash
python api.py
```

## 🌐 API Endpoints

- `GET /` - Web interface
- `POST /chat` - Chat with the bot
- `GET /health` - Health check
- `GET /conversations/{id}` - Get conversation history

### Chat API Example
```bash
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "What is Meezan Asaan Account?"}'
```

## 📊 Example Queries

The chatbot can handle questions like:

- "What is Meezan Asaan Account?"
- "Tell me about Meezan car financing"
- "Is Meezan bank Islamic?"
- "What documents are required to open an account?"
- "What is the profit rate for savings account?"

## 🔧 Configuration

Edit `config.py` to customize:

- **Scraping URLs**: Add/remove pages to scrape
- **Chunk Settings**: Adjust token limits and overlap
- **Vector DB**: Change embedding model or search parameters
- **API Settings**: Modify host, port, and other API configurations

## 📁 Project Structure

```
meezan-bank-chatbot/
├── main.py              # Main pipeline orchestrator
├── config.py            # Configuration settings
├── scraper.py           # Selenium web scraper
├── text_processor.py    # Text chunking and processing
├── vector_db.py         # FAISS vector database
├── rag_pipeline.py      # RAG implementation
├── api.py              # FastAPI backend + frontend
├── requirements.txt     # Python dependencies
├── .env.example        # Environment template
└── README.md           # This file

Generated Files:
├── scraped_data.json    # Raw scraped data
├── processed_chunks.json # Processed text chunks
└── vector_db/          # FAISS index and metadata
```

## 🔍 How It Works

1. **Scraping**: Selenium extracts content from Meezan Bank pages
2. **Processing**: Text is cleaned, chunked (300-500 tokens), and deduplicated
3. **Vectorization**: Chunks are embedded using sentence-transformers
4. **Storage**: FAISS index enables fast similarity search
5. **Retrieval**: User queries find relevant chunks via vector similarity
6. **Generation**: OpenAI GPT generates responses using retrieved context
7. **Response**: Structured JSON with answer, sources, and confidence

## 🛡️ Production Considerations

- **Rate Limiting**: Implement API rate limiting for production
- **Caching**: Add Redis for response caching
- **Database**: Replace in-memory conversation storage
- **Monitoring**: Add logging and metrics collection
- **Security**: Implement authentication and input validation
- **Scaling**: Use async processing for large-scale scraping

## 🔒 Security & Compliance

- No hardcoded responses - all answers from scraped data
- Input sanitization and validation
- CORS configuration for web security
- Environment-based configuration management

## 🐛 Troubleshooting

**Chrome Driver Issues**:
```bash
# Update Chrome and webdriver-manager
pip install --upgrade webdriver-manager
```

**OpenAI API Errors**:
- Verify API key in `.env` file
- Check API quota and billing
- The system works without OpenAI but with limited responses

**Vector Database Issues**:
- Ensure sufficient disk space for FAISS index
- Check that processed_chunks.json exists before building vector DB

## 📈 Performance

- **Scraping**: ~2-3 seconds per page with respectful delays
- **Processing**: Handles 1000+ chunks efficiently
- **Search**: Sub-second vector similarity search
- **Response**: ~2-3 seconds end-to-end with OpenAI

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational and demonstration purposes. Ensure compliance with Meezan Bank's terms of service when scraping their website.

---

**Built with**: Python, Selenium, FAISS, OpenAI, FastAPI, and ❤️
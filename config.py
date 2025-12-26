import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    
    # LLM Provider Settings
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openrouter")  # "openai" or "openrouter"
    OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")  # Default model for OpenRouter
    
    # Scraping Configuration
    BASE_URL = "https://www.meezanbank.com"
    SCRAPE_URLS = [
        # Digital Banking Accounts
        "https://www.meezanbank.com/digital-bank-accounts",
        "https://www.meezanbank.com/digital-asaan-student-account/",
        "https://www.meezanbank.com/digital-asaan-account",
        "https://www.meezanbank.com/digital-remittance-account",
        "https://www.meezanbank.com/digital-freelancer-account",
        
        # Traditional Banking Accounts
        "https://www.meezanbank.com/bachat-account",
        "https://www.meezanbank.com/rupee-current-account",
        "https://www.meezanbank.com/rupee-savings-account/",
        
        # Additional Important Pages (add if they exist)
        "https://www.meezanbank.com/home-financing",
        "https://www.meezanbank.com/auto-financing", 
        "https://www.meezanbank.com/personal-financing",
        "https://www.meezanbank.com/cards",
        "https://www.meezanbank.com/digital-banking",
        "https://www.meezanbank.com/about-us",
        "https://www.meezanbank.com/islamic-banking",
    ]
    
    # Text Processing Configuration
    CHUNK_SIZE = 400
    CHUNK_OVERLAP = 75
    
    # Vector Database Configuration
    VECTOR_DB_PATH = "./vector_db"
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    
    # RAG Configuration
    TOP_K_RESULTS = 5
    MAX_CONTEXT_LENGTH = 2000
    
    # API Configuration
    API_HOST = "0.0.0.0"
    API_PORT = 8000
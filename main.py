#!/usr/bin/env python3
"""
Meezan Bank RAG Chatbot - Main Pipeline
This script runs the complete pipeline from scraping to serving the chatbot.
"""

import os
import sys
import argparse
from simple_scraper import SimpleMeezanScraper
from text_processor import TextProcessor
from simple_vector_db import build_vector_database
from rag_pipeline import RAGPipeline
import uvicorn
from config import Config

def run_scraping():
    """Run the web scraping process"""
    print("🔍 Starting web scraping...")
    scraper = SimpleMeezanScraper()
    data = scraper.scrape_all_pages()
    scraper.save_data()
    print(f"✅ Scraped {len(data)} pages successfully")
    return len(data) > 0

def run_processing():
    """Run text processing and chunking"""
    print("📝 Processing scraped data...")
    processor = TextProcessor()
    chunks = processor.process_scraped_data()
    processor.save_processed_data(chunks)
    print(f"✅ Created {len(chunks)} text chunks")
    return len(chunks) > 0

def run_vector_db():
    """Build vector database"""
    print("🔢 Building vector database...")
    db = build_vector_database()
    print("✅ Vector database built successfully")
    return True

def test_rag():
    """Test the RAG pipeline"""
    print("🧪 Testing RAG pipeline...")
    rag = RAGPipeline()
    
    test_queries = [
        "What is Meezan Asaan Account?",
        "Tell me about Islamic financing",
        "How to open a bank account?"
    ]
    
    for query in test_queries:
        response = rag.generate_response(query)
        print(f"Query: {query}")
        print(f"Answer: {response['answer'][:100]}...")
        print(f"Confidence: {response['confidence']:.1f}%")
        print("-" * 50)
    
    return True

def run_api():
    """Start the FastAPI server"""
    print("🚀 Starting API server...")
    print(f"Server will be available at: http://localhost:{Config.API_PORT}")
    print("Press Ctrl+C to stop the server")
    
    uvicorn.run(
        "api:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )

def main():
    parser = argparse.ArgumentParser(description="Meezan Bank RAG Chatbot Pipeline")
    parser.add_argument("--step", choices=["scrape", "process", "vector", "test", "api", "all"], 
                       default="all", help="Which step to run")
    parser.add_argument("--skip-scrape", action="store_true", 
                       help="Skip scraping if data already exists")
    
    args = parser.parse_args()
    
    print("🏦 Meezan Bank RAG Chatbot Pipeline")
    print("=" * 50)
    
    # Check if OpenAI API key is set
    if not Config.OPENAI_API_KEY:
        print("⚠️  Warning: OPENAI_API_KEY not set. Copy .env.example to .env and add your API key.")
        print("   The chatbot will still work but responses may be limited.")
        print()
    
    try:
        if args.step == "all":
            # Run complete pipeline
            if not args.skip_scrape or not os.path.exists("scraped_data.json"):
                if not run_scraping():
                    print("❌ Scraping failed")
                    return 1
            
            if not os.path.exists("processed_chunks.json"):
                if not run_processing():
                    print("❌ Processing failed")
                    return 1
            
            if not os.path.exists(Config.VECTOR_DB_PATH):
                if not run_vector_db():
                    print("❌ Vector database creation failed")
                    return 1
            
            test_rag()
            run_api()
            
        elif args.step == "scrape":
            run_scraping()
        elif args.step == "process":
            run_processing()
        elif args.step == "vector":
            run_vector_db()
        elif args.step == "test":
            test_rag()
        elif args.step == "api":
            run_api()
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        return 0
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
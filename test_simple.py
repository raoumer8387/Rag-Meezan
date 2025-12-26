#!/usr/bin/env python3
"""
Simple test of the RAG system with sample data
"""

import json
import os
from simple_vector_db import VectorDatabase
from rag_pipeline import RAGPipeline

def create_sample_data():
    """Create sample Meezan Bank data for testing"""
    sample_chunks = [
        {
            'text': 'Meezan Bank is Pakistan\'s first and largest Islamic bank. It offers Shariah-compliant banking services including savings accounts, current accounts, and financing solutions.',
            'source_url': 'https://www.meezanbank.com/about-us',
            'title': 'About Meezan Bank',
            'chunk_id': 'about_0',
            'token_count': 25
        },
        {
            'text': 'Meezan Asaan Account is a digital savings account that offers easy banking with no minimum balance requirement. It provides online banking, mobile banking, and ATM access.',
            'source_url': 'https://www.meezanbank.com/digital-asaan-account',
            'title': 'Meezan Asaan Account',
            'chunk_id': 'asaan_0',
            'token_count': 28
        },
        {
            'text': 'Islamic car financing by Meezan Bank follows Shariah principles. It offers competitive profit rates and flexible repayment terms for new and used vehicles.',
            'source_url': 'https://www.meezanbank.com/auto-financing',
            'title': 'Car Financing',
            'chunk_id': 'car_0',
            'token_count': 24
        },
        {
            'text': 'To open an account with Meezan Bank, you need original CNIC, salary certificate, and recent photographs. The process is simple and can be completed online.',
            'source_url': 'https://www.meezanbank.com/account-opening',
            'title': 'Account Opening Requirements',
            'chunk_id': 'opening_0',
            'token_count': 26
        },
        {
            'text': 'Meezan Bank savings accounts offer competitive profit rates based on Islamic banking principles. The profit is calculated on daily balance and paid monthly.',
            'source_url': 'https://www.meezanbank.com/savings-account',
            'title': 'Savings Account Profit',
            'chunk_id': 'savings_0',
            'token_count': 24
        }
    ]
    
    # Save sample data
    with open('processed_chunks.json', 'w', encoding='utf-8') as f:
        json.dump(sample_chunks, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Created sample data with {len(sample_chunks)} chunks")
    return sample_chunks

def test_vector_db():
    """Test the vector database"""
    print("\n🔢 Testing Vector Database...")
    
    # Create sample data
    chunks = create_sample_data()
    
    # Build vector database
    vector_db = VectorDatabase()
    vector_db.build_index(chunks)
    vector_db.save_index()
    
    # Test search
    test_queries = [
        "What is Meezan Asaan Account?",
        "Tell me about car financing",
        "How to open an account?",
        "What is the profit rate?"
    ]
    
    for query in test_queries:
        results = vector_db.search(query, k=2)
        print(f"\nQuery: {query}")
        for result in results:
            print(f"  Score: {result['similarity_score']:.3f} - {result['title']}")
    
    return vector_db

def test_rag_pipeline():
    """Test the RAG pipeline"""
    print("\n🤖 Testing RAG Pipeline...")
    
    rag = RAGPipeline()
    
    test_queries = [
        "What is Meezan Asaan Account?",
        "Tell me about Islamic car financing",
        "What documents are needed to open an account?",
        "Is Meezan bank Islamic?"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        response = rag.generate_response(query)
        print(f"Answer: {response['answer']}")
        print(f"Confidence: {response['confidence']:.1f}%")
        if response['sources']:
            print("Sources:")
            for source in response['sources']:
                print(f"  - {source['title']}")

def main():
    print("🏦 Meezan Bank RAG Chatbot - Simple Test")
    print("=" * 50)
    
    try:
        # Test vector database
        vector_db = test_vector_db()
        
        # Test RAG pipeline
        test_rag_pipeline()
        
        print("\n✅ All tests completed successfully!")
        print("\nYou can now run the full system with:")
        print("python main.py --step api")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
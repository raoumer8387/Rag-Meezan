#!/usr/bin/env python3
"""
Test the chat functionality directly
"""

from rag_pipeline import RAGPipeline

def test_chat():
    print("🤖 Testing Chat Functionality")
    print("=" * 40)
    
    try:
        # Initialize RAG pipeline
        rag = RAGPipeline()
        
        print(f"LLM Provider: {rag.llm_provider}")
        print(f"Vector DB loaded: {rag.vector_db.index is not None}")
        print(f"Number of chunks: {len(rag.vector_db.chunks)}")
        
        # Test queries
        test_queries = [
            "What is Meezan Asaan Account?",
            "Tell me about car financing",
            "How to open an account?"
        ]
        
        for query in test_queries:
            print(f"\n📝 Query: {query}")
            try:
                response = rag.generate_response(query)
                print(f"✅ Answer: {response['answer']}")
                print(f"📊 Confidence: {response['confidence']:.1f}%")
                print(f"📚 Sources: {len(response['sources'])}")
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                import traceback
                traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Failed to initialize: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_chat()
from typing import List, Dict
import openai
import httpx
import json
from simple_vector_db import VectorDatabase
from config import Config

class RAGPipeline:
    def __init__(self):
        self.vector_db = VectorDatabase()
        self.vector_db.load_index()
        
        # Configure LLM based on provider
        if Config.LLM_PROVIDER == "openai" and Config.OPENAI_API_KEY:
            openai.api_key = Config.OPENAI_API_KEY
            self.llm_provider = "openai"
        elif Config.LLM_PROVIDER == "openrouter" and Config.OPENROUTER_API_KEY:
            self.llm_provider = "openrouter"
        else:
            self.llm_provider = None
            print("⚠️  No LLM provider configured. Responses will be limited.")
        
    def create_prompt(self, query: str, context: str) -> str:
        """Create prompt for the LLM with context and query"""
        prompt = f"""You are a helpful assistant for Meezan Bank, Pakistan's first and largest Islamic bank. 
Answer questions based ONLY on the provided context about Meezan Bank's products and services.

IMPORTANT GUIDELINES:
- Only use information from the provided context
- If the answer is not in the context, say "I don't have information about that in my knowledge base. Please contact Meezan Bank directly for more details."
- Be professional and helpful
- Keep responses concise but informative
- Focus on Meezan Bank's Islamic banking products and services

CONTEXT:
{context}

QUESTION: {query}

ANSWER:"""
        return prompt
    
    def call_openrouter_sync(self, messages: List[Dict]) -> str:
        """Call OpenRouter API using HTTP requests"""
        try:
            with httpx.Client() as client:
                response = client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {Config.OPENROUTER_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": Config.OPENROUTER_MODEL,
                        "messages": messages,
                        "max_tokens": 500,
                        "temperature": 0.1
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result["choices"][0]["message"]["content"].strip()
                else:
                    print(f"OpenRouter API error: {response.status_code} - {response.text}")
                    return "I encountered an error while processing your question. Please try again."
                    
        except Exception as e:
            print(f"OpenRouter API exception: {str(e)}")
            return "I encountered an error while processing your question. Please try again."
    
    def generate_response(self, query: str) -> Dict:
        """Generate response using RAG pipeline"""
        try:
            # Get relevant context from vector database
            context = self.vector_db.get_context(query)
            
            if not context.strip():
                return {
                    "answer": "I don't have information about that in my knowledge base. Please contact Meezan Bank directly for more details.",
                    "sources": [],
                    "confidence": 0.0
                }
            
            # Create prompt
            prompt = self.create_prompt(query, context)
            
            # Generate response based on provider
            if self.llm_provider == "openrouter":
                messages = [
                    {"role": "system", "content": "You are a helpful assistant for Meezan Bank."},
                    {"role": "user", "content": prompt}
                ]
                answer = self.call_openrouter_sync(messages)
                
            elif self.llm_provider == "openai":
                try:
                    # Try new OpenAI client first
                    from openai import OpenAI
                    client = OpenAI(api_key=Config.OPENAI_API_KEY)
                    response = client.chat.completions.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": "You are a helpful assistant for Meezan Bank."},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=500,
                        temperature=0.1
                    )
                    answer = response.choices[0].message.content.strip()
                except Exception as e:
                    print(f"New OpenAI API failed: {e}, trying legacy API...")
                    # Fallback to legacy API
                    response = openai.ChatCompletion.create(
                        model="gpt-3.5-turbo",
                        messages=[
                            {"role": "system", "content": "You are a helpful assistant for Meezan Bank."},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=500,
                        temperature=0.1
                    )
                    answer = response.choices[0].message.content.strip()
                
            else:
                # Fallback to template-based response
                answer = f"Based on Meezan Bank's information: {context[:300]}..."
            
            # Get source information
            search_results = self.vector_db.search(query)
            sources = []
            for result in search_results[:3]:  # Top 3 sources
                sources.append({
                    "title": result.get("title", ""),
                    "url": result.get("source_url", ""),
                    "similarity": result.get("similarity_score", 0.0)
                })
            
            # Calculate confidence based on similarity scores
            avg_similarity = sum(s["similarity"] for s in sources) / len(sources) if sources else 0.0
            confidence = min(avg_similarity * 100, 95.0)  # Cap at 95%
            
            return {
                "answer": answer,
                "sources": sources,
                "confidence": confidence
            }
            
        except Exception as e:
            return {
                "answer": f"I encountered an error while processing your question: {str(e)}",
                "sources": [],
                "confidence": 0.0
            }
    
    def chat(self, query: str) -> str:
        """Simple chat interface"""
        response = self.generate_response(query)
        return response["answer"]

# Alternative implementation using local LLM (for when OpenAI is not available)
class LocalRAGPipeline(RAGPipeline):
    def __init__(self):
        super().__init__()
        # This would use a local model like Ollama or Hugging Face transformers
        
    def generate_response_local(self, query: str) -> Dict:
        """Generate response using local LLM (placeholder implementation)"""
        context = self.vector_db.get_context(query)
        
        if not context.strip():
            return {
                "answer": "I don't have information about that in my knowledge base. Please contact Meezan Bank directly for more details.",
                "sources": [],
                "confidence": 0.0
            }
        
        # Placeholder for local LLM implementation
        # You would integrate with Ollama, Hugging Face, or other local models here
        
        # Simple template-based response for demonstration
        answer = f"Based on the available information about Meezan Bank: {context[:300]}..."
        
        search_results = self.vector_db.search(query)
        sources = []
        for result in search_results[:3]:
            sources.append({
                "title": result.get("title", ""),
                "url": result.get("source_url", ""),
                "similarity": result.get("similarity_score", 0.0)
            })
        
        return {
            "answer": answer,
            "sources": sources,
            "confidence": 75.0
        }

if __name__ == "__main__":
    # Test the RAG pipeline
    rag = RAGPipeline()
    
    print(f"🤖 Using LLM Provider: {rag.llm_provider or 'fallback'}")
    if rag.llm_provider == "openrouter":
        print(f"📡 OpenRouter Model: {Config.OPENROUTER_MODEL}")
    
    test_queries = [
        "What is Meezan Asaan Account?",
        "Tell me about Meezan car financing",
        "Is Meezan bank Islamic?",
        "What documents are required to open an account?",
        "What is the profit rate for savings account?"
    ]
    
    print("Testing RAG Pipeline:")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        response = rag.generate_response(query)
        print(f"Answer: {response['answer']}")
        print(f"Confidence: {response['confidence']:.1f}%")
        if response['sources']:
            print("Sources:")
            for source in response['sources']:
                print(f"  - {source['title']} (similarity: {source['similarity']:.3f})")
        print("-" * 50)
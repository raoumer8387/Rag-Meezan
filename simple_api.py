#!/usr/bin/env python3
"""
Simple API server for testing
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict
import uvicorn
from rag_pipeline import RAGPipeline

# Initialize FastAPI app
app = FastAPI(title="Meezan Bank Chatbot")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
print("Initializing RAG pipeline...")
rag_pipeline = RAGPipeline()
print("RAG pipeline initialized successfully!")

# Pydantic models
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict]
    confidence: float

@app.get("/")
async def read_root():
    """Simple test page"""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Meezan Bank Chatbot Test</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .container { max-width: 600px; margin: 0 auto; }
            input[type="text"] { width: 70%; padding: 10px; }
            button { padding: 10px 20px; }
            .response { margin-top: 20px; padding: 15px; background: #f5f5f5; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏦 Meezan Bank Chatbot</h1>
            <div>
                <input type="text" id="messageInput" placeholder="Ask about Meezan Bank..." />
                <button onclick="sendMessage()">Send</button>
            </div>
            <div id="response" class="response" style="display: none;"></div>
        </div>
        
        <script>
            async function sendMessage() {
                const input = document.getElementById('messageInput');
                const responseDiv = document.getElementById('response');
                const message = input.value.trim();
                
                if (!message) return;
                
                responseDiv.style.display = 'block';
                responseDiv.innerHTML = 'Thinking...';
                
                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ message: message })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        responseDiv.innerHTML = `
                            <strong>Answer:</strong> ${data.answer}<br>
                            <strong>Confidence:</strong> ${data.confidence.toFixed(1)}%<br>
                            <strong>Sources:</strong> ${data.sources.length}
                        `;
                    } else {
                        responseDiv.innerHTML = `Error: ${data.detail}`;
                    }
                } catch (error) {
                    responseDiv.innerHTML = `Error: ${error.message}`;
                }
                
                input.value = '';
            }
            
            document.getElementById('messageInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') sendMessage();
            });
        </script>
    </body>
    </html>
    """)

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "llm_provider": rag_pipeline.llm_provider,
        "vector_db_loaded": rag_pipeline.vector_db.index is not None,
        "num_chunks": len(rag_pipeline.vector_db.chunks)
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat endpoint"""
    try:
        print(f"Received: {request.message}")
        
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Generate response
        response = rag_pipeline.generate_response(request.message)
        print(f"Response: {response['answer'][:100]}...")
        
        return ChatResponse(
            answer=response["answer"],
            sources=response["sources"],
            confidence=response["confidence"]
        )
        
    except Exception as e:
        print(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("simple_api:app", host="0.0.0.0", port=8000, reload=True)
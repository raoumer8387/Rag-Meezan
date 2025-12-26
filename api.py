from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict
import uvicorn
from rag_pipeline import RAGPipeline
from config import Config

# Initialize FastAPI app
app = FastAPI(
    title="Meezan Bank RAG Chatbot API",
    description="A RAG-based chatbot for Meezan Bank products and services",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    conversation_id: str = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict]
    confidence: float
    conversation_id: str = None

class HealthResponse(BaseModel):
    status: str
    message: str

# Store conversation history (in production, use a proper database)
conversations = {}

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main chatbot interface"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Meezan Bank Chatbot</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }
            
            .chat-container {
                width: 90%;
                max-width: 800px;
                height: 80vh;
                background: white;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                display: flex;
                flex-direction: column;
                overflow: hidden;
            }
            
            .chat-header {
                background: #1e3c72;
                color: white;
                padding: 20px;
                text-align: center;
            }
            
            .chat-header h1 {
                margin-bottom: 5px;
            }
            
            .chat-header p {
                opacity: 0.9;
                font-size: 14px;
            }
            
            .chat-messages {
                flex: 1;
                padding: 20px;
                overflow-y: auto;
                background: #f8f9fa;
            }
            
            .message {
                margin-bottom: 15px;
                display: flex;
                align-items: flex-start;
            }
            
            .message.user {
                justify-content: flex-end;
            }
            
            .message-content {
                max-width: 70%;
                padding: 12px 16px;
                border-radius: 18px;
                word-wrap: break-word;
            }
            
            .message.user .message-content {
                background: #1e3c72;
                color: white;
            }
            
            .message.bot .message-content {
                background: white;
                border: 1px solid #e0e0e0;
                color: #333;
            }
            
            .message-sources {
                font-size: 12px;
                color: #666;
                margin-top: 8px;
                padding-top: 8px;
                border-top: 1px solid #eee;
            }
            
            .confidence-badge {
                display: inline-block;
                background: #28a745;
                color: white;
                padding: 2px 8px;
                border-radius: 10px;
                font-size: 11px;
                margin-left: 8px;
            }
            
            .chat-input {
                padding: 20px;
                background: white;
                border-top: 1px solid #e0e0e0;
                display: flex;
                gap: 10px;
            }
            
            .chat-input input {
                flex: 1;
                padding: 12px 16px;
                border: 1px solid #ddd;
                border-radius: 25px;
                outline: none;
                font-size: 14px;
            }
            
            .chat-input input:focus {
                border-color: #1e3c72;
            }
            
            .chat-input button {
                padding: 12px 24px;
                background: #1e3c72;
                color: white;
                border: none;
                border-radius: 25px;
                cursor: pointer;
                font-size: 14px;
                transition: background 0.3s;
            }
            
            .chat-input button:hover {
                background: #2a5298;
            }
            
            .chat-input button:disabled {
                background: #ccc;
                cursor: not-allowed;
            }
            
            .typing-indicator {
                display: none;
                padding: 12px 16px;
                background: white;
                border: 1px solid #e0e0e0;
                border-radius: 18px;
                max-width: 70%;
                margin-bottom: 15px;
            }
            
            .typing-dots {
                display: flex;
                gap: 4px;
            }
            
            .typing-dots span {
                width: 8px;
                height: 8px;
                background: #999;
                border-radius: 50%;
                animation: typing 1.4s infinite;
            }
            
            .typing-dots span:nth-child(2) {
                animation-delay: 0.2s;
            }
            
            .typing-dots span:nth-child(3) {
                animation-delay: 0.4s;
            }
            
            @keyframes typing {
                0%, 60%, 100% {
                    transform: translateY(0);
                }
                30% {
                    transform: translateY(-10px);
                }
            }
        </style>
    </head>
    <body>
        <div class="chat-container">
            <div class="chat-header">
                <h1>Meezan Bank Assistant</h1>
                <p>Ask me anything about Meezan Bank's products and services</p>
            </div>
            
            <div class="chat-messages" id="chatMessages">
                <div class="message bot">
                    <div class="message-content">
                        Welcome! I'm here to help you with information about Meezan Bank's Islamic banking products and services. You can ask me about:
                        <br><br>
                        • Bank accounts and savings
                        • Islamic financing options
                        • Cards and digital banking
                        • Account opening requirements
                        • And much more!
                        <br><br>
                        How can I assist you today?
                    </div>
                </div>
            </div>
            
            <div class="typing-indicator" id="typingIndicator">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
            
            <div class="chat-input">
                <input type="text" id="messageInput" placeholder="Type your message here..." />
                <button id="sendButton">Send</button>
            </div>
        </div>

        <script>
            const chatMessages = document.getElementById('chatMessages');
            const messageInput = document.getElementById('messageInput');
            const sendButton = document.getElementById('sendButton');
            const typingIndicator = document.getElementById('typingIndicator');

            function addMessage(content, isUser = false, sources = [], confidence = null) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
                
                let messageHTML = `<div class="message-content">${content}`;
                
                if (confidence !== null) {
                    messageHTML += `<span class="confidence-badge">${confidence.toFixed(1)}% confident</span>`;
                }
                
                if (sources && sources.length > 0) {
                    messageHTML += `<div class="message-sources">Sources: ${sources.map(s => s.title).join(', ')}</div>`;
                }
                
                messageHTML += `</div>`;
                messageDiv.innerHTML = messageHTML;
                
                chatMessages.appendChild(messageDiv);
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }

            function showTyping() {
                typingIndicator.style.display = 'block';
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }

            function hideTyping() {
                typingIndicator.style.display = 'none';
            }

            async function sendMessage() {
                const message = messageInput.value.trim();
                if (!message) return;

                // Add user message
                addMessage(message, true);
                messageInput.value = '';
                sendButton.disabled = true;
                showTyping();

                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ message: message })
                    });

                    const data = await response.json();
                    
                    hideTyping();
                    
                    if (response.ok) {
                        addMessage(data.answer, false, data.sources, data.confidence);
                    } else {
                        addMessage('Sorry, I encountered an error. Please try again.', false);
                    }
                } catch (error) {
                    hideTyping();
                    addMessage('Sorry, I encountered a connection error. Please try again.', false);
                } finally {
                    sendButton.disabled = false;
                    messageInput.focus();
                }
            }

            sendButton.addEventListener('click', sendMessage);
            messageInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    sendMessage();
                }
            });

            // Focus input on load
            messageInput.focus();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="Meezan Bank RAG Chatbot API is running"
    )

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint"""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        print(f"Received message: {request.message}")
        
        # Generate response using RAG pipeline
        response = rag_pipeline.generate_response(request.message)
        
        print(f"Generated response: {response}")
        
        # Store conversation (optional)
        if request.conversation_id:
            if request.conversation_id not in conversations:
                conversations[request.conversation_id] = []
            conversations[request.conversation_id].append({
                "user": request.message,
                "bot": response["answer"]
            })
        
        return ChatResponse(
            answer=response["answer"],
            sources=response["sources"],
            confidence=response["confidence"],
            conversation_id=request.conversation_id
        )
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/debug")
async def debug_info():
    """Debug endpoint to check system status"""
    try:
        # Test vector database
        test_results = rag_pipeline.vector_db.search("test query", k=1)
        
        return {
            "status": "ok",
            "llm_provider": rag_pipeline.llm_provider,
            "vector_db_loaded": rag_pipeline.vector_db.index is not None,
            "num_chunks": len(rag_pipeline.vector_db.chunks),
            "test_search_results": len(test_results)
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get conversation history"""
    if conversation_id in conversations:
        return {"conversation_id": conversation_id, "messages": conversations[conversation_id]}
    else:
        raise HTTPException(status_code=404, detail="Conversation not found")

if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host=Config.API_HOST,
        port=Config.API_PORT,
        reload=True
    )
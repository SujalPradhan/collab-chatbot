from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

genai.configure(api_key=GEMINI_API_KEY)

# Initialize FastAPI app
app = FastAPI(
    title="Healthcare Chatbot API",
    description="AI-powered healthcare chatbot using Google Gemini",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load system prompt
def load_system_prompt():
    try:
        with open("prompt.txt", "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        return "You are a helpful healthcare assistant."

SYSTEM_PROMPT = load_system_prompt()

# Initialize Gemini model
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    generation_config={
        "temperature": 0.7,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 2048,
    }
)

# Store conversation history (in production, use a proper database)
conversations = {}

# Pydantic models
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    history: Optional[List[Message]] = []

class ChatResponse(BaseModel):
    response: str
    session_id: str

class HealthCheckResponse(BaseModel):
    status: str
    message: str

@app.get("/", response_model=HealthCheckResponse)
async def root():
    """Root endpoint - Health check"""
    return {
        "status": "healthy",
        "message": "Healthcare Chatbot API is running"
    }

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "API is operational"
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for interacting with the healthcare chatbot
    """
    try:
        session_id = request.session_id
        user_message = request.message
        
        # Initialize or retrieve conversation history
        if session_id not in conversations:
            conversations[session_id] = []
        
        # Use provided history if available, otherwise use stored history
        if request.history:
            conversation_history = [
                {"role": msg.role, "parts": [msg.content]} 
                for msg in request.history
            ]
        else:
            conversation_history = conversations[session_id]
        
        # Create chat session with history
        chat_session = model.start_chat(history=conversation_history)
        
        # Prepare the message with system prompt context
        full_message = f"{SYSTEM_PROMPT}\n\nUser: {user_message}"
        
        # Get response from Gemini
        response = chat_session.send_message(full_message)
        bot_response = response.text
        
        # Update conversation history
        conversations[session_id].append({
            "role": "user",
            "parts": [user_message]
        })
        conversations[session_id].append({
            "role": "model",
            "parts": [bot_response]
        })
        
        # Keep only last 10 exchanges to manage memory
        if len(conversations[session_id]) > 20:
            conversations[session_id] = conversations[session_id][-20:]
        
        return {
            "response": bot_response,
            "session_id": session_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.delete("/chat/{session_id}")
async def clear_conversation(session_id: str):
    """
    Clear conversation history for a specific session
    """
    if session_id in conversations:
        del conversations[session_id]
        return {"message": f"Conversation history cleared for session: {session_id}"}
    return {"message": f"No conversation found for session: {session_id}"}

@app.get("/sessions")
async def list_sessions():
    """
    List all active session IDs
    """
    return {
        "active_sessions": list(conversations.keys()),
        "count": len(conversations)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

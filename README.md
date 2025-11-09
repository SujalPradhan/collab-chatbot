# Healthcare Chatbot API

A FastAPI-based healthcare chatbot powered by Google's Gemini AI, designed to provide responsible and accurate healthcare information.

## Features

- 🤖 AI-powered healthcare assistance using Google Gemini
- 💬 Session-based conversation management
- 🔒 CORS-enabled for web integration
- 📝 Comprehensive healthcare system prompt
- 🚑 Emergency situation handling
- 📊 RESTful API design

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Key

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY=your_actual_api_key_here
```

To get a Gemini API key:
- Visit https://makersuite.google.com/app/apikey
- Sign in with your Google account
- Create a new API key

### 3. Run the Application

```bash
python app.py
```

Or using uvicorn directly:
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: `http://localhost:8000`

## API Endpoints

### Health Check
- **GET** `/` - Root endpoint
- **GET** `/health` - Health check

### Chat
- **POST** `/chat` - Send a message to the chatbot

Request body:
```json
{
  "message": "What are the symptoms of flu?",
  "session_id": "user123",
  "history": []
}
```

Response:
```json
{
  "response": "The flu typically presents with...",
  "session_id": "user123"
}
```

### Session Management
- **DELETE** `/chat/{session_id}` - Clear conversation history
- **GET** `/sessions` - List active sessions

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage Example

```python
import requests

url = "http://localhost:8000/chat"
payload = {
    "message": "What should I do if I have a mild fever?",
    "session_id": "user123"
}

response = requests.post(url, json=payload)
print(response.json()["response"])
```

## Important Notes

⚠️ **Medical Disclaimer**: This chatbot is for informational purposes only and does not provide medical diagnoses or replace professional medical advice. Users should always consult qualified healthcare professionals for medical concerns.

## Customization

### Modify the System Prompt
Edit `prompt.txt` to customize the chatbot's behavior and responses.

### Adjust Model Parameters
In `app.py`, modify the `generation_config` in the model initialization:
```python
generation_config={
    "temperature": 0.7,      # Creativity (0.0-1.0)
    "top_p": 0.95,          # Nucleus sampling
    "top_k": 40,            # Top-k sampling
    "max_output_tokens": 2048,  # Response length
}
```

## Production Considerations

1. **Security**:
   - Use environment variables for sensitive data
   - Configure CORS appropriately
   - Implement rate limiting
   - Add authentication/authorization

2. **Scalability**:
   - Use a proper database for conversation storage
   - Implement caching mechanisms
   - Consider containerization (Docker)

3. **Monitoring**:
   - Add logging
   - Implement error tracking
   - Monitor API usage and costs

## License

MIT License - Feel free to use and modify as needed.

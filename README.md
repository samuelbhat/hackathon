# FastAPI LangChain LangGraph Gemini Streaming API

A FastAPI project configured for streaming chat responses using LangChain, LangGraph, and Google's Gemini AI.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your GOOGLE_API_KEY
   ```

3. **Get your Google API Key:**
   - Visit: https://makersuite.google.com/app/apikey
   - Create a new API key
   - Add it to your `.env` file

## Running the Server

```bash
# Development mode with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or run directly
python main.py
```

The API will be available at: `http://localhost:8000`

## API Endpoints

### GET `/`
Returns API information and available endpoints.

### GET `/health`
Health check endpoint.

### POST `/chat`
Stream chat responses using Server-Sent Events (SSE).

**Request Body:**
```json
{
  "prompt": "Hello, how are you?",
  "stream": true,
  "temperature": 0.7,
  "max_tokens": null
}
```

**Response:** Streaming SSE events with chunks of the response.

### POST `/chat/sync`
Non-streaming chat endpoint for synchronous responses.

**Request Body:**
```json
{
  "prompt": "Hello, how are you?",
  "stream": false,
  "temperature": 0.7
}
```

**Response:**
```json
{
  "response": "I'm doing well, thank you!",
  "status": "success"
}
```

## Testing with curl

### Streaming endpoint:
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Tell me a short story", "stream": true}' \
  --no-buffer
```

### Sync endpoint:
```bash
curl -X POST "http://localhost:8000/chat/sync" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello, how are you?"}'
```

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Future Enhancements

This project is set up to support:
- Streaming prompt responses
- LangGraph integration for complex workflows
- Stateful conversations
- Multi-turn dialogues


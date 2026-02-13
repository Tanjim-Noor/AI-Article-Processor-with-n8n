# FastAPI Backend for n8n AI Article Processing

This FastAPI backend serves as a bridge between frontend applications and the n8n AI article processing workflow.

## 📋 Features

- **Input Validation**: Validates email addresses, article URLs, and session IDs using Pydantic
- **n8n Integration**: Seamless communication with n8n webhook for article processing
- **Error Handling**: Comprehensive error handling with retry logic and timeout management
- **Health Monitoring**: Health check endpoints to monitor system status and n8n connectivity
- **Testing Suite**: Built-in test endpoints and comprehensive testing utilities
- **API Documentation**: Auto-generated OpenAPI documentation with interactive UI

## 🚀 Quick Start

### 1. Setup Virtual Environment

```bash
cd backend
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the API Server

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 Prerequisites

Before using this backend, ensure:

1. **n8n is running** on `localhost:5678`
2. **n8n workflow is imported** and active
3. **n8n webhook** is configured at `/webhook-test/article-processor`

## 📡 API Endpoints

### Core Endpoints

#### `GET /`
Basic API information and version

#### `GET /health`
Health check with n8n connectivity status
```json
{
  "status": "healthy",
  "timestamp": "2026-02-13T10:30:00",
  "n8n_connectivity": "connected",
  "services": {
    "fastapi": "running",
    "n8n": "connected",
    "webhook_url": "http://localhost:5678/webhook-test/article-processor"
  }
}
```

#### `POST /article-processor`
Main endpoint for processing articles

**Request:**
```json
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "optional-uuid" // Auto-generated if not provided
}
```

**Response:**
```json
{
  "status": "success",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Article processing completed successfully",
  "timestamp": "2026-02-13T10:30:00",
  "data": {
    "success": true,
    "status_code": 200,
    "data": {} // n8n workflow response
  }
}
```

### Testing Endpoints

#### `GET /test-connectivity`
Test n8n connectivity and webhook availability

#### `POST /test-article`
Test endpoint with sample data for workflow validation

## 🧪 Testing

### Run Test Suite

```bash
python test.py
```

### Run Specific Tests

```bash
# Test health check only
python test.py --health

# Test article processing only
python test.py --article

# Test n8n connectivity only
python test.py --connectivity

# Test input validation only
python test.py --validation
```

### Manual Testing with curl

```bash
# Health check
curl http://localhost:8000/health

# Test connectivity
curl http://localhost:8000/test-connectivity

# Process article
curl -X POST http://localhost:8000/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "article_url": "https://fastapi.tiangolo.com/",
    "session_id": "test-123"
  }'
```

### Testing with Python Requests

```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Process article
payload = {
    "email": "test@example.com",
    "article_url": "https://fastapi.tiangolo.com/"
}
response = requests.post("http://localhost:8000/article-processor", json=payload)
print(response.json())
```

## ⚙️ Configuration

### Environment Variables (Optional)

Create a `.env` file in the backend directory:

```env
N8N_WEBHOOK_URL=http://localhost:5678/webhook-test/article-processor
REQUEST_TIMEOUT=60
MAX_RETRIES=3
LOG_LEVEL=INFO
```

### Modify Configuration

Edit the configuration section in `main.py`:

```python
# Configuration
N8N_WEBHOOK_URL = "http://localhost:5678/webhook-test/article-processor"
REQUEST_TIMEOUT = 60  # seconds
MAX_RETRIES = 3
```

## 🔧 Troubleshooting

### Common Issues

#### 1. n8n Connection Failed
```
HTTPException: 503 Service Unavailable - Cannot connect to n8n
```

**Solution:**
- Ensure n8n is running: `docker compose up -d`
- Verify n8n is accessible at http://localhost:5678
- Check if the workflow is active

#### 2. Webhook Not Found (404)
```
HTTPException: 503 Service Unavailable - n8n workflow not found
```

**Solution:**
- Import the n8n workflow from `AI Article Processing Workflow_v3.json`
- Activate the workflow in n8n
- Verify webhook URL matches: `/webhook-test/article-processor`

#### 3. Timeout Errors
```
HTTPException: 504 Gateway Timeout - n8n workflow processing timeout
```

**Solution:**
- Check n8n workflow execution logs
- Verify external API credentials (Firecrawl, Google Gemini, Google Sheets, Gmail)
- Increase timeout in configuration if needed

#### 4. Input Validation Errors
```
HTTPException: 422 Unprocessable Entity - Input validation failed
```

**Solution:**
- Ensure email is in valid format: `user@domain.com`
- Ensure article_url is a valid HTTP/HTTPS URL
- Check request body format matches API schema

### Debug Mode

Enable debug logging by modifying `main.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

## 📦 Dependencies

- **FastAPI**: Modern web framework for building APIs
- **Uvicorn**: ASGI server for FastAPI
- **httpx**: Async HTTP client for n8n communication
- **Pydantic**: Data validation and parsing with type hints
- **email-validator**: Email address validation

## 🔗 Integration

### Frontend Integration

The backend provides a REST API that can be consumed by any frontend:

```javascript
// JavaScript/TypeScript example
const processArticle = async (email, articleUrl) => {
  const response = await fetch('http://localhost:8000/article-processor', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      email: email,
      article_url: articleUrl
    })
  });
  
  return await response.json();
};
```

### n8n Workflow Integration

The backend sends this payload to n8n:

```json
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "uuid-v4-string"
}
```

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation with request/response examples and the ability to test endpoints directly from the browser.

## 🚀 Production Deployment

For production deployment:

1. **Set environment variables**
2. **Configure proper logging**
3. **Use a production ASGI server** (Gunicorn + Uvicorn)
4. **Add authentication and rate limiting**
5. **Configure CORS if needed for frontend integration**
6. **Set up monitoring and health checks**

Example production run:
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```
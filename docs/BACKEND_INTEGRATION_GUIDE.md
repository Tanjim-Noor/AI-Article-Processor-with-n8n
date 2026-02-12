# Backend Integration Guide - n8n Article Processor

## Overview

This guide explains how to integrate the n8n Article Processing Workflow with your FastAPI/Flask backend.

## Integration Flow

```
Frontend (Lovable/Streamlit)
    ↓ (email, article_url)
Backend API (FastAPI/Flask)
    ↓ Generates session_id
    ↓ POST to n8n webhook
n8n Workflow
    ↓ (processes article)
Results stored in Google Sheets + Email sent
```

## Quick Integration Example

### FastAPI Implementation

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import uuid
from datetime import datetime

app = FastAPI()

class ArticleProcessorRequest(BaseModel):
    email: str
    article_url: str

@app.post("/api/process-article")
async def process_article(request: ArticleProcessorRequest):
    """
    Endpoint to process an article.
    Sends request to n8n webhook.
    """
    # Generate unique session ID
    session_id = str(uuid.uuid4())
    
    # Prepare payload for n8n
    payload = {
        "email": request.email,
        "article_url": request.article_url,
        "session_id": session_id,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    # Send to n8n webhook
    n8n_webhook_url = "https://your-n8n-instance.com/webhook/article-processor"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                n8n_webhook_url,
                json=payload,
                timeout=30.0
            )
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "message": "Article processing started",
                    "session_id": session_id,
                    "data": response.json()
                }
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"n8n webhook failed: {response.text}"
                )
                
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=504,
                detail="n8n webhook timeout - article processing delayed"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error: {str(e)}"
            )

@app.get("/api/process-status/{session_id}")
async def get_process_status(session_id: str):
    """
    Optional: Query processing status.
    You can store session status in a database.
    """
    # This would typically query a database
    # For now, return mock response
    return {
        "session_id": session_id,
        "status": "processing",
        "message": "Article is being processed"
    }
```

### Flask Implementation

```python
from flask import Flask, request, jsonify
from datetime import datetime
import uuid
import requests

app = Flask(__name__)

@app.route('/api/process-article', methods=['POST'])
def process_article():
    """
    Endpoint to process an article.
    Sends request to n8n webhook.
    """
    data = request.get_json()
    
    # Validate input
    if not data or 'email' not in data or 'article_url' not in data:
        return jsonify({
            "error": "Missing email or article_url"
        }), 400
    
    # Generate unique session ID
    session_id = str(uuid.uuid4())
    
    # Prepare payload for n8n
    payload = {
        "email": data['email'],
        "article_url": data['article_url'],
        "session_id": session_id,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    # Send to n8n webhook
    n8n_webhook_url = "https://your-n8n-instance.com/webhook/article-processor"
    
    try:
        response = requests.post(
            n8n_webhook_url,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return jsonify({
                "status": "success",
                "message": "Article processing started",
                "session_id": session_id,
                "data": response.json()
            }), 200
        else:
            return jsonify({
                "error": f"n8n webhook failed: {response.text}"
            }), response.status_code
            
    except requests.Timeout:
        return jsonify({
            "error": "n8n webhook timeout - article processing delayed",
            "session_id": session_id
        }), 504
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

@app.route('/api/process-status/<session_id>', methods=['GET'])
def get_process_status(session_id):
    """
    Optional: Query processing status.
    """
    return jsonify({
        "session_id": session_id,
        "status": "processing",
        "message": "Article is being processed"
    }), 200

if __name__ == '__main__':
    app.run(debug=True)
```

## Request/Response Examples

### Request to Backend

```bash
curl -X POST http://localhost:8000/api/process-article \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "article_url": "https://medium.com/@author/article-title"
  }'
```

### Backend Response

```json
{
  "status": "success",
  "message": "Article processing started",
  "session_id": "a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5",
  "data": {
    "status": "success",
    "message": "Article processed successfully",
    "session_id": "a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5",
    "processed_at": "2024-02-12T10:30:00.000Z"
  }
}
```

### User Receives Email

The user will receive an email with:
```
Subject: 📄 Article Summary & Insights - Session a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5

Body:
📋 Article Summary
[3-5 sentence summary of the article]

💡 Key Insights
[Numbered list of 3-5 key insights]

📎 Article URL: [link to article]
🔐 Session ID: a1b2c3d4-e5f6-g7h8-i9j0-k1l2m3n4o5
⏰ Processed at: 2/12/2024, 10:30:00 AM
```

## Configuration

### Environment Variables

Set these in your backend service:

```bash
# n8n webhook URL
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/article-processor

# Optional: Request timeout (seconds)
N8N_REQUEST_TIMEOUT=30

# Optional: Retry attempts
N8N_RETRY_ATTEMPTS=3
```

### Configuration Class (FastAPI)

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    n8n_webhook_url: str = "https://your-n8n-instance.com/webhook/article-processor"
    n8n_request_timeout: int = 30
    n8n_retry_attempts: int = 3
    
    class Config:
        env_file = ".env"

settings = Settings()
```

## Database Integration (Optional)

### Store Session Status in Database

```python
from sqlalchemy import Column, String, DateTime, Enum
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class ProcessingSession(Base):
    __tablename__ = "processing_sessions"
    
    class Status(str, enum.Enum):
        PENDING = "pending"
        PROCESSING = "processing"
        COMPLETED = "completed"
        FAILED = "failed"
    
    session_id = Column(String, primary_key=True)
    email = Column(String, nullable=False)
    article_url = Column(String, nullable=False)
    status = Column(Enum(Status), default=Status.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(String, nullable=True)

# Usage in endpoint
@app.post("/api/process-article")
async def process_article(request: ArticleProcessorRequest, db: Session = Depends(get_db)):
    session_id = str(uuid.uuid4())
    
    # Create DB record
    db_session = ProcessingSession(
        session_id=session_id,
        email=request.email,
        article_url=request.article_url,
        status=ProcessingSession.Status.PENDING
    )
    db.add(db_session)
    db.commit()
    
    # ... send to n8n webhook ...
    
    # Update status
    db_session.status = ProcessingSession.Status.PROCESSING
    db.commit()
    
    return {"session_id": session_id}
```

## Error Handling

### Retry Logic

```python
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
async def send_to_n8n(payload: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://your-n8n-instance.com/webhook/article-processor",
            json=payload,
            timeout=30.0
        )
        response.raise_for_status()
        return response.json()
```

### Graceful Degradation

```python
@app.post("/api/process-article")
async def process_article(request: ArticleProcessorRequest):
    session_id = str(uuid.uuid4())
    payload = {
        "email": request.email,
        "article_url": request.article_url,
        "session_id": session_id
    }
    
    try:
        # Try to send to n8n
        response = await send_to_n8n(payload)
        return {
            "status": "success",
            "session_id": session_id
        }
    except Exception as e:
        # Log error
        logger.error(f"n8n webhook failed: {str(e)}")
        
        # Return success anyway - processing will happen in background
        # Or queue for retry
        queue_for_retry(payload)
        
        return {
            "status": "queued",
            "message": "Processing queued for processing",
            "session_id": session_id
        }
```

## Rate Limiting

### Implement Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/process-article")
@limiter.limit("10/minute")
async def process_article(request: ArticleProcessorRequest, _=Depends()):
    # Implementation...
```

## Webhooks from n8n (Optional)

### Receive Status Updates from n8n

If you want to update your database when n8n completes processing:

```python
@app.post("/api/webhook/n8n-status")
async def n8n_webhook(payload: dict, db: Session = Depends(get_db)):
    """
    Webhook endpoint to receive status updates from n8n.
    Configure this in n8n Webhook Response node.
    """
    session_id = payload.get("session_id")
    status = payload.get("status")
    
    # Update database
    session = db.query(ProcessingSession).filter(
        ProcessingSession.session_id == session_id
    ).first()
    
    if session:
        session.status = status
        if status == "completed":
            session.completed_at = datetime.utcnow()
        db.commit()
    
    return {"status": "received"}
```

## Testing

### Unit Test Example

```python
import pytest
from unittest.mock import patch, AsyncMock

@pytest.mark.asyncio
@patch('httpx.AsyncClient.post')
async def test_process_article_success(mock_post):
    # Mock n8n response
    mock_post.return_value = AsyncMock(
        status_code=200,
        json=lambda: {"status": "success"}
    )
    
    response = await process_article(
        ArticleProcessorRequest(
            email="test@example.com",
            article_url="https://example.com/article"
        )
    )
    
    assert response["status"] == "success"
    assert "session_id" in response
    mock_post.assert_called_once()
```

## Monitoring

### Log Processing Events

```python
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger()
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger.addHandler(logHandler)

@app.post("/api/process-article")
async def process_article(request: ArticleProcessorRequest):
    session_id = str(uuid.uuid4())
    
    logger.info("article_processing_started", extra={
        "session_id": session_id,
        "email": request.email,
        "url": request.article_url
    })
    
    # ... process ...
    
    logger.info("article_processing_completed", extra={
        "session_id": session_id,
        "status": "success"
    })
```

## Production Checklist

- [ ] n8n webhook URL configured
- [ ] Timeout values appropriate for your use case
- [ ] Retry logic implemented
- [ ] Error logging in place
- [ ] Rate limiting configured
- [ ] Database for session tracking (optional)
- [ ] Monitoring/alerting set up
- [ ] CORS configured if frontend is different domain
- [ ] HTTPS enforced
- [ ] Input validation on all endpoints

## Common Issues

### Webhook Returns 404
- Verify n8n webhook URL is correct
- Ensure n8n workflow is active
- Check firewall rules

### Timeout Errors
- Increase timeout value in backend
- Check n8n performance
- Consider queuing/batch processing

### Invalid Email in Webhook
- Validate email format in backend before sending to n8n
- Good UX: show validation error to user

### Article Fetching Fails
- Some sites block scraping - add headers/proxy
- Verify article URL is valid
- Check n8n can access external URLs

---

**Last Updated**: February 12, 2026
**Version**: 1.0

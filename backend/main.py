"""
FastAPI Backend for n8n AI Article Processing - Modern Implementation
====================================================================

This implementation uses the latest patterns and best practices:
- Modern FastAPI lifespan events with asynccontextmanager
- Pydantic v2 with proper field configuration using json_schema_extra
- httpx AsyncClient with connection pooling and retry logic
- Structured logging with context management
- Comprehensive error handling with specific exception types
"""

import asyncio
import sys
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Dict, Any, Optional

import httpx
import structlog
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, HttpUrl, Field, ValidationError

# Configure structured logging based on environment
shared_processors = [
    structlog.stdlib.filter_by_level,
    structlog.stdlib.add_logger_name, 
    structlog.stdlib.add_log_level,
    structlog.contextvars.merge_contextvars,
    structlog.processors.TimeStamper(fmt="iso"),
    structlog.processors.StackInfoRenderer(),
]

if sys.stderr.isatty():
    # Pretty console output for development
    processors = shared_processors + [
        structlog.dev.ConsoleRenderer(exception_formatter=structlog.dev.rich_traceback),
    ]
else:
    # JSON output for production
    processors = shared_processors + [
        structlog.processors.dict_tracebacks,
        structlog.processors.JSONRenderer(),
    ]

structlog.configure(
    processors=processors,
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger("n8n_api")

# Configuration
N8N_WEBHOOK_URL = "http://localhost:5678/webhook-test/article-processor"
N8N_BASE_URL = "http://localhost:5678"
REQUEST_TIMEOUT = 60.0
MAX_RETRIES = 3
CONNECTION_POOL_SIZE = 20
KEEPALIVE_CONNECTIONS = 5

# Global HTTP client (initialized in lifespan)
http_client: Optional[httpx.AsyncClient] = None

# Modern Pydantic models with proper field configuration
class ArticleProcessingRequest(BaseModel):
    """Request model for article processing with validation."""
    
    email: EmailStr = Field(
        description="User email address for receiving processing results",
        json_schema_extra={"examples": ["user@example.com"]}
    )
    article_url: HttpUrl = Field(
        description="URL of the article to process and analyze", 
        json_schema_extra={"examples": ["https://example.com/sample-article"]}
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session ID (auto-generated if not provided)",
        json_schema_extra={"examples": ["550e8400-e29b-41d4-a716-446655440000"]}
    )

    def __init__(self, **data):
        if not data.get('session_id'):
            data['session_id'] = str(uuid.uuid4())
        super().__init__(**data)

class ProcessingResult(BaseModel):
    """Result from n8n workflow processing."""
    
    success: bool = Field(description="Processing success status")
    status_code: int = Field(description="HTTP status code from n8n") 
    data: Optional[Dict[str, Any]] = Field(default=None, description="n8n response data")
    execution_time: Optional[float] = Field(default=None, description="Processing time in seconds")

class ArticleProcessingResponse(BaseModel):
    """Response for successful article processing."""
    
    status: str = Field(description="Processing status")
    session_id: str = Field(description="Session ID for tracking")
    message: str = Field(description="Status message")
    timestamp: datetime = Field(description="Processing timestamp")
    result: Optional[ProcessingResult] = Field(default=None, description="Processing results")

class HealthCheckResponse(BaseModel):
    """Health check response."""
    
    status: str = Field(description="Overall service status")
    timestamp: datetime = Field(description="Health check timestamp")
    n8n_connectivity: str = Field(description="n8n connection status")
    services: Dict[str, str] = Field(description="Service statuses")
    version: str = Field(description="API version")

class ErrorResponse(BaseModel):
    """Error response model."""
    
    status: str = Field(description="Error status")
    message: str = Field(description="Error message")
    timestamp: datetime = Field(description="Error timestamp")
    session_id: Optional[str] = Field(default=None, description="Session ID if available")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Error details")

# Utility functions
async def check_n8n_connectivity() -> bool:
    """Check if n8n service is accessible."""
    try:
        if http_client is None:
            return False
            
        response = await http_client.get(f"{N8N_BASE_URL}/", timeout=5.0)
        is_accessible = response.status_code == 200
        
        log = logger.bind(n8n_url=N8N_BASE_URL, status_code=response.status_code)
        if is_accessible:
            log.debug("n8n connectivity verified")
        else:
            log.warning("n8n connectivity failed")
            
        return is_accessible
        
    except Exception as exc:
        logger.warning("n8n connectivity check failed", error=str(exc))
        return False

async def send_to_n8n_webhook(payload: Dict[str, Any], session_id: str) -> ProcessingResult:
    """Send payload to n8n webhook with retry logic."""
    if http_client is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="HTTP client not initialized"
        )
    
    log = logger.bind(session_id=session_id, webhook_url=N8N_WEBHOOK_URL)
    start_time = datetime.now()
    
    for attempt in range(MAX_RETRIES):
        try:
            attempt_log = log.bind(attempt=attempt + 1, max_retries=MAX_RETRIES)
            attempt_log.info("sending webhook request", payload_keys=list(payload.keys()))
            
            response = await http_client.post(
                N8N_WEBHOOK_URL,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            if response.status_code >= 400:
                response_text = response.text if response.content else "No response"
                attempt_log.error("n8n webhook error",
                                  status_code=response.status_code,
                                  response_text=response_text[:500])
                
                if response.status_code == 404:
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="n8n workflow not found. Ensure workflow is active."
                    )
                elif response.status_code >= 500 and attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=f"n8n workflow error: HTTP {response.status_code}"
                    )
            
            try:
                response_data = response.json() if response.content else {}
            except Exception:
                response_data = {"raw_response": response.text}
            
            attempt_log.info("n8n webhook success", execution_time=execution_time)
            
            return ProcessingResult(
                success=True,
                status_code=response.status_code,
                data=response_data,
                execution_time=execution_time
            )
            
        except httpx.ConnectError as exc:
            attempt_log.warning("n8n connection error", error=str(exc))
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(1)
                continue
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Cannot connect to n8n. Ensure n8n is running."
            )
            
        except httpx.TimeoutException as exc:
            execution_time = (datetime.now() - start_time).total_seconds() 
            attempt_log.warning("n8n timeout error", error=str(exc), execution_time=execution_time)
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(2 ** attempt)
                continue
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="n8n workflow timeout. Request taking longer than expected."
            )
            
        except Exception as exc:
            attempt_log.error("unexpected n8n error", error=str(exc), exc_info=True)
            if attempt < MAX_RETRIES - 1:
                continue
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unexpected error processing request"
            )
    
    log.error("n8n webhook retries exhausted")
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Failed to process request after multiple attempts"
    )

# Modern FastAPI lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    global http_client
    
    # Startup
    logger.info("starting n8n API service", webhook_url=N8N_WEBHOOK_URL)
    
    # Initialize HTTP client with modern configuration
    timeout_config = httpx.Timeout(
        connect=10.0,
        read=REQUEST_TIMEOUT,
        write=10.0,
        pool=10.0
    )
    
    limits_config = httpx.Limits(
        max_connections=CONNECTION_POOL_SIZE,
        max_keepalive_connections=KEEPALIVE_CONNECTIONS
    )
    
    http_client = httpx.AsyncClient(
        timeout=timeout_config,
        limits=limits_config,
        follow_redirects=True
    )
    
    # Test connectivity at startup
    is_connected = await check_n8n_connectivity()
    if is_connected:
        logger.info("n8n connectivity verified")
    else:
        logger.warning("n8n connectivity check failed - n8n may not be running")
    
    yield
    
    # Shutdown
    logger.info("shutting down n8n API service")
    if http_client:
        await http_client.aclose()
    logger.info("shutdown complete")

# FastAPI application with modern configuration
app = FastAPI(
    title="n8n AI Article Processing API",
    description="Backend API for n8n AI article processing with modern FastAPI patterns",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS to allow local development origins (any localhost port) and production hosts
app.add_middleware(
    CORSMiddleware,
    # Allow any localhost / 127.0.0.1 origin (any port) during development using a regex
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "Accept",
        "Origin",
        "X-Requested-With",
    ],
    expose_headers=["Content-Disposition"],
)

# API endpoints
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "n8n AI Article Processing API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "status": "running"
    }

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Comprehensive health check endpoint."""
    logger.debug("health check requested")
    
    timestamp = datetime.now()
    n8n_status = "connected" if await check_n8n_connectivity() else "disconnected"
    overall_status = "healthy" if n8n_status == "connected" else "degraded"
    
    response = HealthCheckResponse(
        status=overall_status,
        timestamp=timestamp,
        n8n_connectivity=n8n_status,
        version="1.0.0",
        services={
            "fastapi": "running",
            "n8n": n8n_status,
            "http_client": "initialized" if http_client else "not_initialized",
            "webhook_url": N8N_WEBHOOK_URL
        }
    )
    
    logger.info("health check completed", status=overall_status, n8n_connectivity=n8n_status)
    
    return response

@app.post("/article-processor", response_model=ArticleProcessingResponse)
async def process_article(request: ArticleProcessingRequest):
    """Main endpoint to process articles through n8n workflow."""
    log = logger.bind(
        session_id=request.session_id,
        email=str(request.email),
        article_url=str(request.article_url)
    )
    
    log.info("article processing started")
    
    try:
        payload = {
            "email": str(request.email),
            "article_url": str(request.article_url),
            "session_id": request.session_id
        }
        
        processing_result = await send_to_n8n_webhook(payload, request.session_id)
        
        response = ArticleProcessingResponse(
            status="success",
            session_id=request.session_id,
            message="Article processing completed successfully",
            timestamp=datetime.now(),
            result=processing_result
        )
        
        log.info("article processing completed", execution_time=processing_result.execution_time)
        
        return response
        
    except HTTPException:
        log.error("article processing failed")
        raise
    except ValidationError as exc:
        log.error("validation error", validation_errors=exc.errors())
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Input validation failed: {str(exc)}"
        )
    except Exception as exc:
        log.error("unexpected error", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@app.post("/test-article", response_model=ArticleProcessingResponse)
async def test_article_processing():
    """Test endpoint with sample data for workflow validation."""
    logger.info("test article processing initiated")
    
    test_request = ArticleProcessingRequest(
        email="test@example.com",
        article_url="https://docs.python.org/3/tutorial/introduction.html"
    )
    
    return await process_article(test_request)

@app.get("/test-connectivity")
async def test_connectivity():
    """Test endpoint to verify n8n connectivity."""
    logger.info("connectivity test requested")
    
    try:
        is_connected = await check_n8n_connectivity()
        
        if is_connected:
            result = {
                "status": "success",
                "message": "n8n is accessible and responding",
                "n8n_base_url": N8N_BASE_URL,
                "webhook_url": N8N_WEBHOOK_URL,
                "timestamp": datetime.now().isoformat()
            }
            logger.info("connectivity test passed")
            return result
        else:
            logger.warning("connectivity test failed")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="n8n is not accessible. Ensure n8n is running."
            )
            
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("connectivity test error", error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Connectivity test failed: {str(exc)}"
        )

# Modern exception handlers
@app.exception_handler(ValidationError)
async def validation_exception_handler(request, exc: ValidationError):
    """Handle Pydantic validation errors."""
    session_id = getattr(request.state, 'session_id', None)
    
    logger.error("validation error occurred", 
                 session_id=session_id,
                 validation_errors=exc.errors())
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(
            status="validation_error",
            message="Request validation failed",
            timestamp=datetime.now(),
            session_id=session_id,
            details={"validation_errors": exc.errors()}
        ).model_dump()
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Handle HTTP exceptions."""
    session_id = getattr(request.state, 'session_id', None)
    
    logger.error("http exception occurred",
                 session_id=session_id,
                 status_code=exc.status_code,
                 detail=exc.detail)
    
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status="http_error",
            message=exc.detail,
            timestamp=datetime.now(),
            session_id=session_id,
            details={"status_code": exc.status_code}
        ).model_dump()
    )

if __name__ == "__main__":
    import uvicorn
    
    logger.info("starting uvicorn server")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
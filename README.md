# AI Article Processing Workflow

A comprehensive AI-powered article processing system that integrates frontend, backend, and n8n workflow automation to summarize articles and extract key insights.

## 📹 Demo Video

Watch the complete end-to-end demonstration of the system in action:

👉 **[View Demo Video](https://drive.google.com/file/d/1aZa5w1nBCPqpxb1jBFVowIu6aB3o9pNv/view?usp=sharing)**

The video showcases:
- User interface for article submission
- End-to-end processing workflow
- Google Sheets data storage
- Email notification delivery

---

## 📋 Project Overview

This project implements a complete AI workflow system where users can submit article URLs and receive:

1. **AI-Generated Summaries** - Concise 3-5 sentence summaries of articles
2. **Key Insights** - 5 actionable takeaways from the content
3. **Automated Data Storage** - Results saved to Google Sheets
4. **Email Notifications** - Results delivered directly to users

The system demonstrates modern integration patterns connecting a React frontend, FastAPI backend, and n8n workflow orchestration with AI models.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                        │
│  - Article URL input                                         │
│  - Email address input                                       │
│  - Real-time status monitoring                               │
│  - Dark mode support                                         │
└────────────────┬────────────────────────────────────────────┘
                 │ POST /process-article
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  - Input validation (email, URL)                             │
│  - Session ID generation                                     │
│  - n8n webhook communication                                 │
│  - Error handling & retry logic                              │
│  - Health check monitoring                                   │
└────────────────┬────────────────────────────────────────────┘
                 │ Webhook POST with payload
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   n8n Workflow (v7)                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 1. Webhook Trigger                                  │   │
│  │    Receives: { email, article_url, session_id }   │   │
│  └────────────────┬────────────────────────────────────┘   │
│                   ▼                                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 2. HTTP Request (Web Scraping)                      │   │
│  │    Fetches article content from URL                │   │
│  └────────────────┬────────────────────────────────────┘   │
│                   ▼                                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 3. Extract & Clean Text                             │   │
│  │    Removes HTML, normalizes whitespace              │   │
│  │    Handles multiple content formats                 │   │
│  └────────────────┬────────────────────────────────────┘   │
│                   ├──────────────────┬────────────────┐    │
│                   ▼                  ▼                ▼    │
│  ┌──────────────────────┐  ┌──────────────────────────┐   │
│  │ 4. Summarize Article │  │ 5. Extract Insights      │   │
│  │    Uses Google       │  │    Uses Google           │   │
│  │    Gemini Model      │  │    Gemini Model          │   │
│  │    Generates 3-5     │  │    Generates numbered    │   │
│  │    sentence summary  │  │    list of 5 insights    │   │
│  └──────────────────────┘  └──────────────────────────┘   │
│                   │                  │                     │
│                   └──────────────────┬─────────────────┐   │
│                                      ▼                 ▼   │
│                  ┌────────────────────────────────────────┐ │
│                  │ 6. Merge Results                       │ │
│                  │    Combines summary & insights        │ │
│                  └────────────────┬─────────────────────┘ │
│                                   ▼                       │
│                  ┌────────────────────────────────────────┐ │
│                  │ 7. Format Results                      │ │
│                  │    Structures output data              │ │
│                  └────────────────┬─────────────────────┘ │
│                                   ├──────────────┬────┐   │
│                                   ▼              ▼    ▼   │
│           ┌──────────────────────────────┐  ┌───────────────┐
│           │ 8. Google Sheets Append      │  │ 9. Send Email │
│           │    Stores:                   │  │    Sends:     │
│           │    - session_id              │  │    - summary  │
│           │    - article_url             │  │    - insights │
│           │    - summary                 │  └───────────────┘
│           │    - insights                │         │
│           │    - email                   │         │
│           │    - timestamp               │         │
│           └──────────────────────────────┘         │
│                                                    │
└────────────────────────────────────────────────────┘
                           │
                           ▼
              ┌──────────────────────────┐
              │ Backend Response         │
              │ Returns success status   │
              │ with session_id          │
              └──────────────────────────┘
```

---

## 🎯 Key Features

### Frontend (React + TypeScript)
- ✅ **Form Validation** - Email and URL validation using Zod
- ✅ **Real-time Status** - Health checks for backend and n8n connectivity
- ✅ **Dark Mode** - Theme toggle with local storage persistence
- ✅ **Error Handling** - User-friendly error messages and alerts
- ✅ **Responsive Design** - Mobile-friendly using Tailwind CSS
- ✅ **Loading States** - Visual feedback during processing

### Backend (FastAPI)
- ✅ **Async Processing** - Modern async/await patterns
- ✅ **Input Validation** - Pydantic models with email & URL validation
- ✅ **Retry Logic** - Exponential backoff for failed requests
- ✅ **Session Management** - Unique session IDs for tracking
- ✅ **CORS Support** - Configured for local development
- ✅ **API Documentation** - Interactive Swagger and ReDoc documentation
- ✅ **Health Checks** - Monitor backend and n8n connectivity
- ✅ **Structured Logging** - Context-aware logging with structlog

### n8n Workflow (v7)
- ✅ **Webhook Integration** - Receives article processing requests
- ✅ **Web Scraping** - HTTP Request node fetches article content
- ✅ **Content Cleaning** - Robust text extraction from HTML
- ✅ **AI Summarization** - Google Gemini generates 3-5 sentence summaries
- ✅ **Insights Extraction** - Google Gemini extracts 5 key insights
- ✅ **Google Sheets Integration** - Appends results to spreadsheet
- ✅ **Email Notifications** - Sends results to user email
- ✅ **Error Handling** - Defensive coding with fallback strategies

---

## 📦 Technology Stack

### Frontend
- **React 19** - Modern UI framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **react-hook-form** - Efficient form handling
- **Zod** - Schema validation
- **Axios** - HTTP client

### Backend
- **FastAPI** - Modern async Python web framework
- **Pydantic** - Data validation using Python type hints
- **httpx** - Async HTTP client
- **structlog** - Structured logging
- **Uvicorn** - ASGI application server

### Workflow & AI
- **n8n** - Workflow automation platform
- **Google Gemini** - AI model for summarization and insights
- **Google Sheets** - Data storage
- **Gmail** - Email notifications

### Infrastructure
- **Docker** - Containerization for n8n
- **Docker Compose** - Multi-container orchestration

---

## 📂 Project Structure

```
AI Agent Project with n8n/
├── frontend/                          # React application
│   ├── src/
│   │   ├── components/
│   │   │   ├── ArticleProcessorForm.tsx
│   │   │   └── ui/
│   │   │       ├── alert.tsx
│   │   │       ├── button.tsx
│   │   │       ├── card.tsx
│   │   │       └── input.tsx
│   │   ├── lib/
│   │   │   ├── api.ts                # API client
│   │   │   └── utils.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
│
├── backend/                           # FastAPI application
│   ├── main.py                       # Modern async implementation
│   ├── main_modern.py                # Alternative implementation
│   ├── requirements.txt               # Python dependencies
│   ├── test.py                       # Test utilities
│   └── README.md
│
├── AI Article Processing Workflow_v7.json  # n8n workflow (latest)
├── docker-compose.yml                # Docker configuration
└── data/                             # n8n data volume
```

---

## 🚀 Getting Started

### Prerequisites

- **Node.js** (v18 or higher) - For frontend
- **Python** (v3.9 or higher) - For backend
- **Docker & Docker Compose** - For n8n
- **Google Cloud API Keys** - For Gmail, Sheets, and Gemini (optional for testing)

### 1. Start n8n (Workflow Engine)

```bash
docker-compose up -d
```

This starts n8n at `http://localhost:5678`

**First-time setup:**
- Open `http://localhost:5678` in browser
- Create admin account
- Import workflow from `AI Article Processing Workflow_v7.json`
- Configure credentials:
  - Google Sheets OAuth
  - Gmail OAuth
  - Google Gemini API key

### 2. Setup Backend (FastAPI)

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start API server
python main.py
```

Backend will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs

### 3. Setup Frontend (React)

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at `http://localhost:5173`

---

## 💡 API Endpoints

### Process Article
```http
POST /process-article
Content-Type: application/json

{
  "email": "user@example.com",
  "article_url": "https://example.com/article"
}
```

**Response:**
```json
{
  "status": "success",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Article processing initiated",
  "timestamp": "2024-02-15T10:30:00Z",
  "result": {
    "success": true,
    "status_code": 200,
    "data": { ... },
    "execution_time": 45.23
  }
}
```

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-02-15T10:30:00Z",
  "n8n_connectivity": "connected",
  "services": {
    "fastapi": "operational",
    "n8n": "operational"
  },
  "version": "1.0.0"
}
```

---

## 🔄 Data Flow Example

### User Journey

1. **User Input** (Frontend)
   ```
   Email: john@example.com
   Article URL: https://example.com/ai-trends-2024
   ```

2. **Session Creation** (Backend)
   ```
   Session ID: 550e8400-e29b-41d4-a716-446655440000
   ```

3. **n8n Processing** (Workflow)
   - Fetches article content
   - Extracts and cleans text
   - Generates summary
   - Extracts 5 key insights
   - Stores in Google Sheets
   - Sends email to user

4. **Results**
   ```
   Summary: "AI trends for 2024 focus on..."
   Insights:
   1. Large language models continue evolving
   2. AI accessibility increases
   3. Regulatory frameworks emerging
   4. Enterprise adoption accelerates
   5. Ethical considerations gain importance
   ```

---

## 🔐 Configuration

### Environment Variables

Create a `.env` file in the backend directory if needed:

```
N8N_WEBHOOK_URL=http://localhost:5678/webhook-test/article-processor
N8N_BASE_URL=http://localhost:5678
REQUEST_TIMEOUT=60.0
MAX_RETRIES=3
```

### n8n Credentials

Required integrations to configure in n8n:

1. **Google Sheets**
   - OAuth2 with necessary scopes
   - Spreadsheet ID configured

2. **Gmail**
   - OAuth2 authentication
   - Sender email configured

3. **Google Gemini API**
   - API key for model access
   - Model: `models/gemma-3-27b-it`

---

## ✨ Workflow Components

### Node Descriptions

| Node | Purpose | Details |
|------|---------|---------|
| **Webhook Trigger** | Entry point | Receives `{ email, article_url, session_id }` |
| **HTTP Request** | Web scraping | Fetches article content from URL |
| **Extract & Clean Text** | Content prep | JavaScript code: removes HTML, normalizes text |
| **Summarize Article** | AI task | Generates 3-5 sentence summary |
| **Extract Insights** | AI task | Generates 5 key insights |
| **Merge** | Data processing | Combines parallel processing results |
| **Format Results** | Output prep | Structures final output |
| **Google Sheets** | Data storage | Appends row with results |
| **Gmail** | Notifications | Sends email to user |
| **Respond to Webhook** | Response | Returns status to backend |

---

## 🧪 Testing

### Test Article URLs

Try these articles for testing:

1. **Tech News**
   ```
   https://www.theverge.com/
   ```

2. **Medium Articles**
   ```
   https://medium.com/
   ```

3. **Blog Posts**
   ```
   https://technewstoday.com/
   ```

### Manual Testing

1. Open frontend: `http://localhost:5173`
2. Enter test email and article URL
3. Submit form
4. Check Google Sheets for results
5. Verify email received

---

## 📊 Google Sheets Data Structure

The workflow appends rows with the following columns:

| Column | Example | Notes |
|--------|---------|-------|
| `session_id` | 550e8400-e29b-41d4-a716-446655440000 | Unique identifier |
| `article_url` | https://example.com/article | Source URL |
| `summary` | AI is transforming industries... | Generated summary |
| `insights` | 1. Point one\n2. Point two... | Numbered list |
| `email` | user@example.com | User email |
| `timestamp` | 2024-02-15T10:30:00Z | Processing time |

---

## 🐛 Troubleshooting

### Backend Issues

**"Cannot connect to n8n"**
- Ensure n8n is running: `docker ps`
- Check n8n is accessible: `http://localhost:5678`

**"Article URL not found"**
- Verify article URL is publicly accessible
- Check HTTP Request node in n8n for 404 responses

**"Email not sent"**
- Verify Gmail credentials in n8n
- Check email address is valid
- Review Gmail OAuth permissions

### Frontend Issues

**API connection failed**
- Ensure backend is running: `http://localhost:8000`
- Check browser console for CORS errors
- Verify backend is configured for localhost CORS

**Form validation errors**
- Email must be valid format
- URL must start with `http://` or `https://`

### n8n Issues

**Workflow not triggering**
- Check webhook URL in backend configuration
- Ensure workflow is activated (toggle in n8n)
- Review n8n logs for webhook requests

**Google Sheets not updating**
- Verify Google Sheets credentials are valid
- Check spreadsheet ID is correct
- Ensure service account has write access

---

## 📝 Code Examples

### Frontend: Submitting Article

```typescript
import { processArticle } from '@/lib/api';

const response = await processArticle({
  email: 'user@example.com',
  article_url: 'https://example.com/article'
});

console.log(`Session ID: ${response.session_id}`);
```

### Backend: Processing Request

```python
@app.post("/process-article", response_model=ArticleProcessingResponse)
async def process_article(request: ArticleProcessingRequest):
    session_id = request.session_id or str(uuid.uuid4())
    
    payload = {
        "email": request.email,
        "article_url": str(request.article_url),
        "session_id": session_id
    }
    
    result = await send_to_n8n_webhook(payload, session_id)
    
    return ArticleProcessingResponse(
        status="success",
        session_id=session_id,
        message="Article processing initiated",
        timestamp=datetime.now(),
        result=result
    )
```

### n8n: Extract & Clean Text

```javascript
// Robust text extraction from HTML or JSON responses
const httpResponse = items[0].json || {};
let raw = (typeof httpResponse.body === 'string' && httpResponse.body) ||
          (typeof httpResponse.data === 'string' && httpResponse.data) || '';

// Remove HTML tags and decode entities
if (/<[^>]+>/.test(raw)) {
  raw = raw.replace(/<[^>]+>/g, ' ')
           .replace(/&nbsp;/g, ' ')
           .replace(/&amp;/g, '&');
}

// Normalize whitespace
let text = raw.replace(/\n{2,}/g, '\n')
              .replace(/[ \t]{2,}/g, ' ')
              .trim();

return [{ json: { cleaned_text: text } }];
```

---

## 📈 Performance

### Typical Processing Time
- Article fetching: 2-5 seconds
- Text extraction: 1-2 seconds
- AI summarization: 5-10 seconds
- AI insights extraction: 5-10 seconds
- Google Sheets update: 2-3 seconds
- Email sending: 2-5 seconds

**Total: 17-35 seconds per article**

### Optimization Tips
1. Cache frequently processed domains
2. Implement parallel processing for AI tasks
3. Use connection pooling
4. Monitor n8n performance

---

## 🔄 Workflow Versions

This project uses **v7** of the AI Article Processing Workflow, which includes:

- Enhanced text extraction with multiple fallback strategies
- Improved error handling with defensive coding
- Support for various content formats (HTML, JSON, Markdown)
- Optimized Gemini model prompts
- Result formatting with fallback heuristics

---

## 📚 Additional Resources

- **n8n Documentation**: https://docs.n8n.io/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **React Documentation**: https://react.dev/
- **Google Gemini API**: https://ai.google.dev/
- **Tailwind CSS**: https://tailwindcss.com/

---

## ✅ Deliverables Checklist

- ✅ **Video Demo** - Complete end-to-end demonstration
- ✅ **Workflow JSON Export** - AI Article Processing Workflow_v7.json
- ✅ **Frontend Code** - React + TypeScript implementation
- ✅ **Backend Code** - FastAPI with async patterns
- ✅ **Docker Configuration** - n8n containerization
- ✅ **Integration Complete** - Frontend → Backend → n8n
- ✅ **Workflow Features** - Scraping, Summarization, Insights, Storage, Email

---

## 🤝 Support

For issues or questions:

1. Check the troubleshooting section
2. Review backend logs: `http://localhost:8000/docs`
3. Check n8n execution logs: `http://localhost:5678`
4. Review browser console for frontend errors

---

## 📄 License

This project is created for educational purposes.

---

**Last Updated**: February 2024

**Version**: 1.0.0

**Status**: ✅ Production Ready

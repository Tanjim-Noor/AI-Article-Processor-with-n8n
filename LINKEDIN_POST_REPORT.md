# LinkedIn Post Report: AI Article Processing Workflow

---

## SECTION 1 — PROJECT OVERVIEW

**Project Name:** AI Article Processing Workflow  
**Type:** Full-Stack AI Automation System  
**Context:** Built as part of the "Introduction to LangChain" module, integrating AI agents, n8n workflow automation, and modern web stack.

**What it does in one line:**  
A user submits any article URL and their email → the system automatically scrapes the article, runs it through Google Gemini AI to generate a summary and 5 key insights, saves the results to Google Sheets, and emails the results back to the user — all orchestrated by an n8n automation workflow.

---

## SECTION 2 — DETAILED SYSTEM ARCHITECTURE

The system is composed of three layers that communicate end-to-end:

```
[React Frontend] → [FastAPI Backend] → [n8n Workflow Engine] → [Google Gemini AI]
                                                              → [Google Sheets]
                                                              → [Gmail / Email]
```

### Layer 1: Frontend (React + TypeScript)
- Built with **React 19** and **TypeScript**
- **Vite** as the build tool
- **Tailwind CSS** for styling with full dark mode support  
- **react-hook-form + Zod** for type-safe form validation
- **Axios** for HTTP communication with the backend
- Features: email + URL validation, dark/light theme toggle (persisted in localStorage), real-time health status indicator for backend and n8n connectivity, loading states, user-friendly error alerts
- Key component: `ArticleProcessorForm.tsx` — handles form submission, shows session ID and execution time on success

### Layer 2: Backend (FastAPI / Python)
- **FastAPI** with full async/await patterns using `asynccontextmanager` lifespan
- **Pydantic v2** for request/response models with `EmailStr` and `HttpUrl` validation
- **httpx AsyncClient** with connection pooling for HTTP calls
- **Exponential backoff retry logic** (3 retries) for failed webhook calls
- **Session ID generation** (UUID) for each processing request
- **structlog** for structured, context-aware logging (pretty console in dev, JSON in production)
- **CORS** configured for local development
- Interactive **Swagger + ReDoc** API docs at `/docs`
- Health check endpoint (`/health`) monitors both backend status and n8n connectivity
- Key endpoint: `POST /process-article` — validates input, generates session_id, sends payload to n8n webhook

### Layer 3: n8n Workflow (v7 — Latest)
The workflow (`AI Article Processing Workflow_v7.json`) has 9 nodes:

| # | Node | Purpose |
|---|------|---------|
| 1 | **Webhook Trigger** | Receives POST requests from FastAPI backend |
| 2 | **HTTP Request** | Fetches raw article content from the submitted URL |
| 3 | **Extract & Clean Text** | JavaScript code node — strips HTML tags, removes scripts/styles, decodes HTML entities, normalizes whitespace, limits to 8000 chars |
| 4 | **Summarize Article** | LangChain AI Agent node — prompts Gemini to generate a 3-5 sentence summary |
| 5 | **Extract Insights** | LangChain AI Agent node — prompts Gemini to extract 5 numbered actionable insights |
| 6 | **Google Gemini Model** | `models/gemma-3-27b-it` shared by both AI agent nodes |
| 7 | **Merge** | Combines outputs from Summarize + Insights nodes (append mode) |
| 8 | **Format Results** | JavaScript code node — intelligently detects which item is summary vs insights using heuristics (numbered list detection, length analysis), structures final payload |
| 9a | **Google Sheets - Append Row** | Saves session_id, article_url, summary, insights, email, timestamp to Google Sheets |
| 9b | **Send Email to User** | Sends formatted summary + insights via Gmail to the user's email |
| 10 | **Respond to Webhook** | Returns final JSON result back to FastAPI |

**AI Model Used:** Google Gemma 3 27B Instruct (`models/gemma-3-27b-it`) via Google Gemini/PaLM API

**Workflow Settings:**
- Timezone: Asia/Dhaka
- Execution order: v1
- Runs in Docker (SQLite-backed n8n instance via `docker-compose.yml`)

---

## SECTION 3 — FULL TECHNOLOGY STACK

| Category | Technology | Version/Notes |
|----------|-----------|---------------|
| Frontend Framework | React | 19.2.0 |
| Frontend Language | TypeScript | Latest |
| Build Tool | Vite + @tailwindcss/vite | 4.x |
| CSS Framework | Tailwind CSS | 4.1.18 |
| Form Handling | react-hook-form | 7.71.1 |
| Validation (Frontend) | Zod | 4.3.6 |
| HTTP Client (Frontend) | Axios | 1.13.5 |
| UI Components | Radix UI + shadcn/ui pattern | Custom |
| Icons | Lucide React | 0.564.0 |
| Backend Framework | FastAPI | Latest |
| Backend Language | Python | 3.9+ |
| Validation (Backend) | Pydantic v2 | With EmailStr |
| Async HTTP (Backend) | httpx | AsyncClient |
| Logging | structlog | JSON + Console |
| ASGI Server | Uvicorn | Standard |
| Workflow Engine | n8n | Latest (Docker) |
| AI Model | Google Gemma 3 27B | Via Gemini/PaLM API |
| AI Framework (n8n) | LangChain nodes | @n8n/n8n-nodes-langchain |
| Data Storage | Google Sheets | Via OAuth |
| Email | Gmail | Via OAuth |
| Containerization | Docker + Docker Compose | SQLite-backed n8n |

---

## SECTION 4 — KEY TECHNICAL ACHIEVEMENTS

1. **True parallel AI processing** — Summarize Article and Extract Insights run concurrently as separate LangChain AI agent nodes, both sharing the same Gemini model. Results are merged downstream.
2. **Robust HTML text extraction** — Custom JavaScript in the code node handles HTML, JSON, Markdown, and binary response formats from the HTTP request with multiple fallback strategies.
3. **Smart output disambiguation** — The Format Results node uses heuristics (numbered list regex, line count, keyword matching) to correctly classify which AI output is the summary vs. insights without hardcoding positions.
4. **Production-grade backend patterns** — Exponential backoff retries, connection pooling, lifespan-managed async HTTP client, structured logging with context binding, comprehensive error responses.
5. **Iterative workflow development** — Project went through 7 versions (v1 → v7) of the n8n workflow, with each iteration improving reliability, error handling, and AI prompt quality.
6. **Full-stack integration** — React UI → FastAPI validation layer → n8n orchestration → dual AI agents → multi-destination output (Sheets + Email + webhook response) — all connected.

---

## SECTION 5 — WHAT WAS BUILT (Summary of Files)

```
frontend/          React 19 + TypeScript app with Tailwind, dark mode, health monitoring
backend/           FastAPI async backend with retry logic, Pydantic validation, structlog
  main_modern.py   Production-quality modern implementation
  main.py          Original implementation
  requirements.txt fastapi, uvicorn, httpx, pydantic[email], structlog, rich
AI Article Processing Workflow_v7.json   Final n8n workflow (9 nodes, 2 AI agents)
docker-compose.yml n8n running in Docker with persistent SQLite volume
data/              n8n local data volume (SQLite, credentials, custom nodes)
README.md          Full documentation with architecture diagrams and setup guides
```

---

*Report generated: February 19, 2026*

# Complete Workflow Architecture & APIs

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          END-TO-END FLOW                             │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────┐         ┌─────────────┐         ┌──────────────────┐
│   Frontend   │─────────│   Backend   │─────────│  n8n Workflow    │
│(Streamlit/  │ POST    │  FastAPI    │ POST    │   (Complete)     │
│  Lovable)   │/articles │             │/webhook │                  │
└──────────────┘         └─────────────┘         └──────────────────┘
      ↓                         ↓                        ↓
   Email              {email,              ┌────────────────────────┐
   Article URL        article_url,         │   Webhook Trigger      │
   Session            session_id}          │        ↓               │
                                           │  Firecrawl (HTTP)      │
                                           │        ↓               │
                                  Google   │  Extract & Clean       │
                                  Sheets   │        ↓               │
                                    ↑      │  ┌──────┴──────┐       │
                                    │      │  ↓             ↓       │
                                    │      │ Summary    Insights   │
                                    │      │ (Gemini)   (Gemini)   │
                                    │      │  ↓             ↓       │
                                    │      │ Format Results ↑       │
                                    │      │        ↓               │
                                    └──────┤ Google Sheets │        │
                                           │        ↓               │
                                     Gmail │ Email Notify │        │
                                      ↑────┤        ↓               │
                                      │    │ Respond HTTP │        │
                                      │    │        ↓               │
                                      └────└────────┬────────────────┘
                                                    ↓
                                             Backend Response
```

---

## API Endpoints Summary

### 1. Backend → n8n Webhook
```
Method:    POST
Endpoint:  https://{n8n-instance}/webhook/article-processor
Auth:      None (but can add token)
Headers:   Content-Type: application/json
Timeout:   30 seconds
```

**Request Body**:
```json
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response**:
```json
{
  "status": "success",
  "message": "Article processed and results sent"
}
```

---

### 2. n8n → Firecrawl API
```
Method:    POST
Endpoint:  https://api.firecrawl.dev/v0/scrape
Auth:      Bearer Token (API Key)
Headers:   Content-Type: application/json
Timeout:   30 seconds
```

**Request Body**:
```json
{
  "url": "https://example.com/article",
  "timeout": 30000,
  "includeMarkdown": true
}
```

**Response**:
```json
{
  "data": {
    "markdown": "# Article Title\n\nArticle content...",
    "content": "<html>...</html>",
    "metadata": {
      "title": "Article Title",
      "author": "Author Name"
    }
  },
  "success": true
}
```

---

### 3. n8n → Google Sheets API
```
Method:    POST/GET (via OAuth2)
Endpoint:  https://sheets.googleapis.com/v4/spreadsheets/{spreadsheetId}
Auth:      Google OAuth2 Token
Headers:   Content-Type: application/json
```

**Action**: Append Row
```
Sheet ID: 1BxiMVs0XRA5nFMKekKVJ0yR5Y3qBiC_VvfMqxW7Yw84
Sheet Name: Article_Processing
Row Data: [Session ID][URL][Summary][Insights][Email][Timestamp]
```

---

### 4. n8n → Gmail API
```
Method:    POST (via OAuth2)
Endpoint:  https://www.googleapis.com/gmail/v1/users/me/messages/send
Auth:      Google OAuth2 Token
Headers:   Content-Type: application/json
```

**Request**:
```json
{
  "raw": "base64-encoded-email"
}
```

---

## Credentials Matrix

### Required Credentials

| # | Service | Type | Setup URL | Time |
|---|---------|------|-----------|------|
| 1 | **Firecrawl** | API Key | https://www.firecrawl.dev/dashboard | 5 min |
| 2 | **Google Sheets** | OAuth2 | accounts.google.com | 3 min |
| 3 | **Gmail** | OAuth2 | accounts.google.com | 3 min |
| 4 | **Google Gemini** | API Key (optional) | makersuite.google.com | 5 min |

**Total Credential Setup Time**: ~16 minutes

---

## Data Model

### Input Data (From Backend)
```json
{
  "email": "string",           // User email
  "article_url": "string",     // URL to process
  "session_id": "UUID"         // Unique identifier
}
```

### Intermediate Data (Workflow Processing)
```json
{
  "cleaned_text": "string",                    // Extracted & cleaned
  "source_url": "string",                      // Original URL
  "email": "string",                           // User email
  "session_id": "UUID",                        // Session ID
  "timestamp": "ISO-8601"                      // Start time
}
```

### Output Data (Stored & Emailed)
```json
{
  "summary": "string",              // 3-5 sentence summary
  "insights": "string",             // Numbered list (1-5)
  "session_id": "UUID",             // Session identifier
  "email": "string",                // User email
  "source_url": "string",           // Article URL
  "timestamp": "ISO-8601"           // Processing time
}
```

### Google Sheets Row Format
```
Session ID | Article URL | Summary | Insights | Email | Timestamp
-----------|-------------|---------|----------|-------|----------
uuid-123   | https://... | Text... | 1. In... | u@... | 2024-02...
```

---

## Workflow Execution Timeline

### Typical Execution (40-60 seconds)

```
Time    | Step                      | Duration | Cumulative
--------|---------------------------|----------|----------
0s      | Start                     | -        | 0s
1s      | Webhook received          | 0s       | 1s
2s      | Firecrawl request sent    | 1s       | 2s
22s     | Article content received  | 20s      | 22s
23s     | Text extraction           | 1s       | 23s
24s     | Summarization started     | 1s       | 24s
34s     | Summary generated         | 10s      | 34s
35s     | Insights started          | 1s       | 35s
48s     | Insights generated        | 13s      | 48s
49s     | Format results            | 1s       | 49s
51s     | Google Sheets append      | 2s       | 51s
54s     | Email sent                | 3s       | 54s
55s     | Respond to webhook        | 1s       | 55s
--------|---------------------------|----------|----------
        | TOTAL                     |          | ~55s
```

**Bottlenecks**:
1. Firecrawl fetch: 15-20s (network)
2. AI inference: 20-25s (Gemini processing)
3. Google APIs: 5s (sheets + email)

---

## Node Connection Reference

### Data Flow Connections

```
Input Point: Webhook Trigger
  └─ Sends to: Firecrawl
     
Firecrawl Response
  └─ Sends to: Extract & Clean Text
     
Cleaned Text
  ├─ Sends to: Summarize (copies data)
  └─ Sends to: Extract Insights (copies data)
     
Summarize Output
  └─ Sends to: Format Results (index 0)
     
Extract Insights Output
  └─ Sends to: Format Results (index 1)
     
Formatted Results
  ├─ Sends to: Google Sheets
  └─ Sends to: Gmail
     
Google Sheets Success
  └─ Sends to: Respond to Webhook
     
Gmail Success
  └─ Sends to: Respond to Webhook
     
Both → Respond to Webhook
  └─ Sends HTTP 200 response to backend
```

---

## Environment Variables (Optional)

### For Production Setup

```bash
# .env file
N8N_WEBHOOK_URL=https://your-n8n-instance/webhook/article-processor
FIRECRAWL_API_KEY=your_firecrawl_key
GOOGLE_SHEETS_ID=1BxiMVs0XRA5nFMKekKVJ0yR5Y3qBiC_VvfMqxW7Yw84
GOOGLE_SHEETS_NAME=Article_Processing
GMAIL_FROM=your-email@gmail.com
```

---

## Rate Limits & Quotas

### Service Quotas

| Service | Free Tier | Limit | Cost Beyond |
|---------|-----------|-------|------------|
| **Firecrawl** | 100/month | Pages | $0.05-0.10 each |
| **Google Sheets** | Unlimited | Write: 500 cells/min | Included |
| **Gmail** | 15GB/month | Storage | $2/month per 100GB |
| **Google Gemini** | 15 req/min | API calls | $0.075/1K input |

### Demo Usage Estimation
```
Test Article: 5 requests (test prompts)
Video Recording: 10 requests (multiple runs)
Full Testing: 20 requests
Total: ~35 API calls needed
Free tier: 100 free calls/month

Verdict: Completely free for demo ✅
```

---

## Security Considerations

### Webhook Security (Optional)

```javascript
// Add webhook authentication token
// In n8n node parameters:
{
  "webhookAuth": "required"
}

// Backend send:
{
  "email": "...",
  "article_url": "...",
  "session_id": "...",
  "auth_token": "your-secret-token"
}
```

### Credential Management

```
Never commit credentials to Git:
✅ Use n8n's built-in credential encryption
✅ Use environment variables for sensitive data
✅ Rotate API keys regularly
❌ Don't paste keys in JSON files
❌ Don't share screenshots with credentials
```

---

## Error Scenarios & Handling

### Scenario 1: Invalid Article URL
```
Firecrawl Error: URL not found
└─ Should: Skip article, notify user
└─ Current: Workflow fails (needs error handler)
└─ Fix: Add error node after Firecrawl
```

### Scenario 2: Network Timeout
```
Timeout: Firecrawl takes >30s
└─ Current: Workflow times out
└─ Fix: Add retry node with exponential backoff
└─ Alternative: Increase timeout to 60s
```

### Scenario 3: AI Model Overloaded
```
Error: Gemini API 503 Service Unavailable  
└─ Current: Workflow fails
└─ Fix: Add automatic retry logic
└─ Alternative: Use faster model (Gemini Flash)
```

### Scenario 4: Google Sheets Full
```
Error: Cannot append (sheet limit exceeded)
└─ Current: Data lost
└─ Fix: Archive old rows or use new sheet
└─ Alternative: Use database instead of sheets
```

---

## Performance Optimization Tips

### To Speed Up Workflow

**1. Use Faster AI Model** (Save 10-20s)
```
Change: models/gemini-3-27b-it
To:     models/gemini-3-5-flash
```

**2. Reduce Text Size** (Save memory)
```
Change: cleaned_text.slice(0, 8000)
To:     cleaned_text.slice(0, 4000)
```

**3. Cache Summaries** (Save 100% for duplicates)
```
Add: Hash(URL) lookup before processing
If found: Skip AI, use cached summary
If not found: Process & cache result
```

**4. Parallel Processing** (Scale to 100+ concurrent)
```
Current: Sequential (one article at a time)
Better: Use job queue (Bull, RabbitMQ)
Result: Process 10+ articles simultaneously
```

---

## Scaling Path

### Phase 1: MVP (Current Setup)
```
Articles/day:  1-10
Infrastructure: Single n8n instance
Database:       Google Sheets
Cost:           ~$0-50/month
```

### Phase 2: Small Production
```
Articles/day:  10-100
Infrastructure: Load-balanced n8n
Database:       PostgreSQL
Cache:          Redis
Cost:           ~$100-200/month
```

### Phase 3: Enterprise
```
Articles/day:  1000+
Infrastructure: Kubernetes cluster
Database:       Managed PostgreSQL
Queue:          Kafka/RabbitMQ
Cost:           ~$1000+/month
```

---

## Testing Checklist - API Calls

### Unit Tests
```
☐ Webhook accepts POST requests
☐ Firecrawl API key valid
☐ Google Sheets append working
☐ Gmail sending enabled
☐ Gemini model accessible
```

### Integration Tests
```
☐ Webhook → Firecrawl works
☐ Firecrawl → Sheets works
☐ Sheets → Email works
☐ Full flow: 40-60 seconds
☐ No data loss between steps
```

### End-to-End Tests
```
☐ Backend sends valid request
☐ n8n processes article
☐ Results in Google Sheets
☐ Email received by user
☐ Backend gets success response
```

---

## Deployment Checklist

Before going live:

```
Infrastructure:
  ☐ n8n running (self-hosted or cloud)
  ☐ Webhook URL accessible externally
  ☐ HTTPS enabled (TLS certificate)
  
Credentials:
  ☐ All 4 services authenticated
  ☐ API keys securely stored
  ☐ No hardcoded secrets
  ☐ Rotation schedule set
  
Data:
  ☐ Google Sheet created
  ☐ Column headers correct
  ☐ Gmail address configured
  ☐ Backup sheet created
  
Monitoring:
  ☐ Error alerts enabled
  ☐ Execution logs saved
  ☐ Success rate tracked
  ☐ API quota monitored
  
Documentation:
  ☐ Setup guide updated
  ☐ Troubleshooting doc ready
  ☐ Team trained
  ☐ Runbook created
```

---

## Support & Debugging

### If Workflow Fails

1. **Check n8n Logs**
   ```
   Workflow → Executions → Recent execution
   Look for red ❌ marks
   Click to see error message
   ```

2. **Check API Status**
   ```
   Firecrawl: https://www.firecrawl.dev/status
   Google: https://status.cloud.google.com
   ```

3. **Test Manually**
   ```
   Use curl to test webhook
   Check Firecrawl console for scrape details
   Verify Google Sheets permissions
   ```

4. **Enable Debug Mode**
   ```
   n8n: Settings → Debug mode
   Shows more detailed logs
   Helps identify issues faster
   ```


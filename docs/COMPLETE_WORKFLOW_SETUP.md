# Complete n8n Workflow Setup Guide

## Overview
This is a **production-ready** n8n workflow that processes articles end-to-end:
- **Webhook Trigger** → Receives email + article URL
- **Firecrawl Integration** → Fetches and parses article content
- **AI Summarization** → Generates 3-5 sentence summary
- **AI Insights Extraction** → Extracts 5 key takeaways
- **Google Sheets** → Stores results in spreadsheet
- **Gmail** → Sends results to user email
- **Webhook Response** → Confirms to backend

---

## Step 1: Required Credentials

### 1.1 Firecrawl API Key
```
Sign up at: https://www.firecrawl.dev
Get your API key from dashboard
In n8n: Add HTTP Header Auth credential with:
  Header Name: Authorization
  Header Value: Bearer YOUR_FIRECRAWL_API_KEY
```

### 1.2 Google Gemini API
```
Already configured in workflow (references existing credential)
Make sure it's active in your n8n instance
```

### 1.3 Google Sheets OAuth2
```
Connect Google account in n8n
Create a Google Sheet with columns:
  - Session ID
  - Article URL
  - Summary
  - Insights
  - Email
  - Timestamp
Get the Sheet ID from URL: 
  https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit
Replace "YOUR_SHEET_ID" in workflow
```

### 1.4 Gmail OAuth2
```
Connect personal/service Gmail account in n8n
Update "fromEmail" in "Send Email to User" node
Must be the same email used for OAuth2 credential
```

---

## Step 2: Workflow Configuration

### 1. Webhook Node (Already Configured ✓)
- Method: POST
- Path: `/article-processor`
- Expects JSON body:
```json
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "uuid-here"
}
```

### 2. Firecrawl Node (REQUIRES API KEY)
**Action Required:**
1. In n8n, go to Firecrawl node
2. Click "Add Credentials"
3. Select "HTTP Header Auth"
4. Add your Firecrawl API key
5. Test connection

### 3. Extract & Clean Text (Already Configured ✓)
- Removes markdown formatting
- Limits to 8000 characters
- Preserves metadata (email, session_id, URL)

### 4. Summarize Article (REQUIRES GEMINI MODEL)
**Configuration:**
- Prompt: "Summarize in 3-5 sentences"
- Model: Google Gemini (via LangChain Agent)
- Input: `cleaned_text` from previous node

### 5. Extract Insights (REQUIRES GEMINI MODEL)
**Configuration:**
- Prompt: "Extract 5 key insights as numbered list"
- Model: Google Gemini (via LangChain Agent)
- Input: `cleaned_text` from previous node

### 6. Google Sheets - Append Row (REQUIRES CREDENTIALS & SHEET ID)
**Action Required:**
1. Set up Google OAuth2 credential
2. Replace `YOUR_SHEET_ID` with actual sheet ID
3. Ensure sheet name is "Article_Processing"
4. Row data includes: session_id, source_url, summary, insights, email, timestamp

### 7. Send Email (REQUIRES GMAIL CREDENTIAL)
**Action Required:**
1. Set up Gmail OAuth2 credential
2. Update `fromEmail` to your Gmail address
3. Email template configured with summary & insights
4. Sends to user's email from webhook payload

### 8. Respond to Webhook (Already Configured ✓)
- Returns success response to backend
- Both Google Sheets and Email nodes feed into this

---

## Step 3: Backend Integration

### FastAPI Example
```python
import httpx
import uuid
from datetime import datetime
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class ArticleRequest(BaseModel):
    email: str
    article_url: str

@app.post("/api/process-article")
async def process_article(request: ArticleRequest):
    session_id = str(uuid.uuid4())
    
    payload = {
        "email": request.email,
        "article_url": request.article_url,
        "session_id": session_id,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    # Get webhook URL from n8n workflow
    n8n_webhook = "https://your-n8n-instance.com/webhook/article-processor"
    
    async with httpx.AsyncClient() as client:
        response = await client.post(n8n_webhook, json=payload)
        return {"session_id": session_id, "status": "processing"}
```

---

## Step 4: Testing Workflow

### Manual Webhook Test
```bash
curl -X POST https://localhost:5678/webhook/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "article_url": "https://example.com/article",
    "session_id": "test-session-123"
  }'
```

### Expected Flow
1. ✅ Webhook receives data
2. ✅ Firecrawl fetches article (20-30 seconds)
3. ✅ Text extraction cleans content
4. ✅ AI summarizes (10-15 seconds)
5. ✅ AI extracts insights (10-15 seconds)
6. ✅ Results formatted
7. ✅ Row appended to Google Sheets
8. ✅ Email sent to user
9. ✅ Webhook responds with success

---

## Step 5: Customization

### Change AI Model
```javascript
// In "Summarize Article" and "Extract Insights" nodes
// Use any LLM from LangChain:
- GPT-4 (OpenAI)
- Claude (Anthropic)
- Mistral
- Llama2
```

### Adjust Summary/Insights Length
Edit prompts in AI Agent nodes:
```
Current: "3-5 sentences" and "5 key insights"
Change to: "10 sentences" or "10 insights" as needed
```

### Add More Processing Nodes
After "Format Results":
- PDF export
- Database storage
- Slack notification
- Webhook to external service

### Change Google Sheets Organization
Modify columns in "Google Sheets - Append Row":
```
columns: "Session ID,Article URL,Summary,Insights,Email,Timestamp,Category,Author"
```

---

## Step 6: Troubleshooting

### Firecrawl Errors
- Check API key validity
- Verify URL is accessible
- Check rate limits (free tier: 100/month)

### AI Model Timeouts
- Reduce `cleaned_text` size (currently 8000 chars)
- Use faster model (Gemini 3.5 vs Claude)
- Add timeout in agent node settings

### Google Sheets Errors
- Verify sheet exists
- Check permissions
- Ensure Sheet ID is correct format

### Email Issues
- Verify Gmail account OAuth2
- Check Gmail "Less secure app access"
- Verify `fromEmail` matches credential account

---

## File Structure
```
AI Article Processing Workflow Complete.json  ← Use this file
AI Article Processing Workflow.json            ← Old/incomplete version
docs/
  ├── BACKEND_INTEGRATION_GUIDE.md
  ├── WORKFLOW_SETUP_GUIDE.md
  └── WORKFLOW_EXAMPLES.json
```

---

## Next Steps
1. ✅ Import `AI Article Processing Workflow Complete.json` into n8n
2. ✅ Add all 4 credentials (Firecrawl, Google Sheets, Gmail)
3. ✅ Update placeholder values (Sheet ID, from_email)
4. ✅ Test webhook manually
5. ✅ Connect to backend FastAPI
6. ✅ Create frontend (Streamlit/Lovable)
7. ✅ Record demo video

---

## Costs & Limits

| Service | Limit | Cost |
|---------|-------|------|
| **Firecrawl** | 100/month free | $0.05-0.10 per page |
| **Google Sheets** | Unlimited | Free (Google account) |
| **Gmail** | 15GB storage | Free |
| **Google Gemini** | 15 requests/min | Free tier available |

**Total cost for demo**: ~$0 (free tier sufficient)

---

## Production Considerations

- [ ] Add error handling nodes (retry logic)
- [ ] Implement rate limiting
- [ ] Add monitoring/logging
- [ ] Use environment variables for secrets
- [ ] Set up backup Google Sheet
- [ ] Add webhook authentication token
- [ ] Implement database for session tracking
- [ ] Add uptime monitoring


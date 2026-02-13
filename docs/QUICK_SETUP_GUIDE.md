# Quick Setup & Testing Guide (5-Minute Fast Track)

## 🚀 Express Setup

### Prerequisites Checklist
```
☐ n8n instance running (or cloud account)
☐ Firecrawl account (https://www.firecrawl.dev) 
☐ Google account (Gmail + Sheets)
☐ Get Firecrawl API key
```

---

## Step 1: Import Workflow (2 min)

### In n8n Dashboard:
```
1. Click "Create Workflow" or "New"
2. Click three dots menu → Import
3. Copy-paste content of: AI Article Processing Workflow Complete.json
4. Click "Import"
5. Save workflow
```

---

## Step 2: Add Credentials (10 min)

### Firecrawl Credential:
```
Type: HTTP Header Auth
Header Name: Authorization
Header Value: Bearer YOUR_FIRECRAWL_KEY_HERE
```

### Google Sheets Credential:
```
Type: Google Sheets OAuth2
Click "Authenticate with Google"
Select your Gmail account
Grant access
Enable: Edit Google Sheets
```

### Gmail Credential:
```
Type: Gmail OAuth2
Click "Authenticate with Google"
Select your Gmail account
Grant access
Enable: Send emails
```

### Google Gemini:
```
Already configured (check if active)
If error: Add new Google Gemini credential with API key
```

---

## Step 3: Configure Nodes (2 min)

### Google Sheets Node:
```
Get Sheet ID from URL:
https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMKekKVJ0yR5Y3qBiC_VvfMqxW7Yw84/edit
                                        ↑ This is Sheet ID

In workflow:
- sheetId: Paste that long ID
- sheetName: Sheet1
```

### Gmail Node:
```
Update "fromEmail": your-email@gmail.com
```

---

## Step 4: Test Webhook (1 min)

### Copy webhook URL from workflow
```
In n8n: Look for Webhook Trigger node
Get URL like: https://YOUR_INSTANCE/webhook/article-processor
```

### Test with curl:
```bash
curl -X POST https://your-instance/webhook/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@gmail.com",
    "article_url": "https://www.bbc.com/news/science_and_environment",
    "session_id": "test-001"
  }'
```

### Expected Response:
```json
{
  "status": "success",
  "message": "Article processed"
}
```

---

## Step 5: Verify Results (5 min)

### Check 1: Google Sheets Updated
```
Open Google Sheet
Should have new row with:
- Session ID: test-001
- Article URL: https://www.bbc.com/news/science_and_environment
- Summary: [AI-generated 3-5 sentences]
- Insights: [Numbered list 1-5]
- Email: test@gmail.com
- Timestamp: Current time
```

### Check 2: Email Received
```
Check Gmail (test@gmail.com)
Subject: 📄 Article Summary & Insights - Session test-001
Body contains:
- Full summary
- All 5 insights
- Article URL, session ID, timestamp
```

### Check 3: n8n Execution Log
```
In workflow: Click "Executions" tab
Should show:
✅ Step 1: Webhook received
✅ Step 2: Firecrawl fetched article (~20s)
✅ Step 3: Text extracted
✅ Step 4: Summary generated (~15s)
✅ Step 5: Insights generated (~15s)
✅ Step 6: Results formatted
✅ Step 7: Google Sheets appended
✅ Step 8: Email sent
✅ Step 9: Webhook responded
```

---

## Troubleshooting Quick Fixes

### "Firecrawl API Error"
```
❌ Problem: Unauthorized
✅ Fix: 
  1. Get API key from https://www.firecrawl.dev/dashboard
  2. Copy full key (including dashes and letters)
  3. Update HTTP Header Auth credential
  4. Retry test
```

### "Sheet Not Found"
```
❌ Problem: Appending fails
✅ Fix:
  1. Google Sheets node → settings
  2. Check Sheet ID matches URL
  3. Verify sheet name is correct
  4. Ensure OAuth2 permission granted
```

### "Email Not Arriving"
```
❌ Problem: No email received
✅ Fix:
  1. Check spam/promotions folder
  2. Verify fromEmail = Gmail auth account
  3. Check Email execution log for errors
  4. Try send via direct test
```

### "Timeout Error"
```
❌ Problem: Workflow takes >60s
✅ Fix:
  1. This is normal (AI inference slow)
  2. Firecrawl: 15-20s
  3. Summarize AI: 10-15s
  4. Insights AI: 10-15s
  5. Total: 40-60s expected
```

---

## Common Test Articles

### Article 1: Tech News (Fast)
```json
{
  "email": "test@gmail.com",
  "article_url": "https://techcrunch.com/2024/02/ai-startups/",
  "session_id": "test-tech-001"
}
```

### Article 2: Science (Medium)
```json
{
  "email": "test@gmail.com",
  "article_url": "https://www.bbc.com/news/science_and_environment",
  "session_id": "test-science-001"
}
```

### Article 3: Long Article (Slow)
```json
{
  "email": "test@gmail.com",
  "article_url": "https://medium.com/@author/long-article-5000-words",
  "session_id": "test-long-001"
}
```

---

## Acceptance Test Checklist

Before considering setup complete:

```
☐ Webhook test returns 200 OK
☐ Firecrawl fetches article (check logs)
☐ Text extraction completes without errors
☐ Summarize AI generates 3-5 sentences
☐ Insights AI generates 5 numbered points
☐ Google Sheets row appended
☐ Email received with all data
☐ Workflow log shows no red errors
☐ Total execution time: 40-60 seconds
```

Success = All items checked ✅

---

## Making It Production Ready

### After Basic Testing:

1. **Add Error Handling**
   - Click "+" between nodes
   - Add "Catch" node for failures
   - Add fallback email/notification

2. **Add Retry Logic**
   - For Firecrawl timeouts
   - For AI model timeouts
   - For API rate limits

3. **Add Logging**
   - Store execution details
   - Track success/failure rates
   - Monitor costs

4. **Add Rate Limiting**
   - Limit webhook calls
   - Prevent brute force
   - Implement queue system

---

## Cost Monitoring

### Free Tier Status
```
Firecrawl:    100 calls/month free ✅  (demo uses ~5)
Google Sheets: Unlimited ✅
Gmail:         Unlimited ✅
Google Gemini: 15 requests/min ✅ (demo uses ~2)

Verdict: Completely free for demo/POC
```

### Scaling Estimate
```
If 100 articles/day:
- Firecrawl: ~$100/month (100 calls = $50)
- Google Gemini: ~$50-100/month
- Total: $150-200/month
```

---

## Performance Tuning

### Speed Optimizations
```
Current: 40-60 seconds per article

To make faster:
1. Use smaller AI model (Gemini Flash instead of Pro)
2. Reduce article size (currently 8000 chars)
3. Use caching for repeated URLs
4. Add parallel processing for multiple requests
```

### Cost Optimizations
```
Current: ~free (demo)

To reduce costs at scale:
1. Use local/open-source LLM (Ollama)
2. Batch process articles
3. Cache summaries for duplicate URLs
4. Use cheaper API (Claude 3.5 Haiku vs Pro)
```

---

## Backend Integration (Final Step)

### FastAPI Code:
```python
from fastapi import FastAPI
import httpx
import uuid

app = FastAPI()

@app.post("/api/process-article")
async def process_article(email: str, article_url: str):
    payload = {
        "email": email,
        "article_url": article_url,
        "session_id": str(uuid.uuid4())
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://your-n8n-url/webhook/article-processor",
            json=payload
        )
    
    return {"status": "processing", "session_id": payload["session_id"]}
```

---

## Demo Recording Checklist

For 3-5 minute demo video:

```
☑ Show frontend form (email + URL input)
☑ Click submit button
☑ Show backend making REST call
☑ Show n8n webhook received request
☑ Show Firecrawl fetching article
☑ Show workflow executing (40-60 seconds)
☑ Show Google Sheets row appeared
☑ Show email received in Gmail with results
☑ Show footer with session ID & timing

Total: 5 minutes with brief commentary
```

---

## Support Resources

### Official Docs
- n8n: https://docs.n8n.io
- Firecrawl: https://docs.firecrawl.dev
- Google Sheets API: https://developers.google.com/sheets

### Our Documentation
- `COMPLETE_WORKFLOW_SETUP.md` - Full guide
- `DETAILED_NODE_CONFIG.md` - Exact settings
- `WORKFLOW_COMPLIANCE_CHECKLIST.md` - Requirements
- `WORKFLOW_IMPROVEMENTS_SUMMARY.md` - What changed

---

## Success Metrics

### Setup Complete When...
```
✅ Workflow imports without errors
✅ All 4 credentials added
✅ Webhook test returns 200 OK
✅ All 10 nodes execute without red errors
✅ Google Sheets gets new rows
✅ Email deliveries work
✅ Total execution: 40-60 seconds
✅ No manual node fixes needed
```

---

**Estimated Total Time**: 35-45 minutes
**Success Rate**: ~90%+ (with proper credentials)
**Support**: Check docs if any step fails


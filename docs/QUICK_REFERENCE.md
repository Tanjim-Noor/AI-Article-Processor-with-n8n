# Quick Reference & Troubleshooting

## Workflow URL

Once deployed, your webhook will be at:

```
https://your-n8n-instance.com/webhook/article-processor
```

**Test URL** (during development):
```
https://your-n8n-instance.com/webhook/article-processor?_test=true
```

## Webhook Test Command

```bash
# MacOS/Linux
curl -X POST https://your-n8n-instance.com/webhook/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "article_url": "https://example.com/article",
    "session_id": "test-session-001"
  }'

# Windows PowerShell
$body = @{
  email = "test@example.com"
  article_url = "https://example.com/article"
  session_id = "test-session-001"
} | ConvertTo-Json

Invoke-WebRequest -Uri "https://your-n8n-instance.com/webhook/article-processor" `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body $body
```

## Environment Variables Checklist

```bash
# Required
TOGETHER_API_KEY=sk_...
GOOGLE_SHEETS_ID=1a2b3c4d5e6f...

# Optional but recommended
N8N_WEBHOOK_TIMEOUT=30
N8N_PAYLOAD_SIZE_MAX=16777216
```

## Gemma Model String Reference

- **Gemma 2 27B**: `google/gemma-2-27b-it`
- **Llama 2 70B**: `meta-llama/Llama-2-70b-chat-hf`
- **Mistral 7B**: `mistralai/Mistral-7B-Instruct-v0.2`
- **Hermes Mixtral**: `NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO`

## Together AI Account Setup

1. Go to: https://www.together.ai/
2. Sign up or login
3. Go to "Account" → "API Keys"
4. Copy your API key
5. Set as environment variable: `TOGETHER_API_KEY`

## Google OAuth2 Setup

### For Gmail
1. Google Cloud Console → APIs & Services
2. Create new project
3. Enable "Gmail API"
4. Create OAuth2 credentials (Web Application)
5. Add redirect URI: `https://your-n8n-instance/oauth2/callback`
6. Add credentials to n8n

### For Google Sheets
1. Google Cloud Console → APIs & Services
2. Same project as Gmail
3. Enable "Google Sheets API"
4. Use same credentials

## Node Configuration Quick Reference

### Webhook Trigger
| Setting | Value |
|---------|-------|
| HTTP Method | POST |
| Response Mode | Immediately |
| Path | article-processor |

### Fetch Article Content
| Setting | Value |
|---------|-------|
| URL | `={{$json.body.article_url}}` |
| Authentication | Generic |

### Extract Text Content (Code)
Removes HTML tags and cleans text content

### Summarize Article (HTTP)
- **Model**: `google/gemma-2-27b-it`
- **Tokens**: 300
- **Temperature**: 0.7

### Extract Insights (HTTP)
- **Model**: `google/gemma-2-27b-it`
- **Tokens**: 300
- **Temperature**: 0.7

### Google Sheets
| Setting | Value |
|---------|-------|
| Operation | Append Row |
| Columns | Session ID, Article URL, Summary, Insights, Email, Timestamp |

### Gmail
| Setting | Value |
|---------|-------|
| Email Type | HTML |
| To Email | `={{$json.email}}` |

## Troubleshooting

### Issue: "Webhook got started" but nothing happens

**Cause**: n8n workflow may not be active or webhook node not configured

**Solution**:
1. Toggle workflow to "Active" (top of editor)
2. Check webhook node configuration
3. Verify path is `article-processor`
4. Check n8n logs: Admin Panel → Logs

### Issue: 404 on webhook URL

**Cause**: Workflow not active or webhook not deployed

**Solution**:
1. Ensure workflow is "Active" (green toggle)
2. Deploy changes
3. Wait 30 seconds for deployment
4. Verify URL path matches exactly

### Issue: "Authorization Failed" on Gmail

**Cause**: OAuth credentials expired or not configured

**Solution**:
1. Remove existing Gmail credential
2. Click "Create New" and re-authenticate
3. Ensure all permissions granted
4. Check Google account hasn't revoked access

### Issue: Google Sheets "403 Forbidden"

**Cause**: OAuth scope doesn't include Sheets, or spreadsheet not shared

**Solution**:
1. Re-authenticate Google Sheets credential (redo OAuth)
2. Verify spreadsheet has correct columns
3. Check spreadsheet sharing settings
4. Ensure service account has edit access

### Issue: "API Key Invalid" (Together AI)

**Cause**: TOGETHER_API_KEY not set or incorrect

**Solution**:
1. Verify key in Together AI dashboard
2. Check environment variable is set: `echo $TOGETHER_API_KEY`
3. Ensure no extra spaces in key
4. Try with fresh API key

### Issue: Article fetch returns empty

**Cause**: Website doesn't allow direct HTTP requests, or requires headers

**Solution**:
1. Add User-Agent header (already done in workflow)
2. Check if website requires authentication
3. Try different article URL
4. Check if website blocks bots (robots.txt)
5. Use Firecrawl API instead:

```
https://api.firecrawl.dev/v0/scrape
API Key: Firecrawl API Key
Body: {"url": "..."}
```

### Issue: Email not being sent

**Cause**: Gmail credentials invalid, or Gmail blocking app

**Solution**:
1. Check Gmail credentials are fresh
2. Enable "Less secure app access" if needed
3. Check recipient email is valid
4. Review Gmail logs for blocks
5. Test with different email

### Issue: "Max tokens exceeded"

**Cause**: Article content too long for API

**Solution**:
1. Reduce max_tokens in API call
2. Reduce article content size (already limited to 3000 chars)
3. Change model to larger one (can handle more)

### Issue: Workflow runs slow

**Cause**: Sequential processing or slow API

**Solution**:
1. Check Together AI API latency
2. Optimize number of concurrent requests
3. Reduce max_tokens if not needed
4. Cache results to avoid reprocessing

### Issue: Google Sheets column mismatch

**Cause**: Column names in spreadsheet don't match workflow

**Solution**:
1. Check spreadsheet columns exactly match:
   - Session ID
   - Article URL
   - Summary
   - Insights
   - Email
   - Timestamp
2. If columns different, update node configuration
3. Or update spreadsheet columns

## Performance Optimization

### Parallel Processing

Both summarization and insights extraction run in parallel (not sequentially):

```
Text Extraction
    ├─► Summarize (concurrent)
    └─► Extract Insights (concurrent)
        └─► Merge Results
```

### Caching

To avoid reprocessing same URL:
1. Add "Filter" node after webhook
2. Check if session_id already processed
3. Return cached result if found

### Batch Processing

For bulk article processing:
1. Modify webhook to accept array of articles
2. Add "Loop Over Items" node
3. Process each article sequentially with delays

## API Rate Limits

### Together AI
- **Free Tier**: ~1000 tokens/min
- **Premium**: ~10,000 tokens/min
- **Enterprise**: Custom

### Gmail
- **Free**: 10 million/day
- **Workspace**: Per account plan

### Google Sheets
- **Free**: 300 requests/minute
- **With project**: Higher limits

## Cost Estimation

### Together AI Pricing
```
Gemma 2-27B: $0.0001 per 1K tokens (input/output)
Average article: ~1000 tokens
Summary: ~150 tokens
Insights: ~150 tokens

Cost per article: ~$0.00025 (very low!)
```

### Gmail Pricing
Free (unlimited for standard use)

### Google Sheets Pricing
Free (unlimited for standard use)

### n8n Pricing
- Self-hosted: Free (infrastructure costs)
- Cloud: $0-30/month depending on execution volume

## Monitoring Dashboard (DIY)

Create a simple dashboard in Google Sheets to track:

```
| Date | Session ID | Email | Status | Processing Time | Error |
|------|-----------|-------|--------|-----------------|-------|
| | | | | | |
```

Use Apps Script to sync n8n data:

```javascript
function syncN8nData() {
  // Fetch from n8n API
  // Insert into sheet
  // Could be triggered hourly
}
```

## Advanced Features

### Add Firecrawl for Better Scraping

Replace HTTP Request node with:
```
URL: https://api.firecrawl.dev/v0/scrape
Headers: Authorization: Bearer FIRECRAWL_API_KEY
Body: {"url": "{{$json.body.article_url}}"}
```

### Add Vector Database

After summarization, add to Pinecone/Weaviate:
1. Add new HTTP node
2. Call embedding API (OpenAI)
3. Store in vector DB
4. Enable semantic search

### Add Webhooks for Status Updates

Configure n8n to call your backend with status:
1. Add "Webhook Response" node
2. Backend updates database
3. Frontend polls for status

### Add Slack Notifications

For errors or high-priority articles:
1. Add Slack credential
2. Add Slack node
3. Configure to send errors to channel

## Database Schema (Optional)

```sql
-- Sessions table
CREATE TABLE processing_sessions (
    session_id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    article_url TEXT NOT NULL,
    status ENUM('pending', 'processing', 'completed', 'failed'),
    summary LONGTEXT,
    insights LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT
);

-- Create index for faster queries
CREATE INDEX idx_email ON processing_sessions(email);
CREATE INDEX idx_created_at ON processing_sessions(created_at);
```

## Security Best Practices

1. **API Keys**
   - Never commit to Git
   - Use environment variables
   - Rotate keys regularly

2. **Webhooks**
   - Use HTTPS only
   - Consider adding authentication
   - Validate input data

3. **Email**
   - Don't log email addresses
   - Use GDPR-compliant email setup
   - Clear retention policy

4. **Data**
   - Encrypt sensitive data in transit
   - HTTPS for all connections
   - Regular backups

## Support Resources

- **n8n Community**: https://community.n8n.io
- **n8n Docs**: https://docs.n8n.io
- **Together AI Support**: https://together.ai/contact
- **Google Cloud Support**: https://cloud.google.com/support
- **GitHub Issues**: Open issue if you find bugs

---

**Last Updated**: February 12, 2026
**Version**: 1.0

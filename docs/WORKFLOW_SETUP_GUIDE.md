# AI Article Processing Workflow for n8n

## Overview

This is a production-ready n8n workflow that processes articles through an AI pipeline using Gemma-2-27B-IT model. The workflow handles:

1. **Webhook Reception** - Receives email, article URL, and session ID
2. **Article Fetching** - Downloads article content from URL
3. **Text Extraction** - Cleans HTML and extracts plain text
4. **AI Summarization** - Uses Gemma-2-27B-IT to summarize the article (3-5 sentences)
5. **AI Insights Extraction** - Uses Gemma-2-27B-IT to extract key insights (3-5 points)
6. **Google Sheets Integration** - Appends processed data to spreadsheet
7. **Email Notification** - Sends formatted email with summary and insights to user

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Backend FastAPI/Flask                         │
│  Receives: {email, article_url, session_id}                     │
└────────────────┬────────────────────────────────────────────────┘
                 │ POST
                 ▼
┌──────────────────────────────────────────────────────────────────┐
│                    n8n Webhook Trigger                            │
│  Path: /webhook/article-processor                                │
│  Method: POST                                                   │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────┐
│              Fetch Article Content (HTTP Request)                 │
│  Downloads HTML from provided URL                               │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────┐
│          Extract Text Content (JavaScript Code Node)              │
│  Removes HTML tags and cleans text                              │
└────────────────┬─────────────────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
        ▼                 ▼
┌──────────────────┐  ┌──────────────────┐
│ Summarize Article│  │ Extract Insights │
│(Gemma API Call) │  │ (Gemma API Call) │
│ 3-5 sentences   │  │  3-5 key points  │
└────────┬────────┘  └────────┬─────────┘
         │                    │
         └────────┬───────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────────────────────┐
│        Parse AI Responses (JavaScript Code Node)                  │
│  Extracts text from API responses                               │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────┐
│          Append to Google Sheets (Google Sheets Node)             │
│  Columns: Session ID, URL, Summary, Insights, Email, Timestamp  │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────┐
│         Send Email Notification (Gmail Node)                     │
│  Sends formatted HTML email with summary & insights             │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────────────────────┐
│        Respond to Webhook (Respond to Webhook Node)              │
│  Returns success status and session ID to caller               │
└──────────────────────────────────────────────────────────────────┘
```

## Prerequisites

### 1. n8n Instance
- n8n self-hosted or cloud instance
- Admin access to create workflows and set credentials

### 2. API Keys & Credentials

#### Together AI API (for Gemma-2-27B-IT)
- Sign up at: https://www.together.ai
- Get API key from dashboard
- **Note**: Gemma-2-27B-IT is available on Together AI

#### Google Cloud (for Sheets & Gmail)
- Create OAuth2 credentials for Google Sheets API
- Enable Gmail API
- OAuth2 client ID and secret

#### Gmail
- Gmail account with OAuth2 configured
- Credentials will be set up in n8n

### 3. Google Sheets
- Create a spreadsheet with columns:
  - Session ID
  - Article URL
  - Summary
  - Insights
  - Email
  - Timestamp

## Setup Instructions

### Step 1: Set Environment Variables

In your n8n instance, set these environment variables:

```bash
# Together AI API Key (for Gemma model)
TOGETHER_API_KEY=your_together_ai_api_key

# Google Sheets ID (from the URL of your spreadsheet)
GOOGLE_SHEETS_ID=1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r
```

### Step 2: Import the Workflow

1. **In n8n UI**:
   - Click "Create New" → "Import from URL" OR
   - Click "New Workflow" → "Load" → Paste JSON directly

2. **Import Options**:
   - Copy the JSON from `article-processing-workflow.json`
   - In n8n, go to Workflows → Import

### Step 3: Configure Credentials

#### Gmail OAuth2
1. Click on "Send Email Notification" node
2. Click the "Gmail" credential dropdown
3. Click "Create New" → "Gmail OAuth2"
4. Follow Google OAuth2 flow
5. Grant permissions to Gmail

#### Google Sheets OAuth2
1. Click on "Append to Google Sheets" node
2. Click the "Google Sheets" credential dropdown
3. Click "Create New" → "Google Sheets OAuth2"
4. Follow Google OAuth2 flow
5. Grant permissions to Sheets and Drive

### Step 4: Configure Node Parameters

#### Webhook Trigger Setup
```json
{
  "path": "article-processor",
  "httpMethod": "POST",
  "responseMode": "immediately"
}
```

Your webhook URL will be:
```
https://your-n8n-instance.com/webhook/article-processor
```

#### Google Sheets Configuration
1. In "Append to Google Sheets" node:
   - Select your spreadsheet from the dropdown
   - Select "Articles" sheet (or your sheet name)
   - Ensure column names match: Session ID, Article URL, Summary, Insights, Email, Timestamp

### Step 5: Test the Workflow

1. **Get Test Webhook URL**:
   - In n8n, click the "Webhook Trigger" node
   - Copy the "Test" webhook URL

2. **Send Test Request**:
```bash
curl -X POST https://your-n8n-instance.com/webhook/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "article_url": "https://example.com/article",
    "session_id": "session-12345"
  }'
```

3. **Verify**:
   - Check n8n execution logs
   - Verify data appears in Google Sheets
   - Check email inbox for notification

## Request Format

The webhook expects POST requests with this structure:

```json
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "unique-session-id-12345"
}
```

### Parameters
- **email** (string, required): User's email for notification
- **article_url** (string, required): Full URL to the article to process
- **session_id** (string, required): Unique identifier for this processing session

## Response Format

### Success Response
```json
{
  "status": "success",
  "message": "Article processed successfully",
  "session_id": "unique-session-id-12345",
  "processed_at": "2024-02-12T10:30:00.000Z"
}
```

### Error Handling

The workflow includes error handling at each stage:
- If article fetch fails, the workflow stops and webhook returns error
- If AI APIs fail (timeout/rate limit), n8n retries automatically
- If Google Sheets insertion fails, the workflow logs error but continues to email

## AI Model Configuration

### Current Setup: Gemma-2-27B-IT via Together AI

The workflow uses **google/gemma-2-27b-it** through Together AI's API.

#### API Endpoint
```
https://api.together.xyz/v1/chat/completions
```

#### Model Parameters
```json
{
  "model": "google/gemma-2-27b-it",
  "temperature": 0.7,
  "max_tokens": 300,
  "top_p": 0.9
}
```

### Alternative Models (Via Together AI)

You can modify the "model" field in the HTTP nodes to use:
- `meta-llama/Llama-2-70b-chat-hf` - Larger, more capable
- `mistralai/Mistral-7B-Instruct-v0.2` - Smaller, faster
- `NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO` - High quality

### Using Ollama (Local Alternative)

If you prefer to run Gemma locally using Ollama:

1. **Change the HTTP node URL** to:
```
http://localhost:11434/api/chat
```

2. **Update the request body**:
```json
{
  "model": "gemma2:27b",
  "messages": [{...}],
  "stream": false
}
```

3. **Install Gemma in Ollama**:
```bash
ollama pull gemma2:27b
ollama run gemma2:27b
```

## Email Template

The workflow sends a formatted HTML email with:
- Article summary (3-5 sentences)
- Key insights (numbered list, 3-5 items)
- Article URL
- Session ID
- Processing timestamp

You can customize the email template in the "Send Email Notification" node's htmlEmail parameter.

## Monitoring & Logging

### View Workflow Executions
1. In n8n, go to Workflows
2. Click on your workflow
3. Click "Executions" tab
4. Filter by date, status, or search

### Troubleshooting

#### Webhook Not Triggering
- Verify the webhook URL is correct
- Check n8n is running and accessible
- Ensure firewall allows incoming requests

#### Article Fetch Failed
- Verify article URL is accessible from n8n instance
- Check if website blocks scraping (requires headers or proxy)
- Article may require authentication

#### Gemma API Errors
- Verify TOGETHER_API_KEY is set and valid
- Check API usage limits on Together AI dashboard
- Ensure request is within rate limits (50 requests/minute typical)

#### Google Sheets Not Updating
- Verify GOOGLE_SHEETS_ID is correct
- Check OAuth credentials are active
- Ensure sheet has correct columns
- Verify cells aren't locked/protected

#### Email Not Sending
- Verify Gmail credentials are valid
- Check if "Less Secure Apps" is enabled (for Gmail)
- Verify sender email is correct
- Check Gmail isn't blocking the app

## Cost Estimation (Monthly)

- **Together AI**: ~$0.01-0.05 per article (depending on model usage)
- **Google Sheets**: Free (within free tier limits)
- **Gmail**: Free
- **n8n Self-hosted**: One-time setup cost
- **n8n Cloud**: ~$0-30/month depending on execution volume

## Production Deployment Checklist

- [ ] Environment variables set in production
- [ ] Credentials configured and tested
- [ ] Workflow activated (toggle on)
- [ ] Google Sheets permissions verified
- [ ] Gmail sending limits increased (if high volume)
- [ ] Error notifications configured
- [ ] Execution logs monitored
- [ ] Rate limits configured on backend
- [ ] HTTPS/SSL enabled for webhook endpoint
- [ ] Backup credentials stored securely

## Advanced Customization

### Adding Error Notifications

Add a Slack node after any node that might fail:
1. Create Slack credential
2. Add "Send to Slack" node
3. Configure to trigger on error branch

### Rate Limiting

Add a "Wait" node after webhook trigger:
1. Set to wait X seconds between executions
2. Prevents API rate limit issues

### Batch Processing

Use "Loop Over Items" with "Split in Batches" node:
1. Process multiple articles in controlled batches
2. Add delay between batches

### Custom Prompts

Edit the JavaScript in these nodes to customize:
- Summarization style
- Insights extraction format
- Email template

## Support & References

- **n8n Docs**: https://docs.n8n.io
- **Together AI Docs**: https://www.together.ai/docs
- **Google Sheets API**: https://developers.google.com/sheets
- **Gmail API**: https://developers.google.com/gmail

## License

This workflow is provided as-is for educational and development purposes.

---

**Last Updated**: February 12, 2026
**Version**: 1.0
**Status**: Production Ready

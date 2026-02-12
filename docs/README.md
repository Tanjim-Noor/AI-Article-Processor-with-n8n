# 🤖 AI Article Processing Workflow - Complete Package

## 📦 What You're Getting

This is a **production-ready n8n workflow** that processes articles using AI (Gemma-2-27B-IT model) to generate summaries and extract insights. Perfect for your AI Agent Project with n8n.

### Files Included

```
📁 AI Agent Project with n8n/
├── 📄 article-processing-workflow.json          [← MAIN WORKFLOW - IMPORT THIS]
├── 📄 WORKFLOW_SETUP_GUIDE.md                   [Setup instructions for n8n]
├── 📄 BACKEND_INTEGRATION_GUIDE.md              [How to call from your backend]
├── 📄 QUICK_REFERENCE.md                        [Quick lookup guide]
└── 📄 README.md                                 [This file]
```

## 🚀 Quick Start (5 Minutes)

### 1. **Copy the Workflow JSON**
   Click the link below to download or copy the JSON:
   → **`article-processing-workflow.json`**

### 2. **Import into n8n**
   - Open your n8n instance
   - Go to "Workflows" → "Import from URL" or "Import"
   - Paste the JSON content
   - Click "Import"

### 3. **Set Environment Variables**
   ```bash
   TOGETHER_API_KEY=your_api_key_here
   GOOGLE_SHEETS_ID=your_sheet_id_here
   ```

### 4. **Configure Credentials**
   - Gmail OAuth2
   - Google Sheets OAuth2

### 5. **Activate & Test**
   - Toggle workflow to "Active"
   - Use the test webhook URL to send test requests

## 📋 What the Workflow Does

```
Input: email, article_url, session_id
         ↓
[WEBHOOK] → [FETCH HTML] → [EXTRACT TEXT] 
         ↓                          ↓
    [SUMMARIZE]             [EXTRACT INSIGHTS]
    (Gemma AI)              (Gemma AI)
         ↓                          ↓
    [GOOGLE SHEETS] (Stores results)
         ↓
    [SEND EMAIL] (Notifies user)
         ↓
    [RESPOND] to webhook
Output: success status
```

## 🔧 Technical Stack

| Component | Tool | Purpose |
|-----------|------|---------|
| **Workflow Platform** | n8n | Orchestration |
| **AI Model** | Gemma-2-27B-IT | Summarization & Insights |
| **LLM Provider** | Together AI | API for Gemma model |
| **Spreadsheet** | Google Sheets | Data storage |
| **Email** | Gmail | User notifications |
| **Web Scraping** | HTTP Request | Article fetching |

## 📊 Architecture

```
┌─────────────────────┐
│   Your Backend      │
│   (FastAPI/Flask)   │
└──────────┬──────────┘
           │ POST
           ▼
[n8n Workflow Webhook]
    ├─ Fetch Article (HTTP)
    ├─ Extract Text (Code)
    ├─ Summarize (Gemma API)
    ├─ Extract Insights (Gemma API)
    ├─ Store (Google Sheets)
    ├─ Email (Gmail)
    └─ Response (Webhook)
           │
           ▼
    ┌──────────────┐
    │ User's Email │
    └──────────────┘
```

## 💻 Backend Integration

### FastAPI Example
```python
from fastapi import FastAPI
import httpx
import uuid

app = FastAPI()

@app.post("/api/process-article")
async def process_article(email: str, article_url: str):
    # Generate session ID
    session_id = str(uuid.uuid4())
    
    # Send to n8n
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://your-n8n-instance.com/webhook/article-processor",
            json={
                "email": email,
                "article_url": article_url,
                "session_id": session_id
            }
        )
    
    return {
        "status": "success",
        "session_id": session_id
    }
```

See **`BACKEND_INTEGRATION_GUIDE.md`** for complete examples in FastAPI, Flask, and more.

## 🔐 Security Checklist

- [ ] Environment variables set (not hardcoded)
- [ ] HTTPS enabled for webhooks
- [ ] API keys rotated regularly
- [ ] n8n credentials configured
- [ ] Webhook authentication configured
- [ ] Rate limiting enabled
- [ ] Firewall rules allow n8n

## ⚙️ Configuration Steps

### Step 1: Get API Keys
1. **Together AI** (for Gemma)
   - Sign up: https://www.together.ai
   - Get API key from dashboard

2. **Google OAuth2** (for Sheets & Gmail)
   - Google Cloud Console
   - Create project
   - Enable APIs: Gmail, Sheets
   - Create OAuth credentials

### Step 2: Set Environment Variables
```bash
export TOGETHER_API_KEY="your_together_ai_key"
export GOOGLE_SHEETS_ID="1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r"
```

### Step 3: Configure Google Sheets
Create a spreadsheet with these columns:
- Session ID
- Article URL
- Summary
- Insights
- Email
- Timestamp

### Step 4: Import & Setup Workflow
- Import `article-processing-workflow.json`
- Add Gmail credential
- Add Google Sheets credential
- Verify TOGETHER_API_KEY is set
- Activate workflow

### Step 5: Test
```bash
curl -X POST https://your-n8n.com/webhook/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "article_url": "https://example.com/article",
    "session_id": "session-001"
  }'
```

## 📖 Documentation

### For Setup & Configuration
→ **`WORKFLOW_SETUP_GUIDE.md`**
- Installation steps
- Credential setup
- Node configuration
- Testing
- Troubleshooting

### For Backend Integration
→ **`BACKEND_INTEGRATION_GUIDE.md`**
- FastAPI integration
- Flask integration
- Request/response examples
- Database integration
- Error handling
- Monitoring

### For Quick Reference
→ **`QUICK_REFERENCE.md`**
- Webhook URL
- Test commands
- Troubleshooting
- Performance tips
- Cost estimation
- Advanced features

## 🎯 Use Cases

1. **Content Summarization**: Automatically summarize news articles
2. **Research Assistant**: Extract key insights from research papers
3. **Team Knowledge Base**: Store article summaries in Google Sheets
4. **Email Digest**: Send daily email with article summaries
5. **Content Curation**: Automatically categorize and summarize content
6. **SEO Tools**: Generate metadata summaries for web pages

## 💰 Costs (Monthly)

- **Together AI**: ~$0.00025 per article (very affordable!)
- **Google Sheets**: Free
- **Gmail**: Free
- **n8n Self-hosted**: Infrastructure costs
- **n8n Cloud**: $0-30 depending on volume

**Total for 1000 articles/month: ~$0.25 + infrastructure costs**

## 🔧 Model Configuration

Current setup uses **Google Gemma-2-27B-IT** via Together AI.

### To Change Model (in HTTP Request nodes):

1. **Larger & more capable**:
   - `meta-llama/Llama-2-70b-chat-hf` (70B parameters)

2. **Faster & lighter**:
   - `mistralai/Mistral-7B-Instruct-v0.2` (7B parameters)

3. **High quality**:
   - `NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO` (Mixture of Experts)

Together AI has 100+ models available. See their docs for complete list.

## 🚨 Troubleshooting

### Webhook Not Triggering?
- Ensure workflow is **Active** (green toggle)
- Check firewall allows incoming POST

### Gmail Not Sending?
- Re-authenticate Gmail credential (OAuth refresh)
- Check email address is valid

### Google Sheets Not Updating?
- Verify spreadsheet has exact columns
- Check OAuth scope includes Sheets

### Gemma API Errors?
- Verify TOGETHER_API_KEY is set
- Check API usage limits in Together AI dashboard

See **`QUICK_REFERENCE.md`** for detailed troubleshooting.

## 📊 Monitoring & Results

### Check Results in Google Sheets
Navigate to your spreadsheet → "Articles" sheet
You'll see:
- Session ID (unique identifier)
- Article URL (source)
- Summary (3-5 sentences)
- Insights (3-5 key points)
- Email (recipient)
- Timestamp (when processed)

### Monitor in n8n
1. Go to Workflow → "Executions" tab
2. Filter by date/status
3. Click execution to see details
4. Check logs for errors

## 🔄 Data Flow Example

**Request from backend:**
```json
{
  "email": "user@company.com",
  "article_url": "https://medium.com/tech/ai-trends-2024",
  "session_id": "sess-abc123"
}
```

**Email received by user:**
```
Subject: 📄 Article Summary & Insights - Session sess-abc123

Article Summary
---------------
The article discusses recent developments in AI including advancements 
in transformer architectures, the rise of open-source models, and 
enterprise adoption patterns. Key areas of growth include multimodal 
AI systems and efficient inference techniques.

Key Insights
------------
1. Open-source models are changing competitive dynamics
2. Efficiency and cost optimization are now primary concerns
3. Enterprise adoption is accelerating
4. Multimodal capabilities are becoming expected
5. Fine-tuning on custom data provides competitive advantage

📎 Article URL: https://medium.com/tech/ai-trends-2024
🔐 Session ID: sess-abc123
⏰ Processed at: 2/12/2024, 10:30:00 AM
```

**Data stored in Google Sheets:**
```
Session ID | Article URL | Summary | Insights | Email | Timestamp
-----------|-------------|---------|----------|-------|----------
sess-abc123| medium.com/... | The article discusses... | 1. Open-source models... | user@company.com | 2024-02-12T10:30:00Z
```

## 🤝 Integration Points

### Frontend → Backend
Your frontend (Lovable/Streamlit) sends article URL and email to backend

### Backend → n8n
Your backend sends data to n8n webhook

### n8n → Services
- Fetches articles from URLs
- Calls Gemma API for AI
- Updates Google Sheets
- Sends Gmail notifications

## 📱 API Reference

### Webhook Endpoint
```
POST /webhook/article-processor
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "unique-id-12345"
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "message": "Article processed successfully",
  "session_id": "unique-id-12345",
  "processed_at": "2024-02-12T10:30:00.000Z"
}
```

## 🎓 Learning Resources

- **n8n Docs**: https://docs.n8n.io
- **Gemma Model**: https://www.together.ai/blog/intro-to-gemma-2
- **Google Sheets API**: https://developers.google.com/sheets
- **Gmail API**: https://developers.google.com/gmail

## 🔮 Future Enhancements

1. **Add Firecrawl** for better web scraping
2. **Add Vector Database** for semantic search
3. **Add Webhooks** for status updates
4. **Add Slack notifications** for errors
5. **Add Caching** to avoid reprocessing
6. **Add Multiple Languages** support
7. **Add Custom Prompts** for different article types

## 📞 Support

**Issues with n8n?**
- Community Forum: https://community.n8n.io
- Discord: Join n8n Discord

**Issues with Together AI?**
- Support: https://together.ai/contact
- Docs: https://www.together.ai/docs

**Issues with this workflow?**
- Check QUICK_REFERENCE.md for troubleshooting
- Review WORKFLOW_SETUP_GUIDE.md for configuration

## 📄 Files Summary

| File | Purpose | Audience |
|------|---------|----------|
| `article-processing-workflow.json` | Main workflow | n8n admins |
| `WORKFLOW_SETUP_GUIDE.md` | n8n setup | n8n users |
| `BACKEND_INTEGRATION_GUIDE.md` | Code integration | Backend devs |
| `QUICK_REFERENCE.md` | Quick lookup | Everyone |
| `README.md` | Overview | Everyone |

## ✅ Pre-Deployment Checklist

- [ ] Together AI account created & API key obtained
- [ ] Google Sheets spreadsheet created with correct columns
- [ ] Google OAuth2 credentials configured
- [ ] Gmail account configured (OAuth2)
- [ ] Environment variables set (TOGETHER_API_KEY, GOOGLE_SHEETS_ID)
- [ ] n8n instance running and accessible
- [ ] Workflow imported into n8n
- [ ] Credentials added: Gmail + Google Sheets
- [ ] Workflow tested with sample request
- [ ] Email received from Gmail
- [ ] Data appears in Google Sheets
- [ ] Backend integration code complete
- [ ] Rate limiting configured
- [ ] Monitoring/logging set up

## 🎉 You're All Set!

Your n8n workflow is ready to process articles with AI. 

**Next Steps:**
1. Import the JSON workflow
2. Configure credentials (Gmail, Google Sheets, Together AI)
3. Test with sample data
4. Integrate with your backend
5. Deploy to production

---

**Version**: 1.0  
**Last Updated**: February 12, 2026  
**Status**: Production Ready ✅  
**License**: Educational/Development Use

**Built with**: n8n + Gemma 2 27B IT + Google Sheets + Gmail

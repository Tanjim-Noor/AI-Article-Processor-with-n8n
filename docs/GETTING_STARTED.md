# ⚡ Getting Started - 10 Minute Setup

## 1️⃣ Download the Workflow (2 min)

**File**: `article-processing-workflow.json`

Right-click → Copy or download directly from your workspace.

## 2️⃣ Create Required Accounts (3 min)

### Together AI (for Gemma Model)
- [ ] Visit: https://www.together.ai
- [ ] Sign up / Login
- [ ] Go to Account → API Keys
- [ ] Copy your API key
- [ ] **Save**: `TOGETHER_API_KEY=sk_xxx...`

### Google Cloud (for Sheets & Gmail)
- [ ] Visit: https://console.cloud.google.com
- [ ] Create new project
- [ ] Enable APIs: "Gmail API" and "Google Sheets API"
- [ ] Create OAuth2 credentials (Web Application type)
- [ ] Add redirect: `https://your-n8n-instance.com/oauth2/callback`

## 3️⃣ Create Google Sheets (2 min)

- [ ] Create new Google Sheet
- [ ] Create sheet named "Articles"
- [ ] Add columns (in order):
  - Session ID
  - Article URL
  - Summary
  - Insights
  - Email
  - Timestamp
- [ ] Copy Spreadsheet ID from URL
- [ ] **Save**: `GOOGLE_SHEETS_ID=1a2b3c4d5e6f7g...`

## 4️⃣ Set Environment Variables (1 min)

In your n8n instance (or system):

```bash
export TOGETHER_API_KEY="sk_xxx..."
export GOOGLE_SHEETS_ID="1a2b3c4d5e6f7g..."
```

**Windows**: Set as environment variables in System Preferences → Environment Variables

## 5️⃣ Import Workflow into n8n (2 min)

1. Open your n8n instance
2. Click: **"New Workflow"** or **"Create New"**
3. Click: **"Import"** or **"Import from URL"**
4. Paste the entire content of `article-processing-workflow.json`
5. Click: **"Import"**

## 6️⃣ Configure Credentials (2 min)

### Gmail Setup
1. Click: **"Send Email Notification"** node
2. Click: Credential dropdown → **"Create New"** → **"Gmail OAuth2"**
3. Click: **"Connect to Google"**
4. Allow permissions
5. Done ✅

### Google Sheets Setup
1. Click: **"Append to Google Sheets"** node
2. Click: Credential dropdown → **"Create New"** → **"Google Sheets OAuth2"**
3. Click: **"Connect to Google"**
4. Allow permissions
5. Done ✅

## 7️⃣ Verify Configuration (1 min)

### In "Append to Google Sheets" node:
- [ ] Spreadsheet: Select your spreadsheet
- [ ] Sheet: Select "Articles"
- [ ] Columns match exactly (Session ID, Article URL, Summary, Insights, Email, Timestamp)

## 8️⃣ Activate & Test (1 min)

1. **Activate Workflow**: Toggle **"Active"** switch (should turn green)
2. **Get Test URL**: Click **"Webhook Trigger"** node → Copy test webhook URL
3. **Send Test Request**:

```bash
curl -X POST "https://your-n8n-instance.com/webhook/article-processor" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your-email@example.com",
    "article_url": "https://en.wikipedia.org/wiki/Artificial_intelligence",
    "session_id": "test-001"
  }'
```

4. Check:
   - [ ] Workflow shows execution in logs
   - [ ] Email received from Gmail
   - [ ] Data appears in Google Sheets

## 🎉 Success Points

✅ = It's working!

| Check | Status |
|-------|--------|
| Workflow executes | ✅ |
| Email received | ✅ |
| Google Sheets updated | ✅ |
| No errors in logs | ✅ |

## 🔗 Integration with Backend

Your backend should POST to:

```
https://your-n8n-instance.com/webhook/article-processor

Request body:
{
  "email": "user@example.com",
  "article_url": "https://example.com/article",
  "session_id": "unique-id"
}
```

**Example (Python)**:
```python
import requests
import uuid

response = requests.post(
    "https://your-n8n-instance.com/webhook/article-processor",
    json={
        "email": "user@example.com",
        "article_url": "https://example.com/article",
        "session_id": str(uuid.uuid4())
    }
)
```

## ❓ Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| "Webhook not triggering" | Activate workflow (green toggle) |
| "Gmail errors" | Re-authenticate Gmail credential |
| "Google Sheets not updating" | Verify spreasheet ID and columns |
| "API Key invalid" | Check TOGETHER_API_KEY is set |
| "404 on webhook" | Copy exact URL from Webhook Trigger node |

See: `QUICK_REFERENCE.md` for detailed troubleshooting.

## 📚 Full Documentation

- **Setup Details**: See `WORKFLOW_SETUP_GUIDE.md`
- **Backend Code**: See `BACKEND_INTEGRATION_GUIDE.md`
- **Reference**: See `QUICK_REFERENCE.md`
- **Overview**: See `README.md`

## 🚀 Next Steps

1. ✅ Test workflow with sample data
2. ✅ Integrate with your backend code
3. ✅ Configure rate limiting
4. ✅ Set up monitoring/logging
5. ✅ Deploy to production

---

**Estimated Total Time**: ~10 minutes  
**Difficulty**: Beginner-friendly  
**Support**: See documentation files above

# Detailed Node Configuration Reference

## Node-by-Node Setup Instructions

---

## 1. Webhook Trigger (Core Node)

**Status**: ✅ Fully Configured

**Purpose**: Receives article processing requests from backend

**Configuration in JSON**:
```json
{
  "httpMethod": "POST",
  "path": "article-processor",
  "responseMode": "responseNode"
}
```

**Expected Input Format**:
```json
{
  "email": "user@example.com",
  "article_url": "https://medium.com/article/title",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Output Variable References**:
- `$json.body.email`
- `$json.body.article_url`
- `$json.body.session_id`

**Test Request**:
```bash
curl -X POST https://localhost:5678/webhook/article-processor \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@gmail.com",
    "article_url": "https://www.bbc.com/news/science_and_environment",
    "session_id": "test-session-001"
  }'
```

---

## 2. Firecrawl - Fetch Article (HTTP Request)

**Status**: 🔴 Requires API Key Setup

**Purpose**: Fetches article content using Firecrawl API

**Configuration**:

| Setting | Value |
|---------|-------|
| **Method** | POST |
| **URL** | https://api.firecrawl.dev/v0/scrape |
| **Auth Type** | HTTP Header Auth |
| **Content-Type** | application/json |

**Headers**:
```
Authorization: Bearer YOUR_FIRECRAWL_API_KEY
Content-Type: application/json
```

**Request Body**:
```json
{
  "url": "{{ $json.body.article_url }}",
  "timeout": 30000,
  "includeMarkdown": true
}
```

**Setup Steps**:
1. Go to https://www.firecrawl.dev and sign up
2. Get API key from dashboard
3. In n8n, create new "HTTP Header Auth" credential
4. Add header: `Authorization: Bearer YOUR_KEY`
5. Assign credential to this node
6. Test connection

**Expected Output**:
```json
{
  "data": {
    "markdown": "# Article Title\n\nArticle content...",
    "content": "<html>...</html>",
    "metadata": {...}
  },
  "success": true
}
```

**Error Handling**:
- 401: Invalid API key
- 403: Rate limit exceeded (free: 100/month)
- 500: Firecrawl server error (retry)
- Timeout: Site unreachable or too slow

---

## 3. Extract & Clean Text (Code Node)

**Status**: ✅ Fully Configured

**Purpose**: Cleans HTML/Markdown and prepares for AI processing

**Complete Code**:
```javascript
const firecrawlResponse = items[0].json;
const markup = firecrawlResponse.data?.markdown || 
               firecrawlResponse.data?.content || '';
const webhookData = $node['Webhook Trigger'].json.body;

let text = markup
  .replace(/[*_#\-\[\]()]/g, '')  // Remove markdown chars
  .replace(/\n\n+/g, '\n')         // Reduce multiple newlines
  .replace(/\s+/g, ' ')            // Normalize whitespace
  .trim();

return [{
  json: {
    cleaned_text: text.slice(0, 8000),  // Max 8000 chars
    source_url: webhookData.article_url,
    email: webhookData.email,
    session_id: webhookData.session_id,
    timestamp: new Date().toISOString()
  }
}];
```

**Input Variables**:
- `items[0].json` → Firecrawl response
- `$node['Webhook Trigger'].json.body` → Original request

**Output Fields**:
- `cleaned_text` - Article content (max 8000 chars)
- `source_url` - Article URL
- `email` - User email
- `session_id` - Session identifier
- `timestamp` - Processing start time

**Customization Options**:
```javascript
// To increase character limit:
text.slice(0, 12000)  // Change from 8000 to 12000

// To include more markdown symbols:
.replace(/[*_#\-\[\](){}<>`]/g, '')

// To keep paragraph breaks:
.replace(/\n\n+/g, '\n\n')  // Keep double newlines
```

---

## 4. Summarize Article (LangChain Agent)

**Status**: 🟡 Requires Model Connection

**Purpose**: Generate 3-5 sentence summary of article

**Configuration**:

| Setting | Value |
|---------|-------|
| **Agent Type** | LangChain Agent |
| **Model** | Google Gemini |
| **Temperature** | 0.5 (balanced) |

**System Prompt**:
```
You are an expert content summarizer. Read the following article 
and provide a concise summary in 3-5 sentences. Be clear, informative, 
and capture the main points.

Article:
{{ $json.cleaned_text }}

Provide only the summary, nothing else.
```

**Input Mapping**:
- `{{ $json.cleaned_text }}` - Article text from previous node

**Expected Output**:
```
Artificial intelligence is advancing rapidly with improvements in 
transformer architecture. Open-source models are democratizing AI 
access. Enterprises are adopting AI in production environments. 
Cost optimization and efficiency have become critical. Fine-tuning 
on custom data provides competitive advantage.
```

**Model Configuration**:
- **LLM**: Google Gemini Chat Model (already connected)
- **Temperature**: 0.5 (for consistency)
- **Max Tokens**: 500
- **Timeout**: 30 seconds

**Customization Options**:
```
// For detailed summary:
"provide a comprehensive summary in 5-10 sentences"

// For brief summary:
"in 2-3 sentences"

// For specific format:
"format as: [Main Topic], [Key Point 1], [Key Point 2]"

// For tone/style:
"Write summary for a 5th grader"
"Write in academic style"
"Write in journalistic style"
```

---

## 5. Extract Insights (LangChain Agent)

**Status**: 🟡 Requires Model Connection

**Purpose**: Extract 5 key insights/takeaways from article

**Configuration**:

| Setting | Value |
|---------|-------|
| **Agent Type** | LangChain Agent |
| **Model** | Google Gemini |
| **Temperature** | 0.7 (creative) |

**System Prompt**:
```
You are an expert analyst. Read the following article and extract 
5 key insights or takeaways. Format as a numbered list (1. 2. 3. 4. 5.). 
Each insight should be concise and actionable.

Article:
{{ $json.cleaned_text }}

Provide only the insights list, nothing else.
```

**Input Mapping**:
- `{{ $json.cleaned_text }}` - Article text

**Expected Output**:
```
1. Open-source AI models are reducing dependence on proprietary solutions
2. Cost optimization is now as important as model performance
3. Real-world deployment requires careful attention to inference speed
4. Enterprise adoption is accelerating across industries
5. Domain-specific fine-tuning provides significant competitive advantages
```

**Model Configuration**:
- **LLM**: Google Gemini Chat Model
- **Temperature**: 0.7 (more creative than summary)
- **Max Tokens**: 600
- **Timeout**: 30 seconds

**Customization Options**:
```
// For different number of insights:
"Extract 3 key insights"
"Extract 10 key points"

// For specific domain:
"Extract insights relevant to business leaders"
"Extract insights for technical development"
"Extract insights for data scientists"

// For action-oriented output:
"Extract 5 actionable insights"
"Extract 5 lessons learned"
"Extract 5 best practices"
```

---

## 6. Google Gemini Model (LLM Node)

**Status**: ✅ Already Configured

**Purpose**: Provides language model for both AI agents

**Configuration**:
```json
{
  "modelName": "models/gemini-3-27b-it",
  "credentials": {
    "googlePalmApi": {
      "id": "U2BuNHTHRQpdN8GM",
      "name": "Google Gemini(PaLM) Api account"
    }
  }
}
```

**Connection Points**:
- Input: Used by "Summarize Article" agent
- Input: Used by "Extract Insights" agent

**Model Options in Gemini**:
| Model | Speed | Cost | Quality |
|-------|-------|------|---------|
| gemma-3-27b-it | Fast | Low | Good |
| gemini-1.5-pro | Slow | Medium | Excellent |
| gemini-1.5-flash | Very Fast | Low | Good |

**Testing Connection**:
1. Create simple test prompt
2. Try model before main workflow
3. Verify: "Test Credentials" button works
4. Check quota limits in Google Cloud Console

---

## 7. Format Results (Code Node)

**Status**: ✅ Fully Configured

**Purpose**: Combine all results into single data object

**Complete Code**:
```javascript
const summarizeResult = items[0].json;
const insightsResult = items[1].json;
const originalData = $node['Extract & Clean Text'].json;

const summary = summarizeResult.output || 
                summarizeResult.text || '';
const insights = insightsResult.output || 
                 insightsResult.text || '';

return [{
  json: {
    summary: summary.trim(),
    insights: insights.trim(),
    session_id: originalData.session_id,
    email: originalData.email,
    source_url: originalData.source_url,
    timestamp: originalData.timestamp
  }
}];
```

**Input Requirements**:
- `items[0]` - Output from "Summarize Article"
- `items[1]` - Output from "Extract Insights"

**Output Structure**:
```json
{
  "summary": "3-5 sentence summary...",
  "insights": "1. Insight 1\n2. Insight 2\n3. Insight 3\n4. Insight 4\n5. Insight 5",
  "session_id": "uuid-string",
  "email": "user@example.com",
  "source_url": "https://example.com/article",
  "timestamp": "2024-02-13T10:30:00.000Z"
}
```

**Customization Options**:
```javascript
// Add more fields:
return [{
  json: {
    ...existing fields,
    article_length: originalData.cleaned_text.length,
    processing_time: Date.now() - startTime,
    model_used: "gemini-3-27b-it"
  }
}];
```

---

## 8. Google Sheets - Append Row

**Status**: 🔴 Requires Setup

**Purpose**: Store results in Google Sheets for record-keeping

**Configuration Steps**:

### Step 1: Create Google Sheet
1. Go to Google Sheets (https://sheets.google.com)
2. Create new sheet → Name it "Article Processing"
3. Add headers in Row 1:
   ```
   Session ID | Article URL | Summary | Insights | Email | Timestamp
   ```
4. Get Sheet ID from URL:
   ```
   https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit
   Save: SHEET_ID
   ```

### Step 2: Configure n8n Credential
1. In n8n, go to Credentials
2. Create new "Google Sheets OAuth2"
3. Authenticate with Google account
4. Grant scope: "See, create, and modify Google Sheets"

### Step 3: Node Configuration
```json
{
  "operation": "append",
  "sheetId": "YOUR_SHEET_ID",
  "sheetName": "Sheet1",
  "columns": "Session ID,Article URL,Summary,Insights,Email,Timestamp"
}
```

**Replace Values**:
| Field | Example |
|-------|---------|
| `sheetId` | `1BxiMVs0XRA5nFMKekKVJ0yR5Y3qBiC_VvfMqxW7Yw84` |
| `sheetName` | `Article_Processing` |

**Data Mapping**:
When n8n asks for column mapping:
- Session ID → `{{ $json.session_id }}`
- Article URL → `{{ $json.source_url }}`
- Summary → `{{ $json.summary }}`
- Insights → `{{ $json.insights }}`
- Email → `{{ $json.email }}`
- Timestamp → `{{ $json.timestamp }}`

**Expected Result in Sheet**:
```
Row 2: [session-123] [https://...] [Summary text...] [1. Insight...] [user@...] [2024-02-13T10:30:00.000Z]
Row 3: [session-124] [https://...] [Summary text...] [1. Insight...] [user@...] [2024-02-13T10:35:00.000Z]
```

---

## 9. Send Email to User (Gmail Node)

**Status**: 🔴 Requires Gmail Setup

**Purpose**: Deliver results to user via email

**Configuration Steps**:

### Step 1: Gmail OAuth2 Credential
1. In n8n → Credentials → New
2. Type: "Gmail OAuth2"
3. Click "Authenticate with Google"
4. Grant: "Send emails on your behalf"

### Step 2: Node Configuration
```json
{
  "fromEmail": "your-email@gmail.com",
  "toEmail": "{{ $json.email }}",
  "subject": "📄 Article Summary & Insights - Session {{ $json.session_id }}",
  "textPlain": "Email body text..."
}
```

### Step 3: Email Template
**Subject Line**:
```
📄 Article Summary & Insights - Session {{ $json.session_id }}
```

**Body Template** (Plain Text):
```
Hi,

Your article has been processed successfully!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ARTICLE SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{{ $json.summary }}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
KEY INSIGHTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{{ $json.insights }}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Article URL: {{ $json.source_url }}
Session ID: {{ $json.session_id }}
Processed at: {{ $json.timestamp }}

Best regards,
AI Article Processing System
```

**Alternative HTML Template**:
```html
<h2>Article Summary & Insights</h2>
<p>Your article has been processed successfully!</p>

<h3>Summary</h3>
<p>{{ $json.summary }}</p>

<h3>Key Insights</h3>
<pre>{{ $json.insights }}</pre>

<hr>
<p><strong>Article URL:</strong> <a href="{{ $json.source_url }}">{{ $json.source_url }}</a></p>
<p><strong>Session ID:</strong> {{ $json.session_id }}</p>
<p><strong>Processed at:</strong> {{ $json.timestamp }}</p>
```

**Variable References**:
- `{{ $json.email }}` - Recipient email
- `{{ $json.summary }}` - AI-generated summary
- `{{ $json.insights }}` - AI-extracted insights
- `{{ $json.source_url }}` - Article URL
- `{{ $json.session_id }}` - Unique session ID
- `{{ $json.timestamp }}` - Processing timestamp

**Email Settings**:
| Option | Recommended |
|--------|-------------|
| From | Your Gmail address |
| To | `{{ $json.email }}` (dynamic) |
| CC | (optional) your email for backup |
| BCC | (optional) logging email |
| Reply-To | Your email |

---

## 10. Respond to Webhook (Response Node)

**Status**: ✅ Fully Configured

**Purpose**: Send success response back to backend

**Configuration**:
```json
{
  "responseMode": "responseNode",
  "statusCode": 200
}
```

**Default Respond Body**:
```json
{
  "status": "success",
  "message": "Article processed and results sent"
}
```

**Optional Custom Response**:
```json
{
  "status": "success",
  "session_id": "{{ $json.session_id }}",
  "message": "Article processed, email sent",
  "timestamp": "{{ $json.timestamp }}",
  "data": {
    "summary_length": "{{ $json.summary.length }}",
    "insights_count": 5
  }
}
```

---

## Connection Diagram

```
Webhook Trigger (Receives request)
       ↓
Firecrawl API (Fetch article content)
       ↓
Extract & Clean Text (Process content)
       ↓
       ├──→ Summarize Article → ┐
       │    (Use Gemini)        │
       │                        → Format Results
       └──→ Extract Insights ──→ ┘
            (Use Gemini)           ↓
                                   ├──→ Google Sheets (Store)
                                   │        ↓
                                   │    Respond to Webhook
                                   │
                                   └──→ Gmail (Send) 
                                            ↓
                                        Respond to Webhook
```

---

## Variable Reference Sheet

### Available in All Nodes

| Variable | Source | Example |
|----------|--------|---------|
| `$json.body.email` | Webhook | `user@gmail.com` |
| `$json.body.article_url` | Webhook | `https://example.com/article` |
| `$json.body.session_id` | Webhook | `uuid-string` |
| `$json.cleaned_text` | Extract node | Full article text |
| `$json.summary` | Summary agent | Summary text |
| `$json.insights` | Insights agent | Numbered list |
| `$json.timestamp` | Code nodes | ISO timestamp |

### Node-Specific References

**In Summarize/Insights agents**:
```
{{ $json.cleaned_text }}  - Article to process
```

**In Format Results**:
```
items[0].json  - Summarize output
items[1].json  - Insights output
```

**In Google Sheets/Gmail**:
```
{{ $json.email }}
{{ $json.source_url }}
{{ $json.session_id }}
{{ $json.timestamp }}
{{ $json.summary }}
{{ $json.insights }}
```


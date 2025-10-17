# TDS Project 1 - Final Validation Checklist

## ✅ Critical Requirements Verification

### 1. **Response Flow**
- [x] Returns HTTP 200 immediately with JSON: `{"status":"accepted","task":"...","round":...,"nonce":"..."}`
- [x] Processes task in background (up to 10 minutes)
- [x] Posts results to `evaluation_url` with exponential backoff (5 retries)

### 2. **Two-Round System**
- [x] **Round 1**: Creates NEW GitHub repository using task name
- [x] **Round 2**: Updates EXISTING repository (same task field)
- [x] Repository naming: `task-{task_name}` for consistency across rounds

### 3. **GitHub Integration**
- [x] Uses GitHub (not GitLab/HuggingFace repos)
- [x] Deploys to GitHub Pages
- [x] Generates static HTML/CSS/JS only (no backend)
- [x] Ensures `index.html` at root for GitHub Pages

### 4. **JSON Format to evaluation_url**
```json
{
  "email": "...",
  "task": "...", 
  "round": 1,
  "nonce": "...",
  "repo_url": "...",
  "commit_sha": "...",
  "pages_url": "..."
}
```
- [x] Implemented in utils.py `send_evaluation_post()`

### 5. **Attachments Handling**
- [x] Decodes base64 encoded attachments
- [x] Identifies MIME types (PNG, JPG, CSV, etc.)
- [x] Passes attachment info to LLM for processing
- [x] Saves attachments to task directory

### 6. **LLM Integration**
- [x] Uses AI Pipe endpoint: `https://aipipe.org/openai/v1/chat/completions`
- [x] Supports both `AIPIPE_TOKEN` and `OPENAI_API_KEY` environment variables
- [x] Uses `gpt-4o-mini` model (no "openai/" prefix)
- [x] Generic prompts to handle ANY task (not hardcoded)

### 7. **Round 2 Specific**
- [x] Handles `round2` array with multiple briefs
- [x] Processes JavaScript validation `checks`
- [x] Updates existing code based on validation requirements
- [x] Preserves Round 1 functionality while adding Round 2 features

### 8. **Security**
- [x] Verifies incoming `secret` against `APP_SECRET`
- [x] Returns `nonce` in immediate response (replay attack prevention)
- [x] Uses `application/json` Content-Type

### 9. **Error Handling & Logging**
- [x] Comprehensive logging with timestamps and emojis
- [x] Logs to both console and `app_logs.log` file
- [x] Exponential backoff retry logic (5 attempts)
- [x] Graceful error handling throughout pipeline

### 10. **Static Site Compatibility**
- [x] LLM prompts ensure no backend/server-side code
- [x] No npm/build processes required
- [x] Self-contained HTML with embedded CSS/JS
- [x] GitHub Pages compatible output

## 🧪 **Pre-Submission Testing**

### Test Round 1
```bash
curl -X POST your-endpoint.com/task \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "secret": "your_secret_key",
    "task": "test-task-123",
    "round": 1,
    "nonce": "round1-test",
    "brief": "Create a simple HTML dashboard",
    "checks": "",
    "evaluation_url": "https://webhook.site/your-id",
    "attachments": []
  }'
```

### Test Round 2 (after Round 1 completes)
```bash
curl -X POST your-endpoint.com/task \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com", 
    "secret": "your_secret_key",
    "task": "test-task-123",
    "round": 2,
    "nonce": "round2-test",
    "brief": "Update the dashboard",
    "checks": "",
    "evaluation_url": "https://webhook.site/your-id",
    "round2": [
      {
        "brief": "Add a search box",
        "checks": "document.querySelector('#search') !== null"
      }
    ]
  }'
```

## 🚀 **Deployment Checklist**

### Environment Variables
```bash
APP_SECRET="your_chosen_secret"
GITHUB_TOKEN="your_github_pat"
GITHUB_USERNAME="your_username"
AIPIPE_TOKEN="your_aipipe_token"
# OR alternatively:
# OPENAI_API_KEY="your_aipipe_token"
# OPENAI_BASE_URL="https://aipipe.org/openai/v1"
```

### Final Validation Steps
1. **Health Check**: `curl your-endpoint.com/` → should return server status
2. **Immediate Response**: POST to `/task` should return 200 OK immediately
3. **Background Processing**: Check logs for task processing within 10 minutes
4. **GitHub Repo**: Verify new repo created (Round 1) or updated (Round 2)
5. **GitHub Pages**: Verify Pages enabled and accessible
6. **Evaluation Post**: Check webhook.site for evaluation_url POST
7. **Round 2 Test**: Verify existing repo is updated, not recreated

## ⚠️ **Common Pitfalls to Avoid**
- ❌ Don't wait for GitHub Pages to go live before posting to evaluation_url
- ❌ Don't create new repo for Round 2 (update existing one)
- ❌ Don't use backend code in generated HTML
- ❌ Don't hardcode task examples (make generic)
- ❌ Don't forget to return the nonce in immediate response
- ❌ Don't use localStorage/sessionStorage in generated code

## 📋 **Google Form Submission**
- **Endpoint URL**: `https://your-deployment.com/task`
- **Secret**: Your chosen APP_SECRET value
- **GitHub Account**: IITM or personal (both accepted)
- **Deadline**: October 17, 2025

## 🎯 **Success Indicators**
✅ Immediate 200 OK response with correct JSON format
✅ Background processing completes within 10 minutes
✅ GitHub repositories created/updated successfully
✅ GitHub Pages enabled and working
✅ Evaluation URL receives POST with correct data
✅ Round 2 updates existing repo (doesn't create new one)
✅ Generated code works on GitHub Pages
✅ JavaScript validation checks pass (Round 2)

**Your project is ready for submission!** 🚀
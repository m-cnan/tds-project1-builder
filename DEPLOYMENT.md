# TDS Project 1 - Deployment Guide

## Quick Setup Checklist

### 1. Environment Setup
```bash
# Clone/setup your project
cd /home/sinan/Documents/proj/tds_proj

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Secrets
```bash
# Copy example file
cp .env.example .env

# Edit .env with your actual values:
# - APP_SECRET: Choose a strong secret key
# - GITHUB_TOKEN: GitHub Personal Access Token with repo and workflow scopes
# - GITHUB_USERNAME: Your GitHub username  
# - AIPIPE_TOKEN: Your AI Pipe token from https://aipipe.org
```

### 3. Local Testing
```bash
# Start the server
uvicorn app.server:app --reload

# In another terminal, run tests
python test_endpoint.py
```

## Production Deployment Options

### Option 1: HuggingFace Spaces (Recommended)

1. **Create Space:**
   - Go to https://huggingface.co/spaces
   - Create new Space with Python/Gradio
   - Upload your project files

2. **Set Environment Variables:**
   ```
   APP_SECRET=your_secret_here
   GITHUB_TOKEN=your_github_token
   GITHUB_USERNAME=your_username
   AIPIPE_TOKEN=your_aipipe_token
   ```

3. **Create app.py for HuggingFace:**
   ```python
   import uvicorn
   from app.server import app
   
   if __name__ == "__main__":
       uvicorn.run(app, host="0.0.0.0", port=7860)
   ```

4. **Your endpoint will be:**
   `https://your-username-your-space.hf.space/task`

### Option 2: Vercel

1. **Install Vercel CLI:**
   ```bash
   npm i -g vercel
   ```

2. **Create vercel.json:**
   ```json
   {
     "builds": [{"src": "app/server.py", "use": "@vercel/python"}],
     "routes": [{"src": "/(.*)", "dest": "app/server.py"}]
   }
   ```

3. **Deploy:**
   ```bash
   vercel --prod
   ```

### Option 3: Railway/Render

1. Connect GitHub repo
2. Set environment variables in dashboard
3. Deploy with automatic builds

## Pre-Submission Testing

### 1. Test Webhook Reception
- Create webhook at https://webhook.site
- Update test_endpoint.py with your webhook URL
- Run tests and verify webhook receives data

### 2. Verify GitHub Integration
- Test that repos are created
- Test that GitHub Pages is enabled
- Verify commit SHAs are correct

### 3. Test Both Rounds
```bash
# Test Round 1
curl -X POST your-endpoint.com/task -H "Content-Type: application/json" -d '{
  "email": "test@example.com",
  "secret": "your_secret",
  "task": "test-task-123", 
  "round": 1,
  "nonce": "test-nonce-1",
  "brief": "Create a simple HTML page",
  "checks": "",
  "evaluation_url": "your-webhook-url"
}'

# Wait for processing, then test Round 2 with same task
curl -X POST your-endpoint.com/task -H "Content-Type: application/json" -d '{
  "email": "test@example.com",
  "secret": "your_secret", 
  "task": "test-task-123",
  "round": 2,
  "nonce": "test-nonce-2", 
  "brief": "Update the page",
  "checks": "",
  "evaluation_url": "your-webhook-url",
  "round2": [{"brief": "Add a button", "checks": "document.querySelector('button') !== null"}]
}'
```

## Common Issues & Solutions

### Issue: GitHub API Rate Limits
- **Solution**: Use GitHub Personal Access Token, not basic auth
- **Prevention**: Add delays between operations

### Issue: AI Pipe API Errors  
- **Solution**: Check token validity, verify endpoint URLs
- **Prevention**: Add proper error handling and retries

### Issue: GitHub Pages Not Enabled
- **Solution**: Ensure repo is public, check permissions
- **Prevention**: Add retry logic for Pages enablement

### Issue: Attachment Processing Fails
- **Solution**: Validate base64 encoding, check file sizes
- **Prevention**: Add MIME type validation

## Final Submission

1. **Google Form Submission:**
   - Endpoint URL: `https://your-deployment.com/task`
   - Secret: `your_chosen_secret`

2. **Verification:**
   - Endpoint responds with 200 OK immediately
   - Returns correct JSON format
   - Processes tasks in background
   - Creates GitHub repos successfully
   - Posts to evaluation URL with retries

3. **Monitoring:**
   - Check logs: `tail -f app_logs.log`  
   - Monitor webhook for evaluation posts
   - Verify GitHub repos are created

## Emergency Debugging

If your endpoint fails during evaluation:

1. **Check Logs:**
   ```bash
   tail -f app_logs.log | grep ERROR
   ```

2. **Test Manually:**
   ```bash
   python test_endpoint.py
   ```

3. **Verify Environment:**
   ```bash
   echo $AIPIPE_TOKEN | head -c 20  # Check token exists
   curl -H "Authorization: Bearer $GITHUB_TOKEN" https://api.github.com/user  # Test GitHub
   ```

4. **Health Check:**
   ```bash
   curl your-endpoint.com/
   ```

## Success Indicators

✅ **Immediate Response:** Returns JSON with status, task, round, nonce
✅ **Background Processing:** Creates/updates repos within 10 minutes  
✅ **Round 1:** Creates NEW repository
✅ **Round 2:** Updates EXISTING repository
✅ **GitHub Pages:** Enabled and accessible
✅ **Evaluation Post:** Successfully posts to evaluation_url with retries
✅ **Static Content:** Generated code works on GitHub Pages
✅ **Attachment Handling:** Decodes and processes base64 files
✅ **Logging:** Comprehensive logs for debugging

Good luck with your submission! 🚀
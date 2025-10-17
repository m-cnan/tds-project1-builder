---
title: TDS Project 1 LLM Builder
emoji: 🚀
colorFrom: blue
colorTo: red
sdk: docker
pinned: false
app_port: 7860
---

# TDS Project 1 - LLM Code Deployment Agent

Automated agent for IITM TDS Project 1. Receives tasks, generates code using LLM, and deploys to GitHub Pages.

## API Endpoint

**POST /task**

Receives task requests and processes them in the background.

### Example Request:
```json
{
  "email": "test@example.com",
  "secret": "your_secret",
  "task": "portfolio-site",
  "round": 1,
  "nonce": "unique-id-123",
  "brief": "Create a modern portfolio website",
  "checks": "",
  "evaluation_url": "https://example.com/evaluate",
  "attachments": []
}
```

### Response:
```json
{
  "status": "accepted",
  "task": "portfolio-site",
  "round": 1,
  "nonce": "unique-id-123"
}
```

## Features

- ✅ Immediate HTTP 200 response
- ✅ Background processing within 10 minutes
- ✅ Round 1: Creates new GitHub repositories
- ✅ Round 2: Updates existing repositories
- ✅ AI-powered code generation via AI Pipe
- ✅ Automatic GitHub Pages deployment
- ✅ Exponential backoff retry for evaluation posting
- ✅ Comprehensive logging

## Environment Variables Required

Set these in your HuggingFace Space settings:

- `APP_SECRET`: Your chosen secret for request validation
- `GITHUB_TOKEN`: GitHub Personal Access Token
- `GITHUB_USERNAME`: Your GitHub username
- `AIPIPE_TOKEN`: Your AI Pipe token

## License

MIT License
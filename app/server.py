"""
Main FastAPI server application.

Exposes the /task endpoint to receive and process assignments.
"""
import logging
import os
import time
from fastapi import FastAPI, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List, Optional, Dict

from .config import settings
from . import utils
from . import llm_generator
from . import github_util

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app_logs.log')
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="LLM Code Deployment Agent",
    description="An agent that receives tasks, generates code via LLM, and deploys to GitHub Pages.",
    version="1.0.0"
)

# --- Pydantic Models for Request Body ---
class Attachment(BaseModel):
    filename: str
    content: str  # base64 encoded

class Round2Item(BaseModel):
    brief: str
    checks: str

class TaskRequest(BaseModel):
    email: str
    secret: str
    task: str
    round: int
    nonce: str
    brief: str
    checks: str
    evaluation_url: str
    attachments: Optional[List[Attachment]] = None
    round2: Optional[List[Round2Item]] = None  # Only present in Round 2

# --- Background Task Logic ---
def process_task(request_data: TaskRequest):
    """
    The main logic for handling a task, designed to be run in the background.
    """
    task_id = request_data.nonce
    logger.info(f"🔥 BACKGROUND PROCESSING STARTED - Task: {request_data.task}, Round: {request_data.round}, Nonce: {task_id}")
    start_time = time.time()

    # 1. Save attachments
    task_dir = utils.save_attachments(request_data.attachments, task_id)

    # 2. Generate code using LLM based on round
    if request_data.round == 1:
        # Round 1: Generate initial code from brief
        success = llm_generator.generate_code_from_brief(request_data.brief, task_dir, task_id, request_data.attachments)
        if not success:
            logger.error(f"[{task_id}] Aborting task due to code generation failure.")
            return
    elif request_data.round == 2:
        # Round 2: Update existing code based on round2 array
        if request_data.round2:
            success = llm_generator.update_code_for_round2(request_data.brief, request_data.round2, task_dir, task_id, request_data.attachments)
        else:
            # Fallback to regular update if no round2 array
            success = llm_generator.generate_code_from_brief(request_data.brief, task_dir, task_id, request_data.attachments)
        if not success:
            logger.error(f"[{task_id}] Aborting task due to Round 2 code generation failure.")
            return
    else:
        logger.warning(f"[{task_id}] No action defined for round {request_data.round}. Skipping code generation.")
        return

    # 3. Handle GitHub repo based on round
    repo_name = f"task-{request_data.task}"  # Use task name for consistent repo naming across rounds
    if request_data.round == 1:
        # Round 1: Create NEW repository
        repo = github_util.create_new_repo(repo_name, task_id)
    else:
        # Round 2: Update existing repository
        repo = github_util.get_existing_repo(repo_name, task_id)
    
    if not repo:
        logger.error(f"[{task_id}] Aborting task due to GitHub repo failure for round {request_data.round}.")
        return

    # 4. Generate README.md
    try:
        with open(os.path.join(task_dir, "index.html"), "r") as f:
            generated_code = f.read()
        readme_content = llm_generator.generate_readme(request_data.brief, generated_code, task_id)
        if readme_content:
            with open(os.path.join(task_dir, "README.md"), "w") as f:
                f.write(readme_content)
            logger.info(f"[{task_id}] Successfully generated and saved README.md")
        else:
            logger.warning(f"[{task_id}] README.md generation failed. Proceeding without it.")
    except Exception as e:
        logger.error(f"[{task_id}] An error occurred during README generation: {e}")

    # 5. Commit and push generated files
    files_to_commit = {
        "index.html": os.path.join(task_dir, "index.html"),
    }
    if os.path.exists(os.path.join(task_dir, "README.md")):
        files_to_commit["README.md"] = os.path.join(task_dir, "README.md")
        
    commit_sha = github_util.commit_and_push_files(repo, files_to_commit, task_id)
    if not commit_sha:
        logger.error(f"[{task_id}] Aborting task due to commit/push failure.")
        return

    # 6. Enable GitHub Pages
    pages_url = github_util.enable_github_pages(repo, task_id)
    if not pages_url:
        logger.error(f"[{task_id}] Could not enable or retrieve GitHub Pages URL.")
        # Continue anyway, but report the missing URL

    # 7. Send final evaluation POST request
    evaluation_payload = {
        "email": request_data.email,
        "task": request_data.task,
        "round": request_data.round,
        "nonce": request_data.nonce,
        "repo_url": repo.html_url,
        "commit_sha": commit_sha,
        "pages_url": pages_url or f"https://{settings.GITHUB_USERNAME}.github.io/{repo_name}/"
    }
    utils.send_evaluation_post(request_data.evaluation_url, evaluation_payload)

    end_time = time.time()
    duration = end_time - start_time
    logger.info(f"🎉 TASK COMPLETED - Task: {request_data.task}, Round: {request_data.round}, Duration: {duration:.2f}s")


# --- API Endpoint ---
@app.post("/task", status_code=200)
async def handle_task(request: TaskRequest, background_tasks: BackgroundTasks):
    """
    Receives a task, verifies the secret, and queues the task for background processing.
    Responds immediately with a 200 OK.
    """
    logger.info(f"=== INCOMING REQUEST === Task: {request.task}, Round: {request.round}, Nonce: {request.nonce}, Email: {request.email}")
    logger.info(f"Request details - Brief length: {len(request.brief)}, Attachments: {len(request.attachments or [])}, Evaluation URL: {request.evaluation_url}")
    
    # 1. Verify the secret
    if request.secret != settings.APP_SECRET:
        logger.warning(f"❌ SECURITY: Invalid secret received from {request.email}. Nonce: {request.nonce}")
        raise HTTPException(status_code=403, detail="Invalid secret")

    logger.info(f"✅ SECRET VERIFIED for {request.email}")

    # 2. Add the task to background processing
    logger.info(f"🚀 QUEUING TASK for background processing. Task: {request.task}, Round: {request.round}")
    background_tasks.add_task(process_task, request)

    # 3. Respond immediately with required format
    response = {
        "status": "accepted",
        "task": request.task,
        "round": request.round,
        "nonce": request.nonce
    }
    logger.info(f"✅ IMMEDIATE RESPONSE SENT: {response}")
    return response

@app.get("/", include_in_schema=False)
def root():
    return {"message": "LLM Code Deployment Agent is running."}

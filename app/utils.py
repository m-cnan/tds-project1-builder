"""
Utility functions for the application.

Includes helpers for:
- Decoding and saving base64 encoded attachments.
- MIME type detection for attachments.
- Sending evaluation results with exponential backoff retry mechanism.
"""
import base64
import logging
import os
import time
import mimetypes
from typing import List, Dict, Any

import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define a directory to save generated code and attachments
GENERATED_CODE_DIR = "app/generated_code"


def save_attachments(attachments: List[Dict[str, str]], task_id: str) -> str:
    """
    Decodes base64 attachments and saves them to a task-specific directory.
    Also detects MIME types for better handling.

    Args:
        attachments: A list of dictionaries, each with 'filename' and 'content'.
        task_id: A unique identifier for the task (e.g., nonce).

    Returns:
        The path to the directory where files were saved.
    """
    task_dir = os.path.join(GENERATED_CODE_DIR, task_id)
    os.makedirs(task_dir, exist_ok=True)

    if not attachments:
        logger.info(f"[{task_id}] No attachments to save.")
        return task_dir

    attachment_summary = []
    
    for attachment in attachments:
        filename = attachment.get('filename')
        content_b64 = attachment.get('content')

        if not filename or not content_b64:
            logger.warning(f"[{task_id}] Skipping invalid attachment: {attachment}")
            continue

        try:
            file_content = base64.b64decode(content_b64)
            file_path = os.path.join(task_dir, filename)
            
            # Detect MIME type
            mime_type, _ = mimetypes.guess_type(filename)
            if not mime_type:
                # Try to detect from content
                if file_content.startswith(b'\x89PNG'):
                    mime_type = 'image/png'
                elif file_content.startswith(b'\xff\xd8\xff'):
                    mime_type = 'image/jpeg'
                elif file_content.startswith(b'GIF87a') or file_content.startswith(b'GIF89a'):
                    mime_type = 'image/gif'
                elif filename.lower().endswith('.csv'):
                    mime_type = 'text/csv'
                else:
                    mime_type = 'application/octet-stream'
            
            with open(file_path, 'wb') as f:
                f.write(file_content)
                
            file_size = len(file_content)
            attachment_summary.append({
                'filename': filename,
                'path': file_path,
                'mime_type': mime_type,
                'size': file_size
            })
            
            logger.info(f"[{task_id}] Saved attachment: {filename} ({mime_type}, {file_size} bytes)")
            
        except (base64.binascii.Error, IOError) as e:
            logger.error(f"[{task_id}] Failed to save attachment {filename}: {e}")

    # Save attachment summary for reference
    if attachment_summary:
        summary_path = os.path.join(task_dir, "_attachments_summary.txt")
        with open(summary_path, 'w') as f:
            f.write("Attachment Summary:\n")
            for att in attachment_summary:
                f.write(f"- {att['filename']}: {att['mime_type']} ({att['size']} bytes)\n")

    return task_dir


def send_evaluation_post(evaluation_url: str, payload: Dict[str, Any], max_retries: int = 5):
    """
    Sends a POST request to the evaluation server with exponential backoff.

    Args:
        evaluation_url: The URL to send the POST request to.
        payload: The JSON payload to send.
        max_retries: The maximum number of times to retry the request.
    """
    attempt = 0
    wait_time = 1  # Initial wait time in seconds

    while attempt < max_retries:
        try:
            logger.info(f"[{payload.get('nonce')}] Sending evaluation to {evaluation_url}. Attempt {attempt + 1}/{max_retries}")
            response = requests.post(evaluation_url, json=payload, timeout=30)

            if response.status_code == 200:
                logger.info(f"[{payload.get('nonce')}] Evaluation successfully sent. Response: {response.json()}")
                return
            else:
                logger.warning(
                    f"[{payload.get('nonce')}] Evaluation server returned status {response.status_code}. "
                    f"Response: {response.text}"
                )

        except requests.RequestException as e:
            logger.error(f"[{payload.get('nonce')}] Failed to send evaluation: {e}")

        # If not successful, wait and try again
        attempt += 1
        if attempt < max_retries:
            logger.info(f"[{payload.get('nonce')}] Retrying in {wait_time} seconds...")
            time.sleep(wait_time)
            wait_time *= 2  # Exponential backoff

    logger.error(f"[{payload.get('nonce')}] Failed to send evaluation after {max_retries} attempts.")


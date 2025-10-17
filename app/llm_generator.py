"""
LLM-assisted code generation module.

Uses AI Pipe's OpenRouter proxy to generate code based on a natural language brief.
"""
import logging
import os
import requests
import json

from .config import settings

# Configure logging
logger = logging.getLogger(__name__)

def generate_code_from_brief(brief: str, task_dir: str, task_id: str, attachments=None) -> bool:
    """
    Generates code using an LLM based on the provided brief and saves it.

    This is a placeholder function. You should implement the actual logic to
    call your preferred LLM (OpenAI, Gemini, etc.) and parse the response.

    Args:
        brief: The natural language description of the app to generate.
        task_dir: The directory to save the generated code in.
        task_id: A unique identifier for the task.

    Returns:
        True if code generation and saving were successful, False otherwise.
    """
    logger.info(f"[{task_id}] Starting code generation with LLM.")

    # --- AI Pipe OpenRouter API Call Implementation --- #
    try:
        # Prepare attachment information for the prompt
        attachment_info = ""
        if attachments:
            attachment_info = "\n\nAttachments provided:\n"
            for att in attachments:
                attachment_info += f"- {att.filename} (base64 encoded)\n"
            attachment_info += "You can reference these attachments in your implementation.\n"

        # Enhanced prompt for GitHub Pages compatibility
        prompt = f"""Create a single, self-contained 'index.html' file based on the following brief. 

CRITICAL REQUIREMENTS:
- The file must be completely static (HTML, CSS, JavaScript only)
- NO backend code, APIs, or server-side functionality
- NO npm, build processes, or external dependencies requiring installation
- Must work directly when opened in a browser or deployed to GitHub Pages
- Include all CSS and JavaScript within the HTML file
- Make it responsive and visually appealing
- Only return the raw HTML code, no explanations or markdown

Brief: {brief}{attachment_info}"""

        # Use AI Pipe's OpenAI proxy
        response = requests.post(
            "https://aipipe.org/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.ai_token}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You are a web developer that only outputs raw code."},
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=60
        )
        
        if response.status_code != 200:
            logger.error(f"[{task_id}] AI Pipe API returned status {response.status_code}: {response.text}")
            return False
            
        response_data = response.json()
        generated_code = response_data["choices"][0]["message"]["content"].strip()
        
        # Clean up the response to get only the code block
        if generated_code.startswith('```html'):
            generated_code = generated_code[7:]
        if generated_code.endswith('```'):
            generated_code = generated_code[:-3]

        # Save the generated code to index.html
        output_path = os.path.join(task_dir, "index.html")
        with open(output_path, "w") as f:
            f.write(generated_code)

        logger.info(f"[{task_id}] Successfully generated and saved code to {output_path}")
        return True

    except Exception as e:
        logger.error(f"[{task_id}] LLM code generation failed: {e}")
        return False

def generate_readme(brief: str, generated_code: str, task_id: str) -> str:
    """
    Generates a README.md content based on the brief and the generated code.

    Args:
        brief: The natural language description of the app.
        generated_code: The code that was generated for the app.
        task_id: A unique identifier for the task.

    Returns:
        The content of the generated README.md file.
    """
    logger.info(f"[{task_id}] Starting README generation with LLM.")

    try:
        prompt = f"""Generate a complete README.md for a project based on the following brief and code.

The README.md should have the following sections:
- ## Summary: A brief summary of the project.
- ## Setup: How to set up and run the project.
- ## Usage: How to use the application.
- ## Code Explanation: A brief explanation of the code.
- ## License: Mention that the project is licensed under the MIT License.

Brief: {brief}

Generated Code (`index.html`):
```html
{generated_code}
```
"""

        # Use AI Pipe's OpenAI proxy for README generation
        response = requests.post(
            "https://aipipe.org/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.ai_token}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You are a technical writer that creates professional README.md files."},
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=60
        )
        
        if response.status_code != 200:
            logger.error(f"[{task_id}] AI Pipe API returned status {response.status_code}: {response.text}")
            return ""
            
        response_data = response.json()
        readme_content = response_data["choices"][0]["message"]["content"].strip()
        logger.info(f"[{task_id}] Successfully generated README.md content.")
        return readme_content

    except Exception as e:
        logger.error(f"[{task_id}] LLM README generation failed: {e}")
        return ""

def update_code_for_round2(original_brief: str, round2_items: list, task_dir: str, task_id: str, attachments=None) -> bool:
    """
    Updates existing code for Round 2 based on the round2 array.

    Args:
        original_brief: The original task description from Round 1.
        round2_items: List of Round2Item objects with additional briefs and checks.
        task_dir: The directory to save the generated code in.
        task_id: A unique identifier for the task.
        attachments: Optional list of attachments.

    Returns:
        True if code generation and saving were successful, False otherwise.
    """
    logger.info(f"[{task_id}] Starting Round 2 code update with {len(round2_items)} modifications.")

    try:
        # For Round 2, look for existing code from previous rounds
        existing_code = ""
        existing_file_path = os.path.join(task_dir, "index.html")
        
        # Also try to find code from Round 1 directories
        import glob
        base_dir = os.path.dirname(task_dir)
        round1_pattern = os.path.join(base_dir, "round1*", "index.html")
        round1_files = glob.glob(round1_pattern)
        
        if os.path.exists(existing_file_path):
            with open(existing_file_path, "r") as f:
                existing_code = f.read()
            logger.info(f"[{task_id}] Found existing code in current task directory.")
        elif round1_files:
            # Use the most recent Round 1 file
            latest_round1 = max(round1_files, key=os.path.getmtime)
            with open(latest_round1, "r") as f:
                existing_code = f.read()
            logger.info(f"[{task_id}] Found existing Round 1 code at: {latest_round1}")
        else:
            logger.warning(f"[{task_id}] No existing code found, generating from scratch.")

        # Prepare attachment information
        attachment_info = ""
        if attachments:
            attachment_info = "\n\nAttachments provided:\n"
            for att in attachments:
                attachment_info += f"- {att.filename} (base64 encoded)\n"
            attachment_info += "You can reference these attachments in your implementation.\n"

        # Prepare Round 2 modifications
        modifications = ""
        for i, item in enumerate(round2_items, 1):
            modifications += f"\nModification {i}:\n"
            modifications += f"Brief: {item.brief}\n"
            modifications += f"Validation checks that must pass: {item.checks}\n"

        # Enhanced prompt for Round 2 updates
        prompt = f"""Update the existing HTML code based on the original brief and the new Round 2 modifications.

ORIGINAL BRIEF: {original_brief}

EXISTING CODE:
```html
{existing_code}
```

ROUND 2 MODIFICATIONS:{modifications}

CRITICAL REQUIREMENTS:
- Update the existing code to implement all Round 2 modifications
- Ensure all JavaScript validation checks will pass
- The file must remain completely static (HTML, CSS, JavaScript only)
- NO backend code, APIs, or server-side functionality  
- NO npm, build processes, or external dependencies
- Must work directly on GitHub Pages
- Include all CSS and JavaScript within the HTML file
- Make it responsive and visually appealing
- Pay special attention to the validation checks - they must pass!
- Only return the complete updated HTML code, no explanations or markdown

{attachment_info}"""

        # Use AI Pipe's OpenAI proxy
        response = requests.post(
            "https://aipipe.org/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.ai_token}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "You are a web developer that creates static websites compatible with GitHub Pages. You only output raw HTML code."},
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=120  # Longer timeout for Round 2 complexity
        )
        
        if response.status_code != 200:
            logger.error(f"[{task_id}] AI Pipe API returned status {response.status_code}: {response.text}")
            return False
            
        response_data = response.json()
        generated_code = response_data["choices"][0]["message"]["content"].strip()
        
        # Clean up the response to get only the code block
        if generated_code.startswith('```html'):
            generated_code = generated_code[7:]
        if generated_code.endswith('```'):
            generated_code = generated_code[:-3]

        # Save the updated code to index.html
        output_path = os.path.join(task_dir, "index.html")
        with open(output_path, "w") as f:
            f.write(generated_code)

        logger.info(f"[{task_id}] Successfully updated Round 2 code and saved to {output_path}")
        return True

    except Exception as e:
        logger.error(f"[{task_id}] Round 2 code update failed: {e}")
        return False

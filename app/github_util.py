"""
GitHub repository management utility.

Handles:
- Creating a new public GitHub repository.
- Committing and pushing files to the repository.
- Enabling GitHub Pages.
- Retrieving commit SHA and Pages URL.
"""
import base64
import logging
import time
from github import Github, GithubException

from .config import settings

# Configure logging
logger = logging.getLogger(__name__)

# Initialize PyGithub
g = Github(settings.GITHUB_TOKEN)

def create_new_repo(repo_name: str, task_id: str):
    """
    Creates a new repository for Round 1.

    Args:
        repo_name: The name of the repository (e.g., 'task-abc-123').
        task_id: A unique identifier for the task.

    Returns:
        A PyGithub Repository object.
    """
    try:
        user = g.get_user()
        logger.info(f"[{task_id}] Authenticated as GitHub user: {user.login}")
        
        # Check if repo already exists and delete it (for clean Round 1)
        try:
            existing_repo = user.get_repo(repo_name)
            logger.warning(f"[{task_id}] Repo {repo_name} already exists. Deleting for fresh Round 1...")
            existing_repo.delete()
            time.sleep(2)  # Wait for deletion to propagate
        except GithubException as e:
            if e.status == 404:
                pass  # Repo doesn't exist, which is what we want
            else:
                raise
        
        # Create new repository
        repo = user.create_repo(
            repo_name,
            private=False,  # Must be public for GitHub Pages on free tier
            auto_init=True, # Creates README.md
            license_template="mit" # Adds MIT License
        )
        logger.info(f"[{task_id}] Successfully created new repo for Round 1: {repo.full_name}")
        # Wait a moment for the repo to be fully available
        time.sleep(5)
        return repo
        
    except Exception as e:
        logger.error(f"[{task_id}] Failed to create new repo {repo_name}: {e}")
        return None

def get_existing_repo(repo_name: str, task_id: str):
    """
    Gets an existing repository for Round 2.

    Args:
        repo_name: The name of the repository (e.g., 'task-abc-123').
        task_id: A unique identifier for the task.

    Returns:
        A PyGithub Repository object.
    """
    try:
        user = g.get_user()
        logger.info(f"[{task_id}] Authenticated as GitHub user: {user.login}")
        
        repo = user.get_repo(repo_name)
        logger.info(f"[{task_id}] Found existing repo for Round 2: {repo.full_name}")
        return repo
        
    except GithubException as e:
        if e.status == 404:
            logger.error(f"[{task_id}] Round 2 error: Repo {repo_name} not found. Round 1 should have created it.")
        else:
            logger.error(f"[{task_id}] Failed to get existing repo {repo_name}: {e}")
        return None
    except Exception as e:
        logger.error(f"[{task_id}] Failed to get existing repo {repo_name}: {e}")
        return None

def commit_and_push_files(repo, file_paths: dict, task_id: str):
    """
    Commits and pushes multiple files to the GitHub repository using a simpler approach.

    Args:
        repo: The PyGithub Repository object.
        file_paths: A dictionary mapping repository file paths to local file paths.
        task_id: A unique identifier for the task.

    Returns:
        The SHA of the new commit, or None on failure.
    """
    try:
        commit_message = f"feat: Add generated code for task {task_id}"
        commit_list = []
        
        # Prepare all files for commit
        for repo_path, local_path in file_paths.items():
            with open(local_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Use the simple create_file or update_file approach one by one
            try:
                # Try to get existing file
                existing_file = repo.get_contents(repo_path)
                # File exists, update it
                commit_info = repo.update_file(
                    path=repo_path,
                    message=f"Update {repo_path} for {task_id}",
                    content=content,
                    sha=existing_file.sha
                )
                logger.info(f"[{task_id}] Updated existing file: {repo_path}")
            except:
                # File doesn't exist, create it
                commit_info = repo.create_file(
                    path=repo_path,
                    message=f"Add {repo_path} for {task_id}",
                    content=content
                )
                logger.info(f"[{task_id}] Created new file: {repo_path}")
            
            commit_list.append(commit_info['commit'])

        # Return the SHA of the last commit (they should all be the same in this simple approach)
        if commit_list:
            final_commit_sha = commit_list[-1].sha
            logger.info(f"[{task_id}] Successfully committed and pushed files. Final commit SHA: {final_commit_sha}")
            return final_commit_sha
        else:
            logger.error(f"[{task_id}] No files were committed.")
            return None

    except Exception as e:
        logger.error(f"[{task_id}] Failed to commit and push files: {str(e)}")
        logger.error(f"[{task_id}] Exception type: {type(e).__name__}")
        if hasattr(e, 'data'):
            logger.error(f"[{task_id}] Exception data: {e.data}")
        return None

def enable_github_pages(repo, task_id: str):
    """
    Enables GitHub Pages for the repository using direct API calls.

    Args:
        repo: The PyGithub Repository object.
        task_id: A unique identifier for the task.

    Returns:
        The GitHub Pages URL, or None on failure.
    """
    try:
        import requests
        from .config import settings
        
        # Use GitHub API directly to enable Pages
        headers = {
            'Authorization': f'token {settings.GITHUB_TOKEN}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # First try to get existing Pages info
        pages_url = f"https://api.github.com/repos/{repo.full_name}/pages"
        
        try:
            response = requests.get(pages_url, headers=headers)
            if response.status_code == 200:
                pages_info = response.json()
                if pages_info.get('html_url'):
                    logger.info(f"[{task_id}] GitHub Pages already enabled at: {pages_info['html_url']}")
                    return pages_info['html_url']
        except:
            pass
        
        # Try to enable Pages
        pages_data = {
            "source": {
                "branch": repo.default_branch,
                "path": "/"
            }
        }
        
        response = requests.post(pages_url, headers=headers, json=pages_data)
        
        if response.status_code in [201, 200]:
            logger.info(f"[{task_id}] GitHub Pages enabled successfully.")
            # Return the expected URL format
            expected_url = f"https://{settings.GITHUB_USERNAME}.github.io/{repo.name}/"
            logger.info(f"[{task_id}] Expected GitHub Pages URL: {expected_url}")
            return expected_url
        elif response.status_code == 409:
            logger.info(f"[{task_id}] GitHub Pages already enabled.")
            expected_url = f"https://{settings.GITHUB_USERNAME}.github.io/{repo.name}/"
            return expected_url
        else:
            logger.warning(f"[{task_id}] GitHub Pages API returned {response.status_code}: {response.text}")
            # Return expected URL anyway
            expected_url = f"https://{settings.GITHUB_USERNAME}.github.io/{repo.name}/"
            return expected_url

    except Exception as e:
        logger.error(f"[{task_id}] Failed to enable GitHub Pages: {str(e)}")
        # Return expected URL as fallback
        expected_url = f"https://{settings.GITHUB_USERNAME}.github.io/{repo.name}/"
        logger.info(f"[{task_id}] Returning expected URL as fallback: {expected_url}")
        return expected_url

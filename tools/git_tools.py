import subprocess
import os
from tools.base import BaseTool

class CreateBranchTool(BaseTool):
    name = "create_branch"
    description = "Creates and checks out a new git branch. Args: repo_path (str), branch_name (str)"

    def execute(self, repo_path: str, branch_name: str) -> str:
        if not os.path.exists(os.path.join(repo_path, ".git")):
            # Fallback for mock/demo mode if directory is not a git repo
            return f"Simulated creation of branch '{branch_name}' (repository not initialized with git)."
            
        try:
            # Check if branch exists, otherwise create it
            subprocess.run(["git", "checkout", "-b", branch_name], cwd=repo_path, check=True, capture_output=True, text=True)
            return f"Successfully created and checked out branch '{branch_name}'"
        except subprocess.CalledProcessError as e:
            # If already exists, checkout
            try:
                subprocess.run(["git", "checkout", branch_name], cwd=repo_path, check=True, capture_output=True, text=True)
                return f"Switched to existing branch '{branch_name}'"
            except Exception as ex:
                return f"Failed to checkout branch: {e.stderr} (Fallback error: {str(ex)})"

class GetDiffTool(BaseTool):
    name = "get_diff"
    description = "Gets the current git diff of changes in the repository. Args: repo_path (str)"

    def execute(self, repo_path: str) -> str:
        if not os.path.exists(os.path.join(repo_path, ".git")):
            # Return custom/simulated patch if we edited files manually in mock mode
            return "No git repository found. (Use file modification history to view diffs)"
            
        try:
            result = subprocess.run(["git", "diff"], cwd=repo_path, capture_output=True, text=True)
            if not result.stdout.strip():
                return "No local modifications found in the git index."
            return result.stdout
        except Exception as e:
            return f"Error executing git diff: {str(e)}"

import os
import re
from typing import List, Dict, Any
from tools.base import BaseTool

class ListFilesTool(BaseTool):
    name = "list_files"
    description = "Recursively lists files in the repository. Args: repo_path (str)"

    def execute(self, repo_path: str) -> str:
        if not os.path.exists(repo_path):
            return f"Repo path {repo_path} does not exist"
        
        file_list = []
        for root, dirs, files in os.walk(repo_path):
            # Ignore common cache / build directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('vendor', 'node_modules', 'bin')]
            for file in files:
                if file.endswith('.go') or file.endswith('.md') or file == 'go.mod':
                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                    file_list.append(rel_path)
        
        if not file_list:
            return "No matching source/documentation files found."
        return "\n".join(file_list[:200]) # Cap output at 200 files for agent context safety

class ReadFileTool(BaseTool):
    name = "read_file"
    description = "Reads content of a file in the repository. Args: repo_path (str), file_path (str)"

    def execute(self, repo_path: str, file_path: str) -> str:
        full_path = os.path.join(repo_path, file_path)
        if not os.path.exists(full_path):
            return f"File {file_path} not found at {full_path}"
            
        try:
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            # Prefix lines with line numbers for coder tool reference
            lines = content.splitlines()
            numbered_lines = [f"{i+1}: {line}" for i, line in enumerate(lines)]
            return "\n".join(numbered_lines[:1500]) # Cap at 1500 lines
        except Exception as e:
            return f"Error reading file: {str(e)}"

class SearchTextTool(BaseTool):
    name = "search_text"
    description = "Searches for a text pattern or regular expression across source files. Args: repo_path (str), query (str)"

    def execute(self, repo_path: str, query: str) -> str:
        if not os.path.exists(repo_path):
            return f"Repo path {repo_path} does not exist"
            
        results = []
        try:
            pattern = re.compile(query, re.IGNORECASE)
        except Exception as e:
            return f"Invalid regex pattern: {str(e)}"
            
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('vendor', 'node_modules', 'bin')]
            for file in files:
                if file.endswith('.go') or file.endswith('.md') or file == 'go.mod':
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, repo_path)
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                            for idx, line in enumerate(f, 1):
                                if pattern.search(line):
                                    results.append(f"{rel_path}:{idx}: {line.strip()}")
                                    if len(results) >= 100: # Limit results size
                                        return "\n".join(results) + "\n... (more results truncated)"
                    except Exception:
                        pass
                        
        if not results:
            return f"No matches found for query '{query}'."
        return "\n".join(results)

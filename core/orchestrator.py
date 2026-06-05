import os
import json
import time
from typing import Dict, Any, List, Callable, Optional

from core.llm import LLMClient
from tools.base import ToolRegistry
from tools.repo_tools import ListFilesTool, ReadFileTool, SearchTextTool
from tools.git_tools import CreateBranchTool, GetDiffTool
from tools.val_tools import RunTestsTool, BuildProjectTool, LintProjectTool

from agents.planner import PlannerAgent
from agents.explorer import ExplorerAgent
from agents.coder import CoderAgent
from agents.tester import TesterAgent
from agents.reviewer import ReviewerAgent
from agents.pr_generator import PRGeneratorAgent

class IssueSolverOrchestrator:
    def __init__(self, repo_path: str, issue_title: str, issue_desc: str, provider: str = "mock", model: Optional[str] = None, api_key: Optional[str] = None):
        self.state = {
            "repo_path": os.path.abspath(repo_path),
            "issue_title": issue_title,
            "issue_desc": issue_desc,
            "provider": provider,
            "model": model,
            "history": [],
            "status": "idle", # idle, running, completed, failed
            "current_agent": None,
            "planner_output": "",
            "explorer_output": "",
            "coder_output": "",
            "tester_output": "",
            "reviewer_output": "",
            "pr_output": "",
            "logs": []
        }
        
        self.llm_client = LLMClient(provider=provider, model=model, api_key=api_key)
        self.listeners: List[Callable[[str, str, str], None]] = []
        self._init_tools()

    def _init_tools(self):
        self.registry = ToolRegistry()
        self.registry.register(ListFilesTool())
        self.registry.register(ReadFileTool())
        self.registry.register(SearchTextTool())
        self.registry.register(CreateBranchTool())
        self.registry.register(GetDiffTool())
        self.registry.register(RunTestsTool())
        self.registry.register(BuildProjectTool())
        self.registry.register(LintProjectTool())
        self.tools = list(self.registry.get_all_tools().values())

    def register_listener(self, callback: Callable[[str, str, str], None]):
        self.listeners.append(callback)

    def log(self, agent_name: str, event_type: str, message: str):
        timestamp = time.strftime("%H:%M:%S")
        log_entry = {
            "timestamp": timestamp,
            "agent": agent_name,
            "type": event_type,
            "message": message
        }
        self.state["logs"].append(log_entry)
        for listener in self.listeners:
            try:
                listener(agent_name, event_type, message)
            except Exception:
                pass

    def run(self) -> Dict[str, Any]:
        self.state["status"] = "running"
        self.log("System", "status_change", f"Starting Go Issue Solver for issue: {self.state['issue_title']}")
        
        try:
            # 1. Run Planner Module
            self.state["current_agent"] = "Planner Module"
            self.log("Planner Module", "start", "Analyzing issue and creating implementation plan...")
            planner = PlannerAgent(self.llm_client, self.tools)
            user_input = f"Issue Title: {self.state['issue_title']}\nIssue Description:\n{self.state['issue_desc']}\nRepo path: {self.state['repo_path']}"
            planner_res = planner.chat(user_input, callback=self.log)
            self.state["planner_output"] = planner_res
            self.log("Planner Module", "complete", "Implementation plan created.")

            # 2. Run Explorer Module
            self.state["current_agent"] = "Explorer Module"
            self.log("Explorer Module", "start", "Exploring repository to identify relevant code segments and root causes...")
            explorer = ExplorerAgent(self.llm_client, self.tools)
            explorer_input = f"Based on the plan:\n{planner_res}\nFind and analyze relevant files in {self.state['repo_path']}."
            explorer_res = explorer.chat(explorer_input, callback=self.log)
            self.state["explorer_output"] = explorer_res
            self.log("Explorer Module", "complete", "Repository investigation completed.")

            # 3. Run Coder Module
            self.state["current_agent"] = "Coder Module"
            self.log("Coder Module", "start", "Modifying source files to implement the resolution...")
            coder = CoderAgent(self.llm_client, self.tools)
            coder_input = f"Based on findings:\n{explorer_res}\nApply code modifications to solve the issue."
            coder_res = coder.chat(coder_input, callback=self.log)
            self.state["coder_output"] = coder_res
            self.log("Coder Module", "complete", "Source files modified.")

            # 4. Run Tester Module
            self.state["current_agent"] = "Tester Module"
            self.log("Tester Module", "start", "Locating tests and executing verification checks...")
            tester = TesterAgent(self.llm_client, self.tools)
            tester_input = f"Locate existing tests or add new tests for the changes:\n{coder_res}\nRun the validations and tests."
            tester_res = tester.chat(tester_input, callback=self.log)
            self.state["tester_output"] = tester_res
            self.log("Tester Module", "complete", "Validation testing complete.")

            # 5. Run Reviewer Module
            self.state["current_agent"] = "Reviewer Module"
            self.log("Reviewer Module", "start", "Reviewing changes and verification logs...")
            reviewer = ReviewerAgent(self.llm_client, self.tools)
            reviewer_input = f"Review the following changes:\n{coder_res}\nTest output:\n{tester_res}"
            reviewer_res = reviewer.chat(reviewer_input, callback=self.log)
            self.state["reviewer_output"] = reviewer_res
            self.log("Reviewer Module", "complete", "Code review completed.")

            # 6. Run PR Generator Module
            self.state["current_agent"] = "PR Gen Module"
            self.log("PR Gen Module", "start", "Compiling Pull Request details...")
            pr_gen = PRGeneratorAgent(self.llm_client, self.tools)
            pr_input = f"Generate PR summary based on:\nPlan: {planner_res}\nChanges: {coder_res}\nReview: {reviewer_res}"
            pr_res = pr_gen.chat(pr_input, callback=self.log)
            self.state["pr_output"] = pr_res
            self.log("PR Gen Module", "complete", "Pull Request summary generated.")

            self.state["status"] = "completed"
            self.state["current_agent"] = None
            self.log("System", "status_change", "Workflow engine successfully completed all resolution phases.")

            
        except Exception as e:
            self.state["status"] = "failed"
            self.log("System", "error", f"Solver execution failed: {str(e)}")
            
        return self.state

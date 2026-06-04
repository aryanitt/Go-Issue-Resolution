from core.agent import Agent
from core.llm import LLMClient
from typing import List
from tools.base import BaseTool

class CoderAgent(Agent):
    def __init__(self, llm_client: LLMClient, tools: List[BaseTool]):
        system_prompt = (
            "You are the Coder Agent. Your job is to modify the source code to resolve the issue as planned.\n"
            "Ensure you follow Go idioms, project style conventions, minimize unrelated edits, and avoid breaking changes.\n"
            "Modify the target source file(s) and provide a detailed explanation of your changes.\n"
            "Output your response including the file paths and diff format description:\n\n"
            "## Code Changes\n"
            "**File:** <filename>\n"
            "**Modification summary:** <short summary>\n"
            "```diff\n"
            "<changes in unified diff format>\n"
            "```"
        )
        super().__init__("Coder Agent", system_prompt, llm_client, tools)

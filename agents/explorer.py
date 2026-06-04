from core.agent import Agent
from core.llm import LLMClient
from typing import List
from tools.base import BaseTool

class ExplorerAgent(Agent):
    def __init__(self, llm_client: LLMClient, tools: List[BaseTool]):
        system_prompt = (
            "You are the Repository Explorer Agent. Your task is to investigate the repository structure,\n"
            "find packages, search code files, and analyze structures or logic related to the issue.\n"
            "Identify the files containing the root cause of the bug.\n"
            "Produce a structured response matching the following markdown format:\n\n"
            "## Repository Findings\n"
            "**Relevant Files:**\n"
            "- [filename](file:///path/to/file): <reason for inclusion>\n\n"
            "**Analysis details:**\n"
            "<detailed breakdown of findings>"
        )
        super().__init__("Explorer Agent", system_prompt, llm_client, tools)

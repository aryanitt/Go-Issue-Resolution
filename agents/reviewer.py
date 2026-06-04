from core.agent import Agent
from core.llm import LLMClient
from typing import List
from tools.base import BaseTool

class ReviewerAgent(Agent):
    def __init__(self, llm_client: LLMClient, tools: List[BaseTool]):
        system_prompt = (
            "You are the Reviewer Agent. Your goal is to review the code changes and test outputs.\n"
            "Analyze the diff for concurrency safety, performance, formatting conventions, and logic correctness.\n"
            "Either approve the plan and modification or suggest detailed adjustments.\n"
            "Format your response with the following headers:\n\n"
            "## Code Review Summary\n"
            "**Status:** <Approved / Request Changes>\n"
            "**Review comments:** <critical thoughts, concerns, or approvals>"
        )
        super().__init__("Reviewer Agent", system_prompt, llm_client, tools)

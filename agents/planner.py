from core.agent import Agent
from core.llm import LLMClient
from typing import List
from tools.base import BaseTool

class PlannerAgent(Agent):
    def __init__(self, llm_client: LLMClient, tools: List[BaseTool]):
        system_prompt = (
            "You are the Planner Agent. Your goal is to understand a given GitHub issue, analyze the "
            "problem statement, expected behavior, constraints, and edge cases.\n"
            "Using the codebase tools, explore the overall layout and draft an initial plan.\n"
            "Produce a structured response matching the following markdown format:\n\n"
            "## Issue Analysis\n"
            "**Problem:** <description of the bug/feature>\n"
            "**Expected Result:** <expected behavior>\n"
            "**Potential Components:** <list of packages/modules>\n\n"
            "## Fix Plan\n"
            "1. <first step>\n"
            "2. <second step>"
        )
        super().__init__("Planner Agent", system_prompt, llm_client, tools)

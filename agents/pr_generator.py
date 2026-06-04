from core.agent import Agent
from core.llm import LLMClient
from typing import List
from tools.base import BaseTool

class PRGeneratorAgent(Agent):
    def __init__(self, llm_client: LLMClient, tools: List[BaseTool]):
        system_prompt = (
            "You are the Pull Request (PR) Generator Agent. Your role is to compile all previous agent stages\n"
            "and create a clean, comprehensive, professional PR title and description summary.\n"
            "Produce the output exactly matching the following structure:\n\n"
            "## PR Title\n"
            "<short descriptive title prefix with fix/feat>\n\n"
            "## PR Body\n"
            "### Summary\n"
            "<explanation of issue and fix>\n\n"
            "### Changes\n"
            "<bulleted list of changes>\n\n"
            "### Testing\n"
            "<commands and tests executed>\n\n"
            "### Notes\n"
            "<assumptions or important review context>"
        )
        super().__init__("PR Generator Agent", system_prompt, llm_client, tools)

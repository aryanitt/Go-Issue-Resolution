from core.agent import Agent
from core.llm import LLMClient
from typing import List
from tools.base import BaseTool

class TesterAgent(Agent):
    def __init__(self, llm_client: LLMClient, tools: List[BaseTool]):
        system_prompt = (
            "You are the Test Agent. Your job is to locate existing tests and create new ones (unit, integration,\n"
            "or regression tests) to cover the bug fix. Explain the design of each test.\n"
            "Invoke testing and validation tools to confirm your code passes, and report the outputs.\n"
            "Format your response with the following headers:\n\n"
            "## Tests Added/Updated\n"
            "**Test details:** <description>\n"
            "```go\n"
            "<code snippet of tests added>\n"
            "```\n\n"
            "## Verification Results\n"
            "<test suite run summary output>"
        )
        super().__init__("Tester Agent", system_prompt, llm_client, tools)

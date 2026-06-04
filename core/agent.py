import re
import json
from typing import List, Dict, Any, Optional
from core.llm import LLMClient
from tools.base import BaseTool

class Agent:
    def __init__(self, name: str, system_prompt: str, llm_client: LLMClient, tools: Optional[List[BaseTool]] = None):
        self.name = name
        self.system_prompt = system_prompt
        self.llm_client = llm_client
        self.tools = tools or []
        self.tool_map = {tool.name: tool for tool in self.tools}
        self.history: List[Dict[str, str]] = []

    def get_system_instruction(self) -> str:
        instructions = [self.system_prompt]
        if self.tools:
            instructions.append("\nAvailable Tools:")
            for tool in self.tools:
                instructions.append(f"- Name: {tool.name}\n  Description: {tool.description}")
            instructions.append(
                "\nTo invoke a tool, write an XML tool call in your response exactly as follows:\n"
                "<tool_call name=\"tool_name\" arg1=\"value1\" arg2=\"value2\" />\n"
                "After the tool executes, you will receive a <tool_response> containing its output. You can run multiple tools sequentially."
            )
        return "\n".join(instructions)

    def chat(self, user_message: str, callback: Optional[Any] = None) -> str:
        # Add user message to history
        self.history.append({"role": "user", "content": user_message})
        
        # Max execution steps per chat loop (to avoid infinite loops)
        max_steps = 5
        step = 0
        
        while step < max_steps:
            step += 1
            # Compile conversation context
            full_prompt = ""
            for msg in self.history:
                role_label = "User" if msg["role"] == "user" else "Assistant"
                full_prompt += f"{role_label}: {msg['content']}\n\n"
            
            # Request response from LLM
            response_text = self.llm_client.generate(
                system_prompt=self.get_system_instruction(),
                prompt=full_prompt
            )
            
            # Broadcast to web socket / UI callback if registered
            if callback:
                callback(self.name, "thinking", response_text)

            self.history.append({"role": "assistant", "content": response_text})

            # Check if LLM requested tool execution
            tool_call_match = re.search(r'<tool_call\s+name="([^"]+)"([^>]*)/?>', response_text)
            if not tool_call_match:
                # No tool called, return final response
                return response_text
                
            tool_name = tool_call_match.group(1)
            raw_args = tool_call_match.group(2)
            
            # Parse arguments
            args = {}
            arg_matches = re.finditer(r'([a-zA-Z0-9_]+)="([^"]*)"', raw_args)
            for m in arg_matches:
                args[m.group(1)] = m.group(2)
                
            # Execute tool
            if callback:
                callback(self.name, "tool_execution", f"Calling tool {tool_name} with args: {args}")
                
            if tool_name in self.tool_map:
                tool_output = self.tool_map[tool_name].run(**args)
            else:
                tool_output = f"Error: Tool '{tool_name}' is not registered."
                
            tool_response_msg = f"<tool_response>\n{tool_output}\n</tool_response>"
            
            if callback:
                callback(self.name, "tool_response", tool_response_msg)
                
            # Feed tool response back as a new user message
            self.history.append({"role": "user", "content": tool_response_msg})
            
        return "Error: Maximum tool execution loops exceeded."

from typing import Dict, Any, Type, Callable
from pydantic import BaseModel, Field

class BaseTool:
    name: str = Field(..., description="Unique name of the tool")
    description: str = Field(..., description="Short explanation of what the tool does")
    
    def run(self, **kwargs) -> str:
        try:
            return self.execute(**kwargs)
        except Exception as e:
            return f"Error executing tool {self.name}: {str(e)}"
            
    def execute(self, **kwargs) -> str:
        raise NotImplementedError("Subclasses must implement execute")

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        
    def register(self, tool: BaseTool):
        self._tools[tool.name] = tool
        
    def get_tool(self, name: str) -> BaseTool:
        return self._tools.get(name)
        
    def get_all_tools(self) -> Dict[str, BaseTool]:
        return self._tools
        
    def get_schemas(self) -> str:
        schemas = []
        for name, tool in self._tools.items():
            schemas.append(f"Tool: {name}\nDescription: {tool.description}\n")
        return "\n".join(schemas)

"""
MCP Client Adapter for tool discovery and execution.
Integrates Model Context Protocol tools (filesystem, search, pptx rendering) with LangGraph agents.
"""

from typing import Dict, Any, Callable, List, Optional
from pydantic import BaseModel

class MCPTool(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any]

class MCPClientRegistry:
    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}

    def register_tool(self, name: str, description: str, input_schema: Dict[str, Any], handler: Callable):
        self._tools[name] = {
            "metadata": MCPTool(name=name, description=description, input_schema=input_schema),
            "handler": handler
        }

    def list_tools(self) -> List[MCPTool]:
        return [tool["metadata"] for tool in self._tools.values()]

    def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Any:
        if name not in self._tools:
            raise ValueError(f"MCP Tool '{name}' is not registered.")
        return self._tools[name]["handler"](**arguments)

mcp_registry = MCPClientRegistry()

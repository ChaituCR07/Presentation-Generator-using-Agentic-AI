"""
MCP Server implementation exposing tools for PPTX generation, RAG retrieval, web search, and filesystem access.
"""

from pathlib import Path
from typing import Dict, Any
from tools.mcp_client import mcp_registry
from tools.search_tools import web_search_tool
from rag.vectorstore import vector_store

def initialize_mcp_server():
    # 1. Register Web Search Tool
    mcp_registry.register_tool(
        name="web_search",
        description="Search the web for supplementary domain knowledge and fact checking.",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query keywords"}
            },
            "required": ["query"]
        },
        handler=lambda query: web_search_tool.search(query)
    )

    # 2. Register RAG Vector Search Tool
    mcp_registry.register_tool(
        name="rag_retrieve",
        description="Retrieve relevant text chunks from uploaded document vector store.",
        input_schema={
            "type": "object",
            "properties": {
                "document_id": {"type": "string"},
                "query": {"type": "string"},
                "top_k": {"type": "integer", "default": 4}
            },
            "required": ["document_id", "query"]
        },
        handler=lambda document_id, query, top_k=4: vector_store.retrieve_relevant_chunks(document_id, query, top_k)
    )

    # 3. Register Filesystem Read Tool
    mcp_registry.register_tool(
        name="read_file",
        description="Read file contents from local storage.",
        input_schema={
            "type": "object",
            "properties": {
                "filepath": {"type": "string"}
            },
            "required": ["filepath"]
        },
        handler=lambda filepath: Path(filepath).read_text(encoding="utf-8") if Path(filepath).exists() else ""
    )

initialize_mcp_server()

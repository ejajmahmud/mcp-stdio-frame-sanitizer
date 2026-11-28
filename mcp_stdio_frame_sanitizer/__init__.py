"""Hardens local stdio MCP transports against framing injection and env leaks."""
from .core import McpStdioError, McpStdioSanitizer, sanitize_child_env
__version__ = "0.1.0"

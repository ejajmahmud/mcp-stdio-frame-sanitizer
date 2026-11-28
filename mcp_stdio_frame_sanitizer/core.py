"""Sanitizes MCP stdio JSON-RPC newline frames and subprocess environments."""
import json
from typing import Any, Dict, List, Optional


_SECRET_ENV_SUBSTRINGS = ("SECRET", "TOKEN", "PASSWORD", "API_KEY", "PRIVATE_KEY", "CREDENTIALS")


class McpStdioError(ValueError):
    """Raised on oversized or malformed MCP stdio frames."""


def sanitize_child_env(env: Dict[str, str], allow_vars: Optional[List[str]] = None) -> Dict[str, str]:
    allow = set(allow_vars or [])
    clean: Dict[str, str] = {}
    for k, v in env.items():
        ku = k.upper()
        if k not in allow and any(sub in ku for sub in _SECRET_ENV_SUBSTRINGS):
            continue
        clean[k] = v
    return clean


class McpStdioSanitizer:
    """Validates newline-delimited JSON-RPC 2.0 MCP frames and quarantines stdout noise."""

    def __init__(self, max_frame_bytes: int = 1_048_576):
        self.max_frame_bytes = max_frame_bytes
        self.quarantined_logs: List[str] = []

    def encode_frame(self, message: Dict[str, Any]) -> str:
        raw = json.dumps(message, separators=(",", ":"), ensure_ascii=False)
        if "\n" in raw or "\r" in raw:
            raise McpStdioError("Serialized JSON-RPC frame contains raw newline")
        if len(raw.encode("utf-8")) > self.max_frame_bytes:
            raise McpStdioError("Outbound frame exceeds max_frame_bytes")
        return raw + "\n"

    def process_line(self, line: str) -> Optional[Dict[str, Any]]:
        if len(line.encode("utf-8", errors="replace")) > self.max_frame_bytes:
            raise McpStdioError("Inbound stdio line exceeds max_frame_bytes")
        if "\x00" in line:
            raise McpStdioError("Null byte detected in stdio stream")
        stripped = line.strip()
        if not stripped:
            return None
        if not stripped.startswith("{"):
            self.quarantined_logs.append(stripped)
            return None
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError:
            self.quarantined_logs.append(stripped)
            return None
        if not isinstance(obj, dict) or obj.get("jsonrpc") != "2.0":
            self.quarantined_logs.append(stripped)
            return None
        return obj

"""CLI for MCP Stdio Frame Sanitizer."""
import argparse
import json
from .core import McpStdioSanitizer


def main():
    parser = argparse.ArgumentParser(description="Sanitize MCP stdio JSON-RPC lines")
    parser.add_argument("--line", default='{"jsonrpc":"2.0","id":1,"method":"tools/list"}')
    args = parser.parse_args()

    s = McpStdioSanitizer()
    parsed = s.process_line(args.line)
    print(json.dumps({"parsed": parsed, "quarantined": s.quarantined_logs}, indent=2))


if __name__ == "__main__":
    main()

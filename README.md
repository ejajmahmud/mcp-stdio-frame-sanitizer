# MCP Stdio Frame Sanitizer ⚡

<p align="center">
  <img src="assets/architecture.svg" alt="MCP Stdio Frame Sanitizer Architecture" width="100%">
</p>

<p align="center">
  <a href="https://github.com/ejajmahmud/mcp-stdio-frame-sanitizer/releases"><img src="https://img.shields.io/github/v/release/ejajmahmud/mcp-stdio-frame-sanitizer?color=blue&label=version" alt="GitHub release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9+-3776AB.svg?style=flat&logo=python&logoColor=white" alt="Python 3.9+"></a>
  <a href="https://github.com/ejajmahmud/mcp-stdio-frame-sanitizer/actions"><img src="https://img.shields.io/badge/tests-passing-brightgreen.svg" alt="Tests"></a>
</p>

**MCP Stdio Frame Sanitizer** is a production-ready developer tool and connector: Hardens local stdio MCP transports against newline JSON injection, oversized DoS frames, non-JSON stderr noise, and env secret leaks.

---

## 🚀 Problem Statement

Local stdio MCP servers that log banners to stdout or emit unframed newlines corrupt JSON-RPC streams and risk injected fake JSON-RPC responses.

---

## ⚡ Architecture Flow

```mermaid
graph LR
    Pipe[Child Stdout Line] --> Cap[Byte Size & Null Guard]
    Cap --> Parse{Valid JSON-RPC 2.0?}
    Parse -->|No| Stderr[Route to Diagnostic Log]
    Parse -->|Yes| Safe[Emit Clean MCP Frame]
```

---

## 📊 Performance Benchmarks

| Metric | Raw json.loads(line) | Unbounded Readline | MCP Stdio Frame Sanitizer | Gain |
|---|---|---|---|---|
| Stream Desync on Log Line | Crashes client | Crashes client | Routed to log ring | **Zero transport crashes** |
| Memory DoS Exposure | Unbounded line | Unbounded line | Hard byte cap | **OOM immune** |

---

## 🛠️ Installation & Quickstart

```bash
pip install mcp_stdio_frame_sanitizer
```

### Python API

```python
from mcp_stdio_frame_sanitizer import McpStdioSanitizer, sanitize_child_env

san = McpStdioSanitizer(max_frame_bytes=65536)
print(san.process_line('Server starting...'))
print(san.process_line('{"jsonrpc":"2.0","id":1,"result":{"ok":true}}'))
print(sanitize_child_env({"PATH": "/usr/bin", "OPENAI_API_KEY": "sk-123"}))
```

### CLI Usage

```bash
mcp-stdio-frame-sanitizer --help
```

---

## 📄 License

MIT License © 2026 Ejaj Mahmud

import unittest
from mcp_stdio_frame_sanitizer import McpStdioError, McpStdioSanitizer, sanitize_child_env


class TestMcpStdioFrameSanitizer(unittest.TestCase):
    def test_quarantines_noise_and_parses_valid_jsonrpc(self):
        s = McpStdioSanitizer(max_frame_bytes=1024)
        self.assertIsNone(s.process_line("[DEBUG] Booting MCP server"))
        self.assertEqual(len(s.quarantined_logs), 1)
        frame = s.process_line('{"jsonrpc":"2.0","id":1,"result":{}}')
        self.assertEqual(frame["id"], 1)
        self.assertTrue(s.encode_frame(frame).endswith("\n"))

    def test_blocks_oversized_and_strips_secret_env(self):
        s = McpStdioSanitizer(max_frame_bytes=64)
        with self.assertRaises(McpStdioError):
            s.process_line("{" + "a" * 100 + "}")
        env = sanitize_child_env({"PATH": "/bin", "GITHUB_TOKEN": "ghp_123", "MY_API_KEY": "abc"}, allow_vars=["MY_API_KEY"])
        self.assertIn("PATH", env)
        self.assertIn("MY_API_KEY", env)
        self.assertNotIn("GITHUB_TOKEN", env)


if __name__ == "__main__":
    unittest.main()

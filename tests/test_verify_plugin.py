"""Automated verification tests for imes-erp-plugin install & verify scripts."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
VERIFY_SCRIPT = REPO_ROOT / "scripts" / "verify_plugin.py"
INSTALL_SCRIPT = REPO_ROOT / "scripts" / "install.sh"

MCP_TOOLS_MOCK = [
    {"name": "search_doctypes"},
    {"name": "search_reports"},
    {"name": "find_fields"},
    {"name": "find_error_source"},
    {"name": "get_doctype_context"},
    {"name": "get_relations"},
    {"name": "find_join_path"},
    {"name": "plan_list_query"},
    {"name": "get_form_contract"},
    {"name": "get_validation_rules"},
    {"name": "get_doc_interactions"},
    {"name": "get_client_rules"},
    {"name": "get_doctype_apis"},
    {"name": "get_code_snippet"},
    {"name": "get_hook_chain"},
    {"name": "get_workflow_packet"},
    {"name": "wiki_feedback"},
]


class _MockMcpState:
    def __init__(self) -> None:
        self.expected_token = "imes_kp_test_token_1234567890"
        self.mode = "ok"  # ok | empty_snapshot | inactive | revoked | quota
        self.calls: list[str] = []


def _make_handler(state: _MockMcpState):
    class MockMcpHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:
            return

        def _send_json(self, code: int, payload: dict, extra_headers: dict | None = None) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra_headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def _check_auth(self) -> bool:
            auth = self.headers.get("Authorization", "")
            if auth != f"Bearer {state.expected_token}":
                self._send_json(401, {"detail": "Invalid API Key"})
                return False
            if state.mode == "inactive":
                self._send_json(
                    403,
                    {"detail": {"code": "MCP_KEY_INACTIVE", "message": "API Key đang tạm dừng (Inactive)"}},
                )
                return False
            if state.mode == "revoked":
                self._send_json(
                    403,
                    {"detail": {"code": "MCP_KEY_REVOKED", "message": "API Key đã bị thu hồi vĩnh viễn (Revoked)"}},
                )
                return False
            return True

        def do_GET(self) -> None:
            if not self._check_auth():
                return
            self._send_json(405, {"detail": "Method Not Allowed"})

        def do_POST(self) -> None:
            if not self._check_auth():
                return
            if state.mode == "quota":
                self._send_json(429, {"detail": {"message": "Vượt giới hạn quota MCP"}})
                return
            length = int(self.headers.get("Content-Length", "0"))
            req = json.loads(self.rfile.read(length).decode("utf-8"))
            method = req.get("method")
            req_id = req.get("id")
            state.calls.append(str(method))

            if method == "initialize":
                self._send_json(
                    200,
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {"tools": {"listChanged": False}},
                            "serverInfo": {"name": "imes-knowledge-plugin", "version": "1.0.0"},
                        },
                    },
                    extra_headers={"Mcp-Session-Id": "mock-session-1"},
                )
                return

            if method == "tools/list":
                self._send_json(
                    200,
                    {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS_MOCK}},
                )
                return

            if method == "ping":
                self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": {}})
                return

            if method == "tools/call":
                params = req.get("params") or {}
                tool_name = params.get("name")
                if tool_name == "search_doctypes":
                    if state.mode == "empty_snapshot":
                        payload = {
                            "found": False,
                            "snapshotCode": None,
                            "message": "No active Knowledge Plugin snapshot published yet for this tenant.",
                        }
                    else:
                        payload = {
                            "matches": [{"name": "Purchase Order", "match": "partial", "module": "Buying"}],
                            "total": 1,
                        }
                    self._send_json(
                        200,
                        {
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "result": {
                                "content": [{"type": "text", "text": json.dumps(payload)}],
                                "structuredContent": payload,
                                "isError": False,
                            },
                        },
                    )
                    return

            self._send_json(
                200,
                {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}},
            )

    return MockMcpHandler


class VerifyPluginTests(unittest.TestCase):
    def setUp(self) -> None:
        self.state = _MockMcpState()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(self.state))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.mcp_url = f"http://127.0.0.1:{self.port}/mcp"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_static_repo_validation_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(VERIFY_SCRIPT), "--plugin-dir", str(REPO_ROOT), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"])
        self.assertEqual(len(data["skills"]), 13)
        self.assertEqual(data["agents"], ["imes-create", "imes-editor", "imes-query", "imes-validator"])

    def _verify_modified_copy(self, relative_path: str, old: str, new: str) -> str:
        with tempfile.TemporaryDirectory() as tmpdir:
            copy = Path(tmpdir) / "imes-erp-plugin"
            shutil.copytree(REPO_ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            target = copy / relative_path
            text = target.read_text(encoding="utf-8")
            self.assertIn(old, text)
            target.write_text(text.replace(old, new, 1), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(VERIFY_SCRIPT), "--plugin-dir", str(copy)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, proc.stdout)
            return proc.stderr

    def test_read_only_agent_with_click_tool_is_rejected(self) -> None:
        for agent in ("imes-query", "imes-validator"):
            errors = self._verify_modified_copy(
                f"agents/{agent}.md", "tools: Read,", "tools: Read, mcp__Claude_Browser__computer,"
            )
            self.assertIn("mcp__Claude_Browser__computer", errors)

    def test_agent_missing_a_knowledge_tool_name_is_rejected(self) -> None:
        for wildcard in ("mcp__plugin_imes-erp-plugin_imes-knowledge__*", "mcp__imes-knowledge__*"):
            errors = self._verify_modified_copy("agents/imes-create.md", f"{wildcard}, ", "")
            self.assertIn(wildcard, errors)

    def test_read_only_agent_with_another_mcp_server_is_rejected(self) -> None:
        errors = self._verify_modified_copy("agents/imes-query.md", "tools: Read,", "tools: Read, mcp__other__*,")
        self.assertIn("mcp__other__*", errors)

    def test_agent_with_pinned_model_version_is_rejected(self) -> None:
        errors = self._verify_modified_copy("agents/imes-query.md", "model: sonnet", "model: claude-sonnet-9-9")
        self.assertIn("model", errors)

    def test_agent_with_memory_skill_is_rejected(self) -> None:
        errors = self._verify_modified_copy(
            "agents/imes-validator.md", "skills:\n", "skills:\n  - imes-memory\n"
        )
        self.assertIn("imes-memory", errors)

    def test_key_in_claude_mcp_json_is_rejected(self) -> None:
        errors = self._verify_modified_copy(
            ".mcp.json", '"type": "http",', '"type": "http", "headers": {"Authorization": "Bearer x"},'
        )
        self.assertIn(".mcp.json", errors)
        errors = self._verify_modified_copy(".mcp.json", "/mcp", "/mcp?key=x")
        self.assertIn(".mcp.json", errors)

    def test_placeholder_url_in_claude_mcp_json_is_rejected(self) -> None:
        url = json.loads((REPO_ROOT / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["imes-knowledge"]["url"]
        errors = self._verify_modified_copy(".mcp.json", url, "https://imes-knowledge.invalid/mcp")
        self.assertIn("địa chỉ mẫu", errors)

    def test_install_end_to_end_with_mock_mcp(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "imes-erp-plugin"
            proc = subprocess.run(
                [
                    "bash",
                    str(INSTALL_SCRIPT),
                    "--api-key",
                    self.state.expected_token,
                    "--mcp-url",
                    self.mcp_url,
                    "--erp-url",
                    "https://erp.example.com/",
                    "--target-dir",
                    str(target),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn(self.state.expected_token, proc.stdout)
            self.assertNotIn(self.state.expected_token, proc.stderr)

            mcp_cfg = target / "mcp_config.json"
            self.assertTrue(mcp_cfg.is_file())
            mode = stat.S_IMODE(os.stat(mcp_cfg).st_mode)
            self.assertEqual(mode, 0o600)
            cfg_data = json.loads(mcp_cfg.read_text(encoding="utf-8"))
            self.assertEqual(
                list(cfg_data["mcpServers"].keys()),
                ["imes-knowledge"],
            )
            self.assertEqual(
                cfg_data["mcpServers"]["imes-knowledge"]["serverUrl"],
                self.mcp_url,
            )

            erp_cfg = target / "erp_settings.json"
            self.assertTrue(erp_cfg.is_file())
            self.assertEqual(
                json.loads(erp_cfg.read_text(encoding="utf-8")),
                {"erpBaseUrl": "https://erp.example.com"},
            )
            self.assertIn("initialize", self.state.calls)
            self.assertIn("tools/list", self.state.calls)
            self.assertIn("ping", self.state.calls)
            self.assertIn("tools/call", self.state.calls)

            # Re-running install.sh from inside target dir (same-dir edge case)
            proc_same = subprocess.run(
                [
                    "bash",
                    str(target / "scripts" / "install.sh"),
                    "--api-key",
                    self.state.expected_token,
                    "--mcp-url",
                    self.mcp_url,
                    "--target-dir",
                    str(target),
                ],
                cwd=str(target),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_same.returncode, 0, proc_same.stdout + proc_same.stderr)

    def test_failure_modes_and_empty_snapshot_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir) / "imes-erp-plugin"
            # Prepare installed plugin once skipping verify
            subprocess.run(
                [
                    "bash",
                    str(INSTALL_SCRIPT),
                    "--api-key",
                    self.state.expected_token,
                    "--mcp-url",
                    self.mcp_url,
                    "--target-dir",
                    str(target),
                    "--skip-verify",
                ],
                check=True,
                capture_output=True,
            )

            # 1. Empty snapshot -> ok=True with warning
            self.state.mode = "empty_snapshot"
            res = subprocess.run(
                [
                    sys.executable,
                    str(target / "scripts" / "verify_plugin.py"),
                    "--plugin-dir",
                    str(target),
                    "--check-mcp",
                    "--smoke-call",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["mcp"]["smokeCall"]["status"], "empty_snapshot")
            self.assertTrue(any("Knowledge Snapshot" in w for w in payload["warnings"]))

            # 2. Inactive (403)
            self.state.mode = "inactive"
            res_inact = subprocess.run(
                [
                    sys.executable,
                    str(target / "scripts" / "verify_plugin.py"),
                    "--plugin-dir",
                    str(target),
                    "--check-mcp",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_inact.returncode, 1)
            self.assertIn("tạm dừng", res_inact.stdout)

            # 3. Revoked (403)
            self.state.mode = "revoked"
            res_rev = subprocess.run(
                [
                    sys.executable,
                    str(target / "scripts" / "verify_plugin.py"),
                    "--plugin-dir",
                    str(target),
                    "--check-mcp",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_rev.returncode, 1)
            self.assertIn("thu hồi", res_rev.stdout)

            # 4. Quota (429)
            self.state.mode = "quota"
            res_quota = subprocess.run(
                [
                    sys.executable,
                    str(target / "scripts" / "verify_plugin.py"),
                    "--plugin-dir",
                    str(target),
                    "--check-mcp",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_quota.returncode, 1)
            self.assertIn("429", res_quota.stdout)

            # 5. Unauthorized (401)
            self.state.mode = "ok"
            mcp_cfg = target / "mcp_config.json"
            cfg = json.loads(mcp_cfg.read_text(encoding="utf-8"))
            cfg["mcpServers"]["imes-knowledge"]["headers"]["Authorization"] = "Bearer wrong_key"
            mcp_cfg.write_text(json.dumps(cfg), encoding="utf-8")
            res_401 = subprocess.run(
                [
                    sys.executable,
                    str(target / "scripts" / "verify_plugin.py"),
                    "--plugin-dir",
                    str(target),
                    "--check-mcp",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_401.returncode, 1)
            self.assertIn("401", res_401.stdout)

    def test_invalid_manifest_and_broken_skill_link_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            copy_dir = Path(tmpdir) / "bad-plugin"
            shutil.copytree(REPO_ROOT, copy_dir, ignore=shutil.ignore_patterns(".git", "__pycache__"))

            manifest_path = copy_dir / "plugin.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["unknownExtraKey"] = True
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            skill_md = copy_dir / "skills" / "imes-mcp-tool-usage" / "SKILL.md"
            skill_md.write_text(
                skill_md.read_text(encoding="utf-8") + "\nSee [broken](./references/missing.md)\n",
                encoding="utf-8",
            )

            res = subprocess.run(
                [sys.executable, str(VERIFY_SCRIPT), "--plugin-dir", str(copy_dir), "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 1)
            payload = json.loads(res.stdout)
            joined_errors = "\n".join(payload["errors"])
            self.assertIn("unknownExtraKey", joined_errors)
            self.assertIn("missing.md", joined_errors)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Validate imes-erp-plugin structure, skills, rules, and live IMES Knowledge MCP connectivity."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ALLOWED_PLUGIN_KEYS = frozenset(
    {
        "name",
        "displayName",
        "version",
        "description",
        "logo",
        "suggestedPrompts",
        "author",
        "homepage",
        "repository",
        "disabled",
    }
)
ALLOWED_LOGO_EXTS = frozenset({".png", ".svg", ".jpg", ".jpeg", ".webp"})
EXPECTED_SKILLS = (
    "imes-assistant",
    "imes-memory",
    "imes-find-doctype",
    "imes-read-form",
    "imes-create-document",
    "imes-impact-check",
    "imes-mcp-tool-usage",
    "imes-read-screen",
    "imes-view-report",
    "imes-erp-ui-operations",
    "imes-user-communication",
    "imes-scheduled-data-check",
    "imes-erp-setup-and-health",
)
EXPECTED_AGENTS = ("imes-query", "imes-create", "imes-editor", "imes-validator")
READ_ONLY_AGENTS = ("imes-query", "imes-validator")
# Only the main assistant talks to the user and keeps notes; the validator must stay independent of them.
MAIN_ONLY_SKILLS = ("imes-assistant", "imes-memory")
# Aliases only: a pinned version would need a plugin update for every new model.
AGENT_MODELS = ("sonnet", "opus", "haiku", "inherit")
# Tools a read-only agent may hold; anything else could change IMES data.
READ_ONLY_TOOLS = frozenset(
    {
        "Read",
        "Skill",
        "ToolSearch",
        "navigate",
        "get_page_text",
        "read_page",
        "find",
        "tabs_context",
        "tabs_create",
        "tabs_context_mcp",
        "tabs_create_mcp",
        "tabs_close",
        "tabs_close_mcp",
    }
)
# Claude names the same server differently depending on where the plugin runs.
MCP_TOOLS_WILDCARDS = (
    "mcp__plugin_imes-erp-plugin_imes-knowledge__*",
    "mcp__imes-knowledge__*",
)
EXPECTED_MCP_TOOLS = (
    "search_doctypes",
    "search_reports",
    "find_fields",
    "find_error_source",
    "get_doctype_context",
    "get_relations",
    "find_join_path",
    "plan_list_query",
    "get_form_contract",
    "get_validation_rules",
    "get_doc_interactions",
    "get_client_rules",
    "get_doctype_apis",
    "get_code_snippet",
    "get_hook_chain",
    "get_workflow_packet",
    "wiki_feedback",
)
MAX_RULE_BYTES = 24000
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def mask_secret(secret: str) -> str:
    clean = secret.strip()
    if len(clean) <= 10:
        return "***"
    return f"{clean[:8]}...{clean[-3:]}"


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse minimal YAML frontmatter from a SKILL.md file using stdlib only."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("Thiếu khối frontmatter '---' ở đầu file")

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Không tìm thấy dấu đóng '---' của frontmatter")

    meta: dict[str, str] = {}
    fm_lines = lines[1:end_idx]
    i = 0
    while i < len(fm_lines):
        raw_line = fm_lines[i]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" not in raw_line:
            i += 1
            continue
        key, val = raw_line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in {">-", ">", "|-", "|"}:
            block_parts: list[str] = []
            i += 1
            while i < len(fm_lines):
                next_line = fm_lines[i]
                if next_line.startswith((" ", "\t")) or not next_line.strip():
                    block_parts.append(next_line.strip())
                    i += 1
                else:
                    break
            meta[key] = " ".join(part for part in block_parts if part).strip()
            continue
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        meta[key] = val
        i += 1

    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def validate_manifest(plugin_dir: Path, errors: list[str], warnings: list[str]) -> dict[str, Any] | None:
    manifest_path = plugin_dir / "plugin.json"
    if not manifest_path.is_file():
        errors.append("Thiếu file plugin.json ở thư mục gốc plugin.")
        return None
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"plugin.json không phải JSON hợp lệ: {exc}")
        return None

    if not isinstance(data, dict):
        errors.append("plugin.json phải là một JSON object.")
        return None

    unknown_keys = set(data.keys()) - ALLOWED_PLUGIN_KEYS
    if unknown_keys:
        errors.append(
            f"plugin.json chứa trường không được hỗ trợ: {', '.join(sorted(unknown_keys))}"
        )

    name = data.get("name")
    if not isinstance(name, str) or not KEBAB_RE.match(name):
        errors.append("plugin.json 'name' phải là chuỗi lowercase kebab-case.")

    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("plugin.json thiếu 'description' hợp lệ.")

    logo = data.get("logo")
    if logo is not None:
        if not isinstance(logo, str) or logo.startswith("/") or "://" in logo:
            errors.append("plugin.json 'logo' phải là đường dẫn tương đối.")
        else:
            logo_path = plugin_dir / logo
            if not logo_path.is_file():
                errors.append(f"Không tìm thấy file logo: {logo}")
            elif logo_path.suffix.lower() not in ALLOWED_LOGO_EXTS:
                errors.append(f"Định dạng logo '{logo_path.suffix}' không hợp lệ.")

    prompts = data.get("suggestedPrompts")
    if prompts is not None:
        if not isinstance(prompts, list) or not (1 <= len(prompts) <= 3):
            warnings.append("plugin.json 'suggestedPrompts' nên có từ 1 đến 3 gợi ý.")
        elif any(not isinstance(p, str) or not p.strip() for p in prompts):
            errors.append("plugin.json 'suggestedPrompts' không được chứa phần tử rỗng.")

    return data


def validate_rules(plugin_dir: Path, errors: list[str], warnings: list[str]) -> None:
    rules_path = plugin_dir / "rules" / "AGENTS.md"
    if not rules_path.is_file():
        errors.append("Thiếu file rules/AGENTS.md.")
        return
    raw_bytes = rules_path.read_bytes()
    if not raw_bytes.strip():
        errors.append("rules/AGENTS.md không được để trống.")
    if len(raw_bytes) > MAX_RULE_BYTES:
        errors.append(
            f"rules/AGENTS.md vượt quá giới hạn {MAX_RULE_BYTES} bytes ({len(raw_bytes)} bytes)."
        )
    elif len(raw_bytes) > 18000:
        warnings.append(f"rules/AGENTS.md khá lớn ({len(raw_bytes)} bytes), nên giữ gọn.")


def validate_skills(plugin_dir: Path, errors: list[str], warnings: list[str]) -> list[str]:
    skills_dir = plugin_dir / "skills"
    if not skills_dir.is_dir():
        errors.append("Thiếu thư mục skills/.")
        return []

    discovered: list[str] = []
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        discovered.append(entry.name)
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Skill '{entry.name}' thiếu file SKILL.md.")
            continue

        content = skill_md.read_text(encoding="utf-8")
        try:
            meta, body = parse_frontmatter(content)
        except ValueError as exc:
            errors.append(f"Skill '{entry.name}' lỗi frontmatter: {exc}")
            continue

        fm_name = meta.get("name", "")
        if fm_name != entry.name:
            errors.append(
                f"Skill '{entry.name}' có frontmatter name='{fm_name}' không khớp tên thư mục."
            )
        if not KEBAB_RE.match(fm_name):
            errors.append(f"Skill '{entry.name}' có name không phải lowercase kebab-case.")
        if not meta.get("description"):
            errors.append(f"Skill '{entry.name}' thiếu 'description' trong frontmatter.")
        if not body:
            errors.append(f"Skill '{entry.name}' có nội dung hướng dẫn rỗng.")

        for match in MD_LINK_RE.finditer(body):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#", "customization://")):
                continue
            target_clean = target.split("#", 1)[0]
            if not target_clean:
                continue
            resolved = (entry / target_clean).resolve()
            if not resolved.exists():
                errors.append(f"Skill '{entry.name}' chứa link nội bộ bị lỗi: {target}")

    missing = [name for name in EXPECTED_SKILLS if name not in discovered]
    if missing:
        errors.append(f"Thiếu các skill bắt buộc: {', '.join(missing)}")

    extra = [name for name in discovered if name not in EXPECTED_SKILLS]
    if extra:
        warnings.append(f"Phát hiện thêm skill ngoài bộ chuẩn: {', '.join(extra)}")

    return discovered


def validate_claude_package(plugin_dir: Path, errors: list[str]) -> list[str]:
    """Check the Claude packaging. Absent in an Antigravity install, which does not copy it."""
    manifest_path = plugin_dir / ".claude-plugin" / "plugin.json"
    if not manifest_path.is_file():
        return []
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        root_manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
        server = json.loads((plugin_dir / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["imes-knowledge"]
        url = urllib.parse.urlsplit(server["url"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Gói cài cho Claude không hợp lệ: {exc!r}")
        return []
    for key in ("name", "version"):
        if manifest.get(key) != root_manifest.get(key):
            errors.append(f"'{key}' trong .claude-plugin/plugin.json khác plugin.json.")
    if set(server) != {"type", "url"} or server["type"] != "http":
        errors.append(".mcp.json chỉ được có 'type' là http và 'url'; người dùng nhập mã đăng ký ở trang kết nối của IMES.")
    if url.scheme != "https" or url.path != "/mcp" or url.query or url.username:
        errors.append(".mcp.json phải dùng địa chỉ dạng https://<tên miền>/mcp, không kèm khóa.")
    if not url.hostname or url.hostname.endswith(".invalid"):
        errors.append(".mcp.json vẫn đang là địa chỉ mẫu; thay bằng địa chỉ MCP thật trước khi phát hành.")

    agents = sorted(path.stem for path in (plugin_dir / "agents").glob("*.md"))
    missing = [name for name in EXPECTED_AGENTS if name not in agents]
    if missing:
        errors.append(f"Thiếu các agent bắt buộc: {', '.join(missing)}")
    for name in agents:
        text = (plugin_dir / "agents" / f"{name}.md").read_text(encoding="utf-8")
        front, _, _ = text.removeprefix("---\n").partition("\n---\n")
        lines = front.splitlines()
        if f"name: {name}" not in lines:
            errors.append(f"Agent '{name}' có frontmatter name không khớp tên file.")
        for skill in (line.strip()[2:] for line in lines if line.startswith("  - ")):
            if not (plugin_dir / "skills" / skill / "SKILL.md").is_file():
                errors.append(f"Agent '{name}' dùng skill không tồn tại: {skill}")
            if skill in MAIN_ONLY_SKILLS:
                errors.append(f"Agent '{name}' không được dùng skill dành riêng cho trợ lý chính: {skill}")
        model = next((line[7:].strip() for line in lines if line.startswith("model: ")), None)
        if model not in AGENT_MODELS:
            errors.append(f"Agent '{name}' phải có 'model' là một trong: {', '.join(AGENT_MODELS)}.")
        tools = next((line[7:].split(", ") for line in lines if line.startswith("tools: ")), None)
        if not tools:
            errors.append(f"Agent '{name}' phải khai báo 'tools' để giới hạn quyền.")
            continue
        absent = [t for t in MCP_TOOLS_WILDCARDS if t not in tools]
        if absent:
            errors.append(f"Agent '{name}' thiếu quyền dùng tri thức IMES: {', '.join(absent)}")
        if name in READ_ONLY_AGENTS:
            unsafe = [t for t in tools if t not in MCP_TOOLS_WILDCARDS and t.rsplit("__", 1)[-1] not in READ_ONLY_TOOLS]
            if unsafe:
                errors.append(f"Agent chỉ đọc '{name}' có công cụ thay đổi dữ liệu: {', '.join(unsafe)}")
    return agents


def read_mcp_config(
    plugin_dir: Path, errors: list[str]
) -> tuple[str, str] | None:
    cfg_path = plugin_dir / "mcp_config.json"
    if not cfg_path.is_file():
        errors.append(
            "Không tìm thấy mcp_config.json trong thư mục plugin. Hãy chạy scripts/install.sh kèm --api-key và --mcp-url."
        )
        return None
    try:
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"mcp_config.json không hợp lệ: {exc}")
        return None

    servers = data.get("mcpServers") if isinstance(data, dict) else None
    if not isinstance(servers, dict) or "imes-knowledge" not in servers:
        errors.append("mcp_config.json phải khai báo server 'imes-knowledge'.")
        return None

    entry = servers["imes-knowledge"]
    if not isinstance(entry, dict):
        errors.append("Cấu hình 'imes-knowledge' trong mcp_config.json không hợp lệ.")
        return None

    url = str(entry.get("serverUrl") or entry.get("url") or "").strip()
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        errors.append(f"serverUrl '{url}' không phải URL HTTP/HTTPS hợp lệ.")
        return None

    headers = entry.get("headers") if isinstance(entry.get("headers"), dict) else {}
    auth = str(headers.get("Authorization") or headers.get("authorization") or "").strip()
    if not auth.startswith("Bearer ") or len(auth) <= 7:
        errors.append("mcp_config.json thiếu header 'Authorization: Bearer <API_KEY>'.")
        return None

    token = auth[7:].strip()
    if token in {"<YOUR_API_KEY>", "YOUR_API_KEY", ""}:
        errors.append("API key trong mcp_config.json vẫn đang là giá trị mẫu.")
        return None

    return url, token


def _http_request(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout: float = 15.0,
) -> tuple[int, dict[str, str], str]:
    body_bytes = None
    req_headers = dict(headers or {})
    if json_body is not None:
        body_bytes = json.dumps(json_body).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body_bytes, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            text = resp.read().decode("utf-8", errors="replace")
            return resp.status, resp_headers, text
    except urllib.error.HTTPError as exc:
        resp_headers = {k.lower(): v for k, v in (exc.headers.items() if exc.headers else [])}
        text = exc.read().decode("utf-8", errors="replace")
        return exc.code, resp_headers, text


def _decode_http_error(status_code: int, body_text: str) -> str:
    detail_code = ""
    detail_msg = ""
    try:
        parsed = json.loads(body_text)
        if isinstance(parsed, dict):
            detail = parsed.get("detail")
            if isinstance(detail, dict):
                detail_code = str(detail.get("code") or "")
                detail_msg = str(detail.get("message") or "")
            elif isinstance(detail, str):
                detail_msg = detail
            else:
                detail_msg = str(parsed.get("message") or parsed.get("error") or "")
    except Exception:
        detail_msg = body_text[:200]

    if status_code == 401:
        return "Xác thực thất bại (HTTP 401): API key không đúng hoặc không hợp lệ."
    if status_code == 403:
        if "MCP_KEY_INACTIVE" in detail_code or "Inactive" in detail_msg:
            return "API key đang bị tạm dừng (Inactive). Hãy kích hoạt lại trên trang quản trị IMES Knowledge."
        if "MCP_KEY_REVOKED" in detail_code or "Revoked" in detail_msg:
            return "API key đã bị thu hồi vĩnh viễn (Revoked). Hãy tạo API key mới."
        if "MCP_KEY_TENANT_MISMATCH" in detail_code:
            return "API key không khớp công ty trong địa chỉ kiểu cũ. Hãy dùng địa chỉ chung dạng https://<tên miền>/mcp."
        return f"Bị từ chối truy cập (HTTP 403): {detail_msg or detail_code or 'Forbidden'}"
    if status_code == 404:
        return "Không tìm thấy endpoint MCP (HTTP 404). Hãy kiểm tra lại MCP URL."
    if status_code == 429:
        return "API key đã chạm giới hạn quota (HTTP 429). Vui lòng đợi một lát rồi thử lại."
    return f"Lỗi HTTP {status_code} từ máy chủ MCP: {detail_msg or body_text[:200]}"


def _parse_mcp_json_payload(resp_text: str) -> dict[str, Any]:
    text = resp_text.strip()
    if text.startswith("event:") or "\ndata:" in text:
        for line in text.splitlines():
            if line.startswith("data:"):
                return json.loads(line[5:].strip())
    return json.loads(text)


def check_mcp_live(
    mcp_url: str,
    token: str,
    *,
    smoke_call: bool,
    errors: list[str],
    warnings: list[str],
) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "serverUrl": mcp_url,
        "maskedKey": mask_secret(token),
        "ready": False,
        "tools": [],
        "smokeCall": None,
    }
    base_headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json, text/event-stream",
        "X-Client-Name": "imes-erp-plugin-verifier",
    }

    # 1. initialize. No GET probe first: a Streamable HTTP server may answer GET with 405.
    try:
        status_code, resp_headers, body_text = _http_request(
            mcp_url,
            method="POST",
            headers=base_headers,
            json_body={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "imes-erp-plugin-verifier", "version": "1.0.0"},
                },
            },
        )
    except Exception as exc:
        errors.append(f"Không thể kết nối tới {mcp_url}: {exc}")
        return summary
    if status_code != 200:
        errors.append(f"MCP initialize thất bại: {_decode_http_error(status_code, body_text)}")
        return summary
    try:
        init_payload = _parse_mcp_json_payload(body_text)
        if "error" in init_payload:
            errors.append(f"MCP initialize trả lỗi JSON-RPC: {init_payload['error']}")
            return summary
        summary["ready"] = True
        server_info = (init_payload.get("result") or {}).get("serverInfo") or {}
        if server_info.get("name") != "imes-knowledge-plugin":
            warnings.append(f"serverInfo.name khác dự kiến: {server_info.get('name')}")
    except Exception as exc:
        errors.append(f"Không đọc được phản hồi initialize: {exc}")
        return summary

    session_id = resp_headers.get("mcp-session-id")
    rpc_headers = dict(base_headers)
    if session_id:
        rpc_headers["Mcp-Session-Id"] = session_id

    # 2. tools/list
    status_code, _, body_text = _http_request(
        mcp_url,
        method="POST",
        headers=rpc_headers,
        json_body={"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    )
    if status_code != 200:
        errors.append(f"MCP tools/list thất bại: {_decode_http_error(status_code, body_text)}")
        return summary
    try:
        tools_payload = _parse_mcp_json_payload(body_text)
        tool_objs = ((tools_payload.get("result") or {}).get("tools")) or []
        tool_names = [t.get("name") for t in tool_objs if isinstance(t, dict) and t.get("name")]
        summary["tools"] = tool_names
        missing_tools = [t for t in EXPECTED_MCP_TOOLS if t not in tool_names]
        if missing_tools:
            errors.append(f"MCP thiếu các tool dự kiến: {', '.join(missing_tools)}")
    except Exception as exc:
        errors.append(f"Không đọc được danh sách tools/list: {exc}")
        return summary

    # 3. ping
    status_code, _, body_text = _http_request(
        mcp_url,
        method="POST",
        headers=rpc_headers,
        json_body={"jsonrpc": "2.0", "id": 3, "method": "ping", "params": {}},
    )
    if status_code != 200:
        errors.append(f"MCP ping thất bại: {_decode_http_error(status_code, body_text)}")
        return summary

    # 4. Optional smoke call
    if smoke_call:
        status_code, _, body_text = _http_request(
            mcp_url,
            method="POST",
            headers=rpc_headers,
            json_body={
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "search_doctypes", "arguments": {"keywords": ["Order"], "limit": 3}},
            },
        )
        if status_code != 200:
            errors.append(f"Thử gọi search_doctypes thất bại: {_decode_http_error(status_code, body_text)}")
            return summary
        try:
            call_payload = _parse_mcp_json_payload(body_text)
            if "error" in call_payload:
                errors.append(f"search_doctypes trả lỗi JSON-RPC: {call_payload['error']}")
                return summary
            result = call_payload.get("result") or {}
            structured = result.get("structuredContent")
            if not isinstance(structured, dict):
                content = result.get("content") or []
                if content and isinstance(content[0], dict):
                    structured = json.loads(content[0].get("text") or "{}")
                else:
                    structured = {}
            if structured.get("found") is False and structured.get("snapshotCode") is None:
                warnings.append(
                    "Kết nối MCP thành công, nhưng tenant hiện chưa xuất bản bản tri thức (Knowledge Snapshot) đầu tiên."
                )
                summary["smokeCall"] = {"status": "empty_snapshot"}
            else:
                summary["smokeCall"] = {
                    "status": "ok",
                    "matches": structured.get("total", len(structured.get("matches") or [])),
                }
        except Exception as exc:
            errors.append(f"Không giải mã được kết quả thử gọi search_doctypes: {exc}")

    return summary


def check_antigravity_ls(warnings: list[str]) -> dict[str, Any]:
    """Optionally query local Antigravity Language Server GetAllPlugins (filtered)."""
    ls_addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "localhost:5387")
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    info: dict[str, Any] = {"reachable": False, "pluginLoaded": False}
    try:
        status_code, _, _ = _http_request(f"http://{ls_addr}/healthz", method="GET", timeout=3.0)
        if status_code != 200:
            return info
        info["reachable"] = True
        status_code, _, body = _http_request(
            f"http://{ls_addr}/exa.language_server_pb.LanguageServerService/GetAllPlugins",
            method="POST",
            headers={"x-codeium-csrf-token": csrf},
            json_body={},
            timeout=5.0,
        )
        if status_code == 200:
            data = json.loads(body)
            for p in data.get("plugins") or []:
                if not isinstance(p, dict):
                    continue
                pdir = str(p.get("path") or "").rstrip("/").split("/")[-1]
                if p.get("name") == "imes-erp-plugin" or pdir == "imes-erp-plugin":
                    info["pluginLoaded"] = True
                    info["disabled"] = bool(p.get("disabled", False))
                    info["dir"] = pdir
                    info["skillsCount"] = len(p.get("skills") or [])
                    break
            if not info["pluginLoaded"]:
                warnings.append(
                    "Antigravity Language Server chưa thấy plugin 'imes-erp-plugin' (sẽ nạp ở lượt kế tiếp hoặc kiểm tra thư mục cài đặt)."
                )
    except Exception:
        pass
    return info


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra plugin imes-erp-plugin và kết nối IMES Knowledge MCP")
    parser.add_argument(
        "--plugin-dir",
        default=str(Path(__file__).resolve().parent.parent),
        help="Đường dẫn thư mục plugin",
    )
    parser.add_argument("--check-mcp", action="store_true", help="Kiểm tra kết nối tới MCP thật")
    parser.add_argument("--smoke-call", action="store_true", help="Chạy thử search_doctypes khi check MCP")
    parser.add_argument("--check-ls", action="store_true", help="Kiểm tra Language Server của Antigravity nếu sẵn có")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    args = parser.parse_args()

    plugin_dir = Path(args.plugin_dir).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    manifest = validate_manifest(plugin_dir, errors, warnings)
    validate_rules(plugin_dir, errors, warnings)
    skills = validate_skills(plugin_dir, errors, warnings)
    agents = validate_claude_package(plugin_dir, errors)

    mcp_summary = None
    if args.check_mcp:
        cfg = read_mcp_config(plugin_dir, errors)
        if cfg is not None:
            mcp_url, token = cfg
            mcp_summary = check_mcp_live(
                mcp_url, token, smoke_call=args.smoke_call, errors=errors, warnings=warnings
            )

    ls_info = check_antigravity_ls(warnings) if args.check_ls else None

    ok = len(errors) == 0
    result = {
        "ok": ok,
        "pluginDir": str(plugin_dir),
        "pluginName": manifest.get("name") if isinstance(manifest, dict) else None,
        "skills": skills,
        "agents": agents,
        "mcp": mcp_summary,
        "languageServer": ls_info,
        "warnings": warnings,
        "errors": errors,
    }

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        status_label = "PASS" if ok else "FAIL"
        print(f"[{status_label}] Kiểm tra imes-erp-plugin tại: {plugin_dir}")
        print(f"- Skills ({len(skills)}): {', '.join(skills) if skills else '(trống)'}")
        if agents:
            print(f"- Agents ({len(agents)}): {', '.join(agents)}")
        if mcp_summary:
            print(
                f"- IMES Knowledge MCP: {mcp_summary['serverUrl']} "
                f"(key {mcp_summary['maskedKey']}) | ready={mcp_summary['ready']} "
                f"| tools={len(mcp_summary['tools'])}/{len(EXPECTED_MCP_TOOLS)}"
            )
            if mcp_summary.get("smokeCall"):
                print(f"- Smoke call (search_doctypes): {mcp_summary['smokeCall']}")
        if ls_info and ls_info.get("reachable"):
            print(f"- Antigravity LS: loaded={ls_info.get('pluginLoaded')}")
        for warn in warnings:
            print(f"[CẢNH BÁO] {warn}")
        for err in errors:
            print(f"[LỖI] {err}", file=sys.stderr)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

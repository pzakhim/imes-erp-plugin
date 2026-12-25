#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

API_KEY="${IMES_MCP_API_KEY:-}"
MCP_URL="${IMES_MCP_URL:-}"
BASE_URL="${IMES_MCP_BASE_URL:-}"
TENANT_SLUG="${IMES_MCP_TENANT:-}"
ERP_URL="${IMES_ERP_URL:-}"
TARGET_DIR="${HOME}/.gemini/config/plugins/imes-erp-plugin"
RUN_VERIFY=1
SMOKE_CALL=1

usage() {
  cat <<'EOF'
Cài đặt IMES ERP Assistant Plugin cho Antigravity.

Cách dùng:
  bash scripts/install.sh --api-key "<API_KEY>" --mcp-url "<MCP_URL>" [tuỳ chọn]

Tuỳ chọn:
  --api-key <key>      API key của IMES Knowledge MCP (hoặc biến IMES_MCP_API_KEY)
  --mcp-url <url>      URL đầy đủ tới MCP (vd: https://<ten-mien-do-quan-tri-vien-cung-cap>/api/v1/mcp/default)
  --base-url <origin>  Base URL thay cho --mcp-url nếu ghép cùng --tenant
  --tenant <slug>      Tenant slug khi dùng --base-url (mặc định: default)
  --erp-url <url>      URL web IMES ERP dùng cho thao tác giao diện (tuỳ chọn)
  --target-dir <dir>   Thư mục cài đặt (mặc định: ~/.gemini/config/plugins/imes-erp-plugin)
  --skip-verify        Chỉ cài đặt, bỏ qua bước verify_plugin.py
  --no-smoke-call      Kiểm tra kết nối MCP nhưng bỏ qua gọi thử search_doctypes
  -h, --help           Hiển thị hướng dẫn này
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --api-key)
      API_KEY="${2:-}"
      shift 2
      ;;
    --mcp-url)
      MCP_URL="${2:-}"
      shift 2
      ;;
    --base-url)
      BASE_URL="${2:-}"
      shift 2
      ;;
    --tenant)
      TENANT_SLUG="${2:-}"
      shift 2
      ;;
    --erp-url)
      ERP_URL="${2:-}"
      shift 2
      ;;
    --target-dir)
      TARGET_DIR="${2:-}"
      shift 2
      ;;
    --skip-verify)
      RUN_VERIFY=0
      shift
      ;;
    --smoke-call)
      SMOKE_CALL=1
      shift
      ;;
    --no-smoke-call)
      SMOKE_CALL=0
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Lỗi: Không hiểu tham số '$1'." >&2
      usage >&2
      exit 2
      ;;
  esac
done

if ! command -v python3 >/dev/null 2>&1; then
  echo "Lỗi: Cần có python3 để cài đặt và kiểm tra plugin." >&2
  exit 1
fi

if [[ -z "${MCP_URL}" && -n "${BASE_URL}" ]]; then
  TENANT_EFFECTIVE="${TENANT_SLUG:-default}"
  MCP_URL="$(python3 -c 'import sys, urllib.parse; base=sys.argv[1].rstrip("/"); slug=urllib.parse.quote(sys.argv[2].strip() or "default"); print(f"{base}/api/v1/mcp/{slug}")' "${BASE_URL}" "${TENANT_EFFECTIVE}")"
fi

if [[ -z "${API_KEY}" ]]; then
  echo "Lỗi: Thiếu --api-key (hoặc biến môi trường IMES_MCP_API_KEY)." >&2
  exit 2
fi

if [[ -z "${MCP_URL}" ]]; then
  echo "Lỗi: Thiếu --mcp-url (hoặc --base-url + --tenant)." >&2
  exit 2
fi

mkdir -p "${TARGET_DIR}"

CANON_SRC="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${SOURCE_DIR}")"
CANON_DST="$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "${TARGET_DIR}")"

if [[ "${CANON_SRC}" != "${CANON_DST}" ]]; then
  python3 - "${CANON_SRC}" "${CANON_DST}" <<'PY'
import os
import shutil
import sys

src_root = sys.argv[1]
dst_root = sys.argv[2]

copy_items = [
    "plugin.json",
    "README.md",
    "INSTALL.md",
    "mcp_config.example.json",
    "assets",
    "rules",
    "skills",
    "scripts",
]

ignore_patterns = shutil.ignore_patterns(
    ".git",
    "__pycache__",
    "*.pyc",
    ".pytest_cache",
    ".DS_Store",
)

for name in copy_items:
    src_path = os.path.join(src_root, name)
    dst_path = os.path.join(dst_root, name)
    if not os.path.exists(src_path):
        continue
    if os.path.isdir(src_path):
        if os.path.exists(dst_path):
            shutil.rmtree(dst_path)
        shutil.copytree(src_path, dst_path, ignore=ignore_patterns)
    else:
        shutil.copy2(src_path, dst_path)
PY
fi

chmod +x "${CANON_DST}/scripts/install.sh" "${CANON_DST}/scripts/verify_plugin.py"

python3 - "${CANON_DST}" "${MCP_URL}" "${API_KEY}" "${ERP_URL}" <<'PY'
import json
import os
import stat
import sys

dst_root, mcp_url, api_key, erp_url = sys.argv[1:5]

mcp_url_clean = mcp_url.strip()
api_key_clean = api_key.strip()
if api_key_clean.lower().startswith("bearer "):
    api_key_clean = api_key_clean[7:].strip()

mcp_payload = {
    "mcpServers": {
        "imes-knowledge": {
            "serverUrl": mcp_url_clean,
            "headers": {
                "Authorization": f"Bearer {api_key_clean}",
            },
        }
    }
}

mcp_path = os.path.join(dst_root, "mcp_config.json")
tmp_mcp_path = f"{mcp_path}.tmp.{os.getpid()}"
old_umask = os.umask(0o077)
try:
    with open(tmp_mcp_path, "w", encoding="utf-8") as fh:
        json.dump(mcp_payload, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    os.chmod(tmp_mcp_path, stat.S_IRUSR | stat.S_IWUSR)
    os.replace(tmp_mcp_path, mcp_path)
finally:
    os.umask(old_umask)

if erp_url.strip():
    erp_path = os.path.join(dst_root, "erp_settings.json")
    tmp_erp_path = f"{erp_path}.tmp.{os.getpid()}"
    with open(tmp_erp_path, "w", encoding="utf-8") as fh:
        json.dump({"erpBaseUrl": erp_url.strip().rstrip("/")}, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp_erp_path, erp_path)

def mask_token(tok: str) -> str:
    if len(tok) <= 10:
        return "***"
    return f"{tok[:8]}...{tok[-3:]}"

print(f"Đã ghi cấu hình plugin tại: {dst_root}")
print(f"- MCP Server 'imes-knowledge': {mcp_url_clean}")
print(f"- API Key: {mask_token(api_key_clean)} (file mcp_config.json quyền 0600)")
if erp_url.strip():
    print(f"- ERP Web URL: {erp_url.strip().rstrip('/')}")

global_mcp = os.path.expanduser("~/.gemini/config/mcp_config.json")
if os.path.isfile(global_mcp):
    try:
        with open(global_mcp, "r", encoding="utf-8") as fh:
            gdata = json.load(fh)
        if isinstance(gdata, dict) and "imes-knowledge" in (gdata.get("mcpServers") or {}):
            print(
                "[CẢNH BÁO] Phát hiện cấu hình 'imes-knowledge' đã tồn tại trong "
                f"{global_mcp}. Để tránh trùng lặp, hãy cân nhắc gỡ bản cấu hình rời "
                "trong giao diện MCP Servers sau khi bật plugin."
            )
    except Exception:
        pass
PY

if [[ "${RUN_VERIFY}" -eq 1 ]]; then
  VERIFY_ARGS=(--plugin-dir "${CANON_DST}" --check-mcp)
  if [[ "${SMOKE_CALL}" -eq 1 ]]; then
    VERIFY_ARGS+=(--smoke-call)
  fi
  python3 "${CANON_DST}/scripts/verify_plugin.py" "${VERIFY_ARGS[@]}"
fi

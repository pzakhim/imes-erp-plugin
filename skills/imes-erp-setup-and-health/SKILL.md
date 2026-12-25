---
name: imes-erp-setup-and-health
description: >-
  Use this skill when the user provides an IMES Knowledge MCP API key and asks
  to install, configure, update, or verify the imes-erp-plugin, its bundled
  skills, and its live connection to the IMES Knowledge MCP server.
---

# Cài Đặt Nhanh & Kiểm Tra Sức Khỏe Plugin

## 0. Đang chạy ở đâu?
- **Claude Code:** cài như plugin thường. Claude Code tự hỏi *Địa chỉ tri thức IMES* và *Khóa kết nối IMES*, khóa được cất trong kho bí mật của Claude Code. Không chạy `install.sh`.
- **Claude Cowork:** agent và skill dùng được, nhưng Cowork **không hỏi khóa khi cài**, nên phần tri thức IMES có thể không kết nối. Khi đó trợ lý vẫn làm việc bằng cách đọc màn hình. Đừng dán khóa vào chat hay vào tệp của plugin; nhờ quản trị viên.
- **Antigravity:** làm theo các mục dưới đây.

Phần này giúp Antigravity **tự động cài đặt toàn bộ `imes-erp-plugin`**, cấu hình kết nối tới **IMES Knowledge MCP**, kiểm tra toàn vẹn các skill và chạy thử kết nối MCP thật chỉ từ **1 yêu cầu duy nhất** của người dùng.

## 1. Thông Tin Đầu Vào Cần Thu Thập

Khi người dùng yêu cầu cài plugin hoặc cập nhật API key, trích xuất từ câu lệnh của họ (hoặc hỏi lại đúng phần còn thiếu trong 1 lần):
1. **API Key của IMES Knowledge MCP** *(bắt buộc)* — thường bắt đầu bằng `imes_kp_...`.
2. **Địa chỉ MCP Server (`MCP_URL`)** *(bắt buộc)* — dạng `https://<domain>/api/v1/mcp/<tenant>` (hoặc `http://localhost:8000/api/v1/mcp/<tenant>` nếu chạy local). Nếu người dùng chỉ đưa Base URL + tên tenant, ghép thành `<base_url>/api/v1/mcp/<tenant>`.
3. **Địa chỉ web IMES ERP (`ERP_URL`)** *(tùy chọn)* — dùng khi người dùng muốn trợ lý mở trình duyệt thao tác UI sau này (vd: `https://erp.congty.vn`).

## 2. Quy Trình Cài Đặt & Tự Kiểm Tra (Chạy Tuần Tự)

### Bước 1 — Xác định thư mục nguồn repo & cài đặt vào thư mục plugin của Antigravity
- Thư mục plugin đích mặc định của Antigravity: `~/.gemini/config/plugins/imes-erp-plugin`.
- Nếu chưa có source repo trên máy, clone repo `https://github.com/pzakhim/imes-erp-plugin.git` vào một thư mục làm việc tạm hoặc trực tiếp vào `~/.gemini/config/plugins/imes-erp-plugin`.
- Chạy script cài đặt (hỗ trợ cả chạy từ repo riêng lẫn chạy trực tiếp trong `~/.gemini/config/plugins/imes-erp-plugin`):

```bash
bash scripts/install.sh \
  --api-key "<API_KEY>" \
  --mcp-url "<MCP_URL>" \
  --erp-url "<ERP_URL_NEU_CO>"
```

*(Nếu không có `ERP_URL`, bỏ cờ `--erp-url`.)*

Script `install.sh` sẽ tự động:
- Đồng bộ đầy đủ `plugin.json`, `assets/`, `rules/`, `skills/`, `scripts/`, `README.md`, `INSTALL.md` vào `~/.gemini/config/plugins/imes-erp-plugin`.
- Ghi file `~/.gemini/config/plugins/imes-erp-plugin/mcp_config.json` với quyền `0600` (chỉ user hiện tại đọc/ghi), chỉ khai báo 1 server duy nhất là `imes-knowledge`.
- Ghi `erp_settings.json` (nếu có `--erp-url`).
- Kiểm tra chéo `~/.gemini/config/mcp_config.json` (chỉ đọc, không tự ý sửa) xem có server `imes-knowledge` trùng tên ở global config hay không và cảnh báo nếu có.
- Tự động kích hoạt `verify_plugin.py --check-mcp --smoke-call`.

### Bước 2 — Chạy kiểm tra độc lập & xác minh Language Server (nếu cần kiểm tra lại riêng)

```bash
python3 ~/.gemini/config/plugins/imes-erp-plugin/scripts/verify_plugin.py \
  --plugin-dir ~/.gemini/config/plugins/imes-erp-plugin \
  --check-mcp \
  --smoke-call \
  --check-ls
```

Những hạng mục được kiểm tra:
1. **Manifest & Rules**: `plugin.json` đúng chuẩn Antigravity (không chứa trường lạ), `assets/logo.svg` tồn tại, `rules/AGENTS.md` dưới giới hạn 24 KB.
2. **Toàn bộ 13 Skills & Links**: Kiểm tra đủ 13 skill, frontmatter YAML hợp lệ và mọi link tài liệu nội bộ không bị đứt.
3. **Kết nối IMES Knowledge MCP thật**:
   - Kiểm tra sẵn sàng (`GET /api/v1/mcp/<tenant>`).
   - Handshake `initialize` (kiểm tra `serverInfo.name == "imes-knowledge-plugin"`).
   - `tools/list` (xác nhận đủ 17 tool).
   - `ping` & thử gọi `search_doctypes` (phân biệt rõ trường hợp đã có snapshot dữ liệu vs tenant chưa publish snapshot lần đầu).
4. **Antigravity Plugin Discovery (`--check-ls`)**: Kiểm tra `GetAllPlugins` (được lọc gọn, không bao giờ in thô toàn bộ nội dung skill) xem `imes-erp-plugin` đã được Antigravity nhận diện chưa.

## 3. Quy Tắc Phản Hồi Sau Khi Cài Đặt / Kiểm Tra

- **TUYỆT ĐỐI KHÔNG** in lại toàn bộ API key trong câu trả lời cho người dùng (chỉ hiển thị dạng che bớt như `imes_kp_...m4Y`).
- Nếu kết nối MCP báo lỗi, dịch rõ nguyên nhân sang tiếng Việt dễ hiểu:
  - `401`: API key chưa đúng hoặc sai địa chỉ tenant.
  - `403 (MCP_KEY_INACTIVE / MCP_KEY_REVOKED)`: API key đang bị tạm dừng hoặc đã thu hồi trên hệ thống quản trị.
  - `403 (MCP_KEY_TENANT_MISMATCH)`: API key thuộc tenant khác với tenant trong đường dẫn URL.
  - `429`: API key đang chạm giới hạn lượt gọi, cần đợi một lát rồi thử lại.
  - `found: false` (chưa có snapshot): Kết nối MCP **đã thông**, nhưng trên IMES Knowledge Platform chưa chạy đồng bộ/xuất bản bản tri thức đầu tiên cho tenant này.
- Luôn gửi kèm link quản lý plugin chuẩn của Antigravity (dựa đúng vào tên thư mục cài đặt `imes-erp-plugin`):
  - `[IMES ERP Assistant](customization://imes-erp-plugin)`
- Nhắc người dùng ngắn gọn: Plugin đã sẵn sàng và toàn bộ skill + công cụ `imes-knowledge` sẽ tự động có hiệu lực từ lượt chat kế tiếp.

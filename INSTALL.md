# Hướng Dẫn Cài Đặt Tự Động Cho Antigravity Agent (`INSTALL.md`)

> Tệp này chỉ dành cho Antigravity. Với Claude, xem mục **Cài cho Claude** trong [README.md](./README.md).

Khi người dùng gửi câu lệnh yêu cầu cài đặt plugin `imes-erp-plugin` kèm API key (và MCP URL / ERP URL), hãy thực hiện tuần tự đúng các bước sau:

## Bước 1 — Kiểm tra thông tin đầu vào từ câu lệnh người dùng
Cần có đủ 2 giá trị bắt buộc (nếu thiếu mục nào, hỏi lại người dùng trong đúng 1 câu ngắn gọn):
1. `API_KEY`: API key của IMES Knowledge MCP (thường có tiền tố `imes_kp_...`).
2. `MCP_URL`: Địa chỉ đầy đủ endpoint MCP (dạng `https://<domain>/api/v1/mcp/<tenant>` hoặc `http://localhost:8000/api/v1/mcp/<tenant>`).
3. `ERP_URL` *(tùy chọn)*: URL giao diện web IMES ERP nếu người dùng cung cấp.

## Bước 2 — Chạy script cài đặt & xác minh
Xác định thư mục chứa repo `imes-erp-plugin` (hoặc clone `https://github.com/pzakhim/imes-erp-plugin.git` vào `~/.gemini/config/plugins/imes-erp-plugin` nếu chưa có trên máy), rồi chạy:

```bash
bash "<REPO_OR_PLUGIN_DIR>/scripts/install.sh" \
  --api-key "<API_KEY>" \
  --mcp-url "<MCP_URL>" \
  [--erp-url "<ERP_URL>"]
```

Lệnh trên sẽ đồng bộ toàn bộ plugin vào `~/.gemini/config/plugins/imes-erp-plugin`, tạo `mcp_config.json` (quyền `0600`), ghi `erp_settings.json` (nếu có `--erp-url`), và tự động chạy `verify_plugin.py --check-mcp --smoke-call` để kiểm tra tất cả 13 skill + kết nối `imes-knowledge` MCP thật.

## Bước 3 — Xác minh Language Server (tùy chọn, không làm fail nếu LS không bật)
```bash
python3 ~/.gemini/config/plugins/imes-erp-plugin/scripts/verify_plugin.py \
  --plugin-dir ~/.gemini/config/plugins/imes-erp-plugin \
  --check-mcp --smoke-call --check-ls
```

## Bước 4 — Báo cáo kết quả cho người dùng
- **Tuyệt đối không in lại đầy đủ API key** (chỉ hiển thị dạng đã che như `imes_kp_...m4Y`).
- Báo rõ trạng thái từng phần bằng tiếng Việt dễ hiểu:
  1. Đã cài đặt `imes-erp-plugin` và kiểm tra đủ **13 skills** + **rules**.
  2. Kết nối tới **IMES Knowledge MCP**: trạng thái sẵn sàng, đủ 17 công cụ, và kết quả gọi thử `search_doctypes` (phân biệt rõ nếu tenant chưa xuất bản Knowledge Snapshot lần đầu).
  3. Gửi kèm link quản lý plugin chuẩn của Antigravity: `[IMES ERP Assistant](customization://imes-erp-plugin)`.
  4. Nhắc người dùng rằng plugin và toàn bộ skill/tool mới sẽ tự động kích hoạt từ **lượt chat kế tiếp**.

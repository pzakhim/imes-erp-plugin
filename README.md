# IMES ERP Assistant Plugin (`imes-erp-plugin`)

Plugin dành cho **Claude** và **Antigravity**, kết nối trực tiếp tới **IMES Knowledge MCP**, giúp nhân sự nghiệp vụ (kế toán, mua hàng, bán hàng, kho, sản xuất, quản lý) **tạo, sửa, xóa/hủy, duyệt, truy vấn, tóm tắt dữ liệu trên IMES ERP** và **lập lịch kiểm tra dữ liệu định kỳ** bằng tiếng Việt tự nhiên — không cần biết thuật ngữ kỹ thuật.

---

## Người dùng cuối dùng thế nào?

Đăng nhập IMES trong trình duyệt của Claude, rồi nói việc muốn làm bằng tiếng Việt bình thường. Không cần nhớ lệnh hay tên agent.

- Trợ lý **tự tra trước, đưa gợi ý, rồi hỏi** phần còn thiếu.
- Trước mọi thay đổi, trợ lý cho biết **phiếu nào bị ảnh hưởng** và **chờ bạn đồng ý**.
- Muốn xem phiếu thì nói *"chụp cho mình xem phiếu này"*.

Muốn gọi thẳng trợ lý: gõ `/imes-erp-plugin:imes-assistant`.

### Để trợ lý nhớ cách làm

Trong Claude Cowork, tạo một dự án tên **IMES**, gắn một thư mục riêng trên máy, rồi làm việc IMES trong dự án đó. Lần đầu có điều đáng nhớ, trợ lý sẽ hỏi; bạn đồng ý thì nó tạo thư mục `ghi-nho-imes` gồm các tệp ghi chú.

- **Nhớ:** cách tìm phiếu, bộ lọc, đường tạo phiếu, từ bạn hay dùng, lỗi đã xử lý, nhật ký việc đã làm.
- **Không nhớ:** mật khẩu, khóa kết nối, giá, số tiền, thông tin cá nhân. Lần nào trợ lý cũng vẫn hỏi bạn trước khi thay đổi dữ liệu.
- Nói *"bạn đang nhớ gì"*, *"quên việc này"* hoặc *"tắt ghi nhớ"* lúc nào cũng được. Tệp ghi chú mở và sửa được như văn bản thường.
- Ghi nhớ chỉ có trên máy đó. Cập nhật plugin không làm mất.

Kiểm tra một thư mục ghi nhớ: `python3 scripts/check_notes.py <thư mục>/ghi-nho-imes`.

## Cài cho Claude

| Nơi dùng | Skill | Agent phụ | Tri thức IMES | Đọc và thao tác trên trang IMES |
|---|---|---|---|---|
| **Claude Code** | Đủ 13 | Đủ 4 | Có, sau khi kết nối | Cần công cụ trình duyệt |
| **Claude Cowork** | Đủ 13 | Đủ 4 | Có, sau khi kết nối | Cần công cụ trình duyệt |
| **Chat trên Claude web** | Đủ 13 | Không, trợ lý tự làm lần lượt các vai | Có, sau khi kết nối | Có thể không có trình duyệt; khi đó chỉ tra cứu và hướng dẫn |

Bảng dựa trên tài liệu của Claude và chưa được xác nhận bằng bản cài thật.

### Bước 1: Cài từ marketplace

1. Trong Claude, mở trang **Plugins**, thêm marketplace từ GitHub: `pzakhim/imes-erp-plugin`.
2. Chọn **IMES ERP Assistant** rồi bấm cài.

### Bước 2: Kết nối

1. Mở plugin, vào phần **Connectors**, chọn **imes-knowledge**, bấm **Connect**.
2. Trang của IMES mở ra. Nhập **mã đăng ký** do quản trị viên cấp và **tên người dùng**, rồi bấm **Đăng ký**. Trang kế tiếp hỏi xác nhận, bấm **Cho phép**. **Không dán mã vào chat.**
3. Mở cuộc trò chuyện mới và hỏi thử: *"Dùng tri thức IMES, tìm chứng từ có chữ order"*.

Bạn không cần tài khoản IMES Knowledge. Mã đăng ký đã cho biết bạn thuộc công ty nào. Với gói Team hoặc Enterprise, chủ tổ chức có thể phải thêm connector ở **Organization settings > Connectors** trước, rồi từng người tự kết nối.

**Claude Code:** cài từ cùng marketplace, rồi gõ `/mcp` để kết nối.

### Cập nhật

Bản mới nằm trên nhánh `main` của repo này. Trong Claude, cập nhật marketplace để nhận. Phiên bản hiện ở trang của plugin.

### Phần nào quản lý ở đâu

| Nơi | Quản lý |
|---|---|
| **Plugin này** | Skill, agent và cách kết nối tới MCP |
| **IMES Knowledge Platform** | Công cụ MCP, mã đăng ký, API key, hạn mức và lượt dùng |

Hết lượt, mất quyền hay cần mã mới thì liên hệ quản trị viên platform, không cần cài lại plugin.

### Skill cần trình duyệt

| Cần trình duyệt | Không có trình duyệt thì sao |
|---|---|
| `imes-read-form` (cần thêm quyền chạy đoạn lệnh đọc form), `imes-read-screen`, `imes-view-report`, `imes-erp-ui-operations`, `imes-scheduled-data-check` | Không đọc hay thao tác được trên IMES |
| `imes-assistant`, `imes-create-document`, `imes-impact-check`, `imes-find-doctype` | Vẫn tra tri thức và hướng dẫn được, không đọc được phiếu thật |

`imes-memory` cần một thư mục trên máy. `imes-mcp-tool-usage`, `imes-user-communication` và `imes-erp-setup-and-health` không cần trình duyệt.

Kiểm tra gói khi sửa plugin: `claude plugin validate . --strict` và `python3 scripts/verify_plugin.py`.

Nên cho mỗi người dùng tài khoản IMES **đúng vai trò của họ**. Skill và agent là hướng dẫn; quyền tài khoản trên IMES mới là lớp chặn chắc chắn.

---

## 1. Cài đặt nhanh bằng 1 câu lệnh trong Antigravity

Mở khung chat **Antigravity**, sao chép và điền thông tin của bạn vào câu lệnh dưới đây rồi gửi:

> Hãy cài đặt plugin IMES ERP từ repo `https://github.com/pzakhim/imes-erp-plugin` với MCP URL là `<DAN_MCP_URL_CUA_BAN>`, API key là `<DAN_API_KEY_CUA_BAN>` (và trang web IMES ERP là `<URL_ERP_NEU_CO>`), sau đó kiểm tra toàn bộ skill và test kết nối MCP giúp mình.

Antigravity sẽ tự động:
1. Tải repo và cài vào `~/.gemini/config/plugins/imes-erp-plugin`.
2. Tạo cấu hình bảo mật `mcp_config.json` (chỉ kết nối `imes-knowledge` MCP, quyền `0600`).
3. Kiểm tra hợp lệ `plugin.json`, `rules/AGENTS.md` và toàn bộ 13 skills.
4. Kết nối thử tới máy chủ `imes-knowledge` (`initialize`, `tools/list`, `ping`, `search_doctypes`) và báo kết quả dễ hiểu.

*(Nếu bạn đã có repo trên máy, chỉ cần nhắn tương tự và trỏ tới thư mục repo.)*

---

## 2. Hoặc cài đặt nhanh bằng 1 dòng Terminal

```bash
git clone https://github.com/pzakhim/imes-erp-plugin.git ~/.gemini/config/plugins/imes-erp-plugin && \
bash ~/.gemini/config/plugins/imes-erp-plugin/scripts/install.sh \
  --api-key "<API_KEY_CUA_BAN>" \
  --mcp-url "<MCP_URL_CUA_BAN>" \
  --erp-url "<URL_ERP_NEU_CO>"
```

- `MCP_URL` thường có dạng `https://<ten-mien-do-quan-tri-vien-cung-cap>/mcp`, dùng chung cho mọi công ty.
- Tham số `--erp-url` là tùy chọn (dùng khi bạn muốn Antigravity mở trình duyệt thao tác UI trên IMES ERP).

---

## 3. Những câu lệnh bạn có thể dùng ngay sau khi cài

- **Tạo chứng từ:**
  *"Tạo giúp mình bản nháp Đơn mua hàng cho nhà cung cấp ABC, ngày giao 25/12/2026, gồm 100 cái Vật tư X vào Kho nguyên liệu."*
- **Sửa / Hủy / Xóa chứng từ:**
  *"Kiểm tra giúp mình Đơn mua hàng PO-2026-0045 có sửa số lượng được không, nếu đã ghi sổ rồi thì hướng dẫn hoặc hỗ trợ mình xử lý."*
- **Truy vấn & Tóm tắt dữ liệu:**
  *"Vào IMES ERP lọc giúp mình các Đơn mua hàng đang chờ duyệt trong tuần này và tóm tắt thành bảng theo nhà cung cấp."*
- **Giải thích lỗi nghiệp vụ:**
  *"Phiếu nhập kho PR-2026-0118 báo không ghi sổ được, kiểm tra giúp mình thiếu bước hay điều kiện gì?"*
- **Lập lịch kiểm tra dữ liệu định kỳ:**
  *"Lập lịch lúc 08:30 sáng Thứ 2 đến Thứ 6 hàng tuần kiểm tra các Hóa đơn bán hàng quá hạn thanh toán và gửi báo cáo gọn cho mình."*

---

## 4. Agent và skill trong plugin

Trợ lý chính nói chuyện với người dùng và giao việc cho bốn agent:

| Agent | Việc | Thay đổi được dữ liệu? |
|---|---|---|
| `imes-query` | Tìm, đọc, tổng hợp, tra gợi ý | Không |
| `imes-create` | Chuẩn bị và lưu bản nháp | Có, sau khi được đồng ý |
| `imes-editor` | Sửa, gửi duyệt, duyệt, hủy, xóa | Có, sau khi được đồng ý |
| `imes-validator` | Kiểm tra độc lập trước khi hỏi người dùng | Không |

**Model của từng agent** nằm ở dòng `model:` đầu mỗi file trong `agents/`:

| Agent | Model | Vì sao |
|---|---|---|
| `imes-query`, `imes-create` | `sonnet` | Chạy nhiều, làm theo quy trình sẵn |
| `imes-editor`, `imes-validator` | `inherit` (theo model người dùng đang chọn) | Khó hoàn tác, hoặc là lớp chặn cuối |

Muốn đổi thì sửa dòng đó thành `sonnet`, `opus`, `haiku` hoặc `inherit`, không ghi số phiên bản. Trợ lý chính dùng model người dùng chọn trong ứng dụng. Chưa kiểm tra Cowork có áp dụng dòng này không.

Nơi không có agent (Antigravity, chat), trợ lý tự làm lần lượt các vai này.

| Skill | Nhiệm vụ chính |
|---|---|
| `imes-assistant` | Điều phối: chia việc, hỏi, xin xác nhận, gửi ảnh, báo kết quả |
| `imes-memory` | Nhớ cách làm từ những lần trước, để lần sau nhanh hơn |
| `imes-find-doctype` | Hiểu người dùng đang nói tới chứng từ, báo cáo nào |
| `imes-read-form` | Đọc form thật để biết ô bắt buộc |
| `imes-create-document` | Tạo đúng đường, từ đúng phiếu nguồn, đủ thông tin |
| `imes-impact-check` | Phân tích ảnh hưởng, xếp mức Ổn, Cảnh báo, Chặn |
| `imes-erp-ui-operations` | Điền form và bấm nút an toàn |
| `imes-read-screen` | Đọc phiếu, danh sách, trạng thái |
| `imes-view-report` | Mở báo cáo và đọc đúng số |
| `imes-mcp-tool-usage` | Tra tri thức IMES và đọc kết quả |
| `imes-user-communication` | Trả lời bằng lời nghiệp vụ, mẫu xác nhận |
| `imes-scheduled-data-check` | Kiểm tra định kỳ, chỉ đọc |
| `imes-erp-setup-and-health` | Cài đặt và kiểm tra kết nối |

Quy tắc chung nằm ở `rules/AGENTS.md`.

---

## 5. Kiểm tra lại & Xử lý sự cố thường gặp

Chạy kiểm tra lại bất cứ lúc nào:

```bash
python3 ~/.gemini/config/plugins/imes-erp-plugin/scripts/verify_plugin.py \
  --plugin-dir ~/.gemini/config/plugins/imes-erp-plugin \
  --check-mcp --smoke-call --check-ls
```

| Lỗi gặp phải | Nguyên nhân & Cách xử lý |
|---|---|
| **HTTP 401** | API key chưa đúng hoặc đã nhập nhầm ký tự. Kiểm tra và chạy lại `install.sh` với key đúng. |
| **HTTP 403 (`MCP_KEY_INACTIVE` / `REVOKED`)** | API key đang bị tạm dừng hoặc thu hồi trên IMES Knowledge Platform. Bật lại hoặc cấp key mới. |
| **HTTP 403 (`MCP_KEY_TENANT_MISMATCH`)** | Chỉ gặp ở địa chỉ kiểu cũ có tên công ty. Đổi sang `https://<ten-mien>/mcp`. |
| **HTTP 429** | API key đã chạm giới hạn lượt gọi theo tuần/tháng. Đợi một lát hoặc liên hệ quản trị nới quota. |
| **`empty_snapshot` (`found: false`)** | Kết nối MCP đã thông, nhưng tenant chưa xuất bản bản tri thức (Knowledge Snapshot) đầu tiên. |

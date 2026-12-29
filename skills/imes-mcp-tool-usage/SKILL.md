---
name: imes-mcp-tool-usage
description: >-
  Use this skill whenever looking something up in the imes-knowledge MCP server
  or reading its answers: which tool to call, how to build list filters, what
  flags such as setBySystem, hiddenMandatoryConflicts, complete or found mean,
  and what to do on quota, key, or missing-data errors.
---

# Tra Và Đọc Tri Thức IMES

Máy chủ `imes-knowledge` có **17 công cụ**, mỗi công cụ trả lời một câu hỏi. Kết quả là **cấu trúc và quy tắc** lấy từ mã nguồn, **không** có dữ liệu thật và **không** thao tác được trên IMES. Tham số đầy đủ: [tool-catalog.md](./references/tool-catalog.md). Giải mã biểu thức, cờ và thao tác: [output-decoding-map.md](./references/output-decoding-map.md).

## 1. Gọi công cụ nào

Chốt tên chứng từ hoặc báo cáo trước, theo skill `imes-find-doctype`: các công cụ khác chỉ nhận đúng tên chuẩn. Sau đó gọi thẳng công cụ đúng mục đích.

| Cần biết | Công cụ |
|---|---|
| Tạo/sửa phiếu phải điền gì | `get_form_contract(doctype)`; một trường: thêm `fieldname`; cả trường không bắt buộc: `only_mandatory=false` |
| Trường tên gì, nằm ở đâu | `find_fields(query, doctype)` |
| Lọc danh sách, "các phiếu X có chứa Y" | `plan_list_query(doctype, conditions)` |
| Hai chứng từ nối với nhau thế nào | `find_join_path(from_doctype, to_doctype)` |
| Chứng từ này trỏ tới đâu, ai trỏ tới nó | `get_relations(doctype, direction)` |
| Vì sao bị chặn khi Lưu/Ghi sổ/Hủy | có câu lỗi trên màn hình: `find_error_source(message)`; muốn biết trước: `get_validation_rules(doctype, event)` |
| Bấm Ghi sổ/Hủy thì chứng từ nào thay đổi theo | `get_doc_interactions(doctype, event)` |
| Nút trên form, trường tự ẩn/hiện/khóa, vì sao ô chọn không ra giá trị | `get_client_rules(doctype)` |
| Các bước duyệt, ai được duyệt | `get_workflow_packet(doctype)` **và** nhìn trạng thái trên phiếu thật |
| Báo cáo nào có sẵn | `search_reports(keywords, doctype)` |
| Xử lý ngầm | `get_hook_chain(doctype, event)` |
| Phân vân nên hỏi tiếp công cụ nào | `get_doctype_context(doctype)`, xem `counts` |
| Hàm gọi được, mã nguồn | `get_doctype_apis`, `get_code_snippet`: chỉ khi các công cụ trên chưa đủ giải thích |

## 2. Đọc kết quả cho đúng

| Thấy | Hiểu là |
|---|---|
| `nextPage` | Còn trang. Chưa đọc hết thì không kết luận là không có |
| `found: false`, `noMatch`, danh sách trống kèm `note` | Không có **trong mã nguồn**, chưa chắc không có trên IMES |
| `warning` về *Base DocType JSON not synced* | Chỉ biết phần tùy biến. Danh sách trường, quy tắc và **cả bộ lọc** đều thiếu: kiểm tra trên màn hình thật |
| `isSubmittable: null` | Chưa biết, không phải "không". Xem form thật có nút Ghi sổ không |
| `fields[]` có `default` | IMES điền sẵn, chỉ cần kiểm tra lại |
| `setBySystem[]` | Hệ thống tự điền. Đừng hỏi người dùng |
| `conditionalMandatory` | Chỉ bắt buộc khi thỏa điều kiện. Đổi điều kiện sang lời nghiệp vụ |
| `hiddenMandatoryConflicts` | Vừa ẩn vừa bắt buộc: **không** bảo người dùng gõ vào, tìm trường khác làm nó tự điền |
| `childTables[]` có `reqd` | Phải có ít nhất một dòng; `mandatoryFields` là ô bắt buộc trên mỗi dòng |
| `rules[]` | Quy tắc **chặn**; chỉ `kind: "msgprint"` mới là lời nhắc |
| `events` | `validate` = Lưu; `before_submit`, `on_submit` = Ghi sổ hoặc bước duyệt cuối; `on_cancel` = Hủy |
| `withoutEvent`, `availableEvents` | Còn quy tắc chưa rõ lúc xảy ra; hỏi lại với một sự kiện trong danh sách |
| `interactions[]` | Xem `effect`: `create` tự tạo, `update` tự sửa, `delete` tự xóa phiếu khác; `read` chỉ đọc, bỏ qua. `condition` là khi nào xảy ra, `skippedIf` là khi nào **không** xảy ra. `inBackground`: chạy ngầm, kết quả hiện muộn hơn |
| `notFollowed[]` | Còn đoạn xử lý chưa lần theo được. Danh sách ảnh hưởng **chưa đủ**: ghi vào *Chưa kiểm tra được* |
| `forEveryDoctype`, `wildcardHandlers` | Còn quy tắc chung áp cho mọi loại phiếu, không nằm trong danh sách này |
| `buttons`, `linkFilter` | Nút riêng dạng `Nhóm > Nút`; lý do ô chọn không hiện giá trị cần tìm |
| `truncated: true` | Đã rút gọn. Lấy riêng từng trường bằng `fieldname` |

`vi` là nhãn dịch, đôi khi là bản dịch máy. Dùng `name` để xác định, dùng chữ trên màn hình khi trả lời người dùng.

## 3. Lọc danh sách với `plan_list_query`

Ví dụ *"các phiếu giao hàng có chứa mặt hàng ABC"*: `plan_list_query(doctype="Delivery Note", conditions=[{"field": "Item", "value": "ABC"}])`.

0. `complete: false`: không dùng `listUrl`. Trường có trên danh sách (công ty, ngày, tình trạng, bước duyệt) hoặc ở bảng mặt hàng (`<Loại phiếu> Item.item_code`) thì lọc thẳng theo skill `imes-read-screen`, đừng chọn trường gần giống ở bảng chi tiết.
1. `complete: true`: mở `listUrl` sau địa chỉ IMES, rồi **so bộ lọc đang hiện với ý người dùng**. Bộ lọc trạng thái mà nằm ở bảng chi tiết trong khi người dùng hỏi trạng thái của phiếu là sai, dù `complete: true`.
2. `choose`: có nhiều trường phù hợp. Chọn theo ý người dùng (thường là bảng có `tableRequired`), gọi lại với đúng `field` đó, kèm `alsoAdd` nếu có. Không phân biệt được thì hỏi.
3. `unresolved`: xem `similar`, hoặc dùng `find_join_path` khi hai chứng từ chỉ nối qua chứng từ thứ ba. Nhiều đường nối thì chọn đường khớp nghiệp vụ, không mặc định đường đầu tiên.
4. `distinct: true`: đếm theo **mã phiếu**, không đếm theo dòng.
5. Chỉ gồm liên kết **trực tiếp**. Ví dụ phiếu thanh toán lọc theo đơn mua sẽ thiếu các khoản trả qua hóa đơn; nói rõ giới hạn này.
6. `in` trên bảng chi tiết là chứa **ít nhất một** mã. Cần đủ **tất cả** thì lọc từng mã rồi lấy phần chung.

## 4. Không thấy không có nghĩa là không có

Quy trình duyệt, báo cáo, trường và tập lệnh có thể được cấu hình thẳng trên IMES. **Màn hình khác tri thức thì tin màn hình.** Không bao giờ kết luận "phiếu này không cần duyệt" chỉ từ tri thức: đọc trạng thái và nút trên phiếu thật.

## 5. Lượt gọi, lỗi và góp ý

- Mỗi lần gọi đều tính lượt: gộp từ khóa vào một lần tìm, dùng lại kết quả đã có trong cuộc trò chuyện.
- Lỗi thì nói bằng lời nghiệp vụ, rồi làm tiếp bằng cách đọc màn hình:
  - `401`: chưa kết nối, hết phiên hoặc khóa sai. Trên Claude thì mời người dùng kết nối lại ở phần Connectors và nhập mã đăng ký cùng tên trên trang của IMES, không dán mã hay khóa vào chat. `403 MCP_KEY_INACTIVE` / `MCP_KEY_REVOKED`: khóa tạm dừng hoặc đã thu hồi. `403 MCP_KEY_TENANT_MISMATCH`: khóa không khớp công ty (chỉ gặp ở địa chỉ kiểu cũ). Các lỗi `403`: liên hệ quản trị viên.
  - `429`: hết lượt, chờ theo `Retry-After`.
  - Chưa có snapshot: hệ thống tri thức chưa xuất bản lần đầu. Nói rõ, không tự bịa quy tắc.
- `wiki_feedback(target_ref, message, category, priority)`: chỉ khi màn hình thật khác tri thức và có ích cho đội vận hành. Không đưa dữ liệu khách hàng hay số tiền vào nội dung.

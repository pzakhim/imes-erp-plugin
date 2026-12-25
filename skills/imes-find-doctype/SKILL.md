---
name: imes-find-doctype
description: >-
  Use this skill before opening or querying anything, whenever the user names
  a document, list, or report in everyday words or an abbreviation (phiếu nhập
  kho, DO, lệnh sản xuất, công nợ...) and the exact ERP name is not already
  certain in this conversation. It decides which DocType or report is meant.
---

# Xác Định Đúng Chứng Từ / Báo Cáo Người Dùng Đang Nói Tới

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Không có bảng dịch sẵn. Bạn tự suy nghĩ tên có khả năng đúng, dùng công cụ để kiểm chứng, và hỏi người dùng khi còn mơ hồ. Đi lần lượt các bước, **dừng ngay khi đã chắc**.

## Bước 1 — Hiểu câu nói, nghĩ ra 2–4 tên tiếng Anh
- Ghi nhớ có sẵn từ này do **chính người dùng xác nhận** thì dùng luôn cho việc chỉ xem, và nhắc tên phiếu đã hiểu. Việc thay đổi dữ liệu thì nêu tên phiếu trong bảng xác nhận như thường.
- Suy từ nghiệp vụ, không dịch từng chữ. Tên chuẩn của ERPNext/Frappe là tiếng Anh; tên màn hình riêng của công ty cũng thường là tiếng Anh.
- Một cách gọi có thể ứng với nhiều chứng từ. *"Phiếu nhập kho"* có thể là hàng mua về (`Purchase Receipt`) hoặc nhập/chuyển nội bộ (`Stock Entry`): đưa cả hai vào tìm.
- Mở rộng chữ viết tắt thành tên đầy đủ trước khi tìm. Cùng chữ viết tắt mỗi công ty hiểu khác nhau, nên coi đó là phỏng đoán.
- Dùng cả ngữ cảnh: người dùng làm bộ phận nào, vừa nhắc chứng từ gì, đang mở màn hình nào.
- Có chứng từ là *loại* của chứng từ khác, không có tên riêng: hàng trả lại thường là phiếu giao hàng hoặc hóa đơn có đánh dấu trả hàng.

## Bước 2 — Tìm qua MCP, một lần gọi cho mọi tên (tối đa 8 từ khóa)
- Chứng từ, danh mục: `search_doctypes(keywords=["Purchase Receipt", "Stock Entry"])`
- Báo cáo: `search_reports(keywords=["Accounts Payable", "công nợ phải trả"])`, hoặc `search_reports(doctype="...")` để liệt kê báo cáo của một chứng từ. Với báo cáo nên thử thêm từ khóa tiếng Việt.

| `match` | Nghĩa | Được làm gì |
|---|---|---|
| `exact` | Có thật tên hoặc nhãn này | Tên có thật, nhưng vẫn phải đúng **ý người dùng** |
| `partial` | Trùng một số từ | Chỉ là gợi ý; dùng để nhận ra tên thật |
| `similar` | Gần giống chữ hoặc trùng chữ cái đầu | Như trên |

- Danh sách trả về cũng là gợi ý để nghĩ lại: thấy tên hợp lý hơn thì chọn tên đó. Không ra thì thử thêm **một** lượt từ khóa khác rồi chuyển bước 4.
- `childTable: true` là bảng dòng chi tiết nằm trong chứng từ khác, không phải chứng từ để mở hay tạo.
- `noMatch` hoặc không có kết quả **không có nghĩa là hệ thống không có**: MCP chỉ biết phần nằm trong mã nguồn.

- **Báo cáo thì luôn tìm thêm trên IMES (bước 4), kể cả khi đã có `exact`**: báo cáo riêng của công ty thường không có trong MCP và hay là cái người dùng quen dùng. Có cả hai thì ưu tiên báo cáo riêng khớp lời người dùng, và nói rõ còn báo cáo chuẩn.
- `vi` hay là bản dịch máy sai nghĩa. Dùng `name` để hiểu, không loại ứng viên chỉ vì `vi` lạ.

## Bước 3 — Đối chiếu khi có từ hai ứng viên
Gọi `get_doctype_context(doctype)` cho tối đa 2–3 ứng viên và so `module`, `childTables`, `isSubmittable`, `parents` với việc người dùng muốn làm. Bỏ qua bước này nếu ngữ cảnh đã rõ.

## Bước 4 — Tìm trên IMES khi MCP không có hoặc còn mơ hồ
Chỉ xem, không tạo hay sửa gì:
1. Mở IMES bằng trình duyệt. Nếu gặp trang đăng nhập thì dừng, mời người dùng tự đăng nhập.
2. Gõ vào ô tìm kiếm ở đầu trang rồi đọc danh sách gợi ý, **không bấm mục "New ..."**:
   - Chứng từ: gõ tên tiếng Anh gần đúng. Ô này chịu được sai chính tả nhưng không hiểu từ đồng nghĩa. Nếu tài khoản dùng giao diện tiếng Việt thì thử cả tiếng Việt.
   - Báo cáo: thử cả tiếng Việt; báo cáo riêng của công ty thường đặt tên tiếng Việt.
   - Gõ tiếng Việt không ra thì chưa kết luận được gì; thử tên tiếng Anh.
   - Không gõ chữ viết tắt 2–3 ký tự: kết quả rất nhiễu.
3. Chưa ra thì xem menu bên trái đúng phân hệ, hoặc mở danh sách ứng viên và nhìn vài dòng xem có đúng loại phiếu người dùng mô tả.

Ô tìm kiếm chỉ hiện mục tài khoản đó được xem. Không thấy có thể do thiếu quyền; hãy nói đúng như vậy.

## Bước 5 — Hỏi người dùng
Khi vẫn còn từ hai cách hiểu, hỏi **một câu**, đưa 2–3 lựa chọn, mỗi lựa chọn nói rõ dùng để làm gì:

> "Phiếu nhập kho" ở đây là **nhận hàng mua từ nhà cung cấp**, hay **nhập/chuyển kho nội bộ**?

## Khi nào được coi là chắc
- **Đủ chắc:** đúng một ứng viên có tên thật (`exact`, hoặc nhìn thấy trên IMES) và hợp với việc người dùng muốn làm. Làm tiếp, và nhắc tên chứng từ đã hiểu trong câu trả lời để người dùng kịp sửa.
- **Chưa chắc:** hai ứng viên trở lên đều hợp lý, hoặc chỉ có `partial`/`similar` mà bạn không chắc đó là thứ người dùng nói.
- Việc chỉ xem: được chọn ứng viên hợp lý nhất nếu nói rõ mình đang hiểu thế nào.
- **Tạo, sửa, ghi sổ, duyệt, hủy, xóa: không bao giờ làm khi còn chưa chắc.** Hỏi trước.
- Đã chốt thì dùng lại trong cả cuộc trò chuyện, không tìm lại.
- Các công cụ khác chỉ nhận **đúng tên chuẩn**. Truyền sai sẽ nhận `found: false` kèm `suggestions`; đó cũng chỉ là gợi ý.

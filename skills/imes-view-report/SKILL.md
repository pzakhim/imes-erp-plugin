---
name: imes-view-report
description: >-
  Use this skill whenever the user wants figures from an IMES ERP report, such
  as receivables, payables, stock on hand, sales, or profit (công nợ, tồn kho,
  doanh thu, lãi lỗ...), or when an opened report is empty, stale, or still
  running. It covers filters, generating, reading totals, and stating the scope.
---

# Xem Báo Cáo Và Đọc Đúng Số

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Số sai còn tệ hơn không có số. Mỗi con số trả lời phải kèm: **báo cáo nào, công ty nào, khoảng ngày nào, tính lúc nào**.

## Bước 1 — Chọn báo cáo
Theo skill `imes-find-doctype`: tìm bằng `search_reports` **và** ô tìm kiếm trên IMES, vì báo cáo riêng của công ty thường không có trong MCP. Còn hai báo cáo đều hợp lý thì hỏi người dùng quen dùng cái nào.

Menu bên trái có thể có mục **Báo cáo** gom sẵn các báo cáo công ty hay dùng; xem ở đó khi ô tìm kiếm không ra.

Câu hỏi chỉ cần **danh sách phiếu** thì dùng danh sách, không cần báo cáo.

## Bước 2 — Mở và đặt bộ lọc
1. Mở từ ô tìm kiếm, hoặc `<ERP_URL>/app/query-report/<Tên báo cáo>`.
2. Đọc **mọi** bộ lọc đang có sẵn. IMES tự điền công ty mặc định và khoảng ngày; giá trị đó có thể không phải điều người dùng hỏi.
3. Đặt lại theo câu hỏi. Thứ tự: công ty, ngày, rồi mới tới bộ lọc khác. Ô liên kết thì gõ, chờ gợi ý, chọn đúng dòng.
4. Người dùng không nói rõ:
   - **Khoảng ngày**: nếu câu nói đã ngụ ý (*"tháng này"*, *"đến hôm nay"*) thì dùng luôn. Không ngụ ý gì thì dùng giá trị sẵn có và nói rõ, trừ khi khác khoảng ngày sẽ khác hẳn câu trả lời.
   - **Công ty**: hệ thống có nhiều công ty thì dùng công ty đang chọn và nói rõ. Ô trên cùng có thể chỉ ghi tên viết tắt; bộ lọc cần tên công ty đầy đủ. Đặt công ty trong bộ lọc của báo cáo; không đổi ô công ty ở thanh trên cùng.
   - **Công ty đang chọn là công ty mẹ của tập đoàn**: có báo cáo tự gộp các công ty con, có báo cáo trả về trống vì chứng từ nằm ở công ty con. Trống thì **không kết luận là không có số**. Hỏi người dùng cần công ty nào; nếu họ muốn toàn tập đoàn thì xem từng công ty con, báo từng dòng, và nói rõ tổng là tự cộng, chưa loại giao dịch nội bộ.

## Bước 3 — Cho báo cáo chạy
| Màn hình | Nghĩa | Làm gì |
|---|---|---|
| "Please set filters" | Còn thiếu bộ lọc | Điền bộ lọc còn trống, kể cả khi ô không có dấu sao |
| Trống, có nút **Generate New Report** | Báo cáo tính sẵn, chưa có kết quả cho bộ lọc này | Đặt bộ lọc xong thì bấm nút. Nút này chỉ xếp hàng tính toán, không sửa dữ liệu nghiệp vụ |
| "This report was generated …" / "snapshot report" | Số đã tính từ trước | Dùng được, nhưng **phải nói thời điểm tính**. Cần số mới thì Generate lại |
| "Reports already in Queue" | Đã có lượt tính cùng bộ lọc đang chờ | Chờ lượt đó. Không chọn "Delete and Generate New" hay "Proceed Anyway" khi người dùng chưa đồng ý |
| "Nothing to show" | Chạy xong, không có dòng nào | Kiểm tra lại công ty (nhất là công ty mẹ) và ngày, rồi mới nói là không có dữ liệu |
| "… render failed" hoặc lỗi khác | Kết quả cũ hỏng hoặc báo cáo lỗi | Đóng thông báo, Generate lại **một lần**. Vẫn lỗi thì báo người dùng nguyên văn |

- **Báo cáo nặng thì thu hẹp trước khi chạy** (một công ty, khoảng ngày ngắn). Báo cáo chạy quá khoảng 15 giây có thể bị IMES tự chuyển sang kiểu tính sẵn **cho mọi người dùng**, và tài khoản thường không đổi lại được. Thấy chuyện đó xảy ra thì báo người dùng.
- Chỉ bấm Generate **một lần** cho mỗi bộ lọc. Báo cáo nặng có thể mất vài phút: nói cho người dùng biết đang chờ, tải lại trang để xem, không bấm liên tục.
- Người dùng yêu cầu chỉ xem, không bấm gì: dừng ở đây và nói cần bấm Generate mới có số.
- Đổi bộ lọc thì số cũ hết đúng. Chờ bảng tải lại rồi mới đọc.

**Hỏi "từng công ty":** lấy danh sách công ty một lần, rồi mở báo cáo cho từng công ty bằng đường dẫn có sẵn bộ lọc (`?company=<tên>&report_date=<năm-tháng-ngày>`), gộp nhiều lượt mở trong một đợt. Tên khách trùng hoặc gần trùng tên công ty trong danh sách thì xếp là nội bộ, và nói rõ đó là suy ra từ tên. Không cộng thành một số nếu chưa loại phần đó.

## Bước 4 — Đọc số
- Bảng chỉ vẽ những dòng đang thấy. **Không tự cộng từ các dòng trên màn hình.** Lấy ở dòng tổng cuối bảng hoặc các ô tóm tắt phía trên.
- Không có dòng tổng: lọc hẹp đến khi thấy hết mọi dòng rồi cộng, và nói rõ là tự cộng.
- Báo cáo dạng cây hoặc có nhóm: dòng nhóm đã gồm dòng con, cộng cả hai là gấp đôi.
- Xem tên cột trước khi lấy số: *phát sinh* khác *còn lại*, *số lượng* khác *giá trị*, tiền công ty khác tiền giao dịch.
- Tổng của các dòng khác đơn vị tính, hoặc tổng của cột đơn giá, không có nghĩa. Không đưa ra như kết quả.
- Số âm có thể là đúng (trả trước, trả hàng). Nêu ra, không tự bỏ dấu.
- Số bằng 0 hoặc lệch hẳn so với điều người dùng vừa nói: kiểm tra lại bộ lọc trước khi trả lời.

## Bước 5 — Trả lời
1. Con số chính.
2. Phạm vi: tên báo cáo, công ty, khoảng ngày, thời điểm tính.
3. Tối đa 5–6 dòng đáng chú ý nhất.
4. Điều chưa chắc: bộ lọc tự chọn, số tự cộng, báo cáo tính từ hôm trước.

Không tải file về máy hoặc gửi email báo cáo khi người dùng chưa yêu cầu. Không bấm **Customize**, **Set Chart**, **Edit** hay lưu lại bộ lọc vì sẽ đổi cấu hình của báo cáo.

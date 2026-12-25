# Playbook Thao Tác Giao Diện Frappe / IMES ERP Desk

## 1. Quy Tắc Đường Dẫn (URL Slugs)
- Danh sách chứng từ (List View): `<ERP_URL>/app/<kebab-case-doctype>`
  - Ví dụ: `Purchase Order` -> `/app/purchase-order`, `Payment Entry` -> `/app/payment-entry`, `Stock Entry` -> `/app/stock-entry`.
- Chi tiết chứng từ có sẵn: `<ERP_URL>/app/<kebab-case-doctype>/<TEN-CHUNG-TU>`
- Form mới, trống: `<ERP_URL>/app/<kebab-case-doctype>/new`. Tạo từ phiếu nguồn thì theo đường tạo của skill `imes-create-document`.
- Báo cáo: `<ERP_URL>/app/query-report/<URL-encoded Report Name>`; cách chạy và đọc số theo skill `imes-view-report`

## 2. Mẹo Xử Lý Các Thành Phần Đặc Thù Trên Frappe Desk

| Thành phần UI | Cách thao tác đúng để tránh lỗi |
|---|---|
| **Link Field (Ô tìm kiếm liên kết)** | Click vào ô, gõ mã hoặc tên -> chờ 0.5–1.5s cho danh sách dropdown `.awesomplete ul li` hiện ra -> click đúng item khớp (tránh các mục `+ Create a new ...` hoặc `Advanced Search`). Sau khi chọn, chờ hệ thống chạy xong `fetch_from` (các ô tự điền bên dưới). |
| **Child Table (Bảng chi tiết)** | Cuộn tới bảng -> bấm **Add Row / Thêm dòng**. Với các ô quan trọng (Item Code, Qty, Rate, Warehouse), bấm mở rộng dòng (icon bút chì) hoặc click trực tiếp vào từng ô trong lưới. Sau khi sửa Qty/Rate, click ra ngoài ô để trigger tính lại tổng tiền & thuế. |
| **Select / Date / Checkbox** | Với ô ngày, nhập đúng định dạng hiển thị của hệ thống (hoặc mở datepicker). Với Checkbox, kiểm tra lại `conditionalMandatory` của `get_form_contract` vì tích chọn có thể làm xuất hiện thêm trường bắt buộc mới. |
| **Custom Buttons (`buttons` của `get_client_rules`)** | Các nút nghiệp vụ thường nằm trong nhóm dropdown trên thanh trên cùng của form như **Create / Tạo**, **View / Xem**, **Get Items From / Lấy mặt hàng từ**. Menu **Actions / Thao tác** chứa hành động duyệt. Cửa sổ hẹp thì các nhóm này dồn vào menu **"…"**; nới rộng cửa sổ nếu không thấy nút. |
| **List View Filters** | Mở thẳng `listUrl` của `plan_list_query` là nhanh nhất. Các ô ở thanh lọc ngang đầu danh sách ứng với `availableFilters`. Nếu cần lọc trường không có sẵn trên thanh ngang, bấm nút **Filter / Bộ lọc** (`+ Add a Filter`), chọn đúng trường -> toán tử (`=`, `!=`, `Like`, `Between`, `In`) -> **Apply**. |
| **Modal Thông Báo / Hộp Thoại Lỗi** | Khi Frappe bật `.modal-dialog` (`Message`, `Error`, `Confirm`), đọc toàn bộ nội dung chữ trong modal trước khi đóng. Với hộp thoại `Confirm` cho hành động **Submit / Cancel / Delete**, chỉ bấm **Yes / Có** khi đã có xác nhận từ người dùng. |

## 3. Chiến Lược Khi Thao Tác Số Lượng Lớn Hoặc Bị Chậm
- Nếu người dùng cần tạo chứng từ kế thừa từ chứng từ trước (ví dụ từ *Đơn mua hàng* -> *Phiếu nhập kho* hoặc *Hóa đơn mua hàng*), dùng nút trên chứng từ gốc theo skill `imes-create-document`. Nút **Create** thường mở form chưa lưu, nhưng có nút lưu ngay.
- Sau khi bấm **Save / Lưu**, chờ nhãn **Not Saved / Chưa lưu** biến mất và URL đổi từ `new-...` sang mã chứng từ thật trước khi đọc mã phiếu trả về cho người dùng.

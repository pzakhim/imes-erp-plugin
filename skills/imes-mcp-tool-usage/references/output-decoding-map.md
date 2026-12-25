# Bảng Giải Mã Chi Tiết Output Từ `imes-knowledge` MCP

## 1. Giải Mã Biểu Thức Điều Kiện Frappe (`dependsOn`, `mandatoryDependsOn`, `readOnlyDependsOn`, `condition`)

| Mẫu biểu thức trong MCP JSON | Ý nghĩa thực tế khi giải thích cho người dùng |
|---|---|
| `eval:doc.is_subcontracted==1` hoặc `eval:doc.is_return` | Khi tích chọn ô tương ứng (ví dụ: *Gia công ngoài*, *Phiếu trả hàng*) |
| `eval:!doc.is_local` hoặc `eval:doc.docstatus==0` | Khi chứng từ chưa ghi sổ (đang ở bản nháp) hoặc không phải nội địa |
| `eval:doc.payment_type=='Pay'` | Khi chọn loại giao dịch là *Chi tiền* |
| `eval:in_list(['A', 'B'], doc.status)` | Khi trạng thái thuộc một trong các giá trị A hoặc B |
| `eval:doc.grand_total > 10000000` | Khi tổng giá trị chứng từ lớn hơn 10.000.000 |
| `doc.company` (không có `eval:`) | Khi trường Công ty đã được chọn (có giá trị) |

> Luôn tra `label` của các trường được nhắc tới trong `eval:doc.<fieldname>` (từ `fields[]` hoặc `get_form_contract(fieldname=...)`) để đổi sang tên tiếng Việt dễ hiểu trên màn hình.

## 2. Giải Mã Cờ Thuộc Tính Trường (`fields[]`)

| Key trong JSON MCP | Ý nghĩa hệ thống | Ý nghĩa hướng dẫn người dùng |
|---|---|---|
| `reqd: true` | Bắt buộc nhập | Bắt buộc điền trước khi lưu |
| `hidden: true` | Đang bị ẩn mặc định | Không hiển thị trên màn hình (trừ khi điều kiện mở) |
| `readOnly: true` | Chỉ đọc | Hệ thống tự điền/tính, người dùng không tự sửa trực tiếp |
| `default` | Giá trị mặc định | Hệ thống điền sẵn giá trị này khi tạo mới |
| `fieldtype: "Link"` + `options` | Liên kết tới DocType `options` | Phải chọn từ danh sách có sẵn của mục `options` |
| `fieldtype: "Select"` + `options` | Danh sách thả xuống cố định | Chọn đúng một trong các lựa chọn cho phép |
| `fieldtype: "Table"` | Bảng chi tiết (Child Table) | Bảng danh sách nhiều dòng (thường phải có ít nhất 1 dòng) |
| `filter: true` (từ `find_fields`) | Hiện trên thanh lọc nhanh | Có thể lọc trực tiếp ở đầu màn hình Danh sách |
| `column: true` (từ `find_fields`) | Cột hiển thị ngoài Danh sách | Thông tin này nhìn thấy ngay ngoài bảng tổng hợp |

## 3. Giải Mã `docstatus` & Trạng Thái Quy Trình

| `doc_status` (trong Workflow) / `docstatus` | Tên hiển thị cho người dùng | Quyền thao tác hợp lệ |
|---|---|---|
| `0` | **Bản nháp (Draft)** | Có thể sửa, thêm dòng, xóa hoặc gửi duyệt/ghi sổ |
| `1` | **Đã ghi sổ (Submitted)** | Đã có hiệu lực kế toán/kho; không sửa hay xóa thẳng. Muốn đổi nội dung: tìm **nút thay đổi riêng** trên phiếu trước; **Hủy** rồi **Điều chỉnh** là cách cuối |
| `2` | **Đã hủy (Cancelled)** | Không còn hiệu lực; có thể **Điều chỉnh** tạo bản mới kế thừa hoặc xóa nếu chưa liên kết khóa sổ |

## 4. Giải Mã `interactions[].operation` (`get_doc_interactions`)

Có `effect` (`create`, `update`, `delete`, `read`) thì tin `effect`; `operation` chỉ là cách viết trong mã, ví dụ `get_doc` vẫn có thể là tạo mới.

| Giá trị `operation` | Diễn giải nghiệp vụ |
|---|---|
| `get_doc` / `db.get_value` | Hệ thống đọc dữ liệu tham chiếu từ chứng từ liên quan để kiểm tra điều kiện (vd: kiểm tra số lượng còn lại trên Đơn đặt hàng) |
| `new_doc` | Hệ thống có thể tự sinh chứng từ mới liên kết khi thực hiện bước này |
| `db.set_value` / `update` | Hệ thống tự cập nhật trạng thái hoặc số lượng/tỷ lệ đã xử lý trên chứng từ liên quan |

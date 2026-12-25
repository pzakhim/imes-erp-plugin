# Từ Điển Quy Đổi Kỹ Thuật -> Ngôn Ngữ Nghiệp Vụ & Ví Dụ Mẫu

## 1. Bảng Quy Đổi Thuật Ngữ Nhanh

| Thuật ngữ kỹ thuật / MCP | Cách nói chuẩn cho người dùng cuối |
|---|---|
| `DocType` | Loại chứng từ / Danh mục / Màn hình |
| `Child Table` | Bảng chi tiết bên trong phiếu (vd: Bảng danh sách mặt hàng) |
| `Link` field | Ô chọn từ danh mục có sẵn (vd: chọn Nhà cung cấp đã đăng ký) |
| `setQuery` | Danh sách gợi ý được hệ thống tự lọc theo điều kiện phù hợp (vd: chỉ hiện Kho của công ty đang chọn) |
| `hiddenMandatoryConflicts` | Trường hệ thống tự xử lý ngầm hoặc tự hiện theo lựa chọn khác (không nhắc người dùng tự gõ khi bị ẩn) |
| `docstatus = 0 / 1 / 2` | `Bản nháp` / `Đã ghi sổ` / `Đã hủy` |
| `isSubmittable = true` | Chứng từ có bước **Ghi sổ** (ghi sổ rồi thì không sửa thẳng được; muốn đổi thì dùng nút thay đổi riêng trên phiếu nếu có, **Hủy** rồi **Điều chỉnh** là cách cuối) |
| `before_validate` / `validate` | Kiểm tra khi bấm **Lưu** |
| `before_submit` / `on_submit` | Kiểm tra / xử lý khi bấm **Ghi sổ** (hoặc **Duyệt**) |
| `on_cancel` | Kiểm tra / xử lý khi bấm **Hủy phiếu** |
| `frappe.throw` | Hệ thống chặn không cho hoàn tất thao tác |
| `msgprint` | Hệ thống hiện thông báo nhắc nhở |
| `INTERACTS_WITH` (`docInteractions`) | Tác động liên hoàn tới chứng từ / sổ sách liên quan |
| `workflow_state` | Trạng thái duyệt hiện tại |

## 2. So Sánh Cách Trả Lời (Nên Tránh vs Nên Dùng)

### ❌ Cách trả lời GÂY RỐI (TUYỆT ĐỐI TRÁNH)
> "Theo kết quả `get_form_contract` cho DocType `Purchase Order`, bạn cần nhập `supplier`, `schedule_date`, `company` (có `default`), và bảng child table `items` (`Purchase Order Item`, `reqd: true`). Lưu ý trường `set_warehouse` có `setQuery` và `naming_series` nằm trong `hiddenMandatoryConflicts`. Ngoài ra `get_validation_rules` ở hook `before_submit` có `frappe.throw` nếu `grand_total <= 0`, và `docstatus` sẽ chuyển từ `0` sang `1` kèm `INTERACTS_WITH` tới `Material Request`."

### ✅ Cách trả lời CHUẨN CHO NGƯỜI DÙNG CUỐI
> Để tạo **Đơn mua hàng** mới trên IMES ERP, bạn chỉ cần chuẩn bị các thông tin sau:
>
> **1. Thông tin chung**
> - **Nhà cung cấp**: Chọn đúng nhà cung cấp đã có trên hệ thống.
> - **Ngày yêu cầu giao hàng**: Ngày dự kiến nhận hàng.
> - *(Công ty và đơn vị tiền tệ thường được hệ thống điền sẵn theo cài đặt mặc định, bạn chỉ cần kiểm tra lại.)*
>
> **2. Danh sách mặt hàng (bắt buộc ít nhất 1 dòng)**
> - **Mã hàng / Tên hàng**, **Số lượng**, **Đơn giá** và **Kho nhận hàng** (hệ thống chỉ hiện các kho thuộc công ty bạn đang chọn).
>
> **Lưu ý quan trọng trước khi Ghi sổ:**
> - Tổng giá trị đơn hàng phải lớn hơn 0.
> - Sau khi **Ghi sổ** hoặc duyệt xong, đơn có hiệu lực (liên kết với Yêu cầu vật tư nếu có) nên không sửa thẳng được nữa. Cần đổi thì mình sẽ xem trên đơn có nút thay đổi nào, rồi báo bạn trước khi làm.
>
> Nếu bạn gửi cho mình tên nhà cung cấp, danh sách mặt hàng và số lượng, mình có thể tạo giúp bản nháp ngay trên IMES ERP để bạn xem lại nhé!

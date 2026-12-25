---
name: imes-read-form
description: >-
  Use this skill before creating or editing any IMES ERP record, or when the
  user asks what information a form needs. It reads the real form open in the
  browser to get mandatory fields, conditional fields, allowed choices, current
  values and available buttons, without saving anything.
---

# Đọc Form Thật Trên IMES

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Ô nào bắt buộc có thể được cấu hình thẳng trên IMES, nên tri thức từ mã nguồn thường thiếu. Form thật là nguồn đúng.

## 1. Mở form
- Tạo mới, lúc chuẩn bị: mở **form trống** `<ERP_URL>/app/<ten-loai-phieu>/new`. **Không chọn mặt hàng, không lấy hàng từ phiếu khác**: IMES có thể ghi bảng giá ngay lúc đó.
- Sửa: mở đúng phiếu, so mã trên trang.
- Sau khi người dùng đã đồng ý: mở theo đường tạo của skill `imes-create-document`, điền xong thì đọc lại.
- Chưa bấm Lưu thì chưa có phiếu mới, nhưng **không có nghĩa là chưa có gì thay đổi**. Thấy thông báo kiểu *"… updated"* thì dừng và báo lại. Đọc xong không dùng thì rời trang, không lưu.

## 2. Đọc bằng đoạn lệnh có sẵn
Trình duyệt chạy được lệnh thì chạy **nguyên văn** [read-form.js](./references/read-form.js). Đoạn này chỉ đọc. Không tự viết lệnh khác và không sửa nó: lệnh trong trình duyệt có thể ghi dữ liệu mà không qua bước xác nhận nào.

| Kết quả | Nghĩa |
|---|---|
| `missing_now` | Ô bắt buộc đang trống và đang hiện. Đây là phần phải hỏi |
| `required: now` | Bắt buộc ngay |
| `required: after_first_save` | Chỉ bắt buộc từ lần lưu sau. **Hỏi luôn từ đầu** |
| `required: only_if …` | Bắt buộc khi chọn ô khác. Xét theo điều người dùng muốn |
| `required: unknown` | Không tính được điều kiện, phải nhìn trên màn hình |
| `hidden: true` | Đang ẩn: không hỏi người dùng. Đọc lại sau khi điền các ô chính vì có thể hiện ra |
| `choose_from` / `choices` | Danh mục hoặc các lựa chọn được phép |
| `tables[].missing_in_rows` | Ô còn thiếu ở từng dòng |
| `read_only: true` | IMES tự tính, không hỏi |
| `approval` | Bước duyệt hiện tại và hành động tài khoản này làm được |
| `filled` | Các ô đang hiện đã có giá trị, dùng làm giá trị cũ khi sửa |
| `tables[].values` | Mặt hàng, số lượng, giá của từng dòng |
| `buttons` | Nút đang có; dạng *Nhóm > Nút* là nằm trong menu |
| `last_changed` | Thời điểm sửa cuối, dùng để biết có ai vừa sửa không |

**Đọc lại** sau khi chọn công ty, đối tác, loại giao dịch, hoặc sau khi lấy mặt hàng từ phiếu khác: danh sách ô bắt buộc có thể đổi.

## 3. Khi không chạy được lệnh
Mở từng tab và phần thu gọn, ghi lại ô có dấu sao đỏ; mở một dòng của bảng chi tiết để xem ô bắt buộc trong dòng. Cách này không thấy trước ô chỉ bắt buộc từ lần lưu sau.

## 4. Gộp với tri thức IMES
Gọi `get_form_contract` và `get_validation_rules` để biết thêm quy tắc chỉ kiểm tra khi Lưu. Khác nhau thì tin form thật.

Vẫn có quy tắc chỉ lộ ra **khi bấm Lưu**, ví dụ hàng tồn kho phải có kho. Vì vậy:
- Ô bắt buộc đang trống mà ẩn vẫn có thể làm Lưu thất bại. Ghi vào *Chưa kiểm tra được*.
- Phiếu có mặt hàng thì luôn hỏi kho nếu ô kho đang trống.
- Không nói "đã đủ thông tin chắc chắn lưu được"; nói "đã đủ các ô bắt buộc mình đọc được".

## 5. Trả về
Dùng nhãn trên màn hình, không dùng tên ô kỹ thuật. Chia ba nhóm: **cần người dùng cung cấp**, **IMES đã điền sẵn** (kèm giá trị để người dùng kiểm tra), **chỉ cần trong trường hợp…**

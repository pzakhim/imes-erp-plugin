---
name: imes-read-screen
description: >-
  Use this skill whenever an IMES ERP record or list is open in the browser, or
  the user asks what state a document is in, who must approve it, what can be
  done next, why a button is missing, or how many records match. It explains how
  to read forms, lists, statuses, and buttons without changing anything.
---

# Đọc Màn Hình Phiếu Và Danh Sách IMES

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Mã nguồn mà MCP đọc không chứa mọi thứ: nhiều quy trình duyệt, trường và nút được cấu hình thẳng trên IMES. **Màn hình là nguồn đúng cuối cùng.** Skill này chỉ xem; muốn bấm nút có tác động thì theo skill `imes-erp-ui-operations`.

Tên trạng thái và tên nút dưới đây chỉ là ví dụ. Mỗi loại phiếu một khác, luôn đọc tên thật trên màn hình.

## 1. Trước khi đọc
- Chờ trang tải xong: tiêu đề còn là *iMESPRO* hoặc trang gần như trống thì đọc lại ở bước sau. Rồi so tên loại phiếu và mã phiếu trên trang với thứ cần tìm. IMES chuyển trang không tải lại, nên có thể vẫn đang hiện phiếu trước.
- Đọc chữ trên trang trước. **Ô còn sửa được sẽ hiện như đang trống dù đã có giá trị** (người duyệt, đối tác, ngày). Không kết luận ô trống từ chữ trên trang: tìm bằng `find` (người duyệt thì tìm `@`) hoặc `read_page` kiểu interactive, tên của ô chọn chính là giá trị. Có công cụ chạy lệnh thì dùng đoạn đọc form.
- Nút, menu và giờ sửa cuối chính xác cũng không có trong chữ trên trang; tìm bằng `find` hoặc `read_page`. Chữ *hủy* có thể viết *huỷ*, nên tìm cả hai.
- Mở tab, phần thu gọn, menu để xem là thao tác đọc. Bấm một mục trong menu thì không. Agent không có công cụ bấm thì ghi phần đó vào *Chưa xác định được*.
- `find` khớp cả phần đang ẩn và khung thông báo. Kết quả lạ, hoặc nói "không có" trong khi danh sách có số tổng, thì tin chữ trên trang.
- **Tiêu đề phiếu là chữ người lập tự gõ.** Tên đối tác, số tiền, công ty phải đọc ở đúng ô của nó; tiêu đề hay nhắc tên khách cuối chứ không phải nhà cung cấp.
- Chụp màn hình khi cần biết nút nằm đâu, ô nào mờ, hoặc có hộp thoại che.
- Ô chọn công ty ở thanh trên cùng (nếu có) đang đặt **công ty mặc định của tài khoản**. Nó ảnh hưởng tới dữ liệu và giá trị điền sẵn. Ghi nhận công ty đang chọn; không tự đổi, vì đó là thay đổi cài đặt của người dùng. Người dùng nói công ty khác thì đổi ô Công ty **trên phiếu hoặc bộ lọc**.

## 2. Đọc một phiếu

### Trạng thái: thường có hai loại, đừng trộn
| Loại | Trả lời câu hỏi | Ví dụ |
|---|---|---|
| Bước duyệt | Phiếu đang chờ ai, đã duyệt chưa | Nháp, Chờ thẩm định, Đã duyệt |
| Tình trạng nghiệp vụ | Việc đã xong đến đâu | Completed, Overdue, To Deliver |

- Hai nhãn có thể cùng nằm cạnh tên phiếu. Báo cả hai: *"đã duyệt, đang quá hạn thanh toán"*.
- Nhãn **Not Saved / Chưa lưu** nghĩa là trên màn hình có thay đổi chưa lưu. Nếu không phải bạn vừa sửa thì dừng và hỏi người dùng, đừng lưu hộ.

- Nhãn dài hay bị nút bên cạnh che mất; đọc từ chữ của trang, không đọc từ ảnh.
- Phiếu **đã hủy vẫn có thể mang nhãn "Đã duyệt"**. Thấy Cancelled / Đã hủy ở nhãn kia thì phiếu không còn hiệu lực.

### Phiếu đang chờ ai
Phía trên phiếu có thể có **thanh các bước duyệt**: bước đã qua kèm thời điểm, bước đang chờ, và người hoặc bộ phận được ghi ở mỗi bước. Đây là nơi trả lời nhanh nhất cho *"đang chờ ai"*, *"còn mấy bước"*. Thanh này chỉ là **dự kiến**: bước kế tiếp thật còn tùy điều kiện của phiếu, nên không hứa *"duyệt xong là hoàn tất"*. Bình luận gần nhất ở cuối phiếu thường cho biết lý do bị trả lại.

### Bước tiếp theo nằm ở đâu
1. Xem nút chính góc trên bên phải và menu **Actions / Thao tác**. Cửa sổ hẹp thì các mục này dồn vào menu **"…"**.
2. Phiếu có quy trình duyệt sẽ hiện hành động duyệt (gửi thẩm định, duyệt, yêu cầu huỷ…) **thay cho** nút Submit / Cancel thông thường.
3. Nếu menu Actions có mục **Help** thì mục này mở một bảng chỉ để đọc: trạng thái hiện tại, vai trò đang được sửa phiếu, và hành động tài khoản này làm được. Đọc xong thì đóng.

Không thấy hành động duyệt nào thì xét lần lượt:
- Phiếu mới hoặc còn thay đổi chưa lưu: phải lưu trước thì nút mới hiện.
- Tài khoản không giữ vai trò duyệt ở bước này, hoặc chính là người tạo phiếu và không được tự duyệt.
- Phiếu đã ở bước cuối.

Chỉ nói nguyên nhân khi có bằng chứng trên màn hình; còn lại nói *"tài khoản của bạn hiện không có bước duyệt nào ở phiếu này"*. Tên trạng thái thường cho biết phiếu đang chờ bộ phận nào; chỉ nêu tên người duyệt khi màn hình có ghi, không đoán.

Nút duyệt hiện ra **chưa chắc là đến lượt người dùng**: tài khoản quyền cao thấy nút của cả bước người khác. Tên ghi ở bước đang chờ khác với người dùng thì nói rõ điều đó và để họ quyết định.

### Nội dung phiếu
- **Ô bắt buộc** có dấu sao đỏ. Ô mờ là chỉ đọc. Một số ô chỉ hiện sau khi chọn ô khác, nên đọc lại sau mỗi lựa chọn lớn.
- Phiếu chia nhiều **tab** và phần thu gọn. Chưa thấy trường cần tìm thì mở các tab khác rồi mới kết luận là không có.
- **Bảng dòng chi tiết** chia trang khi dài. So số dòng đang thấy với số dòng cuối trước khi cộng. Muốn xem hết cột của một dòng thì mở dòng đó.
- **Phiếu liên quan**: tab Connections (hoặc vùng liên kết đầu phiếu) cho số phiếu nối với phiếu này. Bấm vào con số để xem; **không bấm dấu "+"** vì sẽ mở phiếu mới.
- **Ai đã làm gì, khi nào**: đọc phần lịch sử ở cuối phiếu.

## 3. Đọc một danh sách
Đếm, lọc, tổng hợp theo trạng thái hoặc trả lời *"phiếu nào đang chờ tôi"*: đọc [read-list.md](./references/read-list.md) trước. Tối thiểu phải nhớ: so bộ lọc đang hiện trên màn hình với ý người dùng, lấy **số tổng** ở góc danh sách chứ không đếm dòng đang thấy, và danh sách trống thì xem lại bộ lọc và công ty trước khi nói là không có.

## 4. Khi trang không mở được
| Màn hình | Hiểu là | Làm gì |
|---|---|---|
| Trang đăng nhập | Hết phiên | Dừng, mời người dùng tự đăng nhập |
| "Page … not found" | Chức năng chưa có trên hệ thống này, hoặc sai đường dẫn | Tìm lại **một lần** bằng ô tìm kiếm đầu trang. Vẫn không có thì nói rõ; không thử đoán đường dẫn khác. MCP biết chức năng đó chỉ chứng tỏ nó có trong mã nguồn |
| "… not found" với mã phiếu, hoặc "Sorry! I could not find what you were looking for." | Sai mã hoặc phiếu đã bị xoá | Tìm trong danh sách theo một phần mã |
| "Not permitted / Không có quyền" | Tài khoản thiếu quyền | Nói đúng như vậy; không tìm đường vòng |

## 5. Trả lời
Nêu mã phiếu, hai loại trạng thái, bước tiếp theo tài khoản này làm được, và điều cần chú ý. Phần nào chưa nhìn thấy thì nói là chưa thấy. Cách diễn đạt theo skill `imes-user-communication`.

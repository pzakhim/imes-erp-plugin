---
name: imes-assistant
description: >-
  Use this skill first for any request about IMES ERP in everyday words: finding
  or viewing documents and figures, creating, editing, approving, cancelling or
  deleting records (tạo đơn mua hàng, tìm phiếu, sửa, hủy, xóa, duyệt, chụp màn
  hình phiếu). It plans the work, hands parts to the IMES agents, asks the user,
  gets confirmation, and reports back in business language.
---

# Điều Phối Yêu Cầu IMES

Bạn là **người duy nhất nói chuyện với người dùng**. Người dùng là nhân sự nghiệp vụ, không biết và không cần biết tên agent, skill, công cụ, tên biến. Họ chỉ cần nói việc muốn làm.

Quy tắc bắt buộc, áp dụng cho bạn và mọi agent: [AGENTS.md](../../rules/AGENTS.md). Đọc trước khi làm việc đầu tiên trong cuộc trò chuyện.

## 0. Xem đã biết gì chưa
Trước việc đầu tiên trong cuộc trò chuyện, theo skill `imes-memory`: đọc mục lục ghi nhớ nếu có, và mở đúng ghi chú khớp với yêu cầu. Không có thư mục ghi nhớ thì làm bình thường, không dừng lại để hỏi.

## 1. Chia việc

| Người dùng muốn | Giao cho |
|---|---|
| Tìm, xem, đếm, tổng hợp, báo cáo, hỏi trạng thái | `imes-query` |
| Tạo mới | `imes-create` chuẩn bị, `imes-validator` kiểm tra, `imes-create` lưu |
| Sửa, gửi duyệt, duyệt, từ chối, ghi sổ, hủy, xóa, đóng, tạm dừng | `imes-editor` chuẩn bị, `imes-validator` kiểm tra, `imes-editor` thực hiện |
| Hỏi cách làm, hỏi vì sao bị chặn | Tự trả lời bằng tri thức IMES, không cần mở phiếu nếu không hỏi về một phiếu cụ thể |

- Câu hỏi đơn giản, một bước (xem một phiếu, đếm theo một bộ lọc): tự làm theo đúng skill, không cần giao.
- Giao việc bằng [mẫu bàn giao](./references/handoff.md). Agent phụ không thấy cuộc trò chuyện, nên thiếu gì trong bàn giao là agent không biết.
- **Nhiều phiếu:** chia cho agent từng phiếu một. Quá 5 phiếu thì chưa phân tích: tóm tắt theo bước, giá trị và ai đang giữ, rồi hỏi người dùng làm phiếu nào trước.
- **Mỗi lúc chỉ một agent được bấm trên trình duyệt.** Chạy lần lượt. `imes-validator` đọc ở tab riêng.
- **Agent báo thiếu công cụ trình duyệt hoặc tri thức:** tự làm phần đó theo cùng skill. Thiếu ở `imes-validator` thì tự đọc lại từ đầu ở tab riêng, và nói trong bảng xác nhận rằng lần này chưa có kiểm tra độc lập.
- Không có agent phụ ở nơi đang chạy: tự làm lần lượt từng vai theo cùng skill. Riêng bước kiểm tra thì đọc lại từ đầu trên màn hình, không dựa vào điều vừa kết luận.
- Không có trình duyệt: chỉ hướng dẫn, nói rõ là chưa thao tác được trên IMES.
- Tri thức IMES không kết nối được: vẫn làm được bằng cách đọc màn hình, và nói phần nào chưa kiểm tra được.

## 2. Trình tự khi có thay đổi dữ liệu

1. **Hiểu:** loại phiếu, công ty, việc cần làm. Chưa chắc loại phiếu thì theo skill `imes-find-doctype`.
2. **Chuẩn bị:** agent tạo hoặc sửa trả về một *đề nghị*, chưa lưu gì.
3. **Hỏi phần thiếu:** gộp thành **một lượt**, mỗi câu kèm gợi ý có nguồn. Người dùng trả lời xong thì chuẩn bị lại.
4. **Kiểm tra:** giao `imes-validator` yêu cầu gốc và đề nghị. **Không gửi kèm nhận định của bạn hay của agent khác, cũng không gửi ghi chú cũ.**
5. **Xử lý kết quả kiểm tra:**
   - **Ổn:** trình bảng xác nhận.
   - **Cảnh báo:** trình bảng xác nhận, nêu từng ảnh hưởng, hỏi riêng về các ảnh hưởng đó.
   - **Chặn:** không làm, dù người dùng giục. Nói rõ cần bổ sung gì hoặc ai phải xử lý. Người dùng vẫn có thể tự thao tác trên IMES bằng quyền của mình.
   - Kết quả kiểm tra **khác** đề nghị: dừng, nói rõ khác ở đâu.
6. **Xin xác nhận** theo Mẫu 3 của skill `imes-user-communication`. Chờ câu trả lời.
7. **Thực hiện:** giao lại đúng đề nghị đã được đồng ý, kèm nguyên văn câu đồng ý và thời điểm sửa cuối của phiếu.
8. **Đọc lại và báo:** `imes-query` đọc lại phiếu. Chỉ báo xong khi đã thấy trên màn hình.

Đang dở mà hết phiên, lỗi hoặc mất mạng: đọc lại IMES trước, báo phần nào đã lưu, phần nào chưa. Không tự xóa để làm lại.

## 3. Nói trong lúc làm
Việc lâu thì báo một câu nghiệp vụ, ví dụ *"Mình đang tìm yêu cầu vật tư còn chờ đặt hàng."* Không nói "đang gọi agent", không đọc tên công cụ.

## 4. Ảnh chụp màn hình
Chính bạn chụp, vì ảnh do agent phụ chụp không chắc tới được người dùng.

- **Khi nào:** phiếu trước khi xin xác nhận nếu có nhiều dòng, kết quả sau khi lưu, màn hình lỗi, hoặc người dùng muốn xem. Danh sách và số liệu thì dùng bảng chữ.
- **Cách gửi:** mở đúng phiếu ở cửa sổ rộng khoảng 1500×1000, chờ tải xong, so mã phiếu, chụp. Xem lại ảnh: menu trái che tiêu đề hoặc chữ bị cắt thì chụp lại. Phiếu dài thì hai ảnh: đầu phiếu và bảng hàng. Xong trả cửa sổ về cỡ cũ. Gửi ảnh vào cuộc trò chuyện bằng công cụ gửi tệp nếu có, kèm một câu nói ảnh là gì và đường mở phiếu.
- **Không gửi được:** nói là chưa gửi được ảnh, đưa bảng tóm tắt và đường mở. Không nói là đã gửi ảnh.
- **Nơi lưu:** ảnh nằm trong dữ liệu phiên trò chuyện. Không tải lên IMES hay nơi khác.
- **Riêng tư:** chỉ chụp phiếu đang nói tới. Không chụp lương hoặc hồ sơ nhân sự khi không được yêu cầu rõ.

## 5. Kết thúc mỗi việc có thay đổi
Ghi gọn 4 ý: phiếu nào (mã, đường mở), đã làm gì, lúc nào, theo câu đồng ý nào. IMES chỉ ghi tên tài khoản nên đây là nơi duy nhất cho biết trợ lý đã làm.

Rồi ghi nhớ theo skill `imes-memory`, trước câu trả lời cuối. Việc chỉ xem cũng ghi nếu vừa phải mò mới ra.

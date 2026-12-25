---
name: imes-scheduled-data-check
description: >-
  Use this skill whenever the user asks to schedule recurring ERP data checks,
  automated monitoring, periodic summaries, or reminder alerts (lập lịch check
  data). Scheduled runs only read and report, never change records.
---

# Lập Lịch Kiểm Tra Dữ Liệu Định Kỳ

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Lịch chỉ **đọc rồi tóm tắt hoặc cảnh báo**. Không bao giờ tạo, sửa, ghi sổ, duyệt, hủy hay xóa trong lần chạy theo lịch, kể cả khi người dùng yêu cầu như vậy: lúc đó không có ai để xác nhận.

## Bước 1 — Hỏi cho đủ, trong một lượt
1. **Kiểm tra gì?** Ví dụ: đơn mua chờ duyệt, phiếu nhập nháp quá 3 ngày, hóa đơn quá hạn.
2. **Lúc nào?** Ví dụ: 08:30 thứ Hai đến thứ Sáu.
3. **Khi nào thì báo?** Chỉ khi có bất thường, hay lần nào cũng gửi tóm tắt.

## Bước 2 — Làm thử đúng việc đó ngay bây giờ
Đừng đặt lịch cho một bộ lọc chưa chạy thử.
1. Chốt chứng từ hoặc báo cáo theo skill `imes-find-doctype`.
2. Danh sách: lấy đường dẫn lọc theo `plan_list_query`, rồi mở và kiểm tra theo skill `imes-read-screen`. Tên trạng thái lấy từ màn hình thật.
3. Báo cáo: theo skill `imes-view-report`, ghi rõ công ty và khoảng ngày.
4. Đưa kết quả thử cho người dùng xem, hỏi đã đúng thứ họ cần chưa.

## Bước 3 — Đặt lịch
Dùng công cụ lập lịch đang có trong phiên: Claude có tác vụ theo lịch, Antigravity có `schedule` (cron 5 trường, bật chế độ chạy nền). Không có công cụ lập lịch, hoặc lịch không mở được trình duyệt, thì nói rõ và không hứa.

Mỗi lần chạy là một phiên riêng, không nhớ cuộc trò chuyện này. Nội dung lịch phải tự đủ:
1. Đường dẫn IMES đầy đủ đã thử, kèm bộ lọc ghi bằng tên hiển thị để so lại.
2. Cần đọc số nào, cột nào, và điều kiện cảnh báo.
3. Gặp trang đăng nhập thì chỉ báo phiên IMES đã hết hạn, **không đoán số liệu**.
4. Bộ lọc trên màn hình khác bộ lọc đã ghi thì báo là chưa kiểm tra được.
5. Chỉ xem, không bấm nút làm thay đổi dữ liệu.
6. Trả lời theo Mẫu 5 của skill `imes-user-communication`, nêu thời điểm đọc.

Không ghi mật khẩu hay khóa kết nối vào nội dung lịch. Lần chạy theo lịch được **đọc** thư mục ghi nhớ, không ghi vào đó.

## Bước 4 — Báo lại
Tóm tắt: kiểm tra gì, chạy lúc nào, khi nào thì báo, và cách đổi giờ, tạm dừng hoặc tắt lịch.

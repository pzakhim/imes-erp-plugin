---
name: imes-erp-ui-operations
description: >-
  Use this skill when actually filling forms or pressing buttons that change data
  on the IMES ERP web UI: save, submit, send for approval, approve, reject,
  cancel, delete. It covers how to click safely, after the plan, the impact
  check and the user's confirmation are done.
---

# Thao Tác An Toàn Trên Giao Diện IMES

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Skill này nói **cách bấm**. Trước đó phải biết tạo đường nào (`imes-create-document`), form cần gì (`imes-read-form`) và ảnh hưởng ra sao (`imes-impact-check`). Mọi thay đổi đi qua **nút trên màn hình, bằng tài khoản của người dùng**. Mẹo cho từng thành phần: [frappe-ui-playbook.md](./references/frappe-ui-playbook.md).

## 1. Điều kiện trước khi bấm
- Có đề nghị rõ ràng và người dùng đã đồng ý với đúng đề nghị đó. Chưa có thì chỉ đọc và chuẩn bị.
- Biết địa chỉ IMES: lấy từ ghi nhớ (skill `imes-memory`), tab đang mở, `erp_settings.json` (Antigravity), hoặc hỏi người dùng.
- Đọc địa chỉ trang trước khi thay đổi dữ liệu để biết là **bản thử hay bản chạy thật**. Không rõ thì coi là bản chạy thật. Ghi điều này trong bảng xác nhận.
- Trang đăng nhập: dừng, mời người dùng tự đăng nhập trong trình duyệt. Không hỏi mật khẩu.
- **Không ghi dữ liệu bằng lệnh.** Lệnh trong trình duyệt chỉ dùng đoạn đọc có sẵn của `imes-read-form`. Không gọi hàm lưu, ghi sổ, hủy, xóa của trang, không mở đường dẫn `/api/` nào ngoài ba đường dẫn đọc của `imes-impact-check`.
- Người dùng bảo đổi một ô mà không nói đổi thành gì: đọc giá trị hiện tại, mở ô xem các lựa chọn có thật, giải thích ngắn từng lựa chọn rồi hỏi.

### Khi bấm
- **Đọc tên nút ngay trước mỗi lần bấm**, chọn nút theo tên tìm được trên trang, không theo vị trí đã nhớ vì trang hay xê dịch. Lưu xong, nút Lưu có thể biến mất và nút gửi duyệt hiện đúng chỗ đó.
- Sau mỗi lần bấm, chờ trang ổn định rồi đọc lại theo skill `imes-read-screen`: có lỗi không, **mã chứng từ**, **cả hai loại trạng thái**. Chỉ báo thành công khi đã thấy trên màn hình.
- Không chắc lần bấm vừa rồi có ăn không thì đọc lại trạng thái, **không bấm lại**: bấm hai lần có thể tạo hai phiếu hoặc đẩy qua hai bước duyệt.
- Ngoại lệ là **Lưu trên bản ghi đã có mã**: vẫn thấy *Not Saved*, không có lỗi, thì bấm Lưu thêm một lần. Đừng tải lại trang vì sẽ mất phần vừa nhập. Để tránh, rời khỏi ô đang gõ (Tab) trước khi bấm Lưu.

## 2. Quy Tắc Thao Tác Theo Từng Nhóm Nghiệp Vụ

### A. Tạo mới & Sửa bản nháp (Create / Edit Draft)
1. **Điền phần đầu phiếu (Header) trước**: Chọn *Công ty (Company)*, *Nhà cung cấp / Khách hàng*, *Ngày chứng từ*, *Loại giao dịch* trước — vì Frappe tự nạp các trường mặc định (`fetch_from`) và áp dụng bộ lọc cho các ô bên dưới dựa trên các ô đầu phiếu này.
2. **Với ô liên kết (Link field)**: Gõ từ khóa -> **chờ danh sách gợi ý hiện ra -> click chọn đúng dòng** (hoặc nhấn Enter đúng mục), không gõ chữ thô rồi bỏ qua.
3. **Với bảng chi tiết (Child Table)**: Bấm *Thêm dòng (Add Row)* (hoặc mở dòng hiện có), điền *Mã hàng / Mặt hàng*, *Số lượng*, *Đơn giá*, *Kho* theo đúng thứ tự -> chờ 1–2 giây để hệ thống tự tính *Thành tiền*, *Thuế* và *Tổng cộng*.
4. **Đọc lại toàn bộ trước khi Lưu**: công ty, đối tác, số dòng, số lượng, giá, tổng tiền phải khớp điều người dùng đã đồng ý. Khác thì dừng.
5. Lưu ở **bản nháp** rồi dừng. Gửi duyệt hay ghi sổ là yêu cầu khác.

### B. Gửi duyệt, Duyệt, Từ chối, Ghi sổ, Hủy & Xóa
**Đọc phiếu trước** theo skill `imes-read-screen` để biết trạng thái và hành động đang có. Chỉ dùng hành động màn hình đang cho phép.

- **Cổng xác nhận:** phân tích theo `imes-impact-check`, trình bảng theo Mẫu 3 của `imes-user-communication`, nêu **đúng tên nút sẽ bấm**. Phải hỏi **trước khi bấm** vì hành động duyệt thường chạy ngay, không có hộp thoại hỏi lại. Không khẳng định trước trạng thái sau khi bấm.
- **Phiếu có quy trình duyệt**:
  - Lưu xong thì nút duyệt mới hiện. Nút chính hoặc menu **Actions / Thao tác** có thể ghi tên riêng (gửi thẩm định, duyệt, trả lại…).
  - Mỗi lần xác nhận chỉ đi **một bước**. Bước sau thường thuộc người khác, và phiếu gửi duyệt chưa phải là phiếu đã duyệt: báo đúng như vậy.
  - Bước đang chờ ghi tên người khác mà vẫn thấy nút duyệt: nói rõ trước khi xin xác nhận.
  - Không có hành động duyệt thì tài khoản này chưa làm được bước đó. Không tìm cách ghi sổ tắt, không đổi tài khoản. MCP không thấy quy trình không có nghĩa là phiếu không cần duyệt.
  - Từ chối hoặc trả lại: hỏi người dùng lý do trước, vì thường phải ghi vào phiếu.
- **Phiếu không có quy trình duyệt**: dùng nút Submit / Ghi sổ thông thường.
- **Hủy phiếu đã ghi sổ**:
  - Màn hình có hành động **yêu cầu hủy** thì dùng nó: hủy cũng phải qua duyệt, và phiếu **chưa hủy** cho tới khi được duyệt. Không có mới dùng **Cancel / Hủy**.
  - Ngay cả nút tên "Hủy" trong menu duyệt cũng có thể chỉ là gửi yêu cầu. Bấm xong đọc lại trạng thái rồi mới nói phiếu đã hủy hay đang chờ duyệt hủy.
  - IMES báo còn chứng từ liên kết thì dừng, liệt kê các phiếu đó cho người dùng. Không chọn hủy tất cả.
- **Đổi nội dung phiếu đã ghi sổ**: xem trên phiếu có nút thay đổi riêng không (ví dụ trong nhóm *Update*). Có hai mục tên gần giống thì chọn mục **có qua duyệt**; mục đổi thẳng mà chưa rõ có qua duyệt hay không thì không dùng. Không có nút nào mới tính tới hủy, và chỉ khi phiếu đã hủy hẳn mới dùng **Amend / Điều chỉnh** (bản mới có hậu tố `-1`).
- **Xóa**: chỉ với danh mục, bản nháp hoặc phiếu đã hủy. Đã ghi sổ thì phải hủy trước. Xóa trên từng bản ghi, không xóa từ danh sách.
  1. Mở đúng bản ghi, đọc lại tên hoặc mã và người tạo.
  2. Phân tích theo `imes-impact-check`. Có chứng từ hay danh mục khác đang dùng thì dừng và báo người dùng. Bản ghi do quy trình duyệt tự sinh (Workflow Action, nhật ký duyệt) thì nêu ra khi xin xác nhận, không cần dừng.
  3. Qua cổng xác nhận ở trên, nói rõ là không khôi phục được trên giao diện.
  4. Bấm **"…" > Delete**, rồi **Yes**. Chờ hết chữ *Deleting…*, sau đó tìm lại theo tên để chắc đã hết.
  5. Xóa xong IMES có thể nhảy về **bản ghi mở trước đó**: đọc tên trang trước khi bấm tiếp.
  6. IMES chặn xóa thì báo nguyên văn. Không xóa các bản ghi liên kết để lách.

### C. Nút riêng của công ty và nút lạ
Phiếu thường có thêm nút do công ty tự làm (tạo phiếu khác, tính lại, đồng bộ…).
- Tra `get_client_rules(doctype)` để biết nút làm gì. Vẫn chưa rõ, hoặc nút **tạo, ghi hay gửi** dữ liệu: nói với người dùng tên nút và điều bạn biết, chờ đồng ý rồi mới bấm.
- Không bấm thử để xem nút làm gì.

### D. Làm nhiều phiếu
Quá 5 phiếu thì hỏi người dùng để chia nhỏ trước. Phân tích **từng phiếu**, trình danh sách kèm ảnh hưởng của từng phiếu và xin xác nhận cho danh sách đó. Phiếu nào bị xếp mức Chặn thì bỏ ra. Làm phiếu đầu tiên, kiểm tra kết quả, rồi mới làm tiếp. Gặp lỗi thì dừng, báo phiếu nào xong, phiếu nào chưa. Không dùng thao tác hàng loạt trên danh sách.

## 3. Xử Lý Khi Gặp Hộp Thoại Lỗi Trên UI

1. Đọc chính xác nội dung thông báo lỗi mà IMES ERP bật lên.
2. Gọi `find_error_source(message, doctype)` với nguyên câu lỗi để tìm nguyên nhân gốc và cách sửa.
3. Dịch sang ngôn ngữ nghiệp vụ dễ hiểu cho người dùng (theo skill `imes-user-communication`).
4. Lỗi thiếu một ô: mở danh sách gợi ý của chính ô đó, đưa các lựa chọn cho người dùng chọn, rồi lưu lại. Không tự đoán.
5. Nếu lỗi thực tế trên UI chưa hề có trong MCP, gọi `wiki_feedback` để đội vận hành bổ sung tri thức.

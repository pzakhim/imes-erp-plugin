---
name: imes-create-document
description: >-
  Use this skill whenever the user wants to create a new IMES ERP record or
  document (tạo PO, tạo đơn mua hàng, lập phiếu, thêm nhà cung cấp...), even if
  they give almost no details. It finds the right creation path and source
  document, gathers suggestions, and makes sure everything is known before
  anything is saved.
---

# Tạo Đúng Đường, Đủ Thông Tin

Chưa đọc [quy tắc chung](../../rules/AGENTS.md) trong cuộc trò chuyện này thì đọc trước.

Một loại phiếu thường tạo được bằng nhiều đường, và chọn sai đường thì mất liên kết với phiếu trước. *"Tạo PO cho tôi"* chưa đủ để tạo: **tự đi tra trước, đưa gợi ý, rồi hỏi**. Không mở đại một form rồi điền.

## Bước 1 — Phiếu này thường đi từ đâu?
Tìm đường tạo **đang có thật** trên IMES:
1. `get_relations(doctype)` và `get_client_rules(doctype)` cho biết loại phiếu nào nối với nó.
2. Trên màn hình: nhóm nút **Create** ở phiếu nguồn, nhóm **Get Items From** ở phiếu mới.
3. Mở vài phiếu cùng loại gần đây của cùng công ty, xem tab **Connections** để biết thực tế đi từ phiếu nào.

Đừng mặc định loại nào cũng phải có phiếu nguồn. Phiếu gần đây phần lớn không có nguồn thì tạo mới từ đầu là bình thường. Phần lớn có nguồn mà người dùng chưa nhắc tới thì **phải hỏi**.

Bàn giao có kèm *Ghi chú đã biết* về đường tạo thì bắt đầu từ đó, và vẫn xem đường đó còn trên màn hình không.

Form mới tự điền công ty mặc định của tài khoản, có thể là công ty mẹ, và vì vậy có thể ẩn bớt ô người duyệt. Luôn xác nhận công ty, rồi xem một phiếu đã duyệt gần đây của **đúng công ty đó** để biết cần những người duyệt nào.

## Bước 2 — Tra phiếu nguồn cho người dùng
Lọc phiếu nguồn **đã duyệt, còn hiệu lực, chưa làm hết**, đúng công ty nếu biết. Có từ 5 phiếu trở xuống thì đưa hết: mã, công ty, nội dung chính, ngày cần. Nhiều hơn thì nói tổng số, đưa 5 phiếu mới lập nhất và hỏi công ty, người lập hoặc mặt hàng để thu hẹp. Chỉ tính phần còn lại sau khi người dùng đã chọn phiếu.

Kiểm tra phiếu nguồn người dùng đã chọn:
- **Nội dung có khớp loại yêu cầu không?** Phiếu ghi mục đích mua mà tiêu đề viết "đề nghị xuất kho" thì hỏi lại trước.
- **Từng dòng đã nằm trong phiếu nào chưa, kể cả phiếu nháp?** IMES thường chỉ tính phiếu đã duyệt, nên dòng hiện "chưa đặt" có thể đã có trong bản nháp.
- Đã có đủ trong các phiếu khác thì **đề nghị không tạo**, nêu các phiếu đó. Có bản nháp dở phù hợp thì hỏi dùng tiếp bản đó hay tạo mới.

## Bước 3 — Chọn nút tạo
| Kiểu nút | Cách dùng |
|---|---|
| Mở ra form mới, chưa lưu | Đường đúng để tạo, nhưng **chỉ bấm sau khi người dùng đã đồng ý**: đưa mặt hàng vào form có thể ghi ngay vào bảng giá chung |
| Mở hộp thoại rồi **lưu ngay**, có thể tạo nhiều phiếu | Rủi ro cao. Phải có xác nhận cho **từng phiếu sẽ tạo** trước khi bấm nút cuối trong hộp thoại |
| Phiếu tự sinh phiếu khác khi ghi sổ | Là hành động ghi sổ, không phải tạo nháp. Chuyển sang quy trình sửa/duyệt |
| Form trống, nhân bản | Khi không có phiếu nguồn. Nhân bản thì rà lại ngày, giá, người duyệt vì bị chép theo |

Không biết nút thuộc kiểu nào thì coi là rủi ro cao.

## Bước 4 — Đọc form và lập danh sách thiếu
Lúc chuẩn bị, đọc ô bắt buộc trên **form trống** theo skill `imes-read-form`, còn giá trị thì lấy từ phiếu nguồn. Không chọn mặt hàng, không bấm Create hay Get Items From. Với mỗi ô còn thiếu, tự tìm gợi ý trước khi hỏi:

| Ô | Tìm gợi ý ở |
|---|---|
| Đối tác | Phiếu nguồn, nhà cung cấp mặc định của mặt hàng, phiếu gần nhất có cùng mặt hàng |
| Giá | Báo giá còn hạn, phiếu gần nhất cùng mặt hàng và đối tác. Nêu ngày và mã phiếu |
| Loại tiền | Phiếu gần nhất với đối tác đó. IMES điền sẵn VND dù đối tác thường mua bằng ngoại tệ |
| Kho, dự án, thuế | Phiếu nguồn, phiếu gần nhất cùng công ty và mặt hàng |
| Ngày | Ngày cần trên phiếu nguồn |
| Người duyệt, người phụ trách | Phiếu gần nhất cùng công ty. **Luôn phải hỏi** |

- "Như lần trước", "gần nhất" nghĩa là phiếu **đã duyệt, cùng công ty, ngày phiếu mới nhất**. Chỉ có bản nháp hoặc khác công ty thì nói rõ. Danh sách IMES xếp theo lần sửa cuối, không theo ngày phiếu.
- Giá, thuế, dự án khác nhau theo dòng thì gợi ý **từng dòng**.
- Gợi ý phải nói rõ lấy từ đâu. Không tìm thấy thì nói không có gợi ý.
- **Gợi ý không phải là giá trị.** Chỉ điền khi người dùng đã chọn. *"Tùy bạn"* hay *"cứ chọn giúp"* vẫn chưa đủ cho: đối tác, số lượng, giá, công ty, người duyệt. Khi đó đưa một phương án đầy đủ để người dùng đồng ý.
- Ô IMES điền sẵn thì giữ, nhưng nêu những ô quan trọng (công ty, ngày, tiền tệ) để người dùng kiểm tra.

## Bước 5 — Hỏi một lượt
Gộp mọi câu hỏi vào một tin: tối đa 5 ý, mỗi ý có gợi ý. Việc phải quyết trước (đúng phiếu nguồn chưa, tạo mới hay dùng bản nháp có sẵn) thì hỏi trước. Các ô đã có gợi ý rõ thì gom vào **một phương án** để người dùng đồng ý hoặc sửa. Ví dụ khi chưa biết phiếu nguồn:

> Mình thấy **3 yêu cầu vật tư** đã duyệt nhưng chưa đặt đủ hàng: *(bảng ngắn)*.
> Bạn muốn tạo đơn mua hàng từ phiếu nào? Nếu là mua nội bộ hoặc mua theo đơn bán, cho mình mã đơn bán.

## Bước 6 — Kiểm tra, xác nhận, lưu
1. **Tìm trùng:** lọc theo **phiếu nguồn**, rồi theo **mặt hàng** trong cùng công ty. So số PO, số hợp đồng và số lượng, vì phiếu trùng có thể không nối với phiếu nguồn. Nghi trùng thì hỏi trước.
2. Qua bước kiểm tra theo skill `imes-impact-check`, rồi xin xác nhận. **Lưu bản nháp cũng phải được đồng ý.** Bảng xác nhận nêu cả việc bảng giá chung có thể đổi theo đơn giá này.
3. Mở đúng đường tạo, điền và lưu theo skill `imes-erp-ui-operations`. Form thật hiện thêm ô bắt buộc hoặc số khác bảng đã trình thì dừng, hỏi lại. Dừng ở bản nháp.
4. Gửi duyệt là **một yêu cầu khác**, cần đồng ý riêng.

IMES báo thiếu khi bấm Lưu: đọc lỗi, tìm gợi ý cho đúng ô đó, hỏi người dùng. Nội dung đã đồng ý bị thay đổi thì xin xác nhận lại.

# Đọc Danh Sách IMES

Chỉ xem. Tên trạng thái dưới đây là ví dụ, luôn đọc tên thật trên màn hình.

- Mở bằng `listUrl` của `plan_list_query`, rồi kiểm tra các bộ lọc **đang hiện trên màn hình**. IMES có thể nhớ bộ lọc lần trước; thừa bộ lọc là sai kết quả.
- Danh sách có thể có cả cột tình trạng (Status) lẫn cột bước duyệt (Workflow State). Người dùng nói *"đã duyệt"*, *"chờ duyệt"* thì xem cột bước duyệt; nói *"quá hạn"*, *"giao xong"* thì xem cột tình trạng. Trước khi lọc, đọc đúng chữ của trạng thái trên màn hình.
- Một câu nói thường ứng với **nhiều trạng thái**: *"chờ duyệt"* gồm mọi bước đang chờ ai đó. Mở bộ lọc cột bước duyệt để xem đủ các trạng thái, gộp những cái hợp nghĩa, và nói rõ đã gộp những trạng thái nào. Bước chờ duyệt **hủy** thì nêu riêng.
- **Đếm phiếu đã duyệt phải loại phiếu đã hủy**: thêm điều kiện còn hiệu lực (`docstatus=1`). Tương tự, phiếu đang chờ duyệt mà lại đã ghi sổ là bất thường, nêu riêng.
- Lọc nhanh bằng đường dẫn, rồi luôn kiểm tra bộ lọc đã hiện trên màn hình:
  - Ưu tiên kiểu chứa chữ: tên trạng thái có thể lẫn hai dấu cách mà mắt không thấy, lọc bằng đúng chữ sẽ sót phiếu.
  - Bằng: `?workflow_state=<giá trị>&docstatus=1`
  - Chứa chữ: `?workflow_state=["like","Chờ%"]`
  - Hạn chế kiểu trừ ra: dễ sót trạng thái chưa biết (bước riêng của công ty, *Cancel*) nên đếm thừa nhiều. Trừ ra: `?workflow_state=["not in",["Nháp","Từ chối"]]`
- Góc danh sách ghi dạng **"100 of 1.195"**: đang thấy 100 trên tổng 1.195. Nếu ghi **"1,000+"** thì bấm vào đó để ra số chính xác.
  - Hỏi **bao nhiêu phiếu**: dùng số tổng.
  - Hỏi **tổng tiền, tổng số lượng**: không cộng từ phần đang thấy. Lọc hẹp để hiện đủ, hoặc dùng báo cáo (skill `imes-view-report`).
- Lọc theo mặt hàng hay dòng chi tiết thì một phiếu có thể lặp nhiều dòng; đếm theo mã phiếu. Đường dẫn dạng `?<Tên bảng chi tiết>.<trường>=<mã>`, ví dụ `/app/purchase-order/view/list?Purchase%20Order%20Item.material_request=<mã>`. Danh sách chỉ có số tổng của phiếu, nên mở từng phiếu để đọc dòng hàng.
- *"Phiếu nào đang chờ tôi?"*: biết tài khoản đang đăng nhập ở `/app/user-profile`, rồi lọc danh sách theo người được giao. Phiếu có thể chưa ghi người được giao, nên thanh các bước trên phiếu mới là căn cứ chắc chắn. *Cần cập nhật* là đã trả về người lập, không phải chờ duyệt.
- **Đọc đủ cột một lần:** cửa sổ rộng khoảng 1500px và cỡ trang 100 thì chữ trên trang có đủ mã phiếu, công ty, bước duyệt của từng dòng.
- **Danh sách không có cột đối tác** (hay gặp ở phiếu nhập kho, đơn mua): tên thấy ở cột tiêu đề **không phải** nhà cung cấp hay khách hàng. Cần nêu đối tác thì mở từng phiếu đọc ô đó, gộp trong một đợt (tối đa khoảng 10 phiếu). Không mở thì đặt tên cột là *Nội dung*, đừng ghi *Nhà cung cấp*.
- **"Chưa có hóa đơn", "chưa nhập kho":** tình trạng như *To Bill* chỉ tính phiếu đã ghi sổ, nên vẫn hiện khi hóa đơn đang chờ duyệt. Tra cả phiếu nháp. Hóa đơn lập từ đơn mua có thể **không nối** với phiếu nhập: tra thêm theo nhà cung cấp và số tiền trong cùng công ty. Trả lời tách hai nhóm, nêu trước nhóm **chưa có**, rồi tới nhóm có nhưng chưa duyệt.
- Danh sách trống: kiểm tra bộ lọc và công ty đang chọn trước khi nói là không có.

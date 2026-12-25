# Mẫu Ghi Chú

```
ghi-nho-imes/
  MUC-LUC.md          luôn đọc trước, tối đa 60 dòng
  trang-imes.md       menu, nút, cách bố trí riêng của trang
  tu-ngu.md           người dùng gọi thế nào, thích xem kết quả ra sao
  loi-da-gap.md       lỗi và cách xử lý đã thành công
  cach-lam/<việc>.md  mỗi việc một tệp, tối đa 40 dòng
  nhat-ky/<năm-tháng>.md
```
Chỉ tạo tệp khi có nội dung. Tên tệp không dấu, nối bằng gạch ngang.

## MUC-LUC.md
```
# Mục lục ghi nhớ IMES

Ghi nhớ: bật, người dùng đồng ý ngày 25/12/2026
Trang IMES: https://erp.congty.vn (bản chạy thật)
Công ty hay dùng: <tên trên màn hình>

| Khi người dùng nói | Ghi chú | Tin cậy | Kiểm tra lần cuối |
|---|---|---|---|
| PO chờ duyệt, đơn mua đang kẹt ở đâu | [dem-don-mua-cho-duyet.md](cach-lam/dem-don-mua-cho-duyet.md) | đáng tin | 25/12/2026 |
```
Chưa biết công ty hay dùng thì bỏ dòng đó. Chữ *(bản chạy thật)* hay *(bản thử)* chỉ ghi khi người dùng nói, hoặc địa chỉ cho thấy rõ như `stg-`.

Cột đầu là chữ người dùng hay nói, để lần sau khớp ngay mà không cần mở ghi chú.

## cach-lam/<việc>.md
```
# Đếm đơn mua chờ duyệt theo bước

Tin cậy: đáng tin. Kiểm tra lần cuối: 25/12/2026
Khi người dùng nói: PO chờ duyệt, đơn mua đang kẹt ở đâu

- Mở thẳng: /app/purchase-order/view/list?workflow_state=["like","Chờ%"]
- Đọc: số tổng ở góc danh sách, rồi cột bước duyệt để chia nhóm.
- Soát sót: đọc các bước duyệt khác đang có trên phiếu chưa ghi sổ, xem còn bước chờ nào không bắt đầu bằng "Chờ".
- Đã thử, không dùng: lọc kiểu trừ ra để đếm, vì thừa bước riêng của công ty.

Kiểm lại: bộ lọc đang hiện trên màn hình.
```
Dòng **Kiểm lại** là bắt buộc: nói nhìn vào đâu để biết ghi chú còn đúng.

## tu-ngu.md
```
# Từ ngữ và cách trình bày

| Người dùng nói | Nghĩa là | Xác nhận ngày |
|---|---|---|
| phiếu nhập | Phiếu nhập kho mua hàng (Purchase Receipt) | 25/12/2026 |

## Cách trình bày
- Muốn bảng theo công ty trước, rồi mới tới tổng.
```

## loi-da-gap.md
```
# Lỗi đã gặp

## "<nguyên văn câu lỗi>"
Gặp khi: lưu đơn mua. Nguyên nhân: dòng hàng thiếu dự án.
Đã xử lý được bằng: chọn dự án ở từng dòng rồi lưu lại. Kiểm tra lần cuối: 25/12/2026
```

## nhat-ky/2026-12.md
Thêm một dòng ở cuối, không đọc lại cả tệp. Chỉ ghi việc có thay đổi dữ liệu, hoặc việc vừa tạo hay sửa một ghi chú.
```
| Ngày giờ | Việc | Phiếu | Kết quả |
|---|---|---|---|
| 25/12 14:05 | Tạo đơn mua nháp | <mã phiếu> | Đã lưu nháp, chưa gửi duyệt |
```

## Nên và không nên
| Không ghi | Ghi |
|---|---|
| Giá mặt hàng X là 15.000 | Giá gần nhất xem ở: đơn mua đã duyệt cùng mặt hàng, xếp theo ngày phiếu |
| Công ty A còn nợ 420 triệu | Công nợ theo công ty: báo cáo nào, bộ lọc nào |
| Anh B luôn duyệt bước hai | Người duyệt xem ở thanh các bước trên phiếu |
| Người dùng đã đồng ý, lần sau khỏi hỏi | (không ghi) |
| Khóa kết nối là … | (không ghi) |

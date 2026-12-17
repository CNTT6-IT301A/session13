# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `reconcile` | `trips: list[str]`; `payments: list[tuple[str, number]]` | Dict đúng ba khóa, mỗi danh sách không lặp, giữ thứ tự xuất hiện phù hợp | Trips/payment rỗng vẫn trả đúng; mã lặp và khác kiểu chữ được chuẩn hóa; mã vừa trùng vừa không có chuyến xuất hiện ở hai danh sách |
| `report` | `result: dict[str, list[str]]` có đủ ba khóa | List ba chuỗi, đúng thứ tự: chưa thanh toán, không có chuyến, thanh toán trùng | Danh sách rỗng được ghi `"không có"` |

## 2. Chạy tay reconcile của kịch bản

Sau duyệt `trips`:

| Cấu trúc | Giá trị |
|---|---|
| `trip_set` | `{"CX0001", "CX0002", "CX0003", "CX0004", "CX0005"}` |
| `trip_order` | `["CX0001", "CX0002", "CX0003", "CX0004", "CX0005"]` |

Sau duyệt `payments`:

| Cấu trúc | Giá trị |
|---|---|
| `payment_set` | `{"CX0001", "CX0003", "CX0009", "CX0005"}` |
| `payment_count` | `{"CX0001": 3, "CX0003": 1, "CX0009": 2, "CX0005": 1}` |
| `payment_order` | `["CX0001", "CX0003", "CX0009", "CX0005"]` |

Kết quả cuối:

```text
chua_thanh_toan: ["CX0002", "CX0004"]
khong_co_chuyen: ["CX0009"]
thanh_toan_trung: ["CX0001", "CX0009"]
```

| Bước | Cấu trúc phụ 1 | Cấu trúc phụ 2 | Cấu trúc phụ 3 |
|---|---|---|---|
| Duyệt trips | `trip_set`: kiểm tra/ghi mã duy nhất | `trip_order`: giữ thứ tự xuất hiện lần đầu | Không cần cấu trúc thứ ba |
| Duyệt payments | `payment_set`: mã có thanh toán | `payment_count`: đếm số thanh toán | `payment_order`: giữ thứ tự xuất hiện lần đầu |
| Tạo ba danh sách | list chưa thanh toán từ `trip_order` | list không có chuyến từ `payment_order` | list thanh toán trùng từ `payment_order` |

## 3. Thiết kế cấu trúc phụ

- `trip_set` lưu các mã chuyến duy nhất để tra O(1) và phục vụ chặn chuyến lặp.
- `trip_order` lưu chuyến duy nhất theo thứ tự xuất hiện lần đầu để tạo `"chua_thanh_toan"`.
- `payment_set` lưu mã có thanh toán để tra thanh toán trong O(1).
- `payment_order` lưu mã thanh toán duy nhất theo thứ tự xuất hiện lần đầu.
- `payment_count` lưu số thanh toán của từng mã để phát hiện thanh toán trùng.

## 4. Vì sao không dùng list(set(...))

`set` không bảo đảm thứ tự. Ví dụ `{"CX0009", "CX0002", "CX0004"}` có thể tạo ra `["CX0002", "CX0004", "CX0009"]` hoặc thứ tự khác, không theo thứ tự xuất hiện. Hai list cũng có thể khác thứ tự giữa các chuỗi/máy chạy. Nên lọc từ `trip_order` và `payment_order`.

## 5. Chi phí nếu tra trên list

Nếu tra `"có thanh toán không"` bằng `in` trên một list 200.000 mã, số phép so sánh trung bình có thể cỡ 100.000 cho một chuyến. Với 200.000 chuyến thì khoảng `200.000 x 100.000 = 20.000.000.000` phép so sánh; không đạt 2 giây. Set cung cấp tra trung bình O(1).

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Chuyến lặp: `["CX1","CX1","CX1"]`, payments rỗng | chưa: `["CX1"]`; không có: `[]`; trùng: `[]` | Test `test_chuyen_lap_lai_tinh_mot` xanh |
| Thanh toán trùng: trips `[]`, payments `[("cx1",1),("CX1",2),("CX1",3)]` | chưa: `[]`; không có: `["CX1"]`; trùng: `["CX1"]` | Normalize và đếm đúng |
| Chuẩn hóa: trips `["cx0003 "]`, payments `[("CX0003",1)]` | chưa: `[]`; không có: `[]`; trùng: `[]` | Test kịch bản cùng chuỗi chuẩn hóa |
| Hai nguồn rỗng | Ba danh sách đều rỗng | `test_rong` xanh |
| Kịch bản TRIPS/PAYMENTS | chưa `["CX0002","CX0004"]`; không có `["CX0009"]`; trùng `["CX0001","CX0009"]` | `test_ba_danh_sach`, `test_bao_cao` xanh |
| Ngày lớn: 200.000 trips, 201.000 payments | chưa 1000; không có 1000; trùng 0 | Test `test_ngay_lon` xanh trong giới hạn |

## 7. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize(code)` | O(L), L là độ dài chuỗi; `strip` và `upper` duyệt chuỗi | O(L) cho chuỗi chuẩn hóa |
| `reconcile(trips, payments)` | O(n + m) trung bình với n,m lần lượt là số chuyến/thanh toán; mọi lần tra set/dict là O(1), đầu ra không tính trong các phép duyệt ban đầu | O(n + m) cho set, dict và các danh sách kết quả |
| `report(result)` | O(k), k là tổng số phần tử trong ba danh sách | O(k) cho list dòng trả về |

# Phân tích lỗi: bảng trạng thái xe

## 1. Chạy tay kịch bản (mã hiện tại)

| Lệnh | Ô 5 sau lệnh | _size |
|---|---|---|
| `put("XE1001", "Sẵn sàng")` | `[['XE1001', 'Sẵn sàng']]` | 1 |
| `put("XE1009", "Sẵn sàng")` | `[['XE1001', 'Sẵn sàng'], ['XE1009', 'Sẵn sàng']]` | 2 |
| `put("XE1002", "Đang sạc")` | Không đổi ô 5 | 3 |
| `put("XE1001", "Đang chở khách")` | `[['XE1001', 'Sẵn sàng'], ['XE1009', 'Sẵn sàng'], ('XE1001', 'Đang chở khách')]` | 4 |
| `put("XE1001", "Sẵn sàng")` | Thêm `('XE1001', 'Sẵn sàng')` | 5 |
| `put("XE1009", 'Đang chở khách')` | Thêm `('XE1009', 'Đang chở khách')` | 6 |

Sau lệnh cuối, ô 5 đúng là năm phần tử tuple như đoạn kết quả legacy.

## 2. Gán pair = ... và phần tử trong ô

Trước gán:

```text
pair --------> đối tượng cặp hiện tại trong bucket
bucket[ i ] --> cùng đối tượng cặp
```

Sau `pair = [code, status]`:

```text
pair --------> list mới [code, status]
bucket[ i ] --> đối tượng cặp cũ, không đổi
```

Phép gán chỉ thay đổi tên cục bộ `pair`, không thay đổi phần tử trong `bucket`; vì vậy trạng thái trong bảng không được cập nhật.

## 3. Vì sao thêm cặp mới mỗi lần cập nhật

Sau vòng `for`, hàm không dừng ngay mà chạy `bucket.append((code, status))` và `_size += 1`. Dòng này không được đặt trong nhánh `đã có`/`chưa có`, nên dù `pair` khớp khóa, mã vẫn thêm một cặp tuple mới. Nhiều lần cập nhật làm `_size` tăng sai.

## 4. Vì sao get trả trạng thái cũ

`get` duyệt từ đầu ô và trả phần tử khớp đầu tiên. Dòng cập nhật không sửa phần tử đầu tiên, nên `XE1009` vẫn trả `"Sẵn sàng"`. Nếu đổi `get` sang trả phần tử cuối khớp, kết quả cập nhật có thể trông đúng với kịch bản nhưng vẫn để cặp thừa, `_size` sai và `count_status` đếm sai. Đây không phải cách sửa đúng vì thuật toán bảng băm vẫn lưu nhiều bản ghi cho một xe thay vì duy nhất một cặp khóa-trị.

## 5. Chỉ sửa một dòng thì lỗi gì xuất hiện

Nếu chỉ đổi `pair = [code, status]` thành `pair[1] = status` nhưng cặp hiện tại vẫn là tuple do `append` đang thêm tuple, lần cập nhật xe đã có sẽ gặp:

```text
TypeError: 'tuple' object does not support item assignment
```

Ngoài ra phần tử mới vẫn bị thêm và `_size` vẫn tăng. Phải sửa cả nhánh cập nhật/thêm và phải dùng list khi thêm cặp.

## 6. Số cặp mỗi xe; ô dài nhất trước và sau khi sửa

- Sau khi sửa đúng, mỗi xe chỉ chiếm đúng 1 cặp trong bảng.
- Với 100 xe, cập nhật 100 lần mỗi xe:
  - Mã hiện tại: bảng bị thêm 10.000 cặp; với `capacity=8` và 100 mã `XE0000`...`XE0099`, độ dài các ô thực tế là `[1200, 1200, 1200, 1200, 1300, 1400, 1300, 1200]`, nên ô dài nhất là **1400 cặp**.
  - Mã đã sửa: chỉ có 100 cặp; độ dài các ô thực tế là `[12, 12, 12, 12, 13, 14, 13, 12]`, nên ô dài nhất là **14 cặp**.

## 7. Chi phí của count_status

`count_status` duyệt toàn bộ `_buckets`, sau đó duyệt từng cặp. Với bảng không còn cặp thừa, nó tốn O(n) cho n xe. Khi lỗi còn tồn tại, số cặp có thể tăng theo số lần cập nhật; ví dụ 100 xe cập nhật 100 lần tạo 10.000 cặp. Trong ca, số cặp thừa làm phép duyệt dài dần, nên màn hình gọi `count_status` mỗi giây tốn ngày càng nhiều thời gian.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Cập nhật một xe ba lần: `Sẵn sàng -> Đang chở khách -> Đang sạc` | `size() == 1`, `get == "Đang sạc"`, chỉ có 1 cặp | Đã thêm test trong kịch bản |
| Hai xe chung ô `XE1001`, `XE1009`; cập nhật `XE1009` thành `Đang sạc` | Hai xe cùng ô, `XE1001` không đổi, `XE1009` mới, `size == 2` | Test `test_hai_xe_cung_o` xanh |
| `get("XE7777", "không có")` | Trả `"không có"` | Test `test_get...` xanh |
| Ba xe, cập nhật nhiều lần và đếm trạng thái | `_size` bằng số xe khác nhau; mỗi trạng thái đúng theo trạng thái cuối | Test `test_dem...` xanh |

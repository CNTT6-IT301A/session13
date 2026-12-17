# Phân tích lỗi: gom chuyến theo quận

## 1. Chạy tay kịch bản (mã hiện tại)

| Chuyến | groups sau chuyến |
|---|---|
| Ban đầu | `Ba Đình -> []`, `Cầu Giấy -> []`, `Hai Bà Trưng -> []` nhưng cả ba khóa cùng một list |
| CX101, Ba Đình | Ba Đình/Cầu Giấy/Hai Bà Trưng đều `['CX101']` |
| CX102, Cầu Giấy | Ba Đình/Cầu Giấy/Hai Bà Trưng đều `['CX101', 'CX102']` |
| CX103, Ba Đình | Cả ba đều `['CX101', 'CX102', 'CX103']` |
| CX104, Long Biên | Cả ba đều có thêm quy nạp trên; `"Khác" -> ['CX104']` |
| CX105, Cầu Giấy | Cả ba đều `['CX101', 'CX102', 'CX103', 'CX104', 'CX105']` |
| CX106, Ba Đình | Cả ba đều thêm `CX106` |
| CX107, Gia Lâm | `"Khác"` bị gán lại thành `['CX107']` |

Có đúng **1 đối tượng list** được chia cho ba quận trong `dict.fromkeys`; sau khi thêm `"Khác"`, đó là list mới thứ hai. Kiểm tra `id(groups["Ba Đình"]) == id(groups["Cầu Giấy"]) == id(groups["Hai Bà Trưng"])` đều là `True`.

## 2. Vì sao các quận dùng chung list

`dict.fromkeys(districts, [])` truyền cùng một đối tượng `[]` làm giá trị mặc định cho mọi khóa. Dict chỉ lưu tham chiếu đến đối tượng đó. Viết lại bằng comprehension `{district: [] for district in districts}` để thực hiện `[]` riêng ở mỗi vòng lặp.

## 3. Lỗi của khóa "Khác"

Dòng `groups["Khác"] = [code]` gán lại toàn bộ giá trị của khóa `"Khác"` ở mỗi chuyến ngoài danh sách. Vì vậy `CX104` bị thay bằng `CX107`. Cách sửa dùng `setdefault("Khác", [])` hay:

```python
if "Khác" not in groups:
    groups["Khác"] = []
groups["Khác"].append(code)
```

Hai cách đều O(1) trung bình cho tra cứu và thay đổi dict. `setdefault` gọn hơn, cách `if` rõ ràng hơn.

## 4. max(groups, key=len) so sánh gì

`key=len` so độ dài chuỗi khóa, tức tên quận, không phải `len(groups[district])`. Với kịch bản, `"Hai Bà Trưng"` là tên dài nhất nên được chọn dù list rỗng.

Được viết lại bằng vòng lặp: bắt đầu quận đầu tiên, so số chuyến bằng `len(groups[district]) > len(groups[district_ban_dau])`; nếu bằng nhau thì không gán, nhờ đó giữ khóa xuất hiện trước.

## 5. Quy tắc khi bằng nhau

Nếu đổi điều kiện `>` thành `>=`, quận sau nếu bằng số chuyến sẽ thay quận trước, dẫn đến quận đứng sau được chọn. Quy tắc đứng trước cần kiểm tra bằng không gán lại khi bằng nhau.

## 6. Độ phức tạp

Với n chuyến và k quận theo dõi:
- Khởi tạo k quận: O(k).
- Mỗi chuyến tra `district in groups` trên dict theo trung bình O(1), sau đó thêm list: O(1) trung bình.
- Phần `district in districts` trên list là O(k), nên dùng dict để tra quận trong O(1) trung bình.
- Tổng: O(n + k) thời gian, O(n + k) bộ nhớ.

## 7. Thứ tự khóa

Dict khởi tạo các quận theo đúng thứ tự `districts`. Khi gặp chuyến ngoài danh sách lần đầu, khóa `"Khác"` được thêm cuối. Do đó `"Khác"` luôn đứng cuối và không cần sắp xếp. Nếu quận `"Khác"` đã có trong danh sách `districts` thì đây là trường hợp tên khóa trùng; đặc tả coi tên `"Khác"` là khóa gom chuyến ngoài danh sách.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Không có chuyến, districts `["Ba Đình", "Cầu Giấy"]` | `{"Ba Đình": [], "Cầu Giấy": []}`, `busiest` là `Ba Đình` | Đã thiết kế đúng theo list rỗng; cùng số 0 nên quận đứng trước |
| Mọi chuyến ngoài danh sách | Có `"Khác"` duy nhất, chứa toàn bộ mã theo thứ tự | `setdefault` gom đủ |
| `districts=[]`, một chuyến A | `{"Khác": ["CX1"]}` | Khởi tạo rỗng rồi tạo Khác |
| Hai quận bằng 2 chuyến | Chọn quận đứng trước trong dict | Vòng lặp chỉ dùng `>` |
| Quận tên dài nhất nhưng ít chuyến: `{"Trường Chinh": ["A","B"], "Quận Có Tên Rất Dài": ["C"]}` | Chọn `"Trường Chinh"` | Sửa theo độ dài list |

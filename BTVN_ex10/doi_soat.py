"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    trip_set = set()
    trip_order = []
    for code in trips:
        code = normalize(code)
        if code not in trip_set:
            trip_set.add(code)
            trip_order.append(code)

    payment_set = set()
    payment_count = {}
    payment_order = []
    for code, _amount in payments:
        code = normalize(code)
        if code not in payment_set:
            payment_set.add(code)
            payment_order.append(code)
        payment_count[code] = payment_count.get(code, 0) + 1

    return {
        "chua_thanh_toan": [code for code in trip_order if code not in payment_set],
        "khong_co_chuyen": [code for code in payment_order if code not in trip_set],
        "thanh_toan_trung": [code for code in payment_order if payment_count[code] >= 2],
    }


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    lines = []
    groups = (
        ("Chưa thanh toán", "chua_thanh_toan"),
        ("Thanh toán không có chuyến", "khong_co_chuyen"),
        ("Thanh toán trùng", "thanh_toan_trung"),
    )
    for label, key in groups:
        codes = result[key]
        value = ", ".join(codes) if codes else "không có"
        lines.append("%s (%d): %s" % (label, len(codes), value))
    return lines


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"]))

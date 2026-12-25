"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    total_offices = len(offices)
    cleaned_office = str(office_text).strip()
    try:
        office_num = int(cleaned_office)
    except ValueError as error:
        raise ValueError(f"Bưu cục phải từ 1 đến {total_offices}") from error
    if not (1 <= office_num <= total_offices):
        raise ValueError(f"Bưu cục phải từ 1 đến {total_offices}")

    norm_code = code.strip().upper()
    if len(norm_code) != 6 or norm_code[:2] != "VP" or not (norm_code[2:].isascii() and norm_code[2:].isdigit()):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")

    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code == norm_code:
                raise ValueError(f"Mã bưu phẩm đã có: {norm_code}")

    valid_time = check_time(time_text)
    office_name, target_parcels = offices[office_num - 1]
    if target_parcels and valid_time < target_parcels[-1][0]:
        raise ValueError(f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({target_parcels[-1][0]})")

    target_parcels.append((valid_time, norm_code))
    return norm_code, office_name


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    idx_left = 0
    idx_right = 0
    comparisons = 0

    while idx_left < len(left) and idx_right < len(right):
        comparisons += 1
        if left[idx_left][0] <= right[idx_right][0]:
            merged.append(left[idx_left])
            idx_left += 1
        else:
            merged.append(right[idx_right])
            idx_right += 1

    if idx_left < len(left):
        merged.extend(left[idx_left:])
    if idx_right < len(right):
        merged.extend(right[idx_right:])
    return merged, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    merged = []
    total_comparisons = 0
    for _, parcels in offices:
        merged, step_comparisons = merge_two(merged, parcels)
        total_comparisons += step_comparisons
    return merged, total_comparisons


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")

    merged, _ = merge_all(offices)
    return [(time_str, code) for time_str, code in merged if start_time <= time_str <= end_time]

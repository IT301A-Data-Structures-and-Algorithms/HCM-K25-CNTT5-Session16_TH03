"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""

# Thông báo lỗi dùng chung (đúng từng chữ như đề)
TIME_ERROR = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"
SEATS_ERROR = "Số ghế phải là số nguyên từ 0 đến 200"
QTY_ERROR = "Số vé phải từ 1 đến 10"


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    time_text = text.strip()
    # Đúng 5 ký tự, dấu ':' ở giữa, hai bên đều là chữ số (loại "9:15", "09-15", "ab:cd")
    if len(time_text) != 5 or time_text[2] != ":":
        raise ValueError(TIME_ERROR)
    hour_text, minute_text = time_text[:2], time_text[3:]
    if not (hour_text.isdigit() and minute_text.isdigit()):
        raise ValueError(TIME_ERROR)
    hour, minute = int(hour_text), int(minute_text)
    # Giờ chiếu 08..23, phút 00..59 (loại "07:59", "24:00", "09:60")
    if hour < 8 or hour > 23 or minute > 59:
        raise ValueError(TIME_ERROR)
    return time_text


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    wanted_code = code.strip().upper()
    for show in shows:
        if show[0].upper() == wanted_code:
            return show
    raise ValueError(f"Không có suất {wanted_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    # 1. Mã suất: chuẩn hóa viết hoa, không trống, không trùng
    new_code = code.strip().upper()
    existing_codes = [show[0].upper() for show in shows]
    if new_code == "" or new_code in existing_codes:
        raise ValueError(f"Mã suất trống hoặc đã có: {new_code}")
    # 2. Tên phim không trống
    film_name = film.strip()
    if film_name == "":
        raise ValueError("Tên phim không được để trống")
    # 3. Giờ chiếu hợp lệ
    show_time = check_time(time_text)
    # 4. Số ghế là số nguyên 0..200
    seats_text = seats_text.strip()
    if not seats_text.isdigit():
        raise ValueError(SEATS_ERROR)
    seats = int(seats_text)
    if seats > 200:
        raise ValueError(SEATS_ERROR)
    # Chỉ thêm khi mọi dữ liệu đều hợp lệ
    shows.append([new_code, film_name, show_time, seats])
    return new_code


def comes_before(show_a, show_b, mode):
    """True nếu suất a phải đứng trước suất b theo cách xếp mode."""
    if mode == "gio":
        # Giờ tăng dần ("HH:MM" so sánh chuỗi đúng thứ tự thời gian); cùng giờ thì theo mã
        if show_a[2] != show_b[2]:
            return show_a[2] < show_b[2]
        return show_a[0] < show_b[0]
    # mode "ghe": ghế trống giảm dần; cùng số ghế thì theo mã tăng dần
    if show_a[3] != show_b[3]:
        return show_a[3] > show_b[3]
    return show_a[0] < show_b[0]


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    rows = list(shows)  # bản chép, lịch gốc giữ nguyên thứ tự nhập
    size = len(rows)
    passes = 0
    for pass_index in range(size - 1):
        passes += 1
        swapped = False  # cờ: lượt này có đổi chỗ không
        # Sau mỗi lượt, phần tử "lớn nhất" đã về cuối nên bớt 1 vị trí cần xét
        for j in range(size - 1 - pass_index):
            if comes_before(rows[j + 1], rows[j], mode):
                rows[j], rows[j + 1] = rows[j + 1], rows[j]
                swapped = True
        if not swapped:
            break  # cả lượt không đổi chỗ: đã xếp xong, dừng sớm
    return rows, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    qty_text = qty_text.strip()
    if not qty_text.isdigit():
        raise ValueError(QTY_ERROR)
    qty = int(qty_text)
    if qty < 1 or qty > 10:
        raise ValueError(QTY_ERROR)
    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")
    # Chỉ trừ ghế khi mọi kiểm tra đã qua (lỗi không đổi số ghế)
    show[3] -= qty
    return show[3]

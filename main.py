"""Chương trình menu dòng lệnh lịch suất chiếu Galaxy Cinema. Chạy: python main.py"""
from suat_chieu import make_shows, add_show, sort_shows, book


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GALAXY CINEMA - LỊCH SUẤT CHIẾU =====")
    print("1. Xem suất chiếu")
    print("2. Thêm suất chiếu")
    print("3. Đặt vé")
    print("4. Thoát")


def format_show(show):
    """Một dòng hiển thị suất chiếu; suất 0 ghế in "Hết vé"."""
    code, film, show_time, seats = show
    seats_text = "Hết vé" if seats == 0 else f"{seats} ghế trống"
    return f"{code} | {show_time} | {film} | {seats_text}"


def view_shows(shows):
    """Chức năng 1: menu phụ chọn cách xếp, in lịch đã xếp và số lượt."""
    print("1. Theo giờ chiếu")
    print("2. Theo ghế trống")
    choice = input("Xếp theo (1-2): ").strip()
    if choice == "1":
        mode = "gio"
    elif choice == "2":
        mode = "ghe"
    else:
        print("Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.")
        return
    sorted_rows, passes = sort_shows(shows, mode)
    for show in sorted_rows:
        print(format_show(show))
    print(f"(xếp xong sau {passes} lượt)")


def add_show_menu(shows):
    """Chức năng 2: nhập dữ liệu suất mới rồi gọi add_show."""
    code = input("Mã suất: ")
    film = input("Tên phim: ")
    time_text = input("Giờ chiếu (HH:MM): ")
    seats_text = input("Số ghế trống: ")
    new_code = add_show(shows, code, film, time_text, seats_text)
    print(f"Đã thêm suất {new_code}")


def book_menu(shows):
    """Chức năng 3: nhập mã suất và số vé rồi gọi book."""
    code = input("Mã suất: ")
    qty_text = input("Số vé: ")
    remaining = book(shows, code, qty_text)
    print(f"Đặt vé thành công. Còn {remaining} ghế")


def main():
    """Vòng lặp menu; chức năng 1 có menu phụ (1. Theo giờ chiếu, 2. Theo ghế trống); lỗi in "Lỗi: <thông báo>"."""
    shows = make_shows()
    actions = {"1": view_shows, "2": add_show_menu, "3": book_menu}
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "4":
                print("Tạm biệt!")
                break
            if choice in actions:
                actions[choice](shows)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:
            # Lỗi dữ liệu từ hàm nghiệp vụ: báo và quay lại menu, không dừng chương trình
            print(f"Lỗi: {error}")
        except EOFError:
            # Hết dữ liệu nhập (ví dụ chạy bằng tệp): thoát êm
            print()
            print("Tạm biệt!")
            break


if __name__ == "__main__":
    main()

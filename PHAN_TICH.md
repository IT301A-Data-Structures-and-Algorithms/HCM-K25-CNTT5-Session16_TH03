# Phân tích và thiết kế: lịch suất chiếu Galaxy

Mỗi suất chiếu là một list `[mã, tên phim, giờ "HH:MM", số ghế trống]`. Lịch gốc `shows` giữ **thứ tự nhập**; khi xem, chương trình xếp trên **bản chép**.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem suất chiếu | Lựa chọn menu phụ `1`/`2` (str) | Mỗi suất một dòng `S2 \| 09:15 \| Lật Mặt 8 \| 120 ghế trống` (suất 0 ghế: `Hết vé`), cuối cùng `(xếp xong sau <k> lượt)` | Bẫy 1: `S1`, `S5` cùng 42 ghế, `S1` in trước. Bẫy 2: lịch đã xếp thì `(xếp xong sau 1 lượt)`, lệch một cặp kề nhau thì 2 lượt. Bẫy 5: xem 2 lần liên tiếp, lịch gốc vẫn `S1..S5`. Chọn khác 1, 2: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| 2. Thêm suất | Mã (str), tên phim (str), giờ (str), số ghế (str → int) | `Đã thêm suất S6` (mã viết hoa) | Mã trống/trùng (kể cả `s1`): `Lỗi: Mã suất trống hoặc đã có: S1`. Tên trống: `Lỗi: Tên phim không được để trống`. Bẫy 3: `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ: `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`. Ghế `201`, `-1`, `abc`: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200`. Lỗi thì không thêm. |
| 3. Đặt vé | Mã suất (str), số vé (str → int) | `Đặt vé thành công. Còn <k> ghế` | Bẫy 4: mã không có: `Lỗi: Không có suất S9`. `0`, `11`, chữ: `Lỗi: Số vé phải từ 1 đến 10`. Vượt số ghế (kể cả suất hết vé): `Lỗi: Suất S3 chỉ còn 0 ghế`. Mọi lỗi đều **không đổi** số ghế. |
| 4. Thoát | – | `Tạm biệt!` | – |
| Menu chính sai | Chuỗi bất kỳ khác 1–4 | – | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Các hàm nghiệp vụ (`check_time`, `find_show`, `add_show`, `sort_shows`, `book`) **không** gọi `input()`/`print()`: gặp dữ liệu sai thì `raise ValueError(<thông báo>)`; `main.py` bắt lỗi và in `Lỗi: <thông báo>`.

## 2. Luồng chương trình (cả menu phụ)

```
shows ← make_shows()
LẶP:
    in menu chính
    choice ← nhập "Chọn chức năng (1-4): "
    THỬ:
        nếu choice = "4": in "Tạm biệt!", DỪNG
        nếu choice = "1":
            in menu phụ; sub ← nhập "Xếp theo (1-2): "
            nếu sub = "1": mode ← "gio"; nếu sub = "2": mode ← "ghe"
            ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.", quay lại menu
            (rows, k) ← sort_shows(shows, mode)      # bản chép
            in từng suất trong rows; in "(xếp xong sau k lượt)"
        nếu choice = "2":
            nhập mã, tên, giờ, ghế; code ← add_show(...); in "Đã thêm suất code"
        nếu choice = "3":
            nhập mã, số vé; còn ← book(...); in "Đặt vé thành công. Còn còn ghế"
        ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    BẮT ValueError e: in "Lỗi: " + e        # không dừng chương trình
```

Thứ tự kiểm tra trong `add_show`: mã → tên phim → giờ → số ghế. Chỉ khi tất cả hợp lệ mới `append`.
Thứ tự kiểm tra trong `book`: có suất không → số vé 1..10 → đủ ghế không. Chỉ khi tất cả hợp lệ mới trừ ghế.

## 3. Hàm so sánh cho hai cách xếp

`comes_before(a, b, mode)` trả `True` nếu suất `a` phải đứng **trước** suất `b`:

| mode | Khóa chính | Khóa phụ (cùng khóa chính) |
|---|---|---|
| `"gio"` | `a[2] < b[2]` (giờ tăng dần) | `a[0] < b[0]` (mã tăng dần) |
| `"ghe"` | `a[3] > b[3]` (ghế trống **giảm** dần) | `a[0] < b[0]` (mã tăng dần) |

Giờ có dạng cố định `HH:MM` 2 chữ số nên so sánh chuỗi cũng cho đúng thứ tự thời gian (`"09:15" < "10:45" < "19:30"`).

Trong Bubble sort, hai phần tử kề nhau bị đổi chỗ khi `comes_before(rows[j+1], rows[j])`: phần tử bên phải phải đứng trước. Hai suất "bằng nhau" thì không bao giờ đổi chỗ, nên thuật toán **ổn định**.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. `rows ← bản chép của shows`; `n ← len(rows)`; `passes ← 0`.
2. Với `i` từ `0` đến `n − 2`:
   1. `passes ← passes + 1`; `swapped ← False`.
   2. Với `j` từ `0` đến `n − 2 − i`: nếu `comes_before(rows[j+1], rows[j], mode)` thì đổi chỗ `rows[j]`, `rows[j+1]` và `swapped ← True`.
   3. Nếu `swapped = False`: **dừng sớm** (cả lượt không đổi chỗ thì danh sách đã xếp).
3. Trả `(rows, passes)`. Danh sách rỗng hoặc 1 phần tử trả 0 lượt.

Sau lượt thứ `i`, phần tử "lớn nhất" của phần chưa xếp đã nổi về cuối, nên vòng trong bớt đi 1 vị trí mỗi lượt.

### Lưu đồ

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["rows ← bản chép shows<br/>n ← len(rows), passes ← 0, i ← 0"]
    B --> C{"i ≤ n − 2 ?"}
    C -- Không --> Z(["Trả (rows, passes)"])
    C -- Có --> D["passes ← passes + 1<br/>swapped ← False, j ← 0"]
    D --> E{"j ≤ n − 2 − i ?"}
    E -- Có --> F{"comes_before(rows[j+1], rows[j]) ?"}
    F -- Có --> G["Đổi chỗ rows[j], rows[j+1]<br/>swapped ← True"]
    F -- Không --> H["j ← j + 1"]
    G --> H
    H --> E
    E -- Không --> I{"swapped ?"}
    I -- Không --> Z
    I -- Có --> J["i ← i + 1"]
    J --> C
```

### Chạy tay: xếp theo giờ trên 5 suất mẫu

Ban đầu: `[S1 19:30, S2 09:15, S3 14:00, S4 10:45, S5 21:50]`

| Lượt | So sánh và đổi chỗ trong lượt | List sau lượt | Cờ `swapped` |
|---|---|---|---|
| 1 | S1↔S2 đổi; S1↔S3 đổi; S1↔S4 đổi; S1, S5 giữ | `S2, S3, S4, S1, S5` | `True` |
| 2 | S2, S3 giữ; S3↔S4 đổi; S3, S1 giữ | `S2, S4, S3, S1, S5` | `True` |
| 3 | S2, S4 giữ; S4, S3 giữ | `S2, S4, S3, S1, S5` | `False` → dừng |

Kết quả: `S2 (09:15), S4 (10:45), S3 (14:00), S1 (19:30), S5 (21:50)`, in `(xếp xong sau 3 lượt)`, khớp màn hình mẫu. Chỉ 3 lượt thay vì tối đa `n − 1 = 4` lượt.

**Vì sao lượt 3 không đổi chỗ mà vẫn phải chạy?** Sau lượt 2, list *đã* đúng thứ tự, nhưng thuật toán chưa biết điều đó: lượt 2 có đổi chỗ (cờ `True`), và một lần đổi chỗ có thể làm lộ ra một cặp kề nhau mới bị ngược ở phía trước. Cách duy nhất để **chắc chắn** list đã xếp là đi trọn một lượt mà không gặp cặp ngược nào. Lượt 3 chính là lượt kiểm chứng đó; cờ `False` cho phép dừng ngay, không phải chạy lượt 4.

Cùng lý do, lịch **đã xếp** sẵn chỉ cần 1 lượt (lượt kiểm chứng), và lịch lệch đúng một cặp kề nhau cần 2 lượt (1 lượt sửa + 1 lượt kiểm chứng) (Bẫy 2).

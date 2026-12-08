# Phân tích và thiết kế: dọn đơn Pharmacity

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách (`show_orders`) | `orders: list` | Từng dòng `<i>. <mã> \| <MOI/HUY> \| <tiền>`, cuối là `Tổng: <n> đơn` | Danh sách rỗng: `Chưa có đơn nào.` |
| 2. Nhận đơn (`add_order`) | `code: str`, `amount_text: str` | Thêm `[mã, "MOI", tiền]` vào cuối, trả về đơn mới | `Mã đơn phải có dạng PC và 4 chữ số`; `Số tiền phải là số nguyên dương` |
| 3. Hủy đơn (`cancel_order`) | `code: str` | Mọi đơn mã đó đang `MOI` → `HUY`; trả về số đơn đã hủy | `Không có đơn <MÃ> đang chờ` (không có hoặc đã hủy hết) |
| 4.1. Bỏ đơn hủy (`drop_cancelled`) | `orders: list` (sửa tại chỗ) | Trả về số đơn đã bỏ; list chỉ còn `MOI`, giữ thứ tự | Danh sách rỗng: trả `0`, không lỗi |
| 4.2. Gộp trùng (`merge_duplicates`) | `orders: list` (sửa tại chỗ) | Trả về số đơn đã bỏ; mỗi nhóm mã **liền nhau** giữ đơn đầu | `A, B, A` → không gộp; rỗng: trả `0` |
| 4.3. Đảo thứ tự (`reverse_in_place`) | `orders: list` (sửa tại chỗ) | Đảo ngược tại chỗ bằng hai chỉ số | Danh sách 0/1 đơn: giữ nguyên, không lỗi |
| 5. Menu phụ | chuỗi `1`–`3` | In `Đã bỏ <k> đơn hủy. Còn <n> đơn.` / `Đã gộp <k> đơn trùng. Còn <n> đơn.` / `Đã đảo thứ tự danh sách.` | Khác `1`–`3`: `Lựa chọn không hợp lệ.` |
| Menu chính | chuỗi `1`–`5` | Chạy chức năng tương ứng; `5` in `Đã chốt danh sách đơn. Tạm biệt!` | Khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Mọi `ValueError` của hàm nghiệp vụ được `main` in thành `Lỗi: <thông báo>` và vòng lặp tiếp tục, không dừng chương trình.

## 2. Luồng chương trình

```plaintext
orders = make_orders()
lặp mãi:
    in menu chính
    đọc lựa chọn
    nếu 1: show_orders(orders)
    nếu 2: đọc mã, đọc tiền → add_order → in "Đã nhận đơn <mã>."
    nếu 3: đọc mã → cancel_order → in "Đã hủy <k> đơn."
    nếu 4: in menu phụ, đọc thao tác
            1 → drop_cancelled  2 → merge_duplicates  3 → reverse_in_place
            in thông báo tương ứng; thao tác khác → "Lựa chọn không hợp lệ."
    nếu 5: in lời tạm biệt, thoát
    nếu khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    nếu ValueError: in "Lỗi: <thông báo>"
```

## 3. Chạy tay `compact` trên 9 đơn mẫu

`compact` duyệt **một lượt** bằng chỉ số đọc `read`; đơn `MOI` được gán lên vị trí ghi `kept` (đếm từ 0),
đơn `HUY` tạm giữ trong list phụ để ghi trả về đuôi sau khi duyệt xong. Vì `kept <= read`, ô ghi không bao giờ
đè lên phần tử chưa đọc.

| Bước | Đọc (`read`) | Đơn | Ghi (`kept`) | Mã trong `orders` sau bước | Số lần gán |
|---|---|---|---|---|---|
| Bắt đầu | — | — | 0 | 1001, 1002, 1003, 1003, 1004, 1005, 1005, 1005, 1006 | 0 |
| 1 | 0 | PC1001 MOI | 0 | 1001, 1002, 1003, 1003, 1004, 1005, 1005, 1005, 1006 | 1 |
| 2 | 1 | PC1002 HUY | — | (giữ tạm PC1002) | 1 |
| 3 | 2 | PC1003 MOI | 1 | 1001, **1003**, 1003, 1003, 1004, 1005, 1005, 1005, 1006 | 2 |
| 4 | 3 | PC1003 MOI | 2 | 1001, 1003, **1003**, 1003, 1004, 1005, 1005, 1005, 1006 | 3 |
| 5 | 4 | PC1004 HUY | — | (giữ tạm PC1004) | 3 |
| 6 | 5 | PC1005 MOI | 3 | 1001, 1003, 1003, **1005**, 1004, 1005, 1005, 1005, 1006 | 4 |
| 7 | 6 | PC1005 MOI | 4 | 1001, 1003, 1003, 1005, **1005**, 1005, 1005, 1005, 1006 | 5 |
| 8 | 7 | PC1005 MOI | 5 | 1001, 1003, 1003, 1005, 1005, **1005**, 1005, 1005, 1006 | 6 |
| 9 | 8 | PC1006 MOI | 6 | 1001, 1003, 1003, 1005, 1005, 1005, **1006**, 1005, 1006 | 7 |
| Trả đuôi | — | PC1002 → ô 7 | — | 1001, 1003, 1003, 1005, 1005, 1005, 1006, **1002**, 1006 | 8 |
| Trả đuôi | — | PC1004 → ô 8 | — | 1001, 1003, 1003, 1005, 1005, 1005, 1006, 1002, **1004** | 9 |

Kết quả: `kept = 7` (đơn `MOI`), `moves = 9` lần gán; 7 đơn còn hiệu lực giữ đúng thứ tự nhận
(`PC1001, PC1003, PC1003, PC1005, PC1005, PC1005, PC1006`), hai đơn hủy nằm cuối.

`drop_cancelled` gọi `compact` rồi `del orders[kept:]` **một lần** để cắt đuôi, nên không phải dịch từng phần tử.

## 4. `remove` trong vòng lặp và dồn tại chỗ

| Cách | Số phần tử bị dịch | Big-O |
|---|---|---|
| `remove` trong vòng lặp | Mỗi lần xóa một đơn phải dồn **toàn bộ** phần tử phía sau sang trái. Với `n` đơn, `h` đơn hủy: xấu nhất `h × (n − 1) ≈ 100.000 × 199.999 ≈ 2·10¹⁰` lượt dịch cho 200.000 đơn | O(h·n) → **O(n²)** |
| Dồn tại chỗ (`compact` + `del` một lần) | Mỗi phần tử được gán đúng **một lần** (`n` lần gán), **0** phần tử phải dịch do xóa | **O(n)** |

Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được: thao tác này chỉ cắt bỏ phần đuôi đã dồn
đơn hủy, chi phí tối đa bằng số ô bị cắt và chạy đúng **một lần** cho cả danh sách. Nó không nằm trong vòng lặp
theo từng đơn như `remove`, nên không gây hiệu ứng "mỗi lần xóa lại dồn cả mảng"; một lần cắt vẫn nằm trong
O(n) tổng thể.

## 5. Độ phức tạp

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add_order`, `cancel_order` (một đơn) | O(1) / O(n) | O(1) |
| `compact` | O(n) — một lượt đọc | O(h) cho các đơn hủy tạm giữ |
| `drop_cancelled` | O(n) | O(h) |
| `merge_duplicates` | O(n) — một lượt, so mã liền trước | O(1) |
| `reverse_in_place` | O(n), mỗi cặp đổi chỗ một lần | O(1) |

Đã kiểm chứng bằng `python kiem_tra.py`: **7/7 mục đạt**, gồm 200.000 đơn (100.000 đơn hủy) bỏ xong dưới 2 giây.

"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới thay thế), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""

SAMPLE = [
    ["PC1001", "MOI", 120000], ["PC1002", "HUY", 45000], ["PC1003", "MOI", 89000], ["PC1003", "MOI", 89000],
    ["PC1004", "HUY", 230000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1006", "MOI", 310000],
]


def make_orders():
    """Có sẵn. Trả về bản sao danh sách mẫu (có đơn hủy và đơn bị gửi trùng liền nhau)."""
    return [o[:] for o in SAMPLE]


def money(amount):
    """Có sẵn. 120000 -> "120.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def _normalize_code(text):
    """Chuẩn hóa mã đơn: bỏ khoảng trắng hai đầu, đổi sang chữ hoa. Sai dạng báo ValueError."""
    code = text.strip().upper()
    if len(code) != 6 or not code.startswith("PC") or not code[2:].isascii() or not code[2:].isdigit():
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")
    return code


def add_order(orders, code, amount_text):
    """Thêm đơn mới trạng thái "MOI" vào cuối. Lỗi: "Mã đơn phải có dạng PC và 4 chữ số", "Số tiền phải là số nguyên dương"."""
    new_code = _normalize_code(code)

    # Số tiền: cho phép dấu "+" ở đầu, phần còn lại phải là chữ số và lớn hơn 0.
    text = amount_text.strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isascii() or not text.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(text)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    order = [new_code, "MOI", amount]  # dựng đơn trước, chỉ thêm khi dữ liệu đã hợp lệ
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn có mã code đang "MOI" sang "HUY", trả về số đơn đã hủy;
    không có đơn nào để hủy báo ValueError("Không có đơn <MÃ> đang chờ")."""
    want = _normalize_code(code)
    cancelled = 0
    for order in orders:  # một lượt, sửa trạng thái tại chỗ
        if order[0] == want and order[1] == "MOI":
            order[1] = "HUY"
            cancelled += 1
    if cancelled == 0:
        raise ValueError(f"Không có đơn {want} đang chờ")
    return cancelled


def compact(orders):
    """Dồn các đơn "MOI" lên đầu, giữ nguyên thứ tự giữa chúng; các đơn "HUY" về cuối (thứ tự giữa chúng
    không quan trọng). Tại chỗ, một lượt. Trả về bộ (số đơn "MOI", số lần gán phần tử vào list)."""
    kept = 0                 # chỉ số ghi cho đơn "MOI"
    assigns = 0              # số lần gán phần tử vào list
    cancelled = []           # tạm giữ đơn "HUY" để ghi trả về cuối, tránh ghi đè đơn chưa đọc

    for read in range(len(orders)):
        order = orders[read]
        if order[1] == "MOI":
            orders[kept] = order       # dồn đơn còn hiệu lực lên đầu, giữ nguyên thứ tự
            kept += 1
            assigns += 1
        else:
            cancelled.append(order)

    for offset in range(len(cancelled)):
        orders[kept + offset] = cancelled[offset]  # đơn hủy về đuôi; không phần tử nào phải dịch
        assigns += 1

    return kept, assigns


def drop_cancelled(orders):
    """Bỏ mọi đơn "HUY" khỏi danh sách (tại chỗ: dồn rồi cắt phần đuôi một lần), trả về số đơn đã bỏ."""
    kept, _ = compact(orders)          # dồn đơn "MOI" lên đầu
    removed = len(orders) - kept
    del orders[kept:]                  # cắt một lần: không dịch từng phần tử
    return removed


def merge_duplicates(orders):
    """Gộp các đơn liền nhau có cùng mã (hệ thống gửi trùng): giữ đơn đầu tiên của mỗi nhóm liền nhau.
    Tại chỗ, một lượt. Trả về số đơn đã bỏ."""
    if not orders:
        return 0

    write = 1                           # ô kế tiếp để ghi đơn đại diện của nhóm
    for read in range(1, len(orders)):
        if orders[read][0] != orders[write - 1][0]:  # khác mã đơn vừa giữ -> bắt đầu nhóm mới
            orders[write] = orders[read]
            write += 1

    removed = len(orders) - write
    del orders[write:]                  # cắt phần đuôi đã dồn trùng, một lần
    return removed


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng hai chỉ số đi từ hai đầu vào giữa;
    không dùng reverse(), [::-1], reversed()."""
    left, right = 0, len(orders) - 1
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1

"""Nghiệp vụ kiểm tra mã vận đơn tại bưu cục J&T Express.

Mã vận đơn gồm "JT" và 10 chữ số; chữ số cuối là chữ số kiểm tra theo thuật toán Luhn.
Các hàm xử lý chuỗi và list được cài đặt bằng đệ quy.
"""

SAMPLE_PARCELS = [
    ["JT8402193752", "Nguyễn Hoài An"],
    ["JT5120064380", "Trần Bảo Ngọc"],
    ["JT7301182643", "Lê Quốc Huy"],
]


def make_parcels():
    """Có sẵn. Trả về bản sao danh sách đơn đã nhận."""
    return [parcel[:] for parcel in SAMPLE_PARCELS]


def clean(text):
    """Bỏ mọi dấu cách và dấu gạch ngang, đổi chữ thường thành chữ hoa. Đệ quy."""
    # Trường hợp cơ sở: chuỗi rỗng không còn ký tự để xử lý.
    if text == "":
        return ""

    # Xử lý ký tự đầu; đệ quy xử lý phần chuỗi còn lại.
    first = text[0]
    if first == " " or first == "-":
        return clean(text[1:])
    return first.upper() + clean(text[1:])


def luhn_sum(digits, double):
    """Tính tổng Luhn từ phải sang trái; double cho biết có gấp đôi chữ số cuối không."""
    # Trường hợp cơ sở: chuỗi chữ số rỗng có tổng bằng 0.
    if digits == "":
        return 0

    # Lấy chữ số cuối để duyệt đúng chiều của thuật toán Luhn.
    digit = int(digits[-1])
    if double:
        digit *= 2
        if digit > 9:
            digit -= 9

    # Sang chữ số bên trái thì đảo trạng thái gấp đôi.
    return digit + luhn_sum(digits[:-1], not double)


def check_digit(body):
    """Trả về chữ số kiểm tra (0-9) cho đúng 9 chữ số đầu."""
    if len(body) != 9 or not body.isascii() or not body.isdigit():
        raise ValueError("Cần đúng 9 chữ số")

    # Thêm 0 làm chữ số cuối chưa gấp đôi, sau đó bù phần dư lên bội số 10.
    remainder = luhn_sum(body + "0", False) % 10
    return (10 - remainder) % 10


def normalize(text):
    """Làm sạch mã; sai dạng báo ValueError. Trả về mã đã làm sạch."""
    code = clean(str(text))

    if (len(code) != 12 or not code.startswith("JT")
            or not code[2:].isascii() or not code[2:].isdigit()):
        raise ValueError("Mã vận đơn phải gồm JT và 10 chữ số")

    return code


def is_valid(code):
    """Mã đã làm sạch, đúng dạng có đúng chữ số kiểm tra không."""
    # So sánh tổng Luhn với điều kiện chia hết cho 10.
    return luhn_sum(code[2:], False) % 10 == 0


def invalid_codes(codes):
    """Trả về các mã sai theo thứ tự ban đầu; giữ nguyên cách gõ, bỏ khoảng trắng hai đầu."""
    # Trường hợp cơ sở: lô rỗng không có mã sai.
    if not codes:
        return []

    original = str(codes[0]).strip()
    try:
        normalized = normalize(original)
        invalid_here = not is_valid(normalized)
    except ValueError:
        invalid_here = True

    # Ghép kết quả hiện tại với kết quả đệ quy của phần lô còn lại.
    if invalid_here:
        return [original] + invalid_codes(codes[1:])
    return invalid_codes(codes[1:])


def _contains_code(parcels, code):
    """Kiểm tra trùng mã bằng đệ quy, không thay đổi danh sách đơn."""
    if not parcels:
        return False
    if parcels[0][0] == code:
        return True
    return _contains_code(parcels[1:], code)


def receive(parcels, code_text, name):
    """Nhận đơn mới vào cuối danh sách; lỗi thì danh sách giữ nguyên."""
    code = normalize(code_text)

    if not is_valid(code):
        raise ValueError("Mã vận đơn sai chữ số kiểm tra")

    if _contains_code(parcels, code):
        raise ValueError(f"Mã {code} đã được nhận")

    receiver = str(name).strip()
    if not receiver:
        raise ValueError("Người nhận không được để trống")

    parcel = [code, receiver]
    parcels.append(parcel)
    return parcel

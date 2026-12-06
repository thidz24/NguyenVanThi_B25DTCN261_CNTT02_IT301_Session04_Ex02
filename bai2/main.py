"""Chương trình menu dòng lệnh kiểm tra mã vận đơn J&T Express."""
from van_don import (
    make_parcels, normalize, is_valid, check_digit,
    invalid_codes, receive,
)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== J&T EXPRESS - BƯU CỤC THỦ ĐỨC =====")
    print("1. Kiểm tra mã vận đơn")
    print("2. Nhận đơn")
    print("3. Kiểm tra lô mã của đối tác")
    print("4. Xem đơn đã nhận")
    print("5. Thoát")


def check_menu():
    """Menu phụ: kiểm tra một mã hoặc tính chữ số kiểm tra."""
    print("1. Kiểm tra một mã  2. Tính chữ số kiểm tra")
    choice = input("Chọn: ").strip()

    if choice == "1":
        code_text = input("Mã vận đơn: ")
        code = normalize(code_text)
        if is_valid(code):
            print(f"Mã {code} hợp lệ.")
        else:
            print(f"Mã {code} sai chữ số kiểm tra.")
    elif choice == "2":
        body = input("9 chữ số đầu: ").strip()
        digit = check_digit(body)
        print(f"Mã đầy đủ: JT{body}{digit}")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    """Vòng lặp menu chính; lỗi nghiệp vụ được thông báo và không làm dừng chương trình."""
    parcels = make_parcels()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            try:
                check_menu()
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "2":
            code_text = input("Mã vận đơn: ")
            name = input("Người nhận: ")
            try:
                parcel = receive(parcels, code_text, name)
                print(
                    f"Đã nhận {parcel[0]} cho {parcel[1]}. "
                    f"Có {len(parcels)} đơn."
                )
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            codes_text = input("Nhập các mã cách nhau bởi dấu phẩy: ")
            codes = codes_text.split(",") if codes_text.strip() else []
            wrong_codes = invalid_codes(codes)
            valid_count = len(codes) - len(wrong_codes)
            print(f"Hợp lệ {valid_count}/{len(codes)} mã.")
            if wrong_codes:
                print(f"Mã sai: {', '.join(wrong_codes)}")
        elif choice == "4":
            if not parcels:
                print("Chưa có đơn nào.")
            else:
                # Danh sách hiển thị theo thứ tự đã nhận.
                for index, parcel in enumerate(parcels, start=1):
                    print(f"{index}. {parcel[0]} | {parcel[1]}")
        elif choice == "5":
            print("Đã đóng ca nhận hàng. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

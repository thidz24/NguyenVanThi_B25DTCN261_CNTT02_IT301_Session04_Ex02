# PHÂN TÍCH VÀ THIẾT KẾ — J&T WAYBILL CHECK CLI

## 1. Quy tắc nghiệp vụ

- Mã vận đơn chuẩn gồm tiền tố `JT` và đúng 10 chữ số.
- Chữ số cuối là chữ số kiểm tra Luhn.
- Duyệt phần số từ phải sang trái: chữ số cuối không gấp đôi; chữ số kế tiếp gấp đôi; luân phiên như vậy.
- Nếu kết quả gấp đôi lớn hơn 9 thì trừ 9.
- Tổng các giá trị sau xử lý phải chia hết cho 10 thì mã hợp lệ.
- `clean` loại bỏ dấu cách và dấu gạch ngang, đồng thời chuyển chữ thường thành chữ hoa.

## 2. Input / Output theo chức năng

| Chức năng | Input | Output thành công | Trường hợp lỗi / biên |
|---|---|---|---|
| 1.1 Kiểm tra một mã | Một chuỗi mã vận đơn | `Mã <mã chuẩn> hợp lệ.` hoặc `Mã <mã chuẩn> sai chữ số kiểm tra.` | Sai dạng: `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số`; chuỗi rỗng cũng là sai dạng |
| 1.2 Tính chữ số kiểm tra | 9 chữ số đầu | `Mã đầy đủ: JT<9 chữ số><chữ số kiểm tra>` | Không đúng 9 chữ số: `Lỗi: Cần đúng 9 chữ số` |
| 2. Nhận đơn | Mã vận đơn và tên người nhận | `Đã nhận <mã> cho <tên>. Có <n> đơn.` | Sai dạng, sai Luhn, mã trùng hoặc tên rỗng đều báo lỗi; không thêm đơn nếu lỗi |
| 3. Kiểm tra lô | Chuỗi mã phân cách bằng dấu phẩy | `Hợp lệ <a>/<n> mã.`; nếu có mã sai thì thêm `Mã sai: ...` theo thứ tự ban đầu | Lô rỗng cho kết quả `Hợp lệ 0/0 mã.` và không in dòng `Mã sai` |
| 4. Xem đơn đã nhận | Không có | In số thứ tự, mã và người nhận từng đơn | Nếu rỗng: `Chưa có đơn nào.` |
| 5. Thoát | Chọn `5` | `Đã đóng ca nhận hàng. Tạm biệt!` | Kết thúc vòng lặp |
| Menu phụ sai | Lựa chọn khác `1`, `2` | `Lựa chọn không hợp lệ.` | Quay lại menu chính |
| Menu chính sai | Lựa chọn khác `1` đến `5` | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` | Hiển thị lại menu |

### Các bẫy dữ liệu

1. `jt 8402-1937-52` được làm sạch thành `JT8402193752`.
2. Mã thiếu/thừa chữ số, không có tiền tố `JT`, hoặc có ký tự không phải chữ số trong phần số đều báo `Mã vận đơn phải gồm JT và 10 chữ số`.
3. Mã đúng hình thức nhưng sai tổng Luhn báo `Mã vận đơn sai chữ số kiểm tra` khi nhận đơn; khi kiểm tra đơn lẻ sẽ in trạng thái sai chữ số kiểm tra.
4. Chuỗi rỗng sau khi làm sạch vẫn là `""`. Lô rỗng không có mã sai nên không in dòng `Mã sai`.
5. Nhận trùng báo `Mã <MÃ> đã được nhận`; tên người nhận chỉ chứa khoảng trắng báo `Người nhận không được để trống`.
6. Lựa chọn menu phụ và menu chính có hai thông báo lỗi riêng như bảng trên.

## 3. Luồng chương trình

```text
Bắt đầu
  |
  +-- Tạo bản sao danh sách đơn mẫu bằng make_parcels()
  |
  +-- Lặp menu chính
        |
        +-- 1: Hiện menu phụ
        |     +-- 1: normalize -> is_valid -> in trạng thái
        |     +-- 2: check_digit -> in mã đầy đủ
        |     +-- lựa chọn khác: báo không hợp lệ
        |
        +-- 2: Nhập mã và người nhận
        |     +-- receive kiểm tra dạng, Luhn, trùng, tên
        |     +-- hợp lệ: thêm đơn và thông báo
        |     +-- lỗi: in "Lỗi: ..." và quay lại menu
        |
        +-- 3: Tách chuỗi theo dấu phẩy
        |     +-- invalid_codes lọc mã sai
        |     +-- in số lượng hợp lệ; chỉ in Mã sai nếu có
        |
        +-- 4: In danh sách đơn đã nhận
        |
        +-- 5: In lời chào và kết thúc
        |
        +-- lựa chọn khác: báo lỗi và lặp lại
```

## 4. Ba hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao chắc chắn dừng |
|---|---|---|---|
| `clean(text)` | `text == ""` trả `""` | Xử lý ký tự đầu; bỏ qua nếu là dấu cách/gạch ngang, nếu không thì ghép ký tự viết hoa với `clean(text[1:])` | Mỗi lần bỏ đi một ký tự; độ dài giảm đến 0 |
| `luhn_sum(digits, double)` | `digits == ""` trả `0` | Lấy chữ số cuối, áp dụng quy tắc gấp đôi theo `double`, cộng với lời gọi trên `digits[:-1]` và đảo cờ | Mỗi lần bỏ chữ số cuối; chuỗi cuối cùng rỗng |
| `invalid_codes(codes)` | List rỗng trả `[]` | Kiểm tra mã đầu tiên, nếu sai thì đưa vào kết quả; nối với kết quả xử lý `codes[1:]` | Mỗi lần bỏ một phần tử; list cuối cùng rỗng |

### Chạy tay `luhn_sum("8402193752", False)`

Đọc từ phải sang trái. `double=False` nghĩa là chữ số cuối cùng không gấp đôi. Nếu gấp đôi ra số lớn hơn 9 thì trừ 9.

| Tầng (từ phải) | Chữ số | Gấp đôi? | Giá trị cộng |
|---:|---:|---|---:|
| 1 | 2 | Không | 2 |
| 2 | 5 | Có: 5 × 2 = 10, trừ 9 | 1 |
| 3 | 7 | Không | 7 |
| 4 | 3 | Có: 3 × 2 | 6 |
| 5 | 9 | Không | 9 |
| 6 | 1 | Có: 1 × 2 | 2 |
| 7 | 2 | Không | 2 |
| 8 | 0 | Có: 0 × 2 | 0 |
| 9 | 4 | Không | 4 |
| 10 | 8 | Có: 8 × 2 = 16, trừ 9 | 7 |
| **Tổng** | | | **40** |

Vì `40 % 10 == 0`, mã `JT8402193752` có chữ số kiểm tra hợp lệ.

## 5. Chi phí chép chuỗi khi dùng `text[1:]`

Với chuỗi có `n` ký tự, mỗi lần gọi đệ quy tạo lát cắt ngắn hơn một ký tự. Số ký tự phải chép lần lượt là:

`(n - 1) + (n - 2) + ... + 2 + 1 + 0`

Tổng bằng:

`n(n - 1) / 2`

Do đó tổng số ký tự phải chép là `n(n-1)/2`, thuộc độ phức tạp thời gian **O(n²)**. Độ sâu đệ quy là O(n). Với chuỗi rất dài, ngoài chi phí chép chuỗi còn có nguy cơ vượt giới hạn độ sâu đệ quy của Python.

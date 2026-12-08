# Phân tích và thiết kế: minigame Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Ghi lượt (`add_turn(turns, text)` → số nguyên mã) | chuỗi " 000999 " → số nguyên 0–999999 | `Đã ghi lượt của 000999. Tổng 9 lượt.` | Bẫy 5: "1000000", "12a", "-5", rỗng in `Lỗi: Mã người dùng phải là số từ 0 đến 999999`, list giữ nguyên |
| 2. Danh sách người chơi (menu phụ chọn 1/2) | danh sách lượt + lựa chọn giải pháp | `5 người chơi: 100245, 532001, 777777, 000003, 888120` (đủ 6 chữ số, tối đa 10 mã) | Bẫy 3: rỗng in `0 người chơi:`; bẫy 1: mỗi người một lần theo lượt đầu; mã 0 và 999999 đứng nguyên (bẫy 2); menu phụ sai in `Lựa chọn không hợp lệ.` rồi về menu chính |
| 3. Số lượt một người (`count_turns`) | số nguyên mã | `100245 đã lắc 3 lượt.` | mã chưa chơi in `... đã lắc 0 lượt.`; nhập sai in `Lỗi: Mã người dùng phải là số từ 0 đến 999999` |
| 4. Đo | sizes = (2.000, 4.000, 8.000) | bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | — |
| 5. Thoát | "5" | `Đã khóa minigame. Tạm biệt!` | menu sai in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
main()
    turns = make_turns()
    lặp vô hạn:
        in menu, đọc choice
        match choice:
            "1": đọc text -> add_turn; thành công in "Đã ghi lượt của <mã 6 chữ>. Tổng <n> lượt."
                 ValueError -> "Lỗi: <thông báo>"
            "2": đọc pick; "1" -> unique_v1, "2" -> unique_v2, sai -> "Lựa chọn không hợp lệ." rồi về menu
                 in "<số người> người chơi: <10 mã đầu, mỗi mã đủ 6 chữ số>"
            "3": đọc text -> int, ngoài 0..999999 hoặc không phải số -> "Lỗi: Mã người dùng phải là số từ 0 đến 999999"
                 đúng -> "<mã 6 chữ> đã lắc <count_turns> lượt."
            "4": in header, duyệt benchmark(SIZES)
            "5": in lời chào, thoát
            _:   "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

Hàm nghiệp vụ không gọi input/print; mọi lỗi dữ liệu tung ValueError đúng thông báo đề, main bắt và in tiền tố "Lỗi: ".

## 3. Hai giải pháp

### Giải pháp 1

Ý tưởng: đúng nghĩa công cụ hiện tại — duyệt từng lượt, dò **toàn bộ danh sách kết quả** xem mã đã có chưa, chưa thì ghi thêm. Dễ hiểu nhưng mỗi mã mới lại phải so với mọi người đứng trước.

Minh họa 8 lượt mẫu `[100245, 532001, 100245, 777777, 532001, 100245, 3, 888120]`: lượt 1 so 0 phần tử; lượt 3 (100245) so với [100245, 532001] → 2 phép so rồi loại; lượt 8 (888120) so trọn 4 người đã có, không khớp nên ghi thêm. Tổng cộng 0+1+2+2+3+3+4+4 = 21 phép so cho 8 lượt.

Mã giả:

```text
unique_v1(turns)
    players = []
    cho user trong turns:
        da_co = False
        cho seen trong players:
            neu seen == user: da_co = True; dung vong trong
        neu khong da_co: players.append(user)
    tra ve players
```

Trường hợp xấu nhất (mọi lượt là người mới, không trùng): phải xét 0 + 1 + ... + (n−1) = **n·(n−1)/2 phần tử** — O(n²). Với 300.000 lượt là gần 45 tỷ phép so.

### Giải pháp 2

Ý tưởng: mã người dùng là **số nguyên bị chặn trong 0..999999** — chính tính chất này cho phép dùng mã làm **chỉ số trực tiếp** vào một bảng cờ 1.000.000 ô khởi tạo toàn 0 (mảng byte), không cần dò gì cả: nhìn `seen[user]` là biết đã gặp hay chưa. Đây là đánh đổi bộ nhớ lấy tốc độ: cấp một bảng cố định trước khi duyệt, mỗi lượt đúng một phép truy cập O(1). dict/set làm y vậy nhưng bị thư viện nội bộ khóa, nên dùng mảng byte.

Minh họa đúng 8 lượt mẫu: bảng cờ 0..999999 toàn 0; lượt 1 đọc `seen[100245]`=0 → đặt 1, ghi 100245; lượt 3 đọc lại `seen[100245]`=1 → bỏ, 0 phép dò; cứ thế mỗi lượt đúng 1 lần đọc bảng. Kết quả `[100245, 532001, 777777, 3, 888120]` như giải pháp 1.

Mã giả:

```text
unique_v2(turns)
    seen = mang byte 1.000.000 o, tat = 0
    players = []
    cho user trong turns:
        neu seen[user] == 0:
            seen[user] = 1
            players.append(user)
    tra ve players
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n²) số phép so; 16,7 / 65,5 / 269,9 ms cho n = 2.000 / 4.000 / 8.000 (n gấp đôi, thời gian gấp bốn); 100.000 lượt đo thật 41,3 s, ngoại suy 300.000 lượt ≈ **6,2 phút** | O(n) + cấp bảng cố định; 0,19 / 0,27 / 0,45 ms cùng ba cỡ n; 300.000 lượt đo thật **0,015 s** |
| Bộ nhớ phụ (getsizeof) | chỉ list kết quả | bảng cờ `sys.getsizeof(bytearray(1000000))` = **1.000.057 byte (~1 MB)** cố định bất kể n, cộng list kết quả (150.001 mã: 1.283.160 byte ≈ 1,2 MB) — tổng ~2,3 MB |
| Độ dễ đọc | gần như dịch nguyên văn "đã có chưa" | ngắn hơn, cần hiểu ý "mã là chỉ số" |
| Dễ bảo trì | không phụ thuộc gì mã người dùng | vỡ nếu mã vượt 999999 hoặc kiểu khác (phải thêm kiểm tra biên); ràng buộc đó đã có trong đặc tả |
| Phù hợp đợt 12.12 | hàng trăm nghìn lượt là chạy hàng phút, không kịp trao thưởng | mọi cỡ dữ liệu dưới 0,1 s, dư trần 1 giây ~65 lần |

Phiên bản Python, máy đo: Python 3.14.10, laptop i5-13420H, timeit number=1 qua `benchmark(SIZES)`.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 2.000 | 16,7 | 0,19 |
| 4.000 | 65,5 | 0,27 |
| 8.000 | 269,9 | 0,45 |

Lựa chọn và lý do: giải pháp 2 cho danh sách người chơi chính thức trong thông báo kết quả. Bảng trên: cùng kết quả trên 200 bộ ngẫu nhiên và bộ mẫu; giải pháp 2 xử lý 300.000 lượt trong 0,015 s (đề yêu cầu dưới 1 giây) còn giải pháp 1 ở 100.000 lượt đã tốn 41,3 s; giá phải trả là ~1 MB bảng cờ cố định — không đáng so với thiết bị vận hành. Giải pháp 1 giữ làm đối chứng trong menu phụ và `benchmark` vì nó là cách công cụ hiện tại đang chạy và là cách dễ nghĩ tới đầu tiên.

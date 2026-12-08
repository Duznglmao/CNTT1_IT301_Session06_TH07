"""Chương trình menu dòng lệnh minigame Shopee. Chạy: python main.py"""
from lac_xu import make_turns, add_turn, unique_v1, unique_v2, count_turns, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - MINIGAME LẮC XU =====")
    print("1. Ghi lượt tham gia")
    print("2. Danh sách người chơi")
    print("3. Số lượt của một người")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    turns = make_turns()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ")
        match choice:
            case "1":
                try:
                    user = add_turn(turns, input("Mã người dùng: "))
                    print(f"Đã ghi lượt của {user:06d}. Tổng {len(turns)} lượt.")
                except ValueError as error:
                    print("Lỗi:", error)
            case "2":
                pick = input("1. Giải pháp 1  2. Giải pháp 2\nChọn giải pháp: ")
                if pick == "1":
                    players = unique_v1(turns)
                elif pick == "2":
                    players = unique_v2(turns)
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue
                shown = ", ".join(f"{user:06d}" for user in players[:10])
                print(f"{len(players)} người chơi: {shown}")
            case "3":
                try:
                    user = int(input("Mã người dùng: "))
                    if not 0 <= user <= 999999:
                        raise ValueError
                    print(f"{user:06d} đã lắc {count_turns(turns, user)} lượt.")
                except ValueError:
                    print("Lỗi: Mã người dùng phải là số từ 0 đến 999999")
            case "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms1, ms2 in benchmark(SIZES):
                    print(f"{n} | {ms1:.1f} | {ms2:.1f}")
            case "5":
                print("Đã khóa minigame. Tạm biệt!")
                return
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

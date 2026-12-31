"""Chương trình menu dòng lệnh tìm kỳ dòng tiền thấp nhất Techcombank. Chạy: python main.py"""
from dong_tien import make_flows, check_days, choose, scan_many, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== TECHCOMBANK - KỲ DÒNG TIỀN THẤP NHẤT =====")
    print("1. Xem dòng tiền từng ngày")
    print("2. Chọn giải pháp")
    print("3. Tìm kỳ thấp nhất")
    print("4. Tìm cho nhiều độ dài kỳ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_period(k, start, total):
    """Có sẵn. In một kỳ: "Kỳ 3 ngày: ngày 6 đến 8, dòng tiền ròng -41 triệu"."""
    print("Kỳ %d ngày: ngày %d đến %d, dòng tiền ròng %+d triệu" % (k, start, start + k - 1, total))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    flows = make_flows()
    algo = 2
    find_fn = choose("2")
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            print("Dòng tiền ròng (triệu đồng): " + ", ".join("%+d" % x for x in flows))
            print("Có %d ngày" % len(flows))
        elif choice == "2":
            print("1. Cộng lại từng kỳ")
            print("2. Cửa sổ trượt")
            which = input("Chọn giải pháp (1-2): ")
            try:
                find_fn = choose(which)
                algo = int(which.strip())
                print("Đang dùng giải pháp %d" % algo)
            except ValueError as error:
                print("Lỗi:", error)
        elif choice == "3":
            try:
                k = check_days(input("Số ngày của kỳ: "), len(flows))
                start, total = find_fn(flows, k)
                show_period(k, start, total)
            except ValueError as error:
                print("Lỗi:", error)
        elif choice == "4":
            text = input("Các số ngày của kỳ (cách nhau bằng dấu ;): ")
            try:
                for k, start, total in scan_many(find_fn, flows, text):
                    show_period(k, start, total)
            except ValueError as error:
                print("Lỗi:", error)
        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for size, t1, t2 in benchmark():
                print("n=%d | %.1f | %.2f" % (size, t1, t2))
        elif choice == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()

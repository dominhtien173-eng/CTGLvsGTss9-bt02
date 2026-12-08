"""Menu tương tác cho Agribank Pending Transfers CLI."""

import time
from lenh_cho import TransferLine, make_line, money, measure_memory


def valid_account(account):
    """Tài khoản nhận phải gồm đúng 13 chữ số."""
    return len(account) == 13 and account.isdigit()


def parse_amount(raw_amount):
    """Trả về số tiền hợp lệ hoặc None."""
    try:
        amount = int(raw_amount.strip())
    except (ValueError, AttributeError):
        return None
    if amount < 10_000 or amount > 500_000_000:
        return None
    return amount


def show_pending(line):
    """In các lệnh đang chờ và tổng số lệnh, tổng tiền."""
    total_amount = 0
    total_count = 0
    for node in line.iter_nodes():
        print(f"{node.code} | {node.account} | {money(node.amount)}")
        total_amount += node.amount
        total_count += 1
    if total_count == 0:
        print("Không có lệnh chuyển tiền chờ xử lý.")
    print(f"Tổng: {total_count} lệnh, {money(total_amount)}")


def enter_transfer(line, next_code_number):
    """Nhận dữ liệu, kiểm tra và thêm một lệnh; trả về bộ đếm mã."""
    account = input("Tài khoản nhận: ").strip()
    if not valid_account(account):
        print("Lỗi: Số tài khoản phải gồm 13 chữ số")
        return next_code_number

    raw_amount = input("Số tiền: ").strip()
    amount = parse_amount(raw_amount)
    if amount is None:
        print("Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
        return next_code_number

    code = f"LC{next_code_number:04d}"
    line.add_last(code, account, amount)
    print(f"Đã nhập {code}: {money(amount)}. Còn {len(line)} lệnh chờ.")
    return next_code_number + 1


def process_transfers(line):
    """Xử lý tối đa k lệnh theo FIFO."""
    raw_count = input("Số lệnh cần xử lý (k): ").strip()
    try:
        count = int(raw_count)
    except ValueError:
        print("Lỗi: k phải là số nguyên dương")
        return
    if count <= 0:
        print("Lỗi: k phải là số nguyên dương")
        return
    if len(line) == 0:
        print("Không còn lệnh chờ để xử lý.")
        return

    processed = 0
    while processed < count:
        node = line.remove_first()
        if node is None:
            break
        print(f"Đã xử lý {node.code} | {node.account} | {money(node.amount)}")
        processed += 1
    print(f"Đã xử lý {processed} lệnh. Còn {len(line)} lệnh chờ.")


def benchmark():
    """Đo riêng thời gian lấy hết phần tử; khởi tạo dữ liệu ngoài vùng đo."""
    print("n | pop(0) (ms) | remove_first (ms)")
    measurements = []

    for count in (10_000, 20_000, 40_000):
        # Tạo dữ liệu trước khi bắt đầu tính giờ.
        python_queue = [None] * count
        linked_queue = TransferLine()
        for index in range(count):
            linked_queue.add_last(f"LC{index + 1:04d}", "1500201234567", 10_000)

        start_time = time.perf_counter()
        while python_queue:
            python_queue.pop(0)
        list_elapsed = (time.perf_counter() - start_time) * 1000

        start_time = time.perf_counter()
        while linked_queue.remove_first() is not None:
            pass
        linked_elapsed = (time.perf_counter() - start_time) * 1000

        measurements.append((count, list_elapsed, linked_elapsed))
        print(f"{count} | {list_elapsed:.1f} | {linked_elapsed:.1f}")

    list_slot_bytes, node_bytes = measure_memory()
    print(f"Bộ nhớ mỗi phần tử: list {list_slot_bytes} byte, node {node_bytes} byte")
    difference_kib = (node_bytes - list_slot_bytes) * 40_000 / 1024
    print(f"Chênh lệch với 40.000 phần tử: {difference_kib:.1f} KiB")

    print("Tỷ lệ thời gian khi n gấp đôi:")
    for index in range(1, len(measurements)):
        previous = measurements[index - 1]
        current = measurements[index]
        list_ratio = current[1] / previous[1] if previous[1] else 0
        linked_ratio = current[2] / previous[2] if previous[2] else 0
        print(
            f"{current[0]}: pop(0) x{list_ratio:.2f}, "
            f"remove_first x{linked_ratio:.2f}"
        )


def main():
    """Chạy menu đến khi người dùng chọn thoát."""
    line = make_line()
    next_code_number = 5

    while True:
        print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
        print("1. Xem lệnh chờ")
        print("2. Nhập lệnh")
        print("3. Xử lý lệnh")
        print("4. Đo so sánh với list")
        print("5. Thoát")
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            show_pending(line)
        elif choice == "2":
            next_code_number = enter_transfer(line, next_code_number)
        elif choice == "3":
            process_transfers(line)
        elif choice == "4":
            benchmark()
        elif choice == "5":
            print("Đã thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ.")
        print()


if __name__ == "__main__":
    main()

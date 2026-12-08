"""Cấu trúc hàng đợi liên kết đơn cho Agribank Pending Transfers CLI."""

import sys


class Node:
    """Node chứa một lệnh chuyển tiền và liên kết next."""

    def __init__(self, code, account, amount):
        self.code = code
        self.account = account
        self.amount = amount
        self.next = None


class TransferLine:
    """Hàng đợi FIFO có head, tail và size."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def __len__(self):
        return self.size

    def add_last(self, code, account, amount):
        """Thêm cuối trong O(1), không duyệt và không dùng list lưu hàng đợi."""
        new_node = Node(code, account, amount)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return new_node

    def remove_first(self):
        """Lấy đầu trong O(1); trả về node hoặc None nếu hàng đợi rỗng."""
        if self.head is None:
            return None
        removed = self.head
        self.head = removed.next
        removed.next = None
        self.size -= 1
        if self.head is None:
            self.tail = None
        return removed

    def iter_nodes(self):
        """Duyệt lần lượt các node để hiển thị; không tạo bản sao hàng đợi."""
        current = self.head
        while current is not None:
            yield current
            current = current.next


def money(amount):
    """Định dạng số tiền theo nhóm ba chữ số và thêm ký hiệu đồng."""
    return f"{amount:,}".replace(",", ".") + "đ"


def make_line():
    """Tạo hàng đợi mẫu gồm bốn lệnh theo đúng thứ tự."""
    line = TransferLine()
    line.add_last("LC0001", "1500201234567", 2_500_000)
    line.add_last("LC0002", "3100205551234", 15_000_000)
    line.add_last("LC0003", "1500209876543", 750_000)
    line.add_last("LC0004", "5400201112223", 120_000_000)
    return line


def measure_memory():
    """Trả về (byte mỗi ô list, byte mỗi node) theo sys.getsizeof."""
    empty_list_size = sys.getsizeof([])
    one_slot_list_size = sys.getsizeof([None])
    list_slot_bytes = one_slot_list_size - empty_list_size

    sample_node = Node("LC0001", "1500201234567", 2500000)
    node_bytes = sys.getsizeof(sample_node)
    # Tính cả dictionary thuộc tính nếu class không dùng __slots__.
    if hasattr(sample_node, "__dict__"):
        node_bytes += sys.getsizeof(sample_node.__dict__)
    return list_slot_bytes, node_bytes

# -*- coding: utf-8 -*-
"""Các loại lỗi của hệ thống. Mỗi lỗi nói rõ lý do để hiện cho người dùng (KHUNG nguyên tắc 8)."""


class LoiKmdg(Exception):
    """Lỗi chung."""


class ToHopCam(LoiKmdg):
    """Tổ hợp cấm ghép C1–C7 (KHUNG mục 5)."""

    def __init__(self, ma: str, ly_do: str):
        self.ma = ma
        self.ly_do = ly_do
        super().__init__(f"{ma}: {ly_do}")


class NgoaiPhamVi(LoiKmdg):
    """Phần ngoài phạm vi bản 1 (CLAUDE.md quy tắc 7)."""


class ChuaCoNguon(LoiKmdg):
    """Sách chủ đạo chưa có nguồn cho phần này; không tự đoán."""


class ChuaHoTro(LoiKmdg):
    """Giá trị biến thể có nguồn nhưng quy tắc chưa đủ chi tiết để lập trình."""

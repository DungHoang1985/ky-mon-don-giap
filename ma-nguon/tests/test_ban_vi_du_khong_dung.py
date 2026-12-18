# -*- coding: utf-8 -*-
"""Bàn ví dụ TKCM / KNCM không dùng làm đáp án (cột `khong_dung`; anh Dũng chốt 10/11/2026).

Quyết định: hệ thống chỉ định cục theo Tháo Bổ — không làm siêu thần, không làm trí nhuận (sách gọi chung hai thứ
là 「置闰法」; tác giả bỏ phép này từ 1997, KNCM tr.pdf 265, 402). Bàn lập theo phép đó đánh dấu `L1`: không so bước
ngày giờ → cục, lưới 9 ô vẫn là đáp án L2 theo cục sách ghi. Bàn lập sai (tác giả tự nêu, hoặc đếm sai Trực Sử /
đảo địa can mà lời luận đọc theo bản sai) đánh dấu `tat_ca`: không dùng ở bước nào.

Kiểm: danh sách đánh dấu đúng như đã chốt; mọi bàn so được cục mà KHÔNG đánh dấu đều khớp Tháo Bổ V32 (a); mọi bàn
đánh dấu `L1` so được đều lệch Tháo Bổ (không đánh dấu thừa).
"""
import re

import pytest
from conftest import doc_csv, gio_bk

from kmdg.l0_lich import tu_tru
from kmdg.l1_cuc import dinh_cuc_thao_bo

CHI = "子丑寅卯辰巳午未申酉戌亥"
BAN = doc_csv("TKCM_ban_vi_du.csv") + doc_csv("KNCM_ban_vi_du.csv")
# Ngày dương đổi tay cho bàn chỉ ghi âm lịch (xem test_so_hoa_vi_du_kncm.py)
DOI_TAY = {"KNCM-099": "1974-12-06 17:30"}


def _ten(sach, *so):
    return {f"{sach}-{i:03d}" for i in so}


# 30 bàn siêu thần (bàn siêu thần thứ 31, TKCM-039, nằm ở nhóm lập sai) + 2 bàn trí nhuận (TKCM-106, KNCM-009) + 1 bàn học viên sai nguyên (KNCM-069)
CHI_BO_L1 = (_ten("TKCM", 4, 11, 16, 26, 30, 31, 35, 40, 54, 55, 62, 68, 69, 73, 82, 84, 88, 97, 106, 107, 110, 119, 122)
             | _ten("KNCM", 7, 9, 29, 43, 45, 69, 88, 89, 96, 99))
# 3 bàn tác giả tự nêu sai (KNCM-095, -108, -109) + 4 bàn lập sai sách không đính chính
# (TKCM-039, -098, KNCM-040 đếm sai cung Trực Sử; TKCM-092 đảo địa can cung 2 và 5)
BO_TAT_CA = _ten("TKCM", 39, 92, 98) | _ten("KNCM", 40, 95, 108, 109)


def _pham_vi(b):
    return b["khong_dung"].partition("—")[0].strip()


def _thoi_diem(c):
    if re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d~?", c):
        return gio_bk(c[:16])
    m = re.fullmatch(rf"(\d{{4}}-\d\d-\d\d) ([{CHI}])时", c)
    return gio_bk(f"{m.group(1)} {CHI.index(m.group(2)) * 2:02d}:00") if m else None


def test_danh_sach_khong_dung():
    assert {b["ma"] for b in BAN if _pham_vi(b) == "L1"} == CHI_BO_L1
    assert {b["ma"] for b in BAN if _pham_vi(b) == "tat_ca"} == BO_TAT_CA
    assert all(_pham_vi(b) in ("", "L1", "tat_ca") for b in BAN)
    assert all(b["khong_dung"].partition("—")[2].strip() for b in BAN if b["khong_dung"])


def test_so_ban_con_dung():
    """241 bàn (thêm KNCM-118 tr.pdf 436 ở lượt 0b, 11/11/2026): 234 bàn dùng lưới làm đáp án L2 (bỏ 7 bàn lập sai);
    33 bàn nữa không so bước ngày giờ → cục."""
    assert len(BAN) == 241
    assert len(BO_TAT_CA) == 7 and len(CHI_BO_L1) == 33 and not BO_TAT_CA & CHI_BO_L1
    assert sum(_pham_vi(b) != "tat_ca" for b in BAN) == 234
    assert sum(_pham_vi(b) == "" for b in BAN) == 201


def test_ban_lech_co_ma_thi_co_danh_dau():
    """Bàn mang mã lệch cục (L1_*), sai Trực Sử, sai địa bàn đều phải được đánh dấu; lệch trụ giờ do người lập
    ghi sai (tác giả nêu) cũng vậy. Lệch do sách in sai ngày dương / in sai một chữ thì không cần."""
    for b in BAN:
        if re.search(r"L1_\w+ —|L2_truc_su —|L2_dia_ban_sai —", b["lech_da_biet"]):
            assert b["khong_dung"], b["ma"]


CO_THOI_DIEM = [b for b in BAN if _thoi_diem(DOI_TAY.get(b["ma"], b["cong_lich"]))]


# Bàn sách in sai ngày dương lịch: trụ ngày sách ghi ≠ trụ ngày máy tính từ ngày in (mã lệch L0_ngay_duong_lich trong
# bảng bàn ví dụ, lý do chi tiết ở đó). Trước Đợt 2 (13/11/2026) test bỏ qua (skip) mọi bàn lệch ngày, nên nếu tu_tru hỏng
# thì 231 test thành "bỏ qua" chứ không báo hỏng (audit V10). Nay: lệch ngày phải đúng danh sách này, cả hai chiều.
NGAY_LECH = {
    "TKCM-033": "sách in 1997-04-07 10:00 (tr.pdf 245); trụ ngày 丁亥 sách ghi là ngày 1997-04-15",
    "TKCM-042": "sách in 1996-03-21 11:10 (tr.pdf 268); trụ ngày 戊午 sách ghi là ngày 1996-03-22",
    "KNCM-017": "sách in 1998-03-18 20:00; trụ ngày 丙寅 sách ghi là ngày 1998-03-20",
}


def test_ngay_lech_co_ten_co_ma_lech():
    ma = {b["ma"]: b for b in CO_THOI_DIEM}
    for k in NGAY_LECH:
        assert k in ma and "L0_ngay_duong_lich" in ma[k]["lech_da_biet"], k


@pytest.mark.parametrize("b", CO_THOI_DIEM, ids=lambda b: b["ma"])
def test_ban_khong_danh_dau_thi_khop_thao_bo(b):
    """So cả bàn sách chỉ ghi thời thần (giữa thời thần). Trụ ngày lệch máy chỉ được ở bàn có tên trong NGAY_LECH (lệch
    mà không có tên → hỏng; có tên mà hết lệch → hỏng, để xóa tên thừa); bàn lệch ngày không so cục."""
    tt = tu_tru(_thoi_diem(DOI_TAY.get(b["ma"], b["cong_lich"])))
    assert (tt.ngay != b["ngay"]) == (b["ma"] in NGAY_LECH), (b["ma"], b["ngay"], tt.ngay)
    if b["ma"] in NGAY_LECH:
        return
    c = dinh_cuc_thao_bo(tt.tiet_khi.ten, b["ngay"], b["gio"])
    khop = (c.don, c.cuc) == (b["don"], int(b["cuc"]))
    if _pham_vi(b) == "":
        assert khop
    elif _pham_vi(b) == "L1":
        assert not khop

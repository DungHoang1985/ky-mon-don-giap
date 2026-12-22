# -*- coding: utf-8 -*-
"""Bàn ví dụ Chuyển Bàn của TKCM số hóa từ ảnh (lượt 1a: tr.pdf 70–300; lượt 1b: tr.pdf 301–458;
KE_HOACH_L2_CHUYEN_BAN mục 4, T4, T10).

Kiểm: CSV trên đĩa đúng bằng kết quả script từ tệp chép (không cũ); tự kiểm 0 lỗi; mỗi bàn đủ trang, người lập,
chữ in tiêu đề; L0–L1 (tứ trụ, cục Tháo Bổ V32 a, tuần, Trực Phù, Trực Sử) khớp máy, trừ bàn lệch đã biết có tên.
Phần L2 (9 ô) để lượt 3 so với mã `l2_chuyen_ban`.
"""
import re

import pytest
from conftest import doc_csv, gio_bk

from cong_cu.so_hoa_vi_du_tkcm import COT_BAN, COT_O, csv_chu, duong_dan, so_hoa
from kmdg.l0_lich import tu_tru
from kmdg.l1_cuc import dinh_cuc_thao_bo, tham_so_cuc

VAO, RA_BAN, RA_O = duong_dan("TKCM")
# Bản xuất công khai không có tệp chép (chữ sách): các ca so với tệp chép bị bỏ qua ở CI, ca so CSV với máy vẫn chạy.
# Ở kho đủ mà mất tệp chép thì LOI là None và các ca đó trượt.
BAN, O, LOI = so_hoa("TKCM", VAO.read_text(encoding="utf-8")) if VAO.exists() else (None, None, None)
BAN_CSV = doc_csv(RA_BAN.name)


def _ten(*so):
    return {f"TKCM-{i:03d}" for i in so}


# Bàn lệch đã biết (xem ảnh lần hai 10/11/2026; lý do ghi ở cột lech_da_biet). Bàn lệch mới → test hỏng.
LECH_TU_TRU = {
    "L0_ngay_duong_lich": _ten(33, 42),          # ngày dương lịch sách in lệch tứ trụ
    "L0_tru_thang": _ten(97, 107),               # trụ tháng sách đổi từ đầu ngày giao 小暑 (giờ giao 15:30)
}
LECH_L1_CUC = {
    # sách dùng tiết kế tiếp + nguyên theo phù đầu (phù đầu đến trước tiết 1–9 ngày); 026, 054 lượt 1a xếp
    # "đổi tiết trước giờ giao", lượt 1b xếp lại vì cùng một quy tắc giải thích mọi bàn
    "L1_sieu_than": _ten(4, 11, 16, 26, 30, 31, 35, 39, 40, 54, 55, 62, 68, 69, 73, 82, 84, 88, 110,
                         119, 122),  # 119, 122: sách chỉ ghi thời thần, so ở test_ban_vi_du_khong_dung.py
    "L1_tri_nhuan": _ten(106),                   # nhuận 芒种 1996 (học viên 袁炜文)
}
LECH_TRUC_SU = {"L2_truc_su": _ten(39, 98)}      # đếm sai cung Trực Sử, cả vòng môn lệch theo
LECH_L2 = {
    "L2_in_sai": _ten(2, 46, 72, 123),           # in sai một chữ trong ô (002: lượt 4 kiểm lại 10/11/2026)
    "L2_dia_ban_sai": _ten(92),                  # học viên đảo địa can cung 2 và cung 5
}
NHOM = (LECH_TU_TRU, LECH_L1_CUC, LECH_TRUC_SU, LECH_L2)


def _hop(nhom):
    return set().union(*nhom.values())


def test_tu_kiem_khong_loi():
    assert LOI == []


def test_csv_dung_bang_tep_chep():
    """CSV trên đĩa = chạy lại script (tái lập; quên chạy script sau khi sửa tệp chép thì hỏng)."""
    assert RA_BAN.read_text(encoding="utf-8") == csv_chu(BAN, COT_BAN)
    assert RA_O.read_text(encoding="utf-8") == csv_chu(O, COT_O)


def test_pham_vi_luot_1a_1b():
    """123 bàn có lưới trong tr.pdf 70–458 (1a: 58 bàn tr.pdf 70–300; 1b: 65 bàn tr.pdf 301–458), mỗi bàn 9 ô;
    mã liên tục, trang tăng dần."""
    assert [b["ma"] for b in BAN] == [f"TKCM-{i:03d}" for i in range(1, 124)]
    assert all(70 <= b["tr_pdf"] <= 458 for b in BAN)
    assert [b["tr_pdf"] for b in BAN] == sorted(b["tr_pdf"] for b in BAN)
    assert sum(b["tr_pdf"] <= 300 for b in BAN) == 58
    assert len(O) == 9 * len(BAN)


@pytest.mark.parametrize("b", BAN_CSV, ids=lambda b: b["ma"])
def test_moi_ban_du_nguon(b):
    assert int(b["tr_in"]) == int(b["tr_pdf"]) - 20
    assert b["nguoi_lap"].split(" (")[0] in {"tác giả", "học viên", "sách dẫn"}
    assert b["tieu_de"] and b["don"] in "阳阴" and 1 <= int(b["cuc"]) <= 9 and len(b["gio"]) == 2


def test_danh_sach_lech_co_ly_do():
    co_lech = {b["ma"] for b in BAN_CSV if b["lech_da_biet"]}
    assert co_lech == set().union(*(_hop(n) for n in NHOM))


@pytest.mark.parametrize("b", [b for b in BAN_CSV if b["lech_da_biet"]], ids=lambda b: b["ma"])
def test_ma_lech_khop_danh_sach(b):
    """Mã ghi ở đầu mỗi lý do (`MÃ — lý do`) đúng bằng các nhóm có tên bàn này."""
    ma_ghi = set(re.findall(r"(?:^|; )(L\d_\w+) —", b["lech_da_biet"]))
    ma_test = {ma for n in NHOM for ma, ds in n.items() if b["ma"] in ds}
    assert ma_ghi == ma_test


@pytest.mark.parametrize("b", BAN_CSV, ids=lambda b: b["ma"])
def test_l1_tham_so_tu_cuc_sach_ghi(b):
    """Tuần, Trực Phù, Trực Sử, cung Trực Sử tính từ độn + cục + giờ sách ghi. Chuyển Bàn: tuần thủ ở 5 →
    Trực Phù 禽, Trực Sử 死 (TKCM tr.pdf 116 [in 96]). Sách ghi cung 5 hoặc ghi thẳng cung ký 2 (tr.pdf 431) đều được."""
    t = tham_so_cuc(b["don"], int(b["cuc"]), b["gio"])
    if b["tuan"]:
        assert b["tuan"] == t.tuan_thu
    assert b["truc_phu"] == t.truc_phu
    assert b["truc_su"] == ("死" if t.truc_su == "中" else t.truc_su)
    if b["cung_truc_su"]:
        ky = 2 if t.cung_truc_su == 5 else t.cung_truc_su
        assert (int(b["cung_truc_su_ky"]) == ky) == (b["ma"] not in _hop(LECH_TRUC_SU))


CO_GIO = [b for b in BAN_CSV if re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d~?", b["cong_lich"])]


def test_so_ban_co_gio_phut():
    """80 bàn ghi đúng giờ:phút + 27 bàn ghi "khoảng" (`~`, giờ nằm gọn trong một thời thần)."""
    assert len(CO_GIO) == 107
    assert sum(b["cong_lich"].endswith("~") for b in CO_GIO) == 27


@pytest.mark.parametrize("b", CO_GIO, ids=lambda b: b["ma"])
def test_l0_l1_tu_gio_phut(b):
    """Giờ Bắc Kinh như sách ghi (bàn 1937–1998, ngoài giai đoạn giờ mùa hè 1986–1991)."""
    tt = tu_tru(gio_bk(b["cong_lich"][:16]))
    khop_tt = (tt.nam, tt.thang, tt.ngay, tt.gio) == (b["nam"], b["thang"], b["ngay"], b["gio"])
    assert khop_tt == (b["ma"] not in _hop(LECH_TU_TRU))
    if khop_tt:
        c = dinh_cuc_thao_bo(tt.tiet_khi.ten, tt.ngay, tt.gio)
        assert ((c.don, c.cuc) == (b["don"], int(b["cuc"]))) == (b["ma"] not in _hop(LECH_L1_CUC))

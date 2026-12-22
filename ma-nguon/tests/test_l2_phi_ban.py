# -*- coding: utf-8 -*-
"""T5 — 1080 bàn so đáp án; T6 — so chữ in thô của sách; T7 — ám can."""
import pytest
from conftest import doc_csv

from kmdg.bien_the import ThamSo
from kmdg.l2_phi_ban import lap_ban

TRUONG = ["thien_than", "thien_sao", "thien_can", "mon", "truc_su", "dia_than", "dia_can", "ten_cung", "sao_goc", "mon_goc"]
DONG_NGHIA = {"值": "符", "玄": "元", "已": "己"}  # như ma-nguon/cong_cu/so_bang_cq.py


def gia_tri(o, truong):
    v = getattr(o, truong)
    return ("1" if v else "") if truong == "truc_su" else v


def so_bang(ten):
    """{(mã bàn, cung, trường): (chữ trong bảng, giá trị mã)} các trường khác nhau; và tổng số trường đã so."""
    cache, lech, tong = {}, {}, 0
    for r in doc_csv(ten):
        k = (r["don"], int(r["cuc"]), r["gio"])
        if k not in cache:
            cache[k] = lap_ban(*k)
        o = cache[k][int(r["cung"])]
        for t in TRUONG:
            tong += 1
            v = DONG_NGHIA.get(r[t], r[t])
            if v != gia_tri(o, t):
                lech[(r["ma_ban"], r["cung"], t)] = (r[t], gia_tri(o, t))
    return lech, tong, len(cache)


def test_1080_ban_khop_dap_an():
    lech, tong, so_ban = so_bang("CQ_phi_ban_1080_dap_an.csv")
    assert (so_ban, tong) == (1080, 97200)
    assert lech == {}, f"{len(lech)} trường lệch, vd. {list(lech.items())[:5]}"


def test_so_chu_in_tho_dung_cac_o_loi_in_da_biet():
    """So chữ in gốc (CQ_phi_ban_1080.csv): chỗ khác phải đúng bằng các ô lỗi in đã kết luận (CQ_phi_ban_lech.csv,
    đã xem ảnh trang 04/11), cả chữ in lẫn giá trị đúng — không thêm, không bớt."""
    lech, _, _ = so_bang("CQ_phi_ban_1080.csv")
    da_biet = {(r["ma_ban"], r["cung"], r["truong"]): (r["gia_tri_in"], r["gia_tri_quy_tac"])
               for r in doc_csv("CQ_phi_ban_lech.csv")}
    assert len(da_biet) == 274
    assert lech == da_biet


# Ám can (L2-YT-10, CQ tr.pdf 252 [in 237]): cung -> can
@pytest.mark.parametrize("don,cuc,gio,mong_doi", [
    ("阳", 8, "丙辰", {6: "丙", 7: "丁", 8: "戊", 9: "己", 1: "庚", 2: "辛", 3: "壬", 4: "甲", 5: "乙"}),
    ("阴", 3, "壬申", {4: "壬", 3: "甲", 2: "乙", 1: "丙", 9: "丁", 8: "戊", 7: "己", 6: "庚", 5: "辛"}),
])
def test_am_can_vi_du_CQ(don, cuc, gio, mong_doi):
    b = lap_ban(don, cuc, gio)
    assert {p: b[p].am_can for p in range(1, 10)} == mong_doi


def test_am_can_gio_at_dau_V25():
    # CQ tr.pdf 256 [in 241], ví dụ 11: giờ Ất Dậu, Dương 7 — Ất ở Khảm (cung Trực Sử), trên địa bàn Tân
    b = lap_ban("阳", 7, "乙酉")
    assert b.cuc.cung_truc_su == 1 and b[1].am_can == "乙" and b[1].dia_can == "辛"
    # V25 b, CQ tr.pdf 267 [in 252], ví dụ 22: Đinh Mão, Âm 1 — 丁 ở Trung rồi 丙4 乙3 戊2 己1 庚9 辛8 壬7 癸6
    b = lap_ban("阴", 1, "丁卯", ThamSo(V25="b"))
    assert {p: b[p].am_can for p in range(1, 10)} == \
           {5: "丁", 4: "丙", 3: "乙", 2: "戊", 1: "己", 9: "庚", 8: "辛", 7: "壬", 6: "癸"}
    # V25 b chỉ áp cho giờ Ất/Đinh
    assert [lap_ban("阴", 1, "丙寅", ThamSo(V25="b"))[p].am_can for p in range(1, 10)] == \
           [lap_ban("阴", 1, "丙寅")[p].am_can for p in range(1, 10)]


def test_can_gio_o_trung_5_dat_thang_V3():
    """L2-KG-11, CQ tr.pdf 107 [in 92]: Dương 6 giờ Ất Sửu có 「符心戊 杜」 ở giữa."""
    o = lap_ban("阳", 6, "乙丑")[5]
    assert (o.thien_than, o.thien_sao, o.thien_can, o.mon) == ("符", "心", "戊", "杜")

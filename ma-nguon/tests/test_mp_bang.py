# -*- coding: utf-8 -*-
"""Bảng Minh Pháp chép ở lượt 0a (du-lieu-kiem-thu/MP_bang_*.csv, MP_TXL_*.csv): đủ dòng, và đối chiếu chéo giữa MP-LD (sách chủ đạo)
với bảng của người giảng MP-TXL 2024. Lệch giữa hai nguồn phải có tên trong LECH_*."""
from collections import Counter

import pytest

from conftest import doc_csv
from kmdg.co_so import LUC_THAP, NGHI_TUAN_THU
from kmdg.l2_phi_ban import lap_ban

T17 = doc_csv("MP_bang_chinh_cach_tr17.csv")
G60 = doc_csv("MP_bang_bien_can_60_gio.csv")
PHU = doc_csv("MP_bang_phu_cach.csv")
B81 = doc_csv("MP_TXL_81_bien_can.csv")
C81 = doc_csv("MP_TXL_81_chu_du.csv")
TXL_PHU = doc_csv("MP_TXL_phu_cach.csv")

CAN10 = "甲乙丙丁戊己庚辛壬癸"
HANH = dict(zip(CAN10, "木木火火土土金金水水"))
SINH = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KHAC = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
DUONG = set("甲丙戊庚壬")
CHIN_CAN = "戊己庚辛壬癸丁丙乙"

# Ô bảng tr.17 khác quy tắc: lỗi bảng của người biên (QUYET_DINH P6: câu ca tr.pdf 16 「庚上加乙内侵局」).
LECH_T17 = {("庚", "乙", "外侵")}
# Tên 辅格 khác giữa MP-LD (chú tr.pdf 18–19) và MP-TXL tr.pdf 64 (ảnh đã đối): giữ cả hai, máy dùng tên MP-LD.
LECH_PHU = {"斗": "斗刀", "灭润": "减润"}


def ten_chinh_cach(t: str, d: str, theo_txl: bool = False) -> set[str]:
    """Tên 正格 của cặp (thiên t, địa d) theo điều kiện bảng MP-TXL tr.pdf 61–62; 正冲 / 背冲 theo MP-LD (theo_txl=False)
    hoặc theo chữ bảng MP-TXL (theo_txl=True)."""
    out = set()
    i, j = CAN10.index(t), CAN10.index(d)
    if j == (i + 1) % 10:
        out.add("进茹")
    if j == (i - 1) % 10:
        out.add("退茹")
    if (i - j) % 10 == 5:  # 五合
        out.add("上合下" if i < 5 else "下合上")
    if {HANH[t], HANH[d]} in ({"木", "金"}, {"火", "水"}) and abs(i - j) == 6:  # 甲庚, 乙辛, 丙壬, 丁癸
        if theo_txl:  # chữ bảng MP-TXL tr.pdf 61: 「正冲格 天盘木水，地盘金火」
            out.add("正冲" if HANH[t] in "木水" else "背冲")
        else:  # MP-LD tr.pdf 14 「正冲庚上忽加甲」 (甲 thiên trên 庚 địa, 下克上): 正冲 = địa khắc thiên
            out.add("正冲" if KHAC[HANH[d]] == HANH[t] else "背冲")
    if {t, d} in ({"戊", "辛"}, {"己", "壬"}, {"庚", "癸"}):
        out.add("支破")
    ht, hd = HANH[t], HANH[d]
    at, ad = t in DUONG, d in DUONG
    if SINH[ht] == hd:
        out.add({(1, 1): "耗气", (0, 0): "夺权", (1, 0): "交阴", (0, 1): "交阳"}[(at, ad)])
    if SINH[hd] == ht:
        out.add({(1, 1): "承权", (0, 0): "倚势", (0, 1): "获父", (1, 0): "得母"}[(at, ad)])
    if KHAC[ht] == hd:
        out.add({(1, 1): "外制", (0, 0): "外乱", (1, 0): "外侵", (0, 1): "外害"}[(at, ad)])
    if KHAC[hd] == ht:
        out.add({(1, 1): "内制", (0, 0): "内乱", (0, 1): "内侵", (1, 0): "内害"}[(at, ad)])
    return out


def lech_t17(bang, theo_txl: bool = False) -> set:
    return {(r["can_dia"], r["can_thien"], r["ten"]) for r in bang
            if r["ten"] not in ten_chinh_cach(r["can_thien"], r["can_dia"], theo_txl)}


def test_so_dong():
    assert len({(r["can_dia"], r["can_thien"]) for r in T17}) == 38 and len(T17) == 39
    assert len(G60) == 60 and {r["gio"] for r in G60} == set(LUC_THAP)
    assert len(PHU) == 25 and len({(r["cap"], r["hanh_cung"]) for r in PHU}) == 25
    for b, cot in ((B81, "can_dia"), (C81, "cung")):
        assert len(b) == 81 and len({(r["can_thien"], r[cot]) for r in b}) == 81
        assert set(Counter(r["nhom"] for r in b).values()) == {9}
        assert {r["tinh_chat"] for r in b} == {"吉格", "凶格"}


def test_tr17_khop_quy_tac_mp_txl():
    """38 ô bảng tr.17 (MP-LD) đúng điều kiện 正格 của MP-TXL, trừ ô lỗi đã có tên (P6)."""
    assert lech_t17(T17) == LECH_T17
    assert "内侵" in ten_chinh_cach("乙", "庚")


def test_xung_hoa_thuy_mp_txl_lech_mp_ld():
    """Chữ bảng MP-TXL 「天盘木水，地盘金火」 đảo 正冲 / 背冲 ở cặp 丙壬, 丁癸 so với MP-LD (正冲 = 下克上, tr.pdf 14):
    lệch có tên, máy theo MP-LD (L3M-XH-01)."""
    assert lech_t17(T17, theo_txl=True) - LECH_T17 == {("丙", "壬", "背冲"), ("壬", "丙", "正冲"), ("丁", "癸", "背冲"),
                                                        ("癸", "丁", "正冲")}


def test_tr17_ca_co_y_sai():
    sai = [dict(r) for r in T17]
    next(r for r in sai if r["ten"] == "获父")["ten"] = "得母"
    assert lech_t17(sai) - LECH_T17


def ten_phu_txl(cap_hanh: str, cung_hanh: str) -> str:
    """Tên 辅格 theo bảng MP-TXL tr.pdf 64: quan hệ hành cung với hành cặp 联茹."""
    if cung_hanh == cap_hanh:
        qh = "得比扶"
    elif SINH[cung_hanh] == cap_hanh:
        qh = "得生助"
    elif KHAC[cung_hanh] == cap_hanh:
        qh = "受克制"
    elif SINH[cap_hanh] == cung_hanh:
        qh = "受脱泄"
    else:
        qh = "被耗损"
    r = next(r for r in TXL_PHU if r["dieu_kien"].startswith(qh) and f"{cap_hanh}联茹格" in r["dieu_kien"])
    return r["ten"].removesuffix("格")


@pytest.mark.parametrize("r", PHU, ids=lambda r: r["cap"] + r["hanh_cung"])
def test_phu_cach_mp_ld_khop_mp_txl(r):
    assert LECH_PHU.get(r["ten_chu"], r["ten_chu"]) == ten_phu_txl(r["hanh_cap"], r["hanh_cung"])


def test_bien_can_60_gio_khop_may():
    """Bảng 60 giờ tr.pdf 22 = (nghi tuần thủ, can địa bàn ở cung Trực Sử) trên 1.080 bàn; ca cố ý sai phải trượt."""
    bang = {r["gio"]: (r["nghi_tuan_thu"], r["can_dia_cung_truc_su"]) for r in G60}
    sai = dict(bang, 乙丑=("戊", "庚"))
    dem, dem_sai = 0, 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for g in LUC_THAP:
                b = lap_ban(don, cuc, g)
                p = next(p for p in range(1, 10) if b[p].truc_su)
                ra = (NGHI_TUAN_THU[LUC_THAP.index(g) // 10], b[p].dia_can)
                dem += ra == bang[g]
                dem_sai += ra == sai[g]
    assert dem == 1080
    assert dem_sai == 1080 - 18


def test_chu_du_du_9_cung_moi_can():
    cung = {r["cung"] for r in C81}
    assert cung == set("坎坤震巽中乾兑艮离")
    assert {r["can_thien"] for r in C81} == set(CHIN_CAN)


KY = doc_csv("MP_TXL_ky_cach_luc_than.csv")
CAU_TRUC = doc_csv("MP_TXL_cau_truc_don_gia.csv")


def _chuan_to_hop(dk: str) -> tuple[str, str, str]:
    """「火茹格+生门+三隐宫」 → ('丙丁+三隐宫', '生门') theo cách ghi của bảng 结构归纳 tr.pdf 68."""
    a, mon, b = dk.split("+")
    a = {"火茹格": "丙丁", "合水格": "丙辛"}.get(a, a.removesuffix("相逢"))
    return f"{a}+{b}", mon


def test_ky_cach_chep_tay_khop_bang_cau_truc():
    """Bảng 奇格 tr.pdf 66–67 (chép tay từ ảnh) và bảng 结构归纳 tr.pdf 68 (soát ảnh) phải trùng nhau ở 17 cách 遁 / 道 / 假."""
    dem = Counter(r["nhom"] for r in KY)
    assert (dem["九遁格"], dem["三道格"], dem["三诈格"], dem["五假格"], dem["守门格"], dem["六亲格"]) == (9, 3, 3, 5, 9, 10)
    tay = {(*_chuan_to_hop(r["dieu_kien"]), r["ten"]) for r in KY if r["nhom"] in ("九遁格", "三道格", "五假格")}
    cau = {(r["to_hop"], r["mon"], r["ten"]) for r in CAU_TRUC}
    assert tay == cau and len(cau) == 17


def test_ky_cach_ca_co_y_sai():
    sai = {(*_chuan_to_hop(r["dieu_kien"].replace("生门", "开门")), r["ten"]) for r in KY if r["ten"] == "天遁格"}
    assert not sai <= {(r["to_hop"], r["mon"], r["ten"]) for r in CAU_TRUC}

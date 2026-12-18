# -*- coding: utf-8 -*-
"""Bảng hằng dùng chung ở kmdg/co_so.py (Đợt 3 audit 13/11/2026, gom 05/12/2026).

- Bảng của co_so so với bảng đã duyệt viết sẵn ở đây (không lấy từ mã).
- Chỗ các phái khác nhau có nguồn: giữ riêng, test ghi rõ từng chỗ kèm trang để không ai "thống nhất" nhầm.
- Chặn bảng chép: không mô-đun nào của kmdg giữ một bản chép riêng (bằng giá trị, khác đối tượng) của bảng khác. Lỗi này
  đã lặp (audit 13/11 thấy 2–4 bản; L3 Minh Pháp 05/12 lại thêm bản nữa) nên chặn bằng máy, không chỉ ghi nhớ.
"""
import importlib
import pkgutil
from collections import Counter

import pytest

import kmdg
from kmdg import co_so as C
from kmdg import l3_duong_ban as DB
from kmdg import l3_minh_phap as MP
from kmdg import l3_trang_thai as CQ

CHI = "子丑寅卯辰巳午未申酉戌亥"


# ---------------------------------------------------------------- bảng duyệt viết sẵn
def test_cung_chi_va_hanh_chi():
    assert C.CUNG_CHI == {1: "子", 8: "丑寅", 3: "卯", 4: "辰巳", 9: "午", 2: "未申", 7: "酉", 6: "戌亥"}
    assert list(C.CUNG_CHI) == [1, 8, 3, 4, 9, 2, 7, 6]  # thứ tự vòng 8 cung (cung_mo, ứng kỳ duyệt theo thứ tự này)
    assert C.HANH_CHI == {"子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火", "午": "火", "未": "土",
                          "申": "金", "酉": "金", "戌": "土", "亥": "水"}
    assert C.SINH_RA == {"木": "水", "火": "木", "土": "火", "金": "土", "水": "金"}
    assert C.KHAC_RA == {"木": "金", "火": "水", "土": "木", "金": "火", "水": "土"}


def test_quan_he_chi():
    assert C.XUNG_CHI == dict(zip(CHI, "午未申酉戌亥子丑寅卯辰巳"))
    assert C.HOP_CHI == dict(zip(CHI, "丑子亥戌酉申未午巳辰卯寅"))
    assert C.LUC_HOP_CHI == {frozenset(p) for p in ("子丑", "寅亥", "卯戌", "辰酉", "巳申", "午未")}
    assert set(C.TAM_HOP) == {"申子辰", "亥卯未", "寅午戌", "巳酉丑"}
    assert sorted("".join(C.TAM_HOP)) == sorted(CHI)  # mỗi chi ở đúng một bộ
    assert C.HINH_CHI == {"子": "卯", "卯": "子", "寅": "巳", "巳": "申", "申": "寅", "丑": "戌", "戌": "未", "未": "丑",
                          "辰": "辰", "午": "午", "酉": "酉", "亥": "亥"}
    assert C.HINH_CAP == {frozenset(p) for p in ("子卯", "寅巳", "巳申", "寅申", "丑戌", "戌未", "丑未", "辰", "午", "酉",
                                                 "亥")}
    assert C.HAI_CHI == {frozenset(p) for p in ("子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌")}


def test_quan_he_can_va_nghi():
    assert C.NGU_HOP == {frozenset("甲己"): "土", frozenset("乙庚"): "金", frozenset("丙辛"): "水", frozenset("丁壬"): "木",
                         frozenset("戊癸"): "火"}
    assert C.HOP_CAN == dict(zip("甲乙丙丁戊己庚辛壬癸", "己庚辛壬癸甲乙丙丁戊"))
    assert C.XUNG_CAN == {frozenset(p) for p in ("甲庚", "乙辛", "丙壬", "丁癸")}
    assert C.CHI_TUAN_THU == {"戊": "子", "己": "戌", "庚": "申", "辛": "午", "壬": "辰", "癸": "寅"}
    assert C.NGHI_TUAN == {"子": "戊", "戌": "己", "申": "庚", "午": "辛", "辰": "壬", "寅": "癸"}
    assert C.NGHI_XUNG == {frozenset("戊辛"), frozenset("己壬"), frozenset("庚癸")}
    assert C.KICH_HINH == {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}
    assert C.TAM_KY == {"乙", "丙", "丁"} and C.CAT_MON == {"开", "休", "生"}
    assert "" not in C.CAT_MON and "" not in C.TAM_KY  # ô Trung 5 môn rỗng không phải cát môn (chuỗi "开休生" thì có)
    assert C.BUC_CHE_HOA_NGHIA == {"门克宫": "迫", "宫克门": "制", "门生宫": "和", "宫生门": "义"}


def test_ten_cu_tro_dung_bang_chung():
    """Tên cũ ở các mô-đun phái giữ nguyên để không đổi chỗ gọi, nhưng là chính đối tượng của co_so."""
    from kmdg import l5_duong_ban_yeu_to as YDB, l5_quan_he as QH, l5_ung_ky as UK, l5_yeu_to as YT
    assert DB.THANG_HANH is CQ.THANG_CA is QH.MUA_5 is MP.HANH_CHI is YDB.HANH_CHI is C.HANH_CHI
    assert DB.CUNG_CHI is MP.CUNG_CHI is C.CUNG_CHI
    assert YDB.XUNG is MP.XUNG_CHI is C.XUNG_CHI and YDB.HOP6 is C.HOP_CHI and YDB.HINH is C.HINH_CAP
    assert YDB.CHI_TUAN is MP.TANG_CHI is C.CHI_TUAN_THU and DB.XUNG_NGHI is MP.CHI_PHA_CACH is C.NGHI_XUNG
    assert DB.KICH_HINH is CQ.KICH_HINH is C.KICH_HINH and UK.HOP is C.HOP_CAN and YT.VONG_8_CUNG is C.VONG_8
    assert MP.KICH_HINH_MP["a"] == {c: {p} for c, p in C.KICH_HINH.items()}


# ---------------------------------------------------------------- chỗ khác nhau có nguồn: giữ riêng
def test_cho_khac_nhau_co_nguon_giu_rieng():
    # Hành của thần: CQ tr.pdf 19 [in 4] (L3-NH-02: 蛇 Thổ, 阴 Thủy) và TKCM tr.pdf 140–141 [in 120–121] (L3D-NH-01:
    # 蛇 Hỏa, 阴 Kim).
    assert (C.HANH_THAN["蛇"], C.HANH_THAN["阴"]) == ("土", "水")
    assert (DB.HANH_THAN_8["蛇"], DB.HANH_THAN_8["阴"]) == ("火", "金")
    # Bảng 4 mùa của CQ (L3-VS-03, tr.pdf 26 [in 11]: 辰 thuộc xuân Mộc, 丑 đông Thủy…) khác hành chi / 5 khí.
    assert CQ.MUA["辰"] == "木" and C.HANH_CHI["辰"] == "土" and CQ.MUA is not C.HANH_CHI
    assert {z for z in CHI if CQ.MUA[z] != C.HANH_CHI[z]} == set("辰未戌丑")
    # Mộ của Thổ: TKCM tr.pdf 285 [in 265] (L3D-NM-07, Thủy và Thổ ở Tốn 4); MP-LD tr.pdf 16 (L3M-NM-01, Mậu Kỷ ở Càn 6).
    assert DB.MO_HANH["土"] == 4 and MP.NHAP_MO["a"]["戊"] == MP.NHAP_MO["a"]["己"] == 6
    # Tam kỳ nhập mộ: CQ V26 (L3-NM-01, tr.pdf 39: Ất ở Khôn 2) và Dương Bàn V37 (L3D-NM-01, TKCM tr.pdf 161: Ất ở Càn 6
    # hoặc Khôn 2).
    assert CQ.TAM_KY_MO["a"]["乙"] == {2} and DB.TAM_KY_MO["a"]["乙"] == (6, 2)
    # Kích hình 9 vị của MP-TXL tr.pdf 63 (V44 b, L3M-KH-02) khác bảng 6 vị chung.
    assert MP.KICH_HINH_MP["b"]["己"] == {2, 8} and C.KICH_HINH["己"] == 2


# ---------------------------------------------------------------- chặn bảng chép
KIEU = (dict, str, tuple, list, set, frozenset)
# Cặp bằng nhau mà đúng là hai thứ khác nhau (khóa: tên đầu của mỗi bên, xếp chữ)
NGOAI_LE = {
    ("l4_cach_cuc.DUOI", "l4_duong_ban.C9"): "thứ tự cột bảng 十干克应 của từng sách (CQ, TKCM tr.pdf 142); hai sách tình cờ "
                                             "cùng thứ tự, mỗi bảng đi với sách của nó",
    ("l5_khac_ung_34.NGAY_ANH_34", "l5_loai_than_35.NGAY_ANH_35"): "ngày xem ảnh hai quyển, trùng ngày",
    ("l4_duong_ban.DAC_SU_TKCM", "l4_minh_phap.DAC_SU"): "得使 của từng sách (TKCM tr.pdf 156 theo V38 b; MP-LD tr.pdf 22): hai "
                                                         "sách cùng câu ca 「乙逢己辛丙戊庚，丁乘壬癸」, mỗi bảng đi với sách "
                                                         "của nó (Minh Pháp không nhập mô-đun Dương Bàn — C7)",
}


def _nhom(v):
    return "map" if isinstance(v, dict) else "str" if isinstance(v, str) else "seq" if isinstance(v, (tuple, list)) else "set"


def bang_cap_mo_dun(goi=kmdg):
    """[(đối tượng, [tên mô-đun.tên …])] của mọi bảng cấp mô-đun (độ dài ≥ 3) trong gói, gộp theo đối tượng."""
    ds = {}
    for m in pkgutil.walk_packages(goi.__path__, goi.__name__ + "."):
        mod = importlib.import_module(m.name)
        for ten, v in vars(mod).items():
            if not ten.startswith("__") and isinstance(v, KIEU) and len(v) >= 3:
                ds.setdefault(id(v), (v, []))[1].append(f"{m.name.split('.', 1)[1]}.{ten}")
    return list(ds.values())


def giong(a, b) -> bool:
    """Hai bảng cùng nội dung: map so nguyên; chuỗi–chuỗi so nguyên văn (chuỗi thường là một THỨ TỰ, vd cột bảng, nên
    cùng chữ khác thứ tự là hai thứ khác nhau); khác kiểu (chuỗi / dãy / tập) hoặc dãy–dãy thì so phần tử, bỏ thứ tự —
    bắt cả bản chép đổi kiểu ("开休生" so với frozenset), đổi thứ tự (TAM_HOP đảo) hay list so với tuple (phản biện Đợt 3)."""
    na, nb = _nhom(a), _nhom(b)
    if "map" in (na, nb):
        return na == nb and a == b
    if na == nb and na in ("str", "set"):
        return a == b
    try:
        return frozenset(a) == frozenset(b) if "set" in (na, nb) else Counter(a) == Counter(b)
    except TypeError:  # phần tử không băm được
        return False


def ban_chep(ds) -> list:
    """Cặp (tên bên này, tên bên kia) của hai đối tượng khác nhau mà cùng nội dung (xem giong)."""
    ra = []
    for i in range(len(ds)):
        for j in range(i + 1, len(ds)):
            (a, ta), (b, tb) = ds[i], ds[j]
            if a is not b and giong(a, b):
                ra.append(tuple(sorted((min(ta), min(tb)))))
    return ra


def test_khong_con_bang_chep():
    chep = ban_chep(bang_cap_mo_dun())
    assert sorted(set(chep) - set(NGOAI_LE)) == [], "bảng chép: dùng bảng ở co_so (hoặc tên mượn), đừng chép"
    assert set(NGOAI_LE) <= set(chep), "ngoại lệ không còn trùng: bỏ khỏi NGOAI_LE"


def test_quet_bat_duoc_ban_chep():
    """Ca cố ý sai: thêm một bản chép (dict mới cùng giá trị HANH_CHI, tập mới cùng giá trị CAT_MON) thì phải bị bắt; tên
    mượn (cùng đối tượng) thì không."""
    ds = bang_cap_mo_dun()
    gia = ds + [(dict(C.HANH_CHI), ["gia.HANH_CHI"]), (set("开休生"), ["gia.CAT_MON"])]
    chep = set(ban_chep(gia)) - set(NGOAI_LE)
    assert ("co_so.HANH_CHI", "gia.HANH_CHI") in chep and ("co_so.CAT_MON", "gia.CAT_MON") in chep
    muon = [(v, ["gia.MUON"]) for v, _ in ds if v is C.HANH_CHI]
    assert set(ban_chep(ds + muon)) == set(ban_chep(ds))


@pytest.mark.parametrize("gia, bang", [("开休生", "co_so.CAT_MON"), (tuple("开休生"), "co_so.CAT_MON"),
                                       (tuple(reversed(C.TAM_HOP)), "co_so.TAM_HOP"), (list(C.TAM_HOP), "co_so.TAM_HOP")],
                         ids=["chuoi-vs-tap", "tuple-vs-tap", "dao-thu-tu", "list-vs-tuple"])
def test_quet_bat_duoc_ban_chep_doi_kieu(gia, bang):
    """Ca cố ý sai: bản chép đổi kiểu / đổi thứ tự cũng phải bị bắt (kiểu Dương Bàn cũ giữ CAT_MON = "开休生")."""
    ds = bang_cap_mo_dun()
    assert (bang, "gia.X") in set(ban_chep(ds + [(gia, ["gia.X"])])) - set(ban_chep(ds))


def test_chuoi_cung_chu_khac_thu_tu_khong_phai_ban_chep():
    """Chuỗi là thứ tự: cùng bộ chữ khác thứ tự (vd thứ tự cột bảng) không tính là bản chép."""
    assert not giong("乙丙丁戊", "丁丙乙戊") and giong("乙丙丁戊", "乙丙丁戊")

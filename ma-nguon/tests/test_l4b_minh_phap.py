# -*- coding: utf-8 -*-
"""L4 Minh Pháp phần 2 (lượt L4b): 奇格 MP-LD tr.pdf 22, 守门格 / 九遁 / 三道 / 三诈 / 五假, 81 遍干, 81 周游 (lớp người giảng).

Đáp án chép từ sách, không lấy từ mã: câu ca MP-LD tr.pdf 22, bảng 60 giờ (MP_bang_bien_can_60_gio.csv), bảng người giảng chép từ ảnh
(MP_TXL_*.csv), 「规律」 MP-TXL tr.pdf 70–72, lời người giảng trên bàn ví dụ (MP_dap_an.csv; hai bàn 括囊 tr.pdf 34, 37 đối ảnh).
Chỗ sách không nói rõ: bao-cao/kiem-toan-ai/2026-12-06-l4b-minh-phap/QUYET_DINH.md (F1–F9).
"""
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

import pytest

from conftest import doc_csv
from kmdg import l4_minh_phap as L4
from kmdg.bien_the import ThamSo
from kmdg.co_so import LUC_THAP, NGHI_TUAN_THU
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_minh_phap import trang_thai

GOC = Path(__file__).resolve().parents[2]
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
MAU = TAT_CA_BAN[::7]  # bước 7 (nguyên tố cùng nhau với 60) cho test nhanh; test đủ 1.080 bàn gắn slow
CHIN = "戊己庚辛壬癸丁丙乙"
CUNG = {"坎": 1, "坤": 2, "震": 3, "巽": 4, "中": 5, "乾": 6, "兑": 7, "艮": 8, "离": 9}
NHOM_L4B = ("奇格", "守门格", "九遁", "三道", "三诈", "五假", "遍干", "周游")


@lru_cache(maxsize=None)
def ban(k, phep="鸣法"):
    return lap_ban_minh_phap(*k, ThamSo(**PHEP[phep])).ban


@lru_cache(maxsize=None)
def cc(k, phep="鸣法", nien_menh=None):
    return L4.cach_cuc(trang_thai(ban(k, phep), nien_menh=nien_menh))


def ten_o(x, p, nhom):
    return [c.ten for c in x[p] if c.nhom == nhom]


# ---------------------------------------------------------------- bảng trong kmdg = bảng chép từ ảnh
def test_bang_kmdg_sinh_lai_duoc():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    import lap_bang_l4_minh_phap as lap
    assert (GOC / "ma-nguon" / "kmdg" / "l4_minh_phap_bang.py").read_text(encoding="utf-8") == lap.noi_dung()


def test_bang_81_khop_csv():
    bc = {(r["can_thien"], r["can_dia"]): (r["ten"], r["tinh_chat"]) for r in doc_csv("MP_TXL_81_bien_can.csv")}
    cd = {(r["can_thien"], CUNG[r["cung"]]): (r["ten"], r["tinh_chat"], r["tang_bo"]) for r in doc_csv("MP_TXL_81_chu_du.csv")}
    assert set(bc) == {(t, d) for t in CHIN for d in CHIN} and set(cd) == {(t, p) for t in CHIN for p in range(1, 10)}
    assert {k: (v[0], v[3]) for k, v in L4.BIEN_CAN.items()} == bc
    assert {k: (v[0], v[2], v[3]) for k, v in L4.CHU_DU.items()} == cd


# ---------------------------------------------------------------- 奇格 MP-LD tr.pdf 22
DAC_SU_CAU_CA = {"乙己", "乙辛", "丙戊", "丙庚", "丁壬", "丁癸"}  # 「乙逢己辛丙戊庚，丁乘壬癸谓得使」


def _ky_mp_ld(k, phep="鸣法"):
    x, b = cc(k, phep), ban(k, phep)
    for p in range(1, 10):
        o = b[p]
        yield p, o, x[p]


def test_dac_su_theo_cau_ca():
    gap, sai = set(), DAC_SU_CAU_CA | {"乙庚"}
    for k in MAU:
        for p, o, ds in _ky_mp_ld(k):
            cap = o.thien_can + o.dia_can
            co = any(c.ten == "得使" for c in ds)
            assert co == (cap in DAC_SU_CAU_CA), (k, p, cap)
            if co:
                gap.add(cap)
                assert ("Trực Sử" in next(c.ghi_chu for c in ds if c.ten == "得使")) == o.truc_su  # P4: cờ, không bắt buộc
    assert gap == DAC_SU_CAU_CA and gap != sai


def test_du_luc_nghi_cung_dia_ban_nghi_tuan_thu():
    """P5 (i): thiên 三奇 ở cung địa bàn nghi tuần thủ (MP-TXL tr.pdf 67 「地盘旬首宫的天盘上出现了乙、丙、丁三奇」)."""
    n = 0
    for k in MAU:
        b = ban(k)
        s = next(p for p in range(1, 10) if b[p].dia_can == NGHI_TUAN_THU[LUC_THAP.index(k[2]) // 10])
        for p, o, ds in _ky_mp_ld(k):
            co = any(c.ten == "三奇游六仪" for c in ds)
            assert co == (p == s and o.thien_can in "乙丙丁"), (k, p)
            n += co
    assert n > 0


G60 = {r["gio"]: (r["nghi_tuan_thu"], r["can_dia_cung_truc_su"]) for r in doc_csv("MP_bang_bien_can_60_gio.csv")}
# Câu ca MP-LD tr.pdf 22: tên khi câu có tên; câu không tên → 值使加X; không có câu cho 戊 (QUYET_DINH L4b F4)
TEN_MP_LD = {"丁": "玉女守门", "乙": "日照门", "丙": "月拱福户", "己": "地户蔽门", "庚": "值使加庚", "辛": "值使加辛", "壬": "值使加壬",
             "癸": "值使加癸"}
TEN_TXL = {r["dieu_kien"].split("+")[1]: r["ten"] for r in doc_csv("MP_TXL_ky_cach_luc_than.csv") if r["nhom"] == "守门格"}


@pytest.mark.parametrize("phep", ["鸣法", "括囊"])
def test_thu_mon_theo_bang_60_gio(phep):
    """守门 ở đúng cung Trực Sử, can địa = cột 2 của bảng 60 giờ; tên MP-LD và tên người giảng hai mục riêng (F4)."""
    for k in MAU:
        x_bang = G60[k[2]][1]
        gap = []
        for p, o, ds in _ky_mp_ld(k, phep):
            mp = [c for c in ds if c.ten in TEN_MP_LD.values() and c.nhom == "奇格"]
            txl = [c for c in ds if c.nhom == "守门格"]
            if o.truc_su:
                assert o.dia_can == x_bang
                assert [c.ten for c in mp] == ([TEN_MP_LD[x_bang]] if x_bang in TEN_MP_LD else [])
                assert [c.ten for c in txl] == [TEN_TXL[x_bang]]
                assert all(c.nguon.startswith("MP-LD ") for c in mp) and all(c.nguon.startswith("MP-TXL ") for c in txl)
                gap.append(p)
            else:
                assert not mp and not txl
        assert len(gap) == 1


def test_thu_mon_ca_co_y_sai():
    sai = dict(TEN_TXL, 辛="太白入门")
    k = ("阴", 8, "乙酉")  # MP-TXL tr.pdf 34: 「值使开门巡行中宫，值使+辛仪，白虎拦门格」
    assert ten_o(cc(k, "括囊"), 5, "守门格") == [TEN_TXL["辛"]] != [sai["辛"]]


def test_thien_dia_phuc_ngam_khong_thanh_cach_rieng():
    """F3: 「天地伏吟即为总」 không là cách riêng; Trực Sử ở cung tuần thủ đã có 伏吟格 của môn trừ khi tuần thủ ở Trung 5."""
    for k in MAU:
        b, x = ban(k), cc(k)
        p = next(p for p in range(1, 10) if b[p].truc_su)
        assert not any("伏吟" in c.ten and c.nhom == "奇格" for c in x[p])
        if b[p].dia_can == NGHI_TUAN_THU[LUC_THAP.index(k[2]) // 10]:
            assert (f"伏吟格", f"mon:{b[p].mon}") in {(c.ten, c.doi_tuong) for c in x[p]} or p == 5, k


# ---------------------------------------------------------------- 九遁 / 三道 / 三诈 / 五假: mô hình độc lập theo bảng tr.pdf 68
CAU_TRUC = doc_csv("MP_TXL_cau_truc_don_gia.csv")
THAN = {"三隐宫": set("阴合地"), "九天": {"天"}}
CAP = {"丙丁": "丙丁", "乙丁": "乙丁", "乙丙": "乙丙", "乙己": "乙己", "丙辛": "丙辛", "甲丙": "甲丙"}


def _don_gia_mong_doi(b, p, cap):
    o, ra = b[p], set()
    for r in CAU_TRUC:
        hai, than = r["to_hop"].split("+")
        for t, d, _ in cap:
            if t != d and {t, d} == set(hai) and o.mon + "门" == r["mon"] and o.thien_than in THAN[than]:  # F1: thần thiên bàn
                ra.add(r["ten"])
    for ten, than in (("真诈格", "阴"), ("休诈格", "地"), ("重诈格", "合")):  # F2: 三奇 thiên bàn; tr.pdf 67
        if o.mon in "开休生" and o.thien_can in "乙丙丁" and o.thien_than == than:
            ra.add(ten)
    return ra


@pytest.mark.parametrize("nien_menh", [None, "甲午"])
def test_don_gia_theo_bang_cau_truc(nien_menh):
    dem = Counter()
    for k in TAT_CA_BAN[::11]:
        tt = trang_thai(ban(k), nien_menh=nien_menh)
        x, cap = L4.cach_cuc(tt), L4.cap_can(tt)
        for p in range(1, 10):
            may = {c.ten for c in x[p] if c.nhom in ("九遁", "三道", "三诈", "五假")}
            assert may == _don_gia_mong_doi(ban(k), p, cap[p]), (k, p)
            dem.update(may)
    assert dem["重诈格"] and dem["真诈格"]


@pytest.mark.slow
def test_don_gia_so_ban_1080():
    """Số bàn mỗi cách (khóa số đo do_l4b.txt mục 1, 7): thần thiên bàn (F1), 三奇 thiên bàn (F2); 龙遁 chỉ qua Giáp ẩn (F5)."""
    # 龙遁 với năm mệnh 甲午: Giáp năm sinh ẩn dưới 戊 (V48 b, anh Dũng chốt 07/12/2026) → 8 bàn; V48 a (ẩn dưới nghi 辛, số đo cũ) → 12
    for nm, v48, long_don in ((None, "b", 0), ("甲午", "b", 8), ("甲午", "a", 12)):
        n = Counter()
        ts = ThamSo(V48=v48)
        for k in TAT_CA_BAN:
            tt = trang_thai(lap_ban_minh_phap(*k, ts).ban, nien_menh=nm, tham_so=ts)
            n.update({c.ten for c in L4.cach_cuc(tt).tat_ca() if c.nhom in ("九遁", "三道", "三诈", "五假")})
        assert (n["真诈格"], n["休诈格"], n["重诈格"], n["云遁格"], n["虎遁格"], n["天遁格"]) == (120, 120, 180, 2, 12, 10)
        assert n["龙遁格"] == long_don, (nm, v48)
    # cách đọc khác (thần địa bàn) cho số khác → phép đo phân biệt được (重诈 180 / 126)
    n_dia = Counter()
    for k in TAT_CA_BAN:
        n_dia.update({c.ten for c in L4.cach_cuc(trang_thai(ban(k)), than_an="dia").tat_ca() if c.nhom == "三诈"})
    assert n_dia["重诈格"] == 126


def test_don_gia_ca_co_y_sai():
    """Ca cố ý sai: mô hình đổi 生 thành 开 cho 天遁 thì phải lệch máy ở ít nhất một bàn."""
    lech = 0
    for k in TAT_CA_BAN[::11]:
        tt = trang_thai(ban(k))
        x, cap = L4.cach_cuc(tt), L4.cap_can(tt)
        for p in range(1, 10):
            may = {c.ten for c in x[p] if c.nhom == "九遁"}
            o = ban(k)[p]
            sai = {"天遁格"} if (o.mon == "开" and {o.thien_can, o.dia_can} == set("丙丁") and o.thien_than in "阴合地") else set()
            lech += bool(sai - may)
    assert lech > 0


# ---------------------------------------------------------------- 遍干, 周游
def test_moi_cung_mot_bien_can_mot_chu_du():
    for k in MAU:
        for phep in ("鸣法", "括囊"):
            x, b = cc(k, phep), ban(k, phep)
            for p in range(1, 10):
                o = b[p]
                assert ten_o(x, p, "遍干") == [L4.BIEN_CAN[(o.thien_can, o.dia_can)][0]]
                assert ten_o(x, p, "周游") == [L4.CHU_DU[(o.thien_can, p)][0]]  # R6: can thiên bàn


def test_bien_can_khong_tra_cap_giap_an():
    """F5: cặp Giáp ẩn (甲) không tra 遍干; 正格 của cặp đó vẫn có (L4a)."""
    k = ("阳", 1, "丙寅")
    x = cc(k, nien_menh="甲子")
    assert not any(c.nhom == "遍干" and "甲" in c.doi_tuong for c in x.tat_ca())
    assert any(c.nhom == "正格" and "甲" in c.doi_tuong for c in x.tat_ca())


def test_bien_can_y_nghia_theo_mon_cung():
    """F9: lời 遍干 theo môn – cung của L3: 和 / 义 → 和义, 迫 / 制 → 迫制, không có → cả hai, kèm nhãn quan hệ thực tế
    (cung Trung 5 / môn 中 / 比和)."""
    gap = set()
    for k in MAU:
        tt, x, b = trang_thai(ban(k)), cc(k), ban(k)
        for p in range(1, 10):
            mc = next((s.ten for s in tt[p] if s.quy_tac == "L3M-SK-03" and s.ten in "迫制和义"), "")
            c = next(c for c in x[p] if c.nhom == "遍干")
            _, hn, bc, tc, _ = L4.BIEN_CAN[(b[p].thien_can, b[p].dia_can)]
            nhan = "cung Trung 5" if p == 5 else "môn 中" if b[p].mon == "中" else "比和"
            if mc in ("和", "义", "迫", "制"):
                assert c.y_nghia == (hn if mc in ("和", "义") else bc)
            else:
                assert c.y_nghia.startswith(f"({nhan}") and c.y_nghia.endswith(f"门宫和义: {hn}; 门宫迫制: {bc}")
            assert c.tinh_chat == tc
            gap.add(mc or nhan)
    assert gap >= {"迫", "制", "和", "义", "cung Trung 5", "môn 中", "比和"}


# 「规律」 MP-TXL tr.pdf 70–72 (người giảng tự rút từ bảng 81 遍干) đối chéo với 正格 của máy (L4a). Hai chỗ người giảng coi 戊 là 甲
# (甲己化合 「戊+己，青龙得朋」, 甲庚相冲 「戊+庚，青龙失势」): lệch có tên, máy chỉ xét 甲 khi Giáp ẩn.
def _bang(ten_co):
    return {t + d for (t, d), v in L4.BIEN_CAN.items() if any(x in v[0] for x in ten_co)}


def _may(ten):
    return {t + d for t in CHIN for d in CHIN if any(x[0] in ten for x in L4.chinh_cach(t, d))}


def test_quy_luat_bien_can_doi_cheo_chinh_cach():
    assert _bang(["伏吟"]) == {c + c for c in CHIN}                                         # 规律之一
    assert _bang(["和合", "得朋"]) == _may({"上合", "下合"}) | {"戊己", "己戊"}             # 规律之一 (phần 吉); 戊 = 甲
    assert _may({"支破"}) == {"戊辛", "辛戊", "己壬", "壬己", "庚癸", "癸庚"}             # 规律之二
    xung_txl = {"戊庚", "庚戊", "乙辛", "辛乙", "丙壬", "壬丙", "丁癸", "癸丁"}             # 规律之三
    assert _may({"正冲", "背冲"}) == xung_txl - {"戊庚", "庚戊"}
    assert all(L4.BIEN_CAN[(c[0], c[1])][3] == "凶格" for c in xung_txl)
    tien_nhu_cat = {"丙丁", "丁戊", "戊己", "庚辛", "壬癸"}                                 # tr.pdf 72 规律之四
    tien_nhu_hung = {"己庚", "辛壬", "乙丙"}                                                 # 规律之五
    assert _may({"进茹"}) == tien_nhu_cat | tien_nhu_hung
    assert {c for c in _may({"进茹"}) if L4.BIEN_CAN[(c[0], c[1])][3] == "吉格"} == tien_nhu_cat
    thoai_nhu_cat = {"戊丁", "己戊", "壬辛", "丁丙", "丙乙"}                                # 规律之六
    assert {c for c in _may({"退茹"}) if L4.BIEN_CAN[(c[0], c[1])][3] == "吉格"} == thoai_nhu_cat
    assert {c for c in _may({"前间"}) if L4.BIEN_CAN[(c[0], c[1])][3] == "吉格"} == {"丙戊"}       # 规律之七
    assert {c for c in _may({"后间"}) if L4.BIEN_CAN[(c[0], c[1])][3] == "凶格"} == {"庚戊", "辛己"}


def test_quy_luat_ca_co_y_sai():
    assert _may({"进茹"}) != _may({"退茹"}) and _bang(["和合", "得朋"]) != _may({"上合", "下合"})


def test_chu_du_tang_bo_doi_cheo_l3():
    """F8: cột 增补 của 81 周游 so với 入墓 / 击刑 của L3 (1.080 bàn mẫu bước 7): 6 ô lệch có tên (người giảng đặt mộ can âm theo cả
    hai cách; máy theo bảng mộ / hình của L3, V44 / V45)."""
    gap = {}
    for k in TAT_CA_BAN[::7]:
        tt = trang_thai(ban(k))
        for p in range(1, 10):
            c = tt.ban[p].thien_can
            gap.setdefault((c, p), set()).update(s.ten for s in tt[p] if s.doi_tuong == f"can:{c}" and s.ten in ("入墓", "击刑"))
    can = {"入墓格": {"入墓"}, "击刑格": {"击刑"}, "刑墓格": {"入墓", "击刑"}, "受制格": set(), "": set()}
    lech = {f"{c}{p}" for (c, p), l3 in gap.items()
            if not (can[L4.CHU_DU[(c, p)][3]] <= l3 and (L4.CHU_DU[(c, p)][3] or not l3))}
    assert len(gap) == 81
    assert lech == {"丁8", "乙6", "己8", "庚4", "癸2", "辛4"} == {f"{c}{p}" for c, p in L4.CHU_DU_KHAC_L3}


def test_chu_du_khac_l3_co_ghi_chu():
    """F8: 6 ô lệch mang ghi chú "khác … L3" trên đầu ra; ô khác không mang."""
    gap = set()
    for k in MAU:
        b, x = ban(k), cc(k)
        for p in range(1, 10):
            c = next(c for c in x[p] if c.nhom == "周游")
            assert ("khác trạng thái" in c.ghi_chu) == ((b[p].thien_can, p) in L4.CHU_DU_KHAC_L3)
            gap.add((b[p].thien_can, p) in L4.CHU_DU_KHAC_L3)
    assert gap == {True, False}


def test_l4_khong_doc_lop_am():
    """F7: L4 Minh Pháp không đọc lớp ám 括囊 (quat_nang, 暗值使) hay ám can chi MP-LD (tt.am); cách của bàn 括囊 chỉ phụ thuộc
    bàn 明 (thay lớp ám bằng None không đổi kết quả)."""
    s = (GOC / "ma-nguon" / "kmdg" / "l4_minh_phap.py").read_text(encoding="utf-8")
    assert not any(t in s for t in ("quat_nang", "am_su", "am_truc_su", "am_dia", "am_thien", "tt.am", ".am["))
    import dataclasses
    for k in MAU[:20]:
        bmp = lap_ban_minh_phap(*k, ThamSo(**PHEP["括囊"]))
        tt = trang_thai(bmp.ban)
        tt2 = dataclasses.replace(tt, am={})
        assert L4.cach_cuc(tt) == L4.cach_cuc(tt2)


# ---------------------------------------------------------------- bàn ví dụ người giảng
BAN_VD = {b["ma"]: b for b in doc_csv("MP_ban_vi_du.csv")}


@lru_cache(maxsize=None)
def cc_vd(ma):
    b = BAN_VD[ma]
    ts = ThamSo(V21="b", **PHEP[b["phep"]])
    bmp = lap_ban_minh_phap(b["don"], int(b["cuc"]), b["gio"], ts)
    nm = b["nam_menh"] if b["nam_menh"] in LUC_THAP else None
    return L4.cach_cuc(trang_thai(bmp.ban, nien_menh=nm))


DAP_AN = [r for r in doc_csv("MP_dap_an.csv") if r["danh_cho"] == "chung"]


@pytest.mark.parametrize("r", [r for r in DAP_AN if r["loai"] == "bien_can"], ids=lambda r: r["ma"])
def test_bien_can_nguoi_giang(r):
    x = cc_vd(r["ban"])
    if r["ma"] == "MP-DA-023":
        # 年命 甲寅 → cung có 戊 (V48 b, anh Dũng chốt 07/12/2026) = cung 9, khớp người giảng 「年命宫天盘戊仪」; 戊 「见」 丁 ở 乾 6 tra
        # bảng 遍干 ra 青龙耀明. Phần còn lệch có tên (cấu trúc, không do V48): máy chỉ tra 遍干 trong một cung, không ghép hai cung.
        tt = x.trang_thai
        assert tt.cung_ten["年命"] == 9 and tt.ban[9].thien_can == "戊" and tt.ban[6].thien_can == "丁"
        assert L4.BIEN_CAN[("戊", "丁")][0] == r["ket_luan"]
        assert "青龙耀明" not in ten_o(x, int(r["cung"]), "遍干")
        # ca cố ý sai: V48 a (nghi tuần thủ 甲寅 = 癸) thì 年命 không ở cung 9
        b = BAN_VD[r["ban"]]
        bmp = lap_ban_minh_phap(b["don"], int(b["cuc"]), b["gio"], ThamSo(V21="b", V48="a", **PHEP[b["phep"]]))
        assert trang_thai(bmp.ban, nien_menh=b["nam_menh"]).cung_ten["年命"] != 9
        return
    assert r["ket_luan"] in ten_o(x, int(r["cung"]), "遍干"), r["ma"]


@pytest.mark.parametrize("r", [r for r in DAP_AN if r["loai"] == "vi_tri" and "周游" in r["cau_sach"]], ids=lambda r: r["ma"])
def test_chu_du_nguoi_giang(r):
    can = r["gia_tri"].split("+")[0]
    p = int(r["cung"])
    x = cc_vd(r["ban"])
    assert ten_o(x, p, "周游") == [L4.CHU_DU[(can, p)][0]], r["ma"]
    assert x.trang_thai.ban[p].thien_can == can


# Hai bàn 括囊 MP-TXL tr.pdf 34 (阴 8 乙酉, Niên gia 1645) và 37 (阳 3 丁亥, 「以世起局」): ngoài phạm vi bản 1 về tầng thời gian nhưng bày
# như Thời gia. Ô bàn tr.pdf 37 chép từ ảnh 06/12/2026 (sao / can thiên, thần, ám thiên / 明使, 暗使, ám nhân / can địa, thần, ám địa);
# bàn tr.pdf 34 đã có trong test_mp_ban_vi_du.py (BAN_TR33_34).
BAN_TR37 = {4: "英 丁勾戊子 休伤己丑 己天壬辰", 9: "禽 庚符甲申 开惊乙酉 丁勾戊子", 2: "柱 壬阴丙戌 生黄丁亥 乙雀庚寅",
            3: "任 癸合丁亥 景杜戊子 戊地辛卯", 5: "蓬 丙常己丑 死死庚寅 庚符甲申", 7: "冲 戊地辛卯 杜景壬辰 壬阴丙戌",
            8: "辅 己天壬辰 黄生甲申 癸合丁亥", 1: "心 辛蛇乙酉 惊开丙戌 丙常己丑", 6: "芮 乙雀庚寅 伤休辛卯 辛蛇乙酉"}


def test_ban_tr37_khop_may():
    """Máy 括囊 khớp can thiên, 明使, can địa của bàn tr.pdf 37 (đủ 9 cung) — điều kiện để dùng lời người giảng làm đáp án."""
    b = ban(("阳", 3, "丁亥"), "括囊")
    for p, chu in BAN_TR37.items():
        sao, t, n, d = chu.split()
        assert (b[p].thien_sao, b[p].thien_can, b[p].mon.replace("中", "黄"), b[p].dia_can) == (sao, t[0], n[0], d[0]), p
    assert next(p for p in range(1, 10) if b[p].truc_su) == 8  # 「黄门明使，巡行艮宫」


@pytest.mark.parametrize("k, p, nhom, ten", [
    (("阴", 8, "乙酉"), 4, "遍干", "荧惑摇尾"),   # tr.pdf 34 「直接找巽宫。遍干"丙+壬，荧惑摇尾"」
    (("阴", 8, "乙酉"), 5, "守门格", "白虎拦门"),  # tr.pdf 34 「值使开门巡行中宫，值使+辛仪，白虎拦门格」
    (("阴", 8, "乙酉"), 6, "周游", "蛇足食"),     # tr.pdf 34 「癸巳月，月干周游乾宫，癸+庚」 (bảng: 癸+乾 蛇足食)
    (("阴", 8, "乙酉"), 6, "正格", "支破"),       # tr.pdf 34 「癸+庚，支破格」
    (("阳", 3, "丁亥"), 5, "遍干", "荧惑入白"),   # tr.pdf 37 「遍干"丙+庚，荧惑入白"」
    (("阳", 3, "丁亥"), 4, "周游", "星御风"),     # tr.pdf 37 「丁奇周游巽宫」
    (("阳", 3, "丁亥"), 4, "遍干", "玉女绮户"),   # tr.pdf 37 「遍干"丁+己，玉女绮户"」
    (("阳", 3, "丁亥"), 8, "守门格", "腾蛇守门"),  # tr.pdf 37 「黄门明使，巡行艮宫，黄+癸，腾蛇守门」
])
def test_ten_nguoi_giang_ban_quat_nang(k, p, nhom, ten):
    assert ten in ten_o(cc(k, "括囊"), p, nhom)


def test_mon_la_minh_su_tren_ban_quat_nang():
    """F6: 守门 theo 明使 (Trực Sử của ô), không theo 暗值使: tr.pdf 34 明使 开 ở 5 (暗使 ở 5 là 杜)."""
    bmp = lap_ban_minh_phap("阴", 8, "乙酉", ThamSo(**PHEP["括囊"]))
    assert bmp.ban[5].truc_su and bmp.ban[5].mon == "开" and bmp.quat_nang.am_su[5] == "杜"
    assert any(c.doi_tuong.startswith("mon:开/") for c in cc(("阴", 8, "乙酉"), "括囊")[5] if c.nhom == "守门格")


# ---------------------------------------------------------------- nguồn, nhóm
def test_moi_cach_l4b_co_nguon_va_lop():
    txl = {"L4M-KC-05", "L4M-KC-06", "L4M-KC-07", "L4M-KC-08", "L4M-KC-09", "L4M-BC-01", "L4M-CD-01"}
    for k in MAU:
        for c in cc(k).tat_ca():
            assert c.nhom in NHOM_L4B + ("正格", "輔格", "旺动", "六亲", "反伏", "门宫"), c
            if c.nhom in NHOM_L4B:
                assert c.nguon.startswith("MP-TXL " if c.quy_tac in txl else "MP-LD "), c
                if c.nhom in ("遍干", "周游"):
                    assert c.tinh_chat in ("吉格", "凶格") and c.y_nghia


def test_giap_an_nam_sinh_theo_v48():
    """遍干 Giáp ẩn của năm sinh Giáp ẩn dưới can thiên bàn cung 年命 = 戊 (V48 b, anh Dũng chốt 07/12/2026), không phải nghi của giờ.
    Ca cố ý sai: V48 a (nghi tuần thủ của 甲寅 = 癸) phải đổi ghi chú."""
    khac_nghi_gio = 0
    for k in MAU[:40]:
        if k[2][0] == "甲":
            continue
        for v48, nghi in (("b", "戊"), ("a", "癸")):
            b = lap_ban_minh_phap(*k, ThamSo(V48=v48))
            tt = trang_thai(b.ban, nien_menh="甲寅", tham_so=ThamSo(V48=v48))
            gc = [g for cap in L4.cap_can(tt).values() for *_, g in cap if g.startswith("năm sinh Giáp")]
            assert gc and all(f"Giáp ẩn dưới {nghi} " in g for g in gc), (k, v48, gc)
            khac_nghi_gio += v48 == "b" and b.ban.cuc.nghi != "戊"
    assert khac_nghi_gio >= 5   # có bàn mà nghi của giờ khác 戊, để phân biệt hai cách lấy

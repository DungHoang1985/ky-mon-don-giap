# -*- coding: utf-8 -*-
"""L5 Minh Pháp — dụng thần theo việc (lượt L5b, 06/12/2026): kmdg/l5_minh_phap_dung_than.py.

Đáp án lấy từ sách, không lấy từ mã: chú gốc MP-LD thiên 3 (tr.pdf 10–13), bảng người giảng MP-TXL tr.pdf 56 (chép lại dưới đây từ bản
chữ đã soát ảnh), lời người giảng trên bàn ví dụ (du-lieu-kiem-thu/MP_dap_an.csv). Chỗ sách không nói rõ D1–D8:
bao-cao/kiem-toan-ai/2026-12-06-l5b-minh-phap/QUYET_DINH.md.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import pytest

from conftest import doc_csv
from kmdg import l5_minh_phap_dung_than as D
from kmdg import xuat_json as X
from kmdg.bien_the import ThamSo
from kmdg.co_so import CUU_THAN, HANH_CAN, HANH_CUNG, KHAC, LUC_THAP, SINH
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
from kmdg.l3_minh_phap import trang_thai
from kmdg.l4_minh_phap import cach_cuc
from kmdg.loi import ToHopCam
from kmdg.to_hop import CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian

GOC = Path(__file__).resolve().parents[2]
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
MAU = TAT_CA_BAN[::11]   # bước nguyên tố cùng nhau với 60; quét đủ ở test_do_cau_chet_minh_phap (slow)
BANG = doc_csv("quy_tac_L5.csv", GOC / "quy-tac")
DT = {r["ma"]: r for r in BANG if r["ma"].startswith("L5M-DT-")}
DTZ = {r["ma"]: r for r in BANG if r["ma"].startswith(("L5M-DT-", "L5M-ZS-"))}   # cả câu 雜事 Xu Yếu (lượt L5c) gắn vào mục
DAP_AN = {r["ma"]: r for r in doc_csv("MP_dap_an.csv")}
BAN_VD = {r["ma"]: r for r in doc_csv("MP_ban_vi_du.csv")}


@lru_cache(maxsize=None)
def cc_ban(k, phep="鸣法", nien_menh=None, thang=None):
    ts = ThamSo(**PHEP[phep])
    return cach_cuc(trang_thai(lap_ban_minh_phap(*k, ts).ban, None, thang, nien_menh, ts))


def ldm(k, muc, phep="鸣法", nien_menh=None, thang=None, nam=None, cung_phuong=None, tiet_khi=None):
    return D.luan_doan_muc(cc_ban(k, phep, nien_menh, thang), muc, nam, cung_phuong, tiet_khi)


def ldm_vd(ma, muc, **kw):
    v = BAN_VD[ma]
    return ldm((v["don"], int(v["cuc"]), v["gio"]), muc, v["phep"], **kw)


def cau(x, ma):
    return [c for c in x.cau if c.ma == ma]


def qh(a, b):
    """Quan hệ hành cung a → b, viết lại độc lập với mã."""
    if a == b:
        return "同宫"
    ha, hb = HANH_CUNG[a], HANH_CUNG[b]
    return "生" if SINH[ha] == hb else "被生" if SINH[hb] == ha else "克" if KHAC[ha] == hb else "被克" if KHAC[hb] == ha else "比和"


def mon_o(ban, m):
    return next(p for p in range(1, 10) if ban[p].mon == m)


# ---------------------------------------------------------------- bảng quy tắc
def test_ma_cau_trong_may_co_trong_bang_va_nguoc_lai():
    from kmdg.loi_luan_minh_phap import MA_XUAT_HANH   # LL-5: dòng XY-H 出行 dùng cho gợi ý hướng, không phải câu của mục
    assert set(D.CAU) | set(D.CHUA_HO_TRO) | set(D.MA_NGUON_MUC) | {MA_XUAT_HANH} == set(DTZ)
    assert not (set(D.CAU) & set(D.CHUA_HO_TRO)) and not (set(D.CAU) & set(D.MA_NGUON_MUC))
    for ma in D.CHUA_HO_TRO:
        assert DTZ[ma]["trang_thai"].startswith("Chưa đủ chữ"), ma
    for ma in set(D.CAU) | set(D.MA_NGUON_MUC):
        assert not DTZ[ma]["trang_thai"].startswith("Chưa đủ chữ"), ma
    # Mỗi mục: dòng nguồn có trong bảng; câu riêng thuộc danh mục câu; mã chưa hỗ trợ hiện ở mục nào
    for m in D.MUC.values():
        assert m.nguon in DTZ and set(m.cau) <= set(D.CAU), m.ma
    assert set(D.CHUA_MUC) == set(D.CHUA_HO_TRO) and all(set(v) <= set(D.MUC) for v in D.CHUA_MUC.values())
    assert set(D.CAU) == {x for m in D.MUC.values() for x in m.cau} | set(D.CAU_CHUNG)


def test_lop_va_sach_theo_bang():
    for ma, r in DT.items():
        assert r["sach"] in ("MP-LD", "MP-TXL") and r["chu_de"] == "L5M 用神", ma
        if r["sach"] == "MP-TXL":
            assert "người giảng" in r["trang_thai"], ma


@pytest.mark.slow
@pytest.mark.parametrize("phep", ["鸣法", "括囊"])
def test_moi_cau_thuoc_danh_muc_va_muc(phep):
    biet = {f"{m}:{n}" for m, ds in D.CAU.items() for n in ds}
    for i, k in enumerate(MAU):
        for nm in (None, LUC_THAP[(i * 17) % 60]):
            for muc, m in D.MUC.items():
                x = ldm(k, muc, phep, nm, LUC_THAP[(i * 7) % 60], LUC_THAP[(i * 13) % 60], i % 9 + 1)
                assert x.khoa() <= biet, (k, muc, x.khoa() - biet)
                assert {c.ma for c in x.cau} <= set(m.cau) | set(D.CAU_CHUNG), (k, muc)
                assert x.khung.cung_dung == x.dung[0].cung
                if nm is None:
                    assert {ma for ma, _ in x.chua_xet} >= set(m.cau) & D.CAN_MENH, muc
                    # 婚姻 (DT-13) chỉ phần 「命」 cần mệnh; 文书 (DT-17) phần 旺相 / 休囚 không cần mệnh
                    sai = [c for c in x.cau if c.ma in D.CAN_MENH and not (c.ma == "L5M-DT-13" and not c.nhan.endswith("命"))
                           and not (c.ma == "L5M-DT-17" and c.nhan.endswith(("旺相", "休囚")))]
                    assert not sai, (muc, sai)


# ---------------------------------------------------------------- vị trí dụng thần (định nghĩa, viết lại độc lập)
def test_vi_tri_dung_than_theo_dinh_nghia():
    doi = {"白": "勾", "勾": "白", "元": "朱", "朱": "元"}
    for k in MAU:
        cc = cc_ban(k, nien_menh="乙巳")
        ban, tt = cc.trang_thai.ban, cc.trang_thai
        for m in D.MUC.values():
            for vai, yt in m.dung:
                p, _ = D.tim_cung(tt, yt, "甲辰", 3)
                loai, _, x = yt.partition(":")
                if loai == "mon":
                    assert ban[p].mon == x
                elif loai == "sao":
                    assert ban[p].thien_sao == x
                elif loai == "can":
                    assert ban[p].thien_can == x
                elif loai == "vai":
                    assert p == tt.cung_ten[x]
                elif loai == "than":
                    co = {ban[q].thien_than for q in range(1, 10)}
                    assert ban[p].thien_than == (x if x in co else doi[x])   # D2 「因事用…」: lấy ô cùng vị trí
                elif loai == "cung":
                    assert p == int(x)
                elif loai == "phuong":
                    assert p == 3


def test_d2_than_vang_lay_o_cung_vi_tri():
    # Âm độn (V21 b) không có 朱雀: mục 文书 lấy ô 玄武, có cảnh báo; dương độn có 朱雀 thật, không cảnh báo
    for k in [b for b in MAU if b[0] == "阴"][:5]:
        x = ldm(k, "MP-WS", nien_menh="乙巳")
        assert "朱" not in CUU_THAN["阴"]
        v = next(d for d in x.dung if d.vai == "朱雀")
        assert cc_ban(k, nien_menh="乙巳").trang_thai.ban[v.cung].thien_than == "元" and "D2" in v.ghi_chu
        assert any("因事用" in c for c in x.canh_bao)
    for k in [b for b in MAU if b[0] == "阳"][:5]:
        x = ldm(k, "MP-WS", nien_menh="乙巳")
        assert not any("因事用" in c for c in x.canh_bao)


# ---------------------------------------------------------------- câu từng mục, đáp án chép từ sách
# Bảng MP-TXL tr.pdf 56 (伤门宫 đối với cung kia → 结果)
BANG_56 = {
    "MP-BN": {"生助": "缉拿无果", "受制": "缉拿无果", "比扶": "缉拿无果", "克制": "缉拿归案", "脱泄": "缉拿归案"},
    "MP-TZ": {"生助": "讨债无果", "受制": "讨债无果", "比扶": "另谋他法", "克制": "讨债得利", "脱泄": "讨债得利"},
    "MP-XW": {"生助": "寻物有果", "受制": "寻物有果", "比扶": "寻物有果", "克制": "寻物无果", "脱泄": "寻物无果"},
}
REL5_TEST = {"生": "生助", "被克": "受制", "比和": "比扶", "同宫": "比扶", "克": "克制", "被生": "脱泄"}


@pytest.mark.parametrize("muc", ["MP-BN", "MP-TZ", "MP-XW"])
def test_bang_56_thuong_no_tim(muc):
    gap = set()
    for i, k in enumerate(MAU):
        nm = LUC_THAP[(i * 17) % 60]
        x = ldm(k, muc, nien_menh=nm)
        tt = cc_ban(k, nien_menh=nm).trang_thai
        s = mon_o(tt.ban, "伤")
        b = {"MP-BN": next(p for p in range(1, 10) if tt.ban[p].thien_than == "合"), "MP-TZ": tt.cung_ten["天乙"],
             "MP-XW": tt.cung_ten["年命"]}[muc]
        r = REL5_TEST[qh(s, b)]
        c = cau(x, {"MP-BN": "L5M-DT-06", "MP-TZ": "L5M-DT-07", "MP-XW": "L5M-DT-08"}[muc])
        assert len(c) == 1 and c[0].nhan == r and BANG_56[muc][r] in c[0].loi, (k, muc)
        gap.add(r)
    assert gap == set(BANG_56[muc])   # mẫu phủ đủ 5 quan hệ


def test_bi_nan_bon_chieu():
    # MP-LD tr.pdf 11 「大约以生我为吉，我生为凶，克我为忧，我克为虞」
    dung = {"生": "生我", "被生": "我生", "克": "克我", "被克": "我克"}
    gap = set()
    for i, k in enumerate(MAU):
        nm = LUC_THAP[(i * 17) % 60]
        x = ldm(k, "MP-BL", nien_menh=nm)
        tt = cc_ban(k, nien_menh=nm).trang_thai
        q = qh(mon_o(tt.ban, "杜"), tt.cung_ten["年命"])
        c = cau(x, "L5M-DT-16")
        assert [y.nhan for y in c] == ([dung[q]] if q in dung else []), k
        gap |= {y.nhan for y in c}
    assert gap == set(dung.values())


def test_cau_tai_mp_ld_va_nguoi_giang():
    # MP-LD 「若生门宫生命、克命（比合），其财必得」, 「若命宫克生门，生财反是」; người giảng 「年命宫克制生门宫，也有财利」, 「脱泄…损财」
    for i, k in enumerate(MAU):
        nm = LUC_THAP[(i * 17) % 60]
        x = ldm(k, "MP-QC", nien_menh=nm)
        tt = cc_ban(k, nien_menh=nm).trang_thai
        q = qh(mon_o(tt.ban, "生"), tt.cung_ten["年命"])
        a = [y.nhan for y in cau(x, "L5M-DT-01")]
        b = [y.nhan for y in cau(x, "L5M-DT-02")]
        assert a == {"生": ["生命"], "克": ["克命"], "比和": ["比合"], "同宫": ["比合"], "被克": ["命克"], "被生": []}[q], k
        assert b == {"生": ["得财"], "克": ["得财"], "比和": ["得财"], "同宫": ["得财"], "被克": ["命克有利"], "被生": ["损财"]}[q], k


def test_hanh_thi_khong_can_menh():
    for k in MAU[:20]:
        x = ldm(k, "MP-HS", thang="庚午", tiet_khi="夏至")
        assert not x.chua_xet
        nh = {c.nhan for c in cau(x, "L5M-DT-03")}
        assert len(nh & {"和义", "迫制", "比和"}) == 1 and len(nh & {"旺相", "休囚"}) == 1


def test_cong_thanh_ba_nam_bay():
    for k in MAU:
        x = ldm(k, "MP-GC")
        assert bool(cau(x, "L5M-DT-42")) == (mon_o(cc_ban(k).trang_thai.ban, "开") in (3, 5, 7)), k


def test_ruy_noi_ngoai_ban():
    # MP-TXL tr.pdf 58: dương độn 坎艮震巽 (1 8 3 4) nội, 离坤兑乾 (9 2 7 6) ngoại; âm độn ngược; cung 5 không xếp
    for k in MAU:
        x = ldm(k, "MP-BB")
        p = next(q for q in range(1, 10) if cc_ban(k).trang_thai.ban[q].thien_sao == "芮")
        c = cau(x, "L5M-DT-20")
        if p == 5:
            assert not c
        else:
            noi = (1, 8, 3, 4) if k[0] == "阳" else (9, 2, 7, 6)
            assert [y.nhan for y in c] == ["在里" if p in noi else "在表"], k


def test_dao_phi_cung_va_khac_cung():
    # D5: cùng cung theo cặp thiên / địa; khác cung theo hành cung (theo hành can thì 「定来」 chết)
    gap = set()
    for k in MAU:
        ban = cc_ban(k).trang_thai.ban
        b = next(p for p in range(1, 10) if ban[p].thien_can == "丙")
        g = next(p for p in range(1, 10) if ban[p].thien_can == "庚")
        mong = []
        if ban[g].dia_can == "丙":
            mong.append("定来")
        if ban[b].dia_can == "庚":
            mong.append("不来")
        if not mong:
            mong = {"克": ["不来"], "被克": ["定来"]}.get(qh(b, g), [])
        assert sorted(y.nhan for y in cau(ldm(k, "MP-DF"), "L5M-DT-28")) == sorted(mong), k
        assert len(mong) <= 1   # 天丙加地庚 và 天庚加地丙 không cùng một bàn (đo: 0 / 1.080 bàn × 2 phép)
        gap |= set(mong)
    assert gap == {"定来", "不来"}


def test_an_cu_cung_5():
    for i, k in enumerate(MAU):
        nm = LUC_THAP[(i * 17) % 60]
        m = cc_ban(k, nien_menh=nm).trang_thai.cung_ten["年命"]
        c = [y.nhan for y in cau(ldm(k, "MP-AJ", nien_menh=nm), "L5M-DT-23")]
        assert c == {"生": ["生我"], "克": ["克我"]}.get(qh(5, m), []), k


# MP-TXL tr.pdf 57 (bảng 守门 người giảng): can địa bàn ở cung Trực Sử → tên cách
BANG_57 = {"戊": "青龙缠户", "己": "地户蔽门", "庚": "太白入门", "辛": "白虎拦门", "壬": "玄武守门", "癸": "腾蛇守门", "丁": "玉女守门",
           "丙": "月映当门", "乙": "日照门间"}


def test_gia_trach_thu_mon_bang_57():
    # MP-LD tr.pdf 11 「占家中之吉凶，盖以守门之奇仪为定，即玉女守门、太白入门之类是之」
    gap = set()
    for k in MAU:
        x = ldm(k, "MP-JZ")
        tt = cc_ban(k).trang_thai
        p = tt.cung_ten["太乙"]
        d = tt.ban[p].dia_can
        c = cau(x, "L5M-DT-10")
        assert len(c) == 1 and x.dung[0].cung == p
        if d in BANG_57:
            assert BANG_57[d] in c[0].bang_chung, (k, d, c[0].bang_chung)
            gap.add(d)
    assert len(gap) >= 7


def test_tu_tung_nguyen_cao_la_chu():
    # D1: 「原告为主，被告为客」 + 「地盘地乙是主司」: nhãn 主 theo cung 地乙
    for k in MAU:
        tt = cc_ban(k).trang_thai
        x = ldm(k, "MP-TT")
        kp = mon_o(tt.ban, "开")
        mong = sorted(f"{qh(kp, tt.cung_ten[v])}{t}" for v, t in (("地乙", "主"), ("天乙", "客"))
                      if qh(kp, tt.cung_ten[v]) in ("生", "克"))
        assert sorted(y.nhan for y in cau(x, "L5M-DT-05")) == mong, k
        assert any("D1" in c for c in x.canh_bao)


def test_so_muc_theo_am_duong_ha_do():
    # D6 (sửa sau kiểm toán Gemini): lời Án 「按阴阳来论，壬为一，癸为六。甲三乙八，戊五己十，余同」 = số Hà Đồ: can dương số lẻ (天数), can âm
    # số chẵn (地数) → 丙7 丁2 庚9 辛4; ví dụ chú gốc 「天盘癸加地盘丁，癸六数，丁二数，共八数」 khớp
    assert D.SO_AN == {"壬": 1, "癸": 6, "甲": 3, "乙": 8, "戊": 5, "己": 10, "丙": 7, "丁": 2, "庚": 9, "辛": 4}
    assert D.SO_AN["癸"] + D.SO_AN["丁"] == 8
    for c, n in D.SO_AN.items():
        assert n in D.SO_HANH[HANH_CAN[c]] and (n % 2 == 1) == (c in "甲丙戊庚壬"), c
    for k in MAU[:30]:
        x = ldm(k, "MP-QC", nien_menh="乙巳")
        o = cc_ban(k, nien_menh="乙巳").trang_thai.ban[x.dung[0].cung]
        c = cau(x, "L5M-DT-47")[0]
        assert f"tổng theo Án {D.SO_AN[o.thien_can] + D.SO_AN[o.dia_can]}" in c.bang_chung, k


@pytest.mark.slow
def test_ung_ky_can_dia_duoi_dung_than():
    for k in MAU:
        for muc in D.MUC:
            x = ldm(k, muc, nien_menh="乙巳", nam="甲辰", cung_phuong=2)
            p = x.dung[0].cung
            c = cau(x, "L5M-DT-46")
            assert len(c) == 1 and c[0].ky == (cc_ban(k, nien_menh="乙巳").trang_thai.ban[p].dia_can,), (k, muc)


# ---------------------------------------------------------------- đáp án người giảng trên bàn ví dụ
def test_mp_da_014_bat_nguoi_thuong_mon_ung_dinh():
    """MP-TXL tr.pdf 11 「伤门乃缉捕，坐下丁奇」 → ngày 丁未."""
    da = DAP_AN["MP-DA-014"]
    x = ldm_vd("MP-TXL-10", "MP-BN")
    assert x.dung[0].cung == int(da["cung"]) == 7
    assert cau(x, "L5M-DT-46")[0].ky == (da["gia_tri"],) == ("丁",)


def test_mp_da_058_cau_tai_sinh_mon_ung_quy_va_d4():
    """MP-TXL tr.pdf 100 「直接找用神，生门宫。依然是迫制格，地盘癸仪」: 生门 ở 坎1, 迫制, ứng 癸. Mệnh 戊 (艮8) khắc 生门 → MP-LD 「反是」
    không trái lời đoán 「必然有破财耗损之事」; người giảng nêu lý do 生门 迫制, nên ví dụ không phải bằng chứng một biến cho bên
    nào (D4)."""
    da = DAP_AN["MP-DA-058"]
    x = ldm_vd("MP-TXL-100", "MP-QC", nien_menh="戊辰", thang="庚午")
    assert x.dung[0].cung == int(da["cung"]) == 1
    assert cau(x, "L5M-DT-46")[0].ky == ("癸",)
    assert [c.nhan for c in cau(x, "L5M-DT-01")] == ["命克"]
    assert [c.nhan for c in cau(x, "L5M-DT-02")] == ["命克有利"]   # lệch có tên, hiện kèm lớp người giảng
    h = ldm_vd("MP-TXL-100", "MP-HS", thang="庚午")
    assert "迫制" in {c.nhan for c in cau(h, "L5M-DT-03")}


def test_mp_da_049_054_benh_thien_nhue_ung_nham():
    """MP-TXL tr.pdf 82 「芮星为病符，照临巽宫」; 「巽宫的地盘是壬仪，对应壬寅年」."""
    x = ldm_vd("MP-TXL-82", "MP-BB")
    assert x.dung[0].cung == int(DAP_AN["MP-DA-049"]["cung"]) == 4
    assert cau(x, "L5M-DT-46")[0].ky == ("壬",)
    assert [c.nhan for c in cau(x, "L5M-DT-20")] == ["在里"]   # dương độn, 巽4 nội bàn


def test_mp_da_048_cong_danh_khai_mon_khac_che():
    """MP-TXL tr.pdf 55 「年命戊仪周游兑宫，开门宫克制」: 开 ở 离9 (ảnh), mệnh 兑7 → 克命 (D8, sửa lệch của L5a)."""
    x = ldm_vd("MP-TXL-55", "MP-GM", nien_menh="戊午")
    assert x.dung[0].cung == 9
    assert [c.nhan for c in cau(x, "L5M-DT-04")] == ["克命"]


# ---------------------------------------------------------------- chặn C2 / C6 / C7, đầu vào
def test_c6_c7_dau_vao_khong_phai_l4_minh_phap():
    from kmdg.l2_chuyen_ban import lap_ban as lap_cb
    from kmdg.l2_phi_ban import lap_ban as lap_pb
    from kmdg.l4_cach_cuc import cach_cuc as cc_pb
    from kmdg.l4_duong_ban import cach_cuc as cc_db
    b = lap_ban_minh_phap("阳", 1, "甲子", ThamSo())
    for sai in (trang_thai(b.ban), b, None):
        with pytest.raises(ToHopCam) as e:
            D.luan_doan_muc(sai, "MP-QC")
        assert e.value.ma == "C6"
    for sai in (cc_pb(lap_pb("阳", 1, "甲子")), cc_db(lap_cb("阳", 1, "甲子"))):
        with pytest.raises(ToHopCam) as e:
            D.luan_doan_muc(sai, "MP-QC")
        assert e.value.ma == "C7"


def test_c2_chan_truoc_khi_tinh(monkeypatch):
    import kmdg.minh_phap as MP

    def khong_duoc_goi(*a, **k):
        raise AssertionError("không được tính gì khi cấu hình cấm")
    for ten in ("tu_tru", "dinh_cuc", "lap_ban_minh_phap", "trang_thai", "cach_cuc", "luan_doan", "luan_doan_muc"):
        monkeypatch.setattr(MP, ten, khong_duoc_goi)
    ch = CauHinh(CoChe.CHUYEN_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.MINH_PHAP)
    with pytest.raises(ToHopCam) as e:
        MP.luan_doan_muc_tu_thoi_diem(datetime(2026, 11, 13, 9, 30, tzinfo=timezone(timedelta(hours=7))), "MP-QC", cau_hinh=ch)
    assert e.value.ma == "C2"


@pytest.mark.parametrize("kw", [dict(muc="MP-XX"), dict(muc="求财"), dict(cung_phuong=0), dict(cung_phuong=10), dict(cung_phuong=True),
                                dict(cung_phuong=2.0), dict(cung_phuong="3")])
def test_dau_vao_sai_bao_loi(kw):
    cc = cc_ban(("阳", 1, "甲子"))
    with pytest.raises(ValueError):
        D.luan_doan_muc(cc, kw.pop("muc", "MP-LR"), **kw)


def test_lai_nguoi_co_tien_nhu_va_co_linh():
    # D7: 「进茹格、机铃格乃进神」 — có 进茹 thì 必来; phương sinh mệnh + 和义 mà không 进茹 → chưa xét (机铃格 chưa có); chiều 命生方 có cảnh báo
    gap = set()
    for i, k in enumerate(MAU):
        nm = LUC_THAP[(i * 17) % 60]
        cc = cc_ban(k, nien_menh=nm)
        tt = cc.trang_thai
        menh = tt.cung_ten["年命"]
        for p in range(1, 10):
            if p == menh:
                continue
            x = ldm(k, "MP-LR", nien_menh=nm, cung_phuong=p)
            q = qh(p, menh)
            c48 = cau(x, "L5M-DT-48")
            assert [y.nhan for y in c48] == {"生": ["方生命"], "被生": ["命生方"]}.get(q, []), (k, p)
            if q == "被生":
                assert "他来脱我" in c48[0].giai and "ắt đến" not in c48[0].giai   # lượt 5 H4
            if c48:
                assert "进茹" in c48[0].bang_chung   # cờ bổ trợ của chú gốc (H4)
            hn = q == "生" and D._mon_cung(tt, p, tt.ban[p].mon) in ("和", "义")
            tien = cc.co(p, "进茹")
            assert bool(cau(x, "L5M-DT-49")) == (hn and tien), (k, p)
            assert any(m == "L5M-DT-49" and "机铃格" in l for m, l in x.chua_xet) == (hn and not tien), (k, p)
            gap.add((hn, tien))
    assert (True, True) in gap and (True, False) in gap


def test_d3_cung_cung_menh_co_canh_bao():
    n = 0
    for i, k in enumerate(MAU):
        nm = LUC_THAP[(i * 17) % 60]
        x = ldm(k, "MP-GM", nien_menh=nm)
        trung = x.dung[0].cung == cc_ban(k, nien_menh=nm).trang_thai.cung_ten["年命"]
        assert any("cùng cung năm mệnh" in c for c in x.canh_bao) == trung, k
        n += trung
    assert n > 0


def test_lai_nguoi_can_phuong():
    x = ldm(MAU[1], "MP-LR", nien_menh="乙巳")
    assert any(m == "L5M-DT-48" for m, _ in x.chua_xet) and not cau(x, "L5M-DT-48")


# ---------------------------------------------------------------- JSON
@pytest.mark.slow
def test_json_muc_thuan_va_khop_may():
    t = "2026-11-13T09:30:00+07:00"
    j = X.lap_luan_doan_muc_minh_phap_json(t, "MP-QC", nien_menh="乙巳")
    assert json.loads(json.dumps(j, ensure_ascii=False)) == j
    from kmdg.minh_phap import luan_doan_muc_tu_thoi_diem
    kq, m = luan_doan_muc_tu_thoi_diem(datetime.fromisoformat(t), "MP-QC", nien_menh="乙巳")
    assert [c["cau"] for c in j["muc"]["cau"]] == [c.cau for c in m.cau]
    assert [c["ky"] for c in j["muc"]["cau"]] == [list(c.ky) for c in m.cau]
    assert j["muc"]["dung"][0]["cung"] == m.dung[0].cung == j["ban"]["luan_doan"]["cung_dung"]
    for c in j["muc"]["cau"]:
        assert c["nguon"]["sach"] == DTZ[c["ma"]]["sach"] and c["nguon"]["trang_thai"] == DTZ[c["ma"]]["trang_thai"]
    dm = X.muc_minh_phap_json()
    assert [d["ma"] for d in dm] == list(D.MUC) and json.loads(json.dumps(dm, ensure_ascii=False)) == dm
    assert next(d for d in dm if d["ma"] == "MP-LR")["can_phuong"]


@pytest.mark.parametrize("kw", [dict(thoi_diem="13/11/2026"), dict(tham_so={"V99": "a"}), dict(muc="MP-XX"), dict(cung_phuong=2.0)])
def test_json_muc_dau_vao_sai(kw):
    a = {"thoi_diem": "2026-11-13T09:30:00+07:00", "muc": "MP-LR", **kw}
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_minh_phap_json(**a)


@pytest.mark.slow
def test_do_cau_chet_dung_than_mau():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    import do_cau_chet as DC
    ap = DC.quet_minh_phap_dung_than(range(0, 1080, 13))
    assert set(ap) == {f"{m}:{n}" for m, ds in D.CAU.items() for n in ds}


@pytest.mark.slow
def test_do_cau_chet_minh_phap_dung_than():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    import do_cau_chet as DC
    ap = DC.quet_minh_phap_dung_than()
    biet = DC.da_biet()
    assert sorted(k for k, n in ap.items() if n == 0) == sorted(biet["chet_mp_dt"])
    assert sorted(k for k, n in ap.items() if n == DC.TONG_BAN) == sorted(biet["luon_ap_mp_dt"])


# ---------------------------------------------------------------- lượt 5 (kiểm lại độc lập, 06/12/2026): sửa trực tiếp DT-22, DT-27, DT-41
# Lý do: bao-cao/kiem-toan-ai/2026-12-06-luot5-minh-phap/QUYET_DINH.md. Ô thay D2 viết lại: 勾陈 thay 白虎, 玄武 thay 朱雀.
O_THAY = {"白": "勾", "朱": "元"}


def test_luot5_dt22_kinh_mon_gap_chu_tuoc_bach_ho_ca_o_thay():
    """「惊门值朱雀，口舌争端；惊门值白虎，打架斗殴」 (MP-LD): bàn không có thần đó thì ô thay (D2) cũng tính."""
    gap = set()
    for k in MAU:
        ban = cc_ban(k).trang_thai.ban
        t = ban[mon_o(ban, "惊")].thien_than
        co = {ban[q].thien_than for q in range(1, 10)}
        mong = [nh for x, nh in (("朱", "口舌"), ("白", "斗殴")) if t == x or (x not in co and t == O_THAY[x])]
        assert [c.nhan for c in cau(ldm(k, "MP-KS"), "L5M-DT-22")] == mong, (k, t)
        gap |= {(nh, t) for nh in mong}
    assert {("口舌", "元"), ("斗殴", "勾")} <= gap   # có ca ô thay ở cả hai độn


def test_luot5_dt27_khong_lay_o_thay_trung_than_kia():
    """MP-LT: thần vắng (V21) mà ô thay chính là thần kia của mục (玄武 ↔ 朱雀) thì không lập câu, ghi chưa xét."""
    for k in MAU:
        ban = cc_ban(k, nien_menh="乙巳").trang_thai.ban
        co = {ban[q].thien_than for q in range(1, 10)}
        x = ldm(k, "MP-LT", nien_menh="乙巳")
        for ten, ky in (("玄武", "元"), ("朱雀", "朱")):
            ds = [c for c in cau(x, "L5M-DT-27") if c.nhan.startswith(f"{ten}:")]
            if ky in co:
                assert len(ds) <= 1, (k, ten)
            else:
                assert not ds and any(m == "L5M-DT-27" and ten in l for m, l in x.chua_xet), (k, ten)
        assert "元" in co or "朱" in co


def test_luot5_dt41_khong_trung_khong_vong():
    """「天盘六庚入墓空亡」: 庚 không và cung 庚 không cùng lúc chỉ in một câu 空亡."""
    gap = set()
    for k in MAU:
        tt = cc_ban(k).trang_thai
        g = next(p for p in range(1, 10) if tt.ban[p].thien_can == "庚")
        khong = any(s.ten == "空" and (s.doi_tuong in ("cung", "can:庚")) for s in tt[g])
        mo = any(s.ten == "入墓" and s.doi_tuong == "can:庚" for s in tt[g])
        nh = [c.nhan for c in cau(ldm(k, "MP-DF"), "L5M-DT-41")]
        assert nh.count("空亡") == int(khong) and nh.count("入墓") == int(mo), (k, nh)
        gap.add((khong, mo))
    assert (True, False) in gap and (False, False) in gap


def test_thai_tue_nam_giap_theo_v48():
    """Thái tuế năm Giáp (mục 田禾, 国运): cung có 戊 trên thiên bàn (V48 b, anh Dũng chốt 07/12/2026); năm khác lấy can năm.
    Ca cố ý sai: V48 a lấy nghi tuần thủ (甲辰 → 壬)."""
    from kmdg.l3_minh_phap import cung_can_thien
    for k in MAU[:20]:
        for v48, can in (("b", "戊"), ("a", "壬")):
            ts = ThamSo(V48=v48)
            tt = trang_thai(lap_ban_minh_phap(*k, ts).ban, tham_so=ts)
            p, gc = D.tim_cung(tt, "thai_tue", nam="甲辰")
            assert p == cung_can_thien(tt.ban, can) and f"can thiên bàn {can} (V48 {v48})" in gc, (k, v48, gc)
        tt = trang_thai(lap_ban_minh_phap(*k, ThamSo()).ban)
        assert D.tim_cung(tt, "thai_tue", nam="丙午")[0] == cung_can_thien(tt.ban, "丙")

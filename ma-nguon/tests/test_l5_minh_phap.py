# -*- coding: utf-8 -*-
"""L5 Minh Pháp khung (lượt L5a, 06/12/2026): 三乙四宫, chủ – khách, quan hệ hai cung (Xu Yếu), 連 / 屬 / 間 / 關, 年命, vượng suy,
ứng kỳ — kmdg/l5_minh_phap.py.

Đáp án lấy từ sách, không lấy từ mã: câu ca MP-LD tr.pdf 7–10, câu ca XY-T (khóa tra trong quy_tac_L5.csv), lời người giảng trên
bàn ví dụ (du-lieu-kiem-thu/MP_dap_an.csv, MP_ban_vi_du.csv). Chỗ sách không nói rõ: bao-cao/kiem-toan-ai/2026-12-06-l5a-minh-phap/
QUYET_DINH.md (G1–G10; G10 năm Giáp: V48 b, anh Dũng chốt 07/12/2026, MP-DA-045 khớp). Lệch có tên với người giảng: MP-DA-048 (遁干相冲, 相害), MP-DA-054 (chi của ám thiên).
Sửa ở lượt L5b (QUYET_DINH 2026-12-06-l5b D8): MP-DA-048 「开门宫克制」 khớp hành cung — 明使 开 ở 离9 (ảnh), lượt L5a đọc nhầm 坎1.
"""
import sys
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import pytest

from conftest import doc_csv
from kmdg import l5_minh_phap as L5
from kmdg.bien_the import ThamSo
from kmdg.co_so import HANH_CUNG, KHAC, LUC_THAP, NGHI_TUAN_THU, SINH
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
from kmdg.l3_minh_phap import trang_thai
from kmdg.l4_minh_phap import cach_cuc
from kmdg.loi import ToHopCam
from kmdg.nguon_quy_tac import NGUON_QUY_TAC
from kmdg.to_hop import CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian, ghep_ket_luan

GOC = Path(__file__).resolve().parents[2]
QUY_TAC = GOC / "quy-tac"
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
MAU = TAT_CA_BAN[::7]   # bước 7 cho lớp nhanh; quét đủ 1.080 bàn ở test_do_cau_chet_minh_phap (slow)
BANG = doc_csv("quy_tac_L5.csv", QUY_TAC)
L5M = {r["ma"]: r for r in BANG if r["ma"].startswith("L5M-")}
L5M_KHUNG = {m: r for m, r in L5M.items() if not m.startswith(("L5M-DT-", "L5M-ZS-", "L5M-SD-"))}   # khung L5a; L5M-DT-, L5M-ZS-: test dụng thần, 雜事
DAP_AN = {r["ma"]: r for r in doc_csv("MP_dap_an.csv")}
BAN_VD = {r["ma"]: r for r in doc_csv("MP_ban_vi_du.csv")}


@lru_cache(maxsize=None)
def ld(k, phep="鸣法", nien_menh=None, dung=None, thang=None, ngay=None, nam=None, v13="a", v48="b"):
    ts = ThamSo(**PHEP[phep], V13=v13, V48=v48)
    b = lap_ban_minh_phap(*k, ts)
    tt = trang_thai(b.ban, ngay, thang, nien_menh, ts)
    return L5.luan_doan(cach_cuc(tt), nam, dung)


def ld_vd(ma, **kw):
    """Luận đoán trên bàn ví dụ của MP_ban_vi_du.csv (phép, độn, cục, giờ lấy từ bảng)."""
    v = BAN_VD[ma]
    return ld((v["don"], int(v["cuc"]), v["gio"]), v["phep"], **kw)


def vt(x, vai):
    return next(v for v in x.vi_tri if v.vai == vai)


def cau(x, ma, doi_tuong=""):
    return [c for c in x.cau if c.ma == ma and doi_tuong in c.doi_tuong]


# ---------------------------------------------------------------- bảng quy tắc
def test_bang_l5m_sinh_lai_tu_cong_cu():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    from lap_bang_quy_tac_l5_minh_phap import DONG_L5M
    assert [d["ma"] for d in DONG_L5M] == list(L5M)
    for d in DONG_L5M:
        r = L5M[d["ma"]]
        assert {k: str(v) for k, v in d.items()} == {k: r[k] for k in d}, d["ma"]


def test_dong_l5m_noi_cuoi_bang_va_la_minh_phap():
    ma = [r["ma"] for r in BANG]
    assert ma[-len(L5M):] == list(L5M)
    assert all(r["phai"] == "Minh Pháp" and r["tang"] == "L5" and r["sach"] in ("MP-LD", "XY-T", "XY-H", "MP-TXL") for r in L5M.values())


def test_ma_cau_trong_may_co_trong_bang_va_nguoc_lai():
    assert set(L5.CAU) | set(L5.CHUA_HO_TRO) == set(L5M_KHUNG)
    assert not set(L5.CAU) & set(L5.CHUA_HO_TRO)
    for ma in L5.CHUA_HO_TRO:
        assert L5M[ma]["trang_thai"].startswith("Chưa đủ chữ"), ma
    for ma in L5.CAU:
        assert not L5M[ma]["trang_thai"].startswith("Chưa đủ chữ"), ma


def test_nguon_cau_khop_bang():
    x = ld(MAU[3], nien_menh="乙巳", dung=2, thang="庚午", ngay="丁巳", nam="甲辰")
    for c in x.cau:
        r = L5M[c.ma]
        assert c.nguon == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", c.ma
        assert NGUON_QUY_TAC[c.ma][0] == r["sach"]
        assert c.lop == L5.LOP[r["sach"]]


def test_khoa_tra_co_that_o_trang():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    from kiem_quy_tac import khoa_co_that
    sai = [(m, r["vi_tri"], r["khoa_tra"]) for m, r in L5M.items() if khoa_co_that(r["sach"], r["vi_tri"], r["khoa_tra"]) is not True]
    assert not sai


@pytest.mark.parametrize("phep", ["鸣法", "括囊"])
def test_moi_cau_ra_thuoc_danh_muc(phep):
    biet = {f"{m}:{n}" for m, ds in L5.CAU.items() for n in ds}
    for i, k in enumerate(MAU):
        for nm, dung in ((None, None), (LUC_THAP[(i * 17) % 60], i % 9 + 1)):
            x = ld(k, phep, nm, dung, LUC_THAP[(i * 7) % 60], LUC_THAP[(i * 11) % 60], LUC_THAP[(i * 13) % 60])
            assert x.khoa() <= biet, (k, x.khoa() - biet)
            assert {m for m, _ in x.chua_ho_tro} == set(L5.CHUA_HO_TRO)


# ---------------------------------------------------------------- 三乙四宫 (MP-LD tr.pdf 7; R9 = QUYET_DINH G1)
def test_vi_tri_bon_cung_theo_dinh_nghia():
    for k in MAU:
        x = ld(k)
        b = lap_ban_minh_phap(*k, ThamSo(**PHEP["鸣法"])).ban
        g = k[2]
        nghi = NGHI_TUAN_THU[LUC_THAP.index(g) // 10]
        can = nghi if g[0] == "甲" else g[0]
        # 时干 = cung có can giờ trên thiên bàn; 天乙 = Trực Phù thiên bàn bay tới cung can giờ địa bàn (thiên bàn ở đó là nghi
        # tuần thủ); 地乙 = cung tuần thủ (nghi tuần thủ ở địa bàn); 太乙 = cung có Trực Sử
        assert b[vt(x, "时干").cung].thien_can == can
        assert b[vt(x, "天乙").cung].dia_can == can and b[vt(x, "天乙").cung].thien_can == nghi
        assert b[vt(x, "地乙").cung].dia_can == nghi
        assert vt(x, "太乙").cung == next(p for p in range(1, 10) if b[p].truc_su)


def test_r9_trung_cung_liet_ke_rieng():
    gap = 0
    for k in MAU:
        x = ld(k)
        vai = [v.vai for v in x.vi_tri]
        assert vai == ["时干", "天乙", "太乙", "地乙"]  # đủ bốn, không gộp dù trùng cung
        for v in x.vi_tri:
            trung = [w.vai for w in x.vi_tri if w.cung == v.cung and w.vai != v.vai]
            assert ("R9" in v.ghi_chu) == bool(trung), (k, v)
            assert ("Trung 5" in v.ghi_chu) == (v.cung == 5)
            gap += bool(trung)
    assert gap  # mẫu có bàn trùng cung (ca phủ)


def test_mp_da_034_thien_at_cung_cung_thoi_can():
    da = DAP_AN["MP-DA-034"]
    x = ld_vd(da["ban"])
    assert vt(x, "天乙").cung == vt(x, "时干").cung == int(da["cung"])
    assert "时干" in vt(x, "天乙").ghi_chu and "天乙" in vt(x, "时干").ghi_chu


def test_mp_da_026_027_028_menh_va_thoi_can():
    x = ld_vd("MP-TXL-46", nien_menh=BAN_VD["MP-TXL-46"]["nam_menh"])
    assert vt(x, "年命").cung == int(DAP_AN["MP-DA-026"]["cung"])
    assert vt(x, "时干").cung == int(DAP_AN["MP-DA-027"]["cung"])
    # 「年命宫克制时干宫」 (土克水): không có dụng thần thì 时干宫 là 发端; mệnh khắc 发端 = 我克
    c = cau(x, "L5M-KD-03")
    assert [y.nhan for y in c] == ["我克"] and "(1→5)" in c[0].doi_tuong
    assert "土克水" == DAP_AN["MP-DA-028"]["ket_luan"] and HANH_CUNG[5] == "土" and HANH_CUNG[1] == "水"


# ---------------------------------------------------------------- 时干 值 九星 / 九神 / 九门 (MP-LD tr.pdf 9–10)
def test_thoi_can_moi_ban_mot_sao_mot_than_mot_mon():
    for phep in ("鸣法", "括囊"):
        for k in MAU:
            x = ld(k, phep)
            o = lap_ban_minh_phap(*k, ThamSo(**PHEP[phep])).ban[vt(x, "时干").cung]
            assert [c.nhan for c in cau(x, "L5M-KD-04")] == [o.thien_sao]
            assert [c.nhan for c in cau(x, "L5M-KD-05")] == [o.thien_than]
            assert [c.nhan for c in cau(x, "L5M-KD-06")] == [o.mon]
            assert len(cau(x, "L5M-KD-07")) == 1 and cau(x, "L5M-KD-07")[0].nhan.startswith(o.mon + ":")


# ---------------------------------------------------------------- sinh khắc hai cung theo hành cung (G2 = M1)
def _qh(a, b):
    ha, hb = HANH_CUNG[a], HANH_CUNG[b]
    return "生" if SINH[ha] == hb else "被生" if SINH[hb] == ha else "克" if KHAC[ha] == hb else "被克" if KHAC[hb] == ha else "比和"


def test_hanh_cung_doc_lap():
    for a in range(1, 10):
        for b in range(1, 10):
            assert L5.qh_cung(a, b) == ("同宫" if a == b else _qh(a, b))
    assert L5.qh_cung(5, 1) == "克" and L5.qh_cung(9, 7) == "克"   # MP-DA-028 中宫土克坎水; MP-DA-048 开门 离9 火克兑7 金 (L5b D8)


def test_chu_khach_sinh_khac_theo_hanh_cung():
    for k in MAU:
        x = ld(k)
        chu, khach = vt(x, "地乙").cung, vt(x, "天乙").cung
        nhan = [c.nhan for c in cau(x, "L5M-CK-02")]
        q = "同宫" if chu == khach else _qh(chu, khach)
        assert nhan == (["生"] if q in ("生", "被生") else ["克"] if q in ("克", "被克") else []), k
        assert bool(cau(x, "L5M-QH-04")) == (chu == khach)


def test_khac_khach_gom_ca_dao():
    """G3 (M2): 盗 = khách sinh thời can; 「克客盗客客非宜」."""
    co_dao = 0
    for k in MAU:
        x = ld(k)
        t, khach = vt(x, "时干").cung, vt(x, "天乙").cung
        q = "同宫" if t == khach else _qh(t, khach)
        assert bool([c for c in cau(x, "L5M-CK-04") if c.nhan == "客"]) == (q in ("克", "被生")), k
        co_dao += q == "被生"
    assert co_dao


# ---------------------------------------------------------------- 間 / 關 (G4 = M3)
def test_gian_quan_dinh_nghia():
    """G4: 間 = cung trên cung ngắn của vòng 1…9 (cùng hình học vòng với 夾 ±1, 關 ±4 của XY-T tr.pdf 98)."""
    assert L5.cung_gian(1, 4) == (2, 3) and L5.cung_gian(4, 1) == (3, 2) and L5.cung_gian(9, 2) == (1,)
    assert L5.cung_gian(2, 7) == (1, 9, 8) and L5.cung_gian(3, 4) == () and L5.cung_gian(1, 9) == () and L5.cung_gian(6, 6) == ()
    for a in range(1, 10):
        for b in range(1, 10):
            g = L5.cung_gian(a, b)
            assert set(g) == set(L5.cung_gian(b, a)) and len(g) <= 3 and len(g) == min((b - a) % 9, (a - b) % 9) - (a != b)
    # ca cố ý sai: hai cách chỉ để đo cho kết quả khác — phép kiểm phải phân biệt được
    assert L5.cung_gian(9, 2, "khoang") != L5.cung_gian(9, 2) and L5.cung_gian(4, 1, "vong") != L5.cung_gian(4, 1)
    assert L5.cung_quan(1) == (5, 6) and L5.cung_quan(5) == (1, 9) and L5.cung_quan(9) == (4, 5)
    with pytest.raises(ValueError):
        L5.cung_gian(1, 4, "xuoi")


def test_gian_tren_ban():
    for k in MAU:
        x = ld(k)
        a, b = vt(x, "地乙").cung, vt(x, "天乙").cung
        assert bool(cau(x, "L5M-LK-03", "主–客")) == (min((b - a) % 9, (a - b) % 9) > 1)
        assert len(cau(x, "L5M-LK-04", "主–客")) == (a != b)


# ---------------------------------------------------------------- 結合 / 交冲 / 明暗 (G5, G6)
def test_ket_hop_giao_xung_theo_l3():
    for phep in ("鸣法", "括囊"):
        for k in MAU:
            x = ld(k, phep)
            a, b = vt(x, "地乙").cung, vt(x, "天乙").cung
            if a == b:
                continue
            qh = cach_cuc(trang_thai(lap_ban_minh_phap(*k, ThamSo(**PHEP[phep])).ban)).trang_thai.quan_he(a, b)
            hop = any(q.ten == "合" and q.lop in L5.LOP_MINH for q in qh)
            xung = any(q.ten == "冲" and q.lop in L5.LOP_MINH for q in qh)
            # lượt 5 H2: chỉ hợp → 結合; chỉ xung → 交冲; cả hai → câu lẫn L5M-QH-14 (trục thiên – thiên), không in hai câu đơn
            assert bool(cau(x, "L5M-QH-05", "主–客")) == (hop and not xung), k
            assert bool(cau(x, "L5M-QH-06", "主–客")) == (xung and not hop), k
            lan = cau(x, "L5M-QH-14", "主–客")
            assert bool(lan) == (hop and xung), k
            if lan:
                tt_x = any(q.ten == "冲" and q.lop == "thien-thien" for q in qh)
                tt_h = any(q.ten == "合" and q.lop == "thien-thien" for q in qh)
                assert lan[0].cau.split(":")[1] == ("冲中带合" if tt_x else "合中夹冲" if tt_h else "冲合相兼"), k
            # lượt 5 H1: 協生 mà can minh có khắc → 生中帶尅 thay 互尅 / 協生
            hs = any(q.ten == "协生" for q in qh)
            kh = any(q.ten == "克" and q.lop in ("thien-thien", "dia-dia") for q in qh) or any(q.ten == "互克" for q in qh)
            assert bool(cau(x, "L5M-QH-13", "主–客")) == (hs and kh), k
            assert not (cau(x, "L5M-QH-01", "主–客") and cau(x, "L5M-QH-02", "主–客")), k
            # lượt 5 H6: 暗合 không in khi can minh xung (他駮)
            if xung:
                assert not cau(x, "L5M-QH-07", "主–客"), k


def test_lan_dem_du_nhanh():
    """Lượt 5: trên mẫu bàn, các nhãn mới đều có ra (câu không chết)."""
    thay = set()
    for phep in ("鸣法", "括囊"):
        for i, k in enumerate(MAU):
            x = ld(k, phep, nien_menh=LUC_THAP[(i * 17 + 3) % 60], thang=LUC_THAP[(i * 7 + 2) % 60], ngay=LUC_THAP[(i * 11 + 5) % 60])
            thay |= {c.cau for c in x.cau}
    for nhan in ("L5M-QH-14:冲中带合", "L5M-QH-14:合中夹冲", "L5M-QH-14:冲合相兼", "L5M-QH-13:生中带克", "L5M-QH-02:协生",
                 "L5M-QH-08:暗冲", "L5M-QH-08:暗冲未驳", "L5M-VS-01:月衰日旺", "L5M-UK-05:冲开合"):
        assert nhan in thay, nhan


def test_minh_am_khong_mau_thuan():
    """G6 (M5): 明成暗敗 và 明敗暗成 không cùng áp một cặp; 暗合 và 暗冲 không cùng áp một cặp."""
    co = set()
    for phep in ("鸣法", "括囊"):
        for i, k in enumerate(MAU):
            x = ld(k, phep, LUC_THAP[(i * 17 + 3) % 60], i % 9 + 1)
            for dt in {c.doi_tuong for c in x.cau if c.muc == "quan_he"}:
                ma = {c.ma for c in x.cau if c.doi_tuong == dt}
                assert not {"L5M-QH-09", "L5M-QH-10"} <= ma, (k, dt)
                assert not {"L5M-QH-07", "L5M-QH-08"} <= ma, (k, dt)
                co |= ma
    assert {"L5M-QH-09", "L5M-QH-10", "L5M-QH-07", "L5M-QH-08"} <= co



def test_minh_phia_thuan_mot_chieu():
    """G6 chặt: 明成暗敗 chỉ khi phía minh (can song song) không có 克 / 冲; 明敗暗成 chỉ khi không có 生 / 合; cả hai đều có
    trên cặp chủ – khách (xét cả can chéo thì 明成暗敗 chết trên cặp này)."""
    co = set()
    for phep in ("鸣法", "括囊"):
        for k in MAU:
            x = ld(k, phep)
            a, b = vt(x, "地乙").cung, vt(x, "天乙").cung
            if a == b:
                continue
            qh = cach_cuc(trang_thai(lap_ban_minh_phap(*k, ThamSo(**PHEP[phep])).ban)).trang_thai.quan_he(a, b)
            minh = {q.ten for q in qh if q.lop in ("thien-thien", "dia-dia")}
            if cau(x, "L5M-QH-09", "主–客"):
                assert not minh & {"克", "冲"} and minh & {"生", "合"}, k
                co.add("09")
            if cau(x, "L5M-QH-10", "主–客"):
                assert not minh & {"生", "合"} and minh & {"克", "冲"}, k
                co.add("10")
    assert co == {"09", "10"}


def test_cap_trung_cung_chi_in_luong_tao_dong_cung():
    """G1: cặp hai bên cùng cung chỉ có 「兩造同宮」; không câu so hai cung nào (sinh khắc, 間 / 關, ám, 虛一待用) chạy trên cặp đó."""
    gap = 0
    for i, k in enumerate(MAU):
        x = ld(k, nien_menh=LUC_THAP[(i * 17 + 3) % 60], dung=i % 9 + 1)
        for ten, a, b in (("主–客", vt(x, "地乙").cung, vt(x, "天乙").cung), ("命–用", vt(x, "年命").cung, vt(x, "用神").cung)):
            if a != b:
                continue
            gap += 1
            ma = {c.ma for c in x.cau if c.doi_tuong.startswith(ten)}
            assert ma == {"L5M-QH-04"} or (ten == "主–客" and ma <= {"L5M-QH-04", "L5M-CK-01", "L5M-CK-03", "L5M-CK-04",
                                                                      "L5M-CK-05", "L5M-CK-06"}), (k, ten, ma)
            assert not [c for c in x.cau if c.ma in ("L5M-CK-02", "L5M-CK-08", "L5M-CK-09") and c.doi_tuong.startswith(ten)]
    assert gap

# ---------------------------------------------------------------- 年命 với 四干 (MP-LD tr.pdf 8); năm Giáp V48 (G10)
def test_mp_da_045_nam_giap_theo_v48():
    """Năm Giáp lấy 戊 (V48 b, mặc định — anh Dũng chốt 07/12/2026; MP-LD tr.pdf 7, MP-TXL tr.pdf 18): khớp người giảng."""
    da = DAP_AN["MP-DA-045"]   # 「甲辰年看戊仪，周游艮宫，生助年命宫」
    kw = dict(nien_menh=BAN_VD["MP-TXL-51"]["nam_menh"], nam="甲辰", ngay="丁巳", thang="庚午")
    b = [c for c in cau(ld_vd("MP-TXL-51", **kw), "L5M-KD-02") if c.doi_tuong.startswith("年干")]
    assert [c.nhan for c in b] == ["生"] and f"({da['cung']}→" in b[0].doi_tuong and da["gia_tri"] in b[0].bang_chung
    assert "V48 b" in b[0].bang_chung
    # Ca cố ý sai: V48 a (nghi tuần thủ) → 甲辰 lấy 壬, lệch người giảng
    a = [c for c in cau(ld_vd("MP-TXL-51", v48="a", **kw), "L5M-KD-02") if c.doi_tuong.startswith("年干")]
    assert len(a) == 1 and "壬" in a[0].bang_chung and f"({da['cung']}→" not in a[0].doi_tuong


def test_nam_menh_thieu_thi_chua_xet():
    x = ld(MAU[0])
    assert {m for m, _ in x.chua_xet} >= {"L5M-KD-02", "L5M-KD-03", "L5M-LT-01", "L5M-QH-12", "L5M-UK-03",
                                          "L5M-VS-01", "L5M-VS-02", "L5M-VS-03"}
    assert not {c.ma for c in x.cau} & {"L5M-KD-02", "L5M-KD-03", "L5M-LT-01", "L5M-QH-12", "L5M-UK-03", "L5M-VS-01"}
    y = ld(MAU[0], nien_menh="甲子", thang="丙寅")
    assert not y.chua_xet and cau(y, "L5M-LT-01") and cau(y, "L5M-UK-03")


# ---------------------------------------------------------------- ứng kỳ (XY-T tr.pdf 83–92)
def test_ung_ky_gan_xa_theo_dinh_nghia():
    for k in MAU:
        x = ld(k, nien_menh="丙午", dung=3)
        tt = cach_cuc(trang_thai(lap_ban_minh_phap(*k, ThamSo(**PHEP["鸣法"])).ban, None, None, "丙午")).trang_thai
        for v in ("年命", "用神"):
            p = vt(x, v).cung
            assert [c.ky for c in cau(x, "L5M-UK-01", v) if c.nhan == "近"] == [(tt.ban[p].dia_can,)]
            assert [c.ky for c in cau(x, "L5M-UK-01", v) if c.nhan == "远"] == [tt.am[p]]


def test_mp_da_047_ung_gan_can_dia():
    da = DAP_AN["MP-DA-047"]   # 年命宫 地盘癸 → 癸酉 tháng
    x = ld_vd("MP-TXL-51", nien_menh=BAN_VD["MP-TXL-51"]["nam_menh"], nam="甲辰", ngay="丁巳", thang="庚午")
    assert [c.ky for c in cau(x, "L5M-UK-01", "年命") if c.nhan == "近"] == [(da["gia_tri"],)]


def test_mp_da_054_ung_gan_va_lech_chi():
    da = DAP_AN["MP-DA-054"]   # 「巽宫的地盘是壬仪，对应壬寅年」
    x = ld_vd("MP-TXL-82", dung=int(da["cung"]), thang="己巳")
    c = cau(x, "L5M-UK-01", "用神")
    assert [y.ky for y in c if y.nhan == "近"] == [(da["gia_tri"],)]
    # Lệch có tên (G7): chi 寅 người giảng lấy từ ám thiên 括囊 (MP-DA-050 丙寅); máy dùng ám MP-LD (戊辰)
    assert [y.ky for y in c if y.nhan == "远"] == [("戊辰",)] and DAP_AN["MP-DA-050"]["gia_tri"] == "丙寅"


def test_mp_da_048_khac_che_va_lech():
    """「年命戊仪周游兑宫，开门宫克制，且遁干相冲，暗干支相害」: năm mệnh 戊 ở 兑7; 明使 开 ở 离9 (ảnh: ô 离9 「开生庚子」; lượt L5a đọc nhầm
    坎1 — sửa ở L5b, QUYET_DINH D8). 「开门宫克制」 = hành cung 9 火 克 7 金, khớp G2."""
    da = DAP_AN["MP-DA-048"]
    v = BAN_VD["MP-TXL-55"]
    b = lap_ban_minh_phap(v["don"], int(v["cuc"]), v["gio"], ThamSo(**PHEP[v["phep"]]))
    k = next(p for p in range(1, 10) if b.ban[p].mon == "开")
    assert k == 9
    x = ld_vd("MP-TXL-55", nien_menh="戊子", dung=k)
    assert vt(x, "年命").cung == int(da["cung"]) == 7
    assert L5.qh_cung(k, 7) == "克"
    # Không phải lệch (QUYET_DINH L5b D8): 「相害」 = 丑午 (六害) — máy chưa cài 六害; 「遁干相冲」 — câu hỏi mở (can minh 7 戊/庚 với 9 庚/壬 không có
    # cặp xung, trừ khi 遁干 là 甲 ẩn dưới 戊: 甲庚冲)
    assert not cau(x, "L5M-QH-06", "命–用")
    assert {b.ban[7].thien_can, b.ban[7].dia_can} == {"戊", "庚"} and {b.ban[9].thien_can, b.ban[9].dia_can} == {"庚", "壬"}


def test_hu_nhat_dai_dung():
    """G8 (R10): ám chi hai cung là hai chi khác nhau của một tam hợp; ứng chi thứ ba."""
    gap = 0
    for i, k in enumerate(MAU):
        x = ld(k, nien_menh=LUC_THAP[(i * 17 + 3) % 60], dung=i % 9 + 1)
        tt = cach_cuc(trang_thai(lap_ban_minh_phap(*k, ThamSo(**PHEP["鸣法"])).ban, None, None,
                                 LUC_THAP[(i * 17 + 3) % 60])).trang_thai
        for c in cau(x, "L5M-UK-06"):
            a, b = map(int, c.doi_tuong.split("(")[1].rstrip(")").split("→"))
            chi = {y[1] for y in tt.am[a]} | {y[1] for y in tt.am[b]}
            assert c.ky[0] not in chi and c.ky[0] in c.bang_chung
            gap += 1
    assert gap



def test_quat_nang_dung_am_dia_quat_nang():
    """G7: bàn 括囊 dùng ám địa 括囊 (= ám MP-LD bỏ mục 癸); bàn 鸣法 dùng ám MP-LD."""
    co_quy = 0
    for k in MAU:
        bmp = lap_ban_minh_phap(*k, ThamSo(**PHEP["括囊"]))
        tt = trang_thai(bmp.ban)
        x = ld(k, "括囊", dung=9)
        for c in cau(x, "L5M-UK-01"):
            if c.nhan == "远":
                p = int(c.doi_tuong.split("cung ")[1])
                assert c.ky == (bmp.quat_nang.am_dia[p],), k
                co_quy += len(tt.am[p]) == 2   # cung có thêm 癸 ở lớp MP-LD
        y = ld(k, dung=9)
        p = vt(y, "用神").cung
        assert [c.ky for c in cau(y, "L5M-UK-01", "用神") if c.nhan == "远"] == [trang_thai(
            lap_ban_minh_phap(*k, ThamSo()).ban).am[p]]
    assert co_quy   # ca phủ: có bàn mà hai lớp khác nhau ở cung đang xét


def test_nam_giap_v48_khong_con_canh_bao_va_tach_gio():
    """G10 đã chốt (07/12/2026): bỏ cảnh báo năm Giáp; năm mệnh, trụ năm Giáp theo V48 (mặc định 戊); tháng / ngày / giờ Giáp
    vẫn theo V13 (a: nghi tuần thủ)."""
    gap = set()
    for k in MAU[:30]:
        x = ld(k, nien_menh="甲午", nam="甲辰", thang="甲戌", ngay="甲寅")
        assert not any("năm Giáp" in c or "甲午" in c for c in x.canh_bao)
        ts = ThamSo(**PHEP["鸣法"])
        ban = lap_ban_minh_phap(*k, ts).ban
        assert ban[trang_thai(ban, "甲寅", "甲戌", "甲午", ts).cung_ten["年命"]].thien_can == "戊"
        # 年干 甲辰 → 戊 (V48 b); 月干 甲戌 → nghi 己, 日干 甲寅 → nghi 癸 (V13 a). Câu KD-02 chỉ in khi sinh / khắc nên có thể vắng;
        # năm mệnh không Giáp để 年干 (戊) không cùng cung với 年命
        y = ld(k, nien_menh="丙午", nam="甲辰", thang="甲戌", ngay="甲寅")
        for ten, can in (("年干", "戊"), ("月干", "己"), ("日干", "癸")):
            for c in cau(y, "L5M-KD-02", ten):
                assert f"can thiên bàn {can} " in c.bang_chung, (k, ten, c.bang_chung)
                gap.add(ten)
    assert gap == {"年干", "月干", "日干"}


def test_hu_nhat_nhan_ban_hop_cung():
    gap = set()
    for i, k in enumerate(MAU):
        for c in cau(ld(k, nien_menh=LUC_THAP[(i * 17 + 3) % 60], dung=i % 9 + 1), "L5M-UK-06"):
            assert ("củng" in c.ghi_chu) == (c.ky[0] in "子午卯酉"), c
            gap.add(c.ky[0] in "子午卯酉")
    assert gap == {True, False}

# ---------------------------------------------------------------- chặn C2 / C6 / C7
def test_c6_dau_vao_khong_phai_l4_minh_phap():
    b = lap_ban_minh_phap("阳", 1, "甲子", ThamSo())
    tt = trang_thai(b.ban)
    for sai in (tt, b, b.ban, {"cung": 1}, None):
        with pytest.raises(ToHopCam) as e:
            L5.luan_doan(sai)
        assert e.value.ma == "C6", type(sai)


def test_c7_khong_nhan_cach_cuc_phai_khac():
    from kmdg.l2_chuyen_ban import lap_ban as lap_cb
    from kmdg.l2_phi_ban import lap_ban as lap_pb
    from kmdg.l4_cach_cuc import cach_cuc as cc_pb
    from kmdg.l4_duong_ban import cach_cuc as cc_db
    for x in (cc_pb(lap_pb("阳", 1, "甲子")), cc_db(lap_cb("阳", 1, "甲子"))):
        with pytest.raises(ToHopCam) as e:
            L5.luan_doan(x)
        assert e.value.ma == "C7", type(x).__name__
    x = ld(MAU[1])
    with pytest.raises(ToHopCam) as e:
        ghep_ket_luan([(HeLuanGiai.MINH_PHAP, x.cau[0].giai), (HeLuanGiai.PHI_BAN_CO, "câu Phi Bàn cổ")])
    assert e.value.ma == "C7"


def test_c2_minh_phap_tren_chuyen_ban_chan_truoc_l5(monkeypatch):
    import kmdg.minh_phap as MP

    def khong_duoc_goi(*a, **k):
        raise AssertionError("không được tính gì khi cấu hình cấm")
    for ten in ("tu_tru", "dinh_cuc", "lap_ban_minh_phap", "trang_thai", "cach_cuc", "luan_doan"):  # chặn trước khi tính gì
        monkeypatch.setattr(MP, ten, khong_duoc_goi)
    ch = CauHinh(CoChe.CHUYEN_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.MINH_PHAP)
    with pytest.raises(ToHopCam) as e:
        MP.lap_ban_tu_thoi_diem(datetime(2026, 11, 13, 9, 30, tzinfo=timezone(timedelta(hours=7))), ThamSo(), cau_hinh=ch)
    assert e.value.ma == "C2"


@pytest.mark.parametrize("kw", [dict(nam="甲"), dict(nam="1985"), dict(cung_dung=0), dict(cung_dung=10), dict(cung_dung=True),
                                dict(cung_dung="3"), dict(cung_dung=2.0), dict(ten_dung=5)])
def test_dau_vao_sai_bao_loi(kw):
    cc = cach_cuc(trang_thai(lap_ban_minh_phap("阳", 1, "甲子", ThamSo()).ban))
    with pytest.raises(ValueError):
        L5.luan_doan(cc, **kw)


def test_canh_bao_quat_nang_va_phat_doan():
    x = ld(MAU[2], "括囊")
    assert any("括囊" in c and "MP-LD" in c for c in x.canh_bao) and any("发端宫" in c for c in x.canh_bao)
    y = ld(MAU[2], dung=4)
    assert not y.canh_bao and y.cung_dung == 4


# ---------------------------------------------------------------- câu chết / luôn áp (đo bằng do_cau_chet --minh-phap)
@pytest.mark.slow
def test_do_cau_chet_minh_phap():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    import do_cau_chet as DC
    ap = DC.quet_minh_phap()
    biet = DC.da_biet()
    chet = sorted(k for k, n in ap.items() if n == 0)
    luon = sorted(k for k, n in ap.items() if n == DC.TONG_BAN)
    assert chet == sorted(biet["chet_mp"]) and luon == sorted(biet["luon_ap_mp"])


def test_do_cau_chet_minh_phap_mau():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    import do_cau_chet as DC
    ap = DC.quet_minh_phap(range(0, 1080, 13))
    assert set(ap) == {f"{m}:{n}" for m, ds in L5.CAU.items() for n in ds}
    assert all(ap[k] == 84 for k in DC.da_biet()["luon_ap_mp"])


# ---------------------------------------------------------------- lượt 5 (kiểm lại độc lập, 06/12/2026): sửa trực tiếp và H3, H5, H7
# Bảng viết lại độc lập với mã; lý do từng điều: bao-cao/kiem-toan-ai/2026-12-06-luot5-minh-phap/QUYET_DINH.md
XUNG_C = {"甲": "庚", "庚": "甲", "乙": "辛", "辛": "乙", "丙": "壬", "壬": "丙", "丁": "癸", "癸": "丁"}   # 戊 / 己 không có can xung
HOP_C = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙", "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
CHI12 = "子丑寅卯辰巳午未申酉戌亥"
MO_CUNG = {2: "未", 6: "戌", 8: "丑", 4: "辰"}   # chi mộ của bốn cung mộ (坤未, 乾戌, 艮丑, 巽辰)
LENH = {**dict.fromkeys("寅卯", "木"), **dict.fromkeys("巳午", "火"), **dict.fromkeys("申酉", "金"), **dict.fromkeys("亥子", "水"),
        **dict.fromkeys("辰戌丑未", "土")}
DOI = {frozenset(p) for p in ((1, 9), (3, 7), (4, 6), (2, 8))}   # đối cung Lạc Thư


def xung_chi(c):
    return CHI12[(CHI12.index(c) + 6) % 12]


def bac_ngay(h, chi):
    """旺相休囚死 của hành h theo chi ngày: đương lệnh 旺, lệnh sinh 相, sinh lệnh 休, khắc lệnh 囚, lệnh khắc 死."""
    l = LENH[chi]
    return "旺" if h == l else "相" if SINH[l] == h else "休" if SINH[h] == l else "囚" if KHAC[h] == l else "死"


def mau5(i):
    return dict(nien_menh=LUC_THAP[(i * 17 + 3) % 60], dung=i % 9 + 1, thang=LUC_THAP[(i * 7 + 2) % 60], ngay=LUC_THAP[(i * 11 + 5) % 60])


def tt_ld(k, i, phep="鸣法"):
    kw = mau5(i)
    ts = ThamSo(**PHEP[phep])
    return trang_thai(lap_ban_minh_phap(*k, ts).ban, kw["ngay"], kw["thang"], kw["nien_menh"], ts), ld(k, phep, **kw), kw


def test_luot5_uk02_mo_ung_xung_chi_mo_va_can_xung():
    """「丙墓乾，應辰日壬日」 (XY-T tr.pdf 91): nhập mộ ứng ngày xung chi mộ và ngày can xung chính can nhập mộ."""
    vi_du = 0
    for i, k in enumerate(MAU):
        tt, x, _ = tt_ld(k, i)
        for v in ("年命", "用神"):
            p = vt(x, v).cung
            mong = []
            for s in tt[p]:
                if s.ten == "入墓":
                    loai, _, c = s.doi_tuong.partition(":")
                    mong.append((xung_chi(MO_CUNG[p]),) + ((XUNG_C[c],) if loai in ("can", "dia_can") and c in XUNG_C else ()))
            assert sorted(c.ky for c in cau(x, "L5M-UK-02", v) if c.nhan == "墓") == sorted(mong), (k, v)
            vi_du += (p == 6 and ("辰", "壬") in mong)
    assert vi_du   # có ca đúng ví dụ sách: 丙 nhập mộ 乾 → 辰日, 壬日


def test_luot5_vs01_thang_va_ngay():
    """H3: 「旺相月日之地」 — tháng và ngày cùng vượng / tháng vượng ngày suy → 旺相; tháng suy ngày vượng → 月衰日旺;
    cùng suy hoặc 月破 → 休囚."""
    gap = set()
    for i, k in enumerate(MAU):
        tt, x, kw = tt_ld(k, i)
        for v in ("年命", "用神"):
            p = vt(x, v).cung
            bt = next((s.ten for s in tt[p] if s.doi_tuong == "cung" and s.quy_tac == "L3M-VS-02" and s.ghi_chu == "theo tháng"), None)
            bn = bac_ngay(HANH_CUNG[p], kw["ngay"][1])
            pha = any(s.ten == "月破" for s in tt[p])
            mong = [] if bt is None else ["休囚"] if pha or (bt not in "旺相" and bn not in "旺相") else \
                ["旺相"] if bt in "旺相" else ["月衰日旺"]
            ds = cau(x, "L5M-VS-01", v)
            assert [c.nhan for c in ds] == mong, (k, v, bt, bn, pha)
            if mong == ["旺相"]:
                assert ("H3" in ds[0].ghi_chu) == (bn not in "旺相"), (k, v)
            gap.add((mong[0] if mong else None, bn in "旺相"))
    assert {("旺相", True), ("旺相", False), ("月衰日旺", True), ("休囚", False)} <= gap


def test_luot5_uk05_xung_mo_hop_tru():
    """H5: 「冲喜合住，合喜冲」 — thiên xung địa (冲開) ứng ngày hợp can thiên; thiên hợp địa khi cung động (合住) ứng ngày xung."""
    so = 0
    for i, k in enumerate(MAU):
        tt, x, _ = tt_ld(k, i)
        for v in ("年命", "用神"):
            p = vt(x, v).cung
            t, d = tt.ban[p].thien_can, tt.ban[p].dia_can
            dong = any(s.ten == "旺动" and s.doi_tuong == f"can:{t}" for s in tt[p])
            assert [c.ky for c in cau(x, "L5M-UK-05", v) if c.nhan == "冲开合"] == ([(HOP_C[t],)] if XUNG_C.get(t) == d else []), (k, v)
            assert [c.ky for c in cau(x, "L5M-UK-05", v) if c.nhan == "合住冲"] == \
                ([(XUNG_C[t],)] if dong and HOP_C.get(t) == d and t in XUNG_C else []), (k, v)
            so += XUNG_C.get(t) == d
    assert so


def test_luot5_qh12_xung_theo_tang():
    """H7: 「用宮與命宮及干支相沖」 — xét đối cung, can minh, chi của can minh, ám; mỗi tầng ghi trong bằng chứng."""
    gap = set()
    for i, k in enumerate(MAU):
        tt, x, _ = tt_ld(k, i)
        a, b = vt(x, "年命").cung, vt(x, "用神").cung
        if a == b:
            continue
        bc = " | ".join(c.bang_chung for c in cau(x, "L5M-QH-12") if c.nhan == "相冲")
        doi = frozenset((a, b)) in DOI
        cm = any(XUNG_C.get(m) == n for m in (tt.ban[a].thien_can, tt.ban[a].dia_can) for n in (tt.ban[b].thien_can, tt.ban[b].dia_can))
        assert ("đối cung" in bc) == doi, (k, a, b)
        assert ("can minh:" in bc) == cm, (k, a, b)
        gap |= {("doi", doi), ("can", cm)}
    assert gap == {("doi", True), ("doi", False), ("can", True), ("can", False)}


def test_luot5_sinh_khac_moi_cap_cung():
    """H1 trên mọi cặp cung (không chỉ 主 – 客): 協生 / 互克 gồm 天地並 (song song cùng chiều, XY-T tr.pdf 67–68); 協生 kèm khắc
    song song hoặc 互克 → 生中帶尅 thay hai câu đơn (tr.pdf 73–74). Đáp án tính lại từ quan hệ can minh từng lớp."""
    import itertools
    gap = set()
    for k in MAU[::3]:
        ts = ThamSo(**PHEP["鸣法"])
        tt = trang_thai(lap_ban_minh_phap(*k, ts).ban, None, None, None, ts)
        for a, b in itertools.combinations(range(1, 10), 2):
            minh = [q for q in tt.quan_he(a, b) if q.lop in ("thien-thien", "dia-dia", "thien-dia", "dia-thien")]

            def co(sk, u, lop=None):
                return any(q.ten == sk and q.tu == u and (lop is None or q.lop == lop) for q in minh)

            hs, hk = ((co(sk, a) and co(sk, b)) or any(co(sk, u, "thien-thien") and co(sk, u, "dia-dia") for u in (a, b))
                      for sk in ("生", "克"))
            ss = any(q.ten == "克" and q.lop in ("thien-thien", "dia-dia") for q in minh)
            ma = {c.ma for c in L5._quan_he(tt, a, b, "cặp", False)}
            q13 = hs and (ss or hk)
            assert ("L5M-QH-13" in ma) == q13, (k, a, b)
            assert ("L5M-QH-01" in ma) == (hk and not q13) and ("L5M-QH-02" in ma) == (hs and not q13), (k, a, b)
            gap.add((hs, hk, ss) if q13 else ("don", hs, hk))
    assert {(True, True, False), (True, False, True), ("don", True, False), ("don", False, True)} <= gap

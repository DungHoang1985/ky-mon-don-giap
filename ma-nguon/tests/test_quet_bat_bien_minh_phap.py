# -*- coding: utf-8 -*-
"""Test của cong_cu/quet_bat_bien_minh_phap.py. Mỗi phép kiểm có ít nhất một ca cố ý sai để chứng minh nó biết trượt (bàn bị sửa,
dòng quy tắc bịa, câu bịa, danh sách đã biết thiếu, chặn tổ hợp cấm bị gỡ)."""
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cong_cu import quet_bat_bien_minh_phap as Q  # noqa: E402
from kmdg.bien_the import ThamSo  # noqa: E402
from kmdg.l3_minh_phap import trang_thai  # noqa: E402
from kmdg.l4_minh_phap import cach_cuc  # noqa: E402
from kmdg.l5_minh_phap import luan_doan  # noqa: E402

# Năm bàn đủ các góc: 阳 giờ thường, 阴 giờ thường, giờ Giáp 阴 (nghi tuần thủ), cục 5, tuần cuối
BAN_MAU = (("阳", 3, "乙丑"), ("阴", 1, "甲子"), ("阴", 5, "庚午"), ("阳", 5, "己亥"), ("阴", 9, "癸巳"))
MENH, NGAY, THANG = "己卯", "甲子", "丙寅"


def _lap(khoa, phep="鸣法"):
    bmp = Q.dung_ban(*khoa, phep)
    ts = bmp.ban.tham_so
    return bmp, trang_thai(bmp.ban, NGAY, THANG, MENH, ts)


def _doi_o(ban, p, **kw):
    o = dict(ban.o)
    o[p] = replace(o[p], **kw)
    return replace(ban, o=o)


def _doi_hai(ban, p1, p2, truong):
    o = dict(ban.o)
    a, b = getattr(o[p1], truong), getattr(o[p2], truong)
    o[p1], o[p2] = replace(o[p1], **{truong: b}), replace(o[p2], **{truong: a})
    return replace(ban, o=o)


# ---------------------------------------------------------------- nhóm 1
@pytest.mark.parametrize("phep", ["鸣法", "括囊"])
@pytest.mark.parametrize("khoa", BAN_MAU)
def test_ban_dung_qua_moi_kiem(khoa, phep):
    bmp, tt = _lap(khoa, phep)
    ts = bmp.ban.tham_so
    assert Q.kiem_hoan_vi(bmp.ban) == []
    assert Q.kiem_bay(bmp.ban, khoa, phep, ts.V13) == []
    assert Q.kiem_tam_at(tt, bmp.ban, khoa, MENH, ts.V13) == []
    assert Q.kiem_am(tt, khoa, bmp) == []
    assert Q.kiem_khong(tt, khoa, MENH) == []


def test_hoan_vi_trượt_khi_hai_mon_cung_cung():
    bmp, _ = _lap(("阳", 3, "乙丑"))
    sai = _doi_o(bmp.ban, 2, mon=bmp.ban[1].mon)          # cung 1 và 2 cùng môn
    assert any("mon" in x for x in Q.kiem_hoan_vi(sai))
    sai = _doi_o(bmp.ban, 2, thien_can=bmp.ban[1].thien_can)
    assert any("thien_can" in x for x in Q.kiem_hoan_vi(sai))
    sai = _doi_o(bmp.ban, 2, thien_sao=bmp.ban[1].thien_sao)
    assert any("thien_sao" in x for x in Q.kiem_hoan_vi(sai))
    sai = _doi_o(bmp.ban, 2, thien_than=bmp.ban[1].thien_than)
    assert any("thien_than" in x for x in Q.kiem_hoan_vi(sai))
    sai = _doi_o(bmp.ban, 2, truc_su=True)                # hai Trực Sử
    assert any("truc_su" in x for x in Q.kiem_hoan_vi(sai))
    sai = _doi_o(bmp.ban, 4, truc_su=False)               # không còn Trực Sử
    assert any("truc_su" in x for x in Q.kiem_hoan_vi(sai))


def test_bay_trượt_khi_doi_cho_sao_mon_can_than():
    khoa = ("阴", 5, "庚午")
    for phep in ("鸣法", "括囊"):
        bmp, _ = _lap(khoa, phep)
        for truong in ("thien_sao", "mon", "thien_can", "thien_than", "dia_can", "dia_than"):
            sai = _doi_hai(bmp.ban, 1, 2, truong)
            assert Q.kiem_bay(sai, khoa, phep), (phep, truong)


def test_bay_phan_biet_hai_phep_o_am_dun():
    """Bàn 阴 độn của 括囊 (sao, môn nghịch) bị coi là sai nếu đem kiểm theo 鸣法 (thuận), và ngược lại."""
    khoa = ("阴", 5, "庚午")
    b_quat, _ = _lap(khoa, "括囊")
    b_minh, _ = _lap(khoa, "鸣法")
    assert Q.kiem_bay(b_quat.ban, khoa, "鸣法")
    assert Q.kiem_bay(b_minh.ban, khoa, "括囊")
    # 阳 độn thì hai phép trùng nhau
    khoa = ("阳", 3, "乙丑")
    assert Q.kiem_bay(Q.dung_ban(*khoa, "括囊").ban, khoa, "鸣法") == []


def test_tam_at_trượt_khi_cung_ten_hoac_o_bi_sua():
    khoa = ("阳", 3, "乙丑")
    bmp, tt = _lap(khoa)
    ts = bmp.ban.tham_so
    for ten in Q.CAC_VAI:
        ct = dict(tt.cung_ten)
        ct[ten] = ct[ten] % 9 + 1
        assert Q.kiem_tam_at(replace(tt, cung_ten=ct), bmp.ban, khoa, MENH, ts.V13), ten
    # cung_ten có 年命 khi không nhập năm mệnh
    assert Q.kiem_tam_at(tt, bmp.ban, khoa, None, ts.V13)
    # bàn bị sửa: mất cung thiên 符 (hai cung cùng thần) → tìm ngược không còn đúng một cung
    sai = _doi_o(bmp.ban, 1, thien_than="符")
    assert any("天乙" in x for x in Q.kiem_tam_at(tt, sai, khoa, MENH, ts.V13))
    # 太乙 mang sai môn
    p = tt.cung_ten["太乙"]
    sai = _doi_o(bmp.ban, p, mon="惊" if bmp.ban[p].mon != "惊" else "休")
    assert any("太乙" in x for x in Q.kiem_tam_at(tt, sai, khoa, MENH, ts.V13))


def test_am_trượt_khi_am_can_hoac_lop_quat_nang_sai():
    khoa = ("阴", 5, "庚午")
    bmp, tt = _lap(khoa, "括囊")
    am = dict(tt.am)
    am[1], am[2] = am[2], am[1]
    assert Q.kiem_am(replace(tt, am=am), khoa, bmp)
    q = bmp.quat_nang
    for truong in ("am_dia", "am_thien", "am_nhan", "am_su"):
        d = dict(getattr(q, truong))
        k = sorted(d)
        d[k[0]], d[k[1]] = d[k[1]], d[k[0]]
        sai = replace(bmp, quat_nang=replace(q, **{truong: d}))
        assert Q.kiem_am(tt, khoa, sai), truong
    sai = replace(bmp, quat_nang=replace(q, am_truc_su="惊" if q.am_truc_su != "惊" else "休"))
    assert Q.kiem_am(tt, khoa, sai)
    assert Q.kiem_am(tt, khoa, replace(bmp, quat_nang=None))        # 括囊 mà thiếu lớp ám


def test_khong_trượt_khi_sai_chi_khong_hoac_trang_thai():
    khoa = ("阳", 3, "乙丑")
    bmp, tt = _lap(khoa)
    assert Q.kiem_khong(replace(tt, khong_gio="子丑"), khoa, MENH)
    assert Q.kiem_khong(replace(tt, can_khong="戊"), khoa, MENH)
    # thêm một trạng thái không bịa vào cung 地乙 (cung 3 không rơi vào tuần không)
    mau = next(iter(tt.tat_ca()))
    bia = replace(mau, ten="主空", doi_tuong="cung:3")
    assert Q.kiem_khong(replace(tt, toan_ban=tt.toan_ban + (bia,)), khoa, MENH)


def test_khong_thieu_trang_thai_khi_cung_roi_vao_khong():
    """Giờ 己亥 (tuần Giáp Ngọ: không 辰巳 → cung 4) trên bàn có 三乙 ở cung 4: bỏ trạng thái ra thì phải trượt."""
    for khoa in [k for k in Q.TAT_CA_BAN if k[2] == "己亥"]:
        bmp, tt = _lap(khoa)
        if tt.toan_ban:
            assert Q.kiem_khong(replace(tt, toan_ban=()), khoa, MENH)
            return
    pytest.fail("không tìm được bàn có 三乙 rơi vào tuần không")


def test_vi_tri_khung_trượt_khi_cung_vai_sai():
    khoa = ("阳", 3, "乙丑")
    bmp, tt = _lap(khoa)
    ld = luan_doan(cach_cuc(tt), "甲子", 7, "x")
    assert Q.kiem_vi_tri_khung(ld, tt) == []
    vt = tuple(replace(v, cung=v.cung % 9 + 1) if v.vai == "天乙" else v for v in ld.vi_tri)
    assert Q.kiem_vi_tri_khung(replace(ld, vi_tri=vt), tt)
    vt = tuple(v for v in ld.vi_tri if v.vai != "时干")
    assert Q.kiem_vi_tri_khung(replace(ld, vi_tri=vt), tt)
    vt = tuple(replace(v, cung=v.cung % 9 + 1) if v.vai == "用神" else v for v in ld.vi_tri)
    assert Q.kiem_vi_tri_khung(replace(ld, vi_tri=vt), tt)


def test_dinh_nghia_nghi_va_tuan_khong():
    assert [Q.nghi_cua(g) for g in ("甲子", "甲戌", "甲申", "甲午", "甲辰", "甲寅")] == list("戊己庚辛壬癸")
    assert Q.khong_chi("甲子") == "戌亥" and Q.khong_chi("癸巳") == "午未"
    assert Q.can_thien_chuan("甲戌", "a") == "己" and Q.can_thien_chuan("甲戌", "b") == "戊" and Q.can_thien_chuan("丙子", "a") == "丙"
    assert Q.buoc(9, 1) == 1 and Q.buoc(1, -1) == 9


# ---------------------------------------------------------------- nhóm 3
def _dong(**kw):
    d = {"ma": "L3M-ZZ-01", "sach": "MP-LD", "vi_tri": "tr.pdf 7", "khoa_tra": "时干乃是主宰神"}
    d.update(kw)
    return d


@pytest.fixture(scope="module")
def trang_ld():
    return {"MP-LD": Q.nap_trang_md("MP-LD")}


@pytest.mark.slow
def test_bang_dung_va_cac_ca_sai(trang_ld):
    assert Q.kiem_bang([_dong()], trang_ld) == []
    assert Q.kiem_bang([_dong(vi_tri="tr.pdf 6–7")], trang_ld) == []                  # khoảng trang
    assert Q.kiem_bang([_dong(khoa_tra="Kỳ Môn không có chữ này 虚构的钥匙句子")], trang_ld)   # khóa bịa
    assert Q.kiem_bang([_dong(vi_tri="tr.pdf 30")], trang_ld)                           # khóa có ở tr.7 nhưng ghi nhầm trang
    assert Q.kiem_bang([_dong(vi_tri="tr.pdf 8")], trang_ld)                            # trang kế bên (không cho ±1)
    assert Q.kiem_bang([_dong(sach="TKCM")], trang_ld)                                  # sách không thuộc Minh Pháp
    assert Q.kiem_bang([_dong(vi_tri="trang 7")], trang_ld)                             # vi_tri sai dạng
    assert Q.kiem_bang([_dong(vi_tri="tr.pdf 9–7")], trang_ld)                          # khoảng ngược
    assert Q.kiem_bang([_dong(khoa_tra="")], trang_ld)                                  # khóa rỗng
    assert Q.kiem_bang([_dong(), _dong()], trang_ld)                                    # mã trùng
    assert Q.kiem_bang([_dong(vi_tri="tr.pdf 9999")], trang_ld)                         # trang không có trong bản chữ


@pytest.mark.slow
def test_bang_khop_mo_ocr_khong_bao_loi(trang_ld):
    mo = []
    # đổi một chữ của khóa (OCR) vẫn trên ngưỡng → ghi khớp mờ, không báo lỗi
    assert Q.kiem_bang([_dong(khoa_tra="时干乃是主宰伸")], trang_ld, ghi_mo=mo) == []
    assert mo and mo[0][0] == "L3M-ZZ-01"


def test_ty_le_khoa():
    assert Q.ty_le_khoa("甲乙", "丙甲乙丁") == 1.0
    assert Q.ty_le_khoa("甲乙丙丁", "甲X乙") < 0.85
    assert Q.ty_le_khoa("", "甲乙") == 0.0


@pytest.mark.slow
def test_bang_that_dat():
    for tep, tien in (("quy_tac_L3.csv", "L3M-"), ("quy_tac_L4.csv", "L4M-"), ("quy_tac_L5.csv", "L5M-")):
        dong = Q.nap_bang(Q.QUY_TAC / tep, tien)
        assert dong
        trang = {s: Q.nap_trang_md(s) for s in {r["sach"] for r in dong}}
        assert Q.kiem_bang(dong, trang) == [], tep


# ---------------------------------------------------------------- nhóm 4
def test_ma_cau_trượt_khi_ma_khong_co_trong_bang():
    bang = {"L5M-KD-01", "L5M-CK-01"}
    assert Q.kiem_ma_cau(["L5M-KD-01:liệt kê", "L5M-CK-01:định vai"], bang) == []
    thieu = Q.kiem_ma_cau(["L5M-KD-01:liệt kê", "L5M-XX-99:bịa"], bang)
    assert thieu == [("L5M-XX-99:bịa", "L5M-XX-99")]
    assert Q.ma_cua_khoa("L5M-KD-07:中:cả hai") == "L5M-KD-07"      # nhãn có dấu hai chấm


def test_khai_trong_ma_co_ca_khung_va_muc():
    khai = Q.khai_trong_ma()
    assert any(k.startswith("L5M-KD-") for k in khai)
    assert any(k.startswith("L5M-DT-") for k in khai)
    assert any(k.startswith("L5M-ZS-") for k in khai)


# ---------------------------------------------------------------- nhóm 5
def test_phan_loai_cau_chet_luon_ap():
    dem = {"A:x": 0, "B:x": 0, "C:x": 10, "D:x": 10, "E:x": 5, "F:x": 10}
    da_biet = {"chet": {"A:x", "Z:x"}, "luon": {"D:x", "Y:x"}}
    pl = Q.phan_loai_cau(dem, 10, da_biet)
    assert pl["chet_la"] == ["B:x"]                 # chết mà danh sách không biết → lỗi
    assert pl["luon_la"] == ["C:x", "F:x"]          # luôn áp mà danh sách không biết → lỗi
    assert pl["chet_cu"] == [] and pl["luon_cu"] == []   # Z, Y không có trong dem nên không tính là cũ
    # danh sách biết một câu không còn chết → chỉ ghi chú
    pl = Q.phan_loai_cau({"A:x": 3, "C:x": 10}, 10, {"chet": {"A:x"}, "luon": {"C:x"}})
    assert pl["chet_la"] == [] and pl["luon_la"] == [] and pl["chet_cu"] == ["A:x"]


def test_da_biet_nap_duoc():
    db = Q.nap_da_biet()
    assert any(k.startswith("L5M-") for k in db["chet"] | db["luon"])


@pytest.mark.slow
def test_quet_ban_nho_va_dem_cau():
    """Quét 3 bàn: bàn đúng không lỗi, đếm câu có số 1…3, mã trong CAU."""
    ghi, dem, ma_in = Q.Ghi(), Counter(), {}
    so = Q.quet_ban([0, 500, 1079], ghi, dem, ma_in)
    assert so == 6
    assert not ghi.ban, dict(ghi.vi_du)
    assert dem and max(dem.values()) <= 3
    day_du, la = Q.kiem_dem_tat_ca_cau(dem, ma_in, 3)
    assert la == []
    assert set(day_du) == Q.khai_trong_ma()


# ---------------------------------------------------------------- nhóm 6
@pytest.mark.slow
def test_chan_to_hop_dung():
    assert Q.kiem_chan_to_hop() == []


@pytest.mark.slow
def test_chan_to_hop_trượt_khi_go_chan_c6(monkeypatch):
    from kmdg import l3_minh_phap, to_hop
    monkeypatch.delitem(to_hop.CO_CHE_CUA_HE, to_hop.HeLuanGiai.DUONG_BAN)    # gỡ chặn ở kiem_to_hop
    monkeypatch.setattr(l3_minh_phap, "_kiem_cau_hinh", lambda *a, **k: None)  # gỡ chặn thứ hai ở L3 (hai lớp phòng thủ)
    loi = Q.kiem_chan_to_hop()
    assert any("C6" in x and "KHÔNG bị chặn" in x for x in loi), loi


@pytest.mark.slow
def test_chan_to_hop_trượt_khi_go_chan_c2(monkeypatch):
    from kmdg import to_hop
    gia = {to_hop.HeLuanGiai.MINH_PHAP: to_hop.CoChe.CHUYEN_BAN}   # đảo quy tắc: Minh Pháp "viết cho" Chuyển Bàn
    monkeypatch.setattr(to_hop, "CO_CHE_CUA_HE", gia)
    monkeypatch.setattr(to_hop, "kiem_to_hop", lambda ch: None)     # gỡ hẳn mọi chặn của kiem_to_hop
    loi = Q.kiem_chan_to_hop()
    assert any("C2" in x or "C5" in x or "C1" in x for x in loi)


def test_ghi_gom_loi_theo_nhom():
    g = Q.Ghi()
    g.them("n", "a", "loi 1")
    g.them("n", "b", "loi 2")
    g.them("n", "a", "loi 3")
    assert g.ban["n"] == {"a", "b"} and g.vi_du["n"] == "a: loi 1"


def test_tap_ban_du_1080_va_hai_phep():
    assert len(Q.TAT_CA_BAN) == 1080
    assert len({(d, c) for d, c, _ in Q.TAT_CA_BAN}) == 18
    assert len({g for _, _, g in Q.TAT_CA_BAN}) == 60
    assert set(Q.PHEP) == {"鸣法", "括囊"}
    assert ThamSo(**Q.PHEP["括囊"]).V19 == "b"

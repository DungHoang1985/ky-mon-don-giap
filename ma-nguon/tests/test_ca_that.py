# -*- coding: utf-8 -*-
"""Phần E — E-f (ke-hoach/KE_HOACH_CA_THAT_VA_NOI_THANG.md mục E4): tệp ca có kết cục thật `du-lieu-kiem-thu/ca_ket_cuc_that.csv`.

Cột hợp lệ, mã ca không trùng, mục mỗi hệ có trong danh mục, tứ trụ và cục máy lập lại từ `gio_iso` khớp sách, ngày suy từ tứ trụ
khóa đủ bảy ca, lọc ca `mo`; phép so kết cục (dùng chung với bao-cao/luot-e/do_ca_that.py) kiểm từng cặp và khi đảo kết cục. Mỗi
phép kiểm có ca cố ý sai phải trượt. Sửa theo Codex vòng 1 (17/12/2026).
"""
import copy
import re
from datetime import datetime, timedelta, timezone

import pytest

from cong_cu import ca_that as C

DS = C.doc()
BK = timezone(timedelta(hours=8))


@pytest.fixture(scope="module")
def danh_muc():
    from kmdg import l5_duong_ban_dung_than as DB
    from kmdg import l5_minh_phap_dung_than as MP
    from kmdg.l5_dung_than import MUC
    return set(MUC), set(DB.MUC), set(MP.MUC)


# ---------------------------------------------------------------- cột, giá trị, mục

def test_moi_dong_hop_le(danh_muc):
    loi = [(r["ma"], e) for r in DS for e in C.loi_dong(r, *danh_muc)]
    assert DS and not loi, loi


@pytest.mark.parametrize("cot, gia_tri, cum", [
    ("ket_cuc", "tot_lam", "ket_cuc lạ"), ("chac", "chac_chan", "chac lạ"),
    ("can_chi_gio_sach", "丁丑年甲辰月丁亥日", "tứ trụ sách"), ("gio_iso", "1997/04/15 10h", "gio_iso sai dạng"),
    ("muc_PB", "DT-KHONG-CO", "muc_PB"), ("muc_DB", "DB-KHONG-CO", "muc_DB"), ("muc_MP", "MP-KHONG-CO", "muc_MP")])
def test_dong_sai_bi_bat(danh_muc, cot, gia_tri, cum):
    """Ca cố ý sai: đổi một ô thành giá trị sai → loi_dong phải báo."""
    r = dict(DS[1], **{cot: gia_tri})
    assert any(cum in e for e in C.loi_dong(r, *danh_muc)), (cot, gia_tri)


def test_thieu_cot_bi_bat(danh_muc):
    r = {k: v for k, v in DS[1].items() if k != "muc_DB"}
    assert any("thiếu cột" in e for e in C.loi_dong(r, *danh_muc))


def test_ma_ca_khong_trung():
    ma = [r["ma"] for r in DS]
    assert len(ma) == len(set(ma))


def test_ma_ca_trung_bi_bat():
    """Ca cố ý sai: nhân đôi một dòng → phép kiểm trùng phải bắt."""
    ma = [r["ma"] for r in DS + [DS[0]]]
    assert len(ma) != len(set(ma))


# ---------------------------------------------------------------- tứ trụ, cục lập lại khớp sách

def _co_gio():
    return [r for r in DS if C.thoi_diem(r) and 1901 <= C.thoi_diem(r).year <= 2050]


def test_so_ca_co_gio():
    """27 ca, chỉ TKCM-001 (năm 208, ngoài lịch máy) không có gio_iso."""
    assert len(_co_gio()) == 26 and [r["ma"] for r in DS if not r["gio_iso"]] == ["TKCM-001"]


@pytest.mark.parametrize("r", _co_gio(), ids=lambda r: r["ma"])
def test_tu_tru_lap_lai_khop_sach(r):
    assert C.tru_may(C.thoi_diem(r)) == C.tru_sach(r)


@pytest.mark.parametrize("r", [r for r in _co_gio() if r["sach"] in ("TKCM", "KNCM")], ids=lambda r: r["ma"])
def test_cuc_duong_ban_lap_lai_khop_sach(r):
    """Sách TKCM / KNCM in bàn chuyển bàn: độn và số cục máy (Dương Bàn) = cục sách."""
    assert C.cuc_sach(r) is not None, r["cuc_sach"]
    assert C.cuc_may_db(C.thoi_diem(r)) == C.cuc_sach(r)


@pytest.mark.parametrize("cuc_sai", ["阴1局（甲辰旬）", "阳9局（甲辰旬）"])
def test_cuc_ca_co_y_sai(cuc_sai):
    """Ca cố ý sai (Codex vòng 1 điểm 1): TKCM-033 đảo độn hoặc đổi số cục → lệch máy."""
    r = dict(next(x for x in DS if x["ma"] == "TKCM-033"), cuc_sach=cuc_sai)
    assert C.cuc_may_db(C.thoi_diem(r)) != C.cuc_sach(r)


def test_doc_cuc_sach():
    assert C.cuc_sach({"cuc_sach": "阳遁一局（冬至上元）"}) == ("阳", 1)
    assert C.cuc_sach({"cuc_sach": "阴遁7局"}) == ("阴", 7) and C.cuc_sach({"cuc_sach": "阳1局（甲辰旬）"}) == ("阳", 1)
    assert C.cuc_sach({"cuc_sach": ""}) is None


def test_tu_tru_ca_co_y_sai():
    """Ca cố ý sai: ngày sách in nhầm của TKCM-033 (7/4/1997) → tứ trụ máy lệch tứ trụ sách."""
    r = dict(next(x for x in DS if x["ma"] == "TKCM-033"), gio_iso="1997-04-07 10:00")
    assert C.tru_may(C.thoi_diem(r)) != C.tru_sach(r)


# ---------------------------------------------------------------- ngày suy từ tứ trụ

# Bảy ca sửa / suy ngày 17/12/2026: gio_iso trong CSV phải đúng là mốc duy nhất suy từ tứ trụ sách (giữa giờ địa chi)
BAY_CA = {"TKCM-007": "1996-05-23 20:00", "TKCM-019": "1997-03-25 18:00", "TKCM-024": "1996-07-04 20:00",
          "TKCM-027": "1996-02-09 18:00", "TKCM-033": "1997-04-15 10:00", "TKCM-034": "1996-10-27 16:00",
          "TKCM-038": "1996-05-09 22:00"}


@pytest.mark.parametrize("ma", sorted(BAY_CA))
def test_bay_ca_khoa_ngay(ma):
    r = next(x for x in DS if x["ma"] == ma)
    assert r["gio_iso"] == BAY_CA[ma]
    assert C.suy_ngay(C.tru_sach(r)) == [C.thoi_diem(r)]


def test_bay_ca_ca_co_y_sai():
    """Ca cố ý sai: xóa gio_iso của TKCM-007 hoặc ghi sai dạng → dòng rơi khỏi tập có giờ, phép khóa bảy ca phải bắt."""
    r = dict(next(x for x in DS if x["ma"] == "TKCM-007"), gio_iso="")
    assert r["gio_iso"] != BAY_CA["TKCM-007"]
    r2 = dict(r, gio_iso="23/05/1996 20:00")
    assert C.thoi_diem(r2) is None


def test_khong_doan_khi_ngoai_lich_hoac_thieu():
    assert C.suy_ngay("戊子甲子乙丑丁丑", quanh=208) == []    # TKCM-001 năm 208: ngoài lịch máy
    assert C.suy_ngay("丙子癸巳庚申") == []                    # thiếu trụ giờ


def test_nhieu_ung_vien_thi_khong_doan(monkeypatch):
    """Ca cố ý sai: tứ trụ máy giả luôn bằng tứ trụ tìm → nhiều mốc → ngay_duy_nhat không chọn."""
    monkeypatch.setattr(C, "tru_may", lambda t: "丙子癸巳庚申丙戌")
    assert len(C.suy_ngay("丙子癸巳庚申丙戌")) > 1
    assert C.ngay_duy_nhat("丙子癸巳庚申丙戌") is None


def test_sat_bien_lich_1901():
    """Codex vòng 1 điểm 3: năm 1901 quét từ 01/01 giờ Bắc Kinh (trước 01/01/1901 UTC) không được báo lỗi; 辛丑年辛卯月 ngày
    壬辰 giờ 庚子 khớp đúng một mốc."""
    ds = C.suy_ngay("辛丑辛卯壬辰庚子", 1901)
    assert len(ds) == 1 and ds[0].year == 1901 and C.tru_may(ds[0]) == "辛丑辛卯壬辰庚子"


def test_gio_ty_doi_ngay_luc_23h():
    """Ranh giới ngày 23:00 (V5): 23:30 hôm trước và 00:30 hôm sau cùng tứ trụ (ngày không giao tiết)."""
    a = datetime(1996, 5, 22, 23, 30, tzinfo=BK)
    b = datetime(1996, 5, 23, 0, 30, tzinfo=BK)
    assert C.tru_may(a) == C.tru_may(b)
    assert C.tru_may(a) != C.tru_may(datetime(1996, 5, 22, 22, 30, tzinfo=BK))


# ---------------------------------------------------------------- lọc và so kết cục

def test_chi_tinh_ca_ro_tot_xau():
    do = C.ca_do(DS)
    assert do and all(r["ket_cuc"] in ("tot", "xau") and r["chac"] == "ro" for r in do)
    assert len(do) < len(DS)


def test_loc_mo_ca_co_y_sai():
    """Ca cố ý sai: đổi một ca `mo` thành `ro` → số ca đo tăng."""
    ds = copy.deepcopy(DS)
    mo = next(r for r in ds if r["chac"] == "mo" and r["ket_cuc"] in ("tot", "xau"))
    n = len(C.ca_do(ds))
    mo["chac"] = "ro"
    assert len(C.ca_do(ds)) == n + 1


BANG_SO = [("tot", "tot", "khop"), ("xau", "xau", "khop"), ("tot", "xau", "nguoc"), ("xau", "tot", "nguoc"),
           ("lan", "tot", "khong_ket_luan"), ("chua_ro", "xau", "khong_ket_luan"), ("tot", "khong_tot_xau", "bo"),
           ("xau", "khong_co_ket_cuc", "bo")]


@pytest.mark.parametrize("nghieng, ket_cuc, mong", BANG_SO)
def test_so_ket_cuc_tung_cap(nghieng, ket_cuc, mong):
    assert C.so_ket_cuc(nghieng, ket_cuc) == mong


def test_dao_ket_cuc_tung_cap_va_mau_lech():
    """Ca cố ý sai cho phép đo (Codex vòng 1 điểm 2): mẫu lệch số lượng (3 khớp, 1 ngược); đảo kết cục thì TỪNG cặp khớp ↔ ngược."""
    nghieng = ["tot", "tot", "xau", "xau", "lan"]
    kc = ["tot", "tot", "xau", "tot", "xau"]
    dao = {"tot": "xau", "xau": "tot"}
    a = [C.so_ket_cuc(n, k) for n, k in zip(nghieng, kc)]
    b = [C.so_ket_cuc(n, dao[k]) for n, k in zip(nghieng, kc)]
    assert a == ["khop", "khop", "khop", "nguoc", "khong_ket_luan"]
    assert b == ["nguoc", "nguoc", "nguoc", "khop", "khong_ket_luan"]


def test_do_ca_that_dung_chung_ham_so():
    """Phép đo thật (bao-cao/luot-e/do_ca_that.py) dùng chung so_ket_cuc, không tự tính riêng."""
    from pathlib import Path
    s = (Path(C.GOC).parent / "bao-cao" / "luot-e" / "do_ca_that.py").read_text(encoding="utf-8")
    assert re.search(r"from cong_cu\.ca_that import [^\n]*\bso_ket_cuc\b", s) and "so_ket_cuc(ng, kq)" in s
    assert 'khop = "khớp" if ng == kq' not in s

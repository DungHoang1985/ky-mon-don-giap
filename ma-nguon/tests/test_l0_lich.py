# -*- coding: utf-8 -*-
"""T1 — thời khắc giao tiết; T2 — tứ trụ."""
from datetime import datetime, timedelta

import pytest
from conftest import BK, doc_csv, gio_bk

from kmdg.bien_the import ThamSo
from kmdg.l0_lich import gio_lap_ban, thoi_khac_giao_tiet, tiet_khi_tai, tu_tru


@pytest.mark.parametrize("r", doc_csv("HKO_tiet_khi_2013_2016.csv"), ids=lambda r: r["thoi_khac_utc8"])
def test_giao_tiet_khop_dai_thien_van_hk(r):
    """48 mốc của Đài Thiên văn Hồng Kông (làm tròn phút) — nguồn độc lập với sách."""
    b = gio_bk(r["thoi_khac_utc8"])
    assert abs((thoi_khac_giao_tiet(b.year, r["tiet_khi"]) - b).total_seconds()) <= 60


MOC_SACH = doc_csv("sach_moc_tiet_khi.csv")


@pytest.mark.parametrize("r", MOC_SACH, ids=lambda r: f"{r['sach']}-{r['thoi_khac_sach']}")
def test_giao_tiet_so_moc_trong_sach(r):
    """Mốc in trong sách: 'khớp' phải lệch ≤ 2 phút (hoặc cùng ngày nếu sách chỉ ghi ngày); 'sách lệch' là mốc
    sai của lịch sách dùng (đã đối chiếu Đài Thiên văn HK ở test trên) — giữ để không ai lấy làm đáp án."""
    if r["chi_ngay"]:
        ngay = datetime.strptime(r["thoi_khac_sach"], "%Y-%m-%d").date()
        tinh = thoi_khac_giao_tiet(ngay.year, r["tiet_khi"]).astimezone(BK)
        assert tinh.date() == ngay
        return
    b = gio_bk(r["thoi_khac_sach"])
    lech = abs((thoi_khac_giao_tiet(b.year, r["tiet_khi"]) - b).total_seconds()) / 60
    if r["ket_luan"] == "khớp":
        assert lech <= 2
    else:
        assert lech > 2


def test_doi_tiet_dung_thoi_khac():
    """L0-LP-17: từ đúng thời khắc giao tiết là tiết mới."""
    t = thoi_khac_giao_tiet(2016, "夏至")
    assert tiet_khi_tai(t).ten == "夏至"
    assert tiet_khi_tai(t - timedelta(seconds=1)).ten == "芒种"


# (thời điểm Bắc Kinh, năm, tháng, ngày, giờ, sách · trang)
TU_TRU = [
    ("2000-06-19 23:30", "庚辰", "壬午", "己酉", "甲子", "KNCM tr.in 226"),
    ("2000-06-20 00:12", "庚辰", "壬午", "己酉", "甲子", "KNCM tr.in 226"),
    ("2000-06-05 21:05", "庚辰", "壬午", "甲午", "乙亥", "KNCM tr.in 408"),
    ("1997-02-07 00:05", "丁丑", "壬寅", "庚辰", "丙子", "TKCM tr.in 395"),
    ("1997-06-07 12:34", "丁丑", "丙午", "庚辰", "壬午", "MP-LD tr.25"),
    ("2004-09-08 00:34", "甲申", "癸酉", "庚寅", "丙子", "MP-LD tr.26"),
    ("2009-07-02 14:21", "己丑", "庚午", "戊申", "己未", "MP-LD tr.28"),
    ("2009-06-08 08:00", "己丑", "庚午", "甲申", "戊辰", "MP-LD tr.32"),
    ("2009-04-25 14:00", "己丑", "戊辰", "庚子", "癸未", "MP-LD tr.35"),
    ("2008-01-18 09:18", "丁亥", "癸丑", "丁巳", "乙巳", "MP-LD tr.32"),
]


@pytest.mark.parametrize("t,nam,thang,ngay,gio,nguon", TU_TRU, ids=[x[0] for x in TU_TRU])
def test_tu_tru_vi_du_sach(t, nam, thang, ngay, gio, nguon):
    r = tu_tru(gio_bk(t))
    assert (r.nam, r.thang, r.ngay, r.gio) == (nam, thang, ngay, gio), nguon


def test_tu_tru_dang_chi_ngay():
    # KNCM tr.in 229: 23:45 ngày 21/9/2000 là giờ Tý ngày 22 (V5 a)
    assert tu_tru(gio_bk("2000-09-21 23:45")).ngay == tu_tru(gio_bk("2000-09-22 12:00")).ngay
    # KNCM tr.in 374: ngày 7/11/1998 là 戊午
    assert tu_tru(gio_bk("1998-11-07 10:00")).ngay == "戊午"
    # KNCM tr.in 363 (L0-LP-13): 6/2/1940 đã qua Lập xuân → năm 庚辰, tháng 戊寅
    r = tu_tru(gio_bk("1940-02-06 12:00"))
    assert (r.nam, r.thang) == ("庚辰", "戊寅")


def test_nam_thang_doi_dung_thoi_khac():
    """L0-LP-13, L0-LP-02: năm và tháng đổi đúng thời khắc giao tiết, không đợi sang ngày."""
    lx = thoi_khac_giao_tiet(2016, "立春")
    truoc, sau = tu_tru(lx - timedelta(seconds=1)), tu_tru(lx)
    assert (truoc.nam, truoc.thang) == ("乙未", "己丑")
    assert (sau.nam, sau.thang) == ("丙申", "庚寅")


def test_V6_gio_chan_thai_duong():
    """Phương trình thời gian: đầu tháng 11 mặt trời thật sớm ~16,4 phút, giữa tháng 2 muộn ~14,2 phút
    (cực trị trong năm; kiểm kỹ thuật, không phải quy tắc sách)."""
    for s, lech in (("2016-11-03 12:00", 16.4), ("2016-02-11 12:00", -14.2)):
        t = gio_bk(s)
        tb = gio_lap_ban(t, ThamSo(V6="b"), kinh_do=120.0)
        assert tb == t.replace(tzinfo=None)
        that = gio_lap_ban(t, ThamSo(V6="c"), kinh_do=120.0)
        assert abs((that - tb).total_seconds() / 60 - lech) < 0.5


def test_thoi_diem_khong_mui_gio_bi_chan():
    with pytest.raises(ValueError):
        tu_tru(datetime(2016, 1, 1, 12))


# DX4 rà soát hệ thống 08/11/2026: ngoài phạm vi lịch thiên văn phải báo NgoaiPhamVi tiếng Việt, không phải lỗi
# thư viện EphemerisRangeError tiếng Anh. Khoảng tính được 1901-01-01 → 2051-12-31 UTC (đo bằng máy trước khi sửa:
# 1900-06-01 và 2052-01-01 ra EphemerisRangeError, 1901-01-01 và 2051-12-31 tính được).
from datetime import timezone as _tz  # noqa: E402

from kmdg.loi import NgoaiPhamVi  # noqa: E402
from kmdg.l0_lich import TINH_DUOC_DEN, TINH_DUOC_TU  # noqa: E402


@pytest.mark.parametrize("t", [
    datetime(1898, 6, 1, 12, tzinfo=BK),                      # trước de421
    datetime(1900, 6, 1, 12, tzinfo=BK),                      # trong de421 nhưng thiếu năm trước để tìm tiết
    TINH_DUOC_TU - timedelta(seconds=1),
    TINH_DUOC_DEN,
    datetime(2054, 1, 1, tzinfo=BK),                          # sau de421
], ids=["1898", "1900", "sat-dau", "sat-cuoi", "2054"])
def test_ngoai_pham_vi_bao_loi_tieng_viet(t):
    with pytest.raises(NgoaiPhamVi, match="ngoài phạm vi lịch thiên văn: chỉ tính được từ 01/01/1901 đến 31/12/2051"):
        tu_tru(t)


@pytest.mark.parametrize("t", [TINH_DUOC_TU, TINH_DUOC_DEN - timedelta(seconds=1)], ids=["dau", "cuoi"])
def test_hai_dau_pham_vi_van_tinh_duoc(t):
    assert tu_tru(t).tiet_khi.ten


def test_ngoai_pham_vi_cac_ham_khac():
    with pytest.raises(NgoaiPhamVi):
        thoi_khac_giao_tiet(1899, "冬至")
    with pytest.raises(NgoaiPhamVi):
        tiet_khi_tai(datetime(2060, 1, 1, tzinfo=_tz.utc))
    with pytest.raises(NgoaiPhamVi):
        gio_lap_ban(datetime(1890, 1, 1, tzinfo=BK), ThamSo(V6="c"), kinh_do=116.4)


def test_lap_ban_ngoai_pham_vi():
    """Đường người dùng đi (K12 bộ câu hỏi kiểm): lập bàn từ thời điểm."""
    from kmdg.phi_ban import lap_ban_tu_thoi_diem
    with pytest.raises(NgoaiPhamVi, match="phạm vi"):
        lap_ban_tu_thoi_diem(datetime(1898, 6, 1, 12, tzinfo=BK))

# -*- coding: utf-8 -*-
"""V6 c — giờ chân thái dương bằng công thức gọn (23/12/2026), cảnh báo sát ranh giới giờ (V6 b, c), khối doi_gio.

Đối chiếu Skyfield + de421 khi máy có (GitHub Actions có); thiếu thì bỏ qua, các mốc cố định vẫn chạy ở mọi máy."""
import json
from datetime import datetime, timedelta, timezone

import pytest

from kmdg import l0_lich as L0
from kmdg import xuat_json as X
from kmdg.bien_the import ThamSo
from kmdg.co_so import CHI

VN, UTC = timezone(timedelta(hours=7)), timezone.utc
A, B, C = ThamSo(), ThamSo(V6="b"), ThamSo(V6="c")
CO_SKYFIELD = L0.co_thien_van()
CAN_SKYFIELD = pytest.mark.skipif(not CO_SKYFIELD, reason="máy không có Skyfield / de421: không đối chiếu được công thức")
HN, CM = 105.852, 105.15


def vn(s: str) -> datetime:
    return datetime.fromisoformat(s).replace(tzinfo=VN)


# ---------------------------------------------------------------- công thức

# (thời điểm UTC, giây): bốn cực trị và bốn lần bằng 0 trong năm, giá trị tính bằng Skyfield + de421, làm tròn giây
MOC_NAM = [("2026-02-11T12:00", -853), ("2026-05-14T12:00", 219), ("2026-07-26T12:00", -393), ("2026-11-03T12:00", 987)]


def _lech_moc(ham) -> float:
    return max(abs(ham(datetime.fromisoformat(t).replace(tzinfo=UTC)) - s) for t, s in MOC_NAM)


def test_moc_trong_nam():
    assert _lech_moc(L0.phuong_trinh_thoi_gian) < 4
    for ngay in ("2026-04-15", "2026-06-13", "2026-09-01", "2026-12-25"):       # bốn lần gần 0 trong năm
        assert abs(L0.phuong_trinh_thoi_gian(datetime.fromisoformat(ngay + "T12:00").replace(tzinfo=UTC))) < 30, ngay


def test_ca_co_y_sai_dao_dau():
    """Đảo dấu phương trình thời gian phải trượt phép so mốc."""
    assert _lech_moc(lambda t: -L0.phuong_trinh_thoi_gian(t)) > 1000


def _lech_skyfield(tu: int, den: int, buoc: timedelta, ut1: bool, ham=None) -> float:
    """Lệch lớn nhất (giây) giữa công thức và Skyfield trong các năm tu … den. ut1: hiểu giờ nhập theo vòng quay Trái Đất
    (UT1, giờ dân dụng trước 1972); không thì theo UTC của Skyfield."""
    import numpy as np
    ham = ham or L0.phuong_trinh_thoi_gian
    ts, earth, sun = L0._thien_van()
    t, ds = datetime(tu, 1, 1, tzinfo=UTC), []
    while t.year <= den:
        ds.append(t)
        t += buoc
    jd = np.array([x.timestamp() / 86400 + 2440587.5 for x in ds])
    tt = ts.ut1_jd(jd) if ut1 else ts.from_datetimes(ds)
    ra = earth.at(tt).observe(sun).apparent().radec(epoch="date")[0].hours
    that = ((tt.gast - ra + 12 - ((jd + 0.5) % 1) * 24 + 12) % 24 - 12) * 3600
    return float(np.abs(np.array([ham(x) for x in ds]) - that).max())


@CAN_SKYFIELD
def test_khop_skyfield_1972_2051():
    assert _lech_skyfield(1972, 2051, timedelta(hours=61), ut1=False) < 4


@CAN_SKYFIELD
def test_khop_skyfield_1901_2051_cung_dinh_nghia_gio():
    """Trước 1972 lệch tới 44 giây là do định nghĩa giờ: so theo UT1 thì cả khoảng tính được lệch dưới 3 giây."""
    assert _lech_skyfield(1901, 2051, timedelta(hours=109), ut1=True) < 3
    assert 30 < _lech_skyfield(1901, 1905, timedelta(hours=61), ut1=False) < 45


@CAN_SKYFIELD
def test_ca_co_y_sai_skyfield():
    for sai in (lambda t: -L0.phuong_trinh_thoi_gian(t), lambda t: 0.0, lambda t: L0.phuong_trinh_thoi_gian(t) + 5):
        assert _lech_skyfield(2020, 2022, timedelta(hours=61), ut1=False, ham=sai) > 4


# ---------------------------------------------------------------- kinh độ

def test_kinh_do_vao_dung_chieu():
    """Mỗi độ kinh về phía đông thêm 4 phút; ca cố ý sai: quên kinh độ (luôn kinh tuyến 105°) thì hai nơi ra như nhau."""
    t = vn("2026-12-07T09:30")
    for ts in (B, C):
        assert abs((L0.gio_lap_ban(t, ts, 109.0) - L0.gio_lap_ban(t, ts, 105.0)).total_seconds() - 4 * 240) < 0.01
    # Hà Nội 105,852°: 3 phút 24 giây, cộng phương trình thời gian ngày 07/12 khoảng 8 phút rưỡi
    lech = (L0.gio_lap_ban(t, C, HN) - t.replace(tzinfo=None)).total_seconds()
    assert 690 < lech < 740
    quen = (L0.gio_lap_ban(t, C, 105.0) - t.replace(tzinfo=None)).total_seconds()
    assert not 690 < quen < 740


def test_v6_c_thieu_kinh_do_bao_loi():
    with pytest.raises(ValueError, match="kinh độ"):
        X.lap_ban_json("2026-12-07T09:30:00+07:00", tham_so={"V6": "c"})


# ---------------------------------------------------------------- sát ranh giới giờ

@pytest.mark.parametrize("gio,moc,truoc,sau,cach,truoc_moc,doi_ngay", [
    ("10:59:00", "11:00", "巳", "午", 60, True, False), ("10:59:30", "11:00", "巳", "午", 30, True, False),
    ("11:00:00", "11:00", "巳", "午", 0, False, False), ("11:01:00", "11:00", "巳", "午", 60, False, False),
    ("22:59:20", "23:00", "亥", "子", 40, True, True), ("23:00:59", "23:00", "亥", "子", 59, False, True),
    ("00:59:10", "01:00", "子", "丑", 50, True, False), ("01:00:10", "01:00", "子", "丑", 10, False, False)])
def test_sat_ranh_gioi(gio, moc, truoc, sau, cach, truoc_moc, doi_ngay):
    g = datetime.fromisoformat("2026-12-07T" + gio)
    s = L0.sat_ranh_gioi_gio(g)
    assert s == {"moc": moc, "cach_giay": cach, "truoc_moc": truoc_moc, "canh_truoc": truoc, "canh_sau": sau, "doi_ngay": doi_ngay}
    # canh hai bên mốc đúng như can_chi_gio tính (cùng một luật chia canh)
    assert L0.can_chi_gio("甲", g.hour)[1] == (truoc if truoc_moc else sau)


def test_sat_ranh_gioi_quet_ca_ngay():
    """Mọi giây trong ngày: có cảnh báo khi và chỉ khi canh đổi trong vòng 60 giây về một phía; giờ chẵn, 00:00 không phải mốc."""
    g0, dem = datetime(2026, 12, 7), 0
    canh = [CHI.index(L0.can_chi_gio("甲", (s // 3600) % 24)[1]) for s in range(-61, 86461)]
    for s in range(0, 86400, 7):
        i = s + 61
        can = canh[i - 61] != canh[i] or canh[i + 60] != canh[i]  # sau mốc đúng 60 giây vẫn tính là sát
        co = L0.sat_ranh_gioi_gio(g0 + timedelta(seconds=s)) is not None
        assert co == can, g0 + timedelta(seconds=s)
        dem += co
    assert dem > 100
    assert L0.sat_ranh_gioi_gio(datetime(2026, 12, 7, 0, 0)) is None and L0.sat_ranh_gioi_gio(datetime(2026, 12, 7, 12, 0)) is None


# ---------------------------------------------------------------- đầu ra JSON

LOI_VAO = [("phi_ban", lambda **k: X.lap_ban_json(**k)), ("chuyen_ban", lambda **k: X.lap_ban_json(co_che="chuyen_ban", **k)),
           ("minh_phap", lambda **k: X.lap_ban_minh_phap_json(**k))]


@pytest.mark.parametrize("ten,lap", LOI_VAO, ids=[x[0] for x in LOI_VAO])
def test_doi_gio_json(ten, lap):
    """03/11/2026 12:50 ở Hà Nội: giờ chân thái dương 13:09 → sang giờ Mùi; khối doi_gio khớp trụ giờ của bàn."""
    t = "2026-11-03T12:50:00+07:00"
    j, a = lap(thoi_diem=t, tham_so={"V6": "c"}, kinh_do=HN)["tu_tru"], lap(thoi_diem=t)["tu_tru"]
    d = j["doi_gio"]
    assert d["gio_dong_ho"].startswith("2026-11-03T12:50:00") and d["gio_chan_thai_duong"].startswith("2026-11-03T13:09:")
    assert (d["canh_dong_ho"], d["canh_chan_thai_duong"], d["doi_canh"], d["doi_ngay"]) == ("午", "未", True, False)
    assert (d["canh_dong_ho_viet"], d["canh_chan_thai_duong_viet"]) == ("Ngọ", "Mùi")
    assert a["gio"][1] == "午" and j["gio"][1] == "未"
    assert 1180 < d["lech_giay"] < 1200 and abs(d["lech_giay"] - d["phuong_trinh_thoi_gian_giay"] - (HN - 105) * 240) <= 1
    assert "nhanh hơn đồng hồ 19 phút" in d["loi"]
    json.dumps(j, allow_nan=False)


def test_doi_gio_cham_hon_va_doi_ngay():
    d = X.lap_ban_json("2026-02-11T23:05:00+07:00", tham_so={"V6": "c"}, kinh_do=CM)["tu_tru"]["doi_gio"]
    assert d["doi_ngay"] and d["doi_canh"] and d["lech_giay"] < 0 and "chậm hơn đồng hồ 13 phút" in d["loi"]


def test_sat_ranh_gioi_json_ca_hai_cach():
    # giờ trung bình Hà Nội = đồng hồ + 3 phút 24 giây: 10:56 → 10:59:24
    b = X.lap_ban_json("2026-12-07T10:56:00+07:00", tham_so={"V6": "b"}, kinh_do=HN)["tu_tru"]
    s = b["sat_ranh_gioi_gio"]
    assert (s["moc"], s["cach_giay"], s["truoc_moc"]) == ("11:00", 36, True) and s["loi"].startswith("Sát ranh giới giờ: giờ trung bình")
    c = X.lap_ban_json("2026-12-07T10:48:00+07:00", tham_so={"V6": "c"}, kinh_do=HN)["tu_tru"]
    assert c["sat_ranh_gioi_gio"]["moc"] == "11:00" and "giờ chân thái dương" in c["sat_ranh_gioi_gio"]["loi"]
    d = X.lap_ban_json("2026-12-07T22:56:00+07:00", tham_so={"V6": "b"}, kinh_do=HN)["tu_tru"]
    assert d["sat_ranh_gioi_gio"]["doi_ngay"] and "và đổi ngày" in d["sat_ranh_gioi_gio"]["loi"]


def test_so_giay_khop_gio_hien_ra():
    """Số giây trong lời báo phải bằng hiệu của giờ hiện ra với mốc (23/12/2026: 11:00:06,5 từng báo «7 giây»)."""
    for le in (0, 499_999, 500_000, 999_999):
        assert L0.sat_ranh_gioi_gio(datetime(2026, 12, 7, 11, 0, 6, le))["cach_giay"] == 6
        assert L0.sat_ranh_gioi_gio(datetime(2026, 12, 7, 10, 59, 24, le))["cach_giay"] == 36
    s = X.lap_ban_json("2026-12-07T10:48:00+07:00", tham_so={"V6": "c"}, kinh_do=HN)["tu_tru"]
    assert f"{s['gio_lap_ban'][11:19]} chỉ cách mốc 11:00 có {int(s['gio_lap_ban'][17:19])} giây" in s["sat_ranh_gioi_gio"]["loi"]


def test_mac_dinh_khong_them_khoa():
    """Mặc định vẫn là giờ đồng hồ và đầu ra không thêm khóa, kể cả khi sát mốc; V6 b không sát mốc cũng không thêm."""
    assert A.V6 == "a"
    moi = {"doi_gio", "sat_ranh_gioi_gio"}
    for t in ("2026-12-07T10:59:30+07:00", "2026-12-07T23:00:00+07:00"):
        for _, lap in LOI_VAO:
            assert not moi & set(lap(thoi_diem=t)["tu_tru"])
    assert not moi & set(X.lap_ban_json("2026-12-07T09:30:00+07:00", tham_so={"V6": "b"}, kinh_do=HN)["tu_tru"])


def test_loi_doi_gio_co_giay_va_roi_dung_moc():
    """Giờ đồng hồ có giây thì in cả giây (hiệu hai mốc khớp số lệch); rơi đúng mốc thì không nói «có 0 giây» (soát 23/12/2026)."""
    from kmdg import xuat_json as X
    d = X.lap_ban_json("2026-11-03T12:50:45+07:00", tham_so={"V6": "c"}, kinh_do=105.852)["tu_tru"]["doi_gio"]
    assert d["loi"].startswith("Giờ đồng hồ 12:50:45; ")
    assert X.lap_ban_json("2026-11-03T12:50:00+07:00", tham_so={"V6": "c"}, kinh_do=105.852)["tu_tru"]["doi_gio"]["loi"].startswith(
        "Giờ đồng hồ 12:50; ")
    s = X.lap_ban_json("2026-11-03T11:00:00+07:00", tham_so={"V6": "b"}, kinh_do=105)["tu_tru"]["sat_ranh_gioi_gio"]
    assert s["cach_giay"] == 0 and "rơi đúng mốc 11:00, là lúc" in s["loi"] and "0 giây" not in s["loi"]

# -*- coding: utf-8 -*-
"""L0 — lịch pháp, thiên văn: thời khắc giao tiết và tứ trụ.

- Thời khắc giao tiết tính bằng Skyfield + lịch thiên văn JPL de421 (KHUNG mục 6 "Dữ liệu lõi"): tiết thứ i (từ
  Đông chí) bắt đầu khi kinh độ hoàng đạo biểu kiến của Mặt Trời = 270° + 15°·i. de421 phủ 1899-07-29 → 2053-10-09;
  tìm tiết khí cần cả năm trước và năm sau nên tứ trụ chỉ tính được 1901-01-01 → 2051-12-31 (giờ UTC). Ngoài khoảng
  đó báo NgoaiPhamVi tiếng Việt (sửa 08/11/2026, DX4 rà soát hệ thống; trước đó ra lỗi EphemerisRangeError tiếng Anh).
- Lúc chạy, thời khắc giao tiết đọc bảng sinh sẵn bằng Skyfield (kmdg/bang_giao_tiet.py, 1900–2052, giây nguyên; sinh lại:
  cong_cu/sinh_bang_giao_tiet.py) nên không cần Skyfield, numpy, de421 (kế hoạch ghép web G0.5, D1, 07/12/2026). Skyfield chỉ
  còn cần cho V6 c và để sinh / kiểm bảng: thiếu thư viện hay tệp thì V6 c báo ChuaHoTro.
- File de421.bsp để ngoài dự án: thư mục trong biến môi trường KMDG_THIEN_VAN, mặc định
  %LOCALAPPDATA%\\ky-mon-don-giap\\thien-van. Không tải mạng khi chạy (timescale dùng dữ liệu có sẵn của Skyfield).
- Năm đổi tại thời khắc Lập xuân (L0-LP-13); tháng đổi tại thời khắc 12 tiết đầu tháng (L0-LP-02), can tháng theo
  Ngũ Hổ Độn (L0-LP-03); ngày theo V5; chi giờ theo bảng 2 tiếng (L0-LP-04), can giờ theo Ngũ Thử Độn (L0-LP-05).
- Giờ dùng để xét ngày, giờ theo V6; giao tiết là một thời khắc tuyệt đối nên không phụ thuộc V6.
"""
import os
import threading
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from .bien_the import ThamSo, kiem_chua_noi
from .co_so import CAN, CHI, LAP_XUAN, LUC_THAP, TEN_TIET
from .loi import ChuaHoTro, NgoaiPhamVi

_THIEN_VAN = {}
_KHOA_THIEN_VAN = threading.Lock()  # bản web gọi engine từ nhiều luồng (kế hoạch ghép web G2.1)
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# Khoảng tính được (UTC). de421 phủ 1899-07-29 → 2053-10-09; tiet_khi_tai cần năm trước và năm sau.
TINH_DUOC_TU = datetime(1901, 1, 1, tzinfo=timezone.utc)
TINH_DUOC_DEN = datetime(2052, 1, 1, tzinfo=timezone.utc)  # không gồm mốc này
NAM_LICH_TU, NAM_LICH_DEN = 1900, 2052  # năm dương lịch _giao_tiet_trong_nam tính được (tìm trọn năm)


def _bao_ngoai_pham_vi(t) -> NgoaiPhamVi:
    return NgoaiPhamVi(f"Thời điểm {t} ngoài phạm vi lịch thiên văn: chỉ tính được từ 01/01/1901 đến 31/12/2051 "
                       "(giờ UTC). Lịch thiên văn de421 của JPL phủ 29/07/1899 → 09/10/2053, và việc tìm tiết khí "
                       "cần thêm một năm ở mỗi đầu.")


def _kiem_pham_vi(u: datetime) -> None:
    if not (TINH_DUOC_TU <= u < TINH_DUOC_DEN):
        raise _bao_ngoai_pham_vi(u)


def thu_muc_thien_van() -> Path:
    goc = os.environ.get("KMDG_THIEN_VAN") or Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ky-mon-don-giap" / "thien-van"
    return Path(goc)


def co_thien_van() -> bool:
    """Máy có Skyfield và de421 để tính V6 c không (không nạp thư viện; dùng cho cờ kha_dung của danh mục biến thể)."""
    import importlib.util
    return (all(importlib.util.find_spec(m) is not None for m in ("skyfield", "jplephem", "numpy"))
            and (thu_muc_thien_van() / "de421.bsp").exists())


def sat_giao_tiet(t: datetime, nguong_giay: int = 120) -> dict | None:
    """Thời điểm t cách thời khắc giao tiết gần nhất dưới `nguong_giay` giây thì trả {tiet, moc_utc, cach_giay}, không thì None.
    Lịch khác (vd lịch Chọn ngày của web Nhật trạch, tính bằng ephem) chênh với Skyfield tới 59,5 s ở 1901–2051 (đo P3,
    bao-cao/ghep-web-p3-p4), nên quanh mốc tứ trụ và cục có thể khác (kế hoạch ghép web G0.6, D8)."""
    u = _utc(t)
    tk = tiet_khi_tai(t)
    truoc, sau = (u - tk.bat_dau).total_seconds(), (tk.ket_thuc - u).total_seconds()
    ten, moc, cach = (tk.ten, tk.bat_dau, truoc) if truoc <= sau else (TEN_TIET[(tk.chi_so + 1) % 24], tk.ket_thuc, sau)
    if cach >= nguong_giay:
        return None
    return {"tiet": ten, "moc_utc": moc.isoformat(), "cach_giay": int(cach)}


def _thien_van():
    """(timescale, earth, sun), nạp một lần. Chỉ dùng để sinh bảng giao tiết (cong_cu/sinh_bang_giao_tiet.py) và cho V6 c;
    lập bàn thường đọc bảng sinh sẵn nên không cần Skyfield, numpy, de421 (kế hoạch ghép web G0.5, D1, 07/12/2026)."""
    if not _THIEN_VAN:
        with _KHOA_THIEN_VAN:
            if not _THIEN_VAN:
                try:
                    from skyfield.api import Loader
                except ImportError:
                    raise ChuaHoTro("Bản cài này không có thư viện thiên văn Skyfield nên chưa tính được giờ chân thái dương "
                                    "(V6 c); dùng V6 a (giờ đồng hồ) hoặc V6 b (giờ trung bình nơi xem).") from None
                p = thu_muc_thien_van()
                if not (p / "de421.bsp").exists():
                    raise ChuaHoTro(f"Không thấy tệp lịch thiên văn {p / 'de421.bsp'} nên chưa tính được giờ chân thái dương "
                                    "(V6 c); tải de421.bsp của JPL vào thư mục này (hoặc đặt biến môi trường KMDG_THIEN_VAN).")
                try:
                    nap = Loader(str(p), verbose=False)
                    eph = nap("de421.bsp")
                    _THIEN_VAN.update(ts=nap.timescale(builtin=True), earth=eph["earth"], sun=eph["sun"])
                except (ImportError, OSError, ValueError) as e:  # thư viện phụ (jplephem, numpy) hỏng, tệp de421 hỏng
                    raise ChuaHoTro(f"Không nạp được lịch thiên văn ({type(e).__name__}: {e}) nên chưa tính được giờ chân thái "
                                    "dương (V6 c); dùng V6 a hoặc V6 b.") from None
    return _THIEN_VAN["ts"], _THIEN_VAN["earth"], _THIEN_VAN["sun"]


@dataclass(frozen=True)
class TietKhi:
    chi_so: int          # 0 = Đông chí … 23 = Đại tuyết
    ten: str
    bat_dau: datetime    # thời khắc giao tiết (UTC)
    ket_thuc: datetime   # thời khắc giao tiết kế tiếp (UTC)


@lru_cache(maxsize=None)
def _giao_tiet_trong_nam(nam: int):
    """[(UTC, chỉ số tiết)] các thời khắc giao tiết có UTC trong năm dương lịch `nam`, đọc bảng sinh sẵn từ Skyfield
    (kmdg/bang_giao_tiet.py; test_bang_giao_tiet so bảng với Skyfield ở cả 3.672 mốc). Bộ đệm ≤ 153 năm."""
    if not (NAM_LICH_TU <= nam <= NAM_LICH_DEN):
        raise _bao_ngoai_pham_vi(f"năm {nam}")
    from .bang_giao_tiet import GIAO_TIET
    return tuple((_EPOCH + timedelta(seconds=s), i) for s, i in GIAO_TIET[nam])


def _giao_tiet_skyfield(nam: int):
    """Như _giao_tiet_trong_nam nhưng tính bằng Skyfield + de421 (nguồn của bảng sinh sẵn; dùng bởi công cụ sinh bảng và test)."""
    from skyfield.framelib import ecliptic_frame
    from skyfield.searchlib import find_discrete
    if not (NAM_LICH_TU <= nam <= NAM_LICH_DEN):
        raise _bao_ngoai_pham_vi(f"năm {nam}")
    ts, earth, sun = _thien_van()

    def so_tiet(t):
        lon = earth.at(t).observe(sun).apparent().frame_latlon(ecliptic_frame)[1].degrees
        return (((lon - 270.0) % 360.0) // 15.0).astype(int)

    so_tiet.step_days = 1.0
    t0, t1 = ts.utc(nam, 1, 1), ts.utc(nam + 1, 1, 1)
    cac_t, cac_i = find_discrete(t0, t1, so_tiet)
    return tuple((t.utc_datetime().replace(microsecond=0), int(i)) for t, i in zip(cac_t, cac_i))


def _utc(t: datetime) -> datetime:
    if t.tzinfo is None:
        raise ValueError("Thời điểm phải có múi giờ (vd. datetime(..., tzinfo=timezone(timedelta(hours=8))))")
    return t.astimezone(timezone.utc)


def thoi_khac_giao_tiet(nam: int, ten: str) -> datetime:
    """Thời khắc (UTC) giao tiết `ten` (chữ Hán, vd. '立春') trong năm dương lịch `nam`."""
    i = TEN_TIET.index(ten)
    kq = [t for t, j in _giao_tiet_trong_nam(nam) if j == i]
    if len(kq) != 1:
        raise ValueError(f"năm {nam} có {len(kq)} lần giao {ten} theo UTC")
    return kq[0]


def tiet_khi_tai(t: datetime) -> TietKhi:
    """Tiết khí đang có hiệu lực tại thời điểm t (L0-LP-17: từ đúng thời khắc giao tiết là tiết mới)."""
    u = _utc(t)
    _kiem_pham_vi(u)
    ds = [x for y in (u.year - 1, u.year, u.year + 1) for x in _giao_tiet_trong_nam(y)]
    for k in range(len(ds) - 1):
        if ds[k][0] <= u < ds[k + 1][0]:
            return TietKhi(ds[k][1], TEN_TIET[ds[k][1]], ds[k][0], ds[k + 1][0])
    raise ValueError(f"không định được tiết khí cho {t}")


def gio_lap_ban(t: datetime, tham_so: ThamSo, kinh_do: float | None = None) -> datetime:
    """Giờ (không múi giờ) dùng để xét ngày và chi giờ, theo V6."""
    if tham_so.V6 == "a":
        if t.tzinfo is None:
            raise ValueError("Thời điểm phải có múi giờ")
        return t.replace(tzinfo=None)
    if kinh_do is None:
        raise ValueError(f"V6 = {tham_so.V6} cần kinh độ nơi xem")
    u = _utc(t)
    _kiem_pham_vi(u)
    trung_binh = u.replace(tzinfo=None) + timedelta(hours=kinh_do / 15.0)
    if tham_so.V6 == "b":
        return trung_binh
    # (c) giờ chân thái dương = góc giờ Mặt Trời biểu kiến tại kinh độ nơi xem + 12 giờ
    ts, earth, sun = _thien_van()
    tt = ts.from_datetime(u)
    ra = earth.at(tt).observe(sun).apparent().radec(epoch="date")[0].hours
    that = (tt.gast + kinh_do / 15.0 - ra + 12.0) % 24.0
    gio_tb = trung_binh.hour + trung_binh.minute / 60 + trung_binh.second / 3600
    lech = (that - gio_tb + 12.0) % 24.0 - 12.0  # phương trình thời gian, trong khoảng ±12 giờ
    return trung_binh + timedelta(hours=lech)


def ngay_cua_tru(g: datetime, tham_so: ThamSo) -> date:
    """Ngày dương lịch mang trụ ngày của giờ lập bàn g (g đã qua V6, xem gio_lap_ban), theo ranh giới ngày V5:
    (a) từ 23:00 đã sang ngày hôm sau. (b) đổi ngày lúc 00:00 ĐÃ KHÓA 15/11/2026 (bien_the.DA_KHOA, LICH-a): báo
    ChuaHoTro ngay tại đây, nên không lối nào lập được tứ trụ với (b). Mọi chỗ cần "ngày dương lịch của trụ ngày" (tứ
    trụ, mốc ứng kỳ tầng ngày) gọi hàm này, để can chi của ngày ghi ra luôn bằng trụ ngày (audit 13/11/2026, lỗi C1)."""
    kiem_chua_noi(tham_so)
    ngay = g.date()
    if tham_so.V5 == "a" and g.hour >= 23:
        ngay += timedelta(days=1)
    return ngay


def can_chi_ngay(ngay) -> str:
    """Can chi của một ngày dương lịch (date). Mốc: 2000-01-01 là 戊午 (chỉ số 54 trong vòng 60)."""
    return LUC_THAP[(ngay.toordinal() + 1721474) % 60]


def can_chi_gio(can_ngay: str, gio: int) -> str:
    """Chi giờ theo bảng 2 tiếng, Tý 23–1 (L0-LP-04); can giờ theo Ngũ Thử Độn (L0-LP-05)."""
    chi = ((gio + 1) // 2) % 12
    can = (CAN.index(can_ngay) % 5 * 2 + chi) % 10
    return CAN[can] + CHI[chi]


@dataclass(frozen=True)
class TuTru:
    nam: str
    thang: str
    ngay: str
    gio: str
    tiet_khi: TietKhi
    gio_lap_ban: datetime  # giờ theo V6 đã dùng
    thoi_diem_utc: datetime | None = field(default=None, compare=False)  # thời điểm đã lập (UTC), cho cảnh báo sát giao tiết


def tu_tru(t: datetime, tham_so: ThamSo = ThamSo(), kinh_do: float | None = None) -> TuTru:
    u = _utc(t)
    tk = tiet_khi_tai(t)
    # Năm: đổi tại thời khắc Lập xuân (L0-LP-13)
    nam = u.year if u >= thoi_khac_giao_tiet(u.year, TEN_TIET[LAP_XUAN]) else u.year - 1
    i_nam = (nam - 4) % 60
    # Tháng: tiết đầu tháng là các tiết có chỉ số lẻ (小寒 Sửu, 立春 Dần, …, 大雪 Tý) (L0-LP-02)
    chi_thang = ((tk.chi_so + 1) // 2) % 12
    can_dan = (i_nam % 10) % 5 * 2 + 2  # Ngũ Hổ Độn: năm Giáp/Kỷ tháng Dần là Bính (L0-LP-03)
    thang = CAN[(can_dan + (chi_thang - 2) % 12) % 10] + CHI[chi_thang]
    # Ngày, giờ theo giờ lập bàn (V6) và ranh giới ngày (V5)
    g = gio_lap_ban(t, tham_so, kinh_do)
    ngay = can_chi_ngay(ngay_cua_tru(g, tham_so))
    return TuTru(LUC_THAP[i_nam], thang, ngay, can_chi_gio(ngay[0], g.hour), tk, g, u)

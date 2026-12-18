# -*- coding: utf-8 -*-
"""Soát 25 ví dụ quyển 38 của CQ (tr.pdf 246–270) bằng tiết khí tính độc lập, so cục tác giả với Tháo Bổ và các
giả thuyết khác (phiên 05/11/2026, BAN_GIAO).

Năm 1853–1892 nằm ngoài de421 (1899–2053) nên tiết khí ở đây tính bằng PyEphem (VSOP87), chỉ dùng để soát và test
ví dụ thế kỷ 19; mã lập bàn (kmdg.l0_lich) vẫn dùng Skyfield. Độ chính xác của PyEphem được test so 48 mốc
Đài Thiên văn HK (tests/test_cq_quyen38.py).

Mỗi giả thuyết định cục được thử trên cả 25 ví dụ: giả thuyết đúng phải khớp cục tác giả ở mọi ví dụ.
Mã thoát 1 nếu Tháo Bổ lệch cục tác giả ở ví dụ chưa có kết luận trong KET_LUAN.
Vào: du-lieu-kiem-thu/CQ_vi_du_38.csv. Chạy: python ma-nguon/cong_cu/soat_vi_du_cq38.py
"""
import csv
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import ephem

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "ma-nguon"))
from kmdg.co_so import LUC_THAP, TEN_TIET  # noqa: E402
from kmdg.l0_lich import can_chi_ngay  # noqa: E402
from kmdg.l1_cuc import BANG_CUC, cuc_cua, don_cua_tiet, phu_dau_va_nguyen  # noqa: E402

VAO = GOC / "du-lieu-kiem-thu" / "CQ_vi_du_38.csv"
BK = timezone(timedelta(hours=8))
# Ví dụ Tháo Bổ lệch cục tác giả đã soát xong: tr.pdf -> kết luận
KET_LUAN = {270: "Tác giả tính sai (soát 05/11/2026): 己卯 là thượng nguyên, không tiết âm độn nào có thượng nguyên "
                 "là cục 3; Âm 3 = Hàn Lộ hạ (phù đầu 甲戌, 12–16/10/1880). Tháo Bổ khớp tác giả 24/24 ví dụ còn lại."}


def kinh_do_mat_troi(t: datetime) -> float:
    """Kinh độ hoàng đạo biểu kiến của Mặt Trời (độ, hoàng đạo ngày), t có múi giờ. Dùng g_ra/g_dec (địa tâm
    biểu kiến): lệch Đài Thiên văn HK ±37 giây; ra/dec mặc định của ephem lệch tới 12 phút."""
    d = ephem.Date(t.astimezone(timezone.utc).replace(tzinfo=None))
    s = ephem.Sun(d)
    return math.degrees(ephem.Ecliptic(ephem.Equatorial(s.g_ra, s.g_dec, epoch=d), epoch=d).lon) % 360


def _toi_kinh_do(goc: float, gan: datetime) -> datetime:
    """Thời khắc Mặt Trời tới kinh độ goc, tìm quanh gan (± 3 ngày) bằng chia đôi."""
    lech = lambda t: (kinh_do_mat_troi(t) - goc + 180) % 360 - 180
    a, b = gan - timedelta(days=3), gan + timedelta(days=3)
    for _ in range(40):
        m = a + (b - a) / 2
        a, b = (m, b) if lech(m) < 0 else (a, m)
    return a.astimezone(BK)


def tiet_khi_tai(t: datetime) -> tuple[str, datetime, datetime]:
    """(tiết đang hiệu lực, thời khắc giao tiết đó, thời khắc giao tiết kế), giờ Bắc Kinh."""
    L = kinh_do_mat_troi(t)
    i = int(((L - 270) % 360) // 15)  # chỉ số từ Đông chí như kmdg.co_so.TIET_KHI
    goc = (270 + 15 * i) % 360
    bat_dau = _toi_kinh_do(goc, t - timedelta(days=((L - goc) % 360) / 0.9856))
    sau = _toi_kinh_do((goc + 15) % 360, bat_dau + timedelta(days=15.2))
    return TEN_TIET[i], bat_dau, sau


def thoi_diem(r: dict) -> datetime:
    """Thời điểm phần mềm Lưu Kim Lượng ghi (giờ Bắc Kinh; phút chọn tùy ý, CQ tr.pdf 246)."""
    return datetime.strptime(r["cong_lich"], "%Y-%m-%d %H:%M").replace(tzinfo=BK)


def _nguyen_chi(chi: str) -> str:
    return "上" if chi in "子午卯酉" else "中" if chi in "寅申巳亥" else "下"


def _nhat_gia(t: datetime, kieu: str) -> tuple[str, int | None]:
    """Nhật gia: mỗi 60 ngày (từ một ngày Giáp Tý) một cục; sau Đông chí 1, 7, 4, sau Hạ chí 9, 3, 6.
    kieu 'sau': Giáp Tý đầu tiên sau chí; 'gan': Giáp Tý gần chí nhất."""
    d, tot = t.date(), None
    for nam in (t.year - 1, t.year):
        for goc, don, bo, thang in ((270, "阳", (1, 7, 4), 12), (90, "阴", (9, 3, 6), 6)):
            chi = _toi_kinh_do(goc, datetime(nam, thang, 21, tzinfo=BK)).date()
            gt = [chi + timedelta(days=k) for k in range(-60, 61) if can_chi_ngay(chi + timedelta(days=k)) == "甲子"]
            g0 = min(g for g in gt if g >= chi) if kieu == "sau" else min(gt, key=lambda g: abs((g - chi).days))
            if g0 <= d and (tot is None or g0 > tot[0]):
                tot = (g0, don, bo)
    g0, don, bo = tot
    k = (d - g0).days // 60
    return don, (bo[k] if k < 3 else None)


def gia_thuyet(r: dict) -> dict[str, tuple[str, int | None]]:
    """(độn, cục) theo từng giả thuyết định cục, tiết khí tính độc lập."""
    t = thoi_diem(r)
    tiet, bat_dau, _ = tiet_khi_tai(t)
    i = LUC_THAP.index(r["ngay"])
    hom_truoc = LUC_THAP[i - 1]
    k = min(2, int((t - bat_dau).total_seconds() // (5 * 86400)))
    return {
        "Tháo Bổ": cuc_cua(tiet, phu_dau_va_nguyen(r["ngay"])[1]),
        "Mao Sơn": cuc_cua(tiet, "上中下"[k]),
        "Tuần thủ ngày làm phù đầu": cuc_cua(tiet, _nguyen_chi(LUC_THAP[i // 10 * 10][1])),
        "Nguyên của ngày hôm trước": cuc_cua(tiet, phu_dau_va_nguyen(hom_truoc)[1]),
        "Nhật gia (Giáp Tý đầu tiên sau chí)": _nhat_gia(t, "sau"),
        "Nhật gia (Giáp Tý gần chí nhất)": _nhat_gia(t, "gan"),
    }


def cuc_thuong_nguyen_am_don() -> set[int]:
    """Số cục thượng nguyên của 12 tiết âm độn (L1-SC-04)."""
    return {BANG_CUC[t][0] for t in TEN_TIET if don_cua_tiet(t) == "阴"}


def main() -> int:
    with VAO.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    dem, loi = {}, 0
    print("vd | tr.pdf | thời điểm (BK) | tiết tính (giao lúc) | tiết phần mềm | tác giả | Tháo Bổ")
    for r in rows:
        t = thoi_diem(r)
        tiet, bat_dau, sau = tiet_khi_tai(t)
        tg = (r["don"], int(r["cuc"]))
        gt = gia_thuyet(r)
        for ten, v in gt.items():
            dem.setdefault(ten, []).append(v == tg)
        gan = min(t - bat_dau, sau - t)
        ghi = f"  (cách giao tiết {gan})" if gan < timedelta(days=1) else ""
        tb = gt["Tháo Bổ"]
        if tb != tg:
            kl = KET_LUAN.get(int(r["trang_pdf"]))
            ghi += f"  LỆCH — {kl}" if kl else "  LỆCH, CHƯA KẾT LUẬN"
            loi += kl is None
        if r["tiet_khi"] and r["tiet_khi"] != tiet:
            ghi += "  TIẾT KHÁC PHẦN MỀM"
            loi += 1
        print(f"{r['stt']:>2} | {r['trang_pdf']} | {t:%Y-%m-%d %H:%M} | {tiet} ({bat_dau:%m-%d %H:%M}) | "
              f"{r['tiet_khi'] or '—'}{r['nguyen']} | {tg[0]}{tg[1]} | {tb[0]}{tb[1]}{ghi}")
    print("\nGiả thuyết: số ví dụ khớp cục tác giả")
    for ten, v in dem.items():
        print(f"  {ten:38s} {sum(v):2d}/25 · vd 25 {'khớp' if v[-1] else 'không khớp'}")
    print(f"Số cục thượng nguyên âm độn: {sorted(cuc_thuong_nguyen_am_don())}")
    if loi:
        print(f"{loi} chỗ lệch chưa kết luận.")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

# -*- coding: utf-8 -*-
"""Phần E (ke-hoach/KE_HOACH_CA_THAT_VA_NOI_THANG.md mục E2, E4 E-f): đọc tệp ca có kết cục thật, suy giờ dương lịch từ tứ trụ sách,
so nghiêng của máy với kết cục.

    python cong_cu/ca_that.py --suy          # in các ca thiếu gio_iso: ngày dương lịch suy từ tứ trụ sách (không ghi tệp)

- `doc()` → danh sách dòng của du-lieu-kiem-thu/ca_ket_cuc_that.csv.
- `suy_ngay(tru_sach, nam_goi_y)` → các datetime (giờ Bắc Kinh, giữa giờ địa chi) có tứ trụ máy = tứ trụ sách, quét năm gợi ý ± 1
  (năm can chi của sách cho năm dương lịch; tháng giêng âm có thể rơi vào năm dương lịch sau). Không đoán khi không có hoặc có
  nhiều hơn một ngày khớp trong khoảng quét.
- `so_ket_cuc(nghieng, ket_cuc)` → 'khop' / 'nguoc' / 'khong_ket_luan' / 'bo' (kết cục không phải tốt / xấu).
"""
import argparse
import csv
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

TEP = GOC.parent / "du-lieu-kiem-thu" / "ca_ket_cuc_that.csv"
TZ_BK = timezone(timedelta(hours=8))
COT_BAT_BUOC = ("ma", "sach", "gio_iso", "gio_chinh_xac", "can_chi_gio_sach", "ket_cuc", "chac", "muc_PB", "muc_DB", "muc_MP")
KET_CUC = frozenset(("tot", "xau", "khong_tot_xau", "khong_co_ket_cuc"))
CHAC = frozenset(("ro", "mo"))
CHI_GIO = "子丑寅卯辰巳午未申酉戌亥"


def doc(tep: Path = TEP) -> list:
    with open(tep, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tru_sach(r) -> str:
    """'丁丑年甲辰月丁亥日乙巳时' → '丁丑甲辰丁亥乙巳'."""
    return re.sub(r"[年月日时\s]", "", r.get("can_chi_gio_sach") or "")


def tru_may(t: datetime) -> str:
    from kmdg.l0_lich import tu_tru
    tt = tu_tru(t)
    return tt.nam + tt.thang + tt.ngay + tt.gio


SO_HAN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def cuc_sach(r) -> tuple | None:
    """'阳1局（甲辰旬）' / '阴遁7局' / '阳遁一局（冬至上元）' → ('阳', 1); không đọc được → None."""
    m = re.search(r"([阴阳])遁?([1-9一二三四五六七八九])局", r.get("cuc_sach") or "")
    return (m.group(1), int(m.group(2)) if m.group(2).isdigit() else SO_HAN[m.group(2)]) if m else None


def cuc_may_db(t: datetime) -> tuple:
    """Cục Dương Bàn (chuyển bàn, sách TKCM / KNCM) máy lập tại t: (độn, số cục)."""
    from kmdg.duong_ban import lap_ban_tu_thoi_diem
    c = lap_ban_tu_thoi_diem(t).ban.cuc
    return c.don, c.cuc


def loi_dong(r, muc_pb, muc_db, muc_mp) -> list:
    """Lỗi cột / giá trị / mục của một dòng (E-f); rỗng = đạt. muc_*: tập mã mục hợp lệ của từng hệ."""
    loi = [f"thiếu cột {c}" for c in COT_BAT_BUOC if c not in r]
    if loi:
        return loi
    if r["ket_cuc"] not in KET_CUC:
        loi.append(f"ket_cuc lạ {r['ket_cuc']!r}")
    if r["chac"] not in CHAC:
        loi.append(f"chac lạ {r['chac']!r}")
    if len(tru_sach(r)) != 8:
        loi.append(f"tứ trụ sách không đủ 8 chữ {r['can_chi_gio_sach']!r}")
    if r["gio_iso"] and thoi_diem(r) is None:
        loi.append(f"gio_iso sai dạng {r['gio_iso']!r}")
    for cot, tap in (("muc_PB", muc_pb), ("muc_DB", muc_db), ("muc_MP", muc_mp)):
        if r[cot] and r[cot] not in tap:
            loi.append(f"{cot} {r[cot]!r} không có trong danh mục")
    return loi


def nam_cua_can_chi(cc: str, quanh: int = 1990) -> int:
    """Năm dương lịch gần `quanh` nhất có can chi năm = cc (chu kỳ 60, 1984 = 甲子)."""
    from kmdg.co_so import LUC_THAP
    i = LUC_THAP.index(cc)
    goc = 1984 + i
    return min((goc + 60 * k for k in range(-3, 4)), key=lambda n: abs(n - quanh))


def suy_ngay(tru: str, quanh: int = 1990) -> list:
    """Mọi thời điểm (giữa giờ địa chi, giờ Bắc Kinh) có tứ trụ máy = tru, quét năm can chi gần `quanh` và năm kế."""
    if len(tru) != 8:
        return []
    nam = nam_cua_can_chi(tru[:2], quanh)
    if not 1901 <= nam <= 2050:
        return []
    chi = CHI_GIO.index(tru[7])
    gio = (chi * 2) % 24            # giữa giờ: 子 → 00:00 (23–01), 丑 → 02:00…
    from kmdg.l0_lich import NgoaiPhamVi
    ra = []
    d = datetime(nam, 1, 1, tzinfo=TZ_BK)
    while d.year <= nam + 1:
        t = d.replace(hour=gio)
        try:
            if tru_may(t) == tru:
                ra.append(t)
        except NgoaiPhamVi:   # sát biên lịch máy (01/01/1901 00:00 UTC → 31/12/2051): bỏ mốc ngoài lịch, quét tiếp
            pass
        d += timedelta(days=1)
    return ra


def ngay_duy_nhat(tru: str, quanh: int = 1990) -> datetime | None:
    """Ngày suy từ tứ trụ chỉ dùng khi khớp đúng một mốc; không có hoặc nhiều mốc → None (không đoán)."""
    ds = suy_ngay(tru, quanh)
    return ds[0] if len(ds) == 1 else None


# Ca loại khỏi số đo vì vai của câu hỏi không khớp mục (anh Dũng chốt 17/12/2026, E-e câu 2 B): mã → lý do
LOAI_TRU = {"TKCM-014a": "người hỏi là người thứ ba (丁 / năm mệnh) hỏi có cưới được người đàn ông đã có vợ; mục hôn nhân chỉ "
                         "xét cặp 乙–庚 (ở ca này là chính vợ chồng kia) — vai không khớp mục (DIEU_TRA_DB_NGUOC.md)"}
# Điều người hỏi cho biết về loại việc, suy từ CÂU HỎI (không từ kết cục) — dùng khi đo (E-e câu 4 A): mã → [mã su_viec]
SU_VIEC_CA = {"TKCM-029": ["tai_chuc"],   # hỏi 省长 có lên 省委书记 không (thăng chức)
              "TKCM-032": ["tai_chuc"],   # cán bộ đang làm ở viện kiểm sát thi tuyển nội bộ lên chức phó (竞争上岗)
              "TKCM-033": ["tai_chuc"]}   # trưởng phòng tự hỏi chuyện điều chuyển công tác


def ca_do(ds: list) -> list:
    """Ca dùng để đo (E2): kết cục tốt / xấu và chắc chắn (`chac = ro`); ca `mo` và ca trong LOAI_TRU không vào số chính."""
    return [r for r in ds if r["ket_cuc"] in ("tot", "xau") and r["chac"] == "ro" and r["ma"] not in LOAI_TRU]


def thoi_diem(r) -> datetime | None:
    """gio_iso (giờ Bắc Kinh) → datetime; None khi trống."""
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", r.get("gio_iso") or "")
    return datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}:00+08:00") if m else None


def so_ket_cuc(nghieng: str, ket_cuc: str) -> str:
    if ket_cuc not in ("tot", "xau"):
        return "bo"
    if nghieng not in ("tot", "xau"):
        return "khong_ket_luan"
    return "khop" if nghieng == ket_cuc else "nguoc"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suy", action="store_true")
    a = ap.parse_args()
    if a.suy:
        for r in doc():
            if not r["gio_iso"]:
                ds = suy_ngay(tru_sach(r))
                print(r["ma"], tru_sach(r), [t.strftime("%Y-%m-%d %H:%M") for t in ds])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

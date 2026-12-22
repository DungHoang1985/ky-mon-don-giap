# -*- coding: utf-8 -*-
"""So lời đoán ứng kỳ của tác giả (du-lieu-kiem-thu/DB_ung_ky_dap_an.csv) với mốc máy L5 Dương Bàn liệt kê
(kmdg.l5_duong_ban_ung_ky). Không sửa tệp đáp án; việc đọc chữ mốc nằm ở đây.

Mỗi dòng:
  1. Đọc mốc tác giả (cột moc_du_doan) thành các đích: (tầng, can / chi / can chi) và số (cho phép số cung). Năm dương
     lịch đổi ra can chi năm; tháng âm lịch (农历六月, 腊月…) đổi ra chi tháng.
  2. Họ phép của máy ứng với cột `phep` tác giả ghi (PHEP_HO). Phép không ra mốc (nội ngoại, phục phản ngâm, khác) bỏ.
  3. Dụng thần cho máy: 年干, 月干, 日干, 时干, 值符, 值使, 天乙 và mọi ký hiệu (sao, môn, thần, can) có trong câu đoán.
  4. KHOP: mọi đích có trong mốc của họ phép; MOT_PHAN: một số đích có; LECH: không đích nào có; KHONG_SO: không đọc được
     đích (今日, 年内, 春天…), không có phép ra mốc, hoặc dòng có mã lệch (tác giả tự sửa, không phải tác giả, nghi in sai).
Bộ so chỉ đọc kết quả máy (MocDB, SoCungDB), không tự tính lại.
"""
import re
from datetime import date, datetime
from functools import lru_cache

from conftest import doc_csv

from kmdg.co_so import LUC_THAP
from kmdg.l0_lich import can_chi_ngay
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l5_duong_ban_ung_ky import moc_ung_ky
from kmdg.l5_duong_ban_yeu_to import NguCanhDB

KHOP, MOT_PHAN, LECH, KHONG_SO = "khop", "mot_phan", "lech", "khong_so"
CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
SAO = "蓬芮冲辅禽心柱任英"
MON = "休生伤杜景死惊开"
THAN = {"值符": "符", "腾蛇": "蛇", "螣蛇": "蛇", "太阴": "阴", "六合": "合", "白虎": "白", "玄武": "玄", "九地": "地", "九天": "天"}
MA_LECH_BO = ("khong_phai_tac_gia", "tac_gia_tu_sua", "in_nghi_sai")
# Họ phép của máy cho từng nhãn phép trong tệp đáp án
PHEP_HO = {
    "tuan_khong_dien_thuc": ("L5D-UK-01", "L5D-UK-08", "L5D-UK-16"),
    "xung": ("L5D-UK-01", "L5D-UK-02", "L5D-UK-08", "L5D-UK-09", "L5D-UK-10", "L5D-UK-13", "L5D-UK-15", "L5D-UK-16"),
    "hop": ("L5D-UK-01", "L5D-UK-02", "L5D-UK-13", "L5D-UK-15"),
    "duong_lenh": ("L5D-UK-04", "L5D-UK-10"),
    "truong_sinh": ("L5D-UK-04", "L5D-UK-05"),
    "canh_cach": ("L5D-UK-06",),
    "canh_thuong_ha": ("L5D-UK-07",),
    "ma_tinh": ("L5D-UK-10",),
    "can_lam": ("L5D-UK-11", "L5D-UK-12", "L5D-UK-21"),
    "truc_su_can": ("L5D-UK-11",),
    "truc_su_so_cung": ("L5D-UK-11",),
    "so_cung": ("L5D-UK-11", "L5D-UK-12"),
}
PHEP_SO = ("truc_su_so_cung", "so_cung")
THANG_AM = dict(zip(("正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二", "冬", "腊"),
                    "寅卯辰巳午未申酉戌亥子丑子丑"))
SO = dict(zip("一二两三四五六七八九十", (1, 2, 2, 3, 4, 5, 6, 7, 8, 9, 10)))

BAN_CSV = {b["ma"]: b for s in ("TKCM", "KNCM") for b in doc_csv(f"{s}_ban_vi_du.csv")}
DAP_AN_UK = doc_csv("DB_ung_ky_dap_an.csv")
DAP_AN_L3L4 = doc_csv("DB_L3L4_dap_an.csv")


def doc_so(s: str) -> set:
    """Số đếm (天, 个月, 年, 小时…) trong chữ mốc; bỏ số ngày tháng dương lịch."""
    s = re.sub(r"\d+月\d+日|\d{4}年|\d+号|\d+点", "", s)
    ra = {int(x) for x in re.findall(r"\d+", s)}
    for m in re.finditer("[一二两三四五六七八九十百]+", s):
        t = m.group(0)
        if "百" in t:
            ra.add(SO.get(t[0], 1) * 100)
        elif t == "十":
            ra.add(10)
        elif "十" in t:
            a, _, b = t.partition("十")
            ra.add((SO[a] if a else 1) * 10 + (SO[b] if b else 0))
        else:
            ra.update(SO[c] for c in t if c in SO)
    return ra


def doc_dich(s: str) -> list:
    """[(tầng, giá trị)] đọc được từ chữ mốc. Chữ trong ngoặc là lời giải thích (「寅月（1996年正月）」): chỉ đọc khi
    ngoài ngoặc không có đích nào."""
    ngoai = re.sub(r"[（(][^）)]*[）)]", "", s)
    if ngoai != s:
        ra = _doc_dich(ngoai)
        if ra or doc_so(ngoai):
            return ra
    return _doc_dich(s)


def _doc_dich(s: str) -> list:
    ra = []
    for m in re.finditer(r"(\d{4})年", s):
        ra.append(("năm", LUC_THAP[(int(m.group(1)) - 4) % 60]))
    s2 = re.sub(r"\d{4}年", "", s)
    for m in re.finditer(r"(?:农历|阴历)?(十一|十二|正|二|三|四|五|六|七|八|九|十|腊|冬)月", s2):
        if "阳历" in s2[max(0, m.start() - 3):m.start()]:
            continue
        ra.append(("tháng", THANG_AM[m.group(1)]))
    # can chi / can / chi + tầng; dạng 「寅、卯月」, 「辰日或巳日」, 「戌、亥月、日」
    for m in re.finditer(f"((?:[{CAN}]?[{CHI}]|[{CAN}])(?:[、或和至]?(?:[{CAN}]?[{CHI}]|[{CAN}]))*)([年月日时])?", s2):
        nhom, tang = m.group(1), m.group(2)
        sau = s2[m.end():m.end() + 2]
        if not tang and sau[:1] == "、" and sau[1:2] in "年月日时":
            tang = sau[1]
        if not tang and re.search(r"日[（(]?$", s2[:m.start()]):
            tang = "日"
        if not tang:
            continue
        for x in re.findall(f"[{CAN}]?[{CHI}]|[{CAN}]", nhom):
            ra.append(({"年": "năm", "月": "tháng", "日": "ngày", "时": "giờ"}[tang], x))
    return list(dict.fromkeys(ra))


def ky_hieu(cau: str) -> list:
    """Ký hiệu trong câu đoán dùng làm dụng thần thêm."""
    ra = [f"sao:{x}" for x in SAO if f"天{x}" in cau]
    ra += [f"mon:{x}" for x in MON if f"{x}门" in cau]
    ra += [f"than:{v}" for k, v in THAN.items() if k in cau and k != "值符"]
    ra += [f"dia_can:{x}" for x in CAN if x != "甲" and f"地盘{x}" in cau]
    ra += [f"can:{x}" for x in CAN if x != "甲" and re.search(f"(?<!地盘){x}(?![{CHI}])", cau)]
    ra += [f"cung:{x}" for x in re.findall(r"([1-9])宫", cau)]
    return list(dict.fromkeys(ra))


def nam_menh_cua(ma_ban: str) -> tuple:
    """Can 年命 tác giả ghi cho bàn (dòng 年命 của DB_L3L4_dap_an.csv); tệp bàn không có năm sinh."""
    ra = []
    for r in DAP_AN_L3L4:
        if r["ban"] == ma_ban and r["trang_thai"] == "年命":
            m = re.search(f"年命.*?([{CAN}])", r["doi_tuong"])
            if m and m.group(1) != "甲":
                ra.append(f"can:{m.group(1)}")
    return tuple(dict.fromkeys(ra))


def khop_gia_tri(dich: str, moc: str) -> bool:
    if dich == moc:
        return True
    if len(moc) == 2:          # máy ra can chi
        return len(dich) == 1 and dich in moc
    return moc in dich         # máy ra can hoặc chi; đích là can chi chứa nó


def gio_lap(s: str) -> datetime | None:
    """Giờ lập bàn ở cột cong_lich (dạng 「1996-03-16 16:00~」, có khi chỉ có ngày); None nếu không có."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?: (\d{1,2}):(\d{2}))?", s or "")
    if not m:
        return None
    return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4) or 0), int(m.group(5) or 0))


@lru_cache(maxsize=None)
def ung_ky_cua(ma_ban: str, them: tuple):
    b = BAN_CSV[ma_ban]
    ban = lap_ban(b["don"], int(b["cuc"]), b["gio"])
    goc = gio_lap(b["cong_lich"])
    nc = NguCanhDB(ban, b["nam"] or None, b["thang"] or None, b["ngay"] or None, thoi_diem=goc)
    dt = ("年干", "月干", "日干", "时干", "值符", "值使", "天乙") + nam_menh_cua(ma_ban) + them
    return nc, moc_ung_ky(nc, tuple(y for y in dt if (y not in ("年干", "月干", "日干") or nc.tru(
        {"年干": "nam", "月干": "thang", "日干": "ngay"}[y]))))


def so_dong(r: dict) -> tuple:
    """(kết quả, ghi chú, chi tiết) của một dòng đáp án ứng kỳ."""
    if r["ma_lech"] in MA_LECH_BO:
        return KHONG_SO, f"mã lệch {r['ma_lech']}", {}
    phep = [p for p in r["phep"].split(";") if p in PHEP_HO]
    if not phep:
        return KHONG_SO, "không có phép ra mốc (nội ngoại, phục phản ngâm, khác)", {}
    nc, uk = ung_ky_cua(r["ban"], tuple(ky_hieu(r["cau_du_doan"])))
    ho = {m for p in phep for m in PHEP_HO[p]}
    may = [m for m in uk.moc if m.ma in ho]
    dich = doc_dich(r["moc_du_doan"])
    so = doc_so(r["moc_du_doan"]) if any(p in PHEP_SO for p in phep) else set()
    if not dich and not so:
        return KHONG_SO, "chữ mốc không đọc ra can, chi, số", {}
    trung, truot = [], []
    for tang, x in dich:
        (trung if any(khop_gia_tri(x, m.moc) for m in may) else truot).append(f"{tang}:{x}")
    so_may = {n for s in uk.so_cung if s.ma in ho for n in s.so}
    for n in so:
        (trung if n in so_may else truot).append(f"số:{n}")
    ct = {"trung": trung, "truot": truot, "ho": sorted(ho)}
    if not truot:
        return KHOP, "", ct
    if trung:
        return MOT_PHAN, "", ct
    return LECH, "", ct


def ngay_that(s: str) -> date | None:
    m = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日", s)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def lan_ke_tiep_trung(r: dict) -> bool | None:
    """Có mốc tầng ngày nào của họ phép tác giả dùng mà lần gặp kế tiếp đúng ngày thật không (chỉ báo số).
    None: không đối chiếu được (không có ngày thật, không có ngày lập bàn)."""
    b = BAN_CSV[r["ban"]]
    d = ngay_that(r["ngay_that"])
    if not d or not gio_lap(b["cong_lich"]):
        return None
    phep = [p for p in r["phep"].split(";") if p in PHEP_HO]
    if not phep:
        return None
    _, uk = ung_ky_cua(r["ban"], tuple(ky_hieu(r["cau_du_doan"])))
    ho = {m for p in phep for m in PHEP_HO[p]}
    assert can_chi_ngay(d)  # ngày thật đọc được
    return any(m.ngay_duong_lich == d.isoformat() for m in uk.moc if m.ma in ho and m.tang == "ngày")

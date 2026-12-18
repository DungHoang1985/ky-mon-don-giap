"""Dò bản OCR hai sách TKCM, KNCM tìm câu tứ trụ dạng 「X年X月X日X时…局」
chưa có trong bảng bàn ví dụ (`du-lieu-kiem-thu/<SÁCH>_ban_vi_du.csv`).

Chỉ BÁO danh sách bàn nghi sót; không thêm bàn. Lý do có script này: lượt số hóa 2b
từng sót bàn KNCM-118 (BAN_GIAO phiên 11/11/2026 (3), mục Vấn đề mở).

Cách so: một câu tứ trụ trong sách coi là "đã có" khi bảng bàn có một bàn trùng
trụ ngày + trụ giờ (và trùng độn + cục nếu câu sách có nêu; trùng năm, tháng nếu cả
hai bên có). Câu không khớp bàn nào → nghi sót, xếp 3 mức:
  A  đủ 4 trụ + cục, không bàn nào trùng ngày giờ;
  B  chỉ có ngày + giờ + cục, không bàn nào trùng;
  C  trùng ngày giờ nhưng khác độn / cục / năm / tháng (có thể OCR sai, có thể bàn khác).

Chạy:  python ma-nguon/cong_cu/do_ban_sot.py [--csv tệp_ra.csv]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
SO_HAN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
# Chữ OCR hay nhầm (BAN_GIAO phiên 11/11 (2), (3)).
NHAM_CAN = {"王": "壬", "已": "己", "巳": "己", "任": "壬", "葵": "癸", "西": "丙", "内": "丙", "芮": "丙", "幸": "辛", "皮": "戊", "戌": "戊"}
NHAM_CHI = {"已": "巳", "己": "巳", "成": "戌", "戍": "戌", "卵": "卯", "末": "未", "牛": "午", "干": "午",
            "西": "酉", "中": "申", "于": "子", "反": "辰", "实": "寅", "巴": "巳"}
_C = "[" + CAN + "".join(NHAM_CAN) + "]"
_Z = "[" + CHI + "".join(NHAM_CHI) + "]"
_TRU = f"({_C})\\s*({_Z})"
_KE = r"[^。；\n]{0,8}?"          # chữ chen giữa hai trụ (dấu phẩy, 「年」…)
_CUC = r"[^。\n]{0,40}?(阴|阳)\s*遁?\s*([一二三四五六七八九1-9])\s*局"
RE_4 = re.compile(f"{_TRU}\\s*年{_KE}{_TRU}\\s*月{_KE}{_TRU}\\s*日{_KE}{_TRU}\\s*时(?:{_CUC})?")
RE_2 = re.compile(f"{_TRU}\\s*日{_KE}{_TRU}\\s*时{_CUC}")
RE_TRANG = re.compile(r"<!--\s*(\w+)\s*\|\s*trang-pdf\s+(\d+)")


def _tru(c: str, z: str) -> str | None:
    c = NHAM_CAN.get(c, c) if c not in CAN else c
    z = NHAM_CHI.get(z, z) if z not in CHI else z
    if c not in CAN or z not in CHI:
        return None
    if CAN.index(c) % 2 != CHI.index(z) % 2:      # can chi phải cùng âm dương
        return None
    return c + z


def doc_trang(sach: str) -> list[tuple[int, str]]:
    """Trả [(tr_pdf, chữ của trang)] từ bản OCR."""
    van = (GOC / "van-ban-sach" / sach / f"{sach}.md").read_text(encoding="utf-8")
    trang: list[tuple[int, str]] = []
    vt = [(m.start(), m.end(), int(m.group(2))) for m in RE_TRANG.finditer(van)]
    for i, (_, cuoi, so) in enumerate(vt):
        ket = vt[i + 1][0] if i + 1 < len(vt) else len(van)
        trang.append((so, van[cuoi:ket]))
    return trang


def tim_cau(sach: str) -> list[dict]:
    """Mọi câu tứ trụ (đủ 4 trụ, hoặc ngày + giờ + cục) trong bản OCR."""
    ra = []
    for so, chu in doc_trang(sach):
        da = []                                    # khoảng đã bắt bằng mẫu 4 trụ
        for m in RE_4.finditer(chu):
            g = m.groups()
            tru = [_tru(g[i], g[i + 1]) for i in (0, 2, 4, 6)]
            if None in tru[2:]:
                continue
            da.append((m.start(), m.end()))
            ra.append(dict(sach=sach, tr_pdf=so, nam=tru[0] or "?", thang=tru[1] or "?", ngay=tru[2],
                           gio=tru[3], don=g[8] or "", cuc=_so(g[9]), cau=_gon(m.group(0)), du4=True))
        for m in RE_2.finditer(chu):
            if any(a <= m.start() < b for a, b in da):
                continue
            g = m.groups()
            ngay, gio = _tru(g[0], g[1]), _tru(g[2], g[3])
            if not ngay or not gio:
                continue
            ra.append(dict(sach=sach, tr_pdf=so, nam="", thang="", ngay=ngay, gio=gio, don=g[4],
                           cuc=_so(g[5]), cau=_gon(m.group(0)), du4=False))
    return ra


def _so(s: str | None) -> str:
    if not s:
        return ""
    return str(SO_HAN.get(s, s))


def _gon(s: str) -> str:
    return re.sub(r"\s+", "", s)


def doc_ban(sach: str) -> list[dict]:
    with open(GOC / "du-lieu-kiem-thu" / f"{sach}_ban_vi_du.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def xep(cau: dict, ban: list[dict]) -> tuple[str, str]:
    """Trả (mức, lý do). Mức '' = đã có trong bảng bàn."""
    cung_gio = [b for b in ban if b["ngay"] == cau["ngay"] and b["gio"] == cau["gio"]]
    if not cung_gio:
        return ("A" if cau["du4"] else "B"), "không bàn nào trùng trụ ngày + trụ giờ"
    lech = []
    for b in cung_gio:
        khac = []
        if cau["don"] and b["don"] and cau["don"] != b["don"]:
            khac.append(f"độn sách {cau['don']} / bàn {b['don']}")
        if cau["cuc"] and b["cuc"] and cau["cuc"] != b["cuc"]:
            khac.append(f"cục sách {cau['cuc']} / bàn {b['cuc']}")
        for k, ten in (("nam", "năm"), ("thang", "tháng")):
            if cau[k] and cau[k] != "?" and b[k] and cau[k] != b[k]:
                khac.append(f"{ten} sách {cau[k]} / bàn {b[k]}")
        if not khac:
            return "", b["ma"]
        lech.append(f"{b['ma']} (tr.pdf {b['tr_pdf']}): " + ", ".join(khac))
    return "C", "trùng ngày giờ nhưng khác — " + "; ".join(lech)


def do(sach: str) -> tuple[list[dict], int]:
    ban = doc_ban(sach)
    cau = tim_cau(sach)
    nghi, thay = [], set()
    for c in cau:
        muc, ly_do = xep(c, ban)
        if not muc:
            continue
        khoa = (c["nam"], c["thang"], c["ngay"], c["gio"], c["don"], c["cuc"], muc)
        if khoa in thay:                          # cùng một bàn được nhắc lại nhiều lần
            for n in nghi:
                if n["_khoa"] == khoa and c["tr_pdf"] not in n["trang_khac"] and c["tr_pdf"] != n["tr_pdf"]:
                    n["trang_khac"].append(c["tr_pdf"])
            continue
        thay.add(khoa)
        gan = min(ban, key=lambda b: abs(int(b["tr_pdf"]) - c["tr_pdf"]))
        nghi.append(dict(c, muc=muc, ly_do=ly_do, ban_gan=f"{gan['ma']} (tr.pdf {gan['tr_pdf']})",
                         trang_khac=[], _khoa=khoa))
    return nghi, len(cau)


COT = ["sach", "muc", "tr_pdf", "trang_khac", "nam", "thang", "ngay", "gio", "don", "cuc", "ly_do", "ban_gan", "cau"]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--csv", help="ghi danh sách ra tệp CSV")
    a = p.parse_args(argv)
    tat = []
    for sach in ("TKCM", "KNCM"):
        nghi, tong = do(sach)
        dem = {m: sum(1 for n in nghi if n["muc"] == m) for m in "ABC"}
        print(f"{sach}: {tong} câu tứ trụ trong bản OCR; nghi sót A {dem['A']} · B {dem['B']} · C {dem['C']}")
        for n in sorted(nghi, key=lambda n: (n["muc"], n["tr_pdf"])):
            n["trang_khac"] = " ".join(map(str, n["trang_khac"]))
            print(f"  [{n['muc']}] tr.pdf {n['tr_pdf']}"
                  + (f" (+{n['trang_khac']})" if n["trang_khac"] else "")
                  + f" · {n['nam']} {n['thang']} {n['ngay']} {n['gio']} {n['don']}{n['cuc']}"
                  + f" · {n['ly_do']} · gần {n['ban_gan']}\n        「{n['cau'][:90]}」")
            tat.append(n)
    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COT, extrasaction="ignore")
            w.writeheader()
            w.writerows(tat)
        print("Đã ghi", a.csv)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

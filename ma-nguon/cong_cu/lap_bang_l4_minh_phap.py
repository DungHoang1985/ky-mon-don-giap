# -*- coding: utf-8 -*-
"""Sinh kmdg/l4_minh_phap_bang.py: các bảng lớp người giảng MP-TXL dùng ở L4b Minh Pháp (lượt L4b, 06/12/2026).

Nguồn (chép tay từ ảnh trang ở lượt 0a, 06/12/2026; không lấy từ OCR):
- du-lieu-kiem-thu/MP_TXL_81_bien_can.csv     81 遍干 (MP-TXL tr.pdf 69–74): tên, 门宫和义, 门宫迫制, 吉 / 凶格
- du-lieu-kiem-thu/MP_TXL_81_chu_du.csv       81 周游 (tr.pdf 75–79): tên, 阐微, 吉 / 凶格, 增补
- du-lieu-kiem-thu/MP_TXL_ky_cach_luc_than.csv 9 tên 守门格, 九遁 / 三道 / 三诈 / 五假 (tr.pdf 66–67)
`kmdg` không đọc tệp lúc chạy (GHEP_WEB_TRACH_NHAT mục 3 điều 5) nên bảng được chép thành mô-đun Python.

    python cong_cu/lap_bang_l4_minh_phap.py          # ghi lại kmdg/l4_minh_phap_bang.py
    python cong_cu/lap_bang_l4_minh_phap.py --kiem   # chỉ kiểm, lệch thì thoát mã 1
"""
import argparse
import csv
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
DL = GOC / "du-lieu-kiem-thu"
DICH = GOC / "ma-nguon" / "kmdg" / "l4_minh_phap_bang.py"
CUNG = {"坎": 1, "坤": 2, "震": 3, "巽": 4, "中": 5, "乾": 6, "兑": 7, "艮": 8, "离": 9}
CAP = {"火茹格": "丙丁", "合水格": "丙辛"}  # tên nhóm cặp can trong bảng tr.pdf 66–67 (= bảng 结构归纳 tr.pdf 68)
THAN = {"三隐宫": "阴合地", "九天": "天", "太阴": "阴", "九地": "地", "六合": "合"}  # mã cửu thần của co_so.CUU_THAN
DAU = '''# -*- coding: utf-8 -*-
"""BẢN CHÉP SINH TỰ ĐỘNG — không sửa tay. Sinh bởi cong_cu/lap_bang_l4_minh_phap.py từ du-lieu-kiem-thu/MP_TXL_*.csv
(chép tay từ ảnh trang MP-TXL, lượt 0a 06/12/2026). Lớp người giảng 2024 (KE_HOACH_L4_L5_MINH_PHAP P1).

BIEN_CAN[(can thiên, can địa)] = (tên, 门宫和义, 门宫迫制, 吉格 / 凶格, tr.pdf)   — 81 遍干, tr.pdf 69–74
CHU_DU[(can thiên, cung)]     = (tên, 阐微, 吉格 / 凶格, 增补, tr.pdf)            — 81 周游, tr.pdf 75–79
THU_MON[can địa cung Trực Sử] = (tên, lời)                                         — 9 守门格, tr.pdf 66
DON_GIA = ((nhóm, tên, cặp can, môn, mã thần, lời), …)                              — 九遁 / 三道 / 五假, tr.pdf 66–67
TAM_TRA = ((tên, mã thần, lời), …)                                                  — 三诈 (吉门 + 三奇 + thần), tr.pdf 66–67
Cặp can "丙丁" = 火茹格 (丙+丁, 丁+丙), "丙辛" = 合水格; mã thần theo co_so.CUU_THAN (阴 太阴, 合 六合, 地 九地, 天 九天).
"""
'''


def doc(ten):
    with (DL / ten).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def noi_dung() -> str:
    bc = {(r["can_thien"], r["can_dia"]): (r["ten"], r["mon_cung_hoa_nghia"], r["mon_cung_bach_che"], r["tinh_chat"],
                                           int(r["tr_pdf"])) for r in doc("MP_TXL_81_bien_can.csv")}
    cd = {(r["can_thien"], CUNG[r["cung"]]): (r["ten"], r["xien_vi"], r["tinh_chat"], r["tang_bo"], int(r["tr_pdf"]))
          for r in doc("MP_TXL_81_chu_du.csv")}
    ky = doc("MP_TXL_ky_cach_luc_than.csv")
    tm = {r["dieu_kien"].split("+")[1]: (r["ten"], r["y_nghia"]) for r in ky if r["nhom"] == "守门格"}
    dg, tt = [], []
    for r in ky:
        if r["nhom"] in ("九遁格", "三道格", "五假格"):
            cap, mon, than = r["dieu_kien"].split("+")
            cap = CAP.get(cap, cap.removesuffix("相逢"))
            dg.append((r["nhom"], r["ten"], cap, mon.removesuffix("门"), THAN[than], r["y_nghia"]))
        elif r["nhom"] == "三诈格":
            mon, ky3, than = r["dieu_kien"].split("+")
            assert (mon, ky3) == ("吉门", "三奇"), r
            tt.append((r["ten"], THAN[than], r["y_nghia"]))
    assert len(bc) == 81 and len(cd) == 81 and len(tm) == 9 and len(dg) == 17 and len(tt) == 3
    ra = [DAU, "BIEN_CAN = {"]
    ra += [f"    {k!r}: {v!r}," for k, v in bc.items()]
    ra += ["}", "", "CHU_DU = {"]
    ra += [f"    {k!r}: {v!r}," for k, v in cd.items()]
    ra += ["}", "", "THU_MON = {"]
    ra += [f"    {k!r}: {v!r}," for k, v in tm.items()]
    ra += ["}", "", "DON_GIA = ("]
    ra += [f"    {v!r}," for v in dg]
    ra += [")", "", "TAM_TRA = ("]
    ra += [f"    {v!r}," for v in tt]
    ra += [")", ""]
    return "\n".join(ra)


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--kiem", action="store_true")
    ns = a.parse_args(argv)
    moi = noi_dung()
    if ns.kiem:
        cu = DICH.read_text(encoding="utf-8") if DICH.exists() else ""
        print("khớp" if cu == moi else "LỆCH: chạy lại công cụ")
        return 0 if cu == moi else 1
    DICH.write_text(moi, encoding="utf-8", newline="\n")
    print("đã ghi", DICH)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

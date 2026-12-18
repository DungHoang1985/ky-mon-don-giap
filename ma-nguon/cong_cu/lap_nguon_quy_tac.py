# -*- coding: utf-8 -*-
"""Sinh kmdg/nguon_quy_tac.py: bản chụp (mã quy tắc → sách, vị trí, trang in, trạng thái) từ quy-tac/quy_tac_*.csv.

Vì sao có bản chụp: hợp đồng đầu ra (GHEP_WEB_TRACH_NHAT.md mục 3 điều 5) cấm `kmdg` đọc tệp lúc chạy, nhưng mỗi kết
luận xuất JSON phải mang sách · trang · trạng thái (điều 3). Bảng CSV vẫn là nguồn duy nhất; bản chụp chỉ là bản sao.

Chạy lại sau mỗi lần sửa bảng quy tắc:
    python cong_cu/lap_nguon_quy_tac.py          # ghi lại kmdg/nguon_quy_tac.py
    python cong_cu/lap_nguon_quy_tac.py --kiem   # chỉ kiểm, lệch thì thoát mã 1
Test tests/test_xuat_json.py::test_ban_chup_khop_csv bắt bản chụp cũ.
"""
import argparse
import csv
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
QUY_TAC = GOC / "quy-tac"
DICH = GOC / "ma-nguon" / "kmdg" / "nguon_quy_tac.py"
TEP = ["quy_tac_L0_L2.csv", "quy_tac_L3.csv", "quy_tac_L4.csv", "quy_tac_L5.csv"]
DAU = '''# -*- coding: utf-8 -*-
"""BẢN CHỤP SINH TỰ ĐỘNG — không sửa tay. Sinh bởi cong_cu/lap_nguon_quy_tac.py từ quy-tac/quy_tac_*.csv.

NGUON_QUY_TAC[mã quy tắc] = (sách, vị trí, trang in, trạng thái) đúng như cột sach, vi_tri, trang_in, trang_thai của
bảng. Dùng cho kmdg/xuat_json.py (mỗi kết luận mang nguồn) mà không đọc tệp lúc chạy.
"""

NGUON_QUY_TAC = {
'''


def doc_bang() -> dict:
    ra = {}
    for ten in TEP:
        with open(QUY_TAC / ten, encoding="utf-8-sig", newline="") as f:
            for d in csv.DictReader(f):
                if d["ma"] in ra:
                    raise ValueError(f"mã {d['ma']} lặp trong {ten}")
                ra[d["ma"]] = (d["sach"], d["vi_tri"], d["trang_in"], d["trang_thai"])
    return ra


def noi_dung(bang: dict) -> str:
    return DAU + "".join(f"    {ma!r}: {v!r},\n" for ma, v in bang.items()) + "}\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true", help="chỉ kiểm bản chụp có khớp bảng không")
    a = ap.parse_args()
    moi = noi_dung(doc_bang())
    cu = DICH.read_bytes().decode("utf-8") if DICH.exists() else ""
    if a.kiem:
        print("khớp" if cu == moi else "LỆCH: chạy lại không có --kiem")
        sys.exit(0 if cu == moi else 1)
    DICH.write_bytes(moi.encode("utf-8"))
    print(f"{len(doc_bang())} mã -> {DICH}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

# -*- coding: utf-8 -*-
"""Xuất phiếu làm việc cho lượt LL-1 (ke-hoach/KE_HOACH_LOI_LUAN.md mục 3.1, 3.3, 4): mỗi câu Phi Bàn một dòng JSON có
lời Hán, bản Việt (dịch máy), ghi chú, tên việc, vai, cờ nhóm rủi ro; mỗi mục một dòng có vai và tên việc.

Chạy: python cong_cu/xuat_phieu_nhan_cau.py <thư mục ra>  → cau.jsonl, muc.jsonl
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kmdg.danh_muc import NHOM_VIEC, TEN_VIET  # noqa: E402
from kmdg.l5_dung_than import MUC  # noqa: E402
from kmdg.ten_viet import viet  # noqa: E402


def _ma_trong(t):
    """Mọi mã câu xuất hiện trong một bộ khai (uu_tien, ket_hop, cap_nguoc, giai_cuu)."""
    ra = set()
    for x in t:
        for e in (x if isinstance(x, (tuple, list)) else (x,)):
            if isinstance(e, str) and e.startswith("DT-"):
                ra.add(e)
    return ra


def _co_huong(m):
    return any("huong" in str(v) or k in ("方", "处") for k, v in m.vai.items())


def main(ra_dir):
    ra = Path(ra_dir)
    ra.mkdir(parents=True, exist_ok=True)
    nhom_viec = {ma: n for n, ds in NHOM_VIEC.items() for ma in ds} if isinstance(NHOM_VIEC, dict) else {}
    with open(ra / "cau.jsonl", "w", encoding="utf-8") as fc, open(ra / "muc.jsonl", "w", encoding="utf-8") as fm:
        for ma_muc, m in MUC.items():
            dac_biet = _ma_trong(m.uu_tien) | _ma_trong(m.ket_hop) | _ma_trong(m.cap_nguoc) | _ma_trong(m.giai_cuu)
            fm.write(json.dumps({
                "ma": ma_muc, "ten_han": m.ten, "ten_viet": TEN_VIET.get(ma_muc, viet(m.ten)),
                "nhom_viec": nhom_viec.get(ma_muc, ""), "vai": {k: str(v) for k, v in m.vai.items()},
                "vai_viet": {k: viet(k) for k in m.vai}, "dung_than": list(m.dung_than), "chu_khach": list(m.chu_khach),
                "ta_sach": list(m.ta_sach)[:1], "co_huong": _co_huong(m), "khoa": m.khoa, "khoa_viet": viet(m.khoa),
                "ghi_chu": m.ghi_chu, "trang": m.trang, "so_cau": len(m.cau)}, ensure_ascii=False) + "\n")
            for c in m.cau:
                dk = str(c.dk)
                rui_ro = []
                if m.chu_khach or m.ta_sach or "主" in m.vai or "客" in m.vai:
                    rui_ro.append("chu_khach")
                if c.ma in dac_biet:
                    rui_ro.append("cap_dac_biet")
                if _co_huong(m):
                    rui_ro.append("co_huong")
                fc.write(json.dumps({
                    "ma": c.ma, "muc": ma_muc, "ten_viec": TEN_VIET.get(ma_muc, viet(m.ten)), "loi": c.loi,
                    "loi_viet": viet(c.loi), "khoa": c.khoa, "ghi_chu": c.ghi_chu, "dk": dk[:400], "trang": c.trang,
                    "chua_ho_tro": "chua_ho_tro" in dk or "chua_co_nguon" in dk, "rui_ro": rui_ro},
                    ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])

# -*- coding: utf-8 -*-
"""Phiếu lượt LL-1 cho Dương Bàn (TKCM, mã `chuyen_ban`) và Minh Pháp: mỗi mục một dòng JSON gồm thông tin mục, vai, và
mọi câu (Dương Bàn: `CauDB`; Minh Pháp: mỗi khóa "mã:nhãn" của `CAU`, kèm dòng bảng quy tắc và lời / giải mẫu thu từ các bàn
chạy thử). Đầu vào cho lô API `lo/ll1-nhan-db-mp`.

Chạy: python cong_cu/xuat_phieu_db_mp.py <tệp ra .jsonl>
"""
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kmdg.l5_duong_ban_dung_than import MUC as MUC_DB  # noqa: E402
from kmdg.l5_minh_phap_dung_than import CAU as CAU_MP, CHUA_HO_TRO, MUC as MUC_MP  # noqa: E402
from kmdg.minh_phap import luan_doan_muc_tu_thoi_diem as ld_mp  # noqa: E402
from kmdg.ten_viet import viet  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
VN = timezone(timedelta(hours=7))
LUC_GIAP = [a + b for a, b in zip("甲乙丙丁戊己庚辛壬癸" * 6, "子丑寅卯辰巳午未申酉戌亥" * 5)]


def _quy_tac():
    with open(GOC / "quy-tac" / "quy_tac_L5.csv", encoding="utf-8", newline="") as f:
        return {r["ma"]: r for r in csv.DictReader(f)}


def _mau_mp():
    """Khóa "mã:nhãn" → (lời, giải) mẫu đầu tiên gặp, chạy 96 thời điểm × mọi mục × năm mệnh xoay vòng."""
    mau = {}
    t0 = datetime(2026, 1, 3, 1, 0, tzinfo=VN)
    for i in range(96):
        t = t0 + timedelta(hours=91 * i)
        for j, ma in enumerate(MUC_MP):
            cp = (1, 2, 3, 4, 6, 7, 8, 9)[(i + j) % 8]
            _, ld = ld_mp(t, ma, nien_menh=LUC_GIAP[(i * 7 + j) % 60], cung_phuong=cp)
            for c in ld.cau:
                mau.setdefault(c.cau, (c.loi, c.giai))
    return mau


def main(ra):
    qt = _quy_tac()
    with open(ra, "w", encoding="utf-8") as f:
        for ma, m in MUC_DB.items():
            f.write(json.dumps({
                "id": ma.replace("-", "_"), "he": "duong_ban", "sach": "Thần Kỳ Chi Môn (TKCM)", "ma": ma, "ten_han": m.ten,
                "ten_viet": m.ten_viet, "vai": {k: [str(x) for x in v] for k, v in m.vai.items()},
                "vai_chon": {k: str(v) for k, v in m.vai_chon.items()}, "dung_than": list(m.dung_than), "khoa": m.khoa,
                "ghi_chu": m.ghi_chu, "nguon": m.nguon,
                "cau": [{"khoa_cau": c.ma, "loi": c.loi, "loi_viet": viet(c.loi), "khoa": c.khoa, "dieu_kien": str(c.dk)[:300],
                         "ghi_chu": c.ghi_chu[:300], "trang": c.trang} for c in m.cau]}, ensure_ascii=False) + "\n")
        mau = _mau_mp()
        for ma, m in MUC_MP.items():
            cau = []
            for k in m.cau:
                r = qt.get(k, {})
                for nhan in CAU_MP.get(k, ()):
                    khoa = f"{k}:{nhan}"
                    loi, giai = mau.get(khoa, ("", ""))
                    cau.append({"khoa_cau": khoa, "nhan": nhan, "nhan_viet": viet(nhan), "noi_dung_quy_tac": r.get("noi_dung", ""),
                                "nguyen_van": r.get("khoa_tra", ""), "sach": r.get("sach", ""), "vi_tri": r.get("vi_tri", ""),
                                "loi_mau": loi, "giai_mau": giai, "chua_ho_tro": CHUA_HO_TRO.get(k, "")})
            f.write(json.dumps({
                "id": ma.replace("-", "_"), "he": "minh_phap", "sach": "Kỳ Môn Độn Giáp Minh Pháp (MP-LD); người giảng MP-TXL; "
                "Kỳ Môn Xu Yếu (XY-H)", "ma": ma, "ten_han": m.ten, "ten_viet": m.ten_viet,
                "vai": {v: y for v, y in m.dung}, "can_menh": m.can_menh, "ghi_chu": m.ghi_chu, "cau": cau},
                ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])

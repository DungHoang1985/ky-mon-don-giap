# -*- coding: utf-8 -*-
"""Sinh `kmdg/nhan_cau_bang.py` từ ba bảng gốc (lượt LL-1, ke-hoach/KE_HOACH_LOI_LUAN.md mục 3.1, 3.3, 4):
- quy-tac/nhan_cau_l5.csv          ma,tinh_chat,phia,muc_do,nghia_viet,can_cu
- quy-tac/ten_vai_loi_thuong.csv   ma_muc,vai,ten,can_cu
- quy-tac/che_do_huong.csv         ma_muc,che_do,ly_do
- quy-tac/cho_dien_l5.csv          ma,cho_dien,ghi_chu (LL-3: câu chỉ chỗ / lúc / số mà máy chưa tự điền)

Engine không đọc tệp lúc chạy (GHEP_WEB_TRACH_NHAT.md mục 2 điều 5) nên bảng được sinh thành mã. Sửa bảng gốc rồi chạy lại:
    python cong_cu/sinh_nhan_cau.py
test_nhan_cau.py::test_bang_ma_khop_csv chặn khi quên.
"""
import csv
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
QT = GOC / "quy-tac"
RA = GOC / "ma-nguon" / "kmdg" / "nhan_cau_bang.py"


def doc(ten):
    with open(QT / ten, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def bang_tu_csv():
    nhan = {r["ma"]: (r["tinh_chat"], r["phia"], r["muc_do"], r["nghia_viet"]) for r in doc("nhan_cau_l5.csv")}
    vai = {(r["ma_muc"], r["vai"]): r["ten"] for r in doc("ten_vai_loi_thuong.csv")}
    huong = {r["ma_muc"]: r["che_do"] for r in doc("che_do_huong.csv")}
    chua_chac = {r["ma"] for r in doc("nhan_cau_l5.csv") if r["can_cu"].startswith("chua_chac")}
    cho_dien = {r["ma"]: tuple(r["cho_dien"].split()) for r in doc("cho_dien_l5.csv")}
    return nhan, vai, huong, chua_chac, cho_dien


def van_ban(nhan, vai, huong, chua_chac, cho_dien):
    d = ['# -*- coding: utf-8 -*-',
         '"""SINH TỰ ĐỘNG bởi cong_cu/sinh_nhan_cau.py từ quy-tac/nhan_cau_l5.csv, ten_vai_loi_thuong.csv, che_do_huong.csv, '
         'cho_dien_l5.csv.',
         'Không sửa tay. Nghĩa các cột: ke-hoach/KE_HOACH_LOI_LUAN.md mục 3.1 (nhãn câu), 3.3 (tên vai lời thường), 4 (chế độ hướng)."""',
         '', '# mã câu → (tinh_chat, phia, muc_do, nghia_viet)', 'NHAN_CAU = {']
    d += [f"    {k!r}: {v!r}," for k, v in sorted(nhan.items())]
    d += ['}', '', '# (mã mục, vai) → tên lời thường', 'TEN_VAI = {']
    d += [f"    {k!r}: {v!r}," for k, v in sorted(vai.items())]
    d += ['}', '', '# mã mục → "sach" | "phuong_sach" | "xuat_hanh" | "khong"', 'CHE_DO_HUONG = {']
    d += [f"    {k!r}: {v!r}," for k, v in sorted(huong.items())]
    d += ['}', '', '# mã câu có cột can_cu bắt đầu "chua_chac:" (nghĩa / tốt xấu chưa chắc; lời luận LL-2 không dùng ở tầng 1)',
          'CHUA_CHAC = frozenset((']
    d += [f"    {k!r}," for k in sorted(chua_chac)]
    d += ['))', '', '# mã câu → chỗ máy chưa tự điền: "noi" (phương / nơi), "luc" (thời điểm), "so" (số) — cờ `may_chua_dien` (LL-3)',
          'CHO_DIEN = {']
    d += [f"    {k!r}: {v!r}," for k, v in sorted(cho_dien.items())]
    d += ['}', '']
    return "\n".join(d)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    RA.write_bytes(van_ban(*bang_tu_csv()).encode("utf-8"))
    print("đã ghi", RA)


if __name__ == "__main__":
    sys.exit(main())

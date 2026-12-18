# -*- coding: utf-8 -*-
"""Áp kết quả kiểm độc lập LL-1 vào bảng gốc (Claude chọn sau kiểm; lý do ở bao-cao/luot-ll1/XU-LY.md):
- ket_qua_A.csv, ket_qua_B.csv → quy-tac/nhan_cau_l5.csv: nhận mọi đề xuất, TRỪ (a) mọi đổi ở mục kiện tụng DT-CS/DL/ZT/GS/BZ
  (giữ `trung` + nêu rõ bên trong nghĩa; sách không định chủ khách) ngoại lệ DT-BZ-04 「官恕不责」; (b) đổi `phia` của DT-GO-01;
  (c) mục DT-KJ, DT-ZJ: thay cả mục bằng gan_lai_kj_zj.csv (gán lại toàn mục).
- ket_qua_vai_huong.csv → ten_vai_loi_thuong.csv, che_do_huong.csv: nhận mọi đề xuất, trừ 原告 (đặt "nguyên đơn", không phải "bạn");
  thêm chế độ `phuong_sach` cho các mục bàn tự chỉ phương (PHUONG_SACH).
Chạy lại được (đọc bảng hiện tại, ghi đè)."""
import csv
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parents[2]
QT, KIEM = GOC / "quy-tac", GOC / "bao-cao" / "luot-ll1" / "kiem"
KIEN = ("DT-CS-", "DT-DL-", "DT-ZT-", "DT-GS-", "DT-BZ-")
PHUONG_SACH = ("DT-LX", "DT-ZS", "DT-NB", "DT-HF", "DT-BT", "DT-ZB", "DT-ZN", "DT-ZQ", "DT-ZM", "DT-NY", "DT-CF", "DT-BN", "DT-QC")


def doc(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def ghi(p, hang, cot):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cot, quoting=csv.QUOTE_ALL, lineterminator="\n")
        w.writeheader()
        w.writerows(hang)


def nhan():
    p = QT / "nhan_cau_l5.csv"
    hang = doc(p)
    theo = {r["ma"]: r for r in hang}
    nhan_dung, bo = 0, []
    for ten in ("ket_qua_A.csv", "ket_qua_B.csv"):
        for s in doc(KIEM / ten):
            ma, tr = s["ma"], s["truong"]
            if ma.startswith(("DT-KJ-", "DT-ZJ-")):
                continue
            if (ma.startswith(KIEN) and ma != "DT-BZ-04") or (ma == "DT-GO-01" and tr == "phia"):
                bo.append((ma, tr))
                continue
            if ma in theo and tr in theo[ma] and s["de_xuat"].strip():
                theo[ma][tr] = s["de_xuat"].strip()
                nhan_dung += 1
    lai = KIEM / "gan_lai_kj_zj.csv"
    so_lai = 0
    if lai.exists():
        for r in doc(lai):
            if r["ma"] in theo:
                theo[r["ma"]].update({k: r[k].strip() for k in ("tinh_chat", "phia", "muc_do", "nghia_viet", "can_cu")})
                so_lai += 1
    ghi(p, hang, list(hang[0].keys()))
    print("nhãn câu: nhận", nhan_dung, "· bỏ", len(bo), "· gán lại KJ/ZJ", so_lai)


def vai_huong():
    sua = doc(KIEM / "ket_qua_vai_huong.csv")
    pv, ph = QT / "ten_vai_loi_thuong.csv", QT / "che_do_huong.csv"
    vai, huong = doc(pv), doc(ph)
    tv = {(r["ma_muc"], r["vai"]): r for r in vai}
    th = {r["ma_muc"]: r for r in huong}
    n = 0
    for s in sua:
        if s["bang"] == "ten_vai":
            ma, _, v = s["khoa"].partition("|")
            if v == "原告":
                continue
            if (ma, v) in tv and s["de_xuat"].strip():
                tv[(ma, v)]["ten"] = s["de_xuat"].strip()
                n += 1
        elif s["bang"] == "che_do" and s["khoa"] in th and s["de_xuat"].strip():
            th[s["khoa"]]["che_do"] = s["de_xuat"].strip()
            n += 1
    for (ma, v), r in tv.items():
        if v == "原告":
            r["ten"] = "nguyên đơn"
        if v == "被告":
            r["ten"] = "bị đơn"
    for ma in PHUONG_SACH:
        th[ma]["che_do"] = "phuong_sach"
        th[ma]["ly_do"] = "Bàn tự chỉ phương cần tìm / cần đi (kiểm độc lập 08/12/2026): web hiện phương sách chỉ. " + th[ma]["ly_do"]
    ghi(pv, vai, list(vai[0].keys()))
    ghi(ph, huong, list(huong[0].keys()))
    print("vai / hướng: nhận", n)


if __name__ == "__main__":
    nhan()
    vai_huong()

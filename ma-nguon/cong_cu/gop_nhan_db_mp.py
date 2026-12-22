# -*- coding: utf-8 -*-
"""Gộp kết quả lô `lo/ll1-nhan-db-mp` (nhãn câu, tên vai, chế độ hướng của Dương Bàn và Minh Pháp) vào ba bảng gốc
quy-tac/nhan_cau_l5.csv, ten_vai_loi_thuong.csv, che_do_huong.csv (lượt LL-1). Dòng Phi Bàn (DT-) giữ nguyên; dòng
Dương Bàn / Minh Pháp cũ bị thay bằng kết quả lô. Sửa tay sau kiểm (nếu có) đặt ở bao-cao/luot-ll1/kiem/sua_db_mp.csv
(cột bang,khoa,cot,gia_tri) và được áp sau cùng.

Khóa câu Minh Pháp "quy tắc:nhãn" có thể dùng chung cho nhiều mục: giữ nhãn của mục gặp trước, in danh sách khóa mà hai
mục gán tính chất khác nhau để soát.

Chạy: python cong_cu/gop_nhan_db_mp.py  rồi  python cong_cu/sinh_nhan_cau.py
"""
import csv
import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
QT = GOC / "quy-tac"
LO = GOC / "lo" / "ll1-nhan-db-mp" / "xong.jsonl"
SUA = GOC / "bao-cao" / "luot-ll1" / "kiem" / "sua_db_mp.csv"
COT = {"nhan_cau_l5.csv": ["ma", "tinh_chat", "phia", "muc_do", "nghia_viet", "can_cu"],
       "ten_vai_loi_thuong.csv": ["ma_muc", "vai", "ten", "can_cu"],
       "che_do_huong.csv": ["ma_muc", "che_do", "ly_do"]}


def doc(ten):
    with open(QT / ten, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ghi(ten, dong):
    with open(QT / ten, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT[ten], quoting=csv.QUOTE_ALL, lineterminator="\n")
        w.writeheader()
        w.writerows(dong)


def la_pb(ma: str) -> bool:
    return ma.startswith("DT-")


def main():
    viec = [json.loads(l) for l in open(LO, encoding="utf-8")]
    nhan, vai, huong, lech = {}, [], [], []
    for v in sorted(viec, key=lambda x: x["id"]):
        ma_muc = v["id"].replace("_", "-", 1)
        kq = v["ket_qua"]
        for c in kq["cau"]:
            r = {"ma": c["khoa_cau"], "tinh_chat": c["tinh_chat"], "phia": c["phia"], "muc_do": c["muc_do"],
                 "nghia_viet": c["nghia_viet"], "can_cu": c["can_cu"]}
            if r["ma"] in nhan:
                if nhan[r["ma"]]["tinh_chat"] != r["tinh_chat"]:
                    lech.append((r["ma"], nhan[r["ma"]]["tinh_chat"], ma_muc, r["tinh_chat"]))
                continue
            nhan[r["ma"]] = r
        vai += [{"ma_muc": ma_muc, "vai": x["vai"], "ten": x["ten"], "can_cu": x["can_cu"]} for x in kq["vai"]]
        huong.append({"ma_muc": ma_muc, "che_do": kq["che_do_huong"], "ly_do": kq["ly_do_huong"]})
    bang = {"nhan_cau_l5.csv": [r for r in doc("nhan_cau_l5.csv") if la_pb(r["ma"])] + list(nhan.values()),
            "ten_vai_loi_thuong.csv": [r for r in doc("ten_vai_loi_thuong.csv") if la_pb(r["ma_muc"])] + vai,
            "che_do_huong.csv": [r for r in doc("che_do_huong.csv") if la_pb(r["ma_muc"])] + huong}
    if SUA.exists():
        for s in csv.DictReader(open(SUA, encoding="utf-8", newline="")):
            khoa = s["khoa"].split("|")
            ten_khoa = COT[s["bang"]][:len(khoa)]
            hit = [r for r in bang[s["bang"]] if [r[k] for k in ten_khoa] == khoa]
            if len(hit) != 1:
                print("SỬA KHÔNG KHỚP:", dict(s))
                return 1
            hit[0][s["cot"]] = s["gia_tri"]
    for ten, dong in bang.items():
        ghi(ten, dong)
    print(f"{len(viec)} mục lô · câu {len(nhan)} · vai {len(vai)} · hướng {len(huong)}")
    for x in lech:
        print("khóa dùng chung, nhãn lệch:", x)
    return 0


if __name__ == "__main__":
    sys.exit(main())

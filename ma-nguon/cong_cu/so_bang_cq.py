# -*- coding: utf-8 -*-
"""So từng ô bảng 1080 cục Phi Bàn của CQ với quy tắc dời đều, liệt kê ô lệch (đóng dòng L2-TB-09).

Quy tắc (quy-tac/quy_tac_L0_L2.csv):
- Can địa bàn (L1): Mậu ở cung số cục, rồi Kỷ Canh Tân Nhâm Quý Đinh Bính Ất; dương tăng, âm giảm số cung.
- L2-TB-07, L2-PB-04: d = cung can giờ − cung nghi tuần thủ (mod 9); sao gốc n sang cung n + d, mang can địa bàn cung n.
- L2-PB-07: Trực Sử = môn gốc cung tuần thủ, đi k bước (k = số giờ từ Giáp), dương thuận âm nghịch, qua cung 5.
- L2-PB-08: 9 môn (có Trung môn) dời đều theo Trực Sử, luôn thuận.
- L2-PB-10: thần thiên bàn, Trực Phù ở cung sao Trực Phù; dương 符蛇阴合勾常朱地天 thuận, âm 符蛇阴合白常元地天 nghịch.
- L2-YT-09: thần địa bàn, như trên nhưng Trực Phù ở cung tuần thủ.
- Hai dòng cuối ô (tên cung, sao gốc, môn gốc) cố định.

Vào: du-lieu-kiem-thu/CQ_phi_ban_1080.csv (so_hoa_bang_cq.py lập).
Ra:  du-lieu-kiem-thu/CQ_phi_ban_lech.csv: mỗi dòng một trường lệch; cột ket_luan lấy từ
     du-lieu-kiem-thu/CQ_phi_ban_dinh_chinh.csv (kết luận đã xem ảnh trang, ghi một lần, không sinh lại) nếu
     khớp cả chữ in lẫn giá trị đúng.
     du-lieu-kiem-thu/CQ_phi_ban_1080_dap_an.csv: chữ in + đính chính, dùng làm đáp án kiểm thử L1–L2 Phi Bàn.
Mã thoát 1 nếu còn ô lệch chưa có kết luận hoặc đính chính thừa (khi đó không ghi đáp án).

Chạy: python ma-nguon/cong_cu/so_bang_cq.py
"""
import csv
import sys
from collections import Counter
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
BANG = GOC / "du-lieu-kiem-thu" / "CQ_phi_ban_1080.csv"
LECH = GOC / "du-lieu-kiem-thu" / "CQ_phi_ban_lech.csv"
DINH_CHINH = GOC / "du-lieu-kiem-thu" / "CQ_phi_ban_dinh_chinh.csv"
DAP_AN = GOC / "du-lieu-kiem-thu" / "CQ_phi_ban_1080_dap_an.csv"

CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
LUC_THAP = [CAN[i % 10] + CHI[i % 12] for i in range(60)]
TAM_KY_LUC_NGHI = "戊己庚辛壬癸丁丙乙"
SAO = "蓬芮冲辅禽心柱任英"
MON = "休死伤杜中开惊生景"
THAN = {"阳": "符蛇阴合勾常朱地天", "阴": "符蛇阴合白常元地天"}
TEN_CUNG = {4: "巽", 9: "离", 2: "坤", 3: "震", 5: "五", 7: "兑", 8: "艮", 1: "坎", 6: "乾"}
# Chữ khác mặt nhưng cùng nghĩa trong bảng: 值 = 符 (Trực Phù), 玄 = 元 (Huyền Vũ, kiêng húy), 已 ≈ 己 (in gần như nhau)
DONG_NGHIA = {"值": "符", "玄": "元", "已": "己"}

QUY_TAC = {
    "dia_can": "L1 địa bàn", "thien_sao": "L2-TB-07/L2-PB-04", "thien_can": "L2-TB-07/L2-PB-04",
    "mon": "L2-PB-08", "truc_su": "L2-PB-07", "thien_than": "L2-PB-10", "dia_than": "L2-YT-09",
    "ten_cung": "cố định", "sao_goc": "cố định", "mon_goc": "cố định",
}


def buoc(p, k):
    """Đi k bước theo số Lạc Thư từ cung p (k âm là nghịch), qua cả cung 5."""
    return (p - 1 + k) % 9 + 1


def lap_ban(don, cuc, gio):
    """Bàn Phi Bàn theo quy tắc: {cung: {trường: giá trị}}."""
    chieu = 1 if don == "阳" else -1
    dia = {buoc(cuc, chieu * i): TAM_KY_LUC_NGHI[i] for i in range(9)}
    cung_cua = {c: p for p, c in dia.items()}
    i = LUC_THAP.index(gio)
    nghi, k = "戊己庚辛壬癸"[i // 10], i % 10
    s = cung_cua[nghi]
    h = cung_cua[nghi if gio[0] == "甲" else gio[0]]
    d = (h - s) % 9
    su = buoc(s, chieu * k)
    e = su - s
    ban = {}
    for p in range(1, 10):
        n = buoc(p, -d)
        ban[p] = {
            "dia_can": dia[p], "thien_sao": SAO[n - 1], "thien_can": dia[n],
            "mon": MON[buoc(p, -e) - 1], "truc_su": "1" if p == su else "",
            "ten_cung": TEN_CUNG[p], "sao_goc": SAO[p - 1], "mon_goc": MON[p - 1],
        }
    for j, t in enumerate(THAN[don]):
        ban[buoc(h, chieu * j)]["thien_than"] = t
        ban[buoc(s, chieu * j)]["dia_than"] = t
    return ban


def chuan(x):
    return DONG_NGHIA.get(x, x)


def doc_dinh_chinh():
    if not DINH_CHINH.exists():
        return {}
    with DINH_CHINH.open(encoding="utf-8-sig") as f:
        return {(r["ma_ban"], r["cung"], r["truong"]): r for r in csv.DictReader(f)}


def main():
    with BANG.open(encoding="utf-8-sig") as f:
        o = list(csv.DictReader(f))
    dc = doc_dinh_chinh()
    tinh = {}
    lech, dem_dong_nghia = [], Counter()
    for r in o:
        key = (r["don"], int(r["cuc"]), r["gio"])
        if key not in tinh:
            tinh[key] = lap_ban(*key)
        dung = tinh[key][int(r["cung"])]
        for t, v in dung.items():
            in_ = r[t]
            if in_ != v and chuan(in_) == v:
                dem_dong_nghia[in_] += 1
                continue
            if in_ != v:
                x = dc.get((r["ma_ban"], r["cung"], t), {})
                if x and (x["gia_tri_in"], x["gia_tri_dung"]) != (in_, v):
                    x = {}  # đính chính ghi cho chữ in khác hoặc giá trị đúng khác -> coi như chưa kết luận
                lech.append({
                    "ma_ban": r["ma_ban"], "trang_pdf": r["trang_pdf"], "trang_in": r["trang_in"],
                    "cung": r["cung"], "ten_cung": TEN_CUNG[int(r["cung"])], "truong": t, "quy_tac": QUY_TAC[t],
                    "gia_tri_in": in_, "gia_tri_quy_tac": v, "nguyen_van_o": r["nguyen_van"],
                    "ket_luan": x.get("ket_luan", ""), "bang_chung": x.get("bang_chung", ""),
                })
    cot = ["ma_ban", "trang_pdf", "trang_in", "cung", "ten_cung", "truong", "quy_tac",
           "gia_tri_in", "gia_tri_quy_tac", "nguyen_van_o", "ket_luan", "bang_chung"]
    with LECH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cot)
        w.writeheader()
        w.writerows(lech)
    so_truong = len(o) * len(QUY_TAC)
    ban_lech = {x["ma_ban"] for x in lech}
    print(f"So {len(tinh)} bàn, {len(o)} ô, {so_truong} trường với quy tắc.")
    print(f"Chữ đồng nghĩa (không tính lệch): {dict(dem_dong_nghia)}")
    print(f"Trường lệch: {len(lech)} ({len(lech) / so_truong:.3%}) ở {len(ban_lech)} bàn.")
    for t, n in Counter(x["truong"] for x in lech).most_common():
        print(f"  {t:11s} {QUY_TAC[t]:18s} {n}")
    for k, n in Counter(x["ket_luan"] or "(chưa kết luận)" for x in lech).most_common():
        print(f"  kết luận: {k}: {n}")
    thieu = [x for x in lech if not x["ket_luan"]]
    thua = set(dc) - {(x["ma_ban"], x["cung"], x["truong"]) for x in lech}
    if thua:
        print(f"Đính chính không còn ô lệch tương ứng: {sorted(thua)}")
    if thieu or thua:
        return 1
    # Bảng đáp án kiểm thử = chữ in + đính chính (mọi lệch đều đã có kết luận lỗi in)
    for r in o:
        for t in QUY_TAC:
            x = dc.get((r["ma_ban"], r["cung"], t))
            if x:
                r[t] = x["gia_tri_dung"]
            r[t] = chuan(r[t])
        r.pop("nguyen_van"), r.pop("loi_doc"), r.pop("sua_theo_anh"), r.pop("gio_in")
    with DAP_AN.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(o[0]))
        w.writeheader()
        w.writerows(o)
    print(f"Ghi {DAP_AN.relative_to(GOC)}: {len(o)} ô (chữ in + {len(dc)} đính chính).")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

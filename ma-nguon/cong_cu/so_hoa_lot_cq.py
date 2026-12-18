# -*- coding: utf-8 -*-
"""Số hóa 18 trang lót của bảng 1080 cục Phi Bàn CQ (tiết khí, nguyên → cục), làm đáp án kiểm thử L1.

Trang lót đứng trước 5 trang bảng của mỗi cục: tr.pdf 76, 82, …, 178 (76 + 6k), thứ tự Dương 1→9 rồi Âm 9→1.
Mỗi trang in tiêu đề 「阳遁N局」/「阴遁N局」 và 4 cặp tiết khí + nguyên (vd. tr.82: 小寒上 立春下 谷雨中 小满中).

Vào: van-ban-sach/CQ/CQ.sua.jsonl (trường chu_sua = bản soát ảnh; tr.100 chỉ có OCR). Đã xem ảnh cả 18 trang
     (05/11/2026): chữ in khớp bản đọc.
Ra:  du-lieu-kiem-thu/CQ_tiet_khi_cuc.csv: 72 dòng, xếp theo thứ tự tiết khí từ Đông chí, rồi thượng-trung-hạ.

Kiểm (mã thoát 1 nếu sai): đủ 18 trang, mỗi trang 4 cặp, độn của tiêu đề khớp thứ tự trang, 72 cặp
(tiết, nguyên) không trùng, không thiếu.

Chạy: python ma-nguon/cong_cu/so_hoa_lot_cq.py
"""
import csv
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "van-ban-sach" / "CQ" / "CQ.sua.jsonl"
RA = GOC / "du-lieu-kiem-thu" / "CQ_tiet_khi_cuc.csv"

# 24 tiết khí theo thứ tự từ Đông chí (chữ giản thể như phần lớn trang in)
TIET_KHI = [
    ("冬至", "Đông chí"), ("小寒", "Tiểu hàn"), ("大寒", "Đại hàn"), ("立春", "Lập xuân"),
    ("雨水", "Vũ thủy"), ("惊蛰", "Kinh trập"), ("春分", "Xuân phân"), ("清明", "Thanh minh"),
    ("谷雨", "Cốc vũ"), ("立夏", "Lập hạ"), ("小满", "Tiểu mãn"), ("芒种", "Mang chủng"),
    ("夏至", "Hạ chí"), ("小暑", "Tiểu thử"), ("大暑", "Đại thử"), ("立秋", "Lập thu"),
    ("处暑", "Xử thử"), ("白露", "Bạch lộ"), ("秋分", "Thu phân"), ("寒露", "Hàn lộ"),
    ("霜降", "Sương giáng"), ("立冬", "Lập đông"), ("小雪", "Tiểu tuyết"), ("大雪", "Đại tuyết"),
]
VIET = dict(TIET_KHI)
THU_TU = {t: i for i, (t, _) in enumerate(TIET_KHI)}
DI_THE = {"穀雨": "谷雨"}  # chữ phồn thể in trên trang (tr.118 in 穀雨)
NGUYEN = {"上": "Thượng", "中": "Trung", "下": "Hạ"}
SO = "一二三四五六七八九"
# Đính chính lỗi in, đã xem ảnh trang: (tr.pdf, tiết in, nguyên in) -> (nguyên đúng, bằng chứng)
DINH_CHINH = {
    (106, "芒种", "下"): (
        "上",
        "Ảnh tr.pdf 106 đã xem 05/11/2026: in 「芒种下」; 芒种下 đã in ở Dương 9 tr.pdf 124, 芒种上 không có "
        "trang nào; bảng chung Mang chủng 6-3-9 (L1-SC-04, TKCM tr.pdf 108); lỗi in đã ghi ở L1-SC-06",
    ),
}


def trang_lot():
    """(tr.pdf, độn, cục) của 18 trang lót."""
    ds, p = [], 76
    for don, cac in (("阳", range(1, 10)), ("阴", range(9, 0, -1))):
        for cuc in cac:
            ds.append((p, don, cuc))
            p += 6
    return ds


def main():
    trang = {}
    with NGUON.open(encoding="utf-8") as f:
        for dong in f:
            d = json.loads(dong)
            trang[d["trang_pdf"]] = d
    mau_tiet = "|".join(list(THU_TU) + list(DI_THE))
    loi, dong_ra = [], []
    for p, don, cuc in trang_lot():
        d = trang[p]
        chu = d.get("chu_sua") or d["chu"]
        tieu_de = re.search(r"(阳|阴)遁(.)局", chu)
        if not tieu_de or (tieu_de.group(1), tieu_de.group(2)) != (don, SO[cuc - 1]):
            loi.append(f"tr.pdf {p}: tiêu đề {tieu_de and tieu_de.group(0)} khác {don}遁{SO[cuc - 1]}局")
        cap = re.findall(rf"({mau_tiet})\s*([上中下])", chu)
        if len(cap) != 4:
            loi.append(f"tr.pdf {p}: đọc được {len(cap)} cặp tiết khí, cần 4")
        for tiet_in, ng_in in cap:
            tiet = DI_THE.get(tiet_in, tiet_in)
            ng, bang_chung = DINH_CHINH.get((p, tiet, ng_in), (ng_in, ""))
            dong_ra.append({
                "tiet_khi": tiet, "tiet_khi_viet": VIET[tiet], "nguyen": ng, "nguyen_viet": NGUYEN[ng],
                "don": don, "cuc": cuc, "trang_pdf": p, "trang_in": d["trang_in"],
                "chu_in": f"{don}遁{SO[cuc - 1]}局 · {tiet_in}{ng_in}", "dinh_chinh": bang_chung,
            })
    cap_ra = [(r["tiet_khi"], r["nguyen"]) for r in dong_ra]
    trung = {c for c in cap_ra if cap_ra.count(c) > 1}
    thieu = {(t, n) for t in THU_TU for n in NGUYEN} - set(cap_ra)
    if trung:
        loi.append(f"cặp trùng: {sorted(trung)}")
    if thieu:
        loi.append(f"cặp thiếu: {sorted(thieu)}")
    da_dung = {k for k in DINH_CHINH if any(r["trang_pdf"] == k[0] and r["dinh_chinh"] for r in dong_ra)}
    if da_dung != set(DINH_CHINH):
        loi.append(f"đính chính không dùng tới: {sorted(set(DINH_CHINH) - da_dung)}")
    if loi:
        print("\n".join(loi))
        return 1
    dong_ra.sort(key=lambda r: (THU_TU[r["tiet_khi"]], "上中下".index(r["nguyen"])))
    with RA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dong_ra[0]))
        w.writeheader()
        w.writerows(dong_ra)
    print(f"Ghi {RA.relative_to(GOC)}: {len(dong_ra)} dòng từ 18 trang lót, {len(DINH_CHINH)} đính chính.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

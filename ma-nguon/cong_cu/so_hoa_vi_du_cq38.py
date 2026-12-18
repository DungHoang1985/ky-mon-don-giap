# -*- coding: utf-8 -*-
"""Số hóa phần đầu 25 ví dụ quyển 38 của CQ (tr.pdf ~245–270): tứ trụ, tiết khí, nguyên, cục, Trực Phù, Trực Sử.

Phần đầu mỗi ví dụ do Lưu Kim Lượng dựng lại bằng phần mềm 「金亮奇门系列软件」 (CQ tr.in 230), dạng:
  癸丑辛酉乙巳甲申秋分下元阴四局甲申庚午未空
  值符天芮星在2宫值使死门在2宫
Dùng làm đáp án kiểm thử L1 (độn, cục, tuần thủ, Trực Phù, Trực Sử). Bàn khác lời luận của tác giả thì theo lời
luận (BAN_GIAO 04/11) — script chỉ chép, test so và liệt kê chỗ khác.

Vào: van-ban-sach/CQ/CQ.md. Ra: du-lieu-kiem-thu/CQ_vi_du_38.csv. Mã thoát 1 nếu không đủ 25 ví dụ.
Chạy: python ma-nguon/cong_cu/so_hoa_vi_du_cq38.py
"""
import csv
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "van-ban-sach" / "CQ" / "CQ.md"
RA = GOC / "du-lieu-kiem-thu" / "CQ_vi_du_38.csv"

CAN, CHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
CC = f"[{CAN}][{CHI}]"
SO = {c: i + 1 for i, c in enumerate("一二三四五六七八九")}
MAU_DAU = re.compile(rf"({CC})\s*({CC})\s*({CC})\s*({CC})\s*(?:(\S{{2}})([上中下])元)?\s*([阴阳])(?:遁)?\s*([一二三四五六七八九])局\s*(甲[{CHI}])")
MAU_PHU = re.compile(r"值符天\s*(\S)\s*星在\s*(\d)\s*宫\s*值使\s*(\S)\s*门在\s*(\d)\s*宫")
MAU_NGAY = re.compile(r"(\d{4})\s*年\s*(\d+)\s*月\s*(\d+)\s*日\s*(\d+)\s*时\s*(\d+)\s*分")
# Bản đọc khác ảnh in, đã xem ảnh trang: (tr.pdf, trường) -> (chữ in trên ảnh, bằng chứng)
SUA_THEO_ANH = {(266, "cung_truc_phu"): ("6", "Ảnh tr.pdf 266 đã xem 05/11/2026: in 「值符天冲星在6宫」")}
# Ghi chú cho ví dụ (tr.pdf) cần lưu ý khi dùng làm đáp án
GHI_CHU = {270: "Lời luận tác giả 「阴三局，己卯日丙寅时」; phần mềm không ghi tiết khí. 17/10/1880 thuộc 寒露, "
                 "ngày 己卯 → thượng nguyên, Tháo Bổ ra Âm 6. Tác giả tính sai (đã soát 05/11/2026, "
                 "cong_cu/soat_vi_du_cq38.py): không tiết âm độn nào có thượng nguyên là cục 3; Âm 3 = Hàn Lộ hạ "
                 "nguyên trước đó. Chỉ dùng phần sau cục (bàn Âm 3) làm đáp án"}


def main():
    txt = NGUON.read_text(encoding="utf-8")
    trang = [(m.start(), int(m.group(1)), m.group(2)) for m in re.finditer(r"<!-- CQ \| trang-pdf (\d+) \| trang-in (\S+)", txt)]
    ra = []
    for m in re.finditer(r"旨归飞盘测事", txt):
        doan = txt[m.start():m.start() + 400]
        dau, phu = MAU_DAU.search(doan), MAU_PHU.search(doan)
        truoc = txt[max(0, m.start() - 300):m.start()]
        ngay = list(MAU_NGAY.finditer(truoc))
        tr = [t for t in trang if t[0] < m.start()][-1]
        if not dau or not phu:
            print(f"tr.pdf {tr[1]}: không đọc được phần đầu: {doan[:120]!r}")
            continue
        nam, thang, nga, gio, tiet, nguyen, don, cuc, tuan = dau.groups()
        ra.append({
            "stt": len(ra) + 1, "trang_pdf": tr[1], "trang_in": tr[2],
            "cong_lich": "{}-{:0>2}-{:0>2} {:0>2}:{:0>2}".format(*ngay[-1].groups()) if ngay else "",
            "nam": nam, "thang": thang, "ngay": nga, "gio": gio, "tiet_khi": tiet or "", "nguyen": nguyen or "",
            "don": don, "cuc": SO[cuc], "tuan_thu": tuan,
            "truc_phu": phu.group(1), "cung_truc_phu": phu.group(2), "truc_su": phu.group(3), "cung_truc_su": phu.group(4),
            "nguyen_van": re.sub(r"\s+", " ", dau.group(0) + " " + phu.group(0)),
            "sua_theo_anh": "", "ghi_chu": GHI_CHU.get(tr[1], ""),
        })
        for (p, truong), (gia_tri, bang_chung) in SUA_THEO_ANH.items():
            if p == tr[1]:
                ra[-1][truong] = gia_tri
                ra[-1]["sua_theo_anh"] = bang_chung
    with RA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ra[0]))
        w.writeheader()
        w.writerows(ra)
    print(f"Ghi {RA.relative_to(GOC)}: {len(ra)} ví dụ.")
    return 0 if len(ra) == 25 else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

# -*- coding: utf-8 -*-
"""Sinh kmdg/l4_duong_ban_bang.py: bảng 十干克应 (TKCM 81 ô, KNCM 81 ô) và 八门克应 (TKCM 136 ô) của L4 Dương Bàn.

Nguồn: quy-tac/_bang-l4-duong-ban/*.json — chữ đã soát với ảnh trang sách ngày 12/11/2026 (TKCM tr.pdf 142–154,
KNCM tr.pdf 133–147; danh sách chỗ sửa OCR ở bao-cao/luot-2-l4-duong-ban/soat-anh/). `kmdg` không đọc tệp lúc chạy
(GHEP_WEB_TRACH_NHAT mục 3 điều 5) nên bảng được chép thành mô-đun Python.

    python cong_cu/lap_bang_l4_duong_ban.py          # ghi lại kmdg/l4_duong_ban_bang.py
    python cong_cu/lap_bang_l4_duong_ban.py --kiem   # chỉ kiểm, lệch thì thoát mã 1
"""
import argparse
import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "quy-tac" / "_bang-l4-duong-ban"
DICH = GOC / "ma-nguon" / "kmdg" / "l4_duong_ban_bang.py"
C9 = "戊乙丙丁己庚辛壬癸"
MON = "开休生伤杜景死惊"
# Ô TKCM có hai tên trong cùng câu 「故名…」 / 「又叫…」: tên thứ hai thành tên khác
TEN_KHAC_TKCM = {("己", "乙"): ("地户逢星",)}
DAU = '''# -*- coding: utf-8 -*-
"""BẢN CHÉP SINH TỰ ĐỘNG — không sửa tay. Sinh bởi cong_cu/lap_bang_l4_duong_ban.py từ quy-tac/_bang-l4-duong-ban/*.json
(chữ đã soát với ảnh trang sách 12/11/2026).

THAP_CAN_TKCM[(can trên, can dưới)] = (tên, tên khác, lời nguyên văn, tr.pdf)              — TKCM tr.pdf 142–149
THAP_CAN_KNCM[(can trên, can dưới)] = (tên, tên khác, tên đề nghị đổi, xếp cát hung của sách, câu đoán chính,
                                       lời nguyên văn, tr.pdf, nhóm 1–9 của sách)            — KNCM tr.pdf 133–146
BAT_MON_TKCM[(môn, môn hoặc can)] = (lời nguyên văn, tr.pdf)                                — TKCM tr.pdf 149–154
Tên rỗng: ô sách không đặt tên.
"""

'''


def doc(ten):
    return json.loads((NGUON / ten).read_text(encoding="utf-8"))


def lap() -> str:
    tk, kn, bm = {}, {}, {}
    for d in doc("tkcm_thap_can.json"):
        if "tren" not in d:
            continue
        ten = [t.strip() for t in d["ten"].split("/")] if d["ten"] else [""]
        tk[(d["tren"], d["duoi"])] = (ten[0], tuple(ten[1:]) + TEN_KHAC_TKCM.get((d["tren"], d["duoi"]), ()), d["loi"],
                                      d["tr_pdf"])
    nhom, dem = 0, {}
    ds = doc("kncm_thap_can.json")
    tieu_de = sorted(d["tr_pdf"] for d in ds if d.get("loai") == "doan_van" and d["loi"].startswith("（")
                     and d["loi"][1].isdigit())
    assert len(tieu_de) == 9, tieu_de
    # nhóm của ô = số tiêu đề (1)…(9) đứng trước nó theo thứ tự sách; sách xếp ô theo cặp nên đếm theo can nhỏ nhất của cặp
    thu_tu = "戊乙丙丁己庚辛壬癸"
    for d in ds:
        if "tren" not in d:
            continue
        nhom = min(thu_tu.index(d["tren"]), thu_tu.index(d["duoi"])) + 1
        dem[nhom] = dem.get(nhom, 0) + 1
        kn[(d["tren"], d["duoi"])] = (d["ten"], tuple(d.get("ten_khac", ())), d.get("ten_moi", ""), d.get("cat_hung", ""),
                                      d.get("loi_co", ""), d["loi"], d["tr_pdf"], nhom)
    assert [dem[i] for i in range(1, 10)] == [17, 15, 13, 11, 9, 7, 5, 3, 1], dem
    for d in doc("tkcm_bat_mon.json"):
        if d.get("loai") in ("mon", "can"):
            bm[(d["mon"], d["voi"])] = (d["loi"], d["tr_pdf"])
    assert set(tk) == set(kn) == {(a, b) for a in C9 for b in C9}, "thiếu ô thập can"
    assert set(bm) == {(m, x) for m in MON for x in MON + C9}, "thiếu ô bát môn"

    def khoi(ten, bang):
        return f"{ten} = {{\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in bang.items()) + "}\n"

    return DAU + khoi("THAP_CAN_TKCM", tk) + "\n" + khoi("THAP_CAN_KNCM", kn) + "\n" + khoi("BAT_MON_TKCM", bm)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true")
    a = ap.parse_args()
    moi = lap()
    cu = DICH.read_bytes().decode("utf-8") if DICH.exists() else ""
    if a.kiem:
        print("khớp" if cu == moi else "LỆCH: chạy lại không có --kiem")
        return 0 if cu == moi else 1
    DICH.write_bytes(moi.encode("utf-8"))
    print(f"{DICH}: {len(moi)} ký tự")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

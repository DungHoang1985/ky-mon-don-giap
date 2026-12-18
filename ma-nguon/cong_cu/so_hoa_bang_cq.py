# -*- coding: utf-8 -*-
"""Số hóa bảng lập sẵn 1080 cục Phi Bàn của Kỳ Môn Chỉ Quy (CQ), tr.pdf 77–183.

Đọc van-ban-sach/CQ/CQ.sua.jsonl (trường chu_sua: bản soát ảnh, mỗi giờ một bảng 3×3 Markdown),
mỗi ô 5 dòng: [thần + sao + can thiên bàn] [môn (+使)] [thần + can địa bàn] [tên cung] [sao gốc + môn gốc].
Ghi du-lieu-kiem-thu/CQ_phi_ban_1080.csv: một dòng = một ô (1080 bàn × 9 cung), giá trị đúng như chữ in trên sách
(bản soát ảnh, cộng các trường SUA_THEO_ANH đã xem ảnh trang), kể cả chữ in sai. Đính chính lỗi in để riêng ở
du-lieu-kiem-thu/CQ_phi_ban_dinh_chinh.csv; so_bang_cq.py so với quy tắc và lập bảng đáp án.

Chạy: python ma-nguon/cong_cu/so_hoa_bang_cq.py
"""
import csv
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "van-ban-sach" / "CQ" / "CQ.sua.jsonl"
RA = GOC / "du-lieu-kiem-thu" / "CQ_phi_ban_1080.csv"

CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
LUC_THAP = [CAN[i % 10] + CHI[i % 12] for i in range(60)]
# Trường bản soát ảnh đọc khác ảnh in, đã xem ảnh trang (04/11/2026): (mã bàn, cung, trường) -> chữ in trên ảnh
SUA_THEO_ANH = {
    ("D1-乙亥", 6, "dia_than"): "勾",
    ("D6-辛亥", 6, "thien_sao"): "柱",
    ("D6-辛亥", 6, "thien_can"): "己",
    ("D7-乙亥", 6, "dia_than"): "地",
    ("D8-甲午", 3, "mon"): "伤",
    ("D8-甲午", 6, "mon"): "开",
    ("A9-乙亥", 6, "dia_than"): "阴",
    ("A5-辛亥", 8, "thien_can"): "丙",
    ("A4-庚辰", 7, "thien_can"): "戊",  # ảnh in 日任戊, bản soát ảnh tự sửa thành 癸
}
SO = "一二三四五六七八九"
NHOM_NGAY = ["甲己", "乙庚", "丙辛", "丁壬", "戊癸"]  # trang thứ i của mỗi cục; giờ đầu: 甲子 丙子 戊子 庚子 壬子
LUOI = [4, 9, 2, 3, 5, 7, 8, 1, 6]  # thứ tự ô trong bảng 3×3 (hàng trên Tốn Ly Khôn)
TEN_CUNG = {4: "巽", 9: "离", 2: "坤", 3: "震", 5: "五", 7: "兑", 8: "艮", 1: "坎", 6: "乾"}
SAO = "蓬芮冲辅禽心柱任英"  # theo số gốc 1..9
MON = "休死伤杜中开惊生景"
THAN = set("符值蛇阴合勾白常朱元玄地天")


def thu_tu_trang():
    """(trang_pdf, độn, cục, nhóm ngày) cho 90 trang bảng: mỗi cục 1 trang lót + 5 trang."""
    ds, p = [], 77
    for don, cac in (("阳", range(1, 10)), ("阴", range(9, 0, -1))):
        for cuc in cac:
            for i in range(5):
                ds.append((p + i, don, cuc, i))
            p += 6
    return ds


def loai(ch):
    if ch in SAO:
        return "s"
    if ch in CAN or ch == "已":
        return "c"
    if ch in THAN:
        return "t"
    return "?"


def chuoi_o(o):
    """Ký tự của ô, bỏ Markdown và khoảng trắng; tách dấu 使."""
    s = re.sub(r"<br>|\*\*|\s", "", o)
    return s.replace("使", ""), "使" in s


def thu_tu_nhom(cac_o):
    """Thứ tự 3 ký tự thiên bàn và 2 ký tự địa bàn của cả trang, theo đa số ô (vd. 'tsc' = thần-sao-can)."""
    dem_t, dem_d = {}, {}
    for o in cac_o:
        s, _ = chuoi_o(o)
        if len(s) == 9:
            a = "".join(loai(x) for x in s[:3])
            b = "".join(loai(x) for x in s[4:6])
            if sorted(a) == ["c", "s", "t"]:
                dem_t[a] = dem_t.get(a, 0) + 1
            if sorted(b) == ["c", "t"]:
                dem_d[b] = dem_d.get(b, 0) + 1
    return max(dem_t, key=dem_t.get, default="tsc"), max(dem_d, key=dem_d.get, default="tc")


def tach_o(o, tt_thien, tt_dia):
    """Đọc ô theo vị trí: [3 ký tự thiên bàn][môn][2 ký tự địa bàn][cung][sao gốc][môn gốc]."""
    s, su = chuoi_o(o)
    r = {"nguyen_van": re.sub(r"\s*<br>\s*", "/", o.replace("**", "").strip()), "truc_su": "1" if su else ""}
    if len(s) == 8 and s[3] not in MON:  # ô in thiếu chữ môn (chỉ còn 使)
        s = s[:3] + "_" + s[3:]
        r["loi_doc"] = "ô không có chữ môn"
    if len(s) != 9:
        r["loi_doc"] = f"ô có {len(s)} ký tự (cần 9)"
        return r
    # Ba chữ thiên bàn (hai chữ địa bàn) thuộc đủ các loại khác nhau thì xếp theo loại chữ (ô in đảo thứ tự);
    # không phân được thì đọc theo thứ tự chung của trang, để giữ nguyên chữ in sai chỗ (vd. 辅心辛).
    ten = {"t": "thien_than", "s": "thien_sao", "c": "thien_can"}
    lt = "".join(loai(x) for x in s[:3])
    for k, ch in zip(lt if sorted(lt) == ["c", "s", "t"] else tt_thien, s[:3]):
        r[ten[k]] = ch
    r["mon"] = s[3].replace("_", "")
    ld = "".join(loai(x) for x in s[4:6])
    for k, ch in zip(ld if sorted(ld) == ["c", "t"] else tt_dia, s[4:6]):
        r["dia_than" if k == "t" else "dia_can"] = ch
    r["ten_cung"], r["sao_goc"], r["mon_goc"] = s[6], s[7], s[8]
    return r


def tach_trang(chu):
    """Trả về danh sách (tên giờ in, [9 ô]) theo thứ tự xuất hiện."""
    gio, hien, hang = [], None, []
    for dong in chu.splitlines():
        s = dong.strip()
        if not s.startswith("|"):
            m = re.search(r"([甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳己午未申酉戌亥西])\s*时", s)
            if m and "局" not in s:
                if hien is not None:
                    gio.append((hien, hang))
                hien, hang = m.group(1) + m.group(2), []
            continue
        if not re.search(r"[一-鿿]", s):  # hàng tiêu đề rỗng, hàng |---|
            continue
        o = [x for x in s.strip("|").split("|")]
        hang.extend(o)
    if hien is not None:
        gio.append((hien, hang))
    return gio


def main():
    trang = {}
    for l in NGUON.open(encoding="utf-8"):
        d = json.loads(l)
        trang[d["trang_pdf"]] = d
    dong, loi, da_sua = [], [], set()
    for p, don, cuc, i in thu_tu_trang():
        d = trang[p]
        tieu_de = f"{don}{SO[cuc - 1]}局"
        if tieu_de not in d["chu_sua"]:
            loi.append(f"tr.pdf {p}: không thấy tiêu đề {tieu_de}")
        gio = tach_trang(d["chu_sua"])
        tt_thien, tt_dia = thu_tu_nhom([o for _, o9 in gio for o in o9])
        dau = LUC_THAP.index("甲子丙子戊子庚子壬子"[2 * i: 2 * i + 2])
        if len(gio) != 12:
            loi.append(f"tr.pdf {p}: {len(gio)} giờ (cần 12)")
        for k in range(12):
            ten = LUC_THAP[(dau + k) % 60]
            ten_in, o9 = gio[k] if k < len(gio) else ("", [])
            if len(o9) != 9:
                loi.append(f"tr.pdf {p} {ten}: {len(o9)} ô (cần 9)")
                o9 = (o9 + [""] * 9)[:9]
            for vt, o in zip(LUOI, o9):
                r = tach_o(o, tt_thien, tt_dia)
                if "ten_cung" in r and r["ten_cung"] != TEN_CUNG[vt]:
                    r["loi_doc"] = (r.get("loi_doc", "") + f"; tên cung '{r.get('ten_cung')}'").strip("; ")
                ma_ban = f"{'D' if don == '阳' else 'A'}{cuc}-{ten}"
                sua = []
                for t in ("thien_than", "thien_sao", "thien_can", "mon", "dia_than", "dia_can"):
                    v = SUA_THEO_ANH.get((ma_ban, vt, t))
                    if v is not None:
                        sua.append(f"{t}: {r.get(t, '')}→{v}")
                        r[t] = v
                        da_sua.add((ma_ban, vt, t))
                dong.append({
                    "ma_ban": f"{'D' if don == '阳' else 'A'}{cuc}-{ten}", "don": don, "cuc": cuc,
                    "nhom_ngay": NHOM_NGAY[i], "gio": ten, "gio_in": ten_in, "cung": vt,
                    **{k2: r.get(k2, "") for k2 in ("thien_than", "thien_sao", "thien_can", "mon", "truc_su",
                                                    "dia_than", "dia_can", "ten_cung", "sao_goc", "mon_goc")},
                    "trang_pdf": p, "trang_in": d.get("trang_in") or "", "nguyen_van": r["nguyen_van"],
                    "loi_doc": r.get("loi_doc", ""), "sua_theo_anh": "; ".join(sua),
                })
    if set(SUA_THEO_ANH) - da_sua:
        loi.append(f"SUA_THEO_ANH không dùng tới: {sorted(set(SUA_THEO_ANH) - da_sua)}")
    khoa = {(r["ma_ban"], r["cung"]) for r in dong}
    so_ban = len({r["ma_ban"] for r in dong})
    if len(khoa) != len(dong) or so_ban != 1080:
        loi.append(f"khóa: {len(dong)} ô, {len(khoa)} khóa riêng, {so_ban} bàn (cần 9720/9720/1080)")
    with RA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dong[0]))
        w.writeheader()
        w.writerows(dong)
    print(f"Ghi {RA.relative_to(GOC)}: {so_ban} bàn, {len(dong)} ô; ô có lỗi đọc cấu trúc: {sum(1 for r in dong if r['loi_doc'])}")
    for x in loi:
        print("LỖI:", x)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

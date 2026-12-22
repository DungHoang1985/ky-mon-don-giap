"""Hậu xử lý văn bản OCR trong van-ban-sach/: sửa lỗi nhận dạng có quy luật,
nhận số trang in, ghép thành tệp .md tra cứu và lập báo cáo độ phủ.

Giữ nguyên chữ OCR thô trong *.trang.jsonl; bản đã sửa ghi ở *.sua.jsonl và *.md.
Mỗi chỗ sửa được đếm theo quy tắc để soát lại.

Lệnh:
    python hau_xu_ly.py            # xử lý mọi sách đã có
    python hau_xu_ly.py --sach CQ  # một sách

Báo cáo ghi ra BAO_CAO_CHUYEN_CHU.tu-dong.md (tệp riêng của script, ghi đè mỗi lượt; đầu tệp nêu sách có / thiếu). Script không
ghi BAO_CAO_CHUYEN_CHU.md: tệp đó là của người.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

from ocr_sach import RA, SACH

CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
SO_HAN = "〇零一二三四五六七八九十百"
NGAN = "、\\s"  # dấu ngăn trong chuỗi can chi: 「寅、申、巳、亥」, xuống dòng giữa chuỗi

# (mã quy tắc, mẫu, thay thế). Chỉ áp cho trang OCR. Thứ tự có ý nghĩa.
# OCR đọc cả 己 (can Kỷ), 巳 (chi Tị) và 已 (đã) thành 已. S16–S22 (sửa 08/11/2026, DX3 rà soát hệ thống) đứng
# trước S05/S06 để nhận 巳 trước khi S05/S06 đổi 已 thành 己:
#   CQ tr.pdf 24, 231, 233 「寅申巳亥」, tr.pdf 185, 202 「辰巳」; TKCM tr.pdf 88 「辰巳午未申」; KNCM tr.pdf 402;
#   giờ can chi 「辛巳时」, 「己巳时」 (CQ quyển 9–21 bảng giờ, quyển 38 ví dụ; TKCM, KNCM ví dụ lập bàn).
SUA = [
    ("S01 葵→癸", re.compile("葵"), "癸"),
    ("S02 戍→戌", re.compile("戍"), "戌"),
    ("S03 王+chi→壬", re.compile(f"王(?=[{CHI}])"), "壬"),
    ("S04 can+王→壬", re.compile(f"(?<=[{CAN}、，])王(?=[{CAN}、，加])"), "壬"),
    # CQ tr.pdf 19 「甲戌己土」 (lục nghi 甲戌 ẩn ở 己, hành Thổ); OCR 「甲戌已王」.
    ("S14 甲戌已王→甲戌己土", re.compile("(?<=甲戌)已王"), "己土"),
    # CQ tr.pdf 53 「得凶格者凶」; OCR 「得区格者」. Chỉ đổi khi đứng trước 格.
    ("S15 区格→凶格", re.compile("区(?=格)"), "凶"),
    # Tên mục 「占…吉凶」 (CQ tr.pdf 49 「占大计吉凶」, tr.pdf 53 「占出行水陆吉凶」); OCR 「吉区」. Anh Dũng duyệt 08/11/2026.
    ("S23 吉区→吉凶", re.compile("(?<=吉)区"), "凶"),
    # 「已已」 = can chi 己巳 (TKCM tr.pdf 88 「甲申、己巳、己亥」; giờ 「己巳时」).
    ("S16 已已→己巳", re.compile("已已"), "己巳"),
    # Can âm (乙丁辛癸) + 已 là can chi với 巳 (乙巳, 丁巳, 辛巳, 癸巳) khi đứng trước 时/日/月/年 hoặc dấu ngắt
    # (「庚辰、辛巳、壬午」); can dương không đi với 巳. Đứng trước chữ khác thì có thể là hai can gặp nhau:
    # MP-TXL tr.pdf 66 「乙己相逢+开门…地遁格」 → để S06 đổi thành 己.
    # Riêng 「己已」: OCR hay đọc 己 thành 「己已」 (TKCM tr.pdf 128 「己已土」 = 己土, tr.pdf 143 「乙加己已」),
    # nên chỉ đổi khi rõ là can chi: trước 时/日/月/年 hoặc sau 「年」, 「是」 (「1989年己巳」, 「符头是己巳」).
    ("S17 can âm+已→巳",
     re.compile(f"(?<=[乙丁辛癸])已(?=[{NGAN}]?[时日月年，、。；：）)」”]|$)|(?<=己)已(?=[{NGAN}]?[时日月年])"
                f"|(?<=[年是]己)已"), "巳"),
    # Chuỗi địa chi: 已 đứng sau một chi mà chi đó không thuộc cặp can chi (trước nó không phải can) và không thuộc
    # 上午/下午/中午/正午 (KNCM tr.pdf 295 「下午已死亡」); sau 已 không phải chi âm 丑卯未酉 (để 「甲戌、己丑、己未」
    # vẫn là 己) và không phải can (MP-TXL tr.pdf 6 「戊、己、庚、辛」, OCR 戊 thành 戌).
    ("S18 已 trong chuỗi địa chi→巳",
     re.compile(f"(?:(?<=[{CHI}])(?<![{CAN}已][{CHI}])(?<![上下中正]午)"
                f"|(?<=[{CHI}][{NGAN}])(?<![{CAN}已][{CHI}][{NGAN}])(?<![上下中正]午[{NGAN}]))"
                f"已(?!经)(?![{NGAN}]?[丑卯未酉{CAN}])"), "巳"),
    # 已 trước chi dương: 己 chỉ đi với chi âm, nên 「已午」, 「已、申」 là chuỗi chi 巳午, 巳申. Trừ khi đứng sau can
    # dương (「戊己辰戌丑未」, CQ tr.pdf 239) hoặc sau cặp can chi (lục nghi 「甲戌己」, KNCM tr.pdf 144).
    ("S19 已+chi dương→巳",
     re.compile(f"(?<![甲丙戊庚壬])(?<![{CAN}][{CHI}])已(?=[{NGAN}]?[子寅辰午申戌])"), "巳"),
    # Giờ Tị: 「巳时」 (CQ tr.pdf 185 「风停雨细巳时止」).
    ("S20 已时→巳时", re.compile("已(?=时)"), "巳"),
    # Nguyệt tướng theo tháng: 「七月巳，八月辰」 (CQ tr.pdf 233, 234).
    ("S21 tháng+已→巳", re.compile(f"(?<=月)已(?=[，、。；{NGAN}])"), "巳"),
    # 「以巳将加地盘申上」 (CQ tr.pdf 231).
    ("S22 已将加→巳将加", re.compile("已(?=将加)"), "巳"),
    ("S05 已+chi→己", re.compile(f"已(?=[{CHI}])"), "己"),
    # Không đổi 「已经」 (đã) và 「自己已」 (TKCM tr.pdf 316 「自己已回到家中」) — sửa 08/11/2026.
    ("S06 已 cạnh can→己", re.compile(f"(?<=[{CAN}、])(?<!自己)已(?!经)|已(?=[{CAN}、加土])"), "己"),
    ("S07 已 sau 加/临/遇/见→己", re.compile("(?<=[加临遇见六])已(?=[\\s，。、；）)奇仪宫日时年月])"), "己"),
    ("S08 自已→自己", re.compile("自已"), "自己"),
    ("S09 润→闰", re.compile("润(?=[月年局])|(?<=[置超接无])润"), "闰"),
    ("S10 千→干", re.compile("(?<=[年月日时天地十])千(?=[支神加在落临宫者上下，。、为之所与])|千支"), "干"),
    ("S11 人+墓/中宫→入", re.compile("人(?=墓|中宫|中五|五宫)"), "入"),
    ("S12 已→己 trong 戊已", re.compile("戊已"), "戊己"),
    ("S13 良→艮 (quẻ, cung)", re.compile("良(?=[宫卦八方位土山])|(?<=[坎震巽离坤兑乾干、])良"), "艮"),
]

# Dòng chỉ chứa số trang in: "• 81 •", "- 12 -", "第 29 页", "三六", "81"
SO_TRANG = re.compile(r"^[\s•·\-—:：]*(?:第\s*)?(\d{1,3}|[" + SO_HAN + r"]{1,4})\s*(?:页)?[\s•·\-—:：]*$")


def han_sang_so(s):
    if s.isdigit():
        return int(s)
    so = {c: i for i, c in enumerate("〇一二三四五六七八九")}
    so["零"] = 0
    if "百" in s or "十" in s:
        tong, tam = 0, 0
        for c in s:
            if c == "百":
                tong += (tam or 1) * 100
                tam = 0
            elif c == "十":
                tong += (tam or 1) * 10
                tam = 0
            else:
                tam = so.get(c, 0)
        return tong + tam
    # kiểu "三六" = 36
    return int("".join(str(so.get(c, 0)) for c in s)) if s else None


def tim_so_trang(chu):
    dong = [d for d in chu.splitlines() if d.strip()]
    ung = dong[:2] + dong[-2:]
    for d in reversed(ung):
        m = SO_TRANG.match(d)
        if m:
            return han_sang_so(m.group(1))
    return None


def suy_trang_in(ban):
    """Số trang in = trang PDF + độ lệch; độ lệch lấy theo đa số trong cửa sổ quanh trang."""
    thay = {r["trang_pdf"]: r.get("trang_in_soat") or tim_so_trang(r["chu"]) for r in ban}
    lech = {p: (s - p) for p, s in thay.items() if s is not None}
    ra = {}
    for p in thay:
        gan = [l for q, l in lech.items() if abs(q - p) <= 15]
        if not gan:
            ra[p] = (None, "khong-thay")
            continue
        l, so = Counter(gan).most_common(1)[0]
        if so < 2 and len(gan) > 1:
            ra[p] = (None, "khong-chac")
            continue
        tp = p + l
        ra[p] = (tp, "doc-duoc" if thay[p] == tp else "suy-ra") if tp >= 1 else (None, "truoc-trang-1")
    return ra


def la_trang_bang(chu):
    dong = [d for d in chu.splitlines() if d.strip()]
    if len(dong) < 6:
        return False
    ngan = sum(1 for d in dong if len(d) <= 6)
    return ngan / len(dong) > 0.5


# Sửa tay theo ảnh trang: chỗ OCR sai mà quy tắc SUA chung không bắt được. (sách, tr.pdf, chữ OCR, chữ theo ảnh, căn cứ).
# Áp sau bản soát ảnh; chữ OCR phải có đúng một lần trong trang, không thì dừng (trang đã đổi, phải xem lại).
# Máy kiểm bản chữ đã mang chữ mới: tests/test_sua_tay_ocr.py. Lý do có bảng: sửa thẳng .sua.jsonl / .md sẽ mất khi chạy lại tệp này.
SUA_TAY = [
    ("CQ", 65, "以时为我", "以时干为我",
     "ảnh CQ tr.pdf 65 [in 50] 「以时干为我」; BTDT §884 cũng vậy — NL-1 A, anh Dũng duyệt 11/12/2026"),
    ("CQ", 65, "此天乙乃时千也", "此天乙乃时干也",
     "ảnh CQ tr.pdf 65 chú ① 「此天乙乃时干也」 — NL-1 A, anh Dũng duyệt 11/12/2026"),
    ("TKCM", 133, "四季未月", "四季末月",
     "ảnh TKCM tr.pdf 133 [in 113] 「死于四季末月」 (休门) — Thủy Còi giao 22/12/2026"),
]


def ap_sua_tay(ma, trang_pdf, chu):
    """Áp các dòng SUA_TAY của (sách, trang) lên chữ trang; trả (chữ, số chỗ đã sửa)."""
    n = 0
    for s, tp, cu, moi, _ in SUA_TAY:
        if (s, tp) != (ma, trang_pdf):
            continue
        if chu.count(cu) != 1:
            raise ValueError(f"SUA_TAY {s} tr.pdf {tp}: 「{cu}」 có {chu.count(cu)} lần trong trang (phải đúng 1)")
        chu, n = chu.replace(cu, moi), n + 1
    return chu, n


def xu_ly(ma):
    tep = RA / ma / f"{ma}.trang.jsonl"
    if not tep.exists():
        return None
    ban = [json.loads(l) for l in tep.read_text(encoding="utf-8").splitlines() if l.strip()]
    ban.sort(key=lambda r: r["trang_pdf"])
    dem = Counter()
    for r in ban:
        chu = r["chu"]
        if r["nguon"] == "ocr":
            for ten, mau, thay in SUA:
                chu, n = mau.subn(thay, chu)
                dem[ten] += n
        r["chu_sua"] = chu
    # Trang đã soát ảnh (cong-cu-ai, việc soat-anh) thay bản OCR; vẫn giữ chữ thô ở cột "chu".
    tep_soat = RA / ma / f"{ma}.soat.jsonl"
    if tep_soat.exists():
        soat = {s["trang_pdf"]: s for s in map(json.loads, tep_soat.read_text(encoding="utf-8").splitlines()) if s}
        for r in ban:
            if r["trang_pdf"] in soat:
                r["chu_sua"] = soat[r["trang_pdf"]]["chu"]
                ti = soat[r["trang_pdf"]].get("trang_in", "").strip()
                if re.fullmatch(r"\d{1,3}|[" + SO_HAN + r"]{1,4}", ti):
                    r["trang_in_soat"] = han_sang_so(ti)
                r["nguon"] = r["nguon"] + "+soat-anh"
                dem["soát ảnh (thay cả trang)"] += 1
    for r in ban:
        r["chu_sua"], n = ap_sua_tay(ma, r["trang_pdf"], r["chu_sua"])
        dem["sửa tay theo ảnh (SUA_TAY)"] += n
    trang_in = suy_trang_in(ban)
    co = []
    with (RA / ma / f"{ma}.sua.jsonl").open("w", encoding="utf-8") as f, (RA / ma / f"{ma}.md").open("w", encoding="utf-8") as md:
        md.write(f"# {ma} — {SACH[ma]}\n\n")
        md.write("Văn bản máy đọc (OCR/lớp chữ), chỉ để tra cứu. Trích dẫn phải ghi trang và đối chiếu ảnh trang khi cần.\n\n")
        for r in ban:
            tp, cach = trang_in[r["trang_pdf"]]
            r["trang_in"], r["cach_trang_in"] = tp, cach
            c = []
            if r["nguon"] == "ocr" and (r["tin_tb"] is None or r["tin_tb"] < 0.8):
                c.append("tin-thap")
            if not r["chu"].strip():
                c.append("trong")
            if la_trang_bang(r["chu"]):
                c.append("bang-so-do")
            r["co"] = c
            if c:
                co.append((r["trang_pdf"], tp, c, r["tin_tb"]))
            f.write(json.dumps({k: r[k] for k in ("trang_pdf", "trang_in", "cach_trang_in", "nguon", "tin_tb", "tin_min", "co", "chu", "chu_sua")}, ensure_ascii=False) + "\n")
            md.write(f"\n<!-- {ma} | trang-pdf {r['trang_pdf']} | trang-in {tp if tp is not None else '?'} | {r['nguon']}"
                     f"{' | tin ' + str(r['tin_tb']) if r['tin_tb'] is not None else ''}{' | ' + ','.join(c) if c else ''} -->\n")
            md.write(r["chu_sua"].rstrip() + "\n")
    tin = [r["tin_tb"] for r in ban if r["tin_tb"] is not None]
    return {
        "ma": ma,
        "so_trang": len(ban),
        "ocr": sum(r["nguon"].startswith("ocr") for r in ban),
        "da_soat_anh": sum(r["nguon"].endswith("soat-anh") for r in ban),
        "lop_chu": sum(r["nguon"] == "lop-chu" for r in ban),
        "tin_tb": round(sum(tin) / len(tin), 3) if tin else None,
        "trang_in_doc_duoc": sum(r["cach_trang_in"] == "doc-duoc" for r in ban),
        "trang_in_suy_ra": sum(r["cach_trang_in"] == "suy-ra" for r in ban),
        "trang_in_khong": sum(r["trang_in"] is None for r in ban),
        "sua": dict(dem),
        "co": co,
    }


def xu_ly_docx(ma):
    """Sách .docx: thêm cột mục (tiêu đề nhỏ gần nhất) và ghép .md theo §đoạn."""
    tep = RA / ma / f"{ma}.doan.jsonl"
    if not tep.exists():
        return None
    ds = [json.loads(l) for l in tep.read_text(encoding="utf-8").splitlines() if l.strip()]
    quyen, muc = "", ""
    with (RA / ma / f"{ma}.md").open("w", encoding="utf-8") as md:
        md.write(f"# {ma} — {SACH[ma]}\n\nSách điện tử không có số trang: trích dẫn theo quyển · mục · §đoạn.\n\n")
        for d in ds:
            chu = d["chu"]
            if re.fullmatch(r"(奇门遁甲秘笈大全\s*)?卷[一二三四五六七八九十]+", chu):
                quyen, muc = chu.split()[-1] if " " in chu else chu.replace("奇门遁甲秘笈大全", "").strip(), ""
            elif len(chu) <= 16 and not re.search(r"[，。；：、！？]", chu):
                muc = chu
            d["quyen"], d["muc"] = quyen, muc
            md.write(f"\n<!-- {ma} | §{d['doan']} | {quyen} | {muc} -->\n{chu}\n")
    tep.write_text("\n".join(json.dumps(d, ensure_ascii=False) for d in ds) + "\n", encoding="utf-8")
    return {"ma": ma, "so_doan": len(ds)}


TEN_BAO_CAO = "BAO_CAO_CHUYEN_CHU.tu-dong.md"


def ghi_thay(tep, chu):
    """Ghi ra tệp tạm cùng thư mục rồi thay nguyên tử: bị ngắt giữa chừng thì bản cũ còn nguyên."""
    fd, tam = tempfile.mkstemp(dir=tep.parent, prefix=tep.name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(chu)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tam, tep)
    finally:
        if os.path.exists(tam):
            os.remove(tam)


def bao_cao(kq):
    co = [k["ma"] for k in kq]
    thieu = [ma for ma in SACH if ma not in co]
    ra = ["<!-- Tệp do hau_xu_ly.py sinh ra; sửa tay sẽ mất ở lần chạy sau. -->",
          "# Báo cáo chuyển chữ sách gốc" + (" (MỘT PHẦN)" if thieu else ""), "",
          f"- Sách có ({len(co)}/{len(SACH)}): {', '.join(co) or 'không có'}",
          f"- Sách thiếu (không chạy lượt này hoặc không có dữ liệu): {', '.join(thieu) or 'không'}", "",
          "| Sách | Trang PDF | OCR | Lớp chữ | Tin cậy TB | Trang in đọc được | suy ra | không xác định | Số chỗ sửa tự động | Trang cần soát |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    chi_tiet = []
    for k in kq:
        if "so_doan" in k:
            ra.append(f"| {k['ma']} | .docx, {k['so_doan']} đoạn | — | toàn bộ | — | — | — | — | 0 | 0 |")
            continue
        ra.append(f"| {k['ma']} | {k['so_trang']} | {k['ocr']} | {k['lop_chu']} | {k['tin_tb']} | {k['trang_in_doc_duoc']} | "
                  f"{k['trang_in_suy_ra']} | {k['trang_in_khong']} | {sum(k['sua'].values())} | {len(k['co'])} |")
        if k["co"]:
            chi_tiet.append(f"\n## {k['ma']}: trang cần soát\n")
            chi_tiet.append("Sửa tự động: " + ", ".join(f"{t} ×{n}" for t, n in sorted(k["sua"].items()) if n) + "\n")
            chi_tiet.append("| Trang PDF | Trang in | Cờ | Tin cậy |\n|---|---|---|---|")
            for p, tp, c, t in k["co"]:
                chi_tiet.append(f"| {p} | {tp if tp is not None else '?'} | {', '.join(c)} | {t} |")
    ghi_thay(RA / TEN_BAO_CAO, "\n".join(ra + chi_tiet) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--sach", nargs="*", action="extend")
    ns = ap.parse_args(argv)
    # Kiểm hết tham số trước khi ghi bất cứ gì.
    if ns.sach == []:
        ap.error("--sach cần ít nhất một mã sách")
    chon = list(dict.fromkeys(ns.sach or SACH))
    sai = [ma for ma in chon if ma not in SACH]
    if sai:
        ap.error(f"mã sách không có: {', '.join(sai)} (có: {', '.join(SACH)})")
    kq = []
    for ma in chon:
        k = xu_ly_docx(ma) if SACH[ma].endswith(".docx") else xu_ly(ma)
        if k:
            kq.append(k)
            print(ma, {x: y for x, y in k.items() if x != "co"}, "co:", len(k.get("co", [])))
    bao_cao(kq)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

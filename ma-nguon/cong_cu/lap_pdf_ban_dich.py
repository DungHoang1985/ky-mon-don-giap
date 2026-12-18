"""Dựng PDF bản dịch tiếng Việt của sách gốc, khổ A5 dọc, đọc trên iPad mini.

Cách dàn trang:
- Bản dịch chảy liên tục; đầu mỗi trang sách gốc có thanh "SÁCH ▸ tr.pdf N · tr.in M".
- Trang gốc có đồ hình hoặc bảng: ngay sau phần dịch của trang đó là một trang A5
  chứa ảnh trang gốc. Trang chỉ có chữ thì không ghép ảnh.
- Mục lục điều hướng (bookmark) theo tr.pdf, gom 20 trang một nhóm.

Nhận biết trang có đồ hình (lưu ở ban-dich-pdf/trang_co_hinh.csv):
1. Sửa tay trong ban-dich-pdf/sua_tay.csv (sach,trang_pdf,co_hinh,ly_do) được ưu tiên nhất.
2. Trang đã soát ảnh (van-ban-sach/<SÁCH>/<SÁCH>.soat.jsonl): theo cờ co_bang_so_do.
3. Trang chưa soát: máy dò trên ảnh trang (đường kẻ dài, hoặc ≥ 3 dòng có khoảng
   trống lớn giữa các cụm chữ, dấu hiệu bảng xếp cột hoặc hình vẽ).

Lệnh:
    python lap_pdf_ban_dich.py do-hinh [--sach MA ...]      # dò lại trang có hình
    python lap_pdf_ban_dich.py mau                           # bản mẫu vài trang
    python lap_pdf_ban_dich.py dung [--sach MA ...]          # dựng PDF đủ sách
"""
import argparse
import csv
import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import cv2
import markdown
import numpy as np
import pymupdf

GOC = Path(__file__).resolve().parents[2]
SACH_GOC = GOC / "sach-goc"
VAN_BAN = GOC / "van-ban-sach"
RA = GOC / "ban-dich-pdf"
CHROME = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

SACH = {
    "TKCM": dict(
        tep="than ky chi mon (truong chi xuan-cn).pdf",
        ten="Thần Kỳ Chi Môn", han="神奇之门",
        tac_gia="Trương Chí Xuân soạn · NXB Văn nghệ Hoa Sơn, 1999",
        vai="Sách chủ đạo Dương Bàn (bản 1)", ra="TKCM_Than_Ky_Chi_Mon_ban_dich.pdf"),
    "KNCM": dict(
        tep="khai ngo chi thu (truong chi xuan cn).pdf",
        ten="Khai Ngộ Chi Môn", han="开悟之门",
        tac_gia="Trương Chí Xuân chủ biên · NXB Nhân dân Tân Cương, 2004",
        vai="Sách chị em của Thần Kỳ Chi Môn (tham khảo Dương Bàn)", ra="KNCM_Khai_Ngo_Chi_Mon_ban_dich.pdf"),
    "CQ": dict(
        tep="ky mon chi quy (Chu Hạo Văn (Chu Tinh Nguyên)cn).pdf",
        ten="Kỳ Môn Chỉ Quy", han="奇门旨归",
        tac_gia="[Thanh] Chu Hạo Văn soạn · Trịnh Đồng biên hiệu · NXB Hoa Linh, 2013",
        vai="Sách chủ đạo Phi Bàn (bản 1)", ra="CQ_Ky_Mon_Chi_Quy_ban_dich.pdf"),
    "MP-LD": dict(
        tep="ky mon minh phap (lieu dong son phi phuc son nhan cn).pdf",
        ten="Kỳ Môn Độn Giáp Minh Pháp", han="奇门遁甲鸣法",
        tac_gia="Liêu Đông · Phi Phục Sơn Nhân soạn (bản có chú giải 2012)",
        vai="Sách chủ đạo Minh Pháp (bản 1)", ra="MP-LD_Minh_Phap_ban_dich.pdf"),
    "MP-TXL": dict(
        tep="ky mon minh phap (Tran Xuan Lam cn).pdf",
        ten="Bài giảng Minh Pháp Kỳ Môn (2024)", han="奇门鸣法",
        tac_gia="Long Phục Sơn Nhân (bản MP-LD in Phi Phục Sơn Nhân) truyền · Trần Xuân Lâm chỉnh lý",
        vai="Tài liệu giảng Minh Pháp", ra="MP-TXL_Bai_giang_Minh_Phap_ban_dich.pdf"),
}

# Bản mẫu: trang chữ, trang đồ hình, trang bảng cục, trang PDF có lớp chữ.
MAU = {"TKCM": [97, 98, 118], "CQ": [16, 57, 77], "MP-LD": [4], "MP-TXL": [7]}

DO_RONG_ANH = 1600  # px, đủ nét khi phóng to trên iPad, file không quá nặng


# ───────────────────────── dò trang có đồ hình ─────────────────────────

def _anh_xam(page, dpi=100):
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w)


def dac_trung_trang(page, bo_ke_dau_trang=False):
    """Đặc trưng bố cục: hl/vl = tổng độ dài đường kẻ ngang/dọc (theo bề rộng/cao khối chữ);
    gap = số dòng có khoảng trống lớn giữa hai cụm mực."""
    a = _anh_xam(page)
    b = cv2.adaptiveThreshold(a, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 25, 15)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    hs = [s[3] for s in st[1:] if 4 < s[3] < 60 and 4 < s[2] < 60]
    c = int(np.median(hs)) if hs else 12  # cỡ chữ (px)
    Hh, Ww = b.shape
    giu = np.zeros(n, bool)
    for i, (x, y, w, h, dt) in enumerate(st[1:], 1):
        if dt < 6:
            continue
        if x <= 1 or y <= 1 or x + w >= Ww - 1 or y + h >= Hh - 1:
            continue  # chạm mép ảnh: bóng quét
        if h > 0.5 * Hh and w < 0.06 * Ww and (x < 0.12 * Ww or x + w > 0.88 * Ww):
            continue  # sọc dọc sát mép: bóng gáy sách
        giu[i] = True
    k = np.where(giu[lab], 255, 0).astype(np.uint8)
    ys, xs = np.nonzero(k)
    if len(xs) == 0:
        return dict(hl=0, vl=0, gap=0)
    x0, x1 = np.percentile(xs, [1, 99]).astype(int)
    y0, y1 = np.percentile(ys, [1, 99]).astype(int)
    k = k[y0:y1, x0:x1]
    H, W = k.shape
    if H < 20 or W < 20:
        return dict(hl=0, vl=0, gap=0)
    hk = cv2.morphologyEx(k, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(20, W // 8), 1)))
    vk = cv2.morphologyEx(k, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(20, H // 10))))
    if bo_ke_dau_trang:  # KNCM: mỗi trang có đường kẻ đậm dưới tiêu đề đầu trang
        hk[: int(H * 0.08)] = 0
    hl, vl = hk.sum() / 255 / W, vk.sum() / 255 / H
    hang = (k > 0).sum(1) > 0
    gap, y = 0, 0
    while y < H:
        if not hang[y]:
            y += 1
            continue
        y2 = y
        while y2 < H and hang[y2]:
            y2 += 1
        if y2 - y >= c * 0.5:
            cot = np.nonzero((k[y:y2] > 0).any(0))[0]
            cum = []
            for x in cot:
                if cum and x - cum[-1][1] <= c:
                    cum[-1][1] = x
                else:
                    cum.append([x, x])
            while cum and cum[0][1] - cum[0][0] < 2.5 * c and cum[0][0] < 0.12 * W:
                cum.pop(0)  # cột tiêu đề dọc, số trang sát mép
            while cum and cum[-1][1] - cum[-1][0] < 2.5 * c and cum[-1][1] > 0.88 * W:
                cum.pop()
            if len(cum) >= 2:
                g = max(cum[i + 1][0] - cum[i][1] for i in range(len(cum) - 1))
                if g > 3.2 * c and cum[-1][1] - cum[0][0] > 0.45 * W:
                    gap += 1
        y = y2
    return dict(hl=round(float(hl), 2), vl=round(float(vl), 2), gap=gap)


def may_doan_co_hinh(ma, f):
    if ma == "CQ":  # CQ có cột tiêu đề dọc in sẵn ở lề, bỏ tín hiệu đường dọc
        return f["hl"] >= 1 or f["gap"] >= 3
    return f["hl"] >= 1 or f["vl"] >= 1 or f["gap"] >= 3


def doc_soat(ma):
    tep = VAN_BAN / ma / f"{ma}.soat.jsonl"
    co = {}
    if tep.exists():
        for dong in tep.read_text(encoding="utf-8").splitlines():
            if dong.strip():
                r = json.loads(dong)
                co[r["trang_pdf"]] = bool(r.get("co_bang_so_do"))
    return co


def doc_sua_tay():
    tep = RA / "sua_tay.csv"
    sua = {}
    if tep.exists():
        with tep.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                sua[(r["sach"], int(r["trang_pdf"]))] = (r["co_hinh"].strip() == "1", r.get("ly_do", ""))
    return sua


def do_hinh(ds_sach):
    """Dò lại và ghi trang_co_hinh.csv (giữ dòng của sách không dò lại)."""
    RA.mkdir(exist_ok=True)
    tep = RA / "trang_co_hinh.csv"
    cu = [r for r in doc_bang_hinh_tho() if r["sach"] not in ds_sach]
    moi = []
    for ma in ds_sach:
        d = pymupdf.open(SACH_GOC / SACH[ma]["tep"])
        soat = doc_soat(ma)
        for i in range(d.page_count):
            f = dac_trung_trang(d[i], bo_ke_dau_trang=(ma == "KNCM"))
            moi.append(dict(sach=ma, trang_pdf=i + 1, soat=("" if (i + 1) not in soat else int(soat[i + 1])),
                            may=int(may_doan_co_hinh(ma, f)), **f))
        print(f"{ma}: dò xong {d.page_count} trang", flush=True)
    with tep.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sach", "trang_pdf", "soat", "may", "hl", "vl", "gap"])
        w.writeheader()
        w.writerows(cu + moi)


def doc_bang_hinh_tho():
    tep = RA / "trang_co_hinh.csv"
    if not tep.exists():
        return []
    with tep.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def trang_co_hinh(ma):
    """Tập trang có đồ hình của một sách và lý do quyết định từng trang."""
    bang = [r for r in doc_bang_hinh_tho() if r["sach"] == ma]
    if not bang:
        do_hinh([ma])
        bang = [r for r in doc_bang_hinh_tho() if r["sach"] == ma]
    sua = doc_sua_tay()
    ket = {}
    for r in bang:
        p = int(r["trang_pdf"])
        if (ma, p) in sua:
            ket[p] = (sua[(ma, p)][0], "sửa tay")
        elif r["soat"] != "":
            ket[p] = (r["soat"] == "1", "soát ảnh")
        else:
            ket[p] = (r["may"] == "1", "máy dò")
    return ket


# ───────────────────────── đọc bản dịch ─────────────────────────

MOC = re.compile(r"<!-- (\S+) \| trang-pdf (\d+) \| trang-in *([^ ]*) -->")


def tr_in_tu_sua(ma):
    """Số trang in theo <SÁCH>.sua.jsonl, dùng khi dấu trang của bản dịch để trống."""
    tep = VAN_BAN / ma / f"{ma}.sua.jsonl"
    kq = {}
    if tep.exists():
        for dong in tep.read_text(encoding="utf-8").splitlines():
            if dong.strip():
                r = json.loads(dong)
                if r.get("trang_in") is not None:
                    kq[r["trang_pdf"]] = str(r["trang_in"])
    return kq


def doc_ban_dich(ma):
    t = (VAN_BAN / ma / f"{ma}.dich.md").read_text(encoding="utf-8")
    phan = MOC.split(t)
    so_dau = len(re.findall(r"^<!-- ", t, flags=re.M))
    if (len(phan) - 1) // 4 != so_dau:
        sys.exit(f"{ma}: {so_dau} dấu trang nhưng chỉ đọc được {(len(phan) - 1) // 4}; sửa mẫu MOC.")
    du_phong = tr_in_tu_sua(ma)
    trang = []
    for i in range(1, len(phan), 4):
        p = int(phan[i + 1])
        tin = phan[i + 2].strip()
        if tin in ("", "?", "None"):
            tin = du_phong.get(p, "")
        trang.append(dict(trang_pdf=p, trang_in=tin, md=phan[i + 3].strip()))
    return trang


MD = markdown.Markdown(extensions=["tables", "nl2br", "sane_lists"])


def md_sang_html(s):
    # tiêu đề do máy dịch đặt tùy trang, cỡ không đều: hạ về một cỡ
    s = re.sub(r"^#{1,6} +", "### ", s, flags=re.M)
    MD.reset()
    h = MD.convert(s)
    # bảng của bản dịch dùng hàng tiêu đề rỗng "| | | |": bỏ hàng đó
    h = re.sub(r"<thead>\s*<tr>(?:\s*<th[^>]*>\s*</th>)+\s*</tr>\s*</thead>", "", h)
    # bảng bàn cục (ô nhiều dòng): thu gọn
    h = re.sub(r"<table>(?=(?:(?!</table>).)*<br)", '<table class="ban">', h, flags=re.S)
    # đoạn chỉ có chữ đậm (tiêu đề nhỏ như "Giờ Giáp Tý"): đi liền với phần sau
    return re.sub(r"<p><strong>([^<]*)</strong></p>", r'<p class="td"><strong>\1</strong></p>', h)


# ───────────────────────── ảnh trang gốc ─────────────────────────

def luu_anh_trang(d, so_trang, thu_muc):
    page = d[so_trang - 1]
    rong_pt = page.rect.width
    anh = page.get_images()
    dpi = 200
    if len(anh) == 1:  # trang quét: không phóng to hơn ảnh gốc
        rong_px = d.extract_image(anh[0][0])["width"]
        dpi = min(dpi, rong_px / (rong_pt / 72))
    dpi = int(min(dpi, DO_RONG_ANH / (rong_pt / 72)))
    pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    tep = thu_muc / f"tr{so_trang:03d}.jpg"
    tep.write_bytes(pix.tobytes("jpeg", jpg_quality=80))
    return tep


# ───────────────────────── HTML ─────────────────────────

CSS = """
@page { size: A5 portrait; margin: 11mm 9mm 12mm 9mm;
  @bottom-center { content: counter(page); font: 9pt Cambria, serif; color: #888; }
  @top-right { content: "%(dau)s"; font: 8pt Cambria, serif; color: #aaa; } }
@page anh { margin: 6mm 5mm 9mm 5mm; @top-right { content: none; } }
html { font-family: Cambria, "Times New Roman", "Microsoft YaHei", SimSun, "SimSun-ExtG", serif;
  font-size: 12.5pt; line-height: 1.5; color: #111; }
body { margin: 0; }
p { margin: 0 0 .45em 0; text-align: justify; hyphens: auto; }
h3 { font-size: 13pt; margin: .7em 0 .35em; line-height: 1.3; }
strong { font-weight: 700; }
.moc { break-after: avoid; margin: 1.1em 0 .5em; padding: 2px 6px; background: #eef1f5;
  border-left: 3px solid #5b7aa6; font-size: 9pt; color: #44546a; letter-spacing: .02em; }
.moc b { color: #1f3a60; }
.moc.dau { margin-top: 0; }
blockquote { margin: .4em 0 .7em; padding: 3px 7px; border-left: 2px solid #c9b77a; background: #faf7ee;
  font-size: 10pt; line-height: 1.4; color: #5a4d2a; }
blockquote p { margin: 0; text-align: left; }
table { border-collapse: collapse; margin: .4em auto .8em; font-size: 9.5pt; line-height: 1.3;
  break-inside: avoid; max-width: 100%%; }
table.ban { font-size: 8.8pt; line-height: 1.18; margin: .2em auto .55em; }
table.ban td, table.ban th { padding: 1px 3px; font-weight: normal; }
p.td { break-after: avoid; margin: .5em 0 .2em; text-align: left; }
td, th { border: 1px solid #999; padding: 2px 4px; vertical-align: top; text-align: center; }
thead th:empty, thead tr:has(th:empty) { padding: 0; border: none; height: 0; }
.anh { page: anh; break-before: page; break-after: page; height: 189mm; display: flex;
  flex-direction: column; align-items: center; justify-content: flex-start; }
.anh img { max-width: 100%%; max-height: 182mm; object-fit: contain; border: 1px solid #ddd; }
.anh .chu-anh { font-size: 8.5pt; color: #44546a; margin-bottom: 1.5mm; }
.bia { break-after: page; height: 185mm; display: flex; flex-direction: column; justify-content: center;
  text-align: center; }
.bia .ten { font-size: 22pt; font-weight: 700; line-height: 1.25; }
.bia .han { font-size: 20pt; margin: .2em 0 .6em; font-family: SimSun, "Microsoft YaHei", serif; }
.bia .tg { font-size: 11pt; color: #333; }
.bia .vai { font-size: 10.5pt; color: #5b7aa6; margin-top: .5em; }
.bia .canh-bao { margin: 1.6em auto 0; width: 88%%; font-size: 9.5pt; text-align: left; line-height: 1.45;
  border: 1px solid #c9b77a; background: #faf7ee; padding: 6px 9px; }
.bia .canh-bao p { text-align: left; margin: 0 0 .3em; }
.bia .ngay { margin-top: 1.4em; font-size: 9pt; color: #777; }
"""


def html_bia(ma, ghi_them=""):
    s = SACH[ma]
    return f"""<section class="bia">
<div class="ten">{html.escape(s['ten'])}</div><div class="han">{s['han']}</div>
<div class="tg">{html.escape(s['tac_gia'])}</div><div class="vai">{html.escape(s['vai'])}</div>
<div class="canh-bao">
<p><b>Bản dịch máy (qua API), chưa hiệu đính.</b> Khi dùng làm căn cứ, đối chiếu nguyên văn hoặc ảnh trang gốc.</p>
<p><b>Cách đọc:</b> thanh xanh "{ma} ▸ tr.pdf N · tr.in M" đánh dấu đầu trang N của file PDF sách gốc
(tr.pdf là số trang dùng trong BAN_GIAO và bảng quy tắc; tr.in là số in trên trang sách).
Trang gốc có đồ hình hoặc bảng thì ảnh trang gốc nằm ở trang ngay sau phần dịch của trang đó.
Ô vàng là ghi chú của người dịch.</p>
<p><b>Tài liệu nội bộ dự án Kỳ Môn Độn Giáp.</b> Không phát hành ra ngoài.</p>
{ghi_them}
</div>
<div class="ngay">Dựng ngày {date.today():%d/%m/%Y}</div>
</section>"""


def html_sach(ma, chon=None, thu_anh=None, ghi_bia=""):
    """chon: danh sách tr.pdf cần lấy (None = cả sách)."""
    s = SACH[ma]
    d = pymupdf.open(SACH_GOC / s["tep"])
    hinh = trang_co_hinh(ma)
    phan = [html_bia(ma, ghi_bia)]
    dau = True
    for t in doc_ban_dich(ma):
        p = t["trang_pdf"]
        if chon is not None and p not in chon:
            continue
        tin = "" if not t["trang_in"] else f" · tr.in {html.escape(t['trang_in'])}"
        phan.append(f'<div class="moc{" dau" if dau else ""}" data-trang="{p}"><b>{ma} ▸ tr.pdf {p}</b>{tin}</div>')
        dau = False
        phan.append(md_sang_html(t["md"]) if t["md"] else "<p><i>(Trang trống)</i></p>")
        co, ly_do = hinh.get(p, (False, ""))
        if co:
            anh = luu_anh_trang(d, p, thu_anh)
            phan.append(f'<section class="anh"><div class="chu-anh">Ảnh trang gốc · {ma} ▸ tr.pdf {p}{tin}</div>'
                        f'<img src="{anh.relative_to(thu_anh.parent).as_posix()}"></section>')
            dau = True
    dau_trang = html.escape(f"{s['ten']}").replace('"', "")
    return ("<!doctype html><html lang='vi'><head><meta charset='utf-8'>"
            f"<title>{html.escape(s['ten'])} — bản dịch</title><style>{CSS % {'dau': dau_trang}}</style></head>"
            f"<body>{''.join(phan)}</body></html>")


# ───────────────────────── in PDF, gắn mục lục ─────────────────────────

def tim_chrome():
    for c in CHROME:
        if c.exists():
            return c
    sys.exit("Không thấy Chrome hoặc Edge.")


def in_pdf(tep_html, tep_pdf):
    tam = tep_pdf.with_suffix(".tam.pdf")
    subprocess.run([str(tim_chrome()), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--run-all-compositor-stages-before-draw", "--virtual-time-budget=60000",
                    f"--print-to-pdf={tam}", tep_html.resolve().as_uri()],
                   check=True, capture_output=True, timeout=1800)
    return tam


MOC_PDF = re.compile(r"(\S+) ▸ tr\.pdf (\d+)")


def gan_muc_luc(tam, tep_pdf, ma, tieu_de):
    d = pymupdf.open(tam)
    toc, nhom = [], None
    for i, page in enumerate(d):
        for dong in page.get_text().splitlines():
            m = MOC_PDF.search(dong)
            if not m or m.group(1) != ma:
                continue
            p = int(m.group(2))
            anh = "Ảnh trang gốc" in dong
            g = (p - 1) // 20
            if g != nhom:
                toc.append([1, f"tr.pdf {g * 20 + 1}–{g * 20 + 20}", i + 1])
                nhom = g
            toc.append([2, f"tr.pdf {p}" + (" — ảnh gốc" if anh else ""), i + 1])
    d.set_toc(toc)
    d.set_metadata({"title": tieu_de, "author": SACH[ma]["tac_gia"], "subject": "Bản dịch nội bộ dự án KMDG",
                    "creator": "lap_pdf_ban_dich.py"})
    d.save(tep_pdf, garbage=3, deflate=True)
    d.close()
    tam.unlink()
    return len(toc)


def dung_mot(ma, chon, thu_muc, ten_ra, ghi_bia=""):
    thu_anh = thu_muc / f"anh-{ma}"
    thu_anh.mkdir(parents=True, exist_ok=True)
    tep_html = thu_muc / f"{ma}.html"
    tep_html.write_text(html_sach(ma, chon, thu_anh, ghi_bia), encoding="utf-8")
    tam = in_pdf(tep_html, thu_muc / ten_ra)
    n = gan_muc_luc(tam, thu_muc / ten_ra, ma, f"{SACH[ma]['ten']} — bản dịch")
    d = pymupdf.open(thu_muc / ten_ra)
    print(f"{ma}: {thu_muc / ten_ra}  ({d.page_count} trang A5, {(thu_muc / ten_ra).stat().st_size / 1e6:.1f} MB, "
          f"{n} mục lục)", flush=True)


def kiem(ds_sach):
    """Kiểm file PDF đã dựng: đủ từng tr.pdf, ảnh gốc đúng tập trang có hình, không trang trắng."""
    loi = 0
    for ma in ds_sach:
        d = pymupdf.open(RA / SACH[ma]["ra"])
        toc = d.get_toc()
        trang = [int(t[1].split()[1]) for t in toc if t[0] == 2 and "ảnh gốc" not in t[1]]
        anh = [t for t in toc if t[0] == 2 and "ảnh gốc" in t[1]]
        can_trang = [t["trang_pdf"] for t in doc_ban_dich(ma)]
        can_anh = {p for p, (c, _) in trang_co_hinh(ma).items() if c}
        dieu = {
            "đủ tr.pdf, không lặp": sorted(trang) == sorted(can_trang) and len(trang) == len(set(trang)),
            "ảnh gốc đúng tập trang có hình": {int(t[1].split()[1]) for t in anh} == can_anh and len(anh) == len(can_anh),
            "mỗi trang ảnh có 1 ảnh": all(len(d[t[2] - 1].get_images()) == 1 for t in anh),
            "mục lục đúng thứ tự": all(toc[i][2] <= toc[i + 1][2] for i in range(len(toc) - 1)),
            "không trang trắng": not [p for p in d if not p.get_text().strip() and not p.get_images()],
        }
        hong = [k for k, v in dieu.items() if not v]
        loi += len(hong)
        print(f"{ma}: {d.page_count} trang A5, {len(trang)} tr.pdf, {len(anh)} ảnh gốc — "
              + ("ĐẠT" if not hong else "HỎNG: " + "; ".join(hong)))
    sys.exit(1 if loi else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["do-hinh", "mau", "dung", "kiem"])
    ap.add_argument("--sach", nargs="+", default=list(SACH))
    a = ap.parse_args()
    if a.lenh == "do-hinh":
        do_hinh(a.sach)
    elif a.lenh == "mau":
        thu = RA / "_mau"
        for ma, ds in MAU.items():
            ghi = f"<p><b>BẢN MẪU</b>: chỉ gồm tr.pdf {', '.join(map(str, ds))}.</p>"
            dung_mot(ma, set(ds), thu, f"MAU_{ma}.pdf", ghi)
        # gộp các mẫu thành một file để duyệt
        gop = pymupdf.open()
        toc = []
        for ma in MAU:
            m = pymupdf.open(thu / f"MAU_{ma}.pdf")
            dau = gop.page_count
            toc.append([1, SACH[ma]["ten"], dau + 1])
            toc += [[l + 1, t, p + dau] for l, t, p in m.get_toc()]
            gop.insert_pdf(m)
        gop.set_toc(toc)
        gop.save(RA / "MAU_ban_dich_A5.pdf", garbage=3, deflate=True)
        print("Gộp:", RA / "MAU_ban_dich_A5.pdf", gop.page_count, "trang")
    elif a.lenh == "kiem":
        kiem(a.sach)
    else:
        for ma in a.sach:
            dung_mot(ma, None, RA / "_tam", SACH[ma]["ra"])
            (RA / "_tam" / SACH[ma]["ra"]).replace(RA / SACH[ma]["ra"])
        kiem(a.sach)


if __name__ == "__main__":
    main()

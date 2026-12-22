"""Chuyển sách trong sach-goc/ thành văn bản tra cứu theo trang (van-ban-sach/).

Cách làm (học từ chuyen_doi_tep.py của dự án pháp lý):
- Trang PDF có lớp chữ thì lấy lớp chữ; trang ảnh quét thì OCR bằng RapidOCR (chữ Hán).
- Mỗi sách ghi một tệp JSONL: mỗi dòng là một trang PDF, có chữ thô, độ tin cậy, nguồn.
- Chạy lại thì bỏ qua trang đã làm (chạy tiếp được khi bị ngắt).

Lệnh:
    python ocr_sach.py chay [--sach MA ...]     # OCR / trích chữ
    python ocr_sach.py danh-sach                # in bảng mã sách
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
SACH_GOC = GOC / "sach-goc"
RA = GOC / "van-ban-sach"

# Mã sách -> tên tệp trong sach-goc/. Mã dùng trong cột "sách" của bảng quy tắc.
SACH = {
    "TKCM": "than ky chi mon (truong chi xuan-cn).pdf",
    "KNCM": "khai ngo chi thu (truong chi xuan cn).pdf",
    "CQ": "ky mon chi quy (Chu Hạo Văn (Chu Tinh Nguyên)cn).pdf",
    "MP-LD": "ky mon minh phap (lieu dong son phi phuc son nhan cn).pdf",
    "MP-CB": "ky mon minh phap (cổ bản cn).pdf",
    "MP-TXL": "ky mon minh phap (Tran Xuan Lam cn).pdf",
    "DT-T": "ky mon dien tuong - thuong (long phuc son nhan cn).pdf",
    "DT-H": "ky mon dien tuong - ha (long phuc son nhan cn).pdf",
    "XY-T": "5. ky mon xu yeu (long phuc son nhan - thuong).pdf",
    "XY-H": "6. ky mon xu yeu (long phuc son nhan - ha).pdf",
    "TQ": "Truong Quang-Kỳ Môn Độn Giáp Quái Lệ Tập Cẩm (Phi bàn - mới).pdf",
    "BTDT-TG": "Kỳ Môn Độn Giáp Bí Tịch Đại Toàn tuong giai (Truong chi xuan cn).pdf",
    "BTDT": "Ky mon don giap bi tich dai toan (gia cat vu hau - luu ba on cn).docx",
    "DGDN": "don giap dien nghia (trinh dao sinh cn).docx",
}

CJK = re.compile(r"[一-鿿]")
SAN_LOP_CHU = 30  # tối thiểu số chữ Hán để coi trang có lớp chữ thật


def doc_da_lam(tep):
    xong = set()
    if tep.exists():
        for dong in tep.read_text(encoding="utf-8").splitlines():
            if dong.strip():
                xong.add(json.loads(dong)["trang_pdf"])
    return xong


def sap_dong(ket_qua):
    """Xếp dòng OCR từ trên xuống, trái sang phải (sách in ngang)."""
    dong = []
    for hop, chu, tin in ket_qua:
        y = sum(p[1] for p in hop) / 4
        x = min(p[0] for p in hop)
        cao = max(p[1] for p in hop) - min(p[1] for p in hop)
        dong.append((y, x, cao, chu, float(tin)))
    dong.sort(key=lambda d: (d[0], d[1]))
    # gộp các ô cùng hàng (lệch y nhỏ hơn nửa chiều cao) thành một dòng
    hang = []
    for d in dong:
        if hang and abs(d[0] - hang[-1][-1][0]) < max(d[2], 10) * 0.5:
            hang[-1].append(d)
        else:
            hang.append([d])
    ra = []
    for h in hang:
        h.sort(key=lambda d: d[1])
        ra.append(("  ".join(d[3] for d in h), [d[4] for d in h]))
    return ra


def lam_pdf(ma, tep, ocr):
    import fitz

    ra = RA / ma / f"{ma}.trang.jsonl"
    ra.parent.mkdir(parents=True, exist_ok=True)
    xong = doc_da_lam(ra)
    d = fitz.open(tep)
    with ra.open("a", encoding="utf-8") as f:
        for i in range(d.page_count):
            so = i + 1
            if so in xong:
                continue
            t0 = time.time()
            trang = d[i]
            lop = trang.get_text().strip()
            if len(CJK.findall(lop)) >= SAN_LOP_CHU:
                ban = {"nguon": "lop-chu", "chu": lop, "tin_tb": None, "tin_min": None}
            else:
                anh = trang.get_pixmap(dpi=200).tobytes("png")
                kq, _ = ocr(anh)
                if kq:
                    dong = sap_dong(kq)
                    tin = [t for _, ts in dong for t in ts]
                    ban = {
                        "nguon": "ocr",
                        "chu": "\n".join(c for c, _ in dong),
                        "tin_tb": round(sum(tin) / len(tin), 3),
                        "tin_min": round(min(tin), 3),
                    }
                else:
                    ban = {"nguon": "ocr", "chu": "", "tin_tb": None, "tin_min": None}
            ban = {"trang_pdf": so, **ban, "giay": round(time.time() - t0, 1)}
            f.write(json.dumps(ban, ensure_ascii=False) + "\n")
            f.flush()
            print(f"{ma} {so}/{d.page_count} {ban['nguon']} {ban['giay']}s", flush=True)


def lam_docx(ma, tep):
    """Sách điện tử .docx không có số trang: đánh số đoạn §N, ghi quyển/mục gần nhất."""
    import docx

    ra = RA / ma / f"{ma}.doan.jsonl"
    ra.parent.mkdir(parents=True, exist_ok=True)
    D = docx.Document(tep)
    muc = ""
    n = 0
    with ra.open("w", encoding="utf-8") as f:
        for p in D.paragraphs:
            chu = p.text.strip()
            if not chu:
                continue
            ten_kieu = (p.style.name or "").lower()
            if ten_kieu.startswith("heading") or re.match(r"^卷[一二三四五六七八九十百]+", chu) and len(chu) < 30:
                muc = chu
            n += 1
            f.write(json.dumps({"doan": n, "muc": muc, "kieu": p.style.name, "chu": chu}, ensure_ascii=False) + "\n")
    print(f"{ma}: {n} đoạn")


def main():
    ap = argparse.ArgumentParser()
    lenh = ap.add_subparsers(dest="lenh", required=True)
    a = lenh.add_parser("chay")
    a.add_argument("--sach", nargs="*", default=list(SACH))
    lenh.add_parser("danh-sach")
    ns = ap.parse_args()
    if ns.lenh == "danh-sach":
        for ma, ten in SACH.items():
            print(f"{ma:8} {ten}")
        return
    ocr = None
    for ma in ns.sach:
        tep = SACH_GOC / SACH[ma]
        if tep.suffix == ".docx":
            lam_docx(ma, tep)
            continue
        if ocr is None:
            from rapidocr_onnxruntime import RapidOCR

            ocr = RapidOCR()
        lam_pdf(ma, tep, ocr)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

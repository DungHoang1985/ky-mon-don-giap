"""Kiểm bằng máy bảng quy tắc và quy tắc nháp từ API.

1. Mỗi dòng phải có sách, vị trí (trang hoặc §) và trang in, không rỗng.
2. khoa_tra (cụm chữ Hán) phải có thật trong văn bản ở đúng trang/§ được dẫn
   (so sau khi bỏ dấu câu, khoảng trắng; cho phép lệch ±1 trang và câu vắt sang trang sau).
   Khóa chép từ ô sơ đồ cửu cung (chữ rời trong ô) không liền nhau trong văn bản: chấp nhận
   mức yếu "khop-o" khi mọi chữ của khóa đều có trên trang (đếm riêng, không tính là khớp liền).
3. Mã quy tắc không trùng (bảng chính).
4. Bảng chính: nguồn phụ (cột nguon_phu) cũng kiểm khóa như trên; biến thể phải có trong
   quy-tac/bien_the.csv; trong mỗi chủ đề và phái, dòng của sách chủ đạo đứng trước.

    python kiem_quy_tac.py                 # bảng chính quy-tac/quy_tac_L0_L2.csv, quy_tac_L3.csv, quy_tac_L4.csv, quy_tac_L5.csv
    python kiem_quy_tac.py --nhap          # quy-tac/_nhap-api/quy_tac_nhap.jsonl, ghi cột kiem_khoa
Thoát 1 nếu bảng chính có lỗi.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

from ocr_sach import RA
from hau_xu_ly import SUA

GOC = Path(__file__).resolve().parents[2]
BO = re.compile(r"[\s，。、；：！？“”‘’「」『』（）()《》〈〉【】\[\]·…—\-,.;:!?\"'*|<>/]|br")

# Sách chủ đạo bản 1 (CLAUDE.md quy tắc 2); dòng "Chung" lấy sách chủ đạo nào cũng được.
CHU_DAO = {"Dương Bàn": {"TKCM"}, "Phi Bàn": {"CQ"}, "Minh Pháp": {"MP-LD"}, "Chung": {"TKCM", "CQ", "MP-LD"}}
# Một nguồn phụ: "CQ tr.pdf 24 [in 12] 「khóa」" hoặc "DGDN §217; §522 [in …] 「khóa」"; ngăn nhau bằng " | ".
NGUON_PHU = re.compile(r"([A-Z][A-Z-]*) ((?:tr\.pdf |§)[^\[「|]*?)\s*(?:\[[^\]]*\])?\s*「([^」]*)」")


def chuan(s):
    s = BO.sub("", s)
    for _, mau, thay in SUA:  # cùng phép sửa OCR để khóa và văn bản khớp nhau
        s = mau.sub(thay, s)
    return s


_cache = {}


def van_ban(ma):
    if ma in _cache:
        return _cache[ma]
    trang = {}
    for ten in (f"{ma}.sua.jsonl", f"{ma}.doan.jsonl"):
        p = RA / ma / ten
        if p.exists():
            for d in map(json.loads, p.read_text(encoding="utf-8").splitlines()):
                trang[d.get("trang_pdf", d.get("doan"))] = chuan(d.get("chu_sua", d.get("chu", "")))
    _cache[ma] = trang
    return trang


def cac_vi_tri(vt):
    """'§213; §219–§220' -> [213, 219, 220]; '12' -> [12]."""
    ra = []
    for a, b in re.findall(r"(\d+)(?:\s*[–-]\s*§?(\d+))?", str(vt)):
        a = int(a)
        ra.extend(range(a, int(b) + 1) if b and int(b) - a < 50 else [a])
    return ra


def khoa_co_that(ma, vi_tri, khoa, lech=1):
    """True: khớp liền · "khop-o": khớp theo ô sơ đồ · False: không thấy · None: không có khóa."""
    if not khoa:
        return None
    tr = van_ban(ma)
    k = chuan(khoa)
    if not k:
        return None
    gan = [q for p in cac_vi_tri(vi_tri) for q in range(p - lech, p + lech + 1)]
    for q in gan:
        if k in tr.get(q, "") + tr.get(q + 1, ""):
            return True
    for q in gan:
        t = tr.get(q, "")
        if t and all(c in t for c in k):
            return "khop-o"
    return False


def doc_bien_the():
    p = GOC / "quy-tac" / "bien_the.csv"
    if not p.exists():
        return set()
    with p.open(encoding="utf-8") as f:
        return {d["ma"] for d in csv.DictReader(f)}


# Bảng quy tắc kiểm, mã không được trùng giữa các bảng. Giá trị: có nhận khóa khớp theo ô sơ đồ hay không
# (bảng L3, L4 trích từ câu văn, không có sơ đồ: khớp rời là lỗi).
BANG = {"quy_tac_L0_L2.csv": True, "quy_tac_L3.csv": False, "quy_tac_L4.csv": False, "quy_tac_L5.csv": False}


def kiem_bang():
    tong, ma_da = 0, set()
    for ten, nhan_o in BANG.items():
        if (GOC / "quy-tac" / ten).exists():
            tong |= kiem_mot_bang(ten, ma_da, nhan_o)
    return tong


def kiem_mot_bang(ten, ma_da, nhan_o=True):
    p = GOC / "quy-tac" / ten
    loi, o, bt, so = [], 0, doc_bien_the(), len(ma_da)
    qua_tham_khao = set()  # (chủ đề, phái) đã gặp dòng của sách không chủ đạo
    with p.open(encoding="utf-8") as f:
        for i, d in enumerate(csv.DictReader(f), start=2):
            if not d["sach"] or not d["vi_tri"] or not d.get("trang_in", "?"):
                loi.append(f"dòng {i} {d['ma']}: thiếu sách, vị trí hoặc trang in")
            if d["ma"] in ma_da:
                loi.append(f"dòng {i}: trùng mã {d['ma']}")
            ma_da.add(d["ma"])
            ok = khoa_co_that(d["sach"], d["vi_tri"], d["khoa_tra"])
            if not ok or (ok == "khop-o" and not nhan_o):
                loi.append(f"dòng {i} {d['ma']}: khóa tra '{d['khoa_tra']}' không thấy liền ở {d['sach']} {d['vi_tri']}")
            o += ok == "khop-o"
            for sach, vt, khoa in NGUON_PHU.findall(d.get("nguon_phu", "")):
                k = khoa_co_that(sach, vt, khoa)
                if not k or (k == "khop-o" and not nhan_o):
                    loi.append(f"dòng {i} {d['ma']}: nguồn phụ '{khoa}' không thấy ở {sach} {vt}")
            for v in filter(None, map(str.strip, d.get("bien_the", "").split(";"))):
                if v.split("=")[0] not in bt:
                    loi.append(f"dòng {i} {d['ma']}: biến thể '{v}' chưa có trong bien_the.csv")
            nhom = (d["chu_de"], d["phai"])
            if d["sach"] in CHU_DAO.get(d["phai"], set()):
                if nhom in qua_tham_khao:
                    loi.append(f"dòng {i} {d['ma']}: sách chủ đạo đứng sau sách tham khảo trong {nhom}")
            else:
                qua_tham_khao.add(nhom)
    print(f"{ten}: {len(ma_da) - so} dòng ({o} khóa khớp theo ô sơ đồ), {len(loi)} lỗi")
    for l in loi:
        print("  LỖI", l)
    return 1 if loi else 0


def kiem_nhap():
    p = GOC / "quy-tac" / "_nhap-api" / "quy_tac_nhap.jsonl"
    ds = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    dem = {True: 0, False: 0, None: 0, "sua-vi-tri": 0, "khop-o": 0}
    for d in ds:
        if d.get("kiem_khoa") != "sua-vi-tri":
            d["kiem_khoa"] = khoa_co_that(d["sach"], d["trang_pdf"], d["khoa_tra"])
        if d["kiem_khoa"] is False:
            # khóa có thật nhưng lệch vị trí: lấy chỗ khớp gần nhất trong ±15 trang/§
            k, tr = chuan(d["khoa_tra"]), van_ban(d["sach"])
            gan = sorted((abs(q - d["trang_pdf"]), q) for q, t in tr.items() if k in t and abs(q - d["trang_pdf"]) <= 15)
            if gan:
                d["vi_tri_api"], d["trang_pdf"], d["kiem_khoa"] = d["trang_pdf"], gan[0][1], "sua-vi-tri"
        dem[d["kiem_khoa"]] += 1
    p.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in ds), encoding="utf-8")
    print(f"Nháp: {len(ds)} quy tắc · khóa khớp {dem[True]} · sửa vị trí {dem['sua-vi-tri']} · "
          f"khớp theo ô {dem['khop-o']} · không khớp {dem[False]} · không có khóa {dem[None]}")
    for d in ds:
        if d["kiem_khoa"] is False:
            print(f"  {d['sach']} p{d['trang_pdf']}: '{d['khoa_tra']}'")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--nhap", action="store_true")
    sys.exit(kiem_nhap() if ap.parse_args().nhap else kiem_bang())

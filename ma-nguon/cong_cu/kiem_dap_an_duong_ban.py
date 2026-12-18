# -*- coding: utf-8 -*-
"""Tự kiểm hai tệp đáp án Dương Bàn chép từ ảnh (KE_HOACH_L3_L5_DUONG_BAN mục 4, lượt 0a / 0b):

    du-lieu-kiem-thu/DB_L3L4_dap_an.csv   lời tác giả gọi tên trạng thái / cách / vai dụng thần trên bàn ví dụ
    du-lieu-kiem-thu/DB_ung_ky_dap_an.csv lời đoán ứng kỳ và kết quả thật sách ghi

Kiểm:
1. Mã dòng đúng dạng, không trùng, liền số trong từng sách.
2. Bàn có thật trong `<SACH>_ban_vi_du.csv` và không đánh dấu `khong_dung = tat_ca`.
3. Trang: là số; trang in = tr.pdf − độ lệch của sách; nằm trong khoảng trang của ví dụ
   (từ trang tiêu đề bàn đầu của ví dụ − 1 (KNCM: − 2) tới trang tiêu đề bàn kế tiếp sau ví dụ).
4. Câu sách có thật ở trang được dẫn (± 1 trang): so với bản chữ OCR `van-ban-sach/<SACH>/<SACH>.md`, tính tỉ lệ
   chữ của câu tìm được đúng thứ tự trên trang. Dưới ngưỡng → lỗi (sai trang hoặc câu không có trong sách).
   Bản OCR có chữ sai nên không đòi khớp từng chữ; chỗ khác chữ in ra bằng `--khac` để xem lại ảnh.
5. Từ vựng: loại, tầng (khớp loại), lớp, cung 1–9, nguồn cung, mã lệch, phép ứng kỳ, kết quả.
   Cung ghi `cau` thì số cung, tên quái hoặc phương phải có trong câu. Dòng có mã lệch phải có ghi chú.

    python kiem_dap_an_duong_ban.py            # in lỗi, thoát 1 nếu có lỗi
    python kiem_dap_an_duong_ban.py --khac     # thêm danh sách câu khác bản OCR (để xem lại ảnh)
"""
import csv
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
DU_LIEU = GOC / "du-lieu-kiem-thu"
TEP_L3L4 = DU_LIEU / "DB_L3L4_dap_an.csv"
TEP_UK = DU_LIEU / "DB_ung_ky_dap_an.csv"

COT_L3L4 = ["ma", "sach", "ban", "vi_du", "tr_pdf", "tr_in", "cau_sach", "loai", "trang_thai", "doi_tuong", "lop",
            "cung", "cung_nguon", "tang", "ma_lech", "ghi_chu"]
COT_UK = ["ma", "sach", "ban", "vi_du", "tr_pdf_du_doan", "cau_du_doan", "phep", "moc_du_doan", "tr_pdf_ket_qua",
          "cau_ket_qua", "ngay_that", "ket_qua", "ma_lech", "ghi_chu"]

# Trang in = tr.pdf − độ lệch; trang cuối phần ví dụ của sách (chặn trên cho bàn cuối);
# `truoc` = số trang trước trang tiêu đề bàn mà lời của ví dụ có thể bắt đầu (KNCM chương 3: thư hỏi và kết quả thật
# in trước bàn tới 2 trang, ví dụ 答疑11 bắt đầu tr.pdf 425, bàn KNCM-113 ở tr.pdf 426).
SACH = {"TKCM": {"lech_trang": 20, "ky_hieu": "T", "trang_cuoi": 460, "truoc": 1},
        "KNCM": {"lech_trang": 28, "ky_hieu": "K", "trang_cuoi": 445, "truoc": 2}}

# Loại → tầng.
LOAI = {"tuan_khong": "L3", "nhap_mo": "L3", "kich_hinh": "L3", "mon_buc": "L3", "mon_che": "L3", "phuc_ngam": "L3",
        "phan_ngam": "L3", "ma_tinh": "L3", "truong_sinh": "L3", "vuong_suy": "L3", "noi_ngoai": "L3",
        "tam_ky_thu_che": "L3", "khac_ung": "L4", "cach": "L4", "vai_dung_than": "L5", "chu_khach": "L5"}
LOP = {"thien_can", "thien_can?", "dia_can", "mon", "sao", "than", "cung", "ca_ban", "khac"}
CUNG_NGUON = {"cau", "ngu_canh"}
# Mã lệch của dòng đáp án (khác mã lệch của bàn ở cột `lech_da_biet`).
MA_LECH = {
    "tac_gia_tu_sua": "sách tự nói câu / lời đoán này sai hoặc sửa lại ở sau",
    "in_nghi_sai": "chữ in có vẻ sai; cột câu vẫn chép đúng chữ in",
    "khong_phai_tac_gia": "lời học viên / người khác mà tác giả phản bác",
    "gia_dinh": "câu giả định hoặc phủ định, không phải khẳng định về bàn",
}
PHEP = {"tuan_khong_dien_thuc", "xung", "hop", "canh_thuong_ha", "canh_cach", "truc_su_so_cung", "truc_su_can",
        "khon_doi_xung", "ma_tinh", "noi_ngoai", "phuc_phan_ngam", "duong_lenh", "can_lam", "thoi_sinh_nhat",
        "so_cung", "truong_sinh", "khac"}
# khong_co: sách không báo kết quả; khong_doi_chieu: sách có báo kết quả nhưng không đủ để so với mốc đoán.
KET_QUA = {"trung", "sai", "gan", "hoi_cuu", "khong_co", "khong_doi_chieu"}

# Chữ cho biết cung trong câu: tên quái, số chữ Hán, phương (sách viết 「西北方位」, 「南方」); 良 là chữ in thay 艮.
QUAI = {"1": "坎一北", "2": "坤二", "3": "震三东", "4": "巽四", "5": "中五", "6": "乾六", "7": "兑七西", "8": "艮八良", "9": "离九南"}
PHUONG = {"2": "西南", "4": "东南", "6": "西北", "8": "东北"}
CAN_MON = "甲乙丙丁戊己庚辛壬癸休生伤杜景死惊开"
BO = re.compile(r"[\s，。、；：！？“”‘’「」『』（）()《》〈〉【】\[\]·…—\-,.;:!?\"'*|<>/＋+十加]")
HAN = re.compile(r"[一-鿿]")
NGUONG_KHOP = 0.70  # tỉ lệ chữ của câu tìm được trên trang OCR; dưới ngưỡng coi là sai trang / câu lạ


def doc_csv(tep):
    with Path(tep).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def doc_ban(sach):
    return doc_csv(DU_LIEU / f"{sach}_ban_vi_du.csv")


def doc_trang_ocr(sach):
    """{trang pdf: chữ đã bỏ dấu câu} từ bản chữ OCR của sách; thiếu tệp → {}."""
    tep = GOC / "van-ban-sach" / sach / f"{sach}.md"
    if not tep.exists():
        return {}
    parts = re.split(r"<!-- \w+ \| trang-pdf (\d+) .*?-->", tep.read_text(encoding="utf-8"))
    return {int(parts[i]): BO.sub("", parts[i + 1]) for i in range(1, len(parts) - 1, 2)}


def ti_le_khop(cau, trang_ocr, trang):
    """Tỉ lệ chữ của `cau` có đúng thứ tự trong chữ OCR của trang − 1 … trang + 1."""
    s = BO.sub("", cau)
    t = "".join(trang_ocr.get(p, "") for p in (trang - 1, trang, trang + 1))
    if not s or not t:
        return 0.0
    if s in t:
        return 1.0
    # trượt cửa sổ dài bằng câu (+ 10 chữ) qua trang, lấy tỉ lệ cao nhất
    n, tot = len(s), 0.0
    for a in range(0, max(1, len(t) - n + 1), max(1, n // 3)):
        vung = t[a:a + n + 10]
        khop = sum(b.size for b in SequenceMatcher(None, s, vung, autojunk=False).get_matching_blocks()) / n
        if khop > tot:
            tot = khop
    return tot


_NHO = {}  # (sách, trang, câu) → tỉ lệ khớp; nhiều dòng dùng chung một câu


def _so(x):
    return int(x) if re.fullmatch(r"\d+", x or "") else None


def _khoang_trang(dong, ban_theo_sach):
    """{(sach, vi_du): (trang đầu, trang cuối)} suy từ bàn của ví dụ trong tệp đáp án và thứ tự bàn trong sách."""
    nhom = {}
    for d in dong:
        nhom.setdefault((d["sach"], d["vi_du"]), set()).add(d["ban"])
    ra = {}
    for (sach, vd), cac_ban in nhom.items():
        ds = ban_theo_sach.get(sach, [])
        vt = [i for i, b in enumerate(ds) if b["ma"] in cac_ban]
        if not vt:
            continue
        dau = min(int(ds[i]["tr_pdf_tieu_de"]) for i in vt) - SACH[sach]["truoc"]
        sau = max(vt) + 1
        cuoi = int(ds[sau]["tr_pdf_tieu_de"]) if sau < len(ds) else SACH[sach]["trang_cuoi"]
        ra[(sach, vd)] = (dau, max(cuoi, dau))
    return ra


def _kiem_chung(d, cot, tien_to, ban_theo_sach, da_thay, loi):
    ma = d.get("ma", "")
    thieu = [c for c in cot if c not in d]
    if thieu or None in d.values():
        loi.append(f"{ma}: thiếu / thừa cột {thieu}")
        return False
    sach = d["sach"]
    if sach not in SACH:
        loi.append(f"{ma}: sách lạ {sach!r}")
        return False
    if not re.fullmatch(rf"{tien_to}-{SACH[sach]['ky_hieu']}\d{{4}}", ma):
        loi.append(f"{ma}: mã sai dạng {tien_to}-{SACH[sach]['ky_hieu']}0000")
    if ma in da_thay:
        loi.append(f"{ma}: mã trùng")
    da_thay.add(ma)
    ban = {b["ma"]: b for b in ban_theo_sach.get(sach, [])}.get(d["ban"])
    if ban is None:
        loi.append(f"{ma}: bàn {d['ban']!r} không có trong {sach}_ban_vi_du.csv")
        return False
    if ban["khong_dung"].partition("—")[0].strip() == "tat_ca":
        loi.append(f"{ma}: bàn {d['ban']} đánh dấu khong_dung = tat_ca, không được làm đáp án")
    if not d["vi_du"].strip():
        loi.append(f"{ma}: thiếu tên ví dụ")
    if d["ma_lech"] and d["ma_lech"] not in MA_LECH:
        loi.append(f"{ma}: mã lệch lạ {d['ma_lech']!r}")
    if d["ma_lech"] and not d["ghi_chu"].strip():
        loi.append(f"{ma}: có mã lệch {d['ma_lech']} nhưng thiếu ghi chú")
    return True


def _kiem_trang(ma, nhan, trang, d, khoang, loi):
    so = _so(trang)
    if so is None:
        loi.append(f"{ma}: {nhan} không phải số: {trang!r}")
        return None
    k = khoang.get((d["sach"], d["vi_du"]))
    if k and not k[0] <= so <= k[1]:
        loi.append(f"{ma}: {nhan} {so} ngoài khoảng trang {k[0]}–{k[1]} của ví dụ {d['vi_du']} ({d['ban']})")
    return so


def _kiem_cau(ma, nhan, cau, so, d, ocr, loi, khac):
    if not HAN.search(cau):
        loi.append(f"{ma}: {nhan} rỗng hoặc không có chữ Hán")
        return
    trang_ocr = ocr.get(d["sach"])
    if so is None or not trang_ocr:
        return
    khoa = (d["sach"], so, cau)
    if khoa not in _NHO:
        _NHO[khoa] = ti_le_khop(cau, trang_ocr, so)
    tl = _NHO[khoa]
    if tl < NGUONG_KHOP:
        loi.append(f"{ma}: {nhan} không tìm thấy ở tr.pdf {so} ± 1 (khớp {tl:.2f}): {cau[:40]}")
    elif tl < 1.0:
        khac.append((ma, so, round(tl, 3), cau))


def _lien_so(dong, loi):
    theo = {}
    for d in dong:
        m = re.fullmatch(r"(\w+-[A-Z])(\d{4})", d.get("ma", ""))
        if m:
            theo.setdefault(m.group(1), []).append(int(m.group(2)))
    for tt, ds in theo.items():
        if ds != list(range(1, len(ds) + 1)):
            loi.append(f"{tt}: mã không liền số từ 0001 theo thứ tự dòng")


def kiem(l3l4, ung_ky, ban_theo_sach=None, ocr=None):
    """Trả (lỗi, câu khác bản OCR). `ocr` = {sach: {trang: chữ}}; None → đọc từ van-ban-sach."""
    if ban_theo_sach is None:
        ban_theo_sach = {s: doc_ban(s) for s in SACH if (DU_LIEU / f"{s}_ban_vi_du.csv").exists()}
    if ocr is None:
        ocr = {s: doc_trang_ocr(s) for s in SACH}
    loi, khac = [], []

    da_thay = set()
    # khoảng trang của ví dụ tính trên bàn của cả hai tệp (ví dụ nhiều bàn có thể chỉ một bàn có dòng ứng kỳ)
    khoang = _khoang_trang([d for d in l3l4 + ung_ky if d.get("sach") in SACH and d.get("vi_du") and d.get("ban")],
                           ban_theo_sach)
    _lien_so(l3l4, loi)
    for d in l3l4:
        if not _kiem_chung(d, COT_L3L4, "DBDA", ban_theo_sach, da_thay, loi):
            continue
        ma = d["ma"]
        so = _kiem_trang(ma, "tr_pdf", d["tr_pdf"], d, khoang, loi)
        if so is not None and d["tr_in"] != str(so - SACH[d["sach"]]["lech_trang"]):
            loi.append(f"{ma}: tr_in {d['tr_in']!r} khác tr_pdf − {SACH[d['sach']]['lech_trang']}")
        _kiem_cau(ma, "cau_sach", d["cau_sach"], so, d, ocr, loi, khac)
        if d["loai"] not in LOAI:
            loi.append(f"{ma}: loại lạ {d['loai']!r}")
        elif d["tang"] != LOAI[d["loai"]]:
            loi.append(f"{ma}: tầng {d['tang']!r} không khớp loại {d['loai']} ({LOAI[d['loai']]})")
        if d["lop"] not in LOP:
            loi.append(f"{ma}: lớp lạ {d['lop']!r}")
        if not HAN.search(d["trang_thai"]):
            loi.append(f"{ma}: thiếu trạng thái / cách")
        if not HAN.search(d["doi_tuong"]):
            loi.append(f"{ma}: thiếu đối tượng")
        if d["loai"] == "khac_ung" and sum(c in CAN_MON for c in d["trang_thai"]) < 2:
            loi.append(f"{ma}: khắc ứng phải nêu đủ hai can / môn (X加Y, X＋Y, X下临Y…): {d['trang_thai']!r}")
        cung = d["cung"]
        if cung and not re.fullmatch(r"[1-9](;[1-9])*", cung):
            loi.append(f"{ma}: cung sai dạng {cung!r}")
        elif bool(cung) != bool(d["cung_nguon"]) or (d["cung_nguon"] and d["cung_nguon"] not in CUNG_NGUON):
            loi.append(f"{ma}: cung {cung!r} và nguồn cung {d['cung_nguon']!r} không đi với nhau")
        elif d["cung_nguon"] == "cau":
            for c in cung.split(";"):
                if (c not in d["cau_sach"] and not any(k in d["cau_sach"] for k in QUAI[c])
                        and PHUONG.get(c, "#") not in d["cau_sach"]):
                    loi.append(f"{ma}: ghi cung {c} theo câu nhưng câu không có số cung / tên quái")
        elif d["cung_nguon"] == "ngu_canh" and not HAN.search(d["ghi_chu"]):
            loi.append(f"{ma}: cung theo ngữ cảnh phải chép câu ngữ cảnh vào ghi chú")

    da_thay = set()
    _lien_so(ung_ky, loi)
    for d in ung_ky:
        if not _kiem_chung(d, COT_UK, "DBUK", ban_theo_sach, da_thay, loi):
            continue
        ma = d["ma"]
        so = _kiem_trang(ma, "tr_pdf_du_doan", d["tr_pdf_du_doan"], d, khoang, loi)
        _kiem_cau(ma, "cau_du_doan", d["cau_du_doan"], so, d, ocr, loi, khac)
        phep = [p for p in d["phep"].split(";") if p]
        if not phep or set(phep) - PHEP:
            loi.append(f"{ma}: phép ứng kỳ lạ / thiếu: {d['phep']!r}")
        if not d["moc_du_doan"].strip():
            loi.append(f"{ma}: thiếu mốc dự đoán")
        kq = d["ket_qua"]
        if kq not in KET_QUA:
            loi.append(f"{ma}: kết quả lạ {kq!r}")
        co_cau = bool(d["cau_ket_qua"].strip())
        if kq == "khong_co" and (co_cau or d["ngay_that"].strip()):
            loi.append(f"{ma}: ghi khong_co nhưng có câu kết quả / ngày thật")
        if kq in ("trung", "sai", "gan", "khong_doi_chieu") and not co_cau:
            loi.append(f"{ma}: kết quả {kq} phải có câu kết quả của sách")
        if d["ngay_that"].strip() and not co_cau:
            loi.append(f"{ma}: có ngày thật nhưng thiếu câu kết quả")
        if co_cau:
            so2 = _kiem_trang(ma, "tr_pdf_ket_qua", d["tr_pdf_ket_qua"], d, khoang, loi)
            _kiem_cau(ma, "cau_ket_qua", d["cau_ket_qua"], so2, d, ocr, loi, khac)
        elif d["tr_pdf_ket_qua"].strip():
            loi.append(f"{ma}: có trang kết quả nhưng thiếu câu kết quả")
    return loi, khac


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    sys.stdout.reconfigure(encoding="utf-8")
    l3l4, uk = doc_csv(TEP_L3L4), doc_csv(TEP_UK)
    loi, khac = kiem(l3l4, uk)
    for x in loi:
        print("LỖI", x)
    if "--khac" in argv:
        for ma, so, tl, cau in khac:
            print(f"KHÁC OCR {ma} tr.pdf {so} ({tl}): {cau}")
    print(f"{TEP_L3L4.name}: {len(l3l4)} dòng; {TEP_UK.name}: {len(uk)} dòng; "
          f"lỗi: {len(loi)}; câu khác bản OCR (không phải lỗi): {len(khac)}")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())

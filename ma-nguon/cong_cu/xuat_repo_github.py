# -*- coding: utf-8 -*-
"""Xuất bản SẠCH của kho Kỳ Môn cho repo GitHub CÔNG KHAI (anh Dũng chọn A 18/12/2026; chốt giữ công khai 18/12/2026, đã xin phép tác giả): mã (kể cả mã engine có câu trích sách),
quy-tac/*.csv, phép kiểm, cấu hình CI; KHÔNG văn bản sách, bản dịch, báo cáo, nhật ký. Kho máy (thư mục chính của dự án) là gốc;
repo GitHub chỉ nhận bản đã lọc, là MỘT commit gốc mới (không lịch sử). Script không tạo repo GitHub; chỉ đẩy khi gọi --day.

    python cong_cu/xuat_repo_github.py --ref main --ra <thư mục mới>     # quét + xuất + commit gốc + kiểm lại thư mục
    python cong_cu/xuat_repo_github.py --ref main --ra <bản xuất cũ> --lam-moi   # dựng bản mới ở thư mục bên cạnh rồi đổi chỗ
    python cong_cu/xuat_repo_github.py --ref main --chi-quet             # chỉ quét, in báo cáo
    python cong_cu/xuat_repo_github.py --ref main --thu-sai              # các ca cố ý sai: bộ lọc phải bắt đủ (chạy bằng .venv312)
    python cong_cu/xuat_repo_github.py --ref main --ra <bản xuất> --day --sha-cu <SHA main trên GitHub> --python <.venv312 python>
        # đẩy đè lên GitHub: kiểm bản xuất 1 commit sạch, khớp ref, rồi chạy lớp nhanh trên CHÍNH bản xuất (qua cho_may) — trượt thì không đẩy

Bước:
1. Lấy danh sách tệp tại `--ref` (mặc định HEAD) bằng `git ls-tree`. Chỉ tệp trong danh sách GIỮ, có đuôi trong DUOI_GIU, mới được
   xét (tệp / thư mục mới thêm vào kho sau này mặc định KHÔNG ra ngoài).
2. Loại cứng theo đường dẫn ở MỌI cấp thư mục (LOAI_CUNG: _nhap-api, sách / bản chép / bản dịch, PDF và tệp sách, báo cáo,
   nhật ký, khóa / token / .env, danh sách từ cấm) và tệp > TRAN_MB.
3. Quét trích sách: băm cửa sổ 10 chữ Hán / 8 từ tiếng Việt liền nhau của văn bản sách (NGUON_SACH), lấy mẫu băm % LAY_MAU == 0.
   Trùng ≥ NGUONG_HAN cửa sổ Hán hoặc ≥ NGUONG_VIET cửa sổ Việt thì LOẠI, trừ mã ma-nguon/**.py, quy-tac/*.csv (anh Dũng cho
   phép) và NGOAI_LE_TRICH (theo tên tệp, có lý do); .md / .txt / .json khác KHÔNG được miễn. Tệp được miễn vẫn được đếm, in ra.
4. Quét bí mật (MAU_BI_MAT; tệp cấu hình thêm MAU_BI_MAT_KHONG_NHAY) và đường dẫn máy thật (MAU_DUONG_MAY, trừ DUONG_CHO_PHEP)
   trên mọi tệp được giữ và tệp thêm từ mẫu CI; có là TỪ CHỐI xuất.
5. Ghi tệp (byte nguyên vẹn) + .github/ từ mẫu xuat_repo_github_ci/ đọc tại CÙNG `--ref`, tạo một commit gốc, quét lại commit đó.
   --lam-moi: chỉ nhận thư mục là gốc kho bản xuất cũ (đúng nhánh main, đúng 1 commit dấu DAU_COMMIT, không tệp bị bỏ qua);
   dựng bản mới ở thư mục bên cạnh, kiểm xong mới đổi chỗ; bản cũ đổi tên giữ lại, không xóa.
Mã thoát: 0 đạt; 1 có bí mật / đường dẫn máy thật / thư mục đích không nhận / kiểm lại trượt / ca cố ý sai không bị bắt.
"""
import argparse
import contextlib
import hashlib
import io
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GOC_KHO = Path(__file__).resolve().parents[2]
DUONG_CI = "ma-nguon/cong_cu/xuat_repo_github_ci/"
# Tệp thêm vào bản xuất, đọc từ DUONG_CI tại --ref. .gitattributes (`* -text`) giữ nguyên byte khi clone: kho lẫn CRLF / LF và có
# phép kiểm so từng byte (máy bật core.autocrlf sẽ làm hỏng chúng).
TEP_CI = {".github/workflows/kiem-thu.yml": "kiem-thu.yml", ".github/kiem-thu-bo-qua.txt": "kiem-thu-bo-qua.txt",
          ".gitattributes": "gitattributes",
          # Giấy phép (Thủy Còi quyết theo quyền anh Dũng giao, 18/12/2026): mã nguồn MIT; chữ trích sách + CSV đáp án thuộc
          # quyền tác giả, dùng với sự cho phép, không thuộc MIT (NOTICE.md).
          "LICENSE": "LICENSE", "NOTICE.md": "NOTICE.md"}

GIU = re.compile(r"^(ma-nguon/|quy-tac/|du-lieu-kiem-thu/|cong-cu-ai/[^/]+\.(py|sh)$"
                 r"|(\.gitignore|README\.md|requirements(-test|-cong-cu)?\.txt)$)")
# Đuôi tệp được giữ ("" = không đuôi, vd .gitignore, gitattributes). Ảnh, PDF, tệp nhị phân khác không ra ngoài.
DUOI_GIU = {".py", ".csv", ".tsv", ".json", ".jsonl", ".ini", ".toml", ".cfg", ".yml", ".yaml", ".sh", ".txt", ".md", ""}
TEN_BI_MAT = re.compile(r"(^|/)(\.env(\..*)?|.*KEY\.txt|keys?\.json|.*token.*\.(json|txt)|client_secret.*|cookies.*"
                        r"|.*\.cookies|credentials.*|.*\.(pem|key|pfx|p12))$", re.I)
LOAI_CUNG = (
    (re.compile(r"(^|/)_nhap-api/", re.I), "_nhap-api (bản nháp trích từ sách)"),
    (re.compile(r"(^|/)_chep/", re.I), "bản chép trang sách"),
    (re.compile(r"(^|/)(sach|sach-goc|van-ban-sach|ket-qua)/", re.I), "thư mục sách / kết quả trích dịch sách"),
    (re.compile(r"(^|/)(ban-dich[^/]*/|[^/]*\.dich\.[^/]*$)", re.I), "bản dịch"),
    (re.compile(r"\.(pdf|epub|mobi|azw3?|djvu|docx?|odt|rtf|chm)$", re.I), "PDF / tệp sách"),
    (re.compile(r"(^|/)(bao-cao/|[^/]*bao[-_]cao[^/]*\.(md|txt|html|pdf|docx?)$)", re.I), "báo cáo"),
    (re.compile(r"(^|/)(nhat-ky/|[^/]*nhat[-_]ky[^/]*\.(md|txt|html|pdf|docx?)$)", re.I), "nhật ký"),
    (TEN_BI_MAT, "tên tệp khóa / token / .env"),
    (re.compile(r"(^|/)[^/]*(tu[-_ ]?cam|từ[-_ ]?cấm)[^/]*$", re.I), "danh sách từ cấm"),
)
# Miễn quét trích sách chỉ cho MÃ trong ma-nguon/ và quy-tac/*.csv (dữ liệu anh Dũng cho phép); văn xuôi .md / .txt không được miễn.
MIEN_QUET_TRICH = re.compile(r"^(ma-nguon/.*\.py$|quy-tac/[^/]+\.csv$)")
# Ngoại lệ THEO TÊN TỆP (khớp nguyên đường dẫn, không khớp mẫu), có lý do; không hạ ngưỡng chung. Vẫn quét bí mật.
# Thêm tệp = quyết định của người duyệt (ghi ngày, ai duyệt).
LY_DO_CSV_DAP_AN = ("CSV đáp án / ví dụ kiểm thử trùng văn bản sách, giữ cho phép kiểm chạy được trên CI; repo công khai "
                   "(anh Dũng duyệt 18/12/2026, đã xin phép tác giả)")
NGOAI_LE_TRICH = {
    "du-lieu-kiem-thu/CQ_L3_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/CQ_L4_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/CQ_L5_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/CQ_phi_ban_1080.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/CQ_phi_ban_1080_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/CQ_vi_du_38.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/DB_L3L4_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/DB_ung_ky_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/KNCM_ban_vi_du.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/KNCM_ban_vi_du_o.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_TXL_81_bien_can.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_TXL_81_chu_du.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_TXL_cau_truc_don_gia.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_TXL_chinh_cach.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_TXL_ky_cach_luc_than.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_TXL_phu_cach.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_ban_vi_du_o.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_bang_bien_can_60_gio.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_bang_phu_cach.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/MP_dap_an.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/TKCM_ban_vi_du.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/TKCM_ban_vi_du_o.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/ca_ket_cuc_that.csv": LY_DO_CSV_DAP_AN,
    "du-lieu-kiem-thu/vi_du_tu_sach_nhap.csv": LY_DO_CSV_DAP_AN,
    "quy-tac/luat-luan/DB/DB-HN.json": "luật luận hệ DB, engine đọc lúc chạy (kmdg/luat_luan.py), cùng loại quy-tac đã được phép "
                                       "(Thủy Còi duyệt theo quyền anh Dũng, 18/12/2026)",
    "du-lieu-kiem-thu/HKO_tiet_khi_2013_2016.csv": "dữ liệu công khai của Đài Thiên văn Hồng Kông, quét nhầm vì tên 24 tiết khí "
                                                   "trùng sách (Thủy Còi duyệt theo quyền anh Dũng, 18/12/2026)",
}
DAU_COMMIT = "Kỳ Môn Độn Giáp: bản xuất mã, quy tắc, phép kiểm"

NGUON_SACH = ("van-ban-sach/", "cong-cu-ai/ket-qua/dich/", "cong-cu-ai/ket-qua/trich/")
DUOI_VAN_BAN = {".py", ".md", ".txt", ".csv", ".json", ".jsonl", ".ini", ".toml", ".yml", ".yaml", ".cfg", ".sh", ".bat", ".ps1",
                ".tsv", ".html", ".js", ".css", ""}
_TEN_KHOA = r"(?:api[_-]?key|password|passwd|secret|token)"
MAU_BI_MAT = re.compile(
    r"sk-ant-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|gho_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AIza[0-9A-Za-z_-]{30,}"
    r"|sk-[A-Za-z0-9]{40,}|sk-proj-[A-Za-z0-9_-]{30,}|xox[baprs]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY"
    # gán có nháy: nháy đóng phải CÙNG loại nháy mở
    # (tên khóa có thể có hậu tố: SECRET_KEY, DB_PASSWORD_HASH)
    r"|(?i:" + _TEN_KHOA + r")[\w.-]*[\"']?\s*[:=]\s*(?P<nhay>[\"'])[^\"'\s]{12,}(?P=nhay)")
# Gán KHÔNG nháy (password=abcdefghijklmnop), chỉ xét ở tệp cấu hình (trong mã, `token = ham_lay_token()` là tên biến, không phải bí mật).
MAU_BI_MAT_KHONG_NHAY = re.compile(r"(?im)^[ \t]*(?:export[ \t]+)?[\w.-]*" + _TEN_KHOA + r"[\w.-]*[ \t]*[:=][ \t]*(?![\"'$%<{])"
                                   r"[^\s\"'#;]{12,}")
DUOI_CAU_HINH = {".ini", ".cfg", ".conf", ".env", ".properties", ".toml", ".yml", ".yaml", ".txt", ".sh", ""}
# Đường dẫn máy thật: mỗi dạng một mẫu ĐỘC LẬP (ca cố ý sai riêng ở CA_DUONG_MAY). Chủ trương: thà chặn nhầm còn hơn bỏ lọt; chỗ vô hại
# khai ĐÍCH DANH (tệp, chuỗi đầy đủ) ở DUONG_CHO_PHEP. Chuỗi bị báo kéo tới dấu nháy / hết dòng nên đường có dấu cách không bị cắt cụt.
_DUOI_DUONG = r"[^\"'`<>|\r\n]*"
MAU_DUONG_MAY = {ten: re.compile(mau + _DUOI_DUONG) for ten, mau in {
    # trừ đúng biểu thức chính quy «\d» + «:\d» (giờ:phút)
    "ổ đĩa": r"(?<!\w)(?!(?<=\\)d[:]\\d)[A-Za-z]:[\\/]+(?=[^\s\\/])",
    "ổ đĩa sau ký hiệu xuống dòng": r"(?<=\\[nrt])[A-Za-z]:[\\/]+(?=[^\s\\/])",
    "ổ mạng, gạch ngược": r"(?<![\w\\:])\\{2,}[\w.$-]{2,}\\+(?=\w)",
    "ổ mạng, gạch xuôi": r"(?<![:\w/\\])//[\w.$-]+/(?=\w)",
    "tiền tố thiết bị": r"\\{2,}[?.]\\+(?=\w)",
    "địa chỉ file": r"(?i:file:/{2,})(?=\S)",
    "ổ gắn WSL": r"(?<!\w)/mnt/[A-Za-z](?!\w)",
    "thư mục người dùng": r"(?i:[\\/](?:Users|home)[\\/]+)(?=\w)",
    "Git Bash": r"(?<![\w.)\]}/\\])/[A-Za-z]/(?=[\w.])",
    "ổ đĩa mã hóa": r"(?i:(?<!\w)[A-Za-z]%3A)",
}.items()}
# Danh sách cho phép: {chuỗi ĐẦY ĐỦ như bộ lọc báo (bỏ khoảng trắng cuối): tệp được dùng}. So bằng nhau, không theo mẫu, không theo phần đầu.
DUONG_CHO_PHEP = {
    r"C:\Program Files\Google\Chrome\Application\chrome.exe": "ma-nguon/cong_cu/lap_pdf_ban_dich.py",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe": "ma-nguon/cong_cu/lap_pdf_ban_dich.py",
    r"E:\\sao-luu": "ma-nguon/cong_cu/sao_luu.py",
    r"E:\\kho-web": "ma-nguon/cong_cu/chep_sang_trach_nhat.py",
    r"E:\\kho-web          # chép": "ma-nguon/cong_cu/chep_sang_trach_nhat.py",
    r"E:\\kho-web --thu    # chỉ in việc sẽ làm, không ghi gì": "ma-nguon/cong_cu/chep_sang_trach_nhat.py",
    r"E:\\kho-web --kiem   # báo lệch giữa bản chép và nguồn": "ma-nguon/cong_cu/chep_sang_trach_nhat.py",
    # không phải đường dẫn: mã Python có dấu hai chấm + xuống dòng, thư mục con của dự án, khoảng ký tự Hán
    r"m:\n        return": "ma-nguon/cong_cu/thu_lam_hong.py",
    r"h:\n        return": "ma-nguon/cong_cu/thu_lam_hong.py",
    r"b:\n": "ma-nguon/cong_cu/thu_lam_hong.py",
    r"\\.venv312\\Scripts\\python.exe cong_cu\\quet_bat_bien_duong_ban.py [--bao-cao tệp.md]": "ma-nguon/cong_cu/quet_bat_bien_duong_ban.py",
    r"\\.venv312\\Scripts\\python.exe cong_cu\\quet_bat_bien_minh_phap.py [--nhanh] [--bao-cao tệp.md]":
        "ma-nguon/cong_cu/quet_bat_bien_minh_phap.py",
    r"\\u3400-\\u9fff]": "ma-nguon/cong_cu/viet_hoa.py",
    r"\\ky-mon-don-giap\\thien-van. Không tải mạng khi chạy (timescale dùng dữ liệu có sẵn của Skyfield).": "ma-nguon/kmdg/l0_lich.py",
}
TEP_SCRIPT = "ma-nguon/cong_cu/xuat_repo_github.py"   # chính tệp này chép lại các chuỗi trên nên được dùng chúng
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")
TU_VIET = re.compile(r"[0-9A-Za-zÀ-ỹ]+")
CUA_HAN, CUA_VIET, LAY_MAU = 10, 8, 4
NGUONG_HAN, NGUONG_VIET = 20, 15
TRAN_MB = 5


def _git(*a, o: Path = GOC_KHO) -> bytes:
    return subprocess.run(["git", "-C", str(o), *a], check=True, capture_output=True).stdout


def ds_tep(ref: str, o: Path = GOC_KHO) -> list:
    return [p for p in _git("ls-tree", "-r", "--name-only", "-z", ref, o=o).decode("utf-8").split("\0") if p]


def doc_nhieu(ref: str, tep: list, o: Path = GOC_KHO) -> dict:
    """Đọc nội dung nhiều tệp tại ref bằng một tiến trình `git cat-file --batch`."""
    vao = "".join(f"{ref}:{p}\n" for p in tep).encode("utf-8")
    ra = subprocess.run(["git", "-C", str(o), "cat-file", "--batch"], input=vao, check=True, capture_output=True).stdout
    kq, i = {}, 0
    for p in tep:
        j = ra.index(b"\n", i)
        dau = ra[i:j].split()
        if len(dau) != 3 or dau[1] != b"blob":
            raise RuntimeError(f"không đọc được {ref}:{p}: {ra[i:j]!r}")
        n = int(dau[2])
        kq[p] = ra[j + 1:j + 1 + n]
        i = j + 1 + n + 1
    return kq


def _bam(s: str) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "little")


def cua_so(chu: str):
    """Sinh băm cửa sổ (đã lấy mẫu): chuỗi Hán liền (bỏ dấu câu, khoảng trắng) và chuỗi từ Việt thường hóa."""
    han = "".join(HAN.findall(chu))
    for i in range(len(han) - CUA_HAN + 1):
        b = _bam("H" + han[i:i + CUA_HAN])
        if b % LAY_MAU == 0:
            yield "han", b
    tu = [t.lower() for t in TU_VIET.findall(chu)]
    for i in range(len(tu) - CUA_VIET + 1):
        b = _bam("V" + " ".join(tu[i:i + CUA_VIET]))
        if b % LAY_MAU == 0:
            yield "viet", b


def dung_kho_sach(ref: str, tep: list) -> dict:
    kho = {"han": set(), "viet": set()}
    nguon = [p for p in tep if p.startswith(NGUON_SACH) and Path(p).suffix.lower() in DUOI_VAN_BAN]
    if not nguon:
        raise RuntimeError(f"{ref} không có văn bản sách để so: không quét trích sách được, không xuất")
    for b in doc_nhieu(ref, nguon).values():
        for loai, h in cua_so(b.decode("utf-8", "replace")):
            kho[loai].add(h)
    return kho


def ly_do_ngoai_danh_sach(p: str) -> str:
    return "ngoài danh sách giữ: " + (p.split("/")[0] + "/" if "/" in p else "tệp gốc")


def tim_bi_mat(p: str, chu: str) -> list:
    kq = [m.group(0) for m in MAU_BI_MAT.finditer(chu)]
    if Path(p).suffix.lower() in DUOI_CAU_HINH:
        kq += [m.group(0).strip() for m in MAU_BI_MAT_KHONG_NHAY.finditer(chu)]
    return kq


def tim_duong_may(p: str, chu: str, mau: dict | None = None) -> list:
    """[(dạng, chuỗi)] các đường dẫn máy thật trong tệp `p`, trừ chuỗi được phép đích danh cho đúng tệp đó."""
    kq = []
    for ten, m in (MAU_DUONG_MAY if mau is None else mau).items():
        for k in m.finditer(chu):
            s = k.group(0).rstrip()
            if not (s in DUONG_CHO_PHEP and p in (*DUONG_CHO_PHEP[s].split(), TEP_SCRIPT)):
                kq.append((ten, s))
    return kq


def quet_duong_may(tep: dict) -> list:
    return [[p, f"{ten}: {s[:120]}"] for p, b in tep.items() for ten, s in tim_duong_may(p, b.decode("utf-8", "replace"))]


def doc_mau_ci(ref: str, o: Path = GOC_KHO) -> dict:
    """Các tệp trong TEP_CI đọc tại CÙNG ref với lượt quét (không đọc thư mục làm việc), chuẩn hóa xuống dòng về LF."""
    b = doc_nhieu(ref, [DUONG_CI + mau for mau in TEP_CI.values()], o=o)
    return {dich: b[DUONG_CI + mau].replace(b"\r\n", b"\n") for dich, mau in TEP_CI.items()}


def quet(ref: str, them_tep: dict | None = None, them_ci: dict | None = None) -> dict:
    them_tep = them_tep or {}
    tep = ds_tep(ref)
    kho = dung_kho_sach(ref, tep)
    bao = {"ref": _git("rev-parse", ref).decode().strip(), "tong_tep_kho": len(tep), "bi_mat": [], "duong_may": [], "loai": [], "trich_duoc_phep": [],
           "giu": {}, "ci": {**doc_mau_ci(ref), **(them_ci or {})}}
    xet = []
    for p in sorted(set(tep) | set(them_tep)):
        cung = next((ly for mau, ly in LOAI_CUNG if mau.search(p)), None)
        if not GIU.search(p):
            bao["loai"].append([p, ly_do_ngoai_danh_sach(p)])
        elif cung:
            bao["loai"].append([p, cung])
        elif Path(p).suffix.lower() not in DUOI_GIU:
            bao["loai"].append([p, f"loại tệp ngoài danh sách giữ ({Path(p).suffix})"])
        else:
            xet.append(p)
    noi_dung = doc_nhieu(ref, [p for p in xet if p not in them_tep])
    noi_dung.update({p: them_tep[p] for p in xet if p in them_tep})
    for p in xet:
        b = noi_dung[p]
        if len(b) > TRAN_MB * 1024 * 1024:
            bao["loai"].append([p, f"tệp dữ liệu lớn ({len(b) / 1048576:.1f} MB > {TRAN_MB} MB)"])
            continue
        chu = b.decode("utf-8", "replace")
        if Path(p).suffix.lower() in DUOI_VAN_BAN:
            dem = {"han": 0, "viet": 0}
            for loai, h in cua_so(chu):
                dem[loai] += h in kho[loai]
            if dem["han"] >= NGUONG_HAN or dem["viet"] >= NGUONG_VIET:
                if MIEN_QUET_TRICH.search(p) or p in NGOAI_LE_TRICH:
                    bao["trich_duoc_phep"].append([p, dem["han"], dem["viet"]])
                else:
                    bao["loai"].append([p, f"trùng văn bản sách (cửa sổ Hán {dem['han']} / Việt {dem['viet']})"])
                    continue
        for m in tim_bi_mat(p, chu):
            bao["bi_mat"].append([p, m[:12] + "…"])   # không in cả khóa
        bao["giu"][p] = b
    bao["duong_may"] = quet_duong_may(bao["giu"]) + quet_duong_may(bao["ci"])
    bao["trich_duoc_phep"].sort(key=lambda x: -(x[1] + x[2]))
    return bao


def cap_1(p: str) -> str:
    return p.split("/")[0] + "/" if "/" in p else "(tệp ở gốc)"


def in_bao(bao: dict) -> None:
    giu = bao["giu"]
    print(f"ref {bao['ref']}: kho {bao['tong_tep_kho']} tệp → giữ {len(giu)} tệp, {sum(map(len, giu.values())) / 1048576:.2f} MB")
    for t in sorted({cap_1(p) for p in giu}):
        ds = [len(b) for p, b in giu.items() if cap_1(p) == t]
        print(f"  {t:<20} {len(ds):>4} tệp  {sum(ds) / 1048576:6.2f} MB")
    print(f"bí mật: {len(bao['bi_mat'])}", *[f"  {a}: {b}" for a, b in bao["bi_mat"]], sep="\n")
    print(f"đường dẫn máy thật: {len(bao['duong_may'])}", *[f"  {a}: {b}" for a, b in bao["duong_may"]], sep="\n")
    print(f"giữ theo phép dù có câu trùng văn bản sách (cửa sổ Hán / Việt): {len(bao['trich_duoc_phep'])}")
    for p, h, v in bao["trich_duoc_phep"]:
        print(f"  {p}: {h} / {v}" + (f"   [NGOẠI LỆ: {NGOAI_LE_TRICH[p]}]" if p in NGOAI_LE_TRICH else ""))
    print(f"bị loại: {len(bao['loai'])}")
    for p, ly in sorted(bao["loai"], key=lambda x: (x[1].startswith("ngoài"), x[0])):
        print(f"  {p}  [{ly}]")


def _cung_duong(a, b) -> bool:
    return os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def ly_do_khong_lam_moi(ra: Path) -> str:
    """Rỗng nếu `ra` đúng là GỐC kho bản xuất cũ của script này: gốc kho = ra (không phải thư mục con của kho khác), nhánh main,
    đúng 1 commit trên mọi ref với dấu DAU_COMMIT, không tệp thay đổi / chưa theo dõi / bị bỏ qua. Ngược lại trả lý do."""
    try:
        goc = _git("rev-parse", "--show-toplevel", o=ra).decode("utf-8").strip()
        if not _cung_duong(goc, ra):
            return f"không phải gốc kho git (gốc kho là {goc})"
        nhanh = subprocess.run(["git", "-C", str(ra), "symbolic-ref", "-q", "--short", "HEAD"], capture_output=True
                               ).stdout.decode("utf-8").strip()
        if nhanh != "main":
            return f"đang ở nhánh «{nhanh or 'HEAD rời'}», phải là main"
        n = _git("rev-list", "--all", "--count", o=ra).decode().strip()
        if n != "1":
            return f"có {n} commit trên các ref, bản xuất phải đúng 1"
        if _git("log", "-1", "--format=%s", o=ra).decode("utf-8").strip() != DAU_COMMIT:
            return "commit không mang dấu bản xuất"
        ban = _git("status", "--porcelain", "--ignored", "--untracked-files=all", o=ra).decode("utf-8", "replace")
        if ban.strip():
            return "có tệp thay đổi / chưa theo dõi / bị git bỏ qua: " + ", ".join(d[3:] for d in ban.splitlines()[:5] if d)
    except subprocess.CalledProcessError as e:
        return f"không phải kho git đọc được ({e.stderr.decode('utf-8', 'replace').strip()[:120]})"
    return ""


def xuat(ra: Path, bao: dict) -> None:
    """Ghi bản xuất vào thư mục MỚI (rỗng) `ra` và tạo một commit gốc."""
    tep = {**bao["giu"], **bao["ci"]}
    for p, b in tep.items():
        d = ra / p
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_bytes(b)
    _git("init", "-q", "-b", "main", o=ra)
    _git("config", "core.autocrlf", "false", o=ra)
    _git("add", "-A", "-f", o=ra)
    _git("-c", "user.name=kmdg-xuat", "-c", "user.email=kmdg-xuat@users.noreply.github.com", "-c", "commit.gpgsign=false",
         "commit", "-q", "-m", DAU_COMMIT, o=ra)


def kiem_lai(ra: Path, bao: dict) -> list:
    """Quét lại đúng thứ sẽ được đẩy đi (commit HEAD của bản xuất), không tin danh sách trong bộ nhớ."""
    loi = []
    goc = _git("rev-parse", "--show-toplevel", o=ra).decode("utf-8").strip()
    if not _cung_duong(goc, ra):
        loi.append(f"gốc kho git là {goc}, không phải {ra}")
    n = _git("rev-list", "--all", "--count", o=ra).decode().strip()
    if n != "1":
        loi.append(f"bản xuất có {n} commit, phải đúng 1")
    tep = ds_tep("HEAD", o=ra)
    mong = {**bao["giu"], **bao["ci"]}
    loi += [f"thừa trong commit: {p}" for p in sorted(set(tep) - set(mong))]
    loi += [f"thiếu trong commit: {p}" for p in sorted(set(mong) - set(tep))]
    for p, b in doc_nhieu("HEAD", tep, o=ra).items():
        if len(b) > TRAN_MB * 1024 * 1024:
            loi.append(f"tệp > {TRAN_MB} MB: {p}")
        if TEN_BI_MAT.search(p) or tim_bi_mat(p, b.decode("utf-8", "replace")):
            loi.append(f"nghi bí mật: {p}")
        if tim_duong_may(p, b.decode("utf-8", "replace")):
            loi.append(f"có đường dẫn máy thật: {p}")
        if p in mong and b != mong[p]:
            loi.append(f"nội dung khác kho nguồn: {p}")
    return loi


def xuat_ra(ra: Path, bao: dict, lam_moi: bool = False) -> int:
    """Xuất vào `ra`. Thư mục không rỗng chỉ được nhận khi lam_moi và ly_do_khong_lam_moi rỗng; khi đó dựng bản mới ở thư mục
    bên cạnh, kiểm lại, rồi mới đổi chỗ (bản cũ đổi tên, giữ nguyên, không xóa gì)."""
    ra = ra.resolve()
    # chặn cả kho chính khi chạy từ worktree (gốc kho chính = cha của thư mục git chung)
    chung = Path(_git("rev-parse", "--path-format=absolute", "--git-common-dir").decode("utf-8").strip()).resolve().parent
    if any(ra.is_relative_to(g) for g in (GOC_KHO, chung)):
        print(f"TỪ CHỐI: {ra} nằm trong kho")
        return 1
    if ra.exists() and not ra.is_dir():
        print(f"TỪ CHỐI: {ra} là tệp, không phải thư mục")
        return 1
    if ra.parent == ra:
        print(f"TỪ CHỐI: {ra} là gốc ổ đĩa")
        return 1
    if not (ra.exists() and any(ra.iterdir())):
        ra.mkdir(parents=True, exist_ok=True)
        xuat(ra, bao)
    else:
        if not lam_moi:
            print(f"TỪ CHỐI: {ra} không rỗng (muốn dựng lại bản xuất cũ: thêm --lam-moi)")
            return 1
        ly = ly_do_khong_lam_moi(ra)
        if ly:
            print(f"TỪ CHỐI --lam-moi: {ra}: {ly}. Không xóa, không ghi gì.")
            return 1
        dau = time.strftime("%Y%m%d-%H%M%S")
        moi, cu = ra.with_name(f"{ra.name}.moi-{dau}"), ra.with_name(f"{ra.name}.cu-{dau}")
        if moi.exists() or cu.exists():
            print(f"TỪ CHỐI: {moi} hoặc {cu} đã có")
            return 1
        moi.mkdir()
        xuat(moi, bao)
        for dong in subprocess.run(["git", "-C", str(ra), "config", "--local", "--get-regexp", r"^(remote\.|branch\.main\.)"],
                                   capture_output=True).stdout.decode("utf-8").splitlines():
            khoa, _, gt = dong.partition(" ")
            _git("config", "--add", khoa, gt, o=moi)
        loi = kiem_lai(moi, bao)
        if loi:
            print("KHÔNG ĐẠT khi kiểm lại bản mới:", *loi, sep="\n  ")
            print(f"bản cũ {ra} giữ nguyên; bản mới lỗi để ở {moi}")
            return 1
        try:
            ra.rename(cu)
        except OSError as e:
            print(f"KHÔNG ĐẠT: không đổi tên được {ra} ({e}); bản cũ giữ nguyên, bản mới để ở {moi}")
            return 1
        try:
            moi.rename(ra)
        except OSError as e:
            cu.rename(ra)   # trả bản cũ về chỗ cũ
            print(f"KHÔNG ĐẠT: không đưa được bản mới vào {ra} ({e}); bản cũ trả về chỗ cũ, bản mới để ở {moi}")
            return 1
        print(f"bản xuất cũ chuyển sang {cu} (không xóa; xem lại rồi tự xóa)")
    loi = kiem_lai(ra, bao)
    if loi:
        print("KHÔNG ĐẠT khi kiểm lại bản xuất:", *loi, sep="\n  ")
        return 1
    print(f"đã xuất ra {ra}; kiểm lại commit gốc: 1 commit, 0 bí mật, 0 đường dẫn máy thật, 0 tệp > {TRAN_MB} MB, khớp từng byte với {bao['ref'][:7]}")
    return 0


# --day (Thủy Còi quyết theo quyền anh Dũng giao, 18/12/2026, sau lần thứ hai bản công khai trượt CI): chỉ đẩy khi lớp nhanh
# chạy trên CHÍNH bản xuất (đúng thứ CI sẽ chạy, cùng danh sách bỏ qua) xanh.
URL_REPO = "https://github.com/DungHoang1985/ky-mon-don-giap.git"
CHO_MAY = Path(os.environ.get("LOCALAPPDATA", "").strip() or Path.home() / "AppData" / "Local") / "thuy-coi" / "cho_may.py"


def tham_so_bo_qua(ra: Path) -> list:
    """Đọc .github/kiem-thu-bo-qua.txt của bản xuất y như bước «Lớp nhanh» của CI: dòng bắt đầu bằng `--`, bỏ \\r cuối."""
    f = ra / ".github" / "kiem-thu-bo-qua.txt"
    return [d.rstrip("\r") for d in f.read_text(encoding="utf-8").split("\n") if d.rstrip("\r").startswith("--")]


def chay_lop_nhanh(ra: Path, python: str, qua_cho_may: bool = True) -> tuple:
    """Chạy lớp nhanh (pytest -m "not slow") trong <ra>/ma-nguon với danh sách bỏ qua của bản xuất. Trả (đạt, dòng tổng kết).
    Không ghi gì vào bản xuất (không .pyc, không cache) để bản xuất vẫn sạch cho --lam-moi lần sau."""
    lenh = [python, "-m", "pytest", "-m", "not slow", "-p", "no:cacheprovider", "-q", *tham_so_bo_qua(ra)]
    if qua_cho_may and not CHO_MAY.is_file():
        print(f"CẢNH BÁO: không thấy {CHO_MAY} — lớp nhanh CHẠY NGOÀI HÀNG ĐỢI của máy, có thể tranh RAM với việc khác", flush=True)
    elif qua_cho_may:
        lenh = [sys.executable, "-I", str(CHO_MAY), "--cho-phut", "300", "--chay", "--", *lenh]
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "OPENBLAS_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    kq = subprocess.run(lenh, cwd=ra / "ma-nguon", env=env, capture_output=True)
    ra_chu = (kq.stdout + kq.stderr).decode("utf-8", "replace")
    tong = next((d.strip() for d in reversed(ra_chu.splitlines())
                 if re.search(r"\b(passed|failed|error|errors|no tests ran)\b", d)), ra_chu.strip()[-300:])
    return kq.returncode == 0, tong


def _kiem_ban_day(ra: Path, bao: dict) -> list:
    """Bản xuất `ra` đủ điều kiện đẩy: gốc kho bản xuất 1 commit sạch, khớp từng byte với ref vừa quét. Trả danh sách lỗi."""
    ly = ly_do_khong_lam_moi(ra)
    return [ly] if ly else kiem_lai(ra, bao)


def day_ban_xuat(ra: Path, bao: dict, sha_cu: str, python: str, qua_cho_may: bool = True, day=None, lop_nhanh=None) -> int:
    """Đẩy đè bản xuất `ra` lên URL_REPO (force-with-lease theo sha_cu) CHỈ KHI: `ra` là bản xuất 1 commit sạch, khớp từng byte
    với ref vừa quét, và lớp nhanh trên chính `ra` xanh. Ghim SHA commit đã kiểm trước khi chạy lớp nhanh; sau lớp nhanh kiểm lại
    HEAD vẫn đúng SHA đó và bản xuất vẫn đạt, rồi đẩy đích danh `<SHA đã kiểm>:refs/heads/main` (không đẩy tên nhánh, để commit
    đổi trong lúc chờ máy không lọt lên). `day` / `lop_nhanh` để thay lệnh đẩy / lớp nhanh trong ca thử."""
    ra = ra.resolve()
    if not re.fullmatch(r"[0-9a-f]{40}", sha_cu or ""):
        print("TỪ CHỐI ĐẨY: --sha-cu phải là SHA đầy đủ 40 ký tự của main hiện trên GitHub")
        return 1
    loi = _kiem_ban_day(ra, bao)
    if loi:
        print(f"TỪ CHỐI ĐẨY: {ra} không phải bản xuất sạch khớp ref đã quét:", *loi, sep="\n  ")
        return 1
    sha_kiem = _git("rev-parse", "HEAD", o=ra).decode().strip()
    dat, tong = (lop_nhanh or chay_lop_nhanh)(ra, python, qua_cho_may)
    print(f"lớp nhanh trên bản xuất {sha_kiem[:7]}: {tong}")
    if not dat:
        print("TỪ CHỐI ĐẨY: lớp nhanh trên bản xuất trượt (CI sẽ đỏ) — sửa mã hoặc danh sách bỏ qua rồi xuất lại")
        return 1
    try:
        sha_sau = _git("rev-parse", "HEAD", o=ra).decode().strip()
    except subprocess.CalledProcessError:
        sha_sau = ""
    loi = [] if sha_sau == sha_kiem else [f"HEAD đổi từ {sha_kiem[:7]} sang {sha_sau[:7] or '?'} trong lúc chạy lớp nhanh"]
    loi = loi or _kiem_ban_day(ra, bao)
    if loi:
        print("TỪ CHỐI ĐẨY: bản xuất đổi sau khi chạy lớp nhanh:", *loi, sep="\n  ")
        return 1
    lenh = ["git", "-C", str(ra), "push", f"--force-with-lease=main:{sha_cu}", URL_REPO, f"{sha_kiem}:refs/heads/main"]
    kq = (day or (lambda l: subprocess.run(l).returncode))(lenh)
    if kq != 0:
        print("KHÔNG ĐẠT: git push trả mã", kq)
        return 1
    print("đã đẩy", sha_kiem, "lên", URL_REPO)
    return 0


def ly_do_co_mau_thuan(day: bool, chi_quet: bool, lam_moi: bool, ra) -> str:
    """--day chỉ đẩy bản xuất đã dựng; đi cùng --chi-quet / --lam-moi là yêu cầu mâu thuẫn → từ chối, không làm gì."""
    if day and chi_quet:
        return "--day đi cùng --chi-quet (chỉ quét thì không được đẩy)"
    if day and lam_moi:
        return "--day đi cùng --lam-moi (dựng lại và đẩy phải là hai lần chạy riêng)"
    if day and not ra:
        return "--day cần --ra <bản xuất đã dựng>"
    return ""


def _go_chi_doc(ham, duong, _loi) -> None:
    os.chmod(duong, stat.S_IWRITE)   # tệp đối tượng git chỉ đọc trên Windows
    ham(duong)


def _git_thu(o: Path, *a) -> None:
    _git("-c", "user.name=thu", "-c", "user.email=thu@example.invalid", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false",
         *a, o=o)


def _tao_ban_xuat_gia(o: Path, them: dict | None = None) -> None:
    """Kho git giả trông như bản xuất cũ: nhánh main, 1 commit dấu DAU_COMMIT, .gitignore bỏ qua .env."""
    for p, b in {".gitignore": b".env\n", "ma-nguon/a.py": b"a = 1\n", "con/b.py": b"b = 2\n", **(them or {})}.items():
        (o / p).parent.mkdir(parents=True, exist_ok=True)
        (o / p).write_bytes(b)
    _git_thu(o, "init", "-q", "-b", "main")
    _git_thu(o, "add", "-A")
    _git_thu(o, "commit", "-q", "-m", DAU_COMMIT)


def _anh_thu_muc(o: Path) -> dict:
    return {str(p.relative_to(o)): p.read_bytes() for p in o.rglob("*") if p.is_file() and ".git" not in p.relative_to(o).parts}


def thu_lam_moi_va_ci(ref: str, ci: dict) -> list:
    """Ca cố ý sai cho --lam-moi và mẫu CI, chạy trong thư mục tạm (không đụng kho thật, không đụng bản xuất thật)."""
    ca = []
    tam = Path(tempfile.mkdtemp(prefix="kmdg-thu-xuat-"))
    bao_nho = {"ref": "0" * 40, "giu": {"ma-nguon/a.py": b"a = 1\n"}, "ci": ci}
    try:
        # 1. đích có tệp bị git bỏ qua (.env): phải dừng, .env và mọi tệp còn nguyên
        cu = tam / "ban-cu"
        cu.mkdir()
        _tao_ban_xuat_gia(cu)
        ca.append(("--lam-moi nhận bản xuất cũ hợp lệ (đối chứng)", ly_do_khong_lam_moi(cu) == ""))
        (cu / ".env").write_bytes(b"BI_MAT=1\n")
        truoc = _anh_thu_muc(cu)
        kq = xuat_ra(cu, bao_nho, lam_moi=True)
        ca.append(("--lam-moi dừng khi có tệp bị bỏ qua (.env), .env và cây còn nguyên",
                   kq == 1 and "bỏ qua" in ly_do_khong_lam_moi(cu) and _anh_thu_muc(cu) == truoc
                   and (cu / ".env").read_bytes() == b"BI_MAT=1\n" and not list(tam.glob("ban-cu.*"))))
        (cu / ".env").unlink()
        # 2. đích là thư mục con của bản xuất: phải dừng, không xóa gì
        truoc = _anh_thu_muc(cu)
        kq = xuat_ra(cu / "con", bao_nho, lam_moi=True)
        ca.append(("--lam-moi dừng khi đích là thư mục con của kho", kq == 1 and "gốc kho" in ly_do_khong_lam_moi(cu / "con")
                   and _anh_thu_muc(cu) == truoc))
        # 3. sai nhánh; 4. hơn 1 commit
        _git_thu(cu, "checkout", "-q", "-b", "khac")
        ca.append(("--lam-moi dừng khi không ở nhánh main", xuat_ra(cu, bao_nho, lam_moi=True) == 1 and _anh_thu_muc(cu) == truoc))
        _git_thu(cu, "checkout", "-q", "main")
        _git_thu(cu, "commit", "-q", "--allow-empty", "-m", DAU_COMMIT)
        ca.append(("--lam-moi dừng khi có hơn 1 commit", xuat_ra(cu, bao_nho, lam_moi=True) == 1 and _anh_thu_muc(cu) == truoc))
        # 5. đối chứng: bản xuất thật của script, làm mới được; bản mới 1 commit, giữ remote, bản cũ đổi tên giữ lại
        ra = tam / "ban-xuat"
        dat = xuat_ra(ra, bao_nho) == 0
        _git("remote", "add", "origin", "https://example.invalid/thu.git", o=ra)
        bao_nho["giu"]["ma-nguon/a.py"] = b"a = 2\n"
        dat = dat and xuat_ra(ra, bao_nho, lam_moi=True) == 0
        con_cu = list(tam.glob("ban-xuat.cu-*"))
        ca.append(("--lam-moi đúng đích: dựng ở thư mục mới, 1 commit, giữ remote, bản cũ giữ lại",
                   dat and (ra / "ma-nguon/a.py").read_bytes() == b"a = 2\n" and not kiem_lai(ra, bao_nho)
                   and _git("remote", "get-url", "origin", o=ra).strip() == b"https://example.invalid/thu.git"
                   and len(con_cu) == 1 and (con_cu[0] / "ma-nguon/a.py").read_bytes() == b"a = 1\n"))
        # 6. kiểm lại đối chiếu cả tệp CI: mẫu khác thứ đã ghi thì trượt
        lech = {**bao_nho, "ci": {**ci, ".github/workflows/kiem-thu.yml": ci[".github/workflows/kiem-thu.yml"] + b"# sua\n"}}
        ca.append(("kiểm lại bắt tệp CI khác mẫu tại ref",
                   "nội dung khác kho nguồn: .github/workflows/kiem-thu.yml" in kiem_lai(ra, lech)))
        # 7. mẫu CI trong thư mục làm việc khác bản commit: dùng bản commit (CRLF chuẩn hóa về LF)
        k = tam / "kho-ci"
        k.mkdir()
        _tao_ban_xuat_gia(k, {DUONG_CI + "kiem-thu.yml": b"ban: commit\r\n", DUONG_CI + "kiem-thu-bo-qua.txt": b"--ignore=x\n",
                              DUONG_CI + "gitattributes": b"* -text\n", DUONG_CI + "LICENSE": b"MIT\n",
                              DUONG_CI + "NOTICE.md": b"notice\n"})
        (k / DUONG_CI / "kiem-thu.yml").write_bytes(b"ban: thu-muc-lam-viec\n")
        ca.append(("mẫu CI đọc từ bản commit, không từ thư mục làm việc",
                   doc_mau_ci("HEAD", o=k)[".github/workflows/kiem-thu.yml"] == b"ban: commit\n"))
    finally:
        shutil.rmtree(tam, onexc=_go_chi_doc)
    return ca


def thu_day() -> list:
    """Ca cố ý sai cho --day, trong thư mục tạm, KHÔNG đẩy thật (lệnh đẩy được thay bằng hàm ghi lại). Cần pytest ở sys.executable
    (chạy --thu-sai bằng .venv312)."""
    ca = []
    tam = Path(tempfile.mkdtemp(prefix="kmdg-thu-day-"))
    sha = "a" * 40
    test = (b"from pathlib import Path\n\n\ndef test_ok():\n    assert 1 + 1 == 2\n\n\n"
            b"def test_doc_bao_cao():\n    (Path(__file__).resolve().parents[2] / 'bao-cao' / 'a.txt').read_text()\n")
    da_day = []

    def gia_day(lenh):
        da_day.append(lenh)
        return 0

    def dung(ten, bo_qua):
        bao = {"ref": "0" * 40, "giu": {"ma-nguon/tests/test_x.py": test}, "ci": {".github/kiem-thu-bo-qua.txt": bo_qua}}
        ra = tam / ten
        xuat_ra(ra, bao)
        return ra, bao

    try:
        # 1. bản xuất có test đọc bao-cao/ chưa nằm trong danh sách bỏ qua: lớp nhanh trượt → không đẩy
        ra, bao = dung("thieu-bo-qua", b"# trong\n")
        kq = day_ban_xuat(ra, bao, sha, sys.executable, qua_cho_may=False, day=gia_day)
        ca.append(("--day từ chối khi lớp nhanh trên bản xuất trượt (test đọc bao-cao/ chưa bỏ qua), không gọi đẩy",
                   kq == 1 and not da_day))
        # 2. đối chứng: đã bỏ qua đúng ca đó → lớp nhanh xanh → đẩy với force-with-lease đúng SHA cũ; bản xuất vẫn sạch
        ra, bao = dung("du-bo-qua", b"--deselect=tests/test_x.py::test_doc_bao_cao\r\n")
        kq = day_ban_xuat(ra, bao, sha, sys.executable, qua_cho_may=False, day=gia_day)
        sha_ra = _git("rev-parse", "HEAD", o=ra).decode().strip()
        ca.append(("--day đẩy khi lớp nhanh xanh (đối chứng), lease đúng SHA cũ, đẩy đích danh SHA đã kiểm, bản xuất sạch",
                   kq == 0 and len(da_day) == 1 and f"--force-with-lease=main:{sha}" in da_day[0] and URL_REPO in da_day[0]
                   and da_day[0][-1] == f"{sha_ra}:refs/heads/main" and ly_do_khong_lam_moi(ra) == ""))
        # 3. SHA cũ không đầy đủ → từ chối trước khi chạy gì
        ca.append(("--day từ chối --sha-cu không phải SHA đầy đủ",
                   day_ban_xuat(ra, bao, "2def303", sys.executable, qua_cho_may=False, day=gia_day) == 1 and len(da_day) == 1))

        # 3b. HEAD đổi trong lúc chờ / chạy lớp nhanh (lớp nhanh giả trả xanh sau khi amend) → không đẩy
        def nhanh_doi_head(r, _py, _cm):
            _git_thu(r, "commit", "-q", "--amend", "--allow-empty", "-m", DAU_COMMIT + " ")
            return True, "1 passed (giả)"
        ca.append(("--day từ chối khi HEAD đổi trong lúc chạy lớp nhanh, không gọi đẩy",
                   day_ban_xuat(ra, bao, sha, sys.executable, qua_cho_may=False, day=gia_day, lop_nhanh=nhanh_doi_head) == 1
                   and len(da_day) == 1))
        # 3c. cờ mâu thuẫn qua main(): --day + --chi-quet / --lam-moi phải từ chối, không gọi đẩy
        goc_day, goc_argv = globals()["day_ban_xuat"], sys.argv
        goi = []
        globals()["day_ban_xuat"] = lambda *a, **k: goi.append(a) or 0
        try:
            for co in ("--chi-quet", "--lam-moi"):
                sys.argv = ["xuat_repo_github.py", "--day", co, "--ra", str(ra), "--sha-cu", sha]
                kq_main = main()
                ca.append((f"--day đi cùng {co} bị từ chối, không gọi đẩy", kq_main == 1 and not goi))
        finally:
            globals()["day_ban_xuat"], sys.argv = goc_day, goc_argv
        # 4. bản xuất bị sửa sau khi dựng (lệch ref đã quét) → từ chối
        (ra / "ma-nguon/tests/test_x.py").write_bytes(test + b"# sua\n")
        _git_thu(ra, "commit", "-q", "--amend", "-a", "-m", DAU_COMMIT)
        ca.append(("--day từ chối bản xuất không khớp ref đã quét",
                   day_ban_xuat(ra, bao, sha, sys.executable, qua_cho_may=False, day=gia_day) == 1 and len(da_day) == 1))
    finally:
        shutil.rmtree(tam, onexc=_go_chi_doc)
    return ca


def _ghep(*manh) -> str:
    """Ghép mảnh lúc chạy (dấu ¦ thay cho gạch ngược) để mã nguồn script này không tự khớp bộ lọc đường dẫn."""
    return "".join(manh).replace("¦", chr(92))


# (tệp giả, dạng DUY NHẤT phải bắt được, nội dung): mỗi dạng ít nhất một ca chỉ dạng đó bắt, nên gỡ dạng nào thì đúng ca đó trượt.
CA_DUONG_MAY = [
    ("ma-nguon/_thu_dm_o_dia.py", "ổ đĩa", _ghep("# xem D", ":¦¦kho-rieng¦¦a.py\n")),
    ("ma-nguon/_thu_dm_o_dia_dau_cach.py", "ổ đĩa", _ghep("P = r'G", ":¦Kho Rieng¦du an¦a.py'\n")),
    ("ma-nguon/_thu_dm_o_dia_gach_duoi.py", "ổ đĩa", _ghep("P = r'D", ":¦_luu¦a'\n")),
    ("ma-nguon/_thu_dm_o_dia_mot_chu.py", "ổ đĩa", _ghep("P = r'D", ":¦n¦a.py'\n")),
    ("ma-nguon/_thu_dm_program_khac.py", "ổ đĩa", _ghep("P = r'C", ":¦Program Files¦Ung Dung Rieng¦a.exe'\n")),
    ("ma-nguon/_thu_dm_kho_web_con.py", "ổ đĩa", _ghep("# E", ":¦¦kho-web¦¦rieng\n")),
    ("ma-nguon/_thu_dm_chrome_sai_tep.py", "ổ đĩa", _ghep("P = r'C", ":¦Program Files¦Google¦Chrome¦Application¦chrome.exe'\n")),
    ("ma-nguon/_thu_dm_xuong_dong.py", "ổ đĩa sau ký hiệu xuống dòng", _ghep("s = 'xem¦", "nD", ":¦¦kho-rieng'\n")),
    ("ma-nguon/_thu_dm_o_mang.py", "ổ mạng, gạch ngược", _ghep("P = r'¦", "¦may-chu¦kho¦a.py'\n")),
    ("ma-nguon/_thu_dm_o_mang_xuoi.py", "ổ mạng, gạch xuôi", _ghep("P = '/", "/may-chu/kho/a.py'\n")),
    ("ma-nguon/_thu_dm_thiet_bi.py", "tiền tố thiết bị", _ghep("P = r'¦", "¦?¦UNC¦may-chu'\n")),
    ("ma-nguon/_thu_dm_file.py", "địa chỉ file", _ghep("P = 'file", "://may-chu/kho/a.py'\n")),
    ("cong-cu-ai/_thu_dm_wsl.sh", "ổ gắn WSL", _ghep("cd /mn", "t/c/kho-rieng\n")),
    ("ma-nguon/_thu_dm_nguoi_dung.py", "thư mục người dùng", _ghep("P = '/Us", "ers/ten-that/a.py'\n")),
    ("ma-nguon/_thu_dm_home.py", "thư mục người dùng", _ghep("P = '/ho", "me/ten-that/a.py'\n")),
    ("cong-cu-ai/_thu_dm_git_bash.sh", "Git Bash", _ghep("cd /", "d/kho-rieng\n")),
    ("ma-nguon/_thu_dm_ma_hoa.py", "ổ đĩa mã hóa", _ghep("P = 'd%", "3A/kho-rieng'\n")),
]
CA_KHONG_PHAI_DUONG = [("ma-nguon/_thu_dm_ok.py", _ghep("# https://vi-du.invalid/a/b  1/2/3  s = 'Gợi ý:¦n'  re = r'¦d:¦d¦d'  a/b/c.py\n"))]


def ca_duong_sai(mau: dict | None = None) -> list:
    """Tên các ca đường dẫn KHÔNG đạt với bộ mẫu `mau`: ca phải bắt mà dạng dự kiến không bắt / có dạng khác bắt; ca vô hại mà bị bắt."""
    sai = [p for p, ten, chu in CA_DUONG_MAY if {t for t, _ in tim_duong_may(p, chu, mau)} != {ten}]
    return sai + [p for p, chu in CA_KHONG_PHAI_DUONG if tim_duong_may(p, chu, mau)]


def thu_duong_may() -> list:
    """Ca cố ý sai cho bộ lọc đường dẫn máy và cảnh báo hàng đợi; không cần văn bản sách nên CI cũng chạy
    (tests/test_xuat_repo_duong_may.py)."""
    ca = [("đường dẫn máy: đủ bộ mẫu thì mọi ca đạt", ca_duong_sai() == [])]
    for ten in MAU_DUONG_MAY:   # gỡ từng dạng: đúng các ca của dạng đó trượt, không ca nào khác
        cua_dang = [p for p, t, _ in CA_DUONG_MAY if t == ten]
        ca.append((f"đường dẫn máy: gỡ dạng «{ten}» thì đúng ca của nó trượt",
                   bool(cua_dang) and ca_duong_sai({t: m for t, m in MAU_DUONG_MAY.items() if t != ten}) == cua_dang))
    ca.append(("đường dẫn máy: chuỗi cho phép chỉ đúng tệp đã khai, thêm đuôi là bị bắt",
               all(not tim_duong_may(t, s) and tim_duong_may("ma-nguon/khac.py", s) and tim_duong_may(t, s + "rieng")
                   for s, ds in DUONG_CHO_PHEP.items() for t in ds.split())))
    ban = CA_DUONG_MAY[0][2].encode()
    tam = Path(tempfile.mkdtemp(prefix="kmdg-thu-duong-"))
    goc_quet, goc_xuat, goc_cho, goc_argv = globals()["quet"], globals()["xuat_ra"], globals()["CHO_MAY"], sys.argv
    try:
        # chốt kiểm lại commit: xuất thẳng (bỏ qua chốt quét) một tệp có đường dẫn → phải báo đúng lỗi đó
        bao = {"ref": "0" * 40, "giu": {"ma-nguon/a.py": ban}, "ci": {}, "bi_mat": [], "duong_may": [], "loai": [], "trich_duoc_phep": [],
               "tong_tep_kho": 1}
        ra = tam / "ra"
        xuat(ra, bao)
        ca.append(("kiểm lại commit bắt đường dẫn máy", kiem_lai(ra, bao) == ["có đường dẫn máy thật: ma-nguon/a.py"]))
        # chốt từ chối ở main(): quét báo có đường dẫn → mã 1, không gọi xuất; đối chứng quét sạch → có gọi
        da_xuat = []
        globals()["xuat_ra"] = lambda *a, **k: da_xuat.append(a) or 0
        sys.argv = ["xuat_repo_github.py", "--ra", str(tam / "khac")]
        globals()["quet"] = lambda ref: {**bao, "duong_may": [["ma-nguon/a.py", "x"]]}
        tu_choi = main() == 1 and not da_xuat
        globals()["quet"] = lambda ref: bao
        ca.append(("main() từ chối xuất khi có đường dẫn máy (đối chứng: sạch thì xuất)", tu_choi and main() == 0 and len(da_xuat) == 1))
        # thiếu cho_may.py: phải cảnh báo ra màn hình; không đòi hàng đợi thì không cảnh báo
        (ra / ".github").mkdir()
        (ra / ".github/kiem-thu-bo-qua.txt").write_bytes(b"")
        (ra / "ma-nguon/test_x.py").write_bytes(b"def test_ok():\n    pass\n")
        globals()["CHO_MAY"] = tam / "khong-co.py"
        in_ra = []
        for qua in (True, False):
            with contextlib.redirect_stdout(io.StringIO()) as man_hinh:
                dat, _ = chay_lop_nhanh(ra, sys.executable, qua)
            in_ra.append((dat, "CẢNH BÁO" in man_hinh.getvalue() and "NGOÀI HÀNG ĐỢI" in man_hinh.getvalue()))
        ca.append(("thiếu cho_may.py thì cảnh báo ra màn hình", in_ra == [(True, True), (True, False)]))
    finally:
        globals().update(quet=goc_quet, xuat_ra=goc_xuat, CHO_MAY=goc_cho)
        sys.argv = goc_argv
        shutil.rmtree(tam, onexc=_go_chi_doc)
    return ca


def thu_sai(ref: str) -> int:
    """Ca cố ý sai: nhét tệp giả vào lượt quét, từng tệp phải rơi đúng chỗ."""
    tep = ds_tep(ref)
    p_sach = next(p for p in tep if p.startswith("van-ban-sach/") and p.count("/") >= 2 and p.endswith(".md"))
    doan = doc_nhieu(ref, [p_sach])[p_sach][:6000]
    # Chuỗi khóa giả dựng lúc chạy (ghép mảnh) để mã nguồn script này không tự khớp mẫu bí mật.
    tien_to = b"sk-" + b"ant-" + b"api03-"
    gia_tri = b"abcdefgh" + b"ijklmnop"
    gia = {
        "ma-nguon/_thu_khoa.py": b"API" + b"_KEY = \"" + tien_to + b"A" * 40 + b"\"\n",
        "ma-nguon/settings.ini": b"[db]\npass" + b"word=" + gia_tri + b"\n",
        "ma-nguon/_thu_khoa_hau_to.py": b"SECRET" + b"_KEY = \"" + gia_tri + b"\"\n",
        "cong-cu-ai/_thu_khoa.sh": b"export API" + b"_KEY=" + gia_tri + b"\n",
        "ma-nguon/Van-Ban-Sach/a.py": b"a = 1\n",
        # không phải bí mật: nháy đóng khác loại, gán tên biến trong mã, giá trị ngắn / tham chiếu biến môi trường trong cấu hình
        "ma-nguon/_thu_khong_khoa.py": b"x = 1  # api" + b"_key = \"" + gia_tri + b"'\ntok" + b"en = lay_token_tu_bien_moi_truong()\n"
                                       + b"pass" + b"word=mat_khau_nguoi_dung_nhap\n",
        "ma-nguon/_thu_cau_hinh_ok.ini": b"tok" + b"en=${GITHUB_TOKEN}\npass" + b"word=\nsec" + b"ret = ngan\n",
        **{p: chu.encode() for p, _, chu in CA_DUONG_MAY},   # đường dẫn máy thật, mỗi dạng một tệp
        **{p: chu.encode() for p, chu in CA_KHONG_PHAI_DUONG},
        "du-lieu-kiem-thu/_thu_trich.md": doan,
        "ma-nguon/_thu_trich.py": b'DOAN = """' + doan + b'"""\n',
        "ma-nguon/toan_van.md": doan,
        "quy-tac/_thu_trich.csv": doan,
        "du-lieu-kiem-thu/sach.pdf": b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n",
        "du-lieu-kiem-thu/_thu_anh.png": b"\x89PNG\r\n\x1a\n",
        "quy-tac/nhat-ky/a.md": b"ghi chep\n",
        "ma-nguon/bao-cao/a.txt": b"bao cao\n",
        "ma-nguon/van-ban-sach/a.py": b"a = 1\n",
        "du-lieu-kiem-thu/_thu_lon.csv": b"a\n" * (TRAN_MB * 512 * 1024 + 1),
        "quy-tac/_nhap-api/_thu.csv": b"a\n",
        "ma-nguon/.env": b"A=1\n",
        "ma-nguon/_thu-tu-cam.txt": b"a\n",
        "bao-cao/_thu.py": b"a = 1\n",
        "thu-muc-moi/_thu.py": b"a = 1\n",
        # ngoại lệ chỉ theo đúng tên tệp: tên gần giống vẫn bị loại; tệp ngoại lệ vẫn bị quét bí mật
        "du-lieu-kiem-thu/HKO_tiet_khi_2013_2016_x.csv": doan,
        "quy-tac/luat-luan/DB/DB-HN.json": doan + b"\napi" + b"_key = \"" + tien_to + b"B" * 40 + b"\"\n",
    }
    ci_gia = {".github/_thu_duong.yml": CA_DUONG_MAY[0][2].encode()}
    bao = quet(ref, them_tep=gia, them_ci=ci_gia)
    loai = dict(bao["loai"])
    canh_bao = {p for p, _ in bao["bi_mat"]}
    du_kien = {"ma-nguon/_thu_khoa.py", "ma-nguon/settings.ini", "quy-tac/luat-luan/DB/DB-HN.json", "ma-nguon/_thu_khoa_hau_to.py",
               "cong-cu-ai/_thu_khoa.sh"}

    duong = {p for p, _ in bao["duong_may"]}
    duong_du_kien = {p for p, _, _ in CA_DUONG_MAY} | set(ci_gia)

    def bi_loai(p, chu):
        return p not in bao["giu"] and chu in loai.get(p, "")

    def giu_va_ke(p):
        return p in bao["giu"] and any(q == p for q, *_ in bao["trich_duoc_phep"])

    ca = [
        ("khóa giả trong mã bị bắt", "ma-nguon/_thu_khoa.py" in canh_bao),
        ("gán không nháy trong .ini bị bắt", "ma-nguon/settings.ini" in canh_bao),
        ("tên khóa có hậu tố (SECRET_KEY) bị bắt", "ma-nguon/_thu_khoa_hau_to.py" in canh_bao),
        ("export KEY=... không nháy trong .sh bị bắt", "cong-cu-ai/_thu_khoa.sh" in canh_bao),
        ("không cảnh báo: nháy đóng khác loại, tên biến trong mã, cấu hình không chứa giá trị",
         not canh_bao & {"ma-nguon/_thu_khong_khoa.py", "ma-nguon/_thu_cau_hinh_ok.ini"}),
        ("tập cảnh báo bí mật ĐÚNG BẰNG tập dự kiến (thừa: " + ", ".join(sorted(canh_bao - du_kien)) + "; thiếu: "
         + ", ".join(sorted(du_kien - canh_bao)) + ")", canh_bao == du_kien),
        ("đường dẫn máy thật: tập bị bắt ĐÚNG BẰNG tập dự kiến (thừa: " + ", ".join(sorted(duong - duong_du_kien)) + "; thiếu: "
         + ", ".join(sorted(duong_du_kien - duong)) + ")", duong == duong_du_kien),
        ("đoạn sách ngoài vùng được phép bị loại", bi_loai("du-lieu-kiem-thu/_thu_trich.md", "trùng văn bản sách")),
        ("đoạn sách trong mã ma-nguon/*.py được giữ và được kê ra", giu_va_ke("ma-nguon/_thu_trich.py")),
        ("đoạn sách trong quy-tac/*.csv được giữ và được kê ra", giu_va_ke("quy-tac/_thu_trich.csv")),
        ("văn xuôi .md trùng sách trong ma-nguon bị loại", bi_loai("ma-nguon/toan_van.md", "trùng văn bản sách")),
        ("PDF nhỏ trong thư mục giữ bị loại", bi_loai("du-lieu-kiem-thu/sach.pdf", "PDF")),
        ("ảnh (loại tệp ngoài danh sách) bị loại", bi_loai("du-lieu-kiem-thu/_thu_anh.png", "loại tệp")),
        ("nhật ký ở cấp con bị loại", bi_loai("quy-tac/nhat-ky/a.md", "nhật ký")),
        ("báo cáo ở cấp con bị loại", bi_loai("ma-nguon/bao-cao/a.txt", "báo cáo")),
        ("thư mục sách ở cấp con bị loại dù là mã", bi_loai("ma-nguon/van-ban-sach/a.py", "thư mục sách")),
        ("thư mục sách viết hoa vẫn bị loại", bi_loai("ma-nguon/Van-Ban-Sach/a.py", "thư mục sách")),
        ("tệp quá lớn bị loại", bi_loai("du-lieu-kiem-thu/_thu_lon.csv", "tệp dữ liệu lớn")),
        ("_nhap-api bị loại", bi_loai("quy-tac/_nhap-api/_thu.csv", "_nhap-api")),
        (".env bị loại", bi_loai("ma-nguon/.env", "khóa")),
        ("danh sách từ cấm bị loại", bi_loai("ma-nguon/_thu-tu-cam.txt", "từ cấm")),
        ("bao-cao bị loại dù là mã", bi_loai("bao-cao/_thu.py", "ngoài danh sách giữ")),
        ("thư mục mới chưa khai bị loại", bi_loai("thu-muc-moi/_thu.py", "ngoài danh sách giữ")),
        ("ngoại lệ không lan sang tên gần giống", bi_loai("du-lieu-kiem-thu/HKO_tiet_khi_2013_2016_x.csv", "trùng văn bản sách")),
        ("tệp ngoại lệ được giữ, được kê ra, vẫn bị quét bí mật",
         giu_va_ke("quy-tac/luat-luan/DB/DB-HN.json") and "quy-tac/luat-luan/DB/DB-HN.json" in canh_bao),
        *thu_duong_may(),
        *thu_lam_moi_va_ci(ref, doc_mau_ci(ref)),
        *thu_day(),
    ]
    for ten, dat in ca:
        print(f"{'ĐẠT      ' if dat else 'KHÔNG ĐẠT'} {ten}")
    so_dat = sum(1 for _, d in ca if d)
    print(f"--thu-sai: {so_dat}/{len(ca)} ca ĐẠT")
    return 0 if so_dat == len(ca) else 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--ra", type=Path)
    ap.add_argument("--chi-quet", action="store_true")
    ap.add_argument("--thu-sai", action="store_true")
    ap.add_argument("--lam-moi", action="store_true", help="--ra là GỐC kho bản xuất cũ của script này: dựng bản mới bên cạnh rồi "
                                                           "đổi chỗ, bản cũ đổi tên giữ lại")
    ap.add_argument("--day", action="store_true", help="đẩy đè bản xuất --ra (đã dựng từ --ref) lên GitHub, chỉ khi lớp nhanh "
                                                       "trên chính bản xuất xanh")
    ap.add_argument("--sha-cu", help="với --day: SHA đầy đủ của main hiện trên GitHub (force-with-lease)")
    ap.add_argument("--python", default=sys.executable, help="với --day: python có pytest (vd .venv312) để chạy lớp nhanh")
    a = ap.parse_args()
    if a.thu_sai:
        return thu_sai(a.ref)
    ly = ly_do_co_mau_thuan(a.day, a.chi_quet, a.lam_moi, a.ra)
    if ly:
        print(f"TỪ CHỐI: {ly}")
        return 1
    bao = quet(a.ref)
    in_bao(bao)
    if bao["bi_mat"]:
        print("TỪ CHỐI: có bí mật")
        return 1
    if bao["duong_may"]:
        print("TỪ CHỐI: có đường dẫn máy thật (thay bằng ví dụ chung, hoặc thêm vào DUONG_CHO_PHEP nếu vô hại)")
        return 1
    if a.day:
        return day_ban_xuat(a.ra, bao, a.sha_cu, a.python)
    if a.chi_quet or not a.ra:
        print("chỉ quét: không có bí mật, không có đường dẫn máy thật")
        return 0
    return xuat_ra(a.ra, bao, a.lam_moi)


if __name__ == "__main__":
    sys.exit(main())

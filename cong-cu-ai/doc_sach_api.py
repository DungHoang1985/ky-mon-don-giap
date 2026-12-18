"""Đọc sách bằng tín dụng API (Batch, giảm 50%); hết tín dụng thì phiên Claude Code làm tiếp.

Theo mẫu nguon_ai.py (D:\\he-thong-phap-ly-bds\\cong-cu-ai) và claude_review.py (D:\\EA-SMC\\Tools).
Kết quả API chỉ là bản nháp: phiên chính soát lại trước khi đưa vào quy-tac/.

    python doc_sach_api.py kiem-khoa
    python doc_sach_api.py tao-viec  soat-anh|trich|dich
    python doc_sach_api.py uoc-tinh  soat-anh|trich|dich
    python doc_sach_api.py chay      soat-anh|trich|dich --tran 10
    python doc_sach_api.py tinh-trang soat-anh|trich|dich
    python doc_sach_api.py ghep      soat-anh|trich|dich
    python doc_sach_api.py lay       trich 3          # Claude Code lấy việc còn lại
    python doc_sach_api.py nop       trich tep.json   # rồi nộp kết quả

`chay` thoát 0 khi xong, thoát 10 và in CHUYEN_CLAUDE_CODE khi hết tín dụng, lỗi khóa hoặc chạm trần.
Tiến độ ở cong-cu-ai/ket-qua/<viec>/: viec.jsonl, xong.jsonl, bo-qua.jsonl, dang-chay.json.
"""
import argparse
import base64
import json
import os
import re
import sys
import time
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
VB = GOC / "van-ban-sach"
KQ = GOC / "cong-cu-ai" / "ket-qua"
sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
from ocr_sach import SACH  # noqa: E402

# Ghi rõ địa chỉ: phiên Claude Code đặt ANTHROPIC_BASE_URL riêng, để mặc định khóa sẽ bị gửi tới đó.
DIA_CHI_API = "https://api.anthropic.com"
BIEN_KHOA = "KY_MON_KHOA_API"
TEP_KHOA = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "ky-mon-don-giap" / "khoa-anthropic.txt"

MODEL = "claude-opus-5-5"
EFFORT = "medium"  # bài học EA-SMC: effort high đốt hết token vào thinking
EFFORT_THEO_VIEC = {"dich": "low"}  # đo 04/11: dịch ở low rẻ hơn ~37%, bản dịch tương đương medium
MAX_TOKENS = 64000
BANG_GIA = {"claude-opus-5-5": (4.0, 20.0)}  # USD / triệu token, skill claude-api 2026-10-06; lô giảm 50%
GIAM_LO = 0.5
BYTE_MOI_TOKEN = 1.6  # ước lượng thô cho chữ Hán + tiếng Việt
TOKEN_ANH = 1800
RA_DU_KIEN = {"soat-anh": 2500, "trich": 6000, "dich": 9000, "gom": 30000}  # token ra thực tế dự kiến mỗi việc (gồm thinking)
CO_LO = 50
VIEC = ["soat-anh", "trich", "dich", "gom"]
# gom (04/11/2026): anh Dũng duyệt dùng API gom nháp theo chủ đề, khoảng 3–5 USD.
# Trần tổng anh Dũng duyệt 03/11/2026: 70 USD; chia soat-anh 25, trich 17, dich 28.
TRANG_MOI_CUM = 10

LY_DO = {"khoa": "chua_co_khoa_hoac_khoa_loi", "tien": "het_tin_dung", "tran": "cham_tran_chi_tieu", "bo": "con_viec_bi_bo_qua"}

CHU_DE_L0_L2 = [
    "L0 lịch pháp, tiết khí, giờ, tứ trụ, ranh giới ngày",
    "L1 âm/dương độn", "L1 bảng số cục theo tiết khí", "L1 nguyên, phù đầu",
    "L1 Trí Nhuận (siêu thần, tiếp khí, đặt nhuận)", "L1 Tháo Bổ", "L1 Mao Sơn", "L1 phép định cục khác",
    "L1 tuần thủ, Lục Giáp ẩn", "L1 Trực Phù, Trực Sử",
    "L1 khởi cục Niên gia / Nguyệt gia / Nhật gia",
    "L2 địa bàn (Tam Kỳ Lục Nghi)", "L2 thiên bàn (cửu tinh + can)", "L2 nhân bàn (bát môn)",
    "L2 thần bàn (bát thần / cửu thần)", "L2 ký cung, Trung 5", "L2 phi bàn (bố trí bay qua Lạc Thư)",
    "L2 yếu tố bàn riêng (ám can, biến can, ...)",
]

HE_THONG_TRICH = f"""Bạn trích quy tắc lập bàn Kỳ Môn Độn Giáp từ văn bản sách chữ Hán (bản OCR, có thể sai chữ).
Chỉ lấy tầng L0–L2 theo khung dự án, gồm các chủ đề:
{chr(10).join('- ' + c for c in CHU_DE_L0_L2)}
Bỏ qua L3 trở lên (tuần không, dịch mã, vượng suy, cách cục, dụng thần, luận đoán, khắc ứng, phù chú).

Quy tắc ghi:
1. Mỗi quy tắc một mục, viết lại bằng lời tiếng Việt rõ ràng, đủ để lập trình được (thứ tự, chiều thuận/nghịch, điều kiện, ngoại lệ). Không dịch nguyên văn dài.
2. Ghi đúng trang: trang_pdf lấy từ dấu <!-- ... trang-pdf N ... -->; trang_in lấy từ "trang-in" (nếu "?" thì ghi "?"). Quy tắc trải nhiều trang thì ghi trang bắt đầu và ghi phần còn lại vào ghi_chu. Sách điện tử (dấu <!-- MA | §N | quyển | mục -->) không có trang: trang_pdf = số đoạn N, trang_in = "quyển · mục".
3. khoa_tra: một cụm chữ Hán ngắn (tối đa 12 chữ) chép đúng từ văn bản để tìm lại chỗ đó; không chép câu dài.
4. Ví dụ lập bàn có số liệu cụ thể (ngày giờ, tiết, cục, vị trí sao/môn) thì ghi thành mục chủ đề "ví dụ kiểm thử" với đủ số liệu.
5. Thấy sách nói khác cách phổ biến, hoặc hai chỗ trong sách mâu thuẫn, ghi rõ trong ghi_chu.
6. Ngờ chữ OCR sai làm đổi nghĩa (ví dụ 已/己, 王/壬, 千/干, 良/艮, 戍/戌) thì nêu trong ghi_chu và đặt do_tin "thap".
7. phai: "Dương Bàn" (chuyển/xoay bàn), "Phi Bàn", "Minh Pháp", "Âm Bàn" hoặc "Chung" nếu dùng cho mọi phái; theo đúng điều văn bản nói, không đoán.
8. Không có quy tắc L0–L2 thì trả mảng rỗng và tóm tắt một câu nội dung cụm trang trong tom_tat.
Chỉ dùng nội dung được gửi kèm, không thêm kiến thức ngoài."""

LUOC_DO_TRICH = {
    "type": "object",
    "properties": {
        "tom_tat": {"type": "string"},
        "quy_tac": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "chu_de": {"type": "string"},
                    "phai": {"type": "string", "enum": ["Dương Bàn", "Phi Bàn", "Minh Pháp", "Âm Bàn", "Chung"]},
                    "noi_dung": {"type": "string"},
                    "trang_pdf": {"type": "integer"},
                    "trang_in": {"type": "string"},
                    "khoa_tra": {"type": "string"},
                    "do_tin": {"type": "string", "enum": ["cao", "trung", "thap"]},
                    "ghi_chu": {"type": "string"},
                },
                "required": ["chu_de", "phai", "noi_dung", "trang_pdf", "trang_in", "khoa_tra", "do_tin", "ghi_chu"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["tom_tat", "quy_tac"],
    "additionalProperties": False,
}

HE_THONG_SOAT = """Bạn soát chữ một trang sách chữ Hán về Kỳ Môn Độn Giáp. Có ảnh trang và bản OCR máy (có thể sai, sót, sai thứ tự).
Chép lại toàn bộ chữ trên trang đúng như ảnh, giữ chữ giản thể/phồn thể như in. Bảng thì chép thành bảng Markdown, giữ đúng hàng cột.
Sơ đồ cửu cung thì chép thành lưới 3×3 Markdown theo đúng vị trí trên ảnh (hàng trên là hướng ghi ở trên ảnh) và ghi hướng nếu ảnh có.
Sách in chữ dọc: chép theo thứ tự đọc (cột từ phải sang trái, mỗi cột từ trên xuống); chú thích chữ nhỏ hai dòng thì chép trong （ ） ngay sau chữ được chú; dấu khuyên đỏ chấm câu thì ngắt câu bằng 。 hoặc ，.
Chữ không đọc được ghi [?]. Không thêm giải thích ngoài trang. Ghi số trang in thấy trên trang (không có thì "?")."""

NHAP = GOC / "quy-tac" / "_nhap-api" / "quy_tac_nhap.jsonl"
BANG = GOC / "quy-tac" / "quy_tac_L0_L2.csv"
# Nhóm gom: mã nhóm -> (tầng, tên chủ đề). Mỗi nhóm là một việc API.
NHOM_GOM = {
    "L0-LP": ("L0", "L0 lịch pháp, tiết khí, giờ, tứ trụ, ranh giới ngày"),
    "L1-AD": ("L1", "L1 âm/dương độn"),
    "L1-SC": ("L1", "L1 bảng số cục theo tiết khí"),
    "L1-DC": ("L1", "L1 phép định cục: nguyên, phù đầu, Trí Nhuận, Tháo Bổ, Mao Sơn, phép khác"),
    "L1-TT": ("L1", "L1 tuần thủ, Lục Giáp ẩn"),
    "L1-TP": ("L1", "L1 Trực Phù, Trực Sử"),
    "L1-KC": ("L1", "L1 khởi cục Niên gia / Nguyệt gia / Nhật gia"),
    "L2-DB": ("L2", "L2 địa bàn (Tam Kỳ Lục Nghi)"),
    "L2-TB": ("L2", "L2 thiên bàn (cửu tinh + can)"),
    "L2-NB": ("L2", "L2 nhân bàn (bát môn)"),
    "L2-TH": ("L2", "L2 thần bàn (bát thần / cửu thần)"),
    "L2-KG": ("L2", "L2 ký cung, Trung 5"),
    "L2-PB": ("L2", "L2 phi bàn (bố trí bay qua Lạc Thư)"),
    "L2-YT": ("L2", "L2 yếu tố bàn riêng (ám can, biến can, ...)"),
}


def nhom_cua(chu_de):
    """Chuẩn tên chủ đề của nháp (API đôi khi đặt tên lạ) về mã nhóm; ví dụ kiểm thử -> None."""
    c = chu_de
    if "ví dụ" in c:
        return None
    for tu, ma in [("Niên gia", "L1-KC"), ("Nguyệt gia", "L1-KC"), ("Nhật gia", "L1-KC"), ("theo Thế", "L1-KC"),
                   ("Khí ↔ quái", "L1-SC"), ("số cục", "L1-SC"), ("Bảng số cục", "L1-SC"),
                   ("Tháo Bổ", "L1-DC"), ("Mao Sơn", "L1-DC"), ("Trí Nhuận", "L1-DC"), ("định cục", "L1-DC"),
                   ("nguyên, phù đầu", "L1-DC"), ("Nguyên / phù đầu", "L1-DC"), ("đổi cục", "L1-DC"),
                   ("ranh giới", "L0-LP"), ("L0", "L0-LP"), ("âm/dương độn", "L1-AD"), ("Âm/dương độn", "L1-AD"),
                   ("tuần thủ", "L1-TT"), ("Tuần thủ", "L1-TT"), ("Trực Phù", "L1-TP"), ("Nguyên Đán", "L1-TP"),
                   ("ký cung", "L2-KG"), ("Ký cung", "L2-KG"), ("phi bàn", "L2-PB"), ("yếu tố bàn riêng", "L2-YT"),
                   ("địa bàn", "L2-DB"), ("Địa bàn", "L2-DB"), ("Cấu trúc bàn", "L2-DB"), ("thiên bàn", "L2-TB"),
                   ("Thiên bàn", "L2-TB"), ("nhân bàn", "L2-NB"), ("Nhân bàn", "L2-NB"), ("thần bàn", "L2-TH"),
                   ("Thần bàn", "L2-TH")]:
        if tu in c:
            return ma
    raise ValueError(f"chủ đề lạ: {chu_de}")


def doc_nhap_co_id():
    """Nháp API có mã N0001… theo thứ tự dòng (ổn định), cộng các dòng đã có trong bảng chính (mã E:…)."""
    import csv

    ds = [{"id": f"N{i:04d}", **d} for i, d in enumerate(doc_jsonl(NHAP), start=1)]
    if BANG.exists():
        with BANG.open(encoding="utf-8") as f:
            for d in csv.DictReader(f):
                if d["ma"].startswith(("L0-", "L1-", "L2-")) and d.get("nhap_goc", "") in ("", "phiên tự đọc"):
                    ds.append({"id": "E:" + d["ma"], "sach": d["sach"], "chu_de": d["chu_de"], "phai": d["phai"],
                               "noi_dung": d["noi_dung"], "trang_pdf": d["vi_tri"], "trang_in": d["vi_tri"],
                               "khoa_tra": d["khoa_tra"], "do_tin": "cao", "ghi_chu": d["ghi_chu"], "kiem_khoa": True})
    return ds


def viec_gom():
    theo_nhom = {}
    for d in doc_nhap_co_id():
        n = nhom_cua(d["chu_de"])
        if n:
            theo_nhom.setdefault(n, []).append(d)
    ra = []
    for n, ds in theo_nhom.items():
        dong = [f"[{d['id']}] sách={d['sach']} · phái={d['phai']} · trang_pdf/§={d['trang_pdf']} · trang_in={d['trang_in']}"
                f" · độ tin={d['do_tin']} · khóa khớp máy={d['kiem_khoa']} · chủ đề nháp={d['chu_de']}\n"
                f"  Nội dung: {d['noi_dung']}\n  Ghi chú: {d['ghi_chu'] or '-'}" for d in ds]
        ra.append({"id": n, "nhom": n, "ids": [d["id"] for d in ds], "van_ban": "\n\n".join(dong)})
    return ra


HE_THONG_GOM = """Bạn hợp nhất các quy tắc nháp lập bàn Kỳ Môn Độn Giáp (đã trích từ nhiều sách) thành bảng quy tắc chính của một chủ đề.

Sách và vai trò (bản 1 của dự án):
- TKCM Thần Kỳ Chi Môn (Trương Chí Xuân): sách CHỦ ĐẠO Dương Bàn (Chuyển Bàn).
- CQ Kỳ Môn Chỉ Quy (Chu Hạo Văn, 1893; kèm lời của người hiệu chú): sách CHỦ ĐẠO Phi Bàn.
- MP-LD Kỳ Môn Minh Pháp 《奇門遁甲鳴法》 (Phi Phục Sơn Nhân 飞伏山人 theo trang 1 bản MP-LD; MP-TXL gọi Long Phục Sơn Nhân 龙伏山人; 1871), bản in: sách CHỦ ĐẠO Minh Pháp.
- Tham khảo: KNCM Khai Ngộ Chi Môn (Trương Chí Xuân); DGDN Độn Giáp Diễn Nghĩa (Trình Đạo Sinh, đời Minh); BTDT Bí Tịch Đại Toàn; MP-CB Minh Pháp bản chép tay (chỉ đối chiếu); MP-TXL bài giảng Minh Pháp 2024 (陈春林); DT-T, DT-H, BTDT-TG sách/bài giảng khác.

Biến thể đã có tên trong khung dự án:
V1 Thiên Cầm trong Chuyển Bàn ký cung nào ((a) luôn Khôn 2; (b) dương Cấn 8, âm Khôn 2; (c) ký tứ duy theo mùa) · V2 Bát Thần Chuyển Bàn (Bạch Hổ/Huyền Vũ hiện đại hay Câu Trần/Chu Tước cổ) · V3 Phi Bàn khi can giờ rơi Trung 5 · V4 thứ tự rải Bát Môn trong Phi Bàn · V5 ranh giới ngày (23:00 hay 00:00) · V6 giờ dùng lập bàn (đồng hồ / địa phương trung bình / chân thái dương) · V7 âm lịch · V8 Âm Bàn dư 0 · V9 ngưỡng và nơi đặt nhuận của Trí Nhuận.

Cách làm:
1. Gom các nháp cùng nói một quy tắc thành MỘT dòng. Viết lại noi_dung tiếng Việt đầy đủ, lập trình được (thứ tự, chiều thuận/nghịch, điều kiện, ngoại lệ), theo đúng sách làm nguồn chính. Chỉ dùng nội dung các nháp, không thêm kiến thức ngoài.
2. nguon_chinh: một id nháp. Ưu tiên: sách chủ đạo của phái của dòng đó; với dòng "Chung" ưu tiên TKCM, rồi CQ, rồi MP-LD; trong cùng sách chọn nháp có khóa khớp máy = True và độ tin cao. Các nháp khác nói cùng điều (kể cả trùng lặp) đưa vào nguon_phu.
3. phai: "Chung" chỉ khi quy tắc dùng cho mọi phái và các sách không khác nhau; quy tắc riêng của cơ chế (vd. 9 thần, Trung 5 không môn của Phi Bàn; xoay vòng 8 cung của Chuyển Bàn) ghi đúng phái.
4. Khi các sách nói KHÁC nhau về cùng một điểm trong cùng phái hoặc cùng quy tắc chung: tách mỗi cách thành một dòng riêng, cùng chu_de_nho, cùng mã biến thể; gia_tri_bien_the đặt nhãn ngắn (a), (b)… kèm mô tả; dòng theo sách chủ đạo là giá trị mặc định, ghi "(mặc định theo <sách>)". Dùng mã V1–V9 nếu khớp; nếu không khớp mã nào thì dùng mã tạm "MOI-1", "MOI-2"… và mô tả trong bien_the_moi. Khác nhau giữa Chuyển Bàn và Phi Bàn do khác cơ chế thì KHÔNG phải biến thể: ghi dòng riêng theo phái.
5. Mâu thuẫn trong cùng một sách, ngờ OCR sai đổi nghĩa, nguồn chính có độ tin thấp hoặc khóa khớp máy = False/"khop-o": đặt can_soat = true và nói rõ lý do trong ghi_chu.
6. loai: chỉ dùng cho nháp không phải quy tắc lập bàn L0–L2 (lời bàn, quan điểm không có quy tắc, luận đoán L3+). Quan điểm chọn phép của tác giả (vd. chủ trương Tháo Bổ) là thông tin quan trọng: giữ thành dòng, không loại.
7. MỖI id đầu vào phải xuất hiện đúng một lần: hoặc là nguon_chinh, hoặc trong nguon_phu, hoặc trong loai.
8. danh_gia_sach: với mỗi sách có nháp trong chủ đề, đánh giá sách trình bày chủ đề này cho phái nào ở mức "đầy đủ" (đủ để lập trình), "một phần" hoặc "chỉ nhắc", kèm nhận xét ngắn và id nháp làm chứng cứ.
9. Sắp các dòng theo thứ tự logic của thuật toán lập bàn."""

LUOC_DO_GOM = {
    "type": "object",
    "properties": {
        "quy_tac": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "chu_de_nho": {"type": "string"},
                "phai": {"type": "string", "enum": ["Chung", "Dương Bàn", "Phi Bàn", "Minh Pháp"]},
                "noi_dung": {"type": "string"},
                "nguon_chinh": {"type": "string"},
                "nguon_phu": {"type": "array", "items": {"type": "string"}},
                "bien_the": {"type": "string"},
                "gia_tri_bien_the": {"type": "string"},
                "ghi_chu": {"type": "string"},
                "can_soat": {"type": "boolean"},
            },
            "required": ["chu_de_nho", "phai", "noi_dung", "nguon_chinh", "nguon_phu", "bien_the", "gia_tri_bien_the", "ghi_chu", "can_soat"],
            "additionalProperties": False}},
        "bien_the_moi": {"type": "array", "items": {
            "type": "object",
            "properties": {"ma_tam": {"type": "string"}, "ten": {"type": "string"}, "mo_ta": {"type": "string"}, "gia_tri": {"type": "string"}},
            "required": ["ma_tam", "ten", "mo_ta", "gia_tri"], "additionalProperties": False}},
        "loai": {"type": "array", "items": {
            "type": "object", "properties": {"id": {"type": "string"}, "ly_do": {"type": "string"}},
            "required": ["id", "ly_do"], "additionalProperties": False}},
        "danh_gia_sach": {"type": "array", "items": {
            "type": "object",
            "properties": {"sach": {"type": "string"}, "phai": {"type": "string"},
                           "muc_do": {"type": "string", "enum": ["đầy đủ", "một phần", "chỉ nhắc"]},
                           "nhan_xet": {"type": "string"}, "id_chung_cu": {"type": "array", "items": {"type": "string"}}},
            "required": ["sach", "phai", "muc_do", "nhan_xet", "id_chung_cu"], "additionalProperties": False}},
    },
    "required": ["quy_tac", "bien_the_moi", "loai", "danh_gia_sach"],
    "additionalProperties": False,
}

SACH_DICH = ["TKCM", "CQ", "MP-LD", "MP-TXL", "KNCM", "XY-T", "XY-H", "TQ"]  # anh Dũng chọn 03/11/2026: 3 sách chủ đạo + bài giảng; thêm KNCM 06/11/2026 (đã được phép, 6,88 USD); thêm Xu Yếu (trần thêm 12 USD) và TQ (dịch trong phiên, không API) 16/11/2026
TRANG_MOI_CUM_DICH = 4
# DX2 (anh Dũng duyệt 08/11/2026): mỗi cụm dịch kèm 1 trang đệm = trang đầu cụm sau, chỉ để đọc nốt câu
# vắt trang, không dịch. Cụm cũ không đệm làm mất nửa câu ở chỗ cắt (rà soát 08/11/2026, P2).
TRANG_DEM_DICH = 1
DAU_TRANG_DEM = "<!-- TRANG ĐỆM: chỉ để đọc nốt câu vắt từ trang trước, KHÔNG dịch trang này -->"

HE_THONG_DICH = """Bạn dịch sách Kỳ Môn Độn Giáp từ chữ Hán sang tiếng Việt, đầy đủ từng câu, không tóm lược, không bỏ đoạn.
- Thuật ngữ dùng âm Hán-Việt quen dùng (Trực Phù, Trực Sử, Tam Kỳ Lục Nghi, siêu thần tiếp khí, Tháo Bổ, ký cung, Cửu Tinh, Bát Môn, Bát Thần...); lần đầu gặp trong một trang thì ghi kèm chữ Hán trong ngoặc.
- Can chi, tiết khí, tên cung, tên sao, tên môn viết Hán-Việt (Giáp Tý, Đông chí, Khảm 1, Thiên Bồng, Hưu môn).
- Thơ, ca quyết: dịch nghĩa sát từng câu, giữ ngắt dòng; số cục, số cung giữ nguyên chữ số.
- Bảng giữ dạng bảng Markdown, dịch tiêu đề và ô chữ; sơ đồ cửu cung giữ lưới 3×3.
- Văn bản là bản OCR, có thể sai chữ: dịch theo nghĩa hợp lý nhất và ghi chỗ ngờ vào ghi_chu (vd. "已 có lẽ là 己").
- Dịch theo từng trang trong dấu <!-- ... trang-pdf N | trang-in M ... -->, mỗi trang một mục, giữ đúng thứ tự. Câu vắt sang trang sau thì dịch trọn ở trang chứa phần đầu câu.
- Phần sau dấu <!-- TRANG ĐỆM ... --> là trang đầu của cụm sau: chỉ đọc để dịch trọn câu vắt từ trang cuối cụm này, không dịch trang đệm, không đưa nó vào danh sách trang.
- Bỏ qua dòng số trang, đầu trang, chân trang lặp lại. Trang trắng thì ban_dich để rỗng."""

LUOC_DO_DICH = {
    "type": "object",
    "properties": {
        "trang": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "trang_pdf": {"type": "integer"},
                    "trang_in": {"type": "string"},
                    "ban_dich": {"type": "string"},
                    "ghi_chu": {"type": "string"},
                },
                "required": ["trang_pdf", "trang_in", "ban_dich", "ghi_chu"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["trang"],
    "additionalProperties": False,
}

LUOC_DO_SOAT = {
    "type": "object",
    "properties": {
        "trang_in": {"type": "string"},
        "chu": {"type": "string"},
        "co_bang_so_do": {"type": "boolean"},
        "ghi_chu": {"type": "string"},
    },
    "required": ["trang_in", "chu", "co_bang_so_do", "ghi_chu"],
    "additionalProperties": False,
}


# --- Tạo việc ----------------------------------------------------------------

def doc_jsonl(p):
    p = Path(p)
    return [json.loads(d) for d in p.read_text(encoding="utf-8").splitlines() if d.strip()] if p.exists() else []


# Sách soát ảnh cả cuốn: MP-CB chép tay; Xu Yếu in chữ dọc, OCR xếp theo hàng ngang nên đảo thứ tự câu
# (anh Dũng duyệt 16/11/2026: đọc ảnh cả 179 trang).
SOAT_CA_SACH = {"MP-CB": "chep-tay", "XY-T": "chu-doc", "XY-H": "chu-doc"}


def viec_soat_anh():
    """Trang bảng/sơ đồ, trang OCR kém, trang trống, và toàn bộ bản chép tay MP-CB."""
    ra = []
    for ma, ten in SACH.items():
        if ten.endswith(".docx"):
            continue
        for r in doc_jsonl(VB / ma / f"{ma}.sua.jsonl"):
            if r["nguon"] != "ocr":
                continue
            if ma in SOAT_CA_SACH or r["co"]:
                ra.append({"id": f"{ma}_p{r['trang_pdf']:04d}", "ma": ma, "trang_pdf": r["trang_pdf"],
                           "trang_in": r["trang_in"], "ocr": r["chu_sua"], "ly_do": r["co"] or [SOAT_CA_SACH[ma]]})
    return ra


def viec_trich(sach=None, so_trang=TRANG_MOI_CUM, trang_dem=0):
    """Mỗi sách cắt thành cụm so_trang trang (docx: cụm khoảng 8000 chữ), đọc hết, không lọc trước.

    trang_dem > 0: nối thêm trang_dem khối đầu của cụm sau vào cuối cụm, sau dấu DAU_TRANG_DEM (chỉ làm
    ngữ cảnh cho câu vắt). Trường "trang" của việc ghi các tr.pdf/§ thuộc riêng cụm, để ghep() bỏ trang đệm."""
    ra = []
    for ma, ten in SACH.items():
        md = VB / ma / f"{ma}.md"
        if not md.exists() or (sach and ma not in sach):
            continue
        khoi = re.split(r"\n(?=<!-- )", md.read_text(encoding="utf-8"))
        dau, khoi = khoi[0], khoi[1:]
        cum, kich, nhom = [], 0, []
        gioi_han = so_trang if not ten.endswith(".docx") else None
        for k in khoi:
            cum.append(k)
            kich += len(k)
            if (gioi_han and len(cum) >= gioi_han) or (not gioi_han and kich >= 8000):
                nhom.append(cum)
                cum, kich = [], 0
        if cum:
            nhom.append(cum)
        for i, c in enumerate(nhom):
            dem = nhom[i + 1][:trang_dem] if trang_dem and i + 1 < len(nhom) else []
            ra.append(_cum(ma, c, dem))
    return ra


def _so_khoi(k):
    so = re.search(r"trang-pdf (\d+)|§(\d+)", k)
    return int(so.group(1) or so.group(2))


def _cum(ma, cum, dem=()):
    v = {"id": f"{ma}_c{_so_khoi(cum[0]):04d}", "ma": ma, "van_ban": "\n".join(cum)}
    if dem:
        v["van_ban"] += "\n" + DAU_TRANG_DEM + "\n" + "\n".join(dem)
        v["trang"] = [_so_khoi(k) for k in cum]
    return v


def tao_viec(ten, sach=None):
    """Chỉ thêm việc mới (theo id); việc đã có giữ nguyên để không mất tiến độ."""
    thu = KQ / ten
    thu.mkdir(parents=True, exist_ok=True)
    tep = thu / "viec.jsonl"
    cu = {v["id"] for v in doc_jsonl(tep)}
    if ten == "soat-anh":
        ds = [v for v in viec_soat_anh() if not sach or v["ma"] in sach]
    elif ten == "gom":
        ds = viec_gom()
    elif ten == "dich":
        # --sach ghi rõ thì dịch đúng các sách đó (vd. sách được chọn làm chủ đạo sau khi đánh giá lại)
        ds = viec_trich(sach or SACH_DICH, TRANG_MOI_CUM_DICH, TRANG_DEM_DICH)
    else:
        ds = viec_trich(sach)
    moi = [v for v in ds if v["id"] not in cu]
    with tep.open("a", encoding="utf-8") as f:
        for v in moi:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    print(f"{ten}: thêm {len(moi)} việc (tổng {len(cu) + len(moi)}) -> {tep}")
    return moi


# --- Tham số gửi --------------------------------------------------------------

def anh_trang(ma, so):
    import fitz

    d = fitz.open(GOC / "sach-goc" / SACH[ma])
    return base64.standard_b64encode(d[so - 1].get_pixmap(dpi=150).tobytes("jpeg", jpg_quality=85)).decode()


def tham_so(ten, v):
    chung = {"model": MODEL, "max_tokens": MAX_TOKENS, "thinking": {"type": "adaptive"}}
    if ten == "soat-anh":
        return {**chung, "system": HE_THONG_SOAT,
                "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": LUOC_DO_SOAT}},
                "messages": [{"role": "user", "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": anh_trang(v["ma"], v["trang_pdf"])}},
                    {"type": "text", "text": f"Sách {v['ma']}, trang PDF {v['trang_pdf']}. Bản OCR máy:\n<ocr>\n{v['ocr']}\n</ocr>"},
                ]}]}
    if ten == "dich":
        return {**chung, "system": HE_THONG_DICH,
                "output_config": {"effort": EFFORT_THEO_VIEC.get("dich", EFFORT), "format": {"type": "json_schema", "schema": LUOC_DO_DICH}},
                "messages": [{"role": "user", "content": f"Sách {v['ma']} ({SACH[v['ma']]}). Dịch toàn bộ các trang sau:\n<van-ban>\n{v['van_ban']}\n</van-ban>"}]}
    if ten == "gom":
        return {**chung, "system": HE_THONG_GOM,
                "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": LUOC_DO_GOM}},
                "messages": [{"role": "user", "content": f"Chủ đề: {NHOM_GOM[v['nhom']][1]}. {len(v['ids'])} nháp:\n<nhap>\n{v['van_ban']}\n</nhap>"}]}
    return {**chung, "system": HE_THONG_TRICH,
            "output_config": {"effort": EFFORT, "format": {"type": "json_schema", "schema": LUOC_DO_TRICH}},
            "messages": [{"role": "user", "content": f"Sách {v['ma']} ({SACH[v['ma']]}). Cụm trang:\n<van-ban>\n{v['van_ban']}\n</van-ban>"}]}


def kiem(ten, du_lieu, v):
    if ten == "soat-anh":
        if not isinstance(du_lieu.get("chu"), str):
            raise ValueError("thiếu chu")
        return du_lieu
    if ten == "gom":
        # Sai id thì bỏ (phải gửi lại); thiếu/trùng id thì giữ kết quả, ghi lại để phiên chính xử lý.
        vao = set(v["ids"])
        dung = [q["nguon_chinh"] for q in du_lieu["quy_tac"]] + [i for q in du_lieu["quy_tac"] for i in q["nguon_phu"]] + [x["id"] for x in du_lieu["loai"]]
        la = set(dung) - vao
        if la:
            raise ValueError(f"id không có trong đầu vào: {sorted(la)[:5]}")
        du_lieu["_thieu"] = sorted(vao - set(dung))
        du_lieu["_trung"] = sorted({i for i in dung if dung.count(i) > 1})
        return du_lieu
    trang_co = {int(x) for x in re.findall(r"trang-pdf (\d+)", v["van_ban"])} | {int(x) for x in re.findall(r"§(\d+)", v["van_ban"])}
    if ten == "dich":
        co = {t["trang_pdf"] for t in du_lieu["trang"]}
        # Trang đệm không bắt buộc (lời dặn bảo AI không dịch nó; ghep() bỏ nếu AI lỡ dịch). Sửa 16/11/2026: trước đây
        # đòi cả trang đệm nên 43/45 cụm Xu Yếu bị bỏ dù dịch đúng.
        can = set(v["trang"]) if v.get("trang") else {int(x) for x in re.findall(r"trang-pdf (\d+)", v["van_ban"])}
        thieu = can - co
        if thieu or co - trang_co:
            raise ValueError(f"thiếu trang {sorted(thieu)} hoặc thừa {sorted(co - trang_co)}")
        return du_lieu
    for q in du_lieu["quy_tac"]:
        if q["trang_pdf"] not in trang_co:
            raise ValueError(f"trang_pdf {q['trang_pdf']} không nằm trong cụm")
        if len(q["khoa_tra"]) > 20:  # giữ quy tắc, chỉ đánh dấu (bỏ cả cụm thì mất tiền mà không có gì)
            q["ghi_chu"] = (q["ghi_chu"] + " | khóa tra dài, cần soát").strip(" |")
    return du_lieu


def uoc_tinh(ten, ds):
    vao_gia, ra_gia = BANG_GIA[MODEL]
    he = len({"soat-anh": HE_THONG_SOAT, "dich": HE_THONG_DICH, "gom": HE_THONG_GOM}.get(ten, HE_THONG_TRICH).encode()) / BYTE_MOI_TOKEN
    vao = sum(he + len((v.get("ocr") or v.get("van_ban")).encode()) / BYTE_MOI_TOKEN + (TOKEN_ANH if ten == "soat-anh" else 0) for v in ds)
    du_kien = (vao * vao_gia + RA_DU_KIEN[ten] * len(ds) * ra_gia) / 1e6 * GIAM_LO
    tran = (vao * vao_gia + MAX_TOKENS * len(ds) * ra_gia) / 1e6 * GIAM_LO
    return int(vao), round(du_kien, 2), round(tran, 2)


# --- Chạy API -----------------------------------------------------------------

def doc_khoa():
    """Cố ý không dùng ANTHROPIC_API_KEY: biến đó làm Claude Code chuyển sang tính tiền theo API."""
    k = os.environ.get(BIEN_KHOA, "").strip()
    if not k and TEP_KHOA.exists():
        k = TEP_KHOA.read_text(encoding="utf-8-sig").strip()
    return k or None


def may_khach():
    import anthropic

    k = doc_khoa()
    return anthropic.Anthropic(api_key=k, base_url=DIA_CHI_API) if k else None


def la_loi_tien(x):
    s = str(x).lower()
    return "credit balance" in s or "billing_error" in s


def tinh_tien(u):
    vao_gia, ra_gia = BANG_GIA[MODEL]
    doc = getattr(u, "cache_read_input_tokens", 0) or 0
    ghi = getattr(u, "cache_creation_input_tokens", 0) or 0
    return (u.input_tokens * vao_gia + doc * vao_gia * 0.1 + ghi * vao_gia * 1.25 + u.output_tokens * ra_gia) / 1e6 * GIAM_LO


def chi_tieu(thu):
    return sum(x.get("usd", 0.0) for x in doc_jsonl(thu / "xong.jsonl") + doc_jsonl(thu / "bo-qua.jsonl"))


def ghi(p, r):
    with Path(p).open("a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")


def chay(ten, tran):
    import anthropic
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request

    thu = KQ / ten
    ds = {v["id"]: v for v in doc_jsonl(thu / "viec.jsonl")}
    mk = may_khach()
    if not mk:
        return LY_DO["khoa"]
    dang = thu / "dang-chay.json"
    bo_lan_nay = set()
    while True:
        if dang.exists():
            ly = thu_lo(ten, mk, json.loads(dang.read_text(encoding="utf-8"))["id"], ds, thu, bo_lan_nay)
            dang.replace(thu / f"da-xu-ly_{int(time.time())}.json")
            if ly:
                return ly
        xong = {x["id"] for x in doc_jsonl(thu / "xong.jsonl")}
        con = [v for i, v in ds.items() if i not in xong and i not in bo_lan_nay]
        if not con:
            return LY_DO["bo"] if bo_lan_nay else None
        if chi_tieu(thu) >= tran:
            return LY_DO["tran"]
        yc = [Request(custom_id=v["id"], params=MessageCreateParamsNonStreaming(**tham_so(ten, v))) for v in con[:CO_LO]]
        try:
            lo = mk.messages.batches.create(requests=yc)
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError):
            return LY_DO["khoa"]
        except anthropic.APIStatusError as loi:
            if la_loi_tien(loi):
                return LY_DO["tien"]
            raise
        dang.write_text(json.dumps({"id": lo.id, "so": len(yc)}), encoding="utf-8")
        print(f"Đã gửi lô {lo.id}: {len(yc)} việc", flush=True)


def thu_lo(ten, mk, ma_lo, ds, thu, bo_lan_nay):
    while (lo := mk.messages.batches.retrieve(ma_lo)).processing_status != "ended":
        print(f"  lô {ma_lo}: đang chạy {lo.request_counts.processing}", flush=True)
        time.sleep(60)
    xong = {x["id"] for x in doc_jsonl(thu / "xong.jsonl")}
    het_tien = False
    for m in mk.messages.batches.results(ma_lo):
        i = m.custom_id
        if i in xong or i not in ds:
            continue
        if m.result.type == "succeeded":
            th = m.result.message
            usd = tinh_tien(th.usage)
            chu = next((b.text for b in th.content if b.type == "text"), "")
            if th.stop_reason != "end_turn" or not chu:
                ghi(thu / "bo-qua.jsonl", {"id": i, "ly_do": f"stop_reason={th.stop_reason}", "usd": usd})
                bo_lan_nay.add(i)
                continue
            try:
                kq = kiem(ten, json.loads(chu), ds[i])
            except (ValueError, KeyError, TypeError) as loi:
                ghi(thu / "bo-qua.jsonl", {"id": i, "ly_do": f"ket_qua_sai: {loi}", "usd": usd})
                bo_lan_nay.add(i)
                continue
            ghi(thu / "xong.jsonl", {"id": i, "nguon": "api", "model": MODEL, "usd": round(usd, 4), "ket_qua": kq})
        elif m.result.type == "errored" and la_loi_tien(m.result.error):
            het_tien = True
        else:
            ghi(thu / "bo-qua.jsonl", {"id": i, "ly_do": m.result.type, "usd": 0.0})
            bo_lan_nay.add(i)
    print(f"  lô {ma_lo} xong; đã chi tổng {chi_tieu(thu):.2f} USD", flush=True)
    return LY_DO["tien"] if het_tien else None


# --- Ghép kết quả ------------------------------------------------------------

def ghep(ten, sach=None):
    """sach: chỉ ghi lại các sách này. Bắt buộc dùng khi ghép dịch cho sách mới: các .dich.md cũ đã chèn câu dịch bù
    (dich_bu_cau_vat_cum.py chen), ghép lại cả bộ sẽ xóa mất (16/11/2026: mất 412 dòng, đã khôi phục từ git)."""
    thu = KQ / ten
    xong = doc_jsonl(thu / "xong.jsonl")
    if ten == "soat-anh":
        theo_sach = {}
        for x in xong:
            ma, so = x["id"].rsplit("_p", 1)
            theo_sach.setdefault(ma, []).append({"trang_pdf": int(so), "nguon": x["nguon"], **x["ket_qua"]})
        for ma, ds in theo_sach.items():
            ds.sort(key=lambda r: r["trang_pdf"])
            (VB / ma / f"{ma}.soat.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ds), encoding="utf-8")
            print(ma, len(ds), "trang đã soát")
        return
    if ten == "dich":
        theo_sach = {}
        rieng = {v["id"]: set(v["trang"]) for v in doc_jsonl(thu / "viec.jsonl") if v.get("trang")}
        for x in xong:
            ma = x["id"].rsplit("_c", 1)[0]
            ds = x["ket_qua"]["trang"]
            if x["id"] in rieng:  # bỏ trang đệm nếu AI lỡ dịch
                ds = [t for t in ds if t["trang_pdf"] in rieng[x["id"]]]
            theo_sach.setdefault(ma, []).extend(ds)
        for ma, ds in theo_sach.items():
            if sach and ma not in sach:
                continue
            ds.sort(key=lambda t: t["trang_pdf"])
            with (VB / ma / f"{ma}.dich.md").open("w", encoding="utf-8") as f:
                f.write(f"# {ma} — bản dịch tiếng Việt (máy dịch qua API, chưa hiệu đính)\n\n")
                for t in ds:
                    f.write(f"\n<!-- {ma} | trang-pdf {t['trang_pdf']} | trang-in {t['trang_in']} -->\n{t['ban_dich'].rstrip()}\n")
                    if t["ghi_chu"]:
                        f.write(f"\n> Ghi chú dịch: {t['ghi_chu']}\n")
            print(ma, len(ds), "trang đã dịch")
        return
    if ten == "gom":
        p = GOC / "quy-tac" / "_nhap-api" / "gom.jsonl"
        p.write_text("".join(json.dumps({"nhom": x["id"], **x["ket_qua"]}, ensure_ascii=False) + "\n" for x in sorted(xong, key=lambda x: x["id"])), encoding="utf-8")
        print(f"{len(xong)} nhóm đã gom -> {p}")
        return
    ra = GOC / "quy-tac" / "_nhap-api"
    ra.mkdir(parents=True, exist_ok=True)
    dong = []
    for x in sorted(xong, key=lambda x: x["id"]):
        ma = x["id"].rsplit("_c", 1)[0]
        for q in x["ket_qua"]["quy_tac"]:
            dong.append({"sach": ma, "cum": x["id"], **q})
    (ra / "quy_tac_nhap.jsonl").write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in dong), encoding="utf-8")
    (ra / "tom_tat_cum.jsonl").write_text("".join(json.dumps({"cum": x["id"], "tom_tat": x["ket_qua"]["tom_tat"], "so_quy_tac": len(x["ket_qua"]["quy_tac"])}, ensure_ascii=False) + "\n" for x in xong), encoding="utf-8")
    print(f"{len(dong)} quy tắc nháp từ {len(xong)} cụm -> {ra}")


def main():
    ap = argparse.ArgumentParser()
    l = ap.add_subparsers(dest="lenh", required=True)
    l.add_parser("kiem-khoa")
    for t in ("uoc-tinh", "tinh-trang"):
        l.add_parser(t).add_argument("viec", choices=VIEC)
    g = l.add_parser("ghep")
    g.add_argument("viec", choices=VIEC)
    g.add_argument("--sach", nargs="*", help="chỉ ghi lại các sách này (bắt buộc với dich khi đã có câu dịch bù)")
    tv = l.add_parser("tao-viec")
    tv.add_argument("viec", choices=VIEC)
    tv.add_argument("--sach", nargs="*")
    c = l.add_parser("chay")
    c.add_argument("viec", choices=VIEC)
    c.add_argument("--tran", type=float, required=True, help="trần chi tiêu USD cho việc này")
    a = l.add_parser("lay")
    a.add_argument("viec", choices=VIEC)
    a.add_argument("so", type=int)
    n = l.add_parser("nop")
    n.add_argument("viec", choices=VIEC)
    n.add_argument("tep")
    ns = ap.parse_args()

    if ns.lenh == "kiem-khoa":
        print("Có khóa" if doc_khoa() else f"Chưa có khóa: đặt vào {TEP_KHOA} hoặc biến {BIEN_KHOA}")
        return 0
    if ns.lenh == "tao-viec":
        tao_viec(ns.viec, ns.sach)
        return 0
    thu = KQ / ns.viec
    ds = doc_jsonl(thu / "viec.jsonl")
    if ns.lenh == "uoc-tinh":
        vao, du_kien, tran = uoc_tinh(ns.viec, ds)
        print(f"{ns.viec}: {len(ds)} việc · ~{vao:,} token vào · dự kiến ~{du_kien} USD · trần lý thuyết {tran} USD (Batch -50%)")
        return 0
    if ns.lenh == "tinh-trang":
        x = doc_jsonl(thu / "xong.jsonl")
        b = doc_jsonl(thu / "bo-qua.jsonl")
        print(f"{ns.viec}: {len(x)}/{len(ds)} xong · {len(b)} lần bỏ qua · đã chi {chi_tieu(thu):.2f} USD")
        return 0
    if ns.lenh == "ghep":
        ghep(ns.viec, ns.sach)
        return 0
    if ns.lenh == "chay":
        ly = chay(ns.viec, ns.tran)
        if ly:
            print(f"CHUYEN_CLAUDE_CODE: {ly}")
            return 10
        print("Xong hết.")
        return 0
    xong = {x["id"] for x in doc_jsonl(thu / "xong.jsonl")}
    con = [v for v in ds if v["id"] not in xong]
    if ns.lenh == "lay":
        print(json.dumps(con[: ns.so], ensure_ascii=False, indent=1))
        return 0
    if ns.lenh == "nop":
        theo_id = {v["id"]: v for v in con}
        for muc in json.loads(Path(ns.tep).read_text(encoding="utf-8")):
            i = muc.pop("id")
            if i in theo_id:
                ghi(thu / "xong.jsonl", {"id": i, "nguon": "claude-code", "model": "claude-code", "usd": 0.0, "ket_qua": kiem(ns.viec, muc, theo_id[i])})
        return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

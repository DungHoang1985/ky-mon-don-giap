# -*- coding: utf-8 -*-
"""Lời luận Phi Bàn (lượt LL-2; ke-hoach/KE_HOACH_LOI_LUAN.md mục 0, 3.2–3.4, 5): kết luận lời thường ghép lúc chạy từ nhãn
câu (`nhan_cau_bang`), không viết sẵn bằng AI, không đổi kết quả luận đoán. Bản sau kiểm toán Gemini 09/12/2026
(bao-cao/kiem-toan-ai/2026-12-09-loi-luan-ll2/XU-LY.md) và đọc thử người phổ thông (bao-cao/luot-ll2/).

Đầu ra `loi_luan` = {ket_qua (tầng 1, 1–4 câu), nghieng, nghieng_loi, tam_thoi, vi_sao (tầng 2), can_nhap_them,
canh_bao_toan_ban}. Mọi chuỗi viết sẵn tiếng Việt, không chữ Hán, không mã (A10: `kiem_loi_luan`).

Công thức (tóm tắt):
- Nghiêng về (LL-NG-01): câu áp (đã qua `uu_tien`), bỏ `trung` / `ung_ky` và mọi câu `chua_chac`; câu lợi một phía quy đổi theo
  phía ta (LL-PH-01: lợi phía kia → đảo tốt / xấu; chưa biết phía ta → không tính, xin nhập). Câu `chinh` quyết; không có thì
  dùng câu `phu` ("theo chi tiết phụ").
- Sách không kết luận (thứ tự): LL-KA-02b (câu chính thiếu đầu vào) → LL-KA-01 (câu chính hỏng chỉ vì sinh / khắc giữa hai vai
  cùng cung) → LL-KA-02c (còn câu chính máy chưa tự kiểm) → LL-KA-02d (chỉ câu chưa chắc nghĩa áp) → LL-KA-02. LL-KA-00 (câu
  chính trung tính áp) và câu chỉ nơi / lúc (`ung_ky`) đứng đầu khi không có câu chính tốt / xấu. LL-KA-03: vai ở Trung cung.
- Thế cung (LL-TC-01): tính **riêng từng vai chính** (`dung_than`), không cộng hai phe; cát cách +1, hung cách −1, vượng /
  tướng +1, hưu / tù / phế −1, Không vong −1. Chỉ lên tầng 1 khi vai là chính người hỏi ("bạn"); vai khác ở tầng 2, lời trung
  tính. Không bao giờ đổi mã `nghieng`.
"""
import re

from .co_so import HANH_CUNG, KHAC, SINH
from .l3_trang_thai import cung_khong
from .nhan_cau_bang import CHO_DIEN, CHUA_CHAC, NHAN_CAU, TEN_VAI
from .ten_viet import HAN, TEN_TRANG_THAI_VIET, viet

SACH = "Kỳ Môn Chỉ Quy"
PHUONG = {1: "Bắc (Khảm)", 2: "Tây Nam (Khôn)", 3: "Đông (Chấn)", 4: "Đông Nam (Tốn)", 6: "Tây Bắc (Càn)", 7: "Tây (Đoài)",
          8: "Đông Bắc (Cấn)", 9: "Nam (Ly)"}
GIUA = "ở chính giữa bàn (không gắn với hướng nào)"


def la_ta(ten: str) -> bool:
    """Tên lời thường là chính người hỏi: "bạn", "bạn (…)" (vd «bạn (người nghỉ trọ)», «bạn (thí sinh)»), "… (bạn)"."""
    return ten == "bạn" or ten.startswith("bạn (") or ten.endswith("(bạn)")


# Tên lời thường của chính người hỏi, lấy từ ten_vai_loi_thuong.csv (bảng cuối dòng 13 của 04-diem-can-anh-chon.md, anh Dũng chốt
# 18/12/2026: nối mọi tên «bạn (…)» đã chốt — DT-SU «bạn (người nghỉ trọ)», DB-FC, DB-MM, DB-KS… — trước đó chỉ «bạn» và
# «bạn (người đuổi theo)»)
TEN_TA = frozenset(t for t in TEN_VAI.values() if la_ta(t))
# Mẫu suy luận của dự án (loại `suy_luan`): mã → tóm tắt. Kiểm toán: bao-cao/kiem-toan-ai/2026-12-09-loi-luan-ll2.
MAU = {
    "LL-NG-01": "Nghiêng về: gộp nhãn tốt / xấu của các câu sách áp (kế hoạch mục 3.2)",
    "LL-KA-00": "Câu chính trung tính áp: nêu câu, nói sách chỉ mô tả, không kết luận tốt / xấu (LL-2)",
    "LL-KA-01": "Câu chính hỏng chỉ vì sinh khắc giữa hai vai cùng cung (kế hoạch mục 3.3)",
    "LL-KA-02": "Không điều kiện nào sách nêu trùng với bàn (kế hoạch mục 3.3)",
    "LL-KA-02b": "Còn câu chính thiếu đầu vào người dùng nhập được (kế hoạch mục 3.3)",
    "LL-KA-02c": "Còn câu chính máy chưa tự kiểm được (sách chưa định nghĩa đủ; LL-2 sau kiểm toán)",
    "LL-KA-02d": "Chỉ có câu chưa chắc nghĩa áp (LL-2 sau kiểm toán)",
    "LL-KA-03": "Vai ở Trung cung: không ứng hướng nào (Phi Bàn của engine không gửi cung)",
    "LL-KA-04": "Hai câu mô tả trái chiều cùng áp, sách không nói câu nào thắng: nói thẳng hai dấu hiệu trái nhau, chưa kết luận "
                "(C6, anh Dũng chốt 18/12/2026)",
    "LL-TC-01": "Thế cung: cộng điểm trạng thái, cách cục ở cung từng vai chính (kế hoạch mục 3.4)",
    "LL-PH-01": "Câu lợi một phía: quy đổi tốt / xấu theo phía người hỏi (kế hoạch mục 3.1, 3.2)",
    # gợi ý hướng (LL-3, kmdg/goi_y_huong.py; kế hoạch mục 4)
    "LL-HG-01": "Phép xem hướng xuất hành của CQ (mục DT-CH, tr. in 38) áp cho từng hướng thay vì chỉ cung can ngày "
                "(kế hoạch mục 4)",
    "LL-HG-02": "Sách định nơi tìm theo cung của vai (không nói chữ “phương”): lấy phương của cung đó làm phương tìm (LL-3)",
    "LL-HG-03": "Hướng xếp nên đi mà phạm Không vong, Môn bức hoặc cách xấu thì hạ xuống lẫn tốt xấu (kế hoạch mục 4)",
    "LL-HG-04": "Xếp hướng: câu của chính việc quyết trước, phép xuất hành sau, thế cung hướng chỉ để xếp trong cùng bậc "
                "(kế hoạch mục 4)",
    "LL-HG-05": "Vế “gặp cửa xấu cách xấu đến xung khắc can ngày thì đại hung” của phép xuất hành: CQ không định nghĩa cửa "
                "xấu nên chỉ xét cách xấu L4 đủ hiệu lực ở hướng khắc / xung cung can ngày (LL-3 sau kiểm toán)",
    # LL-5 (kmdg/loi_luan_duong_ban.py)
    "LL-HG-06": "Dương Bàn: phép xem hướng xuất hành là các câu chương Xuất hành của Thần Kỳ Chi Môn xét theo hướng đi "
                "(mã L5D-CX-01 tới 07), xét lại cho từng hướng và cho cả các việc phải đi tới nơi khác; hướng không câu nào "
                "ứng thì sách không nói riêng (LL-5)",
    # LL-5 (kmdg/loi_luan_minh_phap.py)
    # khuôn «trả lời, vì sao, trái chiều, nên làm» (kmdg/tra_loi.py); anh Dũng duyệt 23/12/2026
    "LL-MC-01": "Mức chắc: lời sách rõ tới đâu, không phải xác suất. Cao: mọi câu một chiều, không cảnh báo, không câu nào chờ xét; "
                "vừa: một chiều nhưng có dấu hiệu trái, cảnh báo hoặc câu chờ xét; thấp: câu chính trái nhau hoặc chỉ có câu phụ "
                "(anh Dũng duyệt 23/12/2026)",
    "LL-KN-01": "«Chưa nên … lúc này»: máy suy ra khi sách nói việc xấu hoặc không lợi, không phải chữ sách (anh Dũng duyệt "
                "23/12/2026)",
    "LL-HG-07": "Minh Pháp: phép xem hướng xuất hành là lời Kỳ Môn Xu Yếu (cùng tác giả, mã L5M-ZS-50) xét hướng đi với cung "
                "năm mệnh, xét lại cho từng hướng và cho cả các việc phải đi tới nơi khác; phần sinh khắc qua trung gian chưa "
                "lập (LL-5)",
}
TRANG_MAU = "ke-hoach/KE_HOACH_LOI_LUAN.md"
# Giải cứu → lời thường (CQ; mã và trang ở quy-tac/quy_tac_L5.csv). Mọi mã GC máy luận có thể sinh phải có ở đây (test).
GIAI_CUU = {
    "L5-GC-01": "thế dữ ở phía đó bị chế ngự, bớt hại",
    "L5-GC-02": "thế dữ ở phía đó bị chế ngự, bớt hại",
    "L5-GC-03": "thế xấu ở phía bạn không hại được bạn vì bạn là bên chủ",
    "L5-GC-05": "có cách cứu, thoát được nạn",
    "L5-GC-06": "dù bị hặc tội cũng không sao",
    "L5-GC-07": "dù có kẻ ác ý cũng không dám hại",
    "L5-GC-08": "điềm xấu của giấc mộng được giải, không thành hại",
}
# Cách xấu cả bàn → giải thích ngắn (tầng 2); tên lấy từ bảng Việt hóa
GIAI_THICH_TOAN_BAN = {"五不遇时": "can giờ khắc can ngày", "伏吟": "sao, thần và cửa nằm yên ở chỗ gốc",
                       "返吟": "sao, thần và cửa đứng ở phía đối diện chỗ gốc"}
QUAN_HE_HAI_VAI = frozenset(("sinh", "khac", "tuong_sinh", "hanh_sinh", "hanh_khac", "cung_khac", "khac_cung", "xung"))
VUONG = {"旺": 1, "相": 1, "休": -1, "囚": -1, "废": -1}
VUONG_5 = {**VUONG, "死": -1}   # LL-5: vượng suy cung theo tháng 旺相休囚死 (Dương Bàn L3D-VS-01, Minh Pháp L3M-VS-02)
HUNG_NANG = -3
# Câu phụ mức nhẹ: sách chỉ nói «có phần …» — không một mình quyết nghiêng, chỉ nêu ở phần Vì sao (anh Dũng chốt 17/12/2026,
# E-e câu 6 A; ca TKCM-041). Mã → chữ sách.
CAU_PHU_NHE = {"L5D-QT-07": "TKCM tr.pdf 251 (sao xấu: «có phần» trắc trở)"}
TOI_DA_TANG_2_THE_CUNG = 4
# SD-4 sau đọc thử (bao-cao/luot-sd4/DE_XUAT_SAU_DOC_THU.md, Thủy Còi duyệt 17/12/2026 theo quyền anh Dũng giao)
SO_Y_HOAN_CANH_CHINH = 3   # B: lớp chính chỉ giữ 2–3 dấu hiệu của vai chính; còn lại vào Chuyên sâu
MAU_TEN_SACH = re.compile(r"\s*\(tên sách: ((?:[^()]|\([^()]*\))*)\)")   # một tầng ngoặc lồng: «(tên sách: X (giải nghĩa))»
# C6 (anh Dũng chốt phương án A 18/12/2026, bao-cao/nguyen-ly-3-truc/04-diem-can-anh-chon.md): hai câu mô tả (nhãn `trung`) trái
# chiều cùng áp, sách không nói bên nào thắng → Kết quả báo hai dấu hiệu trái chiều, chưa kết luận (thay câu «Sách ghi: …»); phần
# Vì sao vẫn hiện đủ hai câu. (câu A, câu B) → lời giải thích.
CAP_TRAI_CHIEU = {
    ("DT-CT-01", "DT-CT-02"): "Sách cho hai dấu hiệu trái chiều: giấy đòi còn ở gần (báo chậm) nhưng người đi đòi đã ra ngoài "
                              "(báo gấp) — sách không nói bên nào thắng nên chưa kết luận việc bị đòi gấp hay chậm (hai câu ở "
                              "phần Vì sao)",
}
DAM = re.compile(r"\bdặm\b")


# ---------------------------------------------------------------- tiện ích chữ

def _thuong(s: str) -> str:
    """Hạ chữ đầu (nối sau dấu hai chấm)."""
    return s[:1].lower() + s[1:] if s else s


def _hoa(s: str) -> str:
    """Viết hoa chữ đầu, giữ nguyên phần sau (không dùng str.capitalize: hạ cả tên riêng)."""
    return s[:1].upper() + s[1:] if s else s


def _cham(s: str) -> str:
    s = s.rstrip()
    return s if s.endswith((".", "!", "?")) else s + "."


def _ghep_ten(ds: list) -> str:
    ds = list(dict.fromkeys(ds))
    if not ds:
        return ""
    return ds[0] if len(ds) == 1 else ", ".join(ds[:-1]) + " và " + ds[-1]


# SD-4 (lời dễ hiểu, ke-hoach/KE_HOACH_SD4_LOI_DE_HIEU.md): nói ý trước, tên sách trong ngoặc (Thủy Còi chọn A, 17/12/2026)
PHAN_CUA = "Phần của"
TEN_PHIA = {"主": "bên chủ (bên ở yên, chờ, bị tác động)", "客": "bên khách (bên chủ động tìm tới, ra tay)"}
XIN_PHIA = "cho biết bạn là bên chủ động tìm tới hay bên ở yên chờ"


def loi_vuong(noi: str, ten_tt: str, manh: bool) -> str:
    """Ý tầng 2 vượng suy theo tháng: 'X hợp thời điểm trong năm, có sức (tên sách: thế Vượng)'."""
    return f"{noi} {'hợp thời điểm trong năm, có sức' if manh else 'trái thời điểm trong năm, kém sức'} (tên sách: thế {ten_tt})"


def loi_khong(noi: str, theo: str) -> str:
    """Ý tầng 2 Không vong: theo = 'giờ' / 'giờ và ngày'."""
    return f"{noi} đang “trống”, chưa đủ sức (tên sách: Không vong theo {theo})"


def loi_cach(noi: str, ten: str, tot: bool) -> str:
    """Ý tầng 2 cách cục ở một cung / hướng: ý trước, tên cách cổ trong ngoặc."""
    return f"{noi} có dấu hiệu {'tốt' if tot else 'xấu'} (tên sách: {ten})"


def _o(p: int) -> str:
    """Chỗ của một cung theo lời thường: 'ở phía Tây (Đoài)' / 'ở giữa (…)'."""
    return GIUA if p == 5 else f"ở phía {PHUONG[p]}"


# Tên sách lời thường theo mã sách của khối nguồn (LL-5: Dương Bàn, Minh Pháp); mã khác / không có → SACH (Phi Bàn, như LL-2)
TEN_SACH = {"TKCM": "Thần Kỳ Chi Môn", "KNCM": "Khai Ngộ Chi Môn", "MP-LD": "Kỳ Môn Minh Pháp",
            "MP-TXL": "bài giảng Minh Pháp (2024)", "XY-T": "Kỳ Môn Xu Yếu", "XY-H": "Kỳ Môn Xu Yếu"}


def _trang_sach(ng: dict) -> str:
    tin = ng.get("tr_in")
    if tin and not tin[:1].isdigit():   # LL-5: sách không in số trang ("không in số (theo tr.pdf N)") → dẫn theo tr.pdf
        tin = None
    tr = tin or (f"pdf {ng['tr_pdf']}" if ng.get("tr_pdf") else None)
    sach = ng.get("sach")
    ten = TEN_SACH.get(sach, SACH if sach in (None, 'CQ') else sach)
    if not tin and ng.get("tr_pdf"):  # SD-4: sách không in số trang → nói rõ, không để "tr. pdf N"
        return f" — theo {ten} (trang {ng['tr_pdf']} bản số)"
    return f" — theo {ten} tr. {tr}" if tr else ""


def _nguon(ma: str, dan: str = "") -> dict:
    if ma in MAU:
        return {"ma_quy_tac": ma, "sach": None, "tr_pdf": None, "tr_in": None, "vi_tri": TRANG_MAU,
                "trang_thai": "Mẫu suy luận của dự án: " + MAU[ma], "dan": dan}
    from .xuat_json import nguon
    return nguon(ma, dan)


def _y(loai: str, loi: str, ma: str, dan: str = "") -> dict:
    ng = _nguon(ma, dan)
    if loai != "suy_luan":
        loi = loi + _trang_sach(ng)
    return {"loai": loai, "loi": _cham(loi), "ma": ma, "nguon": ng}


def _nghia(c, ta_dao: set = frozenset(), n: int = 2, dam: bool = False, thay: dict | None = None) -> str:
    """Nghĩa lời thường của danh sách câu (khử trùng, tối đa n, báo số ý còn lại); thay: mã → lời đã điền (LL-3)."""
    thay = thay or {}
    ds = list(dict.fromkeys(_thuong(thay.get(_kh(x)) or _nh(x)[3]) + (
        " — bạn ở bên kia nên điều này bất lợi cho bạn" if _kh(x) in ta_dao and _nh(x)[0] == "cat" else
        " — bạn ở bên kia nên điều này có lợi cho bạn" if _kh(x) in ta_dao else "") for x in c))
    s = "; ".join(ds[:n]) + (f" (và {len(ds) - n} ý cùng chiều khác, xem phần Vì sao)" if len(ds) > n else "")
    return DAM.sub("dặm (dặm cổ, khoảng nửa cây số)", s, count=1) if dam else s


# ---------------------------------------------------------------- dữ liệu vào

def _ten_vai(muc: str, vai: str) -> str:
    return TEN_VAI.get((muc, vai), vai)


def _vai_chinh(m, ld) -> list:
    """Vai chính có vị trí trên bàn: theo dung_than của mục (mục không khai dung_than thì rỗng)."""
    return [v for v in m.dung_than if ld.vai.get(v)]


def _cung_vai(ld, v) -> set:
    return {x.cung for x in ld.vai.get(v, ())}


def _kh(c) -> str:
    """Khóa nhãn câu của một câu (LL-5: câu Minh Pháp có khóa "mã:nhãn" khác mã quy tắc; Phi Bàn, Dương Bàn: khóa = mã)."""
    return getattr(c, "khoa", None) or c.ma


def _nh(c) -> tuple:
    """Nhãn (tính chất, phía, mức, nghĩa) của một câu; câu ghép (LL-5, câu chưa xét của Minh Pháp) mang nhãn riêng `nhan_cau`."""
    return getattr(c, "nhan_cau", None) or NHAN_CAU[_kh(c)]


def _quy_doi(ma: str, ta: str | None, nh: tuple | None = None):
    """Tính chất sau quy đổi phía (LL-PH-01); None = câu lợi một phía mà chưa biết phía người hỏi."""
    tc, ph, _, _ = nh or NHAN_CAU[ma]
    if ph == "chung" or tc not in ("cat", "hung", "hon_hop"):
        return tc
    if ta is None:
        return None
    if tc == "hon_hop" or (ph == "chu") == (ta == "主"):
        return tc
    return {"cat": "hung", "hung": "cat"}[tc]


def _thieu_dau_vao(ly: str) -> bool:
    """Câu chưa xét vì người dùng chưa nhập hướng (QU-11); còn lại là sách / bảng chưa đủ (máy chưa tự kiểm được)."""
    return "QU-11" in ly


NIEN_LOI_PB = ("Nhập năm sinh và ngày sinh của người trong việc (bạn, hoặc người bệnh, người đi xa… nếu sách xét người đó) để xét "
               "điều sách nêu theo năm mệnh / can ngày sinh.")


def thu_thieu_sinh(ly: str) -> set:
    """Các thứ người dùng còn thiếu theo lý do chưa xét V30 (a) (l5_yeu_to.can_nguoi; vai nhiều yếu tố sinh gộp lý do qua
    l5_yeu_to.vi_tri_nhieu): tập con của {"năm sinh", "ngày sinh"}; lý do khác → rỗng (sửa sau lô kiểm mù 23 điểm, 19/12/2026:
    trước đó lời luôn ghi «cần năm sinh» dù thiếu ngày sinh; Codex vòng 1: lấy mọi lần, không chỉ lần đầu)."""
    from .l5_yeu_to import THIEU_SINH
    if THIEU_SINH not in ly:
        return set()
    return set(re.findall(r"chưa nhập (ngày sinh|năm sinh)", ly))


def ghep_thieu_sinh(thu: set) -> str:
    """«năm sinh» / «ngày sinh» / «năm sinh và ngày sinh» theo tập thứ thiếu (rỗng = không rõ → cả hai)."""
    return " và ".join(x for x in ("năm sinh", "ngày sinh") if x in thu) or "năm sinh và ngày sinh"


def ten_thieu_sinh(thu: set) -> str:
    """Tên lời thường của phần sinh còn thiếu (Phi Bàn, người trong việc), theo tập thứ thiếu của các câu chưa xét."""
    return f"{ghep_thieu_sinh(thu)} của người trong việc"


def nien_loi_pb(thu: set) -> str:
    """Lời xin nhập (can_nhap_them nien_menh) Phi Bàn theo đúng thứ còn thiếu; thiếu cả hai / không rõ → NIEN_LOI_PB."""
    theo = {frozenset({"ngày sinh"}): "can ngày sinh", frozenset({"năm sinh"}): "năm mệnh"}.get(frozenset(thu))
    if not theo:
        return NIEN_LOI_PB
    return (f"Nhập {ten_thieu_sinh(thu)} (bạn, hoặc người bệnh, người đi xa… nếu sách xét người đó) để xét điều sách nêu "
            f"theo {theo}.")


def _loai_chua_xet(ly: str) -> str | None:
    """Loại câu chưa xét: 'huong' (chưa nhập hướng, QU-11), 'nien_menh' (chưa nhập năm / ngày sinh của người trong việc — V30 (a),
    sửa 11/12/2026), None (máy chưa tự kiểm được)."""
    from .l5_yeu_to import THIEU_SINH
    if _thieu_dau_vao(ly):
        return "huong"
    return "nien_menh" if THIEU_SINH in ly else None


# ---------------------------------------------------------------- thế cung (LL-TC-01)

def the_mot_cung(l3, l4, gio: str, ngay: str | None, p: int, noi: str) -> tuple:
    """Thế của một cung (LL-TC-01): (điểm, [(ưu tiên, ý tầng 2)], đếm). noi = chủ ngữ của lời ("Phía của bạn", "Hướng này").
    Dùng chung cho thế cung vai (lời luận) và thế cung hướng (gợi ý hướng bậc 3, LL-3)."""
    diem, y, dem = 0, [], {"cat": 0, "hung": 0, "vuong": 0, "suy": 0, "khong": 0}
    vs = next((t for t in l3.cung.get(p, ()) if t.quy_tac == "L3-VS-01" and t.doi_tuong == f"cung:{p}"), None)
    if vs is not None and vs.ten in VUONG:
        d = VUONG[vs.ten]
        diem += d
        dem["vuong" if d > 0 else "suy"] += 1
        y.append((3, _y("bo_tro", loi_vuong(noi, TEN_TRANG_THAI_VIET[vs.ten], d > 0), "L3-VS-01")))
    tru = [t for t, cc in (("giờ", gio), ("ngày", ngay)) if cc and p in cung_khong(cc)]
    if tru:
        diem -= 1
        dem["khong"] += 1
        y.append((1, _y("bo_tro", loi_khong(noi, " và ".join(tru)), "L3-TK-02")))
    da = set()
    for c in l4.cung.get(p, ()):
        if c.loai not in ("cat", "hung") or c.ten in da or not all(ok for _, ok in c.hieu_luc):
            continue
        da.add(c.ten)
        ten_c = viet(c.ten)  # test_moi_cach_l4_co_ten_viet bảo đảm không còn chữ Hán
        if c.loai == "cat":
            diem, dem["cat"] = diem + 1, dem["cat"] + 1
            y.append((2, _y("bo_tro", loi_cach(noi, ten_c, True), c.quy_tac)))
        else:
            diem, dem["hung"] = diem - 1, dem["hung"] + 1
            y.append((0, _y("bo_tro", loi_cach(noi, ten_c, False), c.quy_tac)))
    return diem, y, dem


def the_cung(ld, m, l3, l4, gio: str, ngay: str | None) -> list:
    """Thế cung từng vai chính: [{vai, ten, la_ta, diem, nghieng, y: [(ưu tiên, ý tầng 2)], dem}] (vai không có ý nào: bỏ)."""
    ra = []
    for v in _vai_chinh(m, ld):
        ten = _ten_vai(m.ma, v)
        cung = sorted(_cung_vai(ld, v))
        diem, y, dem = 0, [], {"cat": 0, "hung": 0, "vuong": 0, "suy": 0, "khong": 0}
        for p in cung:
            noi = f"{PHAN_CUA} {ten}" + (f" ({_o(p)})" if len(cung) > 1 else "")
            d, yp, dp = the_mot_cung(l3, l4, gio, ngay, p, noi)
            diem += d
            y += yp
            dem = {k: dem[k] + dp[k] for k in dem}
        if not y:
            continue
        if diem > 0:
            ng = "tot"
        elif diem < 0:
            ng = "xau"
        else:
            ng = "lan"
        ra.append({"vai": v, "ten": ten, "la_ta": ten in TEN_TA, "diem": diem, "nghieng": ng, "y": y, "dem": dem})
    return ra


def _loi_the(diem: int, la_ta: bool = True) -> str:
    """Lời mức thế (SD-4): chính người hỏi → thuận lợi / bất lợi; vai khác (người khác, bệnh, gió, ngôi nhà…) → mạnh / yếu."""
    if diem >= 3:
        return "thuận lợi rõ" if la_ta else "mạnh rõ"
    if diem > 0:
        return "hơi thuận lợi" if la_ta else "hơi mạnh"
    if diem <= HUNG_NANG:
        return "rất bất lợi, nhiều trở ngại" if la_ta else "rất yếu"
    if diem < 0:
        return "hơi bất lợi" if la_ta else "hơi yếu"
    return "lẫn thuận lợi và trở ngại" if la_ta else "vừa phải, có mạnh có yếu"


def _dong_gop(dem: dict) -> str:
    ph = [", ".join(f"{dem[k]} dấu hiệu {t}" for k, t in (("cat", "tốt"), ("hung", "xấu")) if dem[k])] if dem["cat"] or \
        dem["hung"] else []
    if dem["vuong"] and dem["suy"]:   # vai ở nhiều cung (SD-4 vòng 2: không để hai vế ngược nhau đứng cạnh)
        ph.append("có chỗ hợp, có chỗ trái thời điểm trong năm")
    elif dem["vuong"]:
        ph.append("hợp thời điểm trong năm")
    elif dem["suy"]:
        ph.append("trái thời điểm trong năm")
    if dem["khong"]:
        ph.append("đang “trống”")
    return "; ".join(ph)


# ---------------------------------------------------------------- cảnh báo toàn bàn

PHAN_BAN = {"sao": "sao", "than": "thần", "mon": "cửa"}


def canh_bao_toan_ban(l3, l4) -> list:
    """[(lời, ý tầng 2)]: Phục ngâm, Phản ngâm (L3-PP; gộp cách L4 cùng tên khi cả bàn), hung cách cả bàn (L4) đủ hiệu lực."""
    ra = []
    l4_hung = {c.ten: c for c in l4.toan_ban if c.loai == "hung" and all(ok for _, ok in c.hieu_luc)}
    da = set()
    for tap, han, ten, giai, ma in ((l3.phuc_ngam, "伏吟", "Phục ngâm", "nằm yên ở chỗ gốc", "L3-PP-01"),
                                    (l3.phan_ngam, "返吟", "Phản ngâm", "đứng ở phía đối diện chỗ gốc", "L3-PP-02")):
        if not tap:
            continue
        phan = _ghep_ten([PHAN_BAN[x] for x in ("sao", "than", "mon") if x in tap])
        ca_ban = len(tap) == 3
        loi = f"{_hoa(phan)} {'của cả bàn' if ca_ban else 'của một phần bàn'} đang {giai} (tên sách: {ten})"
        dan = ""
        if ca_ban and han in l4_hung:  # cùng phạm vi cả bàn: gộp một dòng, dẫn mã L4 (có lời xếp cách xấu), ghi mã L3 ở `dan`
            loi, dan, ma = loi + ", sách xếp vào dấu hiệu xấu", ma, l4_hung[han].quy_tac
            da.add(han)
        ra.append((_cham(loi), _y("bo_tro", loi, ma, dan), han in da))
    for ten_h, c in l4_hung.items():
        if ten_h in da:
            continue
        gt = GIAI_THICH_TOAN_BAN.get(ten_h)
        loi = (f"Thời điểm này có dấu hiệu xấu chung: {gt} (tên sách: {viet(ten_h)})" if gt else
               f"Bàn có dấu hiệu xấu chung (tên sách: {viet(ten_h)})") + ", sách xếp vào dấu hiệu xấu cho cả bàn"
        ra.append((_cham(loi), _y("bo_tro", loi, c.quy_tac), True))
    return ra


# ---------------------------------------------------------------- lời luận

class VaoLoiLuan:
    """Đầu vào đã chuẩn hóa của lõi lời luận (LL-5: dùng chung Phi Bàn, Dương Bàn, Minh Pháp).
    ap: câu áp (đã qua ưu tiên) — đối tượng có .ma (khóa nhãn câu), .nguon (chuỗi dẫn); chua_xet: [(câu, loại thiếu)] với loại
    "huong" (chưa chọn hướng), "nien_menh" (chưa nhập năm sinh) hoặc None (máy chưa tự kiểm được); vai_c: vai chính có vị trí;
    cung_vai(v) → tập cung; ten_vai(v) → tên lời thường; cap_cung() → (vai A, vai B, cung) của LL-KA-01 | None; giai_cuu:
    [(mã, lời thường, dẫn)]; the() → thế cung từng vai (dạng the_cung); cb() → cảnh báo toàn bàn (dạng canh_bao_toan_ban);
    dien_cho(câu, nghĩa, gy) → (ý tầng 2, cờ còn lại, lời đã điền); luu_y: (lời mở, [câu]) — câu sách chỉ đúng khi có điều
    kiện người dùng chưa cho biết (vd đi xe / thuyền, LL-5 Dương Bàn): không tính vào nghiêng, tầng 1 nêu riêng một câu lưu ý;
    nien_loi: lời xin năm sinh (nói rõ của ai); cau_huong(gy, hướng chọn) → câu hướng tầng 1 (None = goi_y_huong.cau_tang_1);
    thieu_cau(câu) → thứ câu "nien_menh" đang thiếu, ghi trong «(cần … mới xét được)» (mặc định "năm sinh"; Phi Bàn theo lý do
    chưa xét: "ngày sinh" / "năm sinh")."""

    def __init__(self, ap, chua_xet, vai_c, cung_vai, ten_vai, cap_cung, giai_cuu, the, cb, dien_cho, luu_y=("", ()),
                 nien_loi="Nhập năm sinh để xét thêm điều sách nêu theo năm sinh.", cau_huong=None, nien_ten="năm sinh",
                 thieu_cau=None, muc="", he="PB", vi=None, cap_nguoc=(), thu=None):
        # khối tra_loi (23/12/2026): mã mục, hệ ("PB" / "DB" / "MP"), vi(câu) → lời «vì» | None, cặp câu trái nhau (mã, mã), thu =
        # {ô nhập: hàm sinh các danh sách câu áp khi thử từng giá trị}
        self.muc, self.he, self.vi, self.cap_nguoc, self.thu = muc, he, vi, cap_nguoc, thu
        self.thieu_cau = thieu_cau or (lambda c: "năm sinh")
        self.ap, self.chua_xet, self.vai_c, self.cung_vai, self.ten_vai = ap, chua_xet, vai_c, cung_vai, ten_vai
        self.cap_cung, self.giai_cuu, self.the, self.cb, self.dien_cho = cap_cung, giai_cuu, the, cb, dien_cho
        if nien_ten == "năm sinh":  # SD-4 (S9): nói rõ năm sinh của ai, lấy từ lời xin năm sinh của hệ
            m = re.match(r"Nhập (năm sinh.*?) để xét", nien_loi)
            nien_ten = m.group(1) if m else nien_ten
        self.luu_y, self.nien_loi, self.cau_huong, self.nien_ten = luu_y, nien_loi, cau_huong, nien_ten


def loi_luan(m, ld, l3, l4, gio: str, ngay: str | None, vai_ta: str | None, gy: dict | None = None,
             huong_chon: int | None = None, nc=None, vai: dict | None = None) -> dict:
    """Lời luận một mục Phi Bàn trên bàn đã luận (ld = LuanDoan). vai_ta: '主' / '客' / None (mục có ta_sach thì theo sách).
    gy: goi_y_huong của mục (LL-3; None = không có) → một câu hướng ở tầng 1; huong_chon: cung người dùng chọn (nếu có)."""
    ta = vai_ta or (m.ta_sach[0] if m.ta_sach else None)
    thieu = {_kh(c): x for c, ly in ld.chua_xet if (x := thu_thieu_sinh(ly))}   # V30 (a): ngày / năm sinh theo lý do từng câu
    hop = set().union(*thieu.values())   # lời xin nhập: hợp các tập thiếu
    v = VaoLoiLuan(
        ap=ld.ap, chua_xet=[(c, _loai_chua_xet(ly)) for c, ly in ld.chua_xet],
        vai_c=_vai_chinh(m, ld), cung_vai=lambda x: _cung_vai(ld, x), ten_vai=lambda x: _ten_vai(m.ma, x),
        cap_cung=lambda: _cap_cung_cung(m, ld),
        giai_cuu=[(g.ma, GIAI_CUU[g.ma], g.nguon) for g in ld.giai_cuu if g.ma in GIAI_CUU],
        the=lambda: the_cung(ld, m, l3, l4, gio, ngay), cb=lambda: canh_bao_toan_ban(l3, l4),
        dien_cho=lambda c, nghia, gy_: _dien_cho(m, ld, c, nghia, gy_), nien_loi=nien_loi_pb(hop),
        nien_ten=ten_thieu_sinh(hop), thieu_cau=lambda c: ghep_thieu_sinh(thieu[_kh(c)]) if _kh(c) in thieu else "năm sinh",
        muc=m.ma, he="PB", vi=_vi_pb(m, nc, vai) if nc is not None else None, cap_nguoc=[x[:2] for x in m.cap_nguoc],
        thu=_thu_pb(m, ld, nc, vai) if nc is not None else None)
    return loi_luan_chung(v, ta, vai_ta, gy, huong_chon)


def _vi_pb(m, nc, vai: dict):
    """Hàm (câu áp) → lời «vì» từ điều kiện của câu, xét lại trên đúng bàn (vi_dieu_kien); None = chưa phủ."""
    from .goi_y_huong import _vi_tri
    from .l5_quan_he import danh_gia
    from .vi_dieu_kien import NguCanhVi, TenBen
    cau = {c.ma: c for c in m.cau}
    ng = NguCanhVi("PB", TenBen(lambda x: _ten_vai(m.ma, x), vai), lambda dk: danh_gia(nc, dk, vai).dung,
                   lambda x: _vi_tri(nc, vai, x), lambda p: nc.ban[p].mon)
    return lambda c: ng.va(cau[c.ma].dk) if c.ma in cau else None


def _thu_pb(m, ld, nc, vai: dict) -> dict:
    """{ô nhập: hàm sinh danh sách câu áp theo từng giá trị} cho các câu đang chờ (hướng; năm sinh / ngày sinh). Chỉ xét lại các câu
    ấy, không chạy lại cả bàn. Năm sinh và ngày sinh là hai ô khác nhau trên giao diện: thử riêng từng ô (60 giá trị); "ca_hai" thử
    cặp giá trị cho câu cần cả hai — vị trí chỉ phụ thuộc can sau khi đổi Giáp, nên mỗi can một đại diện là đủ."""
    from dataclasses import replace
    from .co_so import LUC_THAP
    from .l5_dung_than import cau_thua, xet_cau
    from .l5_yeu_to import NguoiHoi, doi_giap
    cau = {c.ma: c for c in m.cau}
    cho = {k: [cau[c.ma] for c, ly in ld.chua_xet if _loai_chua_xet(ly) == k and c.ma in cau] for k in ("huong", "nien_menh")}

    def sinh(k, ds_nc):
        for n in ds_nc:
            ap = list(ld.ap) + [cl for c in cho[k] for loai, cl, _ in (xet_cau(n, c, vai),) if loai == "ap"]
            thua = cau_thua(m, {c.ma for c in ap})
            yield [c for c in ap if c.ma not in thua]
    ra = {}
    if cho["huong"]:
        ra["huong"] = lambda: sinh("huong", (replace(nc, huong=p, canh_bao=[]) for p in sorted(PHUONG)))
    if cho["nien_menh"]:
        nam, ngay = (nc.nguoi.nam_sinh, nc.nguoi.ngay_sinh) if nc.nguoi else (None, None)

        def nguoi(cap):
            return (replace(nc, canh_bao=[], nguoi=NguoiHoi(x, y)) for x, y in cap)
        if not nam:
            ra["nien_menh"] = lambda: sinh("nien_menh", nguoi((x, ngay) for x in LUC_THAP))
        if not ngay:
            ra["ngay_sinh"] = lambda: sinh("nien_menh", nguoi((nam, x) for x in LUC_THAP))
        if not nam and not ngay:
            dai_dien = list({doi_giap(x[0], x, nc.tham_so): x for x in LUC_THAP}.values())
            ra["ca_hai"] = lambda: sinh("nien_menh", nguoi((x, y) for x in dai_dien for y in dai_dien))
    return ra


def loi_luan_chung(v: VaoLoiLuan, ta: str | None, vai_ta: str | None, gy: dict | None = None,
                   huong_chon: int | None = None) -> dict:
    """Lõi lời luận (LL-2, dùng chung từ LL-5). ta: phía người hỏi đã quy ('主' / '客' / None); vai_ta: phía người dùng nhập
    (None = mặc định theo sách, chỉ đổi lời)."""
    vi_sao, can_nhap = [], []

    # 1. câu sách áp → nhóm
    nhom = {"cat": {"chinh": [], "phu": []}, "hung": {"chinh": [], "phu": []}, "hon_hop": {"chinh": [], "phu": []}}
    trung, ung_ky, can_phia, chua_chac, dao, mot_phia, dien, da_phuong = [], [], [], [], set(), False, {}, []
    for c in v.ap:
        tc0, ph, md, nghia = _nh(c)
        if _kh(c) in CHUA_CHAC:
            chua_chac.append(c)
            vi_sao.append(_y("sach", nghia + " (cách hiểu câu này còn chưa chắc nên máy không dùng để kết luận)", c.ma, c.nguon))
            continue
        if _kh(c) in CAU_PHU_NHE and md == "phu":   # anh Dũng chốt 17/12/2026 (E-e câu 6 A): câu phụ mức nhẹ không quyết nghiêng
            vi_sao.append(_y("sach", nghia + " (sách chỉ nói «có phần», máy không dùng câu này để kết luận)", c.ma, c.nguon))
            continue
        if tc0 == "ung_ky":
            if _kh(c) in CHO_DIEN:  # câu chỉ chỗ / lúc / số: điền phương nếu được (LL-3), phần chưa điền mang cờ may_chua_dien
                y, con, loi_dien = v.dien_cho(c, nghia, gy)
                vi_sao.append(y)
                if not con and gy and gy["che_do"] == "phuong_sach":
                    da_phuong.append(c)  # phương đã có câu riêng ở tầng 1 (goi_y_huong) — kiểm toán 09/12 điểm 13
                elif not con:
                    dien[_kh(c)] = loi_dien
                    ung_ky.append(c)  # đã điền đủ, không có câu phương sách riêng → dùng như câu chỉ nơi
            else:
                if gy and c.ma in {e["ma"] for e in gy.get("phuong_sach", ())}:
                    da_phuong.append(c)  # câu đã thành câu phương ở tầng 1 (goi_y_huong): không nhắc lại "Sách chỉ: …"
                else:
                    ung_ky.append(c)
                vi_sao.append(_y("sach", nghia, c.ma, c.nguon))
            continue
        tc = _quy_doi(_kh(c), ta, _nh(c))
        if tc is None:
            can_phia.append(c)
            vi_sao.append(_y("thieu", nghia + " (câu này lợi cho một bên: cần biết bạn ở bên nào)", c.ma, c.nguon))
            continue
        if ph != "chung" and tc0 in ("cat", "hung", "hon_hop"):
            mot_phia = True
        if tc == "trung":
            if md == "chinh":
                trung.append(c)
            vi_sao.append(_y("sach", nghia, c.ma, c.nguon))
            continue
        if tc != tc0:
            dao.add(_kh(c))
            nghia += " — bạn ở bên kia nên " + ("có lợi cho bạn" if tc == "cat" else "bất lợi cho bạn")
        nhom[tc][md].append(c)
        vi_sao.append(_y("sach", nghia, c.ma, c.nguon))
    # C6: cặp câu mô tả trái chiều cùng áp → câu riêng (trai); hai câu đó không vào câu «Sách ghi: …» (trung_ghi), vẫn ở Vì sao
    ma_trung = {_kh(c) for c in trung}
    trai = [loi for (a, b), loi in CAP_TRAI_CHIEU.items() if {a, b} <= ma_trung]
    bo = {k for a_b in CAP_TRAI_CHIEU if set(a_b) <= ma_trung for k in a_b}
    trung_ghi = [c for c in trung if _kh(c) not in bo]
    for loi in trai:
        vi_sao.append(_y("suy_luan", loi, "LL-KA-04"))
    if mot_phia:
        vi_sao.append(_y("suy_luan", "Câu sách lợi cho một bên được tính theo phía bạn: " +
                         TEN_PHIA["主" if ta == "主" else "客"] + (", mặc định theo sách" if not vai_ta else ""),
                         "LL-PH-01"))

    bac = "chinh" if any(nhom[k]["chinh"] for k in nhom) else "phu"
    t, x, h = nhom["cat"][bac], nhom["hung"][bac], nhom["hon_hop"][bac]
    phu = " (theo câu sách phụ, vì sách không có câu chính ứng lúc này)" if bac == "phu" else ""
    cau_kl = None
    if t and x:   # anh Dũng chốt 17/12/2026 (SD-4 câu 1 A): câu thuận và câu nghịch cùng áp (kể cả có thêm câu hỗn hợp) → chưa đủ căn cứ
        ma_ng, nghieng_loi = "lan", f"Có cả mặt tốt lẫn mặt xấu{phu}"
        cau_kl = (f"Sách có câu nói thuận và câu nói nghịch cho lúc này{phu} — chưa đủ căn cứ để nói tốt hay xấu (các câu ở "
                  "phần Vì sao)")
    elif h:
        ma_ng, nghieng_loi = "lan", f"Có cả mặt tốt lẫn mặt xấu{phu}"
        phan = ([f"Tốt: {_nghia(t, dao)}"] if t else []) + ([f"Xấu: {_nghia(x, dao)}"] if x else []) + (
            [f"Sách nói: {_nghia(h)}"] if h else [])
        cau_kl = f"{nghieng_loi}. " + ". ".join(phan)
    elif t:
        ma_ng, nghieng_loi = "tot", f"Nghiêng về tốt{phu}"
        cau_kl = f"{nghieng_loi}: {_nghia(t, dao)}"
    elif x:
        ma_ng, nghieng_loi = "xau", f"Nghiêng về xấu{phu}"
        cau_kl = f"{nghieng_loi}: {_nghia(x, dao)}"
    else:
        ma_ng, nghieng_loi = "chua_ro", "Chưa rõ thành hay không"
    if ma_ng != "chua_ro":   # SD-4 câu 1 A: khi câu thuận và câu nghịch cùng áp, ý này nói rõ là chưa kết luận
        vi_sao.append(_y("suy_luan", "Các câu sách ở trên nói thuận và nghịch cùng lúc nên chưa kết luận" if t and x
                         else "Kết luận lấy từ các câu sách ở trên", "LL-NG-01"))

    # 2. câu chưa xét: thiếu đầu vào (hướng) / máy chưa tự kiểm (sách chưa đủ)
    xet_bac = ("chinh",) if bac == "chinh" else ("chinh", "phu")
    huong, may_chua, nien = [], [], []
    for c, loai in v.chua_xet:
        tc0, _, md, nghia = _nh(c)
        if loai == "huong":
            huong.append(c)
            vi_sao.append(_y("thieu", nghia + " (chỉ đúng khi hướng hợp điều kiện sách; cần chọn hướng mới xét được)",
                             c.ma, c.nguon))
        elif loai == "nien_menh":  # LL-5: câu cần năm sinh người dùng chưa nhập (Phi Bàn chưa tách loại này)
            nien.append(c)
            vi_sao.append(_y("thieu", nghia + f" (cần {v.thieu_cau(c)} mới xét được)", c.ma, c.nguon))
        elif md == "chinh" and tc0 not in ("trung", "ung_ky") and _kh(c) not in CHUA_CHAC:
            may_chua.append(c)
            vi_sao.append(_y("thieu", nghia + " (máy chưa xét được điều kiện này)", c.ma, c.nguon))
    tinh = lambda c: _nh(c)[2] in xet_bac and _nh(c)[0] not in ("trung", "ung_ky") \
        and _kh(c) not in CHUA_CHAC  # noqa: E731
    huong_tinh = [c for c in huong if tinh(c)]
    phia_tinh = [c for c in can_phia if tinh(c)]
    nien_tinh = [c for c in nien if tinh(c)]   # LL-5: câu cần năm sinh
    if huong:
        can_nhap.append({"khoa": "huong", "loi": "Chọn hướng liên quan (hướng đi, hoặc hướng của người / việc cần tìm) "
                                                 "để xét thêm điều sách nêu."})
    if can_phia:
        can_nhap.append({"khoa": "vai_ta", "loi": "Cho biết bạn là bên chủ động tìm tới, ra tay (sách gọi bên khách) hay "
                                                  "bên ở yên, chờ, bị tác động (sách gọi bên chủ) để xét câu sách lợi cho "
                                                  "một bên."})
    if nien:
        can_nhap.append({"khoa": "nien_menh", "loi": v.nien_loi})
    tam_thoi = bool(huong_tinh or phia_tinh or nien_tinh or may_chua)

    # 3. câu tầng 1 theo thứ tự ưu tiên giữ khi quá 4 câu: (ưu tiên giữ — số nhỏ giữ trước, câu)
    # Mẫu 14 MP (18/12/2026): câu kết luận (cau_kl) luôn đứng trước câu mô tả trung tính (trung) để dòng đầu Kết quả khớp nghieng.
    tang_1 = []
    vai_c = v.vai_c
    if cau_kl:
        tang_1.append((0, cau_kl + _duoi_tam(huong_tinh, phia_tinh, may_chua, nien_tinh, v.nien_ten)))
    for loi in trai:   # C6: hai dấu hiệu trái chiều luôn lên Kết quả (kể cả khi đã có câu kết luận tốt / xấu)
        tang_1.append((1 if cau_kl else 0, loi))
    if trung_ghi and bac == "phu" or trung_ghi and ma_ng == "chua_ro":
        loi = f"Sách ghi: {_nghia(trung_ghi)} (chỉ mô tả sự việc, không kết luận tốt hay xấu)"
        vi_sao.append(_y("suy_luan", loi, "LL-KA-00"))
        tang_1.append((1 if cau_kl else 0, loi))
    if ung_ky and ma_ng == "chua_ro":
        tang_1.append((0, "Sách chỉ: " + _nghia(ung_ky, dam=True, thay=dien)))
    if not cau_kl:
        if not trung and not ung_ky and not da_phuong or huong_tinh or phia_tinh or nien_tinh:
            tang_1.append((0, _cau_chua_ro(v, huong_tinh, phia_tinh, may_chua, chua_chac, vi_sao, nien_tinh)))
        elif may_chua:
            tang_1.append((1, f"Còn {len(may_chua)} điều sách có nêu mà máy chưa xét được, nên chưa kết luận"))
    # Anh Dũng chốt 23/12/2026: bỏ câu dặn «hỏi lại vào một giờ khác» (17–18/12) — câu ấy không có trong sách.
    if gy is not None:
        from .goi_y_huong import cau_tang_1
        tang_1.append((0, (v.cau_huong or cau_tang_1)(gy, huong_chon)))  # A11: luôn giữ câu hướng (ưu tiên như câu kết luận)
    if ung_ky and ma_ng != "chua_ro":
        tang_1.append((4, "Sách chỉ thêm: " + _nghia(ung_ky, dam=True, thay=dien)))
    for x in vai_c:
        if 5 in v.cung_vai(x):
            vi_sao.append(_y("suy_luan", f"{_hoa(v.ten_vai(x))} ở chính giữa bàn, không gắn với hướng nào "
                                         "(tên sách: Trung cung)", "LL-KA-03"))

    # 4. giải cứu
    gc = v.giai_cuu
    for ma, loi_gc, dan in gc:
        vi_sao.append(_y("sach", "Có cách hóa giải: " + loi_gc, ma, dan))
    if gc:
        tang_1.append((3, "Có cách hóa giải: " + "; ".join(dict.fromkeys(loi_gc for _, loi_gc, _ in gc))))
    mo_luu_y, luu_y = v.luu_y
    for c in luu_y:
        vi_sao.append(_y("sach", _nh(c)[3] + f" ({_thuong(mo_luu_y)})", c.ma, c.nguon))
    if luu_y:
        tang_1.append((3, f"{mo_luu_y}: {_nghia(luu_y)}"))   # an toàn đi đường: trước "sách chỉ thêm" (kiểm toán LL-5 điểm 6)

    # 5. thế cung từng vai (không đổi nghieng; tầng 1 chỉ thế của chính người hỏi)
    the = v.the()
    y_the = sorted(((e[0], e[1], tc) for tc in the for e in tc["y"]), key=lambda e: e[0])
    vi_sao.extend(y for _, y, _ in y_the[:TOI_DA_TANG_2_THE_CUNG])
    vai_cua = {id(y): tc for _, y, tc in y_the}   # SD-4 sau đọc thử (B): ý hoàn cảnh thuộc vai nào, để xếp lớp
    an = len(y_the) - TOI_DA_TANG_2_THE_CUNG
    da_ta = False   # SD-4 vòng 2: chỉ một câu hoàn cảnh của "bạn" ở tầng 1 (hai vai cùng là bạn từng ra hai câu ngược nhau)
    for tc in the:
        dg = _dong_gop(tc["dem"])
        y_tom = _y("suy_luan", f"Tóm lại phần của {tc['ten']}: {_loi_the(tc['diem'], tc['la_ta'])}" +
                   (f" ({dg})" if dg else "") + (" — ở trên chỉ kể các dấu hiệu chính" if an > 0 else ""), "LL-TC-01")
        vai_cua[id(y_tom)] = tc
        vi_sao.append(y_tom)
        if tc["la_ta"] and not da_ta:
            da_ta = True
            # anh Dũng chốt 17/12/2026 (SD-4 câu 2 A): dòng hoàn cảnh chỉ lên tầng 1 khi cùng chiều kết luận hoặc khi sách
            # không kết luận; ngược chiều thì chỉ ở phần Vì sao (ý «Tóm lại phần của bạn» ở trên)
            if cung_chieu_the(ma_ng, tc["diem"]):
                tang_1.append((5, f"Hoàn cảnh chung của bạn lúc này: {_loi_the(tc['diem'])} — chỉ là bối cảnh, không "
                                  "phải lời đoán thành bại"))

    # 6. cảnh báo toàn bàn
    cb = v.cb()
    vi_sao.extend(y for _, y, _ in cb)
    if any(xau is True for _, _, xau in cb):
        tang_1.append((2, "Lưu ý: sách xếp thời điểm này vào loại xấu chung cho mọi việc — đây là lời chung, " + (
            "câu riêng của việc ở trên vẫn là chính" if ma_ng != "chua_ro" else "không phải lời riêng cho việc này") +
            " (chi tiết ở phần Vì sao)"))
    for s in dict.fromkeys(xau for _, _, xau in cb if isinstance(xau, str)):  # LL-5: lời lưu ý riêng theo sách của hệ
        tang_1.append((2, s))
    if can_nhap and not any(s.startswith("Chưa đủ thông tin") for _, s in tang_1):  # SD-4: câu xin thêm duy nhất
        tang_1.append((1, "Nhập thêm để xem đủ hơn: " + "; ".join(_thuong(c["loi"]).rstrip(".") for c in can_nhap)))

    # giữ tối đa 4 câu: bỏ câu ưu tiên thấp nhất (số lớn) trước, giữ thứ tự xuất hiện
    while len(tang_1) > 4:
        tang_1.remove(max(reversed(tang_1), key=lambda e: e[0]))
    from .tra_loi import DauVao, ghep
    tl, nn = ghep(DauVao(v=v, ta=ta, vai_ta=vai_ta, gy=gy, huong_chon=huong_chon, nghieng=ma_ng, bac=bac, nhom=nhom, dao=dao, trung=trung,
                     trung_ghi=trung_ghi, trai=trai, ung_ky=ung_ky, loi_ung_ky=_nghia(ung_ky, dam=True, thay=dien), da_phuong=da_phuong,
                     chua_chac=chua_chac, may_chua=may_chua, con_cho=tam_thoi, cb=cb, gc=gc,
                     cap=v.cap_cung() if ma_ng == "chua_ro" else None))
    return {"ket_qua": [_cham(s) for _, s in tang_1], "nghieng": ma_ng, "nghieng_loi": nghieng_loi, "tam_thoi": tam_thoi,
            "vi_sao": xep_lop(_khu_trung(vi_sao), the, vai_cua), "can_nhap_them": can_nhap,
            "canh_bao_toan_ban": [s for s, _, _ in cb], "tra_loi": tl, "nhin_ngay": nn}


def tach_ten_sach(y: dict) -> dict:
    """SD-4 sau đọc thử (B): tên cách cổ «(tên sách: …)» rời khỏi `loi`, sang khóa `ten_cach` (web hiện ở Chuyên sâu); không có → None.
    Gọi sau _khu_trung (khử trùng theo lời gốc còn tên sách, nên số ý không đổi)."""
    ten = MAU_TEN_SACH.findall(y["loi"])
    if ten:
        y["loi"] = re.sub(r"\s+([;,.)])", r"\1", MAU_TEN_SACH.sub("", y["loi"])).strip()
    y["ten_cach"] = "; ".join(ten) if ten else None
    return y


def xep_lop(vi_sao: list, the: list, vai_cua: dict) -> list:
    """SD-4 sau đọc thử (B, Thủy Còi duyệt 17/12/2026 theo quyền anh Dũng giao): mỗi ý Vì sao có `lop_hien` = "chinh" (hiện ngay) hoặc
    "chuyen_sau" (web thu vào Chuyên sâu). Lớp chính: mọi ý không thuộc hoàn cảnh từng vai; ý hoàn cảnh của vai chính (vai «bạn»,
    không có thì vai đầu danh sách — thường là việc được hỏi) tối đa SO_Y_HOAN_CANH_CHINH ý khác lời nhau, và dòng «Tóm lại phần
    của» vai chính. Hoàn cảnh của vai khác → Chuyên sâu. Không bỏ ý nào (mã, nguồn giữ nguyên)."""
    chinh = {id(tc) for tc in ([tc for tc in the if tc["la_ta"]] or the[:1])}
    so, da, ra = 0, set(), []
    for y0 in vi_sao:
        tc = vai_cua.get(id(y0))
        y = tach_ten_sach(dict(y0))   # bản sao: không đổi ý dùng chung với chỗ khác (vd goi_y_huong)
        ra.append(y)
        if tc is None or y["ma"] == "LL-TC-01":
            y["lop_hien"] = "chinh" if tc is None or id(tc) in chinh else "chuyen_sau"
        elif id(tc) in chinh and so < SO_Y_HOAN_CANH_CHINH and y["loi"].split(" — theo ")[0] not in da:
            y["lop_hien"], so = "chinh", so + 1
            da.add(y["loi"].split(" — theo ")[0])   # khác lời nhau, không tính phần nguồn (cùng ý, khác trang = trùng)
        else:
            y["lop_hien"] = "chuyen_sau"
    return ra


def cung_chieu_the(ma_ng: str, diem: int) -> bool:
    """Dòng hoàn cảnh chung có được lên tầng 1 (SD-4 câu 2 A): sách không kết luận (chua_ro, lan) hoặc cùng chiều kết luận."""
    return ma_ng in ("chua_ro", "lan") or (ma_ng == "tot" and diem > 0) or (ma_ng == "xau" and diem < 0)


def _dien_cho(m, ld, c, nghia: str, gy: dict | None = None) -> tuple:
    """(ý tầng 2, cờ còn lại, lời đã điền không kèm nguồn) của câu chỉ chỗ / lúc / số (CHO_DIEN). Có "noi": lấy phương từ
    goi_y_huong (cùng mã câu, đủ các nhánh nam / nữ…) nếu có, không thì câu dạng ('co', vai) lấy cung của vai."""
    con = list(CHO_DIEN[c.ma])
    loi, ph = nghia, None
    if "noi" in con:
        es = [e for e in (gy or {}).get("phuong_sach", ()) if e["ma"] == c.ma]
        if es:  # một chủ đề: chỉ phương; nhiều nhánh (nam / nữ…): nêu từng nhánh
            from .goi_y_huong import tom_tat_phuong
            noi = list(dict.fromkeys(e["noi"] for e in es))
            ph = " hoặc ".join(noi) if len({e["chu_de"] for e in es}) == 1 else "; ".join(tom_tat_phuong(es))
        else:
            cau = next((x for x in m.cau if x.ma == c.ma), None)
            cung = sorted(_cung_vai(ld, cau.dk[0][1])) if cau and len(cau.dk) == 1 and cau.dk[0][0] == "co" else []
            if cung:
                ph = " hoặc ".join(GIUA if p == 5 else f"phía {PHUONG[p]}" for p in cung)
    if ph:
        con.remove("noi")
        loi += (" — phương: " if con else ": ") + ph  # còn cờ khác (vd ngày có tin): ghi rõ phần đã điền là phương
    y = _y("sach", loi, c.ma, c.nguon)
    if con:
        y["may_chua_dien"] = con
    return y, con, loi


def _khu_trung(vi_sao: list) -> list:
    """Bỏ ý trùng (loai, loi) — hai câu sách khác mã cùng nghĩa: giữ ý đầu."""
    da, ra = set(), []
    for y in vi_sao:
        k = (y["loai"], y["loi"])
        if k not in da:
            da.add(k)
            ra.append(y)
    return ra


def _duoi_tam(huong, phia, may_chua, nien=(), nien_ten="năm sinh") -> str:
    """Đuôi 'kết luận tạm' (SD-4: phần xin nhập thêm nằm ở một câu riêng "Nhập thêm để xem đủ hơn", không lặp ở đây)."""
    can = []
    if huong or phia or nien:
        can.append("có thể đổi khi bạn nhập thêm thông tin")
    if may_chua:
        can.append(f"còn {len(may_chua)} điều sách có nêu mà máy chưa xét được")
    return f" (kết luận tạm: {'; '.join(can)})" if can else ""


def _cau_chua_ro(v: VaoLoiLuan, huong, phia, may_chua, chua_chac, vi_sao, nien=()) -> str:
    """Câu tầng 1 khi sách không kết luận + ý suy_luan ở tầng 2 (thứ tự: 02b, 01, 02c, 02d, 02)."""
    cap = v.cap_cung()
    vai_c = v.vai_c
    loi_01 = None
    if cap:
        a, b, p = cap
        loi_01 = (f"Với các điều kiện đã xét, sách chưa có câu riêng cho trường hợp {v.ten_vai(a)} và "
                  f"{v.ten_vai(b)} cùng {_o(p)}")
    if huong or phia or nien:  # thiếu đầu vào xếp trước LL-KA-01 (kiểm toán 09/12 điểm 11); ý LL-KA-01 vẫn ở tầng 2
        can = (["hãy chọn hướng liên quan"] if huong else []) + ([XIN_PHIA] if phia else []) \
            + ([f"nhập {v.nien_ten}"] if nien else [])
        if can[0] == f"nhập {v.nien_ten}":
            can[0] = f"hãy nhập {v.nien_ten}"
        loi = "Chưa đủ thông tin để kết luận; " + _ghep_ten(can)
        vi_sao.append(_y("suy_luan", loi, "LL-KA-02b"))
        if loi_01:
            vi_sao.append(_y("suy_luan", loi_01, "LL-KA-01"))
        return loi
    if loi_01:
        vi_sao.append(_y("suy_luan", loi_01, "LL-KA-01"))
        return loi_01 + _duoi_tam([], [], may_chua)
    if may_chua:
        loi = (f"Lần này sách chưa có câu nào đủ căn cứ để nói tốt hay xấu; còn {len(may_chua)} điều sách có nêu mà máy chưa "
               "xét được, nên chưa kết luận")
        vi_sao.append(_y("suy_luan", loi, "LL-KA-02c"))
        return loi
    if [c for c in chua_chac if _nh(c)[0] in ("cat", "hung", "hon_hop")]:
        loi = "Sách có câu ứng với thời điểm này nhưng cách hiểu còn chưa chắc, nên chưa kết luận"
        vi_sao.append(_y("suy_luan", loi, "LL-KA-02d"))
        return loi
    loi = ("Lần này sách chưa có câu nào đủ căn cứ để nói tốt hay xấu cho việc này; các dấu hiệu tốt, xấu ở phần Vì sao "
           "chỉ để tham khảo")
    if len(vai_c) >= 2:
        a, b = vai_c[0], vai_c[1]
        ca, cb = v.cung_vai(a), v.cung_vai(b)
        ta_, tb_ = v.ten_vai(a), v.ten_vai(b)
        if len(ca) == 1 and len(cb) == 1 and ca != cb and 5 not in ca | cb and ta_ != tb_:
            pa, pb = next(iter(ca)), next(iter(cb))
            loi += f". {_hoa(ta_)} {_o(pa)}, {tb_} {_o(pb)}: {_quan_he_loi(pa, pb, ta_, tb_)}"
    vi_sao.append(_y("suy_luan", loi, "LL-KA-02"))
    return loi


def _quan_he_loi(pa: int, pb: int, a: str, b: str) -> str:
    ha, hb = HANH_CUNG[pa], HANH_CUNG[pb]
    if ha == hb:
        return "hai phía ngang nhau"
    if SINH[ha] == hb:
        return f"phía {a} nâng đỡ (sinh) phía {b}"
    if SINH[hb] == ha:
        return f"phía {b} nâng đỡ (sinh) phía {a}"
    if KHAC[ha] == hb:
        return f"phía {a} khắc chế phía {b} (không thuận cho {b})"
    return f"phía {b} khắc chế phía {a} (không thuận cho {a})"


def _cap_cung_cung(m, ld):
    """LL-KA-01: có câu chính tốt / xấu (không chua_chac) không áp mà mọi điều kiện hỏng đều là quan hệ sinh / khắc giữa hai
    vai cùng ở một cung, các điều kiện khác của câu đều đúng → (vai A, vai B, cung). Không có → None."""
    cau = {c.ma: c for c in m.cau}
    for cl, thieu in ld.khong_ap:
        nh = NHAN_CAU.get(cl.ma)
        if not nh or nh[2] != "chinh" or nh[0] not in ("cat", "hung", "hon_hop") or cl.ma in CHUA_CHAC or cl.ma not in cau:
            continue
        dk = cau[cl.ma].dk
        if len(cl.dieu_kien) != len(dk):  # có điều kiện thêm (vd bị câu khác loại trừ, L5-QU-15): không phải ca này
            continue
        hong = [d for d, k in zip(dk, cl.dieu_kien) if k.dung is False]
        if not hong or any(k.dung is None for k in cl.dieu_kien):
            continue
        cap = set()
        for d in hong:
            con = d[1] if d[0] == "hoac" else [d]
            if not all(isinstance(e, tuple) and e[0] in QUAN_HE_HAI_VAI and len(e) >= 3 for e in con):
                cap = None
                break
            cap |= {(e[1], e[2]) for e in con}
        if not cap:
            continue
        vai = {v for ab in cap for v in ab}
        if len(vai) != 2 or not all(v in ld.vai for v in vai):
            continue
        a, b = sorted(vai, key=lambda v: list(m.vai).index(v) if v in m.vai else 99)
        ca, cb = _cung_vai(ld, a), _cung_vai(ld, b)
        if len(ca) == 1 and ca == cb:
            return a, b, next(iter(ca))
    return None


# ---------------------------------------------------------------- kiểm (test và lượt LL-5 dùng chung)

LOAI_Y = frozenset(("sach", "bo_tro", "suy_luan", "thieu"))
NGHIENG = frozenset(("tot", "xau", "lan", "chua_ro"))
CHUOI_CHO_DIEN = re.compile(r"xem chi tiết|chưa tự điền", re.I)
CHO_DIEN_HOP_LE = frozenset(("noi", "luc", "so"))
CAM_TANG_1 = re.compile(r"\b(vai|dụng thần|không áp|câu áp|được áp|Trung cung|Không vong|Phục ngâm|Phản ngâm|"
                        r"thế cung|cung \d)\b", re.I)
# SD-4 (KE_HOACH_SD4_LOI_DE_HIEU.md T2): cụm người đọc thử không hiểu / chuỗi máy — cấm ở cả hai tầng (và lý do hướng)
CAM_SD4 = re.compile(r"Không có điều kiện nào|thế chung quanh|Thế của chính bạn|Gộp thế|Phía của|tổng -?\d+ điểm|"
                     r"tầng này hiện|\d+ / \d+ yếu tố|bên chủ hay bên khách|phép xem hướng xuất hành|máy chưa tự|"
                     r"tr\. -|tr\. ?pdf|suy luận của máy|qua trung gian|ý khác\)|sách không nói riêng|(mạnh|yếu) theo mùa",
                     re.I)   # Codex vòng 1 điểm 3: không phân biệt hoa / thường
# tên cách cổ chỉ ở tầng 2 (Thủy Còi chọn A 17/12/2026): không lên tầng 1
CAM_SD4_TANG_1 = re.compile(r"tên sách:")


def kiem_loi_luan(ll: dict) -> list:
    """Mọi lỗi của một khối loi_luan (A3, A6, A10, A11). Rỗng = đạt."""
    import json
    from .nguon_quy_tac import NGUON_QUY_TAC
    from .nhan_cau import THUAT_NGU, loi_chu_hien_thi
    loi = []
    kq = ll.get("ket_qua")
    if not isinstance(kq, list) or not 1 <= len(kq) <= 4 or not all(isinstance(s, str) and s.strip() for s in kq):
        loi.append(f"ket_qua phải 1–4 câu không rỗng: {kq!r}")
        kq = []
    if ll.get("nghieng") not in NGHIENG:
        loi.append(f"nghieng sai: {ll.get('nghieng')!r}")
    if not isinstance(ll.get("tam_thoi"), bool):
        loi.append("tam_thoi phải là bool")
    for s in kq + [ll.get("nghieng_loi", "")]:
        loi += [f"tầng 1: {e}: {s[:70]}" for e in loi_chu_hien_thi(s)]
        for mau in (THUAT_NGU, CAM_TANG_1):
            m = mau.search(s)
            if m:
                loi.append(f"tầng 1: thuật ngữ {m.group(0)!r}: {s[:70]}")
    tang_2 = [y.get("loi", "") for y in ll.get("vi_sao", [])] + list(ll.get("canh_bao_toan_ban", [])) + [
        c.get("loi", "") for c in ll.get("can_nhap_them", [])]
    for s in tang_2:
        loi += [f"tầng 2: {e}: {s[:70]}" for e in loi_chu_hien_thi(s)]
    tang_1 = kq + [ll.get("nghieng_loi", "")]
    for i, s in enumerate(tang_1 + tang_2):  # SD-4 T2; tầng 1 = ket_qua + nghieng_loi (Codex vòng 1 điểm 3)
        m = CAM_SD4.search(s) or (CAM_SD4_TANG_1.search(s) if i < len(tang_1) else None)
        if m:
            loi.append(f"cụm khó hiểu (SD-4) {m.group(0)!r}: {s[:70]}")
    for s in kq + tang_2:  # LL-3: chỗ máy chưa điền là cờ dữ liệu `may_chua_dien`, không phải chuỗi
        if CHUOI_CHO_DIEN.search(s):
            loi.append(f"còn chuỗi chờ điền (dùng cờ may_chua_dien): {s[:70]}")
    for y in ll.get("vi_sao", []):
        if "may_chua_dien" in y and (not y["may_chua_dien"] or not set(y["may_chua_dien"]) <= CHO_DIEN_HOP_LE):
            loi.append(f"may_chua_dien sai: {y['may_chua_dien']!r}")
        ma, ng = y.get("ma"), y.get("nguon") or {}
        if y.get("loai") not in LOAI_Y:
            loi.append(f"vi_sao loai sai: {y.get('loai')!r}")
        elif y["loai"] == "suy_luan":
            if ma not in MAU or ng.get("ma_quy_tac") != ma:
                loi.append(f"vi_sao suy_luan {ma!r}: không phải mẫu LL đã khai")
        elif ma not in NGUON_QUY_TAC or ng.get("ma_quy_tac") != ma or not ng.get("tr_pdf"):
            loi.append(f"vi_sao {y['loai']} {ma!r}: thiếu nguồn sách có trang")
    if '_viet"' in json.dumps(ll, ensure_ascii=False):
        loi.append("có khóa _viet trong loi_luan")
    return loi

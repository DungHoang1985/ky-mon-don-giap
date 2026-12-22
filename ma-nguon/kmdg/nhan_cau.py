# -*- coding: utf-8 -*-
"""Nhãn câu luận, tên vai lời thường, chế độ hướng (lượt LL-1, ke-hoach/KE_HOACH_LOI_LUAN.md mục 3.1, 3.3, 4).

Dữ liệu ở `nhan_cau_bang.py` (sinh từ quy-tac/*.csv bằng cong_cu/sinh_nhan_cau.py). Mô-đun này khai giá trị hợp lệ và
các hàm kiểm dùng chung cho test và cho lời luận (LL-2).
"""
import re

from .nhan_cau_bang import CHE_DO_HUONG, NHAN_CAU, TEN_VAI

TINH_CHAT = frozenset(("cat", "hung", "hon_hop", "trung", "ung_ky"))
PHIA = frozenset(("chung", "chu", "khach"))
MUC_DO = frozenset(("chinh", "phu"))
# sach: câu sách xét hướng người dùng nhập; phuong_sach: bàn tự chỉ phương cần tìm / đi (web hiện phương đó, không gợi ý chung);
# xuat_hanh: gợi ý theo phép xem hướng xuất hành; khong: việc không chọn hướng.
CHE_DO = frozenset(("sach", "phuong_sach", "xuat_hanh", "khong"))

# Chữ không được lọt ra chữ hiển thị cho người dùng phổ thông (KE_HOACH_LOI_LUAN mục 0, A10).
from .ten_viet import HAN  # noqa: E402  (một chỗ khai, test Việt hóa bỏ qua ten_viet.py)
CHUOI_MAY = re.compile(r"\b[a-z_]+:\S|@|\('|∈|\b[A-Z]{2,}\d*-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
# Thuật ngữ cấm ở nghĩa lời thường của câu / tên vai (mục 3.1): tên sao, thần, cửa, can và từ chuyên môn.
THUAT_NGU = re.compile(
    r"Thiên (Bồng|Nhuế|Xung|Phụ|Cầm|Tâm|Trụ|Nhậm|Anh)|Trực (Phù|Sử)|Đằng Xà|Thái Âm|Lục Hợp|Câu Trần|Bạch Hổ|"
    r"Thái Thường|Chu Tước|Huyền Vũ|Cửu (Địa|Thiên)|\b(Hưu|Sinh|Thương|Đỗ|Cảnh|Tử|Kinh|Khai) môn|dụng thần|"
    r"\bcan (Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)\b", re.I)


def loi_chu_hien_thi(s: str) -> list:
    """Các lỗi của một chuỗi hiển thị tầng 1, 2: chữ Hán, chuỗi máy, mã."""
    ra = []
    if HAN.search(s):
        ra.append("chữ Hán")
    m = CHUOI_MAY.search(s)
    if m:
        ra.append(f"chuỗi máy {m.group(0)!r}")
    return ra


def loi_nghia_loi_thuong(s: str) -> list:
    """Như loi_chu_hien_thi, thêm cấm thuật ngữ (nghĩa câu / tên vai phải hiểu được khi không biết Kỳ Môn)."""
    ra = loi_chu_hien_thi(s)
    m = THUAT_NGU.search(s)
    if m:
        ra.append(f"thuật ngữ {m.group(0)!r}")
    if not s.strip():
        ra.append("rỗng")
    return ra


def khung_ba_he() -> dict:
    """Mã mục → (tập khóa câu, tập vai) của cả ba hệ: Phi Bàn (câu `DT-..`), Dương Bàn (`L5D-..`), Minh Pháp (khóa
    "quy tắc:nhãn" của CAU, vai lấy từ `dung`)."""
    from .l5_dung_than import MUC as MUC_PB
    from .l5_duong_ban_dung_than import MUC as MUC_DB
    from .l5_minh_phap_dung_than import CAU as CAU_MP, MUC as MUC_MP
    ra = _chuan(MUC_PB)
    ra.update(_chuan(MUC_DB))
    for ma, m in MUC_MP.items():
        ra[ma] = ({f"{k}:{n}" for k in m.cau for n in CAU_MP.get(k, ())}, {v for v, _ in m.dung})
    return ra


def _chuan(muc: dict) -> dict:
    return {ma: m if isinstance(m, tuple) else ({c.ma for c in m.cau}, set(m.vai)) for ma, m in muc.items()}


def kiem_bang(muc: dict, nhan=None, ten_vai=None, che_do=None) -> list:
    """Mọi lỗi của ba bảng so với danh mục mục `muc` (mã → Muc, hoặc mã → (khóa câu, vai) như khung_ba_he()). Rỗng = đạt."""
    nhan = NHAN_CAU if nhan is None else nhan
    ten_vai = TEN_VAI if ten_vai is None else ten_vai
    che_do = CHE_DO_HUONG if che_do is None else che_do
    loi = []
    muc = _chuan(muc)
    ma_cau = {c for cau, _ in muc.values() for c in cau}
    for ma in sorted(ma_cau - set(nhan)):
        loi.append(f"câu {ma}: thiếu nhãn")
    for ma in sorted(set(nhan) - ma_cau):
        loi.append(f"nhãn {ma}: không có câu")
    for ma, (tc, ph, md, nv) in nhan.items():
        if tc not in TINH_CHAT or ph not in PHIA or md not in MUC_DO:
            loi.append(f"nhãn {ma}: giá trị sai {(tc, ph, md)}")
        if tc == "ung_ky" and md != "phu":
            loi.append(f"nhãn {ma}: ung_ky phải là phu")
        if len(nv.split()) > 15:
            loi.append(f"nhãn {ma}: nghĩa quá 15 chữ")
        loi += [f"nhãn {ma}: {x}" for x in loi_nghia_loi_thuong(nv)]
    cap_vai = {(ma, v) for ma, (_, vai) in muc.items() for v in vai}
    for k in sorted(cap_vai - set(ten_vai)):
        loi.append(f"vai {k}: thiếu tên")
    for k in sorted(set(ten_vai) - cap_vai):
        loi.append(f"tên vai {k}: không có vai")
    for k, t in ten_vai.items():
        loi += [f"tên vai {k}: {x}" for x in loi_nghia_loi_thuong(t)]
    for ma in sorted(set(muc) - set(che_do)):
        loi.append(f"mục {ma}: thiếu chế độ hướng")
    for ma, cd in che_do.items():
        if ma not in muc:
            loi.append(f"chế độ hướng {ma}: không có mục")
        elif cd not in CHE_DO:
            loi.append(f"chế độ hướng {ma}: giá trị sai {cd!r}")
    return loi

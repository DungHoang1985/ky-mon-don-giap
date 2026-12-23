# -*- coding: utf-8 -*-
"""Lập bàn Minh Pháp từ một thời điểm (lượt L4b, 06/12/2026): L0 (tứ trụ, tiết khí) → L1 (Tháo Bổ) → L2 (bàn Phi Bàn theo phép
鸣法 / 括囊, `l2_minh_phap`) → L3 (trạng thái Minh Pháp, `l3_minh_phap`) → L4 (正格, 輔格, 奇格, 遍干, 周游, `l4_minh_phap`) → L5 khung
(三乙四宫, chủ – khách, quan hệ hai cung, ứng kỳ Xu Yếu, `l5_minh_phap`; lượt L5a).

Cấu hình cố định MINH_PHAP_U1 (Phi Bàn × Thời gia × Tháo Bổ × hệ Minh Pháp); cấu hình khác bị chặn (C2, C6) trước khi tính.
Kết luận Minh Pháp không ghép với Phi Bàn cổ (C7): đây là lối vào riêng, JSON riêng (`xuat_json.ket_qua_minh_phap_json`).
"""
from dataclasses import dataclass, replace
from datetime import datetime

from .bien_the import HE_MINH_PHAP, PHI_BAN, ThamSo
from .hon_nhan_hai_ben import kiem_nam_sinh, kiem_vai_ta
from .l0_lich import TuTru, tu_tru
from .l1_cuc import dinh_cuc
from .l2_minh_phap import BanMinhPhap, lap_ban_minh_phap
from .l3_minh_phap import TrangThaiBanMP, trang_thai
from .l4_minh_phap import CachCucMP, cach_cuc
from .l5_minh_phap import LuanDoanMP, luan_doan
from .l5_minh_phap_dung_than import luan_doan_muc, ten_muc
from .to_hop import MINH_PHAP_U1, CauHinh, kiem_cau_hinh, kiem_thao_bo


@dataclass(frozen=True)
class KetQuaMinhPhap:
    cau_hinh: CauHinh
    tu_tru: TuTru
    ban: BanMinhPhap
    trang_thai: TrangThaiBanMP
    cach_cuc: CachCucMP
    luan_doan: LuanDoanMP


def lap_ban_tu_thoi_diem(t: datetime, tham_so: ThamSo = ThamSo(), kinh_do: float | None = None,
                         nien_menh: str | None = None, cau_hinh: CauHinh = MINH_PHAP_U1, cung_dung: int | None = None,
                         ten_dung: str = "") -> KetQuaMinhPhap:
    """nien_menh: can chi năm sinh người hỏi (tùy chọn; có thì L3 xét 年命空, L4 xét 年命值X và Giáp ẩn năm sinh Giáp, L5 xét mệnh).
    cung_dung, ten_dung: cung dụng thần (1…9) và tên để hiện (tùy chọn; không có thì L5 lấy cung can giờ làm 发端宫)."""
    kiem_cau_hinh(cau_hinh)
    kiem_thao_bo(cau_hinh, "Phi Bàn")
    tham_so.kiem_ap_dung(PHI_BAN)
    tham_so.kiem_he(HE_MINH_PHAP)
    tt = tu_tru(t, tham_so, kinh_do)
    l1 = dinh_cuc("thao_bo", tt.tiet_khi.ten, tt.ngay, tt.gio)
    bmp = lap_ban_minh_phap(l1.don, l1.cuc, tt.gio, tham_so, l1)
    l3 = trang_thai(bmp.ban, tt.ngay, tt.thang, nien_menh, tham_so, cau_hinh)
    l4 = cach_cuc(l3)
    return KetQuaMinhPhap(cau_hinh, tt, bmp, l3, l4, luan_doan(l4, tt.nam, cung_dung, ten_dung))


def luan_doan_muc_tu_thoi_diem(t: datetime, muc: str, tham_so: ThamSo = ThamSo(), kinh_do: float | None = None,
                               nien_menh: str | None = None, cung_phuong: int | None = None,
                               cau_hinh: CauHinh = MINH_PHAP_U1, vai_ta: str | None = None, goi_y_huong: bool = True,
                               nam_sinh_nam: str | None = None, nam_sinh_nu: str | None = None) -> tuple:
    """(KetQuaMinhPhap, LuanDoanMucMP) của một thời điểm và một mục dụng thần theo việc (lượt L5b). Khối luan_doan của KetQuaMinhPhap là
    khung L5a với cung dụng chính của mục (thay cho khung không có dụng thần). Tiết khí của thời điểm đưa vào câu 雜事 Xu Yếu (lượt L5c).
    Mục hôn nhân MP-HY (bước 4 (3a), kmdg/hon_nhan_hai_ben.py): nam_sinh_nam, nam_sinh_nu can chi năm sinh bên nam / bên nữ (tùy chọn);
    vai_ta nhận thêm '男家' (người hỏi ở phía nhà trai) / '女家' (phía nhà gái) — chỉ đổi chữ «bên bạn / bên kia» của lời luận."""
    ten_muc(muc)
    kiem_vai_ta(muc, vai_ta)   # LL-5: kiểm tham số trước khi tính (kiểm toán điểm 24.5)
    kiem_nam_sinh(muc, nam_sinh_nam, nam_sinh_nu)
    if type(goi_y_huong) is not bool:
        raise ValueError(f"goi_y_huong phải là True / False; nhận {goi_y_huong!r}")
    kq = lap_ban_tu_thoi_diem(t, tham_so, kinh_do, nien_menh, cau_hinh)
    ldm = luan_doan_muc(kq.cach_cuc, muc, kq.tu_tru.nam, cung_phuong, kq.tu_tru.tiet_khi.ten, nam_sinh_nam, nam_sinh_nu)
    # LL-5: lời luận + gợi ý hướng (kmdg/loi_luan_minh_phap.py); vai_ta '主' / '客' (MP-TT); goi_y_huong False → None
    from .l0_lich import ngay_cua_tru
    from .loi_luan_minh_phap import gan_loi_luan
    ngay = ngay_cua_tru(kq.tu_tru.gio_lap_ban, tham_so)   # SD-4 câu 3 A: ngày dương lịch gần nhất mang can ứng nghiệm

    def lap_lai(nam_sinh, phuong):
        """Luận lại mục với năm sinh / phương khác trên cùng bàn (không lập lại L0–L2)."""
        cc = kq.cach_cuc if nam_sinh is None else cach_cuc(trang_thai(kq.ban.ban, kq.tu_tru.ngay, kq.tu_tru.thang, nam_sinh, tham_so,
                                                                      cau_hinh))
        return luan_doan_muc(cc, muc, kq.tu_tru.nam, phuong, kq.tu_tru.tiet_khi.ten, nam_sinh_nam, nam_sinh_nu)
    ldm = gan_loi_luan(kq.cach_cuc, ldm, vai_ta, goi_y_huong, cung_phuong, ngay, lap_lai)
    return replace(kq, luan_doan=ldm.khung), ldm

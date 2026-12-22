# -*- coding: utf-8 -*-
"""Lập bàn Phi Bàn từ một thời điểm: L0 (tứ trụ, tiết khí) → L1 (Tháo Bổ) → L2 (bàn CQ) → L3 (trạng thái)
→ L4 (cách cục)."""
from dataclasses import dataclass
from datetime import datetime

from .bien_the import PHI_BAN, ThamSo
from .l0_lich import TuTru, tu_tru
from .l1_cuc import dinh_cuc
from .l2_phi_ban import BanPhiBan, lap_ban
from .l3_trang_thai import TrangThaiBan, trang_thai
from .l4_cach_cuc import CachCucBan, cach_cuc
from .to_hop import PHI_BAN_U1B, CauHinh, kiem_cau_hinh, kiem_thao_bo


@dataclass(frozen=True)
class KetQua:
    cau_hinh: CauHinh
    tu_tru: TuTru
    ban: BanPhiBan
    trang_thai: TrangThaiBan
    cach_cuc: CachCucBan


def lap_ban_tu_thoi_diem(t: datetime, tham_so: ThamSo = ThamSo(), kinh_do: float | None = None,
                         cau_hinh: CauHinh = PHI_BAN_U1B) -> KetQua:
    kiem_cau_hinh(cau_hinh)
    kiem_thao_bo(cau_hinh, "Phi Bàn")
    tham_so.kiem_ap_dung(PHI_BAN)  # V32 (b) và các biến thể Chuyển Bàn chưa lập trình cho Phi Bàn → ChuaHoTro
    tt = tu_tru(t, tham_so, kinh_do)
    l1 = dinh_cuc("thao_bo", tt.tiet_khi.ten, tt.ngay, tt.gio)
    ban = lap_ban(l1.don, l1.cuc, tt.gio, tham_so, l1)
    l3 = trang_thai(ban, tt.ngay, tt.thang, tham_so)
    return KetQua(cau_hinh, tt, ban, l3, cach_cuc(ban, l3, tt.nam, tt.thang, tt.ngay, tham_so, cau_hinh))

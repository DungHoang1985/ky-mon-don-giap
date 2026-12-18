# -*- coding: utf-8 -*-
"""Lập bàn Chuyển Bàn (Dương Bàn, Thần Kỳ Chi Môn) từ một thời điểm: L0 (tứ trụ, tiết khí) → L1 (Tháo Bổ, V32) → L2.

Chỉ định cục theo Tháo Bổ; không làm siêu thần, trí nhuận (anh Dũng chốt 10/11/2026, KE_HOACH_L2_CHUYEN_BAN mục 12).
L3, L4 Dương Bàn gọi riêng ở kmdg.l3_duong_ban.trang_thai, kmdg.l4_duong_ban.cach_cuc (L3 cần trụ ngày, tháng; L4
thêm trụ năm cho 岁格); L5 khung
ở kmdg.duong_ban.luan_doan_tu_thoi_diem. Đường JSON: xuat_json.lap_ban_json(…, "chuyen_ban") trả L0–L4.
Bộ L3–L5 của Kỳ Môn Chỉ Quy (Phi Bàn) gọi với bàn Chuyển Bàn bị chặn C6 (l3_trang_thai.trang_thai,
l4_cach_cuc.kiem_c6, l5_yeu_to.NguCanh); còn lọt canh_cach, ck04_cung, ck04b_cung nhận bàn trực tiếp.
"""
from dataclasses import dataclass
from datetime import datetime

from .bien_the import CHUYEN_BAN, ThamSo
from .l0_lich import TietKhi, tu_tru, TuTru
from .l1_cuc import dinh_cuc, tiet_dinh_cuc
from .l2_chuyen_ban import BanChuyenBan, kiem_tham_so, lap_ban
from .loi import ToHopCam
from .to_hop import CHUYEN_BAN_U1, CauHinh, CoChe, HeLuanGiai, kiem_cau_hinh, kiem_thao_bo


@dataclass(frozen=True)
class KetQuaChuyenBan:
    cau_hinh: CauHinh
    tu_tru: TuTru
    tiet_dinh_cuc: TietKhi  # tiết dùng để định cục (V32 b có thể khác tu_tru.tiet_khi trong thời thần giao tiết)
    ban: BanChuyenBan


def kiem_cau_hinh_chuyen_ban(cau_hinh: CauHinh) -> None:
    """Tổ hợp cấm C1–C6 và phạm vi bản 1 (to_hop), rồi: mã này chỉ lập bàn Chuyển Bàn cho hệ Dương Bàn, Tháo Bổ."""
    kiem_cau_hinh(cau_hinh)
    if cau_hinh.co_che != CoChe.CHUYEN_BAN or cau_hinh.he_luan_giai != HeLuanGiai.DUONG_BAN:
        raise ToHopCam("C6", f"Bàn Chuyển Bàn theo Thần Kỳ Chi Môn chỉ dùng cho cơ chế Chuyển Bàn, hệ luận giải Dương Bàn "
                             f"hiện đại; nhận {cau_hinh.co_che.value} / {cau_hinh.he_luan_giai.value}")
    kiem_thao_bo(cau_hinh, "Chuyển Bàn")


def lap_ban_tu_thoi_diem(t: datetime, tham_so: ThamSo = ThamSo(), kinh_do: float | None = None,
                         cau_hinh: CauHinh = CHUYEN_BAN_U1) -> KetQuaChuyenBan:
    kiem_cau_hinh_chuyen_ban(cau_hinh)  # chặn trước khi tính gì
    kiem_tham_so(tham_so)
    tt = tu_tru(t, tham_so, kinh_do)
    tiet = tiet_dinh_cuc(t, tham_so, kinh_do)
    l1 = dinh_cuc("thao_bo", tiet.ten, tt.ngay, tt.gio, co_che=CHUYEN_BAN)
    return KetQuaChuyenBan(cau_hinh, tt, tiet, lap_ban(l1.don, l1.cuc, tt.gio, tham_so, l1))

# -*- coding: utf-8 -*-
"""Phép quét 1.080 bàn nhập người trong việc đủ phủ (phiên 32, 11/12/2026; phản biện: năm sinh từng bị khóa theo can giờ).

V30 theo chữ sách: câu 「年命」 cần can năm sinh. Mọi trụ của một bộ trụ là hàm của giờ, nên năm sinh phải đổi thêm theo (độn, cục) —
kiểm ở đây: đủ 10 × 10 cặp (can năm sinh, can giờ) trên 1.080 bàn × 3 bộ trụ. Ca cố ý sai: bỏ phần theo cục thì chỉ còn vài cặp.
"""
from cong_cu import quet_1080 as Q
from kmdg.co_so import LUC_THAP
from kmdg.l2_phi_ban import lap_ban


def _cap(ham) -> set:
    return {(ham(Q.tru_cua(i, k)[3], Q.TAT_CA_BAN[i]).nam_sinh[0], Q.TAT_CA_BAN[i][2][0])
            for i in range(Q.TONG_BAN) for k in range(3)}


def test_nam_sinh_phu_du_cap_can_voi_gio():
    assert len(_cap(Q.nguoi_quet)) == 100


def test_ca_co_y_sai_nam_sinh_khoa_theo_gio_thi_truot():
    def khoa_theo_gio(sinh, _khoa):
        return Q.NguoiHoi(nam_sinh=LUC_THAP[(LUC_THAP.index(sinh) * 7 + 11) % 60], ngay_sinh=sinh)
    assert len(_cap(khoa_theo_gio)) < 100


def test_nhan_ban_hay_khoa_nhu_nhau():
    for i in (0, 539, 700, 1079):
        assert Q.nguoi_quet("甲子", lap_ban(*Q.TAT_CA_BAN[i])) == Q.nguoi_quet("甲子", Q.TAT_CA_BAN[i])

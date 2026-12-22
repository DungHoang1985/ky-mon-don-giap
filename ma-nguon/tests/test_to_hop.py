# -*- coding: utf-8 -*-
"""T8 — tổ hợp cấm ghép C1–C7 (KHUNG mục 5), mỗi điều một test: có ca bị chặn đúng mã và ca hợp lệ đi qua."""
from dataclasses import replace

import pytest
from conftest import gio_bk

from kmdg.loi import ChuaCoNguon, NgoaiPhamVi, ToHopCam
from kmdg.phi_ban import lap_ban_tu_thoi_diem
from kmdg.to_hop import (PHI_BAN_U1B, CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian, ghep_ket_luan,
                         hien_thi_song_song, kiem_cau_hinh, kiem_to_hop)

A, B, C, D = CoChe, TangThoiGian, PhepDinhCuc, HeLuanGiai
U1 = CauHinh(A.CHUYEN_BAN, B.THOI, (C.THAO_BO,), D.DUONG_BAN)  # công thức U1 (KHUNG mục 5)
U3 = CauHinh(A.PHI_BAN, B.THOI, (C.THAO_BO,), D.MINH_PHAP)    # công thức U3


def bi_chan(ch, ma):
    with pytest.raises(ToHopCam) as e:
        kiem_to_hop(ch)
    assert e.value.ma == ma, str(e.value)


@pytest.mark.parametrize("ch", [U1, U3, PHI_BAN_U1B])
def test_cong_thuc_mac_dinh_hop_le(ch):
    kiem_to_hop(ch)


def test_C1_phep_thoi_gia_cho_gia_lon():
    for phep in (C.THAO_BO, C.MAO_SON, C.TRI_NHUAN):
        for tang in (B.NIEN, B.NGUYET, B.NHAT):
            bi_chan(replace(U1, tang=tang, phep_dinh_cuc=(phep,)), "C1")
    kiem_to_hop(replace(U1, tang=B.NHAT, phep_dinh_cuc=(C.KHOI_CUC_THEO_PHAI,)))


def test_C2_minh_phap_tren_chuyen_ban():
    bi_chan(replace(U3, co_che=A.CHUYEN_BAN), "C2")
    kiem_to_hop(U3)


def test_C3_am_ban_voi_phep_dinh_cuc_thoi_gia():
    for phep in (C.THAO_BO, C.MAO_SON, C.TRI_NHUAN):
        bi_chan(CauHinh(A.PHI_BAN, B.THOI, (phep,), D.AM_BAN), "C3")
    hop_le = CauHinh(A.PHI_BAN, B.THOI, (C.AM_BAN,), D.AM_BAN)
    kiem_to_hop(hop_le)
    with pytest.raises(NgoaiPhamVi):  # hợp lệ về tổ hợp nhưng Âm Bàn ngoài bản 1
        kiem_cau_hinh(hop_le)


def test_C4_so_than_sai_co_che():
    bi_chan(replace(U1, so_than=9), "C4")
    bi_chan(replace(PHI_BAN_U1B, so_than=8), "C4")
    kiem_to_hop(replace(U1, so_than=8))
    kiem_to_hop(replace(PHI_BAN_U1B, so_than=9))


def test_C5_hai_phep_dinh_cuc():
    bi_chan(replace(U1, phep_dinh_cuc=(C.THAO_BO, C.TRI_NHUAN)), "C5")
    kiem_to_hop(replace(U1, phep_dinh_cuc=(C.TRI_NHUAN,)))


def test_C6_luan_giai_phai_khac():
    bi_chan(replace(U1, he_luan_giai=D.PHI_BAN_CO), "C6")          # luận Phi Bàn cổ trên Chuyển Bàn
    bi_chan(replace(PHI_BAN_U1B, he_luan_giai=D.DUONG_BAN), "C6")   # luận Dương Bàn trên Phi Bàn
    bi_chan(replace(U3, bo_cach_cuc=D.PHI_BAN_CO), "C6")             # cách cục Chỉ Quy áp lên bàn Minh Pháp
    kiem_to_hop(replace(U3, bo_cach_cuc=D.MINH_PHAP))


def test_C7_ghep_ket_luan_hai_phai():
    with pytest.raises(ToHopCam) as e:
        ghep_ket_luan([(D.DUONG_BAN, "cát"), (D.MINH_PHAP, "hung")])
    assert e.value.ma == "C7"
    assert ghep_ket_luan([(D.MINH_PHAP, "chủ thắng"), (D.MINH_PHAP, "khách bại")]) == "chủ thắng\nkhách bại"
    assert hien_thi_song_song([(D.DUONG_BAN, "cát"), (D.MINH_PHAP, "hung")]) == \
           {D.DUONG_BAN: ["cát"], D.MINH_PHAP: ["hung"]}


def test_ngoai_pham_vi_ban_1():
    with pytest.raises(NgoaiPhamVi):
        kiem_cau_hinh(replace(U1, tang=B.NIEN, phep_dinh_cuc=(C.KHOI_CUC_THEO_PHAI,)))
    with pytest.raises(NgoaiPhamVi):
        kiem_cau_hinh(replace(U1, tang=B.NGUYET, phep_dinh_cuc=(C.KHOI_CUC_THEO_PHAI,)))
    with pytest.raises(ChuaCoNguon):
        kiem_cau_hinh(replace(PHI_BAN_U1B, tang=B.NHAT, phep_dinh_cuc=(C.KHOI_CUC_THEO_PHAI,)))


def test_lap_ban_chan_cau_hinh_cam():
    with pytest.raises(ToHopCam):
        lap_ban_tu_thoi_diem(gio_bk("2016-06-01 10:00"), cau_hinh=replace(PHI_BAN_U1B, so_than=8))


# ---------------------------------------------------------------- Chuyển Bàn (KE_HOACH_L2_CHUYEN_BAN tiêu chí T6)
# Mỗi điều C1–C7 một ca đi qua đường lập bàn Chuyển Bàn thật (kmdg.chuyen_ban), không chỉ kiem_to_hop.

def _chan_cb(ch, ma):
    from kmdg.chuyen_ban import lap_ban_tu_thoi_diem as lap_cb
    with pytest.raises(ToHopCam) as e:
        lap_cb(gio_bk("2016-06-01 10:00"), cau_hinh=ch)
    assert e.value.ma == ma, str(e.value)


def test_chuyen_ban_U1_hop_le_va_lap_duoc():
    from kmdg.chuyen_ban import lap_ban_tu_thoi_diem as lap_cb
    from kmdg.to_hop import CHUYEN_BAN_U1
    assert CHUYEN_BAN_U1 == U1
    kiem_cau_hinh(CHUYEN_BAN_U1)
    kq = lap_cb(gio_bk("2016-06-01 10:00"))
    assert kq.cau_hinh == CHUYEN_BAN_U1 and kq.ban.cuc.gio == kq.tu_tru.gio
    assert lap_cb(gio_bk("2016-06-01 10:00"), cau_hinh=replace(U1, so_than=8)).ban == kq.ban


def test_chuyen_ban_C1_thao_bo_cho_gia_lon():
    for tang in (B.NIEN, B.NGUYET, B.NHAT):
        _chan_cb(replace(U1, tang=tang), "C1")


def test_chuyen_ban_C2_minh_phap():
    _chan_cb(replace(U1, he_luan_giai=D.MINH_PHAP), "C2")


def test_chuyen_ban_C3_am_ban_voi_thao_bo():
    _chan_cb(replace(U1, he_luan_giai=D.AM_BAN), "C3")


def test_chuyen_ban_C4_chin_than():
    _chan_cb(replace(U1, so_than=9), "C4")


def test_chuyen_ban_C5_hai_phep_dinh_cuc():
    _chan_cb(replace(U1, phep_dinh_cuc=(C.THAO_BO, C.TRI_NHUAN)), "C5")


def test_chuyen_ban_C6_he_va_bo_cach_cuc_phai_khac():
    _chan_cb(replace(U1, he_luan_giai=D.PHI_BAN_CO), "C6")       # luận Phi Bàn cổ trên bàn Chuyển Bàn
    _chan_cb(replace(U1, bo_cach_cuc=D.PHI_BAN_CO), "C6")        # cách cục Chỉ Quy áp lên bàn Dương Bàn
    _chan_cb(PHI_BAN_U1B, "C6")                                  # cấu hình Phi Bàn đưa vào đường lập Chuyển Bàn
    _chan_cb(replace(PHI_BAN_U1B, he_luan_giai=D.DUONG_BAN), "C6")  # hệ Dương Bàn trên cơ chế Phi Bàn
    with pytest.raises(ToHopCam) as e:                           # chiều ngược lại: đường lập Phi Bàn nhận hệ Dương Bàn
        lap_ban_tu_thoi_diem(gio_bk("2016-06-01 10:00"), cau_hinh=replace(PHI_BAN_U1B, he_luan_giai=D.DUONG_BAN))
    assert e.value.ma == "C6"


def test_chuyen_ban_C7_khong_ghep_voi_ket_luan_phi_ban():
    with pytest.raises(ToHopCam) as e:
        ghep_ket_luan([(D.DUONG_BAN, "Trực Phù 芮 ở cung 7"), (D.PHI_BAN_CO, "Trực Phù 芮 ở cung 7")])
    assert e.value.ma == "C7"
    assert set(hien_thi_song_song([(D.DUONG_BAN, "a"), (D.PHI_BAN_CO, "b")])) == {D.DUONG_BAN, D.PHI_BAN_CO}


def test_chuyen_ban_pham_vi_ban_1():
    """Nhật gia Chuyển Bàn: hợp lệ về tổ hợp nhưng chưa lập trình (TKCM chỉ dạy Thời gia); Niên, Nguyệt gia ngoài bản 1;
    Trí Nhuận không làm (anh Dũng chốt 10/11/2026)."""
    from kmdg.chuyen_ban import lap_ban_tu_thoi_diem as lap_cb
    from kmdg.loi import ChuaHoTro
    t = gio_bk("2016-06-01 10:00")
    nhat = replace(U1, tang=B.NHAT, phep_dinh_cuc=(C.KHOI_CUC_THEO_PHAI,))
    kiem_to_hop(nhat)
    with pytest.raises(ChuaHoTro, match="Nhật gia Chuyển Bàn"):
        lap_cb(t, cau_hinh=nhat)
    with pytest.raises(NgoaiPhamVi):
        lap_cb(t, cau_hinh=replace(nhat, tang=B.NIEN))
    with pytest.raises(ChuaHoTro, match="Tháo Bổ"):  # trước 13/11/2026: ValueError thường (audit T2)
        lap_cb(t, cau_hinh=replace(U1, phep_dinh_cuc=(C.TRI_NHUAN,)))

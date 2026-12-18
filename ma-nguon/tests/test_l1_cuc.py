# -*- coding: utf-8 -*-
"""T3 — tiết khí → cục (72 dòng trang lót CQ); T4 — Tháo Bổ, phù đầu, tuần thủ, Trực Phù, Trực Sử."""
from collections import Counter

import pytest
from conftest import doc_csv, gio_bk

from kmdg.co_so import LUC_THAP
from kmdg.l1_cuc import cuc_cua, dinh_cuc, dinh_cuc_thao_bo, phu_dau_va_nguyen, tham_so_cuc
from kmdg.loi import ChuaHoTro
from kmdg.phi_ban import lap_ban_tu_thoi_diem


@pytest.mark.parametrize("r", doc_csv("CQ_tiet_khi_cuc.csv"), ids=lambda r: r["tiet_khi"] + r["nguyen"])
def test_tiet_khi_ra_cuc_theo_trang_lot_CQ(r):
    assert cuc_cua(r["tiet_khi"], r["nguyen"]) == (r["don"], int(r["cuc"])), f"CQ tr.pdf {r['trang_pdf']}"


@pytest.mark.parametrize("ngay,phu,nguyen", [("癸酉", "己巳", "中"), ("丙子", "甲戌", "下"), ("乙丑", "甲子", "上"),
                                             ("壬寅", "己亥", "中")])
def test_phu_dau_vi_du_TKCM(ngay, phu, nguyen):
    """L1-DC-02, TKCM tr.pdf 88 [in 68]."""
    assert phu_dau_va_nguyen(ngay) == (phu, nguyen)


def test_phu_dau_60_ngay():
    dem = Counter(phu_dau_va_nguyen(n)[1] for n in LUC_THAP)
    assert dem == {"上": 20, "中": 20, "下": 20}


def test_tham_so_cuc_1080_ban_dap_an():
    """Tuần thủ, Trực Phù (sao, cung), Trực Sử (môn, cung) của 1080 bàn so CQ_phi_ban_1080_dap_an.csv."""
    ban: dict = {}
    for r in doc_csv("CQ_phi_ban_1080_dap_an.csv"):
        ban.setdefault((r["don"], int(r["cuc"]), r["gio"]), {})[int(r["cung"])] = r
    assert len(ban) == 1080
    for (don, cuc, gio), o in ban.items():
        l1 = tham_so_cuc(don, cuc, gio)
        s = l1.cung_tuan_thu
        assert o[s]["dia_than"] == "符", (don, cuc, gio)
        assert o[s]["sao_goc"] == l1.truc_phu and o[s]["mon_goc"] == l1.truc_su
        assert [p for p in o if o[p]["truc_su"] == "1"] == [l1.cung_truc_su], (don, cuc, gio)
        assert o[l1.cung_truc_su]["mon"] == l1.truc_su


# Ví dụ có ngày giờ: (thời điểm Bắc Kinh, tiết, nguyên, độn, cục, sách · trang)
VI_DU_NGAY = [
    ("2000-06-05 21:05", "芒种", "上", "阳", 6, "KNCM tr.in 408"),
    ("1998-11-07 10:00", "霜降", "中", "阴", 8, "KNCM tr.in 374"),
    ("2001-06-21 10:00", "芒种", "中", "阳", 3, "KNCM tr.in 68"),
    ("2001-06-21 17:00", "夏至", "中", "阴", 3, "KNCM tr.in 68"),
    ("2001-06-25 12:00", "夏至", "下", "阴", 6, "KNCM tr.in 68"),
    ("2001-06-30 12:00", "夏至", "上", "阴", 9, "KNCM tr.in 69"),
    ("2001-07-07 08:00", "夏至", "中", "阴", 3, "KNCM tr.in 69"),
    ("2001-07-07 11:00", "小暑", "中", "阴", 2, "KNCM tr.in 69"),
    ("1999-06-21 12:00", "芒种", "下", "阳", 9, "TKCM tr.in 74"),
    ("1999-06-23 12:00", "夏至", "下", "阴", 6, "TKCM tr.in 74"),
    ("1996-06-03 08:00", "小满", "中", "阳", 2, "L1-DC-03 ca kiểm thử, TKCM tr.in 74"),
    ("1997-02-07 00:05", "立春", "上", "阳", 8, "TKCM tr.in 395"),
    ("1997-06-07 12:34", "芒种", "上", "阳", 6, "MP-LD tr.25 (phần mềm Tháo Bổ)"),
    ("2004-09-08 00:34", "白露", "下", "阴", 6, "MP-LD tr.26 (phần mềm Tháo Bổ)"),
    ("2009-06-08 08:00", "芒种", "中", "阳", 3, "MP-LD tr.32"),
    ("2009-04-25 14:00", "谷雨", "中", "阳", 2, "MP-LD tr.35"),
]


@pytest.mark.parametrize("t,tiet,nguyen,don,cuc,nguon", VI_DU_NGAY, ids=[x[0] for x in VI_DU_NGAY])
def test_thao_bo_tu_thoi_diem(t, tiet, nguyen, don, cuc, nguon):
    l1 = lap_ban_tu_thoi_diem(gio_bk(t)).ban.cuc
    assert (l1.tiet_khi, l1.nguyen, l1.don, l1.cuc) == (tiet, nguyen, don, cuc), nguon


def test_truc_phu_truc_su_vi_du_co_ngay():
    # KNCM tr.in 408: tuần Giáp Tuất, Trực Phù Thiên Trụ, Trực Sử Kinh môn ở cung 8
    l1 = lap_ban_tu_thoi_diem(gio_bk("2000-06-05 21:05")).ban.cuc
    assert (l1.tuan_thu, l1.truc_phu, l1.truc_su, l1.cung_truc_su) == ("甲戌", "柱", "惊", 8)
    # TKCM tr.in 395: tuần Giáp Tuất, Trực Phù Thiên Anh, Trực Sử Cảnh môn
    l1 = lap_ban_tu_thoi_diem(gio_bk("1997-02-07 00:05")).ban.cuc
    assert (l1.tuan_thu, l1.truc_phu, l1.truc_su) == ("甲戌", "英", "景")
    # MP-LD tr.26 (Phi Bàn Tháo Bổ): Trực Phù Thiên Cầm ở cung 8, Trực Sử Trung môn ở cung 3
    b = lap_ban_tu_thoi_diem(gio_bk("2004-09-08 00:34")).ban
    assert (b.cuc.truc_phu, b.cung_can_gio, b.cuc.truc_su, b.cuc.cung_truc_su) == ("禽", 8, "中", 3)
    # MP-LD tr.25: Trực Phù Thiên Trụ ở cung 1, Trực Sử Kinh môn ở cung 6
    b = lap_ban_tu_thoi_diem(gio_bk("1997-06-07 12:34")).ban
    assert (b.cuc.truc_phu, b.cung_can_gio, b.cuc.truc_su, b.cuc.cung_truc_su) == ("柱", 1, "惊", 6)


VI_DU_38 = doc_csv("CQ_vi_du_38.csv")


@pytest.mark.parametrize("r", VI_DU_38, ids=lambda r: f"vd{r['stt']}-tr{r['trang_pdf']}")
def test_vi_du_quyen_38_CQ(r):
    """25 ví dụ quyển 38 của CQ (năm 1853–1892, ngoài phạm vi de421 nên lấy tứ trụ, tiết khí như sách in).
    Ví dụ 25 (tr.pdf 270) sách không ghi tiết khí và cục của tác giả lệch Tháo Bổ: chỉ so phần sau cục."""
    from kmdg.l2_phi_ban import lap_ban
    don, cuc = r["don"], int(r["cuc"])
    if r["tiet_khi"]:
        l1 = dinh_cuc_thao_bo(r["tiet_khi"], r["ngay"], r["gio"])
        assert (l1.nguyen, l1.don, l1.cuc) == (r["nguyen"], don, cuc)
    b = lap_ban(don, cuc, r["gio"])
    assert (b.cuc.tuan_thu, b.cuc.truc_phu, b.cung_can_gio, b.cuc.truc_su, b.cuc.cung_truc_su) == \
           (r["tuan_thu"], r["truc_phu"], int(r["cung_truc_phu"]), r["truc_su"], int(r["cung_truc_su"]))


def test_vi_du_25_lech_thao_bo_duoc_ghi_nhan():
    """Ghi lại điểm lệch: Tháo Bổ ra Âm 6, tác giả CQ ghi Âm 3 (tr.pdf 270). Đã soát 05/11/2026: tác giả tính
    sai, không phải phép khác (bằng chứng: test_cq_quyen38.py, cong_cu/soat_vi_du_cq38.py). Nếu test này hỏng là
    mã hoặc dữ liệu đã đổi — phải xem lại, không tự sửa cho khớp."""
    r = [x for x in VI_DU_38 if x["trang_pdf"] == "270"][0]
    assert r["ghi_chu"] and int(r["cuc"]) == 3
    assert dinh_cuc_thao_bo("寒露", r["ngay"], r["gio"]).cuc == 6


def test_phep_khac_chua_lap_trinh():
    with pytest.raises(ChuaHoTro):
        dinh_cuc("tri_nhuan", "冬至", "甲子", "甲子")


# ---------------------------------------------------------------- nhánh Chuyển Bàn (KE_HOACH_L2_CHUYEN_BAN mục 6)

def test_chuyen_ban_tuan_thu_o_5_la_cam_va_tu_mon():
    """L1-TP-04, L2-KG-04 (TKCM tr.pdf 116–117 [in 96–97], 246): tuần thủ ở Trung 5 → Trực Phù 禽, Trực Sử 死;
    Phi Bàn giữ 禽 / 中 (L1-TT-06). Ví dụ TKCM tr.pdf 117: Âm 8 giờ 戊戌 tuần 甲午, 「值使死门午时在五宫」."""
    cb, pb = tham_so_cuc("阴", 8, "戊戌", co_che="chuyen_ban"), tham_so_cuc("阴", 8, "戊戌")
    assert (cb.cung_tuan_thu, cb.truc_phu, cb.truc_su) == (5, "禽", "死")
    assert (pb.cung_tuan_thu, pb.truc_phu, pb.truc_su) == (5, "禽", "中")
    assert cb.cung_truc_su == pb.cung_truc_su == 1  # đếm từ cung 5, âm độn lùi 4 bước: 5→4→3→2→1


def test_chuyen_ban_l1_chi_khac_ten_mon_truc_su():
    """1.080 bàn: mọi trường L1 trùng Phi Bàn, trừ tên môn Trực Sử (8 môn; cung 5 → 死). Mặc định co_che là Phi Bàn."""
    from dataclasses import replace as thay
    khac = 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for gio in LUC_THAP:
                cb, pb = tham_so_cuc(don, cuc, gio, co_che="chuyen_ban"), tham_so_cuc(don, cuc, gio)
                assert pb == tham_so_cuc(don, cuc, gio, co_che="phi_ban")
                assert thay(cb, truc_su="") == thay(pb, truc_su="")
                assert cb.truc_su == ("死" if pb.truc_su == "中" else pb.truc_su) and cb.truc_su in "休生伤杜景死惊开"
                khac += cb != pb
    assert khac == 120


def test_chuyen_ban_dinh_cuc_thao_bo_cung_cuc():
    for tiet, ngay, gio in (("芒种", "癸酉", "丁巳"), ("立秋", "丙子", "戊戌"), ("冬至", "乙丑", "丁丑")):
        cb, pb = dinh_cuc("thao_bo", tiet, ngay, gio, co_che="chuyen_ban"), dinh_cuc("thao_bo", tiet, ngay, gio)
        assert (cb.don, cb.cuc, cb.nguyen, cb.phu_dau) == (pb.don, pb.cuc, pb.nguyen, pb.phu_dau)
    with pytest.raises(ChuaHoTro, match="Chuyển Bàn"):
        dinh_cuc("tri_nhuan", "芒种", "癸酉", "丁巳", co_che="chuyen_ban")

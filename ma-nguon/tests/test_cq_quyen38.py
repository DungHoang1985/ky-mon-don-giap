# -*- coding: utf-8 -*-
"""25 ví dụ quyển 38 của CQ (1853–1892) với tiết khí tính độc lập (PyEphem, vì ngoài phạm vi de421).

Kết luận soát 05/11/2026 (BAN_GIAO): tác giả dùng Tháo Bổ — khớp 24/24; ví dụ 25 (tr.pdf 270) tác giả tính sai.
"""
from datetime import timedelta

import pytest
from conftest import doc_csv, gio_bk

from cong_cu.soat_vi_du_cq38 import KET_LUAN, cuc_thuong_nguyen_am_don, gia_thuyet, thoi_diem, tiet_khi_tai
from kmdg.l1_cuc import dinh_cuc_thao_bo

VI_DU = doc_csv("CQ_vi_du_38.csv")
CO_TIET = [r for r in VI_DU if r["tiet_khi"]]  # 24 ví dụ phần mềm có ghi tiết khí (trừ vd 25)


@pytest.mark.parametrize("r", doc_csv("HKO_tiet_khi_2013_2016.csv"), ids=lambda r: r["thoi_khac_utc8"])
def test_pyephem_khop_dai_thien_van_hk(r):
    """PyEphem đủ chính xác để dùng cho thế kỷ 19: lệch ≤ 60 giây so 48 mốc Đài Thiên văn HK."""
    b = gio_bk(r["thoi_khac_utc8"])
    ten, bat_dau, _ = tiet_khi_tai(b + timedelta(minutes=2))
    assert ten == r["tiet_khi"] and abs((bat_dau - b).total_seconds()) <= 60


@pytest.mark.parametrize("r", CO_TIET, ids=lambda r: f"vd{r['stt']}-tr{r['trang_pdf']}")
def test_tiet_khi_tinh_khop_phan_mem(r):
    """Tiết khí phần mềm Lưu Kim Lượng ghi = tiết tính độc lập. Vd 2 cách Hạ Chí 34 phút (phút trong sách chọn
    tùy ý, tr.pdf 246) nhưng vẫn trước giao tiết."""
    assert tiet_khi_tai(thoi_diem(r))[0] == r["tiet_khi"]


@pytest.mark.parametrize("r", CO_TIET, ids=lambda r: f"vd{r['stt']}-tr{r['trang_pdf']}")
def test_thao_bo_tu_tiet_tinh_ra_cuc_tac_gia(r):
    """Cục tác giả ghi trong lời luận (= cục phần mềm, đã đối chiếu 25/25) ra được từ tiết tính độc lập + Tháo Bổ."""
    l1 = dinh_cuc_thao_bo(tiet_khi_tai(thoi_diem(r))[0], r["ngay"], r["gio"])
    assert (l1.don, l1.cuc) == (r["don"], int(r["cuc"]))


def test_vi_du_25_tac_gia_tinh_sai():
    """Vd 25: 17/10/1880 giờ Dần thuộc Hàn Lộ, ngày 己卯 là thượng nguyên → Âm 6; tác giả ghi Âm 3. Không phép
    định cục theo phù đầu nào ra Âm 3 cho ngày thượng nguyên, vì thượng nguyên âm độn không có cục 3."""
    r = [x for x in VI_DU if x["trang_pdf"] == "270"][0]
    assert tiet_khi_tai(thoi_diem(r))[0] == "寒露"
    assert dinh_cuc_thao_bo("寒露", r["ngay"], r["gio"]).cuc == 6 and int(r["cuc"]) == 3
    assert 3 not in cuc_thuong_nguyen_am_don()
    assert 270 in KET_LUAN


def test_gia_thuyet_khac_deu_trai_tac_gia():
    """Giả thuyết nào giải được vd 25 cũng làm sai ít nhất một ví dụ khác; chỉ Tháo Bổ khớp mọi ví dụ còn lại."""
    khop, vd25 = {}, {}
    for r in VI_DU:
        for ten, v in gia_thuyet(r).items():
            dung = v == (r["don"], int(r["cuc"]))
            if r["trang_pdf"] == "270":
                vd25[ten] = dung
            else:
                khop.setdefault(ten, []).append(dung)
    assert len(khop["Tháo Bổ"]) == 24 and all(khop["Tháo Bổ"]) and not vd25["Tháo Bổ"]
    for ten, dung in vd25.items():
        if dung:
            assert not all(khop[ten]), ten

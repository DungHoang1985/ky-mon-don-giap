# -*- coding: utf-8 -*-
"""T9 — biến thể là tham số có tên, giá trị khớp quy-tac/bien_the.csv, và thực sự đổi kết quả khi đổi giá trị."""
import re

import pytest
from conftest import QUY_TAC, doc_csv, gio_bk

from kmdg.bien_the import BIEN_THE, ThamSo
from kmdg.l0_lich import tu_tru
from kmdg.loi import ChuaHoTro
from kmdg.l2_phi_ban import lap_ban

BANG = {r["ma"]: r for r in doc_csv("bien_the.csv", QUY_TAC)}
MA_SACH = ("TKCM", "CQ", "MP-LD", "MP-TXL", "MP-CB", "KNCM", "DGDN", "BTDT", "KHUNG")


def doan_gia_tri(chu: str, ma: str) -> str:
    """Đoạn chữ của giá trị (ma) trong cột gia_tri của bien_the.csv."""
    m = re.search(rf"\({ma}\)(.*?)(?=\([a-z]\)|$)", chu, re.S)
    return m.group(1) if m else ""


@pytest.mark.parametrize("ma", sorted(BIEN_THE))
def test_bien_the_khop_bang(ma):
    b = BIEN_THE[ma]
    assert ma in BANG, f"{ma} chưa có trong bien_the.csv"
    chu = BANG[ma]["gia_tri"]
    for chu_cai, gt in b.gia_tri.items():
        assert f"({chu_cai})" in chu, f"{ma} ({chu_cai}) không có trong bien_the.csv"
        assert any(s in gt.nguon for s in MA_SACH), f"{ma} ({chu_cai}) thiếu nguồn sách"
    if len(b.gia_tri) > 1:
        doan = doan_gia_tri(chu, b.mac_dinh)
        assert "mặc định" in doan or "đã quyết" in doan, f"{ma}: bien_the.csv không ghi ({b.mac_dinh}) là mặc định"


def test_gia_tri_khong_co_bi_chan():
    with pytest.raises(ValueError):
        ThamSo(V5="c")


def test_khac_mac_dinh():
    assert ThamSo().khac_mac_dinh() == {}
    assert ThamSo(V17="b").khac_mac_dinh() == {"V17": "b"}


# Đổi giá trị biến thể phải đổi kết quả (chứng tỏ thuật toán đọc tham số, không viết cứng)
def test_V5_doi_ngay_luc_23h():
    t = gio_bk("2000-06-19 23:30")
    assert (tu_tru(t, ThamSo(V5="a")).ngay, tu_tru(t, ThamSo(V5="a")).gio) == ("己酉", "甲子")
    # V5 (b) (00:00) đã khóa 15/11/2026 (LICH-a): trước đó ra (戊申, 壬子), trái sách (KNCM-113: 己酉日甲子时)
    with pytest.raises(ChuaHoTro, match="V5"):
        tu_tru(t, ThamSo(V5="b"))


def test_V6_doi_gio():
    t = gio_bk("2016-06-01 10:59")
    assert tu_tru(t).gio[1] == "巳"
    # Thượng Hải ~121,5°Đ: giờ địa phương trung bình sớm hơn giờ Bắc Kinh 6 phút → sang giờ Ngọ
    assert tu_tru(t, ThamSo(V6="b"), kinh_do=121.5).gio[1] == "午"
    with pytest.raises(ValueError):
        tu_tru(t, ThamSo(V6="b"))


def test_V17_doi_chieu_sao_am_don():
    a, b = lap_ban("阴", 3, "丁卯"), lap_ban("阴", 3, "丁卯", ThamSo(V17="b"))
    assert a.cung_can_gio == b.cung_can_gio and a[a.cung_can_gio].thien_sao == b[b.cung_can_gio].thien_sao
    assert [a[p].thien_sao for p in range(1, 10)] != [b[p].thien_sao for p in range(1, 10)]
    assert [lap_ban("阳", 3, "丁卯")[p].thien_sao for p in range(1, 10)] == \
           [lap_ban("阳", 3, "丁卯", ThamSo(V17="b"))[p].thien_sao for p in range(1, 10)]


def test_V13_doi_can_gio_giap():
    assert lap_ban("阳", 1, "甲戌").cung_can_gio == lap_ban("阳", 1, "甲戌").cuc.cung_tuan_thu  # phục ngâm
    assert lap_ban("阳", 1, "甲戌", ThamSo(V13="b")).cung_can_gio == 1  # Mậu ở cung 1


def test_V4_b_bao_chua_ho_tro():
    from kmdg.loi import ChuaHoTro
    with pytest.raises(ChuaHoTro):
        lap_ban("阳", 1, "乙丑", ThamSo(V4="b"))

def _lech_bang_bien_the(bang: dict) -> list:
    """Dòng bien_the.csv khác công cụ cong_cu/lap_bang_quy_tac.py (danh sách tĩnh, DINH_NGHIA_MOI) hoặc không có trong công cụ."""
    import cong_cu.lap_bang_quy_tac as L
    # mọi danh sách tĩnh BIEN_THE_* của công cụ (trừ khung): thêm danh sách mới (vd BIEN_THE_L5M, V48) không cần sửa test; danh
    # sách mà main() quên ghi thì dòng thiếu trong CSV và test này bắt
    tinh = [x for ten in sorted(vars(L)) if ten.startswith("BIEN_THE_") and ten != "BIEN_THE_KHUNG" for x in getattr(L, ten)]
    lech = []
    for m, t, g, nguon, *duyet in tinh:
        r = bang.get(m)
        if not r or (r["ten"], r["gia_tri"], r["nguon"], r["trang_thai"]) != (t, g, nguon, duyet[0] if duyet else
                                                                              "Đã duyệt 05/11/2026"):
            lech.append(m)
    for m, (t, g) in L.DINH_NGHIA_MOI.items():
        if m in bang and (bang[m]["ten"], bang[m]["gia_tri"]) != (t, g):
            lech.append(m)
    co = {x[0] for x in tinh} | set(L.DINH_NGHIA_MOI) | {x[0] for x in L.BIEN_THE_KHUNG}
    lech += [m for m in bang if int(m[1:]) >= 26 and m not in co]  # V10–V25 còn lại sinh từ bản gom 04/11
    return lech


def test_bien_the_csv_sinh_lai_duoc():
    """bien_the.csv phải đúng bằng công cụ lap_bang_quy_tac.py: thêm / sửa tay dòng CSV thì chạy lại công cụ sẽ mất
    (lượt 0c 06/12/2026 thấy V33 phần phạm vi và V46 đã bị sửa tay ở lượt 4a, 4b). Ca cố ý sai: sửa tay một ô, thêm một dòng."""
    assert _lech_bang_bien_the(BANG) == [], "bien_the.csv lệch công cụ: sửa cong_cu/lap_bang_quy_tac.py rồi chạy lại"
    sai = {**BANG, "V44": {**BANG["V44"], "gia_tri": "sửa tay"}, "V99": {**BANG["V44"], "ma": "V99"}}
    assert _lech_bang_bien_the(sai) == ["V44", "V99"]

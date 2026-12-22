# -*- coding: utf-8 -*-
"""Cặp câu ngược nghĩa cùng áp trên một bàn (L5 dụng thần CQ), cách "khai tay + máy gợi ý" (anh Dũng duyệt 08/11/2026).

Khai tay: trường `cap_nguoc` của mục trong MUC. Máy gợi ý và quét: cong_cu/dem_cap_nguoc.py (1.080 bàn × 3 bộ trụ
× 2 bộ việc × việc đổi vai × hướng 1–9). Test hỏng khi:
- một cặp (khai hoặc máy gợi ý, trừ cặp đã duyệt 'khong_nguoc') cùng áp trên ≥ 1 bàn mà chưa ghi tên
  (trạng thái 'L-2' hoặc 'cho_duyet');
- một cặp ghi tên 'L-2' / 'cho_duyet' mà không còn cùng áp (sửa xong thì đổi trạng thái, không để tên thừa).
Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1): 16 cặp L-2 → 13 'nguoc_cho_sua' (còn cùng áp), 3 'nguoc' (0 bàn).
L-2b 08/11/2026 (anh Dũng duyệt, bao-cao/PHUONG_AN_L2b_2026-11-08.md): 24 cặp còn cùng áp → 14 'uu_tien', 7 'ket_hop',
1 'nguoc' (về 0 bàn), 2 'khong_nguoc'; không còn cặp chờ phương án. Hành vi luận đoán: tests/test_l5_l2b.py.
"""
import pytest

from cong_cu.dem_cap_nguoc import (CHO_SUA, CUNG_AP_DUOC, TRANG_THAI, cuc_tinh, goi_y, ket_qua, ket_qua_sau_uu_tien,
                                   khai, kiem, kiem_sau)
from kmdg.l5_dung_than import MUC

# 16 cặp L-2 (bao-cao/PHUONG_AN_L2_2026-11-08.md). Số bàn sau sửa L-2 (= cột PA1) là lịch sử: CY-03/02 997, CY-03/04 989,
# HN 168, NC 120… — sau L-2b xem SAU_L2B.
SAU_L2 = {
    ("DT-CY", "DT-CY-03", "DT-CY-02"): 997, ("DT-CY", "DT-CY-03", "DT-CY-04"): 989, ("DT-DM", "DT-DM-02", "DT-DM-03"): 277,
    ("DT-JY", "DT-JY-07", "DT-JY-08"): 272, ("DT-QD", "DT-QD-02", "DT-QD-04"): 228, ("DT-QD", "DT-QD-01", "DT-QD-04"): 173,
    ("DT-HN", "DT-HN-01", "DT-HN-02"): 168, ("DT-DM", "DT-DM-01", "DT-DM-03"): 157, ("DT-SF", "DT-SF-03", "DT-SF-04"): 137,
    ("DT-NC", "DT-NC-01", "DT-NC-02"): 120, ("DT-SW", "DT-SW-01", "DT-SW-03"): 90, ("DT-SF", "DT-SF-01", "DT-SF-04"): 25,
    ("DT-LY", "DT-LY-01", "DT-LY-03"): 10,
    ("DT-DL", "DT-DL-05", "DT-DL-07"): 0, ("DT-QD", "DT-QD-01", "DT-QD-03"): 0, ("DT-QD", "DT-QD-02", "DT-QD-03"): 0,
}


def test_khai_hop_le():
    """Mỗi cặp khai: hai câu khác nhau, cùng thuộc mục; trạng thái có tên; có ghi chú; không khai trùng (kể cả đảo)."""
    da = set()
    for m in MUC.values():
        ma = {c.ma for c in m.cau}
        for a, b, tt, gc in m.cap_nguoc:
            assert a != b and a in ma and b in ma, (m.ma, a, b)
            assert tt in TRANG_THAI and gc, (m.ma, a, b)
            assert frozenset((a, b)) not in da, (a, b)
            da.add(frozenset((a, b)))


@pytest.mark.parametrize("loi,chu,ky_vong", [
    ("相生合则成", "成", "+"), ("两相刑克则不成", "成", "-"), ("主不能成，成亦不利", "成", "-"),
    ("逢格必获", "获", "+"), ("必不能获", "获", "-"), ("不格不获", "获", "-"),
    ("其女必肯嫁", "肯", "+"), ("不肯嫁", "肯", "-"),
    ("吉", "吉", "+"), ("凶", "吉", "-"), ("则不吉", "吉", "-"), ("不为大吉", "吉", "-"),
    ("得", "得", "+"), ("不可得", "得", "-"), ("媒向女家", "得", None),
])
def test_cuc_tinh(loi, chu, ky_vong):
    assert cuc_tinh(loi, chu) == ky_vong


def test_may_goi_y_tim_duoc_cap_da_biet():
    """Máy tự tìm được HN-01/02 (成), NC-01/02 (肯), NB-02/03 và NB-02/06 (获); CY-03/04 (得 / 凶) phải khai tay."""
    g = goi_y()
    for k in [("DT-HN", "DT-HN-01", "DT-HN-02"), ("DT-NC", "DT-NC-01", "DT-NC-02"),
              ("DT-NB", "DT-NB-02", "DT-NB-03"), ("DT-NB", "DT-NB-02", "DT-NB-06")]:
        assert k in g, k
    assert ("DT-CY", "DT-CY-03", "DT-CY-04") not in g and ("DT-CY", "DT-CY-03", "DT-CY-04") in khai()


# Sau L-2b 08/11/2026 (đo bằng cong_cu/dem_cap_nguoc.py trên mã đã sửa): (trạng thái, bàn cùng áp theo từng câu,
# bàn cùng áp sau ưu tiên L5-QU-15). 2 cặp nhóm 6 (SL-02/04, FM-05/04) thành 'khong_nguoc', không đếm.
# Đo lại 11/12/2026 (phiên 32, V30 theo chữ sách): trạng thái 24 cặp không đổi; số bàn đổi ở JY-07/08 272→314, QD-01/04 173→203,
# QD-02/04 228→258, SF-01/04 25→28, SF-03/04 137→167, SW-01/03 90→82 (vai 日干 trơn nay là can ngày lập bàn tru:日) và CY-03/04
# 83→89 (年命 / 日干 nay là can năm sinh / ngày sinh — phép quét nhập cả hai, cong_cu/quet_1080.nguoi_quet; năm sinh đổi theo cục).
SAU_L2B = {
    ("DT-BD", "DT-BD-02", "DT-BD-08"): ("uu_tien", 73, 0), ("DT-BH", "DT-BH-02", "DT-BH-14"): ("uu_tien", 73, 0),
    ("DT-CY", "DT-CY-03", "DT-CY-04"): ("ket_hop", 89, 89), ("DT-CY", "DT-CY-03", "DT-CY-02"): ("nguoc", 0, 0),
    ("DT-DM", "DT-DM-01", "DT-DM-03"): ("uu_tien", 157, 0), ("DT-DM", "DT-DM-02", "DT-DM-03"): ("uu_tien", 277, 0),
    ("DT-HN", "DT-HN-01", "DT-HN-02"): ("ket_hop", 168, 168), ("DT-JY", "DT-JY-07", "DT-JY-08"): ("uu_tien", 314, 0),
    ("DT-LY", "DT-LY-01", "DT-LY-03"): ("uu_tien", 3, 0), ("DT-NB", "DT-NB-02", "DT-NB-06"): ("uu_tien", 334, 0),
    ("DT-NC", "DT-NC-01", "DT-NC-02"): ("ket_hop", 120, 120), ("DT-QD", "DT-QD-01", "DT-QD-04"): ("uu_tien", 203, 0),
    ("DT-QD", "DT-QD-02", "DT-QD-04"): ("uu_tien", 258, 0), ("DT-QM", "DT-QM-01", "DT-QM-02"): ("ket_hop", 54, 37),
    ("DT-QM", "DT-QM-01", "DT-QM-08"): ("uu_tien", 179, 0), ("DT-QN", "DT-QN-01", "DT-QN-02"): ("ket_hop", 181, 181),
    ("DT-SF", "DT-SF-01", "DT-SF-04"): ("uu_tien", 28, 0), ("DT-SF", "DT-SF-03", "DT-SF-04"): ("uu_tien", 167, 0),
    ("DT-SL", "DT-SL-01", "DT-SL-04"): ("uu_tien", 12, 0), ("DT-SW", "DT-SW-01", "DT-SW-03"): ("uu_tien", 82, 0),
    ("DT-YS", "DT-YS-05", "DT-YS-03"): ("ket_hop", 14, 14), ("DT-YX", "DT-YX-03", "DT-YX-04"): ("ket_hop", 185, 185),
}


def test_cap_l2_da_doi_trang_thai_sau_sua():
    """Sau sửa L-2 không còn cặp trạng thái 'L-2'; 16 cặp L-2 giữ ghi chú lịch sử 「sửa L-2 08/11/2026」."""
    kh = khai()
    assert not [k for k, v in kh.items() if v[0] == "L-2"]
    for k in SAU_L2:
        assert "sửa L-2 08/11/2026" in kh[k][1], k


@pytest.mark.slow
def test_khong_co_cap_cung_ap_chua_ghi_ten():
    loi, thua = kiem(ket_qua())
    assert not loi, "cặp cùng áp chưa ghi tên: " + "; ".join(f"{x[1]} / {x[2]} ({x[6]} bàn)" for x in loi)
    assert not thua, "ghi tên mà không còn cùng áp: " + "; ".join(f"{x[1]} / {x[2]}" for x in thua)


@pytest.mark.slow
def test_l2b_trang_thai_va_so_ban():
    """24 cặp L-2b (gồm 13 cặp L-2 còn dư): trạng thái, số bàn theo từng câu và sau ưu tiên đúng số đo sau sửa."""
    kh = khai()
    n = {(x[0], x[1], x[2]): x[6] for x in ket_qua()}
    s = {(x[0], x[1], x[2]): x[6] for x in ket_qua_sau_uu_tien()}
    assert {k: (kh[k][0], n[k], s[k]) for k in SAU_L2B} == SAU_L2B
    for k in (("DT-SL", "DT-SL-02", "DT-SL-04"), ("DT-FM", "DT-FM-05", "DT-FM-04")):
        assert kh[k][0] == "khong_nguoc" and k not in n


@pytest.mark.slow
def test_khong_con_cap_cho_phuong_an_va_uu_tien_ve_0():
    """Không cặp nào còn 'L-2', 'L-2b', 'nguoc_cho_sua', 'cho_duyet'; mọi cặp 'uu_tien' sau ưu tiên 0 bàn."""
    assert not [k for k, v in khai().items() if v[0] in CHO_SUA]
    assert not kiem_sau(ket_qua_sau_uu_tien())


@pytest.mark.slow
def test_kiem_bat_duoc_cap_chua_ghi_ten():
    """Thử làm hỏng ngay trong test: đổi trạng thái cặp L-2 thành 'nguoc' → kiem báo; đổi cặp không cùng áp thành
    'cho_duyet' → kiem báo tên thừa."""
    kq = list(ket_qua())
    loi0, thua0 = kiem(kq)
    i = next(j for j, x in enumerate(kq) if x[3] in CUNG_AP_DUOC)
    j = next(j for j, x in enumerate(kq) if x[6] == 0 and x[3] not in CUNG_AP_DUOC)
    kq[i] = kq[i][:3] + ("nguoc",) + kq[i][4:]
    kq[j] = kq[j][:3] + ("cho_duyet",) + kq[j][4:]
    loi, thua = kiem(kq)
    assert {x[:3] for x in loi} - {x[:3] for x in loi0} == {kq[i][:3]}
    assert {x[:3] for x in thua} - {x[:3] for x in thua0} == {kq[j][:3]}

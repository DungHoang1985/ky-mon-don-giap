# -*- coding: utf-8 -*-
"""cong_cu/do_cau_chet.py — đo câu "không bao giờ áp" / "luôn áp" (KE_HOACH_L5C_PHI_BAN.md mục 5 bước 3; tiêu chí C6).

Test quét đủ chỉ giữ tóm tắt (số bàn mỗi câu), không giữ đối tượng LuanDoan (bài học L-2b).
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cau_chet_da_biet as DB  # noqa: E402

from cong_cu import do_cau_chet as DC  # noqa: E402
from kmdg.l5_dung_than import MUC  # noqa: E402

CAU = {c.ma: c for m in MUC.values() for c in m.cau}


# ---------- phần nhanh: phân loại, so danh sách ----------
def test_danh_sach_co_ly_do_va_ma_ton_tai():
    for ten, ds in (("CHET", DB.CHET), ("CHET_SAU_UU_TIEN", DB.CHET_SAU_UU_TIEN), ("LUON_AP", DB.LUON_AP)):
        for ma, ly_do in ds.items():
            assert ma in CAU, f"{ten}: {ma} không còn trong MUC"
            assert len(ly_do) > 20, f"{ten}: {ma} thiếu lý do"
            assert not DC.chua_ho_tro(CAU[ma]), f"{ten}: {ma} là câu chưa hỗ trợ, không ghi ở đây"


def test_phan_loai():
    ma_cht = next(c.ma for c in CAU.values() if c.dk and c.dk[0][0] == "chua_ho_tro")
    ma_ccn = next(c.ma for c in CAU.values() if c.dk and c.dk[0][0] == "chua_co_nguon")
    kq = {"DT-RS-01": (5, 5), "DT-RS-02": (0, 0), "DT-RS-03": (1080, 1080), "DT-SW-01": (10, 0),
          ma_cht: (0, 0), ma_ccn: (0, 0)}
    loai = DC.phan_loai(kq)
    assert loai["chet"] == ["DT-RS-02"]
    assert loai["luon_ap"] == ["DT-RS-03"]
    assert loai["chet_sau_uu_tien"] == ["DT-SW-01"]
    assert sorted(loai["chua_ho_tro"]) == sorted([ma_cht, ma_ccn])


def test_kiem_bao_chua_ghi_ten_va_thua():
    loai = {"chet": ["A", "B"], "chet_sau_uu_tien": [], "luon_ap": ["C"]}
    biet = {"chet": {"A": "x", "Z": "y"}, "chet_sau_uu_tien": {}, "luon_ap": {"C": "z"}}
    kq = DC.kiem(loai, biet)
    assert kq["chet"] == (["B"], ["Z"])
    assert kq["luon_ap"] == ([], [])


def test_quet_mot_phan_bat_cau_chet_da_biet():
    """Quét nhanh 2 mục trên 108 bàn: câu chết đã biết vẫn 0, câu khác của mục có áp."""
    kq = DC.quet(["DT-RS", "DT-NC"], so_bo_tru=1, ban=range(0, 1080, 10))
    assert kq["DT-RS-02"] == (0, 0) and kq["DT-NC-03"] == (0, 0)
    assert kq["DT-RS-03"][0] > 0 and kq["DT-NC-04"][0] > 0
    assert DC.main(["--muc", "DT-RS", "--bo-tru", "1"]) == 0  # quét một phần không so danh sách


# ---------- phần quét đủ (1.080 bàn × 3 bộ trụ; khoảng 2,5 phút; tính một lần) ----------
@pytest.fixture(scope="module")
def day_du():
    return {ma: (n, ns) for ma, n, ns in DC.ket_qua_day_du()}


@pytest.mark.slow
def test_quet_du_moi_cau(day_du):
    assert set(day_du) == set(CAU)
    assert all(0 <= ns <= n <= DC.TONG_BAN for n, ns in day_du.values())


@pytest.mark.slow
def test_cau_chet_luon_ap_deu_ghi_ten(day_du):
    """C6: mọi câu 'không bao giờ áp' / 'chết sau ưu tiên' / 'luôn áp' có tên trong cau_chet_da_biet.py, và ngược lại."""
    loi = DC.kiem(DC.phan_loai(day_du), DC.da_biet())
    assert all(not a and not b for a, b in loi.values()), loi


@pytest.mark.slow
def test_tom_tat(day_du):
    loai = DC.phan_loai(day_du)
    assert (len(loai["chet"]), len(loai["luon_ap"])) == (len(DB.CHET), len(DB.LUON_AP))
    assert len(loai["chua_ho_tro"]) > 0


@pytest.mark.slow
def test_ma_thoat(day_du, monkeypatch):
    assert DC.main([]) == 0
    monkeypatch.setattr(DC, "da_biet", lambda: {"chet": {}, "chet_sau_uu_tien": {}, "luon_ap": {}})
    assert DC.main([]) == 1

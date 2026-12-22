# -*- coding: utf-8 -*-
"""Bảng giao tiết sinh sẵn (kmdg/bang_giao_tiet.py, kế hoạch ghép web G0.5, D1, 07/12/2026): bảng phải bằng Skyfield + de421
từng giây; lúc chạy engine không cần Skyfield, numpy, de421 (trừ V6 c)."""
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import pytest

from kmdg import l0_lich
from kmdg.bang_giao_tiet import GIAO_TIET

MA = Path(__file__).resolve().parents[1]
MAU_NAM = (1900, 1901, 1950, 2000, 2026, 2051, 2052)


def lech_voi_skyfield(bang: dict, cac_nam) -> list:
    """Các năm mà bảng khác Skyfield (so từng giây, từng chỉ số tiết)."""
    ra = []
    for nam in cac_nam:
        sky = tuple((int((t - l0_lich._EPOCH).total_seconds()), i) for t, i in l0_lich._giao_tiet_skyfield(nam))
        if tuple(bang[nam]) != sky:
            ra.append(nam)
    return ra


def test_cau_truc_bang():
    """Đủ năm 1900–2052; mọi mốc tăng nghiêm ngặt, chỉ số tiết nối tiếp (+1 mod 24), cách nhau 14–16,5 ngày; 3.672 mốc."""
    assert sorted(GIAO_TIET) == list(range(l0_lich.NAM_LICH_TU, l0_lich.NAM_LICH_DEN + 1))
    moc = [m for nam in sorted(GIAO_TIET) for m in GIAO_TIET[nam]]
    assert len(moc) == 3672
    for (s0, i0), (s1, i1) in zip(moc, moc[1:]):
        assert i1 == (i0 + 1) % 24
        assert 14 * 86400 <= s1 - s0 <= 16.5 * 86400
    for nam, ds in GIAO_TIET.items():
        nam_dau = l0_lich._EPOCH + timedelta(seconds=ds[0][0])
        nam_cuoi = l0_lich._EPOCH + timedelta(seconds=ds[-1][0])
        assert nam_dau.year == nam_cuoi.year == nam


@pytest.mark.slow
def test_bang_bang_skyfield_mau_nam():
    """7 năm mẫu (hai biên de421, giữa thế kỷ, hiện tại) khớp Skyfield từng giây."""
    assert lech_voi_skyfield(GIAO_TIET, MAU_NAM) == []


@pytest.mark.slow
def test_so_bang_bat_duoc_lech_mot_giay():
    """Ca cố ý sai: đổi một mốc năm 2026 đi 1 giây thì phép so phải bắt được."""
    sai = dict(GIAO_TIET)
    ds = list(sai[2026])
    ds[5] = (ds[5][0] + 1, ds[5][1])
    sai[2026] = tuple(ds)
    assert lech_voi_skyfield(sai, (2026,)) == [2026]


@pytest.mark.slow
def test_bang_sinh_lai_duoc():
    """Cả 3.672 mốc: tệp bảng bằng đúng nội dung công cụ sinh từ Skyfield (~15 s)."""
    sys.path.insert(0, str(MA / "cong_cu"))
    try:
        import sinh_bang_giao_tiet
    finally:
        sys.path.remove(str(MA / "cong_cu"))
    assert (MA / "kmdg" / "bang_giao_tiet.py").read_bytes().decode("utf-8") == sinh_bang_giao_tiet.noi_dung()


def test_doc_bang_bang_ham_lich():
    assert l0_lich._giao_tiet_trong_nam(2026) == tuple(
        (l0_lich._EPOCH + timedelta(seconds=s), i) for s, i in GIAO_TIET[2026])


CHAY_KHONG_SKYFIELD = r"""
import sys, json
for ten in ("skyfield", "numpy", "jplephem"):
    sys.modules[ten] = None          # nhập là ImportError: giả lập máy không cài
from kmdg import xuat_json as X
from kmdg.loi import ChuaHoTro
T = "2026-12-07T09:30:00+07:00"
X.lap_ban_json(T); X.lap_ban_json(T, "chuyen_ban"); X.lap_ban_minh_phap_json(T)
X.lap_ban_json(T, tham_so={"V6": "b"}, kinh_do=105.8)
try:
    X.lap_ban_json(T, tham_so={"V6": "c"}, kinh_do=105.8)
    print("V6c=chay")
except ChuaHoTro as e:
    print("V6c=ChuaHoTro", "Skyfield" in str(e))
print("ok")
"""

CHAY_THIEU_DE421 = r"""
import sys
from kmdg import xuat_json as X
from kmdg.loi import ChuaHoTro
T = "2026-12-07T09:30:00+07:00"
X.lap_ban_json(T)
nap_numpy = "numpy" in sys.modules
try:
    X.lap_ban_json(T, tham_so={"V6": "c"}, kinh_do=105.8)
    print("V6c=chay")
except ChuaHoTro as e:
    print("V6c=ChuaHoTro", "de421" in str(e))
print("numpy_khi_lap_ban", nap_numpy)
"""


def _chay(ma: str, **env) -> str:
    moi = {**os.environ, "PYTHONIOENCODING": "utf-8", "OPENBLAS_NUM_THREADS": "1", **env}
    kq = subprocess.run([sys.executable, "-c", ma], cwd=MA, env=moi, capture_output=True, text=True, encoding="utf-8",
                        timeout=120)
    assert kq.returncode == 0, kq.stderr
    return kq.stdout


@pytest.mark.slow
def test_chay_khong_co_skyfield_numpy():
    """Máy không cài Skyfield, numpy: lập bàn ba cơ chế, V6 b chạy; V6 c báo ChuaHoTro tiếng Việt (không ImportError)."""
    ra = _chay(CHAY_KHONG_SKYFIELD)
    assert "V6c=ChuaHoTro True" in ra and "ok" in ra, ra


@pytest.mark.slow
def test_thieu_de421(tmp_path):
    """Có Skyfield nhưng thiếu de421: lập bàn thường chạy và không nạp numpy; V6 c báo ChuaHoTro nêu de421."""
    ra = _chay(CHAY_THIEU_DE421, KMDG_THIEN_VAN=str(tmp_path))
    assert "V6c=ChuaHoTro True" in ra and "numpy_khi_lap_ban False" in ra, ra

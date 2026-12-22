"""Kiểm bảng đo lệch nguyên lý từ dữ liệu hiện hành."""

import re
import subprocess
import sys
from operator import itemgetter
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cong_cu import do_lech_nguyen_ly as DL  # noqa: E402


@pytest.fixture(scope="module")
def du_lieu():
    return DL.doc_bang()


def _dem_t3(lech):
    return sum(so for (_, loai), so in DL.dem_lech(lech).items() if loai == DL.T3)


def test_truc_3_khop_thong_ke(du_lieu):
    vai, cuc = du_lieu
    thong_ke = DL.NL.thong_ke(vai)
    khop = re.search(r"^Trục 3 soát tay khác cực tính SD-1: (\d+) vai", thong_ke, re.MULTILINE)
    assert khop is not None
    assert _dem_t3(DL.do_lech(vai, cuc)) == int(khop[1])


def test_truc_2_chu_sach_khop_la_lech(du_lieu):
    vai, cuc = du_lieu
    khoa = itemgetter(*DL.KHOA)
    mong_doi = {khoa(r) for r in vai if DL.NL.la_lech(r)}
    assert mong_doi
    assert {khoa(r) for r in DL.do_lech(vai, cuc) if r["loai_lech"] == DL.T2_SACH} == mong_doi


def test_truc_3_phat_hien_dong_bi_sua(du_lieu):
    vai, cuc = du_lieu
    lech = DL.do_lech(vai, cuc)
    khoa_muc_vai = itemgetter("he", "ma_muc", "vai")
    muc_vai_da_lech = {khoa_muc_vai(r) for r in lech if r["loai_lech"] == DL.T3}
    khoa = itemgetter(*DL.KHOA)
    i, dong = next(
        (i, r) for i, r in enumerate(vai)
        if r["trang_thai"] == "soat_tay" and khoa_muc_vai(r) not in muc_vai_da_lech
        and r["t3_ben_xet"] == DL.NL.CUC_T3[cuc[khoa(r)]]
    )
    gia_tri_sai = next(gia_tri for gia_tri in DL.NL.T3 if gia_tri != dong["t3_ben_xet"])
    vai_sua = vai.copy()
    vai_sua[i] = dict(dong, t3_ben_xet=gia_tri_sai)
    assert _dem_t3(DL.do_lech(vai_sua, cuc)) == _dem_t3(lech) + 1


def test_kiem_khop_bang_da_luu():
    ket_qua = subprocess.run([sys.executable, DL.__file__, "--kiem"], capture_output=True)
    assert ket_qua.returncode == 0, (ket_qua.stdout + ket_qua.stderr).decode("utf-8")


def test_kiem_phat_hien_csv_bi_sua(tmp_path, monkeypatch):
    tep_sai = tmp_path / DL.TEP_CSV.name
    tep_sai.write_bytes(DL.TEP_CSV.read_bytes() + b"\n")
    monkeypatch.setattr(DL, "TEP_CSV", tep_sai)
    assert DL.main(["--kiem"]) == 1

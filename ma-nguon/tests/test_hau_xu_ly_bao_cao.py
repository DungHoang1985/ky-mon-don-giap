# -*- coding: utf-8 -*-
"""hau_xu_ly.py không được ghi đè BAO_CAO_CHUYEN_CHU.md không do nó sinh ra, và lượt chạy một phần sách không được
thu báo cáo còn mỗi sách đó (phiên 63, 22/12/2026). Chạy trên thư mục tạm với sách giả."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cong_cu"))
import hau_xu_ly  # noqa: E402


@pytest.fixture
def kho(tmp_path, monkeypatch):
    monkeypatch.setattr(hau_xu_ly, "RA", tmp_path)
    monkeypatch.setattr(hau_xu_ly, "SACH", {"A": "a.pdf", "B": "b.pdf"})
    for ma in ("A", "B"):
        (tmp_path / ma).mkdir()
        dong = {"trang_pdf": 1, "nguon": "lop-chu", "chu": "甲子", "tin_tb": None, "tin_min": None}
        (tmp_path / ma / f"{ma}.trang.jsonl").write_text(json.dumps(dong, ensure_ascii=False) + "\n", encoding="utf-8")
    return tmp_path


def bao_cao(kho):
    return kho / "BAO_CAO_CHUYEN_CHU.md"


def test_chay_du_ghi_roi_ghi_lai_duoc(kho):
    hau_xu_ly.main([])
    lan_1 = bao_cao(kho).read_text(encoding="utf-8")
    hau_xu_ly.main([])
    assert bao_cao(kho).read_text(encoding="utf-8") == lan_1 and "| A |" in lan_1 and "| B |" in lan_1


def test_chay_mot_sach_giu_bao_cao(kho, capsys):
    hau_xu_ly.main([])
    truoc = bao_cao(kho).read_bytes()
    hau_xu_ly.main(["--sach", "A"])
    assert bao_cao(kho).read_bytes() == truoc and str(bao_cao(kho)) in capsys.readouterr().out


@pytest.mark.parametrize("kieu", ["nguoi_viet", "sua_tay_sau_khi_sinh"])
def test_ca_co_y_sai_dung_va_khong_ghi(kho, kieu):
    if kieu == "nguoi_viet":
        bao_cao(kho).write_text("# Ghi chép của người\n", encoding="utf-8")
    else:
        hau_xu_ly.main([])
        bao_cao(kho).write_text("thêm tay\n" + bao_cao(kho).read_text(encoding="utf-8"), encoding="utf-8")
        for tep in kho.glob("*/*.md"):
            tep.unlink()
    truoc = bao_cao(kho).read_bytes()
    with pytest.raises(SystemExit) as loi:
        hau_xu_ly.main([])
    assert "BAO_CAO_CHUYEN_CHU.md" in str(loi.value)
    assert bao_cao(kho).read_bytes() == truoc and not list(kho.glob("*/*.md")), "đã ghi tệp trước khi dừng"

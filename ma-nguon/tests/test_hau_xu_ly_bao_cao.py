# -*- coding: utf-8 -*-
"""hau_xu_ly.py chỉ ghi báo cáo ra tệp của riêng nó; BAO_CAO_CHUYEN_CHU.md (tệp của người) còn nguyên từng byte sau mọi
kiểu chạy, kể cả lỗi tham số và bị ngắt giữa chừng. Chạy trên thư mục tạm với sách giả."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cong_cu"))
import hau_xu_ly  # noqa: E402

CUA_NGUOI = b"\xef\xbb\xbf# Ghi chep cua nguoi\r\nsua tay\r\n\r\n"


@pytest.fixture
def kho(tmp_path, monkeypatch):
    monkeypatch.setattr(hau_xu_ly, "RA", tmp_path)
    monkeypatch.setattr(hau_xu_ly, "SACH", {"A": "a.pdf", "B": "b.pdf"})
    for ma in ("A", "B"):
        (tmp_path / ma).mkdir()
        dong = {"trang_pdf": 1, "nguon": "lop-chu", "chu": "甲子", "tin_tb": None, "tin_min": None}
        (tmp_path / ma / f"{ma}.trang.jsonl").write_text(json.dumps(dong, ensure_ascii=False) + "\n", encoding="utf-8")
    (tmp_path / "BAO_CAO_CHUYEN_CHU.md").write_bytes(CUA_NGUOI)
    yield tmp_path
    assert (tmp_path / "BAO_CAO_CHUYEN_CHU.md").read_bytes() == CUA_NGUOI, "đã đụng tệp của người"
    assert not list(tmp_path.glob("*.tmp")), "còn tệp tạm"


def tu_dong(kho):
    return (kho / "BAO_CAO_CHUYEN_CHU.tu-dong.md").read_text(encoding="utf-8")


def test_chay_du(kho):
    hau_xu_ly.main([])
    chu = tu_dong(kho)
    assert chu.startswith("<!-- Tệp do hau_xu_ly.py sinh ra; sửa tay sẽ mất")
    assert "Sách có (2/2): A, B" in chu and "MỘT PHẦN" not in chu


def test_chay_mot_phan_ghi_ro(kho):
    hau_xu_ly.main(["--sach", "A"])
    chu = tu_dong(kho)
    assert "MỘT PHẦN" in chu and "Sách có (1/2): A" in chu and "hoặc không có dữ liệu): B" in chu


def test_thieu_du_lieu_cung_la_mot_phan(kho):
    (kho / "B" / "B.trang.jsonl").unlink()
    hau_xu_ly.main([])
    assert "MỘT PHẦN" in tu_dong(kho)


def test_ma_trung_va_co_lap_thi_gop(kho):
    hau_xu_ly.main(["--sach", "A", "B", "A", "--sach", "B"])
    chu = tu_dong(kho)
    assert "Sách có (2/2): A, B" in chu and chu.count("\n| A |") == 1


@pytest.mark.parametrize("tham_so", [["--sach", "A", "SAI"], ["--sach"], ["--sach", "A", "--sach", "SAI"]])
def test_tham_so_sai_khong_ghi_gi(kho, tham_so):
    truoc = sorted(p.relative_to(kho) for p in kho.rglob("*"))
    with pytest.raises(SystemExit) as loi:
        hau_xu_ly.main(tham_so)
    assert loi.value.code == 2 and sorted(p.relative_to(kho) for p in kho.rglob("*")) == truoc


@pytest.mark.parametrize("cho_ngat", ["xu_ly", "fsync", "replace"])
def test_bi_ngat_giua_chung(kho, monkeypatch, cho_ngat):
    hau_xu_ly.main([])
    truoc = tu_dong(kho)

    def ngat(*a, **k):
        raise KeyboardInterrupt

    monkeypatch.setattr(hau_xu_ly if cho_ngat == "xu_ly" else hau_xu_ly.os, cho_ngat, ngat)
    with pytest.raises(KeyboardInterrupt):
        hau_xu_ly.main(["--sach", "A"])
    assert tu_dong(kho) == truoc, "báo cáo cũ của script bị ghi dở"

# -*- coding: utf-8 -*-
"""Bản dịch phải còn mang các chỗ đã sửa theo ảnh sách (van-ban-sach/_dich-bu/sua_dich_theo_anh.csv, 22/12/2026).
Lý do có phép kiểm: ghép lại bản dịch từ kết quả API (doc_sach_api.py ghep dich) sẽ ghi đè và làm mất các chỗ sửa này."""
import csv
import functools
import io
from pathlib import Path

import pytest

VB = Path(__file__).resolve().parents[2] / "van-ban-sach"
BANG = VB / "_dich-bu" / "sua_dich_theo_anh.csv"
pytestmark = pytest.mark.skipif(not VB.exists(), reason="bản xuất công khai không có văn bản sách")


def _doc_bang(tep=BANG):
    # ô có nhiều dòng: checkout CRLF phải đọc ra như LF, vì bản dịch cũng được đọc với xuống dòng chuẩn hóa
    chu = tep.read_bytes().decode("utf-8").replace("\r\n", "\n")
    return list(csv.DictReader(io.StringIO(chu, newline="")))


@functools.lru_cache
def _sach(ma):
    return (VB / ma / f"{ma}.dich.md").read_text(encoding="utf-8")


def _trang(ma, p):
    t = _sach(ma)
    i = t.index(f"<!-- {ma} | trang-pdf {p} |")
    j = t.find(f"<!-- {ma} |", i + 5)
    return t[i:] if j < 0 else t[i:j]


def _loi(dong, trang):
    """Chỗ sửa bị mất: thiếu chữ mới, hoặc còn chữ cũ (trừ khi chữ cũ nằm trong chữ mới)."""
    if dong["sau"] and dong["sau"] not in trang:
        return "mất chữ đã sửa"
    if dong["truoc"] not in dong["sau"] and dong["truoc"] in trang:
        return "chữ cũ quay lại"
    return ""


def test_ban_dich_con_mang_cho_sua():
    bang = _doc_bang()
    assert bang
    assert [(d["sach"], d["trang_pdf"], d["truoc"][:40], _loi(d, _trang(d["sach"], d["trang_pdf"]))) for d in bang
            if _loi(d, _trang(d["sach"], d["trang_pdf"]))] == []


def test_bang_crlf_doc_nhu_lf(tmp_path):
    lf = BANG.read_bytes().replace(b"\r\n", b"\n")
    (tmp_path / "crlf.csv").write_bytes(lf.replace(b"\n", b"\r\n"))
    (tmp_path / "lf.csv").write_bytes(lf)
    bang = _doc_bang(tmp_path / "crlf.csv")
    assert any("\n" in d["sau"] for d in bang)      # có ô nhiều dòng thì phép kiểm mới có nghĩa
    assert bang == _doc_bang(tmp_path / "lf.csv")


def test_cot_sau_chi_co_mot_lan():
    """Cột «sau» phải neo đủ chữ để chỉ khớp đúng một chỗ trong trang (chữ ngắn như «.» thì luôn có, không kiểm được gì)."""
    assert [(d["sach"], d["trang_pdf"], d["sau"][:40]) for d in _doc_bang()
            if d["sau"] and _trang(d["sach"], d["trang_pdf"]).count(d["sau"]) != 1] == []


def test_ca_co_y_sai_bi_bat():
    """Ca cố ý sai: trả từng chỗ về chữ cũ thì phải bị báo."""
    for d in _doc_bang():
        trang = _trang(d["sach"], d["trang_pdf"])
        if d["sau"] == d["truoc"]:      # dòng «giữ nguyên»: ca sai là mất câu đang giữ
            cu = trang.replace(d["sau"], "")
        else:
            cu = trang.replace(d["sau"], d["truoc"]) if d["sau"] else trang + d["truoc"]
        assert _loi(d, cu), d

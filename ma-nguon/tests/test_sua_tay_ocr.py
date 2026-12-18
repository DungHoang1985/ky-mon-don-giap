# -*- coding: utf-8 -*-
"""Máy kiểm bảng sửa tay theo ảnh (cong_cu/hau_xu_ly.py SUA_TAY): bản chữ <sách>.sua.jsonl và <sách>.md phải mang chữ theo ảnh, không
còn chữ OCR sai ở đúng trang đó. Lý do: sửa thẳng tệp sinh ra sẽ mất khi chạy lại hậu xử lý (NL-1, 11/12/2026).

Có ca cố ý sai: một dòng SUA_TAY giả (chữ "mới" chưa có trong trang) phải bị báo.
"""
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
from hau_xu_ly import SUA_TAY, ap_sua_tay  # noqa: E402


def _trang_sua(ma):
    with open(GOC / "van-ban-sach" / ma / f"{ma}.sua.jsonl", encoding="utf-8") as f:
        return {r["trang_pdf"]: r["chu_sua"] for r in map(json.loads, f) if r}


def _trang_md(ma, tp):
    b = (GOC / "van-ban-sach" / ma / f"{ma}.md").read_text(encoding="utf-8")
    m = re.search(rf"<!-- {ma} \| trang-pdf {tp} \|[^\n]*\n(.*?)(?=\n<!-- {ma} \| trang-pdf |\Z)", b, re.S)
    return m.group(1) if m else ""


def loi_sua_tay(bang):
    loi = []
    for ma, tp, cu, moi, can_cu in bang:
        if not can_cu.strip():
            loi.append(f"{ma} tr.pdf {tp}: thiếu căn cứ")
        for ten, chu in (("sua.jsonl", _trang_sua(ma).get(tp, "")), ("md", _trang_md(ma, tp))):
            if moi not in chu:
                loi.append(f"{ma} tr.pdf {tp} {ten}: chưa có chữ theo ảnh 「{moi}」")
            if cu not in moi and cu in chu:
                loi.append(f"{ma} tr.pdf {tp} {ten}: còn chữ OCR 「{cu}」")
    return loi


def test_ban_chu_mang_chu_sua_tay():
    assert SUA_TAY and loi_sua_tay(SUA_TAY) == []


def test_ca_co_y_sai_bi_bao():
    gia = [("CQ", 65, "其提缓", "其提急", "ca giả: CQ in 「缓」, chưa sửa bản chữ")]
    loi = loi_sua_tay(gia)
    assert any("chưa có chữ theo ảnh" in x for x in loi) and any("còn chữ OCR" in x for x in loi)


def test_ap_sua_tay_dung_khi_chu_ocr_khong_con():
    """Trang đã đổi (chữ OCR không còn đúng một lần) thì hậu xử lý phải dừng, không lặng lẽ bỏ qua."""
    import pytest
    with pytest.raises(ValueError):
        ap_sua_tay("CQ", 65, "trang không có chữ cần sửa")

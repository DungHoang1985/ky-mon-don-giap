# -*- coding: utf-8 -*-
"""Chữ hiển thị không lặp kiểu «Sinh môn (Sinh môn)» (22/12/2026): nguồn viết «Sinh môn (生门)», Việt hóa đổi chữ Hán trong ngoặc
thành đúng chữ đứng trước. Quét danh mục, mọi câu Dương Bàn, mọi câu Phi Bàn có ghi chú và mọi mục ba cơ chế trên bàn thật."""
import re

import pytest

from kmdg import ten_viet as V
from kmdg import xuat_json as X
from test_ghi_chu_bien_tap import _chu_hien, _db_moi_cau, _xuat

NGOAC = re.compile(r"\(([^()]*[^\W\d_][^()]*)\)")


def _lap(x) -> set:
    """Chuỗi hiển thị có «X (X)»: phần trong ngoặc trùng trọn từ ngay trước."""
    ra = set()
    for _, s in _chu_hien(x):
        for m in NGOAC.finditer(s):
            truoc, trong = s[:m.start()].rstrip().casefold(), m.group(1).strip().casefold()
            if truoc.endswith(trong) and not truoc[:-len(trong)][-1:].isalnum():
                ra.add(s[max(0, m.start() - 30):m.end()])
    return ra


def _quet() -> set:
    lo = _lap(V.them_viet(X.danh_muc_json())) | _lap(_db_moi_cau()) | _lap(_xuat())
    for t in ("2026-11-10T09:30:00+07:00", "2025-07-01T15:00:00+07:00"):
        for lay, goi in ((X.muc_json, X.lap_luan_doan_json), (X.muc_chuyen_ban_json, X.lap_luan_doan_muc_chuyen_ban_json),
                         (X.muc_minh_phap_json, X.lap_luan_doan_muc_minh_phap_json)):
            for m in lay():
                lo |= _lap(goi(thoi_diem=t, muc=m["ma"]))
    return lo


@pytest.mark.slow
def test_khong_chuoi_hien_thi_nao_lap_trong_ngoac():
    assert sorted(_quet()) == []


def test_bo_ngoac_lap_dung_cho():
    assert V.viet("Sinh môn (生门) là dụng; Can Mậu (戊) là thần tài") == "Sinh môn là dụng; Can Mậu là thần tài"
    assert V.bo_ngoac_lap("sao Nhuế (sao Thiên Nhuế)") == "sao Nhuế (sao Thiên Nhuế)"   # không trùng thì giữ
    assert V.bo_ngoac_lap("Khảm (âm)") == "Khảm (âm)" and V.bo_ngoac_lap("Canh (anh)") == "Canh (anh)"   # trùng nửa từ: giữ
    assert V.bo_ngoac_lap("cung 2 (2)") == "cung 2 (2)"


def test_khong_bo_thi_truot(monkeypatch):
    """Ca cố ý sai: tắt bước bỏ ngoặc lặp thì phép quét danh mục phải bắt được."""
    monkeypatch.setattr(V, "bo_ngoac_lap", lambda s: s)
    lo = _lap(V.them_viet(X.danh_muc_json()))
    assert any("Sinh môn (Sinh môn)" in s for s in lo), sorted(lo)[:5]

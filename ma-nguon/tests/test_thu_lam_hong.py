# -*- coding: utf-8 -*-
"""Bảng chỗ hỏng của cong_cu/thu_lam_hong.py còn khớp mã: mỗi đoạn cũ có đúng 1 lần (sửa mã mà quên sửa bảng thì
test này báo, không đợi đến lúc chạy script). Lượt 0 có đủ 5 chỗ chặn bắt buộc của tiêu chí B9."""
from pathlib import Path

import pytest

from cong_cu.thu_lam_hong import BANG

MN = Path(__file__).resolve().parents[1]
CHO = [(bo, c) for bo, ds in BANG.items() for c in ds]


@pytest.mark.parametrize("bo,c", CHO, ids=[f"{b}-{c.ma}" for b, c in CHO])
def test_doan_cu_co_dung_mot_lan(bo, c):
    s = (MN / c.tep).read_text(encoding="utf-8")
    assert s.count(c.cu) == 1 and c.cu != c.moi
    compile(s.replace(c.cu, c.moi), c.tep, "exec")  # bản hỏng vẫn đúng cú pháp: test hỏng vì logic, không vì lỗi gõ


def test_ma_khong_trung_va_du_5_cho_b9():
    for ds in BANG.values():
        assert len({c.ma for c in ds}) == len(ds)
    assert {c.ma for c in BANG["luot0"] if c.bat_buoc} == {
        "c6-luan_doan", "c6-cach_cuc", "c6-loai-ban", "c6-bo-cach-cuc", "c7-ghep_ket_luan"}


def test_luot_dem_bo_test_kiem_bang():
    """Lượt đếm không gồm file này: trong bản chép đã làm hỏng, đoạn cũ không còn nên test_doan_cu_co_dung_mot_lan
    luôn hỏng — một test hỏng giả cho mọi chỗ (phát hiện ở L5b quyển 7, 06/11/2026)."""
    from cong_cu import thu_lam_hong as T
    assert "--ignore=tests/test_thu_lam_hong.py" in T.BO_TEST
    assert "*BO_TEST" in Path(T.__file__).read_text(encoding="utf-8")


@pytest.mark.parametrize("goc_hong, phai_chay", [(1, False), (0, True)])   # (0, True): ca đối chứng, lượt gốc sạch thì chạy đủ
def test_luot_goc_hong_thi_dung_som(monkeypatch, capsys, goc_hong, phai_chay):
    """Lượt gốc hỏng thì các lượt chưa bắt đầu bỏ qua, kết luận KHÔNG ĐẠT (chặn lỗi lặp 05/12/2026: chạy 45 phút mới biết)."""
    import cong_cu.thu_lam_hong as T
    da_chay = []
    that = T.chay

    def gia(ma, ch, goc_tam, them, dung=None):
        if ma == "goc":
            return {"ma": ma, "mo_ta": "gốc", "bat_buoc": False, "tong": 5, "hong": goc_hong, "vi_du": ["t::a"] * goc_hong}
        if dung is not None and dung.is_set():
            return that(ma, ch, goc_tam, them, dung)   # nhánh bỏ qua của hàm thật (không chép, không chạy pytest)
        da_chay.append(ma)
        return {"ma": ma, "mo_ta": ma, "bat_buoc": False, "tong": 5, "hong": 1, "vi_du": []}
    monkeypatch.setattr(T, "chay", gia)
    monkeypatch.setattr(T, "bam_du_an", lambda: {})
    ma_thoat = T.main(["--bo", "duong_ban_4a", "--song-song", "1"])
    ra = capsys.readouterr().out
    assert bool(da_chay) is phai_chay
    assert ma_thoat == (0 if phai_chay else 1)
    assert ("BỎ QUA" in ra) is not phai_chay and ("goc: ví dụ test hỏng" in ra) is not phai_chay


def test_ban_chep_tam_co_du_tep_test_doc():
    """Mọi thư mục / tệp ở gốc dự án mà test đọc qua parents[2] phải nằm trong bản chép tạm (CHEP hoặc tệp .md ở gốc) —
    thiếu GHEP_WEB_TRACH_NHAT.md làm lượt gốc hỏng 17/12/2026 (lần thứ hai, sau cong-cu-ai / bao-cao 13/11). Ca cố ý sai:
    tên "khong-chep" không thuộc hai nhóm → trượt."""
    import re
    from cong_cu.thu_lam_hong import CHEP
    co_chep = lambda ten: ten in CHEP or ("/" not in ten and ten.endswith(".md"))
    ten = {m for p in (MN / "tests").glob("*.py") for m in re.findall(r'parents\[2\] / "([^"]+)"', p.read_text(encoding="utf-8"))}
    assert ten and all(co_chep(t) for t in ten), sorted(t for t in ten if not co_chep(t))
    assert not co_chep("khong-chep")

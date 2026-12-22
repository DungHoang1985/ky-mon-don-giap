# -*- coding: utf-8 -*-
"""Bộ lọc đường dẫn máy của bản xuất công khai (cong_cu/xuat_repo_github.py). Chạy được cả trên CI: không cần văn bản sách."""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cong_cu import xuat_repo_github as X  # noqa: E402

GOC = Path(__file__).resolve().parents[2]


def test_ca_co_y_sai_duong_may():
    assert [ten for ten, dat in X.thu_duong_may() if not dat] == []


@pytest.mark.parametrize("ten", list(X.MAU_DUONG_MAY))
def test_go_tung_dang_thi_dung_ca_do_truot(ten):
    con = {t: m for t, m in X.MAU_DUONG_MAY.items() if t != ten}
    assert X.ca_duong_sai(con) == [p for p, t, _ in X.CA_DUONG_MAY if t == ten] != []


def test_tep_se_xuat_khong_co_duong_may():
    """Mọi tệp thuộc danh sách giữ (theo đường dẫn) và mẫu CI trong kho hiện tại đều sạch: bắt lỗi trước lúc xuất."""
    tep = subprocess.run(["git", "-C", str(GOC), "ls-files", "-z"], check=True, capture_output=True).stdout.decode("utf-8").split("\0")
    tep = [p for p in tep if p and X.GIU.search(p) and Path(p).suffix.lower() in X.DUOI_GIU
           and not any(m.search(p) for m, _ in X.LOAI_CUNG) and (GOC / p).is_file()]
    assert len(tep) > 200
    assert X.quet_duong_may({p: (GOC / p).read_bytes() for p in tep}) == []

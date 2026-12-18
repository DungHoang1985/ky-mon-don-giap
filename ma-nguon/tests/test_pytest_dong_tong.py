# -*- coding: utf-8 -*-
"""Chặn lỗi lặp lại (lượt L4b, lượt 5 Minh Pháp — 06/12/2026): gõ thêm -q (addopts đã có -q) làm pytest bỏ dòng tổng số test, báo cáo
mất số đếm. conftest.pytest_terminal_summary in lại dòng tổng khi -qq. Ca cố ý sai: tắt conftest (--noconftest) thì dòng phải mất."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

MA_NGUON = Path(__file__).resolve().parents[1]


def chay(*them):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *them, "tests/test_kieu_xuong_dong.py"],
                       cwd=MA_NGUON, capture_output=True, text=True, encoding="utf-8", env=env)
    return r.stdout


@pytest.mark.slow
def test_qq_van_in_dong_tong():
    assert "Tổng (in lại vì -qq):" in chay() and "passed" in chay()
    assert "Tổng (in lại vì -qq):" not in chay("--noconftest")   # ca cố ý sai: không có hook thì không có dòng

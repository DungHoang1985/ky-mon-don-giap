# -*- coding: utf-8 -*-
"""Chặn đổi kiểu xuống dòng cả tệp (CRLF ↔ LF) so với bản commit (HEAD).

Dự án lẫn tệp CRLF và tệp LF. `sed -i` của Git Bash (và một số công cụ ghi lại tệp) lặng lẽ đổi cả tệp CRLF sang LF:
git diff khi đó báo đổi mọi dòng, người duyệt không thấy chỗ sửa thật. Lỗi đã gặp ít nhất hai lần (bài học BAN_GIAO
"Công cụ, máy"; lặp lại 05/12/2026 khi sửa l5_chu_khach.py) nên chặn bằng máy. Chỉ xét tệp đã có ở HEAD và đang sửa;
tệp mới không xét. Không có git thì bỏ qua.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]


def kieu(b: bytes) -> str:
    """'crlf' / 'lf' theo đa số dòng; '' nếu không có xuống dòng."""
    crlf = b.count(b"\r\n")
    lf = b.count(b"\n") - crlf
    return "" if crlf + lf == 0 else "crlf" if crlf >= lf else "lf"


def lan(b: bytes) -> bool:
    """Tệp có cả dòng CRLF lẫn dòng LF."""
    crlf = b.count(b"\r\n")
    return 0 < crlf < b.count(b"\n")


def doi_kieu(cu: bytes, moi: bytes) -> bool:
    """Đổi kiểu cả tệp, hoặc tệp đang thuần một kiểu thành lẫn hai kiểu (lượt 0c 06/12/2026: nối đoạn CRLF vào tệp LF,
    phép so theo đa số dòng không bắt)."""
    a, b = kieu(cu), kieu(moi)
    return bool(a and b and a != b) or (not lan(cu) and lan(moi))


def _git(*tham_so) -> bytes:
    return subprocess.run(["git", *tham_so], cwd=GOC, capture_output=True, check=True).stdout


def _la_kho_git() -> bool:
    """GOC là gốc của một kho git (bản chép tạm của thu_lam_hong không có .git → bỏ qua, không tính là hỏng)."""
    if shutil.which("git") is None:
        return False
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=GOC, capture_output=True, text=True)
    return r.returncode == 0 and Path(r.stdout.strip()).resolve() == GOC.resolve()


@pytest.mark.skipif(not _la_kho_git(), reason="không ở trong kho git của dự án (vd bản chép tạm của thu_lam_hong)")
def test_khong_tep_nao_doi_kieu_xuong_dong():
    sua = [p for p in _git("diff", "HEAD", "--name-only", "--diff-filter=M", "-z").decode("utf-8").split("\0") if p]
    sai = []
    for p in sua:
        tep = GOC / p
        if tep.is_file() and doi_kieu(_git("show", f"HEAD:{p}"), tep.read_bytes()):
            sai.append(p)
    assert sai == [], ("đổi kiểu xuống dòng cả tệp (thường do sed -i) hoặc làm tệp lẫn CRLF / LF: khôi phục rồi sửa "
                       f"bằng Edit hoặc script đọc/ghi byte: {sai}")


def test_bat_duoc_doi_kieu():
    """Ca cố ý sai: tệp CRLF ghi lại thành LF (và ngược lại) phải bị bắt; sửa nội dung giữ kiểu thì không."""
    cu = b"a = 1\r\nb = 2\r\n"
    assert doi_kieu(cu, cu.replace(b"\r\n", b"\n"))
    assert doi_kieu(b"a\nb\n", b"a\r\nb\r\n")
    assert not doi_kieu(cu, b"a = 1\r\nb = 3\r\nc = 4\r\n")
    assert not doi_kieu(b"", b"x\n")
    assert doi_kieu(b"a\nb\nc\nd\n", b"a\nb\nc\nd\ne\r\n")  # tệp LF bị nối một dòng CRLF
    assert not doi_kieu(b"a\nb\nc\r\n", b"a\nb\nc\r\nd\n")  # tệp vốn đã lẫn (đa số giữ LF): không bắt thêm

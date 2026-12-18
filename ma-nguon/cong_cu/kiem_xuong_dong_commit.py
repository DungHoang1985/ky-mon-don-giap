# -*- coding: utf-8 -*-
"""Chặn lúc commit: tệp đã có ở HEAD mà bản sắp commit đổi kiểu xuống dòng cả tệp (CRLF ↔ LF) hoặc thành lẫn hai kiểu.

Vì sao: `sed -i` của Git Bash lặng lẽ đổi tệp CRLF sang LF. Lỗi đã gặp ít nhất bốn lần (bài học BAN_GIAO; lần 08/12/2026
lọt vào commit a5cbab3 vì sửa BAN_GIAO.md sau khi bộ test đã chạy, test `test_kieu_xuong_dong.py` không kịp bắt). Script
này chạy từ hook `.git/hooks/pre-commit`, so bản trong chỉ mục (staged) với HEAD, dùng chung phép so của test.

Cách dùng:
    python ma-nguon/cong_cu/kiem_xuong_dong_commit.py           # kiểm các tệp đã stage; lỗi thì thoát mã 1
    python ma-nguon/cong_cu/kiem_xuong_dong_commit.py --tu-kiem # ca cố ý sai phải bị bắt
Cài hook (một lần mỗi bản sao kho): python ma-nguon/cong_cu/kiem_xuong_dong_commit.py --cai-hook
"""
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "ma-nguon" / "tests"))
from test_kieu_xuong_dong import doi_kieu  # noqa: E402  (hàm thuần, không chạy test)

HOOK = """#!/bin/sh
# Cài bởi ma-nguon/cong_cu/kiem_xuong_dong_commit.py --cai-hook: chặn commit đổi kiểu xuống dòng cả tệp.
PY="$(git rev-parse --show-toplevel)/.venv312/Scripts/python.exe"
[ -x "$PY" ] || PY=python
PYTHONIOENCODING=utf-8 "$PY" "$(git rev-parse --show-toplevel)/ma-nguon/cong_cu/kiem_xuong_dong_commit.py"
"""


def _git(*tham_so) -> bytes:
    return subprocess.run(["git", *tham_so], cwd=GOC, capture_output=True, check=True).stdout


def tep_sai() -> list:
    co_head = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=GOC, capture_output=True).returncode == 0
    if not co_head:
        return []
    sua = [p for p in _git("diff", "--cached", "--name-only", "--diff-filter=M", "-z").decode("utf-8").split("\0") if p]
    return [p for p in sua if doi_kieu(_git("show", f"HEAD:{p}"), _git("show", f":{p}"))]


def tu_kiem() -> int:
    cu = b"a\r\nb\r\n"
    ok = doi_kieu(cu, cu.replace(b"\r\n", b"\n")) and not doi_kieu(cu, b"a\r\nc\r\n")
    print("tự kiểm:", "ĐẠT" if ok else "KHÔNG ĐẠT")
    return 0 if ok else 1


def cai_hook() -> int:
    p = GOC / ".git" / "hooks" / "pre-commit"
    if p.exists() and "kiem_xuong_dong_commit" not in p.read_text(encoding="utf-8", errors="replace"):
        print(f"Đã có hook khác ở {p}; không ghi đè.")
        return 1
    p.write_bytes(HOOK.encode("utf-8"))
    print(f"Đã cài {p}")
    return 0


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--tu-kiem" in argv:
        return tu_kiem()
    if "--cai-hook" in argv:
        return cai_hook()
    sai = tep_sai()
    if sai:
        print("CHẶN COMMIT: các tệp sau đổi kiểu xuống dòng cả tệp (thường do sed -i) hoặc thành lẫn CRLF / LF so với HEAD:")
        for p in sai:
            print("  -", p)
        print("Khôi phục kiểu cũ (script đọc/ghi byte) rồi stage lại. Sửa tệp CRLF bằng Edit, không dùng sed -i.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

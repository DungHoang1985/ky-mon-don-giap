# -*- coding: utf-8 -*-
"""Sao lưu ra ngoài máy dữ liệu không làm lại được + toàn bộ lịch sử Git (Đợt 0, audit 13/11/2026 mục C2).

Mỗi lần chạy tạo một thư mục mới <đích>/kmdg-sao-luu-<ngày giờ>/ gồm:
- du-lieu/…: bản chép các tệp, thư mục trong NGUON (giữ đường dẫn tương đối so với gốc dự án);
- kmdg.bundle: `git bundle create … --all` (toàn bộ lịch sử Git; khôi phục: `git clone kmdg.bundle ky-mon-don-giap`);
- MANIFEST.sha256: mã băm SHA-256 từng tệp đã chép.
Chép xong thì đọc lại từng tệp ở đích, so mã băm; `git bundle verify` kiểm bundle. Không xóa, không ghi đè gì ở đích
(thư mục mới mỗi lần), không ghi gì vào dự án.

Dùng:
    python ma-nguon/cong_cu/sao_luu.py --dich "E:\\sao-luu"
    python ma-nguon/cong_cu/sao_luu.py --dich "E:\\sao-luu" --kiem   # chỉ kiểm lại bản sao lưu mới nhất ở đích
Mã thoát 0 khi mọi tệp khớp mã băm và bundle hợp lệ.
"""
import argparse
import hashlib
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
# Dữ liệu không làm lại được (audit 13/11/2026 mục C2; anh Dũng chốt Đợt 0)
NGUON = (
    "quy-tac/_nhap-api/gom.jsonl",            # bản gom API (64,25 USD), đầu vào bảng L0–L2
    "quy-tac/_nhap-api/quy_tac_nhap.jsonl",   # nháp quy tắc từ API
    "bao-cao/luot-0a-dap-an-tkcm/chep",       # CSV chép tay từ ảnh TKCM (nguồn DB_L3L4_dap_an.csv)
    "bao-cao/luot-0b-dap-an-kncm/chep",       # CSV chép tay từ ảnh KNCM
    "du-lieu-kiem-thu/_chep",                 # bảng chép đáp án kiểm thử
    "ban-dich-pdf/sua_tay.csv",               # sửa tay bản dịch
)
TIEN_TO = "kmdg-sao-luu-"


def bam(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cac_tep() -> list[Path]:
    ra = []
    for s in NGUON:
        p = GOC / s
        if not p.exists():
            raise SystemExit(f"Không thấy {s}: dừng (danh sách NGUON đã cũ?)")
        ra.extend(sorted(x for x in p.rglob("*") if x.is_file()) if p.is_dir() else [p])
    return ra


def kiem(thu_muc: Path) -> bool:
    dat = True
    dong = (thu_muc / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
    for d in dong:
        h, rel = d.split("  ", 1)
        p = thu_muc / "du-lieu" / rel
        if not p.is_file() or bam(p) != h:
            print(f"SAI: {rel}")
            dat = False
    r = subprocess.run(["git", "bundle", "verify", str(thu_muc / "kmdg.bundle")], cwd=GOC, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("Bundle Git không hợp lệ:", (r.stdout + r.stderr)[-500:])
        dat = False
    print(f"{thu_muc}: {len(dong)} tệp, bundle {'hợp lệ' if r.returncode == 0 else 'LỖI'} → {'ĐẠT' if dat else 'KHÔNG ĐẠT'}")
    return dat


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--dich", required=True, help="thư mục đích ở ngoài máy (ổ ngoài, Google Drive…)")
    a.add_argument("--kiem", action="store_true", help="chỉ kiểm bản sao lưu mới nhất ở đích")
    a = a.parse_args(argv)
    dich = Path(a.dich).resolve()
    if dich == GOC or GOC in dich.parents:
        raise SystemExit(f"Đích {dich} nằm trong dự án: dừng")
    if a.kiem:
        cu = sorted(dich.glob(TIEN_TO + "*"))
        if not cu:
            raise SystemExit(f"Không có bản sao lưu nào ở {dich}")
        return 0 if kiem(cu[-1]) else 1
    moi = dich / (TIEN_TO + datetime.now().strftime("%Y%m%d-%H%M%S"))
    moi.mkdir(parents=True, exist_ok=False)
    dong = []
    for p in cac_tep():
        rel = p.relative_to(GOC).as_posix()
        q = moi / "du-lieu" / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, q)
        dong.append(f"{bam(p)}  {rel}")
    (moi / "MANIFEST.sha256").write_text("\n".join(dong) + "\n", encoding="utf-8")
    r = subprocess.run(["git", "bundle", "create", str(moi / "kmdg.bundle"), "--all"], cwd=GOC, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("Lỗi tạo bundle Git:", (r.stdout + r.stderr)[-500:])
        return 1
    return 0 if kiem(moi) else 1


if __name__ == "__main__":
    sys.exit(main())

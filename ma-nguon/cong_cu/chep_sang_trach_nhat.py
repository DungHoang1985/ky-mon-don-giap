# -*- coding: utf-8 -*-
"""Chép engine kmdg sang web Nhật trạch (kế hoạch ghép web G1, 07/12/2026; ke-hoach/KE_HOACH_GHEP_WEB.md mục G1).

    python cong_cu/chep_sang_trach_nhat.py --dich E:\\kho-web          # chép
    python cong_cu/chep_sang_trach_nhat.py --dich E:\\kho-web --thu    # chỉ in việc sẽ làm, không ghi gì
    python cong_cu/chep_sang_trach_nhat.py --dich E:\\kho-web --kiem   # báo lệch giữa bản chép và nguồn

Chép:
- mọi tệp kmdg/**/*.py (bỏ __pycache__) sang <dich>/kmdg/, đọc / ghi byte (giữ nguyên xuống dòng, mã hóa);
- xóa tệp thừa, nhưng chỉ trong <dich>/kmdg/;
- ghi <dich>/kmdg/_ban_chep.json: commit nguồn, ngày, phiên bản đầu ra, md5 từng tệp (tính sau khi đổi CRLF → LF để
  git đổi xuống dòng không làm lệch giả), md5 tổng;
- ghi <dich>/kmdg/_mau_json.json: md5 đầu ra JSON của MAU_JSON (bàn + luận của ba hệ) để test phía web chạy lại engine bản
  chép và so (G2.3: sửa một byte trong kmdg → trượt; sửa cả _ban_chep.json → mẫu vẫn trượt).
Từ chối khi: kmdg nguồn có thay đổi chưa commit; kho đích có thay đổi chưa commit; kho đích không ở nhánh main; đích không phải
kho Nhật trạch. Không commit gì ở kho đích (việc của phiên Nhật trạch). Mã thoát: 0 đạt, 1 lệch / từ chối.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]          # ma-nguon
NGUON = GOC / "kmdg"
TEP_BAN_CHEP = "_ban_chep.json"
TEP_MAU = "_mau_json.json"
TEP_RIENG = {TEP_BAN_CHEP, TEP_MAU}                 # tệp do công cụ này ghi trong <dich>/kmdg

T1 = "2026-11-10T09:30:00+07:00"
# mẫu đầu ra: (tên, lối vào trong kmdg.xuat_json, đối số). Đủ ba hệ, bàn và luận, dương / âm độn, giờ Tý, biên năm, V6 b.
MAU_JSON = [
    ("pb_ban_1", "lap_ban_json", {"thoi_diem": T1}),
    ("pb_ban_2", "lap_ban_json", {"thoi_diem": "2026-06-21T23:30:00+07:00"}),
    ("pb_ban_v6b", "lap_ban_json", {"thoi_diem": "2000-01-01T12:00:00+07:00", "tham_so": {"V6": "b"}, "kinh_do": 105.8}),
    ("pb_ban_1901", "lap_ban_json", {"thoi_diem": "1901-03-01T08:00:00+07:00"}),
    ("pb_ban_2051", "lap_ban_json", {"thoi_diem": "2051-06-01T20:00:00+07:00"}),
    ("pb_luan_tj", "lap_luan_doan_json", {"thoi_diem": T1, "muc": "DT-TJ"}),
    ("pb_luan_bj", "lap_luan_doan_json", {"thoi_diem": T1, "muc": "DT-BJ", "su_viec": ["久病"], "nien_menh": "甲子"}),
    ("pb_luan_zl", "lap_luan_doan_json", {"thoi_diem": "1990-06-21T05:10:00+07:00", "muc": "DT-ZL", "vai_ta": "主"}),
    ("cb_ban_1", "lap_ban_json", {"thoi_diem": T1, "co_che": "chuyen_ban"}),
    ("cb_ban_2", "lap_ban_json", {"thoi_diem": "2025-02-03T23:45:00+07:00", "co_che": "chuyen_ban"}),
    ("cb_ban_v6b", "lap_ban_json", {"thoi_diem": "1999-02-04T08:00:00+07:00", "co_che": "chuyen_ban", "tham_so": {"V6": "b"},
                                    "kinh_do": 106.7}),
    ("cb_luan_khung", "lap_luan_doan_chuyen_ban_json", {"thoi_diem": T1, "nam_menh": "甲辰"}),
    ("cb_luan_muc_ht", "lap_luan_doan_muc_chuyen_ban_json", {"thoi_diem": T1, "muc": "DB-HT"}),
    ("cb_luan_muc_2", "lap_luan_doan_muc_chuyen_ban_json", {"thoi_diem": "2026-03-15T23:10:00+07:00", "muc": "DB-HT",
                                                            "nam_menh": "丙寅"}),
    ("mp_ban_1", "lap_ban_minh_phap_json", {"thoi_diem": T1}),
    ("mp_ban_kn", "lap_ban_minh_phap_json", {"thoi_diem": "2026-06-21T23:30:00+07:00",
                                             "tham_so": {"V19": "b", "V24": "b", "V47": "b"}}),
    ("mp_ban_menh", "lap_ban_minh_phap_json", {"thoi_diem": "1930-07-07T07:07:00+07:00", "nien_menh": "庚午", "cung_dung": 4,
                                               "ten_dung": "dụng"}),
    ("mp_luan_muc_1", "lap_luan_doan_muc_minh_phap_json", {"thoi_diem": T1, "muc": None}),
    ("mp_luan_muc_2", "lap_luan_doan_muc_minh_phap_json", {"thoi_diem": "2051-12-22T03:00:00+07:00", "muc": None,
                                                            "nien_menh": "癸亥"}),
    ("pb_ban_v6c", "lap_ban_json", {"thoi_diem": "2026-11-03T12:50:00+07:00", "tham_so": {"V6": "c"}, "kinh_do": 105.852}),
    ("danh_muc", "danh_muc_json", {}),
]


def md5_tep(b: bytes) -> str:
    """md5 sau khi đổi CRLF → LF (git ở máy khác có thể đổi xuống dòng; nội dung mã thì phải y hệt)."""
    return hashlib.md5(b.replace(b"\r\n", b"\n")).hexdigest()


def md5_tong(tep: dict) -> str:
    return hashlib.md5("".join(f"{k} {tep[k]}\n" for k in sorted(tep)).encode("utf-8")).hexdigest()


def cac_tep_nguon(goc: Path = NGUON) -> dict:
    """{đường dẫn tương đối dạng a/b.py: bytes} của mọi .py trong kmdg (bỏ __pycache__)."""
    return {p.relative_to(goc).as_posix(): p.read_bytes() for p in sorted(goc.rglob("*.py")) if "__pycache__" not in p.parts}


def cac_tep_dich(kmdg_dich: Path) -> dict:
    if not kmdg_dich.is_dir():
        return {}
    return {p.relative_to(kmdg_dich).as_posix(): p.read_bytes() for p in sorted(kmdg_dich.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.name not in TEP_RIENG}


def _git(thu_muc: Path, *lenh) -> str:
    r = subprocess.run(["git", "-C", str(thu_muc), *lenh], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"KHÔNG ĐẠT: git {' '.join(lenh)} ở {thu_muc}: {r.stderr.strip()}")
    return r.stdout


def lien_ket_trong(goc: Path) -> list:
    """Symlink / junction bên trong goc (kể cả chính goc). rglob của Python 3.12 đi xuyên junction, nên có liên kết trong
    <dich>/kmdg thì bước xóa tệp thừa có thể xóa tệp thật ở ngoài kmdg (phản biện 07/12/2026) → từ chối chép."""
    if goc.is_symlink() or goc.is_junction():
        return [goc]
    if not goc.is_dir():
        return []
    ra = []
    for e in os.scandir(goc):
        if e.is_symlink() or e.is_junction():
            ra.append(Path(e.path))
        elif e.is_dir(follow_symlinks=False):
            ra.extend(lien_ket_trong(Path(e.path)))
    return ra


def kiem_kho(dich: Path, goc: Path = GOC) -> list:
    """Lý do từ chối chép (rỗng = được chép)."""
    ly_do = []
    if _git(goc, "status", "--porcelain", "--", "kmdg").strip():
        ly_do.append("kmdg nguồn có thay đổi chưa commit (commit trước để _ban_chep.json ghi đúng commit)")
    if not (dich / ".git").exists() or not (dich / "nhattrach").is_dir():
        ly_do.append(f"{dich} không phải kho Nhật trạch (thiếu .git hoặc thư mục nhattrach)")
        return ly_do
    if _git(dich, "status", "--porcelain").strip():
        ly_do.append(f"kho đích {dich} có thay đổi chưa commit")
    nhanh = _git(dich, "branch", "--show-current").strip()
    if nhanh != "main":
        ly_do.append(f"kho đích đang ở nhánh {nhanh or '(không nhánh)'}, phải ở main")
    lk = lien_ket_trong(dich / "kmdg")
    if lk:
        ly_do.append("thư mục kmdg đích có symlink / junction (bỏ trước khi chép): " + ", ".join(str(x) for x in lk[:5]))
    return ly_do


def mau_json() -> list:
    """[{ten, loi_vao, doi_so, md5}] — md5 của json.dumps(sort_keys, ensure_ascii=False) đầu ra từng mẫu."""
    if str(GOC) not in sys.path:
        sys.path.insert(0, str(GOC))
    from kmdg import xuat_json as X
    ra = []
    for ten, loi_vao, doi_so in MAU_JSON:
        ds = dict(doi_so)
        if "muc" in ds and ds["muc"] is None:                     # mục Minh Pháp đầu danh mục (mã ổn định theo danh mục)
            ds["muc"] = X.muc_minh_phap_json()[0]["ma"]
        j = getattr(X, loi_vao)(**ds)
        s = json.dumps(j, ensure_ascii=False, sort_keys=True, allow_nan=False)
        ra.append({"ten": ten, "loi_vao": loi_vao, "doi_so": ds, "md5": hashlib.md5(s.encode("utf-8")).hexdigest()})
    return ra


def ban_chep(tep: dict, commit: str) -> dict:
    if str(GOC) not in sys.path:
        sys.path.insert(0, str(GOC))
    from kmdg.xuat_json import PHIEN_BAN
    m = {k: md5_tep(v) for k, v in tep.items()}
    return {"nguon": "ky-mon-don-giap/ma-nguon/kmdg", "commit": commit, "ngay": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "phien_ban_dau_ra": PHIEN_BAN, "so_tep": len(m), "md5_tong": md5_tong(m), "tep": m}


def _ghi_json(p: Path, x) -> None:
    p.write_bytes((json.dumps(x, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


def chep(dich: Path, thu: bool = False, goc: Path = GOC) -> int:
    ly_do = kiem_kho(dich, goc)
    if ly_do:
        print("KHÔNG ĐẠT — từ chối chép:\n- " + "\n- ".join(ly_do))
        return 1
    nguon = cac_tep_nguon(goc / "kmdg")
    kmdg_dich = dich / "kmdg"
    cu = cac_tep_dich(kmdg_dich)
    moi = [k for k in nguon if k not in cu]
    doi = [k for k in nguon if k in cu and cu[k] != nguon[k]]
    thua = [k for k in cu if k not in nguon]
    print(f"Nguồn {len(nguon)} tệp → {kmdg_dich}: thêm {len(moi)}, đổi {len(doi)}, xóa {len(thua)}")
    for nhan, ds in (("thêm", moi), ("đổi", doi), ("xóa", thua)):
        for k in ds:
            print(f"  {nhan}: {k}")
    if thu:
        print("(--thu: không ghi gì)")
        return 0
    for k in thua:  # xóa trước khi ghi: trên Windows "Foo.py" thừa và "foo.py" nguồn là một tệp — ghi rồi mới xóa thì mất tệp
        (kmdg_dich / k).unlink()
    for k, b in nguon.items():
        p = kmdg_dich / k
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_bytes() != b:
            p.write_bytes(b)
    for d in sorted((x for x in kmdg_dich.rglob("*") if x.is_dir() and "__pycache__" not in x.parts), key=lambda x: -len(x.parts)):
        if d.exists() and not any(y.is_file() and "__pycache__" not in y.relative_to(d).parts for y in d.rglob("*")):
            shutil.rmtree(d)  # gói con không còn tệp mã (chỉ còn __pycache__) → bỏ cả thư mục
    commit = _git(goc, "rev-parse", "HEAD").strip()
    _ghi_json(kmdg_dich / TEP_BAN_CHEP, ban_chep(nguon, commit))
    _ghi_json(kmdg_dich / TEP_MAU, {"ghi_chu": "md5 của json.dumps(đầu ra, ensure_ascii=False, sort_keys=True) — "
                                               "cong_cu/chep_sang_trach_nhat.py ở dự án ky-mon-don-giap", "mau": mau_json()})
    print(f"ĐẠT: đã chép {len(nguon)} tệp, commit nguồn {commit[:10]}; chưa commit ở kho đích")
    return kiem(dich, goc)


def kiem(dich: Path, goc: Path = GOC) -> int:
    """So bản chép với _ban_chep.json và với nguồn hiện tại; in lệch. 0 = khớp hết."""
    kmdg_dich = dich / "kmdg"
    p = kmdg_dich / TEP_BAN_CHEP
    if not p.exists():
        print(f"KHÔNG ĐẠT: thiếu {p}")
        return 1
    bc = json.loads(p.read_bytes().decode("utf-8"))
    dich_md5 = {k: md5_tep(v) for k, v in cac_tep_dich(kmdg_dich).items()}
    nguon_md5 = {k: md5_tep(v) for k, v in cac_tep_nguon(goc / "kmdg").items()}
    lech = []
    if md5_tong(bc["tep"]) != bc["md5_tong"]:
        lech.append("_ban_chep.json: md5_tong không khớp danh sách tệp (tệp này bị sửa tay?)")
    for k in sorted(set(bc["tep"]) | set(dich_md5)):
        if k not in dich_md5:
            lech.append(f"thiếu ở đích: {k}")
        elif k not in bc["tep"]:
            lech.append(f"thừa ở đích (không có trong _ban_chep.json): {k}")
        elif dich_md5[k] != bc["tep"][k]:
            lech.append(f"đích bị sửa so với bản chép: {k}")
    for k in sorted(set(nguon_md5) | set(bc["tep"])):
        if nguon_md5.get(k) != bc["tep"].get(k):
            lech.append(f"nguồn đã đổi sau lần chép (cần chép lại): {k}")
    if lech:
        print("KHÔNG ĐẠT — lệch:\n- " + "\n- ".join(lech))
        return 1
    print(f"ĐẠT: {len(dich_md5)} tệp khớp _ban_chep.json (commit {bc['commit'][:10]}) và khớp nguồn")
    return 0


def _in_utf8() -> None:
    """In tiếng Việt được cả trên cmd / khi chuyển hướng ra tệp (bảng mã cp1252, cp437…) mà không cần PYTHONUTF8=1.

    Trước 09/12/2026 công cụ đổ UnicodeEncodeError ở dòng print đầu tiên (việc (a) phiên Nhật trạch ghi lại)."""
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")


def main(argv=None) -> int:
    _in_utf8()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dich", required=True, type=Path, help="thư mục kho web Nhật trạch, vd E:\\kho-web")
    ap.add_argument("--thu", action="store_true", help="chỉ in việc sẽ làm")
    ap.add_argument("--kiem", action="store_true", help="chỉ so bản chép với nguồn")
    a = ap.parse_args(argv)
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    return kiem(a.dich.resolve()) if a.kiem else chep(a.dich.resolve(), a.thu)


if __name__ == "__main__":
    sys.exit(main())

"""Đo lệch bảng nguyên lý (bước 3) từ hai bảng CSV hiện hành."""

import argparse
import csv
import io
import re
import subprocess
from datetime import datetime
from itertools import groupby
from operator import itemgetter

if __package__:
    from . import lap_nguyen_ly_vai as NL
else:
    import lap_nguyen_ly_vai as NL


THU_MUC = NL.GOC / "bao-cao" / "buoc-3"
TEP_CSV = THU_MUC / "bang_lech.csv"
TEP_MD = THU_MUC / "BANG_LECH.md"
KHOA = ("he", "ma_muc", "phia", "vai")
COT = ("he", "ma_muc", "phia", "vai", "loai_lech", "gia_tri_bang_vai",
       "gia_tri_so", "can_cu", "ngoai_le", "anh_chot", "ghi_chu")
T2_SACH = "t2_chu_sach"
T2_SUY = "t2_dong_suy"
T3 = "t3_sd1"
LOAI = (T2_SACH, T2_SUY, T3)
DAU_BANG = re.compile(
    r"Sinh lúc \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2} · SHA [0-9a-f]{4,40}"
)


def doc_bang():
    with NL.TEP.open(encoding="utf-8", newline="") as f:
        vai = list(csv.DictReader(f))
    with NL.TEP.with_name("cuc_tinh_vai.csv").open(encoding="utf-8", newline="") as f:
        cuc = {itemgetter(*KHOA)(r): r["cuc_tinh"] for r in csv.DictReader(f)}
    return vai, cuc


def _dong_lech(r, loai, gia_tri, so_voi, can_cu):
    ghi_chu = r["ghi_chu"]
    anh_chot = any(cum in ghi_chu for cum in ("anh Dũng chốt", "anh chốt", "Thủy Còi quyết"))
    return dict(zip(COT, (*itemgetter(*KHOA)(r), loai, gia_tri, so_voi,
                          can_cu, r["ngoai_le"], int(anh_chot), ghi_chu[:300])))


def do_lech(vai, cuc):
    lech = []
    for r in vai:
        t2, theo_ban = r["t2_chu_khach"], r["dc_theo_ky_hieu"]
        if NL.la_lech(r):
            lech.append(_dong_lech(r, T2_SACH, t2, theo_ban, r["t2_can_cu"]))
        elif r["t2_can_cu"] == "dong_suy" and {t2, theo_ban} == {"chu", "khach"}:
            lech.append(_dong_lech(r, T2_SUY, t2, theo_ban, r["t2_can_cu"]))

        if r["trang_thai"] == "soat_tay":
            theo_sd1 = NL.CUC_T3[cuc[itemgetter(*KHOA)(r)]]
            if r["t3_ben_xet"] != theo_sd1:
                lech.append(_dong_lech(r, T3, r["t3_ben_xet"], theo_sd1, r["t3_can_cu"]))
    return sorted(lech, key=itemgetter("he", "ma_muc", "vai", "phia", "loai_lech"))


def dem_lech(lech):
    nhom = {}
    for r in lech:
        khoa = (r["ma_muc"], r["vai"])
        # Trục 3 gộp hai phía có cùng cặp giá trị như NL.thong_ke.
        if r["loai_lech"] == T3:
            khoa += (r["gia_tri_so"], r["gia_tri_bang_vai"])
        nhom.setdefault((r["he"], r["loai_lech"]), set()).add(khoa)
    return {k: len(v) for k, v in nhom.items()}


def noi_dung_csv(dau_bang, lech):
    f = io.StringIO(newline="")
    f.write(dau_bang + "\n")
    ghi = csv.DictWriter(f, fieldnames=COT, lineterminator="\n")
    ghi.writeheader()
    ghi.writerows(lech)
    return f.getvalue().encode("utf-8")


def _o_md(gia_tri):
    return str(gia_tri).replace("\\", "\\\\").replace("|", "\\|").replace("\n", "<br>")


def noi_dung_md(dau_bang, lech, cac_he):
    dem = dem_lech(lech)
    dong = [
        dau_bang, "", "# Bảng đo lệch nguyên lý", "",
        "Trục 2 so chủ/khách theo di chuyển với cột theo bàn, đếm mỗi (hệ, mục, vai)",
        "một lần trong từng nhóm. Trục 3 so bên xét với giá trị quy đổi từ cực tính SD-1",
        "và gộp các phía cùng mục, vai và cặp giá trị theo cách đếm của `NL.thong_ke`.",
        "Danh sách chi tiết giữ từng phía. Cờ `anh_chot` dò cụm từ trong ghi chú đầy đủ",
        "trước khi cắt còn 300 ký tự. CSV có dòng thông tin lần sinh trước hàng tên cột.",
        "", "| Hệ | Trục 2 chữ sách | Trục 2 suy theo di chuyển | Trục 3 khác SD-1 |",
        "| --- | ---: | ---: | ---: |",
    ]
    for he in sorted(cac_he):
        so = " | ".join(str(dem.get((he, loai), 0)) for loai in LOAI)
        dong.append(f"| {he} | {so} |")
    tong = " | ".join(str(sum(dem.get((he, loai), 0) for he in cac_he)) for loai in LOAI)
    dong += [f"| **Tổng** | {tong} |", "", f"Chi tiết có {len(lech)} dòng lệch theo phía."]
    for he, theo_he in groupby(lech, key=itemgetter("he")):
        dong += ["", f"## {he}"]
        for muc, theo_muc in groupby(theo_he, key=itemgetter("ma_muc")):
            dong += ["", f"### {muc}", "",
                     "| Phía | Vai | Loại lệch | Bảng vai | So với | Căn cứ | Ngoại lệ | anh_chot | Ghi chú |",
                     "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
            for r in theo_muc:
                dong.append("| " + " | ".join(_o_md(r[c]) for c in COT[2:]) + " |")
    return ("\n".join(dong) + "\n").encode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kiem", action="store_true", help="Kiểm tra nội dung hai tệp đã sinh.")
    args = parser.parse_args(argv)
    vai, cuc = doc_bang()
    lech = do_lech(vai, cuc)
    cac_he = {r["he"] for r in vai}

    if args.kiem:
        # Giữ thông tin lần sinh đã lưu để kiểm được sau khi commit hoặc sang ngày.
        try:
            dau_bang = TEP_MD.read_bytes().partition(b"\n")[0].decode("utf-8")
        except (FileNotFoundError, UnicodeDecodeError):
            dau_bang = ""
        if not DAU_BANG.fullmatch(dau_bang):
            print(f"Thiếu hoặc sai dòng thông tin lần sinh trong {TEP_MD.name}.")
            return 1
    else:
        sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                      cwd=NL.GOC, text=True).strip()
        luc = datetime.now().astimezone().isoformat(timespec="seconds")
        dau_bang = f"Sinh lúc {luc} · SHA {sha}"
        THU_MUC.mkdir(parents=True, exist_ok=True)

    tep = {
        TEP_CSV: noi_dung_csv(dau_bang, lech),
        TEP_MD: noi_dung_md(dau_bang, lech, cac_he),
    }
    if args.kiem:
        sai = [p.name for p, du_lieu in tep.items() if not p.is_file() or p.read_bytes() != du_lieu]
        if sai:
            print("Bảng cần sinh lại: " + ", ".join(sai))
            return 1
        print("Hai tệp bảng lệch khớp dữ liệu hiện hành.")
    else:
        for p, du_lieu in tep.items():
            p.write_bytes(du_lieu)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

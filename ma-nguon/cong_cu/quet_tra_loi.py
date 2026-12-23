# -*- coding: utf-8 -*-
"""Đo và lấy mẫu khối `loi_luan.tra_loi` (thiết kế lời luận 23/12/2026 mục 5, 8). Hạt giống cố định nên lần nào cũng cùng ca.

    python cong_cu/quet_tra_loi.py [--phan i/n] [--ra tệp.json]     # đo một phần (chạy song song nhiều phần)
    python cong_cu/quet_tra_loi.py --gop a.json b.json …            # gộp số đo các phần
    python cong_cu/quet_tra_loi.py --mau 60 --ra 60-mau.md          # mẫu trước, sau (chọn ngẫu nhiên có hạt giống, chia đều ba cách)
    python cong_cu/quet_tra_loi.py … --goc <thư mục ma-nguon cũ>    # đo lời cũ của một bản mã khác

Ca: mỗi mục của hệ được gợi ý đầu cho từng việc (bỏ quân sự, vận nước, sách cổ) × 24 giờ ngẫu nhiên nửa đầu 2027, không nhập thêm.
"""
import argparse
import json
import random
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

HAT = 20271223
SO_GIO = 24
BO_VIEC = re.compile(r"Quân sự|Vận nước|sách cổ")
TU_CHUYEN_MON = re.compile(
    r"phản ngâm|phục ngâm|tam kỳ|bị hình|cửa tốt|cửa xấu|cách tốt|cách xấu|không vong|“trống”|nhập mộ|vào mộ\b|môn bức|can ngày|can giờ|"
    r"năm mệnh|trực phù|trực sử|vượng|\btướng\b|(?<!trong )\btù\b|\bhưu\b|tỷ hòa|bên chủ\b(?! động)|bên khách|dụng thần|ứng kỳ|\bcung\b", re.I)
GIO_KHAC = re.compile(r"vào một giờ khác")


def nap(goc):
    sys.path.insert(0, str(goc or Path(__file__).resolve().parents[1]))
    from kmdg import xuat_json
    xuat_json.them_viet = lambda x: x   # bước Việt hóa JSON chiếm ~85% thời gian và không đụng loi_luan, goi_y_huong (không có _viet)
    return xuat_json


def cac_ca(X):
    """[(hệ, mục, thời điểm ISO)] theo thứ tự cố định."""
    gio = random.Random(HAT)
    goc = datetime.fromisoformat("2027-01-01T00:15:00+07:00")
    ds = [(goc + timedelta(hours=gio.randrange(181 * 24))).isoformat() for _ in range(SO_GIO)]
    ra = []
    for v in X.danh_muc_json()["goi_y_phuong_phap"]["viec_hoi"]:
        if BO_VIEC.search(v["ten"]) or not v["nen_dung"]:
            continue
        he = v["nen_dung"][0]
        ra += [(he, m["ma"], t) for m in v["muc"][he] for t in ds]
    return ra


def luan(X, he, muc, t, **k):
    f = {"phi_ban": lambda: X.lap_luan_doan_json(t, muc, **k), "chuyen_ban": lambda: X.lap_luan_doan_muc_chuyen_ban_json(t, muc, **k),
         "minh_phap": lambda: X.lap_luan_doan_muc_minh_phap_json(t, muc, **k)}[he]
    return f()["luan_doan"]


def do(X, phan) -> Counter:
    i, n = phan
    so, vd = Counter(), {}

    def vi_du(k, muc, t, s):
        if len(vd.setdefault(k, [])) < 2:
            vd[k].append(f"{muc} {t[:16]}: {s[:260]}")
    for he, muc, t in cac_ca(X)[i::n]:
        ld = luan(X, he, muc, t)
        ll, gy = ld["loi_luan"], ld["goi_y_huong"]
        so["lượt"] += 1
        so[f"nghiêng {ll['nghieng']}"] += 1
        kq = " ".join(ll["ket_qua"])
        so["cũ: khuyên hỏi lại giờ khác"] += bool(GIO_KHAC.search(kq))
        so["cũ: màn chính có từ chuyên môn"] += bool(TU_CHUYEN_MON.search(kq))
        so["cũ: nói vừa nhanh vừa chậm"] += "việc nhanh" in kq and "chậm" in kq
        so["cũ: hai chiều mà không nêu hai câu ở Kết quả"] += kq.startswith("Sách có câu nói thuận và câu nói nghịch")
        so["cũ: xin hướng"] += any(c["khoa"] == "huong" for c in ll["can_nhap_them"])
        so["cũ: xin năm sinh"] += any(c["khoa"] == "nien_menh" for c in ll["can_nhap_them"])
        if "tra_loi" not in ll:
            continue
        from kmdg.tra_loi import CHUYEN_MON, TOI_DA_CHU, TU_DIEN_MAU, kiem_tra_loi, so_chu
        tl, nn = ll["tra_loi"], ll["nhin_ngay"]
        chu = so_chu(nn)
        so["nhìn ngay: tổng số chữ"] += chu
        so[f"nhìn ngay: {min(chu // 20 * 20, 100)}+ chữ"] += 1
        if chu > TOI_DA_CHU:
            so["nhìn ngay: quá 110 chữ"] += 1
            print(f"QUÁ {chu} chữ: {muc} {t[:16]}")
        so["nhìn ngay: lượt có chữ chuyên môn"] += any(CHUYEN_MON.search(e["loi"]) for e in nn)
        for e in kiem_tra_loi(ll, gy, muc):
            k = "LỖI " + re.sub(r":.*", "", e)
            so[k] += 1
            vi_du(k, muc, t, e)
        chinh = [e for e in tl if e["phan"] != "chi_tiet"]
        s = " ".join(e["loi"] for e in chinh)
        so["mới: khuyên hỏi lại giờ khác"] += bool(re.search("giờ khác", s))
        so["mới: nói vừa nhanh vừa chậm"] += "việc nhanh" in s and "tiến triển chậm" in s
        la = {m.group(0).lower() for m in TU_CHUYEN_MON.finditer(re.sub(r"\([^()]*\)", "", s))} - TU_DIEN_MAU
        so["mới: lượt có từ chuyên môn không giải nghĩa"] += bool(la)
        for w in la:
            so[f"  từ «{w}»"] += 1
            vi_du(w, muc, t, s[max(0, s.lower().find(w) - 60):])
        for k in ("huong", "nien_menh", "vai_ta"):
            so[f"mới: xin {k}"] += any(e.get("khoa") == k for e in tl)
        for e in tl:
            if e["phan"] == "muc_chac":  # đếm theo mức, bỏ phần lý do
                so[e["loi"].split(",")[0]] += 1
            if e["phan"] in ("vi_sao", "cau_thuan", "cau_nghich"):
                so["vế «vì» " + ("chưa phủ" if e["loi"].startswith("Sách ghi:") else "đã phủ")] += 1
                so[f"vế «vì» {he} " + ("chưa phủ" if e["loi"].startswith("Sách ghi:") else "đã phủ")] += 1
        if ll["nghieng"] == "chua_ro":
            so["chưa rõ, lý do " + (next((m for m in tl[0]["can_cu"] if m.startswith("LL-KA")), "sách chỉ nơi / lúc / hướng"))] += 1
        if ll["nghieng"] == "lan" and not any(e["phan"] in ("trai_chieu", "vi_sao") for e in tl):
            so["mới: trái chiều không giải thích"] += 1
    for k, ds in vd.items():
        print(k, *ds, sep="\n    ")
    return so


def mau(X, so_mau) -> str:
    from kmdg.tra_loi import NHAN_NGAY
    rd, ca = random.Random(HAT + 1), cac_ca(X)
    dong = [f"# {so_mau} mẫu lời luận trước, sau", "",
            f"Chọn ngẫu nhiên có hạt giống {HAT + 1}, chia đều ba cách lập bàn (cách ít mục thì hai cách kia lấy bù), mỗi mục tối đa hai ca. «Trước» là `ket_qua` (bỏ câu hỏi lại "
            "giờ khác theo anh Dũng 23/12/2026), «Sau» là `tra_loi`. Kết luận (nghiêng) hai bên là một.", ""]
    stt = 0
    for con, he in ((3, "minh_phap"), (2, "chuyen_ban"), (1, "phi_ban")):   # hệ ít mục xếp trước; thiếu thì hệ sau lấy bù cho đủ so_mau
        chi_tieu = (so_mau - stt) // con
        ds, dem, chon = [c for c in ca if c[0] == he], Counter(), []
        rd.shuffle(ds)
        for c in ds:
            if dem[c[1]] < 2 and len(chon) < chi_tieu:
                dem[c[1]] += 1
                chon.append(c)
        ten = {m["ma"]: m["ten_viet"] for m in X.muc_json() + X.muc_chuyen_ban_json() + X.muc_minh_phap_json()}
        for _, muc, t in chon:
            stt += 1
            ll = luan(X, he, muc, t)["loi_luan"]
            dong += [f"## {stt}. {ten[muc]} ({muc}, {he}, {t[:16].replace('T', ' ')}) — nghiêng: {ll['nghieng']}", "", "**Trước**"]
            dong += [f"- {s}" for s in ll["ket_qua"]] + ["", "**Sau, phần nhìn thấy ngay**"]
            dong += [f"- *{NHAN_NGAY.get(e['phan'], e['phan'])}*: {e['loi']} `{', '.join(e['can_cu'])}`" for e in ll["nhin_ngay"]]
            dong += ["", "**Bấm mở «Vì sao, theo sách nào»**"]
            dong += [f"- *{e['phan']}*: {e['loi']} `{', '.join(e['can_cu'])}`" for e in ll["tra_loi"]] + [""]
    return "\n".join(dong)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phan", default="0/1")
    ap.add_argument("--ra")
    ap.add_argument("--gop", nargs="+")
    ap.add_argument("--mau", type=int)
    ap.add_argument("--goc")
    a = ap.parse_args()
    if a.gop:
        so = sum((Counter(json.loads(Path(p).read_text(encoding="utf-8"))) for p in a.gop), Counter())
        for k, v in sorted(so.items()):
            print(f"{v:6d}  {k}")
        return 0
    X = nap(a.goc)
    if a.mau:
        Path(a.ra).write_text(mau(X, a.mau), encoding="utf-8", newline="\n")
        return 0
    i, n = map(int, a.phan.split("/"))
    so = do(X, (i, n))
    Path(a.ra).write_text(json.dumps(so, ensure_ascii=False), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""DX2 — dịch bù câu vắt qua ranh giới cụm dịch (rà soát hệ thống 08/11/2026, P2).

Bản dịch 5 sách (CQ, TKCM, KNCM, MP-TXL, MP-LD) được dịch qua API theo cụm 4 trang,
không chồng lấn. Câu bắt đầu ở trang cuối cụm và kết thúc ở trang đầu cụm sau
bị dịch thiếu (mỗi lần gọi AI chỉ thấy một nửa câu). Script này:

  do    : đọc danh sách cụm thật đã gửi (cong-cu-ai/ket-qua/dich/viec.jsonl), xét mọi
          ranh giới cụm; trang cuối cụm kết thúc giữa câu thì ghép câu trọn
          (phần sau dấu kết câu cuối của trang trước + phần đầu trang sau tới dấu kết câu
          đầu tiên), chữ Hán lấy theo văn bản máy hiện hành van-ban-sach/<MÃ>/<MÃ>.md
          (đã qua sửa OCR DX3). Ghi van-ban-sach/_dich-bu/cau_vat_cum.jsonl.
  chen  : chèn bản dịch bù (van-ban-sach/_dich-bu/dich_bu.jsonl, dịch trong phiên
          Claude Code, không gọi API) vào cuối trang trước trong <MÃ>.dich.md.
          Chạy lại bao nhiêu lần cũng được: khối dịch bù cũ bị gỡ trước khi chèn.
  kiem  : mọi câu vắt đã có bản dịch bù hoặc lý do bỏ; mọi bản dịch bù đã chèn đúng chỗ.

Lệnh:
    python dich_bu_cau_vat_cum.py do
    python dich_bu_cau_vat_cum.py chen
    python dich_bu_cau_vat_cum.py kiem
"""
import argparse
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
VB = GOC / "van-ban-sach"
THU = VB / "_dich-bu"
VIEC = GOC / "cong-cu-ai" / "ket-qua" / "dich" / "viec.jsonl"
TEP_CAU = THU / "cau_vat_cum.jsonl"
TEP_DICH = THU / "dich_bu.jsonl"
SACH = ["CQ", "TKCM", "KNCM", "MP-TXL", "MP-LD"]

KET_CAU = "。！？!?"
# dòng / cuối dòng kết thúc ý trọn (không vắt): dấu kết câu, dấu chấm phẩy, hai chấm dẫn sang bảng/ý mới,
# ngoặc đóng
KET_Y = KET_CAU + "；;：:」』”）)…"
TIEN_TO_KHOI = "> **Dịch bù câu vắt trang (DX2"

# đầu trang / chân trang lặp lại theo sách (không phải nội dung)
DONG_RAC = [
    r"^\d+$", r"^第\s*\d+\s*页$", r"^\[\?\]$", r"^—?\s*\d+\s*—?$",
    r"^奇门旨归卷\S*$",
    r"^(上编|下编)\s*奇门应用(技术精解|实例评析)\s*\d*$",
    r"^开悟之门\s*\d*$", r"^神奇之门\s*\d*$",
    r"^2024\s*年陈春林讲.*$",
    r"^(奇门旨归)?\s*[一二三四五六七八九十〇0]{1,4}$", r"^奇门旨归$", r"^\*+$", r"^-{3,}$", r"^\d+\s*·$", r"^·\s*\d+$",
]
CHU_RAC = [r"\s*奇门旨归卷[一二三四五六七八九十百]+\s*", r"\s*·\s*\d+\s*·\s*", r"（书眉）.*$",
           r"\s*奇门旨归\s*[一二三四五六七八九十〇0]{1,4}$"]
CHU_THICH = "①②③④⑤⑥⑦⑧⑨⑩"


def doc_jsonl(p):
    return [json.loads(d) for d in Path(p).read_text(encoding="utf-8").splitlines() if d.strip()] if Path(p).exists() else []


def trang_van_ban(ma):
    """{tr.pdf: [dòng nội dung]} từ văn bản máy hiện hành, đã bỏ đầu/chân trang."""
    t = (VB / ma / f"{ma}.md").read_text(encoding="utf-8")
    ra = {}
    for k in re.split(r"\n(?=<!-- )", t)[1:]:
        dau, *than = k.split("\n")
        m = re.search(r"trang-pdf (\d+)", dau)
        if not m:
            continue
        dong = []
        for d in than:
            d = d.strip()
            for r in CHU_RAC:
                d = re.sub(r, "", d).strip()
            if not d or any(re.fullmatch(r, d) for r in DONG_RAC):
                continue
            dong.append(d)
        ra[int(m.group(1))] = dong
    return ra


def ranh_gioi(ma):
    """[(trang cuối cụm trước, trang đầu cụm sau)] theo đúng các cụm đã gửi dịch."""
    dau = sorted(int(v["id"].rsplit("_c", 1)[1]) for v in doc_jsonl(VIEC) if v["ma"] == ma)
    return [(b - 1, b) for b in dau[1:]]


def _cat_duoi(dong):
    """Phần cuối trang sau dấu kết câu cuối cùng (có thể gồm nhiều dòng)."""
    s = "".join(dong)
    i = max(s.rfind(c) for c in KET_CAU)
    return s[i + 1:].strip()


def _cat_dau(dong, toi_da=300):
    """Phần đầu trang tới hết dấu kết câu đầu tiên; dừng trước bảng."""
    s = ""
    for d in dong:
        if d.startswith("|"):
            break
        vi_tri = [d.find(c) for c in KET_CAU if d.find(c) >= 0]
        if vi_tri:
            return s + d[:min(vi_tri) + 1]
        s += d
        if len(s) >= toi_da:
            break
    return s or (dong[0] if dong else "")


def do():
    THU.mkdir(parents=True, exist_ok=True)
    ra, dem = [], {}
    for ma in SACH:
        tv = trang_van_ban(ma)
        rg = ranh_gioi(ma)
        n = 0
        for a, b in rg:
            da, db = list(tv.get(a, [])), tv.get(b, [])
            while da and da[-1][0] in CHU_THICH:
                da.pop()  # chú thích cuối trang: câu chính văn nằm trên nó
            if not da or not db:
                continue
            cuoi = da[-1]
            if cuoi.startswith("|") or cuoi[-1] in KET_Y or any(c in cuoi for c in "│┼┘└"):
                continue  # trang kết thúc ở bảng hoặc trọn ý
            duoi, dau_sau = _cat_duoi(da), _cat_dau(db)
            if db[0].startswith("|") or not duoi:
                continue
            if "……" in duoi or "|" in duoi or duoi.startswith("["):
                continue  # mục lục, bảng, ghi chú lề: không phải câu văn
            ra.append({"id": f"{ma}_p{a:04d}", "ma": ma, "trang_truoc": a, "trang_sau": b,
                       "duoi_trang_truoc": duoi, "dau_trang_sau": dau_sau, "cau": duoi + dau_sau})
            n += 1
        dem[ma] = (len(rg), n)
    TEP_CAU.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ra), encoding="utf-8")
    for ma, (r, n) in dem.items():
        print(f"{ma}: {r} ranh giới cụm, {n} chỗ vắt câu")
    print(f"Tổng {len(ra)} chỗ -> {TEP_CAU}")


def khoi_dich_bu(x, d):
    return (f"{TIEN_TO_KHOI}, tr.pdf {x['trang_truoc']}→{x['trang_sau']}):** "
            f"「{d.get('cau') or x['cau']}」 — {d['dich'].strip()}")


def go_khoi_cu(t):
    return re.sub(r"\n\n" + re.escape(TIEN_TO_KHOI) + r"[^\n]*\n", "\n", t)


def chen():
    cau = {x["id"]: x for x in doc_jsonl(TEP_CAU)}
    dich = {d["id"]: d for d in doc_jsonl(TEP_DICH)}
    for ma in SACH:
        p = VB / ma / f"{ma}.dich.md"
        t = go_khoi_cu(p.read_text(encoding="utf-8"))
        n = 0
        for id_, x in sorted(cau.items(), key=lambda kv: -kv[1]["trang_truoc"]):
            if x["ma"] != ma or id_ not in dich or not dich[id_].get("dich"):
                continue
            moc = f"<!-- {ma} | trang-pdf {x['trang_sau']} |"
            i = t.find("\n" + moc)
            if i < 0:
                sys.exit(f"{id_}: không thấy dấu trang {moc} trong {p.name}")
            # chèn vào cuối khối trang trước, trước dòng trống ngăn trang
            j = len(t[:i].rstrip("\n"))
            t = t[:j] + "\n\n" + khoi_dich_bu(x, dich[id_]) + "\n" + t[j:]
            n += 1
        p.write_text(t, encoding="utf-8")
        print(f"{ma}: chèn {n} câu dịch bù -> {p}")


def kiem():
    cau = doc_jsonl(TEP_CAU)
    dich = {d["id"]: d for d in doc_jsonl(TEP_DICH)}
    loi = []
    for x in cau:
        d = dich.get(x["id"])
        if not d:
            loi.append(f"{x['id']}: chưa có bản dịch bù")
        elif not d.get("dich") and not d.get("bo_qua"):
            loi.append(f"{x['id']}: không có bản dịch và không có lý do bỏ")
    thua = set(dich) - {x["id"] for x in cau}
    loi += [f"{i}: có bản dịch bù nhưng không còn trong danh sách dò" for i in sorted(thua)]
    for ma in SACH:
        t = (VB / ma / f"{ma}.dich.md").read_text(encoding="utf-8")
        can = [x for x in cau if x["ma"] == ma and dich.get(x["id"], {}).get("dich")]
        for x in can:
            k = khoi_dich_bu(x, dich[x["id"]])
            i = t.find(k)
            moc = t.find(f"\n<!-- {ma} | trang-pdf {x['trang_sau']} |")
            truoc = t.rfind(f"\n<!-- {ma} | trang-pdf {x['trang_truoc']} |", 0, moc)
            if i < 0 or not (truoc < i < moc) or t.count(k) != 1:
                loi.append(f"{x['id']}: khối dịch bù thiếu, trùng hoặc sai chỗ")
        so_khoi = t.count(TIEN_TO_KHOI)
        if so_khoi != len(can):
            loi.append(f"{ma}: {so_khoi} khối dịch bù, cần {len(can)}")
    bo = sum(1 for x in cau if dich.get(x["id"], {}).get("bo_qua"))
    print(f"{len(cau)} chỗ vắt: {len(cau) - bo} dịch bù, {bo} bỏ (có lý do); {len(loi)} lỗi")
    for l in loi:
        print("  -", l)
    sys.exit(1 if loi else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["do", "chen", "kiem"])
    a = ap.parse_args()
    {"do": do, "chen": chen, "kiem": kiem}[a.lenh]()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

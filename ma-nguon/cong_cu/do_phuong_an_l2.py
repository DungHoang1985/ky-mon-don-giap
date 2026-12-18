# -*- coding: utf-8 -*-
"""Đo phương án L-2 (yếu tố can ở nhiều cung làm câu ngược nghĩa cùng áp). Chỉ đo, không sửa điều kiện câu.\n\nMỗi phương án là một cách lọc lớp cho yếu tố can không nói lớp ('can:X', 'nguoi:…', 'tru:…' không có '@'):\n  HT   hiện tại (L5-QU-01): đến 08/11/2026 thiên, ám, địa; từ sửa L-2 08/11/2026 (PA1) chỉ thiên → HT = PA1, đo lại thì PA1 đổi 0 câu\n  PA1  thiên bàn: chỉ lớp thiên (CQ ví dụ 15, tr.pdf 260 「年命日干庚同死门飞入离宫」)\n  PA2  địa bàn: chỉ lớp địa (CQ tr.pdf 28 「时干在九宫离上」, ví dụ 10 tr.pdf 255 「壬为时干…泊艮宫」)\n  PA2b can trên: thiên và ám (như 「X加Y」 L4-QU-01) — đo thêm để so\n  PA3  giữ ba lớp; cặp ngược nghĩa đã khai cùng áp → cả hai câu chuyển sang "chưa xét" (số đo = số bàn HT cùng áp)\nLọc đặt ở kmdg.l5_yeu_to.vi_tri trong lúc đo (không ghi vào mã). Cùng tổ hợp quét với cong_cu/dem_cap_nguoc.py.\n\n    python cong_cu/do_phuong_an_l2.py --md FILE\n"""
import argparse
import sys
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import kmdg.l5_yeu_to as Y  # noqa: E402
from cong_cu.dem_cap_nguoc import (CO_VIEC, TAT_CA_BAN, _can_huong, cap_can_dem, khai, loi_cua,  # noqa: E402
                                   tru_cua)
from cong_cu.quet_1080 import nguoi_quet  # noqa: E402
from kmdg.l2_phi_ban import lap_ban  # noqa: E402
from kmdg.l3_trang_thai import trang_thai  # noqa: E402
from kmdg.l4_cach_cuc import cach_cuc  # noqa: E402
from kmdg.l5_dung_than import MUC, vai_cua, xet_cau  # noqa: E402

GOC_VI_TRI = Y.vi_tri
PA = {"HT": None, "PA1": {"thiên"}, "PA2": {"địa"}, "PA2b": {"thiên", "ám"}}


@contextmanager
def loc_lop(giu):
    if giu is None:
        yield
        return

    def vi_tri(nc, yt):
        r = GOC_VI_TRI(nc, yt)
        if "@" in yt or "_tai:" in yt or not yt.startswith(("can:", "nguoi:", "tru:")):
            return r
        return tuple(v for v in r if v.lop in giu)
    Y.vi_tri = vi_tri
    try:
        yield
    finally:
        Y.vi_tri = GOC_VI_TRI


def co_can(m) -> bool:
    s = repr((m.vai, m.vai_theo_viec, [c.dk for c in m.cau]))
    return any(k in s for k in ("'can:", "'nguoi:", "'tru:", ":can:", ":nguoi:", ":tru:"))


def quet_pa(cap, so_bo_tru=3, ban=None):
    """Đo trên cùng tổ hợp với dem_cap_nguoc.quet, cho mọi mục có yếu tố can.\n    ap[pa][câu] = {bàn áp}; cung[pa][cặp] = {bàn hai câu cùng áp trong một tổ hợp};\n    doi[pa][câu] = số tổ hợp đổi loại (áp / không áp / chưa xét) so với HT; tong[câu] = số tổ hợp."""
    muc = [m for m in MUC.values() if co_can(m) or any(x[0] == m.ma for x in cap)]
    ap = {p: {} for p in PA}
    cung = {p: {x: set() for x in cap} for p in PA}
    doi = {p: {} for p in PA}
    tong = {}
    for i in (range(len(TAT_CA_BAN)) if ban is None else ban):
        b = lap_ban(*TAT_CA_BAN[i])
        for k in range(so_bo_tru):
            nam, thang, ngay, sinh = tru_cua(i, k)
            l3 = trang_thai(b, ngay, thang)
            l4 = cach_cuc(b, l3, nam, thang, ngay)
            for m in muc:
                cap_m = [x for x in cap if x[0] == m.ma]
                for sv in (CO_VIEC, frozenset()):
                    for viec_vai in ((),) + tuple((v,) for v, _, _ in m.vai_theo_viec):
                        s = sv | frozenset(viec_vai)
                        vai = vai_cua(m, s)
                        for h in (range(1, 10) if _can_huong(m) else (None,)):
                            loai_ht = {}
                            for p, giu in PA.items():
                                co = set()
                                with loc_lop(giu):
                                    nc = Y.NguCanh(b, nam, thang, ngay, nguoi_quet(sinh, b), None, l3, l4,
                                                   None, s, h)
                                    if m.chu_v29:
                                        nc.v29 = m.chu_v29
                                    for c in m.cau:
                                        lo = xet_cau(nc, c, vai)[0]
                                        if p == "HT":
                                            loai_ht[c.ma] = lo
                                            tong[c.ma] = tong.get(c.ma, 0) + 1
                                        elif lo != loai_ht[c.ma]:
                                            doi[p][c.ma] = doi[p].get(c.ma, 0) + 1
                                        if lo == "ap":
                                            co.add(c.ma)
                                            ap[p].setdefault(c.ma, set()).add(i)
                                for x in cap_m:
                                    if x[1] in co and x[2] in co:
                                        cung[p][x].add(i)
    return ap, cung, doi, tong


def bang(cap, ap, cung):
    khac = [p for p in PA if p != "HT"]
    d = ["| Mục | Cặp | Lời | Trạng thái | HT cùng áp | " + " | ".join(f"{p} cùng áp" for p in khac) +
         " | PA3 mất cả hai | Bàn áp A / B: " + " · ".join(PA) + " |", "|---" * (6 + len(khac)) + "|"]
    for x in sorted(cap):
        mm, a, b = x
        n = {p: len(cung[p][x]) for p in PA}
        apab = " · ".join(f"{len(ap[p].get(a, ()))}/{len(ap[p].get(b, ()))}" for p in PA)
        d.append(f"| {mm} | {a} / {b} | {loi_cua(a)} / {loi_cua(b)} | {cap[x][0]} | {n['HT']} | "
                 + " | ".join(str(n[p]) for p in khac) + f" | {n['HT']} | {apab} |")
    return "\n".join(d)


def bang_doi(doi, tong, ap):
    d = ["| Phương án | Câu đổi kết quả (≥1 tổ hợp) | Tổ hợp đổi / tổng | Câu áp trên ít nhất 1 bàn (HT → PA) |",
         "|---|---|---|---|"]
    tg = sum(tong.values())
    for p in PA:
        if p != "HT":
            d.append(f"| {p} | {len(doi[p])} / {len(tong)} | {sum(doi[p].values())} / {tg} | "
                     f"{len(ap['HT'])} → {len(ap[p])} |")
    return "\n".join(d)


def main():
    pa = argparse.ArgumentParser()
    pa.add_argument("--md", help="ghi bảng Markdown")
    pa.add_argument("--json", help="ghi số đo thô (JSON)")
    ar = pa.parse_args()
    cap = cap_can_dem()
    ap, cung, doi, tong = quet_pa(list(cap))
    out = bang(cap, ap, cung) + "\n\n" + bang_doi(doi, tong, ap) + "\n"
    for p in PA:
        if p != "HT":
            out += f"\nCâu đổi nhiều nhất ({p}): " + ", ".join(
                f"{k} {v}/{tong[k]}" for k, v in sorted(doi[p].items(), key=lambda t: -t[1])[:30]) + "\n"
    print(out)
    if ar.md:
        Path(ar.md).write_text(out, encoding="utf-8")
    if ar.json:
        import json
        Path(ar.json).write_text(json.dumps({
            "cap": {"|".join(x): {"trang_thai": cap[x][0], **{p: len(cung[p][x]) for p in PA}} for x in cap},
            "ap": {p: {k: len(v) for k, v in ap[p].items()} for p in PA},
            "doi": doi, "tong": tong}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Đo câu chết: số bàn áp của từng câu L5 dụng thần CQ (KE_HOACH_L5C_PHI_BAN.md mục 5 bước 3, tiêu chí C6).

Anh Dũng duyệt 08/11/2026 (kế hoạch L5c mục 8 câu 4). Bài học L-2b: đọc đúng mặt chữ vẫn có thể làm câu
"không bao giờ áp" vì cấu trúc Phi Bàn (vd 占纳宠 「乙、丁」 cả hai). Script này đo cho mọi câu, mọi lượt.

Quét như cong_cu/dem_cap_nguoc.py: 1.080 bàn × 3 bộ trụ (năm, tháng, ngày, ngày sinh) × 2 bộ việc (có / không các
việc dạng điều kiện) × mỗi việc đổi vai × hướng 1–9 (mục cần hướng). Một bàn tính là "áp" cho câu nếu có một tổ hợp
làm câu áp (xét từng câu, chưa tính ưu tiên L5-QU-15); cột "sau ưu tiên" tính sau khi bỏ câu thua.

Phân loại:
- "chưa hỗ trợ": câu có điều kiện chua_ho_tro / chua_co_nguon ở cấp ngoài (khai ChuaHoTro / ChuaCoNguon): luôn vào
  "chưa xét" (đã có test B4), không tính là chết.
- "không bao giờ áp" (câu chết): câu còn lại, 0 / 1.080 bàn áp.
- "chết sau ưu tiên": áp ở ≥ 1 bàn theo từng câu nhưng 0 bàn sau ưu tiên (luật ưu tiên thừa hoặc sai).
- "luôn áp": 1.080 / 1.080 bàn.
Danh sách câu đã biết (kèm lý do) ở tests/cau_chet_da_biet.py. Mã thoát 1 nếu có câu chết / chết sau ưu tiên / luôn
áp chưa ghi tên ở đó, hoặc câu ghi tên mà không còn ở loại đó (danh sách cũ).

    python cong_cu/do_cau_chet.py                 # in tóm tắt và các danh sách
    python cong_cu/do_cau_chet.py --tat-ca        # in thêm số bàn áp của từng câu
    python cong_cu/do_cau_chet.py --md FILE       # ghi bảng Markdown số bàn áp của từng câu
    python cong_cu/do_cau_chet.py --muc DT-HN,DT-NC --bo-tru 1   # quét nhanh vài mục
    python cong_cu/do_cau_chet.py --minh-phap      # câu L5M- của khung L5 Minh Pháp (lượt L5a, 06/12/2026)

Minh Pháp (--minh-phap): 1.080 bàn × 2 phép (鸣法, 括囊) × có / không năm mệnh × có / không cung dụng; trụ năm, tháng, ngày và
năm mệnh, cung dụng đổi theo chỉ số bàn (bước 13, 7, 11, 17, 5 — nguyên tố cùng nhau với 60). Đơn vị là câu (mã:nhãn) của
kmdg.l5_minh_phap.CAU; danh sách đã biết: CHET_MP, LUON_AP_MP trong tests/cau_chet_da_biet.py.
"""
import argparse
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cong_cu import quet_1080 as Q  # noqa: E402
from cong_cu.quet_1080 import TONG_BAN  # noqa: E402,F401  (test dùng DC.TONG_BAN)
from kmdg.l5_dung_than import MUC, cau_thua  # noqa: E402

TEP_DA_BIET = Path(__file__).resolve().parents[1] / "tests" / "cau_chet_da_biet.py"


def chua_ho_tro(c) -> bool:
    """Câu có điều kiện ChuaHoTro / ChuaCoNguon ở cấp ngoài: luôn vào "chưa xét" (đã có test B4), không tính là chết."""
    return any(d[0] in ("chua_ho_tro", "chua_co_nguon") for d in c.dk)


def quet(muc=None, so_bo_tru=3, ban=None) -> dict:
    """{mã câu: (số bàn áp theo từng câu, số bàn áp sau ưu tiên)}. muc: danh sách mã mục (mặc định mọi mục); ban: danh
    sách chỉ số bàn (mặc định 1.080). Chỉ giữ tập chỉ số bàn, không giữ đối tượng kết quả (bài học L-2b).
    Lượt quét chung ở cong_cu/quet_1080.tap_ap (Đợt 2, 13/11/2026)."""
    return tu_tap_ap(Q.tap_ap(muc, so_bo_tru, ban))


def tu_tap_ap(tap: dict) -> dict:
    """{mã câu: (số bàn áp, số bàn áp sau ưu tiên)} suy từ quet_1080.tap_ap: một bàn tính là áp cho câu nếu có một tổ
    hợp làm câu áp; "sau ưu tiên" bỏ câu thua L5-QU-15 trong từng tổ hợp."""
    ap, ap_sau = {}, {}
    for mm, theo_ban in tap.items():
        m = MUC[mm]
        for c in m.cau:
            ap[c.ma], ap_sau[c.ma] = set(), set()
        for i, cac_tap in theo_ban.items():
            for t in cac_tap:
                co = set(t)
                for ma in co:
                    ap[ma].add(i)
                for ma in co - set(cau_thua(m, co)):
                    ap_sau[ma].add(i)
    return {ma: (len(ap[ma]), len(ap_sau[ma])) for ma in ap}


@lru_cache(maxsize=None)
def ket_qua_day_du() -> tuple:
    """Quét đủ (mọi mục, 3 bộ trụ, 1.080 bàn), tính một lần, lưu theo mã băm kmdg: ((mã câu, số bàn áp, sau ưu tiên), …)."""
    kq = tu_tap_ap(Q.tap_ap_day_du())
    return tuple((ma, *kq[ma]) for ma in sorted(kq))


def phan_loai(kq, tong_ban=TONG_BAN) -> dict:
    """kq: {mã: (áp, sau ưu tiên)} → {'chua_ho_tro', 'chet', 'chet_sau_uu_tien', 'luon_ap': [mã…]}."""
    cau = {c.ma: c for m in MUC.values() for c in m.cau}
    ra = {"chua_ho_tro": [], "chet": [], "chet_sau_uu_tien": [], "luon_ap": []}
    for ma, (n, n_sau) in sorted(kq.items()):
        if chua_ho_tro(cau[ma]):
            ra["chua_ho_tro"].append(ma)
        elif n == 0:
            ra["chet"].append(ma)
        elif n_sau == 0:
            ra["chet_sau_uu_tien"].append(ma)
        if n == tong_ban:
            ra["luon_ap"].append(ma)
    return ra


def da_biet() -> dict:
    """Danh sách đã ghi tên (kèm lý do) ở tests/cau_chet_da_biet.py: {'chet': {mã: lý do}, …}."""
    sp = importlib.util.spec_from_file_location("cau_chet_da_biet", TEP_DA_BIET)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return {"chet": mod.CHET, "chet_sau_uu_tien": mod.CHET_SAU_UU_TIEN, "luon_ap": mod.LUON_AP,
            "chet_mp": getattr(mod, "CHET_MP", {}), "luon_ap_mp": getattr(mod, "LUON_AP_MP", {}),
            "chet_mp_dt": getattr(mod, "CHET_MP_DT", {}), "luon_ap_mp_dt": getattr(mod, "LUON_AP_MP_DT", {})}


def kiem(loai: dict, biet: dict) -> dict:
    """{loại: (chưa ghi tên, ghi tên mà không còn ở loại đó)} cho 3 loại có danh sách."""
    return {k: (sorted(set(loai[k]) - set(biet[k])), sorted(set(biet[k]) - set(loai[k]))) for k in loai if k in biet}


def loi_cua(ma):
    return next(c.loi for m in MUC.values() for c in m.cau if c.ma == ma)


# ---------------------------------------------------------------- Minh Pháp (lượt L5a)
def to_hop_minh_phap(i: int) -> dict:
    """Trụ và đầu vào L5 cho bàn thứ i của quét Minh Pháp (đổi đều để phủ mọi can chi, mọi cung)."""
    from kmdg.co_so import LUC_THAP
    from kmdg.co_so import CHI, TEN_TIET
    thang = LUC_THAP[(i * 7 + 2) % 60]
    # tiết khí khớp chi tháng (tháng 寅: 立春 / 雨水 luân phiên…) — câu 雜事 Xu Yếu (lượt L5c) xét cả 月令 lẫn 節氣
    tiet = TEN_TIET[(3 + 2 * ((CHI.index(thang[1]) - 2) % 12) + i % 2) % 24]
    return {"nam": LUC_THAP[(i * 13) % 60], "thang": thang, "ngay": LUC_THAP[(i * 11 + 5) % 60],
            "nien_menh": LUC_THAP[(i * 17 + 3) % 60], "cung_dung": (i * 5) % 9 + 1, "tiet_khi": tiet}


def luan_doan_minh_phap(k: tuple, phep: str, i: int, co_menh: bool, co_dung: bool):
    from kmdg.bien_the import ThamSo
    from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
    from kmdg.l3_minh_phap import trang_thai
    from kmdg.l4_minh_phap import cach_cuc
    from kmdg.l5_minh_phap import luan_doan
    th = to_hop_minh_phap(i)
    ban = lap_ban_minh_phap(*k, ThamSo(**PHEP[phep])).ban
    tt = trang_thai(ban, th["ngay"], th["thang"], th["nien_menh"] if co_menh else None)
    return luan_doan(cach_cuc(tt), th["nam"], th["cung_dung"] if co_dung else None)


def quet_minh_phap(ban=None) -> dict:
    """{khóa câu "L5M-…:nhãn": số bàn áp} trên 1.080 bàn (hoặc danh sách chỉ số `ban`). Một bàn tính là áp nếu một tổ hợp
    (phép × năm mệnh × cung dụng) làm câu áp."""
    from kmdg.l5_minh_phap import CAU
    ap = {f"{ma}:{n}": set() for ma, ds in CAU.items() for n in ds}
    for i in (range(TONG_BAN) if ban is None else ban):
        k = Q.TAT_CA_BAN[i]
        for phep in ("鸣法", "括囊"):
            for co_menh in (False, True):
                for co_dung in (False, True):
                    for c in luan_doan_minh_phap(k, phep, i, co_menh, co_dung).cau:
                        ap[c.cau].add(i)
    return {x: len(v) for x, v in ap.items()}


def quet_minh_phap_dung_than(ban=None) -> dict:
    """Câu dụng thần theo việc (lượt L5b, kmdg.l5_minh_phap_dung_than.CAU; cả câu 雜事 Xu Yếu L5M-ZS- của lượt L5c): {khóa
    "L5M-DT-…:nhãn": số bàn áp}. Mỗi bàn: 2 phép × có / không năm mệnh × mọi mục; năm, tháng, ngày, năm mệnh như quét khung; hướng người
    đến (mục 来人) = (i × 5) mod 9 + 1; tiết khí khớp chi tháng. Bước 4 (3a): lượt có năm mệnh nhập thêm năm sinh bên nam (= năm mệnh) và
    bên nữ (đổi theo bàn) cho mục hôn nhân MP-HY, như người dùng nhập ở web."""
    from kmdg.bien_the import ThamSo
    from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
    from kmdg.l3_minh_phap import trang_thai
    from kmdg.l4_minh_phap import cach_cuc
    from kmdg.hon_nhan_hai_ben import MUC_HON_NHAN
    from kmdg.l5_minh_phap_dung_than import CAU, MUC, luan_doan_muc
    ap = {f"{ma}:{n}": set() for ma, ds in CAU.items() for n in ds}
    for i in (range(TONG_BAN) if ban is None else ban):
        k = Q.TAT_CA_BAN[i]
        th = to_hop_minh_phap(i)
        for phep in ("鸣法", "括囊"):
            ts = ThamSo(**PHEP[phep])
            b = lap_ban_minh_phap(*k, ts).ban
            for co_menh in (False, True):
                cc = cach_cuc(trang_thai(b, th["ngay"], th["thang"], th["nien_menh"] if co_menh else None, ts))
                for muc in MUC:
                    hai = {}
                    if co_menh and muc in MUC_HON_NHAN:
                        nm = th["nien_menh"]
                        hai = {"nam_sinh_nam": nm, "nam_sinh_nu": Q.LUC_THAP[(Q.LUC_THAP.index(nm) * 7 + 11 + 13 * (i % 18)) % 60]}
                    for c in luan_doan_muc(cc, muc, th["nam"], th["cung_dung"], th["tiet_khi"], **hai).cau:
                        ap[f"{c.ma}:{c.nhan}"].add(i)
    return {x: len(v) for x, v in ap.items()}


def main_minh_phap(md: str | None = None) -> int:
    kq = quet_minh_phap()
    kq_dt = quet_minh_phap_dung_than()
    biet = da_biet()
    chet = sorted(x for x, n in kq.items() if n == 0)
    luon = sorted(x for x, n in kq.items() if n == TONG_BAN)
    chet_dt = sorted(x for x, n in kq_dt.items() if n == 0)
    luon_dt = sorted(x for x, n in kq_dt.items() if n == TONG_BAN)
    if md:
        dong = ["| Câu | Bàn áp / 1.080 | Loại |", "|---|---|---|"]
        dong += [f"| {x} | {n} | {'chết' if n == 0 else 'luôn áp' if n == TONG_BAN else ''} |" for x, n in (kq | kq_dt).items()]
        Path(md).write_text("\n".join(dong) + "\n", encoding="utf-8")
    for x, n in (kq | kq_dt).items():
        print(f"{x}\t{n}")
    print(f"\nKhung: {len(kq)} câu; không bao giờ áp {len(chet)}; luôn áp {len(luon)}")
    print(f"Dụng thần theo việc: {len(kq_dt)} câu; không bao giờ áp {len(chet_dt)}; luôn áp {len(luon_dt)}")
    hong = False
    for ten, ds, b in (("chet", chet, biet["chet_mp"]), ("luon_ap", luon, biet["luon_ap_mp"]),
                       ("chet_dt", chet_dt, biet["chet_mp_dt"]), ("luon_ap_dt", luon_dt, biet["luon_ap_mp_dt"])):
        chua, thua = sorted(set(ds) - set(b)), sorted(set(b) - set(ds))
        for x in ds:
            print(f"  [{ten}] {x}: {b.get(x, 'CHƯA GHI TÊN')}")
        if chua or thua:
            hong = True
            print(f"{ten}: chưa ghi tên {chua}; ghi tên mà không còn {thua}")
    print("Kết luận:", "KHÔNG ĐẠT" if hong else "ĐẠT (mọi câu chết / luôn áp đã ghi tên kèm lý do)")
    return int(hong)  # 1 = có câu chưa ghi tên


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--muc", default="", help="chỉ quét các mục này (mã mục, cách nhau dấu phẩy); không so danh sách")
    p.add_argument("--bo-tru", type=int, default=3, help="số bộ trụ (1–3; mặc định 3)")
    p.add_argument("--tat-ca", action="store_true", help="in số bàn áp của từng câu")
    p.add_argument("--md", help="ghi bảng Markdown số bàn áp từng câu ra file")
    p.add_argument("--minh-phap", action="store_true", help="đo câu L5M- của khung L5 Minh Pháp (lượt L5a)")
    a = p.parse_args(argv)
    if a.minh_phap:
        return main_minh_phap(a.md)
    day_du = not a.muc and a.bo_tru == 3
    if day_du:
        kq = {ma: (n, ns) for ma, n, ns in ket_qua_day_du()}
    else:
        kq = quet(a.muc.split(",") if a.muc else None, a.bo_tru)
    loai = phan_loai(kq)
    if a.tat_ca:
        for ma, (n, ns) in sorted(kq.items()):
            print(f"{ma}\t{n}\t{ns}")
    if a.md:
        dong = ["| Câu | Lời | Bàn áp / 1.080 | Sau ưu tiên | Loại |", "|---|---|---|---|---|"]
        ten_loai = {ma: k for k, ds in loai.items() for ma in ds}
        for ma, (n, ns) in sorted(kq.items()):
            dong.append(f"| {ma} | {loi_cua(ma)} | {n} | {ns} | {ten_loai.get(ma, '')} |")
        Path(a.md).write_text("\n".join(dong) + "\n", encoding="utf-8")
    print(f"\n{len(kq)} câu; chưa hỗ trợ {len(loai['chua_ho_tro'])}; không bao giờ áp {len(loai['chet'])}; "
          f"chết sau ưu tiên {len(loai['chet_sau_uu_tien'])}; luôn áp {len(loai['luon_ap'])}")
    for k in ("chet", "chet_sau_uu_tien", "luon_ap"):
        for ma in loai[k]:
            print(f"  [{k}] {ma}: {loi_cua(ma)}  {kq[ma]}")
    if not day_du:
        print("(quét một phần: không so với danh sách đã biết)")
        return 0
    loi = kiem(loai, da_biet())
    hong = False
    for k, (chua, thua) in loi.items():
        if chua or thua:
            hong = True
            print(f"{k}: chưa ghi tên {chua}; ghi tên mà không còn {thua}")
    print("Kết luận:", "KHÔNG ĐẠT" if hong else "ĐẠT (mọi câu chết / luôn áp đã ghi tên kèm lý do)")
    return 1 if hong else 0


if __name__ == "__main__":
    sys.exit(main())

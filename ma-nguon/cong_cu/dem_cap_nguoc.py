# -*- coding: utf-8 -*-
"""Đếm cặp câu ngược nghĩa cùng áp trên một bàn (L5 dụng thần CQ), cách "khai tay + máy gợi ý".

Anh Dũng duyệt 08/11/2026 (BAN_GIAO, phiên "Sửa L-1 + ghi chú nhỏ", mục "Đề xuất"):
- Khai tay: trường `cap_nguoc` của mỗi mục trong `MUC` (gói ma-nguon/kmdg/l5_dung_than/, tệp muc_*.py), mỗi dòng
  (mã câu A, mã câu B, trạng thái, ghi chú). Trạng thái: xem TRANG_THAI.
- Máy gợi ý: trong cùng một mục, câu có chữ khẳng định (获, 成, 吉, 得, 肯) ghép với câu có chữ phủ định
  (不获, 不成, 凶 / 不吉, 不得, 不肯). Gợi ý chưa khai là "chờ duyệt".
- Quét: 1.080 bàn × 3 bộ trụ (năm, tháng, ngày, ngày sinh) × 2 bộ việc (có / không các việc dạng điều kiện)
  × mỗi việc đổi vai × hướng 1–9 (mục cần hướng). Một bàn tính là "cùng áp" nếu có một tổ hợp làm hai câu cùng áp.

    python cong_cu/dem_cap_nguoc.py            # in bảng cặp (khai + gợi ý) và số bàn cùng áp
    python cong_cu/dem_cap_nguoc.py --md FILE  # ghi thêm bảng Markdown
"""
import argparse
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cong_cu import quet_1080 as Q  # noqa: E402
# Giữ tên cũ cho bên dùng (test_l5_l2b nhập CO_VIEC, TAT_CA_BAN, tru_cua từ đây); định nghĩa ở quet_1080 (Đợt 2)
from cong_cu.quet_1080 import CO_VIEC, LECH_TRU, TAT_CA_BAN, tru_cua  # noqa: E402,F401
from cong_cu.quet_1080 import can_huong as _can_huong  # noqa: E402,F401
from kmdg.l5_dung_than import MUC, cau_thua  # noqa: E402

TRANG_THAI = {
    "nguoc": "ngược nghĩa; không được cùng áp",
    "L-2": "ngược nghĩa; cùng áp do yếu tố can ở nhiều cung (L-2), chờ phương án",
    "L-2b": "ngược nghĩa; cùng áp do một cung có cả cách cát lẫn cách hung (L-2b), chờ phương án",
    "nguoc_cho_sua": "anh Dũng duyệt là ngược nghĩa; cùng áp do lời sách đặt hai tiêu chí độc lập (kể cả phần dư "
                     "sau sửa L-2 08/11/2026), chờ cách sửa",
    "cho_duyet": "máy gợi ý, cùng áp; chờ anh Dũng duyệt có thật ngược nghĩa không",
    "khong_nguoc": "đã duyệt: không ngược nghĩa (khác chủ ngữ / có thể cùng đúng); không đếm",
    "uu_tien": "ngược nghĩa; cùng áp theo từng câu nhưng có câu thắng (trường `uu_tien` của mục, L5-QU-15, L-2b 08/11/2026): "
               "luận đoán chuyển câu thua sang không áp; sau ưu tiên phải 0 bàn",
    "ket_hop": "ngược nghĩa; cùng áp được, luận đoán giữ cả hai và thêm lời kết hợp kèm trang (trường `ket_hop`, L5-QU-16, "
               "L-2b 08/11/2026)",
}
CUNG_AP_DUOC = {"L-2", "L-2b", "nguoc_cho_sua", "cho_duyet", "uu_tien", "ket_hop"}  # được cùng áp (đã ghi tên); số bàn
#                                                                         đếm theo từng câu, chưa tính ưu tiên
CHO_SUA = {"L-2", "L-2b", "nguoc_cho_sua", "cho_duyet"}  # trạng thái còn chờ phương án (L-2b 08/11/2026: không còn cặp nào)

# Bộ chữ (anh Dũng duyệt 08/11/2026). Phủ định: 不 / 未 / 难, có thể kèm 能 / 可 / 必 (不能获, 必不能获…).
PHU = "(?:不|未|难)(?:能|可|必|为)?大?"
BO_CHU = {
    "获": (re.compile("获"), re.compile(PHU + "获")),
    "成": (re.compile("成"), re.compile(PHU + "成")),
    "吉": (re.compile("吉"), re.compile("凶|" + PHU + "吉")),
    "得": (re.compile("得"), re.compile(PHU + "得")),
    "肯": (re.compile("肯"), re.compile(PHU + "肯")),
}


def cuc_tinh(loi: str, chu: str) -> str | None:
    """'+' khẳng định, '-' phủ định, None không có chữ. Có phủ định thì tính phủ định (vd 「主不能成，成亦不利」)."""
    kd, pd = BO_CHU[chu]
    if pd.search(loi):
        return "-"
    return "+" if kd.search(loi) else None


def goi_y() -> dict:
    """{(mục, câu +, câu −): [chữ…]} — máy gợi ý trong cùng mục."""
    ra = {}
    for m in MUC.values():
        for chu in BO_CHU:
            cong = [c.ma for c in m.cau if cuc_tinh(c.loi, chu) == "+"]
            tru = [c.ma for c in m.cau if cuc_tinh(c.loi, chu) == "-"]
            for a in cong:
                for b in tru:
                    ra.setdefault((m.ma, a, b), []).append(chu)
    return ra


def khai() -> dict:
    """{(mục, A, B): (trạng thái, ghi chú)} — khai tay trong MUC."""
    return {(m.ma, a, b): (tt, gc) for m in MUC.values() for a, b, tt, gc in m.cap_nguoc}


def cap_can_dem() -> dict:
    """Mọi cặp cần đếm: khai tay (trừ 'khong_nguoc') ∪ máy gợi ý chưa khai. {(mục, A, B): (trạng thái, nguồn, ghi chú)}."""
    kh, gy = khai(), goi_y()
    ra = {}
    for k, (tt, gc) in kh.items():
        if tt != "khong_nguoc":
            ra[k] = (tt, "khai" + (" + máy" if k in gy or (k[0], k[2], k[1]) in gy else ""), gc)
    for k, chu in gy.items():
        if k in kh or (k[0], k[2], k[1]) in kh:
            continue
        ra[k] = ("chua_khai", "máy (" + "/".join(chu) + ")", "")
    return ra


def quet(cap=None, so_bo_tru=3, ban=None) -> dict:
    """{(mục, A, B): {chỉ số bàn cùng áp}} — xét từng câu, chưa tính ưu tiên. cap: tập cặp (mặc định cap_can_dem()); ban:
    danh sách chỉ số bàn."""
    return _quet(cap, so_bo_tru, ban)[0]


def _quet(cap=None, so_bo_tru=3, ban=None) -> tuple:
    """(cùng áp theo từng câu, cùng áp sau ưu tiên L5-QU-15): mỗi cái {(mục, A, B): {chỉ số bàn}}.
    Suy từ lượt quét chung quet_1080.tap_ap (Đợt 2, 13/11/2026): tập câu áp của từng tổ hợp đủ mọi câu của mục, nên
    câu thắng / câu thua L5-QU-15 luôn có mặt. Quét đủ (mặc định) dùng bản lưu theo mã băm, chung với do_cau_chet."""
    cap = list(cap or cap_can_dem())
    if so_bo_tru == 3 and ban is None:
        tap = Q.tap_ap_day_du()
    else:
        tap = Q.tap_ap(sorted({mm for mm, _, _ in cap}), so_bo_tru, ban)
    ra = {k: set() for k in cap}
    sau = {k: set() for k in cap}
    for x in cap:
        mm, a, b = x
        m = MUC[mm]
        for i, cac_tap in tap[mm].items():
            for t in cac_tap:
                if a in t and b in t:
                    ra[x].add(i)
                    co = set(t)
                    if not {a, b} & set(cau_thua(m, co)):
                        sau[x].add(i)
    return ra, sau


@lru_cache(maxsize=None)
def _ket_qua_hai():
    cap = cap_can_dem()
    dem, sau = _quet(cap)
    return (tuple((*k, *cap[k], len(dem[k])) for k in sorted(cap)),
            tuple((*k, *cap[k], len(sau[k])) for k in sorted(cap)))


def ket_qua():
    """[(mục, A, B, trạng thái, nguồn, ghi chú, số bàn cùng áp theo từng câu)] — tính một lần (dùng cho test)."""
    return _ket_qua_hai()[0]


def ket_qua_sau_uu_tien():
    """Như ket_qua() nhưng số bàn cùng áp tính sau ưu tiên L5-QU-15 (câu thua đã bỏ)."""
    return _ket_qua_hai()[1]


def loi_cua(ma):
    return next(c.loi for m in MUC.values() for c in m.cau if c.ma == ma)


def bang_md(kq, kq_sau=None) -> str:
    dong = ["| Mục | Câu A | Lời A | Câu B | Lời B | Nguồn | Trạng thái | Bàn cùng áp / 1.080 | Sau ưu tiên |",
            "|---|---|---|---|---|---|---|---|---|"]
    for (mm, a, b, tt, ng, gc, n), x in zip(kq, kq_sau or kq):
        dong.append(f"| {mm} | {a} | {loi_cua(a)} | {b} | {loi_cua(b)} | {ng} | {tt} | {n} | {x[6]} |")
    return "\n".join(dong)


def kiem(kq):
    """(cùng áp mà chưa ghi tên, ghi tên 'được cùng áp' mà không còn cùng áp)."""
    loi = [x for x in kq if x[6] and x[3] not in CUNG_AP_DUOC]
    thua = [x for x in kq if not x[6] and x[3] in CUNG_AP_DUOC]
    return loi, thua


def kiem_sau(kq_sau):
    """Cặp 'uu_tien' mà sau ưu tiên vẫn cùng áp (lỗi: khai ưu tiên sai câu)."""
    return [x for x in kq_sau if x[3] == "uu_tien" and x[6]]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--md", help="ghi bảng Markdown ra file")
    ar = p.parse_args()
    kq, kq_sau = ket_qua(), ket_qua_sau_uu_tien()
    for (mm, a, b, tt, ng, gc, n), x in zip(kq, kq_sau):
        print(f"{mm}\t{a}\t{b}\t{tt}\t{ng}\t{n}\tsau ưu tiên {x[6]}")
    loi, thua = kiem(kq)
    sai = kiem_sau(kq_sau)
    cho = [x for x in kq if x[6] and x[3] in CHO_SUA]
    print(f"\n{len(kq)} cặp; cùng áp mà chưa ghi tên: {len(loi)}; ghi tên mà không còn cùng áp: {len(thua)}; "
          f"ưu tiên mà vẫn cùng áp: {len(sai)}; còn chờ phương án: {len(cho)}")
    if ar.md:
        Path(ar.md).write_text(bang_md(kq, kq_sau) + "\n", encoding="utf-8")
    return 1 if loi or thua or sai else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # in tiếng Việt ra tệp / luồng cp1252 của Windows (bài học phiên 09/11/2026)
    sys.exit(main())

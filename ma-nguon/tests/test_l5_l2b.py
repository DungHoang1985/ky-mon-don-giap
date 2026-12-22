# -*- coding: utf-8 -*-
"""L-2b (anh Dũng duyệt 08/11/2026; bao-cao/PHUONG_AN_L2b_2026-11-08.md): 24 cặp câu ngược nghĩa còn cùng áp.

- QU-06 mới (nhóm 2a): 「吉格」 không tính cách cát mà sách nói mất tác dụng (l5_quan_he.cach_cat_tinh).
- QU-15 (nhóm 3, 4, 5): trường `uu_tien` của mục — cả hai cùng áp thì câu thua sang không áp, có lý do.
- QU-16 (nhóm 2b, 7): trường `ket_hop` — cả hai cùng áp thì giữ cả hai, thêm lời kết hợp vào cảnh báo.
- Nhóm 1: DT-CY-03, -04 chỉ xét ở cung bị 开门 xung. 占纳宠: anh Dũng duyệt giữ 「một trong hai」 + lời kết hợp (đọc 「cả hai」 thì
  câu không bao giờ áp trên Phi Bàn).
Quét 1.080 bàn × 3 bộ trụ (như cong_cu/dem_cap_nguoc.py), bộ việc dạng điều kiện, hướng 1; gọi thẳng luan_doan.
"""
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass
from functools import lru_cache

import pytest

from cong_cu import quet_1080 as Q
from cong_cu.dem_cap_nguoc import CO_VIEC, khai
from kmdg.l4_cach_cuc import CachCuc
from kmdg.l5_dung_than import MUC, luan_doan, luan_doan_tu_thoi_diem
from kmdg.l5_quan_he import cach_cat_tinh
from kmdg.l5_yeu_to import NguoiHoi
from cong_cu.quet_1080 import nguoi_quet  # noqa: E402  (V30 chu sach: nam + ngay sinh nhu phep quet)

# Câu thắng theo lời sách (anh Dũng duyệt 08/11/2026): (mục, câu thắng, câu thua) → nhóm
THANG = {
    ("DT-NB", "DT-NB-06", "DT-NB-02"): 3, ("DT-JY", "DT-JY-08", "DT-JY-07"): 3, ("DT-DM", "DT-DM-03", "DT-DM-01"): 3,
    ("DT-DM", "DT-DM-03", "DT-DM-02"): 3, ("DT-QD", "DT-QD-04", "DT-QD-01"): 3, ("DT-QD", "DT-QD-04", "DT-QD-02"): 3,
    ("DT-SF", "DT-SF-04", "DT-SF-01"): 3, ("DT-SF", "DT-SF-04", "DT-SF-03"): 3, ("DT-SW", "DT-SW-03", "DT-SW-01"): 3,
    ("DT-BD", "DT-BD-08", "DT-BD-02"): 4, ("DT-BH", "DT-BH-14", "DT-BH-02"): 4,
    ("DT-QM", "DT-QM-08", "DT-QM-01"): 5, ("DT-SL", "DT-SL-04", "DT-SL-01"): 5, ("DT-LY", "DT-LY-03", "DT-LY-01"): 5,
}
KET_HOP = {("DT-CY", "DT-CY-03", "DT-CY-04"), ("DT-YX", "DT-YX-03", "DT-YX-04"), ("DT-QN", "DT-QN-01", "DT-QN-02"),
           ("DT-HN", "DT-HN-01", "DT-HN-02"), ("DT-QM", "DT-QM-01", "DT-QM-02"), ("DT-YS", "DT-YS-05", "DT-YS-03"),
           ("DT-NC", "DT-NC-01", "DT-NC-02")}
KHONG_NGUOC = {("DT-SL", "DT-SL-02", "DT-SL-04"), ("DT-FM", "DT-FM-05", "DT-FM-04")}
MUC_XET = sorted({k[0] for k in THANG} | {k[0] for k in KET_HOP})
# L5c lượt 2 (quyển 33, 09/11/2026): cặp ưu tiên / kết hợp có câu sách; kiểm số bàn ở test_l5c_quyen33.py và dem_cap_nguoc
THANG_33 = {("DT-VB", "DT-VB-余囚地", "DT-VB-余败"), ("DT-VC", "DT-VC-丙戊-休", "DT-VC-丙戊")} | {
    ("DT-VC", "DT-VC-庚符不用", "DT-VC-" + b) for b in ("龙首", "鸟穴", "鸟穴-生", "丙甲", "甲丙")}
# SD-1 (10/12/2026): DT-QC-07 「再有凶神凶格相并者，必不得财」 mở theo L5-SD-05, bậc nặng đứng cuối mục thắng câu được tiền (như DT-LY-03)
THANG_SD1 = {("DT-QC", "DT-QC-07", "DT-QC-" + b) for b in ("02", "03", "05")}
# A2 nl-buoc34-loi: DT-ZR-05 (vượng + cách tốt mà can năm, cung chi tháng không sinh cửa Khai) thắng DT-ZR-01 khi cùng áp
# (CQ tr.pdf 49; anh Dũng chốt phương án A 18/12/2026); kiểm số bàn ở test_nl_buoc34_loi.py::test_a2_zr05_thang_zr01
THANG_A2 = {("DT-ZR", "DT-ZR-05", "DT-ZR-01")}
KET_HOP_33 = {("DT-VB", "DT-VB-" + a, "DT-VB-" + b) for a, b in (
    ("余吉", "翻败"), ("余旺地", "翻败"), ("吉门", "翻败"), ("翻吉", "阴死"), ("阴符", "阴死"), ("阴白", "死不死"), ("死", "死不死"),
    ("阴死", "死不死"))} | {("DT-VC", "DT-VC-" + a, "DT-VC-" + b) for a, b in (
        ("丙戊", "奇墓"), ("丙戊", "奇墓2"), ("丙戊", "奇墓日"), ("丙戊", "美格克"), ("丙戊", "美格克-两"), ("荧白", "丙临庚"))}


# ---- QU-06 mới: cách tính 吉格 ----
def _cc(ma, loai="cat", hl=()):
    return CachCuc(ma, loai, ma, 1, "thiên/địa", "", hl)


@pytest.mark.parametrize("cach,tinh", [
    ([_cc("L4-CC-27", hl=(("合得吉门", False),))], ["L4-CC-27"]),  # 天地合 không cát môn vẫn tính (ví dụ 12, tr.pdf 257)
    ([_cc("L4-CC-24", hl=(("合吉门", False),))], ["L4-CC-24"]),    # 升殿得禄 ở Tử môn (ví dụ 18, tr.pdf 263)
    ([_cc("L4-CC-30", hl=(("遇吉门", False),))], []),              # 门宫和义 không cát môn (tr.pdf 36)
    ([_cc("L4-CC-30", hl=(("遇吉门", True),))], ["L4-CC-30"]),
    ([_cc("L4-CC-01", hl=(("忌奇墓刑迫", False),))], []),          # cửu độn gặp 墓刑迫 (tr.pdf 33)
    ([_cc("L4-CC-13", hl=(("忌迫墓", False),))], []),              # ngũ giả gặp 迫墓 (tr.pdf 33)
    ([_cc("L4-CC-13", hl=(("忌迫墓", True),))], ["L4-CC-13"]),
    ([_cc("L4-CC-18"), _cc("L4-HC-25", "hung")], []),              # 门宫迫制: 「吉事不吉」 (tr.pdf 40)
    ([_cc("L4-CC-18"), _cc("L4-HC-20", "hung")], []),              # 三奇入墓: 「吉者不吉」 (tr.pdf 39–40)
    ([_cc("L4-CC-18"), _cc("L4-HC-22", "hung")], ["L4-CC-18"]),    # 星门入墓: sách không nói làm mất cát
])
def test_cach_cat_tinh(cach, tinh):
    ds, bo = cach_cat_tinh(cach)
    assert [c.quy_tac for c in ds] == tinh
    assert len(ds) + len(bo) == sum(c.loai == "cat" for c in cach) and all(ly for _, ly in bo)


# ---- Quét luận đoán ----
@dataclass(frozen=True)
class TomTat:
    """Phần của LuanDoan mà test cần (giữ gọn: 3.240 bàn × 19 mục; giữ cả LuanDoan thì tốn bộ nhớ, thu_lam_hong chạy
    song song 5 bản bị hỏng giả, 08/11/2026)."""
    ap: frozenset
    loai_tru: tuple   # ((câu thua, ((tên, bằng chứng, mã quy tắc), …)), …) — câu không áp có điều kiện L5-QU-15
    canh_bao: tuple

    def ma_ap(self):
        return self.ap


def _tom_tat(ld):
    lt = tuple((cl.ma, tuple((d.ten, d.bang_chung, d.quy_tac) for d in ds)) for cl, ds in ld.khong_ap
               if any(d.quy_tac == "L5-QU-15" for d in ds))
    return TomTat(frozenset(ld.ma_ap()), lt, tuple(x for x in ld.canh_bao if "(L5-QU-16)" in x))


@lru_cache(maxsize=None)
def quet():
    """{mục: [(bàn, bộ trụ, TomTat)]} cho các mục có cặp L-2b. Vòng lặp chung cong_cu/quet_1080.duyet; kết quả lưu theo
    mã băm kmdg + tệp này (Đợt 2, 13/11/2026), lưu dạng tuple rồi dựng lại TomTat."""
    tho = Q.luu("l5_l2b", _quet, (__file__,))
    return {mm: [(i, k, TomTat(frozenset(ap), lt, cb)) for i, k, (ap, lt, cb) in ds] for mm, ds in tho.items()}


def _quet():
    ra = {mm: [] for mm in MUC_XET}
    for i, k, b, (nam, thang, ngay, sinh), l3, l4 in Q.duyet(so_bo_tru=3):
        for mm in MUC_XET:
            ld = luan_doan(b, mm, nam, thang, ngay, nguoi_quet(sinh, b), CO_VIEC, l3=l3, l4=l4, huong=1)
            tt = _tom_tat(ld)
            ra[mm].append((i, k, (tuple(sorted(tt.ap)), tt.loai_tru, tt.canh_bao)))
    return ra


def _khong_ap(ld):
    return dict(ld.loai_tru)


@pytest.mark.slow
@pytest.mark.parametrize("k", sorted(THANG), ids=[f"{a}>{b}" for _, a, b in sorted(THANG)])
def test_uu_tien_cau_thua_sang_khong_ap(k):
    """Không bàn nào có cả câu thắng lẫn câu thua trong 'áp'; có bàn mà câu thua bị loại (QU-15), lý do có trang."""
    mm, thang, thua = k
    bi_loai = 0
    for i, bt, ld in quet()[mm]:
        ap = ld.ma_ap()
        assert not (thang in ap and thua in ap), (i, bt)
        ds = _khong_ap(ld).get(thua, ())
        if ds:
            assert thang in ap and len(ds) == 1 and ds[0][2] == "L5-QU-15", (i, bt)
            assert f"câu {thang}" in ds[0][0] and "tr.pdf" in ds[0][1]
            bi_loai += 1
    assert bi_loai > 0, k


@pytest.mark.slow
@pytest.mark.parametrize("k", sorted(KET_HOP), ids=[f"{a}+{b}" for _, a, b in sorted(KET_HOP)])
def test_ket_hop_co_loi_ket_hop(k):
    """Cùng áp thì có đúng một dòng lời kết hợp (QU-16, có trang); không cùng áp thì không có dòng đó."""
    mm, a, b = k
    cung = 0
    for i, bt, ld in quet()[mm]:
        dong = [x for x in ld.canh_bao if x.startswith(f"{a} ") and f" {b} " in x and "(L5-QU-16)" in x]
        if {a, b} <= ld.ma_ap():
            assert len(dong) == 1 and "tr.pdf" in dong[0], (i, bt)
            cung += 1
        else:
            assert not dong, (i, bt)
    assert cung > 0, k


@pytest.mark.slow
def test_cy_cau_cat_hung_chi_o_cung_bi_xung():
    """Nhóm 1: 「得吉格者得，得凶格者凶」 nói thêm cho người bị 开门 xung — DT-CY-03 / 04 áp thì DT-CY-01 áp, DT-CY-02 không."""
    co = {"DT-CY-03": 0, "DT-CY-04": 0}
    for i, bt, ld in quet()["DT-CY"]:
        ap = ld.ma_ap()
        for c in co:
            if c in ap:
                assert "DT-CY-01" in ap and "DT-CY-02" not in ap, (i, bt)
                co[c] += 1
    assert all(co.values()), co


def test_khai_khop_trang_thai():
    """cap_nguoc 'uu_tien' ⇔ có trong uu_tien của mục (đúng câu thắng); 'ket_hop' ⇔ có trong ket_hop; nhóm 6 'khong_nguoc'."""
    kh = khai()
    ut = {(m.ma, a, b) for m in MUC.values() for a, b, _ in m.uu_tien}
    kp = {(m.ma, a, b) for m in MUC.values() for a, b, _ in m.ket_hop}
    assert ut == set(THANG) | THANG_33 | THANG_SD1 | THANG_A2 and kp == KET_HOP | KET_HOP_33
    for (mm, a, b), (tt, gc) in kh.items():
        cap = {(mm, a, b), (mm, b, a)}
        if tt == "uu_tien":
            assert cap & ut, (a, b)
        if tt == "ket_hop":
            assert cap & kp, (a, b)
        if tt in ("uu_tien", "ket_hop") and cap & (THANG_33 | KET_HOP_33 | THANG_SD1 | THANG_A2):  # quyển 33, SD-1, A2: câu sách kèm trang
            assert "tr.pdf" in gc, (a, b)
        elif tt in ("uu_tien", "ket_hop", "khong_nguoc") and cap & (ut | kp | KHONG_NGUOC):
            assert "L-2b 08/11/2026" in gc, (a, b)
    for mm, a, b in KHONG_NGUOC:
        assert kh[(mm, a, b)][0] == "khong_nguoc"
    for m in MUC.values():
        for a, b, ly in m.uu_tien + m.ket_hop:
            assert "tr.pdf" in ly, (a, b)


def test_k09_cy_cung_ap_co_loi_ket_hop():
    """Câu hỏi kiểm K09 (bao-cao/ra-soat-2026-11-08/cau-hoi-kiem.md): từ 08/11/2026 00:30 BK, người hỏi 甲子 / 丙寅, bàn đầu tiên có cả
    「得」 (DT-CY-03) lẫn 「凶」 (DT-CY-04) phải có lời kết hợp."""
    bk = timezone(timedelta(hours=8))
    t = datetime(2026, 11, 8, 0, 30, tzinfo=bk)
    for n in range(240):
        _, ld = luan_doan_tu_thoi_diem(t + timedelta(hours=2 * n), "DT-CY", nguoi=NguoiHoi(nam_sinh="甲子", ngay_sinh="丙寅"))
        if {"DT-CY-03", "DT-CY-04"} <= ld.ma_ap():
            assert any("(L5-QU-16)" in x for x in ld.canh_bao)
            return
    pytest.skip("không có bàn cùng áp trong 20 ngày")

# -*- coding: utf-8 -*-
"""L5c lượt 0 — yếu tố 「阳将」 (8 tướng) và biến thể V31 (KE_HOACH_L5C_PHI_BAN.md mục 3, 6; tiêu chí C9, C10).

Anh Dũng duyệt 08/11/2026: 「八将会门」 theo cách B = V31 (a) mặc định; cách A = V31 (b). Âm độn ngược chiều và Trực
Phù ở 5 gửi 2 là tôi suy ra (căn cứ gần nhất: 九神 「阴遁逆布」 CQ tr.pdf 19).
"""
from collections import Counter
from functools import lru_cache

import pytest
from l5_chung import TAT_CA_BAN

from kmdg.bien_the import BIEN_THE, ThamSo
from kmdg.l2_phi_ban import lap_ban
from kmdg.l5_yeu_to import TUONG_8, VONG_8_CUNG, NguCanh, duong_tuong
from kmdg.loi import ChuaCoNguon

B = ThamSo(V31="b")


def nc(don, cuc, gio, ts=None, huong=None):
    return NguCanh(lap_ban(don, cuc, gio, ts or ThamSo()), huong=huong)


# ---------- C9: ví dụ của sách ----------
def test_vi_du_tr194_mac_dinh_ra_dang_xa():
    """CQ tr.pdf 194 「阳二局乙庚日戊寅时…伤门值使加七宫，上临腾蛇，是腾蛇会伤门」."""
    n = nc("阳", 2, "戊寅")
    assert n.ban.cuc.cung_truc_su == 7 and n.ban[7].mon == "伤"
    v = n.vi_tri("duong_tuong_tai:值使")
    assert [(x.cung, x.doi_tuong) for x in v] == [(7, "than:蛇")]
    assert "V31 (a)" in v[0].ghi_chu
    assert BIEN_THE["V31"].mac_dinh == "a"


def test_vi_du_tr194_cach_b_ra_thai_thuong_khong_co_tuong():
    """V31 (b): sơ đồ tr.pdf 84 in 常 ở cung 7 → 太常 không thuộc 8 tướng → không có tướng (trái lời sách)."""
    n = nc("阳", 2, "戊寅", B)
    assert n.ban[7].thien_than == "常"
    assert n.vi_tri("duong_tuong_tai:值使") == ()


# ---------- cách xếp (a) ----------
def test_a_duong_thuan_tu_cung_truc_phu():
    n = nc("阳", 2, "戊寅")
    h = n.ban.cung_can_gio
    assert h == 2
    i = VONG_8_CUNG.index(h)
    assert {VONG_8_CUNG[(i + j) % 8]: TUONG_8[j] for j in range(8)} == {p: t for p, (t, _) in duong_tuong(n.ban).items()}


def test_a_am_nguoc_ghi_toi_suy_ra():
    ban = next(lap_ban(*k) for k in TAT_CA_BAN if k[0] == "阴" and lap_ban(*k).cung_can_gio not in (5,))
    h = ban.cung_can_gio
    i = VONG_8_CUNG.index(h)
    dt = duong_tuong(ban)
    assert {p: t for p, (t, _) in dt.items()} == {VONG_8_CUNG[(i - j) % 8]: TUONG_8[j] for j in range(8)}
    assert all("tôi suy ra" in gc and "CQ tr.pdf 19" in gc for _, gc in dt.values())


def test_a_truc_phu_o_5_gui_2():
    ban = next(lap_ban(*k) for k in TAT_CA_BAN if lap_ban(*k).cung_can_gio == 5)
    dt = duong_tuong(ban)
    assert dt[2][0] == "符" and "gửi cung 2 (tôi suy ra)" in dt[2][1]


@lru_cache(maxsize=None)
def tom_tat():
    """Quét 1.080 bàn, chỉ giữ số đếm: (áp a, áp b, khác a/b, tướng (a) mỗi bàn đủ 8 cung ngoài, tổ hợp a, tổ hợp b)."""
    ap_a = ap_b = 0
    du_8 = True
    to_hop_a, to_hop_b = set(), set()
    for k in TAT_CA_BAN:
        for ts in (ThamSo(), B):
            ban = lap_ban(*k, ts)
            dt = duong_tuong(ban)
            if ts.V31 == "a":
                du_8 &= sorted(dt) == sorted(VONG_8_CUNG) and sorted(t for t, _ in dt.values()) == sorted(TUONG_8)
            su = ban.cuc.cung_truc_su
            t = dt.get(su)
            if t and ban[su].mon != "中":
                if ts.V31 == "a":
                    ap_a += 1
                    to_hop_a.add((t[0], ban[su].mon))
                else:
                    ap_b += 1
                    to_hop_b.add((t[0], ban[su].mon))
    return ap_a, ap_b, du_8, len(to_hop_a), len(to_hop_b)


def test_quet_1080_so_ban_ap():
    """Kế hoạch L5c mục 3: (a) áp 864 / 1.080 bàn, (b) 696; cả hai có đủ 64 tổ hợp tướng × môn."""
    ap_a, ap_b, du_8, n_a, n_b = tom_tat()
    assert (ap_a, ap_b) == (864, 696)
    assert du_8
    assert (n_a, n_b) == (64, 64)


def test_b_chi_lay_8_tuong():
    c = Counter()
    for k in TAT_CA_BAN[:120]:
        for p, (t, gc) in duong_tuong(lap_ban(*k, B)).items():
            assert t in TUONG_8 and gc.startswith("V31 (b)")
            c[t] += 1
    assert "勾" not in c and "常" not in c


# ---------- C10: yếu tố mới đủ / thiếu / không xét được ----------
def test_yeu_to_du():
    n = nc("阳", 2, "戊寅")
    assert [x.cung for x in n.vi_tri("duong_tuong:蛇")] == [7]
    assert n.vi_tri("duong_tuong:符")[0].cung == 2
    assert n.vi_tri("duong_tuong_tai:7")[0].hanh == "土"  # 腾蛇 土 (CQ tr.pdf 19)


def test_yeu_to_thieu():
    n = nc("阳", 2, "戊寅")
    assert n.vi_tri("duong_tuong_tai:5") == ()  # Trung 5 không có tướng ở (a)
    n_b = nc("阳", 2, "戊寅", B)
    assert n_b.vi_tri("duong_tuong:白") == ()  # dương độn 9 thần không có 白虎
    with pytest.raises(KeyError):
        n.vi_tri("duong_tuong:勾")  # 勾陈 không thuộc 8 tướng


def test_yeu_to_khong_xet_duoc():
    with pytest.raises(ChuaCoNguon):
        nc("阳", 2, "戊寅").vi_tri("duong_tuong_tai:huong")  # chưa nhập hướng (QU-11)
    assert nc("阳", 2, "戊寅", huong=7).vi_tri("duong_tuong_tai:huong")[0].doi_tuong == "than:蛇"


def test_v31_gia_tri_khong_co_bi_chan():
    with pytest.raises(ValueError):
        ThamSo(V31="c")
    assert ThamSo(V31="b").khac_mac_dinh() == {"V31": "b"}

# -*- coding: utf-8 -*-
"""L2 Minh Pháp, phép 括囊 (lượt 0c, 06/12/2026; kmdg/l2_minh_phap.py): tham số có tên, chặn tổ hợp không có nguồn và
chặn theo hệ / cơ chế (Q1, Q5 của bao-cao/luot-0c-minh-phap/TIEU_CHI.md). So với bàn sách: tests/test_mp_ban_vi_du.py."""
import pytest

from kmdg import l3_minh_phap as M
from kmdg import l3_trang_thai as CQ
from kmdg.bien_the import BIEN_THE, HE_MINH_PHAP, PHI_BAN, ThamSo, bien_the_cua
from kmdg.l2_chuyen_ban import lap_ban as lap_chuyen_ban
from kmdg.l2_minh_phap import PHEP, THAM_SO_QUAT_NANG, lap_ban_minh_phap
from kmdg.l2_phi_ban import lap_ban
from kmdg.loi import ChuaHoTro

QN = ThamSo(**THAM_SO_QUAT_NANG)


def test_bien_the_co_ten_mac_dinh_khong_doi():
    """Q1: V19, V24, V47 khai trong BIEN_THE, mặc định (a) = 鸣法; chỉ cho Phi Bàn × hệ Minh Pháp; V17 chỉ cho Chỉ Quy."""
    for ma in ("V19", "V24", "V47"):
        b = BIEN_THE[ma]
        assert b.mac_dinh == "a" and set(b.gia_tri) == {"a", "b"} and b.co_che == (PHI_BAN,) and b.he == (HE_MINH_PHAP,)
        assert all("MP-" in g.nguon for g in b.gia_tri.values())
    mp, pb = bien_the_cua(PHI_BAN, HE_MINH_PHAP), bien_the_cua(PHI_BAN)
    assert {"V19", "V24", "V47"} <= set(mp) and not {"V19", "V24", "V47"} & set(pb)
    assert "V17" in pb and "V17" not in mp
    assert PHEP["括囊"] == {"V19": "b", "V24": "b", "V47": "b"} and PHEP["鸣法"] == {}


def test_mac_dinh_la_minh_phap_khong_lop_am():
    bm = lap_ban_minh_phap("阴", 3, "丁卯")
    assert bm.phep == "鸣法" and bm.quat_nang is None
    assert all(bm[p] == lap_ban("阴", 3, "丁卯")[p] for p in range(1, 10))


def test_v19_b_doi_sao_va_mon_am_don():
    a, b = lap_ban("阴", 3, "丁卯"), lap_ban("阴", 3, "丁卯", ThamSo(V19="b", V24="b"))
    assert [a[p].thien_sao for p in range(1, 10)] != [b[p].thien_sao for p in range(1, 10)]
    assert [a[p].mon for p in range(1, 10)] != [b[p].mon for p in range(1, 10)]
    assert a.cuc.cung_truc_su == b.cuc.cung_truc_su and b[b.cuc.cung_truc_su].mon == b.cuc.truc_su  # 明值使 không dời
    d = lap_ban("阳", 3, "丁卯")  # dương độn: V19 không đổi gì
    assert all(lap_ban("阳", 3, "丁卯", QN)[p] == d[p] for p in range(1, 10))


def test_v47_b_can_v19_b_v24_b():
    """Q5: lớp ám 括囊 trên bàn không phải 括囊 → ChuaHoTro (không có nguồn)."""
    for ts in (ThamSo(V47="b"), ThamSo(V47="b", V19="b"), ThamSo(V47="b", V24="b")):
        with pytest.raises(ChuaHoTro, match="V47"):
            lap_ban_minh_phap("阴", 3, "丁卯", ts)
    assert lap_ban_minh_phap("阴", 3, "丁卯", QN).phep == "括囊"


def test_v19_b_can_v24_b():
    """QUYET_DINH lượt 0c D2: V19 b + V24 a (can theo sao nghịch → kỳ nghi chạy thuận ở âm độn) không sách nào lập → ChuaHoTro,
    lời báo chỉ cách sửa. Người chỉ đổi V19 không lặng lẽ nhận bàn sai can."""
    with pytest.raises(ChuaHoTro, match=r"V24 \(b\)"):
        lap_ban("阴", 3, "丁卯", ThamSo(V19="b"))
    with pytest.raises(ChuaHoTro, match="V24"):
        lap_ban_minh_phap("阳", 3, "丁卯", ThamSo(V19="b"))  # dương độn cũng chặn (tổ hợp, không theo kết quả)
    lap_ban_minh_phap("阴", 3, "丁卯", ThamSo(V19="b", V24="b"))  # 括囊 không lớp ám (V47 a): được
    lap_ban("阴", 3, "丁卯", ThamSo(V24="b"))  # V24 b với sao thuận ≡ V24 a: được


def test_v17_va_v19_khong_cung_luc():
    with pytest.raises(ValueError, match="V17"):
        lap_ban("阴", 3, "丁卯", ThamSo(V17="b", V19="b", V24="b"))


def test_chan_theo_he():
    """Q5: biến thể 括囊 khi chạy hệ Chỉ Quy → ChuaHoTro; biến thể Chỉ Quy (V17, V25…) khi lập bàn Minh Pháp → ChuaHoTro."""
    for ts in (QN, ThamSo(V19="b", V24="b"), ThamSo(V24="b"), ThamSo(V47="b")):
        with pytest.raises(ChuaHoTro, match="không áp cho hệ luận giải"):
            CQ.trang_thai(lap_ban("阴", 3, "丁卯", ts), None, None, ts)
    with pytest.raises(ChuaHoTro, match="dùng V17"):  # lời báo chỉ biến thể tương ứng (D4)
        CQ.trang_thai(lap_ban("阴", 3, "丁卯", QN), None, None, QN)
    with pytest.raises(ChuaHoTro, match="dùng V19"):
        lap_ban_minh_phap("阴", 3, "丁卯", ThamSo(V17="b"))
    for ts in (ThamSo(V17="b"), ThamSo(V25="b"), ThamSo(V26="b")):
        with pytest.raises(ChuaHoTro, match="không áp cho hệ luận giải"):
            lap_ban_minh_phap("阴", 3, "丁卯", ts)
        with pytest.raises(ChuaHoTro):
            M.trang_thai(lap_ban("阴", 3, "丁卯"), tham_so=ts)


def test_chan_theo_co_che():
    """Q5: biến thể 括囊 trên Chuyển Bàn → ChuaHoTro."""
    for k in THAM_SO_QUAT_NANG:
        with pytest.raises(ChuaHoTro, match="không áp cho cơ chế Chuyển Bàn"):
            lap_chuyen_ban("阴", 3, "丁卯", ThamSo(**{k: "b"}))


def test_l3_minh_phap_chay_tren_ban_quat_nang():
    """L3 Minh Pháp nhận bàn 括囊; ám can chi địa bàn (L2-YT-13) vẫn có can chi giờ ở cung 明值使 (Trực Sử)."""
    b = lap_ban("阴", 3, "丁卯", QN)
    tt = M.trang_thai(b)
    assert "丁卯" in tt.am[b.cuc.cung_truc_su]
    assert tt.cung != M.trang_thai(lap_ban("阴", 3, "丁卯")).cung  # sao / môn đổi thì trạng thái đổi


def test_gio_giap_va_tuan_thu_o_5():
    """Giờ Giáp: k = 0, mọi lớp bắt đầu ở cung tuần thủ (V13 a); 暗值使 ở cung đối xung. Tuần thủ ở 5: 暗值使 = 中 (黄门)
    ở 5 (MP-TXL tr.pdf 17 câu 3)."""
    bm = lap_ban_minh_phap("阳", 1, "甲子", QN)  # tuần thủ 戊 ở 1
    q, s = bm.quat_nang, bm.ban.cuc.cung_tuan_thu
    assert s == 1 and q.am_thien[1] == q.am_nhan[1] == q.am_dia[1] == "甲子" and q.cung_am_truc_su == 9
    assert q.am_truc_su == "景" and bm.canh_bao and "ngoại suy" in bm.canh_bao[0]  # giờ Giáp: suy từ quy tắc chung (D5)
    bm = lap_ban_minh_phap("阳", 5, "甲子", QN)  # 戊 ở 5, giờ Giáp
    assert bm.ban.cuc.cung_tuan_thu == 5 and bm.quat_nang.am_truc_su == "中" and bm.quat_nang.cung_am_truc_su == 5
    assert bm[5].mon == "中" and bm[5].truc_su  # 明值使 cũng 黄门 ở 5 (tr.pdf 17 câu 3)
    assert not lap_ban_minh_phap("阳", 5, "乙丑", QN).canh_bao
    # V13 b (mọi Giáp lấy 戊, MP-TXL tr.pdf 45): giờ 甲戌 (tuần thủ 己) — cung can giờ = cung 戊, 明 / 暗值使 không dời (k = 0)
    bm = lap_ban_minh_phap("阳", 1, "甲戌", ThamSo(V13="b", **THAM_SO_QUAT_NANG))
    s = bm.ban.cuc.cung_tuan_thu
    assert bm.ban.cung_can_gio == 1 != s and bm.quat_nang.am_thien[1] == "甲戌" and bm.quat_nang.am_nhan[s] == "甲戌"
    assert bm.quat_nang.cung_am_truc_su == 10 - s


def test_lop_am_khong_co_quy():
    """D1: lớp ám 括囊 (địa, thiên, nhân) mỗi lớp 9 can chi 甲…壬, mỗi cung một, không 癸 (sách tr.pdf 14–16, 9 / 9 bàn);
    ám can chi MP-LD của L3 thì có 癸 ở cung tuần thủ (ca đối chứng: dùng nó cho bàn 括囊 sẽ lệch sách)."""
    for don, cuc, gio in (("阴", 3, "丁卯"), ("阳", 5, "辛未"), ("阴", 8, "甲申")):
        bm = lap_ban_minh_phap(don, cuc, gio, QN)
        for lop in (bm.quat_nang.am_dia, bm.quat_nang.am_thien, bm.quat_nang.am_nhan):
            assert sorted(lop) == list(range(1, 10)) and not any(v[0] == "癸" for v in lop.values())
        s = bm.ban.cuc.cung_tuan_thu
        assert len(M.am_can_chi(bm.ban)[s]) == 2 and M.am_can_chi(bm.ban)[s][1][0] == "癸"


# ---------------------------------------------------------------- V21 cửu thần (lượt L4a, QUYET_DINH 2026-12-06-l4a E1)
def _than(b):
    return {b[p].thien_than for p in range(1, 10)}


def test_v21_mac_dinh_theo_don():
    b = BIEN_THE["V21"]
    assert b.mac_dinh == "b" and set(b.gia_tri) == {"a", "b", "c"} and b.he == (HE_MINH_PHAP,)
    assert ThamSo().V21 == "b"
    assert {"白", "元"} <= _than(lap_ban("阴", 3, "丙子")) and {"勾", "朱"} <= _than(lap_ban("阳", 3, "丁未"))


def test_v21_a_sau_gio_ngo():
    a = ThamSo(V21="a")
    assert {"白", "元"} <= _than(lap_ban("阳", 3, "丁未", a)) and not {"勾", "朱"} & _than(lap_ban("阳", 3, "丁未", a))
    assert {"勾", "朱"} <= _than(lap_ban("阴", 3, "丙午", a)) and not {"白", "元"} & _than(lap_ban("阴", 3, "丙午", a))
    # chỉ ô 5, ô 7 khác; vị trí, chiều không đổi
    x, y = lap_ban("阳", 3, "丁未", a), lap_ban("阳", 3, "丁未")
    assert sum(x[p].thien_than != y[p].thien_than for p in range(1, 10)) == 2


def test_v21_c_khoa_va_chi_minh_phap():
    with pytest.raises(ChuaHoTro):
        lap_ban("阳", 3, "丁未", ThamSo(V21="c"))
    with pytest.raises(ChuaHoTro):
        CQ.trang_thai(lap_ban("阳", 3, "丁未", ThamSo(V21="a")))  # hệ Chỉ Quy: cửu thần luôn theo độn
    M.trang_thai(lap_ban("阳", 3, "丁未", ThamSo(V21="a")))      # hệ Minh Pháp nhận (a)

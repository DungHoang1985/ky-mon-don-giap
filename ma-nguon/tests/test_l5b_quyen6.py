# -*- coding: utf-8 -*-
"""L5b quyển 6 (CQ tr.pdf 46–51, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục, danh sách chưa hỗ trợ, tỉ lệ bàn thật, điều kiện
nguyên tử mới (đủ / thiếu / không xét được), giải cứu GC-06 gắn vào 占降调.
"""
import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, tru_cua

from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_6, luan_doan, phia_ta_theo_sach
from tieu_de_quyen import LOAI_Q6, TIEU_DE_Q6
from kmdg.l5_quan_he import danh_gia
from kmdg.l5_yeu_to import NguCanh, NguoiHoi
from kmdg.loi import ChuaCoNguon

Q6 = [MUC[m] for m in QUYEN_6]
CAU6 = [(m, c) for m in Q6 for c in m.cau]
CHT6 = {c.ma for m, c in CAU6 if any(d[0] == "chua_ho_tro" for d in c.dk)}
XET6 = [(m, c) for m, c in CAU6 if c.ma not in CHT6]
L5A_Q6 = {"占投军", "占贼来去", "占胜败", "占文武升迁", "占在任升迁", "占求官", "占出任何方", "占谒贵"}


# ---- B5: số mục ----
def test_b5_so_muc_quyen6():
    """23 tiêu đề trên ảnh = 8 mục L5a + 14 mục L5b + 1 mục loại (占阵式诀)."""
    assert len(TIEU_DE_Q6) == 23 == len(set(TIEU_DE_Q6))
    ten6 = [m.ten for m in Q6]
    ten_l5a = {m.ten for m in MUC.values() if m.dot == "L5a" and 46 <= m.trang <= 51}
    assert len(Q6) == 14 and ten_l5a == L5A_Q6 and set(LOAI_Q6) == {"占阵式诀"}
    assert sorted(ten6 + sorted(ten_l5a) + list(LOAI_Q6)) == sorted(TIEU_DE_Q6)
    assert all(46 <= m.trang <= 51 and all(46 <= c.trang <= 51 for c in m.cau) for m in Q6)
    assert not {m.ten for m in MUC.values()} & set(LOAI_Q6)
    assert len(CAU6) == 81


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q6:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT6)
    gc = QT5["L5-GC-06"]
    assert "06/11/2026" in gc["trang_thai"] and "DT-JD" in gc["noi_dung"]
    assert "huong" in QT5["L5-QU-11"]["noi_dung"] and "地盘之星" in QT5["L5-QU-03"]["noi_dung"]


# ---- B4: chưa hỗ trợ / chưa có nguồn ----
CHT6_KY_VONG = {"DT-ZF-01", "DT-ZF-02", "DT-ZF-03", "DT-ZF-04", "DT-ZF-05", "DT-QK-03", "DT-QK-04"}
# SD-1 10/12/2026 mở theo L5-SD-05: DT-DJ-01, DT-DJ-03, DT-XR-01, DT-XR-02, DT-RL-02, DT-FY-02


def test_b4_danh_sach_chua_ho_tro():
    assert CHT6 == CHT6_KY_VONG
    for m, c in CAU6:
        if c.ma in CHT6:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma  # chỉ một điều kiện ChuaHoTro, có lý do
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]


@pytest.mark.parametrize("ma", sorted(CHT6_KY_VONG))
def test_b4_luon_vao_chua_xet(ma):
    muc = next(m.ma for m, c in CAU6 if c.ma == ma)
    for i in (0, 333, 777):
        b = lap_ban(*TAT_CA_BAN[i])
        nam, thang, ngay, sinh = tru_cua(i)
        kq = luan_doan(b, muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), huong=(i % 9) + 1)
        ly_do = dict((c.ma, l) for c, l in kq.chua_xet)
        assert ma in ly_do and "ChuaHoTro" in ly_do[ma]
        assert ma not in kq.ma_ap() and ma not in {c.ma for c, _ in kq.khong_ap}


@pytest.mark.slow
def test_b4_khong_co_cau_chua_co_nguon_co_dinh():
    """Quyển 6 không có câu luôn cần bảng chưa có (ChuaCoNguon cố định). Câu có thể gặp bảng thiếu tùy bàn (mộ của can
    ngoài tam kỳ: DT-CJ-04, DT-FR-04, DT-JD-05) thì vào chua_xet trên bàn đó — kiểm ở test_b6_can_tai_huong."""
    mau, _ = duyet_1080()
    for _, c in XET6:
        assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen6():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET6 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = sum(("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})
                 for _, c in XET6 for i in range(len(c.dk)))
    tong_thieu1 = sum(len(c.dk) for _, c in XET6)
    # Câu không có bàn thật đủ điều kiện → T3 kiểm bằng điều kiện dựng tay (test_l5_dung_than.py). Lý do:
    # - DT-XR-04-甲: thiên can không bao giờ là 甲 trên Phi Bàn (Giáp ẩn dưới nghi), như DT-CR-03-甲.
    # - DT-RS-02 (天辅 宫 比和 天芮 宫): trên Phi Bàn 9 sao bay cùng nhau, 天芮 luôn ở cung đứng trước 天辅 2 bước theo
    #   Lạc Thư (辅 ở p thì 芮 ở p−2); 9 cặp cung đó không cặp nào cùng hành → câu sách không bao giờ xảy ra.
    # Kiểu "thiếu đúng 1 điều kiện" không có bàn thật: DT-DJ-04 thiếu điều kiện 0 (cần Trực Phù khắc 开门 mà hai cung
    # vẫn tương sinh — không thể) → dựng tay.
    khong_du = {c.ma for _, c in XET6} - co_du
    assert khong_du == KHONG_DU_Q6, sorted(khong_du)
    assert (len(co_du), len(XET6), thieu1, tong_thieu1) == TY_LE_Q6


KHONG_DU_Q6 = {"DT-XR-04-甲", "DT-RS-02"}
TY_LE_Q6 = (72, 74, 105, 107)  # SD-1: +DT-DJ-01, -03, XR-01, -02, RL-02, FY-02;  # (câu có bàn thật đủ, câu xét được, kiểu thiếu-1 có bàn thật, tổng kiểu thiếu-1)


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen6():
    mau, _ = duyet_1080()
    for _, c in CAU6:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: điều kiện nguyên tử mới: đủ / thiếu / không xét được ----
def _nc(i, huong=None, thang=True, ngay=True):
    b = lap_ban(*TAT_CA_BAN[i])
    nam, th, ng, sinh = tru_cua(i)
    l3 = trang_thai(b, ng, th)
    l4 = cach_cuc(b, l3, nam, th, ng)
    return NguCanh(b, nam, th if thang else None, ng if ngay else None, NguoiHoi(ngay_sinh=sinh), None, l3, l4, None,
                   frozenset(), huong)


def _tim(dk, muon, huong=True, **kw):
    """Bàn đầu tiên trong 1.080 bàn mà điều kiện dk cho kết quả muon."""
    for i in range(len(TAT_CA_BAN)):
        for h in (range(1, 10) if huong else (None,)):
            nc = _nc(i, h, **kw)
            try:
                d = danh_gia(nc, dk, {})
            except ChuaCoNguon:
                continue
            if d.dung is muon:
                return nc, d
    raise AssertionError(f"không bàn nào cho {dk} = {muon}")


def _khong_xet(nc, dk):
    try:
        return danh_gia(nc, dk, {}).dung is None
    except ChuaCoNguon:
        return True  # xet_cau đổi ChuaCoNguon thành điều kiện None


@pytest.mark.parametrize("dk", [("mon", "huong", "休"), ("cung_suy", "huong"), ("hanh_bi_hoa", "sao_tai:huong",
                                                                                "sao_dia_tai:huong"),
                                ("can_hop", "huong"), ("cat_mon", "can_tai:huong")])
def test_b6_huong_du_thieu_khong_xet(dk):
    nc, d = _tim(dk, True)
    assert d.bang_chung and str(nc.huong) in d.bang_chung
    _tim(dk, False)
    nc0 = _nc(0)  # không nhập hướng
    assert _khong_xet(nc0, dk)


def test_b6_huong_vi_tri():
    nc = _nc(5, 7)
    assert [v.cung for v in nc.vi_tri("huong")] == [7]
    assert nc.vi_tri("sao_tai:huong")[0].doi_tuong == f"sao:{nc.ban[7].thien_sao}"
    assert nc.vi_tri("sao_dia_tai:huong")[0].doi_tuong == f"sao:{nc.ban[7].sao_goc}"
    assert nc.vi_tri("can_tai:huong")[0].doi_tuong == f"can:{nc.ban[7].thien_can}"
    with pytest.raises(ChuaCoNguon):
        _nc(5).vi_tri("huong")
    with pytest.raises(ValueError):
        _nc(5, 10).vi_tri("huong")


def test_b6_cung_suy():
    dk = ("cung_suy", "mon:休")
    _, d = _tim(dk, True, huong=False)
    assert "休" in d.bang_chung or "囚" in d.bang_chung
    _, d = _tim(dk, False, huong=False)
    assert d.dung is False and "mon:休" in d.bang_chung
    assert danh_gia(_nc(0, thang=False), dk, {}).dung is None


def test_b6_hanh_bi_hoa():
    dk = ("hanh_bi_hoa", "sao:辅", "sao:冲")  # cùng Mộc: luôn 比和
    assert danh_gia(_nc(0), dk, {}).dung is True
    assert danh_gia(_nc(0), ("hanh_bi_hoa", "sao:辅", "sao:芮"), {}).dung is False
    assert _khong_xet(_nc(0), ("hanh_bi_hoa", "sao_tai:huong", "sao:芮"))


def test_b6_can_hop():
    dk = ("can_hop", "mon:开")
    _, d = _tim(dk, True, huong=False)
    assert "合" in d.bang_chung
    _tim(dk, False, huong=False)
    assert _khong_xet(_nc(0), ("can_hop", "huong"))


def test_b6_ngay():
    nc = _nc(0)
    duong = nc.ngay[0] in "甲丙戊庚壬"
    assert danh_gia(nc, ("ngay", "阳"), {}).dung is duong
    assert danh_gia(nc, ("ngay", "阴"), {}).dung is (not duong)
    nc1 = next(_nc(i) for i in range(1, 20) if (_nc(i).ngay[0] in "甲丙戊庚壬") != duong)
    assert danh_gia(nc1, ("ngay", "阳"), {}).dung is (not duong)
    assert danh_gia(_nc(0, ngay=False), ("ngay", "阳"), {}).dung is None


def test_b6_cung_tuong_sinh():
    dk = ("cung_tuong_sinh", "mon:开")
    _, d = _tim(dk, True, huong=False)
    assert "生" in d.bang_chung
    _tim(dk, False, huong=False)
    # Cả hai chiều: cung sinh yếu tố và yếu tố sinh cung (bổ sung L5b quyển 7, 06/11/2026: thử làm hỏng 'chỉ một chiều'
    # trước đây chỉ bị test kiểm bảng của script bắt — test hỏng giả)
    from kmdg.co_so import HANH_CUNG, HANH_MON
    from kmdg.l5_quan_he import quan_he_hanh
    for chieu in ("生", "被生"):
        i = next(i for i in range(len(TAT_CA_BAN)) if quan_he_hanh(HANH_CUNG[next(
            p for p in range(1, 10) if lap_ban(*TAT_CA_BAN[i])[p].mon == "开")], HANH_MON["开"]) == chieu)
        d = danh_gia(_nc(i), dk, {})
        assert d.dung is True and chieu in d.bang_chung, chieu
    # 太常 không có hành (CQ: 五行化气) → không xét được
    nc = next(_nc(i) for i in range(len(TAT_CA_BAN)) if TAT_CA_BAN[i][0] == "阳")
    assert danh_gia(nc, ("cung_tuong_sinh", "than:常"), {}).dung is None


def test_b6_can_tai_huong_mo_khong_co_bang():
    """Mộ của can ngoài tam kỳ: CQ chưa có bảng → câu DT-FR-04 (临星干入墓) không xét được nếu sao không nhập mộ."""
    for i in range(len(TAT_CA_BAN)):
        for h in range(1, 10):
            nc = _nc(i, h)
            if nc.ban[h].thien_can not in "乙丙丁":
                d = danh_gia(nc, ("mo", "can_tai:huong"), {})
                assert d.dung is None and f"can:{nc.ban[h].thien_can}" in d.bang_chung
                return
    raise AssertionError


# ---- GC-06 gắn vào 占降调 ----
def _jd(i, su_viec=()):
    b = lap_ban(*TAT_CA_BAN[i])
    nam, thang, ngay, sinh = tru_cua(i)
    return luan_doan(b, "DT-JD", nam, thang, ngay, su_viec=su_viec)


def test_gc06_ghi_chu_khi_du_va_cau_tham_da_ap():
    co = khong = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        kq = _jd(i)
        gc = [g for g in kq.giai_cuu if g.ma == "L5-GC-06"]
        tham = kq.ma_ap() & {"DT-JD-07", "DT-JD-08"}
        assert {g.cach for g in gc} <= tham  # chỉ gắn vào câu 参 đã áp
        assert tham <= kq.ma_ap()  # không xóa câu
        for g in gc:
            assert g.nguon == "CQ tr.pdf 49 [in 34]" and g.loi.endswith("虽参不妨")
            assert g.cung == next(p for p in range(1, 10) if lap_ban(*TAT_CA_BAN[i])[p].mon == "开")
        co += bool(gc)
        khong += bool(tham) and not gc
    assert co > 0 and khong > 0  # có bàn được giải và có bàn câu 参 áp mà không được giải


def test_gc06_vo_quan_dung_do_mon():
    for i in range(len(TAT_CA_BAN)):
        kq = _jd(i, {"武官"})
        gc = [g for g in kq.giai_cuu if g.ma == "L5-GC-06"]
        if gc:
            b = lap_ban(*TAT_CA_BAN[i])
            assert gc[0].cung == next(p for p in range(1, 10) if b[p].mon == "杜")
            return
    raise AssertionError("không bàn nào có GC-06 cho võ quan")


@pytest.mark.slow
def test_gc06_khong_ghi_chu_khi_khong_co_cau_tham():
    for i in range(len(TAT_CA_BAN)):
        kq = _jd(i)
        if not kq.ma_ap() & {"DT-JD-07", "DT-JD-08"}:
            assert not [g for g in kq.giai_cuu if g.ma == "L5-GC-06"]


# ---- khác ----
def test_khong_nhap_huong_khong_loi_va_canh_bao():
    b = lap_ban("阳", 3, "丙寅")
    for m in ("DT-FY", "DT-RL", "DT-FR", "DT-GY"):
        kq = luan_doan(b, m, "甲辰", "丙寅", "乙未", vai_ta=phia_ta_theo_sach(m) or "主")
        assert any("hướng" in c for c in kq.canh_bao), m
        assert not [c for c in kq.ap if any("huong" in d.ten for d in c.dieu_kien)]
    kq = luan_doan(b, "DT-FY", "甲辰", "丙寅", "乙未", vai_ta="客", huong=4)
    assert kq.chu_khach is not None and kq.vai["方"][0].cung == 4


def test_zf_loai_phan_luc_nham():
    assert "Lục Nhâm" in MUC["DT-ZF"].ghi_chu and all(c.dk[0][0] == "chua_ho_tro" for c in MUC["DT-ZF"].cau)

# -*- coding: utf-8 -*-
"""L5b quyển 11 (CQ tr.pdf 66–67, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 và T8 của mục mới chạy chung trong test_l5_dung_than.py. File này kiểm phần riêng của quyển: số mục (8 tiêu đề = 2 mục
L5a + 6 mục mới), danh sách chưa hỗ trợ, tỉ lệ bàn thật, yếu tố mới 'mon_tai:N' và 'ky_tai:N' (đủ / thiếu / không có),
giải cứu GC-05 (占避难) và GC-08 (占梦吉凶) gắn vào mục, 天网 của 占避难, 朱雀 ở âm độn (占雀噪), 元武 ở dương độn
(占生男女长命否), bảng tượng 8 cung của 占何怪. Quyển 11 không thêm điều kiện nguyên tử, không thêm đầu vào cho luan_doan.
"""
import dataclasses

import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg import l5_dung_than as ldt
from kmdg.l5_quan_he import cach_cat_tinh  # 吉格 theo QU-06 mới (sửa L-2b 08/11/2026)
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import nhap_mo, trang_thai
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_11, luan_doan
from tieu_de_quyen import LOAI_Q11, TIEU_DE_Q11
from kmdg.l5_quan_he import danh_gia
from kmdg.l5_yeu_to import NguCanh, NguoiHoi
from kmdg.loi import ChuaCoNguon

Q11 = [MUC[m] for m in QUYEN_11]
CAU11 = [(m, c) for m in Q11 for c in m.cau]
CHT11 = {c.ma for m, c in CAU11 if any(d[0] == "chua_ho_tro" for d in c.dk)}
XET11 = [(m, c) for m, c in CAU11 if c.ma not in CHT11]
L5A_Q11 = {"占胎息男女": "DT-TX", "占孕何日生": "DT-YS"}
AM = [i for i in range(len(TAT_CA_BAN)) if TAT_CA_BAN[i][0] == "阴"]
DUONG = [i for i in range(len(TAT_CA_BAN)) if TAT_CA_BAN[i][0] == "阳"]


# ---- B5: số mục ----
def test_b5_so_muc_quyen11():
    """8 tiêu đề trên ảnh tr.pdf 66–67 (ảnh in 卷十一) = 2 mục L5a + 6 mục L5b mới; không mục nào loại."""
    assert len(TIEU_DE_Q11) == 8 == len(set(TIEU_DE_Q11)) and LOAI_Q11 == {}
    assert sorted(m.ten for m in Q11) == sorted(set(TIEU_DE_Q11) - set(L5A_Q11)) and len(Q11) == 6
    assert all(MUC[ma].ten == ten and MUC[ma].dot == "L5a" for ten, ma in L5A_Q11.items())
    assert {m.ma for m in MUC.values() if 66 <= m.trang <= 67} == set(QUYEN_11) | set(L5A_Q11.values())
    assert all(66 <= m.trang <= 67 and all(66 <= c.trang <= 67 for c in m.cau) for m in Q11)
    assert len(CAU11) == 33


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q11:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT11)
        assert "V29" not in QT5[m.ma]["bien_the"]
        assert "V30" not in QT5[m.ma]["bien_the"], m.ma   # 11/12/2026: DT-BN 「日干」 trơn → tru:日
    for ma, muc in (("L5-GC-05", "DT-BN"), ("L5-GC-08", "DT-MM")):  # giải cứu đã lập trình, không còn "ghi nhận"
        r = QT5[ma]
        assert "06/11/2026" in r["trang_thai"] and "Ghi nhận" not in r["trang_thai"] and muc in r["noi_dung"]
        assert f"giải cứu {ma}" in QT5[muc]["noi_dung"]


# ---- B4: chưa hỗ trợ ----
CHT11_KY_VONG = set()   # SD-1 10/12/2026 mở theo L5-SD-05: DT-MM-02, DT-CM-02


def test_b4_danh_sach_chua_ho_tro():
    assert CHT11 == CHT11_KY_VONG
    for m, c in CAU11:
        if c.ma in CHT11:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]
        assert "ChuaCoNguon" not in QT5[c.ma]["trang_thai"]


@pytest.mark.parametrize("ma", sorted(CHT11_KY_VONG))
def test_b4_chua_ho_tro_luon_chua_xet(ma):
    muc = next(m.ma for m, c in CAU11 if c.ma == ma)
    for i in range(0, len(TAT_CA_BAN), 7):
        nam, thang, ngay, sinh = tru_cua(i)
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), huong=huong_cua(i))
        assert ma not in kq.ma_ap() and "ChuaHoTro" in dict((c.ma, l) for c, l in kq.chua_xet)[ma]


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET11:
        assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


# ---- B2, B3 ----
# Số đo trên 1.080 bàn (06/11/2026): mọi câu xét được có bàn thật đủ điều kiện. Kiểu "thiếu đúng 1" không có bàn thật:
# DT-BN-01 điều kiện 0 ('có 杜门': 杜门 luôn có trên bàn) → dựng tay trong test_l5_dung_than.py.
KHONG_DU = set()
THIEU_KHONG_CO = {("DT-BN-01", 0)}
TY_LE = (33, 33, 46, 47)  # SD-1 10/12/2026: câu nhóm C mở theo L5-SD-05 (DT-MM-02, DT-CM-02)


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen11():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET11 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = {(c.ma, i) for _, c in XET11 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})}
    assert {c.ma for _, c in XET11} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in XET11 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(XET11), len(thieu1), sum(len(c.dk) for _, c in XET11)) == TY_LE


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen11():
    mau, _ = duyet_1080()
    for _, c in CAU11:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: yếu tố mới mon_tai, ky_tai: đủ / thiếu / không có / không xét được ----
def _nc(i, ngay=True):
    b = lap_ban(*TAT_CA_BAN[i])
    nam, th, ng, sinh = tru_cua(i)
    l3 = trang_thai(b, ng, th)
    l4 = cach_cuc(b, l3, nam, th, ng)
    return NguCanh(b, nam, th, ng if ngay else None, NguoiHoi(ngay_sinh=sinh), None, l3, l4, None, frozenset(), None)


def _ky_tay(b, p):
    o = b[p]
    return sorted((l, c) for l, c in (("thiên", o.thien_can), ("ám", doi_giap(o.am_can, b.cuc.gio, b.tham_so)),
                                      ("địa", o.dia_can)) if c in "乙丙丁")


def test_b6_mon_tai_ky_tai_khop_tinh_tay():
    """'mon_tai:than:朱' = môn ở cung 朱雀; 'ky_tai:than:朱' = mọi tam kỳ (thiên, ám, địa) ở cung đó. Duyệt dương độn
    (có 朱雀): có bàn tam kỳ chỉ ở lớp ám / địa (lấy riêng thiên bàn thì ra khác), có bàn không có tam kỳ (rỗng)."""
    lop_duoi = rong = 0
    for i in DUONG[::3]:
        nc = _nc(i)
        b = nc.ban
        p = next(q for q in range(1, 10) if b[q].thien_than == "朱")
        assert [(v.cung, v.doi_tuong, v.lop) for v in nc.vi_tri("mon_tai:than:朱")] == [(p, f"mon:{b[p].mon}", "môn")]
        ky = sorted((v.lop, v.doi_tuong[4:]) for v in nc.vi_tri("ky_tai:than:朱"))
        assert ky == _ky_tay(b, p) and all(v.cung == p for v in nc.vi_tri("ky_tai:than:朱")), i
        lop_duoi += bool(ky) and not any(l == "thiên" for l, _ in ky)
        rong += not ky
    assert lop_duoi > 0 and rong > 0


def test_b6_mon_tai_ky_tai_dieu_kien_du_thieu_khong_co():
    """buc trên mon_tai = 迫 của môn đó (L3-BC-01); mo trên ky_tai = tam kỳ nhập mộ ở cung (V26). Đủ và thiếu đều gặp;
    âm độn không có 朱雀 → yếu tố rỗng → điều kiện thiếu ('không có trên bàn'), không lỗi."""
    gap = {"buc": [0, 0], "mo": [0, 0]}
    for i in DUONG[::2]:
        nc = _nc(i)
        b = nc.ban
        p = next(q for q in range(1, 10) if b[q].thien_than == "朱")
        buc = danh_gia(nc, ("buc", "mon_tai:than:朱"), {})
        assert buc.dung is any(t.ten == "迫" and t.doi_tuong == f"mon:{b[p].mon}" for t in nc.l3[p]), i
        mo = danh_gia(nc, ("mo", "ky_tai:than:朱"), {})
        assert mo.dung is any(nhap_mo(f"can:{c}", p, b.tham_so) for _, c in _ky_tay(b, p)), i
        gap["buc"][buc.dung] += 1
        gap["mo"][mo.dung] += 1
    assert all(a and b for a, b in gap.values()), gap
    nc = _nc(AM[0])
    assert nc.vi_tri("mon_tai:than:朱") == () == nc.vi_tri("ky_tai:than:朱")
    for loai, yt in (("buc", "mon_tai:than:朱"), ("mo", "ky_tai:than:朱")):
        d = danh_gia(nc, (loai, yt), {})
        assert d.dung is False and "không có trên bàn" in d.bang_chung
    with pytest.raises(ChuaCoNguon):  # hướng chưa nhập
        nc.vi_tri("mon_tai:huong")
    with pytest.raises(ValueError):  # yếu tố nhiều cung không làm cung 'X_tai:' được
        nc.vi_tri("ky_tai:can:戊@thiên,ám,địa")  # sửa L-2: 'can:戊' không '@' nay một cung (QU-01 thiên); ghi đủ lớp để có nhiều cung
    assert len(nc.vi_tri("ky_tai:can:戊")) >= 0  # không lỗi


# ---- GC-05 (占避难): cung của 日干 có 三奇吉格 → 「可救」 vào câu không thoát / bị bắt ----
GC05_CAU = {"DT-BN-05", "DT-BN-06", "DT-BN-10", "DT-BN-11"}


@pytest.mark.slow
def test_gc05_kha_cuu_cung_thoa_dieu_kien():
    """Duyệt đủ 1.080 bàn: GC-05 có ⇔ một câu của GC05_CAU đã áp và có một cung của 日干 得奇 + 吉格; mỗi câu đã áp một ghi
    chú, cung ghi là cung đầu tiên thỏa; câu không xóa. Sửa L-2 (QU-01 thiên bàn, anh Dũng duyệt PA1 08/11/2026): 日干 không
    nói lớp → một cung (thiên), nên không còn bàn "cung đầu không thỏa, cung sau thỏa" (trước sửa: có, khac_dau > 0)."""
    co = khac_dau = 0
    for i in range(len(TAT_CA_BAN)):
        nam, thang, ngay, sinh = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        l3 = trang_thai(b, ngay, thang)
        l4 = cach_cuc(b, l3, nam, thang, ngay)
        kq = luan_doan(b, "DT-BN", nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), l3=l3, l4=l4)
        vts = [v.cung for v in kq.vai["日干"]]
        thoa = [p for p in vts if _ky_tay(b, p) and bool(cach_cat_tinh(l4[p])[0])]
        da_ap = kq.ma_ap() & GC05_CAU
        gc = [g for g in kq.giai_cuu if g.ma == "L5-GC-05"]
        if da_ap and thoa:
            assert {g.cach for g in gc} == da_ap and {g.cung for g in gc} == {thoa[0]}, i
            assert all(g.nguon == "CQ tr.pdf 66 [in 51]" and "可救" in g.loi for g in gc)
            co += 1
            khac_dau += thoa[0] != vts[0]
        else:
            assert not gc, i
        assert len(vts) == 1, i
    assert co > 0 and khac_dau == 0


# ---- GC-08 (占梦吉凶): môn / thiên can ở cung 螣蛇 nhập mộ → ghi chú vào câu 凶 ----
def test_gc08_ngu_vi_cau_hung_chua_ho_tro():
    """SD-1 (10/12/2026) mở DT-MM-02 (凶门凶格, L5-SD-05): GC-08 chỉ hiện khi DT-MM-02 áp, và có hiện trên bàn thật."""
    gap = 0
    for i in range(0, len(TAT_CA_BAN), 9):
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), "DT-MM", *tru_cua(i)[:3])
        gc = [g for g in kq.giai_cuu if g.ma == "L5-GC-08"]
        assert not gc or "DT-MM-02" in kq.ma_ap(), i
        gap += bool(gc)
    assert gap > 0


def test_gc08_khi_cau_hung_ap_duoc(monkeypatch):
    """Thay DT-MM-02 bằng câu luôn áp (chỉ trong test) để kiểm phần máy của GC-08: có ghi chú ⇔ môn ở cung 螣蛇 nhập mộ hoặc
    thiên can ở đó nhập mộ (can ngoài tam kỳ chưa có bảng → không tính). Có bàn có và bàn không."""
    m = MUC["DT-MM"]
    gia = dataclasses.replace(m, cau=(m.cau[0], ldt.Cau("DT-MM-02", (("co", "蛇"),), m.cau[1].loi, m.cau[1].khoa, 67)))
    monkeypatch.setitem(ldt.MUC, "DT-MM", gia)
    gap = [0, 0]
    for i in range(0, len(TAT_CA_BAN), 2):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-MM", *tru_cua(i)[:3])
        p = kq.vai["蛇"][0].cung
        mo_mon = nhap_mo(f"mon:{b[p].mon}", p, b.tham_so)
        try:
            mo_can = nhap_mo(f"can:{b[p].thien_can}", p, b.tham_so)
        except ChuaCoNguon:
            mo_can = False
        gc = [g for g in kq.giai_cuu if g.ma == "L5-GC-08"]
        co = bool(mo_mon or mo_can)
        assert bool(gc) == co and all(g.cung == p and g.cach == "DT-MM-02" for g in gc), i
        gap[co] += 1
    assert all(gap), gap


# ---- 占避难: 天网 (địa 癸), 木被金克 ----
@pytest.mark.slow
def test_bn_thien_vong_can_dia_quy():
    """DT-BN-07…10 cần địa can 癸 ở cung 杜门 và đúng cung; DT-BN-11 (乾兑, 木被金克) không cần 癸. Duyệt đủ 1.080 bàn; có
    bàn 杜门 ở 震巽 mà không có 癸 (bỏ 癸 thì ra khác) và bàn 乾兑 không 癸 mà DT-BN-11 vẫn áp."""
    nhom = {"DT-BN-07": {1, 2}, "DT-BN-08": {6, 7}, "DT-BN-09": {8, 9}, "DT-BN-10": {3, 4}}
    khong_quy = {"10": 0, "11": 0}
    for i in range(len(TAT_CA_BAN)):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-BN", *tru_cua(i)[:3])
        p = next(q for q in range(1, 10) if b[q].mon == "杜")
        quy = b[p].dia_can == "癸"
        for ma, cs in nhom.items():
            assert (ma in kq.ma_ap()) == (quy and p in cs), (i, ma)
        assert ("DT-BN-11" in kq.ma_ap()) == (p in (6, 7))
        khong_quy["10"] += p in (3, 4) and not quy
        khong_quy["11"] += p in (6, 7) and not quy
    assert all(khong_quy.values())


# ---- 占雀噪: âm độn không có 朱雀; 占生男女长命否: dương độn không có 元武 ----
def test_qz_am_don_khong_co_chu_tuoc():
    for i in AM[::11]:
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), "DT-QZ", *tru_cua(i)[:3])
        assert kq.vai["朱"] == () == kq.vai["雀门"] == kq.vai["雀奇"]
        assert not kq.ma_ap() & {"DT-QZ-01", "DT-QZ-02", "DT-QZ-03", "DT-QZ-04"}  # 「无所关系」 cũng không, vì không có 朱雀
    gap = 0
    for i in DUONG[::5]:
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), "DT-QZ", *tru_cua(i)[:3])
        gap += "DT-QZ-04" in kq.ma_ap()
    assert gap > 0


def test_cm_duong_don_khong_co_nguyen_vu():
    co_am = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-CM", *tru_cua(i)[:3])
        p = kq.vai["生时"][0].cung
        if b.cuc.don == "阳":
            assert b[p].thien_than != "元"
        co_am += b.cuc.don == "阴" and b[p].thien_than == "元" and b[p].thien_sao != "蓬"
    assert co_am > 0


# ---- 占何怪: bảng tượng 8 cung ----
TEN_CUNG = {1: "坎", 2: "坤", 3: "震", 4: "巽", 6: "乾", 7: "兑", 8: "艮", 9: "离"}
DAU_LOI = {1: "为水怪", 8: "石怪", 3: "木怪", 4: "花妖", 9: "火怪", 2: "老妇", 7: "飞禽", 6: "猪"}


def test_hg_bang_tuong_tam_cung():
    cau = {next(iter(c.dk[0][2])): c for c in MUC["DT-HG"].cau if c.ma.startswith("DT-HG-01-")}
    assert sorted(cau) == sorted(TEN_CUNG)
    for p, c in cau.items():
        assert c.ma == f"DT-HG-01-{p}" and c.loi.startswith(DAU_LOI[p]), c.ma
    gap5 = 0
    for i in range(0, len(TAT_CA_BAN), 4):
        b = lap_ban(*TAT_CA_BAN[i])
        p = next(q for q in range(1, 10) if b[q].thien_than == "蛇")
        ap = {m for m in luan_doan(b, "DT-HG", *tru_cua(i)[:3]).ma_ap() if m.startswith("DT-HG-01-")}
        assert ap == ({f"DT-HG-01-{p}"} if p != 5 else set()), i
        gap5 += p == 5
    assert gap5 > 0

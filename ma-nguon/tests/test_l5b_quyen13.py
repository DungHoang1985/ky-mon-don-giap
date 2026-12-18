# -*- coding: utf-8 -*-
"""L5b quyển 13 (CQ tr.pdf 71–75, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục (21 tiêu đề = 20 mục mới + 捉贼法 loại; 又甘氏占晴雨 là mục
riêng), danh sách chưa hỗ trợ / ChuaCoNguon, tỉ lệ bàn thật, mở rộng yếu tố 'X_tai:Y@lớp' (B6), ứng kỳ UK-08 tin 景门 / 朱雀
(tr.pdf 73), giải cứu GC-07 (占宿店吉凶), vai đổi theo việc, cấu trúc bàn làm điều kiện luôn đúng / luôn sai, và các chỗ cần
phân biệt hai cách tính (duyệt nhiều bàn, đòi có bàn mà hai cách cho kết quả khác nhau).
"""
import pytest
from l5_chung import CO_VIEC, QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.l5_quan_he import cach_cat_tinh  # 吉格 theo QU-06 mới (sửa L-2b 08/11/2026)
from kmdg.co_so import HANH_CAN, HANH_SAO, KHAC
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import cung_khong, trang_thai
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_13, TU_MO, Cau, luan_doan, vai_cua, xet_cau
from tieu_de_quyen import LOAI_Q13, TIEU_DE_Q13
from kmdg.l5_quan_he import danh_gia, noi_ngoai
from kmdg.l5_ung_ky import canh_cach, ke_tiep
from kmdg.l5_yeu_to import NguCanh, NguoiHoi
from kmdg.loi import ChuaCoNguon

Q13 = [MUC[m] for m in QUYEN_13]
CAU13 = [(m, c) for m in Q13 for c in m.cau]
CHT13 = {c.ma for m, c in CAU13 if any(d[0] == "chua_ho_tro" for d in c.dk)}
XET13 = [(m, c) for m, c in CAU13 if c.ma not in CHT13]


def _ban(i):
    nam, thang, ngay, sinh = tru_cua(i)
    return lap_ban(*TAT_CA_BAN[i]), (nam, thang, ngay, sinh)


def _kq(i, muc, **kw):
    b, (nam, thang, ngay, sinh) = _ban(i)
    return b, luan_doan(b, muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), huong=huong_cua(i), **kw)


def _nc(i, su_viec=()):
    b, (nam, thang, ngay, sinh) = _ban(i)
    l3 = trang_thai(b, ngay, thang)
    return NguCanh(b, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), None, l3, cach_cuc(b, l3, nam, thang, ngay), None,
                   frozenset(su_viec), huong_cua(i))


def _cau(ma):
    return next((m, c) for m, c in CAU13 if c.ma == ma)


# ---- B5: số mục ----
def test_b5_so_muc_quyen13():
    """21 tiêu đề trên ảnh tr.pdf 71–75 = 20 mục mới + 捉贼法 (loại: bài ca bảng cố định); 又甘氏占晴雨 là mục riêng."""
    assert len(TIEU_DE_Q13) == 21 == len(set(TIEU_DE_Q13)) and set(LOAI_Q13) == {"捉贼法"} and LOAI_Q13["捉贼法"]
    assert sorted(m.ten for m in Q13) == sorted(set(TIEU_DE_Q13) - set(LOAI_Q13)) and len(Q13) == 20
    assert "又甘氏占晴雨" in {m.ten for m in Q13} and "占雨有无" in {m.ten for m in Q13}
    assert {m.ma for m in MUC.values() if 71 <= m.trang <= 75} == set(QUYEN_13)
    assert all(71 <= m.trang <= 75 and all(71 <= c.trang <= 75 for c in m.cau) for m in Q13)
    assert len(CAU13) == 184 and sum(not m.dot.startswith("L5c") for m in MUC.values()) == 123  # L5a + L5b; L5c đếm riêng


# ---- B1: bảng quy tắc ----
CCN13 = {"DT-YW-07", "DT-BT-05", "DT-BT-06", "DT-SU-04"}  # cả câu hoặc một vế cần bảng sách chưa có


def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q13:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT13)
            assert ("ChuaCoNguon" in r["trang_thai"]) == (c.ma in CCN13), c.ma
    for m in Q13:  # V29 chỉ ở 占人来请可去否 (值符、天乙分主客); V30 ở mục có 日干 của người hỏi
        assert ("V29" in QT5[m.ma]["bien_the"]) == (m.ma == "DT-LQ"), m.ma
        assert ("V30" in QT5[m.ma]["bien_the"]) == (m.ma in ("DT-ZB", "DT-DM")), m.ma   # 11/12/2026: SF, YB, LQ, QD ghi 「日干」 trơn → tru:日; ZB 「其年命日干」, DM 「本人日干」
    uk = QT5["L5-UK-08"]
    assert "景门所乘之干" in uk["noi_dung"] and "朱雀所带之干" in uk["noi_dung"] and "看景门所乘之千为得信之日" in uk["nguon_phu"]
    gc = QT5["L5-GC-07"]
    assert "DT-SU" in gc["noi_dung"] and "06/11/2026" in gc["trang_thai"] and gc["vi_tri"] == "tr.pdf 75"
    assert "L5-GC-07" in QT5["DT-SU"]["noi_dung"]


# ---- B4: chưa hỗ trợ, ChuaCoNguon ----
CHT13_KY_VONG = {"DT-FQ-04",   # 「见水 / 火 / 木 / 金」 không nói hành của gì
                 "DT-GQ-01", "DT-GQ-02", "DT-GQ-04",   # 阳宫 / 阴宫 / 三局 / 沐浴 không định nghĩa
                 "DT-GQ-05",   # 「天蓬、休门」 không nói ở đâu
                 "DT-GQ-06", "DT-GQ-07",   # 沐浴; 冲合 với gì
                 "DT-ZB-05",   # 「干神合」
                 "DT-DU-01", "DT-DU-02"}   # 「前一宫」 theo thứ tự nào; SD-1 10/12/2026 mở theo L5-SD-05: DT-SU-04


def test_b4_danh_sach_chua_ho_tro():
    assert CHT13 == CHT13_KY_VONG
    for m, c in CAU13:
        if c.ma in CHT13:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]


@pytest.mark.parametrize("ma", sorted(CHT13_KY_VONG | {"DT-YW-07"}))
def test_b4_chua_ho_tro_va_ccn_ca_cau_luon_chua_xet(ma):
    muc = next(m.ma for m, c in CAU13 if c.ma == ma)
    loai = "ChuaCoNguon" if ma == "DT-YW-07" else "ChuaHoTro"
    for i in range(0, len(TAT_CA_BAN), 7):
        _, kq = _kq(i, muc)
        assert ma not in kq.ma_ap() and loai in dict((c.ma, l) for c, l in kq.chua_xet)[ma]


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET13:
        if c.ma != "DT-YW-07":
            assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


@pytest.mark.parametrize("ma", ["DT-BT-05", "DT-BT-06"])
def test_b4_mot_ve_chua_co_nguon_khong_bao_gio_thieu_vi_ve_do(ma):
    """「逢衰墓」: vế 墓 của 癸 chưa có bảng → điều kiện 衰墓 không bao giờ sai (đúng khi cung 休囚, còn lại không xét được); có cả
    bàn đúng và bàn không xét được."""
    _, c = _cau(ma)
    gap = set()
    for i in range(0, len(TAT_CA_BAN), 3):
        nc = _nc(i)
        d = danh_gia(nc, c.dk[0], MUC["DT-BT"].vai).dung
        assert d is not False, i
        gap.add(d)
    assert gap == {True, None}


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
# Số đo trên 1.080 bàn (06/11/2026). Câu không có bàn thật đủ điều kiện: DT-YW-07 (cả câu ChuaCoNguon: 月将加时, 劫煞), DT-SF-02
# (返吟 cả bàn: Phi Bàn V17 (a) không có, như DT-SW-02), DT-FQ-03-5 (Trung 5 không có chi nên không bao giờ 空亡). Kiểu "thiếu
# đúng 1" không có bàn thật (dựng tay trong test_l5_dung_than.py): 3 kiểu của DT-FQ-03-5 (vế 空亡 luôn sai), DT-YW-07, 2 câu có vế
# ChuaCoNguon (DT-BT-05, 06: điều kiện không bao giờ sai), và 3 câu 'có X' luôn đúng vì X luôn có trên bàn (天蓬, 景门, 杜门): câu
# nêu phương / mốc, không phải câu điều kiện (như DT-BD-01, DT-NB-01 quyển 10).
KHONG_DU = {"DT-YW-07", "DT-SF-02", "DT-FQ-03-5"}
THIEU_KHONG_CO = {("DT-SU-04", 0),  # SD-1: vế 休囚废 / 没 (没 chưa có bảng → không bao giờ thiếu riêng)
                  ("DT-FQ-03-5", 0), ("DT-FQ-03-5", 1), ("DT-FQ-03-5", 2), ("DT-YW-07", 0), ("DT-BT-05", 0),
                  ("DT-BT-06", 0), ("DT-ZN-08", 0), ("DT-ZM-09", 0), ("DT-BH-01", 0)}
TY_LE = (171, 174, 256, 266)  # SD-1 10/12/2026: +DT-SU-04;  # (câu có bàn đủ, câu xét được, kiểu thiếu đúng 1 có bàn thật, tổng kiểu)


def _ty_le():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET13 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = {(c.ma, i) for _, c in XET13 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})}
    return co_du, thieu1


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen13():
    co_du, thieu1 = _ty_le()
    assert {c.ma for _, c in XET13} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in XET13 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(XET13), len(thieu1), sum(len(c.dk) for _, c in XET13)) == TY_LE


def test_b2_cau_truc_ban_lam_dieu_kien_luon_dung_luon_sai():
    """Lý do của các kiểu không có bàn thật: Trung 5 không bao giờ 空亡 (không có chi); 天蓬, 景门, 杜门 luôn có trên bàn."""
    for i in range(0, len(TAT_CA_BAN), 5):
        nc = _nc(i)
        assert danh_gia(nc, ("khong", "cung:5"), {}).dung is False
        for yt in ("sao:蓬", "mon:景", "mon:杜"):
            assert danh_gia(nc, ("co", yt), {}).dung is True


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen13():
    mau, _ = duyet_1080()
    for _, c in CAU13:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: yếu tố 'X_tai:Y@lớp' (lớp thuộc Y) ----
@pytest.mark.slow
def test_b6_tai_lop_thuoc_yeu_to_trong():
    """'mon_tai:can:癸@thiên' = môn ở cung thiên 癸 (trước đây '@thiên' bị tách ra khỏi Y → Y có 2–3 cung → lỗi). Đủ / thiếu /
    không xét được qua một điều kiện ('khac_cung' của môn đó); cú pháp cũ 'can:X@lớp' không đổi; Y nhiều cung vẫn báo lỗi."""
    gap = set()
    for i in range(0, len(TAT_CA_BAN), 3):
        nc = _nc(i)
        b = nc.ban
        p = next(q for q in range(1, 10) if b[q].thien_can == "癸")
        (v,) = nc.vi_tri("mon_tai:can:癸@thiên")
        assert (v.cung, v.doi_tuong) == (p, f"mon:{b[p].mon}")
        (s,) = nc.vi_tri("sao_tai:nguoi:日干@địa")
        q = next(q for q in range(1, 10) if b[q].dia_can == doi_giap(nc.nguoi.ngay_sinh[0], nc.nguoi.ngay_sinh, b.tham_so))
        assert (s.cung, s.doi_tuong) == (q, f"sao:{b[q].thien_sao}")
        assert {x.lop for x in nc.vi_tri("can:癸@thiên")} == {"thiên"}
        d = danh_gia(nc, ("khac_cung", "mon_tai:can:癸@thiên"), {})
        gap.add(d.dung)
    assert gap == {True, False}
    b = lap_ban(*TAT_CA_BAN[0])
    c = Cau("THU", (("khac_cung", "mon_tai:tru:日@thiên"),), "", "", 72)
    loai, cl, _ = xet_cau(NguCanh(b), c, {}, nguon="thử")  # thiếu trụ ngày → ChuaCoNguon → không xét được
    assert loai == "chua_xet" and cl.dieu_kien[0].dung is None
    nc = _nc(0)
    nhieu = [i for i in range(len(TAT_CA_BAN)) if len({v.cung for v in _nc(i).vi_tri("nguoi:日干@ám")}) > 1]
    assert nhieu  # ám can có thể ở hai cung (甲 đổi thành nghi): lý do MON_SAO (占人来请) không xét ám
    with pytest.raises(ValueError):
        _nc(nhieu[0]).vi_tri("mon_tai:nguoi:日干@ám")
    assert nc.vi_tri("mon_tai:can:癸@thiên")


# ---- UK-08: tin 景门 / 朱雀 (tr.pdf 73) ----
@pytest.mark.slow
@pytest.mark.parametrize("muc", ["DT-ZM", "DT-NY"])
def test_uk08_tin_canh_mon_chu_tuoc(muc):
    """占走失骡马驴疋车船 「再看景门所乘之干，为得信之日」, 占走失牛羊 「再看朱雀所带之干是何干，即何日有信」: mốc = thiên can ở cung
    景门 / 朱雀, tầng ngày, nguồn tr.pdf 73. Đủ 1.080 bàn so tính tay; 朱雀 chỉ ở dương độn; mục khác không có mốc này."""
    co = khong = 0
    for i in range(len(TAT_CA_BAN)):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, muc, nam, thang, ngay)
        if muc == "DT-ZM":
            ps = [p for p in range(1, 10) if b[p].mon == "景"]
        else:
            ps = [p for p in range(1, 10) if b[p].thien_than == "朱"]
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        assert [(m.moc, m.tang) for m in uk] == [(b[p].thien_can, "ngày") for p in ps], i
        assert all((m.lan_ke_tiep, m.so_buoc) == ke_tiep(ngay, m.moc) and m.nguon == "CQ tr.pdf 73 [in 58]" for m in uk)
        co += bool(uk)
        khong += not uk
        if muc == "DT-NY":
            assert bool(uk) == (b.cuc.don == "阳")
    assert co and (khong if muc == "DT-NY" else co == len(TAT_CA_BAN))
    b, (nam, thang, ngay, _) = _ban(4)
    for m in ("DT-HW", "DT-BH", "DT-JQ"):
        assert not [x for x in luan_doan(b, m, nam, thang, ngay).ung_ky if x.ma == "L5-UK-08"], m
    assert not [x for x in luan_doan(b, "DT-ZM", nam, thang, None).ung_ky if x.ma == "L5-UK-08"]  # thiếu trụ ngày


# ---- GC-07 (占宿店吉凶) ----
@pytest.mark.slow
def test_gc07_tinh_tay():
    """「如恶星克时干而时干遇三奇并诸吉格，虽有恶意，亦不敢害」: cùng một cung của 时干 có 蓬 / 英 / 柱 (sao khắc hành 时干), 得奇 và
    có 吉格 → ghi chú GC-07 vào DT-SU-01 (câu vẫn còn). Đủ 1.080 bàn so tính tay; có bàn có và bàn DT-SU-01 áp mà không có."""
    co = chi_ap = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        b = nc.ban
        _, kq = _kq(i, "DT-SU")
        can = doi_giap(b.cuc.gio[0], b.cuc.gio, b.tham_so)
        cung = []
        for v in nc.vi_tri("tru:时"):
            o = b[v.cung]
            ky = any(c in "乙丙丁" for c in (o.thien_can, doi_giap(o.am_can, b.cuc.gio, b.tham_so), o.dia_can))
            cat = bool(cach_cat_tinh(nc.l4[v.cung])[0])
            if o.thien_sao in "蓬英柱" and KHAC[HANH_SAO[o.thien_sao]] == HANH_CAN[can] and ky and cat:
                cung.append(v.cung)
        gc = [g for g in kq.giai_cuu if g.ma == "L5-GC-07"]
        ap = "DT-SU-01" in kq.ma_ap()
        assert bool(gc) == (bool(cung) and ap), i
        if gc:
            assert gc[0].cung == cung[0] and gc[0].cach == "DT-SU-01" and gc[0].nguon == "CQ tr.pdf 75 [in 60]" and ap
        co += bool(gc)
        chi_ap += ap and not gc
    assert co and chi_ap


# ---- vai đổi theo việc ----
@pytest.mark.parametrize("muc,viec,vai,yt", [("DT-ZB", "幼女", "人", "sao:柱"), ("DT-ZQ", "失婢", "人", "sao:芮")])
def test_vai_theo_viec(muc, viec, vai, yt):
    assert vai_cua(MUC[muc], ())[vai] != yt and vai_cua(MUC[muc], (viec,))[vai] == yt
    _, kq = _kq(11, muc, su_viec=(viec,))
    assert [v.doi_tuong for v in kq.vai[vai]] == [yt]


def test_fq_can_lap_xuan():
    """占何方丰歉 「以立春时刻建起天地二盘」: không cho biết bàn lập ở thời khắc 立春 thì không câu nào áp (máy không tự kiểm)."""
    assert "立春时刻" in CO_VIEC
    for i in range(0, len(TAT_CA_BAN), 9):
        _, kq = _kq(i, "DT-FQ")
        assert not kq.ma_ap()
        _, kq = _kq(i, "DT-FQ", su_viec=("立春时刻",))
        assert len({c.ma.rsplit("-", 1)[1] for c in kq.ap}) == len({c.ma for c in kq.ap})  # mỗi cung tối đa 1 câu
        assert kq.ap


# ---- các chỗ cần phân biệt hai cách tính ----
def test_bt_thoi_cung_dia_va_thien_khac_nhau():
    """占捕逃: 「此时宫地盘克六癸 … 易见」 nhưng 「时宫克六癸宫 … 难寻」 — đọc cùng một cung thì hai câu ngược nhau, nên 「时宫地盘」 = cung
    địa can giờ, 「时宫」 = cung thiên can giờ (anh Dũng duyệt 08/11/2026). Cung địa can giờ = cung Trực Phù thiên bàn (cả 1.080 bàn); có bàn
    hai cung khác nhau và DT-BT-08 đổi kết quả nếu đọc 「时宫地盘」 là thiên."""
    _, c = _cau("DT-BT-08")
    vai = dict(MUC["DT-BT"].vai)
    khac = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        (d,) = nc.vi_tri("tru:时@địa")
        assert d.cung == nc.ban.cung_can_gio
        a = danh_gia(nc, c.dk[0], vai).dung
        t = danh_gia(nc, c.dk[0], {**vai, "时地": "tru:时@thiên"}).dung
        khac += a != t
    assert khac


@pytest.mark.slow
def test_tu_mo_la_cung_khong_phai_nhap_mo():
    """「四墓」 đọc là 4 cung 辰戌丑未 (2, 4, 6, 8), không phải nhập mộ (anh Dũng duyệt 08/11/2026): có bàn DT-ZN-09 (落空、四墓难寻) ra khác nếu đọc
    nhập mộ của 天蓬 (L3-NM-03); câu áp khớp tính tay."""
    assert TU_MO == {2, 4, 6, 8}
    khac = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        b = nc.ban
        p = next(q for q in range(1, 10) if b[q].thien_sao == "蓬")
        _, kq = _kq(i, "DT-ZN")
        dung = p in TU_MO or p in cung_khong(b.cuc.gio) or p in cung_khong(nc.ngay)
        assert ("DT-ZN-09" in kq.ma_ap()) == dung, i
        khac += (p in TU_MO) != danh_gia(nc, ("mo", "sao:蓬"), {}).dung
    assert khac


def test_jq_02_vuong_cua_sao_anh():
    """占久雨不晴 「若乘天英旺相之宫，晴速」: vượng suy của sao 天英 (V27), không phải của cung: có bàn hai cách ra khác."""
    khac = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        nc = _nc(i)
        khac += danh_gia(nc, ("vuong", "sao:英"), {}).dung != danh_gia(nc, ("cung_vuong", "sao:英"), {}).dung
    assert khac


def test_zm_07_cung_thuong_mon_khong_bao_gio_cat_mon():
    """「伤门…而乘奇门旺相气」: cung 伤门 luôn có môn 伤 (không phải 吉门) nên 「奇门」 chỉ còn 得奇; có bàn 得奇 và bàn không."""
    gap = [0, 0]
    for i in range(0, len(TAT_CA_BAN), 2):
        nc = _nc(i)
        assert danh_gia(nc, ("cat_mon", "mon:伤"), {}).dung is False
        gap[danh_gia(nc, ("dac_ky", "mon:伤"), {}).dung] += 1
    assert all(gap)


@pytest.mark.slow
def test_bh_canh_cach_noi_ngoai_theo_cung_uk01():
    """占补盗获否 「庚格在内获速，在外获迟」: cung 庚 của UK-01 (ngày dương thiên 庚, ngày âm địa 庚) nội / ngoại theo độn. Đủ 1.080
    bàn so canh_cach(); có bàn trong, bàn ngoài."""
    gap = {"内": 0, "外": 0}
    for i in range(len(TAT_CA_BAN)):
        b, (nam, thang, ngay, _) = _ban(i)
        _, kq = _kq(i, "DT-BH")
        cg = canh_cach(b, ngay)
        thanh = not cg.bat_cach
        nn = noi_ngoai(cg.cung, b.cuc.don)
        assert ("DT-BH-12" in kq.ma_ap()) == (thanh and nn == "内"), i
        assert ("DT-BH-13" in kq.ma_ap()) == (thanh and nn == "外"), i
        if thanh and nn:
            gap[nn] += 1
    assert all(gap.values())


@pytest.mark.slow
def test_yw_10_dat_khac_nham():
    """占雨有无 「或为地盘所在之干克制者，主微雨」: địa can ở cung thiên 壬 khắc 壬 (水) = can Thổ; khớp tính tay; có bàn áp."""
    ap = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        b, kq = _kq(i, "DT-YW")
        p = next(q for q in range(1, 10) if b[q].thien_can == "壬")
        dung = KHAC[HANH_CAN[b[p].dia_can]] == "水"
        assert ("DT-YW-10" in kq.ma_ap()) == dung, i
        ap += dung
    assert ap


def test_lq_chu_khach_va_huong():
    """占人来请可去否: 「来方」 = hướng nhập (QU-11): không nhập hướng → ba câu không xét được; 「值符、天乙分主客」 → chủ–khách khi
    người dùng chọn phía ta."""
    b, (nam, thang, ngay, sinh) = _ban(3)
    kq = luan_doan(b, "DT-LQ", nam, thang, ngay, NguoiHoi(ngay_sinh=sinh))
    assert {c.ma for c, _ in kq.chua_xet} == {"DT-LQ-01", "DT-LQ-02", "DT-LQ-03"} and not kq.ap
    _, kq = _kq(3, "DT-LQ", vai_ta="主")
    assert kq.chu_khach is not None and kq.ap
    with pytest.raises(ChuaCoNguon):
        NguCanh(b, nam, thang, ngay).vi_tri("mon_tai:huong")

# -*- coding: utf-8 -*-
"""L5b quyển 7 (CQ tr.pdf 52–54, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục, danh sách chưa hỗ trợ / chưa có nguồn, tỉ lệ bàn
thật, điều kiện nguyên tử mới (ton_tai, mua, chua_co_nguon; yếu tố tu_duy), luật ứng kỳ 四维长生 (UK-08), V29 (c) của
占迁移吉凶, cung 3 của 占船主善恶.
Quyển 7 không thêm đầu vào mới cho luan_doan (「出门之日」 = ngày lập bàn), nên các chỗ test dựng lại luan_doan từ
duyet_1080 (test_l5_chan_c6_c7.py) không phải sửa.
"""
import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.l5_quan_he import cach_cat_tinh  # 吉格 theo QU-06 mới (sửa L-2b 08/11/2026)
from kmdg.co_so import HANH_CAN, LUC_THAP, doi_xung
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_7, luan_doan
from tieu_de_quyen import LOAI_Q7, TIEU_DE_Q7
from kmdg.l5_quan_he import danh_gia
from kmdg.l5_ung_ky import ke_tiep
from kmdg.l5_yeu_to import TU_DUY, NguCanh, NguoiHoi, cung_tu_duy
from cong_cu.quet_1080 import nguoi_quet  # noqa: E402  (V30 chu sach: nam + ngay sinh nhu phep quet)
from kmdg.loi import ChuaCoNguon

Q7 = [MUC[m] for m in QUYEN_7]
CAU7 = [(m, c) for m in Q7 for c in m.cau]
CHT7 = {c.ma for m, c in CAU7 if any(d[0] == "chua_ho_tro" for d in c.dk)}
CCN7 = {c.ma for m, c in CAU7 if any(d[0] == "chua_co_nguon" for d in c.dk)}
XET7 = [(m, c) for m, c in CAU7 if c.ma not in CHT7]


# ---- B5: số mục ----
def test_b5_so_muc_quyen7():
    """15 tiêu đề trên ảnh = 1 mục L5a (占行人归期) + 14 mục L5b; không mục nào loại."""
    assert len(TIEU_DE_Q7) == 15 == len(set(TIEU_DE_Q7)) and LOAI_Q7 == {}
    ten7 = [m.ten for m in Q7]
    ten_l5a = {m.ten for m in MUC.values() if m.dot == "L5a" and 52 <= m.trang <= 54}
    assert len(Q7) == 14 and ten_l5a == {"占行人归期"}
    assert sorted(ten7 + sorted(ten_l5a)) == sorted(TIEU_DE_Q7)
    assert all(52 <= m.trang <= 54 and all(52 <= c.trang <= 54 for c in m.cau) for m in Q7)
    assert len(CAU7) == 73


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q7:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT7)
            assert ("ChuaCoNguon" in r["trang_thai"]) == (c.ma in CCN7)
    qu = QT5["L5-QU-14"]
    assert "四维长生" in qu["chu_de_nho"] and qu["vi_tri"] == "tr.pdf 54" and "土亦长生坤" in qu["nguon_phu"]
    assert "占出外预定归期" in QT5["L5-UK-08"]["noi_dung"]


# ---- B4: chưa hỗ trợ / chưa có nguồn ----
CHT7_KY_VONG = {"DT-JA-02"}  # SD-1 10/12/2026 mở theo L5-SD-05: DT-CH-04;  # DT-TY-07 lập trình sau khi anh Dũng duyệt 06/11/2026
CCN7_KY_VONG = {"DT-XW-07"}


def test_b4_danh_sach_chua_ho_tro_chua_co_nguon():
    assert CHT7 == CHT7_KY_VONG and CCN7 == CCN7_KY_VONG
    for m, c in CAU7:
        if c.ma in CHT7:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma  # chỉ một điều kiện ChuaHoTro, có lý do
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]
        if c.ma in CCN7:
            ly_do = next(d[1] for d in c.dk if d[0] == "chua_co_nguon")
            assert "chưa có bảng" in ly_do and ly_do in QT5[c.ma]["ghi_chu"]


@pytest.mark.parametrize("ma", sorted(CHT7_KY_VONG | CCN7_KY_VONG))
def test_b4_khong_bao_gio_ap(ma):
    """Câu ChuaHoTro luôn vào chua_xet; câu ChuaCoNguon không bao giờ áp (thiếu điều kiện khác thì không áp, đủ thì
    vào chua_xet với lý do ChuaCoNguon)."""
    muc = next(m.ma for m, c in CAU7 if c.ma == ma)
    gap_ccn = False
    for i in range(0, len(TAT_CA_BAN), 7):
        nam, thang, ngay, sinh = tru_cua(i)
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), muc, nam, thang, ngay, nguoi_quet(sinh, TAT_CA_BAN[i]), huong=huong_cua(i))
        ly_do = dict((c.ma, l) for c, l in kq.chua_xet)
        assert ma not in kq.ma_ap()
        if ma in CHT7_KY_VONG:
            assert "ChuaHoTro" in ly_do[ma]
        elif ma in ly_do:
            gap_ccn |= "ChuaCoNguon" in ly_do[ma]
    assert ma in CHT7_KY_VONG or gap_ccn


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET7:
        if c.ma not in CCN7:
            assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen7():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET7 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = sum(("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})
                 for _, c in XET7 for i in range(len(c.dk)))
    tong_thieu1 = sum(len(c.dk) for _, c in XET7)
    # Câu không có bàn thật đủ điều kiện → T3 kiểm bằng điều kiện dựng tay (test_l5_dung_than.py). Lý do:
    # - DT-XW-07: điều kiện 「死绝之气」 cần bảng sách chưa có (ChuaCoNguon) → không bao giờ đủ.
    # Kiểu "thiếu đúng 1 điều kiện" không có bàn thật → dựng tay:
    # - DT-YD-01 điều kiện 0 (cung 四维 luôn có khi có trụ ngày);
    # - DT-XW-07 điều kiện 0 và 1 (điều kiện ChuaCoNguon luôn None, không bao giờ True hay False);
    # - DT-YY-01 điều kiện 2 (开门 得奇) và 3 (开门 吉格): Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1), 日干 nay một cung → không còn bàn thật thiếu đúng một
    #   trong hai điều kiện này (máy đo bằng so 1.080 bàn trước / sau sửa); thiếu-1 94 → 92.
    #   Sửa L-2b 08/11/2026 (QU-06 mới, anh Dũng duyệt): 吉格 bỏ cách cát mất tác dụng → DT-YY-01 điều kiện 3 lại có bàn thật
    #   thiếu đúng điều kiện này (so 1.080 bàn trước / sau sửa: chỉ đổi DT-YY-01 ở quyển 7); thiếu-1 92 → 93.
    # - DT-TY-06 (phiên 32, 11/12/2026, V30 theo chữ sách): vai 日干 trơn nay là can ngày lập bàn (tru:日). Bộ trụ 0 của lượt duyệt này
    #   gắn can ngày với can giờ (ngày = chỉ số giờ × 7 + 5) nên 癸日 chỉ đi với giờ 丙 — không bàn nào có 螣蛇夭矫 (癸 trên 丁) ở cung
    #   日干. Quét đủ 3 bộ trụ (cong_cu/do_cau_chet) thì câu áp 18 / 1.080 bàn — kiểm ngay dưới đây, không chỉ ghi tên.
    khong_du = {c.ma for _, c in XET7} - co_du
    assert khong_du == {"DT-XW-07", "DT-TY-06"}, sorted(khong_du)
    from cong_cu import do_cau_chet as DC
    assert dict((m, n) for m, n, _ in DC.ket_qua_day_du())["DT-TY-06"] > 0
    # SD-1 10/12/2026: câu nhóm C mở theo L5-SD-05 (DT-CH-04); phiên 32: 71 → 70 (DT-TY-06 như trên), thiếu-1 96 → 97 (DT-TY-06
    # có bàn thiếu đúng điều kiện duy nhất)
    assert (len(co_du), len(XET7), thieu1, tong_thieu1) == (70, 72, 97, 100)


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen7():
    mau, _ = duyet_1080()
    for _, c in CAU7:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: điều kiện nguyên tử, yếu tố mới: đủ / thiếu / không xét được ----
def _nc(i, huong=None, thang=True, ngay=True):
    b = lap_ban(*TAT_CA_BAN[i])
    nam, th, ng, sinh = tru_cua(i)
    l3 = trang_thai(b, ng, th)
    l4 = cach_cuc(b, l3, nam, th, ng)
    return NguCanh(b, nam, th if thang else None, ng if ngay else None, nguoi_quet(sinh, b), None, l3, l4, None,
                   frozenset(), huong)


CAT_MON = {"吉门": ("mon:开", "mon:休", "mon:生")}
TT = ("ton_tai", "吉门", [("cat_cach", "吉门"), ("sinh", "吉门", "nguoi:日干")])


def _oracle_ton_tai(nc):
    """Tính tay: có cung 开/休/生 nào vừa có 吉格 vừa sinh một cung của 日干 không."""
    from kmdg.co_so import HANH_CUNG, SINH
    can = nc.vi_tri("nguoi:日干")
    for p in range(1, 10):
        if nc.ban[p].mon in "开休生" and bool(cach_cat_tinh(nc.l4[p])[0]) and \
                any(SINH[HANH_CUNG[p]] == HANH_CUNG[v.cung] for v in can):
            return True
    return False


def test_b6_ton_tai_khop_tinh_tay_tren_1080_ban():
    """ton_tai = cùng MỘT cung thỏa mọi điều kiện con (không phải mỗi điều kiện một cung khác nhau)."""
    co = khong = 0
    lech_nhau = 0  # bàn có cung cát cách và cung sinh 日干 nhưng không phải cùng một cung
    for i in range(0, len(TAT_CA_BAN), 2):
        nc = _nc(i)
        d = danh_gia(nc, TT, CAT_MON)
        assert d.dung is _oracle_ton_tai(nc), i
        co += d.dung
        khong += not d.dung
        if not d.dung:
            rieng = [danh_gia(nc, ("ton_tai", "吉门", [x]), CAT_MON).dung for x in TT[2]]
            lech_nhau += all(rieng)
        if d.dung:
            assert d.bang_chung.startswith("cung ")
    assert co > 0 and khong > 0 and lech_nhau > 0


def test_b6_ton_tai_khong_xet_duoc_va_khong_co_vi_tri():
    nc = _nc(0, thang=False)  # cung_vuong cần trụ tháng → mọi cung None
    assert danh_gia(nc, ("ton_tai", "吉门", [("cung_vuong", "吉门")]), CAT_MON).dung is None
    nc = next(_nc(i) for i in range(len(TAT_CA_BAN)) if TAT_CA_BAN[i][0] == "阴")  # âm độn không có 朱雀
    assert danh_gia(nc, ("ton_tai", "x", [("cat_mon", "x")]), {"x": "than:朱"}).dung is False


@pytest.mark.parametrize("chi,xuan_ha", [("寅", True), ("辰", True), ("午", True), ("未", True), ("申", False),
                                         ("戌", False), ("子", False), ("丑", False)])
def test_b6_mua(chi, xuan_ha):
    nc = _nc(0)
    nc.thang = next(cc for cc in LUC_THAP if cc[1] == chi)
    assert danh_gia(nc, ("mua", "春夏"), {}).dung is xuan_ha
    assert danh_gia(nc, ("mua", "秋冬"), {}).dung is (not xuan_ha)
    assert danh_gia(_nc(0, thang=False), ("mua", "春夏"), {}).dung is None


def test_b6_chua_co_nguon_luon_khong_xet():
    d = danh_gia(_nc(0), ("chua_co_nguon", "「死绝之气」"), {})
    assert d.dung is None and d.bang_chung.startswith("ChuaCoNguon")


@pytest.mark.parametrize("can,cung", [("甲", 6), ("乙", 6), ("丙", 8), ("丁", 8), ("戊", 2), ("己", 2), ("庚", 4),
                                      ("辛", 4), ("壬", 2), ("癸", 2)])
def test_b6_tu_duy(can, cung):
    """QU-14: 甲乙 → 乾 (tr.pdf 54); 火 → 艮, 金 → 巽, 水/土 → 坤 (tr.pdf 74)."""
    assert cung_tu_duy(can) == cung == TU_DUY[HANH_CAN[can]]
    nc = _nc(0)
    nc.ngay = next(cc for cc in LUC_THAP if cc[0] == can)
    v = nc.vi_tri("tu_duy:日")
    assert [x.cung for x in v] == [cung] and can in v[0].ghi_chu


def test_b6_tu_duy_khong_co_ngay():
    with pytest.raises(ChuaCoNguon):
        _nc(0, ngay=False).vi_tri("tu_duy:日")
    b = lap_ban(*TAT_CA_BAN[3])
    kq = luan_doan(b, "DT-JA", "甲辰", "丙寅", None)
    assert "DT-JA-01" in {c.ma for c, _ in kq.chua_xet} and any("tu_duy" in c for c in kq.canh_bao)


# ---- UK-08 四维长生 (占出外预定归期) ----
def test_uk08_tu_duy_ngay_ve():
    for i in range(0, len(TAT_CA_BAN), 37):
        nam, thang, ngay, sinh = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-YD", nam, thang, ngay)
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        p = cung_tu_duy(ngay[0])
        assert len(uk) == 1 and uk[0].tang == "ngày" and uk[0].moc == b[p].dia_can
        assert (uk[0].lan_ke_tiep, uk[0].so_buoc) == ke_tiep(ngay, b[p].dia_can)
        assert uk[0].nguon == "CQ tr.pdf 54 [in 39]" and "ngày lập bàn" in uk[0].co[0]
        assert kq.vai["四维"][0].cung == p and "DT-YD-01" in kq.ma_ap()


def test_uk08_chi_cho_muc_ngay_ve():
    nam, thang, ngay, _ = tru_cua(5)
    b = lap_ban(*TAT_CA_BAN[5])
    for m in ("DT-JA", "DT-XW", "DT-GK"):
        assert not [x for x in luan_doan(b, m, nam, thang, ngay).ung_ky if x.ma == "L5-UK-08"]
    assert not [x for x in luan_doan(b, "DT-YD", nam, thang, None).ung_ky if x.ma == "L5-UK-08"]


# ---- riêng từng mục ----
def test_qy_thien_at_theo_v29_mac_dinh_truc_su():
    """占迁移吉凶 「看何星为天乙」 (anh Dũng chốt 06/11/2026): sao của 天乙 theo V29 chung; mặc định (a) = sao thiên
    bàn ở cung Trực Sử. Không có chú gần riêng (bỏ (c))."""
    from kmdg.bien_the import ThamSo
    assert MUC["DT-QY"].chu_v29 == "" and MUC["DT-QY"].vai["天乙"] == "sao_天乙"
    khac_goc = 0  # bàn có sao thiên bàn ≠ sao gốc ở cung Trực Sử (chỉ 216/1.080 bàn trùng nhau)
    for i in range(0, len(TAT_CA_BAN), 9):
        nam, thang, ngay, _ = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-QY", nam, thang, ngay, huong=2)
        p = b.cuc.cung_truc_su
        assert kq.v29 == "a" and [(v.cung, v.doi_tuong) for v in kq.vai["天乙"]] == [(p, f"sao:{b[p].thien_sao}")]
        s = b[p].thien_sao
        assert ("DT-QY-04" in kq.ma_ap()) == (s in "蓬芮冲柱任英")
        khac_goc += s != b[p].sao_goc
    assert khac_goc > 0
    # người dùng đặt V29 khác thì theo tham số: (c) sao địa bàn ở cung can giờ, (d) sao Trực Phù
    k = TAT_CA_BAN[100]
    for v29, ky in (("c", lambda b: (b.cung_can_gio, b[b.cung_can_gio].sao_goc)),
                    ("d", lambda b: (b.cung_can_gio, b.cuc.truc_phu))):
        b = lap_ban(*k, ThamSo(V29=v29))
        kq = luan_doan(b, "DT-QY", *tru_cua(100)[:3], huong=2)
        c, s = ky(b)
        assert [(v.cung, v.doi_tuong) for v in kq.vai["天乙"]] == [(c, f"sao:{s}")], v29


@pytest.mark.slow
def test_ty07_dai_cach_hoac_tou_jiang():
    """DT-TY-07 (anh Dũng duyệt 06/11/2026): 「与」 = hoặc; cung 日干 có 大格 (L4-HC-11) hoặc 朱雀投江 (L4-HC-04).
    Sửa L-2 (QU-01 thiên bàn, anh Dũng duyệt PA1 08/11/2026): 日干 nay một cung (thiên) nên ngày sinh của tru_cua không còn
    gặp hai cách đứng riêng; thêm ngày sinh có can = thiên can của cung có một trong hai cách để có mẫu (vẫn duyệt đủ 1.080 bàn)."""
    hai = {"L4-HC-11", "L4-HC-04"}
    co = {k: 0 for k in hai}
    for i in range(len(TAT_CA_BAN)):
        nam, thang, ngay, sinh = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        l4 = cach_cuc(b, trang_thai(b, ngay, thang), nam, thang, ngay)
        them = [next(z for z in LUC_THAP if z[0] == b[p].thien_can) for p in range(1, 10)
                if {c.quy_tac for c in l4[p]} & hai]
        for sv in [sinh] + them:
            kq = luan_doan(b, "DT-TY", nam, thang, ngay, NguoiHoi(ngay_sinh=sv))
            ma = {c.quy_tac for v in kq.vai["日干"] for c in l4[v.cung]}
            for k in co:
                co[k] += k in ma and not (hai - {k}) & ma
            assert ("DT-TY-07" in kq.ma_ap()) == bool(ma & hai), (i, sv)
    assert all(co.values()), co  # mỗi cách một mình cũng đủ (không phải 'và')


def test_cz_thuyen_la_cung_3():
    for i in (0, 1, 500):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-CZ", *tru_cua(i)[:3])
        assert [v.cung for v in kq.vai["船主"]] == [3] and kq.vai["船主"][0].doi_tuong == f"sao:{b[3].thien_sao}"
        s = b[3].thien_sao
        ky = "DT-CZ-01" if s in "辅禽心" else ("DT-CZ-02" if s in "冲任" else "DT-CZ-03")
        assert kq.ma_ap() == {ky}


def test_sl_mon_gia_mon_goc():
    """「伤加休上」 = 伤门 ở cung 1 (môn gốc 休); 「休加伤上」 = 休门 ở cung 3; 「休加景」 = 休门 ở cung 9."""
    assert lap_ban("阳", 1, "甲子")[1].mon_goc == "休" and lap_ban("阳", 1, "甲子")[3].mon_goc == "伤"
    assert lap_ban("阳", 1, "甲子")[9].mon_goc == "景"
    for i in range(0, len(TAT_CA_BAN), 11):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-SL", *tru_cua(i)[:3])
        cung = {m: next(p for p in range(1, 10) if b[p].mon == m) for m in "休伤"}
        assert ("DT-SL-06" in kq.ma_ap()) == (cung["伤"] == 1)
        assert ("DT-SL-07" in kq.ma_ap()) == (cung["休"] == 3)
        assert ("DT-SL-12" in kq.ma_ap()) == (cung["休"] == 9)


def test_cy_nguoi_gom_nam_sinh_va_ngay_sinh():
    b = lap_ban(*TAT_CA_BAN[40])
    nam, thang, ngay, _ = tru_cua(40)
    kq = luan_doan(b, "DT-CY", nam, thang, ngay, NguoiHoi(nam_sinh="丙寅", ngay_sinh="庚午"))
    assert {v.doi_tuong for v in kq.vai["人"]} == {"can:丙", "can:庚"}
    p_mo = next(p for p in range(1, 10) if b[p].mon == "开")
    xung = any(v.cung == doi_xung(p_mo) for v in kq.vai["人"])
    assert ("DT-CY-01" in kq.ma_ap()) == xung and ("DT-CY-02" in kq.ma_ap()) == (not xung)


def test_huong_cho_muc_can_huong():
    b = lap_ban("阳", 3, "丙寅")
    for m in ("DT-QY", "DT-WA"):
        kq = luan_doan(b, m, "甲辰", "丙寅", "乙未")
        assert any("hướng" in c for c in kq.canh_bao), m
        assert not [c for c in kq.ap if any("方" in d.ten for d in c.dieu_kien)]
        assert luan_doan(b, m, "甲辰", "丙寅", "乙未", huong=4).vai["方"][0].cung == 4

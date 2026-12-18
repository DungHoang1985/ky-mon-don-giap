# -*- coding: utf-8 -*-
"""L5b quyển 10 (CQ tr.pdf 61–65, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục (21 tiêu đề = 3 mục L5a + 18 mục mới), danh sách chưa
hỗ trợ, tỉ lệ bàn thật, yếu tố mới 'than_don' (QU-02 theo độn) và điều kiện mới 'mo_cung' (B6), ứng kỳ UK-08 của 占囚禁
(冲破) và 占领批文迟速 (六丁), bảng tượng người trộm, vai đổi theo việc, và các chỗ cần phân biệt hai cách tính (duyệt nhiều
bàn, đòi có bàn mà hai cách cho kết quả khác nhau).
"""
import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.l5_quan_he import cach_cat_tinh  # 吉格 theo QU-06 mới (sửa L-2b 08/11/2026)
from kmdg.bien_the import ThamSo
from kmdg.co_so import CHI, CHI_CUNG, HANH_CUNG, HANH_SAO, KHAC, SINH, doi_xung
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import cung_khong, trang_thai, vuong_suy
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_10, luan_doan
from tieu_de_quyen import LOAI_Q10, TIEU_DE_Q10
from kmdg.l5_quan_he import danh_gia
from kmdg.l5_ung_ky import ke_tiep
from kmdg.l5_yeu_to import NguCanh, NguoiHoi

Q10 = [MUC[m] for m in QUYEN_10]
CAU10 = [(m, c) for m in Q10 for c in m.cau]
CHT10 = {c.ma for m, c in CAU10 if any(d[0] == "chua_ho_tro" for d in c.dk)}
XET10 = [(m, c) for m, c in CAU10 if c.ma not in CHT10]
L5A_Q10 = {"占失物": "DT-SW", "占远信": "DT-YX", "占信息虚实": "DT-XS"}


def _ban(i):
    nam, thang, ngay, sinh = tru_cua(i)
    return lap_ban(*TAT_CA_BAN[i]), (nam, thang, ngay, sinh)


def _kq(i, muc, **kw):
    b, (nam, thang, ngay, sinh) = _ban(i)
    return b, luan_doan(b, muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), huong=huong_cua(i), **kw)


def _nc(i):
    b, (nam, thang, ngay, sinh) = _ban(i)
    l3 = trang_thai(b, ngay, thang)
    return NguCanh(b, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), None, l3, cach_cuc(b, l3, nam, thang, ngay))


# ---- B5: số mục ----
def test_b5_so_muc_quyen10():
    """21 tiêu đề trên ảnh tr.pdf 61–65 = 3 mục L5a + 18 mục L5b mới; không mục nào loại."""
    assert len(TIEU_DE_Q10) == 21 == len(set(TIEU_DE_Q10)) and LOAI_Q10 == {}
    assert sorted(m.ten for m in Q10) == sorted(set(TIEU_DE_Q10) - set(L5A_Q10)) and len(Q10) == 18
    assert all(MUC[ma].ten == ten and MUC[ma].dot == "L5a" for ten, ma in L5A_Q10.items())
    assert {m.ma for m in MUC.values() if 61 <= m.trang <= 65} == set(QUYEN_10) | set(L5A_Q10.values())
    assert all(61 <= m.trang <= 65 and all(61 <= c.trang <= 65 for c in m.cau) for m in Q10)
    assert len(CAU10) == 109


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q10:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT10)
            assert ("ChuaCoNguon" in r["trang_thai"]) == (c.ma == "DT-BZ-04"), c.ma
    for m in Q10:  # 天乙 chỉ ở 占官事催提缓急 (chú gần V29 = b); V30 ở mục có 日干 của người hỏi
        assert ("V29" in QT5[m.ma]["bien_the"]) == (m.ma == "DT-CT"), m.ma
        assert "V30" not in QT5[m.ma]["bien_the"], m.ma   # 11/12/2026: HF, QJ ghi 「日干」 trơn → can ngày lập bàn (tru:日), không thuộc V30
    assert "chú gần V29 = (b)" in QT5["DT-CT"]["ghi_chu"]
    uk = QT5["L5-UK-08"]
    assert "冲破" in uk["noi_dung"] and "六丁" in uk["noi_dung"] and "又看六丁在何处" in uk["nguon_phu"]


# ---- B4: chưa hỗ trợ ----
CHT10_KY_VONG = {"DT-BD-09",   # 「杜门有格」 không nói 格 nào
                 "DT-HF-06",   # 「干合神之宫」 không nói can nào hợp với gì
                 "DT-QJ-04",   # 「天上星仪」 không nói của cung nào; mộ của 辛 chưa có bảng
                 "DT-CT-03"}   # 「再有击刑」 không nói ở cung nào


def test_b4_danh_sach_chua_ho_tro():
    assert CHT10 == CHT10_KY_VONG
    for m, c in CAU10:
        if c.ma in CHT10:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]


@pytest.mark.parametrize("ma", sorted(CHT10_KY_VONG))
def test_b4_chua_ho_tro_luon_chua_xet(ma):
    muc = next(m.ma for m, c in CAU10 if c.ma == ma)
    for i in range(0, len(TAT_CA_BAN), 7):
        _, kq = _kq(i, muc)
        assert ma not in kq.ma_ap() and "ChuaHoTro" in dict((c.ma, l) for c, l in kq.chua_xet)[ma]


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET10:
        assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


def test_b4_bz04_mot_phan_chua_co_nguon():
    """「若庚金入墓及落空亡之宫，官恕不责」: vế 入墓 của 庚 chưa có bảng → câu áp khi 庚 lâm không, còn lại không xét được,
    không bao giờ 'không áp'."""
    loai = set()
    for i in range(0, len(TAT_CA_BAN), 3):
        b, kq = _kq(i, "DT-BZ")
        p = next(q for q in range(1, 10) if b[q].thien_can == "庚")
        khong = any(p in cung_khong(cc) for cc in (b.cuc.gio, tru_cua(i)[2]))
        ap = "DT-BZ-04" in kq.ma_ap()
        assert ap == khong and (ap or "DT-BZ-04" in {c.ma for c, _ in kq.chua_xet}), i
        assert "DT-BZ-04" not in {c.ma for c, _ in kq.khong_ap}
        loai.add(ap)
    assert loai == {True, False}


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
# Số đo trên 1.080 bàn (06/11/2026). Câu không có bàn thật đủ điều kiện: không có (KHONG_DU rỗng). Kiểu "thiếu đúng 1" không
# có bàn thật (dựng tay trong test_l5_dung_than.py), mỗi kiểu một lý do:
# - 'có X' luôn đúng: DT-LX-01 (伤门/天冲), DT-ZS-05 (六合), DT-BD-01 (杜门), DT-NB-01 (天蓬), DT-HF-01 (六合 / 太阴 theo độn).
# - DT-BZ-04: vế 入墓 ChuaCoNguon nên điều kiện không bao giờ sai (test_b4_bz04_mot_phan_chua_co_nguon).
KHONG_DU = set()
THIEU_KHONG_CO = {("DT-LX-01", 0), ("DT-ZS-05", 0), ("DT-BD-01", 0), ("DT-NB-01", 0), ("DT-HF-01", 0), ("DT-BZ-04", 0)}
TY_LE = (105, 105, 115, 121)


def _ty_le():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET10 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = {(c.ma, i) for _, c in XET10 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})}
    return co_du, thieu1


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen10():
    co_du, thieu1 = _ty_le()
    assert {c.ma for _, c in XET10} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in XET10 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(XET10), len(thieu1), sum(len(c.dk) for _, c in XET10)) == TY_LE


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen10():
    mau, _ = duyet_1080()
    for _, c in CAU10:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: yếu tố mới than_don (QU-02 theo độn), điều kiện mới mo_cung ----
def test_b6_than_don_duong_thien_am_dia():
    """'than_don:X' = thần X thiên bàn ở dương độn, địa bàn ở âm độn (「阳遁于天盘六合所在之方，阴遁于地盘六合所在之宫」).
    Duyệt đủ 1.080 bàn; ở âm độn có bàn mà cung địa bàn khác cung thiên bàn (lấy thiên bàn thì ra khác)."""
    khac = 0
    for i in range(len(TAT_CA_BAN)):
        b = lap_ban(*TAT_CA_BAN[i])
        nc = NguCanh(b)
        for t in ("合", "阴"):
            vt = nc.vi_tri(f"than_don:{t}")
            am = b.cuc.don == "阴"
            mong = [p for p in range(1, 10) if (b[p].dia_than if am else b[p].thien_than) == t]
            assert [v.cung for v in vt] == mong and len(mong) == 1, (i, t)
            assert vt[0].lop == ("địa bàn" if am else "thiên bàn") and vt[0].doi_tuong == f"than:{t}"
            if am:
                khac += mong[0] != next(p for p in range(1, 10) if b[p].thien_than == t)
    assert khac > 0


def _nc_tay(b, ngay_sinh, ts=None):
    return NguCanh(b, "甲子", "丙寅", "甲子", NguoiHoi(ngay_sinh=ngay_sinh), ts)


def test_b6_mo_cung_du_thieu_khong_xet_duoc():
    """mo_cung(A, B): cung của A là cung mộ của B (L3-NM). 日干 乙 (mộ Khôn 2, V26 a) → đủ khi A ở 2, thiếu khi A ở cung khác;
    日干 戊 (can ngoài tam kỳ) → không xét được (None)."""
    dem = {True: 0, False: 0}
    for i in range(0, len(TAT_CA_BAN), 3):
        b = lap_ban(*TAT_CA_BAN[i])
        nc = _nc_tay(b, "乙丑")
        p = nc.vi_tri("than_don:合")[0].cung
        d = danh_gia(nc, ("mo_cung", "than_don:合", "nguoi:日干"), {})
        assert d.dung is (p == 2) and d.quy_tac == "L5-QU-07", i
        dem[d.dung] += 1
        assert danh_gia(_nc_tay(b, "戊辰"), ("mo_cung", "than_don:合", "nguoi:日干"), {}).dung is None
    assert all(dem.values())
    # V26 (b): 乙 nhập mộ cả Khôn 2 và Càn 6
    b = next(lap_ban(*k) for k in TAT_CA_BAN if NguCanh(lap_ban(*k)).vi_tri("than_don:合")[0].cung == 6)
    assert danh_gia(_nc_tay(b, "乙丑"), ("mo_cung", "than_don:合", "nguoi:日干"), {}).dung is False
    assert danh_gia(_nc_tay(b, "乙丑", ThamSo(V26="b")), ("mo_cung", "than_don:合", "nguoi:日干"), {}).dung is True


def test_hf_04_lay_theo_than_don():
    """DT-HF-04 (占走失何方 「若二神落日干墓库之宫」) dùng cung theo độn: 日干 丙 (mộ Càn 6) → áp đúng khi thần theo độn ở 6."""
    for i in range(0, len(TAT_CA_BAN), 5):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-HF", "甲子", "丙寅", "丙寅")   # 「日干」 trơn = can ngày lập bàn (V30 theo chữ sách, 11/12/2026)
        p = {v.cung for v in kq.vai["人"]}.pop()
        assert ("DT-HF-04" in kq.ma_ap()) == (p == 6), i


# ---- vai đổi theo việc ----
def test_vai_theo_viec_luc_suc_no_ty_tim_nguoi():
    b, kq = _kq(11, "DT-LX")
    assert {v.doi_tuong for v in kq.vai["畜"]} == {"mon:伤", "sao:冲"}
    _, kq = _kq(11, "DT-LX", su_viec=("牛羊",))
    assert [v.doi_tuong for v in kq.vai["畜"]] == ["mon:死"]
    _, kq = _kq(11, "DT-LX", su_viec=("马",))
    assert [v.cung for v in kq.vai["畜"]] == [6, 7] and all(v.lop == "thiên bàn" for v in kq.vai["畜"])
    _, kq = _kq(11, "DT-NB", su_viec=("女婢",))
    assert [v.doi_tuong for v in kq.vai["奴"]] == ["sao:芮"]
    _, kq = _kq(11, "DT-HF", su_viec=("女婢",))
    assert [v.doi_tuong for v in kq.vai["人"]] == ["than:阴"]


# ---- UK-08 占囚禁 冲破, 占领批文迟速 六丁 ----
def _chi_cung(p):
    return {z for z in CHI if CHI_CUNG[z] == p}


@pytest.mark.slow
def test_uk08_tu_xung_pha():
    """「甲午辛落宫下临地盘壬、癸者，为误入天牢，待冲破之日必出」: mốc = chi của cung đối xung với cung giam (辛 thiên / ám trên
    địa 壬 / 癸), tầng ngày, nguồn tr.pdf 64; cung giam 5 không có mốc. Đủ 1.080 bàn so tính tay; có bàn có mốc, bàn không."""
    co = khong = gap5 = 0
    for i in range(len(TAT_CA_BAN)):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-QJ", nam, thang, ngay)
        giam = [p for p in range(1, 10) if b[p].dia_can in "壬癸"
                and "辛" in (b[p].thien_can, doi_giap(b[p].am_can, b.cuc.gio, b.tham_so))]
        mong = {z for p in giam if p != 5 for z in _chi_cung(doi_xung(p))}
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        assert {m.moc for m in uk} == mong and len(uk) == len(mong), i
        assert all(m.tang == "ngày" and (m.lan_ke_tiep, m.so_buoc) == ke_tiep(ngay, m.moc) and m.nguon == "CQ tr.pdf 64 [in 49]"
                   for m in uk)
        assert ("DT-QJ-02" in kq.ma_ap()) == bool(giam), i
        co += bool(mong)
        khong += not giam
        gap5 += giam == [5]
    assert co and khong and gap5
    # chi xung: cung 1 (子) → 午; cung 8 (丑寅) → 未申
    assert _chi_cung(doi_xung(1)) == {"午"} and _chi_cung(doi_xung(8)) == {"未", "申"}


def test_uk08_phe_van_luc_dinh():
    """Chú ② 「又看六丁在何处，即以本日干支定其日期」: mốc = chi của cung có 丁 (bỏ cung 5), tầng ngày, đếm từ ngày lập bàn,
    nguồn tr.pdf 65. Duyệt nhiều bàn; mục khác không có mốc này. Sửa L-2 (QU-01 thiên bàn, anh Dũng duyệt PA1 08/11/2026):
    「六丁」 không nói lớp → chỉ thiên 丁, một cung (trước: thiên, ám, địa, có bàn 2–3 cung); 丁 ở cung 5 → không mốc."""
    hai = gap5 = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-PW", nam, thang, ngay)
        gio = b.cuc.gio
        cung = {p for p in range(1, 10) if p != 5 and b[p].thien_can == "丁"}
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        assert sorted(m.moc for m in uk) == sorted(z for p in cung for z in _chi_cung(p)), i
        assert all(m.tang == "ngày" and (m.lan_ke_tiep, m.so_buoc) == ke_tiep(ngay, m.moc) and m.nguon == "CQ tr.pdf 65 [in 50]"
                   for m in uk)
        hai += len(cung) > 1
        gap5 += b[5].thien_can == "丁"
    assert hai == 0 and gap5 > 0
    b, (nam, thang, ngay, _) = _ban(4)
    for muc in ("DT-CT", "DT-ZC", "DT-WZ"):
        assert not [m for m in luan_doan(b, muc, nam, thang, ngay).ung_ky if m.ma == "L5-UK-08"], muc


# ---- các chỗ cần phân biệt hai cách tính ----
def _kmcc(b, l4, p):
    o = b[p]
    return bool({o.thien_can, o.am_can, o.dia_can} & set("乙丙丁")) and o.mon in "开休生" and bool(cach_cat_tinh(l4[p])[0])


def test_hd_01_tung_than_khong_ghep_lan():
    """「二神乘旺相气，又得奇门吉格」: một thần (天蓬 / 元武) vượng và cung của chính nó có 奇门吉格. Ở âm độn có bàn mà thần này
    vượng còn cung thần kia có 奇门吉格 (ghép lẫn thì ra khác)."""
    lech = co = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        b, (nam, thang, ngay, _) = _ban(i)
        l3 = trang_thai(b, ngay, thang)
        l4 = cach_cuc(b, l3, nam, thang, ngay)
        kq = luan_doan(b, "DT-HD", nam, thang, ngay, l3=l3, l4=l4)
        ds = [("sao:蓬", next(p for p in range(1, 10) if b[p].thien_sao == "蓬"))]
        ds += [("than:元", p) for p in range(1, 10) if b[p].thien_than == "元"]
        vg = {x: vuong_suy(x, thang[-1])[0] in ("旺", "相") for x, _ in ds}
        km = {x: _kmcc(b, l4, p) for x, p in ds}
        dung = any(vg[x] and km[x] for x, _ in ds)
        assert ("DT-HD-01" in kq.ma_ap()) == dung, i
        co += dung
        lech += (any(vg.values()) and any(km.values())) and not dung
    assert co and lech


def test_hd_bang_tuong_tam_cung():
    """「仍配八卦以决之」: mỗi câu DT-HD-03-p ứng một cung, lời bắt đầu bằng tên cung (chữ theo ảnh); áp đúng ở cung của 天蓬 / 元武;
    Trung 5 không câu nào; âm độn có bàn hai câu cùng áp."""
    ten = {1: "坎", 2: "坤", 3: "震", 4: "巽", 6: "乾", 7: "兑", 8: "艮", 9: "离"}
    cau = {next(iter(c.dk[0][2])): c for c in MUC["DT-HD"].cau if c.ma.startswith("DT-HD-03-")}
    assert sorted(cau) == sorted(ten) and all(c.loi.startswith(ten[p]) for p, c in cau.items())
    hai = 0
    for i in range(0, len(TAT_CA_BAN), 4):
        b, kq = _kq(i, "DT-HD")
        cung = {p for p in range(1, 10) if b[p].thien_sao == "蓬" or b[p].thien_than == "元"} - {5}
        assert {m for m in kq.ma_ap() if m.startswith("DT-HD-03-")} == {f"DT-HD-03-{p}" for p in cung}, i
        hai += len(cung) == 2
    assert hai > 0


def test_zc_tung_mon_khong_ghep_lan():
    """占状词 「景、惊二门乘旺相气，再有三奇吉格」: một môn vượng và cung của chính nó 得奇, có 吉格. Có bàn mà môn này vượng còn cung
    môn kia đủ 得奇 + 吉格 (ghép lẫn thì ra khác)."""
    lech = co = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        b, (nam, thang, ngay, _) = _ban(i)
        l3 = trang_thai(b, ngay, thang)
        l4 = cach_cuc(b, l3, nam, thang, ngay)
        kq = luan_doan(b, "DT-ZC", nam, thang, ngay, l3=l3, l4=l4)
        ds = [(m, next(p for p in range(1, 10) if b[p].mon == m)) for m in "景惊"]
        vg = {m: vuong_suy(f"mon:{m}", thang[-1])[0] in ("旺", "相") for m, _ in ds}
        ky = {m: bool({b[p].thien_can, doi_giap(b[p].am_can, b.cuc.gio, b.tham_so), b[p].dia_can} & set("乙丙丁"))
              and bool(cach_cat_tinh(l4[p])[0]) for m, p in ds}
        dung = any(vg[m] and ky[m] for m, _ in ds)
        assert ("DT-ZC-01" in kq.ma_ap()) == dung, i
        co += dung
        lech += any(vg.values()) and any(ky.values()) and not dung
    assert co and lech


@pytest.mark.slow
def test_zs_chu_1_than_dia_ban_duoi_luc_hop():
    """Chú ① 「俱指六合所乘而言」: thần địa bàn ở cung 六合 thiên bàn. Đủ 1.080 bàn so tính tay. Nếu đọc là thần thiên bàn cùng cung
    thì không bao giờ đúng (một cung chỉ một thần thiên bàn) — nên phải đọc địa bàn; mỗi câu DT-ZS-09…13 đều có bàn đúng."""
    gap = {k: 0 for k in ("09", "10", "11", "12", "13")}
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-ZS")
        p = next(q for q in range(1, 10) if b[q].thien_than == "合")
        for k, t in (("09", "天"), ("10", "元"), ("11", "蛇"), ("12", "朱"), ("13", "勾")):
            dung = b[p].dia_than == t
            assert (f"DT-ZS-{k}" in kq.ma_ap()) == dung, (i, k)
            gap[k] += dung
            assert b[p].thien_than != t
    assert all(gap.values()), gap


@pytest.mark.slow
def test_cs_so_hanh_hai_sao_khong_so_cung():
    """占词讼: 原告 = sao Trực Phù, 被告 = sao gốc cùng cung. So hành hai sao (QU-03); so hành cung thì luôn 比和 (cùng cung)."""
    gap = [0, 0, 0]
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-CS")
        p = b.cung_can_gio
        h1, h2 = HANH_SAO[b.cuc.truc_phu], HANH_SAO[b[p].sao_goc]
        assert ("DT-CS-01" in kq.ma_ap()) == (KHAC[h1] == h2) and ("DT-CS-02" in kq.ma_ap()) == (KHAC[h2] == h1), i
        gap[0 if KHAC[h1] == h2 else 1 if KHAC[h2] == h1 else 2] += 1
    assert all(gap)


@pytest.mark.slow
def test_gs_ca_hai_cung_cung():
    """占官司 「下临甲辰壬、螣蛇」 (anh Dũng duyệt 06/11/2026: cả hai cùng cung): cung X có cả địa 壬 và 螣蛇 địa bàn. Đủ 1.080 bàn
    so tính tay cho 原告 (值符) và 问官 (开门); có bàn mà chỉ một trong hai (đọc 'hoặc' thì ra khác) và bàn có cả hai."""
    mot = ca_hai = 0
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-GS")
        for ma, p in (("DT-GS-01", b.cung_can_gio), ("DT-GS-03", next(q for q in range(1, 10) if b[q].mon == "开"))):
            nham, xa = b[p].dia_can == "壬", b[p].dia_than == "蛇"
            assert (ma in kq.ma_ap()) == (nham and xa), (i, ma)
            mot += nham != xa
            ca_hai += nham and xa
        q = next(q for q in range(1, 10) if b[q].dia_can == "壬")
        assert ("DT-GS-04" in kq.ma_ap()) == (b[q].dia_than == "蛇" and any(q in cung_khong(cc) for cc in (b.cuc.gio, tru_cua(i)[2])))
    assert mot and ca_hai


def test_zt_xung_khac_khong_di_cung_sinh():
    """占官嘱托否 「二宫若被开门冲克」: không đòi kèm 「生开门」 vì cung sinh cung 开门 thì 开门 không thể khắc lại hay xung nó (kiểm
    mọi cặp hành và cặp cung); câu áp theo xung / khắc của 开门."""
    for a in range(1, 10):
        for b_ in range(1, 10):
            if SINH[HANH_CUNG[a]] == HANH_CUNG[b_]:
                assert KHAC[HANH_CUNG[b_]] != HANH_CUNG[a] and doi_xung(b_) != a
    gap = [0, 0]
    for i in range(0, len(TAT_CA_BAN), 2):
        b, kq = _kq(i, "DT-ZT")
        k = next(p for p in range(1, 10) if b[p].mon == "开")
        p = b.cung_can_gio
        dung = doi_xung(k) == p or KHAC[HANH_CUNG[k]] == HANH_CUNG[p]
        assert ("DT-ZT-03" in kq.ma_ap()) == dung, i
        gap[dung] += 1
    assert all(gap)


def test_nb_feng_ge_chi_ngay_am():
    """占走失奴婢 「阴日看天盘蓬、芮之宫决之，逢格必获，不格不获」 (theo CQ; BTDT 阳日 地盘): câu 庚格 chỉ xét ngày âm."""
    duong = am = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-NB", nam, thang, ngay)
        # sửa L-2b 08/11/2026: 「逢格必获」 bị 「落空亡者，必不能获」 loại trừ (L5-QU-15) thì nằm ở không áp — vẫn tính là đã xét
        loai = {cl.ma for cl, ds in kq.khong_ap if any(d.quy_tac == "L5-QU-15" for d in ds)}
        ap = (kq.ma_ap() | loai) & {"DT-NB-02", "DT-NB-03"}
        if ngay[0] in "甲丙戊庚壬":
            assert not ap, i
            duong += 1
        else:
            assert len(ap) == 1, i
            am += 1
    assert duong and am


@pytest.mark.slow
def test_bw_06_thien_vong_thap():
    """占捕亡 「天网低亦然」: có 天网四张格 (L4-HC-16, 值符加癸) và thiên 癸 ở cung 1–4 (网低). Có bàn 网高 (không áp) và 网低."""
    gap = [0, 0]
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-BW")
        if b[b.cung_can_gio].dia_can != "癸":
            assert "DT-BW-06" not in kq.ma_ap()
            continue
        thap = next(p for p in range(1, 10) if b[p].thien_can == "癸") <= 4
        assert ("DT-BW-06" in kq.ma_ap()) == thap, i
        gap[thap] += 1
    assert all(gap)


def test_ct_thien_at_la_thien_can_gio():
    """占官事催提缓急 chú ① 「此天乙乃时干也，天上时干乃天乙宫」: 天乙 = thiên can giờ (V29 b) dù tham số V29 mặc định (a); có bàn
    mà lấy Trực Sử (a) thì DT-CT-01 ra khác."""
    khac = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-CT", nam, thang, ngay)
        can = doi_giap(b.cuc.gio[0], b.cuc.gio, b.tham_so)
        assert kq.v29 == "b" and {v.cung for v in kq.vai["天乙"]} == {p for p in range(1, 10) if b[p].thien_can == can}
        nc = NguCanh(b, nam, thang, ngay, v29="a")
        a = danh_gia(nc, ("khac", "值符", "天乙"), {}).dung
        khac += a != danh_gia(NguCanh(b, nam, thang, ngay, v29="b"), ("khac", "值符", "天乙"), {}).dung
    assert khac > 0


def test_ct_02_theo_btdt_884():
    """NL-1 A (anh Dũng duyệt 11/12/2026): vế 2 theo BTDT §884 「如值符宫尅天乙宫，而值使临于外地，其提急」 — áp khi và chỉ khi cung
    值符 khắc cung 天乙 (can giờ thiên bàn) và 值使 ở ngoại địa. CQ in 「如天乙宫克值符宫…其提缓」 (hai vế cùng 缓) không dùng nữa: có
    bàn mà điều kiện cũ đúng còn điều kiện mới sai (máy theo CQ sẽ ra khác), và có bàn áp cả 01 (缓) lẫn 02 (急) như chữ sách."""
    c2 = next(c for c in MUC["DT-CT"].cau if c.ma == "DT-CT-02")
    assert c2.loi == "其提急" and "BTDT §884" in c2.ghi_chu and "其提急" in QT5["DT-CT-02"]["noi_dung"]
    ap = cu_khac = ca_hai = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-CT", nam, thang, ngay)
        nc = NguCanh(b, nam, thang, ngay, v29="b")
        ngoai = danh_gia(nc, ("ngoai", "值使"), {}).dung
        dung = danh_gia(nc, ("khac", "值符", "天乙"), {}).dung and ngoai
        assert ("DT-CT-02" in kq.ma_ap()) == dung, i
        ap += dung
        cu_khac += (danh_gia(nc, ("khac", "天乙", "值符"), {}).dung and ngoai) != dung
        ca_hai += {"DT-CT-01", "DT-CT-02"} <= set(kq.ma_ap())
    assert ap > 0 and cu_khac > 0 and ca_hai > 0


def test_zs_cau3_doc_nhat_can_luc_hoi():
    """NL-3 (anh Dũng chốt 11/12/2026): câu 3 占走失 「如日干六合俱在内，易寻，俱在外，难寻」 đọc đúng chữ — 日干 = can ngày lúc hỏi
    (tru:日, can ngày lập bàn), không đọc 时干; câu 4–5 (-03, -04) giữ 时干. Có bàn mà cách đọc cũ (时干) ra khác."""
    m = MUC["DT-ZS"]
    assert m.vai["日干"] == "tru:日" and m.vai["失主"] == "tru:时"
    assert all("失主" in str(c.dk) and "日干" not in str(c.dk) for c in m.cau if c.ma in ("DT-ZS-03", "DT-ZS-04"))
    khac = ap = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-ZS", nam, thang, ngay)
        nc = NguCanh(b, nam, thang, ngay)
        for ma, lop in (("DT-ZS-01", "noi"), ("DT-ZS-02", "ngoai")):
            hop = danh_gia(nc, (lop, "than:合"), {}).dung
            dung = danh_gia(nc, (lop, "tru:日"), {}).dung and hop
            assert (ma in kq.ma_ap()) == dung, (i, ma)
            ap += dung
            khac += dung != (danh_gia(nc, (lop, "tru:时"), {}).dung and hop)
    assert ap > 0 and khac > 0


@pytest.mark.slow
def test_gs_bi_cao_cung_mot_cung_cua_at():
    """被告 = 乙 thiên / ám (L4-QU-01). Ám 乙 luôn ở cung có 螣蛇 địa bàn (cả 1.080 bàn). Câu cần địa 壬 và 螣蛇 ở cùng một cung
    của 乙 (ton_tai): có bàn mà 壬 ở cung thiên 乙 còn 螣蛇 ở cung ám 乙 (ghép lẫn thì ra khác)."""
    lech = gap = 0
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-GS")
        gio = b.cuc.gio
        am = [p for p in range(1, 10) if doi_giap(b[p].am_can, gio, b.tham_so) == "乙"]
        assert am and all(b[p].dia_than == "蛇" for p in am), i
        cung = {p for p in range(1, 10) if "乙" in (b[p].thien_can, doi_giap(b[p].am_can, gio, b.tham_so))}
        dung = any(b[p].dia_can == "壬" and b[p].dia_than == "蛇" for p in cung)
        assert ("DT-GS-02" in kq.ma_ap()) == dung, i
        gap += dung
        lech += any(b[p].dia_can == "壬" for p in cung) and not dung
    assert gap and lech


@pytest.mark.slow
def test_nb_04_tuong_tinh_la_cung_cung():
    """「若与六合相益者，必被拐去」: đọc 相并 = sao (天蓬 / 天芮) cùng cung với 六合 thiên bàn (CQ tr.pdf 72 「与勾陈并，有人拐去」).
    Đủ 1.080 bàn so tính tay; có bàn mà hai cung tương sinh nhưng không cùng cung (đọc tương sinh thì ra khác)."""
    gap = lech = 0
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-NB")
        p = next(q for q in range(1, 10) if b[q].thien_sao == "蓬")
        h = next(q for q in range(1, 10) if b[q].thien_than == "合")
        assert ("DT-NB-04" in kq.ma_ap()) == (p == h), i
        gap += p == h
        a, c = HANH_CUNG[p], HANH_CUNG[h]
        lech += p != h and (SINH[a] == c or SINH[c] == a)
    assert gap and lech


@pytest.mark.slow
def test_nb_01_cau_neu_phuong_khong_con_tat_hoach():
    """L-1 kiểm lại L5b (anh Dũng duyệt 08/11/2026): DT-NB-01 là câu nêu phương, lời = hướng tìm (cung 天蓬 / 天芮), bỏ
    「必获」 (được hay không do DT-NB-02, 03, 06 quyết). Điều kiện 「có 奴」 giữ nguyên nên câu áp trên mọi bàn (男仆 và 女婢),
    và cung của vai 奴 = cung sao thiên bàn 天蓬 / 天芮 (hướng tìm)."""
    c = next(c for c in MUC["DT-NB"].cau if c.ma == "DT-NB-01")
    assert "必获" not in c.loi and "获" not in c.loi
    assert "天蓬之宫" in c.loi and "天芮之宫" in c.loi and c.dk == (("co", "奴"),)
    cung_06 = 0
    for i in range(len(TAT_CA_BAN)):
        for viec, sao in (((), "蓬"), (("女婢",), "芮")):
            b, kq = _kq(i, "DT-NB", su_viec=viec)
            assert "DT-NB-01" in kq.ma_ap(), (i, viec)
            assert all("获" not in cl.loi for cl in kq.ap if cl.ma == "DT-NB-01")
            assert [v.cung for v in kq.vai["奴"]] == [next(q for q in range(1, 10) if b[q].thien_sao == sao)], (i, viec)
            cung_06 += "DT-NB-06" in kq.ma_ap()
    assert cung_06  # vẫn có bàn mà 「必不能获」 áp cùng câu nêu phương: không còn lời 「必获」 ngược nghĩa

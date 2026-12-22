# -*- coding: utf-8 -*-
"""L5b quyển 12 (CQ tr.pdf 68–70, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục (13 tiêu đề, cả 13 là mục mới; OCR bỏ sót 占雨), danh
sách chưa hỗ trợ / ChuaCoNguon, tỉ lệ bàn thật, mở rộng điều kiện (mua 「冬」, 凶格 không tính một mã L4) (B6), ứng kỳ UK-08
của 占雪, vai đổi theo việc (占布种五谷), và các chỗ cần phân biệt hai cách tính (duyệt nhiều bàn, đòi có bàn mà hai cách
cho kết quả khác nhau).
"""
import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.co_so import HANH_CUNG, HANH_MON, HANH_SAO, KHAC, SINH
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import cung_khong, nhap_mo, trang_thai
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_12, luan_doan, vai_cua
from tieu_de_quyen import LOAI_Q12, TIEU_DE_Q12
from kmdg.l5_quan_he import danh_gia
from kmdg.l5_ung_ky import ke_tiep
from kmdg.l5_yeu_to import NguCanh, NguoiHoi

Q12 = [MUC[m] for m in QUYEN_12]
CAU12 = [(m, c) for m in Q12 for c in m.cau]
CHT12 = {c.ma for m, c in CAU12 if any(d[0] == "chua_ho_tro" for d in c.dk)}
XET12 = [(m, c) for m, c in CAU12 if c.ma not in CHT12]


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
                   frozenset(su_viec))


def _ba_lop(b, p):
    o = b[p]
    return {"thiên": o.thien_can, "ám": doi_giap(o.am_can, b.cuc.gio, b.tham_so), "địa": o.dia_can}


def _cung_can(b, can):
    return {p for p in range(1, 10) if can in _ba_lop(b, p).values()}


# ---- B5: số mục ----
def test_b5_so_muc_quyen12():
    """13 tiêu đề trên ảnh tr.pdf 68–70 (kế hoạch ghi 12: OCR bỏ sót 占雨), cả 13 là mục L5b mới; không mục nào loại."""
    assert len(TIEU_DE_Q12) == 13 == len(set(TIEU_DE_Q12)) and LOAI_Q12 == {} and "占雨" in TIEU_DE_Q12
    assert sorted(m.ten for m in Q12) == sorted(TIEU_DE_Q12) and len(Q12) == 13
    assert {m.ma for m in MUC.values() if 68 <= m.trang <= 70} == set(QUYEN_12)
    assert all(68 <= m.trang <= 70 and all(68 <= c.trang <= 70 for c in m.cau) for m in Q12)
    assert len(CAU12) == 76


# ---- B1: bảng quy tắc ----
CCN12 = {"DT-HN-02", "DT-HN-11", "DT-NC-06", "DT-YU-06"}  # cả câu hoặc một vế cần bảng sách chưa có


def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q12:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT12)
            assert ("ChuaCoNguon" in r["trang_thai"]) == (c.ma in CCN12), c.ma
    for m in Q12:  # không mục nào có 天乙; V30 ở mục có 「年命日干」
        assert "V29" not in QT5[m.ma]["bien_the"], m.ma
        assert ("V30" in QT5[m.ma]["bien_the"]) == (m.ma in ("DT-XP", "DT-XQ", "DT-LY")), m.ma
    uk = QT5["L5-UK-08"]
    assert "占雪" in uk["noi_dung"] and "地盘宫中干" in uk["noi_dung"] and "各以落宫所得之千以定其期" in uk["nguon_phu"]


# ---- B4: chưa hỗ trợ, ChuaCoNguon ----
CHT12_KY_VONG = {"DT-HN-08", "DT-HN-10",   # 「德合」 không định nghĩa
                 "DT-MN-08",   # 「乘玉女守门」: 玉女守门 là cách của giờ, không ở cung
                 "DT-FM-07", "DT-FM-08",   # 吉干 / 凶干 không định nghĩa, không nói cung (SD-1 mở DT-HN-09, MF-04, LY-02)
                 "DT-KW-03"}   # 「太白凶格」 không nói cách nào


def test_b4_danh_sach_chua_ho_tro():
    assert CHT12 == CHT12_KY_VONG
    for m, c in CAU12:
        if c.ma in CHT12:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]


@pytest.mark.parametrize("ma", sorted(CHT12_KY_VONG | {"DT-HN-11"}))
def test_b4_chua_ho_tro_va_ccn_ca_cau_luon_chua_xet(ma):
    muc = next(m.ma for m, c in CAU12 if c.ma == ma)
    loai = "ChuaCoNguon" if ma == "DT-HN-11" else "ChuaHoTro"
    for i in range(0, len(TAT_CA_BAN), 7):
        _, kq = _kq(i, muc)
        assert ma not in kq.ma_ap() and loai in dict((c.ma, l) for c, l in kq.chua_xet)[ma]


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET12:
        if c.ma != "DT-HN-11":
            assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


@pytest.mark.parametrize("ma,muc", [("DT-HN-02", "DT-HN"), ("DT-NC-06", "DT-NC"), ("DT-YU-06", "DT-YU")])
def test_b4_mot_ve_chua_co_nguon_khong_bao_gio_khong_ap(ma, muc):
    """Câu 'hoặc' có một vế cần bảng chưa có (三刑 của chi; 「绝」; mộ của 壬): áp khi vế khác đúng, còn lại không xét được,
    không bao giờ 'không áp'; có cả bàn áp và bàn không xét được."""
    loai = set()
    for i in range(0, len(TAT_CA_BAN), 3):
        _, kq = _kq(i, muc)
        ap = ma in kq.ma_ap()
        assert ap or ma in {c.ma for c, _ in kq.chua_xet}, i
        assert ma not in {c.ma for c, _ in kq.khong_ap}
        loai.add(ap)
    assert loai == {True, False}


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
# Số đo trên 1.080 bàn (06/11/2026). Câu không có bàn thật đủ điều kiện: DT-HN-11 (cả câu ChuaCoNguon: mộ của 庚). Kiểu
# "thiếu đúng 1" không có bàn thật (dựng tay trong test_l5_dung_than.py): 4 câu có vế ChuaCoNguon nên điều kiện không bao
# giờ sai (test_b4_mot_ve_chua_co_nguon_khong_bao_gio_khong_ap) và DT-HN-11. Không có điều kiện 'có X' luôn đúng.
# Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1): thêm 2 câu không bao giờ đủ trên Phi Bàn (máy đo 0 / 1.080 bàn; lý do tôi suy ra) → T3 dựng tay:
# - DT-HN-07 「六乙宫带击刑」: 女 = thiên 乙; 击刑 (L3-KH-01) xét thiên can của cung, mà thiên can ở cung đó là 乙 (kỳ, không
#   phải nghi) → không bao giờ có. Trước sửa: cung có địa / ám 乙 có thể có thiên nghi bị hình.
# - DT-NC-03 「妻妾和协」 (比和 乙, 丁): thiên 乙 và thiên 丁 luôn cách nhau 2 bước bay Lạc thư, không cặp cung nào như vậy cùng
#   hành → không bao giờ 比和. Trước sửa: lớp khác cho cặp cùng hành.
KHONG_DU = {"DT-HN-11", "DT-HN-07", "DT-NC-03"}
THIEU_KHONG_CO = {("DT-HN-02", 0), ("DT-HN-11", 0), ("DT-NC-06", 0), ("DT-YU-06", 0)}
TY_LE = (67, 70, 88, 92)  # SD-1: +DT-HN-09, MF-04, LY-02;  # Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1): đủ 66 → 64 (DT-HN-07, DT-NC-03)


def _ty_le():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET12 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = {(c.ma, i) for _, c in XET12 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})}
    return co_du, thieu1


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen12():
    co_du, thieu1 = _ty_le()
    assert {c.ma for _, c in XET12} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in XET12 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(XET12), len(thieu1), sum(len(c.dk) for _, c in XET12)) == TY_LE


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen12():
    mau, _ = duyet_1080()
    for _, c in CAU12:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: mua 「冬」, 凶格 không tính một mã L4 ----
def test_b6_mua_dong_du_thieu_khong_xet_duoc():
    """「冬月」 = tháng 亥子丑 (bảng 4 mùa L3-VS-03): đủ ở 亥 / 子 / 丑, thiếu ở tháng khác (申 thuộc 秋冬 nhưng không phải 冬),
    không xét được khi thiếu trụ tháng."""
    b = lap_ban(*TAT_CA_BAN[0])
    for thang, mong in (("乙亥", True), ("丙子", True), ("丁丑", True), ("戊寅", False), ("庚午", False), ("壬申", False)):
        assert danh_gia(NguCanh(b, "甲子", thang, "甲子"), ("mua", "冬"), {}).dung is mong, thang
    assert danh_gia(NguCanh(b, "甲子", "壬申", "甲子"), ("mua", "秋冬"), {}).dung is True
    assert danh_gia(NguCanh(b), ("mua", "冬"), {}).dung is None


def test_b6_hung_cach_khong_tinh_ma():
    """('hung_cach', A, (mã…)): không tính các mã L4 kê ra. Có cung mà 凶格 duy nhất là 三奇入墓 L4-HC-20 (bỏ mã → thiếu, giữ
    mã → đủ) và cung có thêm 凶格 khác (cả hai cách đều đủ). 凶格 không có trường hợp 'không xét được'."""
    chi = them = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        nc = _nc(i)
        for p in range(1, 10):
            ma = {c.quy_tac for c in nc.l4[p] if c.loai == "hung"}
            if "L4-HC-20" not in ma:
                continue
            a = danh_gia(nc, ("hung_cach", f"cung:{p}"), {}).dung
            k = danh_gia(nc, ("hung_cach", f"cung:{p}", ("L4-HC-20",)), {}).dung
            assert a is True and k is (len(ma) > 1), (i, p)
            chi += ma == {"L4-HC-20"}
            them += len(ma) > 1
    assert chi and them


@pytest.mark.slow
def test_hn_12_at_nhap_mo_luon_co_hc20():
    """Lý do bỏ HC-20 ở DT-HN-12 「乙奇入墓乘凶格」: hễ thiên 乙 nhập mộ thì cung đó có 三奇入墓 L4-HC-20 (cả 1.080 bàn; L3-NM-01
    chỉ lập cho thiên can), nên tính cả HC-20 thì 「乘凶格」 luôn đúng với thiên 乙. Ám / địa 乙 ở cung mộ thì không có HC-20.
    Câu áp khớp tính tay; có bàn thiên 乙 nhập mộ mà không có 凶格 khác (không áp)."""
    lech = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        b = nc.ban
        dung = False
        for p in range(1, 10):
            if "乙" in _ba_lop(b, p).values() and nhap_mo("can:乙", p, b.tham_so):
                ma = {c.quy_tac for c in nc.l4[p] if c.loai == "hung"}
                if b[p].thien_can == "乙":
                    assert "L4-HC-20" in ma, (i, p)
                    lech += ma == {"L4-HC-20"}
                dung |= len(ma - {"L4-HC-20"}) > 0
        _, kq = _kq(i, "DT-HN")
        assert ("DT-HN-12" in kq.ma_ap()) == dung, i
    assert lech


# ---- UK-08 占雪 ----
@pytest.mark.slow
def test_uk08_tuyet_dia_can_cung_den():
    """「或天心星乘壬癸二干到兑，或天柱星乘壬、癸二干到乾…各以落宫所得之干①以定其期」, chú ① 「地盘宫中干」: mốc = địa can ở
    cung 7 / 6 khi sao mang thiên 壬 / 癸 đến đó, mọi tầng, nguồn tr.pdf 70. Đủ 1.080 bàn so tính tay; câu DT-XE-01 áp đúng khi
    có mốc; có bàn có mốc và bàn không; mục khác không có mốc này."""
    co = khong = 0
    for i in range(len(TAT_CA_BAN)):
        b, (nam, thang, ngay, _) = _ban(i)
        kq = luan_doan(b, "DT-XE", nam, thang, ngay)
        can = [b[p].dia_can for s, p in (("心", 7), ("柱", 6)) if b[p].thien_sao == s and b[p].thien_can in "壬癸"]
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        assert sorted(m.moc for m in uk) == sorted(c for c in can for _ in range(4)), i
        hien = {"giờ": b.cuc.gio, "ngày": ngay, "tháng": thang, "năm": nam}
        assert all((m.lan_ke_tiep, m.so_buoc) == ke_tiep(hien[m.tang], m.moc) and m.nguon == "CQ tr.pdf 70 [in 55]"
                   for m in uk)
        assert ("DT-XE-01" in kq.ma_ap()) == bool(can), i
        co += bool(can)
        khong += not can
    assert co and khong
    b, (nam, thang, ngay, _) = _ban(4)
    for muc in ("DT-YU", "DT-HS", "DT-WG"):
        assert not [m for m in luan_doan(b, muc, nam, thang, ngay).ung_ky if m.ma == "L5-UK-08"], muc


# ---- vai đổi theo việc (占布种五谷) ----
def test_vai_theo_viec_ngu_coc():
    _, kq = _kq(11, "DT-WG")
    assert [v.doi_tuong for v in kq.vai["门"]] == ["mon:开"] and [v.doi_tuong for v in kq.vai["星"]] == ["sao:心"]
    for viec, mon, sao in (("稻谷", "伤", "冲"), ("黍稷", "杜", "辅"), ("棉花", "杜", "辅"), ("高梁", "景", "英"),
                           ("豆", "休", "蓬"), ("荞麦", "死", "芮"), ("蒜", "死", "芮")):
        vai = vai_cua(MUC["DT-WG"], (viec,))
        assert vai == {"门": f"mon:{mon}", "星": f"sao:{sao}"}, viec
        _, kq = _kq(11, "DT-WG", su_viec=(viec,))
        assert [v.doi_tuong for v in kq.vai["门"]] == [f"mon:{mon}"] and [v.doi_tuong for v in kq.vai["星"]] == [f"sao:{sao}"]


# ---- các chỗ cần phân biệt hai cách tính ----
@pytest.mark.slow
def test_yu_07_doc_thien_nham_khong_phai_thien_tru():
    """「冬月看天心星及天柱土宿」: đọc 天任 theo BTDT (anh Dũng duyệt 06/11/2026; CQ tr.pdf 203 「天柱金星…天任土星」). Có bàn
    mà đọc 天柱 thì DT-YU-07 ra khác; câu chỉ áp ở tháng 亥子丑."""
    c = next(c for c in MUC["DT-YU"].cau if c.ma == "DT-YU-07")
    vai = dict(MUC["DT-YU"].vai)
    khac = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        a = [danh_gia(nc, d, vai).dung for d in c.dk]
        t = [danh_gia(nc, d, {**vai, "任": "sao:柱"}).dung for d in c.dk]
        khac += all(a) != all(t)
        if all(a):
            assert nc.thang[-1] in "亥子丑"
    assert khac > 0
    assert HANH_SAO["任"] == "土" and HANH_SAO["柱"] == "金"


@pytest.mark.slow
def test_fm_so_hanh_mon_voi_sao_dia_ban():
    """占坟墓 「死门落宫与地盘之星相生 / 相克」: sao địa bàn là sao gốc, cùng hành với cung (cả 9 cung), nên so cung thì luôn 比和
    → so hành 死门 với sao địa bàn. Đủ 1.080 bàn so tính tay DT-FM-03; có bàn khắc, bàn không."""
    b0 = lap_ban(*TAT_CA_BAN[0])
    assert all(HANH_SAO[b0[p].sao_goc] == HANH_CUNG[p] for p in range(1, 10))
    gap = [0, 0]
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-FM")
        p = next(q for q in range(1, 10) if b[q].mon == "死")
        hm, hs = HANH_MON["死"], HANH_SAO[b[p].sao_goc]
        dung = KHAC[hm] == hs or KHAC[hs] == hm
        assert ("DT-FM-03" in kq.ma_ap()) == dung, i
        gap[dung] += 1
    assert all(gap)


def test_fm_04_cung_tu_mon_khong_bao_gio_cat_mon():
    """「不得奇门护持」: cung 死门 luôn có môn 死 (không phải 吉门), nên đọc 「奇门」 = 得奇 + 吉门 thì vế này luôn đúng; câu dùng
    得奇 và có bàn 得奇 (không áp) lẫn không 得奇."""
    gap = [0, 0]
    for i in range(0, len(TAT_CA_BAN), 2):
        nc = _nc(i)
        assert danh_gia(nc, ("cat_mon", "mon:死"), {}).dung is False
        gap[danh_gia(nc, ("dac_ky", "mon:死"), {}).dung] += 1
    assert all(gap)


@pytest.mark.slow
def test_mn_04_thien_bong_la_sao_dia_ban():
    """占买奴婢 「乘元武、天蓬者，偷盗」: 天蓬 thiên bàn không bao giờ cùng cung 天芮 thiên bàn (cả 1.080 bàn), nên đọc sao địa
    bàn 天蓬 (cung 1). Câu áp khớp tính tay; có bàn áp vì 天芮 ở cung 1 và bàn áp vì 元武."""
    gap = {"蓬": 0, "元": 0}
    for i in range(len(TAT_CA_BAN)):
        b, kq = _kq(i, "DT-MN")
        p = next(q for q in range(1, 10) if b[q].thien_sao == "芮")
        assert b[p].thien_sao != "蓬"
        dung = p == 1 or b[p].thien_than == "元"
        assert ("DT-MN-04" in kq.ma_ap()) == dung, i
        gap["蓬"] += p == 1
        gap["元"] += b[p].thien_than == "元"
    assert all(gap.values())


@pytest.mark.slow
def test_hs_02_canh_cach_o_cung_huu_mon():
    """占河水消涨 「休门乘旺相气而值庚格」 (anh Dũng duyệt 06/11/2026): 年月日时格 L4-HC-15 ở cung 休门, không phải 庚格 UK-01 cả
    bàn. Có bàn mà hai cách ra khác; DT-HS-05 không áp khi cung 休门 có HC-15 hoặc thiên 壬."""
    khac = gap = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        b = nc.ban
        _, kq = _kq(i, "DT-HS")
        p = next(q for q in range(1, 10) if b[q].mon == "休")
        hc = any(c.quy_tac == "L4-HC-15" for c in nc.l4[p])
        uk = danh_gia(nc, ("canh_cach_thanh",), {}).dung
        khac += hc != uk
        gap += hc
        assert ("DT-HS-05" in kq.ma_ap()) == (not hc and b[p].thien_can != "壬"), i
    assert khac and gap


@pytest.mark.slow
def test_hn_01_can_hop_co_ban_rieng():
    """「相生合则成」 (anh Dũng duyệt: tương sinh hoặc 乙 / 庚 trên dưới cùng cung): có bàn chỉ có 干合 mà cung không tương sinh
    (bỏ vế 合 thì ra khác). Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1): 乙, 庚 chỉ lớp thiên; số đo 08/11/2026: 696 / 1.080 bàn áp, 336 bàn chỉ có 合
    (trước sửa: 乙, 庚 cả ba lớp, vế tương sinh gần như luôn đúng, áp > 90% bàn)."""
    chi_hop = ap = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        ts = danh_gia(nc, ("tuong_sinh", "can:乙", "can:庚"), {}).dung
        hop = danh_gia(nc, ("gia", "can:乙", "can:庚"), {}).dung or danh_gia(nc, ("gia", "can:庚", "can:乙"), {}).dung
        _, kq = _kq(i, "DT-HN")
        assert ("DT-HN-01" in kq.ma_ap()) == (ts or hop), i
        chi_hop += hop and not ts
        ap += ts or hop
    assert (chi_hop, ap) == (336, 696)


@pytest.mark.slow
def test_chu_ngu_kep_mot_trong_hai_va_tinh_ca_hai():
    """Chủ ngữ kép = một trong hai (anh Dũng duyệt 06/11/2026): DT-NC-01 có bàn chỉ 乙 hoặc chỉ 丁 sinh 庚. Câu có 「并」
    (DT-XQ-01) = cả hai: có bàn chỉ một trong hai được sinh (không áp)."""
    mot = mot_xq = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        nc = _nc(i)
        a = danh_gia(nc, ("sinh", "can:乙", "can:庚"), {}).dung
        d = danh_gia(nc, ("sinh", "can:丁", "can:庚"), {}).dung
        _, kq = _kq(i, "DT-NC")
        assert ("DT-NC-01" in kq.ma_ap()) == (a or d), i
        mot += a != d
        x = danh_gia(nc, ("sinh", "tru:岁", "nguoi:日干"), {}).dung
        y = danh_gia(nc, ("sinh", "tru:岁", "sao:柱"), {}).dung
        _, kq = _kq(i, "DT-XQ")
        assert ("DT-XQ-01" in kq.ma_ap()) == (x and y), i
        mot_xq += x != y
    assert mot and mot_xq


def test_wg_03_khong_tinh_tinh_mon_nhap_mo():
    """占布种五谷 「九星内有被克或值空亡、入墓而得凶格」: 凶格 không tính chính 星门入墓 L4-HC-22. Có bàn sao nhập mộ mà 凶格 duy
    nhất ở cung là HC-22 (tính cả HC-22 thì ra khác)."""
    c = next(c for c in MUC["DT-WG"].cau if c.ma == "DT-WG-03")
    vai = dict(MUC["DT-WG"].vai)
    khac = 0
    for i in range(len(TAT_CA_BAN)):
        nc = _nc(i)
        a = all(danh_gia(nc, d, vai).dung for d in c.dk)
        t = danh_gia(nc, c.dk[0], vai).dung and danh_gia(nc, ("hung_cach", "星"), vai).dung
        khac += a != t
    assert khac > 0

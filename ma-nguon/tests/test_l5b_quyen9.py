# -*- coding: utf-8 -*-
"""L5b quyển 9 (CQ tr.pdf 58–60, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục (11 tiêu đề = 4 mục L5a + 7 mục mới, kế hoạch ghi 6 vì
OCR dính tiêu đề 占请医), danh sách chưa hỗ trợ, tỉ lệ bàn thật, luật ứng kỳ UK-08 của 占病愈 (can khắc can ở cung 天芮) và
của 占病 L5a (天芮废之日), ton_tai của 占殿试 / 占请医, 庚加辛 và cung 矢 của 占武科举, bảng tượng 8 cung của 占何病症.
Quyển 9 không thêm điều kiện nguyên tử, không thêm yếu tố, không thêm đầu vào cho luan_doan.
Những chỗ cần phân biệt hai cách tính đều duyệt nhiều bàn và đòi có bàn làm hai cách cho kết quả khác nhau.
"""
import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.l5_quan_he import cach_cat_tinh  # 吉格 theo QU-06 mới (sửa L-2b 08/11/2026)
from kmdg.co_so import CAN, CHI, HANH_CAN, HANH_CUNG, KHAC, SINH
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai, vuong_suy
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_9, luan_doan
from tieu_de_quyen import LOAI_Q9, TIEU_DE_Q9
from kmdg.l5_ung_ky import ke_tiep
from kmdg.l5_yeu_to import NguoiHoi

Q9 = [MUC[m] for m in QUYEN_9]
CAU9 = [(m, c) for m in Q9 for c in m.cau]
CHT9 = {c.ma for m, c in CAU9 if any(d[0] == "chua_ho_tro" for d in c.dk)}
XET9 = [(m, c) for m, c in CAU9 if c.ma not in CHT9]
L5A_Q9 = {"占科举": "DT-KC", "占乡会试": "DT-XH", "占病": "DT-BE", "占病吉凶": "DT-BJ"}


# ---- B5: số mục ----
def test_b5_so_muc_quyen9():
    """11 tiêu đề trên ảnh tr.pdf 58–60 = 4 mục L5a + 7 mục L5b mới (占请医 OCR dính dòng); không mục nào loại."""
    assert len(TIEU_DE_Q9) == 11 == len(set(TIEU_DE_Q9)) and LOAI_Q9 == {}
    assert sorted(m.ten for m in Q9) == sorted(set(TIEU_DE_Q9) - set(L5A_Q9)) and len(Q9) == 7
    assert all(MUC[ma].ten == ten and MUC[ma].dot == "L5a" for ten, ma in L5A_Q9.items())
    assert {m.ma for m in MUC.values() if 58 <= m.trang <= 60} == set(QUYEN_9) | set(L5A_Q9.values())
    assert all(58 <= m.trang <= 60 and all(58 <= c.trang <= 60 for c in m.cau) for m in Q9)
    assert len(CAU9) == 44 and "占请医" in TIEU_DE_Q9


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q9:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT9)
            assert "ChuaCoNguon" not in r["trang_thai"], c.ma
    for m in Q9:  # quyển 9 không có 天乙; V30 ở mục có 年命日干
        assert "V29" not in QT5[m.ma]["bien_the"]
        assert ("V30" in QT5[m.ma]["bien_the"]) == (m.ma in ("DT-TS", "DT-SK", "DT-WK")), m.ma
    assert "占病愈" in QT5["L5-UK-08"]["noi_dung"] and "废、没之日" in QT5["L5-UK-08"]["noi_dung"]


# ---- B4: chưa hỗ trợ ----
CHT9_KY_VONG = {"DT-HB-02"}   # SD-1 10/12/2026 mở theo L5-SD-05: DT-TS-07, DT-SK-04, DT-SK-05, DT-DS-05                           # bảng can → hàn nhiệt hư thực sách không cho


def test_b4_danh_sach_chua_ho_tro():
    assert CHT9 == CHT9_KY_VONG
    for m, c in CAU9:
        if c.ma in CHT9:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]


@pytest.mark.parametrize("ma", sorted(CHT9_KY_VONG))
def test_b4_chua_ho_tro_luon_chua_xet(ma):
    muc = next(m.ma for m, c in CAU9 if c.ma == ma)
    for i in range(0, len(TAT_CA_BAN), 7):
        nam, thang, ngay, sinh = tru_cua(i)
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), huong=huong_cua(i))
        assert ma not in kq.ma_ap() and "ChuaHoTro" in dict((c.ma, l) for c, l in kq.chua_xet)[ma]


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET9:
        assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
# Số đo trên 1.080 bàn (06/11/2026): mọi câu xét được có bàn thật đủ điều kiện. Kiểu "thiếu đúng 1" không có bàn thật:
# DT-BY-01, DT-WK-10 điều kiện 0 ('có 天芮', 'có 庚': luôn có trên bàn) → dựng tay trong test_l5_dung_than.py.
# Sửa L-2b 08/11/2026 (QU-06 mới, anh Dũng duyệt): DT-TS-01 không còn bàn đủ trong lượt duyệt 1 bộ trụ (cung 日干 có
# 门宫和义 mà không có cát môn nay không tính 吉格) → T3 dựng tay. Vẫn áp được: máy đo 23 tổ hợp khi thử 10 can ngày sinh
# trên 1.080 bàn (so 1.080 bàn trước / sau sửa: chỉ đổi DT-TS-01 ở quyển 9).
KHONG_DU = {"DT-TS-01"}
# Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1): DT-WK-04 điều kiện 4 (矢 tương sinh 举子) không còn bàn thật thiếu đúng điều kiện đó (举子 = 日干 nay một cung;
# trước sửa có nhờ 日干 ở lớp khác) → dựng tay. Máy đo bằng so 1.080 bàn trước / sau sửa.
THIEU_KHONG_CO = {("DT-BY-01", 0), ("DT-WK-10", 0), ("DT-WK-04", 4)}  # DT-WK-10: 'có 庚' cũng luôn đúng
TY_LE = (42, 43, 64, 67)  # SD-1: +DT-TS-07, SK-04, SK-05, DS-05;  # Sửa L-2 08/11/2026 (QU-01 thiên bàn, anh Dũng duyệt PA1): thiếu-1 57 → 56; L-2b: đủ 39 → 38


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen9():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET9 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = {(c.ma, i) for _, c in XET9 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})}
    assert {c.ma for _, c in XET9} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in XET9 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(XET9), len(thieu1), sum(len(c.dk) for _, c in XET9)) == TY_LE


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen9():
    mau, _ = duyet_1080()
    for _, c in CAU9:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- UK-08 占病愈: can khắc thiên / địa can ở cung 天芮 ----
def _khac_can(can):
    return {c for c in CAN if KHAC[HANH_CAN[c]] == HANH_CAN[can]}


def test_uk08_benh_du_can_khac_can_cung_thien_nhue():
    """「克天芮落宫之干支者为愈期。如甲乙木克戊己土之类」: mốc = hai can của hành khắc thiên can và địa can ở cung 天芮,
    mỗi tầng một lần gặp kế tiếp; nguồn tr.pdf 60. Duyệt nhiều bàn; có bàn mà thiên và địa can cho mốc khác nhau."""
    khac = 0
    for i in range(0, len(TAT_CA_BAN), 5):
        nam, thang, ngay, _ = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        p = next(q for q in range(1, 10) if b[q].thien_sao == "芮")
        kq = luan_doan(b, "DT-BY", nam, thang, ngay)
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        mong = _khac_can(b[p].thien_can) | _khac_can(b[p].dia_can)
        assert {m.moc for m in uk} == mong and len(mong) in (2, 4), i
        for m in uk:
            hien = {"giờ": b.cuc.gio, "ngày": ngay, "tháng": thang, "năm": nam}[m.tang]
            assert (m.lan_ke_tiep, m.so_buoc) == ke_tiep(hien, m.moc) and m.nguon == "CQ tr.pdf 60 [in 45]"
        assert {m.tang for m in uk} == {"giờ", "ngày", "tháng", "năm"} and "DT-BY-01" in kq.ma_ap()
        khac += _khac_can(b[p].thien_can) != _khac_can(b[p].dia_can)
    assert khac > 0
    # ví dụ của sách: can 戊 / 己 (Thổ) → 甲乙 (Mộc)
    assert _khac_can("戊") == _khac_can("己") == {"甲", "乙"}


def test_uk08_benh_phe_chi_ngay():
    """占病 (L5a) 「以天芮废、没之日为愈期」: chi ngày mà 天芮 ở 废 theo bảng vượng suy sao (V27) = 巳, 午 (Thổ 废 mùa Hỏa);
    chỉ tầng ngày; cờ ghi rõ là áp bảng theo tháng vào chi ngày (tôi tự chọn) và 没 chưa có bảng."""
    assert {z for z in CHI if vuong_suy("sao:芮", z)[0] == "废"} == {"巳", "午"}
    for i in range(0, len(TAT_CA_BAN), 41):
        nam, thang, ngay, _ = tru_cua(i)
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), "DT-BE", nam, thang, ngay)
        uk = [m for m in kq.ung_ky if m.ma == "L5-UK-08"]
        assert sorted(m.moc for m in uk) == ["午", "巳"] and {m.tang for m in uk} == {"ngày"}
        assert all((m.lan_ke_tiep, m.so_buoc) == ke_tiep(ngay, m.moc) for m in uk)
        assert all(m.nguon == "CQ tr.pdf 59 [in 44]" and "anh Dũng duyệt" in m.co[0] and "没" in m.co[1] for m in uk)
        assert "DT-BE-05" in {c.ma for c, _ in kq.chua_xet}  # câu vẫn ChuaHoTro (没 chưa có bảng)
    b = lap_ban(*TAT_CA_BAN[3])
    assert not [m for m in luan_doan(b, "DT-BE", "甲辰", "丙寅", None).ung_ky if m.ma == "L5-UK-08"]
    for muc in ("DT-BJ", "DT-QI", "DT-HB"):
        assert not [m for m in luan_doan(b, muc, "甲辰", "丙寅", "乙未").ung_ky if m.ma == "L5-UK-08"], muc


# ---- ton_tai: 占殿试 (cung của 景门 / 丁), 占请医 (cung của 天心 / 乙) ----
def _l3l4(i):
    nam, thang, ngay, sinh = tru_cua(i)
    b = lap_ban(*TAT_CA_BAN[i])
    l3 = trang_thai(b, ngay, thang)
    return b, l3, cach_cuc(b, l3, nam, thang, ngay), (nam, thang, ngay, sinh)


def _kmcc(b, l4, p):
    o = b[p]
    return bool({o.thien_can, o.am_can, o.dia_can} & set("乙丙丁")) and o.mon in "开休生" and \
        bool(cach_cat_tinh(l4[p])[0])


@pytest.mark.slow
def test_ds_01_cung_mot_cung_sinh_va_ky_mon_cat_cach():
    """「岁干所乘之宫来生景门、丁奇之落宫，再得奇门吉格」: cùng một cung của 景门 / 丁 được cung 岁干 sinh và có 奇门吉格.
    So tính tay trên nhiều bàn; có bàn mà hai điều kiện do hai cung khác nhau thỏa (ghép lẫn thì ra khác)."""
    co = lech = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        b, _, l4, (nam, thang, ngay, _) = _l3l4(i)
        kq = luan_doan(b, "DT-DS", nam, thang, ngay)
        cung = sorted({v.cung for v in kq.vai["文章"]})
        tue = {v.cung for v in kq.vai["岁干"]}
        sinh = {p for p in cung if any(SINH[HANH_CUNG[q]] == HANH_CUNG[p] for q in tue)}
        km = {p for p in cung if _kmcc(b, l4, p)}
        assert ("DT-DS-01" in kq.ma_ap()) == bool(sinh & km), i
        assert ("DT-DS-02" in kq.ma_ap()) == bool(sinh and not sinh & km), i
        co += bool(sinh & km)
        lech += bool(sinh) and bool(km) and not sinh & km
    assert co > 0 and lech > 0


@pytest.mark.slow
def test_qi_luong_y_thoi_y_dung_y():
    """良医: một cung của 天心 / 乙 có 奇门吉格; 时医: một cung vượng mà không 奇门吉格; 庸医: không cung nào vượng, không cung
    nào 奇门吉格. Ba câu theo tính tay; có bàn mà một cung vượng còn cung khác có 奇门吉格 (时医 và 良医 cùng áp)."""
    ca_hai = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        b, _, l4, (nam, thang, ngay, _) = _l3l4(i)
        kq = luan_doan(b, "DT-QI", nam, thang, ngay)
        cung = {v.cung for v in kq.vai["医"]}
        vg = {p for p in cung if vuong_suy(f"cung:{p}", thang[-1])[0] in ("旺", "相")}
        km = {p for p in cung if _kmcc(b, l4, p)}
        ap = kq.ma_ap()
        assert ("DT-QI-01" in ap) == bool(km) and ("DT-QI-02" in ap) == bool(vg - km), i
        assert ("DT-QI-03" in ap) == (not vg and not km), i
        ca_hai += bool(km) and bool(vg - km)
    assert ca_hai > 0


# ---- 占武科举: 庚加辛, cung 矢 ----
@pytest.mark.slow
def test_wk_canh_gia_tan_va_cung_thi():
    """「庚加辛宫主矢中红心」 = 庚 (thiên / ám) trên địa 辛 (L4-QU-01); 「庚落艮、乾，矢落四角；巽、震、坤、兑，矢落两旁」:
    cung thiên 庚. Duyệt đủ 1.080 bàn so tính tay; mỗi câu đều có bàn đúng và bàn sai."""
    dem = {"06": [0, 0], "07": [0, 0], "08": [0, 0]}
    for i in range(len(TAT_CA_BAN)):
        b, _, _, (nam, thang, ngay, sinh) = _l3l4(i)
        kq = luan_doan(b, "DT-WK", nam, thang, ngay, NguoiHoi(ngay_sinh=sinh))
        gia = any(b[p].dia_can == "辛" and "庚" in (b[p].thien_can, doi_giap(b[p].am_can, b.cuc.gio, b.tham_so)) for p in range(1, 10))
        p = next(q for q in range(1, 10) if b[q].thien_can == "庚")
        for k, dung in (("06", gia), ("07", p in (6, 8)), ("08", p in (2, 3, 4, 7))):
            assert (f"DT-WK-{k}" in kq.ma_ap()) == dung, (i, k)
            dem[k][dung] += 1
    assert all(a and b for a, b in dem.values()), dem


# ---- 占何病症: bảng tượng 8 cung ----
TEN_CUNG = {1: "坎", 2: "坤", 3: "震", 4: "巽", 6: "乾", 7: "兑", 8: "艮", 9: "离"}


def test_hb_bang_tuong_tam_cung():
    """Mỗi câu DT-HB-01-p ứng với một cung, lời bắt đầu bằng tên cung đó (chữ theo ảnh); trên mỗi bàn đúng một câu áp
    (cung của 天芮), Trung 5 không câu nào (sách không nói)."""
    cau = {next(iter(c.dk[0][2])): c for c in MUC["DT-HB"].cau if c.ma.startswith("DT-HB-01-")}
    assert sorted(cau) == sorted(TEN_CUNG)
    for p, c in cau.items():
        assert c.ma == f"DT-HB-01-{p}" and TEN_CUNG[p] in c.loi[:2], c.ma
    gap5 = 0
    for i in range(0, len(TAT_CA_BAN), 4):
        b = lap_ban(*TAT_CA_BAN[i])
        p = next(q for q in range(1, 10) if b[q].thien_sao == "芮")
        ap = {m for m in luan_doan(b, "DT-HB", *tru_cua(i)[:3]).ma_ap() if m.startswith("DT-HB-01-")}
        assert ap == ({f"DT-HB-01-{p}"} if p != 5 else set()), i
        gap5 += p == 5
    assert gap5 > 0


# ---- Anh Dũng duyệt 06/11/2026: DT-WK-10 theo BTDT; chú 臞仙 thêm vào 占病吉凶 (DT-BJ-12) ----
def test_wk_10_so_cung_la_so_mui_ten():
    """「庚落几宫，计中几矢」 (BTDT §1028; ảnh CQ in 戊宫): câu luôn áp, bằng chứng ghi cung của thiên 庚 (= số mũi tên)."""
    for i in range(0, len(TAT_CA_BAN), 29):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-WK", *tru_cua(i)[:3])
        p = next(q for q in range(1, 10) if b[q].thien_can == "庚")
        cl = next(c for c in kq.ap if c.ma == "DT-WK-10")
        assert f"cung {p}" in cl.dieu_kien[0].bang_chung and "BTDT §1028" in cl.ghi_chu
    assert "anh Dũng duyệt" in QT5["DT-WK-10"]["ghi_chu"] and QT5["DT-WK-10"]["trang_thai"].startswith("Có vị trí")


@pytest.mark.slow
def test_bj_12_tu_mon_gia_sinh_mon():
    """臞仙 「死门加生门，占病死者复生」 (chú ① tr.pdf 60): 死门 thiên bàn ở cung có môn gốc 生 (cung 8). Đủ 1.080 bàn so tính
    tay; có bàn đúng và bàn sai."""
    gap = [0, 0]
    for i in range(len(TAT_CA_BAN)):
        b = lap_ban(*TAT_CA_BAN[i])
        dung = b[8].mon == "死"
        assert ("DT-BJ-12" in luan_doan(b, "DT-BJ", *tru_cua(i)[:3]).ma_ap()) == dung, i
        gap[dung] += 1
    assert all(gap)
    r = QT5["DT-BJ-12"]
    assert r["vi_tri"] == "tr.pdf 60" and "臞仙" in r["ghi_chu"] and "anh Dũng duyệt" in r["ghi_chu"]

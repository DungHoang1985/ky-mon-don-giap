# -*- coding: utf-8 -*-
"""L5b quyển 8 (CQ tr.pdf 55–57, xem ảnh 06/11/2026) — tiêu chí B1–B6 của KE_HOACH_L5_PHI_BAN.md mục 9d.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mục mới chạy chung trong test_l5_dung_than.py (tham số hóa
theo mọi câu của MUC). File này kiểm phần riêng của quyển: số mục, danh sách chưa hỗ trợ / chưa có nguồn, tỉ lệ bàn
thật, yếu tố mới (cung_tai, can_dia_tai, 'X_tai:' theo một yếu tố), 天乙 riêng của 占放债 (「值符下临之星」, không theo
V29) và chú ③ 干仪, 体用 của 占求财谋望, 得门 ở cung 甲子戊 của 占求财, ton_tai ở 合伙 / 买货 / 脱货求财, 勾陈 ở âm độn.
Quyển 8 không thêm điều kiện nguyên tử mới (chỉ thêm cách viết yếu tố) và không thêm đầu vào mới cho luan_doan.
Những chỗ cần phân biệt hai cách tính đều duyệt nhiều bàn và đòi có bàn làm hai cách cho kết quả khác nhau.
"""
import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.l5_quan_he import cach_cat_tinh  # 吉格 theo QU-06 mới (sửa L-2b 08/11/2026)
from kmdg.bien_the import ThamSo
from kmdg.co_so import HANH_CAN, HANH_CUNG, HANH_MON, HANH_SAO, KHAC, SINH
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai, vuong_suy
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_8, luan_doan
from tieu_de_quyen import LOAI_Q8, TIEU_DE_Q8
from kmdg.l5_quan_he import danh_gia
from kmdg.l5_yeu_to import NguCanh, NguoiHoi
from kmdg.loi import ChuaCoNguon

Q8 = [MUC[m] for m in QUYEN_8]
CAU8 = [(m, c) for m in Q8 for c in m.cau]


def _ccn(d):
    if isinstance(d, tuple) and d and d[0] == "chua_co_nguon":
        return [d[1]]
    return [x for e in d for x in _ccn(e)] if isinstance(d, (list, tuple)) else []


CHT8 = {c.ma for m, c in CAU8 if any(d[0] == "chua_ho_tro" for d in c.dk)}
CCN8 = {c.ma for m, c in CAU8 if _ccn(c.dk)}  # quyển 8: ChuaCoNguon chỉ nằm trong một vế 「hoặc」
XET8 = [(m, c) for m, c in CAU8 if c.ma not in CHT8]
VUONG = {"旺", "相"}


# ---- B5: số mục ----
def test_b5_so_muc_quyen8():
    """13 tiêu đề trên ảnh tr.pdf 55–57 = 13 mục L5b mới; không mục nào đã làm ở L5a, không mục nào loại."""
    assert len(TIEU_DE_Q8) == 13 == len(set(TIEU_DE_Q8)) and LOAI_Q8 == {}
    assert sorted(m.ten for m in Q8) == sorted(TIEU_DE_Q8) and len(Q8) == 13
    assert not [m for m in MUC.values() if m.dot != "L5b-8" and 55 <= m.trang <= 57]
    assert all(55 <= m.trang <= 57 and all(55 <= c.trang <= 57 for c in m.cau) for m in Q8)
    assert len(CAU8) == 80   # +DT-HH-05, DT-HH-06 (A3, anh Dũng chốt 18/12/2026)


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q8:
        assert QT5[m.ma]["khoa_tra"] == m.khoa and "06/11/2026" in QT5[m.ma]["trang_thai"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == "trích tay 06/11/2026"
            assert ("06/11/2026" in r["trang_thai"]) != (c.ma in CHT8)
            assert ("ChuaCoNguon" in r["trang_thai"]) == (c.ma in CCN8), c.ma
    # V29 theo giá trị vai: 占放债 có vai tên 天乙 nhưng là 「值符下临之星」, không dùng V29
    assert "V29" not in QT5["DT-FZ"]["bien_the"] and "值符下临之星" in QT5["DT-FZ"]["ghi_chu"]
    for ma in ("DT-TH", "DT-JE", "DT-TZ"):
        assert "V29" in QT5[ma]["bien_the"], ma
    assert "chú gần V29 = (a)" in QT5["DT-JE"]["ghi_chu"]


# ---- B4: chưa hỗ trợ / chưa có nguồn ----
CHT8_KY_VONG = set()  # SD-1 10/12/2026 mở theo L5-SD-05: DT-QM-05, -06, DT-QC-07, DT-MY-03, -05, DT-HH-04, DT-KD-04, DT-TQ-05
CCN8_KY_VONG = {"DT-QC-04", "DT-MH-04", "DT-FZ-04", "DT-DF-05", "DT-QC-07", "DT-MY-05"}      # 墓 / 绝 chưa có bảng, trong một vế 「hoặc」


def test_b4_danh_sach_chua_ho_tro_chua_co_nguon():
    assert CHT8 == CHT8_KY_VONG and CCN8 == CCN8_KY_VONG
    for m, c in CAU8:
        if c.ma in CHT8:
            assert len(c.dk) == 1 and c.dk[0][1], c.ma  # chỉ một điều kiện ChuaHoTro, có lý do
            assert QT5[c.ma]["trang_thai"].startswith("Chưa đủ chữ") and c.dk[0][1] in QT5[c.ma]["ghi_chu"]
        if c.ma in CCN8:
            for ly_do in _ccn(c.dk):
                assert "chưa có bảng" in ly_do and ly_do in QT5[c.ma]["ghi_chu"]


def _quet(ma, buoc=7):
    muc = next(m.ma for m, c in CAU8 if c.ma == ma)
    for i in range(0, len(TAT_CA_BAN), buoc):
        nam, thang, ngay, sinh = tru_cua(i)
        yield luan_doan(lap_ban(*TAT_CA_BAN[i]), muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), huong=huong_cua(i))


@pytest.mark.parametrize("ma", sorted(CHT8_KY_VONG))
def test_b4_chua_ho_tro_luon_chua_xet(ma):
    for kq in _quet(ma):
        assert ma not in kq.ma_ap() and "ChuaHoTro" in dict((c.ma, l) for c, l in kq.chua_xet)[ma]


@pytest.mark.parametrize("ma", sorted(CCN8_KY_VONG))
def test_b4_chua_co_nguon_khong_bao_gio_khong_ap_sai(ma):
    """Vế ChuaCoNguon luôn không xét được: câu chỉ vào chua_xet với lý do ChuaCoNguon khi mọi vế khác sai; vế đó không
    bao giờ làm câu thành 'không áp' (câu 'không' + 「hoặc」 như DT-QC-04 thì không bao giờ áp)."""
    gap = 0
    for kq in _quet(ma):
        ly_do = dict((c.ma, l) for c, l in kq.chua_xet)
        if ma in ly_do:
            gap += "ChuaCoNguon" in ly_do[ma]
        for c, thieu in kq.khong_ap:
            if c.ma == ma:
                # điều kiện 「có … mà …」 (ton_tai, DT-QC-07 SD-1) gộp bằng chứng các vế: sai do vế khác, không do vế ChuaCoNguon
                assert not any("ChuaCoNguon" in d.bang_chung and d.dung is False and not d.ten.startswith("có ")
                               for d in thieu)
        if ma == "DT-QC-04":
            assert ma not in kq.ma_ap()
    assert gap > 0


@pytest.mark.slow
def test_b4_cau_xet_duoc_co_ap_hoac_khong_ap():
    mau, _ = duyet_1080()
    for _, c in XET8:
        assert any(loai in ("ap", "khong_ap") for loai, _ in mau[c.ma]), c.ma


# ---- B2: tỉ lệ bàn thật / dựng tay; B3 phủ mục mới ----
@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen8():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in XET8 if any(l == "ap" for l, _ in mau.get(c.ma, {}))}
    thieu1 = {(c.ma, i) for _, c in XET8 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})}
    tong_thieu1 = sum(len(c.dk) for _, c in XET8)
    # Câu không có bàn thật đủ điều kiện → T3 kiểm bằng điều kiện dựng tay (test_l5_dung_than.py). Lý do:
    # - DT-QC-04: vế 「不落空亡、墓绝」 cần 墓 của can 戊 và 绝 (chưa có bảng) → không bao giờ đủ.
    khong_du = {c.ma for _, c in XET8} - co_du
    assert khong_du == KHONG_DU, sorted(khong_du)
    thieu_khong_co = {(c.ma, i) for _, c in XET8 for i in range(len(c.dk))} - thieu1
    assert thieu_khong_co == THIEU_KHONG_CO, sorted(thieu_khong_co)
    assert (len(co_du), len(XET8), len(thieu1), tong_thieu1) == TY_LE


# Số đo trên 1.080 bàn (06/11/2026). Kiểu "thiếu đúng 1 điều kiện" không có bàn thật → dựng tay; lý do từng chỗ:
KHONG_DU = {"DT-QC-04"}
THIEU_KHONG_CO = {
    # vế 「hoặc」 có ChuaCoNguon (绝, hoặc 墓 của thần) không bao giờ sai → điều kiện đó không bao giờ "thiếu"
    ("DT-DF-05", 0), ("DT-FZ-04", 0), ("DT-MH-04", 0), ("DT-TH-06", 0),
    # DT-QC-04: điều kiện 2 (không 空亡 / 墓绝) không bao giờ đúng → không thể thiếu đúng điều kiện 0, 1 hay 3
    ("DT-QC-04", 0), ("DT-QC-04", 1), ("DT-QC-04", 3),
    # 生门 (土) 旺相 chỉ ở mùa Hỏa / tháng Thổ: cung Mộc (体 khắc 门) khi đó luôn 废 / 囚, cung Thủy (门 khắc 体) luôn
    # 囚 / 休 → 「体衰」 / 「用衰」 của 生门 không thể thiếu một mình (cấu trúc bảng 4 mùa L3-VS-01)
    ("DT-QM-03-门", 1), ("DT-QM-04-门", 1),
    # DT-KD-02 「相比和不克制」: sửa L-2 (QU-01 thiên bàn, anh Dũng duyệt PA1 08/11/2026) → 日干 một cung; 开门 và 日干 比和
    # (cùng hành) thì không thể khắc nhau → không thể thiếu đúng điều kiện 1 (trước sửa: 日干 2–3 cung, cặp này 比和 cặp kia khắc)
    ("DT-KD-02", 1),
    # SD-1 (10/12/2026) DT-MY-05: vế 0 「墓绝」 có 绝 ChuaCoNguon (không bao giờ sai); vế 2 凶格 ở cung 生门 không bao giờ là điều kiện
    # thiếu duy nhất trên 1.080 bàn (đo máy, test_b2)
    ("DT-MY-05", 0), ("DT-MY-05", 2),
}
# A3 nl-buoc34-loi (anh Dũng chốt 18/12/2026): +DT-HH-05, DT-HH-06; trước: (77, 78, 102, 114); đo độc lập bao-cao/pr-may/nl-buoc34-loi-do-ky-vong/
TY_LE = (79, 80, 104, 116)  # SD-1 10/12/2026: +8 câu nhóm C (QM-05/06, QC-07, MY-03/05, HH-04, KD-04, TQ-05); trước: (69, 70, 88, 98); sửa L-2 08/11/2026: thiếu-1 89 → 88 (DT-KD-02 điều kiện 1, xem trên)


@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen8():
    mau, _ = duyet_1080()
    for _, c in CAU8:
        assert c.ma in mau and NGUON[c.ma].startswith("CQ tr.pdf ")
        for (_, _), (_, _, cl) in mau[c.ma].items():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- B6: yếu tố mới (quyển 8 không thêm điều kiện nguyên tử mới): đủ / thiếu / không xét được ----
def _nc(i, huong=None, thang=True, ngay=True, ts=None):
    b = lap_ban(*TAT_CA_BAN[i], *((ts,) if ts else ()))
    nam, th, ng, sinh = tru_cua(i)
    l3 = trang_thai(b, ng, th)
    l4 = cach_cuc(b, l3, nam, th, ng)
    return NguCanh(b, nam, th if thang else None, ng if ngay else None, NguoiHoi(ngay_sinh=sinh), None, l3, l4, None,
                   frozenset(), huong)


def test_b6_cung_tai_va_sao_tai_theo_yeu_to():
    """'cung_tai:mon:生' = cung 生门 làm yếu tố (hành cung); 'sao_tai:mon:生' = sao thiên bàn ở cung 生门;
    'sao_dia_tai:值符' = sao gốc ở cung Trực Phù; 'can_dia_tai:值符' = địa can ở cung đó. Điều kiện hanh_sinh trên
    yếu tố mới khớp tính tay (đủ và thiếu đều gặp)."""
    du = thieu = 0
    for i in range(0, len(TAT_CA_BAN), 3):
        nc = _nc(i)
        b = nc.ban
        p = next(q for q in range(1, 10) if b[q].mon == "生")
        h = b.cung_can_gio
        assert [(v.cung, v.doi_tuong) for v in nc.vi_tri("cung_tai:mon:生")] == [(p, f"cung:{p}")]
        assert [(v.cung, v.doi_tuong) for v in nc.vi_tri("sao_tai:mon:生")] == [(p, f"sao:{b[p].thien_sao}")]
        assert [(v.cung, v.doi_tuong) for v in nc.vi_tri("sao_dia_tai:值符")] == [(h, f"sao:{b[h].sao_goc}")]
        assert [(v.cung, v.doi_tuong, v.lop) for v in nc.vi_tri("can_dia_tai:值符")] == [(h, f"can:{b[h].dia_can}", "địa")]
        d = danh_gia(nc, ("hanh_sinh", "sao_tai:mon:生", "cung_tai:mon:生"), {})
        assert d.dung is (SINH[HANH_SAO[b[p].thien_sao]] == HANH_CUNG[p]), i
        du += d.dung
        thieu += not d.dung
    assert du > 0 and thieu > 0


def test_b6_yeu_to_moi_khong_xet_duoc_va_khong_co():
    nc = _nc(0, thang=False)  # vượng suy cần trụ tháng
    assert danh_gia(nc, ("vuong", "can_dia_tai:值符"), {}).dung is None
    assert danh_gia(nc, ("cung_vuong", "cung_tai:mon:生"), {}).dung is None
    with pytest.raises(ChuaCoNguon):  # hướng chưa nhập
        _nc(0).vi_tri("can_dia_tai:huong")
    with pytest.raises(ValueError):  # yếu tố nhiều cung không làm cung 'X_tai:' được
        _nc(0).vi_tri("sao_tai:can:戊@thiên,ám,địa")  # sửa L-2: 'can:戊' không '@' nay một cung (QU-01 thiên)
    assert len(_nc(0).vi_tri("sao_tai:can:戊")) == 1
    i_am = next(i for i in range(len(TAT_CA_BAN)) if TAT_CA_BAN[i][0] == "阴")
    nc = _nc(i_am)  # âm độn không có 勾陈 → 'sao_tai:than:勾' rỗng → điều kiện thiếu, không lỗi
    assert nc.vi_tri("sao_tai:than:勾") == () and nc.vi_tri("cung_tai:than:勾") == ()
    d = danh_gia(nc, ("hanh_sinh", "sao_tai:than:勾", "cung_tai:mon:生"), {})
    assert d.dung is False and "không có trên bàn" in d.bang_chung


# ---- 占放债: 天乙 riêng của mục, chú ③ 干仪 ----
def test_fz_thien_at_la_sao_duoi_truc_phu_khong_theo_v29():
    """「值符下临之星为天乙」 (anh Dũng 06/11/2026): 天乙 của 占放债 = sao gốc ở cung Trực Phù, cố định theo câu sách;
    V29 đặt gì cũng vậy. Duyệt nhiều bàn: có bàn mà V29 (a) (cung Trực Sử) cho cung khác — tức là test phân biệt được."""
    khac_a = 0
    for i in range(0, len(TAT_CA_BAN), 13):
        for v29 in "abcd":
            b = lap_ban(*TAT_CA_BAN[i], ThamSo(V29=v29))
            kq = luan_doan(b, "DT-FZ", *tru_cua(i)[:3])
            h = b.cung_can_gio
            assert [(v.cung, v.doi_tuong) for v in kq.vai["天乙"]] == [(h, f"sao:{b[h].sao_goc}")], (i, v29)
            assert [(v.cung, v.doi_tuong) for v in kq.vai["放债"]] == [(h, f"sao:{b.cuc.truc_phu}")]
        khac_a += b.cuc.cung_truc_su != h
    assert khac_a > 0
    assert MUC["DT-FZ"].chu_v29 == "" and MUC["DT-FZ"].vai["天乙"] == "sao_dia_tai:值符"


@pytest.mark.slow
def test_fz_01_vuong_theo_can_dia_sinh_theo_sao():
    """DT-FZ-01 (chú ③ 「此皆言地盘之星所带干仪也」, tôi tự chọn): 旺相 của địa can ở cung Trực Phù; 生 so hành sao gốc
    với sao Trực Phù. Duyệt đủ 1.080 bàn so với tính tay; có bàn mà lấy vượng suy của sao thì ra khác (phân biệt được)."""
    phan_biet = 0
    for i in range(len(TAT_CA_BAN)):
        nam, thang, ngay, _ = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        h = b.cung_can_gio
        sinh = SINH[HANH_SAO[b[h].sao_goc]] == HANH_SAO[b.cuc.truc_phu]
        vg_can = vuong_suy(f"can:{b[h].dia_can}", thang[-1])[0] in VUONG
        vg_sao = vuong_suy(f"sao:{b[h].sao_goc}", thang[-1])[0] in VUONG
        kq = luan_doan(b, "DT-FZ", nam, thang, ngay)
        assert ("DT-FZ-01" in kq.ma_ap()) == (vg_can and sinh), i
        phan_biet += sinh and vg_can != vg_sao
    assert phan_biet > 0


# ---- 占求财谋望: 体用 ----
@pytest.mark.slow
def test_qm_the_dung_tach_theo_phan_cua_dung():
    """体 = cung 生门; 用 = 生门 hoặc sao thiên bàn cùng cung. DT-QM-03 tách theo từng phần của 用 để 「用旺」 và 「体克用」
    cùng một yếu tố. Duyệt đủ 1.080 bàn; có bàn mà ghép lẫn (旺 của phần này, 克 của phần kia) cho kết quả khác."""
    lan = 0
    for i in range(len(TAT_CA_BAN)):
        nam, thang, ngay, _ = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        p = next(q for q in range(1, 10) if b[q].mon == "生")
        s = b[p].thien_sao
        hc = HANH_CUNG[p]
        suy_the = vuong_suy(f"cung:{p}", thang[-1])[0] in {"休", "囚", "废"}
        vg = {"门": vuong_suy("mon:生", thang[-1])[0] in VUONG, "星": vuong_suy(f"sao:{s}", thang[-1])[0] in VUONG}
        kh = {"门": KHAC[hc] == HANH_MON["生"], "星": KHAC[hc] == HANH_SAO[s]}
        kq = luan_doan(b, "DT-QM", nam, thang, ngay)
        for k in "门星":
            assert (f"DT-QM-03-{k}" in kq.ma_ap()) == (vg[k] and suy_the and kh[k]), (i, k)
        sinh_dung = SINH[HANH_MON["生"]] == hc or SINH[HANH_SAO[s]] == hc
        # sửa L-2b 08/11/2026: DT-QM-08 (凶格 ở cung 生门, câu tổng kết 「大抵…」) thắng DT-QM-01 (L5-QU-15)
        loai = {cl.ma for cl, ds in kq.khong_ap if any(d.quy_tac == "L5-QU-15" for d in ds)}
        assert ("DT-QM-01" in kq.ma_ap() | loai) == sinh_dung
        assert ("DT-QM-01" in loai) == (sinh_dung and "DT-QM-08" in kq.ma_ap())
        tach = any(vg[k] and kh[k] for k in "门星")
        lan += suy_the and (any(vg.values()) and any(kh.values())) != tach
    assert lan > 0


# ---- 占求财: 得门 / 得奇 ở cung 甲子戊 ----
@pytest.mark.slow
def test_qc_dac_mon_dac_ky_o_cung_giap_ty_mau():
    gap = {"门": 0, "奇": 0}
    for i in range(0, len(TAT_CA_BAN), 2):
        nam, thang, ngay, _ = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        p = next(q for q in range(1, 10) if b[q].thien_can == "戊")
        o = b[p]
        mon = o.mon in "开休生"
        ky = bool({o.thien_can, o.am_can, o.dia_can} & set("乙丙丁"))
        kq = luan_doan(b, "DT-QC", nam, thang, ngay)
        # SD-1: DT-QC-07 (必不得财) thắng DT-QC-03 khi cùng áp (uu_tien, L5-QU-15)
        assert ("DT-QC-03" in kq.ma_ap()) == (mon != ky and "DT-QC-07" not in kq.ma_ap()), i
        gap["门"] += mon and not ky
        gap["奇"] += ky and not mon
        assert [v.cung for v in kq.vai["财神"]] == [p]
    assert all(gap.values()), gap  # mỗi vế một mình cũng đủ


# ---- ton_tai: cùng một cung của 时干 / 日干 ----
@pytest.mark.slow
@pytest.mark.parametrize("muc,ma,vai,doi", [("DT-HH", "DT-HH-01", "伙", "我"), ("DT-TQ", "DT-TQ-03", "货物", None)])
def test_ton_tai_cung_mot_cung(muc, ma, vai, doi):
    """「时干乘奇门吉格来生日干」, 「时干之落宫，生甲子戊与生门之落宫」: một cung của 时干 thỏa mọi điều kiện cùng lúc.
    Duyệt nhiều bàn so với tính tay. Sửa L-2 (QU-01 thiên bàn, anh Dũng duyệt PA1 08/11/2026): 时干 không nói lớp → một
    cung, nên không còn bàn "mỗi điều kiện do một cung khác thỏa" (trước sửa: có, lech > 0); cách 'tồn tại một cung' vẫn giữ."""
    lech = co = 0
    for i in range(0, len(TAT_CA_BAN), 2):
        nam, thang, ngay, sinh = tru_cua(i)
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, muc, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh))
        cung = sorted({v.cung for v in kq.vai[vai]})
        if muc == "DT-HH":
            l3 = trang_thai(b, ngay, thang)
            l4 = cach_cuc(b, l3, nam, thang, ngay)
            toi = {v.cung for v in kq.vai[doi]}

            def kmcc(p):
                o = b[p]
                return bool({o.thien_can, o.am_can, o.dia_can} & set("乙丙丁")) and o.mon in "开休生" and \
                    bool(cach_cat_tinh(l4[p])[0])
            dk = [kmcc, lambda p: any(SINH[HANH_CUNG[p]] == HANH_CUNG[q] for q in toi)]
        else:
            ban_dau = {k: {v.cung for v in kq.vai[k]} for k in ("资本", "利息")}
            dk = [lambda p, k=k: any(SINH[HANH_CUNG[p]] == HANH_CUNG[q] for q in ban_dau[k]) for k in ("资本", "利息")]
        dung = any(all(f(p) for f in dk) for p in cung)
        assert (ma in kq.ma_ap()) == dung, i
        co += dung
        lech += not dung and all(any(f(p) for p in cung) for f in dk)
        assert len(cung) == 1, i
    assert co > 0 and lech == 0


# ---- 占讨债: 勾陈 ở âm độn ----
def test_tz_am_don_khong_co_cau_tran():
    for i in [i for i in range(len(TAT_CA_BAN)) if TAT_CA_BAN[i][0] == "阴"][::17]:
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), "DT-TZ", *tru_cua(i)[:3])
        assert kq.vai["讨"] == ()
        thieu = {c.ma: ds for c, ds in kq.khong_ap}
        for ma in ("DT-TZ-01", "DT-TZ-02", "DT-TZ-03", "DT-TZ-04"):
            assert ma in thieu and any("không có trên bàn" in d.bang_chung for d in thieu[ma])
    b = lap_ban("阳", 1, "甲子")
    assert len(luan_doan(b, "DT-TZ", "甲辰", "丙寅", "乙未").vai["讨"]) == 1


# ---- 占借贷: hướng, chú gần V29, 又法 「hoặc」 ----
def test_je_huong_va_v29_va_hoac():
    b = lap_ban("阳", 3, "丙寅")
    kq = luan_doan(b, "DT-JE", "甲辰", "丙寅", "乙未")
    assert any("hướng" in c for c in kq.canh_bao)
    assert {c.ma for c, _ in kq.chua_xet} >= {"DT-JE-01", "DT-JE-02", "DT-JE-03", "DT-JE-04", "DT-JE-05"}
    assert kq.v29 == "a" and kq.vai["往借"][0].cung == b.cuc.cung_truc_su
    assert luan_doan(b, "DT-JE", "甲辰", "丙寅", "乙未", huong=4).vai["借家"][0].doi_tuong == f"sao:{b[4].sao_goc}"
    gap = {"sinh": 0, "khac": 0}
    for i in range(0, len(TAT_CA_BAN), 3):
        b = lap_ban(*TAT_CA_BAN[i])
        kq = luan_doan(b, "DT-JE", *tru_cua(i)[:3])
        hz, hs = HANH_CUNG[b.cung_can_gio], HANH_CUNG[b.cuc.cung_truc_su]
        s, k = SINH[hz] == hs, KHAC[hs] == hz
        assert ("DT-JE-06" in kq.ma_ap()) == (s or k) and not (s and k)
        gap["sinh"] += s
        gap["khac"] += k
    assert all(gap.values())


# ---- 占买货: 「乘墓」 = 时干入墓 (L3-NM-02) ----
def test_mh_04_thoi_can_mo():
    gap = 0
    for i in range(len(TAT_CA_BAN)):
        k = TAT_CA_BAN[i]
        if k[2] not in ("戊戌", "壬辰", "丙戌", "癸未", "丁丑"):
            continue
        kq = luan_doan(lap_ban(*k), "DT-MH", *tru_cua(i)[:3])
        assert "DT-MH-04" in kq.ma_ap(), k
        gap += 1
    assert gap > 0


def test_kd_01_ky_mon_cat_cach():
    """「带奇门奇格」 (ảnh) đọc 奇门吉格 theo BTDT §1071 (anh Dũng duyệt 06/11/2026): điều kiện 1 của DT-KD-01."""
    assert MUC["DT-KD"].cau[0].dk[1] == ("ky_mon_cat_cach", "开") and "BTDT §1071" in MUC["DT-KD"].cau[0].ghi_chu


def test_tq_07_khac_theo_btdt():
    """DT-TQ-07 (anh Dũng duyệt 06/11/2026): chữ thiếu điền 克 theo BTDT §1069 — cung 时干 khắc cung 日干 → 售之必速;
    đối xứng với DT-TQ-06 (日干 khắc 时干 → 售之必迟). Duyệt nhiều bàn: hai câu theo hai chiều khắc, đều gặp."""
    gap = {"06": 0, "07": 0}
    for i in range(0, len(TAT_CA_BAN), 3):
        nam, thang, ngay, sinh = tru_cua(i)
        kq = luan_doan(lap_ban(*TAT_CA_BAN[i]), "DT-TQ", nam, thang, ngay, NguoiHoi(ngay_sinh=sinh))
        ch = {v.cung for v in kq.vai["货主"]}
        hw = {v.cung for v in kq.vai["货物"]}
        k07 = any(KHAC[HANH_CUNG[a]] == HANH_CUNG[b] for a in hw for b in ch)
        k06 = any(KHAC[HANH_CUNG[a]] == HANH_CUNG[b] for a in ch for b in hw)
        assert ("DT-TQ-07" in kq.ma_ap()) == k07 and ("DT-TQ-06" in kq.ma_ap()) == k06, i
        gap["06"] += k06 and not k07
        gap["07"] += k07 and not k06
    assert all(gap.values()), gap
    assert "BTDT §1069" in MUC["DT-TQ"].cau[6].ghi_chu and QT5["DT-TQ-07"]["trang_thai"].startswith("Có vị trí")

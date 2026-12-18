# -*- coding: utf-8 -*-
"""L5 định vị yếu tố, quan hệ — tiêu chí T2 (V29, V30), T4 (vị trí, sinh khắc, nội/ngoại của tác giả) của
KE_HOACH_L5_PHI_BAN.md. Đáp án: du-lieu-kiem-thu/CQ_L5_dap_an.csv (cong_cu/so_hoa_l5_cq.py)."""
import re

import pytest
from l5_chung import DA, TAT_CA_BAN, VD, ban_vd, dong, nc_vd

from kmdg.bien_the import ThamSo
from kmdg.co_so import HANH_CAN, HANH_CUNG, KHAC, SINH
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l5_dung_than import luan_doan
from kmdg.l5_quan_he import danh_gia, noi_ngoai, quan_he_hanh
from kmdg.l5_yeu_to import NguCanh, NguoiHoi, can_nguoi, vi_tri_can
from kmdg.loi import ChuaCoNguon

VT = [r for r in DA if r["loai"].startswith("vt_")]


def ten(r):
    return f"vd{r['vi_du']}-{r['loai']}-{r['doi_tuong']}-tr{r['trang_pdf']}-{r['lop']}"


# ---- T4: vị trí và sinh khắc tác giả nêu ----
@pytest.mark.parametrize("r", VT, ids=ten)
def test_t4_vi_tri_tac_gia(r):
    stt, dt, da = r["vi_du"], r["doi_tuong"], r["dap_an"]
    nguoi = NguoiHoi(ngay_sinh="庚午") if stt == "15" else None
    nc = nc_vd(stt, nguoi)
    b = nc.ban
    if r["loai"] == "vt_vi_tri":
        assert int(da) in {v.cung for v in nc.vi_tri(dt)}, (dt, nc.vi_tri(dt))
    elif r["loai"] == "vt_can":
        p, lop = dt.split("@")
        o = b[int(p)]
        gt = {"thiên": o.thien_can, "ám": o.am_can, "địa": o.dia_can}
        assert da in {gt[l] for l in lop.split(",")}, (dt, gt)
    elif r["loai"] == "vt_than":
        p, lop = dt.split("@")
        o = b[int(p)]
        assert (o.thien_than if lop == "thiên" else o.dia_than) == da
    elif r["loai"] == "vt_quan_he":
        if "<" in dt:  # 3<địa壬: địa can sinh cung
            p = int(dt.split("<")[0])
            assert quan_he_hanh(HANH_CAN[b[p].dia_can], HANH_CUNG[p]) == "生"
        else:
            a, c = map(int, dt.split(">"))
            assert quan_he_hanh(HANH_CUNG[a], HANH_CUNG[c]) == da
    elif r["loai"] == "vt_buc":
        assert any(t.ten == "迫" for t in nc.l3[int(dt)])
    elif r["loai"] == "vt_cung_khac":
        assert danh_gia(nc, ("cung_khac", dt), {}).dung is True
    else:
        pytest.fail(r["loai"])


def test_t4_du_19_cau_va_hon_23_diem():
    cau = {(r["vi_du"], r["khoa_ocr"]) for r in VT if r["lop"] == "tac-gia"}
    assert len({r["vi_du"] for r in VT}) >= 19 and len(VT) >= 23 and len(cau) >= 19


@pytest.mark.parametrize("r", [r for r in dong("noi_ngoai", "tac-gia")], ids=ten)
def test_t4_noi_ngoai_tac_gia(r):
    don = VD[r["vi_du"]]["don"]
    assert (noi_ngoai(int(r["doi_tuong"].split()[1]), don) or "") == r["dap_an"]


@pytest.mark.parametrize("r", dong("noi_ngoai", "quy-tac"), ids=ten)
def test_noi_ngoai_bang_sach(r):
    don, _, p = r["doi_tuong"].split()
    assert (noi_ngoai(int(p), don) or "") == r["dap_an"]


# ---- tính chất ----
def test_tinh_chat_thoi_chi_cung_la_truc_su():
    for d, c, g in TAT_CA_BAN:
        b = lap_ban(d, c, g)
        nc = NguCanh(b, l3=None)
        assert nc.vi_tri("时支")[0].cung == b.cuc.cung_truc_su == nc.vi_tri("值使")[0].cung


def test_tinh_chat_trung5_khong_noi_ngoai():
    assert noi_ngoai(5, "阳") is None and noi_ngoai(5, "阴") is None
    for d in "阳阴":
        assert {noi_ngoai(p, d) for p in range(1, 10) if p != 5} == {"内", "外"}


def test_tinh_chat_quan_he_doi_xung():
    hanh = "木火土金水"
    for a in hanh:
        for b in hanh:
            r, s = quan_he_hanh(a, b), quan_he_hanh(b, a)
            assert (r, s) in {("生", "被生"), ("被生", "生"), ("克", "被克"), ("被克", "克"), ("比", "比")}
            assert (r == "生") == (SINH[a] == b) and (r == "克") == (KHAC[a] == b)


# ---- T2: V29, V30 đổi kết quả ----
def test_V29_bon_gia_tri():
    b = ban_vd(16)
    nc = {v: NguCanh(b, ngay=VD["16"]["ngay"], v29=v) for v in "abcd"}
    assert nc["a"].vi_tri("天乙")[0].cung == b.cuc.cung_truc_su
    can_gio = b.cuc.gio[0]
    assert {x.cung for x in nc["b"].vi_tri("天乙")} == {p for p in range(1, 10) if b[p].thien_can == can_gio}
    assert nc["c"].vi_tri("天乙")[0].doi_tuong == f"sao:{b[b.cung_can_gio].sao_goc}"
    assert nc["d"].vi_tri("天乙")[0].doi_tuong == f"sao:{b.cuc.truc_phu}"


def test_V29_chu_gan_va_tham_so():
    v = VD["17"]
    b = ban_vd(17)
    # 占乡会试 có chú gần (a); V29 mặc định → theo chú
    assert luan_doan(b, "DT-XH", v["nam"], v["thang"], v["ngay"]).v29 == "a"
    # người dùng đặt V29 khác mặc định → theo tham số ở mọi mục
    b2 = lap_ban(v["don"], int(v["cuc"]), v["gio"], ThamSo(V29="b"))
    kq = luan_doan(b2, "DT-XH", v["nam"], v["thang"], v["ngay"])
    assert kq.v29 == "b"
    assert {x.cung for x in kq.vai["房师"]} != {x.cung for x in luan_doan(b, "DT-XH", v["nam"], v["thang"], v["ngay"])
                                                 .vai["房师"]}


def test_V30_a_b_khong_thay_the():
    """V30 theo chữ sách (anh Dũng chốt 11/12/2026): (a) chưa nhập can sinh → báo thiếu đầu vào (THIEU_SINH), không thay bằng can ngày lập
    bàn (trước 11/12 thay lặng lẽ — CQ38-15 ra ngược kết cục thật). Ca cố ý sai: nếu còn thay thì nc3 trả 辛 thay vì báo."""
    from kmdg.l5_yeu_to import THIEU_SINH
    v = VD["16"]
    nc = NguCanh(ban_vd(16), ngay=v["ngay"], nguoi=NguoiHoi(ngay_sinh="甲子"))
    assert can_nguoi(nc)[0] == "戊"  # 甲 đổi theo V13 (a): tuần Giáp Tý → 戊
    nc2 = NguCanh(ban_vd(16), ngay=v["ngay"], nguoi=NguoiHoi(ngay_sinh="丙寅"))
    assert can_nguoi(nc2)[0] == "丙"
    nc3 = NguCanh(ban_vd(16), ngay=v["ngay"])
    with pytest.raises(ChuaCoNguon, match=re.escape(THIEU_SINH)):
        can_nguoi(nc3)
    with pytest.raises(ChuaCoNguon, match=re.escape(THIEU_SINH)):   # có năm sinh mà câu cần ngày sinh: vẫn thiếu
        can_nguoi(NguCanh(ban_vd(16), ngay=v["ngay"], nguoi=NguoiHoi(nam_sinh="丙寅")))
    assert can_nguoi(NguCanh(ban_vd(16), ngay=v["ngay"], nguoi=NguoiHoi(nam_sinh="丙寅")), "年命")[0] == "丙"
    b = lap_ban(v["don"], int(v["cuc"]), v["gio"], ThamSo(V30="b"))
    nc4 = NguCanh(b, ngay=v["ngay"], nguoi=NguoiHoi(ngay_sinh="丙寅"))
    assert can_nguoi(nc4)[0] == "辛" and not nc4.canh_bao
    with pytest.raises(ChuaCoNguon):
        can_nguoi(NguCanh(b))


def test_thieu_tru_bao_chua_co_nguon():
    with pytest.raises(ChuaCoNguon):
        NguCanh(ban_vd(2)).vi_tri("tru:年")


def test_vi_tri_can_ba_lop_va_gioi_han_lop():
    """QU-01 sau sửa L-2 (anh Dũng duyệt PA1 08/11/2026): không nói lớp → chỉ thiên; '@lớp' vẫn chọn được từng lớp."""
    b = ban_vd(25)
    nc = NguCanh(b)
    tat = nc.vi_tri("can:丙@thiên,ám,địa")
    assert {x.lop for x in tat} == {"thiên", "ám", "địa"}
    assert {x.lop for x in nc.vi_tri("can:丙@ám")} == {"ám"}
    assert (1, "ám") in {(x.cung, x.lop) for x in tat}  # vd 25: 值符飞来暗伏，加临地庚 (cung 1)
    mac_dinh = nc.vi_tri("can:丙")
    assert [(x.cung, x.lop) for x in mac_dinh] == [(x.cung, x.lop) for x in tat if x.lop == "thiên"]
    assert [(x.cung, x.lop) for x in mac_dinh] == [(p, "thiên") for p in range(1, 10) if b[p].thien_can == "丙"]


@pytest.mark.parametrize("stt", [2, 10, 15, 16, 25])
def test_qu01_khong_noi_lop_lay_thien(stt):
    """QU-01 (sửa L-2): can:X, tru:…, nguoi:… không có '@' chỉ lấy lớp thiên, kể cả khi lồng trong 'X_tai:'; có '@' thì
    giữ lớp ghi; 「tam kỳ ở cung」 (ky_tai) vẫn xét cả ba lớp."""
    b = ban_vd(stt)
    nc = NguCanh(b, "甲子", "丙寅", "辛亥", NguoiHoi(ngay_sinh="庚午"))
    for yt in ("can:乙", "can:丁", "can:庚", "tru:日", "tru:时", "tru:年", "nguoi:日干"):
        vt = nc.vi_tri(yt)
        assert vt and {x.lop for x in vt} == {"thiên"}, (yt, vt)
        assert {x.lop for x in nc.vi_tri(yt + "@địa")} == {"địa"}, yt
    for p in range(1, 10):
        ky = {(x.cung, x.lop) for x in nc.vi_tri(f"ky_tai:{p}")}
        assert ky == {(x.cung, x.lop) for c in "乙丙丁" for x in vi_tri_can(b, c, None, b.tham_so) if x.cung == p}
    # yếu tố lồng: 'sao_tai:can:乙' = sao thiên bàn ở cung thiên 乙 (một cung → không lỗi nhiều cung)
    p = next(p for p in range(1, 10) if b[p].thien_can == "乙")
    assert [(x.cung, x.doi_tuong) for x in nc.vi_tri("sao_tai:can:乙")] == [(p, f"sao:{b[p].thien_sao}")]


def test_chu_tuoc_khong_co_o_am_don():
    b = lap_ban("阴", 3, "丙寅")
    assert NguCanh(b).vi_tri("than:朱") == ()
    l3 = trang_thai(b)
    nc = NguCanh(b, l3=l3)
    assert danh_gia(nc, ("than", "mon:景", "朱"), {}).dung is False


# ---- chiều sinh khắc của điều kiện (bổ sung sau thử làm hỏng 05/11/2026: đảo chiều không test nào bắt) ----
@pytest.mark.parametrize("stt, dk, dung", [
    (10, ("khac", "值使", "值符"), True),   # 「巽木克艮土，为奴宫克主宫」 tr.pdf 255
    (10, ("khac", "值符", "值使"), False),
    (18, ("sinh", "值符", "值使"), True),   # 「又得值符宫震木来生」 tr.pdf 263
    (18, ("sinh", "值使", "值符"), False),
    (2, ("khac", "值符", "值使"), True),    # 「受中宫土克」 tr.pdf 247
    (2, ("khac", "值使", "值符"), False),
    (25, ("khac", "值符", "值使"), True),   # 「宫受我克」 tr.pdf 270
])
def test_chieu_sinh_khac_theo_tac_gia(stt, dk, dung):
    assert danh_gia(nc_vd(stt), dk, {}).dung is dung


def test_chieu_cung_khac_yeu_to():
    nc = nc_vd(15)  # 天芮 (Thổ) ở 巽 4 (Mộc): 病神受宫克
    assert danh_gia(nc, ("cung_khac", "sao:芮"), {}).dung is True
    assert danh_gia(nc, ("khac_cung", "sao:芮"), {}).dung is False

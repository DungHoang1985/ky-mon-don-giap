# -*- coding: utf-8 -*-
"""L5 dụng thần, luận đoán — tiêu chí T1 (đồng bộ bảng quy tắc), T3, T5, T8, T9, T10 của KE_HOACH_L5_PHI_BAN.md.

T3: mỗi câu của 13 mục có test "đủ điều kiện thì có câu" và "thiếu từng điều kiện thì không có (và chỉ ra điều kiện
thiếu)". Bàn lấy từ 1.080 bàn (lượt duyệt l5_chung.duyet_1080); kiểu nào không có trên 1.080 bàn thì kiểm bằng điều
kiện dựng tay (thay danh_gia bằng giá trị cho sẵn), như bài học L4 ("điều kiện có thể không bao giờ xảy ra").
"""
from datetime import datetime, timedelta, timezone

import pytest
from l5_chung import QT5, TAT_CA_BAN, VD, dong, duyet_1080, nc_vd

import kmdg.l5_dung_than as DT
from kmdg.l2_phi_ban import lap_ban
from kmdg.l5_dung_than import MUC, NGUON, luan_doan, ghep_voi_phai_khac, xet_cau
from tieu_de_quyen import NHOM_13
from kmdg.l5_quan_he import DieuKien
from kmdg.loi import ToHopCam
from kmdg.to_hop import CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian

CAU = [(m, c) for m in MUC.values() for c in m.cau]
CHT = {c.ma for m, c in CAU if any(d[0] == "chua_ho_tro" for d in c.dk)}
CAU_XET = [(m, c) for m, c in CAU if c.ma not in CHT]


def ten(mc):
    return mc[1].ma


def _gia(c, gia_tri):
    """Xét câu c với điều kiện dựng tay: điều kiện thứ i nhận gia_tri[i]."""
    it = iter(gia_tri)
    goc = DT.danh_gia
    DT.danh_gia = lambda nc, d, vai: DieuKien(str(d), next(it), "dựng tay", "test")
    try:
        return xet_cau(None, c, {})
    finally:
        DT.danh_gia = goc


# ---- T1: bảng quy tắc đồng bộ với mã ----
def test_t1_moi_cau_va_muc_co_dong_quy_tac():
    for m in MUC.values():
        assert m.ma in QT5 and QT5[m.ma]["khoa_tra"] == m.khoa
        for c in m.cau:
            r = QT5[c.ma]
            assert r["khoa_tra"] == c.khoa and r["vi_tri"] == f"tr.pdf {c.trang}" and r["sach"] == "CQ", c.ma
            assert c.loi in r["noi_dung"]


def test_t1_nhom_qu_ck_uk_gc_du():
    # QU: 14 + QU-15, QU-16 (L-2b, anh Dũng duyệt 08/11/2026) + QU-17…20 (L5c quyển 33, anh Dũng duyệt 09/11/2026)
    for nhom, so in (("L5-QU-", 20), ("L5-CK-", 10), ("L5-UK-", 9), ("L5-GC-", 9)):
        assert sum(m.startswith(nhom) for m in QT5) == so, nhom


def test_13_muc_du():
    """13 mục L5a = mọi mục dot 'L5a' trong MUC (mục L5b có test riêng theo quyển: test_l5b_*.py)."""
    assert len(NHOM_13) == 13 and {x for v in NHOM_13.values() for x in v} == {m.ma for m in MUC.values() if m.dot == "L5a"}


# ---- T3 ----
@pytest.mark.slow
@pytest.mark.parametrize("mc", CAU_XET, ids=ten)
def test_t3_du_dieu_kien_thi_co_cau(mc):
    m, c = mc
    mau, _ = duyet_1080()
    thay = [v for (loai, _), v in mau.get(c.ma, {}).items() if loai == "ap"]
    if thay:
        _, _, cl = thay[0]
        assert all(d.dung is True for d in cl.dieu_kien) and cl.loi == c.loi
    else:  # không có bàn nào đủ: dựng tay
        loai, cl, _ = _gia(c, [True] * len(c.dk))
        assert loai == "ap", c.ma  # không có bàn nào trong 1.080 bàn đủ điều kiện: kiểm bằng điều kiện dựng tay


@pytest.mark.slow
@pytest.mark.parametrize("mc", CAU_XET, ids=ten)
def test_t3_thieu_tung_dieu_kien_thi_khong_co(mc):
    m, c = mc
    mau, _ = duyet_1080()
    kieu = mau.get(c.ma, {})
    for i in range(len(c.dk)):
        muon = tuple(j != i for j in range(len(c.dk)))
        if ("khong_ap", muon) in kieu:
            _, _, cl = kieu[("khong_ap", muon)]
        else:
            _, cl, _ = _gia(c, muon)
        loai_thuc = "khong_ap" if any(d.dung is False for d in cl.dieu_kien) else "ap"
        assert loai_thuc == "khong_ap"
        assert [d.dung for d in cl.dieu_kien].index(False) == i
        # xét lại qua xet_cau để chắc câu bị loại vì đúng điều kiện i
        loai, _, thieu = _gia(c, muon)
        assert loai == "khong_ap" and len(thieu) == 1


@pytest.mark.slow
def test_t3_ty_le_kiem_tren_ban_that():
    """Báo cáo: bao nhiêu câu có bàn thật 'đủ' và bao nhiêu kiểu 'thiếu đúng 1 điều kiện' có bàn thật."""
    mau, tong = duyet_1080()
    xet = [(m, c) for m, c in CAU_XET if m.dot == "L5a"]  # L5b: tỉ lệ theo quyển ở test_l5b_*.py
    co_du = [c.ma for _, c in xet if any(l == "ap" for l, _ in mau.get(c.ma, {}))]
    thieu1 = sum(("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau.get(c.ma, {})
                 for _, c in xet for i in range(len(c.dk)))
    tong_thieu1 = sum(len(c.dk) for _, c in xet)
    # 3 câu không thể đủ điều kiện trên Phi Bàn: địa bàn không có can 甲 (Giáp ẩn dưới nghi); Phi Bàn V17 (a) không có
    # phản ngâm cả bàn (L4-HC-24: 0/1.080) → kiểm bằng điều kiện dựng tay
    assert set(c.ma for _, c in xet) - set(co_du) == {"DT-CR-03-甲", "DT-SW-02", "DT-TJ-06"}
    # +1 câu DT-BJ-12 (chú 臞仙 tr.pdf 60, anh Dũng duyệt thêm vào mục L5a 占病吉凶 ở L5b quyển 9, 06/11/2026)
    # A2 nl-buoc34-loi (anh Dũng chốt A 18/12/2026; 月建 = chi tháng, Thủy Còi quyết 18/12/2026): +DT-WV-04, DT-ZR-02 (hết
    # ChuaHoTro), DT-ZR-05 mới; trước: (126, 129), (166, 171). Đo độc lập: bao-cao/pr-may/nl-buoc34-loi-do-ky-vong/
    assert (len(co_du), len(xet)) == (129, 132) and (thieu1, tong_thieu1) == (174, 179)  # SD-1: +BE-03, BJ-09, YS-07
    assert tong["ap"] > 0 and tong["khong_ap"] > 0


# ---- T5: vai dụng thần tác giả dùng ----
# Lệch đã biết sau sửa L-2 (QU-01 thiên bàn, anh Dũng duyệt PA1 08/11/2026; duyệt ghi lệch 08/11/2026): vd 16 CQ tr.pdf 261
# 「辛日干为士子，丁奇为文章，同聚坎一宫」 — tác giả lấy thiên 辛 nhưng địa 丁 ở cung 1; mã lấy thiên 丁 (cung 7).
# Không lớp nào khớp mọi ví dụ (vd 15 tr.pdf 260 lấy thiên 庚). strict: tự khớp lại thì test báo để gỡ dấu.
LECH_QU01 = {("16", "DT-KC:文章"): "vd 16: tác giả lấy địa 丁 (cung 1), QU-01 lấy thiên 丁 (cung 7)"}


def _vai_param(r):
    ly_do = LECH_QU01.get((r["vi_du"], r["doi_tuong"]))
    return pytest.param(r, marks=pytest.mark.xfail(strict=True, reason=ly_do)) if ly_do else r


def test_t5_lech_qu01_dung_cho():
    """Lệch đã khai phải có trong đáp án, và mã cho đúng cung thiên 丁 (7) — không lệch vì lý do khác."""
    rs = {(r["vi_du"], r["doi_tuong"]): r for r in dong("vai")}
    assert set(LECH_QU01) <= set(rs)
    v = VD["16"]
    kq = luan_doan(nc_vd("16").ban, "DT-KC", v["nam"], v["thang"], v["ngay"])
    assert [(x.cung, x.lop) for x in kq.vai["文章"] if x.doi_tuong == "can:丁"] == [(7, "thiên")]
    assert nc_vd("16").ban[1].dia_can == "丁" and int(rs[("16", "DT-KC:文章")]["dap_an"]) == 1


@pytest.mark.parametrize("r", [_vai_param(r) for r in dong("vai")],
                         ids=lambda r: f"vd{r['vi_du']}-{r['doi_tuong']}")
def test_t5_vai_tac_gia(r):
    muc, vai = r["doi_tuong"].split(":")
    v = VD[r["vi_du"]]
    sv = {r["tang"]} if r["tang"] else set()
    kq = luan_doan(nc_vd(r["vi_du"]).ban, muc, v["nam"], v["thang"], v["ngay"], su_viec=sv)
    assert int(r["dap_an"]) in {x.cung for x in kq.vai[vai]}, kq.vai[vai]


def test_t5_vd7_vo_quan_doi_vai():
    v = VD["7"]
    b = nc_vd(7).ban
    assert {x.doi_tuong for x in luan_doan(b, "DT-WV", v["nam"], v["thang"], v["ngay"]).vai["门"]} == {"mon:开"}
    assert {x.doi_tuong for x in luan_doan(b, "DT-WV", v["nam"], v["thang"], v["ngay"], su_viec={"武官"}).vai["门"]} \
        == {"mon:杜"}


def test_t5_vd15_benh_than_bi_khac():
    v = VD["15"]
    kq = luan_doan(nc_vd(15).ban, "DT-BJ", v["nam"], v["thang"], v["ngay"])
    assert "DT-BJ-05" in kq.ma_ap()


@pytest.mark.parametrize("r", dong("zei"), ids=lambda r: f"vd{r['vi_du']}-{r['dap_an']}")
def test_t5_zei_lai_khu_vd2_vd25(r):
    v = VD[r["vi_du"]]
    kq = luan_doan(nc_vd(r["vi_du"]).ban, "DT-ZL", v["nam"], v["thang"], v["ngay"])
    assert (r["dap_an"] in kq.ma_ap()) == (r["doi_tuong"] == "ap")


# ---- T8: mọi câu luận kèm mã, nguồn, bằng chứng; không có điểm tổng ----
@pytest.mark.slow
def test_t8_duyet_1080_ban_13_muc():
    mau, tong = duyet_1080()
    n = 0
    for ds in mau.values():
        for (loai, _), (_, _, cl) in ds.items():
            n += 1
            assert cl.ma in NGUON and cl.nguon.startswith("CQ tr.pdf")
            for d in cl.dieu_kien:
                assert d.bang_chung and d.quy_tac, (cl.ma, d)
    assert n > 0 and sum(tong.values()) == len(TAT_CA_BAN) * 2 * sum(
        len(m.cau) * (1 + len(m.vai_theo_viec)) for m in MUC.values())


def test_t8_luan_doan_khong_co_diem_tong():
    v = VD["2"]
    kq = luan_doan(nc_vd(2).ban, "DT-SB", v["nam"], v["thang"], v["ngay"], vai_ta="主")
    ten_truong = set(vars(kq))
    assert not ten_truong & {"diem", "tong", "ket_luan", "score"}
    for c in kq.ap:
        assert c.nguon and c.dieu_kien and all(d.bang_chung for d in c.dieu_kien)
    for c, thieu in kq.khong_ap:
        assert thieu and all(d.dung is False for d in thieu)
    assert kq.ung_ky and all(m.nguon for m in kq.ung_ky)


# ---- T9: chỗ sách chưa đủ chữ ----
CHT_KY_VONG = {"DT-WV-06", "DT-WV-07", "DT-CR-04", "DT-CR-06", "DT-BE-05",
               "DT-BJ-10", "DT-KC-13", "DT-SW-04", "DT-SW-05"}   # SD-1 (10/12/2026) mở DT-BE-03, DT-BJ-09, DT-YS-07 (L5-SD-05);
# A2 (anh Dũng chốt A 18/12/2026; 月建 = nguyệt kiến = chi tháng, Thủy Còi quyết 18/12/2026 sau kiểm mù) mở DT-WV-04, DT-ZR-02


def test_t9_danh_sach_chua_ho_tro():
    assert {ma for ma in CHT if any(c.ma == ma for m in MUC.values() if m.dot == "L5a" for c in m.cau)} == CHT_KY_VONG
    for ma in CHT:
        assert QT5[ma]["trang_thai"].startswith("Chưa đủ chữ")


@pytest.mark.parametrize("ma", sorted(CHT_KY_VONG))
def test_t9_luon_vao_chua_xet(ma):
    m = next(m for m in MUC.values() if any(c.ma == ma for c in m.cau))
    v = VD["16"]
    kq = luan_doan(nc_vd(16).ban, m.ma, v["nam"], v["thang"], v["ngay"])
    ly_do = dict((c.ma, l) for c, l in kq.chua_xet)
    assert ma in ly_do and "ChuaHoTro" in ly_do[ma]


def test_t9_thieu_bang_thi_khong_xet_duoc():
    """Câu cần mộ của can ngoài tam kỳ (DT-BJ-11) → None (ChuaCoNguon), vào chua_xet, không vào ap/khong_ap."""
    v = VD["16"]  # 日干 辛 (V30 b): không phải tam kỳ
    kq = luan_doan(nc_vd(16).ban, "DT-BJ", v["nam"], v["thang"], v["ngay"])
    assert "DT-BJ-11" in {c.ma for c, _ in kq.chua_xet}


# ---- T10: chặn C6, C7 ----
def test_t10_c6():
    b = lap_ban("阳", 1, "甲子")
    for ch in (CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.MINH_PHAP),
               CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.PHI_BAN_CO,
                       bo_cach_cuc=HeLuanGiai.MINH_PHAP),
               CauHinh(CoChe.CHUYEN_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.DUONG_BAN)):
        with pytest.raises(ToHopCam) as e:
            luan_doan(b, "DT-SB", ngay="甲子", cau_hinh=ch)
        assert e.value.ma == "C6"


def test_t10_c6_ngay_ca_khi_truyen_san_l3_l4():
    """luan_doan tự chặn C6, không dựa vào cach_cuc (bổ sung sau thử làm hỏng 05/11/2026)."""
    v = VD["2"]
    nc = nc_vd(2)
    ch = CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.PHI_BAN_CO,
                 bo_cach_cuc=HeLuanGiai.MINH_PHAP)
    with pytest.raises(ToHopCam) as e:
        luan_doan(nc.ban, "DT-SB", v["nam"], v["thang"], v["ngay"], cau_hinh=ch, l3=nc.l3, l4=nc.l4)
    assert e.value.ma == "C6"


def test_v29_chu_gan_co_hieu_luc(monkeypatch):
    """Mục có chú gần: V29 mặc định → theo chú; người dùng đặt V29 khác mặc định → theo tham số
    (bổ sung sau thử làm hỏng 05/11/2026: chú của 占乡会试 trùng mặc định (a) nên không lộ)."""
    import dataclasses
    from kmdg.bien_the import ThamSo
    v = VD["17"]
    monkeypatch.setitem(MUC, "DT-XH", dataclasses.replace(MUC["DT-XH"], chu_v29="b"))
    b = nc_vd(17).ban
    assert luan_doan(b, "DT-XH", v["nam"], v["thang"], v["ngay"]).v29 == "b"
    b2 = lap_ban(v["don"], int(v["cuc"]), v["gio"], ThamSo(V29="c"))
    assert luan_doan(b2, "DT-XH", v["nam"], v["thang"], v["ngay"]).v29 == "c"
    assert luan_doan(b, "DT-KC", v["nam"], v["thang"], v["ngay"]).v29 == "a"


def test_t10_c7():
    v = VD["2"]
    kq = luan_doan(nc_vd(2).ban, "DT-ZL", v["nam"], v["thang"], v["ngay"])
    assert ghep_voi_phai_khac(kq, [(HeLuanGiai.PHI_BAN_CO, "khác")])
    with pytest.raises(ToHopCam) as e:
        ghep_voi_phai_khac(kq, [(HeLuanGiai.MINH_PHAP, "Minh Pháp")])
    assert e.value.ma == "C7"


# ---- khác ----
def test_luan_doan_tu_thoi_diem():
    from kmdg.l5_dung_than import luan_doan_tu_thoi_diem
    t = datetime(2016, 6, 1, 10, 30, tzinfo=timezone(timedelta(hours=8)))
    kq, ld = luan_doan_tu_thoi_diem(t, "DT-XS")
    assert ld.muc == "DT-XS" and ld.vai["景"][0].cung == next(p for p in range(1, 10) if kq.ban[p].mon == "景")


def test_giai_cuu_chi_ghi_chu_khong_xoa_cach():
    v = VD["12"]
    nc = nc_vd(12)
    kq = luan_doan(nc.ban, "DT-SB", v["nam"], v["thang"], v["ngay"], vai_ta="主")
    for g in kq.giai_cuu:
        assert g.nguon and any(c.ten == g.cach for c in nc.l4[g.cung])

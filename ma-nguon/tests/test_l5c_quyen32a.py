# -*- coding: utf-8 -*-
"""L5c lượt 1a — CQ quyển 32 (武侯玄机赋上篇) tr.pdf 184–189, 32 đoạn 值符, 腾蛇, 太阴, 六合 (xem ảnh 09/11/2026).
Tiêu chí B1–B6 của KE_HOACH_L5C_PHI_BAN.md mục 5.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mọi câu chạy chung trong test_l5_dung_than.py (tham số hóa theo
MUC). File này kiểm phần riêng của quyển 32: số đoạn, bảng quy tắc, tỉ lệ bàn thật, và tính tay trên 1.080 bàn: tướng 阳将
ở cung Trực Sử (V31 a, tính lại độc lập với l5_yeu_to) × môn Trực Sử → đúng một câu chính mỗi mục; câu phụ áp ⇔ thêm điều
kiện tính tay (奇 ba lớp, can kỳ thiên bàn, sao thiên bàn ở cung Trực Sử). Lượt quét chỉ giữ tóm tắt (bài học L-2b).
"""
from functools import lru_cache

import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, tru_cua

from kmdg.bien_the import ThamSo
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import DIEU_KIEN_PHU, HUNG_KY, MUC, NGUON, QUYEN_32, luan_doan, xet_cau
from kmdg.l5_vu_hau_32 import AM_DO, BAO_GIAM, CHU_DE, DOAN_32, NGAY_ANH_TUONG
from kmdg.l5_yeu_to import NguCanh, NguoiHoi

LUOT_1A = "符蛇阴合"
MON_8 = "休生伤杜景死惊开"
VONG = (1, 8, 3, 4, 9, 2, 7, 6)
Q32 = [MUC[m] for m in QUYEN_32]
CAU32 = [(m, c) for m in Q32 for c in m.cau if c.ma.split("-")[2][0] in LUOT_1A]  # lượt 1b: test_l5c_quyen32b.py
DOAN_1A = [d for d in DOAN_32 if d[0] in LUOT_1A]


def _tuong_tay(b):
    """Tướng 阳将 ở cung Trực Sử, tính lại độc lập: 值符 ở cung Trực Phù thiên bàn (5 gửi 2), dương thuận / âm ngược vòng 8 cung."""
    p, h = b.cuc.cung_truc_su, b.cung_can_gio
    h = 2 if h == 5 else h
    if p not in VONG:
        return None
    k = (VONG.index(p) - VONG.index(h)) * (1 if b.cuc.don == "阳" else -1)
    return "符蛇阴合白元地天"[k % 8]


def _l4(i, b):
    nam, thang, ngay, _ = tru_cua(i)
    l3 = trang_thai(b, ngay, thang)
    return l3, cach_cuc(b, l3, nam, thang, ngay)


def _phu_tay(b, hau_to, l4):
    o = b[b.cuc.cung_truc_su]
    ky = {o.thien_can, doi_giap(o.am_can, b.cuc.gio, b.tham_so), o.dia_can} & set("乙丙丁")
    if hau_to == "无奇":
        return not ky
    if hau_to == "奇":  # 有奇 mà gặp 凶格 do kỳ (HUNG_KY, ví dụ tr.pdf 194 「系丁加癸凶格」) thì không tính
        return bool(ky) and not any(c.loai == "hung" and c.quy_tac in HUNG_KY for c in l4[b.cuc.cung_truc_su])
    if hau_to in "乙丙丁":
        return o.thien_can == hau_to
    if hau_to == "无丙":
        return o.thien_can != "丙"
    if hau_to.startswith("无"):
        return o.thien_sao != hau_to[1]
    return o.thien_sao == hau_to


@lru_cache(maxsize=None)
def quet():
    """[(chỉ số bàn, tướng tính tay, môn Trực Sử, {mục: frozenset mã câu áp})] — chỉ giữ tóm tắt."""
    ra = []
    for i, k in enumerate(TAT_CA_BAN):
        b = lap_ban(*k)
        nam, thang, ngay, _ = tru_cua(i)
        l3, l4 = _l4(i, b)
        nc = NguCanh(b, nam, thang, ngay, None, None, l3, l4)
        ap = {m.ma: frozenset(c.ma for c in m.cau if xet_cau(nc, c, m.vai)[0] == "ap") for m in Q32}
        ra.append((i, _tuong_tay(b), b[b.cuc.cung_truc_su].mon, ap))
    return ra


# ---- B5: số đoạn, số mục ----
def test_b5_so_doan_luot_1a():
    """32 đoạn = 4 tướng × 8 môn, không trùng; mỗi đoạn đủ 5 chủ đề; 5 mục, mỗi mục 32 câu chính; tổng 198 câu."""
    cap = [(t, m) for t, m, _, _ in DOAN_1A]
    assert len(cap) == 32 == len(set(cap)) and set(cap) == {(t, m) for t in LUOT_1A for m in MON_8}
    assert all(set(cd) == set(CHU_DE) for _, _, cd, _ in DOAN_1A)
    assert sorted(QUYEN_32) == ["DT-BU", "DT-KJ", "DT-TT", "DT-XB", "DT-ZJ"]
    for m in Q32:
        chinh = [c for c in m.cau if c.ma.count("-") == 2 and c.ma.split("-")[2][0] in LUOT_1A]
        assert sorted(c.ma.split("-")[2] for c in chinh) == sorted(t + n for t in LUOT_1A for n in MON_8), m.ma
        assert m.ten == f"八将会门占{CHU_DE[m.ma[3:]]}" and m.trang == 184 and m.dot == "L5c-32"
    assert len(CAU32) == 198 == 160 + sum(len(p) for *_, p in DOAN_1A)
    assert all(184 <= c.trang <= 189 for _, c in CAU32)
    assert len({c.ma for _, c in CAU32}) == 198


def test_b5_cau_phu_hau_to_co_dieu_kien():
    """Câu phụ: mã <câu chính>-<hậu tố>, điều kiện = điều kiện câu chính + DIEU_KIEN_PHU[hậu tố]; lời là một phần lời câu chính."""
    chinh = {c.ma: c for _, c in CAU32 if c.ma.count("-") == 2}
    for _, c in CAU32:
        if c.ma.count("-") == 3:
            g, h = c.ma.rsplit("-", 1)
            assert c.dk == chinh[g].dk + DIEU_KIEN_PHU[h] and c.loi in chinh[g].loi, c.ma


# ---- B1: bảng quy tắc ----
def test_b1_moi_muc_cau_co_dong_ngay_anh():
    for m in Q32:
        r = QT5[m.ma]
        assert r["khoa_tra"] == m.khoa and "09/11/2026" in r["trang_thai"] and r["bien_the"] == "V31"
        assert r["chu_de"] == "L5 武侯玄机赋 và loại thần (quyển 32–35)" and "tr.pdf 194" in r["ghi_chu"]
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
            assert r["nhap_goc"] == f"trích tay {NGAY_ANH_TUONG[c.ma.split('-')[2][0]]}"
            assert r["trang_thai"] == "Có vị trí (khóa khớp máy); đã đối chiếu ảnh 09/11/2026", c.ma
            assert r["chu_de"] == "L5 武侯玄机赋 và loại thần (quyển 32–35)" and r["khoa_tra"] == c.khoa


def test_b1_ghi_chu_lop_hieu_dinh_va_chu_trung():
    """太阴会景门, 太阴会死门: lớp người hiệu đính (bổ từ 《御定奇门宝鉴》, chú ③ tr.pdf 187); chú 太阴会杜门 trùng chú 死门."""
    for _, c in CAU32:
        to = c.ma.split("-")[2][:2]
        assert (BAO_GIAM in c.ghi_chu) == (to in ("阴景", "阴死")), c.ma
        assert (AM_DO in c.ghi_chu) == (to == "阴杜"), c.ma
        assert (BAO_GIAM in QT5[c.ma]["ghi_chu"]) == (to in ("阴景", "阴死"))


def test_am_do_loi_theo_phu():
    """太阴会杜门 (anh Dũng duyệt 09/11/2026 chọn lại theo logic): lời 5 chủ đề lấy từ phú 杜门, không từ chú in (chú đó khớp phú 死门);
    lời 太阴会死门 vẫn là chú (bổ từ 宝鉴) và chứa ý của chú in dưới tên 杜."""
    phu = "太阴值杜门，丙丁都邑焚。行兵阻水前难渡，固守前津功必成。安心腹，帛与金，主防刺客来床下。客将无能当速侵，捕捉须迅急可擒。"
    for m in Q32:
        do = next(c for c in m.cau if c.ma == f"{m.ma}-阴杜")
        bo = str.maketrans("", "", "，。")
        assert do.loi.translate(bo) in phu.translate(bo), m.ma
    assert "城西南有伏兵" in MUC["DT-XB"].cau[[c.ma for c in MUC["DT-XB"].cau].index("DT-XB-阴死")].loi


# ---- B4: không câu chưa hỗ trợ / ChuaCoNguon ----
def test_khong_du_la_cau_chet_da_biet():
    """Câu không có bàn thật đủ điều kiện = câu 'không bao giờ áp' có tên và lý do trong cau_chet_da_biet (C6)."""
    from cau_chet_da_biet import CHET
    assert KHONG_DU <= set(CHET) and all(CHET[m] for m in KHONG_DU)


@pytest.mark.slow
def test_b4_khong_cau_chua_xet():
    assert not [c.ma for _, c in CAU32 if any(d[0] in ("chua_ho_tro", "chua_co_nguon") for d in c.dk)]
    mau, _ = duyet_1080()
    assert not [c.ma for _, c in CAU32 if any(l == "chua_xet" for l, _ in mau[c.ma])]


# ---- B2: tỉ lệ bàn thật / dựng tay ----
# Đo 09/11/2026 trên 1.080 bàn (V31 a). Câu chính: đủ 32 tổ hợp có bàn thật. Câu phụ không có bàn thật đủ điều kiện, hoặc kiểu
# "thiếu đúng điều kiện phụ" không có bàn thật: kiểm bằng điều kiện dựng tay ở test_l5_dung_than.py.
# 7 câu phụ không bao giờ đủ (lý do: tests/cau_chet_da_biet.py); 2 kiểu "thiếu đúng 1" không có bàn thật vì 值符 ở cung Trực
# Sử thì thiên can ở đó không bao giờ là 丙 (nên không có bàn 符 + 丙 mà thiếu 开, hay 符开 mà có 丙).
KHONG_DU = {"DT-BU-蛇死-丙", "DT-TT-合惊-丁", "DT-TT-合生-蓬", "DT-TT-符开-丙", "DT-TT-蛇杜-辅", "DT-TT-阴休-蓬", "DT-ZJ-符惊-英"}
THIEU_KHONG_CO = {("DT-TT-符开-丙", 1), ("DT-TT-符开-无丙", 2)}
TY_LE = (191, 198, 443, 445)  # 09/11/2026 sau khi thêm 「không có 凶格 do kỳ」 vào câu phụ 奇 (+11 kiểu thiếu, đều có bàn thật)  # (câu có bàn đủ, câu, kiểu thiếu đúng 1 có bàn thật, tổng kiểu)


def _ty_le():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in CAU32 if any(l == "ap" for l, _ in mau[c.ma])}
    thieu1 = {(c.ma, i) for _, c in CAU32 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau[c.ma]}
    return co_du, thieu1


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen32a():
    co_du, thieu1 = _ty_le()
    assert {c.ma for _, c in CAU32} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in CAU32 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(CAU32), len(thieu1), sum(len(c.dk) for _, c in CAU32)) == TY_LE


# ---- B3: duyệt 1.080 bàn ----
@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen32():
    mau, _ = duyet_1080()
    for _, c in CAU32:
        assert c.ma in mau and NGUON[c.ma] == f"CQ tr.pdf {c.trang} [in {c.trang - 15}]"
        for _, _, cl in mau[c.ma].values():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- tính tay trên 1.080 bàn ----
@pytest.mark.slow
def test_mot_to_hop_mot_cau_chinh_khop_tinh_tay():
    """Mỗi bàn: câu chính áp của mỗi mục = đúng tổ hợp (tướng tính tay, môn Trực Sử) nếu tướng thuộc 4 tướng lượt 1a, ngược lại
    không câu nào; câu phụ chỉ áp cùng câu chính của nó. Đếm: số bàn có tổ hợp và mọi tổ hợp đều gặp; có cả dương lẫn âm độn."""
    gap, co = set(), {"阳": 0, "阴": 0}
    for i, t, mon, ap in quet():
        ky_vong = f"{t}{mon}" if t and t in LUOT_1A and mon in MON_8 else None
        for ma, s in ap.items():
            s = {x for x in s if x.split("-")[2][0] in LUOT_1A}
            chinh = {x for x in s if x.count("-") == 2}
            assert chinh == ({f"{ma}-{ky_vong}"} if ky_vong else set()), (i, ma)
            assert all(x.rsplit("-", 1)[0] in chinh for x in s - chinh), (i, ma)
        if ky_vong:
            gap.add(ky_vong)
            co[TAT_CA_BAN[i][0]] += 1
    assert gap == {t + n for t in LUOT_1A for n in MON_8} and all(co.values())
    assert sum(co.values()) == SO_BAN_CO_TO_HOP


SO_BAN_CO_TO_HOP = 485  # bàn có tướng 值符 / 腾蛇 / 太阴 / 六合 ở cung Trực Sử và môn Trực Sử thuộc 8 môn (V31 a)


@pytest.mark.slow
def test_cau_phu_ap_khi_va_chi_khi_dieu_kien_tinh_tay():
    """Câu phụ áp ⇔ câu chính áp và điều kiện phụ tính tay ở cung Trực Sử đúng; mỗi câu phụ có bàn đủ và bàn thiếu (nếu có bàn
    thật) để chắc điều kiện phụ thật sự lọc."""
    phu = [c for _, c in CAU32 if c.ma.count("-") == 3]
    for i, t, mon, ap in quet():
        b = None
        for c in phu:
            g, h = c.ma.rsplit("-", 1)
            if g not in ap[g[:5]]:
                assert c.ma not in ap[g[:5]]
                continue
            if b is None:
                b = lap_ban(*TAT_CA_BAN[i])
                l4 = _l4(i, b)[1]
            assert (c.ma in ap[g[:5]]) == _phu_tay(b, h, l4), (i, c.ma)


def test_vi_du_tr194_tang_xa_hoi_thuong_mon():
    """Ví dụ tr.pdf 194: 阳二局 乙庚日 戊寅时 → 「腾蛇会伤门」: V31 (a) ra câu chính DT-*-蛇伤 ở cả 5 mục; V31 (b) (thần thiên bàn in
    trong sơ đồ: 太常) không câu chính nào áp."""
    nam, thang, ngay, sinh = tru_cua(0)
    for v31, ky_vong in (("a", "蛇伤"), ("b", None)):
        b = lap_ban("阳", 2, "戊寅", ThamSo(V31=v31))
        for m in Q32:
            kq = luan_doan(b, m.ma, nam, thang, "乙丑", NguoiHoi(ngay_sinh=sinh))
            chinh = {c.ma for c in kq.ap if c.ma.count("-") == 2}
            assert chinh == ({f"{m.ma}-{ky_vong}"} if ky_vong else set()), (v31, m.ma)


@pytest.mark.slow
@pytest.mark.parametrize("ma", QUYEN_32)
def test_luan_doan_khop_xet_cau(ma):
    """luan_doan (có L3, L4, ứng kỳ) cho cùng tập câu áp như lượt quét xet_cau (không có uu_tien / ket_hop ở quyển 32)."""
    m = MUC[ma]
    assert not m.uu_tien and not m.ket_hop and not m.cap_nguoc
    for i, _, _, ap in quet()[::37]:
        b = lap_ban(*TAT_CA_BAN[i])
        nam, thang, ngay, sinh = tru_cua(i)
        assert luan_doan(b, ma, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh)).ma_ap() == ap[ma], i

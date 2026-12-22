# -*- coding: utf-8 -*-
"""L5c lượt 1b — CQ quyển 32 (武侯玄机赋上篇) tr.pdf 189–194, 32 đoạn 白虎, 玄武, 九地, 九天 (xem ảnh 09/11/2026), và đoạn
「八将会门」 cuối quyển (căn cứ vai). Tiêu chí B1–B6 của KE_HOACH_L5C_PHI_BAN.md mục 5; khuôn theo test_l5c_quyen32a.py.

T3 (đủ / thiếu từng điều kiện) và T8 (duyệt 1.080 bàn) của mọi câu chạy chung trong test_l5_dung_than.py. File này kiểm phần
riêng của lượt 1b và cả quyển 32 (64 đoạn): số đoạn, bảng quy tắc, lớp người hiệu đính ở 九地, tỉ lệ bàn thật, tính tay trên
1.080 bàn (tướng 阳将 ở cung Trực Sử theo V31 a, tính lại độc lập với l5_yeu_to × môn Trực Sử → đúng một câu chính mỗi mục),
câu phụ áp ⇔ điều kiện tính tay. Lượt quét chỉ giữ tóm tắt (bài học L-2b).
"""
from functools import lru_cache

import pytest
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, tru_cua

from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import DIEU_KIEN_PHU, HUNG_KY, GC_32, MUC, NGUON, QUYEN_32, xet_cau
from kmdg.l5_vu_hau_32 import CHU_DE, DIA_DO, DIA_SINH, DIA_THUONG, DOAN_32, NGAY_ANH_TUONG
from kmdg.l5_yeu_to import NguCanh

LUOT_1B = "白元地天"
TUONG_8 = "符蛇阴合白元地天"
MON_8 = "休生伤杜景死惊开"
VONG = (1, 8, 3, 4, 9, 2, 7, 6)
Q32 = [MUC[m] for m in QUYEN_32]
DOAN_1B = [d for d in DOAN_32 if d[0] in LUOT_1B]
CAU32 = [(m, c) for m in Q32 for c in m.cau if c.ma.split("-")[2][0] in LUOT_1B]


def _to(ma):
    """Tổ hợp tướng + môn của mã câu (DT-TT-白休-奇 → 白休)."""
    return ma.split("-")[2]


def _tuong_tay(b):
    """Tướng 阳将 ở cung Trực Sử, tính lại độc lập: 值符 ở cung Trực Phù thiên bàn (5 gửi 2), dương thuận / âm ngược vòng 8 cung."""
    p, h = b.cuc.cung_truc_su, b.cung_can_gio
    h = 2 if h == 5 else h
    if p not in VONG:
        return None
    k = (VONG.index(p) - VONG.index(h)) * (1 if b.cuc.don == "阳" else -1)
    return TUONG_8[k % 8]


def _l4(i, b):
    nam, thang, ngay, _ = tru_cua(i)
    l3 = trang_thai(b, ngay, thang)
    return l3, cach_cuc(b, l3, nam, thang, ngay)


def _phu_tay(b, hau_to, l4):
    """Điều kiện phụ tính tay ở cung Trực Sử: 奇 ba lớp, can kỳ thiên bàn, sao thiên bàn, 丁坎 = 丁 thiên bàn và cung 1."""
    p = b.cuc.cung_truc_su
    o = b[p]
    ky = {o.thien_can, doi_giap(o.am_can, b.cuc.gio, b.tham_so), o.dia_can} & set("乙丙丁")
    if hau_to == "无奇":
        return not ky
    if hau_to == "奇":  # 有奇 mà gặp 凶格 do kỳ (HUNG_KY, ví dụ tr.pdf 194 「系丁加癸凶格」) thì không tính
        return bool(ky) and not any(c.loai == "hung" and c.quy_tac in HUNG_KY for c in l4[b.cuc.cung_truc_su])
    if hau_to == "丁坎":
        return o.thien_can == "丁" and p == 1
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
def test_b5_so_doan_luot_1b():
    """32 đoạn = 4 tướng × 8 môn, không trùng; mỗi đoạn đủ 5 chủ đề; mỗi mục 32 câu chính lượt 1b; 176 câu = 160 + 16 câu phụ."""
    cap = [(t, m) for t, m, _, _ in DOAN_1B]
    assert len(cap) == 32 == len(set(cap)) and set(cap) == {(t, m) for t in LUOT_1B for m in MON_8}
    assert all(set(cd) == set(CHU_DE) for _, _, cd, _ in DOAN_1B)
    for m in Q32:
        chinh = [c for _, c in CAU32 if c.ma.count("-") == 2 and c.ma.startswith(m.ma + "-")]
        assert sorted(_to(c.ma) for c in chinh) == sorted(t + n for t in LUOT_1B for n in MON_8), m.ma
    assert len(CAU32) == 176 == 160 + sum(len(p) for *_, p in DOAN_1B)
    assert all(189 <= c.trang <= 194 for _, c in CAU32)
    assert len({c.ma for _, c in CAU32}) == 176


def test_b5_ca_quyen_64_doan():
    """Cả quyển 32 sau lượt 1b: 64 đoạn = 8 tướng × 8 môn theo đúng thứ tự sách (tướng 符…天, môn 休…开); 5 mục × 64 câu
    chính; tổng 374 câu (320 chính + 54 phụ); mọi tướng có ngày xem ảnh."""
    assert [(t, m) for t, m, _, _ in DOAN_32] == [(t, m) for t in TUONG_8 for m in MON_8]
    assert sorted(QUYEN_32) == ["DT-BU", "DT-KJ", "DT-TT", "DT-XB", "DT-ZJ"]
    for m in Q32:
        assert sorted(_to(c.ma) for c in m.cau if c.ma.count("-") == 2) == sorted(t + n for t in TUONG_8 for n in MON_8)
    assert sum(len(m.cau) for m in Q32) == 374 == 320 + sum(len(p) for *_, p in DOAN_32)
    assert set(NGAY_ANH_TUONG) == set(TUONG_8)
    assert all(184 <= c.trang <= 194 for m in Q32 for c in m.cau)


def test_b5_cau_phu_hau_to_co_dieu_kien():
    """Câu phụ: mã <câu chính>-<hậu tố>, điều kiện = điều kiện câu chính + DIEU_KIEN_PHU[hậu tố]; lời là một phần lời câu chính."""
    chinh = {c.ma: c for m in Q32 for c in m.cau if c.ma.count("-") == 2}
    for _, c in CAU32:
        if c.ma.count("-") == 3:
            g, h = c.ma.rsplit("-", 1)
            assert c.dk == chinh[g].dk + DIEU_KIEN_PHU[h] and c.loi in chinh[g].loi, c.ma


def test_b6_dieu_kien_phu_moi():
    """Hậu tố mới lượt 1b: 任 (sao 天任 ở cung Trực Sử), 丁坎 (丁 thiên bàn ở cung Trực Sử và cung đó là 坎 1)."""
    assert DIEU_KIEN_PHU["任"] == (("sao_o", "使", frozenset("任")),)
    assert DIEU_KIEN_PHU["丁坎"] == (("thien_can", "使", frozenset("丁")), ("cung", "使", frozenset({1})))
    phu = {c.ma for _, c in CAU32 if c.ma.count("-") == 3}
    assert {"DT-TT-天生-任", "DT-TT-白伤-丁坎"} <= phu


# ---- B1: bảng quy tắc ----
def test_b1_moi_cau_co_dong_ngay_anh():
    for _, c in CAU32:
        r = QT5[c.ma]
        assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
        assert r["nhap_goc"] == f"trích tay {NGAY_ANH_TUONG[_to(c.ma)[0]]}"
        assert r["trang_thai"] == "Có vị trí (khóa khớp máy); đã đối chiếu ảnh 09/11/2026", c.ma
        assert r["chu_de"] == "L5 武侯玄机赋 và loại thần (quyển 32–35)" and r["khoa_tra"] == c.khoa


def test_b1_doan_bat_tuong_hoi_mon_lam_can_cu_vai():
    """Đoạn cuối quyển 32 (tr.pdf 194) ghi ở dòng mục: định nghĩa 「值使门会八将…取用天盘」 và ví dụ 阳二局 戊寅 → 腾蛇会伤门."""
    for m in Q32:
        assert m.ghi_chu == GC_32 and m.vai == {"将": "duong_tuong_tai:值使", "使": "值使"}
        g = QT5[m.ma]["ghi_chu"]
        assert "取用天盘，不用地盘" in g and "是腾蛇会伤门" in g and "余仿此" in g and "tr.pdf 194" in g


def test_b1_lop_hieu_dinh_cuu_dia():
    """九地会生门, 九地会伤门: lời của lớp người hiệu đính (bổ từ 《御定奇门宝鉴》); 九地会杜门: phú bổ, chú là chữ bản đáy
    vốn chép dưới tên 生门 (chú ①, ② tr.pdf 192; bản chép ichingtrilogy 「傷杜二門缺」)."""
    for _, c in CAU32:
        to = _to(c.ma)
        for gc, dung in ((DIA_SINH, "地生"), (DIA_THUONG, "地伤"), (DIA_DO, "地杜")):
            assert (gc in c.ghi_chu) == (to == dung), c.ma
            assert (gc in QT5[c.ma]["ghi_chu"]) == (to == dung), c.ma
    assert "傷杜二門缺" in DIA_SINH and "傷杜二門缺" in DIA_DO and "赋诀原缺" in DIA_THUONG


def test_b1_ghi_chu_cho_ocr_xao_tron():
    """白虎会惊门, 九天会开门: OCR xáo dòng, chữ lấy theo ảnh (ghi ở ghi chú); 白虎会伤门 giữ 丁 theo ảnh và phú."""
    g = {c.ma: c.ghi_chu for _, c in CAU32}
    assert "xáo dòng" in g["DT-TT-白惊"] and "ichingtrilogy" in g["DT-TT-白惊"]
    assert "OCR chen" in g["DT-TT-天开"]
    assert "giữ 丁" in g["DT-TT-白伤"]


# ---- B4: không câu chưa hỗ trợ / ChuaCoNguon ----
@pytest.mark.slow
def test_b4_khong_cau_chua_xet():
    assert not [c.ma for _, c in CAU32 if any(d[0] in ("chua_ho_tro", "chua_co_nguon") for d in c.dk)]
    mau, _ = duyet_1080()
    assert not [c.ma for _, c in CAU32 if any(l == "chua_xet" for l, _ in mau[c.ma])]


# ---- B2: tỉ lệ bàn thật / dựng tay ----
# Đo 09/11/2026 trên 1.080 bàn (V31 a). Câu chính: đủ 32 tổ hợp có bàn thật. Câu phụ không có bàn thật đủ điều kiện, hoặc
# kiểu "thiếu đúng 1" không có bàn thật: kiểm bằng điều kiện dựng tay ở test_l5_dung_than.py; lý do ở cau_chet_da_biet.py.
# 3 câu phụ không bao giờ đủ: tổ hợp 13–15 bàn mà giá trị cần không gặp. Kiểu thiếu không có bàn thật: 白伤-丁坎 thiếu đúng
# 「môn 伤」 (bàn có 白虎 + 丁 + cung 1 mà môn khác 伤) không có, vì 白虎 ở cung Trực Sử 坎 1 thì thiên can gần như luôn 辛.
KHONG_DU = {"DT-TT-地休-蓬", "DT-TT-天生-任", "DT-TT-白伤-丁坎"}
# 地死-奇 (XB), 元休-奇 (ZJ): không bàn thật nào có kỳ mà gặp 凶格 do kỳ (thiếu đúng điều kiện thứ 4).
THIEU_KHONG_CO = {("DT-TT-白伤-丁坎", 1), ("DT-XB-地死-奇", 3), ("DT-ZJ-元休-奇", 3)}
TY_LE = (173, 176, 373, 376)  # (câu có bàn đủ, câu, kiểu thiếu đúng 1 có bàn thật, tổng kiểu)


def _ty_le():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in CAU32 if any(l == "ap" for l, _ in mau[c.ma])}
    thieu1 = {(c.ma, i) for _, c in CAU32 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau[c.ma]}
    return co_du, thieu1


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen32b():
    co_du, thieu1 = _ty_le()
    assert {c.ma for _, c in CAU32} - co_du == KHONG_DU
    assert {(c.ma, i) for _, c in CAU32 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(co_du), len(CAU32), len(thieu1), sum(len(c.dk) for _, c in CAU32)) == TY_LE


def test_khong_du_la_cau_chet_da_biet():
    """Câu không có bàn thật đủ điều kiện = câu 'không bao giờ áp' có tên và lý do trong cau_chet_da_biet (C6)."""
    from cau_chet_da_biet import CHET
    assert KHONG_DU <= set(CHET) and all(CHET[m] for m in KHONG_DU)


# ---- B3: duyệt 1.080 bàn ----
@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen32b():
    mau, _ = duyet_1080()
    for _, c in CAU32:
        assert c.ma in mau and NGUON[c.ma] == f"CQ tr.pdf {c.trang} [in {c.trang - 15}]"
        for _, _, cl in mau[c.ma].values():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)


# ---- tính tay trên 1.080 bàn ----
SO_BAN_LUOT_1B = 379  # bàn có tướng 白虎 / 玄武 / 九地 / 九天 ở cung Trực Sử và môn Trực Sử thuộc 8 môn (V31 a)
SO_BAN_CA_QUYEN = 864  # cả 8 tướng: = số bàn V31 (a) áp đo ở lượt 0 (KE_HOACH_L5C mục 3)


@pytest.mark.slow
def test_mot_to_hop_mot_cau_chinh_khop_tinh_tay():
    """Mỗi bàn: câu chính áp của mỗi mục = đúng tổ hợp (tướng tính tay, môn Trực Sử) nếu môn thuộc 8 môn và tướng xác định,
    ngược lại không câu nào (cả 64 đoạn); câu phụ chỉ áp cùng câu chính của nó. Đếm bàn của lượt 1b và cả quyển; mọi tổ hợp
    lượt 1b đều gặp, có cả dương lẫn âm độn."""
    gap, co, ca = set(), {"阳": 0, "阴": 0}, 0
    for i, t, mon, ap in quet():
        ky_vong = f"{t}{mon}" if t and mon in MON_8 else None
        for ma, s in ap.items():
            chinh = {x for x in s if x.count("-") == 2}
            assert chinh == ({f"{ma}-{ky_vong}"} if ky_vong else set()), (i, ma)
            assert all(x.rsplit("-", 1)[0] in chinh for x in s - chinh), (i, ma)
        ca += bool(ky_vong)
        if ky_vong and t in LUOT_1B:
            gap.add(ky_vong)
            co[TAT_CA_BAN[i][0]] += 1
    assert gap == {t + n for t in LUOT_1B for n in MON_8} and all(co.values())
    assert (sum(co.values()), ca) == (SO_BAN_LUOT_1B, SO_BAN_CA_QUYEN)


@pytest.mark.slow
def test_cau_phu_ap_khi_va_chi_khi_dieu_kien_tinh_tay():
    """Câu phụ lượt 1b áp ⇔ câu chính áp và điều kiện phụ tính tay ở cung Trực Sử đúng."""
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


@pytest.mark.parametrize("ma", QUYEN_32)
def test_khong_uu_tien_ket_hop(ma):
    """Quyển 32 không có cặp ưu tiên / kết hợp / ngược: hai đoạn khác tổ hợp không bao giờ cùng áp."""
    m = MUC[ma]
    assert not m.uu_tien and not m.ket_hop and not m.cap_nguoc


# ---- 「有奇」 gặp 凶格 do kỳ (anh Dũng duyệt 09/11/2026) ----
def test_b6_hung_ky_dung_bay_cach():
    """HUNG_KY = 7 cách xấu do kỳ tạo ra (can kỳ trên / dưới, hoặc kỳ vào mộ); câu phụ 奇 = 得奇 và không có cách đó ở cung
    Trực Sử; 无奇 không đổi."""
    from kmdg.l4_cach_cuc import CACH_DK
    ten = {ma: t for ma, t, *_ in CACH_DK} | {"L4-HC-20": "三奇入墓"}
    assert {ten[m] for m in HUNG_KY} == {"青龙逃走", "白虎猖狂", "螣蛇妖矫", "朱雀投江", "太白火荧", "荧入太白", "三奇入墓"}
    assert DIEU_KIEN_PHU["奇"][0] == ("dac_ky", "使") and DIEU_KIEN_PHU["奇"][1][1] == ("hung_cach", "使", (), HUNG_KY)
    assert len(DIEU_KIEN_PHU["无奇"]) == 1


def test_vi_du_tr194_ky_gap_hung_cach_khong_cuu():
    """Ví dụ tr.pdf 194 (阳二局 戊寅, cung Trực Sử 7: 丁 trên 癸): 「如遇奇可进山谷，系丁加癸凶格，不可进也」, 「如有奇可救，系凶格
    无救」 → câu chính 腾蛇会伤门 áp, câu phụ 「有奇」 của 行兵, 主将 không áp: 得奇 đúng, 「không có 凶格 do kỳ」 sai (朱雀投江)."""
    from kmdg.l5_yeu_to import NguoiHoi
    nam, thang, _, sinh = tru_cua(0)
    b = lap_ban("阳", 2, "戊寅")
    l3 = trang_thai(b, "乙丑", thang)
    nc = NguCanh(b, nam, thang, "乙丑", NguoiHoi(ngay_sinh=sinh), None, l3, cach_cuc(b, l3, nam, thang, "乙丑"))
    assert b.cuc.cung_truc_su == 7 and (b[7].thien_can, b[7].dia_can) == ("丁", "癸")
    for ma in ("DT-XB", "DT-ZJ"):
        m = MUC[ma]
        cau = {c.ma: c for c in m.cau}
        assert xet_cau(nc, cau[f"{ma}-蛇伤"], m.vai)[0] == "ap"
        loai, cl, _ = xet_cau(nc, cau[f"{ma}-蛇伤-奇"], m.vai)
        assert loai == "khong_ap" and [d.dung for d in cl.dieu_kien] == [True, True, True, False], ma
        assert "朱雀投江" in cl.dieu_kien[3].bang_chung

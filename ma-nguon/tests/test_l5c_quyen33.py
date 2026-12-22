# -*- coding: utf-8 -*-
"""L5c lượt 2 — CQ quyển 33 (武侯玄机赋中篇) tr.pdf 195–201 (xem ảnh 09/11/2026). Tiêu chí B1–B6 của KE_HOACH_L5C_PHI_BAN.md
mục 5; phân loại câu: bao-cao/PHAN_LOAI_L5C_Q33_2026-11-09.md. Anh Dũng duyệt 09/11/2026 (ô tích): 本宫 = hướng nhập (L5-QU-20),
阴神 khởi Trực Sử (L5-QU-17), tướng cát / hung theo chữ sách, 九地 không xếp (L5-QU-19), 余气 bảng riêng tr.pdf 201 (L5-QU-18).

T3 / T8 (đủ / thiếu từng điều kiện, duyệt 1.080 bàn) của mọi câu chạy chung trong test_l5_dung_than.py. File này kiểm: số mục /
câu, bảng quy tắc (dòng câu, 4 dòng QU mới, nguồn phụ ở dòng L4 trùng cách), yếu tố 阴神 và 余气 tính lại độc lập, các câu tính
tay trên 1.080 bàn, ưu tiên / kết hợp, tỉ lệ bàn thật. Lượt quét chỉ giữ tóm tắt (bài học L-2b).
"""
import csv
from functools import lru_cache

import pytest
from conftest import QUY_TAC
from l5_chung import QT5, TAT_CA_BAN, duyet_1080, huong_cua, tru_cua

from kmdg.bien_the import ThamSo
from kmdg.co_so import HANH_CUNG, HANH_MON
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai, vuong_suy_bang
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, NGUON, QUYEN_33, luan_doan, xet_cau
from kmdg.l5_quan_he import MUA_5, TUONG_CAT, TUONG_HUNG, du_khi_hanh
from kmdg.l5_yeu_to import NguCanh, am_than, duong_tuong
from kmdg.loi import ChuaCoNguon

Q33 = [MUC[m] for m in QUYEN_33]
CAU33 = [(m, c) for m in Q33 for c in m.cau]
VONG = (1, 8, 3, 4, 9, 2, 7, 6)
TUONG_8 = "符蛇阴合白元地天"
SINH = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KHAC = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
CAT_DUYET = set("符阴合天")  # L5-QU-19, anh Dũng duyệt 09/11/2026: 值符, 太阴, 六合, 九天
HUNG_DUYET = set("白蛇元")   # 白虎, 腾蛇, 玄武; 九地 không xếp


def _am_tay(b):
    """阴神 tính lại độc lập: 值符 ở cung Trực Sử (5 gửi 2), dương thuận / âm ngược vòng 8 cung."""
    h = b.cuc.cung_truc_su
    h = 2 if h == 5 else h
    d = 1 if b.cuc.don == "阳" else -1
    return {VONG[(VONG.index(h) + d * j) % 8]: TUONG_8[j] for j in range(8)}


def _du_khi_tay(h, m):
    """余气 tr.pdf 201: 当时 旺, 我生 相, 我克 休, 克我 囚, 生我 废."""
    return {h: "旺", SINH[h]: "相", KHAC[h]: "休"}.get(m) or ("囚" if KHAC[m] == h else "废")


def _l4(i, b):
    nam, thang, ngay, _ = tru_cua(i)
    l3 = trang_thai(b, ngay, thang)
    return l3, cach_cuc(b, l3, nam, thang, ngay)


@lru_cache(maxsize=None)
def quet():
    """[(chỉ số bàn, hướng, {mã câu áp})] trên 1.080 bàn, hướng huong_cua(i), một bộ trụ — chỉ giữ tóm tắt."""
    ra = []
    for i, k in enumerate(TAT_CA_BAN):
        b = lap_ban(*k)
        nam, thang, ngay, _ = tru_cua(i)
        l3, l4 = _l4(i, b)
        nc = NguCanh(b, nam, thang, ngay, None, None, l3, l4, None, frozenset(), huong_cua(i))
        ra.append((i, huong_cua(i), frozenset(c.ma for m, c in CAU33 if xet_cau(nc, c, m.vai)[0] == "ap")))
    return ra


# ---- B5: số mục, số câu ----
def test_b5_so_muc_so_cau():
    """3 mục quyển 33 (本宫 33 câu, cách 60 câu, 三胜 7 câu), 100 câu, mã không trùng, trang 195–201, đợt L5c-33."""
    assert QUYEN_33 == ("DT-VB", "DT-VC", "DT-VS")
    assert [len(m.cau) for m in Q33] == [33, 60, 7]
    assert len({c.ma for _, c in CAU33}) == len(CAU33) == 100
    assert all(195 <= c.trang <= 201 and c.ma.startswith(m.ma + "-") for m, c in CAU33)
    assert all(m.dot == "L5c-33" for m in Q33)
    assert MUC["DT-VB"].vai == {"本宫": "huong", "阳将": "duong_tuong_tai:huong", "阴神": "am_than_tai:huong"}


# ---- B1: bảng quy tắc ----
def test_b1_moi_cau_co_dong_ngay_anh():
    for _, c in CAU33:
        r = QT5[c.ma]
        assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["trang_in"] == str(c.trang - 15) and c.loi in r["noi_dung"]
        assert r["nhap_goc"] == "trích tay 09/11/2026" and r["khoa_tra"] == c.khoa
        assert r["trang_thai"] == "Có vị trí (khóa khớp máy); đã đối chiếu ảnh 09/11/2026", c.ma
        assert r["chu_de"] == "L5 武侯玄机赋 và loại thần (quyển 32–35)"
    for m in Q33:
        assert QT5[m.ma]["vi_tri"] == f"tr.pdf {m.trang}" and QT5[m.ma]["khoa_tra"] == m.khoa


def test_b1_bon_dong_quy_uoc_moi():
    """L5-QU-17 (阴神), -18 (余气), -19 (tướng cát / hung), -20 (本宫, câu cách cả bàn): có dòng, ghi anh Dũng duyệt 09/11/2026."""
    for ma, tr in (("L5-QU-17", "201"), ("L5-QU-18", "201"), ("L5-QU-19", "200"), ("L5-QU-20", "200")):
        r = QT5[ma]
        assert r["vi_tri"] == f"tr.pdf {tr}" and "Anh Dũng duyệt 09/11/2026" in r["ghi_chu"], ma


def test_b1_nguon_phu_dong_l4_trung_cach():
    """Định nghĩa cách quyển 33 trùng L4 → nguồn phụ ở dòng L4, không lập trùng (26 dòng L4); CK-05 thêm tr.pdf 195."""
    with open(QUY_TAC / "quy_tac_L4.csv", encoding="utf-8") as f:
        l4 = {r["ma"]: r for r in csv.DictReader(f)}
    co = {ma for ma, r in l4.items() if any(f"CQ tr.pdf {t} [in {t - 15}]" in r["nguon_phu"] for t in range(195, 202))}
    assert co == {"L4-HC-01", "L4-HC-02", "L4-HC-03", "L4-HC-04", "L4-HC-05", "L4-HC-06", "L4-HC-07", "L4-HC-08",
                  "L4-HC-11", "L4-HC-12", "L4-HC-13", "L4-HC-14", "L4-HC-15", "L4-HC-18", "L4-HC-19", "L4-HC-20",
                  "L4-HC-23", "L4-HC-24", "L4-CC-01", "L4-CC-02", "L4-CC-03", "L4-CC-09", "L4-CC-18", "L4-CC-19",
                  "L4-CC-27", "L4-CC-27A"}
    assert "CQ tr.pdf 195 [in 180]" in QT5["L5-CK-05"]["nguon_phu"]


def test_b1_ghi_chu_cho_anh_khac_ocr_va_hieu_dinh():
    g = {c.ma: c.ghi_chu for _, c in CAU33}
    assert "飞悖" in g["DT-VC-飞悖"] and "OCR 飞停" in g["DT-VC-飞悖"]
    assert "底本 「吉」" in g["DT-VB-翻败"] and "ichingtrilogy" in g["DT-VB-翻败"]
    assert "底本 「成」" in g["DT-VC-奇墓日"] and "底本 「刻」" in g["DT-VC-时克日"]
    assert "火入天罗" in g["DT-VC-丙壬"] and "L4-CC-18" in g["DT-VC-龙首"]


# ---- B4: câu không xét được ----
@pytest.mark.slow
def test_b4_chi_cuu_dia_khong_xet_duoc():
    """Không câu nào khai ChuaHoTro / ChuaCoNguon; câu 'chưa xét' trên 1.080 bàn chỉ có ở câu xếp tướng cát / hung: tướng là 九地
    (L5-QU-19), hoặc hướng là cung 5 có môn 中 (余气 chỉ cho 8 môn)."""
    assert not [c.ma for _, c in CAU33 if any(d[0] in ("chua_ho_tro", "chua_co_nguon") for d in c.dk)]
    mau, _ = duyet_1080()
    chua = {c.ma for _, c in CAU33 if any(l == "chua_xet" for l, _ in mau[c.ma])}
    xep = {c.ma for _, c in CAU33 if any(d[0] == "tuong_xep" for d in c.dk)}
    assert chua and chua <= xep
    for ma in chua:
        for (l, _), (_, _, cl) in mau[ma].items():
            if l == "chua_xet":
                assert any("九地" in d.bang_chung or "không thuộc 8 môn" in d.bang_chung
                           for d in cl.dieu_kien if d.dung is None), ma
    assert chua == {"DT-VB-余救", "DT-VB-余败", "DT-VB-翻吉", "DT-VB-翻救", "DT-VB-翻败"}


# ---- B6: yếu tố, điều kiện mới ----
def test_b6_am_than_vi_du_tr194_va_tinh_tay_1080():
    """Ví dụ tr.pdf 194 (阳二局 戊寅, Trực Sử ở 7): 阴神 值符 ở 7, 腾蛇 ở 6 (dương thuận). 1.080 bàn: am_than = tính tay, và
    阴神 ở cung Trực Sử luôn là 值符 (960 bàn) hoặc Trực Sử ở 5 (120 bàn) — lý do 本宫 không lấy cung Trực Sử."""
    b = lap_ban("阳", 2, "戊寅")
    a = {p: t for p, (t, _) in am_than(b).items()}
    assert b.cuc.cung_truc_su == 7 and a[7] == "符" and a[6] == "蛇" and a[1] == "阴"
    dem = {"符": 0, "5": 0}
    for k in TAT_CA_BAN:
        b = lap_ban(*k)
        a = {p: t for p, (t, _) in am_than(b).items()}
        assert a == _am_tay(b), k
        ts = b.cuc.cung_truc_su
        dem["5" if ts == 5 else a[ts]] += 1
    assert dem == {"符": 960, "5": 120}


def test_b6_am_than_v31_b_khong_xet_duoc():
    b = lap_ban("阳", 2, "戊寅", ThamSo(V31="b"))
    with pytest.raises(ChuaCoNguon):
        am_than(b)
    nam, thang, ngay, _ = tru_cua(0)
    kq = luan_doan(b, "DT-VB", nam, thang, ngay, huong=6)
    chua = {c.ma for c, _ in kq.chua_xet}
    assert {"DT-VB-阴符", "DT-VB-阴合", "DT-VB-阴白"} <= chua  # chỉ một điều kiện: 阴神 → không xét được


def test_b6_du_khi_bang_tr201():
    """Ví dụ của sách: 休门 (Thủy) 旺 亥子, 相 寅卯, 休 巳午, 囚 辰戌丑未, 废 申酉; cả bảng = tính tay; khác L3-VS-01 ở 99/108 ô."""
    vd = {"亥": "旺", "子": "旺", "寅": "相", "卯": "相", "巳": "休", "午": "休", "辰": "囚", "戌": "囚", "丑": "囚", "未": "囚",
          "申": "废", "酉": "废"}
    assert {chi: du_khi_hanh(HANH_MON["休"], MUA_5[chi]) for chi in vd} == vd
    khac = 0
    for mon, h in HANH_MON.items():
        if not h:
            continue
        for chi in "子丑寅卯辰巳午未申酉戌亥":
            assert du_khi_hanh(h, MUA_5[chi]) == _du_khi_tay(h, MUA_5[chi])
            khac += du_khi_hanh(h, MUA_5[chi]) != vuong_suy_bang(h, chi)
    assert khac == 99
    # 「到坎宫得旺时居旺地」, 「惊门…到离宫得囚时居囚地」
    assert du_khi_hanh(HANH_MON["休"], HANH_CUNG[1]) == "旺" and du_khi_hanh(HANH_MON["惊"], HANH_CUNG[9]) == "囚"


def test_b6_tuong_cat_hung_dung_bang_duyet():
    """L5-QU-19: tướng cát / hung đúng bảng anh Dũng duyệt; 九地 không thuộc bên nào."""
    assert set(TUONG_CAT) == CAT_DUYET and set(TUONG_HUNG) == HUNG_DUYET and "地" not in TUONG_CAT | TUONG_HUNG


def test_b6_dieu_kien_moi_du_thieu_khong_xet():
    """tuong_xep: 九地 → không xét được; du_khi: thiếu tháng → không xét; tru_la: thiếu trụ → không xét; hướng chưa nhập → câu
    本宫 không xét được."""
    from kmdg.l5_quan_he import danh_gia
    b = lap_ban("阳", 2, "戊寅")
    nam, thang, ngay, _ = tru_cua(0)
    l3, l4 = _l4(0, b)
    a = {p: t for p, (t, _) in am_than(b).items()}
    p_dia = next(p for p, t in a.items() if t == "地")
    nc = NguCanh(b, nam, thang, ngay, None, None, l3, l4, None, frozenset(), p_dia)
    vai = MUC["DT-VB"].vai
    assert danh_gia(nc, ("tuong_xep", "本宫", "阴", "cat"), vai).dung is None
    p_hop = next(p for p, t in a.items() if t == "合")
    nc2 = NguCanh(b, nam, thang, ngay, None, None, l3, l4, None, frozenset(), p_hop)
    assert danh_gia(nc2, ("tuong_xep", "本宫", "阴", "cat"), vai).dung is True
    assert danh_gia(nc2, ("tuong_xep", "本宫", "阴", "hung"), vai).dung is False
    nc3 = NguCanh(b, nam, None, None, None, None, l3, l4, None, frozenset(), p_hop)
    assert danh_gia(nc3, ("du_khi", "本宫", {"旺"}), vai).dung is None
    assert danh_gia(nc3, ("tru_la", "日", frozenset({"乙未"})), vai).dung is None
    kq = luan_doan(b, "DT-VB", nam, thang, ngay)
    assert not kq.ap and len(kq.chua_xet) == len(MUC["DT-VB"].cau)


@pytest.mark.slow
def test_b6_cach_ban_gom_cach_khong_cung():
    """五不遇时 (L4-HC-18) là cách cả bàn (không có cung): câu DT-VC-五不遇 áp đúng các bàn có HC-18 (cả bàn)."""
    n_cach = n_cau = 0
    for i, _, ap in quet():
        b = lap_ban(*TAT_CA_BAN[i])
        _, l4 = _l4(i, b)
        co = any(c.quy_tac == "L4-HC-18" for c in l4.tat_ca())
        assert co == ("DT-VC-五不遇" in ap) == ("DT-VC-时克日" in ap), i
        n_cach += co
        n_cau += "DT-VC-五不遇" in ap
    assert n_cach == n_cau > 0


# ---- tính tay trên 1.080 bàn ----
@pytest.mark.slow
def test_cau_bon_cung_tinh_tay():
    """DT-VB ở hướng huong_cua(i): câu môn ⇔ môn ở cung hướng; câu 阴神 ⇔ 阴神 tính tay; 翻变 ⇔ tướng tính tay cát / hung;
    câu 余气 ⇔ 余气 tính tay theo tháng."""
    for i, h, ap in quet():
        b = lap_ban(*TAT_CA_BAN[i])
        _, thang, _, _ = tru_cua(i)
        mon = b[h].mon
        for m in "休生伤杜景死惊开":
            assert (f"DT-VB-{m}" in ap) == (mon == m), (i, m)
        a = _am_tay(b).get(h)
        d = {p: t for p, (t, _) in duong_tuong(b).items()}.get(h)
        for t, ma in (("符", "DT-VB-阴符"), ("合", "DT-VB-阴合"), ("白", "DT-VB-阴白")):
            assert (ma in ap) == (a == t), (i, ma)
        cat = lambda x: x in CAT_DUYET  # noqa: E731
        hung = lambda x: x in HUNG_DUYET  # noqa: E731
        assert ("DT-VB-翻吉" in ap) == (cat(d) and cat(a)), i
        assert ("DT-VB-翻救" in ap) == (hung(d) and cat(a)), i
        assert ("DT-VB-翻败" in ap) == (hung(d) and hung(a)), i
        if mon in "休生伤杜景死惊开":
            dk = _du_khi_tay(HANH_MON[mon], MUA_5[thang[-1]])
            assert ("DT-VB-生不生" in ap) == (mon == "生" and dk in "休囚废"), i
            assert ("DT-VB-死不死" in ap) == (mon == "死" and dk in "旺相"), i
            assert ("DT-VB-余吉" in ap) == (mon in "开休生" and dk in "旺相"), i


@pytest.mark.slow
def test_cau_tam_thang_phi_boi_tinh_tay():
    """三胜 luôn áp; 值符 cùng cung 生门 (120 bàn); 值符 là 六庚 = thiên can cung Trực Phù là 庚 = tuần 甲申 (180 bàn); 飞悖 = thêm
    địa 丙 (18 bàn)."""
    dem = {"三胜": 0, "符生": 0, "庚符": 0, "飞悖": 0}
    for i, _, ap in quet():
        b = lap_ban(*TAT_CA_BAN[i])
        o = b[b.cung_can_gio]
        assert o.thien_can == b.cuc.nghi, i  # 值符 mang nghi tuần thủ (căn cứ đọc 「值符是六庚」)
        assert ("DT-VS-符生" in ap) == (o.mon == "生")
        assert ("DT-VC-庚符" in ap) == (b.cuc.nghi == "庚")
        assert ("DT-VC-飞悖" in ap) == (b.cuc.nghi == "庚" and o.dia_can == "丙")
        dem["三胜"] += "DT-VS-三胜" in ap
        dem["符生"] += "DT-VS-符生" in ap
        dem["庚符"] += "DT-VC-庚符" in ap
        dem["飞悖"] += "DT-VC-飞悖" in ap
    assert dem == {"三胜": 1080, "符生": 120, "庚符": 180, "飞悖": 18}


@pytest.mark.slow
def test_huyen_vu_hai_lop_tinh_tay():
    """「两重玄武…乙加辛」: 阳将 và 阴神 cùng là 玄武 ở cung có 青龙逃走 — 10 bàn (đo 09/11/2026)."""
    n = 0
    for i, _, ap in quet():
        b = lap_ban(*TAT_CA_BAN[i])
        _, l4 = _l4(i, b)
        d = {p: t for p, (t, _) in duong_tuong(b).items()}
        a = _am_tay(b)
        co = any(d.get(c.cung) == "元" == a.get(c.cung) for c in l4.tat_ca() if c.quy_tac == "L4-HC-01")
        assert co == ("DT-VC-元重" in ap), i
        n += co
    assert n == 10


# ---- ưu tiên / kết hợp ----
@pytest.mark.slow
def test_uu_tien_canh_phu_khong_dung_long_hoi_thu():
    """「惟六庚值符，俱不可用」: bàn có 值符 là 六庚 trên địa 丙 → DT-VC-龙首 chuyển sang không áp, lý do kèm tr.pdf 198."""
    i = next(i for i, _, ap in quet() if {"DT-VC-庚符不用", "DT-VC-龙首"} <= ap)
    b = lap_ban(*TAT_CA_BAN[i])
    nam, thang, ngay, _ = tru_cua(i)
    kq = luan_doan(b, "DT-VC", nam, thang, ngay)
    assert "DT-VC-龙首" not in kq.ma_ap() and "DT-VC-庚符不用" in kq.ma_ap()
    ly = [d for c, ds in kq.khong_ap if c.ma == "DT-VC-龙首" for d in ds]
    assert ly and "tr.pdf 198" in ly[0].bang_chung


@pytest.mark.slow
def test_ket_hop_hai_loi_bing_canh():
    """丙加庚: tr.pdf 195 「利主不利客」 và tr.pdf 198 「客军大利」 cùng áp → giữ cả hai, thêm lời kết hợp (L5-QU-16)."""
    i = next(i for i, _, ap in quet() if "DT-VC-荧白" in ap)
    b = lap_ban(*TAT_CA_BAN[i])
    nam, thang, ngay, _ = tru_cua(i)
    kq = luan_doan(b, "DT-VC", nam, thang, ngay)
    assert {"DT-VC-荧白", "DT-VC-丙临庚"} <= kq.ma_ap()
    assert any("L5-QU-16" in s and "DT-VC-丙临庚" in s for s in kq.canh_bao)


# ---- B2: tỉ lệ bàn thật / dựng tay ----
# Đo 09/11/2026 (V31 a, 1.080 bàn × 2 bộ việc, hướng huong_cua). 6 câu không có bàn thật đủ: 人遁 (2), 鬼遁 theo L4 V28 (a)
# không có trên Phi Bàn; 反吟 cả bàn (3) không có. Lý do ở cau_chet_da_biet.py; T3 kiểm bằng điều kiện dựng tay.
# Kiểu "thiếu đúng 1" không có bàn thật: 反吟-进 thiếu 「甲加丙 / 丙加甲」 (phản ngâm không có); 三胜 (3 điều kiện 「có」 luôn
# đúng: 值符, 九天 阳将, 生门 luôn có); 未时 thiếu 「có 庚」 / 「có 玄武」 (luôn có trên bàn V31 a).
THIEU_KHONG_CO = {("DT-VC-反吟-进", 1), ("DT-VS-三胜", 0), ("DT-VS-三胜", 1), ("DT-VS-三胜", 2), ("DT-VS-未时", 1),
                  ("DT-VS-未时", 2)}
TY_LE_THIEU = (125, 131)  # (kiểu thiếu đúng 1 có bàn thật, tổng kiểu)
KHONG_DU = {"DT-VC-人遁", "DT-VC-人遁-合", "DT-VC-鬼遁", "DT-VC-反吟", "DT-VC-反吟-进", "DT-VC-反吟乱"}


def _ty_le():
    mau, _ = duyet_1080()
    co_du = {c.ma for _, c in CAU33 if any(l == "ap" for l, _ in mau[c.ma])}
    thieu1 = {(c.ma, i) for _, c in CAU33 for i in range(len(c.dk))
              if ("khong_ap", tuple(j != i for j in range(len(c.dk)))) in mau[c.ma]}
    return co_du, thieu1


@pytest.mark.slow
def test_b2_ty_le_ban_that_quyen33():
    co_du, thieu1 = _ty_le()
    assert {c.ma for _, c in CAU33} - co_du == KHONG_DU
    assert (len(co_du), len(CAU33)) == (94, 100)
    tong = sum(len(c.dk) for _, c in CAU33)
    assert {(c.ma, i) for _, c in CAU33 for i in range(len(c.dk))} - thieu1 == THIEU_KHONG_CO
    assert (len(thieu1), tong) == TY_LE_THIEU


def test_khong_du_la_cau_chet_da_biet():
    from cau_chet_da_biet import CHET
    assert KHONG_DU <= set(CHET) and all(CHET[m] for m in KHONG_DU)


# ---- B3: duyệt 1.080 bàn ----
@pytest.mark.slow
def test_b3_duyet_1080_phu_muc_quyen33():
    mau, _ = duyet_1080()
    for _, c in CAU33:
        assert c.ma in mau and NGUON[c.ma] == f"CQ tr.pdf {c.trang} [in {c.trang - 15}]"
        for _, _, cl in mau[c.ma].values():
            assert cl.nguon == NGUON[c.ma] and all(d.bang_chung and d.quy_tac for d in cl.dieu_kien)

# -*- coding: utf-8 -*-
"""L3 Minh Pháp (kmdg/l3_minh_phap.py; quy-tac/quy_tac_L3.csv dòng L3M-; bảng nháp quy-tac/nhap_L3_minh_phap.md).

Đáp án:
- số đo độc lập 16/11/2026 trên 1.080 bàn Phi Bàn (bao-cao/l3-minh-phap/do_4_cho_mo.txt, viết riêng, không dùng mã này);
- ví dụ sách: XY-T tr.pdf 48 (hợp, xung giữa hai cung), tr.pdf 87 (破局: tàng chi xung), MP-LD tr.pdf 21 (phục / phản
  ngâm), tr.pdf 22 (迫 制 和 của môn – cung);
- chặn C2, C6 (KHUNG mục 5): máy liệt kê mọi cấu hình; chỉ (Phi Bàn, Thời gia, Tháo Bổ, Minh Pháp) được tính.
"""
import itertools
import re
from functools import lru_cache
from pathlib import Path

import pytest
from conftest import QUY_TAC, doc_csv

from cong_cu.quet_1080 import TAT_CA_BAN, tru_cua
from kmdg import l3_minh_phap as M
from kmdg import l3_trang_thai as CQ
from kmdg.bien_the import BIEN_THE, HE_MINH_PHAP, PHI_BAN, ThamSo, bien_the_cua
from kmdg.co_so import LUC_THAP, MON_9, SAO, doi_xung
from kmdg.l2_chuyen_ban import lap_ban as lap_chuyen_ban
from kmdg.l2_phi_ban import lap_ban
from kmdg.loi import ChuaHoTro, LoiKmdg, ToHopCam
from kmdg.nguon_quy_tac import NGUON_QUY_TAC
from kmdg.to_hop import MINH_PHAP_U1, PHI_BAN_U1B, CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian

MA_MP = {r["ma"]: r for r in doc_csv("quy_tac_L3.csv", QUY_TAC) if r["ma"].startswith("L3M-")}
NGUON_MA = Path(M.__file__).read_text(encoding="utf-8")
DE_L5 = {"L3M-SK-05"}  # Liên, Thuộc, Gián, Quan: L3 không tính (anh Dũng chốt 16/11/2026, điểm 4)


@lru_cache(maxsize=None)
def ban(k):
    return lap_ban(*k)


@lru_cache(maxsize=None)
def tat_ca(v44="a", v45="a"):
    """[(bàn, trạng thái)] cho 1.080 bàn, không trụ ngày / tháng."""
    ts = ThamSo(V44=v44, V45=v45)
    return [(ban(k), M.trang_thai(ban(k), tham_so=ts)) for k in TAT_CA_BAN]


def mot(don, cuc, gio, **kw):
    return M.trang_thai(ban((don, cuc, gio)), **kw)


# ---------------------------------------------------------------- bảng quy tắc
def test_bang_l3m_du_30_dong_cua_minh_phap():
    assert len(MA_MP) == 30
    assert {r["phai"] for r in MA_MP.values()} == {"Minh Pháp"}
    assert all(r["sach"] in ("MP-LD", "XY-T", "MP-TXL") or r["sach"].startswith(("MP-", "XY-")) for r in MA_MP.values())


def test_ma_trong_ma_nguon_deu_co_trong_bang_va_nguon():
    dung = set(re.findall(r"L3M-[A-Z]{2}-\d{2}", NGUON_MA))
    assert dung - set(MA_MP) == set()
    assert dung - set(NGUON_QUY_TAC) == set()
    # mọi dòng của bảng được mã nhắc tới (dòng định nghĩa cũng phải gắn vào bảng hay hàm nào đó), trừ dòng để L5
    assert set(MA_MP) - dung == DE_L5
    assert all("Để L5" in MA_MP[m]["ghi_chu"] for m in DE_L5)


def test_moi_trang_thai_co_nguon_va_khong_gan_cat_hung():
    for i, (b, _) in enumerate(tat_ca()[:120]):
        nam, thang, ngay, sinh = tru_cua(i)
        tt = M.trang_thai(b, ngay, thang, sinh)
        for t in tt.tat_ca():
            assert t.quy_tac in MA_MP, t
            assert t.nguon
            assert not re.search("吉|凶|cát|hung", t.ten + t.ghi_chu), t


# ---------------------------------------------------------------- số đo độc lập 16/11 (do_4_cho_mo.txt)
def test_ten_khong_tinh_theo_cung_200_ban_moi_ten():
    dem = {ten: sum(any(t.ten == ten for t in tt.toan_ban) for _, tt in tat_ca())
           for ten in ("主空", "没首", "失中", "无绪")}
    assert dem == {"主空": 200, "没首": 200, "失中": 200, "无绪": 200}
    ca_hai = sum({"主空", "没首"} <= {t.ten for t in tt.toan_ban} for _, tt in tat_ca())
    assert ca_hai == 56


def test_vi_du_khong_cua_ban_do():
    ten = {t.ten for t in mot("阳", 1, "癸酉").toan_ban}
    assert "没首" in ten and "主空" not in ten           # 天乙 không, 地乙 không không
    ten = {t.ten for t in mot("阳", 1, "乙亥").toan_ban}
    assert "主空" in ten and "没首" not in ten


def test_thai_at_la_truc_su():
    assert all(tt.cung_ten["太乙"] == b.cuc.cung_truc_su for b, tt in tat_ca())


def test_chi_pha_cach_216_ban():
    assert sum(any(t.ten == "支破" for p in range(1, 10) for t in tt[p]) for _, tt in tat_ca()) == 216
    tt = mot("阳", 1, "丁卯")
    assert tt.ban[1].thien_can == "辛" and tt.ban[1].dia_can == "戊"
    assert tt.co(1, "支破") and tt.co(1, "反吟", "can:辛/dia_can:戊")


@pytest.mark.parametrize("dt, tong, theo_cung", [
    ("mon:景", 108, {4: 108}),
    ("than:勾", 132, {2: 42, 5: 48, 8: 42}),
    ("than:地", 264, {2: 84, 5: 96, 8: 84}),
    ("sao:冲", 216, {1: 108, 4: 108}),
    ("sao:辅", 216, {1: 108, 3: 108}),
])
def test_vuong_dong_khop_so_do(dt, tong, theo_cung):
    dem = {}
    for _, tt in tat_ca():
        for p in range(1, 10):
            if any(t.ten == "旺动" and t.doi_tuong == dt and "theo cung" in t.ghi_chu for t in tt[p]):
                dem[p] = dem.get(p, 0) + 1
    assert dem == theo_cung and sum(dem.values()) == tong


def test_vuong_dong_khong_tinh_khi_phuc_phan_ngam():
    for _, tt in tat_ca():
        for p in range(1, 10):
            doi = {t.doi_tuong for t in tt[p] if t.ten in ("伏吟", "反吟")}
            assert not any(t.ten == "旺动" and t.doi_tuong in doi for t in tt[p])


def test_nguyet_pha_theo_chi_thang():
    mong = dict(zip("子丑寅卯辰巳午未申酉戌亥", (9, 2, 2, 7, 6, 6, 1, 8, 8, 3, 4, 4)))
    b = ban(("阳", 1, "甲子"))
    for chi, cung in mong.items():
        thang = next(x for x in LUC_THAP if x[1] == chi)
        tt = M.trang_thai(b, thang=thang)
        assert [p for p in range(1, 10) if tt.co(p, "月破")] == [cung], chi


@pytest.mark.slow
def test_pha_giua_hai_cung_khop_so_do():
    ck = ck_tang = ck_am = xung_tang = xung_am = 0
    for _, tt in tat_ca():
        a, b = tt.cung_ten["地乙"], tt.cung_ten["天乙"]
        if a != b:
            ck += 1
            q = tt.quan_he(a, b)
            ck_tang += any(r.ten == "破" and r.lop == "tang" for r in q)
            ck_am += any(r.ten == "破" and r.lop == "am" for r in q)
        for i, j in itertools.combinations(range(1, 10), 2):
            q = tt.quan_he(i, j)
            xung_tang += any(r.ten == "破" and r.lop == "tang" for r in q)
            xung_am += any(r.ten == "破" and r.lop == "am" for r in q)
    assert (ck, ck_tang, ck_am) == (864, 216, 216)
    assert (xung_tang, xung_am) == (9720, 4320)


def test_am_can_chi_10_can_gio_o_truc_su():
    for b, tt in tat_ca():
        assert sorted(sum(tt.am.values(), ())) == sorted(
            LUC_THAP[LUC_THAP.index(b.cuc.gio) // 10 * 10:][:10])
        assert b.cuc.gio in tt.am[b.cuc.cung_truc_su]
        assert tt.am[b.cuc.cung_tuan_thu][0][0] == "甲"
        assert any(cc[0] == "癸" for cc in tt.am[b.cuc.cung_tuan_thu])  # Quý quay về cung tuần thủ


# ---------------------------------------------------------------- ví dụ sách
def test_xy_t_48_hop_va_xung_giua_hai_cung():
    tt = mot("阳", 1, "甲子")  # bàn phục ngâm: thiên = địa
    assert tt.ban[1].thien_can == "戊" and tt.ban[6].thien_can == "癸" and tt.ban[7].thien_can == "丁"
    assert any(q.ten == "合" and q.lop == "thien-thien" and q.quy_tac == "L3M-XH-01" for q in tt.quan_he(1, 6))
    assert any(q.ten == "冲" and q.lop == "thien-thien" and q.quy_tac == "L3M-XH-02" for q in tt.quan_he(7, 6))
    assert not any(q.ten == "冲" for q in tt.quan_he(1, 6))


def test_xy_t_87_pha_cuc_tang_chi_xung():
    tt = mot("阳", 1, "甲子")  # 我有甲申(庚, cung 3)、甲子(戊, cung 1)，彼有甲寅(癸, cung 6)、甲午(辛, cung 4)
    assert any(q.ten == "破" and q.lop == "tang" and "子–午" in q.chi_tiet for q in tt.quan_he(1, 4))
    assert any(q.ten == "破" and q.lop == "tang" and "申–寅" in q.chi_tiet for q in tt.quan_he(3, 6))
    assert not any(q.ten == "破" and q.lop == "tang" for q in tt.quan_he(1, 6))


def test_mp_ld_21_phuc_phan_ngam():
    tt = mot("阳", 1, "甲子")
    assert tt.co(1, "伏吟", "sao:蓬") and tt.co(9, "伏吟", "mon:景") and tt.co(1, "伏吟", "can:戊/dia_can:戊")
    gap = set()
    for b, tt in tat_ca():
        for p in range(1, 10):
            o = b[p]
            for loai, x, goc in (("sao", o.thien_sao, SAO.index(o.thien_sao) + 1),
                                 ("mon", o.mon, MON_9.index(o.mon) + 1)):
                if loai == "mon" and x == "中":
                    continue
                mong = "伏吟" if goc == p else ("反吟" if doi_xung(p) == goc else None)
                co = [t.ten for t in tt[p] if t.doi_tuong == f"{loai}:{x}" and t.ten in ("伏吟", "反吟")]
                assert co == ([mong] if mong else []), (b.cuc.gio, p, x)
            if (o.thien_sao, p) == ("蓬", 9):
                gap.add("蓬9")
                assert tt.co(9, "反吟", "sao:蓬")
            if (o.mon, p) == ("生", 2):
                gap.add("生2")
                assert tt.co(2, "反吟", "mon:生")
            if (o.thien_can, o.dia_can) == ("戊", "辛"):
                gap.add("戊辛")
                assert tt.co(p, "反吟", "can:戊/dia_can:辛") and tt.co(p, "支破", "can:戊/dia_can:辛")
    assert gap == {"蓬9", "生2", "戊辛"}


def test_mp_ld_22_mon_cung():
    gap = set()
    for b, tt in tat_ca():
        for p in range(1, 10):
            mon = b[p].mon
            if (mon, p) == ("开", 3):
                gap.add("迫")
                assert tt.co(3, "迫", "mon:开")
            if mon == "休" and p in (2, 5, 8):
                gap.add(f"制{p}")
                assert tt.co(p, "制", "mon:休")
            if (mon, p) == ("伤", 9):
                gap.add("和")
                assert tt.co(9, "和", "mon:伤")
            if mon == "中":
                assert not any(t.doi_tuong == "mon:中" for t in tt[p])
    assert gap == {"迫", "制2", "制5", "制8", "和"}


# ---------------------------------------------------------------- biến thể V44, V45 và tách hệ
def _dem(ten, v44="a", v45="a"):
    return sum(t.ten == ten for _, tt in tat_ca(v44, v45) for t in tt.tat_ca())


@pytest.mark.slow
def test_v44_b_them_ba_vi_kich_hinh():
    assert _dem("击刑", v44="b") > _dem("击刑")
    for b, tt in tat_ca(v44="b"):
        for p in range(1, 10):
            if (b[p].thien_can, p) in (("己", 8), ("庚", 4), ("癸", 2)):
                assert any(t.ten == "击刑" and t.quy_tac == "L3M-KH-02" for t in tt[p])
                assert not M.trang_thai(b).co(p, "击刑")


def test_v45_b_doi_cung_mo():
    for b, tt in tat_ca(v45="b"):
        for p in range(1, 10):
            if (b[p].thien_can, p) == ("乙", 6):
                assert any(t.ten == "入墓" and t.quy_tac == "L3M-NM-02" for t in tt[p])
            if (b[p].thien_can, p) == ("乙", 2):
                assert not tt.co(2, "入墓", "can:乙")
                assert M.trang_thai(b).co(2, "入墓", "can:乙")


def test_bien_the_tach_theo_he():
    pb = bien_the_cua(PHI_BAN)
    mp = bien_the_cua(PHI_BAN, HE_MINH_PHAP)
    assert "V44" not in pb and "V45" not in pb and "V26" in pb  # JSON Phi Bàn hiện có không đổi
    assert "V44" in mp and "V45" in mp and not {f"V{i}" for i in range(25, 32)} & set(mp)
    for ma in ("V44", "V45"):
        assert all(g.nguon for g in BIEN_THE[ma].gia_tri.values())


def test_bien_the_he_khac_bi_chan():
    b = ban(("阳", 1, "甲子"))
    with pytest.raises(ChuaHoTro):
        CQ.trang_thai(b, None, None, ThamSo(V44="b"))
    with pytest.raises(ChuaHoTro):
        M.trang_thai(b, tham_so=ThamSo(V26="b"))
    CQ.trang_thai(b, None, None, ThamSo(V26="b"))  # đúng hệ thì vẫn chạy
    M.trang_thai(b, tham_so=ThamSo(V44="b"))


# ---------------------------------------------------------------- chặn C2, C6 trước khi tính
def _cam_tinh(monkeypatch):
    def cam(*a, **k):
        raise AssertionError("đã tính khi cấu hình bị cấm")
    for ten in ("_mot_cung", "am_can_chi", "cung_can_thien", "can_gio_thien", "can_khong"):
        monkeypatch.setattr(M, ten, cam)


def _hop_le(ch):
    return (ch.co_che == CoChe.PHI_BAN and ch.tang == TangThoiGian.THOI and ch.phep_dinh_cuc == (PhepDinhCuc.THAO_BO,)
            and ch.he_luan_giai == HeLuanGiai.MINH_PHAP and ch.bo_cach_cuc in (None, HeLuanGiai.MINH_PHAP))


def _moi_cau_hinh():
    phep = [(p,) for p in PhepDinhCuc] + [(PhepDinhCuc.THAO_BO, PhepDinhCuc.TRI_NHUAN)]
    for co, tang, ph, he, bo in itertools.product(CoChe, TangThoiGian, phep, HeLuanGiai, (None, *HeLuanGiai)):
        yield CauHinh(co, tang, ph, he, None, bo)


def test_c6_c2_moi_cau_hinh_khac_bi_chan_truoc_khi_tinh(monkeypatch):
    b = ban(("阳", 1, "甲子"))
    hop_le = [ch for ch in _moi_cau_hinh() if _hop_le(ch)]
    assert len(hop_le) == 2
    _cam_tinh(monkeypatch)
    dem = 0
    for ch in _moi_cau_hinh():
        if _hop_le(ch):
            # ca cố ý sai: cấu hình hợp lệ phải đi vào phần tính, chạm chốt cấm → chốt cấm có tác dụng
            with pytest.raises(AssertionError):
                M.trang_thai(b, cau_hinh=ch)
            continue
        dem += 1
        with pytest.raises(LoiKmdg) as e:
            M.trang_thai(b, cau_hinh=ch)
        sai_he = (ch.he_luan_giai != HeLuanGiai.MINH_PHAP or ch.bo_cach_cuc not in (None, HeLuanGiai.MINH_PHAP)
                  or ch.co_che != CoChe.PHI_BAN)
        if sai_he and ch.tang == TangThoiGian.THOI and ch.phep_dinh_cuc == (PhepDinhCuc.THAO_BO,):
            assert isinstance(e.value, ToHopCam) and e.value.ma in ("C2", "C3", "C6"), ch
        if ch.he_luan_giai == HeLuanGiai.MINH_PHAP and ch.co_che == CoChe.CHUYEN_BAN and ch.tang == TangThoiGian.THOI \
                and ch.phep_dinh_cuc == (PhepDinhCuc.THAO_BO,):
            assert e.value.ma == "C2"
    assert dem == 2 * 4 * 6 * 4 * 5 - 2


def test_c6_cau_hinh_phi_ban_co_bi_chan():
    with pytest.raises(ToHopCam) as e:
        M.trang_thai(ban(("阳", 1, "甲子")), cau_hinh=PHI_BAN_U1B)
    assert e.value.ma == "C6"


def test_c6_ban_khong_phai_phi_ban(monkeypatch):
    _cam_tinh(monkeypatch)
    for b in (lap_chuyen_ban("阳", 1, "甲子"), object()):
        with pytest.raises(ToHopCam) as e:
            M.trang_thai(b)
        assert e.value.ma == "C6"


def test_tru_sai_bao_loi():
    b = ban(("阳", 1, "甲子"))
    for kw in ({"ngay": "甲丑"}, {"thang": "子"}, {"nien_menh": "x"}):
        with pytest.raises(ValueError):
            M.trang_thai(b, **kw)
    with pytest.raises(ValueError):
        M.trang_thai(b).quan_he(0, 1)


# ---------------------------------------------------------------- bổ sung sau phản biện 05/12/2026
# MP-LD tr.pdf 17 bảng 上加下 (bản chữ OCR): 正冲 = 下克上, 背冲 = 上克下. (thiên, địa) -> tên
XUNG_TEN = {("丙", "壬"): "正冲", ("壬", "丙"): "背冲", ("丁", "癸"): "正冲", ("癸", "丁"): "背冲",
            ("乙", "辛"): "正冲", ("辛", "乙"): "背冲"}


def test_hop_xung_trong_cung_theo_bang_mp_ld():
    gap = set()
    for b, tt in tat_ca():
        for p in range(1, 10):
            t, d = b[p].thien_can, b[p].dia_can
            dt = f"can:{t}/dia_can:{d}"
            if (t, d) in XUNG_TEN:
                gap.add((t, d))
                assert [x.ten for x in tt[p] if x.doi_tuong == dt and x.quy_tac == "L3M-XH-02"] == [XUNG_TEN[t, d]]
            if frozenset((t, d)) in M.NGU_HOP:
                gap.add("合")
                assert tt.co(p, "上合" if t in "甲乙丙丁戊" else "下合", dt)
    assert gap == set(XUNG_TEN) | {"合"}


def test_v13_khac_ban_bao_loi():
    b = ban(("阳", 3, "甲戌"))
    with pytest.raises(ValueError):
        M.trang_thai(b, tham_so=ThamSo(V13="b"))
    b2 = lap_ban("阳", 3, "甲戌", ThamSo(V13="b"))
    assert M.trang_thai(b2, tham_so=ThamSo(V13="b")).cung_ten["时干"] == M.cung_can_thien(b2, "戊")
    assert M.trang_thai(b).cung_ten["时干"] == b.cung_can_gio  # V13 a: nghi tuần thủ ở cung can giờ địa bàn


def test_giap_an_gio_giap_va_nam_sinh_giap():
    tt = mot("阴", 4, "甲戌")
    p = tt.cung_ten["时干"]
    assert any("giờ Giáp" in x.ghi_chu and x.doi_tuong.startswith("can:甲/") for x in tt[p])
    # V48 b (mặc định, anh Dũng chốt 07/12/2026; MP-LD tr.pdf 7 「天盘戊字宫，甲年生人亦然」): năm Giáp lấy cung 戊
    tt = mot("阳", 1, "乙丑", nien_menh="甲午")
    p = tt.cung_ten["年命"]
    assert tt.ban[p].thien_can == "戊"
    assert any("năm sinh Giáp" in x.ghi_chu and x.doi_tuong.startswith("can:甲/") for x in tt[p])
    # V48 a: nghi tuần thủ của năm (tuần Giáp Ngọ → Tân); ca cố ý sai của mặc định
    tt = mot("阳", 1, "乙丑", nien_menh="甲午", tham_so=ThamSo(V48="a"))
    p = tt.cung_ten["年命"]
    assert tt.ban[p].thien_can == "辛"
    assert any("năm sinh Giáp" in x.ghi_chu and x.doi_tuong.startswith("can:甲/") for x in tt[p])
    assert not any("Giáp ẩn" in x.ghi_chu for x in mot("阳", 1, "乙丑", nien_menh="乙丑").tat_ca())


def test_dien_khong_va_xung_mo():
    b = ban(("阳", 1, "甲子"))  # tuần Giáp Tý: Tuất Hợi không → cung 6
    assert M.trang_thai(b, ngay="戊辰").co(6, "填空")      # Thìn xung Tuất
    assert not M.trang_thai(b, ngay="甲子").co(6, "填空")
    assert M.trang_thai(b).co(6, "空", "cung")
    gap = 0
    for b, tt in tat_ca():
        for p in range(1, 10):
            for x in tt[p]:
                if x.ten == "入墓":
                    chi = M.XUNG_CHI[M.CHI_MO_CUNG[p]]
                    ngay = next(cc for cc in LUC_THAP if cc[1] == chi)
                    assert M.trang_thai(b, ngay=ngay).co(p, "冲墓", x.doi_tuong)
                    if M.XUNG_CHI[b.cuc.gio[1]] != M.CHI_MO_CUNG[p]:  # giờ không xung mộ thì ngày khác không thoát
                        khac = next(cc for cc in LUC_THAP if cc[1] != chi)
                        assert not M.trang_thai(b, ngay=khac).co(p, "冲墓", x.doi_tuong)
                    else:
                        assert any(y.ten == "冲墓" and "时沖" in y.ghi_chu for y in tt[p])
                    gap += 1
                    break
        if gap >= 30:
            break
    assert gap >= 30


def test_chan_gia_vuong_suy_vi_du():
    tt = mot("阳", 1, "甲子", ngay="己巳", thang="丙寅")
    assert tt.co(4, "真旺")                          # tháng Dần Mộc đương lệnh, chi ngày Tỵ ở cung 4
    assert tt.co(9, "假旺")                          # 相, không có chi lâm
    assert tt.co(2, "真衰") and tt.co(2, "假衰")      # 死 + 月破 (Dần xung Thân); ngày Tỵ Hỏa sinh Thổ
    assert not tt.co(4, "假旺") and not tt.co(9, "真旺")


def test_chan_gia_vuong_suy_dem_1080():
    """Số đo 05/12/2026 (9.720 ô bàn × cung, bộ trụ 0): 假衰 tính cả 休 囚 死 (anh Dũng chốt 05/12/2026)."""
    from collections import Counter
    dem = Counter()
    for i, (b, _) in enumerate(tat_ca()):
        nam, thang, ngay, sinh = tru_cua(i)
        tt = M.trang_thai(b, ngay, thang)
        dem.update(x.ten for p in range(1, 10) for x in tt[p] if x.quy_tac == "L3M-VS-03")
    assert dem == {"真旺": 1080, "假旺": 1620, "真衰": 990, "假衰": 2340}


def test_quan_he_hinh_hop_va_tong():
    tt = mot("阳", 1, "甲子")  # ám: 甲子 癸酉 ở 1, 乙丑 ở 2, 丁卯 ở 4
    q = tt.quan_he(1, 4)
    assert any(x.ten == "刑" and x.lop == "am" and (x.tu, x.den) == (1, 4) for x in q)   # Tý hình Mão
    assert any(x.ten == "刑" and x.lop == "am" and (x.tu, x.den) == (4, 1) for x in q)   # Mão hình Tý
    assert any(x.ten == "破" and x.lop == "am" and "酉–卯" in x.chi_tiet for x in q)
    assert any(x.ten == "合" and x.lop == "am" and x.quy_tac == "L3M-XH-06" for x in tt.quan_he(1, 2))
    assert any(x.ten == "俱比" for x in tt.quan_he(1, 2))     # Mậu–Kỷ cả thiên lẫn địa
    assert not any(x.ten == "俱比" for x in tt.quan_he(1, 3))
    assert tt.quan_he(5, 5)[0].ten == "同宫"


@pytest.mark.slow
def test_quan_he_tong_va_tam_hop_dung_dinh_nghia():
    dem = {"互克": 0, "协生": 0, "三合": 0}
    for b, tt in tat_ca()[:200]:
        for a, c in itertools.combinations(range(1, 10), 2):
            q = tt.quan_he(a, c)
            minh = [x for x in q if x.lop in ("thien-thien", "dia-dia", "thien-dia", "dia-thien")]
            for ten, sk in (("互克", "克"), ("协生", "生")):
                mong = any(x.ten == sk and x.tu == a for x in minh) and any(x.ten == sk and x.tu == c for x in minh)
                # 「或天地並尅 / 並生」 (XY-T tr.pdf 67–68, lượt 5 H1): thiên – thiên và địa – địa cùng một chiều
                mong = mong or any(all(any(x.ten == sk and x.tu == u and x.lop == lop for x in minh) for lop in ("thien-thien", "dia-dia"))
                                   for u in (a, c))
                assert any(x.ten == ten for x in q) == mong
                dem[ten] += mong
            for x in q:
                if x.ten == "三合":
                    dem["三合"] += 1
                    chi_a = M._chi_tang(b, a) if x.lop == "tang" else [cc[1] for cc in tt.am[a]]
                    chi_c = M._chi_tang(b, c) if x.lop == "tang" else [cc[1] for cc in tt.am[c]]
                    assert any(set(bo) <= set(chi_a) | set(chi_c) and set(bo) & set(chi_a) and set(bo) & set(chi_c)
                               for bo in M.TAM_HOP)
    assert all(v > 0 for v in dem.values()), dem


def test_tam_hop_liet_ke_theo_thu_tu_cu():
    """Hai bộ 三合 cùng có giữa hai cung: liệt kê 水 火 金 木 như trước khi gom bảng về co_so (05/12/2026; bảng chung xếp
    申子辰 亥卯未 寅午戌 巳酉丑). Ca do tác tử phản biện Đợt 3 tìm ra: cung 2 tàng 寅午亥卯, cung 3 tàng 戌未."""
    r = [q.chi_tiet[:3] for q in M._chi_quan_he(list("寅午亥卯"), list("戌未"), 2, 3, "tang") if q.ten == "三合"]
    assert r == ["寅午戌", "亥卯未"]

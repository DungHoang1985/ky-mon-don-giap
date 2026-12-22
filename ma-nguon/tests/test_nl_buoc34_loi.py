# -*- coding: utf-8 -*-
"""Bước 3–4 bảng nguyên lý — phần mã đổi lời (anh Dũng chốt 23 điểm theo phương án A, 18/12/2026;
bao-cao/nguyen-ly-3-truc/GIAO_MA_BUOC34.md, căn cứ 04-diem-can-anh-chon.md ở nhánh nl-buoc34-ds).

Mỗi điểm một nhóm test; mỗi phép kiểm có một ca cố ý sai phải trượt (đánh dấu «ca cố ý sai»).
1. A2 (DT-WV-04, DT-ZR-02, DT-ZR-05 — CQ tr.pdf 49)      2. A3 (DT-HH-05 / 06 — CQ tr.pdf 55)
3. C1 (DB-KS «ai là người hỏi» — TKCM tr.pdf 221)          4. C6 (DT-CT-01 + 02 cùng áp — CQ tr.pdf 65)
5. C8 (DB-JS phía khách, dòng L5D-JS-30 — TKCM tr.pdf 382) 6. C3, C7 (tên lời thường)
7. TEN_TA (bảng cuối dòng 13) và L5D-CX-27 「临官」 (dòng 15, TKCM tr.pdf 291).
"""
import csv
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache

import pytest
from conftest import GOC, QUY_TAC

from cong_cu import quet_1080 as Q
from kmdg import l5_duong_ban_dung_than as D
from kmdg import loi_luan as LL
from kmdg import loi_luan_duong_ban as LDB
from kmdg import xuat_json as X
from kmdg.co_so import HANH_CUNG, SINH
from kmdg.duong_ban import luan_doan_muc_tu_thoi_diem
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, luan_doan, vai_cua, xet_cau
from kmdg.l5_yeu_to import NguCanh
from kmdg.loi import ChuaHoTro
from kmdg.nhan_cau_bang import NHAN_CAU, TEN_VAI

TZ = timezone(timedelta(hours=7))
SO_BAN = 240   # bàn đầu của 1.080 bàn quét (bộ trụ 0) dùng trong test nhanh


@lru_cache(maxsize=None)
def ban(i: int):
    """(bàn, (năm, tháng, ngày, ngày sinh), l3, l4) của bàn quét thứ i (bộ trụ 0, như quet_1080)."""
    b = lap_ban(*Q.TAT_CA_BAN[i])
    nam, thang, ngay, sinh = tru = Q.tru_cua(i, 0)
    l3 = trang_thai(b, ngay, thang)
    return b, tru, l3, cach_cuc(b, l3, nam, thang, ngay)


def nc(i: int, mm: str | None = None) -> NguCanh:
    """Ngữ cảnh bàn quét thứ i như quet_1080.ngu_canh (mục có chu_v29 thì đặt V29 theo mục, vd DT-CT 天乙 = can giờ)."""
    b, (nam, thang, ngay, sinh), l3, l4 = ban(i)
    n = NguCanh(b, nam, thang, ngay, Q.nguoi_quet(sinh, b), None, l3, l4, None, frozenset())
    if mm and MUC[mm].chu_v29:
        n.v29 = MUC[mm].chu_v29
    return n


def tt(i: int, mm: str, ma: str) -> str:
    """Trạng thái một câu trên bàn i: 'ap' / 'khong_ap' / 'chua_xet'."""
    m = MUC[mm]
    c = next(c for c in m.cau if c.ma == ma)
    return xet_cau(nc(i, mm), c, vai_cua(m, frozenset()))[0]


def cung(n: NguCanh, yt: str) -> set:
    return {v.cung for v in n.vi_tri(yt)}


def sinh_cung(n: NguCanh, a: str, b: str, quan_he=SINH) -> bool:
    """Đáp án độc lập: có cung của a mà hành cung sinh hành một cung của b (quan_he: bảng hành → hành nó sinh)."""
    return any(quan_he[HANH_CUNG[p]] == HANH_CUNG[q] for p in cung(n, a) for q in cung(n, b))


# ------------------------------------------------------------------ 1. A2 (CQ tr.pdf 49)

def test_a2_cau_da_co_dieu_kien():
    """DT-WV-04, DT-ZR-02 hết ChuaHoTro; DT-ZR-05 (vế phủ định) có mặt; 月建 = cung mang chi tháng (nguyệt kiến, đổi từ can tháng
    18/12/2026 sau kiểm mù), 岁干 = can năm."""
    for mm, ma in (("DT-WV", "DT-WV-04"), ("DT-ZR", "DT-ZR-02"), ("DT-ZR", "DT-ZR-05")):
        c = next(c for c in MUC[mm].cau if c.ma == ma)
        assert c.dk and all(d[0] != "chua_ho_tro" for d in c.dk), ma
    assert MUC["DT-WV"].vai["月建"] == "chi_tru:月"
    assert (MUC["DT-ZR"].vai["月建"], MUC["DT-ZR"].vai["岁干"]) == ("chi_tru:月", "tru:年")
    assert NHAN_CAU["DT-ZR-05"][:3] == ("hung", "chung", "chinh")


def cung_chi_thang(i: int) -> int:
    """Đáp án độc lập: cung cố định của chi tháng (子1 丑寅8 卯3 辰巳4 午9 未申2 酉7 戌亥6; L0-LP-06)."""
    return dict(zip("子丑寅卯辰巳午未申酉戌亥", (1, 8, 8, 3, 4, 4, 9, 2, 2, 7, 6, 6)))[Q.tru_cua(i, 0)[1][1]]


def _sinh_tu(p: int, n: NguCanh, b: str, quan_he=SINH) -> bool:
    return any(quan_he[HANH_CUNG[p]] == HANH_CUNG[q] for q in cung(n, b))


def _wv04_dap_an(i, quan_he=SINH):
    n, p = nc(i), cung_chi_thang(i)
    return _sinh_tu(p, n, "nguoi:日干", quan_he) and _sinh_tu(p, n, "mon:开", quan_he)


def test_a2_wv04_khop_dap_an_doc_lap():
    """「月建来生年命日干及开门者，部臣保举」: cung chi tháng sinh cung 年命日干 VÀ cung cửa Khai (đáp án tính thẳng từ hành cung)."""
    may = [tt(i, "DT-WV", "DT-WV-04") == "ap" for i in range(SO_BAN)]
    dap = [_wv04_dap_an(i) for i in range(SO_BAN)]
    assert may == dap
    assert 0 < sum(may) < SO_BAN    # câu sống, không áp mọi bàn
    # ca cố ý sai: đáp án đọc 「来生」 thành khắc → lệch máy; đọc 月建 là can tháng (cách cũ) → lệch máy
    from kmdg.co_so import KHAC
    assert may != [_wv04_dap_an(i, KHAC) for i in range(SO_BAN)]
    assert may != [sinh_cung(nc(i), "tru:月", "nguoi:日干") and sinh_cung(nc(i), "tru:月", "mon:开") for i in range(SO_BAN)]


def test_a2_zr02_va_zr05_khong_cung_ap():
    """DT-ZR-02 (can năm và cung chi tháng mang thần tốt sinh cửa Khai) và DT-ZR-05 (vượng + cách tốt mà cả hai không sinh) loại
    nhau; DT-ZR-05 chỉ áp khi cả hai không sinh cung cửa Khai."""
    ap02 = ap05 = 0
    for i in range(SO_BAN):
        a, b = tt(i, "DT-ZR", "DT-ZR-02"), tt(i, "DT-ZR", "DT-ZR-05")
        assert not (a == "ap" and b == "ap"), i
        n = nc(i)
        if b == "ap":
            assert not sinh_cung(n, "tru:年", "mon:开") and not _sinh_tu(cung_chi_thang(i), n, "mon:开"), i
        if a == "ap":
            assert sinh_cung(n, "tru:年", "mon:开") and _sinh_tu(cung_chi_thang(i), n, "mon:开"), i
        ap02 += a == "ap"
        ap05 += b == "ap"
    assert ap02 > 0 and ap05 > 0
    # ca cố ý sai: DT-ZR-05 bỏ hai vế 「不来生」 → có bàn cùng áp với DT-ZR-02
    m = MUC["DT-ZR"]
    c02 = next(c for c in m.cau if c.ma == "DT-ZR-02")
    c05 = next(c for c in m.cau if c.ma == "DT-ZR-05")
    sai = replace(c05, dk=c05.dk[:2])
    vai = vai_cua(m, frozenset())
    assert any(xet_cau(nc(i), c02, vai)[0] == "ap" and xet_cau(nc(i), sai, vai)[0] == "ap" for i in range(SO_BAN))


# ------------------------------------------------------------------ 2. A3 (CQ tr.pdf 55)

def test_a3_cua_sinh_sinh_hay_khong_sinh_can_ngay():
    """「再以生门之生我、不生我详之」: đúng một trong DT-HH-05 / 06 áp trên mỗi bàn, khớp đáp án tính thẳng từ hành cung."""
    assert MUC["DT-HH"].vai["生门"] == "mon:生"
    assert NHAN_CAU["DT-HH-05"][0] == "cat" and NHAN_CAU["DT-HH-06"][0] == "trung"   # anh Dũng chốt B 18/12/2026
    so = 0
    for i in range(SO_BAN):
        a, b = tt(i, "DT-HH", "DT-HH-05"), tt(i, "DT-HH", "DT-HH-06")
        dap = sinh_cung(nc(i), "mon:生", "tru:日")
        assert (a == "ap", b == "ap") == (dap, not dap), i
        so += dap
    assert 0 < so < SO_BAN
    # ca cố ý sai: đáp án đảo chiều (日干 sinh 生门) → lệch máy ở ít nhất một bàn
    assert any((tt(i, "DT-HH", "DT-HH-05") == "ap") != sinh_cung(nc(i), "tru:日", "mon:生") for i in range(SO_BAN))


# ------------------------------------------------------------------ 3. C1 (TKCM tr.pdf 221)

def _ks(j: int, **kw):
    t = datetime(2026, 1, 1, tzinfo=TZ) + timedelta(hours=2 * j)
    return luan_doan_muc_tu_thoi_diem(t, "DB-KS", **kw)[1]


def test_c1_danh_muc_ai_hoi():
    """Danh mục DB-KS có `nguoi_hoi` (chính thí sinh = can ngày, mặc định; cha mẹ hỏi = can giờ), mục khác không có khóa."""
    dm = {m["ma"]: m for m in X.muc_chuyen_ban_json()}
    nh = dm["DB-KS"]["nguoi_hoi"]
    assert [c["ma"] for c in nh["chon"]] == ["thi_sinh", "cha_me"]
    assert [c["vai_chon"] for c in nh["chon"]] == [{"考生": ["日干"]}, {"考生": ["时干"]}]
    assert [c["mac_dinh"] for c in nh["chon"]] == [True, False]
    assert "con" in nh["chon"][1]["nhan_nam_sinh"] and "thí sinh" in nh["chon"][1]["nhan_nam_sinh"]
    assert nh["nguon"]["tr_pdf"] == "221"
    assert [k for k, m in dm.items() if "nguoi_hoi" in m] == ["DB-KS"]
    m = D.MUC["DB-KS"]
    for c in nh["chon"]:   # mỗi lựa chọn là vai_chon máy nhận
        vai_cua_db = D.vai_cua(m, {k: tuple(v) for k, v in c["vai_chon"].items()})
        assert vai_cua_db["考生"] == tuple(c["vai_chon"]["考生"])
    assert tuple(nh["chon"][0]["vai_chon"]["考生"]) == m.vai["考生"]   # lựa chọn mặc định = vai mặc định của mục
    # ca cố ý sai: lựa chọn ngoài vai_chon của mục → máy từ chối
    with pytest.raises(ChuaHoTro):
        D.vai_cua(m, {"考生": ("月干",)})


def test_c1_mac_dinh_y_nhu_cu_cha_me_doi_ten():
    """Không chọn = chính thí sinh hỏi (y hệt chọn can ngày); cha mẹ hỏi → thí sinh tên «con (thí sinh)», không là «bạn»."""
    for j in range(6):
        mac = _ks(j)
        ts = _ks(j, vai_chon={"考生": ["日干"]})
        assert mac.loi_luan == ts.loi_luan
    m = D.MUC["DB-KS"]
    assert LDB.ten_vai(m, {"考生": ("时干",)}, "考生") == "con (thí sinh)"
    assert not LL.la_ta("con (thí sinh)")
    assert "con" in LDB.ten_nam_sinh(m, {"考生": ("时干",)})
    thay = False
    for j in range(12):
        cm = _ks(j, vai_chon={"考生": ["时干"]}).loi_luan
        loi = " ".join(y["loi"] for y in cm["vi_sao"]) + " ".join(cm["ket_qua"])
        assert "phần của bạn (thí sinh)" not in loi and "Hoàn cảnh chung của bạn" not in " ".join(cm["ket_qua"])
        thay |= "phần của con (thí sinh)" in loi
    assert thay
    # ca cố ý sai: chính thí sinh hỏi vẫn là «bạn (thí sinh)»
    assert LDB.ten_vai(m, {"考生": ("日干",)}, "考生") == "bạn (thí sinh)"


# ------------------------------------------------------------------ 4. C6 (CQ tr.pdf 65)

@lru_cache(maxsize=None)
def _ban_ct():
    """(bàn có cả DT-CT-01 lẫn 02 áp, bàn chỉ một trong hai áp) trong 1.080 bàn quét."""
    ca, mot = None, None
    for i in range(Q.TONG_BAN):
        a, b = tt(i, "DT-CT", "DT-CT-01") == "ap", tt(i, "DT-CT", "DT-CT-02") == "ap"
        if a and b and ca is None:
            ca = i
        if a != b and mot is None:
            mot = i
        if ca is not None and mot is not None:
            return ca, mot
    raise AssertionError("không tìm được bàn")


def _ll_ct(i):
    b, (nam, thang, ngay, sinh), l3, l4 = ban(i)
    return luan_doan(b, "DT-CT", nam, thang, ngay, Q.nguoi_quet(sinh, b), l3=l3, l4=l4).loi_luan


def test_c6_hai_dau_hieu_trai_chieu():
    """Hai câu «đòi chậm» và «đòi gấp» cùng áp: Kết quả nói hai dấu hiệu trái chiều, chưa kết luận; Vì sao đủ hai câu."""
    ca, mot = _ban_ct()
    loi = LL.CAP_TRAI_CHIEU[("DT-CT-01", "DT-CT-02")]
    ll = _ll_ct(ca)
    kq = " ".join(ll["ket_qua"])
    assert loi.rstrip(".") in kq and "chưa kết luận" in kq
    assert "Sách ghi" not in kq   # câu «Sách ghi: …» của hai câu mô tả được thay, không lặp
    ma = [y["ma"] for y in ll["vi_sao"]]
    assert "DT-CT-01" in ma and "DT-CT-02" in ma and "LL-KA-04" in ma
    # ca cố ý sai: bàn chỉ một câu áp → không có câu trái chiều
    assert loi.rstrip(".") not in " ".join(_ll_ct(mot)["ket_qua"])


def test_c6_tat_co_che_thi_ve_cau_cu(monkeypatch):
    """Ca cố ý sai của cơ chế: bỏ CAP_TRAI_CHIEU → Kết quả quay về «Sách ghi: …» (cách cũ), không còn câu trái chiều."""
    ca, _ = _ban_ct()
    monkeypatch.setattr(LL, "CAP_TRAI_CHIEU", {})
    kq = " ".join(_ll_ct(ca)["ket_qua"])
    assert "chưa kết luận việc bị đòi gấp hay chậm" not in kq


# ------------------------------------------------------------------ 5. C8 (TKCM tr.pdf 382)

def _js(j, vai_ta):
    t = datetime(2026, 1, 1, tzinfo=TZ) + timedelta(hours=2 * j)
    return luan_doan_muc_tu_thoi_diem(t, "DB-JS", vai_ta=vai_ta)[1]


def test_c8_chu_thich_phia_khach(monkeypatch):
    """Phía khách: dòng L5D-JS-30 có chú thích «coi can ngày là phe bạn…»; phía chủ / không chọn: không có; kết luận không đổi."""
    chu = LDB.CHU_XEM_PHIA[("DB-JS", "L5D-JS-30", "客")]
    co = []
    for j in range(4):
        k = _js(j, "客")
        assert next(x for x in k.xem if x.ma == "L5D-JS-30").ghi_chu == chu
        co.append(k.loi_luan)
        for vt in ("主", None):   # ca cố ý sai: phía chủ / không chọn mà có chú thích là sai
            assert chu not in next(x for x in _js(j, vt).xem if x.ma == "L5D-JS-30").ghi_chu
    monkeypatch.setattr(LDB, "CHU_XEM_PHIA", {})
    assert [_js(j, "客").loi_luan for j in range(4)] == co   # bỏ chú thích → lời luận y hệt (C8 chỉ thêm chú thích)
    assert all(chu not in next(x for x in _js(j, "客").xem if x.ma == "L5D-JS-30").ghi_chu for j in range(4))


def test_c8_json_co_chu_thich():
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-03-05T10:00:00+07:00", "DB-JS", vai_ta="客")
    x = next(x for x in r["muc"]["xem"] if x["ma"] == "L5D-JS-30")
    assert "phe bạn" in x["ghi_chu"] and "bên chủ" in x["ghi_chu"]


# ------------------------------------------------------------------ 6. C3, C7 (tên lời thường)

def test_c3_c7_ten_moi():
    moi = {("DT-YS", "地星"): "thân mẹ", ("DT-DF", "处"): "người được xin (theo hướng nơi ở)",
           ("DT-YQ", "本宫"): "cung của việc", ("DT-WV", "月建"): "quan bộ (tháng — nguyệt kiến)", ("DT-ZR", "月建"): "quan bộ (tháng — nguyệt kiến)",
           ("DT-ZR", "岁干"): "can năm", ("DT-HH", "生门"): "nguồn lợi (cửa Sinh)"}
    for k, v in moi.items():
        assert TEN_VAI[k] == v, k
    # ca cố ý sai: tên cũ không còn
    assert {"mẹ và thai", "nơi đến xin", "hướng làm việc"}.isdisjoint(
        {TEN_VAI[k] for k in (("DT-YS", "地星"), ("DT-DF", "处"), ("DT-YQ", "本宫"))})
    # vai nào của mục cũng có tên lời thường (vai mới A2, A3 không thiếu tên)
    for mm in ("DT-WV", "DT-ZR", "DT-HH"):
        assert all((mm, v) in TEN_VAI for v in MUC[mm].vai), mm


# ------------------------------------------------------------------ 7. TEN_TA và L5D-CX-27

def test_ten_ta_noi_moi_ten_ban():
    """Mọi tên «bạn (…)» trong ten_vai_loi_thuong.csv là chính người hỏi (TEN_TA), gồm DT-SU «bạn (người nghỉ trọ)»."""
    with open(QUY_TAC / "ten_vai_loi_thuong.csv", encoding="utf-8") as f:
        ten = {r["ten"] for r in csv.DictReader(f)}
    can = {t for t in ten if t == "bạn" or t.startswith("bạn (") or t.endswith("(bạn)")}
    assert can <= LL.TEN_TA
    assert {"bạn (người nghỉ trọ)", "bạn (người đuổi theo)", "bạn (thí sinh)", "bạn (bên bán)"} <= LL.TEN_TA
    assert LL.la_ta(LL._ten_vai("DT-SU", "时"))
    # ca cố ý sai: tên có chữ «bạn» mà không phải người hỏi
    assert {"bạn hùn vốn", "phe bạn", "năm sinh của bạn"}.isdisjoint(LL.TEN_TA)


def test_cx27_chu_lam_quan_theo_anh():
    """L5D-CX-27 chép 「临官」 như ảnh TKCM tr.pdf 291 [in 271] (trước 18/12/2026 chép nhầm 「临宫」)."""
    x = next(x for x in D.MUC["DB-CX"].xem if x.ma == "L5D-CX-27")
    assert "看其临官状态" in x.ten
    with open(QUY_TAC / "quy_tac_L5.csv", encoding="utf-8") as f:
        dong = next(r for r in csv.DictReader(f) if r["ma"] == "L5D-CX-27")
    assert "临官" in dong["noi_dung"] and "临宫" not in dong["noi_dung"]


def test_cx27_chu_lam_quan_trong_ban_chu_sach():
    """Bản chữ sách cũng mang 「临官」 (tách khỏi ca trên: chỉ ca này cần văn bản sách, bỏ qua ở CI bản công khai)."""
    van = (GOC / "van-ban-sach" / "TKCM" / "TKCM.md").read_text(encoding="utf-8")
    assert "看其临官状态" in van
    # ca cố ý sai: chữ cũ không có trong bản chữ sách
    assert "看其临宫状态" not in van


def test_a2_zr05_thang_zr01(monkeypatch):
    """Anh Dũng chốt A (18/12/2026): DT-ZR-01 「必升」 và DT-ZR-05 「亦不升也」 cùng áp thì DT-ZR-05 thắng (L5-QU-15)."""
    import kmdg.l5_dung_than.muc_l5a as L5A
    assert L5A.CAP_ZR_01_05 == "uu_tien"
    assert [(a, b) for a, b, _ in MUC["DT-ZR"].uu_tien] == [("DT-ZR-05", "DT-ZR-01")]
    i = next(i for i in range(Q.TONG_BAN)
             if tt(i, "DT-ZR", "DT-ZR-01") == "ap" and tt(i, "DT-ZR", "DT-ZR-05") == "ap")
    b, (nam, thang, ngay, sinh), l3, l4 = ban(i)

    def chay():
        kq = luan_doan(b, "DT-ZR", nam, thang, ngay, Q.nguoi_quet(sinh, b), l3=l3, l4=l4)
        return {c.ma for c in kq.ap}, kq.loi_luan["nghieng"]
    ap, ng = chay()
    assert "DT-ZR-05" in ap and "DT-ZR-01" not in ap and ng == "xau"
    # ca cố ý sai: bỏ ưu tiên → hai câu cùng áp, lời luận «lẫn» (không còn «xấu»)
    monkeypatch.setitem(MUC, "DT-ZR", replace(MUC["DT-ZR"], uu_tien=()))
    ap, ng = chay()
    assert {"DT-ZR-01", "DT-ZR-05"} <= ap and ng == "lan"


# ------------------------------------------------------------------ A2: lời Việt của 月建 nói chi tháng (Codex vòng 1, VỪA 1)

def _chuoi(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _chuoi(v)
    elif isinstance(x, list):
        for v in x:
            yield from _chuoi(v)


def _loi_zr05_xuat_ra() -> list:
    """Lời người dùng đọc ở một bàn DT-ZR-05 áp: mọi dòng loi_luan + phần dịch câu sách (trong “…” đầu bản dịch ghi chú) của các câu
    có 月建 (DT-ZR-02, DT-ZR-05). Không lấy phần ghi chú kỹ thuật sau dấu “:” (có ghi lịch sử «đổi từ can tháng»)."""
    from kmdg.ten_viet import them_viet, viet
    i = next(i for i in range(SO_BAN) if tt(i, "DT-ZR", "DT-ZR-05") == "ap")
    b, (nam, thang, ngay, sinh), l3, l4 = ban(i)
    j = them_viet(X.luan_doan_json(luan_doan(b, "DT-ZR", nam, thang, ngay, Q.nguoi_quet(sinh, b), l3=l3, l4=l4)))
    ra = list(_chuoi(j["loi_luan"]))
    for c in j["ap"] + j["khong_ap"] + j["chua_xet"]:
        if c["ma"] in ("DT-ZR-02", "DT-ZR-05"):
            g = viet(c["ghi_chu_ky_thuat"])          # bản dịch của ghi chú (không còn xuất ở ghi_chu_viet từ 22/12/2026)
            ra.append(g[:g.index("”")] if g.startswith("“") and "”" in g else g)
    return ra


def _sai_chi_thang(loi: list, bang: dict) -> list:
    """Chỗ nói 月建 là «can tháng» (月建 = nguyệt kiến = CHI tháng, Thủy Còi quyết 18/12/2026; 月干 mới là can tháng)."""
    sai = [f"lời: {s[:80]}" for s in loi if "can tháng" in s]
    if not any("chi tháng" in s for s in loi):
        sai.append("lời không nói chi tháng")
    sai += [f"bảng dịch: {k}" for k, v in bang.items() if "月建" in k and "月干" not in k and "can tháng" in v]
    sai += [f"nhãn: {m}" for m in ("DT-WV-04", "DT-ZR-02", "DT-ZR-05") if "can tháng" in NHAN_CAU[m][3]]
    return sai


def test_a2_loi_viet_nguyet_kien_la_chi_thang(monkeypatch):
    """Nhãn DT-ZR-05 và bản dịch các câu có 月建 nói chi tháng (nguyệt kiến), không nói can tháng; 月干 vẫn là can tháng."""
    from kmdg.viet_bang import BANG
    assert _sai_chi_thang(_loi_zr05_xuat_ra(), BANG) == []
    assert "can tháng" in BANG["月干来克，部臣奏参"]   # 月干 giữ can tháng
    # ca cố ý sai 1: nhãn DT-ZR-05 đổi chi → can tháng → lời luận nói can tháng, máy bắt
    nh = NHAN_CAU["DT-ZR-05"]
    monkeypatch.setitem(NHAN_CAU, "DT-ZR-05", (*nh[:3], nh[3].replace("chi tháng", "can tháng"), *nh[4:]))
    assert any(s.startswith("lời:") for s in _sai_chi_thang(_loi_zr05_xuat_ra(), BANG))
    assert "nhãn: DT-ZR-05" in _sai_chi_thang([], BANG)
    monkeypatch.undo()
    # ca cố ý sai 2: một bản dịch 月建 đổi chi → can tháng → phần dịch câu sách xuất ra nói can tháng, máy bắt
    from kmdg import ten_viet as TV
    k = "及旺相吉格而岁干、月建不来生，亦不升也"
    gia = dict(TV.bang()) | {k: BANG[k].replace("nguyệt kiến (chi tháng)", "can tháng")}
    try:
        TV.dat_lai_bang(gia)
        sai = _sai_chi_thang(_loi_zr05_xuat_ra(), gia)
    finally:
        TV.dat_lai_bang(None)
    assert f"bảng dịch: {k}" in sai and any(s.startswith("lời:") for s in sai)

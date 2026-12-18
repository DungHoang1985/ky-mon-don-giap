# -*- coding: utf-8 -*-
"""LL-5 Minh Pháp: lời luận + gợi ý hướng (kmdg/loi_luan_minh_phap.py). Tiêu chí bao-cao/luot-ll5/TIEU_CHI.md (E1–E13). Ca viết
tay đáp án trước khi chạy (M1–M6) lấy từ ví dụ người giảng MP-TXL (du-lieu-kiem-thu/MP_dap_an.csv) và chữ sách Xu Yếu XY-H tr.pdf
63. Mỗi phép kiểm mới có ca cố ý sai phải trượt."""
import json
from dataclasses import replace

import pytest

from conftest import doc_csv
from kmdg import l5_minh_phap_dung_than as D
from kmdg import loi_luan as LL
from kmdg import loi_luan_minh_phap as LMP
from kmdg import xuat_json as X
from kmdg.bien_the import ThamSo
from kmdg.co_so import LUC_THAP
from kmdg.goi_y_huong import kiem_goi_y_huong
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
from kmdg.l3_minh_phap import trang_thai
from kmdg.l4_minh_phap import cach_cuc
from kmdg.loi_luan import kiem_loi_luan
from kmdg.nhan_cau_bang import CHE_DO_HUONG, CHUA_CHAC

BAN_VD = {r["ma"]: r for r in doc_csv("MP_ban_vi_du.csv")}
T = "2026-12-08T17:45:00+07:00"


def cc_ban(k, phep="鸣法", nien_menh=None, thang=None):
    ts = ThamSo(**PHEP[phep])
    return cach_cuc(trang_thai(lap_ban_minh_phap(*k, ts).ban, None, thang, nien_menh, ts))


def luan_vd(ma, muc, nien_menh=None, thang=None, **kw):
    v = BAN_VD[ma]
    cc = cc_ban((v["don"], int(v["cuc"]), v["gio"]), v["phep"], nien_menh, thang)
    ldm = D.luan_doan_muc(cc, muc, None, kw.get("cung_phuong"))
    return cc, LMP.gan_loi_luan(cc, ldm, kw.get("vai_ta"), True, kw.get("cung_phuong"))


def ung_ky(ldm) -> list:
    return [y["loi"] for y in ldm.loi_luan["vi_sao"] if y["ma"] == "L5M-DT-46"]


# ---------- E3: ca viết tay (TIEU_CHI.md, Minh Pháp) ----------
def test_m1_bat_nguoi_ung_dinh():
    """MP-DA-014 (MP-TXL tr.pdf 11): 伤门 坐下丁奇 → ngày 丁未."""
    _, x = luan_vd("MP-TXL-10", "MP-BN", nien_menh="庚申")
    assert any("can Đinh" in s for s in ung_ky(x))


def test_m2_cau_tai_ung_quy():
    """MP-DA-058 (MP-TXL tr.pdf 100): 生门 地盘癸仪 → ngày 癸丑. B2(i): câu ứng kỳ vẫn có trong x.cau, nhưng vì nghieng='lan' nên
    không phát dòng L5M-DT-46 ở loi_luan.vi_sao."""
    _, x = luan_vd("MP-TXL-100", "MP-QC", nien_menh="戊辰", thang="庚午")
    assert any(c.cau == "L5M-DT-46:应期" and c.ky == ("癸",) for c in x.cau)
    assert x.loi_luan["nghieng"] == "lan" and ung_ky(x) == []


def test_m3_tim_nguoi_bo_di_dong_nam():
    """MP-DA-036 (MP-TXL tr.pdf 50): 六合 值巽宫 → phương tìm người bỏ đi = Đông Nam (Tốn)."""
    _, x = luan_vd("MP-TXL-50", "MP-TW")
    ps = x.goi_y_huong["phuong_sach"]
    assert [e["cung"] for e in ps if e["ma"] == "L5M-DT-11"] == [4]
    assert any("Đông Nam (Tốn)" in s for s in x.loi_luan["ket_qua"])


def _ban_menh(p_menh: int):
    """Một bàn mẫu có cung năm mệnh = p_menh (năm mệnh tìm qua can thiên bàn)."""
    for g in LUC_THAP[::7]:
        for nm in ("甲子", "乙丑", "丙寅", "丁卯", "戊辰", "己巳", "庚午", "辛未", "壬申", "癸酉"):
            cc = cc_ban(("阳", 3, g), "鸣法", nm)
            if cc.trang_thai.cung_ten.get("年命") == p_menh:
                return cc
    raise AssertionError("không có bàn")


def test_m4_phep_xuat_hanh_xu_yeu():
    """XY-H tr.pdf 63 「大抵以生扶我者爲吉，尅泄我者爲否」, cung mệnh 3 (Mộc): 1, 4 thuận (hoặc lẫn nếu bị chặn); 6, 7, 9 không thuận;
    2, 8 (mệnh khắc — sách không nói) chưa rõ. Bảng viết tay, không lấy từ mã."""
    cc = _ban_menh(3)
    ldm = D.luan_doan_muc(cc, "MP-QC", None, None)
    gy = LMP.gan_loi_luan(cc, ldm).goi_y_huong
    xep = {h["cung"]: h["xep"] for h in gy["huong"]}
    assert xep[1] in ("nen", "trung") and xep[4] in ("nen", "trung")
    assert xep[6] == xep[7] == xep[9] == "khong_thuan"
    assert xep[2] == xep[8] == "chua_ro"
    for p in (1, 4):
        assert (xep[p] == "trung") == bool(LMP.ly_do_chan_mp(cc, p)[0])


def test_m4_ca_co_y_sai(monkeypatch):
    """Ca cố ý sai: đọc 「泄」 thành tốt (mệnh sinh hướng → nen) → hướng 9 không còn không thuận."""
    cc = _ban_menh(3)
    monkeypatch.setitem(LMP.XEP_XUAT_HANH, "被生", ("nen", "x"))
    gy = LMP.gan_loi_luan(cc, D.luan_doan_muc(cc, "MP-QC", None, None)).goi_y_huong
    assert {h["cung"]: h["xep"] for h in gy["huong"]}[9] != "khong_thuan"


def test_m5_chua_nhap_nam_sinh():
    cc = cc_ban(("阳", 3, "甲子"))
    x = LMP.gan_loi_luan(cc, D.luan_doan_muc(cc, "MP-QC", None, None))
    assert {h["xep"] for h in x.goi_y_huong["huong"]} == {"chua_ro"}
    s = " ".join(x.loi_luan["ket_qua"])
    assert "nhập năm sinh" in s and "không có hướng nào" not in s
    assert "nien_menh" in {c["khoa"] for c in x.loi_luan["can_nhap_them"]}


def test_m6_nguoi_kia_den_khong_goi_y_huong():
    j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-LR", nien_menh="甲子", cung_phuong=3)
    assert j["luan_doan"]["goi_y_huong"] is None
    dm = {m["ma"]: m for m in X.muc_minh_phap_json()}
    assert dm["MP-LR"]["che_do_huong"] == "khong" and dm["MP-LR"]["can_nhap_huong"] is True
    assert {ma for ma, m in dm.items() if m["can_nhap_huong"]} == {"MP-LR"}
    assert {ma for ma, m in dm.items() if m["can_nhap_vai_ta"]} == {"MP-TT"}


# ---------- E1, E4 ----------
def test_e1_ket_qua_cu_khong_doi():
    cc = cc_ban(("阴", 7, "丙寅"), nien_menh="庚午")
    goc = D.luan_doan_muc(cc, "MP-QC", None, None)
    moi = LMP.gan_loi_luan(cc, goc)
    assert replace(moi, loi_luan=None, goi_y_huong=None) == goc
    assert LMP.gan_loi_luan(cc, goc, goi_y_huong=False).goi_y_huong is None
    j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-QC", goi_y_huong=False)
    assert j["luan_doan"]["goi_y_huong"] is None and set(j) == {"ban", "muc", "luan_doan"}
    assert "loi_luan" not in json.dumps(j["muc"]) and "loi_luan" not in json.dumps(j["ban"])


def test_chua_chac_khong_len_tang_1():
    """Câu chưa chắc (89 khóa Minh Pháp) không lên tầng 1 / nghiêng; tầng 2 ghi "chưa chắc"."""
    gap = 0
    for g in LUC_THAP[::7]:
        for nm in ("甲子", "丁卯", "庚午"):
            cc = cc_ban(("阳", 5, g), nien_menh=nm)
            for ma in ("MP-QT", "MP-KS", "MP-HY", "MP-MS"):
                ldm = D.luan_doan_muc(cc, ma, None, None)
                x = LMP.gan_loi_luan(cc, ldm)
                if any(c.cau in CHUA_CHAC for c in ldm.cau):
                    gap += 1
                    ap = [c for c in ldm.cau if c.cau not in CHUA_CHAC and c.cau in LMP.NHAN_CAU
                          and LMP.NHAN_CAU[c.cau][0] in ("cat", "hung", "hon_hop")]
                    if not ap:
                        assert x.loi_luan["nghieng"] == "chua_ro"
                    assert any("chưa chắc" in y["loi"] for y in x.loi_luan["vi_sao"])
    assert gap


def test_khong_dau_vao_sai():
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-TT", vai_ta="ta")
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-TT", goi_y_huong="co")


# ---------- E2: quét toàn danh mục ----------
@pytest.mark.parametrize("ma", list(D.MUC))
def test_e2_quet_moi_muc(ma):
    for t, nm in ((T, None), ("2025-03-14T09:10:00+07:00", "丁卯"), ("2024-07-02T23:30:00+07:00", "庚午")):
        kw = {"nien_menh": nm}
        if ma == "MP-LR":
            kw["cung_phuong"] = 7
        j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=t, muc=ma, **kw)["luan_doan"]
        loi = kiem_loi_luan(j["loi_luan"]) + kiem_goi_y_huong(j["goi_y_huong"], CHE_DO_HUONG.get(ma, "khong"))
        assert loi == [], (ma, t, loi[:3])


def test_e2_ca_co_y_sai():
    j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-QC", nien_menh="甲子")["luan_doan"]
    ll = j["loi_luan"]
    for sua in (lambda x: x["ket_qua"].__setitem__(0, "生门 ở cung:1"), lambda x: x["vi_sao"][0].__setitem__("nguon", {})):
        hong = json.loads(json.dumps(ll))
        sua(hong)
        assert kiem_loi_luan(hong)


# ---------- chặn, phương sách, câu chưa xét ghép ----------
def test_chan_chi_khong_vong_va_mon_bi_khac(monkeypatch):
    """Hướng `nen` không còn Không vong / cửa bị cung khắc (LL-HG-03). Ca cố ý sai: tắt chặn → có hướng nen phạm."""
    def pham():
        n = 0
        for g in LUC_THAP[::5]:
            cc = cc_ban(("阴", 2, g), nien_menh="丙寅")
            gy = LMP.gan_loi_luan(cc, D.luan_doan_muc(cc, "MP-QC", None, None)).goi_y_huong
            n += sum(1 for h in gy["huong"] if h["xep"] == "nen" and goc(cc, h["cung"])[0])
        return n
    goc = LMP.ly_do_chan_mp
    assert pham() == 0
    monkeypatch.setattr(LMP, "ly_do_chan_mp", lambda cc, p: ([], set()))
    assert pham() > 0


def test_cau_chua_xet_nhan_gop(monkeypatch):
    """Câu chưa xét theo mã quy tắc: nhãn gộp chỉ từ khóa chắc chắn (tốt lẫn xấu → hai vế); lời trung tính theo loại thiếu, không
    liệt kê kết cục (kiểm toán điểm 7, 9); mã không có nhãn → câu phụ. Ca cố ý sai: coi khóa chưa chắc là chắc → nhãn đổi."""
    x = LMP._nhan_gop("L5M-DT-01", "cần năm sinh người hỏi (nien_menh)")
    assert x.nhan_cau[0] == "hon_hop" and x.nhan_cau[2] == "chinh" and x.nhan_cau[3] == LMP.LOI_THIEU["nien_menh"]
    y = LMP._nhan_gop("L5M-TT-01", "三傳 chưa hỗ trợ")
    assert y.nhan_cau[2] == "phu" and y.nhan_cau[3] == LMP.LOI_THIEU[None]
    # mã giả có một khóa chắc (tốt, phụ) và một khóa chưa chắc (xấu, chính): nhãn gộp chỉ lấy khóa chắc
    monkeypatch.setitem(LMP.CAU, "L5M-GIA-01", ("a", "b"))
    monkeypatch.setitem(LMP.NHAN_CAU, "L5M-GIA-01:a", ("cat", "chung", "phu", "x"))
    monkeypatch.setitem(LMP.NHAN_CAU, "L5M-GIA-01:b", ("hung", "chung", "chinh", "y"))
    monkeypatch.setattr(LMP, "CHUA_CHAC", frozenset({"L5M-GIA-01:b"}))
    assert LMP._nhan_gop("L5M-GIA-01", "nien_menh").nhan_cau[:3] == ("cat", "chung", "phu")
    monkeypatch.setattr(LMP, "CHUA_CHAC", frozenset())   # ca cố ý sai: khóa chưa chắc lọt vào → hai vế, câu chính
    assert LMP._nhan_gop("L5M-GIA-01", "nien_menh").nhan_cau[:3] == ("hon_hop", "chung", "chinh")


def test_the_cua_ban_la_cung_nam_menh(monkeypatch):
    """Minh Pháp lấy cung năm mệnh làm "ta": có năm sinh thì tầng 1 có thế của chính bạn, tầng 2 có ý thế của "bạn"; không có năm
    sinh thì không. Ca cố ý sai: không coi cung mệnh là ta → mất câu tầng 1."""
    cc = cc_ban(("阳", 3, "甲子"), nien_menh="丙寅", thang="庚午")   # có tháng: cung mệnh có vượng suy
    x = LMP.gan_loi_luan(cc, D.luan_doan_muc(cc, "MP-QC", None, None))
    ta = next(t for t in LMP.the_cung_mp(cc, LMP.MUC["MP-QC"], D.luan_doan_muc(cc, "MP-QC", None, None), LMP.menh_cua(cc))
              if t["la_ta"])
    co = any(s.startswith("Hoàn cảnh chung của bạn") for s in x.loi_luan["ket_qua"])
    # SD-4 câu 2 A (17/12/2026): chỉ lên tầng 1 khi cùng chiều kết luận hoặc sách không kết luận
    assert co == LL.cung_chieu_the(x.loi_luan["nghieng"], ta["diem"]) or len(x.loi_luan["ket_qua"]) == 4
    assert any("Tóm lại phần của bạn" in y["loi"] for y in x.loi_luan["vi_sao"])
    cc0 = cc_ban(("阳", 3, "甲子"), thang="庚午")
    x0 = LMP.gan_loi_luan(cc0, D.luan_doan_muc(cc0, "MP-QC", None, None))
    assert not any("Tóm lại phần của bạn" in y["loi"] for y in x0.loi_luan["vi_sao"])
    goc = LMP.the_cung_mp
    monkeypatch.setattr(LMP, "the_cung_mp", lambda *a: [dict(t, la_ta=False) for t in goc(*a)])
    x2 = LMP.gan_loi_luan(cc, D.luan_doan_muc(cc, "MP-QC", None, None))
    assert not any("chính bạn" in s for s in x2.loi_luan["ket_qua"])


def _loi_trang_in(hang: list) -> list:
    """Dòng quy tắc có trang in âm, hoặc trang in Xu Yếu XY-H lệch lớp chữ (tr.pdf 17–40 → +23; ngoài khoảng: không in số)."""
    import re
    ra = []
    for r in hang:
        t = r["trang_in"]
        if re.search(r"(^|–)-\d", t):
            ra.append((r["ma"], t))
        elif r["sach"] == "XY-H":
            ps = [int(x) for x in re.findall(r"\d+", r["vi_tri"])]
            mong = ("–".join(str(x + 23) for x in dict.fromkeys(ps)) if all(17 <= x <= 40 for x in ps)
                    else f"không in số (theo {r['vi_tri']})")
            if t != mong:
                ra.append((r["ma"], t, mong))
    return ra


def test_trang_in_khong_am_va_xu_yeu_khop_lop_chu():
    """LL-5 (người đọc thử thấy "tr. -2"): công thức cũ trừ 23 thay vì cộng → mọi dòng L5M-ZS sai trang in. Ca cố ý sai: công thức
    cũ phải bị bắt."""
    import csv
    from conftest import QUY_TAC
    hang = []
    for ten in ("quy_tac_L0_L2.csv", "quy_tac_L3.csv", "quy_tac_L4.csv", "quy_tac_L5.csv"):
        p = QUY_TAC / ten
        if p.exists():
            hang += list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    assert hang and _loi_trang_in(hang) == []
    sai = [dict(r, trang_in=str(int(r["vi_tri"].split()[-1].split("–")[0]) - 23)) for r in hang
           if r["sach"] == "XY-H" and r["ma"] == "L5M-ZS-03"]
    assert _loi_trang_in(sai)


# ---------- sau kiểm toán Gemini (bao-cao/kiem-toan-ai/2026-12-10-ll5-minh-phap/XU-LY.md) ----------
def test_kt1_che_do_va_co_nam_sinh():
    """Điểm 1, 23: tìm đồ, gia súc lạc, đánh thành không mượn phép xuất hành; việc xuat_hanh có cờ cần năm sinh cho ô nhập."""
    assert CHE_DO_HUONG["MP-XW"] == CHE_DO_HUONG["XY-ZT"] == CHE_DO_HUONG["MP-GC"] == "khong"
    dm = {m["ma"]: m for m in X.muc_minh_phap_json()}
    assert all(m["can_nhap_nam_sinh"] for m in dm.values() if m["che_do_huong"] == "xuat_hanh")
    j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-QC", nien_menh="甲子")["luan_doan"]
    assert any("Kỳ Môn Xu Yếu" in s for s in j["loi_luan"]["ket_qua"])


def test_kt6_diem_huong_theo_bac():
    """Điểm 6: điểm hướng lẫn tốt xấu không thấp hơn hướng không thuận chỉ vì thang điểm (thế cung ±2 tối đa)."""
    assert LMP.DIEM_XH["nen"] > LMP.DIEM_XH["trung"] > LMP.DIEM_XH[None] > LMP.DIEM_XH["khong_thuan"]


def test_kt10_the_cung_chi_theo_sach_chu_dao():
    """Điểm 10: thế cung không chấm cách của bảng người giảng (遍干 / 周游): mọi ý thế cung là L3M-VS-02 hoặc L3M-TK-01."""
    for g in LUC_THAP[::9]:
        cc = cc_ban(("阴", 4, g), nien_menh="丁卯", thang="庚午")
        x = LMP.gan_loi_luan(cc, D.luan_doan_muc(cc, "MP-QC", None, None))
        assert {y["ma"] for y in x.loi_luan["vi_sao"] if y["loai"] == "bo_tro"} <= {"L3M-VS-02", "L3M-TK-01"}


def test_kt11_nam_menh_chi_o_viec_xet_theo_menh():
    """Điểm 11: việc không xét theo năm mệnh (MP-HS giá cả) có năm sinh vẫn không có "thế của chính bạn"; MP-TT phía bạn chọn là bạn."""
    j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="MP-HS", nien_menh="甲子")["luan_doan"]["loi_luan"]
    assert not any("chính bạn" in s for s in j["ket_qua"])
    assert not LMP.MUC["MP-TT"].can_menh
    cc = cc_ban(("阳", 6, "庚午"), thang="庚午")
    the = LMP.the_cung_mp(cc, LMP.MUC["MP-TT"], D.luan_doan_muc(cc, "MP-TT", None, None), None, "客")
    assert [t["vai"] for t in the if t["la_ta"]] in ([], ["被告 (客)"])


def test_kt13_xy_hn_khong_chi_phuong_tinh():
    """Điểm 13: XY-HN không liệt kê cung theo ngũ hành tĩnh (không đọc bàn) — chưa chỉ phương, nói rõ lý do."""
    j = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc="XY-HN", nien_menh="甲子")["luan_doan"]["goi_y_huong"]
    assert j["phuong_sach"] == [] and any(y["ma"] == "LL-HG-02" for y in j["vi_sao"])

# -*- coding: utf-8 -*-
"""Gợi ý hướng Phi Bàn (lượt LL-3; ke-hoach/KE_HOACH_LOI_LUAN.md mục 4, 5, 9; tiêu chí bao-cao/luot-ll3/TIEU_CHI.md).

H1 đầu ra cũ không đổi; H2 chế độ từng mục; H3 bậc 1 khớp chạy lại cả luận đoán; H4 bậc 2 khớp bản tính độc lập; H5 ca viết
tay; H6 chặn hạ bậc + hàng đầu; H7 nguồn; H8 cờ may_chua_dien; H9 tầng 1 có câu hướng, không chuỗi máy; H10 can_nhap_huong.
Mỗi phép kiểm có ca cố ý sai phải trượt.
"""
import copy
import csv

import pytest
from conftest import QUY_TAC

from kmdg import goi_y_huong as G
from kmdg import loi_luan as LL
from kmdg import xuat_json as X
from kmdg.co_so import HANH_CUNG, LUC_THAP
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import cung_khong
from kmdg.l5_dung_than import MUC, luan_doan
from kmdg.l5_quan_he import cach_cat_tinh
from kmdg.l5_yeu_to import NguCanh
from kmdg.nhan_cau_bang import CHE_DO_HUONG, CHO_DIEN, NHAN_CAU

GY = "2026-12-08T17:45:00+07:00"   # bàn anh Dũng xem 08/12/2026 (kế hoạch mục 0)
THOI_DIEM = (GY, "2026-03-21T09:05:00+07:00")
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
MUC_SACH = sorted(m for m, cd in CHE_DO_HUONG.items() if cd == "sach" and m in MUC)
# Bảng viết tay (độc lập với mã): sinh theo hành (Mộc → Hỏa → Thổ → Kim → Thủy → Mộc)
SINH_TAY = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KHAC_TAY = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def tru(i):
    """Trụ năm, tháng, ngày cho bàn thứ i (như test_l4_cach_cuc: đổi đều để phủ mọi can)."""
    return LUC_THAP[(i * 11) % 60], LUC_THAP[(i * 13 + 2) % 60], LUC_THAP[(i * 7 + 5) % 60]


def _ld(i, muc, **k):
    nam, thang, ngay = tru(i)
    return luan_doan(lap_ban(*TAT_CA_BAN[i]), muc, nam, thang, ngay, **k)


def _gy(t, muc, **k):
    return X.lap_luan_doan_json(t, muc, **k)["luan_doan"]


# ---------------------------------------------------------------- H2, H7, H9: quét mọi mục

@pytest.fixture(scope="module")
def ma_tran():
    ra = []
    for i, t in enumerate(THOI_DIEM):
        for j, (ma, m) in enumerate(MUC.items()):
            vt = m.ta_sach[0] if m.ta_sach else ("主", "客", None)[(i + j) % 3]
            ra.append(((t, ma, vt), _gy(t, ma, vai_ta=vt)))
    return ra


@pytest.mark.slow
def test_ma_tran_dat(ma_tran):
    loi = [(k, e) for k, ld in ma_tran for e in G.kiem_goi_y_huong(ld["goi_y_huong"], CHE_DO_HUONG.get(k[1], "khong"))]
    assert not loi, loi[:10]
    loi = [(k, e) for k, ld in ma_tran for e in LL.kiem_loi_luan(ld["loi_luan"])]
    assert not loi, loi[:10]
    # A11: có goi_y_huong thì tầng 1 có câu hướng
    thieu = [k for k, ld in ma_tran if ld["goi_y_huong"] is not None
             and G.cau_tang_1(ld["goi_y_huong"], None) + "." not in ld["loi_luan"]["ket_qua"]]
    assert not thieu, thieu[:10]
    # đủ bốn bậc xếp xuất hiện trên ma trận (không bậc nào chết)
    assert {h["xep"] for _, ld in ma_tran if ld["goi_y_huong"] for h in ld["goi_y_huong"]["huong"]} == set(G.XEP)


@pytest.mark.parametrize("muc", ["DT-GY", "DT-CH", "DT-ZS", "DT-QC", "DT-BE", "DT-CF"])
def test_moi_che_do_nhanh(muc):
    ld = _gy(GY, muc)
    assert G.kiem_goi_y_huong(ld["goi_y_huong"], CHE_DO_HUONG[muc]) == []
    assert LL.kiem_loi_luan(ld["loi_luan"]) == []


def test_che_do_moi_muc_co_trong_bang():
    assert set(MUC) <= set(CHE_DO_HUONG)
    assert set(G.PHUONG_SACH_MUC) | {"DT-CF"} == {m for m, cd in CHE_DO_HUONG.items() if cd == "phuong_sach" and m in MUC}


@pytest.mark.parametrize("hong", ["thieu_huong", "xep_la", "bo_nguon", "mau_la", "han", "chuoi_may", "hang_dau", "viet",
                                  "khong_ma_co"])
def test_kiem_bat_loi(hong):
    """Ca cố ý sai: bộ kiểm goi_y_huong phải bắt (H2, H6, H7, H9)."""
    gy = copy.deepcopy(_gy(GY, "DT-GY")["goi_y_huong"])
    assert G.kiem_goi_y_huong(gy, "sach") == []
    h = gy["huong"][0]
    if hong == "thieu_huong":
        gy["huong"].pop()
    elif hong == "xep_la":
        h["xep"] = "tot"
    elif hong == "bo_nguon":
        h["ly_do"][0]["nguon"] = {}
    elif hong == "mau_la":
        y = gy["vi_sao"][0]
        y["ma"] = y["nguon"]["ma_quy_tac"] = "LL-HG-99"
    elif hong == "han":
        h["ly_do"][0]["loi"] += " 休门"
    elif hong == "chuoi_may":
        h["ly_do"][0]["loi"] += " mon:休"
    elif hong == "hang_dau":
        gy["hang_dau"]["nen"] = [2]
    elif hong == "viet":
        gy["phuong_viet"] = "x"
    if hong == "khong_ma_co":
        assert G.kiem_goi_y_huong({"che_do": "sach"}, "khong")
    else:
        assert G.kiem_goi_y_huong(gy, "sach")


def test_kiem_bat_phuong_sach_sai():
    gy = copy.deepcopy(_gy(GY, "DT-ZS")["goi_y_huong"])
    assert G.kiem_goi_y_huong(gy, "phuong_sach") == []
    gy["phuong_sach"][0]["phuong"] = "Bắc (Khảm)" if gy["phuong_sach"][0]["cung"] != 1 else "Nam (Ly)"
    assert G.kiem_goi_y_huong(gy, "phuong_sach")


# ---------------------------------------------------------------- H1: đầu ra cũ không đổi

@pytest.mark.parametrize("muc", ["DT-GY", "DT-CH", "DT-ZS", "DT-BD", "DT-KJ"])
def test_tat_goi_y_huong_dau_ra_cu_khong_doi(muc):
    co = _gy(GY, muc, vai_ta="主")
    khong = _gy(GY, muc, vai_ta="主", goi_y_huong=False)
    assert khong["goi_y_huong"] is None
    assert (co["goi_y_huong"] is None) == (CHE_DO_HUONG[muc] == "khong")
    ll_co, ll_khong = co.pop("loi_luan"), khong.pop("loi_luan")
    co.pop("goi_y_huong"), khong.pop("goi_y_huong")
    assert co == khong
    # vi_sao giống hệt, trừ câu chỉ phương: có goi_y_huong thì điền đủ các nhánh phương sách chỉ (vd nam / nữ)
    bo = lambda ds: [y for y in ds if y["ma"] not in CHO_DIEN]  # noqa: E731
    assert bo(ll_co["vi_sao"]) == bo(ll_khong["vi_sao"]) and ll_co["nghieng"] == ll_khong["nghieng"]
    cau = G.cau_tang_1(_gy(GY, muc, vai_ta="主")["goi_y_huong"], None)
    them = [s for s in ll_co["ket_qua"] if s not in ll_khong["ket_qua"]]
    assert them == ([] if cau is None else [cau + "."]) or CHE_DO_HUONG[muc] == "phuong_sach"


def test_goi_y_huong_sai_kieu_bao_loi():
    with pytest.raises(ValueError):
        X.lap_luan_doan_json(GY, "DT-GY", goi_y_huong="co")


def test_khong_doi_ban_goc():
    b = lap_ban(*TAT_CA_BAN[11])
    truoc = repr(b)
    nam, thang, ngay = tru(11)
    luan_doan(b, "DT-FR", nam, thang, ngay)
    assert repr(b) == truoc


# ---------------------------------------------------------------- H3: bậc 1 = chạy lại cả luận đoán với hướng p

def _kiem_bac_1(buoc):
    sai = []
    for i in range(0, len(TAT_CA_BAN), buoc):
        for m in MUC_SACH:
            ld = _ld(i, m)
            ma_h = {c.ma for c in G.cau_dung_huong(MUC[m], dict(MUC[m].vai))}
            nc = NguCanh(lap_ban(*TAT_CA_BAN[i]), *tru(i), None, None, ld_l3(i), ld_l4(i), ld.v29)
            may = G.ap_moi_huong(MUC[m], ld, nc, dict(MUC[m].vai))
            for p in G.HUONG_8:
                lai = sorted(c.ma for c in _ld(i, m, huong=p, goi_y_huong=False).ap if c.ma in ma_h)
                if sorted(c.ma for c in may[p]) != lai:
                    sai.append((i, m, p, lai, sorted(c.ma for c in may[p])))
    return sai


def ld_l3(i):
    from kmdg.l3_trang_thai import trang_thai
    nam, thang, ngay = tru(i)
    return trang_thai(lap_ban(*TAT_CA_BAN[i]), ngay, thang)


def ld_l4(i):
    from kmdg.l4_cach_cuc import cach_cuc
    nam, thang, ngay = tru(i)
    b = lap_ban(*TAT_CA_BAN[i])
    return cach_cuc(b, trang_thai(b, ngay, thang), nam, thang, ngay)


from kmdg.l3_trang_thai import trang_thai  # noqa: E402


def test_bac_1_khop_chay_lai_nhanh():
    assert _kiem_bac_1(97) == []


@pytest.mark.slow
def test_bac_1_khop_chay_lai():
    assert _kiem_bac_1(13) == []


def test_bac_1_uu_tien():
    """DT-VB: 余囚地 thắng 余败 (L5-QU-15). Bàn 1, hướng 3: cả hai áp → 余败 bị loại cả khi chạy lại lẫn ở bậc 1."""
    ld = _ld(1, "DT-VB")
    lai = _ld(1, "DT-VB", huong=3, goi_y_huong=False)
    assert any(cl.ma == "DT-VB-余败" and any(d.quy_tac == "L5-QU-15" for d in th) for cl, th in lai.khong_ap)
    nc = NguCanh(lap_ban(*TAT_CA_BAN[1]), *tru(1), None, None, ld_l3(1), ld_l4(1), ld.v29)
    ap3 = {c.ma for c in G.ap_moi_huong(MUC["DT-VB"], ld, nc, dict(MUC["DT-VB"].vai))[3]}
    assert "DT-VB-余囚地" in ap3 and "DT-VB-余败" not in ap3


def test_bac_1_dao_phia(monkeypatch):
    """Câu hướng lợi cho bên chủ mà ta là khách → xếp tránh (quy đổi LL-PH-01); chưa biết phía → không xếp, ghi cần phía."""
    ld = _ld(0, "DT-GY")
    c = type("C", (), {"ma": "DT-GY-04", "nguon": "CQ tr.pdf 50 [in 35]"})()
    goc = NHAN_CAU["DT-GY-04"]
    monkeypatch.setitem(NHAN_CAU, "DT-GY-04", (goc[0], "chu", goc[2], goc[3]))
    assert G._xep_bac_1([c], "主")[0] == "nen"
    assert G._xep_bac_1([c], "客")[0] == "tranh"
    x, _, _, can, _ = G._xep_bac_1([c], None)
    assert x is None and can
    assert ld is not None


# ---------------------------------------------------------------- H4: bậc 2 = bản tính độc lập

def _bac_2_doc_lap(ban, l3, l4, ngay, p, cung_ngay, mo):
    """Xếp DT-CH ở cung p tính lại trong test: Không vong / mộ → tranh; cách xấu đủ hiệu lực + khắc / xung cung can ngày →
    tranh (LL-HG-05); cát môn + cát cách + sinh / tỷ hòa → nen."""
    if any(cc and p in cung_khong(cc) for cc in (ban.cuc.gio, ngay)) or mo:
        return "tranh"
    if any(c.loai == "hung" and all(ok for _, ok in c.hieu_luc) for c in l4[p]) and any(
            KHAC_TAY[HANH_CUNG[p]] == HANH_CUNG[q] or p + q == 10 for q in cung_ngay):
        return "tranh"
    if ban[p].mon not in "开休生" or not cach_cat_tinh(l4[p])[0]:
        return "khong_thuan"
    h = HANH_CUNG[p]
    if any(SINH_TAY[h] == HANH_CUNG[q] for q in cung_ngay):
        return "nen"
    if any(h == HANH_CUNG[q] for q in cung_ngay):
        return "nen"
    return "khong_thuan"


def _kiem_bac_2(buoc):
    from kmdg.l3_trang_thai import nhap_mo
    from kmdg.loi import ChuaCoNguon
    sai, dem = [], {}
    for i in range(0, len(TAT_CA_BAN), buoc):
        nam, thang, ngay = tru(i)
        b = lap_ban(*TAT_CA_BAN[i])
        l3 = trang_thai(b, ngay, thang)
        from kmdg.l4_cach_cuc import cach_cuc
        l4 = cach_cuc(b, l3, nam, thang, ngay)
        nc = NguCanh(b, nam, thang, ngay, None, None, l3, l4)
        vt = nc.vi_tri("tru:日")
        for p in G.HUONG_8:
            mo = False
            for v in vt:
                try:
                    mo = mo or nhap_mo(v.doi_tuong, p, nc.tham_so)
                except ChuaCoNguon:
                    pass
            muc2 = G.xep_xuat_hanh(nc, l4, p)["muc"]
            may = {"manh": "nen", "nhe": "nen"}.get(muc2, muc2)
            tay = _bac_2_doc_lap(b, l3, l4.cung, ngay, p, {v.cung for v in vt}, mo)
            dem[may] = dem.get(may, 0) + 1
            if may != tay:
                sai.append((i, p, may, tay))
    return sai, dem


def test_bac_2_khop_doc_lap_nhanh():
    sai, _ = _kiem_bac_2(53)
    assert sai == []


@pytest.mark.slow
def test_bac_2_khop_doc_lap_1080_ban():
    sai, dem = _kiem_bac_2(1)
    assert sai == []
    assert set(dem) == {"nen", "khong_thuan", "tranh"}   # không bậc nào chết trên 1.080 bàn


# ---------------------------------------------------------------- H5: ca viết tay (đáp án viết trước khi chạy)

def test_ca_08_12_cau_canh():
    """Kế hoạch mục 0: 08/12/2026 17:45, cầu cạnh. Tây (7) nên đi; Tây Nam (2) không thuận hoặc tránh."""
    ld = _gy(GY, "DT-GY")
    gy = ld["goi_y_huong"]
    theo = {h["cung"]: h for h in gy["huong"]}
    assert theo[7]["xep"] == "nen" and theo[7]["theo"] == "sach"   # 「休门所临之方」: Hưu môn ở Tây
    assert theo[2]["xep"] in ("khong_thuan", "tranh")
    assert gy["hang_dau"]["nen"][0] == 7
    assert any("thuận nhất là Tây (Đoài)" in s for s in ld["loi_luan"]["ket_qua"])
    ld2 = _gy(GY, "DT-GY", huong=2)
    assert any(s.startswith("Hướng bạn chọn, Tây Nam (Khôn), không thuận") or
               s.startswith("Hướng bạn chọn, Tây Nam (Khôn), nên tránh") for s in ld2["loi_luan"]["ket_qua"])


def test_ca_huong_cat_ma_khong_vong_ha_bac():
    """Bàn 0 (阳 1 甲子), DT-VB: hướng 6 câu sách tốt nhưng Không vong → trung, không vào hàng đầu."""
    gy = _ld(0, "DT-VB").goi_y_huong
    h6 = next(h for h in gy["huong"] if h["cung"] == 6)
    assert h6["theo"] == "sach" and h6["xep"] == "trung"
    assert any(y["ma"] == "LL-HG-03" and "Không vong" in y["loi"] for y in h6["ly_do"])
    assert 6 not in gy["hang_dau"]["nen"]


def test_ca_phuong_sach_trung_cung():
    """08/12/2026 17:45, cầu tài: Sinh môn (phương tài) ở Trung cung → "ở giữa", không gán hướng."""
    gy = _gy(GY, "DT-QC")["goi_y_huong"]
    assert [(e["cung"], e["phuong"]) for e in gy["phuong_sach"]] == [(5, LL.GIUA)]
    assert gy["huong"] == [] and gy["hang_dau"] == {"nen": [], "tranh": []}


def test_ca_phuong_sach_dien_vao_cau():
    """DT-ZS 08/12 17:45: Lục Hợp ở Tây → phương sách chỉ và câu DT-ZS-05 được điền, không còn cờ chỗ."""
    ld = _gy(GY, "DT-ZS")
    assert [e["cung"] for e in ld["goi_y_huong"]["phuong_sach"]] == [7]
    y = next(y for y in ld["loi_luan"]["vi_sao"] if y["ma"] == "DT-ZS-05")
    assert "phía Tây (Đoài)" in y["loi"] and "may_chua_dien" not in y
    assert "Theo sách, hướng người hoặc vật bị mất là phía Tây (Đoài)." in ld["loi_luan"]["ket_qua"]


# ---------------------------------------------------------------- H6: chặn hạ bậc

def _vi_pham_chan(buoc):
    ra = []
    for i in range(0, len(TAT_CA_BAN), buoc):
        nam, thang, ngay = tru(i)
        l4 = ld_l4(i)
        for m in ("DT-GY", "DT-VB", "DT-CH", "DT-FR"):
            for h in _ld(i, m).goi_y_huong["huong"]:
                p = h["cung"]
                if h["xep"] != "nen":
                    continue
                kv = any(cc and p in cung_khong(cc) for cc in (TAT_CA_BAN[i][2], ngay))
                buc = any(c.quy_tac == "L4-HC-25" and all(ok for _, ok in c.hieu_luc) for c in l4.cung.get(p, ()))
                hung = any(c.loai == "hung" and all(ok for _, ok in c.hieu_luc) for c in l4.cung.get(p, ()))
                if kv or buc or hung:
                    ra.append((i, m, p))
    return ra


def test_chan_ha_bac():
    assert _vi_pham_chan(37) == []


def test_chan_ha_bac_ca_co_y_sai(monkeypatch):
    monkeypatch.setattr(G, "ly_do_chan", lambda *a: ([], set()))
    assert _vi_pham_chan(37)


# ---------------------------------------------------------------- mẫu suy luận không chữ Hán (lỗi gặp hai lần ở LL-3)

def mau_co_han(mau: dict) -> list:
    from kmdg.ten_viet import HAN
    return [k for k, v in mau.items() if HAN.search(v)]


def test_mau_suy_luan_khong_chu_han():
    """Lời mẫu `LL-…` vào nguon.trang_thai của ý tầng 2: có chữ Hán thì Việt hóa chèn khóa `_viet` (LL-HG-01, LL-HG-02 lúc
    viết). Chặn bằng máy; ca cố ý sai phải trượt."""
    assert mau_co_han(LL.MAU) == []
    assert mau_co_han({**LL.MAU, "LL-XX-01": "theo 占出行"}) == ["LL-XX-01"]


# ---------------------------------------------------------------- H8: cờ may_chua_dien

def test_khong_con_chuoi_xem_chi_tiet():
    with open(QUY_TAC / "nhan_cau_l5.csv", encoding="utf-8", newline="") as f:
        nghia = [r["nghia_viet"] for r in csv.DictReader(f)]
    assert not [s for s in nghia if "xem chi tiết" in s or "chưa tự điền" in s]
    assert set(CHO_DIEN) <= set(NHAN_CAU)
    assert all(v and set(v) <= {"noi", "luc", "so"} for v in CHO_DIEN.values())


def test_kiem_bat_chuoi_xem_chi_tiet():
    ll = copy.deepcopy(_gy(GY, "DT-GY")["loi_luan"])
    assert LL.kiem_loi_luan(ll) == []
    ll["vi_sao"][0]["loi"] += " (xem chi tiết)"
    assert LL.kiem_loi_luan(ll)
    ll = copy.deepcopy(_gy(GY, "DT-GY")["loi_luan"])
    ll["vi_sao"][0]["may_chua_dien"] = ["ngay"]
    assert LL.kiem_loi_luan(ll)


@pytest.mark.parametrize("muc,ma,co", [("DT-ZB", "DT-ZB-09", ["luc"]), ("DT-BH", "DT-BH-11", ["luc"])])
def test_co_may_chua_dien(muc, ma, co):
    """Câu chỉ lúc mà máy chưa tính: lời không còn "xem chi tiết", có cờ — tìm bàn có câu đó áp."""
    for t in ("2026-12-08T17:45:00+07:00", "2026-03-21T09:05:00+07:00", "2026-07-02T23:35:00+07:00",
              "2026-05-10T11:00:00+07:00", "2026-09-15T15:00:00+07:00"):
        ll = _gy(t, muc)["loi_luan"]
        y = next((y for y in ll["vi_sao"] if y["ma"] == ma), None)
        if y:
            assert y.get("may_chua_dien") == co and "xem chi tiết" not in y["loi"]
            return
    pytest.fail(f"không bàn nào có câu {ma} áp")


# ---------------------------------------------------------------- H10: danh mục báo mục cần nhập hướng

def test_muc_json_can_nhap_huong():
    mj = {m["ma"]: m for m in X.muc_json()}
    for ma in ("DT-RL", "DT-WA", "DT-LQ"):   # chế độ khong mà vẫn phải hỏi hướng (như MP-LR bên Minh Pháp)
        assert mj[ma]["che_do_huong"] == "khong" and mj[ma]["can_nhap_huong"] is True
    for ma in MUC_SACH:
        assert mj[ma]["can_nhap_huong"] is True
    assert mj["DT-CH"]["can_nhap_huong"] is False and mj["DT-CH"]["che_do_huong"] == "xuat_hanh"
    assert mj["DT-ZS"]["can_nhap_huong"] is False and mj["DT-ZS"]["che_do_huong"] == "phuong_sach"


# ---------------------------------------------------------------- lỗi kiểm toán Gemini 09/12 bắt được (XU-LY điểm 6, 12, 13, 16)

def test_hon_hop_khong_cuu_huong_xau(monkeypatch):
    """Điểm 12: câu xấu + câu hai vế (hon_hop) ở một hướng → tranh, không phải trung."""
    xau = type("C", (), {"ma": "DT-YQ-迫", "nguon": "x"})()
    hai = type("C", (), {"ma": "DT-YQ-凶无", "nguon": "x"})()
    assert NHAN_CAU["DT-YQ-凶无"][0] == "hon_hop" and NHAN_CAU["DT-YQ-迫"][0] == "hung"
    assert G._xep_bac_1([xau, hai], None)[0] == "tranh"
    assert G._xep_bac_1([hai], None)[0] == "trung"


@pytest.mark.parametrize("t,muc", [("2026-03-03T03:15:00+07:00", "DT-NB"), ("2026-01-25T12:50:00+07:00", "DT-HF"),
                                   ("2026-12-08T17:45:00+07:00", "DT-ZS")])
def test_phuong_sach_khong_noi_khong_co_dieu_kien(t, muc):
    """Điểm 13: câu chỉ phương đã áp và điền được thì tầng 1 không nói "không có điều kiện nào … trùng"."""
    ld = _gy(t, muc)
    assert ld["goi_y_huong"]["phuong_sach"]
    assert not any(s.startswith("Không có điều kiện nào") for s in ld["loi_luan"]["ket_qua"]), ld["loi_luan"]["ket_qua"]


def test_sach_rieng_khong_dung_xuat_hanh():
    """Điểm 6: dời nhà / xuất quân theo bản cung / hướng làm việc không chấm bằng phép xuất hành."""
    for m in sorted(G.SACH_RIENG):
        gy = _gy("2026-03-21T09:05:00+07:00", m)["goi_y_huong"]
        assert {h["theo"] for h in gy["huong"]} == {"sach"}
        assert not any(y["ma"].startswith("DT-CH") for h in gy["huong"] for y in h["ly_do"])


def test_che_do_khop_ly_do():
    """Điểm 6: dòng ghi "không có hành động chọn hướng" / "không phải hướng bạn chọn" thì chế độ phải là khong (LL-1 gán nhầm
    DT-SK, DT-QD). Ca cố ý sai: đổi lại một dòng phải trượt."""
    with open(QUY_TAC / "che_do_huong.csv", encoding="utf-8", newline="") as f:
        hang = list(csv.DictReader(f))

    def sai(hs):
        return [r["ma_muc"] for r in hs if r["che_do"] != "khong" and
                any(k in r["ly_do"] for k in ("không có hành động chọn hướng", "không phải hướng bạn chọn"))]
    assert sai(hang) == []
    hong = [dict(r) for r in hang]
    next(r for r in hong if r["ma_muc"] == "DT-SK")["che_do"] = "xuat_hanh"
    assert sai(hong) == ["DT-SK"]


def test_tach_manh_huong():
    """Điểm 16: "huong" phải là một mảnh của yếu tố, không khớp "phuong", "thuong"."""
    assert G._co_huong("sao_tai:huong") and G._co_huong("huong") and G._co_huong("mon_tai:huong@thiên")
    assert not G._co_huong("cung_phuong") and not G._co_huong("thuong") and not G._co_huong("phuong:3")


def test_hg05_cach_xau_khac_can_ngay():
    """LL-HG-05: tìm trên mẫu bàn một hướng có cách xấu đủ hiệu lực mà khắc / xung cung can ngày → tranh, lý do mã LL-HG-05."""
    for i in range(0, len(TAT_CA_BAN), 7):
        for h in _ld(i, "DT-CH").goi_y_huong["huong"]:
            if any(y["ma"] == "LL-HG-05" for y in h["ly_do"]):
                assert h["xep"] == "tranh"
                return
    pytest.fail("không bàn mẫu nào có ca LL-HG-05")

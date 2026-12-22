# -*- coding: utf-8 -*-
"""Gợi ý phương pháp theo việc hỏi (LL-PP-01, kmdg/goi_y_phuong_phap.py): mọi mục ba hệ đều có việc hỏi, mã mục có thật,
mỗi việc hỏi có gợi ý, lời hiển thị không có chuỗi máy; các ca cố ý sai phải trượt."""
import copy

from kmdg import goi_y_phuong_phap as G
from kmdg.nhan_cau import loi_chu_hien_thi


def kiem(viec_hoi) -> list:
    bang = G._bang_muc()
    loi, ma_viec = [], set()
    for v in viec_hoi:
        if v["ma"] in ma_viec:
            loi.append(f"trùng việc {v['ma']}")
        ma_viec.add(v["ma"])
        for pp in G.PHUONG_PHAP_THU_TU:
            for x in v["muc"][pp]:
                ma, _ = G._tach(x)
                if ma not in bang[pp][0]:
                    loi.append(f"{v['ma']}: {pp} không có mục {ma}")
        for s in (v["ten"], v["vi_du"]):
            if loi_chu_hien_thi(s):
                loi.append(f"{v['ma']}: chuỗi máy trong '{s}'")
    for pp in G.PHUONG_PHAP_THU_TU:
        co = {G._tach(x)[0] for v in viec_hoi for x in v["muc"][pp]}
        thieu = set(bang[pp][0]) - co
        if thieu:
            loi.append(f"{pp}: mục chưa có việc hỏi {sorted(thieu)}")
    return loi


def test_bang_du_va_hop_le():
    assert not kiem(G.VIEC_HOI)


def test_moi_viec_co_goi_y_va_ly_do_sach():
    j = G.goi_y_phuong_phap_json()
    assert len(j["viec_hoi"]) == len(G.VIEC_HOI)
    for v in j["viec_hoi"]:
        assert v["nen_dung"] and set(v["nen_dung"]) <= set(G.PHUONG_PHAP_THU_TU), v["ma"]
        for pp in v["nen_dung"]:
            assert any(d["khop"] == v["bac_khop"] for d in v["muc"][pp]), v["ma"]
        for s in (v["ly_do"], v["ghi_chu"] or ""):
            assert not loi_chu_hien_thi(s), s
        assert "nhiều nhất" not in v["ly_do"]


def test_quy_tac_ll_pp_02():
    """Bậc cao nhất có mặt; điểm có trần; đồng gợi ý đúng ngưỡng; ca hòa điểm phải đồng gợi ý (không phân hòa cố định)."""
    bang = G._bang_muc()
    for v in G.VIEC_HOI:
        g = G.goi_y(v, bang)
        bac_co = [G._tach(x)[1] for ds in v["muc"].values() for x in ds]
        assert g["bac_khop"] == next(b for b in G.BAC if b in bac_co), v["ma"]
        cao = max(g["diem"].values())
        assert set(g["nen_dung"]) == {pp for pp, d in g["diem"].items() if d >= G.NGUONG_DONG * cao}, v["ma"]
        for pp, ds in g["muc"].items():
            assert g["diem"][pp] == sum(min(d["so_cau"], G.TRAN_MUC) for d in ds if d["khop"] == g["bac_khop"])
    hoa = G._v("x", "Thử", "Thử?", ["DT-TY"], ["DB-TY"])
    assert G.goi_y(hoa, bang)["dong_goi_y"]


def test_ca_co_y_sai_phai_truot():
    sai = copy.deepcopy(G.VIEC_HOI)
    sai[0]["muc"]["phi_ban"].append("DT-XXX")          # mã không có
    sai[1]["muc"]["chuyen_ban"] = []                    # bỏ DB-HT → thiếu mục
    sai[2]["ten"] = "mon:休 ở cung"                      # chuỗi máy
    sai.append(copy.deepcopy(sai[3]))                    # trùng việc
    loi = kiem(sai)
    assert any("DT-XXX" in x for x in loi)
    assert any("DB-HT" in x for x in loi)
    assert any("chuỗi máy" in x for x in loi)
    assert any("trùng" in x for x in loi)

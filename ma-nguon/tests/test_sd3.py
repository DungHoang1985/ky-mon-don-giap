# -*- coding: utf-8 -*-
"""SD-3 bản 3 (mẫu thử, chưa ghép): bộ chạy luật luận theo việc `kmdg/luat_luan.py` + tệp luật `quy-tac/luat-luan/`.

Mỗi phép kiểm có ca cố ý sai phải trượt (CLAUDE.md "Kiểm chứng trước khi báo").
"""
import importlib.util
import json
from pathlib import Path

import pytest

from kmdg import luat_luan as LL
from kmdg.suy_dien import Cung

GOC = Path(__file__).resolve().parents[2]
SD3 = GOC / "bao-cao" / "luot-sd3"


def _nap(ten: str):
    sp = importlib.util.spec_from_file_location(ten, SD3 / f"{ten}.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def _luat(**kw):
    l = {"ma": "01", "ket": "tot", "suc": "manh", "khi": [{"vai": "往借", "xet": "cua", "la": "tot"}],
         "can_cu": [{"sach": "CQ", "trang_pdf": 23, "cau": "八门若遇休开生"}], "loai_can_cu": "tong_luan", "ly_do": "thử",
         "loi": "cửa tốt ở phía bạn"}
    l.update(kw)
    return l


def _tep(*luat, he="PB", muc="DT-JE"):
    return {"he": he, "muc": muc, "phien_ban": 1, "luat": list(luat), "khong_du_can_cu": []}


# ---------------------------------------------------------------- đặc tả
def test_dac_ta_nhan_tep_dung():
    LL.kiem_tep("PB", "DT-JE", _tep(_luat()))


@pytest.mark.parametrize("sai", [
    {"ket": "tot_lam"}, {"suc": "rat_manh"}, {"khi": []}, {"khi": [{"vai": "người lạ", "xet": "cua", "la": "tot"}]},
    {"khi": [{"vai": "往借", "xet": "mau_sac", "la": "do"}]}, {"khi": [{"vai": "往借", "xet": "vuong", "la": "vuong"}]},
    {"khi": [{"xet": "quan_he", "a": "往借", "b": "往借", "la": ["hoa"]}]},
    {"khi": [{"xet": "quan_he", "a": "往借", "b": "物主", "la": ["a_sinh_c"]}]},
    {"can_cu": []}, {"can_cu": [{"sach": "CQ", "trang_pdf": "23", "cau": "八门若遇休开生"}]},
    {"can_cu": [{"sach": "CQ", "trang_pdf": 23, "cau": "八门"}]}, {"loi": "cửa 开 tốt"}, {"loi": ""},
])
def test_dac_ta_ca_co_y_sai(sai):
    with pytest.raises(LL.LuatSai):
        LL.kiem_tep("PB", "DT-JE", _tep(_luat(**sai)))


def test_dac_ta_minh_phap_khong_co_cach():
    with pytest.raises(LL.LuatSai):
        LL.kiem_tep("MP", "MP-TZ", _tep(_luat(khi=[{"vai": "伤门", "xet": "cach", "la": "tot"}]), he="MP", muc="MP-TZ"))


def test_dac_ta_ma_trung():
    with pytest.raises(LL.LuatSai):
        LL.kiem_tep("PB", "DT-JE", _tep(_luat(), _luat()))


# ---------------------------------------------------------------- câu dẫn có thật ở đúng trang
def test_can_cu_dung_trang():
    k = _nap("kiem_can_cu")
    assert k.kiem("PB", "DT-JE", _tep(_luat())) == []


def test_can_cu_ca_co_y_sai():
    k = _nap("kiem_can_cu")
    bia = _luat(can_cu=[{"sach": "CQ", "trang_pdf": 26, "cau": "客克主者败"}])            # câu bịa
    sai_trang = _luat(can_cu=[{"sach": "CQ", "trang_pdf": 120, "cau": "八门若遇休开生"}])   # câu thật, sai trang
    assert [m for m, _ in k.kiem("PB", "DT-JE", _tep(bia))] == ["loi"]
    assert [m for m, _ in k.kiem("PB", "DT-JE", _tep(sai_trang))] == ["loi"]


# ---------------------------------------------------------------- luật quyết định (DAC_TA_LUAT mục 4)
def _nc(cung_ta: Cung, cung_kia: Cung):
    return LL.NguCanhLuat("PB", {"往借": {1}, "物主": {9}}, lambda p: cung_ta if p == 1 else cung_kia,
                          {"往借": "ta", "物主": "mong_hop"})


def _c(p, mon="开", khong=False):
    return Cung(p, "旺", mon, "心", "符", "乙", None, [], [], khong, False)


def test_quyet_dinh_mot_luat_manh_ket_luan():
    assert LL.chay(_nc(_c(1), _c(9)), _tep(_luat()))["ket_luan"] == "tot"


def test_quyet_dinh_mot_luat_vua_chua_du():
    assert LL.chay(_nc(_c(1), _c(9)), _tep(_luat(suc="vua")))["ket_luan"] == "chua_du"


def test_quyet_dinh_hai_luat_vua_ket_luan():
    l2 = _luat(ma="02", suc="vua", khi=[{"vai": "往借", "xet": "vuong", "la": "vuong_tuong"}],
               can_cu=[{"sach": "CQ", "trang_pdf": 26, "cau": "生合旺相临期吉"}])
    assert LL.chay(_nc(_c(1), _c(9)), _tep(_luat(suc="vua"), l2))["ket_luan"] == "tot"


def test_quyet_dinh_hai_luat_vua_cung_cau_sach_chua_du():
    """Ca cố ý sai của luật trên: hai luật "vừa" cùng một câu sách (đếm đôi) → chưa đủ căn cứ."""
    l2 = _luat(ma="02", suc="vua", khi=[{"vai": "往借", "xet": "vuong", "la": "vuong_tuong"}])
    assert LL.chay(_nc(_c(1), _c(9)), _tep(_luat(suc="vua"), l2))["ket_luan"] == "chua_du"


def test_quyet_dinh_nguoc_chieu_chua_du():
    l2 = _luat(ma="02", ket="xau", khi=[{"xet": "quan_he", "a": "物主", "b": "往借", "la": ["a_khac_b"]}])
    r = LL.chay(_nc(_c(1), _c(9)), _tep(_luat(), l2))   # 1 Thủy khắc 9 Hỏa: luật 02 (物主 khắc 往借) không áp
    assert r["ket_luan"] == "tot" and r["luat_ap"] == ["01"]
    l3 = _luat(ma="03", ket="xau", khi=[{"xet": "quan_he", "a": "往借", "b": "物主", "la": ["a_khac_b"]}])
    r = LL.chay(_nc(_c(1), _c(9)), _tep(_luat(), l3))
    assert r["ket_luan"] == "chua_du" and set(r["luat_ap"]) == {"01", "03"}
    assert r["yeu_to"]["tot"] and r["yeu_to"]["xau"]


def test_quyet_dinh_khong_vong_chan_tot():
    r = LL.chay(_nc(_c(1, khong=True), _c(9)), _tep(_luat()))
    assert r["ket_luan"] == "chua_du" and r["chan"]


def test_quyet_dinh_bo_luat_trung_cau():
    assert LL.chay(_nc(_c(1), _c(9)), _tep(_luat(trung_cau=True)))["ket_luan"] == "chua_du"


def test_vai_chua_dinh_vi_khong_xet():
    n = LL.NguCanhLuat("PB", {"往借": set(), "物主": {9}}, lambda p: _c(p), {"往借": "ta"})
    r = LL.chay(n, _tep(_luat()))
    assert r["ket_luan"] == "chua_du" and r["chua_xet"] == ["01"]


# ---------------------------------------------------------------- tệp luật đã khóa (quy-tac/luat-luan)
TEP = sorted((GOC / "quy-tac" / "luat-luan").glob("*/*.json"))


@pytest.mark.parametrize("p", TEP, ids=[f"{p.parent.name}-{p.stem}" for p in TEP])
def test_tep_luat_da_khoa(p):
    d = json.loads(p.read_text(encoding="utf-8"))
    LL.kiem_tep(p.parent.name, p.stem, d)
    k = _nap("kiem_can_cu")
    assert [x for m, x in k.kiem(p.parent.name, p.stem, d) if m == "loi"] == []
    for l in d["luat"]:
        assert l.get("nguon_chon") in ("claude", "gemini", "ca_hai", "sua"), l["ma"]


def test_chua_ghep():
    """Mẫu thử: chưa tệp engine nào gọi luat_luan (ghép ở lượt sau, khi anh Dũng duyệt kế hoạch bản 3)."""
    goi = [p.name for p in (GOC / "ma-nguon" / "kmdg").rglob("*.py")
           if p.name != "luat_luan.py" and "luat_luan" in p.read_text(encoding="utf-8")]
    assert goi == []

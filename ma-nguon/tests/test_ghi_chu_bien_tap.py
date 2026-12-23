# -*- coding: utf-8 -*-
"""Ghi chú biên tập (Phi Bàn, Dương Bàn, Minh Pháp) không được lọt vào chữ người dùng thường (22/12/2026).

Trước đó ghi chú bắt đầu bằng "OCR in" để ghi_chu_viet rỗng, giao diện đọc ngược về ghi_chu nên chữ Hán hiện ra (DT-TJ-02).
Duyệt MỌI câu có ghi chú trong bảng MUC, qua đúng hàm xuất của engine."""
import ast
import copy
import re
from pathlib import Path

import pytest

from kmdg import l5_duong_ban_dung_than as DB
from kmdg import xuat_json as X
from kmdg.l5_dung_than import MUC, CauLuan, LuanDoan
from kmdg.ten_viet import them_viet

CAM = re.compile("[㐀-鿿豈-﫿]|OCR")
CAU = [c for m in MUC.values() for c in m.cau if c.ghi_chu]


def _xuat() -> list:
    """Mọi câu có ghi chú đi qua cả ba danh sách của luan_doan_json (áp, không áp, chưa xét), rồi Việt hóa."""
    cl = [CauLuan(c.ma, c.loi, "CQ", (), c.ghi_chu) for c in CAU]
    j = them_viet(X.luan_doan_json(LuanDoan("DT-TJ", "占投军", "CQ", {}, ap=cl, khong_ap=[(c, []) for c in cl],
                                            chua_xet=[(c, "") for c in cl])))
    return j["ap"] + j["khong_ap"] + j["chua_xet"]


def _ban(ds: list) -> list:
    """Mã câu mà chữ giao diện hiện cho người thường còn chữ Hán / OCR (bản Việt rỗng thì giao diện đọc bản gốc)."""
    return [x["ma"] for x in ds if CAM.search(x.get("ghi_chu_viet") or x.get("ghi_chu") or "")]


def test_moi_ghi_chu_bien_tap_khong_lot_ra_chu_hien_thi():
    ds = _xuat()
    assert len(ds) == 3 * len(CAU) > 1500
    assert _ban(ds) == []
    assert [x["ghi_chu"] for x in ds] == [""] * len(ds)
    assert [x["ghi_chu_ky_thuat"] for x in ds] == [c.ghi_chu for c in CAU] * 3   # không mất căn cứ đối chiếu
    assert not any("ghi_chu_ky_thuat_viet" in x for x in ds)


def test_dua_ghi_chu_tro_lai_thi_truot(monkeypatch):
    goc = X._cau_luan
    monkeypatch.setattr(X, "_cau_luan", lambda c: {**goc(c), "ghi_chu": c.ghi_chu})
    lo = _ban(_xuat())
    assert "DT-TJ-02" in lo and len(lo) > 100


# ---------------- Dương Bàn, Minh Pháp, mọi trường hiển thị ----------------
KHONG_HIEN = {"ghi_chu_ky_thuat", "ma", "cau", "id", "ten_han", "han", "khoa_tra", "ma_quy_tac"}


def _chu_hien(x, k=""):
    """(khóa, chuỗi) giao diện hiện cho người thường: có `<khóa>_viet` khác rỗng thì hiện bản đó, không thì bản gốc. Trường
    `…_viet` không có trường gốc đi cùng (ten_viet cạnh ten_han, tu_dien_viet) tự nó là chữ hiện. Khóa chữ Hán của bảng (vai,
    vai_chon…) hiện bằng `<trường>_khoa_viet`; riêng tu_dien_viet khóa chữ Hán chỉ để tra."""
    if isinstance(x, dict):
        for kk, v in x.items():
            kk_s = str(kk)
            if (kk_s.endswith("_viet") and kk_s[:-5] in x) or (kk_s.endswith("_khoa_viet") and kk_s[:-10] in x) \
                    or (kk in KHONG_HIEN and not isinstance(v, (dict, list))):
                continue
            vv = x.get(f"{kk}_viet")
            if isinstance(v, dict) and kk_s != "tu_dien_viet" and k != "tu_dien_viet":
                ten_khoa = x.get(f"{kk}_khoa_viet") or {}
                for h in v:
                    if CAM.search(str(h)):
                        yield f"khóa:{kk_s}", ten_khoa.get(h, str(h))
            yield from _chu_hien(v if vv in (None, "") else vv, kk_s)
    elif isinstance(x, list):
        for v in x:
            yield from _chu_hien(v, k)
    elif isinstance(x, str):
        yield k, x


def _lo(x) -> list:
    return [(k, s[:90]) for k, s in _chu_hien(x) if CAM.search(s)]


def _db_moi_cau(them_sau: str = "") -> list:
    """Mọi câu và mọi mục «xem thêm» của mọi mục Dương Bàn qua đúng hàm xuất; them_sau: giả phần lời luận nối vào ghi chú."""
    ra = []
    for m in DB.MUC.values():
        cau = tuple(DB.KetQuaCauDB(c.ma, c.loi, "ap", (), tuple((n[0], n[2], "ap", ()) for n in c.ngoai_le), "TKCM",
                                   "; ".join(filter(None, (c.ghi_chu, them_sau)))) for c in m.cau)
        xem = tuple(DB.KetQuaXemDB(x.ma, x.ten, (), "TKCM", x.ghi_chu) for x in m.xem)
        ra.append(them_viet(X.luan_doan_muc_chuyen_ban_json(DB.LuanDoanMucDB(m.ma, m.ten, m.vai, {}, cau, xem, m.cap_nguoc, ()))))
    return ra


def test_duong_ban_moi_cau_sach_va_khong_mat_can_cu():
    ra = _db_moi_cau()
    cau = {c["ma"]: c for j in ra for c in j["cau"]}
    goc = {c.ma: c.ghi_chu for m in DB.MUC.values() for c in m.cau}
    assert set(cau) == set(goc) and len(goc) > 300
    assert _lo(ra) == []
    assert {ma: c.get("ghi_chu_ky_thuat") for ma, c in cau.items() if ma in DB.GHI_CHU_NGUOI_XEM} == {ma: goc[ma] for ma in DB.GHI_CHU_NGUOI_XEM}
    assert all("OCR" in goc[ma] for ma in DB.GHI_CHU_NGUOI_XEM)          # khai thừa thì bỏ
    noi = {c["ma"]: c for j in _db_moi_cau("phía bạn") for c in j["cau"]}  # phần nối thêm không bị mất
    assert all(noi[ma]["ghi_chu"].endswith("phía bạn") and noi[ma]["ghi_chu_ky_thuat"] == goc[ma] for ma in DB.GHI_CHU_NGUOI_XEM)


def test_duong_ban_dua_ghi_chu_tro_lai_thi_truot(monkeypatch):
    monkeypatch.setattr(X, "_ghi_chu_db", lambda c: {"ghi_chu": c.ghi_chu})
    assert len(_lo(_db_moi_cau())) == len(DB.GHI_CHU_NGUOI_XEM) == 11


def test_danh_muc_ca_ba_co_che_sach():
    assert _lo(them_viet(X.danh_muc_json())) == []


@pytest.mark.parametrize("sai", ["ten_viet", "tu_dien_viet", "khoa_vai"])
def test_chu_han_trong_danh_muc_thi_truot(sai):
    dm = copy.deepcopy(them_viet(X.danh_muc_json()))
    if sai == "ten_viet":
        dm["muc"][0]["ten_viet"] = "占投军"
    elif sai == "tu_dien_viet":
        dm["tu_dien_viet"]["sao"]["蓬"] = "天蓬"
    else:
        dm["muc_chuyen_ban"][0]["vai_chon"] = {"考生": []}
        dm["muc_chuyen_ban"][0].pop("vai_chon_khoa_viet", None)
    assert _lo(dm)


def test_ghi_chu_bi_ghep_khac_thi_khong_cat_mo():
    goc = X.GHI_CHU_GOC_DB["L5D-DL-03"]
    ra = X._ghi_chu_db(DB.KetQuaCauDB("L5D-DL-03", "", "ap", (), (), "TKCM", "phía bạn; " + goc))
    assert ra == {"ghi_chu": DB.GHI_CHU_NGUOI_XEM["L5D-DL-03"], "ghi_chu_ky_thuat": "phía bạn; " + goc}


def test_ma_can_cu_cua_loi_luan_doc_duoc(monkeypatch):
    """Web hiện `can_cu` ở chế độ Chuyên sâu: mã phải đọc được, đổi ngược về đúng mã bảng quy tắc, hai mã khác nhau không ra cùng chữ."""
    from kmdg import ten_viet as TV
    from kmdg import tra_loi as TL
    from kmdg.nguon_quy_tac import NGUON_QUY_TAC
    ma = [m for m in NGUON_QUY_TAC if TV.co_han(m)]
    viet = [TV.viet(m) for m in ma]
    assert len(ma) > 600 and not any(CAM.search(v) for v in viet)
    assert len(set(viet)) == len(ma) and not set(viet) & set(NGUON_QUY_TAC) and [TL.ma_goc(v) for v in viet] == ma
    goi = lambda: X.lap_luan_doan_json("2026-11-10T09:30:00+07:00", "DT-XB")                       # noqa: E731
    j = goi()
    ll, gy = j["luan_doan"]["loi_luan"], j["luan_doan"]["goi_y_huong"]
    assert _lo(j) == [] and "DT-XB-Âm Đỗ" in [m for e in ll["tra_loi"] for m in e["can_cu"]] and TL.kiem_tra_loi(ll, gy, "DT-XB") == []
    # ca cố ý sai: để nguyên mã gốc như bản 30229f4 thì chữ Hán lọt ra, cả hai phép kiểm đều bắt
    monkeypatch.setattr(TL, "viet", lambda m: m)
    monkeypatch.setattr(TV, "KHOA_MA", TV.KHOA_MA | {"can_cu"})
    j = goi()
    assert any(k == "can_cu" for k, _ in _lo(j))
    assert any("còn chữ Hán" in e for e in TL.kiem_tra_loi(j["luan_doan"]["loi_luan"], j["luan_doan"]["goi_y_huong"], "DT-XB"))


@pytest.mark.slow
def test_moi_muc_ca_ba_co_che_tren_ban_that_sach():
    """Câu Minh Pháp và lý do / cảnh báo do máy ghép: chạy mọi mục của ba cơ chế trên bàn thật."""
    lo = []
    for t in ("2026-11-10T09:30:00+07:00", "2025-07-01T15:00:00+07:00"):
        for lay, goi in ((X.muc_json, X.lap_luan_doan_json), (X.muc_chuyen_ban_json, X.lap_luan_doan_muc_chuyen_ban_json),
                         (X.muc_minh_phap_json, X.lap_luan_doan_muc_minh_phap_json)):
            for m in lay():
                lo += [(m["ma"], *x) for x in _lo(goi(thoi_diem=t, muc=m["ma"]))]
    # một lượt có năm sinh: mở thêm các câu cần can sinh
    for lay, goi in ((X.muc_json, X.lap_luan_doan_json), (X.muc_chuyen_ban_json, X.lap_luan_doan_muc_chuyen_ban_json),
                     (X.muc_minh_phap_json, X.lap_luan_doan_muc_minh_phap_json)):
        ten_nam = "nam_menh" if goi is X.lap_luan_doan_muc_chuyen_ban_json else "nien_menh"
        for m in lay():
            lo += [(m["ma"], *x) for x in _lo(goi(thoi_diem="2026-03-15T23:10:00+07:00", muc=m["ma"], **{ten_nam: "甲子"}))]
    assert lo == []


# Mọi hằng chuỗi có «OCR» trong mã engine phải thuộc một nhóm đã xử lý: ghi chú câu Phi Bàn (cả bảng đi trường kỹ thuật), ghi
# chú câu Dương Bàn đã khai, bảng tra không đưa lên giao diện, hoặc chỗ nhận diện trong ten_viet. Máy ghép câu (Minh Pháp,
# lời luận, lý do) thêm chuỗi «OCR» mới thì trượt, kể cả câu chưa bàn nào kích hoạt.
DA_XU_LY = re.compile(r"l5_dung_than/muc_\w+\.py|l5_khac_ung_34\.py|l5_loai_than_35\.py|l5_vu_hau_32\.py|ten_viet\.py|viet_bang\.py")


def _hang_ocr(nguon: str) -> list:
    cay = ast.parse(nguon)
    tai_lieu = {id(n.body[0].value) for n in ast.walk(cay) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))
                and n.body and isinstance(n.body[0], ast.Expr)}
    return [n.value for n in ast.walk(cay) if isinstance(n, ast.Constant) and isinstance(n.value, str) and "OCR" in n.value
            and id(n) not in tai_lieu]


def _ocr_chua_xu_ly(tep: dict) -> list:
    da_khai = {c.ghi_chu for m in DB.MUC.values() for c in m.cau if c.ma in DB.GHI_CHU_NGUOI_XEM}
    return [(ten, s[:80]) for ten, nguon in tep.items() if not DA_XU_LY.fullmatch(ten) for s in _hang_ocr(nguon) if s not in da_khai]


@pytest.mark.slow
def test_khong_hang_ocr_nao_chua_xu_ly():
    goc = Path(X.__file__).parent
    tep = {p.relative_to(goc).as_posix(): p.read_text(encoding="utf-8") for p in goc.rglob("*.py")}
    assert len(tep) > 60 and _ocr_chua_xu_ly(tep) == []
    tep["l5_minh_phap.py"] += '\nGHI = "ảnh (OCR mất chữ)"\n'           # ca cố ý sai
    assert _ocr_chua_xu_ly(tep) == [("l5_minh_phap.py", "ảnh (OCR mất chữ)")]

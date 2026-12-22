# -*- coding: utf-8 -*-
"""SD-4 — lượt «lời dễ hiểu» chung ba hệ (ke-hoach/KE_HOACH_SD4_LOI_DE_HIEU.md, Thủy Còi duyệt 17/12/2026, chọn A).

T1: chỉ đổi lời — khung ngoài lời của 2.316 ca (ba hệ, mọi mục) giống bản chụp từ main 770481f.
T2: cụm khó hiểu / chuỗi máy không còn ở tầng 1, tầng 2 (máy chặn trong `kiem_loi_luan`, quét toàn danh mục ở các test cũ);
    tên cách cổ (tên sách: …) chỉ ở tầng 2.
T3: câu cùng chiều bị gộp nói rõ ở đâu xem tiếp; số hướng ở tầng 1 khớp mục Hướng.
Mỗi phép kiểm có ca cố ý sai phải trượt.
"""
import copy
import json
import re

import pytest

from cong_cu import sd4_khung as K
from kmdg import goi_y_huong as G
from kmdg import loi_luan as LL
from kmdg import xuat_json as X
from kmdg.loi_luan import PHUONG, kiem_loi_luan

T1 = "2026-01-03T00:35:00+07:00"
GY = "2026-12-08T17:45:00+07:00"


def _ll(t, muc, **k):
    return X.lap_luan_doan_json(t, muc, **k)["luan_doan"]


# ---------------------------------------------------------------- T2: máy chặn cụm khó hiểu

CUM_CU = ["Không có điều kiện nào sách nêu cho việc này trùng với thời điểm đang xem",
          "Thế của chính bạn lúc này hơi yếu (đây là thế chung quanh bạn, không phải lời đoán thành bại)",
          "Gộp thế của bạn: 1 cách tốt, 0 cách xấu, tổng 1 điểm → hơi thuận (tầng này hiện 4 / 13 yếu tố)",
          "Phía của bên mua gặp cách xấu “Đằng Xà xung Bạch Hổ”",
          "Chưa đủ thông tin để kết luận; cho biết bạn là bên chủ hay bên khách",
          "Xét theo phép xem hướng xuất hành: thuận nhất là Bắc",
          "còn 1 điều sách nêu máy chưa tự kiểm được",
          "theo Kỳ Môn Xu Yếu tr. pdf 23", "theo Kỳ Môn Xu Yếu tr. -2",
          "đây là suy luận của máy về phạm vi áp dụng", "phần sinh / khắc qua trung gian chưa xét",
          "tốt: đi xa được việc (và 2 ý khác)", "Nam (Ly): sách không nói riêng", "Phía Bắc đang yếu theo mùa",
          # Codex vòng 1 điểm 3: câu cũ viết hoa / thường khác mẫu
          "Phép xem hướng xuất hành của sách xét chỗ của người đi",
          "Tuy vậy, thế của chính bạn lúc này rất yếu, nên thận trọng"]


@pytest.fixture(scope="module")
def ll_mau():
    return _ll(T1, "DT-TJ", vai_ta="主")["loi_luan"]


def test_mau_sach_dat(ll_mau):
    assert kiem_loi_luan(ll_mau) == []


@pytest.mark.parametrize("cum", CUM_CU)
def test_cum_cu_bi_bat_o_hai_tang(ll_mau, cum):
    """Ca cố ý sai: chèn lại từng câu cũ người đọc thử chê vào tầng 1, rồi tầng 2 → máy phải bắt."""
    a = copy.deepcopy(ll_mau)
    a["ket_qua"][0] = cum + "."
    assert any("cụm khó hiểu" in e for e in kiem_loi_luan(a)), cum
    b = copy.deepcopy(ll_mau)
    b["vi_sao"][0]["loi"] = cum + "."
    assert any("cụm khó hiểu" in e for e in kiem_loi_luan(b)), cum


@pytest.mark.parametrize("cum", ["Thuận (tên sách: Hưu trá)", "Không có điều kiện nào trùng", "gộp thế của bạn"])
def test_nghieng_loi_la_tang_1(ll_mau, cum):
    """nghieng_loi hiện cùng tầng 1: tên sách và cụm cũ ở đây cũng phải bị bắt (Codex vòng 1 điểm 3)."""
    a = copy.deepcopy(ll_mau)
    a["nghieng_loi"] = cum
    assert any("cụm khó hiểu" in e for e in kiem_loi_luan(a)), cum


def test_ten_sach_chi_o_tang_2(ll_mau):
    """Tên cách cổ trong ngoặc (tên sách: …) được ở tầng 2, không được lên tầng 1 (Thủy Còi chọn A)."""
    a = copy.deepcopy(ll_mau)
    a["vi_sao"][0]["loi"] = "Phần của bạn có dấu hiệu xấu (tên sách: Đằng Xà xung Bạch Hổ)."
    assert not any("cụm khó hiểu" in e for e in kiem_loi_luan(a))
    a["ket_qua"][0] = "Phần của bạn có dấu hiệu xấu (tên sách: Đằng Xà xung Bạch Hổ)."
    assert any("cụm khó hiểu" in e for e in kiem_loi_luan(a))


def test_loi_the_cung_moi():
    """Ý thế cung: ý trước, tên sách trong ngoặc; người hỏi nói thuận lợi / bất lợi, vai khác nói mạnh / yếu."""
    assert LL.loi_cach("Phần của bạn", "Hưu trá", True) == "Phần của bạn có dấu hiệu tốt (tên sách: Hưu trá)"
    assert LL.loi_vuong("Hướng này", "Tù", False) == "Hướng này trái thời điểm trong năm, kém sức (tên sách: thế Tù)"
    assert LL.loi_khong("Phần của bệnh", "giờ") == "Phần của bệnh đang “trống”, chưa đủ sức (tên sách: Không vong theo giờ)"
    assert LL._loi_the(-1) == "hơi bất lợi" and LL._loi_the(-1, la_ta=False) == "hơi yếu"
    assert LL._loi_the(3) == "thuận lợi rõ" and LL._loi_the(3, la_ta=False) == "mạnh rõ"


def _the_gia(diem, ten="bạn"):
    return [{"vai": "x", "ten": ten, "la_ta": ten in LL.TEN_TA, "diem": diem, "nghieng": "tot" if diem > 0 else "xau",
             "y": [], "dem": {"cat": max(diem, 0), "hung": max(-diem, 0), "vuong": 0, "suy": 0, "khong": 1}}]


def test_hoan_canh_nguoc_ket_luan_noi_ro(monkeypatch):
    """S2 sau anh Dũng chốt 17/12/2026 (SD-4 câu 2 A): kết luận tốt mà hoàn cảnh chung hơi bất lợi → dòng hoàn cảnh KHÔNG lên
    tầng 1, chỉ ở Vì sao. Ca cố ý sai: hoàn cảnh cùng chiều (thuận lợi) → có dòng hoàn cảnh ở tầng 1."""
    monkeypatch.setattr(LL, "the_cung", lambda *a, **k: _the_gia(-1))
    ll = _ll(T1, "DT-TJ", vai_ta="主")["loi_luan"]
    assert ll["nghieng"] == "tot"
    assert not any(s.startswith("Hoàn cảnh chung của bạn") for s in ll["ket_qua"])
    y = next(y for y in ll["vi_sao"] if y["ma"] == "LL-TC-01")
    assert y["loi"] == "Tóm lại phần của bạn: hơi bất lợi (1 dấu hiệu xấu; đang “trống”)."
    monkeypatch.setattr(LL, "the_cung", lambda *a, **k: _the_gia(1))
    ll = _ll(T1, "DT-TJ", vai_ta="主")["loi_luan"]
    assert any(s.startswith("Hoàn cảnh chung của bạn lúc này: hơi thuận lợi") for s in ll["ket_qua"])


@pytest.mark.parametrize("ng, diem, mong", [("tot", 1, True), ("tot", -1, False), ("tot", 0, False), ("xau", -2, True),
                                            ("xau", 2, False), ("chua_ro", -3, True), ("lan", 2, True)])
def test_cung_chieu_the(ng, diem, mong):
    assert LL.cung_chieu_the(ng, diem) is mong


def test_nam_sinh_noi_ro_cua_ai():
    """S9: lời xin năm sinh ở tầng 1 nói của ai (ba hệ)."""
    v = LL.VaoLoiLuan(*([None] * 10), nien_loi="Nhập năm sinh của người đi xa để xét thêm điều sách nêu theo năm sinh.")
    assert v.nien_ten == "năm sinh của người đi xa"
    v = LL.VaoLoiLuan(*([None] * 10))
    assert v.nien_ten == "năm sinh"   # lời không theo mẫu: giữ nguyên


# ---------------------------------------------------------------- T3: câu gộp và số hướng

def test_gop_cung_chieu_noi_cho_xem():
    from kmdg.nhan_cau_bang import NHAN_CAU
    ma = [k for k, v in NHAN_CAU.items() if v[0] == "cat" and k.startswith("DT-")][:3]
    c = [type("C", (), {"ma": m, "khoa": None})() for m in ma]
    s = LL._nghia(c, n=2)
    assert s.endswith("(và 1 ý cùng chiều khác, xem phần Vì sao)")


def _so_huong_tang_1(cau: str) -> int:
    so = sum(cau.count(PHUONG[p]) for p in PHUONG)
    m = re.search(r"còn (\d+) hướng cùng loại", cau)
    return so + (int(m.group(1)) if m else 0)


def _gy(nen: int, tranh: int) -> dict:
    cung = sorted(G.HUONG_8)
    xep = ["nen"] * nen + ["tranh"] * tranh + ["chua_ro"] * (8 - nen - tranh)
    return {"che_do": "xuat_hanh", "huong": [{"cung": p, "xep": x} for p, x in zip(cung, xep)],
            "hang_dau": {"nen": cung[:min(nen, 2)], "tranh": cung[nen:nen + min(tranh, 2)]}, "ban_than": None}


@pytest.mark.parametrize("nen, tranh", [(1, 0), (3, 0), (2, 4), (0, 3), (5, 3)])
def test_so_huong_tang_1_khop_muc_huong(nen, tranh):
    s = G.cau_tang_1(_gy(nen, tranh), None)
    phan = s.split("; ")
    if nen:
        assert _so_huong_tang_1(phan[0]) == nen, s
    if tranh:
        assert _so_huong_tang_1(phan[-1]) == tranh, s


def test_so_huong_ca_co_y_sai(monkeypatch):
    """Ca cố ý sai: kể như cũ (chỉ 2 hướng đầu, không nói số còn lại) → số hướng tầng 1 lệch mục Hướng."""
    monkeypatch.setattr(G, "ke_huong", lambda gy, xep, ds: " và ".join(PHUONG[p] for p in ds))
    s = G.cau_tang_1(_gy(3, 0), None)
    assert _so_huong_tang_1(s) != 3


def test_so_huong_ban_that():
    """Bàn thật Phi Bàn, Dương Bàn: mọi mục có hướng, tầng 1 kể đủ số hướng `nen` (thuận nhất + còn lại)."""
    from kmdg import l5_duong_ban_dung_than as D
    from kmdg.l5_dung_than import MUC
    from kmdg.nhan_cau_bang import CHE_DO_HUONG
    kiem = 0
    for ma in [m for m in MUC if CHE_DO_HUONG.get(m) in ("sach", "xuat_hanh")][:20]:
        ld = _ll(GY, ma)
        gy, kq = ld["goi_y_huong"], ld["loi_luan"]["ket_qua"]
        so = sum(h["xep"] == "nen" for h in gy["huong"])
        cau = next((s for s in kq if "thuận nhất là" in s), None)
        if so and cau:
            kiem += 1
            assert _so_huong_tang_1(cau.split("thuận nhất là", 1)[1].split(";")[0]) == so, (ma, cau)
    for ma in [m for m in D.MUC if CHE_DO_HUONG.get(m) in ("sach", "xuat_hanh")]:
        ld = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=GY, muc=ma)["luan_doan"]
        gy, kq = ld["goi_y_huong"], ld["loi_luan"]["ket_qua"]
        so = sum(h["xep"] == "nen" for h in gy["huong"])
        cau = next((s for s in kq if "thuận nhất là" in s), None)
        if so and cau:
            kiem += 1
            assert _so_huong_tang_1(cau.split("thuận nhất là", 1)[1].split(";")[0]) == so, (ma, cau)
    assert kiem >= 5


# ---------------------------------------------------------------- T1: chỉ đổi lời

def test_khung_bo_loi_bat_doi_ngoai_loi():
    """Ca cố ý sai cho T1: đổi một khóa ngoài lời (nghieng, xep) → md5 khung đổi; đổi lời → không đổi."""
    ld = _ll(T1, "DT-TJ", vai_ta="主")
    goc = K.md5(K.bo_loi(ld))
    a = copy.deepcopy(ld)
    a["loi_luan"]["ket_qua"] = ["lời khác."]
    a["loi_luan"]["vi_sao"][0]["loi"] = "lời khác."
    assert K.md5(K.bo_loi(a)) == goc
    b = copy.deepcopy(ld)
    b["loi_luan"]["nghieng"] = "xau" if ld["loi_luan"]["nghieng"] != "xau" else "tot"
    assert K.md5(K.bo_loi(b)) != goc
    c = copy.deepcopy(ld)
    c["loi_luan"]["vi_sao"][0]["ma"] = "LL-KHAC"
    assert K.md5(K.bo_loi(c)) != goc


def test_khung_bat_bang_phuong_nguon_va_kieu():
    """Codex vòng 1 điểm 1 (ca cố ý sai): bảng phương theo cung (`quyet_sach.phuong`, có nguồn), trạng thái nguồn, kiểu của
    `ket_qua` đổi → md5 khung phải đổi."""
    ld = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=GY, muc="DB-JB")["luan_doan"]
    assert isinstance(ld["quyet_sach"]["phuong"], dict) and ld["quyet_sach"]["phuong"]
    goc = K.md5(K.bo_loi(ld))
    a = copy.deepcopy(ld)
    a["quyet_sach"]["phuong"] = {}
    assert K.md5(K.bo_loi(a)) != goc
    b = copy.deepcopy(ld)
    b["loi_luan"]["vi_sao"][0]["nguon"]["trang_thai"] = "khác"
    assert K.md5(K.bo_loi(b)) != goc
    c = copy.deepcopy(ld)
    c["loi_luan"]["ket_qua"] = " ".join(c["loi_luan"]["ket_qua"])
    assert K.md5(K.bo_loi(c)) != goc


@pytest.mark.slow
def test_khung_ngoai_loi_khong_doi():
    """T1: 2.316 ca ba hệ (mọi mục × 6 thời điểm + 3 mục Phi Bàn × 360 giờ) — phần ngoài lời giống bản chụp (main 770481f; chụp
    lại 17/12 tối sau quyết định E-e / SD-4: 7 ca Dương Bàn đổi có chủ đích, bao-cao/luot-sd4/khung_lech_quyet_dinh_17_12.txt)."""
    truoc = json.loads(K.TEP.read_text(encoding="utf-8"))
    assert len(truoc) == 2316
    lech = K.so(truoc, K.chup())
    assert not lech, lech[:10]

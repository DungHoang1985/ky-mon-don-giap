# -*- coding: utf-8 -*-
"""Bốn điều bất biến của phần nhìn thấy ngay (cong_cu/bat_bien_nhin_ngay.py; Thủy Còi quyết 23/12/2026 sau khi Gemini soát 4b38bce): chạy trên
mẫu của bộ quét và trên lượt ngẫu nhiên có nhập liệu. Mỗi điều có ca cố ý sai, sửa từ đầu ra thật, phải trượt đúng điều ấy."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cong_cu"))
import bat_bien_nhin_ngay as BB  # noqa: E402
import quet_tra_loi as Q  # noqa: E402

from kmdg import xuat_json as X  # noqa: E402

# ca Gemini nêu (mục I) và ca mẫu: chạy ở lớp nhanh
CA = [("DT-SL", "2027-01-05T07:15"), ("DT-JE", "2027-03-21T09:05"), ("DT-JE", "2027-07-02T23:35"), ("DB-DK", "2027-06-18T19:15"), ("DB-DK", "2027-02-05T07:15"),
      ("DT-BJ", "2027-03-21T09:05"), ("DT-CY", "2027-03-21T09:05"), ("DT-NY", "2027-06-04T13:15"), ("DT-QN", "2027-03-02T14:15"), ("DT-CH", "2027-01-22T19:15"),
      ("DT-FM", "2027-04-18T19:15"), ("DT-KC", "2027-02-27T13:15"), ("DT-GS", "2027-01-22T19:15"), ("DB-GZ", "2026-12-08T17:45"), ("DT-GY", "2027-02-21T09:15"),
      ("DT-KC", "2027-02-21T09:15"), ("DT-QM", "2027-06-04T13:15"), ("DT-VC", "2027-02-21T09:15"), ("DB-GZ", "2027-04-18T19:15"), ("DT-GY", "2027-01-22T19:15"),
      ("DB-DK", "2027-02-21T09:15"), ("MP-QC", "2027-02-21T09:15"), ("MP-TT", "2028-07-22T09:52")]


@pytest.fixture(autouse=True)
def khong_viet_hoa(monkeypatch):
    monkeypatch.setattr(X, "them_viet", lambda x: x)      # không đụng loi_luan, chiếm phần lớn thời gian


@pytest.mark.parametrize("muc, t", CA, ids=[f"{m}-{t[:10]}" for m, t in CA])
def test_ca_gemini_va_ca_mau(muc, t):
    assert BB.bat_bien(muc, t + ":00+07:00") == []


def test_muoi_mot_muc_phi_ban_xin_dung_o_ngay_sinh():
    """NẶNG 3: từng xin «năm sinh» ở 11 mục chỉ ngày sinh đổi được kết luận; DT-CY cần cả hai thì mỗi ô một dòng, một nút."""
    ngay = 0
    for muc in ("DT-BE", "DT-BJ", "DT-DM", "DT-LY", "DT-QG", "DT-SK", "DT-TS", "DT-WK", "DT-XQ", "DT-XW", "DT-ZB"):
        for t in ("2027-03-21T09:05:00+07:00", "2027-02-21T09:15:00+07:00"):
            ld = BB.goi(muc, t)
            assert BB.xin_nhap_dung(muc, t, {}, ld) == [], (muc, t)
            ngay += any(e.get("khoa") == "ngay_sinh" for e in ld["loi_luan"]["nhin_ngay"])
    assert ngay >= 8
    xin = [e for e in BB.goi("DT-CY", "2027-03-21T09:05:00+07:00")["loi_luan"]["nhin_ngay"] if e["phan"] == "doi_ket_luan"]
    assert [(e["khoa"], e["ca_hai"]) for e in xin] == [("nien_menh", True), ("ngay_sinh", True)]


def _sua(ld, ham):
    ld = copy.deepcopy(ld)
    ham(ld["loi_luan"]["nhin_ngay"], ld)
    return ld


def _bo(chu):
    return lambda nn, ld: nn.__setitem__(slice(None), [e for e in nn if chu not in e["loi"]])


def _thay(a, b):
    def f(nn, ld):
        so = [e for e in nn if a in e["loi"]]
        assert so
        for e in so:
            e["loi"] = e["loi"].replace(a, b)
    return f


def _doi_khoa(nn, ld):
    next(e for e in nn if e.get("khoa") == "ngay_sinh")["khoa"] = "nien_menh"


def _cuoi(nn, ld):
    nn.append(nn.pop(next(i for i, e in enumerate(nn) if "Lời chung" in e["loi"])))


SAI = {
    "a_mat_canh_bao": ("DT-NY", "2027-06-04T13:15", _bo("Lời chung cho lúc này"), "(a) mất cảnh báo"),
    "a_mat_dieu_kien_tam": ("DT-FM", "2027-04-18T19:15", _bo("máy chưa xét được"), "(a) mất điều kiện: còn điều"),
    "a_mat_loi_phu": ("DT-GS", "2027-01-22T19:15", _thay("chỉ có lời phụ và ", ""), "(a) mất điều kiện: chỉ theo lời phụ"),
    "a_mat_nhac_loi_khuyen": ("DT-GY", "2027-02-21T09:15", _thay("Lời khuyên chính vẫn là:", "Vậy"), "(a) mất câu nhắc"),
    "a_canh_bao_sau_nen_lam": ("DT-CY", "2027-01-22T19:15", _cuoi, "đứng sau Nên làm"),
    "b_khuyen_huong_xau": ("DB-DK", "2027-06-18T19:15", _thay("hướng Đông Bắc và Nam (tính từ chỗ bạn xuất phát) đỡ hơn",
                                                              "nơi đến nên ở hướng Đông Bắc và Nam (tính từ chỗ bạn xuất phát), đỡ hơn"), "(b) khuyên hướng Đông Bắc"),
    "c_sai_o": ("DT-BJ", "2027-03-21T09:05", _doi_khoa, "(c) xin nien_menh"),
    "c_giau_huong": ("DT-JE", "2027-03-21T09:05", _bo("Nơi đến ở năm hướng"), "(c) hướng đổi được kết luận"),
    "d_mot_chieu": ("DT-SL", "2027-01-05T07:15", _thay("Sách nói khá rõ, còn điểm cần lưu ý", "Sách nói rõ, chỉ một chiều"), "(d) nói rõ một chiều"),
    "d_chua_nen_khi_thuan": ("DT-SL", "2027-01-05T07:15", _thay("nhưng riêng bạn lúc này thì nên hoãn nếu được", "nhưng chưa nên lên đường lúc này"), "(d) «chưa nên»"),
    "d_ra_lenh": ("DB-GZ", "2026-12-08T17:45", _thay("là hướng sách xếp thuận", "thì nên đi"), "(d) ra lệnh"),
    "d_doi_huong": ("DT-JE", "2027-03-21T09:05", _thay("Đi đâu cũng kém lợi", "Đi đâu cũng kém lợi, đổi hướng cũng không thành thuận"), "(d) nói đổi hướng"),
}


@pytest.mark.parametrize("ten", SAI)
def test_ca_co_y_sai(ten):
    muc, t, lam, mong = SAI[ten]
    t += ":00+07:00"
    ld = BB.goi(muc, t)
    assert BB.bat_bien(muc, t, ld=ld) == []
    loi = BB.bat_bien(muc, t, ld=_sua(ld, lam))
    assert any(mong in e for e in loi), (ten, loi)


def test_canh_bao_la_phai_bi_bat():
    ld = _sua(BB.goi("DT-NY", "2027-06-04T13:15:00+07:00"), lambda nn, ld: ld["loi_luan"]["canh_bao_toan_ban"].append("Dấu lạ chưa khai"))
    assert any("cảnh báo lạ" in e for e in BB.du_canh_bao(ld))


def test_ngau_nhien_nhanh():
    ca = BB.ca_ngau_nhien(120)
    assert {o for _, _, k in ca for o in k} == {"nien_menh", "ngay_sinh", "huong", "vai_ta"}
    _chay(ca)


def _chay(ca):
    loi, so = [], 0
    for muc, t, k in ca:
        try:
            ld = BB.goi(muc, t, **k)
        except ValueError:          # sách định sẵn phía, không nhận phía ngược lại
            continue
        so += 1
        loi += [f"{muc} {t} {k}: {e}" for e in BB.bat_bien(muc, t, k, ld)]
    assert so > 0.95 * len(ca) and not loi, loi[:8]


@pytest.mark.slow
@pytest.mark.parametrize("i", range(3))
def test_bo_quet(i):
    _chay([(m, t, {}) for _, m, t in Q.cac_ca(X)][i::3])


@pytest.mark.slow
def test_ngau_nhien_co_nhap():
    _chay(BB.ca_ngau_nhien(1500, 1223))

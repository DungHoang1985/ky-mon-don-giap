"""Hậu kiểm lời đọc ở cả ba hệ, kể cả Chuyên sâu. Mỗi lỗi cài vào phải bị chính phép quét bắt."""
import re
from datetime import datetime, timedelta

import pytest

from kmdg import ten_viet as TV
from kmdg import xuat_json as X


def _cac_ban():
    goc = datetime.fromisoformat("2023-01-01T00:00:00+07:00")
    he = [(X.muc_json(), X.lap_luan_doan_json, "nien_menh"),
          (X.muc_chuyen_ban_json(), X.lap_luan_doan_muc_chuyen_ban_json, "nam_menh"),
          (X.muc_minh_phap_json(), X.lap_luan_doan_muc_minh_phap_json, "nien_menh")]
    for i in range(6):
        t = (goc + timedelta(hours=2 * 7 * i)).isoformat()  # bước 7 giờ can chi, nguyên tố cùng nhau với 60
        for ds, lap, khoa in he:
            for m in ds:
                kw = {khoa: "甲子"} if i % 2 else {}
                if m["ma"] == "MP-LR":
                    kw["cung_phuong"] = 7
                yield (t, m["ma"]), lap(t, m["ma"], **kw)


def _kiem_loi(x, duong=(), loi=False):
    """Mọi giá trị _viet, lời luận / hướng và trường đọc trực tiếp khi không có bản Việt."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "ghi_chu_ky_thuat":
                continue
            hien = loi or k.endswith("_viet") or k in ("loi_luan", "goi_y_huong")
            if hien or k + "_viet" not in x:
                _kiem_loi(v, duong + (k,), hien)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            _kiem_loi(v, duong + (i,), loi)
    elif isinstance(x, str):
        assert not re.search(r"@\d+|OCR in", x), (duong, x)


def _kiem_ung_ky(ban, ca=()):
    """B2(i): khi nghieng không phải tot / xau thì không phát dòng ứng kỳ (L5M-DT-46 / «ứng nghiệm») ở bất kỳ lớp nào."""
    ll = (ban.get("luan_doan") or {}).get("loi_luan")
    if not ll or ll.get("nghieng") in ("tot", "xau"):
        return
    for y in ll.get("vi_sao", ()):
        assert y.get("ma") != "L5M-DT-46" and "ứng nghiệm" not in y.get("loi", ""), (ca, ll["nghieng"], y)


def _kiem_dong_dau_ket_qua(ban, ca=()):
    """Mẫu 14 MP (18/12/2026): nghieng ∈ {tot, xau} thì dòng đầu Kết quả phải khớp chiều kết luận, không được là câu «không kết luận»."""
    ll = (ban.get("luan_doan") or {}).get("loi_luan")
    if not ll:
        return
    ng = ll.get("nghieng")
    if ng not in ("tot", "xau"):
        return
    dau = (ll.get("ket_qua") or [""])[0]
    mong = "Nghiêng về tốt" if ng == "tot" else "Nghiêng về xấu"
    assert dau.startswith(mong) and "không kết luận" not in dau, (ca, ng, dau)


def _kiem_thuan_nghich_cau_dan(ban, ca=()):
    """Việc 4 (anh Dũng chọn A, 18/12/2026): nhánh thuận + nghịch cùng áp có đúng một câu dặn riêng ngay sau ở Kết quả;
    ca chỉ thuận / chỉ nghịch không được có câu dặn này."""
    from kmdg import loi_luan as LL
    ll = (ban.get("luan_doan") or {}).get("loi_luan")
    if not ll:
        return
    kq = ll.get("ket_qua") or []
    dan = LL.CAU_HUONG_DAN_THUAN_NGHICH + "."
    if kq and kq[0].startswith("Sách có câu nói thuận và câu nói nghịch"):
        assert len(kq) >= 2 and kq[1] == dan, (ca, kq)
        assert not any(s.startswith(LL.CAU_HUONG_DAN) for s in kq), (ca, kq)
    else:
        assert dan not in kq, (ca, ll.get("nghieng"), kq)


@pytest.mark.slow
def test_quet_ba_he():
    for ca, ban in _cac_ban():
        _kiem_loi(ban, ca)
        _kiem_ung_ky(ban, ca)
        _kiem_dong_dau_ket_qua(ban, ca)
        _kiem_thuan_nghich_cau_dan(ban, ca)


def test_viec4_thuan_nghich_ban_hang_va_chi_thuan():
    """Việc 4: DB-MM (Bán hàng) 28/08/2026 05:27 (TKCM tr. 232) giữ câu thuận + nghịch và hai câu ở Vì sao, thêm ngay sau ở Kết quả
    câu dặn riêng (chỉ một câu dặn); ca chỉ thuận (DB-MM 29/08/2026 07:27) không có câu dặn."""
    from kmdg import loi_luan as LL
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-08-28T05:27:00+07:00", "DB-MM")
    ll = r["luan_doan"]["loi_luan"]
    assert ll["nghieng"] == "lan"
    assert ll["ket_qua"][0].startswith("Sách có câu nói thuận và câu nói nghịch")
    assert ll["ket_qua"][1] == ("Lần này sách cho cả dấu hiệu tốt lẫn xấu — nên hỏi lại vào một giờ khác, "
                                "hoặc xem hai dấu hiệu ở phần Vì sao để tự cân.")
    assert not any(s.startswith(LL.CAU_HUONG_DAN) for s in ll["ket_qua"])
    sach = {y["ma"] for y in ll["vi_sao"] if y["loai"] == "sach" and y["lop_hien"] == "chinh"}
    assert {"L5D-MM-02", "L5D-MM-06"} <= sach
    assert LL.kiem_loi_luan(ll) == []
    _kiem_thuan_nghich_cau_dan(r, ("DB-MM",))

    tot = X.lap_luan_doan_muc_chuyen_ban_json("2026-08-29T07:27:00+07:00", "DB-MM")
    assert tot["luan_doan"]["loi_luan"]["nghieng"] == "tot"
    assert not any(s.startswith((LL.CAU_HUONG_DAN, LL.CAU_HUONG_DAN_THUAN_NGHICH)) for s in tot["luan_doan"]["loi_luan"]["ket_qua"])
    _kiem_thuan_nghich_cau_dan(tot, ("DB-MM-tot",))


@pytest.mark.parametrize("kq, ng", [
    (["Sách có câu nói thuận và câu nói nghịch cho lúc này — chưa đủ căn cứ để nói tốt hay xấu (các câu ở phần Vì sao)."], "lan"),
    (["Sách có câu nói thuận và câu nói nghịch cho lúc này — chưa đủ căn cứ để nói tốt hay xấu (các câu ở phần Vì sao).",
      "Lần này sách cho cả dấu hiệu tốt lẫn xấu — nên hỏi lại vào một giờ khác, hoặc xem hai dấu hiệu ở phần Vì sao để tự cân.",
      "Lần này sách chưa cho câu trả lời rõ cho việc bạn hỏi — có thể hỏi lại vào một giờ khác."], "lan"),
    (["Nghiêng về tốt: hàng bán được.",
      "Lần này sách cho cả dấu hiệu tốt lẫn xấu — nên hỏi lại vào một giờ khác, hoặc xem hai dấu hiệu ở phần Vì sao để tự cân."], "tot"),
])
def test_viec4_thuan_nghich_co_y_sai(kq, ng):
    """Ca cố ý sai: thiếu câu dặn, lặp cả CAU_HUONG_DAN, hoặc hiện câu dặn ở ca chỉ thuận → phép kiểm phải trượt."""
    sai = {"luan_doan": {"loi_luan": {"nghieng": ng, "ket_qua": kq}}}
    with pytest.raises(AssertionError):
        _kiem_thuan_nghich_cau_dan(sai, ("co_y_sai",))


def test_mau_14_minh_phap_dong_dau_khop_nghieng():
    """Mẫu 14 MP (Đường đi tốt xấu, 03/08/2025 05:27, năm sinh Giáp Tý): dòng đầu Kết quả khớp nghieng=xau, câu mô tả đứng sau."""
    r = X.lap_luan_doan_muc_minh_phap_json("2025-08-03T05:27:00+07:00", "MP-LT", nien_menh="甲子")
    ll = r["luan_doan"]["loi_luan"]
    assert ll["nghieng"] == "xau"
    assert ll["ket_qua"][0].startswith("Nghiêng về xấu")
    assert "không kết luận" not in ll["ket_qua"][0]
    assert ll["ket_qua"][1].startswith("Sách ghi: bạn khắc chế đường đi")
    _kiem_dong_dau_ket_qua(r, ("mau_14",))

    # ca chỉ có câu trung tính (nghieng=chua_ro) vẫn giữ «Sách ghi: …» ở dòng đầu
    ts = X.lap_luan_doan_muc_chuyen_ban_json("2024-02-19T09:27:00+07:00", "DB-TS")["luan_doan"]["loi_luan"]
    assert ts["nghieng"] == "chua_ro" and ts["ket_qua"][0].startswith("Sách ghi:")


@pytest.mark.parametrize("ng, dau", [
    ("xau", "Sách ghi: bạn khắc chế đường đi (chỉ mô tả sự việc, không kết luận tốt hay xấu)."),
    ("tot", "Sách ghi: thai là con trai (chỉ mô tả sự việc, không kết luận tốt hay xấu)."),
    ("xau", "Nghiêng về tốt: việc thành."),
])
def test_dong_dau_ket_qua_co_y_sai(ng, dau):
    """Ca cố ý sai: dòng đầu Kết quả là câu «không kết luận» hoặc ngược chiều nghieng → phép kiểm phải trượt."""
    sai = {"luan_doan": {"loi_luan": {"nghieng": ng, "ket_qua": [dau]}}}
    with pytest.raises(AssertionError):
        _kiem_dong_dau_ket_qua(sai, ("co_y_sai",))


def test_b2i_ung_ky_chua_kl_khong_phat():
    """B2(i): Minh Pháp chưa rõ (chua_ro) và lẫn (lan) không phát L5M-DT-46 ở bất kỳ lớp nào; có kết luận (xau) vẫn phát ở chinh."""
    kl = X.lap_luan_doan_muc_minh_phap_json("2025-05-25T23:35:00+07:00", "MP-TZ", nien_menh="庚午")
    assert kl["luan_doan"]["loi_luan"]["nghieng"] == "xau"
    uk = [y for y in kl["luan_doan"]["loi_luan"]["vi_sao"] if y["ma"] == "L5M-DT-46"]
    assert len(uk) == 1 and uk[0]["lop_hien"] == "chinh" and "gần nhất" in uk[0]["loi"]

    cr = X.lap_luan_doan_muc_minh_phap_json("2025-05-25T01:35:00+07:00", "MP-TZ", nien_menh="庚午")
    assert cr["luan_doan"]["loi_luan"]["nghieng"] == "chua_ro"
    _kiem_ung_ky(cr, ("chua_ro",))

    lan = X.lap_luan_doan_muc_minh_phap_json("2025-01-01T01:00:00+07:00", "MP-QC", nien_menh="甲子")
    assert lan["luan_doan"]["loi_luan"]["nghieng"] == "lan"
    _kiem_ung_ky(lan, ("lan",))


@pytest.mark.parametrize("ng, lop", [("chua_ro", "chuyen_sau"), ("lan", "chuyen_sau"), ("chua_ro", "chinh")])
def test_b2i_ung_ky_co_y_sai(ng, lop):
    """Ca cố ý sai: vẫn phát L5M-DT-46 (dù ở Chuyên sâu) khi chưa kết luận → phép kiểm phải trượt."""
    sai = {"luan_doan": {"loi_luan": {"nghieng": ng, "vi_sao": [
        {"loai": "sach", "ma": "L5M-DT-46", "lop_hien": lop, "loi": "Nếu việc ứng nghiệm, thường vào ngày mang can Giáp."}]}}}
    with pytest.raises(AssertionError):
        _kiem_ung_ky(sai, ("co_y_sai",))


def test_dem_mau_doc_thu_dem_ca_chuyen_sau():
    """dem_mau_doc_thu.py phải đếm dòng «ứng nghiệm» cả ở mục Chuyên sâu (không bỏ sót như bản cũ)."""
    import importlib.util
    from pathlib import Path
    p = Path(__file__).resolve().parents[2] / "bao-cao" / "luot-sd4" / "dem_mau_doc_thu.py"
    spec = importlib.util.spec_from_file_location("dem_mau_doc_thu", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mau = (
        "# Mẫu\n\n## Mẫu 1: Việc thử — 01/01/2025 01:00\n"
        "**Kết quả (tầng 1):**\n- Lần này sách chưa có câu nào đủ căn cứ.\n\n"
        "**Vì sao (tầng 2):**\n- [Suy luận] Chưa rõ.\n\n"
        "**Chuyên sâu (web đóng sẵn, bấm mới mở):**\n"
        "- [Sách] Nếu việc ứng nghiệm, thường vào ngày mang can Giáp.\n"
    )
    ms = mod.tach(mau)
    assert mod.dem_ung_khong_kl(ms) == (1, 0, 1)
    # ca cố ý sai: bỏ mục Chuyên sâu thì không còn bắt được (đối chứng)
    assert mod.dem_ung_khong_kl([dict(ms[0], cs=[])]) == (0, 0, 0)


def test_dt_tj_giu_goc_va_tach_ghi_chu():
    ld = X.lap_luan_doan_json("2023-01-01T00:00+07:00", "DT-TJ")["luan_doan"]
    c = next(c for c in ld["khong_ap"] if c["ma"] == "DT-TJ-02")
    assert c["ghi_chu_ky_thuat"] == c["ghi_chu"] == "OCR in 官 thay 宫"
    assert c["ghi_chu_viet"] == "" and "ghi_chu_ky_thuat_viet" not in c
    for d in c["thieu"] + c["dieu_kien"]:
        assert "sao:辅@4(thiên bàn)" in d["bang_chung"]
        assert "sao Thiên Phụ (cung 4, thiên bàn)" in d["bang_chung_viet"]
        assert "sao Thiên Xung (cung 3, thiên bàn)" in d["bang_chung_viet"]
    assert TV.them_viet(c) == c
    assert TV.them_viet({"loi": ["sao Thiên Phụ@4(thiên bàn)"]})["loi_viet"] == ["sao Thiên Phụ (cung 4, thiên bàn)"]


@pytest.mark.parametrize("sai", [
    {"thieu": [{"bang_chung_viet": ["sao Thiên Phụ@4(thiên bàn)"]}]},
    {"ghi_chu_viet": "OCR in quan thay cung"},
    {"loi_luan": {"vi_sao": [{"loi": "sao Thiên Phụ@4(thiên bàn)", "lop_hien": "chuyen_sau"}]}},
])
def test_ky_hieu_co_y_sai(sai):
    with pytest.raises(AssertionError):
        _kiem_loi(sai)

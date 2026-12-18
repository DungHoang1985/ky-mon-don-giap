# -*- coding: utf-8 -*-
"""SD-4 sau đọc thử (bao-cao/luot-sd4/DE_XUAT_SAU_DOC_THU.md; Thủy Còi duyệt A–D 17/12/2026 theo quyền anh Dũng giao): đổi cách
hiện kết quả, không đổi luận (khung 2.316 ca: cong_cu/sd4_khung.py, test_sd4_loi_de_hieu.test_khung_ngoai_loi_khong_doi).
A: câu ứng kỳ Minh Pháp chỉ ở lớp chính và kể ngày khi có kết luận. B: mỗi ý Vì sao có `lop_hien` (chinh / chuyen_sau) và
`ten_cach` (tên cách cổ tách khỏi lời); lớp chính ≤ 3 dấu hiệu hoàn cảnh của vai chính. C: câu hướng dẫn khi sách không kết luận.
Ca cố ý sai: test_lop_ca_co_y_sai và 4 chỗ hỏng «sd4dt-*» của cong_cu/thu_lam_hong.py (bộ sd4)."""
import pytest

from kmdg import loi_luan as LL
from kmdg import xuat_json as X

T3 = "2026-01-05T06:35:00+07:00"      # DT-HN: câu thuận + câu nghịch cùng áp; bên nữ / bên nam đều có hoàn cảnh
T_TS = "2024-02-19T09:27:00+07:00"    # DB-TS thời tiết: sách mô tả, không tốt / xấu
T_MP_KL = "2025-05-25T23:35:00+07:00"  # MP-TZ: nghiêng xấu, có câu ứng kỳ
T_MP_IM = "2025-05-25T01:35:00+07:00"  # MP-TZ: chưa rõ, có câu ứng kỳ


def _pb(t=T3, muc="DT-HN"):
    return X.lap_luan_doan_json(t, muc, vai_ta="主")["luan_doan"]["loi_luan"]


def _mp(t):
    return X.lap_luan_doan_muc_minh_phap_json(thoi_diem=t, muc="MP-TZ", nien_menh="庚午")["luan_doan"]["loi_luan"]


def _db(t=T_TS, muc="DB-TS"):
    return X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc=muc)["luan_doan"]["loi_luan"]


MAU = [lambda: _pb(), lambda: _pb("2026-01-04T03:35:00+07:00", "DT-TJ"), lambda: _mp(T_MP_KL), lambda: _mp(T_MP_IM),
       lambda: _db(), lambda: _db("2023-04-25T04:36:00+07:00", "DB-HH")]


# ---------------------------------------------------------------- B: khóa lop_hien, ten_cach; lời không còn tên sách

@pytest.mark.parametrize("i", range(len(MAU)))
def test_moi_y_co_lop_va_ten_cach(i):
    for y in MAU[i]()["vi_sao"]:
        assert y["lop_hien"] in ("chinh", "chuyen_sau"), y
        assert "ten_cach" in y and "(tên sách:" not in y["loi"], y


def test_ten_cach_tach_dung():
    y = LL.tach_ten_sach({"loi": "Phần của bạn có dấu hiệu xấu (tên sách: Thiên võng tứ trương (lưới trời giăng bốn phía)) — theo X"})
    assert y == {"loi": "Phần của bạn có dấu hiệu xấu — theo X", "ten_cach": "Thiên võng tứ trương (lưới trời giăng bốn phía)"}
    assert LL.tach_ten_sach({"loi": "không có"})["ten_cach"] is None


def test_lop_chinh_chi_vai_chinh_toi_da_3():
    """DT-HN 05/01/2026: không vai nào là «bạn» → vai chính = vai đầu (bên nữ). Hoàn cảnh bên nam và «Tóm lại phần của bên nam» vào
    Chuyên sâu; dòng trùng lời của vai chính cũng vào Chuyên sâu."""
    vs = _pb()["vi_sao"]
    chinh = [y for y in vs if y["lop_hien"] == "chinh" and y["loai"] == "bo_tro"]
    assert 1 <= len(chinh) <= LL.SO_Y_HOAN_CANH_CHINH and all("bên nữ" in y["loi"] for y in chinh)
    assert len({y["loi"].split(" — theo ")[0] for y in chinh}) == len(chinh)
    assert all(y["lop_hien"] == "chuyen_sau" for y in vs if "bên nam" in y["loi"])
    assert all(y["lop_hien"] == "chinh" for y in vs if y["loai"] in ("sach", "thieu"))


def test_lop_ca_co_y_sai(monkeypatch):
    monkeypatch.setattr(LL, "SO_Y_HOAN_CANH_CHINH", 99)
    vs = _pb()["vi_sao"]
    assert len({y["loi"].split(" — theo ")[0] for y in vs if y["lop_hien"] == "chinh" and y["loai"] == "bo_tro"}) == \
        len([y for y in vs if y["lop_hien"] == "chinh" and y["loai"] == "bo_tro"])   # vẫn khử lời trùng
    monkeypatch.setattr(LL, "xep_lop", lambda vs, *a: [LL.tach_ten_sach(y) | {"lop_hien": "chinh"} for y in vs])
    with pytest.raises(AssertionError):
        test_lop_chinh_chi_vai_chinh_toi_da_3()


# ---------------------------------------------------------------- A: ngày ứng nghiệm chỉ khi có kết luận

def test_ung_ky_co_ket_luan_o_lop_chinh_co_ngay():
    ll = _mp(T_MP_KL)
    y = next(y for y in ll["vi_sao"] if y["ma"] == "L5M-DT-46")
    assert ll["nghieng"] == "xau" and y["lop_hien"] == "chinh" and "gần nhất" in y["loi"]


def test_ung_ky_chua_ket_luan_khong_phat():
    """B2(i) 18/12/2026: chưa có kết luận tốt / xấu thì không phát dòng L5M-DT-46 ở bất kỳ lớp nào (kể cả Chuyên sâu)."""
    ll = _mp(T_MP_IM)
    assert ll["nghieng"] not in ("tot", "xau")
    assert not any(y["ma"] == "L5M-DT-46" or "ứng nghiệm" in y["loi"] for y in ll["vi_sao"])


# ---------------------------------------------------------------- C: câu hướng dẫn khi sách không kết luận

def test_huong_dan_khi_thuan_nghich():
    """Anh Dũng chọn A (18/12/2026): thuận + nghịch dùng CAU_HUONG_DAN_THUAN_NGHICH ngay sau câu mở, không lặp CAU_HUONG_DAN;
    ca chua_ro (không phải thuận + nghịch) vẫn dùng CAU_HUONG_DAN."""
    kq = _pb()["ket_qua"]
    assert kq[0].startswith("Sách có câu nói thuận và câu nói nghịch")
    assert kq[1] == LL.CAU_HUONG_DAN_THUAN_NGHICH + "."
    assert not any(s.startswith(LL.CAU_HUONG_DAN) for s in kq)
    cr = X.lap_luan_doan_muc_minh_phap_json("2026-12-17T15:10:00+07:00", "MP-HY")["luan_doan"]["loi_luan"]["ket_qua"]
    assert any(s.startswith(LL.CAU_HUONG_DAN) for s in cr)


@pytest.mark.parametrize("ll", [lambda: _db(), lambda: _pb("2026-01-05T06:35:00+07:00", "DT-TJ"), lambda: _mp(T_MP_KL)],
                         ids=["mo_ta_thoi_tiet", "pb_xau", "mp_xau"])
def test_khong_huong_dan_khi_sach_da_tra_loi(ll):
    kq = ll()["ket_qua"]
    assert not any(s.startswith((LL.CAU_HUONG_DAN, LL.CAU_HUONG_DAN_THUAN_NGHICH)) for s in kq)



# ---- Codex vòng 1 điểm 1 (18/12/2026): bật --chi-ket-luan (T5a) không được đổi bộ mẫu chuẩn (T5b) ----
def _gia_luan(t=None, ma=None, *a, **k):
    """Lời luận giả, tất định theo (thời điểm, mục): tránh chạy engine thật (test nhanh), chỉ kiểm cách rút mẫu."""
    t = k.get("thoi_diem", t)
    ma = k.get("muc", ma)
    ngh = ("tot", "xau", "lan", "chua_ro")[sum(map(ord, f"{t}{ma}")) % 4]
    return {"luan_doan": {"loi_luan": {"ket_qua": [f"{ma} {t} {ngh}"], "vi_sao": [], "nghieng": ngh}}}


def _rut_hai_lan(tmp_path, monkeypatch) -> dict:
    from cong_cu import sd4_mau_doc_thu as M
    for ten in ("lap_luan_doan_json", "lap_luan_doan_muc_chuyen_ban_json", "lap_luan_doan_muc_minh_phap_json"):
        monkeypatch.setattr(X, ten, _gia_luan)
    M.dung(tmp_path / "co", chi_ket_luan=True)
    M.dung(tmp_path / "khong")
    return {k: ((tmp_path / f"co_{k}.md").read_text(encoding="utf-8"), (tmp_path / f"khong_{k}.md").read_text(encoding="utf-8"))
            for k in ("pb", "db", "mp")}


def test_t5a_khong_doi_bo_chuan(tmp_path, monkeypatch):
    for k, (co, khong) in _rut_hai_lan(tmp_path, monkeypatch).items():
        assert co == khong, f"bộ chuẩn {k} đổi khi bật --chi-ket-luan"


def test_t5a_khong_doi_bo_chuan_ca_co_y_sai(tmp_path, monkeypatch):
    """Ca cố ý sai: hai luồng dùng chung một bộ sinh ngẫu nhiên (như trước khi sửa) → bộ chuẩn đổi, phép kiểm trên phải bắt."""
    import random
    goc, dem, chung = random.Random, [0], {}

    def mot_bo_cho_hai_luong(hat):   # mỗi lần dung() gọi Random hai lần → trả cùng một bộ sinh
        dem[0] += 1
        return chung.setdefault((dem[0] - 1) // 2, goc(hat))
    monkeypatch.setattr(random, "Random", mot_bo_cho_hai_luong)
    lech = [k for k, (co, khong) in _rut_hai_lan(tmp_path, monkeypatch).items() if co != khong]
    assert lech == ["db", "mp"]

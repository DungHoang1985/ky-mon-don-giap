# -*- coding: utf-8 -*-
"""Quyết định anh Dũng 17/12/2026 (bao-cao/kiem-toan-ai/2026-12-17-e-e-sd4/QUYET_DINH.md): E-e (7 ca Dương Bàn) câu 1–6 và SD-4
câu 1–3. Câu E-e 1 (hôn nhân): anh chốt lại phương án A (「吉门吉格」 ở cả hai cung), TKCM-015 là chỗ tác giả lệch. Mỗi phép kiểm có ca
cố ý sai phải trượt.
"""
from datetime import date

import pytest

from cong_cu import ca_that as C
from kmdg import l5_duong_ban_dung_than as D
from kmdg import loi_luan as LL
from kmdg import loi_luan_minh_phap as LMP
from kmdg import xuat_json as X
from kmdg.l0_lich import can_chi_ngay

T033 = "1997-04-15T10:00:00+08:00"   # TKCM-033: trưởng phòng tự hỏi điều chuyển


# ---------------------------------------------------------------- E-e câu 4 A: loại việc (đang giữ chức) cho DB-GZ

def test_danh_muc_su_viec_db_gz():
    m = next(x for x in X.muc_chuyen_ban_json() if x["ma"] == "DB-GZ")
    assert [s["ma"] for s in m["su_viec"]] == ["tai_chuc"]
    assert all(x["su_viec"] == [] for x in X.muc_chuyen_ban_json() if x["ma"] != "DB-GZ")
    assert ("mon:生",) in D.MUC["DB-GZ"].vai_chon["职门"]   # cửa đại diện đơn vị liên quan tiền (TKCM tr.pdf 244)


@pytest.mark.parametrize("sai", [["升职"], "tai_chuc", [1], {"tai_chuc": 1}])
def test_su_viec_sai_bi_tu_choi(sai):
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T033, muc="DB-GZ", su_viec=sai)


def test_su_viec_muc_khong_dung_bi_tu_choi():
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T033, muc="DB-HN", su_viec=["tai_chuc"])


def _ap(j):
    return {c["ma"] for c in j["muc"]["cau"] if c["trang_thai"] == "ap"}


def test_su_viec_doi_dung_cac_cau_tai_chuc():
    """Cùng thời điểm, cho biết tai_chuc chỉ có thể THÊM câu tại chức (GZ-05…11), không bớt câu chung."""
    a = _ap(X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T033, muc="DB-GZ"))
    b = _ap(X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T033, muc="DB-GZ", su_viec=["tai_chuc"]))
    tai_chuc = {f"L5D-GZ-{i:02d}" for i in range(5, 12)}
    assert a <= b and (b - a) <= tai_chuc and not (a & tai_chuc)


def test_su_viec_qua_json_bat_tat_cau_tai_chuc():
    """Codex vòng 1 điểm 2: TKCM-030 (02/01/1996 10:00 +08, sĩ quan hỏi công việc, tr.pdf 241) — qua JSON, cho biết tai_chuc thì
    GZ-07 (开门 khắc 日干 → 降) áp; không cho biết thì không. Ca cố ý sai: JSON bỏ rơi su_viec → hai lần như nhau → trượt."""
    t = "1996-01-02T10:00:00+08:00"
    a = _ap(X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc="DB-GZ"))
    b = _ap(X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc="DB-GZ", su_viec=["tai_chuc"]))
    assert "L5D-GZ-07" in b and "L5D-GZ-07" not in a


# ---------------------------------------------------------------- SD-4 câu 1 A: câu thuận + nghịch, kể cả thêm câu hỗn hợp

def test_thuan_nghich_kem_hon_hop_van_chua_du_can_cu(monkeypatch):
    """Codex vòng 1 điểm 1: DT-HN 05/01/2026 06:35 có HN-01 (thuận) + HN-02 (nghịch); đổi nhãn HN-05 thành hỗn hợp chính → ba nhóm
    cùng có. Vẫn phải «chưa đủ căn cứ» (trước bản sửa: quay về liệt kê Tốt/Xấu — ca cố ý sai)."""
    from kmdg.nhan_cau_bang import NHAN_CAU
    monkeypatch.setitem(NHAN_CAU, "DT-HN-05", ("hon_hop", "chung", "chinh", "Thử: câu hỗn hợp"))
    ll = X.lap_luan_doan_json("2026-01-05T06:35:00+07:00", "DT-HN", vai_ta="主")["luan_doan"]["loi_luan"]
    assert ll["nghieng"] == "lan"
    assert ll["ket_qua"][0].startswith("Sách có câu nói thuận và câu nói nghịch cho lúc này — chưa đủ căn cứ")
    assert any(y["ma"] == "LL-NG-01" and "chưa kết luận" in y["loi"] for y in ll["vi_sao"])


def test_chi_cau_hon_hop_giu_loi_rieng(monkeypatch):
    """Chỉ có câu hỗn hợp (HN-01, HN-02 đổi thành trung tính) → giữ lời «Sách nói: …», không nói «thuận và nghịch»."""
    from kmdg.nhan_cau_bang import NHAN_CAU
    for ma in ("DT-HN-01", "DT-HN-02"):
        monkeypatch.setitem(NHAN_CAU, ma, ("trung",) + NHAN_CAU[ma][1:])
    monkeypatch.setitem(NHAN_CAU, "DT-HN-05", ("hon_hop", "chung", "chinh", "Thử: câu hỗn hợp"))
    ll = X.lap_luan_doan_json("2026-01-05T06:35:00+07:00", "DT-HN", vai_ta="主")["luan_doan"]["loi_luan"]
    assert ll["nghieng"] == "lan"
    assert any("Sách nói: thử: câu hỗn hợp" in k for k in ll["ket_qua"])
    assert not any("thuận và câu nói nghịch" in k for k in ll["ket_qua"])


# ---------------------------------------------------------------- E-e câu 6 A: câu phụ mức nhẹ không quyết nghiêng

def test_cau_phu_nhe_khong_quyet_nghieng():
    """TKCM-041 (12/05/1997 10:50, DB-QT): câu chính chỉ trung tính, câu phụ QT-07 「含有凶的成份」 → trước 17/12 «nghiêng về xấu»;
    nay không kết luận, câu QT-07 vẫn ở phần Vì sao có ghi chú."""
    j = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem="1997-05-12T10:50:00+08:00", muc="DB-QT")
    ll = j["luan_doan"]["loi_luan"]
    assert "L5D-QT-07" in _ap(j)
    assert ll["nghieng"] != "xau"
    assert any(y["ma"] == "L5D-QT-07" and "«có phần»" in y["loi"] for y in ll["vi_sao"])


def test_cau_phu_nhe_ca_co_y_sai(monkeypatch):
    monkeypatch.setattr(LL, "CAU_PHU_NHE", {})
    ll = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem="1997-05-12T10:50:00+08:00", muc="DB-QT")["luan_doan"]["loi_luan"]
    assert ll["nghieng"] == "xau"


# ---------------------------------------------------------------- E-e câu 2 B: TKCM-014a loại khỏi số đo

def test_014a_loai_khoi_so_do():
    ds = C.doc()
    assert "TKCM-014a" in C.LOAI_TRU and all(r["ma"] != "TKCM-014a" for r in C.ca_do(ds))
    assert any(r["ma"] == "TKCM-014a" for r in ds if r["ket_cuc"] in ("tot", "xau") and r["chac"] == "ro")   # ca cố ý sai: có thật


def test_su_viec_ca_chi_lay_ma_hop_le():
    for ma, sv in C.SU_VIEC_CA.items():
        assert set(sv) <= set(D.SU_VIEC_DB["DB-GZ"]), ma


# ---------------------------------------------------------------- SD-4 câu 3 A: ngày dương lịch mang can ứng nghiệm

def test_ngay_mang_can():
    ds = LMP.ngay_mang_can(date(2025, 5, 26), ["戊"])
    assert [d.isoformat() for d in ds] == ["2025-05-29", "2025-06-08", "2025-06-18"]
    assert all(can_chi_ngay(d)[0] == "戊" for d in ds)
    assert LMP.ngay_mang_can(date(2025, 5, 29), ["戊"])[0] == date(2025, 5, 29)   # gồm chính ngày lập bàn


def test_cau_ung_ky_mp_co_ngay():
    """MP-TZ 25/05/2025 23:35 (+07): giờ Tý muộn → trụ ngày 26/05; câu ứng kỳ có 3 ngày Mậu gần nhất."""
    ll = X.lap_luan_doan_muc_minh_phap_json(thoi_diem="2025-05-25T23:35:00+07:00", muc="MP-TZ", nien_menh="庚午")["luan_doan"][
        "loi_luan"]
    y = next(y for y in ll["vi_sao"] if y["ma"] == "L5M-DT-46")
    assert "gần nhất: 29/05/2025, 08/06/2025, 18/06/2025" in y["loi"]


def test_ngay_mang_can_nhan_ngay_cua_tru(monkeypatch):
    """Codex vòng 1 điểm 3: 25/05/2025 23:35 (+07) là giờ Tý muộn → ngày truyền vào ngay_mang_can phải là 26/05 (ngày của trụ),
    không phải 25/05 (ngày dương của giờ lập bàn). Ca cố ý sai: truyền gio_lap_ban.date() → 25/05 → trượt."""
    nhan = []
    goc = LMP.ngay_mang_can
    monkeypatch.setattr(LMP, "ngay_mang_can", lambda ngay, can, **k: nhan.append(ngay) or goc(ngay, can, **k))
    X.lap_luan_doan_muc_minh_phap_json(thoi_diem="2025-05-25T23:35:00+07:00", muc="MP-TZ", nien_menh="庚午")
    assert nhan == [date(2025, 5, 26)]


def test_ngay_mang_can_ca_co_y_sai(monkeypatch):
    monkeypatch.setattr(LMP, "ngay_mang_can", lambda *a, **k: [])
    ll = X.lap_luan_doan_muc_minh_phap_json(thoi_diem="2025-05-25T23:35:00+07:00", muc="MP-TZ", nien_menh="庚午")["luan_doan"][
        "loi_luan"]
    assert not any("gần nhất" in y["loi"] for y in ll["vi_sao"] if y["ma"] == "L5M-DT-46")


# ---------------------------------------------------------------- E-e câu 1 A: 吉门吉格 ở cả hai cung

def test_hn01_ca_hai_cung():
    """Anh Dũng chốt 17/12/2026 («Vẫn làm A, ghi ca 015 là chỗ tác giả lệch»): 「吉门吉格」 ở CẢ cung 乙 VÀ cung 庚."""
    c = next(c for c in D.MUC["DB-HN"].cau if c.ma == "L5D-HN-01")
    assert c.dk[1][0] == D.V


def test_hn01_tkcm_010_khong_con_tot():
    """TKCM-010 (07/01/1997 20:40 +08): trước 17/12 máy «tốt» (ngược kết cục); nay HN-01 không áp. Ca cố ý sai: đổi lại HOẶC → áp."""
    t = "1997-01-07T20:40:00+08:00"
    j = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc="DB-HN")
    assert "L5D-HN-01" not in _ap(j) and j["luan_doan"]["loi_luan"]["nghieng"] != "tot"


def test_hn01_ca_co_y_sai(monkeypatch):
    from dataclasses import replace
    goc = D.MUC["DB-HN"]
    cau = tuple(replace(c, dk=(c.dk[0], (D.H, c.dk[1][1], c.dk[1][2]))) if c.ma == "L5D-HN-01" else c for c in goc.cau)
    monkeypatch.setitem(D.MUC, "DB-HN", replace(goc, cau=cau))
    j = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem="1997-01-07T20:40:00+08:00", muc="DB-HN")
    assert "L5D-HN-01" in _ap(j)

# -*- coding: utf-8 -*-
"""Đáp án Dương Bàn chép từ ảnh (KE_HOACH_L3_L5_DUONG_BAN mục 4; lượt 0a: TKCM tr.pdf 185–439 và 457–460;
lượt 0b: KNCM tr.pdf 181–441).

Kiểm: hai tệp `DB_L3L4_dap_an.csv`, `DB_ung_ky_dap_an.csv` qua script tự kiểm 0 lỗi (bàn có thật, không dùng bàn
`tat_ca`, trang trong khoảng ví dụ, câu có thật ở trang, từ vựng và mã lệch hợp lệ); mỗi kiểu làm hỏng tệp đều bị bắt.
Chưa so với máy: mã L3–L5 Dương Bàn viết ở các lượt sau sẽ dùng hai tệp này làm đáp án.
"""
import copy

import pytest

from cong_cu import kiem_dap_an_duong_ban as K

L3L4 = K.doc_csv(K.TEP_L3L4)
UK = K.doc_csv(K.TEP_UK)
BAN = {s: K.doc_ban(s) for s in K.SACH}
OCR = {s: K.doc_trang_ocr(s) for s in K.SACH}
LOI, KHAC = K.kiem(L3L4, UK, BAN, OCR)


def test_tu_kiem_0_loi():
    assert LOI == []


def test_co_ban_chu_ocr_de_so_trang():
    """Bước "câu có thật ở trang" chỉ chạy khi có bản chữ; thiếu tệp thì test này báo, không lặng lẽ bỏ qua."""
    for sach in {d["sach"] for d in L3L4 + UK}:
        assert len(OCR[sach]) > 300, sach


def test_khong_dung_ban_tat_ca():
    bo = {b["ma"] for ds in BAN.values() for b in ds if b["khong_dung"].partition("—")[0].strip() == "tat_ca"}
    assert len(bo) == 7
    assert not bo & {d["ban"] for d in L3L4 + UK}


def test_pham_vi_luot_0a():
    """TKCM: đủ 17 chương có ví dụ trừ chương không có lời gọi tên; mỗi tầng L3, L4, L5 đều có dòng."""
    tk = [d for d in L3L4 if d["sach"] == "TKCM"]
    assert len(tk) >= 1800
    assert {d["tang"] for d in tk} == {"L3", "L4", "L5"}
    assert len({d["ban"] for d in tk}) >= 115
    assert all(185 <= int(d["tr_pdf"]) <= 460 for d in tk)
    uk = [d for d in UK if d["sach"] == "TKCM"]
    assert sum(bool(d["ngay_that"]) for d in uk) >= 90


def test_pham_vi_luot_0b():
    """KNCM: 107 bàn trong tr.pdf 181–441 (111 bàn trừ 4 bàn `tat_ca`; KNCM-118 = 答疑14 tr.pdf 436) đều có dòng; đủ ba tầng; mã DBDA-K / DBUK-K."""
    kn = [d for d in L3L4 if d["sach"] == "KNCM"]
    assert len(kn) >= 2200
    assert {d["tang"] for d in kn} == {"L3", "L4", "L5"}
    assert all(d["ma"].startswith("DBDA-K") and 181 <= int(d["tr_pdf"]) <= 441 for d in kn)
    assert all(int(d["tr_in"]) == int(d["tr_pdf"]) - 28 for d in kn)
    co_ban = {d["ban"] for d in kn}
    bo = {"KNCM-040", "KNCM-095", "KNCM-108", "KNCM-109"}
    assert co_ban == {f"KNCM-{i:03d}" for i in range(8, 119)} - bo
    # ba nhóm ví dụ: chương 1 (时事), chương 2 (16 tiết), chương 3 (答疑)
    nhom = {d["vi_du"].rstrip("0123456789") for d in kn}
    assert nhom == {"时事", "疾病", "婚姻", "求学", "就业", "求财", "出行", "走失", "失物", "刑事", "官司", "体育", "竞争",
                    "天时", "风水", "运气", "命运", "答疑"}
    uk = [d for d in UK if d["sach"] == "KNCM"]
    assert len(uk) >= 104 and all(d["ma"].startswith("DBUK-K") for d in uk)
    assert not bo & {d["ban"] for d in uk}
    assert sum(bool(d["ngay_that"]) for d in uk) >= 75


def test_luot_0b_giu_nguyen_dong_tkcm():
    """Gộp KNCM không được đổi số dòng và thứ tự mã của TKCM (dòng TKCM đứng trước, liền số)."""
    tk = [d["ma"] for d in L3L4 if d["sach"] == "TKCM"]
    assert tk == [f"DBDA-T{i:04d}" for i in range(1, 1838)] == [d["ma"] for d in L3L4[:1837]]
    tu = [d["ma"] for d in UK if d["sach"] == "TKCM"]
    assert tu == [f"DBUK-T{i:04d}" for i in range(1, 105)] == [d["ma"] for d in UK[:104]]


def test_ca_tac_gia_doan_sai_co_ma_lech():
    """KNCM chương 3: ca tác giả tự nói đoán sai (KNCM-104 … -107) có lời đoán gốc ghi `sai` + `tac_gia_tu_sua`
    và lời tính lại ghi `hoi_cuu`; ca tr.pdf 281 (KNCM-050) cũng vậy."""
    for ban in ("KNCM-050", "KNCM-104", "KNCM-105", "KNCM-106", "KNCM-107"):
        ds = [d for d in UK if d["ban"] == ban]
        assert any(d["ket_qua"] == "sai" and d["ma_lech"] == "tac_gia_tu_sua" for d in ds), ban
    for ban in ("KNCM-050", "KNCM-104", "KNCM-106", "KNCM-107"):
        assert any(d["ket_qua"] == "hoi_cuu" for d in UK if d["ban"] == ban), ban
    # lời học viên bị tác giả bác không được tính là lời tác giả
    assert all(d["ghi_chu"].strip() for d in L3L4 + UK if d["ma_lech"] == "khong_phai_tac_gia")
    assert sum(d["ma_lech"] == "khong_phai_tac_gia" and d["sach"] == "KNCM" for d in L3L4 + UK) >= 10


def test_dong_lech_co_ly_do():
    for d in L3L4 + UK:
        if d["ma_lech"]:
            assert d["ma_lech"] in K.MA_LECH and d["ghi_chu"].strip(), d["ma"]


def _hong_l3(sua):
    ds = copy.deepcopy(L3L4)
    sua(ds)
    return K.kiem(ds, UK, BAN, OCR)[0]


def _hong_uk(sua):
    ds = copy.deepcopy(UK)
    sua(ds)
    return K.kiem(L3L4, ds, BAN, OCR)[0]


def _dong(ds, dk):
    return next(d for d in ds if dk(d))


def _kn(ds):
    return _dong(ds, lambda d: d["sach"] == "KNCM")


HONG_L3 = {
    "ban_khong_co": lambda ds: ds[0].update(ban="TKCM-999"),
    "ban_tat_ca": lambda ds: ds[0].update(ban="TKCM-039"),
    "trang_ngoai_vi_du": lambda ds: ds[0].update(tr_pdf=str(int(ds[0]["tr_pdf"]) + 40),
                                                 tr_in=str(int(ds[0]["tr_in"]) + 40)),
    "trang_in_lech": lambda ds: ds[0].update(tr_in=ds[0]["tr_pdf"]),
    "cau_khong_co_trong_sach": lambda ds: ds[0].update(cau_sach="天英星落坎一宫为反吟又逢空亡入墓六仪击刑大凶之象也"),
    "ma_lech_la": lambda ds: ds[0].update(ma_lech="L9_khong_co", ghi_chu="x 字"),
    "ma_lech_thieu_ghi_chu": lambda ds: ds[0].update(ma_lech="in_nghi_sai", ghi_chu=""),
    "loai_la": lambda ds: ds[0].update(loai="khong_ro"),
    "tang_sai": lambda ds: ds[0].update(tang="L9"),
    "cung_sai_dang": lambda ds: _dong(ds, lambda d: d["cung"]).update(cung="10"),
    "cung_khong_co_trong_cau": lambda ds: _dong(
        ds, lambda d: d["cung_nguon"] == "cau" and "7" not in d["cau_sach"] and "兑" not in d["cau_sach"]
        and "七" not in d["cau_sach"]).update(cung="7"),
    "cung_thieu_nguon": lambda ds: _dong(ds, lambda d: d["cung"]).update(cung_nguon=""),
    "ma_trung": lambda ds: ds[1].update(ma=ds[0]["ma"]),
    "thieu_trang_thai": lambda ds: ds[0].update(trang_thai=""),
    # KNCM (lượt 0b)
    "kncm_ban_tat_ca": lambda ds: _kn(ds).update(ban="KNCM-108"),
    "kncm_trang_in_theo_do_lech_tkcm": lambda ds: (lambda d: d.update(tr_in=str(int(d["tr_pdf"]) - 20)))(_kn(ds)),
    "kncm_ma_ky_hieu_sach_khac": lambda ds: _kn(ds).update(ma="DBDA-T9999"),
    "kncm_trang_truoc_vi_du_3_trang": lambda ds: (lambda d: d.update(
        tr_pdf=str(int(d["tr_pdf"]) - 5), tr_in=str(int(d["tr_in"]) - 5)))(_dong(ds, lambda d: d["ban"] == "KNCM-113")),
    "kncm_cau_khong_co_trong_sach": lambda ds: _kn(ds).update(cau_sach="天英星落坎一宫为反吟又逢空亡入墓六仪击刑大凶之象也"),
    "kncm_khac_ung_thieu_can": lambda ds: _dong(
        ds, lambda d: d["sach"] == "KNCM" and d["loai"] == "khac_ung").update(trang_thai="下临壬"),
}
HONG_UK = {
    "ban_tat_ca": lambda ds: ds[0].update(ban="TKCM-098"),
    "phep_la": lambda ds: ds[0].update(phep="doan_mo"),
    "ket_qua_la": lambda ds: ds[0].update(ket_qua="dung"),
    "trung_ma_thieu_cau": lambda ds: _dong(ds, lambda d: d["ket_qua"] == "trung").update(cau_ket_qua=""),
    "khong_co_ma_co_ngay": lambda ds: _dong(ds, lambda d: d["ket_qua"] == "khong_co").update(ngay_that="壬戌日"),
    "cau_du_doan_la": lambda ds: ds[0].update(cau_du_doan="值使门落兑七宫故应期当在七日之内或七月之后必有佳音传来"),
    "trang_ket_qua_ngoai": lambda ds: (lambda d: d.update(tr_pdf_ket_qua=str(int(d["tr_pdf_ket_qua"]) + 60)))(
        _dong(ds, lambda d: d["cau_ket_qua"])),
    # KNCM (lượt 0b)
    "kncm_ban_tat_ca": lambda ds: _kn(ds).update(ban="KNCM-095"),
    "kncm_thieu_moc": lambda ds: _kn(ds).update(moc_du_doan=""),
    "kncm_sai_ma_thieu_cau_ket_qua": lambda ds: _dong(
        ds, lambda d: d["sach"] == "KNCM" and d["ket_qua"] == "sai").update(cau_ket_qua=""),
}


@pytest.mark.parametrize("ten", sorted(HONG_L3))
def test_lam_hong_l3l4_bi_bat(ten):
    assert _hong_l3(HONG_L3[ten]), ten


@pytest.mark.parametrize("ten", sorted(HONG_UK))
def test_lam_hong_ung_ky_bi_bat(ten):
    assert _hong_uk(HONG_UK[ten]), ten

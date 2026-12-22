# -*- coding: utf-8 -*-
"""JSON Minh Pháp (lượt L4b, GHEP_WEB_TRACH_NHAT.md mục 3): xuat_json.lap_ban_minh_phap_json — JSON thuần, đọc lại được; mỗi cách
mang nguồn có trong bảng và lớp; lớp ám 括囊 và ám can chi MP-LD hiện tách nhãn (QUYET_DINH L4b F7); lỗi có loại; không đọc tệp,
không gọi mạng; C2 / C6 chặn trước khi tính."""
import json
import re
from datetime import datetime, timedelta, timezone

import pytest

from cong_cu import lap_nguon_quy_tac
from kmdg import xuat_json as X
from kmdg.bien_the import ThamSo
from kmdg.loi import ChuaHoTro, ToHopCam
from kmdg.minh_phap import lap_ban_tu_thoi_diem
from kmdg.nguon_quy_tac import NGUON_QUY_TAC
from kmdg.to_hop import CHUYEN_BAN_U1, PHI_BAN_U1B

QUAT_NANG = {"V19": "b", "V24": "b", "V47": "b"}
KHOA_NGUON = {"ma_quy_tac", "sach", "tr_pdf", "tr_in", "vi_tri", "trang_thai", "dan"}
CA = [("2026-11-13T09:30:00+07:00", None, None), ("2026-05-20T14:05:00+07:00", QUAT_NANG, "甲午"),
      ("2026-06-21T23:15:00+07:00", QUAT_NANG, None), ("2026-11-12T23:30:00+07:00", {"V21": "a"}, "乙巳")]


@pytest.mark.parametrize("t, ts, nm", CA)
def test_minh_phap_ra_json_doc_lai(t, ts, nm):
    j = X.lap_ban_minh_phap_json(t, ts, None, nm)
    assert json.loads(json.dumps(j, ensure_ascii=False)) == j
    assert j["he_luan_giai"] == "minh_phap" and set(j) >= {"tu_tru", "cuc", "ban", "trang_thai", "cach_cuc"}
    assert j["ban"]["phep"] == ("括囊" if ts == QUAT_NANG else "鸣法")
    for tang in ("tu_tru", "cuc", "ban"):
        assert all(n["sach"] for n in j[tang]["nguon"]), tang


@pytest.mark.parametrize("t, ts, nm", CA)
def test_moi_cach_co_nguon_va_lop(t, ts, nm):
    j = X.lap_ban_minh_phap_json(t, ts, None, nm)
    cach = j["cach_cuc"]["toan_ban"] + [c for ds in j["cach_cuc"]["cung"].values() for c in ds]
    nhom = {c["nhom"] for c in cach}
    assert nhom >= {"正格", "遍干", "周游", "守门格"}
    for c in cach:
        assert set(c["nguon"]) == KHOA_NGUON and c["nguon"]["ma_quy_tac"] in NGUON_QUY_TAC and c["nguon"]["tr_pdf"]
        assert c["lop"] == {"MP-LD": "sách chủ đạo MP-LD", "MP-TXL": "người giảng MP-TXL 2024"}[c["nguon"]["sach"]]
        if c["lop"].startswith("người giảng"):
            assert "Cần soát khi có bản đủ" in c["nguon"]["trang_thai"]
    for ds in j["trang_thai"]["cung"].values():
        assert all(s["nguon"]["ma_quy_tac"] in NGUON_QUY_TAC for s in ds)


def test_lop_am_quat_nang_va_am_mp_ld_tach_nhan():
    """F7: bàn 括囊 có lop_quat_nang (9 can chi, không 癸, 9 cung mỗi lớp); trang_thai.am là ám can chi MP-LD (có 癸); bàn 鸣法 thì
    lop_quat_nang null."""
    j = X.lap_ban_minh_phap_json("2026-05-20T14:05:00+07:00", QUAT_NANG)
    qn = j["ban"]["lop_quat_nang"]
    for lop in ("am_dia", "am_thien", "am_nhan", "am_su"):
        assert sorted(qn[lop]) == [str(p) for p in range(1, 10)]
    assert not any(v[0] == "癸" for lop in ("am_dia", "am_thien", "am_nhan") for v in qn[lop].values())
    am = j["trang_thai"]["am"]
    assert "MP-LD" in am["nhan"] and "括囊" in qn["nhan"] and any(v[0] == "癸" for ds in am["cung"].values() for v in ds)
    assert X.lap_ban_minh_phap_json("2026-05-20T14:05:00+07:00")["ban"]["lop_quat_nang"] is None
    # mỗi lớp trong JSON đúng là lớp cùng tên của máy (không lấy nhầm lớp khác)
    t = datetime.fromisoformat("2026-05-20T14:05:00+07:00")
    may = lap_ban_tu_thoi_diem(t, ThamSo(**QUAT_NANG)).ban.quat_nang
    for lop in ("am_dia", "am_thien", "am_nhan", "am_su"):
        assert qn[lop] == {str(c): v for c, v in getattr(may, lop).items()}, lop
    assert qn["am_dia"] != qn["am_thien"]
    assert qn["am_truc_su"] == may.am_truc_su and qn["cung_am_truc_su"] == may.cung_am_truc_su


def test_canh_bao_gio_giap_quat_nang():
    """Giờ Giáp trên bàn 括囊 mang cảnh báo "ngoại suy" (QUYET_DINH lượt 0c D5); 鸣法 không có."""
    t = "2026-11-13T15:30:00+07:00"  # giờ Thân
    j = X.lap_ban_minh_phap_json(t, QUAT_NANG)
    gio = j["tu_tru"]["gio"]
    assert bool(j["ban"]["canh_bao"]) == (gio[0] == "甲")
    for h in range(0, 24, 2):  # tìm một giờ Giáp trong ngày
        j = X.lap_ban_minh_phap_json(f"2026-11-13T{h:02d}:30:00+07:00", QUAT_NANG)
        if j["tu_tru"]["gio"][0] == "甲":
            assert j["ban"]["canh_bao"] and "ngoại suy" in j["ban"]["canh_bao"][0]
            assert X.lap_ban_minh_phap_json(f"2026-11-13T{h:02d}:30:00+07:00")["ban"]["canh_bao"] == []
            break
    else:
        pytest.fail("không có giờ Giáp trong ngày")


def test_loi_co_loai():
    with pytest.raises(ValueError):
        X.lap_ban_minh_phap_json("2026-11-13 9h")
    with pytest.raises(ValueError):
        X.lap_ban_minh_phap_json("2026-11-13T09:30:00+07:00", {"V99": "a"})
    with pytest.raises(ValueError):
        X.lap_ban_minh_phap_json("2026-11-13T09:30:00+07:00", nien_menh="1985")
    with pytest.raises(ChuaHoTro):  # V17 là biến thể của hệ Chỉ Quy
        X.lap_ban_minh_phap_json("2026-11-13T09:30:00+07:00", {"V17": "b"})
    with pytest.raises(ChuaHoTro):  # V47 b thiếu V19 b / V24 b (QUYET_DINH lượt 0c)
        X.lap_ban_minh_phap_json("2026-11-13T09:30:00+07:00", {"V47": "b"})


def test_chan_c2_c6_truoc_khi_tinh():
    t = datetime(2026, 11, 13, 9, 30, tzinfo=timezone(timedelta(hours=7)))
    with pytest.raises(ToHopCam):
        lap_ban_tu_thoi_diem(t, ThamSo(), cau_hinh=PHI_BAN_U1B)   # hệ Phi Bàn cổ → C6
    with pytest.raises((ToHopCam, ChuaHoTro)):
        lap_ban_tu_thoi_diem(t, ThamSo(), cau_hinh=CHUYEN_BAN_U1)  # Chuyển Bàn × Dương Bàn: không phải Minh Pháp


def test_minh_phap_khong_doc_tep_khong_goi_mang():
    for ten in ("minh_phap.py", "l2_minh_phap.py", "l3_minh_phap.py", "l4_minh_phap.py", "l4_minh_phap_bang.py",
                "l5_minh_phap.py"):
        s = (lap_nguon_quy_tac.GOC / "ma-nguon" / "kmdg" / ten).read_text(encoding="utf-8")
        mau = r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]|socket|urllib|requests|http"
        assert not re.search(mau, s, re.M), ten


def test_quy_tac_l2_mp_khop_ma():
    s = (lap_nguon_quy_tac.GOC / "ma-nguon" / "kmdg" / "l2_minh_phap.py").read_text(encoding="utf-8")
    assert set(X.QUY_TAC_L2_MP) == set(re.findall(r"L\d-[A-Z]{2}-\d{2}", s))
    assert all(m in NGUON_QUY_TAC for m in X.QUY_TAC_L2_MP)


# ---------------------------------------------------------------- khối luan_doan (lượt L5a)
def test_luan_doan_json_thuan_va_khop_may():
    t = "2026-05-20T14:05:00+07:00"
    for ts, nm, dung in ((None, None, None), (QUAT_NANG, "甲午", 3), ({"V21": "a"}, "乙巳", 5)):
        j = X.lap_ban_minh_phap_json(t, ts, None, nm, dung, "tài lộc" if dung else "")
        ld = j["luan_doan"]
        assert json.loads(json.dumps(ld, ensure_ascii=False)) == ld
        may = lap_ban_tu_thoi_diem(datetime.fromisoformat(t), ThamSo(**(ts or {})), nien_menh=nm, cung_dung=dung,
                                   ten_dung="tài lộc" if dung else "").luan_doan
        assert [c["cau"] for c in ld["cau"]] == [c.cau for c in may.cau]
        assert [(v["vai"], v["cung"]) for v in ld["vi_tri"]] == [(v.vai, v.cung) for v in may.vi_tri]
        assert [c["ky"] for c in ld["cau"]] == [list(c.ky) for c in may.cau]
        assert ld["cung_dung"] == dung and ld["canh_bao"] == list(may.canh_bao)
        for c in ld["cau"]:
            assert set(c["nguon"]) == KHOA_NGUON and c["nguon"]["ma_quy_tac"] == c["ma"] and c["ma"] in NGUON_QUY_TAC
            assert c["lop"] in ("sách chủ đạo MP-LD", "Xu Yếu (XY-T, cùng tác giả)", "người giảng MP-TXL 2024")
            assert c["cau"] == f"{c['ma']}:{c['nhan']}" and c["loi"] and c["bang_chung"]
        # lượt 5 (06/12/2026): thêm QH-15 (合極逢冲 …), QH-16 (害裏藏恩), UK-08 (當值) — sách không nói ngưỡng / định nghĩa
        assert {x["nguon"]["ma_quy_tac"] for x in ld["chua_ho_tro"]} == {"L5M-UK-07", "L5M-TT-01", "L5M-QH-15", "L5M-QH-16", "L5M-UK-08"}
        assert all(x["ly_do"] for x in ld["chua_ho_tro"] + ld["chua_xet"])
        assert bool(ld["chua_xet"]) == (nm is None)


def test_luan_doan_json_dau_vao_sai():
    t = "2026-05-20T14:05:00+07:00"
    for dung in (0, 10, True, "3", 2.0):
        with pytest.raises(ValueError):
            X.lap_ban_minh_phap_json(t, cung_dung=dung)
    with pytest.raises(ValueError):
        X.lap_ban_minh_phap_json(t, cung_dung=2, ten_dung=None)


# -*- coding: utf-8 -*-
"""Nội dung hướng dẫn người dùng web (kmdg/huong_dan.py, đợt 2 tái cấu trúc 07/12/2026).

Khóa: (1) mỗi nguồn có khóa tra chữ gốc có thật ở đúng trang OCR của sách (ca cố ý đổi trang phải trượt); (2) mỗi ý, mỗi khái
niệm có nguồn; (3) chữ Hán chỉ ở nhãn gốc `han` / `khoa_tra`; (4) lời xếp hạng phương pháp chỉ được nằm trong ý mà mọi nguồn
là lời sách tự nhận / nhà xuất bản / người hiệu điểm / người phục bàn (ca cố ý chèn vào lời dự án phải trượt);
(5) danh_muc_json mang khối này, JSON đọc lại được.
"""
import copy
import json
import re
from functools import lru_cache
from pathlib import Path

import pytest

from kmdg import huong_dan as H
from kmdg import xuat_json as X

VB = Path(__file__).resolve().parents[2] / "van-ban-sach"
HAN = re.compile(r"[㐀-鿿]")
LOP_DUOC_KHEN = {H.LOP_TAC_GIA_TU_NHAN, H.LOP_NXB, H.LOP_HIEU_DIEM, H.LOP_LKL}
# Lời so hơn kém giữa các phép: chỉ được có khi là lời sách tự nhận (có nguồn), không được là lời dự án.
XEP_HANG = re.compile(r"chính xác hơn|đúng hơn|hơn hẳn|hay nhất|mạnh nhất|chính tông|kinh điển|hợp lý nhất|nên dùng phép|"
                      r"phép tốt nhất|phương pháp tốt nhất", re.I)


@lru_cache(maxsize=None)
def _trang(sach: str) -> dict:
    t = (VB / sach / f"{sach}.md").read_text(encoding="utf-8")
    d = {}
    for m in re.finditer(r"trang-pdf (\d+)[^\n]*\n(.*?)(?=<!--[^\n]*trang-pdf|\Z)", t, re.S):
        d[int(m.group(1))] = d.get(int(m.group(1)), "") + m.group(2)
    return d


def _chuan(s):
    return re.sub(r"\s+", "", s)


def nguon_sai(hd) -> list:
    """Nguồn có khóa tra không thấy ở trang dẫn."""
    return [(n["sach"], n["tr_pdf"], n["khoa_tra"]) for n in H.moi_nguon(hd)
            if _chuan(n["khoa_tra"]) not in _chuan(_trang(n["sach"]).get(n["tr_pdf"], ""))]


def han_ngoai_nhan(x, duong="") -> list:
    """Chuỗi có chữ Hán ở trường không phải `han` / `khoa_tra`."""
    ra = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("han", "khoa_tra"):
                continue
            ra += han_ngoai_nhan(v, f"{duong}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            ra += han_ngoai_nhan(v, f"{duong}[{i}]")
    elif isinstance(x, str) and HAN.search(x):
        ra.append(duong)
    return ra


def xep_hang_sai_cho(x, duong="") -> list:
    """Lời xếp hạng nằm ngoài ý có nguồn 'tự nhận'."""
    ra = []
    if isinstance(x, dict):
        if "y" in x and "nguon" in x and isinstance(x["y"], str):
            if XEP_HANG.search(x["y"]) and not (x["nguon"] and all(n["lop"] in LOP_DUOC_KHEN for n in x["nguon"])):
                ra.append(duong)
            return ra
        for k, v in x.items():
            ra += xep_hang_sai_cho(v, f"{duong}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            ra += xep_hang_sai_cho(v, f"{duong}[{i}]")
    elif isinstance(x, str) and XEP_HANG.search(x):
        ra.append(duong)
    return ra


def y_thieu_nguon(x, duong="") -> list:
    ra = []
    if isinstance(x, dict):
        if "y" in x and isinstance(x["y"], str) and not x.get("nguon"):
            ra.append(duong)
        for k, v in x.items():
            ra += y_thieu_nguon(v, f"{duong}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            ra += y_thieu_nguon(v, f"{duong}[{i}]")
    return ra


@pytest.fixture(scope="module")
def hd():
    return H.huong_dan_json()


def test_khoa_tra_co_tren_trang(hd):
    assert len(list(H.moi_nguon(hd))) >= 100
    assert nguon_sai(hd) == []


def test_khoa_tra_ca_co_y_sai_truot(hd):
    sai = copy.deepcopy(hd)
    n = sai["khai_niem"][0]["nguon"][0]
    n["tr_pdf"] += 3  # cùng khóa, khác trang
    sai["phuong_phap"][0]["cach_ban_chay"][0]["nguon"][0]["khoa_tra"] = "子虚乌有之言"
    assert len(nguon_sai(sai)) == 2


def test_moi_y_co_nguon_va_du_khoi(hd):
    assert y_thieu_nguon(hd) == []
    assert [p["ma"] for p in hd["phuong_phap"]] == ["chuyen_ban", "phi_ban", "minh_phap"]
    for p in hd["phuong_phap"]:
        for k in ("cach_ban_chay", "sach_tu_noi", "cach_doan", "hop_viec", "gioi_han"):
            assert p[k], (p["ma"], k)
        assert p["sach_khong_noi"] and all("sách không" in s.lower() or "Sách không" in s for s in p["sach_khong_noi"])
    assert len(hd["khai_niem"]) >= 12
    for k in hd["khai_niem"]:
        assert k["nguon"] and 1 <= k["giai"].count(".") <= 5, k["ma"]
    assert {t["ma"] for t in hd["thoi_diem"]} >= {"hoi_viec", "su_phat", "chon_gio", "gio_dia_phuong"}
    for t in hd["thoi_diem"]:
        assert t["y"], t["ma"]
    ma = [k["ma"] for k in hd["khai_niem"]] + [t["ma"] for t in hd["thoi_diem"]]
    assert len(ma) == len(set(ma))


def test_chu_han_chi_o_nhan_goc(hd):
    assert han_ngoai_nhan(hd) == []
    sai = copy.deepcopy(hd)
    sai["khai_niem"][0]["giai"] += " 主客"
    assert han_ngoai_nhan(sai) == [".khai_niem[0].giai"]


def test_khong_tu_xep_hang(hd):
    assert xep_hang_sai_cho(hd) == []
    sai = copy.deepcopy(hd)
    sai["phuong_phap"][1]["mot_cau"] += " Đây là phép chính xác hơn cả."
    sai["phuong_phap"][0]["cach_ban_chay"][0]["y"] += " Đúng hơn phi bàn."  # nguồn là sách chủ đạo, không phải lời tự nhận
    assert set(xep_hang_sai_cho(sai)) == {".phuong_phap[1].mot_cau", ".phuong_phap[0].cach_ban_chay[0]"}


def test_trang_in_theo_do_lech(hd):
    for n in H.moi_nguon(hd):
        if n["sach"] == "CQ" and n["tr_pdf"] >= 16:
            assert n["tr_in"] == n["tr_pdf"] - 15
        if n["sach"] == "TKCM":
            assert n["tr_in"] == n["tr_pdf"] - 20


def test_danh_muc_mang_huong_dan_va_json_doc_lai(hd):
    dm = X.danh_muc_json(False)
    assert dm["huong_dan"] == hd
    assert json.loads(json.dumps(dm["huong_dan"], ensure_ascii=False)) == hd
    dm["huong_dan"]["khai_niem"].clear()  # bản sao: sửa không ảnh hưởng gốc
    assert H.huong_dan_json()["khai_niem"]


# Mã nội bộ của dự án (tổ hợp cấm, biến thể, mục việc, mã sách, khóa cảnh báo, tên người duyệt) không được lọt vào lời
# hiện cho người dùng web (kiểm toán Gemini 07/12/2026 bắt được C7, V6 a, DB-TJ, "anh Dũng" trong bản đầu).
MA_NOI_BO = re.compile(r"\b(C[1-7]|V\d+(\s?[a-z]\b)?|DB-[A-Z]+|TKCM|KNCM|MP-LD|MP-TXL|XY-[TH])\b|anh Dũng|tr\.pdf|"
                       r"\b[a-z]+_[a-z_]+\b")
KHOA_KHONG_HIEN = {"sach", "sach_chu_dao", "ma", "co_che", "khoa_tra", "han"}


def ma_noi_bo(x, duong="") -> list:
    ra = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in KHOA_KHONG_HIEN:
                ra += ma_noi_bo(v, f"{duong}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            ra += ma_noi_bo(v, f"{duong}[{i}]")
    elif isinstance(x, str) and MA_NOI_BO.search(x):
        ra.append(duong)
    return ra


def test_khong_lot_ma_noi_bo(hd):
    assert ma_noi_bo(hd) == []
    sai = copy.deepcopy(hd)
    sai["so_sanh"]["khong_ghep"] += " (tổ hợp cấm C7)"
    sai["thoi_diem"][0]["may"] = "Theo biến thể V6 a, anh Dũng chọn."
    assert ma_noi_bo(sai) == [".so_sanh.khong_ghep", ".thoi_diem[0].may"]

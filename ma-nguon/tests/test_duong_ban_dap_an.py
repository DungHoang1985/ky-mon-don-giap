# -*- coding: utf-8 -*-
"""Test riêng cho bộ so đáp án L3 Dương Bàn (tests/duong_ban_dap_an.py) — audit 13/11/2026 V10, Đợt 2.

Bộ so là logic nặng nằm trong test (410 dòng, đọc chữ sách, chuẩn hóa tên, nhận khớp theo nhiều cách) mà trước Đợt 2 không
có test riêng: nếu bộ so lỏng ra (vd luôn trả "khớp"), test_l3_duong_ban.py vẫn đạt. File này kiểm:
1. Hàm đọc chữ (doc, can_tru, doc_cung) và chuẩn hóa tên (trường sinh, vượng suy, môn–cung) trên ca viết tay.
2. Nhánh "không so" của so_dong (mã lệch không phải lời tác giả, bàn đánh dấu tat_ca).
3. Thống kê ghim số: kết quả từng loại; vượng suy khớp theo cách nào (bộ so nhận 4 cách, có cách lỏng); đổi bộ so là
   số đổi, phải xem lại và ghi lý do.
4. Độ nhạy: dời cung sách ghi sang cung đối diện (vòng 8 cung) thì phần lớn dòng khớp thành lệch; số ghim.
"""
from collections import Counter

import pytest

import duong_ban_dap_an as D

B = {"ngay": "丁丑", "gio": "甲子", "nam": "", "thang": ""}   # dòng bàn giả: trụ ngày 丁丑, trụ giờ 甲子 (nghi 戊)
KET_QUA = {r["ma"]: D.so_dong(r) for r in D.DAP_AN_L3}


# ---------- 1. đọc chữ, chuẩn hóa ----------
@pytest.mark.parametrize("chu, lop, ky_vong", [
    ("日干乙", "thien_can", {"vai": ["ngay"], "can": ["乙"]}),
    ("甲午辛", "thien_can", {"can": ["辛"]}),                 # 甲 + chi + nghi: lấy nghi
    ("甲午", "thien_can", {"can": ["辛"]}),                   # 甲午 không kèm nghi: nghi tuần 甲午 là 辛
    ("日干", "thien_can", {"vai": ["ngay"], "can": ["丁"]}),  # không có chữ can: lấy can trụ ngày của bàn
    ("时干", "thien_can", {"vai": ["gio"], "can": ["戊"]}),   # trụ giờ 甲子: nghi tuần 戊 (V13 a)
    ("丁丑日干丙", "thien_can", {"vai": ["ngay"], "can": ["丙"]}),  # can chi của trụ (丁丑) không phải can trên bàn
    ("年命", "thien_can", {"vai": ["nam_menh"]}),             # bàn không có năm mệnh: không đoán can
    ("天芮星", "sao", {"sao": ["芮"]}),
    ("芮", "sao", {}),                                        # một chữ trơn không đủ: cần 天 … hoặc … 星
    ("开门", "mon", {"mon": ["开"]}),
    ("值符", "sao", {}),                                      # 值符 ở lớp sao, môn, can: là sao / môn Trực Phù, không phải thần
    ("值符", "than", {"than": ["符"]}),
    ("螣蛇", "than", {"than": ["蛇"]}),
    ("腾蛇", "than", {"than": ["蛇"]}),
])
def test_doc_doi_tuong(chu, lop, ky_vong):
    rong = {"vai": [], "can": [], "sao": [], "mon": [], "than": []}
    assert D.doc(chu, lop, B) == {**rong, **ky_vong}


def test_can_tru_va_doc_cung():
    assert (D.can_tru("甲子"), D.can_tru("甲寅"), D.can_tru("乙丑")) == ("戊", "癸", "乙")
    assert D.doc_cung("2、5宫") == [2, 5] and D.doc_cung("") == []


@pytest.mark.parametrize("chu, ky_vong", [
    ("败", ["沐浴"]), ("禄", []), ("旺", ["帝旺"]), ("长生", ["长生"]), ("帝旺", ["帝旺"]),
])
def test_chuan_truong_sinh(chu, ky_vong):
    assert D.chuan_truong_sinh(chu) == ky_vong


@pytest.mark.parametrize("chu, ky_vong", [
    ("旺相", {"旺", "相"}), ("休囚", {"休", "囚", "死", "废"}), ("无气", {"休", "囚", "死", "废"}),
    ("最旺", {"旺"}), ("次旺", {"相"}), ("当令", {"旺"}), ("被囚", {"囚"}), ("死", {"死"}), ("长生", set()),
])
def test_chuan_vuong_suy(chu, ky_vong):
    assert D.chuan_vuong_suy(chu) == ky_vong


@pytest.mark.parametrize("chu, ky_vong", [
    ("比和", {"比和"}), ("相生", {"门生宫", "宫生门"}), ("宫生门", {"宫生门"}), ("门生宫", {"门生宫"}),
    ("门克宫", {"门克宫"}), ("门迫", {"门克宫"}), ("门受克", {"宫克门"}), ("宫克门", {"宫克门"}),
    ("火入水乡", {"宫克门"}), ("", set()),
])
def test_chuan_mon_cung(chu, ky_vong):
    assert D.chuan_mon_cung(chu) == ky_vong


# ---------- 2. nhánh không so ----------
def test_ma_lech_khong_phai_tac_gia_khong_so():
    r = next(r for r in D.DAP_AN_L3 if KET_QUA[r["ma"]][0] == D.KHOP)
    for ma in D.MA_LECH_BO:
        kq, ghi = D.so_dong(dict(r, ma_lech=ma))
        assert kq == D.KHONG_SO and ma in ghi


def test_ban_tat_ca_khong_so():
    """Bảng đáp án hiện không có dòng nào của bàn tat_ca (đã loại khi chép); dòng giả trỏ sang bàn tat_ca phải không so."""
    tat_ca = sorted(m for m, b in D.BAN_CSV.items() if b["khong_dung"].startswith("tat_ca"))
    assert len(tat_ca) == 7 and not [r for r in D.DAP_AN_L3 if r["ban"] in tat_ca]
    r = next(r for r in D.DAP_AN_L3 if KET_QUA[r["ma"]][0] == D.KHOP and r["ma_lech"] not in D.MA_LECH_BO)
    for m in tat_ca:
        assert D.so_dong(dict(r, ban=m)) == (D.KHONG_SO, "bàn đánh dấu tat_ca")


# ---------- 3. thống kê ghim số ----------
def test_ket_qua_tung_loai():
    """Số dòng khớp / không so / lệch của từng loại (1.466 dòng tầng L3; mốc Đợt 2, 13/11/2026)."""
    c = Counter((r["loai"], KET_QUA[r["ma"]][0]) for r in D.DAP_AN_L3)
    assert dict(c) == {
        ("kich_hinh", "khong_so"): 5, ("kich_hinh", "khop"): 46, ("kich_hinh", "lech"): 1,
        ("ma_tinh", "khong_so"): 6, ("ma_tinh", "khop"): 27,
        ("mon_buc", "khong_so"): 1, ("mon_buc", "khop"): 53, ("mon_che", "khong_so"): 1, ("mon_che", "khop"): 63,
        ("nhap_mo", "khong_so"): 13, ("nhap_mo", "khop"): 99, ("nhap_mo", "lech"): 5,
        ("noi_ngoai", "khong_so"): 40, ("noi_ngoai", "khop"): 103,
        ("phan_ngam", "khong_so"): 1, ("phan_ngam", "khop"): 64, ("phuc_ngam", "khong_so"): 3, ("phuc_ngam", "khop"): 145,
        ("tam_ky_thu_che", "khong_so"): 3, ("tam_ky_thu_che", "khop"): 5,
        ("truong_sinh", "khop"): 153, ("truong_sinh", "lech"): 1,
        ("tuan_khong", "khong_so"): 61, ("tuan_khong", "khop"): 187,
        ("vuong_suy", "khong_so"): 63, ("vuong_suy", "khop"): 304, ("vuong_suy", "lech"): 13,
    }
    assert Counter(k for k, _ in KET_QUA.values()) == {D.KHOP: 1249, D.KHONG_SO: 197, D.LECH: 20}


def test_vuong_suy_khop_theo_cach_nao():
    """so_vuong_suy nhận khớp theo nhiều cách (theo tháng; theo trường sinh ở cung; theo vượng suy của cung can / thần
    đứng; đắc địa của môn). Cách không qua "theo tháng" là cách lỏng: ghim số để bộ so không lỏng thêm mà không ai biết."""
    c = Counter(KET_QUA[r["ma"]][1] for r in D.DAP_AN_L3 if r["loai"] == "vuong_suy" and KET_QUA[r["ma"]][0] == D.KHOP)
    assert dict(c) == {
        "theo tháng (5 khí hoặc cung có chi tháng)": 129, "theo tháng": 57, "theo cung": 38, "theo cung + theo tháng": 20,
        "theo tháng + theo trường sinh ở cung + theo vượng suy của cung can đứng": 11,
        "theo trường sinh ở cung": 11, "theo vượng suy của cung can đứng": 10,
        "theo trường sinh ở cung + theo vượng suy của cung can đứng": 9,
        "theo tháng + theo vượng suy của cung can đứng": 6, "đắc địa: môn được cung sinh hoặc tỷ hòa": 5,
        "theo tháng + theo trường sinh ở cung": 3,
        "theo tháng + theo vượng suy của cung can đứng + theo trường sinh ở cung": 2,
        "theo vượng suy của cung thần đứng": 2, "theo vượng suy của cung can đứng + theo trường sinh ở cung": 1,
    }
    long = sum(n for k, n in c.items() if "theo tháng" not in k and k not in ("theo cung",))
    assert long == 38   # 11 + 10 + 9 + 5 + 2 + 1: khớp không qua bậc theo tháng của chính đối tượng


# ---------- 4. độ nhạy ----------
def _doi_cung(r):
    """Dời mỗi cung sách ghi sang cung đối diện trên vòng 8 cung (1↔9, 8↔2, 3↔7, 4↔6)."""
    v = D.L.VONG_8
    return dict(r, cung="、".join(str(v[(v.index(p) + 4) % 8]) for p in D.doc_cung(r["cung"])))


def test_doi_cung_thi_lech():
    """Dòng khớp có nêu cung: dời sang cung đối diện thì phần lớn thành lệch — bộ so thật sự đọc cung. Số còn khớp sau khi
    dời là chỗ bộ so không phân biệt được (tuần không theo trụ khác; vượng suy cung đối diện cùng bậc; 伏吟 cả bàn)."""
    c = Counter((r["loai"], D.so_dong(_doi_cung(r))[0]) for r in D.DAP_AN_L3
                if KET_QUA[r["ma"]][0] == D.KHOP and D.doc_cung(r["cung"]))
    assert dict(c) == {
        ("kich_hinh", "lech"): 45, ("ma_tinh", "lech"): 22, ("mon_buc", "lech"): 50, ("mon_che", "lech"): 60,
        ("nhap_mo", "lech"): 94, ("noi_ngoai", "lech"): 103, ("phan_ngam", "lech"): 6,
        ("phuc_ngam", "khong_so"): 10, ("phuc_ngam", "khop"): 1, ("phuc_ngam", "lech"): 76,
        ("tam_ky_thu_che", "khong_so"): 4, ("tam_ky_thu_che", "lech"): 1, ("truong_sinh", "lech"): 148,
        ("tuan_khong", "khong_so"): 41, ("tuan_khong", "khop"): 55, ("tuan_khong", "lech"): 75,
        ("vuong_suy", "khong_so"): 45, ("vuong_suy", "khop"): 70, ("vuong_suy", "lech"): 167,
    }
    for loai in D.SO:
        assert c[(loai, D.LECH)] > 0, loai   # mọi loại có cung đều nói được "lệch"

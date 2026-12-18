# -*- coding: utf-8 -*-
"""Lượt 5 Dương Bàn (kiểm lại độc lập, 06/12/2026): test cho từng chỗ sửa từ phát hiện của người kiểm.

Mỗi chỗ sửa có ca cố ý sai trong `cong_cu/thu_lam_hong.py` (bộ "duong_ban_luot5"): đổi mã về như cũ thì test ở đây phải trượt.
Báo cáo: `bao-cao/luot-5-kiem-lai-duong-ban/KET_QUA.md`.
"""
import csv
from pathlib import Path

from kmdg import l5_duong_ban_dung_than as D
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l5_duong_ban_yeu_to import NguCanhDB

GOC = Path(__file__).resolve().parents[2]


def _ban_vi_du(ma):
    with open(GOC / "du-lieu-kiem-thu" / f"{ma.split('-')[0]}_ban_vi_du.csv", encoding="utf-8-sig") as f:
        r = next(x for x in csv.DictReader(f) if x["ma"] == ma)
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"])


def _cau(nc, muc, ma, vai=None):
    return next(c for c in D.luan_doan_muc(nc, muc, vai).cau if c.ma == ma)


def test_gs09_bang_chung_hien_nhap_kho():
    """kiem_4c GS-09: TKCM-090 (tr.pdf 363–364, tháng 丑) 开门 ở cung mộ 8 lúc 旺相 = 入库: câu không áp, bằng chứng phải nói 入库."""
    c = _cau(_ban_vi_du("TKCM-090"), "DB-GS", "L5D-GS-09")
    assert c.trang_thai == "khong_ap"
    assert "入库" in c.dieu_kien[0].bang_chung


def test_gs09_khong_nhap_kho_thi_khong_them_chu():
    """Ca đối chứng: bàn mà 开门 không ở cung mộ thì bằng chứng không nhắc 入库."""
    nc = NguCanhDB(lap_ban("阳", 1, "甲子"), "乙亥", "壬午", "癸酉")
    c = _cau(nc, "DB-GS", "L5D-GS-09")
    if c.trang_thai == "khong_ap":
        assert "入库" not in c.dieu_kien[0].bang_chung


def test_hh_dia_nhat_can_gui_khon2_co_can_tren():
    """kiem_4b HH-11: 阴4局 戊申时, ngày 乙丑 — 地盘日干 乙 là can địa gửi ở Khôn 2, can thiên gửi không ở cung 2:
    「上乘天盘之干」 = 丁 (can thiên duy nhất của cung). Trước khi sửa cả bốn câu HH-08…11 đều 「không xét được」."""
    nc = NguCanhDB(lap_ban("阴", 4, "戊申"), "乙亥", "壬午", "乙丑")
    o = nc.ban[2]
    assert o.dia_can_ky == "乙" and not o.thien_can_ky and o.thien_can == "丁"
    tt = {m: _cau(nc, "DB-HH", m).trang_thai for m in ("L5D-HH-08", "L5D-HH-09", "L5D-HH-10", "L5D-HH-11")}
    assert tt["L5D-HH-09"] == "ap"            # 地盘日干 乙 (木) sinh 丁 (火): 对他方有利
    assert "khong_xet" not in tt.values()
    assert sum(v == "ap" for v in tt.values()) == 1   # không ghép chéo: đúng một quan hệ


def test_hh_khong_ghep_cheo_khi_co_ca_hai_can_gui():
    """Giữ quyết định phản biện 4b N4 trên 1.080 bàn (ngày 乙丑, 丙子, 己巳): HH-08/09/10/11 không bao giờ áp hai câu cùng lúc,
    và không còn 「không xét được」 vì thiếu can trên."""
    from kmdg.co_so import LUC_THAP
    so_khong_xet = 0
    for ngay in ("乙丑", "丙子", "己巳"):
        for don in "阳阴":
            for cuc in range(1, 10):
                for gio in LUC_THAP[::7]:
                    nc = NguCanhDB(lap_ban(don, cuc, gio), "乙亥", "壬午", ngay)
                    ld = D.luan_doan_muc(nc, "DB-HH")
                    tt = [c.trang_thai for c in ld.cau if c.ma in ("L5D-HH-08", "L5D-HH-09", "L5D-HH-10", "L5D-HH-11")]
                    assert sum(t == "ap" for t in tt) <= 1, (don, cuc, gio, ngay)
                    so_khong_xet += "khong_xet" in tt
    assert so_khong_xet == 0


import pytest  # noqa: E402

from kmdg.l3_duong_ban import co_at_canh_hop  # noqa: E402

# Năm ví dụ tác giả có 乙 trong cung 庚格 mà vẫn dùng cách (đo: bao-cao/luot-5-kiem-lai-duong-ban/do_at_canh_hop_vi_du.py)
VI_DU_AT_CANH = [("TKCM-084", 7, "时格", "乙, 庚 cùng lớp"), ("TKCM-114", 1, "日格", "乙, 庚 cùng lớp"),
                 ("KNCM-018", 7, "月格", "庚加乙"), ("KNCM-055", 9, "日格", "乙, 庚 cùng lớp"), ("KNCM-068", 3, "时格", "庚加乙")]


@pytest.mark.parametrize("ma, p, cach, loai", VI_DU_AT_CANH, ids=[v[0] for v in VI_DU_AT_CANH])
def test_at_canh_hop_chi_gan_co(ma, p, cach, loai):
    """kiem_4a_khung UK-06 + kiểm toán AI 2026-12-06-luot5-at-canh-hop lần 2 (d): 「乙庚合」 không loại 庚格, chỉ gắn cờ (cùng một hàm
    cho ứng kỳ và mục dụng thần). Ca cố ý sai: loại cách khi có 乙 (đọc a, b hoặc c) → ít nhất một ví dụ mất cách."""
    nc = _ban_vi_du(ma)
    assert loai in co_at_canh_hop(nc.ban[p])
    c = _cau(nc, "DB-XA", "L5D-XA-18")          # 「有庚格…能破」
    assert c.trang_thai == "ap"
    assert f"cung {p}: {cach}; cờ 乙庚合" in c.dieu_kien[0].bang_chung


def test_at_canh_hop_ung_ky_dung_chung_co():
    """Ứng kỳ L5D-UK-06 dùng cùng cờ: KNCM-018 (庚加乙 ở cung 7, 月格) trước đây không có cờ (chỉ xét cùng lớp)."""
    from kmdg.l5_duong_ban_ung_ky import moc_ung_ky
    moc = [m for m in moc_ung_ky(_ban_vi_du("KNCM-018")).moc if m.ma == "L5D-UK-06" and "cung 7" in m.phuong_phap]
    assert moc and all(any("乙庚合 (庚加乙)" in x for x in m.co) for m in moc)

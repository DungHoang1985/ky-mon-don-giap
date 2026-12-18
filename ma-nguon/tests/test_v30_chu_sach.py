# -*- coding: utf-8 -*-
"""V30 theo đúng chữ sách (anh Dũng chốt 11/12/2026; bảng quy-tac/v30_phan_loai_vai.csv, kiểm toán
bao-cao/kiem-toan-ai/2026-12-11-v30-phan-loai/XU-LY.md):
- vai sách ghi 「日干」 trơn → can ngày LÚC LẬP BÀN (tru:日), không phụ thuộc ngày sinh người dùng nhập;
- vai sách ghi 「年命日干 / 本命 / 病人日干 / 行人年命日干…」 → can sinh của người đó (nguoi:…); chưa nhập → thiếu đầu vào (không thay).
Mỗi phép có ca cố ý sai.
"""
import csv
import importlib.util
from pathlib import Path

import pytest

from kmdg.bien_the import ThamSo
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC, luan_doan
from kmdg.l5_yeu_to import NguoiHoi
from kmdg import xuat_json as X

GOC = Path(__file__).resolve().parents[2]
BANG = list(csv.DictReader(open(GOC / "quy-tac" / "v30_phan_loai_vai.csv", encoding="utf-8-sig")))
_sp = importlib.util.spec_from_file_location("ca2", GOC / "bao-cao" / "luot-sd" / "do_ca_tac_gia_sd2.py")


def _spec(m, v):
    s = MUC[m].vai[v]
    return s if isinstance(s, str) else " ".join(s)


def _loi_bang_khop_ma(bang) -> list:
    sai = []
    for r in bang:
        s = _spec(r["ma_muc"], r["vai"])
        if r["loai"].startswith("tron") and "nguoi:" in s:
            sai.append((r["ma_muc"], r["vai"], "tron mà còn nguoi:"))
        if r["loai"] in ("sinh_ngay", "sinh_nam | sinh_ngay", "khac") and "nguoi:" not in s:
            sai.append((r["ma_muc"], r["vai"], "can sinh mà không nguoi:"))
    return sai


def test_bang_phan_loai_khop_ma():
    assert len(BANG) == 38
    assert _loi_bang_khop_ma(BANG) == []


def test_bang_phan_loai_ca_co_y_sai():
    sai = [dict(r, loai="tron") if r["ma_muc"] == "DT-QG" else r for r in BANG]
    assert _loi_bang_khop_ma(sai) == [("DT-QG", "年命", "tron mà còn nguoi:")]


def test_khong_con_vai_nguoi_ngoai_bang():
    co = {(m, v) for m, x in MUC.items() for v, s in x.vai.items() if "nguoi:" in (s if isinstance(s, str) else " ".join(s))}
    trong_bang = {(r["ma_muc"], r["vai"]) for r in BANG}
    assert co - trong_bang == {("DT-CH", "年命")}   # vai tách 11/12 (vế 年命 của 「日干年命」)


def _ban_cq(ma):
    ca2 = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(ca2)
    b = ca2.CQ[ma]
    ban = lap_ban(b["don"], int(b["cuc"]), b["gio"])
    ts = ThamSo()
    l3 = trang_thai(ban, b["ngay"], b["thang"], ts)
    return b, ban, l3, cach_cuc(ban, l3, b["nam"], b["thang"], b["ngay"], ts)


def test_cq38_16_si_tu_la_can_ngay_lap_ban():
    """「以日干为士子」: sĩ tử = can ngày lập bàn 辛 (tác giả ví dụ 16) — nhập ngày sinh khác cũng không đổi (ca cố ý sai: nếu còn dùng
    ngày sinh thì cung đổi)."""
    b, ban, l3, l4 = _ban_cq("CQ38-16")
    a = luan_doan(ban, "DT-XH", b["nam"], b["thang"], b["ngay"], l3=l3, l4=l4, goi_y_huong=False)
    c = luan_doan(ban, "DT-XH", b["nam"], b["thang"], b["ngay"], nguoi=NguoiHoi(ngay_sinh="丙寅", nam_sinh="丙寅"), l3=l3, l4=l4,
                  goi_y_huong=False)
    assert {v.cung for v in a.vai["士子"]} == {v.cung for v in c.vai["士子"]} == {1}


def test_cq38_15_benh_nhan_khong_thay_the():
    """「以病人日干为主」: chưa nhập → câu cần can người bệnh chưa xét (không lấy tạm can ngày lập bàn → không ra 'tốt' một chiều như
    trước 11/12); nhập 庚 (tác giả: 「年命日干庚」) → BJ-05 và BJ-09 cùng áp."""
    b, ban, l3, l4 = _ban_cq("CQ38-15")
    a = luan_doan(ban, "DT-BJ", b["nam"], b["thang"], b["ngay"], l3=l3, l4=l4, goi_y_huong=False)
    assert a.vai["日干"] == () and any(c.ma == "DT-BJ-09" for c, _ in a.chua_xet)
    # BJ-05 (không cần can người) vẫn áp → nghiêng tốt nhưng là kết luận TẠM, có lời xin nhập năm / ngày sinh (trước 11/12: tốt
    # dứt khoát vì BJ-09 bị xét lặng lẽ trên can ngày lập bàn)
    ll = a.loi_luan
    assert ll["tam_thoi"] is True and any(c["khoa"] == "nien_menh" for c in ll["can_nhap_them"])
    # SD-4: câu kết luận báo "kết luận tạm … nhập thêm"; lời xin nhập là một câu riêng "Nhập thêm để xem đủ hơn: …ngày sinh…"
    assert "kết luận tạm: có thể đổi khi bạn nhập thêm thông tin" in ll["ket_qua"][0]
    assert any(s.startswith("Nhập thêm để xem đủ hơn:") and "ngày sinh" in s for s in ll["ket_qua"])
    c = luan_doan(ban, "DT-BJ", b["nam"], b["thang"], b["ngay"], nguoi=NguoiHoi(ngay_sinh="庚辰", nam_sinh="庚辰"), l3=l3, l4=l4,
                  goi_y_huong=False)
    assert {"DT-BJ-05", "DT-BJ-09"} <= c.ma_ap()


def test_json_ngay_sinh():
    t = "2026-03-05T10:30:00+07:00"
    j = X.lap_luan_doan_json(t, "DT-BJ", ngay_sinh="2000-01-01")     # 2000-01-01 = 戊午 (mốc l0_lich.can_chi_ngay)
    assert j["luan_doan"]["vai"]["日干"]
    j0 = X.lap_luan_doan_json(t, "DT-BJ")
    assert not j0["luan_doan"]["vai"]["日干"]
    for sai in ("2000/01/01", "01-01-2000", 20000101, "2000-13-01"):
        with pytest.raises(ValueError):
            X.lap_luan_doan_json(t, "DT-BJ", ngay_sinh=sai)

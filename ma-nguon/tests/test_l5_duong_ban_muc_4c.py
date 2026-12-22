# -*- coding: utf-8 -*-
"""Lượt 4c Dương Bàn — mục dụng thần theo việc 行人走失, 钱物丢失, 刑事案件, 官司诉讼 (kmdg.l5_duong_ban_muc_4c, gắn vào khung
l5_duong_ban_dung_than sau lượt 4b).

Tiêu chí: bao-cao/luot-4c-duong-ban/TIEU_CHI.md (C1–C13). Cách đọc đã chọn: bao-cao/kiem-toan-ai/2026-12-06-4c-hanh-nhan/
QUYET_DINH.md (H1–H8). Mỗi điểm quyết định có ca cố ý sai (cách đọc bị loại) và ca đó phải trượt.
"""
import json
from collections import Counter

import pytest
from conftest import DU_LIEU, QUY_TAC, doc_csv

from cong_cu.quet_1080 import tru_cua
from kmdg import l5_duong_ban_dung_than as D
from kmdg import l5_duong_ban_muc_4c as M
from kmdg import xuat_json as X
from kmdg.co_so import LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.l5_duong_ban_yeu_to import NguCanhDB
from kmdg.loi import ChuaHoTro, ToHopCam

CUC_1080 = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
VD = {r["ma"]: r for r in doc_csv("TKCM_ban_vi_du.csv", DU_LIEU)}
BANG_L5D = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", QUY_TAC) if r["ma"].startswith("L5D-")}
MUC_4C = [D.MUC[m] for m in M.MA_MUC_4C]
TRU = ("乙亥", "壬午", "癸酉")


def nc_vd(ma: str, **kw) -> NguCanhDB:
    r = VD[ma]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"], **kw)


def cau(ld, ma: str):
    return next(c for c in ld.cau if c.ma == ma)


def tt(ld, ma: str) -> str:
    return cau(ld, ma).trang_thai


# ---------- C1: mã, nguồn, khóa, bảng ----------
def test_muc_4c_da_gan_vao_khung_sau_4b():
    ma_db = [m.ma for m in D.MUC_DB]
    i = ma_db.index(M.MA_MUC_4C[0])
    assert ma_db[i:i + len(M.MA_MUC_4C)] == list(M.MA_MUC_4C)   # liền nhau; lượt 4d đăng ký sau (test_l5_duong_ban_muc_4d.py)
    assert ma_db.index("DB-XR") < ma_db.index("DB-XS")   # 4c dùng điều kiện của 4b: 4b phải đăng ký trước
    assert [len(m.cau) for m in MUC_4C] == [22, 15, 27, 21] and [len(m.xem) for m in MUC_4C] == [7, 3, 4, 2]
    for m in MUC_4C:
        for c in m.cau + m.xem:
            r = BANG_L5D[c.ma]
            assert r["sach"] == "TKCM" and r["khoa_tra"] == c.khoa and "06/12/2026" in r["nhap_goc"], c.ma
            assert D.NGUON[c.ma] == f"TKCM {r['vi_tri']} [in {r['trang_in']}]"


def test_nhap_mo_dun_4c_truoc_khung_khong_vo():
    """Mô-đun 4c không nhập khung ở đầu tệp (tránh nhập vòng): nhập nó trước vẫn được, D gán khi khung đăng ký."""
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-c", "import kmdg.l5_duong_ban_muc_4c as m; import kmdg.l5_duong_ban_dung_than as d; "
                        "assert m.D is d and 'DB-GS' in d.MUC"], capture_output=True, text=True, cwd=str(QUY_TAC.parent / "ma-nguon"))
    assert r.returncode == 0, r.stderr


def test_khong_doc_tep_khong_goi_mang():
    import re
    from conftest import GOC
    mau = r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]|socket|urllib|requests|http"
    s = (GOC / "ma-nguon" / "kmdg" / "l5_duong_ban_muc_4c.py").read_text(encoding="utf-8")
    assert not re.search(mau, s, re.M)


# ---------- C6: chặn Phi Bàn ----------
def test_c6_muc_4c_tu_choi_phi_ban():
    for m in M.MA_MUC_4C:
        with pytest.raises(ToHopCam) as e:
            D.luan_doan_muc(lap_phi_ban("阳", 1, "乙丑"), m)
        assert e.value.ma == "C6"


def test_vai_chon_ngoai_danh_sach_bi_tu_choi():
    nc = nc_vd("TKCM-081")
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-XA", {"罪犯": ("than:白",)})
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-XS", {"用神": ("天乙",)})   # 天乙 chỉ là lựa chọn của mục 官司
    D.luan_doan_muc(nc, "DB-GS", {"用神": ("天乙",)})


# ---------- C7: JSON ----------
@pytest.mark.slow
def test_json_muc_4c():
    dm = X.muc_chuyen_ban_json()
    assert set(M.MA_MUC_4C) <= {m["ma"] for m in dm}
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", "DB-XA", vai_chon={"罪犯": ["sao:蓬"]})
    assert json.loads(json.dumps(r, ensure_ascii=False)) == r and r["muc"]["vai"]["罪犯"] == ["sao:蓬"]
    for c in r["muc"]["cau"]:
        assert c["trang_thai"] in ("ap", "khong_ap", "khong_xet") and c["nguon"]["sach"] == "TKCM", c["ma"]
    for m in M.MA_MUC_4C:
        r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", m)
        assert json.loads(json.dumps(r, ensure_ascii=False)) == r


def test_thieu_tru_thang_thi_khong_xet():
    nc = NguCanhDB(lap_ban("阳", 1, "己巳"))
    ld = D.luan_doan_muc(nc, "DB-XS")
    assert tt(ld, "L5D-XS-04") in ("khong_xet", "khong_ap") and tt(ld, "L5D-XS-09") in ("khong_xet", "khong_ap")
    assert "khong_xet" in {tt(ld, "L5D-XS-09"), tt(ld, "L5D-XS-10")}
    assert tt(D.luan_doan_muc(nc, "DB-GS"), "L5D-GS-09") == "khong_xet"   # 开门入墓 (L3D-NM-04) cần trụ tháng


# ---------- C3: quét 1.080 bàn × 3 bộ trụ ----------
@pytest.mark.slow
def test_quet_1080_cau_chet_va_luon_ap():
    dem, n = Counter(), 0
    for i, c in enumerate(CUC_1080):
        b = lap_ban(*c)
        for k in range(3):
            nam, thang, ngay, sinh = tru_cua(i, k)
            nc = NguCanhDB(b, nam, thang, ngay, nam_menh=sinh)
            n += 1
            for m in MUC_4C:
                for kq in D.luan_doan_muc(nc, m.ma).cau:
                    dem[kq.ma] += kq.trang_thai == "ap"
    ma_cau = [c.ma for m in MUC_4C for c in m.cau]
    assert not {ma for ma in ma_cau if dem[ma] == 0}, "câu chết"
    assert not {ma for ma in ma_cau if dem[ma] == n}, "câu luôn áp"


# ---------- Điều kiện mới của 4c ----------
def test_can_duoi_va_can_tren():
    """can_duoi: can địa bàn cùng tầng ngay dưới can thiên bàn (TKCM-088 cung 1: thiên 辛 trên địa 戊); can_tren: can thiên bàn cùng tầng
    ngay trên can địa bàn (cung 4: địa 辛 dưới thiên 丁). Ca cố ý sai: đổi lớp (thiên 辛 với can_tren) thì không xét được."""
    nc = nc_vd("TKCM-088")
    v = dict(D.vai_cua(D.MUC["DB-GS"]), 地盘辛=("dia_can:辛",))
    assert D.danh_gia(nc, ("can_duoi", "罪人", frozenset("戊"), ""), v).dung is True
    assert D.danh_gia(nc, ("can_duoi", "罪人", frozenset("丁"), ""), v).dung is False
    assert D.danh_gia(nc, ("can_tren", "地盘辛", frozenset("丁"), ""), v).dung is True
    assert D.danh_gia(nc, ("can_tren", "罪人", frozenset("丁"), ""), v).dung is None


def test_can_duoi_cua_sao_la_dia_can_cung():
    """「天乙…下临辛为天狱」 (TKCM-090, tr.pdf 363): dụng thần là sao thì 「下临」 = can địa bàn của cung. Ca cố ý sai: sao không có can
    → không xét."""
    ld = D.luan_doan_muc(nc_vd("TKCM-090"), "DB-GS", {"用神": ("天乙",)})
    assert tt(ld, "L5D-GS-18") == "ap" and "địa 辛" in cau(ld, "L5D-GS-18").dieu_kien[0].bang_chung
    assert tt(D.luan_doan_muc(nc_vd("TKCM-090"), "DB-GS"), "L5D-GS-18") == "khong_ap"   # 用神 mặc định 日干: cung 9 trên 丁


def test_nghi_qh_chieu():
    """「天盘六仪克地盘六仪」 / 「地盘六仪生天盘六仪」: chỉ giữa hai nghi, đúng chiều. Ca cố ý sai: 天生地 tính là 地生天."""
    for c in CUC_1080[:120]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        o = nc.ban[nc.vi_tri("mon:杜")[0].cung]
        v = D.vai_cua(D.MUC["DB-XA"])
        t, d = o.thien_can, o.dia_can
        kq = D.danh_gia(nc, ("nghi_qh", "杜门", "地生天", ""), v).dung
        nghi = set(M.NGHI)
        if t in nghi and d in nghi and not o.thien_can_ky:
            assert kq is (D.quan_he_hanh(M.HANH_CAN[d], M.HANH_CAN[t]) == "生"), (c, t, d)
        elif not ({t, o.thien_can_ky} & nghi and {d, o.dia_can_ky} & nghi):
            assert kq is False


def test_canh_dem_hai_cach():
    """XA-21 「一局中同时出现两个庚格」: TKCM-081 庚 trên 丁 = can tháng và can ngày → 月格 + 日格; TKCM-082 chỉ 月格."""
    assert tt(D.luan_doan_muc(nc_vd("TKCM-081"), "DB-XA"), "L5D-XA-21") == "ap"
    assert tt(D.luan_doan_muc(nc_vd("TKCM-082"), "DB-XA"), "L5D-XA-21") == "khong_ap"


# ---------- C5: 庚格 định ngày về / phá án đối chiếu với mục 行人归期 DB-XR (lượt 4b) ----------
@pytest.mark.slow
def test_canh_cach_trung_db_xr():
    """XS-19…22 (行人, tr.pdf 307) và XA-22…25 (刑事, tr.pdf 342) dùng cùng điều kiện 庚格 với CX-16…19 của DB-XR (tr.pdf 292): trên mọi
    bàn, trạng thái ba bộ câu phải bằng nhau (cả ngoại lệ 不格)."""
    for i, c in enumerate(CUC_1080):
        nam, thang, ngay, _ = tru_cua(i, i % 3)
        nc = NguCanhDB(lap_ban(*c), nam, thang, ngay)
        xr = [tt(D.luan_doan_muc(nc, "DB-XR"), f"L5D-CX-{n}") for n in (16, 17, 18, 19)]
        xs = [tt(D.luan_doan_muc(nc, "DB-XS"), f"L5D-XS-{n}") for n in (19, 20, 21, 22)]
        xa = [tt(D.luan_doan_muc(nc, "DB-XA"), f"L5D-XA-{n}") for n in (22, 23, 24, 25)]
        assert xr == xs == xa, c


# ---------- C4: ví dụ sách (bao-cao/luot-4c-duong-ban/vi_du_tac_gia_*.md) ----------
VI_DU = [   # (bàn, mục, câu, vai chọn, năm sinh, câu tác giả)
    ("TKCM-062", "DB-XS", "L5D-XS-18", {"用神": ("月干",)}, "辛巳", "九星反吟 (tr.pdf 308)"),
    ("TKCM-063", "DB-XS", "L5D-XS-01", {"用神": ("时干",)}, "壬戌", "时干戊落乾6宫，逢空亡 (tr.pdf 309)"),
    ("TKCM-063", "DB-XS", "L5D-XS-17", {"用神": ("时干",)}, "壬戌", "九星伏吟主慢 (tr.pdf 309)"),
    ("TKCM-063", "DB-XS", "L5D-XS-08", {"用神": ("时干",)}, "壬戌", "日干生时干也主难归 (tr.pdf 309)"),
    ("TKCM-064", "DB-XS", "L5D-XS-07", None, None, "日、时同宫，也主能够找回 (tr.pdf 310)"),
    ("TKCM-064", "DB-XS", "L5D-XS-18", None, None, "九星反吟，主出行之人能够回来 (tr.pdf 310)"),
    ("TKCM-065", "DB-XS", "L5D-XS-10", None, "丁巳", "临死惊伤景四门，反而容易回来 (tr.pdf 311)"),
    ("TKCM-067", "DB-XS", "L5D-XS-11", {"用神": ("时干",)}, None, "九地 (tr.pdf 314)"),
    ("TKCM-068", "DB-XS", "L5D-XS-16", {"用神": ("时干",)}, None, "六合 / 人平安 (tr.pdf 315)"),
    ("TKCM-069", "DB-XS", "L5D-XS-18", {"用神": ("时干",)}, None, "九星反吟 (tr.pdf 317)"),
    ("TKCM-071", "DB-XS", "L5D-XS-10", {"用神": ("时干",)}, None, "时干临死门…一定能回来 (tr.pdf 319)"),
    ("TKCM-073", "DB-SW", "L5D-SW-01", None, None, "日干、时干同落震3宫 (tr.pdf 327)"),
    ("TKCM-073", "DB-SW", "L5D-SW-03", None, None, "八门反吟…主快 (tr.pdf 327)"),
    ("TKCM-073", "DB-SW", "L5D-SW-06", None, None, "阳遁内盘，也主快主近 (tr.pdf 327)"),
    ("TKCM-076", "DB-SW", "L5D-SW-03", None, None, "九星反吟主快 (tr.pdf 330)"),
    ("TKCM-078", "DB-SW", "L5D-SW-01", None, None, "日干辛、时干辛同落坤2宫，文件既未丢 (tr.pdf 333)"),
    ("TKCM-081", "DB-XA", "L5D-XA-17", None, None, "八门反吟，贼易被获 (tr.pdf 343)"),
    ("TKCM-081", "DB-XA", "L5D-XA-09", None, None, "在阳遁内盘，故为单位内部人 (tr.pdf 343)"),
    ("TKCM-081", "DB-XA", "L5D-XA-14", None, None, "庚…直克玄武所落坎1宫 (tr.pdf 343–344)"),
    ("TKCM-081", "DB-XA", "L5D-XA-24", None, None, "庚下临丁，既为月格又为日格，故必在今日破获 (tr.pdf 344)"),
    ("TKCM-082", "DB-XA", "L5D-XA-15", None, None, "白虎…受玄武落宫所克，伤门…生玄武 (tr.pdf 345)"),
    ("TKCM-082", "DB-XA", "L5D-XA-23", None, None, "庚下又临辛，正为月格…在月内可破案 (tr.pdf 345)"),
    ("TKCM-083", "DB-XA", "L5D-XA-21", {"罪犯": ("sao:蓬",)}, None, "逢两个庚格，更说明此案一定能破 (tr.pdf 347)"),
    ("TKCM-083", "DB-XA", "L5D-XA-03", {"罪犯": ("sao:蓬",)}, None, "蓬星临癸，为在逃犯 (tr.pdf 346)"),
    ("TKCM-083", "DB-XA", "L5D-XA-04", {"罪犯": ("sao:蓬",)}, None, "临伤门，会开车 (tr.pdf 346)"),
    ("TKCM-084", "DB-XA", "L5D-XA-25", {"罪犯": ("sao:蓬",)}, None, "兑7宫庚加壬为时格 (tr.pdf 349)"),
    ("TKCM-084", "DB-XA", "L5D-XA-15", {"罪犯": ("sao:蓬",)}, None, "木难以克土…短期内也难以破 (tr.pdf 349)"),
    ("TKCM-085", "DB-XA", "L5D-XA-17", {"罪犯": ("sao:蓬",)}, None, "九星反吟 (tr.pdf 352)"),
    ("TKCM-086", "DB-XA", "L5D-XA-16", {"罪犯": ("sao:蓬",)}, None, "死门在坤2宫伏吟 → 破不了 (tr.pdf 354–355)"),
    ("TKCM-086", "DB-XA", "L5D-XA-12", {"罪犯": ("sao:蓬",)}, None, "死门…临乙奇…男女关系 (tr.pdf 354)"),
    ("TKCM-086", "DB-XA", "L5D-XA-01", {"罪犯": ("sao:蓬",)}, None, "天蓬星…临庚为要犯 (tr.pdf 354)"),
    ("TKCM-089", "DB-GS", "L5D-GS-07", None, None, "开门…生值符宫…法院向原告 (tr.pdf 361)"),
    ("TKCM-089", "DB-GS", "L5D-GS-04", None, None, "值符落坤2宫生天乙所落兑7宫，原告也愿意调解 (tr.pdf 361)"),
    ("TKCM-089", "DB-GS", "L5D-GS-15", None, None, "六合…逢空亡…证据不足 (tr.pdf 361)"),
    ("TKCM-090", "DB-GS", "L5D-GS-04", None, None, "原告生被告 (tr.pdf 363)"),
    ("TKCM-090", "DB-GS", "L5D-GS-08", None, None, "开门落宫生被告宫 (tr.pdf 363)"),
    ("TKCM-090", "DB-GS", "L5D-GS-18", {"用神": ("天乙",)}, None, "天乙…下临辛为天狱 (tr.pdf 363)"),
    ("TKCM-092", "DB-GS", "L5D-GS-01", None, None, "被告坤土受仲裁机关和原告震木之克，原告必胜诉 (tr.pdf 368)"),
    ("TKCM-088", "DB-GS", "L5D-GS-17", {"用神": ("月干",)}, None, "4宫地盘辛上又逢丁奇…所以断不会判刑 (tr.pdf 361)"),
    ("TKCM-090", "DB-GS", "L5D-GS-17", None, None, "以辛为罪人上乘乙奇，也为能被释放之象 (tr.pdf 363)"),
    ("TKCM-068", "DB-XS", "L5D-XS-09", {"用神": ("时干",)}, None, "申月兑宫旺相 (tr.pdf 315)"),
    ("TKCM-085", "DB-XA", "L5D-XA-25", {"罪犯": ("sao:蓬",)}, None,
     "时格 ở cung 6 (tác giả dùng, tr.pdf 352): cung 6 chỉ 空 theo tuần ngày, không làm 不格 (QUYET_DINH 4d E1)"),
]
LECH_VD = {   # (bàn, câu): (trạng thái máy, lý do máy khác người giải)
    ("TKCM-063", "L5D-XS-09"): ("khong_ap", "tác giả 「用神临开休生杜四门不思归」 chỉ theo cửa; máy đòi thêm 用神旺相 (sách), cung 6 tháng 卯 là 死"),
    ("TKCM-066", "L5D-XS-19"): ("khong_ap", "庚 ở cung 7 gặp 空亡 → 不格 (TKCM tr.pdf 292, lượt 4b); tác giả vẫn gọi 年格"),
    ("TKCM-067", "L5D-XS-10"): ("khong_ap", "tác giả xét 死门 / 天柱 「凶不起来」 theo tháng; máy: cung 4 tháng 卯 旺 nên không 休囚 (H1)"),
    ("TKCM-072", "L5D-XS-16"): ("ap", "用神 月干 cung 1 có 六合 (安全); thực tế người bị hại — tác giả dựa 年命 入墓 + 空"),
    ("TKCM-076", "L5D-SW-11"): ("ap", "玄武宫克时干宫 nhưng tác giả loại vì 玄武 空亡 (sách không nêu ngoại lệ này)"),
    ("TKCM-076", "L5D-SW-05"): ("ap", "时干 cung 8 空亡 → 难找回; tác giả kết tìm được nhờ 日时相生, 景门 (câu ngoài sách)"),
    ("TKCM-077", "L5D-SW-04"): ("ap", "tác giả 「日、时比和物不失」 (比和 không có trong quy tắc chương); máy: không đồng cung, không sinh → 相反"),
    ("TKCM-083", "L5D-XA-16"): ("ap", "门伏吟 → 难破 nhưng tác giả kết 能破 nhờ hai 庚格 (XA-21 cũng áp: máy hiện cả hai)"),
    ("TKCM-083", "L5D-XA-14"): ("khong_ap", "值使惊门 冲克 天蓬 nhưng tháng 巳 Kim tử (không 旺相); tác giả bỏ điều kiện 旺相"),
    ("TKCM-086", "L5D-XA-20"): ("ap", "杜门逢壬 → 一般也能破案; tác giả bỏ qua, kết 破不了 (đúng thực tế)"),
    ("TKCM-087", "L5D-GS-14"): ("khong_ap", "景门 空亡 nhưng cung có 白虎 (không 玄 / 蛇); tác giả vẫn kết 不实 (sách: 「空亡，又乘玄武或腾蛇」)"),
    ("TKCM-089", "L5D-GS-14"): ("khong_ap", "như TKCM-087: 景门 空 乘 白虎"),
    ("TKCM-090", "L5D-GS-09"): ("khong_ap", "开门 ở cung 8 tháng 丑: môn 旺相 → 入库, không 入墓 (L3D-NM-04); tác giả dùng 「开门入墓，问官糊涂」"),
}
VAI_VD = {"TKCM-063": ({"用神": ("时干",)}, "壬戌"), "TKCM-066": ({"用神": ("时干",)}, None), "TKCM-067": ({"用神": ("时干",)}, None),
          "TKCM-072": ({"用神": ("月干",)}, "丁未"), "TKCM-083": ({"罪犯": ("sao:蓬",)}, None),
          "TKCM-085": ({"罪犯": ("sao:蓬",)}, None), "TKCM-086": ({"罪犯": ("sao:蓬",)}, None),
          "TKCM-087": ({"用神": ("年干",)}, None)}


@pytest.mark.parametrize("ban, muc, ma, vai, sinh, cau_sach", VI_DU)
def test_vi_du_sach(ban, muc, ma, vai, sinh, cau_sach):
    assert tt(D.luan_doan_muc(nc_vd(ban, nam_menh=sinh), muc, vai), ma) == "ap", (ban, cau_sach)


@pytest.mark.parametrize("ban, ma", sorted(LECH_VD))
def test_lech_vi_du_co_ten(ban, ma):
    """Chỗ máy khác người giải: giữ danh sách có lý do; trạng thái đổi thì xem lại và sửa danh sách."""
    muc = next(m.ma for m in MUC_4C if any(c.ma == ma for c in m.cau))
    vai, sinh = VAI_VD.get(ban, (None, None))
    ket = tt(D.luan_doan_muc(nc_vd(ban, nam_menh=sinh), muc, vai), ma)
    assert ket == LECH_VD[(ban, ma)][0], LECH_VD[(ban, ma)][1]


# ---------- Các điểm quyết định (bao-cao/kiem-toan-ai/2026-12-06-4c-hanh-nhan/QUYET_DINH.md) ----------
def test_h1_vuong_tuong_theo_cung():
    """H1 (a): 「用神旺相」 = hành cung dụng thần theo tháng. TKCM-068: 时干 己 ở cung 7 tháng 申 — tác giả 「申月兑宫旺相」. Ca cố ý
    sai (b): chính can 己 theo tháng là 休."""
    nc = nc_vd("TKCM-068")
    v = D.vai_cua(D.MUC["DB-XS"], {"用神": ("时干",)})
    assert D.danh_gia(nc, D.VUONG("用神"), v).dung is True
    assert D.danh_gia(nc, ("tt", "用神", frozenset("旺相"), ("L3D-VS-01",), ""), v).dung is False


def test_h1_huyen_vu_theo_cung_khong_hang_so_thang():
    """H1 (a) cho 玄武 (SW-14 / 15): theo cung nên cùng tháng vẫn đổi theo bàn. Ca cố ý sai (c): thần 玄武 (Thủy) theo tháng — cùng
    tháng thì mọi bàn như nhau."""
    sw14, sai = set(), set()
    for c in CUC_1080[::9]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        sw14.add(tt(D.luan_doan_muc(nc, "DB-SW"), "L5D-SW-14"))
        sai.add(D.danh_gia(nc, ("tt", "玄武", frozenset("旺相"), ("L3D-VS-04",), ""), D.vai_cua(D.MUC["DB-SW"])).dung)
    assert sw14 == {"ap", "khong_ap"} and len(sai) == 1


def test_h2_xs06_cum_hung_ca_bon_hoac_trang_thai():
    """H2: XS-06 = 休囚 + (cả bốn 凶星凶神凶门凶格, hoặc một trong 入墓 / 空亡 / 击刑). TKCM-070 (tác giả: được thu nhận, tốt): 日干
    休囚, có 凶星 và 凶神 nhưng không đủ bốn, không 入墓 / 空 / 刑 → không áp. Ca cố ý sai: một trong bảy → áp. TKCM-063 (khó về):
    时干 空 (tuần giờ) → áp."""
    ld = D.luan_doan_muc(nc_vd("TKCM-070"), "DB-XS")
    assert tt(ld, "L5D-XS-06") == "khong_ap" and cau(ld, "L5D-XS-06").dieu_kien[0].dung is True
    bay = (D.H, [("sao_o", "用神", D.HUNG_TINH, ""), ("than", "用神", M.HUNG_THAN), ("hung_mon", "用神"), ("hung_cach", "用神")], "")
    assert D.danh_gia(nc_vd("TKCM-070"), bay, D.vai_cua(D.MUC["DB-XS"])).dung is True   # cách đọc bị loại sẽ áp
    assert tt(D.luan_doan_muc(nc_vd("TKCM-063"), "DB-XS", {"用神": ("时干",)}), "L5D-XS-06") == "ap"


def test_h2_xs04_ca_nam():
    """H2: XS-04 giữ 旺相 + cả năm thứ tốt (như 「吉门吉格吉神」 = cả ba, 4a M2). TKCM-066: 时干 旺相, có 三奇 nhưng 景门 → không áp;
    bằng chứng ghi từng thứ đủ / thiếu. Ca cố ý sai: một trong năm → áp."""
    ld = D.luan_doan_muc(nc_vd("TKCM-066"), "DB-XS", {"用神": ("时干",)})
    assert tt(ld, "L5D-XS-04") == "khong_ap"
    bc = cau(ld, "L5D-XS-04").dieu_kien[1].bang_chung
    assert "得三奇: đủ" in bc and "吉门: thiếu" in bc


def test_h3_khong_vong_tuan_gio():
    """H3: 「空亡」 của bốn chương tính theo tuần trụ giờ. TKCM-088: cung 2 của 用神 (月干) chỉ 空 theo tuần ngày → GS-21 không áp,
    bằng chứng vẫn ghi 「空 theo trụ ngày」. Ca cố ý sai: tính cả tuần ngày → áp."""
    nc, vai = nc_vd("TKCM-088"), {"用神": ("月干",)}
    ld = D.luan_doan_muc(nc, "DB-GS", vai)
    assert tt(ld, "L5D-GS-21") == "khong_ap" and "theo trụ ngày" in cau(ld, "L5D-GS-21").dieu_kien[0].bang_chung
    assert D.danh_gia(nc, ("khong", "用神"), D.vai_cua(D.MUC["DB-GS"], vai)).dung is True


@pytest.mark.slow
def test_h4_phan_bu_chia_doi_ban():
    """H4: 「相反」 = phần bù — XA-14 và XA-15 không cùng áp, không cùng trượt (khi xét được); SW-04 không áp khi SW-01 / 02 / 03 áp."""
    for c in CUC_1080[::7]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        ld = D.luan_doan_muc(nc, "DB-XA")
        assert {tt(ld, "L5D-XA-14"), tt(ld, "L5D-XA-15")} == {"ap", "khong_ap"}, c
        ld = D.luan_doan_muc(nc, "DB-SW")
        if "ap" in {tt(ld, f"L5D-SW-0{i}") for i in (1, 2, 3)}:
            assert tt(ld, "L5D-SW-04") == "khong_ap"


def test_h4_tkcm_086_chi_phan_bu_moi_ap():
    """TKCM-086 (破不了): công an cùng cung với 天蓬 (比和), 值使 được 天蓬 sinh — không bên nào 旺相 冲克. Phần bù → XA-15 áp. Ca cố ý
    sai (đối nghịch thật: 罪犯克公安 hoặc 公安生罪犯) → không áp, mất kết luận đúng thực tế."""
    nc = nc_vd("TKCM-086")
    v = D.vai_cua(D.MUC["DB-XA"], {"罪犯": ("sao:蓬",)})
    assert tt(D.luan_doan_muc(nc, "DB-XA", {"罪犯": ("sao:蓬",)}), "L5D-XA-15") == "ap"
    nguoc = (D.H, [x for p in ("伤门", "白虎", "庚", "值使") for x in (("cung", "克", "罪犯", p), ("cung", "生", p, "罪犯"))], "")
    assert D.danh_gia(nc, nguoc, v).dung is False


def test_h5_sao_hoac_mon():
    """H5 (a): 「星门反吟」 = sao hoặc môn. TKCM-085 chỉ 九星反吟, tác giả kết 能破 (XA-17). Ca cố ý sai: đòi cả sao và môn → không áp."""
    nc = nc_vd("TKCM-085")
    assert tt(D.luan_doan_muc(nc, "DB-XA", {"罪犯": ("sao:蓬",)}), "L5D-XA-17") == "ap"
    v = D.vai_cua(D.MUC["DB-XA"])
    assert D.danh_gia(nc, (D.V, [("phan_ngam", ("sao",)), ("phan_ngam", ("mon",))], ""), v).dung is False


def test_h6_luc_nghi_o_cung_do_mon():
    """H6 (a): hai vế 「天盘六仪克地盘六仪」 / 「地盘六仪生天盘六仪」 xét ở cung 杜门. Ca cố ý sai (c, bất kỳ cung): có bàn XA-20 không áp
    mà cung khác có 天克地 — cách (c) sẽ áp."""
    v = D.vai_cua(D.MUC["DB-XA"])
    co = 0
    for c in CUC_1080[:216]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        if tt(D.luan_doan_muc(nc, "DB-XA"), "L5D-XA-20") != "khong_ap":
            continue
        vc = dict(v, **{f"cung{p}": (f"cung:{p}",) for p in (1, 8, 3, 4, 9, 2, 7, 6)})
        co += any(D.danh_gia(nc, ("nghi_qh", f"cung{p}", "天克地", ""), vc).dung for p in (1, 8, 3, 4, 9, 2, 7, 6))
    assert co > 0


def test_h7_vong_trum_dau_moi_cung():
    """H7 (a): GS-20 xét mọi cung có thiên 壬 / 癸 trên địa 辛 (không buộc cung 用神). Ca cố ý sai (b): buộc cùng cung 日干 → có bàn GS-20
    áp mà 日干 ở cung khác."""
    khac = 0
    for c in CUC_1080[:216]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        if tt(D.luan_doan_muc(nc, "DB-GS"), "L5D-GS-20") != "ap":
            continue
        tan = {p for p in range(1, 10) if nc.ban[p].dia_can == "辛" or nc.ban[p].dia_can_ky == "辛"}
        khac += not ({v.cung for v in nc.vi_tri("日干")} & tan)
    assert khac > 0


def test_h8_tan_hai_lop():
    """H8 (c): 「甲午辛临…」 xét thiên 辛 (can dưới nó) và địa 辛 (can trên nó), bằng chứng ghi lớp. TKCM-088: thiên 辛 trên 戊, địa 辛
    dưới 丁 → GS-17 áp, GS-16 không (tác giả 「不逢壬、癸」 xét cả hai lớp). Ca cố ý sai (a, chỉ thiên 辛) → GS-17 không áp."""
    nc = nc_vd("TKCM-088")
    ld = D.luan_doan_muc(nc, "DB-GS", {"用神": ("月干",)})
    assert tt(ld, "L5D-GS-17") == "ap" and tt(ld, "L5D-GS-16") == "khong_ap"
    bc = cau(ld, "L5D-GS-17").dieu_kien[0].bang_chung
    assert "天盘辛下临乙、丙、丁: thiếu" in bc and "地盘辛上逢乙、丙、丁: đủ" in bc
    assert D.danh_gia(nc, ("can_duoi", "罪人", frozenset("乙丙丁"), ""), D.vai_cua(D.MUC["DB-GS"])).dung is False


@pytest.mark.parametrize("ban, muc, ma, dong", [
    ("TKCM-084", "DB-XA", "L5D-XA-32", "庚上之干: địa 庚 ở cung 2 dưới thiên 丁"),   # 「地盘庚在中五宫寄坤2宫，上乘之干为丁」 tr.pdf 350
    ("TKCM-084", "DB-XA", "L5D-XA-32", "庚下之干: thiên 庚 ở cung 7 trên địa 壬"),   # 「兑7宫庚加壬为时格」 (庚 gửi theo 天禽)
    ("TKCM-073", "DB-SW", "L5D-SW-21", "庚上之干: địa 庚 ở cung 3 dưới thiên 壬"),   # 「壬午日，庚上所乘之干」 tr.pdf 328
    ("TKCM-074", "DB-SW", "L5D-SW-21", "庚上之干: địa 庚 ở cung 2 dưới thiên 壬"),   # 「西南坤宫地盘庚上之干」 tr.pdf 329
])
def test_canh_tren_duoi_can_gui(ban, muc, ma, dong):
    """庚上 / 庚下之干: can gửi (theo 天禽, hoặc can địa Trung 5 gửi Khôn 2) ghép với can duy nhất của lớp kia. Ca cố ý sai (chỉ ghép
    cùng tầng chính–chính, gửi–gửi): TKCM-084 mất cả hai dòng tác giả dùng."""
    xem = next(x for x in D.luan_doan_muc(nc_vd(ban), muc).xem if x.ma == ma)
    assert dong in xem.noi_dung, xem.noi_dung



# ---------- Sửa theo phản biện độc lập (bao-cao/luot-4c-duong-ban/phan_bien.md) ----------
def test_v1_bong_huyen_theo_vai_toi_pham():
    """V1: 「蓬、玄临…」 = dụng thần tội phạm theo loại án (vai 罪犯). TKCM-086: 天蓬 ở cung 3 lâm 庚 → XA-01 áp khi 罪犯 = 蓬; với 罪犯 = 玄
    (玄武 ở cung 8, không 庚) thì không áp. Ca cố ý sai (xét cả hai cung): áp ở cả hai lựa chọn."""
    nc = nc_vd("TKCM-086")
    assert tt(D.luan_doan_muc(nc, "DB-XA", {"罪犯": ("sao:蓬",)}), "L5D-XA-01") == "ap"
    assert tt(D.luan_doan_muc(nc, "DB-XA"), "L5D-XA-01") == "khong_ap"


@pytest.mark.parametrize("ban, nam, nu", [("TKCM-077", "ap", "khong_ap"), ("TKCM-074", "khong_ap", "ap")])
def test_v5_sao_am_duong_cua_huyen_vu(ban, nam, nu):
    """SW-12 / 13: 玄武 乘阳星 (蓬冲辅禽任) là nam, 阴星 là nữ. Ca cố ý sai (đảo 阳 / 阴): hai bàn đổi chỗ."""
    ld = D.luan_doan_muc(nc_vd(ban), "DB-SW")
    assert (tt(ld, "L5D-SW-12"), tt(ld, "L5D-SW-13")) == (nam, nu)


def test_v5_nghi_qh_hai_chieu():
    """「天盘六仪克地盘六仪」 / 「地盘六仪生天盘六仪」 so đúng chiều trên mọi cặp của ô (theo _cap). Ca cố ý sai: đọc 天克地 thành 地生天 (hoặc
    ngược lại) thì kết quả lệch với phép so độc lập ở đây."""
    v = D.vai_cua(D.MUC["DB-XA"])
    thay = Counter()
    for c in CUC_1080[::5]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        o = nc.ban[nc.vi_tri("mon:杜")[0].cung]
        cap = [(t, d) for t, d in M._cap(o) if t in set(M.NGHI) and d in set(M.NGHI)]
        for qh, r in (("天克地", "克"), ("地生天", "被生")):
            mong = any(D.quan_he_hanh(M.HANH_CAN[t], M.HANH_CAN[d]) == r for t, d in cap)
            assert D.danh_gia(nc, ("nghi_qh", "杜门", qh, ""), v).dung is mong, (c, qh, cap)
            thay[qh, mong] += 1
    assert all(thay[k] for k in (("天克地", True), ("天克地", False), ("地生天", True), ("地生天", False))), thay


@pytest.mark.parametrize("ngay, dong", [("辛未", "ngày 辛未 阴: theo ngày xem 庚上之干"), ("甲子", "ngày 甲子 阳: theo ngày xem 庚下之干")])
def test_v5_canh_td_theo_ngay(ngay, dong):
    """「阴日看庚上之干，阳日看庚下之干」. Ca cố ý sai: đảo âm / dương ngày."""
    nc = NguCanhDB(lap_ban("阳", 1, "甲子"), "乙亥", "壬午", ngay)
    assert dong in next(x for x in D.luan_doan_muc(nc, "DB-XA").xem if x.ma == "L5D-XA-32").noi_dung


def test_v2_sw21_am_duong_can_gio():
    """V2: 「阴干寻庚上，阳干寻庚下」 = âm / dương của 时干 (TKCM-074 「今时干癸为阴干」 → 庚上 = 壬)."""
    noi = next(x for x in D.luan_doan_muc(nc_vd("TKCM-074"), "DB-SW").xem if x.ma == "L5D-SW-21").noi_dung
    assert "钱物 癸 阴干: theo can xem 庚上之干" in noi


def test_v3_canh_dem_thieu_tru_khong_du_thi_khong_ap():
    """V3: thiếu trụ năm, các cách đã biết đều không có và chỉ một cách chưa biết → không thể đủ hai 庚格 → XA-21 không áp (không phải
    「không xét」). Ca cố ý sai: cứ thiếu trụ là không xét."""
    v, gap = D.vai_cua(D.MUC["DB-XA"]), 0
    for c in CUC_1080[:108]:
        nc = NguCanhDB(lap_ban(*c), None, "壬午", "癸酉")
        ds = [D.danh_gia(nc, ("canh_cach", ma, t), v).dung for ma, t in M.CANH]
        if ds.count(True) == 0 and ds.count(None) == 1:
            assert D.danh_gia(nc, ("canh_dem", 2, ""), v).dung is False
            gap += 1
        if ds.count(True) == 1 and ds.count(None) == 1:
            assert D.danh_gia(nc, ("canh_dem", 2, ""), v).dung is None
    assert gap


def test_xa12_dao_hoa_chua_ho_tro():
    """XA-12 「…或桃花者」: vế 桃花 chưa hỗ trợ. Lâm 乙庚丁壬 thì áp (TKCM-086); không lâm thì không xét được (không phải không áp)."""
    assert tt(D.luan_doan_muc(nc_vd("TKCM-086"), "DB-XA", {"罪犯": ("sao:蓬",)}), "L5D-XA-12") == "ap"
    trang = {tt(D.luan_doan_muc(NguCanhDB(lap_ban(*c), *TRU), "DB-XA"), "L5D-XA-12") for c in CUC_1080[:60]}
    assert trang == {"ap", "khong_xet"}


def test_gs16_gs17_khai_cap_nguoc():
    ld = D.luan_doan_muc(nc_vd("TKCM-090"), "DB-GS")
    assert tt(ld, "L5D-GS-16") == tt(ld, "L5D-GS-17") == "ap"
    assert ("L5D-GS-16", "L5D-GS-17") in [(a, b) for a, b, _ in ld.cap_nguoc]

# -*- coding: utf-8 -*-
"""Lượt 4b Dương Bàn — mục dụng thần theo việc 经营求财, 出行出国, 行人归期 (kmdg.l5_duong_ban_muc_4b, gắn vào khung l5_duong_ban_dung_than).

Tiêu chí: bao-cao/luot-4b-duong-ban/TIEU_CHI.md (B1–B12). Cách đọc đã chọn: bao-cao/kiem-toan-ai/2026-12-06-4b-cau-tai/
QUYET_DINH.md (R1–R6). Mỗi điểm quyết định có ca cố ý sai (cách đọc bị loại) và ca đó phải trượt.
"""
import json
from collections import Counter

import pytest
from conftest import DU_LIEU, QUY_TAC, doc_csv

from cong_cu.quet_1080 import tru_cua
from kmdg import l5_duong_ban_dung_than as D
from kmdg import l5_duong_ban_muc_4b as M
from kmdg import xuat_json as X
from kmdg.bien_the import ThamSo
from kmdg.co_so import LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.l5_duong_ban_yeu_to import NguCanhDB
from kmdg.loi import ChuaHoTro, ToHopCam

CUC_1080 = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
VD = {r["ma"]: r for r in doc_csv("TKCM_ban_vi_du.csv", DU_LIEU)}
BANG_L5D = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", QUY_TAC) if r["ma"].startswith("L5D-")}
MUC_4B = [D.MUC[m] for m in M.MA_MUC_4B]


def nc_vd(ma: str, **kw) -> NguCanhDB:
    r = VD[ma]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"], **kw)


def cau(ld, ma: str):
    return next(c for c in ld.cau if c.ma == ma)


def tt(ld, ma: str) -> str:
    return cau(ld, ma).trang_thai


# ---------- B1: mã, nguồn, khóa, bảng ----------
def test_muc_4b_da_gan_vao_khung():
    ma_db = [m.ma for m in D.MUC_DB]   # 4b đăng ký liền nhau, trước 4c (4c dùng điều kiện của 4b)
    i = ma_db.index(M.MA_MUC_4B[0])
    assert ma_db[i:i + len(M.MA_MUC_4B)] == list(M.MA_MUC_4B)
    so_cau = sum(len(m.cau) for m in MUC_4B)
    assert so_cau == 96 + 25 and sum(len(m.xem) for m in MUC_4B) == 10 + 5   # 求财 + 出行
    for m in MUC_4B:
        for c in m.cau:
            r = BANG_L5D[c.ma]
            assert r["sach"] == "TKCM" and r["khoa_tra"] == c.khoa and "06/12/2026" in r["nhap_goc"], c.ma
            assert D.NGUON[c.ma] == f"TKCM {r['vi_tri']} [in {r['trang_in']}]"


def test_nhap_mo_dun_4b_truoc_khung_khong_vo():
    """Mô-đun 4b không nhập khung ở đầu tệp (tránh nhập vòng): nhập nó trước vẫn được, D gán khi khung đăng ký."""
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-c", "import kmdg.l5_duong_ban_muc_4b as m; import kmdg.l5_duong_ban_dung_than as d; "
                        "assert m.D is d and 'DB-QT' in d.MUC"], capture_output=True, text=True, cwd=str(QUY_TAC.parent / "ma-nguon"))
    assert r.returncode == 0, r.stderr


# ---------- quy ước chung của chương ----------
def test_cung_mot_cung_so_hanh_khong_so_cung():
    """HH-08…11 (地盘日干 với can thiên bàn trên nó) cùng một cung: so hành hai can. Ca cố ý sai: so cung với cung thì luôn
    比和 → HH-10 luôn áp; ở đây HH-10 phải có lúc không áp (TKCM-037: địa 壬 Thủy, thiên 丁 Hỏa → 克)."""
    ld = D.luan_doan_muc(nc_vd("TKCM-037"), "DB-HH")
    assert tt(ld, "L5D-HH-10") == "khong_ap" and tt(ld, "L5D-HH-11") == "ap"
    assert "dia_can:壬" in cau(ld, "L5D-HH-11").dieu_kien[0].bang_chung


def test_xung_khac_cap_2_8():
    """「冲克」: cặp cung 2–8 chỉ tính đối xung khi bàn phản ngâm (TKCM tr.pdf 253). Ca cố ý sai: tính đối xung mọi lúc."""
    thay = {True: 0, False: 0}
    for c in CUC_1080:
        nc = NguCanhDB(lap_ban(*c), "乙亥", "壬午", "癸酉")
        o = {p: nc.ban[p] for p in (2, 8)}
        if not {"开"} & {o[2].mon, o[8].mon}:
            continue
        cung_ngay = {v.cung for v in nc.vi_tri("日干")}
        mon_cung = next(p for p in (2, 8) if o[p].mon == "开")
        if cung_ngay != {10 - mon_cung}:
            continue
        pn = bool(nc.trang_thai.phan_ngam & {"sao", "mon"})
        d = D.danh_gia(nc, ("xung_khac", "店", "本人"), D.vai_cua(D.MUC["DB-KD"]))
        assert d.dung is pn, (c, d.bang_chung)
        thay[pn] += 1
    assert thay[True] and thay[False]


# ---------- 「所往之方」 ----------
def test_phuong_chua_chon_thi_khong_xet():
    nc = nc_vd("TKCM-037")
    ld = D.luan_doan_muc(nc, "DB-DK")
    assert all(tt(ld, f"L5D-DK-0{i}") == "khong_xet" for i in range(4, 9))
    assert any("chưa chọn phương" in s for s in ld.canh_bao)
    ld = D.luan_doan_muc(nc, "DB-CX")
    assert {tt(ld, f"L5D-CX-0{i}") for i in (1, 2, 4, 5, 6, 7)} == {"khong_xet"}
    assert tt(ld, "L5D-CX-03") == "khong_ap"   # CX-03 cũng cần 方; ở bàn này 日干 thiếu 吉门吉格 nên đã đủ để 不áp (phản biện V6)
    ld = D.luan_doan_muc(nc, "DB-CX", {"方": ("cung:9",)})
    assert tt(ld, "L5D-CX-07") == "khong_xet"   # thiếu năm sinh: 年命 không có can
    ld = D.luan_doan_muc(nc_vd("TKCM-037", nam_menh="丙寅"), "DB-CX", {"方": ("cung:9",)})
    assert all(tt(ld, f"L5D-CX-0{i}") in ("ap", "khong_ap") for i in range(1, 8))
    ld = D.luan_doan_muc(nc, "DB-DK", {"方": ("cung:1",)})
    assert all(tt(ld, f"L5D-DK-0{i}") in ("ap", "khong_ap") for i in range(4, 9))
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-DK", {"方": ("cung:5",)})


def test_phuong_sao_so_hanh_hai_sao():
    """DK-04…06: sao thiên bàn với sao gốc địa bàn ở cung phương; đúng một trong 地生天 / 比和 / 克 hoặc 天生地 (không câu)."""
    nc = nc_vd("TKCM-037")
    for p in (1, 8, 3, 4, 9, 2, 7, 6):
        ld = D.luan_doan_muc(nc, "DB-DK", {"方": (f"cung:{p}",)})
        so = [tt(ld, m) == "ap" for m in ("L5D-DK-04", "L5D-DK-05", "L5D-DK-06")]
        assert sum(so) <= 2   # cung có 芮 + 禽 có thể cho hai quan hệ


# ---------- B5: C6 ----------
def test_c6_muc_4b_tu_choi_phi_ban():
    for m in M.MA_MUC_4B:
        with pytest.raises(ToHopCam) as e:
            D.luan_doan_muc(lap_phi_ban("阳", 1, "乙丑"), m)
        assert e.value.ma == "C6"


# ---------- B6: JSON ----------
@pytest.mark.slow
def test_json_muc_4b():
    dm = X.muc_chuyen_ban_json()
    assert set(M.MA_MUC_4B) <= {m["ma"] for m in dm}
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", "DB-DK", vai_chon={"方": ["cung:3"]})
    assert json.loads(json.dumps(r, ensure_ascii=False)) == r and r["muc"]["vai"]["方"] == ["cung:3"]
    for c in r["muc"]["cau"]:
        assert c["trang_thai"] in ("ap", "khong_ap", "khong_xet") and c["nguon"]["sach"] == "TKCM", c["ma"]
    for m in M.MA_MUC_4B:
        r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", m)
        assert json.loads(json.dumps(r, ensure_ascii=False)) == r


def test_khong_doc_tep_khong_goi_mang():
    import re
    from conftest import GOC
    mau = r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]|socket|urllib|requests|http"
    s = (GOC / "ma-nguon" / "kmdg" / "l5_duong_ban_muc_4b.py").read_text(encoding="utf-8")
    assert not re.search(mau, s, re.M)


def test_thieu_tru_thang_thi_khong_xet():
    nc = NguCanhDB(lap_ban("阳", 1, "己巳"))
    ld = D.luan_doan_muc(nc, "DB-QT")
    assert tt(ld, "L5D-QT-02") == "khong_xet" and tt(ld, "L5D-QT-03") == "khong_xet"   # chỉ một điều kiện theo tháng


# ---------- B3: quét 1.080 bàn × 3 bộ trụ ----------
PHUONG_8 = (1, 8, 3, 4, 9, 2, 7, 6)


@pytest.mark.slow
def test_quet_1080_cau_chet_va_luon_ap():
    dem, n = Counter(), 0
    for i, c in enumerate(CUC_1080):
        b = lap_ban(*c)
        for k in range(3):
            nam, thang, ngay, sinh = tru_cua(i, k)
            nc = NguCanhDB(b, nam, thang, ngay, nam_menh=sinh)
            n += 1
            for m in MUC_4B:
                vai = {"方": (f"cung:{PHUONG_8[(i + k) % 8]}",)} if m.ma in ("DB-DK", "DB-CX") else None   # câu theo phương cần vai 方
                for kq in D.luan_doan_muc(nc, m.ma, vai).cau:
                    dem[kq.ma] += kq.trang_thai == "ap"
    ma_cau = [c.ma for m in MUC_4B for c in m.cau]
    assert not {ma for ma in ma_cau if dem[ma] == 0}, "câu chết"
    assert not {ma for ma in ma_cau if dem[ma] == n}, "câu luôn áp"


# ---------- 出行 ----------
@pytest.mark.parametrize("cuc, ma, ly_do", [(("阳", 1, "丙戌"), "L5D-CX-19", "庚入墓"), (("阳", 1, "己巳"), "L5D-CX-18", "空亡")])
def test_canh_cach_ngoai_le(cuc, ma, ly_do):
    """「何谓不格」 (TKCM tr.pdf 292): 庚格 gặp 庚入墓 hoặc 空亡 thì không thành cách. Ca cố ý sai: bỏ ngoại lệ → câu áp."""
    ld = D.luan_doan_muc(NguCanhDB(lap_ban(*cuc), "乙亥", "壬午", "癸酉"), "DB-XR")
    assert tt(ld, ma) == "khong_ap" and ly_do in cau(ld, ma).dieu_kien[0].bang_chung


def test_canh_cach_at_canh_hop_chi_gan_co():
    """「乙庚合」 (lượt 5, kiểm toán AI 2026-12-06-luot5-at-canh-hop lần 2 (d)): 阳1 庚午, năm 乙亥 — 年格 庚加乙 vẫn thành, bằng chứng có cờ.
    Ca cố ý sai: loại cách khi 乙庚合 (như trước lượt 5) → câu không áp."""
    ld = D.luan_doan_muc(NguCanhDB(lap_ban("阳", 1, "庚午"), "乙亥", "壬午", "癸酉"), "DB-XR")
    assert tt(ld, "L5D-CX-16") == "ap" and "cờ 乙庚合 (庚加乙)" in cau(ld, "L5D-CX-16").dieu_kien[0].bang_chung


@pytest.mark.slow
def test_canh_cach_co_luc_ap():
    dem = Counter()
    for c in CUC_1080:
        ld = D.luan_doan_muc(NguCanhDB(lap_ban(*c), "乙亥", "壬午", "癸酉"), "DB-XR")
        dem.update(m for m in ("L5D-CX-16", "L5D-CX-17", "L5D-CX-18", "L5D-CX-19", "L5D-CX-20") if tt(ld, m) == "ap")
    assert all(dem[m] for m in ("L5D-CX-16", "L5D-CX-17", "L5D-CX-18", "L5D-CX-19", "L5D-CX-20")), dem
    # lượt 5: năm 乙亥 — 年格 là 庚加乙, trước đây luôn bị loại vì 乙庚合; nay chỉ gắn cờ nên có lúc áp


def test_khong_vong_theo_gio():
    """CX-06 「时干空亡之地」: chỉ tính không vong theo trụ giờ. Ca cố ý sai: tính cả theo trụ ngày (阳1 甲戌, cung 6 空 chỉ theo ngày)."""
    nc = NguCanhDB(lap_ban("阳", 1, "甲戌"), "乙亥", "壬午", "癸酉")
    assert [t.ghi_chu for t in nc.trang_thai[6] if t.doi_tuong == "cung" and t.ten == "空"] == ["theo trụ ngày"]
    d = D.danh_gia(nc, ("khong_tru", "方", "giờ"), dict(D.vai_cua(D.MUC["DB-CX"]), 方=("cung:6",)))
    assert d.dung is False
    assert D.danh_gia(nc, ("khong_tru", "方", "ngày"), dict(D.vai_cua(D.MUC["DB-CX"]), 方=("cung:6",))).dung is True


# ---------- B4: ví dụ sách (bao-cao/luot-4b-duong-ban/vi_du_tac_gia_nhap.md, vi_du_tac_gia_xuat_hanh.md) ----------
VI_DU = [   # (bàn, mục, câu, vai chọn, câu tác giả)
    ("TKCM-045", "DB-JY", "L5D-JY-02", None, "时干生日干 (tr.pdf 276)"),
    ("TKCM-046", "DB-MM", "L5D-MM-06", None, "时干克日干，货易卖出 (tr.pdf 278)"),
    ("TKCM-048", "DB-DK", "L5D-DK-02", None, "值符宫克值使宫 (tr.pdf 282)"),
    ("TKCM-049", "DB-JY", "L5D-JY-04", None, "时干宫克日干宫 (tr.pdf 283)"),
    ("TKCM-049", "DB-JY", "L5D-JY-09", None, "时干空亡 → 交易不成 (tr.pdf 283)"),
    ("TKCM-053", "DB-TD", "L5D-TD-01", None, "伤门克天乙 (tr.pdf 288)"),
    ("TKCM-053", "DB-TD", "L5D-TD-05", None, "伤门生值符，克天乙，能讨回 (tr.pdf 288)"),
    ("TKCM-054", "DB-TD", "L5D-TD-02", None, "受欠债人所落乾宫之克 (tr.pdf 290)"),
    *[(b, "DB-KD", "L5D-KD-03", None, "开门 空亡 / 入墓") for b in ("TKCM-035", "TKCM-039", "TKCM-044", "TKCM-046")],
    # 出行 (tr.pdf 293–305): phương = hướng địa lý thật tác giả chọn; người khác đi thì 本人 = 月干
    ("TKCM-056", "DB-CX", "L5D-CX-06", {"方": ("cung:9",)}, "往南方 (9) 为时干空亡之地 → 凶 (tr.pdf 294)"),
    ("TKCM-057", "DB-CX", "L5D-CX-06", {"方": ("cung:2",), "本人": ("月干",)}, "đường về cung 2 空亡 → 不利 (tr.pdf 296)"),
]
LECH_VD = {   # (bàn, câu): lý do máy áp mà người giải không dùng / kết luận ngược
    ("TKCM-047", "L5D-FK-01"): "học viên 王瑞民 tự đặt quy tắc 「脱货」 (甲子戊 + 值符 là mình), kết luận xấu; máy theo (9)放贷 值符克天乙",
    ("TKCM-039", "L5D-HH-08"): "tác giả bỏ cách 2 của (7)合伙 (天盘己 sinh 地盘庚), xét 刑格返名 + 杜门 → xấu",
    ("TKCM-036", "L5D-HH-11"): "tác giả bỏ cách 2 của (7)合伙, xét cách cục và sao",
    ("TKCM-037", "L5D-TZ-01"): "không lệch: tác giả 「生门…生甲子戊…」 → tốt mà không nhắc 奇 / 格 / 星; máy theo R2 giữ ba điều kiện chất "
                               "nên TZ-01 KHÔNG áp (ghi ở đây để thấy)",
    ("TKCM-058", "L5D-CX-06"): "phương 6 (乾) là mộ của 日干 乙 nhưng tác giả cân 日干旺相克方 + 方 có 开门, 太阴 → 安全 (đúng thực tế)",
}
VAI_LECH = {("TKCM-058", "L5D-CX-06"): {"方": ("cung:6",)}}


@pytest.mark.parametrize("ban, muc, ma, vai, cau_sach", VI_DU)
def test_vi_du_sach(ban, muc, ma, vai, cau_sach):
    assert tt(D.luan_doan_muc(nc_vd(ban), muc, vai), ma) == "ap", (ban, cau_sach)


@pytest.mark.parametrize("ban, ma", sorted(LECH_VD))
def test_lech_vi_du_co_ten(ban, ma):
    """Câu máy áp nhưng người giải không dùng: giữ danh sách có lý do; câu thôi áp thì xoá khỏi danh sách."""
    muc = next(m.ma for m in MUC_4B if any(c.ma == ma for c in m.cau))
    ket = tt(D.luan_doan_muc(nc_vd(ban), muc, VAI_LECH.get((ban, ma))), ma)
    assert ket == ("khong_ap" if ma == "L5D-TZ-01" else "ap"), LECH_VD[(ban, ma)]


# ---------- Các điểm quyết định (bao-cao/kiem-toan-ai/2026-12-06-4b-cau-tai/QUYET_DINH.md) ----------
def test_r4_thien_at_vuong_suy_theo_thang():
    """R4: 天乙 (một sao) vượng suy theo tháng (sơ đồ chín sao). Ca cố ý sai: theo cung (V33 a) — 阳1 乙丑 tháng 午: 天英 ở cung 1
    theo tháng 相, theo cung 囚."""
    nc = NguCanhDB(lap_ban("阳", 1, "乙丑"), "乙亥", "壬午", "癸酉")
    d = D.danh_gia(nc, ("sao_vs", "欠债", frozenset("旺相"), "天乙旺相"), D.vai_cua(D.MUC["DB-TD"]))
    assert d.dung is True and "相 theo tháng" in d.bang_chung and "theo cung: 囚" in d.bang_chung
    assert D.danh_gia(NguCanhDB(lap_ban("阳", 1, "乙丑")), ("sao_vs", "欠债", frozenset("旺相"), ""),
                      D.vai_cua(D.MUC["DB-TD"])).dung is None   # thiếu trụ tháng


TRU = ("乙亥", "壬午", "癸酉")


def nc_cuc(cuc, thang="壬午", **kw) -> NguCanhDB:
    return NguCanhDB(lap_ban(*cuc), "乙亥", thang, "癸酉", **kw)


def test_r1_mon_dac_thoi_dac_dia():
    """R1: 生门 旺 = 得时 + 得地, 相 = một trong hai, 休囚 = không có (TKCM tr.pdf 169). TKCM-036: 生门 ở cung 8 tháng 卯 — tác giả
    「旺相」; theo tháng 死 nhưng đắc địa → 相. Ca cố ý sai: chỉ theo tháng (cách b) → 休囚 (QT-03 áp)."""
    ld = D.luan_doan_muc(nc_vd("TKCM-036"), "DB-QT")
    assert tt(ld, "L5D-QT-02") == "ap" and tt(ld, "L5D-QT-03") == "khong_ap"
    assert "không 得时" in cau(ld, "L5D-QT-02").dieu_kien[0].bang_chung and "(得地)" in cau(ld, "L5D-QT-02").dieu_kien[0].bang_chung
    d_sai = D.danh_gia(nc_vd("TKCM-036"), ("tt", "利息", frozenset("休囚死"), ("L3D-VS-01",), ""), D.vai_cua(D.MUC["DB-QT"]))
    assert d_sai.dung is True   # cách b cho 休囚: khác kết quả máy


def test_r2_qt06_ca_hai_tz02_chi_ti_hoa():
    """R2: QT-06 cần cả 甲子戊 và 生门 có sao tốt (ca sai: một bên đủ → áp); TZ-02 chỉ cần 比和 (ca sai: đòi 得奇 → không áp)."""
    ld = D.luan_doan_muc(nc_cuc(("阳", 2, "丙寅")), "DB-QT")
    assert tt(ld, "L5D-QT-06") == "khong_ap"
    assert [d.dung for d in cau(ld, "L5D-QT-06").dieu_kien] == [True, False]
    ld = D.luan_doan_muc(nc_cuc(("阳", 1, "辛未")), "DB-TZ")
    assert tt(ld, "L5D-TZ-02") == "ap"
    assert D.danh_gia(nc_cuc(("阳", 1, "辛未")), ("dac_ky", "利息"), D.vai_cua(D.MUC["DB-TZ"])).dung is False


@pytest.mark.parametrize("thang, dung", [("丙戌", True), ("丁亥", True), ("壬辰", False), ("丁巳", False), ("戊寅", False)])
def test_r3_moi_tuyet_sinh_mon_theo_thang(thang, dung):
    """R3: 「生门落墓绝之地（指月令…）」 = tháng 戌 (墓) / 亥 (绝) của 戊土 (TKCM tr.pdf 128). Ca cố ý sai: Thổ theo Thủy (辰 / 巳), hoặc
    死 theo tháng (寅)."""
    ld = D.luan_doan_muc(nc_cuc(("阳", 1, "甲子"), thang=thang), "DB-TZ")
    assert cau(ld, "L5D-TZ-05").dieu_kien[0].dung is dung


def test_r5_td10_can_dinh_hoac_canh():
    """R5 (a): 值符克天乙 + 天乙 ở cung 4 + (乘丁 hoặc 景门). Ca cố ý sai (c): bỏ 丁 / 景 — 阳1 癸卯 có 克 + cung 4 mà không 丁 / 景."""
    ld = D.luan_doan_muc(nc_cuc(("阳", 1, "癸卯")), "DB-TD")
    assert tt(ld, "L5D-TD-10") == "khong_ap"


def test_r6_can_dung_o_cung_phuong():
    """R6 (b): 日干 / 年命 đứng ngay cung phương và bị 刑 / 墓 / 空 (theo giờ). Ca cố ý sai: (a) cung phương là cung mộ của 日干 dù
    日干 không ở đó (阳1 甲子, phương 2); 空 theo ngày (阳1 甲戌, 日干 ở phương 6)."""
    v = {"方": ("cung:2",)}
    assert tt(D.luan_doan_muc(nc_cuc(("阳", 1, "甲子"), nam_menh="丙寅"), "DB-CX", v), "L5D-CX-07") == "khong_ap"
    assert tt(D.luan_doan_muc(nc_cuc(("阳", 1, "甲戌"), nam_menh="丙寅"), "DB-CX", {"方": ("cung:6",)}), "L5D-CX-07") == "khong_ap"
    assert tt(D.luan_doan_muc(nc_cuc(("阳", 1, "戊午"), nam_menh="丙寅"), "DB-CX", {"方": ("cung:1",)}), "L5D-CX-07") == "ap"


# ---------- Bảng quy tắc khớp mã (phản biện 4b N2: sửa mã mà quên sinh lại bảng) ----------
def _lech_bang(dong_db: list, bang: dict) -> list:
    return [(r["ma"], k) for r in dong_db for k, v in r.items() if str(bang.get(r["ma"], {}).get(k)) != str(v)]


def test_bang_l5d_khop_ma_sinh_lai():
    """Mọi dòng L5D của quy_tac_L5.csv phải đúng bằng dòng sinh từ mã (cong_cu/lap_bang_quy_tac_l5_duong_ban.DONG_DB): sửa câu
    trong mã thì phải chạy lại lap_bang_quy_tac_l5.py. Ca cố ý sai: một ô 'noi_dung' bị sửa tay thì phép so phải bắt."""
    import sys
    sys.path.insert(0, str(QUY_TAC.parent / "ma-nguon" / "cong_cu"))
    from lap_bang_quy_tac_l5_duong_ban import DONG_DB
    assert len(DONG_DB) == len(BANG_L5D)
    assert _lech_bang(DONG_DB, BANG_L5D) == [], "bảng L5D lệch mã: chạy cong_cu/lap_bang_quy_tac_l5.py"
    sai = {**BANG_L5D, "L5D-CX-07": {**BANG_L5D["L5D-CX-07"], "noi_dung": "sửa tay"}}
    assert _lech_bang(DONG_DB, sai) == [("L5D-CX-07", "noi_dung")]



# ---------- Sửa theo phản biện độc lập (bao-cao/luot-4b-duong-ban/phan_bien.md) ----------
def test_n1_canh_cach_thieu_tru_khong_xet():
    """N1: thiếu trụ tháng thì không biết có 月格 → CX-17 và 「不逢格，则不归」 (CX-20) không xét. Ca cố ý sai: coi thiếu trụ là
    không có cách → CX-20 áp."""
    ld = D.luan_doan_muc(NguCanhDB(lap_ban("阳", 1, "己巳"), "乙亥", None, "癸酉"), "DB-XR")
    assert tt(ld, "L5D-CX-17") == "khong_xet" and tt(ld, "L5D-CX-20") == "khong_xet"
    assert tt(ld, "L5D-CX-16") == "khong_ap"   # có trụ năm: xét được


def test_n4_can_tren_dia_nhat_cung_tang():
    """N4: 「上乘天盘之干」 chỉ lấy can thiên cùng tầng với 地盘日干 (không ghép can gửi theo 天禽). 阳1 乙丑 ngày 丙子: trước khi sửa
    HH-09 và HH-11 cùng áp."""
    nc = NguCanhDB(lap_ban("阳", 1, "乙丑"), "乙亥", "壬午", "丙子")
    ld = D.luan_doan_muc(nc, "DB-HH")
    assert [tt(ld, f"L5D-HH-{i:02d}") for i in range(8, 12)] == ["khong_ap", "ap", "khong_ap", "khong_ap"]


def test_v2_at_canh_hop_chi_gan_co():
    """V2, sửa ở lượt 5 (kiểm toán AI 2026-12-06-luot5-at-canh-hop lần 2 (d)): 「乙庚合」 không loại cách, chỉ gắn cờ.
    阳3 乙丑 ngày 丙子, cung 1: thiên 乙 + 庚 (gửi), địa 丙 → 日格 (庚加丙) thành, bằng chứng có cờ 乙庚合. Ca cố ý sai: loại cách."""
    ld = D.luan_doan_muc(NguCanhDB(lap_ban("阳", 3, "乙丑"), "乙亥", "壬午", "丙子"), "DB-XR")
    assert tt(ld, "L5D-CX-18") == "ap" and "乙庚合" in cau(ld, "L5D-CX-18").dieu_kien[0].bang_chung


@pytest.mark.parametrize("gio, hh08, hh09", [("乙丑", "ap", "khong_ap"), ("辛未", "khong_ap", "ap")])
def test_n5_chieu_sinh_hh(gio, hh08, hh09):
    """N5: HH-08 「干生地盘日干」 (天 sinh 地) và HH-09 「地盘日干生天盘干」 (地 sinh 天). 阳1 乙丑: 辛 (Kim) trên 癸 (Thủy) ở cung 6;
    阳1 辛未: 乙 (Mộc) trên 癸. Ca cố ý sai: đảo chiều thì hai dòng đổi chỗ."""
    ld = D.luan_doan_muc(NguCanhDB(lap_ban("阳", 1, gio), *TRU), "DB-HH")
    assert (tt(ld, "L5D-HH-08"), tt(ld, "L5D-HH-09")) == (hh08, hh09)


@pytest.mark.parametrize("gio, p, kq", [("丁卯", 1, ["ap", "khong_ap", "khong_ap"]),      # 蓬 (Thủy) gốc sinh 冲 (Mộc): 地生天
                                         ("丙寅", 1, ["khong_ap", "khong_ap", "khong_ap"]),  # 心 (Kim) sinh 蓬: 天生地, không câu
                                         ("甲子", 1, ["khong_ap", "ap", "khong_ap"]),        # 比和
                                         ("乙丑", 1, ["khong_ap", "khong_ap", "ap"])])       # 蓬 khắc 英
def test_n5_phuong_sao_chieu(gio, p, kq):
    """N5: DK-04 地生天 / DK-05 比和 / DK-06 克 giữa sao gốc và sao thiên bàn ở cung phương. Ca cố ý sai: 天生地 tính là DK-04."""
    ld = D.luan_doan_muc(NguCanhDB(lap_ban("阳", 1, gio), *TRU), "DB-DK", {"方": (f"cung:{p}",)})
    assert [tt(ld, f"L5D-DK-0{i}") for i in (4, 5, 6)] == kq


def test_v5_mon_dac_dia_thieu_thang():
    """V5: thiếu trụ tháng, 得地 đã đủ quyết một số bậc: 得地 → không thể 休囚 (False); 相 vẫn không xét."""
    nc = NguCanhDB(lap_ban("阳", 7, "癸未"))   # 生门 ở cung 8 (Thổ, 比和) như TKCM-036
    v = D.vai_cua(D.MUC["DB-QT"])
    if not D.danh_gia(nc, ("mon_dd", "利息", "旺相", ""), v).dung:
        pytest.skip("bàn không có 生门 đắc địa")
    assert D.danh_gia(nc, ("mon_dd", "利息", "休囚", ""), v).dung is False
    assert D.danh_gia(nc, ("mon_dd", "利息", "相", ""), v).dung is None

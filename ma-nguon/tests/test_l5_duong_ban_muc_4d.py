# -*- coding: utf-8 -*-
"""Lượt 4d Dương Bàn — mục dụng thần theo việc 体育竞赛 (+ 竞争评比), 军事, 天时气象 (+ 河水), 地理环境 (+ 阴宅)
(kmdg.l5_duong_ban_muc_4d, gắn vào khung l5_duong_ban_dung_than sau lượt 4c).

Tiêu chí: bao-cao/luot-4d-duong-ban/TIEU_CHI.md (C1–C13). Cách đọc đã chọn: bao-cao/kiem-toan-ai/2026-12-06-4d-the-thao-quan-su/
QUYET_DINH.md (D1–D19, E1, E2). Mỗi điểm quyết định có ca cố ý sai (cách đọc bị loại) và ca đó phải trượt.
"""
import json
from collections import Counter

import pytest
from conftest import DU_LIEU, QUY_TAC, doc_csv

from cong_cu.quet_1080 import tru_cua
from kmdg import l5_duong_ban_dung_than as D
from kmdg import l5_duong_ban_muc_4d as M
from kmdg import xuat_json as X
from kmdg.co_so import HANH_CAN, HANH_CUNG, LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.l5_duong_ban_yeu_to import NguCanhDB
from kmdg.loi import ChuaHoTro, ToHopCam

CUC_1080 = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
VD = {r["ma"]: r for s in ("TKCM", "KNCM") for r in doc_csv(f"{s}_ban_vi_du.csv", DU_LIEU)}
BANG_L5D = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", QUY_TAC) if r["ma"].startswith("L5D-")}
MUC_4D = [D.MUC[m] for m in M.MA_MUC_4D]
TRU = ("乙亥", "壬午", "癸酉")
NGAY = {"时干": {"主队": ("地盘时干",), "客队": ("时干",)}, "日干": {"主队": ("地盘日干",), "客队": ("日干",)}}


def nc_vd(ma: str, **kw) -> NguCanhDB:
    r = VD[ma]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"], **kw)


def cau(ld, ma: str):
    return next(c for c in ld.cau if c.ma == ma)


def tt(ld, ma: str) -> str:
    return cau(ld, ma).trang_thai


def dg(nc, muc, dk, vai=None, them=None):
    v = dict(D.vai_cua(D.MUC[muc], vai), **(them or {}))
    return D.danh_gia(nc, dk, v).dung


# ---------- C1, C5: mã, nguồn, khóa, bảng, sách ----------
def test_muc_4d_da_gan_vao_khung_sau_4c():
    ma_db = [m.ma for m in D.MUC_DB]
    assert ma_db[-len(M.MA_MUC_4D):] == list(M.MA_MUC_4D)
    assert ma_db.index("DB-GS") < ma_db.index("DB-TJ")   # 4d dùng điều kiện của 4b, 4c: phải đăng ký sau
    assert [len(m.cau) for m in MUC_4D] == [29, 11, 3, 2, 1, 8, 3, 2, 10, 5, 4, 7]   # bước 4 (3h): ZB-03 sang mục DB-PQ
    assert [len(m.xem) for m in MUC_4D] == [3, 2, 0, 0, 0, 1, 0, 0, 3, 0, 3, 0]


def test_bang_va_nguon_theo_sach():
    """C5: câu lấy từ KNCM mang sách KNCM ở bảng và NGUON (trang in = tr.pdf − 28); câu TKCM giữ TKCM (−20). Ca cố ý sai: nguồn tính
    theo sách của mục (TKCM) cho câu KNCM thì lệch trang in."""
    so_kncm = 0
    for m in MUC_4D:
        for c in m.cau + m.xem:
            r = BANG_L5D[c.ma]
            sach = c.sach or m.sach
            so_kncm += sach == "KNCM"
            assert r["sach"] == sach and r["khoa_tra"] == c.khoa and "06/12/2026" in r["nhap_goc"], c.ma
            assert int(r["trang_in"]) == c.trang - D.LECH_TRANG[sach]
            assert D.NGUON[c.ma] == f"{sach} {r['vi_tri']} [in {r['trang_in']}]"
        assert BANG_L5D[D.ma_vai(m)]["sach"] == m.sach == "TKCM"
    assert so_kncm == 23   # 20 câu + 1 mục xem 体育, 1 câu + 1 mục xem 天时 (KNCM tr.pdf 430)
    assert D.nguon_cua(201, "KNCM") == "KNCM tr.pdf 201 [in 173]" and D.nguon_cua(201) == "TKCM tr.pdf 201 [in 181]"


def test_muc_cu_van_la_tkcm():
    """C5: thêm trường sach không đổi nguồn mục cũ (4a–4c)."""
    for m in D.MUC_DB:
        if m.ma not in M.MA_MUC_4D:
            assert m.sach == "TKCM" and all(not c.sach for c in m.cau) and all(not x.sach for x in m.xem), m.ma


def test_nhap_mo_dun_4d_truoc_khung_khong_vo():
    import subprocess
    import sys
    r = subprocess.run([sys.executable, "-c", "import kmdg.l5_duong_ban_muc_4d as m; import kmdg.l5_duong_ban_dung_than as d; "
                        "assert m.D is d and 'DB-YZ' in d.MUC"], capture_output=True, text=True, cwd=str(QUY_TAC.parent / "ma-nguon"))
    assert r.returncode == 0, r.stderr


def test_khong_doc_tep_khong_goi_mang():
    import re
    from conftest import GOC
    mau = r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]|socket|urllib|requests|http"
    s = (GOC / "ma-nguon" / "kmdg" / "l5_duong_ban_muc_4d.py").read_text(encoding="utf-8")
    assert not re.search(mau, s, re.M)


# ---------- C6: chặn Phi Bàn; vai ----------
def test_c6_muc_4d_tu_choi_phi_ban():
    for m in M.MA_MUC_4D:
        with pytest.raises(ToHopCam) as e:
            D.luan_doan_muc(lap_phi_ban("阳", 1, "乙丑"), m)
        assert e.value.ma == "C6"


def test_vai_dong_bo_the_thao():
    """主队 / 客队 phải cùng loại bàn (时干 / 日干). Ca cố ý sai: chọn chéo (地盘日干 với 时干) → từ chối."""
    nc = nc_vd("KNCM-016")
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-TJ", {"主队": ("地盘日干",)})
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-TJ", {"主队": ("地盘时干",), "客队": ("日干",)})
    for vai in NGAY.values():
        D.luan_doan_muc(nc, "DB-TJ", vai)


# ---------- C7: JSON ----------
@pytest.mark.slow
def test_json_muc_4d():
    dm = X.muc_chuyen_ban_json()
    assert set(M.MA_MUC_4D) <= {m["ma"] for m in dm}
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", "DB-TJ", vai_chon={"主队": ["地盘日干"], "客队": ["日干"]})
    assert json.loads(json.dumps(r, ensure_ascii=False)) == r and r["muc"]["vai"]["主队"] == ["地盘日干"]
    sach = {c["ma"]: c["nguon"]["sach"] for c in r["muc"]["cau"]}
    assert sach["L5D-TJ-01"] == "KNCM" and sach["L5D-TJ-05"] == "TKCM"
    for m in M.MA_MUC_4D:
        r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", m)
        assert json.loads(json.dumps(r, ensure_ascii=False)) == r
        for c in r["muc"]["cau"]:
            assert c["trang_thai"] in ("ap", "khong_ap", "khong_xet") and c["nguon"]["sach"] in ("TKCM", "KNCM"), c["ma"]


def test_thieu_tru_thang_thi_khong_xet():
    """Thiếu trụ tháng: các vế 旺相 (cung theo tháng), 冬月, 入墓 của môn, vượng suy sao trả 「không xét được」 (None), không trả sai."""
    nc = NguCanhDB(lap_ban("阳", 1, "己巳"))
    assert dg(nc, "DB-TJ", D.VUONG("主队")) is None
    assert dg(nc, "DB-TS", ("thang", M.MUA_DONG, "冬月")) is None
    assert dg(nc, "DB-ZB", ("tt", "官长", frozenset({"入墓"}), ("L3D-NM-04",), "")) is None
    assert dg(nc, "DB-TS", ("sao_vs", "英", frozenset("旺相"), "")) is None
    assert "khong_xet" in {c.trang_thai for c in D.luan_doan_muc(nc, "DB-TJ").cau}


# ---------- C3: quét 1.080 bàn × 3 bộ trụ ----------
CHET = {"L5D-HS-03": "庚格 + 上格 (庚加甲辰壬) + 腾蛇 + 旺相 ở một cung: 2 / 1.080 bàn có 庚加壬 + 腾蛇, bộ trụ quét không trúng (sống khi đổi "
                      "trụ ngày: test_hs03_song_khi_tru_ngay_hop)",
        "L5D-TS-06": "cả 英 và 辅 thiên khắc địa cùng câu mưa: không bàn nào có (QUYET_DINH 4d D16)"}
LUON_AP = {"L5D-TJ-06": "问事局: Chuyển Bàn đặt 值符 lên cung can giờ địa bàn (= 主队)"}


@pytest.mark.slow
def test_quet_1080_cau_chet_va_luon_ap():
    dem, n = Counter(), 0
    for i, c in enumerate(CUC_1080):
        b = lap_ban(*c)
        for k in range(3):
            nam, thang, ngay, sinh = tru_cua(i, k)
            nc = NguCanhDB(b, nam, thang, ngay, nam_menh=sinh)
            n += 1
            for m in MUC_4D:
                for kq in D.luan_doan_muc(nc, m.ma).cau:
                    dem[kq.ma] += kq.trang_thai == "ap"
    ma_cau = [c.ma for m in MUC_4D for c in m.cau]
    assert {ma for ma in ma_cau if dem[ma] == 0} == set(CHET), "câu chết"
    assert {ma for ma in ma_cau if dem[ma] == n} == set(LUON_AP), "câu luôn áp"
    gc = {c.ma: c.ghi_chu for m in MUC_4D for c in m.cau}
    for ma in CHET:   # lý do phải ghi trong mã
        assert "CHẾT" in gc[ma], ma
    for ma in LUON_AP:
        assert "LUÔN ÁP" in gc[ma], ma


def test_tj06_luon_ap_chi_o_van_su_cuc():
    """TJ-06 luôn áp với vai 时干 (问事局: 值符 trên cung can giờ địa bàn); với vai 日干 (事发局) thì không luôn áp."""
    kq = {ten: set() for ten in NGAY}
    for c in CUC_1080[::11]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        for ten, vai in NGAY.items():
            kq[ten].add(tt(D.luan_doan_muc(nc, "DB-TJ", vai), "L5D-TJ-06"))
    assert kq["时干"] == {"ap"} and kq["日干"] == {"ap", "khong_ap"}


# ---------- Điều kiện, vị trí mới của 4d ----------
def _tim(dieu_kien, buoc=1):
    for c in CUC_1080[::buoc]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        if dieu_kien(nc):
            return nc
    raise AssertionError("không tìm thấy bàn")


def test_co_cach_ban():
    """太白入荧 (L4D-HC-06) ở bất kỳ cung → DR-03 áp; ca cố ý sai: bàn chỉ có HC-06 thì DR-04 (HC-05) không áp."""
    def co(nc, ma):
        return any(c.quy_tac == ma for p in range(1, 10) if p != 5 for c in nc.cach_cuc[p])
    nc = _tim(lambda nc: co(nc, "L4D-HC-06") and not co(nc, "L4D-HC-05"))
    ld = D.luan_doan_muc(nc, "DB-DR")
    assert tt(ld, "L5D-DR-03") == "ap" and tt(ld, "L5D-DR-04") == "khong_ap"
    assert "L4D-HC-06" in cau(ld, "L5D-DR-03").dieu_kien[0].bang_chung


def test_cung_yt_cung_khac_va_khac_cung():
    """「六庚落宫克六庚」 = cung Hỏa (9) khắc Kim của 庚 → DR-05; 「六庚克落宫」 = cung Mộc (3, 4). Ca cố ý sai: đổi chiều."""
    for c in CUC_1080[::5]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        p = nc.vi_tri("can:庚")[0].cung
        cung_khac = dg(nc, "DB-DR", ("cung_yt", "敌", "宫克", ""))
        khac_cung = dg(nc, "DB-DR", ("cung_yt", "敌", "克宫", ""))
        if len(nc.vi_tri("can:庚")) == 1:
            assert cung_khac is (HANH_CUNG[p] == "火") and khac_cung is (HANH_CUNG[p] == "木"), (c, p)


def test_thien_dia_theo_cap():
    """thien_dia: cặp can thiên / địa cùng tầng ở cung của vai; 天克地 ≠ 地克天. Ca cố ý sai: đảo chiều thì kết quả khác ở cung
    có cặp khắc một chiều."""
    gap = 0
    for c in CUC_1080[::7]:
        nc = NguCanhDB(lap_ban(*c), *TRU)
        v = nc.vi_tri("mon:死")[0]
        o = nc.ban[v.cung]
        if o.thien_can_ky or o.dia_can_ky:
            continue
        q = D.quan_he_hanh(HANH_CAN[o.thien_can], HANH_CAN[o.dia_can])
        assert dg(nc, "DB-YZ", ("thien_dia", "墓", "天克地", "")) is (q == "克")
        assert dg(nc, "DB-YZ", ("thien_dia", "墓", "地克天", "")) is (q == "被克")
        gap += q in ("克", "被克")
    assert gap


def test_vi_tri_sao_cua_canh():
    """@庚星: sao đi cùng 庚 thiên bàn; 庚 là can gửi theo 天禽 thì sao là 禽. Ca cố ý sai: lấy sao chính của cung (芮)."""
    def ky(nc):
        return any(nc.ban[p].thien_can_ky == "庚" and nc.ban[p].thien_can != "庚" for p in (1, 2, 3, 4, 6, 7, 8, 9))
    nc = _tim(ky)
    vt = M._vt(nc, "@庚星")
    assert [v.doi_tuong for v in vt] == ["sao:禽"]
    nc = _tim(lambda nc: not ky(nc))
    p = nc.vi_tri("can:庚")[0].cung
    assert [v.doi_tuong for v in M._vt(nc, "@庚星")] == [f"sao:{nc.ban[p].thien_sao}"]


def test_ts09_can_thang_dong():
    """「冬月」 = tháng 亥子丑; cùng bàn, tháng 午 thì TS-09 không áp."""
    for c in CUC_1080:
        b = lap_ban(*c)
        nc = NguCanhDB(b, "乙亥", "丁亥", "癸酉")
        if tt(D.luan_doan_muc(nc, "DB-TS"), "L5D-TS-09") == "ap":
            assert tt(D.luan_doan_muc(NguCanhDB(b, "乙亥", "壬午", "癸酉"), "DB-TS"), "L5D-TS-09") == "khong_ap"
            return
    raise AssertionError("không bàn nào có TS-09")


def test_xem_thoi_tiet():
    """Mục xem bảng tượng: 天心 / 天柱 主雪 chỉ hiện trong tháng đông. Ca cố ý sai: tháng 午 có 「冬季主雪」."""
    b = lap_ban("阳", 1, "甲子")
    dong = D.luan_doan_muc(NguCanhDB(b, "乙亥", "丁亥", "癸酉"), "DB-TS").xem[0].noi_dung
    he = D.luan_doan_muc(NguCanhDB(b, "乙亥", "壬午", "癸酉"), "DB-TS").xem[0].noi_dung
    assert any("冬季主雪" in x for x in dong) and not any("冬季主雪" in x for x in he)


# ---------- Quyết định sau kiểm toán (bao-cao/kiem-toan-ai/2026-12-06-4d-the-thao-quan-su/QUYET_DINH.md) ----------
H, V = D.H, D.V
MANG_NQ = (H, [("can_o", s, frozenset("壬癸"), "") for s in "蓬柱"], "")


def ld_(nc, muc, vai=None):
    return D.luan_doan_muc(nc, muc, vai)


def test_d6_ts08_la_phan_bu_cua_ts03():
    """D6 (c): có sao 蓬 / 柱 ở 1, 3, 7 và câu mưa TS-03 không áp → TS-08. Ca cố ý sai (a) 「cả hai sao không mang 壬 / 癸」: bàn có sao kia
    mang 壬 / 癸 ở ngoài 1, 3, 7 thì (a) không áp."""
    nc = _tim(lambda nc: tt(ld_(nc, "DB-TS"), "L5D-TS-08") == "ap" and dg(nc, "DB-TS", MANG_NQ) is True)
    assert tt(ld_(nc, "DB-TS"), "L5D-TS-03") == "khong_ap"
    assert dg(nc, "DB-TS", ("khong_co", MANG_NQ, "")) is False   # cách đọc (a) bị loại
    for c in CUC_1080[::5]:   # không bao giờ cùng áp với TS-03
        ld = ld_(NguCanhDB(lap_ban(*c), *TRU), "DB-TS")
        assert not (tt(ld, "L5D-TS-08") == "ap" and tt(ld, "L5D-TS-03") == "ap"), c


def _tim_tru(dieu_kien):
    for i, c in enumerate(CUC_1080):
        b = lap_ban(*c)
        for k in range(3):
            nam, thang, ngay, _ = tru_cua(i, k)
            nc = NguCanhDB(b, nam, thang, ngay)
            if dieu_kien(nc):
                return nc
    raise AssertionError("không tìm thấy bàn")


def test_d9_d10_thang_nha_o():
    """D9: 「不临三奇吉门」 = thiếu ít nhất một trong 三奇 / 吉门: bàn có 吉门 (hoặc 三奇) mà vẫn DL-02. Ca cố ý sai (a) 「không 三奇 và không
    吉门」 → thiếu. D10: DL-03 không áp khi DL-02 áp; ca cố ý sai: bỏ vế loại DL-02 thì DL-03 cũng đủ."""
    co_mot = (H, [("dac_ky", "住宅"), ("cat_mon", "住宅")], "")
    nc = _tim_tru(lambda nc: tt(ld_(nc, "DB-DL"), "L5D-DL-02") == "ap" and dg(nc, "DB-DL", co_mot) is True)
    assert dg(nc, "DB-DL", co_mot) is True   # cách đọc (a) đòi không cả hai → thiếu
    c3 = cau(ld_(nc, "DB-DL"), "L5D-DL-03")
    assert c3.trang_thai == "khong_ap" and [d.dung for d in c3.dieu_kien][-1] is False
    nc = _tim_tru(lambda nc: tt(ld_(nc, "DB-DL"), "L5D-DL-02") == "ap"
                  and all(d.dung for d in cau(ld_(nc, "DB-DL"), "L5D-DL-03").dieu_kien[:4]))
    assert tt(ld_(nc, "DB-DL"), "L5D-DL-03") == "khong_ap"   # ca cố ý sai: 4 vế đầu (không có vế loại DL-02) đều đủ


def test_d12_qb03_khong_vong_hoac_huu_tu():
    """D12: 「空亡休囚为谣言」 = 空亡 hoặc 休囚. Ca cố ý sai (đòi cả hai): cung 景门 休囚 mà không 空 thì thiếu."""
    nc = _tim(lambda nc: dg(nc, "DB-QB", D.SUY("情报")) is True and dg(nc, "DB-QB", ("khong_gio", "情报", "")) is False)
    assert tt(ld_(nc, "DB-QB"), "L5D-QB-03") == "ap"
    assert dg(nc, "DB-QB", (V, [("khong_gio", "情报", ""), D.SUY("情报")], "")) is False


def test_d17_hs03_canh_gia_nham_song():
    """D17: 「乘甲辰壬」 = 上格 庚加壬 (TKCM tr.pdf 146). Bàn 阴9 giờ 庚子, ngày 丙寅: cung 2 (休门) 日格 + 上格 + 腾蛇 + 相 → HS-03 áp.
    Ca cố ý sai: đọc 「乘甲辰壬」 = 壬 thiên bàn thì thiếu; ngày 丁卯 (không 日格) thì không áp."""
    b = lap_ban("阴", 9, "庚子")
    nc = NguCanhDB(b, "丁巳", "辛巳", "丙寅")
    assert tt(ld_(nc, "DB-HS"), "L5D-HS-03") == "ap" and tt(ld_(nc, "DB-HS"), "L5D-HS-05") == "khong_ap"
    assert dg(nc, "DB-HS", ("can_o", "休门", frozenset("壬"), "")) is False
    assert tt(ld_(NguCanhDB(b, "丁巳", "辛巳", "丁卯"), "DB-HS"), "L5D-HS-03") == "khong_ap"


def test_canh_o_tru_bat_cach():
    """「值庚格」 (河水) trừ 不格 như 4b: cung có mã 庚格 trong L4 mà 不格 (乙庚合 / 庚入墓 / 空亡 tuần giờ) thì canh_o thiếu. Ca cố ý sai:
    chỉ xét mã L4 (cách cũ) thì đủ."""
    ma = {m for m, _ in M.CANH}

    def co_ma(nc, A):
        return any(c.quy_tac in ma for v in D.vi_tri_vai(nc, D.vai_cua(D.MUC["DB-HS"]), A) for c in nc.cach_cuc[v.cung])
    nc = _tim_tru(lambda nc: any(co_ma(nc, A) and dg(nc, "DB-HS", ("canh_o", A, "")) is False for A in ("天蓬", "休门")))
    A = next(A for A in ("天蓬", "休门") if co_ma(nc, A))
    r = D.danh_gia(nc, ("canh_o", A, ""), D.vai_cua(D.MUC["DB-HS"]))
    assert r.dung is False and "不为格" in r.bang_chung


def test_d18_gc03_doi_xung():
    """D18: 「反之」 của GC-02 = 休囚 và không 吉门 (đối xứng, như D2). Ca cố ý sai (phần bù): cung 2 旺相 mà không 吉门 thì GC-02 lẫn
    GC-03 đều không áp, phần bù sẽ cho GC-03 áp."""
    nc = _tim(lambda nc: dg(nc, "DB-GC", D.VUONG("守营")) is True and dg(nc, "DB-GC", ("cat_mon", "守营")) is False)
    ld = ld_(nc, "DB-GC")
    assert tt(ld, "L5D-GC-02") == "khong_ap" and tt(ld, "L5D-GC-03") == "khong_ap"


def test_d20_tj29_cuu_tinh_phan_ngam_loi_khach():
    """D20: KNCM-117 (bàn giờ 乙亥, tr.pdf 434) chỉ 九星反吟: TJ-29 「九星反吟利客」 áp, TJ-18 (cả sao lẫn môn) không. Ca cố ý sai: TJ-18 đọc sao hoặc môn
    thì áp."""
    nc = nc_vd("KNCM-117")
    ld = ld_(nc, "DB-TJ", NGAY["时干"])
    assert tt(ld, "L5D-TJ-29") == "ap" and tt(ld, "L5D-TJ-18") == "khong_ap"
    assert dg(nc, "DB-TJ", (H, [("phan_ngam", ("sao",)), ("phan_ngam", ("mon",))], "")) is True


def test_e1_khong_vong_bat_cach_chi_tuan_gio(monkeypatch):
    """E1: 空亡 làm 庚格 不格 chỉ theo tuần giờ. TKCM-085: cung 6 chỉ 空 theo tuần ngày → 时格 còn, XA-25 áp (khớp tác giả). Ca cố ý sai:
    tính cả tuần ngày thì XA-25 không áp."""
    from kmdg import l5_duong_ban_muc_4b as M4B
    assert M4B.KHONG_CANH == ("giờ",)
    nc, vai = nc_vd("TKCM-085"), {"罪犯": ("sao:蓬",)}
    assert tt(ld_(nc, "DB-XA", vai), "L5D-XA-25") == "ap"
    monkeypatch.setattr(M4B, "KHONG_CANH", ("giờ", "ngày"))
    assert tt(ld_(nc_vd("TKCM-085"), "DB-XA", vai), "L5D-XA-25") == "khong_ap"


# ---------- Ví dụ của tác giả (lô lo/4d-vi-du: Opus đọc OCR 32 ví dụ; bao-cao/luot-4d-duong-ban/vi_du_4d.md) ----------
# (bàn, câu, cách chọn vai 体育 (时干 = 问事局, 日干 = 事发局; None = mục khác), trạng thái người giải, giờ thay nếu nhận định nói bàn khác)
VI_DU_4D = [
    ("KNCM-015", "L5D-TJ-06", "时干", "ap", None), ("KNCM-015", "L5D-TJ-09", "时干", "ap", None), ("KNCM-015", "L5D-TJ-04", "时干", "ap", None),
    ("KNCM-015", "L5D-TJ-12", "时干", "ap", None), ("KNCM-016", "L5D-TJ-01", "日干", "ap", None), ("KNCM-016", "L5D-TJ-07", "日干", "ap", None),
    ("KNCM-016", "L5D-TJ-09", "时干", "ap", None), ("KNCM-016", "L5D-TJ-04", "时干", "ap", None), ("KNCM-016", "L5D-TJ-11", "时干", "ap", None),
    ("KNCM-080", "L5D-TJ-17", "时干", "ap", None), ("KNCM-080", "L5D-TJ-06", "时干", "ap", None), ("KNCM-080", "L5D-TJ-07", "时干", "ap", None),
    ("KNCM-080", "L5D-TJ-05", "时干", "ap", None), ("KNCM-081", "L5D-TJ-06", "时干", "ap", None), ("KNCM-081", "L5D-TJ-13", "时干", "ap", None),
    ("KNCM-081", "L5D-TJ-01", "时干", "ap", None), ("KNCM-082", "L5D-TJ-06", "时干", "ap", None), ("KNCM-082", "L5D-TJ-01", "时干", "ap", None),
    ("KNCM-082", "L5D-TJ-18", "时干", "ap", None), ("KNCM-083", "L5D-TJ-06", "时干", "ap", None), ("KNCM-083", "L5D-TJ-08", "时干", "ap", None),
    ("KNCM-083", "L5D-TJ-04", "时干", "ap", None), ("KNCM-083", "L5D-TJ-15", "时干", "ap", None), ("KNCM-083", "L5D-TJ-10", "时干", "ap", None),
    ("KNCM-084", "L5D-TJ-07", "时干", "ap", None), ("KNCM-084", "L5D-TJ-17", "时干", "ap", None), ("KNCM-085", "L5D-TJ-17", "时干", "ap", None),
    ("KNCM-086", "L5D-TJ-06", "时干", "ap", None), ("KNCM-086", "L5D-TJ-04", "时干", "ap", None), ("KNCM-086", "L5D-TJ-02", "时干", "khong_ap", None),
    ("KNCM-114", "L5D-TS-01", None, "khong_ap", None), ("KNCM-114", "L5D-TS-03", None, "khong_ap", None), ("KNCM-114", "L5D-TS-10", None, "ap", None),
    ("KNCM-115", "L5D-TJ-06", "时干", "ap", None), ("KNCM-115", "L5D-TJ-02", "日干", "ap", None), ("KNCM-115", "L5D-TJ-03", "时干", "ap", None),
    ("KNCM-116", "L5D-TJ-17", "时干", "ap", None), ("KNCM-116", "L5D-TJ-05", "时干", "ap", None), ("KNCM-116", "L5D-TJ-06", "时干", "ap", None),
    ("KNCM-116", "L5D-TJ-07", "时干", "ap", None), ("KNCM-117", "L5D-TJ-02", "日干", "ap", None), ("KNCM-117", "L5D-TJ-07", "日干", "ap", None),
    ("KNCM-117", "L5D-TJ-29", "日干", "ap", None),
    ("TKCM-093", "L5D-TJ-06", "时干", "ap", None), ("TKCM-093", "L5D-TJ-13", "时干", "ap", None), ("TKCM-093", "L5D-TJ-10", "时干", "ap", None),
    ("TKCM-094", "L5D-TJ-05", "时干", "ap", "甲戌"), ("TKCM-094", "L5D-TJ-17", "时干", "ap", "甲戌"),   # tr.pdf 372: bàn giờ 甲戌 phục ngâm
    ("TKCM-094", "L5D-TJ-06", "时干", "ap", None), ("TKCM-094", "L5D-TJ-04", "时干", "ap", None), ("TKCM-094", "L5D-TJ-10", "时干", "khong_ap", None),
    ("TKCM-094", "L5D-TJ-11", "时干", "khong_ap", None), ("TKCM-096", "L5D-TJ-06", "时干", "ap", None), ("TKCM-097", "L5D-TJ-06", "时干", "ap", None),
    ("TKCM-098", "L5D-TJ-06", "时干", "ap", None), ("TKCM-098", "L5D-TJ-03", "时干", "ap", None), ("TKCM-099", "L5D-TJ-06", "时干", "ap", None),
    ("TKCM-099", "L5D-TJ-01", "时干", "ap", None),
    ("TKCM-100", "L5D-JS-01", None, "ap", None), ("TKCM-100", "L5D-JS-03", None, "ap", None), ("TKCM-101", "L5D-DR-03", None, "ap", None),
    ("TKCM-101", "L5D-JS-02", None, "khong_ap", None), ("TKCM-101", "L5D-JS-01", None, "ap", None), ("TKCM-102", "L5D-JS-09", None, "ap", None),
    ("TKCM-102", "L5D-DR-07", None, "ap", None), ("TKCM-103", "L5D-JS-08", None, "ap", None), ("TKCM-103", "L5D-JS-05", None, "ap", None),
    ("TKCM-103", "L5D-JS-06", None, "ap", None),
    ("TKCM-104", "L5D-TS-08", None, "ap", None), ("TKCM-104", "L5D-TS-03", None, "khong_ap", None), ("TKCM-104", "L5D-TS-01", None, "khong_ap", None),
    ("TKCM-105", "L5D-TS-02", None, "khong_ap", None), ("TKCM-105", "L5D-TS-04", None, "khong_ap", None), ("TKCM-105", "L5D-TS-05", None, "khong_ap", None),
    ("TKCM-106", "L5D-TS-01", None, "ap", None), ("TKCM-106", "L5D-TS-03", None, "khong_ap", None), ("TKCM-107", "L5D-HS-04", None, "ap", None),
    ("TKCM-107", "L5D-TS-03", None, "khong_ap", None), ("TKCM-107", "L5D-TS-10", None, "ap", None), ("TKCM-108", "L5D-TS-08", None, "ap", None),
    ("TKCM-108", "L5D-TS-03", None, "khong_ap", None), ("TKCM-108", "L5D-TS-04", None, "khong_ap", None), ("TKCM-108", "L5D-TS-01", None, "khong_ap", None),
]
LECH_VD_4D = {   # (bàn, câu): lý do máy (không áp, mọi cách chọn vai) khác người giải (áp)
    ("KNCM-080", "L5D-TJ-09"): "người giải xét cung phương vị của đội (巽宫), không phải cung 天盘时干",
    ("KNCM-084", "L5D-TJ-01"): "bên khắc 「目前虽休」 mà tác giả vẫn nghiêng về bên khắc; câu đòi bên khắc 旺相 (QUYET_DINH 4d D1)",
    ("KNCM-086", "L5D-TJ-13"): "景门 ở cung 4 sinh cung 9 của đội; câu theo TKCM 371 đòi 景门 cùng cung đội",
    ("KNCM-116", "L5D-TJ-18"): "tr.pdf 434 chỉ 九星反吟 (bàn 乙亥) → máy dùng TJ-29; TJ-18 đòi cả sao lẫn môn (QUYET_DINH 4d D20)",
    ("KNCM-117", "L5D-TJ-18"): "như KNCM-116: chỉ 九星反吟 → TJ-29 áp (QUYET_DINH 4d D20)",
    ("TKCM-094", "L5D-TJ-13"): "「相生」 không chiều: cung chủ 9 sinh 景门 8; câu đòi 景门 cùng cung đội",
    ("TKCM-094", "L5D-TJ-15"): "「相克」 không chiều: cung khách 4 khắc 景门 8; câu đòi 景门 cùng cung khách bị khắc",
    ("TKCM-095", "L5D-TJ-05"): "vai theo số áo (cung 3, 4 địa bàn), không phải 地盘时干 / 时干",
    ("TKCM-095", "L5D-TJ-18"): "phản chứng: hai môn phản ngâm, tác giả 「胜负也不明显」 (QUYET_DINH 4d D20)",
    ("TKCM-095", "L5D-TJ-01"): "vai theo số áo; cung 2 旺相, cung 7 休囚, không nói cung khắc cung",
    ("TKCM-097", "L5D-TJ-02"): "客克主 đủ, nhưng 旺相 tác giả xét theo sao 天任 旺于月令, không theo cung",
    ("TKCM-098", "L5D-TJ-01"): "主克客 tác giả xét ở mức can (己克壬), không phải cung",
    ("TKCM-101", "L5D-JS-02"): "客克主 xét theo can (天盘时干己克地盘壬), không theo cung 值符 / 庚; tác giả sau đó tự bác",
    ("TKCM-103", "L5D-JS-01"): "主克客 xét theo can ngày (地盘丙克天盘庚), không theo cung 值符 / 庚",
    ("TKCM-105", "L5D-TS-01"): "天英 当令 (tháng 巳) nhưng ở cung 7 và không khắc can ngày / giờ; tác giả dùng 火旺金死",
    ("TKCM-106", "L5D-TS-03"): "天蓬 ở cung 7 nhưng không mang 壬 / 癸; tác giả dựa 玄武, cung sinh (cùng ví dụ, tác giả cũng nói không mưa)",
    ("TKCM-107", "L5D-TS-05"): "癸 主小雨 ở cung 1, không gắn 天蓬 / 天柱 mang 癸 ở 1, 3, 7",
    ("TKCM-107", "L5D-TS-02"): "tác giả 「落离9宫旺相」 theo cung (cung 9 旺); máy theo sao (D4): 天辅 休 tháng này — phản chứng của D4, ghi ở QUYET_DINH",
}


def _nc_vd_gio(ban, gio):
    r = VD[ban]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), gio or r["gio"]), r["nam"], r["thang"], r["ngay"])


@pytest.mark.parametrize("ban, ma, kieu, tac_gia, gio", VI_DU_4D)
def test_vi_du_4d(ban, ma, kieu, tac_gia, gio):
    muc = next(m.ma for m in MUC_4D if any(c.ma == ma for c in m.cau))
    assert tt(D.luan_doan_muc(_nc_vd_gio(ban, gio), muc, NGAY[kieu] if kieu else None), ma) == tac_gia


@pytest.mark.parametrize("ban, ma", sorted(LECH_VD_4D))
def test_lech_vi_du_4d_co_ten(ban, ma):
    """Chỗ máy khác người giải: giữ danh sách có lý do; máy đổi sang áp thì xem lại và sửa danh sách."""
    muc = next(m.ma for m in MUC_4D if any(c.ma == ma for c in m.cau))
    for vai in ([NGAY["时干"], NGAY["日干"]] if muc == "DB-TJ" else [None]):
        assert tt(D.luan_doan_muc(nc_vd(ban), muc, vai), ma) == "khong_ap", LECH_VD_4D[(ban, ma)]

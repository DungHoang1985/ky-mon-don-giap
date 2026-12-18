# -*- coding: utf-8 -*-
"""L5 Minh Pháp — 雜事篇 Xu Yếu (lượt L5c, 06/12/2026): kmdg/l5_minh_phap_tap_su.py qua l5_minh_phap_dung_than.luan_doan_muc.

XY-H không có bàn ví dụ cho 雜事 → đáp án viết tay từ chữ sách: bảng tám bậc lấy nguyên ví dụ 立春 / 春分 của 衍象 下 tr.pdf 21, bảng
來意 / 鬼祟 / 走失 / 失物 chép từ chú XY-H tr.pdf 19–38, điều kiện từng câu viết lại độc lập với mã (hàm `ky_vong`) theo QUYET_DINH E1–E9
(bao-cao/kiem-toan-ai/2026-12-06-l5c-minh-phap/QUYET_DINH.md).
"""
import json
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import pytest

from conftest import doc_csv
from kmdg import l5_minh_phap_dung_than as D
from kmdg import l5_minh_phap_tap_su as Z
from kmdg import xuat_json as X
from kmdg.bien_the import ThamSo
from kmdg.co_so import CHI, HANH_CAN, HANH_CHI, HANH_CUNG, KHAC, LUC_THAP, SINH
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
from kmdg.l3_minh_phap import can_tru_thien, trang_thai
from kmdg.l4_minh_phap import cach_cuc
from kmdg.loi import ToHopCam
from kmdg.to_hop import CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian

GOC = Path(__file__).resolve().parents[2]
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
MAU = TAT_CA_BAN[::11]
ZS = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", GOC / "quy-tac") if r["ma"].startswith("L5M-ZS-")}
DUONG = "甲丙戊庚壬"

# ---------------------------------------------------------------- đáp án viết tay từ sách
# 衍象 下 tr.pdf 21: 「如在春(立春)艮旺、震相、巽胎、離沒、坤死、兌四、乾廢、坎休；春分則震旺、巽相…」
LAP_XUAN = {8: "旺", 3: "相", 4: "胎", 9: "沒", 2: "死", 7: "四", 6: "廢", 1: "休"}
VONG = [8, 3, 4, 9, 2, 7, 6, 1]   # 帝出乎震 (cùng trang)
TIET_BAT_TIET = {"冬至": 1, "小寒": 1, "大寒": 1, "立春": 8, "雨水": 8, "惊蛰": 8, "春分": 3, "清明": 3, "谷雨": 3, "立夏": 4, "小满": 4,
                 "芒种": 4, "夏至": 9, "小暑": 9, "大暑": 9, "立秋": 2, "处暑": 2, "白露": 2, "秋分": 7, "寒露": 7, "霜降": 7, "立冬": 6,
                 "小雪": 6, "大雪": 6}
# XY-H tr.pdf 20–21 (chú 「來意時干門是應，悲歡作用九神同」)
LAI_Y_MON = {"休": "婚姻", "死": "田地疾病", "伤": "失物", "杜": "出行亡人", "中": "謀求動靜", "开": "功名官訟", "惊": "口舌", "生": "貿易求財",
             "景": "音信行人"}
LAI_Y_THAN = {"符": "攀高接貴", "蛇": "降妖", "阴": "陰私", "合": "說媒", "勾": "鬥打", "常": "酒食", "朱": "講文", "白": "講武", "元": "被偷",
              "地": "尋穴", "天": "行欺"}
# XY-H tr.pdf 38: 開馬，死牛，休豕，生狗，杜雞，驚羊 / 景文書，生珍寶，開金玉，死輿布
SUC = {"马": "开", "牛": "死", "豕": "休", "狗": "生", "鸡": "杜", "羊": "惊"}
VAT = {"文书": "景", "珍宝": "生", "金玉": "开", "舆布": "死"}


def tiet_cua(thang, i):
    k = (CHI.index(thang[1]) - 2) % 12
    return list(TIET_BAT_TIET)[(3 + 2 * k + i % 2) % 24]


def bac8_tay(p, tiet, don):
    q = p if p != 5 else (8 if don == "阳" else 2)
    lech = (VONG.index(q) - VONG.index(TIET_BAT_TIET[tiet])) % 8
    return LAP_XUAN[VONG[lech]]   # xoay ví dụ 立春 (艮 đương lệnh = VONG[0])


def hanh_qh(a, b):
    return "比和" if a == b else "生" if SINH[a] == b else "被生" if SINH[b] == a else "克" if KHAC[a] == b else "被克"


def rel(x, m):
    if x == m:
        return "同宫"
    return {"生": "生命", "克": "克命", "被生": "命生", "被克": "命克", "比和": "比和"}[hanh_qh(HANH_CUNG[x], HANH_CUNG[m])]


@lru_cache(maxsize=None)
def cc_ban(k, phep="鸣法", nien_menh=None, thang=None):
    ts = ThamSo(**PHEP[phep])
    return cach_cuc(trang_thai(lap_ban_minh_phap(*k, ts).ban, None, thang, nien_menh, ts))


def ldm(k, muc, phep="鸣法", nien_menh=None, thang=None, tiet_khi=None, nam=None):
    return D.luan_doan_muc(cc_ban(k, phep, nien_menh, thang), muc, nam, None, tiet_khi)


def zs(x):
    return {c.cau for c in x.cau if c.ma.startswith("L5M-ZS-")}


# ---------------------------------------------------------------- điều kiện từng câu, viết lại độc lập với mã
def ky_vong(tt, muc, tiet):
    ban, don, thang = tt.ban, tt.ban.cuc.don, tt.thang
    m = tt.cung_ten.get("年命")
    cung = {x: next(p for p in range(1, 10) if ban[p].mon == x) for x in "开生死"}
    sao = {x: next(p for p in range(1, 10) if ban[p].thien_sao == x) for x in "冲芮"}
    can = {ban[p].thien_can: p for p in range(1, 10)}
    tg = ban[tt.cung_ten["时干"]].thien_can
    h_tai = KHAC[HANH_CAN[tg]]
    h_quan = next(h for h in KHAC if KHAC[h] == HANH_CAN[tg])
    tai = [p for p in range(1, 10) if HANH_CAN[ban[p].thien_can] == h_tai]
    quan = [p for p in range(1, 10) if HANH_CAN[ban[p].thien_can] == h_quan]

    def dong(p):
        return any(s.ten == "旺动" and s.doi_tuong == f"can:{ban[p].thien_can}" for s in tt[p])

    def vuong(p):
        return next(s.ten for s in tt[p] if s.doi_tuong == "cung" and s.quy_tac == "L3M-VS-02" and s.ghi_chu == "theo tháng") in "旺相"

    ra = set()
    if muc in ("MP-BY", "MP-WQ"):
        if any(dong(can[c]) for c in "丙丁") and any(dong(can[c]) for c in "壬癸"):
            ra.add("L5M-ZS-01:水火旺动")
        if can["丙"] in (1, 6) or can["丁"] in (1, 6):
            ra.add("L5M-ZS-03:火投水地")
        if can["壬"] in (4, 9) or can["癸"] in (4, 9):
            ra.add("L5M-ZS-03:水入火乡")
    if muc == "XY-LY":
        o = ban[tt.cung_ten["时干"]]
        ra |= {f"L5M-ZS-09:{o.mon}", f"L5M-ZS-10:{o.thien_than}"}
    if muc in ("MP-GM", "MP-TT"):
        k = cung["开"]
        bach = HANH_CUNG[k] == "木"   # 开 (Kim) khắc cung Mộc = 迫
        for vai, nh in (("地乙", "主迫"), ("天乙", "客迫"), ("年命", "命迫")):
            if bach and tt.cung_ten.get(vai) == k:
                ra.add(f"L5M-ZS-13:{nh}")
        if muc == "MP-GM" and m is not None:
            for q in quan:
                if rel(q, m) == "生命" and rel(k, m) == "克命":
                    ra.add("L5M-ZS-11:官生门克")
                if rel(q, m) == "克命" and rel(k, m) == "生命":
                    ra.add("L5M-ZS-12:官克门生")
    if muc == "MP-QC" and m is not None:
        g = cung["生"]
        for q in tai:
            if rel(q, m) in ("生命", "克命"):
                ra.add(f"L5M-ZS-14:{rel(q, m)}")
            if q == m:
                ra.add("L5M-ZS-15:值命")
            if (q != g and rel(g, m) in ("生命", "克命") and rel(q, m) in ("生命", "克命") and vuong(g) and vuong(q)):
                ra.add("L5M-ZS-16:协力")
                if any(d not in (g, q, m) and dong(d) and rel(d, m) == "克命" for d in range(1, 10)):
                    ra.add("L5M-ZS-16:动克")
        cm = ban[m].thien_can
        if HANH_CAN[cm] == HANH_CAN[tg]:
            ra.add("L5M-ZS-17:" + ("比肩" if (cm in DUONG) == (tg in DUONG) else "劫财"))
    if muc == "MP-HS":
        g = cung["生"]
        hai = ["五阳" if c in DUONG else "五阴" for c in (ban[g].thien_can, ban[g].dia_can)]   # lượt 5 H8: hai tầng ngang nhau
        ra.add("L5M-ZS-19:" + (hai[0] if hai[0] == hai[1] else "两层相反"))
        b = bac8_tay(g, tiet, don)
        ra.add("L5M-ZS-18:" + ("长" if b in "旺相胎" else "消" if b in "沒死四" else "平"))
        tiet_h = HANH_CUNG[TIET_BAT_TIET[tiet]]
        rt, rm = hanh_qh(tiet_h, h_tai), hanh_qh(HANH_CHI[thang[1]], h_tai)
        for q in tai:
            bq = bac8_tay(q, tiet, don)
            vg, sy, dg = bq in "旺相", bq in "沒死四休廢", dong(q)
            if dg:
                ra.add("L5M-ZS-20:升")
            if sy:
                ra.add("L5M-ZS-20:降")
            ms, mk, ts_, tk = rm in ("生", "比和"), rm == "克", rt in ("生", "比和"), rt == "克"
            for ok, k in ((vg and ms and ts_, "21:大长"), (sy and mk and tk, "22:大消"), (dg and mk and tk, "23:升而降"),
                          (sy and ms and ts_, "24:危而盛"), (dg and ms and tk, "25:消而长"), (dg and ts_ and rm == "被生", "26:长而消")):
                if ok:
                    ra.add(f"L5M-ZS-{k}")
    if muc == "MP-BB":
        ra |= {"L5M-ZS-40:愈期", "L5M-ZS-40:死期"}
        if m is not None:
            r_t = rel(tt.cung_ten["时干"], m)
            if r_t in ("生命", "克命"):
                ra.add("L5M-ZS-40:" + ("时生" if r_t == "生命" else "时克"))
            g, d, c, r = cung["生"], cung["死"], sao["冲"], sao["芮"]
            if not vuong(g) and rel(g, m) == "生命" and vuong(d) and rel(d, m) == "克命":
                ra.add("L5M-ZS-27:难医")
            if vuong(g) and rel(g, m) == "生命" and not vuong(d) and rel(d, m) == "克命":
                ra.add("L5M-ZS-28:可治")
            q = m if m != 5 else (8 if don == "阳" else 2)
            truoc = VONG[(VONG.index(q) + 1) % 8]
            if truoc == c and rel(d, m) == "克命":
                ra.add("L5M-ZS-29:冲在命前")
            if truoc == d and rel(c, m) == "克命":
                ra.add("L5M-ZS-30:死在命前")
            tuong = (c, r, d)
            khac = all(rel(p, m) in ("克命", "命生") for p in tuong)
            sinh = all(rel(p, m) in ("生命", "比和") for p in tuong)
            if khac:
                ra.add("L5M-ZS-31:难疗")
            if sinh:
                ra.add("L5M-ZS-32:无忧")
            # 「諸象」 đa số (lượt 5 H9): ≥ 2 / 3 tượng cùng chiều, tượng còn lại không ngược chiều
            n_k = sum(rel(p, m) in ("克命", "命生") for p in tuong)
            n_s = sum(rel(p, m) in ("生命", "比和") for p in tuong)
            da_khac, da_sinh = n_k >= 2 and n_s == 0, n_s >= 2 and n_k == 0
            for x in range(1, 10):
                if x in tuong or x == m or not dong(x):
                    continue
                n_bi = sum(HANH_CUNG[p] != HANH_CUNG[x] and KHAC[HANH_CUNG[p]] == HANH_CUNG[x] for p in tuong)
                n_sx = sum(HANH_CUNG[p] != HANH_CUNG[x] and SINH[HANH_CUNG[p]] == HANH_CUNG[x] for p in tuong)
                bi = n_bi >= 2 and n_sx == 0
                if da_khac and rel(x, m) == "生命":
                    ra.add("L5M-ZS-33:多不死")
                if da_sinh and rel(x, m) == "克命":
                    ra.add("L5M-ZS-34:死还多")
                if rel(x, m) == "生命" and bi:
                    ra.add("L5M-ZS-35:生不真")
                if rel(x, m) == "克命" and bi:
                    ra.add("L5M-ZS-36:克不真")
            pm = can[can_tru_thien(thang, tt.tham_so)]   # tháng Giáp theo V13 (năm Giáp mới theo V48, 07/12/2026)
            k_t = hanh_qh(HANH_CUNG[TIET_BAT_TIET[tiet]], HANH_CUNG[m])
            if rel(pm, m) == "克命":
                ra.add("L5M-ZS-38:" + ("月克气克" if k_t == "克" else "月克"))
            if rel(pm, m) == "生命":
                ra.add("L5M-ZS-39:" + ("月生气生" if k_t == "生" else "月生"))
    if muc == "XY-GS":
        ps = next(p for p in range(1, 10) if ban[p].thien_than == "蛇")
        o = ban[ps]
        ra |= {f"L5M-ZS-42:can:{HANH_CAN[o.thien_can]}", f"L5M-ZS-42:sao:{o.thien_sao}", f"L5M-ZS-42:mon:{o.mon}", f"L5M-ZS-43:巫:{o.mon}",
               "L5M-ZS-42:" + ("少" if vuong(ps) else "老"), f"L5M-ZS-43:医:{ban[sao['芮']].mon}",
               f"L5M-ZS-43:药:{HANH_CAN[ban[cung['生']].thien_can]}"}
        if o.mon != "中":
            ra.add("L5M-ZS-42:" + ("阳象" if o.mon in "开休生伤" else "阴象"))
    if muc == "XY-HN":
        ra |= {"L5M-ZS-44:归期", "L5M-ZS-45:归期"} | ({"L5M-ZS-46:方位"} if m is not None else set())
    if muc == "XY-ZT":
        ra.add("L5M-ZS-47:走兽")
    if muc == "MP-XW":
        ra.add("L5M-ZS-48:失物")
    return ra


MUC_ZS = ("MP-BY", "MP-WQ", "XY-LY", "MP-GM", "MP-TT", "MP-QC", "MP-HS", "MP-BB", "XY-GS", "XY-HN", "XY-ZT", "MP-XW")


@pytest.mark.parametrize("phep", ["鸣法", "括囊"])
def test_cau_tap_su_khop_dieu_kien_viet_tay(phep):
    dem = {}
    for i, k in enumerate(MAU):
        menh, thang = LUC_THAP[(i * 17 + 3) % 60], LUC_THAP[(i * 7 + 2) % 60]
        tiet = tiet_cua(thang, i)
        cc = cc_ban(k, phep, menh, thang)
        for muc in MUC_ZS:
            may = zs(D.luan_doan_muc(cc, muc, None, None, tiet))
            assert may == ky_vong(cc.trang_thai, muc, tiet), (k, muc)
            for x in may:
                dem[x] = dem.get(x, 0) + 1
    # mẫu đủ rộng: phần lớn nhãn có mặt (đếm đủ ở do_cau_chet)
    assert len(dem) >= 80


# ---------------------------------------------------------------- tám bậc, 命前, 八節
def test_tam_bac_vi_du_lap_xuan_va_xuan_phan():
    assert {p: Z.bac8(p, "立春", "阳") for p in VONG} == LAP_XUAN
    assert Z.bac8(3, "春分", "阴") == "旺" and Z.bac8(4, "春分", "阴") == "相"   # 「春分則震旺、巽相」
    for t in TIET_BAT_TIET:
        bac = [Z.bac8(p, t, "阳") for p in VONG]
        assert sorted(bac) == sorted(LAP_XUAN.values()) and Z.bac8(TIET_BAT_TIET[t], t, "阴") == "旺"


def test_cung_5_duong_tam_am_nhi():
    for t in TIET_BAT_TIET:   # 「五則陽八陰二」
        assert Z.bac8(5, t, "阳") == Z.bac8(8, t, "阳") and Z.bac8(5, t, "阴") == Z.bac8(2, t, "阴")


def test_tiet_ve_bat_tiet():
    assert {t: Z.cung_tiet(t) for t in TIET_BAT_TIET} == TIET_BAT_TIET


def test_menh_truoc_theo_vong_de_xuat_hu_chan():
    assert {m: Z.menh_truoc(m, "阳") for m in VONG} == {8: 3, 3: 4, 4: 9, 9: 2, 2: 7, 7: 6, 6: 1, 1: 8}
    assert Z.menh_truoc(5, "阳") == 3 and Z.menh_truoc(5, "阴") == 7


# ---------------------------------------------------------------- tra tượng
def test_lai_y_theo_mon_va_than_cung_thoi_can():
    for k in MAU[:30]:
        x = ldm(k, "XY-LY")
        o = cc_ban(k).trang_thai.ban[cc_ban(k).trang_thai.cung_ten["时干"]]
        c9 = next(c for c in x.cau if c.ma == "L5M-ZS-09")
        c10 = next(c for c in x.cau if c.ma == "L5M-ZS-10")
        assert c9.nhan == o.mon and LAI_Y_MON[o.mon] in c9.giai
        assert c10.nhan == o.thien_than and LAI_Y_THAN[o.thien_than] in c10.giai


def test_suc_vat_va_do_vat_theo_mon():
    k = MAU[5]
    ban = cc_ban(k).trang_thai.ban
    c47 = next(c for c in ldm(k, "XY-ZT").cau if c.ma == "L5M-ZS-47")
    c48 = next(c for c in ldm(k, "MP-XW").cau if c.ma == "L5M-ZS-48")
    for s, mon in SUC.items():
        assert f"{s} {mon} cung {next(p for p in range(1, 10) if ban[p].mon == mon)}" in c47.bang_chung
    for v, mon in VAT.items():
        assert f"{v} {mon} cung {next(p for p in range(1, 10) if ban[p].mon == mon)}" in c48.bang_chung


def test_quy_suy_can_theo_hanh_va_ung_ky_benh():
    for k in MAU[:20]:
        tt = cc_ban(k).trang_thai
        ban = tt.ban
        ps = next(p for p in range(1, 10) if ban[p].thien_than == "蛇")
        c = next(c for c in ldm(k, "XY-GS").cau if c.ma == "L5M-ZS-42" and c.nhan.startswith("can:"))
        assert c.nhan == f"can:{HANH_CAN[ban[ps].thien_can]}"
        x = ldm(k, "MP-BB")
        for nh, mon in (("愈期", "生"), ("死期", "死")):
            p = next(q for q in range(1, 10) if ban[q].mon == mon)
            assert next(c for c in x.cau if c.cau == f"L5M-ZS-40:{nh}").ky == (ban[p].dia_can,)


def test_can_cung_ma_khong_bao_gio_moc():
    """Câu chết đã biết L5M-ZS-42:can:木: 螣蛇 luôn ở can kế nghi tuần thủ dưới 值符 — không bao giờ 乙."""
    for phep in PHEP:
        ts = ThamSo(**PHEP[phep])
        for k in TAT_CA_BAN[::7]:
            ban = lap_ban_minh_phap(*k, ts).ban
            ps = next(p for p in range(1, 10) if ban[p].thien_than == "蛇")
            assert ban[ps].thien_can in "己庚辛壬癸丁"


def test_ty_kien_khi_menh_trung_can_gio():
    """Câu L5M-ZS-17:比肩 chỉ chết trong mẫu quét (can mệnh không trùng can giờ): năm 丙, giờ 丙 → 比肩."""
    k = ("阳", 1, "丙寅")
    x = ldm(k, "MP-QC", nien_menh="丙子")
    assert "L5M-ZS-17:比肩" in zs(x)
    assert "L5M-ZS-17:劫财" in zs(ldm(k, "MP-QC", nien_menh="丁丑"))


# ---------------------------------------------------------------- chưa hỗ trợ, chưa xét, cảnh báo
def test_chua_ho_tro_hien_o_muc_dung():
    ma = lambda x: {k for k, _ in x.chua_ho_tro}  # noqa: E731
    k = MAU[0]
    assert {"L5M-ZS-02", "L5M-ZS-04", "L5M-ZS-05"} <= ma(ldm(k, "MP-BY")) and {"L5M-ZS-02", "L5M-ZS-04", "L5M-ZS-05"} <= ma(ldm(k, "MP-WQ"))
    assert {"L5M-ZS-06", "L5M-ZS-07", "L5M-ZS-08"} <= ma(ldm(k, "MP-PF"))
    assert {"L5M-ZS-37", "L5M-ZS-41"} <= ma(ldm(k, "MP-BB")) and "L5M-ZS-49" in ma(ldm(k, "XY-ZT")) and "L5M-ZS-49" in ma(ldm(k, "MP-XW"))
    assert not ma(ldm(k, "XY-LY"))
    for x in D.CHUA_HO_TRO_ZS:
        assert ZS[x]["trang_thai"].startswith("Chưa đủ chữ"), x


def test_thieu_tiet_khi_hoac_menh_bao_chua_xet():
    k = MAU[3]
    cx = {m for m, _ in ldm(k, "MP-HS", thang="庚午").chua_xet}
    assert {f"L5M-ZS-{i}" for i in range(18, 27) if i != 19} <= cx and "L5M-ZS-19" not in cx   # 五陰五陽: không cần tiết
    assert "L5M-ZS-18" not in {m for m, _ in ldm(k, "MP-HS", thang="庚午", tiet_khi="夏至").chua_xet}
    cx = {m for m, _ in ldm(k, "MP-QC").chua_xet}
    assert {"L5M-ZS-14", "L5M-ZS-15", "L5M-ZS-16", "L5M-ZS-17"} <= cx
    cx = {m for m, _ in ldm(k, "MP-BB", nien_menh="乙巳").chua_xet}
    assert {"L5M-ZS-27", "L5M-ZS-28", "L5M-ZS-38", "L5M-ZS-39"} <= cx


@pytest.mark.parametrize("sai", ["lap xuan", "立春 ", "Lập xuân", 3])
def test_tiet_khi_sai_bao_loi(sai):
    with pytest.raises(ValueError):
        ldm(MAU[0], "MP-HS", tiet_khi=sai)


def test_canh_bao_hai_cung_tai_trai_nhau():
    gap = 0
    for i, k in enumerate(TAT_CA_BAN[::5]):
        thang = LUC_THAP[(i * 7 + 2) % 60]
        x = ldm(k, "MP-HS", thang=thang, tiet_khi=tiet_cua(thang, i))
        loi = {}
        for c in x.cau:
            if c.ma in {f"L5M-ZS-{j}" for j in range(20, 27)}:
                loi.setdefault(c.doi_tuong, set()).add(c.nhan)
        trai = len(loi) > 1 and len({frozenset(v) for v in loi.values()}) > 1
        assert trai == any("棄衰迎旺" in b for b in x.canh_bao)
        gap += trai
    assert gap > 0


# ---------------------------------------------------------------- C2, C6, C7, JSON
def test_c6_c7_muc_xu_yeu():
    from kmdg.l2_phi_ban import lap_ban as lap_pb
    from kmdg.l4_cach_cuc import cach_cuc as cc_pb
    b = lap_ban_minh_phap("阳", 1, "甲子", ThamSo())
    with pytest.raises(ToHopCam) as e:
        D.luan_doan_muc(trang_thai(b.ban), "XY-LY")
    assert e.value.ma == "C6"
    with pytest.raises(ToHopCam) as e:
        D.luan_doan_muc(cc_pb(lap_pb("阳", 1, "甲子")), "XY-GS")
    assert e.value.ma == "C7"


def test_c2_chan_truoc_khi_tinh_muc_xu_yeu(monkeypatch):
    import kmdg.minh_phap as MP

    def khong_duoc_goi(*a, **k):
        raise AssertionError("không được tính gì khi cấu hình cấm")
    for ten in ("tu_tru", "dinh_cuc", "lap_ban_minh_phap", "trang_thai", "cach_cuc", "luan_doan", "luan_doan_muc"):
        monkeypatch.setattr(MP, ten, khong_duoc_goi)
    ch = CauHinh(CoChe.CHUYEN_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.MINH_PHAP)
    with pytest.raises(ToHopCam) as e:
        MP.luan_doan_muc_tu_thoi_diem(datetime(2026, 11, 13, 9, 30, tzinfo=timezone(timedelta(hours=7))), "XY-HN", cau_hinh=ch)
    assert e.value.ma == "C2"


@pytest.mark.slow
def test_json_muc_xu_yeu_thuan_co_nguon_xy_h():
    t = "2026-11-13T09:30:00+07:00"
    j = X.lap_luan_doan_muc_minh_phap_json(t, "MP-HS", nien_menh="乙巳")
    assert json.loads(json.dumps(j, ensure_ascii=False)) == j
    from kmdg.minh_phap import luan_doan_muc_tu_thoi_diem
    kq, m = luan_doan_muc_tu_thoi_diem(datetime.fromisoformat(t), "MP-HS", nien_menh="乙巳")
    assert [c["cau"] for c in j["muc"]["cau"]] == [c.cau for c in m.cau]
    zz = [c for c in j["muc"]["cau"] if c["ma"].startswith("L5M-ZS-")]
    assert any(c["ma"] == "L5M-ZS-18" for c in zz)   # tiết khí lấy từ thời điểm: không báo "chưa xét"
    for c in zz:
        assert c["nguon"]["sach"] == "XY-H" and c["lop"] == "Xu Yếu (XY-H, cùng tác giả)"
        assert c["nguon"]["trang_thai"] == ZS[c["ma"]]["trang_thai"]
    dm = {d["ma"]: d for d in X.muc_minh_phap_json()}
    assert {"XY-LY", "XY-GS", "XY-HN", "XY-ZT"} <= set(dm) and dm["XY-LY"]["nguon"]["sach"] == "XY-H"

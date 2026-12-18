# -*- coding: utf-8 -*-
"""L5c lượt 4 — CQ quyển 35 tr.pdf 211–219 (xem ảnh 09/11/2026). Tiêu chí của KE_HOACH_L5C_PHI_BAN.md mục 5, 7.

Anh Dũng duyệt 09/11/2026 (ô tích, cả 4 theo khuyến nghị): (1) 「八门克应」 (ghi theo 8 quái, trong khối 演卦) → Loại cùng 演卦;
(2) 「X月日」 = tháng hoặc ngày; (3) câu 有气 / 迫制 gắn vào môn, sao ở cung hướng người dùng nhập; (4) 「合奇门」 = tam kỳ + môn
cát cùng cung. 35a: 10 dòng Loại; 35b: bảng tra 主事 + mục DT-YQ (7 câu), DT-ZK (18 câu); 35c: bảng tra 类神 (47 dòng).

T3 / T8 (đủ / thiếu từng điều kiện) của mọi câu chạy chung trong test_l5_dung_than.py. Bảng duyệt (môn cát / hung, chi và cung
của 利主 / 利客, quái theo cung, số dòng) viết sẵn trong test, không lấy từ mã (bài học lượt 2). Lượt quét chỉ giữ tóm tắt.
"""
import json
from functools import lru_cache

import pytest
from l5_chung import QT5, TAT_CA_BAN, huong_cua, tru_cua

from kmdg.co_so import HANH_CUNG, HANH_MON
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai, vuong_suy
from kmdg.l4_cach_cuc import cach_cuc, doi_giap
from kmdg.l5_dung_than import MUC, QUYEN_35, xet_cau
from kmdg.l5_loai_than_35 import BANG_35, DONG_LC_35, PHEP_35, tra_loai_than
from kmdg.l5_yeu_to import NguCanh, duong_tuong
from kmdg.loi import ChuaCoNguon
from kmdg.xuat_json import bang_loai_than_json

DT32 = "L5 武侯玄机赋 và loại thần (quyển 32–35)"
KHAC = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}

# ---- Bảng duyệt viết tay (theo ảnh tr.pdf 214–219) ----
CAT = set("开休生")          # 吉门 (L4-QU-05, như quyển 33)
HUNG = set("伤杜景死惊")     # 凶门
CO_KHI = {"旺", "相"}        # 有气 (L5-QU-07)
VO_KHI = {"休", "囚", "废"}  # 无气
TU = "辰戌丑未"
ZK_DUYET = {  # sao → (chi lợi chủ, cung), (chi lợi khách, cung); 辅 = 冲, 芮 = 任, 心 = 柱 (「与X星同」)
    "蓬": ((TU, {2, 5, 8}), ("申亥子", {9})),
    "任": (("亥子寅卯", {3, 4}), (TU, {1})),
    "冲": ((TU + "申酉", {6, 7}), ("亥子寅卯", {2, 5, 8})),
    "辅": ((TU + "申酉", {6, 7}), ("亥子寅卯", {2, 5, 8})),
    "禽": (("亥子寅卯", {3, 4}), (TU, {1})),
    "英": (("申酉亥子", {1}), ("寅卯巳午", {6, 7})),
    "芮": (("亥子寅卯", {3, 4}), (TU, {1})),
    "柱": (("寅卯巳午", {9}), (TU + "申酉", {3, 4})),  # bản khắc 1893; ảnh in 未 (anh Dũng duyệt 09/11/2026)
    "心": (("寅卯巳午", {9}), (TU + "申酉", {3, 4})),
}
SO_DONG = {"门主事": 8, "星主事": 9, "卦": 8, "星": 9, "神": 8, "干": 10, "支": 12}
QUAI = {1: "坎", 2: "坤", 3: "震", 4: "巽", 6: "乾", 7: "兑", 8: "艮", 9: "离"}
NEN_DAU = {"开": "征讨", "休": "面君", "生": "征讨", "伤": "渔猎", "杜": "捕盗", "景": "上书", "死": "决断", "惊": "掩捕盗贼"}
KHONG_NEN = {"开": ("治政有私人窥伺",), "休": ("行刑", "断狱"), "生": ("埋葬", "治丧")}
BAC_DAU = {"蓬": "贪狼", "任": "左辅", "冲": "禄存", "辅": "文曲", "禽": "廉贞", "英": "右弼", "芮": "巨门", "柱": "破军",
           "心": "武曲"}

YQ = MUC["DT-YQ"]
ZK = MUC["DT-ZK"]


def _nc(i, b, huong):
    nam, thang, ngay, _ = tru_cua(i)
    l3 = trang_thai(b, ngay, thang)
    l4 = cach_cuc(b, l3, nam, thang, ngay)
    return NguCanh(b, nam, thang, ngay, None, None, l3, l4, None, frozenset(), huong)


@lru_cache(maxsize=None)
def quet():
    """[(chỉ số bàn, {mã câu áp})] 1.080 bàn, hướng huong_cua(i), một bộ trụ — chỉ giữ tóm tắt."""
    ra = []
    for i, k in enumerate(TAT_CA_BAN):
        b = lap_ban(*k)
        nc = _nc(i, b, huong_cua(i))
        ra.append((i, frozenset(c.ma for m in (YQ, ZK) for c in m.cau if xet_cau(nc, c, m.vai)[0] == "ap")))
    return ra


def _yq_tay(i, b):
    """Câu DT-YQ tính tay: môn, sao thiên bàn ở cung hướng; 有气 theo vuong_suy L3; 迫制 = môn khắc cung hoặc cung khắc môn."""
    h = huong_cua(i)
    o = b[h]
    thang = tru_cua(i)[1]
    ra = set()
    if o.mon in HANH_MON and o.mon != "中":
        hm, hc = HANH_MON[o.mon], HANH_CUNG[h]
        if KHAC[hm] == hc or KHAC[hc] == hm:
            ra.add("迫")
        vs = vuong_suy(f"mon:{o.mon}", thang[-1])[0]
        loai = "吉" if o.mon in CAT else ("凶" if o.mon in HUNG else None)
        if loai and vs in CO_KHI:
            ra.add(loai + "有")
        if loai and vs in VO_KHI:
            ra.add(loai + "无")
    ky = {o.thien_can, o.dia_can, doi_giap(o.am_can, b.cuc.gio, b.tham_so)} & set("乙丙丁")
    hop = bool(ky) and o.mon in CAT
    vs = vuong_suy(f"sao:{o.thien_sao}", thang[-1])[0]
    if vs in CO_KHI and hop:
        ra.add("星有")
    if vs in VO_KHI and not hop:
        ra.add("星无")
    return {"DT-YQ-" + x for x in ra}


def _zk_tay(i, b):
    _, thang, ngay, _ = tru_cua(i)
    cung = {b[p].thien_sao: p for p in range(1, 10)}
    ra = set()
    for sao, cap in ZK_DUYET.items():
        for vai, (chi, cs) in zip("主客", cap):
            if (thang[1] in chi or ngay[1] in chi) and cung.get(sao) in cs:
                ra.add(f"DT-ZK-{sao}-{vai}")
    return ra


# ---- B5: số dòng, số câu ----
def test_b5_so_dong_va_cau():
    """64 dòng tra (主事 17, 类神 47), 10 dòng Loại 演卦 (L5-LC-16…25), 2 mục (DT-YQ 7 câu, DT-ZK 18 câu), MUC 133 mục."""
    assert {p: sum(d.phep == p for d in BANG_35) for p in SO_DONG} == SO_DONG and len(BANG_35) == 64
    assert list(PHEP_35) == list(SO_DONG)
    assert [d.ma for d in DONG_LC_35] == [f"L5-LC-{i}" for i in range(16, 26)]
    ma = [d.ma for d in BANG_35] + [d.ma for d in DONG_LC_35]
    assert len(set(ma)) == len(ma) == 74
    assert QUYEN_35 == ("DT-YQ", "DT-ZK") and [len(MUC[m].cau) for m in QUYEN_35] == [7, 18]
    assert all(m.dot == "L5c-35" for m in (YQ, ZK)) and len(MUC) == 133
    assert YQ.vai == {"本宫": "huong", "门": "mon_tai:huong", "星": "sao_tai:huong"} and ZK.vai == {}
    assert all(214 <= c.trang <= 215 for m in (YQ, ZK) for c in m.cau)


# ---- B1: bảng quy tắc ----
def test_b1_dong_bang_tra():
    for d in BANG_35:
        r = QT5[d.ma]
        assert r["chu_de"] == DT32 and r["sach"] == "CQ" and r["vi_tri"] == f"tr.pdf {d.trang}"
        assert r["trang_in"] == str(d.trang - 15) and r["khoa_tra"] == d.khoa and f"「{d.chu}」" in r["noi_dung"]
        assert "đã đối chiếu ảnh 09/11/2026" in r["trang_thai"] and "không gắn vào bàn" in r["trang_thai"]
        assert r["chu_de_nho"] == f"Quyển 35 · {PHEP_35[d.phep][0]}"


def test_b1_dong_loai_dien_quai():
    for d in DONG_LC_35:
        r = QT5[d.ma]
        assert r["chu_de"] == DT32 and r["khoa_tra"] == d.khoa and r["trang_thai"].startswith("Loại — phép dựng quẻ Lục hào")
    assert "anh Dũng duyệt 09/11/2026" in QT5["L5-LC-24"]["ghi_chu"] and "八门克应" in QT5["L5-LC-24"]["chu_de_nho"]
    assert QT5["L5-LC-19"]["vi_tri"] == "tr.pdf 211–212" and QT5["L5-LC-25"]["vi_tri"] == "tr.pdf 213–214"


def test_b1_dong_cau_muc():
    for m in (YQ, ZK):
        assert QT5[m.ma]["khoa_tra"] == m.khoa and QT5[m.ma]["chu_de"] == DT32
        for c in m.cau:
            r = QT5[c.ma]
            assert r["vi_tri"] == f"tr.pdf {c.trang}" and r["khoa_tra"] == c.khoa and c.loi in r["noi_dung"]
            assert r["trang_thai"] == "Có vị trí (khóa khớp máy); đã đối chiếu ảnh 09/11/2026"


def test_b1_chu_theo_anh():
    """Chỗ ảnh khác OCR / bản chép ichingtrilogy; chữ in mờ ghi □."""
    t = {d.ma: d for d in BANG_35}
    assert "行诛" in t["L5-CS-M-景"].chu and "惊惑" in t["L5-CS-M-惊"].chu and "报怨" in t["L5-CS-T-冲"].chu
    assert "其音为徵" in t["L5-LT-T-英"].chu and "为修錬" in t["L5-LT-T-柱"].chu and "谷鳖、獬牛" in t["L5-LT-TH-符"].chu
    assert "其数一与二（六）" in t["L5-LT-TH-天"].chu and "股肱" in t["L5-LT-Q-巽"].chu
    zk = {c.ma: c for c in ZK.cau}
    assert "寅卯巳未" in zk["DT-ZK-柱-主"].loi and "寅卯巳午" in zk["DT-ZK-柱-主"].ghi_chu and "1893" in zk["DT-ZK-柱-主"].ghi_chu
    # L5c lượt 5 (anh Dũng duyệt 09/11/2026): 芮 「为士」 theo ảnh; 6 chữ in mờ theo bản khắc 1893; không còn □ ở quyển 35
    assert t["L5-LT-T-芮"].chu.startswith("为士、为教师") and "鋩锐" in t["L5-LT-C-辛"].chu
    assert "为镬" in t["L5-LT-Z-巳"].chu and "梦寐" in t["L5-LT-Z-巳"].chu
    assert not [d.ma for d in BANG_35 if "□" in d.chu]
    assert "为客" in zk["DT-ZK-冲-客"].loi and "利为客" not in zk["DT-ZK-冲-客"].loi and "利" in zk["DT-ZK-冲-客"].ghi_chu
    assert zk["DT-ZK-辅-客"].loi.endswith("（冲：亥子寅卯月日加二五八宫为客）")
    assert zk["DT-ZK-心-客"].loi.endswith("（柱：四季申酉月日加三四宫，利为客）")


# ---- B6: tra bảng theo bảng duyệt ----
@pytest.mark.parametrize("mon", list(NEN_DAU))
def test_tra_bat_mon_chu_su(mon):
    d = tra_loai_than("门主事", mon)
    assert d.ma == f"L5-CS-M-{mon}" and d.nen[0] == NEN_DAU[mon] and d.khong_nen == KHONG_NEN.get(mon, ())
    assert ("余俱不宜" in d.ghi_chu) == (mon in "杜景")


@pytest.mark.parametrize("sao", list(BAC_DAU))
def test_tra_cuu_tinh_chu_su(sao):
    d = tra_loai_than("星主事", sao)
    assert d.ma == f"L5-CS-T-{sao}" and d.ghi_chu.startswith(BAC_DAU[sao] + "星") and d.nen
    assert bool(d.khong_nen) == (sao in "蓬任冲英柱")


@pytest.mark.parametrize("cung, q", list(QUAI.items()))
def test_tra_quai_theo_ten_va_cung(cung, q):
    assert tra_loai_than("卦", q).ma == tra_loai_than("卦", cung).ma == tra_loai_than("卦", str(cung)).ma == f"L5-LT-Q-{q}"


@pytest.mark.parametrize("ten, chu", [("值符", "符"), ("螣蛇", "蛇"), ("腾蛇", "蛇"), ("太阴", "阴"), ("六合", "合"),
                                      ("白虎", "白"), ("玄武", "元"), ("九地", "地"), ("九天", "天")])
def test_tra_than_ten_day_du(ten, chu):
    assert tra_loai_than("神", ten).ma == tra_loai_than("神", chu).ma == f"L5-LT-TH-{chu}"


def test_tra_can_chi_sao():
    assert [tra_loai_than("干", c).ma for c in "甲乙丙丁戊己庚辛壬癸"] == [f"L5-LT-C-{c}" for c in "甲乙丙丁戊己庚辛壬癸"]
    assert [tra_loai_than("支", c).ma for c in "子丑寅卯辰巳午未申酉戌亥"] == \
        [f"L5-LT-Z-{c}" for c in "子丑寅卯辰巳午未申酉戌亥"]
    assert [tra_loai_than("星", s).ma for s in "蓬芮冲辅禽心柱任英"] == [f"L5-LT-T-{s}" for s in "蓬芮冲辅禽心柱任英"]


@pytest.mark.parametrize("phep, yt", [("门主事", "中"), ("卦", 5), ("卦", "5"), ("神", "朱"), ("神", "勾陈"), ("干", "子"),
                                      ("支", "甲"), ("星", "禽芮"), ("八门克应", "乾"), ("演卦", "乾")])
def test_khong_co_trong_sach_thi_chua_co_nguon(phep, yt):
    with pytest.raises(ChuaCoNguon):
        tra_loai_than(phep, yt)


# ---- B6 / B2: câu có điều kiện tính tay trên 1.080 bàn ----
@pytest.mark.slow
def test_yq_zk_khop_tinh_tay_1080():
    """Mọi câu DT-YQ (hướng huong_cua) và DT-ZK áp đúng tập tính tay theo bảng duyệt, trên cả 1.080 bàn."""
    lech = []
    for i, ap in quet():
        b = lap_ban(*TAT_CA_BAN[i])
        mong = _yq_tay(i, b) | _zk_tay(i, b)
        if set(ap) != mong:
            lech.append((i, sorted(set(ap) ^ mong)))
    assert not lech, lech[:5]


@pytest.mark.slow
def test_b2_moi_cau_co_ban_that():
    """Mỗi câu có ít nhất 1 bàn thật áp (một bộ trụ, một hướng mỗi bàn); 利主 / 利客 của cùng sao không cùng áp."""
    dem = {c.ma: 0 for m in (YQ, ZK) for c in m.cau}
    for _, ap in quet():
        for ma in ap:
            dem[ma] += 1
        for sao in ZK_DUYET:
            assert not {f"DT-ZK-{sao}-主", f"DT-ZK-{sao}-客"} <= ap
    assert all(v > 0 for v in dem.values()), {k: v for k, v in dem.items() if not v}


def test_b6_thang_hoac_ngay_va_khong_huong():
    """「月日」 = tháng hoặc ngày: một trong hai đủ; DT-YQ không nhập hướng → không xét được; DT-ZK không cần hướng."""
    c = next(c for c in ZK.cau if c.ma == "DT-ZK-蓬-主")
    for i, k in enumerate(TAT_CA_BAN):
        b = lap_ban(*k)
        p = next(p for p in range(1, 10) if b[p].thien_sao == "蓬")
        if p in (2, 5, 8):
            break
    nc = _nc(i, b, None)
    for thang, ngay, ap in (("甲辰", "甲子", True), ("甲子", "丙戌", True), ("甲子", "甲子", False)):
        nc.thang, nc.ngay = thang, ngay
        assert (xet_cau(nc, c, ZK.vai)[0] == "ap") is ap, (thang, ngay)
    assert all(xet_cau(nc, c, YQ.vai)[0] == "chua_xet" for c in YQ.cau)


# ---- B3: phủ 1.080 bàn cho bảng tra ----
def test_phu_1080_ban_bang_tra():
    """Mọi môn (trừ 中), sao, tướng 阳将, cung ≠ 5, can (thiên, địa), chi trụ có trên 1.080 bàn đều tra được."""
    for i, k in enumerate(TAT_CA_BAN):
        b = lap_ban(*k)
        for p in range(1, 10):
            o = b[p]
            if o.mon != "中":
                tra_loai_than("门主事", o.mon)
            tra_loai_than("星主事", o.thien_sao)
            tra_loai_than("星", o.thien_sao)
            if p != 5:
                tra_loai_than("卦", p)
            for c in filter(None, (o.thien_can, o.dia_can)):
                tra_loai_than("干", c)
        for t, _ in duong_tuong(b).values():
            tra_loai_than("神", t)
        for tru in tru_cua(i):
            tra_loai_than("支", tru[1])


# ---- Hợp đồng đầu ra ----
def test_json_bang_tra():
    j = json.loads(json.dumps(bang_loai_than_json(), ensure_ascii=False))
    assert len(j) == 64 and [x["ma"] for x in j] == [d.ma for d in BANG_35]
    for x, d in zip(j, BANG_35):
        n = x["nguon"]
        assert n["sach"] == "CQ" and n["tr_pdf"] == str(d.trang) and n["tr_in"] == str(d.trang - 15)
        assert "không gắn vào bàn" in n["trang_thai"] and x["nen"] == list(d.nen)

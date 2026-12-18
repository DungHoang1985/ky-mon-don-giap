# -*- coding: utf-8 -*-
"""L4 Minh Pháp phần 1 (lượt L4a): 正格, 輔格 theo MP-LD thiên 4–5.

Đáp án chép từ sách (lời chú MP-LD tr.pdf 13–16, bảng tr.17 trong du-lieu-kiem-thu/MP_bang_chinh_cach_tr17.csv, 25 cách 輔格
trong MP_bang_phu_cach.csv) và lời người giảng MP-TXL (MP_dap_an.csv), không lấy từ mã.
"""
import re
from functools import lru_cache
from pathlib import Path

import pytest

from conftest import doc_csv
from kmdg import l4_minh_phap as L4
from kmdg.bien_the import ThamSo
from kmdg.co_so import CAN, LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban as lap_chuyen_ban
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_minh_phap import trang_thai
from kmdg.loi import ToHopCam
from kmdg.nguon_quy_tac import NGUON_QUY_TAC

GOC = Path(__file__).resolve().parents[2]
QUY_TAC = GOC / "quy-tac"
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]


def ten(t, d):
    return {x[0] for x in L4.chinh_cach(t, d)}


# ---------------------------------------------------------------- bảng quy tắc
def test_ma_l4m_trong_bang_va_trong_ma():
    bang = {r["ma"] for r in doc_csv("quy_tac_L4.csv", QUY_TAC) if r["ma"].startswith("L4M-")}
    ma = set(re.findall(r"L4M-[A-Z]{2}-\d{2}", Path(L4.__file__).read_text(encoding="utf-8")))
    assert len(bang) == 36 and bang == ma  # 25 dòng L4a + 11 dòng L4b (奇格, 遁 / 道 / 诈 / 假, 遍干, 周游)
    assert all(m in NGUON_QUY_TAC for m in bang)


# ---------------------------------------------------------------- 正格: lời chú MP-LD tr.pdf 13–16 (mỗi cặp "thiên địa")
CHU_CHINH_CACH = {
    "进茹": "戊己 庚辛 壬癸 乙丙 丁戊", "退茹": "辛庚 己戊 乙甲 丁丙",
    "前间": "乙丁 壬甲 庚壬 癸乙", "后间": "丁乙 甲壬 壬庚 庚戊",
    "上合": "乙庚 甲己 丙辛 丁壬", "下合": "庚乙 壬丁 癸戊 辛丙",
    "合土": "甲己 己甲", "合金": "乙庚 庚乙", "合水": "丙辛 辛丙", "合木": "丁壬 壬丁", "合火": "戊癸 癸戊",
    "正冲": "甲庚 乙辛 丙壬 丁癸", "背冲": "庚甲 辛乙 壬丙 癸丁",
    "金冲": "庚甲 辛乙", "木冲": "甲庚 乙辛", "火冲": "丙壬 丁癸", "水冲": "壬丙 癸丁",
    "支破": "庚癸 癸庚 壬己 己壬 戊辛 辛戊",
    "耗气": "丙戊 戊庚 庚壬 壬甲 甲丙", "夺权": "乙丁 丁己 己辛 辛癸 癸乙", "交阴": "丙己 戊辛 甲丁 壬乙 庚癸",
    "交阳": "丁戊 己庚 乙丙 辛壬 癸甲", "得母": "庚己 戊丁 壬辛 丙乙 甲癸", "获父": "己丙 辛戊 癸庚 乙壬 丁甲",
    "乘权": "庚戊 戊丙 丙甲 甲壬 壬庚", "倚势": "丁乙 乙癸 癸辛 辛己 己丁",
    "外侵": "庚乙", "内侵": "乙庚", "外害": "乙戊", "内害": "丙癸", "外制": "丙庚", "内制": "庚丙",
    "外乱": "乙己 丁辛 己癸 辛乙 癸丁", "内乱": "己乙 乙辛 辛丁 丁癸 癸己",
}
# 正冲 「甲与庚，乙与辛…」 chú không ghi chiều; câu ca 「正冲庚上忽加甲」 (thiên 甲 trên 庚), 背冲 「甲上庚相见」, 【按】 正冲 下克上


@pytest.mark.parametrize("ten_cach", list(CHU_CHINH_CACH))
def test_chinh_cach_theo_loi_chu(ten_cach):
    for cap in CHU_CHINH_CACH[ten_cach].split():
        assert ten_cach in ten(*cap), cap


def test_chinh_cach_ca_co_y_sai():
    assert "外侵" not in ten("乙", "庚") and "内侵" not in ten("庚", "乙")
    assert "进茹" not in ten("己", "戊") and not ten("戊", "戊") & {"进茹", "退茹", "前间", "后间"}
    with pytest.raises(ValueError):
        L4.chinh_cach("子", "戊")


def test_moi_cap_khac_hanh_co_dung_mot_ten_sinh_khac():
    ds = {"耗气", "夺权", "交阴", "交阳", "得母", "获父", "乘权", "倚势", "外侵", "外害", "外制", "外乱", "内侵", "内害", "内制", "内乱"}
    for t in CAN:
        for d in CAN:
            n = len(ten(t, d) & ds)
            assert n == (0 if L4.HANH_CAN[t] == L4.HANH_CAN[d] else 1), (t, d)


TEN_BANG = {"承权": "乘权", "上合下": "上合", "下合上": "下合"}


def test_bang_tr17():
    """31 ô bảng 「奇门遁甲鸣法正格」: tên của ô có trong các tên máy; ô thiên 乙 / địa 庚 「外侵」 là lỗi người biên (câu ca 「庚上加乙内侵局」)."""
    lech = []
    for r in doc_csv("MP_bang_chinh_cach_tr17.csv"):
        t, d, x = r["can_thien"], r["can_dia"], TEN_BANG.get(r["ten"], r["ten"])
        if x not in ten(t, d):
            lech.append((t, d, x))
    assert lech == [("乙", "庚", "外侵")]
    assert "内侵" in ten("乙", "庚")


# ---------------------------------------------------------------- 輔格: 25 cách (MP-LD tr.pdf 18–19)
@pytest.mark.parametrize("r", doc_csv("MP_bang_phu_cach.csv"), ids=lambda r: r["ten_chu"])
def test_phu_cach_25(r):
    cung = [int(c) for c in r["cung_chu"]]
    if r["ten_chu"] == "扬威":
        cung = [2, 5, 8]  # R2: câu ca 「庚辛八二游巡五」 (QUYET_DINH E3)
    a, b = r["cap"]
    for p in cung:
        for t, d in ((a, b), (b, a)):
            ds = L4.phu_cach(t, d, p)
            assert [x[0] for x in ds] == [r["ten_chu"]], (t, d, p)
            if r["ten_bang_tr20"] != r["ten_chu"]:
                assert r["ten_bang_tr20"] in ds[0][2]
    for p in set(range(1, 10)) - set(cung):
        assert r["ten_chu"] not in [x[0] for x in L4.phu_cach(a, b, p)]


def test_phu_cach_ca_co_y_sai():
    assert L4.phu_cach("戊", "戊", 5) == [] and L4.phu_cach("乙", "丙", 9) == [] and L4.phu_cach("甲", "丙", 3) == []


# ---------------------------------------------------------------- 六親 (MP-LD tr.pdf 21, lời chú)
@pytest.mark.parametrize("can, lt", [("庚", "妻财"), ("辛", "妻财"), ("丙", "兄弟"), ("戊", "子孙"), ("己", "子孙"), ("甲", "父母"),
                                     ("乙", "父母"), ("壬", "官鬼"), ("癸", "官鬼")])
def test_luc_than_theo_loi_chu(can, lt):
    """「假如时干属丁火，庚辛宫即财也，于丙丁宫为兄弟，戊己宫即子孙，甲乙宫乃父母，壬癸宫为官鬼也」."""
    assert L4.luc_than("丁", can) == lt


@pytest.mark.parametrize("gio, can, ds", [("丁", "甲", ["父健"]), ("丁", "乙", ["父健", "母顺"]), ("丁", "丙", ["兄夺"]),
                                          ("丙", "丁", ["弟争"]), ("丙", "己", ["子孙作", "子任"]), ("丙", "戊", ["子孙作"]),
                                          ("丙", "癸", ["官扰"]), ("丙", "壬", ["鬼缠"]), ("丁", "壬", ["鬼缠"]),
                                          ("丁", "庚", ["妻动"]), ("丁", "辛", ["妻动"])])
def test_ten_luc_than_cach_theo_loi_chu(gio, can, ds):
    """Lời chú MP-LD tr.pdf 21: 父健 「甲乙木宫旺」, 母顺 「乙木宫旺」, 兄夺 「丁时干，丙火宫旺」, 弟争 「时干丙，丁火旺」, 子任 「时干丙火，
    而己土宫旺」, 子孙作 「时干丙火，戊己土宫旺」, 官扰 「时干丙火，而癸水宫旺」, 鬼缠 「丙丁时干，如壬水宫旺」, 妻动 「内人旺」."""
    assert L4.ten_luc_than_cach(gio, can) == ds


# ---------------------------------------------------------------- cả bàn
@lru_cache(maxsize=None)
def ban(k):
    return lap_ban(*k)


@lru_cache(maxsize=None)
def cc(k, nien_menh=None, giap_dia=True):
    return L4.cach_cuc(trang_thai(ban(k), nien_menh=nien_menh), giap_dia=giap_dia)


def test_chan_c6_c2():
    with pytest.raises(ToHopCam):
        L4.cach_cuc(ban(("阳", 1, "甲子")))
    with pytest.raises(ToHopCam):
        trang_thai(lap_chuyen_ban("阳", 1, "甲子"))


def test_moi_cach_co_nguon_va_nhom():
    for k in TAT_CA_BAN[::37]:
        for c in cc(k, "甲寅").tat_ca():
            if c.nhom not in ("正格", "輔格", "旺动", "六亲", "反伏", "门宫"):
                continue  # nhóm L4b: tests/test_l4b_minh_phap.py
            assert c.quy_tac.startswith("L4M-") and c.nguon.startswith("MP-TXL " if c.quy_tac == "L4M-MC-02" else "MP-LD ")


@pytest.mark.slow
def test_so_ban_moi_cach_1080():
    """Số bàn có mỗi cách (khóa số đo bao-cao/luot-l4a-minh-phap/do_l4a.txt), bất biến 1.080 bàn."""
    from collections import Counter
    n = Counter()
    for k in TAT_CA_BAN:
        n.update({c.ten for c in cc(k).tat_ca() if c.nhom in ("正格", "輔格")})
    assert (n["支破"], n["炎上"], n["扬威"], n["失光"], n["合土"], n["前间"], n["内制"]) == (216, 24, 72, 72, 0, 432, 216)
    # 合土 (甲己) chỉ có khi năm sinh Giáp: giờ Giáp thì nghi tuần thủ cùng cung trên hai bàn → 甲加甲 (QUYET_DINH E2)
    assert not n.keys() & {"曲直", "胎息", "兴创", "罹伐", "焚林"}  # 甲乙 chỉ khi năm sinh Giáp (giờ Giáp: thiên, địa cùng cung)
    # 支破 của L4 = 支破 của L3 trên cùng bàn
    for k in TAT_CA_BAN[::7]:
        tt = trang_thai(ban(k))
        for p in range(1, 10):
            assert tt.co(p, "支破") == cc(k).co(p, "支破")


def test_vuong_dong_phuc_phan_lay_nguyen_tu_l3():
    """旺動, phục / phản ngâm, môn – cung của L4 = đúng các trạng thái L3 (L4 không tính lại)."""
    loai = {"旺动": ("旺动", None), "伏吟": ("伏吟格", "L3M-VS-04"), "反吟": ("反吟格", "L3M-VS-04")}
    for k in TAT_CA_BAN[::13]:
        tt, x = trang_thai(ban(k)), cc(k)
        for p in range(1, 10):
            for ten3, (ten4, ma) in loai.items():
                l3 = {s.doi_tuong for s in tt[p] if s.ten == ten3 and (ma is None or s.quy_tac == ma)}
                l4 = {c.doi_tuong for c in x[p] if c.ten == ten4}
                assert l3 == l4, (k, p, ten3)


def test_luc_than_cach_khong_xet_cung_can_gio():
    for k in TAT_CA_BAN[::11]:
        x = cc(k)
        cg = x.trang_thai.cung_ten["时干"]
        assert x.luc_than[cg] == "" and not any(c.nhom == "六亲" for c in x[cg])
        assert all(x.luc_than[p] for p in range(1, 10) if p != cg)


def test_mon_cung_vi_du_mp_ld():
    """MP-LD tr.pdf 22: 「被迫开门加震地」, 「受制休加八五二」, 「交和原来伤加九」."""
    thay = {("开", 3): "被迫格", ("休", 2): "受制格", ("休", 5): "受制格", ("休", 8): "受制格", ("伤", 9): "交和格"}
    gap = set()
    for k in TAT_CA_BAN[::7]:
        x = cc(k)
        for p in range(1, 10):
            m = ban(k)[p].mon
            if (m, p) in thay:
                gap.add((m, p))
                assert any(c.ten == thay[(m, p)] and c.doi_tuong == f"mon:{m}" for c in x[p]), (k, m, p)
    assert gap == set(thay)


def test_giap_gio_giap_khong_cap_lai():
    """Giờ Giáp: nghi tuần thủ cùng cung trên hai bàn → 甲加甲, không có 甲加戊 / 戊加甲 (QUYET_DINH E2)."""
    for k in (("阳", 1, "甲子"), ("阴", 4, "甲午")):
        cap = {(t, d) for ds in L4.cap_can(trang_thai(ban(k))).values() for t, d, _ in ds}
        nghi = ban(k).cuc.nghi
        assert ("甲", "甲") in cap and not cap & {("甲", nghi), (nghi, "甲")}, k


def test_giap_an_dia_ban():
    """R1 (QUYET_DINH E2): năm sinh Giáp → 甲 thay nghi tuần thủ của năm trên cả thiên bàn và địa bàn (「丙加甲，非丙加戊」)."""
    k = ("阳", 1, "丙寅")
    a, b = cc(k, "甲子", giap_dia=False), cc(k, "甲子", giap_dia=True)
    p_dia = next(p for p in range(1, 10) if ban(k)[p].dia_can == "戊")
    assert any(c.doi_tuong.endswith("dia_can:甲") for c in b[p_dia]) and not any(
        c.doi_tuong.endswith("dia_can:甲") for c in a[p_dia])


# ---------------------------------------------------------------- bàn ví dụ MP-TXL (lời người giảng, MP_dap_an.csv)
BAN_VD = {b["ma"]: b for b in doc_csv("MP_ban_vi_du.csv")}


@lru_cache(maxsize=None)
def cc_vd(ma):
    b = BAN_VD[ma]
    ts = ThamSo(V21="b", **PHEP[b["phep"]])  # người giảng dùng cửu thần theo độn (QUYET_DINH E1)
    bmp = lap_ban_minh_phap(b["don"], int(b["cuc"]), b["gio"], ts)
    nm = b["nam_menh"] if b["nam_menh"] in LUC_THAP else None
    return L4.cach_cuc(trang_thai(bmp.ban, nien_menh=nm))


TEN_NGUOI_GIANG = {"宫制": {"受制格"}, "迫制": {"被迫格"}, "和义": {"交和格", "结义格"}, "伏吟": {"伏吟格"}}


def _dap_an(loai):
    return [r for r in doc_csv("MP_dap_an.csv") if r["loai"] == loai and r["danh_cho"] == "chung"]


@pytest.mark.parametrize("r", _dap_an("mon_cung"), ids=lambda r: r["ma"])
def test_mon_cung_nguoi_giang(r):
    k = cc_vd(r["ban"])
    p = int(r["cung"])
    x = r["ket_luan"].split(";")[0].strip()
    co = {c.ten for c in k[p] if c.nhom in ("门宫", "反伏") and c.doi_tuong.startswith("mon:")}
    if r["doi_tuong"] == "年命宫":  # MP-DA-016: 年命 甲寅 ở cung 戊 (V48 b, chốt 07/12/2026), người giảng chỉ cung 9
        assert k.trang_thai.cung_ten["年命"] == p, r["ma"]
    if x == "交和":  # MP-TXL-51 惊门 ở 8 (cung sinh môn): người giảng gọi 交和, MP-LD gọi 结义 — lệch có tên (QUYET_DINH E6)
        assert co == {"结义格"}
        return
    assert co & TEN_NGUOI_GIANG[x], (r["ma"], co)


def test_cach_nguoi_giang():
    assert cc_vd("MP-TXL-18").co(9, "前间")                                          # MP-DA-018
    assert all(any(c.ten == "伏吟格" and c.doi_tuong.startswith("can:") for c in cc_vd("MP-TXL-50")[p])
               for p in range(1, 10))                                                # MP-DA-033 满盘伏吟
    k = cc_vd("MP-TXL-50")
    # MP-DA-036, 037: người giảng gọi 六合 ở 4, 玄武 ở 1 là 旺动格 trên bàn 满盘伏吟; chú gốc MP-LD tr.pdf 20 「若见天篷，则伏吟，
    # 不为旺动，其玄武、伤杜、壬癸值此亦然」 → phục ngâm thì không 旺動 (L3M-VS-01): lệch có tên, máy theo sách chủ đạo
    assert not any(c.ten == "旺动" and c.doi_tuong in ("than:合", "than:元") for p in (4, 1) for c in k[p])
    assert k.co(4, "伏吟格") and k.co(1, "伏吟格")
    assert k.co(3, "击刑") and k.co(3, "干空")                                          # MP-DA-038 戊 乘空 + 击刑
    assert any(c.ten == "旺动" and c.doi_tuong == "sao:英" for c in cc_vd("MP-TXL-100")[3])  # MP-DA-066

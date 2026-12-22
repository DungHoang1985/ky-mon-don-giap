# -*- coding: utf-8 -*-
"""L2 Minh Pháp: 9 bàn ví dụ MP-TXL (du-lieu-kiem-thu/MP_ban_vi_du*.csv, chép từ ảnh 06/12/2026) so với máy.

Hai phép lập bàn trong MP-TXL (tr.pdf 3, 14–17):
- 鸣法起局: sao và môn luôn thuận (tr.pdf 10 「不管是阳遁还是阴遁，都是顺行排布」) = máy Phi Bàn mặc định (`lap_ban`).
- 括囊起局: thêm ám can chi thiên / nhân bàn và 暗值使; sao, môn 「阳顺阴逆」 (tr.pdf 14); 明使 阳顺阴逆, 暗使 阳逆阴顺, 暗使 lấy
  ở cung đối xung cung tuần thủ (tr.pdf 16–17). Mô hình tham chiếu `quat_nang` viết theo lời giảng chấm đủ 13 yếu tố; từ lượt 0c
  (06/12/2026) máy có phép này (kmdg/l2_minh_phap.py, V19 b + V24 b + V47 b): máy khớp sách 7 / 7 bàn và khớp mô hình trên
  1.080 bàn. Máy mặc định (鸣法) vẫn lệch bàn 括囊 âm độn ở sao / 明使 (V19 b, có tên).
"""
import pytest

from conftest import doc_csv
from kmdg.bien_the import ThamSo
from kmdg.co_so import CUU_THAN, MON_9, SAO, TAM_KY_LUC_NGHI, buoc, chieu
from kmdg.l1_cuc import dia_ban, tham_so_cuc
from kmdg.l2_minh_phap import THAM_SO_QUAT_NANG, lap_ban_minh_phap
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_minh_phap import am_can_chi

BAN = {b["ma"]: b for b in doc_csv("MP_ban_vi_du.csv")}
O = {}
for r in doc_csv("MP_ban_vi_du_o.csv"):
    O.setdefault(r["ma"], {})[int(r["cung"])] = r
DOI = {"雀": "朱", "玄": "元", "虎": "白", "黄": "中"}  # tên trong MP-TXL → tên trong máy
CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
# Tr.55: sách ghi 「辛丁酉」; sao, can, môn theo 甲辰旬 (丁未) nhưng ám can chi gọi tên theo 甲午旬 (丁酉), đặt từ cung tuần thủ 甲辰.
GIO_TEN_AM = {"MP-TXL-55": "丁酉"}
LOI = ["sao", "than_thien", "can_thien", "minh_su", "than_dia", "can_dia"]


def chuan(s: str) -> str:
    return "".join(DOI.get(ch, ch) for ch in s)


def tuan_9(gio: str) -> list[str]:
    """9 can chi đầu của tuần chứa giờ (甲… đến 壬…), dùng cho ám can chi."""
    i = next(k for k in range(60) if CAN[k % 10] + CHI[k % 12] == gio)
    g = i - i % 10
    return [CAN[(g + j) % 10] + CHI[(g + j) % 12] for j in range(9)]


def quat_nang(don: str, cuc: int, gio: str, gio_ten: str = "") -> dict[int, dict]:
    """Mô hình tham chiếu phép 括囊 theo lời giảng MP-TXL tr.pdf 14–17 (chỉ dùng trong test).
    gio_ten: giờ dùng để gọi tên ám can chi khi sách ghi khác giờ lập bàn (tr.55)."""
    c = chieu(don)
    dia = dia_ban(don, cuc)
    s = tham_so_cuc(don, cuc, gio).cung_tuan_thu
    # can giờ trên địa bàn; giờ Giáp (không có trong 9 bàn) lấy nghi tuần thủ (V13 a, MP-LD tr.3, 22) → h = s
    h = {v: p for p, v in dia.items()}[gio[0]] if gio[0] != "甲" else s
    k = CAN.index(gio[0])  # số bước từ đầu tuần tới giờ
    t9 = tuan_9(gio_ten or gio)
    r = {p: {} for p in range(1, 10)}
    minh = buoc(s, c * k)  # 明使: từ cung tuần thủ, 阳顺阴逆 tới giờ
    s2 = 10 - s if s != 5 else 5  # 暗使: cung đối xung là "cung tuần thủ" của 暗使 (tr.pdf 16)
    am = buoc(s2, -c * k)  # 暗使: 阳逆阴顺
    for j in range(9):
        # địa bàn: thần và ám can chi từ cung tuần thủ theo độn
        r[buoc(s, c * j)].update(than_dia=CUU_THAN[don][j], am_dia=t9[j])
        # thiên bàn: sao, thần, can, ám can chi từ cung can giờ theo độn (sao theo thứ tự số cung gốc, tr.pdf 15)
        r[buoc(h, c * j)].update(sao=SAO[buoc(s, j) - 1], than_thien=CUU_THAN[don][j], can_thien=dia[buoc(s, c * j)],
                                 am_thien=t9[j])
        # nhân bàn: 明使 mang ám can chi nhân bàn; 9 môn theo thứ tự số cung gốc
        r[buoc(minh, c * j)].update(minh_su=MON_9[buoc(s, j) - 1], am_nhan=t9[j])
        r[buoc(am, -c * j)].update(am_su=MON_9[buoc(s2, j) - 1])
    for p in r:
        r[p]["can_dia"] = dia[p]
    return r


def sach(ma: str, p: int) -> dict:
    return {k: chuan(v) for k, v in O[ma][p].items() if k not in ("ma", "cung", "chu_in") and v}


def may(b: dict) -> dict[int, dict]:
    ban = lap_ban(b["don"], int(b["cuc"]), b["gio"])
    return {p: dict(sao=ban[p].thien_sao, than_thien=ban[p].thien_than, can_thien=ban[p].thien_can, minh_su=ban[p].mon,
                    than_dia=ban[p].dia_than, can_dia=ban[p].dia_can, am_dia=ban[p].am_can) for p in range(1, 10)}


def lech(a: dict[int, dict], ma: str, truong) -> list[str]:
    """Các ô (cung, trường) mà sách khác a."""
    out = []
    for p in range(1, 10):
        s = sach(ma, p)
        for k in truong:
            gt = a[p][k][0] if k == "am_dia" else a[p][k]  # máy chỉ có ám can (không có chi)
            sv = s[k][0] if k == "am_dia" else s[k]
            if sv != gt:
                out.append(f"{p}:{k} sách {sv} máy {gt}")
    return out


def test_du_lieu_du():
    assert len(BAN) == 9
    for ma, b in BAN.items():
        assert set(O[ma]) == set(range(1, 10)), ma
        for p in range(1, 10):
            s = O[ma][p]
            for k in LOI + ["am_dia"]:
                assert s[k], (ma, p, k)
            if b["phep"] == "括囊":
                for k in ("am_thien", "am_su", "am_nhan"):
                    assert s[k], (ma, p, k)
    assert sum(b["danh_cho"] == "luot5" for b in BAN.values()) >= 3


@pytest.mark.parametrize("ma", [m for m, b in BAN.items() if b["phep"] == "鸣法"])
def test_minh_phap_khop_may(ma):
    assert lech(may(BAN[ma]), ma, LOI + ["am_dia"]) == []


@pytest.mark.parametrize("ma", [m for m, b in BAN.items() if b["phep"] == "括囊"])
def test_quat_nang_khop_mo_hinh(ma):
    """Đủ 13 yếu tố (trừ ám can chi khớp nguyên can chi) của bàn 括囊 khớp mô hình theo lời giảng."""
    b = BAN[ma]
    m = quat_nang(b["don"], int(b["cuc"]), b["gio"], GIO_TEN_AM.get(ma, ""))
    truong = LOI + ["am_thien", "am_su", "am_nhan"]
    assert lech(m, ma, truong) == []
    assert all(sach(ma, p)["am_dia"] == m[p]["am_dia"] for p in range(1, 10))


@pytest.mark.parametrize("ma", [m for m, b in BAN.items() if b["phep"] == "括囊"])
def test_quat_nang_loi_so_may(ma):
    """Trường lõi so với máy MẶC ĐỊNH (鸣法): dương độn khớp hết; âm độn lệch đúng ở sao và 明使 (V19 b). Máy với tham số
    括囊 thì khớp hết: test_may_quat_nang_khop_sach."""
    b = BAN[ma]
    sai = lech(may(b), ma, LOI + ["am_dia"])
    if b["don"] == "阳":
        assert sai == []
    else:
        assert "V19 b" in b["lech_da_biet"]
        assert {x.split()[0].split(":")[1] for x in sai} <= {"sao", "minh_su"}
        assert any(":sao" in x for x in sai)


# --- Máy với phép 括囊 (lượt 0c, 06/12/2026: kmdg/l2_minh_phap.py, V19 b + V24 b + V47 b) ---
QN = ThamSo(**THAM_SO_QUAT_NANG)
TRUONG_13 = LOI + ["am_thien", "am_su", "am_nhan"]


def may_qn(b: dict, tham_so: ThamSo = QN) -> dict[int, dict]:
    """Bàn máy theo phép 括囊: trường lõi + lớp ám 括囊 (ám can chi địa / thiên / nhân bàn, 暗值使). Không có lớp ám (V47 a)
    thì ám địa lấy ám can chi MP-LD của L3 (L2-YT-13), can chi đầu ô."""
    bm = lap_ban_minh_phap(b["don"], int(b["cuc"]), b["gio"], tham_so)
    ban, q, am = bm.ban, bm.quat_nang, am_can_chi(bm.ban)
    ra = {p: dict(sao=ban[p].thien_sao, than_thien=ban[p].thien_than, can_thien=ban[p].thien_can, minh_su=ban[p].mon,
                  than_dia=ban[p].dia_than, can_dia=ban[p].dia_can, am_dia=am[p][0]) for p in range(1, 10)}
    if q:  # V47 b
        for p in ra:
            ra[p].update(am_dia=q.am_dia[p], am_thien=q.am_thien[p], am_nhan=q.am_nhan[p], am_su=q.am_su[p])
    return ra


def doi_ten_am(m: dict[int, dict], ma: str) -> dict[int, dict]:
    """Tr.55: sách gọi tên ám can chi theo 甲午旬 (giờ 「丁酉」 in) dù bàn theo 甲辰旬: đổi tên theo vị trí trong tuần."""
    if ma not in GIO_TEN_AM:
        return m
    t_may, t_sach = tuan_9(BAN[ma]["gio"]), tuan_9(GIO_TEN_AM[ma])
    return {p: {k: (t_sach[t_may.index(v)] if k.startswith("am_") and k != "am_su" else v) for k, v in o.items()}
            for p, o in m.items()}


@pytest.mark.parametrize("ma", [m for m, b in BAN.items() if b["phep"] == "括囊"])
def test_may_quat_nang_khop_sach(ma):
    """Q2: máy với tham số 括囊 khớp sách đủ 13 yếu tố mỗi cung (ám can chi so nguyên can chi)."""
    m = doi_ten_am(may_qn(BAN[ma]), ma)
    assert lech(m, ma, TRUONG_13) == []
    assert all(sach(ma, p)["am_dia"] == m[p]["am_dia"] for p in range(1, 10))


@pytest.mark.parametrize("ma", [m for m, b in BAN.items() if b["phep"] == "括囊" and b["don"] == "阴"])
def test_quat_nang_can_v24_b(ma):
    """Âm độn: máy (V24 b, can bay riêng) khớp can thiên của sách; "can theo sao nghịch" (V19 b + V24 a — máy chặn, QUYET_DINH
    lượt 0c D2) lệch sách và làm kỳ nghi thiên bàn chạy thuận ở âm độn."""
    b = BAN[ma]
    m = may_qn(b)
    assert lech(m, ma, ["can_thien"]) == []
    dia = {p: O[ma][p]["can_dia"] for p in range(1, 10)}
    theo_sao = {p: dict(m[p], can_thien=dia[SAO.index(m[p]["sao"]) + 1]) for p in m}  # sao mang can cung gốc
    assert lech(theo_sao, ma, ["can_thien"])
    s = next(p for p in O[ma] if O[ma][p]["than_dia"] == "符")  # cung tuần thủ
    h = next(p for p in m if m[p]["can_thien"] == dia[s])  # nghi tuần thủ trên thiên bàn (cung Trực Phù)
    thu_tu = list(TAM_KY_LUC_NGHI[TAM_KY_LUC_NGHI.index(dia[s]):] + TAM_KY_LUC_NGHI[:TAM_KY_LUC_NGHI.index(dia[s])])
    assert [m[buoc(h, -j)]["can_thien"] for j in range(9)] == thu_tu  # sách: kỳ nghi theo độn (âm: nghịch)
    assert [theo_sao[buoc(h, j)]["can_thien"] for j in range(9)] == thu_tu  # can theo sao: kỳ nghi chạy thuận


def test_ca_co_y_sai_may_quat_nang():
    """Ca cố ý sai: lật chiều 暗值使 của máy, hoặc dùng máy mặc định (鸣法) cho bàn âm độn → phải lệch sách."""
    b = BAN["MP-TXL-51"]
    m = may_qn(b)
    m[1]["am_su"], m[2]["am_su"] = m[2]["am_su"], m[1]["am_su"]
    assert len(lech(m, "MP-TXL-51", ["am_su"])) == 2
    assert lech(may(b), "MP-TXL-51", ["sao", "minh_su"])


# Hai bàn 括囊 ở MP-TXL tr.pdf 33, 34 (Nguyệt gia 1879 辛未 阳 5, Niên gia 1645 乙酉 阴 8 — ngoài phạm vi bản 1 về tầng thời
# gian, nhưng bày bàn đúng như Thời gia: dùng làm ca thử phép bày). Đối ảnh từng ô 06/12/2026 (lượt 0c). Mỗi ô: sao / can
# thiên, thần thiên, ám thiên / 明使, 暗使, ám nhân / can địa, thần địa, ám địa. Tr.33: tuần thủ ở Trung 5, 「明使黄门，暗使黄门」
# (tr.pdf 17 câu 3) — 7 bàn kia không có ca này.
BAN_TR33_34 = {
    ("阳", 5, "辛未"): {4: "蓬 癸常己巳 开生乙丑 乙天壬申", 9: "心 己蛇乙丑 死伤庚午 壬勾戊辰", 2: "任 辛合丁卯 杜休壬申 丁雀庚午",
                        3: "英 壬勾戊辰 黄景甲子 丙地辛未", 5: "芮 丁雀庚午 惊惊丙寅 戊符甲子", 7: "辅 乙天壬申 景黄戊辰 庚阴丙寅",
                        8: "禽 戊符甲子 休杜己巳 辛合丁卯", 1: "柱 庚阴丙寅 伤死辛未 癸常己巳", 6: "冲 丙地辛未 生开丁卯 己蛇乙丑"},
    ("阴", 8, "乙酉"): {4: "芮 丙常己丑 惊伤乙酉 壬阴丙戌", 9: "心 庚符甲申 死生己丑 乙玄庚寅", 2: "辅 戊地辛卯 景休丁亥 丁虎戊子",
                        3: "冲 乙玄庚寅 生死丙戌 癸合丁亥", 5: "蓬 丁虎戊子 开杜甲申 辛蛇乙酉", 7: "任 壬阴丙戌 杜开辛卯 己天壬辰",
                        8: "柱 辛蛇乙酉 伤惊庚寅 戊地辛卯", 1: "禽 己天壬辰 休景戊子 丙常己丑", 6: "英 癸合丁亥 黄黄壬辰 庚符甲申"},
}


def _o_tr33(chu: str) -> dict:
    sao, t, n, d = chuan(chu).split()
    return dict(sao=sao, can_thien=t[0], than_thien=t[1], am_thien=t[2:], minh_su=n[0], am_su=n[1], am_nhan=n[2:],
                can_dia=d[0], than_dia=d[1], am_dia=d[2:])


@pytest.mark.parametrize("k", list(BAN_TR33_34), ids=lambda k: "".join(map(str, k)))
def test_may_quat_nang_tr33_34(k):
    """Máy 括囊 khớp 90 / 90 ô của hai bàn tr.33, 34 (10 trường × 9 cung); máy mặc định (鸣法) thì lệch ở tr.34 (âm độn)."""
    don, cuc, gio = k
    m = may_qn(dict(don=don, cuc=cuc, gio=gio))
    sai = [(p, f) for p, chu in BAN_TR33_34[k].items() for f, v in _o_tr33(chu).items() if m[p][f] != v]
    assert sai == []
    m0 = may(dict(don=don, cuc=cuc, gio=gio))
    lech_mac_dinh = [p for p, chu in BAN_TR33_34[k].items() if m0[p]["sao"] != _o_tr33(chu)["sao"]]
    assert bool(lech_mac_dinh) == (don == "阴")


@pytest.mark.slow
def test_may_bang_mo_hinh_1080():
    """Q3: máy 括囊 = mô hình tham chiếu quat_nang (theo lời giảng) trên đủ 1.080 bàn, kể cả giờ Giáp, tuần thủ ở 5, can giờ
    ở 5; mỗi lớp ám 9 can chi / 9 môn khác nhau, đủ 9 cung."""
    so_ban = 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for i in range(60):
                g = CAN[i % 10] + CHI[i % 12]
                m, q = quat_nang(don, cuc, g), may_qn(dict(don=don, cuc=cuc, gio=g))
                for p in range(1, 10):
                    for k in TRUONG_13 + ["am_dia"]:
                        assert q[p][k] == m[p][k], (don, cuc, g, p, k)
                for k in ("am_thien", "am_nhan", "am_su"):
                    assert len({q[p][k] for p in range(1, 10)}) == 9
                so_ban += 1
    assert so_ban == 1080


def test_ca_co_y_sai_bi_bat():
    """Đổi một ô của sách → phép so phải báo lệch (ca cố ý sai phải trượt)."""
    ma = "MP-TXL-10"
    goc = O[ma][5]["can_thien"]
    O[ma][5]["can_thien"] = "乙" if goc != "乙" else "丙"
    try:
        assert lech(may(BAN[ma]), ma, LOI) == [f"5:can_thien sách {O[ma][5]['can_thien']} máy {goc}"]
    finally:
        O[ma][5]["can_thien"] = goc
    b = BAN["MP-TXL-51"]  # mô hình 括囊 đổi chiều 暗使 → phải lệch
    m = quat_nang(b["don"], int(b["cuc"]), b["gio"])
    m[1]["am_su"], m[2]["am_su"] = m[2]["am_su"], m[1]["am_su"]
    assert len(lech(m, "MP-TXL-51", ["am_su"])) == 2


def test_gio_tr55_la_dinh_mui():
    """Sách ghi 「辛丁酉」 nhưng bàn theo 甲辰旬: giờ 丁未 khớp hết trường lõi, 丁酉 thì không."""
    b = dict(BAN["MP-TXL-55"])
    assert lech(may(b), "MP-TXL-55", LOI) == []
    b["gio"] = "丁酉"
    assert len(lech(may(b), "MP-TXL-55", LOI)) >= 9


@pytest.mark.slow
def test_tr82_suy_cuc_gio_duy_nhat():
    """Tr.82 không ghi cục, giờ: trên 1.080 bàn chỉ (阳 9 庚午) khớp mọi trường thiên / địa bàn."""
    khop = []
    for don in "阳阴":
        for cuc in range(1, 10):
            for i in range(60):
                g = CAN[i % 10] + CHI[i % 12]
                if not lech(may(dict(don=don, cuc=cuc, gio=g)), "MP-TXL-82",
                            ["sao", "than_thien", "can_thien", "than_dia", "can_dia"]):
                    khop.append((don, cuc, g))
    assert khop == [("阳", 9, "庚午")]


# --- Đáp án lời người giảng (du-lieu-kiem-thu/MP_dap_an.csv) ---
DAP_AN = doc_csv("MP_dap_an.csv")


def test_dap_an_du_cot_va_tro_dung_ban():
    assert len(DAP_AN) >= 50
    for r in DAP_AN:
        for k in ("ma", "ban", "tr_pdf", "cau_sach", "loai", "doi_tuong", "lop", "danh_cho"):
            assert r[k], (r["ma"], k)
        assert r["ban"] in BAN and r["lop"] == "người giảng"
        assert r["danh_cho"] == BAN[r["ban"]]["danh_cho"], r["ma"]
    assert len({r["ban"] for r in DAP_AN if r["danh_cho"] == "luot5"}) >= 3


def khop_ban(r: dict) -> bool:
    """Phần vị trí của lời giảng (trường + giá trị ở cung) khớp bàn đã số hóa."""
    o = O[r["ban"]][int(r["cung"])]
    return all(o[k].startswith(v) for k, v in zip(r["truong"].split("+"), r["gia_tri"].split("+")))


@pytest.mark.parametrize("r", [r for r in DAP_AN if r["truong"]], ids=lambda r: r["ma"])
def test_dap_an_khop_ban(r):
    assert khop_ban(r)


def test_dap_an_ca_co_y_sai():
    r = dict(next(r for r in DAP_AN if r["ma"] == "MP-DA-001"))  # 年命庚仪周游兑宫
    r["cung"] = "6"
    assert not khop_ban(r)


def test_phuc_ngam_tr50():
    """「此乃伏吟局，满盘伏吟」: can thiên = can địa ở mọi cung."""
    assert all(O["MP-TXL-50"][p]["can_thien"] == O["MP-TXL-50"][p]["can_dia"] for p in range(1, 10))


def test_v21_ban_txl_theo_don():
    """Cả 9 bàn MP-TXL dùng 虎 / 玄 khi và chỉ khi âm độn (V21 b); tr.13, 51, 55 trái V21 (a) 'sau Ngọ' (mặc định MP-LD)."""
    for ma, b in BAN.items():
        than = {O[ma][p][k] for p in range(1, 10) for k in ("than_thien", "than_dia")}
        assert ({"虎", "玄"} <= than) == (b["don"] == "阴") and ({"勾", "雀"} <= than) == (b["don"] == "阳"), ma
    sau_ngo = {ma for ma, b in BAN.items() if b["gio"][1] in "未申酉戌亥"}
    trai_a = {ma for ma, b in BAN.items() if (b["don"] == "阴") != (ma in sau_ngo)}
    assert trai_a == {"MP-TXL-13", "MP-TXL-51", "MP-TXL-55"}

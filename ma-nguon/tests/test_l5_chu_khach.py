# -*- coding: utf-8 -*-
"""L5 chủ–khách — tiêu chí T7 của KE_HOACH_L5_PHI_BAN.md: bảng CK-02, CK-04 đủ ô; vd 11/12 đổi vai thì đổi kết quả;
vd 2, 3, 4, 10, 25 chạy với vai tác giả chọn. Đáp án: CQ_L5_dap_an.csv (loại ck02, ck02b, ck04, ck04b, ck07,
chu_khach, ck05)."""
import pytest
from l5_chung import VD, dong, nc_vd

from kmdg.co_so import CAN
from kmdg.l5_chu_khach import (CK04, KY_NGHI_5, MON_CUNG_5, TEN_KY_NGHI, chu_khach, ck02, ck03, ck04, ck04b_cung,
                               ck05, goi_y_gio, goi_y_phu_su, goi_y_vai)
from kmdg.l5_dung_than import luan_doan, phia_ta_theo_sach
from kmdg.l5_quan_he import quan_he_hanh
from kmdg.loi import ChuaCoNguon

HANH_O = {"客生主": ("土", "金"), "主生客": ("金", "土"), "主客比和": ("土", "土"), "主克客": ("木", "金"),
          "客克主": ("金", "木")}  # (hành khách, hành chủ) cho từng ô


@pytest.mark.parametrize("r", dong("ck02"), ids=lambda r: r["doi_tuong"])
def test_ck02_du_5_o(r):
    lt, _ = ck02(*HANH_O[r["doi_tuong"]])
    assert lt.o == r["doi_tuong"] and lt.loi == r["chu_dung"] and lt.loi_cho == r["dap_an"]


def test_ck02_5_o_khac_nhau():
    assert {ck02(*h)[0].o for h in HANH_O.values()} == set(HANH_O)


@pytest.mark.parametrize("r", dong("ck02b"), ids=lambda r: r["doi_tuong"])
def test_ck02b_chien(r):
    o = r["doi_tuong"].split("·")[-1]
    _, chien = ck02(*HANH_O[o])
    assert chien.loi == r["chu_dung"] and chien.loi_cho == r["dap_an"]


KN = {v: k for k, v in TEN_KY_NGHI.items()}


@pytest.mark.parametrize("r", dong("ck04"), ids=lambda r: r["doi_tuong"])
def test_ck04_25_o(r):
    mc, kn = r["doi_tuong"].split("×")
    ds = ck04(mc, KN[kn])
    assert ds[0].loi_cho == r["dap_an"]
    if "sách không nói" in r["ghi_chu"]:
        assert (mc, KN[kn]) not in CK04 and "sách không nói" in ds[0].loi
    else:
        assert (mc, KN[kn]) in CK04
    if "hai lời" in r["ghi_chu"]:
        assert len(ds) == 2


def test_ck04_du_25_o():
    assert len({r["doi_tuong"] for r in dong("ck04")}) == 25 == len(MON_CUNG_5) * len(KY_NGHI_5)


@pytest.mark.parametrize("r", dong("ck04b"), ids=lambda r: r["doi_tuong"])
def test_ck04b_quyen36(r):
    # tìm cung trên 1 bàn bất kỳ có quan hệ cần thử
    from kmdg.l2_phi_ban import lap_ban
    from kmdg.co_so import LUC_THAP
    for g in LUC_THAP:
        b = lap_ban("阳", 1, g)
        for p in range(1, 10):
            for l in ck04b_cung(b, p):
                if l.o.split(":")[-1] == r["doi_tuong"]:
                    assert l.loi_cho == r["dap_an"]
                    return
    pytest.fail(r["doi_tuong"])


@pytest.mark.parametrize("r", dong("ck07"), ids=lambda r: r["doi_tuong"])
def test_ck07_gio_duong_am(r):
    c = r["doi_tuong"].split()[1]
    assert goi_y_gio(c + "子" if CAN.index(c) % 2 == 0 else c + "丑").loi_cho == r["dap_an"]


@pytest.mark.parametrize("r", dong("chu_khach"), ids=lambda r: f"vd{r['vi_du']}")
def test_t7_vai_tac_gia(r):
    chu, khach, ta = r["doi_tuong"].split("|")
    nc = nc_vd(r["vi_du"])
    kq = chu_khach(nc, chu, khach, ta)
    assert kq.ck02[0].o == r["dap_an"]
    assert len(kq.hai_chieu) == 2 and kq.ta == ta
    assert {"chủ", "khách"} == set(kq.ck04)


def test_t7_vd2_vd25_cung_the_ket_qua_theo_vai():
    """vd 2 và vd 25 cùng thế Phù 5, Sử 1 (Thổ khắc Thủy); đổi vai thì ô CK-02 đổi (客克主 ↔ 主克客)."""
    a = chu_khach(nc_vd(2), "值使", "值符", "主").ck02[0]
    b = chu_khach(nc_vd(25), "值符", "值使", "主").ck02[0]
    assert (a.o, b.o) == ("客克主", "主克客")


def test_t7_vd11_vd12_doi_vai_doi_ket_qua():
    """Cả hai bàn có 乙加辛 (青龙逃走) ở cung 1; 盛 đi yết kiến là khách → hung; 江 tự xem là chủ → 「为主者不害」."""
    for stt in (11, 12):
        assert any(c.quy_tac == "L4-HC-01" for c in nc_vd(stt).l4[1]), stt
    k11 = ck05(list(nc_vd(11).l4[1]), "客")
    k12 = ck05(list(nc_vd(12).l4[1]), "主")
    assert not any("不害" in l.loi and l.loi_cho == "主" for l in k11)
    assert any(l.loi == "龙逃凶格，为主者不害" for l in k12)
    # qua luan_doan DT-SB (chủ = cung 值符 = 7, khách = cung 六庚 = 4): cung 1 có 龙逃 không phải cung chủ nên không có
    # GC-03 (lời chú cũ ghi "vai chủ ở cung 1 → GC-03" nhưng test không kiểm; sửa ở Đợt 2 khi đo độ phủ).
    v = VD["12"]
    kq = luan_doan(nc_vd(12).ban, "DT-SB", v["nam"], v["thang"], v["ngay"], vai_ta="主")
    assert kq.chu_khach is not None
    assert [x.cung for x in kq.vai["主"]] == [7] and not [g for g in kq.giai_cuu if g.ma == "L5-GC-03"]


def test_gc03_qua_luan_doan():
    """L5-GC-03 「龙逃凶格，为主者不害」 (CQ tr.pdf 257): độ phủ Đợt 2 (13/11/2026) cho thấy chưa test nào chạy tới dòng này.
    Mục 占人来请可去否 (DT-LQ): từ 16/11/2026 chủ = 天乙 (ta ở nhà nhận lời), khách = 值符 (người đến mời), phía ta khóa
    = 主 (anh Dũng chốt, GC-03-b; CQ tr.pdf 27 「有人来求我…是彼为客，我为主」, tr.pdf 51 「以值符为客，天乙为主」).
    Bàn 阳1 乙酉: 天乙 ở cung 4 có 青龙逃走 (L4-HC-01) → GC-03 ở cung 4. Bàn 阳1 辛卯 (mẫu cũ, trước 16/11/2026 ghi ở
    cung 4 vì mã tự chọn 值符 = chủ): 值符 ở cung 4 có 龙逃 nay là khách → không ghi.
    Không chọn phía ta thì không xét chủ–khách, không có GC-03. Ca chủ và khách cùng cung: xem test_gc03_theo_nguoi_*."""
    from kmdg.l2_phi_ban import lap_ban
    from kmdg.l5_dung_than import GC_NGUON
    from kmdg.l5_yeu_to import NguoiHoi
    nguoi = NguoiHoi(ngay_sinh="丙午")
    b = lap_ban("阳", 1, "乙酉")
    kq = luan_doan(b, "DT-LQ", "辛酉", "丁巳", "戊寅", nguoi, vai_ta="主", huong=1)
    assert [v.cung for v in kq.vai["天乙"]] == [4] and [v.cung for v in kq.vai["值符"]] == [9]
    assert [v.cung for v in kq.chu_khach.chu] == [4] and [v.cung for v in kq.chu_khach.khach] == [9]
    assert any(c.quy_tac == "L4-HC-01" for c in nc_l4(b)[4])
    g = [x for x in kq.giai_cuu if x.ma == "L5-GC-03"]
    assert [(x.cung, x.cach, x.loi) for x in g] == [(4, "青龙逃走", "龙逃凶格，为主者不害")]
    assert GC_NGUON["L5-GC-03"] == "CQ tr.pdf 257 [in 242]"
    kq0 = luan_doan(b, "DT-LQ", "辛酉", "丁巳", "戊寅", nguoi, huong=1)
    assert kq0.chu_khach is None and not [x for x in kq0.giai_cuu if x.ma == "L5-GC-03"]
    # phía ta khóa = 主: truyền 客 → báo lỗi lời Việt
    with pytest.raises(ValueError, match="sách định sẵn phía ta"):
        luan_doan(b, "DT-LQ", "辛酉", "丁巳", "戊寅", nguoi, vai_ta="客", huong=1)
    # mẫu cũ: 值符 (khách) ở cung 4 có 龙逃 → không còn GC-03
    b2 = lap_ban("阳", 1, "辛卯")
    kq2 = luan_doan(b2, "DT-LQ", "辛酉", "丁巳", "戊寅", nguoi, vai_ta="主", huong=1)
    assert [v.cung for v in kq2.vai["值符"]] == [4] and [v.cung for v in kq2.vai["天乙"]] == [1]
    assert any(c.quy_tac == "L4-HC-01" for c in nc_l4(b2)[4])
    assert [v.cung for v in kq2.chu_khach.khach] == [4] and not [x for x in kq2.giai_cuu if x.ma == "L5-GC-03"]


def _gc03(kq):
    return [x.cung for x in kq.giai_cuu if x.ma == "L5-GC-03"]


def test_gc03_theo_nguoi_vd12_vd11():
    """GC-03-a (anh Dũng chốt 15/11/2026): 「龙逃凶格，为主者不害」 ghi theo NGƯỜI — vd 12 (CQ tr.pdf 257) 「盛占上院谒见，
    客也。江自占补缺，主也。故应一凶一吉」. Hai bàn vd 11, vd 12 đều có 龙逃 ở cung 1. Mục 占人来访 (DT-RL), 占访友 (DT-FY)
    lấy sao địa bàn của cung hướng làm chủ, sao thiên bàn cùng cung làm khách: chủ và khách cùng cung 1 (hướng 1).
    Ta là 主 → ghi ở cung 1 (trước đó mất lặng lẽ vì khách ghi đè); ta là 客 → không ghi ở mục nào.
    Kiểm chéo ảnh trang 15/11/2026: sách định sẵn phía ta của DT-RL (主, tr.pdf 51) và DT-FY (客, tr.pdf 27, 50) →
    DT-FY không bao giờ có GC-03; DT-RL luôn xét như ta là 主."""
    for stt in (11, 12):
        v = VD[str(stt)]
        chu = luan_doan(nc_vd(stt).ban, "DT-RL", v["nam"], v["thang"], v["ngay"], vai_ta="主", huong=1)
        assert {x.cung for x in chu.vai["主"]} == {x.cung for x in chu.vai["客"]} == {1}, stt
        assert _gc03(chu) == [1], stt
        # khối chủ–khách (ck05) và ghi chú giải cứu nói cùng một điều
        assert any(l.loi == "龙逃凶格，为主者不害" for l in chu.chu_khach.ck05)
        fy = luan_doan(nc_vd(stt).ban, "DT-FY", v["nam"], v["thang"], v["ngay"], vai_ta="客", huong=1)
        assert {x.cung for x in fy.vai["主"]} == {x.cung for x in fy.vai["客"]} == {1} and _gc03(fy) == [], stt
        for muc in MUC_CK:
            if phia_ta_theo_sach(muc) == "主":
                continue
            khach = luan_doan(nc_vd(stt).ban, muc, v["nam"], v["thang"], v["ngay"], vai_ta="客", huong=1)
            assert _gc03(khach) == [], (stt, muc)


@pytest.mark.parametrize("muc, ta, nguoc", [("DT-RL", "主", "客"), ("DT-FY", "客", "主"), ("DT-LQ", "主", "客"),
                                           ("DT-QK", "主", "客"), ("DT-LJ", "主", "客")])
def test_phia_ta_theo_sach_khoa(muc, ta, nguoc):
    """Kiểm chéo GC-03-a (anh Dũng chốt 15/11/2026): 占人来访 「地盘所得之星为主、为我」 (CQ tr.pdf 51); 占访友 ta là khách
    (tr.pdf 27 「干谒访友之类，是我为客」, tr.pdf 50 「以天盘所往之方为我」). vai_ta ngược sách → ValueError lời Việt;
    đúng sách hoặc bỏ trống → chạy như cũ. Anh Dũng chốt 16/11/2026 (GC-03-b, Tĩnh / chịu tác động = Chủ) khóa thêm
    ta = 主 cho 占人来请 DT-LQ (tr.pdf 27 「有人来求我…我为主」), 占请客 DT-QK (tr.pdf 51 「天乙为主」, ta là chủ nhà),
    占贼临境城可守否 DT-LJ (tr.pdf 27 「以贼所侵城郭为主」, tr.pdf 46). Chỉ 占胜败 DT-SB còn cho chọn."""
    v = VD["12"]
    b = nc_vd(12).ban
    assert phia_ta_theo_sach(muc) == ta
    with pytest.raises(ValueError, match="sách định sẵn phía ta"):
        luan_doan(b, muc, v["nam"], v["thang"], v["ngay"], vai_ta=nguoc, huong=1)
    assert luan_doan(b, muc, v["nam"], v["thang"], v["ngay"], vai_ta=ta, huong=1).chu_khach is not None
    assert luan_doan(b, muc, v["nam"], v["thang"], v["ngay"], huong=1).chu_khach is None
    assert [m for m in MUC_CK if not phia_ta_theo_sach(m)] == ["DT-SB"]


MUC_CK = tuple(m.ma for m in __import__("kmdg.l5_dung_than", fromlist=["MUC"]).MUC.values() if m.chu_khach)


@pytest.mark.slow
def test_gc03_theo_nguoi_bat_bien_1080():
    """Bất biến trên 1.080 bàn × 6 mục có chủ–khách × hướng 1–9: ta là 主 → GC-03 có ở ĐÚNG các cung của vai chủ mang
    青龙逃走 (L4-HC-01), kể cả cung chung với vai khách; ta là 客 → không có. Số đo 15/11/2026 (bao-cao/truoc-4a/GC-03-a):
    756 tổ hợp khi ta là 主 (trước sửa 198, mất 558: DT-RL 270, DT-FY 270, DT-SB 18). Sau khi khóa phía ta theo sách
    (kiểm chéo ảnh trang 15/11/2026): DT-FY chỉ xét ta là 客, DT-RL chỉ xét ta là 主 → 756 − 270 = 486 (cung chung 288)."""
    from cong_cu.quet_1080 import can_huong, duyet
    from kmdg.l5_dung_than import MUC
    from kmdg.l5_yeu_to import NguoiHoi
    assert len(MUC_CK) == 6
    tong, chung_cung = 0, 0
    for i, k, b, (nam, thang, ngay, sinh), l3, l4 in duyet(so_bo_tru=1):
        if not any(c.quy_tac == "L4-HC-01" for p in range(1, 10) for c in l4[p]):
            continue
        for ma in MUC_CK:
            for h in (range(1, 10) if can_huong(MUC[ma]) else (None,)):
                if phia_ta_theo_sach(ma) == "客":   # DT-FY: chỉ xét ta là 客 → không bao giờ có GC-03
                    kqk = luan_doan(b, ma, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), vai_ta="客", l3=l3, l4=l4, huong=h)
                    assert _gc03(kqk) == [], (i, ma, h)
                    continue
                kq = luan_doan(b, ma, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), vai_ta="主", l3=l3, l4=l4, huong=h)
                if kq.chu_khach is None:
                    assert _gc03(kq) == []
                    continue
                cho = sorted({v.cung for v in kq.chu_khach.chu if any(c.quy_tac == "L4-HC-01" for c in l4[v.cung])})
                assert sorted(set(_gc03(kq))) == cho, (i, ma, h)   # một cung có thể có 2 cách 龙逃 (thiên 乙 và ám 乙)
                tong += bool(cho)
                chung_cung += bool(set(cho) & {v.cung for v in kq.chu_khach.khach})
                if phia_ta_theo_sach(ma) is None:
                    kqk = luan_doan(b, ma, nam, thang, ngay, NguoiHoi(ngay_sinh=sinh), vai_ta="客", l3=l3, l4=l4,
                                    huong=h)
                    assert _gc03(kqk) == [], (i, ma, h)
    assert (tong, chung_cung) == (486, 288)


def nc_l4(b):
    from kmdg.l3_trang_thai import trang_thai
    from kmdg.l4_cach_cuc import cach_cuc
    l3 = trang_thai(b, "戊寅", "丁巳")
    return cach_cuc(b, l3, "辛酉", "丁巳", "戊寅")


@pytest.mark.parametrize("r", dong("ck05"), ids=lambda r: f"vd{r['vi_du']}")
def test_ck05_dap_an(r):
    ds = ck05(list(nc_vd(r["vi_du"]).l4[1]), r["dap_an"])
    assert any(l.loi == "龙逃凶格，为主者不害" for l in ds) == (r["dap_an"] == "主")


def test_ck01_goi_y_vai():
    assert goi_y_vai("出兵")["ta"] == "客"
    assert goi_y_vai("干谒访友")["ta"] == "客"
    assert goi_y_vai("人来求我")["ta"] == "主"
    assert goi_y_vai("婚姻")["ta"] == "" and "地盘为主" in goi_y_vai("婚姻")["loi"]
    assert goi_y_vai("việc lạ")["ta"] == ""


def test_ck08_goi_y_phu_su_va_chung_cu_nguoc_vd2():
    g = goi_y_phu_su()
    assert g["ta"] == "值符" and "vd 2" in g["ghi_chu"]
    # vd 2: tác giả 「值符泊中，客也…值使泊坎，我也」: Phù không phải ta
    r = next(r for r in dong("chu_khach") if r["vi_du"] == "2")
    assert r["doi_tuong"].split("|")[0] == "值使" and r["doi_tuong"].split("|")[2] == "主"


def test_ck03_vuong_suy():
    # khách khắc chủ, khách suy, chủ vượng → 客反招其咎
    assert any("客反招其咎" in l.loi for l in ck03("金", "木", "囚", "旺"))
    assert any("其凶尤甚" in l.loi for l in ck03("金", "木", "旺", "囚"))
    assert any("交我旺之日时" in l.loi for l in ck03("土", "金", "旺", "休"))
    assert ck03("金", "木", None, "旺") == []
    # không đủ điều kiện vượng suy thì không có lời (bổ sung sau thử làm hỏng 05/11/2026)
    assert not any("客反招其咎" in l.loi for l in ck03("金", "木", "旺", "旺"))
    assert not any("客反招其咎" in l.loi for l in ck03("金", "木", "囚", "囚"))
    assert not any("其凶尤甚" in l.loi for l in ck03("金", "木", "囚", "旺"))
    assert not any("交我旺之日时" in l.loi for l in ck03("土", "金", "旺", "旺"))
    assert ck03("木", "木", "旺", "旺") == []


def test_ck02_theo_quan_he_hanh():
    for a in "木火土金水":
        for b in "木火土金水":
            o = ck02(a, b)[0].o
            assert o == {"生": "客生主", "被生": "主生客", "比": "主客比和", "被克": "主克客", "克": "客克主"}[
                quan_he_hanh(a, b)]

def _cung(vs):
    return [v.cung for v in vs]


def test_gc03b_vai_ta_127_muc_vd11():
    """GC-03-b (anh Dũng chốt 16/11/2026): ở 127 mục không tự định chủ–khách, vai_ta là PHÍA ta (主 / 客, Tĩnh / chịu tác
    động = Chủ, Động / gây tác động = Khách — CQ tr.pdf 26–27); ký hiệu của ta trong cặp Phù–Sử chọn riêng bằng ky_hieu_ta,
    mặc định 值符 (gợi ý CK-08, tr.pdf 196). Trước sửa: 主 hay 客 đều ra 值使 chủ, ta = 主 (137.160 / 137.160 tổ hợp), vd 11
    mục 占谒贵 (DT-YG, đi yết kiến → ta là khách, tr.pdf 27) truyền 客 vẫn in 「为主者不害」 ở cung của ta (cung 1, 值使).
    Bàn vd 11: 值符 ở cung 6, 值使 ở cung 1, 龙逃 ở cung 1."""
    v = VD["11"]
    b = nc_vd(11).ban
    def ld(**k):
        return luan_doan(b, "DT-YG", v["nam"], v["thang"], v["ngay"], **k)
    khach = ld(vai_ta="客")
    ck = khach.chu_khach
    assert ck.ta == "客" and _cung(ck.khach) == [6] and _cung(ck.chu) == [1]
    assert khach.goi_y_phu_su["ta_chon"] == "值符" and khach.goi_y_phu_su["ta"] == "值符"
    # 「为主者不害」 ở cung 1 là của đối phương (chủ), không phải cung của ta (khách, cung 6); không có GC-03 cho ta
    assert any(l.loi == "龙逃凶格，为主者不害" for l in ck.ck05)
    assert not [g for g in khach.giai_cuu if g.ma == "L5-GC-03"]
    chu = ld(vai_ta="主")
    assert chu.chu_khach.ta == "主" and _cung(chu.chu_khach.chu) == [6] and _cung(chu.chu_khach.khach) == [1]
    assert not any(l.loi == "龙逃凶格，为主者不害" for l in chu.chu_khach.ck05)
    assert chu.chu_khach.ck02 != khach.chu_khach.ck02 or chu.chu_khach.hai_chieu != khach.chu_khach.hai_chieu
    # ta là 值使: đổi phía của cặp
    su = ld(vai_ta="客", ky_hieu_ta="值使")
    assert su.chu_khach.ta == "客" and _cung(su.chu_khach.khach) == [1] and _cung(su.chu_khach.chu) == [6]
    assert su.goi_y_phu_su["ta_chon"] == "值使"
    assert ld().chu_khach is None


def test_gc03b_vd2_vd25_ky_hieu_ta():
    """Sách không cố định ký hiệu của ta: vd 2 (CQ tr.pdf 247 「值符泊中，客也…值使泊坎，我也…合观主宫」, thành bị vây,
    ta = 值使 chủ); vd 25 (tr.pdf 270 「值符泊中，主也…值使泊坎，贼也」, ta = 值符 chủ). Hai bàn đều 值符 ở 5, 值使 ở 1."""
    for stt, ky, cung_chu, cung_khach in (("2", "值使", 1, 5), ("25", "值符", 5, 1)):
        v = VD[stt]
        kq = luan_doan(nc_vd(int(stt)).ban, "DT-YG", v["nam"], v["thang"], v["ngay"], vai_ta="主", ky_hieu_ta=ky)
        assert kq.chu_khach.ta == "主", stt
        assert (_cung(kq.chu_khach.chu), _cung(kq.chu_khach.khach)) == ([cung_chu], [cung_khach]), stt


@pytest.mark.parametrize("k, khop", [
    (dict(vai_ta="值符"), "ky_hieu_ta='值符'"), (dict(vai_ta="值使"), "ky_hieu_ta='值使'"),
    (dict(vai_ta="chu"), "chỉ nhận '主'"), (dict(vai_ta="主", ky_hieu_ta="天乙"), "chỉ nhận '值符'"),
    (dict(ky_hieu_ta="值符"), "cần đi kèm vai_ta"),
])
def test_gc03b_bao_loi_dau_vao(k, khop):
    """vai_ta chỉ một nghĩa (主 / 客); truyền ký hiệu vào vai_ta hoặc ky_hieu_ta sai → ValueError lời Việt có chỉ đường."""
    v = VD["11"]
    with pytest.raises(ValueError, match=khop):
        luan_doan(nc_vd(11).ban, "DT-YG", v["nam"], v["thang"], v["ngay"], **k)


def test_gc03b_ky_hieu_ta_khong_dung_cho_muc_tu_dinh():
    """Mục tự định chủ–khách (6 mục) không nhận ky_hieu_ta."""
    v = VD["12"]
    with pytest.raises(ValueError, match="tự định chủ–khách"):
        luan_doan(nc_vd(12).ban, "DT-SB", v["nam"], v["thang"], v["ngay"], vai_ta="主", ky_hieu_ta="值符")


# ---- Vượng suy trong chủ–khách chỉ bỏ qua ChuaCoNguon (Đợt 3 audit, 05/12/2026). Trước đó `except Exception` nuốt cả
# lỗi lập trình thành "không xét vượng suy" (CK-03 rỗng, không ai biết). Đo 05/12/2026: 1.080 bàn × 3 bộ trụ × 6 mục tự
# định chủ–khách và cặp Phù–Sử (233.280 lần gọi vuong_suy): 0 lần lỗi, nên thu hẹp không đổi kết quả nào.
def _gian_diep_vuong_suy(monkeypatch, loi=None):
    """Thay vuong_suy (chu_khach nhập lúc gọi) bằng bản ghi lại đối tượng gặp ChuaCoNguon; loi: ném lỗi này thay vào."""
    import kmdg.l3_trang_thai as T
    goc, gap = T.vuong_suy, []

    def gia(doi_tuong, *a, **k):
        if loi is not None:
            raise loi
        try:
            return goc(doi_tuong, *a, **k)
        except ChuaCoNguon:
            gap.append(doi_tuong)
            raise
    monkeypatch.setattr(T, "vuong_suy", gia)
    return gap


def test_ck_than_khong_hanh_bo_qua_vuong_suy(monkeypatch):
    """太常 không có hành (CQ tr.pdf 19 [in 4] 'ngũ hành hóa khí') → không xếp vượng suy, CK-03 không xét; chủ–khách vẫn ra."""
    nc = nc_vd(12)  # dựng bàn trước khi thay vuong_suy (trạng thái L3 cũng gọi vuong_suy)
    gap = _gian_diep_vuong_suy(monkeypatch)
    ck = chu_khach(nc, "than:常", "值使", "主")
    assert gap == ["than:常"] and ck.chu[0].doi_tuong == "than:常" and ck.ck03 == ()


@pytest.mark.parametrize("loi", [KeyError("sao:?"), TypeError("lỗi lập trình")], ids=["KeyError", "TypeError"])
def test_ck_loi_khac_lo_ra(monkeypatch, loi):
    """Ca cố ý sai: lỗi không phải ChuaCoNguon trong vuong_suy phải lộ ra, không bị nuốt thành 'không có vượng suy'."""
    nc = nc_vd(12)
    _gian_diep_vuong_suy(monkeypatch, loi)
    with pytest.raises(type(loi)):
        chu_khach(nc, "值符", "值使", "主")

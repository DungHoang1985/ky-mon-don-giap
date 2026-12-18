# -*- coding: utf-8 -*-
"""L3 Dương Bàn (kmdg.l3_duong_ban) — lượt 1 của KE_HOACH_L3_L5_DUONG_BAN (12/11/2026).

N2  So với lời tác giả hai sách: mọi dòng tầng L3 của du-lieu-kiem-thu/DB_L3L4_dap_an.csv (TKCM 593, KNCM 873) hoặc khớp máy
    ở đúng cung, hoặc thuộc loại không so được bằng máy (có lý do), hoặc là lệch có tên và lý do (LECH_CO_TEN).
N3  Bất biến 1.080 bàn (18 cục × 60 giờ).
N4  Biến thể V33–V37 có tên, có nguồn; giá trị chưa lập trình báo ChuaHoTro.
N5  Chặn C6 hai chiều.
N6  Nguồn trong mã khớp các dòng L3D- của quy-tac/quy_tac_L3.csv.
Bộ so và phép chuẩn hóa tên giữa các lô chép: tests/duong_ban_dap_an.py.
"""
from collections import Counter

import pytest
from conftest import QUY_TAC, doc_csv

import duong_ban_dap_an as D
from kmdg import l3_duong_ban as L
from kmdg.bien_the import BIEN_THE, ThamSo, bien_the_cua
from kmdg.co_so import CAN, LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.l3_trang_thai import trang_thai as trang_thai_cq
from kmdg.loi import ChuaHoTro, ToHopCam

CUC_1080 = [(don, cuc, gio) for don in "阳阴" for cuc in range(1, 10) for gio in LUC_THAP]
NGAY, THANG = "甲子", "丙寅"  # trụ ngày, trụ tháng mẫu cho các phép đếm không phụ thuộc tháng


def dem(dieu_kien, **ts) -> int:
    """Số bàn trong 1.080 bàn có ít nhất một trạng thái thỏa điều kiện."""
    tham_so = ThamSo(**ts)
    return sum(any(dieu_kien(t) for t in L.trang_thai(lap_ban(*c), NGAY, THANG, tham_so).tat_ca()) for c in CUC_1080)


# ---------- N5: chặn C6 hai chiều ----------
def test_c6_bo_duong_ban_tu_choi_ban_phi_ban():
    with pytest.raises(ToHopCam) as e:
        L.trang_thai(lap_phi_ban("阳", 1, "乙丑"), NGAY, THANG)
    assert e.value.ma == "C6" and "Chuyển Bàn" in e.value.ly_do


def test_c6_bo_chi_quy_van_tu_choi_ban_chuyen_ban():
    with pytest.raises(ToHopCam) as e:
        trang_thai_cq(lap_ban("阳", 1, "乙丑"), NGAY, THANG)
    assert e.value.ma == "C6"


def test_c6_khong_nhan_doi_tuong_la():
    for x in (None, {}, "bàn"):
        with pytest.raises(ToHopCam):
            L.trang_thai(x)


# ---------- N6: nguồn khớp bảng quy tắc ----------
BANG_L3D = {r["ma"]: r for r in doc_csv("quy_tac_L3.csv", QUY_TAC) if r["ma"].startswith("L3D-")}


def test_nguon_khop_bang_quy_tac():
    assert set(L.NGUON) == set(BANG_L3D) and len(BANG_L3D) == 30  # 29 dòng lượt 1 + L3D-NM-07 (lượt 2, 12/11/2026)
    for ma, r in BANG_L3D.items():
        assert L.NGUON[ma] == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", ma
        assert r["phai"] == "Dương Bàn" and r["tang"] == "L3" and r["sach"] in ("TKCM", "KNCM") and r["khoa_tra"], ma


def test_dong_phi_ban_cua_bang_l3_con_nguyen():
    # bỏ dòng L3D- (Dương Bàn) và L3M- (Minh Pháp, thêm 05/12/2026, test riêng ở test_l3_minh_phap.py)
    cu = [r for r in doc_csv("quy_tac_L3.csv", QUY_TAC) if not r["ma"].startswith(("L3D-", "L3M-"))]
    assert len(cu) == 21 and all(r["phai"] in ("Phi Bàn", "Chung") for r in cu)


# ---------- bảng thuần, đối chiếu chữ sách ----------
# TKCM tr.pdf 128 [in 108] (xem ảnh 12/11/2026): chi của 长生, 帝旺, 死, 墓, 绝 cho từng can
MOC_TKCM_128 = {"甲": "亥卯午未申", "乙": "午寅亥戌酉", "丙": "寅午酉戌亥", "戊": "寅午酉戌亥", "丁": "酉巳寅丑子",
                "己": "酉巳寅丑子", "庚": "巳酉子丑寅", "辛": "子申巳辰卯", "壬": "申子卯辰巳", "癸": "卯亥申未午"}


@pytest.mark.parametrize("can", CAN)
def test_truong_sinh_theo_tkcm_tr128(can):
    for ten, chi in zip(("长生", "帝旺", "死", "墓", "绝"), MOC_TKCM_128[can]):
        assert L.truong_sinh(can, chi) == ten
    assert sorted(L.truong_sinh(can, c) for c in "子丑寅卯辰巳午未申酉戌亥") == sorted(L.TRUONG_SINH_12)


def test_cung_mo_theo_tkcm_tr128():
    # 辰 mộ 壬辛; 戌 mộ 丙戊乙; 丑 mộ 庚丁己; 未 mộ 甲癸
    assert {c: L.cung_mo(c) for c in CAN} == {"壬": 4, "辛": 4, "丙": 6, "戊": 6, "乙": 6, "庚": 8, "丁": 8, "己": 8,
                                              "甲": 2, "癸": 2}


def test_muoi_o_lan_nhom_xep_vuong_tuong():
    lan = {(c, p): L.truong_sinh_cung(c, p) for c in CAN for p in L.VONG_8
           if len({L.NHOM_TRUONG_SINH[t] for t in L.truong_sinh_cung(c, p)}) == 2}
    assert len(lan) == 10 and all(set(v) in ({"养", "长生"}, {"衰", "帝旺"}) for v in lan.values())
    for c, p in lan:
        nhom, ghi = L.nhom_dia_loi(c, p)
        assert nhom == "旺相" and "suy từ ví dụ" in ghi
    assert L.nhom_dia_loi("壬", 6) == ("旺相", "") and L.nhom_dia_loi("乙", 2) == ("中平", "")
    assert L.nhom_dia_loi("戊", 2) == ("休囚", "") and L.truong_sinh_cung("戊", 5) == ()


@pytest.mark.parametrize("thang,bang", [("寅", "木旺火相水休金囚土死"), ("午", "火旺土相木休水囚金死"), ("酉", "金旺水相土休火囚木死"),
                                        ("子", "水旺木相金休土囚火死"), ("辰", "土旺金相火休木囚水死"), ("未", "土旺金相火休木囚水死"),
                                        ("戌", "土旺金相火休木囚水死"), ("丑", "土旺金相火休木囚水死")])
def test_vuong_suy_thang_theo_kncm_tr66(thang, bang):
    for i in range(0, 10, 2):
        assert L.vuong_suy_thang(bang[i], thang) == bang[i + 1]


def test_vuong_suy_sao_thien_bong_theo_kncm_tr67():
    # theo cung: 坎1 相; 震3, 巽4 旺; 离9 休; 乾6, 兑7 废; 艮8, 坤2 囚 (xem ảnh 12/11/2026)
    assert [L.vuong_suy_sao_cung("蓬", p) for p in (1, 3, 4, 9, 6, 7, 8, 2)] == list("相旺旺休废废囚囚")
    # theo tháng: 亥子 相; 寅卯 旺; 巳午 休; 申酉 废; 辰未戌丑 囚
    assert [L.vuong_suy_sao_thang("蓬", c) for c in "亥子寅卯巳午申酉辰未戌丑"] == list("相相旺旺休休废废囚囚囚囚")
    assert L.vuong_suy_sao_chinh("蓬", 3, "午") == "旺" and L.vuong_suy_sao_chinh("蓬", 3, "午", ThamSo(V33="b")) == "休"


def test_mon_lam_cung_63_o_va_khop_ngu_hanh():
    assert sum(len(v) for v in L.MON_LAM_CUNG.values()) == 63 and 4 not in L.MON_LAM_CUNG["伤"]
    for mon, bang in L.MON_LAM_CUNG.items():
        for p, nhan in bang.items():
            qh = L.mon_cung(mon, p)
            if "迫" in nhan:
                assert qh == "门克宫", (mon, p)
            if nhan in ("受制", "受克"):
                assert qh == "宫克门", (mon, p)
            if nhan in ("受生",):
                assert qh == "宫生门", (mon, p)
            if nhan == "比和":
                assert qh == "比和", (mon, p)
    # câu ca môn bức (TKCM tr.pdf 162–163): 惊开 ở 3, 4; 休 ở 9; 伤杜 ở 2, 8; 生死 ở 1; 景 ở 6, 7
    buc = {(m, p) for m in L.HANH_MON_8 for p in L.VONG_8 if L.mon_cung(m, p) == "门克宫"}
    assert buc == {("惊", 3), ("惊", 4), ("开", 3), ("开", 4), ("休", 9), ("伤", 2), ("伤", 8), ("杜", 2), ("杜", 8),
                   ("生", 1), ("死", 1), ("景", 6), ("景", 7)}
    assert L.MON_MO == {"开": 8, "惊": 8, "休": 4, "生": 4, "死": 4, "伤": 2, "杜": 2, "景": 6}
    assert L.BUC_CHE_HOA_NGHIA == {"门克宫": "迫", "宫克门": "制", "门生宫": "和", "宫生门": "义"}


# ---------- N3: bất biến 1.080 bàn ----------
def test_bat_bien_1080_ban():
    c, buc, ma = Counter(), Counter(), set()
    for cuc in CUC_1080:
        bn = lap_ban(*cuc)
        tt = L.trang_thai(bn, NGAY, THANG)
        c["sao_phuc"] += "sao" in tt.phuc_ngam
        c["mon_phuc"] += "mon" in tt.phuc_ngam
        c["ca_phuc"] += tt.phuc_ngam == {"sao", "mon"}
        c["sao_phan"] += "sao" in tt.phan_ngam
        c["mon_phan"] += "mon" in tt.phan_ngam
        c["ca_phan"] += tt.phan_ngam == {"sao", "mon"}
        c["ban_phuc"] += any(t.ten == "伏吟" for t in tt.toan_ban)
        buc[sum(t.ten == "迫" for t in tt.tat_ca())] += 1
        assert tt[5] == () and sum(1 for p in bn.o if bn[p].thien_can_ky) == 1
        for p in L.VONG_8:
            ten = [t.ten for t in tt[p] if t.doi_tuong == "cung"]
            assert ten.count("内盘") + ten.count("外盘") == 1
            for t in tt[p]:
                assert t.quy_tac in L.NGUON and t.nguon and t.lop in ("cung", "sao", "mon", "than", "can", "dia_can")
                ma.add(t.quy_tac)
            # mỗi can thiên bàn, địa bàn của cung đều có trạng thái trường sinh và nhóm địa lợi
            for lop, can, _ in L._can(bn[p]):
                so = [t for t in tt[p] if t.doi_tuong == f"{lop}:{can}"]
                assert sum(t.quy_tac == "L3D-TS-02" for t in so) == len(L.CUNG_CHI[p])
                assert sum(t.quy_tac == "L3D-TS-03" for t in so) == 1
    assert dict(c) == {"sao_phuc": 240, "mon_phuc": 240, "ca_phuc": 134, "sao_phan": 120, "mon_phan": 120, "ca_phan": 20,
                       "ban_phuc": 134}
    assert dict(buc) == {0: 360, 1: 240, 2: 240, 3: 120, 4: 120}
    # mã có dòng trong bảng nhưng không gắn vào trạng thái nào: quy tắc nền (bảng hành, bảng chi, mộ / khố, V35 b)
    assert set(L.NGUON) - ma == {"L3D-NH-01", "L3D-NH-02", "L3D-TK-01", "L3D-TS-01", "L3D-NM-02", "L3D-NM-06"}


def test_khong_co_thang_thi_khong_co_vuong_suy_theo_thang():
    tt = L.trang_thai(lap_ban("阳", 3, "丁巳"))
    assert tt.khong_ngay is None and not any("theo tháng" in t.ghi_chu or t.ten == "入库" for t in tt.tat_ca())
    assert any(t.quy_tac == "L3D-VS-03" for t in tt.tat_ca())


# ---------- N4: biến thể ----------
def test_bien_the_l3_duong_ban_co_ten_va_nguon():
    assert bien_the_cua("chuyen_ban")[7:12] == ("V33", "V34", "V35", "V36", "V37")  # sau đó là V38… của L4 Dương Bàn
    assert not {"V33", "V34", "V35", "V36", "V37"} & set(bien_the_cua("phi_ban"))
    for ma, so in (("V33", 2), ("V34", 2), ("V35", 2), ("V36", 4), ("V37", 2)):
        b = BIEN_THE[ma]
        assert b.mac_dinh == "a" and len(b.gia_tri) == so and b.co_che == ("chuyen_ban",)
        assert all(g.mo_ta and ("TKCM tr.pdf" in g.nguon or "KNCM tr.pdf" in g.nguon) for g in b.gia_tri.values()), ma


def test_v35_b_bao_chua_ho_tro():
    with pytest.raises(ChuaHoTro) as e:
        L.trang_thai(lap_ban("阳", 1, "乙丑"), NGAY, THANG, ThamSo(V35="b"))
    assert "V35" in str(e.value) and "TKCM tr.pdf 162" in str(e.value)


@pytest.mark.parametrize("v,so", [("a", 940), ("b", 719), ("c", 572), ("d", 140)])
def test_v36_pham_vi_kich_hinh(v, so):
    assert dem(lambda t: t.ten == "击刑", V36=v) == so


@pytest.mark.parametrize("v,so", [("a", 270), ("b", 134)])
def test_v37_at_nhap_mo(v, so):
    assert dem(lambda t: t.doi_tuong == "can:乙" and t.quy_tac == "L3D-NM-01", V37=v) == so


def test_v34_hanh_truc_phu():
    bn = lap_ban("阳", 1, "乙丑")
    a = [t for t in L.trang_thai(bn, NGAY, "丙寅").tat_ca() if t.doi_tuong == "than:符"]
    b = [t for t in L.trang_thai(bn, NGAY, "丙寅", ThamSo(V34="b")).tat_ca() if t.doi_tuong == "than:符"]
    assert [t.ten for t in a] == ["旺"] and [t.ten for t in b] == ["死"]  # tháng Dần: Mộc 旺, Thổ 死


def test_thoi_can_nhap_mo_theo_cung_moi_gio():
    # KNCM tr.pdf 151: không giới hạn ở 6 giờ; đếm theo bảng mộ 10 can và V37 (a)
    assert dem(lambda t: t.quy_tac == "L3D-NM-05") == 162
    assert dem(lambda t: t.quy_tac == "L3D-NM-05", V37="b") == 144


# ---------- ví dụ sách ----------
def test_vi_du_tkcm_tr189_tan_o_ton_4():
    """TKCM-005 (tr.pdf 189): 「年命辛落巽四宫，为入墓(辰为辛墓)，又为六仪击刑(午午自刑)」; 「甲寅癸落坤宫又为六仪击刑」."""
    _, tt = D.ban_va_trang_thai("TKCM-005")
    assert any(t.ten in ("入墓", "入库") and t.doi_tuong == "can:辛" for t in tt[4])
    assert any(t.ten == "击刑" and t.quy_tac == "L3D-KH-03" and "午午自刑" in t.ghi_chu for t in tt[4])
    assert any(t.ten == "击刑" and t.doi_tuong == "dia_can:癸" and "申寅相刑" in t.ghi_chu for t in tt[2])


def test_vi_du_kncm_tr78_tan_thang_thin_nhap_kho():
    """TKCM-071 (KNCM tr.pdf 78 nhắc lại): tháng Thìn, 时干辛 ở Tốn 4 「应为入辰库，不为墓」, 辛+戊 「冲则不为入墓」."""
    b = D.BAN_CSV["TKCM-071"]
    _, tt = D.ban_va_trang_thai("TKCM-071")
    assert b["thang"][1] == "辰"
    kho = [t for t in tt[4] if t.doi_tuong == "can:辛" and t.quy_tac == "L3D-NM-03"]
    assert [t.ten for t in kho] == ["入库"] and "冲则不为入墓" in kho[0].ghi_chu and "can 相" in kho[0].ghi_chu
    assert any(t.ten == "时干入库" for t in tt[4])


def test_trung_5_tinh_o_khon_2():
    bn = lap_ban("阳", 3, "丁巳")          # dương 3: địa bàn Trung 5 là 庚, ghi kèm ở Khôn 2
    tt = L.trang_thai(bn, "癸酉", "壬午")
    assert bn[2].dia_can_ky == "庚" and tt[5] == ()
    so = [t for t in tt[2] if t.doi_tuong == "dia_can:庚"]
    assert {"冠带", "临官", "旺相"} <= {t.ten for t in so} and all("gốc Trung 5" in t.ghi_chu for t in so)


def test_tuan_khong_hien_ca_gio_lan_ngay():
    tt = L.trang_thai(lap_ban("阳", 3, "丁巳"), "癸酉", "壬午")  # giờ 丁巳 tuần 甲寅 không 子丑; ngày 癸酉 tuần 甲子 không 戌亥
    assert (tt.khong_gio, tt.khong_ngay) == ("子丑", "戌亥")
    assert [t.ghi_chu for t in tt[1] if t.ten == "空"] == ["theo trụ giờ"]
    assert [t.ghi_chu for t in tt[6] if t.ten == "空"] == ["theo trụ ngày"]
    assert [t.ghi_chu for t in tt[4] if t.ten == "当令"] == []  # tháng 午: cung có chi tháng là Ly 9
    assert any(t.ten == "当令" for t in tt[9])


# ---------- N2: so với lời tác giả ----------
# Dòng đáp án máy không ra, đã đối chiếu chữ với bản OCR (hai nguồn độc lập cùng chữ) ngày 12/11/2026: mã → lý do.
LECH_CO_TEN = {
    "DBDA-K1423": "sách viết 「伤门为车入库于坤」 (xe vào kho, chơi chữ) khi 伤门 ở Khôn 2 tháng Mùi là 囚; theo L3D-NM-06 môn 旺 / 相 mới là 入库, máy ra 入墓",
    "DBDA-T0069": "sách gọi 天芮 ở Ly 9 「受生，也为旺」; theo câu ca (L3D-VS-02, 03) sao được sinh là 废",
    "DBDA-T0822": "sách gọi 丁 ở Chấn 3 tháng Sửu là 旺相; 5 khí: 丁 休, cung 3 囚; trường sinh: 病 — không theo quy tắc L3 nào",
    "DBDA-T1061": "TKCM chưa phân 墓 / 库 theo vượng suy: gọi 壬 ở Tốn 4 tháng Mão (壬 休) là 入辰库",
    "DBDA-T1096": "sách gọi 玄武 ở Khôn 2 là 被囚 theo cung (Thổ khắc Thủy); L3 không so ngũ hành thần với cung (TKCM tr.pdf 179)",
    "DBDA-T1220": "TKCM chưa phân 墓 / 库 theo vượng suy: gọi 丁 ở Cấn 8 tháng Mùi (丁 休) là 入丑库",
    "DBDA-T1245": "TKCM chưa phân 墓 / 库 theo vượng suy: gọi 丁 ở Cấn 8 tháng Mùi (丁 休) là 入库",
    "DBDA-T1262": "sách tính tháng Sửu là mùa đông 「冬季水旺」; bảng 5 khí (L3D-VS-01) coi Sửu là tháng Thổ nên Thủy 死",
    "DBDA-T1298": "sách gọi cung 3 (Mộc) tháng Tỵ là 旺相; bảng 5 khí: Mộc tháng Hỏa là 休",
    "DBDA-T1525": "sách gọi 天任 (Thổ) tháng Mùi là 旺 theo lối 5 khí; câu ca của sao: cùng hành là 相",
    "DBDA-T1604": "câu nói về tháng Tỵ của ngày 11/5 (「5月11日为己巳月…巳月火旺」), không phải tháng Thìn lập bàn",
    "DBDA-K0661": "sách ghi 庚 ở Khảm 1 là 绝地; bảng (TKCM tr.pdf 128): 庚 死 ở Tý, 绝 ở Dần — sách ghi lệch bảng",
    "DBDA-K1409": "câu nói về tháng Hai (Mão) 「二月震三宫正处旺地」, không phải tháng Tý lập bàn",
    "DBDA-K1422": "sách gọi địa bàn 壬 ở Tốn 4 tháng Mùi (壬 死) là 入库; quy tắc KNCM tr.pdf 77: 休囚 là 入墓",
    "DBDA-K1791": "sách gọi 天辅 (Mộc) ở Khôn 2 tháng Sửu là 旺相; câu ca: sao khắc cung / khắc tháng là 休",
    "DBDA-K1894": "kích hình theo chi ngày (丁酉 ở Đoài 7 「酉酉自刑」): KNCM tr.pdf 150–151 nêu là đề xuất chưa kiểm nghiệm, không lập trình",
    "DBDA-K1923": "sách gọi 天柱 (Kim) tháng Tuất là 休于月令; câu ca: tháng sinh sao là 废",
    "DBDA-K2031": "sách gọi 天任 (Thổ) ở Khảm 1 là 废; câu ca: sao khắc cung là 休, tháng Dần khắc sao là 囚",
    "DBDA-K2039": "câu xét theo giờ Dậu (「酉时…震宫受酉金冲克为死地」), không theo tháng",
    "DBDA-K2079": "sách gọi 庚 ở Càn 6 (Kim) tháng Thìn là 旺; bảng 5 khí: Kim tháng Thổ là 相",
}
KET_QUA = {r["ma"]: D.so_dong(r) for r in D.DAP_AN_L3}


def test_so_dong_dap_an_l3():
    assert Counter(r["sach"] for r in D.DAP_AN_L3) == {"TKCM": 593, "KNCM": 873}
    assert not any(D.BAN_CSV[r["ban"]]["khong_dung"].startswith("tat_ca") for r in D.DAP_AN_L3)


@pytest.mark.parametrize("r", D.DAP_AN_L3, ids=lambda r: r["ma"])
def test_dap_an_l3_khop_hoac_lech_co_ten(r):
    kq, ghi = KET_QUA[r["ma"]]
    if kq == D.LECH:
        assert r["ma"] in LECH_CO_TEN, f"{r['ma']} {r['ban']} tr.pdf {r['tr_pdf']} 「{r['cau_sach']}」 → {ghi}"
    elif kq == D.KHONG_SO:
        assert ghi, r["ma"]


def test_lech_co_ten_khong_thua():
    """Mỗi tên lệch phải ứng một dòng đang lệch thật (sửa mã làm dòng hết lệch thì phải gỡ tên)."""
    lech = {ma for ma, (kq, _) in KET_QUA.items() if kq == D.LECH}
    assert lech == set(LECH_CO_TEN) and all(len(v) > 20 for v in LECH_CO_TEN.values())


def test_so_khop_tung_sach():
    """Số dòng khớp / lệch / không so được của từng sách (báo ở BAN_GIAO phiên 12/11/2026); đổi thì phải biết vì sao."""
    c = Counter((r["sach"], KET_QUA[r["ma"]][0]) for r in D.DAP_AN_L3)
    assert (c["TKCM", D.KHOP], c["TKCM", D.LECH], c["TKCM", D.KHONG_SO]) == (487, 10, 96)  # lượt 2: +3 câu sao nhập mộ (L3D-NM-07), +1 câu môn nhập khố
    assert (c["KNCM", D.KHOP], c["KNCM", D.LECH], c["KNCM", D.KHONG_SO]) == (762, 10, 101)  # lượt 2: +3 câu sao / thần nhập mộ, +1 môn nhập khố khớp, 1 môn nhập khố lệch có tên


def test_loai_so_duoc_deu_co_dong_khop():
    """Cả 12 loại trạng thái của đáp án đều có dòng khớp ở cả hai sách (bộ so không bỏ trắng loại nào)."""
    c = Counter((r["sach"], r["loai"]) for r in D.DAP_AN_L3 if KET_QUA[r["ma"]][0] == D.KHOP)
    assert all(c[s, loai] > 0 for s in ("TKCM", "KNCM") for loai in D.SO)
    # các loại vị trí thuần (không phụ thuộc cách đọc vượng suy) phải khớp hết những dòng so được
    for loai in ("mon_buc", "mon_che", "noi_ngoai", "tuan_khong", "phuc_ngam", "phan_ngam", "ma_tinh", "tam_ky_thu_che"):
        assert not [r["ma"] for r in D.DAP_AN_L3 if r["loai"] == loai and KET_QUA[r["ma"]][0] == D.LECH], loai


@pytest.mark.parametrize("ma,ten,cung", [("DBDA-T0029", "击刑", 2), ("DBDA-K0085", "入库", 2), ("DBDA-T0104", "击刑", 4)])
def test_dong_tieu_bieu_cua_cho_da_duyet(ma, ten, cung):
    """Ba dòng đại diện cho chỗ anh Dũng duyệt 12/11/2026: cặp thiên trên địa, 乙 ở Khôn 2 nhập khố, nghi địa bàn kích hình."""
    r = next(x for x in D.DAP_AN_L3 if x["ma"] == ma)
    _, tt = D.ban_va_trang_thai(r["ban"])
    assert KET_QUA[ma][0] == D.KHOP and any(t.ten == ten for t in tt[cung])

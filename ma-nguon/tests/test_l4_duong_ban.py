# -*- coding: utf-8 -*-
"""L4 Dương Bàn (kmdg.l4_duong_ban) — lượt 2 của KE_HOACH_L3_L5_DUONG_BAN (12/11/2026).

N3  Bảng 十干克应 đủ 81 ô ở cả hai sách, 八门克应 đủ 136 ô; cát / hung cách; cặp chính / tham khảo; chỉ nhận bàn Chuyển Bàn.
N4  Biến thể V38–V43 có tên, có nguồn, đổi giá trị thì đổi kết quả.
N5  Nguồn trong mã khớp các dòng L4D- của quy-tac/quy_tac_L4.csv; dòng Phi Bàn còn nguyên.
N6  So với lời tác giả hai sách: mọi dòng tầng L4 của du-lieu-kiem-thu/DB_L3L4_dap_an.csv (TKCM 515, KNCM 532) hoặc khớp máy ở
    đúng cung, hoặc không so được bằng máy (có lý do), hoặc là lệch có tên và lý do (LECH_CO_TEN).
N7  Bất biến 1.080 bàn (18 cục × 60 giờ); chặn C6 hai chiều.
Bộ so: tests/duong_ban_l4_dap_an.py (chỉ đọc kết quả của máy).
"""
import sys
from collections import Counter

import pytest
from conftest import GOC, QUY_TAC, doc_csv

import duong_ban_l4_dap_an as D
from duong_ban_dap_an import KHONG_SO, KHOP, LECH
from kmdg import l4_duong_ban as M
from kmdg.bien_the import BIEN_THE, ThamSo, bien_the_cua
from kmdg.co_so import LUC_THAP, VONG_8
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.l4_cach_cuc import cach_cuc as cach_cuc_cq
from kmdg.l4_duong_ban_bang import BAT_MON_TKCM, THAP_CAN_KNCM, THAP_CAN_TKCM
from kmdg.loi import ToHopCam

CUC_1080 = [(don, cuc, gio) for don in "阳阴" for cuc in range(1, 10) for gio in LUC_THAP]
C9 = "戊乙丙丁己庚辛壬癸"


def dem_ten(nam=None, thang=None, ngay=None, **ts) -> Counter:
    """Số bàn trong 1.080 bàn có ít nhất một cách cát / hung mang tên đó."""
    tham_so, n = ThamSo(**ts), Counter()
    for c in CUC_1080:
        kq = M.cach_cuc(lap_ban(*c), nam=nam, thang=thang, ngay=ngay, tham_so=tham_so)
        n.update({x.ten for x in kq.tat_ca() if x.loai in ("cat", "hung")})
    return n


# ---------- chặn C6 hai chiều ----------
def test_c6_bo_duong_ban_tu_choi_ban_phi_ban():
    with pytest.raises(ToHopCam) as e:
        M.cach_cuc(lap_phi_ban("阳", 1, "乙丑"))
    assert e.value.ma == "C6" and "Chuyển Bàn" in e.value.ly_do


def test_c6_bo_chi_quy_van_tu_choi_ban_chuyen_ban():
    with pytest.raises(ToHopCam) as e:
        cach_cuc_cq(lap_ban("阳", 1, "乙丑"))
    assert e.value.ma == "C6"


def test_c6_khong_nhan_doi_tuong_la():
    for x in (None, {}, "bàn"):
        with pytest.raises(ToHopCam):
            M.cach_cuc(x)


# ---------- N5: nguồn khớp bảng quy tắc ----------
BANG_L4 = doc_csv("quy_tac_L4.csv", QUY_TAC)
BANG_L4D = {r["ma"]: r for r in BANG_L4 if r["ma"].startswith("L4D-")}


def test_nguon_khop_bang_quy_tac():
    assert set(M.NGUON) == set(BANG_L4D) and len(BANG_L4D) == 90
    for ma, r in BANG_L4D.items():
        assert M.NGUON[ma] == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", ma
        assert r["phai"] == "Dương Bàn" and r["tang"] == "L4" and r["sach"] in ("TKCM", "KNCM") and r["khoa_tra"], ma


def test_dong_phi_ban_cua_bang_l4_con_nguyen():
    cu = [r for r in BANG_L4 if not r["ma"].startswith(("L4D-", "L4M-"))]   # L4M- (Minh Pháp) nối cuối, sau L4D-
    assert len(cu) == 79 and all(r["phai"] in ("Phi Bàn", "Chung") for r in cu)
    assert [r["ma"] for r in BANG_L4][:79] == [r["ma"] for r in cu]   # dòng Dương Bàn nối sau, không chen vào
    tien_to = [r["ma"][:4] for r in BANG_L4[79:]]
    assert tien_to == sorted(tien_to, key=("L4D-", "L4M-").index)   # Minh Pháp nối sau Dương Bàn


def test_tkcm_dung_truoc_kncm_trong_moi_chu_de():
    for chu_de in {r["chu_de"] for r in BANG_L4D.values()}:
        sach = [r["sach"] for r in BANG_L4D.values() if r["chu_de"] == chu_de]
        assert sach == sorted(sach, key=lambda s: s != "TKCM"), chu_de


# ---------- N3: bảng ----------
def test_bang_du_o():
    cap = {(a, b) for a in C9 for b in C9}
    assert set(THAP_CAN_TKCM) == cap and set(THAP_CAN_KNCM) == cap and len(cap) == 81
    assert set(BAT_MON_TKCM) == {(m, x) for m in M.MON_THU_TU for x in M.MON_THU_TU + C9} and len(BAT_MON_TKCM) == 136
    assert all(v[2] and 142 <= v[3] <= 149 for v in THAP_CAN_TKCM.values())      # lời, tr.pdf
    assert all(v[0] and v[5] and 133 <= v[6] <= 146 for v in THAP_CAN_KNCM.values())
    assert all(v[0] and 149 <= v[1] <= 154 for v in BAT_MON_TKCM.values())
    assert [k for k, v in THAP_CAN_TKCM.items() if not v[0]] == [("丙", "辛"), ("丁", "壬")]   # hai ô TKCM không đặt tên
    assert Counter(v[7] for v in THAP_CAN_KNCM.values()) == dict(zip(range(1, 10), (17, 15, 13, 11, 9, 7, 5, 3, 1)))


def test_bang_la_ban_chep_cua_tep_da_soat_anh():
    sys.path.insert(0, str(GOC / "ma-nguon" / "cong_cu"))
    import lap_bang_l4_duong_ban as lap
    assert lap.DICH.read_bytes().decode("utf-8") == lap.lap()


def test_chu_sach_o_vai_o():
    """Chữ theo ảnh 12/11/2026 ở các ô bản OCR sai."""
    assert THAP_CAN_TKCM[("庚", "丁")][0] == "亭亭之格" and THAP_CAN_TKCM[("辛", "乙")][0] == "白虎猖狂"
    assert THAP_CAN_TKCM[("庚", "壬")][0] == "上格" and THAP_CAN_KNCM[("庚", "壬")][:2] == ("小格", ("上格", "移荡格"))
    assert THAP_CAN_KNCM[("己", "丁")][:3] == ("朱雀入墓", (), "地户朱雀") and THAP_CAN_KNCM[("庚", "丁")][2] == "金屋藏娇"
    assert BAT_MON_TKCM[("休", "壬")] == BAT_MON_TKCM[("休", "癸")] == ("阴人词讼牵连。", 150)   # sách in gộp
    assert BAT_MON_TKCM[("死", "癸")][0] == "主妇女嫁娶事凶。" and "囚禁" in BAT_MON_TKCM[("惊", "壬")][0]
    assert "网低，受困更重" in THAP_CAN_KNCM[("癸", "癸")][5]


def test_khac_ung_ten_theo_v42():
    assert M.khac_ung("己", "丁")[:3] == ("朱雀入墓", ("地户朱雀",), "L4D-KU-05")
    assert M.khac_ung("己", "丁", ThamSo(V42="b"))[:3] == ("地户朱雀", ("朱雀入墓",), "L4D-KK-04")
    assert M.khac_ung("庚", "丁", ThamSo(V42="b"))[0] == "金屋藏娇"
    assert M.khac_ung("丙", "辛")[:2] == ("", ("月奇相合",)) and M.khac_ung("丙", "辛", ThamSo(V42="b"))[0] == "月奇相合"
    assert M.khac_ung("乙", "壬")[:2] == ("日奇入地", ("日奇入天罗",))
    ten, khac, ma, loi = M.khac_ung("癸", "癸")
    assert (ten, ma) == ("天网四张", "L4D-KU-09") and [s for s, _ in loi] == ["TKCM", "KNCM"] and all(x for _, x in loi)
    assert sum(M.khac_ung(a, b)[0] != M.khac_ung(a, b, ThamSo(V42="b"))[0] for a in C9 for b in C9) == 25


# ---------- N4: biến thể ----------
def test_bien_the_l4_duong_ban_co_ten_va_nguon():
    assert bien_the_cua("chuyen_ban")[-7:-1] == ("V38", "V39", "V40", "V41", "V42", "V43")   # V46 (L5, lượt 4a) đứng sau
    assert not {"V38", "V39", "V40", "V41", "V42", "V43"} & set(bien_the_cua("phi_ban"))
    for ma in ("V38", "V39", "V40", "V41", "V42", "V43"):
        b = BIEN_THE[ma]
        assert b.mac_dinh == "a" and len(b.gia_tri) == 2 and b.co_che == ("chuyen_ban",)
        assert all(g.mo_ta and ("TKCM tr.pdf" in g.nguon or "KNCM tr.pdf" in g.nguon) for g in b.gia_tri.values()), ma
    dung = {r["bien_the"] for r in BANG_L4D.values()}
    assert {"V38", "V39", "V40", "V41", "V42", "V43"} <= dung


@pytest.mark.slow
@pytest.mark.parametrize("bien_the,ten,a,b", [("V38", "三奇得使", 352, 496), ("V39", "地假", 148, 36), ("V40", "神假", 44, 43),
                                               ("V43", "人遁", 12, 3)])
def test_bien_the_doi_ket_qua(bien_the, ten, a, b):
    """Số bàn có cách ở giá trị (a) và (b) — số đo đã trình anh Dũng 12/11/2026."""
    assert dem_ten()[ten] == a and dem_ten(**{bien_the: "b"})[ten] == b


def test_v38_ma_quy_tac_theo_gia_tri():
    bn, _ = D.cach_cua_ban("KNCM-060")   # KNCM tr.pdf 301: 丁 trên 戊 ở cung Trực Sử (Khảm 1)
    assert bn.cung_truc_su == 1 and (bn[1].thien_can, bn[1].dia_can) == ("丁", "戊")
    assert [c.quy_tac for c in M.cach_cuc(bn).tim("三奇得使")] == ["L4D-CC-04K"]
    assert all(c.quy_tac == "L4D-CC-04" for c in M.cach_cuc(bn, tham_so=ThamSo(V38="b")).tim("三奇得使"))


def test_v41_luoi_cao_thap():
    bn, _ = D.cach_cua_ban("TKCM-040")   # giờ 癸亥: 癸加癸 ở Ly 9
    (c,) = [x for x in M.cach_cuc(bn)[9] if x.quy_tac == "L4D-HC-26"]
    assert "网高" in c.ghi_chu and "bò ra được" in c.ghi_chu
    (c,) = [x for x in M.cach_cuc(bn, tham_so=ThamSo(V41="b"))[9] if x.quy_tac == "L4D-HC-26"]
    assert "网高" in c.ghi_chu and "không dùng được" in c.ghi_chu


# ---------- N7: bất biến 1.080 bàn ----------
SO_BAN = {  # số bàn có ít nhất một cách mang tên đó (không có trụ năm / tháng / ngày)
    "三奇之灵": 588, "三奇入墓": 469, "三奇受刑": 776, "三奇得使": 352, "三奇贵人升殿": 371, "上格": 119, "云遁": 45, "人假": 11,
    "人遁": 12, "伏吟": 346, "伏宫格": 119, "休诈": 154, "六仪击刑": 940, "刑格": 124, "反吟": 220, "合格": 132, "地假": 148,
    "地遁": 32, "大格": 134, "天假": 59, "天显时格": 108, "天网四张": 240, "天遁": 40, "太白入荧": 120, "奇仪相合": 430,
    "奇游禄位": 344, "悖格": 262, "时干入墓": 162, "时干加庚": 160, "时格": 200, "朱雀投江": 114, "欢怡": 390, "玉女守门": 136,
    "白虎猖狂": 122, "真诈": 167, "破格": 122, "神假": 44, "神遁": 20, "腾蛇夭矫": 124, "荧入太白": 120, "虎遁": 20, "贼格": 120,
    "重诈": 148, "门宫和义": 720, "门迫": 720, "青龙返首": 123, "青龙逃走": 120, "风遁": 36, "飞宫格": 121, "飞鸟跌穴": 119,
    "鬼假": 53, "鬼遁": 25, "龙遁": 100}


def test_bat_bien_1080_ban():
    n, so_cap, vai, ma = Counter(), Counter(), Counter(), set()
    for c in CUC_1080:
        bn = lap_ban(*c)
        kq = M.cach_cuc(bn)
        ds = list(kq.tat_ca())
        n.update({x.ten for x in ds if x.loai in ("cat", "hung")})
        ma |= {x.quy_tac for x in ds}
        assert kq[5] == () and all(x.nguon for x in ds)
        ku = [x for x in ds if x.loai == "khac_ung"]
        so_cap[len(ku)] += 1
        vai[tuple(sorted({x.vai for x in ku}))] += 1
        # mỗi cung có đúng (số can trên × số can dưới) ô khắc ứng, mỗi ô đủ lời hai sách
        for p in VONG_8:
            o = bn[p]
            mong = {f"{t}加{d}" for t in (o.thien_can, o.thien_can_ky) if t for d in (o.dia_can, o.dia_can_ky) if d}
            assert {x.doi_tuong for x in kq[p] if x.loai == "khac_ung"} == mong
            assert [x.ten for x in kq[p] if x.loai == "mon_ung"][0] == f"{o.mon}加{o.mon_goc}"
        assert all(len(x.loi) == 2 and all(loi for _, loi in x.loi) for x in ku)
        assert sum(x.loai == "mon_ung" for x in ds) == 26   # 8 ô môn + môn gốc, 9 ô môn + can thiên bàn, 9 ô môn + can địa bàn
    assert dict(n) == SO_BAN
    assert so_cap == {10: 840, 11: 240}          # 8 cặp gốc + cặp của Thiên Cầm + cặp với can Trung 5 gửi Khôn 2
    # nhãn chính / tham khảo chỉ có ở 240 bàn mà Thiên Nhuế hoặc Thiên Cầm là Trực Phù
    assert sum(v for k, v in vai.items() if "chính" in k) == 240 and sum(v for k, v in vai.items() if "chưa phân" in k) == 840
    assert all(("chính" in k) == ("tham khảo" in k) for k in vai)
    # mã không ra ở mặc định: quy ước chung, tên ô theo KNCM (V42 b), giá trị (b) của V38, V39, V40, cách cần trụ
    assert set(M.NGUON) - ma == {f"L4D-QU-0{i}" for i in range(1, 6)} | {f"L4D-KK-0{i}" for i in range(1, 10)} | {
        "L4D-CC-04", "L4D-CC-09BK", "L4D-CC-09D", "L4D-HC-13", "L4D-HC-14", "L4D-HC-15", "L4D-HC-16", "L4D-HC-27"}


def test_cach_theo_tru_tren_1080_ban():
    n = dem_ten(nam="乙亥", thang="壬午", ngay="己巳")
    assert (n["岁格"], n["月格"], n["日格"], n["飞干格"], n["年干加庚"], n["月干加庚"]) == (132, 119, 124, 121, 133, 122)
    assert n["悖格"] == 538 and n["五不遇时"] == 108   # ngày 己: giờ 乙丑 (6 / 60 giờ × 18 cục)
    kq = M.cach_cuc(lap_ban("阳", 1, "乙丑"))
    assert {m for m, _ in kq.chua_xet} == {"L4D-HC-13", "L4D-HC-14", "L4D-HC-15", "L4D-HC-27"}


def test_thien_vong_moi_gio_khong_rieng_quy_hoi():
    co = [c for c in CUC_1080 if M.cach_cuc(lap_ban(*c)).tim("天网四张")]
    assert len(co) == 240 and sum(c[2] == "癸亥" for c in co) == 18


# ---------- cách đọc đã duyệt ----------
def test_cap_chinh_tham_khao_khi_nhue_cam_la_truc_phu():
    for c in CUC_1080:
        bn = lap_ban(*c)
        p = next(q for q in VONG_8 if bn[q].thien_can_ky)
        ku = [x for x in M.cach_cuc(bn)[p] if x.loai == "khac_ung"]
        phu = bn.cuc.truc_phu
        if phu not in "芮禽":
            assert {x.vai for x in ku} == {"chưa phân"}
            continue
        can_phu = bn[p].thien_can if phu == "芮" else bn[p].thien_can_ky
        for x in ku:
            assert x.vai == ("chính" if x.doi_tuong[0] == can_phu else "tham khảo"), (c, x)


def test_khon_2_hai_dia_can_ngang_nhau():
    bn = lap_ban("阳", 3, "丁巳")   # dương 3: địa bàn Trung 5 là 庚, gửi Khôn 2
    ku = [x for x in M.cach_cuc(bn)[2] if x.loai == "khac_ung"]
    assert bn[2].dia_can_ky == "庚" and not bn[2].thien_can_ky
    assert len(ku) == 2 and {x.vai for x in ku} == {"ngang nhau"} and {x.doi_tuong[-1] for x in ku} == {bn[2].dia_can, "庚"}


def test_mon_gap_can_hien_ca_hai_lop():
    """TKCM-034 (tr.pdf 248): 「惊加戊…惊加辛」 là can địa bàn Khôn 2; 「杜加辛…杜加戊」 là can thiên bàn Chấn 3."""
    _, kq = D.cach_cua_ban("TKCM-034")
    lop = {x.ten: x.lop for p in (2, 3) for x in kq[p] if x.loai == "mon_ung"}
    assert lop["惊加戊"] == lop["惊加辛"] == "môn/địa" and lop["杜加辛"] == lop["杜加戊"] == "môn/thiên"
    assert lop["惊加死"] == "môn/môn gốc" and lop["杜加伤"] == "môn/môn gốc"


def test_phuc_cung_phi_cung_dung_chu_canh_mau():
    bn, kq = D.cach_cua_ban("TKCM-042")   # giờ 戊午 tuần 甲寅 (nghi tuần thủ 癸), 庚加戊 ở Ly 9 「宫中庚加戊为伏宫格」
    assert bn.cuc.nghi == "癸" and [c.doi_tuong for c in kq[9] if c.ten == "伏宫格"] == ["庚加戊"]
    for c in CUC_1080:
        for x in M.cach_cuc(lap_ban(*c)).tat_ca():
            if x.ten in ("伏宫格", "飞宫格"):
                assert x.doi_tuong == ("庚加戊" if x.ten == "伏宫格" else "戊加庚")


def test_thanh_long_phan_thu_mat_hieu_luc_o_chan_3():
    for c in CUC_1080:
        bn = lap_ban(*c)
        for x in (y for y in M.cach_cuc(bn).tim("青龙返首") if y.quy_tac == "L4D-CC-01"):
            hl = dict(x.hieu_luc)
            assert hl["地盘不为震三宫"] == (x.cung != 3) and x.du_hieu_luc == (hl["不遇门克宫"] and x.cung != 3)


def test_ngu_bat_ngo_thoi_phai_cung_am_duong():
    bn = lap_ban("阳", 1, "庚午")
    assert M.cach_cuc(bn, ngay="甲子").co(None, "五不遇时")        # 庚 khắc 甲, cùng dương
    assert not M.cach_cuc(bn, ngay="乙丑").co(None, "五不遇时")    # 庚 khắc 乙 nhưng khác âm dương (Chỉ Quy vẫn tính)


def test_thien_hien_thoi_moi_gio_giap():
    for c in CUC_1080:
        assert M.cach_cuc(lap_ban(*c)).co(None, "天显时格") == (c[2][0] == "甲")


# ---------- N6: so với lời tác giả ----------
# Dòng đáp án máy không ra; chữ đã đối chiếu với bản OCR ngày 12/11/2026 (bản chép từ ảnh và bản OCR cùng chữ): mã → lý do.
TEN_CO = "tên của sách khác (Kỳ Môn Chỉ Quy 「{}」), bảng TKCM và KNCM gọi ô {} là 「{}」; cặp can khớp máy"
LECH_CO_TEN = {
    "DBDA-T0209": TEN_CO.format("利阴害阳", "乙加戊", "阴害阳门"), "DBDA-T0463": TEN_CO.format("利阴害阳", "乙加戊", "阴害阳门"),
    "DBDA-T0963": TEN_CO.format("利阴害阳", "乙加戊", "阴害阳门"), "DBDA-T1105": TEN_CO.format("利阴害阳", "乙加戊", "阴害阳门"),
    "DBDA-K1332": TEN_CO.format("利阴害阳", "乙加戊", "阴害阳门"), "DBDA-K1847": TEN_CO.format("利阴害阳", "乙加戊", "阴害阳门"),
    "DBDA-T0597": TEN_CO.format("青龙合灵", "戊加乙", "青龙和会"), "DBDA-K0812": TEN_CO.format("青龙合灵", "戊加乙", "青龙和会"),
    "DBDA-K0683": "sách viết 「青龙合会」, bảng TKCM và KNCM gọi ô 戊加乙 là 「青龙和会」 (khác một chữ); cặp can khớp máy",
    "DBDA-K1934": TEN_CO.format("五神互合", "丁加壬", "奇仪相合 (KNCM; TKCM không đặt tên)"),
    "DBDA-T0713": "「淫荡之合」 là lời tác giả tự gọi cặp 壬加丁, không có trong bảng (ô 壬加丁: 干合蛇刑); cặp can khớp máy",
    "DBDA-K1659": "「淫荡之合」 là lời tác giả tự gọi cặp 壬加丁, không có trong bảng (ô 壬加丁: 干合蛇刑); cặp can khớp máy",
    "DBDA-K1420": "「网罗蒙头」 là tên học viên gọi cặp 壬加辛, không có trong bảng hai sách (ô 壬加辛: 腾蛇相缠)",
    "DBDA-K1435": "học viên gọi cặp 壬加辛 là 「网盖天牢」; theo bảng đó là tên ô 癸加辛, ô 壬加辛 là 腾蛇相缠",
    "DBDA-T0094": "sách gọi cặp 辛加癸 là 「网盖天牢」; theo bảng đó là tên ô đảo 癸加辛, ô 辛加癸 là 天牢华盖",
    "DBDA-T1265": "sách viết 「华盖天牢」 cho cặp 辛加癸; bảng ghi 天牢华盖 (đảo chữ)",
    "DBDA-T0430": "sách gọi cả 壬加庚 (Tốn 4) lẫn 庚加壬 (Càn 6) là 移荡格; theo bảng chỉ 庚加壬 là 上格 / 移荡格, ô 壬加庚 là 太白擒蛇",
    "DBDA-K0374": "sách gọi cặp 丙加己 là 「火悖地户」; theo bảng đó là tên ô đảo 己加丙, ô 丙加己 là 火悖入刑",
    "DBDA-K1689": "sách in 「大悖入刑」 cho cặp 丙加己 (bảng: 火悖入刑) — in nhầm 火 thành 大, bản OCR cũng ra 大",
    "DBDA-K1621": "sách gọi cặp 戊加己 là 「青龙入天牢」; theo bảng đó là tên ô 戊加壬, ô 戊加己 là 贵人入狱",
    "DBDA-T1083": "「庚格」 ở đây là phép định ứng kỳ theo can trên / dưới 庚 (庚加癸 → ngày 癸), thuộc L5; cung đó không có 年 / 月 / 日 / 时格",
    "DBDA-T1100": "sách tính 日格 theo ngày hỏi lại (己巳), không phải ngày lập bàn (丁) — 庚加己 có trên bàn nhưng 己 không phải can ngày của bàn",
    "DBDA-K2185": "sách gọi 庚加壬 là 年格 theo năm mệnh (甲辰壬) của người được hỏi; L4 chỉ xét can năm của bàn (年命 thuộc L5)",
    "DBDA-K2196": "sách gọi 庚加壬 là 年格 theo năm mệnh (甲辰壬) của người được hỏi; L4 chỉ xét can năm của bàn (年命 thuộc L5)",
    "DBDA-K1421": "học viên viết 「伤加惊」 khi 伤门 ở Khôn 2 (môn gốc 死门): theo bàn là 伤加死; 惊门 là môn gốc Đoài 7",
}
KET_QUA = {r["ma"]: D.so_dong(r) for r in D.DAP_AN_L4}


@pytest.mark.parametrize("r", D.DAP_AN_L4, ids=lambda r: r["ma"])
def test_dap_an_l4_khop_hoac_lech_co_ten(r):
    kq, ghi = KET_QUA[r["ma"]]
    if kq == LECH:
        assert r["ma"] in LECH_CO_TEN, f"{r['ma']} {r['ban']} tr.pdf {r['tr_pdf']} 「{r['cau_sach']}」 → {ghi}"
    elif kq == KHONG_SO:
        assert ghi
    else:
        assert kq == KHOP


def test_lech_co_ten_khong_thua():
    """Mỗi tên lệch phải ứng một dòng đang lệch thật (sửa mã làm dòng hết lệch thì phải gỡ tên)."""
    lech = {ma for ma, (kq, _) in KET_QUA.items() if kq == LECH}
    assert lech == set(LECH_CO_TEN) and all(len(v) > 20 for v in LECH_CO_TEN.values())


def test_so_khop_tung_sach():
    """Số dòng khớp / lệch / không so được của từng sách (báo ở BAN_GIAO phiên 12/11/2026 (2)); đổi thì phải biết vì sao."""
    c = Counter((r["sach"], KET_QUA[r["ma"]][0]) for r in D.DAP_AN_L4)
    assert len(D.DAP_AN_L4) == 1047
    # Lượt 5 (06/12/2026): gỡ cờ in_nghi_sai của DBDA-T0980 (上格) và DBDA-K1757 (休诈) → hai dòng thành so được và khớp.
    assert (c["TKCM", KHOP], c["TKCM", LECH], c["TKCM", KHONG_SO]) == (487, 11, 17)
    assert (c["KNCM", KHOP], c["KNCM", LECH], c["KNCM", KHONG_SO]) == (510, 14, 8)


def test_moi_dong_khac_ung_doc_duoc_deu_khop():
    """Dòng 「X加Y」 (cặp can, môn với môn, môn với can): chỉ 1 dòng lệch có tên; không dòng nào bị bỏ vì không đọc được cặp."""
    ku = [r for r in D.DAP_AN_L4 if r["loai"] == "khac_ung"]
    assert [r["ma"] for r in ku if KET_QUA[r["ma"]][0] == LECH] == ["DBDA-K1421"]
    assert not [r["ma"] for r in ku if "không đọc được" in KET_QUA[r["ma"]][1]]


@pytest.mark.parametrize("ma,ten,cung", [("DBDA-T0692", "伏宫格", 9), ("DBDA-K0088", "天网四张", 2), ("DBDA-K1035", "三奇得使", 1),
                                          ("DBDA-T0829", "地假", 6), ("DBDA-K0703", "人遁", 4), ("DBDA-T0647", "云遁", 1)])
def test_dong_tieu_bieu_cua_cho_da_duyet(ma, ten, cung):
    """Dòng đại diện cho các chỗ anh Dũng duyệt 12/11/2026: 伏宫格 khi nghi tuần thủ không phải 戊, 天网四张 ngoài giờ 癸亥,
    三奇得使 theo KNCM, 地假 với 六合, 人遁 không cần địa 乙, 云遁."""
    r = next(x for x in D.DAP_AN_L4 if x["ma"] == ma)
    _, kq = D.cach_cua_ban(r["ban"])
    assert KET_QUA[ma][0] == KHOP and kq.co(cung, ten)


def test_bo_so_doc_ket_qua_may():
    """Bộ so không tự tính: đưa cho nó một kết quả rỗng thì dòng khớp phải thành lệch."""
    r = next(x for x in D.DAP_AN_L4 if x["ma"] == "DBDA-T0692")
    bn, kq = D.cach_cua_ban(r["ban"])
    rong = M.CachCucBanDB(kq.gio, (), {p: () for p in range(1, 10)}, ())
    assert D.so_cach(r, bn, rong, [9])[0] == LECH
    r2 = next(x for x in D.DAP_AN_L4 if x["loai"] == "khac_ung" and KET_QUA[x["ma"]][0] == KHOP and x["cung"])
    assert D.so_khac_ung(r2, bn, rong, D.doc_cung(r2["cung"]))[0] == LECH

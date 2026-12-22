# -*- coding: utf-8 -*-
"""L3 Phi Bàn — tiêu chí T3–T8 của KE_HOACH_L3_PHI_BAN.md.

Đáp án: du-lieu-kiem-thu/CQ_L3_dap_an.csv (cong_cu/so_hoa_l3_cq.py), 4 lớp: quy-tac (bảng, câu quy tắc của sách),
tac-gia (lời luận 25 ví dụ quyển 38), hieu-dinh (chú người hiệu đính), phan-mem (phần mềm Lưu Kim Lượng).
"""
from datetime import datetime, timedelta, timezone
from functools import lru_cache

import pytest
from conftest import QUY_TAC, doc_csv

from kmdg import lap_ban_tu_thoi_diem
from kmdg.bien_the import ThamSo
from kmdg.co_so import CHI, HANH_CUNG, LUC_THAP, MON_9, SAO
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import (NGUON, buc_che, cung_khong, hanh_cua, kich_hinh, mon_cung, nhap_mo, sinh_khac,
                                tam_ky_nhap_mo, thoi_can_nhap_mo, tinh_mon_nhap_mo, trang_thai, tuan_khong, vuong_suy,
                                vuong_suy_bang)
from kmdg.loi import ChuaCoNguon

DA = doc_csv("CQ_L3_dap_an.csv")
VD = {r["stt"]: r for r in doc_csv("CQ_vi_du_38.csv")}
QT3 = {r["ma"]: r for r in doc_csv("quy_tac_L3.csv", QUY_TAC)}
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]


def dong(loai, *lop):
    ds = [r for r in DA if r["loai"] == loai and (not lop or r["lop"] in lop)]
    assert ds, loai
    return ds


def ten(r):
    return f"{r['ma']}-tr{r['trang_pdf']}-{r['lop']}"


@lru_cache(maxsize=None)
def ban(don, cuc, gio, v17="a"):
    return lap_ban(don, cuc, gio, ThamSo(V17=v17))


def ban_vd(stt):
    v = VD[str(stt)]
    b = ban(v["don"], int(v["cuc"]), v["gio"])
    return b, trang_thai(b, v["ngay"], v["thang"]), v


def o_cung(b, cung, doi_tuong):
    """Giá trị trên bàn của loại đối tượng ('sao', 'mon', 'can', 'than') tại cung."""
    o = b[cung]
    return {"sao": o.thien_sao, "mon": o.mon, "can": o.thien_can, "than": o.thien_than}[doi_tuong.split(":")[0]]


# ---------- T3: bảng, câu quy tắc của sách ----------
@pytest.mark.parametrize("r", dong("tuan_khong"), ids=ten)
def test_tuan_khong_bang(r):
    """CQ tr.pdf 20 [in 5]: mọi can chi trong tuần đều có cùng hai chi tuần không."""
    i = LUC_THAP.index(r["doi_tuong"])
    assert {tuan_khong(LUC_THAP[i + k]) for k in range(10)} == {r["dap_an"]}


def test_trung_5_khong_bao_gio_trong():
    assert all(5 not in cung_khong(g) for g in LUC_THAP)


@pytest.mark.parametrize("r", dong("kich_hinh"), ids=ten)
def test_kich_hinh(r):
    """CQ tr.pdf 39 [in 24] và tr.pdf 199 [in 184] cho cùng 6 cung."""
    assert [p for p in range(1, 10) if kich_hinh(r["doi_tuong"], p)] == [int(r["dap_an"])]


@pytest.mark.parametrize("r", dong("tam_ky_nhap_mo"), ids=ten)
def test_tam_ky_nhap_mo_theo_V26(r):
    ts = ThamSo(V26=r["bien_the"].split("=")[1])
    can = {int(x) for x in r["dap_an"].split(";")}
    assert {p for p in range(1, 10) if tam_ky_nhap_mo(r["doi_tuong"], p, ts)} == can


@pytest.mark.parametrize("r", dong("thoi_can_nhap_mo"), ids=ten)
def test_thoi_can_nhap_mo(r):
    assert thoi_can_nhap_mo(r["doi_tuong"]) == (r["dap_an"] == "co")


def test_thoi_can_nhap_mo_dung_5_gio():
    assert {g for g in LUC_THAP if thoi_can_nhap_mo(g)} == {"戊戌", "壬辰", "丙戌", "癸未", "丁丑"}


@pytest.mark.parametrize("r", dong("tinh_mon_nhap_mo"), ids=ten)
def test_tinh_mon_nhap_mo(r):
    assert [p for p in range(1, 10) if tinh_mon_nhap_mo(r["doi_tuong"], p)] == [int(r["dap_an"])]


@pytest.mark.parametrize("r", dong("vuong_suy_bang"), ids=ten)
def test_vuong_suy_bang_4_mua(r):
    """CQ tr.pdf 222 [in 207]: ba tháng của mỗi mùa (L3-VS-03) cho cùng một ô."""
    thang = {"春": "寅卯辰", "夏": "巳午未", "秋": "申酉戌", "冬": "亥子丑"}[r["vao"]]
    assert {vuong_suy_bang(r["doi_tuong"], c) for c in thang} == {r["dap_an"]}


@pytest.mark.parametrize("r", dong("vuong_suy_sao_ca"), ids=ten)
def test_vuong_suy_sao_theo_cau_ca(r):
    """CQ tr.pdf 23 [in 8]: Thiên Bồng 相 tháng 10–11, 旺 tháng 1–2, 休 tháng 4–5 (V27 a, mặc định)."""
    chi = CHI[(int(r["vao"]) + 1) % 12]  # tháng 1 = Dần
    assert vuong_suy("sao:" + r["doi_tuong"], chi) == (r["dap_an"], "L3-VS-02")


def test_V27_doi_ket_qua():
    """Hai cách của CQ ngược nhau: Thiên Bồng tháng Giêng — câu ca 旺, bảng 4 mùa 废."""
    assert vuong_suy("sao:蓬", "寅", ThamSo(V27="a"))[0] == "旺"
    assert vuong_suy("sao:蓬", "寅", ThamSo(V27="b")) == ("废", "L3-VS-01")
    assert vuong_suy("sao:蓬", "辰", ThamSo(V27="a"))[0] == "囚"  # tháng Thổ của câu ca: Thổ khắc Thủy


@pytest.mark.parametrize("r", dong("mon_cung", "quy-tac"), ids=ten)
def test_mon_cung_quy_tac(r):
    """Câu bức/chế tr.pdf 40 [in 25] và bảng môn–cung quyển 37 tr.pdf 235–244 (71 ô)."""
    m, p = r["doi_tuong"], int(r["cung"])
    assert (buc_che(m, p) if r["dap_an"] in "迫制" else mon_cung(m, p)) == r["dap_an"]


def test_quyen_37_du_71_o():
    o = {(r["doi_tuong"], r["cung"]) for r in dong("mon_cung", "quy-tac") if 235 <= int(r["trang_pdf"]) <= 244}
    assert len(o) == 71 and ("景", "5") not in o  # sách không có ô 景加中 (ảnh tr.pdf 243–244)


@pytest.mark.parametrize("r", dong("ngam_cach"), ids=ten)
def test_phuc_phan_ngam_cach_quyen_37(r):
    """Môn và sao cùng gốc: ở cung gốc → 伏吟格, ở cung đối xung → 返吟格; trường hợp đó có trên bàn Phi Bàn và
    trang_thai() gọi đúng tên."""
    mon, sao, p = r["doi_tuong"][0], r["doi_tuong"][1], int(r["cung"])
    goc = MON_9.index(mon) + 1
    assert SAO.index(sao) + 1 == goc and p == (goc if r["dap_an"] == "伏吟格" else 10 - goc)
    tung_phan = r["dap_an"][:2]  # 伏吟格 → từng phần đều 伏吟; 返吟格 → đều 返吟
    for k in TAT_CA_BAN:
        b = ban(*k)
        if b[p].mon == mon and b[p].thien_sao == sao:
            tt = trang_thai(b)
            assert tt.co(p, r["dap_an"]) and tt.co(p, tung_phan, f"sao:{sao}") and tt.co(p, tung_phan, f"mon:{mon}")
            return
    pytest.fail(f"không bàn nào có {mon}+{sao} ở cung {p}")


# ---------- T4: lời tác giả, người hiệu đính ----------
@pytest.mark.parametrize("r", dong("phuc_phan", "tac-gia"), ids=ten)
def test_tac_gia_phuc_ngam(r):
    _, tt, _ = ban_vd(r["vi_du"])
    assert tt.phuc_ngam == set(r["dap_an"].split(","))
    assert any(t.doi_tuong == "ban" and t.ten == "伏吟" for t in tt.toan_ban) == (len(tt.phuc_ngam) == 3)


@pytest.mark.parametrize("r", dong("mon_cung", "tac-gia", "hieu-dinh"), ids=ten)
def test_tac_gia_mon_cung(r):
    m, p = r["doi_tuong"], int(r["cung"])
    if r["vi_du"]:
        b, tt, _ = ban_vd(r["vi_du"])
        assert b[p].mon == m, "bàn không có môn ở cung tác giả nói"
        assert tt.co(p, r["dap_an"], f"mon:{m}")
    assert (buc_che(m, p) if r["dap_an"] in "迫制" else mon_cung(m, p)) == r["dap_an"]


@pytest.mark.parametrize("r", dong("vuong_suy", "tac-gia"), ids=ten)
def test_tac_gia_vuong_suy(r):
    """Các câu 秉令/旺/旺相 đều là trường hợp cùng hành với tháng → 相 ở cả hai giá trị của V27."""
    b, tt, v = ban_vd(r["vi_du"])
    p, dt = int(r["cung"]), r["doi_tuong"]
    assert o_cung(b, p, dt) == dt.split(":")[1] and v["thang"][1] == r["vao"]
    assert tt.co(p, r["dap_an"], dt)
    for v27 in "ab":
        assert vuong_suy(dt, r["vao"], ThamSo(V27=v27))[0] == r["dap_an"]


@pytest.mark.parametrize("r", dong("sinh_khac_cung", "tac-gia"), ids=ten)
def test_tac_gia_sinh_khac_voi_cung(r):
    b, tt, _ = ban_vd(r["vi_du"])
    p, dt = int(r["cung"]), r["doi_tuong"]
    assert o_cung(b, p, dt) == dt.split(":")[1]
    assert sinh_khac(hanh_cua(dt), HANH_CUNG[p]) == r["dap_an"] and tt.co(p, r["dap_an"], dt)


# ---------- T5: phần mềm Lưu Kim Lượng ----------
def test_phan_mem_tuan_khong_gio_25_vi_du():
    ds = dong("tuan_khong_gio", "phan-mem")
    assert len(ds) == 25
    assert [tuan_khong(VD[r["vi_du"]]["gio"]) for r in ds] == [r["dap_an"] for r in ds]


@pytest.mark.parametrize("r", dong("cung_khong_gio", "phan-mem") + dong("dich_ma_cung", "phan-mem"), ids=ten)
def test_phan_mem_dau_khong_ma_vi_du_1_5(r):
    _, tt, _ = ban_vd(r["vi_du"])
    dau = "空" if r["loai"] == "cung_khong_gio" else "马"
    cung = [p for p in range(1, 10) if any(t.ten == dau and "ngày" not in t.ghi_chu for t in tt[p])]
    assert cung == sorted(int(x) for x in r["dap_an"].split(";"))


# ---------- T6: tính chất trên 1.080 bàn ----------
def test_1080_phuc_ngam_ca_ban():
    """Cả bàn phục ngâm đúng ở giờ Giáp và giờ 癸亥 (Trực Sử đi 9 bước về cung tuần thủ, L1-TP-09);
    chỉ sao (và thần) phục ở 5 giờ can trùng nghi tuần thủ."""
    ca, chi_sao = set(), set()
    for k in TAT_CA_BAN:
        p = trang_thai(ban(*k)).phuc_ngam
        if p == {"sao", "than", "mon"}:
            ca.add(k)
        elif p == {"sao", "than"}:
            chi_sao.add(k)
    assert ca == {k for k in TAT_CA_BAN if k[2][0] == "甲" or k[2] == "癸亥"} and len(ca) == 126
    assert chi_sao == {k for k in TAT_CA_BAN if k[2] in ("戊辰", "己卯", "庚寅", "辛丑", "壬子")} and len(chi_sao) == 90


def test_1080_khong_co_phan_ngam_ca_ban():
    """Phi Bàn dời đều (V17 a): không bàn nào phản ngâm cả bàn, mỗi bàn có 0 hoặc 1 sao phản ngâm; V17 (b) thì có."""
    dem = {}
    for k in TAT_CA_BAN:
        tt = trang_thai(ban(*k))
        assert not tt.phan_ngam
        n = sum(t.ten == "返吟" and t.doi_tuong.startswith("sao:") for t in tt.tat_ca())
        dem[n] = dem.get(n, 0) + 1
    # sao gốc n tới cung n + d; phản ngâm khi n + d ≡ 10 − n (mod 9): đúng một n khi d ≠ 0 (216 bàn có d = 0)
    assert dem == {0: 216, 1: 864}
    assert sum(trang_thai(ban(*k, v17="b")).phan_ngam >= {"sao"} for k in TAT_CA_BAN) == 60


# ---------- T7: mọi trạng thái kèm mã quy tắc và nguồn ----------
def test_nguon_khop_bang_quy_tac_L3():
    assert set(NGUON) <= set(QT3)
    for ma, nguon in NGUON.items():
        r = QT3[ma]
        assert nguon == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", ma


def test_moi_trang_thai_co_nguon_1080_ban():
    dem = {}
    for k in TAT_CA_BAN:
        tt = trang_thai(ban(*k), ngay=k[2], thang="丙寅")
        for t in tt.tat_ca():
            assert t.quy_tac in NGUON and t.nguon
            dem[t.quy_tac] = dem.get(t.quy_tac, 0) + 1
    # mỗi quy tắc đều có mặt ít nhất một lần (L3-TK-01 là bảng chi, trạng thái ghi theo L3-TK-02)
    assert set(dem) == set(NGUON) - {"L3-TK-01"}, sorted(set(NGUON) - set(dem))


# ---------- T8: chỗ chưa có nguồn ----------
def test_thai_thuong_khong_xep_vuong_suy():
    with pytest.raises(ChuaCoNguon):
        vuong_suy("than:常", "寅")
    b = next(ban(*k) for k in TAT_CA_BAN if any(ban(*k)[p].thien_than == "常" for p in range(1, 10)))
    p = next(p for p in range(1, 10) if b[p].thien_than == "常")
    # Thái Thường vẫn có phục/phản ngâm (vị trí), nhưng không có vượng suy, sinh khắc (cần hành)
    assert not any(t.doi_tuong == "than:常" and t.quy_tac in ("L3-VS-01", "L3-VS-02", "L3-BC-03")
                   for t in trang_thai(b, thang="丙寅")[p])


def test_can_khac_nhap_mo_chua_co_nguon():
    assert nhap_mo("can:乙", 2) and nhap_mo("sao:蓬", 4) and nhap_mo("mon:中", 4)
    with pytest.raises(ChuaCoNguon):
        nhap_mo("can:庚", 8)


def test_trung_mon_va_canh_o_trung_5_ghi_la_suy():
    for k in TAT_CA_BAN:
        b = ban(*k)
        for p in range(1, 10):
            if b[p].mon == "中" or (b[p].mon == "景" and p == 5):
                t = [t for t in trang_thai(b)[p] if t.quy_tac == "L3-BC-02"]
                assert t and "suy" in t[0].ghi_chu


# ---------- Ghép L0 → L3 ----------
def test_lap_ban_tu_thoi_diem_co_trang_thai():
    kq = lap_ban_tu_thoi_diem(datetime(2016, 6, 1, 10, 0, tzinfo=timezone(timedelta(hours=8))))
    tt = kq.trang_thai
    assert (tt.gio, tt.ngay, tt.thang) == (kq.tu_tru.gio, kq.tu_tru.ngay, kq.tu_tru.thang)
    assert tt.khong_gio == tuan_khong(kq.tu_tru.gio) and tt.khong_ngay == tuan_khong(kq.tu_tru.ngay)

# -*- coding: utf-8 -*-
"""L5 ứng kỳ — tiêu chí T6 của KE_HOACH_L5_PHI_BAN.md: mốc tác giả có trong danh sách máy; lần kế tiếp đúng can chi
tác giả ghi. Đáp án: CQ_L5_dap_an.csv loại ung_ky (8 ví dụ). vd 10 là chứng cứ ngược (tác giả lấy lần thứ hai)."""
import pytest
from l5_chung import TAT_CA_BAN, dong, nc_vd

from kmdg.co_so import CAN, LUC_THAP
from kmdg.l2_phi_ban import lap_ban
from kmdg.l5_ung_ky import GIAP_CUA_NGHI, HOP, LOC, canh_cach, doan_so, gio_trong_ngay, ke_tiep, moc_ung_ky
from kmdg.l5_yeu_to import NguCanh

UK = dong("ung_ky", "tac-gia")
TANG = {"ngày": "ngày", "giờ": "giờ", "tháng": "tháng"}


def ds_vd(stt, dt=""):
    nc = nc_vd(stt)
    return nc, moc_ung_ky(nc, (dt,) if dt else ())


@pytest.mark.parametrize("r", UK, ids=lambda r: f"vd{r['vi_du']}-{r['doi_tuong']}-{r['tang']}")
def test_t6_moc_tac_gia_co_trong_danh_sach(r):
    moc, dt = r["doi_tuong"].split("|")
    nc, ds = ds_vd(r["vi_du"], dt)
    tang = "ngày" if r["tang"] == "giờ trong ngày" else r["tang"]
    co = [m for m in ds if m.moc == moc and m.tang == tang]
    assert co, (moc, tang, sorted({(m.moc, m.tang) for m in ds}))
    assert all(m.nguon for m in co)


@pytest.mark.parametrize("r", [r for r in UK if r["vi_du"] != "10"],
                         ids=lambda r: f"vd{r['vi_du']}-{r['doi_tuong']}-{r['tang']}")
def test_t6_lan_ke_tiep_dung_tac_gia(r):
    moc, dt = r["doi_tuong"].split("|")
    nc, ds = ds_vd(r["vi_du"], dt)
    if r["tang"] == "giờ trong ngày":
        ngay = next(x["dap_an"] for x in UK if x["vi_du"] == r["vi_du"] and x["tang"] == "ngày")
        assert gio_trong_ngay(ngay, moc) == r["dap_an"]
    else:
        m = next(m for m in ds if m.moc == moc and m.tang == r["tang"])
        assert m.lan_ke_tiep == r["dap_an"], (m, r["dap_an"])


def test_t6_vd10_chung_cu_nguoc():
    """vd 10 (tr.pdf 255): 「盖时之值使临乙，故应乙酉日」. Lần gặp kế tiếp của 乙 từ ngày 甲戌 là 乙亥 (+1); tác giả ghi
    乙酉 (+11), là lần thứ hai. Máy vẫn liệt kê mốc 乙; khác biệt ghi ở đáp án, không sửa luật."""
    r = next(r for r in UK if r["vi_du"] == "10")
    _, ds = ds_vd(10)
    m = next(m for m in ds if m.moc == "乙" and m.tang == "ngày" and m.ma == "L5-UK-02")
    assert (m.lan_ke_tiep, m.so_buoc) == ("乙亥", 1)
    assert r["dap_an"] == "乙酉" and ke_tiep("乙亥", "乙") == ("乙酉", 10)
    assert "chứng cứ ngược" in r["ghi_chu"]


def test_vd10_van_de_mo_may_chua_doi():
    """Anh Dũng quyết 05/11/2026: vd 10 để VẤN ĐỀ MỞ, chưa thêm mốc 'lần thứ n' hay 'chi khắc can', chờ tra thêm sách
    (KE_HOACH_L5_PHI_BAN.md mục 10). Test khóa hành vi hiện tại: muốn đổi phải có quyết định mới và sửa test này.
    - Mỗi (mã, phương pháp, mốc, tầng) chỉ ra 1 lần gặp (lần kế tiếp); không có 乙酉 cho mốc 乙 ở tầng ngày.
    - Sự kiện đã kiểm cho giả thuyết 'chi khắc can': trong 6 ngày Ất của vòng 60, chỉ 乙酉 có chi khắc can; 乙酉 là
      ngày Ất thứ hai sau 甲戌; ngày Mộc đầu tiên có chi Kim là 甲申 (+10), trước 乙酉 (+11)."""
    from dataclasses import fields
    _, ds = ds_vd(10)
    khoa = [(m.ma, m.phuong_phap, m.moc, m.tang) for m in ds]
    assert len(khoa) == len(set(khoa))
    assert not any(m.moc == "乙" and m.tang == "ngày" and m.lan_ke_tiep == "乙酉" for m in ds)
    # nguon_rieng (L5b quyển 7): chỉ là trang nguồn của mốc UK-08 từng mục, không phải mốc 'lần thứ n'
    assert {f.name for f in fields(ds[0])} == {"ma", "phuong_phap", "moc", "tang", "lan_ke_tiep", "so_buoc", "co",
                                              "nguon_rieng"}
    hanh = dict(zip("甲乙丙丁戊己庚辛壬癸", "木木火火土土金金水水")) | dict(zip("子丑寅卯辰巳午未申酉戌亥", "水土木木土火火土金金土水"))
    khac = dict(zip("木土水火金", "土水火金木"))
    chi_khac_can = [cc for cc in LUC_THAP if cc[0] == "乙" and khac[hanh[cc[1]]] == hanh[cc[0]]]
    assert chi_khac_can == ["乙酉"]
    assert ke_tiep("甲戌", "乙") == ("乙亥", 1) and ke_tiep("乙亥", "乙") == ("乙酉", 10)
    i = LUC_THAP.index("甲戌")
    moc_kim = [k for k in range(1, 61) if hanh[LUC_THAP[(i + k) % 60][0]] == "木"
               and hanh[LUC_THAP[(i + k) % 60][1]] == "金"]
    assert moc_kim[:2] == [10, 11]


def test_t6_dem_ket_qua():
    """8 ví dụ, 10 câu ứng kỳ: mốc có đủ 10/10; lần kế tiếp đúng 9/10 (trừ vd 10)."""
    assert len({r["vi_du"] for r in UK}) == 8 and len(UK) == 10


def test_canh_cach_moi_ban_dung_1_can():
    for d, c, g in TAT_CA_BAN:
        b = lap_ban(d, c, g)
        assert sum(b[p].thien_can == "庚" for p in range(1, 10)) == 1
        assert sum(b[p].dia_can == "庚" for p in range(1, 10)) == 1
        for ngay in ("甲子", "乙丑"):
            cg = canh_cach(b, ngay)
            assert cg.can in CAN and cg.ngay_duong == (ngay == "甲子")


def test_canh_cach_vd22_vd23():
    assert canh_cach(nc_vd(22).ban, "甲午").can == "乙"
    cg = canh_cach(nc_vd(23).ban, "己卯")
    assert (cg.can, cg.cung) == ("庚", 7)


def test_canh_cach_ca_ngay_am_duong_dao_chieu():
    """Ngày dương lấy can dưới thiên 庚, ngày âm lấy can trên địa 庚 (tr.pdf 54); hai cách cho kết quả khác nhau."""
    khac = 0
    for d, c, g in TAT_CA_BAN[::7]:
        b = lap_ban(d, c, g)
        p = next(p for p in range(1, 10) if b[p].thien_can == "庚")
        q = next(p for p in range(1, 10) if b[p].dia_can == "庚")
        assert canh_cach(b, "甲子").can == b[p].dia_can and canh_cach(b, "乙丑").can == b[q].thien_can
        khac += b[p].dia_can != b[q].thien_can
    assert khac > 0


def test_canh_ca_ai_dinh_co_canh_gia_at():
    b = nc_vd(22).ban
    cg = canh_cach(b, "甲午")
    assert any("乙庚为合" in x for x in cg.bat_cach) and any("vd 22" in x for x in cg.co)
    _, ds = ds_vd(22)
    m = [m for m in ds if m.ma == "L5-UK-01" and m.moc == "乙"]
    assert m and all(any("vd 22" in c for c in x.co) for x in m)


def test_ke_tiep_va_gio_trong_ngay():
    assert ke_tiep("甲子", "甲子") == ("甲子", 60)
    assert ke_tiep("甲子", "乙") == ("乙丑", 1)
    assert ke_tiep("甲子", "子") == ("丙子", 12)
    assert gio_trong_ngay("乙未", "辛") == "辛巳"
    assert gio_trong_ngay("甲子", "甲子") == "甲子"
    assert gio_trong_ngay("甲子", "癸") is None or gio_trong_ngay("甲子", "癸") == "癸酉"


def test_bang_loc_hop_nghi():
    for r in dong("loc"):
        assert LOC[r["doi_tuong"]] == r["dap_an"]
    for r in dong("hop"):
        assert HOP[r["doi_tuong"]] == r["dap_an"]
    assert GIAP_CUA_NGHI["辛"] == "甲午" and GIAP_CUA_NGHI["戊"] == "甲子"


def test_uk08_zei_lai_khu():
    nc = nc_vd(2)
    ds = moc_ung_ky(nc, (), "DT-ZL")
    p = next(p for p in range(1, 10) if nc.ban[p].thien_can == "庚")
    assert any(m.ma == "L5-UK-08" and m.moc == nc.ban[p].dia_can for m in ds)
    assert not any(m.ma == "L5-UK-08" for m in moc_ung_ky(nc, (), "DT-SB"))


def test_moi_moc_co_nguon_va_buoc_duong():
    for stt in (2, 11, 22):
        _, ds = ds_vd(stt)
        for m in ds:
            assert m.nguon and 1 <= m.so_buoc <= 60 and m.lan_ke_tiep in LUC_THAP


def test_doan_so():
    assert doan_so(1) == (1, 10, 100) and doan_so(4) == (4, 40, 400)

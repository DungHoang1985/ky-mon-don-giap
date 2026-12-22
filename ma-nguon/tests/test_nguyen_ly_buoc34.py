# -*- coding: utf-8 -*-
"""Bảng nguyên lý bước 3–4, phần dữ liệu (anh Dũng chốt 23 điểm theo phương án A, 18/12/2026 qua Thủy Còi;
bao-cao/nguyen-ly-3-truc/04-diem-can-anh-chon.md, phiếu GIAO_DU_LIEU_BUOC34.md).

Mỗi phép có ca cố ý sai phải trượt. Chỉ kiểm bảng vai / bảng cực tính / suy diễn thử nghiệm — không đụng lời luận web.
"""
import copy
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cong_cu import do_lech_nguyen_ly as DL  # noqa: E402
from cong_cu import lap_cuc_tinh_vai as CTV  # noqa: E402
from cong_cu import lap_nguyen_ly_vai as NL  # noqa: E402

GOC = Path(__file__).resolve().parents[2]

# Vai lệch trục 3 có chủ ý anh Dũng đã chốt (giữ khác cực tính SD-1). Bước 3–4 nhóm B đồng bộ hết 132 vai: danh sách rỗng.
LECH_T3_CHU_Y: set = set()


def _doc(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def bang():
    return _doc(NL.TEP)


@pytest.fixture(scope="module")
def ctv():
    return _doc(GOC / "quy-tac" / "cuc_tinh_vai.csv")


def _cuc(ctv):
    return {(r["he"], r["ma_muc"], r["phia"], r["vai"]): r["cuc_tinh"] for r in ctv}


def _lech_t3_ngoai_chu_y(bang, cuc) -> list:
    return [(r["ma_muc"], r["phia"], r["vai"], r["gia_tri_bang_vai"], r["gia_tri_so"]) for r in DL.do_lech(bang, cuc)
            if r["loai_lech"] == DL.T3 and (r["ma_muc"], r["vai"]) not in LECH_T3_CHU_Y]


# ---------------------------------------------------------------- nhóm B: 0 lệch trục 3
def test_khong_lech_truc3_ngoai_chu_y(bang, ctv):
    cuc = _cuc(ctv)
    assert _lech_t3_ngoai_chu_y(bang, cuc) == []
    sai = dict(cuc)                                     # ca cố ý sai: trả người đi đòi nợ về «bạn» như bảng cũ (trước B4)
    sai[("PB", "DT-TZ", "-", "讨")] = "ta"
    assert _lech_t3_ngoai_chu_y(bang, sai) == [("DT-TZ", "-", "讨", "phe_ta", "ta")]
    sai = dict(cuc)                                     # ca cố ý sai: luật sư về «cần hòa hợp» (B6 phương án B, anh không chọn)
    sai[("DB", "DB-GS", "原告", "律师")] = "mong_hop"
    assert len(_lech_t3_ngoai_chu_y(bang, sai)) == 1


def test_ma_phe_ta():
    """B4: mã cực tính «phe_ta» có trong miền, quy về bên xét phe_ta; suy diễn xét như thuoc (người cùng phía)."""
    from kmdg import suy_dien as S
    assert "phe_ta" in CTV.CUC and NL.CUC_T3["phe_ta"] == "phe_ta"
    assert S.TRONG_SO_CUNG["phe_ta"] == S.TRONG_SO_CUNG["thuoc"] and "phe_ta" in S.CUC_PHE_TA
    for he in ("PB", "DB"):
        for quan in ("a_sinh_b", "hoa", "b_khac_a", "b_sinh_a", "a_khac_b", "cung"):
            assert S.diem_quan_he(he, "DT-TZ", quan, "phe_ta", 1, 1) == S.diem_quan_he(he, "DT-TZ", quan, "thuoc", 1, 1)
            assert S.diem_quan_he(he, "DT-TZ", quan, "phe_ta_sai", 1, 1) is None   # ca cố ý sai: mã lạ không xét, kể cả cùng cung


# Ghi chú ngoại lệ phải giữ ở bảng cực tính (phương án A từng điểm B1, B3, B5): (hệ, mục) → cụm phải có trong ghi_chu
NGOAI_LE_B = {("MP", "MP-QC"): "giữ ngoại lệ đảo chiều", ("MP", "MP-MS"): "giữ ngoại lệ đảo chiều", ("MP", "MP-BL"): "giữ ngoại lệ đảo chiều",
              ("PB", "DT-MY"): "tiền lãi sinh vốn mới được", ("PB", "DT-XB"): "khóa tra bảng", ("PB", "DT-BU"): "khóa tra bảng",
              ("PB", "DT-KJ"): "khóa tra bảng", ("PB", "DT-TY"): "không cho thôi", ("DB", "DB-TY"): "không cho xuất ngũ",
              ("DB", "DB-DK"): "vẫn vay được"}


def _sai_ngoai_le(ctv) -> list:
    sai = []
    for (he, mm), cum in NGOAI_LE_B.items():
        ds = [r for r in ctv if (r["he"], r["ma_muc"]) == (he, mm) and r["ghi_chu"] != CTV.GC_BANG_VAI]
        if not ds or any(cum not in r["ghi_chu"] for r in ds):
            sai.append(f"{mm}: thiếu ghi chú «{cum}»")
    for r in ctv:   # suy diễn Minh Pháp nhận ghi chú MP-tr8 bằng startswith: thêm ghi chú B1 không được làm mất tiền tố
        if (r["he"], r["ma_muc"]) == ("MP", "MP-QC") and not r["ghi_chu"].startswith("MP-tr8"):
            sai.append("MP-QC: ghi chú mất tiền tố MP-tr8")
    return sai


def test_ghi_chu_ngoai_le_nhom_b(ctv):
    assert _sai_ngoai_le(ctv) == []
    gia = copy.deepcopy(ctv)                            # ca cố ý sai: xóa ghi chú khóa tra bảng của Khách tướng
    for r in gia:
        if r["ma_muc"] == "DT-KJ":
            r["ghi_chu"] = ""
    assert _sai_ngoai_le(gia) == ["DT-KJ: thiếu ghi chú «khóa tra bảng»"]


# ---------------------------------------------------------------- nhóm A: dòng bảng vai mới
# (hệ, mục, phía, vai) → (tên, trục 2, đối chiếu, trục 3, cực tính)
NHOM_A = {
    ("PB", "DT-ZF", "-", "天上"): ("quân giặc (thiên bàn)", "khach", "khach", "ben_kia", "doi"),
    ("PB", "DT-ZF", "-", "地上"): ("phe bạn (địa bàn)", "chu", "chu", "ta", "ta"),
    # tên 月建: Thủy Còi quyết 18/12/2026 sau kiểm mù, nhánh nl-buoc34-loi (trước gộp: «quan bộ (chi tháng)»)
    ("PB", "DT-WV", "-", "月建"): ("quan bộ (tháng — nguyệt kiến)", "sach_khong_dinh", "khong_ap", "ben_kia", "mong_hop"),
    ("PB", "DT-ZR", "-", "岁干"): ("can năm", "sach_khong_dinh", "khong_ap", "ben_kia", "mong_hop"),
    ("PB", "DT-ZR", "-", "月建"): ("quan bộ (tháng — nguyệt kiến)", "sach_khong_dinh", "khong_ap", "ben_kia", "mong_hop"),
    ("PB", "DT-HH", "-", "生门"): ("nguồn lợi (cửa Sinh)", "khong_ap", "khong_ap", "doi_tuong_cau", "mong_dat"),
    ("PB", "DT-SF", "-", "开门"): ("cửa quan (cửa Khai)", "sach_khong_dinh", "khong_ap", "trung_gian", "trong_tai"),
    ("PB", "DT-BH", "-", "庚格"): ("kỳ hạn bắt trộm (Canh cách)", "khong_ap", "khong_ap", "khong_xet", "trung"),
    ("PB", "DT-DU", "-", "蓬"): ("giặc cướp (sao Thiên Bồng ở cung trước)", "sach_khong_dinh", "khong_ap", "ben_kia", "doi"),
    ("PB", "DT-SU", "-", "蓬英柱"): ("kẻ xấu ở quán (sao Bồng, Anh, Trụ)", "sach_khong_dinh", "khong_ap", "ben_kia", "doi"),
    ("DB", "DB-DK", "-", "天盘星 (借贷)"): ("người đi vay (sao thiên bàn ở hướng đến)", "khach", "khach", "ta", "ta"),
    ("DB", "DB-DK", "-", "地盘星 (银行)"): ("bên cho vay (sao địa bàn ở hướng đến)", "chu", "chu", "ben_kia", "mong_hop"),
}
NHOM_A.update({("PB", "DT-QJ", "-", v): (t, "khong_ap", "khong_ap", "khong_xet", "trung")
               for v, t in (("天狱", "ngục trời (Tân địa bàn)"), ("壬", "lao đất (Nhâm)"), ("癸", "lưới đất (Quý)"))})
NHOM_A.update({("PB", "DT-YU", "-", v): (t, "khong_ap", "khong_ap", "khong_xet", "trung")
               for v, t in (("冲", "thần sấm (sao Thiên Xung)"), ("辅", "thần gió (sao Thiên Phụ)"), ("蓬", "thần nước (sao Thiên Bồng)"))})
NHOM_A.update({("PB", "DT-YW", "-", v): (t, "khong_ap", "khong_ap", "khong_xet", "trung")
               for v, t in (("禽", "chủ việc mưa (sao Thiên Cầm)"), ("柱", "thần mưa (sao Thiên Trụ)"), ("辅", "thần gió (sao Thiên Phụ)"),
                            ("冲", "thần sấm (sao Thiên Xung)"), ("英", "tia chớp (sao Thiên Anh)"),
                            ("芮", "mưa rào (sao Thiên Nhuế cưỡi long thần)"), ("任", "mưa vùng núi (sao Thiên Nhậm cưỡi long thần)"))})


def _sai_nhom_a(bang, ctv) -> list:
    ten = {(r["he"], r["ma_muc"], r["phia"], r["vai"]): r for r in ctv}
    dong = {(r["he"], r["ma_muc"], r["phia"], r["vai"]): r for r in bang}
    vai_ma = CTV.viec_cua_he()
    sai = []
    for k, mong in NHOM_A.items():
        r, c = dong.get(k), ten.get(k)
        if r is None or c is None:
            sai.append(f"{k}: thiếu dòng")
            continue
        co = (c["ten_vai"], r["t2_chu_khach"], r["dc_theo_ky_hieu"], r["t3_ben_xet"], c["cuc_tinh"])
        if co != mong:
            sai.append(f"{k}: {co} ≠ {mong}")
        sang_ma = (k[0], k[1], k[3]) in CTV.CHUYEN_SANG_MA and k[3] in vai_ma[k[0]][k[1]][1]   # đã gộp nhánh mã: ghi chú theo mã
        if r["trang_thai"] != "soat_tay" or "bước 3–4 A" not in r["ghi_chu"] or (c["ghi_chu"] != CTV.GC_BANG_VAI and not sang_ma):
            sai.append(f"{k}: thiếu soát tay / ghi chú bước 3–4")
    for k in ((("PB", "DT-WV", "-", "月建")), ("PB", "DT-ZR", "-", "岁干"), ("PB", "DT-HH", "-", "生门")):   # A2, A3: luật ở nhánh mã
        if k in dong and "nl-buoc34-loi" not in dong[k]["ghi_chu"]:
            sai.append(f"{k}: thiếu ghi chú luật lập ở nhánh nl-buoc34-loi")
    return sai


def test_nhom_a_dong_bang_vai(bang, ctv):
    assert len(NHOM_A) == 25
    assert _sai_nhom_a(bang, ctv) == []
    for mm, vai, cot, gt in (("DT-ZF", "天上", "t3_ben_xet", "ta"),          # ca cố ý sai: quân giặc thành phe bạn
                             ("DB-DK", "地盘星 (银行)", "dc_theo_ky_hieu", "khach"),   # ca cố ý sai: địa bàn ghi là khách
                             ("DT-WV", "月建", "ghi_chu", "")):             # ca cố ý sai: mất ghi chú bước 3–4
        gia = copy.deepcopy(bang)
        next(r for r in gia if (r["ma_muc"], r["vai"]) == (mm, vai))[cot] = gt
        assert _sai_nhom_a(gia, ctv), (mm, vai, cot)


def test_nhom_a_chi_o_bang_vai():
    """Vai nhóm A chỉ ở bảng vai: không là vai của mục ở mã luận, không có tên trên web (ten_vai_loi_thuong.csv)."""
    ten_web = {(r["ma_muc"], r["vai"]) for r in _doc(GOC / "quy-tac" / "ten_vai_loi_thuong.csv")}
    vai_ma = CTV.viec_cua_he()
    for he, mm, _, v in NHOM_A:
        if (he, mm, v) in CTV.CHUYEN_SANG_MA:   # A2 / A3: nhánh nl-buoc34-loi đưa vào mã luận + tên web
            continue
        assert (he, mm) in CTV.VAI_BANG_VAI and v in dict(CTV.VAI_BANG_VAI[(he, mm)]), (mm, v)
        assert (mm, v) not in ten_web and v not in vai_ma[he][mm][1], (mm, v)


# ---------------------------------------------------------------- A8, C2, C4, C5, dòng 12
def _sai_ghi_chu_c(bang) -> list:
    dong = {(r["ma_muc"], r["vai"]): r for r in bang}
    sai = []
    for v in ("休", "景", "伤"):   # dòng 12: vật đứng thay người hỏi mang chủ – khách của người hỏi (người hỏi đi đường: sách không định)
        r = dong[("DT-SL", v)]
        if r["t2_chu_khach"] != "sach_khong_dinh" or "vật đứng thay người hỏi" not in r["t2_nguon"]:
            sai.append(f"DT-SL {v}: trục 2 chưa đồng bộ quy ước lô 6")
    if "C5 A" not in dong[("DT-SL", "伤")]["ghi_chu"]:
        sai.append("DT-SL 伤: thiếu ghi chú C5")
    if not dong[("MP-TW", "六合")]["t1_la_ai"].startswith("người bỏ đi (Lục Hợp; sách gốc dùng chung"):
        sai.append("MP-TW 六合: trục 1 chưa theo C2")
    if "theo bài giảng" not in dong[("MP-TW", "太阴 (nữ)")]["t1_la_ai"]:
        sai.append("MP-TW 太阴: trục 1 chưa theo C2")
    for k in (("DT-RS", "访"), ("DT-TY", "官"), ("DB-TY", "官长")):
        if "C4 A" not in dong[k]["ghi_chu"]:
            sai.append(f"{k}: thiếu ghi chú C4")
    for v in ("货主", "购货"):
        if "A8" not in dong[("DB-QT", v)]["ghi_chu"]:
            sai.append(f"DB-QT {v}: thiếu ghi chú A8")
    return sai


def test_ghi_chu_c_va_dong_12(bang):
    assert _sai_ghi_chu_c(bang) == []
    gia = copy.deepcopy(bang)                           # ca cố ý sai: trả cửa Thương về «vật» không mang chủ – khách
    next(r for r in gia if (r["ma_muc"], r["vai"]) == ("DT-SL", "伤"))["t2_chu_khach"] = "khong_ap"
    assert _sai_ghi_chu_c(gia) == ["DT-SL 伤: trục 2 chưa đồng bộ quy ước lô 6"]


def test_bang_lech_buoc3_khop():
    """bao-cao/buoc-3 sinh lại từ dữ liệu hiện hành (do_lech_nguyen_ly.py --kiem)."""
    assert DL.main(["--kiem"]) == 0


# ---------------------------------------------------------------- vai A2 / A3 sang mã: không vai nào ra hai dòng
def _trung(rows) -> list:
    dem = {}
    for r in rows:
        k = (r["he"], r["ma_muc"], r["phia"], r["vai"])
        dem[k] = dem.get(k, 0) + 1
    return sorted(k for k, n in dem.items() if n > 1)


def test_khong_vai_hai_dong(monkeypatch):
    """Sau khi gộp nhánh mã nl-buoc34-loi (4 vai CHUYEN_SANG_MA vào vai của mục) mà chưa xóa chúng khỏi VAI_BANG_VAI, bảng cực tính
    vẫn không có vai nào ra hai dòng. Giả lập bằng cách thêm vai CHUYEN_SANG_MA vào vai mã của mục — chỉ vai mã chưa có (đã gộp
    19/12/2026: 4 vai có sẵn ở mã, cộng nữa thì chính giả lập sinh vai hai lần trong mã, không phải lỗi bảng)."""
    assert _trung(CTV.dong()) == []
    goc = CTV.viec_cua_he()

    def gia_lap():
        ra = {he: dict(ds) for he, ds in goc.items()}
        for he, mm, v in CTV.CHUYEN_SANG_MA:
            ten, vai, nguon = ra[he][mm]
            ra[he][mm] = (ten, list(vai) + ([v] if v not in vai else []), nguon)
        return ra
    monkeypatch.setattr(CTV, "viec_cua_he", gia_lap)
    sau = CTV.dong()
    assert _trung(sau) == [] and len(sau) == len(CTV.noi_dung().decode("utf-8").splitlines()) - 1
    assert {(r["he"], r["ma_muc"], r["vai"]) for r in sau if r["ghi_chu"] != CTV.GC_BANG_VAI} >= CTV.CHUYEN_SANG_MA   # lấy theo mã
    assert _trung(sau + [sau[0]]) == [(sau[0]["he"], sau[0]["ma_muc"], sau[0]["phia"], sau[0]["vai"])]   # ca cố ý sai: một vai hai dòng

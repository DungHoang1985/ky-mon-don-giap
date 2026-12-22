# -*- coding: utf-8 -*-
"""Bàn ví dụ Chuyển Bàn của KNCM (开悟之门) số hóa từ ảnh (lượt 2a: tr.pdf 107–270, lượt 2b: tr.pdf 271–434; KE_HOACH_L2_CHUYEN_BAN
mục 4, T4, T10). Cùng mẫu với test_so_hoa_vi_du_tkcm.py.

Kiểm: CSV trên đĩa đúng bằng kết quả script từ tệp chép (không cũ); tự kiểm 0 lỗi; mỗi bàn đủ trang, người lập,
chữ in tiêu đề; L0–L1 (tứ trụ, cục Tháo Bổ V32 a, tuần, Trực Phù, Trực Sử) khớp máy, trừ bàn lệch đã biết có tên;
bàn lệch cục xếp siêu thần phải ra đúng cục sách theo "tiết kế tiếp × nguyên của phù đầu"; bàn xếp trí nhuận / sai cục
phải KHÔNG ra theo siêu thần.
Phần L2 (9 ô) để lượt 3 so với mã `l2_chuyen_ban`.
"""
import re
from datetime import timedelta

import pytest
from conftest import doc_csv, gio_bk

from cong_cu.so_hoa_vi_du_tkcm import COT_BAN, COT_O, csv_chu, duong_dan, so_hoa
from kmdg.l0_lich import tiet_khi_tai, tu_tru
from kmdg.l1_cuc import cuc_cua, dinh_cuc_thao_bo, phu_dau_va_nguyen, tham_so_cuc

VAO, RA_BAN, RA_O = duong_dan("KNCM")
# Bản xuất công khai không có tệp chép (chữ sách): các ca so với tệp chép bị bỏ qua ở CI, ca so CSV với máy vẫn chạy.
# Ở kho đủ mà mất tệp chép thì LOI là None và các ca đó trượt.
BAN, O, LOI = so_hoa("KNCM", VAO.read_text(encoding="utf-8")) if VAO.exists() else (None, None, None)
BAN_CSV = doc_csv(RA_BAN.name)
CHI = "子丑寅卯辰巳午未申酉戌亥"


def _ten(*so):
    return {f"KNCM-{i:03d}" for i in so}


# Bàn lệch đã biết (xem ảnh lần hai 10/11/2026; lý do ghi ở cột lech_da_biet). Bàn lệch mới → test hỏng.
LECH_TU_TRU = {
    # 009: giờ sách ghi 19:20 lệch trụ giờ 丁酉; 017: sách in 18/3, ngày 丙寅 là 20/3;
    # 095, 109 (lượt 2b): giờ dương lịch đúng, người lập ghi sai trụ giờ (tác giả nêu ở tr.pdf 379, 420)
    "L0_ngay_duong_lich": _ten(9, 17, 95, 109),
    "L0_tru_thang": _ten(9),                     # sách ghi tháng 甲子 sau 小寒 3 ngày (người lập theo trí nhuận)
}
LECH_L1_CUC = {
    # tiết kế tiếp + nguyên theo phù đầu (thượng nguyên đến trước tiết 2–9 ngày); 099 chỉ ghi âm lịch (đổi tay)
    "L1_sieu_than": _ten(7, 29, 43, 45, 88, 89, 96, 99),
    "L1_tri_nhuan": _ten(9),                     # nhuận 大雪 1998 (học viên 王约生, sách ghi 「置闰法局」)
    "L1_sai_cuc": _ten(69, 108),                 # người lập định sai cục: 069 sai nguyên, 108 sai độn (tr.pdf 418)
}
LECH_TRUC_SU = {"L2_truc_su": _ten(40)}          # đếm sai cung Trực Sử, cả vòng môn lệch theo
LECH_L2 = {
    "L2_in_sai": _ten(12, 15, 16, 23, 25, 29, 31, 35, 36,                       # lượt 2a (ảnh phóng 400 dpi)
                      48, 57, 61, 82, 83, 93, 95, 96, 104, 105, 108, 109,       # lượt 2b (ảnh phóng 400 dpi)
                      118),                                                    # tr.pdf 436, thêm 11/11/2026
}
LECH_TIEU_DE = {"L2_in_sai_tieu_de": _ten(92)}   # câu tiêu đề in 「阴七局」, lưới và lời luận là Dương 7 (lượt 4, 10/11/2026)
NHOM = (LECH_TU_TRU, LECH_L1_CUC, LECH_TRUC_SU, LECH_L2, LECH_TIEU_DE)
# Sách không in đủ (không phải in sai): 005, 006 không in hàng thần; 033, 050, 107 phục ngâm không in can Trung 5;
# 072, 106 không in can Trung 5 ở ô 芮; 100 can Trung 5 chỉ in ở dòng sao.
IN_THIEU = _ten(5, 6, 33, 50, 72, 100, 106, 107)
# Bàn chỉ ghi âm lịch, ngày dương đổi tay (không nằm trong cột cong_lich) — dùng cho test giả thuyết siêu thần.
DOI_TAY = {"KNCM-099": "1974-12-06 17:30"}       # âm lịch 23/10 năm 甲寅, 「下午5点30分」 (tr.pdf 389)


def _hop(nhom):
    return set().union(*nhom.values())


def test_tu_kiem_khong_loi():
    assert LOI == []


def test_csv_dung_bang_tep_chep():
    """CSV trên đĩa = chạy lại script (tái lập; quên chạy script sau khi sửa tệp chép thì hỏng)."""
    assert RA_BAN.read_text(encoding="utf-8") == csv_chu(BAN, COT_BAN)
    assert RA_O.read_text(encoding="utf-8") == csv_chu(O, COT_O)


def test_pham_vi_luot_2a_2b():
    """118 bàn có lưới trong tr.pdf 107–436 (lượt 2a: 45 bàn ≤ tr.pdf 270; lượt 2b: 72 bàn tr.pdf 272–434;
    KNCM-118 tr.pdf 436 lượt 2b sót, thêm ở lượt 0b đáp án L3–L5, 11/11/2026), mỗi bàn 9 ô; mã liên tục, trang không giảm."""
    assert [b["ma"] for b in BAN] == [f"KNCM-{i:03d}" for i in range(1, 119)]
    assert all(107 <= b["tr_pdf"] <= 436 for b in BAN)
    assert sum(b["tr_pdf"] <= 270 for b in BAN) == 45 and BAN[45]["tr_pdf"] == 272
    assert [b["tr_pdf"] for b in BAN] == sorted(b["tr_pdf"] for b in BAN)
    assert len(O) == 9 * len(BAN)


@pytest.mark.parametrize("b", BAN_CSV, ids=lambda b: b["ma"])
def test_moi_ban_du_nguon(b):
    assert int(b["tr_in"]) == int(b["tr_pdf"]) - 28
    assert b["nguoi_lap"].split(" (")[0] in {"tác giả", "học viên", "sách dẫn"}
    assert b["tieu_de"] and b["don"] in "阳阴" and 1 <= int(b["cuc"]) <= 9 and len(b["gio"]) == 2


def test_ban_khai_bo_qua_tu_kiem():
    """30 bàn khai bỏ qua: 22 bàn in sai chữ (đều có mã L2_in_sai) + 8 bàn sách không in đủ (IN_THIEU)."""
    bo_qua = {b["ma"] for b in BAN_CSV if b["bo_qua_tu_kiem"]}
    assert bo_qua == LECH_L2["L2_in_sai"] | IN_THIEU
    assert len(bo_qua) == 30 and not LECH_L2["L2_in_sai"] & IN_THIEU


def test_bo_cuc_sao_tren():
    """2 bàn của học viên 周品基 (tr.pdf 330, 340) vẽ ô theo thứ tự sao + thiên can / môn + địa can: script phải
    đổi về cột chuẩn — môn nằm ở cột mon, địa can khớp địa bàn (đã qua tự kiểm), chữ in giữ nguyên."""
    o = {(x["ma"], x["cung"]): x for x in O}
    assert (o["KNCM-075", 2]["sao"], o["KNCM-075", 2]["thien_can"], o["KNCM-075", 2]["mon"],
            o["KNCM-075", 2]["dia_can"], o["KNCM-075", 2]["can_ky_5"]) == ("任", "己", "伤", "丙", "壬")
    assert (o["KNCM-079", 6]["sao"], o["KNCM-079", 6]["thien_can"], o["KNCM-079", 6]["mon"]) == ("芮禽", "丁辛", "景")
    assert o["KNCM-079", 6]["chu_in"] == "虎 / 芮丁 禽辛 / 景庚"


def test_danh_sach_lech_co_ly_do():
    co_lech = {b["ma"] for b in BAN_CSV if b["lech_da_biet"]}
    assert co_lech == set().union(*(_hop(n) for n in NHOM))


@pytest.mark.parametrize("b", [b for b in BAN_CSV if b["lech_da_biet"]], ids=lambda b: b["ma"])
def test_ma_lech_khop_danh_sach(b):
    """Mã ghi ở đầu mỗi lý do (`MÃ — lý do`) đúng bằng các nhóm có tên bàn này."""
    ma_ghi = set(re.findall(r"(?:^|; )(L\d_\w+) —", b["lech_da_biet"]))
    ma_test = {ma for n in NHOM for ma, ds in n.items() if b["ma"] in ds}
    assert ma_ghi == ma_test


@pytest.mark.parametrize("b", BAN_CSV, ids=lambda b: b["ma"])
def test_l1_tham_so_tu_cuc_sach_ghi(b):
    """Tuần, Trực Phù, Trực Sử, cung Trực Sử tính từ độn + cục + giờ sách ghi; trường sách không ghi thì không so
    (KNCM-002, -007 không nêu Trực Phù / Trực Sử). Tuần thủ ở 5 → Trực Phù 禽 (sách có chỗ gọi 芮, tr.pdf 236), Trực Sử 死."""
    t = tham_so_cuc(b["don"], int(b["cuc"]), b["gio"])
    if b["tuan"]:
        assert b["tuan"] == t.tuan_thu
    if b["truc_phu"]:
        assert b["truc_phu"] == t.truc_phu or {b["truc_phu"], t.truc_phu} == {"芮", "禽"}
    if b["truc_su"]:
        assert b["truc_su"] == ("死" if t.truc_su == "中" else t.truc_su)
    if b["cung_truc_su"]:
        ky = 2 if t.cung_truc_su == 5 else t.cung_truc_su
        assert (int(b["cung_truc_su_ky"]) == ky) == (b["ma"] not in _hop(LECH_TRUC_SU))


def _thoi_diem(cong_lich: str):
    """'YYYY-MM-DD HH:MM[~]' → giờ đó; 'YYYY-MM-DD 未时' → giữa thời thần đó (子时 → 00:00 ngày ghi);
    dạng khác → None."""
    if re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d~?", cong_lich):
        return gio_bk(cong_lich[:16])
    m = re.fullmatch(rf"(\d{{4}}-\d\d-\d\d) ([{CHI}])时", cong_lich)
    if m:
        return gio_bk(f"{m.group(1)} {CHI.index(m.group(2)) * 2:02d}:00")
    return None


CO_GIO = [b for b in BAN_CSV if _thoi_diem(b["cong_lich"])]


def test_so_ban_co_thoi_diem():
    """110 bàn so được L0: 78 bàn giờ:phút + 17 bàn "khoảng" (`~`) + 15 bàn chỉ ghi thời thần; 8 bàn còn lại là
    2 bàn giả định (002, 006), 2 bàn chỉ ghi âm lịch (044, 099), 2 bàn sách chỉ ghi ngày (051, 078) và 2 bàn năm
    1893, 1887 ngoài phạm vi de421 (101, 102)."""
    assert len(CO_GIO) == 110
    assert sum(b["cong_lich"].endswith("~") for b in CO_GIO) == 17
    assert sum(b["cong_lich"].endswith("时") for b in CO_GIO) == 15
    assert {b["ma"] for b in BAN_CSV} - {b["ma"] for b in CO_GIO} == _ten(2, 6, 44, 51, 78, 99, 101, 102)


@pytest.mark.parametrize("b", CO_GIO, ids=lambda b: b["ma"])
def test_l0_l1_tu_thoi_diem(b):
    """Giờ Bắc Kinh như sách ghi (bàn 1992–2002 và 2 bàn giờ sinh 1940, 1942; ngoài giai đoạn giờ mùa hè
    1986–1991). Cục so khi trụ ngày khớp
    (tiết lấy theo máy tại thời điểm sách ghi)."""
    tt = tu_tru(_thoi_diem(b["cong_lich"]))
    khop_tt = (tt.nam, tt.thang, tt.ngay, tt.gio) == (b["nam"], b["thang"], b["ngay"], b["gio"])
    assert khop_tt == (b["ma"] not in _hop(LECH_TU_TRU))
    if tt.ngay == b["ngay"]:
        c = dinh_cuc_thao_bo(tt.tiet_khi.ten, b["ngay"], b["gio"])
        assert ((c.don, c.cuc) == (b["don"], int(b["cuc"]))) == (b["ma"] not in _hop(LECH_L1_CUC))


@pytest.mark.parametrize("b", [b for b in BAN_CSV if b["ma"] in LECH_L1_CUC["L1_sieu_than"]], ids=lambda b: b["ma"])
def test_gia_thuyet_sieu_than(b):
    """Bàn xếp L1_sieu_than: cục sách ghi = tiết kế tiếp × nguyên của phù đầu; tiết kế tiếp giao trong vòng 9 ngày
    kể từ ngày lập (cùng cơ chế với 19 bàn TKCM)."""
    luc = _thoi_diem(DOI_TAY.get(b["ma"], b["cong_lich"]))
    tt = tu_tru(luc)
    assert (tt.nam, tt.thang, tt.ngay, tt.gio) == (b["nam"], b["thang"], b["ngay"], b["gio"])
    ke = tiet_khi_tai(tt.tiet_khi.ket_thuc + timedelta(hours=1))
    _, nguyen = phu_dau_va_nguyen(b["ngay"])
    assert cuc_cua(ke.ten, nguyen) == (b["don"], int(b["cuc"]))
    assert tt.tiet_khi.ket_thuc - luc < timedelta(days=9)
    c = dinh_cuc_thao_bo(tt.tiet_khi.ten, b["ngay"], b["gio"])
    assert (c.don, c.cuc) != (b["don"], int(b["cuc"]))


def test_ban_tri_nhuan_khong_phai_sieu_than():
    """KNCM-009 (置闰法局): siêu thần thường (tiết kế tiếp 大寒下 = Dương 6) không ra cục sách; cục sách Dương 4
    = 冬至下, tức 冬至 bị lùi một tiết do nhuận 大雪."""
    b = next(b for b in BAN_CSV if b["ma"] == "KNCM-009")
    tt = tu_tru(_thoi_diem(b["cong_lich"]))
    ke = tiet_khi_tai(tt.tiet_khi.ket_thuc + timedelta(hours=1))
    _, nguyen = phu_dau_va_nguyen(b["ngay"])
    assert (tt.tiet_khi.ten, ke.ten, nguyen) == ("小寒", "大寒", "下")
    assert cuc_cua(ke.ten, nguyen) != (b["don"], int(b["cuc"]))
    assert cuc_cua("冬至", nguyen) == (b["don"], int(b["cuc"]))


@pytest.mark.parametrize("b", [b for b in BAN_CSV if b["ma"] in LECH_L1_CUC["L1_sai_cuc"]], ids=lambda b: b["ma"])
def test_ban_sai_cuc_khong_phai_sieu_than(b):
    """KNCM-069, -108: cục sách ghi không ra theo Tháo Bổ (đã kiểm ở test_l0_l1_tu_thoi_diem) và cũng không ra theo
    siêu thần (tiết kế tiếp × nguyên của phù đầu). 069: sách Âm 5 = 立秋中, máy 立秋上 = Âm 2. 108: sách Dương 6,
    máy 夏至下 = Âm 6 (đúng số cục, sai độn; tác giả nêu ở tr.pdf 418)."""
    tt = tu_tru(_thoi_diem(b["cong_lich"]))
    ke = tiet_khi_tai(tt.tiet_khi.ket_thuc + timedelta(hours=1))
    _, nguyen = phu_dau_va_nguyen(b["ngay"])
    assert cuc_cua(ke.ten, nguyen) != (b["don"], int(b["cuc"]))
    c = dinh_cuc_thao_bo(tt.tiet_khi.ten, b["ngay"], b["gio"])
    mong = {"KNCM-069": ("立秋", "阴", 2), "KNCM-108": ("夏至", "阴", 6)}[b["ma"]]
    assert (tt.tiet_khi.ten, c.don, c.cuc) == mong

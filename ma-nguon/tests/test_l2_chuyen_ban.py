# -*- coding: utf-8 -*-
"""L1–L2 Chuyển Bàn (Dương Bàn, TKCM) — KE_HOACH_L2_CHUYEN_BAN mục 10, tiêu chí T2, T3, T4, T5, T6.

T2  Lưới 9 ô máy lập từ độn + cục + giờ sách ghi so với TKCM_ban_vi_du_o.csv, KNCM_ban_vi_du_o.csv, 5 phần mỗi ô
    (thần, môn, tập thiên can, sao, địa can), cho 234 bàn có cột khong_dung khác `tat_ca`. Ô sách in sai / in thiếu
    ghi tên từng ô ở O_LECH (phải nằm trong phép đã khai ở cột bo_qua_tu_kiem của tệp chép); ô lệch mới → test hỏng,
    ô ghi tên mà hết lệch → test cũng hỏng.
T3  Bất biến trên 1.080 bàn (18 cục × 60 giờ).
T4  Từ thời điểm sách ghi (giờ Bắc Kinh): tứ trụ, cục Tháo Bổ V32 (a), Trực Phù, Trực Sử khớp sách ở mọi bàn không
    đánh dấu khong_dung (không so bàn siêu thần, trí nhuận, lập sai — anh Dũng chốt 10/11/2026).
T5  V1, V2, V20, V32 là tham số có tên; giá trị chưa lập trình báo ChuaHoTro tiếng Việt; V32 (b) ra đúng cục các ví dụ
    TKCM tr.pdf 97–101.
T6  Chặn C6 ở L3 / L4 / L5 của CQ khi nhận bàn Chuyển Bàn (test C1–C7 theo cấu hình: test_to_hop.py).
"""
import re
from collections import Counter, defaultdict
from dataclasses import fields, replace

import pytest
from conftest import doc_csv, gio_bk

from kmdg.bien_the import BIEN_THE, ThamSo, bien_the_cua
from kmdg.chuyen_ban import KetQuaChuyenBan, lap_ban_tu_thoi_diem
from kmdg.co_so import BAT_THAN, CAN, LUC_THAP, MON_8, SAO, VONG_8
from kmdg.l1_cuc import dia_ban, tham_so_cuc
from kmdg.l2_chuyen_ban import BanChuyenBan, OChuyenBan, lap_ban
from kmdg.l2_phi_ban import O
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.loi import ChuaHoTro, ToHopCam
from kmdg.to_hop import CHUYEN_BAN_U1, PHI_BAN_U1B

CHI = "子丑寅卯辰巳午未申酉戌亥"
SACH = ("TKCM", "KNCM")
BAN = {s: doc_csv(f"{s}_ban_vi_du.csv") for s in SACH}
O_SACH: dict = defaultdict(dict)
for _s in SACH:
    for _r in doc_csv(f"{_s}_ban_vi_du_o.csv"):
        O_SACH[_r["ma"]][int(_r["cung"])] = _r
TAT_CA = [b for s in SACH for b in BAN[s]]
DUNG_LUOI = [b for b in TAT_CA if not b["khong_dung"].startswith("tat_ca")]

# Ô sách in sai / in thiếu (xem ảnh ở các lượt số hóa; lý do ghi ở cột bo_qua_tu_kiem): mã bàn → {phần: các cung lệch}.
# Phần: than, mon, thien_can, sao, dia_can, can_ky_5 (can Trung 5 in ở ô 2; thuộc phép tự kiểm dia_can).
O_LECH = {
    "TKCM-002": {"than": (7,)},           # hình 图二 tr.pdf 114 in 「太阳」 thay 「太阴」 (lượt 4 kiểm lại, 10/11/2026)
    "TKCM-010": {"thien_can": (2,)},      # 14 bàn TKCM: 10 bàn không in can Trung 5 cạnh 芮, 4 bàn in sai một chữ
    "TKCM-018": {"thien_can": (2,)},
    "TKCM-040": {"thien_can": (2,)},
    "TKCM-044": {"thien_can": (9,)},
    "TKCM-046": {"thien_can": (4, 7)},
    "TKCM-054": {"thien_can": (2,)},
    "TKCM-055": {"thien_can": (2,)},
    "TKCM-063": {"thien_can": (2,)},
    "TKCM-072": {"dia_can": (4,)},
    "TKCM-078": {"thien_can": (2,)},
    "TKCM-080": {"thien_can": (2,)},
    "TKCM-109": {"thien_can": (2,)},
    "TKCM-123": {"thien_can": (4,)},
    "KNCM-005": {"than": (1, 2, 3, 4, 6, 7, 8, 9)},  # sách không in hàng thần
    "KNCM-006": {"than": (1, 2, 3, 4, 6, 7, 8, 9), "thien_can": (2,)},
    "KNCM-012": {"thien_can": (1,), "sao": (1,)},
    "KNCM-015": {"mon": (4,)},
    "KNCM-016": {"thien_can": (2, 9)},
    "KNCM-023": {"dia_can": (6,)},
    "KNCM-025": {"than": (1,)},
    "KNCM-029": {"dia_can": (5,)},
    "KNCM-031": {"than": (2, 4, 9), "sao": (6,)},
    "KNCM-033": {"thien_can": (2,)},
    "KNCM-035": {"mon": (1,)},
    "KNCM-036": {"thien_can": (9,)},
    "KNCM-048": {"dia_can": (1,)},
    "KNCM-050": {"thien_can": (2,)},
    "KNCM-057": {"mon": (7,)},
    "KNCM-061": {"than": (3,)},
    "KNCM-072": {"thien_can": (3,)},
    "KNCM-082": {"thien_can": (8,)},
    "KNCM-083": {"dia_can": (3,), "can_ky_5": (3,)},
    "KNCM-093": {"thien_can": (1,)},
    "KNCM-096": {"sao": (4,)},
    "KNCM-100": {"thien_can": (2,)},
    "KNCM-104": {"than": (2, 7)},
    "KNCM-105": {"dia_can": (1,), "sao": (1,)},
    "KNCM-106": {"thien_can": (7,)},
    "KNCM-107": {"thien_can": (2,)},
    "KNCM-118": {"mon": (9,)},            # tr.pdf 436 ô 9 in 「乙壬癸」 thay 「乙生癸」 (bàn thêm ở lượt 0b, 11/11/2026)
}
# Bàn không đánh dấu khong_dung mà tứ trụ sách ghi lệch ngày giờ dương lịch sách in (mã L0_* ở cột lech_da_biet)
LECH_TU_TRU = {"TKCM-033", "TKCM-042", "KNCM-017"}


def lech_o(o: OChuyenBan, s: dict) -> list:
    """Các phần của một ô mà máy (o) lệch sách (s: dòng CSV ô). Thiên can so theo tập (sách in can Trung 5 trước môn);
    ô có 芮 + 禽 sách chỉ ghi một tên (hoặc cả hai) → chỉ cần là tên trong {芮, 禽}; ô giữa chỉ so địa can."""
    ra = []
    if s["dia_can"] != o.dia_can:
        ra.append("dia_can")
    if s["can_ky_5"] and s["can_ky_5"] != o.dia_can_ky:
        ra.append("can_ky_5")
    if o.cung == 5:
        return ra
    if s["than"] != o.thien_than:
        ra.append("than")
    if s["mon"] != o.mon:
        ra.append("mon")
    if sorted(s["thien_can"]) != sorted(o.thien_can + o.thien_can_ky):
        ra.append("thien_can")
    if o.thien_sao_ky:
        if not s["sao"] or not set(s["sao"]) <= {"芮", "禽"}:
            ra.append("sao")
    elif s["sao"] != o.thien_sao:
        ra.append("sao")
    return ra


def lech_ban(b: dict) -> dict:
    m = lap_ban(b["don"], int(b["cuc"]), b["gio"])
    ra = defaultdict(list)
    for c in range(1, 10):
        for phan in lech_o(m[c], O_SACH[b["ma"]][c]):
            ra[phan].append(c)
    return {p: tuple(cs) for p, cs in ra.items()}


# ---------------------------------------------------------------- T2: lưới 9 ô so sách

@pytest.mark.parametrize("b", DUNG_LUOI, ids=lambda b: b["ma"])
def test_t2_luoi_9_o_khop_sach(b):
    assert len(O_SACH[b["ma"]]) == 9
    assert lech_ban(b) == O_LECH.get(b["ma"], {}), f"{b['sach']} tr.pdf {b['tr_pdf']}"


def test_t2_so_ban_khop():
    """234 bàn dùng lưới (TKCM 120, KNCM 114): 193 bàn khớp hết 9 ô × 5 phần; 41 bàn chỉ lệch ở ô in sai / in thiếu."""
    dem = Counter(b["sach"] for b in DUNG_LUOI)
    khop = Counter(b["sach"] for b in DUNG_LUOI if b["ma"] not in O_LECH)
    assert dem == {"TKCM": 120, "KNCM": 114} and khop == {"TKCM": 106, "KNCM": 87}
    assert set(O_LECH) <= {b["ma"] for b in DUNG_LUOI}


@pytest.mark.parametrize("ma", sorted(O_LECH))
def test_t2_o_lech_nam_trong_phep_da_khai(ma):
    """Ô lệch có tên phải thuộc phép tự kiểm đã khai bỏ qua (kèm lý do, đã xem ảnh) ở tệp chép."""
    b = next(x for x in TAT_CA if x["ma"] == ma)
    khai, _, ly_do = b["bo_qua_tu_kiem"].partition("—")
    assert ly_do.strip()
    assert {"dia_can" if p == "can_ky_5" else p for p in O_LECH[ma]} <= set(khai.split())


def test_t2_ban_khai_bo_qua_deu_co_ten():
    """Bàn dùng lưới có khai bo_qua_tu_kiem (40 bàn) đúng bằng các bàn có ô lệch ghi tên."""
    assert {b["ma"] for b in DUNG_LUOI if b["bo_qua_tu_kiem"]} == set(O_LECH)


@pytest.mark.parametrize("b", DUNG_LUOI, ids=lambda b: b["ma"])
def test_t2_truc_phu_truc_su_theo_tieu_de(b):
    """Trực Phù (sao, cung), Trực Sử (môn, cung sau ký) sách ghi ở câu tiêu đề. Sách ghi cung Trực Phù 5 hoặc cung ký 2."""
    m = lap_ban(b["don"], int(b["cuc"]), b["gio"])
    if b["tuan"]:
        assert b["tuan"] == m.cuc.tuan_thu
    if b["truc_phu"]:
        assert b["truc_phu"] == m.cuc.truc_phu
    if b["cung_truc_phu"]:
        assert int(b["cung_truc_phu"]) in (m.cung_truc_phu, m.cung_can_gio)
    if b["truc_su"]:
        assert b["truc_su"] == m.cuc.truc_su
    if b["cung_truc_su_ky"]:
        assert int(b["cung_truc_su_ky"]) == m.cung_truc_su


def test_t2_vi_du_tkcm_tr70():
    """TKCM tr.pdf 70 [in 50], Dương 1 giờ 丁丑: 芮 làm Trực Phù tới 7 mang 己 và 壬 (can Trung 5); 死 làm Trực Sử tới 5 ký 2."""
    m = lap_ban("阳", 1, "丁丑")
    assert (m.cuc.truc_phu, m.cung_truc_phu, m.cuc.truc_su, m.cuc.cung_truc_su, m.cung_truc_su) == ("芮", 7, "死", 5, 2)
    assert (m[7].thien_sao, m[7].thien_sao_ky, m[7].thien_can, m[7].thien_can_ky, m[7].thien_than) == ("芮", "禽", "己", "壬", "符")
    assert [m[p].thien_than for p in VONG_8] == list("阴合白玄地天符蛇")
    assert m[2].truc_su and m[2].mon == "死" and m[2].dia_can_ky == "壬" and m[5].ky_vao == 2


def test_t2_vi_du_tkcm_tr117_am_don():
    """TKCM tr.pdf 117 [in 97], Âm 8 giờ 戊戌, tuần 甲午 (辛 ở Trung 5): 禽 làm Trực Phù, 死 làm Trực Sử; thần đi nghịch."""
    m = lap_ban("阴", 8, "戊戌")
    assert (m.cuc.cung_tuan_thu, m.cuc.truc_phu, m.cuc.truc_su) == (5, "禽", "死")
    i = VONG_8.index(m.cung_truc_phu)
    assert [m[VONG_8[(i - j) % 8]].thien_than for j in range(8)] == list(BAT_THAN)
    assert m[m.cung_truc_phu].thien_sao_ky == "禽"


# ---------------------------------------------------------------- T3: bất biến 1.080 bàn

BAN_1080 = [(don, cuc, gio) for don in "阳阴" for cuc in range(1, 10) for gio in LUC_THAP]


@pytest.mark.parametrize("don,cuc", [(d, c) for d in "阳阴" for c in range(1, 10)], ids=lambda x: str(x))
def test_t3_bat_bien(don, cuc):
    dia = dia_ban(don, cuc)
    for gio in LUC_THAP:
        m, ten = lap_ban(don, cuc, gio), (don, cuc, gio)
        pb = lap_phi_ban(don, cuc, gio)
        ngoai = [m[p] for p in VONG_8]
        assert sorted(m.o) == list(range(1, 10)) and all(isinstance(o, OChuyenBan) for o in m.o.values()), ten
        # mỗi thứ một lần ở 8 cung ngoài; 禽 cùng cung 芮
        assert sorted(o.thien_sao for o in ngoai) == sorted(SAO.replace("禽", "")), ten
        assert sorted(o.mon for o in ngoai) == sorted(MON_8), ten
        assert sorted(o.thien_than for o in ngoai) == sorted(BAT_THAN), ten
        assert [o.thien_sao for o in ngoai if o.thien_sao_ky] == ["芮"], ten
        assert all(o.thien_sao_ky in ("", "禽") for o in ngoai), ten
        # thiên can: 8 can + can Trung 5 đi cùng 芮 = đủ 9 can; mỗi sao mang can địa bàn cung gốc
        assert sorted("".join(o.thien_can + o.thien_can_ky for o in ngoai)) == sorted(dia.values()), ten
        for o in ngoai:
            assert o.thien_can == dia[SAO.index(o.thien_sao) + 1], ten
            assert o.thien_can_ky == (dia[5] if o.thien_sao == "芮" else ""), ten
        # địa bàn trùng Phi Bàn; can Trung 5 ghi kèm ở Khôn 2; cung 5 chỉ có địa can
        assert {p: m[p].dia_can for p in m.o} == {p: pb[p].dia_can for p in pb.o} == dia, ten
        assert [o.cung for o in m.o.values() if o.dia_can_ky] == [2] and m[2].dia_can_ky == dia[5], ten
        o5 = m[5]
        assert (o5.thien_sao, o5.thien_can, o5.thien_than, o5.mon, o5.mon_goc, o5.truc_su, o5.ky_vao) == \
               ("", "", "", "", "", False, 2), ten
        assert all(o.ky_vao is None for o in ngoai), ten
        # Trực Phù: sao (禽 = cung có 芮) ở cung can giờ (5 → 2), 符 cùng cung
        can_gio = m.cuc.nghi if gio[0] == "甲" else gio[0]
        h = next(p for p, c in dia.items() if c == can_gio)
        assert m.cung_can_gio == h == pb.cung_can_gio and m.cung_truc_phu == (2 if h == 5 else h), ten
        tp = "芮" if m.cuc.truc_phu == "禽" else m.cuc.truc_phu
        assert m[m.cung_truc_phu].thien_sao == tp and m[m.cung_truc_phu].thien_than == "符", ten
        # Trực Sử: cung trước ký trùng Phi Bàn; sau ký 5 → 2; đúng một ô mang dấu, môn ô đó là môn Trực Sử
        assert m.cuc.cung_truc_su == pb.cuc.cung_truc_su, ten
        assert m.cung_truc_su == (2 if m.cuc.cung_truc_su == 5 else m.cuc.cung_truc_su), ten
        assert [o.cung for o in m.o.values() if o.truc_su] == [m.cung_truc_su], ten
        assert m[m.cung_truc_su].mon == m.cuc.truc_su, ten
        # L1: chỉ khác Phi Bàn ở tên môn Trực Sử (8 môn; tuần thủ ở 5 → 死)
        assert replace(m.cuc, truc_su="") == replace(pb.cuc, truc_su=""), ten
        assert m.cuc.truc_su == ("死" if m.cuc.cung_tuan_thu == 5 else pb.cuc.truc_su), ten
        assert (m.cuc.truc_phu == "禽") == (m.cuc.cung_tuan_thu == 5), ten
        # sao, môn giữ thứ tự vòng (xoay cứng) ở cả hai độn; thần dương thuận, âm nghịch
        i = VONG_8.index(1)
        d = next(k for k in range(8) if m[VONG_8[k]].thien_sao == "蓬") - i
        assert [m[VONG_8[(k + d) % 8]].thien_sao for k in range(8)] == [SAO[p - 1] for p in VONG_8], ten
        e = next(k for k in range(8) if m[VONG_8[k]].mon == "休")
        assert "".join(m[VONG_8[(k + e) % 8]].mon for k in range(8)) == MON_8, ten
        f, c = VONG_8.index(m.cung_truc_phu), (1 if don == "阳" else -1)
        assert "".join(m[VONG_8[(f + c * k) % 8]].thien_than for k in range(8)) == BAT_THAN, ten


def test_t3_ca_trung_5():
    """Ba ca Trung 5, mỗi ca đúng 120 / 1.080 bàn: tuần thủ ở 5 (禽 / 死), can giờ ở 5 (Trực Phù ký 2), Trực Sử tới 5 (ký 2)."""
    dem = Counter()
    for don, cuc, gio in BAN_1080:
        m = lap_ban(don, cuc, gio)
        dem["tuan_thu"] += m.cuc.cung_tuan_thu == 5
        dem["can_gio"] += m.cung_can_gio == 5
        dem["truc_su"] += m.cuc.cung_truc_su == 5
        if m.cung_can_gio == 5:
            assert m.cung_truc_phu == 2 and m[2].thien_than == "符"
        if m.cuc.cung_truc_su == 5:
            assert m.cung_truc_su == 2 and m[2].truc_su
        if m.cuc.cung_tuan_thu == 5:
            assert (m.cuc.truc_phu, m.cuc.truc_su) == ("禽", "死")
    assert dem == {"tuan_thu": 120, "can_gio": 120, "truc_su": 120} and len(BAN_1080) == 1080


def test_t3_phuc_ngam_gio_giap():
    """Giờ Giáp (V13 a): can giờ là nghi tuần thủ → sao, môn, thần 符 về cung gốc (tuần thủ ở 5 → cung 2)."""
    for don, cuc, gio in BAN_1080:
        if gio[0] == "甲":
            m = lap_ban(don, cuc, gio)
            assert all(m[p].thien_sao == m[p].sao_goc and m[p].mon == m[p].mon_goc for p in VONG_8)
            assert m.cung_truc_phu == m.cung_truc_su == (2 if m.cuc.cung_tuan_thu == 5 else m.cuc.cung_tuan_thu)


def test_ten_truong_cung_nghia_trung_phi_ban():
    """OChuyenBan giữ cùng tên trường với O Phi Bàn ở phần cùng nghĩa (kế hoạch mục 6); không có dia_than, am_can."""
    cb, pb = [f.name for f in fields(OChuyenBan)], [f.name for f in fields(O)]
    assert set(pb) - set(cb) == {"dia_than", "am_can"}
    assert set(cb) - set(pb) == {"dia_can_ky", "thien_sao_ky", "thien_can_ky", "ky_vao"}


# ---------------------------------------------------------------- T4: từ thời điểm sách ghi

def _thoi_diem(c: str):
    if re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d~?", c):
        return gio_bk(c[:16])
    m = re.fullmatch(rf"(\d{{4}}-\d\d-\d\d) ([{CHI}])时", c)  # sách chỉ ghi thời thần: lấy giữa thời thần
    return gio_bk(f"{m.group(1)} {CHI.index(m.group(2)) * 2:02d}:00") if m else None


CO_THOI_DIEM = [b for b in TAT_CA if not b["khong_dung"] and _thoi_diem(b["cong_lich"])]


def test_t4_so_ban():
    """201 bàn không đánh dấu, 191 bàn có thời điểm so được (TKCM 94, KNCM 97); không bàn nào xếp lệch 'V32 b'."""
    assert sum(not b["khong_dung"] for b in TAT_CA) == 201
    assert Counter(b["sach"] for b in CO_THOI_DIEM) == {"TKCM": 94, "KNCM": 97}
    assert LECH_TU_TRU <= {b["ma"] for b in CO_THOI_DIEM}
    assert not [b["ma"] for b in TAT_CA if re.search(r"L\d_\w*[vV]32", b["lech_da_biet"])]


@pytest.mark.parametrize("b", CO_THOI_DIEM, ids=lambda b: b["ma"])
def test_t4_tu_thoi_diem_ra_tu_tru_cuc_va_luoi(b):
    """Giờ Bắc Kinh như sách ghi → tứ trụ, độn, cục (Tháo Bổ, V32 a), Trực Phù, Trực Sử và cả lưới đúng như sách."""
    kq = lap_ban_tu_thoi_diem(_thoi_diem(b["cong_lich"]))
    assert isinstance(kq, KetQuaChuyenBan) and isinstance(kq.ban, BanChuyenBan) and kq.cau_hinh == CHUYEN_BAN_U1
    tt, cuc = kq.tu_tru, kq.ban.cuc
    khop = all(s == m for s, m in zip((b["nam"], b["thang"], b["ngay"], b["gio"]), (tt.nam, tt.thang, tt.ngay, tt.gio)) if s)
    assert khop == (b["ma"] not in LECH_TU_TRU)
    if not khop:
        return
    assert (cuc.don, cuc.cuc, cuc.gio) == (b["don"], int(b["cuc"]), b["gio"])
    assert kq.tiet_dinh_cuc == tt.tiet_khi and cuc.tiet_khi == tt.tiet_khi.ten  # V32 (a)
    if b["tiet"]:
        assert (cuc.tiet_khi, cuc.nguyen) == (b["tiet"], b["nguyen"])
    assert kq.ban == lap_ban(b["don"], int(b["cuc"]), b["gio"], tham_so_l1=cuc)
    assert {p: tuple(cs) for p, cs in lech_ban(b).items()} == O_LECH.get(b["ma"], {})


# ---------------------------------------------------------------- T5: biến thể

def test_t5_bien_the_co_ten_va_nguon():
    assert bien_the_cua("chuyen_ban") == ("V5", "V6", "V13", "V1", "V2", "V20", "V32", "V33", "V34", "V35", "V36", "V37",
                                          "V38", "V39", "V40", "V41", "V42", "V43", "V46")  # V33–V37: L3 Dương Bàn; V38–V43: L4 Dương Bàn (12/11/2026); V46: L5 (05/12/2026)
    assert not {"V1", "V2", "V20", "V32"} & set(bien_the_cua("phi_ban"))
    for ma, so in (("V1", 4), ("V2", 2), ("V20", 2), ("V32", 2)):
        b = BIEN_THE[ma]
        assert b.mac_dinh == "a" and len(b.gia_tri) == so and b.co_che == ("chuyen_ban",)
        assert all(g.mo_ta and re.search(r"TKCM|KNCM|CQ|BTDT", g.nguon) and re.search(r"tr\.pdf \d|§\d", g.nguon)
                   for g in b.gia_tri.values()), ma
    assert ThamSo().V1 == ThamSo().V2 == ThamSo().V20 == ThamSo().V32 == "a"


@pytest.mark.parametrize("ten,v", [("V1", "b"), ("V1", "c"), ("V1", "d"), ("V2", "b"), ("V20", "b")])
def test_t5_gia_tri_chua_lap_trinh_bao_chua_ho_tro(ten, v):
    ts = ThamSo(**{ten: v})  # giá trị có nguồn nên khai được; lập bàn thì báo chưa hỗ trợ
    for goi in (lambda: lap_ban("阳", 1, "丁丑", ts), lambda: lap_ban_tu_thoi_diem(gio_bk("2016-06-01 10:00"), ts)):
        with pytest.raises(ChuaHoTro) as e:
            goi()
        loi = str(e.value)
        assert ten in loi and "chưa hỗ trợ" in loi and "Nguồn" in loi and BIEN_THE[ten].gia_tri[v].nguon in loi


def test_t5_gia_tri_khong_khai_bi_chan():
    with pytest.raises(ValueError):
        ThamSo(V1="e")
    with pytest.raises(ValueError):
        ThamSo(V32="c")


def test_t5_bien_the_cua_co_che_khac_khong_bi_bo_qua_lang_le():
    """Biến thể Phi Bàn khác mặc định trên Chuyển Bàn, và biến thể Chuyển Bàn (kể cả V32 b) trên Phi Bàn → ChuaHoTro."""
    from kmdg.phi_ban import lap_ban_tu_thoi_diem as lap_pb
    t = gio_bk("2016-06-01 10:00")
    for ts in (ThamSo(V17="b"), ThamSo(V25="b"), ThamSo(V26="c"), ThamSo(V31="b")):
        with pytest.raises(ChuaHoTro, match="không áp cho cơ chế Chuyển Bàn"):
            lap_ban("阴", 3, "丁卯", ts)
        with pytest.raises(ChuaHoTro):
            lap_ban_tu_thoi_diem(t, ts)
    for ts in (ThamSo(V32="b"), ThamSo(V1="b"), ThamSo(V2="b"), ThamSo(V20="b")):
        with pytest.raises(ChuaHoTro, match="không áp cho cơ chế Phi Bàn"):
            lap_pb(t, ts)
        with pytest.raises(ChuaHoTro):
            lap_phi_ban("阴", 3, "丁卯", ts)
    lap_ban("阴", 3, "丁卯", ThamSo(V6="b", V13="b"))  # biến thể dùng chung thì được (V5 b đã khóa 15/11/2026)


# V32: các lần giao tiết TKCM tr.pdf 97–101 [in 77–81] dùng làm ví dụ (giờ Bắc Kinh, phút theo Skyfield khớp sách).
# (thời điểm trong thời thần giao tiết nhưng trước phút giao, cục V32 a = tiết cũ, cục V32 b = tiết mới như sách ghi)
VI_DU_V32 = [
    ("1996-06-05 17:20", ("阳", 2, "小满"), ("阳", 3, "芒种")),  # 芒种 17:41 癸酉日酉时, 「按表取阳三局」 tr.pdf 97–98
    ("1996-02-04 21:03", ("阳", 9, "大寒"), ("阳", 5, "立春")),  # 立春 21:08 己亥时, 「应用立春中元，即阳5局」 tr.pdf 99–100
    ("1996-02-19 17:00", ("阳", 5, "立春"), ("阳", 6, "雨水")),  # 雨水 17:01 丁酉时, 「应用雨水中元阳6局」 tr.pdf 100
    ("1939-06-22 15:10", ("阳", 9, "芒种"), ("阴", 6, "夏至")),  # 夏至 甲申时, 「应用夏至下元阴6局」 tr.pdf 100
    ("1939-07-08 09:05", ("阴", 6, "夏至"), ("阴", 5, "小暑")),  # 小暑 癸巳时, 「均用小暑下元阴5局」 tr.pdf 100
    ("2002-12-07 15:05", ("阴", 5, "小雪"), ("阴", 4, "大雪")),  # 大雪 壬申时, 「应用大雪上元阴4局」 tr.pdf 101
]


@pytest.mark.parametrize("gio,cuc_a,cuc_b", VI_DU_V32, ids=[v[2][2] + v[0][:4] for v in VI_DU_V32])
def test_t5_v32_vi_du_tkcm(gio, cuc_a, cuc_b):
    t = gio_bk(gio)
    a, b = lap_ban_tu_thoi_diem(t), lap_ban_tu_thoi_diem(t, ThamSo(V32="b"))
    assert (a.ban.cuc.don, a.ban.cuc.cuc, a.ban.cuc.tiet_khi) == cuc_a
    assert (b.ban.cuc.don, b.ban.cuc.cuc, b.ban.cuc.tiet_khi) == cuc_b
    assert a.tu_tru == b.tu_tru and a.tiet_dinh_cuc == a.tu_tru.tiet_khi  # V32 chỉ đổi tiết định cục, không đổi tứ trụ
    assert b.tiet_dinh_cuc.ten == cuc_b[2] and b.tiet_dinh_cuc.bat_dau == a.tu_tru.tiet_khi.ket_thuc
    assert b.ban.tham_so.khac_mac_dinh() == {"V32": "b"}
    # ngoài thời thần giao tiết hai giá trị như nhau: 2 giờ trước (thời thần trước) và 2 giờ sau (đã qua phút giao)
    from datetime import timedelta
    for lech in (-2, 2):
        x, y = lap_ban_tu_thoi_diem(t + timedelta(hours=lech)), lap_ban_tu_thoi_diem(t + timedelta(hours=lech), ThamSo(V32="b"))
        assert x.ban.cuc == y.ban.cuc


def test_t5_v32_ranh_gioi_thoi_than():
    """(b) đổi đúng từ đầu thời thần có giao tiết: 16:59 còn tiết cũ, 17:00 đã là 芒种 (giao 17:40:46 ngày 05/06/1996)."""
    b = ThamSo(V32="b")
    assert lap_ban_tu_thoi_diem(gio_bk("1996-06-05 16:59"), b).ban.cuc.tiet_khi == "小满"
    assert lap_ban_tu_thoi_diem(gio_bk("1996-06-05 17:00"), b).ban.cuc.tiet_khi == "芒种"
    assert lap_ban_tu_thoi_diem(gio_bk("1996-06-05 17:40")).ban.cuc.tiet_khi == "小满"
    assert lap_ban_tu_thoi_diem(gio_bk("1996-06-05 17:41")).ban.cuc.tiet_khi == "芒种"


def test_t5_v13_doi_can_gio_giap():
    a, b = lap_ban("阳", 1, "甲戌"), lap_ban("阳", 1, "甲戌", ThamSo(V13="b"))
    assert a.cung_can_gio == a.cuc.cung_tuan_thu == 2 and b.cung_can_gio == 1  # (b) mọi Giáp lấy Mậu, Mậu ở cung 1


# ---------------------------------------------------------------- T6: chặn C6 ở tầng trên của CQ

def test_t6_l3_l4_l5_cua_cq_khong_nhan_ban_chuyen_ban():
    from kmdg.l3_trang_thai import trang_thai
    from kmdg.l4_cach_cuc import cach_cuc
    from kmdg.l5_dung_than import MUC, luan_doan
    ban = lap_ban("阳", 1, "丁丑")
    goi = [lambda: trang_thai(ban), lambda: trang_thai(ban, "乙丑", "甲子"), lambda: cach_cuc(ban),
           lambda: cach_cuc(ban, cau_hinh=CHUYEN_BAN_U1), lambda: luan_doan(ban, sorted(MUC)[0]),
           lambda: luan_doan(ban, sorted(MUC)[0], cau_hinh=CHUYEN_BAN_U1)]
    for g in goi:
        with pytest.raises(ToHopCam) as e:
            g()
        assert e.value.ma == "C6" and "Kỳ Môn Chỉ Quy" in str(e.value)


def test_t6_ban_phi_ban_van_qua_l3():
    from kmdg.l3_trang_thai import trang_thai
    assert trang_thai(lap_phi_ban("阳", 1, "丁丑")).gio == "丁丑"


def test_t6_lap_chuyen_ban_voi_cau_hinh_phi_ban_bi_chan():
    with pytest.raises(ToHopCam) as e:
        lap_ban_tu_thoi_diem(gio_bk("2016-06-01 10:00"), cau_hinh=PHI_BAN_U1B)
    assert e.value.ma == "C6"


def test_l1_khong_nhan_co_che_la():
    with pytest.raises(ValueError):
        tham_so_cuc("阳", 1, "丁丑", co_che="am_ban")
    assert CAN[0] == "甲"


def test_lap_ban_tu_choi_tham_so_l1_khong_khop():
    """Lượt 4 (10/11/2026): tham_so_l1 phải là tham số cục Chuyển Bàn của đúng (độn, cục, giờ). Bộ lập theo Phi Bàn khi tuần
    thủ ở 5 ghi Trực Sử 「中」 (120 / 1.080 bàn) → từ chối; bộ của giờ khác → từ chối; bộ đúng (kèm tiết, nguyên) → nhận."""
    from kmdg.l1_cuc import dinh_cuc, tham_so_cuc
    from kmdg.l2_chuyen_ban import lap_ban
    with pytest.raises(ValueError, match="tham_so_l1"):
        lap_ban("阴", 8, "戊戌", tham_so_l1=tham_so_cuc("阴", 8, "戊戌"))          # Phi Bàn, tuần thủ 甲午辛 ở 5
    with pytest.raises(ValueError, match="tham_so_l1"):
        lap_ban("阳", 3, "丁巳", tham_so_l1=tham_so_cuc("阳", 3, "戊午", co_che="chuyen_ban"))
    l1 = dinh_cuc("thao_bo", "立秋", "丙子", "戊戌", co_che="chuyen_ban")
    assert (l1.don, l1.cuc) == ("阴", 8) and lap_ban("阴", 8, "戊戌", tham_so_l1=l1).cuc is l1
    so_tu_choi = 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for i in range(60):
                gio = "甲乙丙丁戊己庚辛壬癸"[i % 10] + "子丑寅卯辰巳午未申酉戌亥"[i % 12]
                try:
                    lap_ban(don, cuc, gio, tham_so_l1=tham_so_cuc(don, cuc, gio))
                except ValueError:
                    so_tu_choi += 1
    assert so_tu_choi == 120

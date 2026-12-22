# -*- coding: utf-8 -*-
"""Lượt 4a Dương Bàn — mục dụng thần theo việc (kmdg.l5_duong_ban_dung_than): 疾病, 婚姻, 怀孕, 求学, 工作 theo TKCM.

Tiêu chí: bao-cao/luot-4a-duong-ban/TIEU_CHI.md (A1–A12). Cách đọc đã chọn: bao-cao/kiem-toan-ai/2026-12-05-4a-hoai-thai/
QUYET_DINH.md (怀孕, Q1–Q5) và bao-cao/kiem-toan-ai/2026-12-05-4a-viec-khac/QUYET_DINH.md (M1–M8). Mỗi điểm quyết định có
ca cố ý sai (cách đọc bị loại) và ca đó phải trượt.
"""
import json
import re
from collections import Counter

import pytest
from conftest import DU_LIEU, GOC, QUY_TAC, doc_csv

from cong_cu.quet_1080 import tru_cua
from kmdg import duong_ban
from kmdg import l5_duong_ban_dung_than as D
from kmdg.l5_duong_ban_muc_4b import MA_MUC_4B
from kmdg.l5_duong_ban_muc_4c import MA_MUC_4C
from kmdg.l5_duong_ban_muc_4d import MA_MUC_4D
from kmdg import xuat_json as X
from kmdg.co_so import LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.bien_the import ThamSo
from kmdg.l5_duong_ban_yeu_to import NguCanhDB
from kmdg.loi import ChuaHoTro, ToHopCam

CUC_1080 = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
VD = {r["ma"]: r for r in doc_csv("TKCM_ban_vi_du.csv", DU_LIEU)}
MUC_4A = [m for m in D.MUC_DB if m.ma not in MA_MUC_4B + MA_MUC_4C + MA_MUC_4D]   # lượt 4b–4d có test riêng (test_l5_duong_ban_muc_4b.py, _4c.py, _4d.py)
BANG_L5D = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", QUY_TAC) if r["ma"].startswith("L5D-")}


def nc_vd(ma: str, **kw) -> NguCanhDB:
    r = VD[ma]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"], **kw)


def tt(ld, ma: str) -> str:
    return next(c for c in ld.cau if c.ma == ma).trang_thai


def cau(ld, ma: str):
    return next(c for c in ld.cau if c.ma == ma)


# ---------- A1: mã, nguồn, khóa ----------
KNCM_4D = {c.ma for m in D.MUC_DB if m.ma in MA_MUC_4D for c in m.cau + m.xem if (c.sach or m.sach) == "KNCM"}   # lượt 4d: câu theo KNCM


def test_moi_ma_co_dong_quy_tac_va_khoa():
    for ma, nguon in D.NGUON.items():
        r = BANG_L5D[ma]
        assert nguon == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", ma
        assert r["khoa_tra"] and r["sach"] == ("KNCM" if ma in KNCM_4D else "TKCM") and r["phai"] == "Dương Bàn", ma
    ma_4a = {D.ma_vai(m) for m in MUC_4A} | {c.ma for m in MUC_4A for c in m.cau} | {x.ma for m in MUC_4A for x in m.xem} |         {nl[0] for m in MUC_4A for c in m.cau for nl in c.ngoai_le} | {"L5D-QU-11", "L5D-QU-12"}
    # 107 = 100 + bước 4 (3a): 5 câu so hai cung năm sinh L5D-HN-09…13, 2 mục xem cung năm sinh từng bên L5D-HN-14, 15
    assert len(ma_4a) == 107 and len(MUC_4A) == 9 and ma_4a <= set(D.NGUON)


def test_bang_sinh_tu_muc_db_khop_tung_cau():
    for m in D.MUC_DB:   # cả mục lượt 4b
        assert BANG_L5D[D.ma_vai(m)]["khoa_tra"] == m.khoa
        for c in m.cau:
            r = BANG_L5D[c.ma]
            assert r["khoa_tra"] == c.khoa and f"「{c.loi}」" in r["noi_dung"], c.ma


def test_ma_quy_tac_trong_dieu_kien_deu_co_nguon():
    """Mọi mã quy tắc mà điều kiện dẫn (L3D-, L4D-, L5D-) có trong bảng: JSON không có nguồn "Cần soát"."""
    nc = nc_vd("TKCM-016", nam_menh="甲辰")
    for m in D.MUC_DB:
        ld = D.luan_doan_muc(nc, m.ma)
        for c in ld.cau:
            for d in c.dieu_kien:
                if d.quy_tac:
                    assert X.nguon(d.quy_tac)["sach"], (c.ma, d.quy_tac)


# ---------- A2: 怀孕 theo QUYET_DINH 怀孕 ----------
def test_q2_hai_loi_5420_5422_cung_hien():
    """Q2 (a): 天芮 khắc sao thai nhi → hiện cả 「主产速」 (HT-08) và 「主子亡」 (HT-11), khai thành cặp ngược."""
    nc = NguCanhDB(lap_ban("阳", 1, "己巳"), "乙亥", "壬午", "癸酉")   # Khôn: 天蓬 (Thủy), 天芮 Thổ khắc
    ld = D.luan_doan_muc(nc, "DB-HT")
    assert tt(ld, "L5D-HT-08") == tt(ld, "L5D-HT-11") == "ap"
    assert ("L5D-HT-08", "L5D-HT-11") == D.MUC["DB-HT"].cap_nguoc[0][:2]
    # ca cố ý sai: cách đọc (c) ghép điều kiện → chỉ một lời; ở đây phải có hai lời
    assert sum(tt(ld, m) == "ap" for m in ("L5D-HT-08", "L5D-HT-11")) != 1


def test_q3_ngoai_le_theo_thang_cua_sao_thai_nhi():
    """Q3 (b): 「得旺相之气」 = sao thai nhi theo tháng (L3D-VS-02), không theo V33 (theo cung 天蓬 ở Khôn luôn 囚)."""
    ban = lap_ban("阳", 1, "己巳")   # Khôn không có 吉格 → ngoại lệ chỉ còn nhánh 旺相
    tot = cau(D.luan_doan_muc(NguCanhDB(ban, "乙亥", "壬子", "癸酉"), "DB-HT"), "L5D-HT-11")   # tháng Tý: Thủy 旺
    xau = cau(D.luan_doan_muc(NguCanhDB(ban, "乙亥", "壬午", "癸酉"), "DB-HT"), "L5D-HT-11")   # tháng Ngọ: Thủy 囚
    (ma_t, _, tt_t, con_t), (_, _, tt_x, con_x) = tot.ngoai_le[0], xau.ngoai_le[0]
    assert ma_t == "L5D-HT-12" and tt_t == "ap" and tt_x == "khong_ap"
    assert any(d.dung and "L3D-VS-02" in d.bang_chung for d in con_t)
    # ca cố ý sai: đo theo cung (V33 a) thì tháng nào cũng 囚 → hai tháng như nhau; ở đây phải khác nhau
    assert tt_t != tt_x


def test_q3_liet_ke_du_thieu_tung_dieu_kien():
    """「及」 đọc "hoặc" nhưng liệt kê từng điều kiện (旺相, 吉格) với đủ / thiếu."""
    c = cau(D.luan_doan_muc(NguCanhDB(lap_ban("阳", 1, "己巳"), "乙亥", "壬子", "癸酉"), "DB-HT"), "L5D-HT-11")
    con = c.ngoai_le[0][3]
    assert len(con) == 2 and [d.dung for d in con] == [True, False]
    j = X.luan_doan_muc_chuyen_ban_json(D.luan_doan_muc(NguCanhDB(lap_ban("阳", 1, "己巳"), "乙亥", "壬子", "癸酉"), "DB-HT"))
    nl = next(x for x in j["cau"] if x["ma"] == "L5D-HT-11")["ngoai_le"][0]
    assert [d["dung"] for d in nl["dieu_kien"]] == [True, False] and nl["trang_thai"] == "ap"


@pytest.mark.parametrize("cuc, co_cat", [
    (("阳", 3, "丙子"), True),    # chỉ ô 十干克应 KNCM xếp 「吉格」 (丙加乙), không có cách cát L4
    (("阳", 1, "壬申"), True),    # cách cát L4 đủ hiệu lực (奇仪相合)
    (("阳", 1, "己巳"), False),   # chỉ ô KNCM 「凶格」
    (("阳", 7, "丁卯"), False),   # ca cố ý sai: ô KNCM 「门吉则事也吉，门凶则事凶」 có chữ 吉 nhưng không thuộc 5 nhãn
])
def test_q5_cat_cach_khon(cuc, co_cat):
    nc = NguCanhDB(lap_ban(*cuc), "乙亥", "壬午", "癸酉")
    assert bool(D.cach_cat(nc, 2)) is co_cat


def test_q5_nhan_kncm_chi_nam_nhan_cat():
    assert D.NHAN_CAT_KNCM == {"吉格", "第一吉格", "第二吉格", "第三吉格", "第四吉格"}


def test_v33_ghi_pham_vi():
    v33 = next(r for r in doc_csv("bien_the.csv", QUY_TAC) if r["ma"] == "V33")["gia_tri"]
    assert "L5D-HT-12" in v33 and "theo tháng" in v33


def test_ham_mo_ta_cac_cau_chet_da_sua():
    """HT-15, HT-16 (产室克门, 门克坤宫) so hành cung Khôn với hành môn — không so cung với cung (cùng cung → 比和, câu chết;
    lỗi đo 05/12/2026)."""
    ld = D.luan_doan_muc(nc_vd("TKCM-019"), "DB-HT")   # bàn ví dụ 4: 休门 (Thủy) ở Khôn (Thổ)
    assert nc_vd("TKCM-019").ban[2].mon == "休" and tt(ld, "L5D-HT-15") == "ap" and tt(ld, "L5D-HT-16") == "khong_ap"


# ---------- A5: ví dụ sách ----------
# (bàn, mục, vai_chon, câu, trạng thái) — câu tác giả áp trên bàn ví dụ; trang là chỗ tác giả viết
VI_DU = [
    ("TKCM-006", "DB-JB", None, "L5D-JB-05", "ap"),    # tr.pdf 191 「天芮星落3、4宫不药而愈」
    # HN-01 đòi 吉门吉格 ở CẢ hai cung (anh Dũng chốt 17/12/2026, E-e câu 1 A): TKCM-010 庚 临杜门 → không áp (tác giả đoán
    # 「这桩婚事恐怕不成」, tr.pdf 200 — khớp); TKCM-015 tác giả chỉ dựa 「二者相生」 (tr.pdf 209) → LỆCH CÓ TÊN (anh chốt)
    ("TKCM-010", "DB-HN", None, "L5D-HN-01", "khong_ap"),
    ("TKCM-012", "DB-HN", None, "L5D-HN-02", "ap"),    # tr.pdf 203 「乙庚落3、7对冲之宫，冲则散」
    ("TKCM-013", "DB-HN", None, "L5D-HN-02", "ap"),    # tr.pdf 204 「乙奇在离9宫…克乾6宫之庚」
    ("TKCM-015", "DB-HN", None, "L5D-HN-01", "khong_ap"),   # lệch có tên: tác giả dùng 「乙…庚…二者相生」 không xét 吉门吉格
    ("TKCM-016", "DB-HT", None, "L5D-HT-01", "ap"),    # tr.pdf 212 「今临天任阳星，主男孩」
    ("TKCM-016", "DB-HT", None, "L5D-HT-04", "ap"),    # tr.pdf 212 「所临伤门也为阳门」
    ("TKCM-017", "DB-HT", None, "L5D-HT-02", "ap"),    # tr.pdf 213 「天心星为阴星」
    ("TKCM-017", "DB-HT", None, "L5D-HT-05", "ap"),    # tr.pdf 213 「今惊门为阴门」
    ("TKCM-019", "DB-HT", None, "L5D-HT-01", "ap"),    # tr.pdf 216 「天蓬为阳星」
    ("TKCM-019", "DB-HT", None, "L5D-HT-04", "ap"),    # tr.pdf 216 「所临休门为阳门」
    ("TKCM-019", "DB-HT", None, "L5D-HT-15", "ap"),    # tr.pdf 216 「休门、天蓬为胎儿，均受宫克」
    ("TKCM-020", "DB-HT", None, "L5D-HT-02", "ap"),    # tr.pdf 218 「天柱星，为阴星」
    ("TKCM-020", "DB-HT", None, "L5D-HT-04", "ap"),    # tr.pdf 218 「但杜门却为阳门」 (QUYET_DINH M1, V46 mặc định a)
    ("TKCM-018", "DB-HT", None, "L5D-HT-02", "ap"),    # tr.pdf 214 天芮 阴星 → sinh con gái (M4: không đoán song sinh)
    ("TKCM-023", "DB-KS", {"考生": ("时干",)}, "L5D-KS-04", "ap"),   # tr.pdf 225 cha hỏi cho con: 「难以考上」
    ("TKCM-030", "DB-GZ", None, "L5D-GZ-10", "ap"),    # tr.pdf 240 「逢空亡之地，恐有免职、革职」
    ("TKCM-030", "DB-GZ", None, "L5D-GZ-07", "ap"),    # tr.pdf 241 开门 khắc 日干 → 降
    ("TKCM-032", "DB-GZ", None, "L5D-GZ-07", "ap"),    # tr.pdf 244 「今开门克日干…不利」
    ("TKCM-034", "DB-GZ", None, "L5D-GZ-01", "ap"),    # tr.pdf 248–249 乾 cung vượng nhất → đắc cử
]


# Ví dụ người hỏi đang giữ chức (17/12/2026, E-e câu 4 A): câu 晋升 / 降调 / 革职 chỉ xét khi cho biết tai_chuc
SU_VIEC_VD = {"TKCM-030": {"tai_chuc"}, "TKCM-032": {"tai_chuc"}}   # 030 sĩ quan cấp đoàn hỏi công việc; 032 cán bộ thi tuyển nội bộ


@pytest.mark.parametrize("ban, muc, vai_chon, ma, trang_thai", VI_DU)
def test_cau_tac_gia_ap_tren_ban_vi_du(ban, muc, vai_chon, ma, trang_thai):
    nc = nc_vd(ban, su_viec=frozenset(SU_VIEC_VD.get(ban, ())))
    assert tt(D.luan_doan_muc(nc, muc, vai_chon), ma) == trang_thai


@pytest.mark.parametrize("ma", ["L5D-GZ-05", "L5D-GZ-06", "L5D-GZ-07", "L5D-GZ-08", "L5D-GZ-09", "L5D-GZ-10", "L5D-GZ-11"])
def test_cau_tai_chuc_chi_xet_khi_cho_biet(ma):
    """E-e câu 4 A: câu cho người đang giữ chức có điều kiện tai_chuc; ca cố ý sai: TKCM-030 không cho biết tai_chuc → GZ-07, GZ-10 thôi áp."""
    c = next(c for c in D.MUC["DB-GZ"].cau if c.ma == ma)
    assert c.dk[0] == D.TAI_CHUC
    if ma in ("L5D-GZ-07", "L5D-GZ-10"):
        assert tt(D.luan_doan_muc(nc_vd("TKCM-030"), "DB-GZ"), ma) == "khong_ap"
        assert tt(D.luan_doan_muc(nc_vd("TKCM-030", su_viec=frozenset({"tai_chuc"})), "DB-GZ"), ma) == "ap"


def test_cau_xin_viec_van_xet_khi_khong_cho_biet():
    """Câu chung (求职得官 GZ-01…04, quan hệ GZ-12…) không đòi tai_chuc."""
    for c in D.MUC["DB-GZ"].cau:
        if c.ma in ("L5D-GZ-01", "L5D-GZ-02", "L5D-GZ-03", "L5D-GZ-04", "L5D-GZ-12", "L5D-GZ-13"):
            assert D.TAI_CHUC not in c.dk, c.ma


def test_gz10_khong_vong_theo_gio():
    """E-e câu 5 A: TKCM-033 (tr.pdf 246) cung 日干 chỉ trống theo ngày → GZ-10 không áp dù cho biết tai_chuc; TKCM-030 (tr.pdf 240)
    trống theo giờ → áp."""
    c = next(c for c in D.MUC["DB-GZ"].cau if c.ma == "L5D-GZ-10")
    assert c.dk[1] == ("khong_tru", "本人", "giờ")
    assert tt(D.luan_doan_muc(nc_vd("TKCM-033", su_viec=frozenset({"tai_chuc"})), "DB-GZ"), "L5D-GZ-10") == "khong_ap"


def test_ngoai_le_vi_du_4_khong_ngai():
    """Ví dụ 4 (TKCM-019, tr.pdf 216): 天芮 khắc 天蓬 (母克子); tác giả dựa 吉格 丙加乙 ở Khôn → ca mổ thuận, mẹ con khỏe.
    Máy: HT-11 áp, ngoại lệ HT-12 áp (cả 旺相 theo tháng lẫn 吉格 đủ)."""
    c = cau(D.luan_doan_muc(nc_vd("TKCM-019"), "DB-HT"), "L5D-HT-11")
    assert c.trang_thai == "ap" and c.ngoai_le[0][2] == "ap"
    assert c.ngoai_le[0][3][1].dung and "吉格" in c.ngoai_le[0][3][1].bang_chung


# Câu máy áp mà tác giả không dùng hoặc đoán khác trên bàn ví dụ: ghi tên và lý do; test giữ nguyên trạng thái để đổi mã là thấy
LECH_VD = {
    ("TKCM-016", "DB-HT", "L5D-HT-19"): "伤门 ở Khôn tháng 丑 hưu tù và nhập mộ (L3 NM-04): sách nói 「可能是死胎」; tác giả chỉ xét "
                                       "có thai không (đúng), không xét an nguy",
    ("TKCM-016", "DB-HT", "L5D-HT-14"): "Khôn có 伤门 + cách hung: tác giả không nhắc (hỏi có thai không)",
    ("TKCM-017", "DB-HT", "L5D-HT-13"): "sao ở cung can giờ ở cung mộ: tác giả không dùng; đoán 母子平安 theo 芮 sinh 心 + 心 旺相 tháng Hợi",
    ("TKCM-017", "DB-HT", "L5D-HT-14"): "Khôn có 惊门 + cách hung: tác giả không dùng",
    ("TKCM-019", "DB-HT", "L5D-HT-11"): "母克子 主子亡: ngoại lệ HT-12 áp (吉格 日月并行) — đúng lời tác giả 「不碍事」",
    ("TKCM-022", "DB-KS", "L5D-KS-01"): "không áp (Khôn của 时干 thiếu 吉门吉格): tác giả xét từng bên 辅 / 符 / 年干 rồi đoán "
                                       "「考得不错」; sách tự nhận 「并不十分准确」 ở chương 怀孕, ở đây tác giả tổng hợp",
}


@pytest.mark.parametrize("ban, muc, ma", sorted(LECH_VD))
def test_lech_vi_du_co_ten_va_ly_do(ban, muc, ma):
    vai = {"考生": ("时干",)} if muc == "DB-KS" else None
    tt_may = tt(D.luan_doan_muc(nc_vd(ban), muc, vai), ma)
    assert tt_may == ("khong_ap" if ma == "L5D-KS-01" else "ap"), (ban, ma, LECH_VD[(ban, muc, ma)])


# ---------- quyết định việc khác (M1, M4, M6, M2, M8) ----------
@pytest.mark.parametrize("ban, v46, ap", [
    ("TKCM-020", "a", "ap"), ("TKCM-020", "b", "khong_ap"),   # 杜 ở Khôn: dương theo cung gốc (a), âm theo quẻ (b)
    ("TKCM-021", "a", "khong_ap"), ("TKCM-021", "b", "ap"),   # 开 ở Khôn: tr.pdf 220 「今临开门为阳门」 chỉ khớp (b)
])
def test_m1_v46_cua_duong(ban, v46, ap):
    """M1: 阳门 / 阴门 là biến thể V46; hai ví dụ sách mỗi bên khớp một cách — đổi V46 phải đổi kết quả."""
    ld = D.luan_doan_muc(nc_vd(ban, tham_so=ThamSo(V46=v46)), "DB-HT")
    assert tt(ld, "L5D-HT-04") == ap
    assert tt(ld, "L5D-HT-05") == ("khong_ap" if ap == "ap" else "ap")


def test_m4_thien_cam_khong_doan_song_sinh():
    """M4 (c): sao thai nhi chỉ lấy sao chính ở Khôn; HT-03 (双胎) chưa hỗ trợ ở Chuyển Bàn → không xét.
    Ví dụ 3 (TKCM-018): 芮 + 禽 ở Khôn, tác giả đoán một bé gái. Ca cố ý sai: tính cả 禽 thì HT-01 (男) cũng áp."""
    ld = D.luan_doan_muc(nc_vd("TKCM-018"), "DB-HT")
    assert nc_vd("TKCM-018").ban[2].thien_sao_ky == "禽"
    assert tt(ld, "L5D-HT-02") == "ap" and tt(ld, "L5D-HT-01") == "khong_ap" and tt(ld, "L5D-HT-03") == "khong_xet"
    assert all(tt(D.luan_doan_muc(nc_vd(v), "DB-HT"), "L5D-HT-03") == "khong_xet" for v in ("TKCM-016", "TKCM-019"))


def test_m6_chuc_mon_chi_khac():
    """M6 (b): 职门 khắc 本人 mới là GZ-04; TKCM-033 chỉ đối xung (tác giả 「冲则调动」, đổi việc thành công) → không áp.
    TKCM-028: GZ-03 và GZ-04 không cùng áp (trước khi có 职门 hai câu áp cùng lúc)."""
    assert tt(D.luan_doan_muc(nc_vd("TKCM-033"), "DB-GZ"), "L5D-GZ-04") == "khong_ap"
    ld = D.luan_doan_muc(nc_vd("TKCM-028"), "DB-GZ")
    assert not (tt(ld, "L5D-GZ-03") == tt(ld, "L5D-GZ-04") == "ap")
    assert D.luan_doan_muc(nc_vd("TKCM-033"), "DB-GZ", {"职门": ["mon:杜"]}).vai["职门"] == ("mon:杜",)
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc_vd("TKCM-033"), "DB-GZ", {"职门": ["mon:休"]})


@pytest.mark.parametrize("ma", ["L5D-GZ-06", "L5D-WS-03"])
def test_m2_phan_chi_la_dao_ca_hai_ve(ma):
    """M2: 「反之」 / 「反此」 = đảo cả hai vế (hai điều kiện 「không có」); phủ định gộp một vế áp ~97% bàn (đo 05/12/2026)."""
    c = next(c for m in D.MUC_DB for c in m.cau if c.ma == ma)
    assert [x[0] for x in c.dk if x[0] != "viec"] == ["khong_co", "khong_co"]   # GZ-06 thêm điều kiện tai_chuc (17/12/2026)


def test_cap_nguoc_hien_ca_hai():
    """HN-01 / HN-02 (cặp cung 2–8, M3) và GZ-16 / GZ-17, GZ-21 / GZ-24 (天禽 đi kèm 天芮, phản biện A3) khai thành cặp."""
    assert D.MUC["DB-HN"].cap_nguoc[0][:2] == ("L5D-HN-01", "L5D-HN-02")
    assert [c[:2] for c in D.MUC["DB-GZ"].cap_nguoc] == [("L5D-GZ-16", "L5D-GZ-17"), ("L5D-GZ-21", "L5D-GZ-24")]


def test_a1_nhap_mo_mon_can_tru_thang():
    """Phản biện A1: 「休囚入墓」 (HT-19) cần trụ tháng; thiếu tháng thì L3 gắn 入墓 mà chưa phân 休囚 → không xét (trước: áp)."""
    r = VD["TKCM-016"]
    ban = lap_ban(r["don"], int(r["cuc"]), r["gio"])   # 伤门 (Mộc) ở Khôn = mộ Mộc
    assert tt(D.luan_doan_muc(NguCanhDB(ban), "DB-HT"), "L5D-HT-19") == "khong_xet"
    assert tt(D.luan_doan_muc(nc_vd("TKCM-016"), "DB-HT"), "L5D-HT-19") == "ap"


# ---------- vai ----------
def test_vai_chon_dung_va_sai():
    nc = nc_vd("TKCM-023")
    assert D.luan_doan_muc(nc, "DB-KS", {"考生": ["时干"]}).vai["考生"] == ("时干",)
    assert D.luan_doan_muc(nc, "DB-KS").vai["考生"] == ("日干",)
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-KS", {"考生": ["月干"]})       # không có trong phương án sách
    with pytest.raises(ChuaHoTro):
        D.luan_doan_muc(nc, "DB-HN", {"女": ["can:丁"]})       # vai không chọn được
    with pytest.raises(ValueError):
        D.luan_doan_muc(nc, "DB-XX")


def test_dung_than_cua_muc_cho_l5_khung():
    for m in D.MUC_DB:
        dt = D.dung_than_cua(m)
        assert dt and not any(y.startswith("@") for y in dt), m.ma
    assert D.dung_than_cua(D.MUC["DB-KS"], {"考生": ["年命"]})[0] == "年命"


# ---------- A6: C6 ----------
def test_c6_muc_duong_ban_tu_choi_phi_ban():
    with pytest.raises(ToHopCam) as e:
        D.luan_doan_muc(lap_phi_ban("阳", 1, "乙丑"), "DB-HT")
    assert e.value.ma == "C6"
    with pytest.raises(ToHopCam):
        NguCanhDB(lap_phi_ban("阳", 1, "乙丑"), "乙亥", "壬午", "癸酉")


# ---------- A7: JSON ----------
def test_json_danh_muc_va_luan_doan():
    dm = X.muc_chuyen_ban_json()
    assert [m["ma"] for m in dm] == list(D.MUC) and all(m["nguon"]["sach"] == "TKCM" for m in dm)
    assert json.loads(json.dumps(dm, ensure_ascii=False)) == dm
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", "DB-KS", nam_menh="甲辰", vai_chon={"考生": ["时干"]})
    assert set(r) == {"ban", "muc", "luan_doan"} and r["muc"]["vai"]["考生"] == ["时干"]
    assert r["luan_doan"]["dung_than"][0] == "时干"
    assert json.loads(json.dumps(r, ensure_ascii=False)) == r
    for c in r["muc"]["cau"]:
        assert c["trang_thai"] in ("ap", "khong_ap", "khong_xet") and c["nguon"]["sach"] == "TKCM", c["ma"]
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_chuyen_ban_json("13/11/2026", "DB-KS")
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_chuyen_ban_json("2026-11-13T09:30:00+07:00", "DB-KS", tham_so={"V99": "a"})


def test_khong_doc_tep_khong_goi_mang():
    mau = r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]|socket|urllib|requests|http"
    for ten in ("l5_duong_ban_dung_than.py", "duong_ban.py"):
        s = (GOC / "ma-nguon" / "kmdg" / ten).read_text(encoding="utf-8")
        assert not re.search(mau, s, re.M), ten


def test_thieu_tru_thang_thi_khong_xet():
    nc = NguCanhDB(lap_ban("阳", 1, "己巳"))
    ld = D.luan_doan_muc(nc, "DB-GZ")
    assert tt(ld, "L5D-GZ-01") == "khong_xet"


# ---------- A4: quét 1.080 bàn × 3 bộ trụ ----------
def nam_sinh_nu_quet(sinh: str, i: int) -> str:
    """Năm sinh bên nữ của phép quét (bước 4 (3a)): đổi theo bàn để cặp can năm sinh nam – nữ không bị khóa theo ngày sinh."""
    return LUC_THAP[(LUC_THAP.index(sinh) * 7 + 11 + 13 * (i % 18)) % 60]


# Câu chết (0 áp) có lý do; không câu nào luôn áp
CHET = {"L5D-FD-02": "Chuyển Bàn: 天辅 và 天芮 luôn cách 2 cung trên vòng 8 cung, không bao giờ cùng hành (ghi_chu trong mã)"}


@pytest.mark.slow
def test_quet_1080_cau_chet_va_luon_ap():
    dem = Counter()
    n = 0
    for i, c in enumerate(CUC_1080):
        b = lap_ban(*c)
        for k in range(3):
            nam, thang, ngay, sinh = tru_cua(i, k)
            # bước 4 (3a): nhập cả năm sinh bên nam / bên nữ (như người dùng nhập ở web) để câu so hai cung DB-HN được xét
            # 17/12/2026: cho biết mọi điều về loại việc (SU_VIEC_DB, vd DB-GZ tai_chuc) để câu tại chức được xét
            nc = NguCanhDB(b, nam, thang, ngay, nam_menh=sinh, nam_sinh_nam=sinh, nam_sinh_nu=nam_sinh_nu_quet(sinh, i),
                           su_viec=frozenset(k for d in D.SU_VIEC_DB.values() for k in d))
            n += 1
            for m in MUC_4A:
                for kq in D.luan_doan_muc(nc, m.ma).cau:
                    dem[kq.ma] += kq.trang_thai == "ap"
    chua = {c.ma for m in MUC_4A for c in m.cau if any(x[0] == "chua_ho_tro" for x in c.dk)}
    assert chua == {"L5D-HT-03"}            # M4: chưa hỗ trợ, luôn không xét (test_m4_…)
    ma_cau = [c.ma for m in MUC_4A for c in m.cau if c.ma not in chua]
    chet = {ma for ma in ma_cau if dem[ma] == 0}
    luon = {ma for ma in ma_cau if dem[ma] == n}
    assert chet == set(CHET), chet
    for ma in chet:
        assert "CHẾT THEO CẤU TRÚC" in next(c.ghi_chu for m in MUC_4A for c in m.cau if c.ma == ma)
    assert not luon, luon


# ---------- lối vào duong_ban ----------
def test_duong_ban_luan_doan_theo_muc():
    nc = nc_vd("TKCM-016")
    ldm, ld = duong_ban.luan_doan_theo_muc(nc, "DB-JB")
    assert ldm.muc == "DB-JB" and ld.dung_than == D.dung_than_cua(D.MUC["DB-JB"])

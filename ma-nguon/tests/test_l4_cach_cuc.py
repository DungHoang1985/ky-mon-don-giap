# -*- coding: utf-8 -*-
"""L4 Phi Bàn — tiêu chí T2–T9 của KE_HOACH_L4_PHI_BAN.md.

Đáp án: du-lieu-kiem-thu/CQ_L4_dap_an.csv (cong_cu/so_hoa_l4_cq.py), 4 lớp: quy-tac (bảng quyển 5), tac-gia (lời
luận 25 ví dụ quyển 38), hieu-dinh (chú người hiệu đính), tinh-chat (đếm trên 1.080 bàn).
Điều kiện của từng cách (bảng DK dưới đây) chép lại từ kế hoạch mục 2b–2c, độc lập với bảng trong mã: test so kết quả
của mã với điều kiện này trên cả 1.080 bàn ("đủ điều kiện thì có", "thiếu từng điều kiện thì không có").
"""
from datetime import datetime, timedelta, timezone
from functools import lru_cache

import pytest
from conftest import QUY_TAC, doc_csv

from kmdg import lap_ban_tu_thoi_diem
from kmdg.bien_the import ThamSo
from kmdg.co_so import CAN, HANH_CAN, KHAC, LUC_THAP, TEN_CUNG
from kmdg.l1_cuc import tuan_thu
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import mon_cung, trang_thai
from kmdg.l4_cach_cuc import (CA_BAT_MON, CA_CUU_TINH, CA_THAP_CAN, CHUA_HO_TRO, NGUON, UNG_CUNG, ca_bat_mon,
                              cach_cuc, khac_ung, kiem_c6, tam_ky_dao_cung, xet_cach)
from kmdg.loi import ChuaCoNguon, ChuaHoTro, ToHopCam
from kmdg.to_hop import PHI_BAN_U1B, CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian

DA = doc_csv("CQ_L4_dap_an.csv")
VD = {r["stt"]: r for r in doc_csv("CQ_vi_du_38.csv")}
QT4 = {r["ma"]: r for r in doc_csv("quy_tac_L4.csv", QUY_TAC) if not r["ma"].startswith(("L4D-", "L4M-"))}  # dòng L4D- (Dương Bàn): test_l4_duong_ban.py; L4M- (Minh Pháp): test_l4_minh_phap.py
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
CAT = set("开休生")


def dong(loai, *lop):
    ds = [r for r in DA if r["loai"] == loai and (not lop or r["lop"] in lop)]
    assert ds, loai
    return ds


def ten(r):
    return f"{r['ma']}-tr{r['trang_pdf']}-{r['lop']}"


def tru_cua(i):
    """Trụ năm, tháng, ngày cho bàn thứ i (đổi đều để phủ mọi can)."""
    return LUC_THAP[(i * 11) % 60], LUC_THAP[(i * 13 + 2) % 60], LUC_THAP[(i * 7 + 5) % 60]


@lru_cache(maxsize=None)
def ban(don, cuc, gio, v25="a", v28="a", v13="a"):
    return lap_ban(don, cuc, gio, ThamSo(V25=v25, V28=v28, V13=v13))


@lru_cache(maxsize=None)
def kq(k, co_tru=False, v28="a"):
    b = ban(*k, v28=v28)
    nam, thang, ngay = tru_cua(TAT_CA_BAN.index(k)) if co_tru else (None, None, None)
    return cach_cuc(b, None, nam, thang, ngay)


def ban_vd(stt, v25="a"):
    v = VD[str(stt)]
    b = ban(v["don"], int(v["cuc"]), v["gio"], v25)
    return b, cach_cuc(b, None, v["nam"], v["thang"], v["ngay"])


def nghi(b):
    return b.cuc.nghi


def lop_tren(b, p):
    """[(lớp, can)] can trên ở cung p theo kế hoạch: thiên can; ám can (甲 → nghi tuần thủ, V13 a)."""
    am = b[p].am_can
    return [("thiên", b[p].thien_can), ("ám", nghi(b) if am == "甲" else am)]


# ---------- Điều kiện của từng cách theo kế hoạch mục 2b–2c (V28 a) ----------
# loại "cap": ứng viên = (bàn, cung, lớp can trên); "can": ứng viên = (bàn, cung, lớp thiên/ám/địa).
# Khóa điều kiện: tren, duoi, can, mon, cung, than (thần địa bàn); giá trị = tập cho phép.
DK = {
    "L4-CC-01": ("天遁", "cap", dict(tren="丙", duoi="丁", mon="生")),
    "L4-CC-02": ("地遁", "cap", dict(tren="乙", duoi="己", mon="开", than="地阴合")),
    "L4-CC-03": ("人遁", "cap", dict(tren="丁", duoi="乙", mon="休生", than="阴")),
    "L4-CC-04": ("风遁", "can", dict(can="乙", mon="开休生", cung="4")),
    "L4-CC-05": ("云遁", "cap", dict(tren="乙", duoi="辛", mon="开休生", cung="2")),
    "L4-CC-06": ("龙遁", "cap", dict(tren="乙", duoi="壬", mon="开休生", cung="1")),
    "L4-CC-07": ("虎遁", "cap", dict(tren="乙", duoi="辛", mon="休生", cung="8")),
    "L4-CC-08": ("神遁", "can", dict(can="丙", mon="生", than="天")),
    "L4-CC-09": ("鬼遁", "cap", dict(tren="辛", duoi="丁", mon="休生杜", cung="8", than="地")),
    "L4-CC-10": ("真诈", "can", dict(can="乙丙丁", mon="开休生", than="阴")),
    "L4-CC-11": ("重诈", "can", dict(can="乙丙丁", mon="开休生", than="地")),
    "L4-CC-12": ("休诈", "can", dict(can="乙丙丁", mon="开休生", than="合")),
    "L4-CC-13": ("天假", "can", dict(can="乙丙丁", mon="景", than="天")),
    "L4-CC-14": ("地假", "can", dict(can="丁己癸", mon="杜", than="地")),
    "L4-CC-15": ("人假", "can", dict(can="壬", mon="惊", than="天")),
    "L4-CC-16": ("鬼假", "can", dict(can="丁己癸", mon="死", than="地")),
    "L4-CC-17": ("物假", "can", dict(can="丁己癸", mon="伤", than="合")),
    "L4-CC-18": ("青龙回首", "cap", dict(tren="戊", duoi="丙")),
    "L4-CC-19": ("飞鸟跌穴", "cap", dict(tren="丙", duoi="戊")),
    "L4-HC-01": ("青龙逃走", "cap", dict(tren="乙", duoi="辛")),
    "L4-HC-02": ("白虎猖狂", "cap", dict(tren="辛", duoi="乙")),
    "L4-HC-03": ("螣蛇妖矫", "cap", dict(tren="癸", duoi="丁")),
    "L4-HC-04": ("朱雀投江", "cap", dict(tren="丁", duoi="癸")),
    "L4-HC-05": ("太白火荧", "cap", dict(tren="庚", duoi="丙")),
    "L4-HC-06": ("荧入太白", "cap", dict(tren="丙", duoi="庚")),
    "L4-HC-11": ("大格", "thien", dict(tren="庚", duoi="癸")),
    "L4-HC-12": ("小格", "thien", dict(tren="庚", duoi="壬")),
    "L4-HC-13": ("刑格", "cap", dict(tren="庚", duoi="己")),
}
# Cách có nhiều nhánh (mỗi nhánh một bộ điều kiện)
DK_NHANH = {
    "L4-CC-23": ("三奇升殿", "can", [dict(can="乙", cung="3"), dict(can="丙", cung="9"), dict(can="丁", cung="7")]),
    "L4-CC-24": ("奇游禄位", "can", [dict(can="乙", cung="3"), dict(can="丙", cung="4"), dict(can="丁", cung="9")]),
    "L4-CC-27": ("天地奇仪相合", "cap", [dict(tren=a, duoi=b) for a, b in
                                    ("乙庚", "庚乙", "丙辛", "辛丙", "丁壬", "壬丁", "戊癸", "癸戊")]),
    "L4-CC-28": ("交泰", "cap", [dict(tren="乙", duoi="丁"), dict(tren="丁", duoi="丙")]),
    "L4-CC-29": ("天运昌气", "cap", [dict(tren="丁", duoi="乙")]),
}
DK_V28B = {  # câu ca 九遁歌 (V28 b): chỉ các độn khác (a)
    "L4-CC-02": ("地遁", "cap", dict(tren="乙", duoi="己", mon="开")),
    "L4-CC-03": ("人遁", "can", dict(can="丁", mon="休", than="阴")),
    "L4-CC-06": ("龙遁", "can", dict(can="乙", mon="休", cung="1")),
    "L4-CC-07": ("虎遁", "cap", dict(tren="辛", duoi="丙", mon="生", cung="8")),
    "L4-CC-09": ("鬼遁", "can", dict(can="丁", mon="休", than="地")),
}


# Phi Bàn (V17 a, V25 a), '临' = thần địa bàn (L4-QU-03): hai độn này không có trên bàn nào trong 1.080 bàn
# (máy đếm 05/11/2026). 丁加乙 không bao giờ ở cung có Thái Âm địa bàn; 辛加丁 ở Cấn 8 không gặp Cửu Địa địa bàn.
# Nếu '临' là thần thiên bàn: 人遁 có 8 bàn, 鬼遁 vẫn 0. Ghi vào BAN_GIAO, vấn đề mở.
KHONG_XAY_RA = {"L4-CC-03", "L4-CC-09"}


def ung_vien(k, loai, v28="a"):
    """[(cung, lớp, giá trị theo khóa điều kiện)] của một bàn."""
    b = ban(*k, v28=v28)
    ra = []
    for p in range(1, 10):
        o = b[p]
        chung = {"mon": o.mon, "cung": str(p), "than": o.dia_than}
        if loai in ("cap", "thien"):
            for lop, c in lop_tren(b, p)[:1 if loai == "thien" else 2]:
                ra.append((p, f"{lop}/địa", {**chung, "tren": c, "duoi": o.dia_can}))
        else:
            for lop, c in lop_tren(b, p) + [("địa", o.dia_can)]:
                ra.append((p, lop, {**chung, "can": c}))
    return ra


def thieu(gt, dk):
    """Các khóa điều kiện không đạt."""
    return [khoa for khoa, cho_phep in dk.items() if gt[khoa] not in cho_phep]


def doi_chieu(ma, ten_cach, loai, nhanh, v28="a"):
    """(số ứng viên đủ, {khóa: số ứng viên chỉ thiếu khóa đó}); assert kết quả mã = điều kiện."""
    du, gan = 0, {}
    for k in TAT_CA_BAN:
        co = {(c.cung, c.lop) for c in kq(k, v28=v28).tat_ca() if c.quy_tac == ma}
        can = set()
        for p, lop, gt in ung_vien(k, loai, v28):
            ds_thieu = [thieu(gt, dk) for dk in nhanh]
            if any(not t for t in ds_thieu):
                can.add((p, lop))
                du += 1
            elif len(nhanh) == 1 and len(ds_thieu[0]) == 1:
                gan[ds_thieu[0][0]] = gan.get(ds_thieu[0][0], 0) + 1
                assert (p, lop) not in co, f"{ten_cach} {k} cung {p} {lop}: thiếu {ds_thieu[0][0]} mà vẫn có"
        assert co == can, f"{ten_cach} {k}: mã {sorted(co)} ≠ điều kiện {sorted(can)}"
    return du, gan


# ---------- T3: điều kiện từng cách trên 1.080 bàn ----------
@pytest.mark.parametrize("ma", sorted(DK))
def test_du_dieu_kien_thi_co_thieu_tung_dieu_kien_thi_khong(ma):
    ten_cach, loai, dk = DK[ma]
    du, gan = doi_chieu(ma, ten_cach, loai, [dk])
    assert (du == 0) == (ma in KHONG_XAY_RA), f"{ten_cach}: {du} ứng viên đủ điều kiện"
    # mỗi điều kiện đều có trường hợp "chỉ thiếu điều kiện đó" để test thật sự chạm tới
    if ma not in KHONG_XAY_RA:
        assert set(gan) == set(dk), f"{ten_cach}: không có trường hợp chỉ thiếu {set(dk) - set(gan)}"


def ban_dung_tay(dk, bo=None):
    """Bàn thật (阳 1 乙丑) sửa cung có điều kiện 'cung' (mặc định 3) cho đủ dk; bo = khóa cố ý làm thiếu.
    Chỉ để thử điều kiện của mã, không phải bàn Phi Bàn có thật."""
    from dataclasses import replace
    b = ban("阳", 1, "乙丑")
    p = int(dk.get("cung", "3"))
    khac = {"tren": "壬", "duoi": "壬", "mon": "景", "than": "蛇"}
    gt = {k: (khac[k] if k == bo else v[0]) for k, v in dk.items() if k != "cung"}
    o = replace(b[p], thien_can=gt.get("tren", b[p].thien_can), am_can=gt.get("tren", b[p].am_can),
                dia_can=gt.get("duoi", b[p].dia_can), mon=gt.get("mon", b[p].mon), dia_than=gt.get("than", b[p].dia_than),
                thien_than="阴" if bo == "than" else b[p].thien_than)
    p_ra = (p % 9) + 1 if bo == "cung" else p
    o = replace(o, cung=p_ra)
    return replace(b, o={**b.o, p: replace(b[p_ra], cung=p) if bo == "cung" else o, **({p_ra: o} if bo == "cung" else {})}), p_ra


def test_ly_do_nhan_don_quy_don_khong_xay_ra():
    """Lý do của KHONG_XAY_RA: địa can xếp từ cung số cục theo 戊己庚辛壬癸丁丙乙, thần địa bàn xếp từ cung tuần thủ
    theo 符蛇阴合…, cùng một đường Lạc Thư (L2-DB-06, L2-YT-09). Vậy can thứ i và thần thứ j cùng cung khi và chỉ khi
    nghi tuần thủ là can thứ i − j (mod 9). Thái Âm (j = 2) trên 乙 (i = 8) cần tuần thủ 丁; Cửu Địa (j = 7) trên 丁
    (i = 6) cần tuần thủ 乙: không có, vì tuần thủ chỉ là 6 nghi 戊己庚辛壬癸. Điều kiện hỏng ngay ở địa can + thần
    địa bàn, chưa cần xét can trên hay môn."""
    nghi_ky = "戊己庚辛壬癸丁丙乙"
    gap = {}
    for k in TAT_CA_BAN:
        b = ban(*k)
        for p in range(1, 10):
            gap.setdefault(b[p].dia_can, set()).add(b[p].dia_than)
            j = "符蛇阴合勾常朱地天".index(b[p].dia_than) if b[p].dia_than in "符蛇阴合勾常朱地天" else \
                "符蛇阴合白常元地天".index(b[p].dia_than)
            assert nghi_ky[(nghi_ky.index(b[p].dia_can) - j) % 9] == b.cuc.nghi  # công thức đúng trên mọi cung
    assert "阴" not in gap["乙"] and "地" not in gap["丁"]
    assert len(gap["乙"]) == len(gap["丁"]) == 8
    # địa độn (a) chỉ có khi Cửu Địa trên địa 己: tuần thủ 辛 (tuần 甲午)
    assert {k for k in TAT_CA_BAN if any(c.quy_tac == "L4-CC-02" for c in kq(k).tat_ca())} <= \
           {k for k in TAT_CA_BAN if tuan_thu(k[2])[1] == "辛"}


@pytest.mark.parametrize("ma", sorted(KHONG_XAY_RA))
def test_don_khong_xay_ra_tren_phi_ban_van_kiem_dieu_kien(ma):
    ten_cach, _, dk = DK[ma]
    b, p = ban_dung_tay(dk)
    # lọc theo mã: ô khắc ứng 丁加乙 quyển 5 cũng tên 「人遁」 (L4-KU-04), là phần riêng
    assert any(c.quy_tac == ma for c in cach_cuc(b)[p])
    for khoa in dk:
        b, p = ban_dung_tay(dk, khoa)
        assert not any(c.quy_tac == ma for c in cach_cuc(b)[p]), f"{ten_cach}: thiếu {khoa} mà vẫn có"


@pytest.mark.parametrize("ma", sorted(DK_NHANH))
def test_cach_nhieu_nhanh(ma):
    ten_cach, loai, nhanh = DK_NHANH[ma]
    du, _ = doi_chieu(ma, ten_cach, loai, nhanh)
    assert du > 0


@pytest.mark.parametrize("ma", sorted(DK_V28B))
def test_cuu_don_theo_cau_ca_V28b(ma):
    ten_cach, loai, dk = DK_V28B[ma]
    du, gan = doi_chieu(ma, ten_cach, loai, [dk], v28="b")
    assert du > 0 and set(gan) == set(dk)


def test_V28_doi_ket_qua():
    """Nhân độn: (a) cần 丁加乙 + Hưu/Sinh, (b) chỉ cần 丁 + Hưu; có bàn có ở (b) mà không có ở (a)."""
    assert any(kq(k, v28="b").tim("人遁") and not kq(k).tim("人遁") for k in TAT_CA_BAN)
    assert all(c.ghi_chu == "V28 (b)" for k in TAT_CA_BAN[:60] for c in kq(k, v28="b").tim("天遁"))


def test_cuu_don_hieu_luc_ky_mo_hinh_buc():
    """「惟忌奇墓刑迫」: điều kiện hiệu lực, không làm mất tên cách (L4-QU-04); thiếu khi cung có tam kỳ nhập mộ,
    kích hình hoặc môn bức (L3)."""
    seen = set()
    for k in TAT_CA_BAN:
        tt = trang_thai(ban(*k))
        for c in kq(k).tat_ca():
            if c.quy_tac in [f"L4-CC-0{i}" for i in range(1, 10)]:
                xau = any(t.ten in ("迫", "击刑") or t.quy_tac == "L3-NM-01" for t in tt[c.cung])
                assert c.hieu_luc == (("忌奇墓刑迫", not xau),)
                seen.add(xau)
    assert seen == {True, False}


def test_ngu_gia_hieu_luc_buc_mo():
    seen = set()
    for k in TAT_CA_BAN:
        tt = trang_thai(ban(*k))
        for c in kq(k).tat_ca():
            if c.quy_tac in [f"L4-CC-{i}" for i in range(13, 18)]:
                xau = any(t.ten in ("迫", "入墓") for t in tt[c.cung])
                assert c.hieu_luc == (("忌迫墓", not xau),)
                seen.add(xau)
    assert seen == {True, False}


@pytest.mark.parametrize("ma,dk", [("L4-CC-24", "合吉门"), ("L4-CC-27", "合得吉门"), ("L4-CC-28", "遇吉门"),
                                   ("L4-CC-29", "遇吉门"), ("L4-CC-30", "遇吉门")])
def test_hieu_luc_cat_mon(ma, dk):
    """Cát môn = Khai, Hưu, Sinh (L4-QU-05): điều kiện hiệu lực, có cả trường hợp đủ và thiếu."""
    seen = set()
    for k in TAT_CA_BAN:
        b = ban(*k)
        for c in kq(k).tat_ca():
            if c.quy_tac == ma:
                assert c.hieu_luc == ((dk, b[c.cung].mon in CAT),)
                seen.add(b[c.cung].mon in CAT)
    assert seen == {True, False}


def test_mon_cung_hoa_nghia():
    """和 = cung sinh môn, 义 = môn sinh cung (L3-BC-02)."""
    for k in TAT_CA_BAN[::7]:
        b = ban(*k)
        for p in range(1, 10):
            qh = mon_cung(b[p].mon, p)
            co = {c.doi_tuong for c in kq(k)[p] if c.ten == "门宫和义"}
            assert co == ({"和"} if qh == "宫生门" else {"义"} if qh == "门生宫" else set())


@pytest.mark.parametrize("ma,ten_cach,tren", [("L4-HC-09", "飞干格", None), ("L4-HC-10", "伏干格", "庚"),
                                             ("L4-HC-14", "悖格", "丙"), ("L4-HC-15", "年月日时格", "庚")])
def test_cach_theo_can_tru(ma, ten_cach, tren):
    """飞干 (can ngày trên 庚), 伏干 (庚 trên can ngày), 悖格 (丙 trên can năm/tháng/ngày/giờ), 年月日时格 (庚 trên…).
    Can Giáp của trụ đổi thành nghi tuần thủ (L4-QU-06)."""
    du = 0
    for i, k in enumerate(TAT_CA_BAN):
        b = ban(*k)
        nam, thang, ngay = tru_cua(i)
        g = lambda cc: tuan_thu(cc)[1] if cc[0] == "甲" else cc[0]
        nc = g(ngay)
        co = {(c.cung, c.lop) for c in kq(k, True).tat_ca() if c.quy_tac == ma}
        can = set()
        for p in range(1, 10):
            for lop, c in lop_tren(b, p):
                d = b[p].dia_can
                if ma == "L4-HC-09":
                    ok = c == nc and d == "庚"
                elif ma == "L4-HC-10":
                    ok = c == "庚" and d == nc
                else:
                    ok = c == tren and d in {g(nam), g(thang), nc, g(k[2])}
                if ok:
                    can.add((p, f"{lop}/địa"))
        assert co == can, (ten_cach, k)
        du += len(can)
    assert du > 0


def test_ngu_bat_ngo_thoi_moi_cap_khac():
    """Can giờ khắc can ngày (ngũ hành can thật), không xét âm dương (L4-HC-18)."""
    b = ban("阳", 1, "甲子")
    for ngay in LUC_THAP:
        for gio in LUC_THAP[::7]:
            bg = ban("阳", 1, gio)
            co = any(c.ten == "五不遇时" for c in cach_cuc(bg, None, None, None, ngay).toan_ban)
            assert co == (KHAC[HANH_CAN[gio[0]]] == HANH_CAN[ngay[0]]), (gio, ngay)
    assert any(c.ten == "五不遇时" for c in cach_cuc(ban("阳", 8, "壬辰"), None, None, None, "丙午").toan_ban)
    assert not any(c.ten == "五不遇时" for c in cach_cuc(b, None, None, None, "甲子").toan_ban)


def test_thien_phu_thoi_va_ngoc_nu():
    bang = {"甲己": "己巳", "乙庚": "甲申", "丙辛": "甲午", "丁壬": "甲辰", "戊癸": "甲寅"}
    for ngay in LUC_THAP:
        for gio in LUC_THAP:
            if gio[0] in "甲己" or gio in bang.values():
                c = cach_cuc(ban("阳", 3, gio), None, None, None, ngay).toan_ban
                assert any(x.ten == "天辅时" for x in c) == any(ngay[0] in k and gio == g for k, g in bang.items())
    for gio in LUC_THAP:
        assert any(x.ten == "玉女守门" for x in kq(("阴", 5, gio)).toan_ban) == (gio in ("庚午", "庚子", "己卯", "戊子"))


def test_hung_cach_lay_tu_L3():
    """六仪击刑, 三奇入墓, 星门入墓, 门宫迫制 (cung), 时干入墓, 伏吟, 返吟 (cả bàn) đọc thẳng từ L3 (L4-HC-19…25)."""
    map_l3 = {"L3-KH-01": "L4-HC-19", "L3-NM-01": "L4-HC-20", "L3-NM-03": "L4-HC-22", "L3-BC-01": "L4-HC-25"}
    for k in TAT_CA_BAN:
        tt = trang_thai(ban(*k))
        for p in range(1, 10):
            l3 = sorted(map_l3[t.quy_tac] for t in tt[p] if t.quy_tac in map_l3)
            assert sorted(c.quy_tac for c in kq(k)[p] if c.quy_tac in map_l3.values()) == l3
        assert any(c.ten == "时干入墓" for c in kq(k).toan_ban) == (k[2] in ("戊戌", "壬辰", "丙戌", "癸未", "丁丑"))
        assert any(c.ten == "伏吟" for c in kq(k).toan_ban) == (tt.phuc_ngam == {"sao", "than", "mon"})
        assert not any(c.ten == "返吟" for c in kq(k).toan_ban)  # Phi Bàn V17 a: 0/1.080 (L3-PP-02)


# ---------- T3: bảng của sách ----------
@pytest.mark.parametrize("r", dong("khac_ung"), ids=ten)
def test_khac_ung_81_o(r):
    tren, duoi = r["doi_tuong"].split("加")
    t, ma = khac_ung(tren, duoi)
    assert t == r["dap_an"] and ma == f"L4-KU-0{'戊乙丙丁己庚辛壬癸'.index(tren) + 1}"


def test_khac_ung_du_81_o_khong_trung():
    assert len({r["doi_tuong"] for r in dong("khac_ung")}) == 81


@pytest.mark.parametrize("r", dong("ung_cung"), ids=ten)
def test_tam_ky_dao_cung_23_o(r):
    assert tam_ky_dao_cung(r["doi_tuong"], int(r["dap_an"])) == f"{r['doi_tuong']}到{TEN_CUNG[int(r['dap_an'])]}"


def test_tam_ky_dao_cung_dung_23_o():
    assert UNG_CUNG == {(r["doi_tuong"], int(r["dap_an"])) for r in dong("ung_cung")}
    for r in dong("ung_cung_khong_co"):
        with pytest.raises(ChuaCoNguon):
            tam_ky_dao_cung(r["doi_tuong"], int(r["dap_an"]))
    with pytest.raises(ChuaCoNguon):
        tam_ky_dao_cung("丙", 5)


@pytest.mark.parametrize("r", dong("ca_thap_can") + dong("ca_cuu_tinh") + dong("ca_bat_mon"), ids=ten)
def test_ba_bai_ca_27_cau(r):
    bang = {"ca_thap_can": CA_THAP_CAN, "ca_cuu_tinh": CA_CUU_TINH, "ca_bat_mon": CA_BAT_MON}[r["loai"]]
    assert bang[r["doi_tuong"]] == r["chu_dung"]


def test_ba_bai_ca_du_cau():
    assert (len(CA_THAP_CAN), len(CA_CUU_TINH), len(CA_BAT_MON)) == (10, 9, 8)
    with pytest.raises(ChuaCoNguon):
        ca_bat_mon("中")


# ---------- T4: 18 câu tác giả gọi tên cách ----------
@pytest.mark.parametrize("r", dong("tac_gia_cach", "tac-gia"), ids=ten)
def test_tac_gia_goi_ten_cach(r):
    _, k = ban_vd(r["vi_du"])
    if r["lop_can"] == "bàn" and r["dap_an"] in ("五不遇时", "伏吟"):
        assert any(c.ten == r["dap_an"] for c in k.toan_ban)
        return
    if not r["cung"]:  # 伏干格 vd 17: chỉ kiểm "bàn có"
        assert k.tim(r["dap_an"])
        return
    ds = [c for c in k[int(r["cung"])] if c.ten == r["dap_an"] and c.lop == r["lop_can"]
          and (not r["doi_tuong"] or c.doi_tuong.endswith(r["doi_tuong"]) or c.doi_tuong == r["doi_tuong"])]
    assert ds, f"vd {r['vi_du']} cung {r['cung']}: không có {r['dap_an']} ({r['lop_can']})"
    if r["hieu_luc"]:
        dk, gt = r["hieu_luc"].split("=")
        assert any(c.hieu_luc == ((dk, gt == "đủ"),) for c in ds)


def test_tac_gia_18_cau():
    assert len(dong("tac_gia_cach", "tac-gia")) == 18


def test_vd17_phuc_can_cach_o_cung_1_am_can():
    _, k = ban_vd(17)
    assert [(c.cung, c.lop) for c in k.tim("伏干格")] == [(1, "ám/địa")]


# ---------- T5: 16 câu cặp can → ô khắc ứng ----------
@pytest.mark.parametrize("r", dong("tac_gia_cap", "tac-gia", "hieu-dinh"), ids=ten)
def test_tac_gia_cap_can_khac_ung(r):
    v25 = r["bien_the"].split("=")[1] if r["bien_the"] else "a"
    _, k = ban_vd(r["vi_du"], v25)
    p = int(r["cung"])
    ds = [c for c in k[p] if c.loai == "khac_ung" and c.lop == r["lop_can"] and c.doi_tuong == r["doi_tuong"]]
    assert len(ds) == 1 and ds[0].ten == r["dap_an"]


def test_vd22_chi_dung_V25b_chung_cu_nguoc():
    """vd 22 「值使泊兑，得壬加辛」: ám can theo V25 (a) ở cung 7 là 丁, không phải 壬 (kế hoạch mục 7)."""
    b, k = ban_vd(22, "a")
    assert b[7].am_can == "丁" and not any(c.doi_tuong == "壬加辛" for c in k[7])
    b, k = ban_vd(22, "b")
    assert b[7].am_can == "壬"


def test_16_cau_cap_can():
    assert len(dong("tac_gia_cap")) == 16


# ---------- T6: tính chất trên 1.080 bàn ----------
TAP_GIO = {
    "相佐": {g for g in LUC_THAP if g[0] in "乙丙丁"},
    "飞宫格": {g for g in LUC_THAP if g[0] == "庚"} | {"甲申"},
    "天网四张格": {g for g in LUC_THAP if g[0] == "癸"} | {"甲寅"},
    # hai tập dưới do máy đếm 05/11/2026 (thiên can ở cung tuần thủ chỉ phụ thuộc giờ)
    "伏宫格": {"甲申", "丙寅", "丁未", "乙卯", "壬寅", "庚寅", "戊寅"},
    "欢怡": {"乙未", "丙戌", "丙申", "丁亥", "戊戌", "戊申", "己巳", "己酉", "庚午", "庚戌", "庚申", "辛巳", "辛未",
             "辛酉", "壬午", "壬戌", "癸巳", "癸未"},
}


@pytest.mark.parametrize("r", dong("tinh_chat", "tinh-chat"), ids=lambda r: r["doi_tuong"])
def test_tinh_chat_1080_ban(r):
    if r["doi_tuong"] in TAP_GIO:
        co = {k for k in TAT_CA_BAN if kq(k).tim(r["doi_tuong"])}
        assert len(co) == int(r["dap_an"])
        assert co == {k for k in TAT_CA_BAN if k[2] in TAP_GIO[r["doi_tuong"]]}
        assert all(len(kq(k).tim(r["doi_tuong"])) == 1 for k in co)
    else:  # mỗi bàn 9 cặp thiên/địa khác nhau từng đôi
        n = 0
        for k in TAT_CA_BAN:
            cap = [c.doi_tuong for c in kq(k).tat_ca() if c.loai == "khac_ung" and c.lop == "thiên/địa"]
            n += len(cap) == 9 == len(set(cap))
        assert n == int(r["dap_an"])


def test_vi_tri_cach_theo_truc_phu():
    for k in TAT_CA_BAN:
        b = ban(*k)
        for ten_cach, cung in (("相佐", b.cung_can_gio), ("飞宫格", b.cung_can_gio), ("天网四张格", b.cung_can_gio),
                               ("欢怡", b.cuc.cung_tuan_thu), ("伏宫格", b.cuc.cung_tuan_thu)):
            assert all(c.cung == cung for c in kq(k).tim(ten_cach))
        for c in kq(k).tim("天网四张格"):
            q = next(p for p in range(1, 10) if b[p].thien_can == "癸")
            assert c.ghi_chu.startswith("网高" if q >= 5 else "网低")


# ---------- T7: mọi cách kèm mã quy tắc và nguồn ----------
def test_nguon_khop_bang_quy_tac_L4():
    assert set(NGUON) == set(QT4)
    for ma, nguon in NGUON.items():
        r = QT4[ma]
        assert nguon == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", ma


def test_moi_cach_co_nguon_1080_ban():
    dem = {}
    for k in TAT_CA_BAN:
        for c in kq(k, True).tat_ca():
            assert c.quy_tac in NGUON and c.nguon and c.lop
            dem[c.quy_tac] = dem.get(c.quy_tac, 0) + 1
    khong_tren_ban = ({m for m in NGUON if m.startswith("L4-QU")} | set(CHUA_HO_TRO) | KHONG_XAY_RA
                      | {"L4-KU-11", "L4-KU-12", "L4-KU-13", "L4-HC-24"})  # 返吟 cả bàn: 0/1.080 (L3-PP-02)
    # 天辅时, 玉女守门 phụ thuộc cặp ngày/giờ cụ thể: kiểm riêng ở test_thien_phu_thoi_va_ngoc_nu
    assert set(dem) | {"L4-CC-22"} == set(NGUON) - khong_tren_ban, sorted(set(NGUON) - khong_tren_ban - set(dem))


def test_khac_ung_moi_cung_moi_lop():
    """Mỗi cung có đúng 2 ô khắc ứng: thiên/địa và ám/địa (L4-QU-01), xét cả Trung 5 (L4-QU-07)."""
    for k in TAT_CA_BAN[::5]:
        for p in range(1, 10):
            assert sorted(c.lop for c in kq(k)[p] if c.loai == "khac_ung") == ["thiên/địa", "ám/địa"]


def test_am_can_giap_doi_theo_V13():
    k = ("阳", 1, "乙丑")  # tuần 甲子: ám 甲 ở cung tuần thủ (V25 a)
    b = ban(*k)
    p = next(p for p in range(1, 10) if b[p].am_can == "甲")
    assert any(c.doi_tuong == f"{b.cuc.nghi}加{b[p].dia_can}" and c.lop == "ám/địa" for c in kq(k)[p])
    b2 = ban(*k, v13="b")
    kb = cach_cuc(b2)
    assert any(c.doi_tuong == f"戊加{b2[p].dia_can}" and c.lop == "ám/địa" for c in kb[p])


# ---------- T8: chỗ chưa đủ chữ ----------
@pytest.mark.parametrize("ma", sorted(CHUA_HO_TRO))
def test_chua_du_chu_bao_chua_ho_tro(ma):
    with pytest.raises(ChuaHoTro):
        xet_cach(ma, ban("阳", 1, "乙丑"))
    assert QT4[ma]["trang_thai"].startswith("Có vị trí") and "ChuaHoTro" in QT4[ma]["ghi_chu"]
    assert ma in {m for m, _ in kq(("阳", 1, "乙丑")).chua_xet}


def test_chua_du_chu_du_7_cho():
    """Kế hoạch mục 1: 三奇得使, 玉女守门 (2 phần), 地罗遮格, cặp 甲己, 乙到兑; thêm câu phụ 风遁 (丙奇与开门临坤宫)."""
    assert set(CHUA_HO_TRO) == {"L4-CC-20", "L4-CC-21A", "L4-CC-21B", "L4-HC-17", "L4-CC-27A", "L4-CC-04A"}
    k = next(k for k in TAT_CA_BAN if ban(*k)[7].thien_can == "乙")
    assert not any(c.loai == "ung_cung" for c in kq(k)[7] if c.doi_tuong == "乙")
    assert any(m == "L4-KU-10" and "乙" in l for m, l in kq(k).chua_xet)


def test_xet_cach_mot_ma():
    b = ban("阳", 3, "庚辰")
    assert [c.ten for c in xet_cach("L4-HC-07", b)] == ["飞宫格"]


# ---------- T9: chặn C6 ----------
@pytest.mark.parametrize("cau_hinh", [
    CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.MINH_PHAP),
    CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.PHI_BAN_CO,
            bo_cach_cuc=HeLuanGiai.MINH_PHAP),
    CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.PHI_BAN_CO,
            bo_cach_cuc=HeLuanGiai.DUONG_BAN),
    CauHinh(CoChe.CHUYEN_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.PHI_BAN_CO),
], ids=["minh-phap", "bo-minh-phap", "bo-duong-ban", "chuyen-ban"])
def test_C6_cau_hinh_phai_khac(cau_hinh):
    with pytest.raises(ToHopCam) as e:
        cach_cuc(ban("阳", 1, "乙丑"), cau_hinh=cau_hinh)
    assert e.value.ma == "C6"


def test_C6_ban_khong_phai_phi_ban():
    with pytest.raises(ToHopCam) as e:
        kiem_c6(object(), PHI_BAN_U1B)
    assert e.value.ma == "C6"


def test_trang_thai_L3_phai_cung_ban():
    with pytest.raises(ValueError):
        cach_cuc(ban("阳", 1, "乙丑"), trang_thai(ban("阳", 1, "丙寅")))


# ---------- Ghép L0 → L4 ----------
def test_lap_ban_tu_thoi_diem_co_cach_cuc():
    t = datetime(2016, 6, 1, 10, 0, tzinfo=timezone(timedelta(hours=8)))
    kq0 = lap_ban_tu_thoi_diem(t)
    cc = kq0.cach_cuc
    assert cc.gio == kq0.tu_tru.gio
    assert cc == cach_cuc(kq0.ban, kq0.trang_thai, kq0.tu_tru.nam, kq0.tu_tru.thang, kq0.tu_tru.ngay)
    assert sum(c.loai == "khac_ung" for c in cc.tat_ca()) == 18

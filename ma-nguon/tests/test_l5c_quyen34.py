# -*- coding: utf-8 -*-
"""L5c lượt 3 — CQ quyển 34 (武侯玄机赋下篇) tr.pdf 202–210 (xem ảnh 09/11/2026). Tiêu chí của KE_HOACH_L5C_PHI_BAN.md mục 5, 7.

Anh Dũng duyệt 09/11/2026 (ô tích): (1) 7 phép 推占克应 chỉ là bảng tra theo yếu tố, không gắn vào cung nào (như L4-KU-11…13);
(2) bài 择日 tr.pdf 208–209 ngoài phạm vi U5. Phân loại 34b (年命, U5), 34c (chọn ngày, Loại), 34d (lời bạt, căn cứ) theo kế hoạch
mục 2, 8. Không có mục dụng thần mới (MUC giữ 131 mục) → không có câu chết / cặp ngược mới.

Bảng duyệt (can → nhóm hành, màu sao, hành môn, cách → mã L4) viết sẵn trong test, không lấy từ mã (bài học lượt 2).
"""
import csv
import json

import pytest
from conftest import QUY_TAC
from l5_chung import TAT_CA_BAN, tru_cua

from kmdg.co_so import HANH_MON
from kmdg.l2_phi_ban import lap_ban
from kmdg.l3_trang_thai import trang_thai
from kmdg.l4_cach_cuc import cach_cuc
from kmdg.l5_dung_than import MUC
from kmdg.l5_khac_ung_34 import BANG_34, DONG_LC_34, PHEP, dong_chung, tra_khac_ung
from kmdg.l5_yeu_to import duong_tuong
from kmdg.loi import ChuaCoNguon
from kmdg.xuat_json import bang_khac_ung_json

QT5 = {r["ma"]: r for r in csv.DictReader(open(QUY_TAC / "quy_tac_L5.csv", encoding="utf-8"))
       if r["phai"] == "Phi Bàn"}   # bảng L5 có thêm dòng L5D- của Dương Bàn từ 12/11/2026
QT4 = {r["ma"]: r for r in csv.DictReader(open(QUY_TAC / "quy_tac_L4.csv", encoding="utf-8"))}
DT32 = "L5 武侯玄机赋 và loại thần (quyển 32–35)"

# ---- Bảng duyệt viết tay (theo ảnh tr.pdf 202–204) ----
NHOM = {"甲": "甲乙", "乙": "甲乙", "丙": "丙丁", "丁": "丙丁", "戊": "戊己", "己": "戊己", "庚": "庚辛", "辛": "庚辛",
        "壬": "壬癸", "癸": "壬癸"}
MAU_SAO = {"蓬": "白", "芮": "黑", "冲": "碧", "辅": "绿", "禽": "黄", "心": "白", "柱": "赤", "任": "白", "英": "紫"}
HANH_MON_SACH = {"休": "水", "生": "土", "伤": "木", "杜": "木", "景": "火", "死": "土", "惊": "金", "开": "金"}
CACH = {"L4-HC-19": ("CC-击刑", "六仪击刑"), "L4-HC-13": ("CC-刑格", "刑格"), "L4-HC-20": ("CC-入墓", "三奇入墓"),
        "L4-HC-21": ("CC-入墓", "时干入墓"), "L4-HC-07": ("CC-飞宫", "飞宫格"), "L4-HC-08": ("CC-伏宫", "伏宫格"),
        "L4-CC-21": ("CC-玉女", "玉女守门"), "L4-HC-01": ("CC-龙逃", "青龙逃走"), "L4-HC-02": ("CC-虎狂", "白虎猖狂"),
        "L4-HC-05": ("CC-白入荧", "太白火荧"), "L4-HC-06": ("CC-荧入白", "荧入太白"), "L4-CC-18": ("CC-龙首", "青龙回首"),
        "L4-CC-19": ("CC-鸟穴", "飞鸟跌穴")}
TUONG_AD = {"符": "AD-符", "蛇": "AD-蛇", "合": "AD-合", "白": "AD-白", "元": "AD-元", "天": "AD-天",
            "元蛇": "AD-元蛇", "蛇元": "AD-元蛇", "白天": "AD-白天", "天白": "AD-白天", "阴合": "AD-阴合", "合阴": "AD-阴合"}
SO_PHEP = {"": 1, "奇仪": 5, "星": 10, "将": 8, "时干": 5, "门": 8, "将神": 9, "格": 14}


# ---- B5: số dòng ----
def test_b5_so_dong():
    """60 dòng tra (1 chung + 7 phép), 15 dòng LC (12 U5, 2 Loại, 1 căn cứ); mã không trùng; trang 202–204 / 204–210."""
    assert {p: sum(d.phep == p for d in BANG_34) for p in SO_PHEP} == SO_PHEP and len(BANG_34) == 60
    assert list(PHEP) == ["奇仪", "星", "将", "时干", "门", "将神", "格"]
    ma = [d.ma for d in BANG_34] + [d.ma for d in DONG_LC_34]
    assert len(set(ma)) == len(ma) == 75
    assert all(202 <= d.trang <= 204 for d in BANG_34)
    assert [d.ma for d in DONG_LC_34] == [f"L5-LC-{i:02d}" for i in range(1, 16)]
    tt = [d.trang_thai.split(" ")[0] for d in DONG_LC_34]
    assert tt.count("Ngoài") == 12 and tt.count("Loại") == 2 and tt.count("Căn") == 1


def test_khong_co_muc_dung_than_quyen34():
    """Bảng tra không gắn bàn: không thêm mục / câu vào MUC (131 mục trước lượt 4; quyển 35 thêm 2 mục riêng)."""
    assert sum(m.dot != "L5c-35" for m in MUC.values()) == 131 and not any(m.dot.endswith("34") for m in MUC.values())


# ---- B1: bảng quy tắc ----
def test_b1_dong_bang_tra():
    for d in BANG_34:
        r = QT5[d.ma]
        assert r["chu_de"] == DT32 and r["sach"] == "CQ" and r["vi_tri"] == f"tr.pdf {d.trang}"
        assert r["trang_in"] == str(d.trang - 15) and r["khoa_tra"] == d.khoa
        assert "đã đối chiếu ảnh 09/11/2026" in r["trang_thai"] and "không gắn vào bàn" in r["trang_thai"]
        assert f"「{d.chu}」" in r["noi_dung"] and f"「{d.phu}」" in r["noi_dung"]


def test_b1_dong_ngoai_pham_vi_loai_can_cu():
    for d in DONG_LC_34:
        r = QT5[d.ma]
        assert r["chu_de"] == DT32 and r["khoa_tra"] == d.khoa and r["trang_thai"].startswith(d.trang_thai.split(";")[0])
    assert QT5["L5-LC-12"]["trang_thai"].startswith("Ngoài phạm vi bản 1 (U5")
    assert "anh Dũng duyệt 09/11/2026" in QT5["L5-LC-12"]["ghi_chu"]
    assert all(QT5[f"L5-LC-{i:02d}"]["trang_thai"].startswith("Loại") for i in (13, 14))
    r = QT5["L5-LC-15"]
    assert r["vi_tri"] == "tr.pdf 209–210" and "星源氏识" in r["noi_dung"] and "先观符使两宫" in r["nguon_phu"]
    assert r["trang_thai"].startswith("Căn cứ lớp tác giả")


def test_b1_chu_theo_anh_va_hieu_dinh():
    """Chỗ ảnh khác OCR và hai chú hiệu đính tr.pdf 203 (bản đáy thiếu / 「青赤」, khớp bản chép ichingtrilogy)."""
    t = {d.ma: d for d in BANG_34}
    assert "壬先射覆" in t["L5-KV-00"].phu and "恍惚" in t["L5-KV-00"].phu
    assert t["L5-KV-BT-蛇"].phu.startswith("螣蛇非丑") and "秽污" in t["L5-KV-AD-元"].phu
    assert "猖狂" in t["L5-KV-CC-虎狂"].phu and "刀□" in t["L5-KV-BT-天"].chu
    assert "御定奇门宝鉴" in t["L5-KV-BT-白"].ghi_chu and "御定奇门宝鉴" in t["L5-KV-BT-元"].ghi_chu
    assert "花卉、直瘦" in t["L5-KV-TC-甲乙"].chu and "青赤" in t["L5-KV-TC-甲乙"].ghi_chu
    assert "击刑" in t["L5-KV-CC-击刑"].ghi_chu and "OCR xáo dòng" in t["L5-KV-CC-击刑"].ghi_chu


# ---- B6: tra theo bảng duyệt ----
@pytest.mark.parametrize("phep", ["奇仪", "时干"])
@pytest.mark.parametrize("can", list(NHOM))
def test_tra_can(phep, can):
    d = tra_khac_ung(phep, can)
    ma = {"奇仪": "QN", "时干": "TC"}[phep]
    assert d.ma == f"L5-KV-{ma}-{NHOM[can]}"


@pytest.mark.parametrize("sao", list(MAU_SAO))
def test_tra_sao_mau(sao):
    d = tra_khac_ung("星", sao)
    assert d.ma == f"L5-KV-CT-{sao}" and f"其色为{MAU_SAO[sao]}" in d.chu


@pytest.mark.parametrize("mon", list(HANH_MON_SACH))
def test_tra_mon_hanh_khop_l3(mon):
    """Hành môn trong lời giải trùng bảng hành môn dùng ở L3 (co_so.HANH_MON)."""
    d = tra_khac_ung("门", mon)
    assert d.ma == f"L5-KV-BM-{mon}" and d.chu.startswith(f"{mon}门属{HANH_MON_SACH[mon]}")
    assert HANH_MON[mon] == HANH_MON_SACH[mon]


@pytest.mark.parametrize("t", list("符蛇阴合白元地天"))
def test_tra_tam_tuong(t):
    assert tra_khac_ung("将", t).ma == f"L5-KV-BT-{t}"


@pytest.mark.parametrize("yt", list(TUONG_AD))
def test_tra_tuong_than_va_cap_khong_thu_tu(yt):
    assert tra_khac_ung("将神", yt).ma == f"L5-KV-{TUONG_AD[yt]}"


@pytest.mark.parametrize("ma", list(CACH))
def test_tra_cach_khop_ten_l4(ma):
    """Mỗi cách của phép 诸格 tra ra đúng dòng; mã L4 có trong bảng L4 và đúng tên cách."""
    assert tra_khac_ung("格", ma).ma == f"L5-KV-{CACH[ma][0]}"
    assert CACH[ma][1] in QT4[ma]["chu_de_nho"]


def test_tra_ben_dinh_va_dong_chung():
    assert tra_khac_ung("格", "丙丁相合").ma == "L5-KV-CC-丙丁"
    assert dong_chung("星").ma == "L5-KV-CT-00" and dong_chung("格").ma == "L5-KV-CC-00" and dong_chung("门") is None


@pytest.mark.parametrize("phep, yt", [("门", "中"), ("将神", "地"), ("将神", "阴"), ("将神", "地天"), ("格", "L4-HC-11"),
                                      ("奇仪", "甲乙"), ("时干", "子"), ("星", "*"), ("年命", "甲"), ("将", "朱")])
def test_khong_co_trong_sach_thi_chua_co_nguon(phep, yt):
    with pytest.raises(ChuaCoNguon):
        tra_khac_ung(phep, yt)


# ---- B3: phủ 1.080 bàn ----
def test_phu_1080_ban():
    """Mọi can, sao, môn (trừ 中), tướng 阳将 có trên 1.080 bàn đều tra được; mỗi cách của phép 诸格 có ở ít nhất một bàn
    (không có dòng tra chết), 丙丁相合 (丙加丁 / 丁加丙 thiên trên địa) cũng vậy."""
    gap = {ma: 0 for ma in CACH}
    gap["丙丁相合"] = 0
    for i, k in enumerate(TAT_CA_BAN):
        b = lap_ban(*k)
        for p in range(1, 10):
            o = b[p]
            for c in filter(None, (o.thien_can, o.dia_can)):
                tra_khac_ung("奇仪", c)
            tra_khac_ung("星", o.thien_sao)
            if o.mon != "中":
                tra_khac_ung("门", o.mon)
            if {o.thien_can, o.dia_can} == {"丙", "丁"}:
                gap["丙丁相合"] += 1
        for t, _ in duong_tuong(b).values():
            tra_khac_ung("将", t)
        tra_khac_ung("时干", b.cuc.gio[0])
        nam, thang, ngay, _ = tru_cua(i)
        l4 = cach_cuc(b, trang_thai(b, ngay, thang), nam, thang, ngay)
        for ma in {c.quy_tac for c in l4.tat_ca()} & set(CACH):
            gap[ma] += 1
    assert all(v > 0 for v in gap.values()), {k: v for k, v in gap.items() if not v}


# ---- Hợp đồng đầu ra ----
def test_json_bang_tra():
    j = json.loads(json.dumps(bang_khac_ung_json(), ensure_ascii=False))
    assert len(j) == 60 and [x["ma"] for x in j] == [d.ma for d in BANG_34]
    for x, d in zip(j, BANG_34):
        n = x["nguon"]
        assert n["sach"] == "CQ" and n["tr_pdf"] == str(d.trang) and n["tr_in"] == str(d.trang - 15)
        assert "không gắn vào bàn" in n["trang_thai"]
    assert j[0]["phep"] is None and j[0]["yeu_to"] == []
    assert next(x for x in j if x["ma"] == "L5-KV-CT-00")["yeu_to"] == []

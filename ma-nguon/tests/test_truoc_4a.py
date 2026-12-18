# -*- coding: utf-8 -*-
"""Bốn quyết định trước lượt 4a (anh Dũng chốt 15/11/2026; số đo và ví dụ sách ở bao-cao/truoc-4a/):
- T3-a: lời cờ 「冲则不为入墓」 đi theo 五假, mốc ứng kỳ 冲墓 / 冲库 (L5D-UK-09), lời tránh phương 时干入墓 (L5D-CK-09); can Trung 5
  gửi áp như can chính; hiệu lực 「忌迫墓」 không đổi (ca 鬼假 阴7局 giờ 甲午 vẫn "không đạt", kèm lời cờ).
- DB-CT-a / b / c, LICH-a: các phần sau của tệp.
GC-03-a có test ở tests/test_l5_chu_khach.py (test_gc03_theo_nguoi_*).
"""
import pytest

from kmdg.co_so import LUC_THAP
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l3_duong_ban import CO_XUNG, KHOA_CO_XUNG, co_xung, trang_thai
from kmdg.l4_duong_ban import cach_cuc
from kmdg.l5_duong_ban_chu_khach import quyet_sach
from kmdg.l5_duong_ban_ung_ky import moc_ung_ky
from kmdg.l5_duong_ban_yeu_to import NguCanhDB

TRU = ("乙亥", "壬午", "癸酉")   # năm, tháng, ngày (bộ trụ của tests/test_l5_duong_ban.py)
GIA = "L4D-CC-09"              # 五假: 09A 天假, 09B / 09BK 地假, 09C 人假, 09D / 09DK 神假, 09E 鬼假


def ngu_canh(don, cuc, gio):
    b = lap_ban(don, cuc, gio)
    nam, thang, ngay = TRU
    tt = trang_thai(b, ngay, thang)
    l4 = cach_cuc(b, tt, nam, thang, ngay)
    return NguCanhDB(b, nam, thang, ngay, l3=tt, l4=l4)


# ---------- T3-a ----------
def test_t3a_co_xung_ham():
    assert KHOA_CO_XUNG in CO_XUNG and "KNCM tr.pdf 78" in CO_XUNG
    assert co_xung("x; " + CO_XUNG) == CO_XUNG and co_xung("") == "" and co_xung(None) == "" and co_xung("入墓") == ""


def test_t3a_quy_gia_am7_giap_ngo():
    """Ca anh Dũng xét 15/11/2026: 阴7局 giờ 甲午, Khôn 2 có 死门 + 九地 + thiên 癸 = 鬼假; 癸 nhập mộ ở Khôn 2 (未); dưới có
    庚 gốc Trung 5 gửi Khôn 2, 癸 (甲寅) với 庚 (甲申) xung. Chốt: can gửi áp như can chính — 鬼假 vẫn 「忌迫墓」 không đạt, ghi
    chú kèm lời cờ để người đọc tự cân (TKCM-004 tr.pdf 187–188: tác giả vẫn coi 癸 nhập mộ ở đúng thế này)."""
    nc = ngu_canh("阴", 7, "甲午")
    o = nc.ban[2]
    assert (o.mon, o.thien_than, o.thien_can, o.dia_can_ky) == ("死", "地", "癸", "庚")
    mo = [t for t in nc.trang_thai[2] if t.doi_tuong == "can:癸" and t.ten in ("入墓", "入库")]
    assert len(mo) == 1 and co_xung(mo[0].ghi_chu)
    gia = [c for c in nc.cach_cuc[2] if c.quy_tac == "L4D-CC-09E"]
    assert [(c.ten, c.hieu_luc) for c in gia] == [("鬼假", (("忌迫墓", False),))]
    assert gia[0].ghi_chu == "癸: " + CO_XUNG
    # môn không bức, không nhập mộ: can nhập mộ là lý do duy nhất → đúng ca cần lời cờ
    assert not [t for t in nc.trang_thai[2] if t.lop == "mon" and t.ten in ("迫", "入墓", "入库")]


def test_t3a_ngu_gia_khong_co_thi_khong_them_chu():
    """五假 mà can không mang cờ: ghi chú như trước (không thêm chữ → JSON các ca đang chạy không đổi)."""
    nc = ngu_canh("阴", 7, "甲午")
    for p in range(1, 10):
        for c in nc.cach_cuc[p]:
            if c.quy_tac.startswith(GIA) and (p, c.ten) != (2, "鬼假"):
                assert KHOA_CO_XUNG not in c.ghi_chu


@pytest.mark.slow
def test_t3a_bat_bien_1080():
    """Bất biến trên 1.080 bàn Chuyển Bàn: (1) 五假 nhắc cờ ⇔ can của nó có trạng thái nhập mộ / khố mang cờ; hiệu lực không
    phụ thuộc cờ; (2) ô can nhập mộ / khố mang cờ là dụng thần → mọi mốc L5D-UK-09 của nó kèm cờ, ô không cờ thì không;
    (3) lời L5D-CK-09 时干入墓 kèm cờ ⇔ cách 时干入墓 (L4D-HC-21) của cung mang cờ. Số đo 15/11/2026: 4 / 315 cách 五假;
    108 ô, 432 / 432 mốc; 19 / 162 lời."""
    so = dict(gia=0, gia_co=0, o=0, moc=0, moc_co=0, ck=0, ck_co=0, khong_co_moc=0)
    for don in "阳阴":
        for cuc in range(1, 10):
            for g in LUC_THAP:
                nc = ngu_canh(don, cuc, g)
                tt, l4 = nc.trang_thai, nc.cach_cuc
                for p in range(1, 10):
                    for c in l4[p]:
                        if not c.quy_tac.startswith(GIA):
                            continue
                        can = c.doi_tuong.split(",")[0]
                        mo = [t for t in tt[p] if t.doi_tuong == f"can:{can}" and t.ten in ("入墓", "入库")]
                        co = any(co_xung(t.ghi_chu) for t in mo)
                        assert (KHOA_CO_XUNG in c.ghi_chu) == co, (don, cuc, g, p, c.ten)
                        if mo:
                            assert c.hieu_luc == (("忌迫墓", False),)
                        so["gia"] += 1
                        so["gia_co"] += co
                    for t in tt[p]:
                        if t.lop != "can" or t.ten not in ("入墓", "入库"):
                            continue
                        ds = [m for m in moc_ung_ky(nc, (t.doi_tuong,)).moc if m.ma == "L5D-UK-09"
                              and f"ở cung {p} " in m.phuong_phap]
                        co = bool(co_xung(t.ghi_chu))
                        for m in ds:
                            assert (CO_XUNG in m.co) == co, (don, cuc, g, p, t.doi_tuong)
                        if co:
                            so["o"] += 1
                            so["moc"] += len(ds)
                            so["moc_co"] += sum(CO_XUNG in m.co for m in ds)
                        else:
                            so["khong_co_moc"] += len(ds)
                for l in quyet_sach(nc).gio:
                    if l.o != "时干入墓":
                        continue
                    co = any(co_xung(c.ghi_chu) for c in l4[l.cung] if c.quy_tac == "L4D-HC-21")
                    assert (CO_XUNG in l.ghi_chu) == co and l.ghi_chu.startswith(f"phương cung {l.cung}")
                    so["ck"] += 1
                    so["ck_co"] += co
    assert (so["gia"], so["gia_co"]) == (315, 4)
    assert (so["o"], so["moc"], so["moc_co"]) == (108, 432, 432) and so["khong_co_moc"] > 0
    assert (so["ck"], so["ck_co"]) == (162, 19)


# ---------- DB-CT-a ----------
from kmdg.duong_ban import luan_doan as luan_doan_db  # noqa: E402
from kmdg.l5_duong_ban_yeu_to import HANH_MON_8, SAO, canh_bao_cao_thap  # noqa: E402
from kmdg.xuat_json import lap_luan_doan_chuyen_ban_json  # noqa: E402

DIA_BAN = tuple(f"地盘sao:{s}" for s in SAO) + tuple(f"地盘mon:{m}" for m in HANH_MON_8)


def test_dbcta_17_dang_qua_json_co_canh_bao():
    """DB-CT-a (anh Dũng chốt 15/11/2026): dụng thần sao gốc / môn gốc địa bàn có cao_thap rỗng CÓ CHỦ Ý → JSON công khai phải
    kèm một lời cảnh báo cho từng ô rỗng, bắt đầu bằng đúng khóa 「yếu tố@cung」 và chỉ tới cung phải xem (TKCM tr.pdf 210, 213)."""
    assert len(DIA_BAN) == 17
    d = lap_luan_doan_chuyen_ban_json("2026-11-13T09:30:00+07:00", list(DIA_BAN) + ["sao:芮", "mon:景", "天盘sao:芮", "日干"], None)
    ld = d["luan_doan"]
    rong = [k for k, v in ld["cao_thap"].items() if not v]
    assert len(rong) == 17 and all(k.startswith("地盘") for k in rong)
    for k in rong:
        loi = [c for c in ld["canh_bao"] if c.startswith(k + ":")]
        cung = k.split("@")[1]
        assert len(loi) == 1 and f"doc_xem) cung {cung}" in loi[0] and f"cung:{cung}" in loi[0] and "TKCM tr.pdf 210, 213" in loi[0]
        assert ("八门克应" in loi[0]) == k.startswith("地盘mon:")
    # dụng thần thiên bàn không có lời này
    assert not [c for c in ld["canh_bao"] if c.startswith(("sao:", "mon:", "天盘", "日干"))]
    assert ld["cao_thap"]["sao:芮@4"] and "地盘sao:芮@2" in rong


def test_dbcta_khong_dinh_luot_sau():
    """Lời cảnh báo gắn vào kết quả của lượt gọi, không ghi vào ngữ cảnh: lượt sau trên cùng ngữ cảnh không dính lời cũ."""
    nc = ngu_canh("阴", 3, "乙巳")
    a = luan_doan_db(nc, ("地盘sao:芮",))
    b = luan_doan_db(nc, ("日干", "时干"))
    assert len([c for c in a.canh_bao if c.startswith("地盘sao:芮@2:")]) == 1
    assert not [c for c in b.canh_bao if "地盘" in c] and not [c for c in nc.canh_bao if "地盘sao" in c]


@pytest.mark.slow
def test_dbcta_bat_bien_1080():
    """1.080 bàn × 17 dạng: ô cao_thap rỗng của dụng thần địa bàn nào cũng có đúng một lời cảnh báo (18.360 ô)."""
    n = 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for g in LUC_THAP:
                nc = ngu_canh(don, cuc, g)
                ct = __import__("kmdg.l5_duong_ban_yeu_to", fromlist=["cao_thap"]).cao_thap(nc, DIA_BAN)
                cb = canh_bao_cao_thap(nc, DIA_BAN)
                assert len(ct) == 17 == len(cb) and not any(ct.values())
                assert sorted(c.split(":")[0] + ":" + c.split(":")[1] for c in cb) == sorted(ct)
                n += len(cb)
    assert n == 18360


# ---------- DB-CT-b ----------
from kmdg.l5_duong_ban_yeu_to import CHI_CUNG, QUAI_CUNG, cao_thap  # noqa: E402

DANG_CUNG = tuple(f"cung:{p}" for p in range(1, 10)) + tuple(f"quai:{q}" for q in QUAI_CUNG) + tuple(f"chi:{z}" for z in CHI_CUNG)


def test_dbctb_cung_co_trang_thai():
    """DB-CT-b: dụng thần dạng cung (cung:N, quai:X, chi:X) có cao_thap = trạng thái L3 của chính cung đó (内 / 外盘, 空, 马,
    vượng suy theo tháng, 当令). Trước 15/11/2026 luôn rỗng vì vị trí ghi "cung:N" còn L3 ghi "cung"."""
    assert len(DANG_CUNG) == 29
    nc = ngu_canh("阴", 3, "乙巳")
    ct = cao_thap(nc, DANG_CUNG)
    for k, v in ct.items():
        p = int(k.split("@")[1])
        assert v == tuple(t for t in nc.trang_thai[p] if t.doi_tuong == "cung") and len(v) >= 2, k
        assert {t.ten for t in v} & {"内盘", "外盘"} and {t.ten for t in v} & set("旺相休囚死"), k
    assert ct["cung:5@2"] == ct["cung:2@2"] == ct["quai:坤@2"]   # Trung 5 tính ở Khôn 2
    # dụng thần không phải cung: như trước
    assert all(t.doi_tuong == "sao:芮" for t in cao_thap(nc, ("sao:芮",))[f"sao:芮@{nc.vi_tri('sao:芮')[0].cung}"])


@pytest.mark.slow
def test_dbctb_bat_bien_1080():
    """1.080 bàn × 29 dạng cung: không ô nào rỗng (31.320 ô; trước sửa rỗng cả)."""
    n = 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for g in LUC_THAP:
                ct = cao_thap(ngu_canh(don, cuc, g), DANG_CUNG)
                assert len(ct) == 29 and all(ct.values())
                n += len(ct)
    assert n == 31320


# ---------- DB-CT-c ----------
from kmdg.l5_duong_ban_yeu_to import TEN_THAN_8  # noqa: E402


@pytest.mark.parametrize("x", sorted(set(TEN_THAN_8) | set(TEN_THAN_8.values())))
def test_dbctc_than_dia_ban_bao_loi(x):
    """DB-CT-c: Chuyển Bàn không có thần địa bàn → 地盘than:X báo ValueError lời Việt, chỉ cách viết đúng (than:X, 地盘值符).
    Trước 15/11/2026 nhận lặng lẽ và trả thần thiên bàn."""
    nc = ngu_canh("阴", 3, "乙巳")
    with pytest.raises(ValueError, match="không có thần"):
        nc.vi_tri(f"地盘than:{x}")
    assert nc.vi_tri(f"than:{x}") is not None and nc.vi_tri("地盘值符")   # dạng thiên bàn và 地盘值符 vẫn đọc được


def test_dbctc_qua_json():
    with pytest.raises(ValueError, match="地盘值符"):
        lap_luan_doan_chuyen_ban_json("2026-11-13T09:30:00+07:00", ["地盘than:符"], None)


# ---------- LICH-a: V5 (b) đã khóa ----------
from datetime import datetime, timedelta, timezone  # noqa: E402

from kmdg.bien_the import BIEN_THE, DA_KHOA, ThamSo  # noqa: E402
from kmdg.l0_lich import ngay_cua_tru, tu_tru  # noqa: E402
from kmdg.loi import ChuaHoTro  # noqa: E402

VN = timezone(timedelta(hours=7))
V5B = ThamSo(V5="b")


def test_licha_v5b_khoa_o_moi_loi():
    """LICH-a (anh Dũng chốt 15/11/2026, hủy quyết định 05/11 giữ 00:00): chỉ dùng ranh giới ngày 23:00. V5 (b) vẫn khai
    trong danh mục nhưng chọn thì báo ChuaHoTro ở mọi lối: tứ trụ, lập bàn hai cơ chế (từ thời điểm và từ cục), L3–L5, JSON."""
    from kmdg.chuyen_ban import lap_ban_tu_thoi_diem as lap_cb
    from kmdg.l2_phi_ban import lap_ban as lap_pb_cuc
    from kmdg.phi_ban import lap_ban_tu_thoi_diem as lap_pb
    from kmdg.xuat_json import lap_ban_json
    assert ("V5", "b") in DA_KHOA and "b" in BIEN_THE["V5"].gia_tri and BIEN_THE["V5"].mac_dinh == "a"
    t = datetime(2026, 11, 12, 21, 30, tzinfo=VN)   # không cần là giờ Tý: khóa cả giá trị
    loi = [lambda: tu_tru(t, V5B), lambda: ngay_cua_tru(datetime(2026, 11, 12, 12, 0), V5B),
           lambda: lap_pb(t, V5B), lambda: lap_cb(t, V5B),
           lambda: lap_pb_cuc("阴", 3, "丁卯", V5B), lambda: lap_ban("阴", 3, "丁卯", V5B),
           lambda: lap_ban_json(t.isoformat(), "phi_ban", {"V5": "b"}), lambda: lap_ban_json(t.isoformat(), "chuyen_ban", {"V5": "b"}),
           lambda: lap_luan_doan_chuyen_ban_json(t.isoformat(), None, None, {"V5": "b"}),
           lambda: NguCanhDB(lap_ban("阴", 3, "丁卯"), *TRU, tham_so=V5B)]
    for i, f in enumerate(loi):
        with pytest.raises(ChuaHoTro, match=r"V5 \(b\).*23:00"):
            f()
            pytest.fail(f"lối {i} không báo")


def test_licha_v5a_khop_ba_ban_sach_lap_23_gio():
    """Ba bàn sách lập trong 23–24 giờ đều tính ngày mới từ 23:00 (V5 a): KNCM-113 (tr.pdf 426–427) 己酉日甲子时; KNCM-071
    (tr.pdf 320–321) 戊辰日壬子时; KNCM tr.pdf 257 (21/9/2000 23:45) 癸未日壬子时. Giờ Bắc Kinh (+08:00)."""
    bk = timezone(timedelta(hours=8))
    for t, ngay, gio in ((datetime(2000, 6, 19, 23, 30, tzinfo=bk), "己酉", "甲子"),
                         (datetime(1997, 7, 24, 23, 30, tzinfo=bk), "戊辰", "壬子"),
                         (datetime(2000, 9, 21, 23, 45, tzinfo=bk), "癸未", "壬子")):
        tt = tu_tru(t)
        assert (tt.ngay, tt.gio) == (ngay, gio), t


def test_licha_chuoi_tru_gio_lien_vong_60():
    """Với ranh giới 23:00, chuỗi trụ giờ liền trên vòng 60 qua nửa đêm (điều kiện để mốc ứng kỳ tầng giờ đếm đúng):
    30 ngày × 12 giờ đôi, bắt đầu 11/11/2026 21:30."""
    t0 = datetime(2026, 11, 11, 21, 30, tzinfo=VN)
    ds = [tu_tru(t0 + timedelta(hours=2 * k)).gio for k in range(360)]
    i0 = LUC_THAP.index(ds[0])
    assert ds == [LUC_THAP[(i0 + k) % 60] for k in range(360)]

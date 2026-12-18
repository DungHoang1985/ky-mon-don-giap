# -*- coding: utf-8 -*-
"""Đợt 1 sửa lỗi theo audit kiến trúc 13/11/2026 (bao-cao/AUDIT_KIEN_TRUC_2026-11-13.md mục 4; anh Dũng chốt 13/11/2026).
Mỗi lỗi một nhóm test; mỗi lỗi có một chỗ làm hỏng trong cong_cu/thu_lam_hong.py bộ "dot1" (chạy với tệp này).

C1   Ngày dương lịch của mốc ứng kỳ tầng ngày (Dương Bàn) phải mang đúng trụ ngày, kể cả giờ Tý 23:00–24:00 (V5 a).
V1   Đầu ra không đổi theo hạt băm (PYTHONHASHSEED).
V13  V33 (b) chưa nối vào câu luận → ChuaHoTro (không lặng lẽ cho đầu ra như mặc định).
T1   NguCanh (bộ Kỳ Môn Chỉ Quy) tự chặn bàn không phải Phi Bàn (C6).
T2   l5_dung_than.luan_doan kiểm cả phạm vi cấu hình (kiem_cau_hinh, sau kiem_c6); Trí Nhuận / Mao Sơn ở lối lập bàn
     (phi_ban, chuyen_ban) → ChuaHoTro thay ValueError.
T3   Cờ 「冲则不为入墓」 đi theo cả trạng thái dẫn xuất 时干入墓 / 时干入库 (L3 Dương Bàn).
"""
import hashlib
import os
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from kmdg.bien_the import ThamSo
from kmdg.co_so import LUC_THAP, chuoi_on_dinh, xep_tap
from kmdg.duong_ban import luan_doan_tu_thoi_diem as luan_doan_db
from kmdg.l0_lich import can_chi_ngay, gio_lap_ban, ngay_cua_tru, tu_tru
from kmdg.xuat_json import lap_luan_doan_chuyen_ban_json

MN = Path(__file__).resolve().parents[1]
VN = timezone(timedelta(hours=7))
DT_RONG = ("日干", "时干", "年干", "月干", "mon:开", "mon:生", "天乙")


# ---------------------------------------------------------------- C1: ngày dương lịch của mốc ứng kỳ
def _bat_bien(tru_ngay: str, moc) -> int:
    """Với mọi mốc có ngày dương lịch: can chi của ngày đó = trụ ngày tiến so_buoc ngày (= can chi mốc khi mốc là
    can chi đủ). Trả số mốc đã kiểm."""
    n = 0
    for m in moc:
        d = m["ngay_duong_lich"] if isinstance(m, dict) else m.ngay_duong_lich
        if d is None:
            continue
        so_buoc = m["so_buoc"] if isinstance(m, dict) else m.so_buoc
        lan = m["lan_ke_tiep"] if isinstance(m, dict) else m.lan_ke_tiep
        cc = can_chi_ngay(date.fromisoformat(d))
        assert cc == LUC_THAP[(LUC_THAP.index(tru_ngay) + so_buoc) % 60], (d, cc, tru_ngay, so_buoc)
        if len(lan) == 2:
            assert cc == lan, (d, cc, lan)
        n += 1
    return n


# (giờ đồng hồ +07:00, tham số, kinh độ). Ngày thử: hai ngày khác nhau để không trùng may mắn.
CA_C1 = [
    *[(f"{ngay}T{gio}:00", {}, None) for ngay in ("2026-11-12", "2026-03-15")
      for gio in ("22:59", "23:00", "23:30", "23:59", "00:30", "12:00")],
    ("2026-11-12T22:58:00", {"V6": "b"}, 105.8),          # giờ trung bình nơi xem 23:01 → đã sang ngày hôm sau
    ("2026-11-12T23:30:00", {"V6": "b"}, 105.8),
    ("2026-11-12T22:50:00", {"V6": "c"}, 105.8),          # giờ chân thái dương tháng 11 sớm hơn khoảng 16 phút
]


@pytest.mark.parametrize("t,ts,kd", CA_C1, ids=[f"{t[5:16]}-{ts}-{kd}" for t, ts, kd in CA_C1])
def test_c1_ngay_duong_lich_mang_tru_ngay(t, ts, kd):
    tham_so = ThamSo(**ts)
    kq, ld = luan_doan_db(datetime.fromisoformat(t).replace(tzinfo=VN), DT_RONG, "甲辰", tham_so, kd)
    assert _bat_bien(kq.tu_tru.ngay, ld.ung_ky.moc) > 0
    # ngay_cua_tru là luật V5 dùng chung với tu_tru
    g = gio_lap_ban(datetime.fromisoformat(t).replace(tzinfo=VN), tham_so, kd)
    assert can_chi_ngay(ngay_cua_tru(g, tham_so)) == kq.tu_tru.ngay


def test_c1_duong_cong_khai_json():
    """Đường công khai lap_luan_doan_chuyen_ban_json lúc 23:30 (lỗi audit: 91 / 91 mốc lệch 1 ngày)."""
    j = lap_luan_doan_chuyen_ban_json("2026-11-12T23:30:00+07:00", list(DT_RONG), "甲辰")
    tru = j["ban"]["tu_tru"]["ngay"]
    assert tru == can_chi_ngay(date(2026, 11, 13))
    assert _bat_bien(tru, j["luan_doan"]["ung_ky"]["moc"]) >= 50


def test_c1_ngay_cua_tru_bien_23_gio():
    a = ThamSo()
    assert ngay_cua_tru(datetime(2026, 11, 12, 22, 59, 59), a) == date(2026, 11, 12)
    assert ngay_cua_tru(datetime(2026, 11, 12, 23, 0), a) == date(2026, 11, 13)
    assert ngay_cua_tru(datetime(2026, 11, 13, 0, 0), a) == date(2026, 11, 13)
    # V5 (b) đã khóa 15/11/2026 (LICH-a): xem tests/test_truoc_4a.py


def test_c1_kncm_113():
    """KNCM-113 (KNCM tr.pdf 426 [in 398]): lập 2000-06-19 23:30, 「按干支历应为20日子时，即…己酉日甲子时」; tác giả
    giải thích 「到亥日，时干填实」, sách ghi 「其后几天的亥日二人就合好了」 (tr.pdf 425). Mốc 亥 tầng ngày kế tiếp
    sau 己酉 là 辛亥 = 22/6/2000 (trước khi sửa máy ghi 21/6 = 庚戌)."""
    kq, ld = luan_doan_db(datetime(2000, 6, 19, 23, 30, tzinfo=timezone(timedelta(hours=8))), ("时干",))
    assert (kq.tu_tru.ngay, kq.tu_tru.gio) == ("己酉", "甲子")
    hoi = [m for m in ld.ung_ky.moc if m.tang == "ngày" and m.moc == "亥"]
    assert hoi and {m.ngay_duong_lich for m in hoi} == {"2000-06-22"}
    assert can_chi_ngay(date(2000, 6, 22)) == "辛亥"
    assert _bat_bien(kq.tu_tru.ngay, ld.ung_ky.moc) > 0


def test_c1_tu_tru_dung_ngay_cua_tru():
    t = datetime(2026, 11, 12, 23, 30, tzinfo=VN)
    assert tu_tru(t).ngay == can_chi_ngay(date(2026, 11, 13))


# ---------------------------------------------------------------- V1: tất định theo hạt băm
_MA_CHAY = r"""
import hashlib, json, sys
from datetime import datetime
from kmdg.l5_dung_than import MUC, luan_doan_tu_thoi_diem, phia_ta_theo_sach
from kmdg.xuat_json import lap_luan_doan_chuyen_ban_json, luan_doan_tu_thoi_diem_json
h = hashlib.md5()
dem = {"门余气": 0}
def them(j):
    s = json.dumps(j, ensure_ascii=False)  # không sort_keys: thứ tự khóa dict cũng phải tất định
    dem["门余气"] += s.count("门余气")
    h.update(s.encode("utf-8"))
for t in ("2026-11-12T23:30:00+07:00", "2000-01-01T12:00:00+07:00"):
    for m in MUC:
        them(luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(datetime.fromisoformat(t), m)))
    them(lap_luan_doan_chuyen_ban_json(t, ["日干", "时干", "年干", "月干", "mon:开", "天乙"], "甲辰"))
t = datetime.fromisoformat("2026-11-13T09:30:00+07:00")
for m in MUC:  # nhập hướng (QU-11) và phía ta: phủ điều kiện chỉ xét khi có hướng (门余气 của DT-VB…) và chủ–khách
    for huong in (1, 6):
        them(luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, m, vai_ta=(phia_ta_theo_sach(m) or "主") if MUC[m].chu_khach else None,
                                                                huong=huong)))
print(h.hexdigest(), dem["门余气"])
"""


def _md5_voi_hat(hat: str) -> str:
    # OPENBLAS_NUM_THREADS=1: numpy giữ trước khoảng 530 MB mỗi tiến trình trên Windows (audit T9); chạy nhiều bản
    # cùng lúc (thu_lam_hong --song-song 9) thì tiến trình con chết vì thiếu bộ nhớ (đo 13/11/2026).
    env = os.environ | {"PYTHONHASHSEED": hat, "PYTHONPATH": str(MN), "PYTHONIOENCODING": "utf-8",
                        "OPENBLAS_NUM_THREADS": "1"}
    r = subprocess.run([sys.executable, "-c", _MA_CHAY], cwd=MN, env=env, capture_output=True, text=True,
                       encoding="utf-8")
    assert r.returncode == 0, r.stderr[-2000:]
    return r.stdout.strip()


@pytest.mark.slow
def test_v1_dau_ra_khong_doi_theo_hat_bam():
    """Trước khi sửa: 3 hạt cho 3 md5 khác (audit V1; 57 / 519 ca của chup_json khác giữa hạt 0 và 1). Có lượt nhập
    hướng để phủ chỗ 门余气 (rà soát 13/11/2026, V1-c); băm JSON không sort_keys."""
    kq = {_md5_voi_hat(h) for h in ("0", "1", "2")}
    assert len(kq) == 1, kq
    assert int(next(iter(kq)).split()[1]) > 0  # có điều kiện 门余气 thật sự được xét


def test_v1_xep_on_dinh():
    assert xep_tap({"被生", "生"}) == ["生", "被生"]
    assert "".join(xep_tap(frozenset("丁乙丙"))) == "乙丙丁"
    assert xep_tap(("丁", "乙")) == ["丁", "乙"]  # tuple / list giữ thứ tự tác giả viết
    assert chuoi_on_dinh(("du_khi", "本宫", frozenset({"废", "囚", "休"}))) == "('du_khi', '本宫', frozenset({'休', '囚', '废'}))"
    # tập lồng tập, tập rỗng, dict (rà soát 13/11/2026, V1-a, V1-b)
    assert (chuoi_on_dinh({frozenset("甲乙"), frozenset("甲丙"), frozenset("乙丙")})
            == "{frozenset({'乙', '丙'}), frozenset({'甲', '丙'}), frozenset({'甲', '乙'})}")
    assert (chuoi_on_dinh(set()), chuoi_on_dinh(frozenset())) == ("set()", "frozenset()")
    assert chuoi_on_dinh({"甲": 1, "乙": 2}) == chuoi_on_dinh({"乙": 2, "甲": 1}) == "{'乙': 2, '甲': 1}"


# ---------------------------------------------------------------- V13: V33 (b) báo ChuaHoTro
from dataclasses import replace  # noqa: E402

from kmdg.l2_chuyen_ban import lap_ban as lap_ban_cb  # noqa: E402
from kmdg.l5_duong_ban_yeu_to import NguCanhDB  # noqa: E402
from kmdg.loi import ChuaCoNguon, ChuaHoTro, NgoaiPhamVi, ToHopCam  # noqa: E402
from kmdg.xuat_json import lap_ban_json  # noqa: E402


@pytest.mark.parametrize("duong", ["lap_ban_json", "luan_doan_json", "ngu_canh", "lap_ban_l2", "l3_truc_tiep",
                                   "l4_truc_tiep"])
def test_v13_v33_b_bao_chua_ho_tro(duong):
    ts = ThamSo(V33="b")
    with pytest.raises(ChuaHoTro, match="V33") as e:
        if duong == "lap_ban_json":
            lap_ban_json("2026-11-13T09:30:00+07:00", "chuyen_ban", {"V33": "b"})
        elif duong == "luan_doan_json":
            lap_luan_doan_chuyen_ban_json("2026-11-13T09:30:00+07:00", None, None, {"V33": "b"})
        elif duong == "ngu_canh":
            NguCanhDB(lap_ban_cb("阳", 1, "甲子"), "丙午", "己亥", "辛卯", tham_so=ts)
        elif duong == "l3_truc_tiep":
            from kmdg.l3_duong_ban import trang_thai
            trang_thai(lap_ban_cb("阳", 1, "甲子"), "辛卯", "己亥", ts)
        elif duong == "l4_truc_tiep":
            from kmdg.l4_duong_ban import cach_cuc
            cach_cuc(lap_ban_cb("阳", 1, "甲子"), nam="丙午", thang="己亥", ngay="辛卯", tham_so=ts)
        else:
            lap_ban_cb("阳", 1, "甲子", ts)
    assert "lượt 4" in str(e.value) and "TKCM tr.pdf 180" in str(e.value)
    # mặc định (a) vẫn chạy
    assert lap_ban_json("2026-11-13T09:30:00+07:00", "chuyen_ban", {"V33": "a"})["tham_so"]["V33"]["gia_tri"] == "a"


# ---------------------------------------------------------------- T1: NguCanh chặn bàn Chuyển Bàn
def test_t1_ngu_canh_chan_ban_chuyen_ban():
    from kmdg.l5_yeu_to import NguCanh
    with pytest.raises(ToHopCam) as e:
        NguCanh(lap_ban_cb("阳", 1, "甲子"))
    assert e.value.ma == "C6" and "BanChuyenBan" in str(e.value)
    from kmdg.l2_phi_ban import lap_ban as lap_ban_pb
    NguCanh(lap_ban_pb("阳", 1, "甲子"))  # bàn Phi Bàn vẫn qua


# ---------------------------------------------------------------- T2: luan_doan kiểm cấu hình
from kmdg.phi_ban import lap_ban_tu_thoi_diem as lap_pb  # noqa: E402
from kmdg.to_hop import PHI_BAN_U1B, PhepDinhCuc, TangThoiGian  # noqa: E402

T2_CA = [
    ("nhat_gia", replace(PHI_BAN_U1B, tang=TangThoiGian.NHAT, phep_dinh_cuc=(PhepDinhCuc.KHOI_CUC_THEO_PHAI,)),
     ChuaCoNguon, "Nhật gia Phi Bàn"),
    ("nien_gia", replace(PHI_BAN_U1B, tang=TangThoiGian.NIEN, phep_dinh_cuc=(PhepDinhCuc.KHOI_CUC_THEO_PHAI,)),
     NgoaiPhamVi, "Niên gia"),
    ("nguyet_gia", replace(PHI_BAN_U1B, tang=TangThoiGian.NGUYET, phep_dinh_cuc=(PhepDinhCuc.KHOI_CUC_THEO_PHAI,)),
     NgoaiPhamVi, "Nguyệt gia"),
]


@pytest.mark.parametrize("ten,ch,loai,chu", T2_CA, ids=[c[0] for c in T2_CA])
def test_t2_luan_doan_ban_co_san_kiem_cau_hinh(ten, ch, loai, chu):
    """Trước khi sửa: luan_doan(bàn có sẵn, cau_hinh=…) chỉ kiểm C6 nên 3 cấu hình ngoài phạm vi này vẫn ra kết quả.
    Trí Nhuận / Mao Sơn KHÔNG chặn ở đây (bàn đã lập sẵn; test_c6_cau_hinh_hop_le_di_qua giữ chúng đi qua) — chặn ở lối
    lập bàn (test_t2_tri_nhuan_bao_chua_ho_tro)."""
    from kmdg.l5_dung_than import luan_doan
    kq = lap_pb(datetime(2026, 11, 13, 9, 30, tzinfo=VN))
    tt = kq.tu_tru
    with pytest.raises(loai, match=chu):
        luan_doan(kq.ban, "DT-SB", tt.nam, tt.thang, tt.ngay, cau_hinh=ch)


def test_t2_cau_hinh_cam_c6_van_bao_c6_truoc_pham_vi():
    """Cấu hình vừa cấm C6 vừa ngoài phạm vi (Âm Bàn trên bàn Phi Bàn) phải báo C6 như hợp đồng B7: kiem_cau_hinh đặt
    sau kiem_c6 (lần đầu đặt trước thì báo NgoaiPhamVi, 4.256 test C6 hỏng — 13/11/2026)."""
    from kmdg.l5_dung_than import luan_doan
    from kmdg.to_hop import HeLuanGiai
    kq = lap_pb(datetime(2026, 11, 13, 9, 30, tzinfo=VN))
    tt = kq.tu_tru
    ch = replace(PHI_BAN_U1B, he_luan_giai=HeLuanGiai.AM_BAN, phep_dinh_cuc=(PhepDinhCuc.AM_BAN,))
    with pytest.raises(ToHopCam) as e:
        luan_doan(kq.ban, "DT-SB", tt.nam, tt.thang, tt.ngay, cau_hinh=ch)
    assert e.value.ma == "C6"


@pytest.mark.parametrize("co_che", ["phi_ban", "chuyen_ban"])
def test_t2_tri_nhuan_bao_chua_ho_tro(co_che):
    from kmdg.chuyen_ban import lap_ban_tu_thoi_diem as lap_cb
    from kmdg.to_hop import CHUYEN_BAN_U1
    t = datetime(2026, 11, 13, 9, 30, tzinfo=VN)
    goc = PHI_BAN_U1B if co_che == "phi_ban" else CHUYEN_BAN_U1
    with pytest.raises(ChuaHoTro, match="chỉ dùng Tháo Bổ"):
        (lap_pb if co_che == "phi_ban" else lap_cb)(t, cau_hinh=replace(goc, phep_dinh_cuc=(PhepDinhCuc.TRI_NHUAN,)))


# ---------------------------------------------------------------- T3: cờ 冲 ở 时干入墓 / 入库
from kmdg.co_so import CAN  # noqa: E402
from kmdg.l3_duong_ban import trang_thai as trang_thai_db  # noqa: E402

CO_XUNG = "冲则不为入墓"


def test_t3_tkcm_071():
    """TKCM-071 (TKCM tr.pdf 321 [in 301]): 阳4局 giờ 辛亥, 时干辛 ở 巽4 trên 戊 (甲午 午 xung 甲子 子)."""
    l3 = trang_thai_db(lap_ban_cb("阳", 4, "辛亥"), "壬午", "丙辰")
    tg = [t for t in l3.cung[4] if t.ten.startswith("时干入") and t.doi_tuong == "can:辛"]
    assert tg and all(CO_XUNG in t.ghi_chu for t in tg)


def test_t3_moi_ban_co_xung_thi_trang_thai_dan_xuat_cung_co():
    """Quét 1.080 bàn Chuyển Bàn: trạng thái 时干入墓 / 入库 mang cờ 冲 đúng khi trạng thái gốc 入墓 / 入库 của cùng can
    mang cờ (audit: 19 ô rơi cờ)."""
    n = 0
    for don in "阳阴":
        for cuc in range(1, 10):
            for gio in LUC_THAP:
                l3 = trang_thai_db(lap_ban_cb(don, cuc, gio), None, "丙辰")
                for p, ds in l3.cung.items():
                    for t in ds:
                        if not t.ten.startswith("时干入"):
                            continue
                        goc = [g for g in ds if g.ten == t.ten[2:] and g.doi_tuong == t.doi_tuong]
                        assert goc, (don, cuc, gio, p, t)
                        co = any(CO_XUNG in g.ghi_chu for g in goc)
                        assert (CO_XUNG in t.ghi_chu) == co, (don, cuc, gio, p, t)
                        n += co
    assert n >= 19

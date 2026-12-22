# -*- coding: utf-8 -*-
"""Test liên thông cho lối vào JSON mà web Nhật trạch gọi (kế hoạch ghép web G0.1–G0.7, 07/12/2026; ke-hoach/KE_HOACH_GHEP_WEB.md).

Web đổi lỗi theo kiểu: LoiKmdg / ValueError → 400 kèm lời báo; lỗi khác → 500. Nên mọi đầu vào sai, kể cả sai kiểu, phải ra
LoiKmdg hoặc ValueError. Mỗi phép kiểm có một ca cố ý sai phải trượt (CLAUDE.md chung, 27/11/2026).
"""
import json
import math
import threading
from datetime import datetime, timedelta, timezone

import pytest

from kmdg import l0_lich
from kmdg import xuat_json as X
from kmdg.bang_giao_tiet import GIAO_TIET
from kmdg.bien_the import BIEN_THE, CHUYEN_BAN, DA_KHOA, HE_MINH_PHAP, PHI_BAN, bien_the_cua
from kmdg.l5_dung_than import MUC, luan_doan_tu_thoi_diem
from kmdg.l5_yeu_to import NguoiHoi
from kmdg.loi import ChuaHoTro, LoiKmdg, NgoaiPhamVi

T = "2026-11-10T09:30:00+07:00"
VN = timezone(timedelta(hours=7))
MUC_DB = X.muc_chuyen_ban_json()[0]["ma"]
MUC_MP = X.muc_minh_phap_json()[0]["ma"]

# lối vào công khai: tên → (hàm, đối số tối thiểu, các đối số người dùng nhập được)
LOI_VAO = {
    "lap_ban_json": (X.lap_ban_json, {"thoi_diem": T}, ["thoi_diem", "co_che", "tham_so", "kinh_do"]),
    "lap_ban_json_cb": (X.lap_ban_json, {"thoi_diem": T, "co_che": CHUYEN_BAN}, ["thoi_diem", "tham_so", "kinh_do"]),
    "lap_luan_doan_json": (X.lap_luan_doan_json, {"thoi_diem": T, "muc": "DT-BJ"},
                           ["thoi_diem", "muc", "tham_so", "kinh_do", "vai_ta", "ky_hieu_ta", "huong", "nien_menh", "su_viec"]),
    "lap_luan_doan_chuyen_ban_json": (X.lap_luan_doan_chuyen_ban_json, {"thoi_diem": T},
                                      ["thoi_diem", "dung_than", "nam_menh", "tham_so", "kinh_do"]),
    "lap_luan_doan_muc_chuyen_ban_json": (X.lap_luan_doan_muc_chuyen_ban_json, {"thoi_diem": T, "muc": MUC_DB},
                                          ["thoi_diem", "muc", "nam_menh", "vai_chon", "tham_so", "kinh_do"]),
    "lap_ban_minh_phap_json": (X.lap_ban_minh_phap_json, {"thoi_diem": T},
                               ["thoi_diem", "tham_so", "kinh_do", "nien_menh", "cung_dung", "ten_dung"]),
    "lap_luan_doan_muc_minh_phap_json": (X.lap_luan_doan_muc_minh_phap_json, {"thoi_diem": T, "muc": MUC_MP},
                                         ["thoi_diem", "muc", "tham_so", "kinh_do", "nien_menh", "cung_phuong"]),
}
# lối vào → (cơ chế, hệ) để biết bộ biến thể áp dụng
HE_CUA = {"lap_ban_json": (PHI_BAN, None), "lap_luan_doan_json": (PHI_BAN, None), "lap_ban_json_cb": (CHUYEN_BAN, None),
          "lap_luan_doan_chuyen_ban_json": (CHUYEN_BAN, None), "lap_luan_doan_muc_chuyen_ban_json": (CHUYEN_BAN, None),
          "lap_ban_minh_phap_json": (PHI_BAN, HE_MINH_PHAP), "lap_luan_doan_muc_minh_phap_json": (PHI_BAN, HE_MINH_PHAP)}
# giá trị lạ đủ kiểu (mô phỏng thân yêu cầu JSON bất kỳ người dùng gửi)
XAU = [None, True, False, 0, -1, 10, 1.5, math.nan, math.inf, "", "x", "甲子", "DT-BJ", "9" * 500, [], ["x"], [1], [None],
       {}, {"x": 1}, {"考生": "时干"}, {"考生": [1]}, {"V5": None}, {"V99": "a"}]


def goi(ten, **them):
    f, goc, _ = LOI_VAO[ten]
    return f(**{**goc, **them})


def ban_cua(j):
    return j if "tu_tru" in j else j["ban"]  # bàn đơn có khóa "ban" (lưới cung) riêng, nên dò theo "tu_tru"


# ---------------------------------------------------------------- G0.1 sai kiểu chỉ ra LoiKmdg / ValueError

@pytest.mark.slow
@pytest.mark.parametrize("ten", list(LOI_VAO))
def test_dau_vao_la_chi_ra_loi_kmdg_hoac_value_error(ten):
    f, goc, cac = LOI_VAO[ten]
    hong = []
    for k in cac:
        for v in XAU:
            try:
                j = f(**{**goc, k: v})
                json.dumps(j, ensure_ascii=False, allow_nan=False)  # chạy được thì phải ra JSON hợp lệ
            except (LoiKmdg, ValueError):
                pass
            except Exception as e:  # noqa: BLE001 — đây chính là thứ cần bắt
                hong.append(f"{k}={v!r:.30} → {type(e).__name__}: {e}")
    assert not hong, "\n".join(hong)


def test_ca_co_y_sai_phep_kiem_kieu_bat_duoc():
    """Ca cố ý sai: bỏ chặn kiểu của vai_chon thì phép dò ở trên phải thấy AttributeError (lọt thành 500)."""
    goc = X._kieu
    try:
        X._kieu = lambda *a, **k: None
        with pytest.raises((AttributeError, TypeError)):
            goi("lap_luan_doan_muc_chuyen_ban_json", vai_chon="x")
    finally:
        X._kieu = goc
    with pytest.raises(ValueError, match="vai_chon"):
        goi("lap_luan_doan_muc_chuyen_ban_json", vai_chon="x")


@pytest.mark.parametrize("ten", list(LOI_VAO))
def test_thoi_diem_sai(ten):
    for v in ("2026-11-10T09:30:00", "hôm nay", 20261110, None, "2026-13-01T00:00:00+07:00"):
        with pytest.raises(ValueError, match="thoi_diem"):
            goi(ten, thoi_diem=v)


def test_muc_la():
    with pytest.raises(ValueError, match="muc"):
        goi("lap_luan_doan_json", muc="DT-XX")
    for ten in ("lap_luan_doan_muc_chuyen_ban_json", "lap_luan_doan_muc_minh_phap_json"):
        with pytest.raises((ValueError, LoiKmdg)):
            goi(ten, muc="ZZ-00")


# ---------------------------------------------------------------- G0.2 tham_so đúng bộ biến thể của từng hệ

@pytest.mark.parametrize("ten", ["lap_ban_json", "lap_ban_json_cb", "lap_ban_minh_phap_json"])
def test_tham_so_dung_bo_bien_the_cua_he(ten):
    co_che, he = HE_CUA[ten]
    assert list(ban_cua(goi(ten))["tham_so"]) == list(bien_the_cua(co_che, he))


def test_ca_co_y_sai_minh_phap_thieu_bien_the_rieng():
    """Ca cố ý sai: lấy bộ biến thể Phi Bàn CQ cho Minh Pháp (lỗi cũ trước 07/12/2026) thì thiếu V44–V48 → phép so trượt."""
    sai = list(bien_the_cua(PHI_BAN))
    assert list(ban_cua(goi("lap_ban_minh_phap_json"))["tham_so"]) != sai
    assert {"V44", "V48"} <= set(bien_the_cua(PHI_BAN, HE_MINH_PHAP)) - set(sai)


@pytest.mark.parametrize("ten", list(LOI_VAO))
def test_bien_the_cua_he_khac_bi_chan(ten):
    """C1–C7 qua JSON: lối vào cố định cơ chế / hệ / phép định cục; cách duy nhất "ghép chéo" là chọn biến thể của hệ khác
    khác mặc định → phải bị chặn (ChuaHoTro), không lặng lẽ bỏ qua."""
    co_che, he = HE_CUA[ten]
    cua_minh = set(bien_the_cua(co_che, he))
    da_thu = 0
    for v, b in BIEN_THE.items():
        if v in cua_minh:
            continue
        for k in b.gia_tri:
            if k != b.mac_dinh:
                with pytest.raises(ChuaHoTro):
                    goi(ten, tham_so={v: k})
                da_thu += 1
                break
    assert da_thu >= 5


def test_khong_chon_duoc_co_che_khac():
    with pytest.raises(ValueError, match="co_che"):
        X.lap_ban_json(T, "minh_phap")
    with pytest.raises(ValueError, match="co_che"):
        X.lap_ban_json(T, "am_ban")


# ---------------------------------------------------------------- G0.4 kinh_do

@pytest.mark.parametrize("ten", list(LOI_VAO))
def test_kinh_do_sai_bi_chan(ten):
    for v in (True, False, "105", 500, -181, math.nan, math.inf, [105]):
        with pytest.raises(ValueError, match="kinh_do"):
            goi(ten, kinh_do=v, tham_so={"V6": "b"})


def test_kinh_do_dung_chay_duoc():
    j = X.lap_ban_json(T, tham_so={"V6": "b"}, kinh_do=105.8)
    j2 = X.lap_ban_json(T, tham_so={"V6": "b"}, kinh_do=105)
    assert j["tham_so"]["V6"]["gia_tri"] == "b" and j2["tu_tru"]["gio"]


def test_ca_co_y_sai_kinh_do_bool():
    """Ca cố ý sai: phép kiểm kiểu lỏng (isinstance số) để lọt True — chứng minh vì sao phải so type()."""
    assert isinstance(True, (int, float))
    assert type(True) not in (int, float)


# ---------------------------------------------------------------- G0.6 sat_giao_tiet

def _moc_giao_tiet():
    giay, _ = GIAO_TIET[2026][5]
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=giay)


def _iso(t):
    return t.astimezone(VN).isoformat()


@pytest.mark.parametrize("lech, co", [(30, True), (119, True), (-30, True), (-119, True), (121, False), (-121, False),
                                      (3600, False)])
def test_sat_giao_tiet(lech, co):
    moc = _moc_giao_tiet()
    for ten in ("lap_ban_json", "lap_ban_json_cb", "lap_ban_minh_phap_json"):
        j = ban_cua(goi(ten, thoi_diem=_iso(moc + timedelta(seconds=lech))))
        s = j["tu_tru"]["sat_giao_tiet"]
        assert (s is not None) == co, (ten, lech)
        assert j["cuc"]["sat_giao_tiet"] == s
        if co:
            assert s["cach_giay"] == abs(lech) and s["nguon"]["ma_quy_tac"] == "L0-LP-17" and s["loi"]
            assert s["moc_utc"] == moc.isoformat()


def test_ca_co_y_sai_nguong_giao_tiet():
    """Ca cố ý sai: hạ ngưỡng xuống 60 s thì mốc 119 s không còn cảnh báo → phép kiểm ở trên (119 → có) sẽ trượt."""
    moc = _moc_giao_tiet()
    assert l0_lich.sat_giao_tiet(moc + timedelta(seconds=119), nguong_giay=60) is None
    assert l0_lich.sat_giao_tiet(moc + timedelta(seconds=119)) is not None


# ---------------------------------------------------------------- G0.3 lối vào luận Phi Bàn

@pytest.mark.slow
def test_lap_luan_doan_json_bang_loi_cu_moi_muc():
    t = datetime.fromisoformat(T)
    for ma in MUC:
        moi = X.lap_luan_doan_json(T, ma)
        cu = X.luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, ma))
        assert moi == cu, ma
    assert len(MUC) == 133


def test_lap_luan_doan_json_tuy_chon_bang_loi_cu():
    t = datetime.fromisoformat(T)
    moi = X.lap_luan_doan_json(T, "DT-BJ", su_viec=["久病"], nien_menh="甲子", vai_ta="主", huong=3, ky_hieu_ta="值使")
    cu = X.luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, "DT-BJ", NguoiHoi(nam_sinh="甲子"), ("久病",), "主",
                                                                huong=3, ky_hieu_ta="值使"))
    assert moi == cu
    assert moi != X.lap_luan_doan_json(T, "DT-BJ")  # ca cố ý sai: bỏ tùy chọn thì phải khác


def test_su_viec_trong_danh_muc_va_bi_kiem():
    m = {x["ma"]: x for x in X.muc_json()}
    assert m["DT-BJ"]["su_viec"] == ["久病", "新病"] and m["DT-TJ"]["su_viec"] == []
    assert sum(1 for x in m.values() if x["su_viec"]) == 13
    with pytest.raises(ValueError, match="su_viec"):
        X.lap_luan_doan_json(T, "DT-BJ", su_viec=["新病", "儿女病"])  # 儿女病 thuộc DT-BE, không thuộc DT-BJ
    with pytest.raises(ValueError, match="su_viec"):
        X.lap_luan_doan_json(T, "DT-BJ", su_viec="久病")


# ---------------------------------------------------------------- G0.7 kha_dung

def _gia_tri(bt, ma, k):
    return next(b for b in bt if b["ma"] == ma)["gia_tri"][k]


def test_kha_dung(monkeypatch):
    bt = X.bien_the_json()
    for (ma, k) in DA_KHOA:
        assert _gia_tri(bt, ma, k)["kha_dung"] is False
    assert _gia_tri(bt, "V5", "a")["kha_dung"] is True
    monkeypatch.setattr(X, "co_thien_van", lambda: False)
    assert _gia_tri(X.bien_the_json(), "V6", "c")["kha_dung"] is False
    monkeypatch.setattr(X, "co_thien_van", lambda: True)
    assert _gia_tri(X.bien_the_json(), "V6", "c")["kha_dung"] is True


def test_ca_co_y_sai_kha_dung_khop_voi_may():
    """Mọi giá trị ghi kha_dung=False phải thật sự bị chặn khi chọn (không thì cờ nói sai); ca cố ý sai: một giá trị
    kha_dung=True chạy được (V5 a)."""
    for b in X.bien_the_json():
        for k, g in b["gia_tri"].items():
            if g["kha_dung"]:
                continue
            ten = "lap_ban_json_cb" if b["co_che"] == ["chuyen_ban"] else "lap_ban_json"
            if b["ma"] in ("V21",):
                ten = "lap_ban_minh_phap_json"
            with pytest.raises(LoiKmdg):
                goi(ten, tham_so={b["ma"]: k}, kinh_do=105.8)
    goi("lap_ban_json", tham_so={"V5": "a"})


# ---------------------------------------------------------------- G0.1 nhiều luồng ra y hệt chạy tuần tự

@pytest.mark.slow
def test_nhieu_luong_bang_tuan_tu():
    viec = [("lap_ban_json", {"thoi_diem": t}) for t in ("1950-03-05T10:00:00+07:00", "2051-12-22T03:00:00+07:00")] + \
           [("lap_ban_json_cb", {"thoi_diem": "1999-02-04T08:00:00+07:00"}),
            ("lap_ban_minh_phap_json", {"thoi_diem": "1930-07-07T07:07:00+07:00"}),
            ("lap_luan_doan_json", {"muc": "DT-TJ"}), ("lap_luan_doan_chuyen_ban_json", {}),
            ("lap_luan_doan_muc_minh_phap_json", {}), ("lap_luan_doan_muc_chuyen_ban_json", {})]

    def chay(ten, them):
        return json.dumps(goi(ten, **them), ensure_ascii=False, sort_keys=True)

    l0_lich._giao_tiet_trong_nam.cache_clear()  # các luồng cùng nạp bảng lần đầu
    ket = {}
    loi = []

    def luong(i):
        try:
            for j, (ten, them) in enumerate(viec):
                ket[(i, j)] = chay(ten, them)
        except Exception as e:  # noqa: BLE001
            loi.append(repr(e))
    ds = [threading.Thread(target=luong, args=(i,)) for i in range(8)]
    for x in ds:
        x.start()
    for x in ds:
        x.join()
    assert not loi
    tuan_tu = [chay(ten, them) for ten, them in viec]
    for i in range(8):
        for j in range(len(viec)):
            assert ket[(i, j)] == tuan_tu[j], (i, viec[j][0])


MA_LUONG_LANH = r'''
import json, sys, threading
sys.path.insert(0, sys.argv[1])
from kmdg import xuat_json as X
VIEC = [lambda: X.lap_ban_json("1950-03-05T10:00:00+07:00"), lambda: X.lap_ban_json("2051-12-22T03:00:00+07:00", "chuyen_ban"),
        lambda: X.lap_ban_minh_phap_json("1930-07-07T07:07:00+07:00"), lambda: X.lap_luan_doan_json("2026-11-10T09:30:00+07:00", "DT-TJ")]
cho = threading.Barrier(8)
ket, loi = {}, []
def luong(i):
    try:
        cho.wait()  # 8 luồng cùng bắt đầu khi mọi bảng, bộ nhớ đệm còn trống
        for j, f in enumerate(VIEC):
            ket[(i, j)] = json.dumps(f(), ensure_ascii=False, sort_keys=True)
    except Exception as e:
        loi.append(repr(e))
ds = [threading.Thread(target=luong, args=(i,)) for i in range(8)]
[x.start() for x in ds]; [x.join() for x in ds]
assert not loi, loi
tuan_tu = [json.dumps(f(), ensure_ascii=False, sort_keys=True) for f in VIEC]
assert all(ket[(i, j)] == tuan_tu[j] for i in range(8) for j in range(len(VIEC)))
print("DONG_NHAT", len(ket))
'''


@pytest.mark.slow
def test_nhieu_luong_luc_lanh_bang_tuan_tu(tmp_path):
    """Như trên nhưng trong tiến trình mới (bộ nhớ đệm lạnh): đúng cảnh web vừa khởi động nhận nhiều yêu cầu cùng lúc."""
    import subprocess
    import sys
    from pathlib import Path
    f = tmp_path / "luong.py"
    f.write_bytes(MA_LUONG_LANH.encode("utf-8"))
    r = subprocess.run([sys.executable, str(f), str(Path(X.__file__).resolve().parents[1])], capture_output=True, timeout=300,
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    assert r.returncode == 0 and b"DONG_NHAT 32" in r.stdout, r.stderr.decode("utf-8", "replace")[-2000:]


# ---------------------------------------------------------------- G0.1 mọi mục của mọi hệ chạy qua JSON

@pytest.mark.slow
def test_moi_muc_moi_he_qua_json():
    for m in X.muc_chuyen_ban_json():
        json.dumps(X.lap_luan_doan_muc_chuyen_ban_json(T, m["ma"]), ensure_ascii=False, allow_nan=False)
    for m in X.muc_minh_phap_json():
        them = {"cung_phuong": 3} if m["can_phuong"] else {}
        json.dumps(X.lap_luan_doan_muc_minh_phap_json(T, m["ma"], **them), ensure_ascii=False, allow_nan=False)


# ---------------------------------------------------------------- phản biện 07/12/2026: chỗ hở tìm thêm

@pytest.mark.parametrize("dt", [["sao:"], ["can:"], ["chi:"], ["dia_can:"], ["地盘sao:"], ["sao:蓬芮"], ["地盘sao:蓬芮"],
                                ["chi:子丑"], ["can:甲乙"], ["日干", "sao:蓬芮"]])
def test_dung_than_sai_dang_ra_value_error(dt):
    """CAN, SAO, CHI là chuỗi nên "x in SAO" nhận chuỗi con → trước khi vá: KeyError, StopIteration (500) hoặc lặng lẽ rỗng."""
    with pytest.raises(ValueError, match="đúng một chữ"):
        X.lap_luan_doan_chuyen_ban_json(T, dt)


def test_dung_than_dung_dang_van_chay():
    """Ca đối chứng: yếu tố một chữ vẫn chạy (phép chặn không chặn nhầm)."""
    j = X.lap_luan_doan_chuyen_ban_json(T, ["sao:蓬", "chi:子", "can:戊", "地盘sao:芮", "dia_can:乙"])
    assert j["luan_doan"]


@pytest.mark.parametrize("ten", ["lap_ban_json", "lap_ban_json_cb", "lap_ban_minh_phap_json"])
@pytest.mark.parametrize("td", ["0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-14:00", "1800-01-01T00:00:00+07:00"])
def test_thoi_diem_bien_python_ra_ngoai_pham_vi(ten, td):
    """Trước khi vá: OverflowError khi đổi sang UTC (500)."""
    with pytest.raises(NgoaiPhamVi):
        goi(ten, thoi_diem=td)


def test_danh_muc_khong_phu_thuoc_may():
    """Mẫu md5 phía web phải ra như ở máy dev dù web không có Skyfield: truyền thien_van cố định."""
    goc = X.co_thien_van
    try:
        X.co_thien_van = lambda: True
        co = json.dumps(X.danh_muc_json(thien_van=False), ensure_ascii=False, sort_keys=True)
        tu_do_co = json.dumps(X.danh_muc_json(), ensure_ascii=False, sort_keys=True)
        X.co_thien_van = lambda: False
        khong = json.dumps(X.danh_muc_json(thien_van=False), ensure_ascii=False, sort_keys=True)
        tu_do_khong = json.dumps(X.danh_muc_json(), ensure_ascii=False, sort_keys=True)
    finally:
        X.co_thien_van = goc
    assert co == khong
    assert tu_do_co != tu_do_khong  # ca cố ý sai: để máy tự dò thì hai máy ra khác nhau
    with pytest.raises(ValueError, match="thien_van"):
        X.danh_muc_json(thien_van="no")


def test_co_thien_van_doi_ca_thu_vien_phu(monkeypatch):
    import importlib.util
    that = importlib.util.find_spec
    monkeypatch.setattr(importlib.util, "find_spec", lambda m, *a: None if m == "jplephem" else that(m, *a))
    assert l0_lich.co_thien_van() is False

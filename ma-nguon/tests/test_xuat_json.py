# -*- coding: utf-8 -*-
"""kmdg/xuat_json.py (P2, GHEP_WEB_TRACH_NHAT.md mục 3 điều 2, 3, 5, 8, 9): ra JSON thuần rồi đọc lại được; mỗi kết
luận mang nguồn có trong bảng quy tắc; bản chụp nguồn khớp quy-tac/*.csv."""
import csv
import json
import re
from datetime import datetime, timedelta, timezone

import pytest

from cong_cu import lap_nguon_quy_tac, lap_ten_viet_muc
from kmdg import xuat_json as X
from kmdg.bien_the import BIEN_THE, ThamSo
from kmdg.danh_muc import NHOM_VIEC, TEN_VIET
from kmdg.l5_dung_than import MUC, luan_doan_tu_thoi_diem, phia_ta_theo_sach
from kmdg.l5_yeu_to import NguoiHoi
from kmdg.nguon_quy_tac import NGUON_QUY_TAC
from kmdg.phi_ban import lap_ban_tu_thoi_diem
from l5_chung import CO_VIEC

VN = timezone(timedelta(hours=7))
SO_MUC = 133  # 123 mục L5a, L5b + 5 mục L5c quyển 32 (lượt 1a 09/11/2026) + 3 mục quyển 33 (lượt 2) + 2 mục quyển 35 (lượt 4)
THOI_DIEM = [  # dương độn, âm độn, sát 23:00 (V5), sát giao tiết Lập Xuân, giờ Bắc Kinh
    datetime(2026, 11, 9, 10, 30, tzinfo=VN),
    datetime(2026, 5, 20, 14, 5, tzinfo=VN),
    datetime(2026, 6, 21, 23, 15, tzinfo=VN),
    datetime(2026, 2, 4, 3, 50, tzinfo=timezone(timedelta(hours=8))),
]
THAM_SO = [ThamSo(), ThamSo(V6="b", V17="b", V26="c", V27="b", V29="c", V31="b")]
KHOA_NGUON = {"ma_quy_tac", "sach", "tr_pdf", "tr_in", "vi_tri", "trang_thai", "dan"}


def kiem_thuan(x, duong="$"):
    """Chỉ chuỗi, số, bool, null, list, dict khóa chuỗi (hợp đồng điều 2)."""
    if x is None or isinstance(x, (bool, int, float, str)):
        return
    if isinstance(x, list):
        for i, v in enumerate(x):
            kiem_thuan(v, f"{duong}[{i}]")
        return
    assert isinstance(x, dict), f"{duong}: kiểu {type(x).__name__}"
    for k, v in x.items():
        assert isinstance(k, str), f"{duong}: khóa {k!r} không phải chuỗi"
        kiem_thuan(v, f"{duong}.{k}")


def doc_lai(j):
    """Ra JSON rồi đọc lại: phải y hệt."""
    kiem_thuan(j)
    s = json.dumps(j, ensure_ascii=False)
    assert json.loads(s) == j
    return s


def cac_nguon(x):
    """Mọi khối nguồn (dict có 'ma_quy_tac') trong cây JSON."""
    if isinstance(x, dict):
        if "ma_quy_tac" in x:
            yield x
        for v in x.values():
            yield from cac_nguon(v)
    elif isinstance(x, list):
        for v in x:
            yield from cac_nguon(v)


def khoa(d):
    """Khóa gốc của một khối JSON (bỏ khóa Việt hóa `_viet`, `_khoa_viet` thêm 07/12/2026)."""
    return {k for k in d if not k.endswith("_viet")}


def kiem_nguon(j):
    ns = list(cac_nguon(j))
    from kmdg.loi_luan import MAU
    for n in ns:
        assert khoa(n) == KHOA_NGUON, n
        if n["ma_quy_tac"] in MAU:  # mẫu suy luận của lời luận (LL-2): không phải câu sách, nguồn là kế hoạch đã kiểm toán
            assert n["sach"] is None and n["trang_thai"].startswith("Mẫu suy luận của dự án"), n
            continue
        assert n["ma_quy_tac"] in NGUON_QUY_TAC, f"mã không có trong bảng quy tắc: {n}"
        assert n["sach"] and n["trang_thai"] and not n["trang_thai"].startswith("Cần soát: "), n
    return ns


@pytest.fixture(scope="module", params=[(t, ts) for t in THOI_DIEM for ts in THAM_SO],
                ids=lambda p: f"{p[0]:%Y%m%d%H%M}-{'md' if p[1] == ThamSo() else 'khac'}")
def ket_qua(request):
    t, ts = request.param
    return lap_ban_tu_thoi_diem(t, ts, kinh_do=105.85 if ts.V6 != "a" else None)


# ---------------------------------------------------------------- bản chụp nguồn

def test_ban_chup_khop_csv():
    """kmdg/nguon_quy_tac.py phải đúng bằng bản sinh lại từ quy-tac/*.csv (sửa bảng mà quên sinh lại → hỏng)."""
    moi = lap_nguon_quy_tac.noi_dung(lap_nguon_quy_tac.doc_bang())
    assert lap_nguon_quy_tac.DICH.read_bytes().decode("utf-8") == moi, \
        "chạy: python cong_cu/lap_nguon_quy_tac.py"


def test_kmdg_khong_doc_tep_csv():
    """Hợp đồng điều 5: xuat_json và bản chụp không mở tệp lúc chạy."""
    for ten in ("xuat_json.py", "nguon_quy_tac.py", "danh_muc.py"):
        s = (lap_nguon_quy_tac.GOC / "ma-nguon" / "kmdg" / ten).read_text(encoding="utf-8")
        assert not re.search(r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]", s, re.M), ten


def test_quy_tac_tang_khop_ma():
    """Nguồn của tứ trụ, cục, bàn = đúng các mã L0/L1/L2 ghi trong tệp mã tương ứng, và có trong bảng."""
    for tang, ma in X.QUY_TAC_TANG.items():
        s = (lap_nguon_quy_tac.GOC / "ma-nguon" / "kmdg" / X.TEP_TANG[tang]).read_text(encoding="utf-8")
        # l1_cuc.py dùng chung cho hai cơ chế (sửa 10/11/2026): mã trong tệp = hợp của danh sách Phi Bàn và Chuyển Bàn
        chung = set(X.QUY_TAC_TANG_CB[tang]) if tang == "cuc" else set()
        assert set(ma) | chung == set(re.findall(r"L[0-2]-[A-Z]{2}-\d{2}", s)), tang
        assert all(m in NGUON_QUY_TAC for m in ma), tang


def test_quy_tac_tang_chuyen_ban_khop_ma():
    """Chuyển Bàn: mã của tầng bàn = đúng các mã ghi trong l2_chuyen_ban.py; mã tầng cục đều ghi trong l1_cuc.py;
    mọi mã có trong bảng; phần riêng của Phi Bàn (Trung môn, 9 môn bay) không lẫn sang."""
    def doc(ten):
        s = (lap_nguon_quy_tac.GOC / "ma-nguon" / "kmdg" / ten).read_text(encoding="utf-8")
        return set(re.findall(r"L[0-2]-[A-Z]{2}-\d{2}", s))
    cb = X.QUY_TAC_TANG_CB
    assert set(cb["ban"]) == doc("l2_chuyen_ban.py") and cb["tu_tru"] == X.QUY_TAC_TANG["tu_tru"]
    assert set(cb["cuc"]) <= doc("l1_cuc.py")
    assert set(cb["cuc"]) - set(X.QUY_TAC_TANG["cuc"]) == {"L0-LP-17", "L1-DC-26", "L1-TP-04", "L2-KG-04", "L2-NB-02"}
    assert set(X.QUY_TAC_TANG["cuc"]) - set(cb["cuc"]) == {"L1-TP-07", "L1-TT-06", "L2-PB-07"}
    assert not [m for ds in cb.values() for m in ds if "-PB-" in m or m not in NGUON_QUY_TAC]
    assert all(len(set(ds)) == len(ds) for ds in cb.values())


def test_nguon_ma_la():
    n = X.nguon("KHONG-CO-99")
    assert n["sach"] is None and n["trang_thai"].startswith("Cần soát: ")
    assert X.nguon("L5-QU-01")["tr_pdf"] == "50" and X.nguon("L5-QU-01")["tr_in"] == "35"


def test_kieu_la_bao_loi():
    with pytest.raises(TypeError):
        X.thuan(object())


# ---------------------------------------------------------------- lập bàn

def test_lap_ban_ra_json_doc_lai(ket_qua):
    j = X.ket_qua_json(ket_qua)
    doc_lai(j)
    kiem_nguon(j)
    assert set(j) == {"phien_ban", "cau_hinh", "tham_so", "khac_mac_dinh", "tu_tru", "cuc", "ban", "trang_thai",
                      "cach_cuc"}
    assert j["tu_tru"]["gio"] == ket_qua.tu_tru.gio and j["cuc"]["cuc"] == ket_qua.ban.cuc.cuc
    assert list(j["ban"]["o"]) == [str(c) for c in range(1, 10)]
    assert j["ban"]["o"]["1"]["thien_can"] == ket_qua.ban.o[1].thien_can
    assert set(j["khac_mac_dinh"]) == set(ket_qua.ban.tham_so.khac_mac_dinh())


def test_lap_ban_moi_ket_luan_co_nguon(ket_qua):
    """Mỗi trạng thái L3, cách cục L4 (kể cả phần chưa xét) mang một khối nguồn đúng mã của nó."""
    j, l3, l4 = X.ket_qua_json(ket_qua), ket_qua.trang_thai, ket_qua.cach_cuc
    tt = j["trang_thai"]
    assert [x["nguon"]["ma_quy_tac"] for x in tt["toan_ban"]] == [t.quy_tac for t in l3.toan_ban]
    for c, ds in l3.cung.items():
        assert [x["nguon"]["ma_quy_tac"] for x in tt["cung"][str(c)]] == [t.quy_tac for t in ds]
    cc = j["cach_cuc"]
    assert [x["nguon"]["ma_quy_tac"] for x in cc["toan_ban"]] == [c.quy_tac for c in l4.toan_ban]
    for c, ds in l4.cung.items():
        assert [x["nguon"]["ma_quy_tac"] for x in cc["cung"][str(c)]] == [k.quy_tac for k in ds]
    assert [x["nguon"]["ma_quy_tac"] for x in cc["chua_xet"]] == [m for m, _ in l4.chua_xet]
    for p in ("tu_tru", "cuc", "ban"):
        assert j[p]["nguon"], p


# ---------------------------------------------------------------- luận đoán

@pytest.mark.slow
@pytest.mark.parametrize("t", THOI_DIEM[:2], ids=lambda t: f"{t:%Y%m%d%H%M}")
@pytest.mark.parametrize("vai_ta", [None, "主"])
def test_luan_doan_ra_json_doc_lai_du_muc(t, vai_ta):
    """Đủ 133 mục: ra JSON, đọc lại y hệt; mỗi câu luận và điều kiện mang nguồn có trong bảng; số câu không đổi."""
    assert len(MUC) == SO_MUC
    nguoi = NguoiHoi(nam_sinh="庚午", ngay_sinh="甲子")
    for ma in MUC:
        ta = (phia_ta_theo_sach(ma) or vai_ta) if vai_ta else None   # DT-RL / DT-FY: phía ta sách định sẵn
        kq, ld = cap = luan_doan_tu_thoi_diem(t, ma, nguoi, CO_VIEC, ta, huong=1)
        j = X.luan_doan_tu_thoi_diem_json(cap)
        doc_lai(j)
        ns = kiem_nguon(j)
        l = j["luan_doan"]
        assert (l["muc"], len(l["ap"]), len(l["khong_ap"]), len(l["chua_xet"])) == \
               (ma, len(ld.ap), len(ld.khong_ap), len(ld.chua_xet))
        assert [c["ma"] for c in l["ap"]] == [c.ma for c in ld.ap]
        goc = [c for c in ld.ap] + [c for c, _ in ld.khong_ap] + [c for c, _ in ld.chua_xet]
        for c, g in zip(l["ap"] + l["khong_ap"] + l["chua_xet"], goc):
            assert c["nguon"]["ma_quy_tac"] == c["ma"] == g.ma
            assert [d["dung"] for d in c["dieu_kien"]] == [d.dung for d in g.dieu_kien]
            # tr.pdf, tr.in của bảng khớp chuỗi nguồn mã tính đã ghi ("CQ tr.pdf 46 [in 31]")
            assert f"tr.pdf {c['nguon']['tr_pdf']} [in {c['nguon']['tr_in']}]" in c["nguon"]["dan"], c["nguon"]
        for c, (_, thieu) in zip(l["khong_ap"], ld.khong_ap):
            assert len(c["thieu"]) == len(thieu) and all(d["dung"] is False for d in c["thieu"])
        assert len(l["ung_ky"]) == len(ld.ung_ky) and len(l["giai_cuu"]) == len(ld.giai_cuu)
        assert (l["chu_khach"] is None) == (ld.chu_khach is None)
        assert len(ns) >= len(ld.ap) + len(ld.khong_ap) + len(ld.chua_xet)


def test_luan_doan_chu_khach_va_phu_su_co_nguon():
    """Lời chủ–khách (CK-02…05, gợi ý giờ) và gợi ý Phù/Sứ (CK-08) mang nguồn."""
    t = THOI_DIEM[0]
    co_ck = next(m for m in MUC.values() if m.chu_khach)
    l = X.luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, co_ck.ma, vai_ta="主"))["luan_doan"]
    ck = l["chu_khach"]
    assert ck and ck["goi_y_gio"]["nguon"]["ma_quy_tac"].startswith("L5-CK-")
    for lo in ck["ck02"] + ck["ck03"] + ck["ck05"] + [x for v in ck["ck04"].values() for x in v]:
        assert lo["nguon"]["ma_quy_tac"].startswith("L5-CK-")
    khong_ck = next(m for m in MUC.values() if not m.chu_khach)
    # GC-03-b (16/11/2026): vai_ta là phía ta (主 / 客); ký hiệu của ta chọn bằng ky_hieu_ta
    l = X.luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, khong_ck.ma, vai_ta="客", ky_hieu_ta="值符"))["luan_doan"]
    assert l["goi_y_phu_su"]["nguon"]["ma_quy_tac"] == "L5-CK-08" and l["chu_khach"] is not None
    assert l["goi_y_phu_su"]["ta_chon"] == "值符" and l["chu_khach"]["ta"] == "客"


@pytest.mark.slow
def test_giai_cuu_co_nguon():
    """Tìm một bàn có giải cứu (GC) để kiểm khối nguồn của nó."""
    t0 = datetime(2026, 1, 1, 0, 30, tzinfo=VN)
    for h in range(0, 24 * 60, 2):
        t = t0 + timedelta(hours=h)
        for ma in ("DT-SB", "DT-ZL", "DT-TJ"):
            l = X.luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, ma, vai_ta="主"))["luan_doan"]
            if l["giai_cuu"]:
                g = l["giai_cuu"][0]
                assert g["nguon"]["ma_quy_tac"].startswith("L5-GC-") and g["nguon"]["dan"]
                kiem_nguon(l)
                return
    pytest.fail("không tìm được bàn có giải cứu trong 60 ngày")


# ---------------------------------------------------------------- danh mục

def test_bien_the_json():
    j = X.bien_the_json()
    doc_lai(j)
    assert [b["ma"] for b in j] == list(BIEN_THE)
    for b in j:
        assert khoa(b) == {"ma", "ten", "mac_dinh", "trang_thai", "co_che", "gia_tri"}  # co_che thêm 10/11/2026
        assert b["mac_dinh"] in b["gia_tri"]
        assert b["co_che"] and set(b["co_che"]) <= {"phi_ban", "chuyen_ban"}
        for g in b["gia_tri"].values():
            assert khoa(g) == {"noi_dung", "nguon", "kha_dung", "ly_do"} and g["noi_dung"] and g["nguon"]  # kha_dung 07/12/2026
            assert (g["ly_do"] is None) == g["kha_dung"]


def test_muc_json():
    j = X.muc_json()
    doc_lai(j)
    kiem_nguon(j)
    assert len(j) == SO_MUC and len({m["ma"] for m in j}) == SO_MUC
    assert [m["ma"] for m in j] == [ma for ds in NHOM_VIEC.values() for ma in ds]  # thứ tự theo nhóm việc
    for m in j:
        assert {"ma", "ten_viet", "ten_han", "nhom", "nhom_viec", "gan_trung", "phan_biet", "trang"} <= set(m)
        g = MUC[m["ma"]]
        assert m["ten_han"] == g.ten and m["nhom"] == g.dot
        assert m["ten_viet"] == TEN_VIET[m["ma"]] and m["ma"] in NHOM_VIEC[m["nhom_viec"]]
        assert m["trang"] == {"pdf": str(g.trang), "in": str(g.trang - 15)}, m["ma"]
        assert m["vai"] == list(g.vai)
        # anh Dũng 09/11/2026: mục gần trùng giữ đủ thẻ, phải có ghi chú phân biệt
        assert bool(m["gan_trung"]) == bool(m["phan_biet"]), m["ma"]
        for khac in m["gan_trung"]:
            assert m["ma"] in next(x["gan_trung"] for x in j if x["ma"] == khac)


# ---------------------------------------------------------------- danh mục tên tiếng Việt (anh Dũng duyệt 09/11/2026)

def test_danh_muc_khop_muc():
    """Đủ 133 mục, tên không trùng, mỗi mục đúng một nhóm, mỗi mục trong cụm gần trùng có ghi chú phân biệt."""
    assert lap_ten_viet_muc.kiem() == []
    assert len(NHOM_VIEC) == 17 and len(TEN_VIET) == SO_MUC


@pytest.mark.slow
def test_moi_muc_co_tieu_de_trong_ban_dich():
    """Mỗi mục tìm được đúng một tiêu đề riêng trong bản dịch CQ (đối chiếu tên tiếng Việt); bảng duyệt khớp danh_muc."""
    dong = (lap_ten_viet_muc.GOC / "van-ban-sach" / "CQ" / "CQ.dich.md").read_text(encoding="utf-8").splitlines()
    hang, loi = lap_ten_viet_muc.lap_bang(dong)
    assert loi == []
    # không hai mục chung một tiêu đề, trừ 5 mục quyển 32 (sách không có tiêu đề riêng cho 5 chủ đề 「八将会门」) và 3 mục quyển 33
    # (chung tiêu đề trung thiên)
    rieng = [h["dong_ban_dich"] for h in hang if h["dot"] not in lap_ten_viet_muc.CHUNG_TIEU_DE]
    chung = {h["dong_ban_dich"] for h in hang if h["dot"] in lap_ten_viet_muc.CHUNG_TIEU_DE}
    assert len(set(rieng)) == len(rieng) == SO_MUC - 8 and len(chung) == 2 and not chung & set(rieng)
    with open(lap_ten_viet_muc.RA.with_suffix(".csv"), encoding="utf-8-sig", newline="") as f:
        bang = {d["ma"]: d["ten_viet"] for d in csv.DictReader(f)}
    assert bang == TEN_VIET, "chạy: python cong_cu/lap_ten_viet_muc.py"


def test_l5c_quyen32_json_tuong_va_cau_phu():
    """Mục quyển 32 (L5c lượt 1a): JSON đọc lại y hệt; vai 将 là dương tướng (ghi chú V31) ở cung Trực Sử; mỗi bàn đúng một
    câu chính áp (một tổ hợp tướng × môn) hoặc không câu nào; câu phụ áp mang thêm điều kiện phụ (DIEU_KIEN_PHU); nguồn CQ tr.pdf 184–194 (lượt 1a + 1b)."""
    from kmdg.l5_dung_than import DIEU_KIEN_PHU
    gap_chinh = gap_phu = 0
    for n in range(0, 1200, 5):
        if gap_chinh and gap_phu > 1:
            break
        t = THOI_DIEM[0] + timedelta(hours=2 * n)
        for ma in ("DT-TT", "DT-XB", "DT-ZJ", "DT-KJ", "DT-BU"):
            cap = luan_doan_tu_thoi_diem(t, ma, NguoiHoi(ngay_sinh="甲子"), CO_VIEC)
            j = X.luan_doan_tu_thoi_diem_json(cap)
            doc_lai(j)
            kiem_nguon(j)
            l = j["luan_doan"]
            chinh = [c for c in l["ap"] if c["ma"].count("-") == 2]
            assert len(chinh) <= 1 and len({c["ma"].split("-")[2][:2] for c in l["ap"]}) <= 1
            for c in l["ap"]:
                assert 184 <= int(c["nguon"]["tr_pdf"]) <= 194 and c["nguon"]["sach"] == "CQ"
                assert len(c["dieu_kien"]) == (2 if c in chinh else 2 + len(DIEU_KIEN_PHU[c["ma"].rsplit("-", 1)[1]])) and all(d["dung"] for d in c["dieu_kien"])
            if l["vai"]["将"]:
                (v,) = l["vai"]["将"]
                assert v["lop"] == "dương tướng" and "V31" in v["ghi_chu"]
                assert v["cung"] == cap[0].ban.cuc.cung_truc_su
            gap_chinh += bool(chinh)
            gap_phu += len(l["ap"]) - len(chinh)
    assert gap_chinh and gap_phu


# ---------------------------------------------------------------- Chuyển Bàn (KE_HOACH_L2_CHUYEN_BAN tiêu chí T1, T7)

THAM_SO_CB = [ThamSo(), ThamSo(V13="b", V32="b"), ThamSo(V6="b")]   # V5 b đã khóa 15/11/2026 (LICH-a)
KHOA_O_CB = {"cung", "ten_cung", "sao_goc", "mon_goc", "dia_can", "thien_sao", "thien_can", "thien_than", "mon", "truc_su",
             "dia_can_ky", "thien_sao_ky", "thien_can_ky", "ky_vao"}


@pytest.mark.parametrize("t", THOI_DIEM, ids=lambda t: f"{t:%Y%m%d%H%M}")
@pytest.mark.parametrize("ts", THAM_SO_CB, ids=["md", "v13b-v32b", "v6b"])
def test_chuyen_ban_ra_json_doc_lai(t, ts):
    from kmdg.chuyen_ban import lap_ban_tu_thoi_diem as lap_cb
    kq = lap_cb(t, ts, kinh_do=105.85 if ts.V6 != "a" else None)
    j = X.ket_qua_chuyen_ban_json(kq)
    doc_lai(j)
    ns = kiem_nguon(j)
    # trang_thai (L3), cach_cuc (L4) Dương Bàn thêm 12/11/2026 (lượt 3 KE_HOACH_L3_L5_DUONG_BAN: đưa L3, L4 vào JSON)
    assert set(j) == {"phien_ban", "cau_hinh", "tham_so", "khac_mac_dinh", "tu_tru", "cuc", "ban", "trang_thai", "cach_cuc"}
    assert j["cau_hinh"]["co_che"] == "Chuyển Bàn" and j["cau_hinh"]["he_luan_giai"] == "Dương Bàn hiện đại"
    assert list(j["tham_so"]) == ["V5", "V6", "V13", "V1", "V2", "V20", "V32", "V33", "V34", "V35", "V36", "V37",
                                   "V38", "V39", "V40", "V41", "V42", "V43", "V46"]  # chỉ biến thể của Chuyển Bàn (V33–V37: L3, V38–V43: L4, V46: L5 Dương Bàn lượt 4a)
    for v in j["tham_so"].values():
        assert set(v) == {"gia_tri", "noi_dung", "nguon", "mac_dinh"} and v["noi_dung"] and v["nguon"]
    assert j["khac_mac_dinh"] == ts.khac_mac_dinh()
    assert (j["tu_tru"]["gio"], j["cuc"]["cuc"], j["cuc"]["don"]) == (kq.tu_tru.gio, kq.ban.cuc.cuc, kq.ban.cuc.don)
    assert j["cuc"]["cung_truc_su_ky"] == j["ban"]["cung_truc_su"] == kq.ban.cung_truc_su
    assert j["cuc"]["tiet_dinh_cuc"]["ten"] == kq.ban.cuc.tiet_khi
    assert list(j["ban"]["o"]) == [str(c) for c in range(1, 10)]
    for c, o in j["ban"]["o"].items():
        assert set(o) == KHOA_O_CB and o["cung"] == int(c)
        assert o["thien_can"] == kq.ban.o[int(c)].thien_can and o["thien_than"] == kq.ban.o[int(c)].thien_than
    assert j["ban"]["o"]["5"]["ky_vao"] == 2 and j["ban"]["o"]["1"]["ky_vao"] is None
    # mỗi tầng mang đúng danh sách nguồn của Chuyển Bàn, mã có trong bảng, sách và trạng thái không rỗng
    for tang in ("tu_tru", "cuc", "ban"):
        assert [n["ma_quy_tac"] for n in j[tang]["nguon"]] == list(X.QUY_TAC_TANG_CB[tang])
    n_tang = sum(len(v) for v in X.QUY_TAC_TANG_CB.values())
    assert all(n["ma_quy_tac"][:4] in ("L3D-", "L4D-") and n["sach"] in ("TKCM", "KNCM") for n in ns[n_tang:])
    assert {n["sach"] for n in j["ban"]["nguon"]} == {"TKCM"}  # tầng bàn dẫn toàn sách chủ đạo Dương Bàn
    l3 = __import__("kmdg.l3_duong_ban", fromlist=["x"]).trang_thai(kq.ban, kq.tu_tru.ngay, kq.tu_tru.thang)
    assert sum(len(v) for v in j["trang_thai"]["cung"].values()) == sum(len(v) for v in l3.cung.values())
    assert j["trang_thai"]["cung"]["5"] == [] and j["cach_cuc"]["cung"]["5"] == []


def test_tham_so_json_phi_ban_khong_hien_bien_the_chuyen_ban(ket_qua):
    """T1: JSON Phi Bàn giữ đúng 13 biến thể như trước khi thêm Chuyển Bàn, đúng thứ tự; ô và cục không thêm trường."""
    j = X.ket_qua_json(ket_qua)
    assert list(j["tham_so"]) == ["V3", "V4", "V5", "V6", "V13", "V17", "V25", "V26", "V27", "V28", "V29", "V30", "V31"]
    assert "cung_truc_su_ky" not in j["cuc"] and set(j["ban"]["o"]["1"]) == {
        "cung", "ten_cung", "sao_goc", "mon_goc", "dia_can", "dia_than", "thien_sao", "thien_can", "thien_than", "mon",
        "truc_su", "am_can"}


def test_lap_ban_json_dau_vao_cong_khai():
    """Hợp đồng mục 3 điều 1: đầu vào chỉ gồm chuỗi, số, dict; co_che chọn cơ chế lập bàn; lỗi có lời tiếng Việt."""
    from kmdg.loi import ChuaHoTro
    cb = X.lap_ban_json("2026-11-10T09:30:00+07:00", "chuyen_ban")
    pb = X.lap_ban_json("2026-11-10T09:30:00+07:00")
    doc_lai(cb), doc_lai(pb)
    assert cb["cau_hinh"]["co_che"] == "Chuyển Bàn" and pb["cau_hinh"]["co_che"] == "Phi Bàn"
    assert "trang_thai" in pb and "trang_thai" in cb and "cach_cuc" in cb   # Chuyển Bàn có L3, L4 từ 12/11/2026
    assert pb == X.lap_ban_json("2026-11-10T09:30:00+07:00", "phi_ban", {})
    assert (cb["tu_tru"]["gio"], cb["cuc"]["cuc"]) == (pb["tu_tru"]["gio"], pb["cuc"]["cuc"])  # L0, L1 dùng chung
    assert {c: o["dia_can"] for c, o in cb["ban"]["o"].items()} == {c: o["dia_can"] for c, o in pb["ban"]["o"].items()}
    b = X.lap_ban_json("1996-06-05T17:20:00+08:00", "chuyen_ban", {"V32": "b"})
    assert (b["cuc"]["don"], b["cuc"]["cuc"], b["khac_mac_dinh"]) == ("阳", 3, {"V32": "b"})
    for sai in (("2026-11-10T09:30:00", "chuyen_ban", None), ("hôm nay", "chuyen_ban", None),
                ("2026-11-10T09:30:00+07:00", "am_ban", None), ("2026-11-10T09:30:00+07:00", "chuyen_ban", {"V99": "a"}),
                ("2026-11-10T09:30:00+07:00", "chuyen_ban", {"V1": "z"})):
        with pytest.raises(ValueError):
            X.lap_ban_json(*sai)
    with pytest.raises(ChuaHoTro):
        X.lap_ban_json("2026-11-10T09:30:00+07:00", "chuyen_ban", {"V1": "b"})
    with pytest.raises(ChuaHoTro):
        X.lap_ban_json("2026-11-10T09:30:00+07:00", "phi_ban", {"V32": "b"})


def test_chuyen_ban_khong_doc_tep_khong_goi_mang():
    """Hợp đồng điều 5, 6: mã Chuyển Bàn không mở tệp, không dùng thư viện mạng (de421 đi qua l0_lich như Phi Bàn)."""
    for ten in ("l2_chuyen_ban.py", "chuyen_ban.py"):
        s = (lap_nguon_quy_tac.GOC / "ma-nguon" / "kmdg" / ten).read_text(encoding="utf-8")
        mau = r"\bopen\(|read_text|read_bytes|^import csv|\bcsv\.[A-Za-z]|socket|urllib|requests|http"
        assert not re.search(mau, s, re.M), ten

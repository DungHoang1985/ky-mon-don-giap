# -*- coding: utf-8 -*-
"""LL-4 (09/12/2026): hợp đồng JSON lời luận cho web Nhật trạch (`GHEP_WEB_TRACH_NHAT.md` mục 3 điều 10,
`ke-hoach/KE_HOACH_LOI_LUAN.md` mục 5). Hai chiều: văn bản hợp đồng ghi đủ khóa mới, và khóa ghi trong hợp đồng có thật
trong đầu ra engine với đúng dạng. Mỗi phép kiểm có ca cố ý sai phải trượt."""
import copy
import re
from pathlib import Path

import pytest

from kmdg import xuat_json as X

HOP_DONG = Path(__file__).resolve().parents[2] / "GHEP_WEB_TRACH_NHAT.md"
T = "2026-12-08T17:45:00+07:00"   # ca A5 của kế hoạch (cầu cạnh, hướng Tây đi được)

# khóa mới bắt buộc phải ghi trong mục 3 (việc LL-4 điều 1)
KHOA_PHAI_GHI = ["loi_luan", "goi_y_huong", "may_chua_dien", "che_do_huong", "can_nhap_huong", "goi_y_phuong_phap",
                 "huong_dan", "TEN_TRANG_THAI_VIET", "_viet", "ket_qua", "nghieng", "nghieng_loi", "tam_thoi", "vi_sao",
                 "can_nhap_them", "canh_bao_toan_ban", "tra_loi", "nhin_ngay", "can_cu", "hang_dau", "phuong_sach", "ban_than", "viec_hoi", "nen_dung",
                 "can_nhap", "PHIEN_BAN", "lop_hien", "ten_cach"]

KHOA_Y = {"loai", "loi", "ma", "nguon", "may_chua_dien", "lop_hien", "ten_cach"}
KHOA_LOI_LUAN = {"ket_qua", "nghieng", "nghieng_loi", "tam_thoi", "vi_sao", "can_nhap_them", "canh_bao_toan_ban", "tra_loi", "nhin_ngay"}
KHOA_GOI_Y_HUONG = {"che_do", "huong", "hang_dau", "phuong_sach", "vi_sao", "ban_than"}
KHOA_HUONG = {"cung", "phuong", "xep", "theo", "diem", "ly_do"}
KHOA_VIEC_HOI = {"ma", "ten", "vi_du", "ghi_chu", "nen_dung", "dong_goi_y", "bac_khop", "diem", "ly_do", "muc", "can_nhap"}
XEP = {"nen", "trung", "khong_thuan", "tranh", "chua_ro"}
CHE_DO = {"sach", "xuat_hanh", "phuong_sach", "khong"}
LOAI = {"sach", "bo_tro", "suy_luan", "thieu"}
CO_MAY = {"noi", "luc", "so"}


def muc3(van_ban: str) -> str:
    m = re.search(r"^## 3\..*?(?=^## 4\.)", van_ban, re.S | re.M)
    assert m, "không tìm thấy mục 3"
    return m.group(0)


def thieu_trong_hop_dong(van_ban: str) -> list:
    """Khóa bắt buộc chưa ghi (dạng `khóa` trong dấu huyền) ở mục 3, và các câu bắt buộc khác."""
    s = muc3(van_ban)
    thieu = [k for k in KHOA_PHAI_GHI if not re.search(r"`[^`]*\b" + re.escape(k) + r"\b[^`]*`", s)]
    if not re.search(r"`PHIEN_BAN`[^\n]*giữ \*\*1\*\*", s):
        thieu.append("PHIEN_BAN giữ 1")
    if "khóa chưa có thì web hiện như cũ" not in s:
        thieu.append("web chạy êm khi khóa chưa có")
    return thieu


def test_hop_dong_ghi_du_khoa_ll4():
    assert thieu_trong_hop_dong(HOP_DONG.read_text(encoding="utf-8")) == []


def test_hop_dong_ca_co_y_sai_bo_khoa():
    goc = HOP_DONG.read_text(encoding="utf-8")
    assert "may_chua_dien" in thieu_trong_hop_dong(goc.replace("may_chua_dien", "xxx"))
    assert "PHIEN_BAN giữ 1" in thieu_trong_hop_dong(goc.replace("giữ **1**", "giữ 2"))
    # ghi ở mục khác (ngoài mục 3) không tính
    s3 = muc3(goc)
    assert "goi_y_phuong_phap" in thieu_trong_hop_dong(goc.replace(s3, s3.replace("goi_y_phuong_phap", "g_y_p_p")))


def _nguon_hop_le(n) -> bool:
    return isinstance(n, dict) and isinstance(n.get("ma_quy_tac"), str) and n["ma_quy_tac"] != ""


def lech_luan(ld: dict) -> list:
    """So khối luan_doan Phi Bàn với hợp đồng điều 10 (a)–(c), (h). Trả danh sách chỗ lệch."""
    lech = []
    ll = ld.get("loi_luan")
    if not isinstance(ll, dict) or set(ll) != KHOA_LOI_LUAN:
        return [f"loi_luan khóa {sorted(ll) if isinstance(ll, dict) else ll}"]
    if not (1 <= len(ll["ket_qua"]) <= 4 and all(isinstance(c, str) and c for c in ll["ket_qua"])):
        lech.append("ket_qua")
    if ll["nghieng"] not in {"tot", "xau", "lan", "chua_ro"} or not isinstance(ll["tam_thoi"], bool):
        lech.append("nghieng / tam_thoi")
    for y in ll["vi_sao"]:
        if y.get("loai") not in LOAI or not _nguon_hop_le(y.get("nguon")) or not isinstance(y.get("loi"), str):
            lech.append(f"vi_sao {y.get('ma')}")
        if "may_chua_dien" in y and not (y["may_chua_dien"] and set(y["may_chua_dien"]) <= CO_MAY):
            lech.append(f"may_chua_dien {y.get('ma')}")
        # SD-4 sau đọc thử (17/12/2026 tối): thêm lop_hien (chinh / chuyen_sau) và ten_cach (tên cách cổ hoặc None) — hợp đồng điều 3 (o)
        if y.get("lop_hien") not in ("chinh", "chuyen_sau") or not (y.get("ten_cach") is None or isinstance(y["ten_cach"], str)):
            lech.append(f"vi_sao lop_hien / ten_cach {y.get('ma')}")
        if set(y) - KHOA_Y:
            lech.append(f"vi_sao khóa lạ {sorted(set(y) - KHOA_Y)}")
    for y in ll["can_nhap_them"]:
        if set(y) != {"khoa", "loi"}:
            lech.append("can_nhap_them")
    g = ld.get("goi_y_huong", "vắng")
    if g == "vắng":
        lech.append("goi_y_huong vắng")
    elif g is not None:
        if set(g) != KHOA_GOI_Y_HUONG or g["che_do"] not in CHE_DO - {"khong"}:
            lech.append(f"goi_y_huong khóa {sorted(g)}")
        else:
            if g["che_do"] == "phuong_sach":
                if g["huong"]:
                    lech.append("huong phải rỗng khi phuong_sach")
            elif sorted(h["cung"] for h in g["huong"]) != [1, 2, 3, 4, 6, 7, 8, 9]:
                lech.append("huong không đủ 8 cung")
            for h in g["huong"]:
                if set(h) != KHOA_HUONG or h["xep"] not in XEP or h["theo"] not in {"sach", "xuat_hanh"}:
                    lech.append(f"huong cung {h.get('cung')}")
            if set(g["hang_dau"]) != {"nen", "tranh"}:
                lech.append("hang_dau")
    # (h): chuỗi viết sẵn tiếng Việt không sinh _viet
    for khoi in ("loi_luan", "goi_y_huong"):
        if "_viet" in repr(_khoa_moi_cap(ld.get(khoi))):
            lech.append(f"{khoi} có khóa _viet")
    return lech


def _khoa_moi_cap(x) -> set:
    if isinstance(x, dict):
        return set(x) | set().union(*(_khoa_moi_cap(v) for v in x.values()))
    if isinstance(x, list):
        return set().union(*(_khoa_moi_cap(v) for v in x)) if x else set()
    return set()


@pytest.fixture(scope="module")
def dm():
    return X.danh_muc_json()


@pytest.fixture(scope="module")
def mau_theo_che_do(dm):
    """Một mục cho mỗi chế độ hướng → đầu ra luận thật."""
    ra = {}
    for m in dm["muc"]:
        if m["che_do_huong"] not in ra:
            ra[m["che_do_huong"]] = X.lap_luan_doan_json(thoi_diem=T, muc=m["ma"])["luan_doan"]
    return ra


def test_phien_ban_giu_1(dm):
    assert X.PHIEN_BAN == 1 and dm["phien_ban"] == 1


def test_luan_phi_ban_dung_hop_dong(mau_theo_che_do):
    assert set(mau_theo_che_do) == CHE_DO
    for che_do, ld in mau_theo_che_do.items():
        assert lech_luan(ld) == [], che_do
        assert (ld["goi_y_huong"] is None) == (che_do == "khong")
        if ld["goi_y_huong"] is not None:
            assert ld["goi_y_huong"]["che_do"] == che_do


def test_luan_ca_co_y_sai(mau_theo_che_do):
    ld = copy.deepcopy(mau_theo_che_do["xuat_hanh"])
    hong = copy.deepcopy(ld)
    del hong["loi_luan"]["nghieng"]
    assert lech_luan(hong)
    hong = copy.deepcopy(ld)
    hong["goi_y_huong"]["huong"][0]["xep"] = "tot"
    assert lech_luan(hong)
    hong = copy.deepcopy(ld)
    hong["goi_y_huong"]["huong"].pop()
    assert lech_luan(hong)
    hong = copy.deepcopy(ld)
    hong["loi_luan"]["vi_sao"][0]["may_chua_dien"] = ["cho"]
    assert lech_luan(hong)
    hong = copy.deepcopy(ld)
    hong["loi_luan"]["ket_qua_viet"] = hong["loi_luan"]["ket_qua"]
    assert lech_luan(hong)
    hong = copy.deepcopy(ld)
    hong["loi_luan"]["vi_sao"][0]["nguon"] = {}
    assert lech_luan(hong)
    hong = copy.deepcopy(ld)
    del hong["goi_y_huong"]
    assert lech_luan(hong)


def test_goi_y_huong_tat_ra_null():
    ld = X.lap_luan_doan_json(thoi_diem=T, muc="DT-GY", goi_y_huong=False)["luan_doan"]
    assert ld["goi_y_huong"] is None and lech_luan(ld) == []


def test_may_chua_dien_co_that():
    """Khóa tùy chọn may_chua_dien có xuất hiện ở ít nhất một mục thật (DT-WK, ca đo 09/12/2026)."""
    ld = X.lap_luan_doan_json(thoi_diem=T, muc="DT-WK")["luan_doan"]
    co = [y for y in ld["loi_luan"]["vi_sao"] if "may_chua_dien" in y]
    assert co and lech_luan(ld) == []


def test_danh_muc_dung_hop_dong(dm):
    assert {"huong_dan", "goi_y_phuong_phap"} <= set(dm)
    for m in dm["muc"]:
        assert m["che_do_huong"] in CHE_DO and isinstance(m["can_nhap_huong"], bool), m["ma"]
    # việc chế độ khong mà vẫn cần hướng người nhập (hợp đồng nêu tên)
    khong_can = {m["ma"] for m in dm["muc"] if m["che_do_huong"] == "khong" and m["can_nhap_huong"]}
    assert {"DT-RL", "DT-WA", "DT-LQ"} <= khong_can
    g = dm["goi_y_phuong_phap"]
    assert {"nhan", "quy_tac", "giai_diem", "viec_hoi"} <= set(g) and len(g["viec_hoi"]) == 51
    he = {"phi_ban", "chuyen_ban", "minh_phap"}
    for v in g["viec_hoi"]:
        assert set(v) == KHOA_VIEC_HOI, v["ma"]
        assert v["nen_dung"] and set(v["nen_dung"]) <= he and set(v["muc"]) == he and set(v["can_nhap"]) == he


@pytest.mark.parametrize("muc, che_do", [("DB-HT", "khong"), ("DB-CX", "sach"), ("DB-KS", "xuat_hanh"),
                                          ("DB-XS", "phuong_sach")])
def test_duong_ban_dung_hop_dong(muc, che_do):
    """LL-5: Dương Bàn có loi_luan / goi_y_huong trong khối luan_doan, cùng hợp đồng điều 10 như Phi Bàn."""
    ld = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T, muc=muc)["luan_doan"]
    assert lech_luan(ld) == [], muc
    assert (ld["goi_y_huong"] is None) == (che_do == "khong")
    assert ld["goi_y_huong"] is None or ld["goi_y_huong"]["che_do"] == che_do


def test_duong_ban_goi_y_huong_tat_ra_null():
    ld = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T, muc="DB-CX", goi_y_huong=False)["luan_doan"]
    assert ld["goi_y_huong"] is None and lech_luan(ld) == []


@pytest.mark.parametrize("muc, che_do, kw", [("MP-QC", "xuat_hanh", {}), ("MP-QC", "xuat_hanh", {"nien_menh": "甲子"}),
                                              ("MP-TW", "phuong_sach", {}), ("MP-LR", "khong", {"cung_phuong": 3})])
def test_minh_phap_dung_hop_dong(muc, che_do, kw):
    """LL-5: Minh Pháp có khối luan_doan = {loi_luan, goi_y_huong} ở cấp ngoài (cùng đường đọc ket.luan_doan.loi_luan)."""
    ld = X.lap_luan_doan_muc_minh_phap_json(thoi_diem=T, muc=muc, **kw)["luan_doan"]
    assert lech_luan(ld) == [], muc
    assert (ld["goi_y_huong"] is None) == (che_do == "khong")

# (g) nhãn trạng thái LL-0 đã có test riêng: tests/test_viet_hoa.py::test_nhan_trang_thai_khong_dich_thanh_ten_cua

# -*- coding: utf-8 -*-
"""Lời luận Phi Bàn (lượt LL-2; ke-hoach/KE_HOACH_LOI_LUAN.md mục 3.2–3.4, 5, 9; tiêu chí bao-cao/luot-ll2/TIEU_CHI.md).

B1 đầu ra cũ không đổi; B2 tầng 1 luôn dùng được; B3 mọi ý có loại + nguồn; B4 thế cung không lật câu sách; B5 ca viết tay;
B6 không chữ Hán / chuỗi máy / thuật ngữ. Mỗi phép kiểm có ca cố ý sai phải trượt.
"""
import copy

import pytest

from kmdg import loi_luan as LL
from kmdg import xuat_json as X
from kmdg.l5_dung_than import MUC
from kmdg.nhan_cau_bang import CHUA_CHAC, NHAN_CAU

GY = "2026-12-08T17:45:00+07:00"   # bàn anh Dũng xem 08/12/2026 (kế hoạch mục 0)
THOI_DIEM = (GY, "2026-03-21T09:05:00+07:00", "2026-07-02T23:35:00+07:00")


def _ll(t, muc, **k):
    return X.lap_luan_doan_json(t, muc, **k)["luan_doan"]["loi_luan"]


@pytest.fixture(scope="module")
def ma_tran():
    """Mọi mục × 3 thời điểm × phía ta (theo sách nếu mục định sẵn; còn lại lần lượt chủ / khách / không chọn)."""
    ra = []
    for i, t in enumerate(THOI_DIEM):
        for j, (ma, m) in enumerate(MUC.items()):
            vt = m.ta_sach[0] if m.ta_sach else ("主", "客", None)[(i + j) % 3]
            ra.append(((t, ma, vt), _ll(t, ma, vai_ta=vt, nien_menh="乙巳")))
    return ra


# ---------------------------------------------------------------- B2, B3, B6: quét ma trận

@pytest.mark.slow
def test_ma_tran_dat(ma_tran):
    loi = [(k, e) for k, ll in ma_tran for e in LL.kiem_loi_luan(ll)]
    assert not loi, loi[:10]
    assert {ll["nghieng"] for _, ll in ma_tran} == LL.NGHIENG


def test_kiem_bat_chuoi_may():
    ll = copy.deepcopy(_ll(GY, "DT-GY"))
    assert LL.kiem_loi_luan(ll) == []
    ll["ket_qua"][0] += " mon:休"
    assert any("chuỗi máy" in e for e in LL.kiem_loi_luan(ll))


@pytest.mark.parametrize("hong", ["han", "ma", "thuat_ngu", "rong", "nam_cau", "trung_cung"])
def test_kiem_bat_tang_1_sai(hong):
    ll = copy.deepcopy(_ll(GY, "DT-GY"))
    if hong == "han":
        ll["ket_qua"][0] += " 休门"
    elif hong == "ma":
        ll["ket_qua"][0] += " theo DT-GY-01"
    elif hong == "thuat_ngu":
        ll["ket_qua"][0] += " vì dụng thần ở Thiên Bồng"
    elif hong == "rong":
        ll["ket_qua"] = []
    elif hong == "trung_cung":
        ll["ket_qua"][0] += " ở Trung cung"
    else:
        ll["ket_qua"] = ["Câu."] * 5
    assert LL.kiem_loi_luan(ll)


@pytest.mark.parametrize("hong", ["bo_nguon", "ma_la", "loai_la", "mau_la", "viet"])
def test_kiem_bat_nguon_sai(hong):
    ll = copy.deepcopy(_ll(GY, "DT-GY"))
    sach = next(y for y in ll["vi_sao"] if y["loai"] in ("sach", "bo_tro", "thieu"))
    suy = next(y for y in ll["vi_sao"] if y["loai"] == "suy_luan")
    if hong == "bo_nguon":
        sach["nguon"] = {}
    elif hong == "ma_la":
        sach["ma"] = "DT-XX-99"
    elif hong == "loai_la":
        sach["loai"] = "khac"
    elif hong == "mau_la":
        suy["ma"] = suy["nguon"]["ma_quy_tac"] = "LL-ZZ-09"
    else:
        ll["nghieng_loi_viet"] = "x"
    assert LL.kiem_loi_luan(ll)


# ---------------------------------------------------------------- B1: đầu ra cũ không đổi

@pytest.mark.parametrize("muc", ["DT-GY", "DT-CH", "DT-ZK", "DT-KJ", "DT-BH"])
def test_bo_loi_luan_thi_dau_ra_cu_khong_doi(muc, monkeypatch):
    co = X.lap_luan_doan_json(GY, muc, vai_ta="主")
    monkeypatch.setattr(LL, "loi_luan", lambda *a, **k: None)
    khong = X.lap_luan_doan_json(GY, muc, vai_ta="主")
    assert khong["luan_doan"].pop("loi_luan") is None
    assert co["luan_doan"].pop("loi_luan")
    assert co == khong


# ---------------------------------------------------------------- B4: thế cung không lật câu sách

def _the_gia(diem, ten="bạn"):
    return [{"vai": "x", "ten": ten, "la_ta": ten in LL.TEN_TA, "diem": diem, "nghieng": "tot" if diem > 0 else "xau",
             "y": [], "dem": {"cat": max(diem, 0), "hung": max(-diem, 0), "vuong": 0, "suy": 0, "khong": 0}}]


@pytest.mark.parametrize("diem", [-9, 9])
def test_the_cung_khong_lat_cau_sach(diem, monkeypatch):
    goc = {(t, m): _ll(t, m, vai_ta="主")["nghieng"] for t in THOI_DIEM for m in ("DT-CH", "DT-QG", "DT-TC", "DT-GY")}
    monkeypatch.setattr(LL, "the_cung", lambda *a, **k: _the_gia(diem))
    moi = {(t, m): _ll(t, m, vai_ta="主")["nghieng"] for t, m in goc}
    assert moi == goc
    assert "chua_ro" in goc.values() and ({"tot", "xau"} & set(goc.values()))


def test_khong_cau_ap_toan_cat_cach_van_chua_ro(monkeypatch):
    monkeypatch.setattr(LL, "the_cung", lambda *a, **k: _the_gia(5))
    ll = _ll(GY, "DT-GY")
    assert ll["nghieng"] == "chua_ro"
    assert any("thuận lợi rõ" in s and "không phải lời đoán thành bại" in s for s in ll["ket_qua"])


def test_canh_bao_hung_nang_chi_cho_chinh_nguoi_hoi(monkeypatch):
    """Kiểm toán 09/12 điểm 7 + anh Dũng chốt 17/12/2026 (SD-4 câu 2 A): hoàn cảnh chung ngược chiều kết luận (tốt mà rất bất
    lợi) không lên tầng 1 — chỉ ở phần Vì sao; vai không phải "bạn" thì không có dòng hoàn cảnh ở tầng 1."""
    t, muc = CA["tot"]
    monkeypatch.setattr(LL, "the_cung", lambda *a, **k: _the_gia(LL.HUNG_NANG))
    ll = _ll(t, muc, vai_ta="主")
    assert ll["nghieng"] == "tot"
    assert not any("hoàn cảnh chung của bạn" in s.lower() for s in ll["ket_qua"])
    assert any(y["ma"] == "LL-TC-01" and y["loi"].startswith("Tóm lại phần của bạn: rất bất lợi") for y in ll["vi_sao"])
    monkeypatch.setattr(LL, "the_cung", lambda *a, **k: _the_gia(LL.HUNG_NANG, "kẻ trộm"))
    ll = _ll(t, muc, vai_ta="主")
    assert not any("Tuy vậy" in s or "Thế của" in s for s in ll["ket_qua"])


def test_the_cung_tinh_rieng_tung_vai():
    """Không cộng hai phe: mỗi vai chính một dòng gộp LL-TC-01; tổng của dòng = điểm riêng vai đó."""
    from kmdg.l5_dung_than import luan_doan_tu_thoi_diem
    from datetime import datetime
    kq, ld = luan_doan_tu_thoi_diem(datetime.fromisoformat(T3), "DT-HN", vai_ta="主")
    the = LL.the_cung(ld, MUC["DT-HN"], kq.trang_thai, kq.cach_cuc, kq.trang_thai.gio, kq.trang_thai.ngay)
    assert len(the) >= 2 and len({t["vai"] for t in the}) == len(the)
    for t in the:
        d = t["dem"]
        assert t["diem"] == d["cat"] - d["hung"] + d["vuong"] - d["suy"] - d["khong"]


class _L3:
    def __init__(self, phuc=(), phan=()):
        self.phuc_ngam, self.phan_ngam = frozenset(phuc), frozenset(phan)


class _L4:
    def __init__(self, ds):
        self.toan_ban = tuple(ds)


def test_gop_phuc_phan_ngam_khong_nuot_canh_bao():
    """Kiểm toán 09/12 điểm 8: chỉ Phục ngâm ở L3 thì cách L4 「返吟」 cả bàn vẫn phải hiện (lỗi cũ: nuốt mất)."""
    from kmdg.l4_cach_cuc import CachCuc
    phan = CachCuc("返吟", "hung", "L4-HC-23", None, "bàn")
    phuc = CachCuc("伏吟", "hung", "L4-HC-23", None, "bàn")
    cb = LL.canh_bao_toan_ban(_L3(phuc=("sao", "than", "mon")), _L4([phuc, phan]))
    loi = [s for s, _, _ in cb]
    assert len(loi) == 2 and "Phục ngâm" in loi[0] and "Phản ngâm" in loi[1]
    het_hl = CachCuc("五不遇时", "hung", "L4-HC-18", None, "bàn", hieu_luc=(("x", False),))
    assert LL.canh_bao_toan_ban(_L3(), _L4([het_hl])) == []


def test_moi_ma_giai_cuu_co_loi_thuong():
    """Mọi mã GC máy luận có thể sinh (giai_cuu chung 01–03 + giai_cuu của mục) có lời thường (không lọc im lặng)."""
    ma = {"L5-GC-01", "L5-GC-02", "L5-GC-03"} | {g[0] for m in MUC.values() for g in m.giai_cuu}
    assert ma <= set(LL.GIAI_CUU), ma - set(LL.GIAI_CUU)


def test_moi_cach_l4_co_ten_viet():
    """Tên cách L4 (cát / hung, cả cung và cả bàn) phải có bản Việt không còn chữ Hán (thế cung không bỏ qua im lặng)."""
    import inspect
    import re
    from kmdg import l4_cach_cuc
    from kmdg.ten_viet import HAN, viet
    ten = set(re.findall(r'"L4-(?:HC|CC)-\d+", "([^"]+)"', inspect.getsource(l4_cach_cuc)))
    assert len(ten) > 40
    assert not [t for t in ten if HAN.search(viet(t))]


# ---------------------------------------------------------------- B5: ca viết tay (đáp án viết trước khi chạy)

T1 = "2026-01-03T00:35:00+07:00"
T2 = "2026-01-04T03:35:00+07:00"
T3 = "2026-01-05T06:35:00+07:00"
# Bàn dò bằng máy 09/12/2026 (scratchpad tim_ca.py), đáp án viết tay theo nhãn câu + công thức trước khi khóa:
CA = {"tot": (T1, "DT-TJ"), "chua_chac": (T1, "DT-BT", "主", "DT-BT-02"), "dao": (T1, "DT-ZJ", "tot", "xau")}


def test_ca_08_12_cau_canh_cung_phia_tay():
    """Kế hoạch mục 0: người cần gặp (休门) và bạn (can giờ 丁) cùng ở cung 7 (Đoài, phía Tây); câu GY-01..03 hỏng chỉ vì
    sinh khắc / vượng suy; GY-04 (câu chính) cần hướng. Chưa nhập hướng → LL-KA-02b đứng đầu (kiểm toán 09/12 điểm 11), ý
    LL-KA-01 ở tầng 2; nhập hướng Tây Nam (cung 2, không có Hưu môn) → LL-KA-01 nêu phía Tây, không còn tạm thời."""
    ll = _ll(GY, "DT-GY")
    assert ll["nghieng"] == "chua_ro" and ll["tam_thoi"] is True
    assert ll["ket_qua"][0] == "Chưa đủ thông tin để kết luận; hãy chọn hướng liên quan."
    assert [c["khoa"] for c in ll["can_nhap_them"]] == ["huong"]
    assert any(y["ma"] == "LL-KA-01" and "phía Tây (Đoài)" in y["loi"] for y in ll["vi_sao"])
    assert any(y["loai"] == "thieu" and y["ma"] == "DT-GY-04" for y in ll["vi_sao"])
    co = _ll(GY, "DT-GY", huong=2)
    assert co["nghieng"] == "chua_ro" and co["tam_thoi"] is False
    assert co["ket_qua"][0] == ("Với các điều kiện đã xét, sách chưa có câu riêng cho trường hợp người cần gặp và bạn cùng "
                                "ở phía Tây (Đoài).")


def test_khong_chua_chac_tren_tang_1():
    """Câu chua_chac (mọi loại, kiểm toán 09/12 điểm 3): không vào tầng 1, không tính nghieng; tầng 2 có ghi 'chưa chắc'."""
    t, muc, vt, ma = CA["chua_chac"]
    ll = _ll(t, muc, vai_ta=vt)
    nghia = NHAN_CAU[ma][3][1:]
    assert not any(nghia in s for s in ll["ket_qua"])
    assert any(y["ma"] == ma and "chưa chắc" in y["loi"] for y in ll["vi_sao"])
    assert ma in CHUA_CHAC


def test_dao_chu_khach():
    """Câu lợi một phía: đổi phía ta thì tốt ↔ xấu (LL-PH-01); không chọn phía → xin nhập, tạm thời."""
    t, muc, a, b = CA["dao"]
    assert _ll(t, muc, vai_ta="主")["nghieng"] == a
    assert _ll(t, muc, vai_ta="客")["nghieng"] == b
    kc = _ll(t, muc)
    assert "vai_ta" in [c["khoa"] for c in kc["can_nhap_them"]] and kc["tam_thoi"] is True


def test_uu_tien_cau_thua_khong_vao_loi_luan():
    """DT-NB 05/01/2026 06:35: NB-02 thua NB-06 (L5-QU-15, 「落空亡者，必不能获」) → chỉ NB-06 (hung chính) quyết: xấu."""
    ll = _ll(T3, "DT-NB", vai_ta="主")
    assert ll["nghieng"] == "xau"
    assert ll["ket_qua"][0] == "Nghiêng về xấu: chắc chắn không bắt được."
    assert "DT-NB-02" not in {y["ma"] for y in ll["vi_sao"]}


def test_ket_hop_hai_cau_trai_nhau_la_lan():
    """DT-HN 05/01/2026 06:35: HN-01 (cát chính) và HN-02 (hung chính) cùng áp (cặp ket_hop L5-QU-16) → lẫn, nêu đủ hai bên."""
    ll = _ll(T3, "DT-HN", vai_ta="主")
    assert ll["nghieng"] == "lan"
    # anh Dũng chốt 17/12/2026 (SD-4 câu 1 A): câu thuận và câu nghịch cùng áp → nói thẳng chưa đủ căn cứ, hai câu ở Vì sao
    assert ll["ket_qua"][0] == ("Sách có câu nói thuận và câu nói nghịch cho lúc này — chưa đủ căn cứ để nói tốt hay xấu (các "
                                "câu ở phần Vì sao).")
    assert {"DT-HN-01", "DT-HN-02"} <= {y["ma"] for y in ll["vi_sao"] if y["loai"] == "sach"}


def test_giai_cuu_them_y_khong_doi_xau():
    """DT-BN 05/01/2026 06:35: BN-03 cát + BN-11 hung → lẫn; GC-05 áp → thêm câu hóa giải, mã nghieng không đổi."""
    ll = _ll(T3, "DT-BN", vai_ta="主")
    assert ll["nghieng"] == "lan"
    assert "Có cách hóa giải: có cách cứu, thoát được nạn." in ll["ket_qua"]
    # LL-3: câu "lánh về hướng đã chỉ" nay thay bằng phương sách chỉ (goi_y_huong phuong_sach), câu cũ chỉ còn ở tầng 2
    assert "Theo sách, hướng nên lánh nạn là phía Tây (Đoài)." in ll["ket_qua"]
    assert any(y["ma"] == "L5-GC-05" and y["loai"] == "sach" for y in ll["vi_sao"])


def test_phuc_ngam_canh_bao_toan_ban():
    """04/01/2026 03:35: cả bàn Phục ngâm (sao, thần, cửa) → một dòng cảnh báo (gộp L3-PP-01 với cách L4 cùng tên), không chấm
    vào thế cung; kèm Ngũ bất ngộ thời."""
    ll = _ll(T2, "DT-TJ", vai_ta="主")
    assert ll["canh_bao_toan_ban"] == [
        "Sao, thần và cửa của cả bàn đang nằm yên ở chỗ gốc (tên sách: Phục ngâm), sách xếp vào dấu hiệu xấu.",
        "Thời điểm này có dấu hiệu xấu chung: can giờ khắc can ngày (tên sách: giờ Ngũ bất ngộ), sách xếp vào dấu hiệu xấu "
        "cho cả bàn."]
    # SD-4 sau đọc thử (B): tên cách cổ rời lời, sang khóa ten_cach
    assert sum("Phục ngâm" in (y["ten_cach"] or "") for y in ll["vi_sao"]) == 1
    assert ("Lưu ý: sách xếp thời điểm này vào loại xấu chung cho mọi việc — đây là lời chung, câu riêng của việc ở trên vẫn "
            "là chính (chi tiết ở phần Vì sao).") in ll["ket_qua"]


def test_trung_tinh_ka00_va_trung_cung_ka03():
    """DT-TX 03/01/2026 00:35: chỉ TX-01 (trung, chính) áp → LL-KA-00. DT-ZL cùng bàn: vai 庚 ở cung 5 → LL-KA-03."""
    ll = _ll(T1, "DT-TX", vai_ta="主")
    assert ll["nghieng"] == "chua_ro"
    assert ll["ket_qua"][0] == "Sách ghi: thai là con trai (chỉ mô tả sự việc, không kết luận tốt hay xấu)."
    zl = _ll(T1, "DT-ZL", vai_ta="主")
    assert any(y["ma"] == "LL-KA-03" and y["ten_cach"] == "Trung cung" for y in zl["vi_sao"])   # SD-4 sau đọc thử (B)


def test_ka02c_con_cau_may_chua_kiem():
    """DT-WV 03/01/2026 00:35: không câu chính nào áp, còn 2 câu chính sách chưa định nghĩa đủ (ChuaHoTro) → LL-KA-02c
    (kiểm toán 09/12 điểm 10: không nói "không rơi vào điều kiện nào" rồi lại "còn N điều chưa xét")."""
    ll = _ll(T1, "DT-WV", vai_ta="主")
    assert ll["nghieng"] == "chua_ro" and ll["tam_thoi"] is True
    # 11/12/2026 (V30 theo chữ sách): DT-WV ghi 「年命日干」 → chưa nhập ngày sinh thì thiếu đầu vào, xếp trước LL-KA-02c (quy ước kiểm
    # toán 09/12 điểm 11); 2 câu máy chưa kiểm vẫn ở tầng 2.
    # 19/12/2026 (sau lô kiểm mù 23 điểm, DOI_CHIEU.md nhóm 2): lý do chưa xét chỉ thiếu ngày sinh → chỉ xin ngày sinh
    assert ll["ket_qua"][0] == "Chưa đủ thông tin để kết luận; hãy nhập ngày sinh của người trong việc."
    assert sum(y["loai"] == "thieu" and "máy chưa xét được" in y["loi"] for y in ll["vi_sao"]) == 2


def test_dao_phia_noi_ro():
    t, muc, _, _ = CA["dao"]
    ll = _ll(t, muc, vai_ta="客")
    assert ll["ket_qua"][0] == ("Nghiêng về xấu: bên chủ không tốn binh đao mà chiếm được thành đất — bạn ở bên kia nên điều "
                                "này bất lợi cho bạn.")

# -*- coding: utf-8 -*-
"""Việt hóa đầu ra JSON (ke-hoach/KE_HOACH_VIET_HOA_JSON.md, anh Dũng duyệt 07/12/2026).

T1 trường cũ không đổi (bỏ khóa _viet thì bằng đầu ra gốc); T2/T3 mọi trường _viet trên ma trận ca không còn chữ Hán, mọi
hằng chuỗi trong mã có bản Việt đủ; ca cố ý thiếu (xóa một mục bảng) phải trượt; T4 trường mã không có _viet, JSON đọc lại được.
"""
import ast
import json
import re
from pathlib import Path

import pytest

from kmdg import ten_viet as TV
from kmdg import xuat_json as X

T = "2026-11-13T09:30:00+07:00"
GOC = Path(__file__).resolve().parents[1] / "kmdg"


def bo_viet(x):
    if isinstance(x, dict):
        return {k: bo_viet(v) for k, v in x.items() if not (isinstance(k, str) and (k.endswith("_viet")))}
    if isinstance(x, list):
        return [bo_viet(v) for v in x]
    return x


def _gia_tri(v):
    """Mọi chuỗi giá trị (không lấy khóa) trong v."""
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for e in v.values():
            yield from _gia_tri(e)
    elif isinstance(v, list):
        for e in v:
            yield from _gia_tri(e)


def con_han(x, ra=None):
    """Khúc Hán còn trong giá trị các trường _viet / _khoa_viet (khóa là chữ Hán gốc, được phép)."""
    ra = set() if ra is None else ra
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(k, str) and k.endswith("_viet"):
                for s in _gia_tri(v):
                    ra.update(TV.KHUC.findall(s))
            else:
                con_han(v, ra)
    elif isinstance(x, list):
        for v in x:
            con_han(v, ra)
    return ra


def mau():
    """Ca mẫu nhỏ, đủ ba hệ, có lời câu."""
    return [
        X.lap_ban_json(T, "phi_ban"),
        X.lap_ban_json(T, "chuyen_ban"),
        X.lap_ban_minh_phap_json(T, None, None, "甲辰", 3, "用"),
        X.lap_luan_doan_json(T, "DT-QC", nien_menh="乙巳"),
        X.lap_luan_doan_muc_chuyen_ban_json(T, "DB-QT", "甲辰"),
        X.lap_luan_doan_muc_minh_phap_json(T, "MP-QC" if "MP-QC" in {m["ma"] for m in X.muc_minh_phap_json()}
                                           else X.muc_minh_phap_json()[0]["ma"], None, None, "甲辰", 2),
        X.danh_muc_json(False),
    ]


@pytest.fixture(scope="module")
def cac_mau():
    return mau()


def test_t1_truong_cu_giu_nguyen():
    goc = X.lap_ban_json.__wrapped__(T, "phi_ban")
    assert bo_viet(X.lap_ban_json(T, "phi_ban")) == goc
    goc = X.lap_luan_doan_muc_chuyen_ban_json.__wrapped__(T, "DB-QT", "甲辰")
    assert bo_viet(X.lap_luan_doan_muc_chuyen_ban_json(T, "DB-QT", "甲辰")) == goc


def test_o_ban_dung_bang_loai():
    o = X.lap_ban_json(T, "phi_ban")["ban"]["o"]
    for c in o.values():
        assert c["thien_sao_viet"] == TV.SAO_VIET[c["thien_sao"]]
        assert c["mon_viet"] == TV.MON_VIET[c["mon"]]
        assert c["thien_than_viet"] == TV.THAN_VIET[c["thien_than"]]
        assert c["dia_can_viet"] == TV.CAN_VIET[c["dia_can"]]
    assert o["1"]["ten_cung_viet"] == "Khảm"


def test_t4_ma_khong_dich_va_doc_lai(cac_mau):
    def di(x):
        if isinstance(x, dict):
            for k in TV.KHOA_MA:
                assert k + "_viet" not in x
            for v in x.values():
                di(v)
        elif isinstance(x, list):
            for v in x:
                di(v)
    for m in cac_mau:
        di(m)
        assert json.loads(json.dumps(m, ensure_ascii=False)) == m


def test_khoa_han_co_ban_viet():
    m = next(x for x in X.muc_chuyen_ban_json() if any(TV.co_han(k) for k in x["vai_chon"]))
    assert set(m["vai_chon_khoa_viet"]) == {k for k in m["vai_chon"] if TV.co_han(k)}
    assert not any(k.endswith("_viet") for k in m["vai_chon"])  # không chèn khóa giả vào bảng vai
    assert set(m["vai_chon_viet"]) == set(m["vai_chon"])  # bản Việt của giá trị, cùng khóa
    o = X.lap_ban_json(T, "phi_ban")["ban"]["o"]
    assert set(o) == {str(c) for c in range(1, 10)}  # bảng theo cung không có "1_viet"


def test_tu_dien_viet_trong_danh_muc():
    td = X.danh_muc_json(False)["tu_dien_viet"]
    assert td["nhan"] == "dịch máy, chưa hiệu đính"
    assert len(td["sao"]) == 9 and len(td["mon"]) == 9 and td["tiet_khi"]["立冬"] == "Lập Đông"


def test_bang_khong_rong_khong_con_han():
    from kmdg.viet_bang import BANG
    assert len(BANG) > 5000
    xau = [k for k, v in BANG.items() if not v.strip() or TV.HAN.search(v)]
    assert not xau, xau[:10]


def test_bang_khong_con_chinh_ta_sai():
    """比和 dự án viết "tỷ hòa" (lỗi "tỵ hòa" kiểm độc lập 07/12 tìm ra): bảng lô, lớp 1 không còn cách viết sai; ca cố ý sai bị bắt."""
    import sys
    sys.path.insert(0, str(GOC.parent / "cong_cu"))
    import viet_hoa

    def sai(b):
        return [k for k, v in b.items() if any(s in v for s in TV.CHINH_TA)]
    assert not sai(TV.bang())
    assert sai({"比和": "tỵ hòa"})  # ca cố ý sai
    assert viet_hoa.chuan_chinh_ta("môn cung tỵ hòa") == "môn cung tỷ hòa"


def test_t2_t3_mau_khong_con_han(cac_mau):
    sot = set()
    for m in cac_mau:
        con_han(m, sot)
    assert not sot, sorted(sot)[:20]


def test_ca_co_y_thieu_phai_truot(cac_mau):
    """Xóa khỏi bảng một câu kết luận đang có trong mẫu → phải còn chữ Hán (phép kiểm biết trượt)."""
    m = cac_mau[4]  # mục Dương Bàn: có lời câu
    loi = next(c["loi"] for c in m["muc"]["cau"] if len(TV.HAN.findall(c["loi"])) >= 6)
    b = dict(TV.bang())
    for k in TV.KHUC.findall(loi):
        b.pop(k, None)
        for p in re.split(r"[，。；：、！？“”…·（）]", k):
            b.pop(p, None)
    # bỏ cả mọi mục con để khớp dài nhất không ghép lại được
    for k in [k for k in b if k in loi and len(k) >= 2]:
        b.pop(k)
    try:
        TV.dat_lai_bang(b)
        assert TV.HAN.search(TV.viet(loi))
    finally:
        TV.dat_lai_bang(None)
    assert not TV.HAN.search(TV.viet(loi))


def _chuoi_ghep_luc_chay() -> list:
    """Chuỗi Hán ghép lúc chạy từ bảng (chỉ lộ khi bàn chạm đúng ô nên ma trận ca có thể sót): KD-07 Minh Pháp (môn – cung
    和义 / 迫制 / cả hai) và lời 遍干 L4 Minh Pháp. Lỗi lặp lần 2 (07/12 「不仅不得财…」, 08/12 「和义：文书音讯…」 ghi vào
    bao-cao/viet-hoa/khuc_thieu.json) → chặn bằng cách liệt kê đủ."""
    from kmdg import l5_minh_phap as M
    from kmdg.l4_minh_phap_bang import BIEN_CAN
    ra = []
    for h, b in M.MON_TXL.values():
        ra += [h, b, f"和义：{h}；迫制：{b}"]
    for _ten, h, b, _tc, _tr in BIEN_CAN.values():
        ra += [h, b, f"门宫和义: {h}; 门宫迫制: {b}"]
    return [s for s in ra if s]


def test_chuoi_ghep_luc_chay_du_ban_dich():
    sot = [s for s in _chuoi_ghep_luc_chay() if TV.HAN.search(TV.viet(s))]
    assert not sot, f"thêm bản dịch vào lo/viet-hoa/sua_tay.json rồi chạy `viet_hoa.py nhap`: {sot[:5]}"


def test_chuoi_ghep_luc_chay_ca_co_y_thieu_phai_truot():
    s = "和义：文书音讯，礼聘喜美；迫制：功名不遂，文书之忧"
    assert s in _chuoi_ghep_luc_chay()
    b = {k: v for k, v in TV.bang().items() if not (k in s and len(k) >= 2)}
    try:
        TV.dat_lai_bang(b)
        assert TV.HAN.search(TV.viet(s))
    finally:
        TV.dat_lai_bang(None)


def _muc_trang_thai(x, ra=None):
    """Mọi mục trạng thái L3 (có `ten` và nguồn mã L3…) trong x."""
    ra = [] if ra is None else ra
    if isinstance(x, dict):
        if "ten" in x and str((x.get("nguon") or {}).get("ma_quy_tac", "")).startswith("L3"):
            ra.append(x)
        for v in x.values():
            _muc_trang_thai(v, ra)
    elif isinstance(x, list):
        for v in x:
            _muc_trang_thai(v, ra)
    return ra


def _sai_nhan_trang_thai(mau):
    """Mục trạng thái vượng suy / sinh cung mà bản Việt lại là tên cửa ("Hưu môn", "Tử môn", "cung Sinh môn")."""
    return [(m["ten"], m.get("ten_viet")) for x in mau for m in _muc_trang_thai(x)
            if m["ten"] in TV.TEN_TRANG_THAI_VIET and m.get("ten_viet") != TV.TEN_TRANG_THAI_VIET[m["ten"]]]


def test_nhan_trang_thai_khong_dich_thanh_ten_cua():
    """Lỗi anh Dũng thấy 08/12/2026: trạng thái 休 hiện "Hưu môn", 生宫 hiện "cung Sinh môn". Bàn 08/12/2026 17:45
    (cung 7 có can Đinh ở thế 休, cung 1 có can Tân 生宫) + mẫu ba hệ."""
    mau = [X.lap_ban_json("2026-12-08T17:45:00+07:00", "phi_ban"), X.lap_ban_json(T, "chuyen_ban"),
           X.lap_ban_minh_phap_json(T, None, None, "甲辰", 3, "用")]
    ten = {m["ten"] for x in mau for m in _muc_trang_thai(x)}
    assert {"休", "生宫"} <= ten  # mẫu phải chạm hai tên đã sai
    assert not _sai_nhan_trang_thai(mau)
    # ca cố ý sai: bỏ bảng trạng thái → nhãn rơi về bảng chung (Hưu môn…) → phép kiểm phải bắt
    bang_cu = dict(TV.TEN_TRANG_THAI_VIET)
    try:
        TV.TEN_TRANG_THAI_VIET.clear()
        tho = [X.lap_ban_json("2026-12-08T17:45:00+07:00", "phi_ban")]
    finally:
        TV.TEN_TRANG_THAI_VIET.update(bang_cu)
    assert _sai_nhan_trang_thai(tho)


@pytest.mark.slow
def test_t3_moi_hang_chuoi_trong_ma_co_ban_viet():
    """Mọi hằng chuỗi có chữ Hán trong kmdg (trừ docstring, bảng dịch) dịch hết — câu hiếm ma trận chưa chạm cũng có bản Việt."""
    sot = {}
    for p in sorted(GOC.rglob("*.py")):
        if p.name in ("viet_bang.py", "ten_viet.py", "huong_dan.py"):
            # huong_dan.py: lời đã là tiếng Việt; chữ Hán chỉ ở nhãn gốc `han` và `khoa_tra` (test_huong_dan.py khóa điều này)
            continue
        cay = ast.parse(p.read_text(encoding="utf-8"))
        doc = {id(n.body[0].value) for n in ast.walk(cay)
               if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)
               and isinstance(getattr(n.body[0], "value", None), ast.Constant)}
        for n in ast.walk(cay):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc and TV.co_han(n.value):
                v = TV.viet(n.value)
                if TV.HAN.search(v):
                    sot.setdefault(p.name, []).append(n.value[:60])
    assert not sot, {k: v[:3] for k, v in sot.items()}


@pytest.mark.slow
def test_t2_ma_tran_ca_khong_con_han():
    import sys
    sys.path.insert(0, str(GOC.parent / "cong_cu"))
    import viet_hoa
    assert viet_hoa.quet(False) == 0

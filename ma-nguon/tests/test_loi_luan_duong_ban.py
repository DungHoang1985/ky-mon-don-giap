# -*- coding: utf-8 -*-
"""LL-5 Dương Bàn: lời luận + gợi ý hướng (kmdg/loi_luan_duong_ban.py). Tiêu chí bao-cao/luot-ll5/TIEU_CHI.md (E1–E13).
Ca viết tay đáp án trước khi chạy (H1–H6) lấy từ ví dụ tác giả TKCM chương 7 (bao-cao/luot-4b-duong-ban/
vi_du_tac_gia_xuat_hanh.md). Mỗi phép kiểm mới có ca cố ý sai phải trượt."""
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from conftest import DU_LIEU, doc_csv

from kmdg import l5_duong_ban_dung_than as D
from kmdg import loi_luan_duong_ban as LDB
from kmdg import xuat_json as X
from kmdg.duong_ban import luan_doan_theo_muc
from kmdg.goi_y_huong import kiem_goi_y_huong
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l5_duong_ban_yeu_to import NguCanhDB
from kmdg.loi_luan import CAU_PHU_NHE, kiem_loi_luan
from kmdg.nhan_cau_bang import CHE_DO_HUONG, NHAN_CAU

VD = {r["ma"]: r for r in doc_csv("TKCM_ban_vi_du.csv", DU_LIEU)}
T = "2026-12-08T17:45:00+07:00"
TZ = timezone(timedelta(hours=7))


def nc_vd(ma: str, **kw) -> NguCanhDB:
    r = VD[ma]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"], **kw)


def huong(ldm, p: int) -> dict:
    return next(h for h in ldm.goi_y_huong["huong"] if h["cung"] == p)


def ma_ly_do(h) -> list:
    return [y["ma"] for y in h["ly_do"]]


# ---------- E3: ca viết tay đáp án trước (TIEU_CHI.md, ví dụ tác giả TKCM chương 7) ----------
def test_h1_tkcm056_nam_nen_tranh():
    """TKCM-056 (tr.pdf 294) 「离宫亦逢空亡，不吉」: hướng Nam (9) nên tránh vì câu sách L5D-CX-06; chọn Nam → nghiêng xấu."""
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-CX", {"方": ("cung:9",)})
    h = huong(ldm, 9)
    assert h["xep"] == "tranh" and h["theo"] == "sach" and "L5D-CX-06" in ma_ly_do(h)
    assert ldm.loi_luan["nghieng"] == "xau"
    assert any(s.startswith("Hướng bạn chọn, Nam (Ly), nên tránh") for s in ldm.loi_luan["ket_qua"])
    # chưa nhập năm sinh: câu CX-07 (日干 hoặc 年命 ở chính hướng đi) không xét được → xin năm sinh, loại Cần nhập
    assert "nien_menh" in {c["khoa"] for c in ldm.loi_luan["can_nhap_them"]}
    assert any(y["ma"] == "L5D-CX-07" and y["loai"] == "thieu" and "năm sinh" in y["loi"] for y in ldm.loi_luan["vi_sao"])
    co_nm, _ = luan_doan_theo_muc(nc_vd("TKCM-056", nam_menh="甲子"), "DB-CX", {"方": ("cung:9",)})
    assert "nien_menh" not in {c["khoa"] for c in co_nm.loi_luan["can_nhap_them"]}


def test_h2_tkcm057_nguoi_khac_di():
    """TKCM-057 (tr.pdf 296) người khác đi (本人 = 月干), đường về Tây Nam (2) 「正逢空亡之地」: hướng 2 nên tránh; tên người
    đi không phải "bạn". Ca cố ý sai: bỏ bảng tên theo phương án chọn → tên thành "bạn"."""
    vc = {"方": ("cung:2",), "本人": ("月干",)}
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-057"), "DB-CX", vc)
    assert huong(ldm, 2)["xep"] == "tranh" and "L5D-CX-06" in ma_ly_do(huong(ldm, 2))
    s = json.dumps(ldm.loi_luan, ensure_ascii=False)
    assert "người đi xa (người khác, không phải bạn)" in s and "Phần của bạn" not in s
    assert LDB.ten_vai(D.MUC["DB-CX"], ldm.vai, "本人") != "bạn"
    assert LDB.ten_vai(D.MUC["DB-CX"], D.vai_cua(D.MUC["DB-CX"]), "本人") == "bạn"   # mặc định 日干 = chính người hỏi


def test_h2_ca_co_y_sai(monkeypatch):
    monkeypatch.setattr(LDB, "TEN_VAI_CHON", {})
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-057"), "DB-CX", {"方": ("cung:2",), "本人": ("月干",)})
    assert "Phần của bạn" in json.dumps(ldm.loi_luan, ensure_ascii=False)


def test_h3_tkcm060_khong_tu_ket_tot_hay_xau():
    """TKCM-060 (tr.pdf 303) tác giả 「出行顺利安全」 bằng lý lẽ không khớp câu CX nào: máy không tự kết tốt, không xếp xấu —
    hướng Tây Bắc (6) `chua_ro` (sách không có lời riêng)."""
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-060"), "DB-CX", {"方": ("cung:6",)})
    assert huong(ldm, 6)["xep"] == "chua_ro"
    assert ldm.loi_luan["nghieng"] == "chua_ro"
    assert any("sách không có lời riêng" in s for s in ldm.loi_luan["ket_qua"])


def test_h4_tkcm058_lech_co_ten():
    """Lệch có tên (như test 4b LECH_VD): TKCM-058 phương 6 là mộ của 日干 乙 → CX-06 áp → máy xếp `tranh`; tác giả cân thêm
    vượng tướng + cửa tốt nên kết 「安全顺利」. Máy giữ câu sách. Câu thôi áp thì xem lại lệch này."""
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-058"), "DB-CX", {"方": ("cung:6",)})
    assert huong(ldm, 6)["xep"] == "tranh" and "L5D-CX-06" in ma_ly_do(huong(ldm, 6))


def test_h5_viec_khong_chon_huong():
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-JB")
    assert ldm.goi_y_huong is None and 1 <= len(ldm.loi_luan["ket_qua"]) <= 4


def test_h6_chua_chon_huong_xin_nhap():
    """DB-CX chưa chọn hướng: câu theo hướng ở tầng 2 loại `thieu`, xin nhập hướng, kết luận tạm; vẫn chấm đủ 8 hướng."""
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-CX")
    ll = ldm.loi_luan
    assert {"huong"} <= {c["khoa"] for c in ll["can_nhap_them"]} and ll["tam_thoi"] is True
    assert any(y["loai"] == "thieu" and y["ma"] == "L5D-CX-06" for y in ll["vi_sao"])
    assert [h["cung"] for h in ldm.goi_y_huong["huong"]] == [1, 2, 3, 4, 6, 7, 8, 9]


# ---------- E1: kết quả cũ không đổi; tắt gợi ý hướng ----------
@pytest.mark.parametrize("muc, vc", [("DB-CX", {"方": ("cung:9",)}), ("DB-HT", None), ("DB-QT", None)])
def test_e1_luan_doan_cu_khong_doi(muc, vc):
    nc = nc_vd("TKCM-056")
    goc = D.luan_doan_muc(nc_vd("TKCM-056"), muc, vc)
    ldm, _ = luan_doan_theo_muc(nc, muc, vc)
    assert replace(ldm, loi_luan=None, goi_y_huong=None) == goc
    tat, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), muc, vc, goi_y_huong=False)
    assert tat.goi_y_huong is None and tat.loi_luan is not None


def test_e1_json_khoi_cu_khong_doi():
    """Khối luan_doan JSON = L5 khung cũ + đúng hai khóa mới; khối muc không có khóa mới."""
    j = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T, muc="DB-CX")
    t = datetime(2026, 12, 8, 17, 45, tzinfo=TZ)
    from kmdg.duong_ban import luan_doan_muc_tu_thoi_diem
    from kmdg.bien_the import ThamSo
    _, ldm, ld = luan_doan_muc_tu_thoi_diem(t, "DB-CX", tham_so=ThamSo())
    cu = json.loads(json.dumps(X.luan_doan_chuyen_ban_json(ld), ensure_ascii=False))
    moi = _bo_viet(j["luan_doan"])
    assert set(moi) - set(cu) == {"loi_luan", "goi_y_huong"}
    assert {k: v for k, v in moi.items() if k in cu} == cu
    assert "loi_luan" not in j["muc"] and "goi_y_huong" not in j["muc"]


def _bo_viet(x):
    """Bỏ mọi khóa `_viet` (Việt hóa thêm lúc xuất) để so với khối gốc."""
    if isinstance(x, dict):
        return {k: _bo_viet(v) for k, v in x.items() if not k.endswith("_viet")}
    if isinstance(x, list):
        return [_bo_viet(v) for v in x]
    return x


def test_dau_vao_sai_bao_loi():
    for kw in ({"vai_ta": "ta"}, {"goi_y_huong": 1}):
        with pytest.raises(ValueError):
            X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=T, muc="DB-TJ", **kw)
        with pytest.raises(ValueError):
            luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-TJ", **kw)


# ---------- E4: thế cung không lật câu sách; câu phương tiện không quyết nghiêng ----------
def _nghieng_oracle(ldm, vai_ta) -> str:
    """Bản tính độc lập của mã nghiêng từ nhãn câu (kế hoạch mục 3.2), không qua lõi lời luận."""
    nhom = {"chinh": set(), "phu": set()}
    for c in ldm.cau:
        if c.trang_thai != "ap" or c.ma in LDB.CAU_PHUONG_TIEN:
            continue
        tc, ph, md, _ = NHAN_CAU[c.ma]
        if c.ma in CAU_PHU_NHE and md == "phu":   # câu phụ mức nhẹ không quyết nghiêng (E-e câu 6 A, 17/12/2026)
            continue
        if any(nl[0] == "L5D-HT-12" and nl[2] == "ap" for nl in c.ngoai_le):   # 「但…则不碍事」: câu ghép, nhãn tốt
            tc, ph, md = "cat", "chung", "chinh"
        if tc in ("trung", "ung_ky"):
            continue
        if ph != "chung" and tc in ("cat", "hung"):
            if vai_ta is None:
                continue
            if (ph == "chu") != (vai_ta == "主"):
                tc = {"cat": "hung", "hung": "cat"}[tc]
        elif ph != "chung" and vai_ta is None:
            continue
        nhom[md].add(tc)
    s = nhom["chinh"] or nhom["phu"]
    if "hon_hop" in s or {"cat", "hung"} <= s:
        return "lan"
    return "tot" if s == {"cat"} else "xau" if s == {"hung"} else "chua_ro"


MAU_BAN = [k for k in sorted(VD)][::9]


@pytest.mark.parametrize("ban", MAU_BAN)
def test_e4_nghieng_chi_theo_cau_sach(ban):
    """Mã nghiêng = bản tính độc lập từ nhãn câu (thế cung, cảnh báo toàn bàn, gợi ý hướng không đổi nghiêng)."""
    for ma in D.MUC:
        for vt in (None, "主") if ma in ("DB-TJ", "DB-JS") else (None,):
            ldm, _ = luan_doan_theo_muc(nc_vd(ban), ma, vai_ta=vt)
            assert ldm.loi_luan["nghieng"] == _nghieng_oracle(ldm, vt), (ban, ma, vt)


def _ca_phuong_tien():
    """Bàn ví dụ có câu xe / thuyền áp mà không câu chính nào khác áp (DB-CX)."""
    for ban in sorted(VD):
        ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-CX")
        ap = [c.ma for c in ldm.cau if c.trang_thai == "ap"]
        if set(ap) & LDB.CAU_PHUONG_TIEN and not [m for m in ap if NHAN_CAU[m][2] == "chinh"]:
            return ban
    raise AssertionError("không có bàn mẫu")


def test_e4_cau_xe_thuyen_khong_quyet_nghieng():
    """Câu 「(乘车)」 「(乘船)」 chỉ đọc khi đi xe / thuyền: không vào nghiêng, tầng 1 có câu lưu ý riêng.
    Ca cố ý sai: tính như câu thường → nghiêng xấu."""
    ban = _ca_phuong_tien()
    ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-CX")
    assert ldm.loi_luan["nghieng"] != "xau"
    assert any(s.startswith("Lưu ý khi đi xe hoặc đi thuyền:") for s in ldm.loi_luan["ket_qua"]) or \
        len(ldm.loi_luan["ket_qua"]) == 4


def test_e4_cau_xe_thuyen_ca_co_y_sai(monkeypatch):
    ban = _ca_phuong_tien()
    monkeypatch.setattr(LDB, "CAU_PHUONG_TIEN", frozenset())
    ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-CX")
    assert ldm.loi_luan["nghieng"] == "xau"


def test_e4_the_cung_khong_lat(monkeypatch):
    """Ép thế cung vai rất xấu (−9) trên ca nghiêng tốt: nghiêng vẫn tốt, tầng 1 chỉ thêm vế thận trọng nếu vai là người hỏi."""
    nc = nc_vd("TKCM-056")
    for ma in D.MUC:
        ldm, _ = luan_doan_theo_muc(nc, ma)
        if ldm.loi_luan["nghieng"] == "tot":
            break
    else:
        pytest.skip("không có mục nghiêng tốt trên bàn mẫu")
    goc = LDB.the_mot_cung_db
    monkeypatch.setattr(LDB, "the_mot_cung_db", lambda nc_, p, noi: (-9, goc(nc_, p, noi)[1], goc(nc_, p, noi)[2]))
    ldm2, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), ma)
    assert ldm2.loi_luan["nghieng"] == "tot"


# ---------- E2: quét toàn danh mục ----------
def _quet(ma, t, vc=None, vt=None):
    j = X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc=ma, vai_chon=vc, vai_ta=vt)["luan_doan"]
    return kiem_loi_luan(j["loi_luan"]) + kiem_goi_y_huong(j["goi_y_huong"], CHE_DO_HUONG.get(ma, "khong")), j


@pytest.mark.parametrize("ma", list(D.MUC))
def test_e2_quet_moi_muc(ma):
    m = D.MUC[ma]
    for t in (T, "2025-03-14T09:10:00+07:00", "2024-07-02T23:30:00+07:00"):
        for vc in [None] + ([{"方": ["cung:7"]}] if "方" in m.vai else []):
            for vt in [None] + (["客"] if ma in ("DB-TJ", "DB-JS") else []):
                loi, _ = _quet(ma, t, vc, vt)
                assert loi == [], (ma, t, vc, vt, loi[:3])


def test_e2_ca_co_y_sai_chuoi_may():
    """Bộ kiểm bắt chuỗi máy / chữ Hán / nguồn rỗng chèn vào lời luận Dương Bàn."""
    _, j = _quet("DB-CX", T)
    ll = j["loi_luan"]
    assert kiem_loi_luan(ll) == []
    for sua in (lambda x: x["ket_qua"].__setitem__(0, "mon:休 ở cung 7"),
                lambda x: x["vi_sao"][0].__setitem__("loi", "出行 bất lợi"),
                lambda x: x["vi_sao"][0].__setitem__("nguon", {})):
        hong = json.loads(json.dumps(ll))
        sua(hong)
        assert kiem_loi_luan(hong)


# ---------- E5: danh mục ----------
def test_e5_danh_muc_che_do_va_can_nhap():
    dm = {m["ma"]: m for m in X.muc_chuyen_ban_json()}
    assert {ma for ma, m in dm.items() if m["can_nhap_huong"]} == {"DB-CX", "DB-DK"}
    assert {ma for ma, m in dm.items() if m["can_nhap_vai_ta"]} == {"DB-TJ", "DB-JS"}
    assert all(m["che_do_huong"] == CHE_DO_HUONG[ma] for ma, m in dm.items())


# ---------- gợi ý hướng: phép xuất hành TKCM, chặn, phương sách ----------
def test_phep_xuat_hanh_la_cau_tkcm():
    """Việc `xuat_hanh` (DB-KS): mọi lý do sách của hướng là câu TKCM 出行 L5D-CX-01…07 (không mượn DT-CH của CQ)."""
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-KS")
    gy = ldm.goi_y_huong
    assert gy["che_do"] == "xuat_hanh"
    for h in gy["huong"]:
        for y in h["ly_do"]:
            assert not y["ma"].startswith("DT-")
            if y["loai"] == "sach":
                assert y["ma"] in LDB.CAU_XUAT_HANH, y
        if h["xep"] == "chua_ro":
            assert "LL-HG-06" in ma_ly_do(h)


def test_phep_xuat_hanh_khop_chay_lai_muc_cx():
    """Bản tính độc lập: hướng p của việc xuat_hanh có lý do sách = đúng các câu CX-01…07 áp khi chạy lại mục DB-CX với 方 = p."""
    nc = nc_vd("TKCM-057")
    ldm, _ = luan_doan_theo_muc(nc, "DB-GZ")
    for h in ldm.goi_y_huong["huong"]:
        cx = D.luan_doan_muc(nc_vd("TKCM-057"), "DB-CX", {"方": (f"cung:{h['cung']}",)})
        ap = {c.ma for c in cx.cau if c.trang_thai == "ap" and c.ma in LDB.CAU_XUAT_HANH}
        assert {y["ma"] for y in h["ly_do"] if y["loai"] == "sach"} == ap, h["cung"]


def test_chan_ha_bac():
    """Hướng `nen` không được còn Không vong theo giờ / Môn bức / cách xấu (LL-HG-03): quét bàn ví dụ.
    Ca cố ý sai: tắt chặn → có hướng nen phạm."""
    def pham(ban, ma="DB-KS"):
        nc = nc_vd(ban)
        ldm, _ = luan_doan_theo_muc(nc, ma)
        return [h["cung"] for h in ldm.goi_y_huong["huong"] if h["xep"] == "nen" and LDB.ly_do_chan_db(nc, h["cung"])[0]]
    bans = sorted(VD)[::4]
    assert all(pham(b) == [] for b in bans)
    goc = LDB.ly_do_chan_db
    try:
        LDB.ly_do_chan_db = lambda nc, p: ([], set())
        bi = [b for b in bans if any(goc(nc_vd(b), h["cung"])[0] for h in
                                     luan_doan_theo_muc(nc_vd(b), "DB-KS")[0].goi_y_huong["huong"] if h["xep"] == "nen")]
    finally:
        LDB.ly_do_chan_db = goc
    assert bi, "ca cố ý sai phải có hướng nen phạm"


def test_phuong_sach_db_xs_doi_xung():
    """DB-XS: câu L5D-XS-01 áp → hướng đối xung cung 用神; 六合 / 用神 / 杜门 báo phương theo cung."""
    for ban in sorted(VD):
        ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-XS")
        if any(c.ma == "L5D-XS-01" and c.trang_thai == "ap" for c in ldm.cau):
            break
    else:
        pytest.skip("không có bàn ví dụ áp XS-01")
    ps = ldm.goi_y_huong["phuong_sach"]
    dx = {e["cung"] for e in ps if e["ma"] == "L5D-XS-01"}
    assert dx == {10 - v.cung for v in ldm.vi_tri["用神"]}
    assert {e["cung"] for e in ps if e["chu_de"].startswith("Hướng người đi lạc lúc")} == {v.cung for v in ldm.vi_tri["六合"]}
    assert any(s.startswith("Theo sách,") for s in ldm.loi_luan["ket_qua"])


def test_la_ta():
    assert LDB.la_ta("bạn") and LDB.la_ta("bạn (thí sinh)") and LDB.la_ta("người đi vay (bạn)")
    assert not LDB.la_ta("bạn hùn vốn") and not LDB.la_ta("anh em, bạn bè") and not LDB.la_ta("phe bạn")


def test_ngoai_le_ht12_khong_la_hoa_giai():
    """Lời 「但…则不碍事」 (L5D-HT-12) áp: câu chính HT-11 (thai nhi nguy) không vào nghiêng xấu; câu ghép nói cả hai vế, loại
    Sách, mã HT-12; không dùng "Có cách hóa giải" (kiểm toán LL-5 điểm 11). Ca cố ý sai: bỏ bảng ngoại lệ → HT-11 tính xấu."""
    for ban in sorted(VD):
        ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-HT")
        c = next(x for x in ldm.cau if x.ma == "L5D-HT-11")
        if c.trang_thai == "ap" and c.ngoai_le[0][2] == "ap":
            break
    else:
        pytest.skip("không có bàn ví dụ áp HT-11 + HT-12")
    s = json.dumps(ldm.loi_luan, ensure_ascii=False)
    assert "hóa giải" not in s and "không đáng ngại" in s
    assert any(y["ma"] == "L5D-HT-12" and y["loai"] == "sach" for y in ldm.loi_luan["vi_sao"])
    assert not any(y["ma"] == "L5D-HT-11" for y in ldm.loi_luan["vi_sao"])


def test_ngoai_le_ht12_ca_co_y_sai(monkeypatch):
    for ban in sorted(VD):
        ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-HT")
        c = next(x for x in ldm.cau if x.ma == "L5D-HT-11")
        if c.trang_thai == "ap" and c.ngoai_le[0][2] == "ap":
            break
    else:
        pytest.skip("không có bàn ví dụ")
    monkeypatch.setattr(LDB, "NGOAI_LE_DB", {})
    ldm, _ = luan_doan_theo_muc(nc_vd(ban), "DB-HT")
    assert any(y["ma"] == "L5D-HT-11" for y in ldm.loi_luan["vi_sao"])

# ---------- cảnh báo cả bàn theo lời TKCM (không nói quá "xấu cho mọi việc") ----------
def _luu_y_toan_ban(ldm) -> list:
    return [s for s in ldm.loi_luan["ket_qua"] if s.startswith("Lưu ý:")]


def _tim_ban(dk):
    from kmdg.co_so import LUC_THAP
    for d in "阳阴":
        for c in range(1, 10):
            for g in LUC_THAP:
                nc = NguCanhDB(lap_ban(d, c, g), "乙亥", "壬午", "癸酉")
                if dk(nc):
                    return (d, c, g)
    raise AssertionError("không có bàn")


@pytest.mark.parametrize("ten, chu", [("伏吟", "chậm"), ("反吟", "dễ trắc trở"), ("五不遇时", "không nên chọn giờ này")])
def test_luu_y_toan_ban_theo_loi_sach(ten, chu):
    """TKCM tr.pdf 163–165: 伏吟 chậm / lợi bên ở yên, 反吟 nhanh mà trắc trở, 五不遇时 việc nhiều trắc trở. Tầng 1 nêu lưu ý
    riêng, không dùng câu chung "thế xấu cho mọi việc" của Phi Bàn."""
    b = _tim_ban(lambda nc: any(x.ten == ten and x.loai == "hung" and x.du_hieu_luc for x in nc.cach_cuc.toan_ban))
    ldm, _ = luan_doan_theo_muc(NguCanhDB(lap_ban(*b), "乙亥", "壬午", "癸酉"), "DB-JB")
    s = json.dumps(ldm.loi_luan, ensure_ascii=False)
    assert "xấu chung cho mọi việc" not in s
    assert any(chu in x for x in _luu_y_toan_ban(ldm)) or len(ldm.loi_luan["ket_qua"]) == 4
    assert any(y["ma"].startswith("L4D-HC-2") and chu.split()[-1] in y["loi"] or ten == "五不遇时"
               for y in ldm.loi_luan["vi_sao"])


def test_luu_y_toan_ban_ca_co_y_sai(monkeypatch):
    """Ca cố ý sai: trả cờ chung (True) như Phi Bàn → câu "xấu chung cho mọi việc" lọt lên tầng 1."""
    b = _tim_ban(lambda nc: any(x.ten == "伏吟" and x.du_hieu_luc for x in nc.cach_cuc.toan_ban))
    goc = LDB.canh_bao_toan_ban_db
    monkeypatch.setattr(LDB, "canh_bao_toan_ban_db", lambda nc: [(a, y, bool(x)) for a, y, x in goc(nc)])
    ldm, _ = luan_doan_theo_muc(NguCanhDB(lap_ban(*b), "乙亥", "壬午", "癸酉"), "DB-JB")
    assert "xấu chung cho mọi việc" in json.dumps(ldm.loi_luan, ensure_ascii=False)


# ---------- sau kiểm toán Gemini (bao-cao/kiem-toan-ai/2026-12-09-ll5-duong-ban/XU-LY.md) ----------
BAN_QUET = sorted(VD)[::3]


def test_kt1_cau_viec_vay_dung_truoc_phep_xuat_hanh():
    """Điểm 1: DB-DK — hướng xếp thuận theo câu vay (theo = sach) đứng trước hướng thuận chỉ nhờ phép xuất hành; câu vay thuận mà
    phép xuất hành xấu → lẫn tốt xấu."""
    co = 0
    for ban in BAN_QUET:
        gy = luan_doan_theo_muc(nc_vd(ban), "DB-DK")[0].goi_y_huong
        nen = [h for h in gy["huong"] if h["xep"] == "nen"]
        if {h["theo"] for h in nen} == {"sach", "xuat_hanh"}:
            co += 1
            theo = {h["cung"]: h["theo"] for h in nen}
            assert theo[gy["hang_dau"]["nen"][0]] == "sach", ban
        for h in gy["huong"]:
            if h["theo"] == "sach" and any(y["ma"] in ("L5D-CX-05", "L5D-CX-06", "L5D-CX-07") for y in h["ly_do"]) \
                    and not any(y["ma"] in ("L5D-DK-05", "L5D-DK-06", "L5D-DK-07", "L5D-DK-08") for y in h["ly_do"]):
                assert h["xep"] != "nen", (ban, h["cung"])


def test_kt3_dai_hung_luon_tranh(monkeypatch):
    """Điểm 3: hướng có câu 「则大凶」 (L5D-CX-05) luôn nên tránh, kể cả khi cùng có câu "vẫn đi được" (CX-03); trên bàn ví dụ mọi hướng
    có CX-05 đều nên tránh. Ca cố ý sai: bỏ bảng đại hung → CX-03 + CX-05 thành lẫn tốt xấu."""
    from types import SimpleNamespace as N
    ap = [N(ma="L5D-CX-03", nguon=""), N(ma="L5D-CX-05", nguon="")]
    assert LDB._xep_db(ap, None)[0] == "tranh"
    for ban in BAN_QUET:
        for h in luan_doan_theo_muc(nc_vd(ban), "DB-CX")[0].goi_y_huong["huong"]:
            if "L5D-CX-05" in ma_ly_do(h):
                assert h["xep"] == "tranh", (ban, h["cung"])
    monkeypatch.setattr(LDB, "CAU_DAI_HUNG", frozenset())
    assert LDB._xep_db(ap, None)[0] == "trung"


def _ban_trung_cap():
    """Bàn + cung có ô khắc ứng KNCM cùng cặp can với cách TKCM (đã đo: 丙加戊 鸟跌穴 / 飞鸟跌穴…)."""
    from kmdg.co_so import LUC_THAP
    for c in range(1, 10):
        for g in LUC_THAP:
            nc = NguCanhDB(lap_ban("阳", c, g), "乙亥", "壬午", "癸酉")
            for p in (1, 2, 3, 4, 6, 7, 8, 9):
                ds = D.cach_cat(nc, p) + D.cach_hung(nc, p)
                l4 = {m.group(0) for x in ds if x.loai != "khac_ung" for m in LDB.CAP_CAN.finditer(x.doi_tuong or "")}
                if any(x.loai == "khac_ung" and x.doi_tuong in l4 for x in ds):
                    return nc, p
    raise AssertionError("không có bàn")


def test_kt14_khong_dem_trung_cap_can(monkeypatch):
    """Điểm 14: ô khắc ứng KNCM cùng cặp can với cách TKCM ở cùng cung chỉ tính một lần (cách TKCM). Ca cố ý sai: tắt nhận cặp
    can → ô khắc ứng trùng cặp lại được đếm."""
    import re
    nc, p = _ban_trung_cap()
    ds = LDB.cach_cung_db(nc, p)
    l4 = {m.group(0) for _, x in ds if x.loai != "khac_ung" for m in LDB.CAP_CAN.finditer(x.doi_tuong or "")}
    assert not any(x.loai == "khac_ung" and x.doi_tuong in l4 for _, x in ds)
    monkeypatch.setattr(LDB, "CAP_CAN", re.compile("x^"))
    sai = LDB.cach_cung_db(nc, p)
    assert any(x.loai == "khac_ung" and x.doi_tuong in l4 for _, x in sai)


def test_kt5_goi_y_huong_khong_vong_theo_gio():
    """Điểm 5: lý do của từng hướng chỉ nói Không vong theo giờ (quy ước chương 出行), không lẫn Không vong theo ngày."""
    for ban in BAN_QUET:
        for h in luan_doan_theo_muc(nc_vd(ban), "DB-KS")[0].goi_y_huong["huong"]:
            assert not any("Không vong theo ngày" in y["loi"] or "theo giờ và ngày" in y["loi"] for y in h["ly_do"]), ban


def test_kt10_xin_nam_sinh_noi_ro_cua_ai():
    """Điểm 10: DB-XR xin năm sinh của người đi xa (không phải người hỏi); DB-CX xin năm sinh của bạn."""
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-XR")
    loi = {c["khoa"]: c["loi"] for c in ldm.loi_luan["can_nhap_them"]}
    assert "người đi xa" in loi.get("nien_menh", ""), loi
    ldm, _ = luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-CX")
    assert "của bạn" in {c["khoa"]: c["loi"] for c in ldm.loi_luan["can_nhap_them"]}["nien_menh"]


def test_kt2_che_do_sau_kiem_toan():
    """Điểm 2: tìm đồ mất (DB-SW) và đánh thành (DB-GC) không mượn phép xuất hành."""
    assert CHE_DO_HUONG["DB-SW"] == CHE_DO_HUONG["DB-GC"] == "khong"
    assert luan_doan_theo_muc(nc_vd("TKCM-056"), "DB-SW")[0].goi_y_huong is None

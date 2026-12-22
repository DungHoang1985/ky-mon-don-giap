# -*- coding: utf-8 -*-
"""L5 khung Dương Bàn (kmdg.l5_duong_ban_yeu_to, l5_duong_ban_chu_khach, l5_duong_ban_ung_ky, duong_ban) — lượt 3 của
KE_HOACH_L3_L5_DUONG_BAN (12/11/2026).

N3  Yếu tố, chủ–khách, ứng kỳ; mọi kết luận có mã quy tắc · nguồn.
N4  Chặn C6 hai chiều; C7 không ghép.
N6  Dòng L5D- của quy-tac/quy_tac_L5.csv khớp nguồn trong mã; dòng Phi Bàn còn nguyên, đứng trước.
N7  Ứng kỳ: mốc tác giả dùng có trong danh sách máy (du-lieu-kiem-thu/DB_ung_ky_dap_an.csv), trừ lệch có tên; báo số ca
    "lần kế tiếp" trùng ngày thật. Vị trí dụng thần và vai chủ / khách so với lời tác giả (DB_L3L4_dap_an.csv tầng L5).
Bất biến 1.080 bàn (18 cục × 60 giờ). Bộ so ứng kỳ: tests/duong_ban_ung_ky_dap_an.py.
"""
import json
import re
from collections import Counter
from datetime import datetime

import pytest
from conftest import QUY_TAC, doc_csv

import duong_ban_dap_an as DA
import duong_ban_ung_ky_dap_an as U
from kmdg import duong_ban
from kmdg import l5_duong_ban_chu_khach as CK
from kmdg import l5_duong_ban_dung_than as DT
from kmdg import l5_duong_ban_ung_ky as UK
from kmdg import l5_duong_ban_yeu_to as Y
from kmdg.co_so import CAN, CHI, LUC_THAP, VONG_8
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l2_phi_ban import lap_ban as lap_phi_ban
from kmdg.l5_dung_than import luan_doan as luan_doan_cq
from kmdg.loi import ToHopCam
from kmdg.to_hop import HeLuanGiai, hien_thi_song_song
from kmdg.xuat_json import lap_luan_doan_chuyen_ban_json, luan_doan_chuyen_ban_json

CUC_1080 = [(don, cuc, gio) for don in "阳阴" for cuc in range(1, 10) for gio in LUC_THAP]
NGUON_MA = {**Y.NGUON, **CK.NGUON, **UK.NGUON, **DT.NGUON}   # DT: mục dụng thần theo việc (lượt 4a, 100 dòng)


def nc_1080(c, **kw):
    return Y.NguCanhDB(lap_ban(*c), "乙亥", "壬午", "癸酉", **kw)


# ---------- C6, C7 ----------
def test_c6_bo_duong_ban_tu_choi_ban_phi_ban():
    for ham in (lambda b: Y.NguCanhDB(b), lambda b: Y.kiem_c6(b)):
        with pytest.raises(ToHopCam) as e:
            ham(lap_phi_ban("阳", 1, "乙丑"))
        assert e.value.ma == "C6" and "Chuyển Bàn" in e.value.ly_do


def test_c6_khong_nhan_doi_tuong_la():
    for x in (None, {}, "bàn"):
        with pytest.raises(ToHopCam):
            Y.NguCanhDB(x)


def test_c6_bo_chi_quy_l5_van_tu_choi_ban_chuyen_ban():
    with pytest.raises(ToHopCam) as e:
        luan_doan_cq(lap_ban("阳", 1, "乙丑"), "DT-TJ", "乙亥", "壬午", "癸酉")
    assert e.value.ma == "C6"


def test_c7_ket_luan_hai_phai_dat_canh_nhau():
    ld = duong_ban.luan_doan(nc_1080(("阳", 3, "丁巳")))
    kq = hien_thi_song_song([(HeLuanGiai.DUONG_BAN, ld), (HeLuanGiai.PHI_BAN_CO, "kết luận Phi Bàn")])
    assert kq[HeLuanGiai.DUONG_BAN] == [ld] and kq[HeLuanGiai.PHI_BAN_CO] == ["kết luận Phi Bàn"]


# ---------- nguồn khớp bảng quy tắc ----------
BANG_L5 = doc_csv("quy_tac_L5.csv", QUY_TAC)
BANG_L5D = {r["ma"]: r for r in BANG_L5 if r["ma"].startswith("L5D-") and "-SD-" not in r["ma"]}  # L5D-SD: test_sd1


def test_nguon_khop_bang_quy_tac():
    # 47 dòng khung (lượt 3) + mục theo việc (lượt 4a, 4b…: đếm theo DT.NGUON để lượt sau không phải sửa số)
    assert set(NGUON_MA) == set(BANG_L5D) and len(BANG_L5D) == 47 + len(DT.NGUON) and len(DT.NGUON) >= 100
    for ma, r in BANG_L5D.items():
        assert NGUON_MA[ma] == f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}]", ma
        assert r["phai"] == "Dương Bàn" and r["tang"] == "L5" and r["sach"] in ("TKCM", "KNCM") and r["khoa_tra"], ma


def test_dong_phi_ban_cua_bang_l5_con_nguyen():
    cu = [r for r in BANG_L5 if not r["ma"].startswith(("L5D-", "L5M-"))]
    # 1.647 + 5 dòng L5-SD (SD-1, 10/12/2026) + 3 câu DT-ZR-05, DT-HH-05, DT-HH-06 (A2, A3 bước 3–4, anh Dũng chốt phương án A 18/12/2026; đo độc lập
    # bao-cao/pr-may/nl-buoc34-loi-do-ky-vong/do_bang_l5.py)
    assert len(cu) == 1655 and all(r["phai"] == "Phi Bàn" for r in cu)
    assert [r["ma"] for r in BANG_L5][:1655] == [r["ma"] for r in cu]   # dòng Dương Bàn, Minh Pháp nối sau, không chen vào


def test_tkcm_dung_truoc_kncm_trong_moi_chu_de():
    for chu_de in {r["chu_de"] for r in BANG_L5D.values()}:
        sach = [r["sach"] for r in BANG_L5D.values() if r["chu_de"] == chu_de]
        assert sach == sorted(sach, key=lambda s: s != "TKCM"), chu_de


def test_quyet_dinh_duyet_ghi_o_dong_quy_tac():
    for ma in ("L5D-QU-05", "L5D-QU-06", "L5D-QU-10", "L5D-UK-07", "L5D-UK-11", "L5D-UK-16", "L5D-UK-17"):
        assert "anh Dũng duyệt 12/11/2026" in BANG_L5D[ma]["ghi_chu"], ma
    for ma in ("L5D-UK-02", "L5D-UK-03"):
        assert "tôi suy ra" in BANG_L5D[ma]["ghi_chu"], ma
    assert BANG_L5D["L5D-UK-20"]["trang_thai"].startswith("Chưa đủ chữ")


# ---------- yếu tố ----------
def test_64_dung_than():
    assert len(Y.DUNG_THAN_64) == 64 and len(set(Y.DUNG_THAN_64)) == 64
    assert Counter(n for n, _ in Y.DUNG_THAN_64) == {"can": 10, "mon": 8, "sao": 9, "than": 8, "cung": 9, "quai": 8, "chi": 12}


def test_vi_tri_yeu_to_tren_mot_ban():
    nc = Y.NguCanhDB(lap_ban("阳", 3, "丁巳"), "乙亥", "壬午", "癸酉", nam_menh="甲辰")
    assert [v.cung for v in nc.vi_tri("日干")] == [9] and [v.cung for v in nc.vi_tri("时干")] == [6]
    assert nc.vi_tri("年命")[0].doi_tuong == "can:壬" and "V13" in nc.vi_tri("年命")[0].ghi_chu
    assert nc.vi_tri("天乙")[0].doi_tuong == "sao:英"     # Trực Phù 天任 ở Ly 9 → sao gốc 9 là 天英
    assert nc.vi_tri("cung:5")[0].cung == 2 and nc.vi_tri("quai:乾")[0].cung == 6 and nc.vi_tri("chi:子")[0].cung == 1
    assert nc.vi_tri("地盘sao:芮")[0].cung == 2 and nc.vi_tri("地盘mon:景")[0].cung == 9
    with pytest.raises(ValueError):
        nc.vi_tri("xyz")
    with pytest.raises(ValueError):
        Y.NguCanhDB(lap_ban("阳", 3, "丁巳"), nam_menh="甲丑")   # can dương, chi âm: không có năm này


# NGOAI-1 (audit 13/11/2026): 地盘sao:X, 地盘mon:X (sao, môn gốc địa bàn; 「地盘天芮星为孕妇」 TKCM tr.pdf 213) làm vỡ
# luận đoán (ViTriDB.hanh đọc "地盘sao" là cung → ValueError). Trước sửa: 17 / 17 dạng vỡ, 18.360 / 18.360 lần vỡ trên 1.080 bàn.
DIA_BAN_SAO_MON = [f"地盘sao:{s}" for s in "蓬芮冲辅禽心柱任英"] + [f"地盘mon:{m}" for m in "休生伤杜景死惊开"]
# Rà soát Đợt 2: 天盘sao:X, 天盘mon:X (chính sao, môn thiên bàn) vỡ cùng kiểu.
THIEN_BAN_SAO_MON = [f"天盘sao:{s}" for s in "蓬芮冲辅禽心柱任英"] + [f"天盘mon:{m}" for m in "休生伤杜景死惊开"]
MON_GOC_CUNG = dict(zip("休生伤杜景死惊开", (1, 8, 3, 4, 9, 2, 7, 6)))   # môn gốc của 8 cung (Lạc Thư)


def test_ngoai1_hanh_sao_mon_goc_dia_ban():
    nc = nc_1080(("阳", 3, "丁巳"))
    for yt in DIA_BAN_SAO_MON:
        loai, x = yt[2:].split(":")
        bang = Y.HANH_SAO if loai == "sao" else Y.HANH_MON_8
        vs = nc.vi_tri(yt)
        assert vs and all(v.lop == "địa bàn" and v.hanh() == bang[x] for v in vs), yt
    for yt in THIEN_BAN_SAO_MON:   # cùng vị trí, cùng hành như sao:X, mon:X
        loai, x = yt[2:].split(":")
        bang = Y.HANH_SAO if loai == "sao" else Y.HANH_MON_8
        assert [v.cung for v in nc.vi_tri(yt)] == [v.cung for v in nc.vi_tri(yt[2:])], yt
        assert all(v.hanh() == bang[x] for v in nc.vi_tri(yt)), yt


@pytest.mark.parametrize("yt", DIA_BAN_SAO_MON)
def test_ngoai1_json_cong_khai(yt):
    """Đường JSON công khai: không vỡ, vị trí ra đúng cung gốc, có mốc ứng kỳ cho yếu tố (ứng kỳ đọc hành yếu tố)."""
    ld = lap_luan_doan_chuyen_ban_json("2026-11-13T09:30:00+07:00", [yt, "日干"])["luan_doan"]
    vt = ld["vi_tri"][yt]
    assert vt and all(v["lop"] == "địa bàn" and v["nguon"]["ma_quy_tac"] == "L5D-QU-07" for v in vt)
    if yt.startswith("地盘sao"):   # sao gốc: cung gốc của sao (天禽 gốc Trung 5 gửi Khôn 2)
        assert [v["cung"] for v in vt] == [2 if yt[-1] == "禽" else "蓬芮冲辅禽心柱任英".index(yt[-1]) + 1]
    else:                          # môn gốc: cung có môn gốc đó
        assert [v["cung"] for v in vt] == [MON_GOC_CUNG[yt[-1]]]
    assert any(yt in json.dumps(m, ensure_ascii=False) for m in ld["ung_ky"]["moc"])


@pytest.mark.parametrize("yt", THIEN_BAN_SAO_MON)
def test_thien_ban_giong_khong_tien_to_qua_json(yt):
    """天盘sao:X / 天盘mon:X là chính sao:X / mon:X (mặc định thiên bàn): luận đoán JSON phải giống hệt, chỉ khác nhãn yếu
    tố. Rà soát Đợt 2: sau khi hết vỡ, 天盘 vẫn ra sai lặng lẽ (doi_tuong giữ tiền tố → cao_thap rỗng, mất mốc UK-09;
    vd 天盘sao:芮 ngày 13/11/2026 09:30: 0 thay 3 trạng thái, 201 thay 205 mốc). Nay vi_tri ghi doi_tuong không tiền tố."""
    import json as _json
    t = "2026-11-13T09:30:00+07:00"
    tron = yt[2:]
    a = _json.dumps(lap_luan_doan_chuyen_ban_json.__wrapped__(t, [yt, "日干"])["luan_doan"], ensure_ascii=False, sort_keys=True)
    b = _json.dumps(lap_luan_doan_chuyen_ban_json.__wrapped__(t, [tron, "日干"])["luan_doan"], ensure_ascii=False, sort_keys=True)
    a = a.replace(yt, tron)
    # So bằng biến bool: để pytest không tự so khác biệt hai chuỗi khoảng 400 KB (difflib rất chậm, test như treo)
    giong = a == b
    i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    assert giong, f"khác từ ký tự {i}: …{a[max(0, i - 80):i + 80]}… ≠ …{b[max(0, i - 80):i + 80]}…"


@pytest.mark.slow
def test_ngoai1_1080_ban_khong_vo():
    loi = []
    for c in CUC_1080:
        nc = nc_1080(c)
        for yt in DIA_BAN_SAO_MON + THIEN_BAN_SAO_MON:
            try:
                duong_ban.luan_doan(nc, (yt,))
            except Exception as e:  # noqa: BLE001 — đếm mọi lỗi, in mẫu
                loi.append((c, yt, repr(e)))
    assert not loi, (len(loi), loi[:3])


def test_thieu_tru_bao_canh_bao():
    nc = Y.NguCanhDB(lap_ban("阳", 3, "丁巳"))
    assert nc.vi_tri("日干") == () and nc.vi_tri("年命") == () and len(nc.canh_bao) == 2


def test_bat_bien_1080_ban_yeu_to():
    n_phuc_at = n_khon = 0
    for c in CUC_1080:
        b = lap_ban(*c)
        nc = Y.NguCanhDB(b, "乙亥", "壬午", "癸酉", nam_menh="壬子")
        for yt in ("年干", "月干", "日干", "时干", "年命", "值符", "地盘值符", "值使", "天乙"):
            ds = nc.vi_tri(yt)
            assert ds and all(v.cung in VONG_8 and v.nguon for v in ds), (c, yt)
        at = nc.vi_tri("天乙")[0]
        assert at.doi_tuong == f"sao:{b[b.cung_truc_phu].sao_goc}"
        n_phuc_at += at.doi_tuong == f"sao:{b.cuc.truc_phu}"
        n_khon += b.cung_truc_phu == 2
        for s in "蓬芮冲辅禽心柱任英":
            assert len(nc.vi_tri(f"sao:{s}")) == 1
        assert sum(len(nc.vi_tri(f"mon:{m}")) for m in "休生伤杜景死惊开") == 8
    assert (n_phuc_at, n_khon) == (204, 240)   # số đo đã báo anh Dũng (R16)


def test_cap_khac_ung_chinh_theo_dung_than_1080_ban():
    """Trực Phù trước rồi dụng thần (anh Dũng duyệt 12/11/2026): đếm trên 1.080 bàn với dụng thần là 时干."""
    dem = Counter()
    for c in CUC_1080:
        nc = nc_1080(c)
        ds = [x for v in Y.cap_khac_ung(nc, ("时干",)).values() for x in v if x.quy_tac == "L5D-QU-10"]
        assert len({x.cung for x in ds}) == 1 and len(ds) in (2, 4)
        phu = nc.ban.cuc.truc_phu
        vai = Counter(x.vai for x in ds)
        if phu in "芮禽":
            assert vai["chính"] == vai["tham khảo"] > 0
            dem["phu"] += 1
        elif vai["chính"]:
            assert vai["chính"] == vai["tham khảo"]
            can_gio = nc.vi_tri("时干")[0].can
            assert all((x.tren == can_gio) == (x.vai == "chính") for x in ds), c   # cặp chính là cặp mang can giờ
            dem["dung_than"] += 1
        else:
            assert set(vai) == {"chưa phân"}
            dem["chua_phan"] += 1
    assert dem == {"phu": 240, "dung_than": 168, "chua_phan": 672}


def test_hoanh_xem_so_hanh_cung():
    nc = Y.NguCanhDB(lap_ban("阳", 3, "丁巳"), "乙亥", "壬午", "癸酉")
    q = Y.hoanh_xem(nc, "日干", "时干")[0]
    assert q.ten == "日干克时干" and q.cung == (9, 6)   # Ly 9 Hỏa khắc Càn 6 Kim
    assert Y.quan_he_chi("子", "午") == ("冲", "克") and "刑" in Y.quan_he_chi("子", "卯") and "合" in Y.quan_he_chi("子", "丑")


def test_doc_xem_khong_so_than_voi_cung():
    nc = Y.NguCanhDB(lap_ban("阳", 3, "丁巳"), "乙亥", "壬午", "癸酉")
    for p in VONG_8:
        assert all(not q.a.startswith("than:") for q in Y.doc_xem(nc, p))
    assert Y.doc_xem(nc, 5) == []


def test_nam_menh_chi_theo_knccm_404():
    """KNCM tr.pdf 404: Nhâm ở Tốn 4 — năm Nhâm Tý chỉ nhập mộ, năm Giáp Thìn thêm Thìn–Thìn tự hình."""
    for c in CUC_1080:
        b = lap_ban(*c)
        if b[4].thien_can == "壬":
            break
    tu_hinh = Y.nam_menh_chi(Y.NguCanhDB(b, nam_menh="甲辰"))
    chi_mo = Y.nam_menh_chi(Y.NguCanhDB(b, nam_menh="壬子"))
    assert any(t.ten == "辰辰自刑" and t.quy_tac == "L5D-QU-05" for t in tu_hinh)
    assert not any(t.quy_tac == "L5D-QU-05" for t in chi_mo) and chi_mo[0].ten == "年支子在1宫"


# ---------- chủ khách, quyết sách ----------
def test_chu_khach_gio_va_cap():
    assert CK.goi_y_gio("甲子").loi_cho == "客" and CK.goi_y_gio("己巳").loi_cho == "主"
    ds = CK.cap_chu_khach("辛", "乙")
    assert [x.o for x in ds] == ["客辛主乙", "客克主", "白虎猖狂"] and ds[2].loi_cho == "客"
    assert CK.cap_chu_khach("乙", "辛")[2].loi_cho == "主"
    assert CK.cap_chu_khach("壬", "乙")[1].o == "客生主"


def test_quyet_sach_va_loai_ngay():
    assert [CK.loai_ngay(x).o for x in ("甲戌", "己卯", "甲午", "甲子", "丙午")] == ["制日", "伐日", "宝日", "义日", "和日"]
    nc = Y.NguCanhDB(lap_ban("阳", 3, "丁巳"), "乙亥", "壬午", "癸酉")
    q = CK.quyet_sach(nc)
    assert [x.cung for x in q.gap] == [nc.ban.cung_truc_phu, 8] and set(q.phuong) == set(VONG_8)


def test_chu_khach_1080_ban_co_nguon():
    for c in CUC_1080[::7]:
        nc = nc_1080(c)
        ck = CK.chu_khach(nc)
        for ds in list(ck.cap.values()) + list(ck.sao_cung.values()) + [ck.ngam, ck.nguyen_tac_khai, (ck.gio,)]:
            assert all(x.nguon for x in ds)
        assert len(ck.ngam) == 2 * (bool(nc.trang_thai.phuc_ngam) + bool(nc.trang_thai.phan_ngam))


DAP_AN_L5 = [r for r in doc_csv("DB_L3L4_dap_an.csv") if r["tang"] == "L5"]


def test_vai_khach_chu_theo_lop():
    """Câu tác giả chia chủ / khách theo can trên bàn: can thiên bàn là khách, can địa bàn là chủ (L5D-CK-01, 02)."""
    n = 0
    for r in DAP_AN_L5:
        if r["loai"] != "chu_khach" or r["ma_lech"] or r["lop"] not in ("thien_can", "dia_can"):
            continue
        vai = "客" if "客" in r["trang_thai"] else "主"
        assert (r["lop"] == "thien_can") == (vai == "客"), r["ma"]
        n += 1
    assert n >= 45


# ---------- vị trí dụng thần so với lời tác giả ----------
CUNG_5 = "Trung 5 tính ở Khôn 2 (R17); tác giả gọi cung 5"
DIA_KHONG_GHI = "can tác giả gọi ở địa bàn (临 / 下临 / 上乘) mà không ghi 地盘; L5D-QU-07 mặc định thiên bàn"
LECH_VI_TRI: dict = {}   # 1.025 / 1.025 câu so được đều khớp (10 câu ở địa bàn, 3 câu Trung 5)


def so_vi_tri(r) -> tuple:
    b = DA.BAN_CSV.get(r["ban"])
    if not b or b.get("khong_dung") or r["ma_lech"] or not DA.doc_cung(r["cung"]):
        return "khong_so", ""
    cung = set(DA.doc_cung(r["cung"]))
    nc = Y.NguCanhDB(DA.ban_va_trang_thai(r["ban"])[0], b["nam"] or None, b["thang"] or None, b["ngay"] or None)
    d = DA.doc(r["doi_tuong"], r["lop"], b)
    dia = r["doi_tuong"].startswith("地盘")
    if "天乙" in r["doi_tuong"]:
        yts = ["天乙"]
    else:
        yts = [f"{'dia_can' if r['lop'] == 'dia_can' else 'can'}:{x}" for x in d["can"] if r["lop"] in ("thien_can", "thien_can?", "dia_can")]
        yts += [("地盘" if dia else "") + f"sao:{x}" for x in d["sao"]] + [("地盘" if dia else "") + f"mon:{x}" for x in d["mon"]]
        yts += [f"than:{x}" for x in d["than"]]
    if not yts:
        return "khong_so", "đối tượng không phải ký hiệu trên bàn"
    may = {v.cung for y in yts for v in nc.vi_tri(y)}
    if cung & may:
        return "khop", ""
    if cung == {5} and 2 in may:
        return "khop", CUNG_5
    if r["lop"] == "thien_can?":
        if cung & {v.cung for x in d["can"] for v in nc.vi_tri(f"dia_can:{x}")}:
            return "khop", DIA_KHONG_GHI
    return "lech", ""


def test_vi_tri_dung_than_khop_loi_tac_gia():
    dem, lech = Counter(), []
    for r in DAP_AN_L5:
        if r["loai"] != "vai_dung_than":
            continue
        kq, gc = so_vi_tri(r)
        dem[(r["sach"], kq)] += 1
        dem[gc] += bool(gc)
        if kq == "lech":
            lech.append(r["ma"])
    assert sorted(lech) == sorted(LECH_VI_TRI), sorted(lech)
    assert (dem[("TKCM", "khop")], dem[("KNCM", "khop")]) == (461, 564)
    assert dem[CUNG_5] == 3 and dem[DIA_KHONG_GHI] == 10


# ---------- ứng kỳ ----------
LECH_UK = {
    "DBUK-T0004": "「最多超不过十三天」: 13 = 10 + số cung Trực Sử 3; tác giả tự cộng, không có quy tắc (R12 chỉ số cung, bảng KNCM, ×10)",
    "DBUK-T0009": "「丁下临戊（甲），故断…甲寅日」: can 戊 đổi thành 甲 (甲子戊) rồi lấy ngày 甲寅; máy không đổi nghi thành Giáp",
    "DBUK-T0023": "「死门落4宫主4数…14天以后」: 14 = 10 + 4, như DBUK-T0004",
    "DBUK-T0046": "「庚午(1990年)年」: năm 庚 lấy từ chính 庚 (病凶), không phải 庚上 / 庚下; tháng 壬午 khớp 庚下之干",
    "DBUK-T0048": "「甲午辛入墓，冲开之日…子午冲」: xung chi tuần 午 của 辛, không phải xung chi mộ 辰 (L5D-UK-09)",
    "DBUK-T0054": "「10天或12天左右」: 12 = 10 + số cung 2; 10 khớp (số cung 2: 2, 5, 8, 10)",
    "DBUK-T0058": "「求测之今日(8月6日)为己巳日，逢日格」: ngày hỏi 己巳 khác ngày lập bàn 丁卯 trong bảng bàn ví dụ",
    "DBUK-T0099": "「6岁、11岁、16岁」: dãy 1, 6 cộng 5; 11, 16 không có trong số cung",
    "DBUK-K0008": "「六天、十天或十六天」: 16 = 10 + 6 (số cung 1: 1, 6)",
    "DBUK-K0061": "「二十八天」: 28 = 20 (cung Trực Sử 2 ×10) + 8 (cung can giờ); máy không cộng hai số",
    "DBUK-K0069": "「逢空亡，可减半」: 8 giảm nửa = 4; máy không giảm khi không vong",
    "DBUK-K0072": "「刑期六至七年」: số của cung 乾 (景门、丁), không phải cung Trực Sử / can giờ",
    "DBUK-K0087": "「都发生在庚戌填实之月。空处透着玄机」: không nêu dụng thần ở cung 乾 tuần không",
}


@pytest.fixture(scope="module")
def ket_qua_uk():
    return {r["ma"]: U.so_dong(r) for r in U.DAP_AN_UK}


def test_ung_ky_moc_tac_gia_co_trong_danh_sach_may(ket_qua_uk):
    dem = Counter((r["sach"], ket_qua_uk[r["ma"]][0]) for r in U.DAP_AN_UK)
    chua = sorted(m for m, (k, _, _) in ket_qua_uk.items() if k in (U.LECH, U.MOT_PHAN))
    assert chua == sorted(LECH_UK), chua
    assert dem[("TKCM", U.KHOP)] == 60 and dem[("KNCM", U.KHOP)] == 58
    for m, (k, gc, _) in ket_qua_uk.items():
        if k == U.KHONG_SO:
            assert gc, m


def test_ung_ky_lan_ke_tiep_trung_ngay_that():
    """Chỉ báo số (kế hoạch mục 4.3): số ca mà lần gặp kế tiếp tầng ngày của họ phép tác giả dùng trùng ngày thật."""
    dem = Counter(U.lan_ke_tiep_trung(r) for r in U.DAP_AN_UK)
    assert dem[True] == 7 and dem[False] == 26


def test_ung_ky_canh_thuong_ha_ca_hai_can():
    """R11: 16 câu 庚上 / 庚下 của tác giả đều có trong mốc L5D-UK-07; mỗi bàn có cả can trên lẫn can dưới 庚."""
    n = 0
    for r in U.DAP_AN_UK:
        if "canh_thuong_ha" not in r["phep"]:
            continue
        _, uk = U.ung_ky_cua(r["ban"], tuple(U.ky_hieu(r["cau_du_doan"])))
        pp = {m.phuong_phap.split(":")[0] for m in uk.moc if m.ma == "L5D-UK-07"}
        assert pp == {"庚下之干", "庚上之干"}, r["ma"]
        n += 1
    assert n == 16


@pytest.mark.slow
def test_ung_ky_1080_ban():
    """Mọi mốc: mã có nguồn, mốc là can / chi / can chi hợp lệ, lần kế tiếp khớp mốc, bước ≥ 1 (trừ 庚格 trụ: bước 0);
    bàn phục ngâm có mốc 伏吟 (R13) và cờ 伏吟主迟 trên mốc 填实; số cung theo bảng KNCM."""
    phuc = 0
    for c in CUC_1080:
        nc = nc_1080(c, thoi_diem=datetime(1995, 6, 11, 9, 30))
        uk = UK.moc_ung_ky(nc, ("日干", "时干", "值符", "值使"))
        for m in uk.moc:
            assert m.nguon and m.tang in UK.TANG
            assert (len(m.moc) == 1 and m.moc in CAN + CHI) or m.moc in LUC_THAP, m
            assert m.moc in m.lan_ke_tiep and m.lan_ke_tiep in LUC_THAP
            assert (m.so_buoc == 0) == (m.ma == "L5D-UK-06"), m
            assert (m.ngay_duong_lich is not None) == (m.tang == "ngày")
        assert {s.ma for s in uk.so_cung} == {"L5D-UK-11", "L5D-UK-12"}
        assert all(s.cung in s.so and s.cung * 10 in s.so for s in uk.so_cung)
        ma = {m.ma for m in uk.moc}
        assert {"L5D-UK-04", "L5D-UK-05", "L5D-UK-10", "L5D-UK-11", "L5D-UK-13", "L5D-UK-14", "L5D-UK-21"} <= ma
        if nc.trang_thai.phuc_ngam:
            phuc += 1
            assert "L5D-UK-16" in ma
            assert all(any("伏吟主迟" in x for x in m.co) for m in uk.moc if m.ma == "L5D-UK-08" and "填实" in m.phuong_phap)
        else:
            assert "L5D-UK-16" not in ma
        assert uk.chua_xet[0][0] == "L5D-UK-20"
    assert phuc == 346   # 240 sao + 240 môn − 134 cả hai


def test_ung_ky_khong_trai_rong_moi_chi():
    """Mỗi họ phép không phủ cả 12 chi ở mọi bàn (để phép so 'mốc tác giả có trong danh sách' có nghĩa)."""
    for c in CUC_1080[::11]:
        uk = UK.moc_ung_ky(nc_1080(c))
        for ma in ("L5D-UK-01", "L5D-UK-02", "L5D-UK-08", "L5D-UK-09", "L5D-UK-10", "L5D-UK-15", "L5D-UK-16"):
            assert len({x for m in uk.moc if m.ma == ma for x in m.moc if x in CHI}) < 12, (c, ma)


# ---------- JSON ----------
def test_json_luan_doan_thuan_doc_lai_duoc_co_nguon():
    j = lap_luan_doan_chuyen_ban_json("1995-06-11T09:30:00+08:00", ["日干", "时干", "天乙", "mon:开"], "甲辰")
    s = json.dumps(j, ensure_ascii=False)
    assert json.loads(s) == j
    assert set(j["ban"]) >= {"trang_thai", "cach_cuc"} and j["luan_doan"]["dung_than"] == ["日干", "时干", "天乙", "mon:开"]
    nguon = re.findall(r'"trang_thai": "(Cần soát[^"]*)"', s)
    assert nguon == []
    assert all(m["nguon"]["sach"] in ("TKCM", "KNCM") for m in j["luan_doan"]["ung_ky"]["moc"])


def test_json_dau_vao_sai_bao_loi_tieng_viet():
    with pytest.raises(ValueError, match="ISO"):
        lap_luan_doan_chuyen_ban_json("hôm qua")
    with pytest.raises(ValueError, match="biến thể"):
        lap_luan_doan_chuyen_ban_json("1995-06-11T09:30:00+08:00", tham_so={"V99": "a"})
    with pytest.raises(ValueError, match="năm mệnh"):
        lap_luan_doan_chuyen_ban_json("1995-06-11T09:30:00+08:00", nam_menh="1964")


def test_luan_doan_json_1080_ban_mau():
    for c in CUC_1080[::36]:
        j = luan_doan_chuyen_ban_json(duong_ban.luan_doan(nc_1080(c, nam_menh="甲辰"), ("日干", "时干", "年命")))
        assert json.loads(json.dumps(j, ensure_ascii=False)) == j

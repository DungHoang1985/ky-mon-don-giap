# -*- coding: utf-8 -*-
"""SD-2 (bao-cao/luot-sd/SD2_TIEU_CHI.md, SD2_MAU_THU.md): mẫu thử suy diễn lời luận `kmdg/suy_dien.py`.

- T1: mẫu thử chưa ghép (không tệp engine nào gọi); mọi ý dẫn mã quy tắc có trang hoặc mẫu LL-SD; câu sách trích kèm trang trong
  mã có thật ở đúng trang lớp chữ (bài học SD-2: đổi nhầm tr.pdf / tr.in).
- T5 (S13): đơn điệu — tốt lên một yếu tố ở cung không làm điểm cung giảm, xấu đi không làm tăng; tốt lên cung vai `ta` / `mong_*`
  không làm điểm gộp giảm; việc đối kháng hai phía có nghiêng rõ thì nghiêng ngược nhau.
Mỗi phép kiểm có một ca cố ý sai phải bị bắt.
"""
import re
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import pytest

from kmdg import bang_tot_xau as B
from kmdg import suy_dien as S
from kmdg.nguon_quy_tac import NGUON_QUY_TAC

GOC_DIEM = S.diem_cung

GOC = Path(__file__).resolve().parents[2]
TZ = timezone(timedelta(hours=7))
THOI_DIEM = [datetime(2025, 3, 5, 10, 30, tzinfo=TZ), datetime(2024, 8, 17, 21, 5, tzinfo=TZ),
             datetime(2026, 1, 9, 4, 40, tzinfo=TZ), datetime(2025, 11, 23, 15, 15, tzinfo=TZ)]


@lru_cache(maxsize=None)
def _ban(he: str, i: int):
    t = THOI_DIEM[i]
    if he == "PB":
        from kmdg.phi_ban import lap_ban_tu_thoi_diem
        return lap_ban_tu_thoi_diem(t)
    if he == "DB":
        from kmdg.duong_ban import lap_ban_tu_thoi_diem, ngu_canh
        return ngu_canh(lap_ban_tu_thoi_diem(t))
    from kmdg.minh_phap import lap_ban_tu_thoi_diem
    return lap_ban_tu_thoi_diem(t, nien_menh="甲子")


def _cung(he, i, p):
    return {"PB": S.cung_pb, "DB": S.cung_db, "MP": S.cung_mp}[he](_ban(he, i), p)


def _ket_qua(he: str, i: int, muc: str, phia=None):
    b = _ban(he, i)
    if he == "PB":
        from kmdg.l5_dung_than import luan_doan
        tt = b.tu_tru
        ld = luan_doan(b.ban, muc, tt.nam, tt.thang, tt.ngay, l3=b.trang_thai, l4=b.cach_cuc, goi_y_huong=False)
        return S.suy_dien_pb(b, ld, muc, phia)
    if he == "DB":
        from kmdg.duong_ban import luan_doan_theo_muc
        ldm, _ = luan_doan_theo_muc(b, muc, None, None, False)
        return S.suy_dien_db(b, ldm, muc, phia)
    from kmdg.minh_phap import luan_doan_muc
    ldm = luan_doan_muc(b.cach_cuc, muc, b.tu_tru.nam, None, b.tu_tru.tiet_khi.ten)
    return S.suy_dien_mp(b, ldm, muc, phia)


def _muc(he):
    return sorted(m for (h, m), e in S.CUC_TINH.items() if h == he and e["kieu"] != "mo_ta")


# ---------------------------------------------------------------- T1
def test_mau_thu_chua_ghep():
    """SD-2 chỉ là mẫu thử: không tệp nào trong kmdg/ (ngoài chính nó và mẫu thử SD-3 bản 3 luat_luan.py — cũng chưa ghép,
    khóa bằng test_sd3.py::test_chua_ghep) nhập suy_dien."""
    goi = [p.name for p in (GOC / "ma-nguon" / "kmdg").rglob("*.py")
           if p.name not in ("suy_dien.py", "luat_luan.py") and re.search(r"\bsuy_dien\b", p.read_text(encoding="utf-8"))]
    assert goi == []


def _ma_thieu_nguon(r) -> list:
    ra = []
    rs = list(r["hai_phia"].values()) if r.get("hai_phia") else [r]
    for x in rs:
        for y in x["y"] + x["chan"]:
            ma = y["ma"]
            if ma in S.MAU_SD:
                continue
            ng = NGUON_QUY_TAC.get(ma)
            if not ng or not ng[1]:
                ra.append(ma)
    return ra


@pytest.mark.slow
@pytest.mark.parametrize("he", ["PB", "DB", "MP"])
def test_moi_y_co_nguon(he):
    """Mọi ý suy diễn (mọi việc, 2 thời điểm) dẫn mã quy tắc có trang trong bảng quy tắc, hoặc mẫu LL-SD đã khai."""
    thieu = set()
    for i in (0, 1):
        for muc in _muc(he):
            r = _ket_qua(he, i, muc)
            if r:
                thieu |= set(_ma_thieu_nguon(r))
    assert thieu == set()


def test_moi_y_co_nguon_ca_co_y_sai():
    r = {"y": [{"ma": "L5-SD-99"}, {"ma": "LL-SD-01"}], "chan": []}
    assert _ma_thieu_nguon(r) == ["L5-SD-99"]


# Câu sách trích trong mã kèm trang in: 「…」 phải có ở đúng trang lớp chữ (CQ in = pdf − 15, TKCM in = pdf − 20, MP-LD in = pdf)
LECH = {"CQ": 15, "TKCM": 20, "MP-LD": 0}
TRICH = re.compile(r"(CQ|TKCM)? ?tr\.in (\d+)[^「\n]{0,40}「([^」]{4,})」")


def _trang(sach: str) -> dict:
    ra, cur = {}, None
    for dong in (GOC / "van-ban-sach" / sach / f"{sach}.md").read_text(encoding="utf-8").splitlines():
        m = re.search(r"trang-pdf (\d+) ", dong)
        if m:
            cur = int(m.group(1))
        elif cur:
            ra[cur] = ra.get(cur, "") + dong
    return ra


def _chua(trang: dict, pdf: int, cau: str) -> bool:
    """Câu (bỏ dấu, chỉ chữ Hán, bỏ '…') có ở trang pdf hoặc trang kế (câu vắt trang)."""
    chu = lambda s: re.sub(r"[^一-鿿]", "", s)  # noqa: E731
    van = chu(trang.get(pdf, "") + trang.get(pdf + 1, ""))
    return all(chu(k) in van for k in cau.split("…") if chu(k))


def _trich_sai(nguon: str, mac_dinh: str) -> list:
    sai = []
    for m in TRICH.finditer(nguon):
        sach = m.group(1) or mac_dinh
        if not _chua(_trang(sach), int(m.group(2)) + LECH[sach], m.group(3)):
            sai.append((sach, m.group(2), m.group(3)))
    return sai


def test_cau_trich_dung_trang():
    """Bài học SD-2 (đổi nhầm tr.pdf / tr.in ở trang TKCM): câu trích 「…」 kèm tr.in N trong suy_dien.py có ở đúng trang."""
    nguon = (GOC / "ma-nguon" / "kmdg" / "suy_dien.py").read_text(encoding="utf-8")
    nguon = nguon.replace("TKCM tr.in 159 (tr.pdf 179, nhìn ngang)", "")
    # mặc định CQ (Phi Bàn); các câu TKCM ghi "TKCM tr.in"
    assert _trich_sai(nguon, "CQ") == []


HAN = re.compile(r"「([^」]+)」")


def _trich_khong_co(nguon: str) -> list:
    """Câu 「…」 (≥ 4 chữ Hán) trong mã không có ở lớp chữ CQ, TKCM, MP-LD (chặn chữ Hán tự viết lại, không phải nguyên văn)."""
    chu = lambda x: re.sub(r"[^一-鿿]", "", x)  # noqa: E731
    van = "".join(chu("".join(_trang(s).values())) for s in ("CQ", "TKCM", "MP-LD"))
    return [m for m in HAN.findall(nguon) if len(chu(m)) >= 4 and not all(chu(k) in van for k in m.split("…") if chu(k))]


def test_cau_trich_co_trong_sach():
    """Mọi câu 「…」 trong suy_dien.py là nguyên văn có trong sách chủ đạo (bài học SD-2: hai câu CQ tr.in 14 đã viết lại chữ Hán
    không đúng nguyên văn). bang_tot_xau.py không quét vì lớp chữ OCR có lỗi đã biết (「休囚并废没」 rớt 囚) — SD-1 đã đối ảnh."""
    assert _trich_khong_co((GOC / "ma-nguon" / "kmdg" / "suy_dien.py").read_text(encoding="utf-8")) == []


def test_cau_trich_co_trong_sach_ca_co_y_sai():
    assert _trich_khong_co("「生旺而制人则胜」 「若我在生旺，制人为胜」") == ["生旺而制人则胜"]


def test_cau_trich_dung_trang_ca_co_y_sai():
    assert _trich_sai("TKCM tr.in 222 「日干丙克时干己，为主动求财，可以买」", "CQ")   # trang đúng là tr.in 242
    assert not _trich_sai("TKCM tr.in 242 「日干丙克时干己，为主动求财，可以买」", "CQ")


# ---------------------------------------------------------------- T5 / S13 đơn điệu
def _bien(he: str, c: S.Cung) -> list:
    """[(cung tốt hơn, cung xấu hơn)] — mỗi cặp chỉ đổi một yếu tố."""
    cap = []
    for v_tot, v_xau in (("旺", "死"), ("旺", None), (None, "死")):
        cap.append((replace(c, vuong=v_tot), replace(c, vuong=v_xau)))
    for loai, truong in (("mon", "mon"), ("sao", "sao"), ("than", "than")):
        cat = sorted(B.tap(he, loai, B.CAT))
        hung = sorted(B.tap(he, loai, B.HUNG))
        for a in cat[:2]:
            for b in hung[:2]:
                cap.append((replace(c, **{truong: a}), replace(c, **{truong: b})))
    cap.append((replace(c, cach=c.cach + [("cat", "thử", "L4-CC-01")]), c))
    cap.append((c, replace(c, cach=c.cach + [("hung", "thử", "L4-HC-01")])))
    cap.append((c, replace(c, mo_hinh=c.mo_hinh + [("thử", "L4-HC-20")])))
    return cap


def _vi_pham_cung(he: str, diem_fn) -> list:
    sai = []
    for i in range(len(THOI_DIEM)):
        for p in range(1, 10):
            c = _cung(he, i, p)
            for tot, xau in _bien(he, c):
                if diem_fn(he, tot)[0] < diem_fn(he, xau)[0]:
                    sai.append((i, p, tot, xau))
    return sai


@pytest.mark.parametrize("he", ["PB", "DB", "MP"])
def test_don_dieu_diem_cung(he):
    assert _vi_pham_cung(he, S.diem_cung) == []


def test_don_dieu_diem_cung_ca_co_y_sai():
    """Ca cố ý sai: sao tốt chấm −1 → phải bị bắt."""
    cat, hung = sorted(B.tap("PB", "sao", B.CAT)), sorted(B.tap("PB", "sao", B.HUNG))

    def hong(he, c):   # đổi chỗ sao tốt / sao xấu
        if c.sao in cat:
            c = replace(c, sao=hung[0])
        elif c.sao in hung:
            c = replace(c, sao=cat[0])
        return GOC_DIEM(he, c)
    assert _vi_pham_cung("PB", hong)


def _vi_pham_gop(he: str, i: int, muc: str, diem_fn=None) -> list:
    """Tốt lên cung của vai ta / mong_* (mọi yếu tố, từng cung) không làm điểm gộp giảm."""
    e = S.CUC_TINH[(he, muc)]
    if "-" not in e["phia"]:
        return []
    ct = e["phia"]["-"]
    b = _ban(he, i)
    if he == "PB":
        from kmdg.l5_dung_than import luan_doan
        tt = b.tu_tru
        ld = luan_doan(b.ban, muc, tt.nam, tt.thang, tt.ngay, l3=b.trang_thai, l4=b.cach_cuc, goi_y_huong=False)
        vc = {v: {x.cung for x in xs} for v, xs in ld.vai.items()}
    else:
        from kmdg.duong_ban import luan_doan_theo_muc
        ldm, _ = luan_doan_theo_muc(b, muc, None, None, False)
        vc = {v: {x.cung for x in xs} for v, xs in ldm.vi_tri.items()}
    sai = []
    goc_dc = S.diem_cung
    try:
        if diem_fn:
            S.diem_cung = diem_fn
        for v, c in ct.items():
            if c not in ("ta", "mong_dat", "mong_hop"):
                continue
            for p in vc.get(v, ()):
                if any(p in vc.get(v2, ()) for v2, c2 in ct.items() if c2 not in ("ta", "mong_dat", "mong_hop", "trung")):
                    continue   # cung chung với đối phương / bệnh / người đứng giữa: tốt lên cũng làm bên kia mạnh — không xét
                # vượng suy của cung thứ cần đạt / cần hợp còn vào điều chỉnh quan hệ CQ tr.in 15 (L5-CK-03: bên khắc ta mà vượng thì 「其凶
                # 尤甚」) — có chủ đích không đơn điệu, nên với vai không phải `ta` chỉ đổi cửa / sao / thần / cách
                ds = _bien(he, _cung(he, i, p))
                for tot, xau in (ds[:9] if c == "ta" else ds[3:9]):
                    r = [S.suy_dien_cung(he, muc, vc, ct, lambda q, x=x: x if q == p else _cung(he, i, q), 0.2)["diem"]
                         for x in (tot, xau)]
                    if None not in r and r[0] < r[1] - 1e-9:
                        sai.append((muc, v, p))
    finally:
        S.diem_cung = goc_dc
    return sai


@pytest.mark.slow
@pytest.mark.parametrize("he", ["PB", "DB"])
def test_don_dieu_diem_gop(he):
    sai = []
    for i in range(len(THOI_DIEM)):
        for muc in _muc(he):
            sai += _vi_pham_gop(he, i, muc)
    assert sai == []


def test_don_dieu_diem_gop_ca_co_y_sai():
    """Ca cố ý sai: cung vượng chấm −1, suy chấm +1 → tốt lên vai ta làm điểm giảm."""
    def hong(he, c):
        return GOC_DIEM(he, replace(c, vuong={"旺": "死", "死": "旺"}.get(c.vuong, c.vuong)))
    assert _vi_pham_gop("DB", 0, "DB-QT", hong)


# ---------------------------------------------------------------- T5 / S13 đổi phía
def _vi_pham_phia(he: str, trong_so_doi: float = -1.0) -> list:
    goc = S.TRONG_SO_CUNG["doi"]
    S.TRONG_SO_CUNG["doi"] = trong_so_doi
    sai = []
    try:
        for muc in _muc(he):
            e = S.CUC_TINH[(he, muc)]
            # chỉ việc có đối phương thật: mỗi phía có vai `doi` (mua bán coi bên kia là người cần hợp — hai bên cùng lợi được)
            if e["kieu"] != "doi_khang" or "-" in e["phia"] or not all("doi" in v.values() for v in e["phia"].values()):
                continue
            for i in range(len(THOI_DIEM)):
                r = _ket_qua(he, i, muc)
                if not r["hai_phia"]:
                    continue
                ng = [x["nghieng"] for x in r["hai_phia"].values()]
                if len(ng) == 2 and ng[0] == ng[1] and ng[0] in ("tot", "xau"):
                    sai.append((muc, i, ng))
    finally:
        S.TRONG_SO_CUNG["doi"] = goc
    return sai


@pytest.mark.parametrize("he", ["PB", "DB", "MP"])
def test_doi_phia_dao_chieu(he):
    """Việc đối kháng (hai phía): hai phía cùng có nghiêng rõ thì nghiêng ngược nhau (không cùng tốt / cùng xấu)."""
    assert _vi_pham_phia(he) == []


def test_doi_phia_ca_co_y_sai():
    """Ca cố ý sai: đối phương mạnh lại tính là tốt cho ta → hai phía cùng chiều ở ít nhất một bàn."""
    assert _vi_pham_phia("DB", trong_so_doi=1.0) or _vi_pham_phia("PB", trong_so_doi=1.0)


# ---------------------------------------------------------------- đầu ra
def test_mo_ta_khong_suy_dien():
    muc = next(m for (h, m), e in S.CUC_TINH.items() if h == "PB" and e["kieu"] == "mo_ta")
    assert _ket_qua("PB", 0, muc) is None


def test_doi_khang_chua_chon_phia_tra_hai_phia():
    r = _ket_qua("DB", 0, "DB-GS")
    assert r["nghieng"] is None and set(r["hai_phia"]) == {"原告", "被告"}


def test_bang_vai_khong_phan_phia_thi_khong_suy_dien():
    """DT-VC: bảng cực tính hai phía 主 / 客 giống hệt nhau → không trả cùng kết quả cho hai phía."""
    r = _ket_qua("PB", 0, "DT-VC")
    assert r["nghieng"] is None and not r["hai_phia"] and r["chan"]

# -*- coding: utf-8 -*-
"""Quét bất biến độc lập cho Dương Bàn (Chuyển Bàn) L2–L5 trên 1.080 bàn (độn 阳/阴 × cục 1–9 × 60 giờ).

Viết riêng, không gọi lại test hay script đo có sẵn của dự án. Mọi bảng đối chiếu (sao gốc, môn gốc, cung đối xung,
ngũ hành cung và môn) được khai lại bằng chữ ở đầu tệp này theo TKCM tr.pdf 113–117 [in 93–97], không lấy từ kmdg,
để một lỗi bảng bên kmdg không tự che lấp chính nó. Chỉ lấy từ dự án: LUC_THAP, lap_ban, NguCanhDB, mục dụng thần,
tru_cua (bộ trụ của quét 1.080).

Năm nhóm bất biến (mỗi nhóm là hàm thuần nhận số đo hoặc dữ liệu, trả danh sách lỗi → test cho ca cố ý sai):
  1. Số đo tự tính từ ô bàn: phục / phản ngâm sao, môn; cung có 2 thiên can; số cung 门迫 mỗi bàn.
  2. So tự tính với nhãn L3 / L4 của máy; mỗi cung có 8 môn / 9 sao / 8 thần hợp lệ; thiên can là hoán vị của địa can.
  3. Bảng quy tắc L5 Dương Bàn: sách, trang, trang_in, khoa_tra có thật trên trang N ± 1 của bản chữ.
  4. Mục dụng thần: mã câu ↔ dòng bảng; luan_doan_muc chạy không lỗi; thống kê câu không bao giờ / luôn áp.
  5. Bàn Phi Bàn bị từ chối ở luan_doan_muc.

Chạy: trong ma-nguon, `..\\.venv312\\Scripts\\python.exe cong_cu\\quet_bat_bien_duong_ban.py [--bao-cao tệp.md]`.
"""
import argparse
import csv
import json
import re
import sys
import time
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kmdg.co_so import LUC_THAP  # noqa: E402
from kmdg.l2_chuyen_ban import lap_ban  # noqa: E402
from kmdg.l5_duong_ban_yeu_to import NguCanhDB  # noqa: E402
from kmdg.loi import LoiKmdg, ToHopCam  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
BANG_L5 = GOC / "quy-tac" / "quy_tac_L5.csv"
VAN_BAN = GOC / "van-ban-sach"
BAO_CAO_MAC_DINH = GOC / "bao-cao" / "luot-5-kiem-lai-duong-ban" / "quet_bat_bien.md"

# ---- Bảng đối chiếu khai riêng (TKCM tr.pdf 113–117) ----
VONG_8 = (1, 8, 3, 4, 9, 2, 7, 6)
SAO_GOC = {1: "蓬", 2: "芮", 3: "冲", 4: "辅", 5: "禽", 6: "心", 7: "柱", 8: "任", 9: "英"}
MON_GOC = {1: "休", 8: "生", 3: "伤", 4: "杜", 9: "景", 2: "死", 7: "惊", 6: "开"}
DOI = {1: 9, 9: 1, 8: 2, 2: 8, 3: 7, 7: 3, 4: 6, 6: 4}   # cung đối xung
HANH_CUNG = {1: "水", 8: "土", 3: "木", 4: "木", 9: "火", 2: "土", 7: "金", 6: "金"}
HANH_MON = {"休": "水", "生": "土", "伤": "木", "杜": "木", "景": "火", "死": "土", "惊": "金", "开": "金"}
KHAC = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}   # X khắc KHAC[X]
TAM_MON = set("休生伤杜景死惊开")
TAM_THAN = set("符蛇阴合白玄地天")
CIN_SAO = set("蓬芮冲辅禽心柱任英")
DIA_CAN_9 = sorted("戊己庚辛壬癸丁丙乙")

TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]

# Con số dự án đã đo trước (kế hoạch); phân bố số cung 门迫 → số bàn
KY_VONG_NGAM = {"sao_phuc": 240, "mon_phuc": 240, "ca_hai_phuc": 134, "sao_phan": 120, "mon_phan": 120, "ca_hai_phan": 20,
                "mot_cung_hai_can": 1080}
KY_VONG_BUC = {0: 360, 1: 240, 2: 240, 3: 120, 4: 120}
# Hai bộ trụ cố định cho nhóm 2 (năm, tháng, ngày)
BO_TRU_CO_DINH = (("乙亥", "壬午", "癸酉"), ("甲子", "丙寅", "戊辰"))
# Cặp chữ OCR hay nhầm, chuẩn hóa trước khi so
CHUAN_OCR = str.maketrans({"王": "壬", "已": "巳", "于": "干"})
NGUONG_KHOA = 0.85
LECH_TRANG = {"TKCM": 20, "KNCM": 28}


@lru_cache(maxsize=None)
def ban_thu(i: int):
    """Bàn thứ i của TAT_CA_BAN (lập một lần, dùng lại)."""
    d, c, g = TAT_CA_BAN[i]
    return lap_ban(d, c, g)


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 1 — tự tính từ ô bàn
# ---------------------------------------------------------------------------------------------------------------
def tu_tinh(ban) -> dict:
    """Tự tính các số đo của một bàn từ ô (chỉ dùng thien_sao, mon, thien_can, thien_can_ky, dia_can; 8 cung ngoài)."""
    o = {p: ban[p] for p in VONG_8}
    sao_p = {p for p in VONG_8 if o[p].thien_sao == SAO_GOC[p]}
    mon_p = {p for p in VONG_8 if o[p].mon == MON_GOC[p]}
    sao_f = {p for p in VONG_8 if o[p].thien_sao == SAO_GOC[DOI[p]]}
    mon_f = {p for p in VONG_8 if o[p].mon == MON_GOC[DOI[p]]}
    hai_can = [p for p in range(1, 10) if p != 5 and o.get(p) is not None and o[p].thien_can_ky]
    buc = {p for p in VONG_8 if KHAC[HANH_MON[o[p].mon]] == HANH_CUNG[p]}
    return {"sao_phuc": sao_p, "mon_phuc": mon_p, "sao_phan": sao_f, "mon_phan": mon_f,
            "cung_hai_can": hai_can, "mon_buc": buc,
            "ban_sao_phuc": len(sao_p) == 8, "ban_mon_phuc": len(mon_p) == 8,
            "ban_sao_phan": len(sao_f) == 8, "ban_mon_phan": len(mon_f) == 8}


def thong_ke(danh_sach_tu_tinh) -> dict:
    """Gộp số đo của nhiều bàn: số bàn phục / phản ngâm, số bàn đúng 1 cung 2 can, phân bố số cung 门迫."""
    tk = Counter()
    buc = Counter()
    for t in danh_sach_tu_tinh:
        tk["sao_phuc"] += t["ban_sao_phuc"]
        tk["mon_phuc"] += t["ban_mon_phuc"]
        tk["ca_hai_phuc"] += t["ban_sao_phuc"] and t["ban_mon_phuc"]
        tk["sao_phan"] += t["ban_sao_phan"]
        tk["mon_phan"] += t["ban_mon_phan"]
        tk["ca_hai_phan"] += t["ban_sao_phan"] and t["ban_mon_phan"]
        tk["mot_cung_hai_can"] += len(t["cung_hai_can"]) == 1
        tk["tong"] += 1
        buc[len(t["mon_buc"])] += 1
    return {"ngam": dict(tk), "buc": dict(buc)}


def kiem_thong_ke(tk: dict, ky_vong_ngam=KY_VONG_NGAM, ky_vong_buc=KY_VONG_BUC) -> list:
    """So thống kê tự tính với số dự án đã đo; trả danh sách (tên, đo, kỳ vọng) lệch."""
    lech = []
    for k, v in ky_vong_ngam.items():
        if tk["ngam"].get(k, 0) != v:
            lech.append((k, tk["ngam"].get(k, 0), v))
    for k in sorted(set(ky_vong_buc) | set(tk["buc"])):
        if tk["buc"].get(k, 0) != ky_vong_buc.get(k, 0):
            lech.append((f"mon_buc_{k}_cung", tk["buc"].get(k, 0), ky_vong_buc.get(k, 0)))
    return lech


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 2 — hợp lệ của ô bàn; so với nhãn L3 / L4
# ---------------------------------------------------------------------------------------------------------------
def kiem_hop_le(ban) -> list:
    """Mỗi bàn: 8 môn khác nhau đủ bộ; 9 sao (8 + 禽 gửi) khác nhau đủ bộ; 8 thần khác nhau đủ bộ; thiên can (kể cả can
    đi cùng 禽) là hoán vị 9 can của địa bàn. Trả danh sách lỗi (chuỗi)."""
    loi = []
    o = {p: ban[p] for p in range(1, 10)}
    mon = [o[p].mon for p in VONG_8]
    if len(set(mon)) != 8 or set(mon) != TAM_MON:
        loi.append(f"môn không phải hoán vị 8 môn: {''.join(mon)}")
    if any(o[p].mon for p in (5,)):
        loi.append("Trung 5 có môn")
    sao = [o[p].thien_sao for p in VONG_8] + [o[p].thien_sao_ky for p in VONG_8 if o[p].thien_sao_ky]
    if len(sao) != 9 or len(set(sao)) != 9 or set(sao) != CIN_SAO:
        loi.append(f"sao không phải hoán vị 9 sao (kể cả 禽 gửi): {''.join(sao)}")
    than = [o[p].thien_than for p in VONG_8]
    if len(set(than)) != 8 or set(than) != TAM_THAN:
        loi.append(f"thần không phải hoán vị 8 thần: {''.join(than)}")
    thien = [o[p].thien_can for p in VONG_8] + [o[p].thien_can_ky for p in VONG_8 if o[p].thien_can_ky]
    dia = [o[p].dia_can for p in range(1, 10)]
    if sorted(dia) != DIA_CAN_9:
        loi.append(f"địa can không đủ 9 can: {''.join(dia)}")
    if sorted(thien) != sorted(dia):
        loi.append(f"thiên can không phải hoán vị địa can: thiên {''.join(sorted(thien))} / địa {''.join(sorted(dia))}")
    return loi


def _cung_nhan(nc, ten: str, lop: str) -> set:
    """Tập cung mà L3 gắn nhãn `ten` cho một đối tượng thuộc lớp `lop` (sao / mon)."""
    return {p for p in VONG_8 if any(t.ten == ten and t.doi_tuong.startswith(lop + ":") for t in nc.trang_thai[p])}


def so_nhan_may(ban, nc) -> list:
    """So tự tính với nhãn L3 (từng cung và cả bàn) và L4 (cả bàn, 门迫). Trả danh sách lỗi."""
    t = tu_tinh(ban)
    loi = []
    for ten, lop, khoa in (("伏吟", "sao", "sao_phuc"), ("伏吟", "mon", "mon_phuc"),
                           ("反吟", "sao", "sao_phan"), ("反吟", "mon", "mon_phan")):
        may = _cung_nhan(nc, ten, lop)
        if may != t[khoa]:
            loi.append(f"L3 {ten} {lop}: máy gắn ở {sorted(may)}, tự tính {sorted(t[khoa])}")
    # cả bàn (L3)
    for ten, tap, khoa_sao, khoa_mon in (("phục", nc.trang_thai.phuc_ngam, "ban_sao_phuc", "ban_mon_phuc"),
                                         ("phản", nc.trang_thai.phan_ngam, "ban_sao_phan", "ban_mon_phan")):
        mong = {x for x, k in (("sao", khoa_sao), ("mon", khoa_mon)) if t[k]}
        if set(tap) != mong:
            loi.append(f"L3 cả bàn {ten} ngâm: máy {sorted(tap)}, tự tính {sorted(mong)}")
    # L4: dòng cả bàn L4D-HC-23 (phục), L4D-HC-24 (phản): số dòng = số phần (sao, môn) tự tính
    for ma, ten, k1, k2 in (("L4D-HC-23", "phục", "ban_sao_phuc", "ban_mon_phuc"), ("L4D-HC-24", "phản", "ban_sao_phan", "ban_mon_phan")):
        may = sum(1 for c in nc.cach_cuc.toan_ban if c.quy_tac == ma)
        mong = int(t[k1]) + int(t[k2])
        if may != mong:
            loi.append(f"L4 {ma} ({ten} ngâm cả bàn): máy {may} dòng, tự tính {mong}")
    # 门迫: cung có dòng L4D-HC-22 ⇔ tự tính
    buc_may = {p for p in VONG_8 if any(c.quy_tac == "L4D-HC-22" for c in nc.cach_cuc[p])}
    if buc_may != t["mon_buc"]:
        loi.append(f"L4 门迫: máy ở {sorted(buc_may)}, tự tính {sorted(t['mon_buc'])}")
    return loi


def quet_nhom_1_2(ds_bo_tru=BO_TRU_CO_DINH, ban_ids=None) -> dict:
    """Chạy nhóm 1 + 2 trên các bàn: trả {tk, lech_tk, loi_hop_le, loi_nhan, so_ban, so_lan_nhan}."""
    ids = list(range(len(TAT_CA_BAN))) if ban_ids is None else list(ban_ids)
    tts = [tu_tinh(ban_thu(i)) for i in ids]
    tk = thong_ke(tts)
    kq = {"tk": tk, "so_ban": len(ids), "loi_hop_le": [], "loi_nhan": [], "so_lan_nhan": 0}
    for i in ids:
        for l in kiem_hop_le(ban_thu(i)):
            kq["loi_hop_le"].append((TAT_CA_BAN[i], l))
    for (nam, thang, ngay) in ds_bo_tru:
        for i in ids:
            nc = NguCanhDB(ban_thu(i), nam, thang, ngay)
            kq["so_lan_nhan"] += 1
            for l in so_nhan_may(ban_thu(i), nc):
                kq["loi_nhan"].append((TAT_CA_BAN[i], (nam, thang, ngay), l))
    return kq


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 3 — bảng quy tắc L5 Dương Bàn so với bản chữ
# ---------------------------------------------------------------------------------------------------------------
def doc_bang_l5(duong_dan: Path = BANG_L5) -> list:
    with open(duong_dan, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["ma"].startswith("L5D-")]


def nap_trang(sach: str) -> dict:
    """trang_pdf → chữ (gộp nếu một trang có nhiều dòng)."""
    kq = defaultdict(str)
    with open(VAN_BAN / sach / f"{sach}.trang.jsonl", encoding="utf-8") as f:
        for dong in f:
            if dong.strip():
                j = json.loads(dong)
                kq[int(j["trang_pdf"])] += "\n" + j["chu"]
    return dict(kq)


def _han(s: str) -> str:
    """Chỉ giữ chữ Hán, chuẩn hóa vài cặp OCR hay nhầm."""
    return "".join(re.findall(r"[㐀-鿿]", s)).translate(CHUAN_OCR)


def ty_le_khoa(khoa: str, chu: str) -> float:
    """Tỉ lệ ký tự Hán của khóa tìm thấy theo đúng thứ tự trong `chu` (1.0 nếu khóa là chuỗi con)."""
    k, c = _han(khoa), _han(chu)
    if not k:
        return 0.0
    if k in c:
        return 1.0
    kh = SequenceMatcher(None, k, c, autojunk=False)
    return sum(b.size for b in kh.get_matching_blocks()) / len(k)


def kiem_bang_quy_tac(dong: list, trang_theo_sach: dict, nguong: float = NGUONG_KHOA) -> list:
    """Trả danh sách (mã, lý do) cho dòng không đạt. `trang_theo_sach`: {sách: {trang_pdf: chữ}}."""
    loi = []
    for r in dong:
        ma = r["ma"]
        s = r["sach"]
        if s not in LECH_TRANG:
            loi.append((ma, f"sách {s!r} không thuộc TKCM / KNCM"))
            continue
        m = re.fullmatch(r"tr\.pdf (\d+)(?:\s*[–-]\s*(\d+))?", r["vi_tri"].strip())
        if not m:
            loi.append((ma, f"vi_tri không dạng 'tr.pdf N' hay 'tr.pdf N–M': {r['vi_tri']!r}"))
            continue
        n = int(m.group(1))
        n2 = int(m.group(2)) if m.group(2) else n
        if n2 < n:
            loi.append((ma, f"khoảng trang ngược: {r['vi_tri']!r}"))
            continue
        lech = LECH_TRANG[s]
        mong = str(n - lech) if n2 == n else f"{n - lech}–{n2 - lech}"
        if re.sub(r"\s*-\s*", "–", r["trang_in"].strip()) != mong:
            loi.append((ma, f"trang_in {r['trang_in']!r} ≠ {mong} (= {r['vi_tri']} − {lech})"))
        khoa = r["khoa_tra"].strip()
        if not khoa:
            loi.append((ma, "khoa_tra rỗng"))
            continue
        trang = trang_theo_sach.get(s, {})
        chu = "\n".join(trang.get(x, "") for x in (n - 1, n, n + 1))
        if not chu.strip():
            loi.append((ma, f"không có chữ của trang {n - 1}–{n2 + 1} trong bản chữ {s}"))
            continue
        t = ty_le_khoa(khoa, chu)
        if t < nguong:
            loi.append((ma, f"khoa_tra {khoa!r} chỉ khớp {t:.0%} trên {s} tr.pdf {n}–{n2} ±1"))
    return loi


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 4 — mục dụng thần
# ---------------------------------------------------------------------------------------------------------------
def _dung_than():
    from kmdg import l5_duong_ban_dung_than as D
    return D


def ma_cau_trong_ma(D=None) -> dict:
    """{mã câu / mã xem / mã ngoại lệ / mã vai: mã mục} của mọi mục trong mã."""
    D = D or _dung_than()
    kq = {}
    for m in D.MUC_DB:
        ds = [D.ma_vai(m)] + [c.ma for c in m.cau] + [x.ma for x in m.xem] + [n[0] for c in m.cau for n in c.ngoai_le]
        for ma in ds:
            kq[ma] = m.ma
    return kq


def kiem_ma_va_bang(ma_trong_ma: dict, dong: list) -> dict:
    """So mã trong mã với dòng bảng. Trả {thieu_dong, dong_thua, trung_dong}:
    thieu_dong: mã trong mã không có đúng một dòng; dong_thua: dòng bảng có tiền tố của một mục mà mã không có;
    trung_dong: mã dòng xuất hiện nhiều lần trong bảng."""
    dem = Counter(r["ma"] for r in dong)
    thieu = sorted(ma for ma in ma_trong_ma if dem.get(ma, 0) != 1)
    # mục "DB-XX" → tiền tố "L5D-XX-"; ma_trong_ma có giá trị là mã mục
    tien_to = {"L5D-" + muc.split("-", 1)[1] + "-" for muc in set(ma_trong_ma.values())}
    thua = sorted(r["ma"] for r in dong if any(r["ma"].startswith(t) for t in tien_to) and r["ma"] not in ma_trong_ma)
    return {"thieu_dong": thieu, "dong_thua": thua, "trung_dong": sorted(ma for ma, n in dem.items() if n > 1)}


def bo_tru_cua(i: int, k: int):
    from cong_cu.quet_1080 import tru_cua
    return tru_cua(i, k)


def quet_muc(so_bo_tru: int = 3, ban_ids=None, ds_muc=None, D=None) -> dict:
    """Chạy luan_doan_muc cho mọi mục × bàn × bộ trụ. Trả {loi, trang_thai_la, dem, so_lan}.
    dem[(mục, mã câu)] = [áp, không áp, không xét]; ngoại lệ ghi dạng (mục, mã ngoại lệ)."""
    D = D or _dung_than()
    ids = list(range(len(TAT_CA_BAN))) if ban_ids is None else list(ban_ids)
    muc = [m.ma for m in D.MUC_DB] if ds_muc is None else list(ds_muc)
    ten_tt = {"ap": 0, "khong_ap": 1, "khong_xet": 2}
    dem = defaultdict(lambda: [0, 0, 0])
    loi, la, so_lan = [], [], 0
    for m in D.MUC_DB:
        if m.ma in muc:
            for c in m.cau:
                dem[(m.ma, c.ma)]
                for n in c.ngoai_le:
                    dem[(m.ma, n[0])]
    for k in range(so_bo_tru):
        for i in ids:
            nam, thang, ngay, sinh = bo_tru_cua(i, k)
            # bước 4 (3a): thêm năm sinh bên nam / bên nữ để câu so hai cung DB-HN (L5D-HN-09…13) được chạy
            nu = LUC_THAP[(LUC_THAP.index(sinh) * 7 + 11 + 13 * (i % 18)) % 60]
            nc = NguCanhDB(ban_thu(i), nam, thang, ngay, nam_menh=sinh, nam_sinh_nam=sinh, nam_sinh_nu=nu)
            for ma in muc:
                so_lan += 1
                try:
                    kq = D.luan_doan_muc(nc, ma)
                except Exception as e:  # noqa: BLE001 — cần bắt mọi lỗi để liệt kê
                    if len(loi) < 200:
                        loi.append((TAT_CA_BAN[i], k, ma, f"{type(e).__name__}: {str(e)[:120]}"))
                    continue
                for c in kq.cau:
                    if c.trang_thai not in ten_tt:
                        la.append((TAT_CA_BAN[i], k, ma, c.ma, c.trang_thai))
                    else:
                        dem[(ma, c.ma)][ten_tt[c.trang_thai]] += 1
                    for nl in c.ngoai_le:
                        if nl[2] not in ten_tt:
                            la.append((TAT_CA_BAN[i], k, ma, nl[0], nl[2]))
                        else:
                            dem[(ma, nl[0])][ten_tt[nl[2]]] += 1
    return {"loi": loi, "trang_thai_la": la, "dem": dict(dem), "so_lan": so_lan}


def phan_loai_cau(dem: dict) -> dict:
    """Từ bảng đếm: 'khong_bao_gio_ap' (áp = 0 mà có ít nhất một lần chạy) và 'luon_ap' (áp trên mọi lần chạy)."""
    khong, luon, khong_chay = [], [], []
    for key, (a, b, c) in sorted(dem.items()):
        tong = a + b + c
        if tong == 0:
            khong_chay.append(key)
        elif a == 0:
            khong.append((key, b, c))
        elif a == tong:
            luon.append((key, tong))
    return {"khong_bao_gio_ap": khong, "luon_ap": luon, "khong_chay": khong_chay}


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 5 — Phi Bàn bị từ chối
# ---------------------------------------------------------------------------------------------------------------
def kiem_chan_phi_ban(ham_chay, ds_muc: list, ngu_canh_phi: list) -> list:
    """`ham_chay(nc, ma_muc)` gọi luan_doan_muc. Với mỗi mục × ngữ cảnh Phi Bàn phải ném LoiKmdg (ToHopCam).
    Trả danh sách (mục, tên ngữ cảnh, kết quả) không chặn: 'không ném lỗi' hoặc lỗi khác loại."""
    khong_chan = []
    for ten, nc in ngu_canh_phi:
        for ma in ds_muc:
            try:
                ham_chay(nc, ma)
            except ToHopCam:
                continue
            except LoiKmdg as e:
                khong_chan.append((ma, ten, f"lỗi kmdg khác ToHopCam: {type(e).__name__}"))
            except Exception as e:  # noqa: BLE001
                khong_chan.append((ma, ten, f"lỗi không phải ToHopCam: {type(e).__name__}: {str(e)[:80]}"))
            else:
                khong_chan.append((ma, ten, "không ném lỗi"))
    return khong_chan


def ngu_canh_phi_ban(mau=(("阳", 1, "甲子"), ("阴", 5, "丙寅"), ("阳", 9, "癸亥"))) -> list:
    """Ngữ cảnh lập từ bàn Phi Bàn: (a) bàn Phi Bàn trần, (b) NguCanh Phi Bàn, (c) NguCanhDB(bàn Phi Bàn) —
    (c) tự ném ở khâu dựng; khi đó trả một đối tượng đánh dấu để bước gọi vẫn ném ToHopCam thật."""
    from kmdg.l2_phi_ban import lap_ban as lap_phi
    from kmdg.l5_yeu_to import NguCanh
    ds = []
    for d, c, g in mau:
        ban = lap_phi(d, c, g)
        ds.append((f"BanPhiBan {d}{c} {g}", ban))
        ds.append((f"NguCanh(Phi) {d}{c} {g}", NguCanh(ban, "乙亥", "壬午", "癸酉")))
    return ds


def chay_nhom_5(D=None) -> dict:
    D = D or _dung_than()
    ds_muc = [m.ma for m in D.MUC_DB]
    ngu = ngu_canh_phi_ban()
    khong = kiem_chan_phi_ban(D.luan_doan_muc, ds_muc, ngu)
    # lối (c): dựng NguCanhDB từ bàn Phi Bàn phải ném ToHopCam ngay khi dựng
    from kmdg.l2_phi_ban import lap_ban as lap_phi
    khong_dung = []
    for d, c, g in (("阳", 1, "甲子"), ("阴", 5, "丙寅")):
        try:
            NguCanhDB(lap_phi(d, c, g), "乙亥", "壬午", "癸酉")
        except ToHopCam:
            continue
        except Exception as e:  # noqa: BLE001
            khong_dung.append((f"NguCanhDB(Phi {d}{c} {g})", f"lỗi không phải ToHopCam: {type(e).__name__}"))
        else:
            khong_dung.append((f"NguCanhDB(Phi {d}{c} {g})", "không ném lỗi"))
    return {"so_muc": len(ds_muc), "so_ngu_canh": len(ngu), "khong_chan": khong, "khong_chan_dung": khong_dung}


# ---------------------------------------------------------------------------------------------------------------
# Chạy toàn bộ, in bảng, ghi báo cáo
# ---------------------------------------------------------------------------------------------------------------
def chay_tat_ca(ban_ids=None, so_bo_tru: int = 3, ds_muc=None) -> dict:
    t0 = time.time()
    kq = {}
    kq["n12"] = quet_nhom_1_2(ban_ids=ban_ids)
    kq["lech_tk"] = kiem_thong_ke(kq["n12"]["tk"]) if ban_ids is None else None
    dong = doc_bang_l5()
    kq["so_dong_l5d"] = len(dong)
    kq["loi_bang"] = kiem_bang_quy_tac(dong, {s: nap_trang(s) for s in LECH_TRANG})
    D = _dung_than()
    kq["ma_va_bang"] = kiem_ma_va_bang(ma_cau_trong_ma(D), dong)
    kq["so_ma_cau"] = len(ma_cau_trong_ma(D))
    kq["so_muc"] = len(D.MUC_DB)
    kq["muc"] = quet_muc(so_bo_tru, ban_ids, ds_muc, D)
    kq["phan_loai"] = phan_loai_cau(kq["muc"]["dem"])
    kq["n5"] = chay_nhom_5(D)
    kq["giay"] = round(time.time() - t0, 1)
    return kq


def bang_ket_qua(kq: dict) -> list:
    """Danh sách (bất biến, số đo, đạt?) để in bảng và ghi báo cáo."""
    n12, mb, mu, n5 = kq["n12"], kq["ma_va_bang"], kq["muc"], kq["n5"]
    tk = n12["tk"]
    hang = []
    if kq["lech_tk"] is not None:
        hang.append(("1. Phục / phản ngâm, cung 2 can, 门迫 trùng số đã đo trước",
                     f"{tk['ngam']} | 门迫 {dict(sorted(tk['buc'].items()))} | lệch: {kq['lech_tk'] or 'không'}", not kq["lech_tk"]))
    else:
        hang.append(("1. Thống kê (tập con bàn, không so số 1.080)", f"{tk['ngam']} | 门迫 {dict(sorted(tk['buc'].items()))}", True))
    hang.append(("2a. Mỗi bàn: 8 môn / 9 sao / 8 thần hợp lệ, thiên can là hoán vị địa can",
                 f"{n12['so_ban']} bàn, {len(n12['loi_hop_le'])} lỗi", not n12["loi_hop_le"]))
    hang.append(("2b. Nhãn L3 / L4 khớp tự tính (phục, phản ngâm, 门迫)",
                 f"{n12['so_lan_nhan']} lượt (bàn × bộ trụ), {len(n12['loi_nhan'])} lệch", not n12["loi_nhan"]))
    hang.append(("3. Bảng L5D-: sách, trang_in, khoa_tra có thật trang N±1",
                 f"{kq['so_dong_l5d']} dòng, {len(kq['loi_bang'])} dòng không đạt", not kq["loi_bang"]))
    hang.append(("4a. Mã câu trong mã ↔ đúng 1 dòng bảng; dòng bảng của mục đều có câu",
                 f"{kq['so_ma_cau']} mã / {kq['so_muc']} mục; thiếu dòng {len(mb['thieu_dong'])}, dòng thừa {len(mb['dong_thua'])}, "
                 f"dòng trùng {len(mb['trung_dong'])}", not (mb["thieu_dong"] or mb["dong_thua"] or mb["trung_dong"])))
    hang.append(("4b. luan_doan_muc không lỗi, trạng thái ∈ {ap, khong_ap, khong_xet}",
                 f"{mu['so_lan']} lượt gọi, {len(mu['loi'])} lỗi, {len(mu['trang_thai_la'])} trạng thái lạ",
                 not (mu["loi"] or mu["trang_thai_la"])))
    hang.append(("5. Phi Bàn bị từ chối ở luan_doan_muc",
                 f"{n5['so_muc']} mục × {n5['so_ngu_canh']} ngữ cảnh; không chặn {len(n5['khong_chan'])}; "
                 f"dựng NguCanhDB(Phi) không chặn {len(n5['khong_chan_dung'])}", not (n5["khong_chan"] or n5["khong_chan_dung"])))
    return hang


def in_bang(kq: dict) -> bool:
    ok = True
    for ten, so_do, dat in bang_ket_qua(kq):
        print(f"[{'Đạt' if dat else 'Không đạt':9}] {ten}\n             {so_do}")
        ok &= dat
    return ok


def viet_bao_cao(kq: dict, duong_dan: Path) -> None:
    hang = bang_ket_qua(kq)
    pl = kq["phan_loai"]
    L = ["# Quét bất biến Dương Bàn (script độc lập)", "",
         f"Script: `ma-nguon/cong_cu/quet_bat_bien_duong_ban.py`. Thời gian chạy {kq['giay']} giây.", "",
         "| Bất biến | Số đo | Kết quả |", "|---|---|---|"]
    for ten, so_do, dat in hang:
        L.append(f"| {ten} | {so_do.replace('|', '/')} | {'Đạt' if dat else 'Không đạt'} |")
    L += ["", "## Chi tiết lỗi (nếu có)", ""]
    for ten, ds in (("Hợp lệ ô bàn", kq["n12"]["loi_hop_le"][:30]), ("Nhãn L3 / L4 lệch", kq["n12"]["loi_nhan"][:30]),
                    ("Bảng L5D- không đạt", kq["loi_bang"][:80]), ("Lỗi luan_doan_muc", kq["muc"]["loi"][:30]),
                    ("Trạng thái lạ", kq["muc"]["trang_thai_la"][:30]), ("Phi Bàn không chặn", kq["n5"]["khong_chan"][:30] + kq["n5"]["khong_chan_dung"])):
        L.append(f"- {ten}: {len(ds) if ds else 0} dòng hiển thị")
        for x in ds:
            L.append(f"  - {x}")
    mb = kq["ma_va_bang"]
    L += ["", f"Mã trong mã thiếu / sai dòng: {mb['thieu_dong']}", f"Dòng bảng thừa: {mb['dong_thua']}",
          f"Dòng trùng mã: {mb['trung_dong']}", "",
          f"## Câu không bao giờ áp ({len(pl['khong_bao_gio_ap'])}) trên bàn × 3 bộ trụ", "",
          "Chỉ liệt kê, không đánh giá. Số trong ngoặc: lần không áp, lần không xét.", ""]
    for (muc, ma), b, c in pl["khong_bao_gio_ap"]:
        L.append(f"- {ma} ({muc}): {b}, {c}")
    L += ["", f"## Câu luôn áp ({len(pl['luon_ap'])})", ""]
    for (muc, ma), n in pl["luon_ap"]:
        L.append(f"- {ma} ({muc}): {n} lần")
    if pl["khong_chay"]:
        L += ["", f"## Câu không được đánh giá lần nào ({len(pl['khong_chay'])})", ""] + [f"- {k}" for k in pl["khong_chay"]]
    L += ["", "## Dòng bảng khóa không thấy trên trang N±1", ""]
    L += [f"- {ma}: {ly}" for ma, ly in kq["loi_bang"]] or ["(không có)"]
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    duong_dan.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bao-cao", default=str(BAO_CAO_MAC_DINH), help="tệp .md ghi báo cáo ('' = không ghi)")
    ap.add_argument("--buoc", type=int, default=1, help="lấy 1 bàn mỗi N bàn (1 = đủ 1.080; chỉ để chạy thử nhanh)")
    a = ap.parse_args(argv)
    ids = None if a.buoc == 1 else range(0, len(TAT_CA_BAN), a.buoc)
    kq = chay_tat_ca(ban_ids=ids)
    ok = in_bang(kq)
    if a.bao_cao and a.buoc == 1:
        viet_bao_cao(kq, Path(a.bao_cao))
        print(f"Đã ghi {a.bao_cao}")
    print("KẾT QUẢ:", "ĐẠT" if ok else "KHÔNG ĐẠT", f"({kq['giay']} giây)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

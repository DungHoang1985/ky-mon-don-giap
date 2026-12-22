# -*- coding: utf-8 -*-
"""SD-2 (ke-hoach/KE_HOACH_LOI_LUAN_SUY_DIEN.md bản 2 mục 4; tiêu chí bao-cao/luot-sd/SD2_TIEU_CHI.md): MẪU THỬ hai bộ suy diễn
lời luận khi sách không có câu kết luận. CHƯA ghép vào lời luận (SD-3), chưa chép web — không tệp nào của engine gọi mô-đun này.
Bản SD-2b: sửa theo kiểm toán Gemini 10/12/2026 (bao-cao/kiem-toan-ai/2026-12-10-sd2-cong-thuc/XU-LY.md, mã điểm "G…").

Hai bộ:
- Phi Bàn (Kỳ Môn Chỉ Quy — CQ) và Dương Bàn (Thần Kỳ Chi Môn — TKCM): **điểm cung** của từng vai (mẫu LL-SD-01) + **quan hệ hai
  cung** giữa cung vai `ta` và cung vai khác theo ngũ hành cung (mẫu LL-SD-02). Phi Bàn lấy lời CQ tr.in 12, 14, 15 (L5-CK-02,
  02B, 03; SD0 mục 6a); Dương Bàn lấy bảng kế hoạch 4.2, căn cứ TKCM tr.in 159 (tr.pdf 179, nhìn ngang), khuôn K2 / K3 (SD0 mục 5,
  6b), ví dụ tr.in 242.
- Minh Pháp (Kỳ Môn Minh Pháp — MP-LD): điểm cung dụng thần theo bảng tr.6 (L5M-SD-01…04) + **trục năm mệnh / can giờ** (mẫu
  LL-SD-03, MP-LD tr.8–9): có năm sinh thì dụng thần ↔ năm mệnh là trục chính, can giờ ↔ năm mệnh phụ (G4); chưa có năm sinh thì chỉ
  việc đối kháng xét can giờ với cung chủ (地乙) / khách (天乙) (L5M-CK-03, 04), việc khác chỉ có điểm cung.

Vai và cực tính: `quy-tac/cuc_tinh_vai.csv` (SD-1). Cửa / sao / thần tốt xấu: `kmdg/bang_tot_xau.py` (SD-1). Không mượn sách
hệ khác (CLAUDE.md quy tắc 2).

Đầu ra `suy_dien_*` = {nghieng: 'tot' | 'xau' | 'lan' | None, diem: số chuẩn hóa [-1, 1], phan: {cung, quan_he, duong, am}, y: [ý],
chan: [ý chặn], hai_phia: {phía: kết quả} (việc đối kháng chưa chọn phía)}; None khi việc kiểu `mo_ta` (không suy diễn).
Mỗi ý: {vai, cung, yeu_to, diem, ma, loi}; `ma` là mã quy tắc có trang (bảng quy tắc) hoặc mẫu `LL-SD-…` (MAU_SD).
"""
import csv
from dataclasses import dataclass, field
from pathlib import Path

from . import bang_tot_xau as B
from .co_so import HANH_CUNG, HANH_MON, HANH_SAO, KHAC, SINH
from .loi_luan import VUONG_5

GOC = Path(__file__).resolve().parents[2]
TEP_CUC_TINH = GOC / "quy-tac" / "cuc_tinh_vai.csv"

# Mẫu suy luận của lượt SD (vào loi_luan.MAU ở SD-3)
MAU_SD = {
    "LL-SD-01": "Điểm cung một vai: vượng suy cung, cửa / sao / thần tốt xấu theo sách của hệ (sao theo bậc sách), cách tốt / xấu, "
                "cửa bị bức / chế, nhập mộ / kích hình, Không vong (kế hoạch suy diễn mục 4.1; SD-2b)",
    "LL-SD-02": "Quan hệ hai cung (ngũ hành cung) giữa phía người hỏi và vai khác, chiều điểm theo cực tính vai — mở rộng lời chủ "
                "khách CQ tr.in 12, 14, 15 (Phi Bàn) / nhìn ngang TKCM tr.in 159 (Dương Bàn) sang cặp vai (kế hoạch mục 4.2)",
    "LL-SD-03": "Minh Pháp: dụng thần / can giờ sinh, khắc, rút khí cung năm mệnh; can giờ với chủ, khách ở việc đối kháng "
                "(MP-LD tr.8–9; kế hoạch mục 4.3)",
    "LL-SD-04": "Gộp: trung bình hai phần đã chuẩn hóa, ngưỡng khóa bằng kiểm chứng bóng; lẫn khi phần tốt và phần xấu cùng ≥ 3 "
                "hoặc hai phần ngược nhau mạnh (kế hoạch mục 4.4; SD-2b)",
    "LL-SD-05": "Chặn: cung phía người hỏi hoặc thứ cần đạt Không vong theo giờ → không cho nghiêng tốt (kế hoạch mục 4.1)",
}

VUONG = VUONG_5   # 旺相 +1, 休囚死废 −1 (bảng chung của lời luận, loi_luan.VUONG_5)
MA_VUONG = {"PB": "L3-VS-01", "DB": "L3D-VS-01", "MP": "L3M-VS-02"}
MA_KHONG = {"PB": "L3-TK-02", "DB": "L3D-TK-02", "MP": "L3M-TK-01"}
TRAN_CUA_SAO_THAN_CACH = 3      # kế hoạch 4.1: trần chung cửa + sao + thần + cách
MAX_CUNG = 4.0                  # G7: biên đối xứng — dương tối đa vượng 1 + trần 3; âm cắt ở −4
MAX_QH = 2.0
NGUONG = 0.25                   # mặc định; ngưỡng từng hệ ở NGUONG_HE (chọn trên tập chỉnh, phan_tich_sd2.py)
NGUONG_HE = {"PB": 0.25, "DB": 0.25, "MP": 0.25}
LAN_MOI_BEN = 3                 # kế hoạch 4.4: phần dương ≥ 3 và phần âm ≥ 3 → lẫn
LAN_HAI_PHAN = 0.4              # G7: hai phần ngược dấu, phần nhỏ hơn ≥ 0,4 → lẫn

# Cách L4 trùng bản chất với yếu tố khác (khử trùng, kế hoạch 4.1): cửa bức chế; nhập mộ / kích hình tính một lần ở yếu tố riêng
CACH_BUC_CHE = {"PB": {"L4-HC-25"}, "DB": {"L4D-HC-22"}}
CACH_MO_HINH = {"PB": {"L4-HC-19", "L4-HC-20", "L4-HC-21", "L4-HC-22"}, "DB": {"L4D-HC-18", "L4D-HC-19", "L4D-HC-20", "L4D-HC-21"}}
# Việc cầu danh Phi Bàn: CQ tr.in 15 「惟战则得胜，求名得就」 — ta khắc thứ cần đạt vẫn được (L5-CK-02), trừ khi ta suy (G3)
CAU_DANH_PB = frozenset(("DT-WV", "DT-ZR", "DT-QG", "DT-KC", "DT-XH", "DT-TS", "DT-SK", "DT-DS", "DT-WK", "DT-CJ", "DT-TC"))
# G8: bậc sao theo chữ sách — 小吉 / 小凶 / 次吉 / 次凶 nửa điểm (CQ tr.in 8, MP-LD tr.6, TKCM tr.in 116)
SAO_NUA = {"PB": {"冲", "任", "英", "柱"}, "MP": {"冲", "任", "英", "柱"}, "DB": {"冲"}}
# G6, G8: thần Phi Bàn nửa điểm (bảng tổng hợp từ phép tám tướng tr.in 192, CQ không có bảng riêng cho 9 thần); kỳ nghi Minh Pháp
# nửa điểm (「总言」 — lời chung, 5 hung / 3 cát)
TRONG_SO_THAN = {"PB": 0.5, "DB": 1.0, "MP": 1.0}
TRONG_SO_KY_NGHI = 0.5

# Dấu điểm cung theo cực tính (G10: muc_tieu không chấm điểm cung — kẻ trốn mạnh là khó bắt, con nợ mạnh chưa chắc chịu trả; chỉ xét
# quan hệ với ta). Trọng số vai: vai chính (dung_than của mục) 1, vai phụ 0,5 (G10).
TRONG_SO_CUNG = {"ta": 1.0, "mong_dat": 1.0, "mong_hop": 1.0, "thuoc": 1.0, "phe_ta": 1.0, "muc_tieu": 0.0, "doi": -1.0}
# phe_ta (bước 3–4 B4, anh Dũng chốt 18/12/2026): người cùng phía không phải chính người hỏi — suy diễn xét như thuoc
CUC_PHE_TA = ("thuoc", "phe_ta")
TRONG_SO_PHU = 0.5


# ---------------------------------------------------------------- bảng cực tính
def _doc_cuc_tinh() -> dict:
    """(he, ma_muc) → {kieu, nhay_cam, mp_tr8, phia: {phía: {vai: cuc_tinh}}} — phía '-' khi việc không đổi theo phía."""
    ra = {}
    with open(TEP_CUC_TINH, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            e = ra.setdefault((r["he"], r["ma_muc"]), {"kieu": r["kieu_viec"], "nhay_cam": r["nhay_cam"] == "1",
                                                       "mp_tr8": False, "phia": {}})
            e["phia"].setdefault(r["phia"], {})[r["vai"]] = r["cuc_tinh"]
            if r["ghi_chu"].startswith("MP-tr8"):
                e["mp_tr8"] = True
    return ra


CUC_TINH = _doc_cuc_tinh()


def la_khach(phia: str | None) -> bool:
    """Phía người hỏi là khách (主 / 客 trong tên phía, vd '客', '客队', '被告 (客)')."""
    return bool(phia) and "客" in phia and "主" not in phia


# ---------------------------------------------------------------- dữ liệu một cung (chuẩn hóa ba hệ)
@dataclass
class Cung:
    p: int
    vuong: str | None            # 旺相休囚死 / 废 của cung theo tháng
    mon: str | None
    sao: str | None
    than: str | None
    can: str | None              # can thiên bàn (Minh Pháp xếp kỳ nghi)
    buc_che: str | None          # '迫' (cửa khắc cung) / '制' (cung khắc cửa) / None
    cach: list = field(default_factory=list)     # [(loai 'cat' / 'hung', tên, mã quy tắc)] đã khử trùng
    mo_hinh: list = field(default_factory=list)  # [(tên, mã)] nhập mộ / kích hình
    khong_gio: bool = False
    khong_ngay: bool = False
    than_vuong: str | None = None  # Minh Pháp: vượng suy của thần (朱雀 theo vượng)
    sao_vuong: str | None = None   # Phi Bàn: vượng suy của sao theo tháng (L3-VS-02)


def _buc_che(mon: str | None, p: int) -> str | None:
    if not mon or mon not in HANH_MON or mon == "中":
        return None
    hm, hc = HANH_MON[mon], HANH_CUNG[p]
    return "迫" if KHAC[hm] == hc else "制" if KHAC[hc] == hm else None


def cung_pb(kq, p: int) -> Cung:
    """Cung p của bàn Phi Bàn (KetQua: ban, trang_thai L3, cach_cuc L4)."""
    o, l3, l4 = kq.ban.o[p], kq.trang_thai, kq.cach_cuc
    tts = l3.cung.get(p, ())
    vs = next((t.ten for t in tts if t.quy_tac == "L3-VS-01" and t.doi_tuong == f"cung:{p}"), None)
    sv = next((t.ten for t in tts if t.quy_tac == "L3-VS-02" and t.doi_tuong == f"sao:{o.thien_sao}"), None)
    cach, mo, da = [], [], set()
    for c in l4.cung.get(p, ()):
        if c.loai not in ("cat", "hung") or c.ten in da or not all(ok for _, ok in c.hieu_luc):
            continue
        da.add(c.ten)
        if c.quy_tac in CACH_BUC_CHE["PB"]:
            continue
        (mo.append((c.ten, c.quy_tac)) if c.quy_tac in CACH_MO_HINH["PB"] else cach.append((c.loai, c.ten, c.quy_tac)))
    return Cung(p, vs, o.mon, o.thien_sao, o.thien_than, o.thien_can, _buc_che(o.mon, p), cach, mo,
                any(t.ten == "空" and t.ghi_chu == "theo trụ giờ" for t in tts),
                any(t.ten == "空" and t.ghi_chu == "theo trụ ngày" for t in tts), sao_vuong=sv)


def cung_db(nc, p: int) -> Cung:
    """Cung p của bàn Dương Bàn (NguCanhDB)."""
    from .loi_luan_duong_ban import cach_cung_db
    o, tts = nc.ban[p], nc.trang_thai[p]
    vs = next((t.ten for t in tts if t.doi_tuong == "cung" and t.quy_tac == "L3D-VS-01"), None)
    cach, mo = [], []
    for loai, c in cach_cung_db(nc, p):
        if c.quy_tac in CACH_BUC_CHE["DB"]:
            continue
        ten = c.ten or c.doi_tuong
        (mo.append((ten, c.quy_tac)) if c.quy_tac in CACH_MO_HINH["DB"] else cach.append((loai, ten, c.quy_tac)))
    return Cung(p, vs, o.mon, o.thien_sao, o.thien_than, o.thien_can, _buc_che(o.mon, p), cach, mo,
                any(t.doi_tuong == "cung" and t.ten == "空" and t.ghi_chu == "theo trụ giờ" for t in tts),
                any(t.doi_tuong == "cung" and t.ten == "空" and t.ghi_chu == "theo trụ ngày" for t in tts))


def cung_mp(kq, p: int) -> Cung:
    """Cung p của bàn Minh Pháp (KetQuaMinhPhap). Cách Minh Pháp không xếp tốt / xấu (MP-LD; loi_luan_minh_phap) → không chấm.
    Minh Pháp chỉ lập Không vong theo giờ (L3M-TK-01) nên khong_ngay luôn False (G16). Nhập mộ / kích hình: MP-LD tr.6 không nói →
    không chấm (G8 bác một phần)."""
    from .l5_minh_phap_dung_than import _bac, _mon_cung
    o, tt = kq.ban.ban[p], kq.trang_thai.cung
    mc = _mon_cung(tt, p, o.mon) if o.mon and o.mon != "中" else ""
    return Cung(p, _bac(tt, p), o.mon, o.thien_sao, o.thien_than, o.thien_can, mc if mc in ("迫", "制") else None, [], [],
                any(s.doi_tuong == "cung" and s.quy_tac == "L3M-TK-01" for s in tt[p]), False,
                _bac(tt, p, f"than:{o.thien_than}"))


# ---------------------------------------------------------------- điểm một cung (LL-SD-01)
VO_KHI = {"休", "囚", "死", "废"}


def diem_cung(he: str, c: Cung) -> tuple:
    """(điểm, phần dương, phần âm, [ý]) của cung c theo sách hệ `he` ('PB' / 'DB' / 'MP'). Ý: (yeu_to, diem, ma, loi)."""
    y = []
    if c.vuong in VUONG:
        y.append(("vuong", VUONG[c.vuong], MA_VUONG[he], f"cung ở thế {c.vuong} ({'mạnh' if VUONG[c.vuong] > 0 else 'yếu'} theo mùa)"))
    phan, ngoai = [], []   # phần trong trần ±3 (cửa, sao, thần, kỳ nghi, cách) / phần ngoài trần (bức, mộ, hình)
    xm = B.xep(he, "mon", c.mon) if c.mon in B.BANG[(he, "mon")] else None
    if xm in (B.CAT, B.HUNG):
        d = 1 if xm == B.CAT else -1
        loi = f"cửa {c.mon} {'tốt' if d > 0 else 'xấu'}"
        if c.buc_che == "制":
            # G5: CQ tr.in 8 「宫制其门则不迫」 — cung chế cửa: cửa tốt mất tốt, cửa xấu bị kìm (không phạt thêm)
            d, loi = 0, loi + ", bị cung chế (kìm lại)"
        elif c.buc_che == "迫":
            # CQ tr.in 8 「门制其宫是迫雄」, tr.in 199 「右八门最怕迫制」: cửa tốt mất tốt, thêm −1 ngoài trần; cửa xấu −1 ngoài trần
            d, loi = (0 if d > 0 else d), loi + ", bị bức"
            ngoai.append(("buc", -1, "L3-BC-01" if he == "PB" else B.MA_DONG[(he, "mon")], "cửa bức cung (迫)"))
        phan.append(("mon", d, B.MA_DONG[(he, "mon")], loi))
    xs = B.xep(he, "sao", c.sao) if c.sao else None
    if xs in (B.CAT, B.HUNG):
        d = (1 if xs == B.CAT else -1) * (0.5 if c.sao in SAO_NUA[he] else 1)
        loi = f"sao {c.sao} {'tốt' if d > 0 else 'xấu'}"
        if he == "PB" and xs == B.CAT and c.sao_vuong in VO_KHI:
            # G5: CQ tr.in 8 「劝君不必进前程」 (vế trước 若遇休囚并废没 — lớp chữ rớt 囚, ảnh đã xem ở SD-1) ∩ tr.in 200 「无气…吉者不吉」 — sao tốt không khí mất tốt
            d, loi = 0, loi + f" nhưng không khí ({c.sao_vuong})"
        if he == "MP" and c.sao in HANH_SAO and KHAC[HANH_CUNG[c.p]] == HANH_SAO[c.sao]:
            # G5: MP-LD tr.6 「吉至克宫喜转怒」, 「凶星失地变吉神」 (nguyên chú 「天蓬临于坤艮宫受土之克，何凶之有」) — sao bị cung khắc
            d, loi = 0, loi + ", bị cung khắc (đổi tính)"
        phan.append(("sao", d, B.MA_DONG[(he, "sao")], loi))
    xt = B.xep(he, "than", c.than) if c.than else None
    if xt == B.THEO_VUONG:   # Minh Pháp 朱雀: vượng thì tiểu cát, thất địa thì hung (L5M-SD-03)
        xt = B.CAT if c.than_vuong in ("旺", "相") else B.HUNG if c.than_vuong else None
    if xt in (B.CAT, B.HUNG):
        phan.append(("than", (1 if xt == B.CAT else -1) * TRONG_SO_THAN[he], B.MA_DONG[(he, "than")],
                     f"thần {c.than} {'tốt' if xt == B.CAT else 'xấu'}"))
    if he == "MP":
        xk = B.xep("MP", "ky_nghi", c.can) if c.can in B.KY_NGHI_MP else None
        if xk in (B.CAT, B.HUNG):
            phan.append(("ky_nghi", (1 if xk == B.CAT else -1) * TRONG_SO_KY_NGHI, "L5M-SD-04",
                         f"can {c.can} {'tốt' if xk == B.CAT else 'xấu'}"))
    for loai, ten, ma in c.cach:
        phan.append(("cach", 1 if loai == "cat" else -1, ma, f"cách {'tốt' if loai == 'cat' else 'xấu'} {ten}"))
    tong_phan = sum(d for _, d, _, _ in phan)
    if abs(tong_phan) > TRAN_CUA_SAO_THAN_CACH:
        y.append(("tran", (TRAN_CUA_SAO_THAN_CACH if tong_phan > 0 else -TRAN_CUA_SAO_THAN_CACH) - tong_phan, "LL-SD-01",
                  f"trần chung cửa, sao, thần, cách ±{TRAN_CUA_SAO_THAN_CACH}"))
    y = y + phan + ngoai
    if c.mo_hinh:
        y.append(("mo_hinh", -1, c.mo_hinh[0][1], "nhập mộ / kích hình: " + ", ".join(t for t, _ in c.mo_hinh)))
    if c.khong_gio:
        y.append(("khong", 0, MA_KHONG[he], "Không vong theo giờ (trống, chưa có lực) — chặn ở bước gộp"))
    elif c.khong_ngay:
        y.append(("khong_ngay", 0, MA_KHONG[he], "Không vong theo ngày (chỉ ghi)"))
    diem = sum(d for _, d, _, _ in y)
    duong = sum(d for k, d, _, _ in y if d > 0 and k != "tran")
    am = -sum(d for k, d, _, _ in y if d < 0 and k != "tran")
    return diem, duong, am, y


# ---------------------------------------------------------------- quan hệ hai cung (LL-SD-02)
def quan_he(pa: int, pb: int) -> str:
    """Quan hệ ngũ hành cung của A (pa) với B (pb), nhìn từ A: 'cung' (cùng cung), 'hoa' (cùng hành), 'a_sinh_b', 'b_sinh_a',
    'a_khac_b', 'b_khac_a'."""
    if pa == pb:
        return "cung"
    ha, hb = HANH_CUNG[pa], HANH_CUNG[pb]
    if ha == hb:
        return "hoa"
    if SINH[ha] == hb:
        return "a_sinh_b"
    if SINH[hb] == ha:
        return "b_sinh_a"
    return "a_khac_b" if KHAC[ha] == hb else "b_khac_a"


# Bảng quan hệ (A = vai khác, ta = phía người hỏi): quan hệ nhìn từ A → {cực tính: (điểm, lời)}; mã luôn là mẫu LL-SD-02 (G1: đây
# là mở rộng lời chủ khách thiên / địa bàn sang cặp vai, không phải chính câu CK-02B).
# Phi Bàn (SD0 6a): A = khách (tác động), ta = chủ (được hưởng) — CQ tr.in 12 (L5-CK-02, việc thường; L5-CK-02B, chiến). Việc đối kháng
# mà người hỏi ở phía khách: ô 'doi' đọc theo chiều ngược (G1, QH_PB_KHACH).
QH_PB = {
    "a_sinh_b": {"mong_dat": (2, "khách sinh chủ: 「称意美满，进益多端」 (L5-CK-02)"),
                 "mong_hop": (2, "khách sinh chủ: 「称意美满」 (L5-CK-02)"),
                 "muc_tieu": (2, "khách sinh chủ: 「进益多端」 (L5-CK-02)"),
                 "doi": (1, "đối phương (khách) sinh bạn (chủ): 「战利为主」 (L5-CK-02B)")},
    "hoa": {"mong_dat": (1, "chủ khách tỷ hòa: 「行藏皆遂」 (L5-CK-02)"), "mong_hop": (1, "tỷ hòa: 「行藏皆遂」 (L5-CK-02)"),
            "muc_tieu": (1, "tỷ hòa (L5-CK-02)"), "doi": (0, "tỷ hòa: hai bên ngang")},
    "b_khac_a": {"mong_dat": (0, "chủ khắc khách: 「为半实半虚，自败虚花，事为不果」 (L5-CK-02)"),
                 "mong_hop": (-1, "chủ khắc khách: 「为半实半虚，自败虚花，事为不果」 (L5-CK-02)"),
                 "muc_tieu": (0, "chủ khắc khách: chế được nhưng 「为半实半虚」 (L5-CK-02)"),
                 "doi": (2, "bạn (chủ) khắc đối phương: 「惟战则得胜」 (L5-CK-02)")},
    "b_sinh_a": {"mong_dat": (-1, "chủ sinh khách: 「为耗散迟延，凡事后吉」 (L5-CK-02)"),
                 "mong_hop": (0, "chủ sinh khách: ta chủ động, tốn sức, 「凡事后吉」 (L5-CK-02)"),
                 "muc_tieu": (-1, "chủ sinh khách: 「为耗散迟延」 (L5-CK-02)"),
                 "doi": (-2, "bạn (chủ) sinh đối phương (khách): 「客兵大胜」 (L5-CK-02B)")},
    "a_khac_b": {"mong_dat": (-2, "khách khắc chủ: 「求吉招凶」 (L5-CK-02)"), "mong_hop": (-2, "khách khắc chủ (L5-CK-02)"),
                 "muc_tieu": (-2, "khách khắc chủ (L5-CK-02)"), "doi": (-2, "đối phương (khách) khắc bạn: 「客来伤主」 (L5-CK-02B)")},
}
# Người hỏi là khách, đối phương là chủ (việc đối kháng, phía khách): CK-02B đọc từ phía khách
QH_PB_KHACH = {"a_sinh_b": (2, "đối phương (chủ) sinh bạn (khách): 「客兵大胜」 (L5-CK-02B)"),
               "b_sinh_a": (-1, "bạn (khách) sinh đối phương (chủ): 「战利为主」 (L5-CK-02B)"),
               "b_khac_a": (2, "bạn (khách) khắc đối phương: 「战利为客」 (L5-CK-02B)"),
               "a_khac_b": (-2, "đối phương (chủ) khắc bạn: 「主伤其客」 (L5-CK-02B)")}
# Dương Bàn: bảng kế hoạch 4.2 sau kiểm toán (G2: cùng hành mong_hop +1, không dẫn sách CQ); căn cứ TKCM tr.in 159 「第一是横看」 (nhìn
# ngang), K2 tr.in 337, 201, 379 (bên vượng khắc bên kia thì thắng), K3 tr.in 286, 201 (được cung can năm / tháng / ngày / giờ sinh thì
# có người giúp); ví dụ TKCM tr.in 242 「日干丙克时干己，为主动求财，
# 可以买」 (ta khắc thứ cần đạt là được), 「今日干丙在兑宫临开门」 (cùng cung với thứ cần đạt).
QH_DB = {
    "a_sinh_b": {"mong_dat": (2, "thứ cần đạt sinh phía bạn (K3)"), "mong_hop": (2, "người cần hợp sinh phía bạn (K3)"),
                 "muc_tieu": (2, "đối tượng sinh phía bạn"), "doi": (1, "đối phương sinh phía bạn")},
    "hoa": {"mong_dat": (1, "cùng hành"), "mong_hop": (1, "cùng hành, hòa hợp"), "muc_tieu": (1, "cùng hành"),
            "doi": (0, "cùng hành, hai bên ngang")},
    "b_khac_a": {"mong_dat": (1, "bạn khắc thứ cần đạt: chủ động là được (TKCM tr.in 242)"),
                 "mong_hop": (-1, "bạn khắc người cần hợp"), "muc_tieu": (1, "bạn chế được đối tượng"),
                 "doi": (2, "bạn khắc đối phương (K2)")},
    "b_sinh_a": {"mong_dat": (-1, "bạn sinh thứ cần đạt: tốn sức"), "mong_hop": (0, "bạn chủ động, tốn sức"),
                 "muc_tieu": (-1, "bạn sinh đối tượng"), "doi": (-1, "bạn sinh đối phương")},
    "a_khac_b": {"mong_dat": (-2, "thứ cần đạt khắc phía bạn"), "mong_hop": (-2, "người cần hợp khắc phía bạn"),
                 "muc_tieu": (-2, "đối tượng khắc phía bạn"), "doi": (-2, "đối phương khắc phía bạn (K2)")},
}


def diem_quan_he(he: str, muc: str, quan: str, cuc: str, ta_vuong: int, a_vuong: int, khach: bool = False) -> tuple | None:
    """(điểm, mã, lời) của quan hệ `quan` (nhìn từ A sang ta) cho vai A cực tính `cuc`; None khi không xét.
    ta_vuong / a_vuong: +1 vượng tướng, -1 hưu tù tử, 0 không rõ. khach: người hỏi ở phía khách (việc đối kháng, Phi Bàn)."""
    if cuc not in TRONG_SO_CUNG:   # mã cực tính lạ không xét ở mọi quan hệ, kể cả cùng cung (Codex vòng 1 nl-buoc34-ds)
        return None
    if quan == "cung":
        if he == "DB" and cuc in ("mong_dat", "mong_hop"):   # G2: TKCM tr.in 242 「今日干丙在兑宫临开门」 → mua được
            return 1, "LL-SD-02", "cùng một chỗ với thứ cần đạt / người cần hợp (TKCM tr.in 242)"
        return 0, "LL-SD-02", "hai bên cùng một chỗ"
    if cuc in CUC_PHE_TA:    # G10: thuốc / thầy (và phe ta, B4) với người hỏi — như người cần hợp
        cuc = "mong_hop"
    bang = QH_PB if he == "PB" else QH_DB
    if cuc not in bang[quan]:
        return None
    d, loi = bang[quan][cuc]
    if he == "PB" and khach and cuc == "doi" and quan in QH_PB_KHACH:
        d, loi = QH_PB_KHACH[quan]
    if quan == "b_khac_a" and cuc in ("mong_dat", "muc_tieu"):
        if he == "PB":
            if muc in CAU_DANH_PB and cuc == "mong_dat":
                d, loi = (1, "chủ khắc khách: 「求名得就」 (việc cầu danh)") if ta_vuong >= 0 else \
                    (0, "việc cầu danh nhưng bạn đang suy: 「如逢衰墓，制人为忧」 (CQ tr.in 14)")
            elif ta_vuong > 0 and (cuc == "mong_dat" or a_vuong >= 0):   # muc_tieu: con nợ phải có lực (kế hoạch 4.2; G15 bác)
                d, loi = d + 1, loi + "; bạn đang vượng nên chế được (CQ tr.in 14 「若我在生旺，制人为胜」)"
            elif ta_vuong < 0:
                d, loi = d - 1, loi + "; bạn đang suy (CQ tr.in 14 「如逢衰墓，制人为忧」)"
        elif ta_vuong < 0:     # Dương Bàn (G3): ta suy thì chưa chắc được
            d, loi = 0, loi + "; nhưng bạn đang suy"
    if quan == "b_sinh_a" and he == "PB" and cuc != "doi":   # G1: không áp "sinh người có ích" cho đối phương
        if ta_vuong > 0:
            d, loi = d + 1, loi + "; bạn vượng nên sinh người vẫn có ích (CQ tr.in 14 「若逢生旺，生人有益」)"
        elif ta_vuong < 0:
            d, loi = d - 1, loi + "; bạn suy mà sinh người là tự bại (CQ tr.in 14 「逢衰墓生人，此自败矣」)"
    if quan == "a_khac_b":
        if a_vuong < 0 < ta_vuong:
            if he == "PB":   # CQ tr.in 15 「是失令之客，不能伤得令之主，客反招其咎也」 (L5-CK-03); G1: đối phương tự rước họa
                d, loi = (1 if cuc == "doi" else 0), loi + "; bên khắc suy, bên bị khắc vượng: 「客反招其咎也」 (L5-CK-03)"
            elif cuc == "doi":   # G2: K2 — bên khắc phải vượng mới thắng
                d, loi = -1, loi + "; nhưng đối phương đang suy, bạn vượng (K2)"
        elif a_vuong > 0 > ta_vuong and he == "PB":
            loi = loi + "; bên khắc vượng, bên bị khắc suy: 「其凶尤甚」 (L5-CK-03)"
    if quan == "b_khac_a" and cuc == "doi" and he == "DB" and ta_vuong < 0 < a_vuong:
        d, loi = 1, loi + "; nhưng bạn đang suy, đối phương vượng (K2)"
    return max(-MAX_QH, min(MAX_QH, d)), "LL-SD-02", loi


def _sinh_khac(pa: int, pb: int) -> int:
    """+1 cung A sinh cung B, −1 A khắc B, 0 khác (dùng cho người đứng giữa)."""
    q = quan_he(pa, pb)
    return 1 if q == "a_sinh_b" else -1 if q == "a_khac_b" else 0


# ---------------------------------------------------------------- gộp (LL-SD-04, 05)
def _gop(diem_c: float | None, diem_q: float | None, duong: float, am: float, chan_khong: list, nguong: float) -> tuple:
    phan = [x for x in (diem_c, diem_q) if x is not None]
    if not phan:
        return None, None
    diem = sum(phan) / len(phan)
    xung = diem_c is not None and diem_q is not None and diem_c * diem_q < 0 and min(abs(diem_c), abs(diem_q)) >= LAN_HAI_PHAN
    if (duong >= LAN_MOI_BEN and am >= LAN_MOI_BEN) or xung:
        ng = "lan"
    elif diem >= nguong:
        ng = "tot"
    elif diem <= -nguong:
        ng = "xau"
    else:
        ng = "lan"
    if ng == "tot" and chan_khong:
        ng = "lan"
    return ng, round(diem, 3)


def _vuong_so(c: Cung) -> int:
    return 0 if c.vuong is None else (1 if VUONG.get(c.vuong, 0) > 0 else -1)


def suy_dien_cung(he: str, muc: str, vai_cung: dict, cuc_tinh: dict, lay_cung, nguong: float | None = None,
                  vai_chinh: tuple = (), khach: bool = False) -> dict:
    """Lõi Phi Bàn / Dương Bàn. vai_cung: vai → tập cung; cuc_tinh: vai → cực tính (một phía); lay_cung(p) → Cung; vai_chinh:
    vai chính của mục (rỗng = mọi vai chính); khach: người hỏi ở phía khách (việc đối kháng)."""
    nguong = NGUONG_HE.get(he, NGUONG) if nguong is None else nguong
    cache = {}

    def cg(p):
        if p not in cache:
            cache[p] = lay_cung(p)
        return cache[p]

    def w_vai(v):
        return 1.0 if not vai_chinh or v in vai_chinh else TRONG_SO_PHU

    y, chan = [], []
    tu = mau = 0.0
    pa_vai = []   # (phần tốt, phần xấu, trọng số) của từng vai, theo chiều người hỏi (vai đối phương đảo)
    ta_cung = sorted({p for v, ct in cuc_tinh.items() if ct == "ta" for p in vai_cung.get(v, ())})
    for v, ct in cuc_tinh.items():
        cung = sorted(vai_cung.get(v, ()))
        if not cung:
            continue
        for p in cung:
            if cg(p).khong_gio and ct in ("ta", "mong_dat", "mong_hop", "muc_tieu"):
                chan.append({"vai": v, "cung": p, "ma": "LL-SD-05", "loi": "cung Không vong theo giờ: chưa có lực, không cho nghiêng tốt"})
        dau = TRONG_SO_CUNG.get(ct, 0.0)
        if not dau:
            continue
        ds, dv, av = [], [], []
        for p in cung:
            d, du, a, yp = diem_cung(he, cg(p))
            ds.append(d)
            dv, av = (dv + [du], av + [a]) if dau > 0 else (dv + [a], av + [du])
            y += [{"vai": v, "cuc_tinh": ct, "cung": p, "yeu_to": k, "diem": dd, "ma": ma, "loi": loi} for k, dd, ma, loi in yp]
        w = w_vai(v)
        tu += w * dau * max(-MAX_CUNG, min(MAX_CUNG, sum(ds) / len(ds)))   # G14: mỗi vai một hạng, không gộp theo giá trị trọng số
        mau += w * abs(dau)
        pa_vai.append((sum(dv) / len(dv), sum(av) / len(av), w))
    sw = sum(w for _, _, w in pa_vai)
    duong = round(sum(d * w for d, _, w in pa_vai) / sw, 2) if sw else 0
    am = round(sum(a * w for _, a, w in pa_vai) / sw, 2) if sw else 0
    diem_c = max(-1.0, min(1.0, tu / mau / MAX_CUNG)) if mau else None
    # quan hệ hai cung
    qh = []   # (điểm, trọng số)
    doi_cung = [p for v, ct in cuc_tinh.items() if ct == "doi" for p in vai_cung.get(v, ())]
    for v, ct in cuc_tinh.items():
        if ct in ("ta", "trung"):
            continue
        for pa in sorted(vai_cung.get(v, ())):
            for pt in ta_cung:
                if ct == "trong_tai":   # G10: người đứng giữa nghiêng về bên nào = (với ta) − (với đối phương)
                    d = _sinh_khac(pa, pt) - (sum(_sinh_khac(pa, pd) for pd in doi_cung) / len(doi_cung) if doi_cung else 0)
                    d = max(-MAX_QH, min(MAX_QH, d))
                    qh.append((d, w_vai(v)))
                    y.append({"vai": v, "cuc_tinh": ct, "cung": pa, "yeu_to": "quan_he", "diem": d, "ma": "LL-SD-02",
                              "loi": "người đứng giữa nghiêng về phía bạn" if d > 0 else "người đứng giữa nghiêng về đối phương"
                              if d < 0 else "người đứng giữa không nghiêng bên nào"})
                    continue
                r = diem_quan_he(he, muc, quan_he(pa, pt), ct, _vuong_so(cg(pt)), _vuong_so(cg(pa)), khach)
                if r is None:
                    continue
                qh.append((r[0], w_vai(v)))
                y.append({"vai": v, "cuc_tinh": ct, "cung": pa, "yeu_to": "quan_he", "diem": r[0], "ma": r[1], "loi": r[2]})
    # thuốc với bệnh (kế hoạch 4.2; G10): khắc bệnh +2, bị bệnh khắc −2, thuốc sinh bệnh −1, bệnh sinh thuốc +1
    for v, ct in cuc_tinh.items():
        if ct not in CUC_PHE_TA:
            continue
        for pt in vai_cung.get(v, ()):
            for pb in doi_cung:
                d = {"a_khac_b": 2, "b_khac_a": -2, "a_sinh_b": -1, "b_sinh_a": 1}.get(quan_he(pt, pb), 0)
                qh.append((d, w_vai(v)))
                y.append({"vai": v, "cuc_tinh": ct, "cung": pt, "yeu_to": "quan_he", "diem": d, "ma": "LL-SD-02",
                          "loi": ({2: "thuốc / thầy khắc bệnh", -2: "thuốc / thầy bị bệnh khắc", -1: "thuốc / thầy sinh bệnh",
                                   1: "bệnh sinh thuốc / thầy", 0: "thuốc / thầy với bệnh không sinh khắc"} if ct == "thuoc" else
                                  {2: "phe ta khắc đối phương", -2: "phe ta bị đối phương khắc", -1: "phe ta sinh đối phương",
                                   1: "đối phương sinh phe ta", 0: "phe ta với đối phương không sinh khắc"})[d]})
    sq = sum(w for _, w in qh)
    diem_q = (sum(d * w for d, w in qh) / sq / MAX_QH) if sq else None
    ng, diem = _gop(diem_c, diem_q, duong, am, chan, nguong)
    return {"nghieng": ng, "diem": diem, "phan": {"cung": diem_c, "quan_he": diem_q, "duong": duong, "am": am}, "y": y,
            "chan": chan}


def _cho_phia(he: str, muc: str, phia: str | None, chay) -> dict | None:
    """Chạy `chay(cuc_tinh_mot_phia, phía)` theo bảng cực tính; việc đối kháng chưa chọn phía → kết quả cả hai phía (kế hoạch 4.5)."""
    e = CUC_TINH.get((he, muc))
    if e is None or e["kieu"] == "mo_ta":
        return None
    ph = e["phia"]
    if "-" in ph:
        r = chay(ph["-"], None)
    elif len({tuple(sorted(v.items())) for v in ph.values()}) == 1:
        # bảng cực tính hai phía giống hệt nhau (vd DT-VC): không suy diễn theo phía được — không trả cùng một kết quả cho hai phía
        r = {"nghieng": None, "diem": None, "phan": None, "y": [], "hai_phia": None,
             "chan": [{"vai": None, "cung": None, "ma": "LL-SD-04", "loi": "bảng vai không phân phía: không suy diễn theo phía"}]}
    elif phia in ph:
        r = chay(ph[phia], phia)
        r["phia"] = phia
    else:
        hai = {k: chay(v, k) for k, v in ph.items()}
        r = {"nghieng": None, "diem": None, "phan": None, "y": [], "chan": [], "hai_phia": hai}
    r["kieu"], r["nhay_cam"] = e["kieu"], e["nhay_cam"]
    return r


def suy_dien_pb(kq, ld, muc: str, phia: str | None = None, nguong: float | None = None) -> dict | None:
    """Phi Bàn: kq = KetQua (ban, trang_thai, cach_cuc); ld = LuanDoan của mục (ld.vai: vai → [ViTri .cung])."""
    from .l5_dung_than import MUC
    vc = {v: {x.cung for x in xs} for v, xs in ld.vai.items()}
    chinh = tuple(MUC[muc].dung_than) if muc in MUC else ()
    return _cho_phia("PB", muc, phia, lambda ct, ph: suy_dien_cung("PB", muc, vc, ct, lambda p: cung_pb(kq, p), nguong, chinh,
                                                                    la_khach(ph)))


def suy_dien_db(nc, ldm, muc: str, phia: str | None = None, nguong: float | None = None) -> dict | None:
    """Dương Bàn: nc = NguCanhDB; ldm = LuanDoanMucDB (ldm.vi_tri: vai → [.cung])."""
    from . import l5_duong_ban_dung_than as D
    vc = {v: {x.cung for x in xs} for v, xs in ldm.vi_tri.items()}
    chinh = tuple(D.MUC[muc].dung_than) if muc in D.MUC else ()
    return _cho_phia("DB", muc, phia, lambda ct, ph: suy_dien_cung("DB", muc, vc, ct, lambda p: cung_db(nc, p), nguong, chinh,
                                                                    la_khach(ph)))


# ---------------------------------------------------------------- Minh Pháp: trục năm mệnh / can giờ (LL-SD-03)
def diem_truc(quan: str, mp_tr8: bool) -> tuple:
    """(điểm, mã, lời) của "nó" (dụng thần / can giờ) với "ta" (năm mệnh hoặc cung phía người hỏi), quan hệ nhìn từ "nó":
    MP-LD tr.8 ca quyết 「总以生我而为吉，克我吉凶在用矣。我若克他乘问言，他来脱我终非喜」 và nguyên chú; tr.8–9 L5M-CK-03, 04, 07.
    - nó sinh ta +2; nó khắc ta −2, trừ việc cầu của người (mục ghi MP-tr8): 「虽属克我，主我所得必速」 → +1;
    - ta sinh nó (bị rút khí, 「他来脱我终非喜」) −1; ta khắc nó: 「若非此类，其吉可言也」 → +1 (việc người đến xin của ta thì khác —
      chưa có mục nào ghi cờ này); cùng hành / cùng cung: sách không nói → 0."""
    if quan == "a_sinh_b":
        return 2, "L5M-CK-07", "sinh cung bạn: lợi (「总以生我而为吉」)"
    if quan == "a_khac_b":
        if mp_tr8:
            return 1, "L5M-CK-07", "khắc cung bạn, nhưng việc cầu của người thì 「虽属克我，主我所得必速」 (tr.8)"
        return -2, "L5M-CK-07", "khắc cung bạn: bất lợi"
    if quan == "b_sinh_a":
        return -1, "L5M-CK-04", "rút khí cung bạn: 「他来脱我终非喜」"
    if quan == "b_khac_a":
        return 1, "L5M-CK-07", "bị cung bạn khắc: thường là tốt (「若非此类，其吉可言也」, tr.8)"
    return 0, "LL-SD-03", "cùng hành / cùng cung: sách không nói"


def suy_dien_mp(kq, ldm, muc: str, phia: str | None = None, nguong: float | None = None) -> dict | None:
    """Minh Pháp: kq = KetQuaMinhPhap (ban, trang_thai có cung_ten: 时干, 天乙, 地乙, 太乙, 年命); ldm = LuanDoanMucMP (ldm.dung).
    G4: có năm sinh → trục chính dụng thần → năm mệnh (trọng số 1), phụ can giờ → năm mệnh (0,5); chưa có năm sinh → chỉ việc đối
    kháng biết phía xét can giờ với cung phía mình (地乙 nếu chủ, 天乙 nếu khách) và phía kia (đảo dấu) — L5M-CK-03, 04."""
    ten = kq.trang_thai.cung_ten
    gio, menh = ten.get("时干"), ten.get("年命")
    e = CUC_TINH.get(("MP", muc))
    mp_tr8 = bool(e and e["mp_tr8"])
    nguong = NGUONG_HE["MP"] if nguong is None else nguong

    def chay(ct, ph):
        vc = {}
        for d in ldm.dung:
            if d.cung is not None:
                vc.setdefault(d.vai, set()).add(d.cung)
        if menh is not None and "年命" in ct:
            vc.setdefault("年命", set()).add(menh)
        r = suy_dien_cung("MP", muc, vc, {v: c for v, c in ct.items() if c != "trong_tai"}, lambda p: cung_mp(kq, p), nguong)
        r["y"] = [x for x in r["y"] if x["yeu_to"] != "quan_he"]   # Minh Pháp không dùng bảng quan hệ hai cung
        qh = []   # (điểm, trọng số)
        if menh is not None and "年命" in vc:
            for v, c in ct.items():
                if c not in ("mong_dat", "mong_hop") + CUC_PHE_TA or v == "年命":
                    continue
                for p in sorted(vc.get(v, ())):
                    t = diem_truc(quan_he(p, menh), mp_tr8)
                    qh.append((t[0], 1.0))
                    r["y"].append({"vai": v, "cuc_tinh": c, "cung": p, "yeu_to": "dung_menh", "diem": t[0], "ma": t[1],
                                   "loi": "dụng thần " + t[2]})
            if gio is not None:
                t = diem_truc(quan_he(gio, menh), mp_tr8)
                qh.append((t[0], 0.5))
                r["y"].append({"vai": "时干", "cuc_tinh": "ta", "cung": gio, "yeu_to": "gio_menh", "diem": t[0], "ma": t[1],
                               "loi": "can giờ " + t[2]})
        elif ph and gio is not None and ("主" in ph or "客" in ph):
            ta_p, kia_p = (ten.get("天乙"), ten.get("地乙")) if la_khach(ph) else (ten.get("地乙"), ten.get("天乙"))
            for p, dau, ai in ((ta_p, 1, "phía bạn"), (kia_p, -1, "phía kia")):
                if p is None:
                    continue
                q = quan_he(gio, p)
                t = diem_truc(q, False)
                d = 0 if q == "b_khac_a" else t[0]   # chủ / khách khắc can giờ: CK-05 nói tùy việc → 0
                qh.append((dau * d, 1.0))
                r["y"].append({"vai": ai, "cuc_tinh": "ta" if dau > 0 else "doi", "cung": p, "yeu_to": "truc_gio",
                               "diem": dau * d, "ma": "L5M-CK-03" if t[0] > 0 else "L5M-CK-04" if t[0] < 0 else "L5M-CK-05",
                               "loi": f"can giờ với {ai}: " + t[2].replace("cung bạn", "cung này")})
        sq = sum(w for _, w in qh)
        diem_q = (sum(d * w for d, w in qh) / sq / MAX_QH) if sq else None
        p_ = r["phan"]
        ng, diem = _gop(p_["cung"], diem_q, p_["duong"], p_["am"], r["chan"], nguong)
        r.update(nghieng=ng, diem=diem, phan={**p_, "quan_he": diem_q})
        if menh is None:
            r["chan"].append({"vai": "年命", "cung": None, "ma": "LL-SD-03",
                              "loi": "chưa có năm sinh: chưa xét trục năm mệnh (MP-LD tr.8); nhắc nhập năm sinh trước"})
        return r

    return _cho_phia("MP", muc, phia, chay)

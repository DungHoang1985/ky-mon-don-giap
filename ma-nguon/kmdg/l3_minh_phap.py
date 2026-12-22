# -*- coding: utf-8 -*-
"""L3 — trạng thái của bàn Phi Bàn theo hệ luận giải Minh Pháp.

Quy tắc: các dòng `L3M-…` của quy-tac/quy_tac_L3.csv (mã ghi ở từng trạng thái); bảng nháp quy-tac/nhap_L3_minh_phap.md.
Sách chủ đạo Kỳ Môn Minh Pháp (MP-LD) ch.4–5; Kỳ Môn Xu Yếu quyển thượng (XY-T) bổ sung phần MP-LD không có; bài giảng
Minh Pháp 2024 (MP-TXL) chỉ làm giá trị (b) của biến thể. Anh Dũng chốt 16/11/2026 (hai lần, sau khi đo 1.080 bàn) và
05/12/2026:
- "Phá" = xung (chi thứ bảy), một nghĩa cho cả ba chỗ (支破格, chi phá giữa hai cung, nguyệt / nhật phá).
- 濡尾 = 主空 = 地乙 không; 失中 = 太乙 (Trực Sử) không; "không" của 三乙, can giờ, niên mệnh tính theo cung.
- 旺動: câu ca + lời chú gốc (Cảnh chỉ ở 4; 「三土」 = 2·5·8; Xung, Phụ thêm cung 1); phục / phản ngâm không tính.
- Vượng suy theo tháng dùng bảng 5 khí chuẩn (như L3D-VS-01); hiện cả lớp theo cung (旺動) lẫn lớp theo tháng.
- Kích hình (V44), nhập mộ (V45): mặc định theo nguyên văn MP-LD.
- Môn–cung: bỏ dòng cuối MP-LD tr.pdf 22 (ghi ngược); bảng chi hợp, chi hình lập theo bảng chuẩn, ghi "suy từ ví dụ".
- Quan hệ giữa hai cung: L3 tính mọi quan hệ của một cặp cung, có chiều (quan_he); L5 chọn cặp nào.

Ám can chi: theo MP-LD tr.pdf 5–6 (L2-YT-13), 10 can chi của tuần giờ từ cung tuần thủ địa bàn, đi theo số Lạc Thư (dương
thuận, âm nghịch), Quý quay về cung tuần thủ. Không dùng ám can của Chỉ Quy (L2-YT-10, 9 can) có sẵn trên BanPhiBan.

L3 chỉ nêu trạng thái kèm mã quy tắc và nguồn; không gán cát hung (L4–L5). Tên trạng thái giữ chữ sách.
Chặn C2, C6 (KHUNG mục 5): bộ này chỉ nhận bàn Phi Bàn (BanPhiBan) với cấu hình hệ luận giải Minh Pháp.
"""
from dataclasses import dataclass, field

from .bien_the import HE_MINH_PHAP, PHI_BAN, ThamSo
from .co_so import (BUC_CHE_HOA_NGHIA, CAN, CHI, CHI_CUNG, CHI_TUAN_THU, CUNG_CHI, HANH_CAN, HANH_CHI, HANH_CUNG,
                    HANH_MON, HANH_SAO, HANH_THAN, HINH_CHI, KHAC, KICH_HINH, LUC_HOP_CHI, LUC_THAP, MON_9, NGHI_TUAN_THU,
                    NGHI_XUNG, NGU_HOP, SAO, SINH, TAM_HOP, XUNG_CAN, XUNG_CHI, buoc, chieu, doi_xung)
from .l2_phi_ban import BanPhiBan
from .l3_duong_ban import vuong_suy_thang
from .l3_trang_thai import cung_khong, tuan_khong
from .loi import ToHopCam
from .nguon_quy_tac import NGUON_QUY_TAC
from .to_hop import MINH_PHAP_U1, CauHinh, CoChe, HeLuanGiai, kiem_pham_vi, kiem_thao_bo, kiem_to_hop

# ---------------------------------------------------------------- bảng (mã quy tắc ghi từng bảng)
# Bảng dùng chung lấy ở co_so (CUNG_CHI L0-LP-06, HANH_CHI); dưới đây chỉ ghi mã quy tắc Minh Pháp gắn với từng bảng.
TANG_CHI = CHI_TUAN_THU  # L3M-XH-04: chi tuần thủ ẩn dưới nghi (Mậu Tý, Kỷ Tuất…)
# L3M-XH-03: XUNG_CHI (chi thứ bảy); L3M-XH-01: NGU_HOP; L3M-XH-02: XUNG_CAN — bảng ở co_so
# L3M-XH-04: cặp nghi có tàng chi xung (支破格; cũng là phản ngâm của kỳ nghi, L3M-VS-04)
CHI_PHA_CACH = NGHI_XUNG
assert CHI_PHA_CACH == {frozenset("庚癸"), frozenset("壬己"), frozenset("戊辛")}
THUONG = "甲乙丙丁戊"  # 上合: can thiên thuộc nửa trên (MP-LD tr.pdf 14 lời Án 「甲乙丙丁戊为阳，为上」)
# L3M-XH-06 (suy từ ví dụ, bảng chuẩn; anh Dũng chốt 05/12/2026): LUC_HOP_CHI, TAM_HOP (co_so)
# L3M-KH-03 (suy từ ví dụ, bảng tam hình chuẩn): HINH_CHI (co_so), chi -> chi mà nó hình

# Kích hình: L3M-KH-01 (V44 a = bảng chung KICH_HINH của co_so), L3M-KH-02 (V44 b). can -> tập cung
KICH_HINH_MP = {
    "a": {c: {p} for c, p in KICH_HINH.items()},
    "b": {"戊": {3}, "己": {2, 8}, "庚": {4, 8}, "辛": {9}, "壬": {4}, "癸": {2, 4}},
}
MA_KICH_HINH = {"a": "L3M-KH-01", "b": "L3M-KH-02"}
# Nhập mộ: L3M-NM-01 (V45 a, chính ngũ hành), L3M-NM-02 (V45 b, âm dương can). can -> cung mộ
NHAP_MO = {
    "a": dict(zip("甲乙丙丁戊己庚辛壬癸", (2, 2, 6, 6, 6, 6, 8, 8, 4, 4))),
    "b": dict(zip("甲乙丙丁戊己庚辛壬癸", (2, 6, 6, 8, 6, 8, 8, 4, 4, 2))),
}
MA_NHAP_MO = {"a": "L3M-NM-01", "b": "L3M-NM-02"}
CHI_MO_CUNG = {2: "未", 6: "戌", 8: "丑", 4: "辰"}  # L3M-NM-05: chi mộ của bốn cung mộ

# L3M-VS-01 旺動章 (MP-LD tr.pdf 20), ba ô câu ca theo chốt lần 2 điểm 8
_THO, _KIM, _MOC, _THUY = {2, 5, 8}, {6, 7}, {3, 4}, {1}
VUONG_DONG = {
    "can": {**dict.fromkeys("甲乙", _MOC), **dict.fromkeys("丙丁", {9}), **dict.fromkeys("戊己", _THO),
            **dict.fromkeys("庚辛", _KIM), **dict.fromkeys("壬癸", _THUY)},
    "mon": {"休": _KIM, "景": {4}, "生": {9} | _THO, "死": {9} | _THO, "开": _THO | _KIM, "惊": _THO | _KIM,
            "伤": _THUY | _MOC, "杜": _THUY | _MOC},
    "sao": {"蓬": _KIM, "英": _MOC, "芮": {9}, "任": {9}, "禽": {9}, "冲": _THUY | _MOC, "辅": _THUY | _MOC,
            "心": _KIM | _THO, "柱": _KIM | _THO},
    "than": {"朱": {9}, "蛇": {9}, "阴": _KIM, "天": _KIM, "勾": _THO, "地": _THO, "合": _MOC, "常": {7}, "白": _KIM,
             "元": _THUY, "符": {9}},
}

# L3M-SK-03: quan hệ môn – cung (bỏ dòng cuối MP-LD tr.pdf 22, anh Dũng chốt 05/12/2026): BUC_CHE_HOA_NGHIA (co_so)


def _am_duong(can: str) -> str:
    return "阳" if CAN.index(can) % 2 == 0 else "阴"


def can_khong(can_chi: str) -> str:
    """Nghi (can) không của tuần (L3M-TK-02): nghi tuần thủ của tuần kế tiếp (Giáp Tý tuần → Kỷ)."""
    return NGHI_TUAN_THU[(LUC_THAP.index(can_chi) // 10 + 1) % 6]


def quan_he_hanh(a: str, b: str) -> str:
    """Quan hệ ngũ hành từ a tới b: 比和, 生 (a sinh b), 被生, 克 (a khắc b), 被克."""
    if a == b:
        return "比和"
    if SINH[a] == b:
        return "生"
    if SINH[b] == a:
        return "被生"
    return "克" if KHAC[a] == b else "被克"


def am_can_chi(ban: BanPhiBan) -> dict:
    """cung -> tuple can chi ám (L2-YT-13; MP-LD tr.pdf 5–6): 10 can chi của tuần giờ, can chi thứ j ở j bước từ cung tuần
    thủ theo độn; Quý (j = 9) quay về cung tuần thủ. Can chi giờ luôn rơi đúng cung Trực Sử."""
    s, gio = ban.cuc.cung_tuan_thu, ban.cuc.gio
    t, c = LUC_THAP.index(gio) // 10 * 10, chieu(ban.cuc.don)
    ra = {p: [] for p in range(1, 10)}
    for j in range(10):
        ra[buoc(s, c * j)].append(LUC_THAP[t + j])
    return {p: tuple(v) for p, v in ra.items()}


def can_gio_thien(ban: BanPhiBan, tham_so: ThamSo) -> str:
    """Can giờ trên thiên bàn: giờ Giáp lấy nghi tuần thủ (V13 a) hoặc Mậu (V13 b), như l2_phi_ban.lap_ban."""
    gio = ban.cuc.gio
    if gio[0] != "甲":
        return gio[0]
    return ban.cuc.nghi if tham_so.V13 == "a" else "戊"


def can_nam_thien(nien_menh: str, tham_so: ThamSo) -> str:
    """Can của năm (năm mệnh, trụ năm) trên thiên bàn: năm Giáp theo V48 — (b, mặc định, anh Dũng chốt 07/12/2026) mọi năm
    Giáp lấy 戊 (MP-LD tr.pdf 7 「天盘戊字宫，甲年生人亦然」; MP-TXL tr.pdf 18 「六甲之年皆取戊」); (a) nghi tuần thủ của năm."""
    if nien_menh[0] != "甲":
        return nien_menh[0]
    return NGHI_TUAN_THU[LUC_THAP.index(nien_menh) // 10] if tham_so.V48 == "a" else "戊"


def can_tru_thien(can_chi: str, tham_so: ThamSo) -> str:
    """Can của trụ tháng / ngày trên thiên bàn: Giáp theo V13 (như giờ Giáp — a: nghi tuần thủ của trụ, b: 戊). Chú MP-LD
    tr.pdf 7 chỉ nói năm Giáp (V48)."""
    if can_chi[0] != "甲":
        return can_chi[0]
    return NGHI_TUAN_THU[LUC_THAP.index(can_chi) // 10] if tham_so.V13 == "a" else "戊"


def cung_can_thien(ban: BanPhiBan, can: str) -> int:
    """Cung có can trên thiên bàn (9 can kỳ nghi, mỗi can đúng một cung)."""
    return next(p for p in range(1, 10) if ban[p].thien_can == can)


# ---------------------------------------------------------------- kiểu dữ liệu
@dataclass(frozen=True)
class TrangThaiMP:
    ten: str        # chữ của sách
    doi_tuong: str  # "cung", "can:戊" (thiên bàn), "dia_can:己", "sao:蓬", "mon:休", "than:符", "can:戊/dia_can:己"
    quy_tac: str    # mã L3M-…
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        sach, vi_tri, trang_in, _ = NGUON_QUY_TAC[self.quy_tac]
        return f"{sach} {vi_tri} [in {trang_in}]"


@dataclass(frozen=True)
class QuanHe:
    """Một quan hệ giữa hai cung (L3M-XH-07). tu → den là chiều tác động; hai_chieu: quan hệ đối xứng (合, 冲, 破, 比和).
    Trạng thái một bên (空, 入墓 'bên kia / bên ta'): tu = cung đó, den = None."""
    ten: str
    tu: int
    den: int | None
    lop: str        # "cung" (hành cung) · "thien-thien", "dia-dia", "thien-dia", "dia-thien" (can minh) · "am" (ám can / ám
    #                 chi) · "tang" (tàng chi của can minh) · "ban" (trạng thái của chính cung đó)
    chi_tiet: str
    quy_tac: str
    hai_chieu: bool = False


@dataclass(frozen=True)
class TrangThaiBanMP:
    gio: str
    ngay: str | None
    thang: str | None
    nien_menh: str | None
    khong_gio: str           # hai chi tuần không theo trụ giờ (L3M-TK-01)
    can_khong: str           # nghi không của tuần giờ (L3M-TK-02)
    cung_ten: dict           # "地乙", "天乙", "太乙", "时干", "年命" -> cung (年命 chỉ có khi nhập niên mệnh)
    am: dict                 # cung -> tuple can chi ám (L2-YT-13)
    toan_ban: tuple          # TrangThaiMP của cả bàn (cách không mang tên của 三乙, can giờ, niên mệnh)
    cung: dict               # cung -> tuple[TrangThaiMP, ...]
    ban: BanPhiBan = field(repr=False, compare=False, default=None)
    tham_so: ThamSo = field(repr=False, compare=False, default=None)

    def __getitem__(self, cung: int) -> tuple:
        return self.cung[cung]

    def co(self, cung: int, ten: str, doi_tuong: str | None = None) -> bool:
        return any(t.ten == ten and (doi_tuong is None or t.doi_tuong == doi_tuong) for t in self.cung[cung])

    def tat_ca(self):
        yield from self.toan_ban
        for ds in self.cung.values():
            yield from ds

    def quan_he(self, a: int, b: int) -> tuple:
        """Mọi quan hệ của cặp cung (a, b), có chiều (L3M-SK-04, XH-01…07, KH-03, PH-01)."""
        return quan_he_hai_cung(self, a, b)


# ---------------------------------------------------------------- trạng thái trong một cung
def _cap_trong_cung(t: str, d: str, ghi: str = "") -> list:
    """Quan hệ can thiên t trên can địa d cùng cung: hợp, xung, chi phá, phục / phản ngâm can, sinh khắc âm dương."""
    T, dt, ra = TrangThaiMP, f"can:{t}/dia_can:{d}", []
    cap = frozenset((t, d))

    def g(*x):
        return "; ".join(s for s in (*x, ghi) if s)

    if cap in NGU_HOP:
        ra.append(T("上合" if t in THUONG else "下合", dt, "L3M-XH-01", g(f"{t}{d} hợp hóa {NGU_HOP[cap]}")))
    if cap in XUNG_CAN:
        ten = "正冲" if KHAC[HANH_CAN[d]] == HANH_CAN[t] else "背冲"
        ra.append(T(ten, dt, "L3M-XH-02", g("địa khắc thiên" if ten == "正冲" else "thiên khắc địa")))
    if cap in CHI_PHA_CACH:
        ra.append(T("支破", dt, "L3M-XH-04", g(f"tàng chi {TANG_CHI[t]} xung {TANG_CHI[d]}")))
        ra.append(T("反吟", dt, "L3M-VS-04", g("kỳ nghi: tàng chi xung")))
    if t == d:
        ra.append(T("伏吟", dt, "L3M-VS-04", g("kỳ nghi: can thiên trùng can địa")))
    qh = quan_he_hanh(HANH_CAN[t], HANH_CAN[d])
    ten = {"比和": "比和", "生": "天生地", "被生": "地生天", "克": "天克地", "被克": "地克天"}[qh]
    ra.append(T(ten, dt, "L3M-SK-01", g(f"天{t}{_am_duong(t)} 地{d}{_am_duong(d)}")))
    return ra


def _phuc_phan(ban: BanPhiBan, p: int, loai: str, x: str) -> str | None:
    """'伏吟' / '反吟' / None của sao, môn (theo cung gốc) hay thần (theo thần địa bàn, suy ra) ở cung p."""
    dx = doi_xung(p)
    if loai in ("sao", "mon"):
        goc = (SAO if loai == "sao" else MON_9).index(x) + 1
        if goc == p:
            return "伏吟"
        return "反吟" if dx and goc == dx else None
    if ban[p].dia_than == x:
        return "伏吟"
    return "反吟" if dx and ban[dx].dia_than == x else None


def _vuong_dong(loai: str, x: str, p: int, la_thoi: bool, pp: str | None, ghi: str = "") -> list:
    """旺動 (L3M-VS-01) của một đối tượng ở cung p; phục / phản ngâm thì không tính, kể cả ở cung can giờ (câu ca
    「伏返逢之則不祥」 và lời chú 「若見天篷則伏吟，不為旺動」 nói chung cho 旺動, không tách 「临于时上」 ra; chốt lần 2 điểm 8)."""
    if pp:
        return []
    if p in VUONG_DONG[loai].get(x, ()):
        return [TrangThaiMP("旺动", f"{loai}:{x}", "L3M-VS-01", "; ".join(s for s in ("theo cung đóng", ghi) if s))]
    if la_thoi:
        return [TrangThaiMP("旺动", f"{loai}:{x}", "L3M-VS-01", "; ".join(
            s for s in ("ở cung can giờ thiên bàn 「临于时上全为旺」", ghi) if s))]
    return []


def _mot_cung(ban: BanPhiBan, p: int, kq: dict, ngay, thang, ts: ThamSo) -> list:
    o, gio, T, ra = ban[p], ban.cuc.gio, TrangThaiMP, []
    chi_thang = thang[1] if thang else None
    la_thoi = p == kq["时干"]
    # ---- cung: không, giải không
    for k in tuan_khong(gio):
        if CHI_CUNG[k] != p:
            continue
        ra.append(T("空", "cung", "L3M-TK-01", f"theo trụ giờ, chi {k}"))
        for ten_tru, tru in (("日沖", ngay), ("时沖", gio)):
            if tru and XUNG_CHI[tru[1]] == k:
                ra.append(T("填空", "cung", "L3M-TK-05", f"{ten_tru}: chi {tru[1]} xung chi không {k}"))
    # ---- cung: nguyệt phá, nhật phá; được trị; 5 khí; chân / giả vượng suy
    pha = []
    for ten_tru, tru in (("月破", thang), ("日破", ngay)):
        if tru:
            pha += [T(ten_tru, "cung", "L3M-PH-02", f"chi {tru[1]} xung chi cung {c}")
                    for c in CUNG_CHI.get(p, "") if XUNG_CHI[tru[1]] == c]
    ra += pha
    tro = [T(ten, "cung", "L3M-VS-02", f"cung có chi {tru[1]}")
           for ten, tru in (("临月建", thang), ("临日支", ngay), ("临时支", gio)) if tru and tru[1] in CUNG_CHI.get(p, "")]
    ra += tro
    if chi_thang:
        bac = vuong_suy_thang(HANH_CUNG[p], chi_thang)
        ra.append(T(bac, "cung", "L3M-VS-02", "theo tháng"))
        sinh_hop = [f"chi {tru[1]} sinh cung" for tru in (thang, ngay) if tru and SINH[HANH_CHI[tru[1]]] == HANH_CUNG[p]]
        sinh_hop += [f"chi {tru[1]} hợp chi cung {c}" for tru in (thang, ngay) if tru
                     for c in CUNG_CHI.get(p, "") if frozenset((tru[1], c)) in LUC_HOP_CHI]
        # 「得月建日時之值」: đọc 值 = chi tháng / ngày / giờ lâm cung (临月建, 临日支, 临时支)
        if bac == "旺" and tro:
            ra.append(T("真旺", "cung", "L3M-VS-03", f"đương lệnh + {', '.join(t.ten for t in tro)}"))
        elif bac == "相" and not tro:
            ra.append(T("假旺", "cung", "L3M-VS-03", "相 (vượng không do đương lệnh), không có chi tháng / ngày / giờ lâm"))
        if bac in ("囚", "死") and pha:
            ra.append(T("真衰", "cung", "L3M-VS-03", f"{bac} + {', '.join(t.ten for t in pha)}"))
        # 假衰: mọi bậc suy 休 囚 死 (anh Dũng chốt 05/12/2026); có thể cùng 真衰 「真旺真衰之際，內中隱假」, L5 xét
        if bac in ("休", "囚", "死") and sinh_hop:
            ra.append(T("假衰", "cung", "L3M-VS-03", f"{bac} (suy không do lệnh) + {'; '.join(sinh_hop)}"))
    # ---- môn
    if o.mon != "中":  # Trung môn không có tốt xấu, sách không nêu hành (L3M-NH-01)
        dt = f"mon:{o.mon}"
        qh = {"比和": "比和", "生": "门生宫", "被生": "宫生门", "克": "门克宫", "被克": "宫克门"}[
            quan_he_hanh(HANH_MON[o.mon], HANH_CUNG[p])]
        ra.append(T(BUC_CHE_HOA_NGHIA.get(qh, qh), dt, "L3M-SK-03", qh if qh in BUC_CHE_HOA_NGHIA else ""))
        pp = _phuc_phan(ban, p, "mon", o.mon)
        if pp:
            ra.append(T(pp, dt, "L3M-VS-04"))
        ra += _vuong_dong("mon", o.mon, p, la_thoi, pp)
        if chi_thang:
            ra.append(T(vuong_suy_thang(HANH_MON[o.mon], chi_thang), dt, "L3M-VS-02", "theo tháng"))
    # ---- sao
    dt = f"sao:{o.thien_sao}"
    pp = _phuc_phan(ban, p, "sao", o.thien_sao)
    if pp:
        ra.append(T(pp, dt, "L3M-VS-04"))
    ra += _vuong_dong("sao", o.thien_sao, p, la_thoi, pp)
    if chi_thang:
        ra.append(T(vuong_suy_thang(HANH_SAO[o.thien_sao], chi_thang), dt, "L3M-VS-02", "theo tháng"))
    # ---- thần (phục / phản ngâm thần: suy ra, dùng để loại khỏi 旺動)
    dt = f"than:{o.thien_than}"
    pp = _phuc_phan(ban, p, "than", o.thien_than)
    if pp:
        ra.append(T(pp, dt, "L3M-VS-01", "thần: suy ra (sách không nói thần phục / phản ngâm); chỉ để loại khỏi 旺動"))
    ra += _vuong_dong("than", o.thien_than, p, la_thoi, pp)
    if chi_thang and HANH_THAN[o.thien_than]:  # Thái Thường hóa khí, không có hành (L3M-NH-01)
        ra.append(T(vuong_suy_thang(HANH_THAN[o.thien_than], chi_thang), dt, "L3M-VS-02", "theo tháng"))
    # ---- can thiên bàn, can địa bàn
    t, d = o.thien_can, o.dia_can
    vai = [ten for ten, can in (("can giờ", kq["can_gio"]), ("can năm sinh", kq.get("can_nam"))) if can and can == t]
    gc_vai = ", ".join(f"là {v}" for v in vai)
    dt = f"can:{t}"
    if t == kq["can_khong"]:
        ra.append(T("空", dt, "L3M-TK-02", "can không của tuần giờ, thiên bàn (bài giảng: còn được)"))
    if d == kq["can_khong"]:
        ra.append(T("空", f"dia_can:{d}", "L3M-TK-02", "can không của tuần giờ, địa bàn (bài giảng: khó)"))
    mo = NHAP_MO[ts.V45].get(t) == p
    if mo:
        ra.append(T("入墓", dt, MA_NHAP_MO[ts.V45], "; ".join(s for s in (f"V45 ({ts.V45})", gc_vai) if s)))
        for ten_tru, tru in (("日沖", ngay), ("时沖", gio)):
            if tru and XUNG_CHI[tru[1]] == CHI_MO_CUNG[p]:
                ra.append(T("冲墓", dt, "L3M-NM-05", f"{ten_tru}: chi {tru[1]} xung chi mộ {CHI_MO_CUNG[p]}"))
    hinh = p in KICH_HINH_MP[ts.V44].get(t, ())
    if hinh:
        ra.append(T("击刑", dt, MA_KICH_HINH[ts.V44], "; ".join(s for s in (f"V44 ({ts.V44})", gc_vai) if s)))
    if mo and hinh:
        ra.append(T("刑墓", dt, "L3M-NM-04", f"V44 ({ts.V44}), V45 ({ts.V45})"))
    pp_can = "伏吟" if t == d else ("反吟" if frozenset((t, d)) in CHI_PHA_CACH else None)
    ra += _vuong_dong("can", t, p, la_thoi, pp_can)
    if chi_thang:
        ra.append(T(vuong_suy_thang(HANH_CAN[t], chi_thang), dt, "L3M-VS-02", "theo tháng; thiên bàn"))
        ra.append(T(vuong_suy_thang(HANH_CAN[d], chi_thang), f"dia_can:{d}", "L3M-VS-02", "theo tháng; địa bàn"))
    ra += _cap_trong_cung(t, d)
    # L3M-SK-02: giờ Giáp, năm sinh Giáp thì xét cả Giáp ẩn dưới nghi (việc thuộc Giáp do L5 chọn)
    an = [ten for ten, la_giap, can in (("giờ Giáp", gio[0] == "甲", kq["can_gio"]),
                                         ("năm sinh Giáp", bool(kq.get("nien_menh")) and kq["nien_menh"][0] == "甲",
                                          kq.get("can_nam"))) if la_giap and can == t]
    if an:
        ra += _cap_trong_cung("甲", d, f"{', '.join(an)}: Giáp ẩn dưới {t} (L3M-SK-02)")
    return ra


# ---------------------------------------------------------------- cả bàn
def _kiem_cau_hinh(ban, cau_hinh: CauHinh) -> None:
    """C2, C6 (KHUNG mục 5) trước khi tính gì: chỉ bàn Phi Bàn, hệ luận giải Minh Pháp, bộ cách cục của Minh Pháp."""
    kiem_to_hop(cau_hinh)  # C1–C6 chung (Minh Pháp × Chuyển Bàn → C2)
    bo = cau_hinh.bo_cach_cuc or cau_hinh.he_luan_giai
    if cau_hinh.he_luan_giai != HeLuanGiai.MINH_PHAP or bo != HeLuanGiai.MINH_PHAP:
        raise ToHopCam("C6", f"Bảng trạng thái L3 Minh Pháp không áp cho hệ luận giải {cau_hinh.he_luan_giai.value} "
                             f"(bộ cách cục {bo.value})")
    if cau_hinh.co_che != CoChe.PHI_BAN or not isinstance(ban, BanPhiBan):
        raise ToHopCam("C6", f"Bảng trạng thái L3 Minh Pháp chỉ áp lên bàn Phi Bàn (BanPhiBan), không áp lên "
                             f"{type(ban).__name__} ({cau_hinh.co_che.value})")
    kiem_pham_vi(cau_hinh)
    kiem_thao_bo(cau_hinh, "Phi Bàn")  # bàn Phi Bàn của máy chỉ lập bằng Tháo Bổ


def _kiem_tru(ten: str, x) -> None:
    if x is not None and x not in LUC_THAP:
        raise ValueError(f"{ten} phải là can chi (vd 甲子), nhận {x!r}")


def trang_thai(ban: BanPhiBan, ngay: str | None = None, thang: str | None = None, nien_menh: str | None = None,
               tham_so: ThamSo | None = None, cau_hinh: CauHinh = MINH_PHAP_U1) -> TrangThaiBanMP:
    """Trạng thái L3 Minh Pháp của bàn Phi Bàn. ngay, thang: can chi trụ ngày, tháng (không có thì bỏ giải không / giải mộ
    theo ngày, nguyệt / nhật phá, vượng suy theo tháng, chân / giả vượng suy). nien_menh: can chi năm sinh người hỏi
    (không có thì bỏ 年命空 và vai can năm sinh)."""
    _kiem_cau_hinh(ban, cau_hinh)
    for ten, x in (("ngay", ngay), ("thang", thang), ("nien_menh", nien_menh)):
        _kiem_tru(ten, x)
    ts = tham_so or ban.tham_so
    ts.kiem_ap_dung(PHI_BAN)
    ts.kiem_he(HE_MINH_PHAP)
    if ts.V13 != ban.tham_so.V13:  # can giờ Giáp trên thiên bàn phải theo đúng V13 đã lập bàn (năm Giáp: V48)
        raise ValueError(f"V13 của tham_so ({ts.V13}) khác V13 đã dùng lập bàn ({ban.tham_so.V13})")
    gio = ban.cuc.gio
    cg = can_gio_thien(ban, ts)
    kq = {"地乙": ban.cuc.cung_tuan_thu, "天乙": ban.cung_can_gio, "太乙": ban.cuc.cung_truc_su,
          "时干": cung_can_thien(ban, cg), "can_gio": cg, "can_khong": can_khong(gio)}
    if nien_menh:
        kq["nien_menh"] = nien_menh
        kq["can_nam"] = can_nam_thien(nien_menh, ts)
        kq["年命"] = cung_can_thien(ban, kq["can_nam"])
    cung = {p: tuple(_mot_cung(ban, p, kq, ngay, thang, ts)) for p in range(1, 10)}
    # L3M-TK-04: cách không mang tên, tính theo cung (chốt lần 2, điểm 6–7)
    khong = set(cung_khong(gio))
    ten_khong = (("地乙", "主空", "地乙 (cung tuần thủ địa bàn, chủ) rơi vào tuần không; cũng gọi 濡尾 / 濡屬"),
                 ("天乙", "没首", "天乙 (Trực Phù thiên bàn, khách) rơi vào tuần không"),
                 ("太乙", "失中", "太乙 (Trực Sử) rơi vào tuần không"),
                 ("时干", "无绪", "cung can giờ thiên bàn rơi vào tuần không"),
                 ("年命", "年命空", "cung can năm sinh thiên bàn rơi vào tuần không"))
    toan = tuple(TrangThaiMP(ten, f"cung:{kq[k]}", "L3M-TK-04", gc) for k, ten, gc in ten_khong
                 if k in kq and kq[k] in khong)
    cung_ten = {k: kq[k] for k in ("地乙", "天乙", "太乙", "时干", "年命") if k in kq}
    return TrangThaiBanMP(gio, ngay, thang, nien_menh, tuan_khong(gio), kq["can_khong"], cung_ten, am_can_chi(ban), toan,
                          cung, ban, ts)


# ---------------------------------------------------------------- quan hệ giữa hai cung
def _can_minh(ban: BanPhiBan, p: int) -> list:
    return [("thien", ban[p].thien_can), ("dia", ban[p].dia_can)]


def _chi_tang(ban: BanPhiBan, p: int) -> list:
    return [TANG_CHI[c] for _, c in _can_minh(ban, p) if c in TANG_CHI]


def _chi_quan_he(A: list, B: list, a: int, b: int, lop: str) -> list:
    """Quan hệ chi giữa hai cung trong một lớp: 破 (xung, L3M-PH-01), 合 (lục hợp), 三合 (L3M-XH-06), 刑 (L3M-KH-03).
    Lớp ám chi cũng gắn các mã này (không gắn L3M-XH-05): chi xung gọi 破 (chốt lần 2 điểm 5); lớp "am" cho biết là ám."""
    ra = []
    for x in A:
        for y in B:
            if XUNG_CHI[x] == y:
                ra.append(QuanHe("破", a, b, lop, f"{x}–{y} xung", "L3M-PH-01", True))
            if frozenset((x, y)) in LUC_HOP_CHI:
                ra.append(QuanHe("合", a, b, lop, f"{x}–{y} lục hợp; suy từ ví dụ", "L3M-XH-06", True))
            if HINH_CHI[x] == y:
                ra.append(QuanHe("刑", a, b, lop, f"{x} hình {y}; suy từ ví dụ", "L3M-KH-03"))
            if HINH_CHI[y] == x:
                ra.append(QuanHe("刑", b, a, lop, f"{y} hình {x}; suy từ ví dụ", "L3M-KH-03"))
    for bo in (TAM_HOP[0], TAM_HOP[2], TAM_HOP[3], TAM_HOP[1]):  # thứ tự liệt kê như trước khi gom (水 火 金 木)
        sa, sb = set(A) & set(bo), set(B) & set(bo)
        if sa and sb and (sa | sb) == set(bo):
            ra.append(QuanHe("三合", a, b, lop, f"{bo}: cung {a} có {''.join(sorted(sa, key=CHI.index))}, cung {b} có "
                             f"{''.join(sorted(sb, key=CHI.index))}; suy từ ví dụ", "L3M-XH-06", True))
    return ra


def _can_quan_he(x: str, y: str, a: int, b: int, lop: str, am: bool) -> list:
    """Hợp, xung, sinh khắc giữa can x (cung a) và can y (cung b)."""
    ra, cap = [], frozenset((x, y))
    if cap in NGU_HOP:
        ra.append(QuanHe("合", a, b, lop, f"{x}{y} hợp hóa {NGU_HOP[cap]}", "L3M-XH-05" if am else "L3M-XH-01", True))
    if cap in XUNG_CAN:
        ra.append(QuanHe("冲", a, b, lop, f"{x}{y} xung", "L3M-XH-05" if am else "L3M-XH-02", True))
    qh = quan_he_hanh(HANH_CAN[x], HANH_CAN[y])
    if qh == "比和":
        ra.append(QuanHe("比和", a, b, lop, f"{x}{y} cùng hành", "L3M-SK-04", True))
    elif qh in ("生", "克"):
        ra.append(QuanHe(qh, a, b, lop, f"{x} {qh} {y}", "L3M-SK-04"))
    else:
        ra.append(QuanHe(qh[1:], b, a, lop, f"{y} {qh[1:]} {x}", "L3M-SK-04"))
    return ra


def quan_he_hai_cung(tt: TrangThaiBanMP, a: int, b: int) -> tuple:
    """Mọi quan hệ L3 của cặp cung (a, b), có chiều (L3M-XH-07): trạng thái một bên (空, 入墓) · hành hai cung · can minh
    (song song thiên–thiên, địa–địa; chéo thiên–địa) · ám can · tàng chi · ám chi · tổng 互克, 协生, 俱比. Cùng cung → 同宫."""
    for x in (a, b):
        if x not in range(1, 10):
            raise ValueError(f"cung phải là 1…9, nhận {x!r}")
    ban = tt.ban
    if a == b:
        return (QuanHe("同宫", a, b, "ban", "hai đối tượng cùng một cung", "L3M-SK-04", True),)
    ra = []
    # một bên: không, mộ (phân bên kia / bên ta)
    for p in (a, b):
        ra += [QuanHe(t.ten, p, None, "ban", f"{t.doi_tuong}: {t.ghi_chu}", t.quy_tac)
               for t in tt[p] if t.ten in ("空", "入墓")]
    # tầng 1: hành hai cung
    qh = quan_he_hanh(HANH_CUNG[a], HANH_CUNG[b])
    if qh == "比和":
        ra.append(QuanHe("比和", a, b, "cung", "hai cung cùng hành", "L3M-SK-04", True))
    elif qh in ("生", "克"):
        ra.append(QuanHe(qh, a, b, "cung", f"hành cung {a} {qh} hành cung {b}", "L3M-SK-04"))
    else:
        ra.append(QuanHe(qh[1:], b, a, "cung", f"hành cung {b} {qh[1:]} hành cung {a}", "L3M-SK-04"))
    # tầng 2: can minh (song song, chéo), ám can
    for la, x in _can_minh(ban, a):
        for lb, y in _can_minh(ban, b):
            ra += _can_quan_he(x, y, a, b, f"{la}-{lb}", False)
    for x in (cc[0] for cc in tt.am[a]):
        for y in (cc[0] for cc in tt.am[b]):
            ra += _can_quan_he(x, y, a, b, "am", True)
    # chi: tàng chi, ám chi
    ra += _chi_quan_he(_chi_tang(ban, a), _chi_tang(ban, b), a, b, "tang")
    ra += _chi_quan_he([cc[1] for cc in tt.am[a]], [cc[1] for cc in tt.am[b]], a, b, "am")
    # tổng (XY-T tr.pdf 67–68, 72): trên can thiên, địa của hai cung
    minh = [q for q in ra if q.lop in ("thien-thien", "dia-dia", "thien-dia", "dia-thien")]
    for ten, tu_den in (("互克", "克"), ("协生", "生")):
        if any(q.ten == tu_den and q.tu == a for q in minh) and any(q.ten == tu_den and q.tu == b for q in minh):
            ra.append(QuanHe(ten, a, b, "ban", f"can hai cung {tu_den} lẫn nhau", "L3M-SK-04", True))
        else:
            # 「或天地並尅 / 並生」 (tr.pdf 67–68): thiên – thiên và địa – địa cùng một chiều (lượt 5 H1)
            for x in (a, b):
                if all(any(q.ten == tu_den and q.tu == x and q.lop == lop for q in minh) for lop in ("thien-thien", "dia-dia")):
                    ra.append(QuanHe(ten, x, b if x == a else a, "ban", f"天地並{tu_den}: thiên – thiên và địa – địa cùng {tu_den} một chiều",
                                     "L3M-SK-04", True))
    if all(any(q.ten == "比和" and q.lop == l for q in minh) for l in ("thien-thien", "dia-dia")):
        ra.append(QuanHe("俱比", a, b, "ban", "thiên cùng hành thiên, địa cùng hành địa", "L3M-SK-04", True))
    return tuple(ra)

# -*- coding: utf-8 -*-
"""L3 — trạng thái của bàn Phi Bàn theo Kỳ Môn Chỉ Quy (CQ).

Quy tắc: quy-tac/quy_tac_L3.csv (mã ghi ở từng hàm); kế hoạch KE_HOACH_L3_PHI_BAN.md (anh Dũng duyệt 05/11/2026).
L3 chỉ nêu trạng thái, mỗi trạng thái kèm mã quy tắc và nguồn để lớp chú giải dùng (KHUNG nguyên tắc 8);
không gán cát hung (L4–L5). Tên trạng thái giữ chữ của sách (空, 马, 旺相休囚废, 迫, 制, 击刑, 入墓, 伏吟, 返吟…).
- Tuần Không: L3-TK-01, L3-TK-02 — tính theo cả trụ ngày lẫn trụ giờ (CQ không nói trụ nào).
- Dịch Mã: L3-DM-01 — theo chi giờ, nguồn KNCM (CQ không định nghĩa).
- Vượng suy: L3-VS-01 (can, môn, thần, cung), L3-VS-02 (cửu tinh, V27), L3-VS-03 (tháng và mùa).
- Môn–cung, bức/chế, sinh khắc với cung: L3-BC-01…03. Kích hình: L3-KH-01.
- Nhập mộ: L3-NM-01 (tam kỳ, V26), L3-NM-02 (thời can), L3-NM-03 (tinh, môn).
- Phục/phản ngâm: L3-PP-01…03.
"""
from dataclasses import dataclass

from .bien_the import HE_PHI_BAN_CO, ThamSo
from .co_so import (CHI, CHI_CUNG, HANH_CAN, HANH_CHI, HANH_CUNG, HANH_MON, HANH_SAO, HANH_THAN, KHAC, KICH_HINH,
                    LUC_THAP, MON_9, SAO, SINH, doi_xung)
from .l2_phi_ban import BanPhiBan
from .loi import ChuaCoNguon, ToHopCam

# Nguồn của từng quy tắc = cột sach, vi_tri, trang_in của quy-tac/quy_tac_L3.csv (test_l3_trang_thai.py kiểm)
NGUON = {
    "L3-TK-01": "CQ tr.pdf 20 [in 5]",
    "L3-TK-02": "CQ tr.pdf 246 [in 231]",
    "L3-DM-01": "KNCM tr.pdf 118 [in 90]",
    "L3-VS-01": "CQ tr.pdf 222 [in 207]",
    "L3-VS-02": "CQ tr.pdf 23 [in 8]",
    "L3-BC-01": "CQ tr.pdf 40 [in 25]",
    "L3-BC-02": "CQ tr.pdf 235–244 [in 220–229]",
    "L3-BC-03": "CQ tr.pdf 255 [in 240]",
    "L3-KH-01": "CQ tr.pdf 39 [in 24]",
    "L3-NM-01": "CQ tr.pdf 39 [in 24]",
    "L3-NM-02": "CQ tr.pdf 40 [in 25]",
    "L3-NM-03": "CQ tr.pdf 40 [in 25]",
    "L3-PP-01": "CQ tr.pdf 40 [in 25]",
    "L3-PP-02": "CQ tr.pdf 40 [in 25]",
    "L3-PP-03": "CQ tr.pdf 235–243 [in 220–228]",
}
SUY = "suy theo ngũ hành, sách không ghi"


@dataclass(frozen=True)
class TrangThai:
    ten: str        # chữ của sách
    doi_tuong: str  # "cung", "ban", "sao:蓬", "mon:休", "can:戊", "than:符", "gio:戊戌"
    quy_tac: str    # mã quy tắc L3-…
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]


# ---- Tuần Không, Dịch Mã ----
def tuan_khong(can_chi: str) -> str:
    """Hai chi tuần không (L3-TK-01): hai chi đứng sau chi của can Quý cuối tuần."""
    t = LUC_THAP.index(can_chi) // 10 * 10
    return CHI[(t + 10) % 12] + CHI[(t + 11) % 12]


def cung_khong(can_chi: str) -> tuple[int, ...]:
    """Cung có chi tuần không (L3-TK-02, chi → cung L0-LP-06); Trung 5 không có chi nên không bao giờ trống."""
    return tuple(sorted({CHI_CUNG[c] for c in tuan_khong(can_chi)}))


MA = {**dict.fromkeys("申子辰", "寅"), **dict.fromkeys("寅午戌", "申"), **dict.fromkeys("巳酉丑", "亥"),
      **dict.fromkeys("亥卯未", "巳")}


def dich_ma(chi: str) -> str:
    """Chi Dịch Mã (L3-DM-01, KNCM tr.in 90–91): Thân Tý Thìn mã ở Dần, Dần Ngọ Tuất ở Thân, Tỵ Dậu Sửu ở Hợi,
    Hợi Mão Mùi ở Tỵ."""
    return MA[chi]


# ---- Sinh khắc, môn–cung, bức/chế ----
def sinh_khac(hanh: str, hanh_cung: str) -> str:
    """Quan hệ của một hành với hành của cung (L3-NH-05, L3-BC-03): 比和, 生宫, 宫生, 克宫, 宫克."""
    if hanh == hanh_cung:
        return "比和"
    if SINH[hanh] == hanh_cung:
        return "生宫"
    if SINH[hanh_cung] == hanh:
        return "宫生"
    if KHAC[hanh] == hanh_cung:
        return "克宫"
    return "宫克"


TEN_MON_CUNG = {"比和": "比和", "生宫": "门生宫", "宫生": "宫生门", "克宫": "门克宫", "宫克": "宫克门"}


def mon_cung(mon: str, cung: int) -> str:
    """Quan hệ môn–cung theo chữ của CQ quyển 37 (L3-BC-02): 比和, 门生宫, 宫生门, 门克宫, 宫克门."""
    return TEN_MON_CUNG[sinh_khac(HANH_MON[mon], HANH_CUNG[cung])]


def buc_che(mon: str, cung: int) -> str | None:
    """迫 khi môn khắc cung, 制 khi cung khắc môn (L3-BC-01); còn lại None."""
    return {"门克宫": "迫", "宫克门": "制"}.get(mon_cung(mon, cung))


# ---- Vượng suy ----
MUA = {**dict.fromkeys("寅卯辰", "木"), **dict.fromkeys("巳午未", "火"), **dict.fromkeys("申酉戌", "金"),
       **dict.fromkeys("亥子丑", "水")}  # bảng 4 mùa (L3-VS-03)
THANG_CA = HANH_CHI  # câu ca: tháng 3, 6, 9, 12 Thổ (5 khí = hành của chi tháng, co_so)


def vuong_suy_bang(hanh: str, thang_chi: str) -> str:
    """Bảng 4 mùa (L3-VS-01), lấy mùa làm 'ta': mùa sinh → 旺, cùng → 相, sinh mùa → 废, mùa khắc → 休, khắc mùa → 囚."""
    m = MUA[thang_chi]
    if hanh == m:
        return "相"
    if SINH[m] == hanh:
        return "旺"
    if SINH[hanh] == m:
        return "废"
    if KHAC[m] == hanh:
        return "休"
    return "囚"


def vuong_suy_ca(hanh: str, thang_chi: str) -> str:
    """Câu ca Yên Ba Điếu Tẩu (L3-VS-02), lấy sao làm 'ta': cùng → 相, sao sinh tháng → 旺, tháng sinh sao → 废,
    sao khắc tháng → 休, tháng khắc sao → 囚."""
    m = THANG_CA[thang_chi]
    if hanh == m:
        return "相"
    if SINH[hanh] == m:
        return "旺"
    if SINH[m] == hanh:
        return "废"
    if KHAC[hanh] == m:
        return "休"
    return "囚"


def hanh_cua(doi_tuong: str) -> str | None:
    loai, x = doi_tuong.split(":")
    if loai == "cung":
        return HANH_CUNG[int(x)]
    return {"sao": HANH_SAO, "mon": HANH_MON, "can": HANH_CAN, "than": HANH_THAN}[loai][x]


def vuong_suy(doi_tuong: str, thang_chi: str, tham_so: ThamSo = ThamSo()) -> tuple[str, str]:
    """(trạng thái, mã quy tắc) của 'sao:蓬', 'mon:休', 'can:乙', 'than:合', 'cung:1' trong tháng có chi thang_chi."""
    h = hanh_cua(doi_tuong)
    if h is None:
        raise ChuaCoNguon(f"{doi_tuong}: CQ tr.pdf 19 [in 4] ghi 'ngũ hành hóa khí', không có hành để xếp vượng suy")
    if doi_tuong.startswith("sao:") and tham_so.V27 == "a":
        return vuong_suy_ca(h, thang_chi), "L3-VS-02"
    return vuong_suy_bang(h, thang_chi), "L3-VS-01"


# ---- Kích hình, nhập mộ ----
# L3-KH-01, cả 6 nghi: KICH_HINH (co_so)
TAM_KY_MO = {"a": {"乙": {2}, "丙": {6}, "丁": {8}}, "b": {"乙": {2, 6}, "丙": {6}, "丁": {8}},
             "c": {"乙": {6}, "丙": {6}, "丁": {8}}}  # L3-NM-01, theo V26
THOI_CAN_MO = {"戊戌", "壬辰", "丙戌", "癸未", "丁丑"}  # L3-NM-02
TINH_MON_MO = {**dict.fromkeys("休蓬", 4), **dict.fromkeys("惊开心柱", 8), **dict.fromkeys("伤杜冲辅", 2),
               **dict.fromkeys("景英", 6), **dict.fromkeys("生死任芮禽", 4)}  # L3-NM-03
TINH_MON_MO_SUY = {"中": 4}  # Trung môn: hành Thổ như Sinh, Tử


def kich_hinh(can: str, cung: int) -> bool:
    """Lục nghi kích hình (L3-KH-01): can thiên bàn ở cung bị hình."""
    return KICH_HINH.get(can) == cung


def tam_ky_nhap_mo(can: str, cung: int, tham_so: ThamSo = ThamSo()) -> bool:
    """Tam kỳ nhập mộ (L3-NM-01, V26)."""
    return cung in TAM_KY_MO[tham_so.V26].get(can, ())


def thoi_can_nhap_mo(gio: str) -> bool:
    """Thời can nhập mộ (L3-NM-02)."""
    return gio in THOI_CAN_MO


def tinh_mon_nhap_mo(ten: str, cung: int) -> bool:
    """Sao hoặc môn ở cung mộ (L3-NM-03)."""
    return {**TINH_MON_MO, **TINH_MON_MO_SUY}[ten] == cung


def nhap_mo(doi_tuong: str, cung: int, tham_so: ThamSo = ThamSo()) -> bool:
    loai, x = doi_tuong.split(":")
    if loai in ("sao", "mon"):
        return tinh_mon_nhap_mo(x, cung)
    if loai == "can" and x in "乙丙丁":
        return tam_ky_nhap_mo(x, cung, tham_so)
    raise ChuaCoNguon(f"{doi_tuong}: CQ không có bảng nhập mộ cho đối tượng này (chỉ tam kỳ, tinh, môn, thời can)")


# ---- Tổng hợp cho một bàn ----
@dataclass(frozen=True)
class TrangThaiBan:
    gio: str
    ngay: str | None
    thang: str | None
    khong_gio: str              # hai chi tuần không theo trụ giờ
    khong_ngay: str | None      # theo trụ ngày
    ma_gio: str                 # chi Dịch Mã theo chi giờ
    phuc_ngam: frozenset        # phần phục ngâm cả bàn: "sao" (kèm can thiên bàn), "than", "mon"
    phan_ngam: frozenset        # phần phản ngâm cả bàn (Trung 5 không xét)
    toan_ban: tuple             # TrangThai của cả bàn
    cung: dict                  # cung -> tuple[TrangThai, ...]

    def __getitem__(self, cung: int) -> tuple:
        return self.cung[cung]

    def co(self, cung: int, ten: str, doi_tuong: str | None = None) -> bool:
        return any(t.ten == ten and (doi_tuong is None or t.doi_tuong == doi_tuong) for t in self.cung[cung])

    def tat_ca(self):
        yield from self.toan_ban
        for ds in self.cung.values():
            yield from ds


def _mot_cung(ban: BanPhiBan, p: int, ngay, thang, ts: ThamSo) -> list:
    o, dx, gio = ban[p], doi_xung(p), ban.cuc.gio
    ra = []
    if p in cung_khong(gio):
        ra.append(TrangThai("空", "cung", "L3-TK-02", "theo trụ giờ"))
    if ngay and p in cung_khong(ngay):
        ra.append(TrangThai("空", "cung", "L3-TK-02", "theo trụ ngày"))
    if p == CHI_CUNG[dich_ma(gio[1])]:
        ra.append(TrangThai("马", "cung", "L3-DM-01", "theo chi giờ; nguồn ngoài sách chủ đạo (KNCM)"))
    # môn
    mon = f"mon:{o.mon}"
    suy = SUY if o.mon == "中" or (o.mon == "景" and p == 5) else ""
    ra.append(TrangThai(mon_cung(o.mon, p), mon, "L3-BC-02", suy))
    if buc_che(o.mon, p):
        ra.append(TrangThai(buc_che(o.mon, p), mon, "L3-BC-01", suy))
    # sinh khắc với cung của sao, can, thần thiên bàn
    for dt in (f"sao:{o.thien_sao}", f"can:{o.thien_can}", f"than:{o.thien_than}"):
        if hanh_cua(dt):
            ra.append(TrangThai(sinh_khac(hanh_cua(dt), HANH_CUNG[p]), dt, "L3-BC-03"))
    # vượng suy theo tháng
    if thang:
        for dt in (f"sao:{o.thien_sao}", mon, f"can:{o.thien_can}", f"than:{o.thien_than}", f"cung:{p}"):
            if hanh_cua(dt):
                ten, ma = vuong_suy(dt, thang[-1], ts)
                ra.append(TrangThai(ten, dt, ma))
    # kích hình, nhập mộ
    if kich_hinh(o.thien_can, p):
        ra.append(TrangThai("击刑", f"can:{o.thien_can}", "L3-KH-01"))
    if tam_ky_nhap_mo(o.thien_can, p, ts):
        ra.append(TrangThai("入墓", f"can:{o.thien_can}", "L3-NM-01", f"V26 ({ts.V26})"))
    for loai, x in (("sao", o.thien_sao), ("mon", o.mon)):
        if tinh_mon_nhap_mo(x, p):
            ra.append(TrangThai("入墓", f"{loai}:{x}", "L3-NM-03", SUY if x in TINH_MON_MO_SUY else ""))
    # phục ngâm, phản ngâm từng phần
    if o.thien_sao == o.sao_goc:
        ra.append(TrangThai("伏吟", f"sao:{o.thien_sao}", "L3-PP-01", "kèm can thiên bàn"))
    if o.mon == o.mon_goc:
        ra.append(TrangThai("伏吟", mon, "L3-PP-01"))
    if o.thien_than == o.dia_than:
        ra.append(TrangThai("伏吟", f"than:{o.thien_than}", "L3-PP-01"))
    if dx:
        if o.thien_sao == SAO[dx - 1]:
            ra.append(TrangThai("返吟", f"sao:{o.thien_sao}", "L3-PP-02", "kèm can thiên bàn"))
        if o.mon == MON_9[dx - 1]:
            ra.append(TrangThai("返吟", mon, "L3-PP-02"))
        if o.thien_than == ban[dx].dia_than:
            ra.append(TrangThai("返吟", f"than:{o.thien_than}", "L3-PP-02"))
        # phục/phản ngâm cách: môn và sao cùng cung gốc (quyển 37 chỉ có 8 môn, không có Trung môn)
        n = MON_9.index(o.mon) + 1
        if n == SAO.index(o.thien_sao) + 1 and n != 5:
            if n == p:
                ra.append(TrangThai("伏吟格", f"{mon}+sao:{o.thien_sao}", "L3-PP-03"))
            elif n == dx:
                ra.append(TrangThai("返吟格", f"{mon}+sao:{o.thien_sao}", "L3-PP-03"))
    return ra


def trang_thai(ban: BanPhiBan, ngay: str | None = None, thang: str | None = None,
               tham_so: ThamSo | None = None) -> TrangThaiBan:
    """Trạng thái L3 của bàn. ngay, thang: can chi trụ ngày, trụ tháng (không có thì bỏ tuần không theo ngày,
    vượng suy)."""
    if not isinstance(ban, BanPhiBan):  # C6 (KHUNG mục 5): bảng trạng thái này là của CQ, viết cho bàn Phi Bàn
        raise ToHopCam("C6", f"Bảng trạng thái L3 của Kỳ Môn Chỉ Quy chỉ áp lên bàn Phi Bàn (BanPhiBan), không áp lên "
                             f"{type(ban).__name__}")
    ts = tham_so or ban.tham_so
    ts.kiem_he(HE_PHI_BAN_CO)  # V44, V45 (Minh Pháp) khác mặc định → ChuaHoTro, không lặng lẽ bỏ qua (05/12/2026)
    gio = ban.cuc.gio
    cung = {p: tuple(_mot_cung(ban, p, ngay, thang, ts)) for p in range(1, 10)}
    phuc, phan = set(), set()
    for phan_tu in ("sao", "mon", "than"):
        if all(any(t.ten == "伏吟" and t.doi_tuong.startswith(phan_tu + ":") for t in cung[p]) for p in range(1, 10)):
            phuc.add(phan_tu)
        if all(any(t.ten == "返吟" and t.doi_tuong.startswith(phan_tu + ":") for t in cung[p]) for p in range(1, 10)
               if p != 5):
            phan.add(phan_tu)
    toan = []
    if phuc == {"sao", "mon", "than"}:
        toan.append(TrangThai("伏吟", "ban", "L3-PP-01", "sao, thần, môn đều ở cung gốc"))
    if phan == {"sao", "mon", "than"}:
        toan.append(TrangThai("返吟", "ban", "L3-PP-02", "sao, thần, môn đều ở cung đối xung"))
    if thoi_can_nhap_mo(gio):
        toan.append(TrangThai("入墓", f"gio:{gio}", "L3-NM-02"))
    return TrangThaiBan(gio, ngay, thang, tuan_khong(gio), tuan_khong(ngay) if ngay else None, dich_ma(gio[1]),
                        frozenset(phuc), frozenset(phan), tuple(toan), cung)

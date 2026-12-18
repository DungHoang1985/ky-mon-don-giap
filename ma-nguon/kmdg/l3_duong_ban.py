# -*- coding: utf-8 -*-
"""L3 — trạng thái của bàn Chuyển Bàn (Dương Bàn) theo Thần Kỳ Chi Môn (TKCM) và Khai Ngộ Chi Môn (KNCM).

Quy tắc: các dòng `L3D-…` của quy-tac/quy_tac_L3.csv (mã ghi ở từng hàm); kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md
(anh Dũng duyệt 11/11/2026: KNCM nói rõ hơn hoặc tự nói sửa → mặc định KNCM, cách của TKCM thành giá trị khác của
biến thể). Tám chỗ đọc của lượt này anh Dũng duyệt 12/11/2026 (BAN_GIAO phiên 12/11/2026), sau khi đo trên lời tác giả:
- Sách không nói lớp thì can là can thiên bàn; can địa bàn vẫn có trạng thái, ghi rõ lớp (`dia_can:`).
- Tuần không hiện theo cả trụ giờ (chính) lẫn trụ ngày.
- Cung góc hiện cả hai trạng thái trường sinh; 10 ô lẫn nhóm xếp 旺相 theo 长生 / 帝旺.
- Can địa bàn Trung 5 tính ở Khôn 2; cung 5 không có trạng thái riêng.
- 乙 nhập mộ ở 乾6 và 坤2 (V37); can 旺 hoặc 相 theo tháng ở cung mộ là 入库 (KNCM tr.pdf 77).
- Kích hình: mọi nghi thiên bàn + 3 cặp thiên trên địa + nghi địa bàn, mỗi loại một mã (V36).
- 门生宫 = 和, 宫生门 = 义.
L3 chỉ nêu trạng thái kèm mã quy tắc và nguồn; không gán cát hung (L4–L5). Tên trạng thái giữ chữ sách.

Phần đầu tệp là bảng và hàm thuần (không cần bàn); phần sau gom trạng thái của một `BanChuyenBan`.
Bộ này chỉ nhận bàn Chuyển Bàn: bàn Phi Bàn bị chặn C6 (bộ của Kỳ Môn Chỉ Quy ở l3_trang_thai.py chặn chiều ngược lại).
"""
from dataclasses import dataclass

from .bien_the import BIEN_THE, ThamSo, kiem_chua_noi
from .co_so import (BUC_CHE_HOA_NGHIA, CAN, CHI, CHI_CUNG, CUNG_CHI, HANH_CAN, HANH_CHI, HANH_CUNG, HANH_MON, HANH_SAO,
                    KHAC, KICH_HINH, MON_8, NGHI_TUAN, NGHI_XUNG, SAO, SINH, VONG_8, doi_xung)
from .l1_cuc import MON_GOC_8
from .l2_chuyen_ban import BanChuyenBan
from .l3_trang_thai import cung_khong, dich_ma, tuan_khong
from .loi import ChuaHoTro, ToHopCam

# ---- Ngũ hành ----
HANH_MON_8 = {m: HANH_MON[m] for m in MON_8}  # TKCM tr.pdf 132–135 (cùng L3-NH-04, không có Trung môn)
# L3D-NH-01, L3D-NH-02: 8 thần. 值符 theo V34 (KNCM: Giáp Mộc, tr.pdf 84; TKCM: Thổ, tr.pdf 140).
HANH_THAN_8 = {"蛇": "火", "阴": "金", "合": "木", "白": "金", "玄": "水", "地": "土", "天": "金"}
HANH_TRUC_PHU = {"a": "木", "b": "土"}  # V34
# CUNG_CHI (co_so): L0-LP-06; Trung 5 không có chi
THANG_HANH = HANH_CHI  # L3D-VS-01: 5 khí, tháng tứ quý là Thổ (= hành của chi tháng, co_so)


# ---- Vượng suy ----
def vuong_suy_thang(hanh: str, chi_thang: str) -> str:
    """旺相休囚死 của can, môn, cung, thần theo tháng (L3D-VS-01; KNCM tr.pdf 66 「当令者旺，我生者相，生我者休，
    克我者囚，我克者死」 — 'ta' là hành đương lệnh; TKCM tr.pdf 132–135 cho 8 môn cùng bảng)."""
    lenh = THANG_HANH[chi_thang]
    if hanh == lenh:
        return "旺"
    if SINH[lenh] == hanh:
        return "相"
    if SINH[hanh] == lenh:
        return "休"
    if KHAC[hanh] == lenh:
        return "囚"
    return "死"


def vuong_suy_sao(sao: str, hanh_doi_chieu: str) -> str:
    """旺相休囚废 của cửu tinh so với một hành (hành tháng hoặc hành cung) theo câu ca 烟波钓叟歌, lấy sao làm 'ta'
    (L3D-VS-02, L3D-VS-03): cùng hành 相, sao sinh 旺, sinh sao 废, sao khắc 休, khắc sao 囚."""
    h = HANH_SAO[sao]
    if h == hanh_doi_chieu:
        return "相"
    if SINH[h] == hanh_doi_chieu:
        return "旺"
    if SINH[hanh_doi_chieu] == h:
        return "废"
    if KHAC[h] == hanh_doi_chieu:
        return "休"
    return "囚"


def vuong_suy_sao_thang(sao: str, chi_thang: str) -> str:
    """Theo tháng (L3D-VS-02; TKCM tr.pdf 180 「主要按月令、节气来断」)."""
    return vuong_suy_sao(sao, THANG_HANH[chi_thang])


def vuong_suy_sao_cung(sao: str, cung: int) -> str:
    """Theo cung sao rơi vào (L3D-VS-03; KNCM tr.pdf 67 「应以落宫为主来判断，兼看月令」)."""
    return vuong_suy_sao(sao, HANH_CUNG[cung])


def vuong_suy_sao_chinh(sao: str, cung: int, chi_thang: str, tham_so: ThamSo = ThamSo()) -> str:
    """Một bậc vượng suy của sao cho câu luận cần 「旺相」 (V33): (a) theo cung, (b) theo tháng. L3 luôn hiện cả hai."""
    return vuong_suy_sao_cung(sao, cung) if tham_so.V33 == "a" else vuong_suy_sao_thang(sao, chi_thang)


# ---- Mười hai trường sinh của thập can (L3D-TS-01…03) ----
TRUONG_SINH_12 = ("长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养")
# Chi trường sinh: TKCM tr.pdf 128 [in 108]; 戊 như 丙, 己 như 丁 (KNCM tr.pdf 71). Can dương đi thuận, can âm đi nghịch.
CHI_TRUONG_SINH = dict(zip(CAN, "亥午寅酉寅酉巳子申卯"))
NHOM_TRUONG_SINH = {**dict.fromkeys(TRUONG_SINH_12[:5], "旺相"), **dict.fromkeys(TRUONG_SINH_12[5:10], "休囚"),
                    **dict.fromkeys(TRUONG_SINH_12[10:], "中平")}  # L3D-TS-03, KNCM tr.pdf 77


def truong_sinh(can: str, chi: str) -> str:
    """Trạng thái của can tại một chi (L3D-TS-01)."""
    chieu = 1 if CAN.index(can) % 2 == 0 else -1
    return TRUONG_SINH_12[(CHI.index(chi) - CHI.index(CHI_TRUONG_SINH[can])) * chieu % 12]


def truong_sinh_cung(can: str, cung: int) -> tuple:
    """Trạng thái của can tại cung: cung góc có 2 chi → 2 trạng thái theo thứ tự chi (L3D-TS-02, KNCM tr.pdf 68–76).
    Trung 5 không có chi → ()."""
    return tuple(truong_sinh(can, c) for c in CUNG_CHI.get(cung, ""))


def nhom_dia_loi(can: str, cung: int) -> tuple:
    """(nhóm 旺相 / 休囚 / 中平, ghi chú) của can tại cung theo 12 trường sinh (L3D-TS-03). Ở 10 ô cung góc có hai
    trạng thái khác nhóm (养/长生, 衰/帝旺) lấy theo 长生 / 帝旺: sách không nêu quy tắc, suy từ 20 / 20 câu ví dụ
    (anh Dũng duyệt 12/11/2026)."""
    ts = truong_sinh_cung(can, cung)
    nhom = {NHOM_TRUONG_SINH[t] for t in ts}
    if len(nhom) == 1:
        return nhom.pop(), ""
    return "旺相", f"ô lẫn nhóm ({'/'.join(ts)}): lấy theo {'长生' if '长生' in ts else '帝旺'}, suy từ ví dụ sách"


def cung_mo(can: str) -> int:
    """Cung có chi mộ của can (L3D-NM-03, TKCM tr.pdf 128: 辰 mộ 壬辛; 戌 mộ 丙戊乙; 丑 mộ 庚丁己; 未 mộ 甲癸)."""
    return next(p for p in CUNG_CHI if "墓" in truong_sinh_cung(can, p))


def co_at_canh_hop(o) -> str:
    """Cờ 「乙庚合不为格」 cho 庚格 ở ô cung o (dùng chung cho ứng kỳ L5D-UK-06 và 庚格 của mục dụng thần), "" nếu không có 乙.

    TKCM tr.pdf 292 「乙庚合，不为格」, KNCM tr.pdf 131 「一般情况下…乙与庚同时出现在天盘之上或地盘之上…此庚格也就不成立了」; nhưng cả 5 ví dụ
    tác giả có 乙 trong cung 庚格 vẫn dùng cách (TKCM tr.pdf 350, 417; KNCM tr.pdf 205, 293, 315). Lượt 5 (kiểm toán AI
    2026-12-06-luot5-at-canh-hop, lần 2, phương án d): KHÔNG loại cách, chỉ gắn cờ; phạm vi cờ: cung có 乙 ở lớp nào cũng tính.
    """
    th = [c for c in (o.thien_can, o.thien_can_ky) if c]
    di = [c for c in (o.dia_can, o.dia_can_ky) if c]
    if "乙" not in th + di:
        return ""
    loai = []
    if "乙" in th and "庚" in th or "乙" in di and "庚" in di:
        loai.append("乙, 庚 cùng lớp")
    if "庚" in th and "乙" in di:
        loai.append("庚加乙")
    if "乙" in th and "庚" not in th:
        loai.append("乙 thiên")
    return ("乙庚合 (" + ", ".join(loai or ["cung có 乙"]) + "): sách nói 不为格 (TKCM tr.pdf 292, KNCM tr.pdf 131) nhưng ví dụ tác giả "
            "vẫn dùng cách (TKCM tr.pdf 350, 417; KNCM tr.pdf 205, 293, 315) — máy không bỏ cách, người xem tự cân")


# ---- Môn với cung ----
def mon_cung(mon: str, cung: int) -> str:
    """Quan hệ ngũ hành môn–cung: 比和, 门生宫, 宫生门, 门克宫, 宫克门."""
    m, c = HANH_MON_8[mon], HANH_CUNG[cung]
    if m == c:
        return "比和"
    if SINH[m] == c:
        return "门生宫"
    if SINH[c] == m:
        return "宫生门"
    return "门克宫" if KHAC[m] == c else "宫克门"


# L3D-MC-01: 门克宫 = 迫, 宫克门 = 制, 门生宫 = 和, 宫生门 = 义 (TKCM tr.pdf 135, 162; KNCM tr.pdf 80; anh Dũng duyệt
# 12/11/2026 — TKCM tr.pdf 158 in ngược 和 / 义). Bảng: BUC_CHE_HOA_NGHIA (co_so).
# L3D-MC-02: nhãn môn lâm cung của TKCM tr.pdf 132–135 [in 112–115], 63 / 64 ô (伤门 ở 巽4 sách không ghi).
MON_LAM_CUNG = {
    "开": {6: "伏吟", 4: "反吟", 8: "入墓", 9: "受制", 2: "大吉", 7: "旺相", 1: "次吉", 3: "为迫"},
    "休": {1: "伏吟", 9: "反吟", 4: "入墓", 2: "受克", 8: "受克", 6: "大吉", 7: "大吉", 3: "次吉"},
    "生": {8: "伏吟", 2: "反吟", 4: "入墓", 3: "受克", 9: "大吉", 6: "次吉", 7: "次吉", 1: "被迫"},
    "伤": {3: "伏吟", 7: "反吟", 2: "入墓", 1: "生旺大凶", 6: "受制", 8: "被迫大凶", 9: "泄气"},
    "杜": {4: "伏吟", 6: "反吟", 2: "入墓", 7: "受克", 8: "被迫", 1: "受生", 3: "比和", 9: "泄气"},
    "景": {9: "伏吟", 1: "反吟", 6: "入墓", 7: "被迫", 3: "生旺", 4: "生旺", 2: "生宫", 8: "生宫"},
    "死": {2: "伏吟", 8: "反吟", 4: "入墓", 3: "受克", 9: "生旺大凶", 1: "被迫大凶", 6: "相生", 7: "相生"},
    "惊": {7: "伏吟", 3: "反吟", 8: "入墓", 9: "受制", 4: "为迫", 1: "泄气", 2: "受生", 6: "比和"},
}
MON_MO = {m: next(p for p, n in MON_LAM_CUNG[m].items() if n == "入墓") for m in MON_LAM_CUNG}  # L3D-NM-04
# L3D-NM-07: sao, thần nhập mộ theo ngũ hành — cùng bảng mộ với 8 môn (Mộc ở Khôn 2, Hỏa ở Càn 6, Kim ở Cấn 8, Thủy và Thổ
# ở Tốn 4). Phần lý thuyết hai sách không nêu; lấy từ lời ví dụ (chỉ hành Mộc có câu sách); anh Dũng duyệt 12/11/2026.
MO_HANH = {"木": 2, "火": 6, "金": 8, "水": 4, "土": 4}

# ---- Kích hình, nhập mộ, tam kỳ thụ chế ----
# L3D-KH-01 (TKCM tr.pdf 161; KNCM tr.pdf 150): KICH_HINH (co_so)
TEN_HINH = {"戊": "子卯刑", "己": "戌未刑", "庚": "申寅刑", "辛": "午午自刑", "壬": "辰辰自刑", "癸": "寅巳刑"}
# L3D-KH-03 (KNCM tr.pdf 150): cặp can thiên bàn trên can địa bàn cũng thành kích hình.
KICH_HINH_CAP = {("辛", "辛"): "午午自刑", ("壬", "壬"): "辰辰自刑", ("庚", "癸"): "申寅相刑"}
KICH_HINH_PHAM_VI = {"a": ("thien", "cap", "dia"), "b": ("thien", "cap"), "c": ("thien",), "d": ("truc_phu",)}  # V36
# L3D-NM-01, theo V37: (a) TKCM tr.pdf 161 「或坤二宫」; (b) KNCM tr.pdf 151 chỉ 乾6.
TAM_KY_MO = {"a": {"乙": (6, 2), "丙": (6,), "丁": (8,)}, "b": {"乙": (6,), "丙": (6,), "丁": (8,)}}
TAM_KY_THU_CHE_CUNG = {"乙": (6, 7), "丙": (1,), "丁": (1,)}   # L3D-TC-01 (TKCM tr.pdf 162; KNCM tr.pdf 151)
TAM_KY_THU_CHE_CAN = {"乙": "庚辛", "丙": "壬癸", "丁": "壬癸"}  # L3D-TC-02 (TKCM tr.pdf 162: gặp địa can khắc)
XUNG_NGHI = NGHI_XUNG  # chi tuần thủ xung nhau: 子午, 戌辰, 申寅 (co_so)
# Lời cờ của cặp xung (L3D-NM-06): chỉ ghi chú, không bỏ trạng thái nhập mộ (anh Dũng duyệt 12/11/2026). L4, L5 chép lại
# nguyên lời này ở mọi mục suy ra từ trạng thái nhập mộ mang cờ (T3-a, anh Dũng chốt 15/11/2026: can Trung 5 gửi áp như
# can chính). KHOA_CO_XUNG: chữ dùng để nhận ra cờ trong ghi chú.
KHOA_CO_XUNG = "冲则不为入墓"
CO_XUNG = "can thiên và can địa có chi tuần thủ xung nhau: 「冲则不为入墓」 (KNCM tr.pdf 78)"


def co_xung(ghi_chu: str) -> str:
    """Lời cờ 「冲则不为入墓」 nếu ghi chú của một trạng thái / cách mang cờ, không thì chuỗi rỗng."""
    return CO_XUNG if KHOA_CO_XUNG in (ghi_chu or "") else ""
# NGHI_TUAN (co_so): chi tuần thủ -> nghi
CHI_MAC_DINH = ("V35",)  # biến thể L3 Dương Bàn chỉ lập trình giá trị mặc định (giá trị khác: hai cách đọc, chưa chốt)


def can_tru(tru: str, tham_so: ThamSo = ThamSo()) -> str:
    """Can của một trụ để tìm trên bàn; trụ Giáp lấy nghi tuần thủ của chính trụ đó (V13 a) hoặc 戊 (V13 b)."""
    if tru[0] != "甲":
        return tru[0]
    return NGHI_TUAN[tru[1]] if tham_so.V13 == "a" else "戊"


def kich_hinh(can: str, cung: int) -> bool:
    """Nghi ở cung bị hình theo bảng 6 nghi (L3D-KH-01)."""
    return KICH_HINH.get(can) == cung


def tam_ky_nhap_mo(can: str, cung: int, tham_so: ThamSo = ThamSo()) -> bool:
    """Tam kỳ nhập mộ (L3D-NM-01, V37)."""
    return cung in TAM_KY_MO[tham_so.V37].get(can, ())


def o_cung_mo(can: str, cung: int, tham_so: ThamSo = ThamSo()) -> bool:
    """Can ở cung mộ của nó: tam kỳ theo L3D-NM-01 (V37), lục nghi theo bảng mộ 10 can (L3D-NM-03)."""
    if can in "乙丙丁":
        return tam_ky_nhap_mo(can, cung, tham_so)
    return cung_mo(can) == cung


def mo_hay_kho(can: str, chi_thang: str) -> str:
    """入库 khi can 旺 hoặc 相 theo tháng, còn lại 入墓 (L3D-NM-06, KNCM tr.pdf 77; anh Dũng duyệt 12/11/2026)."""
    return "入库" if vuong_suy_thang(HANH_CAN[can], chi_thang) in "旺相" else "入墓"


def noi_ngoai(don: str, cung: int) -> str:
    """内盘 / 外盘 (L3D-NN-01): dương độn 1, 8, 3, 4 là nội; 9, 2, 7, 6 là ngoại; âm độn ngược lại."""
    return "内盘" if (cung in (1, 8, 3, 4)) == (don == "阳") else "外盘"


# ---- Nguồn của từng quy tắc = cột sach, vi_tri, trang_in của quy-tac/quy_tac_L3.csv (test_l3_duong_ban.py kiểm) ----
NGUON = {
    "L3D-NH-01": "TKCM tr.pdf 140–141 [in 120–121]",
    "L3D-NH-02": "KNCM tr.pdf 84–86 [in 56–58]",
    "L3D-TK-01": "TKCM tr.pdf 180–181 [in 160–161]",
    "L3D-TK-02": "KNCM tr.pdf 117–118 [in 89–90]",
    "L3D-DM-01": "TKCM tr.pdf 352 [in 332]",
    "L3D-NN-01": "TKCM tr.pdf 179 [in 159]",
    "L3D-VS-01": "TKCM tr.pdf 132–135 [in 112–115]",
    "L3D-VS-02": "TKCM tr.pdf 138–139 [in 118–119]",
    "L3D-VS-03": "KNCM tr.pdf 66–67 [in 38–39]",
    "L3D-VS-04": "TKCM tr.pdf 248–249 [in 228–229]",
    "L3D-VS-05": "TKCM tr.pdf 249 [in 229]",
    "L3D-TS-01": "TKCM tr.pdf 128 [in 108]",
    "L3D-TS-02": "KNCM tr.pdf 68–76 [in 40–48]",
    "L3D-TS-03": "KNCM tr.pdf 77 [in 49]",
    "L3D-MC-01": "TKCM tr.pdf 135 [in 115]",
    "L3D-MC-02": "TKCM tr.pdf 132–135 [in 112–115]",
    "L3D-KH-01": "TKCM tr.pdf 161 [in 141]",
    "L3D-KH-02": "TKCM tr.pdf 194 [in 174]",
    "L3D-KH-03": "KNCM tr.pdf 150 [in 122]",
    "L3D-NM-01": "TKCM tr.pdf 161 [in 141]",
    "L3D-NM-02": "TKCM tr.pdf 162 [in 142]",
    "L3D-NM-03": "TKCM tr.pdf 128 [in 108]",
    "L3D-NM-04": "TKCM tr.pdf 132–135 [in 112–115]",
    "L3D-NM-05": "KNCM tr.pdf 151 [in 123]",
    "L3D-NM-06": "KNCM tr.pdf 77–78 [in 49–50]",
    "L3D-NM-07": "TKCM tr.pdf 285 [in 265]",
    "L3D-TC-01": "TKCM tr.pdf 162 [in 142]",
    "L3D-TC-02": "TKCM tr.pdf 162 [in 142]",
    "L3D-PP-01": "TKCM tr.pdf 163 [in 143]",
    "L3D-PP-02": "TKCM tr.pdf 163–164 [in 143–144]",
}


@dataclass(frozen=True)
class TrangThaiDB:
    ten: str        # chữ của sách
    doi_tuong: str  # "cung", "ban", "sao:蓬", "mon:休", "can:戊" (thiên bàn), "dia_can:戊" (địa bàn), "than:符"
    quy_tac: str    # mã quy tắc L3D-…
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]

    @property
    def lop(self) -> str:
        return self.doi_tuong.split(":")[0]


@dataclass(frozen=True)
class TrangThaiBanDB:
    don: str
    gio: str
    ngay: str | None
    thang: str | None
    khong_gio: str              # hai chi tuần không theo trụ giờ (chính)
    khong_ngay: str | None      # theo trụ ngày
    ma_gio: str                 # chi Dịch Mã theo chi giờ
    phuc_ngam: frozenset        # phần phục ngâm cả bàn: "sao" (kèm can thiên bàn), "mon"
    phan_ngam: frozenset        # phần phản ngâm cả bàn
    toan_ban: tuple             # TrangThaiDB của cả bàn
    cung: dict                  # cung -> tuple[TrangThaiDB, ...]; Trung 5 luôn rỗng (mọi thứ ở 5 tính ở Khôn 2)

    def __getitem__(self, cung: int) -> tuple:
        return self.cung[cung]

    def co(self, cung: int, ten: str, doi_tuong: str | None = None) -> bool:
        return any(t.ten == ten and (doi_tuong is None or t.doi_tuong == doi_tuong) for t in self.cung[cung])

    def tat_ca(self):
        yield from self.toan_ban
        for ds in self.cung.values():
            yield from ds


def kiem_tham_so_l3(tham_so: ThamSo) -> None:
    """Giá trị biến thể có nguồn nhưng chưa lập trình ở L3 Dương Bàn → ChuaHoTro (không lặng lẽ dùng mặc định)."""
    for ten in CHI_MAC_DINH:
        v, b = getattr(tham_so, ten), BIEN_THE[ten]
        if v != b.mac_dinh:
            raise ChuaHoTro(f"{ten} ({v}) «{b.gia_tri[v].mo_ta}» chưa hỗ trợ ở L3 Dương Bàn: bản 1 chỉ lập trình giá trị "
                            f"mặc định ({b.mac_dinh}). Nguồn của ({v}): {b.gia_tri[v].nguon}")


def _noi(*phan: str) -> str:
    return "; ".join(x for x in phan if x)


def _can(o) -> list:
    """[(lớp, can, ghi chú)] của một cung: can thiên bàn (kể cả can đi cùng Thiên Cầm), can địa bàn (kể cả can Trung 5
    ghi ở Khôn 2 — mọi thứ ở Trung 5 tính ở Khôn 2, TKCM tr.pdf 446)."""
    ra = [("can", o.thien_can, "")]
    if o.thien_can_ky:
        ra.append(("can", o.thien_can_ky, "can Trung 5 đi cùng Thiên Cầm"))
    ra.append(("dia_can", o.dia_can, ""))
    if o.dia_can_ky:
        ra.append(("dia_can", o.dia_can_ky, "gốc Trung 5, gửi Khôn 2"))
    return ra


def _trang_thai_can(ban: BanChuyenBan, p: int, lop: str, can: str, gc: str, dia: list, chi_thang, ts: ThamSo) -> list:
    T, o, dt, ra = TrangThaiDB, ban[p], f"{lop}:{can}", []
    if chi_thang:
        ra.append(T(vuong_suy_thang(HANH_CAN[can], chi_thang), dt, "L3D-VS-01", _noi("theo tháng", gc)))
    ra.extend(T(t, dt, "L3D-TS-02", gc) for t in truong_sinh_cung(can, p))
    nhom, gc_nhom = nhom_dia_loi(can, p)
    ra.append(T(nhom, dt, "L3D-TS-03", _noi("địa lợi theo 12 trường sinh", gc_nhom, gc)))
    # nhập mộ / nhập khố
    if o_cung_mo(can, p, ts):
        ten = mo_hay_kho(can, chi_thang) if chi_thang else "入墓"
        xung = lop == "can" and any(frozenset((can, d)) in XUNG_NGHI for d in dia)
        ghi = _noi(f"tháng {chi_thang}: can {vuong_suy_thang(HANH_CAN[can], chi_thang)} (phân 墓 / 库 theo L3D-NM-06)" if chi_thang
                   else "không có trụ tháng nên không phân 墓 / 库",
                   f"V37 ({ts.V37})" if can in "乙丙丁" else "",
                   CO_XUNG if xung else "", gc)
        ra.append(T(ten, dt, "L3D-NM-01" if can in "乙丙丁" else "L3D-NM-03", ghi))
        if lop == "can" and can == can_tru(ban.cuc.gio, ts):
            # cờ 「冲则不为入墓」 đi theo cả trạng thái dẫn xuất (audit 13/11/2026, T3; ví dụ gốc TKCM-071)
            ra.append(T("时干" + ten, dt, "L3D-NM-05", _noi(
                f"V35 ({ts.V35}): theo cung, mọi giờ",
                CO_XUNG if xung else "")))
    # kích hình
    pham_vi = KICH_HINH_PHAM_VI[ts.V36]
    if kich_hinh(can, p):
        la_phu = can == ban.cuc.nghi
        if lop == "dia_can":
            if "dia" in pham_vi:
                ra.append(T("击刑", dt, "L3D-KH-02", _noi(TEN_HINH[can], "nghi địa bàn, cố định cả cục", gc)))
        elif "thien" in pham_vi or ("truc_phu" in pham_vi and la_phu):
            ra.append(T("击刑", dt, "L3D-KH-01", _noi(TEN_HINH[can], "nghi Trực Phù" if la_phu else "", gc)))
    if "cap" in pham_vi:  # cặp thiên trên địa: ghi cho cả can thiên bàn lẫn can địa bàn của cặp
        tren, duoi = ([can], dia) if lop == "can" else ([o.thien_can, o.thien_can_ky], [can])
        ra.extend(T("击刑", dt, "L3D-KH-03", f"{KICH_HINH_CAP[(t, d)]}: thiên {t} trên địa {d}")
                  for t in tren for d in duoi if (t, d) in KICH_HINH_CAP)
    if lop != "can":
        return ra
    # tam kỳ thụ chế
    if p in TAM_KY_THU_CHE_CUNG.get(can, ()):
        ra.append(T("受制", dt, "L3D-TC-01", "火入水乡" if can in "丙丁" else "木入金乡"))
    ra.extend(T("受刑", dt, "L3D-TC-02", f"gặp địa can {d}") for d in dia if d in TAM_KY_THU_CHE_CAN.get(can, ""))
    if can in dia and o.thien_sao == o.sao_goc:
        ra.append(T("伏吟", dt, "L3D-PP-01", "can thiên bàn trùng can địa bàn (sao phục ngâm)"))
    return ra


def _mot_cung(ban: BanChuyenBan, p: int, ngay, thang, ts: ThamSo) -> list:
    o, dx, gio, T = ban[p], doi_xung(p), ban.cuc.gio, TrangThaiDB
    chi_thang = thang[-1] if thang else None
    ra = [T(noi_ngoai(ban.cuc.don, p), "cung", "L3D-NN-01")]
    if p in cung_khong(gio):
        ra.append(T("空", "cung", "L3D-TK-02", "theo trụ giờ"))
    if ngay and p in cung_khong(ngay):
        ra.append(T("空", "cung", "L3D-TK-02", "theo trụ ngày"))
    if p == CHI_CUNG[dich_ma(gio[1])]:
        ra.append(T("马", "cung", "L3D-DM-01", "theo chi giờ"))
    if chi_thang:
        ra.append(T(vuong_suy_thang(HANH_CUNG[p], chi_thang), "cung", "L3D-VS-01", "theo tháng"))
        if chi_thang in CUNG_CHI[p]:
            ra.append(T("当令", "cung", "L3D-VS-05", f"cung có chi tháng {chi_thang} (临月建)"))
    # sao; Thiên Cầm đi cùng Thiên Nhuế nên phục / phản ngâm theo Thiên Nhuế
    for sao, ky in ((o.thien_sao, ""), (o.thien_sao_ky, "theo Thiên Nhuế")):
        if not sao:
            continue
        dt = f"sao:{sao}"
        if chi_thang:
            ra.append(T(vuong_suy_sao_thang(sao, chi_thang), dt, "L3D-VS-02", "theo tháng"))
        ra.append(T(vuong_suy_sao_cung(sao, p), dt, "L3D-VS-03", "theo cung"))
        if o.thien_sao == o.sao_goc:
            ra.append(T("伏吟", dt, "L3D-PP-01", ky or "kèm can thiên bàn"))
        if o.thien_sao == SAO[dx - 1]:
            ra.append(T("反吟", dt, "L3D-PP-02", ky))
        if MO_HANH[HANH_SAO[sao]] == p:
            ra.append(T("入墓", dt, "L3D-NM-07", f"sao hành {HANH_SAO[sao]}, mộ của hành ở cung {p}; lấy từ lời ví dụ của sách"))
    # môn
    mon, qh = f"mon:{o.mon}", mon_cung(o.mon, p)
    ra.append(T(qh, mon, "L3D-MC-01"))
    if qh in BUC_CHE_HOA_NGHIA:
        ra.append(T(BUC_CHE_HOA_NGHIA[qh], mon, "L3D-MC-01"))
    if p in MON_LAM_CUNG[o.mon]:
        ra.append(T(MON_LAM_CUNG[o.mon][p], mon, "L3D-MC-02", "nhãn của bảng môn lâm cung"))
    if MON_MO[o.mon] == p:  # môn 旺 hoặc 相 theo tháng ở cung mộ gọi 入库 như can (L3D-NM-06; anh Dũng duyệt 12/11/2026)
        bac = vuong_suy_thang(HANH_MON_8[o.mon], chi_thang) if chi_thang else ""
        ra.append(T("入库" if bac and bac in "旺相" else "入墓", mon, "L3D-NM-04",
                    f"tháng {chi_thang}: môn {bac} (phân 墓 / 库 theo L3D-NM-06)" if bac else "không có trụ tháng nên không phân 墓 / 库"))
    if o.mon == o.mon_goc:
        ra.append(T("伏吟", mon, "L3D-PP-01"))
    if o.mon == MON_GOC_8[dx]:
        ra.append(T("反吟", mon, "L3D-PP-02"))
    if chi_thang:
        ra.append(T(vuong_suy_thang(HANH_MON_8[o.mon], chi_thang), mon, "L3D-VS-01", "theo tháng"))
    # thần: vượng suy theo tháng (thần không so ngũ hành với cung, TKCM tr.pdf 179) và nhập mộ theo ngũ hành (L3D-NM-07)
    la_phu = o.thien_than == "符"
    h = HANH_TRUC_PHU[ts.V34] if la_phu else HANH_THAN_8[o.thien_than]
    gc_phu = f"值符 hành {h} theo V34 ({ts.V34})" if la_phu else ""
    if chi_thang:
        ra.append(T(vuong_suy_thang(h, chi_thang), f"than:{o.thien_than}", "L3D-VS-04", _noi("theo tháng", gc_phu)))
    if MO_HANH[h] == p:
        ra.append(T("入墓", f"than:{o.thien_than}", "L3D-NM-07",
                    _noi(f"thần hành {h}, mộ của hành ở cung {p}; lấy từ lời ví dụ của sách", gc_phu)))
    # can thiên bàn, can địa bàn
    cac_can = _can(o)
    dia = [c for lop, c, _ in cac_can if lop == "dia_can"]
    for lop, can, gc in cac_can:
        ra.extend(_trang_thai_can(ban, p, lop, can, gc, dia, chi_thang, ts))
    return ra


def trang_thai(ban: BanChuyenBan, ngay: str | None = None, thang: str | None = None,
               tham_so: ThamSo | None = None) -> TrangThaiBanDB:
    """Trạng thái L3 của bàn Chuyển Bàn. ngay, thang: can chi trụ ngày, trụ tháng (không có thì bỏ tuần không theo ngày,
    vượng suy theo tháng, và nhập mộ không phân 墓 / 库)."""
    if not isinstance(ban, BanChuyenBan):  # C6 (KHUNG mục 5): bộ trạng thái này của TKCM / KNCM, viết cho bàn Chuyển Bàn
        raise ToHopCam("C6", f"Bảng trạng thái L3 Dương Bàn (Thần Kỳ Chi Môn, Khai Ngộ Chi Môn) chỉ áp lên bàn Chuyển Bàn "
                             f"(BanChuyenBan), không áp lên {type(ban).__name__}")
    ts = tham_so or ban.tham_so
    kiem_tham_so_l3(ts)
    kiem_chua_noi(ts)  # V33 (b) chưa nối vào câu luận → ChuaHoTro cả khi gọi thẳng L3 (audit V13, rà soát 13/11/2026)
    gio = ban.cuc.gio
    cung = {p: tuple(_mot_cung(ban, p, ngay, thang, ts)) if p != 5 else () for p in range(1, 10)}
    phuc, phan = set(), set()
    for phan_tu in ("sao", "mon"):
        for ten, tap in (("伏吟", phuc), ("反吟", phan)):
            if all(any(t.ten == ten and t.lop == phan_tu for t in cung[p]) for p in VONG_8):
                tap.add(phan_tu)
    toan = [TrangThaiDB(ten, "ban", ma, "sao và môn đều " + cho)
            for ten, tap, ma, cho in (("伏吟", phuc, "L3D-PP-01", "ở cung gốc"), ("反吟", phan, "L3D-PP-02", "ở cung đối xung"))
            if tap == {"sao", "mon"}]
    return TrangThaiBanDB(ban.cuc.don, gio, ngay, thang, tuan_khong(gio), tuan_khong(ngay) if ngay else None,
                          dich_ma(gio[1]), frozenset(phuc), frozenset(phan), tuple(toan), cung)

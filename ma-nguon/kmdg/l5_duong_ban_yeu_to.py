# -*- coding: utf-8 -*-
"""L5 khung — yếu tố, dụng thần, quan hệ (横看 / 竖看), xa gần, cặp khắc ứng chính của bàn Chuyển Bàn (Dương Bàn)
theo Thần Kỳ Chi Môn (TKCM) và Khai Ngộ Chi Môn (KNCM).

Quy tắc: các dòng `L5D-QU-…`, `L5D-QH-…` của quy-tac/quy_tac_L5.csv; kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 3.
Chữ sách theo ảnh (bao-cao/luot-3-l5-duong-ban/soat-anh/, 12/11/2026). Anh Dũng duyệt 12/11/2026 sau khi đo
(bao-cao/luot-3-l5-duong-ban/do_l5.py):
- 天乙 = sao gốc địa bàn của cung Trực Phù bay đến (KNCM tr.pdf 403; TKCM tr.pdf 366), khớp 7 / 7 câu có cung (R16).
- 年命 kích hình xét theo can như mọi can (L3); khi có can chi năm sinh, hiện thêm dòng "theo chi năm sinh"
  (KNCM tr.pdf 404) và cung của chi năm sinh, không bỏ kích hình theo can (R14).
- Cặp khắc ứng chính ở cung có 天芮 + 天禽: Trực Phù trước (như L4), rồi dụng thần (KNCM tr.pdf 407–408).
Tôi tự chọn: yếu tố không nói lớp là thiên bàn (đã duyệt ở L3, R3; KNCM tr.pdf 116 「天盘上的年、月、日、时干」);
yếu tố ở Trung 5 tính ở Khôn 2 (R17).

L5 khung chỉ định vị yếu tố và nêu quan hệ kèm nguồn; không cộng cát hung, không kết luận thành bại (lượt mục việc).
Bộ này chỉ nhận bàn Chuyển Bàn: bàn Phi Bàn bị chặn C6 ở kiem_c6 (NguCanhDB, lối vào duong_ban). Chiều ngược lại (bàn
Chuyển Bàn vào bộ Kỳ Môn Chỉ Quy) chặn ở l4_cach_cuc.kiem_c6 (lối vào L4, L5 Phi Bàn) và ở l5_yeu_to.NguCanh.
"""
from dataclasses import dataclass, field
from datetime import datetime

from .bien_the import ThamSo, kiem_chua_noi
from .co_so import (CAN, CHI, CHI_CUNG, CHI_TUAN_THU, HAI_CHI, HANH_CAN, HANH_CHI, HANH_CUNG, HANH_SAO, HINH_CAP, HOP_CHI,
                    KHAC, SAO, SINH, TAM_HOP, VONG_8, XUNG_CHI)
from .l2_chuyen_ban import BanChuyenBan
from .l3_duong_ban import (CUNG_CHI, HANH_MON_8, HANH_THAN_8, HANH_TRUC_PHU, can_tru, mon_cung,
                           noi_ngoai)
from .l3_duong_ban import trang_thai as trang_thai_l3
from .l4_duong_ban import cach_cuc as cach_cuc_l4
from .l4_duong_ban import cap_cung
from .loi import ToHopCam

NGUON = {
    "L5D-QU-01": "TKCM tr.pdf 176 [in 156]",
    "L5D-QU-02": "TKCM tr.pdf 176 [in 156]",
    "L5D-QU-03": "TKCM tr.pdf 178 [in 158]",
    "L5D-QU-04": "TKCM tr.pdf 178 [in 158]",
    "L5D-QU-05": "KNCM tr.pdf 404 [in 376]",
    "L5D-QU-06": "KNCM tr.pdf 403 [in 375]",
    "L5D-QU-07": "KNCM tr.pdf 116 [in 88]",
    "L5D-QU-08": "TKCM tr.pdf 177 [in 157]",
    "L5D-QU-09": "TKCM tr.pdf 167 [in 147]",
    "L5D-QU-10": "KNCM tr.pdf 407–408 [in 379–380]",
    "L5D-QH-01": "TKCM tr.pdf 179 [in 159]",
    "L5D-QH-02": "TKCM tr.pdf 179 [in 159]",
    "L5D-QH-03": "TKCM tr.pdf 179 [in 159]",
    "L5D-QH-04": "KNCM tr.pdf 124 [in 96]",
    "L5D-QH-05": "TKCM tr.pdf 179–180 [in 159–160]",
}

# ---- Bảng (không cần bàn) ----
QUAI_CUNG = {"坎": 1, "艮": 8, "震": 3, "巽": 4, "离": 9, "坤": 2, "兑": 7, "乾": 6}   # L5D-QU-08
TEN_THAN_8 = {"值符": "符", "腾蛇": "蛇", "螣蛇": "蛇", "太阴": "阴", "六合": "合", "白虎": "白", "玄武": "玄", "九地": "地",
              "九天": "天"}
# L5D-QU-01: 64 dụng thần = 10 can + 8 môn + 9 sao + 8 thần + 9 cung + 8 quẻ + 12 chi (TKCM tr.pdf 176; KNCM tr.pdf 113)
DUNG_THAN_64 = (tuple(("can", c) for c in CAN) + tuple(("mon", m) for m in "休生伤杜景死惊开")
                + tuple(("sao", s) for s in SAO) + tuple(("than", t) for t in "符蛇阴合白玄地天")
                + tuple(("cung", str(p)) for p in range(1, 10)) + tuple(("quai", q) for q in QUAI_CUNG)
                + tuple(("chi", z) for z in CHI))
# L5D-QU-02: vai tứ trụ (TKCM tr.pdf 176; 时干 còn là việc hỏi, tr.pdf 177–178)
VAI_TRU = {"年干": ("nam", "以年干为父母、为最高领导"), "月干": ("thang", "以月干为兄弟姐妹、为中层领导或同事"),
           "日干": ("ngay", "以日干为求测者本人"), "时干": ("gio", "以时干为子女、为下级或基层群众；时干代表所测的事")}
# L5D-QU-03: cương lĩnh
CUONG_LINH = {"天时": ("sao", "测天时，以九星为主"), "人事": ("mon", "测人事，以八门为主"),
              "地理、方位": ("cung", "测地理、方位，以九宫为主"), "六亲": ("tru", "测六亲，以年、月、日、时为主")}
DUNG_THAN_MAC_DINH = ("日干", "时干")   # 「日干和时干一般是其主要纲领」 (TKCM tr.pdf 178; KNCM tr.pdf 116)
# Chi: xung, lục hợp, hình, hại (TKCM tr.pdf 179–180: 「子午相冲，子与丑合」, 「戌刑未」, 「寅刑巳」, 「子刑卯」)
# Bảng ở co_so; tên cũ giữ để các tệp Dương Bàn khác dùng tiếp. TAM_HOP, HANH_CHI: co_so.
XUNG = XUNG_CHI
HOP6 = HOP_CHI
HINH = HINH_CAP   # 子卯, 寅巳, 巳申, 寅申, 丑戌, 戌未, 丑未 và tự hình 辰 午 酉 亥
HAI = HAI_CHI
CHI_TUAN = CHI_TUAN_THU   # nghi → chi tuần thủ (戊 → 子 …)


def hinh(a: str, b: str) -> bool:
    return frozenset((a, b)) in HINH


def quan_he_hanh(a: str, b: str) -> str:
    """Quan hệ ngũ hành của a với b: 比和, 生 (a sinh b), 被生, 克 (a khắc b), 被克."""
    if a == b:
        return "比和"
    if SINH[a] == b:
        return "生"
    if SINH[b] == a:
        return "被生"
    return "克" if KHAC[a] == b else "被克"


def quan_he_chi(a: str, b: str) -> tuple:
    """Các quan hệ của chi a với chi b: 冲, 刑, 害, 合 (lục hợp), 克 / 被克 / 生 / 被生 / 比和 theo hành chi."""
    ra = []
    if XUNG[a] == b:
        ra.append("冲")
    if hinh(a, b):
        ra.append("刑")
    if frozenset((a, b)) in HAI:
        ra.append("害")
    if HOP6[a] == b:
        ra.append("合")
    qh = quan_he_hanh(HANH_CHI[a], HANH_CHI[b])
    if qh in ("克", "被克"):
        ra.append(qh)
    return tuple(ra)


def sao_duong(sao: str) -> bool:
    """Sao dương / âm theo độn (KNCM tr.pdf 62–64): sao gốc cung 1, 8, 3, 4 và 天禽 dương; 9, 2, 7, 6 âm.
    KNCM còn nêu cách theo quái (天辅 âm, 天心 dương); tôi tự chọn theo độn vì khớp 7 sao còn lại sách ghi một nghĩa."""
    return sao in "蓬任冲辅禽"


# ---- Ngữ cảnh ----
@dataclass(frozen=True)
class ViTriDB:
    cung: int
    lop: str          # "thiên", "địa" (can); "thiên bàn" (sao, thần); "môn"; "cung"
    doi_tuong: str    # kiểu L3: "can:庚", "dia_can:庚", "sao:芮", "mon:开", "than:符", "cung:2"
    yeu_to: str       # chuỗi yếu tố đã hỏi
    quy_tac: str = "L5D-QU-07"
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]

    @property
    def can(self) -> str | None:
        loai, x = self.doi_tuong.split(":")
        return x if loai in ("can", "dia_can") else None

    def hanh(self, tham_so: ThamSo = ThamSo()) -> str:
        """Hành của chính yếu tố (can, sao, môn, thần; cung: hành cung). Thần 值符 theo V34. Sao, môn gốc địa bàn
        (地盘sao:X, 地盘mon:X, TKCM tr.pdf 213) mang hành của chính sao, môn đó (audit 13/11/2026, NGOAI-1); tiền tố 天盘
        (天盘sao:X, 天盘mon:X: chính sao, môn thiên bàn) cũng bỏ (rà soát Đợt 2: trước đó vỡ như NGOAI-1)."""
        loai, x = self.doi_tuong.split(":")
        loai = loai.removeprefix("地盘").removeprefix("天盘")
        if loai in ("can", "dia_can"):
            return HANH_CAN[x]
        if loai == "sao":
            return HANH_SAO[x]
        if loai == "mon":
            return HANH_MON_8[x]
        if loai == "than":
            return HANH_TRUC_PHU[tham_so.V34] if x == "符" else HANH_THAN_8[x]
        return HANH_CUNG[int(x)]


@dataclass
class NguCanhDB:
    """Những gì L5 Dương Bàn cần: bàn, trụ năm / tháng / ngày, năm mệnh (can chi năm sinh, tùy chọn), tham số, thời điểm
    lập bàn (tùy chọn, để đổi mốc ứng kỳ tầng ngày sang dương lịch, KNCM tr.pdf 132), L3, L4.
    thoi_diem phải là giờ lập bàn ĐÃ QUA V6, không múi giờ (TuTru.gio_lap_ban, như duong_ban.ngu_canh truyền) và tham_so
    phải là bộ đã dùng lập tứ trụ: ngày dương lịch tính bằng l0_lich.ngay_cua_tru(thoi_diem, tham_so) (audit C1). Máy chưa
    tự đối chiếu thoi_diem với trụ ngày (vấn đề mở 13/11/2026)."""
    ban: BanChuyenBan
    nam: str | None = None
    thang: str | None = None
    ngay: str | None = None
    nam_menh: str | None = None
    tham_so: ThamSo | None = None
    thoi_diem: datetime | None = None
    l3: object = None
    l4: object = None
    canh_bao: list = field(default_factory=list)
    # Bước 4 (3a), 16/12/2026: can chi năm sinh bên nam / bên nữ (tùy chọn; chỉ mục hôn nhân DB-HN dùng — TKCM tr.pdf 198
    # 「分别看男、女双方的年命落宫情况」). Đặt cuối để không đổi thứ tự tham số vị trí cũ.
    nam_sinh_nam: str | None = None
    nam_sinh_nu: str | None = None
    # 17/12/2026 (anh Dũng chốt E-e câu 4 A): điều người dùng cho biết về loại việc (vd mục công việc DB-GZ: tai_chuc = đang giữ
    # chức, hỏi thăng chức / điều chuyển); danh mục theo mục ở l5_duong_ban_dung_than.SU_VIEC_DB
    su_viec: frozenset = frozenset()

    def __post_init__(self):
        kiem_c6(self.ban)
        nm = self.nam_menh
        if nm is not None and not ((len(nm) == 1 and nm in CAN) or (len(nm) == 2 and nm[0] in CAN and nm[1] in CHI
                                                                    and CAN.index(nm[0]) % 2 == CHI.index(nm[1]) % 2)):
            raise ValueError(f"năm mệnh (年命) phải là can chi năm sinh (vd 甲辰) hoặc một can; nhận {nm!r}")
        for ten, x in (("nam_sinh_nam", self.nam_sinh_nam), ("nam_sinh_nu", self.nam_sinh_nu)):
            kiem_nam_sinh(ten, x)
        self.tham_so = self.tham_so or self.ban.tham_so
        kiem_chua_noi(self.tham_so)  # V33 (b) chưa nối vào câu luận: báo ChuaHoTro (audit 13/11/2026, V13)
        self._cache = {}

    @property
    def gio(self) -> str:
        return self.ban.cuc.gio

    @property
    def trang_thai(self):
        if self.l3 is None:
            self.l3 = trang_thai_l3(self.ban, self.ngay, self.thang, self.tham_so)
        return self.l3

    @property
    def cach_cuc(self):
        if self.l4 is None:
            self.l4 = cach_cuc_l4(self.ban, self.trang_thai, self.nam, self.thang, self.ngay, self.tham_so)
        return self.l4

    def tru(self, k: str) -> str | None:
        return {"nam": self.nam, "thang": self.thang, "ngay": self.ngay, "gio": self.gio}[k]

    def bao(self, s: str):
        if s not in self.canh_bao:
            self.canh_bao.append(s)

    def vi_tri(self, yeu_to: str) -> tuple:
        if yeu_to not in self._cache:
            self._cache[yeu_to] = vi_tri(self, yeu_to)
        return self._cache[yeu_to]


def kiem_nam_sinh(ten: str, x) -> None:
    """Năm sinh bên nam / bên nữ: None hoặc đúng can chi (vd 庚戌); sai → ValueError (bước 4 (3a))."""
    if x is not None and not (isinstance(x, str) and len(x) == 2 and x[0] in CAN and x[1] in CHI
                              and CAN.index(x[0]) % 2 == CHI.index(x[1]) % 2):
        raise ValueError(f"{ten} phải là can chi năm sinh (vd 庚戌); nhận {x!r}")


# Năm sinh theo vai: yếu tố → (thuộc tính của NguCanhDB, lời) — 年命 của người hỏi và năm sinh hai bên hôn nhân (bước 4 (3a))
NAM_SINH = {"年命": ("nam_menh", "năm sinh"), "男命": ("nam_sinh_nam", "năm sinh bên nam"),
            "女命": ("nam_sinh_nu", "năm sinh bên nữ")}


def kiem_c6(ban) -> None:
    """C6 (KHUNG mục 5): bộ luận đoán L5 Dương Bàn viết cho bàn Chuyển Bàn."""
    if not isinstance(ban, BanChuyenBan):
        raise ToHopCam("C6", f"Bộ luận đoán L5 Dương Bàn (Thần Kỳ Chi Môn, Khai Ngộ Chi Môn) chỉ áp lên bàn Chuyển Bàn "
                             f"(BanChuyenBan), không áp lên {type(ban).__name__}")


# ---- Định vị yếu tố ----
def _cung_can(ban, can: str, dia: bool) -> list:
    ra = []
    for p in VONG_8:
        o = ban[p]
        if dia:
            if o.dia_can == can:
                ra.append((p, ""))
            if o.dia_can_ky == can:
                ra.append((p, "địa can Trung 5 gửi Khôn 2"))
        else:
            if o.thien_can == can:
                ra.append((p, ""))
            if o.thien_can_ky == can and o.thien_can != can:
                ra.append((p, "can Trung 5 đi cùng Thiên Cầm"))
    return ra


def _cung_sao(ban, sao: str) -> int:
    return next(p for p in VONG_8 if sao in (ban[p].thien_sao, ban[p].thien_sao_ky))


def vi_tri_can(nc: NguCanhDB, can: str, yeu_to: str, dia: bool = False, ma: str = "L5D-QU-07", gc: str = "") -> tuple:
    lop, dt = ("địa", "dia_can") if dia else ("thiên", "can")
    return tuple(ViTriDB(p, lop, f"{dt}:{can}", yeu_to, ma, "; ".join(x for x in (gc, g) if x))
                 for p, g in _cung_can(nc.ban, can, dia))


def thien_at(ban: BanChuyenBan) -> str:
    """天乙 = sao gốc địa bàn của cung Trực Phù đến (L5D-QU-06). Trực Phù ở Khôn 2 → 天芮 (không lấy 天禽 gửi:
    「天乙只取一个」)."""
    return ban[ban.cung_truc_phu].sao_goc


def vi_tri(nc: NguCanhDB, yeu_to: str) -> tuple:
    """Vị trí của một yếu tố. Dạng yếu tố:
    - vai: 年干, 月干, 日干, 时干 (thêm tiền tố 地盘 / 天盘 để chọn lớp; mặc định thiên bàn), 年命 (cần nam_menh);
    - 值符 (cung thần 符 = cung sao Trực Phù), 地盘值符 (cung nghi tuần thủ trên địa bàn), 值使, 天乙;
    - ký hiệu: can:X (thiên), dia_can:X (địa), sao:X, mon:X, than:X, cung:N, quai:乾, chi:子; 地盘sao:X, 地盘mon:X là sao,
      môn gốc của cung (「地盘天芮星为孕妇」, TKCM tr.pdf 213)."""
    ban, ts = nc.ban, nc.tham_so
    dia = yeu_to.startswith("地盘")
    ten = yeu_to[2:] if yeu_to[:2] in ("地盘", "天盘") else yeu_to
    if ten in VAI_TRU:
        tru = nc.tru(VAI_TRU[ten][0])
        if not tru:
            nc.bao(f"không có trụ {ten[0]}: bỏ yếu tố {yeu_to}")
            return ()
        can = can_tru(tru, ts)
        gc = f"{ten} {tru}" + (f" → nghi tuần {can} (V13)" if tru[0] == "甲" else "")
        return vi_tri_can(nc, can, yeu_to, dia, "L5D-QU-02", gc)
    if ten in NAM_SINH:   # 年命 (người hỏi); 男命 / 女命 (năm sinh bên nam / bên nữ, bước 4 (3a))
        thuoc, loi = NAM_SINH[ten]
        nm = getattr(nc, thuoc)
        if not nm:
            if ten == "年命":
                nc.bao("không có năm sinh (年命): bỏ yếu tố 年命")
            return ()
        can = can_tru(nm, ts) if len(nm) == 2 else nm
        gc = f"{loi} {nm}" + (f" → nghi tuần {can} (V13)" if nm[0] == "甲" and len(nm) == 2 else "")
        return vi_tri_can(nc, can, yeu_to, dia, "L5D-QU-04", gc)
    if yeu_to == "值符":
        p = ban.cung_truc_phu
        return (ViTriDB(p, "thiên bàn", "than:符", yeu_to, "L5D-QU-09", f"thần 值符 và sao Trực Phù 天{ban.cuc.truc_phu}"),)
    if yeu_to == "地盘值符":
        return vi_tri_can(nc, ban.cuc.nghi, yeu_to, True, "L5D-QU-09", f"nghi tuần thủ {ban.cuc.nghi} trên địa bàn")
    if yeu_to == "值使":
        p = ban.cung_truc_su
        return (ViTriDB(p, "môn", f"mon:{ban[p].mon}", yeu_to, "L5D-QU-09", "môn Trực Sử"),)
    if yeu_to == "天乙":
        s = thien_at(ban)
        return (ViTriDB(_cung_sao(ban, s), "thiên bàn", f"sao:{s}", yeu_to, "L5D-QU-06",
                        f"sao gốc của cung Trực Phù {ban.cung_truc_phu} là 天{s}"),)
    loai, _, x = ten.partition(":")
    if loai in ("can", "dia_can", "sao", "chi") and len(x) != 1:
        # CAN, SAO, CHI là chuỗi: "x in SAO" nhận cả chuỗi con ("", "蓬芮") → KeyError / StopIteration lọt ra web thành 500
        # (phản biện ghép web 07/12/2026)
        raise ValueError(f"yếu tố không đọc được: {yeu_to!r} — sau {loai}: phải đúng một chữ (vd {loai}:{ {'sao': '蓬', 'chi': '子'}.get(loai, '戊')})")
    if dia and loai == "sao" and x in SAO:   # 地盘天芮星: sao gốc của cung (cung địa bàn của sao)
        p = 2 if x == "禽" else SAO.index(x) + 1
        return (ViTriDB(p, "địa bàn", yeu_to, yeu_to, "L5D-QU-07", "sao gốc địa bàn" + ("; 天禽 gốc Trung 5 gửi Khôn 2" if x == "禽" else "")),)
    if dia and loai == "mon" and x in HANH_MON_8:   # 地盘景门: môn gốc của cung
        return tuple(ViTriDB(p, "địa bàn", yeu_to, yeu_to, "L5D-QU-07", "môn gốc địa bàn") for p in VONG_8 if ban[p].mon_goc == x)
    if loai in ("can", "dia_can") and x in CAN:
        return vi_tri_can(nc, x, yeu_to, loai == "dia_can" or dia, "L5D-QU-01")
    # doi_tuong = `ten` (bỏ tiền tố 天盘): 天盘sao:X là chính sao:X, phải khớp đối tượng L3 "sao:X" để cao_thap, ứng kỳ
    # UK-09 đọc được trạng thái (rà soát Đợt 2: trước đó doi_tuong giữ "天盘sao:X" nên hai phần đó rỗng mà không báo).
    if loai == "sao" and x in SAO:
        return (ViTriDB(_cung_sao(ban, x), "thiên bàn", ten, yeu_to, "L5D-QU-01",
                        "Thiên Cầm đi cùng Thiên Nhuế" if x == "禽" else ""),)
    if loai == "mon" and x in HANH_MON_8:
        return tuple(ViTriDB(p, "môn", ten, yeu_to, "L5D-QU-01") for p in VONG_8 if ban[p].mon == x)
    if loai == "than" and dia:
        # DB-CT-c (15/11/2026): trước đó 地盘than:X được nhận lặng lẽ và trả thần thiên bàn (8.640 / 8.640 lượt)
        raise ValueError(f"yếu tố không đọc được: {yeu_to!r} — bàn Chuyển Bàn không có thần (八神) trên địa bàn; dùng than:{x} "
                         "(thần thiên bàn). Nghi tuần thủ trên địa bàn thì dùng 地盘值符")
    if loai == "than":
        x = TEN_THAN_8.get(x, x)
        return tuple(ViTriDB(p, "thiên bàn", f"than:{x}", yeu_to, "L5D-QU-01") for p in VONG_8 if ban[p].thien_than == x)
    if loai == "cung" and x.isdigit() and 1 <= int(x) <= 9:
        p = int(x)
        return (ViTriDB(2 if p == 5 else p, "cung", f"cung:{2 if p == 5 else p}", yeu_to, "L5D-QU-01",
                        "Trung 5 tính ở Khôn 2" if p == 5 else ""),)
    if loai == "quai" and x in QUAI_CUNG:
        p = QUAI_CUNG[x]
        return (ViTriDB(p, "cung", f"cung:{p}", yeu_to, "L5D-QU-08", f"quẻ {x} ở cung {p}"),)
    if loai == "chi" and x in CHI:
        p = CHI_CUNG[x]
        return (ViTriDB(p, "cung", f"cung:{p}", yeu_to, "L5D-QU-08", f"chi {x} ở cung {p}"),)
    raise ValueError(f"yếu tố không đọc được: {yeu_to!r} (xem vi_tri.__doc__)")


def can_dung_than(nc: NguCanhDB, dung_than) -> set:
    """Các can thiên bàn mà dụng thần (dạng can) mang."""
    return {v.can for yt in dung_than for v in nc.vi_tri(yt) if v.can and v.lop == "thiên"}


# ---- Quan hệ ----
@dataclass(frozen=True)
class QuanHeDB:
    ten: str            # chữ sách hoặc tên quan hệ (星生宫, 门克宫, 天生地, 冲, 刑…)
    a: str              # bên thứ nhất (đối tượng kiểu L3 hoặc yếu tố)
    b: str
    cung: tuple         # (cung a, cung b) với 横看; (cung,) với 竖看
    quy_tac: str
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]


def hoanh_xem(nc: NguCanhDB, a: str, b: str) -> list:
    """横看 (L5D-QH-01): so ngũ hành CUNG mà hai yếu tố rơi vào (TKCM tr.pdf 179 「日干克时干，指的是日干落宫克时干落宫」;
    KNCM tr.pdf 122 「均以其落宫地盘的五行属性来比较其生克关系」). Mọi cặp vị trí."""
    ra = []
    for va in nc.vi_tri(a):
        for vb in nc.vi_tri(b):
            ha, hb = HANH_CUNG[va.cung], HANH_CUNG[vb.cung]
            qh = quan_he_hanh(ha, hb)
            ten = "同宫" if va.cung == vb.cung else f"{a}{CHU_HOANH[qh]}{b}"
            ra.append(QuanHeDB(ten, a, b, (va.cung, vb.cung), "L5D-QH-01",
                               f"cung {va.cung} ({ha}) với cung {vb.cung} ({hb}): {qh}"))
    return ra


CHU_HOANH = {"比和": "比和", "生": "生", "被生": "受生于", "克": "克", "被克": "受克于"}
TEN_SAO_CUNG = {"比和": "星宫比和", "生": "星生宫", "被生": "宫生星", "克": "星克宫", "被克": "宫克星"}
TEN_THIEN_DIA = {"比和": "比和", "生": "天生地", "被生": "地生天", "克": "天克地", "被克": "地克天"}
TEN_SAO_MON = {"比和": "星门比和", "生": "星生门", "被生": "门生星", "克": "星克门", "被克": "门克星"}


def doc_xem(nc: NguCanhDB, p: int) -> list:
    """竖看 một cung (L5D-QH-02, TKCM tr.pdf 179): sao với cung; môn với cung; can thiên với can địa; chi tuần của
    nghi với chi cung (刑冲克害); sao với môn. Thần không so ngũ hành với cung (「八神，一般不以其五行属性与地盘宫比较」).
    Trạng thái trường sinh của can và 十干克应 nằm ở L3, L4."""
    ban, ra = nc.ban, []
    if p == 5:
        return ra
    o, hc = ban[p], HANH_CUNG[p]
    for s in (o.thien_sao, o.thien_sao_ky):
        if s:
            ra.append(QuanHeDB(TEN_SAO_CUNG[quan_he_hanh(HANH_SAO[s], hc)], f"sao:{s}", f"cung:{p}", (p,), "L5D-QH-02"))
            ra.append(QuanHeDB(TEN_SAO_MON[quan_he_hanh(HANH_SAO[s], HANH_MON_8[o.mon])], f"sao:{s}", f"mon:{o.mon}", (p,),
                               "L5D-QH-02"))
    ra.append(QuanHeDB(mon_cung(o.mon, p), f"mon:{o.mon}", f"cung:{p}", (p,), "L5D-QH-02", "như L3D-MC-01"))
    tren = [c for c in (o.thien_can, o.thien_can_ky) if c]
    duoi = [c for c in (o.dia_can, o.dia_can_ky) if c]
    for t in dict.fromkeys(tren):
        for d in dict.fromkeys(duoi):
            ra.append(QuanHeDB(TEN_THIEN_DIA[quan_he_hanh(HANH_CAN[t], HANH_CAN[d])], f"can:{t}", f"dia_can:{d}", (p,),
                               "L5D-QH-02"))
    for lop, ds in (("can", tren), ("dia_can", duoi)):
        for c in dict.fromkeys(ds):
            if c not in CHI_TUAN:
                continue
            z = CHI_TUAN[c]
            for zc in CUNG_CHI[p]:
                for q in quan_he_chi(z, zc):
                    ra.append(QuanHeDB(f"{z}{zc}{q}", f"{lop}:{c}", f"cung:{p}", (p,), "L5D-QH-02",
                                       f"chi tuần 甲{z}{c} với chi {zc} của cung"))
    return ra


@dataclass(frozen=True)
class TinHieuDB:
    ten: str          # chữ sách: 内盘 / 外盘 / 主近主快 / 伏吟主迟 …
    doi_tuong: str
    quy_tac: str
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]


def xa_gan(nc: NguCanhDB, dung_than=DUNG_THAN_MAC_DINH) -> list:
    """Tín hiệu xa gần, nhanh chậm (L5D-QH-03, 04). Chỉ hiện tín hiệu; không kết luận khi các tín hiệu trái nhau
    (KNCM tr.pdf 124 「这一点，又与内外盘不完全一样」)."""
    ban, ra, don = nc.ban, [], nc.ban.cuc.don
    for yt in dung_than:
        for v in nc.vi_tri(yt):
            nn = noi_ngoai(don, v.cung)
            ra.append(TinHieuDB(nn, f"{yt}@{v.cung}", "L5D-QH-03",
                                "内、近、快" if nn == "内盘" else "外、远、慢"))
    nd = [noi_ngoai(don, v.cung) for v in nc.vi_tri("日干")] if nc.ngay else []
    ng = [noi_ngoai(don, v.cung) for v in nc.vi_tri("时干")]
    if nd and ng:
        if set(nd) == set(ng) == {"内盘"}:
            ten = "主近、主快"
        elif set(nd) == set(ng) == {"外盘"}:
            ten = "主远，主慢"
        else:
            ten = "一内一外：远、慢"
        ra.append(TinHieuDB(ten, "日干 + 时干", "L5D-QH-04", f"日干 {'/'.join(nd)}, 时干 {'/'.join(ng)}"))
    tt = nc.trang_thai
    if tt.phuc_ngam:
        ra.append(TinHieuDB("伏吟主迟", "bàn", "L5D-QH-03", f"phục ngâm: {', '.join(sorted(tt.phuc_ngam))}"))
        if tt.phuc_ngam == frozenset({"sao", "mon"}):
            ra.append(TinHieuDB("星门伏吟：空间主近，时间主慢", "bàn", "L5D-QH-04"))
    if tt.phan_ngam:
        ra.append(TinHieuDB("反吟主速", "bàn", "L5D-QH-03", f"phản ngâm: {', '.join(sorted(tt.phan_ngam))}"))
        if tt.phan_ngam == frozenset({"sao", "mon"}):
            ra.append(TinHieuDB("反吟：空间主远，时间主快", "bàn", "L5D-QH-04"))
    return ra


def cao_thap(nc: NguCanhDB, dung_than=DUNG_THAN_MAC_DINH) -> dict:
    """高低旺衰 của dụng thần (L5D-QH-05): trạng thái L3 của chính đối tượng ở cung nó đứng (can: 12 trường sinh kiêm
    tháng; môn, sao: tháng kiêm cung — L3 hiện cả hai, V33 chọn bậc cho câu luận)."""
    tt, ra = nc.trang_thai, {}
    for yt in dung_than:
        for v in nc.vi_tri(yt):
            # vị trí dạng cung (cung:N, quai:X, chi:X) ghi "cung:N", L3 ghi trạng thái của cung dưới tên "cung" (DB-CT-b,
            # 15/11/2026: trước đó so tên khít nên 31.320 / 31.320 lượt rỗng lặng lẽ)
            dt = "cung" if v.lop == "cung" else v.doi_tuong
            ra[f"{yt}@{v.cung}"] = tuple(t for t in tt[v.cung] if t.doi_tuong == dt)
    return ra


def canh_bao_cao_thap(nc: NguCanhDB, dung_than=DUNG_THAN_MAC_DINH) -> list:
    """Lời cảnh báo cho dụng thần là sao gốc / môn gốc địa bàn (地盘sao:X, 地盘mon:X): cao_thap của nó để rỗng CÓ CHỦ Ý
    (DB-CT-a, anh Dũng chốt 15/11/2026). Sách không dùng bảng vượng suy riêng của sao, môn cho sao gốc, môn gốc (0 / 18
    dòng đáp án ở 8 ví dụ); sách xét nó qua sinh khắc với sao / môn thiên bàn cùng cung — 「地盘天芮星为孕妇，以天盘星为胎儿，
    今天芮星生天心星」 (TKCM tr.pdf 213), 「天盘星克地盘天芮者，为子克母」 (TKCM tr.pdf 210) — và qua trạng thái của cung. Lời
    chứa đúng khóa 「yếu tố@cung」 của cao_thap để giao diện gắn được với ô rỗng. Trả danh sách, KHÔNG ghi vào nc.canh_bao
    (ngữ cảnh dùng lại cho lượt sau thì không dính lời cũ)."""
    ra = []
    for yt in dung_than:
        for v in nc.vi_tri(yt):
            if v.lop != "địa bàn":
                continue
            la_sao = v.doi_tuong.startswith("地盘sao:")
            cho = (f"quan hệ sao thiên bàn với cung ở phần xem dọc (doc_xem) cung {v.cung}: 宫生星 / 宫克星 / 星生宫 / 星克宫 "
                   "(sao gốc cùng hành với cung gốc)" if la_sao else
                   f"quan hệ môn với cung ở phần xem dọc (doc_xem) cung {v.cung} và lời 八门克应 «môn trên môn gốc» ở cách cục "
                   f"L4 của cung {v.cung}")
            ra.append(f"{yt}@{v.cung}: máy không tính vượng suy riêng cho {'sao' if la_sao else 'môn'} gốc địa bàn (cao_thap để "
                      f"rỗng, không phải «không có trạng thái»). Sách xét nó qua {cho}, và qua trạng thái của cung (thêm dụng "
                      f"thần cung:{v.cung}). Nguồn: TKCM tr.pdf 210, 213.")
    return ra


# ---- Cặp khắc ứng chính theo dụng thần (L5D-QU-10) ----
@dataclass(frozen=True)
class CapDB:
    cung: int
    tren: str
    duoi: str
    vai: str          # "chính", "tham khảo", "chưa phân", "ngang nhau", "" (cung một cặp)
    quy_tac: str
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        from .l4_duong_ban import NGUON as NGUON_L4
        return NGUON[self.quy_tac] if self.quy_tac in NGUON else NGUON_L4[self.quy_tac]


def cap_khac_ung(nc: NguCanhDB, dung_than=DUNG_THAN_MAC_DINH) -> dict:
    """Mọi cặp 「X加Y」 ở mọi cung, nhãn chính / tham khảo bổ sung theo dụng thần (anh Dũng duyệt 12/11/2026):
    Trực Phù là 天芮 / 天禽 → giữ như L4 (Trực Phù trước), dụng thần ở cặp kia thì ghi chú; Trực Phù là sao khác → cặp có
    can trên là dụng thần là chính, cặp kia tham khảo; cả hai hoặc không cặp nào mang dụng thần → "chưa phân"."""
    ban = nc.ban
    dt = can_dung_than(nc, dung_than)
    phu = ban.cuc.truc_phu
    ra = {}
    for p in VONG_8:
        ds, o = [], ban[p]
        hai_tren = bool(o.thien_can_ky)
        mang = {c for c in (o.thien_can, o.thien_can_ky) if c and c in dt}
        for t, d, vai, gc in cap_cung(ban, p):
            ma = "L5D-QU-10" if hai_tren else ("L4D-QU-02" if o.dia_can_ky else "L4D-QU-01")
            if hai_tren and phu not in "芮禽":
                if len(mang) == 1:
                    vai = "chính" if t in mang else "tham khảo"
                    gc = f"can trên {next(iter(mang))} là dụng thần ({', '.join(dung_than)})" + ("" if t in mang else ": cặp kia chính")
                else:
                    gc = (gc + "; " if gc else "") + ("cả hai can trên đều là dụng thần" if mang else "không can trên nào là dụng thần")
            elif hai_tren and t in mang and vai == "tham khảo":
                gc = gc + f"; can {t} là dụng thần nhưng Trực Phù là sao kia: giữ Trực Phù trước"
            ds.append(CapDB(p, t, d, vai, ma, gc))
        ra[p] = tuple(ds)
    return ra


# ---- 年命 theo chi năm sinh (L5D-QU-05) ----
def nam_menh_chi(nc: NguCanhDB) -> list:
    """Khi có can chi năm sinh: cung của chi năm sinh (L5D-QU-08) và quan hệ hình của chi năm sinh với chi cung mà can
    năm mệnh rơi vào (KNCM tr.pdf 404 「壬子年生人，则壬只是入辰墓，而甲辰年生人…辰辰自刑为六仪击刑」). Chỉ hiện thêm;
    kích hình theo can ở L3 giữ nguyên (anh Dũng duyệt 12/11/2026)."""
    nm = nc.nam_menh
    if not nm or len(nm) != 2:
        return []
    z = nm[1]
    ra = [TinHieuDB(f"年支{z}在{CHI_CUNG[z]}宫", f"chi:{z}", "L5D-QU-08", "cung của chi năm sinh")]
    for v in nc.vi_tri("年命"):
        for zc in CUNG_CHI.get(v.cung, ""):
            if hinh(z, zc):
                ra.append(TinHieuDB(f"{z}{zc}{'自刑' if z == zc else '刑'}", f"年命@{v.cung}", "L5D-QU-05",
                                    f"chi năm sinh {z} với chi {zc} của cung {v.cung}"))
    return ra

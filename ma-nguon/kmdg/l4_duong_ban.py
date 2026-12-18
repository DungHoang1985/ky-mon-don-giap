# -*- coding: utf-8 -*-
"""L4 — cách cục của bàn Chuyển Bàn (Dương Bàn) theo Thần Kỳ Chi Môn (TKCM) và Khai Ngộ Chi Môn (KNCM).

Quy tắc: các dòng `L4D-…` của quy-tac/quy_tac_L4.csv; kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 2. Tám chỗ đọc anh Dũng duyệt
12/11/2026 sau khi đo trên lời tác giả hai sách và 1.080 bàn (bao-cao/luot-2-l4-duong-ban/do_l4.py; BAN_GIAO phiên 12/11/2026 (2)):
- 「门加干」 hiện cả hai lớp: môn với can thiên bàn và môn với can địa bàn, ghi rõ lớp (L4D-QU-04).
- 伏宫格 / 飞宫格 đúng chữ 庚加戊 / 戊加庚, không theo nghi tuần thủ (L4D-HC-11, 12).
- Cung có nhiều cặp 「X加Y」 hiện mọi cặp; chỉ gắn "chính" / "tham khảo" khi Thiên Nhuế hoặc Thiên Cầm là Trực Phù, còn lại "chưa phân"
  (phần "sao mang dụng thần" để L5); hai địa can ở Khôn 2 ngang nhau (L4D-QU-02, 03).
- 天网四张 ở mọi ô 癸加癸; lưới cao / thấp theo V41.
- 悖格: 丙 trên nghi tuần thủ địa bàn; nghi tuần thủ thiên bàn (cung Trực Phù) trên 丙; 丙 trên địa can của trụ.
  欢怡: tam kỳ thiên bàn ở cung có nghi tuần thủ trên địa bàn. 奇仪相合: một chiều như TKCM tr.pdf 170.
- 三奇得使 theo V38 (mặc định KNCM); 地假 theo V39 (mặc định TKCM); 神假 theo V40 (mặc định KNCM).
V42 (tên ô khắc ứng) và V43 (人遁) mặc định TKCM: anh Dũng duyệt 12/11/2026. Tôi tự chọn: cách không nói lớp can (升殿, 禄位,
三诈, 五假, 三奇之灵, 风遁…) chỉ xét can thiên bàn (L4D-QU-05); 天遁 / 地遁 nhận thêm môn nêu ở ô khắc ứng 丙加丁 / 乙加己,
có ghi chú.

L4 chỉ gọi tên cách và chép lời nguyên văn của sách, kèm mã quy tắc, nguồn, lớp, điều kiện hiệu lực; không cộng cát hung
(KNCM tr.pdf 133: cát hung là tương đối, phải theo dụng thần — L5). Trạng thái lấy từ kmdg.l3_duong_ban, không tính lại.
Bộ này chỉ nhận bàn Chuyển Bàn: bàn Phi Bàn bị chặn C6 (bộ của Kỳ Môn Chỉ Quy ở l4_cach_cuc.py chặn chiều ngược lại).
"""
from dataclasses import dataclass

from .bien_the import ThamSo, kiem_chua_noi
from .co_so import CAN, CAT_MON, HANH_CAN, KHAC, TAM_KY, VONG_8
from .l2_chuyen_ban import BanChuyenBan
from .l3_duong_ban import TrangThaiBanDB, can_tru, co_xung
from .l3_duong_ban import trang_thai as trang_thai_l3
from .l4_duong_ban_bang import BAT_MON_TKCM, THAP_CAN_KNCM, THAP_CAN_TKCM
from .loi import ToHopCam

C9 = "戊乙丙丁己庚辛壬癸"       # thứ tự can của bảng 十干克应 (TKCM tr.pdf 142)
MON_THU_TU = "开休生伤杜景死惊"  # thứ tự môn của bảng 八门克应 (TKCM tr.pdf 149–154)
# TAM_KY, CAT_MON (三吉门): co_so
CAT_THAN_4 = "阴合地天"          # 四吉神 của 三奇之灵 (TKCM tr.pdf 158)
TEN_THAN = {"符": "值符", "蛇": "腾蛇", "阴": "太阴", "合": "六合", "白": "白虎", "玄": "玄武", "地": "九地", "天": "九天"}
DAC_SU_TKCM = {"乙": "己辛", "丙": "戊庚", "丁": "壬癸"}   # V38 (b), TKCM tr.pdf 156
HOP_1_CHIEU = {"乙": "庚", "丙": "辛", "丁": "壬", "戊": "癸"}  # 奇仪相合, TKCM tr.pdf 170: kỳ / nghi thiên bàn trên can hợp ở địa bàn
THAN_DIA_GIA = {"a": "地阴合", "b": "地"}   # V39
THAN_THAN_GIA = {"a": "合", "b": "地"}      # V40
LUOI = {"a": {True: "网低: cung 1–4, bị khốn nặng hơn", False: "网高: cung 6–9, bò ra được"},
        "b": {True: "网低: cung 1–4, bò ra được", False: "网高: cung 6–9, không dùng được"}}  # V41
TEN_TRU = {"nam": "年", "thang": "月", "ngay": "日", "gio": "时"}


def _tr(sach: str, a: int, b: int | None = None) -> str:
    lech = 20 if sach == "TKCM" else 28
    return f"{sach} tr.pdf {a} [in {a - lech}]" if b in (None, a) else f"{sach} tr.pdf {a}–{b} [in {a - lech}–{b - lech}]"


def _trang_nhom(bang: dict, chon, cot: int) -> tuple:
    tr = [v[cot] for k, v in bang.items() if chon(k, v)]
    return min(tr), max(tr)


# ---- Nguồn của từng quy tắc = cột sach, vi_tri, trang_in của quy-tac/quy_tac_L4.csv (test_l4_duong_ban.py kiểm) ----
NGUON = {
    "L4D-QU-01": _tr("TKCM", 142), "L4D-QU-02": _tr("TKCM", 168), "L4D-QU-04": _tr("TKCM", 149),
    "L4D-QU-03": _tr("KNCM", 407, 408), "L4D-QU-05": _tr("KNCM", 133),
    **{f"L4D-KU-0{i}": _tr("TKCM", *_trang_nhom(THAP_CAN_TKCM, lambda k, v, c=c: k[0] == c, 3)) for i, c in enumerate(C9, 1)},
    **{f"L4D-KK-0{i}": _tr("KNCM", *_trang_nhom(THAP_CAN_KNCM, lambda k, v, i=i: v[7] == i, 6)) for i in range(1, 10)},
    **{f"L4D-MU-0{i}": _tr("TKCM", *_trang_nhom(BAT_MON_TKCM, lambda k, v, m=m: k[0] == m, 1)) for i, m in enumerate(MON_THU_TU, 1)},
    "L4D-CC-01": _tr("TKCM", 154, 155), "L4D-CC-02": _tr("TKCM", 155),
    **{f"L4D-CC-03{x}": _tr("TKCM", 155) for x in "ABCDEFG"}, "L4D-CC-03H": _tr("TKCM", 156), "L4D-CC-03I": _tr("TKCM", 156),
    "L4D-CC-04": _tr("TKCM", 156), "L4D-CC-05": _tr("TKCM", 156, 157), "L4D-CC-06": _tr("TKCM", 157), "L4D-CC-07": _tr("TKCM", 157),
    **{f"L4D-CC-08{x}": _tr("TKCM", 157) for x in "ABC"}, **{f"L4D-CC-09{x}": _tr("TKCM", 158) for x in "ABCDE"},
    **{f"L4D-CC-{i}": _tr("TKCM", 158) for i in (10, 11, 12, 13, 14)},
    "L4D-CC-04K": _tr("KNCM", 148), "L4D-CC-09BK": _tr("KNCM", 149), "L4D-CC-09DK": _tr("KNCM", 149, 150),
    "L4D-HC-01": _tr("TKCM", 158, 159), **{f"L4D-HC-0{i}": _tr("TKCM", 159) for i in range(2, 7)},
    "L4D-HC-07": _tr("TKCM", 159, 160), **{f"L4D-HC-{i:02d}": _tr("TKCM", 160) for i in range(8, 14)},
    "L4D-HC-14": _tr("TKCM", 160, 161), **{f"L4D-HC-{i}": _tr("TKCM", 161) for i in (15, 16, 17, 18)},
    "L4D-HC-19": _tr("TKCM", 161, 162), "L4D-HC-20": _tr("TKCM", 162), "L4D-HC-21": _tr("TKCM", 162),
    "L4D-HC-22": _tr("TKCM", 162, 163), "L4D-HC-23": _tr("TKCM", 163), "L4D-HC-24": _tr("TKCM", 163, 164),
    "L4D-HC-25": _tr("TKCM", 164), "L4D-HC-26": _tr("TKCM", 164, 165), "L4D-HC-27": _tr("TKCM", 165),
    "L4D-HC-16K": _tr("KNCM", 150),
}
MA_KU = {c: f"L4D-KU-0{i}" for i, c in enumerate(C9, 1)}
MA_MU = {m: f"L4D-MU-0{i}" for i, m in enumerate(MON_THU_TU, 1)}

# Cách xét theo cặp thiên trên địa: (mã, tên, tên khác, loại, {(trên, dưới)}) — TKCM tr.pdf 154–160
CACH_CAP = [
    ("L4D-CC-01", "青龙返首", ("龙回首",), "cat", {("戊", "丙")}),
    ("L4D-CC-02", "飞鸟跌穴", ("鸟跌穴",), "cat", {("丙", "戊")}),
    ("L4D-HC-01", "青龙逃走", ("龙逃走",), "hung", {("乙", "辛")}),
    ("L4D-HC-02", "白虎猖狂", ("虎猖狂",), "hung", {("辛", "乙")}),
    ("L4D-HC-03", "朱雀投江", ("雀投江",), "hung", {("丁", "癸")}),
    ("L4D-HC-04", "腾蛇夭矫", ("蛇夭矫",), "hung", {("癸", "丁")}),
    ("L4D-HC-05", "荧入太白", ("荧入白", "火入金乡"), "hung", {("丙", "庚")}),
    ("L4D-HC-06", "太白入荧", ("白入荧",), "hung", {("庚", "丙")}),
    ("L4D-HC-07", "大格", (), "hung", {("庚", "癸")}),
    ("L4D-HC-08", "上格", ("小格", "移荡格"), "hung", {("庚", "壬")}),
    ("L4D-HC-09", "刑格", (), "hung", {("庚", "己")}),
    ("L4D-HC-11", "伏宫格", (), "hung", {("庚", "戊")}),
    ("L4D-HC-12", "飞宫格", (), "hung", {("戊", "庚")}),
]
KY_CACH = {"乙": "合格", "丙": "贼格", "丁": "破格"}          # L4D-HC-10 奇格: 庚 trên tam kỳ (TKCM tr.pdf 160)
THANG_DIEN = {"乙": (3, "日出扶桑"), "丙": (9, "月照端门"), "丁": (7, "星见西方")}  # L4D-CC-06
LOC_VI = {"乙": 3, "丙": 4, "丁": 9}                           # L4D-CC-11
TRA = {"阴": ("L4D-CC-08A", "真诈"), "合": ("L4D-CC-08B", "休诈"), "地": ("L4D-CC-08C", "重诈")}
NGAM_DOAN = {"sao": "星", "mon": "门"}


@dataclass(frozen=True)
class CachDB:
    ten: str            # chữ của sách; ô khắc ứng sách không đặt tên thì rỗng; ô bát môn ghi dạng 「开加休」
    loai: str           # "cat", "hung", "khac_ung" (十干克应), "mon_ung" (八门克应)
    quy_tac: str        # mã L4D-…
    cung: int | None    # None = cả bàn
    lop: str            # "thiên/địa", "thiên", "địa", "môn/môn gốc", "môn/thiên", "môn/địa", "môn/cung", "sao", "bàn"
    doi_tuong: str = ""
    ten_khac: tuple = ()
    loi: tuple = ()     # ((sách, lời nguyên văn của ô), …)
    vai: str = ""       # cung nhiều cặp: "chính", "tham khảo", "chưa phân", "ngang nhau"; cung một cặp: rỗng
    hieu_luc: tuple = ()  # ((điều kiện theo chữ sách, True = đủ / False = thiếu), …)
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.quy_tac]

    @property
    def du_hieu_luc(self) -> bool:
        return all(ok for _, ok in self.hieu_luc)

    @property
    def cac_ten(self) -> tuple:
        return tuple(t for t in (self.ten,) + self.ten_khac if t)


@dataclass(frozen=True)
class CachCucBanDB:
    gio: str
    toan_ban: tuple   # CachDB của cả bàn
    cung: dict        # cung -> tuple[CachDB, ...]; Trung 5 luôn rỗng (mọi thứ ở 5 tính ở Khôn 2)
    chua_xet: tuple   # ((mã quy tắc, lý do), …): cách cần trụ năm / tháng / ngày mà không có trụ

    def __getitem__(self, cung: int) -> tuple:
        return self.cung[cung]

    def co(self, cung: int | None, ten: str, loai: str | None = None) -> bool:
        ds = self.toan_ban if cung is None else self.cung[cung]
        return any(ten in c.cac_ten and (loai is None or c.loai == loai) for c in ds)

    def tim(self, ten: str) -> list:
        return [c for c in self.tat_ca() if ten in c.cac_ten]

    def tat_ca(self):
        yield from self.toan_ban
        for ds in self.cung.values():
            yield from ds


# ---- Tra bảng (không cần bàn) ----
def khac_ung(tren: str, duoi: str, tham_so: ThamSo = ThamSo()) -> tuple:
    """(tên, tên khác, mã quy tắc, lời) của ô 十干克应 'tren加duoi'. Tên theo V42: (a) TKCM, (b) KNCM (kể cả tên đề nghị đổi);
    tên của sách kia nằm ở tên khác. Lời: ((sách, nguyên văn), …) của cả hai sách."""
    tk, kn = THAP_CAN_TKCM[(tren, duoi)], THAP_CAN_KNCM[(tren, duoi)]
    ten_tk = [tk[0], *tk[1]]
    ten_kn = [kn[2], kn[0], *kn[1]] if kn[2] else [kn[0], *kn[1]]   # tên đề nghị đổi đứng đầu khi theo KNCM
    ds = ten_tk + ten_kn if tham_so.V42 == "a" else ten_kn + ten_tk
    ds = list(dict.fromkeys(t for t in ds if t))
    ma = MA_KU[tren] if tham_so.V42 == "a" else f"L4D-KK-0{kn[7]}"
    if tham_so.V42 == "a" and not tk[0]:   # ô TKCM không đặt tên: tên rỗng, tên KNCM chỉ là tên khác
        return "", tuple(ds), ma, (("TKCM", tk[2]), ("KNCM", kn[5]))
    return (ds[0] if ds else ""), tuple(ds[1:]), ma, (("TKCM", tk[2]), ("KNCM", kn[5]))


def mon_ung(mon: str, voi: str) -> tuple:
    """(lời, mã quy tắc) của ô 八门克应 'mon加voi' (voi: môn hoặc can)."""
    return BAT_MON_TKCM[(mon, voi)][0], MA_MU[mon]


def kiem_c6(ban) -> None:
    """C6 (KHUNG mục 5): bộ cách cục TKCM / KNCM viết cho bàn Chuyển Bàn."""
    if not isinstance(ban, BanChuyenBan):
        raise ToHopCam("C6", f"Bộ cách cục L4 Dương Bàn (Thần Kỳ Chi Môn, Khai Ngộ Chi Môn) chỉ áp lên bàn Chuyển Bàn "
                             f"(BanChuyenBan), không áp lên {type(ban).__name__}")


def cap_cung(ban: BanChuyenBan, p: int) -> list:
    """[(can trên, can dưới, vai, ghi chú)] ở cung p — mọi cặp thiên trên địa (L4D-QU-01…03).
    Cung có Thiên Nhuế + Thiên Cầm có 2 can trên; Khôn 2 có 2 can dưới (can gốc và can Trung 5 gửi)."""
    o = ban[p]
    tren = [(o.thien_can, o.thien_sao)] + ([(o.thien_can_ky, "禽")] if o.thien_can_ky else [])
    duoi = [(o.dia_can, "")] + ([(o.dia_can_ky, "địa can Trung 5 gửi Khôn 2")] if o.dia_can_ky else [])
    phu = ban.cuc.truc_phu
    ra = []
    for t, sao in tren:
        for d, gc_d in duoi:
            if len(tren) == 2:
                vai = ("chính" if sao == phu else "tham khảo") if phu in "芮禽" else "chưa phân"
                gc = f"can của 天{sao}" + (f"; Trực Phù là 天{phu}" if phu in "芮禽" else "; Trực Phù là sao khác: cặp chính theo dụng thần (L5)")
            else:
                vai, gc = ("ngang nhau" if len(duoi) == 2 else ""), ""
            if len(duoi) == 2:
                gc = "; ".join(x for x in (gc, gc_d or "địa can gốc Khôn 2", "hai địa can ngang nhau") if x)
            ra.append((t, d, vai, gc))
    return ra


def cach_cuc(ban: BanChuyenBan, trang_thai: TrangThaiBanDB | None = None, nam: str | None = None, thang: str | None = None,
             ngay: str | None = None, tham_so: ThamSo | None = None) -> CachCucBanDB:
    """Cách cục L4 của bàn Chuyển Bàn. nam, thang, ngay: can chi các trụ (không có thì bỏ cách cần trụ đó, ghi ở chua_xet)."""
    kiem_c6(ban)
    ts = tham_so or ban.tham_so
    kiem_chua_noi(ts)  # V33 (b) → ChuaHoTro cả khi gọi thẳng L4 (audit V13, rà soát 13/11/2026)
    tt = trang_thai or trang_thai_l3(ban, ngay, thang, ts)
    gio, nghi = ban.cuc.gio, ban.cuc.nghi
    if tt.gio != gio:
        raise ValueError(f"trạng thái L3 của giờ {tt.gio}, bàn của giờ {gio}")
    cung = {p: [] for p in range(1, 10)}
    toan, chua = [], []

    def them(p, ma, ten, loai, lop, dt="", hl=(), gc="", ten_khac=(), loi=(), vai=""):
        (toan if p is None else cung[p]).append(CachDB(ten, loai, ma, p, lop, dt, tuple(ten_khac), tuple(loi), vai, tuple(hl), gc))

    def thien(p):
        return [c for c in (ban[p].thien_can, ban[p].thien_can_ky) if c]

    def dia(p):
        return [c for c in (ban[p].dia_can, ban[p].dia_can_ky) if c]

    def co_tt(p, ten, lop=None, x=None, ma=None):
        return [t for t in tt[p] if t.ten in ten and (lop is None or t.lop == lop) and (x is None or t.doi_tuong.endswith(":" + x))
                and (ma is None or t.quy_tac.startswith(ma))]

    def buc(p):
        return bool(co_tt(p, ("迫",), "mon"))

    def ky_mo(p, can):   # can thiên bàn nhập mộ / nhập khố (L3D-NM-01, 03)
        return bool(co_tt(p, ("入墓", "入库"), "can", can, "L3D-NM-0"))

    def hl_cat_mon(ten):
        return lambda p, can: ((ten, ban[p].mon in CAT_MON),)

    def hl_don(p, can):      # KNCM tr.pdf 148: 三奇入墓、吉门被迫 thì khó như ý
        return (("不遇三奇入墓、吉门被迫", not (buc(p) or (can in TAM_KY and ky_mo(p, can)))),)

    def hl_gia(p, can):      # TKCM tr.pdf 157: 五假忌迫墓
        return (("忌迫墓", not (buc(p) or ky_mo(p, can) or bool(co_tt(p, ("入墓", "入库"), "mon")))),)

    def gc_gia(p, can, gc=""):   # T3-a (15/11/2026): can của 五假 nhập mộ / khố mang cờ xung → chép lời cờ vào ghi chú cách
        co = next((co_xung(t.ghi_chu) for t in co_tt(p, ("入墓", "入库"), "can", can, "L3D-NM-0") if co_xung(t.ghi_chu)), "")
        return "; ".join(x for x in (gc, f"{can}: {co}" if co else "") if x)

    cap = {p: cap_cung(ban, p) for p in VONG_8}

    # ---- 十干克应 (L4D-KU, L4D-KK) và các cách theo cặp ----
    for p in VONG_8:
        o = ban[p]
        for t, d, vai, gc in cap[p]:
            ten, khac, ma, loi = khac_ung(t, d, ts)
            tk, kn = THAP_CAN_TKCM[(t, d)], THAP_CAN_KNCM[(t, d)]
            them(p, ma, ten, "khac_ung", "thiên/địa", f"{t}加{d}", gc="; ".join(x for x in (
                f"TKCM tr.pdf {tk[3]}, KNCM tr.pdf {kn[6]}", f"tên theo V42 ({ts.V42})",
                "" if tk[0] else "TKCM không đặt tên ô này", f"KNCM xếp: {kn[3]}" if kn[3] else "", gc) if x),
                 ten_khac=khac, loi=loi, vai=vai)
            for ma, ten, khac, loai, tap in CACH_CAP:
                if (t, d) in tap:
                    hl = ()
                    if ma == "L4D-CC-01":   # TKCM tr.pdf 155: gặp môn khắc cung hoặc địa bàn là Chấn 3 thì cát thành hung
                        hl = (("不遇门克宫", not buc(p)), ("地盘不为震三宫", p != 3))
                    them(p, ma, ten, loai, "thiên/địa", f"{t}加{d}", hl, gc, khac, vai=vai)
            if t == "庚" and d in KY_CACH:
                them(p, "L4D-HC-10", KY_CACH[d], "hung", "thiên/địa", f"庚加{d}", gc=gc, ten_khac=("奇格",), vai=vai)
            if t == d == "癸":
                them(p, "L4D-HC-26", "天网四张", "hung", "thiên/địa", "癸加癸", vai=vai,
                     gc="; ".join(x for x in (LUOI[ts.V41][p <= 4] + f" (V41 {ts.V41})", gc) if x))
            if HOP_1_CHIEU.get(t) == d:
                them(p, "L4D-CC-13", "奇仪相合", "cat", "thiên/địa", f"{t}加{d}", hl_cat_mon("得吉门")(p, t),
                     "; ".join(x for x in (f"{t}{d}合", gc) if x), vai=vai)
            # 九遁 theo cặp
            if (t, d) == ("丙", "丁") and o.mon in CAT_MON:
                them(p, "L4D-CC-03A", "天遁", "cat", "thiên/địa/môn", f"丙加丁, {o.mon}门", hl_don(p, t), vai=vai,
                     gc="" if o.mon == "生" else "môn theo ô 丙加丁 (TKCM tr.pdf 144 「得三吉门为天遁」); định nghĩa tr.pdf 155 chỉ nêu 生门")
            if (t, d) == ("乙", "己") and o.mon in "开生":
                them(p, "L4D-CC-03B", "地遁", "cat", "thiên/địa/môn", f"乙加己, {o.mon}门", hl_don(p, t), vai=vai,
                     gc="" if o.mon == "开" else "môn theo ô 乙加己 (TKCM tr.pdf 143 「得生、开二吉门为地遁」); định nghĩa tr.pdf 155 chỉ nêu 开门")
            if (t, d) == ("乙", "辛") and o.mon in CAT_MON:
                them(p, "L4D-CC-03E", "云遁", "cat", "thiên/địa/môn", f"乙加辛, {o.mon}门", hl_don(p, t), vai=vai)
            if (t, d) == ("乙", "辛") and o.mon in "休生" and p == 8:
                them(p, "L4D-CC-03G", "虎遁", "cat", "thiên/địa/môn/cung", f"乙加辛, {o.mon}门, 艮8", hl_don(p, t), vai=vai)
            if ts.V38 == "b" and d in DAC_SU_TKCM.get(t, ""):
                them(p, "L4D-CC-04", "三奇得使", "cat", "thiên/địa", f"{t}加{d}", vai=vai, gc="; ".join(x for x in (
                    "V38 (b)", "môn Trực Sử cùng cung (ý riêng tác giả: có thế mới dùng được)" if p == ban.cung_truc_su
                    else "môn Trực Sử không cùng cung", gc) if x))

    # ---- Cách theo can thiên bàn, môn, thần, cung (L4D-QU-05: câu không nói lớp thì xét can thiên bàn) ----
    for p in VONG_8:
        o = ban[p]
        for t in thien(p):
            if t == "丁" and o.mon == "休" and o.thien_than == "阴" and (ts.V43 == "a" or "乙" in dia(p)):
                them(p, "L4D-CC-03C", "人遁", "cat", "thiên/môn/thần", "丁, 休门, 太阴", hl_don(p, t), f"V43 ({ts.V43})")
            if t == "乙" and o.mon in CAT_MON and p == 4:
                them(p, "L4D-CC-03D", "风遁", "cat", "thiên/môn/cung", f"乙, {o.mon}门, 巽4", hl_don(p, t))
            if t == "乙" and o.mon in CAT_MON and (p == 1 or "癸" in dia(p)):
                them(p, "L4D-CC-03F", "龙遁", "cat", "thiên/môn/cung", f"乙, {o.mon}门, " + ("坎1" if p == 1 else "地盘癸"), hl_don(p, t))
            if t == "庚" and o.mon == "开" and p == 7:
                them(p, "L4D-CC-03G", "虎遁", "cat", "thiên/môn/cung", "庚, 开门, 兑7", hl_don(p, t))
            if t == "丙" and o.mon == "生" and o.thien_than == "天":
                them(p, "L4D-CC-03H", "神遁", "cat", "thiên/môn/thần", "丙, 生门, 九天", hl_don(p, t))
            if t == "丁" and o.mon in "杜开" and o.thien_than == "地":
                them(p, "L4D-CC-03I", "鬼遁", "cat", "thiên/môn/thần", f"丁, {o.mon}门, 九地", hl_don(p, t))
            if ts.V38 == "a" and t in TAM_KY and p == ban.cung_truc_su:
                them(p, "L4D-CC-04K", "三奇得使", "cat", "thiên/môn", f"{t}, 值使{o.mon}门", gc="V38 (a)")
            if t in TAM_KY:
                if THANG_DIEN[t][0] == p:
                    them(p, "L4D-CC-06", "三奇贵人升殿", "cat", "thiên/cung", t, ten_khac=("三奇升殿", THANG_DIEN[t][1]))
                if LOC_VI[t] == p:
                    them(p, "L4D-CC-11", "奇游禄位", "cat", "thiên/cung", t, hl_cat_mon("合三吉门")(p, t))
                if o.mon in CAT_MON and o.thien_than in TRA:
                    ma, ten = TRA[o.thien_than]
                    them(p, ma, ten, "cat", "thiên/môn/thần", f"{t}, {o.mon}门, {TEN_THAN[o.thien_than]}", ten_khac=("三诈",))
                if o.mon in CAT_MON and o.thien_than in CAT_THAN_4:
                    them(p, "L4D-CC-10", "三奇之灵", "cat", "thiên/môn/thần", f"{t}, {o.mon}门, {TEN_THAN[o.thien_than]}")
                if o.mon == "景" and o.thien_than == "天":
                    them(p, "L4D-CC-09A", "天假", "cat", "thiên/môn/thần", f"{t}, 景门, 九天", hl_gia(p, t), gc_gia(p, t))
                if nghi in dia(p):
                    them(p, "L4D-CC-12", "欢怡", "cat", "thiên/địa", f"{t}加{nghi}", gc=f"cung có nghi tuần thủ {nghi} trên địa bàn")
            if t in "丁己癸":
                if o.mon == "杜" and o.thien_than in THAN_DIA_GIA[ts.V39]:
                    them(p, "L4D-CC-09B" if ts.V39 == "a" else "L4D-CC-09BK", "地假", "cat", "thiên/môn/thần",
                         f"{t}, 杜门, {TEN_THAN[o.thien_than]}", hl_gia(p, t), gc_gia(p, t, f"V39 ({ts.V39})"))
                if o.mon == "伤" and o.thien_than == THAN_THAN_GIA[ts.V40]:
                    them(p, "L4D-CC-09DK" if ts.V40 == "a" else "L4D-CC-09D", "神假", "cat", "thiên/môn/thần",
                         f"{t}, 伤门, {TEN_THAN[o.thien_than]}", hl_gia(p, t), gc_gia(p, t, f"V40 ({ts.V40})"), ten_khac=("物假",))
                if o.mon == "死" and o.thien_than == "地":
                    them(p, "L4D-CC-09E", "鬼假", "cat", "thiên/môn/thần", f"{t}, 死门, 九地", hl_gia(p, t), gc_gia(p, t))
            if t == "壬" and o.mon == "惊" and o.thien_than == "天":
                them(p, "L4D-CC-09C", "人假", "cat", "thiên/môn/thần", "壬, 惊门, 九天", hl_gia(p, t), gc_gia(p, t))

    # ---- Cách theo Trực Sử, Trực Phù ----
    ps, pf = ban.cung_truc_su, ban.cung_truc_phu
    if "丁" in dia(ps):
        them(ps, "L4D-CC-05", "玉女守门", "cat", "môn/địa", f"值使{ban[ps].mon}门, 地盘丁")
    if nghi in thien(pf):   # 天盘值符: nghi tuần thủ thiên bàn ở cung Trực Phù
        for d in dia(pf):
            if d == "己" and nghi != "己":
                them(pf, "L4D-CC-13", "奇仪相合", "cat", "thiên/địa", f"值符{nghi}加己", hl_cat_mon("得吉门")(pf, nghi),
                     "甲己合: nghi tuần thủ thiên bàn trên 己 (TKCM tr.pdf 170)")
            if d == "丙":
                them(pf, "L4D-HC-25", "悖格", "hung", "thiên/địa", f"值符{nghi}加丙", hl_cat_mon("得三吉门")(pf, nghi),
                     "天盘值符加地盘丙奇")

    # ---- Cách theo can các trụ (trụ Giáp lấy nghi tuần thủ của chính trụ đó, V13) ----
    tru = {k: can_tru(v, ts) for k, v in (("nam", nam), ("thang", thang), ("ngay", ngay), ("gio", gio)) if v}
    for k, ten_k in TEN_TRU.items():
        if k not in tru:
            chua.append(("L4D-HC-25" if k == "gio" else {"nam": "L4D-HC-13", "thang": "L4D-HC-14", "ngay": "L4D-HC-15"}[k],
                         f"không có trụ {ten_k}: bỏ {ten_k}格, {ten_k}干加庚 và vế 丙加{ten_k}干 của 悖格"))
    MA_CACH_TRU = {"nam": ("L4D-HC-13", "岁格", ("年格",)), "thang": ("L4D-HC-14", "月格", ()),
                   "ngay": ("L4D-HC-15", "日格", ("伏干格",)), "gio": ("L4D-HC-17", "时格", ())}
    for p in VONG_8:
        for t, d, vai, gc in cap[p]:
            ten_tru = [TEN_TRU[k] for k, c in tru.items() if c == d]
            if t == "庚":
                for k, c in tru.items():
                    if c == d:
                        ma, ten, khac = MA_CACH_TRU[k]
                        them(p, ma, ten, "hung", "thiên/địa", f"庚加{d}", gc="; ".join(x for x in (f"can trụ {TEN_TRU[k]} là {d}", gc) if x),
                             ten_khac=khac, vai=vai)
            if d == "庚":
                for k, c in tru.items():
                    if c == t:
                        if k == "ngay":
                            them(p, "L4D-HC-16", "飞干格", "hung", "thiên/địa", f"{t}加庚", gc="; ".join(x for x in (f"can trụ 日 là {t}", gc) if x),
                                 ten_khac=("日干加庚",), vai=vai)
                        else:
                            them(p, "L4D-HC-16K", f"{TEN_TRU[k]}干加庚", "hung", "thiên/địa", f"{t}加庚", vai=vai,
                                 gc="; ".join(x for x in (f"can trụ {TEN_TRU[k]} là {t}", gc) if x))
            if t == "丙":
                if d == nghi:
                    them(p, "L4D-HC-25", "悖格", "hung", "thiên/địa", f"丙加值符{nghi}", hl_cat_mon("得三吉门")(p, t),
                         "; ".join(x for x in ("天盘丙奇加地盘值符", gc) if x), vai=vai)
                if ten_tru:
                    them(p, "L4D-HC-25", "悖格", "hung", "thiên/địa", f"丙加{d}", hl_cat_mon("得三吉门")(p, t),
                         "; ".join(x for x in ("丙加" + "、".join(ten_tru) + "干", gc) if x), vai=vai)
    if gio[0] == "甲":
        them(None, "L4D-CC-07", "天显时格", "cat", "bàn", f"giờ {gio}", ten_khac=("天辅大吉时",),
             gc="mọi giờ Giáp (KNCM tr.pdf 149 「实际上就是六甲之时」); phục ngâm mà không hung")
    if ngay:
        g, n = gio[0], ngay[0]
        if KHAC[HANH_CAN[g]] == HANH_CAN[n] and CAN.index(g) % 2 == CAN.index(n) % 2:
            them(None, "L4D-HC-27", "五不遇时", "hung", "bàn", f"{g}克{n}", gc="can giờ khắc can ngày, cùng âm dương")
    else:
        chua.append(("L4D-HC-27", "không có trụ 日: bỏ 五不遇时, 飞干格"))

    # ---- Cách lấy thẳng từ trạng thái L3 ----
    LOP_L3 = {"can": "thiên", "dia_can": "địa", "mon": "môn", "sao": "sao", "than": "thần"}
    for p in VONG_8:
        for t in tt[p]:
            dt, gc = t.doi_tuong.split(":")[-1], f"từ {t.quy_tac}" + (f": {t.ghi_chu}" if t.ghi_chu else "")
            if t.quy_tac in ("L3D-KH-01", "L3D-KH-02", "L3D-KH-03"):
                them(p, "L4D-HC-18", "六仪击刑", "hung", LOP_L3[t.lop], dt, gc=gc)
            elif t.quy_tac == "L3D-NM-01" and t.lop == "can":
                them(p, "L4D-HC-19", "三奇入墓", "hung", "thiên", dt, gc=f"{t.ten}; " + gc)
            elif t.quy_tac in ("L3D-TC-01", "L3D-TC-02"):
                them(p, "L4D-HC-20", "三奇受刑", "hung", "thiên", dt, gc=gc, ten_khac=("三奇受制",))
            elif t.quy_tac == "L3D-NM-05":
                them(p, "L4D-HC-21", "时干入墓", "hung", "thiên", dt, gc=f"{t.ten}; " + gc)
            elif t.quy_tac == "L3D-MC-01" and t.ten == "迫":
                them(p, "L4D-HC-22", "门迫", "hung", "môn/cung", dt, gc=("吉门被迫" if dt in CAT_MON else "凶门被迫") + "; " + gc)
            elif t.quy_tac == "L3D-MC-01" and t.ten in ("和", "义"):
                them(p, "L4D-CC-14", "门宫和义", "cat", "môn/cung", f"{dt}门{t.ten}", hl_cat_mon("遇吉门")(p, ""), gc)
    for ten, tap, ma in (("伏吟", tt.phuc_ngam, "L4D-HC-23"), ("反吟", tt.phan_ngam, "L4D-HC-24")):
        for phan in sorted(tap, reverse=True):   # sao trước, môn sau
            them(None, ma, ten, "hung", "bàn", NGAM_DOAN[phan] + ten,
                 gc="天显时: phục ngâm không hung (TKCM tr.pdf 163)" if ten == "伏吟" and gio[0] == "甲" else "")

    # ---- 八门克应 (L4D-MU): môn trên môn gốc của cung; môn với can thiên bàn và can địa bàn (L4D-QU-04) ----
    for p in VONG_8:
        o = ban[p]
        ds = [("môn/môn gốc", o.mon_goc, "")]
        ds += [("môn/thiên", c, "can đi cùng Thiên Cầm" if c == o.thien_can_ky and c != o.thien_can else "") for c in dict.fromkeys(thien(p))]
        ds += [("môn/địa", c, "địa can Trung 5 gửi Khôn 2" if c == o.dia_can_ky and c != o.dia_can else "") for c in dict.fromkeys(dia(p))]
        for lop, x, gc in ds:
            loi, ma = mon_ung(o.mon, x)
            them(p, ma, f"{o.mon}加{x}", "mon_ung", lop, f"{o.mon}加{x}", loi=(("TKCM", loi),),
                 gc="; ".join(y for y in (f"TKCM tr.pdf {BAT_MON_TKCM[(o.mon, x)][1]}", gc) if y))
    return CachCucBanDB(gio, tuple(toan), {p: tuple(v) for p, v in cung.items()}, tuple(chua))


def xet_cach(ma: str, ban: BanChuyenBan, **kw) -> list:
    """Các cách của một mã quy tắc trên bàn."""
    if ma not in NGUON:
        raise KeyError(ma)
    return [c for c in cach_cuc(ban, **kw).tat_ca() if c.quy_tac == ma]

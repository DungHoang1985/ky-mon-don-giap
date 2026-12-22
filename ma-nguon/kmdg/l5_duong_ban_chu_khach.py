# -*- coding: utf-8 -*-
"""L5 khung — chủ–khách và quyết sách (急则从神缓从门) của bàn Chuyển Bàn (Dương Bàn) theo TKCM và KNCM.

Quy tắc: các dòng `L5D-CK-…` của quy-tac/quy_tac_L5.csv; chữ sách theo ảnh (bao-cao/luot-3-l5-duong-ban/soat-anh/).
- Chủ / khách do người dùng khai theo các nguyên tắc 动静, 先后, 态度, 攻防, 远近, 内外 (TKCM tr.pdf 171 ①–③;
  KNCM tr.pdf 157–158 ①–⑥): máy chỉ in nguyên tắc, không chọn thay.
- Máy làm được (KNCM tr.pdf 158 ⑦–⑨; TKCM tr.pdf 171): can thiên bàn là khách, can địa bàn là chủ; giờ dương lợi khách,
  giờ âm lợi chủ; sao / môn phản ngâm lợi khách, phục ngâm lợi chủ; 4 cách 虎猖狂 / 蛇夭矫 lợi khách, 龙逃走 / 雀投江 làm
  chủ không hại; sao – cung (星生宫 lợi chủ…); lời 客生主 / 主生客 / 比和 / 主克客 / 客克主 (đứng phía chủ).
- 急则从神: cung thần 值符 thiên bàn và cung nghi tuần thủ địa bàn (TKCM tr.pdf 167; KNCM tr.pdf 155).
- 缓从门: chọn giờ tránh 五不遇时, 时干入墓 (TKCM tr.pdf 167); chọn ngày 制 / 伐 / 宝 / 义 / 和日 (KNCM tr.pdf 155);
  chọn phương: cung có tam kỳ + tam cát môn tốt nhất, 得门不得奇 dùng được, 得奇不得门 chưa cát, không kỳ không môn thì
  theo cát / hung cách (TKCM tr.pdf 168).
Không cộng cát hung, không kết luận thắng thua.
"""
from dataclasses import dataclass

from .co_so import CAN, CAT_MON, CHI, HANH_CAN, HANH_CUNG, HANH_SAO, TAM_KY, VONG_8
from .l3_duong_ban import co_xung
from .l5_duong_ban_yeu_to import HANH_CHI, NguCanhDB, quan_he_hanh

NGUON = {
    "L5D-CK-01": "TKCM tr.pdf 171 [in 151]",
    "L5D-CK-02": "KNCM tr.pdf 157–158 [in 129–130]",
    "L5D-CK-03": "TKCM tr.pdf 171 [in 151]",
    "L5D-CK-04": "TKCM tr.pdf 171 [in 151]",
    "L5D-CK-05": "TKCM tr.pdf 171 [in 151]",
    "L5D-CK-06": "TKCM tr.pdf 171–172 [in 151–152]",
    "L5D-CK-07": "KNCM tr.pdf 158 [in 130]",
    "L5D-CK-08": "TKCM tr.pdf 167 [in 147]",
    "L5D-CK-09": "TKCM tr.pdf 167 [in 147]",
    "L5D-CK-10": "TKCM tr.pdf 168 [in 148]",
    "L5D-CK-11": "KNCM tr.pdf 155 [in 127]",
}

# Nguyên tắc người dùng khai (máy không xét được)
NGUYEN_TAC_KHAI = (
    ("L5D-CK-01", "从动静来说，动者为客，静者为主"), ("L5D-CK-01", "从行动先后来说，先动者为客，后动者为主"),
    ("L5D-CK-01", "从态度来分，积极主动为客，消极被动者为主"), ("L5D-CK-02", "从攻与防来分，进攻者为客，防守者为主"),
    ("L5D-CK-02", "从距离来分，远者为客，近者为主"), ("L5D-CK-02", "从内外来分，外者为客，内者为主"),
)
# Lời theo quan hệ khách (thiên) → chủ (địa), đứng phía chủ (TKCM tr.pdf 171–172)
LOI_KHACH_CHU = {
    "生": ("客生主", "做事就称心如意，获益多端"),
    "被生": ("主生客", "做事多耗散迟延，拖拉散财"),
    "比和": ("主客比和", "做事对双方都有利"),
    "被克": ("主克客", "做事半实半虚，有始无终，难有成果"),
    "克": ("客克主", "做事很难成功，有时求吉反招凶"),
}
# Sao (thiên) với cung (địa) — TKCM tr.pdf 171 ③
SAO_CUNG = {"生": ("星生宫", "主", "若天盘星生地盘宫，则利主"), "被生": ("宫生星", "客", "地盘宫生天盘星则利客"),
            "克": ("星克宫", "客", "天盘星克地盘宫，即星克宫，则利客"), "被克": ("宫克星", "主", "地盘宫克天盘星，即宫克星，则利主")}
# Cách cục lợi chủ / khách — TKCM tr.pdf 171 ②
CACH_CK = {"白虎猖狂": ("客", "都不利主，而利于为客（因客克主）"), "腾蛇夭矫": ("客", "都不利主，而利于为客（因客克主）"),
           "青龙逃走": ("主", "虽为凶格，却是为主不害（因主克客），应该为主，不要为客"),
           "朱雀投江": ("主", "虽为凶格，却是为主不害（因主克客），应该为主，不要为客")}
CAP_CACH_CK = {("辛", "乙"): "白虎猖狂", ("癸", "丁"): "腾蛇夭矫", ("乙", "辛"): "青龙逃走", ("丁", "癸"): "朱雀投江"}


@dataclass(frozen=True)
class LoiCK:
    ma: str          # mã quy tắc
    o: str           # tên ô / quan hệ (客生主, 星生宫, 五阳时…)
    loi: str         # nguyên văn lời sách
    loi_cho: str     # "主", "客", "主客", "" (sách không nói)
    cung: int | None = None
    ghi_chu: str = ""

    @property
    def nguon(self) -> str:
        return NGUON[self.ma]


@dataclass(frozen=True)
class ChuKhachDB:
    nguyen_tac_khai: tuple   # LoiCK: nguyên tắc người dùng tự xét
    gio: LoiCK               # giờ dương / âm
    ngam: tuple              # phục / phản ngâm
    cap: dict                # cung -> tuple[LoiCK]: khách thiên, chủ địa, lời theo quan hệ, cách lợi chủ / khách
    sao_cung: dict           # cung -> tuple[LoiCK]


def goi_y_gio(gio: str) -> LoiCK:
    """五阳时利客, 五阴时利主 (L5D-CK-03; KNCM tr.pdf 158 ⑧)."""
    if CAN.index(gio[0]) < 5:
        return LoiCK("L5D-CK-03", "五阳时", "五阳时利客，即甲、乙、丙、丁、戊五个时辰为阳，利于为客", "客")
    return LoiCK("L5D-CK-03", "五阴时", "己、庚、辛、壬、癸为五阴时，利于为主", "主")


def cap_chu_khach(t: str, d: str, p: int | None = None) -> tuple:
    """Một cặp thiên t (khách) trên địa d (chủ) (L5D-CK-02 ⑦, L5D-CK-06, L5D-CK-04)."""
    qh = quan_he_hanh(HANH_CAN[t], HANH_CAN[d])
    o, loi = LOI_KHACH_CHU[qh]
    ra = [LoiCK("L5D-CK-02", f"客{t}主{d}", "天盘三奇六仪为客，地盘三奇六仪为主", "", p),
          LoiCK("L5D-CK-06", o, loi, "主", p, f"{t} ({HANH_CAN[t]}) với {d} ({HANH_CAN[d]}); lời đứng phía chủ")]
    if (t, d) in CAP_CACH_CK:
        ten = CAP_CACH_CK[(t, d)]
        ra.append(LoiCK("L5D-CK-04", ten, CACH_CK[ten][1], CACH_CK[ten][0], p))
    return tuple(ra)


def chu_khach(nc: NguCanhDB, cung=None) -> ChuKhachDB:
    """Chủ–khách của bàn. cung: các cung cần xét (mặc định mọi cung)."""
    ban, tt = nc.ban, nc.trang_thai
    cac = tuple(cung) if cung else VONG_8
    ngam = []
    if tt.phan_ngam:
        ngam.append(LoiCK("L5D-CK-07", "反吟", "星、门反吟局利客", "客", None, f"phản ngâm: {', '.join(sorted(tt.phan_ngam))}"))
        ngam.append(LoiCK("L5D-CK-04", "反吟格", "反吟格，就应主动出击", "客"))
    if tt.phuc_ngam:
        ngam.append(LoiCK("L5D-CK-07", "伏吟", "星、门伏吟局利主", "主", None, f"phục ngâm: {', '.join(sorted(tt.phuc_ngam))}"))
        ngam.append(LoiCK("L5D-CK-04", "伏吟格", "伏吟格，就应按兵不动，以逸待劳", "主"))
    cap, sc = {}, {}
    for p in cac:
        o = ban[p]
        tren = [c for c in (o.thien_can, o.thien_can_ky) if c]
        duoi = [c for c in (o.dia_can, o.dia_can_ky) if c]
        cap[p] = tuple(x for t in dict.fromkeys(tren) for d in dict.fromkeys(duoi) for x in cap_chu_khach(t, d, p))
        ds = []
        for s in (o.thien_sao, o.thien_sao_ky):
            qh = quan_he_hanh(HANH_SAO[s], HANH_CUNG[p]) if s else "比和"
            if s and qh in SAO_CUNG:
                ten, cho, loi = SAO_CUNG[qh]
                ds.append(LoiCK("L5D-CK-05", ten, loi, cho, p, f"天{s} ({HANH_SAO[s]}) với cung {p} ({HANH_CUNG[p]})"))
        sc[p] = tuple(ds)
    khai = tuple(LoiCK(m, "người dùng khai", l, "") for m, l in NGUYEN_TAC_KHAI)
    return ChuKhachDB(khai, goi_y_gio(nc.gio), tuple(ngam), cap, sc)


# ---- Quyết sách: 急则从神缓从门 ----
@dataclass(frozen=True)
class QuyetSachDB:
    gap: tuple        # LoiCK: cung đi khi gấp
    gio: tuple        # LoiCK: giờ nên tránh / nên dùng
    ngay: LoiCK | None
    phuong: dict      # cung -> LoiCK: xếp loại phương theo TKCM tr.pdf 168


def loai_ngay(ngay: str) -> LoiCK:
    """制日 (can khắc chi), 伐日 (chi khắc can), 宝日 (can sinh chi), 义日 (chi sinh can), 和日 (can chi cùng hành)
    — KNCM tr.pdf 155 (L5D-CK-11)."""
    qh = quan_he_hanh(HANH_CAN[ngay[0]], HANH_CHI[ngay[1]])
    ten, nen = {"克": ("制日", "避开"), "被克": ("伐日", "避开"), "生": ("宝日", "多选用"), "被生": ("义日", "多选用"),
                "比和": ("和日", "多选用")}[qh]
    return LoiCK("L5D-CK-11", ten, f"奇门在选日上，要尽量避开制日、伐日…多选用宝日、义日与和日", "", None, f"{ngay}: {nen}")


def quyet_sach(nc: NguCanhDB) -> QuyetSachDB:
    ban, l4 = nc.ban, nc.cach_cuc
    gap = (LoiCK("L5D-CK-08", "天盘值符所在之宫", "便可从天盘值符所在之宫或地盘值符所在之宫而去", "", ban.cung_truc_phu),
           *(LoiCK("L5D-CK-08", "地盘值符所在之宫", "便可从天盘值符所在之宫或地盘值符所在之宫而去", "", v.cung, v.ghi_chu)
             for v in nc.vi_tri("地盘值符")))
    gio = []
    if any(c.quy_tac == "L4D-HC-27" for c in l4.toan_ban):
        gio.append(LoiCK("L5D-CK-09", "五不遇时", "要尽量避开五不遇时和时干入墓的方位", "", None, f"giờ {nc.gio} là 五不遇时"))
    for p in VONG_8:
        mo = [c for c in l4[p] if c.quy_tac == "L4D-HC-21"]
        if mo:   # T3-a (15/11/2026): 时干入墓 mang cờ xung → lời tránh phương kèm cờ
            co = next((co_xung(c.ghi_chu) for c in mo if co_xung(c.ghi_chu)), "")
            gio.append(LoiCK("L5D-CK-09", "时干入墓", "要尽量避开五不遇时和时干入墓的方位", "", p,
                             "; ".join(x for x in (f"phương cung {p}", co) if x)))
    gio.append(goi_y_gio(nc.gio))
    phuong = {}
    for p in VONG_8:
        o = ban[p]
        ky = any(c in TAM_KY for c in (o.thien_can, o.thien_can_ky) if c)
        mon = o.mon in CAT_MON
        hung = sorted({c.ten for c in l4[p] if c.loai == "hung"})
        cat = sorted({c.ten for c in l4[p] if c.loai == "cat" and c.du_hieu_luc})
        if ky and mon:
            ten, loi = "奇门相会", "选择乙、丙、丁三奇与开、休、生三吉门相会的方位，这是最佳的方位"
        elif mon:
            ten, loi = "得门不得奇", "如果只有吉门而没有奇，叫作得门不得奇，也算吉利方位，可用"
        elif ky:
            ten, loi = "得奇不得门", "如果只有奇而没有吉门，这叫得奇不得门，还不能算吉利方位"
        else:
            ten, loi = "不得奇门", "如果不得奇，又不得吉门，那就不是吉利方向，但如果逢吉格，也可用；如遇凶格，则不可用"
        gc = "; ".join(x for x in ((f"凶格: {', '.join(hung)}" if hung else ""), (f"吉格: {', '.join(cat)}" if cat else "")) if x)
        phuong[p] = LoiCK("L5D-CK-10", ten, loi, "", p, gc)
    return QuyetSachDB(tuple(gap), tuple(gio), loai_ngay(nc.ngay) if nc.ngay else None, phuong)

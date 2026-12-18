# -*- coding: utf-8 -*-
"""L5 — chủ–khách theo Kỳ Môn Chỉ Quy (CQ) quyển 2 (tr.pdf 26–30), quyển 33 (tr.pdf 196), quyển 36 (tr.pdf 220).

Quy tắc: quy-tac/quy_tac_L5.csv nhóm L5-CK; kế hoạch KE_HOACH_L5_PHI_BAN.md mục 2b, 7a, 8 (anh Dũng duyệt 05/11/2026).
- Phía "ta" do người dùng chọn. Máy chỉ gợi ý: CK-01 (loại việc, ai động trước), CK-07 (giờ dương/âm), và với cặp
  Trực Phù – Trực Sử gợi ý Phù = ta (CQ tr.pdf 196 「我军值符是六庚」); vẫn hiện quan hệ hai cung theo cả hai chiều.
  vd 2 (tr.pdf 247) là chứng cứ ngược: tác giả coi Phù là khách (giặc), Sử là ta.
- CK-02: quan hệ khách (thiên bàn) với chủ (địa bàn): 客生主, 主生客, 比和, 主克客, 客克主; hai bộ lời: việc thường
  (tr.pdf 27, 30) và chiến (总法天机前篇 tr.pdf 27).
- CK-03: vượng suy làm đổi kết quả (tr.pdf 27, 30); 「天盘与地盘同论」 nên xét cả hai phía.
- CK-04: môn–cung × kỳ nghi thiên–địa (tr.pdf 29): 25 ô, ô sách không nói ghi rõ; quyển 36 「以本宫为主，星门为客」.
- CK-05: hung cách tùy vai (vd 12 tr.pdf 257 dẫn 《经》) và chữ chủ–khách trong lời giải cách quyển 3–4 (tr.pdf 36–38).
- CK-07: giờ dương (can 甲–戊) lợi khách, giờ âm (己–癸) lợi chủ (tr.pdf 196).
Không cộng điểm, không ra kết luận tổng (QU-12).
"""
from dataclasses import dataclass

from .co_so import CAN, HANH_CAN, HANH_CUNG, HANH_MON, HANH_SAO
from .l3_trang_thai import mon_cung
from .l5_quan_he import SUY, VUONG, quan_he_hanh
from .loi import ChuaCoNguon

NGUON = {
    "L5-CK-01": "CQ tr.pdf 26–27 [in 11–12], 29 [in 14]",
    "L5-CK-02": "CQ tr.pdf 27 [in 12], 30 [in 15]",
    "L5-CK-02B": "CQ tr.pdf 27 [in 12]",
    "L5-CK-03": "CQ tr.pdf 27 [in 12], 30 [in 15]",
    "L5-CK-04": "CQ tr.pdf 29 [in 14]",
    "L5-CK-04B": "CQ tr.pdf 220 [in 205]",
    "L5-CK-05": "CQ tr.pdf 257 [in 242]; 36–38 [in 21–23]",
    "L5-CK-07": "CQ tr.pdf 196 [in 181]",
    "L5-CK-08": "CQ tr.pdf 196 [in 181]",
}


@dataclass(frozen=True)
class Loi:
    ma: str          # mã quy tắc
    o: str           # tên ô (vd '客克主', '门生宫×天生地')
    loi: str         # nguyên văn lời của sách
    loi_cho: str     # '主', '客', '主客', '' (sách không nói)

    @property
    def nguon(self) -> str:
        return NGUON[self.ma]


# ---- CK-01: gợi ý vai theo loại việc ----
GOI_Y_VIEC = {
    "出兵": ("客", "如出兵动众，以我为客", "tr.pdf 26"),
    "选将求贤": ("客", "是我为客，他为主", "tr.pdf 27"),
    "招兵买马": ("客", "是我为客，他为主", "tr.pdf 27"),
    "干谒访友": ("客", "是我为客，他为主", "tr.pdf 27"),
    "人来求我": ("主", "如有人来求我…是彼为客，我为主", "tr.pdf 27"),
    **{v: ("", "皆以地盘为主，天盘为客", "tr.pdf 27") for v in
       "国事 都省 府县 乡市 家宅 官讼 坟茔 求谋 名利 婚姻 行人 失脱 逃走 捕捉".split()},
    **{v: ("", "只宜地盘为主，天盘九星、三奇、六仪八门为客", "tr.pdf 29") for v in
       "上梁 安葬 赴任 远行 商贾 出入 谋为 求名 请谒".split()},
}


def goi_y_vai(viec: str) -> dict:
    """Gợi ý phía ta theo loại việc (CK-01). 'ta' rỗng: sách chỉ nói địa bàn chủ, thiên bàn khách."""
    if viec not in GOI_Y_VIEC:
        return {"ta": "", "loi": "sách không kê việc này; 「动静无常…不可执一」 — người dùng chọn", "ma": "L5-CK-01",
                "nguon": "CQ tr.pdf 26–27"}
    ta, loi, tr = GOI_Y_VIEC[viec]
    return {"ta": ta, "loi": loi, "ma": "L5-CK-01", "nguon": f"CQ {tr}",
            "ghi_chu": "gợi ý; người dùng xác nhận (anh Dũng duyệt 05/11/2026)"}


def goi_y_gio(gio: str) -> Loi:
    """CK-07: giờ dương 甲–戊 lợi khách, giờ âm 己–癸 lợi chủ (tr.pdf 196)."""
    if CAN.index(gio[0]) < 5:
        return Loi("L5-CK-07", "阳时", "阳时利为客，宜先动，用上强", "客")
    return Loi("L5-CK-07", "阴时", "阴时利为主，宜后应，用下强", "主")


def goi_y_phu_su() -> dict:
    """CK-08: cặp Trực Phù – Trực Sử: gợi ý Phù = ta (tr.pdf 196); vd 2 là chứng cứ ngược."""
    return {"ta": "值符", "loi": "我军值符是六庚", "ma": "L5-CK-08", "nguon": NGUON["L5-CK-08"],
            "ghi_chu": "chỉ gợi ý; vd 2 (tr.pdf 247) tác giả coi 值符 là khách (giặc), 值使 là ta — chứng cứ ngược"}


# ---- CK-02 ----
CK02 = {  # quan hệ của khách đối với chủ -> (tên ô, lời việc thường, lời chiến)
    "生": ("客生主", "为称意美满，进益多端", "是客来生主"),
    "被生": ("主生客", "为耗散迟延，凡事后吉", "乃主生客，宜耀武扬威、进兵奏凯，客兵大胜"),
    "比": ("主客比和", "行藏皆遂", ""),
    "被克": ("主克客", "为半实半虚，自败虚花，事为不果，惟战则得胜，求名得就", "乃主伤其客，宜掩旗息鼓禁声而敌大胜"),
    "克": ("客克主", "事招惊恐，灾祸刑伤", "为客来伤主，战利为客"),
}
CK02_LOI_CHO = {"生": "主", "被生": "客", "比": "主客", "被克": "主", "克": "客"}


def ck02(hanh_khach: str, hanh_chu: str) -> tuple[Loi, Loi | None]:
    """(lời việc thường, lời chiến) của quan hệ khách → chủ (CK-02, CK-02B)."""
    r = quan_he_hanh(hanh_khach, hanh_chu)
    o, thuong, chien = CK02[r]
    return (Loi("L5-CK-02", o, thuong, CK02_LOI_CHO[r]),
            Loi("L5-CK-02B", o, chien, CK02_LOI_CHO[r]) if chien else None)


# ---- CK-03 ----
def ck03(hanh_khach: str, hanh_chu: str, vs_khach: str | None, vs_chu: str | None) -> list[Loi]:
    """Vượng suy làm đổi kết quả sinh khắc (CK-03). vs_*: chữ vượng suy L3 (旺相休囚废) hoặc None (không xét)."""
    if vs_khach is None or vs_chu is None:
        return []
    r = quan_he_hanh(hanh_khach, hanh_chu)
    kv, cv = vs_khach in VUONG, vs_chu in VUONG
    ks, cs = vs_khach in SUY, vs_chu in SUY
    ra = []
    if r == "克":
        if ks and cv:
            ra.append(Loi("L5-CK-03", "客克主·客衰主旺", "是失令之客，不能伤得令之主，客反招其咎也", "主"))
        if kv and cs:
            ra.append(Loi("L5-CK-03", "客克主·客旺主衰", "若金旺木衰，其凶尤甚", "客"))
        if cs:
            ra.append(Loi("L5-CK-03", "客克主·主衰", "如地盘临衰墓死绝之宫，逢天盘相克，大利为客，为主大凶", "客"))
    if r == "被克":  # 「天盘与地盘同论」: chủ khắc khách xét như trên, đổi phía
        if cs and kv:
            ra.append(Loi("L5-CK-03", "主克客·主衰客旺", "天盘与地盘同论（失令者不能伤得令者）", "客"))
    if r == "生" and cs:
        ra.append(Loi("L5-CK-03", "客生主·主衰", "初虽不吉，幸受其生，交我旺之日时，自大吉也", "主"))
    return ra


# ---- CK-04 ----
# (quan hệ môn–cung theo L3-BC-02, quan hệ can thiên bàn → can địa bàn) -> [(lời, lợi cho)]; ô không có: sách không nói
CK04 = {
    ("比和", "生"): [("惟利主兵大胜，一切诸事大吉", "主")],
    ("比和", "被克"): [("为主亦吉，诸事有始无终", "主")],
    ("比和", "克"): [("为客兵大胜，一切谋为等事，破败耗散，有忧灾凶", "客")],
    ("门生宫", "生"): [("惟利为主，战凯而归，所为一切等事，皆如心意，而多进益，永为祯祥", "主")],
    ("门生宫", "被克"): [("惟利为主，战凯而归，所为一切等事，皆如心意，而多进益，永为祯祥", "主")],
    ("门生宫", "克"): [("为主兵谨防埋伏，当有虚诈，不可攻打，以计取之", "")],  # lời răn cho chủ, không nói lợi bên nào
    ("门克宫", "克"): [("为客兵百战百胜", "客")],
    ("门克宫", "被生"): [("为客兵百战百胜", "客")],
    ("门克宫", "被克"): [("谓之主先胜于客，后不可敌，亦不可深入也", "主")],
    ("宫克门", "被克"): [("为主兵大胜，诸事吉庆，由我主张，然亦不可太过也", "主"),
                       ("主兵先胜，宜急回兵，不可攻剿，诸事先吉后忧", "主")],
    ("宫克门", "生"): [("为主兵大胜，诸事吉庆，由我主张，然亦不可太过也", "主")],
    ("宫生门", "被生"): [("为客兵全胜。凡为诸事，虽吉而多虚费", "客")],
    ("宫生门", "克"): [("为客兵全胜。凡为诸事，虽吉而多虚费", "客"), ("求谋反招惊忧", "客")],
    ("宫生门", "生"): [("凡为主人，先加恩德，以利诱之，而后得胜，诸事宜迟而有益", "主")],
    ("宫生门", "被克"): [("凡为主人，先加恩德，以利诱之，而后得胜，诸事宜迟而有益", "主")],
}
MON_CUNG_5 = ("比和", "门生宫", "门克宫", "宫克门", "宫生门")
KY_NGHI_5 = ("生", "被生", "克", "被克", "比")  # thiên → địa: 天生地, 地生天, 天克地, 地克天, 比和
TEN_KY_NGHI = {"生": "天生地", "被生": "地生天", "克": "天克地", "被克": "地克天", "比": "比和"}
CK04_THE = {"比和": "虽为主为客均利", "门生宫": "为客生主", "门克宫": "为客伤主", "宫克门": "是主强客弱",
            "宫生门": "是客强主弱"}


def ck04(mc: str, kn: str) -> list[Loi]:
    """Ô CK-04 của (quan hệ môn–cung, quan hệ kỳ nghi thiên → địa). Ô sách không nói → một Loi có loi_cho rỗng."""
    o = f"{mc}×{TEN_KY_NGHI[kn]}"
    if (mc, kn) not in CK04:
        return [Loi("L5-CK-04", o, f"{CK04_THE[mc]}; sách không nói thế kỳ nghi {TEN_KY_NGHI[kn]}", "")]
    return [Loi("L5-CK-04", o, loi, cho) for loi, cho in CK04[(mc, kn)]]


def ck04_cung(ban, p: int) -> list[Loi]:
    """CK-04 ở cung p: môn–cung (L3-BC-02) × can thiên bàn → can địa bàn."""
    o = ban[p]
    return ck04(mon_cung(o.mon, p), quan_he_hanh(HANH_CAN[o.thien_can], HANH_CAN[o.dia_can]))


CK04B = {"被生": ("宫生星门", "宫生星门利客", "客"), "生": ("星门生宫", "星门生宫利主", "主"),
         "被克": ("宫克星门", "宫克星门利主", "主"), "克": ("星门克宫", "星门克宫利客", "客"),
         "比": ("两相比和", "两相比和，主客势均", "主客")}


def ck04b_cung(ban, p: int) -> list[Loi]:
    """Quyển 36 (tr.pdf 220): 「以本宫为主，星门为客」 cho sao thiên bàn và môn ở cung p; một khắc một sinh → 互伤."""
    o = ban[p]
    ra, kieu = [], set()
    for ten, h in (("星", HANH_SAO[o.thien_sao]), ("门", HANH_MON[o.mon])):
        r = quan_he_hanh(h, HANH_CUNG[p])
        o_ten, loi, cho = CK04B[r]
        ra.append(Loi("L5-CK-04B", f"{ten}:{o_ten}", loi, cho))
        kieu.add("克" if "克" in r else "生" if "生" in r else "比")
    if {"克", "生"} <= kieu:
        ra.append(Loi("L5-CK-04B", "一克一生", "一克一生，主客互伤", "主客"))
    return ra


# ---- CK-05 ----
CK05_CACH = {"L4-CC-28": ("交泰", "主客皆吉"), "L4-CC-29": ("天运昌气", "主客皆利"),
             "L4-HC-02": ("白虎猖狂", "主客皆伤"), "L4-HC-09": ("飞干格", "战则主客皆伤"),
             "L4-HC-10": ("伏干格", "主客两伤")}


def ck05(cach_o_cung: list, vai: str) -> list[Loi]:
    """Chữ chủ–khách gắn vào cách L4 ở cung của một phía (vai: '主' hoặc '客')."""
    ra = []
    for c in cach_o_cung:
        if c.quy_tac == "L4-HC-01":
            if vai == "主":
                ra.append(Loi("L5-CK-05", "龙逃·为主", "龙逃凶格，为主者不害", "主"))
            else:
                ra.append(Loi("L5-CK-05", "龙逃·为客", "龙逃凶格（为客不在「为主者不害」之列）", ""))
        elif c.quy_tac in CK05_CACH:
            ten, loi = CK05_CACH[c.quy_tac]
            ra.append(Loi("L5-CK-05", ten, loi, "主客"))
    return ra


@dataclass(frozen=True)
class ChuKhach:
    chu: tuple           # ViTri của phía chủ
    khach: tuple         # ViTri của phía khách
    ta: str              # '主' hoặc '客' (người dùng chọn)
    hai_chieu: tuple     # (mô tả chủ→khách, mô tả khách→chủ)
    ck02: tuple          # Loi
    ck03: tuple
    ck04: dict           # 'chủ'/'khách' -> tuple[Loi] của cung đó
    ck05: tuple
    goi_y_gio: Loi


def chu_khach(nc, chu: str, khach: str, ta: str) -> ChuKhach:
    """Chủ–khách giữa hai yếu tố (vd 值符 và 值使). ta: '主' hoặc '客' — người dùng chọn."""
    from .l3_trang_thai import vuong_suy
    if ta not in ("主", "客"):
        raise ValueError("ta phải là '主' hoặc '客'")
    vc, vk = nc.vi_tri(chu), nc.vi_tri(khach)
    if not vc or not vk:
        raise ValueError(f"{chu if not vc else khach} không có trên bàn")
    c, k = vc[0], vk[0]
    hc, hk = HANH_CUNG[c.cung], HANH_CUNG[k.cung]
    hai = (f"{chu}@{c.cung} {hc} {quan_he_hanh(hc, hk)} {khach}@{k.cung} {hk}",
           f"{khach}@{k.cung} {hk} {quan_he_hanh(hk, hc)} {chu}@{c.cung} {hc}")
    l02 = tuple(x for x in ck02(hk, hc) if x)
    vs = []
    for v in (k, c):
        try:
            vs.append(vuong_suy(v.doi_tuong, nc.thang[-1], nc.tham_so)[0] if nc.thang else None)
        except ChuaCoNguon:  # thần không có hành (太常, CQ tr.pdf 19): không xếp vượng suy; lỗi khác phải lộ ra
            vs.append(None)
    l03 = tuple(ck03(hk, hc, vs[0], vs[1]))
    l04 = {"chủ": tuple(ck04_cung(nc.ban, c.cung)), "khách": tuple(ck04_cung(nc.ban, k.cung))}
    l05 = tuple(ck05(list(nc.l4[c.cung]), "主") + ck05(list(nc.l4[k.cung]), "客"))
    return ChuKhach(vc, vk, ta, hai, l02, l03, l04, l05, goi_y_gio(nc.gio))

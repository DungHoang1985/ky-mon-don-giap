# -*- coding: utf-8 -*-
"""L5 Minh Pháp — 雜事篇第十一 của 《奇門樞要》 下卷 (XY-H tr.pdf 16–38; lượt L5c, 06/12/2026), cùng tác giả 龍伏山人 với sách chủ đạo.

Câu mã `L5M-ZS-…` (bảng quy-tac/quy_tac_L5.csv, chủ đề "L5M 雜事"). Câu gắn vào mục dụng thần theo việc của
`l5_minh_phap_dung_than` (功名, 求财, 行市, 病, 词讼, 寻物, 卜雨, 问晴, 风) và bốn mục mới của Xu Yếu (來意, 鬼祟巫醫, 行人, 走失).
Mô-đun này không import `l5_minh_phap_dung_than` (mô-đun đó import mô-đun này).

Chỗ sách không rõ (E1–E9): bao-cao/kiem-toan-ai/2026-12-06-l5c-minh-phap/QUYET_DINH.md. Tóm tắt:
- 官星 / 財星: cung có can thiên bàn thuộc hành khắc / bị khắc bởi hành can thiên bàn ở cung 时干 (giờ Giáp: nghi, V13) — E2.
- 動爻: cung có can thiên bàn 旺動 (như khung L5a) — E3. 命前: cung kế theo vòng 帝出乎震 (衍象 下 tr.pdf 21) — E4.
- 有氣 / 無氣: cung đóng 旺相 / 休囚死 theo tháng — E5. Tám bậc 旺相胎沒死四休廢 theo 八節 (衍象 下 tr.pdf 21) — E5, E6.
- Câu dùng 「日局」 (bàn Nhật gia) chưa hỗ trợ — E1; 化合, 死狀, 向我背我: chưa đủ chữ — E8, E9.
Quan hệ hai cung theo hành cung Lạc Thư (G2 khung L5a). Máy chỉ in câu sách khớp điều kiện, không cộng điểm.
"""
from .co_so import HANH_CAN, HANH_CHI, HANH_CUNG, KHAC, KHAC_RA, TEN_CUNG, TEN_TIET, VONG_8
from .l3_minh_phap import can_tru_thien, cung_can_thien, quan_he_hanh
from .l5_duong_ban_dung_than import MON_DUONG_QUAI   # bảng chung (cùng đối tượng, không chép; tests/test_co_so_bang.py)
from .l5_minh_phap import VUONG, CauMP, _hop_can, _xung_can, qh_cung
from .l5_ung_ky import CAN_DUONG

# ---------------------------------------------------------------- tám bậc 旺相胎沒死四休廢 (衍象 下 tr.pdf 21, E5)
# 「即于八節之本宮爲旺，依帝出乎震之文，相於前一，胎於前二，沒於前三，休於後一，廢於後二，四於後三，死於後四，五則陽八陰二」.
# Vòng 帝出乎震 艮8 → 震3 → 巽4 → 離9 → 坤2 → 兌7 → 乾6 → 坎1 là VONG_8 (co_so) xoay vòng; 八節 từ 冬至: 坎 艮 震 巽 離 坤 兌 乾 = VONG_8.
BAC8 = ("旺", "相", "胎", "沒", "死", "四", "廢", "休")   # theo số bước tiến từ cung đương lệnh trên vòng
BAC8_LON = ("旺", "相", "胎")      # 行市 生门: 長 (lời chú tr.pdf 24)
BAC8_TIEU = ("沒", "死", "四")     # 消
BAC8_BINH = ("休", "廢")           # 中平
TAI_VUONG = ("旺", "相")           # 財旺 (chú 「財星旺相」, E6)
TAI_SUY = ("沒", "死", "四", "休", "廢")   # 財衰 (chú 「衰四」, 「衰休」, E6); 胎: không áp
DUONG_CAN = CAN_DUONG   # 五陽干 甲丙戊庚壬 (tên mượn)
PHUONG = {1: "Bắc", 8: "Đông Bắc", 3: "Đông", 4: "Đông Nam", 9: "Nam", 2: "Tây Nam", 7: "Tây", 6: "Tây Bắc", 5: "Trung"}


def cung_tiet(tiet_khi: str) -> int:
    """Cung đương lệnh của 八節 chứa tiết khí: mỗi cung quản tiết của nó và hai tiết sau (冬至 小寒 大寒 → 坎1, 立春 雨水 惊蛰 → 艮8…)."""
    return VONG_8[TEN_TIET.index(tiet_khi) // 3]


def _cung_vong(p: int, don: str) -> int:
    return p if p != 5 else (8 if don == "阳" else 2)   # 「五則陽八陰二」


def bac8(p: int, tiet_khi: str, don: str) -> str:
    """Bậc tám bậc của cung p theo tiết khí (衍象 下 tr.pdf 21)."""
    nha = cung_tiet(tiet_khi)
    return BAC8[(VONG_8.index(_cung_vong(p, don)) - VONG_8.index(nha)) % 8]


def menh_truoc(m: int, don: str) -> int:
    """「命前」: cung kế cung mệnh theo vòng 帝出乎震 (E4); mệnh ở 5: dương độn như 8, âm độn như 2."""
    return VONG_8[(VONG_8.index(_cung_vong(m, don)) + 1) % 8]


# ---------------------------------------------------------------- bảng tượng (chép từ chú XY-H)
LAI_Y_MON = {"休": "婚姻喜美", "死": "田地疾病", "伤": "争鬥失物", "杜": "出行亡人", "中": "謀求動靜", "开": "功名官訟", "惊": "口舌虛驚",
             "生": "貿易求財", "景": "音信行人"}   # tr.pdf 19–20
LAI_Y_THAN = {"符": "攀高接貴", "蛇": "降妖驅邪", "阴": "淫蕩陰私", "合": "結好說媒", "勾": "争雄鬥打", "常": "酒食筵會", "朱": "講文鬥口",
              "白": "講武教兵", "元": "被偷行竊", "地": "謀產尋穴", "天": "行欺作詐"}   # tr.pdf 20–21
QUY_HANH = {"木": "棒死，縊死，及林內之鬼", "水": "淹死之鬼，井鬼，河內之鬼", "金": "誅戮，車軋及道路之鬼", "土": "凍餒，牆壓及坡隴之鬼",
            "火": "酒醉，火焚及窑灶之鬼"}   # tr.pdf 35: 甲乙 / 壬癸 / 庚辛 / 戊己 / 丙丁
QUY_DUONG_MON = MON_DUONG_QUAI   # 「開休生傷爲陽象，杜景死驚爲陰象」 (tên mượn: cùng bốn môn 休生伤开)
QUY_AM_MON = "杜景死惊"
QUY_SAO = {"蓬": "蓬垢", "芮": "黑暗", "冲": "操戈", "辅": "持杖", "禽": "飛躍", "心": "僧道", "柱": "師巫", "任": "愚蠢", "英": "戴花"}
QUY_MON = {"休": "淫癆", "死": "孕婦", "伤": "刑傷", "杜": "妖仙", "中": "洞怪", "开": "謫官", "惊": "毆鬥", "生": "財劳", "景": "文雅"}
SUC_MON = (("马", "开"), ("牛", "死"), ("豕", "休"), ("狗", "生"), ("鸡", "杜"), ("羊", "惊"))   # tr.pdf 38 走失
VAT_MON = (("文书", "景"), ("珍宝", "生"), ("金玉", "开"), ("舆布", "死"))                       # tr.pdf 38 失物
TEN_THAN_ZS = {"符": "直符", "蛇": "螣蛇", "阴": "太陰", "合": "六合", "勾": "勾陳", "常": "太常", "朱": "朱雀", "白": "白虎", "元": "玄武",
               "地": "九地", "天": "九天"}

# ---------------------------------------------------------------- danh mục câu
_REL = {"生": "生命", "克": "克命", "被生": "命生", "被克": "命克", "比和": "比和", "同宫": "同宫"}
CAU_ZS = {
    "L5M-ZS-01": ("水火旺动",),
    "L5M-ZS-03": ("火投水地", "水入火乡"),
    "L5M-ZS-09": tuple(LAI_Y_MON),
    "L5M-ZS-10": tuple(LAI_Y_THAN),
    "L5M-ZS-11": ("官生门克",),
    "L5M-ZS-12": ("官克门生",),
    "L5M-ZS-13": ("主迫", "客迫", "命迫"),
    "L5M-ZS-14": ("生命", "克命"),
    "L5M-ZS-15": ("值命",),
    "L5M-ZS-16": ("协力", "动克"),
    "L5M-ZS-17": ("比肩", "劫财"),
    "L5M-ZS-18": ("长", "消", "平"),
    "L5M-ZS-19": ("五阴", "五阳", "两层相反"),
    "L5M-ZS-20": ("升", "降"),
    "L5M-ZS-21": ("大长",), "L5M-ZS-22": ("大消",), "L5M-ZS-23": ("升而降",), "L5M-ZS-24": ("危而盛",), "L5M-ZS-25": ("消而长",),
    "L5M-ZS-26": ("长而消",),
    "L5M-ZS-27": ("难医",), "L5M-ZS-28": ("可治",), "L5M-ZS-29": ("冲在命前",), "L5M-ZS-30": ("死在命前",),
    "L5M-ZS-31": ("难疗",), "L5M-ZS-32": ("无忧",),
    "L5M-ZS-33": ("多不死",), "L5M-ZS-34": ("死还多",), "L5M-ZS-35": ("生不真",), "L5M-ZS-36": ("克不真",),
    "L5M-ZS-38": ("月克", "月克气克"),
    "L5M-ZS-39": ("月生", "月生气生"),
    "L5M-ZS-40": ("愈期", "死期", "时生", "时克"),
    "L5M-ZS-42": (tuple(f"can:{h}" for h in QUY_HANH) + ("阳象", "阴象", "少", "老") + tuple(f"sao:{s}" for s in QUY_SAO)
                  + tuple(f"mon:{m}" for m in QUY_MON)),
    "L5M-ZS-43": tuple(f"医:{m}" for m in QUY_MON) + tuple(f"巫:{m}" for m in QUY_MON) + tuple(f"药:{h}" for h in QUY_HANH),
    "L5M-ZS-44": ("归期",), "L5M-ZS-45": ("归期",), "L5M-ZS-46": ("方位",),
    "L5M-ZS-47": ("走兽",), "L5M-ZS-48": ("失物",),
}
CHUA_HO_TRO_ZS = {   # mã -> (lý do, mục hiện lý do)
    "L5M-ZS-02": ("「日生壬癸丙丁制」: chú 「日局日干宮生扶水神」 — cần bàn Nhật gia (日局) Phi Bàn, chưa có nguồn (E1)", ("MP-BY", "MP-WQ")),
    "L5M-ZS-04": ("「日法癸壬 / 丙丁居在旺」: chú 「日局壬癸水神 / 丙丁火神居在旺宮」 — cần bàn Nhật gia (E1)", ("MP-BY", "MP-WQ")),
    "L5M-ZS-05": ("「太陰振動多陰晦，元武當旬少朗清」: chú 「日局地盤太陰旺動」 — cần bàn Nhật gia (E1)", ("MP-BY", "MP-WQ")),
    "L5M-ZS-06": ("「輔星不動棲林鳥」: chú 「日局天盤天輔居於死四之地」 — cần bàn Nhật gia (E1)", ("MP-PF",)),
    "L5M-ZS-07": ("「白虎狂搖逐睡鴻」: chú 「日盤地局白虎居於旺相之地」 — cần bàn Nhật gia (E1)", ("MP-PF",)),
    "L5M-ZS-08": ("「生輔制虎風觀輔」: chú 「日局日干宮生扶天輔」 — cần bàn Nhật gia (E1)", ("MP-PF",)),
    "L5M-ZS-37": ("「化身無氣身化死，合象有權病有迤」: 「衰者謂之化，旺者謂之合」 không nói 化 / 合 của cái gì với cái gì, 「有權」 không định nghĩa (E8)",
                  ("MP-BB",)),
    "L5M-ZS-41": ("「甲乙懸梁林內死…男女奇門無謬訛」 (死狀): không nói lấy can của cung nào, can 甲 ẩn xử thế nào (E8)", ("MP-BB", "XY-GS")),
    "L5M-ZS-49": ("「向我者得，背我者失」: sách không định nghĩa 向 / 背 (E9); máy chỉ in tra tượng, không in 得 / 失", ("XY-ZT", "MP-XW")),
}
# Câu Xu Yếu gắn thêm vào mục có sẵn (l5_minh_phap_dung_than) và mục mới của Xu Yếu
ZS_CUA_MUC = {
    "MP-BY": ("L5M-ZS-01", "L5M-ZS-03"), "MP-WQ": ("L5M-ZS-01", "L5M-ZS-03"),
    "MP-GM": ("L5M-ZS-11", "L5M-ZS-12", "L5M-ZS-13"), "MP-TT": ("L5M-ZS-13",),
    "MP-QC": ("L5M-ZS-14", "L5M-ZS-15", "L5M-ZS-16", "L5M-ZS-17"),
    "MP-HS": tuple(f"L5M-ZS-{i}" for i in range(18, 27)),
    "MP-BB": tuple(f"L5M-ZS-{i}" for i in range(27, 37)) + ("L5M-ZS-38", "L5M-ZS-39", "L5M-ZS-40"),
    "MP-XW": ("L5M-ZS-48",),
}
MUC_XY = [
    ("XY-LY", "來意", "Ý người đến hỏi, việc người ấy đang làm", (("时干", "vai:时干"),), "L5M-ZS-09", ("L5M-ZS-09", "L5M-ZS-10"), False),
    ("XY-GS", "鬼祟巫醫", "Ma quỷ quấy nhiễu; thầy thuốc, thầy cúng", (("螣蛇", "than:蛇"), ("螣蛇 (thầy cúng)", "than:蛇"), ("天芮", "sao:芮"),
                                                                   ("生门", "mon:生")),
     "L5M-ZS-42", ("L5M-ZS-42", "L5M-ZS-43"), False),
    ("XY-HN", "行人", "Người đi xa bao giờ về, đang ở phương nào", (("天乙 (đi gần)", "vai:天乙"), ("六合 (đi xa)", "than:合")), "L5M-ZS-44",
     ("L5M-ZS-44", "L5M-ZS-45", "L5M-ZS-46"), False),
    ("XY-ZT", "走失", "Gia súc đi lạc", (("六合", "than:合"),), "L5M-ZS-47", ("L5M-ZS-47",), False),
]
CAN_MENH_ZS = {f"L5M-ZS-{i}" for i in (11, 12, 14, 15, 16, 17, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 39, 46)}
CAN_TIET_ZS = {f"L5M-ZS-{i}" for i in (18, 21, 22, 23, 24, 25, 26)}   # ZS-20 「降」 cũng cần (báo riêng)
CAN_THANG_ZS = {f"L5M-ZS-{i}" for i in (16, 21, 22, 23, 24, 25, 26, 27, 28, 38, 39)}
QD = "QUYET_DINH L5c"


def _z(ma, nhan, dt, loi, giai, bc, ky=(), gc=""):
    return CauMP(f"{ma}:{nhan}", "tap_su", dt, loi, giai, bc, tuple(ky), gc)


def _rel(x: int, m: int) -> str:
    return _REL[qh_cung(x, m)]


def _bac_cung(tt, p: int) -> str | None:
    """Bậc 旺相休囚死 theo tháng của cung p (hành cung, L3M-VS-02); None nếu không có trụ tháng."""
    return next((s.ten for s in tt[p] if s.doi_tuong == "cung" and s.quy_tac == "L3M-VS-02" and s.ghi_chu == "theo tháng"), None)


def _mon_cung(tt, p: int, mon: str) -> str:
    return next((s.ten for s in tt[p] if s.quy_tac == "L3M-SK-03" and s.doi_tuong == f"mon:{mon}"), "")


def can_dong(tt, p: int) -> bool:
    """Cung p có can thiên bàn 旺動 (動爻, E3)."""
    c = tt.ban[p].thien_can
    return any(s.ten == "旺动" and s.doi_tuong == f"can:{c}" for s in tt[p])


def can_thoi(tt) -> str:
    """时干 = can thiên bàn ở cung 时干 (giờ Giáp: nghi theo V13, E2)."""
    return tt.ban[tt.cung_ten["时干"]].thien_can


def cung_quan_tai(tt) -> tuple:
    """(cung 官星, cung 財星): cung có can thiên bàn thuộc hành khắc / bị khắc bởi hành 时干 (E2 a)."""
    h = HANH_CAN[can_thoi(tt)]
    ban = tt.ban
    quan = tuple(p for p in range(1, 10) if HANH_CAN[ban[p].thien_can] == KHAC_RA[h])
    tai = tuple(p for p in range(1, 10) if HANH_CAN[ban[p].thien_can] == KHAC[h])
    return quan, tai


def _cung_mon(ban, mon: str) -> int:
    return next(p for p in range(1, 10) if ban[p].mon == mon)


def _cung_sao(ban, sao: str) -> int:
    return next(p for p in range(1, 10) if ban[p].thien_sao == sao)


def _cung_than(ban, than: str) -> int | None:
    return next((p for p in range(1, 10) if ban[p].thien_than == than), None)


def _ten(p: int) -> str:
    return f"{TEN_CUNG[p]}{p}"


# ---------------------------------------------------------------- câu theo mục
def cau_tap_su(ma: str, tt, vt: dict, menh: int | None, tiet_khi: str | None, cx: list) -> list:
    """Câu 雜事 Xu Yếu của mục ma. vt: tên vai -> cung; cx: (mã, lý do) "chưa xét" (thêm tại chỗ)."""
    ban = tt.ban
    don = ban.cuc.don
    thang = tt.thang
    ra = []
    if ma in ("MP-BY", "MP-WQ"):
        ra += _thien_van(tt)
    elif ma == "XY-LY":
        cg = tt.cung_ten["时干"]
        o = ban[cg]
        ra.append(_z("L5M-ZS-09", o.mon, f"时干 cung {cg}", "來意時干門是應", f"môn {o.mon} ở cung can giờ: ý đến hỏi về {LAI_Y_MON[o.mon]}",
                     f"cung 时干 {_ten(cg)}: môn {o.mon}", gc="Tra tượng (luôn áp): mỗi bàn đúng một môn ở cung 时干; Trung 5 「中五主謀求動靜」"))
        ra.append(_z("L5M-ZS-10", o.thien_than, f"时干 cung {cg}", "悲歡作用九神同",
                     f"thần {TEN_THAN_ZS[o.thien_than]} ở cung can giờ: {LAI_Y_THAN[o.thien_than]}", f"cung 时干 {_ten(cg)}: thần thiên bàn {o.thien_than}",
                     gc="Tra tượng (luôn áp): thần thiên bàn (như L4b F1)"))
    elif ma in ("MP-GM", "MP-TT"):
        quan, _ = cung_quan_tai(tt)
        pk = _cung_mon(ban, "开")
        if ma == "MP-GM" and menh is not None:
            rk = _rel(pk, menh)
            for q in quan:
                rq = _rel(q, menh)
                bc = f"官星 {ban[q].thien_can} cung {_ten(q)} {rq}; 开门 cung {_ten(pk)} {rk} (mệnh {_ten(menh)}; 时干 {can_thoi(tt)})"
                if rq == "生命" and rk == "克命":
                    ra.append(_z("L5M-ZS-11", "官生门克", f"官星–开门–年命 ({q}, {pk}→{menh})", "官星生我開門制，今日孫山異日登",
                                 "官星 sinh mệnh, 开门 khắc mệnh: lần này chưa đỗ, sau còn hy vọng (quyền 官星 hơn 开门)", bc,
                                 gc="官星 = cung có can thiên bàn khắc 时干 (E2); mỗi cung 官星 xét riêng"))
                if rq == "克命" and rk == "生命":
                    ra.append(_z("L5M-ZS-12", "官克门生", f"官星–开门–年命 ({q}, {pk}→{menh})", "官星尅我開門助，今日成名異日扔",
                                 "官星 khắc mệnh, 开门 sinh mệnh: nay thành danh may mắn, sau e khó giữ", bc,
                                 gc="官星 = cung có can thiên bàn khắc 时干 (E2); mỗi cung 官星 xét riêng"))
        if _mon_cung(tt, pk, "开") == "迫":
            for vai, nh in (("地乙", "主迫"), ("天乙", "客迫"), ("年命", "命迫")):
                if tt.cung_ten.get(vai) == pk:
                    ra.append(_z("L5M-ZS-13", nh, f"开门–{vai} ({pk})", "主客迫宮開門遇，名無成就訟招刑",
                                 f"开门 ở cung {vai} và khắc cung (迫): hỏi danh không thành, hỏi kiện không thắng lại bị hình",
                                 f"开门 cung {_ten(pk)} 迫 (Kim khắc cung Mộc); cung {vai} {pk}",
                                 gc="Điều kiện HOẶC: 主 (地乙), 客 (天乙) hoặc mệnh gặp 开门 迫 (E7)"))
    elif ma == "MP-QC" and menh is not None:
        ra += _cau_tai(tt, menh, cx)
    elif ma == "MP-HS":
        ra += _hanh_thi(tt, don, thang, tiet_khi, cx)
    elif ma == "MP-BB":
        ra += _benh(tt, menh, don, thang, tiet_khi, cx)
    elif ma == "XY-GS":
        ra += _quy_suy(tt, vt)
    elif ma == "XY-HN":
        ra += _hanh_nhan(tt, vt, menh)
    elif ma == "XY-ZT":
        pl = vt["六合"]
        bc = "; ".join(f"{s} {m} cung {_cung_mon(ban, m)}" for s, m in SUC_MON) + (f"; 六合 cung {pl}" if pl else "; bàn không có 六合")
        ra.append(_z("L5M-ZS-47", "走兽", "八门 – 走兽", "占走失，則以開馬，死牛，休豕，生狗，杜雞，驚羊，兼之六合而決",
                     "gia súc đi lạc: xem môn ứng con vật (开 ngựa, 死 trâu bò, 休 lợn, 生 chó, 杜 gà, 惊 dê) và cung 六合", bc,
                     gc="Tra tượng (luôn áp); 「向我者得，背我者失」 chưa lập (E9)"))
    elif ma == "MP-XW":
        _, tai = cung_quan_tai(tt)
        bc = "; ".join(f"{v} {m} cung {_cung_mon(ban, m)}" for v, m in VAT_MON) + "; 財星 " + ", ".join(
            f"{ban[p].thien_can} cung {p}" for p in tai)
        ra.append(_z("L5M-ZS-48", "失物", "八门 – 失物", "若失物則不然，僅以景文書，生珍寶，開金玉，死輿布，兼之財星而決",
                     "mất đồ: xem môn ứng loại đồ (景 giấy tờ, 生 của quý, 开 vàng ngọc, 死 xe cộ vải vóc) và cung 財星", bc,
                     gc="Tra tượng (luôn áp); 「向我者得，背我者失」 chưa lập (E9)"))
    return ra


def _thien_van(tt) -> list:
    ban, ra = tt.ban, []
    gc = ("Đoạn 天文 Xu Yếu phần lớn dùng 日局 (bàn Nhật gia, chưa hỗ trợ); câu này và lời chú không nói 日局 — máy áp bàn giờ như MP-LD "
          "卜雨 / 问晴 (E1)")
    hoa = [c for c in "丙丁" if can_dong(tt, cung_can_thien(ban, c))]
    thuy = [c for c in "壬癸" if can_dong(tt, cung_can_thien(ban, c))]
    if hoa and thuy:
        ra.append(_z("L5M-ZS-01", "水火旺动", "丙丁 – 壬癸", "丙丁旺動癸壬旺，雨不滂沱晴不明", "thủy hỏa cùng 旺動: mưa không to, nắng không trong",
                     f"can 旺動: {', '.join(f'{c} cung {cung_can_thien(ban, c)}' for c in hoa + thuy)}", gc=gc + "; 旺動 = can thiên bàn 旺動 (L3M-VS-01)"))
    for c in "丙丁":
        p = cung_can_thien(ban, c)
        if p in (1, 6):
            ra.append(_z("L5M-ZS-03", "火投水地", f"{c} cung {p}", "火投水地淋漓雨", "火投水地 (丙丁 vào cung 1, 6): nhiều mưa",
                         f"{c} thiên bàn ở cung {_ten(p)}", gc=gc + "; chú 「丙丁入一六宫之謂也」"))
    for c in "壬癸":
        p = cung_can_thien(ban, c)
        if p in (4, 9):
            ra.append(_z("L5M-ZS-03", "水入火乡", f"{c} cung {p}", "水入火鄉爛熳晴", "水入火鄉 (壬癸 vào cung 4, 9): nhiều nắng",
                         f"{c} thiên bàn ở cung {_ten(p)}", gc=gc + "; chú 「壬癸入四九宫之謂也」"))
    return ra


def _cau_tai(tt, menh: int, cx: list) -> list:
    ban, ra = tt.ban, []
    _, tai = cung_quan_tai(tt)
    pg = _cung_mon(ban, "生")
    rg = _rel(pg, menh)
    for q in tai:
        rq = _rel(q, menh)
        if rq in ("生命", "克命"):
            ra.append(_z("L5M-ZS-14", rq, f"財星–年命 ({q}→{menh})", "財星生尅生門泄，失憂得多亦安寧",
                         "財星 sinh / khắc mệnh: được tiền" + ("; dù 生门 rút khí mệnh (quyền 財星 hơn 生门)" if rg == "命生" else ""),
                         f"財星 {ban[q].thien_can} cung {_ten(q)} {rq}; 生门 cung {_ten(pg)} {rg}",
                         gc="財星 = cung có can thiên bàn bị 时干 khắc (E2); mỗi cung 財星 xét riêng"
                            + ("; 生门 đang rút khí mệnh (命生)" if rg == "命生" else "")))
        if q == menh:
            ra.append(_z("L5M-ZS-15", "值命", f"財星 cung {q}", "若也財星來値命，何妨用地冷如冰", "財星 ở cung mệnh: có tiền, dù 生门 vô tình",
                         f"財星 {ban[q].thien_can} ở cung mệnh {_ten(q)}"))
    # ZS-16 「生門財星値旺，乘吉，協力生尅於我…但不宜見旺動來尅」
    if rg in ("生命", "克命"):
        bg = _bac_cung(tt, pg)
        if bg is None:
            cx.append(("L5M-ZS-16", "cần trụ tháng (生门 / 財星 「値旺」)"))
        else:
            for q in tai:
                bq = _bac_cung(tt, q)
                if q != pg and _rel(q, menh) in ("生命", "克命") and bg in VUONG and bq in VUONG:
                    bc = f"生门 cung {_ten(pg)} {rg} ({bg}); 財星 {ban[q].thien_can} cung {_ten(q)} {_rel(q, menh)} ({bq})"
                    ra.append(_z("L5M-ZS-16", "协力", f"生门–財星–年命 ({pg}, {q}→{menh})", "生門生尅財星尅",
                                 "生门 và 財星 cùng vượng, cùng sinh / khắc mệnh: tiền đến nhanh, gấp bội", bc,
                                 gc="「値旺」 = cung 旺相 theo tháng; 「乘吉」 sách không nói rõ, chưa xét"))
                    for d in range(1, 10):
                        if d not in (pg, q, menh) and can_dong(tt, d) and _rel(d, menh) == "克命":
                            ra.append(_z("L5M-ZS-16", "动克", f"動爻–年命 ({d}→{menh})", "尅財似源忌戰競…但不宜見旺動來尅",
                                         "có cung động khắc mệnh: lo hao tán, tranh đoạt", f"{bc}; cung động {_ten(d)} (can {ban[d].thien_can} 旺動) khắc mệnh",
                                         gc="動 = cung có can thiên bàn 旺動 (E3)"))
    cm, tg = ban[menh].thien_can, can_thoi(tt)
    if HANH_CAN[cm] == HANH_CAN[tg]:
        nh = "比肩" if (cm in DUONG_CAN) == (tg in DUONG_CAN) else "劫财"
        ra.append(_z("L5M-ZS-17", nh, f"年命–时干 ({cm}, {tg})", "比劫兩般臨在命，財生用助亦多憎",
                     f"mệnh với 时干 là {nh}: dù được tiền cũng bị người chia tranh", f"can thiên bàn cung mệnh {cm}, 时干 {tg}: cùng hành {HANH_CAN[cm]}",
                     gc="「命」 = can thiên bàn ở cung mệnh (năm Giáp theo V48)"))
    return ra


def _hanh_thi(tt, don: str, thang: str | None, tiet_khi: str | None, cx: list) -> list:
    ban, ra = tt.ban, []
    _, tai = cung_quan_tai(tt)
    pg = _cung_mon(ban, "生")
    # H8 (lượt 5): 「生門值五陰 / 五陽干」 không nói tầng — xét ngang nhau can thiên bàn và can địa bàn (can hiện trên bàn)
    cg, cdg = ban[pg].thien_can, ban[pg].dia_can
    ad = ["五阳" if c in DUONG_CAN else "五阴" for c in (cg, cdg)]
    giai = {"五阴": "can âm: thu thịnh, đông suy", "五阳": "can dương: xuân lên, thu xuống"}
    bc19 = f"生门 cung {_ten(pg)}: can thiên bàn {cg} ({ad[0]}), can địa bàn {cdg} ({ad[1]})"
    if ad[0] == ad[1]:
        ra.append(_z("L5M-ZS-19", ad[0], f"生门 cung {pg}", "五陰秋盛冬危殆，五陽春暉秋氣乖", "生门 gặp " + giai[ad[0]], bc19,
                     gc="Tra tượng (luôn áp): hai tầng cùng âm dương (H8)"))
    else:
        ra.append(_z("L5M-ZS-19", "两层相反", f"生门 cung {pg}", "五陰秋盛冬危殆，五陽春暉秋氣乖",
                     f"hai tầng trái nhau — thiên bàn {giai[ad[0]]}; địa bàn {giai[ad[1]]}; sách 「值」 không nói tầng", bc19,
                     gc="Tra tượng (luôn áp): hai tầng khác âm dương (H8)"))
    for q in tai:
        if can_dong(tt, q):
            ra.append(_z("L5M-ZS-20", "升", f"財星 cung {q}", "財星旺動亦升長", "財星 旺動: giá lên",
                         f"財星 {ban[q].thien_can} cung {_ten(q)} 旺動", gc="動 = can thiên bàn 旺動 (E3)"))
    if tiet_khi is None:
        cx.append(("L5M-ZS-18", "cần tiết khí (tám bậc 旺相胎沒死四休廢 theo 八節)"))
        cx += [(x, "cần tiết khí (財 tám bậc, 節氣)") for x in ("L5M-ZS-20", "L5M-ZS-21", "L5M-ZS-22", "L5M-ZS-23", "L5M-ZS-24", "L5M-ZS-25",
                                                              "L5M-ZS-26")]
        return ra
    nha = cung_tiet(tiet_khi)
    b = bac8(pg, tiet_khi, don)
    loi, giai = (("值旺相胎宮，主行市必長", "生门 ở cung 旺 / 相 / 胎: giá ắt lên") if b in BAC8_LON else
                 ("值沒死四宮，主行市必消", "生门 ở cung 沒 / 死 / 四: giá ắt xuống") if b in BAC8_TIEU else
                 ("值休廢之宮，主行市中平", "生门 ở cung 休 / 廢: giá bình bình"))
    ra.append(_z("L5M-ZS-18", "长" if b in BAC8_LON else "消" if b in BAC8_TIEU else "平", f"生门 cung {pg}", loi, giai,
                 f"tiết {tiet_khi}: 八節 đương lệnh {_ten(nha)}; 生门 cung {_ten(pg)} bậc {b}",
                 gc="Theo lời chú (câu ca in 「休生死四價錢衰」, không khớp tám bậc — E5); tám bậc theo 衍象 下 tr.pdf 21"))
    for q in tai:
        bq = bac8(q, tiet_khi, don)
        if bq in TAI_SUY:
            ra.append(_z("L5M-ZS-20", "降", f"財星 cung {q}", "財星衰朽亦沉埋", "財星 suy: giá xuống",
                         f"財星 {ban[q].thien_can} cung {_ten(q)} bậc {bq} (tiết {tiet_khi})", gc="衰 = 沒死四休廢 (E6)"))
    if thang is None:
        cx += [(x, "cần trụ tháng (月令)") for x in ("L5M-ZS-21", "L5M-ZS-22", "L5M-ZS-23", "L5M-ZS-24", "L5M-ZS-25", "L5M-ZS-26")]
        return ra
    h_tai = KHAC[HANH_CAN[can_thoi(tt)]]   # hành 財 = hành can bị 时干 khắc (E6)
    r_thang = quan_he_hanh(HANH_CHI[thang[1]], h_tai)
    r_tiet = quan_he_hanh(HANH_CUNG[nha], h_tai)
    m_sinh, m_khac, m_tiet = r_thang in ("生", "比和"), r_thang == "克", r_thang == "被生"
    t_sinh, t_khac = r_tiet in ("生", "比和"), r_tiet == "克"
    bc0 = f"月令 {thang[1]} ({HANH_CHI[thang[1]]}) {r_thang} 財 ({h_tai}); 節氣 {tiet_khi} → {_ten(nha)} ({HANH_CUNG[nha]}) {r_tiet} 財"
    gc = ("月生 / 助 = tháng sinh hoặc cùng hành 財; 月刑 = tháng khắc 財 (ước lệ); 月泄 = 財 sinh tháng; 節 sinh / 助 = hành cung 八節 "
          "sinh hoặc cùng hành; 節 制 = khắc (E6)")
    for q in tai:
        bq = bac8(q, tiet_khi, don)
        vg, sy, dg = bq in TAI_VUONG, bq in TAI_SUY, can_dong(tt, q)
        bc = f"財星 {ban[q].thien_can} cung {_ten(q)} bậc {bq}{', 旺動' if dg else ''}; {bc0}"
        for ok, ma, nh, loi, giai in (
                (vg and m_sinh and t_sinh, "L5M-ZS-21", "大长", "財旺月生八節慶，高行大市步雲階", "財 vượng, tháng sinh, tiết trợ: giá lên rất mạnh"),
                (sy and m_khac and t_khac, "L5M-ZS-22", "大消", "財衰月刑八節制，這般行市落無涯", "財 suy, tháng khắc, tiết khắc: giá xuống không đáy"),
                (dg and m_khac and t_khac, "L5M-ZS-23", "升而降", "財動月刑八節害，月令雖長亦枯萎", "財 động, tháng khắc, tiết khắc: nay lên rồi xuống ngay"),
                (sy and m_sinh and t_sinh, "L5M-ZS-24", "危而盛", "財衰節生月令助，目今雖危亦天台", "財 suy, tiết sinh, tháng trợ: nay nguy, sau ắt thịnh"),
                (dg and m_sinh and t_khac, "L5M-ZS-25", "消而长", "財動月生八節尅，消去忽然長又來", "財 động, tháng sinh, tiết khắc: xuống rồi lên lại"),
                (dg and t_sinh and m_tiet, "L5M-ZS-26", "长而消", "財動節生月令泄，長而復消可知哉", "財 động, tiết sinh, tháng rút khí: lên rồi xuống lại")):
            if ok:
                ra.append(_z(ma, nh, f"財星 cung {q}", loi, giai, bc, gc=gc))
    return ra


def _benh(tt, menh: int | None, don: str, thang: str | None, tiet_khi: str | None, cx: list) -> list:
    ban, ra = tt.ban, []
    pg, pd, pc, pr = _cung_mon(ban, "生"), _cung_mon(ban, "死"), _cung_sao(ban, "冲"), _cung_sao(ban, "芮")
    # ZS-40 mốc (luôn áp): 「當看生宮之所臨，以定愈期…看死宮之所臨，以定死期」
    for p, nh, ten in ((pg, "愈期", "生门"), (pd, "死期", "死门")):
        d = ban[p].dia_can
        ra.append(_z("L5M-ZS-40", nh, f"{ten} cung {p}", "生死二門生死日", f"{'ngày khỏi' if nh == '愈期' else 'ngày nguy'}: ngày mang can {d} "
                     f"(can địa bàn dưới {ten})", f"{ten} cung {_ten(p)}, địa bàn {d}", ky=(d,),
                     gc="「所臨」 = can địa bàn ở cung môn đóng (như 应期 MP-LD 「用神之下所值奇仪」)"))
    if menh is None:
        return ra
    cg = tt.cung_ten["时干"]
    rt = _rel(cg, menh)
    if rt in ("生命", "克命"):
        ra.append(_z("L5M-ZS-40", "时生" if rt == "生命" else "时克", f"时干–年命 ({cg}→{menh})", "時干宮，生我者爲愈期，尅我者爲死期",
                     "cung 时干 sinh mệnh: xem như mốc khỏi" if rt == "生命" else "cung 时干 khắc mệnh: xem như mốc nguy",
                     f"cung 时干 {_ten(cg)} {rt} (mệnh {_ten(menh)})", ky=(ban[cg].dia_can,), gc="「時干迫制死無挪」"))
    # ZS-27 / 28 有氣 / 無氣 (cung đóng, theo tháng)
    bg, bd = _bac_cung(tt, pg), _bac_cung(tt, pd)
    if bg is None:
        cx += [("L5M-ZS-27", "cần trụ tháng (有氣 / 無氣)"), ("L5M-ZS-28", "cần trụ tháng (有氣 / 無氣)")]
    else:
        rg, rd = _rel(pg, menh), _rel(pd, menh)
        bc = f"生门 cung {_ten(pg)} {bg} {rg}; 死门 cung {_ten(pd)} {bd} {rd}"
        gc = "有氣 = cung đóng 旺相 theo tháng, 無氣 = 休囚死 (E5); bậc theo ngày chưa có"
        if bg not in VUONG and rg == "生命" and bd in VUONG and rd == "克命":
            ra.append(_z("L5M-ZS-27", "难医", "生门 – 死门 – 年命", "生沒氣生死旺尅。何能躲過面閻羅",
                         "生门 vô khí sinh mệnh, 死门 hữu khí khắc mệnh: chữa khó, khó qua", bc, gc=gc))
        if bg in VUONG and rg == "生命" and bd not in VUONG and rd == "克命":
            ra.append(_z("L5M-ZS-28", "可治", "生门 – 死门 – 年命", "生有氣生死殆尅。沉沉重病免蹉跎",
                         "生门 hữu khí sinh mệnh, 死门 vô khí khắc mệnh: bệnh nặng vẫn nên chữa", bc, gc=gc))
    # ZS-29 / 30 命前 (vòng 帝出乎震, E4)
    t = menh_truoc(menh, don)
    gc4 = f"命前 = cung kế cung mệnh trên vòng 帝出乎震 (衍象 下 tr.pdf 21; E4): {_ten(t)}; khắc theo hành cung"
    if t == pc and _rel(pd, menh) == "克命":
        ra.append(_z("L5M-ZS-29", "冲在命前", f"天冲 cung {pc}, 死门 cung {pd}", "沖在命前刑在死。勸君不必望痊瘥",
                     "天冲 ở trước cung mệnh, 死门 khắc mệnh: khó mong khỏi", f"天冲 cung {_ten(pc)}; 死门 cung {_ten(pd)} 克命", gc=gc4))
    if t == pd and _rel(pc, menh) == "克命":
        ra.append(_z("L5M-ZS-30", "死在命前", f"死门 cung {pd}, 天冲 cung {pc}", "死在命前沖尅害。天然大限誰逃過",
                     "死门 ở trước cung mệnh, 天冲 khắc mệnh: đại hạn khó tránh", f"死门 cung {_ten(pd)}; 天冲 cung {_ten(pc)} 克命", gc=gc4))
    # ZS-31 … 36 諸象 (天冲, 天芮, 死门) và 動爻
    tuong = (("天冲", pc), ("天芮", pr), ("死门", pd))
    rs = {ten: _rel(p, menh) for ten, p in tuong}
    bc_t = "; ".join(f"{ten} cung {p} {rs[ten]}" for ten, p in tuong) + f"; 时干 cung {cg} {rt}"
    khac_het = all(r in ("克命", "命生") for r in rs.values())
    sinh_het = all(r in ("生命", "比和") for r in rs.values())
    # H9 (lượt 5): 「諸象」 = đa số — ≥ 2 / 3 tượng cùng chiều, tượng còn lại không ngược chiều (ZS-31 / 32 「三宮」 giữ cả ba)
    so_khac = sum(r in ("克命", "命生") for r in rs.values())
    so_sinh = sum(r in ("生命", "比和") for r in rs.values())
    chu_khac = so_khac >= 2 and so_sinh == 0
    chu_sinh = so_sinh >= 2 and so_khac == 0
    if khac_het:
        ra.append(_z("L5M-ZS-31", "难疗", "天冲 天芮 死门 – 年命", "沖尅時生死芮脫，延醫無效待如何",
                     "冲, 芮, 死门 đều khắc hoặc rút khí mệnh: dù 时干 sinh cũng khó chữa", bc_t, gc="脫 = mệnh sinh nó (rút khí mệnh)"))
    if sinh_het:
        ra.append(_z("L5M-ZS-32", "无忧", "天冲 天芮 死门 – 年命", "時尅死生沖芮助，高床雖臥亦謳歌",
                     "冲, 芮, 死门 đều sinh / trợ mệnh: dù 时干 khắc cũng không lo", bc_t, gc="助 gồm cùng hành (比和)"))
    cung_tuong = {p for _, p in tuong}
    for d in range(1, 10):
        if d in cung_tuong or d == menh or not can_dong(tt, d):
            continue
        rdg = _rel(d, menh)
        bcd = f"cung động {_ten(d)} (can {ban[d].thien_can} 旺動) {rdg}; {bc_t}"
        gcd = "動爻 = cung có can thiên bàn 旺動 (E3); 諸象 = 天冲, 天芮, 死门, đa số ≥ 2 / 3 không ngược chiều (H9)"
        if chu_khac and rdg == "生命":
            ra.append(_z("L5M-ZS-33", "多不死", f"動爻 {d}–年命", "病死動生多不死", "諸象 khắc mệnh nhưng cung động sinh mệnh: phần nhiều không chết",
                         bcd, gc=gcd))
        if chu_sinh and rdg == "克命":
            ra.append(_z("L5M-ZS-34", "死还多", f"動爻 {d}–年命", "病生動尅死還多", "諸象 sinh mệnh nhưng cung động khắc mệnh: lại nhiều nguy",
                         bcd, gc=gcd))
        kh = [ten for ten, p in tuong if qh_cung(p, d) == "克"]
        sinh_d = [ten for ten, p in tuong if qh_cung(p, d) == "生"]
        kh = kh if len(kh) >= 2 and not sinh_d else []
        if rdg == "生命" and kh:
            ra.append(_z("L5M-ZS-35", "生不真", f"動爻 {d}–年命", "動生被尅其何美", "cung động sinh mệnh nhưng bị 諸象 khắc: sinh không thật",
                         f"{bcd}; khắc cung động: {', '.join(kh)}", gc=gcd + "; vế 「動爻無力」 chưa xét"))
        if rdg == "克命" and kh:
            ra.append(_z("L5M-ZS-36", "克不真", f"動爻 {d}–年命", "動尅罹侵怕甚麼", "cung động khắc mệnh nhưng bị 諸象 khắc lại: khắc không thật, bệnh tự lui",
                         f"{bcd}; khắc cung động: {', '.join(kh)}", gc=gcd + "; vế 「動爻無力」 chưa xét"))
    # ZS-38 / 39 月干宫 và 節氣
    if thang is None:
        cx += [("L5M-ZS-38", "cần trụ tháng (月干宫)"), ("L5M-ZS-39", "cần trụ tháng (月干宫)")]
        return ra
    pm = cung_can_thien(ban, can_tru_thien(thang, tt.tham_so))
    rm = _rel(pm, menh)
    if rm in ("克命", "生命"):
        k = "克" if rm == "克命" else "生"
        ma = "L5M-ZS-38" if k == "克" else "L5M-ZS-39"
        bc = f"月干 {ban[pm].thien_can} cung {_ten(pm)} {rm}"
        if tiet_khi is None:
            cx.append((ma, "cần tiết khí (vế 節氣)"))
            r_tiet = None
        else:
            nha = cung_tiet(tiet_khi)
            r_tiet = quan_he_hanh(HANH_CUNG[nha], HANH_CUNG[menh])
            bc += f"; 節氣 {tiet_khi} → {_ten(nha)} ({HANH_CUNG[nha]}) {r_tiet} mệnh ({HANH_CUNG[menh]})"
        cung_khi = r_tiet == k
        if k == "克":
            ra.append(_z(ma, "月克气克" if cung_khi else "月克", f"月干–年命 ({pm}→{menh})", "月尅不如氣尅利",
                         "cung can tháng khắc mệnh, tiết khí cũng khắc: chữa không hiệu quả, khó giữ mạng" if cung_khi else
                         "cung can tháng khắc mệnh: bệnh mê man còn chữa được", bc, gc="節氣 = hành cung 八節 đương lệnh (E6)"))
        else:
            ra.append(_z(ma, "月生气生" if cung_khi else "月生", f"月干–年命 ({pm}→{menh})", "月生怎比氣生和",
                         "cung can tháng sinh mệnh, tiết khí cũng sinh: không thuốc cũng khỏi" if cung_khi else
                         "cung can tháng sinh mệnh: chịu thuốc, chữa được", bc, gc="節氣 = hành cung 八節 đương lệnh (E6)"))
    return ra


def _quy_suy(tt, vt: dict) -> list:
    ban, ra = tt.ban, []
    ps = vt["螣蛇"]
    if ps is not None:
        o = ban[ps]
        h = HANH_CAN[o.thien_can]
        dong = any(s.ten == "旺动" and s.doi_tuong == "than:蛇" for s in tt[ps])
        dt = f"螣蛇 cung {ps}"
        loi = "八門形象九星類，旺動螣蛇破祟魔"
        bc0 = f"螣蛇 cung {_ten(ps)}" + (" (旺動)" if dong else "")
        gc = "Tra tượng ở cung 螣蛇 (家鬼祟之作怪，螣蛇之所臨); can thiên bàn, môn 明使, sao thiên bàn"
        ra.append(_z("L5M-ZS-42", f"can:{h}", dt, loi, f"can {o.thien_can} ({h}): {QUY_HANH[h]}", f"{bc0}: can thiên bàn {o.thien_can}", gc=gc))
        if o.mon in QUY_DUONG_MON or o.mon in QUY_AM_MON:
            nh = "阳象" if o.mon in QUY_DUONG_MON else "阴象"
            ra.append(_z("L5M-ZS-42", nh, dt, "開休生傷爲陽象，杜景死驚爲陰象", f"môn {o.mon}: {nh} (nam / dương hay nữ / âm)", f"{bc0}: môn {o.mon}", gc=gc))
        b = _bac_cung(tt, ps)
        if b is not None:
            nh = "少" if b in VUONG else "老"
            ra.append(_z("L5M-ZS-42", nh, dt, "旺爲少象，衰爲老象", "cung vượng: tượng trẻ" if nh == "少" else "cung suy: tượng già",
                         f"{bc0}: cung {b} theo tháng", gc=gc + "; 旺衰 = cung theo tháng"))
        ra.append(_z("L5M-ZS-42", f"sao:{o.thien_sao}", dt, "蓬主蓬垢，芮主黑暗…英主戴花", f"sao {o.thien_sao}: {QUY_SAO[o.thien_sao]}",
                     f"{bc0}: sao {o.thien_sao}", gc=gc))
        ra.append(_z("L5M-ZS-42", f"mon:{o.mon}", dt, "休主淫癆，死主孕婦…景主文雅", f"môn {o.mon}: {QUY_MON[o.mon]}", f"{bc0}: môn {o.mon}", gc=gc))
        ra.append(_z("L5M-ZS-43", f"巫:{o.mon}", dt, "螣蛇亦主是巫婆…要卜巫之善惡。仔玩螣蛇在處。依八門而斷",
                     f"thầy cúng: xem môn {o.mon} ở cung 螣蛇 (tượng {QUY_MON[o.mon]})", f"{bc0}: môn {o.mon}",
                     gc="Sách chỉ nói 「依八門而斷」, không cho bảng môn → giỏi / dở; máy in môn và tượng môn"))
    pr = vt["天芮"]
    m = ban[pr].mon
    ra.append(_z("L5M-ZS-43", f"医:{m}", f"天芮 cung {pr}", "芮宿曾將流醫應…欲問醫之賢愚。須觀天芮宮分",
                 f"thầy thuốc: xem môn {m} ở cung 天芮 (tượng {QUY_MON[m]})", f"天芮 cung {_ten(pr)}: môn {m}",
                 gc="Sách chỉ nói 「依八門而斷」, không cho bảng môn → giỏi / dở; máy in môn và tượng môn"))
    pg = vt["生门"]
    c = ban[pg].thien_can
    ra.append(_z("L5M-ZS-43", f"药:{HANH_CAN[c]}", f"生门 cung {pg}", "藥性生門不偏頗…則立辨生門。直指奇儀。宗五行決斷",
                 f"tính thuốc: xem can {c} ({HANH_CAN[c]}) ở cung 生门", f"生门 cung {_ten(pg)}: can thiên bàn {c}",
                 gc="Sách không cho bảng hành → hàn / nhiệt; máy in can và hành"))
    return ra


def _hanh_nhan(tt, vt: dict, menh: int | None) -> list:
    ban, ra = tt.ban, []
    p = vt["天乙 (đi gần)"]
    d = ban[p].dia_can
    hop, xung = _hop_can(d), _xung_can(d)
    ky = (hop,) + ((xung,) if xung else ())
    ra.append(_z("L5M-ZS-44", "归期", f"天乙 cung {p}", "占行人近出者。以天乙所臨奇儀沖合決之歸期",
                 f"người đi gần: ngày về ứng ngày mang can hợp ({hop})" + (f" hoặc xung ({xung})" if xung else "") + f" với {d}",
                 f"天乙 cung {_ten(p)}, can địa bàn {d}", ky=ky,
                 gc="「所臨奇儀」 = can địa bàn ở cung (như 应期 MP-LD); 戊 己 không có can xung" if not xung else
                 "「所臨奇儀」 = can địa bàn ở cung (như 应期 MP-LD)"))
    q = vt["六合 (đi xa)"]
    if q is not None:
        d2 = ban[q].dia_can
        b = _bac_cung(tt, q)
        ra.append(_z("L5M-ZS-45", "归期", f"六合 cung {q}", "占行人遠出者。以六合所臨奇儀衰旺決之歸期",
                     f"người đi xa: ngày về xét can {d2} dưới 六合 và vượng suy", f"六合 cung {_ten(q)}, can địa bàn {d2}" + (f", cung {b} theo tháng" if b else ""),
                     ky=(d2,), gc="Sách không nói vượng thì về sớm hay muộn; máy in can và bậc, không kết luận"))
    if menh is not None:
        ds = [x for x in range(1, 10) if x != menh and qh_cung(x, menh) in ("生", "克")]
        bc = "; ".join(f"{_ten(x)} ({PHUONG[x]}) {_rel(x, menh)}" for x in ds)
        ra.append(_z("L5M-ZS-46", "方位", f"年命 cung {menh}", "如出不知往…又詳其生尅命宮者在於何地。而斷之方位可矣",
                     "không biết đi đâu: xét phương của các cung sinh / khắc cung mệnh", f"mệnh {_ten(menh)} ({PHUONG[menh]}); {bc}",
                     gc="Vế 「臨生臨旺。值合值沖」 và 「時刻在處與命宮扶抑」 chưa lập (sách không nói cách gộp)"))
    return ra


def canh_bao_tap_su(ma: str, cau: list) -> list:
    """Cảnh báo khi hai cung 財星 cho lời 行市 khác nhau (E2): sách dạy 「棄衰迎旺。棄靜取動。旺極迎衰。動極取靜」 (XY-H tr.pdf 28)."""
    if ma != "MP-HS":
        return []
    loi = {}
    for c in cau:
        if c.ma in {f"L5M-ZS-{i}" for i in range(20, 27)} and c.doi_tuong.startswith("財星 cung"):
            loi.setdefault(c.doi_tuong, set()).add(c.nhan)
    if len(loi) > 1 and len({frozenset(v) for v in loi.values()}) > 1:
        return ["Hai cung 財星 cho lời 行市 khác nhau (" + "; ".join(f"{k}: {', '.join(sorted(v))}" for k, v in sorted(loi.items()))
                + "): sách dạy 「棄衰迎旺。棄靜取動。旺極迎衰。動極取靜」 (XY-H tr.pdf 28) — máy không chọn thay (E2)"]
    return []

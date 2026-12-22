# -*- coding: utf-8 -*-
"""L5 Minh Pháp — dụng thần theo việc (lượt L5b, 06/12/2026): thiên 3 用神 của Kỳ Môn Minh Pháp (MP-LD tr.pdf 10–13, sách chủ đạo,
nguyên văn 1871 + lời chú gốc) và lời / bảng người giảng MP-TXL 「用神之一…廿二」 (tr.pdf 54–60, lớp người giảng 2024).

Mỗi mục (MUC) chọn cung dụng thần trên bàn (môn 明使, thần thiên bàn, sao, can thiên bàn, 三乙, cung 5, thái tuế), gọi khung L5a
`l5_minh_phap.luan_doan(cc, nam, cung_dung, ten_dung)` với cung dụng chính, rồi thêm câu riêng của mục (mã `L5M-DT-…`; nguồn và lớp
lấy từ quy-tac/quy_tac_L5.csv, sinh bằng cong_cu/lap_bang_quy_tac_l5_minh_phap.py). Lượt L5c: câu 雜事 Xu Yếu (XY-H, mã `L5M-ZS-…`, mô-đun
`l5_minh_phap_tap_su`) gắn vào mục có sẵn (功名, 求财, 行市, 病, 词讼, 寻物, 卜雨, 问晴, 风) và bốn mục mới XY-… (來意, 鬼祟巫醫, 行人, 走失).

Quan hệ hai cung theo hành cung Lạc Thư (như khung L5a, QUYET_DINH L5a G2; cung 5 = Thổ). Nhãn quan hệ của cung dụng X với cung mệnh:
生命 (X sinh mệnh), 克命 (X khắc mệnh), 命生 (mệnh sinh X — X 盗泄 mệnh), 命克 (mệnh khắc X), 比和, 同宫. Câu sách chỉ nói 「生克决之」 mà
không nói sinh / khắc nào là cát thì máy in quan hệ kèm nguyên tắc chung 「总以生我而为吉」 (MP-LD tr.pdf 8, L5M-KD-03) và ghi rõ là áp
nguyên tắc chung. Chỗ sách không nói rõ (D1–D8): bao-cao/kiem-toan-ai/2026-12-06-l5b-minh-phap/QUYET_DINH.md.

L5 không cộng cát hung, không kết luận thành / bại tổng. Chặn C2 / C6 / C7 như khung L5a (chỉ nhận CachCucMP).
"""
from dataclasses import dataclass, replace

from .co_so import CAN, HANH_CAN, HANH_CUNG, NGU_HOP, TEN_CUNG, XUNG_CAN
from .hon_nhan_hai_ben import MUC_HON_NHAN, kiem_nam_sinh
from .l3_minh_phap import can_nam_thien, cung_can_thien
from .l4_minh_phap import CachCucMP
from .l5_minh_phap import SUY, VUONG, CauMP, LuanDoanMP, _ten_cach, luan_doan, qh_cung
from .l5_minh_phap_tap_su import (CAN_MENH_ZS, CAU_ZS, CHUA_HO_TRO_ZS, MUC_XY, TEN_TIET, ZS_CUA_MUC, canh_bao_tap_su, cau_tap_su)
from .loi import ToHopCam

# D2 「因事用白虎，因事用玄，因事用朱」 (MP-LD tr.pdf 6): ô 5 của cửu thần là 勾陈 hoặc 白虎, ô 7 là 朱雀 hoặc 玄武 (V21). Việc cần một
# thần mà bàn đang dùng thần cùng ô kia thì lấy ô đó (mặc định "o"); "vang" = báo thần vắng trên bàn (chỉ để đo).
# Chiều 勾 → 白 chỉ để đối xứng (sách không có 「因事用勾」; thiên 3 không mục nào lấy 勾陈).
CUNG_O = {"白": "勾", "勾": "白", "元": "朱", "朱": "元"}
THAN_VANG = "o"
# D3: cung dụng trùng cung mệnh. "bi_hoa" (mặc định): cùng hành, xét như 比和 ở câu có lời cho 比 (求财 「比合」, 涉水 「生扶」), ghi
# nhãn 同宫; "rieng": chỉ ghi 同宫, không lời (chỉ để đo).
DONG_CUNG = "bi_hoa"
TEN_THAN = {"符": "值符", "蛇": "螣蛇", "阴": "太阴", "合": "六合", "勾": "勾陈", "白": "白虎", "常": "太常", "朱": "朱雀", "元": "玄武",
            "地": "九地", "天": "九天"}
# 数目 (MP-LD tr.pdf 13): số theo hành (câu ca) và số theo âm dương (lời Án 「壬为一，癸为六。甲三乙八，戊五己十，余同」)
SO_HANH = {"水": (1, 6), "火": (2, 7), "木": (3, 8), "金": (4, 9), "土": (5, 10)}
# D6 (sửa sau kiểm toán): lời Án 「按阴阳来论」 = số Hà Đồ theo âm dương — số lẻ (天数) cho can dương, số chẵn (地数) cho can âm:
# 天一生水地六成之 (壬1 癸6), 地二生火天七成之 (丙7 丁2), 天三生木地八成之 (甲3 乙8), 地四生金天九成之 (庚9 辛4), 天五生土地十成之
# (戊5 己10). Ví dụ chú gốc 「癸六数，丁二数」 khớp.
SO_AN = dict(zip("壬癸甲乙丙丁戊己庚辛", (1, 6, 3, 8, 7, 2, 5, 10, 9, 4)))
# VUONG, SUY: bảng 旺相 / 休囚死 dùng chung với khung L5a (l5_minh_phap)
REL = ("生命", "克命", "命生", "命克", "比和", "同宫")
REL5 = ("生助", "受制", "比扶", "克制", "脱泄")  # bảng MP-TXL tr.pdf 56: cung A đối với cung B


# ---------------------------------------------------------------- kiểu dữ liệu
@dataclass(frozen=True)
class MucMP:
    ma: str          # "MP-QC"
    ten: str         # 求财
    ten_viet: str
    dung: tuple      # ((tên vai, yếu tố), …): yếu tố "mon:生" · "than:合" · "sao:芮" · "can:庚" · "vai:天乙" · "cung:5" · "thai_tue" ·
    #                  "phuong" (người gọi chọn cung). Vai đầu là dụng chính (đưa vào khung L5a)
    nguon: str       # mã dòng nguồn của mục (L5M-DT-…)
    cau: tuple       # mã câu riêng của mục
    can_menh: bool = False
    ghi_chu: str = ""


@dataclass(frozen=True)
class ViTriDung:
    vai: str
    yeu_to: str
    cung: int | None
    cach: tuple = ()
    ghi_chu: str = ""


@dataclass(frozen=True)
class LuanDoanMucMP:
    muc: str
    ten: str
    ten_viet: str
    dung: tuple          # ViTriDung
    cau: tuple           # CauMP (câu riêng của mục)
    chua_ho_tro: tuple   # (mã, lý do)
    chua_xet: tuple      # (mã, lý do)
    canh_bao: tuple
    khung: LuanDoanMP    # khung L5a với cung dụng chính
    loi_luan: dict | None = None     # lời thường ghép từ nhãn câu (kmdg/loi_luan_minh_phap.py, LL-5); không đổi các trường trên
    goi_y_huong: dict | None = None  # gợi ý hướng (LL-5); None = việc không chọn hướng hoặc tắt
    hai_ben: tuple = ()  # ViTriDung năm sinh bên nam / bên nữ đã nhập (MP-HY, bước 4 (3a)); rỗng = không nhập

    def khoa(self) -> set:
        return {c.cau for c in self.cau}


# ---------------------------------------------------------------- danh mục mục (MP-LD thiên 3 theo thứ tự câu ca)
_M = [
    ("MP-QC", "求财", "Cầu tài", (("生门", "mon:生"),), "L5M-DT-01", ("L5M-DT-01", "L5M-DT-02"), True),
    ("MP-HS", "行市", "Giá cả, thị trường lên xuống", (("生门", "mon:生"),), "L5M-DT-03", ("L5M-DT-03",), False),
    ("MP-GM", "功名", "Công danh, thi cử", (("开门", "mon:开"),), "L5M-DT-04", ("L5M-DT-04",), True),
    ("MP-TT", "词讼", "Kiện tụng (thắng thua)", (("开门", "mon:开"), ("原告 (主)", "vai:地乙"), ("被告 (客)", "vai:天乙")),
     "L5M-DT-05", ("L5M-DT-05",), False),
    ("MP-BN", "捕人", "Bắt người", (("伤门", "mon:伤"), ("六合", "than:合")), "L5M-DT-09", ("L5M-DT-06",), False),
    ("MP-TZ", "讨债", "Đòi nợ", (("伤门", "mon:伤"), ("天乙 (người nợ)", "vai:天乙")), "L5M-DT-09", ("L5M-DT-07",), False),
    ("MP-XW", "寻物", "Tìm đồ mất", (("伤门", "mon:伤"),), "L5M-DT-09", ("L5M-DT-08",), True),
    ("MP-JZ", "家宅", "Nhà cửa yên hay không", (("值使 (太乙)", "vai:太乙"),), "L5M-DT-10", ("L5M-DT-10",), False),
    ("MP-TW", "逃亡", "Người bỏ trốn, đi lạc", (("六合", "than:合"), ("太阴 (nữ)", "than:阴")), "L5M-DT-11",
     ("L5M-DT-11", "L5M-DT-12"), False),
    ("MP-SS", "涉水", "Qua sông, đi thuyền", (("休门", "mon:休"),), "L5M-DT-15", ("L5M-DT-14",), True),
    ("MP-HY", "婚姻", "Hôn nhân", (("休门", "mon:休"), ("男家 (值符)", "vai:天乙"), ("女家 (地乙)", "vai:地乙"), ("媒 (六合)", "than:合")),
     "L5M-DT-13", ("L5M-DT-13",), False),
    ("MP-BL", "避难", "Lánh nạn, ẩn mình", (("杜门", "mon:杜"),), "L5M-DT-16", ("L5M-DT-16",), True),
    ("MP-WS", "文书音讯", "Văn thư, tin tức", (("景门", "mon:景"), ("朱雀", "than:朱")), "L5M-DT-17", ("L5M-DT-17",), True),
    ("MP-BB", "病", "Bệnh tật", (("天芮", "sao:芮"), ("生门", "mon:生"), ("死门", "mon:死")), "L5M-DT-18", ("L5M-DT-18", "L5M-DT-20"),
     True),
    ("MP-KS", "口舌斗殴擒讼", "Khẩu thiệt, đánh nhau, bắt bớ kiện tụng", (("惊门", "mon:惊"),), "L5M-DT-21", ("L5M-DT-21", "L5M-DT-22"),
     True),
    ("MP-AJ", "安居", "An cư, nhà ở", (("中五宫", "cung:5"),), "L5M-DT-23", ("L5M-DT-23",), True),
    ("MP-QZ", "雀噪", "Chim sẻ kêu ríu rít", (("朱雀", "than:朱"),), "L5M-DT-24", ("L5M-DT-24",), True),
    ("MP-QM", "禽鸣", "Chim lớn kêu lạ", (("天禽", "sao:禽"),), "L5M-DT-25", ("L5M-DT-25",), True),
    ("MP-LT", "路途", "Đường đi tốt xấu", (("白虎", "than:白"), ("玄武", "than:元"), ("朱雀", "than:朱")), "L5M-DT-26",
     ("L5M-DT-26", "L5M-DT-27"), True),
    ("MP-PF", "风", "Gió (hướng, lớn nhỏ)", (("白虎", "than:白"), ("天辅", "sao:辅")), "L5M-DT-29", ("L5M-DT-29", "L5M-DT-30"), False),
    ("MP-JY", "交易", "Mua bán, giao dịch", (("卖家 (主, 地乙)", "vai:地乙"), ("买家 (客, 天乙)", "vai:天乙"), ("中人 (太乙)", "vai:太乙")),
     "L5M-DT-31", ("L5M-DT-31",), False),
    ("MP-MS", "谋事", "Mưu việc thành bại", (("时干", "vai:时干"),), "L5M-DT-32", ("L5M-DT-32",), True,
     "命宫为主: mệnh là chủ, xét với 时干 và 三乙 (dụng chính đưa vào khung là cung can giờ)"),
    ("MP-BY", "卜雨", "Có mưa không", (("天蓬", "sao:蓬"), ("壬", "can:壬"), ("癸", "can:癸")), "L5M-DT-33", ("L5M-DT-33",), False),
    ("MP-WQ", "问晴", "Có nắng không", (("天英", "sao:英"), ("丙", "can:丙"), ("丁", "can:丁")), "L5M-DT-34",
     ("L5M-DT-34", "L5M-DT-36"), False),
    ("MP-TH", "田禾", "Mùa màng", (("天任", "sao:任"), ("太岁", "thai_tue")), "L5M-DT-37", ("L5M-DT-37", "L5M-DT-38", "L5M-DT-39"),
     False),
    ("MP-QT", "被窃", "Bị trộm", (("玄武", "than:元"),), "L5M-DT-40", ("L5M-DT-40",), True),
    ("MP-DF", "盗贼", "Giặc cướp (thật hư, đến không)", (("天盘庚", "can:庚"), ("天盘丙", "can:丙")), "L5M-DT-41",
     ("L5M-DT-41", "L5M-DT-28"), False),
    ("MP-GC", "攻城", "Đánh thành", (("开门", "mon:开"),), "L5M-DT-42", ("L5M-DT-42",), False),
    ("MP-ZZ", "征战", "Chiến trận", (("天禽 (主帅 ta)", "sao:禽"), ("丙 (大将 ta)", "can:丙"), ("天蓬 (主帅 địch)", "sao:蓬"),
                                    ("庚 (大将 địch)", "can:庚")), "L5M-DT-43", ("L5M-DT-44",), False),
    ("MP-GY", "国运", "Vận nước", (("太岁", "thai_tue"),), "L5M-DT-45", ("L5M-DT-45",), False),
    ("MP-LR", "来人", "Người kia có đến không", (("phương người kia", "phuong"),), "L5M-DT-48", ("L5M-DT-48", "L5M-DT-49"), True),
]
MUC = {m[0]: MucMP(*m) for m in _M}
# Lượt L5c: câu 雜事 Xu Yếu (L5M-ZS-…, l5_minh_phap_tap_su) gắn thêm vào mục có sẵn; bốn mục mới của Xu Yếu (XY-…)
MUC = {k: (MucMP(m.ma, m.ten, m.ten_viet, m.dung, m.nguon, m.cau + ZS_CUA_MUC[k], m.can_menh, m.ghi_chu) if k in ZS_CUA_MUC else m)
       for k, m in MUC.items()}
MUC.update({m[0]: MucMP(*m) for m in MUC_XY})
# Câu chung mọi mục (dụng chính): 应期 (L5M-DT-46), 数目 (L5M-DT-47)
CAU_CHUNG = ("L5M-DT-46", "L5M-DT-47")

# Mọi câu có thể có (khóa đo câu chết): mã -> nhãn
_REL4 = ("生命", "克命", "命生", "命克")
CAU = {
    "L5M-DT-01": ("生命", "克命", "比合", "命克"),
    "L5M-DT-02": ("得财", "命克有利", "损财"),
    "L5M-DT-03": ("和义", "迫制", "比和", "旺相", "休囚"),
    "L5M-DT-04": _REL4 + ("比和",),
    "L5M-DT-05": ("生主", "克主", "生客", "克客"),
    "L5M-DT-06": REL5, "L5M-DT-07": REL5, "L5M-DT-08": REL5,
    "L5M-DT-10": ("守门",),
    "L5M-DT-11": ("方位",),
    "L5M-DT-12": ("女看太阴",),
    # 男命 / 女命: năm sinh bên nam / bên nữ (bước 4 (3a), 16/12/2026 — 「男命为男，女命为女」)
    "L5M-DT-13": tuple(f"{k}{x}" for x in ("男家", "女家", "媒", "命", "男命", "女命") for k in ("生", "克", "泄", "受制")),
    "L5M-DT-14": ("吉", "凶"),
    "L5M-DT-16": ("生我", "我生", "克我", "我克"),
    "L5M-DT-17": tuple(f"{x}:{r}" for x in ("景门", "朱雀") for r in _REL4 + ("比和",)) + ("景门:旺相", "景门:休囚", "朱雀:旺相",
                                                                                         "朱雀:休囚"),
    "L5M-DT-18": tuple(f"{x}:{r}" for x in ("天芮", "生门", "死门") for r in _REL4 + ("比和",)),
    "L5M-DT-20": ("在里", "在表"),
    "L5M-DT-21": ("占先", "克命", "命生", "命克", "比和"),
    "L5M-DT-22": ("口舌", "斗殴"),
    "L5M-DT-23": ("生我", "克我"),
    "L5M-DT-24": _REL4 + ("比和",), "L5M-DT-25": _REL4 + ("比和",), "L5M-DT-26": _REL4 + ("比和",),
    "L5M-DT-27": tuple(f"{x}:{r}" for x in ("玄武", "朱雀") for r in _REL4 + ("比和",)),
    "L5M-DT-28": ("不来", "定来"),
    "L5M-DT-29": ("方位",),
    "L5M-DT-30": ("白虎:旺相", "白虎:休囚", "天辅:旺相", "天辅:休囚"),
    "L5M-DT-31": ("相生", "相克"),
    "L5M-DT-32": tuple(f"{x}:{r}" for x in ("时干", "天乙", "太乙", "地乙") for r in _REL4 + ("比和",)),
    "L5M-DT-33": tuple(f"{x}:{v}" for x in ("天蓬", "壬", "癸") for v in ("旺相", "休囚")),
    "L5M-DT-34": ("晴日",),
    "L5M-DT-36": tuple(f"{x}:{v}" for x in ("丙", "丁") for v in ("旺相", "休囚")),
    "L5M-DT-37": ("岁生任", "岁克任", "任生岁", "任克岁", "比和"),
    "L5M-DT-38": ("丰美", "不佳"),
    "L5M-DT-39": ("美", "凶"),
    "L5M-DT-40": _REL4 + ("比和",),
    "L5M-DT-41": ("入墓", "空亡"),
    "L5M-DT-42": ("破城",),
    "L5M-DT-44": ("我克敌", "敌克我"),
    "L5M-DT-45": tuple(f"{x}:{r}" for x in ("时干", "天乙", "太乙", "地乙") for r in ("生", "克", "合", "冲")),
    "L5M-DT-46": ("应期",),
    "L5M-DT-47": ("数目",),
    "L5M-DT-48": ("方生命", "命生方"),
    "L5M-DT-49": ("必来",),
}
# Dòng nguồn của mục (không phải câu riêng): mục 捕人 / 讨债 / 寻物, 涉水, 征战 lấy lời từ bảng người giảng
MA_NGUON_MUC = ("L5M-DT-09", "L5M-DT-15", "L5M-DT-43")
# Câu cần năm mệnh người hỏi (không có thì báo "chưa xét"; câu khác của mục vẫn ra). L5M-DT-13 chỉ phần 「命」; L5M-DT-17 phần 旺相 / 休囚 vẫn ra.
CAN_MENH = {"L5M-DT-01", "L5M-DT-02", "L5M-DT-04", "L5M-DT-08", "L5M-DT-13", "L5M-DT-14", "L5M-DT-16", "L5M-DT-17", "L5M-DT-18",
            "L5M-DT-21", "L5M-DT-23", "L5M-DT-24", "L5M-DT-25", "L5M-DT-26", "L5M-DT-27", "L5M-DT-32", "L5M-DT-39", "L5M-DT-40",
            "L5M-DT-48", "L5M-DT-49"}
CHUA_HO_TRO = {  # mã -> lý do (dòng bảng ghi "Chưa đủ chữ")
    "L5M-DT-19": "「其病症之在脏在腑，则以奇仪定之」: sách không cho bảng can → tạng phủ; chưa lập",
    "L5M-DT-35": "「若英星失陷，须待水神废没之令」: sách không định nghĩa 「失陷」 và 「废没之令」; chưa lập",
}
CHUA_MUC = {"L5M-DT-19": ("MP-BB",), "L5M-DT-35": ("MP-WQ",)}   # mã chưa hỗ trợ -> mục hiện lý do
CAU.update(CAU_ZS)
CAN_MENH |= CAN_MENH_ZS
for _k, (_ly, _ds) in CHUA_HO_TRO_ZS.items():
    CHUA_HO_TRO[_k], CHUA_MUC[_k] = _ly, _ds


# ---------------------------------------------------------------- tiện ích
def ten_muc(ma: str) -> MucMP:
    if ma not in MUC:
        raise ValueError(f"muc phải là một mã mục Minh Pháp ({', '.join(MUC)}), nhận {ma!r}")
    return MUC[ma]


def rel_menh(x: int, m: int) -> str:
    """Nhãn quan hệ cung x (dụng) với cung m (mệnh) theo hành cung."""
    return {"生": "生命", "克": "克命", "被生": "命生", "被克": "命克", "比和": "比和", "同宫": "同宫"}[qh_cung(x, m)]


def rel5(a: int, b: int) -> str:
    """Bảng MP-TXL tr.pdf 56: cung a đối với cung b — 生助 (a sinh b), 受制 (b khắc a), 比扶, 克制 (a khắc b), 脱泄 (b sinh a, a rút khí b).
    Cùng cung: 比扶 (cùng hành, D3)."""
    q = qh_cung(a, b)
    return {"生": "生助", "被克": "受制", "比和": "比扶", "同宫": "比扶", "克": "克制", "被生": "脱泄"}[q]


def _bac(tt, p: int, doi_tuong: str = "cung") -> str | None:
    """Bậc 旺相休囚死 theo tháng (L3M-VS-02) của cung p (hoặc sao / môn trong cung); None nếu không có trụ tháng."""
    return next((s.ten for s in tt[p] if s.doi_tuong == doi_tuong and s.quy_tac == "L3M-VS-02" and s.ghi_chu == "theo tháng"), None)


def _vs(bac: str | None) -> str | None:
    return None if bac is None else ("旺相" if bac in VUONG else "休囚")


def _mon_cung(tt, p: int, mon: str) -> str:
    """Môn – cung của môn ở cung p (L3M-SK-03): 和 / 义 / 迫 / 制 / 比和; Trung môn: rỗng."""
    return next((s.ten for s in tt[p] if s.quy_tac == "L3M-SK-03" and s.doi_tuong == f"mon:{mon}"), "")


def tim_cung(tt, yeu_to: str, nam: str | None = None, cung_phuong: int | None = None) -> tuple:
    """(cung | None, ghi chú) của một yếu tố dụng thần trên bàn."""
    ban, ts = tt.ban, tt.tham_so
    loai, _, x = yeu_to.partition(":")
    if loai == "mon":
        return next(p for p in range(1, 10) if ban[p].mon == x), "môn 明使"
    if loai == "sao":
        return next(p for p in range(1, 10) if ban[p].thien_sao == x), "sao thiên bàn"
    if loai == "can":
        return cung_can_thien(ban, x), "can thiên bàn"
    if loai == "vai":
        return tt.cung_ten[x], ""
    if loai == "cung":
        return int(x), ""
    if loai == "thai_tue":
        if nam is None:
            return None, "cần trụ năm"
        c = can_nam_thien(nam, ts)
        return cung_can_thien(ban, c), f"thái tuế {nam}: can thiên bàn {c}" + (f" (V48 {ts.V48})" if nam[0] == "甲" else "")
    if loai == "phuong":
        return cung_phuong, "" if cung_phuong else "cần cung phương người kia (cung_phuong)"
    if loai == "than":
        p = next((q for q in range(1, 10) if ban[q].thien_than == x), None)
        if p is not None:
            return p, "thần thiên bàn"
        doi = CUNG_O.get(x)
        if THAN_VANG == "o" and doi:
            p = next(q for q in range(1, 10) if ban[q].thien_than == doi)
            return p, (f"bàn không có {TEN_THAN[x]} (V21 {ts.V21}); 「因事用{TEN_THAN[x][:1] if x != '元' else '玄'}」 (MP-LD tr.pdf 6): lấy ô "
                       f"{TEN_THAN[doi]} (thần thiên bàn) cùng vị trí trong cửu thần — suy từ vị trí ô, sách không tả cách đặt cung; vế "
                       f"「午前午后之别」 cùng câu chưa lập (D2)")
        return None, f"bàn không có {TEN_THAN.get(x, x)}"
    raise ValueError(f"yếu tố dụng thần không hợp lệ: {yeu_to!r}")


# ---------------------------------------------------------------- câu riêng từng mục
def _c(ma, nhan, dt, loi, giai, bc, ky=(), gc=""):
    return CauMP(f"{ma}:{nhan}", "dung_than", dt, loi, giai, bc, tuple(ky), gc)


GIAI_REL = {"生命": "sinh mệnh: tốt (生我为吉)", "克命": "khắc mệnh: tùy việc (克我吉凶在用)", "命生": "mệnh sinh nó (bị rút khí): không mừng",
            "命克": "mệnh khắc nó: tùy việc (我克他乘问言)", "比和": "cùng hành (比和)"}
NGUYEN_TAC = "lời theo nguyên tắc chung 「总以生我而为吉」 (MP-LD tr.pdf 8, L5M-KD-03): câu mục chỉ nói 「生克决之」"


def _rel_cau(ma, nhan_dau, ten, x, m, dt, loi) -> list:
    """Câu "cung X với cung mệnh" theo nhãn REL; 同宫: ghi nhãn 比和 khi DONG_CUNG == "bi_hoa". Không có mệnh: không có câu."""
    if m is None or x is None:
        return []
    r = rel_menh(x, m)
    gc = NGUYEN_TAC
    if r == "同宫":
        if DONG_CUNG != "bi_hoa":
            return []
        r, gc = "比和", "cùng cung với mệnh: cùng hành, xét như 比和 (D3); " + gc
    return [_c(ma, f"{nhan_dau}{r}", dt, loi, f"{ten} {GIAI_REL[r]}", f"cung {ten} {x}, cung mệnh {m}: {qh_cung(x, m)}", gc=gc)]


def _cau_muc(m: MucMP, tt, cc, vt: dict, menh: int | None, gcv: dict, cx: list | None = None) -> list:
    """Câu riêng của mục m. vt: tên vai -> cung (None nếu không tìm thấy); gcv: tên vai -> ghi chú cách tìm cung; cx: danh sách
    (mã, lý do) "chưa xét" phát sinh khi tính câu (thêm vào tại chỗ)."""
    cx = [] if cx is None else cx  # (mã, lý do) "chưa xét" phát sinh khi tính câu
    ra, ma = [], m.ma
    ban = tt.ban
    if ma == "MP-QC" and menh is not None:
        g = vt["生门"]
        r = rel_menh(g, menh)
        dt = f"生门–年命 ({g}→{menh})"
        bc = f"cung 生门 {g}, cung mệnh {menh}: {qh_cung(g, menh)}"
        r1 = "比合" if r in ("比和", "同宫") and (r == "比和" or DONG_CUNG == "bi_hoa") else r
        gc = ((("cùng cung: xét như 比合 (D3); " if r == "同宫" else "") + "「比合」 là hai chữ chép thêm bên lề bản 1871 (原文旁边加)")
              if r1 == "比合" else "")
        if r1 in ("生命", "克命", "比合"):
            ra.append(_c("L5M-DT-01", r1, dt, "若生门宫生命克命（比合），其财必得", "生门 sinh / khắc / 比合 mệnh: tiền ắt được", bc, gc=gc))
        elif r1 == "命克":
            ra.append(_c("L5M-DT-01", "命克", dt, "若命宫克生门，生财反是", "mệnh khắc 生门: cầu tài ngược lại (không được)", bc,
                         gc="Người giảng (L5M-DT-02) nói ngược: 「也有财利」 — máy theo MP-LD (D4)"))
        r2 = rel5(g, menh)
        if r2 in ("生助", "比扶", "克制"):
            ra.append(_c("L5M-DT-02", "得财", dt, "生门宫生助、比扶或克制年命宫，求财必然得到", "người giảng: 生门 sinh / phù / khắc mệnh: được tiền",
                         bc, gc=gc))
        elif r2 == "受制":
            ra.append(_c("L5M-DT-02", "命克有利", dt, "年命宫克制生门宫，也有财利", "người giảng: mệnh khắc 生门 cũng có lợi",
                         bc, gc="Lệch có tên với MP-LD 「若命宫克生门，生财反是」 (D4): hiện kèm nhãn lớp người giảng"))
        elif r2 == "脱泄":
            ra.append(_c("L5M-DT-02", "损财", dt, "唯有年命宫被生门宫脱泄，必然损财", "người giảng: mệnh sinh 生门 (bị rút khí): ắt hao tiền", bc))
    elif ma == "MP-HS":
        g = vt["生门"]
        mc = _mon_cung(tt, g, "生")
        nh = {"和": "和义", "义": "和义", "迫": "迫制", "制": "迫制", "比和": "比和"}[mc]
        cach = ", ".join(_ten_cach(cc, g))
        ra.append(_c("L5M-DT-03", nh, f"生门 cung {g}", "其行市长落，只以生门宫格局吉凶迫制和义旺衰断之",
                     {"和义": "门宫和义: giá lên (theo 和义 là tốt)", "迫制": "门宫迫制: giá xuống (theo 迫制 là xấu)",
                      "比和": "môn cùng hành cung (比和): sách không nói riêng"}[nh], f"生门 ở cung {g}: {mc}; cách: {cach}",
                     gc="Không xét năm mệnh (「不必与年命参」)"))
        v = _vs(_bac(tt, g))
        if v:
            ra.append(_c("L5M-DT-03", v, f"生门 cung {g}", "其行市长落，只以生门宫格局吉凶迫制和义旺衰断之",
                         "cung 生门 vượng tướng: giá lên" if v == "旺相" else "cung 生门 hưu tù: giá xuống", f"cung {g} {_bac(tt, g)} theo tháng"))
    elif ma == "MP-GM":
        k = vt["开门"]
        ra += _rel_cau("L5M-DT-04", "", "开门", k, menh, f"开门–年命 ({k}→{menh})", "功名以开门与命宫生克盗泄决之")
    elif ma == "MP-TT":
        k, chu, khach = vt["开门"], vt["原告 (主)"], vt["被告 (客)"]
        for ten, p in (("主", chu), ("客", khach)):
            q = qh_cung(k, p)
            if q in ("生", "克"):
                ra.append(_c("L5M-DT-05", f"{q}{ten}", f"开门–{ten} ({k}→{p})", "词讼胜负则开门与官长，察其生克主客而断。盖原告为主，被告为客",
                             f"开门 (quan) {'sinh' if q == '生' else 'khắc'} {'nguyên cáo (主)' if ten == '主' else 'bị cáo (客)'}: "
                             f"{'quan về phía bên này' if q == '生' else 'bên này bất lợi'}",
                             f"cung 开门 {k} {q} cung {ten} {p}",
                             gc="开门 là quan (官长); nguyên cáo = 主 = 地乙 (MP-LD); người giảng lấy 天乙 làm nguyên cáo — lệch có tên (D1). "
                                "Chiều cát hung: sách chỉ nói 「察其生克」, máy áp nguyên tắc chung thiên 2 (生我 cát, 克我 hung)"))
    elif ma in ("MP-BN", "MP-TZ", "MP-XW"):
        s = vt["伤门"]
        doi, ma_c, ten_d, bang = {
            "MP-BN": ("六合", "L5M-DT-06", "六合 (người trốn)", BANG_BAT),
            "MP-TZ": ("天乙 (người nợ)", "L5M-DT-07", "天乙 (người nợ)", BANG_NO),
            "MP-XW": (None, "L5M-DT-08", "年命", BANG_TIM)}[ma]
        p = menh if doi is None else vt[doi]
        if p is not None:
            r = rel5(s, p)
            phat, kq = bang[r]
            ra.append(_c(ma_c, r, f"伤门–{ten_d} ({s}→{p})", f"伤门宫{r}{ten_d.split(' ')[0]}宫：{phat}，{kq}",
                         f"伤门 (bộ khoái) {r} {ten_d}: {kq}", f"hành cung {s} {qh_cung(s, p)} cung {p}",
                         gc="Bảng người giảng MP-TXL tr.pdf 56" + ("; cùng cung xét như 比扶 (D3)" if s == p else "")))
    elif ma == "MP-JZ":
        p = vt["值使 (太乙)"]
        thu = [c for c in cc[p] if c.quy_tac in ("L4M-KC-05", "L4M-KC-03", "L4M-KC-04")]
        ten = "; ".join(dict.fromkeys(f"{c.ten}" + (f" ({c.y_nghia})" if c.y_nghia else "") for c in thu)) or "không có cách 守门"
        ra.append(_c("L5M-DT-10", "守门", f"太乙 cung {p}", "占家中之吉凶，盖以守门之奇仪为定，即玉女守门、太白入门之类是之",
                     "nhà yên hay không: xem cách 守门 (can địa bàn ở cung Trực Sử)", f"cung Trực Sử {p}, địa bàn {ban[p].dia_can}: {ten}"))
    elif ma == "MP-TW":
        p = vt["六合"]
        ra.append(_c("L5M-DT-11", "方位", f"六合 cung {p}", "如走人盖向六合宫觅之，走失亦然", "người bỏ đi, đi lạc: tìm về phương cung 六合",
                     f"六合 ở cung {p} {TEN_CUNG[p]}" + (f" ({gcv['六合']})" if gcv.get("六合") else "")))
        q = vt["太阴 (nữ)"]
        ra.append(_c("L5M-DT-12", "女看太阴", f"太阴 cung {q}", "女命逃亡看太阴", "người giảng: nam xem 六合 (đồng nội), nữ xem 太阴 (chỗ kín)",
                     f"太阴 ở cung {q} {TEN_CUNG[q]}", gc="Ba cung ẩn (三隐宫): 六合 đồng nội, 太阴 chỗ kín, 九地 chỗ trũng"))
    elif ma == "MP-SS" and menh is not None:
        h = vt["休门"]
        q = qh_cung(h, menh)
        if q in ("生", "比和") or (q == "同宫" and DONG_CUNG == "bi_hoa"):
            ra.append(_c("L5M-DT-14", "吉", f"休门–年命 ({h}→{menh})", "以休门宫生扶年命宫为吉，克脱年命宫为凶", "休门 sinh / phù mệnh: tốt",
                         f"cung 休门 {h} {q} cung mệnh {menh}", gc="扶 gồm 比和" + ("; cùng cung (D3)" if q == "同宫" else "")))
        elif q in ("克", "被生"):
            ra.append(_c("L5M-DT-14", "凶", f"休门–年命 ({h}→{menh})", "以休门宫生扶年命宫为吉，克脱年命宫为凶", "休门 khắc / rút khí mệnh: xấu",
                         f"cung 休门 {h} {q} cung mệnh {menh}"))
    elif ma == "MP-HY":
        ra += _cau_hy(vt["休门"], (("男家", vt["男家 (值符)"]), ("女家", vt["女家 (地乙)"]), ("媒", vt["媒 (六合)"]), ("命", menh)))
    elif ma == "MP-BL" and menh is not None:
        d = vt["杜门"]
        q = qh_cung(d, menh)
        k = {"生": "生我", "被生": "我生", "克": "克我", "被克": "我克"}.get(q)
        if k:
            ra.append(_c("L5M-DT-16", k, f"杜门–年命 ({d}→{menh})", "大约以生我为吉，我生为凶，克我为忧，我克为虞",
                         {"生我": "杜门 sinh ta: tốt", "我生": "ta sinh 杜门: xấu", "克我": "杜门 khắc ta: lo", "我克": "ta khắc 杜门: ngại"}[k],
                         f"cung 杜门 {d} {q} cung mệnh {menh}"))
    elif ma == "MP-WS":
        for ten in ("景门", "朱雀"):
            p = vt[ten]
            if p is None:
                continue
            for c in _rel_cau("L5M-DT-17", f"{ten}:", ten, p, menh, f"{ten}–年命 ({p}→{menh})", "全在乎景门宫、朱雀宫之与年命生克旺衰决之"):
                ra.append(c)
            v = _vs(_bac(tt, p))
            if v:
                ra.append(_c("L5M-DT-17", f"{ten}:{v}", f"{ten} cung {p}", "全在乎景门宫、朱雀宫之与年命生克旺衰决之",
                             f"cung {ten} {'vượng tướng' if v == '旺相' else 'hưu tù'}", f"cung {p} {_bac(tt, p)} theo tháng"))
    elif ma == "MP-BB":
        for ten in ("天芮", "生门", "死门"):
            p = vt[ten]
            ra += _rel_cau("L5M-DT-18", f"{ten}:", ten, p, menh, f"{ten}–年命 ({p}→{menh})", "占病以病人年命宫与天芮宫，并生死二门宫格局生克参看")
        p = vt["天芮"]
        noi = (1, 8, 3, 4) if ban.cuc.don == "阳" else (9, 2, 7, 6)
        if p != 5:
            nh = "在里" if p in noi else "在表"
            ra.append(_c("L5M-DT-20", nh, f"天芮 cung {p}", "芮星在内盘，疾病在里，以奇仪推断；芮星在外盘，疾病在表，以卦宫推断",
                         "芮 ở nội bàn: bệnh ở trong (xét kỳ nghi)" if nh == "在里" else "芮 ở ngoại bàn: bệnh ở ngoài (xét quẻ cung)",
                         f"độn {ban.cuc.don}: nội bàn {noi}; 天芮 ở cung {p}", gc="Cung 5 không thuộc nội / ngoại (sách không nói)"))
    elif ma == "MP-KS":
        k = vt["惊门"]
        for c in _rel_cau("L5M-DT-21", "", "惊门", k, menh, f"惊门–年命 ({k}→{menh})", "俱观惊门宫与年命宫格局生克断之"):
            if c.nhan == "生命":
                c = CauMP("L5M-DT-21:占先", c.muc, c.doi_tuong, "惊门生我定占先", "惊门 sinh mệnh: ta chiếm tiên cơ", c.bang_chung)
            ra.append(c)
        t = ban[k].thien_than
        co_tren = {ban[q].thien_than for q in range(1, 10)}
        # lượt 5: thần vắng (V21) lấy ô thay như D2 — ô 勾陈 thay 白虎, ô 玄武 thay 朱雀
        thay = next((x for x in ("朱", "白") if x not in co_tren and THAN_VANG == "o" and CUNG_O[x] == t), None)
        x = t if t in ("朱", "白") else thay
        if x:
            ra.append(_c("L5M-DT-22", "口舌" if x == "朱" else "斗殴", f"惊门 cung {k}", "惊门值朱雀，口舌争端；惊门值白虎，打架斗殴",
                         "惊门 gặp 朱雀: tranh cãi" if x == "朱" else "惊门 gặp 白虎: đánh nhau",
                         f"thần thiên bàn ở cung 惊门 {k}: {TEN_THAN[t]}" + (f" (bàn không có {TEN_THAN[x]}, ô {TEN_THAN[t]} thay — D2)" if thay else "")))
    elif ma == "MP-AJ" and menh is not None:
        q = qh_cung(5, menh)
        if q in ("生", "克"):
            ra.append(_c("L5M-DT-23", "生我" if q == "生" else "克我", f"中五–年命 (5→{menh})", "若五宫生我，比我必属吉庆，克我不必然矣",
                         "cung 5 sinh mệnh: ắt tốt" if q == "生" else "cung 5 khắc mệnh: không hẳn tốt", f"cung 5 (Thổ) {q} cung mệnh {menh}",
                         gc="「比我」 có chú là chữ thừa (lời Án); máy không lập 比"))
    elif ma in ("MP-QZ", "MP-QM", "MP-QT"):
        ten, ma_c, loi = {"MP-QZ": ("朱雀", "L5M-DT-24", "雀噪须观朱雀临之位格局吉凶与命宫生克断之"),
                          "MP-QM": ("天禽", "L5M-DT-25", "则按天禽宫格局吉凶与主年命断之"),
                          "MP-QT": ("玄武", "L5M-DT-40", "被窃详玄武宫与命宫生克及前后可知矣")}[ma]
        p = vt[ten]
        if p is not None:
            gc = "「及前后」: sách không nói 前 / 后 tính thế nào — chưa lập" if ma == "MP-QT" else ""
            for c in _rel_cau(ma_c, "", ten, p, menh, f"{ten}–年命 ({p}→{menh})", loi):
                ra.append(c if not gc else CauMP(c.cau, c.muc, c.doi_tuong, c.loi, c.giai, c.bang_chung, c.ky, c.ghi_chu + "; " + gc))
    elif ma == "MP-LT":
        p = vt["白虎"]
        ra += _rel_cau("L5M-DT-26", "", "白虎", p, menh, f"白虎–年命 ({p}→{menh})", "欲知道吉凶，须观白虎宫与命宫生克决之")
        for ten, kia in (("玄武", "朱雀"), ("朱雀", "玄武")):
            q = vt[ten]
            if q is not None and gcv.get(ten, "").startswith("bàn không có") and q == vt[kia]:
                # lượt 5: ô thay (D2) của thần vắng chính là thần kia của mục → hai chỉ báo dồn một cung; không lấy ô thay
                if cx is not None:
                    cx.append(("L5M-DT-27", f"bàn không có {ten} (V21); ô thay trùng {kia} cùng mục — không lấy ô thay"))
                continue
            if q is not None:
                ra += _rel_cau("L5M-DT-27", f"{ten}:", ten, q, menh, f"{ten}–年命 ({q}→{menh})",
                               "以玄武宫和年命宫之间的关系，参看是否有盗贼？以朱雀宫和年命宫的关系，看路途可有口舌")
    elif ma == "MP-PF":
        p = vt["白虎"]
        ra.append(_c("L5M-DT-29", "方位", f"白虎 cung {p}", "若占风之大小，来之南北，亦概详此耳", "gió từ phương cung 白虎",
                     f"白虎 ở cung {p} {TEN_CUNG[p]}"))
        for ten, b in (("白虎", _bac(tt, p)), ("天辅", _bac(tt, vt["天辅"], "sao:辅"))):
            v = _vs(b)
            if v:
                ra.append(_c("L5M-DT-30", f"{ten}:{v}", f"{ten} cung {p if ten == '白虎' else vt['天辅']}",
                             "兼顾白虎宫与辅星的旺衰推断风之大小", f"{ten} {'vượng: gió lớn' if v == '旺相' else 'suy: gió nhỏ'}",
                             f"{ten}: {b} theo tháng", gc="Vượng = lớn, suy = nhỏ: suy diễn từ 「旺则多，衰则寡」 (tr.pdf 13)"))
    elif ma == "MP-JY":
        chu, khach = vt["卖家 (主, 地乙)"], vt["买家 (客, 天乙)"]
        q = qh_cung(chu, khach)
        if q in ("生", "被生", "克", "被克"):
            nh = "相生" if q in ("生", "被生") else "相克"
            ra.append(_c("L5M-DT-31", nh, f"主–客 ({chu}→{khach})", "交易以出货者为主，纳货者为客，以值使为中人，两家生克定成败",
                         "bên bán (主) – bên mua (客) tương sinh: dễ thành" if nh == "相生" else "bên bán – bên mua tương khắc: khó thành",
                         f"cung bán {chu} {q} cung mua {khach}; trung nhân (太乙) cung {vt['中人 (太乙)']}",
                         gc="Thành / bại theo 「相生者喜，相尅者憂」 (L5M-CK-02)"))
    elif ma == "MP-MS":
        for ten in ("时干", "天乙", "太乙", "地乙"):
            p = tt.cung_ten[ten]
            ra += _rel_cau("L5M-DT-32", f"{ten}:", ten, p, menh, f"{ten}–年命 ({p}→{menh})", "谋事以命宫为主，与时干三乙四宫生克详之")
    elif ma == "MP-BY":
        for ten in ("天蓬", "壬", "癸"):
            p = vt[ten]
            v = _vs(_bac(tt, p))
            if v:
                ra.append(_c("L5M-DT-33", f"{ten}:{v}", f"{ten} cung {p}", "则察天篷壬癸所落之宫旺衰断矣",
                             f"cung {ten} {'vượng: dễ mưa' if v == '旺相' else 'suy: ít mưa'}", f"cung {p} {_bac(tt, p)} theo tháng",
                             gc="Vượng = mưa, suy = ít: theo 「旺则多，衰则寡」 (tr.pdf 13)"))
    elif ma == "MP-WQ":
        p = vt["天英"]
        d = ban[p].dia_can
        ra.append(_c("L5M-DT-34", "晴日", f"天英 cung {p}", "须看天英之下所值何干。即逢地盘壬字，则壬日晴之类是矣",
                     f"nắng vào ngày {d} (can địa bàn dưới 天英)", f"天英 ở cung {p}, địa bàn {d}", ky=(d,)))
        for ten in ("丙", "丁"):
            q = vt[ten]
            v = _vs(_bac(tt, q))
            if v:
                ra.append(_c("L5M-DT-36", f"{ten}:{v}", f"{ten} cung {q}", "以天盘丙丁落宫之旺衰推断",
                             f"cung {ten} {'vượng: nắng' if v == '旺相' else 'suy: ít nắng'}", f"cung {q} {_bac(tt, q)} theo tháng"))
    elif ma == "MP-TH":
        r, y = vt["天任"], vt["太岁"]
        if y is not None:
            q = qh_cung(y, r)
            k = {"生": "岁生任", "克": "岁克任", "被生": "任生岁", "被克": "任克岁", "比和": "比和", "同宫": "比和"}[q]
            ra.append(_c("L5M-DT-37", k, f"太岁–天任 ({y}→{r})", "须察天任一宫吉凶与太岁宫生克决之", f"thái tuế – 天任: {k}",
                         f"cung thái tuế {y} {q} cung 天任 {r}; cách cung 天任: {', '.join(_ten_cach(cc, r))}"))
            if q in ("生", "比和", "同宫"):
                ra.append(_c("L5M-DT-38", "丰美", f"太岁–天任 ({y}→{r})", "若是太岁宫生扶任星宫，则收成丰美", "thái tuế sinh / phù 天任: được mùa",
                             f"cung {y} {q} cung {r}"))
            elif q in ("克", "被生"):
                ra.append(_c("L5M-DT-38", "不佳", f"太岁–天任 ({y}→{r})", "若是太岁宫克脱任星宫，则收成不佳", "thái tuế khắc / bị 天任 rút khí: mất mùa",
                             f"cung {y} {q} cung {r}", gc="克脱 = thái tuế khắc 天任, hoặc thái tuế sinh 天任 (bị rút khí)"))
            if menh is not None:
                a, b = qh_cung(y, menh), qh_cung(r, menh)
                tot = lambda q2: q2 in ("生", "比和", "同宫")  # noqa: E731
                xau = lambda q2: q2 in ("克", "被生")  # noqa: E731
                if tot(a) and tot(b):
                    ra.append(_c("L5M-DT-39", "美", f"太岁 + 天任 – 年命", "以太岁宫、任星宫共同生扶年命宫为美", "người hỏi được mùa",
                                 f"thái tuế {y} {a} mệnh {menh}; 天任 {r} {b} mệnh"))
                elif xau(a) and xau(b):
                    ra.append(_c("L5M-DT-39", "凶", f"太岁 + 天任 – 年命", "以太岁宫、任星宫共同克脱年命宫为凶", "người hỏi mất mùa",
                                 f"thái tuế {y} {a} mệnh {menh}; 天任 {r} {b} mệnh"))
    elif ma == "MP-DF":
        g = vt["天盘庚"]
        for s in tt[g]:
            if s.doi_tuong == "can:庚" and s.ten in ("入墓", "空"):
                ra.append(_c("L5M-DT-41", "入墓" if s.ten == "入墓" else "空亡", f"天盘庚 cung {g}", "盗贼虚实去来，皆以天盘六庚入墓空亡断焉",
                             f"庚 (giặc) {s.ten}: xét giặc thật hư, đến đi", f"庚 thiên bàn ở cung {g}: {s.ten} ({s.ghi_chu})",
                             gc="Sách không nói 墓 / 空 ứng thật hay hư"))
        if any(s.ten == "空" and s.doi_tuong == "cung" for s in tt[g]) and not any(c.cau == "L5M-DT-41:空亡" for c in ra):
            ra.append(_c("L5M-DT-41", "空亡", f"天盘庚 cung {g}", "盗贼虚实去来，皆以天盘六庚入墓空亡断焉", "cung 庚 (giặc) tuần không",
                         f"cung {g} tuần không", gc="Sách không nói 墓 / 空 ứng thật hay hư"))
        b = vt["天盘丙"]
        cung_cap = [(p, nh) for p, d, nh in ((g, "丙", "定来"), (b, "庚", "不来")) if ban[p].dia_can == d]
        for p, nh in cung_cap:
            ra.append(_c("L5M-DT-28", nh, f"cung {p}", "若是同宫，天盘丙加地盘庚，盗匪不来。天盘庚加地盘丙，盗匪定来",
                         "天庚加地丙: giặc ắt đến" if nh == "定来" else "天丙加地庚: giặc không đến",
                         f"cung {p}: thiên {ban[p].thien_can} / địa {ban[p].dia_can}"))
        if not cung_cap:
            q = qh_cung(b, g)
            if q in ("克", "被克"):
                nh = "不来" if q == "克" else "定来"
                ra.append(_c("L5M-DT-28", nh, f"丙–庚 ({b}→{g})", "若是不同宫，则天盘丙奇克制天盘庚仪，盗匪不来。天盘庚仪克制天盘丙奇，盗匪定来",
                             "cung 丙 khắc cung 庚: giặc không đến" if nh == "不来" else "cung 庚 khắc cung 丙: giặc ắt đến",
                             f"cung 丙 {b} {q} cung 庚 {g}", gc="Khắc theo hành cung (D5): theo hành can thì 丙 luôn khắc 庚"))
    elif ma == "MP-GC":
        k = vt["开门"]
        if k in (3, 5, 7):
            ra.append(_c("L5M-DT-42", "破城", f"开门 cung {k}", "攻城下寨要决，开门临中五三七之宫断之", "开门 vào cung 3 / 5 / 7: dấu hiệu phá được thành",
                         f"开门 ở cung {k}"))
    elif ma == "MP-ZZ":
        ta = (("天禽", vt["天禽 (主帅 ta)"]), ("丙", vt["丙 (大将 ta)"]))
        dich = (("天蓬", vt["天蓬 (主帅 địch)"]), ("庚", vt["庚 (大将 địch)"]))
        for a, p in ta:
            for b, q in dich:
                r = qh_cung(p, q)
                if r in ("克", "被克"):
                    nh = "我克敌" if r == "克" else "敌克我"
                    ra.append(_c("L5M-DT-44", nh, f"{a}–{b} ({p}→{q})", "以我方落宫克制敌方落宫为吉，以敌方落宫克我方落宫为凶",
                                 f"{a} (ta) {'khắc' if r == '克' else 'bị khắc bởi'} {b} (địch): {'tốt' if r == '克' else 'xấu'}",
                                 f"cung {a} {p} {r} cung {b} {q}"))
    elif ma == "MP-GY":
        y = vt["太岁"]
        if y is not None:
            for ten in ("时干", "天乙", "太乙", "地乙"):
                p = tt.cung_ten[ten]
                if p == y:
                    continue
                q = qh_cung(y, p)
                for k in ("生", "克"):
                    if q in (k, "被" + k):
                        ra.append(_c("L5M-DT-45", f"{ten}:{k}", f"太岁–{ten} ({y}→{p})", "再以时干、太乙、天乙、地乙四宫生克冲合以参之",
                                     f"thái tuế – {ten}: {q}", f"hành cung {y} {q} cung {p}"))
                qh = tt.quan_he(y, p)
                for k, ten_l3 in (("合", "合"), ("冲", "冲")):
                    ds = [x for x in qh if x.ten == ten_l3 and x.lop in ("thien-thien", "dia-dia", "thien-dia", "dia-thien")]
                    if ds:
                        ra.append(_c("L5M-DT-45", f"{ten}:{k}", f"太岁–{ten} ({y}→{p})", "再以时干、太乙、天乙、地乙四宫生克冲合以参之",
                                     f"can thái tuế – {ten}: {k}", "; ".join(f"{x.lop} {x.chi_tiet}" for x in ds)))
    elif ma == "MP-LR":
        p = vt["phương người kia"]
        if p is not None and menh is not None and p != menh:
            q = qh_cung(p, menh)
            if q in ("生", "被生"):
                nh = "方生命" if q == "生" else "命生方"
                cach = _ten_cach(cc, p)
                mon = ban[p].mon
                mc = _mon_cung(tt, p, mon)
                tien = cc.co(p, "进茹")
                # H4 (lượt 5): 进茹, 和义 của chú gốc là cờ bổ trợ (không bắt buộc); chiều mệnh sinh phương kèm 「他来脱我终非喜」
                co = (f"进茹 {'có' if tien else 'không'}; môn – cung {mon or '中'} {mc or '—'}"
                      f"{' (和义)' if mc in ('和', '义') else ''}")
                ra.append(_c("L5M-DT-48", nh, f"phương–年命 ({p}→{menh})", "与命相生必至然。…其方与命宫相生及格局进茹，我和义财必然至矣",
                             "phương người kia sinh mệnh (tương sinh): người ắt đến (câu ca); chú gốc thêm 格局进茹, 我和义 thì 财 ắt đến"
                             if nh == "方生命" else
                             "mệnh sinh phương người kia (tương sinh): người đến nhưng hao ta — 「他来脱我终非喜」 (thiên 2)",
                             f"cung {p} {q} cung mệnh {menh}; cách: {', '.join(cach)}; cờ chú gốc: {co}",
                             gc="「相生」 đọc hai chiều (D7); 进茹 / 和义 là cờ bổ trợ (H4)" +
                                ("; người giảng chỉ nhận chiều phương sinh mệnh" if nh == "命生方" else "")))
                if q == "生" and mc in ("和", "义") and not tien:
                    cx.append(("L5M-DT-49", "phương sinh mệnh, môn – cung 和义 nhưng không có 进茹: 「进茹格、机铃格乃进神」 — 机铃格 máy chưa có "
                               "(chưa thấy định nghĩa trong nguồn đã chép), không kết luận (D7)"))
                if q == "生" and mc in ("和", "义") and tien:
                    ra.append(_c("L5M-DT-49", "必来", f"phương–年命 ({p}→{menh})", "若是行人所在方位生助年命宫，且门宫和义、进茹格、机铃格乃进神，行人必然来",
                                 "người giảng: phương sinh mệnh, môn – cung 和义, có 进茹: người ắt đến", f"cung {p}: {mon} {mc}; 进茹",
                                 gc="「机铃格」 máy chưa có (chưa thấy định nghĩa ở MP-LD / MP-TXL đã chép); chỉ xét 和义 + 进茹"))
    return ra


def _cau_hy(h: int, ds, gc_them: str = "") -> list:
    """Câu L5M-DT-13 (婚姻): cửa Hưu (hỷ thần, cung h) với từng (tên, cung) — sinh / khắc / rút khí / bị khắc; cùng cung với 休门
    hoặc không có cung: bỏ qua."""
    ra = []
    for ten, p in ds:
        if p is None or p == h:
            continue
        q = qh_cung(h, p)
        k = {"生": "生", "克": "克", "被生": "泄", "被克": "受制"}.get(q)
        if k:
            ra.append(_c("L5M-DT-13", f"{k}{ten}", f"休门–{ten} ({h}→{p})", "总以休门为主决之",
                         f"休门 (hỷ thần) {dict(生='sinh', 克='khắc', 泄='rút khí', 受制='bị khắc bởi')[k]} {ten}",
                         f"cung 休门 {h} {q} cung {ten} {p}", gc=gc_them + "Sách không nói sinh / khắc nào là cát: " + NGUYEN_TAC))
    return ra


TEN_HAI_BEN = {"男命": "bên nam", "女命": "bên nữ"}
GC_HAI_BEN = ("Năm sinh bên nam / bên nữ do người dùng nhập: 「男命为男，女命为女，验其生克及醇疵，总以休门为主决之可耳」 (MP-LD tr.pdf 11; "
              "bước 4 (3a)) — xét cửa Hưu với cung năm sinh từng bên như với nhà trai / nhà gái. ")


def hai_ben_hy(tt, nam_sinh_nam: str | None, nam_sinh_nu: str | None) -> tuple:
    """ViTriDung của năm sinh bên nam / bên nữ đã nhập: cung can năm sinh trên thiên bàn (năm Giáp theo V48, như 年命)."""
    ra = []
    for ten, ns in (("男命", nam_sinh_nam), ("女命", nam_sinh_nu)):
        if ns:
            c = can_nam_thien(ns, tt.tham_so)
            ra.append(ViTriDung(ten, f"nam_sinh:{ns}", cung_can_thien(tt.ban, c),
                                ghi_chu=f"năm sinh {TEN_HAI_BEN[ten]} {ns}: can thiên bàn {c}"
                                        + (f" (V48 {tt.tham_so.V48})" if ns[0] == "甲" else "")))
    return tuple(ra)


# Bảng MP-TXL tr.pdf 56 (chép từ OCR đã soát ảnh): quan hệ -> (发微, 结果)
BANG_BAT = {"生助": ("徇私舞弊", "缉拿无果"), "受制": ("无能为力", "缉拿无果"), "比扶": ("沆瀣一气", "缉拿无果"),
            "克制": ("霹雳手段", "缉拿归案"), "脱泄": ("招安纳降", "缉拿归案")}
BANG_NO = {"生助": ("赔了夫人又折兵", "讨债无果"), "受制": ("铁公鸡一毛不拔", "讨债无果"), "比扶": ("友好协商谋良策", "另谋他法"),
           "克制": ("不达目的不罢休", "讨债得利"), "脱泄": ("缴械投降主动还", "讨债得利")}
BANG_TIM = {"生助": ("尽力寻找", "寻物有果"), "受制": ("被迫效力", "寻物有果"), "比扶": ("相得益彰", "寻物有果"),
            "克制": ("推诿懈怠", "寻物无果"), "脱泄": ("吃拿卡要", "寻物无果")}


def _chung(tt, p: int, ten: str) -> list:
    """应期 (L5M-DT-46) và 数目 (L5M-DT-47) của cung dụng chính."""
    o = tt.ban[p]
    t, d = o.thien_can, o.dia_can
    ra = [_c("L5M-DT-46", "应期", f"{ten} cung {p}", "应期须看用神之下所值奇仪是之", f"ứng kỳ: ngày (giờ…) mang can {d} (can địa bàn dưới dụng thần)",
             f"cung {p} địa bàn {d}", ky=(d,))]
    so = lambda c: f"{c} ({HANH_CAN[c]} {'/'.join(map(str, SO_HANH[HANH_CAN[c]]))}; Án: {SO_AN[c]})"  # noqa: E731
    bac = _bac(tt, p)
    ra.append(_c("L5M-DT-47", "数目", f"{ten} cung {p}", "数目多寡尽在五行，旺则多，衰则寡",
                 "số lượng theo hành của can thiên / địa (cộng hai can hoặc lấy một, tùy vượng suy)",
                 f"thiên {so(t)}, địa {so(d)}; tổng theo Án {SO_AN[t] + SO_AN[d]}" + (f"; cung {bac} theo tháng ({'nhiều' if bac in VUONG else 'ít'})"
                                                                                        if bac else ""),
                 gc="Số theo âm dương (lời Án: can dương số lẻ, can âm số chẵn), khớp ví dụ chú gốc 「癸六数，丁二数，共八数」; người giảng "
                    "「要么用天地盘两干相加之和数，要么单选其一」: máy in số của từng can, cả hai số của hành và tổng, không chọn một (D6)"))
    return ra


# ---------------------------------------------------------------- lối vào
def luan_doan_muc(cc: CachCucMP, muc: str, nam: str | None = None, cung_phuong: int | None = None,
                  tiet_khi: str | None = None, nam_sinh_nam: str | None = None, nam_sinh_nu: str | None = None) -> LuanDoanMucMP:
    """Dụng thần theo việc Minh Pháp. cc: kết quả `l4_minh_phap.cach_cuc` (năm mệnh lấy từ trạng thái L3); muc: mã mục (MUC); nam: can
    chi trụ năm (thái tuế, 年太岁); cung_phuong: cung phương người kia (mục 来人); tiet_khi: tên tiết khí của bàn (vd "立春"; câu 雜事 Xu
    Yếu 行市, 病 cần tám bậc 旺相胎沒死四休廢 theo 八節 — không có thì báo "chưa xét"); nam_sinh_nam, nam_sinh_nu: can chi năm sinh
    bên nam / bên nữ (chỉ mục MP-HY, bước 4 (3a); không nhập thì như trước)."""
    if not isinstance(cc, CachCucMP):
        loai = type(cc).__name__
        raise ToHopCam("C7" if loai in ("CachCucBan", "CachCucBanDB", "LuanDoan", "LuanDoanDB") else "C6",
                       f"L5 Minh Pháp chỉ nhận cách cục L4 Minh Pháp (CachCucMP), không nhận {loai}: không ghép kết luận hai hệ")
    m = ten_muc(muc)
    if cung_phuong is not None and (type(cung_phuong) is not int or cung_phuong not in range(1, 10)):
        raise ValueError(f"cung_phuong phải là số cung 1…9, nhận {cung_phuong!r}")
    if tiet_khi is not None and tiet_khi not in TEN_TIET:
        raise ValueError(f"tiet_khi phải là tên một trong 24 tiết khí ({', '.join(TEN_TIET)}), nhận {tiet_khi!r}")
    kiem_nam_sinh(m.ma, nam_sinh_nam, nam_sinh_nu)
    tt = cc.trang_thai
    vt, dung = {}, []
    for ten, yt in m.dung:
        p, gc = tim_cung(tt, yt, nam, cung_phuong)
        vt[ten] = p
        dung.append(ViTriDung(ten, yt, p, _ten_cach(cc, p) if p else (), gc))
    chinh = dung[0]
    khung = luan_doan(cc, nam, chinh.cung, f"{m.ten} — {chinh.vai}")
    menh = tt.cung_ten.get("年命")
    chua_xet, canh_bao = [], []
    if m.ma == "MP-LR" and cung_phuong is None:
        chua_xet.append(("L5M-DT-48", "cần cung phương người kia (cung_phuong)"))
    if menh is None:
        chua_xet += [(x, "cần năm sinh người hỏi (nien_menh)") for x in m.cau if x in CAN_MENH]
    cau = _cau_muc(m, tt, cc, vt, menh, {v.vai: v.ghi_chu for v in dung}, chua_xet)
    hai = hai_ben_hy(tt, nam_sinh_nam, nam_sinh_nu) if m.ma in MUC_HON_NHAN else ()
    if hai:   # bước 4 (3a): cửa Hưu với năm sinh từng bên đã nhập; chỉ một bên thì không suy thay bên kia
        hai = tuple(replace(v, cach=_ten_cach(cc, v.cung)) for v in hai)
        cau += _cau_hy(vt["休门"], ((v.vai, v.cung) for v in hai), GC_HAI_BEN)
        for v in hai:
            if v.cung == vt["休门"]:   # như nhà trai / nhà gái: cùng cung cửa Hưu thì không có câu (sách không có lời riêng)
                canh_bao.append(f"Năm sinh {TEN_HAI_BEN[v.vai]} cùng cung cửa Hưu (cung {v.cung}): sách chỉ nói xét sinh khắc, không có "
                                "lời cho cùng cung — không xét")
        if len(hai) == 1:
            co = TEN_HAI_BEN[hai[0].vai]
            canh_bao.append(f"Mới có năm sinh {co}; chưa có năm sinh {'bên nữ' if co == 'bên nam' else 'bên nam'} nên chưa so hai "
                            "bên (MP-LD tr.pdf 11 「男命为男，女命为女」)")
    cau += cau_tap_su(m.ma, tt, vt, menh, tiet_khi, chua_xet)
    canh_bao += canh_bao_tap_su(m.ma, cau)
    if chinh.cung is not None:
        cau += _chung(tt, chinh.cung, chinh.vai)
    for v in dung:
        if v.ghi_chu.startswith("bàn không có") and "D2" in v.ghi_chu:
            canh_bao.append(f"{v.vai}: {v.ghi_chu}")
    if menh is not None:
        trung = [v.vai for v in dung if v.cung == menh]
        if trung:
            canh_bao.append(f"{', '.join(trung)} cùng cung năm mệnh ({menh}): câu có lời cho 比 xét như 比和 (D3); câu chỉ có lời sinh / khắc "
                            "không áp — sách không có lời riêng cho cùng cung")
    if m.ma == "MP-TT":
        canh_bao.append("Nguyên cáo = 主 = 地乙, bị cáo = 客 = 天乙 (MP-LD 「原告为主，被告为客」); người giảng MP-TXL tr.pdf 55 lấy 天乙 làm nguyên "
                        "cáo, 地乙 làm bị cáo — biết năm mệnh hai bên thì xét 开门 với hai năm mệnh (D1)")
    if m.ma == "MP-JY":
        canh_bao.append("Mục 交易 xét cặp 主 (地乙, bên bán) – 客 (天乙, bên mua) và 太乙 (trung nhân); 「谋事成败验三传」: 三傳 chưa hỗ trợ")
    if m.ma in ("MP-TH", "MP-GY") and vt.get("太岁") is None:
        chua_xet.append(("L5M-DT-37" if m.ma == "MP-TH" else "L5M-DT-45", "cần trụ năm (thái tuế)"))
    chua = tuple((k, v) for k, v in CHUA_HO_TRO.items() if m.ma in CHUA_MUC[k])
    if m.ma in ("MP-JY", "MP-TH", "MP-GY"):
        chua += (("L5M-TT-01", "三傳 (「验三传」, 「三传亦共参」): chờ lượt 0b"),)
    return LuanDoanMucMP(m.ma, m.ten, m.ten_viet, tuple(dung), tuple(cau), chua, tuple(chua_xet), tuple(canh_bao), khung,
                         hai_ben=hai)

# -*- coding: utf-8 -*-
"""L5 Minh Pháp — khung luận đoán (lượt L5a, 06/12/2026): 三乙四宫, thời can trị sao / thần / môn, chủ – khách, quan hệ hai cung,
連 / 屬 / 間 / 關, 年月日時 四干 với 年命, 六親 với 年命, 旺衰 của cung mệnh / dụng, ứng kỳ theo Xu Yếu.

Quy tắc: các dòng `L5M-…` của quy-tac/quy_tac_L5.csv (sinh bằng cong_cu/lap_bang_quy_tac_l5_minh_phap.py). Nguồn:
- Kỳ Môn Minh Pháp (MP-LD) thiên 2 開端 tr.pdf 7–10 (sách chủ đạo; nguyên văn 1871).
- Kỳ Môn Xu Yếu quyển thượng (XY-T): thiên 1 tr.pdf 21–23 (主客), 4 冲合, 7 生尅 (連 / 屬 / 間 / 關), 8 旺衰, 9 期應 — cùng tác giả
  龍伏山人, phần MP-LD không có (kế hoạch P2).
- Bài giảng MP-TXL 2024 (lớp người giảng): bảng 时干值九门 theo 和义 / 迫制 (tr.pdf 53), 发端宫 khi không có dụng thần (tr.pdf 45).

Cách dùng: `luan_doan(cc, nam, cung_dung, ten_dung)` nhận kết quả L4 Minh Pháp (`l4_minh_phap.cach_cuc`), trụ năm (cho 年太岁), cung
dụng thần do người gọi đưa vào (L5b sẽ chọn theo việc). Không có cung dụng thì cung can giờ thiên bàn làm 发端宫 (MP-TXL tr.pdf 45
「若是没有讲出来自己的来意，就找时干宫」).

Quan hệ giữa hai cung: hành của hai cung (tầng 1, L3M-SK-04), như ví dụ người giảng MP-TXL tr.pdf 46 (「中宫为土，时干宫为坎水，土克水，所以
年命宫克制时干宫」); hai cung trùng nhau thì không xét sinh khắc (同宫). Quan hệ can minh / ám lấy nguyên từ L3 (`quan_he_hai_cung`).
Lớp ám (QUYET_DINH lượt L5a G7): bàn 鸣法 dùng ám can chi địa bàn MP-LD (L2-YT-13, 10 can chi, `trang_thai.am`); bàn 括囊 dùng ám địa
括囊 (9 can chi = ám MP-LD bỏ mục 癸); ám thiên, ám nhân của 括囊 không dùng; không trộn lớp trong một câu (QUYET_DINH L4b F7).
Chỗ sách không nói rõ (G1–G10): bao-cao/kiem-toan-ai/2026-12-06-l5a-minh-phap/QUYET_DINH.md.

L5 không cộng cát hung, không kết luận thành / bại tổng: mỗi câu là một câu sách áp được, kèm bằng chứng trên bàn.
Chặn C2 / C6: chỉ nhận CachCucMP (trạng thái L3 Minh Pháp đã chặn cấu hình); C7: không nhận kết quả Phi Bàn CQ hay Dương Bàn.
"""
from dataclasses import dataclass, replace

from .co_so import (CAN, CHI_TUAN_THU, HANH_CAN, HANH_CUNG, KHAC, LUC_THAP, NGU_HOP, SINH, TAM_HOP, XUNG_CAN, XUNG_CHI)
from .l3_duong_ban import vuong_suy_thang
from .l3_minh_phap import CHI_MO_CUNG, can_nam_thien, can_tru_thien, cung_can_thien, quan_he_hanh
from .l4_minh_phap import CachCucMP
from .loi import ToHopCam
from .nguon_quy_tac import NGUON_QUY_TAC

LOP = {"MP-LD": "sách chủ đạo MP-LD", "XY-T": "Xu Yếu (XY-T, cùng tác giả)", "XY-H": "Xu Yếu (XY-H, cùng tác giả)", "MP-TXL": "người giảng MP-TXL 2024"}
VAI = ("时干", "天乙", "太乙", "地乙", "年命", "用神")
Y_NGHIA_VAI = {  # MP-LD tr.pdf 7–8 (lời chú gốc) và MP-TXL tr.pdf 45 (bảng 三乙)
    "时干": "thời can thiên bàn: chủ tể của quẻ (时干乃是主宰神); cách cục cung này định cát hung, tiến lui",
    "天乙": "Trực Phù thiên bàn: ứng đầu việc (主事之初应); là khách (天乙名…为客基)",
    "太乙": "Trực Sử nhân bàn: ứng giữa việc và tốt xấu trong nhà (主事之中应，并家内之妍媸); là trung nhân",
    "地乙": "Trực Phù địa bàn (cung tuần thủ): ứng cuối việc (主事之末应); là chủ (地乙是主司)",
    "年命": "cung can năm sinh trên thiên bàn (甲年 lấy nghi tuần thủ, 「天盘戊字宫，甲年生人亦然」)",
    "用神": "cung dụng thần do người gọi chọn (MP-LD thiên 3; L5b)",
}

# ---------------------------------------------------------------- lời từng câu (khóa "mã:nhãn" -> (nguyên văn trích, ý ngắn))
SAO_LOI = {  # MP-LD tr.pdf 9–10 「以上九星值时之应，以主天时之事」
    "蓬": ("时值天蓬毋问情，盗贼蜂起喜筑城", "trộm cướp nổi, nên giữ thành"),
    "芮": ("天芮多主奸臣起，雾漫天昏乐埋兵", "kẻ gian nổi, trời mù, lợi phục binh"),
    "冲": ("雷霆震动天冲位，投武雪冤有权衡", "sấm động, theo võ rửa oan"),
    "辅": ("访道兴师与修造，辅星所主巽风鸣", "tìm thầy học đạo, khởi binh, tu tạo; có gió"),
    "禽": ("祭祀天皇与埋葬，天禽战胜任纵横", "tế tự, an táng; đánh thì thắng"),
    "心": ("书符合药求神圣，雪霰飘来心有声", "viết bùa, hợp thuốc, cầu thần; có tuyết"),
    "柱": ("如或天阴小雨泽，阴谋固守柱边营", "trời âm mưa nhỏ; mưu kín, cố thủ"),
    "任": ("云生气施逢天任，谒鬼禳神此处精", "mây lên; cúng giải, cầu thần"),
    "英": ("举火问晴兼献计，亢旱推之在天英", "nắng ráo, hạn; dùng lửa, hiến kế"),
}
THAN_LOI = {  # MP-LD tr.pdf 10 「此是九神用运歌」, 「九神专司地理，故兵家主之」
    "天": ("九天时值好扬兵", "nên dương binh, phô trương"),
    "地": ("九地潜藏可立营", "nên ẩn nấp, lập doanh trại"),
    "阴": ("伏兵且审太阴地", "phục binh"),
    "合": ("六合交来利埋名", "lợi giấu tên"),
    "朱": ("朱雀之时要调说", "nên dàn xếp, thuyết phục"),
    "蛇": ("火攻螣蛇喜怪魔", "hỏa công; việc quái dị"),
    "勾": ("勾陈决定遣人捕", "sai người bắt"),
    "白": ("白虎交锋死斗戈", "giao tranh tử chiến"),
    "元": ("玄武逢之劫寨去", "đánh úp doanh trại"),
    "常": ("太常以酒迷娄罗", "dùng rượu tiệc làm mê đối phương"),
    "符": ("值符最贵招安好", "tôn quý nhất, nên chiêu an"),
}
MON_LOI = {  # MP-LD tr.pdf 10 「八门主人事克应，乘之时干」
    "开": ("时干值开辨宫合，求名应试定甲科", "cầu danh, thi cử đỗ cao"),
    "休": ("休为喜乐和美事", "việc vui vẻ hòa đẹp"),
    "生": ("生生耘耘并医瘥", "sinh sôi, cày cấy, chữa bệnh khỏi"),
    "伤": ("伤宜捕猎兼讨债", "săn bắt, đòi nợ"),
    "杜": ("杜好藏形与邀遮", "ẩn hình, chặn đường"),
    "景": ("破军投书须验景", "phá trận, đưa thư"),
    "死": ("行刑吊死孝堂过", "hành hình, viếng tang"),
    "惊": ("惊能擒讼行欺诈", "bắt bớ, kiện tụng, lừa dối"),
    "中": ("中五无门宜守窝", "không môn: nên giữ chỗ"),
}
MON_TXL = {  # MP-TXL tr.pdf 53 「时干值九门衍象便览表」: (和义格, 迫制格); 中门 = 黄门
    "休": ("婚姻契约，财利和美", "隐私淫乱，赌博亏损"), "死": ("奔丧超度，土地田产", "孝丧哀愁，刑罚凶险"),
    "伤": ("捕捉讨债，冲锋陷阵", "伤财惹气，凶灾横祸"), "杜": ("躲避潜逃，修文养德", "固守潜居，不可妄动"),
    "中": ("安常守旧，灾难散尽", "困顿邀屈，无计可施"), "开": ("功名利禄，经营店铺", "官灾横祸，泄密开刀"),
    "惊": ("是非争端，虚惊一场", "口舌相缠，惊慌失措"), "生": ("生意财利，稼穑产育", "破财耗损，疾病痛苦"),
    "景": ("文书音讯，礼聘喜美", "功名不遂，文书之忧"),
}
TRU_LOI = {  # MP-LD tr.pdf 8: 四干 với 年命 (câu ca cho 年克, 月克, 日生, 时生; lời chú 「皆察此四干之宫」 cho mọi trụ)
    "nam": ("年", "trong năm"), "thang": ("月", "trong tháng"), "ngay": ("日", "trong ngày"), "gio": ("时", "trong giờ")}
TA_TEN = {"天乙": "初 (đầu việc)", "太乙": "中 (giữa việc)", "地乙": "末 (cuối việc)"}

# Mọi câu có thể có (khóa đo câu chết): mã -> nhãn
CAU = {
    "L5M-KD-01": ("liệt kê",),
    "L5M-KD-02": ("生", "克", "脱", "我克"),
    "L5M-KD-03": ("生我", "克我", "我克", "我生"),
    "L5M-KD-04": tuple(SAO_LOI),
    "L5M-KD-05": tuple(THAN_LOI),
    "L5M-KD-06": tuple(MON_LOI),
    # Trung môn không có hành (L3M-NH-01), không có môn – cung: chỉ có nhãn "cả hai"
    "L5M-KD-07": tuple(f"{m}:{k}" for m in MON_TXL for k in (("cả hai",) if m == "中" else ("和义", "迫制", "cả hai"))),
    "L5M-TA-01": ("生命", "克命", "生用", "克用"),
    "L5M-CK-01": ("định vai",),
    "L5M-CK-02": ("生", "克"),
    "L5M-CK-03": ("生主", "生客", "生中", "同受生"),
    "L5M-CK-04": ("客", "主"),
    "L5M-CK-05": ("皆克", "主克", "客克"),
    "L5M-CK-06": ("太乙克",),
    "L5M-CK-07": ("生", "克盗"),
    "L5M-CK-08": ("主生客", "主克客"),
    "L5M-CK-09": ("盗客", "泄主"),
    "L5M-QH-01": ("互克",), "L5M-QH-02": ("协生",), "L5M-QH-03": ("俱比",), "L5M-QH-04": ("同宫",),
    "L5M-QH-05": ("结合",), "L5M-QH-06": ("交冲",), "L5M-QH-07": ("暗合",),
    "L5M-QH-09": ("明成暗败",), "L5M-QH-10": ("明败暗成",), "L5M-QH-11": ("纯善", "纯恶"),
    "L5M-QH-12": ("相冲", "相合"),
    "L5M-QH-08": ("暗冲", "暗冲未驳"),
    "L5M-QH-13": ("生中带克",), "L5M-QH-14": ("冲中带合", "合中夹冲", "冲合相兼"),
    "L5M-LK-01": ("连",), "L5M-LK-02": ("属",), "L5M-LK-03": ("间",), "L5M-LK-04": ("关",),
    "L5M-LT-01": ("六亲",),
    "L5M-VS-01": ("旺相", "休囚", "月衰日旺"),
    "L5M-VS-02": ("真旺", "真衰", "假旺", "假衰"),
    "L5M-VS-03": ("衰空墓", "旺空墓"),
    "L5M-UK-01": ("近", "远"),
    "L5M-UK-02": ("墓", "合", "空"),
    "L5M-UK-03": ("祸来", "祥去"),
    "L5M-UK-04": ("击刑",),
    "L5M-UK-05": ("动合", "静冲", "冲开合", "合住冲"),
    "L5M-UK-06": ("虚一待用",),
}
CHUA_HO_TRO = {  # mã -> lý do (dòng bảng ghi trạng thái "Chưa đủ chữ")
    "L5M-UK-07": "「以暗干支自旬首數至本年太歲宮」 (XY-T tr.pdf 84–86): sách không nói đếm từ cung nào, theo chiều nào khi can chi năm / "
                 "tháng / ngày không thuộc tuần giờ (ám can chi MP-LD chỉ có 10 can chi của tuần giờ); chưa lập",
    "L5M-TT-01": "三傳: 《奇門衍象》 bản đang có (DT-T, DT-H, bản 鄭同 2012) không có mục 三傳; XY-T tr.pdf 23 chỉ nói 「以天暗地三干作初中末」, "
                 "không nói luận thế nào — chờ lượt 0b (nguồn khác của 衍象)",
    "L5M-QH-15": "合極逢冲, 冲多得合, 沖者撞沖, 合兮擢合 (XY-T tr.pdf 50–51): 「數合 / 數冲 / 諸沖 / 諸合」 cần đếm hợp xung nhiều lớp "
                 "(can chi, phản / phục ngâm); trên 2 × 2 can minh chưa đủ để gọi 「數」 (lượt 5 H2)",
    "L5M-QH-16": "害裏藏恩 (XY-T tr.pdf 74): 「調和眾患，按抑群賊」 không nói can chi nào, xét thế nào",
    "L5M-UK-08": "當值 (XY-T tr.pdf 92–93): 「安靜旺動二者兼有」 và 「當值」 chưa đủ chữ để định cung nào, can nào (lượt 5 H5)",
}
# G4 (間): các cung trên cung ngắn của vòng Lạc Thư 1…9 giữa ta và kia ("ngan", mặc định sau kiểm toán: cùng hình học vòng 9 cung
# mà sách dùng cho 夾 ±1, 關 ±4; không phụ thuộc chiều; nhiều nhất 3 cung). "khoang" (số nằm giữa hai số, không vòng) và "vong"
# (đi xuôi vòng từ cung ta) chỉ để đo (QUYET_DINH lượt L5a). Suy diễn: sách không có ví dụ.
GIAN = "ngan"
LOP_MINH = ("thien-thien", "dia-dia", "thien-dia", "dia-thien")
DOI_CUNG = {frozenset(c) for c in ((1, 9), (3, 7), (4, 6), (2, 8))}   # cung đối xung trên Lạc Thư (用宮與命宮相沖, lượt 5 H7)


# ---------------------------------------------------------------- kiểu dữ liệu
@dataclass(frozen=True)
class ViTriMP:
    vai: str            # 时干 / 天乙 / 太乙 / 地乙 / 年命 / 用神
    cung: int
    y_nghia: str
    cach: tuple         # tên cách L4 của cung (kèm 吉格 / 凶格 nếu bảng người giảng có)
    ghi_chu: str = ""   # R9: trùng cung với vai khác; ở Trung 5


@dataclass(frozen=True)
class CauMP:
    cau: str            # "L5M-KD-04:蓬"
    muc: str            # tam_at · thoi_can · chu_khach · quan_he · lien_thuoc · nien_menh · vuong_suy · ung_ky
    doi_tuong: str      # "cung:3", "主–客 (2→7)", "命–用 (5→1)"…
    loi: str            # nguyên văn câu sách (trích)
    giai: str           # ý câu, tiếng Việt
    bang_chung: str     # máy thấy gì trên bàn
    ky: tuple = ()      # ứng kỳ: can / chi / can chi
    ghi_chu: str = ""

    @property
    def ma(self) -> str:
        return self.cau.split(":", 1)[0]

    @property
    def nhan(self) -> str:
        return self.cau.split(":", 1)[1]

    @property
    def nguon(self) -> str:
        sach, vi_tri, trang_in, _ = NGUON_QUY_TAC[self.ma]
        return f"{sach} {vi_tri} [in {trang_in}]"

    @property
    def lop(self) -> str:
        return LOP[NGUON_QUY_TAC[self.ma][0]]


@dataclass(frozen=True)
class LuanDoanMP:
    vi_tri: tuple        # ViTriMP
    cau: tuple           # CauMP
    chua_ho_tro: tuple   # (mã, lý do)
    chua_xet: tuple      # (mã, lý do): câu thiếu đầu vào trên lần gọi này (năm mệnh, trụ tháng…)
    canh_bao: tuple      # chuỗi
    cung_dung: int | None
    ten_dung: str

    def theo_muc(self, muc: str) -> tuple:
        return tuple(c for c in self.cau if c.muc == muc)

    def khoa(self) -> set:
        return {c.cau for c in self.cau}


# ---------------------------------------------------------------- tiện ích
def qh_cung(a: int, b: int) -> str:
    """Quan hệ hành cung từ a tới b: 生 (a sinh b), 被生, 克, 被克, 比和; hai cung trùng → 同宫."""
    return "同宫" if a == b else quan_he_hanh(HANH_CUNG[a], HANH_CUNG[b])


def _can_cua_hanh(h: str) -> str:
    return "".join(c for c in CAN if HANH_CAN[c] == h)


def _xung_can(c: str) -> str | None:
    return next((x for p in XUNG_CAN if c in p for x in p if x != c), None)


def _hop_can(c: str) -> str:
    return next(x for p in NGU_HOP if c in p for x in p if x != c)


def _buoc_vong(p: int, k: int) -> int:
    return (p - 1 + k) % 9 + 1


def cung_gian(a: int, b: int, cach: str = GIAN) -> tuple:
    """Cung 間 giữa a (ta) và b (kia) theo số Lạc Thư (G4), theo thứ tự đi từ a."""
    if a == b:
        return ()
    if cach == "ngan":
        f = (b - a) % 9
        return tuple(_buoc_vong(a, k) for k in range(1, f)) if f <= 4 else tuple(_buoc_vong(a, -k) for k in range(1, 9 - f))
    if cach == "khoang":
        return tuple(range(min(a, b) + 1, max(a, b)))
    if cach == "vong":
        return tuple(_buoc_vong(a, k) for k in range(1, (b - a) % 9))
    raise ValueError(f"cách tính 間 phải là 'ngan', 'khoang' hoặc 'vong', nhận {cach!r}")


def cung_quan(p: int) -> tuple:
    """Cung 關 của bản vị p: 前四 và 後四 (XY-T tr.pdf 98 「關居前四後四，夾居前一後一」), vòng 1…9."""
    return tuple(sorted({_buoc_vong(p, 4), _buoc_vong(p, -4)}))


def _phu_uc(tu: int, den: int) -> str:
    """Cung tu đối với cung den: 扶 (sinh), 抑 (khắc), 比 (cùng hành), 被扶 / 被抑 (den sinh / khắc tu)."""
    return {"生": "扶", "克": "抑", "比和": "比", "被生": "被扶", "被克": "被抑", "同宫": "同宫"}[qh_cung(tu, den)]


def _ten_cach(cc: CachCucMP, p: int) -> tuple:
    ra = []
    for c in cc[p]:
        x = f"{c.ten} ({c.tinh_chat})" if c.tinh_chat else c.ten
        if x not in ra:
            ra.append(x)
    return tuple(ra)


# ---------------------------------------------------------------- các mục
def _vi_tri(cc: CachCucMP, vai: dict) -> tuple:
    ra = []
    for v, p in vai.items():
        trung = [w for w, q in vai.items() if q == p and w != v]
        gc = []
        if trung:
            gc.append(f"cùng cung với {', '.join(trung)} (liệt kê riêng, không gộp — R9)")
        if p == 5:
            gc.append("ở Trung 5 (Phi Bàn: cung 5 có sao, môn, can như cung khác)")
        ra.append(ViTriMP(v, p, Y_NGHIA_VAI[v], _ten_cach(cc, p), "; ".join(gc)))
    return tuple(ra)


def _thoi_can(tt, cc: CachCucMP, cg: int) -> list:
    o, ra = tt.ban[cg], []
    s, t, m = o.thien_sao, o.thien_than, o.mon
    ra.append(CauMP(f"L5M-KD-04:{s}", "thoi_can", f"cung:{cg}", *SAO_LOI[s], f"cung can giờ {cg} có sao {s}"))
    ra.append(CauMP(f"L5M-KD-05:{t}", "thoi_can", f"cung:{cg}", *THAN_LOI[t], f"cung can giờ {cg} có thần {t} (thiên bàn)"))
    ra.append(CauMP(f"L5M-KD-06:{m}", "thoi_can", f"cung:{cg}", *MON_LOI[m], f"cung can giờ {cg} có môn {m} (明使)"))
    mc = next((x.ten for x in tt[cg] if x.quy_tac == "L3M-SK-03" and x.doi_tuong == f"mon:{m}"), "")
    hn, bc = MON_TXL[m]
    if mc in ("和", "义"):
        ra.append(CauMP(f"L5M-KD-07:{m}:和义", "thoi_can", f"cung:{cg}", hn, "môn – cung 和 / 义 (lời bảng người giảng)",
                        f"môn {m} ở cung {cg}: {mc}"))
    elif mc in ("迫", "制"):
        ra.append(CauMP(f"L5M-KD-07:{m}:迫制", "thoi_can", f"cung:{cg}", bc, "môn – cung 迫 / 制 (lời bảng người giảng)",
                        f"môn {m} ở cung {cg}: {mc}"))
    else:
        ra.append(CauMP(f"L5M-KD-07:{m}:cả hai", "thoi_can", f"cung:{cg}", f"和义：{hn}；迫制：{bc}",
                        "môn – cung không thuộc 和义 / 迫制: hiện cả hai lời kèm nhãn (như L4b F9)",
                        f"môn {m} ở cung {cg}: {mc or 'Trung môn, L3 không xét môn – cung'}"))
    return ra


def _chu_khach(vai: dict) -> list:
    ra, chu, khach, trung, thoi = [], vai["地乙"], vai["天乙"], vai["太乙"], vai["时干"]
    dt = f"主–客 ({chu}→{khach})"
    ra.append(CauMP("L5M-CK-01:định vai", "chu_khach", dt, "地盘地乙是主司。天盘值符天乙名，九宫以斯为客基。中人都来观太乙",
                    "地乙 (cung tuần thủ địa bàn) là chủ, 天乙 (Trực Phù thiên bàn) là khách, 太乙 (Trực Sử) là trung nhân",
                    f"chủ cung {chu}, khách cung {khach}, trung nhân cung {trung}"))
    q = qh_cung(chu, khach)
    if q in ("生", "被生"):
        ra.append(CauMP("L5M-CK-02:生", "chu_khach", dt, "詳其兩宮相生者喜", "hai cung chủ – khách tương sinh: mừng",
                        f"hành cung {chu} {q} cung {khach}"))
    elif q in ("克", "被克"):
        ra.append(CauMP("L5M-CK-02:克", "chu_khach", dt, "相尅者憂", "hai cung chủ – khách tương khắc: lo",
                        f"hành cung {chu} {q} cung {khach}"))
    sinh = {x: qh_cung(thoi, p) == "生" for x, p in (("主", chu), ("客", khach), ("中", trung))}
    for x, nhan, loi, giai in (("主", "生主", "时生地符主军利", "thời can sinh chủ: lợi chủ"),
                               ("客", "生客", "时生天符客军吉", "thời can sinh khách: lợi khách"),
                               ("中", "生中", "若然值使时生兮，中人分外心自逸", "thời can sinh Trực Sử: trung nhân thảnh thơi")):
        if sinh[x]:
            ra.append(CauMP(f"L5M-CK-03:{nhan}", "chu_khach", dt, loi, giai, f"cung can giờ {thoi} sinh cung {x} "
                            f"{dict(主=chu, 客=khach, 中=trung)[x]}"))
    if sinh["主"] and sinh["客"]:
        ra.append(CauMP("L5M-CK-03:同受生", "chu_khach", dt, "其或主客同受生，两造吉凶法归一",
                        "chủ khách cùng được thời can sinh: cát hung hai bên như nhau", f"cung {thoi} sinh cả {chu} và {khach}"))
    for x, p, loi, giai in (("客", khach, "克客盗客客非宜", "thời can khắc khách hoặc khách sinh (bị trộm khí bởi) thời can: khách bất lợi"),
                            ("主", chu, "盗主克主主有失", "thời can khắc chủ hoặc chủ sinh thời can: chủ có thất")):
        q = qh_cung(thoi, p)
        if q in ("克", "被生"):
            ra.append(CauMP(f"L5M-CK-04:{x}", "chu_khach", dt, loi, giai,
                            f"cung can giờ {thoi} {'khắc' if q == '克' else 'được sinh bởi'} cung {x} {p}",
                            ghi_chu="盗 = bên kia sinh thời can (M2; lời Án MP-LD tr.pdf 9)"))
    kc, kk = qh_cung(chu, thoi) == "克", qh_cung(khach, thoi) == "克"
    if kc and kk:
        ra.append(CauMP("L5M-CK-05:皆克", "chu_khach", dt, "主客若皆克时干，此事搅扰无头绪", "chủ khách đều khắc thời can: rối, không đầu mối",
                        f"cung {chu} và cung {khach} đều khắc cung {thoi}"))
    if kc:
        ra.append(CauMP("L5M-CK-05:主克", "chu_khach", dt, "主克时干主不情", "chủ khắc thời can: chủ không thuận tình",
                        f"cung {chu} khắc cung {thoi}"))
    if kk:
        ra.append(CauMP("L5M-CK-05:客克", "chu_khach", dt, "客克时干客先举", "khách khắc thời can: khách động trước",
                        f"cung {khach} khắc cung {thoi}"))
    if qh_cung(trung, thoi) == "克":
        ra.append(CauMP("L5M-CK-06:太乙克", "chu_khach", dt, "太乙或来克时干，中人是非无定许", "Trực Sử khắc thời can: trung nhân không định",
                        f"cung {trung} khắc cung {thoi}"))
    for v in ("年命", "用神"):
        if v not in vai or vai[v] == thoi:
            continue
        p, q = vai[v], qh_cung(thoi, vai[v])
        if q == "生":
            ra.append(CauMP("L5M-CK-07:生", "chu_khach", f"时干–{v} ({thoi}→{p})", "至他年命与用神，与时生克亦此语",
                            f"thời can sinh {v}: lợi {v} (như 时生地符)", f"cung {thoi} sinh cung {v} {p}"))
        elif q in ("克", "被生"):
            ra.append(CauMP("L5M-CK-07:克盗", "chu_khach", f"时干–{v} ({thoi}→{p})", "至他年命与用神，与时生克亦此语",
                            f"thời can khắc {v} hoặc {v} sinh thời can: {v} bất lợi (như 克客盗客)",
                            f"cung {thoi} {'khắc' if q == '克' else 'được sinh bởi'} cung {v} {p}"))
    q = qh_cung(chu, khach)
    if q == "生":
        ra.append(CauMP("L5M-CK-08:主生客", "chu_khach", dt, "主生客位或爲喜",
                        "ta đi cầu người (ta là khách): chủ sinh khách thì người ắt cho ta, ta được lợi",
                        f"cung chủ {chu} sinh cung khách {khach}", ghi_chu="Người dùng xét ai cầu ai; máy không chọn vai"))
        ra.append(CauMP("L5M-CK-09:泄主", "chu_khach", dt, "泄年年主何能隨",
                        "chủ bị khách rút khí (chủ sinh khách): khách thắng, chủ thua", f"cung chủ {chu} sinh cung khách {khach}"))
    elif q == "克":
        ra.append(CauMP("L5M-CK-08:主克客", "chu_khach", dt, "主尅客躔亦殆危",
                        "người đến cầu ta (ta là chủ): chủ khắc khách thì ta ắt không cho, người không được lợi",
                        f"cung chủ {chu} khắc cung khách {khach}", ghi_chu="Người dùng xét ai cầu ai; máy không chọn vai"))
    elif q == "被生":
        ra.append(CauMP("L5M-CK-09:盗客", "chu_khach", dt, "盜客客人何所美",
                        "khách bị chủ rút khí (khách sinh chủ): chủ thắng, khách thua", f"cung khách {khach} sinh cung chủ {chu}"))
    return ra


def _quan_he(tt, a: int, b: int, ten: str, la_menh_dung: bool) -> list:
    """Câu Xu Yếu cho một cặp cung (a = ta / chủ / mệnh, b = kia / khách / dụng)."""
    dt = f"{ten} ({a}→{b})"
    if a == b:
        return [CauMP("L5M-QH-04:同宫", "quan_he", dt, "兩造同宮內外嬉", "hai bên cùng một cung: phải hai bên hợp sức mới thành",
                      f"cùng cung {a}")]
    qh = tt.quan_he(a, b)
    minh = [q for q in qh if q.lop in LOP_MINH]
    am = [q for q in qh if q.lop == "am"]
    ra = []

    def mo_ta(ds):
        return "; ".join(f"{q.lop} {q.chi_tiet}" for q in ds)

    # H1 (lượt 5): 協生 mà can minh có khắc → 生中帶尅 「吉凶未定」 thay hai câu đơn 互尅 / 協生 (XY-T tr.pdf 73–74)
    co_hk = [q for q in qh if q.ten == "互克"]
    co_hs = [q for q in qh if q.ten == "协生"]
    # khắc tính trên can song song (thiên – thiên, địa – địa) như G6, hoặc đã 互克: tính cả can chéo thì 協生 gần như luôn kèm khắc
    # (594 / 684 cặp, do_luot5) và câu 協生 thành chết
    khac_m = [q for q in minh if q.ten == "克" and q.lop in ("thien-thien", "dia-dia")]
    if co_hs and (khac_m or co_hk):
        ra.append(CauMP("L5M-QH-13:生中带克", "quan_he", dt, "生中帶尅詳哀樂",
                        "hai cung vừa sinh vừa khắc: cát hung chưa định, phải xem tượng hai bên (trong cát có hung, trong buồn có vui)",
                        f"L3: {', '.join(q.chi_tiet for q in co_hs + co_hk)}" + (f" | khắc song song: {mo_ta(khac_m)}" if khac_m else ""),
                        ghi_chu="Thay 互尅 / 協生 (lượt 5 H1); sách nói 「命用兩宮」, cặp 主 – 客 dùng cùng cách; chi chưa xét"))
    else:
        for ds, nhan, ma, loi, giai in (
                (co_hk, "互克", "L5M-QH-01", "互尅紛紛爭切切", "can hai cung khắc lẫn nhau (hoặc 天地並尅): trong ngoài cùng tranh"),
                (co_hs, "协生", "L5M-QH-02", "協生穆穆並謙謙", "can hai cung sinh lẫn nhau (hoặc 天地並生): hai bên hòa thuận")):
            if ds:
                ra.append(CauMP(f"{ma}:{nhan}", "quan_he", dt, loi, giai, f"L3: {nhan} ({'; '.join(q.chi_tiet for q in ds)})"))
    if any(q.ten == "俱比" for q in qh):
        ra.append(CauMP("L5M-QH-03:俱比", "quan_he", dt, "比之爲吉互相利", "thiên – thiên, địa – địa cùng hành: hai nơi cùng giữ thì thành",
                        "L3: 俱比"))

    hop_m = [q for q in minh if q.ten == "合"]
    xung_m = [q for q in minh if q.ten == "冲"]
    if hop_m and xung_m:
        # H2 (lượt 5): vừa hợp vừa xung → 沖中帶合 / 合中夾沖 (XY-T tr.pdf 53–54), trục là thiên – thiên của hai cung
        tt_xung = any(q.lop == "thien-thien" for q in xung_m)
        tt_hop = any(q.lop == "thien-thien" for q in hop_m)
        nhan, giai = (("冲中带合", "thiên can hai cung xung mà có hợp: phải xem vượng suy động tĩnh mà quyết lấy bỏ") if tt_xung else
                      ("合中夹冲", "thiên can hai cung hợp mà có xung: phải xem vượng suy động tĩnh mà quyết tiến lui") if tt_hop else
                      ("冲合相兼", "can hai cung vừa hợp vừa xung (thiên – thiên không hợp không xung): 沖中帶合 hay 合中夾沖 chưa phân, "
                                   "phải xem vượng suy động tĩnh"))
        ra.append(CauMP(f"L5M-QH-14:{nhan}", "quan_he", dt, "沖中帶合觀非是，合里加沖辨冷炎", giai,
                        f"hợp: {mo_ta(hop_m)} | xung: {mo_ta(xung_m)}", ghi_chu="Thay 結合 / 交冲 (lượt 5 H2)"))
    elif hop_m:
        ra.append(CauMP("L5M-QH-05:结合", "quan_he", dt, "兩家結合諧連理", "can hai cung hợp nhau: hai nhà keo sơn, việc thành",
                        mo_ta(hop_m), ghi_chu="Có ít nhất một cặp can minh hợp (M4)"))
    elif xung_m:
        ra.append(CauMP("L5M-QH-06:交冲", "quan_he", dt, "彼我交冲相破讒", "can hai cung xung nhau: hai bên bất hòa, chia lìa",
                        mo_ta(xung_m), ghi_chu="Có ít nhất một cặp can minh xung (M4)"))
    hop_a = [q for q in am if q.ten in ("合", "三合")]
    xung_a = [q for q in am if q.ten in ("冲", "破")]
    # H6 (lượt 5): 他駮 của 暗合 = xung / phá ở lớp ám, hoặc can minh xung (XY-T tr.pdf 51–52)
    if hop_a and not xung_a and not xung_m:
        ra.append(CauMP("L5M-QH-07:暗合", "quan_he", dt, "暗合猶如明合美",
                        "ám can / ám chi hai cung hợp, không thấy 他駮 (xung phá): luận như minh hợp", mo_ta(hop_a)))
    if xung_a:
        # 他駮 = xung ngoài lớp ám: can minh xung hoặc chi của can minh (tàng chi) phá. Cặp ám can chi xung thì can và chi cùng xung
        # (cùng tuần, cách 6), nên cặp ám thứ hai không tính là 他駮.
        tha = xung_m + [q for q in qh if q.lop == "tang" and q.ten == "破"]
        if tha:
            ra.append(CauMP("L5M-QH-08:暗冲", "quan_he", dt, "明沖不及暗沖怨",
                            "ám can / ám chi hai cung xung, lại thấy 他駮: luận nặng hơn minh xung", f"{mo_ta(xung_a[:1])} | 他駮: {mo_ta(tha)}"))
        else:
            ra.append(CauMP("L5M-QH-08:暗冲未驳", "quan_he", dt, "明沖不及暗沖怨",
                            "ám can / ám chi hai cung xung, chưa thấy 他駮: chưa luận nặng hơn minh xung", mo_ta(xung_a)))
    # G6: phía minh = can song song (thiên – thiên, địa – địa) của hai cung, phải "thuần" một chiều (có sinh / hợp mà không khắc / xung,
    # hoặc ngược lại) — 「天地二干相生相扶」, 「相尅相沖」. Xét cả can chéo thì 明成暗敗 không bao giờ áp trên cặp chủ – khách (do_l5a).
    song = [q for q in minh if q.lop in ("thien-thien", "dia-dia")]
    tot_m = [q for q in song if q.ten in ("生", "合")]
    xau_m = [q for q in song if q.ten in ("克", "冲")]
    tot_a = [q for q in am if q.ten in ("生", "合", "三合")]
    if tot_m and not xau_m and xung_a:
        ra.append(CauMP("L5M-QH-09:明成暗败", "quan_he", dt, "生合暗藏沖與破，明中成就暗中翻",
                        "can minh sinh hợp mà ám can chi xung phá: ngoài thành trong bại, bị ám toán", f"{mo_ta(tot_m)} | {mo_ta(xung_a)}"))
    if xau_m and not tot_m and tot_a:
        ra.append(CauMP("L5M-QH-10:明败暗成", "quan_he", dt, "尅沖暗隱合和，暗裏情投明裏冤",
                        "can minh khắc xung mà ám can chi sinh hợp: ngoài bại trong thành, được giúp ngầm", f"{mo_ta(xau_m)} | {mo_ta(tot_a)}"))
    can = [q for q in qh if q.lop in LOP_MINH + ("am",) and q.ten not in ("比和",)]
    if can and all(q.ten in ("生", "合", "三合") for q in can):
        ra.append(CauMP("L5M-QH-11:纯善", "quan_he", dt, "明暗相依多是福", "can minh, ám can chi đều sinh hợp: thuần thiện, mưu gì cũng nên",
                        mo_ta(can)))
    if can and all(q.ten in ("克", "冲", "破", "刑") for q in can):
        ra.append(CauMP("L5M-QH-11:纯恶", "quan_he", dt, "暗明背戰乃非元", "can minh, ám can chi đều khắc xung phá: thuần ác, mưu gì cũng không nên",
                        mo_ta(can)))
    if la_menh_dung:
        # H7 (lượt 5): 「用宮與命宮及干支相沖」 — xét theo tầng: cung (đối cung), can minh, chi của can minh (tàng chi), ám can / ám chi
        tang = [q for q in qh if q.lop == "tang"]
        tang_xung = [q for q in tang if q.ten == "破"]
        tang_hop = [q for q in tang if q.ten == "合"]
        xung_t, hop_t = [], []
        if frozenset((a, b)) in DOI_CUNG:
            xung_t.append(f"cung: {a}–{b} đối cung")
        for ten_t, xs, hs in (("can minh", xung_m, hop_m), ("tàng chi", tang_xung, tang_hop), ("ám", xung_a, hop_a)):
            if xs:
                xung_t.append(f"{ten_t}: {mo_ta(xs)}")
            if hs:
                hop_t.append(f"{ten_t}: {mo_ta(hs)}")
        gc = "Tầng xung và tầng hợp cùng có: sách không nói tầng nào trội (H7)" if xung_t and hop_t else ""
        if xung_t:
            ra.append(CauMP("L5M-QH-12:相冲", "quan_he", dt, "用命相沖多有穆",
                            "dụng và mệnh xung: vốn không tốt; hỏi khẩu thiệt, kiện tụng, bệnh tật, tai họa thì lại mừng", " | ".join(xung_t),
                            ghi_chu=gc))
        if hop_t:
            ra.append(CauMP("L5M-QH-12:相合", "quan_he", dt, "用年相合亦疑嫌",
                            "dụng và mệnh hợp: vốn rất tốt; hỏi khẩu thiệt, kiện tụng, bệnh tật, tai họa thì lại kỵ", " | ".join(hop_t),
                            ghi_chu=gc))
    return ra


def _lien_thuoc(tt, a: int, b: int, ten: str) -> list:
    """連 / 屬 / 間 / 關 của cặp (a = ta, b = kia) — XY-T tr.pdf 65–67, 98."""
    if a == b:
        return []
    ban, dt, ra = tt.ban, f"{ten} ({a}→{b})", []
    ca = {ban[a].thien_can, ban[a].dia_can}
    cb = {ban[b].thien_can, ban[b].dia_can}
    q = qh_cung(b, a)
    lien = sorted(f"{x}{y}" for x in ca for y in cb if x != y and HANH_CAN[x] == HANH_CAN[y])
    if lien:
        ra.append(CauMP("L5M-LK-01:连", "lien_thuoc", dt, "連位相接豈盡甜",
                        "hai cung có hai can cùng hành nối nhau (壬 – 癸, 庚 – 辛): tình đã liền, còn phải xét sinh khắc",
                        f"cặp {', '.join(lien)}; hành cung {b} {q} cung {a}"))
    thuoc = sorted(ca & cb, key=CAN.index)
    if thuoc:
        ra.append(CauMP("L5M-LK-02:属", "lien_thuoc", dt, "屬宮同氣非全善", "can cung kia cung ta cũng thấy: khí đã thông, chưa hẳn tốt; xét sinh khắc",
                        f"can {''.join(thuoc)} ở cả hai cung; hành cung {b} {q} cung {a}"))
    gian = cung_gian(a, b)
    if gian:
        ra.append(CauMP("L5M-LK-03:间", "lien_thuoc", dt, "間爻好惡中人見",
                        "cung nằm giữa hai bên: xem cách cục, sinh khắc của nó với hai bên để biết trung nhân giúp hay hại ai",
                        "; ".join(f"cung {p}: với ta {_phu_uc(p, a)}, với kia {_phu_uc(p, b)}" for p in gian),
                        ghi_chu=f"間 = cung trên cung ngắn của vòng 1…9 giữa hai bên (G4 '{GIAN}', suy diễn: sách không có ví dụ)"))
    ra.append(CauMP("L5M-LK-04:关", "lien_thuoc", dt, "關處否臧鄰里瞻",
                    "cung trước bốn, sau bốn tính từ bản vị: xem phù / ức để biết láng giềng, quan ải giúp hay hại",
                    "; ".join(f"cung {p}: với ta {_phu_uc(p, a)}" for p in cung_quan(a))))
    return ra


def _nien_menh(tt, cc: CachCucMP, vai: dict, tru: dict, ts) -> list:
    """年月日時 四干 với 年命 (MP-LD tr.pdf 8); dụng / 发端 với 年命 (tr.pdf 8); 六親 với 年命 (tr.pdf 21)."""
    ban, m, ra = tt.ban, vai["年命"], []
    for k, (chu, ky) in TRU_LOI.items():
        x = tru.get(k)
        if not x:
            continue
        # năm Giáp theo V48 (MP-LD tr.pdf 7, anh Dũng chốt 07/12/2026); tháng / ngày / giờ Giáp theo V13 như can giờ lập bàn
        can = can_nam_thien(x, ts) if k == "nam" else can_tru_thien(x, ts)
        p = cung_can_thien(ban, can)
        q = qh_cung(p, m)
        gc = f"trụ {x}: can thiên bàn {can} ở cung {p}" + (
            (f" (năm Giáp theo V48 {ts.V48})" if k == "nam" else f" (can Giáp theo V13 {ts.V13})") if x[0] == "甲" else "")
        nhan = {"生": "生", "克": "克", "被生": "脱", "被克": "我克"}.get(q)
        if nhan:
            giai = {"生": f"{chu}干 sinh năm mệnh: tốt {ky}", "克": f"{chu}干 khắc năm mệnh: xấu {ky}",
                    "脱": f"năm mệnh sinh {chu}干 (bị rút khí): không mừng {ky}", "我克": f"năm mệnh khắc {chu}干: tùy việc hỏi"}[nhan]
            ra.append(CauMP(f"L5M-KD-02:{nhan}", "nien_menh", f"{chu}干–年命 ({p}→{m})", "年克年命年内凶，月克年命月内危。日生年命日内昌，时生年命时内美",
                            giai, gc, ghi_chu="Câu ca nêu 年克, 月克, 日生, 时生; lời chú 「皆察此四干之宫」 cho mọi trụ; 脱 / 我克 theo 「他来脱我终非喜」, "
                                              "「我若克他乘问言」"))
    p = vai.get("用神", vai["时干"])
    ten = "用神" if "用神" in vai else "发端 (时干)"
    q = qh_cung(p, m)
    nhan = {"生": "生我", "克": "克我", "被克": "我克", "被生": "我生"}.get(q)
    if nhan:
        giai = {"生我": "dụng sinh mệnh: tốt (mọi việc lấy 生我 làm cát)",
                "克我": "dụng khắc mệnh: tùy việc — ta đi cầu văn nghệ, tiền của người mà bị khắc thì được nhanh; việc khác thì hại nhanh",
                "我克": "mệnh khắc dụng: tùy việc — người đến cầu tiền vật của ta thì phải cho; việc khác thì tốt",
                "我生": "mệnh sinh dụng: hao thần khí của ta, khó được tốt"}[nhan]
        ra.append(CauMP(f"L5M-KD-03:{nhan}", "nien_menh", f"{ten}–年命 ({p}→{m})", "总以生我而为吉，克我吉凶在用矣。我若克他乘问言，他来脱我终非喜",
                        giai, f"hành cung {p} {q} cung {m}"))
    nhom = {}
    for c, lt in cc.luc_than.items():
        if lt:
            nhom.setdefault(lt, []).append(c)
    nmt = next((c.ten for c in cc.toan_ban if c.quy_tac == "L4M-LT-03"), "")
    ra.append(CauMP("L5M-LT-01:六亲", "nien_menh", f"年命 cung {m}", "以上言年命所值何神，则知平生之事矣。…但以天盘奇仪说",
                    "六親 lấy can giờ thiên bàn làm gốc (L4); năm mệnh trị thần nào thì biết việc cả đời; từng cung 六親 với cung năm mệnh",
                    f"{nmt}; " + "; ".join(f"{lt} cung {','.join(map(str, cs))}: với mệnh "
                                          f"{', '.join(_phu_uc(c, m) for c in cs)}" for lt, cs in nhom.items())))
    return ra


def _ta(vai: dict) -> list:
    """三乙 với mệnh / dụng (XY-T tr.pdf 74–75): sinh là mặt (欣), khắc là lưng (悲)."""
    ra = []
    for v in ("天乙", "太乙", "地乙"):
        p = vai[v]
        for dich, nhan_s, nhan_k in (("年命", "生命", "克命"), ("用神", "生用", "克用")):
            if dich not in vai:
                continue
            q = qh_cung(p, vai[dich])
            if q in ("生", "克"):
                ra.append(CauMP(f"L5M-TA-01:{nhan_s if q == '生' else nhan_k}", "tam_at", f"{v}–{dich} ({p}→{vai[dich]})",
                                "初乖末美稽中次，面者歡欣，背者悲",
                                f"{v} ({TA_TEN[v]}) {'sinh' if q == '生' else 'khắc'} {dich}: "
                                f"{'mặt, vui (欣)' if q == '生' else 'lưng, buồn (悲)'} ở đoạn {TA_TEN[v]}",
                                f"hành cung {p} {q} cung {vai[dich]}", ghi_chu="「十格」 sách không kể tên: máy chỉ xét sinh khắc"))
    return ra


VUONG = ("旺", "相")
SUY = ("休", "囚", "死")


def _vuong_suy(tt, vai: dict) -> list:
    ra = []
    for v in ("年命", "用神"):
        if v not in vai:
            continue
        p = vai[v]
        bac = next((s.ten for s in tt[p] if s.doi_tuong == "cung" and s.quy_tac == "L3M-VS-02" and s.ghi_chu == "theo tháng"), None)
        pha = any(s.ten == "月破" for s in tt[p])
        dt = f"{v} cung {p}"
        # H3 (lượt 5): 「旺相月日之地」 — bậc theo tháng và theo ngày (hành cung với chi tháng / chi ngày)
        bn = vuong_suy_thang(HANH_CUNG[p], tt.ngay[1]) if tt.ngay else None
        bc = f"cung {p}: tháng {bac or '?'}{' 月破' if pha else ''}" + (f", ngày {bn}" if bn else " (không có trụ ngày)")
        vt, vn = bac in VUONG, bn in VUONG
        if bac and not pha and vt and (vn or bn is None or bn in SUY):
            ra.append(CauMP("L5M-VS-01:旺相", "vuong_suy", dt, "旺相自然不畏死", "cung mệnh / dụng vượng tướng: gặp môn hung, khắc xung hình phá cũng không lo",
                            bc, ghi_chu="nguyệt vượng – nhật suy (H3)" if bn in SUY else ""))
        elif bac in SUY and not pha and vn:
            ra.append(CauMP("L5M-VS-01:月衰日旺", "vuong_suy", dt, "旺相自然不畏死 / 休囚雖動亦何怡",
                            "tháng suy mà ngày vượng tướng: sách gộp 「旺相月日」, không nói khi tháng – ngày trái nhau; xem cả hai vế", bc,
                            ghi_chu="tháng – ngày trái nhau (H3)"))
        elif bac in SUY or pha:
            ra.append(CauMP("L5M-VS-01:休囚", "vuong_suy", dt, "休囚雖動亦何怡", "cung mệnh / dụng hưu tù (hoặc nguyệt phá): gặp sinh hợp, cát môn cũng không vui",
                            bc, ghi_chu="休囚 gồm 休, 囚, 死 và 月破" + ("; ngày vượng tướng (nhật thần phù nhẹ) nhưng 月破 (H3)" if pha and vn else "")))
        for s in tt[p]:
            if s.ten in ("真旺", "真衰", "假旺", "假衰"):
                giai = {"真旺": "chân vượng: dù có khắc nhỏ cũng không ngại", "真衰": "chân suy: hơi bị khắc là tổn",
                        "假旺": "giả vượng: gặp khắc là kinh hiểm", "假衰": "giả suy: có khắc cũng không lỗi lớn"}[s.ten]
                ra.append(CauMP(f"L5M-VS-02:{s.ten}", "vuong_suy", dt, "真旺真衰須辨微，假衰假旺要深知", giai, f"L3 {s.ten}: {s.ghi_chu}"))
        khong = any(s.ten == "空" for s in tt[p]) or any(t.ten in ("主空", "没首", "失中", "无绪", "年命空") and
                                                        t.doi_tuong == f"cung:{p}" for t in tt.toan_ban)
        mo = any(s.ten == "入墓" for s in tt[p])
        if (khong or mo) and bac:
            cs = "空" if khong else ""
            cs += ("墓" if mo else "")
            if bac in SUY:
                ra.append(CauMP("L5M-VS-03:衰空墓", "vuong_suy", dt, "衰墓衰空徒費力",
                                "suy mà gặp không / mộ: suy càng suy, mưu cầu vô ích; bói bệnh rất xấu, bói kiện lại mừng", f"cung {p} {bac} + {cs}"))
            else:
                ra.append(CauMP("L5M-VS-03:旺空墓", "vuong_suy", dt, "旺空衰墓待時施",
                                "vượng mà gặp không / mộ: chỉ tạm trệ, ra khỏi không / mộ thì bỗng hưng", f"cung {p} {bac} + {cs}"))
    return ra


def _ung_ky(tt, vai: dict) -> list:
    ban, ra = tt.ban, []
    dich = [("年命", vai["年命"])] if "年命" in vai else []
    dich.append(("用神", vai["用神"]) if "用神" in vai else ("发端 (时干)", vai["时干"]))
    for v, p in dich:
        o, dt = ban[p], f"{v} cung {p}"
        ra.append(CauMP("L5M-UK-01:近", "ung_ky", dt, "近期都在地儀奇", "ứng gần: lấy can địa bàn của cung (ngày / giờ mang can đó)",
                        f"cung {p} địa bàn {o.dia_can}", (o.dia_can,)))
        am = tt.am[p]
        ra.append(CauMP("L5M-UK-01:远", "ung_ky", dt, "應遠干支全取暗", "ứng xa: lấy ám can chi của cung (ngày mang can chi đó)",
                        f"cung {p} ám can chi {''.join(am)} (MP-LD)", am))
        for s in tt[p]:
            if s.ten == "入墓":
                # 「丙墓乾，應辰日壬日」 (ảnh XY-T tr.pdf 91, lượt 5): ngày xung chi mộ và ngày can xung chính can nhập mộ
                loai, _, x = s.doi_tuong.partition(":")
                xc = _xung_can(x) if loai in ("can", "dia_can") else None
                ky = (XUNG_CHI[CHI_MO_CUNG[p]],) + ((xc,) if xc else ())
                ra.append(CauMP("L5M-UK-02:墓", "ung_ky", dt, "合墓沖開開是應", "nhập mộ: ứng ngày xung mở mộ (xung chi mộ, xung can nhập mộ)",
                                f"{s.doi_tuong} nhập mộ cung {p} (chi mộ {CHI_MO_CUNG[p]})", ky,
                                ghi_chu="戊 / 己 không có can xung" if loai in ("can", "dia_can") and not xc else ""))
        t, d = o.thien_can, o.dia_can
        if frozenset((t, d)) in NGU_HOP:
            ky = tuple(x for x in (_xung_can(t), _xung_can(d)) if x)
            ra.append(CauMP("L5M-UK-02:合", "ung_ky", dt, "合墓沖開開是應", "can thiên hợp can địa: ứng ngày can xung mở hợp",
                            f"{t} hợp {d} ở cung {p}", ky, ghi_chu="戊 / 己 không có can xung" if len(ky) < 2 else ""))
        chi_khong = sorted({s.ghi_chu.split("chi ")[-1] for s in tt[p] if s.ten == "空" and s.doi_tuong == "cung"})
        chi_khong += [CHI_TUAN_THU[s.doi_tuong.split(":")[1]] for s in tt[p]
                      if s.ten == "空" and s.doi_tuong.startswith(("can:", "dia_can:"))]
        for k in dict.fromkeys(chi_khong):
            ra.append(CauMP("L5M-UK-02:空", "ung_ky", dt, "旬空發起起爲期", "tuần không: ứng ngày xung không và ngày ra khỏi không",
                            f"cung {p} không (chi {k})", (XUNG_CHI[k], k)))
        for s in tt[p]:
            if s.ten == "击刑":
                c = CHI_TUAN_THU[s.doi_tuong.split(":")[1]]
                ra.append(CauMP("L5M-UK-04:击刑", "ung_ky", dt, "甲子戊在震，福應午日，災應子日",
                                "kích hình: phúc ứng ngày xung tàng chi, họa ứng ngày tàng chi", f"{s.doi_tuong} kích hình ở cung {p} (tàng chi {c})",
                                (f"phúc {XUNG_CHI[c]}", f"họa {c}")))
        dong = any(s.ten == "旺动" and s.doi_tuong == f"can:{t}" for s in tt[p])
        if dong:
            ra.append(CauMP("L5M-UK-05:动合", "ung_ky", dt, "靜欣冲動動欣合", "cung động (can vượng động): ứng ngày hợp trụ lại",
                            f"can {t} 旺动 ở cung {p}", (_hop_can(t),)))
        elif _xung_can(t):
            ra.append(CauMP("L5M-UK-05:静冲", "ung_ky", dt, "靜欣冲動動欣合", "cung tĩnh: ứng ngày xung động",
                            f"can {t} không 旺动 ở cung {p}", (_xung_can(t),)))
        # H5 (lượt 5): 「冲喜合住，合喜冲」 — trong cung thiên xung địa (冲開) ứng ngày hợp; thiên hợp địa (合住) ứng ngày xung
        if frozenset((t, d)) in XUNG_CAN:
            gc = "" if dong else "cung tĩnh (ngày xung) mà đang 冲開 (ngày hợp): hai vế chỉ ngày khác nhau, sách không nói ưu tiên (H5)"
            ra.append(CauMP("L5M-UK-05:冲开合", "ung_ky", dt, "冲喜合住，合喜冲", "đang xung mở (thiên xung địa): ứng ngày hợp trụ",
                            f"{t} xung {d} ở cung {p}", (_hop_can(t),), ghi_chu=gc))
        if dong and frozenset((t, d)) in NGU_HOP and _xung_can(t):
            ra.append(CauMP("L5M-UK-05:合住冲", "ung_ky", dt, "冲喜合住，合喜冲", "đang hợp trụ (thiên hợp địa): ứng ngày xung mở",
                            f"{t} hợp {d} ở cung {p}", (_xung_can(t),),
                            ghi_chu="cung động (ngày hợp) mà đang 合住 (ngày xung): hai vế chỉ ngày khác nhau, sách không nói ưu tiên (H5)"))
    if "年命" in vai:
        cn = tt.nien_menh[0]
        h = HANH_CAN[cn]
        khac = _can_cua_hanh(next(k for k in KHAC if KHAC[k] == h))
        ra.append(CauMP("L5M-UK-03:祸来", "ung_ky", f"năm sinh {tt.nien_menh}", "禍來賊日兼尅日", "phòng họa: ngày can khắc can năm sinh",
                        f"can năm {cn} ({h})", tuple(khac)))
        ra.append(CauMP("L5M-UK-03:祥去", "ung_ky", f"năm sinh {tt.nien_menh}", "祥去脫時並盜時", "lui họa: giờ can do can năm sinh sinh ra",
                        f"can năm {cn} ({h})", tuple(_can_cua_hanh(SINH[h]))))
    # 虛一待用 (會局): ám chi hai cung góp hai chi của một bộ tam hợp, chi thứ ba không có ở hai cung → ứng chi đó
    cap = [("主–客", vai["地乙"], vai["天乙"])]
    if "年命" in vai:
        cap.append(("命–用", vai["年命"], vai.get("用神", vai["时干"])))
    for ten, a, b in cap:
        if a == b:
            continue
        ca, cb = {x[1] for x in tt.am[a]}, {x[1] for x in tt.am[b]}
        for bo in TAM_HOP:
            sa, sb = ca & set(bo), cb & set(bo)
            thieu = set(bo) - ca - cb
            if sa and sb and sa != sb and len(thieu) == 1:
                k = thieu.pop()
                loai = "củng (thiếu trung thần)" if k in "子午卯酉" else "bán hợp (có trung thần)"
                ra.append(CauMP("L5M-UK-06:虚一待用", "ung_ky", f"{ten} ({a}→{b})", "既會必成，兼有應虛一待用",
                                "ám chi hai cung hội hai chi của tam hợp, thiếu một: ứng lúc (năm / tháng / ngày / giờ) mang chi còn thiếu",
                                f"tam hợp {bo}: cung {a} có {''.join(sorted(sa))}, cung {b} có {''.join(sorted(sb))}, thiếu {k}", (k,),
                                ghi_chu=f"{loai}; chỉ xét hai cung 彼 – 我 (G8)"))
    return ra


# ---------------------------------------------------------------- lối vào
def luan_doan(cc: CachCucMP, nam: str | None = None, cung_dung: int | None = None, ten_dung: str = "") -> LuanDoanMP:
    """Khung L5 Minh Pháp. cc: kết quả `l4_minh_phap.cach_cuc`; nam: can chi trụ năm (cho 年太岁); cung_dung: cung dụng thần (1…9)
    do người gọi chọn (không có thì cung can giờ làm 发端宫); ten_dung: tên dụng thần để hiện."""
    if not isinstance(cc, CachCucMP):
        loai = type(cc).__name__
        raise ToHopCam("C7" if loai in ("CachCucBan", "CachCucBanDB", "LuanDoan", "LuanDoanDB") else "C6",
                       f"L5 Minh Pháp chỉ nhận cách cục L4 Minh Pháp (CachCucMP), không nhận {loai}: không ghép kết luận hai hệ")
    if nam is not None and nam not in LUC_THAP:
        raise ValueError(f"nam phải là can chi (vd 甲子), nhận {nam!r}")
    if cung_dung is not None and (type(cung_dung) is not int or cung_dung not in range(1, 10)):
        raise ValueError(f"cung_dung phải là số cung 1…9, nhận {cung_dung!r}")
    if not isinstance(ten_dung, str):
        raise ValueError(f"ten_dung phải là chuỗi, nhận {ten_dung!r}")
    tt = cc.trang_thai
    ts = tt.tham_so
    if ts.V47 == "b":   # G7: bàn 括囊 dùng ám địa 括囊 = ám MP-LD bỏ mục 癸 (括囊 chỉ có 9 can); quan_he() đọc lại tt.am
        tt = replace(tt, am={p: tuple(x for x in tt.am[p] if x[0] != "癸") for p in range(1, 10)})
    vai = {k: tt.cung_ten[k] for k in ("时干", "天乙", "太乙", "地乙", "年命") if k in tt.cung_ten}
    if cung_dung is not None:
        vai["用神"] = cung_dung
    cau = [CauMP("L5M-KD-01:liệt kê", "tam_at", "cả bàn", "四宫者即天盘时干宫、天乙宫、太乙宫、地乙宫也",
                 "bốn cung khai đoan: thời can (chủ tể), 天乙 ứng đầu, 太乙 ứng giữa, 地乙 ứng cuối; mỗi cung xét theo cách cục của nó",
                 ", ".join(f"{v} {p}" for v, p in vai.items()))]
    cau += _thoi_can(tt, cc, vai["时干"])
    cau += _ta(vai)
    cau += _chu_khach(vai)
    cau += _quan_he(tt, vai["地乙"], vai["天乙"], "主–客", False)
    cau += _lien_thuoc(tt, vai["地乙"], vai["天乙"], "主–客")
    chua_xet = []
    if "年命" in vai:
        p_dung = vai.get("用神", vai["时干"])
        cau += _quan_he(tt, vai["年命"], p_dung, "命–用", True)
        cau += _lien_thuoc(tt, vai["年命"], p_dung, "命–用")
        cau += _nien_menh(tt, cc, vai, {"nam": nam, "thang": tt.thang, "ngay": tt.ngay, "gio": tt.gio}, ts)
    else:
        chua_xet += [(m, "cần năm sinh người hỏi (nien_menh)") for m in ("L5M-KD-02", "L5M-KD-03", "L5M-LT-01", "L5M-QH-12",
                                                                       "L5M-UK-03")]
    if tt.thang:
        cau += _vuong_suy(tt, vai)
    else:
        chua_xet += [(m, "cần trụ tháng (vượng suy theo tháng)") for m in ("L5M-VS-01", "L5M-VS-02", "L5M-VS-03")]
    cau += _ung_ky(tt, vai)
    canh_bao = []
    if ts.V47 == "b":
        canh_bao.append("Bàn 括囊: câu dùng ám can chi (暗合, 暗冲, 明暗, ứng xa, 虚一待用) lấy lớp ám địa 括囊 (9 can chi, = ám MP-LD bỏ mục 癸); "
                        "ám thiên, ám nhân không dùng; Xu Yếu viết cho một lớp ám (QUYET_DINH L5a G7)")
    if cung_dung is None:
        canh_bao.append("Không có cung dụng thần: cung can giờ thiên bàn làm 发端宫 (MP-TXL tr.pdf 45)")
    return LuanDoanMP(tuple(vi for vi in _vi_tri(cc, vai)), tuple(cau), tuple(CHUA_HO_TRO.items()), tuple(chua_xet),
                      tuple(canh_bao), cung_dung, ten_dung)

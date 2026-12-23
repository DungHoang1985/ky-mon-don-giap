# -*- coding: utf-8 -*-
"""Ký hiệu cơ sở dùng chung. Dùng chữ Hán giản thể như bảng CQ (du-lieu-kiem-thu/) để so trực tiếp với đáp án."""

CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
LUC_THAP = [CAN[i % 10] + CHI[i % 12] for i in range(60)]  # L0-LP-10 lục thập hoa giáp
VO_KHI = frozenset("休囚死废")  # bậc vượng suy không có sức

# 24 tiết khí theo thứ tự từ Đông chí; chỉ số i ứng kinh độ hoàng đạo biểu kiến của Mặt Trời 270° + 15°·i
TIET_KHI = [
    ("冬至", "Đông chí"), ("小寒", "Tiểu hàn"), ("大寒", "Đại hàn"), ("立春", "Lập xuân"),
    ("雨水", "Vũ thủy"), ("惊蛰", "Kinh trập"), ("春分", "Xuân phân"), ("清明", "Thanh minh"),
    ("谷雨", "Cốc vũ"), ("立夏", "Lập hạ"), ("小满", "Tiểu mãn"), ("芒种", "Mang chủng"),
    ("夏至", "Hạ chí"), ("小暑", "Tiểu thử"), ("大暑", "Đại thử"), ("立秋", "Lập thu"),
    ("处暑", "Xử thử"), ("白露", "Bạch lộ"), ("秋分", "Thu phân"), ("寒露", "Hàn lộ"),
    ("霜降", "Sương giáng"), ("立冬", "Lập đông"), ("小雪", "Tiểu tuyết"), ("大雪", "Đại tuyết"),
]
TEN_TIET = [t for t, _ in TIET_KHI]
CHI_SO_TIET = {t: i for i, t in enumerate(TEN_TIET)}
LAP_XUAN = CHI_SO_TIET["立春"]

NGUYEN = "上中下"  # thượng, trung, hạ nguyên

# Cửu cung (L2-DB-01, L0-LP-18): số Lạc Thư -> tên cung
TEN_CUNG = {1: "坎", 2: "坤", 3: "震", 4: "巽", 5: "五", 6: "乾", 7: "兑", 8: "艮", 9: "离"}
SAO = "蓬芮冲辅禽心柱任英"  # sao gốc theo số cung 1..9 (L2-TB-02)
MON_9 = "休死伤杜中开惊生景"  # 9 môn Phi Bàn theo số cung 1..9, Trung môn ở 5 (L2-NB-07, V4 a)
TAM_KY_LUC_NGHI = "戊己庚辛壬癸丁丙乙"  # thứ tự bày địa bàn (L2-DB-05)
NGHI_TUAN_THU = "戊己庚辛壬癸"  # Giáp Tý, Giáp Tuất, Giáp Thân, Giáp Ngọ, Giáp Thìn, Giáp Dần (L1-TT-03)
# Cửu thần Phi Bàn (L2-TH-09, L2-PB-10): dương độn dùng Câu Trần, Chu Tước; âm độn dùng Bạch Hổ, Huyền Vũ (元 = 玄)
CUU_THAN = {"阳": "符蛇阴合勾常朱地天", "阴": "符蛇阴合白常元地天"}

# Chuyển Bàn (Dương Bàn, TKCM): vòng 8 cung ngoài theo chiều kim đồng hồ 坎1 艮8 震3 巽4 离9 坤2 兑7 乾6 (TKCM tr.pdf 113–115
# [in 93–95]); 8 môn gốc theo vòng đó (tr.pdf 115, 117); 8 thần, Huyền Vũ viết 玄 theo TKCM (tr.pdf 113, 141 [in 121]).
# Mã dòng bảng quy tắc ghi ở l2_chuyen_ban.py.
VONG_8 = (1, 8, 3, 4, 9, 2, 7, 6)
MON_8 = "休生伤杜景死惊开"  # môn gốc của cung VONG_8[i]
BAT_THAN = "符蛇阴合白玄地天"


# Ngũ hành (L3-NH-01…04, CQ tr.pdf 19 [in 4]; cung: L2-DB-03). Thái Thường "五行化气": không có hành (None).
HANH_CUNG = dict(zip(range(1, 10), "水土木木土金金土火"))
HANH_SAO = dict(zip(SAO, "水土木木土金金土火"))
HANH_MON = dict(zip(MON_9, "水土木木土金金土火"))  # Trung môn Thổ
HANH_CAN = dict(zip(CAN, "木木火火土土金金水水"))
HANH_THAN = {"符": "火", "蛇": "土", "阴": "水", "合": "木", "勾": "土", "常": None, "朱": "火", "地": "土", "天": "金",
             "白": "金", "元": "水"}
SINH = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}  # L3-NH-05
KHAC = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
# Địa chi gán vào cung (L0-LP-06); Trung 5 không có chi
CHI_CUNG = {"子": 1, "丑": 8, "寅": 8, "卯": 3, "辰": 4, "巳": 4, "午": 9, "未": 2, "申": 2, "酉": 7, "戌": 6, "亥": 6}


# ---- Bảng hằng dùng chung cho mọi phái (Đợt 3 audit 13/11/2026, gom 05/12/2026) ----
# Mỗi bảng chỉ có một bản ở đây; mô-đun khác giữ tên cũ nhưng trỏ vào chính đối tượng này (tests/test_co_so_bang.py quét
# bản chép). Chỗ các phái khác nhau có nguồn thì giữ riêng ở mô-đun của phái (danh sách có trang sách trong test đó).
CUNG_CHI = {p: "".join(c for c in CHI if CHI_CUNG[c] == p) for p in VONG_8}  # cung -> chi (L0-LP-06), theo vòng 8 cung
# Hành của 12 chi, tứ quý 辰 戌 丑 未 là Thổ. Cũng là hành đương lệnh của tháng theo 5 khí (L3D-VS-01; câu ca L3-VS-02;
# 余气 L5-QU-18). Bảng 4 mùa của CQ (l3_trang_thai.MUA, L3-VS-03: 辰 là Mộc) là bảng khác.
HANH_CHI = dict(zip(CHI, "水土木木土火火土金金土水"))
SINH_RA = {h: next(k for k in SINH if SINH[k] == h) for h in SINH}  # hành sinh ra hành h (bảng nghịch của SINH)
KHAC_RA = {h: next(k for k in KHAC if KHAC[k] == h) for h in KHAC}  # hành khắc hành h

# Quan hệ địa chi
XUNG_CHI = {c: CHI[(i + 6) % 12] for i, c in enumerate(CHI)}  # 六冲: chi thứ bảy
HOP_CHI = dict(zip(CHI, "丑子亥戌酉申未午巳辰卯寅"))  # 六合
LUC_HOP_CHI = frozenset(frozenset(p) for p in HOP_CHI.items())  # cặp lục hợp
TAM_HOP = ("申子辰", "亥卯未", "寅午戌", "巳酉丑")  # 三合 (mỗi chi ở đúng một bộ)
# 三刑: chi -> chi mà nó hình (子卯 hình nhau; 寅→巳→申→寅; 丑→戌→未→丑); 辰 午 酉 亥 tự hình
HINH_CHI = {"子": "卯", "卯": "子", "寅": "巳", "巳": "申", "申": "寅", "丑": "戌", "戌": "未", "未": "丑",
            "辰": "辰", "午": "午", "酉": "酉", "亥": "亥"}
HINH_CAP = frozenset(frozenset(p) for p in HINH_CHI.items())  # cặp hình không chiều (tự hình là tập một chi)
HAI_CHI = frozenset(frozenset(p) for p in ("子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌"))  # 六害

# Quan hệ thiên can
NGU_HOP = {frozenset("甲己"): "土", frozenset("乙庚"): "金", frozenset("丙辛"): "水", frozenset("丁壬"): "木",
           frozenset("戊癸"): "火"}  # 五合 -> hành hóa
HOP_CAN = {c: next(d for d in CAN if frozenset((c, d)) in NGU_HOP) for c in CAN}  # can -> can hợp
XUNG_CAN = frozenset(frozenset(p) for p in ("甲庚", "乙辛", "丙壬", "丁癸"))  # can xung

# Lục nghi: chi tuần thủ ẩn dưới nghi (戊 = 甲子, 己 = 甲戌 …, L1-TT-03)
CHI_TUAN_THU = dict(zip(NGHI_TUAN_THU, "子戌申午辰寅"))  # nghi -> chi tuần thủ
NGHI_TUAN = {z: n for n, z in CHI_TUAN_THU.items()}  # chi tuần thủ -> nghi
NGHI_XUNG = frozenset(frozenset((a, b)) for a in CHI_TUAN_THU for b in CHI_TUAN_THU
                      if XUNG_CHI[CHI_TUAN_THU[a]] == CHI_TUAN_THU[b])  # cặp nghi có chi tuần thủ xung: 戊辛, 己壬, 庚癸
KICH_HINH = {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}  # 六仪击刑: nghi -> cung bị hình (L3-KH-01, L3D-KH-01)

# Môn, kỳ
TAM_KY = frozenset("乙丙丁")
CAT_MON = frozenset("开休生")  # 三吉门 (L4-QU-05; TKCM)
# Môn–cung: 门克宫 = 迫, 宫克门 = 制, 门生宫 = 和, 宫生门 = 义 (L3D-MC-01, L3M-SK-03)
BUC_CHE_HOA_NGHIA = {"门克宫": "迫", "宫克门": "制", "门生宫": "和", "宫生门": "义"}


def doi_xung(cung: int) -> int | None:
    """Cung đối xung: tổng số bằng 10 (L2-DB-01); Trung 5 không có (L3-PP-02)."""
    return None if cung == 5 else 10 - cung


def buoc(cung: int, k: int) -> int:
    """Đi k bước theo số Lạc Thư từ cung (k âm là đi nghịch), qua cả Trung 5 (L2-PB-01)."""
    return (cung - 1 + k) % 9 + 1


def chieu(don: str) -> int:
    """Dương độn thuận (+1), âm độn nghịch (−1) (L1-AD-02)."""
    if don not in ("阳", "阴"):
        raise ValueError(f"độn phải là 阳 hoặc 阴, nhận {don!r}")
    return 1 if don == "阳" else -1


# ---- Thứ tự hiển thị cố định cho tập hợp (V1, audit 13/11/2026) ----
# Thứ tự của set / frozenset đổi theo hạt băm (PYTHONHASHSEED) mỗi lần Python khởi động, nên mọi chuỗi ghép từ tập hợp
# phải xếp trước, không thì cùng đầu vào ra chữ khác (vd "生/被生" ↔ "被生/生"). Xếp theo thứ tự truyền thống: can, chi,
# sao, môn, thần, quan hệ, vượng suy; phần còn lại theo chữ.
_THU_TU: dict = {}
for _x in (*CAN, *CHI, *SAO, *MON_9, *MON_8, *CUU_THAN["阳"], *CUU_THAN["阴"], *BAT_THAN,
           "生", "被生", "克", "被克", "比", "旺", "相", "休", "囚", "死", "废"):
    _THU_TU.setdefault(_x, len(_THU_TU))


def xep_tap(tap) -> list:
    """Danh sách phần tử theo thứ tự cố định: set / frozenset thì xếp (_THU_TU, rồi theo chữ); list, tuple, chuỗi giữ
    nguyên thứ tự tác giả viết."""
    if isinstance(tap, (set, frozenset)):
        return sorted(tap, key=lambda x: (_THU_TU.get(x, len(_THU_TU)), type(x).__name__, chuoi_on_dinh(x)))
    return list(tap)


def chuoi_on_dinh(x) -> str:
    """repr() nhưng tập hợp lồng bên trong được xếp (xep_tap) và khóa dict được xếp, để chuỗi không đổi theo hạt băm
    (kể cả tập lồng tập: khóa xếp dùng chính chuoi_on_dinh, không dùng str)."""
    if isinstance(x, (set, frozenset)):
        if not x:
            return "frozenset()" if isinstance(x, frozenset) else "set()"
        than = ", ".join(chuoi_on_dinh(y) for y in xep_tap(x))
        return f"frozenset({{{than}}})" if isinstance(x, frozenset) else f"{{{than}}}"
    if isinstance(x, tuple):
        return "(" + ", ".join(chuoi_on_dinh(y) for y in x) + ("," if len(x) == 1 else "") + ")"
    if isinstance(x, list):
        return "[" + ", ".join(chuoi_on_dinh(y) for y in x) + "]"
    if isinstance(x, dict):
        cap = sorted(((chuoi_on_dinh(k), v) for k, v in x.items()), key=lambda kv: kv[0])
        return "{" + ", ".join(f"{k}: {chuoi_on_dinh(v)}" for k, v in cap) + "}"
    return repr(x)

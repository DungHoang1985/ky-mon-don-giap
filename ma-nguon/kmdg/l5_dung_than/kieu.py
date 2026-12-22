"""Kiểu (Cau, Muc), hàm dựng câu C và hằng dùng chung của bảng mục dụng thần (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Cau:
    ma: str
    dk: tuple           # điều kiện (tuple dạng l5_quan_he.danh_gia)
    loi: str            # lời đoán, chữ theo ảnh
    khoa: str           # khóa OCR (liền, có ở trang)
    trang: int          # tr.pdf
    ghi_chu: str = ""


@dataclass(frozen=True)
class Muc:
    ma: str
    ten: str
    trang: int
    vai: dict           # tên vai → yếu tố (chuỗi hoặc tuple yếu tố)
    cau: tuple
    khoa: str           # khóa OCR của câu gán vai
    chu_v29: str = ""   # chú gần về 天乙 (V29)
    chu_khach: tuple = ()  # (vai chủ, vai khách) nếu mục tự định
    vai_theo_viec: tuple = ()  # ((việc, vai, yếu tố thay), …)
    dung_than: tuple = ()  # vai dùng làm dụng thần cho ứng kỳ UK-04
    ghi_chu: str = ""
    dot: str = "L5a"    # đợt nhập: "L5a" hoặc "L5b-6"… (quyển của L5b); ngày xem ảnh theo NGAY_ANH
    giai_cuu: tuple = ()  # ((mã GC, vai lấy cung, điều kiện, câu được giải, lời), …) — chỉ thêm ghi chú
    cap_nguoc: tuple = ()  # ((câu A, câu B, trạng thái, ghi chú), …) cặp câu ngược nghĩa khai tay; trạng thái và cách
    #                        đếm: cong_cu/dem_cap_nguoc.py (anh Dũng duyệt 08/11/2026). Chỉ để kiểm, không đổi luận đoán.
    uu_tien: tuple = ()    # ((câu thắng, câu thua, lý do kèm trang), …) L5-QU-15 (L-2b, anh Dũng duyệt 08/11/2026): cả hai
    #                        cùng áp thì câu thua chuyển sang không áp, điều kiện thiếu "bị câu thắng loại trừ"
    ket_hop: tuple = ()    # ((câu A, câu B, lời kết hợp kèm trang), …) L5-QU-16: cả hai cùng áp thì giữ cả hai, thêm lời
    #                        kết hợp vào canh_bao
    ta_sach: tuple = ()    # (phía ta "主" / "客", nguồn): sách định sẵn phía ta của mục → vai_ta ngược thì báo lỗi (anh Dũng
    #                        chốt 15/11/2026, kiểm chéo GC-03-a: 占访友 ta là khách, 占人来访 ta là chủ)


def C(ma, dk, loi, khoa, trang, ghi_chu=""):
    return Cau(ma, tuple(dk), loi, khoa, trang, ghi_chu)


CHT = "chua_ho_tro"
H = "hoac"
K = "khong_co"
QU13 = "伏吟/返吟 không kèm yếu tố = cả bàn (QU-13)"
PHAN_DA = dict(zip("甲乙丙丁戊己庚辛壬癸", "齐 东夷 楚 南蛮 韩魏 中州 秦 晋 燕 北狄".split()))
THAN_CR = {"元": "主民间多盗", "白": "主斗伤", "朱": "主刁讼", "蛇": "多异怪", "阴": "主奸淫", "合": "乃礼仪敦朴之俗",
           "勾": "多争田土之事"}
DUONG_TINH = ("sao:蓬", "sao:任", "sao:冲", "sao:辅")
AM_TINH = ("sao:英", "sao:芮", "sao:柱", "sao:心")
ANH = "chữ theo ảnh 05/11/2026"
Q6 = "L5b-6"
Q7 = "L5b-7"
Q8 = "L5b-8"
Q9 = "L5b-9"
Q10 = "L5b-10"
Q11 = "L5b-11"
Q12 = "L5b-12"
Q13 = "L5b-13"
NGAY_ANH = {"L5a": "05/11/2026", Q6: "06/11/2026", Q7: "06/11/2026", Q8: "06/11/2026", Q9: "06/11/2026",
            Q10: "06/11/2026", Q11: "06/11/2026", Q12: "06/11/2026", Q13: "06/11/2026"}
# L5b quyển 13 (tr.pdf 71–75), xem ảnh 06/11/2026
LAP_XUAN = ("boi_canh", "立春时刻")  # 占何方丰歉 「以立春时刻建起天地二盘」: người dùng cho biết bàn lập ở thời khắc 立春
CHAU = {1: "坎齐", 8: "艮燕", 3: "震未", 4: "巽吴", 9: "离楚", 2: "坤秦", 7: "兑赵", 6: "乾鲁卫", 5: "中宫周郑"}  # 九州, ảnh tr.pdf 71
PHUONG = {1: "正北", 2: "西南", 3: "正东", 4: "东南", 6: "西北", 7: "正西", 8: "东北", 9: "正南"}
SO = dict(zip(range(1, 10), "一二三四五六七八九"))
TU_MO = {2, 4, 6, 8}  # 「四墓」 = 4 cung chứa 辰戌丑未 (巽4, 坤2, 乾6, 艮8); CQ không định nghĩa; anh Dũng duyệt 08/11/2026


def MO_CAN(can):
    return ("chua_co_nguon", f"「墓」 của {can}: CQ chưa có bảng mộ của can ngoài tam kỳ (QU-07)")


def CANH_NOI(loai):
    """Cung 庚 của 庚格 (UK-01: ngày dương thiên 庚, ngày âm địa 庚) nội / ngoại (QU-05)."""
    return ("hoac", [("va", [("ngay", "阳"), (loai, "can:庚@thiên")]), ("va", [("ngay", "阴"), (loai, "can:庚@địa")])])


def MON_SAO(loai):
    """占人来请可去否: môn / sao ở cung hướng so hành với môn / sao ở cung 日干 (thiên, địa: mỗi lớp đúng một cung; ám can có thể
    ở hai cung vì 甲 đổi thành nghi, 'X_tai:' cần một cung → không xét ám, tôi tự chọn); một trong các cặp."""
    lop = ("thiên", "địa")
    return ("hoac", [(loai, "来门", f"mon_tai:nguoi:日干@{l}") for l in lop] +
            [(loai, "来星", f"sao_tai:nguoi:日干@{l}") for l in lop])
# SD-1 (10/12/2026): 「吉神 / 凶神」, 「吉星 / 凶星」, 「凶门」 theo L5-SD-05 (bảng kmdg/bang_tot_xau.py, dòng L5-SD-01…03); trước
# đó các câu này ChuaHoTro (「CQ không định nghĩa」). 「凶神凶格」: cả hai ở cùng cung (như 「吉门吉格」, L5-QU-06).
SD1 = "SD-1: nghĩa theo L5-SD-05"


def HUNG_TG(A):
    """「乘凶神凶格」 ở cung của A: thần xếp hung (L5-SD-03) và cách hung (L5-QU-06)."""
    return [("than_xep", A, "hung"), ("hung_cach", A)]


# L5b quyển 8 (tr.pdf 55–57), xem ảnh 06/11/2026
JUE = ("chua_co_nguon", "「绝」: CQ chưa có bảng (QU-07)")
# L5b quyển 6 (tr.pdf 46–51), xem ảnh 06/11/2026
THAN_JD = (("元", "为盗案", "如见元武为盗案"), ("白", "为命案", "白虎为命案"), ("朱", "印信", "朱雀印信"),
           ("蛇", "罣误", "腾蛇里误"), ("阴", "罢职", "太阴罢职"), ("合", "贪酷", "六合勾陈贪"), ("勾", "贪酷", "六合勾陈贪"))
SAO_XR = (("辅", "心性文雅", "天辅心性文雅"), ("任", "仁慈", "天任仁慈"), ("心", "心善正直", "天心心善正直"),
          ("禽", "忠厚", "天禽忠厚"), ("冲", "风厉", "天冲风厉"), ("英", "轰烈", "天英轰烈"), ("芮", "贪酷", "芮贪酷"),
          ("柱", "奸宄", "天柱奸究"), ("蓬", "大恶", "天蓬大恶"))
CAN_XR = dict(zip("甲乙丙丁戊己庚辛壬癸", "蛮 海外及东夷 楚 岱江淮南 韩魏中州河济 韩魏中州河济 秦 晋 燕赵 常山".split()))
ZF = ("「此时天上奇仪、星门克宫」: sách không nói xét cung nào (cung giờ? mọi cung?), cung nào là 「我」; 「旺禄得令」, "
      "「失令之地」 không định nghĩa")
L2 = "trước sửa L-2: yếu tố can cả ba lớp ở 2–3 cung, điều kiện 「một cặp bất kỳ」 (kiểm lại L5b 08/11/2026)"
# L-2b (anh Dũng duyệt 08/11/2026; bao-cao/PHUONG_AN_L2b_2026-11-08.md): lời kết hợp (L5-QU-16) và lý do ưu tiên (L5-QU-15)
L2B = "L-2b 08/11/2026"
KH_CAT_HUNG = ("cung có cả cách cát lẫn cách hung (xem điều kiện hai câu): theo tác giả, được nhưng không trọn, hoặc trước "
               "tốt sau xấu — CQ tr.pdf 55 「一有不吉，所求仅半」 (một phần không cát thì chỉ được một nửa); ví dụ 13 tr.pdf 259 "
               "「但恐终难全吉」 (e rằng rốt cuộc khó trọn tốt); ví dụ 15 tr.pdf 260 (bệnh giảm rồi mất)")
KH_HAI_PHAN = ("hai phần của vai cho kết quả trái nhau, sách không nói phần nào thắng: theo tác giả, được nhưng không trọn — "
               "CQ tr.pdf 55 「一有不吉，所求仅半」 (một phần không cát thì chỉ được một nửa); ví dụ 13 tr.pdf 259 "
               "「但恐终难全吉」 (e rằng rốt cuộc khó trọn tốt)")
UT_KHONG = "không vong rốt cuộc không thành, như 「落空亡者，终不得馆」 (tr.pdf 52, 占幕馆)"

"""Mục dụng thần CQ quyển 35b (L5c, tr.pdf 214–215): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from ..co_so import CAT_MON
from .kieu import C, H, Muc, NGAY_ANH
from .muc_q33 import MON_HUNG, _cap


# ===================== L5c quyển 35b (tr.pdf 214–215): 八门主事, 九星主事 — câu có điều kiện =====================
# Xem ảnh 300 dpi 09/11/2026. Bảng nên / không nên làm: kmdg/l5_loai_than_35.py (bảng tra, không gắn bàn). Anh Dũng duyệt
# 09/11/2026 (ô tích): 「X月日」 = tháng hoặc ngày; câu 有气 / 迫制 gắn vào môn, sao ở cung hướng người dùng nhập (như 本宫 quyển 33,
# L5-QU-20); 「合奇门」 = tam kỳ + môn cát cùng cung (L5-QU-06). 有气 = 旺相, 无气 = 休囚废 (L5-QU-07; tôi tự chọn).
Q35 = "L5c-35"
NGAY_ANH[Q35] = "09/11/2026"
TU_QUY = frozenset("辰戌丑未")  # 「四季」 = 4 tháng cuối mùa (tôi tự chọn, như bảng mùa L3-VS-03)


def THANG_NGAY(chi):
    """「X月日」: trụ tháng hoặc trụ ngày có chi thuộc tập (anh Dũng duyệt 09/11/2026)."""
    chi = frozenset(chi)
    return (H, [("tru_la", "月", chi), ("tru_la", "日", chi)])


# sao → ((chi lợi chủ, cung), (chi lợi khách, cung), sao chép theo 「与X星同」), theo ảnh tr.pdf 214–215
ZK = {
    "蓬": ((TU_QUY, {2, 5, 8}), ("申亥子", {9}), ""),
    "任": (("亥子寅卯", {3, 4}), (TU_QUY, {1}), ""),
    "冲": ((TU_QUY | frozenset("申酉"), {6, 7}), ("亥子寅卯", {2, 5, 8}), ""),
    "辅": (None, None, "冲"),
    "禽": (("亥子寅卯", {3, 4}), (TU_QUY, {1}), ""),
    "英": (("申酉亥子", {1}), ("寅卯巳午", {6, 7}), ""),
    "芮": (None, None, "任"),
    "柱": (("寅卯巳午", {9}), (TU_QUY | frozenset("申酉"), {3, 4}), ""),
    "心": (None, None, "柱"),
}
LOI_ZK = {  # (lời 利主, khóa, trang), (lời 利客, khóa, trang) — chữ theo ảnh
    "蓬": (("凡征战将兵辰戌丑未月日加二五八宫、利为主", "辰戌丑未月日加二五八宫", 214),
          ("申亥子月日加九宫、利为客，贪狼星也", "申亥子月日加九宫", 214)),
    "任": (("凡将兵亥子寅卯月日加三四宫、利为主", "凡将兵亥子寅", 214),
          ("辰戌丑未月日加一宫、利为客，左辅星也", "月日加一宫利为客左辅星也", 214)),
    "冲": (("凡征战四季申酉月日加六宫七宫、利为主", "四季申酉月日加六宫七宫", 214),
          ("亥子寅卯月日加二五八宫为客，禄存星也", "亥子寅卯月日加二五八宫为客", 214)),
    "禽": (("凡将兵征伐亥子寅卯月日加三四宫、利为主", "凡将兵征伐亥子寅卯月日加三四宫", 215),
          ("辰戌丑未月日加一宫、利为客，廉贞星也", "利为客廉贞星也", 215)),
    "英": (("凡征战申酉亥子月日加一宫，利为主", "申酉亥子月日加一宫", 215),
          ("寅卯巳午月日加六七宫，利为客，右弼星也", "月日加六七宫利为客", 215)),
    "柱": (("凡将兵征伐寅卯巳未月日加九宫，利为主", "月日加九宫利为主", 215),
          ("四季申酉月日加三四宫，利为客，破军星也", "四季申酉月日加三四宫", 215)),
}
KHOA_DONG = {"辅": ("凡将兵征伐与冲星同，文曲星也", "凡将兵征伐与冲星同", 215),
             "芮": ("凡将兵征伐与任星同，巨门星也", "与任星同巨门星也", 215),
             "心": ("凡将兵征伐，与柱星同，武曲星也", "兵征伐与柱星同", 215)}
GC_ZK = {"冲-客": "ảnh 「…加二五八宫为客」 không có 利 (bản chép ichingtrilogy cũng vậy): vẫn là 利为客 (song song 9 sao)",
         "柱-主": ("lời theo ảnh 「寅卯巳未」; điều kiện theo 「寅卯巳午」: bản khắc 1893 (殆知阁) và bản chép ichingtrilogy đều 午; "
                  "6 sao có câu riêng đều có tập chi 利主 / 利客 rời nhau, chỉ 未 làm giao (未 thuộc 「四季」 của 利客) → bản in 2013 "
                  "in sai (anh Dũng duyệt 09/11/2026, L5c lượt 5)"),
         "任-主": "ảnh 寅卯 (OCR 寅印)", "英-客": "ảnh 巳午 (OCR 已午)", "任-客": "ảnh 辰戌 (OCR 辰成)"}


def _cau_zk():
    ra = []
    for sao, (chu, khach, dong) in ZK.items():
        goc = sao if not dong else dong
        for vai, (chi, cung) in (("主", ZK[goc][0]), ("客", ZK[goc][1])):
            ma = f"DT-ZK-{sao}-{vai}"
            if dong:
                lg, _, _ = LOI_ZK[dong][0 if vai == "主" else 1]
                l0, k, tr = KHOA_DONG[sao]
                lg = lg.rsplit("，", 1)[0] if lg.endswith("星也") else lg  # bỏ tên sao Bắc Đẩu của sao gốc
                loi, gc = f"{l0}（{dong}：{lg}）", f"「与{dong}星同」: chép điều kiện của DT-ZK-{dong}-{vai}"
            else:
                loi, k, tr = LOI_ZK[sao][0 if vai == "主" else 1]
                gc = GC_ZK.get(f"{sao}-{vai}", "")
            if TU_QUY <= frozenset(chi) and ("四季" in loi):
                gc = "; ".join(filter(None, [gc, "「四季」 = 辰戌丑未 (tôi tự chọn)"]))
            ra.append(C(ma, [THANG_NGAY(chi), ("cung", f"sao:{sao}", set(cung))], loi, k, tr, gc))
    return tuple(ra)


HOP_KM = ("va", [("dac_ky", "本宫"), ("cat_mon", "本宫")])
CAT_MON_35 = CAT_MON  # co_so
GC_YQ = ("Vai: 本宫 = cung hướng người dùng nhập (L5-QU-20, như quyển 33); 门 / 星 = môn, sao thiên bàn ở cung đó. Không nhập hướng "
         "→ câu không xét được. 有气 = 旺相, 无气 = 休囚废 (L5-QU-07); 吉门 = 开休生, 凶门 = 伤杜景死惊 (L4-QU-05, như quyển 33); "
         "「合奇门」 = tam kỳ (ba lớp) và môn cát cùng ở cung đó (anh Dũng duyệt 09/11/2026)")
KN_YQ = ("không ngược nghĩa: câu môn (tr.pdf 214) và câu sao (tr.pdf 215) nói hai yếu tố khác nhau ở cùng hướng, sách viết hai "
         "đoạn riêng; máy bắt chữ 吉 (tôi tự chọn, L5c lượt 4 09/11/2026)")
GC_ZK_MUC = ("Câu 「凡征战 / 将兵…X月日加N宫，利为主 / 客」 của 九星主事: sao thiên bàn ở cung N và trụ tháng hoặc trụ ngày có chi X "
             "(anh Dũng duyệt 09/11/2026: 「月日」 = tháng hoặc ngày). Không cần hướng. 辅, 芮, 心 「与冲 / 任 / 柱星同」: chép điều kiện")

DS = [
    Muc("DT-YQ", "八门九星主事·有气", 214, {"本宫": "huong", "门": "mon_tai:huong", "星": "sao_tai:huong"}, (
        C("DT-YQ-迫", [("mon", "本宫", CAT_MON_35 | MON_HUNG), ("co_cach", "本宫", "L4-HC-25")], "右八门最怕迫制", "右八门最怕迫制",
          214, "「迫制」 = cách 门宫迫制 L4-HC-25 (迫: môn khắc cung, 制: cung khắc môn, L3-BC-01); chỉ 8 môn, 中 không tính "
          "(「八门」; tôi tự chọn)"),
        C("DT-YQ-吉有", [("cat_mon", "本宫"), ("vuong", "门")], "吉门有气益吉", "吉门有气益吉", 214),
        C("DT-YQ-吉无", [("cat_mon", "本宫"), ("suy", "门")], "（吉门）无气减吉", "无气减吉", 214),
        C("DT-YQ-凶有", [("mon", "本宫", MON_HUNG), ("vuong", "门")], "凶门有气益凶", "凶门有气益无气减", 214,
          "ảnh 益凶 (OCR rớt 凶)"),
        C("DT-YQ-凶无", [("mon", "本宫", MON_HUNG), ("suy", "门")], "（凶门）无气减凶", "凶门有气益无气减", 214,
          "ảnh 减凶 (OCR 减区)"),
        C("DT-YQ-星有", [("vuong", "星"), HOP_KM], "右九星有气而合奇门，吉者益吉，凶者减凶", "右九星有气而合奇门", 215),
        C("DT-YQ-星无", [("suy", "星"), ("khong_co", HOP_KM)], "若无气而不合奇门，则凶者益凶，吉者不吉", "若无气而不合奇门", 215),
    ), "右八门最怕迫制", dot=Q35, ghi_chu=GC_YQ, cap_nguoc=_cap(*[("DT-YQ-" + a, "DT-YQ-" + b, "khong_nguoc", KN_YQ) for a, b in (
        ("吉有", "星有"), ("吉有", "星无"), ("吉无", "星有"), ("吉无", "星无"))])),
    Muc("DT-ZK", "九星主事", 214, {}, _cau_zk(), "凡征战", dot=Q35, ghi_chu=GC_ZK_MUC),
]

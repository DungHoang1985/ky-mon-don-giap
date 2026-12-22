# -*- coding: utf-8 -*-
"""Số hóa đáp án kiểm thử L5 (dụng thần, chủ–khách, ứng kỳ) Phi Bàn từ Kỳ Môn Chỉ Quy → du-lieu-kiem-thu/CQ_L5_dap_an.csv.

Bốn lớp nguồn (cột lop), như đáp án L3, L4:
- quy-tac:   bảng của sách (CK-02, CK-02B, CK-04 25 ô, CK-04B, CK-07, nội/ngoại, lộc, can hợp, 阳星/阴星, phân dã)
- tac-gia:   lời luận của Chu Hạo Văn ở 25 ví dụ quyển 38 (vị trí, sinh khắc, nội/ngoại, vai dụng thần, chủ–khách,
             ứng kỳ 8 ví dụ) — kế hoạch KE_HOACH_L5_PHI_BAN.md mục 3a–3d
- hieu-dinh: chú của người hiệu đính / Lưu Kim Lượng (vd 14 「应为…泊艮」, tóm tắt ứng kỳ tr.pdf 246)
- tinh-chat: tính chất kiểm máy trên 1.080 bàn (mục 3e)
Cột khoa_ocr: cụm chữ như OCR trong CQ.md, để máy kiểm có thật ở trang ghi (liền nhau sau khi bỏ dấu câu, cho phép
câu vắt sang trang sau). chu_dung: chữ theo ảnh (xem ảnh 05/11/2026). Mã thoát 1 nếu khóa không thấy hoặc thiếu ô.

    python ma-nguon/cong_cu/so_hoa_l5_cq.py
"""
import csv
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "van-ban-sach" / "CQ" / "CQ.md"
RA = GOC / "du-lieu-kiem-thu" / "CQ_L5_dap_an.csv"
COT = ["ma", "lop", "loai", "vi_du", "doi_tuong", "dap_an", "tang", "bien_the", "trang_pdf", "trang_in", "khoa_ocr",
       "chu_dung", "khop", "ghi_chu"]
BO = re.compile(r"<br>|[\s，。、；：！？“”‘’「」『』（）()《》〈〉【】\[\]·…—\-,.;:!?\"'*|<>/#①②③④⑤]")


def chuan(s):
    return BO.sub("", s)


def doc_trang():
    txt = NGUON.read_text(encoding="utf-8")
    p = re.split(r"<!-- CQ \| trang-pdf (\d+) \| [^>]*-->", txt)
    return {int(p[i]): chuan(p[i + 1]) for i in range(1, len(p), 2)}


TRANG = doc_trang()
DS = []


def them(lop, loai, trang, khoa, dap_an, doi_tuong="", vi_du="", tang="", bien_the="", chu_dung="", ghi_chu=""):
    DS.append({"lop": lop, "loai": loai, "vi_du": vi_du, "doi_tuong": doi_tuong, "dap_an": dap_an, "tang": tang,
               "bien_the": bien_the, "trang_pdf": trang, "trang_in": trang - 15 if trang else "", "khoa_ocr": khoa,
               "chu_dung": chu_dung or khoa, "ghi_chu": ghi_chu})


# ===================== lớp quy-tac =====================
# CK-02 (tr.pdf 27, 30): quan hệ khách → chủ
for o, loi, cho, tr, khoa in [
    ("客生主", "为称意美满，进益多端", "主", 27, "如客生主为称意美满"),
    ("主生客", "为耗散迟延，凡事后吉", "客", 30, "主生客为耗散迟延凡事后吉"),
    ("主客比和", "行藏皆遂", "主客", 27, "主客比和行藏皆遂"),
    ("主克客", "为半实半虚，自败虚花，事为不果，惟战则得胜，求名得就", "主", 30, "惟战则得胜求名得就"),
    ("客克主", "事招惊恐，灾祸刑伤", "客", 30, "客克主事招惊恐灾祸刑伤"),
]:
    them("quy-tac", "ck02", tr, khoa, cho, o, chu_dung=loi)
for o, loi, cho, khoa in [
    ("客克主", "为客来伤主，战利为客", "客", "为客来伤主战利为客"),
    ("被生·主生客", "乃主生客，宜耀武扬威、进兵奏凯，客兵大胜", "客", "乃主生客宜耀武扬威"),
    ("主克客", "乃主伤其客，宜掩旗息鼓禁声而敌大胜", "主", "乃主伤其客宜掩旗息鼓禁声而敌大胜"),
    ("客生主", "是客来生主", "主", "是客来生主"),
]:
    them("quy-tac", "ck02b", 27, khoa, cho, o, chu_dung=loi)

# CK-04 (tr.pdf 29): 5 thế môn–cung × 5 quan hệ kỳ nghi; ô sách không nói: dap_an rỗng
CK04 = {
    "比和": {"天生地": ("主", "若天盘奇仪生地盘奇仪惟利"), "地克天": ("主", "若地盘克天盘为主亦吉"),
           "天克地": ("客", "若天盘奇仪克地盘奇仪为客兵大胜")},
    "门生宫": {"天生地": ("主", "若天盘奇仪又生合地盘者"), "地克天": ("主", "或地盘奇仪克天盘惟利为"),
            "天克地": ("", "为主兵谨防埋伏")},
    "门克宫": {"天克地": ("客", "或地盘生天盘为客兵百战百胜"), "地生天": ("客", "或地盘生天盘为客兵百战百胜"),
            "地克天": ("主", "谓之主先胜于客")},
    "宫克门": {"地克天": ("主", "若地盘奇仪克天盘奇仪或得天盘生地盘为主兵大"),
            "天生地": ("主", "若地盘奇仪克天盘奇仪或得天盘生地盘为主兵大")},
    "宫生门": {"地生天": ("客", "若地盘奇仪又生天盘奇仪或天盘克地盘者为客兵"),
            "天克地": ("客", "若地盘奇仪又生天盘奇仪或天盘克地盘者为客兵"),
            "天生地": ("主", "先加恩德以利诱之"), "地克天": ("主", "先加恩德以利诱之")},
}
DONG_CK04 = {"比和": "凡八门与宫比和", "门生宫": "凡八门生宫为客生主", "门克宫": "为客伤主",
             "宫克门": "凡为宫克门是主强客弱", "宫生门": "凡为宫生门是客强主弱"}
for mc in ("比和", "门生宫", "门克宫", "宫克门", "宫生门"):
    for kn in ("天生地", "地生天", "天克地", "地克天", "比和"):
        cho, khoa = CK04[mc].get(kn, ("", DONG_CK04[mc]))
        gc = "" if kn in CK04[mc] else "sách không nói ô này"
        if mc == "门生宫" and kn == "天克地":
            gc = "lời là lời răn cho phía chủ, không nói lợi bên nào"
        if mc == "宫克门" and kn == "地克天":
            gc = "sách in hai lời cùng điều kiện: 「为主兵大胜」 và 「主兵先胜，宜急回兵」"
        them("quy-tac", "ck04", 29, khoa, cho, f"{mc}×{kn}", ghi_chu=gc)
# CK-04B (tr.pdf 220)
for o, cho, khoa in [("宫生星门", "客", "宫生星门利客"), ("星门生宫", "主", "星门生宫利主"), ("宫克星门", "主", "宫克星门利主"),
                     ("星门克宫", "客", "星门克宫利客"), ("两相比和", "主客", "两相比和主客势均"),
                     ("一克一生", "主客", "一克一生主客互伤")]:
    them("quy-tac", "ck04b", 220, khoa, cho, o)
# CK-07 (tr.pdf 196)
for c in "甲乙丙丁戊":
    them("quy-tac", "ck07", 196, "甲乙丙丁戊为阳时", "客", f"giờ {c}", chu_dung="阳时利为客，宜先动，用上强")
for c in "己庚辛壬癸":
    them("quy-tac", "ck07", 196, "己庚辛壬癸为阴时", "主", f"giờ {c}", chu_dung="阴时利为主，宜后应，用下强")
# Nội / ngoại (tr.pdf 46, 54): dương độn 坎艮震巽 nội; âm độn ngược lại; Trung 5 không có
for don, khoa, tr in (("阳", "冬至后以坎", 46), ("阴", "阴遁以离坤兑乾为内为近", 54)):
    for p in range(1, 10):
        noi = {1, 8, 3, 4} if don == "阳" else {9, 2, 7, 6}
        them("quy-tac", "noi_ngoai", tr, khoa, "" if p == 5 else ("内" if p in noi else "外"), f"{don} cung {p}",
             ghi_chu="Trung 5: sách không xếp" if p == 5 else ("OCR in 、、 thay 艮" if tr == 46 else ""))
# Lộc (tr.pdf 20), can hợp (tr.pdf 20)
for c, z in zip("甲乙丙丁戊己庚辛壬癸", "寅卯巳午巳午申酉亥子"):
    them("quy-tac", "loc", 20, "甲在寅乙在卯丙戊在巳丁己在午庚在申辛在酉壬在亥癸在子", z, c)
for a, b in ("甲己", "乙庚", "丙辛", "丁壬", "戊癸"):
    them("quy-tac", "hop", 20, "甲己化土乙庚化金丙辛化水丁壬化木戊癸化火", b, a)
    them("quy-tac", "hop", 20, "甲己化土乙庚化金丙辛化水丁壬化木戊癸化火", a, b)
# 阳星 / 阴星 (chú ① tr.pdf 72, dùng cho 占胎息 tr.pdf 67 — tôi tự chọn)
for s in "蓬任冲辅":
    them("quy-tac", "am_duong_tinh", 72, "任冲辅为阳星", "阳", s, chu_dung="蓬任冲辅为阳星", ghi_chu="OCR in 莲 thay 蓬")
for s in "英芮柱心":
    them("quy-tac", "am_duong_tinh", 72, "英芮柱心为阴星", "阴", s)
them("quy-tac", "am_duong_tinh", 67, "惟天禽临坤为双生", "", "禽", ghi_chu="chú tr.pdf 72 không xếp 禽; 占胎息 tách riêng")
# Phân dã (tr.pdf 50)
for c, d in zip("甲乙丙丁戊己庚辛壬癸", "齐 东夷 楚 南蛮 韩魏 中州 秦 晋 燕 北狄".split()):
    them("quy-tac", "phan_da", 50, "甲齐乙东夷丙楚丁南蛮戊韩魏己中州庚秦辛晋王燕癸北狄", d, c, ghi_chu="OCR in 王 thay 壬")
# 庚格 (tr.pdf 54)
them("quy-tac", "canh_cach", 54, "阳日以庚下临之干主之", "địa can dưới thiên 庚", "ngày dương")
them("quy-tac", "canh_cach", 54, "阴日以庚上乘之千定之", "thiên can trên địa 庚", "ngày âm", chu_dung="阴日以庚上乘之干定之")
them("quy-tac", "canh_cach", 54, "乙庚为合不为格", "不格", "乙庚")

# ===================== lớp tac-gia: vị trí, sinh khắc (mục 3a) =====================
# (vd, tr.pdf, khóa OCR, [(loại, đối tượng, đáp án)]) — loại: vi_tri (yếu tố → cung), can (cung@lớp → can),
# than (cung@thiên/địa → thần), quan_he (cung A → cung B: 生/克)
VT = [
    (2, 247, "值符泊中客也", [("vi_tri", "值符", "5")]),
    (2, 247, "值使泊坎我也受中宫土克", [("vi_tri", "值使", "1"), ("quan_he", "5>1", "克")]),
    (3, 248, "天值符泊中我也", [("vi_tri", "值符", "5")]),
    (3, 248, "值使同伤门泊坎敌也受我宫中五土克", [("vi_tri", "值使", "1"), ("vi_tri", "mon:伤", "1"), ("quan_he", "5>1", "克")]),
    (4, 249, "天值符泊离我也", [("vi_tri", "值符", "9")]),
    (4, 249, "地值符同伤门泊中", [("vi_tri", "值符_dia", "5"), ("vi_tri", "mon:伤", "5")]),
    (7, 252, "符使同杜门天辅星泊干宫", [("vi_tri", "mon:杜", "6"), ("vi_tri", "值符", "6"), ("vi_tri", "值使", "6")]),
    (7, 252, "惜癸仪飞临加地丙克入", [("can", "6@thiên", "癸"), ("can", "6@địa", "丙")]),
    (8, 253, "值使同杜门芮星泊中", [("vi_tri", "值使", "5")]),
    (8, 253, "辛仪加丁", [("can", "5@thiên", "辛"), ("can", "5@địa", "丁")]),
    (9, 254, "值符同杜门泊震属木地坐壬水生之", [("vi_tri", "值符", "3"), ("vi_tri", "mon:杜", "3"), ("can", "3@địa", "壬"),
                                      ("quan_he", "3<địa壬", "被生")]),
    (9, 254, "又得天蓬飞临来生", [("vi_tri", "sao:蓬", "3")]),
    (9, 254, "虽天庚飞临", [("can", "3@thiên", "庚")]),
    (10, 255, "巽木克艮土为奴宫克主宫", [("vi_tri", "值符", "8"), ("vi_tri", "值使", "4"), ("quan_he", "4>8", "克")]),
    (10, 255, "盖时之值使临乙", [("can", "4@địa", "乙")]),
    (11, 256, "天庚加地乙克人", [("vi_tri", "值符", "6"), ("can", "6@thiên", "庚"), ("can", "6@địa", "乙")]),
    (11, 256, "以值使在辛", [("vi_tri", "值使", "1"), ("vi_tri", "mon:景", "1"), ("can", "1@địa", "辛")]),
    (12, 257, "开门官星同天心星辛仪泊坎生宫", [("vi_tri", "mon:开", "1"), ("can", "1@địa", "辛"), ("vi_tri", "sao:心", "1")]),
    (12, 257, "乙木旺奇同临受宫生", [("can", "1@thiên,ám", "乙")]),
    (13, 258, "又喜开门官星泊乾", [("vi_tri", "mon:开", "6")]),
    (13, 258, "天丁奇加地丁奇同到", [("can", "6@thiên", "丁"), ("can", "6@địa", "丁"), ("than", "6@thiên", "合"),
                               ("than", "6@địa", "合")]),
    (14, 259, "值符同伤门泊兑", [("vi_tri", "值符", "8"), ("vi_tri", "mon:伤", "8")]),
    (14, 259, "值使同惊门泊震宫为门迫", [("vi_tri", "值使", "3"), ("vi_tri", "mon:惊", "3"), ("buc", "3", "迫")]),
    (15, 260, "天芮病神泊巽病神受宫克应减", [("vi_tri", "sao:芮", "4"), ("cung_khac", "sao:芮", "克")]),
    (15, 260, "又嫌年命日干庚同死门飞入离宫", [("can", "9@thiên", "庚"), ("vi_tri", "mon:死", "9")]),
    (16, 261, "同聚坎一宫又得杜门天辅星同临", [("vi_tri", "值符", "1"), ("vi_tri", "值使", "1"), ("can", "1@thiên", "辛"),
                                     ("can", "1@địa", "丁"), ("vi_tri", "mon:杜", "1"), ("vi_tri", "sao:辅", "1")]),
    (17, 262, "值符主考泊坤庚加丙犯太白入荧", [("vi_tri", "值符", "2"), ("can", "2@thiên", "庚"), ("can", "2@địa", "丙")]),
    (17, 262, "幸值使帘官泊中坐太阴吉神乙奇士子同之", [("vi_tri", "值使", "5"), ("than", "5@địa", "阴"),
                                         ("can", "5@thiên,ám,địa", "乙")]),
    (18, 263, "值符泊震坐乙奇升殿得禄", [("vi_tri", "值符", "3"), ("can", "3@địa", "乙")]),
    (18, 263, "值使泊离得天乙奇暗伏生宫又得值符宫震木来生", [("vi_tri", "值使", "9"), ("can", "9@ám", "乙"),
                                              ("quan_he", "3>9", "生")]),
    (19, 264, "符使同伏坤宫", [("vi_tri", "值符", "2"), ("vi_tri", "值使", "2"), ("can", "2@thiên", "壬")]),
    (19, 264, "受死门芮星重重土克", [("vi_tri", "mon:死", "2")]),
    (20, 265, "值符泊艮居内界又得戊加戊助之", [("vi_tri", "值符", "8"), ("can", "8@thiên", "戊"), ("can", "8@địa", "戊")]),
    (20, 265, "值使泊震亦内界得壬加壬生之", [("vi_tri", "值使", "3"), ("can", "3@thiên", "壬"), ("can", "3@địa", "壬")]),
    (20, 265, "开门官星泊坎居内界", [("vi_tri", "mon:开", "1"), ("than", "1@thiên", "阴"), ("than", "1@địa", "阴")]),
    (20, 265, "又得庚加庚比助开门官星以生宫", [("can", "1@thiên", "庚"), ("can", "1@địa", "庚")]),
    (21, 266, "值使泊兑得辛加壬", [("vi_tri", "值使", "7"), ("can", "7@thiên", "辛")]),
    (21, 266, "又天芮为胎神泊中天盘得癸仪螣蛇神同临", [("vi_tri", "sao:芮", "5"), ("can", "5@thiên", "癸"),
                                          ("than", "5@thiên", "蛇")]),
    (22, 267, "天庚在坤加乙", [("can", "2@thiên", "庚"), ("can", "2@địa", "乙")]),
    (22, 267, "值使泊兑得壬加辛", [("vi_tri", "值使", "7"), ("can", "7@địa", "辛")]),
    (23, 268, "值符在离值使同景门书信泊中", [("vi_tri", "值符", "9"), ("vi_tri", "值使", "5"), ("vi_tri", "mon:景", "5")]),
    (23, 268, "庚格在兑天地同临", [("can", "7@thiên", "庚"), ("can", "7@địa", "庚")]),
    (25, 270, "值符泊中主也得戊加丙为青龙回首吉格地盘又坐九地神", [("vi_tri", "值符", "5"), ("can", "5@thiên", "戊"),
                                                    ("can", "5@địa", "丙"), ("than", "5@địa", "地")]),
    (25, 270, "值使泊坎贼也宫受我克地盘坐庚天白虎同伤门飞临", [("vi_tri", "值使", "1"), ("quan_he", "5>1", "克"),
                                                 ("can", "1@địa", "庚"), ("than", "1@thiên", "白"),
                                                 ("vi_tri", "mon:伤", "1")]),
    (25, 270, "值符飞来暗伏加临地庚为荧入白格", [("can", "1@ám", "丙")]),
]
for vd, tr, khoa, ds in VT:
    for loai, dt, da in ds:
        them("tac-gia", f"vt_{loai}", tr, khoa, da, dt, vi_du=str(vd),
             ghi_chu={(14, "值符"): "tác giả viết 兑; người hiệu đính chú 「应为…泊艮」: đáp án 8 theo lớp hiệu đính",
                      (15, "9@thiên"): "庚 là can ngày sinh người hỏi (V30 a): 「年命日干庚」"}.get((vd, dt), ""))
them("hieu-dinh", "vt_vi_tri", 259, "应为值符同伤门泊艮宫受门克", "8", "值符", vi_du="14")

# Nội / ngoại (lớp tác giả)
for vd, tr, khoa, cung, da in [(12, 257, "更喜坎为内界", 1, "内"), (13, 258, "又为内界", 6, "内"),
                               (20, 265, "值符泊艮居内界", 8, "内"), (20, 265, "值使泊震亦内界", 3, "内"),
                               (20, 265, "开门官星泊坎居内界", 1, "内"), (8, 253, "加以中五为阴阳分寄宫", 5, ""),
                               (17, 262, "但恐中五为半阴半阳之宫", 5, "")]:
    them("tac-gia", "noi_ngoai", tr, khoa, da, f"cung {cung}", vi_du=str(vd),
         ghi_chu="Trung 5: tác giả gọi nửa âm nửa dương, không nội không ngoại" if cung == 5 else "")

# ===================== lớp tac-gia: vai dụng thần (mục 3b) =====================
# (vd, tr.pdf, khóa, mục, vai, cung, việc, ghi chú)
VAI = [
    (7, 252, "盖武官专以杜门为官星", "DT-WV", "门", "6", "武官", "khớp 占文武升迁 「武官看杜门」"),
    (12, 257, "开门官星同天心星", "DT-ZR", "开", "1", "", ""),
    (13, 258, "又喜开门官星泊乾", "DT-CR", "开", "6", "", ""),
    (20, 265, "开门官星泊坎居内界", "DT-ZR", "开", "1", "", ""),
    (10, 255, "又值符为统帅天冲星为武士", "DT-TJ", "主帅", "8", "", "占投军 「值符为主帅」"),
    (10, 255, "又值符为统帅天冲星为武士", "DT-TJ", "武士", "8", "", "「同飞入艮」"),
    (15, 260, "天芮病神泊巽", "DT-BJ", "病神", "4", "", "DT-BJ-05 「落震、巽二宫，病神受克」"),
    (16, 261, "值符为主考值使为帘官辛日干为士子丁奇为文章", "DT-KC", "主考", "1", "", ""),
    (16, 261, "值符为主考值使为帘官辛日干为士子丁奇为文章", "DT-KC", "帘官", "1", "", "V29 (a) 天乙 = 值使"),
    (16, 261, "值符为主考值使为帘官辛日干为士子丁奇为文章", "DT-KC", "士子", "1", "", "V30 (b) can ngày 辛亥"),
    (16, 261, "值符为主考值使为帘官辛日干为士子丁奇为文章", "DT-KC", "文章", "1", "",
     "丁 địa bàn; lệch QU-01 thiên bàn (sửa L-2 08/11/2026: mã cho thiên 丁 cung 7); anh Dũng duyệt 08/11/2026 giữ PA1, "
     "ghi lệch đã biết (test xfail strict)"),
    (17, 262, "值符主考泊坤", "DT-KC", "主考", "2", "", ""),
    (17, 262, "幸值使帘官泊中", "DT-KC", "帘官", "5", "", "V29 (a)"),
    (17, 262, "乙奇士子同之", "DT-KC", "士子", "5", "", "V30 (b) can ngày 乙卯"),
    (23, 268, "值使同景门书信泊中", "DT-YX", "信", "5", "", "占远信 「以景门为信」"),
    (21, 266, "又天芮为胎神泊中", "DT-YS", "产母", "5", "", "tác giả coi 天芮 là thai; sách coi 天芮 là mẹ: khớp một phần"),
]
for vd, tr, khoa, muc, vai, cung, viec, gc in VAI:
    them("tac-gia", "vai", tr, khoa, cung, f"{muc}:{vai}", vi_du=str(vd), tang=viec, ghi_chu=gc)
# 贼来去 (vd 2, 25)
them("tac-gia", "zei", 247, "白入荧兮贼即来", "DT-ZL-08", "ap", vi_du="2", ghi_chu="太白入荧 ở cung 1, dương độn nội")
them("tac-gia", "zei", 247, "白入荧兮贼即来", "DT-ZL-09", "khong_ap", vi_du="2")
them("tac-gia", "zei", 270, "荧入白兮贼即去", "DT-ZL-10", "ap", vi_du="25", ghi_chu="荧入太白 ở cung 1, âm độn ngoại")
them("tac-gia", "zei", 270, "荧入白兮贼即去", "DT-ZL-11", "khong_ap", vi_du="25")

# ===================== lớp tac-gia: chủ–khách (mục 3c) =====================
# (vd, tr.pdf, khóa, yếu tố chủ, yếu tố khách, phía ta, ô CK-02 theo quan hệ khách → chủ)
for vd, tr, khoa, chu, khach, ta, o in [
    (2, 247, "值符泊中客也", "值使", "值符", "主", "客克主"),
    (3, 248, "天值符泊中我也", "值使", "值符", "客", "客克主"),
    (4, 249, "天值符泊离我也", "值符_dia", "值符", "客", "客生主"),
    (10, 255, "为奴宫克主宫", "值符", "值使", "主", "客克主"),
    (25, 270, "值符泊中主也", "值符", "值使", "主", "主克客"),
]:
    them("tac-gia", "chu_khach", tr, khoa, o, f"{chu}|{khach}|{ta}", vi_du=str(vd),
         ghi_chu="câu tổng 「此利客不利主课也」 không dùng làm đáp án máy" if vd == 4 else "")
them("tac-gia", "ck05", 257, "然盛占上院谒见客也", "客", "乙加辛@1", vi_du="11", ghi_chu="hung giữ nguyên")
them("tac-gia", "ck05", 257, "江自占补缺主也", "主", "乙加辛@1", vi_du="12", ghi_chu="「龙逃凶格，为主者不害」")

# ===================== lớp tac-gia: ứng kỳ (mục 3d) =====================
# (vd, tr.pdf, khóa, mốc, tầng, kết quả tác giả, dụng thần, ghi chú)
for vd, tr, khoa, moc, tang, kq, dt, gc in [
    (10, 255, "盖时之值使临乙故应乙酉日", "乙", "ngày", "乙酉", "", "lần gặp kế tiếp của 乙 là 乙亥 (+1); tác giả lấy lần thứ hai "
                                                         "(+11): chứng cứ ngược với 'lần kế tiếp'"),
    (11, 256, "其应酉日时者以值使在辛", "酉", "ngày", "癸酉", "", "辛 → 酉 theo 日禄方 (tôi suy ra)"),
    (11, 256, "其应酉日时者以值使在辛", "酉", "giờ trong ngày", "辛酉", "", ""),
    (12, 257, "应甲午者遁在开门辛仪也", "甲午", "ngày", "甲午", "mon:开", ""),
    (13, 258, "丁奇应丁日时也", "丁", "ngày", "丁未", "mon:开", ""),
    (14, 259, "命以天壬与丁合化又巳为值使故也", "丁巳", "tháng", "丁巳", "", "壬 hợp 丁 + chi giờ 巳"),
    (21, 266, "天辛正秉令决辛亥时必生", "辛", "giờ", "辛亥", "", "辛 thiên bàn ở cung Trực Sử"),
    (22, 267, "以庚格临乙值使在辛也", "乙", "ngày", "乙未", "", "庚格 庚加乙 (cờ)"),
    (22, 267, "以庚格临乙值使在辛也", "辛", "giờ trong ngày", "辛巳", "", ""),
    (23, 268, "决本日庚午时必到", "庚", "giờ", "庚午", "", "庚格 ngày âm: can trên địa 庚"),
]:
    them("tac-gia", "ung_ky", tr, khoa, kq, f"{moc}|{dt}", vi_du=str(vd), tang=tang, ghi_chu=gc)
them("hieu-dinh", "ung_ky", 246, "也看值使下所临之干或支", "UK-02", "值使下所临之干", ghi_chu="Lưu Kim Lượng tóm tắt")
them("hieu-dinh", "ung_ky", 259, "即当时的时支", "UK-03", "巳 = 时支", vi_du="14", ghi_chu="Lưu Kim Lượng chú vd 14")

# ===================== lớp tinh-chat (mục 3e) =====================
for dt, da in [("庚格 mỗi bàn", "đúng 1 can"), ("sinh khắc", "A sinh B ⇔ B được A sinh"),
               ("Trung 5", "không nội không ngoại"), ("时支宫", "= cung Trực Sử")]:
    them("tinh-chat", "tinh_chat", 0, "", da, dt)


def kiem():
    loi = []
    for d in DS:
        if not d["khoa_ocr"]:
            d["khop"] = ""
            continue
        p = int(d["trang_pdf"])
        k = chuan(d["khoa_ocr"])
        d["khop"] = "lien" if k in TRANG.get(p, "") + TRANG.get(p + 1, "") else ""
        if not d["khop"]:
            loi.append(f"{d['loai']} {d['doi_tuong']}: khóa '{d['khoa_ocr']}' không thấy liền ở tr.pdf {p}")
    dem = {}
    for d in DS:
        if d["lop"] in ("quy-tac", "tac-gia"):
            k = d["loai"] if d["lop"] == "quy-tac" or d["loai"] in ("ung_ky", "chu_khach") else "tg_" + d["loai"]
            dem[k] = dem.get(k, 0) + 1
    for loai, n in {"ck02": 5, "ck02b": 4, "ck04": 25, "ck04b": 6, "ck07": 10, "noi_ngoai": 18, "loc": 10, "hop": 10,
                    "phan_da": 10, "ung_ky": 10, "chu_khach": 5, "tg_noi_ngoai": 7}.items():
        if dem.get(loai) != n:
            loi.append(f"{loai}: {dem.get(loai)} dòng, cần {n}")
    return loi


def main():
    loi = kiem()
    for i, d in enumerate(DS, 1):
        d["ma"] = f"L5DA-{i:03d}"
    with RA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(DS)
    dem = {}
    for d in DS:
        dem[d["lop"]] = dem.get(d["lop"], 0) + 1
    print(f"CQ_L5_dap_an.csv: {len(DS)} dòng · " + " · ".join(f"{k} {v}" for k, v in dem.items()))
    for l in loi:
        print("  LỖI", l)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

# -*- coding: utf-8 -*-
"""Số hóa đáp án kiểm thử L4 (cách cục) Phi Bàn từ Kỳ Môn Chỉ Quy → du-lieu-kiem-thu/CQ_L4_dap_an.csv.

Bốn lớp nguồn (cột lop), như đáp án L3:
- quy-tac:   bảng của sách quyển 5 (81 ô thập can khắc ứng, 23 ô tam kỳ đáo cung, 27 câu của 3 bài ca)
- tac-gia:   lời luận của Chu Hạo Văn ở 25 ví dụ quyển 38 (18 câu gọi tên cách, 15 câu nêu cặp can)
- hieu-dinh: chú của người hiệu đính (vd 21 「当为辛加戊」)
- tinh-chat: tính chất của Phi Bàn đếm trên 1.080 bàn (KE_HOACH_L4_PHI_BAN.md mục 3c)

Hai cột chữ (bài học 05/11 "chữ OCR quyển 5 sai nhiều"):
- khoa_ocr: cụm chữ đúng như OCR trong CQ.md, để máy kiểm có thật ở đúng trang (liền nhau, sau khi bỏ dấu câu;
  không gộp chữ nhầm).
- chu_dung: chữ đúng theo ảnh trang (xem ảnh 05/11/2026: tr.pdf 41–45, 246–270).
Script tự kiểm: mỗi khoa_ocr phải có liền trong CQ.md ở trang ghi; số ô mỗi bảng đủ; trong đoạn 乙 của tam kỳ đáo
cung không có 到兑. Mã thoát 1 nếu sai.

    python ma-nguon/cong_cu/so_hoa_l4_cq.py
"""
import csv
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "van-ban-sach" / "CQ" / "CQ.md"
RA = GOC / "du-lieu-kiem-thu" / "CQ_L4_dap_an.csv"
COT = ["ma", "lop", "loai", "vi_du", "cung", "lop_can", "doi_tuong", "dap_an", "hieu_luc", "bien_the", "trang_pdf",
       "trang_in", "khoa_ocr", "chu_dung", "khop", "ghi_chu"]
BO = re.compile(r"<br>|[\s，。、；：！？“”‘’「」『』（）()《》〈〉【】\[\]·…—\-,.;:!?\"'*|<>/#]")
CUNG = {"坎": 1, "坤": 2, "震": 3, "巽": 4, "乾": 6, "兑": 7, "艮": 8, "离": 9}


def chuan(s):
    return BO.sub("", s)


def doc_trang():
    txt = NGUON.read_text(encoding="utf-8")
    p = re.split(r"<!-- CQ \| trang-pdf (\d+) \| [^>]*-->", txt)
    return {int(p[i]): p[i + 1] for i in range(1, len(p), 2)}


TRANG = doc_trang()
RA_DONG = []


def them(lop, loai, trang_pdf, khoa_ocr, chu_dung, dap_an, vi_du="", cung="", lop_can="", doi_tuong="", hieu_luc="",
         bien_the="", ghi_chu=""):
    RA_DONG.append({"lop": lop, "loai": loai, "vi_du": vi_du, "cung": cung, "lop_can": lop_can, "doi_tuong": doi_tuong,
                    "dap_an": dap_an, "hieu_luc": hieu_luc, "bien_the": bien_the, "trang_pdf": trang_pdf,
                    "trang_in": trang_pdf - 15 if trang_pdf else "", "khoa_ocr": khoa_ocr, "chu_dung": chu_dung,
                    "ghi_chu": ghi_chu})


# ---- quyển 5: thập can khắc ứng (tr.pdf 41–43, ảnh 05/11). (can trên, can dưới, tr.pdf, khóa OCR, tên theo ảnh) ----
# Tên: chữ sau 为 / 名为 / 名曰 / 曰. Ô 庚加壬 sách không đặt tên (tên rỗng).
KHAC_UNG = [
    ("戊", "戊", 41, "谓天盘戊加地盘戊，是为伏吟", "伏吟"),
    ("戊", "乙", 41, "戊加乙为青龙合灵", "青龙合灵"),
    ("戊", "丙", 41, "加丙为青龙返首", "青龙返首"),
    ("戊", "丁", 41, "加丁为青龙耀明", "青龙耀明"),
    ("戊", "己", 41, "加已为贵人人狱", "贵人入狱"),
    ("戊", "庚", 41, "加庚为值符飞宫", "值符飞宫"),
    ("戊", "辛", 41, "加辛为青龙折足", "青龙折足"),
    ("戊", "壬", 41, "加王为龙入天牢", "龙入天牢"),
    ("戊", "癸", 41, "加癸为青龙华盖", "青龙华盖"),
    ("乙", "戊", 41, "乙加戊为利阴害阳", "利阴害阳"),
    ("乙", "乙", 41, "加乙为日奇伏吟", "日奇伏吟"),
    ("乙", "丙", 41, "加丙为奇仪顺生", "奇仪顺生"),
    ("乙", "丁", 41, "加丁为奇仪相佐", "奇仪相佐"),
    ("乙", "己", 41, "加已为日奇人雾", "日奇入雾"),
    ("乙", "庚", 41, "加庚为日奇被刑", "日奇被刑"),
    ("乙", "辛", 41, "加辛为青龙逃走", "青龙逃走"),
    ("乙", "壬", 41, "加王为日奇入地", "日奇入地"),
    ("乙", "癸", 41, "加癸为华盖青龙", "华盖青龙"),
    ("丙", "戊", 41, "丙加戊为飞鸟跌穴", "飞鸟跌穴"),
    ("丙", "乙", 41, "加乙为日月并行", "日月并行"),
    ("丙", "丙", 41, "加丙为月奇孛师", "月奇孛师"),
    ("丙", "丁", 41, "加丁为星奇朱雀", "星奇朱雀"),
    ("丙", "己", 41, "加已为火人刑", "火孛入刑"),
    ("丙", "庚", 41, "加庚为荧入太白", "荧入太白"),
    ("丙", "辛", 41, "加辛为谋事成就", "谋事成就"),
    ("丙", "壬", 41, "加王为火人天罗", "火入天罗"),
    ("丙", "癸", 42, "加癸为华盖孛师", "华盖孛师"),
    ("丁", "戊", 42, "丁加戊为青龙转光", "青龙转光"),
    ("丁", "乙", 42, "加乙为人遁", "人遁"),
    ("丁", "丙", 42, "加丙为星随月转", "星随月转"),
    ("丁", "丁", 42, "加丁为奇入太阴", "奇入太阴"),
    ("丁", "己", 42, "加己为火人勾陈", "火入勾陈"),
    ("丁", "庚", 42, "加庚为年月日时格", "年月日时格"),
    ("丁", "辛", 42, "加辛名日朱雀人狱", "朱雀入狱"),
    ("丁", "壬", 42, "加王名日五神互合", "五神互合"),
    ("丁", "癸", 42, "加突名为朱雀投江", "朱雀投江"),
    ("己", "戊", 42, "己加戊名犬遇青龙", "犬遇青龙"),
    ("己", "乙", 42, "加乙名为墓神不明", "墓神不明"),
    ("己", "丙", 42, "加丙名日火地户", "火孛地户"),
    ("己", "丁", 42, "加丁名日朱雀入墓", "朱雀入墓"),
    ("己", "己", 42, "加已名为地户逢鬼", "地户逢鬼"),
    ("己", "庚", 42, "加庚名日刑格", "刑格"),
    ("己", "辛", 42, "加辛名日游魂入墓", "游魂入墓"),
    ("己", "壬", 42, "加王名地网高张", "地网高张"),
    ("己", "癸", 42, "加癸名日地刑元武", "地刑元武"),
    ("庚", "戊", 42, "庚加戊日太白天乙伏宫", "太白天乙伏宫"),
    ("庚", "乙", 42, "加乙为太白蓬星", "太白蓬星"),
    ("庚", "丙", 42, "加内为太白人荧", "太白入荧"),
    ("庚", "丁", 42, "加丁日亭亭之格", "亭亭之格"),
    ("庚", "己", 42, "加已名为刑格", "刑格"),
    ("庚", "庚", 42, "加庚日太白同宫", "太白同宫"),
    ("庚", "辛", 42, "加辛日白虎干格", "白虎干格"),
    ("庚", "壬", 42, "加王远行迷失道路", ""),
    ("庚", "癸", 42, "加奚名为大格", "大格"),
    ("辛", "戊", 42, "辛加成日困龙被伤", "困龙被伤"),
    ("辛", "乙", 42, "加乙日白虎猬狂", "白虎猖狂"),
    ("辛", "丙", 42, "加丙日干合孛师", "干合孛师"),
    ("辛", "丁", 42, "加丁日狱神得奇", "狱神得奇"),
    ("辛", "己", 42, "加己日人狱自刑", "入狱自刑"),
    ("辛", "庚", 42, "加庚日白虎出力", "白虎出力"),
    ("辛", "辛", 43, "加辛为伏吟天庭", "伏吟天庭"),
    ("辛", "壬", 43, "加王日凶蛇人狱", "凶蛇入狱"),
    ("辛", "癸", 43, "加癸日天牢华盖", "天牢华盖"),
    ("壬", "戊", 43, "王加戊名为蛇化龙", "蛇化龙"),
    ("壬", "乙", 43, "加日奇六乙名日格名小蛇", "小蛇"),
    ("壬", "丙", 43, "加月奇六丙名日水蛇人火", "水蛇入火"),
    ("壬", "丁", 43, "加星奇六丁名干合蛇刑", "干合蛇刑"),
    ("壬", "己", 43, "加已名日凶蛇人狱", "凶蛇入狱"),
    ("壬", "庚", 43, "加庚名日太白擒蛇", "太白擒蛇"),
    ("壬", "辛", 43, "加辛名日騰蛇相缠", "螣蛇相缠"),
    ("壬", "壬", 43, "加王名日蛇人地罗", "蛇入地罗"),
    ("壬", "癸", 43, "加癸名日幼女好淫", "幼女奸淫"),
    ("癸", "戊", 43, "癸加戊名日天乙会合", "天乙会合"),
    ("癸", "乙", 43, "加日奇六乙名日华盖蓬星", "华盖蓬星"),
    ("癸", "丙", 43, "加月奇六丙名日华盖李师", "华盖孛师"),
    ("癸", "丁", 43, "加星奇六丁名日騰蛇天矫", "螣蛇夭矫"),
    ("癸", "己", 43, "加已名日华盖地户", "华盖地户"),
    ("癸", "庚", 43, "加庚名日太白人网", "太白入网"),
    ("癸", "辛", 43, "加辛名日网盖天牢", "网盖天牢"),
    ("癸", "壬", 43, "加王名日复见騰蛇", "复见螣蛇"),
    ("癸", "癸", 43, "加日天网四张", "天网四张"),
]
GHI_CHU_KU = {
    ("戊", "戊"): "câu mở đầu 「六甲加六戊，谓天盘戊加地盘戊」",
    ("丙", "己"): "OCR rớt chữ 孛",
    ("己", "丙"): "OCR rớt chữ 孛",
    ("庚", "壬"): "sách không đặt tên ô này",
    ("壬", "乙"): "ảnh in 「名曰格名小蛇」",
    ("癸", "癸"): "OCR rớt chữ 癸",
}

# Tam kỳ đáo cung ứng khắc (tr.pdf 43–44, ảnh 05/11): (kỳ, cung, tr.pdf, khóa OCR, chữ đúng đầu câu)
UNG_CUNG = [
    ("乙", "乾", 43, "乙到乾：有人着黄衣至", "乙到乾：有人着黄衣至"),
    ("乙", "坎", 43, "到坎：有人着皂衣至", "到坎：有人着皂衣至"),
    ("乙", "艮", 43, "到良：有人着白衣至", "到艮：有人着白衣至"),
    ("乙", "震", 43, "到震：有渔猎人至", "到震：有渔猎人至"),
    ("乙", "巽", 43, "到翼：有白衣人骑马过", "到巽：有白衣人骑马过"),
    ("乙", "离", 43, "到离：有人着色衣为应", "到离：有人着色衣为应"),
    ("乙", "坤", 44, "到坤：有三五少妇至", "到坤：有三五少妇至"),
    ("丙", "乾", 44, "丙到乾：有披衣人至", "丙到乾：有披衣人至"),
    ("丙", "坎", 44, "到坎有警目人至", "到坎：有瞽目人至"),
    ("丙", "艮", 44, "到良：有人着青衣至", "到艮：有人着青衣至"),
    ("丙", "震", 44, "到震：有武人持军器至", "到震：有武人持军器至"),
    ("丙", "巽", 44, "到翼：有鼓声歌乐为应", "到巽：有鼓声歌乐为应"),
    ("丙", "离", 44, "到离：有黄黑飞鸟成队来为应", "到离：有黄黑飞鸟成队来为应"),
    ("丙", "坤", 44, "到坤：有皂衣人至", "到坤：有皂衣人至"),
    ("丙", "兑", 44, "到兑：有人持技并拿酒器", "到兑：有人持□并拿酒器"),
    ("丁", "乾", 44, "丁到乾，有人持刀刃至", "丁到乾：有人持刀刃至"),
    ("丁", "坎", 44, "到坎有人抱小儿来", "到坎：有人抱小儿来"),
    ("丁", "艮", 44, "到良：有人与小儿打狗为应", "到艮：有人与小儿打狗为应"),
    ("丁", "震", 44, "到震：有二女子着青衣至", "到震：有二女子着青衣至"),
    ("丁", "巽", 44, "到翼：有小儿骑马过，南方云起", "到巽：有小儿骑马过，南方云起"),
    ("丁", "离", 44, "到离：有足人或瞎眼人至", "到离：有蹶足人或瞎眼人至"),
    ("丁", "坤", 44, "到坤：有女人着青衣至", "到坤：有女人着青衣至"),
    ("丁", "兑", 44, "到兑有人抱文书印簿至", "到兑：有人抱文书印簿至"),
]

GHI_CHU_UC = {("丙", "兑"): "chữ sau 持 in mờ, không đọc chắc (OCR 技)", ("丁", "离"): "chữ 蹶 in mờ; OCR rớt chữ"}

# Ba bài ca (tr.pdf 44–45, ảnh 05/11): (loại, đối tượng, tr.pdf, khóa OCR, chữ đúng)
CA = [
    ("ca_thap_can", "甲", 44, "六甲时行遇贵人", "六甲时行遇贵人"),
    ("ca_thap_can", "乙", 44, "三教人逢乙奇神", "三教人逢乙奇神"),
    ("ca_thap_can", "丙", 44, "丙逢执器人骑马", "丙逢执器人骑马"),
    ("ca_thap_can", "丁", 44, "丁逢誉女礼相迎", "丁逢眷女礼相迎"),
    ("ca_thap_can", "戊", 44, "戊己阴阳人其伴", "戊己阴阳人其伴"),
    ("ca_thap_can", "己", 44, "戊己阴阳人其伴", "戊己阴阳人其伴"),
    ("ca_thap_can", "庚", 44, "庚辛王逢斗打人", "庚辛壬逢斗打人"),
    ("ca_thap_can", "辛", 44, "庚辛王逢斗打人", "庚辛壬逢斗打人"),
    ("ca_thap_can", "壬", 44, "庚辛王逢斗打人", "庚辛壬逢斗打人"),
    ("ca_thap_can", "癸", 44, "六癸山林隐逸士", "六癸山林隐逸士"),
    ("ca_cuu_tinh", "蓬", 44, "天蓬时逢贵人行，湖海人来有喜欣", "天蓬时逢贵人行，湖海人来有喜欣"),
    ("ca_cuu_tinh", "芮", 44, "天芮乡民或匠艺，僧道同行论世情", "天芮乡民或匠艺，僧道同行论世情"),
    ("ca_cuu_tinh", "冲", 44, "天冲相逢人渔猎", "天冲相逢人渔猎"),
    ("ca_cuu_tinh", "辅", 44, "辅贵阴人三五迎", "辅贵阴人三五迎"),
    ("ca_cuu_tinh", "禽", 44, "天禽农夫泥土匠", "天禽农夫泥土匠"),
    ("ca_cuu_tinh", "心", 44, "天心秀士作官人", "天心秀士作官人"),
    ("ca_cuu_tinh", "柱", 44, "天柱阴人争口舌", "天柱阴人争口舌"),
    ("ca_cuu_tinh", "任", 44, "天任运土阻行人", "天任运土阻行人"),
    ("ca_cuu_tinh", "英", 44, "天英火烛文纸赤，聘礼歌欢鼓乐声", "天英火烛文纸赤，聘礼歌欢鼓乐声"),
    ("ca_bat_mon", "休", 45, "休遇阴阳贵人，江湖游乐捕网宾", "休遇阴阳贵贱人，江湖游乐捕网宾"),
    ("ca_bat_mon", "生", 45, "生遇乡谈产业", "生遇乡谈产业"),
    ("ca_bat_mon", "伤", 45, "伤逢争讼斗争临", "伤逢争讼斗争临"),
    ("ca_bat_mon", "杜", 45, "杜逢逃避男共女，或遇山林乐饮人", "杜逢逃避男共女，或遇山林乐饮人"),
    ("ca_bat_mon", "惊", 45, "惊逢骂置年少妇，赌博贪淫斗闹声", "惊逢骂詈年少妇，赌博贪淫斗闹声"),
    ("ca_bat_mon", "景", 45, "景遇二人昼饮乐", "景遇二人昼饮乐"),
    ("ca_bat_mon", "开", 45, "开逢官贵老年人", "开逢官贵老年人"),
    ("ca_bat_mon", "死", 45, "死门病厄并游猎，又遇送枢白衣人", "死门病厄并游猎，又遇送柩白衣人"),
]


def quy_tac():
    for tren, duoi, tr, khoa, ten in KHAC_UNG:
        them("quy-tac", "khac_ung", tr, khoa, f"{tren}加{duoi}为{ten}" if ten else f"{tren}加{duoi}（无名）", ten,
             doi_tuong=f"{tren}加{duoi}", ghi_chu=GHI_CHU_KU.get((tren, duoi), ""))
    for ky, ten, tr, khoa, dung in UNG_CUNG:
        them("quy-tac", "ung_cung", tr, khoa, dung, CUNG[ten], doi_tuong=ky, ghi_chu=GHI_CHU_UC.get((ky, ten), ""))
    them("quy-tac", "ung_cung_khong_co", 43, "三奇到宫应克", "（乙到兑：书中无）", "7", doi_tuong="乙",
         ghi_chu="đoạn 乙 (tr.pdf 43–44, ảnh) không có 到兑; script kiểm bằng máy")
    for loai, dt, tr, khoa, dung in CA:
        them("quy-tac", loai, tr, khoa, dung, dung, doi_tuong=dt)


# ---- lời tác giả quyển 38 (ảnh tr.pdf 246–270, 05/11) ----
def tac_gia():
    T = "tac-gia"
    # 3a: tác giả gọi tên cách. dap_an = tên cách theo tiêu đề quyển 3–4 (L4-…); cung rỗng = cả bàn
    for vd, tr, khoa, dap, cung, lop_can, dt, hl, gc in [
        (2, 247, "值符泊中，客也，加地庚为飞宫格", "飞宫格", 5, "thiên/địa", "", "", ""),
        (2, 247, "又伏天庚加地丙，犯太白入荧凶格", "太白火荧", 1, "ám/địa", "庚加丙", "", "tác giả viết 太白入荧"),
        (4, 249, "又喜戊来飞伏，加丙成青龙回首吉格", "青龙回首", 9, "ám/địa", "戊加丙", "", ""),
        (4, 249, "飞乙加辛而成龙逃走凶格", "青龙逃走", 5, "thiên/địa", "乙加辛", "", ""),
        (4, 249, "得辛加丙为天地合", "天地奇仪相合", 9, "thiên/địa", "辛加丙", "合得吉门=thiếu",
         "cung có Kinh môn: tác giả vẫn gọi tên (L4-QU-04)"),
        (9, 254, "此时干克日干为五不遇", "五不遇时", "", "bàn", "", "", "giờ 壬 (Thủy) khắc ngày 丙 (Hỏa)"),
        (11, 256, "乙奇从局外飞来暗伏，加地辛成龙逃走凶格", "青龙逃走", 1, "ám/địa", "乙加辛", "", "cần V25 (a)"),
        (12, 257, "以上二课均犯乙加辛龙逃凶格", "青龙逃走", 1, "thiên/địa", "乙加辛", "", ""),
        (12, 257, "得癸加戊为天地合", "天地奇仪相合", 7, "thiên/địa", "癸加戊", "合得吉门=thiếu",
         "cung có Thương môn"),
        (13, 258, "此课初看伏吟", "伏吟", "", "bàn", "", "", "giờ 甲午: từ L3"),
        (14, 259, "值使同惊门泊震宫为门迫", "门宫迫制", 3, "môn/cung", "迫", "", "từ L3"),
        (15, 260, "惜天辛飞来暗伏，加地乙而成虎猖狂凶格", "白虎猖狂", 4, "ám/địa", "辛加乙", "", ""),
        (17, 262, "庚加丙犯太白入荧", "太白火荧", 2, "thiên/địa", "庚加丙", "", ""),
        (17, 262, "伏干格", "伏干格", "", "bàn", "", "",
         "bàn có: ám 庚 trên 乙 (can ngày) ở cung 1; tác giả viết liền câu về cung 2 nên chỉ kiểm 'bàn có'"),
        (18, 263, "值符泊震，坐乙奇升殿得禄", "三奇升殿", 3, "địa", "乙", "", ""),
        (18, 263, "值符泊震，坐乙奇升殿得禄", "奇游禄位", 3, "địa", "乙", "合吉门=thiếu", "cung có Tử môn"),
        (25, 270, "得戊加丙为青龙回首吉格", "青龙回首", 5, "thiên/địa", "戊加丙", "", ""),
        (25, 270, "又加丙，值符飞来暗伏，加临地庚为荧入白格", "荧入太白", 1, "ám/địa", "丙加庚", "", ""),
    ]:
        them(T, "tac_gia_cach", tr, khoa, khoa, dap, vd, cung, lop_can, dt, hl, ghi_chu=gc)
    # 3b: tác giả nêu cặp can, không gọi tên → ô khắc ứng (tên theo bảng quyển 5)
    for vd, tr, khoa, dt, cung, lop_can, ten, bt, gc in [
        (1, 246, "天庚加地庚", "庚加庚", 2, "thiên/địa", "太白同宫", "", ""),
        (7, 252, "惜癸仪飞临加地丙克入", "癸加丙", 6, "thiên/địa", "华盖孛师", "", ""),
        (8, 253, "辛仪加丁", "辛加丁", 5, "thiên/địa", "狱神得奇", "", ""),
        (9, 254, "虽天庚飞临，然生地壬水以生宫", "庚加壬", 3, "thiên/địa", "", "", "ô không tên"),
        (11, 256, "天庚加地乙克人", "庚加乙", 6, "thiên/địa", "太白蓬星", "", ""),
        (11, 256, "虽得天丁飞临加地辛", "丁加辛", 1, "thiên/địa", "朱雀入狱", "", ""),
        (13, 258, "本命日干辛加辛又同临", "辛加辛", 9, "thiên/địa", "伏吟天庭", "", ""),
        (13, 258, "天丁奇加地丁奇同到", "丁加丁", 6, "thiên/địa", "奇入太阴", "", ""),
        (14, 259, "虽得天壬加地癸可以生宫", "壬加癸", 3, "thiên/địa", "幼女奸淫", "", ""),
        (20, 265, "又得戊加戊助之", "戊加戊", 8, "thiên/địa", "伏吟", "", ""),
        (20, 265, "得壬加壬生之", "壬加壬", 3, "thiên/địa", "蛇入地罗", "", ""),
        (20, 265, "又得庚加庚比助开门官星以生宫", "庚加庚", 1, "thiên/địa", "太白同宫", "", ""),
        (22, 267, "天庚在坤加乙", "庚加乙", 2, "thiên/địa", "太白蓬星", "", ""),
        (23, 268, "庚格在兑，天地同临", "庚加庚", 7, "thiên/địa", "太白同宫", "", ""),
        (22, 267, "值使泊兑，得壬加辛", "壬加辛", 7, "ám/địa", "螣蛇相缠", "V25=b",
         "chỉ đúng khi ám can theo V25 (b); chứng cứ ngược của mặc định (a) (kế hoạch mục 7)"),
    ]:
        them(T, "tac_gia_cap", tr, khoa, khoa, ten, vd, cung, lop_can, dt, bien_the=bt, ghi_chu=gc)
    them("hieu-dinh", "tac_gia_cap", 266, "得辛加壬（当为辛加戊）", "得辛加壬（当为辛加戊）", "困龙被伤", 21, 7,
         "thiên/địa", "辛加戊", ghi_chu="tác giả in 辛加壬; người hiệu đính chú 当为辛加戊, bàn có 辛 trên 戊 ở cung 7")


# ---- tính chất đếm trên 1.080 bàn (kế hoạch mục 3c, V17 a, V25 a) ----
def tinh_chat():
    for dt, dap, gc in [
        ("相佐", "324", "giờ can 乙, 丙, 丁"),
        ("欢怡", "324", "thiên can 乙/丙/丁 ở cung tuần thủ"),
        ("飞宫格", "126", "giờ can 庚 và giờ 甲申"),
        ("伏宫格", "126", "thiên 庚 ở cung tuần thủ"),
        ("天网四张格", "126", "giờ can 癸 và giờ 甲寅"),
        ("9 ô khắc ứng thiên/địa", "1080", "mỗi bàn 9 cặp thiên/địa khác nhau từng đôi"),
    ]:
        them("tinh-chat", "tinh_chat", "", "", "", dap, doi_tuong=dt, ghi_chu=gc)


def kiem(d):
    if not d["khoa_ocr"]:
        return "khong-can"
    return "lien" if chuan(d["khoa_ocr"]) in chuan(TRANG.get(d["trang_pdf"], "")) else ""


def main():
    quy_tac()
    tac_gia()
    tinh_chat()
    loi = []
    for i, d in enumerate(RA_DONG, start=1):
        d["ma"] = f"L4DA-{i:03d}"
        d["khop"] = kiem(d)
        if not d["khop"]:
            loi.append(f"{d['ma']} tr.pdf {d['trang_pdf']}: không thấy 「{d['khoa_ocr']}」")
    dem = {}
    for d in RA_DONG:
        dem[d["loai"]] = dem.get(d["loai"], 0) + 1
    can = {"khac_ung": 81, "ung_cung": 23, "ung_cung_khong_co": 1, "ca_thap_can": 10, "ca_cuu_tinh": 9,
           "ca_bat_mon": 8, "tac_gia_cach": 18, "tac_gia_cap": 16, "tinh_chat": 6}
    for loai, n in can.items():
        if dem.get(loai) != n:
            loi.append(f"{loai}: có {dem.get(loai, 0)} dòng, cần {n}")
    if len({d["doi_tuong"] for d in RA_DONG if d["loai"] == "khac_ung"}) != 81:
        loi.append("khắc ứng: cặp can trùng")
    if len({(d["doi_tuong"], d["dap_an"]) for d in RA_DONG if d["loai"] == "ung_cung"}) != 23:
        loi.append("tam kỳ đáo cung: ô trùng")
    # đoạn 乙 của tam kỳ đáo cung (từ 乙到乾 tới 丙到乾) không có 到兑
    s = chuan(TRANG[43] + TRANG[44])
    doan = s[s.index(chuan("乙到乾")):s.index(chuan("丙到乾"))]
    if "到兑" in doan:
        loi.append("đoạn 乙 của tam kỳ đáo cung có 到兑")
    with RA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(RA_DONG)
    print(f"{RA.name}: {len(RA_DONG)} dòng · " + ", ".join(f"{k} {v}" for k, v in dem.items()))
    for l in loi:
        print("  LỖI", l)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

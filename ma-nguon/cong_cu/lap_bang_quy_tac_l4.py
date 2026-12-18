"""Lập bảng quy tắc L4 (cách cục) Phi Bàn theo Kỳ Môn Chỉ Quy → quy-tac/quy_tac_L4.csv.

Như bảng L3, các dòng L4 được trích tay (phiên 05/11/2026) từ CQ.md và ảnh trang quyển 3–5 (tr.pdf 31–45) và
lời luận 25 ví dụ quyển 38 (tr.pdf 246–270). Kế hoạch: KE_HOACH_L4_PHI_BAN.md (anh Dũng duyệt 05/11/2026).
Khóa tra lấy theo chữ OCR để kiem_quy_tac.py kiểm bằng máy; chữ đúng theo ảnh ghi ở cột nội dung, ghi chú.
Trang in CQ = tr.pdf − 15.

    python lap_bang_quy_tac_l4.py
"""
import csv
import sys
from pathlib import Path

from lap_bang_quy_tac import COT

GOC = Path(__file__).resolve().parents[2]
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh "
CHT = "Chưa đủ chữ để lập trình: mã báo ChuaHoTro, không đoán. "


def dong(ma, chu_de, chu_de_nho, noi_dung, vi_tri, khoa, trang_thai, ghi_chu="", nguon_phu="", bien_the="",
         gia_tri_bien_the="", sach="CQ", phai="Phi Bàn"):
    p = [int(x) for x in vi_tri.replace("tr.pdf ", "").replace("–", "-").split("-")]
    trang_in = "–".join(str(x - 15) for x in p)
    return {"ma": ma, "tang": "L4", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": phai, "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu, "trang_thai": trang_thai,
            "ghi_chu": ghi_chu, "nhap_goc": "trích tay 05/11/2026"}


QU = "L4 quy ước chung"
CC = "L4 cát cách (quyển 3)"
HC = "L4 hung cách (quyển 4)"
KU = "L4 thập can khắc ứng (quyển 5)"
A3 = ANH + "tr.pdf 31–36 (05/11)"
A4 = ANH + "tr.pdf 37–40 (05/11)"
A5 = ANH + "tr.pdf 41–45 (05/11)"
A38 = ANH + "tr.pdf 246–270 (05/11)"
DON = "V28"

DONG = [
    # ---- 2a. Quy ước chung ----
    dong("L4-QU-01", QU, "Nghĩa của 'X加Y'",
         "'X加Y' là can trên X ở cung có địa can Y. Can trên gồm thiên can và ám can.",
         "tr.pdf 41", "谓天盘戊加地盘戊", A5,
         "Ám can là lớp 'can trên': lời tác giả ví dụ 2, 4, 11, 15, 25.",
         "CQ tr.pdf 247 [in 232] 「又伏天庚加地丙」 | CQ tr.pdf 256 [in 241] 「乙奇从局外飞来暗伏加地辛」"),
    dong("L4-QU-02", QU, "Lớp can khi câu không nói lớp",
         "Câu nói rõ lớp (天…, 地…, 地盘…, 天上…) thì chỉ xét lớp đó. Câu không nói lớp (thăng điện, lộc vị, phong độn, "
         "thần độn, tam trá, ngũ giả, tam kỳ đáo cung) thì xét cả can trên, can dưới, ám can, ghi rõ lớp.",
         "tr.pdf 263", "坐乙奇升殿得禄", A38,
         "Anh Dũng duyệt 05/11/2026. Tác giả dùng can dưới (vd 18) và ám can (vd 5).",
         "CQ tr.pdf 250 [in 235] 「丁奇同辅星临开门」"),
    dong("L4-QU-03", QU, "Lớp thần",
         "'临' + tên thần là thần địa bàn; '乘' + tên thần là thần thiên bàn.",
         "tr.pdf 33", "又取地盘九地、太阴、六合三神助奇", A3,
         "Anh Dũng duyệt 05/11/2026. Ở địa độn sách tách 「临九地、太阴、六合」 với 「乘朱雀…」; tác giả viết "
         "「地盘又坐九地神」 (vd 25).",
         "CQ tr.pdf 31 [in 16] 「又看乘朱雀宜设词行诈间谍」 | CQ tr.pdf 270 [in 255] 「地盘又坐九地神」"),
    dong("L4-QU-04", QU, "Tên cách và điều kiện hiệu lực",
         "Tên cách theo câu 「为X」. Điều kiện viết sau câu đó (合吉门, 遇吉门, 忌迫墓, 惟忌奇墓刑迫) là điều kiện hiệu lực: "
         "hiện 'đủ' hoặc 'thiếu', không làm mất tên cách.",
         "tr.pdf 249", "得辛加丙为天地合", A38,
         "Tác giả gọi 「天地合」 khi cung có Kinh môn (vd 4) và Thương môn (vd 12); gọi 「升殿得禄」 khi cung có Tử môn (vd 18).",
         "CQ tr.pdf 257 [in 242] 「得癸加戊为天地合」 | CQ tr.pdf 36 [in 21] 「合得吉门」"),
    dong("L4-QU-05", QU, "Cát môn",
         "Cát môn là Khai, Hưu, Sinh. Trung môn không phải cát môn.",
         "tr.pdf 33", "凡事宜开休生三吉", A3),
    dong("L4-QU-06", QU, "Can Giáp",
         "Can 甲 (của trụ năm, tháng, ngày, giờ, hoặc ám can 甲) đổi thành nghi tuần thủ theo V13.",
         "tr.pdf 41", "六甲加六戊", A5, "V13 (a) nghi tuần thủ riêng là mặc định.", "", "V13", "a; b"),
    dong("L4-QU-07", QU, "Trung 5",
         "Xét cả Trung 5.",
         "tr.pdf 247", "值符泊中，客也，加地庚为飞宫格", A38,
         "Tác giả gọi tên cách ở cung 5: vd 2 (飞宫格), vd 4 (龙逃走), vd 25 (青龙回首).",
         "CQ tr.pdf 249 [in 234] 「飞乙加辛而成龙逃走凶格」 | CQ tr.pdf 270 [in 255] 「得戊加丙为青龙回首吉格」"),

    # ---- 2b. Cát cách, quyển 3 ----
    dong("L4-CC-01", CC, "天遁 (thiên độn)",
         "丙加丁 + Sinh môn. Hiệu lực: 「惟忌奇墓刑迫」 (tam kỳ nhập mộ, kích hình, môn bức cùng cung, theo L3).",
         "tr.pdf 31", "丙加丁，逢生门，为天遁", A3, "Câu ca giống lời giải.",
         "CQ tr.pdf 31 [in 16] 「丙合生门居丁上」 | CQ tr.pdf 33 [in 18] 「惟忌奇墓刑迫」", DON, "a; b"),
    dong("L4-CC-02", CC, "地遁 (địa độn)",
         "(a) 乙加己 + Khai môn + lâm Cửu Địa / Thái Âm / Lục Hợp (thần địa bàn). (b) câu ca: 乙加己 + Khai môn, "
         "không có điều kiện thần.",
         "tr.pdf 31", "乙加己，逢开门，临九地、太阴、六合，为地遁", A3, "",
         "CQ tr.pdf 31 [in 16] 「乙合开门临六己」", DON, "a; b"),
    dong("L4-CC-03", CC, "人遁 (nhân độn)",
         "(a) 丁加乙 + Hưu / Sinh + lâm Thái Âm. (b) câu ca: 丁 (mọi lớp) + Hưu + lâm Thái Âm.",
         "tr.pdf 31", "丁加乙，逢休生门，临太阴，为人遁", A3, "",
         "CQ tr.pdf 31 [in 16] 「丁与休门临太阴」", DON, "a; b"),
    dong("L4-CC-04", CC, "风遁 (phong độn)",
         "乙 (mọi lớp) + Khai / Hưu / Sinh + cung Tốn 4.",
         "tr.pdf 32", "乙奇合开休生吉门，临巽宫，为风遁", A3, "Câu ca không có phong độn: V28 (b) lấy như (a).", "",
         DON, "a; b"),
    dong("L4-CC-04A", CC, "风遁, câu phụ",
         "「又丙奇与开门临坤宫，宜祷祭风伯雨师」: sách không nói đây có phải phong độn hay không.",
         "tr.pdf 32", "又丙奇与开门临坤宫", A3, CHT + "Chỉ ghi chú."),
    dong("L4-CC-05", CC, "云遁 (vân độn)",
         "乙加辛 + Khai / Hưu / Sinh + cung Khôn 2.",
         "tr.pdf 32", "乙加辛，合开休生三吉门，临坤，为云遁", A3,
         "Trùng cặp với 青龙逃走 (HC-01): hai cách cùng hiện. Câu ca không có vân độn: V28 (b) lấy như (a).", "",
         DON, "a; b"),
    dong("L4-CC-06", CC, "龙遁 (long độn)",
         "(a) 乙加壬 + Khai / Hưu / Sinh + cung Khảm 1. (b) câu ca: 乙 (mọi lớp) + Hưu + cung Khảm 1.",
         "tr.pdf 32", "乙加壬，合开休生三吉门，临坎，为龙遁", A3, "",
         "CQ tr.pdf 31 [in 16] 「乙合休门临坎水」", DON, "a; b"),
    dong("L4-CC-07", CC, "虎遁 (hổ độn)",
         "(a) 乙加辛 + Hưu / Sinh + cung Cấn 8. (b) câu ca 「辛仪合生临艮丙」: 辛加丙 + Sinh + cung Cấn 8.",
         "tr.pdf 32", "乙加辛，逢休生门，临良，为虎遁", A3,
         "OCR in 良 thay 艮. Cách đọc câu ca: 「临艮丙」 = tới cung Cấn có địa can 丙.",
         "CQ tr.pdf 31 [in 16] 「辛仪合生临良丙」", DON, "a; b"),
    dong("L4-CC-08", CC, "神遁 (thần độn)",
         "丙 (mọi lớp) + Sinh môn + lâm Cửu Thiên (thần địa bàn).",
         "tr.pdf 32", "丙奇生门临九天，为神遁", A3, "Câu ca 「丙合生门合九天」: cùng điều kiện.",
         "CQ tr.pdf 31 [in 16] 「丙合生门合九天」", DON, "a; b"),
    dong("L4-CC-09", CC, "鬼遁 (quỷ độn)",
         "(a) 辛加丁 + Hưu / Sinh / Đỗ + cung Cấn 8 + lâm Cửu Địa. (b) câu ca: 丁 (mọi lớp) + Hưu + lâm Cửu Địa.",
         "tr.pdf 33", "辛加丁，逢休生杜门，临艮宫、九地，为鬼遁", A3, "",
         "CQ tr.pdf 31 [in 16] 「丁合休门临九地」", DON, "a; b"),
    dong("L4-CC-10", CC, "真诈 (chân trá)",
         "乙 / 丙 / 丁 (mọi lớp) + Khai / Hưu / Sinh + lâm Thái Âm.",
         "tr.pdf 33", "乙丙丁合开、休、生门，临太阴，为真诈", A3),
    dong("L4-CC-11", CC, "重诈 (trùng trá)",
         "乙 / 丙 / 丁 (mọi lớp) + Khai / Hưu / Sinh + lâm Cửu Địa.",
         "tr.pdf 33", "乙丙丁合开、休、生门，临九地，为重诈", A3),
    dong("L4-CC-12", CC, "休诈 (hưu trá)",
         "乙 / 丙 / 丁 (mọi lớp) + Khai / Hưu / Sinh + lâm Lục Hợp.",
         "tr.pdf 33", "乙丙丁合开、休、生门，临六合，为休诈", A3),
    dong("L4-CC-13", CC, "天假 (thiên giả)",
         "Cảnh môn + 乙 / 丙 / 丁 (mọi lớp) + lâm Cửu Thiên. Hiệu lực: 「忌迫墓」.",
         "tr.pdf 34", "景门合乙、丙、丁临九天，为天假", A3, "", "CQ tr.pdf 33 [in 18] 「忌迫墓，慎之」"),
    dong("L4-CC-14", CC, "地假 (địa giả)",
         "Đỗ môn + 丁 / 己 / 癸 (mọi lớp) + lâm Cửu Địa. Hiệu lực: 「忌迫墓」.",
         "tr.pdf 34", "杜门同丁、己、癸临九地，为地假", A3),
    dong("L4-CC-15", CC, "人假 (nhân giả)",
         "Kinh môn + 壬 (mọi lớp) + lâm Cửu Thiên. Hiệu lực: 「忌迫墓」.",
         "tr.pdf 34", "惊门同六王临九天，为人假", A3, "OCR in 王 thay 壬."),
    dong("L4-CC-16", CC, "鬼假 (quỷ giả)",
         "Tử môn + 丁 / 己 / 癸 (mọi lớp) + lâm Cửu Địa. Hiệu lực: 「忌迫墓」.",
         "tr.pdf 34", "己、癸临九地，为鬼假", A3, "Ảnh in 「死门同丁、己、癸」; OCR rớt chữ 丁 (thành 于)."),
    dong("L4-CC-17", CC, "物假 (vật giả)",
         "Thương môn + 丁 / 己 / 癸 (mọi lớp) + lâm Lục Hợp. Hiệu lực: 「忌迫墓」.",
         "tr.pdf 34", "伤门同丁、己、癸临六合，为物假", A3),
    dong("L4-CC-18", CC, "青龙回首 (thanh long hồi thủ)", "戊加丙.",
         "tr.pdf 34", "戊加丙，为龙回首", A3),
    dong("L4-CC-19", CC, "飞鸟跌穴 (phi điểu điệt huyệt)", "丙加戊.",
         "tr.pdf 34", "丙加戊，为鸟跌穴", A3),
    dong("L4-CC-20", CC, "三奇得使 (tam kỳ đắc sứ)",
         "「甲己日丙奇，乙庚日乙奇，丙辛日丙奇，丁壬日乙奇，戊癸日丁奇」: không nói kỳ phải ở đâu.",
         "tr.pdf 35", "甲己日丙奇，乙庚日乙奇", A3,
         CHT + "Câu ca quyển 1 cũng chưa nói kỳ ở thiên hay địa bàn.", "CQ tr.pdf 22 [in 7] 「乙逢犬马丙鼠猴」"),
    dong("L4-CC-21", CC, "玉女守门 (ngọc nữ thủ môn), phần giờ",
         "Giờ 庚午, 庚子, 己卯, 戊子 là giờ thủ môn.",
         "tr.pdf 35", "又如庚午、庚子、己卯、戊子，亦为守门时", A3),
    dong("L4-CC-21A", CC, "玉女守门, phần 「甲己时在丙…」",
         "「甲己时在丙，乙庚时在辛，丙辛时在乙，丁壬时在己，戊癸时在壬」: không nói can đó ở đâu, gặp gì.",
         "tr.pdf 35", "甲己时在丙，乙庚时在辛", A3, CHT),
    dong("L4-CC-21B", CC, "玉女守门, phần 4 giờ 「加临玉女」",
         "「又时遇乙卯、乙未、丙午、丁酉谓之值使，加临玉女」: không nói 'gia lâm ngọc nữ' là gì trên bàn.",
         "tr.pdf 35", "又时遇乙卯、乙未、丙午、丁酉谓之值使，加临玉女", A3, CHT),
    dong("L4-CC-22", CC, "天辅时 (thiên phụ thời)",
         "Ngày 甲己 giờ 己巳; ngày 乙庚 giờ 甲申; ngày 丙辛 giờ 甲午; ngày 丁壬 giờ 甲辰; ngày 戊癸 giờ 甲寅. Xét cả bàn.",
         "tr.pdf 35", "乙庚甲申不须疑", A3, "OCR in 「甲己之日己己时」: ảnh là 己巳."),
    dong("L4-CC-23", CC, "三奇升殿 (tam kỳ thăng điện)",
         "乙 ở Chấn 3, 丙 ở Ly 9, 丁 ở Đoài 7 (mọi lớp, L4-QU-02).",
         "tr.pdf 35", "乙奇到震，丙奇到离，丁奇到兑", A3),
    dong("L4-CC-24", CC, "奇游禄位 (kỳ du lộc vị)",
         "乙 ở Chấn 3, 丙 ở Tốn 4, 丁 ở Ly 9 (mọi lớp). Hiệu lực: 「合吉门」.",
         "tr.pdf 35", "丙奇到翼，丁奇到离，为本禄之位，合吉门", A3, "OCR in 翼 thay 巽."),
    dong("L4-CC-25", CC, "欢怡 (hoan di)",
         "Thiên can 乙 / 丙 / 丁 ở cung có Trực Phù địa bàn (cung tuần thủ).",
         "tr.pdf 35", "乙丙丁三奇，临六甲值符之宫，为欢怡", A3,
         "Lý do chọn cách đọc: ở cung Trực Phù thiên bàn, thiên can luôn là can giờ (hoặc nghi tuần thủ), nên tam kỳ "
         "chỉ đến được cung Trực Phù địa bàn."),
    dong("L4-CC-26", CC, "相佐 (tương tá)",
         "Trực Phù thiên bàn ở trên địa can 乙 / 丙 / 丁.",
         "tr.pdf 35", "本旬值符，加地盘三奇之上", A3, "Phi Bàn: chỉ xảy ra ở giờ 乙, 丙, 丁 (324/1.080 bàn)."),
    dong("L4-CC-27", CC, "天地奇仪相合 (thiên địa kỳ nghi tương hợp)",
         "乙庚, 丙辛, 丁壬, 戊癸, cả hai chiều (X加Y). Hiệu lực: 「合得吉门」.",
         "tr.pdf 36", "乙庚、丙辛、丁壬为奇，合戊癸", A3, "Tác giả gọi tắt 「天地合」 (vd 4, 12)."),
    dong("L4-CC-27A", CC, "天地奇仪相合, cặp 甲己",
         "Cặp 甲己: can Giáp luôn ẩn dưới nghi tuần thủ, không đứng riêng trên bàn.",
         "tr.pdf 36", "甲己为仪", A3, CHT),
    dong("L4-CC-28", CC, "交泰 (giao thái)", "乙加丁, 丁加丙. Hiệu lực: 「遇吉门」.",
         "tr.pdf 36", "乙奇加丁，丁奇加丙，遇吉门", A3),
    dong("L4-CC-29", CC, "天运昌气 (thiên vận xương khí)", "丁加乙. Hiệu lực: 「遇吉门」.",
         "tr.pdf 36", "六丁加六乙，为昌气", A3, "Trùng cặp với 人遁 (a)."),
    dong("L4-CC-30", CC, "门宫和义 (môn cung hòa nghĩa)",
         "和 = cung sinh môn, 义 = môn sinh cung (lấy từ L3-BC-02). Hiệu lực: 「遇吉门」.",
         "tr.pdf 36", "和者，宫生门也。义者，门生宫也", A3),

    # ---- 2c. Hung cách, quyển 4 ----
    dong("L4-HC-01", HC, "青龙逃走 (thanh long đào tẩu)", "乙加辛.", "tr.pdf 37", "六乙加辛，为龙逃走", A4),
    dong("L4-HC-02", HC, "白虎猖狂 (bạch hổ xương cuồng)", "辛加乙.", "tr.pdf 37", "六辛加乙，为虎猖狂", A4),
    dong("L4-HC-03", HC, "螣蛇妖矫 (đằng xà yêu kiểu)", "癸加丁.", "tr.pdf 37", "六癸加丁，为蛇妖矫", A4),
    dong("L4-HC-04", HC, "朱雀投江 (chu tước đầu giang)", "丁加癸.", "tr.pdf 37", "六丁加癸，为雀投江", A4),
    dong("L4-HC-05", HC, "太白火荧 (thái bạch hỏa huỳnh)", "庚加丙.", "tr.pdf 37", "六庚加丙，为白入荧", A4,
         "Tiêu đề in 「太白火荧」, lời giải 「为白入荧」; tác giả viết 「太白入荧」 (vd 2, 17)."),
    dong("L4-HC-06", HC, "荧入太白 (huỳnh nhập thái bạch)", "丙加庚.", "tr.pdf 37", "六丙加庚，为荧入白", A4),
    dong("L4-HC-07", HC, "飞宫格 (phi cung cách)", "Trực Phù thiên bàn ở trên địa can 庚.",
         "tr.pdf 38", "六甲值符加地庚，为飞宫格", A4, "126/1.080 bàn."),
    dong("L4-HC-08", HC, "伏宫格 (phục cung cách)",
         "Thiên can 庚 ở cung có Trực Phù địa bàn (cung tuần thủ).",
         "tr.pdf 38", "六庚加地甲值符，为伏宫格", A4, "126/1.080 bàn. Chỉ xét thiên can (kế hoạch mục 2c)."),
    dong("L4-HC-09", HC, "飞干格 (phi can cách)", "Can ngày (can trên) ở trên địa can 庚.",
         "tr.pdf 38", "日干加庚，为飞干格", A4),
    dong("L4-HC-10", HC, "伏干格 (phục can cách)", "庚 (can trên) ở trên địa can = can ngày.",
         "tr.pdf 38", "庚加日干，为伏干格", A4, "Tác giả dùng ám 庚 (vd 17)."),
    dong("L4-HC-11", HC, "大格 (đại cách)", "Thiên 庚 trên địa 癸 (câu nói rõ lớp).",
         "tr.pdf 38", "天庚加地癸", A4),
    dong("L4-HC-12", HC, "小格 (tiểu cách)", "Thiên 庚 trên địa 壬 (câu nói rõ lớp). Sách ghi thêm 「为天罗」.",
         "tr.pdf 38", "天庚加地壬，为天罗", A4),
    dong("L4-HC-13", HC, "刑格 (hình cách)", "庚 (can trên) trên địa 己.",
         "tr.pdf 38", "六庚加地已", A4, "OCR in 已 thay 己."),
    dong("L4-HC-14", HC, "悖格 (bội cách)", "丙 (can trên) ở trên địa can = can năm, tháng, ngày hoặc giờ.",
         "tr.pdf 39", "六丙加年月日时干", A4, "Chú ① cuối trang (lớp hiệu đính: 符悖, 飞悖) chỉ ghi nhận."),
    dong("L4-HC-15", HC, "年月日时格 (niên nguyệt nhật thời cách)",
         "庚 (can trên) ở trên địa can = can năm, tháng, ngày hoặc giờ.",
         "tr.pdf 39", "六庚加本年岁干、月干、日干、时干", A4),
    dong("L4-HC-16", HC, "天网四张格 (thiên võng tứ trương cách)",
         "Trực Phù thiên bàn trên địa 癸. Kèm 网高 (thiên 癸 ở cung 5–9) hoặc 网低 (thiên 癸 ở cung 1–4).",
         "tr.pdf 39", "六甲值符加地癸，为天网", A4, "126/1.080 bàn.",
         "CQ tr.pdf 39 [in 24] 「一二网低有路通」"),
    dong("L4-HC-17", HC, "地罗遮格 (địa la già cách)", "「天上六壬加时干六癸」: đọc được nhiều cách.",
         "tr.pdf 39", "天上六王加时干六突", A4, CHT + "OCR in 王, 突 thay 壬, 癸."),
    dong("L4-HC-18", HC, "五不遇时 (ngũ bất ngộ thời)",
         "Can giờ khắc can ngày, mọi trường hợp (không xét âm dương), theo chữ 「皆是」.",
         "tr.pdf 39", "时干克日干皆是", A4,
         "Ngũ hành của can thật (Giáp, Ất Mộc). Tôi tự chọn không xét âm dương; anh Dũng duyệt cùng kế hoạch 05/11/2026."),
    dong("L4-HC-19", HC, "六仪击刑 (lục nghi kích hình)", "Lấy từ L3-KH-01.",
         "tr.pdf 39", "甲子临震，甲成临坤", A4, "OCR in 成 thay 戌."),
    dong("L4-HC-20", HC, "三奇入墓 (tam kỳ nhập mộ)", "Lấy từ L3-NM-01 (V26).",
         "tr.pdf 39", "乙奇临坤，丙奇临乾", A4, "", "", "V26", "a; b; c"),
    dong("L4-HC-21", HC, "时干入墓 (thời can nhập mộ)", "Lấy từ L3-NM-02.",
         "tr.pdf 40", "此时百事不宜，出师出行尤忌", A4),
    dong("L4-HC-22", HC, "星门入墓 (tinh môn nhập mộ)", "Lấy từ L3-NM-03.",
         "tr.pdf 40", "伤杜冲辅入未", A4),
    dong("L4-HC-23", HC, "伏吟 (phục ngâm)", "Lấy từ L3-PP-01: cả bàn (sao, thần, môn đều ở cung gốc).",
         "tr.pdf 40", "星符门还加本宫，为伏吟", A4),
    dong("L4-HC-24", HC, "返吟 (phản ngâm)", "Lấy từ L3-PP-02: cả bàn.",
         "tr.pdf 40", "星符门加对冲之宫，为返吟", A4, "Phi Bàn V17 (a): 0/1.080 bàn."),
    dong("L4-HC-25", HC, "门宫迫制 (môn cung bức chế)", "Lấy từ L3-BC-01: 迫 (môn khắc cung), 制 (cung khắc môn).",
         "tr.pdf 40", "八门克宫为迫，宫克八门为制", A4),

    # ---- 2d. Thập can khắc ứng, quyển 5 ----
    dong("L4-KU-01", KU, "Khắc ứng can trên 戊", "戊 trên 9 can dưới: tên và nguyên văn (CQ_L4_dap_an.csv).",
         "tr.pdf 41", "六甲加六戊，谓天盘戊加地盘戊", A5,
         "Xét cả thiên can và ám can trên địa can (L4-QU-01). Tên trùng với cách quyển 3–4 nhưng là phần riêng."),
    dong("L4-KU-02", KU, "Khắc ứng can trên 乙", "乙 trên 9 can dưới.", "tr.pdf 41", "乙加戊为利阴害阳", A5),
    dong("L4-KU-03", KU, "Khắc ứng can trên 丙", "丙 trên 9 can dưới.", "tr.pdf 41–42", "丙加戊为飞鸟跌穴", A5),
    dong("L4-KU-04", KU, "Khắc ứng can trên 丁", "丁 trên 9 can dưới.", "tr.pdf 42", "丁加戊为青龙转光", A5),
    dong("L4-KU-05", KU, "Khắc ứng can trên 己", "己 trên 9 can dưới.", "tr.pdf 42", "己加戊名犬遇青龙", A5),
    dong("L4-KU-06", KU, "Khắc ứng can trên 庚", "庚 trên 9 can dưới. Ô 庚加壬 sách không đặt tên.",
         "tr.pdf 42", "庚加戊日太白天乙伏宫", A5, "OCR in 日 thay 曰 ở cả quyển 5."),
    dong("L4-KU-07", KU, "Khắc ứng can trên 辛", "辛 trên 9 can dưới.", "tr.pdf 42–43", "辛加成日困龙被伤", A5,
         "OCR in 成 thay 戊."),
    dong("L4-KU-08", KU, "Khắc ứng can trên 壬", "壬 trên 9 can dưới.", "tr.pdf 43", "王加戊名为蛇化龙", A5,
         "OCR in 王 thay 壬."),
    dong("L4-KU-09", KU, "Khắc ứng can trên 癸", "癸 trên 9 can dưới.", "tr.pdf 43", "癸加戊名日天乙会合", A5),
    dong("L4-KU-10", KU, "三奇到宫应克 (tam kỳ đáo cung ứng khắc)",
         "乙 7 cung (sách không in 乙到兑), 丙 8 cung, 丁 8 cung; không có Trung 5. Xét mọi lớp (L4-QU-02).",
         "tr.pdf 43–44", "三奇到宫应克", A5,
         "乙 ở Đoài 7 hoặc tam kỳ ở Trung 5: sách không có ô → báo ChuaCoNguon, không đoán."),
    dong("L4-KU-11", KU, "十干克应歌", "Câu ca 10 can (CQ_L4_dap_an.csv). Sách không nói áp vào yếu tố nào của bàn.",
         "tr.pdf 44", "六甲时行遇贵人", A5, "Hệ thống chỉ tra theo can, không gắn vào bàn."),
    dong("L4-KU-12", KU, "九星克应歌", "Câu ca 9 sao. Sách không nói áp vào yếu tố nào của bàn.",
         "tr.pdf 44", "天蓬时逢贵人行", A5, "Hệ thống chỉ tra theo sao, không gắn vào bàn."),
    dong("L4-KU-13", KU, "八门克应歌", "Câu ca 8 môn. Sách không nói áp vào yếu tố nào của bàn.",
         "tr.pdf 45", "江湖游乐捕网宾", A5, "Hệ thống chỉ tra theo môn, không gắn vào bàn."),
]


# L5c lượt 2 (09/11/2026): quyển 33 武侯玄机赋中篇 (tr.pdf 195–201) nêu lại định nghĩa các cách này kèm lời quân sự. Định nghĩa
# trùng → ghi nguồn phụ ở đây (không lập trùng); lời quân sự lập câu ở mục DT-VC, DT-VS (quy_tac_L5.csv). Bảng phân loại:
# bao-cao/PHAN_LOAI_L5C_Q33_2026-11-09.md. Chỗ quyển 33 khác L4 ghi ở ghi chú câu DT-VC (龙回首 / 鸟跌穴 lấy theo 值符, 鬼遁 ở 艮).
NGUON_PHU_33 = {
    "L4-HC-07": ((195, "值符加庚为天乙飞宫"), (199, "值符加庚为天乙飞宫格")), "L4-HC-06": ((195, "庚受丙克"),),
    "L4-HC-05": ((195, "此时贼兵必来"),), "L4-HC-01": ((195, "六乙加辛为青龙逃走"),),
    "L4-HC-02": ((195, "六辛加乙为白虎"), (198, "是辛金克乙木为上克下")), "L4-HC-11": ((196, "六庚加癸为大格"),),
    "L4-HC-13": ((196, "行兵伤残必遭败北"),), "L4-HC-12": ((199, "又为小格"),),
    "L4-HC-20": ((199, "故乙丙到乾为墓"), (200, "又值日时入墓")), "L4-HC-19": ((199, "皆为击刑"),),
    "L4-HC-18": ((199, "为五不遇时"),), "L4-HC-15": ((198, "年月日时干逢庚为格"),), "L4-HC-14": ((198, "颠倒难成"),),
    "L4-HC-08": ((199, "为天乙伏宫格"),), "L4-HC-04": ((199, "下克上遇交战"),), "L4-HC-03": ((200, "上克下主军宜固守"),),
    "L4-HC-23": ((196, "天地两盘奇仪星门皆同和"),), "L4-HC-24": ((196, "反吟事多反覆"),),
    "L4-CC-01": ((198, "下临六丁宫为天遁"),), "L4-CC-02": ((198, "又为乙奇得使"),), "L4-CC-03": ((198, "上临太阴为人遁"),),
    "L4-CC-09": ((196, "上临九地为鬼遁"),), "L4-CC-18": ((198, "为青龙回首木来生火"),), "L4-CC-19": ((198, "为飞鸟跌穴下生上"),),
    "L4-CC-27": ((197, "乙在庚上为乙庚相合"),), "L4-CC-27A": ((197, "两仪相合天地和同"),),
}
for _d in DONG:
    for _t, _k in NGUON_PHU_33.get(_d["ma"], ()):
        _d["nguon_phu"] = " | ".join(filter(None, [_d["nguon_phu"], f"CQ tr.pdf {_t} [in {_t - 15}] 「{_k}」"]))
assert all(any(d["ma"] == m for d in DONG) for m in NGUON_PHU_33)


def main():
    from lap_bang_quy_tac_l4_duong_ban import DONG_DB  # dòng L4D-… của Dương Bàn, nối sau các dòng Phi Bàn (12/11/2026)
    from lap_bang_quy_tac_l4_minh_phap import DONG_MP  # dòng L4M-… của Minh Pháp, nối sau cùng (lượt L4a, 06/12/2026)
    with (GOC / "quy-tac" / "quy_tac_L4.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(DONG + DONG_DB + DONG_MP)
    print(f"quy_tac_L4.csv: {len(DONG)} dòng Phi Bàn + {len(DONG_DB)} dòng Dương Bàn + {len(DONG_MP)} dòng Minh Pháp")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

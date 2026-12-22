# -*- coding: utf-8 -*-
"""Các dòng quy tắc L4 Minh Pháp, mã L4M-…: lượt L4a (06/12/2026) 正格 (MP-LD thiên 4) và 輔格 (thiên 5); lượt L4b (06/12/2026)
奇格 (thiên 6), 九遁 / 三道 / 三诈 / 五假, 81 遍干, 81 周游 (lớp người giảng MP-TXL, kế hoạch P1).

`lap_bang_quy_tac_l4.py` nối DONG_MP vào cuối quy-tac/quy_tac_L4.csv (sau Phi Bàn, Dương Bàn). MP-LD: trang in = tr.pdf.
Mã dùng trong ma-nguon/kmdg/l4_minh_phap.py. Chỗ sách không nói rõ (R1–R4, V21): bao-cao/kiem-toan-ai/2026-12-06-l4a-minh-phap/
QUYET_DINH.md (đo máy + kiểm toán độc lập, Claude chọn theo cách anh Dũng giao 06/12/2026); lượt L4b: QD_4B.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kiem_quy_tac import khoa_co_that  # noqa: E402

MAY = "Có vị trí (khóa khớp máy)"
TXL = "lớp người giảng MP-TXL 2024"
QD = "bao-cao/kiem-toan-ai/2026-12-06-l4a-minh-phap/QUYET_DINH.md"
QD_4B = "bao-cao/kiem-toan-ai/2026-12-06-l4b-minh-phap/QUYET_DINH.md"
CAN_SOAT = "Có vị trí (khóa khớp máy); " + TXL + "; Cần soát khi có bản đủ"


def dong(ma, chu_de_nho, noi_dung, trang, khoa, ghi_chu="", nguon_phu="", chu_de="L4M 正格", bien_the="",
         gia_tri_bien_the="", sach="MP-LD", trang_thai=MAY, luot="L4a"):
    a, b = (trang if isinstance(trang, tuple) else (trang, trang))
    lech = {"MP-LD": 0, "MP-TXL": 2}[sach]
    vi_tri = f"tr.pdf {a}" if a == b else f"tr.pdf {a}–{b}"
    trang_in = str(a - lech) if a == b else f"{a - lech}–{b - lech}"
    return {"ma": ma, "tang": "L4", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": "Minh Pháp", "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu, "trang_thai": trang_thai, "ghi_chu": ghi_chu,
            "nhap_goc": f"trích tay 06/12/2026 (lượt {luot})"}


def lap():
    cg = [
        dong("L4M-CG-01", "进茹 / 退茹", "Can thiên đứng ngay trước can địa trong vòng 甲乙…癸甲 (天盘戊加地盘己, 乙加丙, 丁加戊…) là 进茹, "
             "việc nên tiến; can thiên đứng ngay sau can địa (辛加庚, 乙加甲…) là 退茹, nên lui.", (13, 14), "戊己庚辛壬下癸",
             "Một ô có thể mang nhiều tên (R4, QUYET_DINH E5).", "MP-TXL tr.pdf 61 「紧密相连，天后地前」 (" + TXL + ")"),
        dong("L4M-CG-02", "前间 / 后间", "Can thiên cách can địa một can về phía trước (乙加丁, 壬加甲, 庚加壬, 癸加乙) là 前间: tiến giữa "
             "đường có người cản; cách một can về phía sau (丁加乙, 甲加壬, 壬加庚, 庚加戊) là 后间: lui gặp người quấy.", 14,
             "乙丁壬甲前间格"),
        dong("L4M-CG-03", "上合 / 下合", "Cặp ngũ hợp (甲己, 乙庚, 丙辛, 丁壬, 戊癸): can thiên thuộc 甲…戊 là 上合 (trên thân dưới, người "
             "dưới tốt), thuộc 己…癸 là 下合 (dưới kính trên). Quan hệ lấy từ L3M-XH-01.", 14, "上合乙庚甲与己"),
        dong("L4M-CG-04", "合土 / 合金 / 合水 / 合木 / 合火", "Cặp ngũ hợp mang tên theo hành hóa: 甲己 合土 (nông, xây), 乙庚 合金 "
             "(tiền, binh quyền), 丙辛 合水 (phiêu bạt, dâm tư), 丁壬 合木 (buôn bán), 戊癸 合火 (văn thư, mưu kế).", 14,
             "合土耕种宜农圃"),
        dong("L4M-CG-05", "正冲 / 背冲", "Cặp can xung (甲庚, 乙辛, 丙壬, 丁癸): địa khắc thiên là 正冲 (đối mặt giao phong), thiên khắc "
             "địa là 背冲 (đánh sau lưng). Quan hệ lấy từ L3M-XH-02.", 14, "正冲庚上忽加甲",
             "Lệch có tên với bảng người giảng MP-TXL tr.pdf 61 「正冲 天盘木水，地盘金火」 (đảo 正冲 / 背冲 ở cặp 丙壬, 丁癸): máy theo MP-LD (sách chủ đạo); kiểm lại lượt 5 (06/12/2026)."),
        dong("L4M-CG-06", "金冲 / 木冲 / 火冲 / 水冲", "Cặp can xung mang tên theo hành can thiên: 庚加甲, 辛加乙 金冲; 甲加庚, 乙加辛 "
             "木冲; 丙加壬, 丁加癸 火冲; 壬加丙, 癸加丁 水冲.", 14, "金冲先要扬威武",
             "Chú ghi 「甲（戊）」: chữ trong ngoặc của người chép; máy chỉ xét 甲 khi Giáp ẩn (L3M-SK-02, R1)."),
        dong("L4M-CG-07", "支破", "Cặp nghi có tàng chi xung (庚癸, 壬己, 戊辛, hai chiều): mưu việc không thành, hao tài. Lấy từ L3M-XH-04.",
             15, "支破即如庚见癸"),
        dong("L4M-CG-08", "耗气 / 夺权 / 交阴 / 交阳 / 得母 / 获父 / 乘权 / 倚势", "Can thiên sinh can địa: dương – dương 耗气, âm – âm "
             "夺权, dương trên âm 交阴, âm trên dương 交阳. Can địa sinh can thiên: dương trên âm 得母, âm trên dương 获父, dương – dương "
             "乘权, âm – âm 倚势.", (15, 16), "耗气丙宫加六戊",
             "Mỗi tên có 5 cặp ví dụ trong lời chú; test chép đủ các cặp."),
        dong("L4M-CG-09", "外 / 内: 侵 害 制 乱", "Thiên khắc địa là 外, địa khắc thiên là 内; âm bị dương khắc là 侵, dương bị âm khắc "
             "là 害, dương bị dương khắc là 制, âm bị âm khắc là 乱 (外侵, 外害, 外制, 外乱, 内侵, 内害, 内制, 内乱).", 16,
             "乙上加庚外侵局",
             "Bảng tr.pdf 17 ô thiên 乙 / địa 庚 ghi 「外侵」, câu ca nguyên văn 「庚上加乙内侵局」 → máy theo câu ca (QUYET_DINH P6 "
             "của kế hoạch)."),
        dong("L4M-CG-10", "入墓", "Can thiên bàn nhập mộ (bảng cung mộ theo V45): việc trì trệ, bệnh nặng; chờ năm tháng ngày giờ xung mộ. "
             "Lấy từ L3M-NM-01 / 02.", 16, "又有一般入墓诀"),
        dong("L4M-CG-11", "空 (主空, 没首, 失中, 无绪, 年命空, can không)", "Không vong theo tuần giờ: 地乙 không là 主空 (濡属), 天乙 "
             "không là 没首, Trực Sử không là 失中, can giờ thiên bàn không là 无绪, năm mệnh không; nghi không của tuần (干空). Lấy từ "
             "L3M-TK-02, L3M-TK-04.", (16, 17), "主空主人心虚诈", "", "MP-TXL tr.pdf 62 nhóm 「乘空格」 (" + TXL + ")"),
        dong("L4M-CG-12", "击刑", "Lục nghi kích hình (bảng cung theo V44): hình ngục thị phi; can giờ, năm mệnh kỵ nhất. Lấy từ "
             "L3M-KH-01 / 02.", 17, "六仪击刑更为凶"),
    ]
    pc = [
        dong("L4M-PC-01", "辅格 甲乙", "甲乙 cùng cung (甲加乙, 乙加甲): ở 3, 4 曲直; ở 1 胎息 (获生); ở 2, 5, 8 兴创; ở 6, 7 罹伐; ở 9 "
             "焚林. 甲 chỉ có khi Giáp ẩn (L3M-SK-02; địa bàn theo R1).", 18, "甲乙若逢三与四", "R1: QUYET_DINH E2.",
             chu_de="L4M 辅格"),
        dong("L4M-PC-02", "辅格 丙丁", "丙丁 cùng cung: ở 9 炎上; ở 1 掩目 (bảng tr.20: 灭光); ở 2, 5, 8 失光; ở 3, 4 增辉; ở 6, 7 斗 "
             "(bảng: 争斗).", 18, "丙丁同来离九宫", chu_de="L4M 辅格"),
        dong("L4M-PC-03", "辅格 戊己", "戊己 cùng cung: ở 2, 5, 8 稼穑; ở 1 迫水; ở 3, 4 坏体; ở 6, 7 绝精; ở 9 变象.", (18, 19),
             "戊己忽临五八二", chu_de="L4M 辅格"),
        dong("L4M-PC-04", "辅格 庚辛", "庚辛 cùng cung: ở 6, 7 从革; ở 1 泄津; ở 2, 5, 8 扬威; ở 3, 4 逢刃; ở 9 闭口 (bảng: 结怨).", 19,
             "庚辛居于六七地", "R2 扬威: câu ca 「庚辛八二游巡五」 và bảng tr.20 (hàng 土宫) → 2, 5, 8; chú 「至二五宫」 coi là chép sót "
             "(QUYET_DINH E3).", chu_de="L4M 辅格"),
        dong("L4M-PC-05", "辅格 壬癸", "壬癸 cùng cung: ở 1 润下; ở 2, 5, 8 绝迹; ở 3, 4 败源; ở 6, 7 通关; ở 9 灭润.", 19,
             "壬癸并临于坎北", chu_de="L4M 辅格"),
        dong("L4M-VD-01", "旺动", "Tên cách cho 旺動 của kỳ nghi, môn, sao, thần (bảng 旺動章; ở cung can giờ thiên bàn cũng 旺; phục / phản "
             "ngâm thì không). Lấy từ L3M-VS-01.", 20, "又有一般旺动章", "", "MP-TXL tr.pdf 65 「神旺动」, 「门旺动」 (" + TXL + ")",
             chu_de="L4M 辅格"),
        dong("L4M-LT-01", "六親", "Lấy can giờ thiên bàn làm trung tâm; can thiên bàn của cung sinh can giờ là 父母, khắc can giờ là 官鬼, "
             "can giờ khắc là 妻财, can giờ sinh là 子孙, cùng hành là 兄弟.", 21, "生于时干即为父",
             "Cung chứa chính can giờ không xét (quy ước của máy, không phải chữ sách; QUYET_DINH E4).",
             chu_de="L4M 辅格"),
        dong("L4M-LT-02", "六親格", "Cung (khác cung can giờ) có can thiên bàn 旺 mang tên theo lời chú: 父母 → 父健 (甲乙), thêm 母顺 "
             "khi can âm (乙); 兄弟 → 兄夺 (can dương, 丙 với giờ 丁), 弟争 (can âm, 丁 với giờ 丙); 妻财 → 妻动; 子孙 → 子孙作 (戊己), thêm "
             "子任 khi can âm (己); 官鬼 → 鬼缠 (壬, can dương), 官扰 (癸, can âm).", 21, "父健文书与音信",
             "R3: 旺 = 旺動 của can thiên bàn (L3M-VS-01); 旺 theo tháng không lập (98 % số bàn có, mất nghĩa cách) (QUYET_DINH E4).",
             "MP-TXL tr.pdf 65: tên 财摇, 孙作 tách cặp theo âm dương (" + TXL + "; máy không dùng)", chu_de="L4M 辅格"),
        dong("L4M-LT-03", "年命值X", "Can năm sinh trên thiên bàn đối với can giờ thiên bàn: 年命值父 (lao lực), 值鬼 (tai họa, khẩu "
             "thiệt), 值财 (tài thuận), 值子 (yên ổn), 值兄 (hao tài, bực tức).", 21, "年命值父多劳碌", chu_de="L4M 辅格"),
        dong("L4M-PP-01", "伏吟格", "Sao, môn về cung gốc (天蓬 ở 1, 景门 ở 9) hoặc can thiên trùng can địa (戊加戊): chỉ nên tĩnh. Lấy từ "
             "L3M-VS-04.", 21, "蓬星坎兮景门九", chu_de="L4M 辅格"),
        dong("L4M-PP-02", "反吟格", "Sao, môn ở cung đối xung cung gốc (天蓬 ở 9, 生门 ở 2) hoặc cặp nghi tàng chi xung (戊加辛): việc "
             "phản phúc. Lấy từ L3M-VS-04.", 21, "蓬加离位生加二", chu_de="L4M 辅格"),
        dong("L4M-MC-01", "被迫 / 受制 / 交和", "Môn khắc cung 被迫 (开门 ở 3); cung khắc môn 受制 (休门 ở 2, 5, 8); môn sinh cung "
             "交和 (伤门 ở 9). Lấy từ L3M-SK-03.", 22, "被迫开门加震地",
             "Ví dụ bài giảng gọi 惊门 ở 8 (cung sinh môn) là 交和 và môn sinh cung là 和义: lệch có tên, máy theo MP-LD (QUYET_DINH E6).",
             chu_de="L4M 辅格"),
        dong("L4M-MC-02", "结义", "Cung sinh môn là 结义 (景门 ở 3, 开门 ở 5). MP-LD không đặt tên cho quan hệ này. Lấy từ L3M-SK-03.",
             65, "结义景三开五位", "Lớp người giảng; dòng cuối MP-LD tr.pdf 22 (ghi ngược) đã bỏ ở L3 (QUYET_DINH E6).",
             chu_de="L4M 辅格", sach="MP-TXL", trang_thai="Có vị trí (khóa khớp máy); " + TXL + "; Cần soát khi có bản đủ"),
    ]
    L = dict(luot="L4b", chu_de="L4M 奇格")
    T = dict(L, sach="MP-TXL", trang_thai=CAN_SOAT)
    kc = [
        dong("L4M-KC-01", "得使", "Can thiên 三奇 trên can địa: 乙 trên 己 / 辛, 丙 trên 戊 / 庚, 丁 trên 壬 / 癸 là 三奇得使: lợi nạp tỳ, "
             "lấy kế thất, dùng binh việc kín.", 22, "丁乘壬癸谓得使",
             "P4 (kế hoạch): không bắt buộc Trực Sử ở cung (bắt buộc thì 4 / 6 cặp không bao giờ áp); cung có Trực Sử thì ghi cờ.",
             "MP-TXL tr.pdf 66 「乙+己/辛+值使」 (" + TXL + "); 钓叟歌 「乙逢犬马丙鼠猴，六丁玉女骑龙虎」 (người chú dẫn)", **L),
        dong("L4M-KC-02", "三奇游六仪", "Thiên bàn 三奇 (乙丙丁) ở cung địa bàn nghi tuần thủ (本旬值符): đánh lớn thắng về, uy vũ.", 22,
             "又有三奇游六仪", "P5 (kế hoạch) (i); cách đọc (ii) (thiên Trực Phù trên địa 三奇) không lập.",
             "MP-TXL tr.pdf 67 「地盘旬首宫的天盘上出现了乙、丙、丁三奇，都是游仪格」 (" + TXL + ")", **L),
        dong("L4M-KC-03", "玉女守门", "Trực Sử (太乙) ở cung có can địa bàn 丁: 玉女守门, lợi việc âm tư hòa hợp.", 22, "号为玉女守门扉",
             "Can địa bàn ở cung Trực Sử theo bảng 60 giờ tr.pdf 22 (khớp 1.080 / 1.080 bàn).", **L),
        dong("L4M-KC-04", "值使加于地盘X", "Trực Sử ở cung có can địa bàn X: 乙 日照门 (gặp quý nhân); 丙 月拱福户 (quý nhân giúp, "
             "đàn bà hơn đàn ông); 己 地户蔽门 (lợi ẩn giấu); 庚 (ngoài huyết quang, trong thương tổn); 辛 (bạch hổ hại người, "
             "việc nửa thành nửa bỏ); 壬 (động mà cầu tĩnh khó dừng); 癸 (khác 壬). Mức tên: chỉ 丁 có chữ đặt tên (「号为」); 乙 / 丙 / 己 là cụm rút từ câu ca; 庚–癸 không có tên, máy gọi 值使加X.", 22,
             "值使加于乙奇方", "Không có câu cho 戊 (bảng 60 giờ cùng trang vẫn có cặp 值使 + 戊, vd 甲子戊戊). 「天地伏吟即为总」 (trong câu 庚) không "
             "thành cách riêng: Trực Sử ở cung địa bàn nghi tuần thủ có 216 / 1.080 bàn (108 giờ Giáp: phục ngâm cả thiên, địa, "
             "môn; 108 giờ Quý: chỉ môn về cung gốc); 192 bàn đã có 伏吟格 của môn (L4M-PP-01), 24 bàn còn lại là tuần thủ ở "
             "Trung 5 (" + QD_4B + " F3).",
             "MP-LD tr.pdf 22 【按】 「以上皆言值使逢到地盘天干的情况」; bảng 60 giờ 「奇门遁甲鸣法遍干」 cùng trang", **L),
        dong("L4M-KC-05", "守门格 (9 tên)", "Bảng người giảng: Trực Sử ở cung có can địa bàn 戊 青龙缠户, 己 地户蔽门, 庚 太白入门, 辛 "
             "白虎拦门, 壬 玄武守门, 癸 腾蛇守门, 丁 玉女守门, 丙 月映当门, 乙 日照门间.", 66, "青龙缠户",
             "Tên 「守门格」 là nhóm của người giảng; MP-LD đặt tên riêng từng câu (L4M-KC-03, 04). Ví dụ người giảng: tr.pdf 34 "
             "「值使+辛仪，白虎拦门格」, tr.pdf 37 「黄+癸，腾蛇守门」.", **T),
        dong("L4M-KC-06", "九遁", "Cặp can cùng cung (hai chiều) + môn + thần: 火茹 (丙丁) 生 天遁, 开 鬼遁; 乙己 开 地遁; 乙丁 休 人遁, "
             "开 风遁; 乙丙 开 神遁, 生 + 九天 云遁; 甲丙 休 龙遁; 合水 (丙辛) 生 虎遁; thần là 三隐宫 (太阴, 六合, 九地) trừ 云遁.",
             (66, 68), "火隐生天遁", "Chưa tìm thấy ở MP-LD, chưa xác minh thuộc Minh Pháp (P1). R7: thần thiên bàn (" + QD_4B + "). "
             "甲 chỉ có khi Giáp ẩn (L3M-SK-02, QUYET_DINH L4a E2).", **T),
        dong("L4M-KC-07", "三道", "乙丙 休 天道; 火茹 (丙丁) 休 地道; 乙丁 生 人道; cùng cung với 三隐宫.", (66, 68), "火隐休地道",
             "Chưa tìm thấy ở MP-LD (P1). R7 như L4M-KC-06.", **T),
        dong("L4M-KC-08", "三诈", "吉门 (开休生) + 三奇 + 太阴 真诈, + 九地 休诈, + 六合 重诈 (cùng cung).", (66, 67), "真诈格",
             "Chưa tìm thấy ở MP-LD (P1). 三奇 xét can thiên bàn; R7 thần thiên bàn (" + QD_4B + ").", **T),
        dong("L4M-KC-09", "五假", "Cùng cung với 三隐宫: 乙丙 景 天假; 火茹 (丙丁) 杜 地假, 伤 人假, 惊 神假, 死 鬼假.", (66, 68),
             "火隐杜地假", "Chưa tìm thấy ở MP-LD (P1). R7 như L4M-KC-06.", **T),
        dong("L4M-BC-01", "81 遍干", "Mỗi cặp can thiên trên can địa (9 can kỳ nghi) trong cung mang một tên (青龙伏吟…日奇伏吟), xếp 吉 / "
             "凶格, lời theo môn – cung 和义 hay 迫制.", (69, 74), "鸣法奇门八十一遍干纲目",
             "MP-LD tr.pdf 22 chỉ có tiêu đề 「奇门遁甲鸣法遍干」 và bảng 60 giờ. R5: tên trùng 正格 thì hiện cả hai, mỗi tên một nguồn. "
             "Cặp Giáp ẩn không tra (bảng không có 甲).", **dict(T, chu_de="L4M 遍干")),
        dong("L4M-CD-01", "81 周游", "Mỗi can thiên bàn (9 can kỳ nghi) đi tới một cung mang một tên (龙归海…日增辉), xếp 吉 / 凶格, lời "
             "阐微, cột 增补 (入墓格, 击刑格, 刑墓格, 受制格).", (75, 79), "鸣法奇门八十一周游纲目",
             "MP-LD không có thiên 周游. R6: can thiên bàn (ví dụ người giảng tr.pdf 10 「年命庚仪周游兑宫」 khớp thiên bàn).",
             **dict(T, chu_de="L4M 周游")),
    ]
    return cg + pc + kc


DONG_MP = lap()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    loi = 0
    for d in DONG_MP:
        ok = khoa_co_that(d["sach"], d["vi_tri"], d["khoa_tra"])
        if ok is not True:
            loi += 1
            print("KHÓA KHÔNG THẤY", d["ma"], d["vi_tri"], d["khoa_tra"], ok)
    print(len(DONG_MP), "dòng;", loi, "khóa chưa khớp")

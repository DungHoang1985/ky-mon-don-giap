"""Các dòng quy tắc L5 khung Dương Bàn (Chuyển Bàn) theo Thần Kỳ Chi Môn (TKCM) và Khai Ngộ Chi Môn (KNCM): mã L5D-….

Lượt 3 của KE_HOACH_L3_L5_DUONG_BAN (12/11/2026). `lap_bang_quy_tac_l5.py` nối DONG_DB vào cuối quy-tac/quy_tac_L5.csv
(các dòng Phi Bàn giữ nguyên từng byte). Trang in: TKCM = tr.pdf − 20, KNCM = tr.pdf − 28. Trong mỗi chủ đề, dòng TKCM
(sách chủ đạo) đứng trước dòng KNCM (kiem_quy_tac.py kiểm). Chữ đã soát với ảnh 12/11/2026
(bao-cao/luot-3-l5-duong-ban/soat-anh/); khóa tra chọn cụm có liền trong bản OCR ở đúng trang (kiem_quy_tac.khoa_co_that).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

LECH = {"TKCM": 20, "KNCM": 28}
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh "
A_TK = ANH + "TKCM tr.pdf 166–182 [in 146–162] (12/11)"
A_K1 = ANH + "KNCM tr.pdf 113–125 [in 85–97] (12/11)"
A_K2 = ANH + "KNCM tr.pdf 126–132, 153–158 (12/11)"
A_K3 = ANH + "KNCM tr.pdf 402–408, 416 (12/11)"
A_VD = "Có vị trí (khóa khớp máy); câu ví dụ, đã chép từ ảnh ở lượt 0a (11/11)"
DUYET = "anh Dũng duyệt 12/11/2026 sau khi đo (bao-cao/luot-3-l5-duong-ban/do_l5.py)"
SUY = "tôi suy ra (chữ sách không nói rõ), ghi ở cờ của mốc"
QU, QH, CK, UK = "L5D quy ước chung", "L5D quan hệ", "L5D chủ khách", "L5D ứng kỳ"
DTV = "L5D dụng thần theo việc"   # lượt 4a (05/12/2026): 疾病, 婚姻, 怀孕, 求学, 工作 — sinh từ kmdg.l5_duong_ban_dung_than.MUC_DB
A_4A = ANH + "TKCM tr.pdf 139, 185–186, 190, 198, 210–211, 221–222, 233–234 (05/12/2026)"
A_4B = ANH + "TKCM tr.pdf 251–255, 291–292 (06/12/2026)"   # lượt 4b: 求财, 出行 — sinh từ kmdg.l5_duong_ban_muc_4b qua MUC_DB
A_4C = ANH + "TKCM tr.pdf 306–307, 326, 341–342, 357–358 (06/12/2026)"   # lượt 4c: 行人, 失物, 刑事, 官司 — kmdg.l5_duong_ban_muc_4c
A_4D = ANH + "TKCM tr.pdf 370, 381–382, 391–392, 399–400; KNCM tr.pdf 200–201, 430, 432–433 (06/12/2026)"   # lượt 4d: 体育, 军事,
# 天时, 地理 — kmdg.l5_duong_ban_muc_4d (câu KNCM trong mục TKCM mang sách KNCM: c.sach)
QD_4A = ("bao-cao/kiem-toan-ai/2026-12-05-4a-hoai-thai/QUYET_DINH.md (怀孕) và "
         "bao-cao/kiem-toan-ai/2026-12-05-4a-viec-khac/QUYET_DINH.md (việc khác)")


def d(ma, chu_de, chu_de_nho, noi_dung, sach, trang, khoa, trang_thai, ghi_chu="", nguon_phu="", bien_the="", gia_tri=""):
    a, b = (trang if isinstance(trang, tuple) else (trang, trang))
    vi_tri = f"tr.pdf {a}" if a == b else f"tr.pdf {a}–{b}"
    trang_in = str(a - LECH[sach]) if a == b else f"{a - LECH[sach]}–{b - LECH[sach]}"
    return {"ma": ma, "tang": "L5", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": "Dương Bàn", "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri, "nguon_phu": nguon_phu, "trang_thai": trang_thai, "ghi_chu": ghi_chu,
            "nhap_goc": "trích tay 12/11/2026"}


DONG_DB = [
    # ---------------- quy ước chung, yếu tố ----------------
    d("L5D-QU-01", QU, "64 dụng thần", "Mọi ký hiệu đều là dụng thần: 10 can, 8 môn, 9 sao, 8 thần, 9 cung, 8 quẻ, 12 chi = 64.",
      "TKCM", 176, "加起来共有六十四个", A_TK, "", "KNCM tr.pdf 113 [in 85] 「它共有六十四个」"),
    d("L5D-QU-02", QU, "Vai tứ trụ", "Can năm: cha mẹ, lãnh đạo cao nhất; can tháng: anh chị em, lãnh đạo tầng giữa, đồng sự; can ngày: người hỏi; "
      "can giờ: con cái, cấp dưới, và việc được hỏi. Trụ Giáp lấy nghi tuần thủ của chính trụ đó (V13).", "TKCM", 176,
      "以日干为求测者本人", A_TK, "Can giờ là việc hỏi: TKCM tr.pdf 177 「时干代表所测的事」."),
    d("L5D-QU-03", QU, "Cương lĩnh", "Thiên thời xem sao; nhân sự xem môn; địa lý, phương vị xem cung; lục thân xem can năm / tháng / ngày / giờ. "
      "Mọi việc: can ngày là người hỏi, can giờ là việc hỏi (dụng thần mặc định của L5 khung).", "TKCM", 178,
      "测天时，以九星为主", A_TK, "", "KNCM tr.pdf 116 [in 88] 「日干为求测之人，时干为所测之事」"),
    d("L5D-QU-04", QU, "Năm mệnh (年命)", "Ngoài trụ lúc hỏi, xem thêm can năm sinh của người đó lạc cung (年命). Chỉ dùng 本命, không dùng 行年 (KNCM).",
      "TKCM", 178, "即出生之年的年干落宫状态", A_TK, "Năm Giáp lấy nghi tuần thủ (V13), như mọi can trụ.",
      "KNCM tr.pdf 115 [in 87] 「不必再推“行年”」"),
    d("L5D-QU-07", QU, "Lớp của dụng thần", "Đánh dấu can năm, tháng, ngày, giờ trên thiên bàn: dụng thần dạng can không nói lớp là can thiên bàn; "
      "nói 「地盘」 thì là can địa bàn. Yếu tố ở Trung 5 tính ở Khôn 2.", "KNCM", 116, "即天盘上的年、月、日、时干标出来",
      A_K1, "Đã duyệt ở L3 (R3, R17; anh Dũng 12/11/2026): 124 / 126 câu TKCM khớp thiên bàn."),
    d("L5D-QU-08", QU, "Quẻ, chi làm dụng thần", "Quẻ làm dụng thần thì xem cung của quẻ (乾 cha → cung 6, 艮 thiếu nam → cung 8…); năm / chi "
      "làm dụng thần thì xem cung chứa chi đó (năm Tý → Khảm 1).", "TKCM", 177, "可以看地支子所在坎宫的格局", A_TK),
    d("L5D-QU-09", QU, "Trực Phù, Trực Sử", "值符: cung thần 值符 thiên bàn (= cung sao Trực Phù); 地盘值符: cung có nghi tuần thủ trên địa bàn; "
      "值使: cung môn Trực Sử.", "TKCM", 167, "便可从天盘值符所在之宫或地盘值符所在之宫而去", A_TK,
      nguon_phu="TKCM tr.pdf 104 [in 84] 「奇门遁甲就叫值使，即八门中哪个门在值班」 (định nghĩa 值使; lượt 5)"),
    d("L5D-QU-06", QU, "天乙", "天乙 chỉ lấy một: sao gốc địa bàn của cung mà Trực Phù bay đến; Trực Phù ở Khôn 2 thì là 天芮 (không lấy 天禽 gửi). "
      "Dùng khi hỏi đòi nợ, bị cáo…", "KNCM", 403, "即值符落宫原地盘之星", A_K3,
      "R16, " + DUYET + ": khớp 7 / 7 câu ví dụ có cung (đọc 天乙 là can Ất: 3 / 7).",
      "TKCM tr.pdf 366 [in 346] 「只有以值符所落宫地盘之星为天乙为被告」"),
    d("L5D-QU-05", QU, "Năm mệnh theo chi năm sinh", "Khi biết can chi năm sinh: hiện thêm cung của chi năm sinh và chi năm sinh có hình với chi cung mà "
      "can năm mệnh rơi vào không (năm Nhâm Tý: Nhâm ở Tốn 4 chỉ nhập mộ; năm Giáp Thìn: thêm Thìn–Thìn tự hình). Kích hình theo can (L3) giữ nguyên.",
      "KNCM", 404, "辰辰自刑为六仪击刑", A_K3, "R14, " + DUYET + ": theo can 42 / 60 năm sinh có kích hình khi can rơi cung hình, "
      "theo chi năm sinh 14; 3 câu ví dụ gọi kích hình cho 年命 đều khớp cách theo can."),
    d("L5D-QU-10", QU, "Cặp khắc ứng chính theo dụng thần", "Cung có 天芮 + 天禽 (hai can trên): sao là Trực Phù thì cặp của sao đó là chính (L4); "
      "Trực Phù là sao khác thì cặp có can trên là dụng thần là chính, cặp kia tham khảo; cả hai hoặc không cặp nào mang dụng thần thì "
      "\"chưa phân\". Mọi cặp vẫn hiện.", "KNCM", (407, 408), "则主要看天禽星落宫所形成的克应关系", A_K3,
      DUYET + ": 840 bàn Trực Phù là sao khác, 168 bàn can giờ do 芮 / 禽 mang; 24 bàn xung đột (Trực Phù là sao này, can giờ do sao kia "
      "mang) giữ Trực Phù trước, ghi chú. Tác giả vẫn gọi tên cả cặp tham khảo (11 / 24 câu)."),
    # ---------------- quan hệ ----------------
    d("L5D-QH-01", QH, "横看", "So ngũ hành cung lạc của hai dụng thần (日干克时干 = cung 日干 khắc cung 时干), không dùng hành của chính can, sao, môn, thần.",
      "TKCM", 179, "指的是日干落宫克时干落宫", A_TK, "", "KNCM tr.pdf 122 [in 94] 「均以其落宫地盘的五行属性来比较其生克关系」"),
    d("L5D-QH-02", QH, "竖看", "Trong một cung: sao với cung; môn với cung (迫, 制, 和, 义); can thiên với can địa; chi tuần của nghi (子戌申午辰寅) với chi "
      "cung (刑冲克害); sao với môn. Thần không so ngũ hành với cung. Trạng thái trường sinh, 十干克应 ở L3, L4.", "TKCM", 179,
      "八神，一般不以其五行属性与地盘宫比较其生克关系", A_TK),
    d("L5D-QH-03", QH, "Xa gần, nhanh chậm", "Dương độn cung 1, 8, 3, 4 là nội, gần, nhanh; 9, 2, 7, 6 là ngoại, xa, chậm; âm độn ngược lại. Phục ngâm "
      "chủ chậm, phản ngâm chủ nhanh. Máy chỉ hiện tín hiệu, không kết luận khi tín hiệu trái nhau.", "TKCM", 179,
      "阳遁以一、八、三、四宫为内、为近、为快", A_TK),
    d("L5D-QH-05", QH, "Cao thấp (vượng suy)", "Cao thấp là vượng tướng hay hưu tù tử phế của dụng thần: can theo 12 trường sinh kiêm tháng; "
      "môn, sao theo tháng kiêm cung (lấy từ L3; sao chọn bậc theo V33).", "TKCM", (179, 180), "所谓高低", A_TK),
    d("L5D-QH-04", QH, "Xa gần theo 日干 và 时干", "日干, 时干 cùng nội: gần, nhanh; cùng ngoại: xa, chậm; một nội một ngoại: xa, chậm. Sao môn phục ngâm: "
      "không gian gần, thời gian chậm; phản ngâm: xa, nhanh (khác nội ngoại, không có thứ tự ưu tiên).", "KNCM", 124,
      "凡星门伏吟局", A_K1),
    # ---------------- chủ khách, quyết sách ----------------
    d("L5D-CK-01", CK, "Bốn nguyên tắc chủ khách", "Động là khách, tĩnh là chủ; trước là khách, sau là chủ; tích cực là khách, thụ động là chủ; thiên bàn "
      "là khách, địa bàn là chủ. Ba nguyên tắc đầu người dùng tự khai.", "TKCM", 171, "所以天盘为客", A_TK),
    d("L5D-CK-03", CK, "Giờ dương / âm", "Năm giờ dương (can giờ 甲乙丙丁戊) lợi khách; năm giờ âm (己庚辛壬癸) lợi chủ.", "TKCM", 171,
      "五阳时利客", A_TK, "", "KNCM tr.pdf 158 [in 130] 「五个阴时利主」"),
    d("L5D-CK-04", CK, "Cách cục lợi chủ / khách", "虎猖狂 (辛加乙), 蛇夭矫 (癸加丁) lợi khách; 龙逃走 (乙加辛), 雀投江 (丁加癸) làm chủ không hại; "
      "phục ngâm nên án binh; phản ngâm nên chủ động xuất kích.", "TKCM", 171, "却是为主不害", A_TK),
    d("L5D-CK-05", CK, "Sao với cung", "Sao (thiên) sinh cung (địa) lợi chủ; cung sinh sao lợi khách; sao khắc cung lợi khách; cung khắc sao lợi chủ.",
      "TKCM", 171, "若天盘星生地盘宫", A_TK),
    d("L5D-CK-06", CK, "Lời khách – chủ", "客生主: làm việc vừa ý; 主生客: hao tán, chậm; 比和: lợi cả hai; 主克客: nửa thực nửa hư; 客克主: khó thành. "
      "Lời đứng phía chủ. Máy áp cho từng cặp can thiên (khách) trên địa (chủ).", "TKCM", (171, 172), "如果客生主做事就称心如意",
      A_TK, "Ca 《主客歌》 (tr.pdf 172) nói xét thêm vượng tướng của thời, phương: lấy ở L3, không gộp."),
    d("L5D-CK-08", CK, "急则从神", "Việc gấp: đi về cung thần 值符 thiên bàn hoặc cung nghi tuần thủ địa bàn.", "TKCM", 167, "急则从神缓从门",
      A_TK, "", "KNCM tr.pdf 155 [in 127] 「从此时此刻六甲值符所在方位或九星值符飞临的方位来采取行动」"),
    d("L5D-CK-09", CK, "缓从门: chọn giờ", "Tránh 五不遇时 và phương 时干入墓 (lấy từ L4D-HC-27, L4D-HC-21); giờ dương lợi hành động.", "TKCM", 167,
      "要尽量避开五不遇时和时干入墓的方位", A_TK),
    d("L5D-CK-10", CK, "缓从门: chọn phương", "Tốt nhất: tam kỳ gặp tam cát môn (开休生); 得门不得奇 dùng được; 得奇不得门 chưa phải phương cát; "
      "không kỳ không môn: gặp cát cách thì dùng, hung cách thì không. Tránh tam kỳ nhập mộ, lục nghi kích hình, các cách 格 (lấy từ L4).",
      "TKCM", 168, "可见吉门比三奇还重要", A_TK),
    d("L5D-CK-02", CK, "Chín nguyên tắc chủ khách (KNCM)", "Thêm 攻防, 远近, 内外 (người dùng khai); ⑦ can thiên bàn là khách, can địa bàn là chủ; "
      "⑧ giờ dương lợi khách, giờ âm lợi chủ; ⑨ sao, môn phản ngâm lợi khách, phục ngâm lợi chủ.", "KNCM", (157, 158),
      "天盘三奇六仪为客", A_K2),
    d("L5D-CK-07", CK, "Phục / phản ngâm lợi chủ / khách", "Sao, môn phản ngâm lợi khách; sao, môn phục ngâm lợi chủ.", "KNCM", 158,
      "星、门反吟局利客", A_K2),
    d("L5D-CK-11", CK, "缓从门: chọn ngày", "Tránh 制日 (can khắc chi), 伐日 (chi khắc can); dùng 宝日 (can sinh chi), 义日 (chi sinh can), 和日 "
      "(can chi cùng hành).", "KNCM", 155, "要尽量避开制日、伐日", A_K2),
    # ---------------- ứng kỳ ----------------
    d("L5D-UK-18", UK, "Ba nguyên tắc ứng kỳ", "Xa / chậm đoán năm tháng, gần / nhanh đoán ngày giờ (theo vượng suy, nội ngoại, phục phản ngâm); "
      "định chi trước, phối can sau; 值符 ứng trước, 值使 ứng sau. Máy liệt kê mọi tầng, không chọn.", "TKCM", 181,
      "先定地支，后配天干", A_TK),
    d("L5D-UK-01", UK, "值符 冲 / 刑 / 空", "Chi tuần thủ của 值符 với chi cung nó đến: xung hoặc hình → ứng ở chi hợp với chi tuần thủ (甲子加离9: 子午冲, "
      "子丑合 → 丑); 值符 lạc tuần không → ứng khi điền thực.", "TKCM", (180, 181), "刑、冲者以合为应期", A_TK,
      "Dẫn 《奇门法窍》; bảng 9 trường hợp ở tr.pdf 180. Tuần không theo trụ giờ (KNCM tr.pdf 118)."),
    d("L5D-UK-02", UK, "Chi của nghi thiên bàn", "Không xung, hình, không: xem chi tuần của nghi thiên bàn; gặp xung lấy chi hợp, gặp hợp lấy chi xung.",
      "TKCM", 181, "逢冲以合定地支", A_TK, "「天盘六仪所带的地支」: máy lấy nghi thiên bàn ở cung Trực Phù (khi phép 值符 không ra mốc) và ở cung "
      "dụng thần — " + SUY + "."),
    d("L5D-UK-03", UK, "Sao – môn sinh khắc", "Chi nghi không xung không hợp: theo sinh khắc sao với môn — 生逢生日，克逢克日.", "TKCM", 181,
      "生逢生日，克逢克日", A_TK, "Máy lấy ngày (can, chi) có hành của bên sinh / bên khắc, ở cung Trực Phù và cung dụng thần — " + SUY + "."),
    d("L5D-UK-04", UK, "Trường sinh, vượng tướng của dụng thần", "Ứng khi dụng thần trường sinh, lâm quan, đế vượng (can) hoặc vượng, tướng, đương lệnh "
      "(hành của dụng thần; can cùng hành).", "TKCM", 181, "用神长生、旺相应期", A_TK, "",
      "KNCM tr.pdf 127 [in 99] 「以用神旺相、当令之时为应期」"),
    d("L5D-UK-05", UK, "Tử, mộ, tuyệt của dụng thần", "Ứng khi dụng thần tử, mộ, tuyệt (can); KNCM thêm hưu, tù (theo tháng) cho việc hỏng.",
      "TKCM", 181, "用神死、墓、绝应期", A_TK, "", "KNCM tr.pdf 128 [in 100] 「用神休、囚、死、墓、绝之时为应期」"),
    d("L5D-UK-06", UK, "庚格 (năm / tháng / ngày / giờ cách)", "庚 thiên bàn trên địa can trùng can năm / tháng / ngày / giờ: ứng ngay trong năm / tháng / "
      "ngày / giờ đó. 空亡不为格, 乙庚合不为格: máy gắn cờ, không bỏ mốc.", "TKCM", 181, "庚格应期多用于破案和行人走失", A_TK,
      "Ví dụ KNCM tr.pdf 131: cung 庚 gặp không vong tác giả vẫn dùng.", "KNCM tr.pdf 130 [in 102] 「出现日格者，本日为应期」; KNCM tr.pdf 130–131 [in 102–103] "
      "「空亡不为格，乙庚合不为格」 (lượt 5)"),
    d("L5D-UK-07", UK, "庚上 / 庚下之干", "Ngày âm xem can trên 庚 (địa 庚), ngày dương xem can dưới 庚 (thiên 庚); can giờ lâm sao âm xem can trên 庚, "
      "sao dương xem can dưới 庚. Máy trả cả can trên lẫn can dưới, ghi phép nào chọn mốc nào.", "TKCM", 181, "阴日看庚上之干", A_TK,
      "R11, " + DUYET + ": 16 câu ví dụ — theo ngày 11 / 16, theo sao 11 / 16, cả hai 16 / 16. Sao âm / dương theo độn (KNCM tr.pdf 62–64: "
      "天辅 dương, 天心 âm; KNCM nêu thêm cách theo quái), tôi tự chọn.", "KNCM tr.pdf 130 [in 102] 「时干临阴星，看庚上之干」"),
    d("L5D-UK-08", UK, "旬空 填实 / 冲实", "Dụng thần ở cung tuần không: ứng khi điền thực (gặp chi không) hoặc xung thực (gặp chi xung). Tuần không theo "
      "giờ (chính) và ngày.", "TKCM", 181, "旬空填实为应期", A_TK, "", "KNCM tr.pdf 127 [in 99] 「以填实或冲实之时为应期」"),
    d("L5D-UK-09", UK, "冲墓 / 冲库", "Dụng thần nhập mộ / khố: ứng khi xung chi mộ.", "TKCM", 181, "冲墓为应期", A_TK, "",
      "KNCM tr.pdf 127 [in 99] 「以冲库之时为应期」"),
    d("L5D-UK-10", UK, "马星", "Mã tinh (theo chi giờ) động, đương lệnh hoặc bị xung là ứng kỳ.", "TKCM", 182, "马星动为应期", A_TK, "",
      "KNCM tr.pdf 127 [in 99] 「马星当令或被冲时为应期」"),
    d("L5D-UK-11", UK, "值使门", "Can mà môn Trực Sử lâm (thiên và địa) là ứng kỳ; số cung Trực Sử rơi vào là kỳ hạn.", "TKCM", 182,
      "值使门所临之干为应期", A_TK, "Số cung: máy báo số cung, các số của cung theo KNCM tr.pdf 37–38 và ×10, không chọn đơn vị (R12, "
      + DUYET + ": 35 / 37 câu ví dụ)."),
    d("L5D-UK-12", UK, "时干 lạc cung", "Số cung can giờ rơi vào là kỳ hạn; can địa ở cung can giờ có khi là ứng kỳ.", "TKCM", 182,
      "时干所落宫数为应期", A_TK, "", "KNCM tr.pdf 127 [in 99] 「值使门或时干落宫所临之干，有时也是应期」"),
    d("L5D-UK-13", UK, "日支, 时支", "Chi ngày, chi giờ: tam hợp, lục hợp; hình, xung, hại là ứng kỳ.", "TKCM", 182, "日支、时支三合六合为应期",
      A_TK, "「克」 giữa hai chi không lập (quá rộng); máy lập 三合, 六合, 刑, 冲, 害."),
    d("L5D-UK-21", UK, "Can dụng thần lâm", "Can địa bàn dưới dụng thần (下临之干) hoặc can thiên bàn trên dụng thần ở địa bàn (上乘之干) là ứng kỳ: "
      "mở rộng phép 值使门所临之干 sang dụng thần khác theo lời ví dụ.", "TKCM", 303, "开门下临地盘之干为出发日期", A_VD,
      "Lời 「古人经验」 trong ví dụ 出行6; tác giả và học viên dùng ở 7 câu đáp án ứng kỳ (TKCM tr.pdf 202, 242, 303, 317, 397; KNCM tr.pdf "
      "252, 437). Tôi thêm sau khi so máy với đáp án.", "TKCM tr.pdf 317 [in 297] 「地盘丁奇上乘之干」"),
    d("L5D-UK-14", UK, "Dụng thần cần sinh / cần khắc", "Dụng thần cần sinh thì ứng lúc có hành sinh nó; cần khắc thì ứng lúc có hành khắc được nó. "
      "Cần sinh hay cần khắc do người đoán định; máy liệt kê cả hai.", "KNCM", 127, "以能生之时为应期", A_K2),
    d("L5D-UK-15", UK, "Hình xung → hợp; bị hợp → hình xung", "Dụng thần (chi tuần của nghi) gặp hình, xung (với chi cung hoặc nghi địa bàn cùng cung) "
      "→ ứng lúc hợp; bị hợp → ứng lúc hình, xung.", "KNCM", (127, 128), "用神逢刑、冲者，以合时为应期", A_K2,
      "Ví dụ TKCM tr.pdf 189: 「年命甲午辛，午午自刑，刑以合为应期，午未合」."),
    d("L5D-UK-17", UK, "Số của cung", "Số cung Trực Sử hoặc cung can giờ là kỳ hạn (mấy năm, tháng, ngày, giờ); số của cung theo bảng KNCM tr.pdf 37–38.",
      "KNCM", 127, "该宫所含的数", A_K2, "R12, " + DUYET + "."),
    d("L5D-UK-19", UK, "Dương lịch", "Ứng kỳ lấy theo dương lịch: mốc tầng ngày đổi ra ngày dương lịch khi biết thời điểm lập bàn.", "KNCM", 132,
      "尽量以阳历的年、月、日、时定应期", A_K2),
    d("L5D-UK-20", UK, "Kỵ thần (chưa lập)", "忌神旺相、当令，用神受克之时为应期: cần người đoán chọn kỵ thần; máy ghi ở chua_xet, không lập mốc.",
      "KNCM", 128, "用神受克之时为应期", "Chưa đủ chữ để lập trình (kỵ thần do người đoán chọn); " + A_K2),
    d("L5D-UK-16", UK, "伏吟: xung cung dụng thần", "Bàn phục ngâm: thêm mốc ngày xung cung dụng thần; mốc điền thực gắn cờ 「伏吟主迟」 (không lấy "
      "ngày điền thực đến sớm). Không bỏ mốc nào.", "KNCM", 416, "伏吟多以冲用神之日为应期", A_K3,
      "R13, " + DUYET + ": trên bàn phục ngâm tác giả dùng điền thực 5 lần (2 trúng), xung thực 3 lần (2 trúng). KNCM tr.pdf 246 không phải bàn "
      "phục ngâm (kế hoạch ghi nhầm là trái)."),
]


def viet(d):
    """Điều kiện → chữ, tập hợp in đã sắp (bảng sinh lại ổn định)."""
    if isinstance(d, (set, frozenset)):
        return "{" + "".join(map(str, sorted(d))) + "}"
    if isinstance(d, (list, tuple)):
        return "(" + ", ".join(viet(x) for x in d) + ")"
    return str(d)


def dong_viec():
    """Dòng L5D- của các mục dụng thần theo việc (lượt 4a): sinh từ MUC_DB — một nguồn cho mã và bảng."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from kmdg.l5_duong_ban_dung_than import MUC_DB, ma_vai
    from kmdg.l5_duong_ban_muc_4b import MA_MUC_4B
    from kmdg.l5_duong_ban_muc_4c import MA_MUC_4C
    from kmdg.l5_duong_ban_muc_4d import MA_MUC_4D

    ra = [
        d("L5D-QU-11", QU, "Cửa, cách, thần tốt xấu (dụng thần theo việc)",
          "吉门 = 开休生; 凶门 = 伤死惊; 杜, 景 trung bình. 吉格 / 奇门吉格 = cách cát L4 đủ hiệu lực, hoặc ô thiên can trên địa can mà KNCM "
          "xếp 吉格 / 第一…第四吉格; 凶格 = cách hung L4 đủ hiệu lực hoặc ô KNCM xếp 凶格 / 大凶格 / 大凶之格 / 主凶. 吉神 = 值符, 太阴, "
          "六合, 九地, 九天 (KNCM tr.pdf 84–86).", "TKCM", 135, "开、休、生为三吉门", A_4A,
          "吉格 theo QUYET_DINH 怀孕 câu Q5 (ChatGPT + Gemini, 05/12/2026); nhãn 凶格 đối xứng: tôi tự chọn.",
          "KNCM tr.pdf 84 [in 56] 「表示有最吉之神庇佑」"),
        d("L5D-QU-12", QU, "Sao dương / âm, sao tốt / xấu",
          "Sao dương 蓬冲辅禽任, sao âm 芮心柱英 (từng sao, tr.pdf 136–137). 吉星 心任禽辅 + 冲 (次吉); 凶星 蓬芮柱; 英 trung bình. "
          "阳门 / 阴门: sách không định nghĩa; theo biến thể V46 (mặc định a: cung gốc 1, 8, 3, 4 → 休生伤杜 dương; "
          "b: theo quẻ). Xem " + QD_4A + " câu M1.", "TKCM", 136, "天蓬星、天芮星、天柱星为三凶星", A_4A,
          "V46 do Claude chọn sau đo máy và kiểm toán AI (việc anh Dũng giao 05/12/2026).", bien_the="V46"),
    ]
    for r in ra:
        r["nhap_goc"] = "trích tay 05/12/2026 (sinh từ kmdg.l5_duong_ban_dung_than.MUC_DB)"
    for m in MUC_DB:
        A_M, ngay = ((A_4B, "06/12/2026") if m.ma in MA_MUC_4B else (A_4C, "06/12/2026") if m.ma in MA_MUC_4C
                     else (A_4D, "06/12/2026") if m.ma in MA_MUC_4D else (A_4A, "05/12/2026"))
        dau = len(ra)
        vai = "; ".join(f"{k} = {'/'.join(v)}" for k, v in m.vai.items())
        chon = "; ".join(f"{k} chọn được: {' / '.join('+'.join(x) for x in v)}" for k, v in m.vai_chon.items())
        ra.append(d(ma_vai(m), DTV, f"{m.ten} — vai", f"{m.ten_viet}. Vai: {vai}" + (f". {chon}" if chon else "") +
                    f". Dụng thần cho L5 khung: {', '.join(m.dung_than)}", m.sach, m.trang, m.khoa, A_M, m.ghi_chu))
        for c in m.cau:
            cht = [x[1] for x in c.dk if x[0] == "chua_ho_tro"]
            dk = "; ".join(viet(x) for x in c.dk if x[0] != "chua_ho_tro")
            ra.append(d(c.ma, DTV, m.ten, f"Điều kiện: {dk}. Lời: 「{c.loi}」", c.sach or m.sach, c.trang, c.khoa,
                        ("Chưa hỗ trợ: " + "; ".join(cht) + "; " if cht else "") + A_M, c.ghi_chu,
                        bien_the="V46" if ("'mon_duong'" in repr(c.dk) or "'mon_am'" in repr(c.dk)) else ""))
            for ma, dk_nl, loi, khoa in c.ngoai_le:
                ra.append(d(ma, DTV, m.ten, f"Ngoại lệ của {c.ma}: điều kiện {viet(dk_nl)}. Lời: 「{loi}」", c.sach or m.sach, c.trang, khoa,
                            A_M, "Lời 「但…则…」 hiện kèm câu chính, liệt kê từng điều kiện đủ / thiếu."))
        for x in m.xem:
            ra.append(d(x.ma, DTV, m.ten, f"Mục xem (máy liệt kê, không kết luận): 「{x.ten}」; vai {', '.join(x.vai)}", x.sach or m.sach,
                        x.trang, x.khoa, A_M, x.ghi_chu))
        for r in ra[dau:]:
            r["nhap_goc"] = f"trích tay {ngay} (sinh từ kmdg.l5_duong_ban_dung_than.MUC_DB)"
    return ra


SDD = "L5D suy diễn: bảng tốt xấu"   # SD-1 (10/12/2026): sinh từ kmdg.bang_tot_xau.DONG_SD


def dong_sd():
    """Dòng L5D-SD-… (SD-1): bảng cửa / sao / thần tốt xấu TKCM, sinh từ kmdg.bang_tot_xau.DONG_SD (một nguồn cho mã và bảng)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from kmdg.bang_tot_xau import DONG_SD, NGAY_ANH_SD
    ra = []
    for x in DONG_SD:
        if x.he == "DB":
            r = d(x.ma, SDD, x.ten, x.noi_dung, "TKCM", x.trang, x.khoa, ANH + f"TKCM tr.pdf 105, 106, 135, 136 ({NGAY_ANH_SD})",
                  x.ghi_chu, x.nguon_phu)
            r["nhap_goc"] = f"trích tay {NGAY_ANH_SD} (SD-1, sinh từ kmdg.bang_tot_xau.DONG_SD)"
            ra.append(r)
    return ra


DONG_DB += dong_viec()
DONG_DB += dong_sd()
# Trong mỗi chủ đề, dòng TKCM (sách chủ đạo) đứng trước dòng KNCM; giữ thứ tự khai trong từng nhóm (kiem_quy_tac). Câu KNCM của lượt 4d
# (mục 体育) vì vậy đứng cuối chủ đề dụng thần theo việc.
DONG_DB.sort(key=lambda x: ((QU, QH, CK, UK, DTV, SDD).index(x["chu_de"]), x["sach"] != "TKCM"))

if __name__ == "__main__":
    from kiem_quy_tac import khoa_co_that
    sys.stdout.reconfigure(encoding="utf-8")
    loi = 0
    for x in DONG_DB:
        ok = khoa_co_that(x["sach"], x["vi_tri"], x["khoa_tra"])
        if ok is not True:
            loi += 1
            print("KHÓA KHÔNG THẤY", x["ma"], x["sach"], x["vi_tri"], x["khoa_tra"], ok)
    print(len(DONG_DB), "dòng;", loi, "khóa chưa khớp")

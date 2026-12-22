"""Các dòng quy tắc L3 Minh Pháp (chạy trên bàn Phi Bàn): mã L3M-….

Nguồn đã chốt ở quy-tac/nhap_L3_minh_phap.md (anh Dũng chốt 16/11/2026 hai lần, sau khi đo bằng máy:
bao-cao/l3-minh-phap/do_4_cho_mo.py) và ô tích 05/12/2026 (bỏ dòng cuối MP-LD tr.pdf 22; lập bảng chi hợp, chi hình theo
bảng chuẩn, ghi "suy từ ví dụ"; làm đủ trạng thái trong cung + quan hệ giữa hai cung + cờ giải không, giải mộ, chân / giả
vượng suy). `lap_bang_quy_tac_l3.py` nối DONG_MP vào cuối quy-tac/quy_tac_L3.csv.

Trang in: MP-LD = tr.pdf; MP-TXL = tr.pdf − 2; Xu Yếu quyển thượng (XY-T) không in số trang (BAN_GIAO 16/11/2026), dẫn
theo tr.pdf. Trong mỗi chủ đề, dòng MP-LD (sách chủ đạo) đứng trước (kiem_quy_tac.py kiểm). Ảnh trang đã xem ở phiên
16/11/2026 (4), (5) ghi "đã đối chiếu ảnh"; trang khác chỉ khớp khóa bằng máy.
"""
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh "
MAY = "Có vị trí (khóa khớp máy)"
CHOT1 = "anh Dũng chốt 16/11/2026 (nhap_L3_minh_phap.md)"
CHOT2 = "anh Dũng chốt lần 2 16/11/2026 sau khi đo 1.080 bàn (bao-cao/l3-minh-phap/do_4_cho_mo.txt)"
CHOT3 = "anh Dũng chốt 05/12/2026 (ô tích)"
XY = "không in số (theo tr.pdf {})"


def dong_mp(ma, chu_de, chu_de_nho, noi_dung, sach, vi_tri, trang_in, khoa, trang_thai, ghi_chu="", nguon_phu="",
            bien_the="", gia_tri_bien_the=""):
    return {"ma": ma, "tang": "L3", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": "Minh Pháp", "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu, "trang_thai": trang_thai,
            "ghi_chu": ghi_chu, "nhap_goc": "trích tay 16/11/2026, đưa vào bảng 05/12/2026"}


NHM = "L3M ngũ hành"
XHM = "L3M xung, hợp"
TKM = "L3M không vong"
NMM = "L3M nhập mộ"
KHM = "L3M hình"
PHM = "L3M phá"
SKM = "L3M sinh khắc"
VSM = "L3M vượng suy"

DONG_MP = [
    dong_mp("L3M-NH-01", NHM, "Ngũ hành cửu tinh, môn, cửu thần trong Minh Pháp",
            "Dùng chung bảng ngũ hành sao, môn, can, thần của Phi Bàn (L3-NH-01…04). Cửu thần: dương độn có Câu Trần, "
            "Chu Tước; âm độn Bạch Hổ, Huyền Vũ thay vào. Thái Thường là thần hóa khí, không có hành. Trung môn (cung 5) "
            "không có tốt xấu; sách không nêu hành nên không xét sinh khắc, vượng động của Trung môn.",
            "MP-LD", "tr.pdf 6", "6", "太常五行化气神", MAY,
            "Đóng vấn đề mở 16/11 'chưa kiểm cửu thần âm độn': câu ca 「午后白虎玄武治」 và lời chú cùng trang liệt kê đủ 9 thần "
            "hai độn, khớp CUU_THAN của máy. Sao, môn: sách không in bảng hành; lời Án cùng trang nói 「九星本身的五行属性」.",
            "MP-LD tr.pdf 6 [in 6] 「午后白虎玄武治」 | MP-LD tr.pdf 6 [in 6] 「惟有中五无吉凶」"),

    # ---- Xung, hợp ----
    dong_mp("L3M-XH-01", XHM, "Can ngũ hợp, thiên trên địa cùng cung",
            "Giáp–Kỷ hóa Thổ, Ất–Canh hóa Kim, Bính–Tân hóa Thủy, Đinh–Nhâm hóa Mộc, Mậu–Quý hóa Hỏa. Xét can thiên bàn "
            "trên can địa bàn cùng cung: can thiên là dương (Giáp…Mậu) gọi 上合, can thiên là âm (Kỷ…Quý) gọi 下合.",
            "MP-LD", "tr.pdf 14", "14", "上合乙庚甲与己",
            ANH + "tr.pdf 14 (06/12/2026), nguồn phụ XY-T tr.pdf 48 (16/11)",
            "Xu Yếu định nghĩa hợp là can thứ sáu (đếm cả can gốc). Ví dụ Xu Yếu: dương 1 cục giờ Giáp Tý, Mậu hợp Quý. "
            "Tên cách (合土, 合金…) thuộc L4; L3 chỉ nêu cặp hợp và hành hóa.",
            "XY-T tr.pdf 48 [không in số] 「在地干第六位者謂之合」"),
    dong_mp("L3M-XH-02", XHM, "Can tương xung, thiên trên địa cùng cung",
            "Giáp–Canh, Ất–Tân, Bính–Nhâm, Đinh–Quý. Địa khắc thiên (下克上: thiên Giáp, Ất trên địa Canh, Tân; thiên Bính, "
            "Đinh trên địa Nhâm, Quý) là 正冲; thiên khắc địa (上克下) là 背冲.",
            "MP-LD", "tr.pdf 14", "14", "正冲庚上忽加甲", ANH + "tr.pdf 14, 17 (06/12/2026)",
            "Lời Án của MP-LD: 正冲 「下克上」, 背冲 「上克下」; bảng 「奇门遁甲鸣法正格」 MP-LD tr.pdf 17 (ảnh 06/12/2026: hàng "
            "là can địa, cột là can thiên, kiểm bằng 退茹 「己加戊」) cùng chiều: 31 ô so được, 30 khớp máy; ô thiên 乙 / địa 庚 "
            "ghi 「外侵」 trái quy tắc 内 / 外 mà 9 ô khắc khác của bảng theo (bao-cao/ke-hoach-l4-l5-minh-phap/"
            "do_bang_chinh_cach_tr17.py); câu ca nguyên văn tr.pdf 16 (ảnh 06/12/2026) 「庚上加乙内侵局」 cho 内侵 → ô bảng là lỗi "
            "của người biên (bao-cao/kiem-toan-ai/2026-12-06-ke-hoach-l4-l5-minh-phap/QUYET_DINH.md, P6). "
            "MP-TXL ghi 「天盘木水，地盘金火」 (thiên Thủy trên địa Hỏa là 正冲) trái MP-LD ở cặp Thủy–Hỏa: theo MP-LD "
            "(sách chủ đạo; phản biện 05/12/2026). Ví dụ Xu Yếu tr.pdf 48: Đinh xung Quý.",
            "MP-TXL tr.pdf 61 [in 59] 「天盘木水，地盘金火」"),
    dong_mp("L3M-XH-04", XHM, "Chi phá cách: tàng chi xung trong cung",
            "Cặp thiên / địa Canh–Quý, Nhâm–Kỷ, Mậu–Tân (hai chiều) là 支破. Tàng chi của nghi: Mậu Tý, Kỷ Tuất, Canh Thân, "
            "Tân Ngọ, Nhâm Thìn, Quý Dần; ba cặp trên là tàng chi xung nhau (Thân–Dần, Thìn–Tuất, Tý–Ngọ).",
            "MP-LD", "tr.pdf 15", "15", "支破格即庚加癸", ANH + "tr.pdf 15 (16/11)",
            "'Phá' = xung, một nghĩa cho cả ba chỗ: " + CHOT2 + ", điểm 5. Đọc là lục phá chuẩn thì cách này không bao giờ áp.",
            "MP-LD tr.pdf 15 [in 15] 「为藏支相冲相破」"),
    dong_mp("L3M-XH-03", XHM, "Chi lục xung",
            "Tý–Ngọ, Sửu–Mùi, Dần–Thân, Mão–Dậu, Thìn–Tuất, Tỵ–Hợi (chi thứ bảy). Dùng cho chi giữa hai cung (L3M-PH-01), "
            "nguyệt phá, nhật phá (L3M-PH-02), giải không, giải mộ (L3M-TK-05, L3M-NM-05).",
            "XY-T", "tr.pdf 48", XY.format(48), "在地支第七位者謂之冲", ANH + "tr.pdf 48 (16/11)",
            "Ảnh xác nhận chữ 地支第七位 nhưng ví dụ đi kèm là can (Đinh–Quý): giữa hai cung, can gọi 冲 (L3M-XH-02), chi "
            "gọi 破 (L3M-PH-01), như Xu Yếu tr.pdf 63."),
    dong_mp("L3M-XH-05", XHM, "Ám hợp, ám xung giữa hai cung",
            "Ám can, ám chi của hai cung hợp hoặc xung nhau. Ám hợp luận như minh hợp; ám xung nặng hơn minh xung. Ám can chi "
            "lập theo L2-YT-13 (MP-LD tr.pdf 5–6): 10 can chi của tuần giờ đặt từ cung tuần thủ địa bàn, đi theo số Lạc Thư "
            "(dương thuận, âm nghịch), Quý quay về cung tuần thủ.",
            "XY-T", "tr.pdf 51–52", XY.format("51–52"), "暗合猶如明合美", MAY,
            "Bốn tổ hợp minh / ám (明成暗敗, 明敗暗成…) thuộc L5. MP-TXL (tr.pdf 18, 47) dùng ám can chi ba tầng thiên, nhân, "
            "địa; MP-LD chỉ nói một tầng (địa bàn) nên máy chỉ lập tầng địa bàn. Ám can của Phi Bàn Chỉ Quy (L2-YT-10, 9 can, "
            "không có Quý) không dùng cho Minh Pháp.",
            "XY-T tr.pdf 52 [không in số] 「他我兩宮暗干暗支相沖」"),
    dong_mp("L3M-XH-06", XHM, "Chi lục hợp, tam hợp giữa hai cung",
            "Lục hợp: Tý–Sửu, Dần–Hợi, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi. Tam hợp: Thân Tý Thìn, Dần Ngọ Tuất, Tỵ Dậu Sửu, "
            "Hợi Mão Mùi; hai cung gộp lại đủ ba chi, mỗi cung góp ít nhất một chi.",
            "MP-TXL", "tr.pdf 18", "16", "申子辰三合遇午则冲破", MAY,
            "Sách Minh Pháp không in bảng: lập theo bảng chuẩn, suy từ ví dụ (" + CHOT3 + ").",
            "MP-TXL tr.pdf 10 [in 8] 「卯戌化合」 | XY-T tr.pdf 70 [không in số] 「如我是甲子當察丑」"),
    dong_mp("L3M-XH-07", XHM, "Hướng của quan hệ giữa hai cung",
            "Không, mộ, hợp, xung phân bên kia / bên ta; khắc, sinh, hình, phá ghi chiều (nó → ta, ta → nó). Có cung chủ, "
            "cung khách thì xét hai cung đó; không có thì xét cung mệnh, cung dụng. L3 tính mọi quan hệ của một cặp cung có "
            "ghi chiều; L5 chọn cặp nào.",
            "XY-T", "tr.pdf 55–56", XY.format("55–56"), "空墓合沖分彼我", MAY,
            CHOT1 + ", điểm 4.",
            "XY-T tr.pdf 56 [không in số] 「尅生刑破任往還」 | XY-T tr.pdf 82 [không in số] 「有主客者以主客二宮而論」"),

    # ---- Không vong ----
    dong_mp("L3M-TK-02", TKM, "Can không (nghi không)",
            "Tuần Giáp Tý thì Kỷ (Giáp Tuất) không; Giáp Tuất: Canh; Giáp Thân: Tân; Giáp Ngọ: Nhâm; Giáp Thìn: Quý; Giáp Dần: "
            "Mậu. Xét can thiên bàn và can địa bàn, ghi lớp. Bài giảng thêm: thiên bàn không còn được, địa bàn không mới khó.",
            "MP-LD", "tr.pdf 16", "16", "甲子旬中空甲戌", ANH + "tr.pdf 16 (16/11)",
            "Chỉ Quy không có can không. Can không là trạng thái riêng; các cách 沒首, 失中, 無緒, 濡尾 tính 'không' theo cung "
            "(L3M-TK-04).",
            "MP-TXL tr.pdf 62 [in 60] 「天空尚可地空难」"),
    dong_mp("L3M-TK-04", TKM, "Đối tượng không mang tên (三乙, can giờ, niên mệnh)",
            "Cung rơi vào tuần không (theo cung, L3M-TK-01): 地乙 (cung tuần thủ địa bàn, chủ) không = 主空, cũng gọi 濡尾 / 濡屬; "
            "天乙 (cung Trực Phù thiên bàn = cung can giờ địa bàn, khách) không = 沒首; 太乙 (cung Trực Sử) không = 失中; cung "
            "can giờ thiên bàn không = 無緒; cung can năm sinh thiên bàn không = 年命空. Tên gọi thuộc L4, điều kiện thuộc L3.",
            "MP-LD", "tr.pdf 16–17", "16–17", "天乙乘空为没首", ANH + "tr.pdf 16 (16/11)",
            "濡尾 = Địa Ất, gộp với 主空; 失中 = Trực Sử (= 太乙); 'không' tính theo cung: " + CHOT2 + ", điểm 6–7. Mỗi cách "
            "200 / 1.080 bàn. Dụng thần không: L5 chọn dụng thần rồi xem cung đó có 空 không.",
            "MP-LD tr.pdf 17 [in 17] 「地乙若然值旬空」 | MP-TXL tr.pdf 62 [in 60] 「地乙逢空名濡尾」"),
    dong_mp("L3M-TK-01", TKM, "Bảng tuần không, cung không; theo trụ giờ",
            "Giáp Tý tuần không Tuất Hợi → Càn 6; Giáp Tuất: Thân Dậu → Khôn 2, Đoài 7; Giáp Thân: Ngọ Mùi → Ly 9, Khôn 2; "
            "Giáp Ngọ: Thìn Tỵ → Tốn 4; Giáp Thìn: Dần Mão → Cấn 8, Chấn 3; Giáp Dần: Tý Sửu → Khảm 1, Cấn 8. Thời gia lấy "
            "tuần của trụ giờ.",
            "MP-TXL", "tr.pdf 63", "61", "就应在乾宫空亡", ANH + "tr.pdf 63 (16/11)",
            "Cùng bảng chi → cung với L3-TK-01, 02 (dùng chung hàm). Ví dụ bài giảng (tr.pdf 10, 40, 46, 50, 55) đều lấy "
            "tuần trụ giờ. Nhật gia Phi Bàn chưa có nguồn (to_hop) nên không tính tuần trụ ngày."),
    dong_mp("L3M-TK-05", TKM, "Giải không (điền thực)",
            "Cung đang không mà gặp ngày, giờ xung (chi ngày hoặc chi giờ xung một chi tuần không ở cung đó) thì không được "
            "lấp. Không có xung thì chờ ngày ra khỏi tuần không. Đã không thì dù sinh phù cung chủ, cung mệnh cũng vô ích.",
            "XY-T", "tr.pdf 58–59", XY.format("58–59"), "乘空不空空裏填", MAY,
            "Máy chỉ xét 日沖, 時沖 theo chi. 干沖, 支沖, 旺相動沖 sách không nói chữ nào xung chữ nào: chưa xét, để L5.",
            "XY-T tr.pdf 59 [không in số] 「偶得日沖時沖干沖支沖旺相動沖」 | MP-LD tr.pdf 16 [in 16] 「逢之须待出空之日期也」"),

    # ---- Nhập mộ ----
    dong_mp("L3M-NM-01", NMM, "Thập can nhập mộ theo chính ngũ hành",
            "Can thiên bàn: Giáp, Ất ở Khôn 2; Bính, Đinh, Mậu, Kỷ ở Càn 6; Canh, Tân ở Cấn 8; Nhâm, Quý ở Tốn 4. Kỵ nhất "
            "khi là can giờ hoặc can năm sinh.",
            "MP-LD", "tr.pdf 16", "16", "即如丙丁加乾六甲乙二宫坤墓诀", ANH + "tr.pdf 16 (16/11)",
            "Nguyên văn chỉ ghi 「辛八艮」, lời Án 「十干入墓，在这里是阴阳同论的」, MP-TXL nói rõ Canh, Tân cùng vào Cấn. "
            "Khác Chỉ Quy (chỉ tam kỳ, Đinh vào Cấn). Tinh, môn, thần nhập mộ: MP-LD ch.4–5 và Xu Yếu thiên 5 không nói nên "
            "máy không xét (bảng nháp L3M-NM-03 không lập).",
            "MP-TXL tr.pdf 63 [in 61] 「一种是正五行入墓」", "V45", "a"),
    dong_mp("L3M-NM-02", NMM, "Thập can nhập mộ theo âm dương can",
            "Giáp, Quý ở Khôn 2; Ất, Bính, Mậu ở Càn 6; Canh, Đinh, Kỷ ở Cấn 8; Nhâm, Tân ở Tốn 4.",
            "MP-TXL", "tr.pdf 63", "61", "另一种是天干阴阳入墓", ANH + "tr.pdf 63 (16/11)",
            "Bài giảng: Minh Pháp coi trọng chính ngũ hành hơn nhưng cũng tính phép này → giá trị (b) của V45 (" + CHOT1 +
            ", điểm 3).", "", "V45", "b"),
    dong_mp("L3M-NM-04", NMM, "Hình mộ cách",
            "Can thiên bàn vừa kích hình vừa nhập mộ ở cùng cung (theo giá trị V44, V45 đang chọn). Mặc định (V44 a, V45 a): "
            "Canh ở Cấn 8; Nhâm, Quý ở Tốn 4. MP-TXL (V44 b, V45 b): Canh, Kỷ ở Cấn; Nhâm, Quý ở Tốn; Quý ở Khôn.",
            "MP-TXL", "tr.pdf 63", "61", "名曰刑墓格", ANH + "tr.pdf 63 (16/11)",
            "Danh sách của bài giảng lẫn hai phép mộ: 「Quý ở Tốn」 chỉ đúng với mộ chính ngũ hành (V45 a), 「Quý ở Khôn」 "
            "với mộ âm dương can (V45 b). Máy tính theo giá trị đang chọn của hai biến thể: V44 b + V45 b ra Canh, Kỷ ở Cấn; "
            "Nhâm ở Tốn; Quý ở Khôn (đo 1.080 bàn, phản biện 05/12/2026)."),
    dong_mp("L3M-NM-05", NMM, "Giải mộ",
            "Can nhập mộ mà gặp ngày, giờ xung chi mộ của cung (Khôn: Mùi; Càn: Tuất; Cấn: Sửu; Tốn: Thìn) thì thoát mộ. "
            "Không có thì chờ năm, tháng, ngày, giờ xung mộ.",
            "XY-T", "tr.pdf 58", XY.format(58), "入墓不墓墓中發", MAY,
            "Máy chỉ xét 日沖, 時沖 theo chi. 干沖, 支沖, 反吟動沖: chưa xét, để L5.",
            "MP-LD tr.pdf 16 [in 16] 「必待冲墓之年月或日时」"),

    # ---- Hình ----
    dong_mp("L3M-KH-01", KHM, "Lục nghi kích hình (nguyên văn, 6 vị)",
            "Can thiên bàn: Mậu ở Chấn 3, Kỷ ở Khôn 2, Canh ở Cấn 8, Tân ở Ly 9, Nhâm và Quý ở Tốn 4. Kỵ nhất khi là can giờ "
            "hoặc can năm sinh.",
            "MP-LD", "tr.pdf 17", "17", "六仪击刑更为凶", ANH + "tr.pdf 17 (16/11)",
            "Giống Chỉ Quy (L3-KH-01, 6 vị).", "", "V44", "a"),
    dong_mp("L3M-KH-02", KHM, "Kích hình mở rộng (9 vị)",
            "Thêm Kỷ ở Cấn 8 (Sửu hình Tuất), Canh ở Tốn 4 (Tỵ hình Thân), Quý ở Khôn 2. Câu tóm 「三戊九辛二癸己，四壬癸庚八庚己」.",
            "MP-TXL", "tr.pdf 63", "61", "三戊九辛二癸己四壬癸庚八庚己", ANH + "tr.pdf 63 (16/11)",
            "Bài giảng tự ghi khác Kỳ Môn thông thường → giá trị (b) của V44 (" + CHOT1 + ", điểm 3).", "", "V44", "b"),
    dong_mp("L3M-KH-03", KHM, "Chi hình giữa hai cung",
            "Chi cung kia hình chi cung ta (có chiều): Tý hình Mão, Mão hình Tý; Dần hình Tỵ, Tỵ hình Thân, Thân hình Dần; "
            "Sửu hình Tuất, Tuất hình Mùi, Mùi hình Sửu; Thìn, Ngọ, Dậu, Hợi tự hình. Hình gặp hợp thì càng hình; có sinh phù "
            "thì không hại; gặp xung, cát môn, cát thời thì giải (giải thuộc L5).",
            "XY-T", "tr.pdf 61", XY.format(61), "刑者人行淩辱我", MAY,
            "Sách không in bảng hình: lập theo bảng tam hình chuẩn, suy từ ví dụ (" + CHOT3 + "); MP-TXL tr.pdf 63 có 子卯, "
            "戌未, 丑戌, 申寅, 巳申, 午午, 辰辰, 寅巳.",
            "XY-T tr.pdf 63 [không in số] 「刑之結合合多悁」 | MP-TXL tr.pdf 63 [in 61] 「子卯相刑」"),

    # ---- Phá ----
    dong_mp("L3M-PH-01", PHM, "Chi phá giữa hai cung",
            "Chi cung kia xung chi cung ta là 破 (phá = xung, chi thứ bảy). Chi của cung: tàng chi của can thiên, can địa "
            "(lớp tàng) và ám chi địa bàn (lớp ám). Phá gặp xung thì càng phá; gặp hợp thì vẹn lại (L5).",
            "XY-T", "tr.pdf 61", XY.format(61), "破者無成災禍息", MAY + "; đã đối chiếu ảnh nguồn phụ XY-T tr.pdf 63, 87 (16/11)",
            "Phá = xung: " + CHOT2 + ", điểm 5; ví dụ Xu Yếu tr.pdf 87 chỉ khớp khi đọc là xung. Chi gọi 破, can gọi 沖.",
            "XY-T tr.pdf 63 [không in số] 「他宮之支與我宮之支已竟相破」 | XY-T tr.pdf 87 [không in số] 「我有甲申甲子彼有甲寅甲午」"),
    dong_mp("L3M-PH-02", PHM, "Nguyệt phá, nhật phá",
            "Chi tháng (ngày) xung chi của cung (chi cố định của cung, L0-LP-06) là đất suy; cung hai chi (Cấn, Tốn, Khôn, "
            "Càn) bị phá khi một trong hai chi bị xung. Trung 5 không có chi nên không bị phá.",
            "XY-T", "tr.pdf 76", XY.format(76), "若臨休囚月破之地", ANH + "tr.pdf 76 (16/11)",
            "Tử, tù cộng thêm tháng hoặc ngày phá thì thành chân suy (L3M-VS-03).",
            "XY-T tr.pdf 78 [không in số] 「又受月日之破」"),

    # ---- Sinh khắc ----
    dong_mp("L3M-SK-01", SKM, "Sinh khắc can thiên – can địa trong cung, có âm dương",
            "Khắc: dương bị âm khắc là 害; âm bị dương khắc là 侵; dương bị dương khắc là 制; âm bị âm khắc là 乱 (thiên khắc "
            "địa là ngoại, địa khắc thiên là nội). Sinh: thiên sinh địa hoặc địa sinh thiên, kèm âm dương hai bên (耗气, 夺权, "
            "交阴, 交阳, 得母, 获父, 乘权, 倚势 là tên ở L4). L3 nêu quan hệ gốc: chiều sinh khắc và âm dương mỗi bên.",
            "MP-LD", "tr.pdf 16", "16", "夫阳受阴克为害", ANH + "tr.pdf 16 (16/11)",
            "Chỉ Quy L3-BC-03 chỉ có sinh khắc với cung, không có sinh khắc can thiên – địa phân âm dương.",
            "MP-LD tr.pdf 15 [in 15] 「谓之耗气格」"),
    dong_mp("L3M-SK-02", SKM, "Giáp ẩn",
            "Thường lấy nghi tuần thủ thay Giáp. Chỉ khi giờ Giáp, việc thuộc Giáp, hoặc can năm sinh Giáp mới xét Giáp: máy "
            "thêm quan hệ của Giáp với can địa bàn ở cung có nghi tuần thủ của giờ Giáp trên thiên bàn.",
            "MP-LD", "tr.pdf 15", "15", "所以六甲之时用甲之事", MAY,
            "Đã có ở L1-TT-08. Năm sinh Giáp: Giáp ẩn dưới nghi tuần thủ của năm sinh (theo V13). Việc thuộc Giáp do L5 chọn."),
    dong_mp("L3M-SK-03", SKM, "Môn với cung: bức, chế, hòa, nghĩa",
            "Môn khắc cung là 迫 (被迫); cung khắc môn là 制 (受制); môn sinh cung là 和 (交和); cung sinh môn là 义 (结义). "
            "Trung môn không xét.",
            "MP-LD", "tr.pdf 22", "22", "凡门克其宫为被迫格", ANH + "tr.pdf 22 (16/11)",
            "Dòng cuối MP-LD tr.pdf 22 (sau bảng 遍干) 「宫生门奇为和，门生宫为仪，宫克门为害，门克宫为制」 ghi ngược với câu ca "
            "chương 5 và Xu Yếu: coi là lời người biên, không dùng (" + CHOT3 + "). Tên 义 lấy từ Xu Yếu tr.pdf 31.",
            "XY-T tr.pdf 29 [không in số] 「即門尅其宮之理也」 | XY-T tr.pdf 31 [không in số] 「即宮生其門之謂歟」"),
    dong_mp("L3M-SK-04", SKM, "Sinh khắc giữa hai cung",
            "Tầng 1: ngũ hành hai cung. Tầng 2: can thiên, can địa và ám can chi của hai cung. Ghi chiều: đến phù / đến ức / "
            "đi phù / đi ức; hỗ khắc; hiệp sinh; đều tỷ (cùng hành); đồng cung (hai đối tượng cùng một cung).",
            "XY-T", "tr.pdf 67–68", XY.format("67–68"), "互尅紛紛爭切切", MAY,
            "Chỉ Quy không xét giữa hai cung ở L3. Bài giảng MP-TXL tr.pdf 46: can hai cung ghép song song (thiên–thiên, "
            "địa–địa) hoặc chéo (thiên–địa); máy ghi rõ lớp của từng cặp.",
            "XY-T tr.pdf 68 [không in số] 「看其來扶來抑往扶往抑之四端」 | XY-T tr.pdf 72 [không in số] 「用命一處主客歸一謂之同宮」"),
    dong_mp("L3M-SK-05", SKM, "Liên, Thuộc, Gián, Quan",
            "Liên: hai can cùng hành liền nhau ở hai cung (Nhâm–Quý, Canh–Tân); Thuộc: cùng một can thấy ở hai cung; Gián: "
            "cung nằm giữa mệnh và dụng; Quan: 4 cung trước và 4 cung sau tính từ bản vị.",
            "XY-T", "tr.pdf 66–67", XY.format("66–67"), "關者從本位數去前四宮後四宮者也", MAY,
            "Để L5, L3 không tính (" + CHOT1 + ", điểm 4)."),

    # ---- Vượng suy ----
    dong_mp("L3M-VS-01", VSM, "Vượng động theo cung đóng (旺動章)",
            "Kỳ nghi thiên bàn: Giáp Ất ở 3, 4; Bính Đinh ở 9; Mậu Kỷ ở 2, 5, 8; Canh Tân ở 6, 7; Nhâm Quý ở 1. Môn: Hưu ở "
            "6, 7; Cảnh ở 4; Sinh, Tử ở 9 và cung Thổ; Khai, Kinh ở cung Thổ và Kim; Thương, Đỗ ở cung Thủy và Mộc. Sao: Bồng "
            "ở 6, 7; Anh ở 3, 4; Nhuế, Nhậm, Cầm ở 9; Xung, Phụ ở 1, 3, 4; Tâm, Trụ ở cung Kim và Thổ. Thần: Chu Tước, Đằng Xà "
            "ở 9; Thái Âm, Cửu Thiên ở 6, 7; Câu Trần, Cửu Địa ở 2, 5, 8; Lục Hợp ở 3, 4; Thái Thường ở 7 (Dậu); Bạch Hổ ở "
            "6, 7; Huyền Vũ ở 1; Trực Phù ở 9. Phục ngâm, phản ngâm thì không tính. Ở cung can giờ thiên bàn thì đều vượng "
            "(「临于时上全为旺」).",
            "MP-LD", "tr.pdf 20", "20", "又有一般旺动章", ANH + "tr.pdf 20 (16/11)",
            "Ba ô câu ca theo " + CHOT2 + ", điểm 8: Cảnh chỉ ở 4; 「三土」 = cung Thổ 2·5·8; Xung, Phụ thêm cung 1 theo lời "
            "chú gốc. Phục / phản ngâm: sao, môn theo cung gốc; kỳ nghi theo L3M-VS-04; thần: thiên thần trùng thần địa bàn "
            "cùng cung là phục, ở cung đối xung với thần địa bàn cùng tên là phản (suy ra, sách không nói thần phục ngâm). "
            "Khác Chỉ Quy: Chỉ Quy xếp vượng suy theo mùa.",
            "MP-TXL tr.pdf 65 [in 63] 「但伏吟格不以旺动论」"),
    dong_mp("L3M-VS-04", VSM, "Phục ngâm, phản ngâm",
            "Phục ngâm: sao về cung gốc (Bồng ở Khảm), môn về cung gốc (Cảnh ở 9), can thiên trùng can địa (Mậu trên Mậu). "
            "Phản ngâm: sao, môn ở cung đối xung của cung gốc (Bồng ở 9, Sinh ở 2), can theo tàng chi xung (Mậu trên Tân, "
            "tức ba cặp 支破). Trung 5 không có cung đối xung.",
            "MP-LD", "tr.pdf 21", "21", "戊戊己己伏吟名", ANH + "tr.pdf 21 (06/12/2026)",
            "Chỉ Quy xét sao, Trực Phù, môn; Minh Pháp xét sao, môn và cả kỳ nghi. Phục ngâm làm hợp thêm chặt, phản ngâm làm "
            "xung thêm tan (Xu Yếu tr.pdf 51, L5).",
            "MP-LD tr.pdf 21 [in 21] 「戊加辛上返吟过」"),
    dong_mp("L3M-VS-02", VSM, "Vượng suy theo tháng (旺相休囚死)",
            "Hành của cung, can, sao, môn, thần xếp theo hành đương lệnh của tháng: cùng hành 旺, lệnh sinh 相, sinh lệnh 休, "
            "khắc lệnh 囚, lệnh khắc 死; tháng tứ quý là Thổ. Hiện thêm: cung có chi tháng, chi ngày, chi giờ (得月建日时之值).",
            "XY-T", "tr.pdf 76", XY.format(76), "旺相自然不畏死", MAY,
            "Xu Yếu không in bảng 5 khí: mượn bảng chuẩn như L3D-VS-01 (" + CHOT1 + ", điểm 2). L3 hiện cả lớp theo cung "
            "(旺動, L3M-VS-01) lẫn lớp theo tháng, ghi rõ lớp."),
    dong_mp("L3M-VS-03", VSM, "Chân vượng, chân suy, giả vượng, giả suy",
            "Chân vượng: đương lệnh và được nguyệt kiến, ngày, giờ trợ. Chân suy: tử tù và bị tháng hoặc ngày phá. Giả suy: "
            "suy không do lệnh nhưng được tháng, ngày sinh hợp. Giả vượng: vượng không do đương lệnh, lại không được trợ. Suy "
            "gặp không, mộ thì càng suy; vượng gặp không, mộ thì chỉ trắc trở tạm thời (L5).",
            "XY-T", "tr.pdf 78", XY.format(78), "真旺真衰須辨微", MAY,
            "Cách đọc máy dùng: xét ở cung theo bậc 5 khí của tháng; 旺 = đương lệnh, 相 = vượng không do đương lệnh, "
            "休 / 囚 / 死 = suy không do lệnh (giả suy xét cả ba bậc, anh Dũng chốt 05/12/2026), 囚 / 死 = tử tù (chân suy). "
            "'Trợ' (得月建日時之值) = cung có chi tháng, ngày hoặc giờ; 'sinh hợp' = hành chi tháng / ngày sinh hành cung, "
            "hoặc chi tháng / ngày lục hợp một chi của cung. Chân suy và giả suy có thể cùng có (「真旺真衰之際，內中隱假」).",
            "XY-T tr.pdf 80 [không in số] 「衰宮隱旺當言旺」"),
]

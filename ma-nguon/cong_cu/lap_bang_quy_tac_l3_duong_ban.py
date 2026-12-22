"""Các dòng quy tắc L3 Dương Bàn (Chuyển Bàn) theo Thần Kỳ Chi Môn (TKCM) và Khai Ngộ Chi Môn (KNCM): mã L3D-….

Lượt 1 của KE_HOACH_L3_L5_DUONG_BAN (12/11/2026). `lap_bang_quy_tac_l3.py` nối DONG_DB vào cuối quy-tac/quy_tac_L3.csv
(các dòng Phi Bàn giữ nguyên). Trang in: TKCM = tr.pdf − 20, KNCM = tr.pdf − 28. Trong mỗi chủ đề, dòng TKCM
(sách chủ đạo) đứng trước dòng KNCM (kiem_quy_tac.py kiểm).
"""
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh "
MAY = "Có vị trí (khóa khớp máy)"
DUYET = "anh Dũng duyệt 12/11/2026 sau khi đo trên lời tác giả hai sách (bao-cao/luot-1-l3-duong-ban/do_l3.py)"


def dong_db(ma, chu_de, chu_de_nho, noi_dung, sach, vi_tri, trang_in, khoa, trang_thai, ghi_chu="", nguon_phu="",
            bien_the="", gia_tri_bien_the=""):
    return {"ma": ma, "tang": "L3", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": "Dương Bàn", "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu, "trang_thai": trang_thai,
            "ghi_chu": ghi_chu, "nhap_goc": "trích tay 12/11/2026"}


NHD = "L3D ngũ hành bát thần"
TKD = "L3D tuần không, dịch mã, nội ngoại"
VSD = "L3D vượng suy"
TSD = "L3D mười hai trường sinh"
MCD = "L3D môn với cung"
KHD = "L3D kích hình"
NMD = "L3D nhập mộ"
TCD = "L3D tam kỳ thụ chế"
PPD = "L3D phục ngâm, phản ngâm"

DONG_DB = [
    dong_db("L3D-NH-01", NHD, "Ngũ hành bát thần theo TKCM",
            "Trực Phù Thổ (tính chất Mậu Kỷ trung ương); Đằng Xà Hỏa; Thái Âm Kim (âm kim); Lục Hợp Mộc; Bạch Hổ Kim; "
            "Huyền Vũ Thủy; Cửu Địa Thổ; Cửu Thiên Kim. Chỉ 8 thần thiên bàn.",
            "TKCM", "tr.pdf 140–141", "120–121", "它具有戊、己中央土的性质", MAY,
            "Khác Phi Bàn của Chỉ Quy (L3-NH-02) ở Trực Phù, Đằng Xà, Thái Âm. Hành của Trực Phù khác KNCM → V34. "
            "Chỉ dùng để xếp vượng suy của thần theo tháng (L3D-VS-04); thần không so ngũ hành với cung "
            "(TKCM tr.pdf 179 [in 159]).", "", "V34", "b"),
    dong_db("L3D-NH-02", NHD, "Ngũ hành thần Trực Phù theo KNCM",
            "Trực Phù thuộc Giáp Mộc phương đông (vì Giáp ẩn dưới nó). Bảy thần còn lại như L3D-NH-01.",
            "KNCM", "tr.pdf 84–86", "56–58", "也应该属于东方甲木的性质", MAY,
            "Mặc định của V34 theo nguyên tắc anh Dũng duyệt 11/11/2026: hai sách khác nhau thì theo KNCM (viết sau).",
            "", "V34", "a"),

    dong_db("L3D-TK-01", TKD, "Tuần không: bảng chi",
            "Hai chi tuần không của một tuần như bảng chuẩn (L3-TK-01): Giáp Tý không Tuất Hợi… Sách chỉ dùng, không in bảng.",
            "TKCM", "tr.pdf 180–181", "160–161", "值符落在旬空，必以出旬论断", MAY,
            "Dùng lại hàm tuan_khong, cung_khong của bộ Phi Bàn (cùng bảng chi)."),
    dong_db("L3D-DM-01", TKD, "Dịch Mã theo chi giờ",
            "Chi giờ Thân, Tý, Thìn → mã ở Dần; Dần, Ngọ, Tuất → Thân; Tỵ, Dậu, Sửu → Hợi; Hợi, Mão, Mùi → Tỵ. "
            "Cung của mã là cung có chi đó.",
            "TKCM", "tr.pdf 352", "332", "申子辰马在寅", MAY,
            "TKCM không định nghĩa, chỉ dùng trong ví dụ; KNCM nói rõ theo chi giờ. Khớp 6 / 6 ví dụ TKCM (đo ở kế hoạch).",
            "KNCM tr.pdf 118 [in 90] 「申、子、辰，马在寅」"),
    dong_db("L3D-NN-01", TKD, "Nội bàn, ngoại bàn",
            "Dương độn: cung 1, 8, 3, 4 là nội (gần, nhanh); 9, 2, 7, 6 là ngoại (xa, chậm). Âm độn ngược lại.",
            "TKCM", "tr.pdf 179", "159", "阳遁以一、八、三、四宫为内、为近、为快", MAY,
            "Trung 5 gửi Khôn 2 nên theo Khôn 2.", "KNCM tr.pdf 124 [in 96] 「以一、八、三、四宫为内盘」"),
    dong_db("L3D-TK-02", TKD, "Tuần không theo trụ nào; cung trống",
            "Thường chỉ đánh dấu tuần không của trụ giờ; tuần của trụ ngày đôi khi cũng dùng. Cung có một chi trong tuần "
            "không là cung trống. Hệ thống hiện cả hai, mỗi cái ghi rõ trụ; trụ giờ là chính.",
            "KNCM", "tr.pdf 117–118", "89–90", "一般情况下只标时干空亡之处即可", MAY,
            "Đo trên câu sách có cung: 129 câu chỉ khớp tuần giờ, 10 câu chỉ khớp tuần ngày (9 câu sách viết rõ "
            "「日干空亡」), 34 câu khớp cả hai; " + DUYET + "."),

    dong_db("L3D-VS-01", VSD, "Vượng tướng hưu tù tử theo tháng (can, môn, cung)",
            "Năm khí: tháng Dần Mão Mộc, Tỵ Ngọ Hỏa, Thân Dậu Kim, Hợi Tý Thủy, Thìn Mùi Tuất Sửu Thổ. Hành đương lệnh 旺; "
            "hành được lệnh sinh 相; hành sinh ra lệnh 休; hành khắc lệnh 囚; hành bị lệnh khắc 死.",
            "TKCM", "tr.pdf 132–135", "112–115", "开门属金，旺于秋季", ANH + "tr.pdf 132–135 [in 112–115] (11/11)",
            "TKCM chỉ viết cho 8 môn; KNCM nêu thành quy tắc chung của 「地上五行」. Câu 「特别是X月」 của TKCM không lập trình "
            "(tháng nêu là chi của cung gốc môn, trái bảng). Câu 死门 in thiếu 休 và ghi 旺于秋季: in sai, theo bảng 5 khí. "
            "Khác bảng 4 mùa của Chỉ Quy (L3-VS-01) ở 49 / 60 ô.",
            "KNCM tr.pdf 66 [in 38] 「当令者旺，我生者相，生我者休，克我者囚，我克者死」"),
    dong_db("L3D-VS-02", VSD, "Vượng suy cửu tinh theo tháng",
            "Câu ca 烟波钓叟歌, lấy sao làm gốc so: cùng hành tháng 相; sao sinh hành tháng 旺; hành tháng sinh sao 废; "
            "sao khắc hành tháng 休; hành tháng khắc sao 囚. Sao không có bậc 死.",
            "TKCM", "tr.pdf 138–139", "118–119", "与我同行即为相，我生之月诚为旺", ANH + "tr.pdf 139 [in 119] (12/11)",
            "L3 hiện cả bậc theo tháng (dòng này) lẫn theo cung (L3D-VS-03), không ghép; V33 chọn bậc dùng cho câu luận.",
            "TKCM tr.pdf 180 [in 160] 「八门、九星的旺衰则主要按月令、节气来断」", "V33", "b"),
    dong_db("L3D-VS-04", VSD, "Vượng suy bát thần theo tháng",
            "Thần xếp 旺相休囚死 theo hành của thần (L3D-NH-01, 02) với hành tháng như L3D-VS-01.",
            "TKCM", "tr.pdf 248–249", "228–229", "六合、杜门、震3宫皆属木，囚于月建", MAY,
            "Phần lý thuyết hai sách không nêu; lấy từ cách dùng trong ví dụ (六合 Mộc 囚于月建, 九地 Thổ 旺于月建 ở tháng Tuất). "
            "Hành Trực Phù theo V34."),
    dong_db("L3D-VS-05", VSD, "Cung lâm nguyệt kiến là đương lệnh",
            "Cung có chi của tháng (ví dụ tháng Tuất, Hợi: Càn 6; tháng Tỵ: Tốn 4; tháng Dần: Cấn 8) là cung 当令 trong "
            "tháng đó. Hiện thêm bên cạnh bậc 5 khí của L3D-VS-01, không thay.",
            "TKCM", "tr.pdf 249", "229", "今月建戌，乾宫正在当令之月", MAY,
            "Phần lý thuyết không nêu; lấy từ lời luận ví dụ, tác giả dùng ở cả hai sách (TKCM tr.pdf 194 「戌月乾宫当令」, "
            "tr.pdf 201 「巳月…巽4宫当令」; KNCM tr.pdf 267 「寅月艮宫当令」). Khi nói can 「临月建」 tác giả cũng chỉ cung này. "
            "Thêm 12/11/2026 sau khi so máy với đáp án: 5 khí cho Càn 6 tháng Tuất là 相, tác giả gọi 当令最旺.",
            "KNCM tr.pdf 267 [in 239] 「寅月艮宫当令」"),
    dong_db("L3D-VS-03", VSD, "Vượng suy cửu tinh theo cung",
            "Cùng nhãn câu ca như L3D-VS-02 nhưng so hành sao với hành của cung sao rơi vào: cùng hành 相; sao sinh cung 旺; "
            "cung sinh sao 废; sao khắc cung 休; cung khắc sao 囚. Lấy cung làm chính, tháng làm phụ.",
            "KNCM", "tr.pdf 66–67", "38–39", "应以落宫为主来判断", ANH + "tr.pdf 67 [in 39] (12/11)",
            "Mặc định của V33 (anh Dũng duyệt 11/11/2026).", "", "V33", "a"),

    dong_db("L3D-TS-01", TSD, "Mười hai trường sinh của thập can",
            "Giáp trường sinh ở Hợi, Bính Mậu ở Dần, Canh ở Tỵ, Nhâm ở Thân, đi thuận; Ất ở Ngọ, Đinh Kỷ ở Dậu, Tân ở Tý, "
            "Quý ở Mão, đi nghịch. Thứ tự: 长生 沐浴 冠带 临官 帝旺 衰 病 死 墓 绝 胎 养.",
            "TKCM", "tr.pdf 128", "108", "乙木按阳死阴生，逆行十二宫", ANH + "tr.pdf 128 [in 108] (12/11)",
            "TKCM chỉ kê 5 mốc (长生, 帝旺, 死, 墓, 绝) cho mỗi can; đủ 12 trạng thái theo KNCM (L3D-TS-02)."),
    dong_db("L3D-TS-02", TSD, "Trạng thái của can theo cung",
            "Can ở cung nào thì lấy trạng thái theo chi của cung đó. Cung góc (Cấn 8, Tốn 4, Khôn 2, Càn 6) có 2 chi nên "
            "có 2 trạng thái, hiện cả hai. Mậu như Bính, Kỷ như Đinh. Trung 5 không có chi: can địa bàn Trung 5 tính ở Khôn 2.",
            "KNCM", "tr.pdf 68–76", "40–48", "阳土戊土与阳火丙火的十二种状态相同", MAY,
            "Sách không nói lớp thì can là can thiên bàn (TKCM 124 câu chỉ khớp thiên, 2 câu chỉ khớp địa; KNCM 200 và 2); "
            "can địa bàn vẫn tính, ghi rõ lớp; " + DUYET + "."),
    dong_db("L3D-TS-03", TSD, "Ba nhóm địa lợi",
            "长生, 沐浴, 冠带, 临官, 帝旺 là 旺相 (được địa lợi); 衰, 病, 死, 墓, 绝 là 休囚; 胎, 养 là 中平. Ở 10 ô cung góc có "
            "hai trạng thái khác nhóm (养/长生, 衰/帝旺) xếp 旺相 theo 长生 / 帝旺.",
            "KNCM", "tr.pdf 77", "49", "可以叫做中平阶段", ANH + "tr.pdf 77 [in 49] (12/11)",
            "Cách xếp 10 ô lẫn nhóm sách không nêu: suy từ ví dụ, tác giả chọn 长生 / 帝旺 ở 20 / 20 câu (TKCM 8, KNCM 12); "
            + DUYET + "."),

    dong_db("L3D-MC-01", MCD, "Môn bức, chế, hòa, nghĩa",
            "Môn khắc cung là 迫; cung khắc môn là 制; môn sinh cung là 和; cung sinh môn là 义. Cùng hành là 比和.",
            "TKCM", "tr.pdf 135", "115", "宫称作“和”，宫生门称作“义”", ANH + "tr.pdf 135, 158, 162 (11/11)",
            "TKCM tr.pdf 158 [in 138] mục 门宫和义 in ngược (宫生门为和); theo tr.pdf 135, 162 và KNCM tr.pdf 80 (KNCM nói đoạn "
            "tr.pdf 135 của TKCM 「讲得对」); " + DUYET + ". Ngược bộ Phi Bàn của Chỉ Quy (L4-CC-30), bộ đó giữ nguyên.",
            "TKCM tr.pdf 162 [in 142] 「门生宫为和，宫生门为义」 | KNCM tr.pdf 80 [in 52] 「门生宫称为“和”，宫生门称为“义”」"),
    dong_db("L3D-MC-02", MCD, "Nhãn môn lâm cung (8 môn × 8 cung)",
            "Mỗi môn ở từng cung có nhãn của sách: 伏吟, 反吟, 入墓, 受制 / 受克, 为迫 / 被迫, 大吉, 次吉, 旺相, 比和, 泄气, 受生, "
            "生旺, 生宫, 相生… 63 / 64 ô; 伤门 ở 巽4 sách không ghi nên không có nhãn.",
            "TKCM", "tr.pdf 132–135", "112–115", "开门居乾宫伏吟，居巽宫反吟，居艮宫入墓",
            ANH + "tr.pdf 132–135 [in 112–115] (11/11)",
            "Giữ nguyên chữ sách, không gán cát hung thêm. Nhãn 伏吟, 反吟, 入墓 trùng L3D-PP-01, 02 và L3D-NM-04."),

    dong_db("L3D-KH-01", KHD, "Lục nghi kích hình: nghi thiên bàn",
            "Can thiên bàn: Mậu (Giáp Tý) ở Chấn 3; Kỷ (Giáp Tuất) ở Khôn 2; Canh (Giáp Thân) ở Cấn 8; Tân (Giáp Ngọ) ở Ly 9; "
            "Nhâm (Giáp Thìn) ở Tốn 4; Quý (Giáp Dần) ở Tốn 4. Mặc định xét mọi nghi, ghi chú khi là nghi Trực Phù.",
            "TKCM", "tr.pdf 161", "141", "加地盘与值符相刑的宫", ANH + "tr.pdf 161 [in 141] (11/11)",
            "Câu định nghĩa TKCM chỉ nói nghi Trực Phù (V36 d) nhưng lời tác giả gọi kích hình cho nghi không phải Trực Phù ở "
            "27 câu, nghi Trực Phù 5 câu; " + DUYET + ".",
            "KNCM tr.pdf 150 [in 122] 「古籍中只讲六甲落宫形成的六个击刑格」", "V36", "a"),
    dong_db("L3D-KH-02", KHD, "Lục nghi kích hình: nghi địa bàn",
            "Nghi địa bàn ở đúng cung hình của bảng 6 nghi cũng gọi kích hình; cố định cả cục, ghi rõ lớp địa bàn.",
            "TKCM", "tr.pdf 194", "174", "4宫为六仪击刑", MAY,
            "Không có trong phần lý thuyết; lấy từ lời luận ví dụ: 3 câu (TKCM tr.pdf 194, 269; KNCM tr.pdf 299). "
            "Chỉ có ở V36 (a); " + DUYET + ".", "", "V36", "a"),
    dong_db("L3D-KH-03", KHD, "Lục nghi kích hình: cặp thiên trên địa",
            "Can thiên bàn trên can địa bàn: Tân trên Tân (午午自刑), Nhâm trên Nhâm (辰辰自刑), Canh trên Quý (申寅相刑).",
            "KNCM", "tr.pdf 150", "122", "天盘与地盘三奇六仪之间也可以形成击刑格", ANH + "tr.pdf 150 [in 122] (12/11)",
            "Khớp 10 câu của hai sách (5 câu nằm trong TKCM, ví dụ tr.pdf 189 「午午自刑」 ở Tốn 4). Phần đề xuất theo chi ngày "
            "ở tr.pdf 150–151 tác giả nói 「大家不妨在实践中进行检验」 (cứ thử nghiệm) nên không lập trình.", "", "V36", "a"),

    dong_db("L3D-NM-01", NMD, "Tam kỳ nhập mộ",
            "Ất ở Càn 6 (mộ Tuất) hoặc Khôn 2 (mộc mộ ở Mùi); Bính ở Càn 6; Đinh ở Cấn 8.",
            "TKCM", "tr.pdf 161", "141", "天盘乙奇,加地盘乾六宫", ANH + "tr.pdf 161–162 [in 141–142] (11/11)",
            "KNCM phần lý thuyết chỉ ghi Ất ở Càn 6 (V37 b) nhưng 3 / 3 câu ví dụ KNCM gọi Ất ở Khôn 2 là 入墓 / 入库; "
            "TKCM 7 câu ở Càn 6, 6 câu ở Khôn 2; " + DUYET + ". Tính cho cả can địa bàn, ghi rõ lớp.",
            "KNCM tr.pdf 151 [in 123] 「乙奇落乾6宫」", "V37", "a"),
    dong_db("L3D-NM-02", NMD, "Thời can nhập mộ theo TKCM",
            "Can giờ ở thiên bàn đến cung mộ của nó; sách nêu 6 ví dụ: giờ Bính Tuất, Nhâm Thìn, Quý Mùi, Mậu Tuất, Kỷ Sửu, "
            "Đinh Sửu.",
            "TKCM", "tr.pdf 162", "142", "用事时时辰天干在天盘", ANH + "tr.pdf 162 [in 142] (11/11)",
            "Hai cách đọc (6 giờ bất kể cung, hoặc phải đúng cung mộ) nên giá trị (b) của V35 chưa lập trình; mặc định theo "
            "KNCM (L3D-NM-05). Ví dụ thứ 6 sách in thiếu chữ 丁.", "", "V35", "b"),
    dong_db("L3D-NM-03", NMD, "Bảng mộ của thập can",
            "Thìn (Tốn 4) là mộ của Nhâm, Tân; Tuất (Càn 6) của Bính, Mậu, Ất; Sửu (Cấn 8) của Canh, Đinh, Kỷ; Mùi (Khôn 2) "
            "của Giáp, Quý. Can ở cung có chi mộ là nhập mộ; tính cho can thiên bàn và can địa bàn, ghi rõ lớp.",
            "TKCM", "tr.pdf 128", "108", "辰、戌、丑、未为四库，又为四墓", ANH + "tr.pdf 128 [in 108] (12/11)",
            "Lời tác giả gọi nhập mộ cho lục nghi và cho can địa bàn (TKCM 9 câu 「地盘…入墓」, KNCM 1 câu)."),
    dong_db("L3D-NM-04", NMD, "Môn nhập mộ",
            "Khai, Kinh ở Cấn 8; Hưu ở Tốn 4; Sinh, Tử ở Tốn 4; Thương, Đỗ ở Khôn 2; Cảnh ở Càn 6.",
            "TKCM", "tr.pdf 132–135", "112–115", "休门居坎宫为伏吟，居离宫反吟，居巽宫入墓",
            ANH + "tr.pdf 132–135 [in 112–115] (11/11)",
            "Giống bảng môn của Chỉ Quy (L3-NM-03). Sao nhập mộ: phần lý thuyết hai sách không có, không lập trình."),
    dong_db("L3D-NM-07", NMD, "Sao, thần nhập mộ theo ngũ hành",
            "Sao và thần ở cung mộ của hành mình là nhập mộ, cùng bảng mộ với 8 môn: Mộc ở Khôn 2, Hỏa ở Càn 6, Kim ở Cấn 8, "
            "Thủy và Thổ ở Tốn 4. Hành của Trực Phù theo V34.",
            "TKCM", "tr.pdf 285", "265", "但天辅落2宫为入墓", MAY,
            "Phần lý thuyết hai sách không nêu; lấy từ lời luận ví dụ, và chỉ hành Mộc ở Khôn 2 có câu sách: 6 câu (TKCM "
            "tr.pdf 285, 355, 395: Thiên Phụ; KNCM tr.pdf 315: Thiên Xung, Lục Hợp; tr.pdf 367: Lục Hợp). Các hành khác suy "
            "theo bảng mộ của môn (L3D-NM-04). Trên bàn ví dụ, sao Mộc ở Khôn 2 có 53 bàn (tác giả gọi nhập mộ 4 lần), Lục Hợp "
            "ở Khôn 2 có 37 bàn (gọi 2 lần); 360 / 1.080 bàn có ít nhất một sao nhập mộ. Anh Dũng duyệt 12/11/2026 (lượt 2). "
            "Cùng lần duyệt: môn ở cung mộ mà 旺 hoặc 相 theo tháng thì ghi 入库 như can (L3D-NM-06).",
            "KNCM tr.pdf 315 [in 287] 「在坤宫皆入墓」"),
    dong_db("L3D-NM-05", NMD, "Thời can nhập mộ theo KNCM",
            "Can giờ (thiên bàn) rơi cung mộ của nó, không giới hạn ở 6 giờ Mậu Tuất, Kỷ Sửu, Bính Tuất, Đinh Sửu, Nhâm Thìn, "
            "Quý Mùi; phân mộ / khố theo vượng suy.",
            "KNCM", "tr.pdf 151", "123", "不局限于戊戌、己丑、丙戌、丁丑、壬辰、癸未六个时辰", ANH + "tr.pdf 151 [in 123] (12/11)",
            "Mặc định của V35 theo nguyên tắc anh Dũng duyệt 11/11/2026 (KNCM tự nói sửa).", "", "V35", "a"),
    dong_db("L3D-NM-06", NMD, "Phân nhập mộ với nhập khố",
            "Can đang 旺 hoặc 相 theo tháng mà rơi cung mộ thì gọi 入库 (tạm cất, bị xung thì ra); can 休, 囚, 死 theo tháng "
            "thì là 入墓 thật. Cặp can thiên và can địa có chi tuần thủ xung nhau (ví dụ Tân trên Mậu: Ngọ xung Tý) thì "
            "「冲则不为入墓」: hệ thống ghi chú, không tự bỏ trạng thái.",
            "KNCM", "tr.pdf 77–78", "49–50", "如果落宫在墓地，就不叫入墓", ANH + "tr.pdf 77, 78 [in 49, 50] (12/11)",
            "Theo đúng chữ 「旺相」 của quy tắc và ví dụ Tân tháng Thìn 「入辰库」. Lời ví dụ KNCM: can bậc 旺 gọi khố 6 lần, gọi mộ "
            "2 lần; can bậc 相 gọi mộ 7 lần, không lần nào gọi khố (khớp 22 / 32; cách chỉ 旺 là khố khớp 29 / 32). Hệ thống "
            "ghi kèm bậc 旺 hay 相; " + DUYET + ".",
            "KNCM tr.pdf 78 [in 50] 「冲则不为入墓」"),

    dong_db("L3D-TC-01", TCD, "Tam kỳ thụ chế theo cung",
            "Bính, Đinh (thiên bàn) ở Khảm 1: hỏa nhập thủy hương; Ất ở Càn 6, Đoài 7: mộc nhập kim hương.",
            "TKCM", "tr.pdf 162", "142", "丙奇、丁奇加临地盘坎一宫", ANH + "tr.pdf 162 [in 142] (11/11)",
            "KNCM thêm: phải xét vượng suy theo tháng, không phán cứng (L5).",
            "KNCM tr.pdf 151 [in 123] 「丙、丁落坎1宫，乙落6、7宫」"),
    dong_db("L3D-TC-02", TCD, "Tam kỳ thụ hình khi gặp địa can khắc",
            "Bính, Đinh (thiên bàn) gặp địa can Nhâm, Quý; Ất gặp địa can Canh, Tân: cũng bị khắc chế (三奇受刑).",
            "TKCM", "tr.pdf 162", "142", "或遇地盘六仪庚、辛金，为木入金乡", ANH + "tr.pdf 162 [in 142] (11/11)",
            "KNCM không nhắc vế này, không nói bỏ; lời ví dụ TKCM có dùng (tr.pdf 359 「被地盘六仪之庚所刑」)."),

    dong_db("L3D-PP-01", PPD, "Phục ngâm",
            "Sao ở cung gốc là sao phục ngâm (kèm can thiên bàn trùng can địa bàn); môn ở cung gốc là môn phục ngâm. "
            "Cả bàn: xét riêng sao, môn. Thiên Cầm đi cùng Thiên Nhuế nên theo Thiên Nhuế.",
            "TKCM", "tr.pdf 163", "143", "凡九星在本宫不动，叫星伏吟", ANH + "tr.pdf 163 [in 143] (11/11)",
            "Đếm 1.080 bàn: sao phục 240, môn phục 240, cả hai 134. 值符伏吟 của TKCM trùng với sao phục ngâm; KNCM không "
            "xét thần (thần không có cung gốc, tr.pdf 86).",
            "KNCM tr.pdf 152 [in 124] 「有星伏吟、门伏吟和星、门都伏吟三种情况」"),
    dong_db("L3D-PP-02", PPD, "Phản ngâm",
            "Sao, môn đến cung đối xung của cung gốc là phản ngâm. Thiên Cầm theo Thiên Nhuế.",
            "TKCM", "tr.pdf 163–164", "143–144", "落到与它相对冲的地盘宫内", ANH + "tr.pdf 163–164 [in 143–144] (11/11)",
            "Đếm 1.080 bàn: sao phản 120, môn phản 120, cả hai 20. 值符反吟 của TKCM (thiên nghi trên địa nghi có chi tuần "
            "xung, tr.pdf 163) không lập trình: KNCM chỉ xét sao, môn (nguyên tắc anh Dũng duyệt 11/11/2026).",
            "KNCM tr.pdf 152 [in 124] 「九星、八门落到与它原来所在宫相对冲的宫中」"),
]

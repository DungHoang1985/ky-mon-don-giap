"""Mục dụng thần đợt L5a (13 nhóm việc, CQ quyển 6–11; kế hoạch KE_HOACH_L5_PHI_BAN.md mục 2c): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import (AM_TINH, C, CHT, DUONG_TINH, H, HUNG_TG, K, KH_CAT_HUNG, KH_HAI_PHAN, L2B, Muc, PHAN_DA, QU13, SD1,
                   THAN_CR, UT_KHONG)

# Cặp DT-ZR-01 「必升」 / DT-ZR-05 「亦不升也」 (CQ tr.pdf 49) cùng áp 80 / 1.080 bàn quét. Anh Dũng chốt 18/12/2026 (phương án A,
# qua điều phối): DT-ZR-05 thắng (L5-QU-15: câu sau nói riêng ca «vượng + cách tốt» mà can năm, chi tháng không sinh). Hằng còn giữ
# cách kia ("ket_hop" = giữ cả hai câu, lời luận thuận + nghịch) để đổi một chỗ nếu cần.
CAP_ZR_01_05 = "uu_tien"
A2_CHI = ("A2 đổi từ can tháng sang chi tháng 18/12/2026 sau kiểm mù (Thủy Còi quyết theo quyền anh Dũng giao: mục "
          "占降调 kề bên dùng chữ riêng 「月干」)")
_LY_ZR = ("cửa Khai vượng, được tam kỳ, có cách tốt (câu «chắc thăng») mà cả can năm lẫn cung chi tháng không sinh cửa Khai (câu «cũng "
          "không thăng»): CQ tr.pdf 49 nói câu sau sau câu trước, không nói câu nào thắng")
DS = [
    Muc("DT-TJ", "占投军", 46, {"武士": "sao:冲", "主帅": "值符"}, (
        C("DT-TJ-01", [("sinh", "主帅", "武士")], "一见即投合", "值符宫生天冲宫", 46),
        C("DT-TJ-02", [("sinh", "武士", "主帅")], "一见即投合", "及天冲宫生值符", 46, "OCR in 官 thay 宫"),
        C("DT-TJ-03", [(H, [("khac", "主帅", "武士"), ("khac", "武士", "主帅")])], "定不收录", "如彼此相克定不收录", 46),
        C("DT-TJ-04", [("la", "主帅", ("sao:冲",))], "去即为部长，后必大用", "天冲即作值符", 46),
        C("DT-TJ-05", [("phuc_ngam",)], "空回", "伏吟空回", 46, QU13),
        C("DT-TJ-06", [("phan_ngam",)], "反覆不准", "返吟反覆不准", 46, QU13),
    ), "以天冲为武", ghi_chu="ảnh in 「以天冲为武士」 (OCR rớt 士)", dung_than=("武士", "主帅")),

    Muc("DT-ZL", "占贼来去", 46, {"庚": "can:庚@thiên", "白入荧": "cach:L4-HC-05", "荧入白": "cach:L4-HC-06"}, (
        C("DT-ZL-01", [("ngoai", "庚")], "主不至", "六庚落外界主不至", 46),
        C("DT-ZL-02", [("cung_khac", "庚")], "为安营不稳，自惊而退", "落宫被克者为安营不稳", 46),
        C("DT-ZL-03", [("khac_cung", "庚"), (H, [("than", "庚", "元"), ("sao_o", "庚", "蓬"), ("than", "庚", "白")])],
          "必大胜", "六庚克所落之宫", 46),
        C("DT-ZL-04", [("than", "庚", "天")], "必大张声势，鸣鼓而进", "庚得九天", 46),
        C("DT-ZL-05", [("than", "庚", "地")], "则偃旗息鼓而来", "庚得九地则偃旗息鼓而来", 46),
        C("DT-ZL-06", [("boi_canh", "贼已入境"), ("noi", "庚")], "为不去", "看六庚在内四宫为不去", 46),
        C("DT-ZL-07", [("boi_canh", "贼已入境"), ("ngoai", "庚")], "为去", "外四宫为去", 46),
        C("DT-ZL-08", [("co", "白入荧")], "主贼来", "太白人荧虽主贼", 46, "太白入荧 = L4-HC-05"),
        C("DT-ZL-09", [("co", "白入荧"), ("ngoai", "白入荧")], "亦主不来", "亦主不来荧入太白", 47),
        C("DT-ZL-10", [("co", "荧入白")], "主贼去", "荧入太白虽主贼去", 47, "荧入太白 = L4-HC-06"),
        C("DT-ZL-11", [("co", "荧入白"), ("noi", "荧入白")], "亦主不去", "若在内界亦主不去", 47),
    ), "敌兵来去先分界限", ghi_chu="六庚 lấy thiên bàn: sách nói 「六庚之地盘」 (can dưới 六庚), tức 六庚 ở thiên bàn",
        dung_than=("庚",)),

    Muc("DT-SB", "占胜败", 47, {"主": "值符", "客": "can:庚@thiên", "景惊": ("mon:景", "mon:惊"), "日干": "tru:日"}, (
        C("DT-SB-01", [("khac", "主", "客")], "主胜", "值符宫克六庚宫主胜", 47),
        C("DT-SB-02", [("khac", "客", "主")], "客胜", "六庚宫克值符宫客胜", 47),
        C("DT-SB-03", [("vuong", "主")], "旺相为胜（主）", "又论旺相为胜休囚为负", 47, "vượng suy của sao Trực Phù"),
        C("DT-SB-04", [("vuong", "客")], "旺相为胜（客）", "又论旺相为胜休囚为负", 47, "vượng suy của can 庚"),
        C("DT-SB-05", [("suy", "主", ("休", "囚"))], "休囚为负（主）", "又论旺相为胜休囚为负", 47),
        C("DT-SB-06", [("suy", "客", ("休", "囚"))], "休囚为负（客）", "又论旺相为胜休囚为负", 47),
        C("DT-SB-07", [(H, [("mon", "主", "景惊"), ("tuong_sinh", "景惊", "主")])], "则主胜",
          "或二门宫与主宫相生则主胜", 47),
        C("DT-SB-08", [(H, [("mon", "客", "景惊"), ("tuong_sinh", "景惊", "客")])], "则客胜",
          "或二门宫与客相生则客胜", 47),
        C("DT-SB-09", [("tuong_sinh", "主", "客")], "来必讲和", "如主客宫相生来必讲和", 47),
        C("DT-SB-10", [("vuong", "主"), ("vuong", "客"), ("mon", "主", "景惊"), ("mon", "客", "景惊"),
                       (K, ("khac", "主", "客")), (K, ("khac", "客", "主")), (K, ("kich_hinh", "主")),
                       (K, ("kich_hinh", "客"))], "其力相等，则两相恐惧，不战而退", "不战而退", 47,
          "「不相刑克」: không khắc nhau và không 击刑 (tôi tự chọn)"),
        C("DT-SB-11", [("dong_cung", "主", "客")], "是主客同宫，主二家不分胜负", "如六庚为值符是主客同宫", 47),
        C("DT-SB-12", [("gia", "日干", "can:庚")], "主胜", "又日干加庚主胜", 47),
        C("DT-SB-13", [("gia", "can:庚", "日干")], "客胜", "庚加日干客胜", 47),
    ), "以值符所落之宫为主六庚所落之宫为客", chu_khach=("主", "客"), dung_than=("主", "客"),
        ghi_chu="六庚 lấy thiên bàn: ví dụ của sách 「天柱为值符，上带六庚」"),

    Muc("DT-WV", "占文武升迁", 49, {"门": "mon:开", "年命": "nguoi:日干", "太岁": "tru:年", "值符": "值符", "月建": "chi_tru:月"}, (
        C("DT-WV-01", [("dac_ky", "门"), ("vuong", "门"), ("sinh", "门", "年命")], "必升",
          "二门乘三奇再得旺相生其年命日干者必升", 49),
        C("DT-WV-02", [("sinh", "太岁", "年命")], "必系天子特旨", "太岁来生年命日干者", 49),
        C("DT-WV-03", [("sinh", "值符", "年命")], "上司保举", "值符来生者上司保举", 49),
        C("DT-WV-04", [("sinh", "月建", "年命"), ("sinh", "月建", "mon:开")], "部臣保举", "部臣保举", 49,
          "「月建来生年命日干及开门者」: cung mang chi tháng (月建 = nguyệt kiến, cung cố định của chi, L0-LP-06) sinh cung 年命日干 "
          "và sinh cung cửa Khai (chữ sách 「开门」, không theo 门 văn / võ). Lập câu: anh Dũng chốt A2 phương án A 18/12/2026 "
          "(04-diem-can-anh-chon.md); " + A2_CHI + ". Trước 18/12/2026: ChuaHoTro (sách không nói can hay chi tháng)"),
        C("DT-WV-05", [("vuong", "门"), ("tuong_sinh", "门", "年命")], "升之必速", "开门再得旺相相生升之必速", 49),
        C("DT-WV-06", [(CHT, "「得门」, 「得奇」: sách không nói của yếu tố nào")], "亦升", "得门不得奇亦升", 49),
        C("DT-WV-07", [(CHT, "「得奇」, 「得门」: sách không nói của yếu tố nào")], "只加衔，不升", "得奇不得门只加衔不升", 49),
    ), "文官看开门武官看杜门", vai_theo_viec=(("武官", "门", "mon:杜"),), dung_than=("门", "年命")),

    Muc("DT-ZR", "占在任升迁", 49, {"开": "mon:开", "岁干": "tru:年", "月建": "chi_tru:月"}, (
        C("DT-ZR-01", [("cung_vuong", "开"), ("dac_ky", "开"), ("cat_cach", "开")], "必升", "再得三奇合吉格必升", 49,
          "「生旺宫」: vượng suy của cung (tôi tự chọn)"),
        C("DT-ZR-02", [("ton_tai", "岁干", [("than_xep", "岁干", "cat"), ("sinh", "岁干", "开")]),
                       ("ton_tai", "月建", [("than_xep", "月建", "cat"), ("sinh", "月建", "开")])], "定然高擢", "定然高擢", 49,
          "「再遇岁干、月建，乘吉神来生」: can năm (một cung của nó) và cung mang chi tháng (月建 = nguyệt kiến như DT-WV-04), mỗi "
          "cái có thần tốt (L5-SD-05) và sinh cung cửa Khai (cả hai; anh Dũng chốt A2 phương án A 18/12/2026; " + A2_CHI + "). "
          "Trước 18/12/2026: ChuaHoTro"),
        C("DT-ZR-03", [("cat_cach", "开"), (K, ("cung_vuong", "开"))], "亦不升也", "其有吉格而不旺相", 49),
        C("DT-ZR-04", [("cung_vuong", "开"), (K, ("cat_cach", "开"))], "亦不升也", "或旺相而无吉格", 49),
        C("DT-ZR-05", [("cung_vuong", "开"), ("cat_cach", "开"), (K, ("sinh", "岁干", "开")), (K, ("sinh", "月建", "开"))],
          "亦不升也", "及旺相吉格而岁干月建不来生", 49,
          "「及旺相吉格而岁干、月建不来生，亦不升也」: cung cửa Khai vượng và có cách tốt mà cả can năm lẫn cung chi tháng (月建) đều "
          "không sinh cung cửa Khai (vế phủ định của DT-ZR-02; anh Dũng chốt A2 phương án A 18/12/2026; " + A2_CHI + ")"),
    ), "当以开门决之", dung_than=("开",),
        cap_nguoc=(("DT-ZR-01", "DT-ZR-05", CAP_ZR_01_05, "A2 18/12/2026: " + _LY_ZR),),
        ket_hop=(("DT-ZR-01", "DT-ZR-05", _LY_ZR),) if CAP_ZR_01_05 == "ket_hop" else (),
        uu_tien=(("DT-ZR-05", "DT-ZR-01", _LY_ZR + " — câu sau thắng (anh Dũng chốt A 18/12/2026)"),) if CAP_ZR_01_05 == "uu_tien" else ()),

    Muc("DT-QG", "占求官", 49, {"开": "mon:开", "年命": "nguoi:日干"}, (
        C("DT-QG-01", [("sinh", "开", "年命"), ("ky_mon_cat_cach", "开")], "得官必速",
          "开门落宫生年命日干之宫再得三奇吉门吉格者", 49),
        C("DT-QG-02", [("sinh", "开", "年命"), (K, ("ky_mon_cat_cach", "开"))], "得官必迟", "不得三奇吉门吉格者得官必迟", 50),
        C("DT-QG-03", [(K, ("sinh", "开", "年命"))], "反此不得", "得官必迟反此不得", 50),
    ), "以开门落宫与年命日干宫决之", dung_than=("开", "年命")),

    Muc("DT-CR", "占出任何方", 50, {"开": "mon:开"}, (
        C("DT-CR-01", [("noi", "开")], "必近", "开门落于内四宫必近", 50),
        C("DT-CR-02", [("ngoai", "开")], "必远", "落于外四宫必远", 50),
        *[C(f"DT-CR-03-{c}", [("dia_can", "开", c)], f"{c}{PHAN_DA[c]}", "再以地盘所带之干分配九州", 50)
          for c in "甲乙丙丁戊己庚辛壬癸"],
        C("DT-CR-04", [(CHT, "phân dã theo chi 「子齐…」: sách không nói lấy chi nào")], "子齐…亥卫", "子齐", 50),
        *[C(f"DT-CR-05-{t}", [("than", "开", t)], v, "见元武主民间多盗", 50) for t, v in THAN_CR.items()],
        C("DT-CR-06", [(CHT, "「天乙、青龙」 không phải cửu thần Phi Bàn")], "天乙青龙、六合乃礼仪敦朴之俗", "天乙青龙", 50),
    ), "以天盘开门之落宫决之", dung_than=("开",)),

    Muc("DT-YG", "占谒贵", 50, {"贵": "mon:开", "日干": "tru:日"}, (
        C("DT-YG-01", [("vuong", "贵"), ("ky_mon_cat_cach", "贵"), ("sinh", "贵", "日干")], "去谒必见，见且有益，所求如意",
          "去谒必见", 50),
        C("DT-YG-02", [("bi_hoa", "贵", "日干")], "但求谒，主少迟", "与日干比和者", 50),
        C("DT-YG-03", [("dong_cung", "mon:开", "can:戊@thiên")], "主贵人有客，宜稍待", "主贵人有客宜稍待", 50,
          "「开门甲子戊同宫」: 开门 và 甲子戊 cùng cung"),
        C("DT-YG-04", [("phan_ngam", "贵")], "主贵人他往，不得见", "主贵人他往不得见", 50),
        C("DT-YG-05", [("mo", "贵")], "不得见", "库不得见", 50),
        C("DT-YG-06", [("cung_khac", "贵")], "贵人有忧事，不见，见亦无益", "贵人有忧事", 50, "「受制」 = cung khắc yếu tố"),
        C("DT-YG-07", [("xung", "贵", "日干")], "主贵人不喜，枉惹羞辱", "主贵人不喜", 50, "「冲克」 tách: 冲 (QU-04)"),
        C("DT-YG-08", [("khac", "贵", "日干")], "主贵人不喜，枉惹羞辱", "主贵人不喜", 50, "「冲克」 tách: 克 (QU-04)"),
    ), "现任之官以天盘开门落宫主之", vai_theo_viec=(("未任", "贵", "can:戊@thiên"), ("武官", "贵", "mon:杜")),
        dung_than=("贵", "日干")),

    Muc("DT-BE", "占病", 59, {"病人": "nguoi:日干", "病神": "sao:芮"}, (
        C("DT-BE-01", [("mon", "病人", "生")], "不死", "如日干落在生门者不", 59),
        C("DT-BE-02", [("mon", "病人", "死")], "难愈", "得死门者难愈", 59),
        C("DT-BE-03", [("ton_tai", "病人", [("sao_xep", "病人", "hung"), ("hung_cach", "病人")])], "必死",
          "得区星凶格者必死", 59, "ảnh 「得凶星凶格者必死」 (OCR 区); cùng một cung của 日干: sao xếp hung và cách hung; " + SD1),
        C("DT-BE-04", [("mon", "病人", "休伤杜开惊景")], "主缠绵", "余六门主缠绵", 59),
        C("DT-BE-05", [(CHT, "「废、没之日」: 没 CQ chưa có bảng; vượng suy L3 theo tháng, không theo ngày")],
          "以天芮废、没之日为愈期", "废没之日为愈期", 59, "mốc 废之日: l5_ung_ky L5-UK-08 (lập ở L5b quyển 9)"),
        C("DT-BE-06", [("boi_canh", "儿女病"), ("thoi_can_mo",)], "必死", "占儿女病时干入墓者必死", 59),
    ), "以天芮为病神", dung_than=("病人", "病神"),
        ghi_chu="khóa vai: 「以病人日干为主，以天芮为病神」; chú ③ 「八字内之日干」 → V30"),

    Muc("DT-BJ", "占病吉凶", 60, {"病神": "sao:芮", "日干": "nguoi:日干"}, (
        C("DT-BJ-01", [("mon", "病神", "生")], "生", "天芮得生门者生", 60),
        C("DT-BJ-02", [("mon", "病神", "死")], "死", "得死门得死", 60),
        C("DT-BJ-03", [("cung", "病神", {6, 7})], "为旺不能治", "为旺不能治", 60),
        C("DT-BJ-04", [("cung", "病神", {9, 5})], "其病缠绵", "落离宫中宫其病缠绵", 60),
        C("DT-BJ-05", [("cung", "病神", {3, 4})], "病神受克，主不药而愈", "病神受克主不药而愈", 60),
        C("DT-BJ-06", [("cung", "病神", {1})], "为休囚，病虽缠绵，尤可医治", "落坎宫为休囚", 60),
        C("DT-BJ-07", [("boi_canh", "新病"), ("khong", "病神")], "生", "新病落空亡者生", 60),
        C("DT-BJ-08", [("boi_canh", "久病"), ("khong", "病神")], "死", "久病落空亡者死", 60),
        C("DT-BJ-09", [(H, [("suy", "日干", ("囚",)),
                            ("chua_co_nguon", "「死」 của 「死囚之气」: CQ chưa có bảng (QU-07)"),
                            ("ton_tai", "日干", HUNG_TG("日干"))]),
                       (K, ("ton_tai", "日干", [("dac_ky", "日干"), ("cat_mon", "日干")]))], "亦死", "带死囚之气", 60,
          "「日干带死囚之气，或带凶神凶格，不得奇门」: (囚 / 死 của 日干, hoặc cung 日干 có 凶神凶格) và không cung nào của 日干 "
          "có đủ 得奇 + 吉门; 死 chưa có bảng → khi không 囚, không 凶神凶格 thì câu không xét được; " + SD1),
        C("DT-BJ-10", [(CHT, "「乘空神凶格」: chữ in không rõ nghĩa (ảnh tr.pdf 60)")], "亦死", "日干虽得旺相气", 60),
        C("DT-BJ-11", [("mo", "日干")], "入墓者亦死", "入墓者亦死", 60, "can ngoài tam kỳ: L3 chưa có bảng mộ → None"),
        C("DT-BJ-12", [("cung", "mon:死", {8})], "占病死者复生", "死门加生门占病死者复生", 60,
          "chú ① cuối tr.pdf 60 臞仙曰 (lớp chú; anh Dũng duyệt thêm 06/11/2026, L5b quyển 9): 「死门加生门」 = 死门 thiên bàn ở "
          "cung có môn gốc 生 (cung 8; L2 9 môn V4 a, như DT-SL-06)"),
    ), "以天芮之落宫为病", dung_than=("病神",), ghi_chu="tên mục theo ảnh: 占病吉凶 (OCR 占病吉)"),

    Muc("DT-KC", "占科举", 58, {"主考": "值符", "副": "tru:月", "帘官": ("天乙", "than:朱"), "朱雀": "than:朱",
                              "文章": ("mon:景", "can:丁"), "士子": "tru:日"}, (
        C("DT-KC-01", [("sinh", "主考", "士子"), ("sinh", "主考", "文章"), ("cat_cach", "士子")], "必高中",
          "再合格者必高中", 58, "「再合格」: cung 日干 có cát cách (tôi tự chọn)"),
        C("DT-KC-02", [("sinh", "副", "士子")], "亦然（必高中）", "月干来生者亦然", 58),
        C("DT-KC-03", [("sinh", "朱雀", "文章")], "主帘官力荐", "主帘官力荐", 58, "âm độn không có 朱雀 (dùng 元武)"),
        C("DT-KC-04", [(H, [("khac", "文章", "主考"), ("khac", "文章", "副")])], "文卷虽佳，主官不喜", "文卷虽佳主官不喜", 58),
        C("DT-KC-05", [("khac", "文章", "朱雀")], "不荐", "克朱雀之落宫者不荐", 58),
        C("DT-KC-06", [("hung_cach", "文章")], "文意差池", "乘凶格者文意差池", 58),
        C("DT-KC-07", [("khong", "文章")], "必犯贴出", "必犯贴出", 58),
        C("DT-KC-08", [("mo", "文章")], "必犯贴出", "必犯贴出", 58),
        C("DT-KC-09", [("than", "文章", "元")], "必讹字迹，不中", "乘元武必字迹不中", 58, "ảnh có chữ 讹, OCR rớt"),
        C("DT-KC-10", [("khong", "士子"), (H, [("sinh", "主考", "士子"), ("sinh", "副", "士子")])], "文章虽佳，榜上无名",
          "文章虽佳榜上无名", 58),
        C("DT-KC-11", [(H, [("khong", "主考"), ("khong", "士子"), ("khong", "朱雀")])], "文卷不入主考之目",
          "文卷不入主考之目", 58),
        C("DT-KC-12", [(H, [("mo", "主考"), ("mo", "士子"), ("mo", "朱雀")])], "亦不中", "入墓者亦不中", 58),
        C("DT-KC-13", [(CHT, "「场后见天驿二马及太冲星」: việc sau kỳ thi, sách không nói xét trên bàn nào")],
          "不中，更不必候榜", "场后见天", 58),
    ), "以值符为正主考", dung_than=("文章", "士子"),
        ghi_chu="占科举 không có chú về 天乙 → V29 theo tham số; chú ① 「天乙即值使也」 gắn vào 占乡会试"),

    Muc("DT-XH", "占乡会试", 59, {"士子": "tru:日", "总裁": "值符", "房师": "天乙", "文章": "can:丁"}, (
        C("DT-XH-01", [("khac", "总裁", "士子")], "座师不取", "座师不取", 59),
        C("DT-XH-02", [("khac", "房师", "士子")], "房师不荐", "房师不荐", 59),
        C("DT-XH-03", [("khac", "文章", "士子")], "主题目太难，文字失意", "俱主题目太难", 59),
        C("DT-XH-04", [("khac", "士子", "文章")], "主题目太难，文字失意", "俱主题目太难", 59),
        C("DT-XH-05", [("suy", "文章")], "主题目太难，文字失意", "俱主题目太难", 59, "「休囚废没」: 没 chưa có bảng"),
        C("DT-XH-06", [("sinh", "总裁", "士子"), ("sinh", "房师", "士子"), ("vuong", "文章")], "必中",
          "六丁宫又得旺相必中", 59),
        C("DT-XH-07", [(K, ("va", [("sinh", "总裁", "士子"), ("sinh", "房师", "士子"), ("vuong", "文章")]))], "缺一不中",
          "缺一不中", 59),
    ), "以日干为士子值符为总裁", chu_v29="a", dung_than=("文章", "士子"),
        ghi_chu="chú ① 「天乙即值使也，此指贵人向言，非值符名也」 gắn vào 「天乙为房师」"),

    Muc("DT-YS", "占孕何日生", 67, {"产室": "cung:2", "产母": "sao:芮", "小儿": "sao_tai:2", "地星": "sao_dia_tai:2"}, (
        C("DT-YS-01", [("hanh_khac", "产母", "小儿")], "主产速", "天芮克天盘之星者主产速", 67),
        C("DT-YS-02", [("hanh_sinh", "小儿", "地星"), ("hanh_sinh", "小儿", "产母")], "子恋母腹，产迟", "子恋母腹产迟", 67),
        C("DT-YS-03", [("hanh_khac", "小儿", "地星")], "主母凶", "天盘星克地盘星者主母凶", 67),
        C("DT-YS-04", [("hanh_khac", "地星", "小儿")], "主子亡", "主子亡", 67),
        C("DT-YS-05", [("vuong", "小儿"), ("ky_mon_cat_cach", "产室")], "方吉", "若得旺相气及奇门吉格者方吉", 67),
        C("DT-YS-06", [("mo", "小儿")], "子死母腹", "子死母腹", 67, "sao nhập mộ (L3-NM-03) ở cung 2"),
        C("DT-YS-07", [("hung_mon", "产室"), ("hung_cach", "产室")], "子母俱凶", "子母俱区", 67,
          "ảnh 「天地二盘乘凶门凶格，子母俱凶」 (OCR 区); 「天地二盘」 = sao thiên bàn (小儿) và sao địa bàn ở cung 坤 2, nên xét cung "
          "产室 như DT-YS-05 (tôi tự chọn); " + SD1),
    ), "以坤宫为产室天芮为产母", dung_than=("小儿",), ghi_chu="so hành sao với sao (天芮克天盘之星)",
        ket_hop=(("DT-YS-05", "DT-YS-03", "「若得旺相气及奇门吉格者，方吉」 (được vượng tướng và kỳ môn cát cách thì mới tốt) cùng lúc với 「主母凶」: có thể là câu cứu (như 占何怪 tr.pdf 67 「若不得奇门吉格而居凶格者，必致死亡」), có thể chỉ là điều kiện để trọn tốt; " + KH_HAI_PHAN),),
        cap_nguoc=(("DT-YS-05", "DT-YS-03", "ket_hop", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 方吉 / 主母凶: hai tiêu chí độc lập; không do lớp can; " + L2B + ": ket_hop (nhóm 7)"),)),

    Muc("DT-TX", "占胎息男女", 67, {"母": "sao_dia_tai:2", "胎": "sao_tai:2", "产室": "cung:2"}, (
        C("DT-TX-01", [("la", "胎", DUONG_TINH)], "男", "阳星为男胎星", 67, "阳星/阴星 theo chú ① tr.pdf 72 (tôi tự chọn)"),
        C("DT-TX-02", [("la", "胎", AM_TINH)], "女", "阴星为女胎", 67, "阳星/阴星 theo chú ① tr.pdf 72 (tôi tự chọn)"),
        C("DT-TX-03", [("la", "胎", ("sao:禽",))], "双生", "惟天禽临坤为双生", 67),
        C("DT-TX-04", [("la", "胎", ("sao:禽",)), ("thien_can", "产室", set("甲丙戊庚壬"))], "男", "阳干是男阴干是女", 67),
        C("DT-TX-05", [("la", "胎", ("sao:禽",)), ("thien_can", "产室", set("乙丁己辛癸"))], "女", "阳干是男阴干是女", 67),
    ), "其法以坤宫天芮星为母", dung_than=("胎",)),

    Muc("DT-YX", "占远信", 63, {"信": "mon:景"}, (
        C("DT-YX-01", [("ngoai", "信")], "来迟", "景门临外界来迟", 63),
        C("DT-YX-02", [("noi", "信")], "为速", "临内为速", 63),
        C("DT-YX-03", [("cat_cach", "信")], "信吉", "上带吉格信吉", 63),
        C("DT-YX-04", [("hung_cach", "信")], "信凶", "区格信凶", 63),
        C("DT-YX-05", [(H, [("buc", "信"), ("co_cach", "信", "L4-HC-04")])], "永无信", "投江永无信", 63,
          "门迫 = L3-BC-01; 投江 = 朱雀投江 L4-HC-04"),
    ), "以景门为信", dung_than=("信",),
        ket_hop=(("DT-YX-03", "DT-YX-04", KH_CAT_HUNG),),
        cap_nguoc=(("DT-YX-03", "DT-YX-04", "ket_hop", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ phương án L-2b; 吉 / 凶: một cung có cả cách cát lẫn cách hung (L-2b); " + L2B + ": 吉格 theo QU-06 mới, phần còn lại → ket_hop (nhóm 2)"),)),

    Muc("DT-XS", "占信息虚实", 63, {"景": "mon:景", "朱": "than:朱"}, (
        C("DT-XS-01", [("vuong", "景"), ("dac_ky", "景")], "为的信", "为的信", 63),
        C("DT-XS-02", [("suy", "景", ("休", "囚")), (K, ("dac_ky", "景")), ("than", "景", "朱")], "为诈信，不可听",
          "为诈信不可听", 63),
        C("DT-XS-03", [(H, [("khong", "景"), ("mo", "景")]), ("than", "景", "朱")], "乃道路之言，或狂悖架捏之词，更不可信",
          "乃道路之言", 63),
    ), "以景门朱雀为信息决之", dung_than=("景",)),

    Muc("DT-GK", "占行人归期", 54, {"行人": "nguoi:日干"}, (
        C("DT-GK-01", [("canh_cach_thanh",)], "年格年来，月格月来，日格日来，时格时来", "年格年来月格月来", 54,
          "mốc: l5_ung_ky L5-UK-01; 庚入墓 chưa có bảng → không xét"),
        C("DT-GK-02", [("canh_cach_bat",)], "不格不来", "时格时来不格不来", 54,
          "不格: 乙庚合, 庚临空; 庚加乙 vẫn ra mốc, gắn cờ (anh Dũng duyệt 05/11/2026)"),
    ), "专看庚格", dung_than=("行人",), ghi_chu="「年命日干」 sách không nói dùng thế nào trong 庚格"),

    Muc("DT-SW", "占失物", 61, {"失主": "tru:日", "失物": "tru:时"}, (
        C("DT-SW-01", [("vuong", "失物"), ("sinh", "失物", "失主")], "仍得", "仍得", 61),
        C("DT-SW-02", [("phan_ngam",)], "亦得", "返吟者亦得", 61, QU13),
        C("DT-SW-03", [("khong", "失物")], "不得", "落空亡墓绝之日不得", 61),
        C("DT-SW-04", [(CHT, "「墓绝之日」: 绝 CQ chưa có bảng; mộ của can ngoài tam kỳ chưa có bảng")], "不得",
          "落空亡墓绝之日不得", 61),
        C("DT-SW-05", [(CHT, "bảng tượng 8 cung (乾为金镯宝物…): làm ở L5b (kế hoạch mục 2f)")], "乾为金镯宝物…",
          "乾为金镯宝物", 61),
        C("DT-SW-06", [("vuong", "失物")], "便为活生之物", "看其有气便为活生之物", 61, "有气 = 旺相 (tôi tự chọn)"),
        C("DT-SW-07", [(K, ("vuong", "失物"))], "为死因废弃，或为损坏旧物", "无气为死因废弃", 61),
    ), "以日干落宫为失主时干落宫为失物", dung_than=("失物",),
        uu_tien=(("DT-SW-03", "DT-SW-01", "câu loại trừ 「落空亡、墓绝之日不得」 đứng sau 「仍得」, 「亦得」 (tr.pdf 61); " + UT_KHONG),),
        cap_nguoc=(("DT-SW-01", "DT-SW-03", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 90 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得; 时干 cả ba lớp: cung này vượng sinh, cung kia 空亡; " + L2B + ": DT-SW-03 thắng (nhóm 3)"),)),
]

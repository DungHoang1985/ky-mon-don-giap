"""Mục dụng thần CQ quyển 9 (L5b, tr.pdf 58–60): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CHT, H, HUNG_TG, K, Muc, Q9, SD1

DS = [
    # ===================== L5b quyển 9 (tr.pdf 58–60), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-TS", "占童试", 58, {"试官": "sao:辅", "文章": "can:丁", "童生": "nguoi:日干", "休": "mon:休"}, (
        C("DT-TS-01", [("ton_tai", "文章", [("cat_mon", "文章"), ("sinh", "文章", "童生")]),
                       ("ton_tai", "童生", [("cat_mon", "童生"), ("cat_cach", "童生"), ("sinh", "试官", "童生")])], "必高取",
          "而得天辅来生者必高取", 58,
          "「丁奇得门来生年命日干，合吉门吉格而得天辅来生者」 (BTDT §1020 ngắt câu): cùng một cung của 丁 có 吉门 và sinh "
          "cung 日干; cùng một cung của 日干 có 吉门, 吉格 và được 天辅 sinh (tôi tự chọn)"),
        C("DT-TS-02", [("ton_tai", "童生", [("cat_mon", "童生"), ("cat_cach", "童生")]),
                       ("ton_tai", "文章", [("cat_mon", "文章"), ("cat_cach", "文章")]),
                       (K, (H, [("sinh", "试官", "童生"), ("sinh", "试官", "文章")]))], "亦取", "不得天符来生亦取", 58,
          "ảnh in 天符 (BTDT §1020 天辅, nghĩa 天辅): không được 天辅 sinh (cả 日干 lẫn 丁)"),
        C("DT-TS-03", [(K, ("ton_tai", "文章", [("cat_mon", "文章"), ("cat_cach", "文章")])),
                       (K, ("ton_tai", "童生", [("cat_mon", "童生"), ("cat_cach", "童生")])),
                       (H, [("sinh", "试官", "童生"), ("sinh", "试官", "文章")])], "主文宗施恩，不在文章美恶，亦取",
          "主文宗施恩", 58),
        C("DT-TS-04", [(H, [("phan_ngam",), ("phuc_ngam",), ("mo", "文章"), ("mo", "童生")])], "主录旧文，不取", "旧文不取",
          58, "ảnh 「若返吟伏吟人库，生录旧文」 (in 人 nghĩa 入; 生录 theo BTDT §1020 「主录旧文」 là 主); 返吟, 伏吟 không kèm "
          "yếu tố = cả bàn (QU-13); 入库 = 丁 hoặc 日干 入墓 (tôi tự chọn)"),
        C("DT-TS-05", [(H, [("khong", "文章"), ("khong", "童生")])], "必不完卷", "落空亡者必不完卷", 58,
          "「落空亡者」: của 丁 hoặc 日干 (nối câu trên; tôi tự chọn)"),
        C("DT-TS-06", [(H, [("mon", "文章", "惊伤"), ("mon", "童生", "惊伤")])], "主文卷割扯", "主文卷割", 58,
          "「落惊、伤二门」: 丁 hoặc 日干 ở cung 惊门 / 伤门 (tôi tự chọn)"),
        C("DT-TS-07", [*HUNG_TG("休"), (H, [("xung", "休", "童生"), ("khac", "休", "童生")])], "主文章涂污，不取", "主文章涂污",
          58, "ảnh 「休门乘凶神凶格冲克年命日干」 (OCR 乘神凶格); 凶神凶格 ở cung 休门; 「冲克」 tách 冲 / 克 (QU-04); " + SD1),
    ), "以天辅星为试宫丁奇为文章", dot=Q9, dung_than=("文章", "童生"),
        ghi_chu="ảnh in 「试宫」 (BTDT §1020 「试官」; 占岁考等第 cùng trang cũng 试官); 年命日干 = nguoi:日干 (V30)"),

    Muc("DT-SK", "占岁考等第", 58, {"试官": "sao:辅", "试子": "nguoi:日干", "文章": "can:丁"}, (
        C("DT-SK-01", [("sinh", "试官", "文章"), ("ton_tai", "试子", [("sinh", "试官", "试子"), ("dac_ky", "试子"),
                                                                ("cat_cach", "试子"), ("cat_mon", "试子")])],
          "上吉，主一等", "乘三吉门者上吉主一等", 58,
          "「天辅来生丁奇，及年命日干再合奇仪吉格、乘三吉门」: 天辅 sinh 丁; cùng một cung của 日干 được 天辅 sinh, 得奇, 吉格, "
          "吉门 (「奇仪吉格」 = 得奇 và 吉格, như DT-YY-01; tôi tự chọn)"),
        C("DT-SK-02", [(H, [("mon", "文章", "景"), ("mon", "试子", "景")])], "次吉，主二等", "次吉主二等", 58,
          "「丁奇年命日干落景门」: một trong hai ở cung 景门 (tôi tự chọn)"),
        C("DT-SK-03", [(H, [("ton_tai", "试子", [("dac_ky", "试子"), (K, ("cat_mon", "试子"))]),
                            ("ton_tai", "试子", [("cat_mon", "试子"), (K, ("dac_ky", "试子"))]),
                            ("bi_hoa", "试官", "试子")])], "三等", "或与天辅比和者三等", 58,
          "「得奇不得门，或得门不得奇」: của cung 日干 (tôi tự chọn); 得门 = 吉门 (QU-06)"),
        C("DT-SK-04", [("khong", "文章"), ("ton_tai", "试子", HUNG_TG("试子"))], "四等", "再乘凶神凶格四等", 58,
          "「如丁奇落空亡之宫，年命日干再乘凶神凶格」: 丁 空亡 và cùng một cung của 日干 có 凶神凶格; " + SD1),
        C("DT-SK-05", [("khong", "文章"), ("ton_tai", "试子", [*HUNG_TG("试子"), ("khac", "试官", "试子")])], "主劣等", "主劣等",
          58, "「倘再被天辅来克」: 「再」 nối câu DT-SK-04, thêm cung 天辅 khắc cung 日干 đó; " + SD1),
    ), "以天辅星为试官日干为试子", dot=Q9, dung_than=("文章", "试子"), ghi_chu="年命日干 = nguoi:日干 (V30)"),

    Muc("DT-DS", "占殿试", 59, {"文章": ("mon:景", "can:丁"), "岁干": "tru:年"}, (
        C("DT-DS-01", [("ton_tai", "文章", [("sinh", "岁干", "文章"), ("ky_mon_cat_cach", "文章")])], "必中鼎甲", "必中鼎甲", 59,
          "「岁干所乘之宫来生景门、丁奇之落宫，再得奇门吉格」: cùng một cung (của 景门 hoặc 丁) được cung 岁干 sinh và có "
          "奇门吉格 (tôi tự chọn)"),
        C("DT-DS-02", [("sinh", "岁干", "文章"),
                       (K, ("ton_tai", "文章", [("sinh", "岁干", "文章"), ("ky_mon_cat_cach", "文章")]))], "必中二甲",
          "必中二甲", 59),
        C("DT-DS-03", [(K, ("sinh", "岁干", "文章")), ("cung_vuong", "文章")], "中三甲", "中三甲", 59,
          "「丁奇之宫自乘旺相」 = cung vượng (như DT-YY-01; tôi tự chọn)"),
        C("DT-DS-04", [(K, ("sinh", "岁干", "文章")), (H, [("phan_ngam", "文章"), ("mo", "文章")])], "不中", "入墓者不中", 59,
          "ảnh 人墓 (nghĩa 入墓, BTDT §1026 入墓); 返吟 L3 chỉ có cho sao, môn, thần → của 景门"),
        C("DT-DS-05", [("ton_tai", "文章", [("khac", "文章", "岁干"), ("than_xep", "文章", "hung")])], "不惟不中，且遭罪戾",
          "不惟不中", 59,
          "ảnh 罪戾 (OCR 罪房; BTDT §1026 罪戾); 「或克岁干之宫，又有凶神相并」: cùng một cung (của 景门 hoặc 丁) khắc cung 岁干 và có "
          "thần xếp hung (câu chỉ nói 凶神, không có 凶格; tôi tự chọn chủ ngữ là cung 文章 như DT-DS-04); " + SD1),
    ), "以景门丁奇为文章", dot=Q9, dung_than=("文章",), ghi_chu="岁干 = can năm (QU-08)"),

    Muc("DT-WK", "占武科举", 59, {"主考": "值符", "举子": "nguoi:日干", "箭": "can:庚@thiên", "红心": "can:辛@thiên",
                                "策论": "mon:景", "监试": "sao:冲", "弓": "can:己@thiên", "矢": "can:庚@thiên", "马": "mon:伤"}, (
        C("DT-WK-01", [(H, [("khac", "箭", "红心"), ("xung", "箭", "红心")])], "皆为箭中红心", "皆为箭中红心", 59,
          "ảnh 「午辛为红心」 (rớt 甲; câu sau 「克甲午辛之宫」); 甲申庚, 甲午辛 lấy thiên bàn (như 甲子戊, tôi tự chọn)"),
        C("DT-WK-02", [(H, [("khac", "箭", "红心"), ("xung", "箭", "红心")]), ("vuong", "策论"), ("tuong_sinh", "策论", "主考")],
          "主中", "相生者主中", 59, "「再看」 nối câu trên: cần cả 箭中红心 (「缺一不中」)"),
        C("DT-WK-03", [(K, ("va", [(H, [("khac", "箭", "红心"), ("xung", "箭", "红心")]), ("vuong", "策论"),
                                   ("tuong_sinh", "策论", "主考")]))], "缺一不中", "主中缺一不中", 59),
        C("DT-WK-04", [("cung_vuong", "弓"), ("cung_vuong", "矢"), ("cung_vuong", "马"), ("tuong_sinh", "弓", "举子"),
                       ("tuong_sinh", "矢", "举子"), ("tuong_sinh", "马", "举子")], "主外场合式", "主外场合式", 59,
          "又法; ảnh in 「甲戊己」 (BTDT §1028 甲戌己 = 己): 弓 = 己; 「各乘旺相之宫，与日干相生」: mỗi yếu tố ở cung vượng và "
          "tương sinh với cung 日干 (tôi tự chọn); ảnh 「甲申庚为矢」 (OCR rớt 矢)"),
        C("DT-WK-05", [(H, [("khac", x, "举子") for x in ("弓", "矢", "马")] + [("khac", "举子", x) for x in ("弓", "矢", "马")])],
          "主外场阻隔", "主外场阻隔", 59, "「克者」: một trong ba yếu tố khắc hoặc bị cung 日干 khắc (tôi tự chọn)"),
        C("DT-WK-06", [("gia", "矢", "红心")], "主矢中红心", "主矢中红心", 59, "庚加辛 = 庚 (thiên/ám) trên địa 辛 (L4-QU-01)"),
        C("DT-WK-07", [("cung", "矢", {6, 8})], "矢落四角", "矢落四角", 59, "ảnh 「庚落艮、乾，矢落四角」 (sách chỉ kê 2 cung)"),
        C("DT-WK-08", [("cung", "矢", {2, 3, 4, 7})], "矢落两旁", "震坤兑", 59, "ảnh 巽 (OCR 翼), 矢 (OCR 失)"),
        C("DT-WK-09", [("khong", "矢")], "矢不中", "矢不中", 59),
        C("DT-WK-10", [("co", "矢")], "计中几矢", "庚落戊宫", 59,
          "ảnh in 「庚落戊宫」; đọc 「庚落几宫，计中几矢」 theo BTDT §1028 (anh Dũng duyệt 06/11/2026): số cung của thiên 庚 = số "
          "mũi tên trúng (bằng chứng ghi cung)"),
        C("DT-WK-11", [("sinh", "监试", "举子"), ("dac_ky", "策论"), ("cat_cach", "策论")], "必中", "更兼景门奇仪有吉格者必中",
          59, "「景门奇仪有吉格」: cung 景门 得奇 và có 吉格 (tôi tự chọn)"),
        C("DT-WK-12", [(K, ("va", [("sinh", "监试", "举子"), ("dac_ky", "策论"), ("cat_cach", "策论")]))], "反此不中",
          "反此不中", 59),
    ), "以值符为主考日干为举子", dot=Q9, dung_than=("举子", "箭"),
        ghi_chu="hai phép: chính (DT-WK-01…03) và 又法 (DT-WK-04…12, 天冲 làm 监试官); BTDT §1028 chỉ có 又法; chú ② 「武童仿此」 "
                "(thi võ đồng sinh cũng xét như vậy, không lập câu); 年命日干 = nguoi:日干 (V30)"),

    Muc("DT-BY", "占病愈", 60, {"病症": "sao:芮"}, (
        C("DT-BY-01", [("co", "病症")], "克天芮落宫之干支者为愈期", "克天芮落宫之干支者为愈期", 60,
          "mốc: l5_ung_ky L5-UK-08 (can khắc thiên / địa can ở cung 天芮, mọi tầng; 「支」 sách không nói chi nào, chỉ lập can)"),
    ), "以天芮之落宫为病症", dot=Q9, dung_than=("病症",), ghi_chu="ví dụ của sách 「如甲乙木克戊己土之类是也」"),

    Muc("DT-QI", "占请医", 60, {"医": ("sao:心", "can:乙"), "病神": "sao:芮"}, (
        C("DT-QI-01", [("ton_tai", "医", [("ky_mon_cat_cach", "医")])], "为良医", "所落之宫乘奇门吉格为良医", 60,
          "「又以乙奇所落之宫乘奇门吉格为良医」; 「二神」 = 天心 và 乙奇 (BTDT §980 「又以天乙奇为医者，所落之宫乘奇门吉格为良医」): "
          "một cung của 天心 hoặc 乙 có 奇门吉格 (tôi tự chọn)"),
        C("DT-QI-02", [("ton_tai", "医", [("cung_vuong", "医"), (K, ("ky_mon_cat_cach", "医"))])], "为时医", "者为时医", 60),
        C("DT-QI-03", [(K, ("cung_vuong", "医")), (K, ("ton_tai", "医", [("ky_mon_cat_cach", "医")]))], "为庸医", "者为庸医",
          60, "「不得旺相气」: cung vượng như câu trên (tôi tự chọn)"),
        C("DT-QI-04", [("khac", "医", "病神")], "医必有功", "医必有功", 60),
        C("DT-QI-05", [("khong", "病神"), ("khac", "病神", "医")], "虽良医不能治也", "虽良医不能治也", 60,
          "CQ 「若病神落空，克二神落宫」; BTDT §980 「若病神落宫尅二神落宫者」 (không có 空): theo CQ"),
    ), "以天心星为医者", dot=Q9, dung_than=("医",),
        ghi_chu="tiêu đề 占请医 OCR dính vào dòng (máy đếm của kế hoạch mục 9a bỏ sót); ảnh tr.pdf 60 có tiêu đề riêng"),

    Muc("DT-HB", "占何病症", 60, {"病神": "sao:芮"}, (
        *[C(f"DT-HB-01-{p}", [("cung", "病神", {p})], loi, k, 60, gc) for p, loi, k, gc in (
            (9, "离宫为头、眼目，在内为心，在病为火", "离宫为头眼目", ""),
            (2, "落坤为腹，在内为胃，在病为蛊胀，在外为肌肤，又为右肩右耳，在病为疮", "落坤为腹", ""),
            (7, "落兑为咽喉、胸膈，为肺，在内为咳嗽噎病、喘急喑哑，在外为口齿、额角、右肋，在病为疮", "落兑为咽喉",
             "ảnh 胸膈, 噎病, 喑哑 (OCR 胸瞩, 嚏病, 暗哑亚)"),
            (6, "落乾为腿足，亦为头，在内为大肠，在病内则膀胱便闭壅结，外则眼足筋骨疼痛，又为疮", "落乾为腿足",
             "ảnh 壅结 (OCR 垂结); ảnh in 眼足 (BTDT §982 腿足)"),
            (1, "落坎在内为小肠、肾气、丹田，在病为寒疾、遗精、泄泻或淋漓、便闭，或茶酒久宿腰痛，又为阴虚疮痒病气，又为肾",
             "落坎在内为小肠", "BTDT §982 「疝气」 thay 「病气」, 「腹痛」 thay 「腰痛」: theo CQ"),
            (8, "落艮在内为脾，内病主虚胀，在外为腿足脚气，在病为麻木风湿，又为疮", "在内为脾", "ảnh 艮 (OCR 良)"),
            (3, "落震在内为肝胆，在外为左肋，内病则为血虚、为痨症吐血、瘤瘵惊悸狂言，外病则目盲耳聋、皮肤疯癫、疮痛，在股拳筋之疾",
             "落震在内为肝胆", "ảnh 瘤瘵 (OCR 癌廉; chữ in mờ)"),
            (4, "落巽在内，为胃口、膏肓，又为胆病，内则中风不语、肝肺相伤、三焦虚炎感伤、风热喘急，在外为左耳右肩左肱，又为筋，"
                "外病则手足浮热、四肢无力，为火，为疫，又为瘫痪狂悸筋虚之疾", "落巽在内",
             "ảnh 左肱, 瘫痪 (OCR 左脑, 瘫痰); ảnh in 膏盲 (nghĩa 膏肓)"))],
        C("DT-HB-02", [(CHT, "「再以天芮落宫所带之干，验其寒热虚实，详审节气时令」: sách không cho bảng can → hàn nhiệt hư thực")],
          "验其寒热虚实", "验其寒热虚实", 60),
    ), "以天芮所落之宫决之", dot=Q9, dung_than=("病神",),
        ghi_chu="bảng tượng 8 cung (kế hoạch mục 9a: bảng tra, như ba bài ca L4); 「戴九履一」 = số cung Lạc Thư; sách không nói "
                "Trung 5 → 天芮 ở cung 5 thì không câu nào áp"),
]

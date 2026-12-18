"""Mục dụng thần CQ quyển 13 (L5b, tr.pdf 71–75): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import (C, CANH_NOI, CHAU, CHT, H, K, L2B, LAP_XUAN, MON_SAO, MO_CAN, Muc, PHUONG, Q13, QU13, SO, TU_MO,
                   UT_KHONG)

DS = [
    # ===================== L5b quyển 13 (tr.pdf 71–75), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-FQ", "占何方丰歉", 71, {}, (
        *[C(f"DT-FQ-01-{p}", [LAP_XUAN, ("dac_ky", f"cung:{p}"), ("cat_mon", f"cung:{p}")], f"{CHAU[p]}：丰收", "得奇门之方丰收",
            71, "「得奇门」 = cung đó 得奇 và có 吉门 (QU-06)") for p in range(1, 10)],
        *[C(f"DT-FQ-02-{p}", [LAP_XUAN, (H, [("va", [("cat_mon", f"cung:{p}"), (K, ("dac_ky", f"cung:{p}"))]),
                                            ("va", [("dac_ky", f"cung:{p}"), (K, ("cat_mon", f"cung:{p}"))])])],
            f"{CHAU[p]}：平收", "得门不得奇得奇不得门平收", 71) for p in range(1, 10)],
        *[C(f"DT-FQ-03-{p}", [LAP_XUAN, (K, ("dac_ky", f"cung:{p}")), (K, ("cat_mon", f"cung:{p}")), ("khong", f"cung:{p}")],
            f"{CHAU[p]}：主歉", "门奇俱不得而落于空亡者主歉", 71) for p in range(1, 10)],
        C("DT-FQ-04", [(CHT, "「见水 / 火 / 木 / 金」: sách không nói hành của gì (sao? môn? can? thần?) ở cung đó")],
          "见水则淹没，见火则亢旱，见木暴风折耗，见金冰雹兵戈之凶", "见水则淹没", 71, "ảnh 亢旱 (OCR 亢早), 冰雹 (OCR 冰)"),
    ), "以立春时刻建起天地二盘以九宫配九州", dot=Q13,
        ghi_chu="「以立春时刻建起天地二盘」: bàn phải lập ở thời khắc 立春 — máy không tự kiểm, người dùng cho biết (việc 「立春时刻」, "
                "boi_canh; tôi tự chọn); 九州 theo ảnh: 坎齐、艮燕、震未、巽吴、离楚、坤秦、兑赵、乾鲁卫、中宫周郑 (ảnh in 「震未」, có lẽ sai "
                "cho 宋; chỉ là tên vùng, không vào điều kiện; ảnh 艮, 巽: OCR 良, 翼); mỗi cung 3 câu (丰收 / 平收 / 歉)"),

    Muc("DT-YW", "占雨有无", 71, {"壬": "can:壬@thiên", "蓬": "sao:蓬", "蛇地": "than_dia:蛇", "朱地": "than_dia:朱",
                               "虎狂": "cach:L4-HC-02", "龙逃": "cach:L4-HC-01", "白入荧": "cach:L4-HC-05", "蛇矫": "cach:L4-HC-03"}, (
        *[C(f"DT-YW-01-{s}", [("cung", "壬", {9}), ("sao_o", "壬", {s})], loi, k, 71,
            "「甲辰壬临离宫，看何星乘之」: thiên 壬 ở cung 9 và sao thiên bàn cùng cung" + gc)
          for s, loi, k, gc in (("禽", "细雨遍桑田", "天禽乘细雨遍桑", ""), ("冲", "雨中有雷", "天冲乘雨中有雷", ""),
                                ("辅", "雨中有风", "天辅乘雨中有风", ""), ("芮", "主暴雨", "天芮乘主暴雨", ""),
                                ("柱", "主七日细雨", "天柱乘主七日细雨", ""), ("任", "雨在山", "任乘雨在山", ""),
                                ("蓬", "为水运于上、火运于下", "为水运于上火运于下", "; 天英, 天心 sách không nói"))],
        C("DT-YW-02", [("cung", "壬", {9}), ("dia_can", "壬", {"癸"})], "主霖淫，久雨不止", "主霖淫久雨不", 71,
          "「再临地盘甲寅癸」: chủ ngữ 甲辰壬 ở cung 离 (câu trước), dưới là địa 癸 (tôi tự chọn)"),
        C("DT-YW-03", [("cung", "壬", {5})], "亦有雨", "复看九星乘甲辰王于中宫亦有雨", 71, "ảnh 壬 (OCR 王)"),
        C("DT-YW-04", [("dia_can", "壬", {"癸"})], "大雨", "总以地盘相乘甲寅癸者大雨", 71,
          "「总以地盘相乘甲寅癸者」: thiên 壬 trên địa 癸, bất kể cung (tôi tự chọn)"),
        C("DT-YW-05", [(K, ("dia_can", "壬", {"癸"}))], "雨即止", "不乘甲寅癸者雨即止", 71),
        C("DT-YW-06", [("cung", "壬", {3}), ("dong_cung", "壬", "蛇地")], "主龙雷伐妖，震怪", "主龙雷伐妖震怪", 71,
          "「加震宫下临地盘螣蛇」: ảnh 螣 (OCR 腾)"),
        C("DT-YW-07", [("chua_co_nguon", "「再看地盘庚干，复以月将加正时，见白虎、劫煞者」: phép 月将加时 (12 tướng kiểu Lục Nhâm) và "
                                         "bảng 劫煞 dự án chưa có (CQ tr.pdf 233 chỉ có bảng 天月将)")],
          "主雨中有冰雹，伤禾稼", "主雨中有冰苞伤禾稼", 71, "ảnh 冰雹 (OCR 冰苞)"),
        C("DT-YW-08", [("cung", "壬", {2, 4, 6, 8})], "主密云不雨", "主密云不雨", 71, "ảnh 艮, 巽 (OCR 良, 翼)"),
        C("DT-YW-09", [("khong", "壬")], "主暴雨不雨", "若落空亡宫主暴雨不雨", 71),
        C("DT-YW-10", [("dia_can", "壬", {"戊", "己"})], "主微雨", "或为地盘所在之干克制者主微雨", 71,
          "「为地盘所在之干克制」: địa can ở cung thiên 壬 khắc 壬 (水) = can Thổ 戊 / 己 (tôi tự chọn)"),
        C("DT-YW-11", [("co", "白入荧")], "主冰雹", "白人荧主冰苞", 71, "ảnh 太白入荧，主冰雹 (OCR 人, 苞) = L4-HC-05"),
        C("DT-YW-12", [("co", "虎狂")], "主暴风无雨", "主暴风无雨", 71, "ảnh 白虎猖狂 (OCR 猬) = L4-HC-02"),
        C("DT-YW-13", [("co", "龙逃")], "主无雨", "龙逃走主无雨", 71, "青龙逃走 = L4-HC-01"),
        C("DT-YW-14", [("co", "蛇矫")], "虹霓见", "蛇天矫虹霓见", 71, "ảnh 蛇夭矫 (OCR 天矫) = L4-HC-03"),
        C("DT-YW-15", [(H, [("dia_can", "蓬", {"丙"}), ("dong_cung", "蓬", "朱地")])], "久旱不雨，不可祈祷。强祈祷，必有灾殃",
          "久旱不雨不可祈祷", 71,
          "「水神落宫，而值地盘荧惑、朱雀」: cung 天蓬 có địa 丙 (荧惑 = 丙, như L4-HC-05) hoặc 朱雀 địa bàn (chỉ dương độn); chủ ngữ "
          "kép = một trong hai; ảnh 旱 (OCR 早), 「强祈祷，必有灾殃」 (OCR 「强祈，必有灾」)"),
    ), "以天禽为主宰之神天柱为雨师", dot=Q13, dung_than=("壬",),
        ghi_chu="甲辰壬 thiên bàn (QU-11); 天禽, 天柱, 天辅, 天冲, 天英 trong câu gán vai không vào câu riêng (chỉ qua 「看何星乘之」); "
                "「以离为天」; khác mục 占雨 (DT-YU, quyển 12)"),

    Muc("DT-JQ", "占久雨不晴", 71, {"景": "mon:景", "朱": "than:朱", "英": "sao:英"}, (
        C("DT-JQ-01", [("vuong", "景"), (H, [("dia_can", "景", {"丙"}), ("dong_cung", "景", "朱")])], "为晴期",
          "或乘朱雀之宫者为晴期", 71, "「再得地盘丙奇，或乘朱雀之宫」: một trong hai; 朱雀 thiên bàn (QU-02), chỉ dương độn"),
        C("DT-JQ-02", [("dong_cung", "景", "英"), ("vuong", "英")], "晴速", "若乘天英旺相之宫晴速", 71,
          "chủ ngữ 景门; 「天英旺相」 = vượng suy của sao 天英 (V27; tôi tự chọn)"),
        C("DT-JQ-03", [(H, [("dong_cung", "景", "sao:冲"), ("dong_cung", "景", "sao:辅")])], "主风晴", "冲辅二星主风晴", 71,
          "chủ ngữ 景门 (tôi tự chọn); một trong hai sao"),
        C("DT-JQ-04", [(K, ("va", [("vuong", "景"), (H, [("dia_can", "景", {"丙"}), ("dong_cung", "景", "朱")])])),
                       (K, ("va", [("dong_cung", "景", "英"), ("vuong", "英")])),
                       (K, (H, [("dong_cung", "景", "sao:冲"), ("dong_cung", "景", "sao:辅")]))], "不晴", "反此不晴", 71,
          "「反此」 = không đủ ba câu 晴 trước (tôi tự chọn)"),
        C("DT-JQ-05", [("khong", "景")], "亦晴", "若落空亡者亦晴", 71, "chủ ngữ 景门 (tôi tự chọn)"),
    ), "以景门朱雀之宫决之", dot=Q13, dung_than=("景",)),

    Muc("DT-GQ", "又甘氏占晴雨", 71, {"景": "mon:景"}, (
        C("DT-GQ-01", [(CHT, "「阳宫」: CQ không định nghĩa (chú ① chỉ định nghĩa 阳星, 阳门)")], "必定久晴", "必定久晴", 71),
        C("DT-GQ-02", [(CHT, "「阴宫」, 「三局并合」, 「沐浴」: CQ không định nghĩa")], "主大雨如注", "主大雨如注", 72,
          "ảnh 壬、癸 (OCR 王、突); ảnh 「二局」 hay 「三局」 không rõ"),
        C("DT-GQ-03", [(H, [("dong_cung", "景", f"sao:{s}") for s in "芮禽任"])], "主雨时有时无，或日中下雨",
          "主雨时有时无或日中下雨", 72,
          "「若遇景门土宿飞临者」: 景门 cùng cung một sao hành Thổ (天芮, 天禽, 天任; CQ tr.pdf 19); sách không nói 「飞临」 đến đâu "
          "(tôi tự chọn)"),
        C("DT-GQ-04", [(CHT, "「阴宫」 / 「阳宫」: CQ không định nghĩa")], "主半阴半晴", "主半阴半晴", 72),
        C("DT-GQ-05", [(CHT, "「天蓬、休门」: sách không nói hai yếu tố này ở đâu / thế nào (同宫? 飞临阴宫?)")], "亦主有雨",
          "天蓬休门亦主有雨", 72, "ảnh 壬癸 (OCR 王癸)"),
        C("DT-GQ-06", [(CHT, "「沐浴」: CQ không định nghĩa; 「火、土星不遇水日时」 không nói sao ở đâu")], "无雨",
          "日时并沐浴者无雨", 72),
        C("DT-GQ-07", [(CHT, "「水星冲合」: sách không nói xung / hợp với gì")], "当有大雨", "若遇水星冲合当有大雨", 72),
    ), "此时遇阳星阳门飞临阳宫", dot=Q13, dung_than=("景",),
        ghi_chu="tiêu đề riêng trên ảnh tr.pdf 71 (cùng cỡ chữ các tiêu đề khác) → mục riêng, không gộp vào 占雨有无; chú ① tr.pdf 72 "
                "「蓬任冲辅为阳星，休生伤杜为阳门，英芮柱心为阴星，景死惊开为阴门」 (không xếp 天禽; bài ca tr.pdf 23 xếp 禽 vào 阳星)"),

    Muc("DT-BT", "占捕逃", 72, {"癸": "can:癸@thiên", "时地": "tru:时@địa", "时": "tru:时@thiên", "门": "mon_tai:can:癸@thiên"}, (
        C("DT-BT-01", [("cung", "癸", {1, 2, 3, 4, 5})], "急赶必见", "此时六奖加于一二三四五宫急赶必见", 72, "ảnh 六癸 (OCR 六奖)"),
        C("DT-BT-02", [(H, [("cung", "癸", {6, 7, 8, 9}), ("dia_can", "癸", {"丙", "丁"}), ("khac_cung", "门")])], "逃则无追",
          "逃则无追", 72,
          "「或上干克下干或门克宫」: ở cung thiên 癸, thiên can (癸 水) khắc địa can = địa 丙 / 丁; môn ở cung đó khắc cung; ảnh 下干 "
          "(OCR 下千)"),
        *[C(f"DT-BT-03-{p}", [("cung", "癸", {p})], f"往{PHUONG[p]}方{SO[p]}里{SO[p]}十里或{SO[p]}百里".replace("一十", "十")
            .replace("一百", "百"), k, 72, "UK-09 đoán số (số cung → 1 / 10 / 100); " + gc)
          for p, k, gc in ((1, "往正北方一里十里", "ảnh 「如临一宫，往正北方一里十里或百里」"),
                           (2, "往西南方二里二十里或二百里", ""), *((p, "余仿此", "「余仿此」: hướng, số suy theo cung (tôi tự chọn)")
                                                            for p in (3, 4, 6, 7, 8, 9)))],
        C("DT-BT-04", [("cung_vuong", "癸")], "为百里", "加于旺方为百里", 72, "「加于旺方」: cung thiên 癸 旺相 (tôi tự chọn)"),
        C("DT-BT-05", [(H, [("cung_suy", "癸"), MO_CAN("癸")]), (K, ("cung_khac", "癸"))], "为十里", "逢衰墓为十里", 72,
          "「衰」 = cung 休囚; 「墓」 của 癸 chưa có bảng"),
        C("DT-BT-06", [(H, [("cung_suy", "癸"), MO_CAN("癸")]), ("cung_khac", "癸")], "为一里", "逢衰墓而受克者为一里", 72,
          "「受克」 = cung khắc 癸 (cung Thổ)"),
        C("DT-BT-07", [("cung_vuong", "癸"), ("cung", "癸", {6, 7})], "必难追", "若逢旺气逢生逃必难追", 72,
          "「逢生」 = cung sinh 癸 (水) = cung Kim 6, 7 (tôi tự chọn)"),
        C("DT-BT-08", [(H, [("khac", "时地", "癸"), ("sinh", "癸", "时地")])], "易见", "或六癸宫生此时宫易见", 72,
          "「此时宫地盘」 = cung địa can giờ (= cung Trực Phù thiên bàn); phân biệt với 「时宫」 câu sau, nếu không hai câu ngược nhau "
          "(anh Dũng duyệt 08/11/2026)"),
        C("DT-BT-09", [("bi_hoa", "癸", "时")], "必易见", "与时宫比和必易见", 72, "「时宫」 = cung thiên can giờ (anh Dũng duyệt 08/11/2026); ảnh 六癸 (OCR 六笑)"),
        C("DT-BT-10", [(H, [("khac", "癸", "时"), ("khac", "时", "癸")])], "一定难寻", "一定难寻", 72),
    ), "天上六癸为贼为逃人", dot=Q13, dung_than=("癸",),
        ghi_chu="「天上六癸为贼为逃人」: 癸 thiên bàn; ảnh 癸 (OCR 突, 奖, 笑); 「此时」 = giờ lập bàn"),

    Muc("DT-ZB", "占走失人不知何方", 72, {"人": "than_don:合", "勾": "than:勾", "勾地": "than_dia:勾", "日干": "nguoi:日干"}, (
        C("DT-ZB-01", [("noi", "人")], "近", "若六合在内四宫者近", 72),
        C("DT-ZB-02", [("ngoai", "人")], "远", "在外四宫者远", 72),
        C("DT-ZB-03", [(K, ("dong_cung", "人", "勾")), (K, ("dong_cung", "人", "勾地"))], "为自己迷失或逃走",
          "天地二盘不见勾陈", 72, "「天地二盘不见勾陈」: cung 六合 không có 勾陈 thiên và địa bàn (勾陈 chỉ có ở dương độn)"),
        C("DT-ZB-04", [(H, [("dong_cung", "人", "勾"), ("dong_cung", "人", "勾地")])], "有人勾引而去", "有人勾引而去", 72),
        C("DT-ZB-05", [(CHT, "「干神合」: sách không nói can nào hợp với thần nào")], "有人勾引而去（干神合）", "若见勾陈或干神合者",
          72),
        C("DT-ZB-06", [("cung", "人", TU_MO)], "有人藏匿难寻", "六合所带之干人四墓者", 72,
          "「入四墓」 = ở cung 四墓 (辰戌丑未 = 巽4, 坤2, 乾6, 艮8; anh Dũng duyệt 08/11/2026); can 六合 mang ở cùng cung 六合; ảnh "
          "入 (OCR 人), 匿 (OCR 暨)"),
        C("DT-ZB-07", [("ton_tai", "日干", [(K, ("khong", "日干")), (K, ("cung", "日干", TU_MO)), ("dac_ky", "日干"),
                                           ("cat_mon", "日干")])], "易寻", "四墓而得三奇吉门者易寻", 72, "cùng một cung của 日干 (V30)"),
        C("DT-ZB-08", [(K, ("ton_tai", "日干", [(K, ("khong", "日干")), (K, ("cung", "日干", TU_MO)), ("dac_ky", "日干"),
                                               ("cat_mon", "日干")]))], "难寻", "否则难寻", 72),
        C("DT-ZB-09", [("canh_cach_thanh",)], "以年月日时四格为寻见之期", "以年月日时四格为寻见之期", 72, "mốc: l5_ung_ky L5-UK-01"),
    ), "若走失子侄小儿看六合", dot=Q13, dung_than=("人",), vai_theo_viec=(("幼女", "人", "sao:柱"),),
        ghi_chu="「阳遁看天盘六合落宫，阴遁看地盘六合所在之宫」 (than_don, QU-02); mặc định 子侄、小儿 (六合); việc 幼女 → 「失幼女寻天柱」; "
                "「四墓」 CQ không định nghĩa: đọc là 4 cung chứa 辰戌丑未 (2, 4, 6, 8), không đọc là nhập mộ (L3-NM chỉ có bảng cho tam kỳ, "
                "sao, môn) — anh Dũng duyệt 08/11/2026"),

    Muc("DT-ZN", "占走失奴", 72, {"奴": "sao:蓬", "勾": "than:勾"}, (
        C("DT-ZN-01", [("vuong", "奴"), ("dac_ky", "奴"), ("cat_mon", "奴")], "难寻", "若天蓬自乘旺相气而带三奇吉门者", 72),
        C("DT-ZN-02", [("cung", "奴", {2})], "归于父母之家，易寻", "若落坤宫归于父母之家", 72),
        C("DT-ZN-03", [("mon", "奴", {"杜"}), ("dac_ky", "奴")], "难寻", "若乘杜门有三奇者难寻", 72),
        C("DT-ZN-04", [(K, ("dong_cung", "奴", "勾"))], "自己逃走", "若不与勾陈并自己逃走", 72,
          "「并」 = cùng cung (như DT-NB-04); 勾陈 thiên bàn, chỉ dương độn"),
        C("DT-ZN-05", [("dong_cung", "奴", "勾")], "有人拐去", "与勾陈并有人拐去", 72),
        C("DT-ZN-06", [("noi", "奴")], "近", "在内四宫者近", 72),
        C("DT-ZN-07", [("ngoai", "奴")], "远处潜藏", "在外四宫者远处潜藏", 72),
        C("DT-ZN-08", [("co", "奴")], "落于何宫则何方寻之", "落于何宫则何方寻之", 72),
        C("DT-ZN-09", [(H, [("khong", "奴"), ("cung", "奴", TU_MO)])], "难寻", "落空四墓难寻", 72, "「四墓」 như DT-ZB-06"),
    ), "以天蓬推之", dot=Q13, dung_than=("奴",), ghi_chu="天蓬 thiên bàn (QU-02); khác mục 占走失奴婢 (DT-NB, quyển 10)"),

    Muc("DT-ZQ", "占走失婢妾", 72, {"人": "than:阴", "勾": "than:勾", "元": "than:元", "勾地": "than_dia:勾",
                                 "元地": "than_dia:元"}, (
        C("DT-ZQ-01", [("noi", "人")], "近", "内四宫近", 72),
        C("DT-ZQ-02", [("ngoai", "人")], "远", "外四宫远", 72),
        C("DT-ZQ-03", [(K, ("dong_cung", "人", t)) for t in ("勾", "元", "勾地", "元地")], "以自逃走",
          "合天地二盘不见勾陈", 72, "cung của người không có 勾陈, 元武 ở cả thiên và địa bàn"),
        C("DT-ZQ-04", [(H, [("dong_cung", "人", t) for t in ("勾", "元", "勾地", "元地")])], "有人拐去", "元武相并有人拐去", 72,
          "「相并」 = cùng cung; một trong các thần"),
        *[C(f"DT-ZQ-05-{''.join(map(str, sorted(ps)))}", [("cung", "人", ps)], loi, k, tr, gc) for ps, loi, k, tr, gc in (
            ({1}, "水畔庙中寻之", "水畔庙中寻之", 72, ""), ({8}, "东北山边或高处寻之", "东北山边或高处寻之", 73, "ảnh 艮 (OCR 良)"),
            ({3, 4}, "花树林中寻之", "花树林中寻之", 73, "ảnh 巽 (OCR 翼)"), ({9}, "高阜窑治处寻之", "高阜窑治处寻之", 73,
                                                                         "ảnh in 窑治 (mục 占走失牛羊 in 窑冶)"),
            ({2}, "古墓坟中或老阴人家寻之", "古墓坟中或老阴人家寻之", 73, ""), ({7}, "市井闹市演戏处寻之", "市井闹市演戏处寻之", 73, ""),
            ({6}, "官贵家寻之", "官贵家寻之", 73, ""), ({5}, "左右邻家寻之", "左右邻家寻之", 73, ""))],
        C("DT-ZQ-06", [(H, [("khong", "人"), ("cung", "人", TU_MO)])], "难寻", "落空亡四墓之宫难寻", 73, "「四墓」 như DT-ZB-06"),
        C("DT-ZQ-07", [("canh_cach_thanh",)], "易寻", "逢格易寻", 73, "「逢格」 = 庚格 (UK-01, như DT-NB-02)"),
    ), "失妾看太阴落宫失婢看天芮落宫", dot=Q13, dung_than=("人",), vai_theo_viec=(("失婢", "人", "sao:芮"),),
        ghi_chu="tiêu đề ảnh 占走失婢妾 (OCR 嫂妾); mặc định 失妾 (太阴 thiên bàn, QU-02); việc 失婢 → 天芮 thiên bàn; bảng nơi tìm theo 8 "
                "cung + Trung 5 (bảng tượng của quyển)"),

    Muc("DT-ZM", "占走失骡马驴疋车船", 73, {"畜": "sao:冲", "船": "mon:伤", "景": "mon:景"}, (
        C("DT-ZM-01", [("vuong", "畜"), ("dac_ky", "畜")], "其去必速，寻难", "若天冲乘旺相气得三奇者其去必速", 73),
        C("DT-ZM-02", [("cung", "畜", {6, 7})], "木被金克，不能远行，寻易", "木被金克不能远行", 73),
        C("DT-ZM-03", [("cung", "畜", {2})], "被人窝藏，难寻", "落坤宫被人窝藏", 73),
        C("DT-ZM-04", [("cung", "畜", {1})], "为水止，主阻滞，易寻", "坎宫为水止主阻滞", 73),
        C("DT-ZM-05", [("cung_suy", "畜")], "易寻", "若天冲乘休囚之宫易寻", 73, "「乘休囚之宫」 = cung 休囚 (như DT-MH-02)"),
        C("DT-ZM-06", [("khong", "畜")], "不必寻", "空亡之宫不必寻", 73),
        C("DT-ZM-07", [("cung", "船", {1}), ("dac_ky", "船"), ("vuong", "船")], "难寻", "而乘奇门旺相气者难寻", 73,
          "「为船被水浮，而乘奇门旺相气」: 伤门 không phải 吉门, cung 伤门 luôn có môn 伤 → 「奇门」 chỉ còn 得奇 (như DT-FM-04; tôi tự "
          "chọn); 旺相 của 伤门"),
        C("DT-ZM-08", [("cung", "船", {2, 8, 5})], "土旺水枯，船不能行，易寻", "土旺水枯船不能行", 73, "ảnh 艮 (OCR 良)"),
        C("DT-ZM-09", [("co", "景")], "景门所乘之干为得信之日；落于何宫，即往何方寻之", "为得信之日", 73,
          "mốc: l5_ung_ky L5-UK-08 (thiên can ở cung 景门, tầng ngày); 「落于何宫」 = cung 景门 (tôi tự chọn); ảnh 干 (OCR 千)"),
    ), "以天冲星为骤马驴车伤门为船", dot=Q13, dung_than=("畜", "船"),
        ghi_chu="tiêu đề ảnh 占走失骡马驴疋车船 (OCR 骤马驴足; mục lục tr.pdf 10 in 疋); BTDT §1010 「驴、骡、车、船以伤门、天冲主之」"),

    Muc("DT-NY", "占走失牛羊", 73, {"死": "mon:死", "朱": "than:朱", "元地": "than_dia:元"}, (
        *[C(f"DT-NY-01-{''.join(map(str, sorted(ps)))}", [("cung", "死", ps)], loi, k, 73, gc) for ps, loi, k, gc in (
            ({9}, "往高阜窑冶处寻", "往高阜窑冶处寻", ""), ({7}, "往有口舌处或宰杀处寻", "往有口舌处或宰杀处寻", ""),
            ({6}, "往有高楼处寻", "往有高楼处寻", ""), ({3, 4}, "往茂草、园圃处寻", "往茂草园处寻", "ảnh 巽, 园圃 (OCR 翼, rớt 圃)"))],
        C("DT-NY-02", [("mo", "死")], "被人收留", "入墓被人收留", 73, "死门 nhập mộ (L3-NM-03)"),
        C("DT-NY-03", [("co", "朱")], "朱雀所带之干是何干，即何日有信", "即何日有信", 73,
          "mốc: l5_ung_ky L5-UK-08 (thiên can ở cung 朱雀, tầng ngày); 朱雀 thiên bàn chỉ có ở dương độn"),
        C("DT-NY-04", [("dong_cung", "死", "元地")], "被人盗去", "若下临元武被人盗去", 73, "「下临元武」 = 元武 địa bàn (chỉ âm độn)"),
        C("DT-NY-05", [("khong", "死")], "不能寻", "落空亡宫不能寻", 73),
    ), "皆以死门象之", dot=Q13, dung_than=("死",),
        ghi_chu="「以坤宫天芮星主之…皆以死门象之。看死门临何宫，即往何方寻」: xét theo 死门; bảng nơi tìm 4 câu (离, 兑, 乾, 震巽; sách "
                "không nói cung khác); 「又失牛顺风寻，失马逆风寻」 là lời dặn, không có điều kiện trên bàn → không lập câu"),

    Muc("DT-SF", "占失物得否", 73, {"主": "tru:日", "物": "tru:时"}, (
        C("DT-SF-01", [("vuong", "物"), ("ton_tai", "物", [("cat_mon", "物"), ("dac_ky", "物"), ("sinh", "物", "主")])], "必得",
          "若时干乘旺相气得吉门奇仪而生日干", 73,
          "「旺相」 của can giờ; 「得吉门奇仪而生日干落宫」: cùng một cung của 时干 có 吉门, 得奇 và sinh cung 日干 (「奇仪」 = 三奇; tôi "
          "tự chọn)"),
        C("DT-SF-02", [("phan_ngam",)], "失而复得", "返吟者失而复得", 73, QU13),
        C("DT-SF-03", [("sinh", "mon:开", "主")], "必从官得", "若开门来生日干落宫必从官得", 73),
        C("DT-SF-04", [("khong", "物")], "不得", "落空亡者不得", 73,
          "chủ ngữ 「落空亡者」 = 时干 (vật mất, theo câu gán vai 「时干落宫为所失之物」; tôi tự chọn: câu ngay trước nói 开门 và "
          "日干, sách không lặp chủ ngữ)"),
    ), "以日干落宫为失主时干落宫为所失之物", dot=Q13, dung_than=("物",),
        ghi_chu="日干 theo V30 (như DT-SW); 时干 thiên bàn (QU-01, sửa L-2 08/11/2026); khác mục 占失物 (DT-SW, L5a)",
        uu_tien=tuple(("DT-SF-04", a, "câu loại trừ đứng cuối mục 「落空亡者，不得」 (tr.pdf 73); " + UT_KHONG) for a in ("DT-SF-01", "DT-SF-03")),
        cap_nguoc=(("DT-SF-01", "DT-SF-04", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 25 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得; 时干 cả ba lớp: cung này vượng sinh, cung kia 空亡; " + L2B + ": DT-SF-04 thắng (nhóm 3)"), ("DT-SF-03", "DT-SF-04", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 137 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得; 日干, 时干 nhiều cung + hai tiêu chí độc lập (开门 sinh, 空亡); " + L2B + ": DT-SF-04 thắng (nhóm 3)"),)),

    Muc("DT-HW", "占何人为盗", 73, {"盗": "than:元"}, (
        *[C(f"DT-HW-01-{p}", [("cung", "盗", {p})], loi, k, 73, gc) for p, loi, k, gc in (
            (6, "白衣老人盗去", "白衣老人盗去", ""), (1, "蓬头皂衣小子盗去", "蓬头皂衣小子盗去", ""),
            (8, "赤足白衣小儿盗去", "赤足白衣小儿盗去", "ảnh in 良 (nghĩa 艮)"), (3, "青衣身瘦之人或把门人盗去", "青衣身瘦之人或把门人盗去", ""),
            (4, "花衣身长人盗去", "花衣身长人盗去", "ảnh 巽 (OCR 翼)"), (9, "肥胖高大人盗去", "肥胖高大人盗去", ""),
            (2, "黑衣孤独粗短黑色人盗去", "黑衣孤独粗短黑色人盗去", ""), (7, "小巧好歌唱人盗去", "小巧好歌唱人盗去", ""),
            (5, "本家人盗去，仍在家中寻", "本家人盗去仍在家中寻", ""))],
        C("DT-HW-02", [("khong", "盗")], "不必寻", "落空亡不必寻", 73),
    ), "以元武落宫推之", dot=Q13, dung_than=("盗",),
        ghi_chu="元武 thiên bàn (QU-02), chỉ có ở âm độn: dương độn mọi câu thiếu; bảng tượng người trộm theo 8 cung + Trung 5"),

    Muc("DT-CF", "占物盗去藏于何方", 74, {"盗": "than:元"}, (
        C("DT-CF-01", [("sao_o", "盗", {"蓬"})], "藏于西南老妇人家", "若元武乘天蓬者", 74, "chú ① 「水长生坤申」 (QU-14)"),
        C("DT-CF-02", [("sao_o", "盗", set("芮禽任"))], "藏西南亲族之家，或时常有鼓声之人", "藏西南亲族之家", 74,
          "chú ② 「土亦长生坤申」 (ảnh có chú ② sau 「任星者」, OCR rớt)"),
        C("DT-CF-03", [("sao_o", "盗", set("冲辅"))], "藏西北楼阁之处，或近水阴厕之处", "藏西北楼阁之处", 74),
        C("DT-CF-04", [("sao_o", "盗", {"英"})], "藏东北炉冶之处，或高堆石砂之处，或灰烬石压土埋之处", "藏东北炉冶之处", 74,
          "ảnh 灰烬 (OCR 灰爆)"),
        C("DT-CF-05", [("sao_o", "盗", set("柱心"))], "藏于花园囿圃之处，或东南窑灶之处", "或东南窑灶之处", 74, "ảnh 囿圃 (OCR 面圃)"),
    ), "以盗长生之处便为藏物之所", dot=Q13,
        ghi_chu="「以盗长生之处」: hướng = cung tứ duy trường sinh của hành sao cùng cung 元武 (QU-14 四维长生); 元武 thiên bàn, chỉ âm "
                "độn; 「乘」 = sao thiên bàn cùng cung"),

    Muc("DT-BH", "占补盗获否", 74, {"贼": ("sao:蓬", "than:元"), "贼二": ("sao:蓬", "sao_dia:蓬", "than:元", "than_dia:元"),
                                 "捕": "than:勾", "捕二": ("than:勾", "than_dia:勾"), "方": "mon:杜"}, (
        C("DT-BH-01", [("co", "方")], "杜门为捕盗之方", "杜门为捕盗之方", 74),
        C("DT-BH-02", [("khac", "捕", "贼")], "捕之必获", "捕之必获", 74),
        C("DT-BH-03", [("khac", "贼二", "捕")], "捕人不敢捕", "元之宫克勾陈所在之宫捕人不敢捕", 74,
          "「天地二盘蓬、元之宫」: 天蓬, 元武 ở cả thiên và địa bàn"),
        C("DT-BH-04", [("bi_hoa", "贼二", "捕"), (K, ("dong_cung", "捕", "贼二"))], "主捕人与贼通同，不捕", "主捕人与贼通同不捕", 74,
          "比和 ở hai cung khác nhau; cùng cung là câu DT-BH-07 (như DT-BD-04)"),
        C("DT-BH-05", [("sinh", "贼", "捕")], "捕人受贿，不敢捕", "受贿不敢捕", 74, "ảnh in 「生勾陈，宫捕人受贿」 (dấu phẩy đặt sai)"),
        C("DT-BH-06", [("sinh", "捕", "贼")], "捕人架之为盗，不捕", "捕人架之为盗不捕", 74),
        C("DT-BH-07", [("dong_cung", "捕二", "贼二")], "即捕人为盗，不捕", "即捕人为盗不捕", 74, "ảnh 「若二盘勾陈」 (OCR 一盘)"),
        C("DT-BH-08", [("ton_tai", "贼", [("ky_mon_cat_cach", "贼")])], "必是飞盗，难捕", "必是飞盗难捕", 74,
          "「乘三奇格吉门」 = 奇门吉格 ở cung 天蓬 hoặc 元武 (QU-06)"),
        C("DT-BH-09", [("noi", "贼")], "为近处人为盗", "为近处人为盗", 74),
        C("DT-BH-10", [("ngoai", "贼")], "为远处人为盗", "为远处人为盗", 74),
        C("DT-BH-11", [("canh_cach_thanh",)], "年格年获，月格月获，日格日获，时格时获", "年格年获", 74, "mốc: l5_ung_ky L5-UK-01"),
        C("DT-BH-12", [("canh_cach_thanh",), CANH_NOI("noi")], "庚格在内获速", "庚格在内获速", 74,
          "cung 庚 dùng ở UK-01: ngày dương thiên 庚, ngày âm địa 庚 (QU-05 nội / ngoại theo độn)"),
        C("DT-BH-13", [("canh_cach_thanh",), CANH_NOI("ngoai")], "在外获迟", "在外获迟", 74),
        C("DT-BH-14", [("canh_cach_bat",)], "不格不获", "不格不获", 74),
    ), "以天蓬为大盗元武为小盗", dot=Q13, dung_than=("贼", "捕"),
        ghi_chu="tiêu đề ảnh in 占补盗获否 (có lẽ in sai cho 捕); 天蓬, 元武, 勾陈 thiên bàn khi sách không nói 「天地二盘」; 勾陈 chỉ ở "
                "dương độn, 元武 chỉ ở âm độn (như DT-BD)",
        uu_tien=(("DT-BH-14", "DT-BH-02", "庚格 làm chủ: 「再以庚格为获盗之期…不格不获」 (lại lấy 庚格 làm kỳ bắt trộm… không thành cách thì không bắt được, tr.pdf 74), như 「总以庚格主之」 (tr.pdf 62)"),),
        cap_nguoc=(("DT-BH-02", "DT-BH-14", "uu_tien", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 获 / 不获: hai tiêu chí độc lập (勾陈 khắc 贼, 庚格); không do lớp can; " + L2B + ": DT-BH-14 thắng (nhóm 4)"),)),

    Muc("DT-YB", "占应兵可应否", 74, {"伤": "mon:伤", "杜": "mon:杜", "日干": "tru:日"}, (
        C("DT-YB-01", [("dac_ky", "伤"), ("sinh", "伤", "日干")], "主应兵有益", "若伤门落宫得三奇而生日干落宫", 74),
        C("DT-YB-02", [("ton_tai", "日干", [("cung_vuong", "日干"), ("dac_ky", "日干"),
                                           (H, [("bi_hoa", "日干", "伤"), ("bi_hoa", "日干", "杜")])])], "应兵得官", "应兵得官", 74,
          "cùng một cung của 日干: cung 旺相, 得奇, 比和 với cung 伤门 hoặc 杜门 (「二门」 = một trong hai)"),
        C("DT-YB-03", [("ton_tai", "日干", [(K, ("dac_ky", "日干")), (H, [("bi_hoa", "日干", "伤"), ("bi_hoa", "日干", "杜")])])],
          "应兵而已", "应兵而已", 74),
        C("DT-YB-04", [("ton_tai", "日干", [(K, ("va", [("cung_vuong", "日干"), ("dac_ky", "日干")])),
                                           (H, [("khac", "伤", "日干"), ("khac", "杜", "日干")])])], "应兵无益", "应兵无益", 74,
          "「不得旺相三奇」 = không đủ cả 旺相 và 三奇 (như DT-WG-02)"),
    ), "以伤门落宫并日干千落宫", dot=Q13, dung_than=("伤", "日干"), ghi_chu="日干 theo V30"),

    Muc("DT-DM", "占应兵可得马否", 75, {"冲": "sao:冲", "日干": "nguoi:日干"}, (
        C("DT-DM-01", [("vuong", "冲"), ("sinh", "冲", "日干")], "必得良马", "必得良马", 75),
        C("DT-DM-02", [(K, ("vuong", "冲")), ("sinh", "冲", "日干")], "虽得马，定是劣马", "定是劣马", 75,
          "「天冲落宫不得旺相气」 = 天冲 không 旺相 (cùng cách đo câu trước; tôi tự chọn)"),
        C("DT-DM-03", [(H, [("canh_cach_thanh",), ("khong", "冲"), ("khong", "日干")])], "不得", "若有庚格空亡者不得", 75,
          "「庚格」 = UK-01 thành cách; 「空亡」 của 天冲 hoặc 日干 (tôi tự chọn)"),
    ), "以本人日干落宫与天冲星之落宫", dot=Q13, dung_than=("冲", "日干"), ghi_chu="「本人日干」, 「年命日干」 theo V30",
        uu_tien=tuple((("DT-DM-03", a, "câu loại trừ đứng cuối mục 「若有庚格、空亡者，不得」 (nếu có 庚格, không vong thì không được, tr.pdf 75)")
                       for a in ("DT-DM-01", "DT-DM-02"))),
        cap_nguoc=(("DT-DM-01", "DT-DM-03", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 157 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得; 日干 nhiều cung + hai tiêu chí độc lập (sinh, 庚格 / 空亡); " + L2B + ": DT-DM-03 thắng (nhóm 3)"), ("DT-DM-02", "DT-DM-03", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 277 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得; 日干 nhiều cung + hai tiêu chí độc lập (sinh, 庚格 / 空亡); " + L2B + ": DT-DM-03 thắng (nhóm 3)"),)),

    Muc("DT-DU", "占道途吉凶", 75, {"时": "tru:时@thiên"}, (
        C("DT-DU-01", [(CHT, "「时干所落前一宫」: CQ không nói 「前一宫」 theo thứ tự nào (số cung + 1? theo độn?)")],
          "遇天蓬为贼盗", "时干所落前一宫遇天蓬为贼盗", 75),
        C("DT-DU-02", [(CHT, "「前一宫」: như DT-DU-01")], "不遇", "如无不遇", 75),
        C("DT-DU-03", [("dac_ky", "时"), ("cat_mon", "时"), ("cung_vuong", "时"), ("cat_cach", "时")], "不妨", "相及诸吉格者不妨",
          75, "「时干所加本宫」 = cung thiên can giờ (所加 = trên thiên bàn; tôi tự chọn); 「旺相」 của cung; 「诸吉格」 = có 吉格"),
    ), "时干所落前一宫遇天蓬为贼盗", dot=Q13, dung_than=("时",), ghi_chu="tiêu đề ảnh 占道途吉凶 (OCR 吉区)"),

    Muc("DT-SU", "占宿店吉凶", 75, {"时": "tru:时"}, (
        C("DT-SU-01", [("sao_o", "时", set("蓬英柱"))], "俱主恶人", "时干落宫逢蓬英柱俱主恶人", 75),
        C("DT-SU-02", [("sao_o", "时", set("芮冲辅禽心任"))], "余五星俱吉", "余五星俱吉", 75,
          "ngoài 蓬英柱 còn 6 sao (芮冲辅禽心任) mà sách ghi 「五星」: lấy cả 6 (Phi Bàn 9 sao đều bay; tôi tự chọn)"),
        C("DT-SU-03", [("vuong", "时"), ("ton_tai", "时", [(H, [("va", [("dong_cung", f"sao:{s}", "时"), ("hanh_khac", f"sao:{s}", "tru:时"),
                                                                     ("vuong", f"sao:{s}")]) for s in "蓬英柱"]),
                                                       (K, ("cat_cach", "时"))])], "亦无碍", "如无吉格俱乘旺相亦无碍", 75,
          "tiếp câu 恶星克时干: cùng một cung của 时干 có 恶星 (蓬英柱) khắc 时干 (hành sao với hành can), không có 吉格, mà 时干 và "
          "sao đó đều 旺相 (「俱」; tôi tự chọn)"),
        C("DT-SU-04", [(H, [("suy", "时", ("休", "囚", "废")), ("chua_co_nguon", "「没」: CQ chưa có bảng (QU-07)")]),
                       ("sao_o", "时", set("蓬英柱"))], "主侵害", "没并凶星者主侵害", 75,
          "ảnh 「休、囚、废、没并凶星者」; 「凶星」 theo chính mục này (蓬英柱 恶星, 「余五星俱吉」), không theo bảng chung L5-SD-02 "
          "(bảng chung xếp 芮 hung); 休囚废 của 时干 như DT-SU-03 「旺相」; 没 chưa có bảng → khi không 休囚废 thì câu không xét "
          "được; SD-1: nghĩa theo L5-SD-05 (mục tự định nghĩa thì theo mục)"),
    ), "时干落宫逢蓬英柱", dot=Q13, dung_than=("时",),
        giai_cuu=(("L5-GC-07", "时", (("ton_tai", "时", [(H, [("va", [("dong_cung", f"sao:{s}", "时"),
                                                                   ("hanh_khac", f"sao:{s}", "tru:时")]) for s in "蓬英柱"]),
                                                       ("dac_ky", "时"), ("cat_cach", "时")]),),
                   ("DT-SU-01",), "虽有恶意，亦不敢害"),),
        ghi_chu="tiêu đề ảnh 占宿店吉凶 (OCR 占宿店吉); 时干 thiên bàn (QU-01, sửa L-2 08/11/2026); GC-07: cùng một cung của 时干 có 恶星 khắc 时干, 得奇 và có "
                "吉格 → ghi chú 「虽有恶意，亦不敢害」 vào DT-SU-01 (ảnh 「遇三奇并诸吉格」)"),

    Muc("DT-LQ", "占人来请可去否", 75, {"来门": "mon_tai:huong", "来星": "sao_tai:huong", "日干": "tru:日",
                                     "值符": "值符", "天乙": "天乙"}, (
        C("DT-LQ-01", [MON_SAO("hanh_sinh")], "便是好意，来请可去", "便是好意来请可去", 75,
          "「来方门星生日干落宫之门星」: môn (sao) ở cung hướng sinh môn (sao) ở cung 日干 theo hành yếu tố; 「门星」 = một trong hai cặp; "
          "日干 (V30) lớp thiên và địa (ám can có thể ở hai cung)"),
        C("DT-LQ-02", [MON_SAO("hanh_bi_hoa")], "是亲友来请，亦可去", "是亲友来请亦可去", 75),
        C("DT-LQ-03", [MON_SAO("hanh_khac")], "不可去，去必损", "不可去去必损", 75),
    ), "以其来方之门星推之", dot=Q13, dung_than=("来门",), chu_khach=("天乙", "值符"),
        ta_sach=("主", "CQ tr.pdf 27 [in 12] 「如有人来求我…是彼为客，我为主」; tr.pdf 51 [in 36] 占请客 「以值符为客，天乙为主」"),
        ghi_chu="「来方」 = hướng người dùng nhập (QU-11); 「又以值符、天乙分主客」 (sách không nói bên nào): 天乙 (V29) chủ = ta "
                "ở nhà nhận lời, 值符 khách = người đến mời — anh Dũng chốt 16/11/2026 (GC-03-b, Tĩnh / chịu tác động = Chủ; "
                "cùng cặp chữ với 占请客 tr.pdf 51). Trước 16/11/2026 mã tự chọn ngược (值符 chủ, không nguồn)"),

    Muc("DT-QD", "占求地得否吉否", 75, {"死": "mon:死", "日干": "tru:日"}, (
        C("DT-QD-01", [("sinh", "死", "日干")], "必得", "死门落宫生日干落宫必得", 75),
        C("DT-QD-02", [("bi_hoa", "死", "日干")], "亦得", "比和亦得", 75),
        C("DT-QD-03", [("khac", "死", "日干")], "不得", "克日千不得", 75, "ảnh 干 (OCR 千)"),
        C("DT-QD-04", [("khong", "死")], "不得", "死门落空亡不得", 75),
        C("DT-QD-05", [("dac_ky", "死")], "其地吉", "有奇则吉", 75, "「有奇」 = 得奇 ở cung 死门"),
        C("DT-QD-06", [(K, ("dac_ky", "死"))], "其地凶", "无奇则", 75, "ảnh 「无奇则凶」 (OCR rớt 凶)"),
        C("DT-QD-07", [("phuc_ngam", "死")], "其地定有古坟，不可用", "其地定有古坟不可用", 75),
    ), "以死门并日干落宫合而决之", dot=Q13, dung_than=("死",),
        ghi_chu="日干 theo V30; 「再参以吉凶等格看之愈明」 là lời dặn, không lập câu riêng",
        cap_nguoc=(("DT-QD-01", "DT-QD-03", "nguoc", "sửa L-2 08/11/2026 (QU-01 thiên): 0 bàn cùng áp → nguoc (test canh không được cùng áp lại); trước sửa: 得 / 不得; 日干 cả ba lớp: cung này 死门 sinh, cung kia 死门 khắc"), ("DT-QD-02", "DT-QD-03", "nguoc", "sửa L-2 08/11/2026 (QU-01 thiên): 0 bàn cùng áp → nguoc (test canh không được cùng áp lại); trước sửa: 得 / 不得; 日干 cả ba lớp: cung này 比和, cung kia 死门 khắc"), ("DT-QD-01", "DT-QD-04", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 173 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得 (空亡); 日干 nhiều cung + hai tiêu chí độc lập (sinh, 死门 空亡); " + L2B + ": DT-QD-04 thắng (nhóm 3)"), ("DT-QD-02", "DT-QD-04", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 228 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 得 / 不得 (空亡); 日干 nhiều cung + hai tiêu chí độc lập (比和, 死门 空亡); " + L2B + ": DT-QD-04 thắng (nhóm 3)"),),
        uu_tien=tuple(("DT-QD-04", a, "câu loại trừ 「死门落空亡不得」 đứng sau 「…必得，比和亦得」 (tr.pdf 75); " + UT_KHONG)
                      for a in ("DT-QD-01", "DT-QD-02"))),
]

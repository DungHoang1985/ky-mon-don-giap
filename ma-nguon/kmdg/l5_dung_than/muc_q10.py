"""Mục dụng thần CQ quyển 10 (L5b, tr.pdf 61–65): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CHT, H, K, L2B, Muc, Q10, UT_KHONG

DS = [
    # ===================== L5b quyển 10 (tr.pdf 61–65), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-LX", "占走失六畜", 61, {"畜": ("mon:伤", "sao:冲")}, (
        C("DT-LX-01", [("co", "畜")], "即往其方寻之", "即往其方寻之", 61, "「看落天盘何宫」: phương = cung của yếu tố"),
        C("DT-LX-02", [("sao_o", "畜", {"蓬"})], "当于近水处寻之", "当于近水处寻之", 61,
          "「若得天蓬星」: cung của yếu tố đang dùng có 天蓬 thiên bàn (tôi tự chọn: câu đứng sau câu 马 nhưng không nói chỉ riêng 马)"),
        C("DT-LX-03", [("than", "畜", {"元"})], "为人盗去", "如乘元武为人盗去", 61,
          "「如乘元武」: cung của yếu tố có 元武 thiên bàn (QU-02); dương độn không có 元武"),
        C("DT-LX-04", [("canh_cach_thanh",)], "须逢庚格，月、日、时为期", "须逢庚格月日时为期", 61,
          "mốc: l5_ung_ky L5-UK-01; BTDT §1010 「再看得之之日必逢庚格」"),
    ), "以伤门天冲主之", dot=Q10, dung_than=("畜",),
        vai_theo_viec=(("牛羊", "畜", "mon:死"), ("马", "畜", ("sao_tai:6", "sao_tai:7"))),
        ghi_chu="ảnh 「骡、驴、车船以伤门天冲主之」 (OCR 骤); mặc định 骡驴车船 (câu đầu); việc 牛羊 → 死门; việc 马 → 「乾、兑宫所得之星」 "
                "= sao thiên bàn ở cung 6, 7"),

    Muc("DT-ZS", "占走失", 61, {"失主": "tru:时", "日干": "tru:日", "逃": "than:合", "合星": "sao_tai:than:合", "九地": "than_dia:地",
                              "太阴": "than_dia:阴", "九天": "than_dia:天", "元武": "than_dia:元", "螣蛇": "than_dia:蛇",
                              "朱雀": "than_dia:朱", "勾陈": "than_dia:勾"}, (
        C("DT-ZS-01", [("noi", "日干"), ("noi", "逃")], "易寻", "如日干六合俱在内易寻", 61,
          "ảnh 「如日干六合俱在内」 (BTDT §902 cũng 日干): đọc đúng chữ — 「日干」 trơn = can ngày lúc hỏi (can ngày lập bàn, tru:日), "
          "khác 「病人日干」 = can ngày sinh; anh Dũng chốt NL-3 11/12/2026 (bao-cao/nguyen-ly-3-truc/03-ngoai-le.md), khớp V30 phiên 31. "
          "Trước 11/12/2026: đọc 时干 theo câu trước 「以六合宫与时干宫」 và hai câu sau (Claude tự chọn)"),
        C("DT-ZS-02", [("ngoai", "日干"), ("ngoai", "逃")], "难寻", "俱在外难寻", 61, "「俱在外」 nối câu 3: 日干 + 六合 (NL-3)"),
        C("DT-ZS-03", [("ngoai", "失主"), ("noi", "逃")], "易寻", "若时在外六合在内易寻", 61, "ảnh 「若时干在外」 (OCR rớt 干)"),
        C("DT-ZS-04", [("ngoai", "逃"), ("noi", "失主")], "难寻", "六合在外时干在内难寻", 61),
        C("DT-ZS-05", [("co", "逃")], "以六合所在之宫为方向", "又以六合所在之宫为方向", 61),
        C("DT-ZS-06", [("vuong", "合星"), ("mon", "逃", "开休生杜")], "不可得", "又乘开休生杜四门不可得", 61,
          "「如得旺相之星」: sao thiên bàn ở cung 六合 vượng (V27); 「又乘…四门」: môn ở cung 六合"),
        C("DT-ZS-07", [(K, ("va", [("vuong", "合星"), ("mon", "逃", "开休生杜")]))], "可得", "反此可得", 61,
          "「反此」 = không đủ hai điều kiện câu trên (như DT-QG-03)"),
        C("DT-ZS-08", [(H, [("dong_cung", "逃", "九地"), ("dong_cung", "逃", "太阴")])], "有人潜藏", "乘九地太阴有人潜藏", 61,
          "chú ① 「俱指六合所乘而言」: thần địa bàn ở cung 六合 thiên bàn (六合 cưỡi lên; tôi tự chọn) — cho DT-ZS-08…13"),
        C("DT-ZS-09", [("dong_cung", "逃", "九天")], "远走", "乘九天远走", 61),
        C("DT-ZS-10", [("dong_cung", "逃", "元武")], "被人盗去", "元武被人盗去", 61, "元武 địa bàn chỉ có ở âm độn"),
        C("DT-ZS-11", [("dong_cung", "逃", "螣蛇")], "有人盘诘羁縻", "腾蛇有人盘", 61, "ảnh 「螣蛇有人盘诘羁縻」 (OCR 腾蛇有人盘语)"),
        C("DT-ZS-12", [("dong_cung", "逃", "朱雀")], "有信", "朱雀有信", 61, "朱雀 địa bàn chỉ có ở dương độn"),
        C("DT-ZS-13", [("dong_cung", "逃", "勾陈")], "有勾引而去", "勾陈有勾引而去", 61, "勾陈 địa bàn chỉ có ở dương độn"),
        C("DT-ZS-14", [("canh_cach_thanh",)], "年格年获，月格月获，日格日获，时格时获", "再看六庚作年格年获", 61,
          "mốc: l5_ung_ky L5-UK-01"),
    ), "以时干为失主六合为逃亡之物", dot=Q10, dung_than=("逃",),
        ghi_chu="六合 thiên bàn (QU-02: mục này sách không nói theo độn, khác 占走失何方); 时干 thiên bàn (QU-01, sửa L-2 08/11/2026); câu 3 (DT-ZS-01, -02) "
                "theo đúng chữ 「日干」 = can ngày lúc hỏi (NL-3, 11/12/2026), câu 4–5 (-03, -04) 时干: bốn câu nội/ngoại cho cùng lời theo "
                "cung 六合 nên không mâu thuẫn"),

    Muc("DT-HD", "占何人盗", 62, {"盗": ("sao:蓬", "than:元")}, (
        C("DT-HD-01", [(H, [("va", [("vuong", "sao:蓬"), ("ky_mon_cat_cach", "sao:蓬")]),
                            ("va", [("vuong", "than:元"), ("ky_mon_cat_cach", "than:元")])])], "乃是贵人为盗", "乃是贵人为盗", 62,
          "「二神乘旺相气，又得奇门吉格」: một trong hai thần (天蓬 hoặc 元武) vượng và cung của chính nó có 奇门吉格 (tôi tự chọn; "
          "không ghép vượng của thần này với cung của thần kia)"),
        C("DT-HD-02", [(H, [("va", [(K, ("vuong", "sao:蓬")), (K, ("cat_cach", "sao:蓬"))]),
                            ("va", [("co", "than:元"), (K, ("vuong", "than:元")), (K, ("cat_cach", "than:元"))])])],
          "小人为盗", "格者小人为盗", 62, "「不乘旺相不吉格」: thần đó không vượng và cung không có 吉格; 元武 phải có trên bàn"),
        *[C(f"DT-HD-03-{p}", [("cung", "盗", {p})], loi, k, 62, gc) for p, loi, k, gc in (
            (6, "乾为老阳", "乾为老阳", ""), (3, "震为长壮", "震为长壮", ""), (1, "坎为中男始壮", "坎为中男始壮", ""),
            (8, "艮为出力童年", "为出力童年", "ảnh in 良 (nghĩa 艮); BTDT §990 「艮为少男、童年」: theo CQ"),
            (2, "坤为老妇", "坤为老妇", ""), (4, "巽长女", "长女离中女", "ảnh 巽 (OCR 翼)"), (9, "离中女", "离中女", ""),
            (7, "兑少女", "兑少女", ""))],
        C("DT-HD-04", [("noi", "盗")], "为亲近之人", "在内宫为亲近之人", 62),
        C("DT-HD-05", [("ngoai", "盗")], "为外人", "在外宫为外人", 62),
    ), "以蓬元为盗", dot=Q10, dung_than=("盗",),
        ghi_chu="bảng tượng 8 cung 「仍配八卦以决之」 theo cung 天蓬 / 元武 thiên bàn (QU-02); âm độn có cả hai nên có thể hai câu; dương "
                "độn không có 元武; Trung 5 sách không nói"),

    Muc("DT-BD", "占捕盗贼", 62, {"贼": ("sao:蓬", "than:元"), "捕": "than:勾", "方": "mon:杜"}, (
        C("DT-BD-01", [("co", "方")], "杜门为捕盗之方", "杜门为捕盗之方", 62),
        C("DT-BD-02", [("khac", "捕", "贼")], "捕之必获", "捕之必获", 62),
        C("DT-BD-03", [("khac", "贼", "捕")], "主贼旺，捕人不敢拿", "主贼旺捕人不敢拿", 62),
        C("DT-BD-04", [("bi_hoa", "贼", "捕"), (K, ("dong_cung", "捕", "贼"))], "必捕人通同为贼", "必捕人通同为贼", 62,
          "比和 ở hai cung khác nhau; cùng cung là câu sau DT-BD-05 (tôi tự chọn)"),
        C("DT-BD-05", [("dong_cung", "捕", "贼")], "必捕人为盗", "必捕人为盗", 62),
        C("DT-BD-06", [("sinh", "贼", "捕")], "捕人受贿，纵之不捕", "捕人受贿纵之不捕", 62),
        C("DT-BD-07", [("canh_cach_thanh",)], "年格年获，月格月获，日格日获，时格时获", "年格年获月格月获日格日获", 62,
          "ảnh 「总以庚格主之」 (OCR 康格); mốc: l5_ung_ky L5-UK-01"),
        C("DT-BD-08", [("canh_cach_bat",)], "不格不获", "时格时获不格不获", 62),
        C("DT-BD-09", [(CHT, "「杜门有格」: sách không nói 格 nào (庚格 gắn với cung 杜门? cách L4 bất kỳ ở cung 杜门?)")],
          "杜门有格必获，否亦不获", "杜门有格必获否亦不获", 62),
    ), "以天蓬为大贼元武为小盗", dot=Q10, dung_than=("贼", "捕"),
        ghi_chu="「皆以天盘主之」 (QU-02); 勾陈 chỉ có ở dương độn, 元武 chỉ ở âm độn: âm độn không có 捕 → câu có 勾陈 thiếu (như DT-TZ); "
                "sách không nói âm độn thay bằng gì",
        uu_tien=(("DT-BD-08", "DT-BD-02", "庚格 làm chủ: 「总以庚格主之…不格不获」 (nói chung lấy 庚格 làm chủ… không thành cách thì không bắt được, tr.pdf 62)"),),
        cap_nguoc=(("DT-BD-02", "DT-BD-08", "uu_tien", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 获 / 不获: hai tiêu chí độc lập (勾陈 khắc 贼, 庚格); không do lớp can; " + L2B + ": DT-BD-08 thắng (nhóm 4)"),)),

    Muc("DT-BW", "占捕亡", 62, {"逃": "than:合", "捕": "mon:伤", "网": "cach:L4-HC-16"}, (
        C("DT-BW-01", [("khac", "逃", "捕")], "不可得", "如六合宫克伤门宫不可得", 62),
        C("DT-BW-02", [(K, ("khac", "逃", "捕"))], "易得", "反此易得", 62, "「反此」 = không khắc (như DT-QG-03; tôi tự chọn)"),
        C("DT-BW-03", [("sinh", "捕", "逃")], "捕人不实力、必受其赂", "捕人不实力", 62, "ảnh 赂 (OCR 略)"),
        C("DT-BW-04", [("dong_cung", "捕", "逃")], "必两相通同", "必两相通同", 62),
        C("DT-BW-05", [("canh_cach_thanh",)], "值年、月、日、时格则可获", "值年月日时格则可获", 62, "mốc: l5_ung_ky L5-UK-01"),
        C("DT-BW-06", [("co", "网"), ("cung", "can:癸@thiên", {1, 2, 3, 4})], "天网低亦然", "天网低亦然", 62,
          "天网 = 天网四张格 L4-HC-16 (值符加癸); 网低 = thiên 癸 ở cung 1–4 (L4, CQ quyển 4); 「亦然」 = 可获 (tôi tự chọn)"),
    ), "以六合为逃人以伤门为捕人", dot=Q10, dung_than=("逃",),
        ghi_chu="chú ① 「全以八门为主、以八门为人盘，主人事也」 (伤门 là nhân bàn, không lập câu); BTDT §898 「六合宫（谓天盘六合所临地盘之宫）」: "
                "六合 thiên bàn (QU-02)"),

    Muc("DT-NB", "占走失奴婢", 62, {"奴": "sao:蓬", "合": "than:合"}, (
        C("DT-NB-01", [("co", "奴")], "男仆专看天蓬之宫，女婢专看天盘天芮之宫，寻之", "男仆专看天蓬之宫女婢专看天盘天芮之宫寻之", 62,
          "câu nêu phương: hướng tìm = cung sao thiên bàn (男仆 天蓬, 女婢 天芮); 「có 天蓬 / 天芮」 luôn đúng. Ảnh in "
          "「寻之必获」; bỏ 「必获」 khỏi lời (anh Dũng duyệt 08/11/2026, kiểm lại L5b L-1): 「寻之必获」 là câu dẫn, được hay "
          "không do các câu sau quyết (逢格 / 不格 DT-NB-02, 03; 空亡 DT-NB-06); giữ 「必获」 thì lời hiện trên mọi bàn, cùng lúc "
          "với 「必不能获」 (297/1.080 bàn) và 「不获」 (182); thêm điều kiện ngày dương vẫn đụng 「必不能获」 khi 空亡"),
        C("DT-NB-02", [("ngay", "阴"), ("canh_cach_thanh",)], "逢格必获", "逢格必获不格不获", 62,
          "「阴日看天盘蓬、芮之宫决之」 theo CQ; BTDT §1041 「阳日责地盘蓬、芮之宫」: theo CQ → chỉ xét ngày âm; 格 = 庚格 (UK-01)"),
        C("DT-NB-03", [("ngay", "阴"), ("canh_cach_bat",)], "不格不获", "逢格必获不格不获", 62),
        C("DT-NB-04", [("dong_cung", "奴", "合")], "必被拐去", "若与六合相益者必被拐去", 62,
          "ảnh in 「相益」, đọc 「相并」 = cùng cung (BTDT §1041 「相并」; CQ tr.pdf 72 cùng lời 「拐去」 đi với 并: 「与勾陈并，有人拐去」, "
          "「与勾陈、元武相并，有人拐去」; 「相益」 chỉ có một lần trong các sách của dự án; anh Dũng yêu cầu tra, 06/11/2026)"),
        C("DT-NB-05", [("mo", "奴")], "有人隐藏，难寻", "二神入库有人隐藏", 62, "「二神入库」: sao đang dùng nhập mộ (L3-NM-03)"),
        C("DT-NB-06", [("khong", "奴")], "必不能获", "落空亡者必不能获", 62),
    ), "男仆专看天蓬之宫", dot=Q10, dung_than=("奴",), vai_theo_viec=(("女婢", "奴", "sao:芮"),),
        ghi_chu="mặc định 男仆 (天蓬); việc 女婢 → 「天盘天芮之宫」; 「二神」 = sao của việc đang hỏi",
        uu_tien=(("DT-NB-06", "DT-NB-02", "câu loại trừ đứng cuối mục 「落空亡者，必不能获」 (tr.pdf 62); " + UT_KHONG),),
        cap_nguoc=(("DT-NB-02", "DT-NB-06", "uu_tien", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 必获 / 必不能获: 逢格 và 空亡 cùng lúc (sách không nói câu nào thắng); " + L2B + ": DT-NB-06 thắng (nhóm 3)"),)),

    Muc("DT-HF", "占走失何方", 62, {"人": "than_don:合", "日干": "tru:日"}, (
        C("DT-HF-01", [("co", "人")], "即知其所在之方矣", "即知其所在之方矣", 62),
        C("DT-HF-02", [("noi", "人")], "为内为近", "阳遁为内为近", 62, "「阴遁反此」 = QU-05"),
        C("DT-HF-03", [("ngoai", "人")], "为外为远", "为外为远", 62, "ảnh 巽, 艮 (OCR 翼, 良)"),
        C("DT-HF-04", [("mo_cung", "人", "日干")], "远近难寻", "若二神落日干墓库之宫远近难寻", 63,
          "cung của thần là cung mộ của 日干 (L3-NM; can ngoài tam kỳ chưa có bảng → không xét được); 日干 theo V30"),
        C("DT-HF-05", [("khong", "人")], "其人又往他方去", "其人又往他方去", 63),
        C("DT-HF-06", [(CHT, "「再以干合神之宫寻之」: sách không nói can nào hợp với gì")], "之后再以干合神之宫寻之，必获",
          "再以干合神之宫寻之必获", 63),
    ), "失去小儿阳遁于天盘六合所在之方", dot=Q10, dung_than=("人",), vai_theo_viec=(("女婢", "人", "than_don:阴"),),
        ghi_chu="QU-02 sách ghi rõ: dương độn thiên bàn, âm độn địa bàn (yếu tố 'than_don'); mặc định 失去小儿 (六合); việc 女婢 → 太阴"),

    Muc("DT-CS", "占词讼", 63, {"原告": "值符", "被告": "sao_dia_tai:值符"}, (
        C("DT-CS-01", [("hanh_khac", "原告", "被告")], "原告胜", "天盘星克地盘星原告胜", 63),
        C("DT-CS-02", [("hanh_khac", "被告", "原告")], "被告胜", "地盘星克天盘星被告胜", 63),
    ), "以值符为原告值符所落地盘所乘之星为被告", dot=Q10, dung_than=("原告", "被告"),
        ghi_chu="被告 = sao gốc ở cung Trực Phù (như 天乙 của 占放债); so hành hai sao (QU-03)"),

    Muc("DT-GS", "占官司", 63, {"原告": "值符", "被告": "can:乙@thiên,ám", "问官": "mon:开", "壬": "can:壬@địa",
                              "蛇": "than_dia:蛇", "大格": "cach:L4-HC-11"}, (
        *[C(f"DT-GS-0{i}", [("ton_tai", v, [("dia_can", v, {"壬"}), ("dong_cung", v, "蛇")])], loi, loi, 63, gc)
          for i, v, loi, gc in (
            (1, "原告", "主原告牵连多人", ""),
            (2, "被告", "主被告牵连多人", "乙 thiên / ám (「落宫下临」 = 乙加壬, L4-QU-01); ám 乙 luôn ở cung có 螣蛇 địa bàn (cả "
             "1.080 bàn) nên với ám chỉ còn cần địa 壬; cùng một cung của 乙 (ton_tai)"),
            (3, "问官", "主问官牵连多人", ""))],
        C("DT-GS-04", [("dong_cung", "壬", "蛇"), ("khong", "壬")], "无牵连", "落空亡之宫无牵连", 63,
          "cung có cả địa 壬 và 螣蛇 địa bàn lâm không"),
        C("DT-GS-05", [("co", "大格"), (H, [("ton_tai", v, [("dia_can", v, {"壬"}), ("dong_cung", v, "蛇")])
                                            for v in ("原告", "被告", "问官")])],
          "纵牵连无妨", "若见庚癸大格纵牵连无妨", 63, "「庚、癸大格」 = 大格 L4-HC-11 (thiên 庚 trên địa 癸), ở bất cứ cung nào"),
    ), "推之值符落宫下临甲辰", dot=Q10, dung_than=("原告", "被告"),
        ghi_chu="ảnh 甲辰壬 (OCR 王), 螣蛇 (OCR 騰/腾); 「下临甲辰壬、螣蛇」 = cung của X có cả địa 壬 và thần địa bàn 螣蛇 (anh Dũng "
                "duyệt 06/11/2026; BTDT §966 「与螣蛇相并」)"),

    Muc("DT-DL", "占审官司得理否", 63, {"问官": "mon:开", "原告": "值符", "被告": "can:乙", "干证": "than:合"}, (
        C("DT-DL-01", [("dong_cung", "问官", "原告")], "官向原告", "开门落值符之宫官向原告", 63,
          "CQ 「开门落值符之宫」 (cùng cung); BTDT §974 「开门落宫生值符者」: theo CQ"),
        C("DT-DL-02", [("sinh", "问官", "被告")], "向被告", "生乙奇向被告", 63),
        C("DT-DL-03", [("sinh", "问官", "干证")], "主听干证之言", "主听干证之言", 63),
        C("DT-DL-04", [("tuong_sinh", "原告", "问官")], "得理（原告）", "归结相生者得理", 63,
          "「归结相生者得理，相克者不得理」: cung bên kiện tương sinh / khắc với cung 开门 (tôi tự chọn; 干证 không phải bên kiện)"),
        C("DT-DL-05", [("tuong_sinh", "被告", "问官")], "得理（被告）", "归结相生者得理", 63),
        C("DT-DL-06", [(H, [("khac", "问官", "原告"), ("khac", "原告", "问官")])], "不得理（原告）", "相克者不得理", 63),
        C("DT-DL-07", [(H, [("khac", "问官", "被告"), ("khac", "被告", "问官")])], "不得理（被告）", "相克者不得理", 63),
        C("DT-DL-08", [("mo", "问官")], "问官糊涂，审不明白", "问官糊涂审不明白", 63, "ảnh in 人墓 (nghĩa 入墓, L3-NM-03)"),
        C("DT-DL-09", [("khong", "问官")], "不审", "落空亡不审", 63),
        C("DT-DL-10", [("phan_ngam", "问官")], "须换官审", "返吟须换官审", 63,
          "返吟 của 开门 (câu nối chủ ngữ 开门; không phải cả bàn QU-13; tôi tự chọn)"),
    ), "以开门所落之宫为问官", dot=Q10, dung_than=("问官",), ghi_chu="乙奇 thiên bàn (QU-01, sửa L-2 08/11/2026)",
        cap_nguoc=(("DT-DL-05", "DT-DL-07", "nguoc", "sửa L-2 08/11/2026 (QU-01 thiên): 0 bàn cùng áp → nguoc (test canh không được cùng áp lại); trước sửa: 得理 / 不得理 (被告); 乙 cả ba lớp; một lớp thì không còn cùng áp"), ("DT-DL-04", "DT-DL-07", "khong_nguoc", "anh Dũng duyệt 08/11/2026 không ngược nghĩa; 得理 (原告) / 不得理 (被告): khác chủ ngữ, có lẽ không ngược nghĩa"), ("DT-DL-05", "DT-DL-06", "khong_nguoc", "anh Dũng duyệt 08/11/2026 không ngược nghĩa; 得理 (被告) / 不得理 (原告): khác chủ ngữ, có lẽ không ngược nghĩa"),)),

    Muc("DT-ZT", "占官嘱托否", 64, {"官": "mon:开", "原告": "值符", "被告": "can:乙"}, (
        C("DT-ZT-01", [("sinh", "原告", "官")], "主原告有托", "主原告有托", 64),
        C("DT-ZT-02", [("sinh", "被告", "官")], "主被告有托（乙奇亦然）", "乙奇亦然", 64),
        C("DT-ZT-03", [(H, [("xung", "官", "原告"), ("khac", "官", "原告")])], "纵有嘱托，官不准（原告）", "纵有嘱托官不准", 64,
          "「冲克」 tách 冲 / 克 (QU-04); không đòi kèm 「生开门」: cung sinh 开门 thì 开门 không thể khắc lại hay xung nó (「纵」 = dù có)"),
        C("DT-ZT-04", [(H, [("xung", "官", "被告"), ("khac", "官", "被告")])], "纵有嘱托，官不准（被告）", "纵有嘱托官不准", 64),
    ), "以开门为问官值符为原告乙奇为被告", dot=Q10, dung_than=("官",), ghi_chu="乙奇 thiên bàn (QU-01, sửa L-2 08/11/2026)"),

    Muc("DT-BZ", "占临审被责否", 64, {"庚": "can:庚@thiên", "原告": "值符", "被告": "can:乙", "干证": "than:合"}, (
        C("DT-BZ-01", [("khac", "庚", "原告")], "主原告被责", "主原告被责", 64),
        C("DT-BZ-02", [("khac", "庚", "被告")], "被告被责", "克乙奇所落之宫被告被责", 64),
        C("DT-BZ-03", [("khac", "庚", "干证")], "干证受责", "干证受责", 64),
        C("DT-BZ-04", [(H, [("chua_co_nguon", "「庚金入墓」: CQ chưa có bảng mộ của 庚 (như UK-01)"), ("khong", "庚")])],
          "官恕不责", "及落空亡之宫官", 64, "ảnh 「官恕不责」 (OCR 官不责, rớt 恕; BTDT §968 官怒不责); 「入墓及落空亡」: 「及」 = "
          "hoặc, một trong hai (tôi tự chọn, như DT-HN-02)"),
    ), "以庚格决之庚金所乘之宫来克值符宫者", dot=Q10, dung_than=("庚",),
        ghi_chu="「庚金所乘之宫」 = cung thiên 庚 (QU-11; tôi tự chọn); 「以庚格决之」: mốc 庚格 UK-01 hiện ở ứng kỳ; 六合 = 干证 như mục trước"),

    Muc("DT-ZC", "占状词", 64, {"状词": ("mon:景", "than:朱"), "官": "mon:开"}, (
        C("DT-ZC-01", [(H, [("va", [("vuong", e), ("dac_ky", e), ("cat_cach", e)]) for e in ("mon:景", "mon:惊")])],
          "主情词恳切", "再有三奇吉格主情词", 64,
          "ảnh 「如景、惊二门」 (OCR 一门), 「恳切」 (OCR rớt 恳); một trong hai môn vượng và cung của chính nó 得奇, có 吉格 (tôi tự chọn)"),
        C("DT-ZC-02", [(H, [("va", [("vuong", e), ("dac_ky", e), ("cat_cach", e),
                                    (K, (H, [("xung", "官", e), ("khac", "官", e)]))]) for e in ("mon:景", "mon:惊")])],
          "必准", "不被开门冲克者必准", 64),
        C("DT-ZC-03", [(H, [("va", [(K, ("va", [("dac_ky", e), ("cat_cach", e)])),
                                    (H, [("xung", "官", e), ("khac", "官", e), ("khac", e, "官")])]) for e in ("mon:景", "mon:惊")])],
          "主官嗔怒不准，即准反招罪责", "主官嗔怒不准即准反招罪责", 64,
          "「不得奇仪吉格」 = không đủ 得奇 và 吉格 (như DT-YY-01); 「与开门冲克」: xung hoặc khắc, chiều nào cũng được (tôi tự chọn)"),
        C("DT-ZC-04", [(H, [("mo", "mon:景"), ("mo", "mon:惊")])], "主情词不明，不准", "主情词不明不准", 64),
        C("DT-ZC-05", [(H, [("khong", "mon:景"), ("khong", "mon:惊")])], "主平空捏词，不准", "主平空捏词不准", 64),
        C("DT-ZC-06", [(H, [("mo", "官"), ("khong", "官")])], "主官不动情，不准", "主官不动情不准", 64,
          "「入墓及落空亡」: một trong hai (tôi tự chọn, như DT-BZ-04)"),
    ), "以景门朱雀为状词开门为官长", dot=Q10, dung_than=("状词",),
        ghi_chu="vai 状词 = 景门, 朱雀 (câu gán vai); các câu chỉ nói 「景、惊二门」 → 朱雀 không vào câu nào; 「二门」 = một trong hai môn"),

    Muc("DT-CX", "占词讼吉凶", 64, {"二门": ("mon:景", "mon:惊")}, (
        C("DT-CX-01", [("vuong", "mon:惊")], "讼不息", "若惊门乘旺相之气讼不息", 64),
        C("DT-CX-02", [("vuong", "mon:景")], "讼不息（景门亦然）", "景门亦然", 64),
        C("DT-CX-03", [(H, [("mo", "mon:景"), ("mo", "mon:惊"), ("khong", "mon:景"), ("khong", "mon:惊")])], "主讼事不成",
          "若二门入墓落空主讼事不成", 64, "「二门入墓落空」: một môn nhập mộ hoặc lâm không (tôi tự chọn)"),
    ), "其法以景惊二门主之", dot=Q10, dung_than=("二门",), ghi_chu="tiêu đề ảnh 占词讼吉凶 (OCR 吉区)"),

    Muc("DT-QJ", "占囚禁", 64, {"罪人": "can:辛@thiên", "日干": "tru:日"}, (
        C("DT-QJ-01", [("gia", "日干", "can:辛")], "主囚禁", "看日干之落宫下临甲午辛者", 64,
          "「日干之落宫下临甲午辛」 = 日干 (thiên / ám) trên địa 辛 (L4-QU-01); ảnh 主囚禁 (OCR 因禁); 日干 theo V30"),
        C("DT-QJ-02", [(H, [("gia", "can:辛", "can:壬"), ("gia", "can:辛", "can:癸")])], "为误入天牢，待冲破之日必出",
          "待冲破之日必出", 64, "ảnh in 误人 (nghĩa 入); mốc 冲破: l5_ung_ky L5-UK-08"),
        C("DT-QJ-03", [(H, [("gia", "can:壬", "can:辛"), ("gia", "can:癸", "can:辛")])], "为网罗蒙头，主久囚禁",
          "为网罗蒙头主久囚禁", 64, "BTDT §964 「天网蒙头，主囚禁」: theo CQ"),
        C("DT-QJ-04", [(CHT, "「天上星仪落地盘墓库及壬、癸」: sách không nói 星仪 của cung nào; mộ của 辛 (can ngoài tam kỳ) chưa có bảng")],
          "终不出狱，竟作狱底之鬼", "终不出狱", 64, "ảnh 竟 (OCR 竞)"),
        C("DT-QJ-05", [("khong", "罪人")], "为空狱，主不囚禁", "为空狱主不囚禁", 64, "「若落空亡宫」: cung 甲午辛 (天狱) lâm không"),
    ), "辛为天狱王为地牢", dot=Q10, dung_than=("罪人",),
        ghi_chu="ảnh 「以甲午辛为罪人」 (OCR 电午辛), 「癸为地网」 (OCR 突; BTDT §964 天网), 壬 (OCR 王); 甲午辛 lấy thiên bàn (như 甲子戊)"),

    Muc("DT-WZ", "占问罪轻重", 64, {"罪人": "can:辛@thiên", "官": "mon:开"}, (
        C("DT-WZ-01", [("sinh", "官", "罪人")], "问官怜悯，不加罪", "之落宫问官", 64, "ảnh 怜悯 (OCR 岭恼)"),
        C("DT-WZ-02", [("bi_hoa", "官", "罪人")], "罪必轻", "相比和者罪必轻", 64),
        C("DT-WZ-03", [(H, [("xung", "官", "罪人"), ("khac", "官", "罪人"), ("khac", "罪人", "官"), ("hung_cach", "罪人")])],
          "罪必重", "相冲克及凶格相乘者罪必重", 64, "「相冲克及凶格相乘」: một trong các điều (凶格 ở cung 甲午辛; tôi tự chọn)"),
        C("DT-WZ-04", [("khong", "罪人"), ("ky_mon_cat_cach", "罪人"), ("sinh", "官", "罪人")], "定主有罪赦宥",
          "开门来生者定主有罪赦", 65, "ảnh 赦宥 (OCR 赦有); 「吉格奇门」 ở cung 甲午辛; BTDT §962 「得奇门吉格相救者」"),
    ), "以甲午辛为罪人开门为问官", dot=Q10, dung_than=("罪人",)),

    Muc("DT-CT", "占官事催提缓急", 65, {"我": "tru:时", "官长": "tru:日", "公文": "can:丁", "公差": "值使", "值符": "值符",
                                    "天乙": "天乙", "庚": "can:庚@thiên"}, (
        C("DT-CT-01", [("khac", "值符", "天乙"), ("noi", "公文")], "其提缓", "而六丁临于内地其提缓", 65),
        C("DT-CT-02", [("khac", "值符", "天乙"), ("ngoai", "公差")], "其提急", "而值使临于外地其提缓", 65,
          "điều kiện và lời theo BTDT §884 「如值符宫尅天乙宫，而值使临于外地，其提急」 (Trực Phù khắc ta ở cả hai vế; giấy đòi còn "
          "trong thì hoãn, người đi đòi đã ra ngoài thì gấp); ảnh CQ in 「如天乙宫克值符宫…其提缓」 — hai vế cùng in 「其提缓」, tự mâu thuẫn. "
          "Anh Dũng duyệt NL-1 A 11/12/2026 (bao-cao/nguyen-ly-3-truc/03-ngoai-le.md); khóa tra giữ chữ CQ để định vị câu. "
          "Trước 11/12/2026: theo CQ (天乙 khắc 值符 → 「其提缓」)"),
        C("DT-CT-03", [(CHT, "「再有击刑」: sách không nói 击刑 ở cung nào")], "来意至恶", "再有击刑来意至恶", 65),
        C("DT-CT-04", [("dac_ky", "公差"), ("tuong_sinh", "公差", "官长")], "公差与官长相见则喜", "公差与官长相见则喜", 65,
          "CQ 「得三奇若相生」: cung 值使 得奇 và tương sinh với cung 日干 (tôi tự chọn); BTDT §884 「三奇至善。若相生」 tách câu"),
        C("DT-CT-05", [(H, [("khac", "公差", "官长"), ("khac", "官长", "公差")])], "相克见怒", "相克见怒", 65),
        C("DT-CT-06", [("cung_suy", "庚", ("休", "囚"))], "一去即结", "一去即结", 65, "ảnh 休囚 (OCR 休因); 「落休囚」 = cung"),
        C("DT-CT-07", [("cung_vuong", "庚")], "旺相则不能结", "旺相则不能结", 65),
    ), "日干为官长六丁为公文值使为公差", dot=Q10, chu_v29="b", dung_than=("公文", "公差"),
        ghi_chu="ảnh 「以时干为我」 (bản chữ đã sửa 11/12/2026, OCR cũ 以时为我); chú ① 「按：此天乙乃时干也，天上时干乃天乙宫」 → V29 (b): "
                "天乙 = can giờ thiên bàn = ta (BTDT §884 chú trùng); 「日干为官长」 = can ngày lập bàn (QU-08), không theo V30 vì người hỏi là "
                "时干; quan là bên đòi ta (NL-1)"),

    Muc("DT-PW", "占领批文迟速", 65, {"公文": "can:丁", "值符": "值符"}, (
        C("DT-PW-01", [("tuong_sinh", "公文", "值符")], "速", "相生则速", 65),
        C("DT-PW-02", [(H, [("khac", "公文", "值符"), ("khac", "值符", "公文")])], "迟", "相克则迟", 65),
    ), "六丁宫与值符宫相生则速", dot=Q10, dung_than=("公文",),
        ghi_chu="BTDT §880 「六丁宫与值使宫」: theo CQ (值符); chú ② 「又看六丁在何处，即以本日干支定其日期」 → mốc l5_ung_ky L5-UK-08"),
]

"""Mục dụng thần CQ quyển 7 (L5b, tr.pdf 52–54): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CHT, H, K, KH_CAT_HUNG, L2, L2B, Muc, Q7, SD1

DS = [
    # ===================== L5b quyển 7 (tr.pdf 52–54), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-TC", "占求人推荐否", 52, {"求荐": "can:戊@thiên", "推荐": "天乙", "值符": "值符"}, (
        C("DT-TC-01", [("sinh", "推荐", "求荐"), ("sinh", "推荐", "值符")], "必推荐", "若天乙落宫生甲子戊与值符宫者", 52),
        C("DT-TC-02", [(H, [("khac", "推荐", "求荐"), ("khac", "求荐", "推荐"), ("khac", "推荐", "值符"),
                            ("khac", "值符", "推荐")])], "不荐", "有克不荐", 52,
          "「有克」: một chiều khắc bất kỳ giữa cung 天乙 với cung 甲子戊 hoặc cung Trực Phù (tôi tự chọn)"),
    ), "以甲子戊为求荐之人", dot=Q7, dung_than=("求荐", "推荐"),
        ghi_chu="甲子戊 lấy thiên bàn như DT-YG (tôi tự chọn); 天乙 theo V29 (mục không có chú gần)"),

    Muc("DT-MG", "占幕馆", 52, {"宾": "sao:辅", "开": "mon:开", "官长": ("mon:开", "can:戊@thiên")}, (
        C("DT-MG-01", [("cat_cach", "开"), ("sinh", "开", "宾")], "主显官来聘", "若开门乘吉格来生天辅之宫", 52),
        C("DT-MG-02", [("sinh", "官长", "宾"), (K, ("cat_cach", "官长"))], "主贵人举荐", "无吉格主贵人举荐", 52,
          "「仅得甲子戊开门生天辅之宫，无吉格」"),
        C("DT-MG-03", [(K, ("vuong", "开")), (K, ("dac_ky", "开"))], "主微员来聘", "若开门不乘旺相三奇", 52,
          "「不乘旺相三奇」: không 旺相 và không 得奇 (tôi tự chọn, như DT-CJ-04)"),
        C("DT-MG-04", [("bi_hoa", "官长", "宾")], "主宾投契", "相比和者主宾投契", 52),
        C("DT-MG-05", [(H, [("khac", "官长", "宾"), ("khac", "宾", "官长")])], "主宾不和", "克制返吟者主宾不和", 52),
        C("DT-MG-06", [(H, [("phan_ngam", "开"), ("phan_ngam", "宾")])], "主宾不和", "克制返吟者主宾不和", 52,
          "「返吟者」: 返吟 của 开门 hoặc 天辅 (tôi tự chọn)"),
        C("DT-MG-07", [("mo", "宾")], "宾凶", "若天辅入墓宾凶", 52),
        C("DT-MG-08", [("mo", "开")], "东主凶", "开门入墓东主凶", 52),
        C("DT-MG-09", [(H, [("khong", "宾"), ("khong", "官长")])], "终不得馆", "落空亡者终不得馆", 52,
          "「落空亡者」: của 天辅 hoặc 官长 (tôi tự chọn)"),
    ), "以天辅为求幕馆之人", dot=Q7, dung_than=("宾", "官长"),
        ghi_chu="「以甲子戊开门为官长」: 官长 = 开门 hoặc thiên 甲子戊 (tôi tự chọn, như vai 帘官 của DT-KC)"),

    Muc("DT-SG", "占书馆", 52, {"师": "sao:辅", "弟": "sao:芮"}, (
        C("DT-SG-01", [("sinh", "弟", "师")], "主弟子来聘师长", "若天芮落宫生天辅宫", 52),
        C("DT-SG-02", [("sinh", "师", "弟")], "主师长就子弟或旧徒", "主师长就子弟或旧徒", 52),
        C("DT-SG-03", [("khac", "师", "弟")], "师长嫌子弟", "师长嫌子弟", 52),
        C("DT-SG-04", [("khac", "弟", "师")], "弟子嫌师长", "弟子嫌师长", 52, "「天芮克天辅」 không ghi 宫: so cung (QU-03)"),
        C("DT-SG-05", [("vuong", "弟"), ("cat_cach", "弟")], "必是厚馆", "必是厚馆", 52),
        C("DT-SG-06", [(K, ("va", [("vuong", "弟"), ("cat_cach", "弟")]))], "必薄", "反此必薄", 52),
        C("DT-SG-07", [(H, [("phan_ngam", "师"), ("phan_ngam", "弟")])], "中途而废", "中途而废", 52,
          "「天辅天芮返吟」: một trong hai (tôi tự chọn). Lý do: trên Phi Bàn 天辅 và 天芮 không bao giờ cùng 返吟 (0/1.080 bàn, "
          "kiểm lại L5b 08/11/2026) → đọc 「cả hai」 thì câu không bao giờ áp"),
        C("DT-SG-08", [(H, [("khong", "弟"), ("mo", "弟")])], "终不得馆", "天芮落空亡墓库终不得馆", 52),
    ), "以天辅为师长天芮为弟子", dot=Q7, dung_than=("师", "弟"), ghi_chu="「余仿此」 không lập câu (QU-12)"),

    Muc("DT-YY", "占应役", 52, {"官": "mon:开", "日干": "tru:日"}, (
        C("DT-YY-01", [("cung_vuong", "日干"), ("ky_mon_cat_cach", "日干"), ("dac_ky", "官"), ("cat_cach", "官"),
                       ("sinh", "官", "日干")], "必得官长重用，发达", "必得官长重用", 52,
          "「所乘之宫得旺相气」 = cung vượng; 「奇仪吉格」 = 得奇 và 吉格 (như DT-CJ-02)"),
        C("DT-YY-02", [(K, ("cung_vuong", "日干")), (K, ("cat_cach", "日干")), ("sinh", "官", "日干")], "主上见喜，小吉",
          "吉格而被开门生者", 52, "「不得旺相吉格」: không 旺相 và không 吉格 (tôi tự chọn, như DT-CJ-04)"),
        C("DT-YY-03", [("xung", "官", "日干")], "不利", "若日干开门冲克", 52, "「冲克」 tách: 冲 (QU-04)"),
        C("DT-YY-04", [(H, [("khac", "官", "日干"), ("khac", "日干", "官")])], "不利", "若日干开门冲克", 52,
          "「冲克」 tách: 克, một trong hai chiều (QU-04)"),
    ), "以开门为现任之官以日干为应役之人", dot=Q7, dung_than=("日干", "官"), ghi_chu="日干 = 年命日干 theo V30"),

    Muc("DT-CY", "占差遗", 52, {"官": "mon:开", "人": ("nguoi:年命", "nguoi:日干")}, (
        C("DT-CY-01", [("xung", "官", "人")], "得", "被开门冲者得", 52),
        C("DT-CY-02", [(K, ("xung", "官", "人"))], "不得", "不冲者不得", 52),
        C("DT-CY-03", [("ton_tai", "人", [("xung", "官", "人"), ("cat_cach", "人")])], "得", "不冲者不得得吉格", 52,
          "「得吉格者得」 nói rõ thêm cho người đã bị 开门 xung: cùng một cung 年干 / 日干 bị xung và có 吉格 (sửa L-2b 08/11/2026, "
          "anh Dũng duyệt; trước: 吉格 ở cung 年干 / 日干 bất kỳ)"),
        C("DT-CY-04", [("ton_tai", "人", [("xung", "官", "人"), ("hung_cach", "人")])], "凶", "得区格者", 53,
          "ảnh 「得凶格者凶」 (OCR 区, rớt chữ 凶 cuối); cùng một cung bị 开门 xung và có 凶格 (sửa L-2b 08/11/2026, như DT-CY-03)"),
    ), "专看开门所冲之星", dot=Q7, dung_than=("人",),
        ket_hop=(("DT-CY-03", "DT-CY-04", KH_CAT_HUNG),),
        cap_nguoc=(("DT-CY-03", "DT-CY-04", "ket_hop", "sửa L-2 08/11/2026 (QU-01 thiên): còn 989 / 1.080 bàn cùng áp → nguoc_cho_sua (chủ yếu do L-2b: một cung có cả cách cát lẫn hung; xét lại ở phiên L-2b); trước sửa: 得 / 凶; 年命, 日干 nhiều cung (" + L2 + "); đo 08/11/2026: chủ yếu do một "
                    "cung có cả cách cát lẫn cách hung (L-2b), lấy một lớp vẫn còn cùng áp; " + L2B + ": lồng vào cung bị xung "
                    "+ 吉格 theo QU-06 mới → còn cùng áp ở cung bị xung có cả cát lẫn hung → ket_hop (nhóm 1, 2)"),
                   ("DT-CY-03", "DT-CY-02", "nguoc", "sửa L-2 08/11/2026 (QU-01 thiên): còn 997 / 1.080 bàn cùng áp → nguoc_cho_sua (chủ yếu do L-2b: một cung có cả cách cát lẫn hung; xét lại ở phiên L-2b); trước sửa: 得 / 不得; 年命, 日干 nhiều cung + hai tiêu chí độc lập (吉格, 不冲); " + L2B + ": DT-CY-03 lồng vào cung bị xung → 0 bàn → nguoc (nhóm 1)")),
        ghi_chu="tên mục theo ảnh 占差遗 (chữ in 遗; có lẽ in sai cho 差遣 = sai phái); 「众人年命之年干日干」: can năm sinh, "
                "ngày sinh người hỏi (V30); 「开门所冲之星」: câu 「被开门冲者得」 xét cung 年干 / 日干 ở cung đối xung 开门 "
                "(tôi tự chọn)"),

    Muc("DT-TY", "占退役", 53, {"官": "mon:开", "日干": "tru:日"}, (
        C("DT-TY-01", [("sinh", "官", "日干")], "主官有眷恋之情，不准退", "主官有券恋之情", 53, "ảnh 眷恋 (OCR 券恋)"),
        C("DT-TY-02", [("khac", "官", "日干")], "准退，惹怒责", "准退惹怒责", 53),
        C("DT-TY-03", [("bi_hoa", "官", "日干")], "准退", "比和者准退", 53),
        C("DT-TY-04", [(H, [("co_cach", "日干", "L4-HC-01"), ("co_cach", "日干", "L4-HC-06")])], "必退",
          "又日干乘青龙逃走", 53, "青龙逃走 = L4-HC-01; 荧入白 = 荧入太白 L4-HC-06; một trong hai"),
        C("DT-TY-05", [(H, [("co_cach", "日干", "L4-HC-05"), ("co_cach", "日干", "L4-HC-02")])], "不可退",
          "虎猬狂不可退", 53, "chú ① cuối trang (lớp chú, không ghi 原注 / 点校者注); ảnh 白入荧、虎猖狂 (OCR 猬); "
          "太白入荧 = L4-HC-05, 白虎猖狂 = L4-HC-02"),
        C("DT-TY-06", [("co_cach", "日干", "L4-HC-03")], "主惊恐，欲退不能", "主惊恐欲退不能", 53,
          "chú ①; 螣蛇夭矫 = L4-HC-03"),
        C("DT-TY-07", [(H, [("co_cach", "日干", "L4-HC-11"), ("co_cach", "日干", "L4-HC-04")])], "必革退",
          "再见凶格与朱雀投江", 53, "chú ①; ảnh 必革退 (OCR 革邀). Anh Dũng duyệt 06/11/2026: 「与」 = hoặc; 凶格 lấy 大格 "
          "(L4-HC-11) theo BTDT §941 「若见大格与朱雀投江，必革」 (大格 là một hung cách, hẹp hơn chữ CQ); 朱雀投江 = L4-HC-04"),
    ), "以开门为官长以日干为退役之人", dot=Q7, dung_than=("日干", "官"),
        ghi_chu="câu DT-TY-05…07 từ chú ① cuối trang 53 (anh Dũng duyệt 06/11/2026; BTDT §941 có cả 3 câu trong chính văn)"),

    Muc("DT-QY", "占迁移吉凶", 53, {"方": "huong", "天乙": "sao_天乙"}, (
        C("DT-QY-01", [("dac_ky", "方"), ("cat_mon", "方"), ("la", "天乙", ("sao:禽",))], "四季皆吉", "再时得天禽四季皆吉", 53),
        C("DT-QY-02", [("dac_ky", "方"), ("cat_mon", "方"), ("la", "天乙", ("sao:辅",)), ("mua", "春夏")], "春夏大利",
          "春夏大利", 53, "「得天辅」 nối tiếp câu trên: vẫn cần 三奇吉门 ở phương (tôi tự chọn)"),
        C("DT-QY-03", [("dac_ky", "方"), ("cat_mon", "方"), ("la", "天乙", ("sao:心",)), ("mua", "秋冬")], "秋冬大利",
          "秋冬大利", 53, "như DT-QY-02"),
        C("DT-QY-04", [("la", "天乙", tuple(f"sao:{s}" for s in "蓬芮冲柱任英"))], "其余星俱不利", "其余星俱不利", 53),
    ), "以九星及九宫分方向", dot=Q7, dung_than=("方",),
        ghi_chu="tên mục theo ảnh 占迁移吉凶 (OCR 占迁移吉); 「此方」 = hướng người dùng nhập (QU-11); 「看何星为天乙定之」: "
                "sao của 天乙 theo V29 chung, mặc định (a) = sao thiên bàn ở cung Trực Sử (anh Dũng chốt 06/11/2026, theo "
                "「即值使，俱仿此」 tr.pdf 57 và BTDT §904; 「值符下临之星为天乙」 tr.pdf 57 chỉ là vai của mục 占放债); "
                "chú ② 「观此则以其人来之时发占，不以六壬之筮时也」 (OCR 六王之兹时): lập bàn theo giờ người đến hỏi"),

    Muc("DT-CH", "占出行谋干", 53, {"日干": "tru:日", "吉门": ("mon:开", "mon:休", "mon:生"),
                                  "人": "tru:日", "年命": "nguoi:年命",
                                  "八门": tuple(f"mon:{m}" for m in "休生伤杜景死惊开")}, (
        C("DT-CH-01", [("ton_tai", "吉门", [("cat_cach", "吉门"), ("sinh", "吉门", "日干")])], "往必大利",
          "有吉门吉格来生日干之宫者", 53, "cùng một cung có 吉门, 吉格 và sinh cung 日干"),
        C("DT-CH-02", [(K, ("ton_tai", "吉门", [("cat_cach", "吉门"), ("sinh", "吉门", "日干")])),
                       ("ton_tai", "吉门", [("cat_cach", "吉门"), ("bi_hoa", "吉门", "日干")])], "亦利",
          "或不得奇门吉格来生而与日干比和者", 53,
          "「不得…来生而与日干比和」: không cung 吉门吉格 nào sinh 日干, mà có cung 吉门吉格 比和 với 日干 (tôi tự chọn; "
          "sách viết 奇门吉格 ở câu này, 吉门吉格 ở câu trên; cung của chính 日干 cũng tính)"),
        C("DT-CH-03", [(K, ("ton_tai", "吉门", [("cat_cach", "吉门"), ("sinh", "吉门", "日干")])),
                       (K, ("ton_tai", "吉门", [("cat_cach", "吉门"), ("bi_hoa", "吉门", "日干")]))], "不利",
          "反此不利", 53),
        C("DT-CH-04", [(K, ("ton_tai", "吉门", [("cat_cach", "吉门"), ("sinh", "吉门", "日干")])),
                       (K, ("ton_tai", "吉门", [("cat_cach", "吉门"), ("bi_hoa", "吉门", "日干")])),
                       ("ton_tai", "八门", [("hung_mon", "八门"), ("hung_cach", "八门"),
                                           (H, [("xung", "八门", "日干"), ("khac", "八门", "日干")])])],
          "主大凶", "再被凶门凶格来冲克日", 53,
          "ảnh 「反此不利。再被凶门凶格来冲克日干，主大凶」 (OCR 主大); 「再」 nối câu DT-CH-03 (反此不利: giữ hai điều kiện của nó); "
          "cùng một cung có cửa xếp hung (L5-SD-01, đọc từ bảng) và 凶格, xung hoặc khắc cung 日干 (「冲克」 tách 冲 / 克, QU-04); sửa sau kiểm toán Gemini SD-1 điểm 13; " + SD1),
        C("DT-CH-05", [(H, [("khong", "日干"), ("mo", "日干")])], "不利", "若临空亡入墓之方", 53,
          "「临空亡入墓之方」: cung 日干 (sách 「看所在何方」 lấy cung 日干 làm phương; tôi tự chọn)"),
        C("DT-CH-06", [(H, [("kich_hinh", "人"), ("mo", "人"), ("khong", "人"), ("kich_hinh", "年命"), ("mo", "年命"), ("khong", "年命")])], "不利", "或日干年命临刑墓空亡方位者",
          53, "「刑」 = 击刑 L3 ở cung (tôi tự chọn, như DT-LJ-04)"),
    ), "以日干落宫为出行谋", dot=Q7, dung_than=("日干",),
        ghi_chu="khóa vai OCR 「谋千」 (ảnh 谋干); 吉门 = 开休生 (QU-06)"),

    Muc("DT-SL", "占出行水陆吉凶", 53, {"休": "mon:休", "景": "mon:景", "伤": "mon:伤", "惊": "mon:惊"}, (
        C("DT-SL-01", [(H, [("thien_can", "休", set("乙丙丁")), ("dia_can", "休", set("乙丙丁"))])], "水路吉",
          "休门落宫合天地二盘有三奇相乘者", 53, "「合天地二盘」: tam kỳ ở thiên hoặc địa can (không xét ám can; tôi tự chọn)"),
        C("DT-SL-02", [("dac_ky", "景")], "旱路吉", "景门有三奇临", 53, "ảnh 旱路 (OCR 早路)"),
        C("DT-SL-03", [(H, [("co_cach", "休", "L4-HC-01"), ("co_cach", "休", "L4-HC-02")])], "主风暴", "行船忌青龙逃走",
          53, "「行船忌…」: xét ở cung 休门 (đường thủy; tôi tự chọn); ảnh 白虎猖狂 (OCR 猬狂)"),
        C("DT-SL-04", [("co_cach", "休", "L4-HC-03")], "主凶灾", "主凶灾", 53, "ảnh 螣蛇夭矫 (OCR 騰蛇天矫)"),
        C("DT-SL-05", [("co_cach", "休", "L4-HC-04")], "主沉溺", "朱雀投江主沉溺", 53),
        C("DT-SL-06", [("cung", "伤", {1})], "为浮为顺", "伤加休上为浮为顺", 53,
          "「伤加休上」: 伤门 thiên bàn ở cung có môn gốc 休 (cung 1; L2 9 môn V4 a)"),
        C("DT-SL-07", [("cung", "休", {3})], "为舟行水底，主沉溺", "休加伤上为舟行水", 53, "休门 ở cung có môn gốc 伤 (cung 3)"),
        C("DT-SL-08", [("co_cach", "景", "L4-HC-05")], "主盗", "忌太白人荧主盗", 53,
          "đường bộ: xét ở cung 景门 (tôi tự chọn); ảnh 太白入荧 (OCR 人荧)"),
        C("DT-SL-09", [("co_cach", "景", "L4-HC-06")], "主火惊", "主火惊", 53),
        C("DT-SL-10", [(H, [("than", "景", "元"), ("sao_o", "景", "蓬")])], "主失盗", "元武天蓬主失盗", 53,
          "「元武、天蓬」: một trong hai ở cung 景门"),
        C("DT-SL-11", [(H, [("khac", "惊", "休"), ("khac", "惊", "伤")])], "恐伤船", "水路忌惊门来克", 53,
          "「惊门来克」: khắc cung 休门 (đường thủy) hoặc 伤门 (thuyền) — tôi tự chọn"),
        C("DT-SL-12", [("cung", "休", {9})], "主泥泞难行", "主泥泞难行", 53, "「休加景」: 休门 ở cung có môn gốc 景 (cung 9)"),
        C("DT-SL-13", [(H, [("mo", "休"), ("mo", "景")])], "主关梁阻隔，行动艰辛", "主关梁阻隔", 53, "「二门入墓」: một trong hai"),
    ), "以休景二门所乘之宫分水早二路", dot=Q7, dung_than=("休", "景"),
        ghi_chu="khóa vai OCR 「水早」 (ảnh 水旱); tên mục theo ảnh 占出行水陆吉凶 (OCR 吉区)",
        uu_tien=(("DT-SL-04", "DT-SL-01", "câu kỵ 「行船忌…螣蛇夭矫，主凶灾」 (đi thuyền kỵ… Đằng xà yêu kiểu thì tai họa, tr.pdf 53); 癸加丁 luôn có 丁 nên luôn kèm 「水路吉」"),),
        cap_nguoc=(("DT-SL-01", "DT-SL-04", "uu_tien", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 吉 / 凶: hai tiêu chí độc lập; không do lớp can; " + L2B + ": DT-SL-04 thắng (nhóm 5)"), ("DT-SL-02", "DT-SL-04", "khong_nguoc", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 吉 / 凶: hai tiêu chí độc lập; không do lớp can; " + L2B + " (anh Dũng duyệt): không ngược nghĩa — 「旱路吉」 nói đường bộ, DT-SL-04 thuộc câu 「行船忌」 (đường thủy) (nhóm 6)"),)),

    Muc("DT-CZ", "占船主善恶", 53, {"船主": "sao_tai:3"}, (
        C("DT-CZ-01", [("la", "船主", ("sao:辅", "sao:禽", "sao:心"))], "为上吉，其船家是好人", "震宫上得辅禽心三星为上", 53),
        C("DT-CZ-02", [("la", "船主", ("sao:冲", "sao:任"))], "为中吉，其船家是好人", "冲任为中吉", 53),
        C("DT-CZ-03", [("la", "船主", ("sao:英", "sao:芮", "sao:柱", "sao:蓬"))], "为大凶，船不可登", "为大凶船不可登", 53),
    ), "以震三宫为船", dot=Q7, dung_than=("船主",), ghi_chu="「天盘上所得之星」: sao thiên bàn ở cung 3"),

    Muc("DT-YD", "占出外预定归期", 54, {"四维": "tu_duy:日"}, (
        C("DT-YD-01", [("co", "四维")], "以本宫地盘之干即回家之日", "以本宫地盘之干即回家之日", 54,
          "mốc: l5_ung_ky L5-UK-08 (địa can ở cung tứ duy trường sinh, tầng ngày); 「出门之日」 = ngày lập bàn (tôi tự chọn)"),
    ), "其法以四维长生决之", dot=Q7, dung_than=("四维",), ghi_chu="四维长生 theo QU-14"),

    Muc("DT-JA", "占出外不知家中安否", 54, {"四维": "tu_duy:日"}, (
        C("DT-JA-01", [("cat_mon", "四维"), ("dac_ky", "四维")], "吉则俱吉", "若得门得奇吉则俱吉", 54,
          "「得门」 = 吉门 (QU-06); 「甲乙日」 = ngày lập bàn"),
        C("DT-JA-02", [(CHT, "「凶则俱凶」: sách không nói thế nào là 凶 (không 得门得奇? 凶门凶格?)")], "凶则俱凶", "凶则俱区",
          54, "ảnh 凶则俱凶 (OCR 俱区)"),
    ), "其法专以四维决之", dot=Q7, dung_than=("四维",), ghi_chu="四维长生 theo QU-14"),

    Muc("DT-WA", "占出外之人安否", 54, {"方": "huong"}, (
        C("DT-WA-01", [(H, [("thien_can", "方", set("乙丙丁")), ("dia_can", "方", set("乙丙丁"))]), ("cat_mon", "方"),
                       ("cat_cach", "方")], "安", "吉格者安", 54, "「上下二盘」: tam kỳ ở thiên hoặc địa can"),
        C("DT-WA-02", [(K, ("va", [(H, [("thien_can", "方", set("乙丙丁")), ("dia_can", "方", set("乙丙丁"))]),
                                   ("cat_mon", "方"), ("cat_cach", "方")]))], "不安", "反此不安", 54),
    ), "先定方向看其方上下二盘", dot=Q7, dung_than=("方",), ghi_chu="「先定方向」: hướng người dùng nhập (QU-11)"),

    Muc("DT-XW", "占行人在外吉凶", 54, {"行人": "nguoi:日干"}, (
        C("DT-XW-01", [("noi", "行人")], "为内为近", "阳遁为内为近", 54, "nội/ngoại theo độn (QU-05); ảnh 巽 (OCR 翼)"),
        C("DT-XW-02", [("ngoai", "行人")], "为外为远", "乾为外为远", 54),
        C("DT-XW-03", [("cung", "行人", {2, 4, 6, 8})], "甚远", "年命落四维者甚远", 54),
        C("DT-XW-04", [("cung", "行人", {2, 8})], "为极远", "者为极远", 54),
        C("DT-XW-05", [("cung", "行人", {1, 3, 7, 9})], "不甚远", "年命落于四正者不甚远", 54),
        C("DT-XW-06", [("suy", "行人", ("休", "废"))], "其人在外必不如意，非困即病", "其人在外必不如意", 54),
        C("DT-XW-07", [(H, [("mo", "行人"), ("khong", "行人")]),
                       ("chua_co_nguon", "「死绝之气」: 死, 绝 CQ chưa có bảng (QU-07)")], "其人必不在", "其人必不在", 54),
        C("DT-XW-08", [("vuong", "行人"), ("cat_cach", "行人")], "在外名利遂心", "在外名利遂心", 54),
    ), "法以行人年命日干决之", dot=Q7, dung_than=("行人",),
        ghi_chu="tên mục theo ảnh 占行人在外吉凶 (OCR 吉区); 年命日干 = nguoi:日干 (V30), như DT-GK"),
]

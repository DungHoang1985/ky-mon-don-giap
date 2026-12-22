"""Mục dụng thần CQ quyển 12 (L5b, tr.pdf 68–70): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CHT, H, HUNG_TG, JUE, K, KH_HAI_PHAN, L2, L2B, Muc, Q12, SD1

DS = [
    # ===================== L5b quyển 12 (tr.pdf 68–70), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-HN", "占婚姻", 68, {"女": "can:乙", "男": "can:庚", "媒": "than:合"}, (
        C("DT-HN-01", [(H, [("tuong_sinh", "女", "男"), ("gia", "女", "男"), ("gia", "男", "女")])], "相生合则成", "相生合则成", 68,
          "「相生合」 = hai cung tương sinh, hoặc 乙 trên 庚 / 庚 trên 乙 cùng cung (天地奇仪相合 L4-CC-27, CQ tr.pdf 36; anh Dũng duyệt "
          "06/11/2026)"),
        C("DT-HN-02", [(H, [("chua_co_nguon", "「刑」: chú ① 「如地盘子卯相刑之类」 = chi hai cung tương hình; CQ chưa có bảng 三刑 của chi"),
                            ("khac", "女", "男"), ("khac", "男", "女")])], "两相刑克则不成", "两相刑克则不成", 68,
          "chú ① ảnh 「如地盘子卯相刑之类」 (OCR 子卵); 「刑克」: một trong các điều (như DT-BZ-04); 克 chiều nào cũng được"),
        C("DT-HN-03", [("sinh", "媒", "女")], "媒向女家", "如六合宫生六乙宫媒向女家", 68, "「天上六合」 = 六合 thiên bàn"),
        C("DT-HN-04", [("sinh", "媒", "男")], "媒向男家", "生六庚宫媒向男家", 68),
        C("DT-HN-05", [("khac", "男", "女")], "女家畏而不嫁", "女家畏而不嫁", 68),
        C("DT-HN-06", [("khac", "女", "男")], "男家嫌而不娶", "男家嫌而不娶", 68),
        C("DT-HN-07", [("kich_hinh", "女")], "主女性凶恶", "宫带击刑主女性凶恶", 68, "「六乙宫带击刑」: cung có 乙 có 击刑 (L3-KH-01)"),
        C("DT-HN-08", [(CHT, "「德合」: CQ không định nghĩa")], "主女性坚贞", "带德合主女性坚贞", 68),
        C("DT-HN-09", [("than_xep", "男", "hung")], "男性暴烈", "六庚宫带凶神男性暴烈", 68,
          "thần thiên bàn ở cung 六庚 xếp hung; " + SD1),
        C("DT-HN-10", [(CHT, "「德合」: CQ không định nghĩa")], "天性温厚", "带德合天性温厚", 68),
        C("DT-HN-11", [("chua_co_nguon", "「庚金入墓」: CQ chưa có bảng mộ của 庚 (như DT-BZ-04, UK-01)")], "刑夫",
          "庚金入墓乘吉格者刑夫", 68, "ảnh 「乘吉格」; BTDT §1089 「庚金入墓而乘凶格者」: theo CQ; vế 吉格 không lập vì cả câu không xét được"),
        C("DT-HN-12", [(H, [("va", [("mo", f"can:乙@{l}"), ("hung_cach", f"can:乙@{l}", ("L4-HC-20",))])
                            for l in ("thiên", "ám", "địa")])], "克妻", "乙奇入墓乘凶格者克妻", 68,
          "cùng một 乙 (mỗi lớp một vị trí) nhập mộ (L3-NM) và cung đó có 凶格 khác 三奇入墓 L4-HC-20 (L4 lập HC-20 khi thiên 乙 "
          "nhập mộ, nên tính cả HC-20 thì 「乘凶格」 luôn đúng với thiên 乙; tôi tự chọn)"),
    ), "以六乙为女六庚为男", dot=Q12, dung_than=("女", "男"),
        ket_hop=(("DT-HN-01", "DT-HN-02", "乙 ở trên 庚 (hợp, 「相生合」) nhưng cung 乙 và cung 庚 khắc nhau (「刑克」); " + KH_HAI_PHAN),),
        cap_nguoc=(("DT-HN-01", "DT-HN-02", "ket_hop", "sửa L-2 08/11/2026 (QU-01 thiên): còn 168 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 成 / 不成; " + L2 + "; " + L2B + ": 合 (乙 trên 庚 địa) + 克 (hai cung thiên) → ket_hop (nhóm 7)"),),
        ghi_chu="乙, 庚 thiên bàn (QU-01, sửa L-2 08/11/2026); 「取甲以乙妹娶庚之义」: 乙庚 vốn là cặp hợp nên 「合」 chỉ xét 乙 / 庚 cùng cung trên dưới"),

    Muc("DT-NC", "占纳宠", 68, {"妻": "can:乙", "妾": "can:丁", "夫": "can:庚"}, (
        C("DT-NC-01", [(H, [("sinh", "妻", "夫"), ("sinh", "妾", "夫")])], "其女必肯嫁", "其女必肯嫁", 68,
          "「乙、丁之落宫」: chủ ngữ kép = một trong hai (anh Dũng duyệt 06/11/2026, như 「二门」 DT-ZC; giữ lại ở L-2b 08/11/2026: "
          "đọc 「cả hai」 thì câu không bao giờ áp, vì trên Phi Bàn thiên 乙, 丁 cách 庚 cố định nên không bao giờ cùng sinh hay "
          "cùng khắc 庚, đo 1.080 / 1.080 bàn)"),
        C("DT-NC-02", [(H, [("khac", "妻", "夫"), ("khac", "妾", "夫")])], "不肯嫁", "乙丁落宫克庚之落宫不肯嫁", 68),
        C("DT-NC-03", [("bi_hoa", "妻", "妾")], "主妻妾和协", "主妻妾和协", 68),
        C("DT-NC-04", [("khac", "妻", "妾")], "主妻不容妾", "主妻不容妾", 68),
        C("DT-NC-05", [("khac", "妾", "妻")], "主妾欲欺妻", "主妾欲欺妻", 68),
        C("DT-NC-06", [(H, [("khong", "妻"), ("khong", "妾"), ("mo", "妻"), ("mo", "妾"), JUE])], "主不能成，成亦不利",
          "主不能成成亦不利", 68, "ảnh 入 (OCR 人); 「空陷」 = 空亡 (tôi tự chọn); một trong các điều; 「绝」 chưa có bảng"),
        C("DT-NC-07", [("sinh", "夫", "妾")], "主徒劳不成", "之落宫生丁奇之宫主徒劳不成", 68, "ảnh 庚 (OCR 康)"),
    ), "以乙奇为妻丁奇为妾太白庚金为夫", dot=Q12, dung_than=("妾",), ghi_chu="乙, 丁, 庚 thiên bàn (QU-01, sửa L-2 08/11/2026)",
        ket_hop=(("DT-NC-01", "DT-NC-02", "cung 乙 và cung 丁 một sinh một khắc cung 庚 (trên Phi Bàn 乙, 丁 không bao giờ cùng sinh / "
                                          "cùng khắc 庚); " + KH_HAI_PHAN),),
        cap_nguoc=(("DT-NC-01", "DT-NC-02", "ket_hop", "sửa L-2 08/11/2026 (QU-01 thiên): còn 120 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 肯 / 不肯; " + L2 + "; " + L2B + ": 乙 sinh 庚, 丁 khắc 庚 (hoặc ngược lại) → ket_hop (nhóm 7; anh Dũng duyệt giữ 「một trong hai」 sau khi biết đọc 「cả hai」 làm câu chết)"),)),

    Muc("DT-MN", "占买奴婢", 68, {"买主": "值符", "奴": "sao:芮", "蓬地": "sao_dia:蓬"}, (
        C("DT-MN-01", [("sinh", "奴", "买主")], "主奴益主", "主奴益主", 68),
        C("DT-MN-02", [("bi_hoa", "奴", "买主")], "不逊", "相比和者不逊", 68),
        C("DT-MN-03", [("khac", "奴", "买主")], "反逆", "克值符者反逆", 68),
        C("DT-MN-04", [(H, [("than", "奴", {"元"}), ("dong_cung", "奴", "蓬地")])], "偷盗", "乘元武天蓬者偷盗", 68,
          "元武 thiên bàn ở cung 天芮 (chỉ âm độn); 天蓬 thiên bàn không thể cùng cung 天芮 thiên bàn nên 「乘天蓬」 đọc là sao địa bàn "
          "天蓬 (cung 1) ở cung 天芮 (tôi tự chọn)"),
        C("DT-MN-05", [("co_cach", "奴", "L4-HC-01")], "走失", "乘青龙逃走者走失", 68, "青龙逃走 = L4-HC-01"),
        C("DT-MN-06", [("co_cach", "奴", "L4-HC-03")], "病亡", "天矫者病亡", 68, "ảnh 螣蛇夭矫 (OCR 騰蛇天矫) = L4-HC-03"),
        C("DT-MN-07", [(H, [("co_cach", "奴", "L4-HC-05"), ("co_cach", "奴", "L4-HC-02")]), ("khac", "奴", "买主")],
          "定然弑主，大凶", "又克值符落宫定然", 68,
          "ảnh 「乘白荧虎狂者」 = 太白入荧 L4-HC-05 hoặc 白虎猖狂 L4-HC-02 (BTDT §945 「乘白入荧、虎猖狂尅值符落宫者」; CQ tr.pdf 37 "
          "gọi 白虎猖狂 là 虎狂); ảnh 弑 (OCR 斌)"),
        C("DT-MN-08", [(CHT, "「乘玉女守门」: 玉女守门 ở CQ là cách của giờ (L4-CC-21, cả bàn), sách không nói 「乘」 ở cung 天芮 nghĩa là gì")],
          "淫乱污主", "乘玉女守门者", 68, "ảnh 淫乱 (OCR rớt 淫)"),
        C("DT-MN-09", [("co_cach", "奴", "L4-HC-06")], "主懒惰昏庸", "荧人太白者主懒", 68,
          "ảnh 「荧入太白者，主懒惰昏庸」 (OCR 人, 情, rớt 庸) = 荧入太白 L4-HC-06"),
    ), "以值符为买奴婢之人", dot=Q12, dung_than=("奴",),
        ghi_chu="tiêu đề ảnh 占买奴婢 (OCR 奴嫂); 奴婢 = 天芮 thiên bàn; các cách 「乘…」 ở cung 天芮 (co_cach)"),

    Muc("DT-XP", "占选妃", 68, {"差官": "值符", "天子": "tru:岁", "室女": "sao:柱", "命": "nguoi:日干"}, (
        C("DT-XP-01", [("sinh", "差官", "命")], "主差官看中，必选", "为值符所生者主差官看中必选", 68),
        C("DT-XP-02", [("sinh", "差官", "室女")], "亦选", "天柱为值符所生者亦选", 68),
        C("DT-XP-03", [(H, [("khac", "差官", "命"), ("khac", "差官", "室女")])], "不选", "若室女年命日干克所乘之宫", 68,
          "「若室女年命日干克所乘之宫，或天柱落宫为值符所乘之宫来克」: đọc cả hai vế là bị cung 值符 khắc (vế đầu thiếu chữ; BTDT §1002 "
          "cũng rối; tôi tự chọn); lời 「不选」 ở tr.pdf 69"),
    ), "以值符为差官岁干为天子", dot=Q12, dung_than=("室女", "命"),
        ghi_chu="ảnh 「柱星室女」; 「室女年命日干」 = 日干 của người được chọn (V30); 天子 (岁干) không vào câu nào"),

    Muc("DT-XQ", "占选后如何", 69, {"岁": "tru:岁", "命": "nguoi:日干", "室女": "sao:柱", "戊": "can:戊@thiên"}, (
        C("DT-XQ-01", [("sinh", "岁", "命"), ("sinh", "岁", "室女")], "必得主上隆宠", "必得主上隆宠", 69,
          "「来生室女年命日干之宫并天柱之宫」: 并 = cả hai; ảnh 岁干 (OCR 岁千)"),
        C("DT-XQ-02", [("sinh", "戊", "命"), ("sinh", "戊", "室女")], "主后为王妃贵人", "主后为王妃贵人", 69,
          "「甲子戊之宫来生年命日干天柱之宫」: cả hai, song song câu trước có 并 (tôi tự chọn); 甲子戊 thiên bàn (QU-11)"),
        C("DT-XQ-03", [(H, [("khac", "岁", "命"), ("khac", "岁", "室女")])], "主上不喜，仅充下陈", "主上不喜仅充下陈", 69,
          "「克年命、天柱宫」: chủ thể = cung 岁干 (câu trước); một trong hai"),
    ), "宫与室女年命日干之宫合天柱之落宫", dot=Q12, dung_than=("室女", "命")),

    Muc("DT-MF", "占买房产吉凶", 69, {"买主": "值符", "宅": "mon:生", "地": "mon:死"}, (
        C("DT-MF-01", [(H, [("va", [("dac_ky", e), ("cat_cach", e), ("sinh", e, "买主")]) for e in ("宅", "地")])],
          "主买后发达", "来生值符宫者主买后发达", 69, "「生死二门乘三奇吉格来生值符宫」: một trong hai môn, đủ cả ba ở cung của chính nó"),
        C("DT-MF-02", [(H, [("va", [(K, ("cat_cach", e)), ("sinh", e, "买主")]) for e in ("宅", "地")])], "中吉",
          "二门不得吉格来生值符宫者中吉", 69),
        C("DT-MF-03", [(H, [("bi_hoa", e, "买主") for e in ("宅", "地")])], "平安", "比和者平安", 69),
        C("DT-MF-04", [(H, [("va", [("suy", e, ("休", "废")), *HUNG_TG(e), ("khac", e, "买主")]) for e in ("宅", "地")])],
          "主买后破败家财", "主买后破败家财", 69,
          "「二门乘休、废，再逢凶神凶格，来克值符宫」: một trong hai môn (「二门」 như DT-MF-01…03, anh Dũng duyệt 06/11/2026) tự nó "
          "休 / 废 (vượng suy của môn, như DT-DJ-01; trước đây xét cung; sửa sau kiểm toán Gemini SD-1 điểm 12), ở cung nó có 凶神凶格 và khắc cung 值符; " + SD1),
        C("DT-MF-05", [(H, [("sinh", "买主", e) for e in ("宅", "地")])], "主因宅产萧索，不利", "值符生此二门主因宅产萧索不利", 69),
    ), "以值符为买主生门为住宅死门为地主", dot=Q12, dung_than=("宅",),
        ghi_chu="tiêu đề ảnh 占买房产吉凶 (OCR 占买房产吉); 「二门」 = một trong hai môn (anh Dũng duyệt 06/11/2026)"),

    Muc("DT-FM", "占坟墓", 69, {"死门": "mon:死", "死者": "sao_dia_tai:mon:死", "生人": "sao_tai:mon:死"}, (
        C("DT-FM-01", [("dac_ky", "死门"), (H, [("hanh_sinh", "死门", "死者"), ("hanh_sinh", "死者", "死门")]), ("vuong", "死门")],
          "主死者安", "不相克制主死者安", 69,
          "「死门落宫…与地盘之星相生旺相，不相克制」: so hành 死门 với sao địa bàn (sao địa bàn = sao gốc, cùng hành với cung, nên so "
          "cung thì luôn 比和); 旺相 của 死门; 「不相克制」 đã nằm trong 相生 (tôi tự chọn)"),
        C("DT-FM-02", [("hanh_sinh", "死者", "生人"), ("dac_ky", "生人")], "主存亡俱安，吉，后主兴旺", "主存亡俱安吉后主兴旺", 69,
          "so hành hai sao (QU-03)"),
        C("DT-FM-03", [(H, [("hanh_khac", "死门", "死者"), ("hanh_khac", "死者", "死门")])], "主存亡不安", "主存亡不安", 69),
        C("DT-FM-04", [("hanh_khac", "死者", "生人"), (K, ("dac_ky", "死门"))], "主存亡俱凶", "不得奇门护持者主存亡俱凶", 69,
          "「不得奇门」: cung 死门 luôn có môn 死 (không phải 吉门) nên chỉ còn 得奇 thay đổi được (tôi tự chọn)"),
        C("DT-FM-05", [("phan_ngam", "死门")], "迁之吉", "死门返吟者迁之吉", 69),
        C("DT-FM-06", [("khong", "死门")], "主无地气，家败人亡", "主无地气家败人亡", 69),
        C("DT-FM-07", [(CHT, "「吉干」: CQ không định nghĩa; 「何干何神何格」 không nói ở cung nào (吉星 nay theo L5-SD-05, câu vẫn "
                             "kẹt ở 吉干 và cung)")], "得吉干吉星生旺者吉", "得吉干吉星生旺者吉", 69),
        C("DT-FM-08", [(CHT, "「凶干」: CQ không định nghĩa; không nói ở cung nào (凶神 nay theo L5-SD-05, câu vẫn kẹt)")],
          "凶神凶格凶干克制者凶", "凶神凶格凶干克制者凶", 69),
    ), "以死门落宫地盘之星为死者死门天盘之星为生人", dot=Q12, dung_than=("死门",),
        ghi_chu="ảnh 「其法守看死门」; chú ① ảnh 「此大盘之星疑兼上下二盘之星而言」 (BTDT §1008 「此天盘之星，疑上下二盘之星而言」) đặt cuối "
                "câu 吉星 (DT-FM-07, ChuaHoTro); không đổi vai 死者 / 生人 vì câu gán vai đã phân 天盘 / 地盘",
        cap_nguoc=(("DT-FM-05", "DT-FM-04", "khong_nguoc", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 吉 / 凶: hai tiêu chí độc lập; không do lớp can; " + L2B + " (anh Dũng duyệt): không ngược nghĩa — DT-FM-04 nói mộ hiện tại 「存亡俱凶」, DT-FM-05 「死门返吟者，迁之吉」 = dời mộ thì tốt (lời khuyên khi mộ xấu) (nhóm 6)"),)),

    Muc("DT-KW", "占开挖水道", 69, {"开": "mon:开"}, (
        C("DT-KW-01", [("vuong", "开"), ("dac_ky", "开")], "主开挖有益，顺利无害", "主开挖有益顺利无害", 69),
        C("DT-KW-02", [(H, [("phan_ngam", "开"), ("mo", "开")])], "不宜挑挖", "若开门返吟入墓不宜挑挖", 69,
          "「返吟入墓」: một trong hai (như DT-ZC-06; tôi tự chọn)"),
        C("DT-KW-03", [(CHT, "「太白凶格」: sách không nói cách nào (庚 có nhiều hung cách: 太白入荧, 大格, 小格, 刑格…), cũng không nói "
                             "ở cung 开门 hay cả bàn")], "有害", "倘值太白凶格及甲辰", 69, "ảnh 甲辰壬 (OCR 主); BTDT §994 「后必有大害」"),
    ), "占开挖水道以开门主之", dot=Q12, dung_than=("开",)),

    Muc("DT-HS", "占河水消涨", 69, {"休": "mon:休", "蓬": "sao:蓬", "壬": "can:壬@thiên", "蛇": "than:蛇"}, (
        C("DT-HS-01", [("vuong", "休"), ("dac_ky", "休")], "水虽长不至泛滥", "水虽长不至泛滥", 69),
        C("DT-HS-02", [("vuong", "休"), ("co_cach", "休", "L4-HC-15")], "主河水壅泛涨", "而值庚格主河水", 70,
          "「值庚格」 = 年月日时格 L4-HC-15 ở cung 休门 (anh Dũng duyệt 06/11/2026); ảnh 壅 (OCR 雍)"),
        C("DT-HS-03", [("dong_cung", "壬", "蛇")], "主孽龙舞水为害", "龙舞水为害", 70,
          "「再有甲辰壬带螣蛇」: 甲辰壬 thiên bàn cùng cung 螣蛇 thiên bàn (「带」), bất kể cung nào (「再有」 = thêm một dấu hiệu; tôi tự "
          "chọn); ảnh 壬 (OCR 王), 螣 (騰), 孽 (荤)"),
        C("DT-HS-04", [("cung", "休", {2, 5, 8})], "主立消无水", "水被土克主立消无水", 70, "「水被土克」; Trung 5 không có môn"),
        C("DT-HS-05", [(K, ("co_cach", "休", "L4-HC-15")), (K, ("thien_can", "休", {"壬"}))], "水虽旺不出岸", "旺不出岸", 70,
          "「休门不乘庚格与甲辰壬」: cung 休门 không có 年月日时格 và không có thiên 壬 (anh Dũng duyệt 06/11/2026); ảnh 庚 (OCR 康), "
          "虽 (OCR 量)"),
    ), "以天蓬休门决之", dot=Q12, dung_than=("休",), ghi_chu="天蓬 có trong câu gán vai nhưng không vào câu nào"),

    Muc("DT-WG", "占布种五谷", 70, {"门": "mon:开", "星": "sao:心"}, (
        C("DT-WG-01", [(H, [("va", [("vuong", e), ("dac_ky", e)]) for e in ("门", "星")])], "大收", "各门各星乘旺相", 70,
          "「各门各星，乘旺相，带三奇」: môn hoặc sao của loại cây vượng và cung của chính nó 得奇 (anh Dũng duyệt: một trong hai); "
          "ảnh 三奇 (OCR 二奇)"),
        C("DT-WG-02", [(H, [("va", [("vuong", e), (K, ("va", [("dac_ky", e), ("cat_cach", e)]))]) for e in ("门", "星")])],
          "薄收", "得旺相气不得三奇吉格者薄收", 70, "「不得三奇吉格」 = không đủ 得奇 và 吉格 (như DT-YY-01, DT-ZC-03)"),
        C("DT-WG-03", [(H, [("cung_khac", "星"), ("khong", "星"), ("mo", "星")]), ("hung_cach", "星", ("L4-HC-22",))],
          "歉收，不必种", "九星内有被克或值", 70,
          "ảnh 「值凶亡」: đọc 空亡 (BTDT §998 「值空亡」; 「凶亡」 không có ở chỗ nào khác của CQ); 「被克」 = cung khắc sao; 「而得凶格」 "
          "không tính chính 星门入墓 L4-HC-22 (tôi tự chọn); ảnh 歉 (OCR 款), 凶 (区)"),
    ), "以九星所乘之门以类推之", dot=Q12, dung_than=("门", "星"),
        vai_theo_viec=tuple((v, k, y) for v, m, s in (("稻谷", "伤", "冲"), ("黍稷", "杜", "辅"), ("棉花", "杜", "辅"),
                                                      ("高梁", "景", "英"), ("豆", "休", "蓬"), ("荞麦", "死", "芮"),
                                                      ("蒜", "死", "芮"))
                            for k, y in (("门", f"mon:{m}"), ("星", f"sao:{s}"))),
        ghi_chu="mặc định 麦 (开门, 天心: câu đầu); việc 稻谷 → 伤门 天冲; 黍稷 / 棉花 → 杜门 天辅; 高梁 → 景门 天英; 豆 → 休门 天蓬; 荞麦 / "
                "蒜 → 死门 天芮; ảnh 豆田 (OCR rớt 豆), 荞 (OCR 养)"),

    Muc("DT-YU", "占雨", 70, {"禽": "sao:禽", "柱": "sao:柱", "壬": "can:壬@thiên", "心": "sao:心", "任": "sao:任",
                             "蛇地": "than_dia:蛇", "朱地": "than_dia:朱", "虎狂": "cach:L4-HC-02", "龙逃": "cach:L4-HC-01",
                             "白入荧": "cach:L4-HC-05", "荧入白": "cach:L4-HC-06"}, (
        C("DT-YU-01", [("cung_vuong", "禽"), (H, [("cung", "柱", {1, 3, 7}), ("cung", "壬", {1, 3, 7}), ("dia_can", "柱", {"壬"})])],
          "主大雨", "下临甲辰王主大雨", 70,
          "「天柱、甲辰壬游于一、三、七宫，或下临甲辰壬」: một trong hai (anh Dũng duyệt), 「下临」 chủ ngữ 天柱; ảnh 壬 (OCR 王)"),
        C("DT-YU-02", [("cung", "柱", {1, 3, 7}), (H, [("thien_can", "柱", {"癸"}), ("dia_can", "柱", {"癸"})])], "主小雨",
          "下临甲寅癸于一三七宫主小雨", 70, "chủ ngữ 天柱 (câu trước); 「带…，下临…」: một trong hai (tôi tự chọn); ảnh 癸 (OCR 突)"),
        C("DT-YU-03", [("cung", "壬", {3})], "为龙登雷门，主雷雨", "为龙登雷门主雷雨", 70),
        C("DT-YU-04", [("dong_cung", "壬", "蛇地")], "主闪电", "下临地盘腾蛇主闪电", 70,
          "chủ ngữ 甲辰壬 (câu trước), bất kể cung (tôi tự chọn); BTDT §1091 「丁临地盘螣蛇」: theo CQ"),
        C("DT-YU-05", [("mon", "壬", {"伤"}), ("dong_cung", "壬", "蛇地")], "为龙雷发蛟，震怪", "为龙雷发蛟震怪", 70,
          "CQ 「乘伤门」; BTDT 「乘凶门」: theo CQ"),
        C("DT-YU-06", [(H, [("khong", "壬"), ("chua_co_nguon", "「墓库」 của 壬: CQ chưa có bảng mộ của can ngoài tam kỳ")])],
          "主阴雾不雨", "落空亡墓库主阴雾不雨", 70, "chủ ngữ 甲辰壬 (câu trước; tôi tự chọn)"),
        C("DT-YU-07", [("mua", "冬"), (H, [("va", [("thien_can", s, {"壬", "癸"}), ("dia_can", s, {"壬", "癸"})])
                                          for s in ("心", "任")] + [("than", s, {"元", "白"}) for s in ("心", "任")])],
          "主水土凝结而为雪", "主水土凝结而为雪", 70,
          "ảnh 「天柱土宿」, đọc 天任 theo BTDT §1091 「天任土宿」 (CQ tr.pdf 203 「天柱金星…天任土星」; anh Dũng duyệt 06/11/2026); "
          "「冬月」 = tháng 亥子丑 (L3-VS-03); 「带壬、癸，下临壬、癸，或乘元武、白虎」: (thiên và địa) hoặc thần thiên bàn; một trong hai sao"),
        C("DT-YU-08", [("mua", "冬"), (H, [("khong", "心"), ("khong", "任"), ("mo", "心"), ("mo", "任")])], "主阴寒", "空亡入墓主阴寒", 70,
          "chủ ngữ và mùa theo câu trước (tôi tự chọn)"),
        C("DT-YU-09", [("co", "虎狂")], "主大风", "白虎猬狂主大风", 70, "ảnh 白虎猖狂 (OCR 猬) = L4-HC-02, bất cứ cung nào"),
        C("DT-YU-10", [("co", "龙逃")], "主风起云散，无雨", "青龙逃走主风起云散无雨", 70, "青龙逃走 = L4-HC-01"),
        C("DT-YU-11", [("co", "白入荧")], "主冰雹", "白人荧主冰", 70, "ảnh 白入荧，主冰雹 (OCR 人, rớt 雹) = L4-HC-05"),
        C("DT-YU-12", [("co", "荧入白")], "主晴", "荧人白主晴", 70, "荧入白 = L4-HC-06"),
        C("DT-YU-13", [(H, [("va", [("cung", "柱", {3, 7}), (K, ("thien_can", "柱", {"壬", "癸"}))]),
                            ("va", [(K, ("dia_can", "柱", {"壬", "癸"})), ("dong_cung", "柱", "蛇地")])])],
          "主现虹霓，不雨", "主现虹霓不雨", 70, "CQ 「三、七宫」; BTDT 「一、三、七宫」: theo CQ; 「见螣蛇」 ở cung 下临 = địa bàn"),
        C("DT-YU-14", [(H, [("dong_cung", "柱", "朱地"), ("khong", "柱")])], "主久旱不雨，强求反有火灾", "主久早不雨强求反有火灾", 70,
          "chủ ngữ 天柱 (câu trước); ảnh 旱 (OCR 早); 朱雀 địa bàn chỉ có ở dương độn"),
    ), "以天禽为司命之主天柱为雨师", dot=Q12, dung_than=("柱", "壬"),
        ghi_chu="tiêu đề 「占雨」 có trên ảnh tr.pdf 70, OCR bỏ sót (kế hoạch ghi 12 mục); 天冲, 天辅, 天蓬 trong câu gán vai không vào câu "
                "nào; 甲辰壬 thiên bàn (QU-11)"),

    Muc("DT-XE", "占雪", 70, {"心": "sao:心", "柱": "sao:柱"}, (
        C("DT-XE-01", [(H, [("va", [("cung", "心", {7}), ("thien_can", "心", {"壬", "癸"})]),
                            ("va", [("cung", "柱", {6}), ("thien_can", "柱", {"壬", "癸"})])])], "皆主雪", "皆主雪", 70,
          "「乘壬癸二干」 = thiên can ở cung sao (tôi tự chọn); mốc: 「各以落宫所得之干①以定其期」, chú ① 「地盘宫中干」 → l5_ung_ky L5-UK-08"),
    ), "以乾兑二宫为主", dot=Q12, dung_than=("心", "柱")),

    Muc("DT-LY", "占立窑", 70, {"景": "mon:景", "命": "nguoi:日干"}, (
        C("DT-LY-01", [("vuong", "景"), ("dac_ky", "景"), ("cat_cach", "景"), ("sinh", "景", "命")], "吉", "得三奇吉格来生年命日干者吉",
          70),
        C("DT-LY-02", [*HUNG_TG("景"), ("khac", "景", "命")], "凶", "若带区神区格克年命日干者", 70,
          "ảnh 凶 (OCR 区); 「若带凶神凶格克年命日干」: ở cung 景门 như DT-LY-01; " + SD1),
        C("DT-LY-03", [(H, [("co_cach", "景", "L4-HC-04"), ("co_cach", "景", "L4-HC-03")])], "大凶", "乘雀投江蛇天矫者大区", 70,
          "朱雀投江 = L4-HC-04, 螣蛇夭矫 = L4-HC-03, ở cung 景门; ảnh 凶 (OCR 区)"),
    ), "法以景门主之", dot=Q12, dung_than=("景",),
        uu_tien=(("DT-LY-03", "DT-LY-01", "bậc nặng nhất đứng cuối mục 「…者吉…者凶…乘雀投江、蛇夭矫者大凶」 (tr.pdf 70)"),),
        cap_nguoc=(("DT-LY-01", "DT-LY-03", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 10 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 吉 / 大凶; yếu tố can nhiều cung + hai tiêu chí độc lập; " + L2B + ": DT-LY-03 thắng (nhóm 5)"),)),
]

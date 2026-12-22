"""Mục dụng thần CQ quyển 11 (L5b, tr.pdf 66–67): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CHT, H, K, KH_CAT_HUNG, L2B, Muc, Q11, SD1

DS = [
    # ===================== L5b quyển 11 (tr.pdf 66–67), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-BN", "占避难", 66, {"杜": "mon:杜", "日干": "tru:日"}, (
        C("DT-BN-01", [("co", "杜")], "即于其方避之", "即于其方避之", 66, "phương = cung 杜门"),
        C("DT-BN-02", [("thien_can", "杜", {"戊"})], "为贵人潜避", "为贵人潜避", 66,
          "「所乘之干」: thiên can ở cung 杜门 (tôi tự chọn)"),
        C("DT-BN-03", [("dac_ky", "杜")], "去无阻隔，大吉", "则去无阻隔大吉", 66, "「乘三奇」 = 得奇 (QU-06, như DT-WV-01)"),
        C("DT-BN-04", [("thien_can", "杜", {"庚"})], "须抱木而行，方免凶灾", "须抱木而行", 66,
          "ảnh 「方免凶灾」 (OCR 方免灾, rớt 凶)"),
        C("DT-BN-05", [("thien_can", "杜", {"辛"})], "为天狱，必不能逃", "辛为天狱", 66),
        C("DT-BN-06", [("thien_can", "杜", {"壬"})], "为地牢，必不能逃", "为地牢必不能逃", 66, "ảnh 壬 (OCR 王)"),
        C("DT-BN-07", [("dia_can", "杜", {"癸"}), ("cung", "杜", {1, 2})], "为天网格，可用三四尺木压之而逃",
          "可用三四尺木压之而逃", 66, "CQ 「在坎坤二宫」; BTDT §935 「在坎艮二宫」 (艮 lại có ở câu 艮离): theo CQ"),
        C("DT-BN-08", [("dia_can", "杜", {"癸"}), ("cung", "杜", {6, 7})], "可匍匐而过之", "可匍匐而过之", 66),
        C("DT-BN-09", [("dia_can", "杜", {"癸"}), ("cung", "杜", {8, 9})], "网高八九尺，可挺身而行", "网高八九尺", 66,
          "ảnh 艮 (OCR 良)"),
        C("DT-BN-10", [("dia_can", "杜", {"癸"}), ("cung", "杜", {3, 4})], "天网盈门，不能逃", "天网盈门", 66,
          "「若同震、巽二宫」: 杜门 cùng 癸 ở 震巽 (BTDT §935 「若杜门同癸、震、巽二宫」); ảnh 巽 (OCR 翼)"),
        C("DT-BN-11", [("cung", "杜", {6, 7})], "木被金克，虽逃去，后亦拿获", "后亦拿获", 66,
          "「若同乾、兑二宫，木被金克」: 杜门 (Mộc) ở cung Kim, không cần 癸 (BTDT §935 「若杜门临干兑二宫」)"),
    ), "其法专以杜门决之", dot=Q11, dung_than=("杜",),
        giai_cuu=(("L5-GC-05", "日干", (("ton_tai", "日干", [("dac_ky", "日干"), ("cat_cach", "日干")]),),
                   ("DT-BN-05", "DT-BN-06", "DT-BN-10", "DT-BN-11"), "若有三奇吉格落日干之宫者，可救"),),
        ghi_chu="「若杜门落地盘癸，为天网格」: địa can 癸 ở cung 杜门 (sách định nghĩa ngay ở câu); GC-05: cùng một cung của 日干 "
                "得奇 và có 吉格 → ghi chú 「可救」 vào 4 câu không thoát / bị bắt (tôi tự chọn); 日干 theo V30",
        cap_nguoc=(("DT-BN-03", "DT-BN-04", "khong_nguoc", "anh Dũng duyệt 08/11/2026 không ngược nghĩa; 大吉 / 方免凶灾: 杜门 得奇 và thiên can 庚 cùng lúc; 「方免凶灾」 có lẽ không ngược 「大吉」"),)),

    Muc("DT-QZ", "占雀噪", 66, {"朱": "than:朱", "景": "mon:景", "雀门": "mon_tai:than:朱", "雀奇": "ky_tai:than:朱"}, (
        C("DT-QZ-01", [("mon", "朱", "开"), ("dac_ky", "朱")], "主有亲朋至，或行人远归，或主酒食", "主有亲朋至", 66,
          "chú ① 「此皆以开门决之、人盘断人事，此举一隅也」 (nêu một góc; môn khác suy tương tự, không lập câu)"),
        C("DT-QZ-02", [("mon", "朱", "休"), ("dac_ky", "朱")], "主有喜事、喜信及婚姻之事", "喜信及婚姻之事", 66,
          "chú ② 「休即喜也」"),
        C("DT-QZ-03", [("mon", "朱", "生"), ("dac_ky", "朱")], "主得田产财物、猪畜之事", "猪畜之事", 66,
          "chú ③ 「俱切生门断法」"),
        C("DT-QZ-04", [("co", "朱"), (H, [(K, ("va", [("dac_ky", "朱"), ("cat_mon", "朱")])), ("buc", "雀门"), ("mo", "雀奇")])],
          "俱主无所关系", "俱主无所关系", 66,
          "「不得三奇门」: cung 朱雀 không đủ 得奇 và 吉门 (开休生, ba môn của câu trên; tôi tự chọn); 「门迫」 = môn ở cung 朱雀 "
          "迫 (L3-BC-01); 「奇墓」 = tam kỳ ở cung đó nhập mộ (L3-NM)"),
        C("DT-QZ-05", [("cat_cach", "景")], "有喜信", "临吉格则", 66, "「再看景门」: cung 景门 (tôi tự chọn)"),
        C("DT-QZ-06", [("hung_cach", "景")], "有凶信或小恼", "则有区信或小恼", 66, "ảnh 凶格, 凶信 (OCR 区)"),
    ), "以朱雀为主看朱雀所临何奇", dot=Q11, dung_than=("朱",),
        ghi_chu="朱雀 thiên bàn (QU-02): âm độn không có 朱雀 (dùng 元武) → câu có 朱雀 thiếu"),

    Muc("DT-QN", "占禽鸟怪鸣", 66, {"禽": "sao:禽"}, (
        C("DT-QN-01", [("cat_cach", "禽")], "吉", "得吉格者吉", 66, "BTDT §931 「得奇门吉格者吉」: theo CQ (吉格)"),
        C("DT-QN-02", [("hung_cach", "禽")], "凶", "区格者区", 66, "ảnh 凶 (OCR 区)"),
    ), "其法专看天禽星落宫", dot=Q11, dung_than=("禽",),
        ghi_chu="「下临地盘之宫是何干以论之」, 「各以八门配之，吉凶自验」: không có lời đoán từng can / môn → không lập câu (QU-12)",
        ket_hop=(("DT-QN-01", "DT-QN-02", KH_CAT_HUNG),),
        cap_nguoc=(("DT-QN-01", "DT-QN-02", "ket_hop", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ phương án L-2b; 吉 / 凶: một cung có cả cách cát lẫn cách hung (L-2b); " + L2B + ": 吉格 theo QU-06 mới, phần còn lại → ket_hop (nhóm 2)"),)),

    Muc("DT-HG", "占何怪", 66, {"蛇": "than:蛇"}, (
        *[C(f"DT-HG-01-{p}", [("cung", "蛇", {p})], loi, k, tr, gc) for p, loi, k, tr, gc in (
            (1, "为水怪、神怪", "为水怪神怪", 66, ""),
            (8, "石怪、山精", "石怪山精", 66, "ảnh 艮 (OCR 良)"),
            (3, "木怪、狐狸", "木怪狐狸", 66, ""),
            (4, "花妖、龙蛇", "花妖龙蛇", 66, "ảnh 巽 (OCR 翼)"),
            (9, "火怪、鸟怪、人怪、龟鳖", "火怪鸟怪人怪", 66, ""),
            (2, "老妇、老羊怪及房屋、釜、灶怪", "老羊怪及房屋", 67, ""),
            (7, "飞禽、羊怪、金银埋久作怪", "在兑飞禽", 67, "ảnh 埋 (OCR 理)"),
            (6, "猪、羊、犬骨及铜铁器皿作怪", "在乾猪", 67, "ảnh 器皿 (OCR 器血)"))],
        C("DT-HG-02", [(K, ("ky_mon_cat_cach", "蛇")), ("hung_cach", "蛇")], "必致死亡、孝服、官司之凶", "必致死亡孝服", 67),
        C("DT-HG-03", [("khong", "蛇")], "无碍", "落空无碍", 67),
    ), "及所乘星门以决之", dot=Q11, dung_than=("蛇",),
        ghi_chu="ảnh 「其法专看螣蛇」 (OCR rớt 螣, 「腾蛇」); bảng tượng 8 cung theo cung 螣蛇 thiên bàn (QU-02); 「及所乘星门」: "
                "không có lời đoán riêng → không lập câu; Trung 5 sách không nói"),

    Muc("DT-MM", "占梦吉凶", 67, {"蛇": "than:蛇", "蛇门": "mon_tai:than:蛇", "蛇仪": "can_tai:than:蛇"}, (
        C("DT-MM-01", [("cat_mon", "蛇"), ("cat_cach", "蛇")], "吉", "合吉门吉格者吉", 67, "吉门 = 开休生 (QU-06)"),
        C("DT-MM-02", [("hung_mon", "蛇"), ("hung_cach", "蛇")], "凶", "凶门凶格者", 67,
          "凶门 (L5-SD-01), 凶格 ở cung 螣蛇, như DT-MM-01; " + SD1),
    ), "其法专看腾蛇所乘天盘门仪", dot=Q11, dung_than=("蛇",),
        giai_cuu=(("L5-GC-08", "蛇", ((H, [("mo", "蛇门"), ("mo", "蛇仪")]),), ("DT-MM-02",), "若落地盘入墓则无凶，吉"),),
        ghi_chu="GC-08 「若落地盘入墓则无凶，吉」: môn hoặc thiên can (仪) ở cung 螣蛇 nhập mộ (tôi tự chọn) → ghi chú vào câu 凶 "
                "DT-MM-02; câu đó ChuaHoTro (凶门) nên hiện GC-08 chưa bao giờ hiện. BTDT §929 「若落地盘空亡、墓库者，则无吉凶」: "
                "theo CQ"),

    Muc("DT-CM", "占生男女长命否", 67, {"生时": "tru:时@thiên"}, (
        C("DT-CM-01", [(H, [("sao_o", "生时", "蓬"), ("than", "生时", "元")]), ("cung_suy", "生时", ("休", "废"))],
          "主不能养", "主不能养", 67,
          "「以天蓬为天贼，元武为偷生，再乘休废无气之时」: cung can giờ (thiên bàn) có 天蓬 hoặc 元武, và cung đó 休 / 废 (「乘…之气」 "
          "= cung, như DT-YY-01; tôi tự chọn); dương độn không có 元武"),
        C("DT-CM-02", [("ky_mon_cat_cach", "生时"), ("than_xep", "生时", "cat"), ("cung_vuong", "生时")], "主长命富贵",
          "主长命富贵", 67, "「若带奇门吉格、吉神，再乘旺相之气」: ở cung can giờ thiên bàn; 「乘…之气」 = cung, như DT-CM-01; " + SD1),
    ), "以所生时干天盘所落之宫", dot=Q11, dung_than=("生时",),
        ghi_chu="「所生时干」 = can giờ của bàn: bàn phải lập theo giờ sinh (tôi tự chọn; không thêm đầu vào)"),
]

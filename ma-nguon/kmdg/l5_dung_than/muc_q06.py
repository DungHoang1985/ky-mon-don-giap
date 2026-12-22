"""Mục dụng thần CQ quyển 6 (L5b, tr.pdf 46–51): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CAN_XR, CHT, H, K, Muc, Q6, SAO_XR, SD1, THAN_JD, ZF

DS = [
    # ===================== L5b quyển 6 (tr.pdf 46–51), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-GO", "占攻城", 46, {"攻": "can:庚@thiên", "守": "sao:禽", "地禽": "sao_dia:禽"}, (
        C("DT-GO-01", [("vuong", "攻"), ("mon", "攻", "开"), ("cung", "攻", {5})], "城必破", "得开门加中五宫城必破", 46,
          "「加中五宫」: thiên 庚 ở cung 5 (Phi Bàn 9 môn, Trung 5 không ký; chú ② 「可见中五亦有门行到，此不寄之验」)"),
        C("DT-GO-02", [("cung_vuong", "地禽"), ("cat_mon", "地禽")], "其守将不可擒", "其守将不可擒", 46,
          "地盘天禽 luôn ở cung 5; 「所乘之宫，得旺相」 = cung vượng (tôi tự chọn); 吉门 = 开休生 (QU-06)"),
        C("DT-GO-03", [(K, ("va", [("cung_vuong", "地禽"), ("cat_mon", "地禽")]))], "反此必死", "反此必死", 46),
    ), "以六庚为攻者以天禽星为守者", dot=Q6, dung_than=("攻", "守"),
        ghi_chu="chú ① 「原注云：庚者兵众，禽者中心众攻之，故受攻」; 六庚 lấy thiên bàn như DT-ZL, DT-SB"),

    Muc("DT-SC", "占守城", 46, {"守": "sao:禽", "攻": ("sao:蓬", "can:庚@thiên")}, (
        C("DT-SC-01", [("mon", "守", "休生开景"), ("cung_vuong", "守"), ("dong_cung", "守", "can:丙")], "其城不破",
          "其城不破", 46, "ảnh 「天禽宫得休、生、开、景，又旺相，有六丙」 (OCR 文旺相, 六内); 「天禽宫…旺相」 = cung vượng; "
          "六丙 ở cung, thiên bàn (QU-01, sửa L-2 08/11/2026)"),
        C("DT-SC-02", [(K, ("cung_vuong", "守")), (K, ("cat_mon", "守")),
                       (H, [("cung", "sao:蓬", {5}), ("cung", "can:庚@thiên", {5})])], "断不能守", "断不能守", 46,
          "「再犯天蓬、六庚入中宫」: một trong hai vào cung 5 (tôi tự chọn); 吉门 = 开休生 (QU-06)"),
    ), "以天禽星为守者天蓬", dot=Q6, dung_than=("守",)),

    Muc("DT-LJ", "占贼临境城可守否", 46, {"客": "值符", "主": "值使"}, (
        C("DT-LJ-01", [("khac", "客", "主"), (H, [("thien_can", "主", {"庚"}), ("than", "主", "元")])], "此城当弃",
          "此城当弃", 46, "「时支又乘六庚、元武」: một trong hai (tôi tự chọn, như DT-ZL-03)"),
        C("DT-LJ-02", [("cung_khac", "主")], "此城亦不可居，速宜退避", "此城亦不可居", 46, "「值使宫自被下克」: cung khắc môn Trực Sử"),
        C("DT-LJ-03", [(H, [("tuong_sinh", "客", "主"), ("bi_hoa", "客", "主")])], "敌人虽来，不能取胜，守之无妨",
          "守之无妨", 46, "「值符宫相生相比」: với cung Trực Sử (tôi tự chọn)"),
        C("DT-LJ-04", [("kich_hinh", "客")], "敌人虽来，不能取胜，守之无妨", "或值符自受刑", 46,
          "「受刑」 = 击刑 L3 ở cung Trực Phù (tôi tự chọn)"),
    ), "以时干为客时支为主", dot=Q6, chu_khach=("主", "客"), dung_than=("客", "主"),
        ta_sach=("主", "CQ tr.pdf 27 [in 12] 「或以贼所侵城郭为主」; tr.pdf 46 [in 31] 「以时干为客，时支为主」 (ta giữ thành)"),
        ghi_chu="chú ③ 「即符使之宫」: 时干 = cung Trực Phù, 时支 = cung Trực Sử (QU-08); phía ta = 主 khóa theo sách "
                "(anh Dũng chốt 16/11/2026, GC-03-b: Tĩnh / chịu tác động = Chủ)"),

    Muc("DT-ZF", "占贼来否", 47, {}, (
        C("DT-ZF-01", [(CHT, ZF)], "贼来猖狂", "星门克宫贼来", 47, "ảnh 猖狂 (OCR 猬狂)"),
        C("DT-ZF-02", [(CHT, ZF)], "贼虽来，而我可以计胜", "以计胜", 47),
        C("DT-ZF-03", [(CHT, ZF)], "仅防有失", "仅防有失", 47),
        C("DT-ZF-04", [(CHT, ZF)], "贼虽见而无害", "贼虽见而无害", 47),
        C("DT-ZF-05", [(CHT, "「上下诸星比和，干支相生」: sách không nói xét cung nào")], "主不进不退，恐贼暗来，宜埋伏待之",
          "宜埋伏待之", 47),
    ), "此时天上奇仪星门克宫", dot=Q6,
        ghi_chu="loại phần 「又法：以月将加正时，寻天罡所在孟仲季」 và bảng 临孟/临仲/临季 (ảnh có hàng 罢不罢, OCR rớt): "
                "phép Lục Nhâm, không dựa trên bàn Kỳ Môn (kế hoạch mục 2f)"),

    Muc("DT-CJ", "占朝觐引见", 49, {"休": "mon:休", "天子": "tru:年", "引见人": "nguoi:日干"}, (
        C("DT-CJ-01", [("sinh", "天子", "引见人"), ("dac_ky", "引见人")], "元吉", "再有三奇相扶者元吉", 49,
          "「三奇相扶」: cung 年命日干 có tam kỳ (tôi tự chọn)"),
        C("DT-CJ-02", [("dac_ky", "休")], "主引见天子必喜而得宠", "主引见天子必喜", 49,
          "「得奇仪相乘」 = 得奇 (mọi cung đều có nghi; tôi tự chọn)"),
        C("DT-CJ-03", [(K, ("sinh", "天子", "引见人")), (K, ("khac", "天子", "引见人")), (K, ("khac", "引见人", "天子")),
                       ("dac_ky", "休"), ("sinh", "休", "引见人")], "亦吉", "而休门得奇来生", 49),
        C("DT-CJ-04", [("khac", "天子", "引见人"), (H, [("khong", "引见人"), ("mo", "引见人"), ("suy", "引见人", ("废",))]),
                       (K, ("dac_ky", "休")), (K, ("cat_cach", "休"))], "不利", "再入空亡墓废", 49,
          "「再入空亡墓废」: của 年命日干; 「休门不得奇仪吉格」: không 得奇 và không 吉格 (tôi tự chọn)"),
    ), "以休门岁干年命日干之落宫决之", dot=Q6, dung_than=("休", "引见人"),
        ghi_chu="岁干 = can năm (QU-08); 年命日干 theo V30"),

    Muc("DT-JD", "占降调", 49, {"门": "mon:开", "太岁": "tru:年", "值符": "值符", "月干": "tru:月"}, (
        C("DT-JD-01", [("cung_khac", "mon:开")], "文官降调", "开门受克文官降调", 49, "「受克」: cung khắc môn (như 受制, DT-YG-06)"),
        C("DT-JD-02", [("cung_khac", "mon:杜")], "武官降调", "武官降调", 49, "ảnh 杜门 (OCR 柱门)"),
        C("DT-JD-03", [("phan_ngam", "门")], "主调任", "返吟主调任", 49),
        C("DT-JD-04", [("khong", "门")], "必革职", "空亡必革职", 49),
        C("DT-JD-05", [("mo", "门")], "不惟降罢，仍招罪戾", "仍招罪", 49, "ảnh 「入墓不惟降罢，仍招罪戾」 (OCR 人墓, 降黑, 罪庆)"),
        C("DT-JD-06", [("khac", "太岁", "门")], "天子不喜", "太岁来克天子不喜", 49,
          "bên bị khắc: môn (官星) của các câu trên (tôi tự chọn; sách không nói)"),
        C("DT-JD-07", [("khac", "值符", "门")], "上司参劾", "值符来克上司参劾", 49, "bên bị khắc: môn (tôi tự chọn)"),
        C("DT-JD-08", [("khac", "月干", "门")], "部臣奏参", "月干来克部臣奏", 49, "bên bị khắc: môn (tôi tự chọn)"),
        *[C(f"DT-JD-09-{t}", [("than", "门", t)], v, k, 49, "「如见…」: thần thiên bàn ở cung môn") for t, v, k in THAN_JD],
    ), "开门受克文官降调", dot=Q6, vai_theo_viec=(("武官", "门", "mon:杜"),), dung_than=("门",),
        giai_cuu=(("L5-GC-06", "门",
                   ((H, [("va", [("cung_vuong", "门"), ("cung_tuong_sinh", "门")]),
                         ("va", [("dac_ky", "门"), ("cat_cach", "门")])]),),
                   ("DT-JD-07", "DT-JD-08"), "若开杜二门，乘旺相相生之宫，或得三奇吉格，虽参不妨"),),
        ghi_chu="ảnh tr.pdf 49 (500 dpi) 「螣蛇罣误」 (螣 bộ 月; OCR 腾蛇里误); GC-06: 「乘旺相相生之宫」 = cung vượng và cung–môn tương sinh (tôi tự chọn); "
                "「虽参不妨」 gắn vào 2 câu 参 (DT-JD-07, 08)"),

    Muc("DT-DJ", "占大计吉凶", 49, {"吏部": "值符", "官星": "mon:开"}, (
        C("DT-DJ-01", [("khac", "吏部", "官星"),
                       (H, [("suy", "官星", ("休", "囚")), ("chua_co_nguon", "「没」: CQ chưa có bảng (QU-07)")]),
                       (K, ("sao_xep", "官星", "cat")), (K, ("cat_cach", "官星"))], "主拿问", "主拿问", 49,
          "「开门宫受值符宫克制，又休、囚、没及不得吉星吉格」: 开门 休 / 囚 (vượng suy của chính nó, như DT-DJ-02 「旺相」; 没 chưa có "
          "bảng → khi không 休囚 thì câu không xét được) và cung 开门 không có 吉星, không có 吉格 (「不得吉星吉格」 = không có cả hai, "
          "L5-SD-05; sửa sau kiểm toán Gemini SD-1 điểm 10–11: đọc 「không đủ cả hai」 làm câu này cùng áp với DT-DJ-03 「得吉星者降级」); " + SD1),
        C("DT-DJ-02", [("khac", "吏部", "官星"), ("vuong", "官星")], "罢职", "旺相者罢职", 49,
          "「旺相者」: nối câu trước (开门 bị Trực Phù khắc) — tôi tự chọn"),
        C("DT-DJ-03", [("khac", "吏部", "官星"), ("sao_xep", "官星", "cat")], "降级", "得吉星者降级", 49,
          "「得吉星者」: nối câu trước (开门 bị Trực Phù khắc) như DT-DJ-02 — tôi tự chọn; " + SD1),
        C("DT-DJ-04", [(K, ("khac", "吏部", "官星")), ("tuong_sinh", "吏部", "官星")], "无事", "反相生者无事", 49),
    ), "开门为官星开门宫受值符宫克制", dot=Q6, dung_than=("官星",),
        ghi_chu="tên mục theo ảnh 占大计吉凶 (OCR 吉区); ảnh 吏部 (OCR 更部); ảnh 「又休、囚、没」"),

    Muc("DT-XR", "占新任官员贤劣及何处人", 50, {"官星": "mon:开"}, (
        C("DT-XR-01", [("sao_xep", "官星", "cat")], "为好人", "如开门上乘吉星为好人", 50,
          "sao thiên bàn ở cung 开门 xếp cát; " + SD1),
        C("DT-XR-02", [("sao_xep", "官星", "hung")], "为恶人", "凶星为恶", 50, "sao thiên bàn ở cung 开门 xếp hung; " + SD1),
        *[C(f"DT-XR-03-{s}", [("sao_o", "官星", s)], f"天{s}{v}", k, 50, "sao thiên bàn ở cung 开门") for s, v, k in SAO_XR],
        *[C(f"DT-XR-04-{c}", [("thien_can", "官星", {c})], f"{c}{v}", "甲蛮乙海外及东夷", 50,
            "chú ① 「天盘之干」: thiên can ở cung 开门" + ("; không bao giờ có trên Phi Bàn: thiên can không bao giờ là 甲 (Giáp "
                                                    "ẩn dưới nghi), như DT-CR-03-甲; giữ câu theo sách" if c == "甲" else ""))
          for c, v in CAN_XR.items()],
    ), "九星为心性天干为分野", dot=Q6, dung_than=("官星",),
        ghi_chu="ảnh 天柱奸宄 (OCR 奸究; chữ 宄 in mờ); 戊己 chung một lời 「韩魏中州河济」"),

    Muc("DT-GY", "占干谒", 50, {"所见": "mon:休", "往见": "tru:时@thiên", "方": "huong"}, (
        C("DT-GY-01", [("sinh", "所见", "往见"), ("dac_ky", "往见")], "遂意", "而时干又有三奇临之遂意", 50),
        C("DT-GY-02", [(H, [("khac", "所见", "往见"), ("khac", "往见", "所见")]), (K, ("dac_ky", "往见"))],
          "不得见，或不喜悦，所求不遂", "或不喜悦", 50, "「相克制」: một trong hai chiều"),
        C("DT-GY-03", [(H, [("cung_suy", "所见"), ("cung_suy", "往见")])], "即不吉", "有一处休囚即不吉", 50,
          "「彼此二宫旺相，有一处休囚」: vượng suy của cung"),
        C("DT-GY-04", [("mon", "方", "休")], "亦相见也", "若所见之方得休门临之", 50, "「所见之方」: hướng người dùng nhập (QU-11)"),
    ), "干谒专看休门", dot=Q6, dung_than=("所见", "往见"),
        ghi_chu="chú ② 「如天休加震为木宫」, ③ 「天盘时干加地盘水为坎之类」: so hành cung (QU-03); 时干 lấy thiên bàn theo chú ③"),

    Muc("DT-FR", "占访人", 50, {"我": "sao_tai:huong", "他": "sao_dia_tai:huong", "方": "huong", "临干": "can_tai:huong"}, (
        C("DT-FR-01", [("hanh_bi_hoa", "我", "他")], "必见", "天地二盘相比和者必见", 50),
        C("DT-FR-02", [("hanh_bi_hoa", "我", "他"), ("ky_mon_cat_cach", "方"), ("can_hop", "方")], "并有酒食", "并有酒食", 51,
          "「再得」: cộng thêm vào câu 必见"),
        C("DT-FR-03", [(H, [("hanh_khac", "我", "他"), ("hanh_khac", "他", "我")])], "主猜忌，不见", "主猜忌", 51),
        C("DT-FR-04", [(H, [("mo", "我"), ("mo", "临干")])], "彼在家，不肯见", "彼在家不肯见", 51,
          "「临星干」: sao, can thiên bàn ở cung hướng; một trong hai (tôi tự chọn)"),
        C("DT-FR-05", [("khong", "他")], "彼实不在家", "彼实不在家", 51),
    ), "以天盘所往之方为我", dot=Q6, dung_than=("方",),
        ghi_chu="「所往之方」: hướng người dùng nhập (QU-11); 地盘之星 = sao gốc của cung, cùng hành với cung (QU-03)"),

    Muc("DT-RL", "占人来访", 51, {"客": "sao_tai:huong", "主": "sao_dia_tai:huong"}, (
        C("DT-RL-01", [("hanh_sinh", "客", "主"), ("dac_ky", "客"), ("cat_mon", "客")], "为贵客，有益于我，可见",
          "为贵客有益于我", 51, "「得奇门」 = 得奇 và 吉门 ở cung hướng"),
        C("DT-RL-02", [("hanh_khac", "客", "主"), ("hung_mon", "客"), ("hung_cach", "客")], "必损我，不可见", "再遇凶门凶格", 51,
          "「若天盘星克地盘星，再遇凶门凶格」: so hành hai sao; 凶门, 凶格 ở cung hướng (như DT-RL-01); " + SD1),
    ), "以来人所来之方天盘之星为来人", dot=Q6, chu_khach=("主", "客"), dung_than=("客",),
        ta_sach=("主", "CQ tr.pdf 51 [in 36] 「地盘所得之星为主、为我」"),
        ghi_chu="「来人所来之方」: hướng người dùng nhập (QU-11)"),

    Muc("DT-QK", "占请客", 51, {"客": "值符", "主": "天乙", "时干": "tru:时", "日干": "tru:日"}, (
        C("DT-QK-01", [("sinh", "主", "客")], "必来", "天乙所乘之宫来生值符之宫者必来", 51),
        C("DT-QK-02", [("sinh", "时干", "日干")], "亦来", "亦来天盘星生地盘星者", 51, "日干 của người mời (người hỏi), V30"),
        C("DT-QK-03", [(CHT, "「天盘星生地盘星」: sách không nói xét ở cung nào")], "亦来", "天盘星生地盘星者亦来", 51),
        C("DT-QK-04", [(CHT, "「反此」 gồm cả câu DT-QK-03 (không rõ cung)")], "不来", "反此不来", 51),
    ), "以值符为客天乙为主", dot=Q6, chu_khach=("主", "客"), dung_than=("客", "主"),
        ta_sach=("主", "CQ tr.pdf 51 [in 36] 「以值符为客，天乙为主」 (ta mời khách, ta là chủ nhà)"),
        ghi_chu="天乙 theo V29 (mục không có chú gần); phía ta = 主 khóa theo sách (anh Dũng chốt 16/11/2026, GC-03-b)"),

    Muc("DT-RS", "占入山访道", 51, {"访": "sao:芮", "传": "sao:辅"}, (
        C("DT-RS-01", [("ky_mon_cat_cach", "传"), ("sinh", "传", "访")], "必得高人传授", "必得高人", 51),
        C("DT-RS-02", [("bi_hoa", "传", "访")], "空见人，不传道", "空见人不传道", 51,
          "không bao giờ có trên Phi Bàn: 9 sao bay cùng nhau, 天芮 luôn ở cung đứng trước 天辅 2 bước theo Lạc Thư (辅 ở p thì 芮 ở "
          "p−2); 9 cặp cung đó không cặp nào cùng hành (比和) → câu sách không bao giờ xảy ra; giữ câu theo sách"),
        C("DT-RS-03", [(H, [("khac", "传", "访"), ("khac", "访", "传")])], "不见", "相克不见", 51),
        C("DT-RS-04", [("ngay", "阳")], "得僧道传道", "阳日得僧道传道", 51, "can ngày lập bàn dương/âm"),
        C("DT-RS-05", [("ngay", "阴")], "得羽人传道", "阴日得羽人", 51, "can ngày lập bàn dương/âm"),
    ), "以天芮为访道之人", dot=Q6, dung_than=("传",)),

    Muc("DT-FY", "占访友", 51, {"主": "sao_dia_tai:huong", "客": "sao_tai:huong", "方": "huong"}, (
        C("DT-FY-01", [(H, [("hanh_sinh", "主", "客"), ("hanh_sinh", "客", "主"), ("can_hop", "方")]), ("cat_mon", "方")],
          "去必相遇", "去必相遇", 51, "「相生合」: tương sinh hoặc thiên/địa can hợp (tôi tự chọn)"),
        C("DT-FY-02", [("hung_mon", "方"), (H, [("hanh_khac", "主", "客"), ("hanh_khac", "客", "主")])], "则不遇也", "则不遇也",
          51, "「若门凶，上下两盘又相克制」: cửa ở cung hướng xếp hung; sao hai bàn khắc nhau, chiều nào cũng được; " + SD1),
        C("DT-FY-03", [("co_cach", "方", "L4-HC-15")], "亦不遇也", "值此亦不遇也", 51,
          "「庚为年月日时格」 = L4-HC-15; 「值此」 = ở cung hướng (tôi tự chọn)"),
    ), "以所往之方地盘为主", dot=Q6, chu_khach=("主", "客"), dung_than=("方",),
        ta_sach=("客", "CQ tr.pdf 27 [in 12] 「干谒访友之类，是我为客，他为主」; tr.pdf 50 [in 35] 占访人 「以天盘所往之方为我」"),
        ghi_chu="「所往之方」: hướng người dùng nhập (QU-11); 天盘 = sao thiên bàn, 地盘 = sao gốc / hành cung (QU-03)"),
]

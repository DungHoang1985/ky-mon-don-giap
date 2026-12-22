"""Mục dụng thần CQ quyển 8 (L5b, tr.pdf 55–57): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, CHT, H, HUNG_TG, JUE, K, KH_HAI_PHAN, L2B, Muc, Q8, SD1, UT_KHONG

# A3 (anh Dũng chốt phương án A 18/12/2026, bao-cao/nguyen-ly-3-truc/04-diem-can-anh-chon.md): câu chốt của mục 占合伙求财
A3_HH = ("「再以生门之生我、不生我详之，百不失一」 (lại lấy cửa Sinh sinh ta hay không sinh ta mà xét kỹ, trăm lần không sai một): "
         "cung cửa Sinh sinh / không sinh cung 日干 (我). Trước 18/12/2026 không lập câu (không có lời đoán riêng)")
DS = [
    # ===================== L5b quyển 8 (tr.pdf 55–57), chữ theo ảnh 06/11/2026 =====================
    Muc("DT-QM", "占求财谋望", 55, {"体": "cung_tai:mon:生", "门": "mon:生", "星": "sao_tai:mon:生",
                                  "用": ("mon:生", "sao_tai:mon:生")}, (
        C("DT-QM-01", [("hanh_sinh", "用", "体")], "吉", "用生体吉", 55,
          "用 = 生门 hoặc sao thiên bàn cùng cung (một trong hai); 体 = cung 生门 (hành cung); so hành (QU-03)"),
        C("DT-QM-02", [("hanh_sinh", "体", "用")], "则不吉", "体生用则不吉", 55),
        *[C(f"DT-QM-03-{k}", [("vuong", k), ("cung_suy", "体", ("休", "囚", "废")), ("hanh_khac", "体", k)], "不为大吉",
            "体虽克用不为大吉", 55, f"用 = {'生门' if k == '门' else 'sao thiên bàn ở cung 生门'}; 「用旺」 = vượng suy của "
            f"chính nó, 「体衰」 = cung 休囚废 (tôi tự chọn); tách theo từng phần của 用 để 旺 và 克 cùng một yếu tố")
          for k in ("门", "星")],
        *[C(f"DT-QM-04-{k}", [("cung_vuong", "体"), ("suy", k, ("休", "囚", "废")), ("hanh_khac", k, "体")], "亦无大害",
            "用虽克体亦无大害", 55, f"用 = {'生门' if k == '门' else 'sao thiên bàn ở cung 生门'} (như DT-QM-03)")
          for k in ("门", "星")],
        C("DT-QM-05", [("cat_cach", "门"), (K, ("hung_cach", "门")), ("sao_xep", "门", "cat")], "所求如意", "吉格吉星所求如意",
          55, "「看生门所落宫…吉格吉星」: cung 生门 có cách cát, không có cách hung, sao thiên bàn xếp cát; sửa sau kiểm toán Gemini SD-1 điểm 15; " + SD1),
        C("DT-QM-06", [(H, [("va", [("cat_cach", "门"), (K, ("hung_cach", "门")), (K, ("sao_xep", "门", "cat"))]),
                            ("va", [(K, ("va", [("cat_cach", "门"), (K, ("hung_cach", "门"))])), ("sao_xep", "门", "cat")])])],
          "所求仅半", "一有不吉所求仅半", 55,
          "「一有不吉」: đúng một trong hai không tốt ở cung 生门 — 格 tốt = có cách cát, không cách hung; 星 tốt = sao xếp cát (tôi tự "
          "chọn; sửa sau kiểm toán Gemini SD-1 điểm 15); " + SD1),
        C("DT-QM-07", [("cung_suy", "体", ("休", "囚", "废"))], "全无", "休囚废没全无", 55,
          "「大抵看生门所落宫…休、囚、废、没」: cung 生门 休囚废 (tôi tự chọn); 没 chưa có bảng (QU-07)"),
        C("DT-QM-08", [("hung_cach", "门")], "主凶", "犯诸凶格者主凶", 55, "凶格 ở cung 生门 (「上下盘之格局」)"),
    ), "以生门所落之宫为体", dot=Q8, dung_than=("门",),
        ghi_chu="体 = cung 生门; 用 = 生门 và sao thiên bàn cùng cung (「生门及所乘之星」)",
        uu_tien=(("DT-QM-08", "DT-QM-01", "câu tổng kết 「大抵看生门所落宫…犯诸凶格者，主凶」 (nói chung xem cung Sinh môn… phạm các cách hung thì xấu, tr.pdf 55)"),),
        ket_hop=(("DT-QM-01", "DT-QM-02", "生门 sinh 体 nhưng 体 sinh sao (hoặc ngược lại); " + KH_HAI_PHAN),),
        cap_nguoc=(("DT-QM-01", "DT-QM-02", "ket_hop", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 吉 / 不吉: 生门 có hai vị trí (门, 星) nên vừa 用生体 vừa 体生用; " + L2B + ": ket_hop (nhóm 7)"), ("DT-QM-01", "DT-QM-03-星", "khong_nguoc", "anh Dũng duyệt 08/11/2026 không ngược nghĩa; 吉 / 不为大吉: 「不为大吉」 có lẽ không ngược 「吉」"), ("DT-QM-01", "DT-QM-03-门", "khong_nguoc", "anh Dũng duyệt 08/11/2026 không ngược nghĩa; 吉 / 不为大吉: 「不为大吉」 có lẽ không ngược 「吉」"), ("DT-QM-01", "DT-QM-08", "uu_tien", "anh Dũng duyệt 08/11/2026 ngược nghĩa, chờ sửa; 吉 / 主凶: hai tiêu chí độc lập (sinh, 凶格); " + L2B + ": DT-QM-08 thắng (nhóm 5)"),)),

    Muc("DT-QC", "占求财", 55, {"财神": "can:戊@thiên", "财方": "mon:生", "二宫": ("can:戊@thiên", "mon:生")}, (
        C("DT-QC-01", [("noi", "财神"), ("noi", "财方")], "为内为近，又为速", "阳遁为内为近又为速", 55,
          "nội/ngoại theo độn (QU-05); ảnh 坎、艮、震、巽 (OCR 翼)"),
        C("DT-QC-02", [("noi", "财神"), ("noi", "财方"), ("ky_mon_cat_cach", "财神")], "得必多", "得必多", 55,
          "「再得」 nối câu trên; 奇门吉格 xét ở cung 甲子戊 (tôi tự chọn: cung 生门 luôn có 吉门 nên 「得门」 chỉ có nghĩa với "
          "cung 甲子戊; như DT-QC-03, 04)"),
        C("DT-QC-03", [(H, [("va", [("cat_mon", "财神"), (K, ("dac_ky", "财神"))]),
                            ("va", [("dac_ky", "财神"), (K, ("cat_mon", "财神"))])])], "得之不多", "若得门不得奇得奇不得门", 55,
          "得门 = 吉门 (QU-06), xét ở cung 甲子戊"),
        C("DT-QC-04", [(K, ("cat_mon", "财神")), (K, ("dac_ky", "财神")), (K, (H, [("khong", "财神"), ("mo", "财神"), JUE])),
                       (K, ("cung_khac", "财神"))], "得之必少", "门奇俱不得不落空亡墓绝", 55,
          "「不受地盘克制」 = cung không khắc 甲子戊 (受宫克, QU-03); 墓 của can 戊 và 绝: CQ chưa có bảng → câu không bao giờ "
          "áp (chỉ không áp khi 空亡)"),
        C("DT-QC-05", [(H, [("va", [("noi", "财神"), ("ngoai", "财方")]), ("va", [("ngoai", "财神"), ("noi", "财方")])])],
          "得之必迟", "落于一内一外得之必迟", 55),
        C("DT-QC-06", [("ngoai", "财神"), ("ngoai", "财方")], "必千里之财", "二宫俱在外必千里之财", 55),
        C("DT-QC-07", [("ton_tai", "二宫", [(H, [("khong", "二宫"), ("phan_ngam", "二宫"), ("mo", "二宫"), JUE]),
                                             *HUNG_TG("二宫")])], "必不得财，反遭是非", "必不得财反遭是非", 55,
          "「二宫落空亡、返吟、墓绝，再有凶神凶格相并」: một trong hai cung (甲子戊, 生门) có một trong 空亡 / 返吟 / 墓 / 绝 và có "
          "凶神凶格 (「二门」 = một trong hai, như DT-MF; tôi tự chọn); 绝 và mộ của 戊 chưa có bảng → chỉ xét được khi 空亡 / 返吟 / "
          "môn nhập mộ; " + SD1),
    ), "以甲子戊为财神生门为财方", dot=Q8, dung_than=("财神", "财方"),
        ghi_chu="「天盘甲子戊」: lấy thiên bàn (sách ghi rõ)",
        uu_tien=tuple((("DT-QC-07", t, "câu 「再有凶神凶格相并者，必不得财，反遭是非」 (lại thêm hung thần, cách xấu thì ắt không được tiền) "
                                      "là bậc nặng đứng cuối mục, điều kiện thêm chữ 「再」 (CQ tr.pdf 55); như DT-LY-03 (SD-1, 10/12/2026)")
                       for t in ("DT-QC-02", "DT-QC-03", "DT-QC-05"))),
        cap_nguoc=tuple((t, "DT-QC-07", "uu_tien", "SD-1 10/12/2026: DT-QC-07 mở theo L5-SD-05, cùng áp với câu được tiền; 得 / 不得: "
                                                    "DT-QC-07 thắng (L5-QU-15), CQ tr.pdf 55") for t in ("DT-QC-02", "DT-QC-03", "DT-QC-05"))),

    Muc("DT-MY", "占贸易", 55, {"资本": "can:戊@thiên", "利息": "mon:生"}, (
        C("DT-MY-01", [("ky_mon_cat_cach", "利息"), ("sinh", "利息", "资本")], "必获倍利", "来生甲子戊之落宫者", 55),
        C("DT-MY-02", [("bi_hoa", "利息", "资本")], "亦得中利", "二宫比和者亦得中利", 55),
        C("DT-MY-03", [("khac", "利息", "资本"), *HUNG_TG("利息")], "必折本", "再乘凶神凶格者必折", 55,
          "「生门来克甲子戊之落宫，再乘凶神凶格」: 凶神凶格 ở cung 生门; " + SD1),
        C("DT-MY-04", [("sinh", "资本", "利息")], "主加添资本，仍得利息", "主加添资本", 55),
        C("DT-MY-05", [(H, [("mo", "利息"), JUE]), *HUNG_TG("利息")], "必耗尽资本，主大凶", "必耗尽资本", 55,
          "「生门落墓绝之地，再有凶神凶格相乘」: 生门 nhập mộ (L3-NM) hoặc 绝 (chưa có bảng → khi không nhập mộ thì câu không xét "
          "được); 凶神凶格 ở cung 生门; " + SD1),
    ), "以甲子戊为资本生门为利息", dot=Q8, dung_than=("资本", "利息"),
        ghi_chu="甲子戊 lấy thiên bàn như DT-QC (「天盘甲子戊」, tôi tự chọn)"),

    Muc("DT-HH", "占合伙求财", 55, {"我": "tru:日", "伙": "tru:时", "生门": "mon:生"}, (
        C("DT-HH-01", [("ton_tai", "伙", [("ky_mon_cat_cach", "伙"), ("sinh", "伙", "我")])], "则伙有益于我", "则伙有益于我",
          55, "cùng một cung của 时干 (thiên / ám / địa) có 奇门吉格 và sinh cung 日干"),
        C("DT-HH-02", [("ton_tai", "我", [("ky_mon_cat_cach", "我"), ("sinh", "我", "伙")])], "则有益于他", "则有益于他", 55,
          "cùng một cung của 日干 có 奇门吉格 và sinh cung 时干"),
        C("DT-HH-03", [("bi_hoa", "我", "伙")], "主合伙公平，各无猜忌", "主合伙公平", 55),
        C("DT-HH-04", [("ton_tai", "伙", [*HUNG_TG("伙"), ("khac", "伙", "我")])], "不利", "来克日干宫者不利", 55,
          "ảnh 「乘凶神凶格」 (OCR 乘神凶格); cùng một cung của 时干 có 凶神凶格 và khắc cung 日干 (như DT-HH-01); " + SD1),
        C("DT-HH-05", [("sinh", "生门", "我")], "生门之生我", "再以生门之生我", 55, A3_HH),
        C("DT-HH-06", [(K, ("sinh", "生门", "我"))], "生门不生我", "不生我详之", 55,
          A3_HH + "; nhãn mô tả trung tính, không kết luận (anh Dũng chốt B 18/12/2026)"),
    ), "时干落宫为伙计", dot=Q8, dung_than=("我", "伙"),
        ghi_chu="日干 = 年命日干 theo V30; 生门 = nguồn lợi (cửa Sinh), câu DT-HH-05 / 06 (A3)"),

    Muc("DT-KD", "占开店肆", 56, {"开": "mon:开", "日干": "tru:日"}, (
        C("DT-KD-01", [("vuong", "开"), ("ky_mon_cat_cach", "开"), ("sinh", "开", "日干")], "大吉", "来生日干之落宫者大吉", 56,
          "ảnh in 「带奇门奇格」; đọc 奇门吉格 theo BTDT §1071 「带奇门吉格」 (anh Dũng duyệt 06/11/2026; 奇格 CQ không định nghĩa)"),
        C("DT-KD-02", [("bi_hoa", "开", "日干"), (K, (H, [("khac", "开", "日干"), ("khac", "日干", "开")]))], "次吉",
          "相比和不克制者次吉", 56),
        C("DT-KD-03", [(H, [("mo", "开"), ("phan_ngam", "开"), ("khong", "开")])], "不利", "或返吟及落空亡者不利", 56,
          "ảnh in 「开门人墓」 (nghĩa 入墓; BTDT §1071 入墓)"),
        C("DT-KD-04", [*HUNG_TG("开"), (H, [("xung", "开", "日干"), ("khac", "开", "日干")])], "更不利", "更不利", 56,
          "「开门落宫乘凶神凶格，来冲克日干」: 「冲克」 tách 冲 / 克 (QU-04); " + SD1),
    ), "以开门主之", dot=Q8, dung_than=("开", "日干"), ghi_chu="日干 = 年命日干 theo V30"),

    Muc("DT-JY", "占交易", 56, {"我": "tru:日", "他": "tru:时", "经纪": "than:合"}, (
        C("DT-JY-01", [("sinh", "我", "他")], "买主愿受", "日干生时干买主愿受", 56),
        C("DT-JY-02", [("sinh", "他", "我")], "卖主愿意", "卖主愿意", 56),
        C("DT-JY-03", [("khac", "我", "他")], "买主不受", "买主不受", 56),
        C("DT-JY-04", [("khac", "他", "我")], "卖主不卖", "卖主不卖", 56),
        C("DT-JY-05", [("sinh", "经纪", "我")], "经纪人向卖主", "经纪人向卖主", 56,
          "BTDT §1079 ngược lại (「六合生日干，经纪人向买主」); theo sách chủ đạo CQ"),
        C("DT-JY-06", [("sinh", "经纪", "他")], "向买主", "生时干者向买主", 56),
        C("DT-JY-07", [("bi_hoa", "我", "他")], "二家公平交易，主成", "二家公平交易", 56),
        C("DT-JY-08", [(H, [("khong", "我"), ("khong", "他")])], "主交易不成", "主交易不成", 56),
    ), "时干落宫为他六合为经纪", dot=Q8, dung_than=("我", "他"),
        ghi_chu="ảnh 日干 (OCR 日于); 六合 thiên bàn (QU-02); 日干 theo V30",
        uu_tien=(("DT-JY-08", "DT-JY-07", "câu loại trừ đứng cuối mục 「二干有一落空亡者，主交易不成」 (hai can có một can rơi không vong thì giao dịch không thành, tr.pdf 56); " + UT_KHONG),),
        cap_nguoc=(("DT-JY-07", "DT-JY-08", "uu_tien", "sửa L-2 08/11/2026 (QU-01 thiên): còn 272 / 1.080 bàn cùng áp → nguoc_cho_sua; trước sửa: 成 / 不成; 日干, 时干 cả ba lớp; còn cùng áp khi một lớp (比和 với 空亡 là hai tiêu chí); " + L2B + ": DT-JY-08 thắng (nhóm 3)"),)),

    Muc("DT-MH", "占买货", 56, {"人": "tru:日", "货": "tru:时"}, (
        C("DT-MH-01", [("ton_tai", "货", [("cung_vuong", "货"), ("ky_mon_cat_cach", "货")])], "为美货", "为美货", 56,
          "「时干落宫乘旺相气」 = cung vượng (tôi tự chọn, như DT-YY-01); cùng một cung của 时干"),
        C("DT-MH-02", [("ton_tai", "货", [("cung_suy", "货"), (K, ("ky_mon_cat_cach", "货"))])], "为废货", "为废货", 56,
          "「乘休囚之气」: cung 休囚 (như DT-MH-01)"),
        C("DT-MH-03", [("sinh", "货", "人")], "其货不拘美恶，皆有利息", "其货不拘美恶", 56),
        C("DT-MH-04", [(H, [("khac", "货", "人"), ("thoi_can_mo",), JUE, ("khong", "货")])], "不利，不必买", "不利不必买", 56,
          "「乘墓」 = 时干入墓 L3-NM-02 (như DT-BE-06); 「绝」 chưa có bảng → không có 克, 墓, 空亡 thì câu không xét được"),
    ), "以日干落宫为收买货物之人", dot=Q8, dung_than=("货",), ghi_chu="日干 theo V30"),

    Muc("DT-TH", "占脱货可否", 56, {"我": ("值符", "can:戊@thiên"), "值符": "值符", "甲子戊": "can:戊@thiên",
                                  "脱货": "天乙", "经纪": "than:合"}, (
        C("DT-TH-01", [("ky_mon_cat_cach", "脱货"), ("sinh", "脱货", "值符")], "其货可脱", "其货可脱", 56),
        C("DT-TH-02", [("bi_hoa", "脱货", "值符")], "脱亦无碍", "脱亦无碍", 56,
          "「比和者」: cung 天乙 với cung Trực Phù (nối câu trên; tôi tự chọn)"),
        C("DT-TH-03", [(K, ("va", [("ky_mon_cat_cach", "脱货"), ("sinh", "脱货", "值符")])), (K, ("bi_hoa", "脱货", "值符"))],
          "必不可脱，必有失", "反此必不可脱", 56),
        C("DT-TH-04", [("sinh", "经纪", "脱货")], "主经纪与脱货之人相善", "主经纪与脱货之人相善", 56),
        C("DT-TH-05", [("sinh", "经纪", "值符"), ("sinh", "经纪", "甲子戊")], "主经纪与货主同心", "主经纪与货主同心", 56,
          "「生值符与甲子戊之宫」: sinh cả hai cung (như DT-TC-01)"),
        C("DT-TH-06", [(H, [("mo", "经纪"), ("khong", "经纪")])], "必有奸诈骗拐之事，断不可脱", "必有奸诈骗拐之事", 56,
          "ảnh in 「六合人墓」 (nghĩa 入墓); 「空陷」 = 空亡 (BTDT §1067 「落空亡之宫」, tôi tự chọn); 墓 của thần CQ chưa có "
          "bảng → chỉ xét được 空亡"),
    ), "以天乙为脱货之人", dot=Q8, dung_than=("我", "脱货"),
        ghi_chu="甲子戊 lấy thiên bàn (tôi tự chọn, như DT-TC); 天乙 theo V29 (chú ① 「即值使，俱仿此」 ở 占借贷 tr.pdf 57)"),

    Muc("DT-TQ", "占脱货求财", 56, {"货主": "tru:日", "货物": "tru:时", "资本": "can:戊@thiên", "利息": "mon:生"}, (
        C("DT-TQ-01", [("sinh", "货主", "货物")], "主人恋货，不肯脱", "主人恋货不肯脱", 56, "ảnh 日干落宫 (OCR 落官)"),
        C("DT-TQ-02", [("sinh", "货物", "货主")], "主货恋人，不能脱", "主货恋人不能脱", 56),
        C("DT-TQ-03", [("ton_tai", "货物", [("sinh", "货物", "资本"), ("sinh", "货物", "利息")])], "有利息",
          "生甲子戊与生门之落宫者", 56, "cùng một cung của 时干 sinh cả cung 甲子戊 và cung 生门"),
        C("DT-TQ-04", [(K, ("ton_tai", "货物", [("sinh", "货物", "资本"), ("sinh", "货物", "利息")]))], "无利", "反此无利", 56),
        C("DT-TQ-05", [("ton_tai", "货物", [*HUNG_TG("货物"), (H, [("xung", "货物", "货主"), ("khac", "货物", "货主")])])],
          "主折耗", "主折耗", 56,
          "「倘时干落宫乘凶神凶格，来冲克日干宫」: cùng một cung của 时干 (như DT-TQ-03); 「冲克」 tách 冲 / 克 (QU-04); " + SD1),
        C("DT-TQ-06", [("khac", "货主", "货物")], "虽欲急脱，售之必迟", "虽欲急脱", 56),
        C("DT-TQ-07", [("khac", "货物", "货主")], "售之必速", "售之必速", 56,
          "ảnh 「若时干落宫日干之落宫」 thiếu chữ quan hệ; điền 克 theo BTDT §1069 「时干落宫尅日干之落宫者，售之必速」 (anh Dũng "
          "duyệt 06/11/2026; đối xứng với DT-TQ-06)"),
    ), "以甲子戊落宫为资本生门落宫为利息", dot=Q8, dung_than=("货物",), ghi_chu="甲子戊 lấy thiên bàn (như DT-MY); 日干 theo V30"),

    Muc("DT-JE", "占借贷", 57, {"求借": "sao_tai:huong", "借家": "sao_dia_tai:huong", "方": "huong", "临干": "can_tai:huong",
                              "物主": "值符", "往借": "天乙"}, (
        C("DT-JE-01", [("hanh_sinh", "借家", "求借")], "必得借", "必得借", 57),
        C("DT-JE-02", [("hanh_bi_hoa", "借家", "求借")], "虽借，主迟疑", "主迟疑", 57),
        C("DT-JE-03", [(H, [("hanh_khac", "借家", "求借"), ("hanh_khac", "求借", "借家")])], "主不借，反惹羞辱", "主不借反惹",
          57),
        C("DT-JE-04", [("mo", "临干")], "主吝涩，不肯借", "不肯借", 57,
          "ảnh 「天盘所得之干人地盘墓者，主吝涩」 (in 人 nghĩa 入; OCR 各涩): thiên can ở cung hướng nhập mộ (như DT-FR-04)"),
        C("DT-JE-05", [("khong", "方")], "彼实无，不必去借", "彼实无不必去", 57),
        C("DT-JE-06", [(H, [("sinh", "物主", "往借"), ("khac", "往借", "物主")])], "借之必遂", "借之必遂", 57,
          "又法, chú ② 「此条系占借物」 (mượn đồ); 「值符宫生天乙宫，天乙宫克值符宫」: một trong hai (hai quan hệ không thể "
          "cùng có giữa hai cung; tôi tự chọn)"),
        C("DT-JE-07", [(H, [("khac", "物主", "往借"), ("sinh", "往借", "物主")])], "借不必遂", "借不必遂", 57, "như DT-JE-06"),
    ), "天盘所得之星为求借之人", dot=Q8, chu_v29="a", dung_than=("求借", "往借"),
        ghi_chu="ảnh 「所住之方」 (BTDT §1049 「所往之方」): hướng người dùng nhập (QU-11); 地盘之星 = sao gốc của cung (QU-03); "
                "chú ① 「即值使，俱仿此」 gắn vào 天乙 của 又法"),

    Muc("DT-FZ", "占放债", 57, {"放债": "值符", "天乙": "sao_dia_tai:值符", "干仪": "can_dia_tai:值符"}, (
        C("DT-FZ-01", [("vuong", "干仪"), ("hanh_sinh", "天乙", "放债")], "借债必还", "借债必还", 57,
          "chú ③ 「此皆言地盘之星所带干仪也」: 旺相 xét ở địa can cung Trực Phù (干仪 của sao 地盘); 生 so hành sao 地盘 với "
          "sao Trực Phù (天盘之星) (anh Dũng duyệt 06/11/2026)"),
        C("DT-FZ-02", [("hung_cach", "天乙"), ("hanh_khac", "天乙", "放债")], "必不还", "必不还", 57, "凶格 ở cung Trực Phù"),
        C("DT-FZ-03", [("khong", "天乙")], "主死亡负债", "主死亡负债", 57),
        C("DT-FZ-04", [(H, [("mo", "干仪"), JUE])], "主混赖不还", "主混赖不还", 57,
          "chú ③; BTDT §1061 「此句言地盘之星所带之干仪也」 (chỉ câu này); 墓 của can ngoài tam kỳ chưa có bảng"),
    ), "值符下临之星为天乙", dot=Q8, dung_than=("放债", "天乙"),
        ghi_chu="天乙 của mục = 「值符下临之星」 = sao địa bàn (sao gốc) ở cung Trực Phù: vai riêng theo câu sách, không theo V29 "
                "(anh Dũng 06/11/2026); 天盘之星 = sao Trực Phù"),

    Muc("DT-TZ", "占讨债", 57, {"欠债": "天乙", "讨": "than:勾", "值符": "值符"}, (
        C("DT-TZ-01", [("khac", "讨", "欠债")], "其人实心去讨", "其人实心去讨", 57),
        C("DT-TZ-02", [("khac", "欠债", "讨")], "所使之人畏彼不敢讨", "畏彼不敢讨", 57),
        C("DT-TZ-03", [(H, [("tuong_sinh", "讨", "欠债"), ("bi_hoa", "讨", "欠债")])], "彼此通同不讨", "彼此通同不讨", 57,
          "「相生比和」: tương sinh hoặc tỉ hòa"),
        C("DT-TZ-04", [("sinh", "欠债", "讨")], "主瞩托贿赂，所使之人不肯讨", "所使之人不肯讨", 57,
          "ảnh in 瞩托 (BTDT §1059 嘱托)"),
        C("DT-TZ-05", [("cung_vuong", "欠债"), ("sinh", "欠债", "值符")], "必还", "值符者必还", 57,
          "「天乙落宫得旺相气」 = cung vượng (tôi tự chọn, như DT-YY-01)"),
        C("DT-TZ-06", [("khong", "欠债"), ("sinh", "欠债", "值符")], "有心而力未逮", "有心而力未速", 57,
          "ảnh 未逮 (OCR 未速); chú ④ 「可知值符为放债之人」"),
        C("DT-TZ-07", [("khac", "欠债", "值符")], "安心不还，必不能讨", "安心不还必不能讨", 57,
          "BTDT §1059 thêm 「天蓬」 ở câu này; theo CQ"),
    ), "以天乙所落之宫为欠债之人", dot=Q8, dung_than=("欠债", "讨"),
        ghi_chu="天乙 theo V29 (chú ① 「即值使，俱仿此」 cùng trang); 勾陈 thiên bàn (QU-02): âm độn không có 勾陈 (thần thứ 5 "
                "là 白虎) → điều kiện có 勾陈 thiếu"),

    Muc("DT-DF", "占打抽丰", 57, {"人": "tru:日", "处": "huong"}, (
        C("DT-DF-01", [("ky_mon_cat_cach", "处"), ("sinh", "处", "人")], "所往必利", "得奇门吉格来生日干者所往", 57,
          "「得奇门吉格来生日干」: cung hướng có 奇门吉格 và sinh cung 日干 (tôi tự chọn)"),
        C("DT-DF-02", [(K, ("ky_mon_cat_cach", "处")), ("sinh", "处", "人")], "亦利", "但得来生者亦利", 57),
        C("DT-DF-03", [("bi_hoa", "处", "人")], "平平", "相比和者平平", 57),
        C("DT-DF-04", [("khac", "处", "人")], "去必有损", "克制日干之宫者去必", 57),
        C("DT-DF-05", [(H, [("khong", "处"), ("chua_co_nguon", "「墓绝之宫」: CQ chưa có bảng 墓 cho cung (chỉ tam kỳ, tinh, "
                                                             "môn, thời can) và chưa có bảng 绝 (QU-07)")])],
          "不见，徒劳无益，不必去", "徒劳无益", 57),
    ), "所住之方为抽丰之处", dot=Q8, dung_than=("人", "处"),
        ghi_chu="ảnh 「所住之方」 (BTDT §1051 「所往之方」): hướng người dùng nhập (QU-11); 日干 theo V30"),
]

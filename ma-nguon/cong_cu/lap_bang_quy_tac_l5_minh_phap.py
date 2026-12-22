# -*- coding: utf-8 -*-
"""Các dòng quy tắc L5 Minh Pháp, mã L5M-…: lượt L5a (06/12/2026) — khung L5 (kmdg/l5_minh_phap.py); lượt L5b (06/12/2026) — dụng thần
theo việc, mã L5M-DT-… (kmdg/l5_minh_phap_dung_than.py); lượt L5c (06/12/2026) — 雜事篇 Xu Yếu XY-H, mã L5M-ZS-…
(kmdg/l5_minh_phap_tap_su.py; chỗ không rõ E1–E9: bao-cao/kiem-toan-ai/2026-12-06-l5c-minh-phap/QUYET_DINH.md).

`lap_bang_quy_tac_l5.py` nối DONG_L5M vào cuối quy-tac/quy_tac_L5.csv (sau Phi Bàn, Dương Bàn). MP-LD: trang in = tr.pdf; MP-TXL: trang
in = tr.pdf − 2; Xu Yếu (XY-T) không in số trang, dẫn theo tr.pdf. Chỗ sách không nói rõ (G1–G10):
bao-cao/kiem-toan-ai/2026-12-06-l5a-minh-phap/QUYET_DINH.md (đo máy + kiểm toán độc lập, Claude chọn theo cách anh Dũng giao 06/12/2026).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kiem_quy_tac import khoa_co_that  # noqa: E402

MAY = "Có vị trí (khóa khớp máy)"
TXL = "lớp người giảng MP-TXL 2024"
QD = "bao-cao/kiem-toan-ai/2026-12-06-l5a-minh-phap/QUYET_DINH.md"
Q5 = "bao-cao/kiem-toan-ai/2026-12-06-luot5-minh-phap/QUYET_DINH.md"   # lượt 5 kiểm lại độc lập (H1–H10)
CHUA = "Chưa đủ chữ để lập trình; " + MAY


def dong(ma, chu_de_nho, noi_dung, trang, khoa, ghi_chu="", nguon_phu="", chu_de="L5M khai đoan", sach="MP-LD", trang_thai=MAY,
         nhap="trích tay 06/12/2026 (lượt L5a)"):
    a, b = (trang if isinstance(trang, tuple) else (trang, trang))
    vi_tri = f"tr.pdf {a}" if a == b else f"tr.pdf {a}–{b}"
    if sach == "XY-T":
        trang_in = f"không in số (theo {vi_tri})"
    elif sach == "XY-H":   # bản in hiện đại: trang in = tr.pdf + 23 (lớp chữ XY-H.md, tr.pdf 17 → 40 … 40 → 63; bản tâm 版心 có số
        # cũ khác). LL-5 (10/12/2026): trước đây trừ 23 (trái chính ghi chú này) → trang in âm / sai ở mọi dòng L5M-ZS; ngoài tr.pdf
        # 17–40 lớp chữ ghi 「trang-in ?」 nên không có số in.
        trang_in = (str(a + 23) if a == b else f"{a + 23}–{b + 23}") if 17 <= a and b <= 40 else f"không in số (theo {vi_tri})"
    else:
        lech = {"MP-LD": 0, "MP-TXL": 2}[sach]
        trang_in = str(a - lech) if a == b else f"{a - lech}–{b - lech}"
    return {"ma": ma, "tang": "L5", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": "Minh Pháp", "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": "", "gia_tri_bien_the": "",
            "nguon_phu": nguon_phu, "trang_thai": trang_thai, "ghi_chu": ghi_chu, "nhap_goc": nhap}


def dong_sd():
    """Dòng L5M-SD-… (SD-1, 10/12/2026): bảng cửa / sao / thần / kỳ nghi tốt xấu MP-LD tr.6, sinh từ kmdg.bang_tot_xau.DONG_SD."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from kmdg.bang_tot_xau import DONG_SD, NGAY_ANH_SD
    return [dong(x.ma, x.ten, x.noi_dung, x.trang, x.khoa, x.ghi_chu, x.nguon_phu, chu_de="L5M suy diễn: bảng tốt xấu",
                 trang_thai=MAY + f"; đã đối chiếu ảnh MP-LD tr.pdf 6 ({NGAY_ANH_SD})",
                 nhap=f"trích tay {NGAY_ANH_SD} (SD-1, sinh từ kmdg.bang_tot_xau.DONG_SD)")
            for x in DONG_SD if x.he == "MP"]


def lap():
    kd = [
        dong("L5M-KD-01", "三乙四宫", "Bốn cung khai đoan: cung can giờ thiên bàn (时干, chủ tể của quẻ; cách cục cung này định cát hung, tiến lui), "
             "天乙 = Trực Phù thiên bàn (ứng đầu việc), 太乙 = Trực Sử (ứng giữa việc, tốt xấu trong nhà), 地乙 = Trực Phù địa bàn / cung tuần "
             "thủ (ứng cuối việc); mỗi cung luận theo cách cục của nó, rồi tham hợp sinh khắc với 年命, dụng thần. Người sinh năm Giáp cũng lấy cung chữ 戊 trên thiên bàn (chú gốc).",
             7, "四宫者即天盘时干宫", "G1 (R9): hai vai cùng cung thì liệt kê riêng, không gộp; ở Trung 5 như cung khác. Năm Giáp: máy theo V13 (mặc định a đã duyệt 04/11/2026, nghi tuần thủ) và cảnh báo câu chú này; G10 chờ duyệt lại (" + QD + ").",
             "MP-TXL tr.pdf 45 bảng 三乙 (" + TXL + "): 天乙 客 / 太乙 中 / 地乙 主; không có dụng thần thì 时干宫 làm 发端宫"),
        dong("L5M-KD-02", "年月日时 四干 với 年命", "Can năm, tháng, ngày, giờ (thiên bàn) xét cung của nó với cung năm mệnh: khắc năm mệnh thì "
             "xấu trong kỳ đó, sinh năm mệnh thì tốt; năm mệnh sinh nó (bị rút khí) không mừng; năm mệnh khắc nó tùy việc hỏi.", 8,
             "年克年命年内凶", "Câu ca chỉ nêu 年克, 月克, 日生, 时生; lời chú 「皆察此四干之宫，而与年命之宫生克决矣」 cho mọi trụ. G2: sinh khắc theo "
             "hành cung (" + QD + "). Can Giáp của trụ theo V13 (G10).",
             "MP-TXL tr.pdf 47 「太岁宫与年命宫之关系便览表」 (" + TXL + ")", chu_de="L5M 年命"),
        dong("L5M-KD-03", "生我 / 克我 / 我克 / 我生", "Dụng (hoặc 发端 = cung can giờ) với năm mệnh: sinh ta là cát; khắc ta tùy việc (ta cầu "
             "văn nghệ, tiền của người mà bị khắc thì được nhanh); ta khắc nó tùy việc (người đến cầu tiền vật của ta thì phải cho); ta sinh nó "
             "là hao thần khí, không mừng.", 8, "总以生我而为吉", "G2: hành cung.",
             "XY-T tr.pdf 65 「來生扶命千般美」, 「奔尅淩年百象殲」 (Xu Yếu, cùng ý)", chu_de="L5M 年命"),
        dong("L5M-KD-04", "时干值九星", "Sao ở cung can giờ thiên bàn: 9 câu ca (蓬 trộm cướp, giữ thành; 芮 kẻ gian, mù; 冲 sấm, rửa oan; 辅 tìm "
             "thầy, tu tạo, gió; 禽 tế tự, an táng; 心 bùa thuốc, tuyết; 柱 mưa nhỏ, cố thủ; 任 mây, cúng giải; 英 nắng hạn, hiến kế), chủ "
             "việc thiên thời.", (9, 10), "时值天蓬毋问情", "Tra tượng: mỗi bàn đúng một câu (luôn áp theo cấu trúc).",
             "MP-TXL tr.pdf 49 「时干值九星衍象便览表」 (" + TXL + ")"),
        dong("L5M-KD-05", "时干值九神", "Thần (thiên bàn) ở cung can giờ: 九天 dương binh, 九地 ẩn nấp, 太阴 phục binh, 六合 giấu tên, 朱雀 dàn "
             "xếp, 螣蛇 hỏa công, 勾陈 sai bắt, 白虎 tử chiến, 玄武 đánh úp, 太常 dùng rượu, 值符 chiêu an; chủ địa lý, binh gia.", 10,
             "九天时值好扬兵", "Tra tượng: mỗi bàn đúng một câu. Thần thiên bàn (như L4b F1).",
             "MP-TXL tr.pdf 51 「时干值九神衍象便览表」 (" + TXL + ")"),
        dong("L5M-KD-06", "时干值九门", "Môn (明使) ở cung can giờ: 开 cầu danh thi cử, 休 vui hòa, 生 sinh sôi chữa bệnh, 伤 săn bắt đòi nợ, 杜 ẩn "
             "hình, 景 phá trận đưa thư, 死 hành hình viếng tang, 惊 bắt bớ kiện tụng, Trung 5 không môn nên giữ chỗ; chủ nhân sự 克应.", 10,
             "时干值开辨宫合", "Tra tượng: mỗi bàn đúng một câu. Bàn 括囊 dùng 明使 (như L4b F6)."),
        dong("L5M-KD-07", "时干值九门 theo 和义 / 迫制", "Bảng người giảng: lời của môn ở cung can giờ chia theo môn – cung 和义 (môn sinh cung / "
             "cung sinh môn) hay 迫制 (môn khắc cung / cung khắc môn); môn – cung khác (比和, Trung môn) thì hiện cả hai lời kèm nhãn.", 53,
             "时干值九门衍象便览表", "MP-LD tr.pdf 10 chỉ có 「辨宫合」. Quy ước hiện cả hai như L4b F9.", sach="MP-TXL",
             trang_thai=MAY + "; " + TXL + "; Cần soát khi có bản đủ"),
        dong("L5M-TA-01", "三乙 với mệnh / dụng", "天乙 (đầu), 太乙 (giữa), 地乙 (cuối) mỗi cung xét sinh / khắc cung năm mệnh và cung dụng: "
             "sinh là mặt, vui (面, 欣); khắc là lưng, buồn (背, 悲) ở đoạn đó của việc.", (74, 75), "三乙醇疵十格辨",
             "「十格」 sách không kể tên: máy chỉ xét sinh khắc (hành cung, G2). Cách cục từng cung ở L5M-KD-01.", sach="XY-T",
             chu_de="L5M 三乙"),
    ]
    ck = [
        dong("L5M-CK-01", "định vai chủ – khách", "Luận chủ khách: 地乙 (Trực Phù địa bàn) là chủ, 天乙 (Trực Phù thiên bàn) là khách, 太乙 (Trực "
             "Sử) xem trung nhân thiên về ai.", 8, "地盘地乙是主司", "Định vai, luôn có; người dùng xét việc có chủ khách hay không.",
             "XY-T tr.pdf 21–22 「靜是主兮動是客」 (thiên bàn động = khách, địa bàn tĩnh = chủ)", chu_de="L5M chủ – khách"),
        dong("L5M-CK-02", "chủ – khách sinh khắc", "Hai cung chủ, khách tương sinh thì mừng, tương khắc thì lo.", (21, 22), "詳其兩宮相生者喜",
             "G2: hành cung; cùng cung / cùng hành không xét.", sach="XY-T", chu_de="L5M chủ – khách"),
        dong("L5M-CK-03", "thời can sinh chủ / khách / trung", "Thời can sinh 地符 lợi chủ; sinh 天符 lợi khách; sinh Trực Sử thì trung nhân thảnh "
             "thơi; chủ khách cùng được sinh thì cát hung hai bên như nhau.", 8, "时生地符主军利", "G2: hành cung.",
             chu_de="L5M chủ – khách"),
        dong("L5M-CK-04", "khắc / trộm khí chủ khách", "Thời can khắc khách hoặc trộm khí khách thì khách bất lợi; trộm khí chủ, khắc chủ thì chủ có "
             "thất.", 8, "克客盗客客非宜", "G3: 盗 = bên kia sinh thời can (thời can hút khí), theo lời Án tr.pdf 9 「盗，为受生耗母气」.",
             chu_de="L5M chủ – khách"),
        dong("L5M-CK-05", "chủ / khách khắc thời can", "Chủ khách đều khắc thời can: việc rối, không đầu mối; chủ khắc thời can: chủ không thuận "
             "tình; khách khắc thời can: khách động trước.", 9, "主客若皆克时干", chu_de="L5M chủ – khách"),
        dong("L5M-CK-06", "Trực Sử khắc thời can", "太乙 khắc thời can: trung nhân thị phi không định.", 9, "太乙或来克时干",
             chu_de="L5M chủ – khách"),
        dong("L5M-CK-07", "năm mệnh, dụng với thời can", "Năm mệnh và dụng thần với thời can luận như chủ khách: thời can sinh thì lợi; khắc hoặc "
             "trộm khí thì bất lợi.", 9, "至他年命与用神", "Chỉ lập hai chiều có lời rõ (sinh; khắc / trộm khí).",
             chu_de="L5M chủ – khách"),
        dong("L5M-CK-08", "主生客 / 主克客", "Ta đi cầu người (ta là khách): chủ sinh khách thì người ắt cho, ta được lợi. Người đến cầu ta (ta là "
             "chủ): chủ khắc khách thì ta ắt không cho.", (71, 72), "主生客位或爲喜", "Ai cầu ai do người dùng xét; máy in câu kèm điều kiện.",
             sach="XY-T", chu_de="L5M chủ – khách"),
        dong("L5M-CK-09", "盜客 / 泄主", "Khách bị cung chủ rút khí (khách sinh chủ): chủ thắng, khách thua; chủ bị khách rút khí (chủ sinh khách): "
             "khách thắng.", (72, 73), "盜客客人何所美", sach="XY-T", chu_de="L5M chủ – khách"),
    ]
    qh = [
        dong("L5M-QH-01", "互尅", "Can thiên, địa hai cung khắc lẫn nhau, hoặc thiên – thiên và địa – địa cùng khắc một chiều (天地並尅): trong ngoài cùng tranh.", 67, "互尅紛紛爭切切", "Lấy 互克 của L3 (L3M-SK-04); nhánh 「天地並尅」 = song song cùng chiều (H1, " + Q5 + ")."),
        dong("L5M-QH-02", "協生", "Can thiên, địa hai cung sinh lẫn nhau, hoặc thiên – thiên và địa – địa cùng sinh một chiều (天地並生): hai bên hòa thuận.", 68, "協生穆穆並謙謙", "Lấy 协生 của L3; nhánh 「天地並生」 như L5M-QH-01. Cặp có 協生 mà có khắc song song (thiên – thiên / địa – địa) hoặc 互尅: in L5M-QH-13 thay L5M-QH-01, L5M-QH-02 (H1)."),
        dong("L5M-QH-03", "俱比", "Thiên – thiên, địa – địa cùng hành: hai nơi cùng giữ thì thành.", 72, "比之爲吉互相利", "Lấy 俱比 của L3."),
        dong("L5M-QH-04", "同宮", "Hai bên cùng một cung: phải hai bên hợp sức mới thành.", (72, 73), "兩造同宮內外嬉"),
        dong("L5M-QH-05", "結合", "Can thiên, địa hai cung hợp nhau: hai nhà keo sơn, việc thành.", 49, "兩家結合諧連理",
             "G5: có ít nhất một cặp can minh (thiên / địa, song song hoặc chéo) ngũ hợp; bằng chứng ghi lớp từng cặp. Cặp có cả hợp lẫn xung: "
             "in L5M-QH-14 thay L5M-QH-05, L5M-QH-06 (H2)."),
        dong("L5M-QH-06", "交冲", "Can thiên, địa hai cung xung nhau: hai bên bất hòa, chia lìa.", 50, "彼我交冲相破讒",
             "G5: có ít nhất một cặp can minh xung; bằng chứng ghi lớp từng cặp. Có cả hợp: L5M-QH-14 (H2)."),
        dong("L5M-QH-07", "暗合", "Ám can, ám chi hai cung hợp, không thấy 他駮 (xung / phá ở lớp ám, hoặc can minh xung): luận như minh hợp.", (51, 52), "暗合猶如明合美",
             "G7 lớp ám: bàn 鸣法 ám can chi MP-LD (L2-YT-13); bàn 括囊 ám địa 括囊 (= ám MP-LD bỏ mục 癸); không dùng ám thiên / ám nhân (" + QD + "). H6: 他駮 = xung / phá ở lớp ám hoặc can minh xung (" + Q5 + ")."),
        dong("L5M-QH-08", "暗沖", "Ám can, ám chi hai cung xung (phá), lại thấy 他駮 (can minh xung, hoặc chi của can minh phá): luận nặng "
             "hơn minh xung; chưa thấy 他駮 thì chỉ báo ám xung.", 52, "又見他駮", "Lớp ám như L5M-QH-07; H6."),
        dong("L5M-QH-09", "明成暗敗", "Can minh hai cung sinh, hợp (không khắc xung) mà ám can chi xung phá: ngoài thành trong bại, bị ám toán.",
             (52, 53), "生合暗藏沖與破", "G6: phía minh (can song song thiên – thiên, địa – địa) phải thuần sinh / hợp (không khắc / xung)."),
        dong("L5M-QH-10", "明敗暗成", "Can minh hai cung khắc, xung (không sinh hợp) mà ám can chi sinh hợp: ngoài bại trong thành, được giúp ngầm.",
             53, "暗裏情投明裏冤", "G6: phía minh (can song song thiên – thiên, địa – địa) phải thuần khắc / xung (không sinh / hợp)."),
        dong("L5M-QH-11", "明暗相依 / 暗明背戰", "Can minh, ám can, ám chi hai cung đều sinh hợp: thuần thiện; đều khắc xung phá: thuần ác.", 69,
             "明暗相依多是福", "Xét mọi quan hệ can / chi L3 trừ 比和."),
        dong("L5M-QH-12", "用命 相沖 / 相合", "Dụng và mệnh xung: vốn không tốt, hỏi khẩu thiệt, kiện tụng, bệnh, tai họa thì lại mừng; hợp: vốn rất "
             "tốt, hỏi những việc ấy thì lại kỵ.", (54, 55), "用命相沖多有穆", "Chỉ cặp mệnh – dụng (hoặc 发端). H7: 「用宮與命宮及干支」 — xét theo tầng: "
             "cung (đối cung), can minh, chi của can minh (tàng chi), ám can / ám chi; bằng chứng ghi tầng; tầng xung và tầng hợp cùng có thì in "
             "cả hai, có ghi chú (" + Q5 + ")."),
        dong("L5M-QH-13", "生中帶尅", "Hai cung vừa sinh vừa khắc (協生 mà có khắc song song hoặc 互尅): cát hung chưa định, phải xem tượng hai bên — "
             "trong cát có hung, trong buồn có vui.", (73, 74), "生中帶尅者",
             "H1: thay hai câu đơn 互尅 / 協生. Sách nói 「命用兩宮」; cặp 主 – 客 dùng cùng cách (như các câu 他我兩宮). Máy xét can minh song song (như G6); tính cả khắc chéo thì 協生 gần như luôn bị thay (594 / 684 cặp, do_luot5). "
             "「干支」 chi chưa xét."),
        dong("L5M-QH-14", "沖中帶合 / 合中夾沖", "Hai cung vừa xung vừa hợp: thiên can hai cung xung (mà địa can hợp) là 沖中帶合; thiên can hợp "
             "(mà địa can xung) là 合中夾沖; đều phải xem vượng suy động tĩnh mà quyết lấy bỏ, tiến lui.", (53, 54), "謂之沖中帶合",
             "H2: trục là thiên – thiên của hai cung (Gemini: sách lấy thiên can làm trục); thiên – thiên không hợp không xung thì in cả hai nhãn "
             "kèm 「須觀旺衰動靜」."),
        dong("L5M-QH-15", "合極逢冲 / 冲多得合 / 沖者撞沖 / 合兮擢合", "Nhiều hợp gặp một xung thì bỗng thành; nhiều xung gặp một hợp thì bỗng "
             "toàn; xung lại gặp xung, phản ngâm thì tan nhanh; hợp lại gặp hợp, phục ngâm thì càng bền.", (50, 51), "凡值數合之者",
             "ChuaHoTro (H2): 「數合 / 數冲 / 諸沖 / 諸合」 cần đếm hợp xung nhiều lớp (can chi, phản / phục ngâm); trên 2 × 2 can minh không đủ "
             "để gọi 「數」.", trang_thai=CHUA),
        dong("L5M-QH-16", "害裏藏恩", "Cả cục đều hung mà có một hai can chi điều hòa, chế các hung để phù ta: việc tuy hiểm mà rốt cuộc không lỗi.",
             74, "害裏藏恩者", "ChuaHoTro: 「調和眾患，按抑群賊」 không nói can chi nào, xét thế nào.", trang_thai=CHUA),
        dong("L5M-LK-01", "連", "Cung kia có 壬, cung ta có 癸 (cùng hành, nối nhau): tình đã liền, còn phải xét sinh khắc.", 67, "連位相接豈盡甜",
             "Xét can thiên, địa của hai cung (minh)."),
        dong("L5M-LK-02", "屬", "Can cung kia cung ta cũng thấy: khí đã thông, chưa hẳn tốt, phải xét sinh khắc.", (66, 67), "屬宮同氣非全善"),
        dong("L5M-LK-03", "間", "Cung nằm giữa mệnh và dụng: xét cách cục, sinh khắc phù ức của nó với hai bên để biết trung nhân giúp hay hại ai.",
             (65, 66), "間爻好惡中人見", "G4: các cung trên cung ngắn của vòng Lạc Thư 1…9 giữa hai bên (cùng hình học vòng với 夾 ±1, 關 ±4 ở tr.pdf 98); suy diễn, sách không có ví dụ (" + QD + ")."),
        dong("L5M-LK-04", "關", "Cung trước bốn, sau bốn tính từ bản vị: xem phù ức để biết làng xóm, quan ải giúp hay hại ta.", 66, "關處否臧鄰里瞻",
             "Định nghĩa vị trí ở tr.pdf 98 「關居前四後四，夾居前一後一」: cung bản vị ± 4 theo vòng 1…9. Liệt kê, luôn có hai cung."),
    ]
    for d in qh:
        d.update(sach="XY-T", trang_in=f"không in số (theo {d['vi_tri']})",
                 chu_de="L5M quan hệ hai cung" if d["ma"].startswith("L5M-QH") else "L5M 連屬間關")
    lt = [
        dong("L5M-LT-01", "六親 với năm mệnh", "六親 lấy can giờ thiên bàn làm gốc (L4M-LT-01); năm mệnh trị thần nào thì biết việc cả đời (年命值X, "
             "L4M-LT-03); từng cung 六親 xét phù ức với cung năm mệnh.", 21, "以上言年命所值何神", "Liệt kê khi có năm mệnh.",
             chu_de="L5M 年命"),
    ]
    vs = [
        dong("L5M-VS-01", "旺相 / 休囚", "Cung mệnh, dụng vượng tướng (theo tháng, ngày: 「旺相月日」) thì gặp môn hung, khắc xung hình phá cũng "
             "không lo; hưu tù hoặc nguyệt phá thì gặp sinh hợp, cát môn cũng không vui.", 76, "旺相自然不畏死",
             "H3 (" + Q5 + "): hành cung với chi tháng và chi ngày. Cả hai 旺相 → 旺相; tháng 旺相 ngày suy → 旺相 (ghi nguyệt vượng nhật suy); "
             "tháng suy (không 月破) ngày 旺相 → nhãn 月衰日旺 (sách không nói khi trái nhau); hai bên suy hoặc 月破 → 休囚 (休 / 囚 / 死 / 月破).",
             sach="XY-T",
             chu_de="L5M 旺衰"),
        dong("L5M-VS-02", "真旺 / 真衰 / 假旺 / 假衰", "Cung mệnh, dụng chân vượng thì dù có khắc nhỏ cũng không ngại; chân suy hơi bị khắc là tổn; "
             "giả vượng gặp khắc là kinh hiểm; giả suy có khắc cũng không lỗi lớn.", (78, 79), "真旺真衰須辨微", "Nhãn lấy từ L3 (L3M-VS-03).",
             sach="XY-T", chu_de="L5M 旺衰"),
        dong("L5M-VS-03", "衰墓衰空 / 旺空衰墓", "Suy mà gặp không / mộ: mưu cầu vô ích (bói bệnh rất xấu, bói kiện lại mừng); vượng mà gặp không / mộ "
             "chỉ tạm trệ, ra khỏi thì bỗng hưng.", 81, "衰墓衰空徒費力", sach="XY-T", chu_de="L5M 旺衰"),
    ]
    uk = [
        dong("L5M-UK-01", "遠近", "Ứng xa lấy ám can chi của cung (ngày mang can chi đó); ứng gần lấy can địa bàn (ngày / giờ mang can đó).", 83,
             "應遠干支全取暗", "Tra mốc cho cung mệnh và cung dụng (hoặc 发端): luôn có. Lớp ám như L5M-QH-07. Ví dụ người giảng MP-TXL tr.pdf 83 lấy can địa "
             "bàn 壬 + chi ám thiên 括囊 寅 làm năm 壬寅 (lệch có tên, G7).", sach="XY-T", chu_de="L5M ứng kỳ"),
        dong("L5M-UK-02", "合墓沖開 / 旬空", "Hợp, mộ, không đều ứng ngày xung mở: mộ ứng ngày xung chi mộ và ngày can xung can nhập mộ (丙墓乾 ứng 辰日, 壬日); "
             "can thiên hợp can địa ứng ngày can xung (丁合壬 ứng 癸日, 丙日); không ứng ngày xung và ngày chi không (空在庚 ứng 寅日, 申日).", 91,
             "合墓沖開開是應", "Can không lấy tàng chi (庚 → 申) như ví dụ sách. Mộ: bản chữ XY-T.md ngắt 「應辰日，壬日丁合壬」 sai; ảnh tr.pdf 91 "
             "đọc 「應辰日壬日。丁合壬應癸日丙日」 (ba ví dụ, mỗi ví dụ hai ngày) — sửa lượt 5; 戊 / 己 nhập mộ không có can xung.", sach="XY-T", chu_de="L5M ứng kỳ"),
        dong("L5M-UK-03", "禍來賊日 / 祥去", "Người năm mệnh 甲: phòng họa ngày 庚, 辛 (can khắc can năm); lui họa giờ 丙, 丁 (can do can năm sinh ra).",
             91, "禍來賊日兼尅日", "Can năm sinh thực (không đổi Giáp thành nghi).", sach="XY-T", chu_de="L5M ứng kỳ"),
        dong("L5M-UK-04", "擊刑 福 / 災", "Kích hình: phúc ứng ngày xung tàng chi, họa ứng ngày tàng chi (甲子戊 ở 震: phúc 午日, họa 子日; 甲戌己 ở "
             "坤: phúc 辰日, họa 戌日).", (90, 91), "福應午日", sach="XY-T", chu_de="L5M ứng kỳ"),
        dong("L5M-UK-05", "靜沖動合 / 冲喜合住", "Tĩnh ứng ngày xung động; vượng động ứng ngày hợp trụ; đang xung mở (冲開) ứng ngày hợp, đang hợp "
             "trụ (合住) ứng ngày xung (甲 xung ứng 庚日, hợp ứng 己日).", 92, "靜欣冲動動欣合",
             "Xét từng cung mệnh / dụng (「盤中」 đọc theo cung xét, can neo là can thiên bàn của cung — ví dụ 「如甲木」 nói một can): 旺动 (L3) = "
             "động; 戊, 己 không có can xung thì không ra mốc tĩnh. H5: thiên xung địa trong cung = 冲開 (ngày hợp), thiên hợp địa = 合住 (ngày "
             "xung); hai vế chỉ ngày khác nhau thì in cả hai, ghi chú (" + Q5 + ").",
             sach="XY-T", chu_de="L5M ứng kỳ"),
        dong("L5M-UK-06", "虛一待用", "Hai cung hội cục (ta có 甲申, kia có 甲子): ắt thành; ứng lúc mang chi còn thiếu của tam hợp (虛一待用).", 86,
             "兼有應虛一待用", "G8 (R10): ám chi (lớp như L5M-QH-07) của hai cung 彼 – 我 góp hai chi khác nhau, chi thứ ba không có; ghi bán hợp hay củng. Ví dụ người giảng MP-TXL tr.pdf 30 (申子辰 "
             "thiếu 辰 ứng giờ 辰) dùng ám chi trong một cung — lệch có tên.", sach="XY-T", chu_de="L5M ứng kỳ"),
        dong("L5M-UK-08", "當值", "Tĩnh, động cả hai cùng có thì cũng ứng ngày đương trị (甲 tĩnh ứng 甲, cũng có khi ứng 己 dưới 甲).", (92, 93),
             "安靜旺動二者", "ChuaHoTro: 「兼有」 và 「當值」 chưa đủ chữ để định cung nào, can nào (H5).", sach="XY-T", chu_de="L5M ứng kỳ",
             trang_thai=CHUA),
        dong("L5M-UK-07", "年月日時 宮 (đếm ám từ 旬首)", "Đếm ám can chi từ tuần thủ tới cung thái tuế năm / tháng / ngày / giờ, xét với cung mệnh, dụng.",
             (84, 86), "流年太歲干支判", "ChuaHoTro: sách không nói đếm từ cung nào, theo chiều nào khi can chi không thuộc tuần giờ.",
             sach="XY-T", chu_de="L5M ứng kỳ", trang_thai=CHUA),
        dong("L5M-TT-01", "三傳", "Lấy can thiên bàn, ám, địa bàn làm sơ, trung, mạt truyền (Xu Yếu); phép luận 三傳 ở 《奇門衍象》.", 23,
             "以天暗地三干作初中末", "G9 (R11): ChuaHoTro — bản 衍象 đang có (DT-T, DT-H) không có mục 三傳; chờ lượt 0b. Cần khóa khi có bản: bộ thiên – ám – địa lấy ở cung nào; ám của trung truyền theo lớp nào (G7).", sach="XY-T",
             chu_de="L5M 三傳", trang_thai=CHUA),
    ]
    # ---------------------------------------------------------------- lượt L5b (06/12/2026): 用神 theo việc, kmdg/l5_minh_phap_dung_than.py
    QB = "bao-cao/kiem-toan-ai/2026-12-06-l5b-minh-phap/QUYET_DINH.md"
    NT = "Câu chỉ nói 「生克决之」: lời theo nguyên tắc chung 「总以生我而为吉」 (tr.pdf 8, L5M-KD-03); quan hệ theo hành cung (G2)."
    TXLM = MAY + "; " + TXL

    def d(ma, nho, nd, trang, khoa, gc="", phu="", sach="MP-LD", tt=None):
        return dong(ma, nho, nd, trang, khoa, gc, phu, chu_de="L5M 用神", sach=sach,
                    trang_thai=tt or (TXLM if sach == "MP-TXL" else MAY), nhap="trích tay 06/12/2026 (lượt L5b)")

    dt = [
        d("L5M-DT-01", "求财 · 生门 với 年命", "Cầu tài xem 生门: cung 生门 sinh, khắc hoặc 比合 cung năm mệnh thì tiền ắt được; mệnh khắc 生门 thì "
          "ngược lại.", 11, "其财必得", "Chú gốc có chữ 「生命」 khoanh và chữ 「比合」 viết bên lề (lời Án nghi, 「待验」). Cùng cung: xét như 比合 (D3, "
          + QB + "). Mệnh khắc 生门: người giảng nói ngược (L5M-DT-02) — máy theo MP-LD (D4).", "MP-TXL tr.pdf 55 用神之一"),
        d("L5M-DT-02", "求财 · bảng người giảng", "Người giảng: 生门 sinh / phù / khắc mệnh thì được tiền; mệnh khắc 生门 cũng có lợi; chỉ khi "
          "mệnh bị 生门 rút khí (mệnh sinh 生门) thì ắt hao tiền.", 55, "唯有年命宫被生门宫脱泄", "Lệch có tên với MP-LD ở chiều mệnh khắc 生门 (D4).",
          sach="MP-TXL"),
        d("L5M-DT-03", "行市 · 生门 格局 迫制 和义 旺衰", "Giá thị trường lên xuống chỉ xét cung 生门: cách cục, môn – cung 迫制 / 和义, vượng "
          "suy; không cần xét năm mệnh.", 11, "迫制和义旺衰断之", "和义 / vượng = lên, 迫制 / suy = xuống (theo nghĩa thường của 和义 / 迫制 ở "
          "thiên 2, 5); môn cùng hành cung (比和) sách không nói riêng.", "MP-TXL tr.pdf 55 用神之一 乙"),
        d("L5M-DT-04", "功名 · 开门 với 年命", "Công danh xem 开门 với cung năm mệnh: sinh, khắc, trộm, tiết.", 11,
          "如上功名以开门与命宫生克盗泄决之", NT, "MP-TXL tr.pdf 55 用神之二 甲 (ví dụ bàn tr.pdf 55, MP-DA-048)"),
        d("L5M-DT-05", "词讼 · 开门 với 主 / 客", "Kiện tụng: 开门 là quan; xét 开门 sinh / khắc chủ, khách; nguyên cáo là chủ, bị cáo là khách.",
          11, "盖原告为主，被告为客是矣", "D1: chủ = 地乙, khách = 天乙 (thiên 2); người giảng MP-TXL tr.pdf 55 lấy 天乙 làm nguyên cáo — lệch có "
          "tên, hiện cảnh báo (" + QB + ").", "MP-TXL tr.pdf 55 用神之二 乙"),
        d("L5M-DT-06", "捕人 · 伤门 với 六合 (bảng)", "Bắt người: 伤门 (bộ khoái) đối với 六合 (người trốn): 生助, 受制, 比扶 thì không bắt "
          "được; 克制, 脱泄 thì bắt được.", 56, "伤门宫克制六合宫", "Năm quan hệ theo hành cung; cùng cung = 比扶 (D3).", sach="MP-TXL"),
        d("L5M-DT-07", "讨债 · 伤门 với 天乙 (bảng)", "Đòi nợ: 伤门 đối với 天乙 (người nợ): 生助, 受制 không đòi được; 比扶 phải tìm cách "
          "khác; 克制, 脱泄 đòi được.", 56, "伤门宫克制天乙宫", "Như L5M-DT-06.", sach="MP-TXL"),
        d("L5M-DT-08", "寻物 · 伤门 với 年命 (bảng)", "Tìm đồ: 伤门 đối với năm mệnh: 生助, 受制, 比扶 thì tìm được; 克制, 脱泄 thì không.",
          56, "伤门宫克制年命宫", "Như L5M-DT-06.", sach="MP-TXL"),
        d("L5M-DT-09", "捕人 · 讨债 · 寻物 (định vai)", "Bắt người lấy 伤门 với 六合; đòi nợ lấy 伤门 với 天乙; tìm đồ lấy 伤门 với năm mệnh.",
          11, "捕人以伤门与六合论之", "Dòng nguồn của ba mục; lời luận theo bảng người giảng (L5M-DT-06…08)."),
        d("L5M-DT-10", "家宅 · 值使 守门", "Nhà yên hay không xem kỳ nghi giữ cửa (can địa bàn ở cung Trực Sử: 玉女守门, 太白入门…).", 11,
          "盖以守门之奇仪为定", "Lấy các cách 值使加于地盘X / 守门格 của L4 (L4M-KC-03…05) ở cung 太乙.", "MP-TXL tr.pdf 57 用神之五 (9 dòng)"),
        d("L5M-DT-11", "逃亡 · 六合", "Người bỏ đi, đi lạc: tìm về phương cung 六合.", 11, "如走人盖向六合宫觅之",
          "Bản 王本: 「六合太阴逃亡定安危」.", "MP-TXL tr.pdf 57 用神之四"),
        d("L5M-DT-12", "逃亡 · nữ xem 太阴", "Người giảng: nam bỏ trốn xem 六合, nữ xem 太阴; ba cung ẩn: 六合 đồng nội, 太阴 chỗ kín, 九地 chỗ trũng.",
          57, "女命逃亡看太阴", "Máy hiện cả cung 太阴; người dùng chọn theo giới.", sach="MP-TXL"),
        d("L5M-DT-13", "婚姻 · 休门 với nhà trai / gái / mối / mệnh", "Hôn nhân: 休门 là hỷ thần, 值符 nhà trai, 地乙 nhà gái, 六合 mai mối, mệnh "
          "nam / nữ; xét sinh khắc, lấy 休门 làm chủ.", 11, "总以休门为主决之", NT + " Máy có một năm mệnh (người hỏi); năm mệnh hai bên: chưa xét.",
          "MP-TXL tr.pdf 57 用神之六"),
        d("L5M-DT-14", "涉水 · 休门 với 年命 (người giảng)", "Qua sông, đi thuyền: 休门 sinh / phù mệnh là tốt; khắc / rút khí mệnh là xấu.",
          57, "以休门宫生扶年命宫为吉", "扶 gồm 比和; cùng cung xét như 比和 (D3).", sach="MP-TXL"),
        d("L5M-DT-15", "涉水 (định vai)", "Qua sông, đi thuyền: lấy năm mệnh với 休门, xét sinh khắc trộm tiết.", 11, "涉水行船则年命与休门参焉",
          "Dòng nguồn của mục; lời luận theo người giảng (L5M-DT-14)."),
        d("L5M-DT-16", "避难 · 杜门 với ta", "Lánh nạn, ẩn mình: 杜门 sinh ta là cát, ta sinh nó là hung, nó khắc ta là lo, ta khắc nó là ngại.",
          11, "大约以生我为吉", "Ta = cung năm mệnh.", "MP-TXL tr.pdf 57 用神之八"),
        d("L5M-DT-17", "文书音讯 · 景门, 朱雀", "Văn chương, tin tức, việc giấy tờ: cung 景门 và cung 朱雀 với năm mệnh, xét sinh khắc, vượng suy.",
          11, "全在乎景门宫、朱雀宫之与年命生克旺衰决之", NT + " 朱雀 vắng trên bàn (âm độn, V21): lấy ô 玄武 (D2).", "MP-TXL tr.pdf 58 用神之九"),
        d("L5M-DT-18", "病 · 年命, 天芮, 生门, 死门", "Bệnh: cung năm mệnh người bệnh với cung 天芮, cung 生门, 死门: cách cục, sinh khắc.", 11,
          "占病以病人年命宫与天芮宫", NT, "MP-TXL tr.pdf 58 用神之十"),
        d("L5M-DT-19", "病 · tạng phủ theo kỳ nghi", "Bệnh ở tạng hay phủ thì định bằng kỳ nghi.", 11, "则以奇仪定之",
          "ChuaHoTro: sách không cho bảng can → tạng phủ.", tt=CHUA),
        d("L5M-DT-20", "病 · 芮 nội / ngoại bàn (người giảng)", "Người giảng: 芮 ở nội bàn bệnh ở trong (xét kỳ nghi), ở ngoại bàn bệnh ở "
          "ngoài (xét quẻ cung); dương độn nội = 坎艮震巽, ngoại = 离坤兑乾; âm độn ngược lại.", 58, "芮星在内盘，疾病在里",
          "Cung 5 sách không xếp nội / ngoại: máy không có câu.", sach="MP-TXL"),
        d("L5M-DT-21", "口舌斗殴擒讼 · 惊门", "Khẩu thiệt, đánh nhau, bắt bớ kiện tụng: cung 惊门 với cung năm mệnh; 惊门 sinh ta thì ta chiếm "
          "tiên cơ.", 12, "惊门生我定占先", NT, "MP-TXL tr.pdf 58 用神之十一"),
        d("L5M-DT-22", "口舌 · 惊门 gặp 朱雀 / 白虎 (người giảng)", "Người giảng: 惊门 gặp 朱雀 là tranh cãi, gặp 白虎 là đánh nhau.", 58,
          "惊门值朱雀，口舌争端", "Thần thiên bàn ở cung 惊门 (như L4b F1). Thần vắng (V21): ô 勾陈 thay 白虎, ô 玄武 thay 朱雀 như D2 (sửa lượt 5, "
          "trước đó 斗殴 không bao giờ ra ở dương độn).", sach="MP-TXL"),
        d("L5M-DT-23", "安居 · cung 5 với mệnh", "An cư: cung 5 sinh ta thì ắt tốt; khắc ta thì không hẳn.", 12, "若五宫生我",
          "Chữ 「比」 sau 「生我」 lời Án nghi thừa; máy không lập 比.", "MP-TXL tr.pdf 58 用神之十二"),
        d("L5M-DT-24", "雀噪 · 朱雀", "Chim sẻ kêu: cung 朱雀, cách cục và sinh khắc với cung năm mệnh.", 12,
          "雀噪须观朱雀临之位格局吉凶与命宫生克断之", NT + " 朱雀 vắng: D2.", "MP-TXL tr.pdf 58 用神之十三"),
        d("L5M-DT-25", "禽鸣 · 天禽", "Chim lớn kêu lạ: cung 天禽, cách cục với năm mệnh.", 12, "则按天禽宫格局吉凶与主年命断之", NT,
          "MP-TXL tr.pdf 58 用神之十三"),
        d("L5M-DT-26", "路途 · 白虎", "Đường đi tốt xấu: cung 白虎 với cung năm mệnh.", 12, "须观白虎宫与命宫生克决之", NT + " 白虎 vắng: D2.",
          "MP-TXL tr.pdf 58 用神之十四"),
        d("L5M-DT-27", "路途 · 玄武, 朱雀 (người giảng)", "Người giảng: cung 玄武 với mệnh xem có trộm cướp; cung 朱雀 với mệnh xem có khẩu thiệt "
          "dọc đường.", 58, "以玄武宫和年命宫之间的关系", NT + " Thần vắng mà ô thay chính là thần kia của mục (玄武 ↔ 朱雀): không lấy ô thay, "
          "báo chưa xét (sửa lượt 5: trước đó hai câu luôn cùng một cung).", sach="MP-TXL"),
        d("L5M-DT-28", "盗匪 · 丙 với 庚 (người giảng)", "Người giảng: cùng cung — thiên 丙 trên địa 庚 thì giặc không đến, thiên 庚 trên địa 丙 "
          "thì ắt đến; khác cung — cung 丙 khắc cung 庚 thì không đến, cung 庚 khắc cung 丙 thì ắt đến.", 58, "天盘丙加地盘庚，盗匪不来",
          "D5: khác cung xét theo hành cung (theo hành can thì 丙 luôn khắc 庚, câu 「定来」 chết).", sach="MP-TXL"),
        d("L5M-DT-29", "风 · 白虎 phương", "Gió lớn nhỏ, từ phương nào cũng xem cung 白虎.", 12, "若占风之大小", "白虎 vắng: D2.",
          "MP-TXL tr.pdf 59 用神之十五"),
        d("L5M-DT-30", "风 · 白虎, 天辅 vượng suy (người giảng)", "Người giảng: gió lớn nhỏ xem vượng suy của cung 白虎 và sao 天辅.", 59,
          "兼顾白虎宫与辅星的旺衰推断风之大小", "Vượng = lớn, suy = nhỏ: suy theo 「旺则多，衰则寡」 (MP-LD tr.pdf 13).", sach="MP-TXL"),
        d("L5M-DT-31", "交易 · chủ (bán) – khách (mua)", "Mua bán: bên xuất hàng là chủ (地乙), bên nhận hàng là khách (天乙), Trực Sử là trung "
          "nhân; hai nhà sinh khắc định thành bại.", 12, "交易以出货者为主，纳货者为客", "Thành / bại theo 「相生者喜，相尅者憂」 (L5M-CK-02). "
          "Mưu sự thành bại 「验三传」: L5M-TT-01 chưa hỗ trợ.", "MP-TXL tr.pdf 59 用神之十六 (地乙 bên bán, 天乙 bên mua)"),
        d("L5M-DT-32", "谋事 · mệnh với 四宫", "Mưu việc: cung năm mệnh làm chủ, xét sinh khắc với cung can giờ và 三乙.", 12, "谋事以命宫为主",
          NT, "MP-TXL tr.pdf 59 用神之十六"),
        d("L5M-DT-33", "卜雨 · 天蓬, 壬, 癸 vượng suy", "Có mưa không: xét vượng suy của cung 天蓬 và cung có 壬, 癸 (thiên bàn).", 12,
          "则察天篷壬癸所落之宫旺衰断矣", "Vượng = mưa: theo 「旺则多，衰则寡」.", "MP-TXL tr.pdf 59 用神之十七 甲"),
        d("L5M-DT-34", "问晴 · can địa dưới 天英", "Có nắng không: xem can dưới 天英; gặp địa bàn 壬 thì ngày 壬 nắng.", 12, "则壬日晴之类是矣",
          "Ứng ngày mang can địa bàn ở cung 天英."),
        d("L5M-DT-35", "问晴 · 英星失陷", "英 thất hãm thì chờ lệnh thủy thần phế một.", 12, "若英星失陷",
          "ChuaHoTro: sách không định nghĩa 「失陷」, 「废没之令」.", tt=CHUA),
        d("L5M-DT-36", "问晴 · 丙, 丁 vượng suy (người giảng)", "Người giảng: hỏi nắng xem vượng suy của cung 丙, 丁 thiên bàn.", 59,
          "以天盘丙丁落宫之旺衰推断", sach="MP-TXL"),
        d("L5M-DT-37", "田禾 · 天任 với 太岁", "Mùa màng: cung 天任 (cách cục) với cung thái tuế, xét sinh khắc; ba cung 三乙 xem đầu, giữa, cuối.",
          12, "须察天任一宫吉凶与太岁宫生克决之", "Thái tuế = can năm thiên bàn (năm Giáp theo V13).", "MP-TXL tr.pdf 59 用神之十八"),
        d("L5M-DT-38", "田禾 · thái tuế sinh / khắc 天任 (người giảng)", "Người giảng: thái tuế khắc / rút khí 天任 thì mất mùa; sinh / phù thì "
          "được mùa.", 59, "若是太岁宫克脱任星宫", "克脱 = thái tuế khắc 天任 hoặc thái tuế sinh 天任 (bị rút); 扶 gồm 比和.", sach="MP-TXL"),
        d("L5M-DT-39", "田禾 · cá nhân (người giảng)", "Người giảng: thái tuế và 天任 cùng sinh phù năm mệnh thì người đó được mùa; cùng khắc / "
          "rút khí thì mất.", 59, "以太岁宫、任星宫共同生扶年命宫为美", sach="MP-TXL"),
        d("L5M-DT-40", "被窃 · 玄武", "Bị trộm: cung 玄武 với cung năm mệnh, xét sinh khắc và trước sau.", 12, "被窃详玄武宫与命宫生克及前后可知矣",
          NT + " 「前后」 chưa lập (sách không nói tính thế nào). 玄武 vắng: D2.", "MP-TXL tr.pdf 58 用神之十四"),
        d("L5M-DT-41", "盗贼 · 天盘庚 入墓 空亡", "Giặc cướp thật hư, đến đi: xét 庚 thiên bàn nhập mộ, tuần không.", 12, "皆以天盘六庚入墓空亡断焉",
          "Sách không nói 墓 / 空 ứng thật hay hư: máy chỉ báo trạng thái (空亡 của can và của cung gộp một câu)."),
        d("L5M-DT-42", "攻城 · 开门 vào 3 / 5 / 7", "Đánh thành: 开门 vào cung 5, 3, 7 là dấu phá thành.", 12, "开门临中五三七之宫断之",
          phu="MP-TXL tr.pdf 59 用神之十九"),
        d("L5M-DT-43", "征战 (định vai)", "Chiến trận: 丙 và 天禽 là chủ tướng ta, khắc chế cung địch là nên.", 13, "丙奇天禽皆为主将",
          "Dòng nguồn của mục; sách không định nghĩa cung địch — người giảng lấy 天蓬, 庚 (L5M-DT-44)."),
        d("L5M-DT-44", "征战 · ta (禽, 丙) với địch (蓬, 庚) (người giảng)", "Người giảng: 天禽 chủ soái ta, 丙 đại tướng ta, 天蓬 chủ soái địch, "
          "庚 đại tướng địch; cung ta khắc cung địch là tốt, cung địch khắc cung ta là xấu.", 59, "禽星为我方主帅", sach="MP-TXL"),
        d("L5M-DT-45", "国运 · 太岁 với 四宫", "Vận nước: cách cục cung thái tuế, rồi xét sinh khắc xung hợp của nó với cung can giờ, 太乙, 天乙, 地乙.",
          13, "国运以太岁气运之神格局吉凶而详察之也", "Sinh khắc theo hành cung; xung hợp theo can minh (L3). Phần 「三传」: L5M-TT-01.",
          "MP-TXL tr.pdf 60 用神之廿一"),
        d("L5M-DT-46", "应期 · can địa dưới dụng thần", "Ứng kỳ đều ở kỳ nghi địa bàn dưới dụng thần (vd 生门 trên địa bàn 丙 thì ngày 丙 được "
          "tiền).", 13, "应期须看用神之下所值奇仪是之", "Câu liệt kê: mỗi mục có đúng một mốc ở cung dụng chính.",
          "MP-TXL tr.pdf 60 (ví dụ MP-DA-014, MP-DA-058)"),
        d("L5M-DT-47", "数目 · số theo ngũ hành", "Số lượng theo ngũ hành của can: 壬癸 1 6, 甲乙 3 8, 戊己 5 10, 丙丁 2 7, 庚辛 4 9; vượng thì "
          "nhiều, suy thì ít; vd thiên 癸 (6) trên địa 丁 (2) = 8.", 13, "数目多寡尽在五行",
          "D6 (sửa sau kiểm toán): lời Án = số Hà Đồ theo âm dương (壬1 癸6 甲3 乙8 丙7 丁2 戊5 己10 庚9 辛4), khớp ví dụ chú gốc 「癸六数，丁二数」 — máy hiện số của hành và số theo Án.",
          "MP-TXL tr.pdf 60 「贵在变通」"),
        d("L5M-DT-48", "来人 · phương với mệnh", "Người kia đến không: cung phương người đó với cung năm mệnh tương sinh thì ắt đến (câu ca); chú gốc "
          "thêm 「格局进茹，我和义」 thì 「财必然至」; mệnh sinh phương: người đến nhưng hao ta (「他来脱我终非喜」).", 13,
          "与命相生必至然", "D7: 「相生」 xét hai chiều; người dùng chọn cung phương. H4 (" + Q5 + "): 进茹 và 和义 hiện là cờ bổ trợ, không là điều "
          "kiện bắt buộc; chiều mệnh sinh phương không in trơn 「ắt đến」.", "MP-TXL tr.pdf 60 用神之廿二"),
        d("L5M-DT-49", "来人 · phương sinh mệnh + 和义 + 进茹 (người giảng)", "Người giảng: phương người kia sinh năm mệnh, môn – cung 和义, có "
          "进茹 (và 机铃) thì người ắt đến.", 60, "若是行人所在方位生助年命宫",
          "「机铃格」 chưa có trong máy (chưa thấy định nghĩa ở MP-LD, MP-TXL đã chép): chỉ xét 和义 + 进茹.", sach="MP-TXL"),
    ]
    # ---------------------------------------------------------------- lượt L5c (06/12/2026): 雜事篇 Xu Yếu, kmdg/l5_minh_phap_tap_su.py
    QC = "bao-cao/kiem-toan-ai/2026-12-06-l5c-minh-phap/QUYET_DINH.md"
    NHAT = "ChuaHoTro: câu hoặc chú dùng 「日局 / 日法 / 日盤地局」 — cần bàn Nhật gia Phi Bàn, chưa có nguồn (E1, " + QC + ")."
    TRA = "Tra tượng (luôn áp theo cấu trúc)."

    def z(ma, nho, nd, trang, khoa, gc="", phu="", tt=None):
        return dong(ma, nho, nd, trang, khoa, gc, phu, chu_de="L5M 雜事", sach="XY-H", trang_thai=tt or MAY,
                    nhap="trích tay 06/12/2026 (lượt L5c)")

    zs = [
        z("L5M-ZS-01", "天文 · 水火旺動", "Thủy (壬癸) và hỏa (丙丁) cùng 旺動: mưa không to, nắng không trong.", 16, "丙丁旺動癸壬旺",
          "E1: câu và chú không nói 日局 — máy áp bàn giờ như MP-LD 卜雨 / 问晴. 旺動 = can thiên bàn 旺動 (L3M-VS-01)."),
        z("L5M-ZS-02", "天文 · 日干宮生水火制", "Cung can ngày (日局) sinh thủy mà hỏa đến chế: mưa lắc rắc.", 16, "日生壬癸丙丁制", NHAT, tt=CHUA),
        z("L5M-ZS-03", "天文 · 火投水地 / 水入火鄉", "丙丁 vào cung 1, 6: nhiều mưa; 壬癸 vào cung 4, 9: nhiều nắng.", 17, "火投水地即丙丁入一六宫之謂也",
          "E1: câu và chú không nói 日局 — máy áp bàn giờ; can thiên bàn."),
        z("L5M-ZS-04", "天文 · 日法水火居旺", "日局 壬癸 ở cung vượng: mưa tuyết liền; 丙丁 ở cung vượng: hạn nắng.", (17, 18), "日法癸壬居在旺", NHAT,
          tt=CHUA),
        z("L5M-ZS-05", "天文 · 太陰振動, 元武當旬", "日局 địa bàn 太陰 旺動 có thủy trợ, 玄武 trong cục: trời âm u.", 18, "太陰振動多陰晦", NHAT, tt=CHUA),
        z("L5M-ZS-06", "风 · 輔星不動", "日局 thiên bàn 天輔 ở đất 死 / 四, cung can ngày và động hào chế: gió lặng.", 18, "輔星不動棲林鳥", NHAT, tt=CHUA),
        z("L5M-ZS-07", "风 · 白虎狂搖", "日盤 địa cục 白虎 ở đất 旺相, cung can ngày và động hào trợ: gió dữ.", 19, "白虎狂搖逐睡鴻", NHAT, tt=CHUA),
        z("L5M-ZS-08", "风 · 生輔制虎", "Cung can ngày (日局) sinh 天輔 chế 白虎: gió theo 輔; ngược lại theo 虎.", 19, "生輔制虎風觀輔", NHAT, tt=CHUA),
        z("L5M-ZS-09", "來意 · môn cung 时干", "Ý người đến xem môn ở cung can giờ: 休 hôn nhân, 死 ruộng đất bệnh tật, 伤 tranh đấu mất đồ, 杜 đi xa "
          "người mất, Trung 5 mưu cầu, 开 công danh kiện tụng, 惊 khẩu thiệt, 生 buôn bán cầu tài, 景 tin tức người đi.", (19, 20),
          "時干宮可以決人之來意", TRA),
        z("L5M-ZS-10", "來意 · thần cung 时干", "Thần ở cung can giờ: 直符 cầu người sang, 螣蛇 trừ tà, 太陰 việc âm tư, 六合 mai mối, 勾陳 tranh "
          "đánh, 太常 tiệc rượu, 朱雀 văn từ cãi vã, 白虎 võ bị, 玄武 trộm cắp, 九地 cầu đất tìm huyệt, 九天 dối trá.", (20, 21),
          "直符主攀高接貴", TRA + " Thần thiên bàn (như L4b F1)."),
        z("L5M-ZS-11", "功名 · 官星生命, 开门克命", "官星 (can khắc 时干) sinh mệnh dù 开门 khắc: nay chưa đỗ, sau còn hy vọng.", 21, "官星生我開門制",
          "E2: 官星 = cung có can thiên bàn thuộc hành khắc hành can thiên bàn cung 时干; mỗi cung xét riêng. Quan hệ theo hành cung (G2)."),
        z("L5M-ZS-12", "功名 · 官星克命, 开门生命", "官星 khắc mệnh dù 开门 sinh: nay thành danh may, sau e mất.", (21, 22), "官星尅我開門助", "E2."),
        z("L5M-ZS-13", "功名 / 词讼 · 开门迫 主客命", "开门 ở cung 主 (地乙), 客 (天乙) hoặc mệnh mà khắc cung (迫): danh không thành, kiện không thắng.",
          22, "主客迫宮開門遇", "E7: điều kiện HOẶC; 迫 = môn khắc cung (L3M-SK-03)."),
        z("L5M-ZS-14", "求财 · 財星生克命", "財星 (can bị 时干 khắc) sinh hoặc khắc mệnh: được tiền, dù 生门 rút khí.", (22, 23), "財星生尅生門泄", "E2."),
        z("L5M-ZS-15", "求财 · 財星值命", "財星 ở cung mệnh: có tiền, dù 生门 vô tình.", 23, "若也財星來値命", "E2."),
        z("L5M-ZS-16", "求财 · 生门財星协力, 旺動來尅", "生门 và 財星 vượng, cùng sinh / khắc mệnh: tiền nhanh, gấp bội; có cung 旺動 khắc thì lo hao "
          "tán tranh đoạt.", (23, 24), "生門財星値旺", "「値旺」 = cung 旺相 theo tháng; 「乘吉」 chưa xét. 動 = can thiên bàn 旺動 (E3)."),
        z("L5M-ZS-17", "求财 · 比肩劫财 với 时干", "Mệnh với 时干 là 比肩 / 劫财: dù được tiền cũng bị người chia.", 24, "命若是與時干有比肩劫財",
          "「命」 = can thiên bàn cung mệnh; cùng hành cùng âm dương = 比肩, khác = 劫财."),
        z("L5M-ZS-18", "行市 · 生门 tám bậc", "生门 ở cung 旺 / 相 / 胎: giá lên; 沒 / 死 / 四: giá xuống; 休 / 廢: bình.", 24, "生門值旺相胎宮",
          "E5: tám bậc theo 八節 (衍象 下 DT-H tr.pdf 21); câu ca in 「休生死四價錢衰」 (đã xem ảnh tr.pdf 24) không khớp tám bậc — máy theo lời chú.",
          "DT-H tr.pdf 21 「帝出乎震」 (衍象, cùng tác giả; đã xem ảnh 06/12/2026: 「乘旺相胎沒四廢休之法…相於前一，胎於前二」)"),
        z("L5M-ZS-19", "行市 · 生门 can âm / dương", "生门 gặp can âm: thu thịnh đông suy; can dương: xuân lên thu xuống.", (24, 25), "生門值五陰干",
          TRA + " H8 (" + Q5 + "): 「值」 không nói tầng — xét ngang nhau can thiên bàn và can địa bàn cung 生门 (can hiện trên bàn; 甲 ẩn "
          "không xét); hai tầng cùng âm dương thì một nhãn, khác nhau thì nhãn 两层相反."),
        z("L5M-ZS-20", "行市 · 財星旺動 / 衰朽", "財星 旺動: giá lên; 財星 suy: giá xuống.", 25, "財星旺動亦主行市升長",
          "動 = can thiên bàn 旺動 (E3); 衰 = 沒死四休廢 tám bậc (E6)."),
        z("L5M-ZS-21", "行市 · 財旺月生八節慶", "財 旺相, tháng sinh / trợ, tiết trợ: giá lên rất mạnh.", 25, "財星旺相而月令生扶",
          "E6: 月 = chi tháng, 節 = hành cung 八節 đương lệnh, so với hành 財 (can); sinh / trợ gồm cùng hành."),
        z("L5M-ZS-22", "行市 · 財衰月刑八節制", "財 suy, tháng khắc, tiết khắc: giá xuống không đáy.", 26, "財星衰四而月令刑害", "E6: 刑害 = khắc (ước lệ)."),
        z("L5M-ZS-23", "行市 · 財動月刑八節害", "財 động, tháng khắc, tiết khắc: nay lên rồi xuống ngay.", 26, "財神旺動而月令刑害", "E6."),
        z("L5M-ZS-24", "行市 · 財衰節生月令助", "財 suy, tiết trợ, tháng sinh: nay nguy, sau thịnh.", (26, 27), "財神衰休而月令生扶", "E6."),
        z("L5M-ZS-25", "行市 · 財動月生八節尅", "財 động, tiết khắc, tháng sinh: xuống rồi lên lại.", 27, "財神旺動而節氣尅制", "E6."),
        z("L5M-ZS-26", "行市 · 財動節生月令泄", "財 động, tiết sinh, tháng rút khí (財 sinh tháng): lên rồi xuống lại.", 27, "財神旺動而節氣生扶", "E6."),
        z("L5M-ZS-27", "病 · 生门無氣生, 死门有氣克", "生门 vô khí sinh mệnh, 死门 hữu khí khắc mệnh: chữa khó.", 28, "生門無氣生命",
          "E5: 有氣 = cung đóng 旺相 theo tháng, 無氣 = 休囚死; 「旺」 = 有氣, 「殆」 = 無氣 (chú)."),
        z("L5M-ZS-28", "病 · 生门有氣生, 死门無氣克", "生门 hữu khí sinh mệnh, 死门 vô khí khắc mệnh: bệnh nặng vẫn nên chữa.", (28, 29), "生門有氣生命",
          "E5."),
        z("L5M-ZS-29", "病 · 冲在命前, 死门克", "天冲 ở trước cung mệnh, 死门 khắc mệnh: khó mong khỏi.", 29, "天沖在命宮之前",
          "E4: 命前 = cung kế cung mệnh trên vòng 帝出乎震 (衍象 下 tr.pdf 21; mệnh ở 5: dương như 8, âm như 2); khắc theo hành cung."),
        z("L5M-ZS-30", "病 · 死门在命前, 冲克", "死门 ở trước cung mệnh, 天冲 khắc mệnh: đại hạn.", 29, "死門在命宮之前", "E4."),
        z("L5M-ZS-31", "病 · 冲芮死克脱命", "天冲, 天芮, 死门 đều khắc / rút khí mệnh: dù 时干 sinh cũng khó chữa.", 30, "天沖，天芮，死門三宮尅脫年命"),
        z("L5M-ZS-32", "病 · 冲芮死生命", "天冲, 天芮, 死门 đều sinh / trợ mệnh: dù 时干 khắc cũng không lo.", 30, "況又逢天沖芮死來生者乎",
          "助 gồm cùng hành."),
        z("L5M-ZS-33", "病 · 病死動生", "諸象 khắc mệnh nhưng cung động sinh mệnh: phần nhiều không chết.", (30, 31), "偶而動爻來生",
          "E3: 動爻 = cung có can thiên bàn 旺動, mỗi cung xét riêng; 諸象 = 天冲, 天芮, 死门. H9 (" + Q5 + "): 「諸象」 = đa số — ít nhất 2 / 3 "
          "tượng khắc / rút khí mệnh, tượng còn lại không sinh / trợ mệnh."),
        z("L5M-ZS-34", "病 · 病生動尅", "諸象 sinh mệnh nhưng cung động khắc mệnh: lại nhiều nguy.", 31, "不宜動爻來尅泄諸生之氣",
          "E3. H9: ít nhất 2 / 3 tượng sinh / trợ mệnh, tượng còn lại không khắc / rút khí mệnh."),
        z("L5M-ZS-35", "病 · 動生被尅", "Cung động sinh mệnh nhưng bị 諸象 khắc: sinh không thật.", 31, "動爻生命，本爲至吉",
          "E3; vế 「動爻無力」 chưa xét. H9: ít nhất 2 / 3 tượng khắc cung động, tượng còn lại không sinh nó."),
        z("L5M-ZS-36", "病 · 動尅罹侵", "Cung động khắc mệnh nhưng bị 諸象 khắc lại: khắc không thật, bệnh tự lui.", 32, "動爻尅命，本爲至否",
          "E3; vế 「動爻無力」 chưa xét. H9 như L5M-ZS-35."),
        z("L5M-ZS-37", "病 · 化 / 合", "Suy gọi là 化, vượng gọi là 合: 化 thì theo hóa mà giải, 合 thì theo hợp mà kéo dài.", 32, "衰者謂之化",
          "E8: không nói 化 / 合 của cái gì với cái gì; 「有權」 không định nghĩa.", tt=CHUA),
        z("L5M-ZS-38", "病 · 月干宫克命, 節氣克", "Cung can tháng khắc mệnh: còn chữa được; tiết khí cũng khắc: chữa không hiệu quả.", 33,
          "月干宮尅命", "節氣 = hành cung 八節 đương lệnh (E6); can tháng Giáp theo V13."),
        z("L5M-ZS-39", "病 · 月干宫生命, 節氣生", "Cung can tháng sinh mệnh: chịu thuốc; tiết khí cũng sinh: không thuốc cũng khỏi.", 33, "月干宮生命",
          "E6."),
        z("L5M-ZS-40", "病 · 愈期 / 死期", "Ngày khỏi xem nơi 生门 lâm, ngày nguy xem nơi 死门 lâm; cung 时干 sinh mệnh là mốc khỏi, khắc mệnh là "
          "mốc nguy.", (33, 34), "當看生宮之所臨，以定愈期",
          "「所臨」 = can địa bàn ở cung môn đóng (như 应期 MP-LD L5M-DT-46). Mốc 愈期 / 死期: luôn áp theo cấu trúc."),
        z("L5M-ZS-41", "病 · 死狀 theo can", "Can 甲乙 chết treo, 壬癸 chết đuối, 庚辛 chết đường, 戊己 sập đổ, 丙丁 lửa.", 34, "甲乙懸梁林內死",
          "E8: không nói lấy can của cung nào, can 甲 ẩn xử thế nào.", tt=CHUA),
        z("L5M-ZS-42", "鬼祟 · tượng ở cung 螣蛇", "Ma quỷ xem cung 螣蛇: can (甲乙 treo cổ / rừng, 壬癸 nước, 庚辛 đường sá, 戊己 đói rét / tường "
          "đổ, 丙丁 lửa / rượu), môn 開休生傷 dương / 杜景死驚 âm, vượng trẻ / suy già, tượng sao và môn.", (35, 36), "家鬼祟之作怪，螣蛇之所臨",
          TRA + " Can, sao thiên bàn; vượng suy = cung theo tháng."),
        z("L5M-ZS-43", "巫醫 · 芮, 螣蛇, 生门", "Thầy thuốc xem cung 天芮, thầy cúng xem cung 螣蛇 (theo môn); tính thuốc xem can ở 生门.", 36,
          "欲問醫之賢愚。須觀天芮宮分", TRA + " Sách không cho bảng môn → giỏi / dở, hành → hàn / nhiệt: máy in môn, can, hành."),
        z("L5M-ZS-44", "行人 · gần: 天乙", "Người đi gần: can dưới 天乙 hợp / xung định ngày về.", 37, "以天乙所臨奇儀沖合決之歸期",
          TRA + " 「所臨奇儀」 = can địa bàn ở cung."),
        z("L5M-ZS-45", "行人 · xa: 六合", "Người đi xa: can dưới 六合 và vượng suy định ngày về.", 37, "以六合所臨奇儀衰旺決之歸期",
          TRA + " Sách không nói vượng thì sớm hay muộn."),
        z("L5M-ZS-46", "行人 · không biết đi đâu", "Không biết đi phương nào: xét cung mệnh và phương các cung sinh / khắc cung mệnh.", 37,
          "又詳其生尅命宮者在於何地", "Vế 「臨生臨旺。值合值沖」, 「時刻在處」 chưa lập."),
        z("L5M-ZS-47", "走失 · môn ứng súc vật + 六合", "Gia súc lạc: 开 ngựa, 死 trâu bò, 休 lợn, 生 chó, 杜 gà, 惊 dê, kèm 六合.", 38,
          "占走失，則以開馬", TRA),
        z("L5M-ZS-48", "失物 · môn ứng đồ + 財星", "Mất đồ: 景 giấy tờ, 生 của quý, 开 vàng ngọc, 死 xe cộ vải vóc, kèm 財星.", 38, "僅以景文書",
          TRA),
        z("L5M-ZS-49", "走失 / 失物 · 向我背我", "Hướng về ta thì được, quay lưng thì mất.", 38, "向我者得，背我者失",
          "E9: sách không định nghĩa 向 / 背 — không lập.", tt=CHUA),
        dong("L5M-ZS-50", "出行 · 所往之方 với 命宮",
             "Đi xa: xét phương sẽ đi với cung năm mệnh — phương sinh hoặc phù (cùng hành) cung mệnh là tốt, khắc hoặc rút khí "
             "(mệnh sinh phương) là không tốt; mệnh khắc phương sách không nói.", 63, "察所往之方與命宮損益決之",
             "LL-5 (10/12/2026): phép xem hướng xuất hành của Minh Pháp trong gợi ý hướng (kmdg/loi_luan_minh_phap.py), áp cho từng "
             "hướng; vế 「遞生我者爲吉，遞尅我者爲否」 (sinh / khắc qua trung gian) chưa lập. Câu ca: 「出行須把正時量…生命爲吉尅命否，"
             "臨方與我仔猜詳」.", chu_de="L5M 雜事", sach="XY-H", nhap="trích tay 10/12/2026 (lượt LL-5)"),
    ]
    ds = kd + ck + qh + lt + vs + uk + dt + zs + dong_sd()
    # Trong mỗi chủ đề, sách chủ đạo (MP-LD) đứng trước sách tham khảo (kiem_quy_tac); thứ tự chủ đề giữ như trên
    thu_tu = list(dict.fromkeys(d["chu_de"] for d in ds))
    return sorted(ds, key=lambda d: (thu_tu.index(d["chu_de"]), d["sach"] != "MP-LD"))


DONG_L5M = lap()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    loi = 0
    for d in DONG_L5M:
        ok = khoa_co_that(d["sach"], d["vi_tri"], d["khoa_tra"])
        if ok is not True:
            loi += 1
            print("KHÓA KHÔNG THẤY", d["ma"], d["vi_tri"], d["khoa_tra"], ok)
    print(len(DONG_L5M), "dòng;", loi, "khóa chưa khớp")

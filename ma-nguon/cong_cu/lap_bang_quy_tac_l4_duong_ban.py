"""Các dòng quy tắc L4 Dương Bàn (Chuyển Bàn) theo Thần Kỳ Chi Môn (TKCM) và Khai Ngộ Chi Môn (KNCM): mã L4D-….

Lượt 2 của KE_HOACH_L3_L5_DUONG_BAN (12/11/2026). `lap_bang_quy_tac_l4.py` nối DONG_DB vào cuối quy-tac/quy_tac_L4.csv
(các dòng Phi Bàn giữ nguyên). Trang in: TKCM = tr.pdf − 20, KNCM = tr.pdf − 28. Trong mỗi chủ đề, dòng TKCM
(sách chủ đạo) đứng trước dòng KNCM (kiem_quy_tac.py kiểm).
Chữ bảng 十干克应, 八门克应 lấy từ quy-tac/_bang-l4-duong-ban/*.json (đã soát với ảnh 12/11/2026); khóa tra của các dòng bảng
được chọn bằng máy: cụm chữ đầu tiên của nhóm ô mà kiem_quy_tac.khoa_co_that tìm thấy liền ở đúng trang trong bản OCR.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kiem_quy_tac import chuan, khoa_co_that  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "quy-tac" / "_bang-l4-duong-ban"
LECH = {"TKCM": 20, "KNCM": 28}
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh "
A_TK = ANH + "tr.pdf 142–149 [in 122–129] (12/11)"
A_BM = ANH + "tr.pdf 149–154 [in 129–134] (12/11)"
A_CC = ANH + "tr.pdf 154–165 [in 134–145] (12/11)"
A_KK = ANH + "tr.pdf 133–147 [in 105–119] (12/11)"
A_KC = ANH + "tr.pdf 147–153 [in 119–125] (12/11)"
MAY = "Có vị trí (khóa khớp máy)"
DUYET = "anh Dũng duyệt 12/11/2026 sau khi đo trên lời tác giả hai sách và 1.080 bàn (bao-cao/luot-2-l4-duong-ban/do_l4.py)"
C9 = "戊乙丙丁己庚辛壬癸"
MON = "开休生伤杜景死惊"
TEN_MON = dict(zip(MON, ("Khai", "Hưu", "Sinh", "Thương", "Đỗ", "Cảnh", "Tử", "Kinh")))
TEN_CAN = dict(zip(C9, ("Mậu", "Ất", "Bính", "Đinh", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")))


def dong_db(ma, chu_de, chu_de_nho, noi_dung, sach, trang, khoa, trang_thai, ghi_chu="", nguon_phu="", bien_the="",
            gia_tri_bien_the=""):
    a, b = (trang if isinstance(trang, tuple) else (trang, trang))
    vi_tri = f"tr.pdf {a}" if a == b else f"tr.pdf {a}–{b}"
    trang_in = str(a - LECH[sach]) if a == b else f"{a - LECH[sach]}–{b - LECH[sach]}"
    return {"ma": ma, "tang": "L4", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": "Dương Bàn", "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu, "trang_thai": trang_thai,
            "ghi_chu": ghi_chu, "nhap_goc": "trích tay 12/11/2026"}


def khoa_may(sach, trang, cac_loi, dai=9):
    """Cụm `dai` chữ đầu tiên (bỏ dấu câu) trong các lời của nhóm ô mà bản OCR có liền ở đúng trang."""
    a, b = trang
    vt = f"tr.pdf {a}–{b}" if a != b else f"tr.pdf {a}"
    for loi in cac_loi:
        s = re.sub(r"[，。、；：！？“”‘’（）()《》\s/＋+]", "", loi)
        for i in range(0, max(1, len(s) - dai + 1)):
            k = s[i:i + dai]
            if len(chuan(k)) >= min(dai, 6) and khoa_co_that(sach, vt, k, lech=0) is True:
                return k
    raise ValueError(f"không tìm được khóa cho {sach} {vt}")


def doc(ten):
    return json.loads((NGUON / ten).read_text(encoding="utf-8"))


QUD = "L4D quy ước chung"
KUD = "L4D thập can khắc ứng"
MUD = "L4D bát môn khắc ứng"
CCD = "L4D cát cách"
HCD = "L4D hung cách"


def dong_bang():
    """Dòng của ba bảng: 9 dòng TKCM theo can trên, 9 dòng KNCM theo nhóm (1)–(9), 8 dòng bát môn."""
    tk = [d for d in doc("tkcm_thap_can.json") if "tren" in d]
    kn = [d for d in doc("kncm_thap_can.json") if "tren" in d]
    bm = [d for d in doc("tkcm_bat_mon.json") if d.get("loai") in ("mon", "can")]
    ra_tk, ra_kn, ra_bm = [], [], []
    for i, c in enumerate(C9, 1):
        ds = [d for d in tk if d["tren"] == c]
        tr = (min(d["tr_pdf"] for d in ds), max(d["tr_pdf"] for d in ds))
        ten = " · ".join(f"{d['tren']}加{d['duoi']} {d['ten'] or '(sách không đặt tên)'}" for d in ds)
        ra_tk.append(dong_db(
            f"L4D-KU-0{i}", KUD, f"Thiên bàn {TEN_CAN[c]} ({c}) trên 9 can địa bàn (TKCM)",
            f"Chín ô {c}加X, tên theo sách: {ten}. Lời đoán nguyên văn từng ô ở kmdg/l4_duong_ban_bang.py.",
            "TKCM", tr, khoa_may("TKCM", tr, [d["loi"] for d in ds]), A_TK,
            "Tên mặc định của V42 (a). Ô sách không đặt tên thì hệ thống để tên rỗng, tên của KNCM ghi ở phần tên khác.",
            "", "V42", "a"))
    thu = {c: j for j, c in enumerate(C9)}
    for i in range(1, 10):
        ds = [d for d in kn if min(thu[d["tren"]], thu[d["duoi"]]) + 1 == i]
        tr = (min(d["tr_pdf"] for d in ds), max(d["tr_pdf"] for d in ds))
        ten = " · ".join(f"{d['tren']}/{d['duoi']} {d.get('ten_moi') or d['ten']}" + (f" (tên cũ {d['ten']})" if d.get("ten_moi") else "")
                         for d in ds)
        ra_kn.append(dong_db(
            f"L4D-KK-0{i}", KUD, f"Nhóm ({i}) của KNCM: {TEN_CAN[C9[i - 1]]} ({C9[i - 1]}) với chính nó và các can sau ({len(ds)} ô)",
            f"Các ô theo thứ tự sách (can trên / can dưới), tên theo KNCM: {ten}. Lời nguyên văn từng ô ở kmdg/l4_duong_ban_bang.py.",
            "KNCM", tr, khoa_may("KNCM", tr, [d["loi"] for d in ds]), A_KK,
            "Tên của V42 (b). KNCM tr.pdf 133: tên cách đặt từ phía Giáp, cát hung là tương đối, phải theo dụng thần — hệ thống "
            "chép chữ xếp loại của sách (吉格, 凶格…) vào ghi chú, không tự gán cát hung."
            + (" Hai tên tác giả đề nghị đổi: 己/丁 「地户朱雀」 (tên cũ 朱雀入墓), 庚/丁 「金屋藏娇」 (tên cũ 亭亭之格)." if i == 4 else ""),
            "", "V42", "b"))
    for i, m in enumerate(MON, 1):
        ds = [d for d in bm if d["mon"] == m]
        tr = (min(d["tr_pdf"] for d in ds), max(d["tr_pdf"] for d in ds))
        ra_bm.append(dong_db(
            f"L4D-MU-0{i}", MUD, f"{TEN_MON[m]} môn ({m}门): 8 ô môn với môn, 9 ô môn với can",
            f"Mười bảy ô {m}加X (X: 8 môn 开休生伤杜景死惊 và 9 can 戊乙丙丁己庚辛壬癸). Lời đoán nguyên văn từng ô ở "
            "kmdg/l4_duong_ban_bang.py.",
            "TKCM", tr, khoa_may("TKCM", tr, [f"{d['mon']}加{d['voi']}{d['loi']}" for d in ds], 8), A_BM,
            ("Ô 休加壬 và 休加癸 sách in gộp một câu 「休加壬、癸：阴人词讼牵连」. " if m == "休" else "")
            + "KNCM không có bảng này, chỉ dẫn sang TKCM (KNCM tr.pdf 132)."))
    return ra_tk, ra_kn, ra_bm


def cc(ma, ten_nho, noi_dung, trang, khoa, ghi_chu="", nguon_phu="", bt="", gt="", sach="TKCM", chu_de=CCD):
    return dong_db(ma, chu_de, ten_nho, noi_dung, sach, trang, khoa, A_CC if sach == "TKCM" else A_KC, ghi_chu, nguon_phu, bt, gt)


def hc(*a, **k):
    return cc(*a, chu_de=HCD, **k)


def lap():
    ra_tk, ra_kn, ra_bm = dong_bang()
    qu = [
        dong_db("L4D-QU-01", QUD, "Nghĩa của 「X加Y」",
                "「X加Y」 (cũng viết X＋Y, X/Y) là can thiên bàn X ở cung có can địa bàn Y. Giáp ẩn dưới lục nghi nên bảng chỉ có 9 can; "
                "can Giáp của một trụ lấy nghi tuần thủ của chính trụ đó (V13).",
                "TKCM", 142, "十个天干在天盘和地盘相遇后的各种克应关系", A_TK,
                "Lời tác giả: 851 / 851 cặp đọc được ở hai sách đều là can thiên bàn trên can địa bàn của cung sách ghi (TKCM 409, KNCM 442).",
                "KNCM tr.pdf 133 [in 105] 「一般均以天盘三奇六仪为客，地盘三奇六仪为主」"),
        dong_db("L4D-QU-02", QUD, "Khôn 2 có hai can địa bàn",
                "Can địa bàn Trung 5 gửi Khôn 2 nên can thiên bàn ở Khôn 2 tạo cặp với cả hai can địa bàn; hai cặp ngang nhau. "
                "Trung 5 không xét riêng.",
                "TKCM", 168, "辛加庚为“白虎出力”", MAY,
                "Ví dụ TKCM tr.pdf 168: 「辛加癸为“天牢华盖”…辛加庚为“白虎出力”」 ở Khôn 2. Lời tác giả dùng cặp với can Trung 5 gửi 57 câu "
                "(TKCM 23, KNCM 34); " + DUYET + ".",
                "KNCM tr.pdf 121 [in 93] 「于是就形成了庚+丙」"),
        dong_db("L4D-QU-04", QUD, "「门加门」 và 「门加干」",
                "「门加门」: môn đang ở cung trên môn gốc của cung đó (Khôn 2: 死门). 「门加干」: sách không nói lớp; hệ thống hiện cả môn với can "
                "thiên bàn lẫn môn với can địa bàn, ghi rõ lớp.",
                "TKCM", 149, "门加门、门加三奇六仪和门加宫", A_BM,
                "Đo 33 câu 「门加干」 của tác giả: 15 câu chỉ khớp can địa bàn, 12 câu chỉ khớp can thiên bàn, 6 câu khớp cả hai; cùng ví dụ "
                "TKCM tr.pdf 248 có 「惊加戊」 (địa bàn) lẫn 「杜加戊」 (thiên bàn). 「门加门」: 40 / 41 câu khớp môn gốc của cung. " + DUYET
                + ". Phần 「门加宫」 sách không in bảng riêng: dùng nhãn môn lâm cung của L3 (L3D-MC-02).",
                "TKCM tr.pdf 248 [in 228] 「惊加戊主损财」"),
        dong_db("L4D-QU-03", QUD, "Cung có hai cặp khắc ứng: cặp chính, cặp tham khảo",
                "Cung có Thiên Nhuế và Thiên Cầm có hai can thiên bàn. Sao nào là Trực Phù hoặc mang dụng thần thì cặp của sao đó là "
                "chính, cặp kia tham khảo. Hệ thống hiện mọi cặp; gắn 'chính' / 'tham khảo' khi Nhuế hoặc Cầm là Trực Phù "
                "(240 / 1.080 bàn), còn lại ghi 'chưa phân' (phần 'mang dụng thần' do tầng L5 quyết).",
                "KNCM", (407, 408), "则主要看天禽星落宫所形成的克应关系", MAY,
                "Lời tác giả dùng cả hai cặp: cặp của Thiên Cầm 92 câu; khi Nhuế hoặc Cầm là Trực Phù, gọi cặp của sao Trực Phù "
                "31 câu, cặp của sao kia 24 câu; " + DUYET + "."),
        dong_db("L4D-QU-05", QUD, "Lớp can khi câu không nói lớp; không tự gán cát hung",
                "Câu định nghĩa cách không nói thiên bàn hay địa bàn (三奇升殿, 奇游禄位, 三诈, 五假, 三奇之灵, 风遁, 神遁, 鬼遁…) thì "
                "xét can thiên bàn. Tên cách đặt từ phía Giáp; cát hung là tương đối, phải theo dụng thần: L4 chỉ gọi tên và chép lời, "
                "không cộng cát hung.",
                "KNCM", 133, "吉凶都是相对的", A_KK,
                "Tôi tự chọn lớp thiên bàn (12/11/2026): các câu ví dụ gọi 升殿, 真诈, 地假, 人遁 đều khớp can thiên bàn; 1 câu TKCM tr.pdf 375 "
                "dùng 丙 địa bàn cho 真诈 đã có mã lệch in_nghi_sai ở đáp án.",
                "KNCM tr.pdf 133 [in 105] 「一般均以天盘三奇六仪为客」"),
    ]
    K = "thiên bàn"
    cat = [
        cc("L4D-CC-01", "青龙返首 (龙回首)", f"Mậu {K} trên Bính địa bàn. Gặp môn khắc cung, hoặc địa bàn là Chấn 3 (Tý Mão hình), thì việc cát thành hung "
           "(hệ thống ghi thành điều kiện hiệu lực).", (154, 155), "则吉事变凶", "KNCM gọi 龙回首, xếp 第一吉格.",
           "KNCM tr.pdf 133 [in 105] 「龙回首」"),
        cc("L4D-CC-02", "飞鸟跌穴 (鸟跌穴)", f"Bính {K} trên Mậu địa bàn.", 155, "天盘丙奇加地盘甲子戊", "",
           "KNCM tr.pdf 134 [in 106] 「鸟跌穴」"),
        cc("L4D-CC-03A", "天遁", f"Bính {K} trên Đinh địa bàn, cùng Sinh môn. Ô khắc ứng 丙加丁 ghi 「得三吉门为天遁」 nên Khai, Hưu cũng nhận, có ghi chú. "
           "Tam kỳ nhập mộ hoặc cát môn bị bức thì khó như ý (điều kiện hiệu lực chung của chín độn, KNCM tr.pdf 148).",
           155, "门盘生门，地盘丁奇", "Ví dụ TKCM tr.pdf 267 gọi 天遁 với Khai môn.",
           "TKCM tr.pdf 144 [in 124] 「得三吉门为天遁」 | KNCM tr.pdf 147 [in 119] 「又临生门吉门」 | KNCM tr.pdf 148 [in 120] 「以上九遁，虽都为吉格」"),
        cc("L4D-CC-03B", "地遁", f"Ất {K} trên Kỷ địa bàn, cùng Khai môn. Ô khắc ứng 乙加己 ghi 「得生、开二吉门为地遁」 nên Sinh môn cũng nhận, có ghi chú.",
           155, "门盘开门，地盘六己", "", "TKCM tr.pdf 143 [in 123] 「得生、开二吉门为地遁」"),
        cc("L4D-CC-03C", "人遁", f"Đinh {K}, Hưu môn, thần Thái Âm cùng cung; địa bàn là can nào cũng được.", 155, "门盘休门，神盘太阴",
           "KNCM viết 「人遁：丁/乙」 (thêm Ất địa bàn): giá trị (b) của V43. Ví dụ KNCM tr.pdf 255 gọi 人遁 khi Đinh trên Mậu nên mặc định "
           "theo TKCM (anh Dũng duyệt 12/11/2026). Ô khắc ứng 丁加乙 của TKCM cũng tên 「人遁吉格」: đó là tên ô, không phải cách này.",
           "KNCM tr.pdf 147 [in 119] 「又得休门吉门、太阴吉神」", "V43", "a"),
        cc("L4D-CC-03D", "风遁", f"Ất {K}, một trong ba cát môn (Khai, Hưu, Sinh), ở Tốn 4.", 155, "地盘为巽四宫"),
        cc("L4D-CC-03E", "云遁", f"Ất {K} trên Tân địa bàn, cùng một trong ba cát môn.", 155, "得云精之蔽"),
        cc("L4D-CC-03F", "龙遁", f"Ất {K}, một trong ba cát môn, ở Khảm 1 hoặc trên Quý địa bàn.", 155, "一宫或六癸"),
        cc("L4D-CC-03G", "虎遁", f"Ất {K} trên Tân địa bàn ở Cấn 8, cùng Hưu hoặc Sinh môn; hoặc Canh {K} cùng Khai môn ở Đoài 7.", 155,
           "都称为虎遁"),
        cc("L4D-CC-03H", "神遁", f"Bính {K}, Sinh môn, thần Cửu Thiên cùng cung.", 156, "神盘九天"),
        cc("L4D-CC-03I", "鬼遁", f"Đinh {K}, Đỗ môn, thần Cửu Địa cùng cung; hoặc Đinh, Khai môn, Cửu Địa.", 156, "开门合九地"),
        cc("L4D-CC-04", "三奇得使 theo TKCM", f"Ất {K} trên Kỷ hoặc Tân; Bính trên Mậu hoặc Canh; Đinh trên Nhâm hoặc Quý. Tác giả nêu ý riêng: "
           "phải có môn Trực Sử cùng cung mới dùng được (hệ thống ghi chú có hay không).", 156, "天盘丁奇加临地盘甲辰",
           "Giá trị (b) của V38: 496 / 1.080 bàn. Chính tác giả nêu 4 / 6 cặp trùng hung cách; KNCM sửa lại (L4D-CC-04K).", "", "V38", "b"),
        cc("L4D-CC-05", "玉女守门", "Cung môn Trực Sử rơi vào có Đinh địa bàn. Sách kê 6 giờ: 庚午, 己卯, 戊子, 丁酉, 丙午, 乙卯.", (156, 157),
           "所落之宫正遇地盘丁奇", "Hệ thống tính theo định nghĩa (136 / 1.080 bàn).", "KNCM tr.pdf 148 [in 120] 「正遇地盘丁奇」"),
        cc("L4D-CC-06", "三奇贵人升殿", f"Ất {K} ở Chấn 3 (日出扶桑); Bính ở Ly 9 (月照端门); Đinh ở Đoài 7 (星见西方).", 157, "丙奇到离宫，为月照端门",
           "", "KNCM tr.pdf 149 [in 121] 「丙奇到9宫，为月照端门」"),
        cc("L4D-CC-07", "天显时格 (天辅大吉时)", "Ngày Giáp, Kỷ giờ 甲子, 甲戌; ngày Ất, Canh giờ 甲申; ngày Bính, Tân giờ 甲午; ngày Đinh, Nhâm giờ 甲辰; "
           "ngày Mậu, Quý giờ 甲寅 — tức mọi giờ Giáp. Phục ngâm mà không hung.", 157, "乙、庚日的甲申时",
           "Danh sách của TKCM trùng đúng mọi giờ Giáp theo Ngũ Thử độn; KNCM nói thẳng 「实际上就是六甲之时」. 8 / 8 câu ví dụ khớp.",
           "KNCM tr.pdf 149 [in 121] 「实际上就是六甲之时」"),
        cc("L4D-CC-08A", "真诈", f"Ba cát môn + tam kỳ {K} + thần Thái Âm cùng cung.", 157, "三吉门合三奇上乘太阴者，叫真诈"),
        cc("L4D-CC-08B", "休诈", f"Ba cát môn + tam kỳ {K} + thần Lục Hợp.", 157, "上乘六合者，叫休诈"),
        cc("L4D-CC-08C", "重诈", f"Ba cát môn + tam kỳ {K} + thần Cửu Địa.", 157, "上乘九地者，叫重诈"),
        cc("L4D-CC-09A", "天假", f"Cảnh môn + tam kỳ {K} + Cửu Thiên. Ngũ giả kỵ môn bức và nhập mộ (điều kiện hiệu lực).", 158, "上乘九天，叫天假",
           "", "TKCM tr.pdf 157 [in 137] 「五假忌迫墓」"),
        cc("L4D-CC-09B", "地假 theo TKCM", f"Đỗ môn + Đinh / Kỷ / Quý {K} + Cửu Địa hoặc Thái Âm hoặc Lục Hợp.", 158, "均叫地假",
           "Mặc định của V39 (ngược nguyên tắc theo KNCM, vì số đo): câu ví dụ duy nhất TKCM tr.pdf 287 「杜门合丁奇、六合为地假吉格」 dùng "
           "Lục Hợp; 148 / 1.080 bàn; " + DUYET + ".", "", "V39", "a"),
        cc("L4D-CC-09C", "人假", f"Kinh môn + Nhâm {K} + Cửu Thiên.", 158, "上乘九天，叫人假"),
        cc("L4D-CC-09D", "神假 theo TKCM", f"Thương môn + Đinh / Kỷ / Quý {K} + Cửu Địa (又叫物假); cùng trang nêu thuyết khác: + Lục Hợp gọi 物假.",
           158, "上乘九地，叫神假", "Giá trị (b) của V40: 43 / 1.080 bàn.", "", "V40", "b"),
        cc("L4D-CC-09E", "鬼假", f"Tử môn + Đinh / Kỷ / Quý {K} + Cửu Địa.", 158, "上乘九地，叫鬼假"),
        cc("L4D-CC-10", "三奇之灵", f"Tam kỳ {K}, một trong bốn cát thần (Thái Âm, Lục Hợp, Cửu Địa, Cửu Thiên), một trong ba cát môn cùng cung.",
           158, "各有其一，共临其方位", "Chỉ TKCM có."),
        cc("L4D-CC-11", "奇游禄位", f"Ất {K} ở Chấn 3, Bính ở Tốn 4, Đinh ở Ly 9; hợp ba cát môn (điều kiện hiệu lực).", 158, "为本禄之位",
           "", "KNCM tr.pdf 149 [in 121] 「均为其禄地」"),
        cc("L4D-CC-12", "欢怡", f"Tam kỳ {K} ở cung có nghi tuần thủ trên địa bàn.", 158, "三奇临六甲值符之宫为欢怡",
           "Sách không nói lớp; đọc 「六甲值符之宫」 là cung tuần thủ địa bàn như bộ Chỉ Quy (390 / 1.080 bàn; đọc là cung sao Trực Phù: "
           "120 bàn). Không có câu ví dụ; " + DUYET + "."),
        cc("L4D-CC-13", "奇仪相合", f"Ất {K} trên Canh, Bính trên Tân, Đinh trên Nhâm (奇合); Mậu trên Quý, nghi tuần thủ {K} ở cung Trực Phù trên Kỷ "
           "(仪合). Được cát môn thì có tượng hòa giải (điều kiện hiệu lực).", 158, "戊癸、甲己为仪合",
           "Chiều theo TKCM tr.pdf 170 (chỉ nêu kỳ / nghi thiên bàn trên can hợp ở địa bàn): 360 / 1.080 bàn; hai chiều như Chỉ Quy "
           "là 571 bàn, sách không viết; " + DUYET + ".", "TKCM tr.pdf 170 [in 150] 「天盘乙奇临地盘六庚，乙庚合」"),
        cc("L4D-CC-14", "门宫和义", "Môn sinh cung là 和, cung sinh môn là 义; gặp cát môn thì mọi việc cát (điều kiện hiệu lực). Lấy từ L3D-MC-01.",
           158, "遇吉门凡事都吉", "Trang này in ngược 和 / 义 (宫生门为和); theo tr.pdf 135, 162 và KNCM tr.pdf 80 như đã duyệt ở lượt 1."),
        cc("L4D-CC-04K", "三奇得使 theo KNCM", f"Tam kỳ {K} cùng cung với môn Trực Sử; địa bàn là can nào cũng được.", 148, "只要门盘是值使门",
           "Mặc định của V38: 352 / 1.080 bàn; câu ví dụ duy nhất (KNCM tr.pdf 301: Đinh trên Mậu ở cung Trực Sử, 「丁奇遇值使门，还应按三奇得使"
           "吉格来断」) khớp; " + DUYET + ".", "KNCM tr.pdf 301 [in 273] 「还应按三奇得使吉格来断」", "V38", "a", sach="KNCM"),
        cc("L4D-CC-09BK", "地假 theo KNCM", f"Đỗ môn + Đinh / Kỷ / Quý {K} + Cửu Địa.", 149, "九地，叫地假", "Giá trị (b) của V39: 36 / 1.080 bàn.",
           "", "V39", "b", sach="KNCM"),
        cc("L4D-CC-09DK", "神假 theo KNCM", f"Thương môn + Đinh / Kỷ / Quý {K} + Lục Hợp.", (149, 150), "为神假",
           "Mặc định của V40 (hai sách khác nhau thì theo KNCM viết sau): 44 / 1.080 bàn; không có câu ví dụ; " + DUYET + ".",
           "", "V40", "a", sach="KNCM"),
    ]
    hung = [
        hc("L4D-HC-01", "青龙逃走 (龙逃走)", f"Ất {K} trên Tân địa bàn.", (158, 159), "天盘乙奇，加地盘六辛"),
        hc("L4D-HC-02", "白虎猖狂 (虎猖狂)", f"Tân {K} trên Ất địa bàn.", 159, "天盘六辛，加地盘乙奇"),
        hc("L4D-HC-03", "朱雀投江 (雀投江)", f"Đinh {K} trên Quý địa bàn.", 159, "天盘丁奇，加地盘六癸"),
        hc("L4D-HC-04", "腾蛇夭矫 (蛇夭矫)", f"Quý {K} trên Đinh địa bàn.", 159, "天盘六癸，加地盘丁奇",
           "Chữ 夭 trên ảnh không phân biệt được với 天 (kiểu chữ đậm); chép 夭 theo tên thường gặp."),
        hc("L4D-HC-05", "荧入太白 (荧入白, 火入金乡)", f"Bính {K} trên Canh địa bàn.", 159, "天盘丙奇，加地盘六庚"),
        hc("L4D-HC-06", "太白入荧 (白入荧)", f"Canh {K} trên Bính địa bàn.", 159, "天盘六庚，加地盘丙奇"),
        hc("L4D-HC-07", "大格", f"Canh {K} trên Quý địa bàn.", (159, 160), "叫大格"),
        hc("L4D-HC-08", "上格 (小格, 移荡格)", f"Canh {K} trên Nhâm địa bàn.", 160, "又名移荡格"),
        hc("L4D-HC-09", "刑格", f"Canh {K} trên Kỷ địa bàn.", 160, "故名刑格"),
        hc("L4D-HC-10", "奇格 (合格, 贼格, 破格)", f"Canh {K} trên tam kỳ địa bàn: trên Ất là 合格, trên Bính là 贼格, trên Đinh là 破格.", 160,
           "又称合格", "Chỉ TKCM có."),
        hc("L4D-HC-11", "伏宫格", f"Canh {K} trên Mậu địa bàn (即庚加戊).", 160, "所以叫伏宫格",
           "Đọc đúng chữ 「即庚加戊」, không theo nghi tuần thủ của giờ: 15 / 15 câu tác giả gọi 伏宫 / 飞宫 đều là Canh với Mậu, 14 câu "
           "trong đó nghi tuần thủ không phải Mậu; 119 / 1.080 bàn (theo nghi tuần thủ: 142 bàn, chỉ khớp 1 / 15 câu); " + DUYET + ".",
           "KNCM tr.pdf 403 [in 375] 「只叫伏宫格即可」"),
        hc("L4D-HC-12", "飞宫格", f"Mậu {K} trên Canh địa bàn (即戊加庚).", 160, "所以叫飞宫格", "Như L4D-HC-11; 121 / 1.080 bàn.",
           "KNCM tr.pdf 403 [in 375] 「只叫飞宫格即可」"),
        hc("L4D-HC-13", "岁格 (年格)", f"Canh {K} trên can địa bàn trùng can năm.", 160, "加地盘年干",
           "Trụ Giáp lấy nghi tuần thủ của chính trụ đó (V13). 年 / 月 / 日 / 时格: 33 / 36 câu của hai sách khớp.",
           "KNCM tr.pdf 150 [in 122] 「分别称为年格、月格、日格、时格」"),
        hc("L4D-HC-14", "月格", f"Canh {K} trên can địa bàn trùng can tháng.", (160, 161), "加地盘月干"),
        hc("L4D-HC-15", "日格 (伏干格)", f"Canh {K} trên can địa bàn trùng can ngày.", 161, "所以又叫“伏干格”"),
        hc("L4D-HC-16", "飞干格", f"Can ngày ở {K} trên Canh địa bàn.", 161, "故叫飞干格"),
        hc("L4D-HC-17", "时格", f"Canh {K} trên can địa bàn trùng can giờ.", 161, "加地盘时干"),
        hc("L4D-HC-18", "六仪击刑", "Lấy từ L3: nghi thiên bàn theo bảng 6 cung, cặp thiên trên địa, nghi địa bàn (L3D-KH-01…03, phạm vi theo V36).",
           161, "六仪击刑极凶"),
        hc("L4D-HC-19", "三奇入墓", "Lấy từ L3D-NM-01 (cung theo V37; phân 墓 / 库 theo L3D-NM-06).", (161, 162), "三奇入墓，百事不宜"),
        hc("L4D-HC-20", "三奇受刑 (三奇受制)", "Lấy từ L3D-TC-01, L3D-TC-02.", 162, "故又叫三奇受刑或三奇受制"),
        hc("L4D-HC-21", "时干入墓", "Lấy từ L3D-NM-05 (V35).", 162, "即为时干丙入墓"),
        hc("L4D-HC-22", "门迫", "Môn khắc cung, lấy từ L3D-MC-01; ghi rõ cát môn hay hung môn bị bức.", (162, 163), "吉门被迫吉不就"),
        hc("L4D-HC-23", "伏吟", "Sao phục ngâm, môn phục ngâm của cả bàn (L3D-PP-01). Giờ thiên hiển (giờ Giáp) phục ngâm không hung.", 163,
           "天显时，伏吟一般不凶", "", "KNCM tr.pdf 152 [in 124] 「伏吟利主」"),
        hc("L4D-HC-24", "反吟", "Sao phản ngâm, môn phản ngâm của cả bàn (L3D-PP-02).", (163, 164), "特别是门反吟更为不利", "",
           "KNCM tr.pdf 153 [in 125] 「反吟利客」"),
        hc("L4D-HC-25", "悖格", f"Bính {K} trên nghi tuần thủ địa bàn; nghi tuần thủ {K} (cung Trực Phù) trên Bính địa bàn; Bính trên can địa bàn "
           "trùng can năm, tháng, ngày, giờ. Được ba cát môn thì dùng được (điều kiện hiệu lực).", 164, "或丙加年、月、日、时干之上",
           "Đọc 「地盘值符」 là nghi tuần thủ trên địa bàn (130 / 1.080 bàn), 「天盘值符」 là nghi tuần thủ thiên bàn ở cung Trực Phù (136 bàn). "
           "Câu ví dụ: 1 câu khớp vế can tháng (KNCM tr.pdf 315); " + DUYET + ".",
           "KNCM tr.pdf 152 [in 124] 「丙加六甲值符，或六甲值符加丙」"),
        hc("L4D-HC-26", "天网四张", f"Quý {K} trên Quý địa bàn, ở mọi giờ. Lưới thấp (cung 1–4) / lưới cao (cung 6–9) theo V41.", (164, 165),
           "才能叫“天网四张”",
           "Câu 「只有甲寅旬中癸亥时，才会出现」 của TKCM không đúng với cách xoay bàn: Quý trên Quý có ở 240 / 1.080 bàn (giờ Quý Hợi 18 bàn); "
           "9 / 9 câu tác giả gọi tên cách đều là Quý trên Quý, chỉ 2 câu ở giờ Quý Hợi. Lưới cao / thấp: TKCM nêu hai thuyết trái nhau "
           "không chọn, mặc định theo KNCM; " + DUYET + ".",
           "KNCM tr.pdf 146 [in 118] 「四宫为网低，受困更重」", "V41", "a"),
        hc("L4D-HC-27", "五不遇时", "Can giờ khắc can ngày và cùng âm dương (10 giờ: 甲日庚午, 乙日辛巳, 丙日壬辰, 丁日癸卯, 戊日甲寅, 己日乙丑, 庚日丙子, "
           "辛日丁酉, 壬日戊申, 癸日己未).", 165, "而且必须是阳克阳、阴克阴",
           "Khác bộ Chỉ Quy (không xét âm dương: 24 / 120 tổ hợp, ở đây 12). 13 / 13 câu ví dụ khớp.",
           "KNCM tr.pdf 153 [in 125] 「而且必须是阳干克阳干，阴干克阴干」"),
        hc("L4D-HC-16K", "年 / 月 / 时干加庚", f"Can năm, tháng hoặc giờ ở {K} trên Canh địa bàn (can ngày: 飞干格, L4D-HC-16).", 150,
           "地盘是庚", "KNCM mở rộng 飞干格 của TKCM ra cả bốn trụ; nếu việc cần ngăn trở thì hung thành cát (L5).", sach="KNCM"),
    ]
    tk_qu = [d for d in qu if d["sach"] == "TKCM"]
    kn_qu = [d for d in qu if d["sach"] == "KNCM"]
    return tk_qu + kn_qu + ra_tk + ra_kn + ra_bm + cat + hung


DONG_DB = lap()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    loi = 0
    for d in DONG_DB:
        ok = khoa_co_that(d["sach"], d["vi_tri"], d["khoa_tra"])
        if ok is not True:
            loi += 1
            print("KHÓA KHÔNG THẤY", d["ma"], d["sach"], d["vi_tri"], d["khoa_tra"])
    print(len(DONG_DB), "dòng;", loi, "khóa chưa khớp")

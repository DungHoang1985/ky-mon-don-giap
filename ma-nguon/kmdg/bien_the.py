# -*- coding: utf-8 -*-
"""Biến thể là tham số có tên (CLAUDE.md quy tắc 3; KHUNG mục 3).

Mỗi giá trị có mã chữ (a, b, …) đúng như quy-tac/bien_the.csv và nguồn (sách · trang). Thuật toán chỉ đọc giá trị
qua ThamSo, không viết cứng một lựa chọn nào. Test test_bien_the.py đối chiếu bảng dưới với bien_the.csv.

Khai báo các biến thể dùng ở L0–L5 Phi Bàn, L1–L2 Chuyển Bàn, L3 Dương Bàn (V33–V37), L4 Dương Bàn (V38–V43), L3 Minh Pháp (V44–V45), L5 Dương Bàn (V46, lượt 4a), phép 括囊 (V47) và năm Giáp Minh Pháp (V48, anh Dũng chốt 07/12/2026) bản 1. V7 (âm lịch) chỉ dùng cho Âm Bàn, chưa cần.
Mỗi biến thể ghi cơ chế lập bàn mà nó áp dụng (co_che): đầu ra của một cơ chế chỉ hiện biến thể của cơ chế đó, và chọn
giá trị khác mặc định cho biến thể của cơ chế khác thì báo ChuaHoTro (kiem_ap_dung) thay vì lặng lẽ bỏ qua.
"""
from dataclasses import dataclass, field, fields, replace

from .loi import ChuaHoTro

PHI_BAN, CHUYEN_BAN = "phi_ban", "chuyen_ban"  # tên cơ chế lập bàn ở đầu vào công khai (GHEP_WEB_TRACH_NHAT mục 3 điều 1)
CA_HAI = (PHI_BAN, CHUYEN_BAN)
# Hệ luận giải (trục D) mà một biến thể riêng của tầng L3–L5 thuộc về (05/12/2026, L3 Minh Pháp): Phi Bàn cổ (Kỳ Môn Chỉ Quy)
# và Minh Pháp cùng chạy trên bàn Phi Bàn, nên chặn theo cơ chế (kiem_ap_dung) không đủ: biến thể của hệ này chọn khác mặc
# định khi chạy hệ kia thì báo ChuaHoTro (ThamSo.kiem_he).
HE_PHI_BAN_CO, HE_MINH_PHAP, HE_DUONG_BAN = "phi_ban_co", "minh_phap", "duong_ban"
TEN_HE = {HE_PHI_BAN_CO: "Phi Bàn cổ (Kỳ Môn Chỉ Quy)", HE_MINH_PHAP: "Minh Pháp", HE_DUONG_BAN: "Dương Bàn"}
HE_MAC_DINH = {PHI_BAN: HE_PHI_BAN_CO, CHUYEN_BAN: HE_DUONG_BAN}  # hệ luận giải đầu ra JSON hiện có của mỗi cơ chế


@dataclass(frozen=True)
class GiaTri:
    mo_ta: str
    nguon: str


@dataclass(frozen=True)
class BienThe:
    ma: str
    ten: str
    mac_dinh: str
    trang_thai: str
    gia_tri: dict = field(default_factory=dict)  # mã chữ -> GiaTri
    co_che: tuple = (PHI_BAN,)                   # cơ chế lập bàn mà biến thể áp dụng
    he: tuple = ()                               # hệ luận giải mà biến thể áp dụng; () = mọi hệ chạy trên cơ chế đó


BIEN_THE = {b.ma: b for b in [
    BienThe("V3", "Phi Bàn khi can giờ rơi vào Trung 5", "a", "Mặc định theo sách chủ đạo", {
        "a": GiaTri("Trực Phù, thần Trực Phù đặt thẳng ở Trung 5, không ký cung; Trực Sử tới 5 cũng đặt ở 5",
                    "CQ tr.pdf 107 [in 92]"),
    }),
    BienThe("V4", "Thứ tự rải môn trong Phi Bàn", "a", "Mặc định theo sách chủ đạo", {
        "a": GiaTri("9 môn có Trung môn (休死伤杜中开惊生景), luôn bay thuận", "CQ tr.pdf 101 [in 86], 245 [in 230]"),
        "b": GiaTri("Bát Môn không Trung môn, dương thuận âm nghịch", "CQ tr.pdf 25 [in 10]"),
    }),
    BienThe("V5", "Ranh giới ngày", "a", "Đã quyết 05/11/2026 (anh Dũng); (b) khóa 15/11/2026 (anh Dũng), xem DA_KHOA", {
        "a": GiaTri("23:00, đầu giờ Tý; giờ Tý trọn thuộc ngày mới",
                    "KNCM tr.in 69, 226, 229; CQ tr.pdf 77–183 (mỗi ngày bắt đầu giờ Tý); TKCM tr.in 89"),
        "b": GiaTri("00:00; giờ 23–24 vẫn thuộc ngày dương lịch đang có — ĐÃ KHÓA 15/11/2026, chọn thì báo chưa hỗ trợ "
                    "(cách tính can giờ 23–24 không có nguồn)", "KHUNG mục 3"),
    }, CA_HAI),
    BienThe("V6", "Giờ dùng để lập bàn", "a", "Mặc định tạm 05/11/2026 (anh Dũng); sách chủ đạo không nêu", {
        "a": GiaTri("giờ đồng hồ (giờ hành chính nơi xem)", "KHUNG mục 3"),
        "b": GiaTri("giờ địa phương trung bình (UTC + kinh độ / 15)", "KHUNG mục 3; KNCM tr.in 380"),
        "c": GiaTri("giờ chân thái dương (giờ địa phương + phương trình thời gian)",
                    "KHUNG mục 3; công thức: Meeus, Astronomical Algorithms, bản 2 (1998), chương 25 và 28"),
    }, CA_HAI),
    BienThe("V13", "Định vị can Giáp", "a", "Đã duyệt 04/11/2026", {
        "a": GiaTri("nghi tuần thủ riêng của từng Giáp: Giáp Tý Mậu, Giáp Tuất Kỷ, …", "TKCM tr.pdf 339; MP-LD tr.3, 22"),
        "b": GiaTri("mọi Giáp lấy Mậu", "MP-TXL tr.pdf 45"),
    }, CA_HAI),
    BienThe("V17", "Phi Bàn: chiều bay cửu tinh ở âm độn", "a", "Đã duyệt 04/11/2026", {
        "a": GiaTri("luôn dời thuận đều theo số Lạc Thư ở cả hai độn", "CQ tr.pdf 95, 143; CQ tr.pdf 245 [in 230]"),
        "b": GiaTri("dương thuận, âm nghịch (thứ tự sao đảo ở âm độn)", "CQ tr.pdf 25 [in 10]"),
    }),
    BienThe("V25", "Phi Bàn: ám can khi can giờ là Ất/Đinh", "a", "Đã duyệt 04/11/2026", {
        "a": GiaTri("phép thường cho mọi giờ: can giờ ở cung Trực Sử, bay vòng 9 can 甲…壬 theo độn",
                    "CQ tr.pdf 252 [in 237], 256 [in 241]"),
        "b": GiaTri("giờ Ất/Đinh: can giờ vào Trung 5, bay theo thứ tự Nghi Kỳ, dương thuận âm nghịch "
                    "(suy đoán của Lưu Kim Lượng)", "CQ tr.pdf 267 [in 252]"),
    }),
    BienThe("V26", "Phi Bàn: cung tam kỳ nhập mộ", "a", "Đã duyệt 05/11/2026", {
        "a": GiaTri("Ất ở Khôn 2, Bính ở Càn 6, Đinh ở Cấn 8", "CQ tr.pdf 39 [in 24], 200 [in 185]"),
        "b": GiaTri("như (a), thêm Ất ở Càn 6", "CQ tr.pdf 22 [in 7] (câu ca Yên Ba Điếu Tẩu)"),
        "c": GiaTri("Ất ở Càn 6 thay Khôn 2; Bính ở Càn 6; Đinh ở Cấn 8", "CQ tr.pdf 199 [in 184] (lời chú bài phú Vũ Hầu)"),
    }),
    BienThe("V27", "Phi Bàn: vượng suy cửu tinh", "a", "Đã duyệt 05/11/2026 (anh Dũng chọn mặc định)", {
        "a": GiaTri("câu ca Yên Ba Điếu Tẩu, lấy sao làm 'ta'; tháng 3, 6, 9, 12 là tháng Thổ", "CQ tr.pdf 23 [in 8]"),
        "b": GiaTri("bảng 4 mùa như can, môn, thần, cung", "CQ tr.pdf 222 [in 207]"),
    }),
    BienThe("V28", "Phi Bàn: điều kiện Cửu độn", "a", "Đã duyệt 05/11/2026", {
        "a": GiaTri("lời giải từng độn quyển 3", "CQ tr.pdf 31–33 [in 16–18]"),
        "b": GiaTri("câu ca 九遁歌 (nhân, địa, long, hổ, quỷ độn khác (a); phong, vân độn lấy như (a))",
                    "CQ tr.pdf 31 [in 16]"),
    }),
    BienThe("V29", "Phi Bàn L5: nghĩa của 「天乙」 trong các mục chiêm", "a", "Đã duyệt 05/11/2026 (anh Dũng)", {
        "a": GiaTri("Trực Sử; mục có chú gần thì theo chú",
                    "CQ tr.pdf 59 [in 44] chú ① 「天乙即值使也」; CQ tr.pdf 57 [in 42] chú ① 「即值使，俱仿此」; "
                    "vd 16 tr.pdf 261 「值使为帘官」"),
        "b": GiaTri("thiên can giờ (cung có can giờ trên thiên bàn)", "CQ tr.pdf 65 [in 50] chú ① 「此天乙乃时干也」"),
        "c": GiaTri("sao dưới Trực Phù (sao địa bàn ở cung Trực Phù)", "CQ tr.pdf 57 [in 42] 「值符下临之星为天乙」"),
        "d": GiaTri("Trực Phù", "CQ tr.pdf 22 [in 7] 「天乙之神所在宫…假令值符居离位」"),
    }),
    # Sửa 11/12/2026 (anh Dũng chốt "theo đúng chữ sách", bao-cao/luot-v30/): V30 chỉ áp cho vai sách ghi 「年命日干」, 「本命」, 「病人日干」,
    # 「行人年命」… (can SINH của đúng người đó). Vai sách ghi 「日干」 trơn = can ngày lúc lập bàn (tru:日), không thuộc V30. (a) không còn
    # lấy tạm can ngày lập bàn khi chưa nhập: báo thiếu đầu vào (CQ38-15: thay lặng lẽ làm máy ra ngược kết cục thật).
    BienThe("V30", "Phi Bàn L5: 「年命日干」, 「本命」, 「病人日干」… — can sinh của người trong việc", "a",
            "Đã duyệt 05/11/2026; sửa theo chữ sách 11/12/2026 (anh Dũng)", {
        "a": GiaTri("can năm sinh / can ngày sinh của đúng người sách nói (người hỏi, người bệnh, người đi xa…), nhập vào; chưa nhập thì "
                    "câu cần nó báo thiếu đầu vào (không thay)",
                    "CQ tr.pdf 59 [in 44] 「以病人日干为主」, chú 「八字内之日干」; vd 13 tr.pdf 258 「本命日干辛」, vd 15 tr.pdf 260 "
                    "「年命日干庚」"),
        "b": GiaTri("can ngày lập bàn (cách cũ trước 11/12/2026, chỉ khi người dùng chọn)",
                    "không có câu sách cho vai can sinh; giữ để so sánh (CQ38-15: bàn ví dụ ra ngược kết cục thật)"),
    }),
    BienThe("V31", "Phi Bàn L5: tướng của 「八将会门」 (8 tướng 阳将)", "a", "Đã duyệt 08/11/2026 (anh Dũng)", {
        "a": GiaTri("8 tướng 阳将 值符 腾蛇 太阴 六合 白虎 玄武 九地 九天: 值符 ở cung Trực Phù thiên bàn (Trực Phù ở 5 "
                    "gửi 2, tôi suy ra), xếp qua vòng 坎1 艮8 震3 巽4 离9 坤2 兑7 乾6, dương độn thuận, âm độn ngược "
                    "(tôi suy ra theo 九神 「阴遁逆布」 CQ tr.pdf 19)",
                    "CQ tr.pdf 201 [in 186] 「以八将值符加于天上本将六甲旬头而行」; ví dụ CQ tr.pdf 194 [in 179] "
                    "「是腾蛇会伤门」; CQ tr.pdf 19 [in 4]"),
        "b": GiaTri("thần thiên bàn in trong sơ đồ (9 thần Phi Bàn); thần ngoài 8 tướng (勾陈, 朱雀, 太常) không có tướng",
                    "CQ tr.pdf 76–183 [in 61–168] (sơ đồ quyển 14–31; tr.pdf 84 cung 7 in 常)"),
    }),
    # ---- Chuyển Bàn (KE_HOACH_L2_CHUYEN_BAN mục 3, 11: anh Dũng chốt 09/11/2026 chỉ lập trình mặc định TKCM của V1, V2, V20;
    # giá trị khác khai kèm nguồn, chọn thì l2_chuyen_ban báo ChuaHoTro)
    BienThe("V1", "Chuyển Bàn: Trung 5 (Thiên Cầm) ký cung nào", "a", "Mặc định theo sách chủ đạo; đã duyệt 09/11/2026", {
        "a": GiaTri("luôn ký Khôn 2, cả dương lẫn âm độn; Thiên Cầm và can Trung 5 đi cùng Thiên Nhuế",
                    "TKCM tr.pdf 446 [in 426] 「中五宫一律寄坤二宫」; TKCM tr.pdf 115 [in 95]; KNCM tr.pdf 63 [in 35]"),
        "b": GiaTri("dương độn ký Cấn 8, âm độn ký Khôn 2", "TKCM tr.pdf 438 [in 418] (chỉ thuật lại, không nêu thuật toán)"),
        "c": GiaTri("ký tứ duy theo Tứ Lập (Tích Mạnh)", "TKCM tr.pdf 438 [in 418] (chỉ thuật lại, không nêu thuật toán)"),
        "d": GiaTri("dương theo Tử môn Khôn 2, âm theo Sinh môn Cấn 8", "CQ tr.pdf 19 [in 4] 「中土寄、阳死阴生」"),
    }, (CHUYEN_BAN,)),
    BienThe("V2", "Chuyển Bàn: tên bát thần", "a", "Mặc định theo sách chủ đạo; đã duyệt 09/11/2026", {
        "a": GiaTri("白虎, 玄武 ở cả hai độn; 勾陈, 朱雀 ẩn bên dưới",
                    "TKCM tr.pdf 70 [in 50], 113 [in 93], 140–141 [in 120–121]; KNCM tr.pdf 407 [in 379]"),
        "b": GiaTri("dương độn 勾陈, 朱雀; âm độn 白虎, 玄武 (chỉ đổi tên, vị trí như a)", "BTDT §2849"),
    }, (CHUYEN_BAN,)),
    BienThe("V20", "Chuyển Bàn: bát thần theo thiên bàn hay địa bàn", "a", "Đã duyệt 04/11/2026; 09/11/2026", {
        "a": GiaTri("thiên bàn: thần 值符 theo sao Trực Phù, đổi từng giờ",
                    "TKCM tr.pdf 141 [in 121] 「我们只用天盘八神」, 446 [in 426] 「一律用天盘八神」; KNCM tr.pdf 86 [in 58]"),
        "b": GiaTri("địa bàn: 10 giờ dời 1 cung (Lưu Quảng Bân)", "TKCM tr.pdf 438 [in 418] (chỉ thuật lại, không nêu thuật toán)"),
    }, (CHUYEN_BAN,)),
    BienThe("V32", "Tháo Bổ: lúc đổi tiết khi định cục", "a", "Đã duyệt 09/11/2026 (anh Dũng)", {
        "a": GiaTri("đúng giờ:phút giao tiết",
                    "KNCM tr.pdf 96–97 [in 68–69] 「16时12分以前应该用阳遁三局」; KNCM tr.pdf 402 [in 374] 「以交节时刻为准」"),
        "b": GiaTri("từ đầu thời thần (giờ 2 tiếng) có giao tiết; chỉ đổi tiết dùng để định cục, tứ trụ vẫn đổi đúng giờ:phút",
                    "TKCM tr.pdf 97–101 [in 77–81] (4 ví dụ đếm số thời thần)"),
    }, (CHUYEN_BAN,)),
    # ---- L3 Dương Bàn (KE_HOACH_L3_L5_DUONG_BAN mục 5, 6; anh Dũng duyệt 11/11 và 12/11/2026). V35 chỉ lập trình mặc định.
    BienThe("V33", "Dương Bàn: vượng suy cửu tinh dùng cho câu luận", "a", "Đã duyệt 11/11/2026 (anh Dũng)", {
        "a": GiaTri("theo cung sao rơi vào (L3 vẫn hiện cả theo tháng lẫn theo cung)",
                    "KNCM tr.pdf 67 [in 39] 「九星的旺相休囚废，应以落宫为主来判断，兼看月令」"),
        "b": GiaTri("theo tháng", "TKCM tr.pdf 180 [in 160] 「八门、九星的旺衰则主要按月令、节气来断」"),
    }, (CHUYEN_BAN,)),
    BienThe("V34", "Dương Bàn: ngũ hành của thần 值符", "a", "Đã duyệt 11/11/2026 (anh Dũng: hai sách khác nhau thì theo KNCM)", {
        "a": GiaTri("Mộc (Giáp Mộc)", "KNCM tr.pdf 84 [in 56] 「也应该属于东方甲木的性质」"),
        "b": GiaTri("Thổ", "TKCM tr.pdf 140 [in 120] 「它具有戊、己中央土的性质」"),
    }, (CHUYEN_BAN,)),
    BienThe("V35", "Dương Bàn: thời can nhập mộ", "a", "Đã duyệt 11/11/2026 (anh Dũng: KNCM tự nói sửa thì theo KNCM)", {
        "a": GiaTri("can giờ trên thiên bàn rơi cung mộ của nó, ở mọi giờ; phân 墓 / 库 theo vượng suy tháng",
                    "KNCM tr.pdf 151 [in 123] 「不局限于戊戌、己丑、丙戌、丁丑、壬辰、癸未六个时辰」"),
        "b": GiaTri("chỉ 6 giờ 戊戌, 己丑, 丙戌, 丁丑, 壬辰, 癸未 (hai cách đọc: bất kể cung, hoặc phải đúng cung mộ)",
                    "TKCM tr.pdf 162 [in 142] (định nghĩa theo cung, chỉ nêu 6 ví dụ)"),
    }, (CHUYEN_BAN,)),
    BienThe("V36", "Dương Bàn: phạm vi lục nghi kích hình", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("mọi nghi thiên bàn theo bảng 6 cung, 3 cặp thiên trên địa (辛/辛, 壬/壬, 庚/癸) và nghi địa bàn ở cung hình",
                    "KNCM tr.pdf 150 [in 122]; TKCM tr.pdf 194 [in 174] 「地盘壬在巽4宫为六仪击刑」"),
        "b": GiaTri("mọi nghi thiên bàn và 3 cặp thiên trên địa",
                    "KNCM tr.pdf 150 [in 122] 「天盘与地盘三奇六仪之间也可以形成击刑格」"),
        "c": GiaTri("chỉ nghi thiên bàn theo bảng 6 cung", "KNCM tr.pdf 150 [in 122] 「古籍中只讲六甲落宫形成的六个击刑格」"),
        "d": GiaTri("chỉ nghi Trực Phù trên thiên bàn", "TKCM tr.pdf 161 [in 141] 「天盘值符，加地盘与值符相刑的宫」"),
    }, (CHUYEN_BAN,)),
    BienThe("V37", "Dương Bàn: cung Ất kỳ nhập mộ", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("Ất ở Càn 6 và Khôn 2; Bính ở Càn 6; Đinh ở Cấn 8", "TKCM tr.pdf 161 [in 141] 「或坤二宫」"),
        "b": GiaTri("Ất chỉ ở Càn 6; Bính ở Càn 6; Đinh ở Cấn 8", "KNCM tr.pdf 151 [in 123] 「乙奇落乾6宫（入戌墓）」"),
    }, (CHUYEN_BAN,)),
    # ---- L4 Dương Bàn (KE_HOACH_L3_L5_DUONG_BAN lượt 2; anh Dũng duyệt 12/11/2026 sau khi đo). Mọi giá trị đều lập trình.
    BienThe("V38", "Dương Bàn: điều kiện Tam kỳ đắc sứ (三奇得使)", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("tam kỳ thiên bàn cùng cung với môn Trực Sử, địa bàn là can nào cũng được",
                    "KNCM tr.pdf 148 [in 120] 「无论地盘六仪如何，只要门盘是值使门，就为“三奇得使”」"),
        "b": GiaTri("6 cặp kỳ trên nghi: Ất trên Kỷ / Tân, Bính trên Mậu / Canh, Đinh trên Nhâm / Quý",
                    "TKCM tr.pdf 156 [in 136] 「天盘乙奇加临地盘甲戌己或甲午辛」"),
    }, (CHUYEN_BAN,)),
    BienThe("V39", "Dương Bàn: thần của Địa giả (地假)", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("Đỗ môn + Đinh / Kỷ / Quý + Cửu Địa hoặc Thái Âm hoặc Lục Hợp",
                    "TKCM tr.pdf 158 [in 138] 「上乘九地或太阴或六合，均叫地假」"),
        "b": GiaTri("Đỗ môn + Đinh / Kỷ / Quý + Cửu Địa", "KNCM tr.pdf 149 [in 121] 「上乘九地，叫地假」"),
    }, (CHUYEN_BAN,)),
    BienThe("V40", "Dương Bàn: thần của Thần giả (神假)", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("Thương môn + Đinh / Kỷ / Quý + Lục Hợp", "KNCM tr.pdf 149–150 [in 121–122] 「上乘六合，为神假」"),
        "b": GiaTri("Thương môn + Đinh / Kỷ / Quý + Cửu Địa (thuyết khác trong cùng trang: Lục Hợp, gọi 物假)",
                    "TKCM tr.pdf 158 [in 138] 「上乘九地，叫神假（又叫物假）」"),
    }, (CHUYEN_BAN,)),
    BienThe("V41", "Dương Bàn: lưới cao / thấp của Thiên võng tứ trương (天网四张)", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("cung 1–4 lưới thấp, bị khốn nặng hơn; cung 6–9 lưới cao, bò ra được",
                    "KNCM tr.pdf 146 [in 118] 「如果落入一、二、三、四宫为网低，受困更重」"),
        "b": GiaTri("cung 1–4 lưới thấp, bò ra được; cung 6–9 lưới cao, không dùng được (thuyết thứ nhất TKCM thuật lại, không chọn)",
                    "TKCM tr.pdf 165 [in 145] 「落一、二、三、四宫为网低，可匍匐而出」"),
    }, (CHUYEN_BAN,)),
    BienThe("V42", "Dương Bàn: tên ô thập can khắc ứng (十干克应)", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("tên của Thần Kỳ Chi Môn; tên của Khai Ngộ Chi Môn ghi ở phần tên khác",
                    "TKCM tr.pdf 142–149 [in 122–129]"),
        "b": GiaTri("tên của Khai Ngộ Chi Môn, kể cả hai tên tác giả đề nghị đổi (己加丁 「地户朱雀」, 庚加丁 「金屋藏娇」); "
                    "tên của Thần Kỳ Chi Môn ghi ở phần tên khác",
                    "KNCM tr.pdf 133–146 [in 105–118]; tr.pdf 141–142 [in 113–114] 「不妨改名为“地户朱雀”格」"),
    }, (CHUYEN_BAN,)),
    BienThe("V43", "Dương Bàn: điều kiện Nhân độn (人遁)", "a", "Đã duyệt 12/11/2026 (anh Dũng)", {
        "a": GiaTri("Đinh thiên bàn + Hưu môn + Thái Âm, địa bàn là can nào cũng được",
                    "TKCM tr.pdf 155 [in 135] 「天盘丁奇（星奇），门盘休门，神盘太阴」; ví dụ KNCM tr.pdf 255 [in 227]"),
        "b": GiaTri("Đinh trên Ất + Hưu môn + Thái Âm", "KNCM tr.pdf 147 [in 119] 「人遁：丁/乙」"),
    }, (CHUYEN_BAN,)),
    # ---- L3 Minh Pháp (quy-tac/nhap_L3_minh_phap.md; anh Dũng chốt 16/11/2026 điểm 3: mặc định theo nguyên văn MP-LD, phép
    # của bài giảng MP-TXL làm giá trị b). Chạy trên bàn Phi Bàn nhưng chỉ cho hệ Minh Pháp.
    BienThe("V44", "Minh Pháp: lục nghi kích hình (击刑)", "a", "Đã duyệt 16/11/2026 (anh Dũng)", {
        "a": GiaTri("6 vị theo nguyên văn: Mậu ở Chấn 3, Kỷ ở Khôn 2, Canh ở Cấn 8, Tân ở Ly 9, Nhâm và Quý ở Tốn 4",
                    "MP-LD tr.pdf 17 「六仪击刑更为凶」"),
        "b": GiaTri("9 vị của bài giảng: thêm Kỷ ở Cấn 8, Canh ở Tốn 4, Quý ở Khôn 2",
                    "MP-TXL tr.pdf 63 [in 61] 「三戊九辛二癸己，四壬癸庚八庚己」"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
    BienThe("V45", "Minh Pháp: thập can nhập mộ (入墓)", "a", "Đã duyệt 16/11/2026 (anh Dũng)", {
        "a": GiaTri("theo chính ngũ hành: Giáp Ất ở Khôn 2; Bính Đinh Mậu Kỷ ở Càn 6; Canh Tân ở Cấn 8; Nhâm Quý ở Tốn 4",
                    "MP-LD tr.pdf 16 「即如丙丁加乾六，甲乙二宫坤墓诀」"),
        "b": GiaTri("theo âm dương can: Giáp Quý ở Khôn 2; Ất Bính Mậu ở Càn 6; Canh Đinh Kỷ ở Cấn 8; Nhâm Tân ở Tốn 4",
                    "MP-TXL tr.pdf 63 [in 61] 「另一种是天干阴阳入墓」"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
    # ---- L5 Dương Bàn, mục dụng thần theo việc (lượt 4a, 05/12/2026; QUYET_DINH việc khác câu M1, Claude chọn sau đo máy và
    # kiểm toán Gemini + Claude Sonnet theo lời anh Dũng giao): sách không định nghĩa 阳门 / 阴门, chỉ có nhãn trong ví dụ.
    BienThe("V46", "Dương Bàn: cửa dương / cửa âm (阳门 / 阴门, đoán giới tính thai)", "a",
            "Claude chọn 05/12/2026 (kiểm toán AI, anh Dũng giao)", {
        "a": GiaTri("theo cung gốc của cửa: 休生伤杜 (gốc 1, 8, 3, 4) dương, 景死惊开 âm — khớp 4 / 4 nhãn của tác giả",
                    "TKCM tr.pdf 218 [in 198] 「但杜门却为阳门」 (cùng nhãn ở tr.pdf 212, 213, 216)"),
        "b": GiaTri("theo quẻ gốc của cửa: 开休生伤 dương, 杜景死惊 âm",
                    "TKCM tr.pdf 220 [in 200] 「今临开门为阳门」 (ví dụ của 王建国)"),
    }, (CHUYEN_BAN,)),
    # ---- L2 Minh Pháp, phép 括囊 (lượt 0c, 06/12/2026; bao-cao/luot-0c-minh-phap): MP-TXL có hai phép lập bàn, 鸣法 (= máy
    # Phi Bàn mặc định, khớp MP-LD) và 括囊 = V19 b + V24 b + V47 b, khớp 7 / 7 bàn ví dụ MP-TXL đủ 13 yếu tố mỗi cung.
    # V19, V24 anh Dũng duyệt 04/11/2026 (bảng bien_the.csv); V47 tách riêng để một tham số không mang hai nghĩa.
    BienThe("V19", "Minh Pháp: chiều bay cửu tinh và cửu môn ở âm độn", "a", "Đã duyệt 04/11/2026", {
        "a": GiaTri("luôn thuận (鸣法)", "MP-LD tr.pdf 5 「八门九星顺宫飞」, tr.pdf 26 (bàn Âm 6 cục); MP-TXL tr.pdf 10, 14"),
        "b": GiaTri("dương thuận, âm nghịch (括囊): sao từ cung can giờ, môn từ cung Trực Sử (明值使); cần V24 b",
                    "MP-TXL tr.pdf 14 [in 12] 「九星和九门也按照阳顺阴逆」, tr.pdf 16 [in 14] 「排布明值使，阳顺阴逆」"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
    # V21 (lượt L4a, 06/12/2026): trước đây máy lặng lẽ chạy (b) trong khi bảng ghi (a) mặc định; nay là tham số có tên,
    # mặc định (b) — Claude chọn sau kiểm toán agy (anh Dũng giao 06/12/2026), bao-cao/kiem-toan-ai/2026-12-06-l4a-minh-phap.
    BienThe("V21", "Minh Pháp: khi nào ô 5, ô 7 của cửu thần là 白虎 / 玄武 thay cho 勾陈 / 朱雀", "b",
            "Duyệt 04/11/2026; đổi mặc định sang (b) 06/12/2026 (Claude chọn sau kiểm toán agy, anh Dũng giao)", {
        "a": GiaTri("sau giờ Ngọ: giờ 未…亥 dùng 白虎 / 玄武, giờ 子…午 dùng 勾陈 / 朱雀, cả hai độn",
                    "MP-LD tr.pdf 6 [in 6] câu ca 「午后白虎玄武治」 (anh Dũng chọn 04/11/2026)"),
        "b": GiaTri("theo độn: âm độn dùng 白虎 / 玄武, dương độn dùng 勾陈 / 朱雀",
                    "MP-LD tr.pdf 6 [in 6] 【按】 「午月前，为阳遁也…午月后，为阴遁也」; MP-TXL tr.pdf 13, 51, 55 (3 / 3 bàn ví dụ)"),
        "c": GiaTri("theo âm / dương, độn, trước / sau năm, tùy việc — chưa lập trình (sách không nêu quy tắc rõ)",
                    "MP-CB tr.pdf 11"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
    BienThe("V24", "Minh Pháp: can thiên bàn đi cùng sao hay bay riêng", "a", "Đã duyệt 04/11/2026", {
        "a": GiaTri("đi cùng sao: mỗi sao mang can địa bàn ở cung gốc", "MP-LD tr.pdf 5; MP-LD tr.pdf 25–26"),
        "b": GiaTri("bay riêng: nghi tuần thủ ở cung can giờ, 戊己庚辛壬癸丁丙乙 theo độn (chỉ khác (a) khi sao bay nghịch)",
                    "MP-TXL tr.pdf 15 [in 13] 「旬首遁干，带着“三奇六仪”，从天盘值符宫位起始排布」; MP-TXL tr.pdf 46 [in 44]"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
    BienThe("V47", "Minh Pháp: lớp ám của phép 括囊 (ám can chi thiên / nhân bàn, 暗值使)", "a",
            "Claude lập 06/12/2026 (lượt 0c; kiểm toán AI, anh Dũng giao)", {
        "a": GiaTri("không có (鸣法: 8 yếu tố mỗi cung, chỉ ám can chi địa bàn L2-YT-13)",
                    "MP-LD tr.pdf 5–6; MP-TXL tr.pdf 14 [in 12] 「鸣法起局的每个卦宫中有八个元素」"),
        "b": GiaTri("có (括囊: 13 yếu tố mỗi cung; ám can chi địa / thiên / nhân bàn mỗi lớp 9 can chi 甲…壬, không 癸); "
                    "cần V19 b và V24 b",
                    "MP-TXL tr.pdf 14 [in 12] 「增加了天盘暗干支、人盘暗干支…增加了暗值使九门」; MP-TXL tr.pdf 15–17"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
    # V48 (07/12/2026): năm Giáp của Minh Pháp tách khỏi V13 — giờ Giáp (V13, lập bàn) giữ nghi tuần thủ, năm mệnh + trụ năm Giáp
    # lấy cung 戊 theo chú gốc. Anh Dũng chốt 07/12/2026 sau lượt 5 (QUYET_DINH 2026-12-06-l5a G10).
    BienThe("V48", "Minh Pháp: cung của năm Giáp (năm mệnh, trụ năm)", "b", "Đã chốt 07/12/2026 (anh Dũng)", {
        "a": GiaTri("nghi tuần thủ của năm (như V13 a: 甲子 戊, 甲戌 己, 甲申 庚, 甲午 辛, 甲辰 壬, 甲寅 癸)",
                    "suy từ quy tắc giờ Giáp MP-LD tr.3, 22 (V13 a, duyệt 04/11/2026)"),
        "b": GiaTri("mọi năm Giáp lấy cung có 戊 trên thiên bàn",
                    "MP-LD tr.pdf 7 「天盘戊字宫，甲年生人亦然」; MP-TXL tr.pdf 18 「六甲之年皆取戊」"),
    }, (PHI_BAN,), (HE_MINH_PHAP,)),
]}
# V25–V31 là biến thể của bộ Kỳ Môn Chỉ Quy (ám can 9 can L2-YT-10, mộ tam kỳ, vượng suy sao, cửu độn, L5): Minh Pháp không
# dùng (ám can chi Minh Pháp theo L2-YT-13), nên chọn khác mặc định khi chạy Minh Pháp thì báo ChuaHoTro (05/12/2026).
# V17 (chiều sao Chỉ Quy) cũng chỉ của Chỉ Quy từ lượt 0c (06/12/2026): Minh Pháp dùng V19 (anh Dũng gộp V22 vào V17, V23 vào
# V19 ngày 04/11/2026), để một chiều sao không có hai tham số trong cùng một hệ.
for _ma in ("V17", "V25", "V26", "V27", "V28", "V29", "V30", "V31"):
    BIEN_THE[_ma] = replace(BIEN_THE[_ma], he=(HE_PHI_BAN_CO,))


@dataclass(frozen=True)
class ThamSo:
    """Bộ giá trị biến thể cho một lần lập bàn. Mặc định = giá trị mặc định trong BIEN_THE."""
    V3: str = BIEN_THE["V3"].mac_dinh
    V4: str = BIEN_THE["V4"].mac_dinh
    V5: str = BIEN_THE["V5"].mac_dinh
    V6: str = BIEN_THE["V6"].mac_dinh
    V13: str = BIEN_THE["V13"].mac_dinh
    V17: str = BIEN_THE["V17"].mac_dinh
    V25: str = BIEN_THE["V25"].mac_dinh
    V26: str = BIEN_THE["V26"].mac_dinh
    V27: str = BIEN_THE["V27"].mac_dinh
    V28: str = BIEN_THE["V28"].mac_dinh
    V29: str = BIEN_THE["V29"].mac_dinh
    V30: str = BIEN_THE["V30"].mac_dinh
    V31: str = BIEN_THE["V31"].mac_dinh
    V1: str = BIEN_THE["V1"].mac_dinh
    V2: str = BIEN_THE["V2"].mac_dinh
    V20: str = BIEN_THE["V20"].mac_dinh
    V32: str = BIEN_THE["V32"].mac_dinh
    V33: str = BIEN_THE["V33"].mac_dinh
    V34: str = BIEN_THE["V34"].mac_dinh
    V35: str = BIEN_THE["V35"].mac_dinh
    V36: str = BIEN_THE["V36"].mac_dinh
    V37: str = BIEN_THE["V37"].mac_dinh
    V38: str = BIEN_THE["V38"].mac_dinh
    V39: str = BIEN_THE["V39"].mac_dinh
    V40: str = BIEN_THE["V40"].mac_dinh
    V41: str = BIEN_THE["V41"].mac_dinh
    V42: str = BIEN_THE["V42"].mac_dinh
    V43: str = BIEN_THE["V43"].mac_dinh
    V44: str = BIEN_THE["V44"].mac_dinh
    V45: str = BIEN_THE["V45"].mac_dinh
    V46: str = BIEN_THE["V46"].mac_dinh
    V19: str = BIEN_THE["V19"].mac_dinh
    V24: str = BIEN_THE["V24"].mac_dinh
    V47: str = BIEN_THE["V47"].mac_dinh
    V21: str = BIEN_THE["V21"].mac_dinh
    V48: str = BIEN_THE["V48"].mac_dinh

    def __post_init__(self):
        for f in fields(self):
            v = getattr(self, f.name)
            if v not in BIEN_THE[f.name].gia_tri:
                co = ", ".join(BIEN_THE[f.name].gia_tri)
                raise ValueError(f"{f.name} = {v!r} không có; giá trị có nguồn: {co}")

    def khac_mac_dinh(self):
        """Các biến thể đang khác mặc định (để cảnh báo người dùng, KHUNG mục 4 lớp 4)."""
        return {f.name: getattr(self, f.name) for f in fields(self)
                if getattr(self, f.name) != BIEN_THE[f.name].mac_dinh}

    def kiem_ap_dung(self, co_che: str) -> None:
        """Báo ChuaHoTro nếu một biến thể không thuộc cơ chế lập bàn `co_che` đang khác mặc định (không lặng lẽ bỏ qua),
        hoặc một biến thể trong CHUA_NOI (đã khai nhưng chưa nối vào mã, vd V33 b) đang khác mặc định (V13, 13/11/2026)."""
        for ten, v in self.khac_mac_dinh().items():
            b = BIEN_THE[ten]
            if co_che not in b.co_che:
                raise ChuaHoTro(f"{ten} ({b.ten}) = ({v}) không áp cho cơ chế {TEN_CO_CHE[co_che]}: biến thể này chỉ lập trình "
                                f"cho {', '.join(TEN_CO_CHE[c] for c in b.co_che)}. Nguồn giá trị ({v}): {b.gia_tri[v].nguon}")
        kiem_chua_noi(self)

    def kiem_he(self, he: str) -> None:
        """Báo ChuaHoTro nếu một biến thể riêng của hệ luận giải khác `he` đang khác mặc định (vd V44 của Minh Pháp khi
        chạy bộ Kỳ Môn Chỉ Quy, V26 của Chỉ Quy khi chạy Minh Pháp): không lặng lẽ bỏ qua (05/12/2026)."""
        for ten, v in self.khac_mac_dinh().items():
            b = BIEN_THE[ten]
            if b.he and he not in b.he:
                thay = TUONG_UNG.get((ten, he))
                goi_y = f" Hệ {TEN_HE[he]} dùng {thay} ({BIEN_THE[thay].ten})." if thay else ""
                raise ChuaHoTro(f"{ten} ({b.ten}) = ({v}) không áp cho hệ luận giải {TEN_HE[he]}: biến thể này chỉ dùng "
                                f"cho {', '.join(TEN_HE[h] for h in b.he)}. Nguồn giá trị ({v}): {b.gia_tri[v].nguon}.{goi_y}")


TEN_CO_CHE = {PHI_BAN: "Phi Bàn", CHUYEN_BAN: "Chuyển Bàn"}
# Biến thể cùng việc ở hệ kia (gợi ý trong lời báo của kiem_he; QUYET_DINH lượt 0c D4): chiều sao âm độn
TUONG_UNG = {("V17", HE_MINH_PHAP): "V19", ("V19", HE_PHI_BAN_CO): "V17"}

# Biến thể đã khai, có nguồn, nhưng giá trị chọn chưa được mã nào dùng tới: chọn khác mặc định thì báo ChuaHoTro thay vì
# đầu ra không đổi mà không báo (audit 13/11/2026, V13).
CHUA_NOI = {
    "V33": "chưa có câu luận nào dùng bậc vượng suy cửu tinh 「旺相」 theo V33 (L3 vẫn hiện cả bậc theo tháng lẫn theo cung; "
           "lượt 4a: ngoại lệ L5D-HT-12 cố định theo tháng, không theo V33 — QUYET_DINH 怀孕 câu Q3); "
           "sẽ nối vào câu luận ở lượt 4b–4d Dương Bàn",
}


# Giá trị biến thể ĐÃ KHÓA: vẫn khai trong danh mục (để người dùng biết có thuyết này và vì sao không dùng), chọn thì báo
# ChuaHoTro ở mọi lối (lập tứ trụ, lập bàn, L3–L5).
# V5 (b) — anh Dũng chốt 15/11/2026 (LICH-a), hủy quyết định 05/11/2026 "00:00 vẫn là giá trị khác của tham số": chỉ dùng
# ranh giới ngày 23:00. Căn cứ (bao-cao/truoc-4a/LICH-a): 3 / 3 bàn sách lập trong 23–24 giờ tính ngày mới từ 23:00
# (KNCM tr.pdf 257; KNCM-071 tr.pdf 320–321; KNCM-113 tr.pdf 426–427); không sách nào trong 11 sách nêu đổi ngày lúc
# 00:00 hay 夜子时; với (b) giờ Tý tách hai trụ nên chuỗi trụ giờ đứt 729 chỗ mỗi năm và khoảng 11 % mốc ứng kỳ tầng giờ
# sai (bàn lập 23–24 giờ: sai hết).
DA_KHOA = {
    ("V21", "c"): "MP-CB chỉ kể các yếu tố (âm / dương, độn, trước / sau năm, tùy việc), không nêu quy tắc chọn",
    ("V5", "b"): "đã khóa 15/11/2026 (anh Dũng): chỉ dùng ranh giới ngày 23:00 như sách (KNCM tr.pdf 257, 320–321, 426–427); "
                 "đổi ngày lúc 00:00 không có nguồn sách và làm sai mốc ứng kỳ tầng giờ",
}


def kiem_chua_noi(tham_so: "ThamSo") -> None:
    """Báo ChuaHoTro nếu một biến thể trong CHUA_NOI đang khác mặc định, hoặc đang ở một giá trị DA_KHOA."""
    for (ten, gt), ly_do in DA_KHOA.items():
        if getattr(tham_so, ten) == gt:
            b = BIEN_THE[ten]
            raise ChuaHoTro(f"{ten} ({gt}) «{b.ten}: {b.gia_tri[gt].mo_ta}» chưa hỗ trợ: {ly_do}. Dùng giá trị mặc định "
                            f"({b.mac_dinh}).")
    for ten, ly_do in CHUA_NOI.items():
        v, b = getattr(tham_so, ten), BIEN_THE[ten]
        if v != b.mac_dinh:
            raise ChuaHoTro(f"{ten} ({v}) «{b.gia_tri[v].mo_ta}» chưa hỗ trợ: {ly_do}. Bản 1 hiện chỉ dùng giá trị mặc "
                            f"định ({b.mac_dinh}). Nguồn của ({v}): {b.gia_tri[v].nguon}")


def bien_the_cua(co_che: str, he: str | None = None) -> tuple:
    """Tên các biến thể áp dụng cho một cơ chế lập bàn và một hệ luận giải (mặc định: hệ của đầu ra hiện có của cơ chế,
    HE_MAC_DINH), theo thứ tự khai trong ThamSo. Biến thể không ghi hệ áp cho mọi hệ của cơ chế."""
    he = he or HE_MAC_DINH[co_che]
    return tuple(f.name for f in fields(ThamSo)
                 if co_che in BIEN_THE[f.name].co_che and (not BIEN_THE[f.name].he or he in BIEN_THE[f.name].he))

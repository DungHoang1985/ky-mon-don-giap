"""Lập bảng quy tắc chính từ kết quả gom nháp theo chủ đề (cong-cu-ai, việc gom).

Đầu vào: quy-tac/_nhap-api/gom.jsonl, quy_tac_nhap.jsonl (mã N0001… theo thứ tự dòng),
bảng chính cũ (các dòng phiên tự đọc, mã E:…) ở quy-tac/_nhap-api/quy_tac_L0_L2.truoc_04-11.csv.
Đầu ra:
- quy-tac/quy_tac_L0_L2.csv          bảng chính, theo chủ đề → phái → sách chủ đạo trước
- quy-tac/bien_the.csv               V1–V9 của khung + biến thể mới (V10…) chờ anh Dũng duyệt
- du-lieu-kiem-thu/vi_du_tu_sach_nhap.csv   ví dụ lập bàn trích từ sách (nháp, chưa đối chiếu ảnh)
- quy-tac/_nhap-api/doi_soat.json    mỗi nháp đi đâu (dòng chính, nguồn phụ, ví dụ, loại)
- quy-tac/_nhap-api/loai.csv         nháp bị loại kèm lý do

    python lap_bang_quy_tac.py
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-ai"))
from doc_sach_api import NHOM_GOM, nhom_cua  # noqa: E402
from kiem_quy_tac import CHU_DAO, khoa_co_that  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
QT = GOC / "quy-tac"
NHAP = QT / "_nhap-api"
SACH_DOCX = {"DGDN", "BTDT"}  # sách điện tử: vị trí là số đoạn §
KHONG_SO_TRANG = {"DT-T", "DT-H", "MP-CB"}  # bản không in số trang: dẫn theo trang PDF
THU_TU_PHAI = ["Chung", "Dương Bàn", "Phi Bàn", "Minh Pháp"]
# Tên tác giả Minh Pháp theo trang 1 bản MP-LD 「辽东 飞伏山人撰」; nháp AI chép theo MP-TXL (tr.pdf 2 「龙伏山人」).
# Anh Dũng duyệt DX5 rà soát hệ thống 08/11/2026.
TEN_TAC_GIA_MP = "Phi Phục Sơn Nhân (MP-TXL gọi Long Phục Sơn Nhân)"
COT = ["ma", "tang", "chu_de", "chu_de_nho", "phai", "noi_dung", "sach", "vi_tri", "trang_in", "khoa_tra",
       "bien_the", "gia_tri_bien_the", "nguon_phu", "trang_thai", "ghi_chu", "nhap_goc"]

BIEN_THE_KHUNG = [  # KHUNG_CHUAN_HOA_v1.md mục 3
    ("V1", "Thiên Cầm trong Chuyển Bàn", "(a) luôn ký Khôn 2 — mặc định theo TKCM tr.pdf 446 [in 426] 「中五宫一律寄坤二宫」 "
     "(đối chiếu ảnh 10/11), KNCM tr.pdf 63 [in 35]; (b) dương độn ký Cấn 8, âm độn ký Khôn 2; "
     "(c) ký tứ duy theo mùa (Tứ Lập); (d) dương theo Tử môn Khôn 2, âm theo Sinh môn Cấn 8 (CQ tr.pdf 19, thêm 04/11). "
     "Giá trị b, c: TKCM tr.pdf 438 [in 418] chỉ thuật lại, không nêu thuật toán. Anh Dũng chốt 09/11/2026: chỉ lập trình "
     "giá trị a, chọn giá trị khác thì báo chưa hỗ trợ"),
    ("V2", "Bát Thần Chuyển Bàn", "(a) Bạch Hổ, Huyền Vũ ở cả hai độn, Câu Trần và Chu Tước ẩn bên dưới — mặc định theo "
     "TKCM tr.pdf 70 [in 50], 113, 140–141 [in 120–121], KNCM tr.pdf 407 [in 379]; (b) dương độn Câu Trần, Chu Tước, "
     "âm độn Bạch Hổ, Huyền Vũ: chỉ đổi tên, vị trí không đổi (BTDT §2849). Anh Dũng chốt 09/11/2026: chỉ lập trình "
     "giá trị a"),
    ("V3", "Phi Bàn khi can giờ rơi vào Trung 5", "(a) đặt thẳng ở Trung 5, không ký cung — mặc định theo CQ tr.pdf 107"),
    ("V4", "Thứ tự rải Bát Môn trong Phi Bàn", "(a) 9 môn có Trung môn, luôn bay thuận — mặc định theo CQ tr.pdf 101, 245; "
     "(b) Bát Môn không Trung môn, dương thuận âm nghịch (CQ tr.pdf 25)"),
    ("V5", "Ranh giới ngày", "(a) 23:00, đầu giờ Tý — đã quyết, anh Dũng chốt 05/11/2026 (KNCM tr.in 69, 226, 229; "
     "CQ bảng 1080 cục mỗi ngày bắt đầu giờ Tý, tr.pdf 77–183; TKCM giờ Tý 23–1, tr.in 89); (b) 00:00 — ĐÃ KHÓA "
     "15/11/2026 (anh Dũng, LICH-a): chọn thì máy báo chưa hỗ trợ; 3 / 3 bàn sách lập 23–24 giờ theo (a) "
     "(KNCM tr.pdf 257, 320–321, 426–427)"),
    ("V6", "Giờ dùng để lập bàn", "(a) giờ đồng hồ — mặc định tạm, anh Dũng chọn 05/11/2026 (sách chủ đạo không nêu); "
     "(b) giờ địa phương trung bình; (c) giờ chân thái dương. Nguồn phụ thêm 10/11/2026: KNCM tr.pdf 408 [in 380] "
     "「不应一律用北京时间，而应以当地的时间为准」 — lập bàn theo giờ nơi xem, không nhất loạt giờ Bắc Kinh (ví dụ học viên ở "
     "Nhật, Mỹ, Hà Lan, Pháp); sách không nói rõ đó là giờ hành chính nơi xem (giá trị a) hay giờ địa phương trung bình "
     "(giá trị b)"),
    ("V7", "Âm lịch", "UTC+7 · UTC+8 (mặc định, đã quyết 03/11/2026)"),
    ("V8", "Âm Bàn khi tổng chia 9 dư 0", "ngoài bản 1"),
    ("V9", "Ngưỡng và nơi đặt nhuận của Trí Nhuận", "theo sách lõi"),
]


# Anh Dũng duyệt 04/11/2026 "gộp theo đề xuất" (quy-tac/bao_cao_soat.md mục 4). Gắn với gom.jsonl ngày 04/11:
# chạy lại việc gom thì phải soát lại mã dòng ở đây.
BO_MA = {"V10": "trục C của khung (phép định cục), không phải biến thể",
         "V22": "gộp vào V17", "V23": "gộp vào V19"}
# Trạng thái khác "Đã duyệt 04/11/2026" của biến thể trong DINH_NGHIA_MOI
TRANG_THAI_MOI = {"V21": "Duyệt 04/11/2026; đổi mặc định sang (b) 06/12/2026 (Claude chọn sau kiểm toán agy, anh Dũng giao)"}
DINH_NGHIA_MOI = {
    "V20": ("Thần bàn Chuyển Bàn đi theo thiên bàn hay địa bàn",
            "Thần Trực Phù của bát thần đi theo sao Trực Phù thiên bàn (đổi từng giờ), hay theo Lục Giáp địa bàn (mỗi tuần dời 1 cung). — giá trị: "
            "(a) thiên bàn bát thần — mặc định theo TKCM tr.pdf 141 [in 121] 「为了简化，我们只用天盘八神」, 446 [in 426] 「一律用天盘八神」 "
            "(đối chiếu ảnh 10/11), KNCM tr.pdf 86 [in 58]; "
            "(b) địa bàn bát thần, 10 giờ dời 1 cung (Lưu Quảng Bân; TKCM tr.pdf 438 [in 418] chỉ thuật lại, không nêu thuật toán). "
            "Anh Dũng chốt 09/11/2026: chỉ lập trình giá trị a"),
    "V17": ("Phi Bàn: chiều bay cửu tinh ở âm độn",
            "(a) luôn dời thuận đều theo số Lạc Thư ở cả âm lẫn dương độn — mặc định, theo bảng lập sẵn của CQ (tr.pdf 95, 143; đối chiếu ảnh tr.143 ngày 04/11) "
            "và lời Lưu Kim Lượng tr.pdf 245 [in 230]; "
            "(b) dương thuận, âm nghịch, thứ tự sao đảo ở âm độn (lời thơ Cam thị dị truyền CQ dẫn ở tr.pdf 25 [in 10])"),
    # Sửa theo đối chiếu ảnh nhóm A ngày 04/11 (quy-tac/bao_cao_soat.md mục 3a)
    "V11": ("Minh Pháp: căn cứ khởi nguyên lúc giao tiết",
            "Trong phép Tháo Bổ của Minh Pháp, nguyên đầu tiết lấy theo chi của giờ giao tiết, hay theo phù đầu của nhật trụ. — giá trị: "
            "(a) theo chi của giờ giao tiết: Tý Ngọ Mão Dậu thượng, Dần Thân Tỵ Hợi trung, Thìn Tuất Sửu Mùi hạ (mặc định, MP-LD tr.2, đối chiếu ảnh 04/11); "
            "(b) theo phù đầu của nhật trụ (MP-TXL)"),
    "V13": ("Cách định vị can Giáp (năm/ngày/giờ/niên mệnh)",
            "Khi cần định cung cho một can Giáp: lấy nghi tuần thủ riêng của từng Giáp, hay lấy chung cung Mậu cho mọi Giáp. — giá trị: "
            "(a) nghi tuần thủ riêng: Giáp Tý Mậu, Giáp Tuất Kỷ, … (TKCM; MP-LD tr.3, tr.22, đối chiếu ảnh 04/11) — mặc định cả Dương Bàn lẫn Minh Pháp "
            "(năm mệnh, trụ năm Giáp của Minh Pháp tách sang V48 từ 07/12/2026); "
            "(b) mọi Giáp lấy Mậu (chỉ MP-TXL tr.pdf 45)"),
    "V21": ("Điều kiện đổi Câu Trần/Chu Tước thành Bạch Hổ/Huyền Vũ trong cửu thần Minh Pháp",
            "Khi nào ô thứ 5 và ô thứ 7 của cửu thần hiện Bạch Hổ/Huyền Vũ thay cho Câu Trần/Chu Tước. — giá trị: "
            "(a) 'sau Ngọ' = sau giờ Ngọ: giờ Mùi→Hợi dùng Hổ/Huyền, giờ Tý→Ngọ dùng Câu/Chu, cả hai độn (câu ca MP-LD tr.6 「午后白虎玄武治」; anh Dũng chọn 04/11/2026); "
            "(b) theo độn: âm độn dùng Hổ/Huyền — mặc định từ 06/12/2026 (【按】 MP-LD tr.pdf 6 「午月前，为阳遁也…午月后，为阴遁也」; MP-TXL: 3 / 3 bàn ví dụ phân biệt được theo (b)); "
            "(c) theo âm/dương, độn, trước/sau năm, tùy việc (MP-CB, không rõ; chưa lập trình). Lập trình (a), (b) 06/12/2026 (lượt L4a, kmdg/l2_phi_ban.py); "
            "(a) và (b) khác nhau ở 540 / 1.080 bàn. Đổi mặc định (a) → (b): Claude chọn sau kiểm toán agy (anh Dũng giao 06/12/2026), "
            "bao-cao/kiem-toan-ai/2026-12-06-l4a-minh-phap/QUYET_DINH.md E1; 「并有因事用白虎」 (tùy việc) để L5"),
    "V25": ("Ám Can Phi Bàn khi can giờ là Ất/Đinh",
            "Trong CQ: phép thường đặt can giờ tại cung Trực Sử và bay vòng 9 can tự nhiên. Phép riêng cho giờ Ất/Đinh đặt can giờ vào Trung 5 và bay theo thứ tự Nghi Kỳ. — giá trị: "
            "(a) phép thường cho mọi giờ — mặc định: lời luận tác giả ví dụ 11 (giờ Ất Dậu, CQ tr.pdf 256 [in 241]) đặt Ất ở cung Trực Sử; "
            "(b) giờ Ất/Đinh vào Trung 5, bay theo Nghi Kỳ — chỉ là suy đoán của Lưu Kim Lượng ('似乎', tr.pdf 267 [in 252]), khớp bàn phần mềm ví dụ 22"),
    "V19": ("Minh Pháp: chiều bay cửu tinh và cửu môn ở âm độn (cửu thần luôn theo độn)",
            "(a) luôn thuận — mặc định, MP-LD tr.5 「八门九星顺宫飞」, khớp bàn Âm 6 cục MP-LD tr.26 (đối chiếu ảnh 04/11); "
            "(b) dương thuận, âm nghịch (lối Quát Nang dẫn ở MP-TXL tr.pdf 15; ví dụ Niên gia năm 1645 MP-TXL tr.pdf 33). "
            "Lập trình (b) 06/12/2026 (lượt 0c, kmdg/l2_phi_ban.py): sao từ cung can giờ, môn từ cung 明值使, cùng chiều độn "
            "(MP-TXL tr.pdf 14 「九星和九门也按照阳顺阴逆」, tr.pdf 16); (b) bắt buộc đi với V24 (b) (bao-cao/kiem-toan-ai/"
            "2026-12-06-luot0c-quat-nang/QUYET_DINH.md D2); phép 括囊 = V19 b + V24 b + V47 b"),
    "V24": ("Can thiên bàn Minh Pháp đi cùng sao hay bay riêng",
            "Mỗi sao mang can địa bàn ở cung gốc, hay can thiên bàn bay riêng theo thứ tự 戊己庚辛壬癸丁丙乙 tách khỏi sao — giá trị: "
            "(a) đi cùng sao (mặc định MP-LD); (b) bay riêng (MP-TXL tr.44–48): nghi tuần thủ ở cung can giờ, 戊己庚辛壬癸丁丙乙 "
            "theo độn (MP-TXL tr.pdf 15 「旬首遁干，带着“三奇六仪”，从天盘值符宫位起始排布」). Hai giá trị chỉ khác nhau khi sao "
            "bay nghịch (V19 b, âm độn): 540 / 540 bàn âm độn khác can thiên; 3 / 3 bàn 括囊 âm độn MP-TXL khớp (b), không khớp (a) "
            "(lượt 0c, 06/12/2026). V19 (b) + V24 (a) bị chặn: can theo sao nghịch làm kỳ nghi thiên bàn chạy thuận ở âm "
            "độn, trái cả MP-LD lẫn MP-TXL (QUYET_DINH lượt 0c D2)"),
}
# Biến thể của tầng L3 (bảng quy-tac/quy_tac_L3.csv, lap_bang_quy_tac_l3.py); anh Dũng duyệt 05/11/2026
# (KE_HOACH_L3_PHI_BAN.md mục 7).
BIEN_THE_L3 = [
    ("V26", "Phi Bàn: cung tam kỳ nhập mộ",
     "(a) Ất ở Khôn 2, Bính ở Càn 6, Đinh ở Cấn 8 — mặc định, phần Hung cách CQ tr.pdf 39 [in 24], trùng tr.pdf 200 [in 185] "
     "(đối chiếu ảnh 05/11); (b) như (a), thêm Ất ở Càn 6 (câu ca Yên Ba Điếu Tẩu CQ tr.pdf 22 [in 7] 「更兼乙奇来临六」); "
     "(c) Ất ở Càn 6 thay Khôn 2, Bính ở Càn 6, Đinh ở Cấn 8 (lời chú bài phú Vũ Hầu CQ tr.pdf 199 [in 184] 「故乙丙到乾为墓」)",
     "CQ tr.pdf 39; CQ tr.pdf 22; CQ tr.pdf 199; CQ tr.pdf 200"),
    ("V27", "Phi Bàn: vượng suy cửu tinh",
     "(a) theo câu ca Yên Ba Điếu Tẩu, lấy sao làm 'ta' (cùng hành 相, sao sinh tháng 旺, tháng sinh sao 废, sao khắc tháng 休, "
     "tháng khắc sao 囚; tháng 3, 6, 9, 12 là tháng Thổ) — mặc định, anh Dũng chọn 05/11/2026, CQ tr.pdf 23 [in 8] (đối chiếu ảnh); "
     "(b) theo bảng 4 mùa như can, môn, thần, cung (CQ tr.pdf 222 [in 207], đối chiếu ảnh)",
     "CQ tr.pdf 23; CQ tr.pdf 222"),
]
# Biến thể của tầng L4 (bảng quy-tac/quy_tac_L4.csv, lap_bang_quy_tac_l4.py); anh Dũng duyệt 05/11/2026
# (KE_HOACH_L4_PHI_BAN.md mục 2e, mục 7).
BIEN_THE_L4 = [
    ("V28", "Phi Bàn: điều kiện Cửu độn",
     "(a) theo lời giải từng độn quyển 3 — mặc định, CQ tr.pdf 31–33 [in 16–18] (đối chiếu ảnh 05/11); "
     "(b) theo câu ca 九遁歌 CQ tr.pdf 31 [in 16]: khác (a) ở nhân độn 「丁与休门临太阴」, địa độn 「乙合开门临六己」 "
     "(không có điều kiện thần), long độn 「乙合休门临坎水」, hổ độn 「辛仪合生临艮丙」, quỷ độn 「丁合休门临九地」; "
     "phong độn, vân độn câu ca không có nên lấy như (a)",
     "CQ tr.pdf 31; CQ tr.pdf 32; CQ tr.pdf 33"),
]
# Biến thể của tầng L5 (bảng quy-tac/quy_tac_L5.csv, lap_bang_quy_tac_l5.py); anh Dũng duyệt 05/11/2026
# (KE_HOACH_L5_PHI_BAN.md mục 2a QU-09, QU-10 và mục 7a).
BIEN_THE_L5 = [
    ("V29", "Phi Bàn L5: nghĩa của 「天乙」 trong các mục chiêm quyển 6–13",
     "(a) Trực Sử; mục có chú gần thì theo chú — mặc định, chú ① CQ tr.pdf 59 [in 44] 「天乙即值使也」 (gắn vào 占乡会试), "
     "chú ① CQ tr.pdf 57 [in 42] 「即值使，俱仿此」 (gắn vào 占借贷), khớp vd 16 「值使为帘官」 (đối chiếu ảnh 05/11); "
     "(b) thiên can giờ: chú ① CQ tr.pdf 65 [in 50] 「此天乙乃时干也」 (gắn vào 占官事催提缓急); "
     "(c) sao dưới Trực Phù: CQ tr.pdf 57 [in 42] 「值符下临之星为天乙」 (占放债); "
     "(d) Trực Phù: câu ca CQ tr.pdf 22 [in 7] 「天乙之神所在宫…假令值符居离位」",
     "CQ tr.pdf 22; CQ tr.pdf 57; CQ tr.pdf 59; CQ tr.pdf 65"),
    ("V30", "Phi Bàn L5: 「年命」, 「本命」, 「日干」 của người hỏi",
     "(a) can năm sinh, can ngày sinh của người hỏi, nhập vào — mặc định, chú ③ CQ tr.pdf 59 [in 44] 「八字内之日干」, "
     "tác giả vd 13 「本命日干辛」, vd 15 「年命日干庚」; người dùng không nhập thì dùng (b) và ghi 'thay thế'; "
     "(b) can ngày lập bàn: tác giả vd 16 CQ tr.pdf 261 [in 246] 「辛日干为士子」",
     "CQ tr.pdf 59; CQ tr.pdf 258; CQ tr.pdf 260; CQ tr.pdf 261"),
    # V31 thêm tay vào bien_the.csv ở phiên 08–09/11 (L5c lượt 0); đưa vào đây 10/11/2026 để chạy lại không mất dòng.
    ("V31", "Phi Bàn L5: tướng của 「八将会门」 (quyển 32, 8 tướng 阳将)",
     "(a) 8 tướng 阳将 值符 腾蛇 太阴 六合 白虎 玄武 九地 九天: 值符 đặt ở cung Trực Phù thiên bàn, xếp tiếp qua vòng 8 cung "
     "ngoài 坎1 艮8 震3 巽4 离9 坤2 兑7 乾6; dương độn thuận, âm độn ngược; Trực Phù ở cung 5 thì gửi cung 2 — mặc định, "
     "anh Dũng duyệt 08/11/2026; định nghĩa CQ tr.pdf 201 [in 186] 「阳将者，以八将值符加于天上本将六甲旬头而行」, "
     "ví dụ CQ tr.pdf 194 [in 179] 「阳二局乙庚日戊寅时…伤门值使加七宫，上临腾蛇，是腾蛇会伤门」 (đối chiếu ảnh 08/11/2026); "
     "vòng 8 cung và chiều thuận suy từ ví dụ; âm độn ngược và gửi 2 là tôi suy ra (CQ không nói thẳng; căn cứ gần: "
     "九神 「冬至后阳遁顺布…夏至后阴遁逆布」 CQ tr.pdf 19 [in 4], đối chiếu ảnh 08/11/2026); (b) thần thiên bàn in trong "
     "sơ đồ quyển 14–31 (9 thần Phi Bàn); 勾陈, 朱雀, 太常 không thuộc 8 tướng nên cung đó không có tướng; ví dụ tr.pdf 194 "
     "ra 太常 (sơ đồ tr.pdf 84), trái lời sách",
     "CQ tr.pdf 201; CQ tr.pdf 194; CQ tr.pdf 19; CQ tr.pdf 84", "Đã duyệt 08/11/2026"),
]
# Biến thể thêm ở lượt 3 Chuyển Bàn (KE_HOACH_L2_CHUYEN_BAN mục 5.1, 7, 11; anh Dũng chốt 09/11/2026)
BIEN_THE_CB = [
    ("V32", "Tháo Bổ: lúc đổi tiết khi định cục",
     "(a) đúng giờ:phút giao tiết — mặc định cho cả Chuyển Bàn và Phi Bàn, anh Dũng chốt 09/11/2026: KNCM tr.pdf 96–97 "
     "[in 68–69] 「16时12分以前应该用阳遁三局」 (đối chiếu ảnh tr.pdf 96 ngày 09/11), KNCM tr.pdf 402 [in 374] 「以交节时刻为准」; "
     "(b) từ đầu thời thần (giờ 2 tiếng) có giao tiết: TKCM tr.pdf 97–101 [in 77–81], các ví dụ đếm trọn thời thần giao tiết "
     "vào tiết mới (芒种 1996, 立春 1996, 大雪 2002, 夏至 1939); hiện chỉ lập trình cho Chuyển Bàn, chỉ đổi tiết dùng để định cục. "
     "Hai giá trị cho cục khác nhau trong 0,275 % thời gian (đo 1996–2025)",
     "KNCM tr.pdf 96; KNCM tr.pdf 402; TKCM tr.pdf 97; TKCM tr.pdf 99; TKCM tr.pdf 101", "Đã duyệt 09/11/2026"),
]
# Biến thể thêm ở lượt 1 L3 Dương Bàn (KE_HOACH_L3_L5_DUONG_BAN mục 5, 6; anh Dũng duyệt Q1, Q2 ngày 11/11/2026 và 8 chỗ đọc
# ngày 12/11/2026 sau khi đo trên lời tác giả hai sách — BAN_GIAO phiên 12/11/2026)
BIEN_THE_L3D = [
    ("V33", "Dương Bàn: vượng suy cửu tinh dùng cho câu luận",
     "(a) theo cung sao rơi vào — mặc định, anh Dũng duyệt 11/11/2026: KNCM tr.pdf 67 [in 39] 「九星的旺相休囚废，应以落宫为主来判断，"
     "兼看月令」 (đối chiếu ảnh 12/11); (b) theo tháng: TKCM tr.pdf 180 [in 160] 「八门、九星的旺衰则主要按月令、节气来断」 "
     "(đối chiếu ảnh 12/11). L3 luôn hiện cả hai bậc (theo tháng, theo cung), không ghép; biến thể chỉ chọn bậc dùng khi câu L5 "
     "cần một bậc 「旺相」. Hai cách khác nhau ở 684 / 864 tổ hợp (sao, cung, tháng)"
     # phần phạm vi thêm tay vào bien_the.csv ở lượt 4a, 4b (05–06/12/2026); đưa vào đây ở lượt 0c Minh Pháp (06/12/2026)
     ". Phạm vi (05/12/2026, bao-cao/kiem-toan-ai/2026-12-05-4a-hoai-thai/QUYET_DINH.md câu Q3): riêng câu "
     "「但得旺相之气，及奇门吉格者则不碍事」 (TKCM tr.pdf 210 [in 190], ngoại lệ L5D-HT-12) luôn xét sao thai nhi theo tháng, "
     "không theo V33 (chương 怀孕 chỉ dùng tháng); tương tự (06/12/2026, bao-cao/kiem-toan-ai/2026-12-06-4b-cau-tai/QUYET_DINH.md "
     "R4): 天乙 trong 放贷 / 讨债 (L5D-FK-08, TD-07, TD-08) luôn theo tháng (ví dụ tác giả nói vượng suy của sao đều theo "
     "tháng); mọi câu luận khác vẫn theo V33",
     "KNCM tr.pdf 67; TKCM tr.pdf 180", "Đã duyệt 11/11/2026"),
    ("V34", "Dương Bàn: ngũ hành của thần 值符",
     "(a) Mộc (Giáp Mộc) — mặc định theo nguyên tắc anh Dũng duyệt 11/11/2026 (hai sách khác nhau thì theo KNCM viết sau): "
     "KNCM tr.pdf 84 [in 56] 「也应该属于东方甲木的性质」; (b) Thổ: TKCM tr.pdf 140 [in 120] 「它具有戊、己中央土的性质」. "
     "Chỉ dùng để xếp vượng suy của thần theo tháng",
     "KNCM tr.pdf 84; TKCM tr.pdf 140", "Đã duyệt 11/11/2026"),
    ("V35", "Dương Bàn: thời can nhập mộ",
     "(a) can giờ trên thiên bàn rơi cung mộ của nó, ở mọi giờ, phân 墓 / 库 theo vượng suy tháng — mặc định theo nguyên tắc "
     "anh Dũng duyệt 11/11/2026 (KNCM tự nói sửa): KNCM tr.pdf 151 [in 123] 「不局限于戊戌、己丑、丙戌、丁丑、壬辰、癸未六个时辰」 "
     "(đối chiếu ảnh 12/11); 144 / 1.080 bàn; (b) chỉ 6 giờ 戊戌, 己丑, 丙戌, 丁丑, 壬辰, 癸未: TKCM tr.pdf 162 [in 142] định nghĩa "
     "theo cung nhưng chỉ nêu 6 ví dụ, có hai cách đọc (6 giờ bất kể cung: 108 bàn; 6 giờ và đúng cung mộ: 12 bàn) nên chưa lập trình",
     "KNCM tr.pdf 151; TKCM tr.pdf 162", "Đã duyệt 11/11/2026"),
    ("V36", "Dương Bàn: phạm vi lục nghi kích hình",
     "(a) mọi nghi thiên bàn theo bảng 6 cung, thêm 3 cặp thiên trên địa (辛/辛, 壬/壬, 庚/癸) và nghi địa bàn ở cung hình, mỗi loại "
     "ghi mã riêng — mặc định, anh Dũng duyệt 12/11/2026: khớp 45 / 46 câu của hai sách; 940 / 1.080 bàn có ít nhất một kích hình; "
     "(b) mọi nghi thiên bàn và 3 cặp thiên trên địa: KNCM tr.pdf 150 [in 122] 「天盘与地盘三奇六仪之间也可以形成击刑格」 "
     "(đối chiếu ảnh 12/11); 719 bàn; (c) chỉ nghi thiên bàn theo bảng 6 cung: KNCM tr.pdf 150 [in 122] "
     "「古籍中只讲六甲落宫形成的六个击刑格」; 572 bàn; (d) chỉ nghi Trực Phù: TKCM tr.pdf 161 [in 141] 「天盘值符，加地盘与值符相刑的宫」 "
     "(đối chiếu ảnh 11/11); 140 bàn, chỉ khớp 5 / 46 câu",
     "KNCM tr.pdf 150; TKCM tr.pdf 161; TKCM tr.pdf 194", "Đã duyệt 12/11/2026"),
    ("V37", "Dương Bàn: cung Ất kỳ nhập mộ",
     "(a) Càn 6 và Khôn 2 — mặc định, anh Dũng duyệt 12/11/2026: TKCM tr.pdf 161 [in 141] 「天盘乙奇,加地盘乾六宫…或坤二宫」 "
     "(đối chiếu ảnh 11/11); lời tác giả gọi Ất nhập mộ ở Càn 6 trong 7 câu và ở Khôn 2 trong 9 câu (TKCM 6, KNCM 3); 270 / 1.080 bàn; "
     "(b) chỉ Càn 6: KNCM tr.pdf 151 [in 123] 「乙奇落乾6宫（入戌墓）」 (đối chiếu ảnh 12/11); 134 bàn. Bính ở Càn 6, Đinh ở Cấn 8 "
     "giống nhau ở hai giá trị",
     "TKCM tr.pdf 161; KNCM tr.pdf 151", "Đã duyệt 12/11/2026"),
]
# L4 Dương Bàn lượt 2 (12/11/2026): số đo ở bao-cao/luot-2-l4-duong-ban/do_l4.py
BIEN_THE_L4D = [
    ("V38", "Dương Bàn: điều kiện Tam kỳ đắc sứ (三奇得使)",
     "(a) tam kỳ thiên bàn cùng cung với môn Trực Sử, địa bàn là can nào cũng được — mặc định, anh Dũng duyệt 12/11/2026: "
     "KNCM tr.pdf 148 [in 120] 「无论地盘六仪如何，只要门盘是值使门，就为“三奇得使”」 (đối chiếu ảnh 12/11); 352 / 1.080 bàn; câu ví dụ "
     "duy nhất (KNCM tr.pdf 301: Đinh trên Mậu ở cung Trực Sử) khớp; (b) 6 cặp kỳ trên nghi (Ất trên Kỷ / Tân, Bính trên Mậu / Canh, "
     "Đinh trên Nhâm / Quý), không cần môn Trực Sử: TKCM tr.pdf 156 [in 136] 「天盘乙奇加临地盘甲戌己或甲午辛」 (đối chiếu ảnh 12/11); "
     "496 bàn; chính tác giả nêu 4 / 6 cặp trùng hung cách",
     "KNCM tr.pdf 148; TKCM tr.pdf 156", "Đã duyệt 12/11/2026"),
    ("V39", "Dương Bàn: thần của Địa giả (地假)",
     "(a) Đỗ môn + Đinh / Kỷ / Quý + Cửu Địa hoặc Thái Âm hoặc Lục Hợp — mặc định, anh Dũng duyệt 12/11/2026 (ngược nguyên tắc theo "
     "KNCM vì số đo): TKCM tr.pdf 158 [in 138] 「上乘九地或太阴或六合，均叫地假」 (đối chiếu ảnh 12/11); 148 / 1.080 bàn; câu ví dụ duy "
     "nhất (TKCM tr.pdf 287 「杜门合丁奇、六合为地假吉格」) dùng Lục Hợp; (b) chỉ Cửu Địa: KNCM tr.pdf 149 [in 121] 「上乘九地，叫地假」; "
     "36 bàn",
     "TKCM tr.pdf 158; KNCM tr.pdf 149", "Đã duyệt 12/11/2026"),
    ("V40", "Dương Bàn: thần của Thần giả (神假)",
     "(a) Thương môn + Đinh / Kỷ / Quý + Lục Hợp — mặc định, anh Dũng duyệt 12/11/2026 (hai sách khác nhau thì theo KNCM viết sau): "
     "KNCM tr.pdf 149–150 [in 121–122] 「上乘六合，为神假」 (đối chiếu ảnh 12/11); 44 / 1.080 bàn; (b) Cửu Địa: TKCM tr.pdf 158 "
     "[in 138] 「上乘九地，叫神假（又叫物假）」, cùng trang nêu thuyết khác là Lục Hợp; 43 bàn. Không có câu ví dụ nào",
     "KNCM tr.pdf 149; TKCM tr.pdf 158", "Đã duyệt 12/11/2026"),
    ("V41", "Dương Bàn: lưới cao / thấp của Thiên võng tứ trương (天网四张)",
     "(a) cung 1–4 lưới thấp, bị khốn nặng hơn; cung 6–9 lưới cao, bò ra được — mặc định, anh Dũng duyệt 12/11/2026: KNCM tr.pdf 146 "
     "[in 118] 「如果落入一、二、三、四宫为网低，受困更重」 (đối chiếu ảnh 12/11); (b) cung 1–4 lưới thấp, bò ra được; cung 6–9 lưới cao, "
     "không dùng được: thuyết thứ nhất TKCM tr.pdf 165 [in 145] thuật lại 「落一、二、三、四宫为网低，可匍匐而出」, tác giả nói hai thuyết "
     "trái nhau, chưa chọn. Cách 天网四张 tính ở mọi ô Quý trên Quý (240 bàn: lưới thấp 133, lưới cao 107), không riêng giờ Quý Hợi "
     "(18 bàn): 9 / 9 câu tác giả gọi tên cách đều là Quý trên Quý, chỉ 2 câu ở giờ Quý Hợi",
     "KNCM tr.pdf 146; TKCM tr.pdf 165", "Đã duyệt 12/11/2026"),
    ("V42", "Dương Bàn: tên ô thập can khắc ứng (十干克应)",
     "(a) tên của Thần Kỳ Chi Môn, tên của Khai Ngộ Chi Môn ghi ở phần tên khác — mặc định theo sách chủ đạo, anh Dũng duyệt 12/11/2026: "
     "TKCM tr.pdf 142–149 [in 122–129]; (b) tên của Khai Ngộ Chi Môn, kể cả hai tên tác giả đề nghị đổi 己加丁 「地户朱雀」 và 庚加丁 "
     "「金屋藏娇」: KNCM tr.pdf 133–146 [in 105–118], tr.pdf 141–142 「不妨改名为“地户朱雀”格」. Hai sách khác tên ở 25 / 81 ô; lời "
     "nguyên văn của cả hai sách luôn hiện",
     "TKCM tr.pdf 142–149; KNCM tr.pdf 133–146", "Đã duyệt 12/11/2026 (anh Dũng)"),
    ("V43", "Dương Bàn: điều kiện Nhân độn (人遁)",
     "(a) Đinh thiên bàn + Hưu môn + Thái Âm, địa bàn là can nào cũng được — mặc định theo sách chủ đạo, anh Dũng duyệt 12/11/2026: "
     "TKCM tr.pdf 155 [in 135] 「天盘丁奇（星奇），门盘休门，神盘太阴」; câu ví dụ KNCM tr.pdf 255 gọi Nhân độn khi Đinh trên Mậu; "
     "(b) Đinh trên Ất + Hưu môn + Thái Âm: KNCM tr.pdf 147 [in 119] 「人遁：丁/乙」. Tám độn còn lại hai sách cùng điều kiện",
     "TKCM tr.pdf 155; KNCM tr.pdf 147", "Đã duyệt 12/11/2026 (anh Dũng)"),
]
# L3 Minh Pháp (quy-tac/nhap_L3_minh_phap.md; anh Dũng chốt 16/11/2026 điểm 3: mặc định theo nguyên văn, phép của bài giảng
# MP-TXL làm giá trị (b)). Hai biến thể chỉ áp cho hệ luận giải Minh Pháp (kmdg/bien_the.py: he = minh_phap).
BIEN_THE_L3M = [
    ("V44", "Minh Pháp: lục nghi kích hình (击刑)",
     "(a) 6 vị theo nguyên văn: Mậu ở Chấn 3, Kỷ ở Khôn 2, Canh ở Cấn 8, Tân ở Ly 9, Nhâm và Quý ở Tốn 4 — mặc định theo sách "
     "chủ đạo, anh Dũng chốt 16/11/2026: MP-LD tr.pdf 17 「六仪击刑更为凶」; (b) 9 vị của bài giảng: thêm Kỷ ở Cấn 8, Canh ở "
     "Tốn 4, Quý ở Khôn 2: MP-TXL tr.pdf 63 [in 61] 「三戊九辛二癸己，四壬癸庚八庚己」",
     "MP-LD tr.pdf 17; MP-TXL tr.pdf 63", "Đã duyệt 16/11/2026 (anh Dũng)"),
    ("V45", "Minh Pháp: thập can nhập mộ (入墓)",
     "(a) theo chính ngũ hành: Giáp Ất ở Khôn 2; Bính Đinh Mậu Kỷ ở Càn 6; Canh Tân ở Cấn 8; Nhâm Quý ở Tốn 4 — mặc định theo "
     "sách chủ đạo, anh Dũng chốt 16/11/2026: MP-LD tr.pdf 16 「即如丙丁加乾六，甲乙二宫坤墓诀」, lời Án 「十干入墓，在这里是"
     "阴阳同论的」; (b) theo âm dương can: Giáp Quý ở Khôn; Ất Bính Mậu ở Càn; Canh Đinh Kỷ ở Cấn; Nhâm Tân ở Tốn: MP-TXL "
     "tr.pdf 63 [in 61] 「另一种是天干阴阳入墓」",
     "MP-LD tr.pdf 16; MP-TXL tr.pdf 63", "Đã duyệt 16/11/2026 (anh Dũng)"),
]
# L5 Dương Bàn lượt 4a (05/12/2026): dòng V46 thêm tay vào bien_the.csv lúc đó; đưa vào đây ở lượt 0c Minh Pháp (06/12/2026)
# để công cụ sinh lại được mọi dòng (test_bien_the_csv_sinh_lai_duoc).
BIEN_THE_L5D = [
    ("V46", "Dương Bàn: cửa dương / cửa âm (阳门 / 阴门) khi đoán giới tính thai",
     "(a) theo cung gốc của cửa: 休生伤杜 (gốc 1, 8, 3, 4) dương, 景死惊开 âm — mặc định, Claude chọn 05/12/2026 sau đo máy và "
     "kiểm toán Gemini + Claude Sonnet (anh Dũng giao; bao-cao/kiem-toan-ai/2026-12-05-4a-viec-khac/QUYET_DINH.md câu M1): khớp "
     "4 / 4 nhãn của tác giả, TKCM tr.pdf 218 [in 198] 「但杜门却为阳门」, tr.pdf 212, 213, 216; (b) theo quẻ gốc của cửa: "
     "开休生伤 dương, 杜景死惊 âm — TKCM tr.pdf 220 [in 200] 「今临开门为阳门」 (ví dụ của 王建国, không phải tác giả). Sách "
     "(TKCM, KNCM) không có câu định nghĩa 阳门 / 阴门; hai cách lệch ở 杜 và 开",
     "TKCM tr.pdf 212, 213, 216, 218, 220", "Claude chọn 05/12/2026 (kiểm toán AI)"),
]
# L2 Minh Pháp lượt 0c (06/12/2026, bao-cao/luot-0c-minh-phap): lớp ám của phép 括囊 (kmdg/l2_minh_phap.py). V19, V24 ở
# DINH_NGHIA_MOI.
BIEN_THE_L2M = [
    ("V47", "Minh Pháp: lớp ám của phép 括囊 (ám can chi thiên / nhân bàn, 暗值使)",
     "(a) không có — mặc định (鸣法: 8 yếu tố mỗi cung, chỉ ám can chi địa bàn L2-YT-13): MP-LD tr.pdf 5–6; MP-TXL tr.pdf 14 "
     "[in 12] 「鸣法起局的每个卦宫中有八个元素」; (b) có (括囊: 13 yếu tố mỗi cung — ám can chi địa bàn từ cung tuần thủ, "
     "thiên bàn từ cung can giờ, nhân bàn từ cung 明值使, mỗi lớp 9 can chi 甲…壬 theo độn, không đặt 癸;暗值使 = môn gốc cung đối xung cung tuần thủ, "
     "tuần thủ ở Trung 5 thì 黄门, đi k bước rồi bày 9 môn theo chiều 阳逆阴顺): MP-TXL tr.pdf 14–17 「增加了天盘暗干支、人盘暗干支"
     "…增加了暗值使九门」. Cần V19 (b) và V24 (b); tổ hợp khác báo chưa hỗ trợ. Lập trình 06/12/2026 (lượt 0c), khớp 7 / 7 bàn "
     "括囊 của MP-TXL đủ 13 yếu tố",
     "MP-TXL tr.pdf 14; MP-TXL tr.pdf 15; MP-TXL tr.pdf 16; MP-TXL tr.pdf 17",
     "Claude lập 06/12/2026 (lượt 0c; kiểm toán AI, anh Dũng giao)"),
]
# L5 Minh Pháp (07/12/2026): năm Giáp tách khỏi V13 — anh Dũng chốt sau lượt 5 (QUYET_DINH 2026-12-06-l5a G10).
BIEN_THE_L5M = [
    ("V48", "Minh Pháp: cung của năm Giáp (năm mệnh, trụ năm)",
     "(a) nghi tuần thủ của năm (甲子 戊, 甲戌 己, 甲申 庚, 甲午 辛, 甲辰 壬, 甲寅 癸; suy từ quy tắc giờ Giáp MP-LD tr.3, 22 = V13 a); "
     "(b) mọi năm Giáp lấy cung có 戊 trên thiên bàn — mặc định, anh Dũng chốt 07/12/2026: MP-LD tr.pdf 7 「天盘戊字宫，甲年生人亦然」; "
     "MP-TXL tr.pdf 18 「六甲之年皆取戊」; người giảng MP-DA-016, 023, 045 theo (b). Giờ Giáp vẫn theo V13; tháng / ngày Giáp theo V13",
     "MP-LD tr.pdf 7; MP-TXL tr.pdf 18",
     "Đã chốt 07/12/2026 (anh Dũng)"),
]
ANH ="Có vị trí (khóa khớp máy); đã đối chiếu ảnh "  # dòng "Cần soát" đã giải bằng ảnh trang
KIEM_CB = ("Kiểm máy 10/11/2026 (lượt 3): mã kmdg/l2_chuyen_ban.py lập bàn từ độn, cục, giờ sách ghi, so 9 ô × 5 phần với 233 bàn ví dụ "
           "chép từ ảnh (TKCM 120 bàn, KNCM 113 bàn; tests/test_l2_chuyen_ban.py): 194 bàn khớp hết, 39 bàn chỉ lệch ở ô sách in sai / "
           "in thiếu đã khai tên.")
CHEP_TKCM = "58 bàn TKCM tr.pdf 70–300 chép từ ảnh (du-lieu-kiem-thu/TKCM_ban_vi_du_o.csv, 10/11/2026)"
KIEM_1080 = ("Kiểm máy 04/11 trên toàn bảng 1080 cục CQ (tr.pdf 77–183, so_bang_cq.py): khớp mọi ô trừ {n} in sai, "
             "đều đã xem ảnh là lỗi in lẻ tẻ, không trái quy tắc (xem L2-TB-09).")
SUA_DONG = {  # mã dòng -> trường sửa
    "L2-TB-07": {"bien_the": "V17", "_them_ghi_chu": KIEM_1080.format(n="140 trường sao/can thiên bàn")},
    "L2-PB-07": {"_them_ghi_chu": KIEM_1080.format(n="13 dấu 使 (thiếu 9, thừa 4)")},
    "L2-PB-08": {"_them_ghi_chu": KIEM_1080.format(n="16 trường môn")},
    "L2-TB-08": {"bien_the": "V17", "gia_tri_bien_the": "(a) luôn dời thuận đều — ví dụ dương độn khớp; trang không có ví dụ âm độn",
                 "trang_thai": ANH + "tr.pdf 252 [in 237] (04/11)",
                 "noi_dung": "Bàn ví dụ Dương 8, giờ Bính Thìn, tuần Giáp Dần (Quý ở 4): Trực Phù Thiên Phụ (gốc 4) đến cung 6 nơi có can giờ Bính. "
                             "Các sao còn lại dời đều +2 theo số gốc: Cầm 7, Tâm 8, Trụ 9, Nhậm 1, Anh 2, Bồng 3, Nhuế 4, Xung 5. Mỗi sao mang can địa bàn ở cung gốc.",
                 "ghi_chu": "Đối chiếu ảnh 04/11: trang chỉ có ví dụ dương độn, không có câu 'dương thuận âm nghịch' cho sao; câu đó là bản nháp N0316 suy rộng, đã bỏ. "
                            "Lưu Kim Lượng (người dựng lại bàn quyển 38) ghi rõ sao 'âm dương đều thuận' (tr.pdf 245 [in 230]). Trùng ý dòng L2-TB-07."},
    "L2-PB-04": {"bien_the": "V17", "gia_tri_bien_the": "(a) luôn dời thuận đều (mặc định theo CQ, bảng tr.143–144)",
                 "_them_ghi_chu": KIEM_1080.format(n="140 trường sao/can thiên bàn")},
    "L2-PB-05": {"bien_the": "V17", "gia_tri_bien_the": "(b) âm độn bay nghịch, thứ tự sao đảo (CQ tr.25, lời thơ Cam thị)",
                 "trang_in": "10", "trang_thai": ANH + "tr.pdf 25 [in 10] (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: câu thơ thuộc bài 「甘氏异传秘诀歌」 (bí quyết dị truyền họ Cam) mà CQ dẫn ở phần tựa, không phải phép của bảng lập sẵn. "
                            "Ảnh in đúng 「艮驰」, 「易天干」 (lỗi chỉ ở văn bản OCR). Bảng của sách (vd. Âm 7 tr.pdf 143) cho sao dời thuận đều → giá trị (b) không mặc định."},
    "L2-PB-09": {"trang_in": "10", "trang_thai": ANH + "tr.pdf 25 [in 10] (04/11); giá trị (b) không mặc định",
                 "ghi_chu": "Đối chiếu ảnh 04/11: cùng bài thơ Cam thị dị truyền như dòng L2-PB-05, không phải phép bảng lập sẵn của CQ (9 môn luôn bay thuận, xem L2-PB-08). "
                            "Câu 「有时超五理当然」 không nêu khi nào bỏ cung 5, nên (b) chưa lập trình trọn được."},
    "L0-LP-20": {"trang_in": "13", "trang_thai": ANH + "tr.pdf 28 [in 13] (04/11)",
                 "noi_dung": "Khi gặp điềm, đếm số (tiếng, chữ, vật…) để định giờ: số 1 là giờ Tý, 2 Sửu, 3 Dần… Ngày Giáp/Kỷ khởi Giáp Tý, nên số n là giờ thứ n của vòng 60 giờ: "
                             "13 là Bính Tý (lượt Tý thứ hai), 25 Mậu Tý, 37 Canh Tý, 49 Nhâm Tý; tương tự 2, 14, 26, 38, 50 là Ất Sửu, Đinh Sửu, Kỷ Sửu, Tân Sửu, Quý Sửu. "
                             "Định xong giờ thì dùng Trực Phù, Trực Sử phi bố lập bàn.",
                 "ghi_chu": "Đối chiếu ảnh 04/11: ảnh in 「即作第二次丙子时…五次戊子、庚子、壬子。再遇多，五子时尽，即作乙丑、丁丑、己丑、辛丑、癸丑」, "
                            "tức đếm liên tục vòng 60 giờ (OCR 王字→壬子, 乙五→乙丑 đã sửa). Suy luận, sách không nói thẳng: ngày khác Giáp/Kỷ khởi theo Ngũ thử độn; số quá 60 thì vòng lại (「千时万时，皆可仿此」)."},
    "L1-SC-06": {"trang_thai": ANH + "CQ tr.pdf 106 [in 91], 124 [in 109] (04/11): lỗi in của sách; phần DGDN, KNCM (sách tham khảo) chưa soát ảnh",
                 "ghi_chu": "Đối chiếu ảnh 04/11: cả bảng Dương 6 cục (tr.pdf 106) lẫn Dương 9 cục (tr.pdf 124) đều in 「芒种下」 → lỗi in của sách, không phải OCR. "
                            "Mang chủng 6-3-9 nên Dương 6 là thượng nguyên. Khi lập trình, dùng bảng chung."},
    "L1-DC-04": {"trang_in": "9", "trang_thai": ANH + "tr.pdf 24 [in 9] (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: văn bản đúng 「一气有一百八十二时零五刻有奇…一时一局，十五日共一百八十局，其余二时零五刻，则为闰局也」. "
                            "Số khớp: một khí ≈ 15,22 ngày ≈ 182,6 giờ ≈ 182 giờ 5 khắc (1 giờ ≈ 8⅓ khắc); trừ 180 cục còn 2 giờ 5 khắc. 'Nhất thời nhất cục' là mỗi giờ một cục."},
    "L1-DC-07": {"trang_thai": ANH + "tr.pdf 91–93 [in 71–73] (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: TKCM không tự mâu thuẫn. Tr.in 72 tác giả đồng ý hoãn nhuận (siêu 9 ngày chưa quá 9, tức cách (a) '>9'). "
                            "Tr.in 73 chỉ kể cả hai ý ('超过九天还是达到九天头上就置闰') rồi bác mọi phép đặt nhuận và chủ trương Tháo Bổ (mục 「提倡使用拆补法定局」). "
                            "Vì TKCM dùng Tháo Bổ nên V9 không áp cho mặc định Dương Bàn."},
    "L1-DC-19": {"gia_tri_bien_the": "(a) Khởi nguyên theo chi của giờ giao tiết (mặc định theo MP-LD)", "trang_thai": ANH + "tr.pdf 2 (04/11)",
                 "noi_dung": "Minh Pháp định cục theo giờ giao tiết khí, lấy giờ làm chuẩn, không dùng cục vượt ra ngoài tiết khí. Xét chi của giờ giao tiết:\n"
                             "- Tý/Ngọ/Mão/Dậu → bắt đầu Thượng cục.\n- Dần/Thân/Tỵ/Hợi → bắt đầu Trung cục.\n- Thìn/Tuất/Sửu/Mùi → bắt đầu Hạ cục.\n"
                             "Từ nguyên đã khởi, nối tiếp theo vòng (trung → hạ → thượng …), mỗi nguyên 5 ngày, tới lần giao tiết sau thì lại lấy giờ giao tiết mới làm mốc. "
                             "Ví dụ trong sách: giao tiết giờ Hợi ngày Ất Sửu → dùng Trung cục, rồi Hạ, rồi Thượng.",
                 "ghi_chu": "Đối chiếu ảnh 04/11 (bản đánh máy, không có lỗi OCR): 「以时为准。如立春或冬至节，子时交冬至，为子午卯酉为上局…寅申巳亥为中局，辰戌丑未为下局」 "
                            "và 「以故五日为一元」. Ví dụ Ất Sửu giờ Hợi: chi giờ Hợi → Trung, khớp. Bản gom cũ ghi 'phù đầu' là sai: giờ Tý giao tiết luôn là Thượng, "
                            "điều mà cách lấy phù đầu của giờ không cho. Sách không nhắc đặt nhuận."},
    "L1-TT-08": {"gia_tri_bien_the": "(a) Giáp lấy nghi tuần thủ riêng (MP-LD tr.3, tr.22)", "trang_thai": ANH + "tr.pdf 3, 15, 22 (04/11)",
                 "noi_dung": "Trong Minh Pháp, Giáp ẩn dưới nghi tuần thủ của từng tuần: Giáp Tý–Mậu, Giáp Tuất–Kỷ, Giáp Thân–Canh, Giáp Ngọ–Tân, Giáp Thìn–Nhâm, Giáp Dần–Quý "
                             "(lời chú tr.3; bảng 遍干 tr.22: 甲子戊戊, 甲戌己己, 甲申庚庚…). Khi xét can gia can, bình thường luận theo nghi hiển lộ. "
                             "Chỉ đọc nghi đó thành Giáp (vd. 'Giáp gia Nhâm', 'Bính gia Giáp') khi gặp giờ Lục Giáp, việc chiêm dùng tới Giáp, hoặc niên mệnh thuộc Giáp (tr.15).",
                 "ghi_chu": "Đối chiếu ảnh 04/11: câu 「夫甲隐戊宫，何由辨之」 ở tr.15 là lời chú phần cách cục, lấy Mậu làm ví dụ (suy luận); tr.3 và tr.22 cho mỗi Giáp một nghi riêng. "
                            "Bản gom cũ ghi 'mọi Giáp lấy Mậu' là theo MP-TXL (nguồn phụ), không phải MP-LD → chuyển dòng này sang V13 (a)."},
    "L1-KC-09": {"trang_in": "194",
                 "trang_thai": ANH + "tr.pdf 209 [in 194] (04/11): phép cửu tinh tử bạch chọn ngày, không phải khởi cục Phi Bàn; "
                               "anh Dũng duyệt 04/11: Phi Bàn chưa có nguồn Nhật gia (KHUNG mục 7)",
                 "noi_dung": "Trong lời giải bài phú chọn ngày: năm, tháng, ngày, giờ đều chia Tam Nguyên. Năm và tháng dùng âm cục 1-4-7; ngày sau Đông Chí dùng dương cục 1-7-4, "
                             "sau Hạ Chí dùng âm cục 9-3-6; dương thuận, âm nghịch. Cách dùng: từ cung số cục khởi Giáp Tý, đếm tới can chi năm/tháng, được cung nào thì đưa sao tử bạch "
                             "của cung đó vào Trung cung rồi bay thuận 9 cung, xét sinh khắc; Ngũ Hoàng hung nhất. Ví dụ Dương 1: cung 1 Giáp Tý, 2 Ất Sửu, 3 Bính Dần, 4 Đinh Mão; "
                             "năm/tháng Đinh Mão thì Tứ Lục vào Trung, Ngũ Hoàng ở Càn, Lục Bạch ở Đoài.",
                 "ghi_chu": "Đối chiếu ảnh 04/11: 「即将年月干支所到宫之星，提入中宫，顺飞九宫，以查生克吉凶」 — phép phi tinh tử bạch, không lập bàn thời như Phi Bàn. "
                            "Bản gom cũ ghi 'lập bàn như thời bàn với can chi năm/tháng/ngày' là sai. Câu 'dương thuận, âm nghịch' áp cho việc đếm Giáp Tý; sao luôn bay thuận."},
    "L1-KC-10": {"trang_thai": ANH + "tr.pdf 5 (04/11); độ dài một thế là suy từ số, khớp hai mốc",
                 "ghi_chu": "Đối chiếu ảnh 04/11: bản đánh máy, 「洪（武？）」 là chú của người đánh máy, 「己庚辰」 nên đọc 「已庚辰」 (suy luận). "
                            "Một thế = 30 năm: 129600 ÷ 4320 = 30. Khớp mốc: Hồng Vũ 17 (1384, Giáp Tý) là thế Giáp Tý; tới Đồng Trị 3 (1864, Giáp Tý) qua 480 năm = 16 thế → thế Canh Thìn, đúng như sách. "
                            "Một cục = 60 thế = 1800 năm; một hội = 6 cục = 10800 năm. Hạ Vũ ≈ 1384 − 3600 = 2217 TCN (Hạ Chí 9 → 3 → 1384 sang 6)."},
    "L1-KC-13": {"trang_thai": "Cần soát — đã đối chiếu ảnh tr.pdf 5 (04/11); còn mở: năm chi Tý bắt đầu ở Đông Chí cuối năm Tý hay đầu năm Tý",
                 "ghi_chu": "Đối chiếu ảnh 04/11 (bản đánh máy): 「于此六十日有奇为一元，冬至、雨水、谷雨、夏至、处暑、霜降六日乃换元之日也」. Sáu ngày này cách nhau 4 tiết ≈ 61 ngày, "
                            "khớp 'hơn 60 ngày một nguyên'; mỗi năm 6 nguyên = 2 khí × 3 nguyên. Năm Tý: Đông Chí thượng/trung/hạ rồi Tiểu Hàn thượng/trung/hạ, đổi nguyên ở 6 ngày trên. "
                            "Chưa rõ năm chi tính từ Đông Chí nào (lệch nhau một năm) → cần nguồn khác hoặc anh quyết. MP-CB (N0675) trùng."},
    "L2-DB-03": {"trang_in": "1", "trang_thai": ANH + "tr.pdf 16 [in 1], 19 [in 4] (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: tr.pdf 16 in 九宫八卦图 với màu từng cung; tr.pdf 19 [in 4] có bảng 「九宫八卦五行」 ghi đủ: 巽四绿木, 离九紫火, 坤二黑土, 震三碧木, 中五黄土, "
                            "兑七赤金, 艮八白土, 坎一白水, 乾六白金. Lỗi chữ (翼, 欧) chỉ ở văn bản OCR. Khớp KNCM (N0442)."},
    "L2-TB-09": {"trang_thai": ANH + "toàn bộ 196 khối giờ có ô lệch, tr.pdf 77–183 (04/11); kiểm máy 1080/1080 bàn",
                 "noi_dung": "Bảng lập sẵn 1080 cục Phi Bàn của CQ (tr.pdf 77–183: Dương 1→9 rồi Âm 9→1, mỗi cục 1 trang lót + 5 trang × 12 giờ) "
                             "có 274 trường in sai ở 191 bàn (0,28% của 97 200 trường). Khi dùng làm dữ liệu kiểm thử phải dùng bảng đã đính chính "
                             "du-lieu-kiem-thu/CQ_phi_ban_1080_dap_an.csv (chữ in + 274 đính chính trong CQ_phi_ban_dinh_chinh.csv), không dùng chữ in. "
                             "Các nhóm lỗi: cả thiên bàn giờ Đinh Mão Dương 7 in nhầm thành của giờ Ất Sửu (tr.pdf 113); hàng sao Âm 9 Mậu Thìn in lệch (tr.pdf 131); "
                             "thần địa bàn in sai lặp suốt tuần (Dương 3 tuần Giáp Thìn ô Trung, Dương 9 tuần Giáp Thân ô Ly, Âm 9 tuần Giáp Ngọ ô Trung…); "
                             "đảo 乙/丁 ở Tốn–Khôn Dương 5 Nhâm Thân, Quý Dậu; thiếu dấu 使 9 bàn, thừa 4 bàn; còn lại là lỗi lẻ một ô "
                             "(vd. tr.91 Quý Tỵ Ly 辅心辛→蛇心辛, tr.121 Kỷ Hợi Trung 常己乙→常柱乙). Tên giờ tr.pdf 175 in 「癸己时」 (đúng 癸巳).",
                 "ghi_chu": "Kiểm máy 04/11 (ma-nguon/cong_cu/so_hoa_bang_cq.py, so_bang_cq.py): so từng ô với L1 (can địa bàn), L2-TB-07/L2-PB-04 (sao, can), "
                            "L2-PB-07 (Trực Sử), L2-PB-08 (môn), L2-PB-10 (thần thiên bàn), L2-YT-09 (thần địa bàn). Lệch 281 trường; xem ảnh trang cả 196 khối giờ có lệch: "
                            "273 trường ảnh in đúng chữ sai (lỗi in), 8 trường ảnh in đúng quy tắc (bản soát ảnh đọc sai, đã sửa theo ảnh); thêm 1 lỗi in bị bản soát ảnh "
                            "tự sửa (Âm 4 Canh Thìn ô Đoài, ảnh 「日任戊」). Không cụm lệch nào trái quy tắc một cách có hệ thống: mỗi cụm chỉ ở 1–10 giờ liền nhau, "
                            "các giờ khác cùng cục đều khớp. Mẫu 6 bàn không lệch xem trọn ảnh (54 ô) khớp hết → lỗi in bị che là hiếm. "
                            "Đã bắt đủ 40 ô ghi trong dòng này và L2-YT-09 trước đây (kể cả N0213, ô Cấn Bính Thân); riêng ô Càn Dương 1 Ất Hợi ảnh in đúng 勾, chỉ là lỗi OCR."},
    "L2-TH-13": {"trang_thai": ANH + "tr.pdf 3, 5, 6, 26 (04/11); nghĩa 'sau Ngọ' do anh Dũng quyết 04/11: sau giờ Ngọ",
                 "gia_tri_bien_the": "(a) 'Sau Ngọ' = sau giờ Ngọ: giờ Tý→Ngọ dùng Câu Trần/Chu Tước, giờ Mùi→Hợi dùng Bạch Hổ/Huyền Vũ, cả hai độn (anh Dũng quyết 04/11, mặc định)",
                 "noi_dung": "Cửu thần gồm: Trực Phù, Đằng Xà, Thái Âm, Lục Hợp, Câu Trần, Thái Thường, Chu Tước, Cửu Địa, Cửu Thiên. "
                             "'Sau Ngọ' (午後) là sau giờ Ngọ (giờ Ngọ: 11:00–13:00): giờ Mùi, Thân, Dậu, Tuất, Hợi thì Câu Trần đổi thành Bạch Hổ, Chu Tước đổi thành Huyền Vũ; "
                             "giờ Tý tới giờ Ngọ giữ Câu Trần, Chu Tước. Xét theo chi giờ nên không phụ thuộc ranh giới ngày (V5). Áp cho cả âm lẫn dương độn.",
                 "ghi_chu": "Đối chiếu ảnh 04/11: câu thơ 「午后白虎玄武治」 ở tr.6; lời chú gốc nói việc dùng Câu/Hổ/Huyền/Chu xét theo âm dương độn, trước hay sau Ngọ, và tùy việc, "
                            "'người học theo kinh mà tự ngộ'. Người hiệu chú hiểu 午月后 là âm độn → Hổ/Huyền. Nhưng 2 bàn âm độn của sách (Âm 2 tr.3, Âm 6 tr.26) đều dùng Câu Trần/Chu Tước. "
                            "Tham khảo: CQ tr.pdf 19 [in 4] (Phi Bàn) ghi rõ âm độn dùng Bạch Hổ/Huyền Vũ; bàn mẫu Âm 3 của MP-TXL (tr.pdf 50–51) dùng 虎. "
                            "Tra web 04/11: các bản chép Minh Pháp trên cnblogs, yi958 chỉ có câu thơ, không có lời giải 'sau Ngọ'; 奇門遁甲統宗 quyển 2 (Wikisource) ghi âm độn "
                            "'朱雀下有玄武，勾陈下又白虎', tức chỉ cho thấy cặp tên, không định nghĩa 'sau Ngọ'. "
                            "Bản chép tay MP-CB (ảnh tr.pdf 11–12) cùng chữ 「午後白虎玄武治」, 「陰遁陽遁午前午後之別」 (OCR đọc nhầm 午 thành 年) → hai bản không khác chữ. "
                            "Lời chú gốc kể 'âm/dương độn' và 'trước/sau Ngọ' là hai tiêu chí riêng, nên 'sau Ngọ' khó là âm độn (suy luận, ủng hộ cách hiểu sau giờ Ngọ). "
                            "Anh Dũng quyết 04/11: 'sau Ngọ' là sau giờ Ngọ.Khớp các bàn giờ Tý/Ngọ của sách (tr.3, 4: Bính Ngọ, Canh Ngọ; tr.25 Nhâm Ngọ; tr.26 Bính Tý — đều Câu/Chu). "
                            "Ba bàn phần mềm phần blog (tr.28 giờ Kỷ Mùi, tr.29 Kỷ Dậu, tr.31 Giáp Tuất) vẫn in Câu/Chu, không theo quyết định này; không dùng làm đáp án kiểm thử cho tên thần."},
    "L2-PB-10": {"trang_thai": "Có vị trí (khóa khớp theo ô sơ đồ, mức khop-o); đã đối chiếu ảnh tr.pdf 19 [in 4], 101 [in 86], 143 (04/11)",
                 "noi_dung": "Dùng 9 thần. Dương độn (sau Đông Chí): Trực Phù, Đằng Xà, Thái Âm, Lục Hợp, Câu Trần, Thái Thường, Chu Tước, Cửu Địa, Cửu Thiên, bay thuận. "
                             "Âm độn (sau Hạ Chí): Trực Phù, Đằng Xà, Thái Âm, Lục Hợp, Bạch Hổ, Thái Thường, Huyền Vũ, Cửu Địa, Cửu Thiên, bay nghịch. "
                             "Thần Trực Phù đặt cùng cung với sao Trực Phù; các thần sau lần lượt theo số cung Lạc Thư, có đi qua cung 5.",
                 "ghi_chu": "Đối chiếu ảnh 04/11: tr.pdf 19 [in 4] mục 「九神五行」 ghi nguyên văn hai bộ, 「冬至后阳遁顺布」, 「夏至后阴遁逆布」. "
                            "Khớp bảng Dương 5 Giáp Tý tr.pdf 101 (Phù 5, Xà 6 … Thiên 4) và bảng Âm 7 Ất Sửu tr.pdf 143 (Phù 8, Xà 7, Âm 6, Hợp 5, Bạch 4 …). "
                            "Lưu Kim Lượng cũng ghi 'thần dương thuận âm nghịch' (tr.pdf 245 [in 230]). "
                            + KIEM_1080.format(n="56 trường thần thiên bàn")},
    "L2-PB-11": {"bien_the": "V25", "gia_tri_bien_the": "(b) Giờ Ất/Đinh: can giờ vào Trung 5, bay theo thứ tự Nghi Kỳ (suy đoán của Kim Lượng)",
                 "trang_thai": ANH + "tr.pdf 256 [in 241], 267 [in 252] (04/11); giá trị (b) không mặc định",
                 "ghi_chu": "Đối chiếu ảnh 04/11: ví dụ 22 (Đinh Mão, Âm 1, tr.pdf 267) bàn phần mềm Kim Lượng có 丁 ở Trung rồi 丙4 乙3 戊2 己1 庚9 辛8 壬7 癸6, khớp phép này. "
                            "Nhưng lời luận của chính tác giả ở ví dụ 11 (giờ Ất Dậu, Dương 7, tr.pdf 256) nói 「乙奇从局外飞来暗伏，加地辛」 ở Khảm, tức Ất ở cung Trực Sử theo phép thường → giữ V25 (a) làm mặc định. "
                            "Trùng ý dòng L2-YT-11."},
    "L2-YT-01": {"trang_thai": "Cần soát — đã đối chiếu ảnh tr.pdf 201 [in 186] (04/11); sách không nêu chiều xếp, thuộc lớp luận đoán, hoãn tới khi làm L3+",
                 "ghi_chu": "Đối chiếu ảnh 04/11: 「阴神者，以八将值符加于天上值使之宫而行。时干为阳，故干上之将为阳将。时支为阴，故门上之将为阴神」. Đây là bát tướng (8 thần) trong lời giải phú, "
                            "dùng cho phép 'phiên biến' và 'dư khí' khi luận đoán, không phải bước lập bàn. Chiều xếp không nói; tạm suy theo chiều của bát thần thường (chưa xác nhận)."},
    "L2-YT-09": {"trang_thai": ANH + "tr.pdf 19 [in 4], 91 [in 76], 143, 252 [in 237] (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: tên thần đổi theo độn, không phải lỗi. Bảng lập sẵn: dương độn dùng 勾/朱 (Dương 3 tr.pdf 91: tuần Giáp Thân Phù 5, Xà 6, Âm 7, Hợp 8, Câu 9, Thường 1, Chu 2, Địa 3, Thiên 4), "
                            "âm độn dùng 白/元 và bay nghịch (Âm 7 tr.pdf 143: Phù 7, Xà 6, Âm 5, Hợp 4, Bạch 3, Thường 2, Huyền 1, Địa 9, Thiên 8); khớp 「九神五行」 tr.pdf 19. "
                            "Bàn phần mềm Kim Lượng quyển 38 (vd. tr.pdf 252) dùng 白/玄 cả ở dương độn, khác bảng gốc; lời luận tác giả tr.pdf 256 gọi thần đó là 勾陈. "
                            "Kim Lượng ghi 「天地盘九神全用」 (tr.pdf 245 [in 230]). Lỗi in đã xem ảnh: tuần Giáp Thìn Dương 3 (tr.92–93) ô Trung ghi 天, đúng là 地; tr.99 乙卯 离 ghi 蛇, đúng là 符; "
                            "pdf 131 giờ Giáp Tuất, Ất Hợi hàng trên còn sót thần tuần Giáp Tý. Ô Càn Dương 1 giờ Ất Hợi (tr.pdf 77) ảnh in đúng 勾, chữ 常 chỉ là lỗi OCR. "
                            "Kiểm máy 04/11 toàn bảng 1080 cục: 43 trường thần địa bàn in sai, đều là lỗi in đã xem ảnh, không trái quy tắc (xem L2-TB-09)."},
    "L2-YT-10": {"trang_thai": ANH + "tr.pdf 252 [in 237], 256 [in 241] (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: bàn Dương 8 Bính Thìn (tr.pdf 252) khớp từng ô 6丙 7丁 8戊 9己 1庚 2辛 3壬 4甲 5乙; lời luận 「又得天丙飞伏」 ở Càn. "
                            "Giờ Ất Dậu (tr.pdf 256): 乙 ở Khảm (cung Trực Sử), lời luận tác giả 「乙奇从局外飞来暗伏，加地辛成龙逃走凶格」 xác nhận phép thường áp cả giờ Ất. "
                            "Hai cách (từ cung Trực Sử, hoặc Giáp ở cung tuần thủ) cho cùng kết quả. Sách nói 25 ví dụ có 15 dùng Ám Can."},
    "L2-YT-11": {"trang_thai": ANH + "tr.pdf 245 [in 230], 256 [in 241], 267 [in 252] (04/11); giá trị (b) không mặc định",
                 "ghi_chu": "Đối chiếu ảnh 04/11: phép riêng là suy đoán của Lưu Kim Lượng ('似乎', tr.pdf 267), khớp bàn phần mềm ví dụ 22 (Đinh Mão: 丁 Trung, rồi 丙 乙 戊 己 庚 辛 壬 癸 âm nghịch). "
                            "Trái với lời luận tác giả ở ví dụ 11 (giờ Ất Dậu, tr.pdf 256: Ất ám phục ở Khảm cung Trực Sử) → V25 (a) mặc định."},
    "L2-YT-12": {"trang_thai": ANH + "tr.pdf 25, 26 (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11, khớp từng ô: Dương 6 tuần Giáp Tuất (Kỷ ở Đoài 7, tr.25): Phù 7, Xà 8, Âm 9, Hợp 1, Câu 2, Thường 3, Chu 4, Địa 5, Thiên 6. "
                            "Âm 6 tuần Giáp Tuất (Kỷ ở Trung 5, tr.26): Phù 5, Xà 4, Âm 3, Hợp 2, Câu 1, Thường 9, Chu 8, Địa 7, Thiên 6. Cả hai bàn dùng Câu Trần/Chu Tước. "
                            "Văn bản không nói ý nghĩa hàng thần cuối ô (tương ứng 'thiên địa bàn cửu thần' của CQ). Phần ám can chi xem dòng L2-YT-13."},
    "L2-YT-13": {"trang_thai": ANH + "tr.pdf 3–6, 25, 26 (04/11)",
                 "ghi_chu": "Đối chiếu ảnh 04/11: lời gốc 「甲子起子己戌施」 (tr.5) và 「复自甲数而至癸，位位暗干可知之…与时支同行」 (tr.6): đếm Giáp tới Quý nên Quý rơi lại tuần cung; chỉ 10 can chi của tuần. "
                            "Bàn tr.25 (Dương 6: 甲戌 7, 乙亥 8 … 壬午 6, 癸 ở 7) và tr.26 (Âm 6: 甲戌 5, 乙亥 4 … 壬午 6, 癸 ở 5) khớp từng ô, tuần cung là cung địa bàn của nghi tuần thủ. "
                            "Bàn tr.3–4 (phần mềm 'siêu cấp kỳ môn phi cung pháp') bày khác: can giờ ở cung Trực Sử rồi bay theo thứ tự Nghi Kỳ (kiểm 3 bàn đều khớp) — "
                            "đúng như người hiệu chú nghi 「可能暗干同下例起法不同」; không theo lời gốc nên không dùng. MP-TXL nói thường bỏ can thứ 10."},
    "L2-TB-10": {"bien_the": "V19", "gia_tri_bien_the": "(a) luôn thuận (mặc định theo MP-LD tr.5)"},
    # Lượt 0c Minh Pháp (06/12/2026, bao-cao/luot-0c-minh-phap): phép 括囊 lập trình, khớp 9 bàn MP-TXL đã đối ảnh từng ô
    "L2-TB-11": {"bien_the": "V19", "gia_tri_bien_the": "(b) dương thuận, âm nghịch (Quát Nang, MP-TXL)",
                 "trang_thai": ANH + "9 bàn 括囊 MP-TXL tr.pdf 18, 33, 34, 46, 50, 51, 55, 82, 100 (06/12)",
                 "_thay_noi_dung": [("Thiên bàn ám can chi: 10 can chi của tuần đặt từ cung Trực Phù trên thiên bàn",
                                     "Thiên bàn ám can chi: 9 can chi 甲…壬 của tuần (sách không đặt 癸) đặt từ cung Trực Phù "
                                     "trên thiên bàn")],
                 "_them_ghi_chu": "Lượt 0c (06/12/2026): 括囊 là phép lập bàn thứ hai của MP-TXL (tr.pdf 3, 14–17), không phải "
                                  "dẫn để so sánh; lập trình = V19 b + V24 b + V47 b (kmdg/l2_phi_ban.py, l2_minh_phap.py), máy "
                                  "khớp 9 / 9 bàn 括囊 của sách đủ 13 yếu tố mỗi cung; mặc định vẫn 鸣法 (V19 a)."},
    "L2-NB-13": {"vi_tri": "tr.pdf 16", "trang_in": "14",
                 "trang_thai": ANH + "9 bàn 括囊 MP-TXL tr.pdf 18, 33, 34, 46, 50, 51, 55, 82, 100 (06/12)",
                 "_thay_noi_dung": [("Nhân bàn ám can chi: 10 can chi của tuần đi theo minh Trực Sử",
                                     "Nhân bàn ám can chi: 9 can chi 甲…壬 của tuần (sách không đặt 癸) đi theo minh Trực Sử")],
                 "_them_ghi_chu": "Lượt 0c (06/12/2026): câu khóa ở tr.pdf 16 (trước ghi tr.pdf 15). Là phép 括囊 của MP-TXL "
                                  "(tr.pdf 14 「在括囊起局中，九星和九门也按照阳顺阴逆」), không trái MP-TXL ở các trang khác: "
                                  "các trang đó giảng phép 鸣法. 暗值使 (cung đối xung, 阳逆阴顺; tuần thủ ở 5 thì 黄门, tr.pdf 17) "
                                  "lập ở kmdg/l2_minh_phap.py (V47 b); máy khớp 9 / 9 bàn 括囊."},
    "L2-PB-15": {"trang_thai": ANH + "9 bàn 括囊 MP-TXL (06/12): 4 bàn âm độn khớp (b), không khớp (a)",
                 "_them_ghi_chu": "Lượt 0c (06/12/2026): V24 (a) và (b) chỉ khác nhau khi sao bay nghịch (V19 b, âm độn); "
                                  "lập trình ở kmdg/l2_phi_ban.py."},
    "L2-PB-14": {"bien_the": "V19", "trang_thai": "Có vị trí (khóa khớp máy); mâu thuẫn đã giải bằng đối chiếu ảnh MP-LD tr.5, tr.26 (04/11)", "gia_tri_bien_the": "(a) luôn thuận (MP-TXL, Minh Pháp khởi cục; khớp MP-LD)",
                 "ghi_chu": "Khớp MP-LD tr.5 và bàn Âm 6 cục MP-LD tr.26. Chỉ ví dụ Niên gia năm 1645 (MP-TXL tr.pdf 33, N0777) cho sao bay nghịch, xem dòng L2-TB-11."},
    "L2-PB-13": {"bien_the": "V19", "trang_thai": "Có vị trí (khóa khớp máy); đã đối chiếu ảnh tr.25–26 (04/11)", "gia_tri_bien_the": "(a) luôn thuận (mặc định theo MP-LD)",
                 "noi_dung": "Các bước:\n(1) Địa bàn: từ cung số cục, bay theo Lạc Thư (dương thuận, âm nghịch) thứ tự 戊己庚辛壬癸丁丙乙; Trung 5 cũng nhận một can.\n"
                             "(2) Trực Phù: là sao gốc ở cung có nghi tuần thủ, bay tới cung địa bàn có thời can (hoặc can của trụ đang dùng: năm/tháng). Các sao khác theo số gốc 蓬1 芮2 冲3 辅4 禽5 心6 柱7 任8 英9, luôn tăng dần (thuận) ở cả hai độn, qua cả cung 5. Mỗi sao mang can địa bàn ở cung gốc làm can thiên bàn. Trung cung luôn có một sao.\n"
                             "(3) Trực Sử: là môn gốc ở cung tuần thủ. Từ cung gốc đi số bước bằng khoảng cách từ tuần thủ đến giờ (dương thuận, âm nghịch, qua 5). Các môn khác theo thứ tự 休1 死2 伤3 杜4 中5 开6 惊7 生8 景9, luôn thuận.\n"
                             "(4) Cửu thần: 值符 đặt ở cung sao Trực Phù, rồi lần lượt 螣蛇, 太阴, 六合, 勾陈, 太常, 朱雀, 九地, 九天 (dương thuận, âm nghịch).",
                 "ghi_chu": "Bàn mẫu tr.25 là Dương 6 cục, tr.26 là Âm 6 cục (người biên lập bằng phần mềm 'siêu cấp kỳ môn tháo bổ phi cung'). Đối chiếu ảnh 04/11: ở tr.26 sao (Cầm 8→Tâm 9→Trụ 1…) và môn (Trung 3→Khai 4→Kinh 5…) bay thuận, thần bay nghịch — khớp tr.5. Bản gom trước ghi nhầm 'âm độn giảm dần' cho sao và môn, đã sửa. Can đi cùng sao (V24 giá trị a).",
                 "_bo_phu": ["N0777"]},
    # Chuyển Bàn lượt 1a (KE_HOACH_L2_CHUYEN_BAN mục 7): đối chiếu ảnh trang + đo trên bàn TKCM chép từ ảnh, 10/11/2026
    # Chuyển Bàn lượt 3 (KE_HOACH_L2_CHUYEN_BAN mục 7): V32, nguồn phụ TKCM / KNCM, kiểm máy bằng mã l2_chuyen_ban, 10/11/2026
    "L0-LP-17": {"bien_the": "V32", "gia_tri_bien_the": "(a) đúng giờ:phút giao tiết (mặc định, anh Dũng chốt 09/11/2026)",
                 "_them_nguon_phu": ["KNCM tr.pdf 96 [in 68] 「16时12分以前应该用阳遁三局」"],
                 # trạng thái giữ nguyên chữ: dòng này nằm trong khối nguồn tứ trụ của JSON Phi Bàn (tiêu chí T1 không đổi một chữ)
                 "_them_ghi_chu": "Nguồn phụ KNCM tr.pdf 96 [in 68] đã đối chiếu ảnh 09/11/2026. V32 (a): KNCM tr.pdf 96–97 [in 68–69] nói rõ đổi cục đúng phút giao tiết (Hạ chí 2001 giao 16:12, "
                                  "trước 16:12 dùng Dương 3; Tiểu thử 2001 giao 9:52). Giá trị (b) từ đầu thời thần: dòng L1-DC-26."},
    "L1-DC-03": {"_thay_noi_dung": [("Từ đúng thời thần giao tiết trở đi (kể cả giữa ngày) dùng bộ số cục của tiết mới.",
                                     "Từ lúc giao tiết trở đi (kể cả giữa ngày) dùng bộ số cục của tiết mới; 'lúc giao tiết' tính đúng "
                                     "giờ:phút hay từ đầu thời thần có giao tiết là biến thể V32 (L0-LP-17 giá trị a, mặc định; "
                                     "L1-DC-26 giá trị b).")],
                 "_them_ghi_chu": "Sửa 10/11/2026: câu 'từ đúng thời thần giao tiết' đổi thành dẫn V32. Bàn ví dụ TKCM, KNCM lập theo "
                                  "siêu thần / trí nhuận (sách gọi chung 「置闰法」, vd TKCM tr.pdf 186, 348; 31 bàn siêu thần + 2 bàn trí nhuận "
                                  "trong 240 bàn số hóa) là lệch đã biết, không phải quy tắc: anh Dũng chốt 10/11/2026 hệ thống chỉ định cục "
                                  "theo Tháo Bổ, không làm siêu thần, không làm trí nhuận."},
    "L1-TP-06": {"_them_nguon_phu": ["TKCM tr.pdf 70 [in 50] 「值使死门运转到五宫，寄二宫」", "KNCM tr.pdf 189 [in 161] 「落5宫寄2宫」"],
                 "trang_thai": "Có vị trí (khóa khớp máy); nội dung khớp sách chủ đạo TKCM tr.pdf 70 [in 50] đã đối chiếu ảnh (10/11, "
                               "xem L2-NB-04); câu DGDN là sách điện tử, không có ảnh trang",
                 "_them_ghi_chu": "Soát 10/11/2026: sách chủ đạo có nói rõ — TKCM tr.pdf 70 [in 50] 「值使死门运转到五宫，寄二宫」 (dòng L2-NB-04). "
                                  "Hai ví dụ của DGDN khớp máy (Âm 7 giờ Bính Dần: 7→6→5, ký 2; Dương 8 giờ Tân Mão: cung 8)."},
    "L2-DB-12": {"gia_tri_bien_the": "(a) luôn ký Khôn 2 ở cả hai độn theo sách chủ đạo TKCM tr.pdf 446 (L2-KG-02); DGDN chỉ nêu dương độn",
                 "_them_nguon_phu": ["TKCM tr.pdf 115 [in 95] 「因五宫寄二宫，随二宫天盘一起转动」", "TKCM tr.pdf 446 [in 426] 「中五宫一律寄坤二宫」"],
                 "trang_thai": "Có vị trí (khóa khớp máy); nội dung khớp sách chủ đạo TKCM tr.pdf 114–115 [in 94–95], 446 [in 426] đã đối "
                               "chiếu ảnh (10/11, xem L2-KG-02, L2-KG-06); câu DGDN là sách điện tử, không có ảnh trang",
                 "_them_ghi_chu": "Soát 10/11/2026: âm độn cũng ký Khôn 2 — TKCM tr.pdf 446 [in 426] 「中五宫一律寄坤二宫」; bàn âm độn của TKCM, "
                                  "KNCM đều ghi can Trung 5 ở ô Khôn 2 (vd TKCM tr.pdf 117 Âm 8)."},
    "L2-KG-02": {"trang_thai": ANH + "tr.pdf 446 [in 426] 「中五宫一律寄坤二宫」 (10/11)",
                 "_them_nguon_phu": ["KNCM tr.pdf 63 [in 35] 「永远寄坤2宫」"],
                 "_them_ghi_chu": KIEM_CB},
    "L2-TB-05": {"trang_thai": ANH + "tr.pdf 113–117 [in 93–97] (10/11)",
                 "_them_ghi_chu": f"Đo trên {CHEP_TKCM}: 8 sao dời cùng số bước trên vòng 1→8→3→4→9→2→7→6 ở 58/58 bàn, "
                                  "cả dương lẫn âm độn; sao mang can địa bàn cung gốc 57/58 (TKCM-046 tr.pdf 278 in sai một can)."},
    "L2-KG-06": {"trang_thai": ANH + "tr.pdf 114–115 [in 94–95] (10/11)",
                 "_them_ghi_chu": f"Đo trên {CHEP_TKCM}: can Trung 5 ở cùng ô với 芮/禽 ở 51/51 bàn có in can đó "
                                  "(7 bàn sách không in can Trung 5 ở ô có 芮, phần lớn là bàn phục ngâm)."},
    "L2-NB-04": {"trang_thai": ANH + "tr.pdf 70 [in 50] (10/11)",
                 "_them_nguon_phu": ["KNCM tr.pdf 189 [in 161] 「落5宫寄2宫」"],
                 "_them_ghi_chu": "Bàn có Trực Sử tới cung 5 đều ghi môn ở ô Khôn 2: tr.pdf 70, 203, 204, 288 (4/4, ảnh 10/11)."},
    "L2-NB-05": {"trang_thai": ANH + "tr.pdf 115, 117 [in 95, 97] (10/11)",
                 "_them_ghi_chu": f"Đo trên {CHEP_TKCM}: 8 môn giữ thứ tự, xoay chiều kim đồng hồ trên vòng 8 cung ở 58/58 bàn, cả hai độn."},
    "L2-TH-04": {"trang_thai": ANH + "tr.pdf 141 [in 121] 「为了简化，我们只用天盘八神」, 446 [in 426] 「一律用天盘八神」 (10/11)",
                 "_them_ghi_chu": f"Đo trên {CHEP_TKCM}: thần 符 cùng ô sao Trực Phù ở 58/58 bàn."},
    "L2-TH-06": {"trang_thai": ANH + "tr.pdf 113, 117 [in 93, 97] (10/11)",
                 "_them_ghi_chu": f"Đo trên {CHEP_TKCM}: 8 thần 符蛇阴合虎武地天 dương thuận, âm nghịch trên vòng 8 cung ở 58/58 bàn "
                                  "(sách ghi Bạch Hổ 虎, Huyền Vũ 武)."},
    "L2-TH-07": {"trang_thai": ANH + "tr.pdf 209, 230, 293 [in 189, 210, 273] (10/11)",
                 "_them_ghi_chu": "Ảnh tr.pdf 411 xem lại 10/11: bàn đó Trực Phù 天心 ở cung 3, không phải ca Trung 5. Bằng chứng cho dòng này "
                                  "là 3 bàn Trực Phù tới 5: tr.pdf 209 (芮), 230 (柱), 293 (芮), đều ghi 符 ở ô Khôn 2."},
    "L1-TP-04": {"trang_thai": ANH + "tr.pdf 116–117 [in 96–97], 246 [in 226] (10/11)",
                 "_them_ghi_chu": "6/6 bàn tuần thủ ở 5 trong tr.pdf 70–300 gọi 禽 làm Trực Phù, 死 làm Trực Sử: "
                                  "tr.pdf 117, 189, 235, 246, 269, 273 (ảnh 10/11); tr.pdf 189 tiêu đề gọi 禽 nhưng lưới ô 2 ghi 芮."},
}
CHUYEN_PHU = {"N0777": "L2-TB-11"}  # nguồn phụ chuyển sang dòng đúng giá trị
# Dòng thêm tay (không qua bản gom): chèn ngay sau dòng có mã `sau`, lấy tầng và chủ đề của dòng đó.
THEM_DONG = [
    {"sau": "L1-DC-03", "ma": "L1-DC-26", "chu_de_nho": "Tháo Bổ: đổi tiết từ đầu thời thần có giao tiết", "phai": "Chung",
     "noi_dung": "Cách đếm của các ví dụ TKCM: thời thần (giờ 2 tiếng) có thời khắc giao tiết được tính trọn vào tiết mới, tức đổi bộ số cục "
                 "từ đầu thời thần đó chứ không đợi đúng phút giao tiết. Ví dụ: Mang chủng 1996 giao 17:41 ngày Quý Dậu, tính từ giờ Dậu "
                 "(17–19 giờ), cả tiết 189 thời thần (ví dụ này nằm trong bài của 赵汉雄 mà TKCM trích ở tr.pdf 97–98; lời của chính tác giả từ tr.pdf 99); Lập xuân 1996 giao 21:08, 「从己亥时交立春以后」 (từ giờ Kỷ Hợi 21–23 giờ) dùng Dương 5; Vũ thủy 1996 giao 17:01, 「开始进入雨水九六三系统」 (từ thời thần Đinh Dậu này vào bộ số Vũ thủy) dùng Dương 6; "
                 "Đại tuyết 2002 「从壬申时开始进入大雪」 (từ giờ Nhâm Thân 15–17 giờ) dùng Âm 4; Hạ chí 1939 「甲申时交夏至节」 dùng Âm 6. "
                 "Nguyên vẫn theo phù đầu như L1-DC-03. Là giá trị (b) của V32; mặc định là (a) đúng giờ:phút (L0-LP-17).",
     "sach": "TKCM", "vi_tri": "tr.pdf 99", "trang_in": "79", "khoa_tra": "从己亥时交立春以后",
     "bien_the": "V32", "gia_tri_bien_the": "(b) từ đầu thời thần có giao tiết (TKCM; không mặc định)",
     "_nguon_phu": ["TKCM tr.pdf 97 [in 77] 「即阴历四月」", "TKCM tr.pdf 100 [in 80] 「开始进入雨水九六三系统」",
                    "TKCM tr.pdf 101 [in 81] 「从壬申时开始进入大雪」"],
     "trang_thai": "Có vị trí (khóa khớp máy); đã đối chiếu ảnh tr.pdf 97–101 ngày 10/11/2026 (lượt 4); kiểm máy 10/11/2026",
     "ghi_chu": "Thêm 10/11/2026 (lượt 3 Chuyển Bàn). Kiểm máy (Skyfield, giờ Bắc Kinh): chạy V32 (b) ra đúng cục sách ghi ở 6 lần giao tiết của "
                "tr.pdf 97–101 — 芒种 1996 (17:40, Dương 3), 立春 1996 (21:07, Dương 5), 雨水 1996 (17:00, Dương 6), 夏至 1939 (15:39, Âm 6), "
                "小暑 1939 (09:18, Âm 5), 大雪 2002 (15:14, Âm 4). Riêng 冬至 2002 sách ghi giao giờ 戊辰 (7–9 giờ), máy tính 09:14 là giờ 己巳: "
                "lệch một thời thần, sách ghi nhầm hoặc dùng lịch khác — không dùng làm ca kiểm. Lượt 4 (10/11/2026) xem ảnh tr.pdf 101: sách đúng là in "
                "「这一天戊辰时交冬至节」, nên đây là chỗ sách lệch đã biết (0 / 240 bàn ví dụ rơi vào ngày này; anh Dũng chốt 10/11/2026 ghi lệch, "
                "không đổi mã). Anh Dũng chốt 09/11/2026 mặc định (a) theo "
                "KNCM (cùng tác giả, viết sau, nói rõ bằng lời); (b) chỉ lập trình cho Chuyển Bàn và chỉ đổi tiết dùng để định cục, "
                "tứ trụ vẫn đổi đúng giờ:phút (tôi tự chọn, sách không nói).",
     "nhap_goc": ""},
]


def ap_duyet(dong, ds):
    them_phu = {}  # mã dòng -> nguồn phụ thêm tay (ghi sau nguồn phụ lấy từ bản gom)
    for moi in THEM_DONG:
        moi = dict(moi)
        sau = moi.pop("sau")
        i = next(k for k, r in enumerate(dong) if r["ma"] == sau)
        them_phu[moi["ma"]] = moi.pop("_nguon_phu", [])
        dong.insert(i + 1, {"tang": dong[i]["tang"], "chu_de": dong[i]["chu_de"], "nguon_phu": "", **moi})
    theo_ma = {r["ma"]: r for r in dong}
    for ma, sua in SUA_DONG.items():
        r = theo_ma[ma]
        them_phu.setdefault(ma, []).extend(sua.pop("_them_nguon_phu", []))
        for cu, moi in sua.pop("_thay_noi_dung", []):
            assert r["noi_dung"].count(cu) == 1, (ma, cu)
            r["noi_dung"] = r["noi_dung"].replace(cu, moi)
        for i in sua.pop("_bo_phu", []):
            r["nhap_goc"] = " ".join(x for x in r["nhap_goc"].split() if x != i)
            theo_ma[CHUYEN_PHU[i]]["nhap_goc"] += " " + i
        them = sua.pop("_them_ghi_chu", "")
        r.update(sua)
        if them:
            r["ghi_chu"] = (r["ghi_chu"] + " " + them).strip()
    for r in dong:
        if r["bien_the"] == "V10":
            r["ghi_chu"] = f"Trục C (phép định cục) — {r['gia_tri_bien_the']}. " + r["ghi_chu"]
            r["bien_the"] = r["gia_tri_bien_the"] = ""
        assert r["bien_the"] not in BO_MA, r["ma"]
        phu = r["nhap_goc"].split()[1:]
        r["nguon_phu"] = " | ".join([nguon_phu(ds[i]) for i in phu] + them_phu.get(r["ma"], []))


def doc_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def doc_nhap():
    ds = {f"N{i:04d}": d for i, d in enumerate(doc_jsonl(NHAP / "quy_tac_nhap.jsonl"), start=1)}
    with (NHAP / "quy_tac_L0_L2.truoc_04-11.csv").open(encoding="utf-8") as f:
        for d in csv.DictReader(f):
            ds["E:" + d["ma"]] = {"sach": d["sach"], "chu_de": d["chu_de"], "phai": d["phai"], "noi_dung": d["noi_dung"],
                                  "vi_tri": d["vi_tri"], "trang_in": d["vi_tri"], "khoa_tra": d["khoa_tra"],
                                  "do_tin": "cao", "ghi_chu": d["ghi_chu"], "kiem_khoa": True}
    return ds


def vi_tri(d):
    if "vi_tri" in d:
        return d["vi_tri"]
    return f"§{d['trang_pdf']}" if d["sach"] in SACH_DOCX else f"tr.pdf {d['trang_pdf']}"


def _trang_in_cq() -> dict:
    """{tr.pdf: trang in} của CQ theo dòng đánh dấu van-ban-sach/CQ/CQ.md (thân sách: trang in = tr.pdf − 15 từ tr.pdf 16,
    đối chiếu ảnh 15/11/2026). Bản nháp API ghi sai trang in CQ (7 dòng chính: 6 dòng lệch +41 ở tr.pdf 17–22, L2-KG-10
    ghi 19 thay 119; 14 nguồn phụ) hoặc để trống ("không in số") — kiểm chéo ảnh trang, bao-cao/truoc-4a/DINH_CHINH.md."""
    import re
    chu = (GOC / "van-ban-sach" / "CQ" / "CQ.md").read_text(encoding="utf-8")
    return {int(p): t for p, t in re.findall(r"<!-- CQ \| trang-pdf (\d+) \| trang-in (\d+) \|", chu) if int(p) >= 16}


TRANG_IN_CQ = _trang_in_cq()


def trang_in(d):
    if d["sach"] in SACH_DOCX:
        return d["trang_in"]  # "quyển · mục" hoặc §
    if d["sach"] == "CQ" and "trang_pdf" in d and int(d["trang_pdf"]) in TRANG_IN_CQ:
        return TRANG_IN_CQ[int(d["trang_pdf"])]
    t = str(d.get("trang_in", "")).strip()
    if d["sach"] in KHONG_SO_TRANG or t in ("", "?"):
        return f"không in số (theo tr.pdf {d['trang_pdf']})"
    return t


def nguon_phu(d):
    return f"{d['sach']} {vi_tri(d)} [in {trang_in(d)}] 「{d['khoa_tra']}」"


def trang_thai(d, can_soat):
    k = d.get("kiem_khoa")
    if k is None and "vi_tri" not in d:
        k = khoa_co_that(d["sach"], d["trang_pdf"], d["khoa_tra"])
    if can_soat or d["do_tin"] == "thap":
        return "Cần soát (độ tin thấp hoặc có mâu thuẫn, xem ghi chú)"
    if k == "khop-o":
        return "Có vị trí (khóa khớp theo ô sơ đồ)"
    return "Có vị trí (khóa khớp máy)"


def main():
    ds = doc_nhap()
    gom = {g["nhom"]: g for g in doc_jsonl(NHAP / "gom.jsonl")}
    di_dau, dong, loai, bt_moi = {}, [], [], []
    so_v = 10
    for nhom, (tang, ten) in NHOM_GOM.items():
        g = gom[nhom]
        doi = {}
        for b in g["bien_the_moi"]:
            doi[b["ma_tam"]] = f"V{so_v}"
            bt_moi.append((f"V{so_v}", b["ten"], b["mo_ta"] + " — giá trị: " + b["gia_tri"], nhom))
            so_v += 1
        tam = []
        for q in g["quy_tac"]:
            d = ds[q["nguon_chinh"]]
            if q["nguon_chinh"] in di_dau:
                continue  # trùng: giữ lần đầu
            phu = [i for i in q["nguon_phu"] if i not in di_dau and i != q["nguon_chinh"]]
            di_dau[q["nguon_chinh"]] = ("chinh", nhom)
            for i in phu:
                di_dau[i] = ("phu", nhom)
            bt = doi.get(q["bien_the"], q["bien_the"]).strip()
            tam.append({
                "tang": tang, "chu_de": ten, "chu_de_nho": q["chu_de_nho"], "phai": q["phai"],
                "noi_dung": q["noi_dung"], "sach": d["sach"], "vi_tri": vi_tri(d), "trang_in": trang_in(d),
                "khoa_tra": d["khoa_tra"], "bien_the": bt, "gia_tri_bien_the": q["gia_tri_bien_the"] if bt else "",
                "nguon_phu": " | ".join(nguon_phu(ds[i]) for i in phu),
                "trang_thai": trang_thai(d, q["can_soat"]), "ghi_chu": q["ghi_chu"],
                "nhap_goc": " ".join([q["nguon_chinh"], *phu]),
            })
        for x in g["loai"]:
            if x["id"] not in di_dau:
                di_dau[x["id"]] = ("loai", nhom)
                loai.append({"id": x["id"], "nhom": nhom, "sach": ds[x["id"]]["sach"], "vi_tri": vi_tri(ds[x["id"]]),
                             "noi_dung": ds[x["id"]]["noi_dung"], "ly_do": x["ly_do"]})
        # phái theo thứ tự cố định; trong phái, sách chủ đạo trước (giữ thứ tự thuật toán của bản gom)
        tam.sort(key=lambda r: (THU_TU_PHAI.index(r["phai"]), r["sach"] not in CHU_DAO[r["phai"]]))
        for i, r in enumerate(tam, start=1):
            dong.append({"ma": f"{nhom}-{i:02d}", **r})

    # ví dụ kiểm thử -> du-lieu-kiem-thu
    vi_du = []
    for i, d in ds.items():
        if i.startswith("N") and nhom_cua(d["chu_de"]) is None:
            di_dau[i] = ("vi-du", "du-lieu-kiem-thu")
            vi_du.append({"ma": f"VD-{i}", "sach": d["sach"], "phai": d["phai"], "vi_tri": vi_tri(d), "trang_in": trang_in(d),
                          "noi_dung": d["noi_dung"], "khoa_tra": d["khoa_tra"], "kiem_khoa": d["kiem_khoa"],
                          "do_tin": d["do_tin"], "ghi_chu": d["ghi_chu"], "trang_thai": "Nháp, chưa đối chiếu ảnh trang"})

    ap_duyet(dong, ds)
    for r in dong:
        for cot in ("noi_dung", "ghi_chu"):
            r[cot] = r[cot].replace("Long Phục Sơn Nhân", TEN_TAC_GIA_MP)
    thieu = sorted(set(ds) - set(di_dau))
    with (QT / "quy_tac_L0_L2.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(dong)
    with (QT / "bien_the.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ma", "ten", "gia_tri", "nguon", "trang_thai"])
        for m, t, g in BIEN_THE_KHUNG:
            w.writerow([m, t, g, "KHUNG_CHUAN_HOA_v1.md mục 3", "Trong khung"])
        for m, t, g, nhom in bt_moi:
            if m in BO_MA:
                continue
            t, g = DINH_NGHIA_MOI.get(m, (t, g))
            nguon = "; ".join(sorted({f"{r['sach']} {r['vi_tri']}" for r in dong if r["bien_the"] == m}))
            w.writerow([m, t, g, nguon or f"nhóm {nhom}", TRANG_THAI_MOI.get(m, "Đã duyệt 04/11/2026")])
        for m, t, g, nguon, *duyet in (BIEN_THE_L3 + BIEN_THE_L4 + BIEN_THE_L5 + BIEN_THE_CB + BIEN_THE_L3D
                                   + BIEN_THE_L4D + BIEN_THE_L3M + BIEN_THE_L5D + BIEN_THE_L2M + BIEN_THE_L5M):
            w.writerow([m, t, g, nguon, duyet[0] if duyet else "Đã duyệt 05/11/2026"])
    (GOC / "du-lieu-kiem-thu").mkdir(exist_ok=True)
    with (GOC / "du-lieu-kiem-thu" / "vi_du_tu_sach_nhap.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(vi_du[0]))
        w.writeheader()
        w.writerows(vi_du)
    with (NHAP / "loai.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["id", "nhom", "sach", "vi_tri", "noi_dung", "ly_do"])
        w.writeheader()
        w.writerows(loai)
    (NHAP / "doi_soat.json").write_text(json.dumps({"di_dau": di_dau, "thieu": thieu}, ensure_ascii=False, indent=0), encoding="utf-8")

    dem = {}
    for v, _ in di_dau.values():
        dem[v] = dem.get(v, 0) + 1
    print(f"Nháp vào: {len(ds)} (API {sum(i.startswith('N') for i in ds)}, bảng cũ {sum(i.startswith('E') for i in ds)})")
    print(f"Bảng chính: {len(dong)} dòng · nguồn chính {dem.get('chinh', 0)} · nguồn phụ {dem.get('phu', 0)} · "
          f"ví dụ {dem.get('vi-du', 0)} · loại {dem.get('loai', 0)} · chưa gán {len(thieu)}")
    print(f"Biến thể mới: {len(bt_moi)} từ bản gom, bỏ/gộp {len(BO_MA)}, còn {len(bt_moi) - len(BO_MA)} (đã duyệt 04/11)")
    if thieu:
        print("  Chưa gán:", " ".join(thieu))
    return 1 if thieu else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

"""Lập bảng quy tắc L5 (dụng thần, chủ–khách, ứng kỳ, giải cứu) Phi Bàn theo Kỳ Môn Chỉ Quy → quy-tac/quy_tac_L5.csv.

Đợt L5a (kế hoạch KE_HOACH_L5_PHI_BAN.md mục 5, anh Dũng duyệt 05/11/2026). Đã xem ảnh trang 05/11/2026: tr.pdf 20,
22, 26–31, 46, 47, 49, 50, 54, 57–67, 70, 72–75, 196, 220.
- Dòng QU, CK, UK, GC trích tay ở script này.
- Dòng DT (13 mục, mỗi câu một dòng) lấy từ bảng MUC của gói kmdg/l5_dung_than — một nguồn duy nhất cho mã và bảng;
  khóa OCR, trang, lời (chữ theo ảnh) ghi ở đó. kiem_quy_tac.py kiểm khóa có liền ở đúng trang.
Khóa tra lấy theo chữ OCR; chữ đúng theo ảnh ghi ở cột nội dung, ghi chú. Trang in CQ = tr.pdf − 15.

    python lap_bang_quy_tac_l5.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lap_bang_quy_tac import COT  # noqa: E402

from kmdg.l5_dung_than import MUC, ngay_anh  # noqa: E402
from kmdg.l5_khac_ung_34 import BANG_34, DONG_LC_34, NGAY_ANH_34, PHEP as PHEP_34  # noqa: E402
from kmdg.l5_loai_than_35 import BANG_35, DONG_LC_35, NGAY_ANH_35, PHEP_35  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh 05/11/2026"
CHT = "Chưa đủ chữ để lập trình: mã báo ChuaHoTro, không đoán"


def dong(ma, chu_de, chu_de_nho, noi_dung, trang, khoa, trang_thai=ANH, ghi_chu="", nguon_phu="", bien_the="",
         gia_tri_bien_the="", sach="CQ", phai="Phi Bàn", ngay="05/11/2026"):
    p = [int(x) for x in str(trang).replace("–", "-").split("-")]
    return {"ma": ma, "tang": "L5", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": phai, "noi_dung": noi_dung,
            "sach": sach, "vi_tri": "tr.pdf " + "–".join(map(str, p)), "trang_in": "–".join(str(x - 15) for x in p),
            "khoa_tra": khoa, "bien_the": bien_the, "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu,
            "trang_thai": trang_thai, "ghi_chu": ghi_chu, "nhap_goc": f"trích tay {ngay}"}


QU = "L5 quy ước chung"
A9 = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh 09/11/2026"
CK = "L5 chủ–khách"
UK = "L5 ứng kỳ"
GC = "L5 giải cứu"
DT = "L5 dụng thần theo việc (quyển 6–13)"
DT32 = "L5 武侯玄机赋 và loại thần (quyển 32–35)"  # L5c (KE_HOACH_L5C_PHI_BAN.md mục 4)

DONG = [
    # ---- Quy ước chung (kế hoạch mục 2a) ----
    dong("L5-QU-01", QU, "Lạc cung của một can",
         "'落宫' của một can là cung có can đó. Câu nói rõ lớp thì chỉ xét lớp đó; không nói lớp (can X, can trụ "
         "岁/月/日/时干, 年命日干 người hỏi) thì lấy lớp thiên (thiên bàn), như sao, môn, thần (QU-02). 「X加Y」 vẫn theo "
         "L4-QU-01 (thiên / ám trên địa); 「tam kỳ ở cung」 xét cả ba lớp.", 50, "天盘时干加地盘水",
         trang_thai="Có vị trí (khóa khớp máy); đã đối chiếu ảnh 08/11/2026",
         ghi_chu="Sửa L-2 theo PA1 thiên bàn (anh Dũng duyệt 08/11/2026). Căn cứ: chú ③ tr.pdf 50 [in 35] (mục 占干谒 "
                 "「时干宫」) 「天盘时干加地盘水为坎之类」 = cung của thiên 时干; ví dụ 15 tr.pdf 260 [in 245] "
                 "「又嫌年命日干庚同死门飞入离宫」: tác giả so cung bằng thiên 庚 ở 离 (ám 庚 ở 震, địa 庚 ở 兑 không dùng). "
                 "CQ không có câu quy tắc chung; chứng cứ phía địa (tr.pdf 28 「时干在九宫离上」, ví dụ 10 tr.pdf 255) và "
                 "số đo ở bao-cao/PHUONG_AN_L2_2026-11-08.md. Trước 08/11/2026: xét cả thiên, địa, ám (làm câu ngược "
                 "nghĩa cùng áp, L-2).",
         nguon_phu="CQ tr.pdf 260 [in 245] 「庚同死门飞入离宫」", ngay="05/11/2026; sửa 08/11/2026"),
    dong("L5-QU-02", QU, "Sao, môn, thần",
         "Sao, môn, thần lấy cung trên thiên bàn; câu ghi 「地盘X」 thì lấy địa bàn. Riêng 六合, 太阴 khi tìm người lạc: "
         "dương độn thiên bàn, âm độn địa bàn (sách ghi rõ).", 72, "阳遁看天盘六合落宫",
         nguon_phu="CQ tr.pdf 62 [in 47] 「阳遁于天盘太阴所在之方」"),
    dong("L5-QU-03", QU, "Sinh khắc cung",
         "'X宫生/克Y宫' so ngũ hành hai cung (HANH_CUNG); câu không ghi 宫 cũng so cung. Câu so hai sao (天芮克天盘之星) "
         "so hành hai sao. Yếu tố có nhiều vị trí: đúng nếu một cặp thỏa. 「天盘之星 – 地盘之星」 trong một cung: so hành "
         "sao thiên bàn với hành cung (địa bàn sao Phi Bàn là sao gốc, cùng hành với cung).", 50, "如天休加震为木宫",
         ghi_chu="Chú ② ③ tr.pdf 50: hành cung của yếu tố. Phần 天盘–地盘 trong một cung dùng ở L5b quyển 6 (访人, 人来访, "
                 "访友), theo kế hoạch mục 2a (anh Dũng duyệt)."),
    dong("L5-QU-04", QU, "同宫, 冲, 冲克",
         "同宫 = cùng cung; 冲 = cung đối xung; 「冲克」 tách thành 2 điều kiện (xung, khắc), ghi rõ điều nào đúng.",
         50, "落宫来冲克日干之宫者", ghi_chu="Tôi tự chọn: sách không định nghĩa 冲克 (anh Dũng duyệt cùng kế hoạch)."),
    dong("L5-QU-05", QU, "Nội / ngoại",
         "Dương độn 坎艮震巽 nội, 离坤兑乾 ngoại; âm độn ngược lại. Trung 5: sách không xếp, không nội không ngoại.",
         50, "自离至乾为外阴遁反此",
         nguon_phu="CQ tr.pdf 46 [in 31] 「为内离坤兑乾四宫」 | CQ tr.pdf 54 [in 39] 「阴遁以离坤兑乾」 | "
                   "CQ tr.pdf 63 [in 48] 「夏至后反此」",
         ghi_chu="OCR in 翼 thay 巽. Tác giả gọi Trung 5 「半阴半阳之宫」 (vd 17), 「阴阳分寄宫」 (vd 8)."),
    dong("L5-QU-06", QU, "得奇, 吉门, 吉格",
         "得奇 = cung có 乙丙丁 (mọi lớp); 吉门 = 开休生 (L4-QU-05), mục 走失 sách kê 「开休生杜四门」; 吉格/凶格 = cách L4 "
         "cát/hung ở cung, kèm hiệu lực; 奇门吉格 = đủ cả ba. 吉格 không tính cách cát mà sách nói mất tác dụng: mọi cách cát "
         "ở cung có 门宫迫制 (L4-HC-25) hoặc 三奇入墓 (L4-HC-20); cửu độn, ngũ giả thiếu hiệu lực 墓刑迫; 门宫和义 không gặp "
         "cát môn. Cách cát thiếu hiệu lực 「合(得)吉门」 khác vẫn tính.", 61, "又乘开休生杜四门",
         trang_thai="Có vị trí (khóa khớp máy); đã đối chiếu ảnh 05/11/2026; phần 吉格 sửa 08/11/2026, đã đối chiếu "
                    "ảnh 08/11/2026 (tr.pdf 33, 36, 39–40)",
         nguon_phu="CQ tr.pdf 40 [in 25] 「吉门吉宫迫制则吉事不吉」 | CQ tr.pdf 33 [in 18] 「惟忌奇墓刑迫」 | "
                   "CQ tr.pdf 36 [in 21] 「遇吉门吉格万事皆宜」 | CQ tr.pdf 257 [in 242] 「得癸加戊为天地合吉」",
         ghi_chu="Phần 吉格 sửa L-2b 08/11/2026 (anh Dũng duyệt nhóm 2a, bao-cao/PHUONG_AN_L2b_2026-11-08.md; mã: "
                 "l5_quan_he.cach_cat_tinh). Căn cứ: tr.pdf 40 门宫迫制 「吉门吉宫迫制，则吉事不吉」; tr.pdf 39–40 三奇入墓 "
                 "「凡百事，吉者不吉」; tr.pdf 33 「以上九遁…惟忌奇墓刑迫」, 五假 「忌迫墓」; tr.pdf 36 门宫和义 「遇吉门吉格，"
                 "万事皆宜」. Giữ cách cát thiếu 「合(得)吉门」: tác giả gọi 「天地合，吉」 ở cung Thương môn (ví dụ 12, tr.pdf "
                 "257), Kinh môn (ví dụ 4, tr.pdf 249), 「升殿得禄」 ở cung Tử môn (ví dụ 18, tr.pdf 263). Trước 08/11/2026: "
                 "mọi cách cát L4 ở cung. Ảnh 08/11/2026 (L5c lượt 0): 4 câu nguồn phụ đúng chữ; câu 三奇入墓 vắt "
                 "tr.pdf 39–40 「凡百事，吉者不吉，凶者不凶，无功之象」.", ngay="05/11/2026; sửa 08/11/2026"),
    dong("L5-QU-07", QU, "Trạng thái lấy từ L3",
         "旺相/休囚废 (vượng suy của chính yếu tố), 空亡, 入墓, 返吟/伏吟, 击刑 lấy từ L3. 「绝」, 「没」, 「死」 (khí): CQ "
         "chưa có bảng → không xét, chỉ xét phần có bảng.", 49, "再入空亡墓废"),
    dong("L5-QU-08", QU, "Trụ; 时支宫 = cung Trực Sử",
         "岁干/太岁 = can năm; 月干 = can tháng; 日干, 时干. 「时支宫」 = cung Trực Sử.", 26, "以本时支加临八门为值使",
         ghi_chu="Tác giả 3 lần coi chi giờ là Trực Sử (vd 10, 12, 14).",
         nguon_phu="CQ tr.pdf 255 [in 240] 「乙为时支为值使」 | CQ tr.pdf 257 [in 242] 「应午值使也」 | "
                   "CQ tr.pdf 259 [in 244] 「又巳为值使故也」"),
    dong("L5-QU-09", QU, "「天乙」 — V29",
         "(a) Trực Sử (mặc định; mục có chú gần thì theo chú); (b) thiên can giờ; (c) sao dưới Trực Phù; (d) Trực Phù.",
         59, "天乙即值使也",
         ghi_chu="Bốn chú không có chữ 「点校者注」 (tr.pdf 57 ①, 59 ① ③, 65 ①); ở trang khác người hiệu đính ghi rõ "
                 "「点校者注」 (tr.pdf 30, 60), tr.pdf 46 ① ghi 「原注云」. Bản 1893 trên 殆知阁 chỉ có quyển 1–5, 35–38 → "
                 "chưa đối chiếu được (05/11/2026). Chú tr.pdf 57 ① 「即值使，俱仿此」 thêm căn cứ cho (a).",
         nguon_phu="CQ tr.pdf 57 [in 42] 「即值使俱仿此」 | CQ tr.pdf 65 [in 50] 「此天乙乃时千也」 | "
                   "CQ tr.pdf 57 [in 42] 「值符下临之星为天乙」 | CQ tr.pdf 22 [in 7] 「天乙之神所在宫」",
         bien_the="V29", gia_tri_bien_the="a; b; c; d"),
    dong("L5-QU-10", QU, "「年命日干」 của người hỏi — V30",
         "(a) can năm sinh, ngày sinh người hỏi, nhập vào; không nhập thì dùng (b), ghi 'thay thế'. (b) can ngày lập bàn.",
         59, "八字内之日干", nguon_phu="CQ tr.pdf 258 [in 243] 「本命日干辛」 | CQ tr.pdf 261 [in 246] 「辛日干为士子」",
         bien_the="V30", gia_tri_bien_the="a; b"),
    dong("L5-QU-11", QU, "甲子戊…, 六庚, 六丁; hướng",
         "「甲子戊」, 「甲午辛」… là vị trí của nghi đó. 六庚, 六丁 là can 庚, 丁. Mục nói 「六庚之地盘」 hay 「上带六庚」 "
         "thì 六庚 lấy thiên bàn. 「所往之方」, 「来人所来之方」, 「所见之方」 = cung hướng người dùng nhập (yếu tố 'huong'); "
         "không nhập thì câu cần hướng không xét được.", 50, "以天盘甲子戊主之",
         nguon_phu="CQ tr.pdf 46 [in 31] 「总以六庚之地盘年」 | CQ tr.pdf 47 [in 32] 「天柱为值符上带六庚」 | "
                   "CQ tr.pdf 50 [in 35] 「以天盘所往之方为我」 | CQ tr.pdf 51 [in 36] 「以来人所来之方天盘之星为来人」",
         ghi_chu="Phần hướng thêm ở L5b quyển 6 (06/11/2026)."),
    dong("L5-QU-12", QU, "Kết quả L5",
         "Danh sách câu luận của sách áp được: vai → cung, từng điều kiện (đủ/thiếu/không xét được, bằng chứng), lời đoán "
         "nguyên văn, nguồn. Không cộng điểm, không kết luận tổng. Chỗ sách không đủ chữ báo ChuaHoTro.", 69,
         "再以何干何神何格推之", ghi_chu="Anh Dũng duyệt 05/11/2026 (kế hoạch mục 7a câu 2)."),
    dong("L5-QU-13", QU, "伏吟/返吟 không kèm yếu tố",
         "Câu chỉ ghi 伏吟, 返吟 (không nói của yếu tố nào) lấy phục/phản ngâm cả bàn (L3-PP-01/02, L4-HC-23/24). Phi Bàn "
         "V17 (a) không có phản ngâm cả bàn.", 46, "伏吟空回", ghi_chu="Tôi tự chọn (đợt L5a)."),
    dong("L5-QU-14", QU, "四维长生 (yếu tố 'tu_duy')",
         "Cung tứ duy là chỗ trường sinh của hành can: 木 → 乾6, 火 → 艮8, 金 → 巽4, 水 → 坤2, 土 → 坤2. Can lấy thẳng can "
         "của trụ (甲 là Mộc). Dùng ở 占出外预定归期 (ngày về, UK-08) và 占出外不知家中安否.", 54, "此四大长生之根也",
         nguon_phu="CQ tr.pdf 74 [in 59] 「乘冲辅藏西北楼阁之处」 | CQ tr.pdf 74 [in 59] 「乘英星藏东北炉冶之处」 | "
                   "CQ tr.pdf 74 [in 59] 「或东南窑灶之处」 | CQ tr.pdf 74 [in 59] 「水长生坤申」 | "
                   "CQ tr.pdf 74 [in 59] 「土亦长生坤」",
         trang_thai=ANH.replace("05/11", "06/11"), ngay="06/11/2026",
         ghi_chu="tr.pdf 54 chỉ nêu 甲乙 → 乾. Các hành khác lấy từ tr.pdf 74 占物盗去藏于何方 (「以盗长生之处，便为藏物之所」: "
                 "蓬 Thủy → 西南, 芮禽任 Thổ → 西南, 冲辅 Mộc → 西北, 英 Hỏa → 东北, 柱心 Kim → 东南) và chú ① ② cùng trang "
                 "「水长生坤申」, 「土亦长生坤申」 (OCR 坤电). Phép này theo hành (乙 cũng → 乾), khác bảng trường sinh âm can "
                 "tr.pdf 199 「乙阴木长生在午」 dùng cho tam kỳ nhập mộ."),
    dong("L5-QU-15", QU, "Câu thắng khi hai câu ngược nghĩa cùng áp",
         "Trong một mục, câu loại trừ đứng sau (「若…者不得」, không vong), câu chủ (「总以…主之」), câu tổng kết (「大抵…」), "
         "câu kỵ (「忌」), bậc nặng nhất đứng cuối thắng câu ngược nghĩa với nó. Câu thua chuyển sang không áp, điều kiện "
         "thiếu 「không bị câu X loại trừ」, bằng chứng = lý do kèm trang. Danh sách cặp: trường `uu_tien` của mục (14 cặp).",
         52, "落空亡者终不得馆", trang_thai="Có vị trí (khóa khớp máy); đã đối chiếu ảnh 08/11/2026 (tr.pdf 52, 55, 62, 75)", ngay="08/11/2026",
         nguon_phu="CQ tr.pdf 62 [in 47] 「总以康格主之」 | CQ tr.pdf 55 [in 40] 「大抵看生门所落宫」 | "
                   "CQ tr.pdf 75 [in 60] 「若有庚格空亡者不得」",
         ghi_chu="L-2b, anh Dũng duyệt 08/11/2026 (bao-cao/PHUONG_AN_L2b_2026-11-08.md nhóm 3, 4, 5). CQ không có câu quy "
                 "tắc chung; đọc theo chữ nối trong từng mục. 「终」 (rốt cuộc) ở 占幕馆 tr.pdf 52, 占书馆 cho thấy không vong "
                 "đứng sau thắng các câu được trước nó. Phản chứng: 占走失人不知何方 tr.pdf 73 「落空亡、四墓之宫，难寻。逢格易寻」 "
                 "— câu 格 đứng sau, nên chỉ khai cặp theo từng mục, không đặt luật 「không vong luôn thắng」. Khóa phụ OCR "
                 "「康格」 = ảnh 庚格."),
    dong("L5-QU-16", QU, "Lời kết hợp khi tốt xấu lẫn lộn",
         "Hai câu ngược nghĩa cùng áp mà sách không nói câu nào thắng (một cung có cả cách cát lẫn cách hung; hai phần của "
         "một vai cho kết quả trái nhau): giữ cả hai câu, thêm lời kết hợp kèm trang vào cảnh báo: được nhưng không trọn, "
         "hoặc trước tốt sau xấu. Danh sách cặp: trường `ket_hop` của mục (6 cặp).", 55, "一有不吉所求仅半",
         trang_thai="Có vị trí (khóa khớp máy); đã đối chiếu ảnh 08/11/2026 (tr.pdf 55, 259)", ngay="08/11/2026",
         nguon_phu="CQ tr.pdf 259 [in 244] 「但恐终难全吉耳」",
         ghi_chu="L-2b, anh Dũng duyệt 08/11/2026 (nhóm 2b, 7). Căn cứ: 占求财谋望 tr.pdf 55 「吉格吉星，所求如意。一有不吉，所求"
                 "仅半」; ví dụ 14 tr.pdf 259 (đầu đề ảnh 「十四」; trước 08/11/2026 ghi nhầm ví dụ 13) 「本年应平安无恙，但恐终难全吉耳」; ví dụ 15 tr.pdf 260 (bệnh giảm rồi mất). Ngược "
                 "lại, ví dụ 11 tr.pdf 256 (hung thành sự) và 占何怪 tr.pdf 67, 占宿店 tr.pdf 75 (cát cứu hung) cho thấy sách "
                 "không có một chiều thắng chung."),

    # ---- L5c quyển 33 (lượt 2, anh Dũng duyệt 09/11/2026, ô tích; bao-cao/PHAN_LOAI_L5C_Q33_2026-11-09.md) ----
    dong("L5-QU-17", QU, "阴神 (âm thần)",
         "8 tướng 阴神: đặt 值符 ở cung Trực Sử rồi xếp như 阳将 V31 (a) (vòng 8 cung 坎艮震巽离坤兑乾, dương thuận âm ngược, "
         "Trực Sử ở 5 gửi 2). Chỉ định nghĩa với V31 (a); V31 (b) → câu cần 阴神 không xét được.", 201,
         "以八将值符加于天上值使之宫而行", trang_thai=A9, ngay="09/11/2026",
         nguon_phu="CQ tr.pdf 200 [in 185] 「阴神八将起于使」",
         ghi_chu="Anh Dũng duyệt 09/11/2026. Đo: 阴神 ở chính cung Trực Sử luôn là 值符 (960 bàn) hoặc không có (120 bàn) → "
                 "phải xét 阴神 ở 本宫 (L5-QU-20). Chiều âm độn, gửi 5 → 2: như 阳将 (tôi suy ra)."),
    dong("L5-QU-18", QU, "余气 (dư khí) của môn",
         "Môn thiên bàn theo 5 mùa (寅卯 Mộc, 巳午 Hỏa, 申酉 Kim, 亥子 Thủy, 辰戌丑未 Thổ): cùng hành 旺, môn sinh mùa 相, môn khắc "
         "mùa 休, mùa khắc môn 囚, mùa sinh môn 废. 「居旺地 / 居囚地」: so hành môn với hành cung cùng cách. Bảng riêng, chỉ dùng "
         "cho câu quyển 33; vượng suy L3 (L3-VS-01, tr.pdf 222) giữ nguyên.", 201, "当时者为旺我生者为相", trang_thai=A9,
         ngay="09/11/2026", ghi_chu="Anh Dũng duyệt 09/11/2026. Khác L3-VS-01 ở 99 / 108 ô môn × tháng (49 ô khác ở mức "
         "旺相 hay không). Ví dụ của sách: 休门 旺 亥子, 相 寅卯, 休 巳午, 囚 辰戌丑未, 废 申酉."),
    dong("L5-QU-19", QU, "Tướng cát / hung cho 翻变",
         "Cát: 值符, 太阴, 六合, 九天. Hung: 白虎, 腾蛇, 玄武. 九地: sách không xếp → câu không xét được.", 200,
         "合阴神上之九天", trang_thai=A9, ngay="09/11/2026",
         nguon_phu="CQ tr.pdf 198 [in 183] 「值符为贵神」 | CQ tr.pdf 248 [in 233] 「坐太阴吉神」 | CQ tr.pdf 255 [in 240] "
                   "「又白虎凶神坐地」 | CQ tr.pdf 207 [in 192] 「騰蛇白虎加之」 | CQ tr.pdf 199 [in 184] 「若遇玄武」",
         ghi_chu="Anh Dũng duyệt 09/11/2026 (sách không có bảng; xếp theo chữ sách). 六合: 「其次喜六合来临」 tr.pdf 200."),
    dong("L5-QU-20", QU, "本宫 và câu cách quyển 33",
         "「本宫」 = cung hướng người dùng nhập (QU-11); không nhập → câu không xét được. Câu cách của phú: cả bàn (có cách ở một "
         "cung bất kỳ, hoặc cách cả bàn như 五不遇时), bằng chứng ghi cung. 玄武, 九天 trong phú = tướng 阳将 (V31).", 200,
         "凡做事行兵出行之本宫", trang_thai=A9, ngay="09/11/2026",
         nguon_phu="CQ tr.pdf 196 [in 181] 「如占此时有此格」",
         ghi_chu="Anh Dũng duyệt 09/11/2026 phần 本宫 (đo: lấy cung Trực Sử thì 阴神 ở đó luôn là 值符). Câu cách cả bàn, 玄武 / 九天 "
                 "= 阳将: tôi tự chọn (8 tướng của bài phú, như quyển 32)."),

    # ---- Chủ–khách (mục 2b) ----
    dong("L5-CK-01", CK, "Định chủ/khách theo việc",
         "Xuất binh: ta khách. 选将求贤, 招兵买马, 干谒访友: ta khách. Người đến cầu ta: ta chủ. 国事, 家宅, 官讼, 婚姻, 行人, "
         "失脱… (tr.pdf 27) và 上梁, 安葬, 赴任, 远行, 商贾… (tr.pdf 29): địa bàn chủ, thiên bàn khách. Máy gợi ý; người "
         "dùng chọn phía ta.", 27, "是我为客他为主",
         nguon_phu="CQ tr.pdf 26 [in 11] 「如出兵动众以我为客」 | CQ tr.pdf 29 [in 14] 「只宜地盘为主」",
         ghi_chu="Anh Dũng duyệt 05/11/2026 (kế hoạch mục 7a câu 3, mục 8)."),
    dong("L5-CK-02", CK, "Thiên – địa sinh khắc (việc thường)",
         "客生主 称意美满，进益多端; 主生客 耗散迟延，凡事后吉; 主客比和 行藏皆遂; 主克客 半实半虚…惟战则得胜，求名得就; "
         "客克主 战败无成，求吉招凶 / 事招惊恐，灾祸刑伤.", 27, "如客生主为称意美满",
         nguon_phu="CQ tr.pdf 30 [in 15] 「惟战则得胜求名得就」"),
    dong("L5-CK-02B", CK, "Thiên – địa sinh khắc (chiến, 总法天机前篇)",
         "天克地: 客来伤主，战利为客; 天生地: 战利为主; 地克天: 主伤其客…大胜; 地生天: 主生客…客兵大胜.", 27,
         "为客来伤主战利为客"),
    dong("L5-CK-03", CK, "Vượng suy làm đổi kết quả",
         "Bên khắc suy, bên bị khắc vượng → 客反招其咎; bên khắc vượng, bên bị khắc suy → 其凶尤甚; chủ suy bị khắc → 大利为客; "
         "chủ suy được sinh → 交我旺之日时，自大吉; 「天盘与地盘同论」.", 30, "客反招其咎也",
         nguon_phu="CQ tr.pdf 27 [in 12] 「若金旺木衰其凶尤甚」"),
    dong("L5-CK-04", CK, "Môn–cung × kỳ nghi thiên–địa",
         "5 thế môn/cung (比和; 门生宫 客生主; 门克宫 客伤主; 宫克门 主强客弱; 宫生门 客强主弱) × 5 quan hệ kỳ nghi trên/dưới: "
         "25 ô, ô sách không nói ghi rõ. Ô 宫克门×地克天 sách in hai lời.", 29, "凡八门生宫为客生主"),
    dong("L5-CK-04B", CK, "Quyển 36: 以本宫为主，星门为客",
         "宫生星门利客，星门生宫利主，宫克星门利主，星门克宫利客，两相比和主客势均，一克一生主客互伤.", 220,
         "以本宫为主星门为客", ghi_chu="Cùng chiều với CK-04 (门生宫 = 客生主 lợi chủ)."),
    dong("L5-CK-05", CK, "Hung cách tùy vai",
         "「龙逃凶格，为主者不害」 (tác giả dẫn 《经》, vd 12); chữ chủ–khách trong lời giải cách: 交泰 主客皆吉, 天运昌气 "
         "主客皆利, 白虎猖狂 主客皆伤, 飞干格 战则主客皆伤, 伏干格 主客两伤.", 257, "龙逃凶格为主者不害",
         nguon_phu="CQ tr.pdf 36 [in 21] 「主客皆吉」 | CQ tr.pdf 37 [in 22] 「主客皆伤」 | CQ tr.pdf 38 [in 23] 「主客两伤」 | "
                   "CQ tr.pdf 195 [in 180] 「客兵不利亦不宜先出兵」",
         ghi_chu="Quyển 33 (L5c lượt 2): 龙逃 「客兵不利」 cùng chiều; 白虎猖狂 「客兵利…不利为主」 (tr.pdf 195) khác 「主客皆伤」 "
                 "(tr.pdf 37): giữ cả hai, lời quyển 33 ở mục DT-VC."),
    dong("L5-CK-06", CK, "Chiến sự (quyển 6)",
         "占胜败, 占贼来去: lập thành các dòng DT-SB, DT-ZL.", 47, "以值符所落之宫为主"),
    dong("L5-CK-07", CK, "Giờ dương / giờ âm",
         "Giờ 甲–戊 dương: 阳时利为客，宜先动，用上强; giờ 己–癸 âm: 阴时利为主，宜后应，用下强.", 196, "阳时利为客",
         nguon_phu="CQ tr.pdf 196 [in 181] 「甲乙丙丁戊为阳时」"),
    dong("L5-CK-08", CK, "Cặp Trực Phù – Trực Sử: gợi ý Phù = ta",
         "Gợi ý Phù = ta (「我军值符是六庚」, 「若值符不利，断不得妄动」); vẫn hiện quan hệ hai cung cả hai chiều. vd 2 tác giả "
         "coi Phù là khách (giặc), Sử là ta: chứng cứ ngược.", 196, "我军值符是六庚",
         nguon_phu="CQ tr.pdf 247 [in 232] 「值符泊中客也」 | CQ tr.pdf 270 [in 255] 「值符泊中主也」",
         ghi_chu="Anh Dũng duyệt 05/11/2026 (kế hoạch mục 7a câu 3). GC-03-b (anh chốt 16/11/2026): ở mục không tự định "
                 "chủ–khách, vai_ta là phía ta (主 / 客, Tĩnh / chịu tác động = Chủ); ký hiệu của ta chọn riêng bằng "
                 "ky_hieu_ta (值符 / 值使), mặc định Phù theo gợi ý này. vd 25 ta = Phù = chủ, vd 2 ta = Sử = chủ."),

    # ---- Ứng kỳ (mục 2d) ----
    dong("L5-UK-01", UK, "庚格",
         "Ngày dương lấy can địa bàn dưới thiên 庚, ngày âm lấy can thiên bàn trên địa 庚. 年格年来…不格不来. 不格: 乙庚 hợp, "
         "庚 nhập mộ, 庚 lâm không. 庚加乙 vẫn ra mốc, gắn cờ. 庚 nhập mộ: L3 chưa có bảng → không xét.", 54,
         "阳日以庚下临之干主之",
         nguon_phu="CQ tr.pdf 74 [in 59] 「再以庚格为获盗之期」 | CQ tr.pdf 62 [in 47] 「总以康格主之」 | "
                   "CQ tr.pdf 61 [in 46] 「再看六庚作年格」",
         ghi_chu="「年格年来…」 đọc là 'ứng vào giờ/ngày… mang can đó' (tôi tự chọn, duyệt cùng kế hoạch). vd 22 tác giả "
                 "dùng 庚加乙 (anh Dũng duyệt 05/11/2026: vẫn ra mốc, gắn cờ)."),
    dong("L5-UK-02", UK, "Can ở cung Trực Sử",
         "(a) can địa bàn ở cung Trực Sử (Lưu Kim Lượng tóm tắt, lớp hiệu đính); (b) can thiên bàn ở cung Trực Sử (tác giả vd 21).",
         246, "也看值使下所临之干或支", nguon_phu="CQ tr.pdf 266 [in 251] 「天辛正秉令决辛亥时必生」",
         trang_thai=ANH + "; lớp hiệu đính và lớp tác giả"),
    dong("L5-UK-03", UK, "Chi giờ = Trực Sử", "Chi giờ (QU-08) → giờ/ngày/tháng có chi đó.", 26,
         "以本时支加临八门为值使", nguon_phu="CQ tr.pdf 257 [in 242] 「应午值使也」 | CQ tr.pdf 259 [in 244] 「又巳为值使故也」"),
    dong("L5-UK-04", UK, "Can ở cung dụng thần", "Can thiên, địa ở cung của dụng thần → giờ/ngày… có can đó.", 258,
         "丁奇应丁日时也", trang_thai=ANH + "; lớp tác giả"),
    dong("L5-UK-05", UK, "Can → nghi tuần Giáp", "戊→甲子, 己→甲戌, 庚→甲申, 辛→甲午, 壬→甲辰, 癸→甲寅.", 257,
         "应甲午者遁在开门辛仪也", trang_thai=ANH + "; lớp tác giả"),
    dong("L5-UK-06", UK, "Can → lộc", "日禄方: 甲寅 乙卯 丙戊巳 丁己午 庚申 辛酉 壬亥 癸子.", 20, "辛在酉",
         nguon_phu="CQ tr.pdf 256 [in 241] 「其应酉日时者以值使在辛」",
         ghi_chu="Tác giả vd 11 không viết chữ 禄; cách nối 辛 → 酉 là tôi suy ra từ bảng của sách."),
    dong("L5-UK-07", UK, "Can hợp", "甲己, 乙庚, 丙辛, 丁壬, 戊癸 (干支合化). Can + chi cùng âm dương ghép thành can chi.", 20,
         "丁壬化木", nguon_phu="CQ tr.pdf 259 [in 244] 「命以天壬与丁合化」"),
    dong("L5-UK-08", UK, "Luật riêng từng mục",
         "Đợt L5a: 占贼来去 「总以六庚之地盘年、月、日、时，为去来之期」 (mốc = can địa bàn dưới thiên 庚). L5b quyển 7 "
         "(06/11/2026): 占出外预定归期 「看出门之日系何干，即看四维是何干长生之日，以本宫地盘之干即回家之日」 (mốc = địa can ở "
         "cung tứ duy trường sinh của can ngày, QU-14; chỉ tầng ngày; 「出门之日」 = ngày lập bàn, tôi tự chọn). L5b quyển 9 "
         "(06/11/2026): 占病愈 「克天芮落宫之干支者为愈期」 (mốc = hai can của hành khắc thiên / địa can ở cung 天芮, mọi tầng; "
         "chỉ lập can) và 占病 「以天芮废、没之日为愈期」 (mốc = chi ngày mà 天芮 ở 废 theo bảng vượng suy sao V27, tầng ngày; "
         "áp bảng theo chi tháng vào chi ngày: anh Dũng duyệt 06/11/2026; 没 chưa có bảng). L5b quyển 10 (06/11/2026): 占囚禁 "
         "「甲午辛落宫下临地盘壬、癸者，为误入天牢，待冲破之日必出」 (mốc = chi của cung đối xung với cung giam, tức chi xung chi cung "
         "giam; QU-04, L0-LP-06; tầng ngày) và 占领批文迟速 chú ② 「又看六丁在何处，即以本日干支定其日期」 (mốc = chi của cung có 丁, "
         "L0-LP-06; tầng ngày, đếm từ ngày lập bàn); Trung 5 không có chi → không lập; hai cách đọc anh Dũng duyệt 06/11/2026. L5b quyển 12 (06/11/2026): 占雪 "
         "「各以落宫所得之干以定其期」, chú ① 「地盘宫中干」 (mốc = địa can ở cung 兑 7 / 乾 6 khi 天心 / 天柱 mang thiên 壬 hoặc 癸 đến "
         "đó; sách không nói tầng nên lập mọi tầng, tôi tự chọn). L5b quyển 13 (06/11/2026): tin tức 占走失骡马驴疋车船 「再看景门所乘之干，"
         "为得信之日」 và 占走失牛羊 「再看朱雀所带之干是何干，即何日有信」 (mốc = thiên can ở cung 景门 / 朱雀, tầng ngày, đếm từ ngày "
         "lập bàn; 朱雀 chỉ có ở dương độn; tôi tự chọn).", 46,
         "总以六庚之地盘年月日时为去来之期",
         nguon_phu="CQ tr.pdf 64 [in 49] 「待冲破之日必出」 | CQ tr.pdf 60 [in 45] 「克天芮落宫之干支者为愈期」 | "
                   "CQ tr.pdf 54 [in 39] 「以本宫地盘之干即回家之日」 | CQ tr.pdf 73 [in 58] 「即何日有信」 | "
                   "CQ tr.pdf 59 [in 44] 「废没之日为愈期」 | CQ tr.pdf 65 [in 50] 「又看六丁在何处即以本日干支定其日期」 | "
                   "CQ tr.pdf 70 [in 55] 「各以落宫所得之千以定其期」 | CQ tr.pdf 73 [in 58] 「看景门所乘之千为得信之日」"),
    dong("L5-UK-09", UK, "Đoán số", "Số cung → 1 / 10 / 100 (dặm…).", 72, "往正北方一里十里或百里",
         ghi_chu="Tác giả vd 10 (壬申 → 乙酉 = 14), vd 16, vd 17 (Trung 5 「半」)."),

    # ---- Giải cứu (mục 2e) ----
    dong("L5-GC-01", GC, "虎狂 gặp 丁, 景", "Cung 白虎猖狂 có 丁 (thiên/ám) và 景门 → được chế (ghi chú, không xóa cách).", 31,
         "虎狂位遇丁景制"),
    dong("L5-GC-02", GC, "龙逃 gặp 丁, 景", "Cung 青龙逃走 có 丁 và 景门 → được chế.", 31, "龙逃亦藉丁加景"),
    dong("L5-GC-03", GC, "龙逃 với vai chủ", "= CK-05: 「龙逃凶格，为主者不害」. Ghi theo người (anh Dũng chốt 15/11/2026): chỉ khi phía ta là 主, ở cung của vai chủ có 龙逃 kể cả cung chung với vai khách; phía ta là 客 thì không ghi (vd 12 「盛占上院谒见，客也。江自占补缺，主也」).", 257, "龙逃凶格为主者不害",
         trang_thai=ANH + "; lớp tác giả dẫn 《经》"),
    dong("L5-GC-04", GC, "Vượng suy làm mất khắc", "= CK-03.", 30, "客反招其咎也"),
    dong("L5-GC-05", GC, "Tránh nạn",
         "「若有三奇吉格落日干之宫者，可救」. Gắn vào mục 占避难 (DT-BN): cùng một cung của 日干 (V30) 得奇 và có 吉格 → ghi "
         "chú 「可救」 vào các câu không thoát / bị bắt đã áp (DT-BN-05, 06, 10, 11); không xóa câu.", 66,
         "若有三奇吉格落日干之宫者可救", trang_thai=ANH.replace("05/11", "06/11"),
         ghi_chu="Câu được giải: tôi tự chọn (sách đặt câu 可救 ở cuối mục). Lập trình ở L5b quyển 11."),
    dong("L5-GC-06", GC, "Giáng chức",
         "「若开杜二门，乘旺相相生之宫，或得三奇吉格，虽参不妨」. Gắn vào mục 占降调 (DT-JD): môn (开 văn quan, 杜 võ quan) "
         "ở cung vượng và cung–môn tương sinh, hoặc cung môn 得奇 và có 吉格 → ghi chú 「虽参不妨」 vào câu DT-JD-07, "
         "DT-JD-08 (câu 参) đã áp; không xóa câu.", 49, "虽参不妨", trang_thai=ANH.replace("05/11", "06/11"),
         ghi_chu="「乘旺相相生之宫」 = cung vượng và tương sinh với môn (tôi tự chọn). Lập trình ở L5b quyển 6."),
    dong("L5-GC-07", GC, "Ở trọ",
         "「如恶星克时干而时干遇三奇并诸吉格，虽有恶意，亦不敢害」. Gắn vào mục 占宿店吉凶 (DT-SU): cùng một cung của 时干 (cả ba "
         "lớp) có 恶星 (蓬, 英, 柱) khắc 时干 (hành sao với hành can), 得奇 và có 吉格 → ghi chú 「虽有恶意，亦不敢害」 vào câu DT-SU-01 "
         "(俱主恶人) đã áp; không xóa câu.", 75, "虽有恶意亦不敢害", trang_thai=ANH.replace("05/11", "06/11"),
         ghi_chu="Ảnh in 「遇三奇并」 (OCR rớt 三). Lập trình ở L5b quyển 13."),
    dong("L5-GC-08", GC, "Mộng",
         "「若落地盘入墓则无凶，吉」. Gắn vào mục 占梦吉凶 (DT-MM): môn hoặc thiên can (仪) ở cung 螣蛇 nhập mộ → ghi chú vào "
         "câu 凶 DT-MM-02 đã áp. DT-MM-02 ChuaHoTro (凶门 không định nghĩa) nên hiện chưa bao giờ hiện.", 67,
         "若落地盘入墓则无凶", trang_thai=ANH.replace("05/11", "06/11"),
         ghi_chu="「门仪」 nhập mộ: tôi tự chọn. BTDT §929 「若落地盘空亡、墓库者，则无吉凶」: theo CQ. Lập trình ở L5b quyển 11."),
    dong("L5-GC-09", GC, "Khắc chuyển thành sinh (tác giả vd 9)", "「虽天庚飞临，然生地壬水以生宫，气泄已尽」: chỉ ghi nhận.",
         254, "然生地壬水以生宫", trang_thai=ANH + "; lớp tác giả, không thành luật chung"),
]


def viet(d):
    """Điều kiện → chữ, thứ tự cố định (tập hợp in đã sắp) để md5 không đổi giữa các lần chạy."""
    if isinstance(d, (set, frozenset)):
        return "{" + "".join(map(str, sorted(d))) + "}"
    if isinstance(d, (list, tuple)):
        return "(" + ", ".join(viet(x) for x in d) + ")"
    return str(d)


CCN = "Có vị trí; đã đối chiếu ảnh {ngay}; một điều kiện cần bảng sách chưa có → câu không xét được (ChuaCoNguon)"
CCN_MOT = ("; một phần của một điều kiện (vế 「hoặc」) cần bảng sách chưa có (ChuaCoNguon): vế đó không xét được, "
           "các vế khác vẫn xét")


def _ccn_long(d):
    """Lý do ChuaCoNguon nằm trong điều kiện ghép (hoac, khong_co, va, ton_tai), theo thứ tự viết."""
    if isinstance(d, tuple) and d and d[0] == "chua_co_nguon":
        return [d[1]]
    if isinstance(d, (list, tuple)):
        return [x for e in d for x in _ccn_long(e)]
    return []


def dong_dt():
    ra = []
    for m in MUC.values():
        ngay = ngay_anh(m)
        anh = ANH.replace("05/11/2026", ngay)
        chu_de = DT32 if m.dot.startswith("L5c") else DT
        vai = "; ".join(f"{k} = {'/'.join(v) if isinstance(v, tuple) else v}" for k, v in m.vai.items()) or \
            "(sách không gán vai)"
        thay = "; ".join(f"việc {viec}: {k} = {y}" for viec, k, y in m.vai_theo_viec)
        gc = "; ".join(f"giải cứu {ma} (cung {v}): {viet(dk)} → ghi chú vào {', '.join(cg)}"
                       for ma, v, dk, cg, _ in m.giai_cuu)
        # V29 theo yếu tố (giá trị vai), không theo tên vai: 占放债 có vai tên 天乙 nhưng là 「值符下临之星」 (L5b quyển 8)
        gt = str(tuple(m.vai.values()) + tuple(y for _, _, y in m.vai_theo_viec))
        bt = [b for b, co in (("V29", "天乙" in gt), ("V30", "nguoi:" in gt), ("V31", "duong_tuong" in gt)) if co]
        ut = "; ".join(f"{a} thắng {b} ({ly})" for a, b, ly in m.uu_tien)
        kh = "; ".join(f"{a} và {b}" for a, b, _ in m.ket_hop)
        ra.append(dong(m.ma, chu_de, f"{m.ten} — vai", f"Vai: {vai}" + (f". Đổi vai: {thay}" if thay else "") +
                       (f". {gc}" if gc else "") + (f". Ưu tiên (L5-QU-15): {ut}" if ut else "") +
                       (f". Kết hợp (L5-QU-16): {kh}" if kh else ""), m.trang, m.khoa, anh,
                       ghi_chu="; ".join(filter(None, [m.ghi_chu, f"chú gần V29 = ({m.chu_v29})" if m.chu_v29 else ""])),
                       bien_the="; ".join(bt), ngay=ngay))
        for c in m.cau:
            ngay = ngay_anh(m, c)
            anh = ANH.replace("05/11/2026", ngay)
            cht = [d[1] for d in c.dk if d[0] == "chua_ho_tro"]
            ccn = [d[1] for d in c.dk if d[0] == "chua_co_nguon"]
            mot_phan = [x for d in c.dk if d[0] != "chua_co_nguon" for x in _ccn_long(d)]
            dk = "; ".join(viet(d) for d in c.dk if d[0] not in ("chua_ho_tro", "chua_co_nguon"))
            tt = CHT if cht else (CCN.format(ngay=ngay) if ccn else (anh + CCN_MOT if mot_phan else anh))
            ra.append(dong(c.ma, chu_de, m.ten, (f"Điều kiện: {dk}. " if dk else "") + f"Lời: 「{c.loi}」", c.trang, c.khoa,
                           tt, "; ".join(cht + ccn + [f"một phần ChuaCoNguon: {x}" for x in mot_phan] +
                                         ([c.ghi_chu] if c.ghi_chu else [])), ngay=ngay))
    return ra


TRA_34 = A9 + "; bảng tra theo yếu tố, không gắn vào bàn (anh Dũng duyệt 09/11/2026)"


def dong_34():
    """L5c lượt 3 (quyển 34, tr.pdf 202–210): bảng tra 推占克应 (L5-KV-…) và dòng ngoài phạm vi / loại / căn cứ (L5-LC-…),
    lấy từ kmdg/l5_khac_ung_34.py (nguồn duy nhất)."""
    ra = []
    for d in BANG_34:
        ten = PHEP_34[d.phep][0] if d.phep else "推占克应 (chung)"
        yt = "dòng chung của phép" if d.yeu_to in ((), ("*",)) else "/".join(d.yeu_to)
        ra.append(dong(d.ma, DT32, f"Quyển 34 · {ten}", f"Tra: {yt}. Phú: 「{d.phu}」. Lời giải: 「{d.chu}」", d.trang,
                       d.khoa, TRA_34, d.ghi_chu, ngay=NGAY_ANH_34))
    for d in DONG_LC_34:
        ra.append(dong(d.ma, DT32, f"Quyển 34 · {d.ten}", d.noi_dung, d.trang, d.khoa,
                       f"{d.trang_thai}; khóa khớp máy, đã đối chiếu ảnh {NGAY_ANH_34}", d.ghi_chu, d.nguon_phu,
                       ngay=NGAY_ANH_34))
    return ra


TRA_35 = A9 + "; bảng tra theo yếu tố, không gắn vào bàn"


def dong_35():
    """L5c lượt 4 (quyển 35, tr.pdf 211–219): bảng tra 主事 (L5-CS-…), 类神 (L5-LT-…) và dòng loại 演卦 (L5-LC-16…25), lấy từ
    kmdg/l5_loai_than_35.py (nguồn duy nhất). Câu 利主 / 利客, 有气 ở mục DT-ZK, DT-YQ (dong_dt)."""
    ra = []
    for d in BANG_35:
        nd = f"Tra: {d.yeu_to}. Lời: 「{d.chu}」"
        if d.nen:
            nd += f". Nên: {'、'.join(d.nen)}" + (f". Không nên: {'、'.join(d.khong_nen)}" if d.khong_nen else "")
        ra.append(dong(d.ma, DT32, f"Quyển 35 · {PHEP_35[d.phep][0]}", nd, d.trang, d.khoa, TRA_35, d.ghi_chu,
                       ngay=NGAY_ANH_35))
    for d in DONG_LC_35:
        ra.append(dong(d.ma, DT32, f"Quyển 35 · {d.ten}", d.noi_dung, d.trang, d.khoa,
                       f"{d.trang_thai}; khóa khớp máy, đã đối chiếu ảnh {NGAY_ANH_35}", d.ghi_chu, ngay=NGAY_ANH_35))
    return ra


SD = "L5 suy diễn: bảng tốt xấu"
A_SD = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh CQ tr.pdf 23, 30, 70, 201, 207, 214, 255, 259"


def dong_sd():
    """Dòng L5-SD-… (SD-1, 10/12/2026): bảng cửa / sao / thần tốt xấu CQ và nghĩa 吉神 / 凶神 / 吉星 / 凶星 / 凶门, sinh từ
    kmdg/bang_tot_xau.DONG_SD (nguồn duy nhất cho mã và bảng)."""
    from kmdg.bang_tot_xau import DONG_SD, NGAY_ANH_SD
    return [dong(x.ma, SD, x.ten, x.noi_dung, x.trang, x.khoa, f"{A_SD} ({NGAY_ANH_SD})", x.ghi_chu, x.nguon_phu,
                 ngay=NGAY_ANH_SD) for x in DONG_SD if x.he == "PB"]


def main():
    from lap_bang_quy_tac_l5_duong_ban import DONG_DB  # dòng L5D-… của Dương Bàn, nối sau các dòng Phi Bàn (12/11/2026)
    from lap_bang_quy_tac_l5_minh_phap import DONG_L5M  # dòng L5M-… của Minh Pháp, nối sau cùng (lượt L5a, 06/12/2026)
    ds = DONG + dong_dt() + dong_34() + dong_35() + dong_sd()
    with (GOC / "quy-tac" / "quy_tac_L5.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(ds + DONG_DB + DONG_L5M)
    n34, n35 = len(BANG_34) + len(DONG_LC_34), len(BANG_35) + len(DONG_LC_35)
    print(f"quy_tac_L5.csv: {len(ds)} dòng ({len(DONG)} QU/CK/UK/GC, {n34} KV/LC quyển 34, {n35} CS/LT/LC quyển 35, "
          f"{len(ds) - len(DONG) - n34 - n35 - len(dong_sd())} DT, {len(dong_sd())} SD) + {len(DONG_DB)} dòng Dương Bàn L5D + {len(DONG_L5M)} dòng Minh Pháp L5M")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

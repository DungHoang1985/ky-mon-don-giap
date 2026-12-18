"""Lập bảng quy tắc L3 (trạng thái) Phi Bàn theo Kỳ Môn Chỉ Quy → quy-tac/quy_tac_L3.csv.

Khác bảng L0–L2 (gom từ nháp API), các dòng L3 được trích tay trong phiên 05/11/2026 từ CQ.md và ảnh trang
(kế hoạch: KE_HOACH_L3_PHI_BAN.md, anh Dũng duyệt 05/11/2026). Cột như bảng L0–L2; khóa tra kiểm bằng
kiem_quy_tac.py. Trang in CQ = tr.pdf − 15.

    python lap_bang_quy_tac_l3.py
"""
import csv
import sys
from pathlib import Path

from lap_bang_quy_tac import COT

GOC = Path(__file__).resolve().parents[2]
ANH = "Có vị trí (khóa khớp máy); đã đối chiếu ảnh "
MAY = "Có vị trí (khóa khớp máy)"


def dong(ma, chu_de, chu_de_nho, noi_dung, sach, vi_tri, trang_in, khoa, trang_thai, ghi_chu="", nguon_phu="",
         bien_the="", gia_tri_bien_the="", phai="Phi Bàn"):
    return {"ma": ma, "tang": "L3", "chu_de": chu_de, "chu_de_nho": chu_de_nho, "phai": phai, "noi_dung": noi_dung,
            "sach": sach, "vi_tri": vi_tri, "trang_in": trang_in, "khoa_tra": khoa, "bien_the": bien_the,
            "gia_tri_bien_the": gia_tri_bien_the, "nguon_phu": nguon_phu, "trang_thai": trang_thai,
            "ghi_chu": ghi_chu, "nhap_goc": "trích tay 05/11/2026"}


NH = "L3 ngũ hành dùng chung"
TK = "L3 tuần không"
DM = "L3 dịch mã"
VS = "L3 vượng suy"
BC = "L3 môn bức/chế, sinh khắc"
KH = "L3 kích hình"
NM = "L3 nhập mộ"
PP = "L3 phục ngâm, phản ngâm"

DONG = [
    dong("L3-NH-01", NH, "Ngũ hành cửu tinh",
         "Thiên Bồng Thủy; Thiên Nhuế Thổ; Thiên Xung Mộc; Thiên Phụ Mộc; Thiên Cầm Thổ; Thiên Tâm Kim; "
         "Thiên Trụ Kim; Thiên Nhậm Thổ; Thiên Anh Hỏa.",
         "CQ", "tr.pdf 19", "4", "天蓬水、天芮土、天冲木、天辅木", ANH + "tr.pdf 19 [in 4] (05/11)",
         "Ngũ hành cửu cung: L2-DB-03 (CQ tr.pdf 16), cũng in ở tr.pdf 19."),
    dong("L3-NH-02", NH, "Ngũ hành cửu thần",
         "Trực Phù Hỏa; Đằng Xà Thổ; Thái Âm Thủy; Lục Hợp Mộc; Câu Trần Thổ; Thái Thường 'ngũ hành hóa khí' "
         "(không có hành cố định); Chu Tước Hỏa; Cửu Địa Thổ; Cửu Thiên Kim. Âm độn: Bạch Hổ Kim, Huyền Vũ Thủy "
         "thay Câu Trần, Chu Tước.",
         "CQ", "tr.pdf 19", "4", "值符火、腾蛇土、太阴水、六合木", ANH + "tr.pdf 19 [in 4] (05/11)",
         "Thái Thường không có hành → không xếp vượng suy, không xét sinh khắc (báo lý do, không đoán). "
         "Khác TKCM; Phi Bàn theo CQ."),
    dong("L3-NH-03", NH, "Ngũ hành lục nghi, tam kỳ",
         "Mậu, Kỷ Thổ; Canh, Tân Kim; Nhâm, Quý Thủy; Đinh Hỏa (tinh kỳ); Bính Hỏa (nguyệt kỳ); Ất Mộc (nhật kỳ). "
         "Giáp ẩn dưới nghi tuần thủ.",
         "CQ", "tr.pdf 19", "4", "甲申庚金、甲午辛金", MAY,
         "Văn bản OCR trang này có lỗi chữ (已王, 突, 内); nghĩa theo can ngũ hành thông thường."),
    dong("L3-NH-04", NH, "Ngũ hành bát môn",
         "Hưu Thủy; Tử Thổ; Thương Mộc; Đỗ Mộc; Trung môn Thổ; Khai Kim; Kinh Kim; Sinh Thổ; Cảnh Hỏa.",
         "CQ", "tr.pdf 19", "4", "休水、死土、伤木、杜木", MAY),
    dong("L3-NH-05", NH, "Vòng sinh khắc",
         "Thủy sinh Mộc, Mộc sinh Hỏa, Hỏa sinh Thổ, Thổ sinh Kim, Kim sinh Thủy; Thủy khắc Hỏa, Hỏa khắc Kim, "
         "Kim khắc Mộc, Mộc khắc Thổ, Thổ khắc Thủy.",
         "CQ", "tr.pdf 27", "12", "是为木生火", MAY,
         "CQ không chép trọn vòng nhưng dùng khắp sách; bảng môn–cung quyển 37 (L3-BC-02) khớp vòng này 71/71 ô.",
         "KNCM tr.pdf 52 [in 24] 「水生木木生火火生土土生金金生水和水克火火克金金克木木克土土克水」", phai="Chung"),

    dong("L3-TK-01", TK, "Bảng tuần không",
         "Giáp Tý tuần không Tuất Hợi; Giáp Tuất không Thân Dậu; Giáp Thân không Ngọ Mùi; Giáp Ngọ không Thìn Tỵ; "
         "Giáp Thìn không Dần Mão; Giáp Dần không Tý Sửu.",
         "CQ", "tr.pdf 20", "5", "甲子旬中空戌亥，甲戌旬中空申酉", MAY,
         "CQ không nói tính theo trụ nào. Hệ thống tính và hiện cả theo trụ ngày lẫn trụ giờ (anh Dũng duyệt "
         "05/11/2026); phần mềm Lưu Kim Lượng in theo trụ giờ ở cả 25 ví dụ quyển 38."),
    dong("L3-TK-02", TK, "Cung trống",
         "Chi gán vào cung theo L0-LP-06 (Tý 1; Sửu, Dần 8; Mão 3; Thìn, Tỵ 4; Ngọ 9; Mùi, Thân 2; Dậu 7; Tuất, Hợi 6). "
         "Cung có một chi trong tuần không là cung trống. Trung 5 không có chi, không bao giờ trống.",
         "CQ", "tr.pdf 246", "231", "甲申庚午未空", ANH + "tr.pdf 246, 251 (05/11)",
         "CQ không nói; suy từ dấu 空 của phần mềm Lưu Kim Lượng trên bàn ví dụ 1–5 (tr.pdf 246–250): khớp 5/5. "
         "Ví dụ 6–25 bản in đánh 空 ở cả 9 cung (lỗi in/phần mềm, ảnh tr.pdf 251), không dùng."),

    dong("L3-DM-01", DM, "Dịch Mã theo chi giờ",
         "Chi giờ Thân, Tý, Thìn → mã ở Dần; Dần, Ngọ, Tuất → Thân; Tỵ, Dậu, Sửu → Hợi; Hợi, Mão, Mùi → Tỵ. "
         "Cung của mã theo L0-LP-06.",
         "KNCM", "tr.pdf 118", "90", "申、子、辰，马在寅", MAY,
         "Nguồn ngoài sách chủ đạo: CQ không định nghĩa Dịch Mã, chỉ nhắc tên (tr.pdf 58 [in 43]). Anh Dũng duyệt "
         "05/11/2026 lấy theo KNCM. Khớp dấu 马 của phần mềm Lưu Kim Lượng ở ví dụ 1–5 (5/5).",
         "CQ tr.pdf 58 [in 43] 「场后见天驿二马」 | KNCM tr.pdf 119 [in 91] 「驿马星就是寅」"),

    dong("L3-VS-01", VS, "Bảng vượng tướng hưu tù 4 mùa (can, môn, thần, cung)",
         "Xuân: Mộc 相, Hỏa 旺, Thủy 废, Kim 囚, Thổ 休. Hạ: Hỏa 相, Thổ 旺, Mộc 废, Thủy 囚, Kim 休. "
         "Thu: Kim 相, Thủy 旺, Thổ 废, Hỏa 囚, Mộc 休. Đông: Thủy 相, Mộc 旺, Kim 废, Thổ 囚, Hỏa 休. "
         "Lấy mùa làm 'ta': mùa sinh → 旺, cùng → 相, sinh mùa → 废, mùa khắc → 休, khắc mùa → 囚.",
         "CQ", "tr.pdf 222", "207", "春木相火旺水废金囚土休", ANH + "tr.pdf 222 [in 207] (05/11)",
         "Áp cho can, môn, thần, cung; cửu tinh theo V27. Quyển 37 (tr.pdf 235–243) chỉ ghi 'vượng ở' theo nửa năm "
         "(Mộc, Hỏa xuân hạ; Kim, Thủy thu đông; Thổ tứ quý): không đủ 5 bậc, chỉ ghi nhận.",
         "CQ tr.pdf 29 [in 14] 「我生者旺同我者相生我者废我克者休克我者囚」", "V27", "b (cho sao)"),
    dong("L3-VS-02", VS, "Vượng suy cửu tinh theo ca Yên Ba Điếu Tẩu",
         "Lấy sao làm 'ta': cùng hành tháng → 相; sao sinh hành tháng → 旺; hành tháng sinh sao (cha mẹ) → 废; "
         "sao khắc hành tháng (tài) → 休; hành tháng khắc sao (quỷ) → 囚. Ví dụ của câu ca: Thiên Bồng 相 tháng 10–11, "
         "旺 tháng 1–2, 休 tháng 4–5; tháng 3, 6, 9, 12 là tháng Thổ.",
         "CQ", "tr.pdf 23", "8", "与我同行即为相，我生之月诚为旺", ANH + "tr.pdf 23 [in 8] (05/11)",
         "Ngược bảng L3-VS-01 ở nhiều ô (Thiên Bồng tháng Giêng: ca 旺, bảng 废). Ví dụ quyển 38 không phân xử được "
         "(mọi câu đều là trường hợp cùng hành → 相 ở cả hai). Anh Dũng chọn câu ca làm mặc định 05/11/2026.",
         "CQ tr.pdf 23 [in 8] 「假令水宿号天蓬相在初冬与仲冬旺于正二休四五」", "V27", "a"),
    dong("L3-VS-03", VS, "Tháng và mùa",
         "Tháng theo chi nguyệt trụ (đổi tại tiết, L0). Bảng 4 mùa: Dần Mão Thìn xuân, Tỵ Ngọ Mùi hạ, Thân Dậu Tuất thu, "
         "Hợi Tý Sửu đông. Câu ca (sao): tháng 1–2 (Dần Mão) Mộc, 4–5 (Tỵ Ngọ) Hỏa, 7–8 (Thân Dậu) Kim, "
         "10–11 (Hợi Tý) Thủy, tháng 3, 6, 9, 12 (Thìn Mùi Tuất Sửu) Thổ.",
         "CQ", "tr.pdf 26", "11", "要知四季有吉凶，立春立夏立秋冬", MAY,
         "Bốn mùa bắt đầu ở Lập xuân, Lập hạ, Lập thu, Lập đông = đầu tháng Dần, Tỵ, Thân, Hợi. Tháng Thổ của câu ca "
         "suy từ ví dụ Thiên Bồng (chỉ nêu tháng 1–2, 4–5, 10–11) và 'tù ở quỷ' (Thổ khắc Thủy)."),

    dong("L3-BC-01", BC, "Môn bức, môn chế",
         "Môn khắc cung là bức (迫), cung khắc môn là chế (制). Các trường hợp bức: Hưu ở Ly; Khai, Kinh ở Chấn, Tốn; "
         "Sinh, Tử ở Khảm; Thương, Đỗ ở Khôn, Cấn; Cảnh ở Đoài, Càn.",
         "CQ", "tr.pdf 40", "25", "八门克宫为迫，宫克八门为制", ANH + "tr.pdf 40 [in 25] (05/11)",
         "Trung 5 (Thổ) và Trung môn (Thổ) xét theo ngũ hành như các cung, môn khác (L3-BC-02 có ô ở Trung 5).",
         "CQ tr.pdf 23 [in 8] 「宫制其门则不迫门制其宫是迫雄」"),
    dong("L3-BC-02", BC, "Quan hệ môn–cung quyển 37 (8 môn × 9 cung)",
         "Mỗi môn đặt vào từng cung, sách ghi: môn cung tỷ hòa / môn sinh cung / cung sinh môn / môn khắc cung / "
         "cung khắc môn. Gồm cả Trung 5 (ví dụ Hưu ở Trung: cung khắc môn).",
         "CQ", "tr.pdf 235–244", "220–229", "休加坎，乃门宫比和", ANH + "tr.pdf 235, 239, 243, 244 (05/11)",
         "Đọc được 71 ô, khớp ngũ hành 71/71. Sách không có ô 景加中 (ảnh tr.pdf 243–244). Trung môn không có trong "
         "bảng → theo hành Thổ (L3-NH-04), đánh dấu là suy ra."),
    dong("L3-BC-03", BC, "Sinh khắc sao, can, thần với cung",
         "Quan hệ ngũ hành giữa sao (can thiên bàn, thần) và cung đang đứng: tỷ hòa, cung sinh, sinh cung, cung khắc, "
         "khắc cung. Không có tên riêng.",
         "CQ", "tr.pdf 255", "240", "惜惊门同临克星，星又克宫", MAY,
         "Tác giả dùng ở ví dụ 10 (tr.pdf 255), 11 (256), 15 (260). Hệ thống chỉ tính quan hệ, không gán cát hung (L5).",
         "CQ tr.pdf 260 [in 245] 「天芮病神泊巽病神受宫克」"),

    dong("L3-KH-01", KH, "Lục nghi kích hình",
         "Can thiên bàn: Mậu (Giáp Tý) ở Chấn 3, Kỷ (Giáp Tuất) ở Khôn 2, Canh (Giáp Thân) ở Cấn 8, Tân (Giáp Ngọ) "
         "ở Ly 9, Nhâm (Giáp Thìn) ở Tốn 4, Quý (Giáp Dần) ở Tốn 4. Xét cả 6 nghi, không riêng nghi Trực Phù.",
         "CQ", "tr.pdf 39", "24", "此时忌用兵，主有击刑之象", ANH + "tr.pdf 39 [in 24] (05/11)",
         "Bài phú Vũ Hầu tr.pdf 199 [in 184] cùng 6 cung và nói rõ nghi Trực Phù cũng tính.",
         "CQ tr.pdf 199 [in 184] 「甲子到三」 | CQ tr.pdf 199 [in 184] 「虽使六仪为值符遇亦不可用」"),

    dong("L3-NM-01", NM, "Tam kỳ nhập mộ",
         "Can thiên bàn: Ất ở Khôn 2, Bính ở Càn 6, Đinh ở Cấn 8.",
         "CQ", "tr.pdf 39", "24", "乙奇临坤，丙奇临乾", ANH + "tr.pdf 39 [in 24] (05/11)",
         "Trong CQ còn 2 cách khác → V26: câu ca tr.pdf 22 [in 7] thêm Ất ở Càn 6; lời chú bài phú tr.pdf 199 [in 184] "
         "để Ất ở Càn 6 thay vì Khôn 2 (乙阴木长生在午墓于戌).",
         "CQ tr.pdf 200 [in 185] 「乙奇到坤丙奇到乾」 | CQ tr.pdf 22 [in 7] 「更兼乙奇来临六」 | "
         "CQ tr.pdf 199 [in 184] 「故乙丙到乾为墓」", "V26", "a"),
    dong("L3-NM-02", NM, "Thời can nhập mộ",
         "Giờ Mậu Tuất, Nhâm Thìn, Bính Tuất, Quý Mùi, Đinh Sửu.",
         "CQ", "tr.pdf 40", "25", "此时百事不宜，出师出行尤忌", ANH + "tr.pdf 40 [in 25] (05/11)", "",
         "CQ tr.pdf 22 [in 7] 「癸未丁丑一同凶」"),
    dong("L3-NM-03", NM, "Tinh, môn nhập mộ",
         "Hưu, Bồng → Thìn (Tốn 4); Kinh, Khai, Tâm, Trụ → Sửu (Cấn 8); Thương, Đỗ, Xung, Phụ → Mùi (Khôn 2); "
         "Cảnh, Anh → Tuất (Càn 6); Sinh, Tử, Nhậm, Nhuế, Cầm → Thìn (Tốn 4).",
         "CQ", "tr.pdf 40", "25", "伤杜冲辅入未", ANH + "tr.pdf 40 [in 25] (05/11)",
         "Trung môn không có trong câu → theo hành Thổ như Sinh, Tử (Thìn, Tốn 4), đánh dấu là suy ra. "
         "Các can khác nhập mộ (Canh, nhật can…) quyển 6–13 có dùng nhưng CQ không có bảng → chưa có nguồn."),

    dong("L3-PP-01", PP, "Phục ngâm",
         "Sao, Trực Phù, môn trở về cung gốc là phục ngâm. Xét riêng: sao (kèm can thiên bàn), thần, môn; cả bàn "
         "phục ngâm khi cả ba đều phục.",
         "CQ", "tr.pdf 40", "25", "星符门还加本宫", ANH + "tr.pdf 40 [in 25] (05/11)",
         "Trong Phi Bàn: can giờ là Giáp, hoặc trùng nghi tuần thủ, thì sao và thần phục ngâm; môn phục khi Trực Sử "
         "về cung tuần thủ (L1-TP-09, L2-PB-06). Đếm 1.080 bàn (V17 a): cả bàn 126, chỉ sao 90, chỉ môn 90.",
         "CQ tr.pdf 41 [in 26] 「谓天盘戊加地盘戊是为伏吟」"),
    dong("L3-PP-02", PP, "Phản ngâm",
         "Sao, Trực Phù, môn đến cung đối xung của cung gốc là phản ngâm. Hai cung đối xung có tổng số 10; "
         "Trung 5 không có cung đối xung.",
         "CQ", "tr.pdf 40", "25", "星符门加对冲之宫", ANH + "tr.pdf 40 [in 25] (05/11)",
         "Phi Bàn bay dời đều nên với V17 (a) không bao giờ phản ngâm cả bàn (0/1.080); mỗi bàn có không hoặc đúng "
         "một sao phản ngâm. V17 (b) có 60 bàn sao phản ngâm cả bàn."),
    dong("L3-PP-03", PP, "Phục ngâm cách, phản ngâm cách theo cung (quyển 37)",
         "Môn và sao cùng cung gốc cùng ở cung gốc → phục ngâm cách (ví dụ Hưu môn với Thiên Bồng ở Khảm); cùng ở "
         "cung đối xung → phản ngâm cách (ví dụ Tử môn với Thiên Nhuế ở Cấn).",
         "CQ", "tr.pdf 235–243", "220–228", "如天蓬星亦在坎，谓之伏吟格", ANH + "tr.pdf 235, 239, 243 (05/11)",
         "Sách ghi 8 câu phục ngâm cách và 6 câu phản ngâm cách; không ghi Hưu–Bồng ở Ly, Đỗ–Phụ ở Càn (đã xem ảnh) — "
         "hai trường hợp này vẫn tính theo L3-PP-02.",
         "CQ tr.pdf 236 [in 221] 「若逢天芮星同于艮宫为返吟格」"),
]


def main():
    from lap_bang_quy_tac_l3_duong_ban import DONG_DB  # dòng L3D-… của Dương Bàn, nối sau các dòng Phi Bàn (12/11/2026)
    from lap_bang_quy_tac_l3_minh_phap import DONG_MP  # dòng L3M-… của Minh Pháp, nối cuối (05/12/2026)
    with (GOC / "quy-tac" / "quy_tac_L3.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(DONG + DONG_DB + DONG_MP)
    print(f"quy_tac_L3.csv: {len(DONG)} dòng Phi Bàn + {len(DONG_DB)} dòng Dương Bàn + {len(DONG_MP)} dòng Minh Pháp")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

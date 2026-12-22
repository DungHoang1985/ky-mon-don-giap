# -*- coding: utf-8 -*-
"""Câu L5 đã biết là "không bao giờ áp" / "luôn áp" trên 1.080 bàn, kèm lý do (tiêu chí C6, KE_HOACH_L5C_PHI_BAN.md).

Đọc bởi cong_cu/do_cau_chet.py (so với kết quả quét) và tests/test_do_cau_chet.py. Không import pytest ở đây.
Đo lần đầu 08/11/2026 (lượt 0 L5c): 818 câu; quét 1.080 bàn × 3 bộ trụ × 2 bộ việc × đổi vai × hướng 1–9.
Câu có điều kiện chua_ho_tro / chua_co_nguon ở cấp ngoài (luôn vào "chưa xét") không thuộc danh sách này: xem
do_cau_chet.chua_ho_tro.
"""
GIAP = "thiên / địa can không bao giờ là 甲 trên Phi Bàn (Giáp ẩn dưới nghi tuần thủ, L2); giữ câu theo sách"
PHAN_NGAM = "phản ngâm cả bàn không có trên Phi Bàn V17 (a) (QU-13, L3-PP-02); giữ câu theo sách"

V28_A = ("cách {ma} theo V28 (a) mặc định không có trên Phi Bàn (0 / 1.080 bàn); với V28 (b) câu ca có {n} lượt cách trên "
         "1.080 bàn (đo 09/11/2026). Câu quyển 33 nối vào cách L4, giữ theo sách")
TRUC_PHU = "「值符会X门」: tướng 值符 ở cung Trực Sử tức Trực Sử bay vào chính cung Trực Phù thiên bàn (V31 a); "
SO_32 = ("tổ hợp {to} có {n} / 1.080 bàn (V31 a); {gt}, không bàn nào có {x} → câu phụ không áp. Do vị trí bay của sao, "
         "môn, can trên Phi Bàn gắn với nhau; giữ câu theo sách")

# Anh Dũng duyệt 09/11/2026 giữ 7 câu quyển 32 theo sách. Vì sao sách nêu: lời bạt / lệ ngôn CQ (bản khắc 1893, 例言 15) nói
# 「此集所演千八十局，与…武侯玄机赋上中下三篇，俱能脗合」 — tác giả cho rằng 1.080 bàn khớp bài phú; phú không nói lớp / bàn của
# 丙奇, sao. Đo 09/11/2026: đọc can kỳ cả ba lớp thì 符开-丙 5 bàn, 合惊-丁 1, 蛇死-丙 1; đọc sao địa bàn (sao gốc của cung) thì
# 符惊-英 2, 合生-蓬 2, 蛇杜-辅 1, 阴休-蓬 0. Giữ QU-01 (thiên) và QU-02 (sao thiên bàn) đã duyệt.
CHET = {
    "DT-CR-03-甲": GIAP,
    "DT-XR-04-甲": GIAP,
    "DT-FQ-03-5": "「落于空亡」 ở cung 5: Trung 5 không có chi nên không bao giờ tuần không (L3-TK-02)",
    "DT-HN-07": "「六乙宫带击刑」: cung có thiên 乙 thì thiên can cung đó là 乙 (kỳ), mà 击刑 chỉ xét thiên can là 六仪 "
                "(L3-KH-01) → không bao giờ áp. Cách đọc khác (击刑 của địa nghi cùng cung) chưa xét: ghi vấn đề mở, chờ "
                "lượt kiểm lại",
    "DT-NC-03": "妻 (thiên 乙) và 妾 (thiên 丁) không bao giờ ở hai cung cùng hành trên Phi Bàn (vị trí 乙, 丁 cách nhau cố "
                "định, như phần 「乙、丁」 L-2b) → 「妻妾和协」 không bao giờ áp; giữ câu theo sách",
    "DT-QC-04": "「不落空亡、墓绝」: 墓 của can 戊 và 绝 CQ chưa có bảng → điều kiện phủ định chỉ xét được khi 空亡 (khi đó "
                "thiếu); ghi chú câu đã nêu",
    "DT-RS-02": "天芮 luôn đứng trước 天辅 2 bước Lạc Thư; 9 cặp cung đó không cặp nào cùng hành → 比和 không bao giờ có "
                "(ghi chú câu đã nêu)",
    "DT-SF-02": PHAN_NGAM,
    "DT-SW-02": PHAN_NGAM,
    "DT-TJ-06": PHAN_NGAM,
    # L5c quyển 32 (lượt 1a 09/11/2026): câu phụ xét ở cung Trực Sử, đo đủ 1.080 bàn (toàn bộ bàn Phi Bàn) với V31 (a)
    "DT-TT-符开-丙": TRUC_PHU + "thiên can ở đó là nghi tuần thủ (戊…癸), hoặc can khác khi Trực Phù ở 5 gửi 2, không bao "
                    "giờ là 丙 → 「遇丙奇，主天晴」 không áp; câu 「无丙奇」 luôn áp cùng câu chính. Giữ câu theo sách",
    "DT-ZJ-符惊-英": TRUC_PHU + "sao thiên bàn ở đó là sao Trực Phù, đi cùng môn Trực Sử từ cùng cung gốc: 惊门 đi với 天柱 "
                    "(cung 7), chỉ 1 bàn gửi 2 ra 天辅 → 「得合天英星方吉」 không áp. Giữ câu theo sách",
    "DT-BU-蛇死-丙": SO_32.format(to="腾蛇会死门", n=12, gt="thiên can ở cung Trực Sử chỉ gặp 丁 壬 辛 己", x="丙"),
    "DT-TT-合惊-丁": SO_32.format(to="六合会惊门", n=8, gt="thiên can ở cung Trực Sử chỉ gặp 辛 己 乙", x="丁"),
    "DT-TT-合生-蓬": SO_32.format(to="六合会生门", n=9, gt="sao thiên bàn ở cung Trực Sử chỉ gặp 柱 禽 辅 芮 英", x="天蓬"),
    "DT-TT-蛇杜-辅": SO_32.format(to="腾蛇会杜门", n=13, gt="sao thiên bàn ở cung Trực Sử chỉ gặp 芮 英 任 心 冲 禽",
                                 x="天辅"),
    "DT-TT-阴休-蓬": SO_32.format(to="太阴会休门", n=9, gt="sao thiên bàn ở cung Trực Sử chỉ gặp 禽 任 柱 心 辅 冲",
                                 x="天蓬"),
    # L5c quyển 32 lượt 1b (09/11/2026). Đo cách đọc khác: 「丁奇加坎」 đọc 丁 thiên bàn ở cung 1 (bất kỳ cung Trực Sử) 3 bàn,
    # 丁 ở cung Trực Sử bỏ 坎 2, 丁 ba lớp ở cung Trực Sử 7; sao địa bàn: 地休-蓬 2, 天生-任 1. Giữ như 1a (QU-01, QU-02)
    "DT-TT-白伤-丁坎": SO_32.format(to="白虎会伤门", n=13, gt="cung Trực Sử là 坎 1 chỉ 1 bàn (thiên can 辛); 丁 ở cung Trực Sử chỉ "
                                  "khi cung đó là 3 hoặc 7", x="丁 ở 坎"),
    "DT-TT-地休-蓬": SO_32.format(to="九地会休门", n=15, gt="sao thiên bàn ở cung Trực Sử chỉ gặp 禽 冲 心 任 英 柱 辅 芮",
                                 x="天蓬"),
    "DT-TT-天生-任": SO_32.format(to="九天会生门", n=13, gt="sao thiên bàn ở cung Trực Sử chỉ gặp 心 柱 冲 辅 蓬 英", x="天任"),
    # L5c quyển 33 (lượt 2, 09/11/2026): câu cách xét cả bàn theo cách L4 (L5-QU-20)
    "DT-VC-人遁": V28_A.format(ma="L4-CC-03 人遁", n=34),
    "DT-VC-人遁-合": V28_A.format(ma="L4-CC-03 人遁", n=34),
    "DT-VC-鬼遁": V28_A.format(ma="L4-CC-09 鬼遁", n=12),
    "DT-VC-反吟": PHAN_NGAM,
    "DT-VC-反吟-进": PHAN_NGAM,
    "DT-VC-反吟乱": PHAN_NGAM,
}

CHET_SAU_UU_TIEN = {}

VI_TRI = "câu chỉ nêu vai / phương / mốc ứng kỳ (điều kiện 「có X」 luôn đúng); luôn áp là đúng ý sách"
HUONG = "mục cần hướng người dùng nhập (QU-11); máy quét đủ hướng 1–9 nên mỗi bàn có một hướng làm câu áp; với một hướng " \
        "cố định thì không luôn áp"
PHU = "câu phủ định / 「反此」 của câu cần nhiều điều kiện cùng lúc; 3 bộ trụ (tháng, ngày sinh khác nhau) luôn có một bộ " \
      "làm thiếu một điều kiện"

LUON_AP = {
    **dict.fromkeys(["DT-BD-01", "DT-BH-01", "DT-BN-01", "DT-BY-01", "DT-HF-01", "DT-LX-01", "DT-NB-01", "DT-YD-01",
                     "DT-ZM-09", "DT-ZN-08", "DT-ZS-05", "DT-WK-10"], VI_TRI),
    **dict.fromkeys(["DT-GY-04", "DT-FR-05", "DT-WA-02", "DT-JE-05", "DT-DF-02", "DT-DF-03", "DT-DF-04", "DT-DF-05",
                     "DT-LQ-01", "DT-LQ-02", "DT-LQ-03"], HUONG),
    # L5c quyển 33 (lượt 2, 09/11/2026): mục DT-VB xét 本宫 = hướng người dùng nhập (L5-QU-20)
    **dict.fromkeys(["DT-VB-休", "DT-VB-生", "DT-VB-伤", "DT-VB-杜", "DT-VB-景", "DT-VB-死", "DT-VB-惊", "DT-VB-开",
                     "DT-VB-阴符", "DT-VB-阴合", "DT-VB-阴白", "DT-VB-阴杜", "DT-VB-阴死", "DT-VB-阴景", "DT-VB-阴惊",
                     "DT-VB-阴休", "DT-VB-吉门", "DT-VB-余吉", "DT-VB-余无用", "DT-VB-翻吉"], HUONG),
    "DT-VS-三胜": VI_TRI + " (「三胜者，一值符，二九天，三生门」: chỉ ra ba cung)",
    # L5c quyển 35 (lượt 4, 09/11/2026): DT-YQ xét môn / sao ở cung hướng người dùng nhập (anh Dũng duyệt 09/11/2026);
    # với một hướng cố định mỗi câu áp 11–46% lượt (đo bàn × trụ × hướng)
    **dict.fromkeys(["DT-YQ-吉有", "DT-YQ-吉无", "DT-YQ-凶有", "DT-YQ-凶无", "DT-YQ-星无"], HUONG),
    "DT-XH-07": PHU + " (「缺一不中」: thiếu một trong 3 điều)",
    "DT-GO-03": PHU + " (「反此必死」: cung 地禽 không đủ 旺 và 吉门; 旺 theo tháng)",
    # DT-CY-02 bỏ khỏi đây 11/12/2026 (phiên 32): V30 theo chữ sách — 年命 = can năm sinh, 日干 = can ngày sinh (hai can khác nhau,
    # phép quét nhập cả hai) → 1.076 / 1.080 bàn: có 4 bàn cả hai can đều ở cung bị 开门 xung (trước đó 日干 lấy tạm can ngày lập bàn)
    "DT-WG-02": PHU + " (「薄收」: 门 hoặc 星 旺 mà không đủ 得奇 và 吉格)",
    # A3 nl-buoc34-loi (anh Dũng chốt nhãn trung, phương án B, 18/12/2026): câu bù của DT-HH-05 (cửa Sinh sinh cung 日干)
    "DT-HH-06": PHU + " (「不生我详之」: câu bù của DT-HH-05; đo 19/12/2026: cửa Sinh không sinh cung 日干 có ở 1.080 / 1.080 bàn "
                "khi quét 3 bộ trụ, 876 / 1.080 với một bộ trụ; nhãn trung, không kết luận)",
}


# ---------------------------------------------------------------- Minh Pháp L5 khung (lượt L5a, 06/12/2026)
# Đơn vị là câu "mã:nhãn" của kmdg.l5_minh_phap.CAU; đo bằng `do_cau_chet.py --minh-phap` (1.080 bàn × 2 phép × có / không năm
# mệnh × có / không cung dụng). Câu luôn áp dưới đây đều là câu liệt kê / tra mốc (lời chỉ là vị trí hay mốc, không phải cát hung).
CHET_MP = {}
LUON_AP_MP = {
    "L5M-KD-01:liệt kê": "liệt kê bốn cung khai đoan (三乙四宫), mỗi bàn đều có",
    "L5M-CK-01:định vai": "định vai chủ (地乙), khách (天乙), trung nhân (太乙), mỗi bàn đều có",
    "L5M-LK-04:关": "關 = cung bản vị ± 4: mỗi cung luôn có hai cung 關; lời là phù / ức của từng cung, không phải một kết luận",
    "L5M-LT-01:六亲": "liệt kê 六親 với năm mệnh khi có năm mệnh (mỗi bàn đo có tổ hợp có năm mệnh)",
    "L5M-UK-01:近": "mốc ứng gần = can địa bàn của cung mệnh / dụng: luôn có một mốc",
    "L5M-UK-01:远": "mốc ứng xa = ám can chi của cung mệnh / dụng: luôn có một mốc",
    "L5M-UK-03:祸来": "ngày phòng họa theo can năm sinh: có năm mệnh là có mốc",
    "L5M-UK-03:祥去": "giờ lui họa theo can năm sinh: có năm mệnh là có mốc",
}


# ---------------------------------------------------------------- Minh Pháp dụng thần theo việc (lượt L5b, 06/12/2026)
# Câu "L5M-DT-…:nhãn" của kmdg.l5_minh_phap_dung_than.CAU; đo bằng `do_cau_chet.py --minh-phap` (1.080 bàn × 2 phép × có / không năm
# mệnh × 31 mục). Không câu nào chết; câu luôn áp đều là câu chỉ vị trí / mốc (lời không phải cát hung).
CHET_MP_DT = {
    "L5M-ZS-17:比肩": "求财 比肩 (lượt L5c): cần can thiên bàn cung mệnh trùng can giờ thiên bàn; mẫu quét lấy can năm mệnh (17i+3) và can "
                      "giờ (i) không bao giờ trùng (6i+3 lẻ) — không phải câu chết thật: test_ty_kien_khi_menh_trung_can_gio",
    "L5M-ZS-42:can:木": "鬼祟 甲乙 (lượt L5c): cấu trúc Phi Bàn Minh Pháp — 值符 đóng trên nghi tuần thủ, 螣蛇 luôn ở can kế nghi đó "
                        "(己庚辛壬癸丁), không bao giờ gặp 乙 (甲 ẩn): test_can_cung_ma_khong_bao_gio_moc",
}
LUON_AP_MP_DT = {
    "L5M-DT-10:守门": "家宅: nêu can địa bàn ở cung Trực Sử (守门之奇仪) để xét cách 守门 — mỗi bàn đều có",
    "L5M-DT-11:方位": "逃亡: tìm về phương cung 六合 — mỗi bàn đều có cung 六合",
    "L5M-DT-12:女看太阴": "逃亡 (người giảng): nữ xem cung 太阴 — mỗi bàn đều có cung 太阴",
    "L5M-DT-29:方位": "风: gió từ phương cung 白虎 (âm độn có thật, dương độn lấy ô 勾陈 theo D2) — mỗi bàn đều có",
    "L5M-DT-34:晴日": "问晴: ngày nắng = can địa bàn dưới 天英 — luôn có một mốc",
    "L5M-DT-46:应期": "ứng kỳ = can địa bàn dưới dụng thần chính — luôn có một mốc",
    "L5M-DT-47:数目": "数目: số theo hành can thiên / địa của cung dụng — luôn có",
    "L5M-ZS-40:愈期": "病 (Xu Yếu): ngày khỏi = can địa bàn dưới 生门 — luôn có một mốc",
    "L5M-ZS-40:死期": "病 (Xu Yếu): ngày nguy = can địa bàn dưới 死门 — luôn có một mốc",
    "L5M-ZS-44:归期": "行人 gần: can địa bàn dưới 天乙 (hợp / xung) — luôn có một mốc",
    "L5M-ZS-45:归期": "行人 xa: can địa bàn dưới 六合 — mỗi bàn đều có 六合",
    "L5M-ZS-46:方位": "行人 không biết đi đâu: liệt kê phương các cung sinh / khắc cung mệnh — có mệnh thì luôn có",
    "L5M-ZS-47:走兽": "走失: tra môn ứng súc vật và cung 六合 — tra tượng, luôn có",
    "L5M-ZS-48:失物": "失物: tra môn ứng loại đồ và cung 財星 — tra tượng, luôn có",
}

# -*- coding: utf-8 -*-
"""Nội dung hướng dẫn người dùng web cho module Kỳ Môn (đợt 2 tái cấu trúc, ke-hoach/PROMPT_PHIEN_HUONG_DAN_KY_MON.md, 07/12/2026).

Ba khối: phương pháp (Chuyển bàn, Phi bàn, Minh pháp: cách bàn chạy, sách tự nói gì về phép của mình, cách đoán, hợp việc gì,
giới hạn, chỗ sách không nói), chọn thời điểm lập bàn, khái niệm cốt lõi. Lời là tiếng Việt diễn đạt lại từ bản dịch máy
(chưa hiệu đính) đối chiếu chữ gốc trang dẫn; không chép nguyên văn sách.

Mỗi ý mang `nguon[]`: {sach, ten_sach, tr_pdf, tr_in, khoa_tra, lop}. `khoa_tra` là vài chữ gốc có thật ở trang đó (test
tests/test_huong_dan.py dò trong van-ban-sach/<sách>/<sách>.md); `lop` nói lời đó là của ai (tác giả sách chủ đạo, người hiệu
điểm, nhà xuất bản…). Chữ Hán chỉ nằm ở trường `han` và `khoa_tra` (nhãn chữ gốc để hiện cạnh lời Việt, không dịch lại).

Nguyên tắc (anh Dũng dặn 07/12/2026): không tự xếp hạng phương pháp nào hơn; sách khen phép mình thì ghi là lời sách tự nhận;
chỗ sách không nói thì ghi "sách không nói". Không đổi luật luận giải hay bộ chấm của engine.
"""
from __future__ import annotations

import copy

PHIEN_BAN_HUONG_DAN = 1

NHAN = ("Diễn đạt lại bằng tiếng Việt từ bản dịch máy (chưa hiệu đính), có đối chiếu chữ gốc ở trang dẫn. "
        "Lời khen phép của mình là lời sách tự nhận, dự án không xếp hạng phương pháp nào hơn.")

TEN_SACH = {
    "TKCM": "Thần Kỳ Chi Môn (Trương Chí Xuân)",
    "KNCM": "Khai Ngộ Chi Môn (Trương Chí Xuân)",
    "CQ": "Kỳ Môn Chỉ Quy (Chu Hạo Văn, đời Thanh)",
    "MP-LD": "Kỳ Môn Độn Giáp Minh Pháp (Long Phục Sơn Nhân, 1871)",
    "MP-TXL": "Bài giảng Minh pháp (2024)",
    "XY-T": "Kỳ Môn Xu Yếu, quyển thượng (Long Phục Sơn Nhân)",
    "XY-H": "Kỳ Môn Xu Yếu, quyển hạ (Long Phục Sơn Nhân)",
}

_LOP = {
    "TKCM": "sách chủ đạo Chuyển bàn",
    "KNCM": "sách tham khảo, cùng tác giả với Thần Kỳ Chi Môn",
    "CQ": "sách chủ đạo Phi bàn",
    "MP-LD": "sách chủ đạo Minh pháp",
    "MP-TXL": "người giảng Minh pháp 2024 (tham khảo)",
    "XY-T": "Kỳ Môn Xu Yếu, cùng tác giả Minh pháp (tham khảo)",
    "XY-H": "Kỳ Môn Xu Yếu, cùng tác giả Minh pháp (tham khảo)",
}

LOP_LKL = ("lời người phục bàn Lưu Kim Lượng (người lập lại bàn các ví dụ quyển 38 và chú giải khi xuất bản; không phải lời "
           "tác giả)")
LOP_NXB = "lời giới thiệu bìa sau của nhà xuất bản (không phải lời tác giả)"
LOP_HIEU_DIEM = "lời người hiệu điểm khi xuất bản (không phải lời tác giả)"
LOP_TAC_GIA_TU_NHAN = "lời tác giả tự nhận về phép của mình"


def _tr_in(sach: str, pdf: int):
    """Số trang in theo độ lệch đã kiểm ở các tầng trước (TKCM −20, KNCM −28, CQ −15 từ quyển 1, MP-LD bằng tr.pdf);
    sách in dọc Xu Yếu và bài giảng không có số trang in tin được → None."""
    if sach == "TKCM":
        return pdf - 20
    if sach == "KNCM":
        return pdf - 28
    if sach == "CQ":
        return pdf - 15 if pdf >= 16 else None
    if sach == "MP-LD":
        return pdf
    return None


def N(sach: str, pdf: int, khoa: str, lop: str | None = None) -> dict:
    return {"sach": sach, "ten_sach": TEN_SACH[sach], "tr_pdf": pdf, "tr_in": _tr_in(sach, pdf), "khoa_tra": khoa,
            "lop": lop or _LOP[sach]}


def Y(y: str, *nguon: dict) -> dict:
    """Một ý có nguồn."""
    return {"y": y, "nguon": list(nguon)}


# ───────────────────────────── 1. Phương pháp ─────────────────────────────

PHUONG_PHAP = [
    {
        "ma": "chuyen_ban",
        "ten": "Chuyển bàn (bàn xoay)",
        "han": "转盘 · 活盘",
        "co_che": "chuyen_ban",
        "sach_chu_dao": "TKCM",
        "mot_cau": "Bàn xoay: sao, môn, thần xoay quanh tám cung như một chiếc bàn xoay; đoán chủ yếu theo dụng thần, "
                   "can ngày (người hỏi) và can giờ (việc hỏi).",
        "cach_ban_chay": [
            Y("Lập theo lối bàn xoay (hoạt bàn, phép bài cung): sao, môn, thần chạy vòng quanh tám cung, cung giữa (Trung 5) "
              "luôn gửi sang cung Khôn 2, thần bàn dùng tám thần trên thiên bàn.",
              N("TKCM", 62, "活盘奇门遁甲"), N("TKCM", 446, "中五宫一律寄坤二宫"), N("TKCM", 446, "天盘八神")),
            Y("Định cục bằng phép Tháo Bổ theo 24 tiết khí: có lịch ghi giờ giao tiết là tự định được cục, không cần tra "
              "lịch Kỳ Môn soạn sẵn, không dùng siêu thần, tiếp khí, đặt nhuận.",
              N("TKCM", 445, "拆补法"), N("TKCM", 446, "交节")),
            Y("Sách chỉ giảng bàn theo giờ (Thời gia).", N("TKCM", 62, "时家奇门")),
        ],
        "sach_tu_noi": [
            Y("Tác giả nói lập bàn trên giấy hay trên tay đơn giản, nhanh (dẫn lời học viên: nhanh hơn lập một quẻ Lục Hào) "
              "và qua nhiều lần kiểm nghiệm thì độ đúng rất cao.",
              N("TKCM", 446, "排宫法", LOP_TAC_GIA_TU_NHAN)),
            Y("Tác giả nói định cục bằng Tháo Bổ, qua kiểm nghiệm, đúng hơn định cục bằng phép đặt nhuận.",
              N("TKCM", 446, "置闰", LOP_TAC_GIA_TU_NHAN)),
            Y("Sách cùng tác giả cho rằng bàn xoay mới là chính tông, vì Kỳ Môn là một \"thức\" (bàn xoay được); phi bàn "
              "không xoay được và để một cung không có môn, tác giả cho là không hợp lý.",
              N("KNCM", 99, "不是正宗", LOP_TAC_GIA_TU_NHAN)),
        ],
        "cach_doan": [
            Y("Sách kể sách cổ có mấy lối đoán (theo ba tầng trời–người–đất, theo cung Trực Phù–Trực Sử, theo phương có động); lối "
              "dùng nhiều và rộng nhất là đoán theo dụng thần.", N("TKCM", 175, "用神")),
            Y("Sách thường lấy can ngày làm người hỏi, can giờ làm việc được hỏi; nên xem thêm năm sinh (năm mệnh) của người hỏi.",
              N("TKCM", 178, "为求测之人"), N("TKCM", 178, "年命")),
            Y("Người phục bàn sách Chỉ Quy tả: lối chuyển bàn chủ yếu xem can giờ, can ngày và cung dụng thần, thường không "
              "xem ám can.", N("CQ", 245, "转盘", LOP_LKL)),
        ],
        "hop_viec": [
            Y("Chương ứng dụng của sách dạy dùng Kỳ Môn để tìm lành tránh dữ: chọn giờ, chọn phương, phân định nên làm chủ "
              "hay làm khách khi hành động.", N("TKCM", 166, "趋吉避凶"), N("TKCM", 172, "择时择方")),
            Y("Phần ví dụ của sách và sách cùng tác giả là những việc đời thường hôm nay: bệnh, hôn nhân, thai sản, thi cử, "
              "công việc, cầu tài, đi xa, người đi, mất đồ, kiện tụng, thể thao, thời tiết.",
              N("TKCM", 178, "测天时"), N("KNCM", 199, "体育比赛")),
        ],
        "gioi_han": [
            Y("Không dạy bàn theo năm, tháng, ngày (chỉ Thời gia).", N("TKCM", 62, "时家奇门")),
        ],
        "sach_khong_noi": [
            "Sách không so độ đúng của Chuyển bàn với Phi bàn hay Minh pháp theo từng loại việc; chỉ có lời tác giả rằng "
            "bàn xoay mới đúng lối (ở sách Khai Ngộ Chi Môn, cùng tác giả).",
        ],
    },
    {
        "ma": "phi_ban",
        "ten": "Phi bàn (Kỳ Môn Chỉ Quy)",
        "han": "飞盘",
        "co_che": "phi_ban",
        "sach_chu_dao": "CQ",
        "mot_cau": "Bàn bay: sao, môn, thần, kỳ nghi đều bay qua chín cung theo thứ tự số cung (thần âm độn bay ngược); theo "
                   "người phục bàn, lối đoán chủ yếu ở hai cung Trực Phù và Trực Sử, coi trọng ám can.",
        "cach_ban_chay": [
            Y("Người phục bàn tả lối lập bàn của sách: bay toàn phần, sao, môn, thần, kỳ nghi đều bay. Có 9 môn (thêm Trung môn); sao và môn bay thuận ở cả dương "
              "độn lẫn âm độn; thần dương độn bay thuận, âm độn bay nghịch; thần dùng ở cả thiên bàn và địa bàn.",
              N("CQ", 245, "全飞", LOP_LKL), N("CQ", 245, "中门", LOP_LKL)),
            Y("Người phục bàn ghi sách định cục bằng phép Chiết Bổ (cùng nội dung với Tháo Bổ).", N("CQ", 245, "折补", LOP_LKL)),
            Y("Có lớp ám can (can ẩn) trên bàn; người phục bàn nói coi trọng ám can là đặc sắc của phi bàn.",
              N("CQ", 245, "暗干", LOP_LKL)),
            Y("Sách có sẵn bàn lập cho đủ 1.080 cục (18 cục × 60 giờ, quyển 14–31); máy đối chiếu bàn của mình với các bàn này.",
              N("CQ", 10, "阳遁一局")),
        ],
        "sach_tu_noi": [
            Y("Lời giới thiệu ở bìa sau của nhà xuất bản gọi sách là kinh điển của Phi bàn Kỳ Môn, các phép khởi lệ là điều sách khác chưa nói tường "
              "tận, người học có sách thì lập bàn lúc nào cũng được.", N("CQ", 2, "飞盘奇门", LOP_NXB)),
            Y("Người phục bàn nói tác giả kiên quyết cho phép Chiết Bổ là hợp lý nhất và dùng ví dụ thực để bác phép siêu "
              "thần tiếp khí.", N("CQ", 245, "超接", LOP_LKL)),
        ],
        "cach_doan": [
            Y("Chủ yếu xem hai cung Trực Phù và Trực Sử: cách cục và sinh khắc của hai cung ấy; thỉnh thoảng mới xem cung "
              "dụng thần. Xem việc xuất quân thì Trực Phù là khách, Trực Sử là chủ; giữ thành thì ngược lại.",
              N("CQ", 245, "值使", LOP_LKL)),
            Y("Việc thường (dựng nhà, an táng, nhậm chức, đi xa, buôn bán, hôn nhân, cầu danh, yết kiến…) lấy địa bàn làm "
              "chủ, thiên bàn làm khách; thiên bàn sinh hợp địa bàn là tốt nhất.", N("CQ", 29, "占事主客")),
        ],
        "hop_viec": [
            Y("Quyển 6–13 có khoảng một trăm mục việc đời thường: thăm hỏi, nhờ tiến cử, dời chỗ, đi xa, người đi, cầu tài, "
              "buôn bán, vay nợ, thi cử, bệnh, mất đồ, trộm, kiện tụng, thai sản, hôn nhân, nhà đất, mồ mả, mùa màng, mưa "
              "tạnh.", N("CQ", 7, "求财"), N("CQ", 9, "婚姻")),
            Y("Quyển 36–37 bàn việc binh: phân chủ khách trong binh sự, phương xuất binh, đóng doanh.",
              N("CQ", 12, "兵事主客")),
            Y("Quyển 38 có 25 ví dụ thật (1853–1892): xuất quân, quan lộc, bệnh, thi hương, cất nóc, thai sản, đoán ngày "
              "ứng, đoán vật giấu kín.", N("CQ", 245, "占验课", LOP_LKL)),
        ],
        "gioi_han": [
            Y("Bàn lập sẵn trong sách là bàn theo giờ (Thời gia, 1.080 cục); máy chưa lập bàn năm, tháng, ngày.",
              N("CQ", 10, "阳遁一局")),
        ],
        "sach_khong_noi": [
            "Sách không so độ đúng của Phi bàn với Chuyển bàn hay Minh pháp theo từng loại việc; lời khen ở bìa sau là của nhà "
            "xuất bản, không phải của tác giả.",
        ],
    },
    {
        "ma": "minh_phap",
        "ten": "Minh pháp (Kỳ Môn Minh Pháp)",
        "han": "鸣法",
        "co_che": "phi_ban",
        "sach_chu_dao": "MP-LD",
        "mot_cau": "Một nhánh phi bàn: lập bàn theo lối bay, đoán theo bốn cung chủ khách (can giờ, Thiên Ất, Địa Ất, "
                   "Thái Ất), năm mệnh và dụng thần.",
        "cach_ban_chay": [
            Y("Lập bàn theo lối bay: môn bay qua cả chín cung, kể cả cung giữa (không gửi cung), sao luôn bay thuận, chín thần có Thái "
              "Thường.", N("XY-T", 19, "五緊連"), N("XY-T", 20, "太常")),
            Y("Định cục bằng Chiết Bổ (Tháo Bổ), lấy giờ giao tiết làm gốc.", N("MP-LD", 2, "折补之局")),
            Y("Người giảng 2024: địa bàn có thêm lớp ám can chi; ngoài phép thường còn phép Quát Nang với nhiều lớp hơn (mỗi "
              "cung 13 yếu tố thay vì 8). Máy có chế độ Quát Nang.", N("MP-TXL", 14, "十三个元素", "người giảng Minh pháp 2024 (tham khảo)")),
        ],
        "sach_tu_noi": [
            Y("Lời tựa (1871): tác giả nói đã tìm đọc hàng nghìn quyển mà sách nào cũng trái nhau, chưa thấy quy tắc thuần; "
              "phép trong sách là khẩu quyết thầy truyền, giúp phân thật giả cho các sách trước.",
              N("MP-LD", 1, "清纯", LOP_TAC_GIA_TU_NHAN)),
            Y("Người hiệu điểm sách Xu Yếu giới thiệu Minh pháp tự thành hệ thống, nhiều nội dung chưa thấy ở sách Kỳ Môn "
              "khác; Xu Yếu là tổng kết của tác giả viết trên cơ sở chiêm nghiệm thực tế.",
              N("XY-T", 5, "自成體系", LOP_HIEU_DIEM)),
            Y("Sách cùng tác giả phê lối bỏ cung giữa, gửi Thiên Cầm sang Khôn 2 và lối cắt bàn bốn tầng xoay vòng (kiểu bàn "
              "xoay) là phép sai.", N("XY-T", 19, "寄坤", LOP_TAC_GIA_TU_NHAN), N("XY-T", 21, "統宗", LOP_TAC_GIA_TU_NHAN)),
        ],
        "cach_doan": [
            Y("Trước xem bốn cung \"khai đoan chủ khách\": can giờ; Thiên Ất (Trực Phù thiên bàn, bên khách); Địa Ất (Trực "
              "Phù địa bàn, bên chủ); Thái Ất (Trực Sử, người đứng giữa). Sau xem cung năm mệnh và cung dụng thần.",
              N("MP-LD", 8, "地乙"), N("XY-T", 22, "太乙")),
            Y("Người phục bàn sách Chỉ Quy tả: hệ Minh pháp đoán bằng ba Ất, bốn cung, lục thân, dụng thần.",
              N("CQ", 245, "鸣法", LOP_LKL)),
        ],
        "hop_viec": [
            Y("Việc có hai bên đối nhau: sách dạy xem chủ khách và lòng người đứng giữa (Trực Sử với can giờ) khi hai bên "
              "đối trận.", N("MP-LD", 8, "两军")),
            Y("Phần Dụng thần nêu dụng thần theo từng loại việc; máy lập các mục này cùng mục việc thường nhật (tạp sự) của Xu Yếu (thời "
              "tiết, công danh, kiện tụng, cầu tài, bệnh, tìm vật, người đi…).",
              N("MP-LD", 10, "用神"), N("XY-H", 16, "雜事")),
        ],
        "gioi_han": [
            Y("Bản sách chủ đạo trong dự án chỉ có thiên 1–6; thiếu ba thiên cuối (Biến can, Chu du, Chiêm pháp). Phần này "
              "máy dùng bài giảng 2024 và gắn nhãn \"người giảng\"; sẽ đối chiếu lại khi có bản đủ.",
              N("MP-LD", 2, "周游")),
            Y("Phép Tam truyền: Xu Yếu dẫn về sách Diễn Tượng, dự án chưa có bản đủ nên máy chưa hỗ trợ.",
              N("XY-T", 23, "三傳")),
        ],
        "sach_khong_noi": [
            "Sách không so độ đúng của Minh pháp với Chuyển bàn hay Phi bàn Chỉ Quy theo từng loại việc; chỉ có lời tác giả "
            "rằng các sách khác lẫn lộn và phê lối bàn xoay.",
        ],
    },
]

SO_SANH = {
    "loi_du_an": "Ba phương pháp khác nhau ở cách bàn chạy và chỗ nhìn khi đoán. Mỗi sách bênh phép của mình; dự án không "
                 "xếp hạng. Cả ba đều xem được việc đời thường; chọn một pháp theo sách và lối đọc bàn mình quen, rồi giữ một pháp "
                 "cho một lần xem.",
    "y": [
        Y("Người phục bàn sách Chỉ Quy tả khác biệt cách đoán: Chuyển bàn xem can giờ, can ngày và cung dụng thần; Minh pháp "
          "xem ba Ất, bốn cung, lục thân, dụng thần; Chỉ Quy chỉ xem hai cung Trực Phù, Trực Sử, thỉnh thoảng xem cung "
          "dụng thần.", N("CQ", 245, "断卦原则", LOP_LKL)),
    ],
    "khong_ghep": "Máy không trộn kết luận của hai hệ trên cùng một bàn, và không cho đoán Minh pháp trên bàn xoay.",
}


# ───────────────────────────── 2. Chọn thời điểm lập bàn ─────────────────────────────

THOI_DIEM = [
    {
        "ma": "hoi_viec",
        "ten": "Có người đến hỏi (gặp mặt, gọi điện, nhắn tin)",
        "lam_the_nao": "Lập bàn theo giờ người ấy hỏi (cục hỏi việc). Đây là cách các ví dụ trong sách dùng nhiều nhất.",
        "y": [
            Y("Bước lập bàn lấy can chi của giờ lúc hỏi việc.", N("TKCM", 110, "问事时")),
            Y("Ví dụ trong sách lập bàn ngay theo giờ người kia gọi điện, giờ hỏi việc.", N("TKCM", 199, "问事时辰起局")),
            Y("Minh pháp: người đến hỏi việc cầu mưu thì xem sinh khắc giữa can giờ và năm mệnh.", N("MP-LD", 8, "时干")),
            Y("Sách Khai Ngộ Chi Môn (cùng tác giả) ghi một cục hỏi việc thấy được cả việc gần lẫn việc xa (hai năm sau).",
              N("KNCM", 270, "问事局")),
        ],
        "may": "Nhập ngày giờ lúc hỏi.",
    },
    {
        "ma": "su_phat",
        "ten": "Lấy lúc sự việc xảy ra hoặc bắt đầu",
        "lam_the_nao": "Việc đã xảy ra: Khai Ngộ Chi Môn lập thêm bàn theo lúc sự việc diễn ra (cục sự phát), xem cùng cục hỏi việc; Chỉ Quy xem bàn lập theo giờ của chính việc.",
        "y": [
            Y("Sách Khai Ngộ Chi Môn (cùng tác giả) dùng song song cục hỏi việc và cục sự phát (lấy lúc sự việc xảy ra) cho cùng một việc.",
              N("KNCM", 193, "事发局")),
            Y("Đoán thi đấu: cục hỏi việc lấy can giờ địa bàn là đội chủ, can giờ thiên bàn là đội khách; cục sự phát lấy "
              "can ngày theo cách tương tự.", N("KNCM", 200, "问事局"), N("KNCM", 201, "日干")),
            Y("Muốn biết việc nhậm chức, dựng nhà, xây cất… về sau thế nào thì xem bàn lập theo giờ của chính việc ấy.",
              N("CQ", 26, "到任时日")),
        ],
        "may": "Mục thể thao cho chọn cục hỏi việc hay cục sự phát; mục khác nhập lúc sự việc như nhập giờ thường.",
    },
    {
        "ma": "khoi_su",
        "ten": "Việc lớn có lúc khởi đầu rõ (lên đường, khai trương, nhậm chức…)",
        "lam_the_nao": "Lấy lúc khởi đầu làm gốc lập bàn.",
        "y": [
            Y("Chỉ Quy lấy ngày giờ xuất quân, lên ngựa, đóng trại làm khởi đầu để xem thắng bại; việc người thì tùy lúc mà "
              "lập bàn.", N("CQ", 28, "出师")),
        ],
        "may": "Nhập ngày giờ khởi sự.",
    },
    {
        "ma": "do_vat",
        "ten": "Xem về một đồ vật",
        "lam_the_nao": "Lấy lúc có được vật hoặc lúc vừa nhìn thấy vật.",
        "y": [Y("Chỉ Quy lấy ngày giờ có được vật, hoặc lúc vừa thấy vật, để biết vật bền hay hỏng, bị mất lúc nào.",
                N("CQ", 28, "方见之时"))],
        "may": "Nhập ngày giờ đó.",
    },
    {
        "ma": "mot_lan",
        "ten": "Chỉ lập một lần cho một việc",
        "lam_the_nao": "Lòng đã định thì lập một bàn; không lập đi lập lại hay đổi cách lấy giờ để tìm bàn vừa ý.",
        "y": [Y("Chỉ Quy dặn: lấy cái này rồi lại lấy cái kia thì lòng chưa định, cát hung không nghiệm.",
                N("CQ", 28, "心未定"))],
        "may": None,
    },
    {
        "ma": "tu_xem",
        "ten": "Tự xem cho mình",
        "lam_the_nao": "Lấy lúc trong lòng mình khởi ý muốn hỏi; điềm bắt gặp ngay lúc ấy cũng dùng làm ứng được.",
        "y": [Y("Chỉ Quy: tiếng động, sự vật vừa bắt gặp đều có thể lấy làm ứng, cốt ở lúc lòng mình vừa động, biến thông mà "
                "dùng.", N("CQ", 28, "吾心一动"))],
        "may": "Nhập ngày giờ lúc khởi ý.",
    },
    {
        "ma": "so_dem",
        "ten": "Đổi điềm lạ, số đếm thành giờ",
        "lam_the_nao": "Sách Kỳ Môn Chỉ Quy có phép đổi số tiếng, số vật bắt gặp thành một giờ can chi để lập bàn.",
        "y": [Y("Chỉ Quy: một tiếng, một vật là giờ Tý, hai là Sửu…; số lớn thì quay vòng sang giờ Tý thứ hai, thứ ba.",
                N("CQ", 28, "丙子"))],
        "may": "Máy chưa hỗ trợ: bàn của máy lập từ ngày giờ lịch, không nhận một giờ can chi rời.",
    },
    {
        "ma": "chon_gio",
        "ten": "Chọn giờ để làm việc (ký kết, khai trương, xuất hành…)",
        "lam_the_nao": "Lập bàn cho từng giờ dự kiến rồi xem theo các điều sách dặn dưới đây.",
        "y": [
            Y("Việc gấp không kịp chọn thì đi theo phương Trực Phù; việc thong thả thì chọn giờ và phương.",
              N("TKCM", 167, "急则从神"), N("KNCM", 155, "缓从门")),
            Y("Chọn giờ: tránh giờ Ngũ bất ngộ (can giờ khắc can ngày, cùng âm hoặc cùng dương) và giờ can giờ nhập mộ.",
              N("TKCM", 167, "五不遇时")),
            Y("Chọn phương: tránh các cách xấu (tam kỳ nhập mộ, lục nghi kích hình…); tốt nhất là phương có tam kỳ Ất, Bính, "
              "Đinh gặp cát môn Khai, Hưu, Sinh. Thần Kỳ Chi Môn cho cát môn quan trọng hơn tam kỳ.", N("TKCM", 168, "三奇")),
            Y("Năm giờ dương (ngũ dương thời: can giờ Giáp, Ất, Bính, Đinh, Mậu) lợi làm khách, hợp đi xa, cầu tài, nhậm chức, cưới gả…; năm giờ "
              "âm (ngũ âm thời: Kỷ, Canh, Tân, Nhâm, Quý) lợi làm chủ, nên giữ.", N("TKCM", 171, "五阳时"), N("CQ", 23, "五阳")),
            Y("Sách Khai Ngộ Chi Môn (cùng tác giả): chọn giờ tránh Ngũ bất ngộ, cố không dùng giờ âm; chọn ngày tránh ngày can khắc chi "
              "(chế nhật) và chi khắc can (phạt nhật).", N("KNCM", 155, "五阴时")),
            Y("Xu Yếu (Minh pháp): xuất hành phải chọn đúng giờ, xét phương sẽ đến với cung năm mệnh, sinh phù mình là tốt.",
              N("XY-H", 62, "出行")),
            Y("Giờ tốt phương tốt chỉ là tận dụng thời cơ, không chắc chắn đưa đến kết quả tốt.", N("TKCM", 173, "相对")),
        ],
        "may": "Máy chưa có công cụ dò giờ tốt trong ngày; mỗi lần lập một bàn cho một giờ. Phần chọn ngày (cần bàn theo ngày, "
               "vd Xu Yếu dạy chọn ngày giờ xây dựng, cưới gả bằng hai cục ngày và giờ) ngoài phạm vi bản 1.",
        "nguon_ngoai": [N("XY-H", 13, "造葬")],
    },
    {
        "ma": "gio_dia_phuong",
        "ten": "Giờ địa phương, múi giờ",
        "lam_the_nao": "Lập theo giờ nơi xem, không theo giờ của nước khác.",
        "y": [
            Y("Sách Khai Ngộ Chi Môn (cùng tác giả): không nhất loạt dùng giờ Bắc Kinh mà lấy giờ địa phương nơi xem; học viên ở Nhật, Mỹ, "
              "Hà Lan, Pháp lập theo giờ địa phương thấy đúng. Ở Nam bán cầu (vd Úc) tác giả nói là vấn đề khác, chưa bàn.",
              N("KNCM", 408, "当地的时间")),
        ],
        "may": "Máy mặc định lấy giờ đồng hồ nơi xem (sách chủ đạo không nêu; dự án chọn tạm). Có thể chọn giờ "
               "chân thái dương (theo bóng mặt trời tại nơi xem); chế độ chuyên sâu còn có giờ địa phương trung bình. Phép tính "
               "(không phải lời sách): mỗi độ kinh lệch 4 phút; Hà Nội (khoảng 105,8° Đông) dùng giờ UTC+7 (kinh tuyến "
               "105°) nên giờ địa phương trung bình sớm hơn giờ đồng hồ khoảng 3 phút. Giờ chân thái dương "
               "cộng thêm phần bóng mặt trời đi nhanh hay chậm theo mùa (chậm nhất khoảng 14 phút giữa tháng 2, nhanh nhất khoảng 16 phút "
               "đầu tháng 11). Nơi có giờ mùa hè thì nhập giờ đã trừ phần mùa hè.",
    },
    {
        "ma": "ranh_gioi_ngay",
        "ten": "Giờ Tý và ranh giới ngày",
        "lam_the_nao": "Từ 23:00 đã sang giờ Tý của ngày hôm sau (trụ ngày đổi).",
        "y": [Y("Thần Kỳ Chi Môn tính giờ Tý từ 23 giờ đến 1 giờ.", N("TKCM", 109, "子时"))],
        "may": "Máy đổi ngày từ 23:00. Có lối đổi ngày từ 00:00, máy chưa hỗ trợ.",
    },
    {
        "ma": "sat_giao_tiet",
        "ten": "Lúc gần giờ giao tiết khí",
        "lam_the_nao": "Cục đổi đúng lúc giao tiết; thời điểm sát giờ giao tiết thì bàn dễ khác nhau giữa các lịch.",
        "y": [Y("Lấy đúng giờ giao tiết khí làm gốc định cục.", N("MP-LD", 2, "交气正时"))],
        "may": "Máy báo cảnh báo khi thời điểm cách giờ giao tiết dưới 2 phút.",
    },
    {
        "ma": "gio_giap",
        "ten": "Hỏi vào giờ Giáp",
        "lam_the_nao": "Theo Thần Kỳ Chi Môn, giờ Giáp (đầu mỗi tuần mười giờ) thì môn, sao, Trực Phù đều ở yên chỗ cũ (phục ngâm); vẫn lập bàn như thường và đọc theo cách phục ngâm.",
        "y": [Y("Thần Kỳ Chi Môn: phàm giờ Lục Giáp, môn, sao, phù đều phục ngâm; phục ngâm lợi chủ không lợi khách, chủ chậm.",
                N("TKCM", 163, "六甲之时"))],
        "may": None,
    },
]

THOI_DIEM_CHUA_CO_NGUON = [
    "Minh pháp chọn giờ hành sự: chưa tìm thấy trong phần sách chủ đạo đang có (thiên 1–6) và bài giảng 2024 (đã dò "
    "các chữ \"chọn giờ\", \"chọn ngày\" trong chữ gốc); Xu Yếu có câu xuất hành (quyển hạ, trang 62 bản PDF) và chọn ngày giờ xây dựng, cưới gả bằng "
    "hai cục ngày và giờ (trang 13–14 bản PDF, cần bàn theo ngày).",
    "Phi bàn Chỉ Quy: không có mục riêng dạy cách chọn thời điểm lập bàn ngoài đoạn Lâm cơ biến dụng (trang 28 bản PDF) và "
    "các câu xem giờ của việc (trang 26 bản PDF).",
]


# ───────────────────────────── 3. Khái niệm cốt lõi ─────────────────────────────

KHAI_NIEM = [
    {"ma": "chu_khach", "ten": "Chủ – khách", "han": "主客",
     "giai": "Hai phía của một việc. Bên tĩnh, ở yên, ra tay sau, giữ thế thủ là chủ; bên động, ra tay trước, chủ động tìm "
             "đến là khách. Trên bàn, thiên bàn (xoay theo giờ) là khách, địa bàn (đứng yên cả cục) là chủ. Chủ khách không "
             "cố định: tùy việc mà đổi, ví như đem quân đi đánh thì ta là khách.",
     "nguon": [N("TKCM", 171, "静者为主"), N("CQ", 26, "主客"), N("XY-T", 21, "靜是主"), N("MP-LD", 8, "地盘值符为主")]},
    {"ma": "dung_than", "ten": "Dụng thần", "han": "用神",
     "giai": "Ký hiệu trên bàn được chọn để đại diện cho người hay việc đang xem (vd can ngày là người hỏi, can giờ là việc, "
             "Khai môn là cơ quan, lãnh đạo; Sinh môn là người buôn bán, nhà cửa, tiền lãi). Một việc có thể có nhiều dụng thần để xem từ nhiều phía. Mỗi "
             "hệ chọn dụng thần theo sách của mình; máy lấy theo mục việc người dùng chọn.",
     "nguon": [N("TKCM", 175, "用神"), N("TKCM", 176, "利息"), N("TKCM", 177, "多重性"), N("MP-LD", 10, "用神")]},
    {"ma": "truc_phu_truc_su", "ten": "Trực Phù – Trực Sử", "han": "值符 · 值使",
     "giai": "Trong mỗi tuần mười giờ, sao ở cung của can đầu tuần (tuần thủ) trên địa bàn là Trực Phù, môn ở cung đó là "
             "Trực Sử; Trực Phù theo can giờ mà đi, Trực Sử theo giờ mà chạy. Sách Chỉ Quy ví Phù như ấn tín, Sử như "
             "người cầm chức đi làm việc, hai thứ không rời nhau.",
     "nguon": [N("TKCM", 110, "值使"), N("CQ", 22, "值符"), N("CQ", 26, "得使")]},
    {"ma": "tuan_thu", "ten": "Tuần thủ (đầu tuần)", "han": "旬首",
     "giai": "Sáu mươi giờ can chi chia làm sáu tuần, mỗi tuần mười giờ mở đầu bằng một giờ Giáp (Giáp Tý, Giáp Tuất…). Giờ "
             "đang xem thuộc tuần nào thì tuần thủ là giờ Giáp ấy; Giáp ẩn dưới một trong sáu nghi Mậu, Kỷ, Canh, Tân, Nhâm, Quý (vd Giáp Tý ẩn dưới Mậu).",
     "nguon": [N("TKCM", 110, "旬首"), N("TKCM", 112, "旬首")]},
    {"ma": "cuc", "ten": "Cục, âm độn – dương độn, tam nguyên", "han": "局 · 阴遁 阳遁 · 三元",
     "giai": "Cục là cách bày kỳ nghi trên địa bàn, đánh số 1–9. Sau Đông chí dùng dương độn (đi thuận), sau Hạ chí dùng âm "
             "độn (đi nghịch). Mỗi tiết khí chia ba nguyên (thượng, trung, hạ), mỗi nguyên danh nghĩa năm ngày một số cục; theo phép Tháo Bổ, "
             "nguyên sát giờ giao tiết có thể ngắn hơn.",
     "nguon": [N("CQ", 17, "阳遁"), N("CQ", 18, "上元"), N("MP-LD", 2, "三元")]},
    {"ma": "thao_bo", "ten": "Tháo Bổ (Chiết Bổ)", "han": "拆补 · 折补",
     "giai": "Phép định cục bám đúng giờ giao tiết khí: tiết nào dùng cục của tiết ấy, nguyên xác định theo ngày đầu nguyên "
             "(phù đầu: ngày Giáp, Kỷ), không dùng siêu thần, tiếp khí, đặt nhuận. Cả ba sách chủ đạo đều dùng phép này.",
     "nguon": [N("TKCM", 445, "拆补法"), N("CQ", 245, "折补", LOP_LKL), N("MP-LD", 2, "折补之局")]},
    {"ma": "ba_tang_ban", "ten": "Thiên bàn, địa bàn, nhân bàn, thần bàn", "han": "天盘 · 地盘 · 人盘 · 神盘",
     "giai": "Địa bàn là chỗ cung quái đứng yên, bày kỳ nghi theo cục. Thiên bàn là sao (và kỳ nghi theo sao) đổi chỗ mỗi "
             "giờ. Nhân bàn là tám (hoặc chín) môn. Thần bàn là các thần. Đất tĩnh, trời động nên thường lấy địa bàn làm "
             "chủ, thiên bàn làm khách.",
     "nguon": [N("CQ", 24, "三盘"), N("TKCM", 171, "地盘为主")]},
    {"ma": "nien_menh", "ten": "Năm mệnh", "han": "年命",
     "giai": "Can năm sinh của người được xem, tìm cung của can ấy trên bàn để xem người đó gặp gì. Người sinh năm Giáp thì tìm "
             "nghi mà Giáp ấy ẩn dưới (vd Giáp Tý tìm Mậu). Sách khuyên đoán việc người nên xem thêm năm mệnh ngoài can năm, "
             "tháng, ngày, giờ của lúc lập bàn.",
     "nguon": [N("TKCM", 178, "年命"), N("MP-LD", 8, "年命")]},
    {"ma": "am_can", "ten": "Ám can", "han": "暗干",
     "giai": "Lớp can ẩn bày thêm trên bàn (phi bàn). Người phục bàn sách Chỉ Quy đếm ám can được dùng ở 15/25 ví dụ và "
             "nói lối chuyển bàn thường không xem. Xu Yếu dặn đoán ứng kỳ xa thì lấy can ám, gần thì lấy kỳ nghi địa bàn.",
     "nguon": [N("CQ", 245, "暗干", LOP_LKL), N("XY-T", 83, "暗")]},
    {"ma": "tam_ky_cat_mon", "ten": "Tam kỳ, cát môn", "han": "三奇 · 吉门",
     "giai": "Tam kỳ là ba can Ất, Bính, Đinh; cát môn là ba môn Hưu, Khai, Sinh. Kỳ gặp môn tốt là chỗ tốt để làm việc; "
             "có môn mà không có kỳ vẫn dùng được, có kỳ mà không có môn thì chưa phải chỗ tốt.",
     "nguon": [N("TKCM", 168, "得门不得奇"), N("CQ", 23, "休开生")]},
    {"ma": "kich_hinh", "ten": "Lục nghi kích hình", "han": "六仪击刑",
     "giai": "Theo Thần Kỳ Chi Môn: nghi của Trực Phù trên thiên bàn đến cung mà chi của nó bị hình (vd Giáp Tý Mậu đến "
             "cung Chấn: Tý hình Mão). Sách cho là rất xấu, động thì có tai thương.",
     "nguon": [N("TKCM", 161, "六仪击刑"), N("CQ", 22, "击刑")]},
    {"ma": "nhap_mo", "ten": "Nhập mộ", "han": "入墓",
     "giai": "Can hay kỳ rơi vào cung chứa \"mộ\" của nó (vd Bính hỏa vào cung Càn có Tuất). Như bị chôn lấp: việc tốt không "
             "tốt được, việc xấu cũng không xấu hẳn, chủ không có sức. Thần Kỳ Chi Môn gọi riêng là thời can nhập mộ khi can giờ trên thiên bàn đến cung mộ của nó; chọn giờ "
             "nên tránh.",
     "nguon": [N("TKCM", 161, "三奇入墓"), N("TKCM", 162, "时干入墓"), N("CQ", 22, "入墓"), N("XY-T", 57, "墓庫")]},
    {"ma": "khong_vong", "ten": "Không vong (tuần không)", "han": "空亡 · 旬空",
     "giai": "Mỗi tuần mười can chỉ đi với mười chi, còn thừa hai chi gọi là không vong (vd tuần Giáp Tý không Tuất, Hợi). "
             "Xu Yếu tả không vong là hư, không chắc thật: mưu việc khó thành, cầu không được; gặp xung hoặc được lấp đầy thì "
             "hết rỗng.",
     "nguon": [N("CQ", 20, "旬空"), N("TKCM", 71, "戌亥空"), N("XY-T", 57, "空亡虛詐"), N("XY-T", 58, "空")]},
    {"ma": "mon_buc", "ten": "Môn bức (môn khắc cung)", "han": "门迫",
     "giai": "Môn khắc cung nó đứng (vd Kinh, Khai thuộc kim ở cung Chấn, Tốn thuộc mộc). Cát môn phạm môn bức thì việc tốt "
             "không thành; hung môn phạm môn bức thì họa nặng thêm. Cung khắc môn gọi là chế, không gọi là bức.",
     "nguon": [N("TKCM", 162, "门迫"), N("CQ", 23, "门制其宫")]},
    {"ma": "phuc_phan_ngam", "ten": "Phục ngâm, phản ngâm", "han": "伏吟 · 反吟",
     "giai": "Phục ngâm: sao, môn, Trực Phù nằm yên ở cung gốc của mình — chủ chậm, lợi chủ không lợi khách. Phản ngâm: rơi "
             "vào cung đối diện cung gốc — chủ nhanh, lặp lại, lợi khách không lợi chủ.",
     "nguon": [N("TKCM", 163, "伏吟"), N("TKCM", 164, "反吟"), N("CQ", 22, "伏吟")]},
    {"ma": "ngu_bat_ngo", "ten": "Giờ Ngũ bất ngộ", "han": "五不遇时",
     "giai": "Giờ mà can giờ khắc can ngày, cùng dương hoặc cùng âm (vd ngày Giáp giờ Canh Ngọ). Sách cho là giờ rất xấu để "
             "làm việc; khi đoán thì việc nhiều trắc trở nhưng còn phải xem cả bàn.",
     "nguon": [N("TKCM", 165, "五不遇时"), N("CQ", 22, "五不遇时")]},
    {"ma": "than_mon", "ten": "Gấp theo thần, thong thả theo môn", "han": "急则从神 · 缓则从门",
     "giai": "Việc gấp không kịp chọn thì đi theo phương có Trực Phù; việc thong thả thì chọn giờ có cát môn, tam kỳ và "
             "phương tốt.",
     "nguon": [N("TKCM", 167, "急则从神"), N("CQ", 23, "急从神兮缓从门")]},
    {"ma": "tam_at", "ten": "Ba Ất (Minh pháp)", "han": "天乙 · 太乙 · 地乙",
     "giai": "Riêng Minh pháp: Thiên Ất là Trực Phù thiên bàn (bên khách), Địa Ất là Trực Phù địa bàn (bên chủ), Thái Ất là "
             "Trực Sử (người đứng giữa). Cùng can giờ là bốn cung xem đầu tiên.",
     "nguon": [N("MP-LD", 8, "天乙"), N("XY-T", 22, "太乙")]},
    {"ma": "cat_hung_tuong_doi", "ten": "Cát hung là tương đối", "han": "吉凶相对",
     "giai": "Cách hung nhiều hơn cách cát, nhưng cát hung không tuyệt đối, nhiều việc vừa cát vừa hung. Không nên thấy một "
             "cách xấu là kết luận xấu; máy cũng chỉ liệt kê câu sách áp được, không cộng điểm cát hung.",
     "nguon": [N("TKCM", 173, "相对")]},
]


def huong_dan_json() -> dict:
    """Khối hướng dẫn cho web (danh_muc_json()["huong_dan"]): {phien_ban, nhan, phuong_phap[], so_sanh, thoi_diem[],
    thoi_diem_chua_co_nguon[], khai_niem[]}. Bản sao sâu: người gọi sửa không ảnh hưởng bảng gốc."""
    return copy.deepcopy({
        "phien_ban": PHIEN_BAN_HUONG_DAN,
        "nhan": NHAN,
        "phuong_phap": PHUONG_PHAP,
        "so_sanh": SO_SANH,
        "thoi_diem": THOI_DIEM,
        "thoi_diem_chua_co_nguon": THOI_DIEM_CHUA_CO_NGUON,
        "khai_niem": KHAI_NIEM,
    })


_CHUA = object()


def moi_nguon(x=_CHUA):
    """Mọi khối nguồn trong hướng dẫn (cho test)."""
    x = huong_dan_json() if x is _CHUA else x
    if isinstance(x, dict):
        if "khoa_tra" in x and "tr_pdf" in x:
            yield x
            return
        for v in x.values():
            yield from moi_nguon(v)
    elif isinstance(x, list):
        for v in x:
            yield from moi_nguon(v)

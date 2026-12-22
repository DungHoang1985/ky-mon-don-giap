"""Mục dụng thần CQ quyển 32 (L5c, tr.pdf 184–194; đoạn phú ở kmdg/l5_vu_hau_32.py): dữ liệu của bảng MUC (gói l5_dung_than).

Tách nguyên văn khỏi l5_dung_than.py 05/12/2026 (Đợt 3 audit); thứ tự ghép vào MUC ở __init__.py.
"""
from .kieu import C, K, Muc, NGAY_ANH


# ===================== L5c quyển 32 (tr.pdf 184–194): 武侯玄机赋上篇 「八将会门」 =====================
# Kế hoạch KE_HOACH_L5C_PHI_BAN.md (anh Dũng duyệt 08/11/2026); dữ liệu 64 đoạn ở l5_vu_hau_32 (lượt 1a: 32 đoạn 值符, 腾蛇,
# 太阴, 六合; lượt 1b: 32 đoạn 白虎, 玄武, 九地, 九天; xem ảnh 09/11/2026). Mỗi chủ đề một mục; mỗi đoạn × chủ đề một câu chính, mã DT-<chủ đề>-<tướng><môn>.
Q32 = "L5c-32"
NGAY_ANH[Q32] = "09/11/2026"
MA_MUC_32 = {"TT": "DT-TT", "XB": "DT-XB", "ZJ": "DT-ZJ", "KJ": "DT-KJ", "BU": "DT-BU"}
VAI_32 = {"将": "duong_tuong_tai:值使", "使": "值使"}
# Câu phụ: vế có điều kiện trên bàn, xét ở cung Trực Sử (cung tướng hội môn; tôi tự chọn). 有奇 / 无奇 = 得奇 cả ba lớp
# (QU-06); can kỳ nêu tên (丙奇, 丁奇, 乙奇) không nói lớp → thiên bàn (QU-01); sao = sao thiên bàn ở cung (QU-02).
# 「有奇」 gặp 凶格 do kỳ tạo ra thì không tính (anh Dũng duyệt 09/11/2026, ô tích): ví dụ tr.pdf 194 「如遇奇可进山谷，系丁加癸
# 凶格，不可进也」, 「如有奇可救，系凶格无救」, 「余仿此」. 凶格 do kỳ = can kỳ ở trên hoặc dưới trong cách can gặp can, hoặc kỳ vào mộ:
# 青龙逃走 乙加辛, 白虎猖狂 辛加乙, 螣蛇妖矫 癸加丁, 朱雀投江 丁加癸, 太白火荧 庚加丙, 荧入太白 丙加庚, 三奇入墓. Áp cả 5 mục;
# 「无奇」 không đổi (vẫn có kỳ trên bàn, sách chỉ nói 「无救」).
HUNG_KY = frozenset({"L4-HC-01", "L4-HC-02", "L4-HC-03", "L4-HC-04", "L4-HC-05", "L4-HC-06", "L4-HC-20"})
DIEU_KIEN_PHU = {
    "奇": (("dac_ky", "使"), (K, ("hung_cach", "使", (), HUNG_KY))), "无奇": ((K, ("dac_ky", "使")),),
    **{c: (("thien_can", "使", frozenset(c)),) for c in "乙丙丁"},
    "无丙": ((K, ("thien_can", "使", frozenset("丙"))),),
    **{s: (("sao_o", "使", frozenset(s)),) for s in "英辅蓬冲心任"},
    **{"无" + s: ((K, ("sao_o", "使", frozenset(s))),) for s in "英蓬"},
    # 「有丁奇加坎」 (白虎会伤门, lượt 1b): 丁 thiên bàn ở cung Trực Sử và cung đó là 坎 1 (tôi tự chọn)
    "丁坎": (("thien_can", "使", frozenset("丁")), ("cung", "使", frozenset({1}))),
}
GC_32 = ("Vai: tướng = 8 tướng 阳将 ở cung Trực Sử theo V31 (yếu tố 'duong_tuong_tai:值使'), môn = môn Trực Sử; căn cứ tr.pdf 194 "
         "「八将会门，是值使门会八将也。取用天盘，不用地盘」 và ví dụ 「假如阳二局乙庚日戊寅时，甲戌值符加三宫，伤门值使加七宫，上临腾蛇，"
         "是腾蛇会伤门…余仿此」 (đoạn cuối quyển 32, xem ảnh 09/11/2026; ảnh 「系丁加癸凶格」, OCR rớt 凶). Mỗi bàn ứng nhiều nhất một tổ hợp tướng × môn. Câu chính (mã "
         "DT-<chủ đề>-<tướng><môn>) = cả lời chủ đề trong chú (văn xuôi) của đoạn; câu phụ (thêm hậu tố) = vế có điều kiện "
         "trên bàn, xét ở cung Trực Sử (tôi tự chọn). Câu phụ 「有奇」 không tính khi cung Trực Sử có 凶格 do kỳ (HUNG_KY; ví dụ tr.pdf 194 「系丁加癸凶格，不可进也」, 「系凶格无救」; anh Dũng duyệt 09/11/2026). Tên mục do tôi đặt: sách không có tiêu đề riêng cho 5 chủ đề")


def _muc_32():
    from ..l5_vu_hau_32 import CHU_DE, DOAN_32
    cau = {k: [] for k in CHU_DE}
    for tuong, mon, cd, phu in DOAN_32:
        goc = (("la", "将", (f"than:{tuong}",)), ("la", "使", (f"mon:{mon}",)))
        for k, (loi, khoa, tr, gc) in cd.items():
            cau[k].append(C(f"{MA_MUC_32[k]}-{tuong}{mon}", goc, loi, khoa, tr, gc))
        for k, hau_to, loi, khoa, tr, gc in phu:
            cau[k].append(C(f"{MA_MUC_32[k]}-{tuong}{mon}-{hau_to}", goc + DIEU_KIEN_PHU[hau_to], loi, khoa, tr, gc))
    return [Muc(MA_MUC_32[k], f"八将会门占{ten}", 184, dict(VAI_32), tuple(cau[k]), "武侯玄机赋上篇", dot=Q32, ghi_chu=GC_32)
            for k, ten in CHU_DE.items()]


DS = _muc_32()

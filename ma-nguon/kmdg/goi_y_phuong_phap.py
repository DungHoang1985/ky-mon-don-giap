# -*- coding: utf-8 -*-
"""Gợi ý phương pháp theo việc hỏi (lượt LL-1, anh Dũng yêu cầu 08/12/2026: "Mục gợi ý áp dụng phương pháp phi bàn, chuyển
bàn hay minh pháp cần có gợi ý cụ thể luôn theo việc cần hỏi").

Người dùng chọn VIỆC HỎI (lời thường, đời nay) → web gợi ý lập bàn theo phương pháp nào, mục nào của mỗi phương pháp xem
được việc ấy, cần nhập thêm gì.

Quy tắc gợi ý LL-PP-02 (bản 2, sau kiểm toán Gemini 08/12/2026, bao-cao/kiem-toan-ai/2026-12-08-goi-y-phuong-phap/XU-LY.md),
máy tính từ bảng, không ai chấm tay:
  1. Ba bậc khớp của mục với việc hỏi: `truc_tiep` (mục viết đúng việc này), `co` (cùng việc nhưng viết theo bối cảnh xưa,
     người dùng phải tự quy đổi: thi Hương, nô tỳ bỏ trốn, làm mạc khách…), `gan` (mục liên quan gần). Chỉ xét bậc cao nhất
     mà ít nhất một hệ có.
  2. Điểm độ phủ của mỗi hệ = tổng các mục ở bậc ấy, mỗi mục tính min(số câu, 20) (Phi bàn, Chuyển bàn: câu sách; Minh pháp:
     số quy tắc, không nhân theo số nhánh kết quả). Trần 20 để một bảng tra tổ hợp (tám tướng × tám môn…) không lấn cả việc.
  3. Hệ điểm cao nhất được gợi ý; hệ nào đạt từ 80% điểm ấy trở lên thì đồng gợi ý (không dùng thứ tự cố định để phân hòa).
Đây là gợi ý theo độ phủ của sách, KHÔNG phải xếp hạng độ đúng: ba sách không tự so độ đúng theo từng việc (huong_dan.SO_SANH),
dự án không xếp hạng (anh Dũng dặn 07/12/2026).

Bảng `VIEC_HOI` là bảng gán tay (Claude lập 08/12/2026, sửa theo kiểm toán); mỗi mục của ba hệ nằm trong ít nhất một việc
hỏi (tests/test_goi_y_phuong_phap.py).
"""
from __future__ import annotations

import copy

PHUONG_PHAP_THU_TU = ("phi_ban", "chuyen_ban", "minh_phap")
TEN_PP = {"phi_ban": "Phi bàn", "chuyen_ban": "Chuyển bàn", "minh_phap": "Minh pháp"}
BAC = ("truc_tiep", "co", "gan")
TRAN_MUC = 20
NGUONG_DONG = 0.8

NHAN_GOI_Y = ("Gợi ý chỉ dựa vào chỗ sách của từng phương pháp có viết sẵn về việc bạn hỏi (có mục riêng, bao nhiêu câu đoán), "
              "không phải phương pháp nào đúng hơn: ba phương pháp là ba trường phái khác nhau. Với một việc, chọn một phương "
              "pháp và giữ nguyên cho cả lần xem.")

GC_Y_TE = "Chỉ để tham khảo theo sách cổ, không thay việc khám và chữa bệnh."
GC_NGHI_OAN = "Không dùng kết quả để quy kết hay nghi oan cho ai."
GC_CO = "Mục viết theo đời sống xưa; giữ để tham khảo."


def _v(ma, ten, vi_du, phi_ban=(), chuyen_ban=(), minh_phap=(), ghi_chu=None, ca_nhan=True):
    """Mỗi phần tử của phi_ban/chuyen_ban/minh_phap: "MÃ" (trực tiếp), "^MÃ" (cùng việc, bối cảnh xưa), "~MÃ" (gần).
    ca_nhan=False: việc không gắn với một người (thời tiết, quân sự…), không hỏi năm sinh."""
    return {"ma": ma, "ten": ten, "vi_du": vi_du, "muc": {"phi_ban": list(phi_ban), "chuyen_ban": list(chuyen_ban),
                                                       "minh_phap": list(minh_phap)}, "ghi_chu": ghi_chu, "ca_nhan": ca_nhan}


VIEC_HOI = [
    # Sức khỏe, gia đình
    _v("benh", "Bệnh tật, sức khỏe", "Bệnh này lành hay dữ? Bao giờ khỏi? Mắc bệnh gì? Nên mời thầy thuốc nào?",
       ["DT-BE", "DT-BJ", "DT-BY", "DT-QI", "DT-HB"], ["DB-JB"], ["MP-BB"], GC_Y_TE),
    _v("thai_san", "Mang thai, sinh nở", "Có thai không? Trai hay gái? Ngày nào sinh? Mẹ con có yên không?",
       ["DT-YS", "DT-TX", "DT-CM"], ["DB-HT"], [], GC_Y_TE),
    _v("hon_nhan", "Tình yêu, hôn nhân, vợ chồng", "Mối này có thành không? Vợ chồng có hợp không?",
       ["DT-HN", "^DT-NC"], ["DB-HN"], ["MP-HY"]),
    # Học hành, công việc
    _v("thi_cu", "Học hành, thi cử", "Thi có đỗ không? Đỗ cao hay thấp? Xếp loại cuối năm ra sao?",
       ["DT-KC", "DT-SK", "^DT-XH", "^DT-TS", "^DT-DS"], ["DB-KS"], ["MP-GM"]),
    _v("thi_vo", "Thi thể lực, võ thuật", "Kỳ thi võ, thi thể lực có đạt không?",
       ["^DT-WK"], ["^DB-WS"], ["~MP-GM"]),
    _v("viec_lam", "Xin việc, công việc", "Xin vào chỗ này có được không? Nhờ người giới thiệu có được không?",
       ["DT-TC", "^DT-MG", "^DT-SG", "^DT-YY"], ["DB-GZ"], ["~MP-GM", "~MP-MS"]),
    _v("thang_chuc", "Thăng chức, điều chuyển", "Có được đề bạt không? Có bị điều chuyển, giáng chức không?",
       ["DT-ZR", "DT-QG", "DT-WV", "DT-JD", "^DT-DJ", "^DT-CR"], ["~DB-GZ"], ["MP-GM"]),
    _v("cap_tren", "Cấp trên mới thế nào", "Sếp mới về là người thế nào?", ["^DT-XR"]),
    _v("thoi_viec", "Nghỉ việc, chuyển ngành", "Có nên nghỉ việc, đổi nghề không?", ["DT-TY"], ["DB-TY"]),
    # Tiền bạc
    _v("cau_tai", "Cầu tài, kiếm tiền", "Có kiếm được tiền không? Việc làm ăn này có lời không?",
       ["DT-QC", "DT-QM"], ["DB-QT"], ["MP-QC"]),
    _v("muu_viec", "Mưu một việc có thành không", "Kế hoạch này có thành không?",
       ["DT-QM"], ["~DB-QT"], ["MP-MS"]),
    _v("buon_ban", "Buôn bán, mua hàng, bán hàng", "Nhập lô hàng này có lời không? Bán hàng ra có được không?",
       ["DT-MY", "DT-JY", "DT-MH", "DT-TH", "DT-TQ"], ["DB-JY", "DB-MH", "DB-MM"], ["MP-JY"]),
    _v("gia_ca", "Giá cả, thị trường lên hay xuống", "Giá mặt hàng này sắp lên hay xuống?",
       ["~DT-MY", "~DT-JY"], ["~DB-JY"], ["MP-HS"]),
    _v("mo_cua_hang", "Mở cửa hàng, khai trương", "Mở cửa hàng ở đây có làm ăn được không?", ["DT-KD"], ["DB-KD"],
       ghi_chu="Xem việc mở cửa hàng thành hay không; chọn ngày giờ khai trương là việc của phần Trạch nhật."),
    _v("hun_von", "Hùn vốn, góp vốn làm ăn", "Góp vốn với người này có lợi không?", ["DT-HH"], ["DB-HH"], ["~MP-QC"]),
    _v("dau_tu", "Đầu tư tiền vào một việc", "Khoản đầu tư này ra sao?",
       ["~DT-QC", "~DT-HH"], ["DB-TZ"], ["~MP-QC", "~MP-HS"]),
    _v("hop_dong", "Ký hợp đồng, đàm phán với đối tác", "Đối tác có đáng tin không? Ký hợp đồng này có lợi không?",
       ["~DT-JY"], ["~DB-JY", "~DB-HH"], ["~MP-MS"],
       ghi_chu="Ba sách chưa có mục riêng cho việc này; gợi ý dựa vào mục gần (giao dịch, hùn vốn, mưu việc)."),
    _v("vay_tien", "Vay tiền", "Vay có được không?", ["DT-JE"], ["DB-DK"]),
    _v("cho_vay", "Cho vay", "Cho người này vay có đòi lại được không?", ["DT-FZ"], ["DB-FK"]),
    _v("doi_no", "Đòi nợ", "Đi đòi nợ có được không?", ["DT-TZ"], ["DB-TD"], ["MP-TZ"]),
    # Giao tiếp
    _v("nho_va", "Đến nhờ vả, gặp người có quyền", "Đến gặp người này nhờ việc có được giúp không?",
       ["DT-GY", "DT-YG", "^DT-DF"], [], ["~MP-MS"]),
    _v("tham_gap", "Đi thăm, mời khách, người đến", "Đi thăm có gặp không? Người kia có đến không? Có nên nhận lời mời không?",
       ["DT-FR", "DT-FY", "DT-RL", "DT-QK", "DT-LQ"], [], ["MP-LR"]),
    _v("doan_y", "Đoán ý người đến hỏi", "Người đến gặp mình định nói việc gì? Người ấy đang làm gì?", [], [], ["XY-LY"]),
    # Đi lại, tìm kiếm
    _v("di_xa", "Đi xa, đi nước ngoài, đi công tác", "Chuyến đi này tốt hay xấu? Đường thủy, đường bộ có yên không?",
       ["DT-CH", "DT-SL", "DT-DU", "DT-SU", "DT-YD", "^DT-CZ", "^DT-CY", "~DT-JA"], ["DB-CX"], ["MP-LT", "MP-SS"]),
    _v("nguoi_di_xa", "Người đi xa: bao giờ về, có yên không", "Người nhà đi xa bao giờ về? Ở ngoài có yên không?",
       ["DT-GK", "DT-WA", "DT-XW"], ["DB-XR"], ["XY-HN"]),
    _v("nguoi_mat_tich", "Người bỏ đi, đi lạc, mất tích", "Người bỏ đi đang ở phương nào? Có tìm được không?",
       ["DT-ZS", "DT-HF", "DT-ZB", "^DT-NB", "^DT-ZN", "^DT-ZQ"], ["DB-XS"], ["MP-TW"]),
    _v("mat_do", "Mất đồ, mất xe, bị trộm", "Đồ mất có tìm được không? Ai lấy? Giấu ở phương nào?",
       ["DT-SW", "DT-SF", "DT-CF", "DT-HD", "DT-HW", "~DT-ZM"], ["DB-SW"], ["MP-XW", "MP-QT"], GC_NGHI_OAN),
    _v("vat_nuoi", "Vật nuôi đi lạc", "Con vật đi lạc ở phương nào? Có tìm lại được không?",
       ["DT-LX", "DT-NY", "^DT-ZM"], ["~DB-SW"], ["XY-ZT"]),
    # Pháp lý
    _v("bat_nguoi", "Truy bắt kẻ trộm, kẻ trốn", "Có bắt được kẻ trộm, kẻ trốn không?",
       ["DT-BD", "DT-BH", "DT-BW", "DT-BT", "DT-BU"], ["~DB-XA"], ["MP-BN"], GC_NGHI_OAN),
    _v("vu_an", "Vụ án hình sự", "Vụ án này có phá được không? Kết cục ra sao?", ["~DT-BH"], ["DB-XA"], ["~MP-BN"],
       GC_NGHI_OAN),
    _v("kien_tung", "Kiện tụng, tranh chấp ra tòa", "Kiện có thắng không? Xét xử có được lý không?",
       ["DT-CS", "DT-GS", "DT-DL", "DT-BZ", "DT-ZC", "DT-CX", "DT-CT", "^DT-ZT"], ["DB-GS"], ["MP-TT"]),
    _v("thi_phi", "Cãi vã, xô xát, thị phi", "Chuyện cãi nhau này có thành to không?", ["~DT-CS"], ["~DB-GS"], ["MP-KS"]),
    _v("giam_giu", "Bị giam giữ, tội nặng nhẹ", "Người nhà bị giam có sớm ra không? Tội nặng hay nhẹ?",
       ["DT-QJ", "DT-WZ"], ["~DB-GS", "~DB-XA"], ["~MP-KS"]),
    _v("giay_to", "Giấy tờ, hồ sơ, xin phê duyệt", "Hồ sơ nộp lên có được duyệt nhanh không?",
       ["DT-PW", "~DT-GS"], [], ["MP-WS"]),
    _v("tin_tuc", "Tin tức, thư từ", "Tin nghe được thật hay giả? Bao giờ có tin?", ["DT-YX", "DT-XS"], [], ["MP-WS"]),
    # Nhà đất
    _v("nha_o", "Nhà đất: mua bán, dọn nhà, nhà có yên không", "Mua căn nhà này tốt không? Dọn đến chỗ mới có yên không?",
       ["DT-QY", "DT-MF"], ["DB-DL", "DB-FC"], ["MP-JZ", "MP-AJ"]),
    _v("xay_nha", "Xây nhà, sửa nhà", "Xây, sửa nhà lúc này có thuận không?", ["~DT-KW"], ["~DB-DL"], ["~MP-AJ"],
       "Ba sách chưa có mục riêng cho xây, sửa nhà; gợi ý dựa vào mục gần (đất ở, an cư)."),
    _v("dao_dap", "Đào mương, khơi nước, dựng lò", "Khởi công đào mương, dựng lò có thuận không?",
       ["^DT-KW", "^DT-LY"], [], [], GC_CO),
    _v("mo_ma", "Mồ mả, tìm đất mộ", "Đất mộ này có tốt không? Mồ mả nhà có yên không?", ["DT-FM", "DT-QD"], ["DB-YZ"]),
    # Trời đất
    _v("thoi_tiet", "Thời tiết: mưa, nắng, gió", "Ngày mai có mưa không? Mưa dầm bao giờ tạnh?",
       ["DT-YU", "DT-YW", "DT-JQ", "DT-GQ", "DT-TT", "DT-XE"], ["DB-TS"], ["MP-BY", "MP-WQ", "MP-PF"], ca_nhan=False),
    _v("song_nuoc", "Nước sông lên xuống, lũ", "Nước sông sắp lên hay rút?", ["DT-HS"], ["DB-HS"], ca_nhan=False),
    _v("mua_mang", "Mùa màng, trồng trọt", "Vụ này được mùa không? Phương nào được mùa?",
       ["DT-WG", "DT-FQ"], [], ["MP-TH"], ca_nhan=False),
    # Khác
    _v("thi_dau", "Thi đấu, cạnh tranh", "Trận đấu này đội nào thắng? Cuộc cạnh tranh này ai hơn?",
       ["~DT-SB"], ["DB-TJ"], ["~MP-ZZ"], ca_nhan=False),
    _v("dieu_la", "Điềm lạ, giấc mộng", "Chim kêu lạ, giấc mộng đêm qua báo điều gì?",
       ["DT-QZ", "DT-QN", "DT-HG", "DT-MM"], [], ["MP-QZ", "MP-QM"]),
    _v("tam_linh", "Ma quỷ quấy nhiễu, cúng bái", "Trong nhà có điều gì quấy nhiễu không? Nên mời thầy nào?",
       ["~DT-HG"], [], ["XY-GS"], GC_CO),
    _v("lanh_nan", "Lánh nạn, tránh họa", "Nên lánh về phương nào cho yên?", ["DT-BN"], [], ["MP-BL"]),
    _v("hoc_dao", "Bái sư học đạo, học võ", "Đến thầy này học có thành không?",
       ["^DT-RS"], ["^DB-FD", "^DB-TW"], [], GC_CO),
    _v("chon_huong", "Chọn phương hướng để làm việc, xuất phát", "Đi làm việc này nên xuất phát về phương nào?", ["DT-YQ"]),
    _v("quan_su", "Quân sự", "Giặc có đến không? Đánh, giữ thành được không?",
       ["DT-TJ", "DT-ZL", "DT-SB", "DT-GO", "DT-SC", "DT-LJ", "DT-ZF", "DT-YB", "DT-DM", "DT-XB", "DT-ZJ", "DT-KJ", "DT-VB",
        "DT-VC", "DT-VS", "DT-ZK"],
       ["DB-JS", "DB-QB", "DB-ZB", "DB-PQ", "DB-DR", "DB-GC", "DB-SC"], ["MP-GC", "MP-ZZ", "MP-DF"], GC_CO, ca_nhan=False),
    _v("van_nuoc", "Vận nước, thời cuộc", "Thời cuộc sắp tới ra sao?", [], [], ["MP-GY"], GC_CO, ca_nhan=False),
    _v("co_thu", "Các mục sách cổ khác", "Tuyển phi, mua nô tỳ, vào chầu vua…",
       ["^DT-XP", "^DT-XQ", "^DT-MN", "^DT-CJ"], [], [], GC_CO),
]


def _bang_muc():
    """Hệ → (bảng mục, tên mục, số câu, cần năm mệnh)."""
    from .l5_dung_than import MUC as MUC_PB
    from .l5_duong_ban_dung_than import MUC as MUC_DB
    from .l5_minh_phap_dung_than import MUC as MUC_MP
    from .danh_muc import TEN_VIET
    return {"phi_ban": (MUC_PB, lambda m: TEN_VIET[m.ma], lambda m: len(m.cau), lambda m: False),
            "chuyen_ban": (MUC_DB, lambda m: m.ten_viet, lambda m: len(m.cau), lambda m: False),
            "minh_phap": (MUC_MP, lambda m: m.ten_viet, lambda m: len(m.cau), lambda m: bool(m.can_menh))}


def _tach(x: str) -> tuple[str, str]:
    if x.startswith("~"):
        return x[1:], "gan"
    if x.startswith("^"):
        return x[1:], "co"
    return x, "truc_tiep"


def goi_y(v: dict, bang=None) -> dict:
    """Tính gợi ý cho một việc hỏi theo LL-PP-02."""
    bang = bang or _bang_muc()
    theo_pp = {}
    for pp in PHUONG_PHAP_THU_TU:
        muc, ten, dem, menh = bang[pp]
        theo_pp[pp] = [{"ma": ma, "ten": ten(muc[ma]), "khop": khop, "so_cau": dem(muc[ma]), "can_menh": menh(muc[ma])}
                       for ma, khop in map(_tach, v["muc"][pp])]

    def diem(pp, bac):
        return sum(min(d["so_cau"], TRAN_MUC) for d in theo_pp[pp] if d["khop"] == bac)

    bac = next((b for b in BAC if any(diem(pp, b) for pp in PHUONG_PHAP_THU_TU)), None)
    d = {pp: diem(pp, bac) if bac else 0 for pp in PHUONG_PHAP_THU_TU}
    cao = max(d.values())
    nen = sorted((pp for pp in PHUONG_PHAP_THU_TU if cao and d[pp] >= NGUONG_DONG * cao), key=lambda pp: -d[pp])
    can_nhap = {}
    for pp in PHUONG_PHAP_THU_TU:
        can = []
        if pp == "minh_phap" and any(x["can_menh"] for x in theo_pp[pp] if x["khop"] == bac):
            can.append("năm sinh của người được xem")
        if pp == "chuyen_ban" and theo_pp[pp] and v.get("ca_nhan", True):
            can.append("năm sinh của người được xem (nên có)")
        can_nhap[pp] = can
    return {"nen_dung": nen, "dong_goi_y": len(nen) > 1, "bac_khop": bac, "diem": d,
            "ly_do": _ly_do(nen, bac, d, theo_pp), "muc": theo_pp, "can_nhap": can_nhap}


def _ds(ten: list) -> str:
    return ten[0] if len(ten) == 1 else ", ".join(ten[:-1]) + " và " + ten[-1]


def _ly_do(nen, bac, d, theo_pp) -> str:
    if not nen:
        return "Chưa phương pháp nào có mục cho việc này."
    co_muc = [pp for pp in PHUONG_PHAP_THU_TU if d[pp] > 0]
    khac = [pp for pp in PHUONG_PHAP_THU_TU if pp not in co_muc and theo_pp[pp]]
    duoi = [pp for pp in co_muc if pp not in nen]

    def mo_ta(pp):
        ds = [x for x in theo_pp[pp] if x["khop"] == bac]
        return f"{TEN_PP[pp]} ({len(ds)} mục, {sum(x['so_cau'] for x in ds)} câu)"

    if bac == "gan":
        loi = ("Chưa phương pháp nào có mục riêng cho việc này; có thể tham khảo mục liên quan ở "
               + _ds([mo_ta(pp) for pp in co_muc]) + ".")
        return loi
    xua = " (sách viết theo đời sống xưa, cần tự liên hệ)" if bac == "co" else ""
    if len(co_muc) == 1:
        loi = f"Trong ba phương pháp, chỉ {TEN_PP[nen[0]]} có mục riêng cho việc này{xua}."
    elif len(nen) > 1:
        loi = (f"{_ds([mo_ta(pp) for pp in nen])} đều có mục riêng cho việc này{xua}, độ phủ tương đương; chọn phương pháp "
               "bạn quen.")
    else:
        loi = (f"{mo_ta(nen[0])} có nhiều câu viết sẵn cho việc này hơn{xua}; "
               + _ds([mo_ta(pp) for pp in duoi]) + " cũng có mục riêng.")
    if khac:
        loi += " " + _ds([TEN_PP[pp] for pp in khac]) + " chỉ có mục liên quan gần."
    return loi


def goi_y_phuong_phap_json() -> dict:
    """Khối cho web (danh_muc_json()["goi_y_phuong_phap"]): {nhan, quy_tac, giai_diem, viec_hoi: [{ma, ten, vi_du, ghi_chu,
    nen_dung: [pp…] (đầu danh sách là điểm cao nhất), dong_goi_y, bac_khop, diem: {pp: số}, ly_do,
    muc: {pp: [{ma, ten, khop, so_cau, can_menh}]}, can_nhap: {pp: [..]}}]}."""
    bang = _bang_muc()
    ra = []
    for v in VIEC_HOI:
        g = goi_y(v, bang)
        ra.append({"ma": v["ma"], "ten": v["ten"], "vi_du": v["vi_du"], "ghi_chu": v["ghi_chu"], **g})
    return copy.deepcopy({"nhan": NHAN_GOI_Y, "quy_tac": "LL-PP-02",
                          "giai_diem": f"Điểm = tổng các mục khớp, mỗi mục tính số câu sách (Minh pháp: số quy tắc), "
                                       f"tối đa {TRAN_MUC} mỗi mục.",
                          "viec_hoi": ra})

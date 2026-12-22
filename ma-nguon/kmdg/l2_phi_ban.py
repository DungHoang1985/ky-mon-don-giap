# -*- coding: utf-8 -*-
"""L2 — bàn Phi Bàn theo Kỳ Môn Chỉ Quy (CQ).

Quy tắc (quy-tac/quy_tac_L0_L2.csv):
- Địa bàn: L2-DB-06; can địa bàn ở Trung 5 có thật, Phi Bàn không ký cung (L2-DB-13, L2-KG-09).
- Thiên bàn: d = cung can giờ − cung tuần thủ; sao gốc cung n bay sang cung n + d, mang can địa bàn cung n
  (L2-TB-07, L2-PB-04). Chiều bay ở âm độn theo V17. Can giờ ở Trung 5 thì đặt thẳng ở 5 (V3 a, L2-KG-11).
- Can giờ Giáp: lấy theo V13 (a: nghi tuần thủ → phục ngâm, L1-TT-07, L2-PB-06).
- Môn: Trực Sử đi k bước từ cung tuần thủ (L2-PB-07); 9 môn dời đều theo Trực Sử, luôn thuận (V4 a, L2-PB-08).
- Thần thiên bàn: Trực Phù ở cung can giờ, 9 thần theo độn (L2-PB-10); thần địa bàn: Trực Phù ở cung tuần thủ
  (L2-YT-09).
- Ám can: L2-YT-10 (V25 a); V25 b theo L2-PB-11.
- Minh Pháp (lượt 0c, 06/12/2026; mã dòng quy tắc ghi ở l2_minh_phap.py để nguồn JSON Phi Bàn không đổi): V19 b (phép
  括囊) cho sao và môn dương thuận âm nghịch; V24 b cho can thiên bay riêng theo thứ tự kỳ nghi từ cung can giờ, theo độn
  (= địa bàn dời d, như Phi Bàn dời đều).
  V24 chỉ đổi kết quả khi sao bay nghịch (V19 b, âm độn). V19, V24 là biến thể của hệ Minh Pháp: chặn theo hệ ở
  l2_minh_phap / l3_minh_phap / l3_trang_thai (ThamSo.kiem_he); V17 b (Chỉ Quy) và V19 b không chọn cùng lúc.
"""
from dataclasses import dataclass

from .bien_the import PHI_BAN, ThamSo
from .co_so import CUU_THAN, MON_9, SAO, TAM_KY_LUC_NGHI, TEN_CUNG, buoc, chieu
from .l1_cuc import ThamSoCuc, dia_ban, tham_so_cuc
from .loi import ChuaHoTro

VONG_AM_CAN = "甲乙丙丁戊己庚辛壬"  # bỏ Quý (L2-YT-10)


@dataclass(frozen=True)
class O:
    """Một cung của bàn. Tên trường trùng cột của du-lieu-kiem-thu/CQ_phi_ban_1080_dap_an.csv."""
    cung: int
    ten_cung: str
    sao_goc: str
    mon_goc: str
    dia_can: str
    dia_than: str
    thien_sao: str
    thien_can: str
    thien_than: str
    mon: str
    truc_su: bool
    am_can: str


@dataclass(frozen=True)
class BanPhiBan:
    cuc: ThamSoCuc
    tham_so: ThamSo
    cung_can_gio: int
    o: dict  # cung -> O

    def __getitem__(self, cung: int) -> O:
        return self.o[cung]


def _am_can(don: str, gio: str, s: int, tham_so: ThamSo) -> dict[int, str]:
    c = chieu(don)
    if tham_so.V25 == "b" and gio[0] in "乙丁":
        bat_dau = TAM_KY_LUC_NGHI.index(gio[0])
        return {buoc(5, c * j): TAM_KY_LUC_NGHI[(bat_dau + j) % 9] for j in range(9)}
    # Giáp ở cung tuần thủ, can thứ j ở j bước theo độn ⇔ can giờ ở cung Trực Sử (L2-YT-10)
    return {buoc(s, c * j): VONG_AM_CAN[j] for j in range(9)}


def lap_ban(don: str, cuc: int, gio: str, tham_so: ThamSo = ThamSo(), tham_so_l1: ThamSoCuc | None = None) -> BanPhiBan:
    """Bàn Phi Bàn của một giờ can chi trong cục (độn, cục)."""
    tham_so.kiem_ap_dung(PHI_BAN)  # biến thể của Chuyển Bàn (V1, V2, V20, V32) khác mặc định → ChuaHoTro
    if tham_so.V4 != "a":
        raise ChuaHoTro("V4 (b) 8 môn không Trung môn: CQ tr.pdf 25 chưa nói Trực Sử xử lý thế nào ở cung 5")
    l1 = tham_so_l1 or tham_so_cuc(don, cuc, gio)
    c = chieu(don)
    dia = dia_ban(don, cuc)
    cung_cua = {v: p for p, v in dia.items()}
    s = l1.cung_tuan_thu
    if gio[0] == "甲":
        can_gio = l1.nghi if tham_so.V13 == "a" else "戊"
    else:
        can_gio = gio[0]
    h = cung_cua[can_gio]
    if tham_so.V17 == "b" and tham_so.V19 == "b":
        raise ValueError("V17 (b) của Chỉ Quy và V19 (b) của Minh Pháp cùng đảo chiều sao ở âm độn: chỉ chọn một, theo hệ "
                         "luận giải đang chạy")
    if tham_so.V19 == "b" and tham_so.V24 != "b":  # QUYET_DINH lượt 0c D2
        raise ChuaHoTro("V19 (b) (sao, môn 阳顺阴逆) cần V24 (b) (can thiên bay riêng): với V24 (a) can đi theo sao nghịch nên kỳ "
                        "nghi thiên bàn chạy thuận ở âm độn, trái cả MP-LD lẫn MP-TXL (kỳ nghi theo độn); không sách nào lập bàn "
                        "này. Chọn V19 (b) + V24 (b) (phép 括囊, MP-TXL tr.pdf 14–17)")
    nghich = don == "阴" and (tham_so.V17 == "b" or tham_so.V19 == "b")
    c_sao = -1 if nghich else 1
    c_mon = -1 if (don == "阴" and tham_so.V19 == "b") else 1  # V19 b: môn cũng 阳顺阴逆 (MP-TXL tr.pdf 14, 16)
    su = l1.cung_truc_su
    # Cửu thần (thứ tự CUU_THAN, chiều theo độn): ô 5, ô 7 là 白虎 / 玄武 theo độn (V21 b, mặc định; Chỉ Quy luôn như vậy)
    # hoặc sau giờ Ngọ (V21 a, Minh Pháp). V21 c đã khóa (DA_KHOA).
    bo_than = ("阴" if gio[1] in "未申酉戌亥" else "阳") if tham_so.V21 == "a" else don
    am = _am_can(don, gio, s, tham_so)
    sao_tai, mon_tai, than_t, than_d = {}, {}, {}, {}
    for j in range(9):
        sao_tai[buoc(h, c_sao * j)] = buoc(s, j)  # cung -> cung gốc của sao bay tới
        mon_tai[buoc(su, c_mon * j)] = buoc(s, j)  # cung -> cung gốc của môn tới (Trực Sử = môn gốc cung tuần thủ)
        than_t[buoc(h, c * j)] = CUU_THAN[bo_than][j]
        than_d[buoc(s, c * j)] = CUU_THAN[bo_than][j]
    o = {}
    for p in range(1, 10):
        n = sao_tai[p]
        can_t = dia[buoc(p, s - h)] if tham_so.V24 == "b" else dia[n]  # V24 b: can bay riêng (Minh Pháp)
        o[p] = O(p, TEN_CUNG[p], SAO[p - 1], MON_9[p - 1], dia[p], than_d[p], SAO[n - 1], can_t, than_t[p],
                 MON_9[mon_tai[p] - 1], p == su, am[p])
    return BanPhiBan(l1, tham_so, h, o)

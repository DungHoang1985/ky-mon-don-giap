# -*- coding: utf-8 -*-
"""L2 — bàn Chuyển Bàn (Dương Bàn) theo Thần Kỳ Chi Môn (TKCM), đối chiếu Khai Ngộ Chi Môn (KNCM).

Các bước theo TKCM tr.pdf 112–117 [in 92–97] (KE_HOACH_L2_CHUYEN_BAN mục 3); mã là dòng của quy-tac/quy_tac_L0_L2.csv:
- Địa bàn: L2-DB-06 (dùng chung l1_cuc.dia_ban); can Trung 5 ghi kèm ở Khôn 2 (L2-KG-07, TKCM tr.pdf 350 [in 330]).
- Trung 5 luôn ký Khôn 2 ở cả hai độn (V1 a; L2-KG-02, TKCM tr.pdf 446 [in 426] 「中五宫一律寄坤二宫」).
- Thiên bàn: sao Trực Phù đặt ở cung có can giờ trên địa bàn (L2-TB-03; giờ Giáp lấy nghi tuần thủ theo V13); can giờ
  ở Trung 5 thì đặt ở Khôn 2 (L1-TP-05, L2-KG-05). Tám sao giữ thứ tự, xoay cùng số bước trên vòng 8 cung
  1→8→3→4→9→2→7→6, mỗi sao mang can địa bàn cung gốc (L2-TB-05, TKCM tr.pdf 113–115 [in 93–95]).
- Thiên Cầm và can Trung 5 luôn đi cùng Thiên Nhuế: cung đó có 2 sao, 2 thiên can (L2-KG-06, TKCM tr.pdf 115 [in 95]).
- Môn: chỉ 8 môn, Trung 5 không có môn (L2-NB-03). Trực Sử đếm theo số Lạc Thư (l1_cuc), tới 5 thì ký 2 (L2-NB-04,
  TKCM tr.pdf 70 [in 50]); 7 môn còn lại theo thứ tự 休生伤杜景死惊开 trên vòng 8 cung, chiều kim đồng hồ ở cả hai độn
  (L2-NB-05, TKCM tr.pdf 115, 117).
- Thần: 8 thần 符蛇阴合白玄地天 (V2 a; L2-TH-03), chỉ thần thiên bàn (V20 a; L2-TH-04): 符 ở cung sao Trực Phù, dương độn
  thuận vòng 8 cung, âm độn nghịch (L2-TH-06); sao Trực Phù tới 5 thì 符 ở Khôn 2 (L2-TH-07). Không vào Trung 5.
TKCM không có ám can và không dùng thần địa bàn nên bàn này không có hai lớp đó.

Giá trị biến thể chưa lập trình (V1 b–d, V2 b, V20 b: anh Dũng chốt 09/11/2026 chỉ làm mặc định TKCM) → ChuaHoTro.
"""
from dataclasses import dataclass, replace

from .bien_the import BIEN_THE, CHUYEN_BAN, ThamSo
from .co_so import BAT_THAN, SAO, TEN_CUNG, VONG_8, chieu
from .l1_cuc import MON_GOC_8, ThamSoCuc, dia_ban, tham_so_cuc
from .loi import ChuaHoTro

KY = 2  # cung Trung 5 ký vào (V1 a)
CHI_MAC_DINH = ("V1", "V2", "V20")  # biến thể Chuyển Bàn chỉ lập trình giá trị mặc định


@dataclass(frozen=True)
class OChuyenBan:
    """Một cung của bàn. Trường cùng nghĩa giữ cùng tên với l2_phi_ban.O; không có dia_than, am_can.
    Trường *_ky rỗng nếu cung không có phần ký. Cung 5 chỉ có địa can, sao gốc và ky_vao = 2."""
    cung: int
    ten_cung: str
    sao_goc: str
    mon_goc: str        # rỗng ở cung 5
    dia_can: str
    thien_sao: str      # rỗng ở cung 5
    thien_can: str
    thien_than: str
    mon: str
    truc_su: bool
    dia_can_ky: str     # ở cung 2: can địa bàn Trung 5 ghi kèm
    thien_sao_ky: str   # ở cung có Thiên Nhuế: 禽
    thien_can_ky: str   # ở cung có Thiên Nhuế: can Trung 5 đi cùng Thiên Cầm
    ky_vao: int | None  # cung 5 → 2; cung khác None


@dataclass(frozen=True)
class BanChuyenBan:
    cuc: ThamSoCuc
    tham_so: ThamSo
    cung_can_gio: int    # cung can giờ trên địa bàn, chưa ký (có thể là 5)
    cung_truc_phu: int   # cung sao Trực Phù và thần 符 đứng (đã ký 5 → 2)
    cung_truc_su: int    # cung môn Trực Sử đứng (đã ký 5 → 2); cung trước ký là cuc.cung_truc_su
    o: dict  # cung -> OChuyenBan

    def __getitem__(self, cung: int) -> OChuyenBan:
        return self.o[cung]


def ky(cung: int) -> int:
    """Trung 5 ký Khôn 2 (V1 a)."""
    return KY if cung == 5 else cung


def kiem_tham_so(tham_so: ThamSo) -> None:
    tham_so.kiem_ap_dung(CHUYEN_BAN)
    for ten in CHI_MAC_DINH:
        v, b = getattr(tham_so, ten), BIEN_THE[ten]
        if v != b.mac_dinh:
            raise ChuaHoTro(f"{ten} ({v}) «{b.gia_tri[v].mo_ta}» chưa hỗ trợ: bản 1 chỉ lập trình giá trị mặc định "
                            f"({b.mac_dinh}) theo Thần Kỳ Chi Môn. Nguồn của ({v}): {b.gia_tri[v].nguon}")


def lap_ban(don: str, cuc: int, gio: str, tham_so: ThamSo = ThamSo(), tham_so_l1: ThamSoCuc | None = None) -> BanChuyenBan:
    """Bàn Chuyển Bàn của một giờ can chi trong cục (độn, cục)."""
    kiem_tham_so(tham_so)
    chuan = tham_so_cuc(don, cuc, gio, co_che=CHUYEN_BAN)
    l1 = tham_so_l1 or chuan
    if replace(l1, tiet_khi="", nguyen="", phu_dau="") != chuan:  # vd bộ lập theo Phi Bàn: tuần thủ ở 5 ghi Trực Sử 「中」
        raise ValueError(f"tham_so_l1 không phải tham số cục Chuyển Bàn của {don}{cuc} giờ {gio}: nhận {l1}")
    dia = dia_ban(don, cuc)
    cung_cua = {v: p for p, v in dia.items()}
    if gio[0] == "甲":
        can_gio = l1.nghi if tham_so.V13 == "a" else "戊"
    else:
        can_gio = gio[0]
    h = cung_cua[can_gio]
    vi_tri = {p: i for i, p in enumerate(VONG_8)}
    i_goc = vi_tri[ky(l1.cung_tuan_thu)]  # cung gốc của sao Trực Phù, môn Trực Sử (tuần thủ ở 5 → Khôn 2)
    i_phu, i_su = vi_tri[ky(h)], vi_tri[ky(l1.cung_truc_su)]
    d, e, c = i_phu - i_goc, i_su - i_goc, chieu(don)
    than = {VONG_8[(i_phu + c * j) % 8]: BAT_THAN[j] for j in range(8)}
    o = {5: OChuyenBan(5, TEN_CUNG[5], SAO[4], "", dia[5], "", "", "", "", False, "", "", "", KY)}
    for i, p in enumerate(VONG_8):
        n = VONG_8[(i - d) % 8]  # cung gốc của sao xoay tới cung p
        co_cam = n == KY         # Thiên Nhuế mang theo Thiên Cầm và can Trung 5
        o[p] = OChuyenBan(p, TEN_CUNG[p], SAO[p - 1], MON_GOC_8[p], dia[p], SAO[n - 1], dia[n], than[p],
                          MON_GOC_8[VONG_8[(i - e) % 8]], i == i_su, dia[5] if p == KY else "",
                          SAO[4] if co_cam else "", dia[5] if co_cam else "", None)
    return BanChuyenBan(l1, tham_so, h, VONG_8[i_phu], VONG_8[i_su], dict(sorted(o.items())))

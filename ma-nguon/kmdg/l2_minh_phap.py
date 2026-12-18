# -*- coding: utf-8 -*-
"""L2 — bàn Minh Pháp: phép 鸣法 (mặc định) và phép 括囊 (lượt 0c, 06/12/2026).

MP-TXL có hai phép lập bàn (tr.pdf 3, 14–17). Cả hai chạy trên bàn Phi Bàn của `l2_phi_ban.lap_ban`:
- 鸣法 (V19 a, V24 a, V47 a — mặc định, khớp MP-LD tr.pdf 5–6, 25–26): sao, môn luôn thuận; 8 yếu tố mỗi cung; ám can chi
  chỉ ở địa bàn (L2-YT-13, `l3_minh_phap.am_can_chi`, 10 can chi, 癸 quay về cung tuần thủ).
- 括囊 (V19 b + V24 b + V47 b, `THAM_SO_QUAT_NANG`): sao, môn 阳顺阴逆 (V19 b; L2-TB-11, L2-NB-13), can thiên bay riêng
  (V24 b; L2-PB-15) — cả hai trong `lap_ban`, V19 b bắt buộc đi với V24 b; thêm lớp ám ở đây (V47 b), theo lời giảng
  MP-TXL tr.pdf 14–17:
  * ám can chi địa bàn: 9 can chi 甲…壬 của tuần giờ từ cung tuần thủ, theo độn (tr.pdf 14);
  * ám can chi thiên bàn: 9 can chi đó từ cung can giờ trên địa bàn (cung Trực Phù thiên bàn), theo độn
    (tr.pdf 15 「把本旬干支从天盘值符所在的宫位…起始排布」);
  * ám can chi nhân bàn: 9 can chi đó từ cung 明值使 (Trực Sử), theo độn (tr.pdf 16 「在人盘中跟随值使惊门走」);
  * 暗值使: môn gốc của cung đối xung cung tuần thủ (tuần thủ ở Trung 5 thì cũng là 黄门 = 中, tr.pdf 17 câu 3); từ cung đối
    xung đó đi k bước (k = số giờ kể từ giờ Giáp) theo chiều 阳逆阴顺, rồi 9 môn theo thứ tự cung gốc cũng 阳逆阴顺
    (tr.pdf 16–17 「暗值使是阳逆阴顺」).
  Sách chỉ kể 9 can chi (甲子…壬申) cho mỗi lớp ám và 9 / 9 bàn 括囊 của sách không có 癸 ở lớp nào, kể cả địa bàn: lớp ám
  括囊 không đặt 癸 (QUYET_DINH lượt 0c D1). L3 Minh Pháp vẫn dùng ám can chi địa bàn MP-LD (có 癸) — quy tắc L3 của MP-LD.
- Giờ Giáp (sách không có ví dụ 括囊): k = 0 nên 明值使, 暗值使 không dời; cung can giờ theo V13 (a: cung tuần thủ, b: cung
  戊) là nơi bắt đầu của sao, can thiên, ám thiên. Suy từ quy tắc chung: bàn mang cảnh báo "ngoại suy" (QUYET_DINH D5).
Mô hình tham chiếu độc lập: `quat_nang` trong tests/test_mp_ban_vi_du.py; máy = mô hình trên 1.080 bàn.
"""
from dataclasses import dataclass

from .bien_the import HE_MINH_PHAP, PHI_BAN, ThamSo
from .co_so import LUC_THAP, MON_9, buoc, chieu
from .l1_cuc import ThamSoCuc
from .l2_phi_ban import BanPhiBan, lap_ban
from .loi import ChuaHoTro

THAM_SO_QUAT_NANG = {"V19": "b", "V24": "b", "V47": "b"}  # phép 括囊 (MP-TXL tr.pdf 14–17)
PHEP = {"鸣法": {}, "括囊": THAM_SO_QUAT_NANG}
CANH_BAO_GIO_GIAP = ("ngoại suy — giờ Giáp: MP-TXL không có bàn 括囊 giờ Giáp; bàn suy từ quy tắc chung (k = 0, cung "
                     "can giờ theo V13), chưa đối chiếu được với sách")


@dataclass(frozen=True)
class LopQuatNang:
    """Lớp ám của phép 括囊 (V47 b). cung -> giá trị (mỗi lớp đủ 9 cung, mỗi cung một giá trị)."""
    am_dia: dict          # cung -> can chi ám địa bàn (9 can chi, không 癸; tr.pdf 14)
    am_thien: dict        # cung -> can chi ám thiên bàn (L2-TB-11)
    am_nhan: dict         # cung -> can chi ám nhân bàn (L2-NB-13)
    am_su: dict           # cung -> môn của lớp 暗值使
    am_truc_su: str       # môn 暗值使 (môn gốc cung đối xung cung tuần thủ)
    cung_am_truc_su: int  # cung 暗值使 bay tới


@dataclass(frozen=True)
class BanMinhPhap:
    ban: BanPhiBan
    phep: str                         # "括囊" (V47 b), "鸣法" (V19 a) hoặc "V19 b, không lớp ám"
    quat_nang: LopQuatNang | None     # None khi V47 a
    canh_bao: tuple = ()              # chỗ suy từ quy tắc chung, chưa đối chiếu được với sách

    def __getitem__(self, cung: int):
        return self.ban[cung]


def kiem_tham_so(tham_so: ThamSo) -> None:
    """V47 b chỉ định nghĩa trên bàn 括囊 (V19 b, V24 b): sách chỉ giảng lớp ám cùng với sao / môn 阳顺阴逆 và can bay riêng."""
    if tham_so.V47 == "b" and (tham_so.V19, tham_so.V24) != ("b", "b"):
        raise ChuaHoTro(f"V47 (b) lớp ám của phép 括囊 cần V19 (b) và V24 (b) (đang V19 ({tham_so.V19}), V24 "
                        f"({tham_so.V24})): MP-TXL tr.pdf 14–17 chỉ giảng lớp ám trên bàn 括囊; tổ hợp khác không có nguồn")


def tuan_9(gio: str) -> list:
    """9 can chi 甲…壬 của tuần chứa giờ (sách không đặt 癸 ở lớp ám 括囊, MP-TXL tr.pdf 14–16)."""
    g = LUC_THAP.index(gio) // 10 * 10
    return LUC_THAP[g:g + 9]


def lop_quat_nang(ban: BanPhiBan) -> LopQuatNang:
    """Lớp ám của phép 括囊 trên một bàn đã lập với V19 b, V24 b."""
    l1: ThamSoCuc = ban.cuc
    c, s, k = chieu(l1.don), l1.cung_tuan_thu, l1.k
    t9 = tuan_9(l1.gio)
    s2 = 10 - s if s != 5 else 5  # cung đối xung = "cung tuần thủ" của 暗值使; Trung 5 → 5 (tr.pdf 17 câu 3)
    am = buoc(s2, -c * k)          # 暗值使 tìm chi giờ 阳逆阴顺 (tr.pdf 16–17)
    am_dia, am_thien, am_nhan, am_su = {}, {}, {}, {}
    for j in range(9):
        am_dia[buoc(s, c * j)] = t9[j]
        am_thien[buoc(ban.cung_can_gio, c * j)] = t9[j]
        am_nhan[buoc(l1.cung_truc_su, c * j)] = t9[j]
        am_su[buoc(am, -c * j)] = MON_9[buoc(s2, j) - 1]
    return LopQuatNang(am_dia, am_thien, am_nhan, am_su, MON_9[s2 - 1], am)


def lap_ban_minh_phap(don: str, cuc: int, gio: str, tham_so: ThamSo = ThamSo(),
                      tham_so_l1: ThamSoCuc | None = None) -> BanMinhPhap:
    """Bàn Minh Pháp của một giờ can chi trong cục (độn, cục): bàn Phi Bàn theo V19 / V24 và, khi V47 b, lớp ám 括囊.
    Biến thể của hệ khác (Chỉ Quy: V17, V25–V31; Chuyển Bàn) khác mặc định → ChuaHoTro. tham_so_l1: cục đã định từ thời
    điểm (kèm tiết, nguyên) như phi_ban.lap_ban_tu_thoi_diem; không có thì tính lại từ (độn, cục, giờ)."""
    tham_so.kiem_ap_dung(PHI_BAN)
    tham_so.kiem_he(HE_MINH_PHAP)
    kiem_tham_so(tham_so)
    ban = lap_ban(don, cuc, gio, tham_so, tham_so_l1)
    if tham_so.V47 == "b":
        return BanMinhPhap(ban, "括囊", lop_quat_nang(ban), (CANH_BAO_GIO_GIAP,) if gio[0] == "甲" else ())
    return BanMinhPhap(ban, "鸣法" if tham_so.V19 == "a" else "V19 b, không lớp ám", None)

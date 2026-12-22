# -*- coding: utf-8 -*-
"""L1 — tham số cục của Thời gia: độn, số cục, nguyên, phù đầu, tuần thủ, Trực Phù, Trực Sử.

Phép định cục (trục C) bản 1 chỉ có Tháo Bổ: CQ dùng Chiết Bổ = Tháo Bổ (L1-DC-04, CQ tr.pdf 24 [in 9];
TKCM tr.in 74, 81). Trí Nhuận, Mao Sơn chưa lập trình (3 sách chủ đạo đều dùng Tháo Bổ, KHUNG mục 7). Siêu thần, trí nhuận
không làm (anh Dũng chốt 10/11/2026, KE_HOACH_L2_CHUYEN_BAN mục 12).

Chuyển Bàn (co_che="chuyen_ban", sách chủ đạo TKCM) dùng chung mọi bước, chỉ khác khi tuần thủ ở Trung 5: Trực Phù vẫn là
Thiên Cầm, Trực Sử là Tử môn — môn gốc của Khôn 2 nơi Trung 5 ký (L1-TP-04, L2-KG-04; TKCM tr.pdf 116 [in 96], 188). Cung
Trực Sử vẫn đếm theo số Lạc Thư, qua cả 5, khởi từ cung tuần thủ kể cả khi tuần thủ ở 5 (L2-NB-02; TKCM tr.pdf 117 [in 97]);
việc ký 5 → 2 làm ở l2_chuyen_ban. Mặc định co_che="phi_ban": mọi lời gọi cũ cho kết quả y hệt.

Lúc đổi tiết khi định cục theo V32 (tiet_dinh_cuc): (a) đúng giờ:phút giao tiết (L0-LP-17); (b) từ đầu thời thần có giao
tiết (L1-DC-26, TKCM tr.pdf 97–101 [in 77–81]).
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

from .bien_the import CHUYEN_BAN, PHI_BAN, ThamSo
from .co_so import (CAN, CHI_SO_TIET, LUC_THAP, MON_8, MON_9, NGHI_TUAN_THU, NGUYEN, SAO, TAM_KY_LUC_NGHI, VONG_8, buoc,
                    chieu)
from .l0_lich import TietKhi, gio_lap_ban, tiet_khi_tai
from .loi import ChuaHoTro

# Bộ số cục thượng-trung-hạ của 24 tiết (L1-SC-04, TKCM tr.pdf 108; khớp 72/72 trang lót CQ tr.pdf 76–178,
# du-lieu-kiem-thu/CQ_tiet_khi_cuc.csv — test_l1_cuc.py kiểm)
BANG_CUC = {
    "冬至": (1, 7, 4), "小寒": (2, 8, 5), "大寒": (3, 9, 6), "立春": (8, 5, 2), "雨水": (9, 6, 3), "惊蛰": (1, 7, 4),
    "春分": (3, 9, 6), "清明": (4, 1, 7), "谷雨": (5, 2, 8), "立夏": (4, 1, 7), "小满": (5, 2, 8), "芒种": (6, 3, 9),
    "夏至": (9, 3, 6), "小暑": (8, 2, 5), "大暑": (7, 1, 4), "立秋": (2, 5, 8), "处暑": (1, 4, 7), "白露": (9, 3, 6),
    "秋分": (7, 1, 4), "寒露": (6, 9, 3), "霜降": (5, 8, 2), "立冬": (6, 9, 3), "小雪": (5, 8, 2), "大雪": (4, 7, 1),
}


def don_cua_tiet(tiet: str) -> str:
    """Đông chí → Mang chủng dương độn; Hạ chí → Đại tuyết âm độn (L1-AD-01)."""
    return "阳" if CHI_SO_TIET[tiet] < 12 else "阴"


def cuc_cua(tiet: str, nguyen: str) -> tuple[str, int]:
    """(độn, số cục) của tiết khí + nguyên (L1-SC-04)."""
    return don_cua_tiet(tiet), BANG_CUC[tiet][NGUYEN.index(nguyen)]


def _nguyen_theo_chi(chi: str) -> str:
    if chi in "子午卯酉":
        return "上"
    if chi in "寅申巳亥":
        return "中"
    return "下"


def phu_dau_va_nguyen(ngay: str) -> tuple[str, str]:
    """(phù đầu, nguyên) của một ngày can chi (L1-DC-02): phù đầu = ngày Giáp/Kỷ gần nhất trở về trước;
    chi phù đầu Tý Ngọ Mão Dậu → thượng, Dần Thân Tỵ Hợi → trung, Thìn Tuất Sửu Mùi → hạ."""
    i = LUC_THAP.index(ngay)
    p = LUC_THAP[i - CAN.index(ngay[0]) % 5]
    return p, _nguyen_theo_chi(p[1])


def tuan_thu(gio: str) -> tuple[str, str, int]:
    """(tuần thủ, nghi tuần thủ, số giờ từ Giáp k) của giờ can chi (L1-TT-01…03)."""
    i = LUC_THAP.index(gio)
    return LUC_THAP[i // 10 * 10], NGHI_TUAN_THU[i // 10], i % 10


def dia_ban(don: str, cuc: int) -> dict[int, str]:
    """Địa bàn: Mậu ở cung số cục, rồi Kỷ Canh Tân Nhâm Quý Đinh Bính Ất; dương tăng, âm giảm (L2-DB-06, L1-AD-05)."""
    c = chieu(don)
    return {buoc(cuc, c * i): TAM_KY_LUC_NGHI[i] for i in range(9)}


@dataclass(frozen=True)
class ThamSoCuc:
    don: str
    cuc: int
    gio: str               # can chi giờ
    tuan_thu: str
    nghi: str              # nghi tuần thủ (Giáp ẩn dưới nghi này)
    k: int                 # số giờ kể từ giờ Giáp của tuần
    cung_tuan_thu: int     # cung có nghi tuần thủ trên địa bàn (L1-TT-04)
    truc_phu: str          # sao gốc cung tuần thủ; ở Trung 5 là Thiên Cầm (L1-TT-06, L1-TP-07)
    truc_su: str           # môn gốc cung tuần thủ; ở Trung 5 là Trung môn (L1-TT-06); Chuyển Bàn: Tử môn
    cung_truc_su: int      # Trực Sử đi k bước từ cung tuần thủ, dương thuận âm nghịch, qua cả 5 (L2-PB-07, V3 a);
    #                        Chuyển Bàn: cung trước khi ký (tới 5 thì l2_chuyen_ban ký sang 2)
    tiet_khi: str = ""
    nguyen: str = ""
    phu_dau: str = ""


MON_GOC_8 = dict(zip(VONG_8, MON_8))  # môn gốc 8 cung ngoài của Chuyển Bàn


def tham_so_cuc(don: str, cuc: int, gio: str, tiet_khi: str = "", nguyen: str = "", phu: str = "", *,
                co_che: str = PHI_BAN) -> ThamSoCuc:
    if not 1 <= cuc <= 9:
        raise ValueError(f"số cục phải từ 1 đến 9, nhận {cuc}")
    if co_che not in (PHI_BAN, CHUYEN_BAN):
        raise ValueError(f"cơ chế lập bàn phải là {PHI_BAN!r} hoặc {CHUYEN_BAN!r}, nhận {co_che!r}")
    dia = dia_ban(don, cuc)
    cung_cua = {v: p for p, v in dia.items()}
    tt, nghi, k = tuan_thu(gio)
    s = cung_cua[nghi]
    if co_che == CHUYEN_BAN:
        mon = MON_GOC_8[2 if s == 5 else s]  # tuần thủ ở 5: Tử môn của Khôn 2 (L1-TP-04, L2-KG-04)
    else:
        mon = MON_9[s - 1]
    return ThamSoCuc(don, cuc, gio, tt, nghi, k, s, SAO[s - 1], mon, buoc(s, chieu(don) * k),
                     tiet_khi, nguyen, phu)


def tiet_dinh_cuc(t: datetime, tham_so: ThamSo = ThamSo(), kinh_do: float | None = None) -> TietKhi:
    """Tiết khí dùng để định cục Tháo Bổ tại thời điểm t, theo V32.
    (a) tiết đang hiệu lực đúng lúc t (L0-LP-17; KNCM tr.pdf 96–97 [in 68–69]).
    (b) tiết đang hiệu lực ở cuối thời thần (giờ 2 tiếng, theo giờ lập bàn V6) chứa t: cả thời thần có giao tiết tính
        vào tiết mới (L1-DC-26; TKCM tr.pdf 97–101 [in 77–81])."""
    if tham_so.V32 == "a":
        return tiet_khi_tai(t)
    g = gio_lap_ban(t, tham_so, kinh_do)
    dau = g.replace(minute=0, second=0, microsecond=0) - timedelta(hours=(g.hour + 1) % 2)
    return tiet_khi_tai(t + (dau + timedelta(hours=2) - g) - timedelta(seconds=1))


def dinh_cuc_thao_bo(tiet: str, ngay: str, gio: str, *, co_che: str = PHI_BAN) -> ThamSoCuc:
    """Tháo Bổ (L1-DC-03, L1-DC-04): tiết khí là tiết đang hiệu lực tại thời điểm (đổi đúng thời khắc giao tiết; với V32 b
    nơi gọi truyền tiết lấy từ tiet_dinh_cuc, đổi từ đầu thời thần có giao tiết),
    nguyên theo phù đầu của ngày đang có (ngày đổi theo V5; L1-DC-10 cục mới bắt đầu từ giờ Tý ngày phù đầu)."""
    p, nguyen = phu_dau_va_nguyen(ngay)
    don, cuc = cuc_cua(tiet, nguyen)
    return tham_so_cuc(don, cuc, gio, tiet, nguyen, p, co_che=co_che)


def dinh_cuc(phep: str, tiet: str, ngay: str, gio: str, *, co_che: str = PHI_BAN) -> ThamSoCuc:
    if phep == "thao_bo":
        return dinh_cuc_thao_bo(tiet, ngay, gio, co_che=co_che)
    sach = "Chuyển Bàn (TKCM)" if co_che == CHUYEN_BAN else "Phi Bàn (CQ)"
    raise ChuaHoTro(f"Phép định cục {phep!r} chưa lập trình ở bản 1; sách chủ đạo {sach} dùng Tháo Bổ")

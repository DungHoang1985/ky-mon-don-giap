# -*- coding: utf-8 -*-
"""Cấu hình 4 trục độc lập và tổ hợp cấm ghép C1–C7 (KHUNG mục 2, mục 5; CLAUDE.md quy tắc 1, 4, 7).

Thứ tự kiểm: tổ hợp cấm (C1–C6) trước, rồi phạm vi bản 1. C7 kiểm khi ghép kết luận (ghep_ket_luan).
"""
from dataclasses import dataclass
from enum import Enum

from .loi import ChuaCoNguon, ChuaHoTro, NgoaiPhamVi, ToHopCam


class CoChe(Enum):  # trục A
    CHUYEN_BAN = "Chuyển Bàn"
    PHI_BAN = "Phi Bàn"


class TangThoiGian(Enum):  # trục B
    NIEN = "Niên gia"
    NGUYET = "Nguyệt gia"
    NHAT = "Nhật gia"
    THOI = "Thời gia"


class PhepDinhCuc(Enum):  # trục C (Thời gia) + cách khởi cục riêng của các gia lớn
    TRI_NHUAN = "Trí Nhuận"
    THAO_BO = "Tháo Bổ"
    MAO_SON = "Mao Sơn"
    AM_BAN = "Định cục Âm Bàn"
    KHOI_CUC_THEO_PHAI = "Khởi cục riêng theo phái (Niên/Nguyệt/Nhật gia)"


class HeLuanGiai(Enum):  # trục D
    DUONG_BAN = "Dương Bàn hiện đại"
    PHI_BAN_CO = "Phi Bàn cổ"
    MINH_PHAP = "Minh Pháp"
    AM_BAN = "Âm Bàn"


PHEP_THOI_GIA = {PhepDinhCuc.TRI_NHUAN, PhepDinhCuc.THAO_BO, PhepDinhCuc.MAO_SON}
# Cơ chế lập bàn mà mỗi hệ luận giải được viết cho (KHUNG mục 2 trục D); Âm Bàn chưa xác minh nên không ràng buộc
CO_CHE_CUA_HE = {HeLuanGiai.DUONG_BAN: CoChe.CHUYEN_BAN, HeLuanGiai.PHI_BAN_CO: CoChe.PHI_BAN,
                 HeLuanGiai.MINH_PHAP: CoChe.PHI_BAN}
SO_THAN_CUA_CO_CHE = {CoChe.CHUYEN_BAN: 8, CoChe.PHI_BAN: 9}  # KHUNG mục 2 trục A
# Ngoại lệ C4, C6 chỉ thêm khi sách lõi phái B ghi rõ: (khóa) -> "sách · trang". Hiện chưa có.
NGOAI_LE_C4: dict = {}
NGOAI_LE_C6: dict = {}


@dataclass(frozen=True)
class CauHinh:
    co_che: CoChe
    tang: TangThoiGian
    phep_dinh_cuc: tuple  # một hoặc nhiều PhepDinhCuc (nhiều hơn một → C5)
    he_luan_giai: HeLuanGiai
    so_than: int | None = None              # None = theo cơ chế
    bo_cach_cuc: HeLuanGiai | None = None   # phái của bộ cách cục, dụng thần; None = theo hệ luận giải


def kiem_to_hop(ch: CauHinh) -> None:
    """Báo ToHopCam (mã C1…C6) nếu cấu hình là tổ hợp cấm ghép."""
    phep = tuple(ch.phep_dinh_cuc)
    if len(set(phep)) > 1:
        raise ToHopCam("C5", "Một bàn chỉ có một số cục, không dùng hai phép định cục: "
                       + ", ".join(p.value for p in phep))
    for p in phep:
        if p in PHEP_THOI_GIA and ch.tang != TangThoiGian.THOI:
            raise ToHopCam("C1", f"{p.value} là phép định cục của Thời gia, không dùng cho {ch.tang.value}")
        if ch.he_luan_giai == HeLuanGiai.AM_BAN and p in PHEP_THOI_GIA:
            raise ToHopCam("C3", f"Luận Âm Bàn phải dùng cách định cục riêng của Âm Bàn, không dùng {p.value}")
    if ch.he_luan_giai == HeLuanGiai.MINH_PHAP and ch.co_che == CoChe.CHUYEN_BAN:
        raise ToHopCam("C2", "Minh Pháp được viết cho Phi Bàn (KHUNG nguồn [4]), không chạy trên Chuyển Bàn")
    so_than = ch.so_than if ch.so_than is not None else SO_THAN_CUA_CO_CHE[ch.co_che]
    if so_than != SO_THAN_CUA_CO_CHE[ch.co_che] and (ch.co_che, so_than) not in NGOAI_LE_C4:
        raise ToHopCam("C4", f"{ch.co_che.value} dùng {SO_THAN_CUA_CO_CHE[ch.co_che]} thần, không dùng {so_than} thần")
    can = CO_CHE_CUA_HE.get(ch.he_luan_giai)
    if can is not None and can != ch.co_che and (ch.he_luan_giai, ch.co_che) not in NGOAI_LE_C6:
        raise ToHopCam("C6", f"Hệ luận giải {ch.he_luan_giai.value} viết cho {can.value}, "
                       f"không áp lên bàn {ch.co_che.value}")
    bo = ch.bo_cach_cuc or ch.he_luan_giai
    if bo != ch.he_luan_giai and (bo, ch.he_luan_giai) not in NGOAI_LE_C6:
        raise ToHopCam("C6", f"Cách cục, dụng thần của {bo.value} không áp lên bàn của {ch.he_luan_giai.value}")


def kiem_pham_vi(ch: CauHinh) -> None:
    """Báo NgoaiPhamVi / ChuaCoNguon cho phần bản 1 không làm (CLAUDE.md quy tắc 7; KHUNG mục 7)."""
    if ch.he_luan_giai == HeLuanGiai.AM_BAN or PhepDinhCuc.AM_BAN in ch.phep_dinh_cuc:
        raise NgoaiPhamVi("Âm Bàn để sau bản 1")
    if ch.tang in (TangThoiGian.NIEN, TangThoiGian.NGUYET):
        raise NgoaiPhamVi(f"{ch.tang.value} ngoài phạm vi bản 1")
    if ch.tang == TangThoiGian.NHAT and ch.co_che == CoChe.PHI_BAN:
        raise ChuaCoNguon("Nhật gia Phi Bàn chưa có nguồn trong CQ (KHUNG mục 7; anh Dũng duyệt 04/11/2026)")
    if ch.tang == TangThoiGian.NHAT and ch.co_che == CoChe.CHUYEN_BAN:
        raise ChuaHoTro("Nhật gia Chuyển Bàn chưa lập trình ở bản 1: Thần Kỳ Chi Môn chỉ dạy Thời gia (tr.pdf 62 [in 42]); "
                        "nguồn Nhật gia là sách tham khảo DGDN (KE_HOACH_L2_CHUYEN_BAN mục 6)")


def kiem_cau_hinh(ch: CauHinh) -> None:
    kiem_to_hop(ch)
    kiem_pham_vi(ch)


def kiem_thao_bo(ch: CauHinh, ten_co_che: str) -> None:
    """Bản 1 chỉ lập bàn Thời gia bằng Tháo Bổ (cả ba sách chủ đạo dùng Tháo Bổ, KHUNG mục 7; Chuyển Bàn: anh Dũng chốt
    10/11/2026 không làm siêu thần, trí nhuận). Trí Nhuận, Mao Sơn hợp lệ về tổ hợp nhưng chưa lập trình → ChuaHoTro
    (trước 13/11/2026 là ValueError thường; audit T2)."""
    if tuple(ch.phep_dinh_cuc) != (PhepDinhCuc.THAO_BO,):
        raise ChuaHoTro(f"Bản 1 {ten_co_che} chỉ dùng Tháo Bổ (không làm siêu thần, trí nhuận); "
                        f"{', '.join(p.value for p in ch.phep_dinh_cuc)} chưa lập trình")


# Công thức U1-b của KHUNG mục 5: chiêm đoán theo Phi Bàn
PHI_BAN_U1B = CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.PHI_BAN_CO)
# Công thức U1 của KHUNG mục 5: chiêm đoán theo Chuyển Bàn (Dương Bàn hiện đại, Thần Kỳ Chi Môn)
CHUYEN_BAN_U1 = CauHinh(CoChe.CHUYEN_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.DUONG_BAN)
# Chiêm đoán Thời gia theo Minh Pháp (KHUNG nguồn [4]: Minh Pháp viết cho Phi Bàn; KHUNG mục 7: cả ba sách chủ đạo dùng
# Tháo Bổ). Dùng từ L3 Minh Pháp (05/12/2026).
MINH_PHAP_U1 = CauHinh(CoChe.PHI_BAN, TangThoiGian.THOI, (PhepDinhCuc.THAO_BO,), HeLuanGiai.MINH_PHAP)


def ghep_ket_luan(cac_ket_luan: list[tuple[HeLuanGiai, str]]) -> str:
    """Ghép kết luận của MỘT hệ luận giải. Hai phái khác nhau → C7 (chỉ được hiển thị song song)."""
    he = {h for h, _ in cac_ket_luan}
    if len(he) > 1:
        raise ToHopCam("C7", "Không ghép kết luận của hai phái thành một kết luận; hiển thị song song: "
                       + ", ".join(sorted(h.value for h in he)))
    return "\n".join(k for _, k in cac_ket_luan)


def hien_thi_song_song(cac_ket_luan: list[tuple[HeLuanGiai, str]]) -> dict:
    """Kết luận theo từng phái, đặt cạnh nhau, không cộng gộp (C7)."""
    kq: dict = {}
    for h, k in cac_ket_luan:
        kq.setdefault(h, []).append(k)
    return kq

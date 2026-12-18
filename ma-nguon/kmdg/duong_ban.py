# -*- coding: utf-8 -*-
"""Lối vào luận đoán L5 khung Dương Bàn (Chuyển Bàn) theo TKCM và KNCM: gom yếu tố, quan hệ, chủ–khách, quyết sách,
ứng kỳ của một bàn (kmdg.l5_duong_ban_yeu_to, l5_duong_ban_chu_khach, l5_duong_ban_ung_ky).

Kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 3. L5 khung: dụng thần do người dùng chọn (mặc định 日干, 时干 — 「日干和时干一般
是其主要纲领」, TKCM tr.pdf 178). Lượt 4a (05/12/2026): mục dụng thần theo việc (疾病, 婚姻, 怀孕, 求学, 工作…;
l5_duong_ban_dung_than) qua luan_doan_theo_muc / luan_doan_muc_tu_thoi_diem. Không cộng cát hung, không kết luận.
C7: kết luận Dương Bàn và Phi Bàn chỉ hiện song song, không ghép (to_hop.hien_thi_song_song).
"""
from dataclasses import dataclass
from datetime import datetime
from itertools import combinations

from .bien_the import ThamSo
from .hon_nhan_hai_ben import kiem_nam_sinh, kiem_vai_ta
from .chuyen_ban import KetQuaChuyenBan, lap_ban_tu_thoi_diem
from .l5_duong_ban_chu_khach import ChuKhachDB, QuyetSachDB, chu_khach, quyet_sach
from .l5_duong_ban_dung_than import MUC as MUC_DB_THEO_MA, SU_VIEC_DB, dung_than_cua, luan_doan_muc
from .l5_duong_ban_ung_ky import UngKyDB, moc_ung_ky
from .l5_duong_ban_yeu_to import (DUNG_THAN_MAC_DINH, NguCanhDB, canh_bao_cao_thap, cao_thap, cap_khac_ung, doc_xem, hoanh_xem,
                                  kiem_c6, nam_menh_chi, xa_gan)


@dataclass(frozen=True)
class LuanDoanDB:
    dung_than: tuple
    nam_menh: str | None
    vi_tri: dict          # yếu tố -> tuple[ViTriDB]
    cao_thap: dict        # "yếu tố@cung" -> tuple[TrangThaiDB] (L3)
    hoanh_xem: tuple      # QuanHeDB giữa từng cặp dụng thần
    doc_xem: dict         # cung -> tuple[QuanHeDB] ở các cung có dụng thần
    xa_gan: tuple         # TinHieuDB
    nam_menh_chi: tuple   # TinHieuDB
    cap_khac_ung: dict    # cung -> tuple[CapDB]
    chu_khach: ChuKhachDB
    quyet_sach: QuyetSachDB
    ung_ky: UngKyDB
    canh_bao: tuple


def luan_doan(nc: NguCanhDB, dung_than=DUNG_THAN_MAC_DINH) -> LuanDoanDB:
    dung_than = tuple(dung_than)
    vt = {yt: nc.vi_tri(yt) for yt in dung_than}
    cung = sorted({v.cung for ds in vt.values() for v in ds})
    hx = tuple(q for a, b in combinations(dung_than, 2) for q in hoanh_xem(nc, a, b))
    return LuanDoanDB(dung_than, nc.nam_menh, vt, cao_thap(nc, dung_than), hx, {p: tuple(doc_xem(nc, p)) for p in cung},
                      tuple(xa_gan(nc, dung_than)), tuple(nam_menh_chi(nc)), cap_khac_ung(nc, dung_than),
                      chu_khach(nc, cung or None), quyet_sach(nc), moc_ung_ky(nc, dung_than),
                      tuple(nc.canh_bao) + tuple(canh_bao_cao_thap(nc, dung_than)))


def ngu_canh(kq: KetQuaChuyenBan, nam_menh: str | None = None, nam_sinh_nam: str | None = None,
             nam_sinh_nu: str | None = None, su_viec=()) -> NguCanhDB:
    kiem_c6(kq.ban)
    tt = kq.tu_tru
    return NguCanhDB(kq.ban, tt.nam, tt.thang, tt.ngay, nam_menh, kq.ban.tham_so, tt.gio_lap_ban, nam_sinh_nam=nam_sinh_nam,
                     nam_sinh_nu=nam_sinh_nu, su_viec=frozenset(su_viec or ()))


def kiem_su_viec(muc: str, su_viec) -> None:
    """su_viec: None hoặc danh sách mã lấy trong SU_VIEC_DB[muc] (17/12/2026, E-e câu 4 A). Sai → ValueError lời Việt."""
    if su_viec is None:
        return
    co = SU_VIEC_DB.get(muc, {})
    if not isinstance(su_viec, (list, tuple)) or any(not isinstance(x, str) or x not in co for x in su_viec):
        raise ValueError(f"su_viec của mục {muc} phải là danh sách lấy trong: {', '.join(co) or '(mục không dùng)'}; "
                         f"nhận {str(su_viec)[:60]!r}")


def luan_doan_tu_thoi_diem(t: datetime, dung_than=DUNG_THAN_MAC_DINH, nam_menh: str | None = None,
                           tham_so: ThamSo = ThamSo(), kinh_do: float | None = None) -> tuple:
    """(KetQuaChuyenBan, LuanDoanDB) của một thời điểm."""
    kq = lap_ban_tu_thoi_diem(t, tham_so, kinh_do)
    return kq, luan_doan(ngu_canh(kq, nam_menh), dung_than)


def luan_doan_theo_muc(nc: NguCanhDB, muc: str, vai_chon: dict | None = None, vai_ta: str | None = None,
                       goi_y_huong: bool = True) -> tuple:
    """(LuanDoanMucDB, LuanDoanDB): câu sách của mục dụng thần theo việc (lượt 4a, l5_duong_ban_dung_than) và L5 khung với
    dụng thần là các vai chính của mục (vd 疾病: 天芮, 天心, 乙, 日干). LuanDoanMucDB có thêm loi_luan, goi_y_huong (LL-5,
    kmdg/loi_luan_duong_ban.py): vai_ta '主' / '客' / None — phía người hỏi cho câu lợi một bên (DB-TJ, DB-JS); mục hôn nhân
    DB-HN nhận thêm '男家' (người hỏi ở phía nhà trai) / '女家' (phía nhà gái) — chỉ đổi chữ «bên bạn» / «bên kia» của lời luận,
    không đổi cách xét (bước 4 (3a), kmdg/hon_nhan_hai_ben.py); goi_y_huong False → khóa goi_y_huong = None.
    Năm sinh bên nam / bên nữ (DB-HN) đi theo ngữ cảnh: NguCanhDB(…, nam_sinh_nam=…, nam_sinh_nu=…)."""
    kiem_vai_ta(muc, vai_ta)
    kiem_nam_sinh(muc, getattr(nc, "nam_sinh_nam", None), getattr(nc, "nam_sinh_nu", None))
    if type(goi_y_huong) is not bool:
        raise ValueError(f"goi_y_huong phải là True / False; nhận {goi_y_huong!r}")
    ldm = luan_doan_muc(nc, muc, vai_chon)
    ld = luan_doan(nc, dung_than_cua(MUC_DB_THEO_MA[muc], vai_chon))
    from .loi_luan_duong_ban import gan_loi_luan
    return gan_loi_luan(nc, ldm, vai_ta, goi_y_huong), ld


def luan_doan_muc_tu_thoi_diem(t: datetime, muc: str, nam_menh: str | None = None, vai_chon: dict | None = None,
                               tham_so: ThamSo = ThamSo(), kinh_do: float | None = None, vai_ta: str | None = None,
                               goi_y_huong: bool = True, nam_sinh_nam: str | None = None,
                               nam_sinh_nu: str | None = None, su_viec=None) -> tuple:
    """(KetQuaChuyenBan, LuanDoanMucDB, LuanDoanDB) của một thời điểm và một mục. nam_sinh_nam, nam_sinh_nu: can chi năm sinh
    bên nam / bên nữ (tùy chọn, chỉ mục hôn nhân DB-HN; bước 4 (3a))."""
    kiem_vai_ta(muc, vai_ta)
    kiem_nam_sinh(muc, nam_sinh_nam, nam_sinh_nu)
    kiem_su_viec(muc, su_viec)
    kq = lap_ban_tu_thoi_diem(t, tham_so, kinh_do)
    return (kq, *luan_doan_theo_muc(ngu_canh(kq, nam_menh, nam_sinh_nam, nam_sinh_nu, su_viec), muc, vai_chon, vai_ta,
                                    goi_y_huong))

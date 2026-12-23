# -*- coding: utf-8 -*-
"""Đổi kết quả của kmdg sang JSON thuần (chuỗi, số, bool, null, list, dict khóa chuỗi) để giao diện web dùng.

Căn cứ: GHEP_WEB_TRACH_NHAT.md mục 3 (hợp đồng đầu ra) — điều 2 (JSON thuần, không tuple trần), điều 3 (mỗi kết luận
mang nguồn: mã quy tắc · sách · trang · trạng thái), điều 5 (không đọc tệp lúc chạy), điều 8 (danh mục biến thể),
điều 9 (danh mục mục dụng thần). Chỉ đổi dạng dữ liệu, không tính lại gì: logic tính nằm ở các tầng L0–L5.

Hàm công khai:
- ket_qua_json(kq)                 KetQua của phi_ban.lap_ban_tu_thoi_diem → {cau_hinh, tham_so, tu_tru, cuc, ban,
                                   trang_thai, cach_cuc}
- ket_qua_chuyen_ban_json(kq)      KetQuaChuyenBan của chuyen_ban.lap_ban_tu_thoi_diem → {cau_hinh, tham_so, tu_tru, cuc, ban,
                                   trang_thai, cach_cuc} (L3, L4 Dương Bàn thêm 12/11/2026)
- luan_doan_chuyen_ban_json(ld)    LuanDoanDB của duong_ban.luan_doan → {dung_than, vi_tri, cao_thap, hoanh_xem, doc_xem,
                                   xa_gan, nam_menh_chi, cap_khac_ung, chu_khach, quyet_sach, ung_ky, canh_bao}
- lap_luan_doan_chuyen_ban_json(thoi_diem, dung_than, nam_menh, tham_so, kinh_do)
                                   đầu vào JSON → {ban: ket_qua_chuyen_ban_json, luan_doan: luan_doan_chuyen_ban_json}
- muc_chuyen_ban_json()            danh mục mục dụng thần theo việc Dương Bàn (lượt 4a): [{ma, ten_han, ten_viet, trang, vai,
                                   vai_chon, dung_than, so_cau, nguon}]
- luan_doan_muc_chuyen_ban_json(ldm) LuanDoanMucDB → {muc, ten, vai, vi_tri, cau, xem, cap_nguoc, canh_bao}
- lap_luan_doan_muc_chuyen_ban_json(thoi_diem, muc, nam_menh, vai_chon, tham_so, kinh_do)
                                   đầu vào JSON → {ban, muc: luan_doan_muc_chuyen_ban_json, luan_doan: L5 khung theo mục}
- ket_qua_minh_phap_json(kq)       KetQuaMinhPhap của minh_phap.lap_ban_tu_thoi_diem → {he_luan_giai, cau_hinh, tham_so,
                                   tu_tru, cuc, ban (gồm phep, lop_quat_nang, canh_bao), trang_thai (L3 Minh Pháp),
                                   cach_cuc (L4 Minh Pháp: 正格, 輔格, 奇格, 遍干, 周游…), luan_doan (L5 khung, lượt L5a:
                                   luan_doan_minh_phap_json)} (lượt L4b, 06/12/2026)
- lap_ban_minh_phap_json(thoi_diem, tham_so, kinh_do, nien_menh, cung_dung, ten_dung)
                                   đầu vào JSON → ket_qua_minh_phap_json (Phi Bàn × hệ Minh Pháp; không qua lap_ban_json,
                                   để đầu ra Phi Bàn cổ không đổi và không ghép kết luận hai hệ — C7)
- muc_minh_phap_json()             danh mục mục dụng thần theo việc Minh Pháp (lượt L5b): [{ma, ten_han, ten_viet, dung, can_menh,
                                   can_phuong, so_cau, ghi_chu, nguon}]
- luan_doan_muc_minh_phap_json(ldm) LuanDoanMucMP → {muc, ten, ten_viet, dung, cau, chua_ho_tro, chua_xet, canh_bao}
- lap_luan_doan_muc_minh_phap_json(thoi_diem, muc, tham_so, kinh_do, nien_menh, cung_phuong)
                                   đầu vào JSON → {ban: ket_qua_minh_phap_json (khung L5a với cung dụng chính), muc}
- lap_ban_json(thoi_diem, co_che)  đầu vào JSON (chuỗi ISO có múi giờ, co_che "phi_ban" / "chuyen_ban", tham_so {"V5": "a"…},
                                   kinh_do) → ket_qua_json hoặc ket_qua_chuyen_ban_json (cả hai L0–L4)
- luan_doan_json(ld)               LuanDoan của l5_dung_than.luan_doan → {muc, ten, nguon, vai, ap, khong_ap, …}
- luan_doan_tu_thoi_diem_json(cap) cặp (KetQua, LuanDoan) của luan_doan_tu_thoi_diem → {ban: …, luan_doan: …}
- bien_the_json()                  danh mục BIEN_THE: [{ma, ten, mac_dinh, trang_thai, gia_tri: {k: {noi_dung, nguon}}}]
- muc_json()                       danh mục MUC: [{ma, ten_viet, ten_han, nhom, nhom_viec, gan_trung, phan_biet,
                                   trang, vai, chu_khach, nguon}] (tên, nhóm: danh_muc.py)
- bang_khac_ung_json()             bảng tra 推占克应 CQ quyển 34 (L5c lượt 3): [{ma, phep, ten_phep, yeu_to, phu, chu,
                                   ghi_chu, nguon}] — tra theo yếu tố, không gắn vào bàn (anh Dũng duyệt 09/11/2026)
- bang_loai_than_json()            bảng tra quyển 35 (L5c lượt 4): 八门主事, 九星主事 (nen, khong_nen), 类神 (八卦, 九星,
                                   九神, 天干, 地支): [{ma, phep, ten_phep, yeu_to, chu, nen, khong_nen, ghi_chu, nguon}]
- nguon(ma, dan)                   khối nguồn của một mã quy tắc (dùng chung)

Khối nguồn: {"ma_quy_tac", "sach", "tr_pdf", "tr_in", "vi_tri", "trang_thai", "dan"} — sách, vị trí, trang in, trạng
thái lấy từ bản chụp nguon_quy_tac.py (sinh từ quy-tac/*.csv bằng cong_cu/lap_nguon_quy_tac.py); "dan" là chuỗi nguồn
mã tính đã ghi sẵn (vd "CQ tr.pdf 46 [in 31]"), rỗng nếu không có. Mã không có trong bảng → sách, trang null, trạng
thái "Cần soát: …" (test bắt trường hợp này).
"""
import dataclasses
from datetime import date, datetime, timezone
from enum import Enum

from .bien_the import BIEN_THE, CHUA_NOI, CHUYEN_BAN, DA_KHOA, HE_MINH_PHAP, PHI_BAN, ThamSo, bien_the_cua
from .chuyen_ban import KetQuaChuyenBan
from .co_so import CHI
from .duong_ban import LuanDoanDB
from .duong_ban import luan_doan_tu_thoi_diem as _luan_doan_cb
from .duong_ban import luan_doan_muc_tu_thoi_diem as _luan_doan_muc_cb
from .l5_duong_ban_dung_than import GHI_CHU_NGUOI_XEM as GHI_CHU_NGUOI_XEM_DB
from .l5_duong_ban_dung_than import MUC as MUC_DB_CB, NGUOI_HOI_DB, SU_VIEC_DB, ma_vai as ma_vai_cb
from .l3_duong_ban import trang_thai as trang_thai_db
from .l4_duong_ban import cach_cuc as cach_cuc_db
from .chuyen_ban import lap_ban_tu_thoi_diem as _lap_chuyen_ban
from .danh_muc import GAN_TRUNG, NHOM_VIEC, PHAN_BIET, TEN_VIET
from .goi_y_huong import ten_vai_huong
from .goi_y_phuong_phap import goi_y_phuong_phap_json
from .hon_nhan_hai_ben import MUC_HON_NHAN, PHIA as PHIA_HON_NHAN, kiem_nam_sinh
from .huong_dan import huong_dan_json
from .l5_chu_khach import NGUON as NGUON_CK
from .l5_dung_than import MUC, GC_NGUON, LuanDoan
from .l5_khac_ung_34 import BANG_34, PHEP as PHEP_34
from .l5_loai_than_35 import BANG_35, PHEP_35
from .l5_ung_ky import NGUON as NGUON_UK
from .minh_phap import KetQuaMinhPhap
from .minh_phap import lap_ban_tu_thoi_diem as _lap_minh_phap
from .minh_phap import luan_doan_muc_tu_thoi_diem as _luan_doan_muc_mp
from .l5_minh_phap_dung_than import CAU as CAU_MP, MUC as MUC_MP, LuanDoanMucMP
from .l0_lich import ngay_cua_tru, phuong_trinh_thoi_gian, sat_giao_tiet, sat_ranh_gioi_gio
from .loi import NgoaiPhamVi
from .nguon_quy_tac import NGUON_QUY_TAC
from .nhan_cau_bang import CHE_DO_HUONG, CHUA_CHAC, NHAN_CAU
from .loi_luan_duong_ban import vai_huong as vai_huong_db
from .phi_ban import KetQua
from .phi_ban import lap_ban_tu_thoi_diem as _lap_phi_ban
from .ten_viet import them_viet, tu_dien_viet

PHIEN_BAN = 1  # phiên bản dạng JSON; đổi tên trường thì tăng số để cầu nối bên web biết


def _co_viet(ham):
    """Lối vào công khai: thêm trường `<khóa>_viet` (và `<khóa>_khoa_viet`) cạnh trường có chữ Hán (ten_viet.them_viet;
    anh Dũng duyệt 07/12/2026, ke-hoach/KE_HOACH_VIET_HOA_JSON.md). Trường cũ giữ nguyên."""
    import functools

    @functools.wraps(ham)
    def boc(*a, **k):
        return them_viet(ham(*a, **k))
    return boc

# Mã quy tắc mà mã lập từng tầng dẫn (các mã ghi trong l0_lich.py, l1_cuc.py, l2_phi_ban.py; test kiểm hai điều: mã có
# trong bảng quy tắc và có ghi trong tệp mã tương ứng). Tứ trụ, cục, bàn không phải một câu kết luận mà là kết quả của
# cả chuỗi quy tắc, nên mang danh sách nguồn thay vì một nguồn.
QUY_TAC_TANG = {
    "tu_tru": ("L0-LP-02", "L0-LP-03", "L0-LP-04", "L0-LP-05", "L0-LP-13", "L0-LP-17"),
    "cuc": ("L1-AD-01", "L1-AD-05", "L1-DC-02", "L1-DC-03", "L1-DC-04", "L1-DC-10", "L1-SC-04", "L1-TP-07",
            "L1-TT-01", "L1-TT-04", "L1-TT-06", "L2-DB-06", "L2-PB-07"),
    "ban": ("L1-TT-07", "L2-DB-06", "L2-DB-13", "L2-KG-09", "L2-KG-11", "L2-PB-04", "L2-PB-06", "L2-PB-07", "L2-PB-08",
            "L2-PB-10", "L2-PB-11", "L2-TB-07", "L2-YT-09", "L2-YT-10"),
}
TEP_TANG = {"tu_tru": "l0_lich.py", "cuc": "l1_cuc.py", "ban": "l2_phi_ban.py"}
# Chuyển Bàn (TKCM): tứ trụ dùng chung; cục = phần dùng chung của l1_cuc.py + phần riêng Chuyển Bàn (tuần thủ ở 5, V32);
# bàn = các mã ghi trong l2_chuyen_ban.py. l1_cuc.py chứa mã của cả hai cơ chế (test kiểm hợp của hai danh sách).
QUY_TAC_TANG_CB = {
    "tu_tru": QUY_TAC_TANG["tu_tru"],
    "cuc": ("L0-LP-17", "L1-AD-01", "L1-AD-05", "L1-DC-02", "L1-DC-03", "L1-DC-04", "L1-DC-10", "L1-DC-26", "L1-SC-04",
            "L1-TP-04", "L1-TT-01", "L1-TT-04", "L2-DB-06", "L2-KG-04", "L2-NB-02"),
    "ban": ("L1-TP-05", "L2-DB-06", "L2-KG-02", "L2-KG-05", "L2-KG-06", "L2-KG-07", "L2-NB-03", "L2-NB-04", "L2-NB-05",
            "L2-TB-03", "L2-TB-05", "L2-TH-03", "L2-TH-04", "L2-TH-06", "L2-TH-07"),
}
TEP_TANG_CB = {"tu_tru": "l0_lich.py", "cuc": "l1_cuc.py", "ban": "l2_chuyen_ban.py"}
# Minh Pháp (lượt L4b): tứ trụ, cục như Phi Bàn; bàn = bàn Phi Bàn + các mã ghi trong l2_minh_phap.py (ám can chi MP-LD L2-YT-13;
# phép 括囊 V19 b / V24 b / V47 b: L2-TB-11, L2-NB-13, L2-PB-15).
QUY_TAC_L2_MP = ("L2-NB-13", "L2-PB-15", "L2-TB-11", "L2-YT-13")
LOP_CACH_MP = {"MP-LD": "sách chủ đạo MP-LD", "MP-TXL": "người giảng MP-TXL 2024"}


# ---------------------------------------------------------------- dùng chung

def _trang(vi_tri: str) -> str | None:
    return vi_tri[len("tr.pdf "):] if vi_tri.startswith("tr.pdf ") else None


def nguon(ma: str, dan: str = "") -> dict:
    """Khối nguồn của một mã quy tắc."""
    if ma in NGUON_QUY_TAC:
        sach, vi_tri, tr_in, tt = NGUON_QUY_TAC[ma]
        return {"ma_quy_tac": ma, "sach": sach or None, "tr_pdf": _trang(vi_tri), "tr_in": tr_in or None,
                "vi_tri": vi_tri or None, "trang_thai": tt, "dan": dan}
    return {"ma_quy_tac": ma or None, "sach": None, "tr_pdf": None, "tr_in": None, "vi_tri": None,
            "trang_thai": "Cần soát: mã không có trong bảng quy tắc" if ma else "Cần soát: không có mã quy tắc",
            "dan": dan}


def thuan(x):
    """Đổi đệ quy sang JSON thuần. Kiểu lạ → TypeError (để test bắt khi tầng tính thêm kiểu mới, không âm thầm str())."""
    if x is None or isinstance(x, (bool, int, float, str)):
        return x
    if isinstance(x, Enum):
        return thuan(x.value)
    if isinstance(x, (datetime, date)):
        return x.isoformat()
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {f.name: thuan(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, dict):
        return {str(k): thuan(v) for k, v in x.items()}
    if isinstance(x, (set, frozenset)):
        return sorted(thuan(v) for v in x)
    if isinstance(x, (list, tuple)):
        return [thuan(v) for v in x]
    raise TypeError(f"xuat_json: chưa biết đổi kiểu {type(x).__name__}")


def _theo_cung(d: dict, ham) -> dict:
    return {str(c): [ham(v) for v in d[c]] for c in sorted(d)}


# ---------------------------------------------------------------- lập bàn (L0–L4)

def tham_so_json(ts: ThamSo, co_che: str = PHI_BAN, he: str | None = None) -> dict:
    """{V…: {gia_tri, noi_dung, nguon, mac_dinh}} — giá trị đang dùng của từng biến thể áp cho cơ chế lập bàn `co_che` và hệ luận
    giải `he` (mặc định: hệ của đầu ra hiện có của cơ chế; Minh Pháp truyền HE_MINH_PHAP — sửa 07/12/2026, trước đó thiếu V19,
    V24, V44–V48), kèm nguồn. Biến thể của cơ chế khác không hiện (chúng không tham gia phép tính; khác mặc định thì đã bị chặn)."""
    ra = {}
    for ten in bien_the_cua(co_che, he):
        b, v = BIEN_THE[ten], getattr(ts, ten)
        ra[ten] = {"gia_tri": v, "noi_dung": b.gia_tri[v].mo_ta, "nguon": b.gia_tri[v].nguon,
                   "mac_dinh": v == b.mac_dinh}
    return ra


def _sat_giao_tiet(tt) -> dict | None:
    """Cảnh báo thời điểm sát thời khắc giao tiết (< 120 s; kế hoạch ghép web G0.6, D8): lịch khác có thể ra tứ trụ, cục khác."""
    s = sat_giao_tiet(tt.thoi_diem_utc) if tt.thoi_diem_utc is not None else None
    if s is None:
        return None
    return {**s, "loi": f"Thời điểm cách giờ giao {s['tiet']} {s['cach_giay']} giây: lịch tính bằng cách khác (vd lịch Chọn ngày "
                        "của Nhật trạch, lệch với lịch này tới khoảng 1 phút) có thể ra tứ trụ, tiết khí và cục khác.",
            "nguon": nguon("L0-LP-17")}


def _phut_giay(giay: int) -> str:
    p, g = divmod(abs(giay), 60)
    return " ".join(x for x in (f"{p} phút" if p else "", f"{g} giây" if g or not p else "") if x)


def _doi_gio(tt, tham_so) -> dict:
    """Khóa thêm của khối tu_tru khi không lập theo giờ đồng hồ (V6 khác a; V6 a trả {} nên đầu ra mặc định không đổi):
    - doi_gio (V6 c): giờ nhập, giờ chân thái dương, lệch bao nhiêu, canh giờ và trụ ngày có đổi không;
    - sat_ranh_gioi_gio (V6 b, c): chỉ có khi giờ lập bàn cách mốc đổi canh / đổi ngày không quá 1 phút."""
    v6, g, dh = tham_so.V6, tt.gio_lap_ban, tt.gio_dong_ho
    if v6 == "a" or dh is None:
        return {}
    ra, ten = {}, "Giờ chân thái dương" if v6 == "c" else "Giờ trung bình nơi xem"
    if v6 == "c":
        chan = g.replace(microsecond=0)
        lech = round((chan - dh.replace(microsecond=0)).total_seconds())
        canh = [CHI[((x.hour + 1) // 2) % 12] for x in (dh, g)]
        doi_ngay = ngay_cua_tru(dh, tham_so) != ngay_cua_tru(g, tham_so)
        ra["doi_gio"] = {
            "gio_dong_ho": thuan(dh), "gio_chan_thai_duong": thuan(chan), "lech_giay": lech,
            "phuong_trinh_thoi_gian_giay": round(phuong_trinh_thoi_gian(tt.thoi_diem_utc)),
            "canh_dong_ho": canh[0], "canh_chan_thai_duong": canh[1], "doi_canh": canh[0] != canh[1], "doi_ngay": doi_ngay,
            "loi": f"Giờ đồng hồ {dh:{'%H:%M:%S' if dh.second else '%H:%M'}}; giờ chân thái dương {chan:%H:%M:%S}, " + (
                "trùng giờ đồng hồ." if lech == 0 else f"{'nhanh' if lech > 0 else 'chậm'} hơn đồng hồ {_phut_giay(lech)}.")}
    s = sat_ranh_gioi_gio(g)
    if s is not None:
        ra["sat_ranh_gioi_gio"] = {**s, "loi": f"Sát ranh giới giờ: {ten[0].lower() + ten[1:]} {g:%H:%M:%S} " + (
                                                   f"chỉ cách mốc {s['moc']} có {s['cach_giay']} giây" if s["cach_giay"] else
                                                   f"rơi đúng mốc {s['moc']}") + f", là lúc đổi canh giờ" + (" và đổi ngày" if s["doi_ngay"] else "")
                                               + ". Đồng hồ hay kinh độ lệch một chút là ra bàn khác; nên lập thêm bàn của canh bên cạnh để so."}
    return ra


def _tu_tru_json(tt, quy_tac, tham_so) -> dict:
    return {**_doi_gio(tt, tham_so), "nam": tt.nam, "thang": tt.thang, "ngay": tt.ngay, "gio": tt.gio,
            "tiet_khi": thuan(tt.tiet_khi), "gio_lap_ban": thuan(tt.gio_lap_ban), "sat_giao_tiet": _sat_giao_tiet(tt),
            "nguon": [nguon(m) for m in quy_tac]}


def _trang_thai_l3(t) -> dict:
    return {"ten": t.ten, "doi_tuong": t.doi_tuong, "ghi_chu": t.ghi_chu, "nguon": nguon(t.quy_tac)}


def _cach_cuc_l4(c) -> dict:
    return {"ten": c.ten, "loai": c.loai, "cung": c.cung, "lop": c.lop, "doi_tuong": c.doi_tuong,
            "hieu_luc": [{"dieu_kien": thuan(dk), "du": du} for dk, du in c.hieu_luc], "ghi_chu": c.ghi_chu,
            "nguon": nguon(c.quy_tac)}


def ket_qua_json(kq: KetQua) -> dict:
    tt, ban, l3, l4 = kq.tu_tru, kq.ban, kq.trang_thai, kq.cach_cuc
    return {
        "phien_ban": PHIEN_BAN,
        "cau_hinh": thuan(kq.cau_hinh),
        "tham_so": tham_so_json(ban.tham_so),
        "khac_mac_dinh": thuan(ban.tham_so.khac_mac_dinh()),
        "tu_tru": _tu_tru_json(tt, QUY_TAC_TANG["tu_tru"], ban.tham_so),
        "cuc": {**thuan(ban.cuc), "sat_giao_tiet": _sat_giao_tiet(tt), "nguon": [nguon(m) for m in QUY_TAC_TANG["cuc"]]},
        "ban": {"cung_can_gio": ban.cung_can_gio, "o": {str(c): thuan(ban.o[c]) for c in sorted(ban.o)},
                "nguon": [nguon(m) for m in QUY_TAC_TANG["ban"]]},
        "trang_thai": {"gio": l3.gio, "ngay": l3.ngay, "thang": l3.thang, "khong_gio": l3.khong_gio,
                       "khong_ngay": l3.khong_ngay, "ma_gio": l3.ma_gio, "phuc_ngam": thuan(l3.phuc_ngam),
                       "phan_ngam": thuan(l3.phan_ngam), "toan_ban": [_trang_thai_l3(t) for t in l3.toan_ban],
                       "cung": _theo_cung(l3.cung, _trang_thai_l3)},
        "cach_cuc": {"gio": l4.gio, "toan_ban": [_cach_cuc_l4(c) for c in l4.toan_ban],
                     "cung": _theo_cung(l4.cung, _cach_cuc_l4),
                     "chua_xet": [{"ly_do": ly, "nguon": nguon(ma)} for ma, ly in l4.chua_xet]},
    }


def _cach_db(c) -> dict:
    return {**_cach_cuc_l4(c), "ten_khac": list(c.ten_khac), "vai": c.vai,
            "loi": [{"sach": s, "nguyen_van": l} for s, l in c.loi]}


def ket_qua_chuyen_ban_json(kq: KetQuaChuyenBan) -> dict:
    """Bàn Chuyển Bàn (L0–L4), cùng dạng ket_qua_json: tứ trụ, cục, bàn mỗi phần mang danh sách nguồn. Ô có thêm
    dia_can_ky, thien_sao_ky, thien_can_ky, ky_vao; không có dia_than, am_can. cuc.cung_truc_su là cung đếm được (có thể
    là 5); cuc.cung_truc_su_ky = ban.cung_truc_su là cung môn Trực Sử đứng (5 → 2). trang_thai (L3 Dương Bàn) và
    cach_cuc (L4 Dương Bàn: thêm ten_khac, vai chính / tham khảo, lời nguyên văn hai sách) — thêm 12/11/2026."""
    tt, ban = kq.tu_tru, kq.ban
    l3 = trang_thai_db(ban, tt.ngay, tt.thang)
    l4 = cach_cuc_db(ban, l3, tt.nam, tt.thang, tt.ngay)
    return {
        "phien_ban": PHIEN_BAN,
        "cau_hinh": thuan(kq.cau_hinh),
        "tham_so": tham_so_json(ban.tham_so, CHUYEN_BAN),
        "khac_mac_dinh": thuan(ban.tham_so.khac_mac_dinh()),
        "tu_tru": _tu_tru_json(tt, QUY_TAC_TANG_CB["tu_tru"], ban.tham_so),
        "cuc": {**thuan(ban.cuc), "cung_truc_su_ky": ban.cung_truc_su, "tiet_dinh_cuc": thuan(kq.tiet_dinh_cuc),
                "sat_giao_tiet": _sat_giao_tiet(tt),
                "nguon": [nguon(m) for m in QUY_TAC_TANG_CB["cuc"]]},
        "ban": {"cung_can_gio": ban.cung_can_gio, "cung_truc_phu": ban.cung_truc_phu, "cung_truc_su": ban.cung_truc_su,
                "o": {str(c): thuan(ban.o[c]) for c in sorted(ban.o)},
                "nguon": [nguon(m) for m in QUY_TAC_TANG_CB["ban"]]},
        "trang_thai": {"gio": l3.gio, "ngay": l3.ngay, "thang": l3.thang, "khong_gio": l3.khong_gio,
                       "khong_ngay": l3.khong_ngay, "ma_gio": l3.ma_gio, "phuc_ngam": thuan(l3.phuc_ngam),
                       "phan_ngam": thuan(l3.phan_ngam), "toan_ban": [_trang_thai_l3(t) for t in l3.toan_ban],
                       "cung": _theo_cung(l3.cung, _trang_thai_l3)},
        "cach_cuc": {"gio": l4.gio, "toan_ban": [_cach_db(c) for c in l4.toan_ban], "cung": _theo_cung(l4.cung, _cach_db),
                     "chua_xet": [{"ly_do": ly, "nguon": nguon(ma)} for ma, ly in l4.chua_xet]},
    }


def _cach_mp(c) -> dict:
    """Một cách L4 Minh Pháp; lop theo sách của mã quy tắc (MP-LD hay lớp người giảng MP-TXL)."""
    n = nguon(c.quy_tac)
    return {"ten": c.ten, "nhom": c.nhom, "doi_tuong": c.doi_tuong, "ghi_chu": c.ghi_chu, "tinh_chat": c.tinh_chat,
            "y_nghia": c.y_nghia, "lop": LOP_CACH_MP.get(n["sach"], n["sach"]), "nguon": n}


def ket_qua_minh_phap_json(kq: KetQuaMinhPhap) -> dict:
    """Bàn Minh Pháp (L0–L4). ban.o như Phi Bàn (am_can của ô là ám can Phi Bàn CQ, không dùng ở Minh Pháp); ban.phep "鸣法" /
    "括囊"; ban.lop_quat_nang: lớp ám của phép 括囊 (V47 b, bài giảng MP-TXL tr.pdf 14–17: 9 can chi, không 癸), null khi 鸣法;
    trang_thai.am: ám can chi địa bàn MP-LD của L3 (10 can chi, có 癸) — hai lớp khác nguồn, hiện tách nhãn (QUYET_DINH L4b F7).
    cach_cuc: mỗi cách có nhom, tinh_chat (吉格 / 凶格 của bảng người giảng), y_nghia, lop và khối nguồn."""
    tt, bmp, l3, l4 = kq.tu_tru, kq.ban, kq.trang_thai, kq.cach_cuc
    ban = bmp.ban
    qn = bmp.quat_nang
    lop_qn = None if qn is None else {
        "nhan": "lớp ám phép 括囊 (bài giảng MP-TXL 2024; 9 can chi, không 癸)",
        "am_dia": thuan(qn.am_dia), "am_thien": thuan(qn.am_thien), "am_nhan": thuan(qn.am_nhan), "am_su": thuan(qn.am_su),
        "am_truc_su": qn.am_truc_su, "cung_am_truc_su": qn.cung_am_truc_su,
        "nguon": [nguon(m) for m in ("L2-TB-11", "L2-NB-13", "L2-PB-15")]}
    return {
        "phien_ban": PHIEN_BAN,
        "he_luan_giai": "minh_phap",
        "cau_hinh": thuan(kq.cau_hinh),
        "tham_so": tham_so_json(ban.tham_so, PHI_BAN, HE_MINH_PHAP),
        "khac_mac_dinh": thuan(ban.tham_so.khac_mac_dinh()),
        "tu_tru": _tu_tru_json(tt, QUY_TAC_TANG["tu_tru"], ban.tham_so),
        "cuc": {**thuan(ban.cuc), "sat_giao_tiet": _sat_giao_tiet(tt), "nguon": [nguon(m) for m in QUY_TAC_TANG["cuc"]]},
        "ban": {"phep": bmp.phep, "cung_can_gio": ban.cung_can_gio, "o": {str(c): thuan(ban.o[c]) for c in sorted(ban.o)},
                "lop_quat_nang": lop_qn, "canh_bao": list(bmp.canh_bao),
                "nguon": [nguon(m) for m in QUY_TAC_TANG["ban"] + QUY_TAC_L2_MP]},
        "trang_thai": {"gio": l3.gio, "ngay": l3.ngay, "thang": l3.thang, "nien_menh": l3.nien_menh,
                       "khong_gio": l3.khong_gio, "can_khong": l3.can_khong, "cung_ten": thuan(l3.cung_ten),
                       "am": {"nhan": "ám can chi địa bàn MP-LD (L3; 10 can chi, có 癸)",
                              "cung": {str(c): list(v) for c, v in sorted(l3.am.items())}, "nguon": nguon("L2-YT-13")},
                       "toan_ban": [_trang_thai_l3(t) for t in l3.toan_ban], "cung": _theo_cung(l3.cung, _trang_thai_l3)},
        "cach_cuc": {"luc_than": {str(c): v for c, v in sorted(l4.luc_than.items())},
                     "toan_ban": [_cach_mp(c) for c in l4.toan_ban], "cung": _theo_cung(l4.cung, _cach_mp)},
        "luan_doan": luan_doan_minh_phap_json(kq.luan_doan),
    }


def luan_doan_minh_phap_json(ld) -> dict:
    """Khung L5 Minh Pháp (lượt L5a): vi_tri (三乙四宫 + 年命 + 用神, mỗi vai một mục, trùng cung không gộp), cau (mỗi câu: khóa,
    mục, đối tượng, lời sách, ý, bằng chứng, ứng kỳ, lớp, nguồn), chua_ho_tro (câu có nguồn nhưng chưa lập: lý do + nguồn), chua_xet
    (câu thiếu đầu vào lần gọi này), canh_bao. Không cộng cát hung."""
    return {
        "cung_dung": ld.cung_dung, "ten_dung": ld.ten_dung,
        "vi_tri": [{"vai": v.vai, "cung": v.cung, "y_nghia": v.y_nghia, "cach": list(v.cach), "ghi_chu": v.ghi_chu}
                   for v in ld.vi_tri],
        "cau": [_cau_mp(c) for c in ld.cau],
        "chua_ho_tro": [{"ly_do": ly, "nguon": nguon(ma)} for ma, ly in ld.chua_ho_tro],
        "chua_xet": [{"ly_do": ly, "nguon": nguon(ma)} for ma, ly in ld.chua_xet],
        "canh_bao": list(ld.canh_bao),
    }


def _ngan(x, n: int = 60) -> str:
    """repr rút ngắn của đầu vào sai để ghi vào lời báo lỗi (không chép nguyên chuỗi dài người gửi vào)."""
    r = repr(x)
    return r if len(r) <= n else r[:n] + "…"


def kiem_kinh_do(kinh_do) -> None:
    """kinh_do: None hoặc số thực / nguyên trong −180…180 (không nhận bool, chuỗi) — kế hoạch ghép web G0.4."""
    if kinh_do is None:
        return
    if type(kinh_do) not in (int, float) or not (-180.0 <= kinh_do <= 180.0):
        raise ValueError(f"kinh_do phải là số độ kinh từ −180 đến 180 (vd 105.8); nhận {_ngan(kinh_do)}")


def _kieu(ten: str, x, chuoi: bool = False, ds_chuoi: bool = False, bang_ds: bool = False) -> None:
    """Chặn sai kiểu ở lối vào JSON (G0.1: sai kiểu phải ra ValueError → web trả 400, không lọt TypeError / AttributeError → 500).
    None luôn được (= không nhập). chuoi: str; ds_chuoi: list các str; bang_ds: {str: [str, …]}."""
    if x is None:
        return
    if chuoi and not isinstance(x, str):
        raise ValueError(f"{ten} phải là chữ; nhận {_ngan(x)}")
    if ds_chuoi and not (isinstance(x, list) and all(isinstance(y, str) for y in x)):
        raise ValueError(f"{ten} phải là danh sách chữ (vd [\"日干\", \"时干\"]); nhận {_ngan(x)}")
    if bang_ds and not (isinstance(x, dict) and all(isinstance(k, str) and isinstance(v, list) and all(isinstance(y, str) for y in v)
                                                      for k, v in x.items())):
        raise ValueError(f"{ten} phải là bảng {{vai: [yếu tố, …]}} (vd {{\"考生\": [\"时干\"]}}); nhận {_ngan(x)}")


def _thoi_diem_va_tham_so(thoi_diem: str, tham_so: dict | None, kinh_do=None) -> tuple:
    """Kiểm đầu vào chung của các lối vào JSON: thoi_diem chuỗi ISO có múi giờ, tham_so {"V…": "a"…}, kinh_do (G0.4)."""
    if not isinstance(thoi_diem, str):
        raise ValueError(f"thoi_diem phải là chuỗi ISO có múi giờ, vd '2026-11-10T09:30:00+07:00'; nhận {_ngan(thoi_diem)}")
    try:
        t = datetime.fromisoformat(thoi_diem)
    except ValueError:
        raise ValueError(f"thoi_diem phải là chuỗi ISO có múi giờ, vd '2026-11-10T09:30:00+07:00'; nhận {_ngan(thoi_diem)}") from None
    if t.tzinfo is None:
        raise ValueError(f"thoi_diem phải có múi giờ, vd '2026-11-10T09:30:00+07:00'; nhận {_ngan(thoi_diem)}")
    try:
        t.astimezone(timezone.utc)
    except OverflowError:  # vd "0001-01-01T00:00:00+14:00" (phản biện 07/12/2026): lịch chỉ tính 1901–2051 UTC
        raise NgoaiPhamVi(f"Thời điểm {_ngan(thoi_diem)} ngoài phạm vi lịch: chỉ tính được từ 01/01/1901 đến 31/12/2051 (giờ UTC).") from None
    if tham_so is not None and not isinstance(tham_so, dict):
        raise ValueError(f"tham_so phải là bảng {{\"V5\": \"a\", …}}; nhận {_ngan(tham_so)}")
    la = sorted(str(k) for k in set(tham_so or {}) - set(BIEN_THE))
    if la:
        raise ValueError(f"tham_so có biến thể không khai báo: {_ngan(', '.join(la))}")
    sai = [k for k, v in (tham_so or {}).items() if not isinstance(v, str)]
    if sai:
        raise ValueError(f"giá trị biến thể phải là chữ (vd \"a\"): {', '.join(sai)}")
    kiem_kinh_do(kinh_do)
    return t, ThamSo(**(tham_so or {}))


@_co_viet
def lap_ban_minh_phap_json(thoi_diem: str, tham_so: dict | None = None, kinh_do: float | None = None,
                           nien_menh: str | None = None, cung_dung: int | None = None, ten_dung: str = "") -> dict:
    """Đầu vào công khai dạng JSON cho hệ Minh Pháp (lượt L4b; khối luan_doan từ lượt L5a): thoi_diem chuỗi ISO có múi giờ,
    tham_so {"V…": "a"…} (phép 括囊: {"V19": "b", "V24": "b", "V47": "b"}), kinh_do (V6 b/c), nien_menh can chi năm sinh (tùy chọn),
    cung_dung số cung dụng thần 1…9 và ten_dung tên để hiện (tùy chọn; không có thì cung can giờ làm 发端宫)."""
    t, ts = _thoi_diem_va_tham_so(thoi_diem, tham_so, kinh_do)
    return ket_qua_minh_phap_json(_lap_minh_phap(t, ts, kinh_do, nien_menh, cung_dung=cung_dung, ten_dung=ten_dung))


@_co_viet
def muc_minh_phap_json() -> list:
    """Danh mục mục dụng thần theo việc Minh Pháp (lượt L5b): [{ma, ten_han, ten_viet, dung: [{vai, yeu_to}], can_menh, can_phuong,
    so_cau, ghi_chu, nguon}]. yeu_to: "mon:生" (môn 明使), "than:合" (thần thiên bàn), "sao:芮", "can:庚" (can thiên bàn), "vai:天乙",
    "cung:5", "thai_tue", "phuong" (người gọi chọn cung, đầu vào cung_phuong)."""
    return [{"ma": m.ma, "ten_han": m.ten, "ten_viet": m.ten_viet, "dung": [{"vai": v, "yeu_to": y} for v, y in m.dung],
             "can_menh": m.can_menh, "can_phuong": any(y == "phuong" for _, y in m.dung), "so_cau": len(m.cau), "ghi_chu": m.ghi_chu,
             "nguon": nguon(m.nguon),
             # LL-5: chế độ gợi ý hướng; can_nhap_huong = có hướng người dùng nhập (MP-LR cung_phuong, kể cả chế độ khong);
             # can_nhap_vai_ta = có câu lợi một bên (MP-TT)
             "che_do_huong": CHE_DO_HUONG.get(m.ma, "khong"), "can_nhap_huong": any(y == "phuong" for _, y in m.dung),
             "can_nhap_vai_ta": any(NHAN_CAU.get(f"{k}:{n}", ("", "chung"))[1] != "chung" and f"{k}:{n}" not in CHUA_CHAC
                                    for k in m.cau for n in CAU_MP.get(k, ())),
             # gợi ý hướng Minh Pháp xét theo năm sinh: việc xuat_hanh cũng cần ô năm sinh dù can_menh = false (kiểm toán điểm 23)
             "can_nhap_nam_sinh": m.can_menh or CHE_DO_HUONG.get(m.ma) == "xuat_hanh",
             **_co_hon_nhan(m.ma)} for m in MUC_MP.values()]


def _co_hon_nhan(ma: str) -> dict:
    """Khóa thêm của mục hôn nhân (bước 4 (3a)): ô tùy chọn năm sinh bên nam / bên nữ và phía người hỏi; mục khác: không thêm."""
    if ma not in MUC_HON_NHAN:
        return {}
    return {"can_nhap_nam_sinh_hai_ben": True, "vai_ta_phia": dict(PHIA_HON_NHAN)}


def _kiem_vai_ta_json(muc, vai_ta) -> None:
    """vai_ta "主" / "客"; mục hôn nhân nhận thêm "男家" / "女家" (bước 4 (3a))."""
    if vai_ta is None:
        return
    _kieu("vai_ta", vai_ta, chuoi=True)   # vòng 2 (Codex VỪA 1): danh sách / bảng → ValueError, không để TypeError lọt ra
    if vai_ta in ("主", "客") or (vai_ta in PHIA_HON_NHAN and muc in MUC_HON_NHAN):
        return
    raise ValueError("vai_ta phải là \"主\" hoặc \"客\"" + (" (mục hôn nhân nhận thêm \"男家\", \"女家\")" if muc in MUC_HON_NHAN else "")
                     + f"; nhận {_ngan(vai_ta)}")


def _cau_mp(c) -> dict:
    return {"cau": c.cau, "ma": c.ma, "nhan": c.nhan, "muc": c.muc, "doi_tuong": c.doi_tuong, "loi": c.loi, "giai": c.giai,
            "bang_chung": c.bang_chung, "ky": list(c.ky), "ghi_chu": c.ghi_chu, "lop": c.lop, "nguon": nguon(c.ma, c.nguon)}


def luan_doan_muc_minh_phap_json(ldm: LuanDoanMucMP) -> dict:
    """LuanDoanMucMP → {muc, ten, ten_viet, dung: [{vai, yeu_to, cung, cach, ghi_chu}], cau (như khối luan_doan), chua_ho_tro, chua_xet,
    canh_bao}. Khung L5a với cung dụng chính nằm ở khối luan_doan của bàn (lap_luan_doan_muc_minh_phap_json)."""
    return {
        "phien_ban": PHIEN_BAN, "muc": ldm.muc, "ten": ldm.ten, "ten_viet": ldm.ten_viet,
        "dung": [{"vai": v.vai, "yeu_to": v.yeu_to, "cung": v.cung, "cach": list(v.cach), "ghi_chu": v.ghi_chu} for v in ldm.dung],
        "cau": [_cau_mp(c) for c in ldm.cau],
        "chua_ho_tro": [{"ly_do": ly, "nguon": nguon(ma)} for ma, ly in ldm.chua_ho_tro],
        "chua_xet": [{"ly_do": ly, "nguon": nguon(ma)} for ma, ly in ldm.chua_xet],
        "canh_bao": list(ldm.canh_bao),
        # bước 4 (3a): năm sinh bên nam / bên nữ đã nhập (MP-HY); không nhập thì không có khóa này
        **({"hai_ben": [{"vai": v.vai, "yeu_to": v.yeu_to, "cung": v.cung, "cach": list(v.cach), "ghi_chu": v.ghi_chu}
                        for v in ldm.hai_ben]} if ldm.hai_ben else {}),
    }


@_co_viet
def lap_luan_doan_muc_minh_phap_json(thoi_diem: str, muc: str, tham_so: dict | None = None, kinh_do: float | None = None,
                                     nien_menh: str | None = None, cung_phuong: int | None = None, vai_ta: str | None = None,
                                     goi_y_huong: bool = True, nam_sinh_nam: str | None = None,
                                     nam_sinh_nu: str | None = None) -> dict:
    """Đầu vào công khai dạng JSON cho mục dụng thần theo việc Minh Pháp (lượt L5b): thoi_diem chuỗi ISO có múi giờ; muc mã mục
    (danh mục: muc_minh_phap_json); tham_so như lap_ban_minh_phap_json; nien_menh can chi năm sinh người hỏi; cung_phuong cung phương
    người kia (mục MP-LR); vai_ta "主" / "客" (LL-5: phía người hỏi, MP-TT), mục hôn nhân MP-HY nhận thêm "男家" (người hỏi ở phía
    nhà trai) / "女家" (phía nhà gái) — chỉ đổi chữ «bên bạn / bên kia» của lời luận; nam_sinh_nam, nam_sinh_nu can chi năm sinh bên
    nam / bên nữ (tùy chọn, chỉ MP-HY; bước 4 (3a)); goi_y_huong true / false (LL-5). Trả {ban:
    ket_qua_minh_phap_json (khối luan_doan là khung L5a với cung dụng chính), muc, luan_doan: {loi_luan, goi_y_huong} (LL-5; cùng
    đường đọc ket.luan_doan.loi_luan như Phi Bàn, Dương Bàn)}."""
    t, ts = _thoi_diem_va_tham_so(thoi_diem, tham_so, kinh_do)
    _kieu("muc", muc, chuoi=True)
    _kiem_vai_ta_json(muc, vai_ta)
    if type(goi_y_huong) is not bool:
        raise ValueError(f"goi_y_huong phải là true / false; nhận {_ngan(goi_y_huong)}")
    _kieu("nam_sinh_nam", nam_sinh_nam, chuoi=True)
    _kieu("nam_sinh_nu", nam_sinh_nu, chuoi=True)
    kiem_nam_sinh(muc, nam_sinh_nam, nam_sinh_nu)
    kq, ldm = _luan_doan_muc_mp(t, muc, ts, kinh_do, nien_menh, cung_phuong, vai_ta=vai_ta, goi_y_huong=goi_y_huong,
                                nam_sinh_nam=nam_sinh_nam, nam_sinh_nu=nam_sinh_nu)
    return {"ban": ket_qua_minh_phap_json(kq), "muc": luan_doan_muc_minh_phap_json(ldm),
            "luan_doan": {"loi_luan": thuan(ldm.loi_luan), "goi_y_huong": thuan(ldm.goi_y_huong)}}   # LL-5: khóa mới


@_co_viet
def lap_ban_json(thoi_diem: str, co_che: str = PHI_BAN, tham_so: dict | None = None,
                 kinh_do: float | None = None) -> dict:
    """Đầu vào công khai dạng JSON (GHEP_WEB_TRACH_NHAT mục 3 điều 1): thoi_diem là chuỗi ISO có múi giờ
    (vd "2026-11-10T09:30:00+07:00"), co_che "phi_ban" hoặc "chuyen_ban", tham_so dạng {"V5": "a", …}, kinh_do (cho V6
    b/c). Trả ket_qua_json (Phi Bàn, L0–L4) hoặc ket_qua_chuyen_ban_json (Chuyển Bàn, L0–L4: L3, L4 Dương Bàn thêm
    12/11/2026)."""
    if co_che not in (PHI_BAN, CHUYEN_BAN):
        raise ValueError(f"co_che phải là {PHI_BAN!r} hoặc {CHUYEN_BAN!r}, nhận {co_che!r}")
    t, ts = _thoi_diem_va_tham_so(thoi_diem, tham_so, kinh_do)
    if co_che == CHUYEN_BAN:
        return ket_qua_chuyen_ban_json(_lap_chuyen_ban(t, ts, kinh_do))
    return ket_qua_json(_lap_phi_ban(t, ts, kinh_do))


# ---------------------------------------------------------------- luận đoán (L5)

def _dieu_kien(d) -> dict:
    return {"ten": d.ten, "dung": d.dung, "bang_chung": d.bang_chung, "nguon": nguon(d.quy_tac)}


def _cau_luan(c) -> dict:
    # Ghi chú của câu Phi Bàn là ghi chú biên tập (đối chiếu ảnh, OCR, cách lập câu): căn cứ soát sách, không phải lời cho người
    # xem. Đi trường kỹ thuật riêng (giao diện chỉ hiện ở Chuyên sâu); ghi_chu giữ khóa, để rỗng (22/12/2026).
    return {"ma": c.ma, "loi": c.loi, "ghi_chu": "", "ghi_chu_ky_thuat": c.ghi_chu, "dieu_kien": [_dieu_kien(d) for d in c.dieu_kien],
            "nguon": nguon(c.ma, c.nguon)}


def _loi_ck(l) -> dict:
    return {"o": l.o, "loi": l.loi, "loi_cho": l.loi_cho, "nguon": nguon(l.ma, NGUON_CK.get(l.ma, ""))}


def _chu_khach(ck) -> dict | None:
    if ck is None:
        return None
    return {"chu": thuan(ck.chu), "khach": thuan(ck.khach), "ta": ck.ta,
            "hai_chieu": {"chu_den_khach": ck.hai_chieu[0], "khach_den_chu": ck.hai_chieu[1]},
            "ck02": [_loi_ck(l) for l in ck.ck02], "ck03": [_loi_ck(l) for l in ck.ck03],
            "ck04": {k: [_loi_ck(l) for l in v] for k, v in ck.ck04.items()},
            "ck05": [_loi_ck(l) for l in ck.ck05], "goi_y_gio": _loi_ck(ck.goi_y_gio)}


def _ung_ky(m) -> dict:
    return {"phuong_phap": m.phuong_phap, "moc": m.moc, "tang": m.tang, "lan_ke_tiep": m.lan_ke_tiep,
            "so_buoc": m.so_buoc, "co": thuan(m.co), "nguon": nguon(m.ma, m.nguon_rieng or NGUON_UK.get(m.ma, ""))}


def luan_doan_json(ld: LuanDoan) -> dict:
    gy = ld.goi_y_phu_su
    return {
        "phien_ban": PHIEN_BAN,
        "muc": ld.muc, "ten": ld.ten, "he": thuan(ld.he), "v29": ld.v29, "nguon": nguon(ld.muc, ld.nguon),
        "vai": {ten: thuan(vt) for ten, vt in ld.vai.items()},
        "ap": [_cau_luan(c) for c in ld.ap],
        "khong_ap": [{**_cau_luan(c), "thieu": [_dieu_kien(d) for d in thieu]} for c, thieu in ld.khong_ap],
        "chua_xet": [{**_cau_luan(c), "ly_do": ly} for c, ly in ld.chua_xet],
        "chu_khach": _chu_khach(ld.chu_khach),
        "goi_y_phu_su": ({k: v for k, v in gy.items() if k not in ("ma", "nguon")}
                         | {"nguon": nguon(gy["ma"], gy.get("nguon", ""))}) if gy else None,
        "giai_cuu": [{"cung": g.cung, "cach": g.cach, "loi": g.loi, "nguon": nguon(g.ma, GC_NGUON.get(g.ma, ""))}
                     for g in ld.giai_cuu],
        "ung_ky": [_ung_ky(m) for m in ld.ung_ky],
        "canh_bao": list(ld.canh_bao),
        "loi_luan": thuan(ld.loi_luan),  # LL-2 (ke-hoach/KE_HOACH_LOI_LUAN.md mục 5): khóa mới, PHIEN_BAN giữ 1
        "goi_y_huong": thuan(ld.goi_y_huong),  # LL-3: gợi ý hướng (kmdg/goi_y_huong.py), khóa mới; null khi việc không chọn hướng
    }


@_co_viet
def luan_doan_tu_thoi_diem_json(cap) -> dict:
    """cap = kết quả của l5_dung_than.luan_doan_tu_thoi_diem (KetQua, LuanDoan)."""
    kq, ld = cap
    return {"ban": ket_qua_json(kq), "luan_doan": luan_doan_json(ld)}


def su_viec_cua(ma: str) -> list:
    """Các "điều người dùng cho biết" (bối cảnh việc) mục Phi Bàn dùng: việc đổi vai (vai_theo_viec) và điều kiện ("boi_canh", …)
    trong câu; giao diện cho tích chọn (vd DT-BJ: 新病 / 久病). Rỗng nếu mục không dùng."""
    m = MUC[ma]
    ra = {v for v, _, _ in m.vai_theo_viec}

    def tim(x):
        if isinstance(x, (tuple, list)):
            if len(x) >= 2 and x[0] == "boi_canh" and isinstance(x[1], str):
                ra.add(x[1])
            for y in x:
                tim(y)
    for c in m.cau:
        tim(c.dk)
    return sorted(ra)


@_co_viet
def lap_luan_doan_json(thoi_diem: str, muc: str, tham_so: dict | None = None, kinh_do: float | None = None,
                       vai_ta: str | None = None, ky_hieu_ta: str | None = None, huong: int | None = None,
                       nien_menh: str | None = None, su_viec: list | None = None, goi_y_huong: bool = True,
                       ngay_sinh: str | None = None) -> dict:
    """Đầu vào công khai dạng JSON cho luận đoán Phi Bàn cổ (CQ) theo mục (kế hoạch ghép web G0.3, 07/12/2026): thoi_diem chuỗi ISO
    có múi giờ; muc mã mục (danh mục: muc_json); vai_ta "主" / "客"; ky_hieu_ta "值符" / "值使"; huong cung 1–9 (所往之方 / 来方);
    nien_menh can chi năm sinh người hỏi; su_viec danh sách điều người dùng cho biết (lấy trong muc_json()[…]["su_viec"]);
    goi_y_huong true / false (LL-3; false → khóa luan_doan.goi_y_huong = null);
    ngay_sinh ngày sinh dương lịch "YYYY-MM-DD" của người trong việc (thêm 11/12/2026, V30 theo chữ sách: câu 「年命日干」 / 「本命」 /
    「病人日干」 cần can ngày sinh; không nhập thì câu đó báo thiếu đầu vào).
    Trả {ban: ket_qua_json, luan_doan: luan_doan_json} — như luan_doan_tu_thoi_diem_json."""
    from datetime import date
    from .co_so import LUC_THAP
    from .l0_lich import can_chi_ngay
    from .l5_dung_than import luan_doan_tu_thoi_diem
    from .l5_yeu_to import NguoiHoi
    t, ts = _thoi_diem_va_tham_so(thoi_diem, tham_so, kinh_do)
    if not isinstance(muc, str) or muc not in MUC:
        raise ValueError(f"muc phải là một mã mục Phi Bàn (danh mục: muc_json, vd DT-TJ); nhận {_ngan(muc)}")
    if vai_ta is not None and vai_ta not in ("主", "客"):
        raise ValueError(f"vai_ta phải là \"主\" hoặc \"客\"; nhận {_ngan(vai_ta)}")
    if ky_hieu_ta is not None and ky_hieu_ta not in ("值符", "值使"):
        raise ValueError(f"ky_hieu_ta phải là \"值符\" hoặc \"值使\"; nhận {_ngan(ky_hieu_ta)}")
    if huong is not None and (type(huong) is not int or not 1 <= huong <= 9):
        raise ValueError(f"huong phải là số cung 1…9; nhận {_ngan(huong)}")
    if nien_menh is not None and nien_menh not in LUC_THAP:
        raise ValueError(f"nien_menh phải là can chi (vd 甲子); nhận {_ngan(nien_menh)}")
    if su_viec is not None:
        co = su_viec_cua(muc)
        if not isinstance(su_viec, list) or any(x not in co for x in su_viec):
            raise ValueError(f"su_viec của mục {muc} phải là danh sách lấy trong: {', '.join(co) or '(mục không dùng)'}; "
                             f"nhận {_ngan(su_viec)}")
    if type(goi_y_huong) is not bool:
        raise ValueError(f"goi_y_huong phải là true / false; nhận {_ngan(goi_y_huong)}")
    ngay_cc = None
    if ngay_sinh is not None:
        try:
            if not isinstance(ngay_sinh, str) or len(ngay_sinh) != 10:
                raise ValueError
            ngay_cc = can_chi_ngay(date.fromisoformat(ngay_sinh))
        except ValueError:
            raise ValueError(f"ngay_sinh phải là ngày dương lịch \"YYYY-MM-DD\"; nhận {_ngan(ngay_sinh)}") from None
    nguoi = NguoiHoi(nam_sinh=nien_menh, ngay_sinh=ngay_cc) if (nien_menh or ngay_cc) else None
    return luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(t, muc, nguoi, tuple(su_viec or ()), vai_ta, ts, kinh_do,
                                                              huong=huong, ky_hieu_ta=ky_hieu_ta, goi_y_huong=goi_y_huong))


# ---------------------------------------------------------------- danh mục

@_co_viet
def bien_the_json() -> list:
    """Hợp đồng mục 3 điều 8: [{ma, ten, mac_dinh, trang_thai, co_che, gia_tri: {k: {noi_dung, nguon, kha_dung, ly_do}}}].
    co_che: danh sách cơ chế lập bàn ("phi_ban", "chuyen_ban") mà biến thể áp dụng (thêm 10/11/2026). Không phụ thuộc máy: từ 23/12/2026
    V6 c tính bằng công thức có sẵn nên bỏ tham số thien_van."""
    return [{"ma": b.ma, "ten": b.ten, "mac_dinh": b.mac_dinh, "trang_thai": b.trang_thai, "co_che": list(b.co_che),
             "gia_tri": {k: {"noi_dung": g.mo_ta, "nguon": g.nguon, **_kha_dung(b, k)} for k, g in b.gia_tri.items()}}
            for b in BIEN_THE.values()]


def _kha_dung(b, k: str) -> dict:
    """{kha_dung, ly_do}: chọn giá trị này có chạy được không (kế hoạch ghép web G0.7) — giá trị ĐÃ KHÓA (DA_KHOA), giá trị khác
    mặc định của biến thể chưa nối (CHUA_NOI) → không; giao diện vô hiệu ô chọn."""
    if (b.ma, k) in DA_KHOA:
        return {"kha_dung": False, "ly_do": DA_KHOA[(b.ma, k)]}
    if b.ma in CHUA_NOI and k != b.mac_dinh:
        return {"kha_dung": False, "ly_do": CHUA_NOI[b.ma]}
    return {"kha_dung": True, "ly_do": None}


@_co_viet
def danh_muc_json() -> dict:
    """Mọi danh mục giao diện cần trong một lần gọi (kế hoạch ghép web, đường /api/ky-mon/danh-muc): {phien_ban, bien_the, muc,
    muc_chuyen_ban, muc_minh_phap, tu_dien_viet, huong_dan}. huong_dan (07/12/2026, đợt 2
    tái cấu trúc): nội dung hướng dẫn người dùng tiếng Việt có nguồn (kmdg/huong_dan.py) — phương pháp, chọn thời điểm, khái niệm.
    goi_y_phuong_phap (08/12/2026, LL-1): việc hỏi lời thường → phương pháp gợi ý theo độ phủ sách (kmdg/goi_y_phuong_phap.py)."""
    return {"phien_ban": PHIEN_BAN, "bien_the": bien_the_json(), "muc": muc_json(), "muc_chuyen_ban": muc_chuyen_ban_json(),
            "muc_minh_phap": muc_minh_phap_json(), "tu_dien_viet": tu_dien_viet(), "huong_dan": huong_dan_json(),
            "goi_y_phuong_phap": goi_y_phuong_phap_json()}


@_co_viet
def muc_json() -> list:
    """Hợp đồng mục 3 điều 9: [{ma, ten_viet, ten_han, nhom, nhom_viec, gan_trung, phan_biet, trang, vai, chu_khach,
    nguon}], theo thứ tự nhóm việc (danh_muc.NHOM_VIEC). nhom: đợt nhập ("L5a", "L5b-6"… = quyển); nhom_viec: nhóm để
    dựng thẻ; gan_trung: mã các mục gần trùng việc (xếp cạnh nhau) và phan_biet: ghi chú phân biệt, null nếu không có."""
    cum = {ma: [x for x in c if x != ma] for c in GAN_TRUNG for ma in c}
    ra = []
    for nhom_viec, ds in NHOM_VIEC.items():
        for ma in ds:
            m = MUC[ma]
            n = nguon(m.ma, f"CQ tr.pdf {m.trang} [in {m.trang - 15}]")
            ra.append({"ma": m.ma, "ten_viet": TEN_VIET[m.ma], "ten_han": m.ten, "nhom": m.dot,
                       "nhom_viec": nhom_viec, "gan_trung": cum.get(m.ma, []), "phan_biet": PHAN_BIET.get(m.ma),
                       "trang": {"pdf": n["tr_pdf"], "in": n["tr_in"]}, "vai": list(m.vai),
                       "chu_khach": list(m.chu_khach) or None, "su_viec": su_viec_cua(m.ma), "nguon": n,
                       # LL-3: chế độ gợi ý hướng (sach / xuat_hanh / phuong_sach / khong) và mục có dùng hướng người nhập
                       # (vd DT-RL, DT-WA chế độ khong mà vẫn cần hỏi hướng — như MP-LR của Minh Pháp)
                       "che_do_huong": CHE_DO_HUONG.get(m.ma, "khong"), "can_nhap_huong": bool(ten_vai_huong(dict(m.vai)))})
    return ra


@_co_viet
def bang_khac_ung_json() -> list:
    """Bảng tra 推占克应 CQ quyển 34 tr.pdf 202–204 (kmdg/l5_khac_ung_34.py), theo thứ tự sách. yeu_to: danh sách yếu tố tra
    (can, chữ sao, chữ tướng, chữ môn, mã cách L4); dòng chung của phép: []."""
    return [{"ma": d.ma, "phep": d.phep or None, "ten_phep": PHEP_34[d.phep][0] if d.phep else None,
             "yeu_to": [y for y in d.yeu_to if y != "*"], "phu": d.phu, "chu": d.chu, "ghi_chu": d.ghi_chu or None,
             "nguon": nguon(d.ma, f"CQ tr.pdf {d.trang} [in {d.trang - 15}]")} for d in BANG_34]


@_co_viet
def bang_loai_than_json() -> list:
    """Bảng tra CQ quyển 35 tr.pdf 214–219 (kmdg/l5_loai_than_35.py), theo thứ tự sách: 主事 (việc nên / không nên làm theo
    môn, sao) và 类神 (tượng theo quái, sao, tướng, can, chi). Không gắn vào bàn."""
    return [{"ma": d.ma, "phep": d.phep, "ten_phep": PHEP_35[d.phep][0], "yeu_to": d.yeu_to, "chu": d.chu,
             "nen": list(d.nen), "khong_nen": list(d.khong_nen), "ghi_chu": d.ghi_chu or None,
             "nguon": nguon(d.ma, f"CQ tr.pdf {d.trang} [in {d.trang - 15}]")} for d in BANG_35]


# ---------------------------------------------------------------- luận đoán L5 khung Dương Bàn (thêm 12/11/2026)

def _vt(v) -> dict:
    return {"cung": v.cung, "lop": v.lop, "doi_tuong": v.doi_tuong, "yeu_to": v.yeu_to, "ghi_chu": v.ghi_chu,
            "nguon": nguon(v.quy_tac)}


def _qh(q) -> dict:
    return {"ten": q.ten, "a": q.a, "b": q.b, "cung": list(q.cung), "ghi_chu": q.ghi_chu, "nguon": nguon(q.quy_tac)}


def _th(t) -> dict:
    return {"ten": t.ten, "doi_tuong": t.doi_tuong, "ghi_chu": t.ghi_chu, "nguon": nguon(t.quy_tac)}


def _lck(l) -> dict:
    return {"o": l.o, "loi": l.loi, "loi_cho": l.loi_cho, "cung": l.cung, "ghi_chu": l.ghi_chu, "nguon": nguon(l.ma)}


def luan_doan_chuyen_ban_json(ld: LuanDoanDB) -> dict:
    ck, qs, uk = ld.chu_khach, ld.quyet_sach, ld.ung_ky
    return {
        "phien_ban": PHIEN_BAN,
        "dung_than": list(ld.dung_than), "nam_menh": ld.nam_menh,
        "vi_tri": {yt: [_vt(v) for v in ds] for yt, ds in ld.vi_tri.items()},
        "cao_thap": {k: [_trang_thai_l3(t) for t in v] for k, v in ld.cao_thap.items()},
        "hoanh_xem": [_qh(q) for q in ld.hoanh_xem],
        "doc_xem": {str(p): [_qh(q) for q in ds] for p, ds in sorted(ld.doc_xem.items())},
        "xa_gan": [_th(t) for t in ld.xa_gan],
        "nam_menh_chi": [_th(t) for t in ld.nam_menh_chi],
        "cap_khac_ung": {str(p): [{"tren": c.tren, "duoi": c.duoi, "vai": c.vai, "ghi_chu": c.ghi_chu,
                                   "nguon": nguon(c.quy_tac)} for c in ds] for p, ds in sorted(ld.cap_khac_ung.items())},
        "chu_khach": {"nguyen_tac_khai": [_lck(l) for l in ck.nguyen_tac_khai], "gio": _lck(ck.gio),
                      "ngam": [_lck(l) for l in ck.ngam],
                      "cap": {str(p): [_lck(l) for l in ds] for p, ds in sorted(ck.cap.items())},
                      "sao_cung": {str(p): [_lck(l) for l in ds] for p, ds in sorted(ck.sao_cung.items())}},
        "quyet_sach": {"gap": [_lck(l) for l in qs.gap], "gio": [_lck(l) for l in qs.gio],
                       "ngay": _lck(qs.ngay) if qs.ngay else None,
                       "phuong": {str(p): _lck(l) for p, l in sorted(qs.phuong.items())}},
        "ung_ky": {"moc": [{"phuong_phap": m.phuong_phap, "moc": m.moc, "tang": m.tang, "lan_ke_tiep": m.lan_ke_tiep,
                            "so_buoc": m.so_buoc, "dung_than": m.dung_than, "co": list(m.co),
                            "ngay_duong_lich": m.ngay_duong_lich, "nguon": nguon(m.ma)} for m in uk.moc],
                   "so_cung": [{"phuong_phap": x.phuong_phap, "cung": x.cung, "so": list(x.so), "co": list(x.co),
                                "nguon": nguon(x.ma)} for x in uk.so_cung],
                   "nguyen_tac": [{"loi": l, "nguon": nguon(m)} for m, l in uk.nguyen_tac],
                   "chua_xet": [{"ly_do": l, "nguon": nguon(m)} for m, l in uk.chua_xet]},
        "canh_bao": list(ld.canh_bao),
    }


@_co_viet
def lap_luan_doan_chuyen_ban_json(thoi_diem: str, dung_than: list | None = None, nam_menh: str | None = None,
                                  tham_so: dict | None = None, kinh_do: float | None = None) -> dict:
    """Đầu vào công khai dạng JSON cho L5 khung Dương Bàn: thoi_diem chuỗi ISO có múi giờ; dung_than danh sách yếu tố
    (vd ["日干", "时干", "mon:开", "天乙"]; mặc định 日干, 时干); nam_menh can chi năm sinh (vd "甲辰"); tham_so
    {"V33": "a", …}. Trả {ban, luan_doan}."""
    t, ts = _thoi_diem_va_tham_so(thoi_diem, tham_so, kinh_do)
    _kieu("dung_than", dung_than, ds_chuoi=True)
    _kieu("nam_menh", nam_menh, chuoi=True)
    kq, ld = _luan_doan_cb(t, tuple(dung_than) if dung_than else ("日干", "时干"), nam_menh, ts, kinh_do)
    return {"ban": ket_qua_chuyen_ban_json(kq), "luan_doan": luan_doan_chuyen_ban_json(ld)}


# ---------------------------------------------------------------- mục dụng thần theo việc Dương Bàn (lượt 4a, 05/12/2026)

@_co_viet
def muc_chuyen_ban_json() -> list:
    """Danh mục mục Dương Bàn: [{ma, ten_han, ten_viet, trang, vai: {tên: [yếu tố]}, vai_chon: {tên: [[yếu tố], …]} (phương
    án đầu là mặc định), dung_than, so_cau, nguon}]. Mục có vai phải chọn cùng phương án (lượt 4d, 体育: 主队 / 客队) thêm
    vai_dong_bo: [[tên vai, …], …] — chọn phương án thứ i cho một vai thì các vai cùng nhóm cũng phải là phương án thứ i."""
    ra = []
    for m in MUC_DB_CB.values():
        n = nguon(ma_vai_cb(m), m.nguon)
        ra.append({"ma": m.ma, "ten_han": m.ten, "ten_viet": m.ten_viet, "trang": {"pdf": n["tr_pdf"], "in": n["tr_in"]},
                   "vai": {k: list(v) for k, v in m.vai.items()},
                   "vai_chon": {k: [list(x) for x in v] for k, v in m.vai_chon.items()},
                   "dung_than": list(m.dung_than), "so_cau": len(m.cau), "nguon": n,
                   **({"vai_dong_bo": [list(x) for x in m.vai_dong_bo]} if m.vai_dong_bo else {}),
                   # LL-5: chế độ gợi ý hướng, mục có hướng người dùng chọn (vai 方 = cung:N), mục có câu lợi một bên (vai_ta)
                   "che_do_huong": CHE_DO_HUONG.get(m.ma, "khong"), "can_nhap_huong": bool(vai_huong_db(m)),
                   "can_nhap_vai_ta": any(NHAN_CAU[c.ma][1] != "chung" for c in m.cau), **_co_hon_nhan(m.ma),
                   # 17/12/2026 (E-e câu 4 A): điều người dùng cho biết về loại việc — [{ma, loi}], rỗng khi mục không dùng
                   "su_viec": [{"ma": k, "loi": v} for k, v in SU_VIEC_DB.get(m.ma, {}).items()],
                   # 18/12/2026 (C1, anh Dũng chốt A): «ai là người hỏi» — chỉ mục có (DB-KS); mỗi lựa chọn gửi lại bằng vai_chon
                   **_nguoi_hoi(m.ma, n)})
    return ra


def _nguoi_hoi(ma: str, n: dict) -> dict:
    """Khóa tùy chọn `nguoi_hoi` = {hoi, chon: [{ma, loi, vai_chon: {vai: [yếu tố]}, nhan_nam_sinh, mac_dinh}], nguon}; mục không có
    thì không có khóa (C1, 18/12/2026)."""
    nh = NGUOI_HOI_DB.get(ma)
    if not nh:
        return {}
    return {"nguoi_hoi": {"hoi": nh["hoi"], "nguon": n, "chon": [
        {"ma": c["ma"], "loi": c["loi"], "vai_chon": {k: list(v) for k, v in c["vai_chon"].items()},
         "nhan_nam_sinh": c["nhan_nam_sinh"], "mac_dinh": i == 0} for i, c in enumerate(nh["chon"])]}}


GHI_CHU_GOC_DB = {c.ma: c.ghi_chu for m in MUC_DB_CB.values() for c in m.cau if c.ma in GHI_CHU_NGUOI_XEM_DB}


def _ghi_chu_db(c) -> dict:
    """Ghi chú biên tập của câu Dương Bàn đi ghi_chu_ky_thuat; ghi_chu chỉ còn câu cho người xem (kèm phần lời luận nối
    thêm sau ghi chú gốc, nếu có)."""
    if c.ma not in GHI_CHU_NGUOI_XEM_DB:
        return {"ghi_chu": c.ghi_chu}
    goc = GHI_CHU_GOC_DB[c.ma]
    if not c.ghi_chu.startswith(goc):   # ghi chú bị ghép kiểu khác: không cắt mò, giữ cả chuỗi ở trường kỹ thuật
        return {"ghi_chu": GHI_CHU_NGUOI_XEM_DB[c.ma], "ghi_chu_ky_thuat": c.ghi_chu}
    them = c.ghi_chu[len(goc):].lstrip("; ")
    return {"ghi_chu": "; ".join(filter(None, (GHI_CHU_NGUOI_XEM_DB[c.ma], them))), "ghi_chu_ky_thuat": goc}


def _dk_cb(d) -> dict:
    return {"ten": d.ten, "dung": d.dung, "bang_chung": d.bang_chung, "nguon": nguon(d.quy_tac) if d.quy_tac else None}


def luan_doan_muc_chuyen_ban_json(ldm) -> dict:
    """LuanDoanMucDB → {muc, ten, vai, vi_tri, cau: [{ma, loi, trang_thai, dieu_kien, ngoai_le, ghi_chu, nguon}], xem,
    cap_nguoc, canh_bao}. trang_thai: "ap" (mọi điều kiện đủ) / "khong_ap" / "khong_xet" (có điều kiện không xét được)."""
    return {
        "phien_ban": PHIEN_BAN, "muc": ldm.muc, "ten": ldm.ten,
        "vai": {k: list(v) for k, v in ldm.vai.items()},
        "vi_tri": {k: [_vt(v) for v in ds] for k, ds in ldm.vi_tri.items()},
        "cau": [{"ma": c.ma, "loi": c.loi, "trang_thai": c.trang_thai, "dieu_kien": [_dk_cb(d) for d in c.dieu_kien],
                 "ngoai_le": [{"ma": ma, "loi": loi, "trang_thai": tt, "dieu_kien": [_dk_cb(d) for d in con],
                               "nguon": nguon(ma, c.nguon)} for ma, loi, tt, con in c.ngoai_le],
                 **_ghi_chu_db(c), "nguon": nguon(c.ma, c.nguon)} for c in ldm.cau],
        "xem": [{"ma": x.ma, "ten": x.ten, "noi_dung": list(x.noi_dung), "ghi_chu": x.ghi_chu, "nguon": nguon(x.ma, x.nguon)}
                for x in ldm.xem],
        "cap_nguoc": [{"a": a, "b": b, "ghi_chu": g} for a, b, g in ldm.cap_nguoc],
        "canh_bao": list(ldm.canh_bao),
    }


@_co_viet
def lap_luan_doan_muc_chuyen_ban_json(thoi_diem: str, muc: str, nam_menh: str | None = None, vai_chon: dict | None = None,
                                      tham_so: dict | None = None, kinh_do: float | None = None, vai_ta: str | None = None,
                                      goi_y_huong: bool = True, nam_sinh_nam: str | None = None,
                                      nam_sinh_nu: str | None = None, su_viec: list | None = None) -> dict:
    """Đầu vào công khai dạng JSON cho mục dụng thần theo việc Dương Bàn: thoi_diem chuỗi ISO có múi giờ; muc mã mục (vd
    "DB-HT", danh mục: muc_chuyen_ban_json); nam_menh can chi năm sinh; vai_chon {vai: [yếu tố]} (vd {"考生": ["时干"]}; hướng
    người dùng chọn: {"方": ["cung:N"]}); tham_so {"V33": "a", …}; vai_ta "主" / "客" (LL-5: phía người hỏi cho câu lợi một
    bên; mục hôn nhân DB-HN nhận thêm "男家" (người hỏi ở phía nhà trai) / "女家" (phía nhà gái) — chỉ đổi chữ «bên bạn / bên kia»
    của lời luận); nam_sinh_nam, nam_sinh_nu can chi năm sinh bên nam / bên nữ (tùy chọn, chỉ DB-HN; bước 4 (3a)); goi_y_huong
    true / false (LL-5; false → khóa luan_doan.goi_y_huong = null); su_viec danh sách điều người dùng cho biết về loại việc,
    lấy trong muc_chuyen_ban_json()[…]["su_viec"] (17/12/2026: DB-GZ tai_chuc = đang giữ chức).
    Trả {ban, muc: luan_doan_muc_chuyen_ban_json, luan_doan: L5 khung với dụng thần của mục + loi_luan + goi_y_huong (LL-5)}."""
    t, ts = _thoi_diem_va_tham_so(thoi_diem, tham_so, kinh_do)
    _kieu("muc", muc, chuoi=True)
    _kieu("nam_menh", nam_menh, chuoi=True)
    _kieu("vai_chon", vai_chon, bang_ds=True)
    _kiem_vai_ta_json(muc, vai_ta)
    if type(goi_y_huong) is not bool:
        raise ValueError(f"goi_y_huong phải là true / false; nhận {_ngan(goi_y_huong)}")
    _kieu("nam_sinh_nam", nam_sinh_nam, chuoi=True)
    _kieu("nam_sinh_nu", nam_sinh_nu, chuoi=True)
    kiem_nam_sinh(muc, nam_sinh_nam, nam_sinh_nu)
    from .duong_ban import kiem_su_viec
    kiem_su_viec(muc, su_viec)
    kq, ldm, ld = _luan_doan_muc_cb(t, muc, nam_menh, vai_chon, ts, kinh_do, vai_ta, goi_y_huong, nam_sinh_nam, nam_sinh_nu,
                                    su_viec)
    return {"ban": ket_qua_chuyen_ban_json(kq), "muc": luan_doan_muc_chuyen_ban_json(ldm),
            "luan_doan": {**luan_doan_chuyen_ban_json(ld),
                          "loi_luan": thuan(ldm.loi_luan),   # LL-5: khóa mới, PHIEN_BAN giữ 1
                          "goi_y_huong": thuan(ldm.goi_y_huong)}}

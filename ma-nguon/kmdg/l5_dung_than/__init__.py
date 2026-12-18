# -*- coding: utf-8 -*-
"""L5 — dụng thần theo việc và luận đoán Phi Bàn theo Kỳ Môn Chỉ Quy (CQ) quyển 6–13, đợt L5a (13 mục).

Quy tắc: quy-tac/quy_tac_L5.csv nhóm L5-DT (bảng này là nguồn duy nhất; cong_cu/lap_bang_quy_tac_l5.py đọc bảng MUC
để lập các dòng DT); kế hoạch KE_HOACH_L5_PHI_BAN.md mục 2c, 4, 5 (anh Dũng duyệt 05/11/2026).
- Mỗi mục: vai → yếu tố (l5_yeu_to), danh sách câu. Mỗi câu: mã, điều kiện nguyên tử (l5_quan_he), lời đoán nguyên
  văn (chữ theo ảnh trang, xem ảnh 05/11/2026), khóa OCR (để kiem_quy_tac.py kiểm có thật ở trang), trang pdf.
- Kết quả là danh sách câu của sách áp được vào bàn, câu không áp và vì sao, câu chưa xét (sách chưa đủ chữ →
  ChuaHoTro; thiếu bảng → None). Không cộng điểm, không kết luận tổng (QU-12).
- Chặn C6 (bộ dụng thần CQ chỉ áp lên Phi Bàn, hệ luận giải Phi Bàn cổ) và C7 (không ghép với kết luận phái khác).

Gói (tách 05/12/2026, Đợt 3 audit): kieu.py (Cau, Muc, hằng của bảng), muc_l5a.py, muc_q06.py … muc_q13.py,
muc_q32.py, muc_q33.py, muc_q35.py (dữ liệu mục, mỗi tệp một danh sách DS). Tệp này ghép MUC theo thứ tự cũ và
giữ máy luận (luan_doan, luan_doan_tu_thoi_diem …). Tiêu đề quyển 6–13 (để test đếm mục): tests/tieu_de_quyen.py.
"""
from dataclasses import dataclass, field, replace

from ..bien_the import BIEN_THE, ThamSo
from ..l3_trang_thai import trang_thai as trang_thai_l3
from ..l4_cach_cuc import cach_cuc, kiem_c6, kiem_c6_cau_hinh
from ..l5_chu_khach import ck05, chu_khach, goi_y_phu_su
from ..co_so import chuoi_on_dinh
from ..l5_quan_he import DieuKien, danh_gia
from ..l5_ung_ky import moc_ung_ky
from ..l5_yeu_to import NguCanh, NguoiHoi
from ..loi import ChuaCoNguon
from ..to_hop import PHI_BAN_U1B, CauHinh, HeLuanGiai, ghep_ket_luan, kiem_cau_hinh
# TU_MO, DIEU_KIEN_PHU, GC_32, HUNG_KY: máy luận không dùng, giữ để `from kmdg.l5_dung_than import …` cũ (test) vẫn chạy
from . import muc_l5a, muc_q06, muc_q07, muc_q08, muc_q09, muc_q10, muc_q11, muc_q12, muc_q13, muc_q32, muc_q33, muc_q35
from .kieu import Cau, Muc, NGAY_ANH, Q10, Q11, Q12, Q13, Q6, Q7, Q8, Q9, TU_MO
from .muc_q32 import DIEU_KIEN_PHU, GC_32, HUNG_KY, Q32
from .muc_q33 import Q33
from .muc_q35 import Q35


# Bảng MUC: ghép danh sách DS của từng tệp theo thứ tự cũ (L5a, quyển 6–9, 11, 10, 12, 13, rồi 32, 33, 35); mã mục
# trùng thì dừng (trước khi tách, mã trùng sẽ lặng lẽ đè mục trước).
TEP_MUC = (muc_l5a, muc_q06, muc_q07, muc_q08, muc_q09, muc_q11,
           muc_q10, muc_q12, muc_q13, muc_q32, muc_q33, muc_q35)
MUC = {m.ma: m for t in TEP_MUC for m in t.DS}
assert len(MUC) == sum(len(t.DS) for t in TEP_MUC), "mã mục trùng giữa các tệp muc_*"


def ngay_anh(m: Muc, c: Cau | None = None) -> str:
    """Ngày xem ảnh của mục / câu: theo đợt (NGAY_ANH); quyển 32 theo tướng của câu (mỗi lượt một nhóm tướng)."""
    if m.dot == Q32 and c is not None:
        from ..l5_vu_hau_32 import NGAY_ANH_TUONG
        return NGAY_ANH_TUONG[c.ma.split("-")[2][0]]
    return NGAY_ANH[m.dot]


NGUON = {c.ma: f"CQ tr.pdf {c.trang} [in {c.trang - 15}]" for m in MUC.values() for c in m.cau}
NGUON.update({m.ma: f"CQ tr.pdf {m.trang} [in {m.trang - 15}]" for m in MUC.values()})
GC_NGUON = {"L5-GC-01": "CQ tr.pdf 31 [in 16]", "L5-GC-02": "CQ tr.pdf 31 [in 16]", "L5-GC-03": "CQ tr.pdf 257 [in 242]",
            "L5-GC-05": "CQ tr.pdf 66 [in 51]", "L5-GC-06": "CQ tr.pdf 49 [in 34]", "L5-GC-07": "CQ tr.pdf 75 [in 60]",
            "L5-GC-08": "CQ tr.pdf 67 [in 52]"}
QUYEN_6 = tuple(m.ma for m in MUC.values() if m.dot == Q6)
QUYEN_7 = tuple(m.ma for m in MUC.values() if m.dot == Q7)
QUYEN_8 = tuple(m.ma for m in MUC.values() if m.dot == Q8)
QUYEN_9 = tuple(m.ma for m in MUC.values() if m.dot == Q9)
QUYEN_10 = tuple(m.ma for m in MUC.values() if m.dot == Q10)
QUYEN_11 = tuple(m.ma for m in MUC.values() if m.dot == Q11)
QUYEN_12 = tuple(m.ma for m in MUC.values() if m.dot == Q12)
QUYEN_13 = tuple(m.ma for m in MUC.values() if m.dot == Q13)
QUYEN_32 = tuple(m.ma for m in MUC.values() if m.dot == Q32)
QUYEN_33 = tuple(m.ma for m in MUC.values() if m.dot == Q33)
QUYEN_35 = tuple(m.ma for m in MUC.values() if m.dot == Q35)


@dataclass(frozen=True)
class CauLuan:
    ma: str
    loi: str
    nguon: str
    dieu_kien: tuple    # DieuKien
    ghi_chu: str = ""


@dataclass(frozen=True)
class GiaiCuu:
    ma: str
    cung: int
    cach: str
    loi: str

    @property
    def nguon(self) -> str:
        return GC_NGUON[self.ma]


@dataclass
class LuanDoan:
    muc: str
    ten: str
    nguon: str
    vai: dict                       # vai → tuple[ViTri]
    ap: list = field(default_factory=list)         # CauLuan áp được
    khong_ap: list = field(default_factory=list)   # (CauLuan, [điều kiện thiếu])
    chua_xet: list = field(default_factory=list)   # (CauLuan, lý do)
    chu_khach: object = None
    goi_y_phu_su: dict = field(default_factory=dict)
    giai_cuu: list = field(default_factory=list)
    ung_ky: list = field(default_factory=list)
    canh_bao: list = field(default_factory=list)
    v29: str = ""
    he: HeLuanGiai = HeLuanGiai.PHI_BAN_CO
    loi_luan: dict | None = None    # lời thường ghép từ nhãn câu (kmdg/loi_luan.py, LL-2); không đổi các trường trên
    goi_y_huong: dict | None = None  # gợi ý hướng (kmdg/goi_y_huong.py, LL-3); None = việc không chọn hướng hoặc tắt

    def ma_ap(self) -> set:
        return {c.ma for c in self.ap}

    def ket_luan_theo_he(self) -> list:
        """[(hệ luận giải, câu)] — để hiển thị song song với phái khác; ghép với phái khác bị chặn C7."""
        return [(self.he, f"{c.ma}: {c.loi}") for c in self.ap]


def vai_cua(muc: Muc, su_viec=()) -> dict:
    vai = dict(muc.vai)
    for viec, ten, yt in muc.vai_theo_viec:
        if viec in su_viec:
            vai[ten] = yt
    return vai


def xet_cau(nc: NguCanh, cau: Cau, vai: dict, nguon: str = "") -> tuple[str, CauLuan, list]:
    """('ap' | 'khong_ap' | 'chua_xet', câu luận, điều kiện thiếu hoặc lý do)."""
    dks = []
    for d in cau.dk:
        try:
            dks.append(danh_gia(nc, d, vai))
        except ChuaCoNguon as e:
            dks.append(DieuKien(chuoi_on_dinh(d), None, str(e), "L5-QU-12"))
    cl = CauLuan(cau.ma, cau.loi, nguon or NGUON[cau.ma], tuple(dks), cau.ghi_chu)
    thieu = [d for d in dks if d.dung is False]
    if thieu:
        return "khong_ap", cl, thieu
    chua = [d for d in dks if d.dung is None]
    if chua:
        return "chua_xet", cl, chua
    return "ap", cl, []


def giai_cuu(nc: NguCanh, cung: int, vai_ck: str = "") -> list:
    """GC-01, GC-02 (丁 và 景门 cùng cung chế 虎狂, 龙逃), GC-03 (龙逃 ở cung vai chủ khi phía ta là 主: vai_ck = "主").
    Chỉ thêm ghi chú (QU giải cứu)."""
    ra = []
    o = nc.ban[cung]
    tren = {o.thien_can, o.am_can}
    for c in nc.l4[cung]:
        if c.quy_tac in ("L4-HC-01", "L4-HC-02") and "丁" in tren and o.mon == "景":
            ma = "L5-GC-01" if c.quy_tac == "L4-HC-02" else "L5-GC-02"
            ra.append(GiaiCuu(ma, cung, c.ten, "虎狂位遇丁景制" if ma == "L5-GC-01" else "龙逃亦藉丁加景"))
        if c.quy_tac == "L4-HC-01" and vai_ck == "主":
            ra.append(GiaiCuu("L5-GC-03", cung, c.ten, "龙逃凶格，为主者不害"))
    return ra


def giai_cuu_muc(nc: NguCanh, m: Muc, vai: dict, ma_ap: set) -> list:
    """Giải cứu gắn vào mục (L5b; vd GC-06 của 占降调): đủ điều kiện và câu được giải đã áp → thêm ghi chú
    (GiaiCuu, cach = mã câu); không xóa câu. Điều kiện thiếu / không xét được → không thêm."""
    ra = []
    for ma, ten_vai, dk, cau_giai, loi in m.giai_cuu:
        _, cl, _ = xet_cau(nc, Cau(ma, tuple(dk), loi, "", m.trang), vai, nguon=GC_NGUON[ma])
        if not all(d.dung is True for d in cl.dieu_kien):
            continue
        try:
            vts = [v for y in (vai[ten_vai] if isinstance(vai[ten_vai], tuple) else (vai[ten_vai],)) for v in nc.vi_tri(y)]
            cung = vts[0].cung
        except (ChuaCoNguon, IndexError):
            continue
        if len(dk) == 1 and dk[0][0] == "ton_tai" and dk[0][1] == ten_vai:  # GC-05: lấy cung thỏa điều kiện (L5b quyển 11)
            cung = next(v.cung for v in vts if all(danh_gia(nc, d, {**vai, ten_vai: f"cung:{v.cung}"}).dung is True
                                                   for d in dk[0][2]))
        ra.extend(GiaiCuu(ma, cung, c, loi) for c in cau_giai if c in ma_ap)
    return ra


def phia_ta_theo_sach(muc: str) -> str | None:
    """Phía ta sách định sẵn cho mục ("主" / "客"), None nếu người dùng tự chọn. Dùng cho giao diện (khóa ô chọn)."""
    ts = MUC[muc].ta_sach
    return ts[0] if ts else None


def kiem_phia_ta(m: Muc, vai_ta: str | None) -> None:
    """Mục mà sách định sẵn phía ta (ta_sach) thì vai_ta ngược sách → ValueError lời Việt (không nhập thì để như cũ)."""
    if m.ta_sach and vai_ta and vai_ta != m.ta_sach[0]:
        ta, nguon = m.ta_sach
        raise ValueError(f"Mục {m.ma} {m.ten}: sách định sẵn phía ta là {ta} ({'chủ' if ta == '主' else 'khách'}) — "
                         f"{nguon}; không chọn được vai_ta={vai_ta!r}. Bỏ trống vai_ta hoặc truyền {ta!r}.")


KY_HIEU_TA = ("值符", "值使")


def kiem_vai_ta(m: Muc, vai_ta: str | None, ky_hieu_ta: str | None) -> None:
    """vai_ta chỉ một nghĩa cho mọi mục: phía ta là '主' hay '客' (anh Dũng chốt 16/11/2026, GC-03-b). Trước đó 127 mục
    không tự định chủ–khách hiểu vai_ta là ký hiệu (值符 / 值使) và luôn ghi ta = 主 → nay ký hiệu tách sang ky_hieu_ta."""
    if vai_ta in KY_HIEU_TA:
        raise ValueError(f"vai_ta={vai_ta!r}: vai_ta là phía ta ('主' chủ hoặc '客' khách), không phải ký hiệu trên bàn. "
                         f"Chọn ký hiệu của ta bằng ky_hieu_ta={vai_ta!r} kèm vai_ta='主' hoặc '客'.")
    if vai_ta not in (None, "主", "客"):
        raise ValueError(f"vai_ta={vai_ta!r}: chỉ nhận '主' (chủ), '客' (khách) hoặc bỏ trống.")
    if ky_hieu_ta is None:
        return
    if ky_hieu_ta not in KY_HIEU_TA:
        raise ValueError(f"ky_hieu_ta={ky_hieu_ta!r}: chỉ nhận '值符' (Trực Phù) hoặc '值使' (Trực Sử).")
    if m.chu_khach:
        raise ValueError(f"Mục {m.ma} {m.ten} tự định chủ–khách theo sách ({m.chu_khach[0]} chủ, {m.chu_khach[1]} "
                         f"khách); không dùng ky_hieu_ta. Bỏ trống ky_hieu_ta.")
    if not vai_ta:
        raise ValueError("ky_hieu_ta cần đi kèm vai_ta ('主' hoặc '客'): chọn phía ta trước rồi mới chọn ký hiệu của ta.")


def luan_doan(ban, muc: str, nam: str | None = None, thang: str | None = None, ngay: str | None = None,
              nguoi: NguoiHoi | None = None, su_viec=(), vai_ta: str | None = None,
              tham_so: ThamSo | None = None, cau_hinh: CauHinh = PHI_BAN_U1B, l3=None, l4=None,
              huong: int | None = None, ky_hieu_ta: str | None = None, goi_y_huong: bool = True) -> LuanDoan:
    """Luận đoán một mục (mã DT-…) trên bàn. vai_ta: '主' hoặc '客' (người dùng chọn phía ta), dùng cho chủ–khách.
    ky_hieu_ta: '值符' hoặc '值使' — ký hiệu của ta trong cặp Phù–Sử, chỉ cho mục không tự định chủ–khách; bỏ trống thì
    theo gợi ý CK-08 Phù = ta (CQ tr.pdf 196).
    huong: cung hướng (所往之方 / 来方, QU-11) cho các mục cần hướng; không nhập thì câu cần hướng không xét được.
    goi_y_huong: False → không tính gợi ý hướng (khóa goi_y_huong = None; LL-3, ke-hoach/KE_HOACH_LOI_LUAN.md mục 5)."""
    if type(goi_y_huong) is not bool:
        raise ValueError(f"goi_y_huong phải là True / False; nhận {goi_y_huong!r}")
    kiem_c6(ban, cau_hinh)
    m = MUC[muc]
    # Phạm vi bản 1 (Niên, Nguyệt, Nhật gia; Âm Bàn) — audit 13/11/2026, T2. Đặt SAU kiem_c6: cấu hình cấm C6 phải báo C6
    # (hợp đồng B7); phép định cục (Trí Nhuận, Mao Sơn) không chặn ở đây vì bàn đã lập sẵn — chặn ở lối lập bàn.
    kiem_cau_hinh(cau_hinh)
    kiem_vai_ta(m, vai_ta, ky_hieu_ta)
    kiem_phia_ta(m, vai_ta)
    ts = tham_so or ban.tham_so
    v29 = ts.V29
    if m.chu_v29 and ts.V29 == BIEN_THE["V29"].mac_dinh:
        v29 = m.chu_v29
    l3 = l3 or trang_thai_l3(ban, ngay, thang, ts)
    l4 = l4 or cach_cuc(ban, l3, nam, thang, ngay, ts, cau_hinh)
    nc = NguCanh(ban, nam, thang, ngay, nguoi, ts, l3, l4, v29, frozenset(su_viec), huong)
    vai = vai_cua(m, su_viec)
    kq = LuanDoan(m.ma, m.ten, NGUON[m.ma], {}, v29=v29)
    for ten, yt in vai.items():
        try:
            kq.vai[ten] = tuple(v for y in (yt if isinstance(yt, tuple) else (yt,)) for v in nc.vi_tri(y))
        except ChuaCoNguon as e:
            kq.vai[ten] = ()
            nc.bao(f"vai {ten}: {e}")
    for cau in m.cau:
        loai, cl, ds = xet_cau(nc, cau, vai)
        if loai == "ap":
            kq.ap.append(cl)
        elif loai == "khong_ap":
            kq.khong_ap.append((cl, ds))
        else:
            kq.chua_xet.append((cl, "; ".join(d.bang_chung for d in ds)))
    ap_dung_uu_tien(m, kq)
    vai_ck = {}
    if m.chu_khach and vai_ta:
        chu, khach = (vai[m.chu_khach[0]], vai[m.chu_khach[1]])
        try:
            kq.chu_khach = chu_khach(nc, chu, khach, vai_ta)
            # GC-03 theo NGƯỜI (anh Dũng chốt 15/11/2026, GC-03-a): vd 12 「盛占上院谒见，客也。江自占补缺，主也」 (CQ
            # tr.pdf 257) → chỉ khi phía ta là 主 mới ghi 「为主者不害」, ở cung của vai chủ kể cả khi vai khách cùng cung
            # (trước đó gộp {cung: 主} | {cung: 客}: khách ghi đè, 558 ca mất lặng lẽ; và ta là 客 vẫn ghi ở cung đối phương).
            vai_ck = {v.cung: "主" for v in nc.vi_tri(chu)} if vai_ta == "主" else {}
        except ChuaCoNguon as e:
            nc.bao(f"chủ–khách: {e}")
    elif vai_ta:
        # GC-03-b (anh Dũng chốt 16/11/2026): vai (主 / 客) theo việc — Tĩnh / chịu tác động = Chủ, Động / gây tác động =
        # Khách (CQ tr.pdf 26–27); ký hiệu của ta trong cặp Phù–Sử chọn riêng, mặc định Phù = ta (CK-08, tr.pdf 196).
        # Sách không cố định ký hiệu: vd 2 (tr.pdf 247) ta = 值使 chủ; vd 25 (tr.pdf 270) ta = 值符 chủ.
        # Trước 16/11/2026: 主 hay 客 đều ra 值使 chủ, ta = 主 (137.160 / 137.160 tổ hợp).
        ta_ky = ky_hieu_ta or "值符"
        doi = KY_HIEU_TA[1] if ta_ky == KY_HIEU_TA[0] else KY_HIEU_TA[0]
        kq.goi_y_phu_su = {**goi_y_phu_su(), "ta_chon": ta_ky}
        chu, khach = (ta_ky, doi) if vai_ta == "主" else (doi, ta_ky)
        kq.chu_khach = chu_khach(nc, chu, khach, vai_ta)
    for p in sorted({v.cung for vs in kq.vai.values() for v in vs}):
        kq.giai_cuu.extend(giai_cuu(nc, p, vai_ck.get(p, "")))
    kq.giai_cuu.extend(giai_cuu_muc(nc, m, vai, kq.ma_ap()))
    dung = [vai[t] for t in m.dung_than]
    dung = [y for x in dung for y in (x if isinstance(x, tuple) else (x,)) if _dinh_vi_duoc(nc, y)]
    kq.ung_ky = moc_ung_ky(nc, dung, m.ma)
    kq.canh_bao = list(nc.canh_bao) + loi_ket_hop(m, kq)
    from ..loi_luan import loi_luan
    if goi_y_huong:
        from ..goi_y_huong import goi_y_huong as _gyh
        kq.goi_y_huong = _gyh(m, kq, nc, vai, l3, l4, vai_ta)
    kq.loi_luan = loi_luan(m, kq, l3, l4, l3.gio, l3.ngay, vai_ta, kq.goi_y_huong, huong)
    return kq


def cau_thua(m: Muc, ma_ap: set) -> dict:
    """L5-QU-15: {câu thua: (câu thắng, lý do)} của các cặp `uu_tien` mà cả hai câu đều áp."""
    return {thua: (thang, ly) for thang, thua, ly in m.uu_tien if thang in ma_ap and thua in ma_ap}


def ap_dung_uu_tien(m: Muc, kq: LuanDoan) -> None:
    """L5-QU-15 (L-2b, anh Dũng duyệt 08/11/2026): câu thua chuyển từ `ap` sang `khong_ap`, thêm điều kiện thiếu
    "không bị câu X loại trừ" (bằng chứng = lý do kèm trang). Lời câu thua vẫn hiện, kèm vì sao không áp."""
    thua = cau_thua(m, kq.ma_ap())
    for cl in [c for c in kq.ap if c.ma in thua]:
        thang, ly = thua[cl.ma]
        dk = DieuKien(f"không bị câu {thang} loại trừ", False, ly, "L5-QU-15")
        kq.ap.remove(cl)
        kq.khong_ap.append((replace(cl, dieu_kien=cl.dieu_kien + (dk,)), [dk]))


def loi_ket_hop(m: Muc, kq: LuanDoan) -> list:
    """L5-QU-16: cặp `ket_hop` cùng áp → giữ cả hai câu, thêm một dòng lời kết hợp (kèm trang) vào cảnh báo."""
    ap = {c.ma: c for c in kq.ap}
    return [f"{a} 「{ap[a].loi}」 và {b} 「{ap[b].loi}」 cùng áp: {loi} (L5-QU-16)"
            for a, b, loi in m.ket_hop if a in ap and b in ap]


def _dinh_vi_duoc(nc: NguCanh, yt: str) -> bool:
    """Yếu tố dụng thần định vị được (vd hướng chưa nhập → không; ứng kỳ bỏ yếu tố đó, đã có cảnh báo ở vai)."""
    try:
        nc.vi_tri(yt)
    except ChuaCoNguon:
        return False
    return True


def ghep_voi_phai_khac(kq: LuanDoan, khac: list) -> str:
    """Ghép kết luận L5 với kết luận khác: cùng phái thì ghép; khác phái → ToHopCam C7 (KHUNG mục 5)."""
    return ghep_ket_luan(kq.ket_luan_theo_he() + list(khac))


def luan_doan_tu_thoi_diem(t, muc: str, nguoi: NguoiHoi | None = None, su_viec=(), vai_ta=None,
                           tham_so: ThamSo = ThamSo(), kinh_do=None, cau_hinh: CauHinh = PHI_BAN_U1B,
                           huong: int | None = None, ky_hieu_ta: str | None = None, goi_y_huong: bool = True):
    """Lập bàn từ thời điểm (phi_ban.lap_ban_tu_thoi_diem) rồi luận đoán một mục.
    Chặn C6 theo cấu hình trước khi lập bàn (L5b lượt 0: không tính gì cho cấu hình cấm)."""
    from ..phi_ban import lap_ban_tu_thoi_diem
    kiem_c6_cau_hinh(cau_hinh)
    kq = lap_ban_tu_thoi_diem(t, tham_so, kinh_do, cau_hinh)
    tt = kq.tu_tru
    return kq, luan_doan(kq.ban, muc, tt.nam, tt.thang, tt.ngay, nguoi, su_viec, vai_ta, tham_so, cau_hinh,
                         kq.trang_thai, kq.cach_cuc, huong, ky_hieu_ta, goi_y_huong)

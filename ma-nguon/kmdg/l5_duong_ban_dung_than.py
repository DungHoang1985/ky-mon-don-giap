# -*- coding: utf-8 -*-
"""L5 Dương Bàn — mục dụng thần theo việc (lượt 4a: 疾病, 婚姻, 怀孕, 求学考试, 工作就业) theo Thần Kỳ Chi Môn (TKCM, sách chủ
đạo); Khai Ngộ Chi Môn (KNCM) không có phần quy tắc riêng cho các việc này (chỉ ví dụ), dùng đối chiếu vai và định nghĩa.

Kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 4a. Quy tắc: các dòng `L5D-JB-…`, `L5D-HN-…`, `L5D-HT-…`, `L5D-KS-…`,
`L5D-WS-…`, `L5D-FD-…`, `L5D-TW-…`, `L5D-GZ-…`, `L5D-TY-…` của quy-tac/quy_tac_L5.csv. Chữ sách theo ảnh (TKCM tr.pdf 185–186,
198, 210–211, 221–222, 233–234, xem 05/12/2026). Cách đọc đã chọn (Claude chọn sau đo máy và kiểm toán ChatGPT + Gemini theo
lời anh Dũng giao 05/12/2026): bao-cao/kiem-toan-ai/2026-12-05-4a-hoai-thai/QUYET_DINH.md (怀孕),
bao-cao/kiem-toan-ai/2026-12-05-4a-viec-khac/QUYET_DINH.md (các việc khác).

Mỗi mục: vai (tên vai → yếu tố của l5_duong_ban_yeu_to.vi_tri, hoặc vị trí riêng của mục bắt đầu bằng "@"), câu (điều kiện
nguyên tử → lời sách), mục xem (chỉ hiện, sách không nói chiều). Câu áp khi mọi điều kiện đủ; một điều kiện thiếu thì không
áp; có điều kiện không xét được (thiếu trụ, thiếu năm sinh, chưa có bảng) thì "không xét được". Mỗi điều kiện hiện đủ / thiếu
kèm bằng chứng; vai nhiều vị trí thì đủ khi một vị trí (một cặp) thỏa. Không cộng cát hung, không kết luận thay người đọc.
C6: bộ này chỉ nhận bàn Chuyển Bàn (NguCanhDB chặn); C7: không ghép với kết luận Phi Bàn.
"""
import sys
from dataclasses import dataclass, field

from .co_so import CAT_MON, HANH_CUNG, KHAC, SINH, TAM_KY, doi_xung
from .l5_duong_ban_yeu_to import CHU_HOANH as CHU_QH, NguCanhDB, ViTriDB, quan_he_hanh
from .l5_ung_ky import CAN_DUONG   # bảng chung 阳干 (cùng đối tượng, không chép)
from .loi import ChuaHoTro, ToHopCam

# ---- Bảng định nghĩa dùng chung (nguồn ghi từng bảng) ----
SAO_DUONG = frozenset("蓬冲辅禽任")   # TKCM tr.pdf 136–137: 天蓬, 天冲, 天辅, 天禽, 天任 「阳星」; 天芮, 天心, 天柱, 天英 「阴星」
CAT_TINH = frozenset("心任禽辅冲")    # TKCM tr.pdf 136 「天心星、天任星、天禽星、天辅星为四吉星，天冲星是次吉之星」
HUNG_TINH = frozenset("蓬芮柱")       # TKCM tr.pdf 136 「天蓬星、天芮星、天柱星为三凶星；天英星中平」
HUNG_MON = frozenset("伤死惊")        # TKCM tr.pdf 135 伤 / 死 / 惊 「凶门」, 「杜门、景门中平」; 吉门 = 开休生 (co_so.CAT_MON)
CAT_THAN = frozenset("符阴合地天")    # KNCM tr.pdf 84–86: 值符 「最吉之神」, 太阴, 六合, 九地 「一般作为吉神使用」, 「九天吉神」
# 「奇门吉格」 (QUYET_DINH 4a 怀孕 Q5): cách L4 loại cát đủ hiệu lực, hoặc ô 十干克应 mà KNCM xếp một trong 5 nhãn này
# (16 nhãn KNCM đã liệt kê; nhãn 「门吉…门凶…」 phụ thuộc môn, không tính).
NHAN_CAT_KNCM = frozenset({"吉格", "第一吉格", "第二吉格", "第三吉格", "第四吉格"})
NHAN_HUNG_KNCM = frozenset({"凶格", "大凶格", "大凶之格", "主凶"})   # đối xứng với nhãn cát (tôi tự chọn)
# 阳门 / 阴门: TKCM, KNCM không có câu định nghĩa; hai cách (QUYET_DINH việc khác, câu M1) — 6 / 8 môn hai cách như nhau.
MON_DUONG_DON = frozenset("休生伤杜")   # theo cung gốc ở nửa dương độn (1, 8, 3, 4): khớp lời ví dụ 伤, 惊, 休, 杜 (vd 1, 2, 4, 5)
MON_DUONG_QUAI = frozenset("休生伤开")  # theo quẻ gốc (坎 中男, 艮 少男, 震 长男, 乾 父): khớp 伤, 惊, 休, 开 (vd 1, 2, 4, 6)
# Bảng 9 cung → cơ thể (L5D-JB-03, TKCM tr.pdf 185–186): (ngoài thân, trong thân)
CO_THE = {
    9: ("头部、眼部、面部", "心脏、心血管、脑管等"),
    2: ("右耳、右臂、右手、人体肌肤", "脾胃、食道、胰脏等消化系统"),
    4: ("左耳、左臂、头发", "肝胆、血管、经络、气血等"),
    3: ("左肋、左腰、足部", "肝胆、左肺等"),
    7: ("右肋、右腰、口舌、牙齿等", "肺部、气管、右肺等"),
    8: ("左腿、左脚、鼻子", "肠胃消化等系统"),
    6: ("右腿、右脚、头部", "脊髓、筋骨、大肠"),
    1: ("男女外阴部", "肾脏、膀胱、内分泌系统"),
}
NHAN_PHAM = {"辅": "文雅", "任": "慈祥", "心": "正直", "禽": "忠厚", "冲": "风厉", "英": "昏烈", "芮": "贪毒", "柱": "奸诈",
             "蓬": "大恶"}   # L5D-GZ-17…25, TKCM tr.pdf 234 (ảnh: 「天英星昏烈」)


def _knc(c) -> str:
    gc = c.ghi_chu or ""
    return gc.split("KNCM xếp: ")[1].split(";")[0] if "KNCM xếp: " in gc else ""


def cach_cat(nc: NguCanhDB, p: int) -> list:
    """「吉格」 ở cung p (QUYET_DINH 4a 怀孕 Q5)."""
    return [c for c in nc.cach_cuc[p] if (c.loai == "cat" and c.du_hieu_luc)
            or (c.loai == "khac_ung" and _knc(c) in NHAN_CAT_KNCM)]


def cach_hung(nc: NguCanhDB, p: int) -> list:
    """「凶格」 ở cung p: cách L4 loại hung, hoặc ô 十干克应 KNCM xếp 凶格 / 大凶格 / 大凶之格 / 主凶."""
    return [c for c in nc.cach_cuc[p] if (c.loai == "hung" and c.du_hieu_luc)
            or (c.loai == "khac_ung" and _knc(c) in NHAN_HUNG_KNCM)]


def _ten_cach(c) -> str:
    return (c.ten or c.doi_tuong or c.quy_tac) + (f" (KNCM {_knc(c)})" if c.loai == "khac_ung" else "")


# ---- Kiểu ----
@dataclass(frozen=True)
class CauDB:
    ma: str             # mã quy tắc L5D-…
    dk: tuple           # điều kiện (mọi điều kiện phải đủ)
    loi: str            # lời sách (chữ theo ảnh)
    khoa: str           # khóa có liền trong bản OCR ở trang (kiem_quy_tac)
    trang: int          # tr.pdf
    ghi_chu: str = ""
    ngoai_le: tuple = ()  # ((mã, điều kiện, lời, khóa), …): lời 「但…则…」 của sách, hiện kèm, mỗi điều kiện đủ / thiếu
    sach: str = ""      # sách của câu khi khác sách của mục (lượt 4d: câu KNCM trong mục TKCM); rỗng = sách của mục


@dataclass(frozen=True)
class XemDB:
    ma: str
    ten: str            # chữ sách
    ham: str            # tên hàm xem trong XEM
    vai: tuple          # vai được xem
    khoa: str
    trang: int
    ghi_chu: str = ""
    sach: str = ""      # như CauDB.sach


@dataclass(frozen=True)
class MucDB:
    ma: str             # DB-…
    ten: str            # chữ sách (tên chương / phần)
    ten_viet: str
    trang: int
    vai: dict           # tên vai → tuple yếu tố
    cau: tuple
    khoa: str           # khóa của câu gán vai
    dung_than: tuple    # vai dùng làm dụng thần cho L5 khung (vị trí, quan hệ, ứng kỳ)
    xem: tuple = ()
    vai_chon: dict = field(default_factory=dict)   # vai → các yếu tố người dùng chọn được (đầu tiên là mặc định)
    ghi_chu: str = ""
    cap_nguoc: tuple = ()  # ((câu A, câu B, ghi chú), …): hai câu cùng điều kiện, lời khác (R15) — hiện cả hai
    sach: str = "TKCM"  # sách của mục (trang, khóa); lượt 4d thêm mục / câu theo KNCM
    vai_dong_bo: tuple = ()  # ((vai A, vai B, …), …): các vai phải chọn cùng phương án (cùng thứ tự trong vai_chon), vd 主队 / 客队

    @property
    def nguon(self) -> str:
        return nguon_cua(self.trang, self.sach)


@dataclass(frozen=True)
class DieuKienDB:
    ten: str
    dung: bool | None   # True đủ · False thiếu · None không xét được
    bang_chung: str
    quy_tac: str = ""


@dataclass(frozen=True)
class KetQuaCauDB:
    ma: str
    loi: str
    trang_thai: str     # "ap" · "khong_ap" · "khong_xet"
    dieu_kien: tuple    # DieuKienDB
    ngoai_le: tuple     # ((mã, lời, trạng thái, tuple DieuKienDB), …)
    nguon: str
    ghi_chu: str = ""


@dataclass(frozen=True)
class KetQuaXemDB:
    ma: str
    ten: str
    noi_dung: tuple     # chuỗi
    nguon: str
    ghi_chu: str = ""


@dataclass(frozen=True)
class LuanDoanMucDB:
    muc: str
    ten: str
    vai: dict           # vai → yếu tố đã dùng
    vi_tri: dict        # vai → tuple[ViTriDB]
    cau: tuple          # KetQuaCauDB
    xem: tuple          # KetQuaXemDB
    cap_nguoc: tuple
    canh_bao: tuple
    loi_luan: dict | None = None     # lời thường ghép từ nhãn câu (kmdg/loi_luan_duong_ban.py, LL-5); không đổi các trường trên
    goi_y_huong: dict | None = None  # gợi ý hướng (LL-5); None = việc không chọn hướng hoặc tắt


# ---- Vị trí của vai ----
def _vt_rieng(nc: NguCanhDB, yt: str) -> tuple:
    ban = nc.ban
    if yt == "@坤星":   # sao thiên bàn ở Khôn (「天盘临坤宫之星」, TKCM tr.pdf 210): chỉ sao chính, không lấy 天禽 gửi theo
        o = ban[2]       # 天芮 (QUYET_DINH việc khác câu M4; ví dụ 3 TKCM tr.pdf 215 tác giả chỉ dùng 天芮)
        return (ViTriDB(2, "thiên bàn", f"sao:{o.thien_sao}", yt, "L5D-HT-01", "sao thiên bàn ở Khôn"),)
    if yt == "@坤门":   # 「坤宫所临之门」
        return (ViTriDB(2, "môn", f"mon:{ban[2].mon}", yt, "L5D-HT-03", "môn ở Khôn"),)
    if yt == "@时星":   # 「时干所临天盘星」: sao thiên bàn ở cung can giờ
        ra = []
        for v in nc.vi_tri("时干"):
            o = ban[v.cung]
            ra += [ViTriDB(v.cung, "thiên bàn", f"sao:{s}", yt, "L5D-HT-11", f"sao ở cung can giờ {v.cung}")
                   for s in (o.thien_sao, o.thien_sao_ky) if s]
        return tuple(ra)
    for f in VT_THEM:   # vị trí riêng của mô-đun mục lượt sau (vd l5_duong_ban_muc_4b)
        ra = f(nc, yt)
        if ra is not None:
            return ra
    raise ValueError(f"vị trí riêng không đọc được: {yt!r}")


def vi_tri_vai(nc: NguCanhDB, vai: dict, ten: str) -> tuple:
    if ten not in vai:
        raise ValueError(f"vai không có trong mục: {ten!r}")
    ra = []
    for yt in vai[ten]:
        ra.extend(_vt_rieng(nc, yt) if yt.startswith("@") else nc.vi_tri(yt))
    return tuple(ra)


def _mo_ta(v: ViTriDB) -> str:
    return f"{v.yeu_to} ({v.doi_tuong}) ở cung {v.cung}"


# ---- Điều kiện nguyên tử ----


def _hai(nc, vai, A, B, kiem, ten, ma):
    va, vb = vi_tri_vai(nc, vai, A), vi_tri_vai(nc, vai, B)
    if not va or not vb:
        return DieuKienDB(ten, None, f"không có vị trí của {A if not va else B}", ma)
    thieu = []
    for x in va:
        for y in vb:
            ok, bc = kiem(x, y)
            if ok:
                return DieuKienDB(ten, True, bc, ma)
            thieu.append(bc)
    return DieuKienDB(ten, False, "; ".join(dict.fromkeys(thieu)), ma)


def _mot(nc, vai, A, kiem, ten, ma):
    va = vi_tri_vai(nc, vai, A)
    if not va:
        return DieuKienDB(ten, None, f"không có vị trí của {A}", ma)
    thieu, khong_xet = [], []
    for x in va:
        ok, bc = kiem(x)
        if ok:
            return DieuKienDB(ten, True, bc, ma)
        (khong_xet if ok is None else thieu).append(bc)
    if khong_xet and not thieu:
        return DieuKienDB(ten, None, "; ".join(khong_xet), ma)
    return DieuKienDB(ten, False, "; ".join(dict.fromkeys(thieu + khong_xet)), ma)


def _tt(nc, p, doi_tuong, ten_tap, ma=None):
    return [t for t in nc.trang_thai[p] if t.doi_tuong == doi_tuong and t.ten in ten_tap and (ma is None or t.quy_tac in ma)]


def danh_gia(nc: NguCanhDB, dk: tuple, vai: dict) -> DieuKienDB:
    loai = dk[0]
    if loai in ("hoac", "va"):
        con = [danh_gia(nc, d, vai) for d in dk[1]]
        ten = (" 或 " if loai == "hoac" else " 且 ").join(c.ten for c in con)
        bc = " | ".join(f"{c.ten}: {'đủ' if c.dung else 'thiếu' if c.dung is False else 'không xét được'} ({c.bang_chung})"
                        for c in con)
        if loai == "hoac":
            dung = True if any(c.dung for c in con) else (None if any(c.dung is None for c in con) else False)
        else:
            dung = False if any(c.dung is False for c in con) else (None if any(c.dung is None for c in con) else True)
        return DieuKienDB(dk[2] if len(dk) > 2 else ten, dung, bc, "")
    if loai == "viec":   # ("viec", X, lời): người dùng cho biết X về việc (SU_VIEC_DB) — như điều kiện 「việc」 của Phi Bàn
        _, x, loi = dk
        co = x in (getattr(nc, "su_viec", None) or ())
        return DieuKienDB(loi, co, "người dùng cho biết" if co else "người dùng chưa cho biết", "")
    if loai == "khong_co":
        c = danh_gia(nc, dk[1], vai)
        return DieuKienDB(dk[2] if len(dk) > 2 else "非 " + c.ten, None if c.dung is None else not c.dung, c.bang_chung, c.quy_tac)
    if loai == "chua_ho_tro":
        return DieuKienDB(dk[1], None, "chưa hỗ trợ: " + dk[1], "")
    if loai == "cung":   # ("cung", qh, A, B): 横看 — hành cung của A so với hành cung của B (L5D-QH-01)
        _, qh, A, B = dk

        def kiem(x, y):
            r = "同宫" if x.cung == y.cung else quan_he_hanh(HANH_CUNG[x.cung], HANH_CUNG[y.cung])
            return (r == qh or (qh == "比和" and r == "同宫")), f"{_mo_ta(x)} ({HANH_CUNG[x.cung]}) với {_mo_ta(y)} ({HANH_CUNG[y.cung]}): {r}"
        return _hai(nc, vai, A, B, kiem, f"{A}宫{CHU_QH[qh]}{B}宫", "L5D-QH-01")
    if loai == "xung":   # cung đối xung (L5D-QH-02 chi cung; cung đối = tổng 10)
        _, A, B = dk

        def kiem(x, y):
            return doi_xung(x.cung) == y.cung, f"cung {x.cung} và cung {y.cung}" + (" đối xung" if doi_xung(x.cung) == y.cung else " không đối xung")
        return _hai(nc, vai, A, B, kiem, f"{A}{B}两宫相冲", "L5D-QH-01")
    if loai == "hanh":   # ("hanh", qh, A, B): hành của chính yếu tố (sao với sao…)
        _, qh, A, B = dk

        def kiem(x, y):
            ha, hb = x.hanh(nc.tham_so), y.hanh(nc.tham_so)
            r = quan_he_hanh(ha, hb)
            return r == qh, f"{x.doi_tuong} ({ha}) với {y.doi_tuong} ({hb}): {r}"
        return _hai(nc, vai, A, B, kiem, f"{A}{CHU_QH[qh]}{B}", "L5D-QH-02")
    if loai == "cung_tt":   # ("cung_tt", A, tập tên, tên điều kiện): trạng thái của CUNG mà A rơi vào (L3, vd vượng suy theo tháng)
        _, A, tap, ten = dk

        def kiem(x):
            if not nc.thang and tap & set("旺相休囚死"):
                return None, "không có trụ tháng"
            co = _tt(nc, x.cung, "cung", tap, ("L3D-VS-01", "L3D-TK-02"))
            vs = [t.ten for t in nc.trang_thai[x.cung] if t.doi_tuong == "cung" and t.quy_tac == "L3D-VS-01"]
            return bool(co), f"cung {x.cung} của {x.yeu_to}: " + (", ".join(t.ten + (f" ({t.ghi_chu})" if t.ghi_chu else "") for t in co) or "theo tháng " + "/".join(vs))
        return _mot(nc, vai, A, kiem, ten, "L3D-VS-01")
    if loai == "tt":   # ("tt", A, tập tên, mã L3 hoặc None, tên điều kiện): trạng thái L3 của CHÍNH yếu tố A ở cung nó đứng
        _, A, tap, ma, ten = dk

        def kiem(x):
            # NM-04: thiếu trụ tháng thì L3 gắn 入墓 mà chưa phân 休囚 / 旺相 (phản biện A1, 05/12/2026)
            if ma and set(ma) & {"L3D-VS-01", "L3D-VS-02", "L3D-NM-04"} and not nc.thang:
                return None, "không có trụ tháng"
            co = _tt(nc, x.cung, x.doi_tuong, tap, ma)
            bc = f"{_mo_ta(x)}: " + (", ".join(f"{t.ten} [{t.quy_tac}]" for t in co) or "không có " + "/".join(sorted(tap)))
            if not co and "入墓" in tap and "入库" not in tap:   # lượt 5 (kiểm 4c GS-09): hiện 入库 để người đọc thấy ở cung mộ
                kho = _tt(nc, x.cung, x.doi_tuong, {"入库"}, ma)
                if kho:
                    bc += f"; có 入库 [{kho[0].quy_tac}] (旺相 ở cung mộ, KNCM tr.pdf 77 phân biệt với 入墓)"
            return bool(co), bc
        return _mot(nc, vai, A, kiem, ten, (ma or ("",))[0])
    if loai == "khong":   # cung của A tuần không (theo giờ hoặc ngày, L3D-TK-02)
        _, A = dk

        def kiem(x):
            co = _tt(nc, x.cung, "cung", {"空"})
            return bool(co), f"cung {x.cung}: " + (", ".join("空 " + t.ghi_chu for t in co) or "không 空")
        return _mot(nc, vai, A, kiem, f"{A}空亡", "L3D-TK-02")
    if loai == "dac_ky":   # cung của A có thiên can 乙丙丁 (「得三奇」, 「临三奇」)
        _, A = dk

        def kiem(x):
            o = nc.ban[x.cung]
            ky = [c for c in (o.thien_can, o.thien_can_ky) if c in TAM_KY]
            return bool(ky), f"cung {x.cung} thiên can {o.thien_can}{o.thien_can_ky or ''}" + (f": có {''.join(ky)}" if ky else ": không có 乙丙丁")
        return _mot(nc, vai, A, kiem, f"{A}宫得三奇", "L4D-QU-01")
    if loai in ("cat_mon", "hung_mon"):
        _, A = dk
        tap = CAT_MON if loai == "cat_mon" else HUNG_MON

        def kiem(x):
            m = nc.ban[x.cung].mon
            return m in tap, f"cung {x.cung} môn {m}门"
        return _mot(nc, vai, A, kiem, f"{A}宫{'吉门' if loai == 'cat_mon' else '凶门'}", "L5D-QU-11")
    if loai in ("cat_cach", "hung_cach"):
        _, A = dk
        f = cach_cat if loai == "cat_cach" else cach_hung

        def kiem(x):
            ds = f(nc, x.cung)
            return bool(ds), f"cung {x.cung}: " + (", ".join(dict.fromkeys(_ten_cach(c) for c in ds)) or "không có")
        return _mot(nc, vai, A, kiem, f"{A}宫{'吉格' if loai == 'cat_cach' else '凶格'}", "L5D-QU-11")
    if loai == "cat_than":
        _, A = dk

        def kiem(x):
            t = nc.ban[x.cung].thien_than
            return t in CAT_THAN, f"cung {x.cung} thần {t}"
        return _mot(nc, vai, A, kiem, f"{A}宫吉神", "L5D-QU-11")
    if loai == "than":   # ("than", A, tập thần): thần thiên bàn ở cung của A
        _, A, tap = dk

        def kiem(x):
            t = nc.ban[x.cung].thien_than
            return t in tap, f"cung {x.cung} thần {t}"
        return _mot(nc, vai, A, kiem, f"{A}宫上乘{'/'.join(sorted(tap))}", "L5D-QU-01")
    if loai == "sao_o":   # ("sao_o", A, tập sao, tên): sao thiên bàn ở cung của A
        _, A, tap, ten = dk

        def kiem(x):
            o = nc.ban[x.cung]
            s = [s for s in (o.thien_sao, o.thien_sao_ky) if s]
            return bool(set(s) & tap), f"cung {x.cung} sao {'、'.join('天' + i for i in s)}"
        return _mot(nc, vai, A, kiem, ten, "L5D-QU-01")
    if loai == "co_cach":   # ("co_cach", A, mã L4): cách L4 có mã trong tập ở cung của A (「乘…」, 「临…」)
        _, A, ma = dk

        def kiem(x):
            ds = [c for c in nc.cach_cuc[x.cung] if c.quy_tac in ma]
            return bool(ds), f"cung {x.cung}: " + (", ".join(dict.fromkeys(f"{c.ten} [{c.quy_tac}]" for c in ds)) or "không có")
        return _mot(nc, vai, A, kiem, f"{A}宫{'/'.join(ma)}", ma[0])
    if loai in ("duong", "am"):   # ("duong", A, kiểu): âm dương của sao / can của A
        _, A, kieu = dk

        def kiem(x):
            loai_x, ten = x.doi_tuong.split(":")
            if kieu == "sao":
                d = ten in SAO_DUONG
                return d == (loai == "duong"), f"天{ten} {'阳星' if d else '阴星'}"
            d = ten in CAN_DUONG
            return d == (loai == "duong"), f"{ten} {'阳干' if d else '阴干'}"
        return _mot(nc, vai, A, kiem, f"{A}{'阳' if loai == 'duong' else '阴'}{'星' if kieu == 'sao' else '干'}",
                    "L5D-HT-01" if kieu == "sao" else "L5D-HT-02")
    if loai in ("mon_duong", "mon_am"):   # môn âm / dương theo V46 (QUYET_DINH việc khác câu M1): a độn, b quẻ
        _, A = dk
        tap = MON_DUONG_DON if nc.tham_so.V46 == "a" else MON_DUONG_QUAI

        def kiem(x):
            m = x.doi_tuong.split(":")[1]
            a, b = m in MON_DUONG_DON, m in MON_DUONG_QUAI
            d = m in tap
            ghi = f"{m}门 {'阳' if d else '阴'}门 theo {'độn' if nc.tham_so.V46 == 'a' else 'quẻ'} (V46)"
            if a != b:
                khac = b if nc.tham_so.V46 == "a" else a
                ghi += f"; theo {'quẻ' if nc.tham_so.V46 == 'a' else 'độn'} là {'阳' if khac else '阴'}门 — sách không định nghĩa"
            return d == (loai == "mon_duong"), ghi
        return _mot(nc, vai, A, kiem, f"{A}{'阳门' if loai == 'mon_duong' else '阴门'}", "L5D-QU-12")
    if loai == "mon_tap":   # ("mon_tap", A, tập môn): môn của A (yếu tố môn) thuộc tập (dùng để đo cách đọc 阳门)
        _, A, tap = dk

        def kiem(x):
            m = x.doi_tuong.split(":")[1]
            return m in tap, f"{m}门"
        return _mot(nc, vai, A, kiem, f"{A} thuộc {''.join(sorted(tap))}", "L5D-HT-03")
    if loai in ("phuc_ngam", "phan_ngam"):   # ("phuc_ngam", tập phần): phục / phản ngâm cả bàn (sao, môn; L3D-PP)
        _, phan = dk
        tt = nc.trang_thai
        co = tt.phuc_ngam if loai == "phuc_ngam" else tt.phan_ngam
        ten = "伏吟" if loai == "phuc_ngam" else "反吟"
        trung = sorted(co & set(phan))
        return DieuKienDB(ten, bool(trung), f"{ten} cả bàn: {', '.join(sorted(co)) or 'không'} (xét {'/'.join(phan)})", "L3D-PP-01" if loai == "phuc_ngam" else "L3D-PP-02")
    if loai == "thang":   # ("thang", tập chi tháng, tên)
        if not nc.thang:
            return DieuKienDB(dk[2], None, "không có trụ tháng", "L3D-VS-01")
        return DieuKienDB(dk[2], nc.thang[1] in dk[1], f"tháng {nc.thang}", "L3D-VS-01")
    if loai == "cung_la":   # ("cung_la", A, tập cung, tên): A rơi vào một cung trong tập (Trung 5 tính ở Khôn 2)
        _, A, tap, ten = dk

        def kiem(x):
            return x.cung in tap, f"{_mo_ta(x)}"
        return _mot(nc, vai, A, kiem, ten, "L5D-QU-07")
    if loai == "truc_phu_la":   # ("truc_phu_la", sao): sao Trực Phù chính là sao đó (「天冲星就是值符」)
        s = nc.ban.cuc.truc_phu
        return DieuKienDB(f"天{dk[1]}为值符", s == dk[1], f"sao Trực Phù 天{s}", "L5D-QU-09")
    for f in DK_THEM:   # điều kiện của mô-đun mục lượt sau
        r = f(nc, dk, vai)
        if r is not None:
            return r
    raise ValueError(f"điều kiện không đọc được: {dk!r}")


# ---- Hàm dựng câu ----
def C(ma, dk, loi, khoa, trang, ghi_chu="", ngoai_le=(), sach=""):
    return CauDB(ma, tuple(dk), loi, khoa, trang, ghi_chu, tuple(ngoai_le), sach)


H, V = "hoac", "va"


def SINH3(A, ds, chieu="bi"):
    """Mỗi bên trong ds sinh cung A (chieu="bi") / cung A sinh mỗi bên (chieu="ra"), tách điều kiện từng bên. Đọc "một trong ba"
    hay "cả ba": QUYET_DINH việc khác câu M2 (dk gói bởi NHOM)."""
    return [("cung", "生", b, A) if chieu == "bi" else ("cung", "生", A, b) for b in ds]


def KHAC3(A, ds, chieu="bi"):
    return [("cung", "克", b, A) if chieu == "bi" else ("cung", "克", A, b) for b in ds]


def NHOM(ds, ten):
    """「得天辅星、值符、年干相生」: một trong các bên (QUYET_DINH việc khác câu M2: đọc 「một trong」, mỗi bên hiện đủ / thiếu)."""
    return (H, ds, ten)


def VUONG(A):
    return ("cung_tt", A, frozenset("旺相"), f"{A}落宫旺相")


def SUY(A):
    return ("cung_tt", A, frozenset("休囚死"), f"{A}落宫休囚")


def CAT_MON_CACH(A):
    return (V, [("cat_mon", A), ("cat_cach", A)], f"{A}宫吉门吉格")


def HUNG_MON_CACH(A):
    return (V, [("hung_mon", A), ("hung_cach", A)], f"{A}宫凶门凶格")


# Bước 4 (3a), 16/12/2026 (Thủy Còi quyết theo quyền anh Dũng giao, bao-cao/buoc-4/PHIEU_DE_XUAT_BUOC_4.md «Quyết»): năm sinh bên
# nam / bên nữ của mục hôn nhân — tham số tùy chọn nam_sinh_nam, nam_sinh_nu của NguCanhDB. Vai, câu, mục xem dưới đây chỉ dùng khi
# có năm sinh (không nhập thì đầu ra như trước); vai không nằm trong MucDB.vai để bảng vai / danh mục không đổi.
VAI_HAI_BEN = {"DB-HN": {"男命": ("男命",), "女命": ("女命",)}}
CAU_HAI_BEN = frozenset(f"L5D-HN-{i:02d}" for i in range(9, 14))      # quan hệ hai cung: chỉ khi có đủ hai năm sinh
XEM_HAI_BEN = {"L5D-HN-14": "男命", "L5D-HN-15": "女命"}               # cung năm sinh từng bên: khi có năm sinh bên đó
TEN_BEN = {"男命": "bên nam", "女命": "bên nữ"}
VD_HAI_BEN = ("Ví dụ tác giả xét năm sinh cả hai bên và so hai cung (tóm tắt, không phải quy tắc): 实例二 tr.pdf 201 「男命甲辰壬在4宫，"
              "生女命庚9宫」 → nam chủ động theo đuổi; 实例四 tr.pdf 205 năm sinh vợ (辛, cung 3) khắc năm sinh chồng (壬, cung 2), kèm 六合"
              "空亡 → ly hôn; 实例六 tr.pdf 209 hai cung 2 và 8 đối xung nhưng cùng Thổ 「又有比和之意」, kèm 伏吟 → không ly hôn")


def nam_sinh_hai_ben(nc, ma_muc: str) -> dict:
    """{vai 男命 / 女命: can chi} của các bên đã nhập năm sinh (mục có VAI_HAI_BEN; mục khác: rỗng)."""
    if ma_muc not in VAI_HAI_BEN:
        return {}
    ns = {"男命": getattr(nc, "nam_sinh_nam", None), "女命": getattr(nc, "nam_sinh_nu", None)}
    return {k: v for k, v in ns.items() if v}


TP = 221   # 求学
GP = 233   # 工作
# Điều người dùng cho biết về loại việc theo mục (anh Dũng chốt 17/12/2026, E-e câu 4 A): mục → {mã: lời}. Câu chỉ đúng cho
# người đang giữ chức (晋升, 降调, 调任, 革职, 降罚 — TKCM tr.pdf 233) chỉ xét khi người dùng cho biết tai_chuc; xin việc / phân công
# (ca TKCM-027) không áp các câu đó. 职门 thêm 生门 (đơn vị liên quan tiền — ví dụ tác giả TKCM-032, tr.pdf 244).
SU_VIEC_DB = {"DB-GZ": {"tai_chuc": "bạn đang giữ chức (hỏi thăng chức, điều chuyển, giữ chức)"}}
TAI_CHUC = ("viec", "tai_chuc", "người hỏi đang giữ chức (thăng chức / điều chuyển)")
# C1 (anh Dũng chốt phương án A 18/12/2026, bao-cao/nguyen-ly-3-truc/04-diem-can-anh-chon.md): mục Thi cử hỏi rõ «ai là người hỏi»
# — TKCM tr.pdf 221 「如果是考生本人求测，则以日干为考生；如果是父母求测子女考学情况，则以时干为考生」. Mỗi lựa chọn là một vai_chon sẵn
# có (phương án đầu = mặc định, kết quả y như trước); nhan_nam_sinh: nhãn ô năm sinh (năm sinh của thí sinh, không phải người hỏi).
NGUOI_HOI_DB = {"DB-KS": {
    "hoi": "Ai là người hỏi?",
    "chon": ({"ma": "thi_sinh", "loi": "Chính thí sinh hỏi", "vai_chon": {"考生": ("日干",)},
              "nhan_nam_sinh": "Năm sinh của thí sinh (của bạn)"},
             {"ma": "cha_me", "loi": "Cha mẹ hỏi cho con", "vai_chon": {"考生": ("时干",)},
              "nhan_nam_sinh": "Năm sinh của thí sinh (của con, không phải của cha mẹ)"})}}

# ======================================================================================================================
MUC_DB = [
    # ---------------- 疾病 TKCM tr.pdf 185–186 ----------------
    MucDB("DB-JB", "人体疾病预测", "Bệnh tật", 185,
          {"病": ("sao:芮",), "医": ("sao:心", "can:乙"), "本人": ("日干",)}, (
              C("L5D-JB-05", [("cung_la", "病", frozenset({3, 4}), "天芮落震巽二宫")], "病神受克不药而愈",
                "落震巽二宫病神受克不药而愈", 139, "古云, TKCM tr.pdf 139 (chương 九星旺相); ví dụ 3 tr.pdf 191 tác giả dùng ở tháng "
                "巳 (không phải 正月二月): xét theo cung, như chữ câu cổ"),
              C("L5D-JB-06", [("cung_la", "病", frozenset({6, 7}), "天芮落乾兑二宫")], "为旺为不能治", "二宫为旺为不能治", 139,
                "古云; tác giả giảng thêm 「如果秋季金旺之时」 (câu cổ chỉ nói cung): xét theo cung"),
              C("L5D-JB-07", [("thang", frozenset("辰戌丑未"), "辰、戌、丑、未月"),
                              ("cung_la", "病", frozenset({2, 8}), "落中五宫或坤艮二宫")], "则疾病缠绵", "则疾病缠绵", 139,
                "Trung 5 tính ở Khôn 2 (R17)"),
              C("L5D-JB-08", [("thang", frozenset("亥子"), "亥、子水月"), ("cung_la", "病", frozenset({1}), "落坎宫")],
                "为休囚状态，病虽缠绵而可以医治", "病虽缠", 139),
          ), "以九星中的天芮星为疾病的主要代表符号", ("病", "医", "本人"),
          xem=(XemDB("L5D-JB-01", "又以天心星和乙奇为医生和医药的代表符号，看其落宫与病星天芮落宫的生克关系，以此判断治疗的成败及效果",
                     "sinh_khac_nhom", ("医",), "以此判断治疗的成败及效果", 186, "sách không nói chiều nào thành: hiện quan hệ"),
               XemDB("L5D-JB-02", "同时兼看八门中的死门、伤门、惊门、杜门、景门", "mon_benh", ("病",), "同时兼看八门中的死门", 186),
               XemDB("L5D-JB-03", "以奇门的九宫格摹拟人体", "co_the", ("病",), "首先以奇门的九宫格摹拟人体", 185,
                     "bảng 9 cung (ngoài thân / trong thân, TKCM tr.pdf 185–186); nội / ngoại bàn ở L5 khung"),
               XemDB("L5D-JB-04", "还要看天芮星所临的三奇六仪，以及上乘八神状况", "tuong_cung", ("病",), "还要看天芮星所临的",
                     186, "tính chất, bộ phận bệnh: hiện can, thần, sao, môn, cách ở cung 天芮 (không lời đoán)")),
          ghi_chu="Câu 「再根据奇门格局的吉凶，节气时令的旺相休囚以及与求测者本人的生克情况，综合判断」 không nói cung nào, chiều "
                  "nào: L5 khung hiện trạng thái và quan hệ của 病 với 本人 (日干)."),

    # ---------------- 婚姻 TKCM tr.pdf 198 ----------------
    MucDB("DB-HN", "恋爱婚姻预测", "Tình yêu, hôn nhân", 198,
          {"女": ("can:乙",), "男": ("can:庚",), "媒": ("than:合",), "第三者女": ("can:丁",), "第三者男": ("can:丙",),
           "年命": ("年命",)}, (
              C("L5D-HN-01", [(H, [("cung", "生", "女", "男"), ("cung", "生", "男", "女"), ("cung", "比和", "女", "男")],
                               "两者落宫相生和比和"),
                              (V, [CAT_MON_CACH("女"), CAT_MON_CACH("男")], "又逢吉门吉格")],
                "恋爱可成，婚姻美满", "则恋爱可成，婚姻美满", 198,
                "「相生和比和」 = tương sinh hoặc tỷ hòa; 「吉门吉格」: 吉门 (开休生) và 吉格 ở CẢ cung 乙 VÀ cung 庚 — anh Dũng chốt "
                "17/12/2026 (E-e câu 1 A, ca TKCM-010: tác giả xét phía người được hỏi, tr.pdf 199–200), thay câu M3 cũ (cung 乙 "
                "hoặc cung 庚); ví dụ TKCM-015 (tr.pdf 209, tác giả chỉ dựa 相生) là chỗ tác giả lệch, anh chốt ghi lệch có tên"),
              C("L5D-HN-02", [(H, [("xung", "女", "男"), ("cung", "克", "女", "男"), ("cung", "克", "男", "女")], "两宫相冲相克")],
                "婚事难成，或夫妻关系不好", "婚事难成", 198, "「相冲相克」: xung hoặc khắc, chiều nào cũng được (QUYET_DINH việc khác câu M3)"),
              C("L5D-HN-03", [("cung", "生", "媒", "女")], "媒人偏向女方", "媒人偏向女方", 198),
              C("L5D-HN-04", [("cung", "生", "媒", "男")], "媒人偏向男方", "媒人偏向男方", 198),
              # Bước 4 (3a), 16/12/2026: quan hệ hai cung năm sinh bên nam / bên nữ — chỉ mô tả (nhãn trung), không gán tốt
              # xấu; chỉ hiện khi nhập đủ hai năm sinh (CAU_HAI_BEN)
              *(C(ma, [("cung", qh, a, b)], "以此帮助判断他们之间恋爱或婚姻的结局", "以此帮助判断他们之间恋爱或婚姻的结局", 198,
                  f"Quan hệ hai cung năm sinh: {mo_ta}. Sách chỉ nói xem để giúp đoán kết cục, không nói chiều nào tốt: máy "
                  "chỉ mô tả. " + VD_HAI_BEN)
                for ma, qh, a, b, mo_ta in (
                    ("L5D-HN-09", "生", "男命", "女命", "cung năm sinh bên nam sinh cung năm sinh bên nữ"),
                    ("L5D-HN-10", "生", "女命", "男命", "cung năm sinh bên nữ sinh cung năm sinh bên nam"),
                    ("L5D-HN-11", "克", "男命", "女命", "cung năm sinh bên nam khắc cung năm sinh bên nữ"),
                    ("L5D-HN-12", "克", "女命", "男命", "cung năm sinh bên nữ khắc cung năm sinh bên nam"),
                    ("L5D-HN-13", "比和", "男命", "女命", "hai cung cùng hành (比和; cùng cung tính là 比和)"))),
          ), "测恋爱婚姻一般以天盘乙奇为女方", ("女", "男", "媒"),
          xem=(XemDB("L5D-HN-05", "乙奇落宫所临门、星、神及格局，代表女方性格、身材、长相及职业状态", "tuong_cung", ("女",),
                     "代表女方性格", 198),
               XemDB("L5D-HN-06", "庚落宫所临门、星、神及格局，代表男方性格、身材、长相及职业状态", "tuong_cung", ("男",),
                     "代表男方性格", 198),
               XemDB("L5D-HN-07", "以丁奇为插足男女双方的第三者女人，以丙奇为插足男女双方的第三者男人", "tuong_cung",
                     ("第三者女", "第三者男"), "以丙奇为插足男女双方的第三者男人", 198),
               XemDB("L5D-HN-08", "分别看男、女双方的年命落宫情况", "tuong_cung", ("年命",), "还可以分别看男", 198,
                     "năm mệnh của một bên (máy nhận một năm sinh); 「已婚者…用神相合之干为配偶」 không nói 用神 nào: chưa lập"),
               # Bước 4 (3a): cung năm sinh bên nam / bên nữ — chỉ hiện khi nhập năm sinh bên đó (XEM_HAI_BEN)
               XemDB("L5D-HN-14", "分别看男、女双方的年命落宫情况", "tuong_cung", ("男命",), "女双方的年命落宫情况", 198,
                     "năm sinh bên nam (tham số nam_sinh_nam); " + VD_HAI_BEN),
               XemDB("L5D-HN-15", "分别看男、女双方的年命落宫情况", "tuong_cung", ("女命",), "女双方的年命落宫情况", 198,
                     "năm sinh bên nữ (tham số nam_sinh_nu); " + VD_HAI_BEN)),
          ghi_chu="乙, 庚 thiên bàn (TKCM ghi rõ 「天盘」); ngoài lề 「已婚者，还可以用神相合之干为配偶」: sách không nói 用神 nào, chưa lập.",
          cap_nguoc=(("L5D-HN-01", "L5D-HN-02", "乙, 庚 ở cặp cung 2–8 (cùng Thổ): vừa 比和 (HN-01) vừa đối xung (HN-02); sách "
                      "không nói bên nào thắng, máy hiện cả hai (QUYET_DINH việc khác câu M3)"),)),

    # ---------------- 怀孕 TKCM tr.pdf 210–211 ----------------
    MucDB("DB-HT", "怀孕分娩预测", "Mang thai, sinh nở", 210,
          {"产室": ("cung:2",), "产母": ("地盘sao:芮",), "胎儿": ("@坤星",), "胎门": ("@坤门",), "母": ("日干",),
           "子": ("时干",), "时星": ("@时星",)}, (
              C("L5D-HT-01", [("duong", "胎儿", "sao")], "男胎儿", "阳星为男胎儿", 210, "天盘临坤宫之星 阳星 (TKCM tr.pdf 136–137)"),
              C("L5D-HT-02", [("am", "胎儿", "sao")], "女胎儿", "阴星为女胎儿", 210),
              C("L5D-HT-03", [("chua_ho_tro", "Chuyển Bàn: 天禽 không có vị trí riêng (luôn gửi theo 天芮), nên 「天禽临坤」 trùng "
                                              "đúng các bàn sao phục ngâm (240 / 1.080 bàn); ví dụ 3 (TKCM tr.pdf 215) Khôn có 芮禽 "
                                              "mà tác giả chỉ dùng 天芮 + can 癸, không đoán song sinh")],
                "为双生，阳干是男孩，阴干是女孩", "其中天禽星临坤宫为双生", 210,
                "Không xét trong Chuyển Bàn (QUYET_DINH việc khác câu M4 (c)); câu vẫn hiện kèm lý do"),
              C("L5D-HT-04", [("mon_duong", "胎门")], "男胎", "阳门为男胎", 210,
                "阳门 / 阴门 theo V46: mặc định theo độn 休生伤杜 dương (QUYET_DINH việc khác câu M1)"),
              C("L5D-HT-05", [("mon_am", "胎门")], "女胎", "阴门为女胎", 210),
              C("L5D-HT-06", [("duong", "子", "can")], "男 (以时干阴阳…来判断男女)", "又可以日为母", 210,
                "「以时干阴阳和所临星、门、宫来判断男女」: câu này chỉ xét can giờ dương; sao, môn, cung của can giờ ở mục xem L5D-HT-22"),
              C("L5D-HT-07", [("am", "子", "can")], "女 (以时干阴阳…来判断男女)", "以时阴阳和所临星", 210),
              C("L5D-HT-08", [("hanh", "克", "产母", "胎儿")], "主产速", "天芮克天盘之星者，主产速", 210,
                "dòng 5420; cùng điều kiện với L5D-HT-11 (R15, QUYET_DINH 怀孕 Q2: hiện cả hai lời)"),
              C("L5D-HT-09", [("hanh", "生", "胎儿", "产母")], "子恋母腹，产迟", "子恋母腹，产迟", 210),
              C("L5D-HT-10", [("hanh", "克", "胎儿", "产母")], "为子克母，主母凶", "为子克母", 210),
              C("L5D-HT-11", [("hanh", "克", "产母", "胎儿")], "母克子，主子亡", "母克子，主子亡", 210,
                "dòng 5422; lời có điều kiện của sách, không phải kết luận tất định (QUYET_DINH 怀孕); 「不碍事」 = thì không ngại",
                ngoai_le=(("L5D-HT-12",
                           (H, [("tt", "胎儿", frozenset("旺相"), ("L3D-VS-02",), "胎儿星得旺相之气 (theo tháng)"),
                                ("cat_cach", "产室")], "但得旺相之气，及奇门吉格者"),
                           "则不碍事", "及奇门吉格者则不碍事"),)),
              C("L5D-HT-13", [("tt", "时星", frozenset({"入墓"}), ("L3D-NM-07",), "时干所临天盘星落地盘墓")],
                "主子死母腹内", "主子死母腹", 210, "sao ở cung can giờ ở cung mộ của hành sao (L3D-NM-07)"),
              C("L5D-HT-14", [HUNG_MON_CACH("产室")], "子母俱凶", "子母俱凶", 211,
                "「天地两盘如果乘凶门凶格者」: cung Khôn có 凶门 và 凶格 (QUYET_DINH 怀孕: câu riêng, xét ở Khôn)"),
              C("L5D-HT-15", [("hanh", "克", "产室", "胎门")], "胎不安", "产室克门，胎不安", 211,
                "「产室克门」: hành cung Khôn (Thổ) khắc hành môn ở Khôn (L3 门受宫克 = 制)"),
              C("L5D-HT-16", [("hanh", "克", "胎门", "产室")], "孕妇常病", "孕妇常病", 211, "「门克坤宫」 = 门迫"),
              C("L5D-HT-17", [("phuc_ngam", ("sao", "mon"))], "为子恋母腹，胎主稳而产迟", "胎主稳而产迟", 211,
                "「如果伏吟」: sao hoặc môn phục ngâm cả bàn (QUYET_DINH việc khác câu M5)"),
              C("L5D-HT-18", [("than", "产室", frozenset("白"))], "则主产速，因白虎为血光神", "因白虎为血光神", 211),
              C("L5D-HT-19", [("tt", "胎门", frozenset({"入墓"}), ("L3D-NM-04",), "门到坤宫休囚入墓")], "可能是死胎",
                "可能是死胎", 211, "「休囚入墓」 = môn ở cung mộ và không 旺相 theo tháng (L3 ghi 入墓, không phải 入库; QUYET_DINH "
                "việc khác câu M5)"),
              C("L5D-HT-20", [("dac_ky", "产室")], "则为吉利", "则为吉利", 211, "「如果临三奇」: Khôn có thiên can 乙丙丁"),
          ), "以坤宫天芮星为母亲", ("产室", "产母", "胎儿", "子"),
          xem=(XemDB("L5D-HT-21", "阳干是男孩，阴干是女孩", "can_khon", ("产室",), "阳干是男孩", 210,
                     "can thiên bàn ở Khôn (gồm can Trung 5 đi cùng 天禽) và âm dương; ví dụ 3 (TKCM tr.pdf 214) 「所临之干癸也为阴干」"),
               XemDB("L5D-HT-22", "以时干阴阳和所临星、门、宫来判断男女", "am_duong_tru", ("子",), "门、宫来判断男女", 210),
               XemDB("L5D-HT-23", "还有以值符为产母，以六合或值使为胎儿来取用神的", "vai_khac", (), "还有以值符为产母", 210),
               XemDB("L5D-HT-24", "一般以坤宫对冲之宫天盘所临之干为应期", "can_doi_khon", ("产室",), "一般以坤宫对冲之宫天盘所临之干为应期",
                     211, "庚上 / 庚下 (「也可按阴日看庚上之干，阳日看庚下之干」) ở ứng kỳ L5 khung (L5D-UK)")),
          cap_nguoc=(("L5D-HT-08", "L5D-HT-11", "cùng điều kiện 天芮 khắc sao thai nhi; 5420 nói tốc độ sinh, 5422 nói an nguy của con "
                                                "kèm ngoại lệ (R15, QUYET_DINH 怀孕 Q2)"),),
          ghi_chu="Q1 (QUYET_DINH 怀孕): sinh khắc mẹ–con dùng hành Thổ của 天芮 (như nhau hai lớp); vị trí: Khôn 2 (地盘天芮, phòng sinh) "
                  "và cung 天芮 thiên bàn (không vong, ứng kỳ) — thêm dụng thần sao:芮 ở L5 khung khi cần."),

    # ---------------- 求学考试 TKCM tr.pdf 221–222 ----------------
    MucDB("DB-KS", "求学考试预测", "Học hành, thi cử", TP,
          {"考生": ("日干",), "院": ("sao:辅",), "主考": ("值符",), "副考": ("值使",), "文章": ("can:丁",),
           "试卷": ("mon:景",), "学校": ("年干",)}, (
              C("L5D-KS-01", [VUONG("考生"), ("dac_ky", "考生"), CAT_MON_CACH("考生"),
                              NHOM(SINH3("考生", ("院", "主考", "学校")), "又得天辅星、值符、年干相生")],
                "能考入理想学校", "能考入理想学校", TP),
              C("L5D-KS-02", [VUONG("考生"), ("dac_ky", "考生"), CAT_MON_CACH("考生"),
                              NHOM(KHAC3("考生", ("院", "主考", "学校"), "ra"), "克天辅星、值符、年干")],
                "也能考入较好学校", "也能考入较好学校", TP),
              C("L5D-KS-03", [SUY("考生"), ("khong_co", ("cat_cach", "考生"), "又不得奇门吉格"),
                              NHOM(SINH3("考生", ("院", "主考", "学校")), "但得天辅星、值符、年干相生")],
                "虽考试成绩不佳，但也能录取", "但也能录取", TP, "「奇门吉格」 = 吉格 (như 怀孕 Q5)"),
              C("L5D-KS-04", [(H, [("tt", "考生", frozenset("死绝"), ("L3D-TS-02",), "死绝"),
                                   ("tt", "考生", frozenset({"入墓"}), ("L3D-NM-01", "L3D-NM-03"), "入墓"),
                                   ("khong", "考生")], "考生落宫死绝入墓或空亡"),
                              HUNG_MON_CACH("考生"),
                              NHOM(KHAC3("考生", ("院", "主考", "学校")), "又受天辅星、值符、年干相克")],
                "定然是考不上", "定然是考不上", TP, "死 / 绝: 12 trường sinh của can ở cung (L3D-TS-02); 入墓: không tính 入库"),
          ), "如果是考生本人求测", ("考生", "院", "主考", "学校"),
          xem=(XemDB("L5D-KS-05", "丁奇为考生文章、景门为试卷，二者落宫状态及与天辅星、值符、年干的生克关系", "sinh_khac_nhom",
                     ("文章", "试卷"), "以此来判断考试答题的优劣及得分状况", 221, "sách không nói chiều: hiện quan hệ"),),
          vai_chon={"考生": (("日干",), ("时干",), ("年命",))},
          ghi_chu="考生: tự hỏi lấy 日干, cha mẹ hỏi lấy 时干, 「还可看考生年命」 lấy 年命 (vai_chon, mỗi lần một yếu tố để mọi điều kiện cùng xét một cung). 「落宫旺相」: vượng "
                  "suy của cung theo tháng (ví dụ 1 TKCM tr.pdf 223 「未月8宫旺相」; QUYET_DINH việc khác câu M2)."),

    MucDB("DB-WS", "武试", "Thi võ (xưa)", 221,
          {"考生": ("日干", "时干"), "主考": ("值符",), "监考": ("sao:冲",), "弓": ("can:己",), "箭": ("can:庚",),
           "马": ("mon:伤",), "靶": ("can:辛",), "策论": ("mon:景",), "年命": ("年命",)}, (
              C("L5D-WS-01", [("tt", "考生", frozenset("旺相"), ("L3D-VS-01",), "日干或时干旺相"),
                              (H, [("cung", "克", "箭", "靶"), ("xung", "箭", "靶")], "甲申庚落宫克甲午辛落宫，或冲其宫")],
                "皆为箭中靶心", "皆为箭中靶心", 222, "「日干或时干旺相」: can theo tháng (L3D-VS-01)"),
              C("L5D-WS-02", [("tt", "策论", frozenset("旺相"), ("L3D-VS-01",), "景门旺相"),
                              (H, [("cung", "生", "策论", "主考"), ("cung", "生", "主考", "策论")], "与直符宫相生")],
                "则能考中", "则能考中", 222),
              C("L5D-WS-03", [("khong_co", ("tt", "策论", frozenset("旺相"), ("L3D-VS-01",), "景门旺相"), "景门不旺相"),
                              ("khong_co", (H, [("cung", "生", "策论", "主考"), ("cung", "生", "主考", "策论")], ""),
                               "不与直符宫相生")], "不中", "反此不中", 222,
                "「反此」 = đảo cả hai vế của câu trước (QUYET_DINH việc khác câu M2)"),
          ), "以甲申庚为箭", ("考生", "箭", "靶", "策论"),
          xem=(XemDB("L5D-WS-04", "还可看年命与值符、天冲星落宫的生克关系", "sinh_khac_nhom", ("年命",), "还可看年命与值符", 222),),
          ghi_chu="Phép xưa; sách: 「如果测武术比赛或军事科目考试，不妨参考古人经验，变通一下进行试验」 (tr.pdf 222)."),

    MucDB("DB-FD", "拜师学艺、入山访道", "Bái sư học đạo (xưa)", 222, {"访道": ("sao:芮",), "传道": ("sao:辅",)}, (
        C("L5D-FD-01", [("cat_mon", "传道"), ("cat_cach", "传道"), ("cung", "生", "传道", "访道")], "必得高人传授",
          "必得高人传授", 222, "「天辅得吉门、吉格来生天芮」"),
        C("L5D-FD-02", [("cung", "比和", "传道", "访道")], "空见人，不传道", "空见人，不传道", 222,
          "CHẾT THEO CẤU TRÚC Chuyển Bàn: 天辅 và 天芮 quay cùng nhau, luôn cách 2 cung trên vòng 1-8-3-4-9-2-7-6 "
          "(gốc 4 và 2), các cặp cách 2 cung không bao giờ cùng hành → không bao giờ 比和 (đo 1.080 bàn × 3: 0 áp). "
          "Giữ câu để hiện đủ lời sách."),
        C("L5D-FD-03", [(H, [("cung", "克", "传道", "访道"), ("cung", "克", "访道", "传道")], "相克")], "不能见人，或不传道",
          "不能见人", 222),
    ), "以天芮星为访道之人", ("访道", "传道")),

    MucDB("DB-TW", "投武", "Bái sư học võ (xưa)", 222, {"武士": ("sao:冲",), "武师": ("值符",)}, (
        C("L5D-TW-01", [(H, [("cung", "生", "武士", "武师"), ("cung", "生", "武师", "武士")], "二者相生")], "主利", "二者相生，主利", 222),
        C("L5D-TW-02", [(H, [("cung", "克", "武士", "武师"), ("cung", "克", "武师", "武士")], "彼此相克")], "不利", "彼此相克，不利", 222),
        C("L5D-TW-03", [("truc_phu_la", "冲")], "则大利", "如果天冲星就是值符", 222),
        C("L5D-TW-04", [(H, [("phan_ngam", ("sao", "mon")), ("phuc_ngam", ("sao", "mon"))], "遇反吟、伏吟")], "不利",
          "遇反吟、伏吟不利", 222),
    ), "以天冲星为武士", ("武士", "武师"),
        ghi_chu="天冲 là Trực Phù thì 武士, 武师 cùng cung (同宫 = 比和): TW-01, TW-02 không áp, TW-03 áp."),

    # ---------------- 工作就业 TKCM tr.pdf 233–234 ----------------
    MucDB("DB-GZ", "工作就业预测", "Công việc, việc làm", GP,
          {"本人": ("日干",), "职门": ("mon:开",), "文职": ("mon:开",), "武职": ("mon:杜",), "上级": ("年干",),
           "上司": ("值符",), "同事": ("月干",), "下级": ("时干",)}, (
              C("L5D-GZ-01", [VUONG("本人"), (V, [("cat_mon", "本人"), ("cat_cach", "本人"), ("cat_than", "本人")], "又得吉门吉格吉神")],
                "表示自身条件好，得天时地利", "表示自身条件好", GP),
              C("L5D-GZ-02", [VUONG("本人"), (V, [("cat_mon", "本人"), ("cat_cach", "本人"), ("cat_than", "本人")], "又得吉门吉格吉神"),
                              ("cung", "生", "职门", "本人")],
                "则求职得官顺利", "则求职得官顺利", GP),
              C("L5D-GZ-03", [("cung", "克", "本人", "职门")],
                "经过努力，也能得到工作或官职", "经过努力，也能得到工作或官职", GP),
              C("L5D-GZ-04", [("khong_co", (V, [VUONG("本人"), (V, [("cat_mon", "本人"), ("cat_cach", "本人"), ("cat_than", "本人")])]),
                               "自身不得天时地利"),
                              ("cung", "克", "职门", "本人")],
                "必然得不到官职或工作", "必然得不到官职或工作", GP,
                "「冲克」 = cửa khắc cung bản thân; chỉ đối xung (không khắc) không tính — ví dụ 7 (TKCM tr.pdf 246) 开门 đối xung "
                "日干 thì tác giả đoán 「冲则调动」 (QUYET_DINH việc khác câu M6)"),
              C("L5D-GZ-05", [TAI_CHUC, VUONG("本人"), (V, [("cat_mon", "本人"), ("cat_cach", "本人"), ("cat_than", "本人")],
                                                         "自身条件好"),
                              NHOM(SINH3("本人", ("上级", "上司", "文职")), "又得年干、值符、开门相生")],
                "必然能晋升", "必然能晋升", GP),
              C("L5D-GZ-06", [TAI_CHUC, ("khong_co", (V, [VUONG("本人"), (V, [("cat_mon", "本人"), ("cat_cach", "本人"),
                                                                   ("cat_than", "本人")])]), "自身条件不好"),
                              ("khong_co", NHOM(SINH3("本人", ("上级", "上司", "文职")), ""), "不得年干、值符、开门相生")],
                "则不能", "反之则不能", GP, "「反之」 = đảo cả hai vế của câu trước (QUYET_DINH việc khác câu M2)"),
              C("L5D-GZ-07", [TAI_CHUC, ("cung", "克", "文职", "本人")], "文官降调", "文官降调", GP, "「用神」 = 本人 (日干, 年命)"),
              C("L5D-GZ-08", [TAI_CHUC, ("cung", "克", "武职", "本人")], "武官降职", "武官降职", GP),
              C("L5D-GZ-09", [TAI_CHUC, ("phan_ngam", ("sao", "mon"))], "主调任", "反吟主调任", GP, "phản ngâm cả bàn (sao hoặc môn)"),
              C("L5D-GZ-10", [TAI_CHUC, ("khong_tru", "本人", "giờ")], "必革职", "空亡必革职", GP,
                "cung của bản thân tuần không theo GIỜ — anh Dũng chốt 17/12/2026 (E-e câu 5 A, ca TKCM-033: tác giả dùng tuần của "
                "giờ cho cung Cấn trống, tr.pdf 246; như chương Xuất hành)"),
              C("L5D-GZ-11", [TAI_CHUC, ("tt", "本人", frozenset({"入墓"}), ("L3D-NM-01", "L3D-NM-03"), "用神入墓")], "不但降罚，还会招来罪戾",
                "入墓不但降罚", GP, "ảnh 「罪戾」; 入墓 không tính 入库 (KNCM tr.pdf 77–78)"),
              C("L5D-GZ-12", [("cung", "克", "上级", "本人")], "上级领导不喜", "上级领导不", GP, "「太岁来克」: 太岁 = 年干"),
              C("L5D-GZ-13", [("cung", "克", "上司", "本人")], "顶头上司不爱", "值符来克", GP),
              C("L5D-GZ-14", [("cung", "克", "同事", "本人")], "同事参劾", "同事参劾", GP),
              C("L5D-GZ-15", [("cung", "克", "下级", "本人")], "下边群众告状", "时干来克", GP),
              C("L5D-GZ-16", [("sao_o", "文职", CAT_TINH, "开门上乘吉星")], "为好人", "如开门上乘吉星为好", GP,
                "吉星 = 天心, 天任, 天禽, 天辅, 天冲 (TKCM tr.pdf 136)"),
              C("L5D-GZ-17", [("sao_o", "文职", HUNG_TINH, "开门上乘凶星")], "凶星为恶人", "凶星为恶人", 234, "凶星 = 天蓬, 天芮, 天柱"),
          ) + tuple(C(f"L5D-GZ-{18 + i}", [("sao_o", "文职", frozenset(s), f"开门临天{s}星")], NHAN_PHAM[s],
                      f"天{s}星{NHAN_PHAM[s]}" if s != "辅" else "临天辅星文雅", 234)
                    for i, s in enumerate("辅任心禽冲英芮柱蓬")),
          "以开门代表文职工作及单位", ("本人", "职门"),
          vai_chon={"本人": (("日干",), ("年命",)), "职门": (("mon:开",), ("mon:杜",), ("mon:生",))},
          cap_nguoc=(("L5D-GZ-16", "L5D-GZ-17", "Chuyển Bàn: 天禽 đi kèm 天芮 nên 开门 ở cung đó vừa có 吉星 (禽) vừa có 凶星 (芮); "
                      "sách không nói bên nào thắng, máy hiện cả hai (phản biện A3, QUYET_DINH việc khác câu M8)"),
                     ("L5D-GZ-21", "L5D-GZ-24", "天禽 忠厚 và 天芮 贪毒 cùng hiện khi hai sao chung cung (phản biện A3, câu M8)")),
          ghi_chu="「用神」 = 本人: 日干 hoặc 年命 (「日干或年命」; vai_chon, mặc định 日干). 「旺相」: cung theo tháng (như 求学). 「吉门吉格吉神」: cả ba ở cung. 「开门或杜门」: cửa theo nghề người hỏi — 职门 = 开门 (văn, mặc định) hoặc 杜门 (võ) (QUYET_DINH việc khác câu M6)."),

    MucDB("DB-TY", "转业或退役", "Chuyển ngành, xuất ngũ", 234, {"官长": ("mon:杜",), "退役": ("日干",)}, (
        C("L5D-TY-01", [("cung", "生", "官长", "退役")], "主工作需要，领导有意留你，不准转业或退役", "不准转业或退", 234),
        C("L5D-TY-02", [("cung", "克", "官长", "退役")], "则准退", "如果杜门克日干，则准退", 234),
        C("L5D-TY-03", [("cung", "比和", "官长", "退役")], "也准退", "比和者，也准退", 234),
        C("L5D-TY-04", [("co_cach", "退役", ("L4D-HC-01", "L4D-HC-05"))], "必退役", "逃走或荧入白者，必退役", 234,
          "青龙逃走 L4D-HC-01, 荧入白 = 荧入太白 L4D-HC-05 (L4 tên khác)"),
        C("L5D-TY-05", [("co_cach", "退役", ("L4D-HC-06", "L4D-HC-02"))], "则不可退", "则不可退", 234,
          "白入荧 = 太白入荧 L4D-HC-06, 虎猖狂 = 白虎猖狂 L4D-HC-02"),
        C("L5D-TY-06", [("co_cach", "退役", ("L4D-HC-04",))], "则可能有官司缠身，欲退不能", "则可能有官司缠身", 234, "蛇夭矫 L4D-HC-04"),
        C("L5D-TY-07", [("co_cach", "退役", ("L4D-HC-07", "L4D-HC-03"))], "则可能被辞职", "则可能被辞职", 234,
          "大格 L4D-HC-07, 雀投江 = 朱雀投江 L4D-HC-03; 「见」: ở cung 日干 (tôi tự chọn, như các câu 「乘」 trước)"),
    ), "可以杜门为官长", ("官长", "退役")),
]
# Mục của các lượt sau, mỗi lượt một mô-đun (gắn điều kiện / vị trí / mục xem mới qua ba danh sách móc nối này)
DK_THEM, VT_THEM, XEM_THEM = [], [], []
from . import l5_duong_ban_muc_4b as _muc_4b   # noqa: E402  (nhập sau khi khung đã định nghĩa; mô-đun 4b không nhập ngược ở đầu tệp)
MUC_DB += _muc_4b.dang_ky(sys.modules[__name__])
from . import l5_duong_ban_muc_4c as _muc_4c   # noqa: E402  (lượt 4c: 行人走失, 失物, 刑事, 官司; dùng điều kiện của 4b nên đăng ký sau)
MUC_DB += _muc_4c.dang_ky(sys.modules[__name__])
from . import l5_duong_ban_muc_4d as _muc_4d   # noqa: E402  (lượt 4d: 体育, 军事, 天时, 地理; dùng điều kiện của 4b, 4c nên đăng ký sau)
MUC_DB += _muc_4d.dang_ky(sys.modules[__name__])
MUC = {m.ma: m for m in MUC_DB}

# Câu mà ghi chú là ghi chú biên tập (đối chiếu ảnh / OCR, chữ sách) → câu tiếng Việt thường cho người xem ("" = không có gì
# cần nói). Ghi chú gốc giữ nguyên trong bảng và xuất ở ghi_chu_ky_thuat (22/12/2026). Thêm ghi chú «OCR» mới mà quên khai ở
# đây thì tests/test_ghi_chu_bien_tap.py trượt.
GHI_CHU_NGUOI_XEM = {
    "L5D-MH-04": "",
    "L5D-DK-07": "Chữ «mộ khố» ở câu này tính cả nhập mộ và nhập khố.",
    "L5D-XS-06": "Câu này áp khi cung dụng thần đang suy (hưu, tù hoặc tử) và có thêm ít nhất một điều: gặp cùng lúc đủ bốn thứ "
                 "xấu (sao, thần, cửa, cách), hoặc nhập mộ, hoặc không vong, hoặc lục nghi bị kích hình.",
    "L5D-XA-13": "",
    "L5D-XA-26": "Kinh nghiệm chép từ sách cổ, sách ghi có thể dùng tham khảo. Câu này áp khi can Nhâm trên thiên bàn nằm ở "
                 "cung có cửa Tử.",
    "L5D-TJ-19": "Câu này xét đội chủ: cung của đội chủ khắc cung có cửa Cảnh thì có lợi cho đội chủ.",
    "L5D-JS-04": "",
    "L5D-TS-04": "",
    "L5D-HS-02": "Gặp cách Canh: can Canh trên thiên bàn nằm trên can năm, tháng, ngày hoặc giờ ở địa bàn.",
    "L5D-DL-03": "Đây là mức giữa: có ít nhất một điều tốt và một điều xấu, chưa đủ cả năm điều tốt hay cả bốn điều xấu; "
                 "phần lớn các bàn rơi vào mức này.",
    "L5D-YZ-07": "",
}
assert len(MUC) == len(MUC_DB), "mã mục trùng"
_MA_CAU = [c.ma for m in MUC_DB for c in m.cau] + [x.ma for m in MUC_DB for x in m.xem] + \
    [n[0] for m in MUC_DB for c in m.cau for n in c.ngoai_le]
assert len(_MA_CAU) == len(set(_MA_CAU)), "mã câu trùng"


LECH_TRANG = {"TKCM": 20, "KNCM": 28}   # trang in = tr.pdf − lệch (như cong_cu/lap_bang_quy_tac_l5_duong_ban.LECH)


def nguon_cua(trang: int, sach: str = "TKCM") -> str:
    return f"{sach} tr.pdf {trang} [in {trang - LECH_TRANG[sach]}]"


def ma_vai(m: MucDB) -> str:
    """Mã dòng quy tắc của câu gán vai của mục (L5D-JB-00…)."""
    return f"L5D-{m.ma[3:]}-00"


# Nguồn của mọi mã L5D- trong mô-đun này (một nguồn với bảng quy tắc: cong_cu/lap_bang_quy_tac_l5_duong_ban.py sinh dòng từ MUC_DB)
NGUON = {"L5D-QU-11": nguon_cua(135), "L5D-QU-12": nguon_cua(136),
         **{ma_vai(m): nguon_cua(m.trang, m.sach) for m in MUC_DB},
         **{c.ma: nguon_cua(c.trang, c.sach or m.sach) for m in MUC_DB for c in m.cau},
         **{n[0]: nguon_cua(c.trang, c.sach or m.sach) for m in MUC_DB for c in m.cau for n in c.ngoai_le},
         **{x.ma: nguon_cua(x.trang, x.sach or m.sach) for m in MUC_DB for x in m.xem}}


# ---- Mục xem ----
def _o_cung(nc, p: int) -> str:
    o = nc.ban[p]
    sao = "、".join("天" + s for s in (o.thien_sao, o.thien_sao_ky) if s)
    can = "".join(c for c in (o.thien_can, o.thien_can_ky) if c) + " / " + "".join(c for c in (o.dia_can, o.dia_can_ky) if c)
    cach = ", ".join(dict.fromkeys(c.ten for c in nc.cach_cuc[p] if c.ten and c.loai in ("cat", "hung", "khac_ung")))
    return f"cung {p}: {o.mon}门, {sao}, thần {o.thien_than}, can thiên / địa {can}" + (f", cách {cach}" if cach else "")


def _xem(nc, m: MucDB, x: XemDB, vai: dict) -> tuple:
    ban, ra = nc.ban, []
    vt = {t: vi_tri_vai(nc, vai, t) for t in x.vai}
    if x.ham == "tuong_cung":
        for t, ds in vt.items():
            ra += [f"{t} ({v.yeu_to}) — " + _o_cung(nc, v.cung) for v in ds] or [f"{t}: không có vị trí"]
    elif x.ham == "co_the":
        for v in vt["病"]:
            if v.cung in CO_THE:
                ngoai, trong = CO_THE[v.cung]
                ra.append(f"天芮 ở cung {v.cung}: ngoài thân {ngoai}; trong thân {trong}")
    elif x.ham == "mon_benh":
        for mon in "死伤惊杜景":
            ps = [p for p in range(1, 10) if p != 5 and ban[p].mon == mon]
            ra.append(f"{mon}门 ở cung {', '.join(map(str, ps))}" + ("; cùng cung 天芮" if any(v.cung in ps for v in vt["病"]) else ""))
    elif x.ham == "can_khon":
        o = ban[2]
        for c, gc in ((o.thien_can, ""), (o.thien_can_ky, " (can Trung 5 đi cùng 天禽)")):
            if c:
                ra.append(f"can thiên bàn ở Khôn {c}{gc}: {'阳干 — 男孩' if c in CAN_DUONG else '阴干 — 女孩'}")
    elif x.ham == "am_duong_tru":
        for v in vt["子"]:
            o = ban[v.cung]
            sao = [s for s in (o.thien_sao, o.thien_sao_ky) if s]
            a, b = o.mon in MON_DUONG_DON, o.mon in MON_DUONG_QUAI
            ra.append(f"can giờ {v.doi_tuong.split(':')[1]} ({'阳' if v.can in CAN_DUONG else '阴'}干) ở cung {v.cung}: sao "
                      + "、".join(f"天{s} ({'阳' if s in SAO_DUONG else '阴'}星)" for s in sao)
                      + f"; {o.mon}门 (theo độn {'阳' if a else '阴'}门, theo quẻ {'阳' if b else '阴'}门); cung {v.cung} "
                      + f"({'阳' if v.cung in (1, 8, 3, 4) else '阴'} theo độn)")
    elif x.ham == "vai_khac":
        ra.append("值符 (产母) ở cung " + ", ".join(str(v.cung) for v in nc.vi_tri("值符"))
                  + "; 六合 (胎儿) ở cung " + ", ".join(str(v.cung) for v in nc.vi_tri("than:合"))
                  + "; 值使 (胎儿) ở cung " + ", ".join(str(v.cung) for v in nc.vi_tri("值使")))
    elif x.ham == "can_doi_khon":
        o = ban[8]
        ra.append("坤宫对冲之宫 = 艮8; can thiên bàn " + "".join(c for c in (o.thien_can, o.thien_can_ky) if c)
                  + " (mốc ngày / giờ của can đó: ứng kỳ L5 khung, dụng thần can:X)")
    elif x.ham == "sinh_khac_nhom":
        doi = {"医": ("病",), "文章": ("院", "主考", "学校"), "试卷": ("院", "主考", "学校"), "年命": ("主考", "监考")}
        for t, ds in vt.items():
            for b in doi[t]:
                for va in ds:
                    for vb in vi_tri_vai(nc, vai, b):
                        r = "同宫" if va.cung == vb.cung else quan_he_hanh(HANH_CUNG[va.cung], HANH_CUNG[vb.cung])
                        ra.append(f"{t} cung {va.cung} với {b} cung {vb.cung}: {r}")
    else:
        for f in XEM_THEM:   # mục xem của mô-đun mục lượt sau
            r = f(nc, m, x, vai, vt)
            if r is not None:
                return tuple(r)
        raise ValueError(x.ham)
    return tuple(ra)


# ---- Luận đoán theo mục ----
def _trang_thai(ds: list) -> str:
    if any(d.dung is False for d in ds):
        return "khong_ap"
    return "ap" if all(d.dung for d in ds) else "khong_xet"


def vai_cua(muc: MucDB, vai_chon: dict | None = None) -> dict:
    vai = dict(muc.vai)
    for ten, yt in (vai_chon or {}).items():
        if ten not in muc.vai_chon:
            raise ChuaHoTro(f"mục {muc.ma}: vai {ten!r} không chọn được (vai chọn được: {', '.join(muc.vai_chon) or 'không có'})")
        yt = tuple(yt) if not isinstance(yt, str) else (yt,)
        if yt not in muc.vai_chon[ten]:
            raise ChuaHoTro(f"mục {muc.ma}: vai {ten} chỉ nhận {muc.vai_chon[ten]}, không nhận {yt}")
        vai[ten] = yt
    for nhom in muc.vai_dong_bo:   # vd 主队 / 客队 của 体育: cùng loại bàn (问事局 时干 / 事发局 日干), không chọn chéo
        if len({muc.vai_chon[t].index(vai[t]) for t in nhom}) > 1:
            raise ChuaHoTro(f"mục {muc.ma}: các vai {', '.join(nhom)} phải chọn cùng phương án "
                            f"({'; '.join(f'{t} = {vai[t]}' for t in nhom)})")
    return vai


def luan_doan_muc(nc: NguCanhDB, ma: str, vai_chon: dict | None = None) -> LuanDoanMucDB:
    if not isinstance(nc, NguCanhDB):   # C6: ngữ cảnh Phi Bàn (hay bàn trần) không vào bộ mục Dương Bàn
        raise ToHopCam("C6", f"Mục dụng thần Dương Bàn chỉ nhận NguCanhDB của bàn Chuyển Bàn, không nhận {type(nc).__name__}")
    if ma not in MUC:
        raise ValueError(f"mã mục Dương Bàn không có: {ma!r} (có: {', '.join(MUC)})")
    m = MUC[ma]
    vai = vai_cua(m, vai_chon)
    truoc = len(nc.canh_bao)
    # bước 4 (3a): năm sinh hai bên — vai 男命 / 女命 chỉ thêm khi đã nhập; câu so hai cung chỉ khi đủ hai bên
    hai = nam_sinh_hai_ben(nc, m.ma)
    vai.update({t: VAI_HAI_BEN[m.ma][t] for t in hai})
    kq = []
    for c in m.cau:
        if c.ma in CAU_HAI_BEN and len(hai) < 2:
            continue
        ds = tuple(danh_gia(nc, d, vai) for d in c.dk)
        nl = []
        for ma_nl, d, loi, _ in c.ngoai_le:
            x = danh_gia(nc, d, vai)
            con = tuple(danh_gia(nc, dd, vai) for dd in d[1]) if d[0] in (H, V) else (x,)
            nl.append((ma_nl, loi, _trang_thai([x]), con))
        kq.append(KetQuaCauDB(c.ma, c.loi, _trang_thai(ds), ds, tuple(nl), nguon_cua(c.trang, c.sach or m.sach), c.ghi_chu))
    xem = tuple(KetQuaXemDB(x.ma, x.ten, _xem(nc, m, x, vai), nguon_cua(x.trang, x.sach or m.sach), x.ghi_chu)
                for x in m.xem if x.ma not in XEM_HAI_BEN or XEM_HAI_BEN[x.ma] in hai)
    vt = {t: vi_tri_vai(nc, vai, t) for t in vai}
    canh = tuple(nc.canh_bao[truoc:])
    if len(hai) == 1:   # chỉ một bên: không suy thay bên kia (quyết bước 4 (3a))
        co = next(iter(hai))
        thieu = TEN_BEN["女命" if co == "男命" else "男命"]
        canh += (f"Mới có năm sinh {TEN_BEN[co]} ({hai[co]}); chưa có năm sinh {thieu} nên chưa so hai bên "
                 f"(TKCM tr.pdf 198 「分别看男、女双方的年命落宫情况」)",)
    return LuanDoanMucDB(m.ma, m.ten, vai, vt, tuple(kq), xem, m.cap_nguoc, canh)


def dung_than_cua(muc: MucDB, vai_chon: dict | None = None) -> tuple:
    """Yếu tố dụng thần (dạng l5_duong_ban_yeu_to.vi_tri) của mục cho L5 khung; bỏ vị trí riêng "@…"."""
    vai = vai_cua(muc, vai_chon)
    return tuple(dict.fromkeys(yt for t in muc.dung_than for yt in vai[t] if not yt.startswith("@")))

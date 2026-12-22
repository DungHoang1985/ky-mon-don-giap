# -*- coding: utf-8 -*-
"""L5 — điều kiện nguyên tử giữa hai cung hoặc trong một cung (KE_HOACH_L5_PHI_BAN.md mục 4).

Mỗi điều kiện trả về DieuKien(tên, đúng/sai/None, bằng chứng, mã quy tắc). None = không xét được (sách chưa có
bảng, thiếu trụ…); câu luận có điều kiện None thì không tính là áp được, cũng không tính là không áp.
- QU-03: "A宫生/克B宫" so ngũ hành hai cung (HANH_CUNG). Câu so hai sao (天芮克天盘之星) so hành hai sao.
- QU-04: 同宫, 冲 (cung đối xung), 冲克 tách 2 điều kiện.
- QU-05: nội/ngoại theo độn; Trung 5 không nội không ngoại.
- QU-06: 得奇 (乙丙丁 ở mọi lớp), 吉门 (开休生), 吉格/凶格 (cách L4 cát/hung ở cung, kèm hiệu lực). Sửa L-2b
  08/11/2026: 吉格 không tính cách cát mà sách nói mất tác dụng (hàm cach_cat_tinh).
- QU-07: trạng thái lấy thẳng từ L3 (vượng suy của chính yếu tố, không vong, nhập mộ, phục/phản ngâm, kích hình).
- QU-13: 伏吟, 返吟 không kèm yếu tố = cả bàn (L3-PP-01/02, L4-HC-23/24).
Điều kiện thêm ở L5b quyển 6 (06/11/2026): hanh_bi_hoa (比和 theo hành yếu tố), cung_suy (cung 休囚), can_hop (thiên
can và địa can một cung hợp nhau, bảng 干合 tr.pdf 20), ngay (ngày dương/âm), cung_tuong_sinh (cung và yếu tố tương
sinh); yếu tố 'huong' (QU-11) ở l5_yeu_to.
Điều kiện thêm ở L5b quyển 7 (06/11/2026): ton_tai (có một vị trí của vai thỏa mọi điều kiện con cùng lúc), mua (mùa
春夏 / 秋冬 theo chi tháng, L3-VS-03), chua_co_nguon (câu cần bảng sách chưa có, luôn không xét được); yếu tố
'tu_duy' (四维长生, QU-14) ở l5_yeu_to.
Điều kiện thêm ở L5b quyển 10 (06/11/2026): mo_cung (cung của A là cung mộ của B, 「落日干墓库之宫」; bảng mộ L3-NM,
can ngoài tam kỳ chưa có bảng → không xét được); yếu tố 'than_don' (QU-02) ở l5_yeu_to.
Mở rộng ở L5b quyển 12 (06/11/2026): mua 「冬」 (「冬月」 = tháng 亥子丑, bảng 4 mùa L3-VS-03); cat_cach / hung_cach nhận
danh sách mã L4 không tính (「乙奇入墓乘凶格」: không tính chính 三奇入墓 L4-HC-20, nếu không điều kiện luôn đúng).
Mở rộng ở L5c quyển 32 lượt 1b (09/11/2026): hung_cach nhận thêm danh sách mã L4 chỉ tính (tham số thứ ba; 「凶格」 do kỳ
tạo ra, ví dụ tr.pdf 194 「系丁加癸凶格」).
Thêm ở L5c quyển 33 lượt 2 (09/11/2026, anh Dũng duyệt): tuong (tướng 阳将 / 阴神 ở cung), tuong_xep (tướng cát / hung, L5-QU-19;
九地 không xét được), du_khi / du_khi_dia (余气 của môn so tháng / so cung, bảng riêng tr.pdf 201, L5-QU-18), cach_ban (cách L4 có
trên bàn, kể cả cách không có cung như 五不遇时, L5-QU-20), tru_la (trụ là can chi / chi cho sẵn), dia_khac_thien (địa khắc thiên ở
sao / can / môn của một cung, 「下克上」).
Yếu tố có nhiều vị trí (can ở nhiều lớp, vai gồm nhiều yếu tố): điều kiện đúng nếu một vị trí (một cặp) thỏa; bằng
chứng ghi vị trí đó.
"""
from dataclasses import dataclass

from .co_so import CAT_MON, HANH_CHI, HANH_CUNG, KHAC, SINH, TAM_KY, doi_xung, xep_tap
from .l3_trang_thai import cung_khong, nhap_mo, vuong_suy
from .l5_yeu_to import vi_tri_nhieu
from .loi import ChuaCoNguon

HL_KY = {"忌奇墓刑迫", "忌迫墓"}  # tên hiệu lực L4 của cửu độn, ngũ giả (l4_cach_cuc.TEN_HIEU_LUC)
PHA_CAT = {"L4-HC-25": "门宫迫制: 「吉门吉宫迫制，则吉事不吉」 tr.pdf 40",
           "L4-HC-20": "三奇入墓: 「凡百事，吉者不吉」 tr.pdf 39–40"}


def cach_cat_tinh(cach_cung) -> tuple[list, list]:
    """Cách cát của một cung được tính là 「吉格」 (L5-QU-06, sửa L-2b 08/11/2026, anh Dũng duyệt; báo cáo
    bao-cao/PHUONG_AN_L2b_2026-11-08.md nhóm 2a). → (cách tính, [(cách không tính, lý do)]).
    Không tính:
    - mọi cách cát khi cung có 门宫迫制 (L4-HC-25) hoặc 三奇入墓 (L4-HC-20);
    - cửu độn, ngũ giả thiếu hiệu lực 「惟忌奇墓刑迫」 / 「忌迫墓」 (tr.pdf 33);
    - 门宫和义 (L4-CC-30) không gặp cát môn: 「遇吉门吉格，万事皆宜」 (tr.pdf 36).
    Vẫn tính cách cát thiếu hiệu lực 「合(得)吉门」 khác (天地奇仪相合, 奇游禄位…): tác giả gọi 「天地合，吉」 ở cung Thương môn
    (ví dụ 12, tr.pdf 257), Kinh môn (ví dụ 4, tr.pdf 249), 「升殿得禄」 ở cung Tử môn (ví dụ 18, tr.pdf 263)."""
    cat = [c for c in cach_cung if c.loai == "cat"]
    pha = [PHA_CAT[c.quy_tac] for c in cach_cung if c.quy_tac in PHA_CAT]
    if pha:
        return [], [(c, "; ".join(dict.fromkeys(pha))) for c in cat]
    tinh, bo = [], []
    for c in cat:
        thieu = [ten for ten, ok in c.hieu_luc if not ok]
        if any(t in HL_KY for t in thieu):
            bo.append((c, "thiếu hiệu lực 「" + "、".join(t for t in thieu if t in HL_KY) + "」 tr.pdf 33"))
        elif c.quy_tac == "L4-CC-30" and thieu:
            bo.append((c, "không gặp cát môn: 「遇吉门吉格，万事皆宜」 tr.pdf 36"))
        else:
            tinh.append(c)
    return tinh, bo


VUONG = frozenset("旺相")
SUY = frozenset("休囚废")  # 「没」: CQ chưa có bảng (QU-07)
NOI = {"阳": {1, 8, 3, 4}, "阴": {9, 2, 7, 6}}  # QU-05, CQ tr.pdf 46, 50, 54, 63
# TAM_KY, CAT_MON: co_so


@dataclass(frozen=True)
class DieuKien:
    ten: str               # mô tả điều kiện (chữ sách hoặc diễn giải ngắn)
    dung: bool | None      # True đủ · False thiếu · None không xét được
    bang_chung: str        # vị trí, hành, mã L3/L4…
    quy_tac: str = ""      # mã quy ước L5-QU / mã L3, L4 làm căn cứ


def quan_he_hanh(a: str, b: str) -> str:
    """Quan hệ của hành a đối với hành b: 生 (a sinh b), 克 (a khắc b), 比 (tỉ hòa), 被生, 被克."""
    if a == b:
        return "比"
    if SINH[a] == b:
        return "生"
    if KHAC[a] == b:
        return "克"
    if SINH[b] == a:
        return "被生"
    return "被克"


def noi_ngoai(cung: int, don: str) -> str | None:
    """'内' / '外' theo độn (QU-05); Trung 5 → None (sách không xếp)."""
    if cung == 5:
        return None
    return "内" if cung in NOI[don] else "外"


# ---------- đánh giá ----------
def _vt(nc, A):
    """A là một yếu tố (chuỗi) hoặc danh sách yếu tố (vai gồm nhiều yếu tố)."""
    if isinstance(A, (list, tuple)):
        # thu đủ yếu tố sinh còn thiếu (DT-CY), không dừng ở yếu tố đầu
        return vi_tri_nhieu(nc, A)
    return nc.vi_tri(A)


def _ten(A):
    return "/".join(A) if isinstance(A, (list, tuple)) else A


def _cap(nc, loai, A, B, kiem, mo_ta, quy_tac="L5-QU-03"):
    va, vb = _vt(nc, A), _vt(nc, B)
    if not va or not vb:
        thieu = _ten(A) if not va else _ten(B)
        return DieuKien(mo_ta, False, f"{thieu} không có trên bàn", quy_tac)
    for a in va:
        for b in vb:
            ok, bc = kiem(a, b)
            if ok:
                return DieuKien(mo_ta, True, bc, quy_tac)
    a, b = va[0], vb[0]
    return DieuKien(mo_ta, False, "không cặp nào thỏa; ví dụ " + kiem(a, b)[1], quy_tac)


def _hanh_cung(rel):
    def kiem(a, b):
        r = quan_he_hanh(HANH_CUNG[a.cung], HANH_CUNG[b.cung])
        return r in rel, f"{a} cung {HANH_CUNG[a.cung]} {r} {b} cung {HANH_CUNG[b.cung]}"
    return kiem


def _hanh_yeu_to(rel):
    def kiem(a, b):
        if a.hanh is None or b.hanh is None:
            return False, f"{a} hoặc {b} không có hành"
        r = quan_he_hanh(a.hanh, b.hanh)
        return r in rel, f"{a} {a.hanh} {r} {b} {b.hanh}"
    return kiem


def _mot(nc, A, kiem, mo_ta, quy_tac):
    """Điều kiện trên một yếu tố: đúng nếu một vị trí thỏa. kiem(v) → (True/False/None, bằng chứng)."""
    va = _vt(nc, A)
    if not va:
        return DieuKien(mo_ta, False, f"{_ten(A)} không có trên bàn", quy_tac)
    none = []
    for v in va:
        ok, bc = kiem(v)
        if ok:
            return DieuKien(mo_ta, True, bc, quy_tac)
        if ok is None:
            none.append(bc)
    if none and len(none) == len(va):
        return DieuKien(mo_ta, None, "; ".join(none), quy_tac)
    return DieuKien(mo_ta, False, "không vị trí nào thỏa: " + ", ".join(str(v) for v in va), quy_tac)


def _vs(nc, v):
    if not nc.thang:
        return None, "thiếu trụ tháng"
    try:
        ten, ma = vuong_suy(v.doi_tuong, nc.thang[-1], nc.tham_so)
    except ChuaCoNguon as e:
        return None, str(e)
    return ten, ma


# ---- L5c quyển 33 (武侯玄机赋中篇, tr.pdf 195–201; anh Dũng duyệt 09/11/2026, ô tích) ----
TEN_TUONG = dict(zip("符蛇阴合白元地天", ("值符", "腾蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天")))
# L5-QU-19: tướng cát / hung cho 翻变 (sách không có bảng; xếp theo chữ sách, 九地 không xếp → không xét được)
TUONG_CAT = frozenset("符阴合天")   # 值符 「贵神」 tr.pdf 198; 太阴 「吉神」 tr.pdf 248, 262; 「喜六合」, 「九天…战必胜」 tr.pdf 200
TUONG_HUNG = frozenset("白蛇元")    # 「白虎凶神」 tr.pdf 255; 「腾蛇白虎加之…有疾」 tr.pdf 207; 玄武 「贼势猖狂」 tr.pdf 199
# L5-QU-18 余气 (tr.pdf 201 [in 186]): 5 mùa, tháng 辰戌丑未 là Thổ; 「当时者为旺，我生者为相，我克者为休，克我者为囚，生我者为废」
MUA_5 = HANH_CHI  # = hành của chi tháng (co_so)


def du_khi_hanh(h: str, m: str) -> str:
    """余气 của hành h (môn) so với hành m 'đương thời' (mùa, hoặc hành cung cho 「居旺地」): 旺 相 休 囚 废 (L5-QU-18)."""
    if h == m:
        return "旺"
    if SINH[h] == m:
        return "相"
    if KHAC[h] == m:
        return "休"
    if KHAC[m] == h:
        return "囚"
    return "废"


def _tuong(nc, cung, lop):
    """(chữ tướng hoặc None, bằng chứng) của 阳将 (lop '阳', V31) hoặc 阴神 (lop '阴', L5-QU-17) ở cung."""
    from .l5_yeu_to import am_than, duong_tuong
    bang = duong_tuong(nc.ban, nc.tham_so) if lop == "阳" else am_than(nc.ban, nc.tham_so)
    t = bang.get(cung)
    ten = "阳将" if lop == "阳" else "阴神"
    return (t[0], f"cung {cung}: {ten} {TEN_TUONG[t[0]]}") if t else (None, f"cung {cung}: không có {ten}")


def _l3_co(nc, v, ten_tt, doi_tuong=True):
    return [t for t in nc.l3[v.cung] if t.ten == ten_tt and (not doi_tuong or t.doi_tuong == v.doi_tuong)]


def danh_gia(nc, dk, vai: dict) -> DieuKien:
    """Đánh giá một điều kiện viết dạng tuple (loại, đối số…). Tên vai trong đối số được thay bằng yếu tố."""
    loai, *ar = dk
    R = lambda x: vai.get(x, x) if isinstance(x, str) else x  # noqa: E731
    if loai == "hoac":
        con = [danh_gia(nc, d, vai) for d in ar[0]]
        mo_ta = " hoặc ".join(c.ten for c in con)
        if any(c.dung for c in con):
            c = next(c for c in con if c.dung)
            return DieuKien(mo_ta, True, c.bang_chung, c.quy_tac)
        if all(c.dung is False for c in con):
            return DieuKien(mo_ta, False, " · ".join(c.bang_chung for c in con), con[0].quy_tac)
        return DieuKien(mo_ta, None, " · ".join(c.bang_chung for c in con if c.dung is None), con[0].quy_tac)
    if loai == "khong_co":
        c = danh_gia(nc, ar[0], vai)
        return DieuKien(f"không ({c.ten})", None if c.dung is None else not c.dung, c.bang_chung, c.quy_tac)
    if loai == "boi_canh":
        return DieuKien(f"việc: {ar[0]}", ar[0] in nc.su_viec, "người dùng cho biết" if ar[0] in nc.su_viec
                        else "người dùng không chọn", "L5-QU-12")
    if loai == "chua_ho_tro":
        return DieuKien(ar[0], None, "ChuaHoTro: " + ar[0], "L5-QU-12")
    if loai == "chua_co_nguon":  # câu cần bảng sách chưa có (vd 「死绝之气」): luôn không xét được
        return DieuKien(ar[0], None, "ChuaCoNguon: " + ar[0], "L5-QU-07")
    if loai == "ton_tai":  # có một vị trí của vai thỏa mọi điều kiện con cùng lúc (「有吉门吉格来生日干之宫者」)
        ten, con = ar[0], ar[1]
        va = _vt(nc, R(ten))
        if not va:
            return DieuKien(f"có {ten}", False, f"{_ten(R(ten))} không có trên bàn", "L5-QU-03")
        ds = []
        for v in va:
            cs = [danh_gia(nc, d, {**vai, ten: f"cung:{v.cung}"}) for d in con]
            mo_ta = f"có {ten} mà " + " và ".join(c.ten for c in cs)
            if all(c.dung is True for c in cs):
                return DieuKien(mo_ta, True, f"cung {v.cung}: " + " · ".join(c.bang_chung for c in cs), "L5-QU-03")
            ds.append((v, cs))
        bc = " | ".join(f"cung {v.cung}: " + " · ".join(c.bang_chung for c in cs) for v, cs in ds)
        het_sai = all(any(c.dung is False for c in cs) for _, cs in ds)
        return DieuKien(mo_ta, False if het_sai else None, bc, "L5-QU-03")
    if loai == "mua":  # mùa theo chi tháng (bảng 4 mùa L3-VS-03): 春夏 / 秋冬
        if not nc.thang:
            return DieuKien(f"mùa {ar[0]}", None, "thiếu trụ tháng", "L3-VS-03")
        from .l3_trang_thai import MUA
        h = MUA[nc.thang[-1]]
        tap = {"春夏": {"木", "火"}, "秋冬": {"金", "水"}, "冬": {"水"}}[ar[0]]  # 「冬月」 (L5b quyển 12) = 亥子丑
        return DieuKien(f"mùa {ar[0]}", h in tap, f"tháng {nc.thang}: mùa {h}", "L3-VS-03")
    if loai == "mo_cung":  # cung của A là cung mộ của B (「若二神落日干墓库之宫」, L5b quyển 10)
        va, vb = _vt(nc, R(ar[0])), _vt(nc, R(ar[1]))
        mo_ta = f"{ar[0]} 落 {ar[1]} 墓库之宫"
        if not va or not vb:
            return DieuKien(mo_ta, False, f"{_ten(R(ar[0])) if not va else _ten(R(ar[1]))} không có trên bàn", "L5-QU-07")
        none = []
        for a in va:
            for b in vb:
                try:
                    ok = nhap_mo(b.doi_tuong, a.cung, nc.tham_so)
                except ChuaCoNguon as e:
                    none.append(f"{b}: {e}")
                    continue
                if ok:
                    return DieuKien(mo_ta, True, f"{a}: cung {a.cung} là mộ của {b.doi_tuong} (L3-NM)", "L5-QU-07")
        if none:
            return DieuKien(mo_ta, None, "; ".join(dict.fromkeys(none)), "L5-QU-07")
        return DieuKien(mo_ta, False, f"{', '.join(map(str, va))}: không phải cung mộ của "
                        f"{', '.join(sorted({b.doi_tuong for b in vb}))} (L3-NM)", "L5-QU-07")
    if loai in ("sinh", "khac", "bi_hoa", "tuong_sinh", "bi_khac"):
        rel = {"sinh": {"生"}, "khac": {"克"}, "bi_hoa": {"比"}, "tuong_sinh": {"生", "被生"}, "bi_khac": {"被克"}}[loai]
        A, B = R(ar[0]), R(ar[1])
        mo_ta = f"{ar[0]}宫 {'/'.join(xep_tap(rel))} {ar[1]}宫"
        return _cap(nc, loai, A, B, _hanh_cung(rel), mo_ta)
    if loai in ("hanh_sinh", "hanh_khac", "hanh_bi_hoa"):
        rel = {"hanh_sinh": {"生"}, "hanh_khac": {"克"}, "hanh_bi_hoa": {"比"}}[loai]
        return _cap(nc, loai, R(ar[0]), R(ar[1]), _hanh_yeu_to(rel), f"{ar[0]} {'/'.join(xep_tap(rel))} {ar[1]} (hành yếu tố)")
    if loai == "dong_cung":
        return _cap(nc, loai, R(ar[0]), R(ar[1]), lambda a, b: (a.cung == b.cung, f"{a} · {b}"),
                    f"{ar[0]} 同宫 {ar[1]}", "L5-QU-04")
    if loai == "xung":
        return _cap(nc, loai, R(ar[0]), R(ar[1]), lambda a, b: (doi_xung(a.cung) == b.cung, f"{a} 冲 {b}"),
                    f"{ar[0]} 冲 {ar[1]}", "L5-QU-04")
    A = R(ar[0]) if ar else None
    n = ar[0] if ar else ""
    don = nc.ban.cuc.don
    if loai in ("noi", "ngoai"):
        muc = "内" if loai == "noi" else "外"
        return _mot(nc, A, lambda v: (noi_ngoai(v.cung, don) == muc,
                                      f"{v}: {noi_ngoai(v.cung, don) or 'Trung 5 không nội không ngoại'} ({don}遁)"),
                    f"{n} {muc}", "L5-QU-05")
    if loai in ("vuong", "suy"):
        tap = VUONG if loai == "vuong" else (set(ar[1]) if len(ar) > 1 else SUY)

        def kiem(v):
            ten, ma = _vs(nc, v)
            return (None, f"{v}: {ma}") if ten is None else (ten in tap, f"{v} {ten} ({ma}, tháng {nc.thang})")
        return _mot(nc, A, kiem, f"{n} {'旺相' if loai == 'vuong' else ''.join(sorted(tap))}", "L5-QU-07")
    if loai == "cung_vuong":
        def kiem(v):
            ten, ma = _vs(nc, type(v)(v.cung, "cung", f"cung:{v.cung}", v.yeu_to))
            return (None, ma) if ten is None else (ten in VUONG, f"cung {v.cung} {ten} ({ma})")
        return _mot(nc, A, kiem, f"{n} cung 旺相", "L5-QU-07")
    if loai == "cung_suy":
        tap = set(ar[1]) if len(ar) > 1 else {"休", "囚"}

        def kiem(v):
            ten, ma = _vs(nc, type(v)(v.cung, "cung", f"cung:{v.cung}", v.yeu_to))
            return (None, ma) if ten is None else (ten in tap, f"cung {v.cung} {ten} ({ma})")
        return _mot(nc, A, kiem, f"{n} cung {''.join(sorted(tap))}", "L5-QU-07")
    if loai == "cung_tuong_sinh":
        def kiem(v):
            if v.hanh is None:
                return None, f"{v} không có hành"
            r = quan_he_hanh(HANH_CUNG[v.cung], v.hanh)
            return r in ("生", "被生"), f"cung {v.cung} {HANH_CUNG[v.cung]} {r} {v} {v.hanh}"
        return _mot(nc, A, kiem, f"{n} 与宫相生", "L5-QU-03")
    if loai == "can_hop":
        from .l5_ung_ky import HOP

        def kiem(v):
            o = nc.ban[v.cung]
            ok = HOP.get(o.thien_can) == o.dia_can
            return ok, f"cung {v.cung}: thiên {o.thien_can} · địa {o.dia_can}{' 合' if ok else ' không hợp'}"
        return _mot(nc, A, kiem, f"{n} 天地二盘之干相合", "L5-UK-07")
    if loai == "ngay":
        if not nc.ngay:
            return DieuKien(f"{ar[0]}日", None, "thiếu trụ ngày", "L5-QU-08")
        duong = "甲丙戊庚壬".find(nc.ngay[0]) >= 0
        return DieuKien(f"{ar[0]}日", duong == (ar[0] == "阳"), f"ngày {nc.ngay}: {'dương' if duong else 'âm'}",
                        "L5-QU-08")
    if loai == "khong":
        def kiem(v):
            tru = [t for t, cc in (("giờ", nc.gio), ("ngày", nc.ngay)) if cc and v.cung in cung_khong(cc)]
            return bool(tru), f"{v}: " + (f"空 theo trụ {', '.join(tru)} (L3-TK-02)" if tru else "không 空")
        return _mot(nc, A, kiem, f"{n} 空亡", "L5-QU-07")
    if loai == "mo":
        def kiem(v):
            try:
                ok = nhap_mo(v.doi_tuong, v.cung, nc.tham_so)
            except ChuaCoNguon as e:
                return None, f"{v}: {e}"
            return ok, f"{v}: {'入墓' if ok else 'không nhập mộ'} (L3-NM)"
        return _mot(nc, A, kiem, f"{n} 入墓", "L5-QU-07")
    if loai in ("phan_ngam", "phuc_ngam"):
        ten_tt = "返吟" if loai == "phan_ngam" else "伏吟"
        if A is None:  # QU-13: cả bàn
            ok = any(t.doi_tuong == "ban" and t.ten == ten_tt for t in nc.l3.toan_ban)
            return DieuKien(f"{ten_tt} (cả bàn)", ok, f"L3 toàn bàn: {'có' if ok else 'không'} {ten_tt}", "L5-QU-13")

        def kiem(v):
            if v.doi_tuong.split(":")[0] not in ("sao", "mon", "than"):
                return None, f"{v}: L3 chỉ xét {ten_tt} của sao, môn, thần"
            ok = bool(_l3_co(nc, v, ten_tt))
            return ok, f"{v}: {'có' if ok else 'không'} {ten_tt} (L3-PP)"
        return _mot(nc, A, kiem, f"{n} {ten_tt}", "L5-QU-07")
    if loai == "dac_ky":
        def kiem(v):
            k = [(l, c) for l, c in _ba_lop(nc, v.cung) if c in TAM_KY]
            return bool(k), f"cung {v.cung}: " + (", ".join(f"{c}({l})" for l, c in k) if k else "không có tam kỳ")
        return _mot(nc, A, kiem, f"{n} 得奇", "L5-QU-06")
    if loai == "cat_mon":
        return _mot(nc, A, lambda v: (nc.ban[v.cung].mon in CAT_MON, f"cung {v.cung} môn {nc.ban[v.cung].mon}"),
                    f"{n} 吉门", "L5-QU-06")
    if loai in ("than_xep", "sao_xep", "hung_mon"):  # SD-1 (L5-SD-01…05): thần / sao / cửa xếp tốt xấu theo CQ
        from .bang_tot_xau import MA_DONG, xep
        lo = {"than_xep": "than", "sao_xep": "sao", "hung_mon": "mon"}[loai]
        muon = "hung" if loai == "hung_mon" else ar[1]
        ten = {"than_xep": {"cat": "吉神", "hung": "凶神"}, "sao_xep": {"cat": "吉星", "hung": "凶星"},
               "hung_mon": {"hung": "凶门"}}[loai][muon]

        def kiem(v):
            o = nc.ban[v.cung]
            chu = {"than": o.thien_than, "sao": o.thien_sao, "mon": o.mon}[lo]
            x = xep("PB", lo, chu)
            if x is None:
                return None, f"cung {v.cung}: {lo} {chu or '—'} sách không xếp tốt / xấu ({MA_DONG[('PB', lo)]})"
            return x == muon, f"cung {v.cung}: {lo} {chu} {x} ({MA_DONG[('PB', lo)]})"
        return _mot(nc, A, kiem, f"{n} {ten}", "L5-SD-05")
    if loai in ("cat_cach", "hung_cach"):
        lc = "cat" if loai == "cat_cach" else "hung"
        tru_ma = set(ar[1]) if len(ar) > 1 else set()  # mã L4 không tính (L5b quyển 12: 「入墓乘凶格」 không tính chính cách 入墓)
        chi_ma = set(ar[2]) if len(ar) > 2 else None  # mã L4 chỉ tính (L5c quyển 32: 凶格 do kỳ tạo ra)

        def kiem(v):
            if lc == "cat":
                cs, bo = cach_cat_tinh(nc.l4[v.cung])
                cs = [c for c in cs if c.quy_tac not in tru_ma]
            else:
                cs, bo = [c for c in nc.l4[v.cung] if c.loai == lc and c.quy_tac not in tru_ma
                          and (chi_ma is None or c.quy_tac in chi_ma)], []
            return bool(cs), f"cung {v.cung}: " + (", ".join(
                f"{c.ten}({c.quy_tac}{'' if c.du_hieu_luc else ', hiệu lực thiếu'})" for c in cs) or "không có") + (
                "; không tính: " + ", ".join(f"{c.ten} ({ly_do})" for c, ly_do in bo) if bo else "")
        return _mot(nc, A, kiem, f"{n} {'吉格' if lc == 'cat' else '凶格'}" + (f" (không tính {', '.join(sorted(tru_ma))})"
                                                                              if tru_ma else "")
                    + (f" (chỉ tính {', '.join(sorted(chi_ma))})" if chi_ma is not None else ""), "L5-QU-06")
    if loai == "ky_mon_cat_cach":
        return danh_gia(nc, ("va", [("dac_ky", ar[0]), ("cat_mon", ar[0]), ("cat_cach", ar[0])]), vai)
    if loai == "va":  # gộp điều kiện cùng một vị trí không cần; dùng cho 奇门吉格
        con = [danh_gia(nc, d, vai) for d in ar[0]]
        mo_ta = " và ".join(c.ten for c in con)
        dung = False if any(c.dung is False for c in con) else (None if any(c.dung is None for c in con) else True)
        return DieuKien(mo_ta, dung, " · ".join(c.bang_chung for c in con), "L5-QU-06")
    if loai == "tuong":  # ("tuong", A, '阳'|'阴', tập chữ tướng): tướng 阳将 / 阴神 ở cung của A (L5c quyển 33)
        lop, tap = ar[1], ar[2]

        def kiem(v):
            t, bc = _tuong(nc, v.cung, lop)
            return (t in tap if t else False), bc
        return _mot(nc, A, kiem, f"{n} {'阳将' if lop == '阳' else '阴神'} ∈ {''.join(TEN_TUONG[t] for t in sorted(tap))}",
                    "L5-QU-20" if lop == "阳" else "L5-QU-17")
    if loai == "tuong_xep":  # ("tuong_xep", A, '阳'|'阴', 'cat'|'hung'): L5-QU-19; 九地 → không xét được
        lop, xep = ar[1], ar[2]
        tap = TUONG_CAT if xep == "cat" else TUONG_HUNG

        def kiem(v):
            t, bc = _tuong(nc, v.cung, lop)
            if t == "地":
                return None, bc + " — 九地: sách không xếp cát / hung (L5-QU-19)"
            return (t in tap if t else False), bc + (f" ({'cát' if t in TUONG_CAT else 'hung'}, L5-QU-19)" if t else "")
        return _mot(nc, A, kiem, f"{n} {'阳将' if lop == '阳' else '阴神'} {'吉' if xep == 'cat' else '凶'}", "L5-QU-19")
    if loai in ("du_khi", "du_khi_dia"):  # 余气 của môn ở cung của A so tháng (「时」) hoặc so hành cung (「地」), L5-QU-18
        tap = ar[1]

        def kiem(v):
            from .co_so import HANH_MON
            mon = nc.ban[v.cung].mon
            if mon not in "休生伤杜景死惊开":
                return None, f"cung {v.cung}: môn {mon} không thuộc 8 môn"
            if loai == "du_khi":
                if not nc.thang:
                    return None, "thiếu trụ tháng"
                m, nguon = MUA_5[nc.thang[-1]], f"tháng {nc.thang} ({MUA_5[nc.thang[-1]]})"
            else:
                m, nguon = HANH_CUNG[v.cung], f"cung {v.cung} ({HANH_CUNG[v.cung]})"
            k = du_khi_hanh(HANH_MON[mon], m)
            return k in tap, f"cung {v.cung}: {mon}门 ({HANH_MON[mon]}) 余气 {k} theo {nguon}"
        return _mot(nc, A, kiem, f"{n} 门余气 {''.join(xep_tap(tap))} ({'时' if loai == 'du_khi' else '地'})", "L5-QU-18")
    if loai == "cach_ban":  # ("cach_ban", MÃ L4): cách có trên bàn, ở một cung hoặc cả bàn (五不遇时 L4-HC-18 không có cung)
        cs = [c for c in nc.l4.tat_ca() if c.quy_tac == ar[0]]
        return DieuKien(f"có {ar[0]} trên bàn", bool(cs), ", ".join(
            f"{c.ten} " + (f"cung {c.cung}" if c.cung is not None else "cả bàn") + ("" if c.du_hieu_luc else " (hiệu lực thiếu)")
            for c in cs) or f"không có {ar[0]}", "L5-QU-20")
    if loai == "tru_la":  # ("tru_la", '日'|'时'…, tập can chi hoặc chi): trụ là can chi đó (vd 「又值日时入墓。如乙未…」)
        cc = nc.tru(ar[0])
        if not cc:
            return DieuKien(f"{ar[0]} ∈ {'/'.join(sorted(ar[1]))}", None, f"thiếu trụ {ar[0]}", "L5-QU-08")
        ok = cc in ar[1] or cc[1] in ar[1]
        return DieuKien(f"{ar[0]} ∈ {'/'.join(sorted(ar[1]))}", ok, f"trụ {ar[0]} {cc}", "L5-QU-08")
    if loai == "dia_khac_thien":  # ("dia_khac_thien", A, n): ở cung của A, địa khắc thiên ở ≥ n lớp (sao, can, môn)
        so = ar[1]

        def kiem(v):
            from .co_so import HANH_CAN, HANH_MON, HANH_SAO
            o = nc.ban[v.cung]
            lop = []
            for ten, d, t, bang in (("星", o.sao_goc, o.thien_sao, HANH_SAO), ("仪", o.dia_can, o.thien_can, HANH_CAN),
                                    ("门", o.mon_goc, o.mon, HANH_MON)):
                hd, ht = bang.get(d), bang.get(t)
                if hd and ht and KHAC[hd] == ht:
                    lop.append(f"{ten} 地{d}({hd}) 克 天{t}({ht})")
            return len(lop) >= so, f"cung {v.cung}: " + ("; ".join(lop) or "không lớp nào địa khắc thiên")
        return _mot(nc, A, kiem, f"{n} 下克上 ≥ {so} lớp (星/仪/门)", "L5-QU-03")
    if loai in ("mon", "than", "cung", "sao_o", "dia_can"):
        tap = ar[1]

        def kiem(v):
            o = nc.ban[v.cung]
            gt = {"mon": o.mon, "than": o.thien_than, "cung": v.cung, "sao_o": o.thien_sao, "dia_can": o.dia_can}[loai]
            return gt in tap, f"cung {v.cung}: {loai} {gt}"
        return _mot(nc, A, kiem, f"{n} {loai} ∈ {''.join(map(str, xep_tap(tap)))}", "L5-QU-02")
    if loai == "la":  # yếu tố chính là (vd Trực Phù là 天冲)
        return _mot(nc, A, lambda v: (v.doi_tuong in ar[1], f"{v}"), f"{n} là {'/'.join(xep_tap(ar[1]))}", "L5-QU-02")
    if loai in ("cung_khac", "khac_cung"):
        def kiem(v):
            if v.hanh is None:
                return None, f"{v} không có hành"
            r = quan_he_hanh(HANH_CUNG[v.cung], v.hanh)
            ok = r == ("克" if loai == "cung_khac" else "被克")
            return ok, f"cung {v.cung} {HANH_CUNG[v.cung]} {r} {v} {v.hanh}"
        return _mot(nc, A, kiem, f"{n} {'受宫克' if loai == 'cung_khac' else '克宫'}", "L5-QU-03")
    if loai == "kich_hinh":
        return _mot(nc, A, lambda v: (any(t.ten == "击刑" for t in nc.l3[v.cung]), f"cung {v.cung}"), f"{n} 击刑",
                    "L5-QU-07")
    if loai == "buc":
        return _mot(nc, A, lambda v: (bool(_l3_co(nc, v, "迫")), f"{v}: {'迫' if _l3_co(nc, v, '迫') else 'không 迫'}"),
                    f"{n} 门迫", "L5-QU-07")
    if loai == "co_cach":
        ma = ar[1]

        def kiem(v):
            cs = [c for c in nc.l4[v.cung] if c.quy_tac == ma]
            return bool(cs), f"cung {v.cung}: " + (", ".join(f"{c.ten} {c.doi_tuong}" for c in cs) or f"không {ma}")
        return _mot(nc, A, kiem, f"{n} có {ma}", "L5-QU-06")
    if loai == "gia":  # 'X加Y' (L4-QU-01): can trên X (thiên, ám) trên địa can Y
        X, Y = R(ar[0]), R(ar[1])
        cx, cy = _can_cua(nc, X), _can_cua(nc, Y)
        for p in range(1, 10):
            o = nc.ban[p]
            if o.dia_can != cy:
                continue
            for l, c in _ba_lop(nc, p)[:2]:
                if c == cx:
                    return DieuKien(f"{ar[0]}加{ar[1]}", True, f"cung {p}: {c}({l}) 加 地{cy}", "L4-QU-01")
        return DieuKien(f"{ar[0]}加{ar[1]}", False, f"không cung nào có {cx} (thiên/ám) trên địa {cy}", "L4-QU-01")
    if loai == "co":  # yếu tố có trên bàn (vd cách L4 có ở một cung)
        va = _vt(nc, A)
        return DieuKien(f"có {n}", bool(va), ", ".join(f"cung {v.cung} {v.ghi_chu}" for v in va) or f"không có {n}",
                        "L5-QU-06")
    if loai == "thien_can":
        tap = ar[1]
        return _mot(nc, A, lambda v: (nc.ban[v.cung].thien_can in tap, f"cung {v.cung}: thiên can {nc.ban[v.cung].thien_can}"),
                    f"{n} thiên can ∈ {''.join(xep_tap(tap))}", "L5-QU-01")
    if loai == "thoi_can_mo":
        ok = any(t.quy_tac == "L3-NM-02" for t in nc.l3.toan_ban)
        return DieuKien("时干入墓", ok, f"giờ {nc.gio}: {'có' if ok else 'không'} L3-NM-02", "L3-NM-02")
    if loai in ("canh_cach_thanh", "canh_cach_bat"):
        from .l5_ung_ky import canh_cach
        if not nc.ngay:
            return DieuKien("庚格", None, "thiếu trụ ngày", "L5-UK-01")
        cg = canh_cach(nc.ban, nc.ngay, nc.tham_so)
        bc = f"can {cg.can} (cung {cg.cung}); " + ("; ".join(cg.bat_cach) or "thành cách") + "; " + "; ".join(cg.co)
        bat = bool(cg.bat_cach)
        return DieuKien("庚格 thành cách" if loai == "canh_cach_thanh" else "不格", bat if loai == "canh_cach_bat"
                        else not bat, bc, "L5-UK-01")
    raise KeyError(f"loại điều kiện không rõ: {loai}")


def _ba_lop(nc, p):
    from .l4_cach_cuc import doi_giap
    o = nc.ban[p]
    return [("thiên", o.thien_can), ("ám", doi_giap(o.am_can, nc.gio, nc.tham_so)), ("địa", o.dia_can)]


def _can_cua(nc, X):
    """Can của yếu tố can ('can:庚', 'tru:日', 'nguoi:日干')."""
    from .l4_cach_cuc import doi_giap
    from .l5_yeu_to import can_nguoi
    if X.startswith("can:"):
        return X[4:].split("@")[0]
    if X.startswith("tru:"):
        cc = nc.tru(X[4:].split("@")[0])
        if not cc:
            raise ChuaCoNguon(f"{X}: chưa có trụ")
        return doi_giap(cc[0], cc, nc.tham_so)
    if X.startswith("nguoi:"):
        return can_nguoi(nc, X[6:].split("@")[0])[0]
    raise KeyError(X)

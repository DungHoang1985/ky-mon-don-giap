# -*- coding: utf-8 -*-
"""L5 — ứng kỳ (thời điểm ứng nghiệm) theo Kỳ Môn Chỉ Quy (CQ).

Quy tắc: quy-tac/quy_tac_L5.csv nhóm L5-UK; kế hoạch KE_HOACH_L5_PHI_BAN.md mục 2d, 3d (anh Dũng duyệt 05/11/2026).
Máy liệt kê MỌI mốc, mỗi mốc kèm phương pháp và nguồn; không chọn thay người dùng.
- UK-01 庚格 (tr.pdf 54): ngày dương lấy can địa bàn dưới thiên 庚, ngày âm lấy can thiên bàn trên địa 庚.
  「不格」: 乙庚 hợp, 庚 lâm không; 庚 nhập mộ: CQ chưa có bảng mộ của 庚 (L3) → ghi chú, không xét.
  庚加乙 vẫn ra mốc, gắn cờ (anh Dũng duyệt 05/11/2026): sách nói không thành cách; tác giả vd 22 vẫn dùng.
- UK-02 can ở cung Trực Sử: (a) địa can (Lưu Kim Lượng tóm tắt, tr.pdf 246); (b) thiên can (tác giả vd 21).
- UK-03 chi giờ = Trực Sử (QU-08). UK-04 can ở cung của dụng thần (thiên, địa). UK-05 can → nghi tuần Giáp.
- UK-06 can → lộc (日禄方 tr.pdf 20). UK-07 can hợp (干支合化 tr.pdf 20). Can + chi cùng âm dương → can chi.
- UK-08 luật riêng của mục (đợt L5a: 占贼来去 「总以六庚之地盘年、月、日、时，为去来之期」 tr.pdf 46; L5b quyển 7:
  占出外预定归期 「看出门之日系何干，即看四维是何干长生之日，以本宫地盘之干即回家之日」 tr.pdf 54 — chỉ tầng ngày;
  「出门之日」 = ngày lập bàn, tôi tự chọn); L5b quyển 9: 占病愈 「克天芮落宫之干支者为愈期。如甲乙木克戊己土之类」
  tr.pdf 60 — can thiên, địa ở cung 天芮 → hai can của hành khắc nó, mọi tầng (chỉ can; 「支」 sách không nói chi nào);
  占病 (L5a) 「以天芮废、没之日为愈期」 tr.pdf 59 — chi ngày mà 天芮 ở 废 theo bảng vượng suy sao (V27), tầng ngày; 没
  chưa có bảng. L5b quyển 10: 占囚禁 「甲午辛落宫下临地盘壬、癸者，为误入天牢，待冲破之日必出」 tr.pdf 64 — cung giam (辛
  thiên / ám trên địa 壬 / 癸) → chi của cung đối xung (chi xung chi cung giam; QU-04, L0-LP-06), tầng ngày; 占领批文迟速
  chú ② 「又看六丁在何处，即以本日干支定其日期」 tr.pdf 65 — chi của cung có 丁 (L0-LP-06), tầng ngày, đếm từ ngày lập bàn.
  Trung 5 không có chi → không lập mốc. Hai cách đọc này anh Dũng duyệt 06/11/2026. L5b quyển 13 (tr.pdf 73): 占走失骡马驴疋车船
  「再看景门所乘之干，为得信之日」, 占走失牛羊 「再看朱雀所带之干是何干，即何日有信」 — thiên can ở cung 景门 / 朱雀, tầng ngày.
- UK-09 đoán số theo số cung (tr.pdf 72).
Cách tính: lần gặp kế tiếp trên vòng 60 (bước ≥ 1) ở từng tầng giờ, ngày, tháng, năm, tính từ trụ lúc lập bàn; giờ
trong một ngày tìm được thì lấy giờ đầu tiên của ngày đó (gio_trong_ngay).
"""
from dataclasses import dataclass

from .co_so import CAN, CHI, CHI_CUNG, CHI_TUAN_THU, HANH_CAN, HOP_CAN, KHAC, LUC_THAP, doi_xung
from .l3_trang_thai import cung_khong

NGUON = {
    "L5-UK-01": "CQ tr.pdf 54 [in 39]",
    "L5-UK-02": "CQ tr.pdf 246 [in 231] (Lưu Kim Lượng); vd 21 tr.pdf 266 [in 251]",
    "L5-UK-03": "CQ tr.pdf 26 [in 11]",
    "L5-UK-04": "CQ vd 13 tr.pdf 258 [in 243] (lớp tác giả)",
    "L5-UK-05": "CQ vd 12 tr.pdf 257 [in 242] (lớp tác giả)",
    "L5-UK-06": "CQ tr.pdf 20 [in 5] 日禄方",
    "L5-UK-07": "CQ tr.pdf 20 [in 5] 干支合化; vd 14 tr.pdf 259 [in 244]",
    "L5-UK-08": "CQ tr.pdf 46 [in 31]",
    "L5-UK-09": "CQ tr.pdf 72 [in 57]",
}
LOC = dict(zip("甲乙丙丁戊己庚辛壬癸", "寅卯巳午巳午申酉亥子"))  # 日禄方, tr.pdf 20
HOP = HOP_CAN  # 干合 (co_so)
GIAP_CUA_NGHI = {n: "甲" + z for n, z in CHI_TUAN_THU.items()}  # nghi -> trụ Giáp của tuần (戊 -> 甲子 …)
CAN_DUONG = set("甲丙戊庚壬")
GIO_TY = {**dict.fromkeys("甲己", "甲"), **dict.fromkeys("乙庚", "丙"), **dict.fromkeys("丙辛", "戊"),
          **dict.fromkeys("丁壬", "庚"), **dict.fromkeys("戊癸", "壬")}  # 五鼠遁: can giờ Tý theo can ngày


@dataclass(frozen=True)
class MocUngKy:
    ma: str             # mã quy tắc L5-UK-…
    phuong_phap: str    # mô tả cách lấy mốc
    moc: str            # can, chi hoặc can chi
    tang: str           # 'giờ', 'ngày', 'tháng', 'năm'
    lan_ke_tiep: str    # can chi của lần gặp kế tiếp
    so_buoc: int        # số giờ/ngày/tháng/năm từ trụ lúc lập bàn
    co: tuple = ()      # cờ cảnh báo
    nguon_rieng: str = ""  # nguồn riêng của mốc (UK-08 mỗi mục một trang); rỗng = NGUON[ma]

    @property
    def nguon(self) -> str:
        return self.nguon_rieng or NGUON[self.ma]


def khop(can_chi: str, moc: str) -> bool:
    if len(moc) == 2:
        return can_chi == moc
    return moc in can_chi


def ke_tiep(hien_tai: str, moc: str) -> tuple[str, int]:
    """Lần gặp kế tiếp của mốc (bước ≥ 1) trên vòng 60, tính từ can chi hiện tại."""
    i = LUC_THAP.index(hien_tai)
    for k in range(1, 61):
        cc = LUC_THAP[(i + k) % 60]
        if khop(cc, moc):
            return cc, k
    raise ValueError(f"mốc {moc!r} không có trên vòng 60")


def gio_trong_ngay(ngay: str, moc: str) -> str | None:
    """Giờ đầu tiên trong ngày (Tý → Hợi, 五鼠遁) khớp mốc; None nếu ngày đó không có."""
    i = LUC_THAP.index(GIO_TY[ngay[0]] + "子")
    for k in range(12):
        cc = LUC_THAP[(i + k) % 60]
        if khop(cc, moc):
            return cc
    return None


@dataclass(frozen=True)
class CanhCach:
    can: str            # can tìm được
    cung: int           # cung của 庚 dùng để lấy can
    ngay_duong: bool
    bat_cach: tuple     # lý do 「不格」 (乙庚合, 庚临空)
    co: tuple           # cờ (庚加乙, 庚入墓 chưa có bảng)


def canh_cach(ban, ngay: str, ts=None) -> CanhCach:
    """庚格 (UK-01, tr.pdf 54) — chỉ lớp thiên bàn và địa bàn (「庚下临之干」, 「庚上乘之干」)."""
    ts = ts or ban.tham_so
    duong = ngay[0] in CAN_DUONG  # âm dương của can ngày thật (Giáp là dương), không đổi Giáp thành nghi
    if duong:
        p = next(p for p in range(1, 10) if ban[p].thien_can == "庚")
        can = ban[p].dia_can
    else:
        p = next(p for p in range(1, 10) if ban[p].dia_can == "庚")
        can = ban[p].thien_can
    bat, co = [], ["庚入墓: CQ chưa có bảng mộ của 庚 (L3), không xét"]
    if can == "乙":
        bat.append("乙庚为合，不为格")
        co.append("庚加乙: sách nói không thành cách; tác giả vd 22 (tr.pdf 267) vẫn dùng và đoán trúng")
    khong = [t for t, cc in (("giờ", ban.cuc.gio), ("ngày", ngay)) if p in cung_khong(cc)]
    if khong:
        bat.append(f"庚临空 (cung {p} 空 theo trụ {', '.join(khong)})")
    return CanhCach(can, p, duong, tuple(bat), tuple(co))


def _moc_tu_can(ma, pp, can, ds, co=()):
    ds.append((ma, pp, can, co))
    if can in GIAP_CUA_NGHI:
        ds.append(("L5-UK-05", f"{pp} → nghi tuần Giáp", GIAP_CUA_NGHI[can], co))
    ds.append(("L5-UK-06", f"{pp} → lộc", LOC[can], co))
    ds.append(("L5-UK-07", f"{pp} → can hợp", HOP[can], co))


def moc_ung_ky(nc, dung_than=(), muc: str = "") -> list[MocUngKy]:
    """Mọi mốc ứng kỳ của bàn. dung_than: các yếu tố của vai dụng thần; muc: mã mục (UK-08)."""
    ban, ts = nc.ban, nc.tham_so
    tho = []  # (mã, phương pháp, mốc, cờ)
    if nc.ngay:
        cg = canh_cach(ban, nc.ngay, ts)
        co = cg.co + tuple("不格: " + b for b in cg.bat_cach)
        _moc_tu_can("L5-UK-01", f"庚格 ({'ngày dương: can dưới thiên 庚' if cg.ngay_duong else 'ngày âm: can trên địa 庚'}, "
                    f"cung {cg.cung})", cg.can, tho, co)
    su = ban[ban.cuc.cung_truc_su]
    _moc_tu_can("L5-UK-02", f"địa can ở cung Trực Sử {su.cung}", su.dia_can, tho)
    _moc_tu_can("L5-UK-02", f"thiên can ở cung Trực Sử {su.cung} (lớp tác giả vd 21)", su.thien_can, tho)
    tho.append(("L5-UK-03", "chi giờ = Trực Sử (QU-08)", nc.gio[1], ()))
    da = set()
    for yt in dung_than:
        for v in nc.vi_tri(yt):
            for lop, can in (("thiên", ban[v.cung].thien_can), ("địa", ban[v.cung].dia_can)):
                if (v.cung, lop) not in da:
                    da.add((v.cung, lop))
                    _moc_tu_can("L5-UK-04", f"{lop} can ở cung {v.cung} của {yt}", can, tho)
    if muc == "DT-ZL":
        p = next(p for p in range(1, 10) if ban[p].thien_can == "庚")
        tho.append(("L5-UK-08", f"占贼来去: 六庚之地盘 (cung {p})", ban[p].dia_can, ()))
    # can + chi cùng âm dương → can chi
    cans = [(m, pp, x, co) for m, pp, x, co in tho if len(x) == 1 and x in CAN]
    chis = [(m, pp, x, co) for m, pp, x, co in tho if len(x) == 1 and x in CHI]
    for m1, p1, c, co1 in cans:
        for m2, p2, z, co2 in chis:
            if CAN.index(c) % 2 == CHI.index(z) % 2:
                tho.append((m1, f"{p1} + {p2}", c + z, co1 + co2))
    tru = {"giờ": nc.gio, "ngày": nc.ngay, "tháng": nc.thang, "năm": nc.nam}
    ra, thay = [], set()
    for ma, pp, moc, co in tho:
        for tang, hien in tru.items():
            if not hien:
                continue
            cc, k = ke_tiep(hien, moc)
            key = (ma, pp, moc, tang)
            if key not in thay:
                thay.add(key)
                ra.append(MocUngKy(ma, pp, moc, tang, cc, k, tuple(co)))
    if muc == "DT-YD" and nc.ngay:  # 四维长生 (QU-14): địa can ở cung tứ duy trường sinh của can ngày → ngày về
        from .l5_yeu_to import cung_tu_duy
        p = cung_tu_duy(nc.ngay[0])
        can = ban[p].dia_can
        cc, k = ke_tiep(nc.ngay, can)
        ra.append(MocUngKy("L5-UK-08", f"占出外预定归期: 四维长生 (can ngày {nc.ngay[0]} → cung {p}), địa can", can, "ngày",
                           cc, k, ("「出门之日」 = ngày lập bàn (tôi tự chọn)",), "CQ tr.pdf 54 [in 39]"))
    if muc == "DT-BY":  # 占病愈 (L5b quyển 9): can khắc can ở cung 天芮 → 愈期, mọi tầng
        p = next(q for q in range(1, 10) if ban[q].thien_sao == "芮")
        for lop, can in (("thiên", ban[p].thien_can), ("địa", ban[p].dia_can)):
            h = next(x for x, y in KHAC.items() if y == HANH_CAN[can])
            for c in (c for c in CAN if HANH_CAN[c] == h):
                for tang, hien in tru.items():
                    if hien:
                        cc, k = ke_tiep(hien, c)
                        ra.append(MocUngKy("L5-UK-08", f"占病愈: can khắc {lop} can {can} ({HANH_CAN[can]}) ở cung 天芮 {p}",
                                           c, tang, cc, k, ("「干支」: chỉ lập can; sách không nói chi nào của cung",),
                                           "CQ tr.pdf 60 [in 45]"))
    if muc == "DT-BE" and nc.ngay:  # 占病 (L5a, luật ứng kỳ lập ở L5b quyển 9): 「以天芮废、没之日为愈期」, tầng ngày
        from .l3_trang_thai import vuong_suy
        from .loi import ChuaCoNguon
        try:
            chi_phe = [z for z in CHI if vuong_suy("sao:芮", z, ts)[0] == "废"]
        except ChuaCoNguon:
            chi_phe = []
        for z in chi_phe:
            cc, k = ke_tiep(nc.ngay, z)
            ra.append(MocUngKy("L5-UK-08", f"占病: 天芮废之日 (chi {z}: 天芮 废 theo bảng vượng suy sao V27)", z, "ngày", cc, k,
                               ("「废之日」: bảng vượng suy sao (V27, theo chi tháng) áp vào chi ngày (anh Dũng duyệt 06/11/2026)",
                                "「没之日」: CQ chưa có bảng 没 (QU-07), không lập"), "CQ tr.pdf 59 [in 44]"))
    if muc == "DT-QJ" and nc.ngay:  # 占囚禁 (L5b quyển 10): 「待冲破之日必出」, tầng ngày
        from .l4_cach_cuc import doi_giap
        for p in range(1, 10):
            o = ban[p]
            if p == 5 or o.dia_can not in "壬癸" or "辛" not in (o.thien_can, doi_giap(o.am_can, ban.cuc.gio, ts)):
                continue
            q = doi_xung(p)
            for z in (z for z in CHI if CHI_CUNG[z] == q):
                cc, k = ke_tiep(nc.ngay, z)
                ra.append(MocUngKy("L5-UK-08", f"占囚禁: 冲破 cung giam {p} (辛 trên địa {o.dia_can}) → chi {z} của cung đối xung {q}",
                                   z, "ngày", cc, k,
                                   ("「冲破」 = chi xung chi của cung giam = chi của cung đối xung (QU-04, L0-LP-06) (anh Dũng duyệt 06/11/2026)",
                                    "Trung 5 không có chi: cung giam 5 không lập mốc"), "CQ tr.pdf 64 [in 49]"))
    if muc == "DT-PW" and nc.ngay:  # 占领批文迟速 (L5b quyển 10) chú ②: chi của cung có 丁, tầng ngày
        lop = {}
        for v in nc.vi_tri("can:丁"):
            if v.cung != 5:
                lop.setdefault(v.cung, []).append(v.lop)
        for p, ls in sorted(lop.items()):
            for z in (z for z in CHI if CHI_CUNG[z] == p):
                cc, k = ke_tiep(nc.ngay, z)
                ra.append(MocUngKy("L5-UK-08", f"占领批文迟速: 六丁 ({', '.join(ls)}) ở cung {p} → chi {z} của cung", z, "ngày",
                                   cc, k, ("chú ② 「即以本日干支定其日期」: chi của cung có 六丁 (L0-LP-06), đếm từ ngày lập bàn "
                                           "(anh Dũng duyệt 06/11/2026)", "Trung 5 không có chi: 丁 ở cung 5 không lập mốc"),
                                   "CQ tr.pdf 65 [in 50]"))
    if muc == "DT-XE":  # 占雪 (L5b quyển 12): 「各以落宫所得之干①以定其期」, chú ① 「地盘宫中干」 → địa can ở 兑 / 乾, mọi tầng
        for sao, p in (("心", 7), ("柱", 6)):
            o = ban[p]
            if o.thien_sao != sao or o.thien_can not in "壬癸":
                continue
            for tang, hien in tru.items():
                if hien:
                    cc, k = ke_tiep(hien, o.dia_can)
                    ra.append(MocUngKy("L5-UK-08", f"占雪: 天{sao} 乘 {o.thien_can} 到 cung {p} → địa can {o.dia_can}", o.dia_can,
                                       tang, cc, k, ("chú ① 「地盘宫中干」: địa can ở cung sao đến (兑 7 / 乾 6)",
                                                     "sách không nói tầng: lập mọi tầng như 占病愈 (tôi tự chọn)"),
                                       "CQ tr.pdf 70 [in 55]"))
    if muc in ("DT-ZM", "DT-NY") and nc.ngay:  # L5b quyển 13 (tr.pdf 73): tin tức — thiên can ở cung 景门 / 朱雀, tầng ngày
        than = muc == "DT-NY"
        o = next((ban[p] for p in range(1, 10) if (ban[p].thien_than == "朱" if than else ban[p].mon == "景")), None)
        if o is not None:
            ten = "占走失牛羊: 朱雀所带之干" if than else "占走失骡马驴疋车船: 景门所乘之干"
            cc, k = ke_tiep(nc.ngay, o.thien_can)
            ra.append(MocUngKy("L5-UK-08", f"{ten} (thiên can ở cung {o.cung}) → ngày có tin", o.thien_can, "ngày", cc, k,
                               ("「所乘 / 所带之干」 = thiên can ở cung đó (tôi tự chọn); 「日」 → tầng ngày, đếm từ ngày lập bàn",) +
                               (("朱雀 chỉ có ở dương độn (thiên bàn): âm độn không có mốc này",) if than else ()),
                               "CQ tr.pdf 73 [in 58]"))
    return ra


def doan_so(cung: int) -> tuple[int, int, int]:
    """UK-09: số cung → 1 / 10 / 100 (dặm…) — 「如临一宫，往正北方一里十里或百里」 tr.pdf 72."""
    return cung, cung * 10, cung * 100

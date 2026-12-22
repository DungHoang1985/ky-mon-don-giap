# -*- coding: utf-8 -*-
"""L5 khung — ứng kỳ (thời điểm ứng nghiệm) của bàn Chuyển Bàn (Dương Bàn) theo TKCM tr.pdf 180–182 (12 phép, dẫn
《奇门法窍》) và KNCM tr.pdf 126–132 (成功类 8 phép, 失败类 6 phép, 庚格 3 phép), KNCM tr.pdf 416 (伏吟).

Quy tắc: các dòng `L5D-UK-…` của quy-tac/quy_tac_L5.csv; chữ sách theo ảnh (bao-cao/luot-3-l5-duong-ban/soat-anh/).
Máy liệt kê MỌI mốc, mỗi mốc kèm phép, dụng thần, nguồn và cờ; không chọn thay người đoán. Anh Dũng duyệt 12/11/2026
sau khi đo trên 208 lời đoán ứng kỳ của hai sách (bao-cao/luot-3-l5-duong-ban/do_l5.py):
- R11 庚格: trả cả can trên lẫn can dưới 庚; mỗi mốc ghi phép nào chọn nó (ngày âm / dương; sao mà can giờ lâm âm / dương).
- R12 số cung: báo số cung, các số của cung theo bảng KNCM tr.pdf 37–38 và ×10; không chọn đơn vị.
- R13 伏吟: luôn trả cả 填实 lẫn 冲实; bàn phục ngâm thêm mốc "ngày xung cung dụng thần" và gắn cờ 伏吟主迟 lên mốc 填实.
Tôi tự chọn (ghi ở cờ của mốc, dòng quy tắc ghi "tôi suy ra"):
- 「天盘六仪所带的地支」 (TKCM tr.pdf 181): chi tuần của nghi thiên bàn ở cung Trực Phù (khi phép 1 không ra mốc) và ở cung dụng thần.
- 「生逢生日，克逢克日」: ngày có hành của bên sinh / bên khắc giữa sao và môn ở cung Trực Phù và cung dụng thần.
- Sao âm / dương theo độn (KNCM tr.pdf 62–64), xem l5_duong_ban_yeu_to.sao_duong.
Cách tính: lần gặp kế tiếp trên vòng 60 (bước ≥ 1) ở từng tầng giờ, ngày, tháng, năm, tính từ trụ lúc lập bàn (dùng lại
l5_ung_ky.ke_tiep). 庚格 trụ (年格…时格) ứng ngay trong năm / tháng / ngày / giờ đó (bước 0). Tầng ngày đổi sang
dương lịch khi biết thời điểm lập bàn (KNCM tr.pdf 132).
"""
from dataclasses import dataclass
from datetime import timedelta

from .co_so import CAN, CHI, CHI_CUNG, HANH_CAN, HANH_SAO, KHAC_RA, SINH_RA, VONG_8
from .l0_lich import ngay_cua_tru
from .l3_duong_ban import CUNG_CHI, HANH_MON_8, THANG_HANH, can_tru, co_at_canh_hop, co_xung, truong_sinh, vuong_suy_thang
from .l3_trang_thai import cung_khong, dich_ma, tuan_khong
from .l5_duong_ban_yeu_to import (CHI_TUAN, DUNG_THAN_MAC_DINH, HAI, HANH_CHI, HOP6, TAM_HOP, XUNG, NguCanhDB, hinh,
                                  quan_he_chi, quan_he_hanh, sao_duong)
from .l5_ung_ky import ke_tiep

NGUON = {
    "L5D-UK-01": "TKCM tr.pdf 180–181 [in 160–161]",
    "L5D-UK-02": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-03": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-04": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-05": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-06": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-07": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-08": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-09": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-10": "TKCM tr.pdf 182 [in 162]",
    "L5D-UK-11": "TKCM tr.pdf 182 [in 162]",
    "L5D-UK-12": "TKCM tr.pdf 182 [in 162]",
    "L5D-UK-13": "TKCM tr.pdf 182 [in 162]",
    "L5D-UK-14": "KNCM tr.pdf 127 [in 99]",
    "L5D-UK-15": "KNCM tr.pdf 127–128 [in 99–100]",
    "L5D-UK-16": "KNCM tr.pdf 416 [in 388]",
    "L5D-UK-17": "KNCM tr.pdf 127 [in 99]",
    "L5D-UK-18": "TKCM tr.pdf 181 [in 161]",
    "L5D-UK-19": "KNCM tr.pdf 132 [in 104]",
    "L5D-UK-20": "KNCM tr.pdf 128 [in 100]",
    "L5D-UK-21": "TKCM tr.pdf 303 [in 283]",
}
# Số của từng cung (KNCM tr.pdf 37–38 [in 9–10], quét B KN-L3-20) — R12
SO_CUNG = {1: (1, 6), 2: (2, 5, 8, 10), 3: (3, 4, 8), 4: (3, 4, 5, 8), 6: (1, 4, 6, 9), 7: (2, 4, 7, 9),
           8: (5, 7, 8, 10), 9: (2, 3, 7, 9)}
MO_CHI_HANH = {"木": "未", "火": "戌", "金": "丑", "水": "辰", "土": "辰"}  # chi mộ theo hành (như MO_HANH của L3D-NM-07)
TANG = ("giờ", "ngày", "tháng", "năm")
KHOA_TRU = {"giờ": "gio", "ngày": "ngay", "tháng": "thang", "năm": "nam"}
CHI_HANH = {h: "".join(z for z in CHI if HANH_CHI[z] == h) for h in "木火土金水"}
CAN_HANH = {h: "".join(c for c in CAN if HANH_CAN[c] == h) for h in "木火土金水"}
# SINH_RA (hành sinh ra hành này), KHAC_RA (hành khắc hành này): co_so


@dataclass(frozen=True)
class MocDB:
    ma: str              # mã quy tắc L5D-UK-…
    phuong_phap: str     # cách lấy mốc
    moc: str             # can, chi hoặc can chi
    tang: str            # giờ / ngày / tháng / năm
    lan_ke_tiep: str     # can chi của lần gặp kế tiếp (bước 0: chính trụ đó)
    so_buoc: int         # số giờ / ngày / tháng / năm kể từ trụ lúc lập bàn
    dung_than: str = ""  # yếu tố dụng thần mà mốc lấy từ (rỗng: mốc của cả bàn)
    co: tuple = ()       # cờ, ghi chú
    ngay_duong_lich: str | None = None  # tầng ngày khi biết thời điểm lập bàn (KNCM tr.pdf 132)

    @property
    def nguon(self) -> str:
        return NGUON[self.ma]


@dataclass(frozen=True)
class SoCungDB:
    ma: str
    phuong_phap: str
    cung: int
    so: tuple            # số cung, các số của cung (KNCM tr.pdf 37–38), và ×10
    co: tuple = ()

    @property
    def nguon(self) -> str:
        return NGUON[self.ma]


@dataclass(frozen=True)
class UngKyDB:
    moc: tuple           # MocDB
    so_cung: tuple       # SoCungDB
    nguyen_tac: tuple    # (mã, lời) — nguyên tắc chọn tầng, thứ tự (L5D-UK-18)
    chua_xet: tuple      # (mã, lý do)


def _so(p: int) -> tuple:
    return tuple(sorted(set(SO_CUNG[p]) | {x * 10 for x in SO_CUNG[p]}))


def _dt(nc: NguCanhDB, dung_than) -> list:
    """[(yếu tố, ViTriDB)] của dụng thần; bỏ vị trí ở Trung 5 (không có chi)."""
    return [(yt, v) for yt in dung_than for v in nc.vi_tri(yt) if v.cung != 5]


def moc_ung_ky(nc: NguCanhDB, dung_than=DUNG_THAN_MAC_DINH) -> UngKyDB:
    ban, ts, tt = nc.ban, nc.tham_so, nc.trang_thai
    gio = nc.gio
    tho = []   # (mã, phương pháp, mốc, dụng thần, cờ)

    def them(ma, pp, moc, dt="", co=()):
        tho.append((ma, pp, moc, dt, tuple(co)))

    khong_gio, khong_ngay = tuan_khong(gio), (tuan_khong(nc.ngay) if nc.ngay else "")
    phuc = bool(tt.phuc_ngam)

    # ---- (1) 值符 冲 / 刑 → 合; 旬空 → 填实 (L5D-UK-01) ----
    pf, z = ban.cung_truc_phu, CHI_TUAN[ban.cuc.nghi]
    ra_01 = False
    for zc in CUNG_CHI[pf]:
        if XUNG[z] == zc or hinh(z, zc):
            ra_01 = True
            them("L5D-UK-01", f"值符 甲{z} 加 cung {pf}: {z}{zc}{'冲' if XUNG[z] == zc else '刑'} → {z}与{HOP6[z]}合",
                 HOP6[z], "值符", ("符应主先",))
    for zk in khong_gio:
        if CHI_CUNG[zk] == pf:
            ra_01 = True
            them("L5D-UK-01", f"值符 lạc tuần không (giờ) ở cung {pf} → 填实 {zk}", zk, "值符", ("符应主先",))
    # ---- (2) chi của nghi thiên bàn: 逢冲以合, 逢合以冲 (L5D-UK-02) ----
    cung_02 = ([("值符", pf)] if not ra_01 else []) + [(yt, v.cung) for yt, v in _dt(nc, dung_than)]
    ra_02 = set()
    for yt, p in cung_02:
        o = ban[p]
        for c in dict.fromkeys(x for x in (o.thien_can, o.thien_can_ky) if x in CHI_TUAN):
            zn = CHI_TUAN[c]
            for zc in CUNG_CHI[p]:
                if XUNG[zn] == zc:
                    ra_02.add(p)
                    them("L5D-UK-02", f"天盘{c} (甲{zn}) ở cung {p}: {zn}{zc}冲 → 合 {HOP6[zn]}", HOP6[zn], yt,
                         ("「天盘六仪所带的地支」: nghi thiên bàn ở cung này (tôi suy ra)",))
                if HOP6[zn] == zc:
                    ra_02.add(p)
                    them("L5D-UK-02", f"天盘{c} (甲{zn}) ở cung {p}: {zn}{zc}合 → 冲 {XUNG[zn]}", XUNG[zn], yt,
                         ("「天盘六仪所带的地支」: nghi thiên bàn ở cung này (tôi suy ra)",))
    # ---- (3) 星门生克: 生逢生日, 克逢克日 (L5D-UK-03) ----
    for yt, p in cung_02:
        if p in ra_02:
            continue
        o = ban[p]
        for s in (o.thien_sao, o.thien_sao_ky):
            if not s:
                continue
            hs, hm = HANH_SAO[s], HANH_MON_8[o.mon]
            qh = quan_he_hanh(hs, hm)
            if qh == "比和":
                continue
            ben = hs if qh in ("生", "克") else hm
            loai = "生" if qh in ("生", "被生") else "克"
            for x in CHI_HANH[ben] + CAN_HANH[ben]:
                them("L5D-UK-03", f"天{s} ({hs}) 与 {o.mon}门 ({hm}) ở cung {p}: {loai} → ngày hành {ben}", x, yt,
                     ("「生逢生日，克逢克日」: ngày có hành của bên sinh / bên khắc (tôi suy ra)", "使应主后" if yt == "值使" else ""))
    # ---- dụng thần: (5) 长生旺相, (6) 死墓绝, 休囚, 需生 / 需克, 刑冲 → 合, 被合 → 刑冲 ----
    for yt, v in _dt(nc, dung_than):
        h = v.hanh(ts)
        can = v.can
        if can:
            for x in CHI:
                trs = truong_sinh(can, x)
                if trs in ("长生", "临官", "帝旺"):
                    them("L5D-UK-04", f"{yt} {can} {trs} ở {x}", x, yt)
                if trs in ("死", "墓", "绝"):
                    them("L5D-UK-05", f"{yt} {can} {trs} ở {x}", x, yt)
        for x in CAN_HANH[h]:
            them("L5D-UK-04", f"{yt} hành {h}: can cùng hành {x} (当令)", x, yt)
        for x in CHI:
            if x in THANG_HANH:
                bac = vuong_suy_thang(h, x)
                if bac in ("旺", "相"):
                    them("L5D-UK-04", f"{yt} hành {h} {bac} khi chi {x} đương lệnh (当令)", x, yt)
                elif bac in ("休", "囚"):
                    them("L5D-UK-05", f"{yt} hành {h} {bac} ở chi {x} (KNCM: 用神休、囚、死、墓、绝之时)", x, yt)
        for ten, h2 in (("需生: hành sinh", SINH_RA[h]), ("需克: hành khắc", KHAC_RA[h])):
            for x in CHI_HANH[h2] + CAN_HANH[h2]:
                them("L5D-UK-14", f"{yt} hành {h}: {ten} {h2}", x, yt, ("cần sinh hay cần khắc do người đoán định",))
        if can in CHI_TUAN:
            zn = CHI_TUAN[can]
            o = ban[v.cung]
            doi = [(zc, f"chi {zc} của cung {v.cung}") for zc in CUNG_CHI[v.cung]]
            doi += [(CHI_TUAN[d], f"địa {d} (甲{CHI_TUAN[d]}) cùng cung") for d in (o.dia_can, o.dia_can_ky)
                    if d in CHI_TUAN and v.lop == "thiên"]
            for zc, gc in doi:
                qh = quan_he_chi(zn, zc)
                if "冲" in qh or "刑" in qh:
                    them("L5D-UK-15", f"{yt} {can} (甲{zn}) 逢{'冲' if '冲' in qh else '刑'} ({gc}) → 合 {HOP6[zn]}", HOP6[zn], yt)
                if "合" in qh:
                    for x in dict.fromkeys([XUNG[zn]] + [y for y in CHI if hinh(zn, y)]):
                        them("L5D-UK-15", f"{yt} {can} (甲{zn}) 被合 ({gc}) → 刑、冲 {x}", x, yt)
    # ---- can mà dụng thần lâm: 下临 / 上乘之干 (L5D-UK-21; mở rộng ⑪ 值使门所临之干 theo lời ví dụ TKCM tr.pdf 303
    #      「古人经验，开门下临地盘之干为出发日期」, tr.pdf 317 「地盘丁奇上乘之干」) ----
    for yt, v in _dt(nc, dung_than):
        o = ban[v.cung]
        if v.lop == "địa":
            cs, lop = (o.thien_can, o.thien_can_ky), "上乘 (thiên)"
        elif v.lop == "thiên":
            cs, lop = (o.dia_can, o.dia_can_ky), "下临 (địa)"
        else:
            cs, lop = (o.thien_can, o.thien_can_ky, o.dia_can, o.dia_can_ky), "thiên / địa"
        for c in dict.fromkeys(x for x in cs if x):
            them("L5D-UK-21", f"{yt} ở cung {v.cung}: can {lop} {c}", c, yt)
    # ---- (7) 庚格 (L5D-UK-06: 年 / 月 / 日 / 时格; L5D-UK-07: 庚上 / 庚下) ----
    tru = {k: nc.tru(KHOA_TRU[k]) for k in TANG if nc.tru(KHOA_TRU[k])}

    def co_canh(p, lop):
        o, co = ban[p], []
        if p in cung_khong(gio) or (nc.ngay and p in cung_khong(nc.ngay)):
            co.append(f"空亡不为格: cung {p} không (theo {'giờ' if p in cung_khong(gio) else 'ngày'}); ví dụ KNCM tr.pdf 131 vẫn dùng")
        at = co_at_canh_hop(o)   # lượt 5: cờ chung với 庚格 mục dụng thần (trước: chỉ khi 乙, 庚 cùng lớp)
        if at:
            co.append(at)
        return co
    duong_ngay = nc.ngay[0] in "甲丙戊庚壬" if nc.ngay else None
    sao_gio = next((s for p in VONG_8 for s, c in ((ban[p].thien_sao, ban[p].thien_can), ("禽", ban[p].thien_can_ky))
                    if c and c == can_tru(gio, ts)), None)
    for p in VONG_8:
        o = ban[p]
        if "庚" in (o.thien_can, o.thien_can_ky):
            for d in (o.dia_can, o.dia_can_ky):
                if not d:
                    continue
                for tang, cc in tru.items():
                    if can_tru(cc, ts) == d:
                        tho.append(("L5D-UK-06", f"庚加{d} ở cung {p}: {'年月日时'[TANG[::-1].index(tang)]}格 → ứng ngay trong "
                                    f"{tang} này", cc, "", tuple(co_canh(p, "thiên")) + (f"@{tang}",)))
                chon = []
                if duong_ngay is not None:
                    chon.append("阳日看庚下之干" if duong_ngay else "không chọn theo ngày (ngày âm xem can trên 庚)")
                if sao_gio:
                    chon.append("时干临阳星看庚下之干" if sao_duong(sao_gio) else f"không chọn theo sao (can giờ lâm 天{sao_gio} âm)")
                them("L5D-UK-07", f"庚下之干: thiên 庚 ở cung {p} trên địa {d}", d, "", co_canh(p, "thiên") + chon)
        if "庚" in (o.dia_can, o.dia_can_ky):
            for t in (o.thien_can, o.thien_can_ky):
                if not t:
                    continue
                chon = []
                if duong_ngay is not None:
                    chon.append("阴日看庚上之干" if not duong_ngay else "không chọn theo ngày (ngày dương xem can dưới 庚)")
                if sao_gio:
                    chon.append("时干临阴星看庚上之干" if not sao_duong(sao_gio) else f"không chọn theo sao (can giờ lâm 天{sao_gio} dương)")
                them("L5D-UK-07", f"庚上之干: địa 庚 ở cung {p} dưới thiên {t}", t, "", co_canh(p, "địa") + chon)
    # ---- (8) 旬空 填实 / 冲实 (L5D-UK-08); 伏吟 → 冲用神之日 (L5D-UK-16) ----
    for yt, v in _dt(nc, dung_than):
        for zk, theo in [(x, "giờ") for x in khong_gio] + [(x, "ngày") for x in khong_ngay]:
            if CHI_CUNG[zk] != v.cung:
                continue
            co = ("伏吟主迟: KNCM tr.pdf 416 không lấy ngày 填实 đến sớm (lần kế tiếp ngay sau), lấy ngày 冲实",) if phuc else ()
            them("L5D-UK-08", f"{yt} ở cung {v.cung} tuần không ({theo}) → 填实 {zk}", zk, yt, co)
            them("L5D-UK-08", f"{yt} ở cung {v.cung} tuần không ({theo}) → 冲实 {XUNG[zk]}", XUNG[zk], yt)
        if phuc:
            for zc in CUNG_CHI[v.cung]:
                them("L5D-UK-16", f"伏吟: 冲 cung {yt} {v.cung} ({zc}) → {XUNG[zc]}", XUNG[zc], yt,
                     ("伏吟多以冲用神之日为应期",))
    # ---- (9) 冲墓 / 冲库 (L5D-UK-09) ----
    for yt, v in _dt(nc, dung_than):
        for t in tt[v.cung]:
            if t.doi_tuong != v.doi_tuong or t.ten not in ("入墓", "入库", "时干入墓", "时干入库"):
                continue
            h = v.hanh(ts)
            zm = next((x for x in CUNG_CHI[v.cung] if v.can and truong_sinh(v.can, x) == "墓"), None)                 or (MO_CHI_HANH[h] if MO_CHI_HANH[h] in CUNG_CHI[v.cung] else None)
            if zm is None:
                continue
            them("L5D-UK-09", f"{yt} {t.ten} ở cung {v.cung} (mộ {zm}) → 冲{'库' if '库' in t.ten else '墓'} {XUNG[zm]}",
                 XUNG[zm], yt, tuple(x for x in (co_xung(t.ghi_chu),) if x))   # T3-a: mốc 冲墓 / 冲库 kèm cờ xung của ô
            break
    # ---- (10) 马星 (L5D-UK-10) ----
    ma = dich_ma(gio[1])
    them("L5D-UK-10", f"马星 {ma} (theo chi giờ {gio[1]}) động / đương lệnh", ma, "", ("马星当令",))
    them("L5D-UK-10", f"马星 {ma} bị xung → {XUNG[ma]}", XUNG[ma], "", ("马星被冲",))
    # ---- (11) 值使门所临之干 (L5D-UK-11); (12) can ở cung 时干 (L5D-UK-12) ----
    ps = ban.cung_truc_su
    for lop, cs in (("thiên", (ban[ps].thien_can, ban[ps].thien_can_ky)), ("địa", (ban[ps].dia_can, ban[ps].dia_can_ky))):
        for c in dict.fromkeys(x for x in cs if x):
            them("L5D-UK-11", f"值使{ban[ps].mon}门 ở cung {ps}: can {lop} {c}", c, "值使", ("使应主后",))
    so_cung = [SoCungDB("L5D-UK-11", f"值使{ban[ps].mon}门所落宫数", ps, _so(ps), ("đơn vị (năm / tháng / ngày / giờ) do người đoán chọn",))]
    for v in nc.vi_tri("时干"):
        if v.cung == 5:
            continue
        o = ban[v.cung]
        for c in dict.fromkeys(x for x in (o.dia_can, o.dia_can_ky) if x):
            them("L5D-UK-12", f"时干 ở cung {v.cung}: can địa {c} (时干落宫所临之干, KNCM tr.pdf 127 ⑧)", c, "时干")
        so_cung.append(SoCungDB("L5D-UK-12", "时干所落宫数", v.cung, _so(v.cung), ("đơn vị do người đoán chọn",)))
    # ---- (13) 日支, 时支: 三合 六合 刑 冲 害 (L5D-UK-13) ----
    for ten, z in (("日支", nc.ngay[1] if nc.ngay else None), ("时支", gio[1])):
        if not z:
            continue
        th = next(x for x in TAM_HOP if z in x)
        for x in th.replace(z, ""):
            them("L5D-UK-13", f"{ten} {z} 三合 ({th}) → {x}", x)
        them("L5D-UK-13", f"{ten} {z} 六合 → {HOP6[z]}", HOP6[z])
        them("L5D-UK-13", f"{ten} {z} 冲 → {XUNG[z]}", XUNG[z])
        for x in CHI:
            if hinh(z, x):
                them("L5D-UK-13", f"{ten} {z} 刑 → {x}", x)
            if frozenset((z, x)) in HAI:
                them("L5D-UK-13", f"{ten} {z} 害 → {x}", x)
    # ---- mở rộng theo tầng ----
    ra, thay = [], set()
    # Ngày dương lịch mang trụ ngày (V5), không phải ngày đồng hồ: lập bàn 23:00–24:00 với V5 (a) thì trụ ngày đã là
    # ngày hôm sau (audit 13/11/2026, lỗi C1). nc.thoi_diem là giờ lập bàn đã qua V6 (TuTru.gio_lap_ban).
    goc = ngay_cua_tru(nc.thoi_diem, nc.tham_so) if nc.thoi_diem else None
    for ma_, pp, moc, dt, co in tho:
        if ma_ == "L5D-UK-06":   # 庚格 trụ: ứng ngay trong trụ đó
            tang = co[-1][1:]
            key = (ma_, pp, moc, tang)
            if key not in thay:
                thay.add(key)
                ra.append(MocDB(ma_, pp, moc, tang, moc, 0, dt, co[:-1],
                                goc.isoformat() if goc and tang == "ngày" else None))
            continue
        for tang, hien in tru.items():
            cc, k = ke_tiep(hien, moc)
            key = (ma_, pp, moc, tang)
            if key in thay:
                continue
            thay.add(key)
            ngay_dl = (goc + timedelta(days=k)).isoformat() if goc and tang == "ngày" else None
            ra.append(MocDB(ma_, pp, moc, tang, cc, k, dt, tuple(x for x in co if x), ngay_dl))
    nguyen_tac = (("L5D-UK-18", "远慢断年月，近快断日时"), ("L5D-UK-18", "先定地支，后配天干"),
                  ("L5D-UK-18", "先以值符定应期，后以值使定应期"), ("L5D-UK-19", "尽量以阳历的年、月、日、时定应期"))
    chua = (("L5D-UK-20", "忌神旺相、当令，用神受克之时: cần người đoán chọn kỵ thần, máy không lập"),)
    return UngKyDB(tuple(ra), tuple(so_cung), nguyen_tac, chua)

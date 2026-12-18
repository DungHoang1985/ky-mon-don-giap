# -*- coding: utf-8 -*-
"""L5 Dương Bàn — mục dụng thần theo việc, lượt 4d (lượt cuối của nhóm 4): 体育竞赛 + 竞争评比 (TKCM tr.pdf 370; vai theo loại bàn
và lời phân thắng thua của KNCM tr.pdf 200–201, 343–347, 432–433), 军事 (TKCM tr.pdf 381–382), 天时气象 (TKCM tr.pdf 391–392; KNCM
tr.pdf 428–431), 地理环境 (TKCM tr.pdf 399–400).

Kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 4d. Quy tắc: các dòng `L5D-TJ-…` (体育), `L5D-JS-…`, `L5D-QB-…`, `L5D-ZB-…`, `L5D-DR-…`,
`L5D-GC-…`, `L5D-SC-…` (军事), `L5D-TS-…`, `L5D-HS-…` (天时, 河水), `L5D-DL-…`, `L5D-YZ-…` (地理, 阴宅) của quy-tac/quy_tac_L5.csv.
Chữ sách theo ảnh (TKCM tr.pdf 370, 381–382, 391–392, 399–400; KNCM tr.pdf 200–201, 430, 432–433; xem 06/12/2026). OCR sai: 「天莲」 =
天蓬 (tr.pdf 382, 392), 「王」 = 壬, 「葵」 = 癸, 「有吉有，」 = 有吉有凶 (tr.pdf 399), 「落、三、四宫」 = 落一、三、四宫 (tr.pdf 400),
「事发局，般以」 mất 一 (KNCM tr.pdf 201). Cách đọc cần duyệt: bao-cao/kiem-toan-ai/2026-12-06-4d-the-thao-quan-su/QUYET_DINH.md.

Mục 体育 lấy vai từ TKCM (sách chủ đạo) nhưng câu phân thắng thua là lời tác giả trong ví dụ và lời giải đáp của KNCM (TKCM chỉ
nói 「以其落宫的旺相休囚、格局好坏、生克关系来定输赢」): mỗi câu ghi `sach="KNCM"` và trang KNCM. 竞争评比 (KNCM tr.pdf 348–356)
không có câu riêng; tác giả nói ví dụ 2 dùng 「体育竞赛方法」 (KNCM tr.pdf 356) nên gộp vào mục 体育.

Khung dùng lại của l5_duong_ban_dung_than; điều kiện của lượt 4b (dong_cung, noi, can_o, mon_o, sao_vs, khong_tru, canh_cach…) và
4c (khong_gio, can_duoi, can_tren) dùng qua móc nối DK_THEM (4b, 4c đăng ký trước). Không nhập l5_duong_ban_dung_than ở đầu tệp.

Quy ước chung (như 4a–4c): 「X生Y」, 「X克Y」, 「比和」 giữa hai dụng thần = so hành cung (横看, L5D-QH-01; cùng cung tính 比和);
「落宫旺相」 = hành cung theo tháng (KNCM tr.pdf 433 「关键须按月令看该宫的旺衰」); 「凶神」 = 腾蛇, 白虎, 玄武 (bảng của 4b);
「空亡」 = tuần trụ giờ (QUYET_DINH 4c H3); 「中五宫」 = Khôn 2 (R17).
"""
from .co_so import CUNG_CHI, HANH_CAN, HANH_CUNG, HANH_SAO, KHAC, SINH, doi_xung
from .l5_duong_ban_muc_4b import HUNG_THAN   # KNCM tr.pdf 84–86 (bảng của lượt 4b, mượn tên, không chép)
from .l5_duong_ban_muc_4c import CANH, _cap   # 庚格 bốn trụ và cặp thiên–địa theo tầng (lượt 4c, mượn, không chép)

D = None   # mô-đun l5_duong_ban_dung_than, gán trong dang_ky

MA_MUC_4D = ("DB-TJ", "DB-JS", "DB-QB", "DB-ZB", "DB-PQ", "DB-DR", "DB-GC", "DB-SC", "DB-TS", "DB-HS", "DB-DL", "DB-YZ")
MUA_DONG = frozenset("亥子丑")   # 「冬月」 / 「冬季」: tháng 亥, 子, 丑 (tôi tự chọn theo chi tháng)

# Bảng tượng thời tiết (TKCM tr.pdf 391): sao, môn, can, thần → thời tiết. Chỉ để mục xem L5D-TS-30, không kết luận.
TUONG_SAO = {"英": "火神，主晴", "辅": "风伯，主风", "柱": "雨师，主雨", "蓬": "水神，主雨", "冲": "雷公，主雷霆"}
TUONG_SAO_DONG = {"心": "冬季主雪", "柱": "冬季主雪"}
TUONG_MON = {"景": "主晴", "开": "主雷", "伤": "主雷", "休": "主云雨", "生": "主风", "杜": "主电", "惊": "主虹霓"}
TUONG_CAN = {"甲": "主风", "乙": "主风", "丙": "主火", "丁": "主火", "戊": "主阴云", "己": "主阴云", "庚": "主冰雪", "辛": "主冰雪",
             "壬": "主雨水，为大雨", "癸": "主雨水，为小雨"}
TUONG_THAN = {"符": "为日、月", "天": "主晴", "地": "主阴", "合": "主风和日丽", "白": "主风", "玄": "主雨", "阴": "主阴云霜雪",
              "蛇": "主闪电虹霓"}

_QH = {   # tên quan hệ thiên–địa (thien_dia) → tập kết quả quan_he_hanh(hành thiên, hành địa)
    "天克地": {"克"}, "地克天": {"被克"}, "天生地": {"生"}, "地生天": {"被生"}, "相生": {"生", "被生"}, "相克": {"克", "被克"},
}


def _hanh_yt(x) -> str | None:
    loai, ten = x.doi_tuong.split(":")
    if loai in ("can", "dia_can"):
        return HANH_CAN[ten]
    if loai.endswith("sao"):
        return HANH_SAO[ten]
    return None


TRU_CACH = {"L4D-HC-13": "nam", "L4D-HC-14": "thang", "L4D-HC-15": "ngay", "L4D-HC-16": "ngay"}   # cách cần trụ nào (L4)


def _thieu_tru(nc, ma) -> str:
    """Tên các trụ còn thiếu mà một trong các cách `ma` cần (rỗng nếu đủ)."""
    ten = {"nam": "năm", "thang": "tháng", "ngay": "ngày"}
    return ", ".join(dict.fromkeys(ten[TRU_CACH[m]] for m in ma if m in TRU_CACH and not getattr(nc, TRU_CACH[m])))


# ---- Vị trí riêng ----
def _vt(nc, yt: str):
    if yt == "@庚星":   # 「六庚乘旺相星」: sao đi cùng 庚 thiên bàn (庚 gửi theo 天禽 thì 天禽, can chính thì sao chính của cung)
        ra = []
        for v in nc.vi_tri("can:庚"):
            o = nc.ban[v.cung]
            s = o.thien_sao_ky if (o.thien_can_ky == "庚" and o.thien_can != "庚") else o.thien_sao
            if s:
                ra.append(D.ViTriDB(v.cung, "thiên bàn", f"sao:{s}", yt, "L5D-GC-00", f"sao đi cùng 庚 ở cung {v.cung}"))
        return tuple(ra)
    return None


# ---- Điều kiện mới ----
def dieu_kien(nc, dk: tuple, vai: dict):
    loai = dk[0]
    mot, mo_ta = D._mot, D._mo_ta
    if loai == "co_cach_ban":   # ("co_cach_ban", mã L4, tên): cách L4 có mã trong tập ở bất kỳ cung (「太白入荧」, 「日干加庚」)
        _, ma, ten = dk
        co = [(p, c) for p in (1, 8, 3, 4, 9, 2, 7, 6) for c in nc.cach_cuc[p] if c.quy_tac in ma]
        thieu = _thieu_tru(nc, ma)
        return D.DieuKienDB(ten, True if co else (None if thieu else False),
                            ", ".join(dict.fromkeys(f"{c.ten} [{c.quy_tac}] ở cung {p}" for p, c in co))
                            or (f"không có trụ {thieu} để xét" if thieu else "bàn không có " + "/".join(ma)), ma[0])
    if loai == "canh_o":   # ("canh_o", A, tên): cung của A có 庚格 có hiệu lực (年 / 月 / 日 / 时格, L4D-HC-13…17; trừ 不格 庚入墓,
        _, A, ten = dk       # 空亡 như 4b `canh_cach`) — 「值庚格」 của 河水. Thiếu trụ và chưa thấy cách → không xét được (phản biện 4d mục 4)
        ma = tuple(m for m, _ in CANH)

        def kiem(x):
            co = dict.fromkeys(c.quy_tac for c in nc.cach_cuc[x.cung] if c.quy_tac in ma)
            if co:   # 庚 thiên bàn chỉ ở một cung nên 「canh_cach」 (xét ở cung 庚) chính là cung này
                kq = [D.danh_gia(nc, ("canh_cach", m, t), dict(vai, 庚=("can:庚",))) for m, t in CANH if m in co]
                return any(k.dung for k in kq), "; ".join(k.bang_chung for k in kq)
            thieu = _thieu_tru(nc, ma)
            return (None, f"cung {x.cung}: không có trụ {thieu} để xét 庚格") if thieu else (False, f"cung {x.cung}: không có 庚格")
        return mot(nc, vai, A, kiem, ten, "L4D-HC-13")
    if loai == "cach_o":   # ("cach_o", A, mã L4, tên): cung của A có cách L4 mã trong tập (「乘甲辰壬」 = 庚加壬 上格 L4D-HC-08)
        _, A, ma, ten = dk

        def kiem(x):
            co = [c for c in nc.cach_cuc[x.cung] if c.quy_tac in ma]
            return (True, f"cung {x.cung}: " + ", ".join(dict.fromkeys(f"{c.ten} [{c.quy_tac}]" for c in co))) if co else                 (False, f"cung {x.cung}: không có " + "/".join(ma))
        return mot(nc, vai, A, kiem, ten, ma[0])
    if loai == "cung_yt":   # ("cung_yt", A, "宫克" | "克宫", tên): hành cung của A với hành của chính A (can / sao) — 竖看
        _, A, qh, ten = dk   # 「六庚落宫克六庚」 = 宫克; 「六庚克落宫」, 「天辅…克下落之宫」 = 克宫

        def kiem(x):
            h = _hanh_yt(x)
            if h is None:
                return None, f"{mo_ta(x)}: không có hành riêng"
            hc = HANH_CUNG[x.cung]
            ok = (KHAC[hc] == h) if qh == "宫克" else (KHAC[h] == hc)
            return ok, f"{mo_ta(x)} ({h}) với cung {x.cung} ({hc}): " + ("cung khắc" if KHAC[hc] == h else "khắc cung" if KHAC[h] == hc
                                                                         else "không khắc nhau")
        return mot(nc, vai, A, kiem, ten, "L5D-QH-02")
    if loai == "thien_dia":   # ("thien_dia", A, qh, tên): ở cung của A, can thiên bàn với can địa bàn (cặp theo tầng, 4c `_cap`)
        _, A, qh, ten = dk     # qh: 天克地 · 地克天 · 天生地 · 地生天 · 相生 · 相克 (「上下相生」, 「天盘克地盘」)

        def kiem(x):
            bc = []
            for t, d in _cap(nc.ban[x.cung]):
                r = D.quan_he_hanh(HANH_CAN[t], HANH_CAN[d])
                bc.append(f"thiên {t} ({HANH_CAN[t]}) với địa {d} ({HANH_CAN[d]}): {r}")
                if r in _QH[qh]:
                    return True, f"cung {x.cung}: " + bc[-1]
            return False, f"cung {x.cung}: " + ("; ".join(bc) or "không có cặp can")
        return mot(nc, vai, A, kiem, ten, "L5D-QH-02")
    return None


# ---- Mục xem mới ----
def _tuong(nc, p: int) -> str:
    o, dong = nc.ban[p], bool(nc.thang) and nc.thang[1] in MUA_DONG
    ra = []
    for s in (o.thien_sao, o.thien_sao_ky):
        if s and s in TUONG_SAO:
            ra.append(f"天{s} {TUONG_SAO[s]}")
        if s and dong and s in TUONG_SAO_DONG:
            ra.append(f"天{s} {TUONG_SAO_DONG[s]}")
    if o.mon in TUONG_MON:
        ra.append(f"{o.mon}门 {TUONG_MON[o.mon]}")
    ra += [f"{c} {TUONG_CAN[c]}" for c in (o.thien_can, o.thien_can_ky) if c]
    if o.thien_than in TUONG_THAN:
        ra.append(f"{o.thien_than} {TUONG_THAN[o.thien_than]}")
    return f"cung {p}: " + ("; ".join(ra) or "không có tượng")


def xem(nc, m, x, vai: dict, vt: dict):
    if x.ham == "duoi_canh":   # 「庚下之干」: can địa bàn cùng tầng dưới 庚 thiên bàn (cặp theo tầng, 4c `_cap`)
        return tuple(f"庚 ở cung {v.cung}: can địa bàn dưới 庚 " + "".join(d for t, d in _cap(nc.ban[v.cung]) if t == "庚")
                     for v in nc.vi_tri("can:庚"))
    if x.ham == "tuong_tt":   # bảng tượng thời tiết theo từng cung (TKCM tr.pdf 391)
        return tuple(_tuong(nc, p) for p in (1, 8, 3, 4, 9, 2, 7, 6))
    if x.ham == "chi_gio":   # 「巳时可看巽4宫」 (KNCM tr.pdf 430): cung của chi giờ và tượng ở đó
        p = 2 if nc.gio[1] in "未申" else {c: q for q, cs in CUNG_CHI.items() for c in cs}[nc.gio[1]]
        return (f"giờ {nc.gio} (chi {nc.gio[1]}) xem cung {p} — " + _tuong(nc, p),)
    if x.ham == "vs_cap":   # vượng suy cung theo tháng của từng vai và quan hệ hành cung với vai đầu
        a, *bs = x.vai
        ra = []
        for t in x.vai:
            for v in D.vi_tri_vai(nc, vai, t):
                vs = [s.ten for s in nc.trang_thai[v.cung] if s.doi_tuong == "cung" and s.quy_tac == "L3D-VS-01"]
                ra.append(f"{t} ({v.yeu_to}) ở cung {v.cung}: " + ("/".join(vs) or "không có trụ tháng") + " theo tháng")
        for b in bs:
            for va in vt[a]:
                for vb in D.vi_tri_vai(nc, vai, b):
                    r = "同宫" if va.cung == vb.cung else D.quan_he_hanh(HANH_CUNG[vb.cung], HANH_CUNG[va.cung])
                    ra.append(f"{b} cung {vb.cung} với {a} cung {va.cung}: {r}")
        return tuple(ra)
    if x.ham == "gan_xa":   # 「与值符近，则雨速，远则雨迟」: cung của sao mưa và cung 值符 (sách không định nghĩa gần / xa)
        tf = [v.cung for v in nc.vi_tri("值符")]
        return tuple(f"{t} ({v.yeu_to}) ở cung {v.cung}; 值符 ở cung {', '.join(map(str, tf))}"
                     + ("; cùng cung" if v.cung in tf else "; đối xung" if doi_xung(v.cung) in tf else "")
                     for t, ds in vt.items() for v in ds)
    return None


# ---- Khai mục ----
def dang_ky(mod) -> list:
    """Gắn điều kiện, vị trí, mục xem mới vào khung và trả danh sách MucDB của lượt 4d (gọi từ l5_duong_ban_dung_than)."""
    global D
    D = mod
    D.DK_THEM.append(dieu_kien)
    D.VT_THEM.append(_vt)
    D.XEM_THEM.append(xem)
    C, MucDB, XemDB, H, V = D.C, D.MucDB, D.XemDB, D.H, D.V
    CAT_TINH, HUNG_TINH, VUONG, SUY = D.CAT_TINH, D.HUNG_TINH, D.VUONG, D.SUY

    def ko(d, ten):
        return ("khong_co", d, ten)

    def sinh(a, b):
        return ("cung", "生", a, b)

    def khac(a, b):
        return ("cung", "克", a, b)

    def bh(a, b):
        return ("cung", "比和", a, b)

    def tuong_sinh(a, b, ten):   # 「相生」: chiều nào cũng được (như 4a M3)
        return (H, [sinh(a, b), sinh(b, a)], ten)

    def khong(A):   # 「空亡」: tuần trụ giờ (QUYET_DINH 4c H3)
        return ("khong_gio", A, f"{A}空亡")

    def sao_vs(A, tap, ten):   # vượng suy của sao theo tháng (sơ đồ chín sao TKCM tr.pdf 137–138), như 4b R4
        return ("sao_vs", A, frozenset(tap), ten)

    ds = []

    # ======================= 体育竞赛 (+ 竞争评比) TKCM tr.pdf 370; KNCM tr.pdf 200–201, 343–347, 432–433 =======================
    K = "KNCM"
    ds.append(MucDB(
        "DB-TJ", "体育竞赛预测", "Thi đấu thể thao, cạnh tranh", 370,
        {"主队": ("地盘时干",), "客队": ("时干",), "裁判": ("值符",), "器械": ("can:庚",), "金牌天": ("can:辛",),
         "金牌地": ("dia_can:辛",), "指导": ("mon:景",)}, (
            C("L5D-TJ-01", [khac("主队", "客队"), VUONG("主队")], "主队胜", "地盘日干宫克天盘日干宫", 201,
              "KNCM tr.pdf 201 「地盘日干宫克天盘日干宫，而且未月，八宫土旺…主队胜」; 旺相 = cung theo tháng (KNCM tr.pdf 433)", sach=K),
            C("L5D-TJ-02", [khac("客队", "主队"), VUONG("客队")], "客队胜", "今旺相之金去克休囚之木", 433,
              "KNCM tr.pdf 433 (lời giải đáp của tác giả) 「今旺相之金去克休囚之木，自然是客队胜」", sach=K),
            C("L5D-TJ-03", [sinh("主队", "客队")], "主队泄气，对客队有利", "即主队生客队", 433, "KNCM tr.pdf 433 「坎宫之水生巽宫之木，即主队生客队，"
              "主队泄气，对客队有利」", sach=K),
            C("L5D-TJ-04", [sinh("客队", "主队")], "生助地盘时干宫…主队胜", "又生助地盘时干宫", 200,
              "KNCM tr.pdf 200 mục (5) 「天盘日干生地盘日干宫，结论也应该是：主队胜」 (không gộp điều kiện khác); tr.pdf 200 mục (4), 201 "
              "「天盘时干宫生地盘时干宫。结论也是：主队胜」", sach=K),
            C("L5D-TJ-05", [bh("主队", "客队")], "不分胜负", "地盘时干、天盘时干同宫比和，不分胜负", 372,
              "「同宫」 là chữ sách (TKCM tr.pdf 372 ví dụ 2, 伏吟局 hai bên cùng cung); hai cung khác nhau cùng hành (2–8, 3–4, 6–7) là suy rộng "
              "theo TKCM tr.pdf 374 (cung 3 và 4 cùng Mộc → 不分胜负) — QUYET_DINH 4d D21"),
            C("L5D-TJ-06", [("dong_cung", "主队", "裁判")], "与值符同宫，说明裁判对我方有利", "说明裁判对我方有利", 371,
              "bàn 问事局 (主队 = 地盘时干) câu LUÔN ÁP theo cấu trúc bàn, không phân biệt giữa các bàn (QUYET_DINH 4d D19): Chuyển Bàn đặt 值符 lên cung của can giờ địa bàn — đúng ví dụ KNCM tr.pdf 200 "
              "(tác giả vẫn nêu), TKCM tr.pdf 371 ví dụ 1, KNCM tr.pdf 200 「与裁判同宫，说明对该队有利」; với 事发局 (主队 = 地盘日干) thì "
              "không luôn áp"),
            C("L5D-TJ-07", [("dong_cung", "客队", "裁判")], "与裁判同宫，说明对该队有利", "与裁判同宫，说明对该队有利", 200,
              "đối xứng TJ-06 (tôi tự chọn): KNCM tr.pdf 200 nói 「对该队有利」 cho đội cùng cung 值符; ở 问事局 客队 chỉ cùng cung 值符 khi "
              "phục ngâm (giờ Giáp)", sach=K),
            C("L5D-TJ-08", [khong("主队")], "落空亡…难免有失误之处", "在比赛过程中难免有失误之处", 347,
              "KNCM tr.pdf 347 (地盘丁 = 主队, 巽4宫落空亡); 空亡 theo tuần giờ (QUYET_DINH 4c H3)", sach=K),
            C("L5D-TJ-09", [khong("客队")], "所落坎宫逢空亡，不吉", "所落坎宫逢空亡，不吉", 200,
              "KNCM tr.pdf 200 天盘时干庚 (客队) 「甲寅旬中子、丑空」 = tuần của giờ 庚申", sach=K),
            C("L5D-TJ-10", [khac("金牌地", "金牌天")], "地盘胜，即主队胜", "所以地盘胜，即主队胜", 371,
              "TKCM tr.pdf 371 ví dụ 1 「地盘辛在兑7宫属金，天盘辛落巽4宫属木，金克木，所以地盘胜」; KNCM tr.pdf 347 「地盘克天盘，也主…胜」 (主队)"),
            C("L5D-TJ-11", [sinh("金牌天", "金牌地")], "天辛生地辛，结论也是：主队夺得金牌", "天辛生地辛", 201, sach=K),
            C("L5D-TJ-12", [khac("金牌天", "金牌地"), SUY("金牌天"), VUONG("金牌地")], "天盘辛克不动地盘辛…主队胜",
              "天盘辛克不动地盘辛", 200, "KNCM tr.pdf 200 「虽然木克土，但未月坤宫当令，土旺木囚，天盘辛克不动地盘辛」. Thiên 辛 khắc địa 辛 mà "
              "thiên 辛 không suy: sách không có lời (không lập câu)", sach=K),
            C("L5D-TJ-13", [("dong_cung", "主队", "指导")], "上乘景门，景门为技术指导，说明我队教练指导有方", "说明我队教练指导有方", 371,
              "TKCM tr.pdf 371 ví dụ 1 (主队 = 地盘时干); KNCM tr.pdf 200 「又临景门…景门落三宫受生，为旺相，说明技术指导好」 thêm vế môn "
              "được cung sinh — máy xét cùng cung, quan hệ môn–cung hiện ở bằng chứng L3"),
            C("L5D-TJ-14", [("dong_cung", "客队", "指导")], "上乘景门，景门为技术指导，说明该队教练指导有方", "说明我队教练指导有方", 371,
              "đối xứng TJ-13 (tôi tự chọn)"),
            C("L5D-TJ-15", [khac("指导", "客队")], "景门…克…所在宫…对客队不利", "景门为技术指导，落", 347,
              "KNCM tr.pdf 347 「景门为技术指导，落艮8宫，克…(客队) 所在坎1宫…对… (客队) 不利」", sach=K),
            C("L5D-TJ-16", [khac("指导", "主队")], "景门…克…所在宫…对主队不利", "景门为技术指导，落", 347, "đối xứng TJ-15", sach=K),
            C("L5D-TJ-17", [("phuc_ngam", ("sao",))], "主迟，利主不利客", "伏吟，主迟，利主不利客", 343,
              "KNCM tr.pdf 343 「九星六仪伏吟」: sao phục ngâm (sách không nói môn — phản biện 4d mục 2)", sach=K),
            C("L5D-TJ-18", [("phan_ngam", ("sao",)), ("phan_ngam", ("mon",))], "主比赛速度快，成败易分", "主比赛速度快，成败易分", 345,
              "KNCM tr.pdf 345 「八门、九星都反吟」: cả sao lẫn môn phản ngâm (phản biện 4d mục 1); phản chứng TKCM tr.pdf 374 (hai môn phản ngâm, "
              "「胜负也不明显」) ghi ở QUYET_DINH 4d D20", sach=K),
            C("L5D-TJ-19", [khac("主队", "指导")], "景门…受…所在宫之克，对…有利", "所在翼4宫之克", 347,
              "KNCM tr.pdf 347 「景门…受… (主队) 所在巽4宫之克，对… (主队) 有利」 (OCR 翼 = 巽): cung đội khắc cung 景门 → lợi cho đội đó", sach=K),
            C("L5D-TJ-20", [khac("客队", "指导")], "景门…受…所在宫之克，对…有利", "所在翼4宫之克", 347, "đối xứng TJ-19", sach=K),
            C("L5D-TJ-21", [("xung", "主队", "客队"), VUONG("主队"), SUY("客队")], "旺相之宫直接对冲…死绝之宫，说明…必胜", "宫直接对冲", 345,
              "KNCM tr.pdf 345 「代表裁判和… (主队) 的旺相之乾6宫直接对冲代表… (客队) 的死绝之巽4宫，说明…必胜」 (主队 xung 客队); "
              "旺相 / 休囚 = cung theo tháng", sach=K),
            C("L5D-TJ-22", [("xung", "主队", "客队"), VUONG("客队"), SUY("主队")], "旺相之宫直接对冲…死绝之宫，说明…必胜 (客队)",
              "宫直接对冲", 345, "đối xứng TJ-21 (tôi tự chọn)", sach=K),
            C("L5D-TJ-23", [VUONG("主队")], "月令…生助…时令对我有利", "时令对我有利", 371, "TKCM tr.pdf 371 「8宫属土…月令巳火生助艮土，时令对我有利」"),
            C("L5D-TJ-24", [VUONG("客队")], "时令对该队有利", "时令对我有利", 371, "đối xứng TJ-23 (tôi tự chọn)"),
            C("L5D-TJ-25", [SUY("客队")], "火旺金死，说明时令对客队不利", "说明时令对客队不利", 371, "TKCM tr.pdf 371 (客队 cung 7 tháng 巳)"),
            C("L5D-TJ-26", [SUY("主队")], "时令对主队不利", "说明时令对客队不利", 371, "đối xứng TJ-25 (tôi tự chọn)"),
            C("L5D-TJ-27", [(H, [("tt", "主队", frozenset("死墓绝"), ("L3D-TS-02",), "死墓绝"),
                                 ("tt", "主队", frozenset({"入墓"}), ("L3D-NM-01", "L3D-NM-03"), "入墓")], "主队落死、墓、绝之地或入墓")],
              "为死地，不吉", "为死地，不吉", 200, "KNCM tr.pdf 200 「天盘时干庚落坎一宫为死地，不吉」, tr.pdf 201 「天盘时干丙落六宫为入墓」: "
              "12 trường sinh của can đội ở cung (L3D-TS-02) hoặc nhập mộ (không tính 入库); áp cho bên nào gặp", sach=K),
            C("L5D-TJ-28", [(H, [("tt", "客队", frozenset("死墓绝"), ("L3D-TS-02",), "死墓绝"),
                                 ("tt", "客队", frozenset({"入墓"}), ("L3D-NM-01", "L3D-NM-03"), "入墓")], "客队落死、墓、绝之地或入墓")],
              "为死地，不吉", "为死地，不吉", 200, sach=K),
            C("L5D-TJ-29", [("phan_ngam", ("sao",))], "九星反吟利客", "又九星反吟利客", 434,
              "KNCM tr.pdf 434 (ví dụ 答疑, tác giả dùng làm lý do客队胜): chỉ sao phản ngâm (QUYET_DINH 4d D20, theo hai bên kiểm toán)", sach=K),
        ), "一般以地盘时干为主队", ("主队", "客队", "裁判"),
        xem=(XemDB("L5D-TJ-30", "以值符为裁判…以庚为比赛器械，以辛为金牌，景门为技术指导，综合判断输赢胜负", "tuong_cung",
                   ("裁判", "器械", "金牌天", "金牌地", "指导"), "以庚为比赛器械", 370),
             XemDB("L5D-TJ-31", "以其落宫的旺相休囚、格局好坏、生克关系来定输赢", "vs_cap", ("主队", "客队"), "格局好坏、生克关系来定", 370,
                   "vượng suy cung theo tháng của hai đội và quan hệ hành cung (客 với 主)"),
             XemDB("L5D-TJ-32", "以用事局测比赛，主要是以日干为用神，即以地盘日干为主队，天盘日干为客队", "vs_cap", ("主队", "客队"),
                   "即以地盘日干为主队", 432, "bàn lập theo giờ trận đấu (用事局 / 事发局) thì chọn 主队 = 地盘日干, 客队 = 日干 "
                   "(KNCM tr.pdf 201, 432); hiện lại hai đội theo vai đang chọn", sach=K)),
        vai_chon={"主队": (("地盘时干",), ("地盘日干",)), "客队": (("时干",), ("日干",))},
        vai_dong_bo=(("主队", "客队"),),
        ghi_chu="主队 / 客队 theo loại bàn: bàn lập theo giờ hỏi (问事局) → 地盘时干 / 天盘时干 (TKCM tr.pdf 370, KNCM tr.pdf 200; mặc định); "
                "bàn lập theo giờ trận đấu (事发局, 用事局) → 地盘日干 / 天盘日干 (KNCM tr.pdf 201, 432) — hai vai chọn cùng loại. Bên nào là "
                "chủ: đội gần nơi thi đấu (KNCM tr.pdf 343, 345), người dùng tự định. 竞争评比 (KNCM tr.pdf 348–356) dùng cùng phép "
                "(「按体育竞赛方法以地盘时干为主、天盘时干为客」, KNCM tr.pdf 356); 日干 = người hỏi, 时干 = việc theo L5 khung."))

    # ======================= 军事 TKCM tr.pdf 381–382 =======================
    P1, P2 = 381, 382
    ds.append(MucDB(
        "DB-JS", "军事胜负", "Thắng bại chiến sự", P1,
        {"主": ("值符",), "客": ("can:庚",), "景门": ("mon:景",), "惊门": ("mon:惊",), "我方": ("日干",), "敌方": ("时干",)}, (
            C("L5D-JS-01", [khac("主", "客")], "则主胜", "凡值符落宫克六庚落宫，则主胜", P1),
            C("L5D-JS-02", [khac("客", "主")], "客胜", "反之则客胜", P1, "「反之」 = 六庚落宫克值符落宫 (QUYET_DINH 4d)"),
            C("L5D-JS-03", [VUONG("主"), SUY("客")], "旺相者为胜，休囚者为负 (主胜)", "旺相者为胜", P1, "旺相 = cung theo tháng"),
            C("L5D-JS-04", [VUONG("客"), SUY("主")], "旺相者为胜，休囚者为负 (客胜)", "旺相者为胜", P1, "ảnh 「休囚者为负」 (OCR 休因)"),
            C("L5D-JS-05", [(H, [("mon_o", "主", frozenset("景惊")), tuong_sinh("景门", "主", "景门宫与主宫相生"),
                                 tuong_sinh("惊门", "主", "惊门宫与主宫相生")], "主宫得景、惊二门，或景、惊二门宫与主宫相生")],
              "则主胜", "或景、惊二门宫与主宫相生", P1, "「相生」 chiều nào cũng được (như 4a M3); 「得景、惊二门」 = một trong hai môn ở cung 主"),
            C("L5D-JS-06", [(H, [("mon_o", "客", frozenset("景惊")), tuong_sinh("景门", "客", "景门宫与客宫相生"),
                                 tuong_sinh("惊门", "客", "惊门宫与客宫相生")], "客宫得景、惊二门，或景、惊二门宫与客宫相生")],
              "则客胜", "反之，则客胜", P1, "「反之」 = như JS-05 cho bên khách (QUYET_DINH 4d)"),
            C("L5D-JS-07", [VUONG("主"), VUONG("客"), ("mon_o", "主", frozenset("景惊")), ("mon_o", "客", frozenset("景惊")),
                            ko((H, [khac("主", "客"), khac("客", "主")], ""), "不相克"), ko(("dong_cung", "主", "客"), "主客不同宫")],
              "其力相等，则两相恐惧，不战而退", "不战", P1, "「不相刑克」: xét 克 hai chiều (刑 giữa hai cung không có định nghĩa: không xét); 「俱得二门」 cần hai bên khác cung (cùng cung là "
              "JS-08); 「所乘皆旺相」 = cung theo tháng (phản biện 4d mục 11)"),
            C("L5D-JS-08", [("dong_cung", "主", "客")], "二家不分胜负", "则是主、客同宫，二家不分胜负", P1,
              "「六庚为值符」 (tuần 甲申: 值符 mang 庚) = 主客同宫; mọi bàn 主客 cùng cung đều tính"),
            C("L5D-JS-09", [tuong_sinh("主", "客", "主客相生")], "二家可能讲和", "二家可能讲和", P2),
            C("L5D-JS-10", [("co_cach_ban", ("L4D-HC-16",), "日干加庚 (飞干格)")], "则主胜", "日干加庚，则主胜", P2,
              "日干 thiên bàn trên 庚 địa bàn = 飞干格 (L4D-HC-16)"),
            C("L5D-JS-11", [("co_cach_ban", ("L4D-HC-15",), "庚加日干 (日格)")], "则客胜", "庚加日干，则客胜", P2,
              "庚 thiên bàn trên can ngày địa bàn = 日格 / 伏干格 (L4D-HC-15); không trừ 不格 (câu không nói 格 của ứng kỳ)"),
        ), "一般以值符落宫", ("主", "客"),
        xem=(XemDB("L5D-JS-30", "也可以日干为我方，以时干为敌方，来帮助判断胜负", "cap", ("我方", "敌方"), "也可以日干为我方", P2),
             XemDB("L5D-JS-31", "凡战阵又以景、惊二门主之", "tuong_cung", ("景门", "惊门"), "凡战阵又以景、惊二门主之", P1)),
        ghi_chu="主 (bị động, giữ) = 值符 (cung thần 值符 = cung sao Trực Phù, nơi Giáp tuần ẩn); 客 (chủ động, đánh) = 庚 thiên bàn. Chương "
                "gần chép cổ thư (CQ, Phi Bàn); máy áp lên Chuyển Bàn theo lời TKCM."))

    ds.append(MucDB(
        "DB-QB", "军事情报和信息", "Tin tức quân sự", P2, {"情报": ("mon:景",)}, (
            C("L5D-QB-01", [VUONG("情报"), ("dac_ky", "情报")], "为实信", "景门落宫旺相得奇为", P2),
            C("L5D-QB-02", [VUONG("情报"), ko(("dac_ky", "情报"), "不得奇")], "为诈信", "不得奇为诈信", P2,
              "「不得奇」 nằm trong vế 旺相 (QUYET_DINH 4d)"),
            C("L5D-QB-03", [(H, [khong("情报"), SUY("情报")], "空亡或休囚")], "为谣言", "空亡休囚为谣言", P2,
              "「空亡休囚」 = 空亡 hoặc 休囚 (QUYET_DINH 4d D12): ba câu chia tin thật / giả / đồn; 旺相 mà 空亡 thì hiện cả hai"),
        ), "以景门为用神", ("情报",)))

    ds.append(MucDB(
        "DB-ZB", "作战计划部署", "Kế hoạch tác chiến", P2,
        {"上级": ("值符",), "官长": ("mon:开",), "敌人": ("can:庚",)}, (
            C("L5D-ZB-01", [khac("敌人", "官长"), khac("上级", "官长"), ("tt", "官长", frozenset({"入墓"}), ("L3D-NM-04",), "开门休囚入墓"),
                            ko(("sao_o", "官长", CAT_TINH, "吉星"), "无吉星相助")],
              "则表示计划部署不当，损失惨重，招致上级批评拿问", "如果开门受庚和值符克制", P2,
              "「受庚和值符克制」 = cả hai khắc; 「休囚入墓」 = 入墓 của môn (L3D-NM-04: môn ở cung mộ và không 旺相 theo tháng); cần trụ tháng"),
            C("L5D-ZB-02", [sinh("上级", "官长"), khac("上级", "敌人")], "则表示计划部署得当，旗开得胜，会受到上级嘉奖提升",
              "如果值符生开门，而且", P2),
        ), "以值符为上级，开门为官长，庚为敌人", ("上级", "官长", "敌人")))

    # Bước 4 (3h): câu chọn người 「凡预测派遣何人为宜」 tách khỏi «kế hoạch tác chiến» thành mục riêng (Thủy Còi quyết A theo quyền anh
    # Dũng giao 16/12/2026; phiếu bao-cao/buoc-4 điểm 3h) — câu chọn người, không phán lợi hại của kế hoạch. Giữ mã câu L5D-ZB-03.
    ds.append(MucDB(
        "DB-PQ", "派遣何人", "Nên phái ai đi (chọn tướng)", P2,
        {"官长": ("mon:开",), "年命": ("年命",)}, (
            C("L5D-ZB-03", [("xung", "官长", "年命")], "即为应派之人", "从众将中找年命之干被开门所冲者", P2,
              "「凡预测派遣何人为宜」: máy nhận một năm sinh mỗi lần — chạy lần lượt cho từng người; 「冲」 = cung 开门 đối xung cung 年命"),
        ), "凡预测派遣何人为宜", ("官长",)))

    ds.append(MucDB(
        "DB-DR", "敌人来不来", "Giặc đến hay không", P2, {"敌": ("can:庚",)}, (
            C("L5D-DR-01", [("noi", "敌", "内盘")], "为来；如果贼已入境，…为不去", "六庚落内四宫为来", P2,
              "内四宫 / 外四宫 = 内盘 / 外盘 theo độn (L3D-NN-01, TKCM tr.pdf 179); hai lời cùng điều kiện (giặc chưa / đã vào cảnh)"),
            C("L5D-DR-02", [("noi", "敌", "外盘")], "为不来；如果贼已入境，…为去", "落外四宫为不来", P2),
            C("L5D-DR-03", [("co_cach_ban", ("L4D-HC-06",), "太白入荧")], "主贼来", "又太白入荧主贼来", P2, "太白入荧 = 庚加丙 (L4D-HC-06)"),
            C("L5D-DR-04", [("co_cach_ban", ("L4D-HC-05",), "荧入太白")], "主贼去", "荧入太白主贼去", P2, "荧入太白 = 丙加庚 (L4D-HC-05)"),
            C("L5D-DR-05", [("cung_yt", "敌", "宫克", "六庚落宫克六庚")], "表示贼安营不稳，自惊而退", "表示贼安营不稳", P2,
              "hành cung khắc Kim của 庚 = cung Hỏa (9)"),
            C("L5D-DR-06", [("cung_yt", "敌", "克宫", "六庚克落宫"),
                            (H, [("than", "敌", frozenset("玄白")), ("sao_o", "敌", frozenset("蓬"), "天蓬")], "再乘玄武、天蓬或白虎")],
              "则必然大战一场", "则必然大战一场", P2, "Kim khắc cung Mộc (3, 4)"),
            C("L5D-DR-07", [("than", "敌", frozenset("天"))], "大张声势，鸣鼓而进", "大张声势", P2,
              "「乘九天」 xét riêng, không cần 六庚克落宫 (QUYET_DINH 4d)"),
            C("L5D-DR-08", [("than", "敌", frozenset("地"))], "则偃旗息鼓而来", "旗息鼓而来", P2),
        ), "以六庚为用神", ("敌",),
        xem=(XemDB("L5D-DR-30", "庚下之干即为敌人的来去时间", "duoi_canh", ("敌",), "庚下之干即为敌人的来去时间", P2,
                   "mốc ngày / giờ của can: ứng kỳ L5 khung"),)))

    ds.append(MucDB(
        "DB-GC", "攻城", "Đánh thành", P2, {"攻": ("can:庚",), "庚星": ("@庚星",), "守营": ("地盘sao:禽",)}, (
            C("L5D-GC-01", [sao_vs("庚星", "旺相", "六庚乘旺相星"), ("mon_o", "攻", frozenset("开")),
                            ("cung_la", "攻", frozenset({2}), "加中五宫")], "其城必克", "其城必克", P2,
              "「乘旺相星」: sao đi cùng 庚, vượng suy theo tháng (sơ đồ chín sao, như 4b R4); 「加中五宫」: 庚 ở Khôn 2 (R17)"),
            C("L5D-GC-02", [VUONG("守营"), ("cat_mon", "守营")], "其守将可擒", "其守将可擒", P2,
              "「地盘天禽所乘之宫」: 天禽 gốc Trung 5 gửi Khôn 2 → cung 2; 旺相 = cung theo tháng; 吉门 = 开休生"),
            C("L5D-GC-03", [SUY("守营"), ko(("cat_mon", "守营"), "无吉门")], "守将必死", "守将必死", P2,
              "「反之」 = đối xứng: 休囚 và không 吉门 (QUYET_DINH 4d D18, như D2 cùng chương 军事)"),
        ), "以六庚为攻者，以天禽为守者", ("攻", "守营")))

    ds.append(MucDB(
        "DB-SC", "守城", "Giữ thành", P2, {"守": ("sao:禽",), "蓬": ("sao:蓬",), "庚": ("can:庚",)}, (
            C("L5D-SC-01", [("mon_o", "守", frozenset("休生杜景")), VUONG("守"), ("can_o", "守", frozenset("丙"), "有六丙")],
              "其城不破", "其城不破", P2, "天禽 thiên bàn đi cùng 天芮 (cung 天芮); 旺相 = cung theo tháng"),
            C("L5D-SC-02", [ko(("mon_o", "守", frozenset("休生杜景")), "无吉门"), SUY("守"), ("mon_o", "守", frozenset("开"), "犯开门"),
                            ("dong_cung", "蓬", "庚"), ("cung_la", "蓬", frozenset({2}), "天蓬乘六庚加入中宫")],
              "则不守", "加入中宫，则不守", P2,
              "「吉门」 ở đây = bốn môn câu trên (休生杜景), nên 「无吉门…再犯开门」 không mâu thuẫn; 「加入中宫」 = Khôn 2 (QUYET_DINH 4d)"),
        ), "以天禽为守者，以天蓬、六庚为攻者", ("守", "蓬", "庚")))

    # ======================= 天时气象 TKCM tr.pdf 391–392; KNCM tr.pdf 428–431 =======================
    P1, P2 = 391, 392

    def mua(sao, cung, can="壬癸"):   # 「天蓬星乘壬、癸二干，游于一三七宫」 (hoặc 天柱): sao mang can thiên bàn 壬 / 癸 và ở cung trong tập
        return H, [(V, [("can_o", s, frozenset(can), f"天{s}乘{can}"), ("cung_la", s, frozenset(cung), f"天{s}游于{''.join(map(str, sorted(cung)))}")],
                    f"天{s}乘{can}游于{''.join(map(str, sorted(cung)))}宫") for s in sao]

    def mua_dk(sao, cung, can="壬癸"):
        h, con = mua(sao, cung, can)
        return (h, con, "或".join(c[2] for c in con))

    ds.append(MucDB(
        "DB-TS", "天时气象预测", "Thời tiết", P1,
        {"英": ("sao:英",), "辅": ("sao:辅",), "蓬": ("sao:蓬",), "柱": ("sao:柱",), "心": ("sao:心",), "日干": ("日干",),
         "时干": ("时干",), "值符": ("值符",)}, (
            C("L5D-TS-01", [sao_vs("英", "旺相", "天英星乘旺相"),
                            (H, [("cung_la", "英", frozenset({3, 4}), "落三、四宫"), khac("英", "日干"), khac("英", "时干")],
                             "落三、四宫，或克日、时二干")], "主晴天", "主晴天", P2,
              "「乘旺相」: vượng suy của sao theo tháng (QUYET_DINH 4d; ví dụ TKCM tr.pdf 393 「未月…为旺」); 「克日、时二干」: khắc cung "
              "日干 hoặc cung 时干 (QUYET_DINH 4d)"),
            C("L5D-TS-02", [sao_vs("辅", "旺相", "天辅星乘旺相"),
                            (H, [("cung_la", "辅", frozenset({9}), "落离九宫"), ("cung_yt", "辅", "克宫", "克下落之宫"),
                                 khac("辅", "日干"), khac("辅", "时干")], "落离九宫，或克下落之宫，或克日、时二干")],
              "主风晴", "主风晴", P2, "「克下落之宫」: hành Mộc của 天辅 khắc hành cung (cung Thổ 2, 8)"),
            C("L5D-TS-03", [mua_dk("蓬柱", {1, 3, 7})], "主雨", "游于一三七宫，主雨", P2),
            C("L5D-TS-04", [mua_dk("蓬柱", {1, 3, 7}, "壬")], "乘壬，主大雨", "主大雨", P2, "ảnh 「乘壬」 (OCR 王)"),
            C("L5D-TS-05", [mua_dk("蓬柱", {1, 3, 7}, "癸")], "乘癸，主小雨", "乘癸，主小雨", P2),
            C("L5D-TS-06", [mua_dk("蓬柱", {1, 3, 7}), ("thien_dia", "英", "天克地", "天英落宫天盘之干克地盘之干"),
                            ("thien_dia", "辅", "天克地", "天辅落宫天盘之干克地盘之干")], "必然风雨雷电交作", "必然风雨雷电交作", P2,
              "「同时」: cùng với câu mưa TS-03 và cả hai cung 英, 辅 (thiên can khắc địa can, cặp theo tầng). CHẾT trong Chuyển Bàn: điều kiện chỉ "
              "phụ thuộc bàn, quét đủ 1.080 bàn không bàn nào có (kể cả lấy mưa cung 4, 6 của KNCM); giữ đúng chữ, không nới thành "
              "「một trong hai」 (120 lượt) — QUYET_DINH 4d D16"),
            C("L5D-TS-07", [mua_dk("蓬柱", {2})], "主密云不雨", "主密云不雨", P2, "「游于坤二宫」 (Trung 5 tính ở Khôn 2)"),
            C("L5D-TS-08", [ko(mua_dk("蓬柱", {1, 3, 7}), "游于一三七宫之星不乘壬癸"),
                            (H, [("cung_la", "蓬", frozenset({1, 3, 7}), "天蓬游于一三七宫"), ("cung_la", "柱", frozenset({1, 3, 7}), "天柱游于一三七宫")],
                             "游于一三七宫")], "即使游于一三七宫，也不下雨", "即使游于一三七宫", P2,
              "có sao ở 1, 3, 7 và mọi sao 蓬 / 柱 đang ở 1, 3, 7 đều không mang 壬 / 癸 (đúng phần bù của TS-03 trong các bàn có sao ở 1, 3, 7; "
              "QUYET_DINH 4d D6 (c))"),
            C("L5D-TS-09", [("thang", MUA_DONG, "冬月"), mua_dk("心柱", {6, 7})], "主雪", "冬月，天心、天柱二星乘", P2,
              "冬月 = tháng 亥, 子, 丑 (tôi tự chọn theo chi tháng)"),
            C("L5D-TS-10", [mua_dk("蓬柱", {4, 6})], "落入四、六宫也应该主雨", "也应该主雨", 430,
              "KNCM tr.pdf 430: tác giả đề xuất thêm 「我认为…不仅落入一、三、七宫主雨，落入四、六宫也应该主雨」 (古籍 chỉ 1, 3, 7); "
              "KNCM tr.pdf 431 tác giả tự nói phép đoán thời tiết bằng kỳ môn không chuẩn, không có kinh nghiệm thực hành", sach="KNCM"),
        ), "以九星为主，兼看天干、八门、八神及其落宫状况", ("英", "辅", "蓬", "柱"),
        xem=(XemDB("L5D-TS-30", "一般以天英星为火神，主晴…腾蛇主闪电虹霓，等等", "tuong_tt", (), "主闪电虹霓", P1,
                   "bảng tượng sao / môn / can / thần → thời tiết; 天心、天柱 主雪 chỉ hiện trong tháng 亥子丑"),
             XemDB("L5D-TS-31", "与值符近，则雨速，远则雨迟", "gan_xa", ("蓬", "柱"), "与值符近，则雨速", P2,
                   "sách không định nghĩa gần / xa: hiện cung"),
             XemDB("L5D-TS-32", "巳时可看巽4宫", "chi_gio", (), "4宫中有癸水", 430, "KNCM tr.pdf 430 (lời giải đáp): xem cung của chi giờ",
                   sach="KNCM")),
        ghi_chu="Tác giả (TKCM tr.pdf 391) không đưa đoán thời tiết vào nghiên cứu, chỉ chép kinh nghiệm cổ thư; KNCM tr.pdf 428–431 tác giả "
                "nói 「测不准是不奇怪的」 và không có kinh nghiệm thực hành. Bàn chỉ đại diện thời tiết nơi hỏi (KNCM tr.pdf 430)."))

    def hai_ben(f, ten, noi=H):   # 「天蓬、休门…」: mỗi bên (cung 天蓬, cung 休门) xét đủ các vế của mình, không trộn hai cung
        return (noi, [f("天蓬"), f("休门")], ten)

    ds.append(MucDB(
        "DB-HS", "测河水消涨", "Nước sông lên xuống", P2, {"天蓬": ("sao:蓬",), "休门": ("mon:休",)}, (
            C("L5D-HS-01", [hai_ben(lambda A: (V, [VUONG(A), ("dac_ky", A)], f"{A}乘旺相气而得三奇"), "天蓬、休门乘旺相气而得三奇")],
              "水虽涨，不至泛滥", "不至泛滥", P2, "「乘旺相气」 = cung theo tháng; một trong hai bên đủ (QUYET_DINH 4d)"),
            C("L5D-HS-02", [hai_ben(lambda A: (V, [VUONG(A), ("canh_o", A, f"{A}值庚格")], f"{A}乘旺相气而值庚格"),
                                    "天蓬、休门乘旺相气而值庚格")], "主河水壅塞泛滥涨满", "主河水", P2,
              "「值庚格」: cung có 庚格 (庚 thiên trên can năm / tháng / ngày / giờ địa, L4D-HC-13…17); ảnh 「壅塞」 (OCR 「雍塞」)"),
            C("L5D-HS-03", [hai_ben(lambda A: (V, [VUONG(A), ("canh_o", A, f"{A}值庚格"), ("cach_o", A, ("L4D-HC-08",), "乘甲辰壬 (庚加壬 上格)"),
                                                  ("than", A, frozenset("蛇"))], f"{A}值庚格又乘甲辰壬带腾蛇"),
                                    "再乘甲辰壬带腾蛇")], "则洪水肆虐为害", "则洪水肆虐为害", P2,
              "「甲辰壬」 = 壬 địa bàn: TKCM tr.pdf 146 「天盘甲申庚加地盘甲辰壬，即庚加壬，为上格」 → 「乘甲辰壬」 = cung có 上格 (庚加壬, "
              "L4D-HC-08) (QUYET_DINH 4d D17). Hiếm: 2 / 1.080 bàn có 庚加壬 + 腾蛇 ở cung 天蓬 / 休门; quét 3.240 lượt không áp (CHẾT trong bộ "
              "quét), đổi trụ ngày thì áp (40 / 360)"),
            C("L5D-HS-04", [hai_ben(lambda A: ("cung_la", A, frozenset({2, 8}), f"{A}落于二、五、八宫"), "天蓬、休门落于二、五、八宫")],
              "水被土克，洪水立消，或无水", "洪水立消", P2, "Trung 5 tính ở Khôn 2"),
            C("L5D-HS-05", [hai_ben(lambda A: (V, [ko(("canh_o", A, f"{A}值庚格"), "不乘庚格"),
                                                  ko(("cach_o", A, ("L4D-HC-08",), ""), "不乘甲辰壬")], f"{A}不乘庚格与甲辰壬"),
                                    "天蓬、休门不乘庚格与甲辰壬", V)], "水虽旺发，也不会决堤出岸", "也不会决堤出岸", P2,
              "cả hai bên đều không có 庚格 có hiệu lực và không có 上格 (庚加甲辰壬) (lời trấn an: đòi cả hai; QUYET_DINH 4d D8, D17)"),
        ), "测河水消涨，以天蓬、休门为用神而判断", ("天蓬", "休门")))

    # ======================= 地理环境 TKCM tr.pdf 399–400 =======================
    P1, P2 = 399, 400
    CAT5 = lambda A: [("dac_ky", A), ("cat_mon", A), ("sao_o", A, CAT_TINH, f"{A}宫吉星"), ("cat_than", A), ("cat_cach", A)]  # noqa: E731
    HUNG4 = lambda A: [("hung_mon", A), ("sao_o", A, HUNG_TINH, f"{A}宫凶星"), ("than", A, HUNG_THAN), ("hung_cach", A)]  # noqa: E731
    ds.append(MucDB(
        "DB-DL", "地理环境预测", "Đất ở, nhà ở", P1,
        {"人": ("日干",), "住宅": ("时干",), "房屋": ("mon:生",), "地皮": ("mon:死",), "新宅": ("值符",), "旧宅": ("值使",)}, (
            C("L5D-DL-01", CAT5("住宅") + [VUONG("住宅"), sinh("住宅", "人")], "则为最佳住宅，此居住环境对人最为有利", "则为最佳住宅", P1,
              "「临三奇吉门吉星吉神吉格」 = cả năm (như 4c H2); 「乘旺相」 = cung theo tháng"),
            C("L5D-DL-02", [ko((V, [("dac_ky", "住宅"), ("cat_mon", "住宅")], ""), "不临三奇吉门")] + CAT5("住宅")[2:]
              + [VUONG("住宅"), sinh("住宅", "人")], "也为较好住宅", "也为较好住宅", P1, "「不临三奇吉门」 = không đủ cả 三奇 lẫn 吉门 (thiếu ít nhất một; QUYET_DINH 4d D9)"),
            C("L5D-DL-03", [(H, CAT5("住宅"), "时干所临有吉"), (H, HUNG4("住宅"), "有凶"),
                            ko((V, CAT5("住宅"), ""), "không đủ năm thứ tốt"), ko((V, HUNG4("住宅"), ""), "không đủ bốn thứ xấu"),
                            ko((V, CAT5("住宅")[2:] + [VUONG("住宅"), sinh("住宅", "人")], ""), "không thuộc 较好住宅 (DL-02)")],
              "则为一般住宅", "则为一般住宅", P1,
              "ảnh 「有吉有凶」 (OCR mất 凶): có ít nhất một thứ tốt và một thứ xấu, không đủ cả năm thứ tốt (DL-01) hay cả bốn thứ xấu "
              "(DL-04). Mức giữa của thang bốn mức nên áp ở phần lớn bàn (đúng ý sách)"),
            C("L5D-DL-04", HUNG4("住宅") + [khac("住宅", "人")], "自然就是大凶之宅了", "自然就是大凶之宅了", P1,
              "「临凶门、凶星、凶神、凶格」 = cả bốn (như 4c H2)"),
        ), "一般以日干为人，以时干为住宅", ("人", "住宅"),
        xem=(XemDB("L5D-DL-30", "测阳宅，一般以生门为房屋，以死门为地皮（宅基），再以其旺相休囚，与日干的生克关系来判断其优劣", "vs_cap",
                   ("人", "房屋", "地皮"), "一般以生门为房屋", P1),
             XemDB("L5D-DL-31", "又以值符为新宅，以值使为旧宅", "tuong_cung", ("新宅", "旧宅"), "又以值符为新宅", P1),
             XemDB("L5D-DL-32", "具体吉凶，再根据星、门、宫等的生克关系来具体分析", "tuong_cung", ("住宅",), "具体吉凶，再根据星", P1))))

    ds.append(MucDB(
        "DB-YZ", "测阴宅", "Mộ phần (âm trạch)", P1, {"墓": ("mon:死",)}, (
            C("L5D-YZ-01", [("cat_than", "墓"), ("sao_o", "墓", CAT_TINH, "吉星"), ("dac_ky", "墓"),
                            ("thien_dia", "墓", "相生", "上下相生")], "吉", "上下相生者吉", P2,
              "「上下」 = can thiên bàn / can địa bàn ở cung 死门 (cặp theo tầng), chiều nào cũng được (QUYET_DINH 4d)"),
            C("L5D-YZ-02", [("than", "墓", HUNG_THAN), ("sao_o", "墓", HUNG_TINH, "凶星"), ko(("dac_ky", "墓"), "不得奇"),
                            ("thien_dia", "墓", "相克", "上下相克")], "凶", "凶神凶星不得奇且上下相", P2),
            C("L5D-YZ-03", [("thien_dia", "墓", "天克地", "天盘克地盘")], "对死者不利", "天盘克地盘，对死者不利", P2,
              "死门落宫地盘为死者，天盘为生者"),
            C("L5D-YZ-04", [("thien_dia", "墓", "地克天", "地盘克天盘")], "对生者不利", "地盘克天盘，对生者不利", P2),
            C("L5D-YZ-05", [("cung_la", "墓", frozenset({2, 8, 9}), "死门落二、五、八、九宫")], "为吉", "九宫为吉", P2, "Trung 5 tính ở Khôn 2"),
            C("L5D-YZ-06", [("cung_la", "墓", frozenset({6, 7}), "落六、七宫")], "次吉", "七宫次吉", P2),
            C("L5D-YZ-07", [("cung_la", "墓", frozenset({1, 3, 4}), "落一、三、四宫")], "不吉", "四宫不吉", P2, "ảnh 「落一、三、四宫」 (OCR mất 一)"),
        ), "测阴宅，一般以死门为用神", ("墓",),
        cap_nguoc=(("L5D-YZ-03", "L5D-YZ-04", "cung có hai cặp can (芮 + 禽): cặp này thiên khắc địa, cặp kia địa khắc thiên — hiện cả hai"),),
        ghi_chu="死门 cung: địa bàn = người chết, thiên bàn = người sống."))
    return ds

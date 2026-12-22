# -*- coding: utf-8 -*-
"""L5 Dương Bàn — mục dụng thần theo việc, lượt 4c: 行人走失 (TKCM tr.pdf 306–307), 钱物丢失 (tr.pdf 326), 刑事案件
(tr.pdf 341–342), 官司诉讼 (tr.pdf 357–358).

Kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 4c. Quy tắc: các dòng `L5D-XS-…` (行人走失), `L5D-SW-…` (失物), `L5D-XA-…` (刑事),
`L5D-GS-…` (官司) của quy-tac/quy_tac_L5.csv. Chữ sách theo ảnh (TKCM tr.pdf 306–307, 326, 341–342, 357–358, xem 06/12/2026;
OCR sai: 「如果用神休囚无力」 mất 囚, 「王」 = 壬, 「暖味」 = 暧昧, tr.pdf 342 mất cả dòng 「另外，古籍中还有“死门加壬，主讼人自讼”和
壬临坤宫凶犯自」 — khóa của hai câu đó lấy phần còn trong OCR 「首的经验，也可供参考」). Cách đọc cần duyệt:
bao-cao/kiem-toan-ai/2026-12-06-4c-hanh-nhan/QUYET_DINH.md.

Khung (kiểu câu, đánh giá điều kiện, luận đoán) dùng lại của l5_duong_ban_dung_than; điều kiện của lượt 4b (xung_khac, noi,
dong_cung, can_o, mon_o, canh_cach…) dùng qua móc nối DK_THEM (4b đăng ký trước). Mô-đun này chỉ khai mục, điều kiện mới và
mục xem mới, rồi `dang_ky(D)` gắn vào khung. Không nhập l5_duong_ban_dung_than ở đầu tệp (tránh nhập vòng).

Quy ước chung (như 4a / 4b): 「X生Y」, 「X克Y」, 「比和」 giữa hai dụng thần = so hành cung (横看, L5D-QH-01); 「落宫旺相」 = hành
cung theo tháng (QUYET_DINH 4a câu M7); 「凶神」 = 腾蛇, 白虎, 玄武 (KNCM tr.pdf 84–86); 「冲克」 = khắc hoặc đối xung, cặp 2–8 chỉ
tính đối xung khi phản ngâm (TKCM tr.pdf 253, lượt 4b); 庚格 có ngoại lệ 「何谓不格」 (庚入墓, 空亡; TKCM tr.pdf 292; 乙庚合 chỉ gắn cờ, lượt 5).
「临 X 干」 của một dụng thần = can thiên bàn ở cung nó (như 4b 「乘庚辛」); 「下临 X」 = can địa bàn ngay dưới (cặp thiên / địa theo `_cap`).
"""
from .co_so import CHI_CUNG, HANH_CAN, NGHI_TUAN_THU, doi_xung
from .l3_trang_thai import dich_ma
from .l5_duong_ban_muc_4b import HUNG_THAN   # KNCM tr.pdf 84–86 (bảng của lượt 4b, mượn tên, không chép)

D = None   # mô-đun l5_duong_ban_dung_than, gán trong dang_ky

MA_MUC_4C = ("DB-XS", "DB-SW", "DB-XA", "DB-GS")
NGHI = NGHI_TUAN_THU   # 六仪 (L1-TT-03); chuỗi: chỉ so từng chữ khác rỗng (_cap đã lọc rỗng)
CANH = (("L4D-HC-13", "年格"), ("L4D-HC-14", "月格"), ("L4D-HC-15", "日格"), ("L4D-HC-17", "时格"))


def _cap(o) -> list:
    """Các cặp (can thiên, can địa) của ô. Ô có cả can thiên gửi (theo 天禽) lẫn can địa gửi (Khôn 2) thì ghép cùng tầng
    (chính trên chính, gửi trên gửi — phản biện 4b N4); ô chỉ có một bên gửi thì can gửi ghép với can duy nhất của lớp kia:
    vd TKCM-084 cung 7 「庚加壬为时格」 (庚 gửi theo 天禽 trên 壬 địa), Khôn 2 「地盘庚…寄坤2宫，上乘之干为丁」 (tr.pdf 349–350)."""
    if o.thien_can_ky and o.dia_can_ky:
        return [(t, d) for t, d in ((o.thien_can, o.dia_can), (o.thien_can_ky, o.dia_can_ky)) if t and d]
    return [(t, d) for t in (o.thien_can, o.thien_can_ky) if t for d in (o.dia_can, o.dia_can_ky) if d]


def _cap_tang(o, can: str) -> list:
    """Các cặp (can thiên, can địa) của ô mà can thiên là `can`."""
    return [(t, d) for t, d in _cap(o) if t == can]


# ---- Điều kiện mới ----
def dieu_kien(nc, dk: tuple, vai: dict):
    loai = dk[0]
    mot, mo_ta = D._mot, D._mo_ta
    if loai == "sao_ad":   # ("sao_ad", A, "阳" | "阴", tên): sao thiên bàn ở cung của A là dương / âm tinh (TKCM tr.pdf 136–137)
        _, A, ad, ten = dk

        def kiem(x):
            o = nc.ban[x.cung]
            ss = [s for s in (o.thien_sao, o.thien_sao_ky) if s]
            co = [s for s in ss if (s in D.SAO_DUONG) == (ad == "阳")]
            return bool(co), f"cung {x.cung}: " + "、".join(f"天{s} ({'阳' if s in D.SAO_DUONG else '阴'}星)" for s in ss)
        return mot(nc, vai, A, kiem, ten, "L5D-QU-01")
    if loai == "can_duoi":   # ("can_duoi", A, tập can, tên): can địa bàn ngay dưới (theo _cap) can thiên bàn của A thuộc tập
        _, A, tap, ten = dk

        def kiem(x):
            o = nc.ban[x.cung]
            if not x.can:   # sao / thần / môn (vd 用神 = 天乙, TKCM-090 「天乙…下临辛为天狱」): 「下」 = can địa bàn của cung
                dc = [d for d in (o.dia_can, o.dia_can_ky) if d]
                return any(d in tap for d in dc), f"cung {x.cung}: {mo_ta(x)} trên địa " + ("、".join(dc) or "—")
            if x.lop != "thiên":
                return None, f"{mo_ta(x)}: không phải can thiên bàn"
            cap = _cap_tang(o, x.can)
            return any(d in tap for _, d in cap), f"cung {x.cung}: " + (", ".join(f"thiên {t} trên địa {d}" for t, d in cap)
                                                                       or "không có can địa bàn")
        return mot(nc, vai, A, kiem, ten, "L5D-QU-01")
    if loai == "can_tren":   # ("can_tren", A, tập can, tên): can thiên bàn ngay trên (theo _cap) can địa bàn của A thuộc tập
        _, A, tap, ten = dk

        def kiem(x):
            if not x.can or x.lop != "địa":
                return None, f"{mo_ta(x)}: không phải can địa bàn"
            o = nc.ban[x.cung]
            cap = [(t, d) for t, d in _cap(o) if d == x.can]
            return any(t in tap for t, _ in cap), f"cung {x.cung}: " + (", ".join(f"thiên {t} trên địa {d}" for t, d in cap)
                                                                       or "không có can thiên bàn")
        return mot(nc, vai, A, kiem, ten, "L5D-QU-01")
    if loai == "nghi_qh":   # ("nghi_qh", A, "天克地" | "地生天", tên): ở cung của A, nghi thiên bàn với nghi địa bàn (cặp theo _cap)
        _, A, qh, ten = dk

        def kiem(x):
            o = nc.ban[x.cung]
            bc = []
            for t, d in _cap(o):
                if t not in NGHI or d not in NGHI:
                    bc.append(f"thiên {t} / địa {d}: không phải hai nghi")
                    continue
                r = D.quan_he_hanh(HANH_CAN[t], HANH_CAN[d])   # thiên so với địa
                ok = (qh == "天克地" and r == "克") or (qh == "地生天" and r == "被生")
                bc.append(f"thiên {t} ({HANH_CAN[t]}) với địa {d} ({HANH_CAN[d]}): {r}")
                if ok:
                    return True, f"cung {x.cung}: " + bc[-1]
            return False, f"cung {x.cung}: " + ("; ".join(bc) or "không có cặp can")
        return mot(nc, vai, A, kiem, ten, "L5D-QH-02")
    if loai == "khong_gio":   # ("khong_gio", A, tên): cung của A 空亡 theo tuần trụ giờ (QUYET_DINH 4c H3); tuần ngày chỉ hiện
        _, A, ten = dk          # trong bằng chứng (khong_tru của lượt 4b liệt kê mọi trụ làm cung 空)
        r = D.danh_gia(nc, ("khong_tru", A, "giờ"), vai)
        return D.DieuKienDB(ten, r.dung, r.bang_chung + " — câu tính theo tuần giờ", r.quy_tac)
    if loai == "canh_dem":   # ("canh_dem", n, tên): số 庚格 có hiệu lực (年 / 月 / 日 / 时格, trừ 不格) ≥ n
        _, n, ten = dk
        ds = [D.danh_gia(nc, ("canh_cach", ma, tc), vai) for ma, tc in CANH]
        co = [d.ten for d in ds if d.dung]
        chua = sum(d.dung is None for d in ds)
        if len(co) < n <= len(co) + chua:   # thiếu trụ chỉ "không xét" khi các cách chưa biết còn có thể đủ n (phản biện 4c V3)
            return D.DieuKienDB(ten, None, "; ".join(d.bang_chung for d in ds if d.dung is None), "L4D-HC-13")
        return D.DieuKienDB(ten, len(co) >= n, f"{len(co)} cách 庚 có hiệu lực: {'、'.join(co) or 'không'}", "L4D-HC-13")
    return None


# ---- Mục xem mới ----
def xem(nc, m, x, vai: dict, vt: dict):
    ban = nc.ban
    if x.ham == "doi_cung":   # 「用神落宫的对冲之宫」
        return tuple(f"{t} ({v.yeu_to}) ở cung {v.cung}; cung đối xung {doi_xung(v.cung)}" for t, ds in vt.items() for v in ds) \
            or ("không có vị trí",)
    if x.ham == "canh_td":   # 「阴日看庚上之干，阳日看庚下之干」 / 「时干临阴星…庚上，阳星…庚下」: liệt kê, mốc do L5 khung (UK-07)
        ra = []
        ngay_duong = (nc.ngay[0] in "甲丙戊庚壬") if nc.ngay else None
        sao_gio = []   # sao đi cùng can giờ: can gửi theo 天禽 thì 天禽, can chính thì sao chính của cung (phản biện 4c L1)
        for v in nc.vi_tri("时干"):
            o = ban[v.cung]
            s = o.thien_sao_ky if (o.thien_can_ky == v.can and o.thien_can != v.can) else o.thien_sao
            if s and s not in sao_gio:
                sao_gio.append(s)
        for p in (1, 8, 3, 4, 9, 2, 7, 6):
            o = ban[p]
            for t, d in _cap(o):
                if t == "庚":
                    ra.append(f"庚下之干: thiên 庚 ở cung {p} trên địa {d}")
                if d == "庚":
                    ra.append(f"庚上之干: địa 庚 ở cung {p} dưới thiên {t}")
        if ngay_duong is not None:
            ra.append(f"ngày {nc.ngay} {'阳' if ngay_duong else '阴'}: theo ngày xem {'庚下' if ngay_duong else '庚上'}之干")
        for t, ds in vt.items():   # 「阴干寻庚上，阳干寻庚下」 (失物): âm / dương của can vai (TKCM-074 「今时干癸为阴干」)
            for v in ds:
                if v.can:
                    duong = v.can in "甲丙戊庚壬"
                    ra.append(f"{t} {v.can} {'阳' if duong else '阴'}干: theo can xem {'庚下' if duong else '庚上'}之干")
        if sao_gio:
            ra.append("时干 lâm " + "、".join(f"天{s} ({'阳' if s in D.SAO_DUONG else '阴'}星)" for s in sao_gio)
                      + ": theo sao xem " + "/".join(sorted({'庚下' if s in D.SAO_DUONG else '庚上' for s in sao_gio})) + "之干")
        return tuple(ra) or ("bàn không có 庚",)
    if x.ham == "ma_tinh":   # 「马星动或冲动马星之时为应期」: 马星 theo chi giờ (như L5 khung UK-10)
        ma = dich_ma(nc.gio[1])
        return (f"马星 {ma} (theo chi giờ {nc.gio[1]}) ở cung {CHI_CUNG[ma]}; mốc 马星 động / bị xung: ứng kỳ L5 khung (L5D-UK-10)",)
    return None


# ---- Khai mục ----
def dang_ky(mod) -> list:
    """Gắn điều kiện, mục xem mới vào khung và trả danh sách MucDB của lượt 4c (gọi từ l5_duong_ban_dung_than)."""
    global D
    D = mod
    D.DK_THEM.append(dieu_kien)
    D.XEM_THEM.append(xem)
    C, MucDB, XemDB, H, V = D.C, D.MucDB, D.XemDB, D.H, D.V
    CAT_TINH, HUNG_TINH, CAT_THAN = D.CAT_TINH, D.HUNG_TINH, D.CAT_THAN

    def ko(d, ten):
        return ("khong_co", d, ten)

    def sinh(a, b):
        return ("cung", "生", a, b)

    def khac(a, b):
        return ("cung", "克", a, b)

    def bh(a, b):
        return ("cung", "比和", a, b)

    def canh(ma, ten):
        return ("canh_cach", ma, ten)

    def co_canh():
        return (H, [canh(ma, t) for ma, t in CANH], "庚格 (年 / 月 / 日 / 时格)")

    def nhap_mo(A):   # can 入墓 (L3D-NM-01 tam kỳ, NM-03 bảng mộ thập can); không tính 入库 (như lượt 4b)
        return ("tt", A, frozenset({"入墓"}), ("L3D-NM-01", "L3D-NM-03"), f"{A}入墓")

    def can_mo_tuyet(A):   # 「墓、绝之宫」: 12 trường sinh theo cung (L3D-TS-02) 墓 / 绝, hoặc 入墓 (như lượt 4b)
        return (H, [("tt", A, frozenset("墓绝"), ("L3D-TS-02",), "墓绝"), nhap_mo(A)], f"{A}墓绝")

    def khong(A):   # 「…空亡」 của bốn chương: tuần trụ giờ (QUYET_DINH 4c H3)
        return ("khong_gio", A, f"{A}空亡")

    def vuong_dt(A):   # 「用神旺相」 (không nói 落宫): xem QUYET_DINH 4c câu H1
        return D.VUONG(A)

    def suy_dt(A):
        return D.SUY(A)

    def cat5(A):   # 「又临三奇、吉门、吉格、吉神、吉星」: QUYET_DINH 4c câu H2
        return (V, [("dac_ky", A), ("cat_mon", A), ("cat_cach", A), ("cat_than", A), ("sao_o", A, CAT_TINH, f"{A}宫吉星")],
                f"{A}临三奇、吉门、吉格、吉神、吉星")

    def noi2(A, B, na, nb):
        return (V, [("noi", A, na), ("noi", B, nb)], f"{A}{na[0]}、{B}{nb[0]}")

    DUNG_THAN_CHON = (("日干",), ("时干",), ("月干",), ("年干",), ("年命",))
    DUNG_THAN_GS = DUNG_THAN_CHON + (("值符",), ("天乙",))   # 官司: dụng thần có thể là 原告 / 被告 (vd TKCM-090 lấy 天乙)
    ds = []

    # ======================= 行人走失 TKCM tr.pdf 306–307 =======================
    P1, P2 = 306, 307
    ds.append(MucDB(
        "DB-XS", "行人走失预测", "Người đi lạc, mất tích", P1,
        {"用神": ("日干",), "年命": ("年命",), "日干": ("日干",), "时干": ("时干",), "年干": ("年干",), "月干": ("月干",),
         "六合": ("than:合",), "值符": ("值符",), "值使": ("值使",), "杜门": ("mon:杜",), "庚": ("can:庚",)}, (
            C("L5D-XS-01", [(H, [("phan_ngam", ("sao", "mon")), khong("用神")], "九星或八门反吟，或用神宫逢空亡")],
              "用神落宫的对冲之宫则可能是其走失之方", "或用神宫逢空亡", P1, "cung đối xung: mục xem XS-32"),
            C("L5D-XS-02", [("noi", "用神", "内盘")], "为内为近", "则为内为近", P1, "内盘 / 外盘 theo độn (L3D-NN-01: 阳遁 1834 nội)"),
            C("L5D-XS-03", [("noi", "用神", "外盘")], "为外为远", "九二七六宫为外为远", P1),
            C("L5D-XS-04", [vuong_dt("用神"), cat5("用神")], "平安无事", "吉星则平安无事", P1,
              "QUYET_DINH 4c H1 (旺相 = cung theo tháng) và H2 (năm thứ)"),
            C("L5D-XS-05", [(H, D.SINH3("用神", ["年干", "月干", "日干", "时干"]), "得太岁、月干、日干或时干宫相生")], "为有人帮助",
              "则为有人帮助", P1, "「得…相生」: cung các trụ sinh cung 用神 (tôi tự chọn: 得 = được sinh); 太岁 = 年干 (như 4a GZ-12); "
              "trụ trùng 用神 thì cùng cung, không tính"),
            C("L5D-XS-06", [suy_dt("用神"), (H, [(V, [("sao_o", "用神", HUNG_TINH, "凶星"), ("than", "用神", HUNG_THAN), ("hung_mon", "用神"),
                                                       ("hung_cach", "用神")], "又遇凶星、凶神、凶门、凶格"),
                                                  nhap_mo("用神"), khong("用神"),
                                                  ("tt", "用神", frozenset({"击刑"}), ("L3D-KH-01",), "六仪击刑")],
                                              "又遇凶星、凶神、凶门、凶格或入墓、空亡、六仪击刑")],
              "不吉或大凶", "六仪击刑，则不吉", P1, "QUYET_DINH 4c H2: cụm 「凶星、凶神、凶门、凶格」 đủ cả bốn (song song 「三奇、吉门、"
              "吉格、吉神、吉星」 của XS-04), 「或」 nối với từng trạng thái 入墓 / 空亡 / 击刑; ảnh 「休囚无力」 (OCR mất 囚)"),
            C("L5D-XS-07", [(H, [("dong_cung", "日干", "时干"), sinh("时干", "日干")], "日干与时干同宫，或时干生日干")],
              "则容易找回或自己回来", "则容易找回或自己回来", P2, "chữ sách 「日干」「时干」: không theo vai 用神"),
            C("L5D-XS-08", [(H, [sinh("日干", "时干"), khac("日干", "时干"), khac("时干", "日干")], "日干生时干，日干克时干，或时干克日干")],
              "则不易归", "则不易归", P2),
            C("L5D-XS-09", [vuong_dt("用神"), ("mon_o", "用神", frozenset("开休生杜"))], "不好找到", "不好找", P2),
            C("L5D-XS-10", [suy_dt("用神"), ("mon_o", "用神", frozenset("伤景死惊"))], "则有消息，可以找到或自己回来", "则有消息", P2),
            C("L5D-XS-11", [("than", "用神", frozenset("地阴"))], "可能有人潜藏", "可能有人潜藏", P2),
            C("L5D-XS-12", [("than", "用神", frozenset("天"))], "远走高飞", "远走高飞", P2),
            C("L5D-XS-13", [("than", "用神", frozenset("玄"))], "被人拐骗", "被人拐骗", P2),
            C("L5D-XS-14", [("than", "用神", frozenset("蛇"))], "有人盘查羁留", "有人盘查", P2),
            C("L5D-XS-15", [("than", "用神", frozenset("白"))], "防止刑伤", "防止刑伤", P2),
            C("L5D-XS-16", [("than", "用神", frozenset("符合"))], "安全无事", "安全无事", P2),
            C("L5D-XS-17", [("phuc_ngam", ("sao", "mon"))], "人难归", "伏吟，人难归", P2, "phục ngâm cả bàn (sao hoặc môn), như 4b CX-22"),
            C("L5D-XS-18", [("phan_ngam", ("sao", "mon"))], "人必归", "反吟，人必归", P2),
            *[C(f"L5D-XS-{19 + i}", [canh(ma, ten)], loi, khoa, P2,
                "庚格 như mục DB-XR (lượt 4b, TKCM tr.pdf 292): trừ 庚入墓, 空亡 (乙庚合 chỉ gắn cờ, lượt 5); "
                "空亡 của 不格 theo tuần giờ (QUYET_DINH 4d E1, như H3 của 4c)" if i == 0 else "")
              for i, ((ma, ten), loi, khoa) in enumerate(zip(CANH, ("年内归", "月内归", "当日归", "本时辰内归"),
                                                              ("逢年格者年内归", "月格者月内归", "日格者当日归", "格者本时辰内归")))],
        ), "一般以日干为用神", ("用神",),
        xem=(XemDB("L5D-XS-30", "六合落宫是行人开始走失的方向，中间值符落宫、值使门落宫都可能是其落脚点，而最终找回或死亡的方向往往是用神"
                   "（包括年命）落宫的方向", "tuong_cung", ("六合", "值符", "值使", "用神", "年命"), "六合落宫是行人开始走失的方向", P1),
             XemDB("L5D-XS-31", "如果走失之人是有意潜逃，杜门落宫则可能是其躲藏方向", "tuong_cung", ("杜门",), "杜门落宫则可能", P1,
                   "chỉ khi người đi cố ý trốn (người dùng biết)"),
             XemDB("L5D-XS-32", "用神落宫的对冲之宫则可能是其走失之方", "doi_cung", ("用神",), "的对冲之宫则可能是其走失之方", P1,
                   "dùng khi câu XS-01 áp"),
             XemDB("L5D-XS-33", "同时，都还可以兼取行人年命为用神", "tuong_cung", ("年命",), "都还可以兼取行人年命为用神", P1,
                   "câu luận chạy trên vai 用神; 年命 (năm sinh người đi) hiện để đọc kèm, hoặc chọn 用神 = 年命"),
             XemDB("L5D-XS-34", "一可以用神和值符定应期，旬空者，以填空之时或冲实之时为应期；逢冲者，以合为应期；逢合者，以冲为应期",
                   "chi_cung", ("用神", "值符"), "一可以用神和值符定应期", P2, "mốc 填实 / 冲实 / 合 / 冲: ứng kỳ L5 khung (L5D-UK)"),
             XemDB("L5D-XS-35", "阴日看庚上之干，阳日看庚下之干为应期；或者看时干，时干临阴星，则以庚上之干为应期，时干临阳星，则以庚下之干为应期",
                   "canh_td", (), "阴日看庚上之干", P2, "mốc ngày: ứng kỳ L5 khung (L5D-UK-07)"),
             XemDB("L5D-XS-36", "三可看马星，马星动或冲动马星之时为应期", "ma_tinh", (), "三可看马星", P2)),
        vai_chon={"用神": DUNG_THAN_CHON},
        ghi_chu="用神 theo người hỏi (TKCM tr.pdf 306): bàn lập theo giờ đi lạc → 日干 (mặc định); bàn lập theo giờ hỏi → theo quan hệ: "
                "cha mẹ hỏi con 时干, hỏi người cùng vai vế 月干, hỏi người già 年干; chọn được 年命 (năm sinh người đi). Câu XS-07, "
                "XS-08 sách viết thẳng 日干 / 时干. 庚格 định ngày về: như mục DB-XR (lượt 4b) — chương này không có câu 「不逢格则不归」."))

    # ======================= 钱物丢失 TKCM tr.pdf 326 =======================
    P = 326
    ds.append(MucDB(
        "DB-SW", "钱物丢失预测", "Mất tiền, mất đồ", P,
        {"失主": ("日干",), "钱物": ("时干",), "玄武": ("than:玄",), "天蓬": ("sao:蓬",)}, (
            C("L5D-SW-01", [("dong_cung", "失主", "钱物")], "为没有丢失，可以找到", "为没有丢失", P),
            C("L5D-SW-02", [D.VUONG("钱物"), sinh("钱物", "失主")], "也能找回", "之气来生日干落宫", P,
              "「时干落宫乘旺相之气」: hành cung theo tháng (M7)"),
            C("L5D-SW-03", [("phan_ngam", ("sao", "mon"))], "也主能找回", "反吟者也主能找回", P),
            C("L5D-SW-04", [ko((H, [("dong_cung", "失主", "钱物"), (V, [D.VUONG("钱物"), sinh("钱物", "失主")], ""),
                                    ("phan_ngam", ("sao", "mon"))], "同宫、旺相来生或反吟"), "相反")],
              "则不易找回", "相反，则不", P, "「相反」 = không có điều nào trong ba câu SW-01…03 (QUYET_DINH 4c H4)"),
            C("L5D-SW-05", [(H, [khong("钱物"), can_mo_tuyet("钱物")], "时干落空亡、墓、绝之宫")], "也主难找回", "也主难找回", P,
              "墓 / 绝: 12 trường sinh theo cung hoặc 入墓 (như 4b MH-05)"),
            C("L5D-SW-06", [noi2("失主", "钱物", "内盘", "内盘")], "则钱物丢失在家中或近处", "则钱物丢失在家中或近处", P),
            C("L5D-SW-07", [noi2("失主", "钱物", "外盘", "外盘")], "则钱物丢失在外边或远处", "在外边或远处", P),
            C("L5D-SW-08", [noi2("失主", "钱物", "内盘", "外盘")], "则丢失在外边", "时干在外，则丢失", P),
            C("L5D-SW-09", [noi2("失主", "钱物", "外盘", "内盘")], "则丢失在家中", "则丢失在家中", P),
            C("L5D-SW-10", [("than", "钱物", frozenset("玄"))], "则可能被人偷去或自己忘记", "则可能被人偷去或自己忘记", P),
            C("L5D-SW-11", [(H, [khac("玄武", "钱物"), khac("天蓬", "钱物")], "时干宫被玄武宫或天蓬宫所克")], "则可能被人盗走",
              "则可能被人盗走", P),
            C("L5D-SW-12", [("sao_ad", "玄武", "阳", "玄武乘阳星")], "为男人", "玄武乘阳星为男人", P,
              "阳星 = 蓬冲辅禽任 (TKCM tr.pdf 136–137); cung có 芮 + 禽 thì hiện cả nam lẫn nữ"),
            C("L5D-SW-13", [("sao_ad", "玄武", "阴", "玄武乘阴星")], "为女子", "星为女子", P),
            C("L5D-SW-14", [D.VUONG("玄武")], "为青壮年", "旺相有气为青壮年", P, "旺相 của 玄武: hành cung theo tháng (QUYET_DINH 4c H1)"),
            C("L5D-SW-15", [D.SUY("玄武")], "则为老年人", "休囚无气则为老年人", P),
        ), "一般以日干落宫为失主", ("失主", "钱物"),
        xem=(XemDB("L5D-SW-20", "丢失钱物找到时间，一般以时干生日干之日时为应期", "cap", ("钱物", "失主"), "一般以时干生日干之日时为应期", P,
                   "mốc ngày / giờ: ứng kỳ L5 khung"),
             XemDB("L5D-SW-21", "或按庚格而断，阴干寻庚上，阳干寻庚下", "canh_td", ("钱物",), "阴干寻庚上", P,
                   "「阴干 / 阳干」: âm / dương của 时干 (TKCM-074 「今时干癸为阴干」, phản biện 4c V2); liệt kê thêm theo ngày và theo sao "
                   "của 时干 (L5D-UK-07)"),
             XemDB("L5D-SW-22", "入库者，以冲出之日时为应期，旬空者以填实之日时为应期", "tuong_cung", ("钱物",), "入库者，以冲出之日时为应期", P,
                   "mốc 冲库 / 填实: ứng kỳ L5 khung (L5D-UK-09, UK-02)")),
        ghi_chu="Người mất (失主) = 日干, đồ mất (钱物) = 时干. 玄武 / 天蓬 = kẻ trộm (câu SW-11…15)."))

    # ======================= 刑事案件 TKCM tr.pdf 341–342 =======================
    P1, P2 = 341, 342
    CONG_AN = ("伤门", "白虎", "庚", "值使")   # 「以伤门、白虎、六仪中的庚和值使门为公安捕盗之人」
    pha = (H, [(V, [D.VUONG(p), ("xung_khac", p, "罪犯")], f"{p}落宫旺相冲克罪犯") for p in CONG_AN], "公安捕盗之人落宫旺相，冲克罪犯落宫")
    ds.append(MucDB(
        "DB-XA", "刑事案件预测", "Vụ án hình sự", P1,
        {"罪犯": ("than:玄",), "罪人": ("can:辛",), "伤门": ("mon:伤",), "景门": ("mon:景",),
         "庚辛": ("can:庚", "can:辛"), "逃犯": ("than:合",), "杜门": ("mon:杜",), "尸": ("mon:死",), "白虎": ("than:白",),
         "庚": ("can:庚",), "值使": ("值使",), "壬": ("can:壬",)}, (
            C("L5D-XA-01", [("can_o", "罪犯", frozenset("庚"), "蓬、玄临庚")], "多为老奸巨滑的重大案犯", "临庚多为老奸巨滑的", P1,
              "「蓬、玄」 = dụng thần tội phạm theo loại án (vai 罪犯: 玄武 trộm cắp, 天蓬 cướp / giết; phản biện 4c V1, QUYET_DINH 4c); 「临」 = can thiên bàn ở cung"),
            C("L5D-XA-02", [("can_o", "罪犯", frozenset("辛"), "蓬、玄临辛")], "多为惯犯或曾被劳教关押者", "临辛多为惯犯", P1),
            C("L5D-XA-03", [("can_o", "罪犯", frozenset("壬癸"), "蓬、玄临壬、癸")], "多为在逃罪犯", "多为在逃罪", P1),
            C("L5D-XA-04", [(H, [("mon_o", "罪犯", frozenset("伤")), sinh("伤门", "罪犯")], "蓬、玄临伤门或伤门生蓬、玄")], "多为用车",
              "多为用车", P1),
            C("L5D-XA-05", [(H, [("mon_o", "罪犯", frozenset("景")), sinh("景门", "罪犯")], "临景门或景门生蓬、玄")], "多为使用枪枝火器",
              "多为使用枪枝火器", P1),
            C("L5D-XA-06", [(H, [("can_o", "罪犯", frozenset("庚辛"), "临庚、辛"), sinh("庚辛", "罪犯")], "临庚、辛或庚、辛生蓬、玄")],
              "多为使用尖刀、匕首等金属器械", "多为使用尖刀", P1, "庚、辛 = can thiên bàn"),
            C("L5D-XA-07", [(H, [("cung_la", "罪犯", frozenset({4}), "临巽宫"), ("than", "罪犯", frozenset("蛇"))], "临巽宫或腾蛇")],
              "多以绳索将人勒死或以手掐颈而致死人命", "多以绳索将人", P1),
            C("L5D-XA-08", [(H, [("can_o", "罪犯", frozenset("乙"), "临乙"), ("mon_o", "罪犯", frozenset("伤杜"))], "临甲、乙或伤、杜二门")],
              "也可能用木棍或木制东西将人打伤或致死", "也可能用木棍", P1,
              "甲 không hiện trên bàn (ẩn dưới nghi tuần thủ), sách không nói lấy gì thay: chỉ xét 乙 (tôi tự chọn)"),
            C("L5D-XA-09", [(H, [("phuc_ngam", ("sao", "mon")), ("noi", "罪犯", "内盘")], "星门伏吟或用神落内盘")],
              "则可能是本地人或单位内部之人所为", "可能是本地人", P1, "「星门伏吟」: QUYET_DINH 4c H5"),
            C("L5D-XA-10", [(H, [("phan_ngam", ("sao", "mon")), ("noi", "罪犯", "外盘")], "星门反吟或用神落外盘")],
              "则可能是外地、外单位人或流窜犯再次作案", "可能是外地", P1),
            C("L5D-XA-11", [("can_o", "尸", frozenset("戊"), "死门临甲子戊")], "可能是为钱财而被杀", "能是为钱财而被杀", P2),
            C("L5D-XA-12", [(H, [("can_o", "尸", frozenset("乙庚丁壬"), "死门临乙、庚、丁、壬"),
                                 ("chua_ho_tro", "死门临桃花 (sách không cho bảng 桃花 / 咸池 cho Chuyển Bàn)")],
                             "死门临乙、庚、丁、壬或桃花者")], "多为奸情所杀", "多为奸情所杀", P2,
              "vế 「桃花」 chưa hỗ trợ: không lâm 乙庚丁壬 thì câu không xét được"),
            C("L5D-XA-13", [("than", "尸", frozenset("阴合"))], "多为隐私暧昧之事所杀", "多为隐私", P2, "OCR 「暖味」 = 暧昧 (ảnh)"),
            C("L5D-XA-14", [pha], "案一定能破", "案一定能破", P2,
              "mỗi bên công an xét riêng (旺相 và 冲克 cùng một bên); 落宫旺相 = cung theo tháng (M7); 冲克 như 4b (cặp 2–8 cần 反吟)"),
            C("L5D-XA-15", [ko(pha, "相反")], "则难破或破不了案", "反则难破", P2, "「相反」 = không bên nào đủ (QUYET_DINH 4c H4)"),
            C("L5D-XA-16", [("phuc_ngam", ("sao", "mon"))], "难破", "伏吟者难破", P2, "「星、门伏吟」: QUYET_DINH 4c H5"),
            C("L5D-XA-17", [("phan_ngam", ("sao", "mon"))], "则能破或案犯再次作案时可破", "反吟则能破", P2),
            C("L5D-XA-18", [co_canh()], "能破", "有庚格，即庚临年、月、日、时者", P2, "庚格 trừ 不格 (庚入墓, 空亡; 乙庚合 chỉ gắn cờ) như 4b"),
            C("L5D-XA-19", [ko(co_canh(), "不格")], "不破或难破", "不格者", P2),
            C("L5D-XA-20", [(H, [("can_o", "杜门", frozenset("庚辛壬癸"), "杜门逢庚、辛、壬、癸"),
                                 ("nghi_qh", "杜门", "天克地", "天盘六仪克地盘六仪"), ("nghi_qh", "杜门", "地生天", "地盘六仪生天盘六仪")],
                             "杜门逢庚、辛、壬、癸，或天盘六仪克地盘六仪，或地盘六仪生天盘六仪")],
              "一般也能破案", "一般也能破案", P2, "hai vế sau xét ở cung 杜门: QUYET_DINH 4c H6"),
            C("L5D-XA-21", [("canh_dem", 2, "一局中同时出现两个庚格")], "则表示该案一定能破，而且时间较短", "同时出现两个庚格", P2),
            *[C(f"L5D-XA-{22 + i}", [canh(ma, ten)], loi, khoa, P2,
                "空亡 của 不格 chỉ theo tuần giờ như H3 (QUYET_DINH 4d E1, vd TKCM-085)" if i == 0 else "")
              for i, ((ma, ten), loi, khoa) in enumerate(zip(CANH, ("一般年内可破", "月内可破", "当日可破", "本时辰内或表示较短时间内可破"),
                                                              ("一般年内可破", "月内可破", "当日可破", "本时辰内或表示较")))],
            C("L5D-XA-26", [("can_o", "尸", frozenset("壬"), "死门加壬")], "主讼人自讼", "首的经验", P2,
              "古籍经验, sách 「也可供参考」; dòng này OCR mất (chữ theo ảnh tr.pdf 342); 「加」: can thiên bàn 壬 ở cung 死门, như 「景门加天盘戊」 (tr.pdf 269), 「开门加日干壬」 (tr.pdf 271)"),
            C("L5D-XA-27", [("cung_la", "壬", frozenset({2}), "壬临坤宫")], "凶犯自首", "也可供参考", P2,
              "古籍经验 (tham khảo); 壬 thiên bàn ở Khôn 2 (gồm 壬 gửi theo 天禽)"),
        ), "多以玄武为用神", ("罪犯", "罪人"),
        xem=(XemDB("L5D-XA-30", "罪犯特征，一般以用神落宫旺衰，结合所临星、门、神、三奇六仪，来判断其职业、长相、身高、性格等", "tuong_cung",
                   ("罪犯", "罪人"), "罪犯特征", P1),
             XemDB("L5D-XA-31", "罪犯逃跑、藏匿方向，一般以六合为逃犯，以杜门落宫为藏匿方向。以内盘、外盘、杜门所落宫数，来判断其远近",
                   "tuong_cung", ("逃犯", "杜门"), "一般以六合为逃犯", P2, "内盘 / 外盘 của cung: L3D-NN-01"),
             XemDB("L5D-XA-32", "具体破获时间，还可以结合阳日看庚下之干，阴日看庚上之干，或时干临阳星看庚下之干，时干临阴星看庚上之干等方法来判断",
                   "canh_td", (), "具体破获时间", P2, "mốc ngày: ứng kỳ L5 khung (L5D-UK-07)"),
             XemDB("L5D-XA-33", "还可以按旬空出空、马星动，值使门落宫等方法来判断", "ma_tinh", (), "还可以按旬空出空", P2,
                   "旬空出空, 值使门落宫: ứng kỳ L5 khung (L5D-UK-02, UK-11)")),
        vai_chon={"罪犯": (("than:玄",), ("sao:蓬",))},
        ghi_chu="罪犯 (用神): 玄武 (trộm cắp, lưu manh, kinh tế nhẹ; mặc định) hoặc 天蓬 (cướp, giết người, tham ô lớn) — người dùng chọn theo "
                "loại án; 罪人 = 甲午辛 (can 辛 thiên bàn) xem kèm. Câu XA-01…08 sách viết 「蓬、玄」 nên xét cả hai. 死门 = 无名尸首."))

    # ======================= 官司诉讼 TKCM tr.pdf 357–358 =======================
    P1, P2 = 357, 358

    def lam_tan(tap, ten):   # 「甲午辛临…」: hai lớp, bằng chứng ghi rõ lớp (QUYET_DINH 4c H8 c)
        return (H, [("can_duoi", "罪人", frozenset(tap), "天盘辛下临" + "、".join(tap)),
                    ("can_tren", "地盘辛", frozenset(tap), "地盘辛上逢" + "、".join(tap))], ten)

    def thang_kien(A, B):   # 「…落宫旺相有气，又乘吉门、吉星、吉格来克…落宫者」: cả ba ở cung (QUYET_DINH 4a câu M2)
        return [D.VUONG(A), ("cat_mon", A), ("sao_o", A, CAT_TINH, f"{A}宫吉星"), ("cat_cach", A), khac(A, B)]

    ds.append(MucDB(
        "DB-GS", "官司诉讼预测", "Kiện tụng", P1,
        {"原告": ("值符",), "被告": ("天乙",), "法官": ("mon:开",), "证人": ("than:合",), "诉状": ("mon:景",), "传票": ("can:丁",),
         "律师": ("mon:惊",), "罪人": ("can:辛",), "地盘辛": ("dia_can:辛",), "用神": ("日干",),
         "壬癸": ("can:壬", "can:癸")}, (
            C("L5D-GS-01", thang_kien("原告", "被告"), "原告胜", "来克天乙落宫者", P1, "「吉门、吉星、吉格」 cả ba (M2 4a); 旺相 = cung theo tháng"),
            C("L5D-GS-02", thang_kien("被告", "原告"), "被告胜", "被告胜", P1),
            C("L5D-GS-03", [bh("原告", "被告")], "则可能合解", "则可能合解", P1, "cùng cung tính 比和"),
            C("L5D-GS-04", [sinh("原告", "被告")], "可能原告主动求和", "能原告主动求和", P1),
            C("L5D-GS-05", [sinh("被告", "原告")], "则可能被告主动求和", "则可能被告主动求和", P1),
            C("L5D-GS-06", [khac("法官", "原告"), khac("法官", "被告")], "法官铁面无情，公平审判", "法官铁面无情", P1),
            C("L5D-GS-07", [sinh("法官", "原告")], "法官向原告", "法官向原告", P1),
            C("L5D-GS-08", [sinh("法官", "被告")], "法官向被告", "法官向被告", P1),
            C("L5D-GS-09", [("tt", "法官", frozenset({"入墓"}), ("L3D-NM-04",), "开门入墓")], "则法官糊涂，审不明白", "则法官糊涂", P1,
              "môn nhập mộ (L3D-NM-04), không tính 入库 (môn 旺相 theo tháng, KNCM tr.pdf 77; TKCM-090 tr.pdf 363 vẫn gọi 「开门入墓」 — "
              "QUYET_DINH 4d E2); cần trụ tháng"),
            C("L5D-GS-10", [khong("法官")], "不予审理", "不予审理", P1),
            C("L5D-GS-11", [("tt", "法官", frozenset({"反吟"}), ("L3D-PP-02",), "开门反吟")], "需换官来审", "需换官", P1,
              "「反吟」 trong câu về 开门: 开门 phản ngâm (tôi tự chọn, như 4b QT-05 「生门反吟」)"),
            C("L5D-GS-12", [D.VUONG("诉状"), ("dac_ky", "诉状"), ("cat_cach", "诉状"), ko(("xung_khac", "法官", "诉状"), "不被开门宫冲克")],
              "必被受理", "不被开门宫冲克者", P1, "「得三奇吉格」: 得三奇 và 吉格 (như 4b QT-01)"),
            C("L5D-GS-13", [("xung_khac", "法官", "诉状")], "则不予受理", "则不予受理", P1),
            C("L5D-GS-14", [khong("诉状"), ("than", "诉状", frozenset("玄蛇"))], "主所诉事情不实", "主所诉事情不实", P1),
            C("L5D-GS-15", [khong("证人")], "则说明证据不足", "则说明证据", P1),
            C("L5D-GS-16", [lam_tan("壬癸", "甲午辛临壬、癸")], "必有牢狱之灾", "必有牢狱之灾", P2,
              "QUYET_DINH 4c H8 (c): thiên 辛 trên địa 壬 / 癸, hoặc địa 辛 dưới thiên 壬 / 癸 (TKCM-088 xét cả hai lớp: 「辛落1宫，正逢"
              "地盘戊……4宫地盘辛上又逢丁奇，不逢壬、癸天罗地网」); lớp địa trùng điều kiện GS-20 网罗蒙头"),
            C("L5D-GS-17", [lam_tan("乙丙丁", "甲午辛临三奇")], "则可能无罪释放", "则可能无", P2,
              "hai lớp như GS-16 (H8 c); 「特别是丁奇」: bằng chứng ghi can; 丁 mạnh nhất (người đọc xét)"),
            C("L5D-GS-18", [("can_duoi", "用神", frozenset("辛"), "用神下临辛")], "主被囚禁", "下临辛", P2),
            C("L5D-GS-19", [("can_duoi", "用神", frozenset("壬癸"), "用神下临壬、癸")], "为误入天罗地网，待冲破之日可出", "为误入天罗地网", P2),
            C("L5D-GS-20", [("can_duoi", "壬癸", frozenset("辛"), "天盘壬、癸之干下临地盘辛")], "为网罗蒙头，主囚禁时间长", "为网罗蒙头", P2,
              "xét mọi cung có địa 辛 (sách không gắn với 用神): QUYET_DINH 4c H7"),
            C("L5D-GS-21", [khong("用神")], "则不会被囚禁", "则不会被", P2),
        ), "一般以值符为原告", ("原告", "被告"),
        xem=(XemDB("L5D-GS-30", "以开门为法官，以六合为证人证据，以景门为诉状，以丁奇为传票，以惊门为律师", "tuong_cung",
                   ("法官", "证人", "诉状", "传票", "律师"), "以丁奇为传票", P1),
             XemDB("L5D-GS-31", "再结合与开门落宫的生克关系，综合判断之", "cap", ("罪人", "法官"), "再结合与开门落宫的生克关系", P2,
                   "甲午辛 (罪人) với cung 开门")),
        vai_chon={"用神": DUNG_THAN_GS},
        cap_nguoc=(("L5D-GS-16", "L5D-GS-17", "甲午辛 xét hai lớp (QUYET_DINH 4c H8) và cung có hai can thiên (芮 + 禽): 辛 có thể vừa gặp 壬 / 癸 "
                    "vừa gặp 三奇 — hiện cả hai (TKCM-090: thiên 辛 trên 癸 và địa 辛 dưới 乙; thực tế án treo)"),),
        ghi_chu="被告 = 天乙 (sao gốc địa bàn ở cung 值符 đến; sách bác cách lấy 乙奇). Câu GS-18…21: người phạm tội hoặc người nhà hỏi, "
                "用神 = 日干 (mặc định) hoặc theo quan hệ (时干 / 月干 / 年干 / 年命), hoặc 原告 值符 / 被告 天乙 (vd TKCM-090). 辛 = 天狱, 壬 = 地牢 / 天牢, 癸 = 地网."))
    return ds

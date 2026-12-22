# -*- coding: utf-8 -*-
"""L5 Dương Bàn — mục dụng thần theo việc, lượt 4b: 经营求财 (TKCM tr.pdf 251–255, phần chung + 10 phần nhỏ), 出行出国 và
行人归期 (TKCM tr.pdf 291–292).

Kế hoạch KE_HOACH_L3_L5_DUONG_BAN.md lượt 4b (tách đôi vì > 100 câu: 求财 trước, 出行 sau, cùng một nhánh). Quy tắc: các dòng
`L5D-QT-…`, `L5D-JY-…`, `L5D-TZ-…`, `L5D-MH-…`, `L5D-MM-…`, `L5D-FC-…`, `L5D-KD-…`, `L5D-HH-…`, `L5D-DK-…`, `L5D-FK-…`,
`L5D-TD-…`, `L5D-CX-…` của quy-tac/quy_tac_L5.csv. Chữ sách theo ảnh (TKCM tr.pdf 251–255, 291–292, xem 06/12/2026; OCR sai:
「又得奇」, 「休囚」, 「好货孬货」, 「物主吝啬」, 「天莲」 = 天蓬, 「猬狂」 = 猖狂). Cách đọc cần duyệt: bao-cao/kiem-toan-ai/2026-12-06-4b-cau-tai/QUYET_DINH.md (câu R1–R6).

Khung (kiểu câu, đánh giá điều kiện, luận đoán) dùng lại của l5_duong_ban_dung_than; mô-đun này chỉ khai mục, điều kiện mới
và mục xem mới, rồi `dang_ky(D)` gắn vào khung (l5_duong_ban_dung_than gọi ở cuối, để lượt 4c / 4d thêm mô-đun riêng mà
không sửa chung một danh sách). Mô-đun không nhập l5_duong_ban_dung_than ở đầu tệp (tránh nhập vòng): D gán lúc đăng ký.

Quy ước chung của chương (tôi tự chọn, như lượt 4a): 「X生Y」, 「X克Y」, 「比和」 giữa hai dụng thần ở hai cung = so hành cung
(横看, L5D-QH-01); khi hai bên CÙNG một cung (「地盘日干…上乘天盘之干」, 「天盘星与地盘星」) so hành của chính can / sao (so cung
với cung thì luôn 比和 — bài học 4a). 「凶神」 = 腾蛇, 白虎, 玄武 (KNCM tr.pdf 84–86). 「冲克」: khắc hoặc đối xung; cặp 2–8 chỉ
tính đối xung khi bàn phản ngâm, không phản ngâm thì xét như 比和 (TKCM tr.pdf 253 「二、八宫不遇反吟，则按比和断；反吟，
则按对冲断」).
"""
from .co_so import CUNG_CHI, HANH_CUNG, HANH_SAO, KICH_HINH, TAM_KY, doi_xung
from .l3_duong_ban import co_at_canh_hop, cung_mo

D = None   # mô-đun l5_duong_ban_dung_than, gán trong dang_ky

MA_MUC_4B = ("DB-QT", "DB-JY", "DB-TZ", "DB-MH", "DB-MM", "DB-FC", "DB-KD", "DB-HH", "DB-DK", "DB-FK", "DB-TD", "DB-CX", "DB-XR")
HUNG_THAN = frozenset("蛇白玄")   # KNCM tr.pdf 84–86: 腾蛇 「用神临蛇，一般不吉」, 白虎 「为凶煞神」, 玄武 「用神乘玄武，一般不吉」
PHUONG = "@方"                     # 「所往之方」: người dùng chọn cung (vai_chon); chưa chọn thì không xét


# ---- Vị trí riêng ----
def _vt(nc, yt: str) -> tuple:
    ban = nc.ban
    if yt == "@生门星":   # 「以生门所临之星为财星」: sao thiên bàn ở cung 生门
        return tuple(D.ViTriDB(v.cung, "thiên bàn", f"sao:{s}", yt, "L5D-QT-00", f"sao ở cung 生门 {v.cung}")
                     for v in nc.vi_tri("mon:生") for s in (ban[v.cung].thien_sao, ban[v.cung].thien_sao_ky) if s)
    if yt == "@地日上干":   # 「以上乘天盘之干为合伙之人」: can thiên bàn ở cung có 地盘日干
        # cùng tầng (phản biện 4b N4): can thiên chính ở trên can địa chính, can thiên gửi (theo 天禽) ở trên can địa gửi (Khôn 2)
        ra = []
        for v in nc.vi_tri("地盘日干"):
            o = ban[v.cung]
            cap = [(tren, duoi) for tren, duoi in ((o.thien_can, o.dia_can), (o.thien_can_ky, o.dia_can_ky))
                   if tren and duoi and duoi == v.can]
            if not cap and o.dia_can_ky == v.can and not o.thien_can_ky and o.thien_can:
                # lượt 5 (kiểm 4b HH-11): 地盘日干 là can địa gửi ở Khôn 2 mà can thiên gửi không ở đây (天禽 đi cung khác):
                # cung chỉ có một can thiên, đó là 「上乘天盘之干」; không có ghép chéo nên không trái N4
                cap = [(o.thien_can, v.can)]
            for tren, duoi in cap:
                ra.append(D.ViTriDB(v.cung, "thiên", f"can:{tren}", yt, "L5D-HH-00",
                                    f"can thiên bàn trên 地盘日干 {duoi} ở cung {v.cung}"))
        return tuple(ra)
    if yt == PHUONG:
        nc.bao("chưa chọn phương đi (「所往之方」): câu theo phương không xét được — chọn vai 方 = cung:N")
        return ()
    return None


# ---- Điều kiện mới ----
def _phan_ngam_ban(nc) -> bool:
    return bool(nc.trang_thai.phan_ngam & {"sao", "mon"})


def dieu_kien(nc, dk: tuple, vai: dict):
    loai = dk[0]
    DK, mot, hai, mo_ta = D.DieuKienDB, D._mot, D._hai, D._mo_ta
    if loai == "dong_cung":   # ("dong_cung", A, B): 「X与Y同宫」
        _, A, B = dk
        return hai(nc, vai, A, B, lambda x, y: (x.cung == y.cung, f"{mo_ta(x)}, {mo_ta(y)}"), f"{A}与{B}同宫", "L5D-QH-01")
    if loai == "noi":   # ("noi", A, "内盘" | "外盘"): cung của A ở nội / ngoại bàn (L3D-NN-01)
        _, A, nn = dk

        def kiem(x):
            co = [t.ten for t in nc.trang_thai[x.cung] if t.doi_tuong == "cung" and t.quy_tac == "L3D-NN-01"]
            return nn in co, f"cung {x.cung} của {x.yeu_to}: {'/'.join(co)}"
        return mot(nc, vai, A, kiem, f"{A}落{nn}", "L3D-NN-01")
    if loai == "xung_khac":   # ("xung_khac", A, B): 「A来冲克B宫」 — cung A khắc cung B hoặc đối xung (cặp 2–8 cần phản ngâm)
        _, A, B = dk
        pn = _phan_ngam_ban(nc)

        def kiem(x, y):
            r = "同宫" if x.cung == y.cung else D.quan_he_hanh(HANH_CUNG[x.cung], HANH_CUNG[y.cung])
            if r == "克":
                return True, f"{mo_ta(x)} khắc {mo_ta(y)}"
            if doi_xung(x.cung) == y.cung:
                if {x.cung, y.cung} == {2, 8} and not pn:
                    return False, f"cung {x.cung}–{y.cung} đối xung nhưng bàn không phản ngâm: xét như 比和 (tr.pdf 253)"
                return True, f"cung {x.cung} và cung {y.cung} đối xung" + (" (bàn phản ngâm)" if {x.cung, y.cung} == {2, 8} else "")
            return False, f"{mo_ta(x)} với {mo_ta(y)}: {r}"
        return hai(nc, vai, A, B, kiem, f"{A}宫冲克{B}宫", "L5D-QH-01")
    if loai == "can_o":   # ("can_o", A, tập can, tên): cung của A có thiên can trong tập (「乘庚辛」, 「乘丁奇」)
        _, A, tap, ten = dk

        def kiem(x):
            o = nc.ban[x.cung]
            cs = [c for c in (o.thien_can, o.thien_can_ky) if c]
            return bool(set(cs) & tap), f"cung {x.cung} thiên can {''.join(cs)}"
        return mot(nc, vai, A, kiem, ten, "L5D-QU-01")
    if loai == "mon_o":   # ("mon_o", A, tập môn[, tên]): môn ở cung của A (「天乙…景门」)
        A, tap = dk[1], dk[2]

        def kiem(x):
            m = nc.ban[x.cung].mon
            return m in tap, f"cung {x.cung} môn {m}门"
        return mot(nc, vai, A, kiem, f"{A}宫{'/'.join(sorted(tap))}门", "L5D-QU-01")
    if loai == "mon_dd":   # ("mon_dd", A, bậc, tên): vượng suy của MÔN A theo TKCM tr.pdf 169 「得时又得地，为旺相」 (QUYET_DINH 4b R1):
        # 得时 = môn 旺/相 theo tháng (L3D-VS-01); 得地 = cung sinh môn hoặc cùng hành (L3D-MC-01 义 / 比和).
        # 旺 = đủ hai; 相 = đúng một; 旺相 = ít nhất một; 休囚 = không có cái nào
        _, A, bac, ten = dk
        can = {"旺": (2,), "相": (1,), "旺相": (1, 2), "休囚": (0,)}[bac]

        def kiem(x):
            tts = [t for t in nc.trang_thai[x.cung] if t.doi_tuong == x.doi_tuong]
            vs = [t.ten for t in tts if t.quy_tac == "L3D-VS-01"]
            mc = [t.ten for t in tts if t.quy_tac == "L3D-MC-01"]
            dia = bool(set(mc) & {"义", "比和"})
            if not nc.thang:   # thiếu tháng: chỉ kết luận khi 得地 đã đủ quyết (phản biện 4b V5)
                kq = {d + t in can for t in (0, 1) for d in (dia,)}
                return (kq.pop() if len(kq) == 1 else None), (f"{mo_ta(x)}: không có trụ tháng; môn–cung {'/'.join(mc) or '?'} "
                                                             f"({'' if dia else 'không '}得地)")
            thoi = bool(set(vs) & set("旺相"))
            return (thoi + dia) in can, (f"{mo_ta(x)}: theo tháng {'/'.join(vs) or '?'} ({'' if thoi else 'không '}得时), "
                                         f"môn–cung {'/'.join(mc) or '?'} ({'' if dia else 'không '}得地)")
        return mot(nc, vai, A, kiem, ten, "L3D-VS-01")
    if loai == "sao_vs":   # ("sao_vs", A, tập, tên): bậc vượng suy của SAO A theo tháng (sơ đồ chín sao TKCM tr.pdf 137–138,
        # L3D-VS-02), hiện kèm bậc theo cung. Không theo V33: QUYET_DINH 4b R4 — 天乙 trong 放贷 / 讨债, ví dụ tác giả nói vượng suy
        # của sao đều theo tháng (TKCM-036, -043, -054)
        _, A, tap, ten = dk
        ma = "L3D-VS-02"

        def kiem(x):
            if ma == "L3D-VS-02" and not nc.thang:
                return None, "không có trụ tháng"
            co = [t for t in nc.trang_thai[x.cung] if t.doi_tuong == x.doi_tuong and t.quy_tac == ma]
            khac = [t.ten for t in nc.trang_thai[x.cung] if t.doi_tuong == x.doi_tuong and t.quy_tac in ("L3D-VS-02", "L3D-VS-03")
                    and t.quy_tac != ma]
            return any(t.ten in tap for t in co), (f"{mo_ta(x)}: {'/'.join(t.ten for t in co)} theo "
                                                   f"{'cung' if ma == 'L3D-VS-03' else 'tháng'} (R4)"
                                                   + (f"; theo {'tháng' if ma == 'L3D-VS-03' else 'cung'}: {'/'.join(khac)}" if khac else ""))
        return mot(nc, vai, A, kiem, ten, ma)
    if loai == "phuong_sao":   # ("phuong_sao", qh, P): sao thiên bàn (khách) với sao gốc địa bàn (chủ) ở cung phương P
        _, qh, P = dk          # qh: "地生天" · "比和" · "克" (hai chiều)

        def kiem(x):
            o = nc.ban[x.cung]
            dia = HANH_SAO[o.sao_goc]
            thien = [s for s in (o.thien_sao, o.thien_sao_ky) if s]
            bc = []
            for s in thien:
                ht = HANH_SAO[s]
                r = D.quan_he_hanh(dia, ht)       # 地盘星 với 天盘星
                ok = (qh == "地生天" and r == "生") or (qh == "比和" and r == "比和") or (qh == "克" and r in ("克", "被克"))
                bc.append(f"địa 天{o.sao_goc} ({dia}) với thiên 天{s} ({ht}): {r}")
                if ok:
                    return True, f"cung {x.cung}: " + bc[-1]
            return False, f"cung {x.cung}: " + "; ".join(bc)
        ten = {"地生天": "地盘星生天盘星", "比和": "天地二星比和", "克": "天地二星相克"}[qh]
        return mot(nc, vai, P, kiem, ten, "L5D-DK-00")
    if loai == "phuong_can_mo":   # ("phuong_can_mo", P): can thiên bàn ở cung phương P 入墓 hoặc 入库 (L3D-NM-01, NM-03)
        _, P = dk

        def kiem(x):
            co = [t for t in nc.trang_thai[x.cung] if t.doi_tuong.startswith("can:") and t.ten in ("入墓", "入库")
                  and t.quy_tac in ("L3D-NM-01", "L3D-NM-03")]
            return bool(co), f"cung {x.cung}: " + (", ".join(f"{t.doi_tuong[4:]} {t.ten}" for t in co) or "can thiên bàn không 入墓 / 入库")
        return mot(nc, vai, P, kiem, "天盘星所临之干入地盘墓库", "L3D-NM-03")
    if loai == "can_cua":   # ("can_cua", A, B, tên): can thiên bàn ở cung A trùng can của B (「三奇六仪又正好是行人的年干」)
        _, A, B, ten = dk
        cb = {v.can for v in vi_tri_can_vai(nc, vai, B)}

        def kiem(x):
            if not cb:
                return None, f"không có can của {B}"
            o = nc.ban[x.cung]
            cs = {c for c in (o.thien_can, o.thien_can_ky) if c}
            return bool(cs & cb), f"cung {x.cung} thiên can {''.join(sorted(cs))}; can {B} {''.join(sorted(cb))}"
        return mot(nc, vai, A, kiem, ten, "L5D-QU-04")
    if loai == "khong_tru":   # ("khong_tru", A, "giờ" | "ngày"): cung của A tuần không theo trụ đó (「时干空亡之地」)
        _, A, tru = dk

        def kiem(x):
            co = [t.ghi_chu for t in nc.trang_thai[x.cung] if t.doi_tuong == "cung" and t.ten == "空"]
            return any(tru in g for g in co), f"cung {x.cung}: " + (", ".join("空 " + g for g in co) or "không 空")
        return mot(nc, vai, A, kiem, f"{A}为{'时' if tru == 'giờ' else '日'}干空亡之地", "L3D-TK-02")
    if loai in ("mo_cua", "hinh_cua"):   # ("mo_cua", P, A): cung P là cung mộ (L3D-NM-03) / cung kích hình (L3D-KH-01) của can A
        _, P, A = dk
        ca = [v for v in vi_tri_can_vai(nc, vai, A)]

        def kiem(x):
            if not ca:
                return None, f"không có can của {A}"
            for v in ca:
                q = cung_mo(v.can) if loai == "mo_cua" else KICH_HINH.get(v.can)
                if q is not None and (2 if q == 5 else q) == x.cung:
                    return True, f"cung {x.cung} là cung {'mộ' if loai == 'mo_cua' else 'kích hình'} của {v.can} ({A})"
            return False, f"cung {x.cung}; " + ", ".join(f"{v.can}: {'mộ' if loai == 'mo_cua' else 'hình'} ở "
                                                        f"{(cung_mo(v.can) if loai == 'mo_cua' else KICH_HINH.get(v.can)) or 'không có'}"
                                                        for v in ca)
        return mot(nc, vai, P, kiem, f"{P}为{A}之{'墓' if loai == 'mo_cua' else '刑'}地",
                   "L3D-NM-03" if loai == "mo_cua" else "L3D-KH-01")
    if loai == "canh_cach":   # ("canh_cach", mã L4, tên): 庚格 có hiệu lực — trừ 庚 入墓 hoặc 空亡 (TKCM tr.pdf 292); 乙庚合 chỉ gắn cờ (lượt 5)
        _, ma, ten = dk
        tru = {"L4D-HC-13": "nam", "L4D-HC-14": "thang", "L4D-HC-15": "ngay"}.get(ma)

        def kiem(x):
            if tru and not getattr(nc, tru):   # phản biện 4b N1: thiếu trụ thì không biết có cách hay không
                return None, f"không có trụ {dict(nam='năm', thang='tháng', ngay='ngày')[tru]} để xét {ten}"
            ds = [c for c in nc.cach_cuc[x.cung] if c.quy_tac == ma]
            if not ds:
                return False, f"cung {x.cung} (庚): không có {ten}"
            bo = []
            # 「乙庚合」: chỉ gắn cờ, không loại cách (lượt 5, kiểm toán AI 2026-12-06-luot5-at-canh-hop lần 2 (d): 5 / 5 ví dụ
            # tác giả có 乙 trong cung 庚格 vẫn dùng cách; trước: loại khi can trụ là 乙 — phản biện 4b V2)
            co = co_at_canh_hop(nc.ban[x.cung])
            if any(t.doi_tuong == "can:庚" and t.ten == "入墓" for t in nc.trang_thai[x.cung]):
                bo.append("庚入墓")
            if any(t.doi_tuong == "cung" and t.ten == "空" and any(tr in t.ghi_chu for tr in KHONG_CANH) for t in nc.trang_thai[x.cung]):
                bo.append("空亡")
            return (not bo), (f"cung {x.cung}: {ten}" + (f" nhưng {', '.join(bo)} — 不为格" if bo else "")
                              + (f"; cờ {co}" if co else ""))
        return mot(nc, vai, "庚", kiem, ten, ma)
    return None


KHONG_CANH = ("giờ",)   # 「空亡」 làm 庚格 不格 (TKCM tr.pdf 292): chỉ tuần trụ giờ, như 「空亡」 các chương (QUYET_DINH 4d E1; ví dụ TKCM-085)


def vi_tri_can_vai(nc, vai, A) -> list:
    return [v for v in D.vi_tri_vai(nc, vai, A) if v.can]


# ---- Mục xem mới ----
def xem(nc, m, x, vai: dict, vt: dict):
    ban = nc.ban
    if x.ham == "cap":   # vai[0] với từng vai sau: quan hệ hành cung (横看)
        a, *bs = x.vai
        ra = []
        for b in bs:
            for va in vt[a]:
                for vb in D.vi_tri_vai(nc, vai, b):
                    r = "同宫" if va.cung == vb.cung else D.quan_he_hanh(HANH_CUNG[va.cung], HANH_CUNG[vb.cung])
                    ra.append(f"{a} cung {va.cung} với {b} cung {vb.cung}: {r}")
        return tuple(ra) or (f"{a}: không có vị trí",)
    if x.ham == "chi_cung":   # chi của cung (ứng kỳ 「地支」)
        return tuple(f"{t} ({v.yeu_to}) ở cung {v.cung}: chi {CUNG_CHI[v.cung]}" for t, ds in vt.items() for v in ds)
    if x.ham == "phuc_ngam_sinh_mon":   # 「伏吟，则生门对冲之宫地支为应期」
        pn = sorted(nc.trang_thai.phuc_ngam & {"sao", "mon"})
        if not pn:
            return ("bàn không phục ngâm (sao, môn): phép này không dùng",)
        return tuple(f"phục ngâm ({', '.join(pn)}): 生门 ở cung {v.cung}, cung đối xung {doi_xung(v.cung)} chi {CUNG_CHI[doi_xung(v.cung)]}"
                     for v in nc.vi_tri("mon:生"))
    if x.ham == "dia_can_duoi":   # can địa bàn ở cung của vai (「落宫地盘所临之干」, 「下临地盘之干」)
        return tuple(f"{t} ({v.yeu_to}) ở cung {v.cung}: can địa bàn " + "".join(c for c in (ban[v.cung].dia_can, ban[v.cung].dia_can_ky) if c)
                     for t, ds in vt.items() for v in ds)
    if x.ham == "can_tren_dia":   # 「地盘甲子戊上乘之干」
        ra = []
        for v in nc.vi_tri("dia_can:戊"):
            o = ban[v.cung]
            ra.append(f"地盘戊 ở cung {v.cung}: can thiên bàn trên nó " + "".join(c for c in (o.thien_can, o.thien_can_ky) if c))
        return tuple(ra)
    return None


# ---- Khai mục ----
def dang_ky(mod) -> list:
    """Gắn điều kiện, vị trí, mục xem mới vào khung và trả danh sách MucDB của lượt 4b (gọi từ l5_duong_ban_dung_than)."""
    global D
    D = mod
    D.DK_THEM.append(dieu_kien)
    D.VT_THEM.append(_vt)
    D.XEM_THEM.append(xem)
    C, MucDB, XemDB, H, V = D.C, D.MucDB, D.XemDB, D.H, D.V
    CAT_TINH, HUNG_TINH = D.CAT_TINH, D.HUNG_TINH
    P1, P2, P3, P4, P5 = 251, 252, 253, 254, 255

    def ko(d, ten):
        return ("khong_co", d, ten)

    def sinh(a, b):
        return ("cung", "生", a, b)

    def khac(a, b):
        return ("cung", "克", a, b)

    def bh(a, b):
        return ("cung", "比和", a, b)

    def khac2(a, b, ten="二者相克"):
        return (H, [khac(a, b), khac(b, a)], ten)

    def mon_vs(A, tap, ten):   # bậc vượng suy của MÔN: 得时 + 得地 (TKCM tr.pdf 169; QUYET_DINH 4b R1)
        return ("mon_dd", A, {"旺": "旺", "相": "相", "旺相": "旺相", "休囚死": "休囚"}[tap], ten)

    def can_mo_tuyet(A):   # can 墓 / 绝 (12 trường sinh theo cung, L3D-TS-02) hoặc 入墓 (L3D-NM-03, không tính 入库)
        return (H, [("tt", A, frozenset("墓绝"), ("L3D-TS-02",), "墓绝"),
                    ("tt", A, frozenset({"入墓"}), ("L3D-NM-01", "L3D-NM-03"), "入墓")], f"{A}墓绝")

    def mon_mo_tuyet(A):   # R3: 「墓绝 (指月令与生门之关系)」: 生门 Thổ, bảng 十二长生 TKCM tr.pdf 128 「丙火、戊土…墓在戌，绝在亥」
        assert A == "利息", A   # chỉ dùng cho 生门
        return ("thang", frozenset("戌亥"), "月令为生门墓绝之地 (戌墓 / 亥绝, 戊土 theo TKCM tr.pdf 128)")

    def hung_tc(A):   # 「凶神凶格」 ở cung của A
        return (V, [("than", A, HUNG_THAN), ("hung_cach", A)], f"{A}宫凶神凶格")

    def cat_3(A):   # 「吉门吉格吉神」: cả ba ở cung (QUYET_DINH 4a câu M2)
        return (V, [("cat_mon", A), ("cat_cach", A), ("cat_than", A)], f"{A}宫吉门吉格吉神")

    def khong_or(ds, ten):
        return (H, ds, ten)

    ds = []
    # ---------------- 经营求财 chung (TKCM tr.pdf 251–252) ----------------
    ds.append(MucDB(
        "DB-QT", "经营求财预测", "Kinh doanh cầu tài (chung)", P1,
        {"本人": ("日干",), "财": ("时干",), "资本": ("can:戊",), "利息": ("mon:生",), "货主": ("值符",), "购货": ("值使",),
         "经纪": ("than:合",), "同行": ("月干",), "财星": ("@生门星",), "行情": ("值符", "mon:景"), "项目": ("时干", "值使"),
         "财方": ("mon:开", "mon:休", "mon:生"), "地盘时干": ("地盘时干",), "开门": ("mon:开",)}, (
            C("L5D-QT-01", [mon_vs("利息", "旺", "生门落旺宫"), ("dac_ky", "利息"), ("cat_cach", "利息")], "则得利大",
              "则得利大", P1, "「生门落旺宫」: bậc vượng suy của 生门 theo tháng (R1; TKCM tr.pdf 180 「八门…按月令」); bằng chứng "
              "ghi thêm quan hệ môn–cung ở L3"),
            C("L5D-QT-02", [mon_vs("利息", "相", "生门相")], "相则平", "相则平", P1,
              "「相则平」 chỉ thay bậc 旺 (không đòi 得奇, 吉格) — tôi tự chọn, R1"),
            C("L5D-QT-03", [mon_vs("利息", "休囚死", "生门休囚")], "休囚利微", "利微", P1, "休囚 gồm 死 (bài học 4a: tập 休囚 có 死)"),
            C("L5D-QT-04", [mon_vs("利息", "休囚死", "生门休囚"), ("hung_cach", "利息")], "无利赔本", "无利赔本", P1),
            C("L5D-QT-05", [khong_or([
                (V, [khong_or([("khong", "资本"), can_mo_tuyet("资本")], "甲子戊落空亡、墓绝"), hung_tc("资本")], "甲子戊…再有凶格凶神"),
                (V, [khong_or([("khong", "利息"), ("tt", "利息", frozenset({"反吟"}), ("L3D-PP-02",), "生门反吟"),
                               mon_mo_tuyet("利息")], "生门落空亡、反吟、墓绝"), hung_tc("利息")], "生门…再有凶格凶神")],
                "甲子戊与生门落空亡，反吟、墓绝，再有凶格凶神")],
              "不仅不得财，反会招惹是非", "反会招惹是非", P1,
              "R2: 「甲子戊与生门」 = một trong hai, mỗi bên xét cung của chính nó (空亡 / 反吟 / 墓绝 + 凶格 + 凶神 cùng cung); "
              "反吟 chỉ có ở môn (L3D-PP-02)"),
            C("L5D-QT-06", [("sao_o", "资本", CAT_TINH, "甲子戊上乘吉星"), ("sao_o", "利息", CAT_TINH, "生门上乘吉星")], "事更吉", "上乘吉星",
              P1, "「甲子戊和生门」: cả hai cùng có sao tốt (QUYET_DINH 4b R2; một trong hai thì áp 89,9 % bàn); câu 乘凶星 (QT-07) "
                  "chỉ cần một bên (「含有凶的成份」); 吉星 = 心任禽辅冲 (TKCM tr.pdf 136)"),
            C("L5D-QT-07", [khong_or([("sao_o", "资本", HUNG_TINH, "甲子戊乘凶星"), ("sao_o", "利息", HUNG_TINH, "生门乘凶星")],
                                     "乘凶星")], "则含有凶的成份", "乘凶星则含有凶的成", P1, "凶星 = 蓬芮柱"),
            C("L5D-QT-08", [("noi", "资本", "内盘"), ("noi", "利息", "内盘")], "为距离近、速度快", "甲子戊与生门同落内盘", P1,
              "内盘 / 外盘 theo độn (L3D-NN-01)"),
            C("L5D-QT-09", [khong_or([(V, [("noi", "资本", "内盘"), ("noi", "利息", "外盘")], ""),
                                      (V, [("noi", "资本", "外盘"), ("noi", "利息", "内盘")], "")], "一内一外")], "则迟", "外则迟", P1),
            C("L5D-QT-10", [("noi", "资本", "外盘"), ("noi", "利息", "外盘")], "则更迟、更远", "全在外则更迟", P1),
            C("L5D-QT-11", [("dong_cung", "资本", "开门")], "则得财迅速", "则得财迅速", P1),
        ), "以日干为求测之人", ("本人", "财", "资本", "利息"),
        xem=(XemDB("L5D-QT-12", "以生门所临之星为财星", "tuong_cung", ("财星",), "以生门所临之星为财星", P1,
                   "sao, môn, thần, can, cách ở cung 生门"),
             XemDB("L5D-QT-13", "以值符和景门为行情；以时干和值使门落宫为经营项目", "tuong_cung", ("行情", "项目"),
                   "以值符和景门为行情", P1),
             XemDB("L5D-QT-14", "以开、休、生落宫为得财方向；以生门落宫为得财数量", "tuong_cung", ("财方",), "落宫为得财方向", P1,
                   "hướng = cung của 开 / 休 / 生; số = cung 生门 (số cung theo L5 khung ứng kỳ)"),
             XemDB("L5D-QT-15", "又可以地盘甲子戊上乘之干来判断得财数量", "can_tren_dia", (), "又可以地盘甲子戊上乘之干来判", P1),
             XemDB("L5D-QT-16", "又以地盘时干宫的地支定应期，为得财之年、月、日、时", "chi_cung", ("地盘时干",), "地盘时干宫的地支定应期", P1),
             XemDB("L5D-QT-17", "伏吟，则生门对冲之宫地支为应期", "phuc_ngam_sinh_mon", (), "门对冲之宫地支为应期", P2),
             XemDB("L5D-QT-18", "以月干为同行竞争者；以值符为货主，值使为购货之人；以六合为经纪人", "cap", ("本人", "同行", "货主", "购货", "经纪"),
                   "月干为同行竞争者", P1, "sách không nói chiều: hiện quan hệ cung của 日干 với từng bên")),
        ghi_chu="Phần chung của chương; mười phần nhỏ (交易…讨债) là các mục DB-JY…DB-TD. 「甲子戊」 = can 戊 thiên bàn (R3 lượt L3: "
                "dụng thần dạng can không nói lớp là thiên bàn); câu nói 「地盘」 thì lấy địa bàn.",
        vai_chon={}))

    # ---------------- (1) 交易求财 tr.pdf 252 ----------------
    ds.append(MucDB("DB-JY", "交易求财", "Giao dịch", P2, {"买主": ("日干",), "卖主": ("时干",), "经纪": ("than:合",)}, (
        C("L5D-JY-01", [sinh("买主", "卖主")], "利卖方", "日干生时干利卖方", P2),
        C("L5D-JY-02", [sinh("卖主", "买主")], "利买方", "时干生日干利买方", P2),
        C("L5D-JY-03", [khac("买主", "卖主")], "买主不要", "买主不", P2),
        C("L5D-JY-04", [khac("卖主", "买主")], "卖主不卖", "卖主不卖", P2),
        C("L5D-JY-05", [sinh("经纪", "买主")], "经纪人向买主", "经纪人向买主", P2),
        C("L5D-JY-06", [sinh("经纪", "卖主")], "经纪人向卖主", "经纪人向卖主", P2),
        C("L5D-JY-07", [khong_or([("tt", "经纪", frozenset({"入墓"}), ("L3D-NM-07",), "六合入墓"), ("khong", "经纪")], "六合入墓或空亡")],
          "必有奸诈欺瞒之事", "必有奸诈欺瞒之事", P2, "六合 nhập mộ: thần ở cung mộ của hành (L3D-NM-07)"),
        C("L5D-JY-08", [bh("买主", "卖主")], "公平交易，也主成交", "公平交易", P2, "cùng cung tính 比和 (同宫)"),
        C("L5D-JY-09", [khong_or([("khong", "买主"), ("khong", "卖主")], "日干、时干有一空亡")], "交易不成", "交易不成", P2),
    ), "一般以日干为买主", ("买主", "卖主", "经纪")))

    # ---------------- (2) 投资求财 tr.pdf 252 ----------------
    chat = [("dac_ky", "利息"), ("cat_cach", "利息"), ("sao_o", "利息", CAT_TINH, "生门宫吉星")]
    ds.append(MucDB("DB-TZ", "投资求财", "Đầu tư", P2, {"资本": ("can:戊",), "利息": ("mon:生",)}, (
        C("L5D-TZ-01", chat + [sinh("利息", "资本")], "必获倍利", "必获倍利", P2,
          "「生门落宫得奇和吉格、吉星」: cả ba ở cung 生门 (tôi tự chọn, như 「吉门吉格吉神」 câu M2 4a)"),
        C("L5D-TZ-02", [bh("利息", "资本")], "得中利", "得中利", P2,
          "「比和，得中利」: chỉ quan hệ 比和, không kế thừa ba điều kiện chất của TZ-01 (QUYET_DINH 4b R2)"),
        C("L5D-TZ-03", [khac("利息", "资本"), hung_tc("利息")], "必赔本", "凶神凶格者，必赔本", P2,
          "「又得凶神凶格」: ở cung 生门 (tôi tự chọn)"),
        C("L5D-TZ-04", [sinh("资本", "利息")], "主添加资本仍可获利", "主添加资本仍可获利", P2),
        C("L5D-TZ-05", [mon_mo_tuyet("利息"), hung_tc("利息")], "必耗尽资本", "必耗尽资本", P2,
          "「墓绝之地（指月令与生门之关系）」: tháng 戌 (墓) / 亥 (绝) của 戊土, bảng 十二长生 TKCM tr.pdf 128 (QUYET_DINH 4b R3)"),
    ), "一般以甲子戊为资本", ("资本", "利息")))

    # ---------------- (3) 买货求财 tr.pdf 252 ----------------
    ds.append(MucDB("DB-MH", "买货求财", "Mua hàng", P2, {"买主": ("日干",), "货物": ("时干",)}, (
        C("L5D-MH-01", [D.VUONG("货物"), cat_3("货物")], "为货的质量好", "为货的质量好", P2,
          "「时干宫旺相」: cung theo tháng (QUYET_DINH 4a câu M7); 「得吉门吉格又上乘吉神」 cả ba"),
        C("L5D-MH-02", [D.SUY("货物"), ko(("cat_cach", "货物"), "不得奇门吉格"), ko(("cat_than", "货物"), "不得吉神")], "质量次",
          "质量次", P2, "「奇门吉格」 = 吉格 (QUYET_DINH 4a 怀孕 Q5)"),
        C("L5D-MH-03", [D.SUY("货物"), ("hung_mon", "货物"), ("hung_cach", "货物"), ("than", "货物", frozenset("玄"))],
          "必是假冒伪劣产品或腐烂变质货物", "必是假冒伪劣产品", P2),
        C("L5D-MH-04", [sinh("货物", "买主")], "好货孬货终有利", "终有利", P2, "ảnh 「好货孬货」 (OCR mất 孬)"),
        C("L5D-MH-05", [khong_or([khac("货物", "买主"), ("khong", "货物"), can_mo_tuyet("货物")], "时干克日干，或空亡、墓绝")], "则无利",
          "时干克日干，或空亡", P2, "「空亡、墓绝」 của 时干 (can: 12 trường sinh 墓 / 绝 hoặc 入墓, không tính 入库)"),
        C("L5D-MH-06", [sinh("买主", "货物")], "为主动去买", "为主动去买", P2),
        C("L5D-MH-07", [khac("买主", "货物")], "也能买成", "也能买成", P2),
    ), "日干为买主，时干为货物", ("买主", "货物")))

    # ---------------- (4) 卖货求财 tr.pdf 252–253 ----------------
    ds.append(MucDB("DB-MM", "卖货求财", "Bán hàng", P2, {"卖方": ("值符",), "买方": ("值使",), "卖主": ("日干",), "货物": ("时干",),
                                                        "资本": ("can:戊",), "利息": ("mon:生",)}, (
        C("L5D-MM-01", [("cat_cach", "买方"), khong_or([sinh("买方", "卖方"), bh("买方", "卖方")], "生值符或二者比和")], "可以卖出",
          "可以卖出", P2, "「值使乘奇门吉格」 đi với cả hai nhánh 生 / 比和 (tôi tự chọn)"),
        C("L5D-MM-02", [khong_or([sinh("卖方", "买方"), khac("卖方", "买方"), khac("买方", "卖方")], "值符生值使，或二者相克")],
          "则卖不出去", "则卖不出去", P2),
        C("L5D-MM-03", [sinh("卖主", "货物")], "为人恋货，不肯卖", "为人恋货", P2),
        C("L5D-MM-04", [sinh("货物", "卖主")], "为货恋人，卖不出去", "为货恋人", P2),
        C("L5D-MM-05", [khac("卖主", "货物")], "虽想快速将货卖出去，但成交迟缓", "但成交迟缓", P2),
        C("L5D-MM-06", [khac("货物", "卖主")], "卖得快", "卖得快", P2),
        C("L5D-MM-07", [khong_or([sinh("货物", "资本"), sinh("货物", "利息")], "时干宫生甲子戊或生门宫")], "则可获利",
          "生甲子戊或生门宫", P2),
        C("L5D-MM-08", [ko(khong_or([sinh("货物", "资本"), sinh("货物", "利息")], "时干宫生甲子戊或生门宫"), "时干宫不生甲子戊或生门宫")],
          "则无利", "或者二者相克，则无利", P3,
          "Phản biện 4b N3: 「不生…或者二者相克」 = 时干 không sinh bên nào (相克 đã nằm trong 不生); đọc 相克 riêng từng bên thì câu "
          "trái nghĩa với MM-07 cùng áp 411 / 3.240 lượt"),
        C("L5D-MM-09", [("than", "货物", HUNG_THAN), ("hung_cach", "货物"), ("xung_khac", "货物", "卖主")], "必赔本",
          "来冲克日干宫者，必赔本", P3, "cặp cung 2–8: tr.pdf 253 「二、八宫不遇反吟，则按比和断；反吟，则按对冲断」"),
    ), "一般以值符为卖方", ("卖方", "买方", "卖主", "货物")))

    # ---------------- (5) 买卖房地产求财 tr.pdf 253 ----------------
    def fc(ma, mon, ten):
        A = ten
        return (
            C(f"L5D-FC-{ma:02d}", [("dac_ky", A), ("cat_cach", A), sinh(A, "买卖人")], f"{ten}好，对买主有利，买后可发达",
              "对买主有利", P3, "「生死二门乘三奇吉格…如果生值符宫」: mỗi môn xét riêng (tôi tự chọn)"),
            C(f"L5D-FC-{ma + 1:02d}", [ko(("cat_cach", A), "不得吉格"), sinh(A, "买卖人")], f"{ten}一般或质量差，对卖主有利，卖后发达",
              "则对卖主有利", P3),
            C(f"L5D-FC-{ma + 2:02d}", [bh(A, "买卖人")], "则主平安", "则主平安", P3, "「如果二者比和」: môn với 值符"),
            C(f"L5D-FC-{ma + 3:02d}", [mon_vs(A, "休囚死", f"{mon}门休囚无力"), hung_tc(A), khac(A, "买卖人")],
              f"{ten}不好，买后破家败财", "则主买后破家败财", P3, "「休囚无力」: môn theo tháng (R1)"),
            C(f"L5D-FC-{ma + 4:02d}", [mon_vs(A, "休囚死", f"{mon}门休囚无力"), hung_tc(A), sinh("买卖人", A)],
              f"{ten}不好，必因此宅产而破败不利", "则必因此宅产而破败不利", P3),
        )
    ds.append(MucDB("DB-FC", "买卖房地产求财", "Mua bán nhà đất", P3,
                    {"房屋": ("mon:生",), "地皮": ("mon:死",), "买卖人": ("值符",), "本人": ("日干",), "时干": ("时干",)},
                    fc(1, "生", "房屋") + fc(6, "死", "地皮"), "一般以生门为住宅", ("房屋", "地皮", "买卖人"),
                    xem=(XemDB("L5D-FC-11", "又可以日干为买主或卖主，以生门为房屋、以死门为地皮，看其二者之间的生克关系", "cap",
                               ("本人", "房屋", "地皮"), "看其二者之间的生克关系", P3, "sách không nói chiều: hiện quan hệ"),
                         XemDB("L5D-FC-12", "还可以日干为买主或卖主，以时干为房屋或地皮，来看其二者之间的生克关系", "cap",
                               ("本人", "时干"), "以时干为房屋或地皮", P3)),
                    ghi_chu="Lời 「说明房屋和地皮好 / 一般或质量差 / 不好」 ghép vào lời câu; mỗi câu có bản cho 生门 (房屋) và 死门 (地皮)."))

    # ---------------- (6) 开店求财 tr.pdf 253 ----------------
    tot_kd = [mon_vs("店", "旺相", "开门乘旺相之气"), ("dac_ky", "店"), ("sao_o", "店", CAT_TINH, "开门宫吉星"), ("cat_cach", "店"),
              ("cat_than", "店")]
    ds.append(MucDB("DB-KD", "开店求财", "Mở cửa hàng", P3, {"本人": ("日干",), "店": ("mon:开",), "店铺": ("时干",), "顾客": ("时干",)}, (
        C("L5D-KD-01", tot_kd + [sinh("店", "本人")], "为大吉大利", "为大吉大利", P3,
          "「乘旺相之气」: 开门 theo tháng (R1); 「带三奇、吉星、吉格、吉神」: cả bốn ở cung 开门"),
        C("L5D-KD-02", [bh("店", "本人")], "比和者次吉", "比和者次吉", P3,
          "「比和者次吉」: chỉ quan hệ 比和, không kế thừa điều kiện chất của KD-01 (như TZ-02, QUYET_DINH 4b R2; phản biện V1)"),
        C("L5D-KD-03", [khong_or([("tt", "店", frozenset({"入墓"}), ("L3D-NM-04",), "开门入墓"), ("khong", "店"),
                                  ("tt", "店", frozenset({"反吟"}), ("L3D-PP-02",), "开门反吟")], "开门入墓、空亡或反吟")],
          "则未开者开不成，已开者可能停产或关门", "已开者可能停产", P3, "入墓 của môn cần trụ tháng (L3D-NM-04, phản biện 4a A1); môn 旺相 ở cung mộ là 入库, không tính (KNCM tr.pdf 77; "
          "TKCM-090 tr.pdf 363 vẫn gọi 「开门入墓」 — QUYET_DINH 4d E2)"),
        C("L5D-KD-04", [("than", "店", HUNG_THAN), ("hung_cach", "店"), ("xung_khac", "店", "本人")], "必破耗折本，因开店而破财",
          "必破耗折本", P3),
        C("L5D-KD-05", [cat_3("顾客"), D.VUONG("顾客"), khong_or([sinh("顾客", "店"), sinh("店", "顾客")], "与开门相生")], "则顾客多",
          "则顾客多", P3, "「旺相之气」 của 时干: cung theo tháng (M7 4a)"),
        C("L5D-KD-06", [ko((V, [cat_3("顾客"), D.VUONG("顾客")]), "不乘吉门吉格吉神和旺相之气"),
                        ko(khong_or([sinh("顾客", "店"), sinh("店", "顾客")], ""), "不与开门相生")], "则顾客少", "则顾客少", P3,
          "「反之」 = đảo cả hai vế (QUYET_DINH 4a câu M2)"),
    ), "开门为其商场", ("本人", "店"),
        xem=(XemDB("L5D-KD-07", "也可以日干为求测之人，以时干为店铺，看其二者的旺相休囚及其生克关系", "cap", ("本人", "店铺"),
                   "以时干为店铺", P3, "vượng suy: L5 khung (cao_thap)"),)))

    # ---------------- (7) 合伙求财 tr.pdf 254 ----------------
    ds.append(MucDB("DB-HH", "合伙求财", "Hùn hạp", P4, {"我": ("日干",), "伙": ("时干",), "利息": ("mon:生",),
                                                     "地日": ("地盘日干",), "天干": ("@地日上干",)}, (
        C("L5D-HH-01", [("cat_cach", "伙"), sinh("伙", "我")], "对我方有利", "对我方有利", P4, "「时干乘奇门吉格」: 吉格 ở cung 时干"),
        C("L5D-HH-02", [sinh("我", "伙")], "对他方有利", "日干宫生时干宫者", P4),
        C("L5D-HH-03", [bh("我", "伙")], "公平", "比和者，公平", P4),
        C("L5D-HH-04", [khac("伙", "我")], "对我不利", "对我不利", P4),
        C("L5D-HH-05", [khac("我", "伙")], "对他不利", "他不利", P4),
        C("L5D-HH-06", [sinh("利息", "我")], "吉", "生门宫生我则吉", P4),
        C("L5D-HH-07", [khac("利息", "我")], "不吉", "克我则不吉", P4),
        C("L5D-HH-08", [("hanh", "生", "天干", "地日")], "对我方有利", "干生地盘日干者，对我方有利", P4,
          "地盘日干 và can thiên bàn trên nó cùng một cung: so hành của chính hai can (so cung luôn 比和)"),
        C("L5D-HH-09", [("hanh", "生", "地日", "天干")], "对他方有利", "地盘日干生天盘之干者", P4),
        C("L5D-HH-10", [("hanh", "比和", "地日", "天干")], "公平", "比和者公平", P4),
        C("L5D-HH-11", [khong_or([("hanh", "克", "地日", "天干"), ("hanh", "克", "天干", "地日")], "二者相克")], "则不成，成则不顺利",
          "二者相克则不成", P4),
    ), "一般以日干为我方", ("我", "伙", "利息")))

    # ---------------- (8) 贷款或借钱 tr.pdf 254 ----------------
    ds.append(MucDB("DB-DK", "贷款或借钱", "Vay tiền", P4, {"银行": ("值符",), "借贷": ("值使",), "方": (PHUONG,)}, (
        C("L5D-DK-01", [khong_or([sinh("银行", "借贷"), khac("借贷", "银行")], "值符生值使，或值使克值符")], "可以借到或贷到",
          "可以借到或贷到", P4),
        C("L5D-DK-02", [khong_or([khac("银行", "借贷"), sinh("借贷", "银行")], "值符克值使，或值使生值符")], "则借贷不遂", "则借贷不遂", P4),
        C("L5D-DK-03", [khong_or([("khong", "银行"), ("khong", "借贷")], "值符与值使有一方空亡")], "也主借贷不成", "也主借贷不成", P4),
        C("L5D-DK-04", [("phuong_sao", "地生天", "方")], "必借给或贷给", "必借给或贷给", P4,
          "天盘星 = khách (người vay), 地盘星 = chủ (ngân hàng) ở cung phương đi; hai sao cùng cung nên so hành của chính sao"),
        C("L5D-DK-05", [("phuong_sao", "比和", "方")], "虽然肯借贷，但必迟疑", "但必迟疑", P4),
        C("L5D-DK-06", [("phuong_sao", "克", "方")], "主不借，反惹羞辱", "相克主不借", P4),
        C("L5D-DK-07", [("phuong_can_mo", "方")], "则物主吝啬，不肯借", "入地盘墓库者", P4,
          "ảnh 「物主吝啬」 (OCR mất 吝啬); 「墓库」: tính cả 入墓 lẫn 入库"),
        C("L5D-DK-08", [("khong", "方")], "则说明物主无钱或人不在，去了也借贷不成", "则说明物主无钱或人", P4),
    ), "值使为借贷之人", ("银行", "借贷"),
        vai_chon={"方": ((PHUONG,),) + tuple((f"cung:{p}",) for p in (1, 8, 3, 4, 9, 2, 7, 6))},
        ghi_chu="「所往之方」: người dùng chọn cung phương đi (vai 方 = cung:N); không chọn thì câu DK-04…08 không xét được."))

    # ---------------- (9) 放贷 tr.pdf 254 ----------------
    ds.append(MucDB("DB-FK", "放贷", "Cho vay", P4, {"放贷": ("值符",), "借贷": ("天乙",), "利息": ("mon:生",)}, (
        C("L5D-FK-01", [khac("放贷", "借贷")], "吉", "值符克天乙落宫吉", P4),
        C("L5D-FK-02", [khac("借贷", "放贷")], "凶", "天乙克值符落宫凶", P4),
        C("L5D-FK-03", [sinh("借贷", "放贷")], "吉", "天乙生值符", P4),
        C("L5D-FK-04", [sinh("放贷", "借贷")], "凶", "值符生天乙落宫凶", P4),
        C("L5D-FK-05", [khac("利息", "放贷"), khac("借贷", "放贷")], "放出之款损失殆尽", "放出之款损失殆尽", P4),
        C("L5D-FK-06", [sinh("利息", "放贷"), sinh("借贷", "放贷")], "本息全还", "本息全还", P4),
        C("L5D-FK-07", [khong_or([(V, [sinh("利息", "放贷"), khac("借贷", "放贷")], ""),
                                  (V, [khac("利息", "放贷"), sinh("借贷", "放贷")], "")], "生门与天乙有一生一克值符宫")],
          "借出之款不能全还或迟还", "借出之", P4),
        C("L5D-FK-08", [("sao_vs", "借贷", frozenset("休囚死废"), "天乙落宫休囚无力"), sinh("借贷", "放贷")],
          "是无力偿还，结局是不全还或迟还", "是无力", P4,
          "「天乙落宫休囚」: 天乙 là sao, bậc vượng suy theo tháng (sơ đồ chín sao) — QUYET_DINH 4b R4"),
    ), "天乙（值符落宫原地盘之星)为借贷人", ("放贷", "借贷", "利息"),
        ghi_chu="天乙 = sao gốc địa bàn của cung Trực Phù đến (L5D-QU-06, R16)."))

    # ---------------- (10) 讨债 tr.pdf 254–255 ----------------
    ds.append(MucDB("DB-TD", "讨债", "Đòi nợ", P4, {"债主": ("值符",), "欠债": ("天乙",), "讨债": ("mon:伤",), "资本": ("can:戊",),
                                               "开门": ("mon:开",)}, (
        C("L5D-TD-01", [khac("讨债", "欠债")], "讨债人实心实意去讨", "讨债人实心实意去讨", P5),
        C("L5D-TD-02", [khac("欠债", "讨债")], "彼此争斗不服", "彼此争斗不", P5),
        C("L5D-TD-03", [sinh("讨债", "债主"), sinh("欠债", "债主")], "本息全能追回", "本息全能追回", P5),
        C("L5D-TD-04", [khac("讨债", "债主"), khac("欠债", "债主")], "本息不还", "本息不还", P5),
        C("L5D-TD-05", [sinh("讨债", "债主"), khac("讨债", "欠债")], "能讨回", "能讨回", P5),
        C("L5D-TD-06", [sinh("讨债", "欠债"), khac("讨债", "债主")], "讨不回", "克值符，讨", P5),
        C("L5D-TD-07", [("sao_vs", "欠债", frozenset("旺相"), "天乙旺相"), khac("欠债", "讨债")], "虽有能力，但不还", "虽有能力", P5,
          "天乙 vượng suy theo tháng (R4)"),
        C("L5D-TD-08", [("sao_vs", "欠债", frozenset("休囚死废"), "天乙休囚"), sinh("欠债", "讨债")], "虽有心还，而无力量，即使还，也还不全",
          "也还不全", P5),
        C("L5D-TD-09", [("can_o", "欠债", frozenset("庚辛"), "天乙乘庚辛"), khac("欠债", "债主")], "必有经官之事", "必有经官之事", P5,
          "「乘庚辛」: can thiên bàn ở cung 天乙"),
        C("L5D-TD-10", [khac("债主", "欠债"), ("cung_la", "欠债", frozenset({4}), "天乙落四宫"),
                        khong_or([("can_o", "欠债", frozenset("丁"), "乘丁奇"), ("mon_o", "欠债", frozenset("景"), "景门")], "乘丁奇或景门")],
          "也有经官之事", "也有经官之事", P5, "R5: 「天乙乘丁奇或景门落四宫」 = 天乙 ở cung 4 kèm 丁 hoặc 景门 (cung 4 có 杜门 gốc 「主执法机关」)"),
        C("L5D-TD-11", [("dong_cung", "资本", "开门"), ("noi", "资本", "内盘")], "其债速还", "其债速还", P5, "「甲子戊会开门落内盘」"),
        C("L5D-TD-12", [khong_or([("sao_o", "欠债", frozenset("蓬"), "天乙乘天蓬"), ("than", "欠债", frozenset("玄"))], "天乙乘天蓬或玄武"),
                        khac("欠债", "债主")], "欠债人存心不还", "人存心不还", P5,
          "「天乙乘天蓬」: 天乙 chính là 天蓬 (天乙 là sao) hoặc 天蓬 cùng cung"),
    ), "值符为放债之人", ("债主", "欠债", "讨债")))

    # ================= 出行出国 TKCM tr.pdf 291–292 =================
    Q1, Q2 = 291, 292

    def cat_mc(A):
        return (V, [("cat_mon", A), ("cat_cach", A)], f"{A}宫吉门吉格")

    def xe(ma, duong, xe_, cach, loi, khoa, gc=""):   # câu xe / thuyền: cách ở cung đường hoặc cung xe (một trong hai)
        tap, ten = cach
        return C(ma, [khong_or([("co_cach", duong, tap), ("co_cach", xe_, tap)], ten)], loi, khoa, Q1, gc)

    def o1b(A):   # R6: A đứng ở chính cung phương và bị 刑 / 墓 / 空 (theo giờ) tại đó
        return (V, [("dong_cung", A, "方"), (H, [("hinh_cua", "方", A), ("mo_cua", "方", A), ("khong_tru", "方", "giờ")],
                                              f"{A}刑、墓、空亡")], f"{A}落出行方位之宫而刑墓空")

    def canh(k, ma, ten):
        return ("canh_cach", ma, ten)

    CANH = [("L4D-HC-13", "年格"), ("L4D-HC-14", "月格"), ("L4D-HC-15", "日格"), ("L4D-HC-17", "时格")]
    ds.append(MucDB("DB-CX", "出行出国预测", "Đi xa, xuất ngoại", Q1,
                    {"本人": ("日干",), "方": (PHUONG,), "时干": ("时干",), "年命": ("年命",), "道路": ("mon:景",), "车": ("mon:伤",),
                     "水路": ("mon:休",), "船": ("mon:伤",), "航线": ("than:天",), "飞机": ("mon:开",), "开门": ("mon:开",),
                     }, (
        C("L5D-CX-01", [cat_mc("方"), sinh("方", "本人")], "则为顺利", "则为顺利", Q1, "「有吉格吉门来生日干落宫」: cung phương có cả 吉门 và 吉格"),
        C("L5D-CX-02", [ko(cat_mc("方"), "无吉门吉格"), bh("方", "本人")], "也为顺利", "也为顺利", Q1,
          "「如果无吉门吉格」: phần bù của CX-01 (không đủ cả 吉门 lẫn 吉格; phản biện 4b V3, ví dụ TKCM-060 方 có 吉门 + 比和 → 顺利); "
          "「该方向地盘宫与日干落宫比和」: hành cung"),
        C("L5D-CX-03", [cat_mc("本人"), khac("本人", "方")], "也可出行", "也可出行", Q1),
        C("L5D-CX-04", [cat_mc("方"), khac("方", "本人")], "虽勉强可行，但必不顺", "但必不顺", Q1),
        C("L5D-CX-05", [(V, [("hung_mon", "方"), ("hung_cach", "方")], "所往之方遇凶门凶格"), ("xung_khac", "方", "本人")], "则大凶",
          "则大凶", Q1, "「冲克」 như chương 求财 (cặp 2–8 cần phản ngâm)"),
        C("L5D-CX-06", [khong_or([("khong_tru", "方", "giờ"), ("mo_cua", "方", "本人")], "所往之方为时干空亡之地或为日干之墓地")], "则不利",
          "墓地，则不利", Q1, "时干空亡 = tuần không theo trụ giờ; 日干之墓地 = cung mộ của can ngày (L3D-NM-03)"),
        C("L5D-CX-07", [khong_or([o1b("本人"), o1b("年命")], "日干或年命刑、墓、空亡出行方位之宫")], "也为不利", "也为不", Q1,
          "QUYET_DINH 4b R6: 日干 / 年命 đứng ngay cung phương đi và bị 击刑 / 入墓 / 空亡 ở đó; 空 theo trụ giờ (ví dụ chương 出行 "
          "tác giả tính 空 theo tuần giờ 5/5 chỗ)"),
        xe("L5D-CX-08", "道路", "车", (("L4D-HC-06",), "遇白入荧凶格"), "(乘车) 易遭盗贼", "凶格易遭盗贼", "道路 = cung 景门, 车 = cung 伤门; một trong hai"),
        xe("L5D-CX-09", "道路", "车", (("L4D-HC-05",), "逢荧入白凶格"), "(乘车) 则可能碰上火灾", "则可能碰上火灾"),
        C("L5D-CX-10", [khong_or([("sao_o", "道路", frozenset("蓬"), "道路临天蓬"), ("than", "道路", frozenset("玄")),
                                  ("sao_o", "车", frozenset("蓬"), "车临天蓬"), ("than", "车", frozenset("玄"))], "临天蓬、玄武")],
          "(乘车) 可能被盗或丢失钱物", "被盗或丢失钱物", Q1),
        xe("L5D-CX-11", "水路", "船", (("L4D-HC-01", "L4D-HC-02"), "遇青龙逃走或白虎猖狂凶格"), "(乘船) 可能遭遇风暴", "可能遭遇风暴",
           "水路 = cung 休门, 船 = cung 伤门"),
        C("L5D-CX-12", [khong_or([("co_cach", "水路", ("L4D-HC-03", "L4D-HC-04")), ("co_cach", "船", ("L4D-HC-03", "L4D-HC-04"))],
                                 "碰上雀投江、蛇夭矫凶格")], "(乘船) 则可能有沉船的危险", "则可能有沉船的危险", Q1),
        C("L5D-CX-13", [("noi", "本人", "内盘"), ("noi", "时干", "内盘")], "则行期近", "则行期近", Q2),
        C("L5D-CX-14", [("noi", "本人", "外盘"), ("noi", "时干", "外盘")], "则行期远", "外盘则行期远", Q2),
        C("L5D-CX-15", [khong_or([(V, [("noi", "本人", "内盘"), ("noi", "时干", "外盘")], ""),
                                  (V, [("noi", "本人", "外盘"), ("noi", "时干", "内盘")], "")], "一内一外")], "也主行期远", "也主行期远", Q2),
    ), "一般以日干落宫为出行之人", ("本人", "时干"),
        xem=(XemDB("L5D-CX-26", "同时，也可兼看日干与时干的关系", "cap", ("本人", "时干"), "也可兼看日干与时干的关系", Q1),
             XemDB("L5D-CX-27", "如果坐飞机出行，可以九天所临之宫为航线，以开门为飞机，看其临官状态、格局如何", "tuong_cung", ("航线", "飞机"),
                   "以开门为飞机", Q1, "chữ 「临官」 theo ảnh TKCM tr.pdf 291 [in 271] (trước 18/12/2026 chép nhầm 「临宫」; bảng cuối dòng 15 "
                   "04-diem-can-anh-chon.md)"),
             XemDB("L5D-CX-28", "一般以开门落宫地盘所临之干为具体出发时间", "dia_can_duoi", ("开门",), "为具体出发", Q2),
             XemDB("L5D-CX-29", "一般以出门之日的日干落宫下临地盘之干为归来日期", "dia_can_duoi", ("本人",), "临地盘之干为归来日期", Q2)),
        vai_chon={"方": ((PHUONG,),) + tuple((f"cung:{p}",) for p in (1, 8, 3, 4, 9, 2, 7, 6)), "本人": (("日干",), ("月干",))},
        ghi_chu="「所往之方」: người dùng chọn cung phương đi (vai 方 = hướng địa lý thật từ nơi đang ở, như ví dụ TKCM-055…061); "
                "không chọn thì câu theo phương không xét được. 本人 mặc định 日干 (người hỏi tự đi); người khác đi thì ví dụ TKCM-055, "
                "-057 lấy 月干. Câu (乘车) / (乘船) chỉ đọc khi đi xe / thuyền; đi máy bay xem CX-27."))

    # 行人归期 (cùng trang 292): tách mục riêng — câu hỏi người đi xa bao giờ về, không phải câu hỏi chuyến đi của mình
    ds.append(MucDB("DB-XR", "行人归期", "Người đi xa bao giờ về", Q2,
                    {"时干": ("时干",), "庚": ("can:庚",), "行人": ("年命",), "行人星": ("sao:蓬",)}, (
        *[C(f"L5D-CX-{16 + i}", [canh(i, ma, ten)], loi, khoa, Q2, "庚格: 庚 thiên bàn trên địa can trùng can trụ (L4); trừ 庚入墓, "
            "空亡 (「何谓不格」)" if i == 0 else "")
          for i, ((ma, ten), loi, khoa) in enumerate(zip(CANH, ("年内必归", "月内归来", "当日即回", "本时辰内即归"),
                                                          ("年内必归", "月内归来", "当日即回", "本时辰内即归")))],
        C("L5D-CX-20", [ko(khong_or([canh(i, ma, ten) for i, (ma, ten) in enumerate(CANH)], ""), "不逢格")], "则不归", "不逢格，则不归", Q2),
        C("L5D-CX-21", [("sao_o", "时干", frozenset("蓬芮"), "时干临天蓬或天芮")], "则可归来，时干就是归期", "则可归", Q2, "古人经验"),
        C("L5D-CX-22", [("phuc_ngam", ("sao", "mon"))], "伏吟不来", "伏吟不来", Q2, "phục ngâm cả bàn (sao hoặc môn)"),
        C("L5D-CX-23", [("phan_ngam", ("sao", "mon"))], "反吟来", "反吟来", Q2),
        C("L5D-CX-24", [("dac_ky", "行人星"), ("cat_mon", "行人星"),
                        ("can_cua", "行人星", "行人", "三奇六仪又正好是行人的年干")], "则马上可以回来", "则马上可以回来", Q2,
          "用神 = 天蓬 (ngoài nghìn dặm) / 天芮 (trong nghìn dặm), vai_chon; 「三奇六仪…行人的年干」: can thiên bàn ở cung 用神 là can "
          "năm sinh của người đi (年命)"),
        C("L5D-CX-25", [("sao_o", "行人", D.HUNG_TINH, "凶星临行人年干"), ("hung_mon", "行人")], "必有妨碍不能回来", "必有妨碍不能回来", Q2,
          "行人年干 = 年命 (cần năm sinh)"),
    ), "预测行人在外吉凶", ("行人星", "行人"),
        xem=(XemDB("L5D-CX-30", "预测行人在外吉凶，一般以用神及其年命落宫所临星、门、宫、神及其格局好坏旺衰来判断", "tuong_cung",
                   ("行人星", "行人"), "预测行人在外吉凶", Q2,
                   "「阴日以庚上之干为归期，阳日以庚下之干为归期」: ứng kỳ L5 khung (L5D-UK-07)"),),
        vai_chon={"行人星": (("sao:蓬",), ("sao:芮",))},
        ghi_chu="Chương 出行 không có ví dụ hỏi ngày về (庚格 dùng ở chương 行人走失). 行人星: 天蓬 "
                "(「行人在千里之外」, mặc định) hoặc 天芮 (「千里之内」). 行人年干 = 年命 (cần năm sinh)."))
    return ds

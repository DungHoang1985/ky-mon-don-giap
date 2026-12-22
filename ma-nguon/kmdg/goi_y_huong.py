# -*- coding: utf-8 -*-
"""Gợi ý hướng Phi Bàn (lượt LL-3; ke-hoach/KE_HOACH_LOI_LUAN.md mục 4, 5): ghép lúc chạy theo công thức, không viết sẵn bằng
AI, không đổi kết quả luận đoán. Tiêu chí: bao-cao/luot-ll3/TIEU_CHI.md. Bản sau kiểm toán Gemini 09/12/2026
(bao-cao/kiem-toan-ai/2026-12-09-goi-y-huong-ll3/XU-LY.md).

Chế độ theo việc (quy-tac/che_do_huong.csv, bảng `CHE_DO_HUONG`):
- `khong`  → None (web không hiện bảng hướng; mục vẫn có thể cần người dùng nhập hướng: `can_nhap_huong`).
- `sach`, `xuat_hanh` → chấm 8 hướng (cung 1–4, 6–9; Phi Bàn Trung cung 5 không là hướng):
  * Bậc 1 (chỉ `sach`): câu của chính việc có điều kiện dùng hướng (vai có yếu tố `huong`) được xét lại với từng cung trên
    cùng bàn L0–L4 (không chạy lại cả luận đoán); áp `uu_tien` (L5-QU-15) như luận đoán; quy đổi phía ta như lời luận
    (LL-PH-01); câu `chua_chac`, `trung`, `ung_ky` không dùng để xếp. Câu chính quyết, không có thì dùng câu phụ.
    Có câu xấu mà không câu tốt → `tranh`; chỉ câu tốt → `nen`; còn lại (tốt lẫn xấu, câu hai vế) → `trung`.
  * Bậc 2 (`xuat_hanh` và `sach` trừ `SACH_RIENG`): phép xem hướng xuất hành CQ 占出行谋干 (DT-CH, tr.pdf 53 [in 38]) áp
    cho từng cung (mẫu LL-HG-01): cung Không vong (giờ hoặc ngày, như điều kiện `khong` của L5) hoặc là mộ của can ngày
    「若临空亡入墓之方」 → `tranh`; cung có cách xấu L4 đủ hiệu lực mà khắc / xung cung can ngày (vế 「再被凶门凶格来冲克日干」,
    chỉ xét 凶格 vì CQ không định nghĩa 凶门; LL-HG-05) → `tranh`; cát môn + cát cách (QU-06) + hành cung sinh cung can ngày
    「往必大利」 → `nen` mạnh; như trên mà tỷ hòa 「亦利」 (cách đọc của DT-CH-02) → `nen` nhẹ; còn lại 「反此不利」 →
    `khong_thuan`.
  * `SACH_RIENG` (dời nhà, xuất quân theo bản cung, hướng làm việc): sách có phép riêng cho hướng nên không dùng phép xuất
    hành; hướng không có câu nào của việc áp → `chua_ro`.
  * Xếp (LL-HG-04): bậc 1 có kết quả thì theo bậc 1, không thì theo bậc 2. Chặn (LL-HG-03): `nen` mà cung Không vong, là mộ
    của can ngày, Môn bức (L4-HC-25) hoặc có cách xấu L4 (đủ hiệu lực) → `trung`; `trung` có câu xấu mà cung Không vong / mộ
    → `tranh`.
  * Bậc 3: thế cung hướng (LL-TC-01, `loi_luan.the_mot_cung`) chỉ cộng vào `diem` để xếp trong cùng bậc.
  * `diem` = 2 × (số câu tốt − số câu xấu ở bậc 1) + bậc 2 (mạnh +2, nhẹ +1, không thuận 0, tránh −2; không dùng bậc 2 → 0) +
    thế cung. Chỉ so trong cùng `xep`.
  * `hang_dau`: tối đa 2 hướng `nen` điểm cao nhất, 2 hướng `tranh` điểm thấp nhất (bằng điểm: cung số nhỏ trước).
- `phuong_sach` → không chấm 8 hướng; báo phương bàn tự chỉ (`PHUONG_SACH_MUC`: vai / câu sách dùng để chỉ phương).

Đầu ra: {che_do, huong: [{cung, phuong, xep, theo, diem, ly_do}], hang_dau: {nen, tranh}, phuong_sach: [{cung, phuong,
chu_de, noi, loi, loai, ma, nguon}], vi_sao: [ý chung], ban_than: str | None}. Mọi chuỗi viết sẵn tiếng Việt, không chữ Hán,
không mã (kiểm: `kiem_goi_y_huong`).
"""
import re
from dataclasses import replace

from .co_so import CAT_MON, VONG_8
from .l5_quan_he import cach_cat_tinh, danh_gia
from .loi import ChuaCoNguon
from .loi_luan import GIUA, MAU, PHUONG, _ghep_ten, _quy_doi, _y, the_mot_cung

KV_LOI = "đang “trống” (tên sách: Không vong)"  # lý do chặn: cung Không vong (SD-4: ý trước, tên sách trong ngoặc)
from .nhan_cau_bang import CHE_DO_HUONG, CHUA_CHAC, NHAN_CAU
from .ten_viet import MON_VIET, viet

HUONG_8 = VONG_8  # 8 hướng = 8 cung ngoài (Trung cung 5 không là hướng); đầu ra xếp theo số cung: sorted(HUONG_8)
XEP = ("nen", "trung", "khong_thuan", "tranh", "chua_ro")
XEP_LOI = {"nen": "thuận", "trung": "lẫn tốt xấu", "khong_thuan": "không thuận", "tranh": "nên tránh",
           "chua_ro": "sách không có lời riêng"}
DIEM_BAC_2 = {"manh": 2, "nhe": 1, "khong_thuan": 0, "tranh": -2, "chua_xet": 0}
TOI_DA_HANG_DAU = 2
TOI_DA_CAU_BAC_1 = 3
# Việc chế độ `sach` có phép chọn hướng riêng của sách (không phải đi tới gặp người / xin việc): không dùng phép xuất hành.
SACH_RIENG = frozenset(("DT-QY", "DT-VB", "DT-YQ"))

# Phương bàn tự chỉ (chế độ `phuong_sach`): mục → ((vai hoặc yếu tố, mã nguồn, chủ đề, loại, lời cho cung 5 | None), …).
# Lời: "{chủ đề}: phía X". Nguồn: câu / đoạn CQ nói phương = cung của vai (bản chữ CQ tr.pdf 61–74, đọc 09/12/2026).
# ZQ: sách chỉ nơi theo cung, không nói chữ "phương" → suy luận LL-HG-02.
PHUONG_SACH_MUC = {
    "DT-BD": (("方", "DT-BD-01", "Phương truy bắt kẻ trộm", "sach", None),),
    "DT-BH": (("方", "DT-BH-01", "Phương truy bắt kẻ trộm", "sach", None),),
    "DT-BN": (("杜", "DT-BN-01", "Hướng nên lánh nạn", "sach", None),),
    "DT-BT": (("癸", "DT-BT", "Hướng kẻ bỏ trốn đã đi", "sach", None),),
    "DT-HF": (("人", "DT-HF-01", "Hướng trẻ nhỏ đi lạc đang ở", "sach", None),
              ("than_don:阴", "DT-HF", "Nếu là người hầu nữ bỏ đi, hướng người ấy đang ở", "sach", None)),
    "DT-LX": (("畜", "DT-LX-01", "Hướng tìm la, lừa, xe thuyền", "sach", None),
              ("mon:死", "DT-LX-01", "Hướng tìm trâu, bò, dê", "sach", None)),
    "DT-NB": (("奴", "DT-NB-01", "Hướng tìm người hầu nam", "sach", None),
              ("sao:芮", "DT-NB-01", "Hướng tìm người hầu nữ", "sach", None)),
    "DT-NY": (("死", "DT-NY", "Hướng tìm trâu, bò, dê", "sach", None),),
    "DT-QC": (("财方", "DT-QC", "Hướng của nguồn tiền", "sach", None),),
    "DT-ZB": (("人", "DT-ZB", "Hướng con cháu, trẻ nhỏ đi lạc đang ở", "sach", None),
              ("sao:柱", "DT-ZB", "Nếu là bé gái nhỏ đi lạc, hướng tìm", "sach", None)),
    "DT-ZM": (("景", "DT-ZM-09", "Hướng tìm gia súc, xe thuyền", "sach", None),),
    "DT-ZN": (("奴", "DT-ZN-08", "Hướng tìm người hầu bỏ trốn", "sach", None),),
    "DT-ZQ": (("人", "DT-ZQ", "Hướng tìm người thiếp bỏ đi", "suy_luan", "ngay quanh chỗ mình (nhà hàng xóm hai bên)"),
              ("sao:芮", "DT-ZQ", "Nếu là người hầu nữ (tì) bỏ đi, hướng tìm", "suy_luan",
               "ngay quanh chỗ mình (nhà hàng xóm hai bên)")),
    "DT-ZS": (("逃", "DT-ZS-05", "Hướng người hoặc vật bị mất", "sach", None),),
}
# DT-CF: câu sách tự ghi phương theo sao của kẻ trộm (藏于西南… / 西北… / 东北… / 东南…): câu áp → cung của phương đó.
PHUONG_CAU = {"DT-CF-01": 2, "DT-CF-02": 2, "DT-CF-03": 6, "DT-CF-04": 8, "DT-CF-05": 4}
TACH = re.compile(r"[:@,]")


def _chuoi(x):
    """Mọi chuỗi trong một điều kiện lồng (tuple / list / set)."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, (tuple, list, set, frozenset)):
        for y in x:
            yield from _chuoi(y)


def _co_huong(s: str) -> bool:
    """Chuỗi yếu tố có mảnh đúng bằng `huong` (tách theo : @ ,), không khớp nhầm "phuong", "thuong"."""
    return "huong" in TACH.split(s)


def ten_vai_huong(vai: dict) -> set:
    """Tên vai có yếu tố dùng hướng người nhập (`huong`, `sao_tai:huong`…)."""
    return {t for t, yt in vai.items() if any(_co_huong(s) for s in _chuoi(yt))}


def cau_dung_huong(m, vai: dict) -> list:
    """Câu của mục có điều kiện tham chiếu vai hướng (hoặc yếu tố `huong` trực tiếp)."""
    th = ten_vai_huong(vai)
    return [c for c in m.cau if any(s in th or _co_huong(s) for s in _chuoi(c.dk))]


def _vi_tri(nc, vai: dict, x: str) -> tuple:
    yt = vai.get(x, x)
    try:
        return tuple(v for y in (yt if isinstance(yt, tuple) else (yt,)) for v in nc.vi_tri(y))
    except ChuaCoNguon:
        return ()


def _trang(ma: str) -> str:
    from .xuat_json import nguon
    ng = nguon(ma)
    tr = ng.get("tr_in") or (f"pdf {ng['tr_pdf']}" if ng.get("tr_pdf") else None)
    return f" (dựa trên Kỳ Môn Chỉ Quy tr. {tr})" if tr else ""


# ---------------------------------------------------------------- bậc 1: câu của chính việc

def ap_moi_huong(m, ld, nc, vai: dict) -> dict:
    """{cung: [CauLuan áp]} của các câu dùng hướng, xét lại với từng cung (sau `uu_tien`). Rỗng nếu mục không có câu dùng hướng."""
    from .l5_dung_than import cau_thua, xet_cau
    ch = cau_dung_huong(m, vai)
    if not ch:
        return {}
    ma_h = {c.ma for c in ch}
    # câu không dùng hướng áp được (trước uu_tien): áp, hoặc không áp chỉ vì bị câu khác loại trừ (QU-15)
    goc = {c.ma for c in ld.ap} | {cl.ma for cl, th in ld.khong_ap if th and all(d.quy_tac == "L5-QU-15" for d in th)}
    goc -= ma_h
    ra = {}
    for p in sorted(HUONG_8):
        ncp = replace(nc, huong=p, canh_bao=[])
        ap = [cl for c in ch for loai, cl, _ in (xet_cau(ncp, c, vai),) if loai == "ap"]
        thua = cau_thua(m, goc | {c.ma for c in ap})
        ra[p] = [c for c in ap if c.ma not in thua]
    return ra


def _xep_bac_1(ap: list, ta: str | None) -> tuple:
    """(xep | None, số tốt − số xấu, [ý tầng 2], cần phía, có câu xấu) từ câu áp ở một cung. Câu hai vế (`hon_hop`) không tính
    là câu tốt: không cứu được hướng có câu xấu khỏi `tranh` (kiểm toán 09/12 điểm 12)."""
    nhom = {md: {"cat": [], "hung": [], "hon_hop": []} for md in ("chinh", "phu")}
    can_phia = False
    for c in ap:
        tc0, _, md, _ = NHAN_CAU[c.ma]
        if c.ma in CHUA_CHAC or tc0 in ("trung", "ung_ky"):
            continue
        tc = _quy_doi(c.ma, ta)
        if tc is None:
            can_phia = True
            continue
        nhom[md][tc].append(c)
    bac = "chinh" if any(nhom["chinh"].values()) else "phu"
    t, x, h = nhom[bac]["cat"], nhom[bac]["hung"], nhom[bac]["hon_hop"]
    if not (t or x or h):
        return None, 0, [], can_phia, False
    xep = "tranh" if x and not t else "nen" if t and not x and not h else "trung"
    # lý do: lần lượt xấu, tốt, hai vế để không nhóm nào bị cắt hết
    chon, ds = [], [list(x), list(t), list(h)]
    while len(chon) < TOI_DA_CAU_BAC_1 and any(ds):
        for d in ds:
            if d and len(chon) < TOI_DA_CAU_BAC_1:
                chon.append(d.pop(0))
    y = []
    for c in chon:
        tc = _quy_doi(c.ma, ta)
        nghia = NHAN_CAU[c.ma][3]
        dao = tc != NHAN_CAU[c.ma][0] and tc in ("cat", "hung")
        y.append(_y("sach", f"Nếu chọn hướng này: {nghia[:1].lower() + nghia[1:]}" +
                    (" — bạn ở bên kia nên " + ("có lợi cho bạn" if tc == "cat" else "bất lợi cho bạn") if dao else ""),
                    c.ma, c.nguon))
    return xep, len(t) - len(x), y, can_phia, bool(x)


# ---------------------------------------------------------------- bậc 2: phép xuất hành DT-CH áp từng cung

def _mo(nc, p: int):
    """Cung p là mộ của can ngày: True / False / None (sách chưa có bảng mộ cho can này)."""
    return danh_gia(nc, ("mo_cung", "P", "日干"), {"P": f"cung:{p}", "日干": "tru:日"}).dung


def xep_xuat_hanh(nc, l4, p: int, tham_khao: bool = False) -> dict:
    """Xếp cung p theo DT-CH (LL-HG-01, LL-HG-05): {muc: manh | nhe | khong_thuan | tranh | chua_xet, y: ý tầng 2, kv, mo}.
    tham_khao: lời mở "Tham khảo phép xem hướng xuất hành" (khi hướng đã xếp theo câu riêng của việc)."""
    vai = {"P": f"cung:{p}", "日干": "tru:日"}
    kv = danh_gia(nc, ("khong", "P"), vai).dung is True
    dau = "Tham khảo cách xem hướng đi của sách: hướng này" if tham_khao else "Hướng này"
    duoi = "" if tham_khao else " (theo cách xem hướng đi của sách)"
    try:
        nc.vi_tri("tru:日")
    except ChuaCoNguon:  # gọi thẳng luan_doan không có trụ ngày: không xét được phép xuất hành
        return {"muc": "chua_xet", "kv": kv, "mo": None,
                "y": _y("thieu", "Chưa xét được cách xem hướng đi của sách cho hướng này (thiếu ngày lập bàn)", "DT-CH-01")}
    mo = _mo(nc, p)
    if kv or mo:
        ly = _ghep_ten((["đang “trống”, chưa đủ sức (tên sách: Không vong)"] if kv else []) +
                       (["là chỗ can ngày (đại diện bạn) vào mộ, bị giam hãm"] if mo else []))
        return {"muc": "tranh", "kv": kv, "mo": mo, "y": _y("sach", f"{dau} {ly}: không lợi{duoi}", "DT-CH-05")}
    hung = [c for c in l4.cung.get(p, ()) if c.loai == "hung" and all(ok for _, ok in c.hieu_luc)]
    if hung:
        kh = danh_gia(nc, ("khac", "P", "日干"), vai).dung
        xu = danh_gia(nc, ("xung", "P", "日干"), vai).dung
        if kh or xu:
            ten = ", ".join(viet(c.ten) for c in hung)
            return {"muc": "tranh", "kv": kv, "mo": mo,
                    "y": _y("suy_luan", f"{dau} có dấu hiệu xấu (tên sách: {ten}) lại {'khắc chế' if kh else 'xung'} chỗ của bạn: rất xấu "
                                        "(cách xem hướng đi của sách nói gặp cách xấu đến xung khắc can ngày thì đại hung; "
                                        "sách không định nghĩa “cửa xấu” nên máy chỉ xét cách xấu)" + _trang("DT-CH-04"),
                            "LL-HG-05")}
    mon = nc.ban[p].mon
    co_mon = mon in CAT_MON
    cs, bo = cach_cat_tinh(l4.cung.get(p, ()))
    if co_mon and cs:
        ten_mon = MON_VIET[mon]
        if danh_gia(nc, ("sinh", "P", "日干"), vai).dung:
            return {"muc": "manh", "kv": kv, "mo": mo,
                    "y": _y("sach", f"{dau} có cửa tốt ({ten_mon}) và cách tốt, lại nâng đỡ (sinh) chỗ của bạn: đi rất lợi"
                                    f"{duoi}", "DT-CH-01")}
        if danh_gia(nc, ("bi_hoa", "P", "日干"), vai).dung:
            return {"muc": "nhe", "kv": kv, "mo": mo,
                    "y": _y("sach", f"{dau} có cửa tốt ({ten_mon}) và cách tốt, cùng hành với chỗ của bạn: đi cũng lợi"
                                    f"{duoi}", "DT-CH-02")}
        ly = f"có cửa tốt ({ten_mon}) và cách tốt nhưng không nâng đỡ chỗ của bạn"
    elif co_mon and bo:
        ly = (f"có cửa tốt ({MON_VIET[mon]}) nhưng cách tốt ở đây mất tác dụng (" +
              ", ".join(f"“{viet(c.ten)}”" for c, _ in bo) + " bị phá theo quy ước của sách)")
    elif co_mon:
        ly = f"có cửa tốt ({MON_VIET[mon]}) nhưng không có cách tốt"
    else:
        ly = "không có cửa tốt (Khai, Hưu, Sinh)"
    return {"muc": "khong_thuan", "kv": kv, "mo": mo, "y": _y("sach", f"{dau} {ly}: không thuận{duoi}", "DT-CH-03")}


# ---------------------------------------------------------------- chặn hạ bậc

def ly_do_chan(l4, p: int, gio: str, ngay: str | None, mo) -> tuple:
    """([lời], {mã L4 đã nêu}) các lý do chặn `nen` ở cung p (LL-HG-03): Không vong, mộ của can ngày, Môn bức (L4-HC-25),
    cách xấu L4 — cách L4 chỉ tính khi đủ hiệu lực."""
    from .l3_trang_thai import cung_khong
    ra, ma = [], set()
    if any(cc and p in cung_khong(cc) for cc in (gio, ngay)):
        ra.append(KV_LOI)
    if mo:
        ra.append("là chỗ can ngày vào mộ")
    cs = [c for c in l4.cung.get(p, ()) if all(ok for _, ok in c.hieu_luc)]
    if any(c.quy_tac == "L4-HC-25" for c in cs):
        ra.append("cửa bị cung khắc (tên sách: Môn bức)")
        ma.add("L4-HC-25")
    hung = [c for c in cs if c.loai == "hung" and c.quy_tac != "L4-HC-25"]
    if hung:
        ra.append("có dấu hiệu xấu (tên sách: " + ", ".join(dict.fromkeys(viet(c.ten) for c in hung)) + ")")
        ma |= {c.quy_tac for c in hung}
    return ra, ma


# ---------------------------------------------------------------- ghép

def _ban_than(nc, m) -> str | None:
    """Chỗ của chính người hỏi (can ngày) đang Không vong / vào mộ / bị hình (vế 「日干年命临刑、墓、空亡」 của 占出行谋干):
    lời tầng 1 (không thuật ngữ) | None. Mục DT-CH tự có câu này trong lời luận."""
    if m.ma == "DT-CH":
        return None
    vai = {"日干": "tru:日"}
    ra = []
    for loai, loi in (("khong", "trống, chưa có lực"), ("mo", "bị giam (vào mộ)"), ("kich_hinh", "bị tổn hại (bị hình)")):
        try:
            if danh_gia(nc, (loai, "日干"), vai).dung:
                ra.append(loi)
        except ChuaCoNguon:
            continue
    return _ghep_ten(ra) or None


def goi_y_huong(m, ld, nc, vai: dict, l3, l4, vai_ta: str | None) -> dict | None:
    """Gợi ý hướng một mục Phi Bàn trên bàn đã luận (ld = LuanDoan; nc = NguCanh của luận đoán; vai = vai đã đổi theo việc)."""
    cd = CHE_DO_HUONG.get(m.ma, "khong")
    if cd == "khong":
        return None
    if cd == "phuong_sach":
        return _phuong_sach(m, ld, nc, vai)
    ta = vai_ta or (m.ta_sach[0] if m.ta_sach else None)
    gio, ngay = l3.gio, l3.ngay
    rieng = m.ma in SACH_RIENG
    ap_h = ap_moi_huong(m, ld, nc, vai) if cd == "sach" else {}
    huong, chua_mo, can_phia = [], False, False
    for p in sorted(HUONG_8):
        x1, d1, y1, cp, co_xau = _xep_bac_1(ap_h.get(p, []), ta)
        can_phia = can_phia or cp
        if rieng:
            b2 = {"muc": "chua_xet", "kv": None, "mo": _mo_an_toan(nc, p), "y": None}
        else:
            b2 = xep_xuat_hanh(nc, l4, p, tham_khao=x1 is not None)
        chua_mo = chua_mo or (b2["mo"] is None and b2["muc"] != "chua_xet")
        x2 = {"manh": "nen", "nhe": "nen", "chua_xet": "chua_ro"}.get(b2["muc"], b2["muc"])
        xep, theo = (x1, "sach") if x1 else (x2, "sach" if rieng else "xuat_hanh")
        ly = y1 + ([b2["y"]] if b2["y"] else [])
        if rieng and x1 is None:
            ly.append(_y("suy_luan", "Sách của việc này không có câu nào ứng với hướng này lúc này", "LL-HG-04"))
        d3, y3, _ = the_mot_cung(l3, l4, gio, ngay, p, "Hướng này")
        da_noi, kv_noi = set(), bool(b2["kv"]) and b2["muc"] == "tranh"
        if xep in ("nen", "trung"):
            chan, ma_chan = ly_do_chan(l4, p, gio, ngay, b2["mo"])
            kv_mo = [s for s in chan if s in (KV_LOI, "là chỗ can ngày vào mộ")]
            if xep == "nen" and chan:
                xep = "trung"
                ly.append(_y("suy_luan", f"Hướng này {_ghep_ten(chan)} nên hạ xuống lẫn tốt xấu", "LL-HG-03"))
                da_noi, kv_noi = ma_chan, kv_noi or KV_LOI in chan
            elif xep == "trung" and co_xau and kv_mo:
                xep = "tranh"
                ly.append(_y("suy_luan", f"Hướng này có câu sách xấu lại {_ghep_ten(kv_mo)} nên xếp vào nên tránh",
                             "LL-HG-03"))
                kv_noi = kv_noi or KV_LOI in kv_mo
        # thế cung hướng: tối đa 2 ý, bỏ ý đã nói ở trên (Không vong, cách xấu của chặn)
        ly += [e for _, e in sorted(y3, key=lambda e: e[0])
               if not (kv_noi and e["ma"] == "L3-TK-02") and e["ma"] not in da_noi][:2]
        huong.append({"cung": p, "phuong": PHUONG[p], "xep": xep, "theo": theo,
                      "diem": 2 * d1 + DIEM_BAC_2[b2["muc"]] + d3, "ly_do": ly})
    nen = sorted((h for h in huong if h["xep"] == "nen"), key=lambda h: (-h["diem"], h["cung"]))
    tranh = sorted((h for h in huong if h["xep"] == "tranh"), key=lambda h: (h["diem"], h["cung"]))
    vi_sao = [_y("suy_luan", "Xếp hướng: câu sách của chính việc (nếu có) quyết trước, cách xem hướng đi của sách sau; thế từng "
                             "hướng chỉ dùng để xếp các hướng cùng bậc", "LL-HG-04")]
    if rieng:
        vi_sao.append(_y("suy_luan", "Việc này sách có phép chọn hướng riêng nên không dùng cách xem hướng đi của sách; hướng "
                                     "nào sách không nói thì để “sách không có lời riêng”", "LL-HG-04"))
    else:
        vi_sao.append(_y("suy_luan", "Cách xem hướng đi của sách xét chỗ của người đi; máy dùng phép này để chấm từng hướng "
                                     "và cho cả các việc phải đi tới nơi khác (máy tự mở rộng cách xem này cho các việc phải đi xa)",
                         "LL-HG-01"))
    if cd == "sach" and not ap_h:
        vi_sao.append(_y("suy_luan", "Việc này không có câu sách nào xét riêng theo hướng: xếp theo cách xem hướng đi của sách",
                         "LL-HG-04"))
    if can_phia:
        vi_sao.append(_y("suy_luan", "Có câu sách theo hướng chỉ lợi cho một bên: cần biết bạn ở bên nào mới tính được",
                         "LL-PH-01"))
    if chua_mo:
        vi_sao.append(_y("suy_luan", "Cách xem hướng đi của sách: phần “hướng là chỗ mộ của can ngày” chưa xét được (sách chưa có "
                                     "bảng mộ cho can ngày này), nên hướng xếp “thuận” vẫn có thể vướng điều này", "LL-HG-01"))
    bt = None if rieng else _ban_than(nc, m)
    if bt:
        vi_sao.append(_y("sach", f"Chỗ của chính bạn trên bàn (can ngày) đang {bt}: sách nói gặp vậy thì đi không lợi, hướng "
                                 "nào cũng kém", "DT-CH-06"))
    return {"che_do": cd, "huong": huong,
            "hang_dau": {"nen": [h["cung"] for h in nen[:TOI_DA_HANG_DAU]],
                         "tranh": [h["cung"] for h in tranh[:TOI_DA_HANG_DAU]]},
            "phuong_sach": [], "vi_sao": vi_sao, "ban_than": bt}


def _mo_an_toan(nc, p: int):
    try:
        return _mo(nc, p)
    except ChuaCoNguon:
        return None


def _phuong_sach(m, ld, nc, vai: dict) -> dict:
    ra, vi_sao = [], []
    for c in ld.ap:
        if c.ma in PHUONG_CAU:
            p = PHUONG_CAU[c.ma]
            nghia = NHAN_CAU[c.ma][3]
            ra.append({"cung": p, "phuong": PHUONG[p], "chu_de": nghia, "noi": "", **_y("sach", nghia, c.ma, c.nguon)})
    for x, ma, chu_de, loai, giua in PHUONG_SACH_MUC.get(m.ma, ()):
        for p in sorted({v.cung for v in _vi_tri(nc, vai, x)}):
            noi = (giua or GIUA) if p == 5 else f"phía {PHUONG[p]}"
            loi = f"{chu_de}: {noi}"
            y = _y("sach", loi, ma) if loai == "sach" else _y("suy_luan", loi + _trang(ma), "LL-HG-02", ma)
            ra.append({"cung": p, "phuong": GIUA if p == 5 else PHUONG[p], "chu_de": chu_de, "noi": noi, **y})
    if not ra:
        vi_sao.append(_y("suy_luan", "Sách chỉ phương theo vị trí trên bàn, nhưng ở thời điểm này yếu tố đó không có trên bàn "
                                     "nên chưa chỉ được phương", "LL-HG-02"))
    if any(e["loai"] == "suy_luan" for e in ra):
        vi_sao.append(_y("suy_luan", "Sách chỉ nơi tìm theo vị trí trên bàn; phương ghi ở đây là phương của vị trí đó",
                         "LL-HG-02"))
    return {"che_do": "phuong_sach", "huong": [], "hang_dau": {"nen": [], "tranh": []}, "phuong_sach": ra,
            "vi_sao": vi_sao, "ban_than": None}


# ---------------------------------------------------------------- câu tầng 1 (lời luận dùng)

def tom_tat_phuong(ds: list) -> list:
    """Gộp các mục phương sách cùng chủ đề: ["hướng tìm … là phía A hoặc phía B", …] (câu tự ghi phương: giữ nguyên câu)."""
    nhom = {}
    for e in ds:
        nhom.setdefault(e["chu_de"], []).append(e)
    ra = []
    for cd, es in nhom.items():
        cd = cd[:1].lower() + cd[1:]
        noi = list(dict.fromkeys(e["noi"] for e in es if e["noi"]))
        if not noi:
            ra.append(cd)
        elif all(n.startswith("phía ") for n in noi):
            ra.append(f"{cd} là {' hoặc '.join(noi)}")
        else:
            ra.append(f"{cd}: {' hoặc '.join(noi)}")
    return ra


def ke_huong(gy: dict, xep: str, ds: list) -> str:
    """SD-4 (S11): kể các hướng hàng đầu; còn hướng cùng loại thì nói số, để tầng 1 khớp mục Hướng."""
    so = sum(h["xep"] == xep for h in gy["huong"])
    return " và ".join(PHUONG[p] for p in ds) + (f" (còn {so - len(ds)} hướng cùng loại, xem mục Hướng)" if so > len(ds) else "")


def cau_tang_1(gy: dict | None, huong_chon: int | None) -> str | None:
    """Một câu tầng 1 về hướng từ goi_y_huong (A11); None khi goi_y_huong = None."""
    if gy is None:
        return None
    if gy["che_do"] == "phuong_sach":
        ds = gy["phuong_sach"]
        if not ds:
            return "Sách chỉ phương theo vị trí trên bàn, nhưng thời điểm này chưa chỉ được phương"
        loai = {e["loai"] for e in ds}
        dau = "Theo sách, " if loai == {"sach"} else "Suy theo vị trí sách chỉ, " if loai == {"suy_luan"} else \
            "Theo sách (có phần suy theo vị trí sách chỉ), "
        return dau + "; ".join(tom_tat_phuong(ds))
    theo = {h["cung"]: h for h in gy["huong"]}
    phan = []
    if huong_chon in theo:
        phan.append(f"Hướng bạn chọn, {PHUONG[huong_chon]}, {XEP_LOI[theo[huong_chon]['xep']]}")
    nen, tranh = gy["hang_dau"]["nen"], gy["hang_dau"]["tranh"]
    xet = "" if phan else ("Xét theo cách xem hướng đi của sách: " if gy["che_do"] == "xuat_hanh" else "Xét theo hướng: ")
    phan.append(xet + ("thuận nhất là " + ke_huong(gy, "nen", nen) if nen else "không có hướng nào thật thuận"))
    if tranh:
        phan.append("nên tránh " + ke_huong(gy, "tranh", tranh))
    if gy.get("ban_than"):
        phan.append(f"lưu ý: lúc này chính bạn đang ở thế {gy['ban_than']}, đi xa nói chung kém lợi")
    s = "; ".join(phan)
    return s[:1].upper() + s[1:]


# ---------------------------------------------------------------- kiểm (test và LL-5 dùng chung)

def kiem_goi_y_huong(gy, che_do: str) -> list:
    """Mọi lỗi của một khối goi_y_huong (H2, H6, H7, H9). Rỗng = đạt."""
    import json
    from .loi_luan import kiem_loi_luan
    if che_do == "khong":
        return [] if gy is None else [f"chế độ khong mà goi_y_huong khác null: {type(gy).__name__}"]
    if not isinstance(gy, dict):
        return [f"chế độ {che_do} mà goi_y_huong = {gy!r}"]
    loi = []
    if gy.get("che_do") != che_do:
        loi.append(f"che_do {gy.get('che_do')!r} ≠ {che_do!r}")
    tat_ca_y = list(gy.get("vi_sao", []))
    chu = [gy.get("ban_than") or ""]
    if che_do == "phuong_sach":
        if gy.get("huong") or gy.get("hang_dau") != {"nen": [], "tranh": []}:
            loi.append("phuong_sach mà huong / hang_dau khác rỗng")
        for e in gy.get("phuong_sach", []):
            if e.get("cung") not in range(1, 10) or e.get("phuong") != (GIUA if e.get("cung") == 5 else PHUONG.get(e["cung"])):
                loi.append(f"phuong_sach cung / phương sai: {e.get('cung')!r} {e.get('phuong')!r}")
            tat_ca_y.append(e)
            chu += [e.get("chu_de", ""), e.get("noi", "")]
        if not gy.get("phuong_sach") and not gy.get("vi_sao"):
            loi.append("phuong_sach rỗng mà không có lời giải thích")
    else:
        hs = gy.get("huong", [])
        if [h.get("cung") for h in hs] != sorted(HUONG_8):
            loi.append(f"huong phải đủ 8 cung 1–4, 6–9 theo thứ tự: {[h.get('cung') for h in hs]}")
        for h in hs:
            if h.get("xep") not in XEP or h.get("theo") not in ("sach", "xuat_hanh") or type(h.get("diem")) is not int:
                loi.append(f"hướng {h.get('cung')}: xep / theo / diem sai")
            if h.get("phuong") != PHUONG.get(h.get("cung")):
                loi.append(f"hướng {h.get('cung')}: phuong sai")
            if not h.get("ly_do"):
                loi.append(f"hướng {h.get('cung')}: không có lý do")
            tat_ca_y += h.get("ly_do", [])
        theo = {h.get("cung"): h for h in hs}
        hd = gy.get("hang_dau", {})
        nen = sorted((h for h in hs if h.get("xep") == "nen"), key=lambda h: (-h["diem"], h["cung"]))
        tranh = sorted((h for h in hs if h.get("xep") == "tranh"), key=lambda h: (h["diem"], h["cung"]))
        if hd.get("nen") != [h["cung"] for h in nen[:TOI_DA_HANG_DAU]]:
            loi.append(f"hang_dau.nen sai: {hd.get('nen')}")
        if hd.get("tranh") != [h["cung"] for h in tranh[:TOI_DA_HANG_DAU]]:
            loi.append(f"hang_dau.tranh sai: {hd.get('tranh')}")
        for p in hd.get("nen", []):
            if theo.get(p, {}).get("xep") != "nen":
                loi.append(f"hang_dau.nen có hướng {p} không xếp nen")
    # mỗi ý: loại + nguồn thật, không chữ Hán, không chuỗi máy (dùng bộ kiểm tầng 2 của lời luận)
    gia = {"ket_qua": ["x"], "nghieng": "chua_ro", "nghieng_loi": "", "tam_thoi": False,
           "vi_sao": [{k: e[k] for k in ("loai", "loi", "ma", "nguon") if k in e} for e in tat_ca_y],
           "can_nhap_them": [{"khoa": "x", "loi": s} for s in chu if s], "canh_bao_toan_ban": []}
    loi += [s for s in kiem_loi_luan(gia) if not s.startswith("ket_qua")]
    if '_viet"' in json.dumps(gy, ensure_ascii=False):
        loi.append("có khóa _viet trong goi_y_huong")
    for e in tat_ca_y:
        if e.get("loai") == "suy_luan" and e.get("ma") not in MAU:
            loi.append(f"suy_luan {e.get('ma')!r} chưa khai mẫu")
    return loi

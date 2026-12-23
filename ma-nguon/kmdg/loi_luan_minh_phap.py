# -*- coding: utf-8 -*-
"""Lời luận và gợi ý hướng Minh Pháp (sách chủ đạo Kỳ Môn Minh Pháp — MP-LD; câu 雜事 Kỳ Môn Xu Yếu — XY-H, cùng tác giả;
lời người giảng MP-TXL 2024 — lượt LL-5, ke-hoach/KE_HOACH_LOI_LUAN.md mục 3–5; tiêu chí bao-cao/luot-ll5/TIEU_CHI.md). Ghép
lúc chạy theo công thức từ nhãn câu LL-1, không viết sẵn bằng AI, không đổi kết quả luận đoán; dùng chung lõi lời luận
(`loi_luan.loi_luan_chung`) và cách xếp hướng LL-3, chỉ thay phần dữ liệu riêng của Minh Pháp. Bản sau kiểm toán Gemini
10/12/2026 (bao-cao/kiem-toan-ai/2026-12-10-ll5-minh-phap/XU-LY.md).

- Câu áp = các câu mục đã sinh (`LuanDoanMucMP.cau`, khóa nhãn "mã:nhãn"); câu chung 应期 / 数目 (L5M-DT-46, 47) không có nhãn
  tốt / xấu: 应期 hiện ở tầng 2 (can của ngày / giờ ứng), 数目 để tầng 3.
- Câu chưa xét (`chua_xet`, `chua_ho_tro` theo mã quy tắc): một dòng trung tính cho mỗi loại (thiếu năm sinh / thiếu phương người
  kia / máy chưa hỗ trợ) — không liệt kê kết cục chưa xét (kiểm toán điểm 7); nhãn gộp chỉ từ các khóa chắc chắn (điểm 9).
- Câu lợi một phía (MP-TT kiện tụng: nguyên đơn = chủ, bị đơn = khách) quy theo `vai_ta` người dùng nhập.
- Thế cung (LL-TC-01) chỉ theo sách chủ đạo: vượng suy cung theo tháng (L3M-VS-02), Không vong theo giờ (L3M-TK-01 — Minh Pháp
  chỉ lập tuần không theo giờ). Không chấm cách (cách của MP-LD không xếp tốt / xấu; nhãn 吉格 / 凶格 chỉ có ở bảng 遍干 / 周游 của
  người giảng — kiểm toán điểm 10). Việc xét theo năm mệnh (`can_menh`): thế của "bạn" = cung năm mệnh (「命宮為主」); MP-TT: thế
  của bạn = vai phía bạn chọn.
- LL-KA-01: vai chính (dụng thần đầu) cùng cung năm mệnh ở việc xét theo năm mệnh.
- Không có cảnh báo cả bàn: cách cả bàn Minh Pháp (失中, 主空, 没首, 无绪) sách không xếp tốt / xấu.
- Gợi ý hướng: phép xem hướng xuất hành **của chính tác giả** (Xu Yếu XY-H tr.pdf 63, mã L5M-ZS-50: 「出行須擇正時，察所往之方與
  命宮損益決之。大抵以生扶我者爲吉，尅泄我者爲否」): hướng sinh hoặc cùng hành (kể cả trùng cung, D3 của L5b) với cung năm mệnh →
  `nen`; khắc hoặc rút khí cung năm mệnh → `khong_thuan`; năm mệnh khắc hướng (sách không nói) → `chua_ro`; chưa nhập năm sinh →
  mọi hướng `chua_ro`, xin năm sinh. Không mượn phép Phi Bàn / Dương Bàn. Vế 「遞生我者爲吉，遞尅我者爲否」 chưa lập. Chặn
  (LL-HG-03): `nen` mà Không vong theo giờ hoặc cửa bị cung khắc (迫) → `trung`. Phương bàn tự chỉ (`PHUONG_SACH_MP`): MP-PF, MP-TW;
  XY-HN chưa chỉ phương (câu 「又詳其生尅命宮者在於何地」 chưa rõ cách đọc — điểm 13).
"""
from dataclasses import replace
from types import SimpleNamespace

from .co_so import LUC_THAP
from .goi_y_huong import HUONG_8, TOI_DA_HANG_DAU
from .hon_nhan_hai_ben import doi_loi, phia_loi
from .l5_minh_phap import qh_cung
from .l5_minh_phap_dung_than import CAU, MUC, _bac
from .loi_luan import (GIUA, PHAN_CUA, PHUONG, VUONG_5, VaoLoiLuan, _ghep_ten, _y, loi_khong, loi_luan_chung,
                       loi_vuong, tach_ten_sach)
from .nhan_cau_bang import CHE_DO_HUONG, CHO_DIEN, CHUA_CHAC, NHAN_CAU, TEN_VAI
from .ten_viet import TEN_TRANG_THAI_VIET, viet
from .vi_dieu_kien import vi_minh_phap

VUONG_MP = VUONG_5
MA_XUAT_HANH = "L5M-ZS-50"   # XY-H tr.pdf 63 出行 (thêm vào bảng quy tắc ở LL-5)
XEP_XUAT_HANH = {"生": ("nen", "nâng đỡ (sinh) chỗ năm sinh của người đi: đi tốt"),
                 "比和": ("nen", "cùng hành với chỗ năm sinh của người đi (phù trợ): đi tốt"),
                 "同宫": ("nen", "chính là chỗ năm sinh của người đi (cùng hành, phù trợ): đi tốt"),
                 "克": ("khong_thuan", "khắc chỗ năm sinh của người đi: đi không tốt"),
                 "被生": ("khong_thuan", "rút sức chỗ năm sinh của người đi: đi không tốt"),
                 "被克": (None, "bị chỗ năm sinh của người đi khắc: sách không nói tốt hay xấu")}
DIEM_XH = {"nen": 2, "trung": 1, None: 0, "khong_thuan": -2}   # điểm chỉ để xếp trong cùng bậc (kiểm toán điểm 6)
# Phương bàn tự chỉ: mục → ((vai, mã câu, chủ đề), …)
PHUONG_SACH_MP = {
    "MP-PF": (("白虎", "L5M-DT-29", "Hướng gốc của gió (gió từ đó thổi tới)"),),   # 「若占风之大小，来之南北，亦概详此耳」
    "MP-TW": (("六合", "L5M-DT-11", "Hướng tìm người bỏ đi"),                       # 「如走人盖向六合宫觅之」
              ("太阴 (nữ)", "L5M-DT-12", "Nếu người bỏ đi là nữ, hướng tìm (theo bài giảng 2024, không phải sách gốc)")),
}
TEN_MENH = "bạn"   # cung năm mệnh = người hỏi (MP-LD 「命宮為主」)
VAI_PHIA = {"MP-TT": {"主": "原告 (主)", "客": "被告 (客)"}}   # vai_ta → vai phía người hỏi (thế của chính bạn)
LOI_THIEU = {"nien_menh": "Sách còn điều xét việc này theo năm sinh",
             "huong": "Sách còn điều xét việc này theo phương người kia ở",
             None: "Sách còn điều về việc này"}
NIEN_LOI = "Nhập năm sinh của người hỏi việc (thường là bạn) để xét thêm điều sách nêu theo năm sinh."


# ---------------------------------------------------------------- dữ liệu vào

def ten_vai(m, v: str) -> str:
    return TEN_MENH if v == "年命" else TEN_VAI.get((m.ma, v), v)


def _cau(c, vai_ta=None) -> SimpleNamespace:
    """Câu cho lõi lời luận. Mục hôn nhân có phía người hỏi (vai_ta 男家 / 女家, bước 4 (3a)): lời «nhà trai / nhà gái / bên nam /
    bên nữ» đổi thành «phía bạn (…)» / «bên kia (…)» — chỉ đổi chữ, giữ nhãn."""
    if phia_loi(vai_ta) and c.cau in NHAN_CAU:
        tc, ph, md, nghia = NHAN_CAU[c.cau]
        moi = doi_loi(nghia, vai_ta)
        if moi != nghia:
            return SimpleNamespace(ma=c.ma, khoa=c.cau, nguon="", nhan_cau=(tc, ph, md, moi))
    return SimpleNamespace(ma=c.ma, khoa=c.cau, nguon="")


def _loai_thieu(ly: str) -> str | None:
    """Loại đầu vào thiếu theo lý do `chua_xet` của l5_minh_phap_dung_than (test khóa đúng chuỗi lý do)."""
    if "nien_menh" in ly:
        return "nien_menh"
    if "cung_phuong" in ly:
        return "huong"
    return None


def _nhan_gop(ma: str, ly: str) -> SimpleNamespace:
    """Câu ghép cho một mã quy tắc chưa xét: lời trung tính theo loại thiếu (không liệt kê kết cục — kiểm toán điểm 7); nhãn gộp chỉ
    từ khóa chắc chắn (điểm 9): tốt lẫn xấu → hai vế; mã không có nhãn (sách chưa đủ chữ) → câu phụ."""
    khoa = [f"{ma}:{n}" for n in CAU.get(ma, ()) if f"{ma}:{n}" in NHAN_CAU]
    chac = [k for k in khoa if k not in CHUA_CHAC]
    nh = [NHAN_CAU[k] for k in chac]
    tcs = {x[0] for x in nh}
    tc = next(iter(tcs)) if len(tcs) == 1 else "hon_hop" if tcs & {"cat", "hung", "hon_hop"} else "trung"
    md = "chinh" if any(x[2] == "chinh" for x in nh) else "phu"
    k = khoa[0] if khoa and not chac else f"{ma}:*"   # chỉ có khóa chưa chắc: giữ khóa để lõi coi là "chưa chắc"
    return SimpleNamespace(ma=ma, khoa=k, nguon="", nhan_cau=(tc if nh else "hon_hop", "chung", md, LOI_THIEU[_loai_thieu(ly)]))


def menh_cua(cc) -> int | None:
    return cc.trang_thai.cung_ten.get("年命")


# ---------------------------------------------------------------- thế cung

def the_mot_cung_mp(cc, p: int, noi: str) -> tuple:
    """(điểm, [(ưu tiên, ý)], đếm) của cung p theo sách chủ đạo Minh Pháp (dạng loi_luan.the_mot_cung): vượng suy, Không vong."""
    tt = cc.trang_thai
    diem, y, dem = 0, [], {"cat": 0, "hung": 0, "vuong": 0, "suy": 0, "khong": 0}
    bac = _bac(tt, p)
    if bac in VUONG_MP:
        d = VUONG_MP[bac]
        diem += d
        dem["vuong" if d > 0 else "suy"] += 1
        y.append((3, _y("bo_tro", loi_vuong(noi, TEN_TRANG_THAI_VIET[bac], d > 0), "L3M-VS-02")))
    if any(s.doi_tuong == "cung" and s.quy_tac == "L3M-TK-01" for s in tt[p]):
        diem -= 1
        dem["khong"] += 1
        y.append((1, _y("bo_tro", loi_khong(noi, "giờ"), "L3M-TK-01")))
    return diem, y, dem


def the_cung_mp(cc, m, ldm, menh: int | None, vai_ta: str | None = None) -> list:
    """Thế cung từng vai (dạng loi_luan.the_cung). Năm mệnh chỉ thêm ở việc xét theo năm mệnh (kiểm toán điểm 11); vai cùng cung
    năm mệnh không lặp dòng (thế của cung ấy đã nói ở "bạn"). MP-TT: vai phía người hỏi là "bạn"."""
    ra = []
    co_menh = menh is not None and m.can_menh
    phia = VAI_PHIA.get(m.ma, {}).get(vai_ta)
    vai = [(v.vai, v.cung) for v in ldm.dung if v.cung is not None and not (co_menh and v.cung == menh)]
    if co_menh:
        vai.insert(0, ("年命", menh))
    for v, p in vai:
        ten = ten_vai(m, v)
        d, y, dem = the_mot_cung_mp(cc, p, f"{PHAN_CUA} {ten}")
        if not y:
            continue
        ra.append({"vai": v, "ten": ten, "la_ta": v == "年命" or v == phia, "diem": d,
                   "nghieng": "tot" if d > 0 else "xau" if d < 0 else "lan", "y": y, "dem": dem})
    return sorted(ra, key=lambda x: not x["la_ta"])


# ---------------------------------------------------------------- lời luận

SO_NGAY_CAN = 3   # số ngày dương lịch gần nhất mang can ứng nghiệm (anh Dũng chốt 17/12/2026, SD-4 câu 3 A)


def ngay_mang_can(ngay, cac_can, so: int = SO_NGAY_CAN) -> list:
    """Các ngày dương lịch từ `ngay` (gồm chính ngày đó) có can ngày thuộc cac_can, tối đa `so` ngày (can lặp 10 ngày một lần)."""
    from datetime import timedelta
    from .l0_lich import can_chi_ngay
    ra = []
    for d in range(0, 10 * so + 1):
        x = ngay + timedelta(days=d)
        if can_chi_ngay(x)[0] in cac_can:
            ra.append(x)
            if len(ra) == so:
                break
    return ra


def loi_luan_mp(cc, m, ldm, vai_ta: str | None, gy: dict | None = None, huong_chon: int | None = None,
                ngay=None, thu=None) -> dict:
    """Lời luận một mục Minh Pháp (ldm = LuanDoanMucMP; cc = CachCucMP của bàn). vai_ta '男家' / '女家' (MP-HY): chỉ đổi chữ
    «bên bạn / bên kia», phần còn lại xét như không nhập phía (bước 4 (3a)). ngay: ngày dương lịch của trụ ngày lúc lập bàn
    (tùy chọn) — có thì câu ứng kỳ theo can ghi thêm các ngày dương lịch gần nhất mang can đó (SD-4 câu 3 A)."""
    phia, vai_ta = vai_ta, (None if phia_loi(vai_ta) else vai_ta)
    menh = menh_cua(cc)
    ap = [_cau(c, phia) for c in ldm.cau if c.cau in NHAN_CAU]
    ap = list({c.khoa: c for c in ap}.values())   # một khóa có thể sinh nhiều lần (nhiều vai): một ý
    da, chua_xet = set(), []
    for ma, ly in tuple(ldm.chua_xet) + tuple(ldm.chua_ho_tro):
        if ma in da:
            continue
        da.add(ma)
        chua_xet.append((_nhan_gop(ma, ly), _loai_thieu(ly)))
    vt = {v.vai: v.cung for v in ldm.dung}
    chinh = ldm.dung[0] if ldm.dung else None

    def cap_cung():   # điểm 16: chỉ vai chính
        if not m.can_menh or menh is None or chinh is None or chinh.cung != menh:
            return None
        return chinh.vai, "年命", menh

    def dien_cho(c, nghia, gy_):
        con = list(CHO_DIEN.get(c.khoa, ()))
        loi = nghia
        es = [e for e in (gy_ or {}).get("phuong_sach", ()) if e["ma"] == c.ma]
        if "noi" in con and es:
            con.remove("noi")
            loi += (" — phương: " if con else ": ") + " hoặc ".join(dict.fromkeys(e["noi"] for e in es))
        y = _y("sach", loi, c.ma, c.nguon)
        if con:
            y["may_chua_dien"] = con
        return y, con, loi

    v = VaoLoiLuan(
        ap=ap, chua_xet=chua_xet, vai_c=[d.vai for d in ldm.dung if d.cung is not None],
        cung_vai=lambda x: {menh} if x == "年命" else ({vt[x]} if vt.get(x) is not None else set()),
        ten_vai=lambda x: ten_vai(m, x), cap_cung=cap_cung, giai_cuu=[],
        the=lambda: the_cung_mp(cc, m, ldm, menh, vai_ta), cb=lambda: [], dien_cho=dien_cho, cau_huong=cau_huong_mp,
        nien_loi=NIEN_LOI, muc=m.ma, he="MP", thu=thu,
        vi=lambda c: vi_minh_phap(c.khoa.split(":", 1)[1], chinh.vai if chinh else "", lambda x: TEN_VAI.get((m.ma, x), x),
                                  menh is not None))
    ll = loi_luan_chung(v, vai_ta, vai_ta, gy, huong_chon)
    if len(ldm.hai_ben) == 1:   # bước 4 (3a): chỉ một bên có năm sinh — không suy thay bên kia
        ben = "bên nữ" if ldm.hai_ben[0].vai == "男命" else "bên nam"
        ll["vi_sao"].append(tach_ten_sach(_y("thieu", doi_loi(f"Chưa có năm sinh {ben} nên chưa so năm sinh hai bên", phia),
                                             "L5M-DT-13")) | {"lop_hien": "chinh"})
    # 应期 (L5M-DT-46): can của ngày / giờ ứng ở cung dụng chính — tầng 2 (kiểm toán điểm 21: nói rõ là "nếu ứng")
    # Thủy Còi duyệt 17/12/2026 (A) + hậu kiểm B2(i) 18/12/2026: chưa có kết luận tốt / xấu thì KHÔNG phát câu ứng kỳ ở bất kỳ
    # lớp nào (kể cả Chuyên sâu; trước đây vẫn phát ở Chuyên sâu)
    co_kl = ll["nghieng"] in ("tot", "xau")
    if co_kl:
        for c in ldm.cau:
            if c.cau == "L5M-DT-46:应期" and c.ky:
                can = [k for k in c.ky if len(k) == 1]
                gan = ngay_mang_can(ngay, can) if ngay is not None and can else []
                ll["vi_sao"].append(tach_ten_sach(_y(
                    "sach", "Nếu việc ứng nghiệm, thường vào ngày (hoặc giờ) mang can " + " hoặc ".join(viet(k) for k in c.ky) +
                    (" — các ngày như vậy gần nhất: " + ", ".join(f"{x:%d/%m/%Y}" for x in gan) if gan else ""), "L5M-DT-46")) |
                    {"lop_hien": "chinh"})
    return ll


# ---------------------------------------------------------------- gợi ý hướng

def xep_xuat_hanh_mp(cc, p: int, menh: int | None) -> tuple:
    """(xep | None, ý) của hướng p theo phép xuất hành Xu Yếu (L5M-ZS-50)."""
    if menh is None:
        return None, _y("thieu", "Cách xem hướng đi của sách xét hướng đi với năm sinh: cần nhập năm sinh", MA_XUAT_HANH)
    xep, loi = XEP_XUAT_HANH[qh_cung(p, menh)]
    return xep, _y("sach", f"Hướng này {loi} (theo cách xem hướng đi của sách)", MA_XUAT_HANH)


def ly_do_chan_mp(cc, p: int) -> tuple:
    """([lời], {mã}) chặn hướng `nen` (LL-HG-03, dữ liệu Minh Pháp sách chủ đạo): Không vong theo giờ (L3M-TK-01), cửa bị cung
    khắc (迫, L3M-SK-03). Không dùng nhãn 凶格 của bảng 遍干 / 周游 người giảng (gần như cung nào cũng có)."""
    tt, ra, ma = cc.trang_thai, [], set()
    if any(s.doi_tuong == "cung" and s.quy_tac == "L3M-TK-01" for s in tt[p]):
        ra.append("đang “trống” theo giờ (tên sách: Không vong)")
        ma.add("L3M-TK-01")
    if any(s.quy_tac == "L3M-SK-03" and s.ten == "迫" for s in tt[p]):
        ra.append("cửa bị cung khắc")
        ma.add("L3M-SK-03")
    return ra, ma


def cau_huong_mp(gy: dict | None, huong_chon: int | None) -> str | None:
    """Câu hướng tầng 1 Minh Pháp: nói rõ phép của Kỳ Môn Xu Yếu (điểm 1); chưa nhập năm sinh thì xin năm sinh người đi; "không
    thuận" nêu đủ hướng (phép này không có bậc "nên tránh")."""
    if gy is None:
        return None
    from .goi_y_huong import cau_tang_1, ke_huong
    if gy["che_do"] == "phuong_sach":
        return cau_tang_1(gy, huong_chon)
    if all(h["xep"] == "chua_ro" for h in gy["huong"]) and any(y["loai"] == "thieu" for y in gy["vi_sao"]):
        return "Muốn xem nên đi hướng nào, hãy nhập năm sinh của người sẽ đi (sách xét hướng đi theo năm sinh)"
    nen = gy["hang_dau"]["nen"]
    kt = [h["cung"] for h in gy["huong"] if h["xep"] == "khong_thuan"]
    phan = ["Tham khảo hướng đi theo cách xem hướng của Kỳ Môn Xu Yếu (cùng tác giả Minh Pháp): " +
            ("thuận nhất là " + ke_huong(gy, "nen", nen) if nen else "chưa có hướng nào thật thuận")]
    if kt:
        phan.append("không thuận: " + ", ".join(PHUONG[p] for p in kt))
    return "; ".join(phan)


def goi_y_huong_mp(cc, m, ldm) -> dict | None:
    cd = CHE_DO_HUONG.get(m.ma, "khong")
    if cd == "khong":
        return None
    if cd == "phuong_sach":
        return _phuong_sach_mp(cc, m, ldm)
    menh = menh_cua(cc)
    huong = []
    for p in sorted(HUONG_8):
        xep, y = xep_xuat_hanh_mp(cc, p, menh)
        ly = [y]
        da_noi = set()
        if xep == "nen":
            chan, ma_chan = ly_do_chan_mp(cc, p)
            if chan:
                xep = "trung"
                ly.append(_y("suy_luan", f"Hướng này {_ghep_ten(chan)} nên hạ xuống lẫn tốt xấu", "LL-HG-03"))
                da_noi = ma_chan
        d3, y3, _ = the_mot_cung_mp(cc, p, "Hướng này")
        ly += [e for _, e in sorted(y3, key=lambda e: e[0]) if e["ma"] not in da_noi][:2]
        huong.append({"cung": p, "phuong": PHUONG[p], "xep": xep or "chua_ro", "theo": "xuat_hanh",
                      "diem": DIEM_XH[xep] + d3, "ly_do": ly})
    nen = sorted((h for h in huong if h["xep"] == "nen"), key=lambda h: (-h["diem"], h["cung"]))
    vi_sao = [_y("suy_luan", "Cách xem hướng đi của sách ở đây là lời của Kỳ Môn Xu Yếu (cùng tác giả Minh Pháp): xét hướng đi với "
                             "chỗ năm sinh của người đi (lấy năm sinh đã nhập); máy xét cho từng hướng và cho cả các việc phải đi tới "
                             "nơi khác (máy tự mở rộng cách xem này cho các việc phải đi xa); máy chưa xét trường hợp hướng đi và năm sinh liên quan gián tiếp", "LL-HG-07")]
    if menh is None:
        vi_sao.append(_y("thieu", "Chưa nhập năm sinh nên chưa xếp được hướng nào", MA_XUAT_HANH))
    return {"che_do": cd, "huong": huong, "hang_dau": {"nen": [h["cung"] for h in nen[:TOI_DA_HANG_DAU]], "tranh": []},
            "phuong_sach": [], "vi_sao": vi_sao, "ban_than": None}


def _phuong_sach_mp(cc, m, ldm) -> dict:
    ra, vi_sao = [], []
    vt = {v.vai: v.cung for v in ldm.dung}
    for x, ma, chu_de in PHUONG_SACH_MP.get(m.ma, ()):
        p = vt.get(x)
        if p is None:
            continue
        noi = GIUA if p == 5 else f"phía {PHUONG[p]}"
        ra.append({"cung": p, "phuong": GIUA if p == 5 else PHUONG[p], "chu_de": chu_de, "noi": noi,
                   **_y("sach", f"{chu_de}: {noi}", ma)})
    if m.ma == "XY-HN":   # điểm 13: 「又詳其生尅命宮者在於何地」 chưa rõ "vật sinh / khắc cung mệnh" là gì trên bàn
        vi_sao.append(_y("suy_luan", "Sách có cách đoán phương người đi theo chỗ sinh / khắc năm sinh, nhưng chưa rõ cách đọc trên "
                                     "bàn nên máy chưa chỉ phương", "LL-HG-02"))
    elif not ra:
        vi_sao.append(_y("suy_luan", "Sách chỉ phương theo vị trí trên bàn, nhưng ở thời điểm này yếu tố đó không có trên bàn "
                                     "nên chưa chỉ được phương", "LL-HG-02"))
    return {"che_do": "phuong_sach", "huong": [], "hang_dau": {"nen": [], "tranh": []}, "phuong_sach": ra,
            "vi_sao": vi_sao, "ban_than": None}


# ---------------------------------------------------------------- gắn vào luận đoán

def gan_loi_luan(cc, ldm, vai_ta: str | None = None, goi_y_huong: bool = True, cung_phuong: int | None = None, ngay=None,
                 lap_lai=None):
    """LuanDoanMucMP có thêm loi_luan, goi_y_huong (goi_y_huong=False → None). ngay: xem loi_luan_mp."""
    m = MUC[ldm.muc]
    gy = goi_y_huong_mp(cc, m, ldm) if goi_y_huong else None
    # tra_loi (23/12/2026): lap_lai(năm sinh, cung phương) → LuanDoanMucMP của cùng thời điểm, để thử ô nhập có đổi kết luận không
    thieu, thu = {_loai_thieu(ly) for _, ly in ldm.chua_xet}, {}

    def cau_ap(x):
        return list({c.cau: _cau(c) for c in x.cau if c.cau in NHAN_CAU}.values())
    if lap_lai and ("nien_menh" in thieu or cc.trang_thai.cung_ten.get("年命") is None):   # MP-TT: câu cần năm sinh không nằm trong chua_xet
        thu["nien_menh"] = lambda: (cau_ap(lap_lai(x, cung_phuong)) for x in LUC_THAP)
    if lap_lai and "huong" in thieu:
        thu["huong"] = lambda: (cau_ap(lap_lai(None, p)) for p in sorted(HUONG_8))
    return replace(ldm, loi_luan=loi_luan_mp(cc, m, ldm, vai_ta, gy, cung_phuong, ngay, thu), goi_y_huong=gy)

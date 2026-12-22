# -*- coding: utf-8 -*-
"""Lời luận và gợi ý hướng Dương Bàn (Chuyển Bàn, sách chủ đạo Thần Kỳ Chi Môn — TKCM; lượt LL-5,
ke-hoach/KE_HOACH_LOI_LUAN.md mục 3–5; tiêu chí bao-cao/luot-ll5/TIEU_CHI.md). Ghép lúc chạy theo công thức từ nhãn câu LL-1,
không viết sẵn bằng AI, không đổi kết quả luận đoán; dùng chung lõi lời luận Phi Bàn (`loi_luan.loi_luan_chung`) và cách xếp
hướng LL-3 (`goi_y_huong`), chỉ thay phần dữ liệu riêng của Dương Bàn:

- Vai chính = `dung_than` của mục; vị trí lấy từ luận đoán mục (`LuanDoanMucDB.vi_tri`). Tên lời thường theo bảng LL-1, trừ
  vai đổi người theo lựa chọn (`TEN_VAI_CHON`: DB-CX người đi = 月干 là người khác đi, ví dụ TKCM-055, 057).
- Câu chưa xét (`khong_xet`): thiếu hướng (vai 方 chưa chọn) / thiếu năm sinh (vai có 年命, chưa nhập) / còn lại máy chưa tự
  kiểm. Câu lợi một phía (chủ / khách: DB-TJ, DB-JS) quy theo `vai_ta` người dùng nhập; không nhập thì xin nhập.
- Thế cung (LL-TC-01) theo dữ liệu L3 / L4 Dương Bàn: vượng suy của cung theo tháng (L3D-VS-01, sách xét 旺相 theo cung), Không
  vong cung theo giờ hoặc ngày (L3D-TK-02, như thế cung Phi Bàn), cách tốt / xấu theo `cach_cat` / `cach_hung` của L5 Dương Bàn
  (gồm ô khắc ứng KNCM xếp 吉格 / 凶格).
- Giải cứu: lời 「但…则…」 của câu (ngoại lệ, DB-HT-12) khi áp.
- Gợi ý hướng: phép xem hướng xuất hành của Dương Bàn là **chính các câu TKCM 出行 xét theo hướng** (L5D-CX-01…07, mẫu
  LL-HG-06) — không mượn phép Kỳ Môn Chỉ Quy; hướng không câu nào ứng → `chua_ro` (TKCM không có câu "ngược lại thì không lợi").
  Mục DB-CX: các câu ấy chính là câu của việc (bậc 1). Mục DB-DK: câu vay theo hướng (DK-04…08) là bậc 1, phép xuất hành để tham
  khảo. Chặn hạ bậc (LL-HG-03): hướng xếp thuận mà Không vong theo giờ (quy ước chương 出行, QUYET_DINH 4b R6), Môn bức
  (L4D-HC-22) hoặc có cách xấu → hạ xuống lẫn tốt xấu. Phương bàn tự chỉ (`PHUONG_SACH_DB`): DB-QT, DB-XA, DB-XS.
"""
import re
from dataclasses import replace
from types import SimpleNamespace

from . import l5_duong_ban_dung_than as D
from .co_so import doi_xung
from .goi_y_huong import HUONG_8, TOI_DA_HANG_DAU, XEP_LOI, _xep_bac_1
from .hon_nhan_hai_ben import doi_loi, phia_loi
from .loi_luan import (GIAI_THICH_TOAN_BAN, GIUA, PHAN_BAN, PHAN_CUA, PHUONG, VUONG_5, VaoLoiLuan, _cham, _ghep_ten,
                       _y, la_ta, loi_cach, loi_khong, loi_luan_chung, loi_vuong, tach_ten_sach)
from .l5_duong_ban_muc_4b import PHUONG as VAI_PHUONG
from .nhan_cau_bang import CHE_DO_HUONG, CHO_DIEN, NHAN_CAU, TEN_VAI
from .ten_viet import TEN_TRANG_THAI_VIET, viet

VUONG_DB = VUONG_5   # vượng suy cung Dương Bàn theo tháng: 旺相休囚死 (L3D-VS-01)
# Vai đổi người theo phương án chọn: (mục, vai, yếu tố) → tên lời thường (bảng LL-1 chỉ có tên theo phương án mặc định)
TEN_VAI_CHON = {("DB-CX", "本人", ("月干",)): "người đi xa (người khác, không phải bạn)",
                # C1 (anh Dũng chốt 18/12/2026): cha mẹ hỏi cho con → can giờ là thí sinh, không phải chính người hỏi
                ("DB-KS", "考生", ("时干",)): "con (thí sinh)"}
# Lời 「但…则不碍事」 của câu (ngoại lệ, kiểm toán LL-5 điểm 11): điều kiện miễn đã có sẵn trên bàn → câu chính không tính vào
# nghiêng, thay bằng câu ghép (nhãn riêng) nói cả hai vế; không dùng "Có cách hóa giải" (nghe như việc người dùng phải làm).
NGOAI_LE_DB = {"L5D-HT-12": ("L5D-HT-11", ("cat", "chung", "chinh",
                                         "Sách có lời thai nhi gặp bất lợi, nhưng thai nhi được khí vượng tướng hoặc gặp cách "
                                         "tốt nên sách nói không đáng ngại"))}
CAU_XUAT_HANH = tuple(f"L5D-CX-0{i}" for i in range(1, 8))
# Câu chỉ đọc khi đi xe / thuyền 「(乘车)」 「(乘船)」 (TKCM tr.pdf 291; ví dụ tác giả không áp cho chuyến bay — luot-4b
# vi_du_tac_gia_xuat_hanh.md mục C5): máy chưa hỏi phương tiện nên không tính vào nghiêng, tầng 1 nêu riêng một câu lưu ý.
CAU_PHUONG_TIEN = frozenset(f"L5D-CX-{i:02d}" for i in range(8, 13))
MO_PHUONG_TIEN = "Lưu ý khi đi xe hoặc đi thuyền"
# Câu đại hung của phép xuất hành (「则大凶」): hướng có câu này luôn xếp nên tránh, không bị câu "vẫn đi được" trung hòa (kiểm toán
# LL-5 điểm 3); trọng số điểm gấp đôi câu xấu thường.
CAU_DAI_HUNG = frozenset(("L5D-CX-05",))
# Việc có cặp vai không phải hai bên tương tác (dấu hiệu thời tiết, nước sông): không dựng câu "phía A khắc phía B" (điểm 13.4)
KHONG_CAP_VAI = frozenset(("DB-TS", "DB-HS"))
# Phía người hỏi → vai của phía đó (vai_ta nhập vào): thế của vai ấy là "thế của chính bạn" (điểm 9)
VAI_PHIA = {"DB-TJ": {"主": "主队", "客": "客队"}, "DB-JS": {"主": "主", "客": "客"}}
CAP_CAN = re.compile("([甲乙丙丁戊己庚辛壬癸])加([甲乙丙丁戊己庚辛壬癸])")
# Phương bàn tự chỉ (chế độ `phuong_sach`): mục → ((vai, mã câu / mục xem, chủ đề), …); câu 「…方向」 của TKCM
PHUONG_SACH_DB = {
    "DB-QT": (("财方", "L5D-QT-14", "Hướng sách chỉ để cầu tài (ba cửa tốt)"),),   # 「以开、休、生落宫为得财方向」 tr.pdf 251
    "DB-XA": (("杜门", "L5D-XA-31", "Hướng kẻ phạm tội lẩn trốn"),),  # 「以杜门落宫为藏匿方向」
    "DB-XS": (("六合", "L5D-XS-30", "Hướng người đi lạc lúc bắt đầu đi"),   # 「六合落宫是行人开始走失的方向」
              ("值符", "L5D-XS-30", "Chỗ người ấy có thể dừng chân giữa đường"),   # 「中间值符落宫、值使门落宫都可能是其落脚点」
              ("值使", "L5D-XS-30", "Chỗ người ấy có thể dừng chân giữa đường"),
              ("用神", "L5D-XS-30", "Hướng cuối cùng thường tìm thấy người"),   # 「最终找回或死亡的方向」: vế 死亡 ở tầng 2
              ("杜门", "L5D-XS-31", "Nếu người ấy cố ý bỏ trốn, hướng ẩn nấp")),
}
CAU_DOI_XUNG = {"L5D-XS-01": ("用神", "Vì bàn đảo ngược hoặc chỗ người đi lạc đang trống, hướng người ấy có thể đã đi "
                                     "(phía đối diện)")}   # câu áp (反吟 hoặc 用神 空亡) → cung đối xung của vai


# ---------------------------------------------------------------- dữ liệu vào

def ten_vai(m, vai: dict, v: str) -> str:
    if m.ma == "DB-CX" and v == "年命" and tuple(vai.get("本人", ())) == ("月干",):   # người khác đi: năm sinh của người đi
        return "năm sinh của người đi xa"
    return TEN_VAI_CHON.get((m.ma, v, tuple(vai.get(v, ()))), TEN_VAI.get((m.ma, v), v))


def ten_nam_sinh(m, vai: dict) -> str:
    """Lời xin năm sinh nói rõ của ai (kiểm toán điểm 10.1): tên vai mang 年命 của mục."""
    if m.ma == "DB-KS" and tuple(vai.get("考生", ())) == ("时干",):   # C1: cha mẹ hỏi cho con — năm sinh của con
        return "Nhập năm sinh của con (thí sinh, không phải năm sinh cha mẹ) để xét thêm điều sách nêu theo năm sinh."
    ten = [ten_vai(m, vai, t) for t, yt in vai.items() if "年命" in yt]
    ai = next((t for t in ten if "bạn" not in t), None)
    if ai:
        ai = ai.replace("năm sinh của ", "").replace("bản mệnh của ", "")
        return f"Nhập năm sinh của {ai} để xét thêm điều sách nêu theo năm sinh."
    return "Nhập năm sinh của bạn để xét thêm điều sách nêu theo năm sinh."


def _chuoi(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, (tuple, list, set, frozenset)):
        for y in x:
            yield from _chuoi(y)


def _vai_cua_cau(c, vai: dict) -> set:
    return {s for s in _chuoi(c.dk) if s in vai}


def _loai_thieu(c, vai: dict, vi_tri: dict, nam_menh) -> set:
    """Các đầu vào người dùng nhập được mà câu đang thiếu: {"huong", "nien_menh"} (rỗng = máy chưa tự kiểm)."""
    thieu = {x for x in _vai_cua_cau(c, vai) if not vi_tri.get(x)}
    ra = set()
    if any(VAI_PHUONG in vai[x] for x in thieu):
        ra.add("huong")
    if nam_menh is None and any("年命" in vai[x] for x in thieu):
        ra.add("nien_menh")
    return ra


def ten_chu_ngu(m, vai: dict) -> str | None:
    """Vai mặc định là chính người hỏi (tên «bạn (…)», LL-1) mà lựa chọn của người dùng đổi sang người khác (TEN_VAI_CHON, vd C1
    DB-KS cha mẹ hỏi → «con (thí sinh)»): tên người ấy — câu sách có chủ ngữ «Bạn» nói về người ấy. None = người hỏi là chủ ngữ."""
    for (ma, v, yt), ten in TEN_VAI_CHON.items():
        if ma == m.ma and tuple(vai.get(v, ())) == yt and la_ta(TEN_VAI.get((ma, v), "")) and not la_ta(ten):
            return ten
    return None


def _cau_ap(m, kq, vai_ta=None, vai: dict | None = None):
    """Đối tượng câu cho lõi lời luận: .ma, .nguon (chuỗi dẫn sách + trang). Mục hôn nhân có phía người hỏi (vai_ta 男家 / 女家,
    bước 4 (3a)): lời «nhà trai / nhà gái / bên nam / bên nữ» đổi thành «phía bạn (…)» / «bên kia (…)» — chỉ đổi chữ, giữ nhãn.
    Vai người hỏi đổi người (`ten_chu_ngu`, vd DB-KS cha mẹ hỏi cho con): chủ ngữ «Bạn» đầu câu → tên người ấy (sửa sau lô kiểm mù
    23 điểm, 19/12/2026 — trước đó câu L5D-KS-01/02/04 vẫn gọi thí sinh là «bạn»)."""
    if kq.ma in NHAN_CAU:
        tc, ph, md, nghia = NHAN_CAU[kq.ma]
        moi = doi_loi(nghia, vai_ta) if phia_loi(vai_ta) else nghia
        ten = ten_chu_ngu(m, vai or {})
        if ten and moi.startswith("Bạn "):
            moi = ten[0].upper() + ten[1:] + moi[len("Bạn"):]
        if moi != nghia:
            return SimpleNamespace(ma=kq.ma, khoa=kq.ma, nguon=kq.nguon, nhan_cau=(tc, ph, md, moi))
    return SimpleNamespace(ma=kq.ma, nguon=kq.nguon)


# ---------------------------------------------------------------- thế cung (LL-TC-01, dữ liệu Dương Bàn)

def cach_cung_db(nc, p: int) -> list:
    """[(loai, cách)] tốt / xấu ở cung p, không đếm trùng: ô khắc ứng KNCM cùng cặp can với một cách TKCM đã có ở cung (vd 丙加戊
    「鸟跌穴」 và 「飞鸟跌穴」) chỉ tính cách TKCM (kiểm toán LL-5 điểm 14); trùng tên lời thường chỉ tính một lần."""
    ds = [("cat", c) for c in D.cach_cat(nc, p)] + [("hung", c) for c in D.cach_hung(nc, p)]
    cap_l4 = {m.group(0) for _, c in ds if c.loai != "khac_ung" for m in CAP_CAN.finditer(c.doi_tuong or "")}
    ra, da = [], set()
    for loai, c in ds:
        if c.loai == "khac_ung" and {m.group(0) for m in CAP_CAN.finditer(c.doi_tuong or "")} & cap_l4:
            continue
        ten_c = viet(c.ten or c.doi_tuong)
        if (loai, ten_c) not in da:
            da.add((loai, ten_c))
            ra.append((loai, c))
    return ra


def the_mot_cung_db(nc, p: int, noi: str, chi_gio: bool = False) -> tuple:
    """(điểm, [(ưu tiên, ý tầng 2)], đếm) của cung p — như loi_luan.the_mot_cung, dữ liệu L3 / L4 Dương Bàn. chi_gio: chỉ Không
    vong theo giờ (gợi ý hướng, quy ước chương 出行; kiểm toán điểm 5)."""
    diem, y, dem = 0, [], {"cat": 0, "hung": 0, "vuong": 0, "suy": 0, "khong": 0}
    tts = nc.trang_thai[p]
    vs = next((t for t in tts if t.doi_tuong == "cung" and t.quy_tac == "L3D-VS-01"), None)
    if vs is not None and vs.ten in VUONG_DB:
        d = VUONG_DB[vs.ten]
        diem += d
        dem["vuong" if d > 0 else "suy"] += 1
        y.append((3, _y("bo_tro", loi_vuong(noi, TEN_TRANG_THAI_VIET[vs.ten], d > 0), "L3D-VS-01")))
    tru = [t.ghi_chu.replace("theo trụ ", "") for t in tts if t.doi_tuong == "cung" and t.ten == "空"
           and (not chi_gio or t.ghi_chu == "theo trụ giờ")]
    if tru:
        diem -= 1
        dem["khong"] += 1
        y.append((1, _y("bo_tro", loi_khong(noi, " và ".join(tru)), "L3D-TK-02")))
    for loai, c in cach_cung_db(nc, p):
        ten_c = viet(c.ten or c.doi_tuong)
        if loai == "cat":
            diem, dem["cat"] = diem + 1, dem["cat"] + 1
            y.append((2, _y("bo_tro", loi_cach(noi, ten_c, True), c.quy_tac)))
        else:
            diem, dem["hung"] = diem - 1, dem["hung"] + 1
            y.append((0, _y("bo_tro", loi_cach(noi, ten_c, False), c.quy_tac)))
    return diem, y, dem


def the_cung_db(nc, m, ldm, vai_ta: str | None = None) -> list:
    """Thế cung từng vai chính (dạng loi_luan.the_cung). Vai của chính người hỏi đứng trước (ý tầng 2 của vai ấy không bị cắt
    trước vai khác cùng mức ưu tiên, kiểm toán điểm 13.5); vai_ta chọn vai phía người hỏi ở DB-TJ, DB-JS (điểm 9)."""
    ra = []
    phia = VAI_PHIA.get(m.ma, {}).get(vai_ta)
    for v in m.dung_than:
        cung = sorted({x.cung for x in ldm.vi_tri.get(v, ())})
        if not cung:
            continue
        ten = ten_vai(m, ldm.vai, v)
        diem, y, dem = 0, [], {"cat": 0, "hung": 0, "vuong": 0, "suy": 0, "khong": 0}
        for p in cung:
            noi = f"{PHAN_CUA} {ten}" + (f" (ở phía {PHUONG[p]})" if len(cung) > 1 and p in PHUONG else "")
            d, yp, dp = the_mot_cung_db(nc, p, noi)
            diem += d
            y += yp
            dem = {k: dem[k] + dp[k] for k in dem}
        if not y:
            continue
        ng = "tot" if diem > 0 else "xau" if diem < 0 else "lan"
        ra.append({"vai": v, "ten": ten, "la_ta": la_ta(ten) or v == phia, "diem": diem, "nghieng": ng, "y": y, "dem": dem})
    return sorted(ra, key=lambda x: not x["la_ta"])


# ---------------------------------------------------------------- cảnh báo toàn bàn

# Lời sách TKCM về cả bàn (tr.pdf 163–165, L4D-HC-23 / 24 / 27): tầng 2 nói nghĩa; tầng 1 một câu lưu ý riêng thay câu chung
# "thế xấu cho mọi việc" của Phi Bàn — TKCM nói 伏吟 「利主不利客…主迟，主慢」, 反吟 「利客不利主。反吟主快，主事有反复」, 五不遇时
# 「大凶…事多不顺，但不一定都凶」 (không phải xấu cho mọi việc).
NGHIA_TOAN_BAN = {
    "伏吟": ("sách nói phục ngâm thì việc chậm, lợi bên ở yên, không lợi bên chủ động",
             "Lưu ý: thời điểm này sách nói việc tiến triển chậm, bên chủ động kém lợi hơn bên ở yên"),
    "反吟": ("sách nói phản ngâm thì việc nhanh nhưng dễ trắc trở, làm đi làm lại, lợi bên chủ động; cửa phản ngâm nặng hơn, "
             "gặp cửa tốt hoặc tam kỳ thì không đáng ngại lắm",
             "Lưu ý: thời điểm này sách nói việc nhanh nhưng dễ trắc trở, làm đi làm lại; bên chủ động lợi hơn"),
    "五不遇时": ("sách nói không nên chọn giờ này để khởi sự; khi xem đoán thì việc nhiều trắc trở, tuy không hẳn đều xấu",
                 "Lưu ý: sách nói không nên chọn giờ này để khởi sự; việc đang hỏi dễ trắc trở, tuy không hẳn đều xấu"),
}


def canh_bao_toan_ban_db(nc) -> list:
    """[(lời, ý tầng 2, lưu ý tầng 1 | False)]: Phục ngâm / Phản ngâm (L3D-PP; gộp với cách L4 cùng tên), cách xấu cả bàn
    (L4D) đủ hiệu lực. Lưu ý tầng 1 chỉ khi cách L4 đủ hiệu lực (vd giờ thiên hiển thì phục ngâm không xấu, L4D-HC-23)."""
    tt, l4 = nc.trang_thai, nc.cach_cuc
    l4_hung = {c.ten: c for c in l4.toan_ban if c.loai == "hung" and c.du_hieu_luc}
    ra, da = [], set()
    for tap, han, ten, giai, ma in ((tt.phuc_ngam, "伏吟", "Phục ngâm", "nằm yên ở chỗ gốc", "L3D-PP-01"),
                                    (tt.phan_ngam, "反吟", "Phản ngâm", "đứng ở phía đối diện chỗ gốc", "L3D-PP-02")):
        if not tap:
            continue
        phan = _ghep_ten([PHAN_BAN[x] for x in ("sao", "mon") if x in tap])
        if not phan:   # L3 Dương Bàn chỉ xét sao, cửa (L3D-PP-01, 02); phần khác: không có lời
            continue
        loi = f"{phan[:1].upper() + phan[1:]} {'của cả bàn' if {'sao', 'mon'} <= tap else 'của một phần bàn'} đang {giai} " \
              f"(tên sách: {ten})"
        dan, luu_y = "", False
        if han in l4_hung:   # L4 Dương Bàn xếp 伏吟 / 反吟 (sao hoặc cửa) vào cách xấu cả bàn: gộp một dòng, kèm nghĩa sách
            loi, dan, ma = f"{loi}; {NGHIA_TOAN_BAN[han][0]}", ma, l4_hung[han].quy_tac
            luu_y = NGHIA_TOAN_BAN[han][1]
            da.add(han)
        ra.append((_cham(loi), _y("bo_tro", loi, ma, dan), luu_y))
    for ten_h, c in l4_hung.items():
        if ten_h in da:
            continue
        gt = GIAI_THICH_TOAN_BAN.get(ten_h)
        nghia, luu_y = NGHIA_TOAN_BAN.get(ten_h, ("sách xếp vào dấu hiệu xấu cho cả bàn",
                                                  "Lưu ý: sách xếp thời điểm này vào loại xấu chung cho cả bàn — đây là "
                                                  "lời chung, câu riêng của việc vẫn là chính"))
        loi = (f"Thời điểm này có dấu hiệu xấu chung: {gt} (tên sách: {viet(ten_h)})" if gt else
               f"Bàn có dấu hiệu xấu chung (tên sách: {viet(ten_h)})") + f"; {nghia}"
        ra.append((_cham(loi), _y("bo_tro", loi, c.quy_tac), luu_y))
    # nhiều lưu ý cùng lúc: gộp một câu tầng 1 (kiểm toán điểm 7.4)
    luu = [x for _, _, x in ra if x]
    if len(luu) > 1:
        gop = "Lưu ý: " + "; ".join(_thuong_dau(x[len("Lưu ý: "):]) for x in luu)
        ra = [(a, y, gop if i == 0 else False) for i, (a, y, _) in enumerate(ra)]
    return ra


def _thuong_dau(s: str) -> str:
    return s[:1].lower() + s[1:]


# ---------------------------------------------------------------- LL-KA-01 (hai vai cùng cung)

QH_HAI_VAI = frozenset(("cung", "hanh", "xung", "xung_khac"))


def _hai_vai(d):
    """Cặp vai của một điều kiện quan hệ giữa hai vai (hoặc 'hoac' toàn quan hệ) | None."""
    con = d[1] if d[0] == "hoac" else [d]
    cap = set()
    for e in con:
        if not (isinstance(e, tuple) and e and e[0] in QH_HAI_VAI):
            return None
        a, b = (e[2], e[3]) if e[0] in ("cung", "hanh") else (e[1], e[2])
        cap |= {a, b}
    return cap


def cap_cung_cung_db(m, ldm):
    """LL-KA-01: câu chính tốt / xấu không áp mà mọi điều kiện hỏng là quan hệ giữa hai vai cùng ở một cung, các điều kiện
    khác đều đúng → (vai A, vai B, cung) | None."""
    cau = {c.ma: c for c in m.cau}
    for kq in ldm.cau:
        nh = NHAN_CAU.get(kq.ma)
        if kq.trang_thai != "khong_ap" or not nh or nh[2] != "chinh" or nh[0] not in ("cat", "hung", "hon_hop"):
            continue
        dk = cau[kq.ma].dk
        if len(dk) != len(kq.dieu_kien) or any(k.dung is None for k in kq.dieu_kien):
            continue
        hong = [d for d, k in zip(dk, kq.dieu_kien) if k.dung is False]
        vai = set()
        for d in hong:
            cap = _hai_vai(d)
            if cap is None:
                vai = None
                break
            vai |= cap
        if not vai or len(vai) != 2:
            continue
        a, b = sorted(vai, key=lambda v: list(m.vai).index(v) if v in m.vai else 99)
        ca, cb = ({x.cung for x in ldm.vi_tri.get(v, ())} for v in (a, b))
        if len(ca) == 1 and ca == cb and ten_vai(m, ldm.vai, a) != ten_vai(m, ldm.vai, b):   # điểm 13.3: không "bạn và bạn"
            return a, b, next(iter(ca))
    return None


# ---------------------------------------------------------------- lời luận

def _vi_db(nc, m, vai: dict):
    """Hàm (câu áp) → lời «vì» từ điều kiện của câu (vi_dieu_kien); None = chưa phủ."""
    from .vi_dieu_kien import NguCanhVi, TenBen
    cau = {c.ma: c for c in m.cau}

    def vi_tri(x):
        return D.vi_tri_vai(nc, vai, x) if x in vai else ()
    ng = NguCanhVi("DB", TenBen(lambda x: ten_vai(m, vai, x), vai), lambda dk: D.danh_gia(nc, dk, vai).dung, vi_tri,
                   lambda p: nc.ban[p].mon)
    return lambda c: ng.va(cau[c.ma].dk) if c.ma in cau else None


def _thu_db(nc, m, ldm, ap: list, vai: dict) -> dict:
    """{ô nhập: hàm sinh danh sách câu áp theo từng giá trị}: tám hướng, 60 năm sinh. Chỉ xét lại các câu đang chờ ô ấy."""
    from .co_so import CAN, CHI
    cho = {"huong": [], "nien_menh": []}
    for kq in ldm.cau:
        if kq.trang_thai == "khong_xet" and kq.ma not in CAU_PHUONG_TIEN:
            c = next(x for x in m.cau if x.ma == kq.ma)
            for k in _loai_thieu(c, vai, ldm.vi_tri, nc.nam_menh):
                cho[k].append(c)
    ra = {}
    if cho["huong"]:
        ra["huong"] = lambda: (ap + _xet(nc, m, cho["huong"], {**vai, **{t: (f"cung:{p}",) for t in vai_huong(m)}})[0]
                               for p in sorted(HUONG_8))
    if cho["nien_menh"]:
        ra["nien_menh"] = lambda: (ap + _xet(replace(nc, nam_menh=CAN[i % 10] + CHI[i % 12], canh_bao=[]), m, cho["nien_menh"], vai)[0]
                                   for i in range(60))
    return ra


def loi_luan_db(nc, m, ldm, vai_ta: str | None, gy: dict | None = None, huong_chon: int | None = None) -> dict:
    """Lời luận một mục Dương Bàn trên luận đoán mục đã có (ldm = LuanDoanMucDB). vai_ta '男家' / '女家' (mục hôn nhân): chỉ đổi
    chữ «bên bạn / bên kia», phần còn lại xét như không nhập phía (bước 4 (3a))."""
    phia, vai_ta = vai_ta, (None if phia_loi(vai_ta) else vai_ta)
    vai = ldm.vai
    ap, chua_xet, luu_y, thieu_ca = [], [], [], set()
    bo = {NGOAI_LE_DB[ma_nl][0] for kq in ldm.cau if kq.trang_thai == "ap"
          for ma_nl, _, tt, _ in kq.ngoai_le if tt == "ap" and ma_nl in NGOAI_LE_DB}
    for kq in ldm.cau:
        if kq.trang_thai == "ap" and kq.ma in CAU_PHUONG_TIEN:
            luu_y.append(_cau_ap(m, kq, vai=vai))
        elif kq.trang_thai == "ap" and kq.ma in bo:   # câu chính có lời 「但…则不碍事」 áp: dùng câu ghép thay
            ma_nl = next(x for x, (goc, _) in NGOAI_LE_DB.items() if goc == kq.ma)
            ap.append(SimpleNamespace(ma=ma_nl, khoa=ma_nl, nguon=kq.nguon, nhan_cau=NGOAI_LE_DB[ma_nl][1]))
        elif kq.trang_thai == "ap":
            ap.append(_cau_ap(m, kq, phia, vai))
        elif kq.trang_thai == "khong_xet":
            cau = next(c for c in m.cau if c.ma == kq.ma)
            lt = _loai_thieu(cau, vai, ldm.vi_tri, nc.nam_menh)
            thieu_ca |= lt
            chua_xet.append((_cau_ap(m, kq, vai=vai), "huong" if "huong" in lt else "nien_menh" if lt else None))

    def dien_cho(c, nghia, gy_):
        con = list(CHO_DIEN[c.ma])   # Dương Bàn: chỉ cờ lúc / số (không có câu chỉ nơi cần điền)
        y = _y("sach", nghia, c.ma, c.nguon)
        y["may_chua_dien"] = con
        return y, con, nghia

    vai_c = [x for x in m.dung_than if ldm.vi_tri.get(x)]
    v = VaoLoiLuan(
        ap=ap, chua_xet=chua_xet, vai_c=vai_c[:1] if m.ma in KHONG_CAP_VAI else vai_c,
        cung_vai=lambda x: {p.cung for p in ldm.vi_tri.get(x, ())}, ten_vai=lambda x: ten_vai(m, vai, x),
        cap_cung=lambda: cap_cung_cung_db(m, ldm), giai_cuu=[], the=lambda: the_cung_db(nc, m, ldm, vai_ta),
        cb=lambda: canh_bao_toan_ban_db(nc), dien_cho=dien_cho, luu_y=(MO_PHUONG_TIEN, luu_y),
        nien_loi=ten_nam_sinh(m, vai), cau_huong=cau_huong_db, muc=m.ma, he="DB", vi=_vi_db(nc, m, vai),
        cap_nguoc=[x[:2] for x in m.cap_nguoc], thu=_thu_db(nc, m, ldm, ap, vai))
    ll = loi_luan_chung(v, vai_ta, vai_ta, gy, huong_chon)
    hai = D.nam_sinh_hai_ben(nc, m.ma)
    if len(hai) == 1:   # bước 4 (3a): chỉ một bên có năm sinh — không suy thay bên kia
        ben = D.TEN_BEN["女命" if "男命" in hai else "男命"]
        ll["vi_sao"].append(tach_ten_sach(_y("thieu", doi_loi(f"Chưa có năm sinh {ben} nên chưa so năm sinh hai bên", phia),
                                             "L5D-HN-09")) | {"lop_hien": "chinh"})
    # câu thiếu cả hướng lẫn năm sinh, hoặc phần hướng thiếu năm sinh: vẫn xin năm sinh (kiểm toán điểm 10.3, 10.4)
    if ("nien_menh" in thieu_ca or gy and any(y["ma"] == "L5D-CX-07" and y["loai"] == "thieu" for y in gy["vi_sao"])) and \
            "nien_menh" not in {c["khoa"] for c in ll["can_nhap_them"]}:
        ll["can_nhap_them"].append({"khoa": "nien_menh", "loi": ten_nam_sinh(m, vai)})
    return ll


def cau_huong_db(gy: dict | None, huong_chon: int | None) -> str | None:
    """Câu hướng tầng 1 của Dương Bàn (kiểm toán điểm 2, 4): không nói "không có hướng nào thật thuận" khi nhiều hướng sách không
    nói gì (TKCM không có câu "ngược lại thì không lợi"); việc mượn phép xuất hành ghi rõ là tham khảo."""
    if gy is None:
        return None
    from .goi_y_huong import cau_tang_1, ke_huong
    if gy["che_do"] == "phuong_sach":
        return cau_tang_1(gy, huong_chon)
    theo = {h["cung"]: h for h in gy["huong"]}
    phan = []
    if huong_chon in theo:
        phan.append(f"Hướng bạn chọn, {PHUONG[huong_chon]}, {XEP_LOI[theo[huong_chon]['xep']]}")
    nen, tranh = gy["hang_dau"]["nen"], gy["hang_dau"]["tranh"]
    dau = "" if phan else ("Tham khảo hướng đi theo cách xem hướng của sách: " if gy["che_do"] == "xuat_hanh"
                           else "Xét theo hướng: ")
    if nen:
        phan.append(dau + "thuận nhất là " + ke_huong(gy, "nen", nen))
    elif any(h["xep"] == "chua_ro" for h in gy["huong"]):
        phan.append(dau + "chưa có hướng nào sách nói rõ là thuận (nhiều hướng sách không có lời riêng)")
    else:
        phan.append(dau + "không có hướng nào thật thuận")
    if tranh:
        phan.append("nên tránh " + ke_huong(gy, "tranh", tranh))
    s = "; ".join(phan)
    return s[:1].upper() + s[1:]


# ---------------------------------------------------------------- gợi ý hướng

def vai_huong(m) -> set:
    """Tên vai là hướng người dùng chọn (「所往之方」)."""
    return {t for t, yt in m.vai.items() if VAI_PHUONG in yt}


def _xet(nc, m, cau, vai: dict) -> tuple:
    """(câu áp, câu không xét được) trên vai đã gán hướng."""
    ap, kx = [], []
    for c in cau:
        tt = D._trang_thai([D.danh_gia(nc, d, vai) for d in c.dk])
        if tt == "ap":
            ap.append(SimpleNamespace(ma=c.ma, nguon=D.nguon_cua(c.trang, c.sach or m.sach)))
        elif tt == "khong_xet":
            kx.append(c)
    return ap, kx


def _ly_bac_2(ap: list, tham_khao: bool) -> list:
    dau = "Tham khảo cách xem hướng đi của sách: " if tham_khao else "Theo cách xem hướng đi của sách, hướng này: "
    return [_y("sach", dau + NHAN_CAU[c.ma][3][:1].lower() + NHAN_CAU[c.ma][3][1:], c.ma, c.nguon) for c in ap]


def _xep_db(ap: list, vai_ta) -> tuple:
    """Như goi_y_huong._xep_bac_1, thêm: câu đại hung (CX-05) → luôn `tranh`, điểm câu đó gấp đôi (kiểm toán điểm 3)."""
    xep, d, y, cp, co_xau = _xep_bac_1(ap, vai_ta)
    dai = sum(c.ma in CAU_DAI_HUNG for c in ap)
    if dai:
        xep, co_xau = "tranh", True
    return xep, d - dai, y, cp, co_xau


def ly_do_chan_db(nc, p: int) -> tuple:
    """([lời], {mã đã nêu}) lý do chặn hướng `nen` (LL-HG-03, dữ liệu Dương Bàn): Không vong theo giờ, Môn bức (L4D-HC-22),
    cách xấu của bảng cách cục TKCM đủ hiệu lực (không tính ô khắc ứng KNCM — kiểm toán điểm 4.2)."""
    ra, ma = [], set()
    if any(t.doi_tuong == "cung" and t.ten == "空" and t.ghi_chu == "theo trụ giờ" for t in nc.trang_thai[p]):
        ra.append("đang “trống” theo giờ (tên sách: Không vong)")
        ma.add("L3D-TK-02")
    if any(c.quy_tac == "L4D-HC-22" and c.du_hieu_luc for c in nc.cach_cuc[p]):
        ra.append("cửa bị cung khắc (tên sách: Môn bức)")
        ma.add("L4D-HC-22")
    hung = [c for c in nc.cach_cuc[p] if c.loai == "hung" and c.du_hieu_luc and c.quy_tac != "L4D-HC-22"]
    if hung:
        ra.append("có dấu hiệu xấu (tên sách: " + ", ".join(dict.fromkeys(viet(c.ten or c.doi_tuong) for c in hung)) + ")")
        ma |= {c.quy_tac for c in hung}
    return ra, ma


def goi_y_huong_db(nc, m, ldm, vai_ta: str | None) -> dict | None:
    """Gợi ý hướng một mục Dương Bàn (dạng hợp đồng như Phi Bàn, GHEP_WEB_TRACH_NHAT.md mục 3 điều 10 c). `diem` chỉ để xếp
    trong cùng `xep`: câu riêng của việc nặng hơn phép xuất hành (6 / 2 điểm mỗi câu — kiểm toán điểm 1), thế cung ±1."""
    cd = CHE_DO_HUONG.get(m.ma, "khong")
    if cd == "khong":
        return None
    if cd == "phuong_sach":
        return _phuong_sach_db(m, ldm)
    vh = vai_huong(m)
    cau_1 = [c for c in m.cau if _vai_cua_cau(c, {t: 1 for t in vh}) and c.ma not in CAU_PHUONG_TIEN] if cd == "sach" else []
    la_cx = m.ma == "DB-CX"   # câu của việc chính là phép xuất hành: không có bậc 2 riêng
    m_cx = D.MUC["DB-CX"]
    cau_2 = [] if la_cx else [c for c in m_cx.cau if c.ma in CAU_XUAT_HANH]
    vai_cx = D.vai_cua(m_cx)   # người đi = 日干 (「一般以日干落宫为出行之人」, TKCM tr.pdf 291)
    huong, can_phia, kx_nien = [], False, False
    for p in sorted(HUONG_8):
        h = f"cung:{p}"
        ap1, kx1 = _xet(nc, m, cau_1, {**ldm.vai, **{t: (h,) for t in vh}}) if cau_1 else ([], [])
        x1, d1, y1, cp, co_xau1 = _xep_db(ap1, vai_ta)
        ap2, kx2 = _xet(nc, m_cx, cau_2, {**vai_cx, "方": (h,)}) if cau_2 else ([], [])
        x2, d2, _, _, co_xau2 = _xep_db(ap2, vai_ta)
        can_phia = can_phia or cp
        kx_nien = kx_nien or (nc.nam_menh is None and any(c.ma == "L5D-CX-07" for c in kx1 + kx2))
        if x1:
            xep, theo, co_xau, ly = x1, "sach", co_xau1, y1 + _ly_bac_2(ap2, True)
            if x1 == "nen" and x2 == "tranh":   # câu của việc thuận mà phép xuất hành xấu: nêu cả hai, hạ một bậc
                xep = "trung"
                ly.append(_y("suy_luan", "Câu sách của việc này thuận cho hướng này nhưng cách xem hướng đi của sách nói hướng "
                                         "này xấu nên xếp lẫn tốt xấu", "LL-HG-04"))
        elif x2:
            xep, theo, co_xau, ly = x2, "xuat_hanh", co_xau2, _ly_bac_2(ap2, False)
        else:
            xep, theo, co_xau = "chua_ro", "sach" if cd == "sach" else "xuat_hanh", False
            ai = ("Sách của việc này" if la_cx or not cau_2 else
                  "Câu của việc này và cách xem hướng đi của sách" if cau_1 else "Cách xem hướng đi của sách")
            ly = [_y("suy_luan", f"{ai} không có câu nào ứng với hướng này lúc này", "LL-HG-06")]
        d3, y3, _ = the_mot_cung_db(nc, p, "Hướng này", chi_gio=True)
        da_noi = set()
        if xep == "nen":
            chan, ma_chan = ly_do_chan_db(nc, p)
            if chan:
                xep = "trung"
                ly.append(_y("suy_luan", f"Hướng này {_ghep_ten(chan)} nên hạ xuống lẫn tốt xấu", "LL-HG-03"))
                da_noi = ma_chan
        ly += [e for _, e in sorted(y3, key=lambda e: e[0]) if e["ma"] not in da_noi][:2]
        huong.append({"cung": p, "phuong": PHUONG[p], "xep": xep, "theo": theo,
                      "diem": 6 * d1 + 2 * d2 + d3, "ly_do": ly})
    nen = sorted((h for h in huong if h["xep"] == "nen"), key=lambda h: (-h["diem"], h["cung"]))
    tranh = sorted((h for h in huong if h["xep"] == "tranh"), key=lambda h: (h["diem"], h["cung"]))
    vi_sao = [_y("suy_luan", "Xếp hướng: câu sách của chính việc (nếu có) quyết trước, cách xem hướng đi của sách sau; thế từng "
                             "hướng chỉ dùng để xếp các hướng cùng bậc", "LL-HG-04"),
              _y("suy_luan", "Cách xem hướng đi của sách ở đây là các câu chương Xuất hành của sách Thần Kỳ Chi Môn xét theo hướng "
                             "đi, lấy bạn làm người đi; máy xét lại các câu ấy cho từng hướng" +
                 ("" if la_cx else " và cho cả các việc phải đi tới nơi khác (máy tự mở rộng cách xem này cho các việc phải đi xa)") +
                 "; hướng không câu nào ứng thì để “sách không có lời riêng”; chỗ “trống” (tên sách: Không vong) xét theo giờ "
                 "như các ví dụ của chương này", "LL-HG-06")]
    if kx_nien:
        vi_sao.append(_y("thieu", "Phần “năm sinh của người đi đứng ở chính hướng đi mà bị tổn hại / giam / trống” chưa xét "
                                  "được vì chưa nhập năm sinh", "L5D-CX-07", D.nguon_cua(291)))
    if can_phia:
        vi_sao.append(_y("suy_luan", "Có câu sách theo hướng chỉ lợi cho một bên: cần biết bạn ở bên nào mới tính được",
                         "LL-PH-01"))
    return {"che_do": cd, "huong": huong,
            "hang_dau": {"nen": [h["cung"] for h in nen[:TOI_DA_HANG_DAU]],
                         "tranh": [h["cung"] for h in tranh[:TOI_DA_HANG_DAU]]},
            "phuong_sach": [], "vi_sao": vi_sao, "ban_than": None}


def _phuong_sach_db(m, ldm) -> dict:
    ra, vi_sao, da = [], [], set()
    ap = {c.ma: c for c in ldm.cau if c.trang_thai == "ap"}

    def them(p, chu_de, ma, dan=""):
        if (chu_de, p) in da:   # 值符 và 值使 cùng cung: một dòng (kiểm toán điểm 12.2)
            return
        da.add((chu_de, p))
        noi = GIUA if p == 5 else f"phía {PHUONG[p]}"
        ra.append({"cung": p, "phuong": GIUA if p == 5 else PHUONG[p], "chu_de": chu_de, "noi": noi,
                   **_y("sach", f"{chu_de}: {noi}", ma, dan)})

    for ma, (x, chu_de) in CAU_DOI_XUNG.items():
        if ma in ap:
            for p in sorted({doi_xung(v.cung) for v in ldm.vi_tri.get(x, ()) if v.cung != 5}):
                them(p, chu_de, ma, ap[ma].nguon)
    for x, ma, chu_de in PHUONG_SACH_DB.get(m.ma, ()):
        for p in sorted({v.cung for v in ldm.vi_tri.get(x, ())}):
            them(p, chu_de, ma)
    if m.ma == "DB-XS" and any(NHAN_CAU[c][0] == "hung" and NHAN_CAU[c][2] == "chinh" for c in ap):
        vi_sao.append(_y("sach", "Sách ghi hướng cuối cùng tìm thấy người cũng có thể là nơi người ấy gặp nạn; bàn này có câu "
                                 "xấu nên lưu ý", "L5D-XS-30"))
    if not ra:
        vi_sao.append(_y("suy_luan", "Sách chỉ phương theo vị trí trên bàn, nhưng ở thời điểm này yếu tố đó không có trên bàn "
                                     "nên chưa chỉ được phương", "LL-HG-02"))
    return {"che_do": "phuong_sach", "huong": [], "hang_dau": {"nen": [], "tranh": []}, "phuong_sach": ra,
            "vi_sao": vi_sao, "ban_than": None}


# ---------------------------------------------------------------- gắn vào luận đoán

def huong_chon(m, vai: dict) -> int | None:
    """Cung người dùng chọn làm hướng (vai 方 = cung:N) | None."""
    for t in vai_huong(m):
        yt = vai.get(t, ())
        if len(yt) == 1 and yt[0].startswith("cung:"):
            return int(yt[0][5:])
    return None


# C8 (anh Dũng chốt phương án A 18/12/2026, bao-cao/nguyen-ly-3-truc/04-diem-can-anh-chon.md): TKCM tr.pdf 382 có hai câu gần nhau
# dùng can ngày cho hai phía — 「日干加庚，则主胜」 (can ngày là bên chủ) và 「也可以日干为我方，以时干为敌方」 (can ngày là phe ta). Người
# dùng ở phía khách: thêm chú thích ở dòng mục xem câu thứ hai; không đổi kết luận. (mục, mã mục xem, vai_ta) → chú thích.
CHU_XEM_PHIA = {("DB-JS", "L5D-JS-30", "客"): "Cách xem phụ trong sách coi can ngày là phe bạn (khác cách trên coi can ngày là "
                                              "bên chủ — chỉ tham khảo khi xét riêng cặp can ngày – can giờ)"}


def chu_xem_phia(ldm, vai_ta: str | None):
    """LuanDoanMucDB với ghi chú dòng mục xem theo phía người hỏi (CHU_XEM_PHIA); không có thì giữ nguyên."""
    if not any((ldm.muc, x.ma, vai_ta) in CHU_XEM_PHIA for x in ldm.xem):
        return ldm
    return replace(ldm, xem=tuple(
        replace(x, ghi_chu="; ".join(filter(None, (x.ghi_chu, CHU_XEM_PHIA[(ldm.muc, x.ma, vai_ta)]))))
        if (ldm.muc, x.ma, vai_ta) in CHU_XEM_PHIA else x for x in ldm.xem))


def gan_loi_luan(nc, ldm, vai_ta: str | None = None, goi_y_huong: bool = True):
    """LuanDoanMucDB có thêm loi_luan, goi_y_huong (goi_y_huong=False → None); dòng mục xem có chú thích theo phía (C8)."""
    m = D.MUC[ldm.muc]
    ldm = chu_xem_phia(ldm, vai_ta)
    gy = goi_y_huong_db(nc, m, ldm, vai_ta) if goi_y_huong else None
    return replace(ldm, loi_luan=loi_luan_db(nc, m, ldm, vai_ta, gy, huong_chon(m, ldm.vai)), goi_y_huong=gy)

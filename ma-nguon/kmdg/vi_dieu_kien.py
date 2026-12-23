# -*- coding: utf-8 -*-
"""Lời «vì» theo LOẠI điều kiện và từ điển ngắn của khối `loi_luan.tra_loi` (thiết kế 23/12/2026 mục 4, 7; anh Dũng duyệt khuôn
23/12/2026). Mỗi câu sách áp được vì các điều kiện của nó đủ; hàm ở đây đổi các điều kiện ấy ra lời thường, không viết theo từng
câu, không thêm ý. Loại chưa có lời → None: câu ấy giữ lời cũ và được đếm là chưa phủ (tên sao, tên thần, tên can là thuật ngữ bị
cấm ở lời hiển thị nên điều kiện chỉ nêu tên chúng cũng là chưa phủ).

Từ chuyên môn viết bằng dấu `{khóa}`; `giai_nghia` thay bằng từ, lần đầu kèm giải nghĩa. Mỗi từ có mã nguồn (kèm trang) theo hệ;
từ không có nguồn ở hệ nào thì hệ ấy không dùng được (KeyError → test bắt).
"""
import re
from itertools import product

from .co_so import VO_KHI
from .loi import ChuaCoNguon
from .ten_viet import HAN

HE = ("PB", "DB", "MP")
# khóa → (từ, giải nghĩa, {hệ: mã nguồn}, mẫu tìm từ trong lời)
TU_DIEN = {
    "khac": ("khắc", "ở thế lấn hơn", {"PB": "L5-QU-03", "DB": "L5D-QH-01", "MP": "L5M-QH-01"}, r"\bkhắc (?=\(ở thế|ô |dấu )"),
    "sinh": ("sinh", "nâng đỡ, giúp cho", {"PB": "L5-QU-03", "DB": "L5D-QH-01", "MP": "L5M-QH-01"}, r"\bsinh (?=\(nâng|ô |dấu )"),
    "ngang": ("ngang nhau", "cùng loại, không bên nào ép bên nào",
              {"PB": "L5-QU-03", "DB": "L5D-QH-01", "MP": "L5M-QH-01"}, r"(?:ô|dấu hiệu) của [^.;:]*?\bngang nhau\b"),   # «hai bên ngang nhau» trong câu sách là lời thường
    "xung": ("xung", "đứng đối nhau", {"PB": "L5-QU-04", "DB": "L5D-QH-01"}, r"\bxung (?=\(đứng|với )"),
    "manh": ("đang có sức", "hợp mùa", {"PB": "L3-VS-01", "DB": "L3D-VS-01", "MP": "L3M-VS-02"}, r"\bđang có sức\b"),
    "yeu": ("đang kém sức", "trái mùa; chỉ là dấu hiệu trên bàn, không nói về tiền hay quyền của người thật",
            {"PB": "L3-VS-01", "DB": "L3D-VS-01", "MP": "L3M-VS-02"}, r"\bđang kém sức\b"),
    "trong": ("đang “trống”", "sách gọi vậy khi ô chưa đủ sức; chỉ là dấu hiệu trên bàn",
              {"PB": "L3-TK-02", "DB": "L3D-TK-02", "MP": "L3M-TK-01"}, r"“trống”"),
    "vui": ("bị vùi", "không ra sức được", {"PB": "L3-NM-01", "DB": "L3D-NM-03"}, r"\bbị vùi\b"),
    "hinh": ("bị tổn hại", "dấu hiệu trên bàn, không phải có người sắp hại bạn", {"PB": "L3-KH-01", "DB": "L3D-KH-01"},
             r"\bbị tổn hại\b"),
    "cua_tot": ("cửa tốt", "một trong ba cửa Khai, Hưu, Sinh", {"PB": "L5-QU-06", "DB": "L5D-QU-11"}, r"\bcửa tốt\b"),
    "cua_xau": ("cửa xấu", "loại cửa sách xếp là xấu", {"PB": "L5-SD-05", "DB": "L5D-QU-11"}, r"\bcửa xấu\b"),
    "ky": ("dấu hiệu tốt", "sách gọi là kỳ", {"PB": "L5-QU-06", "DB": "L4D-QU-01"}, r"\bdấu hiệu tốt\b"),
    "the_tot": ("thế ghép tốt", "các dấu hiệu trong ô ghép lại, sách xếp là tốt", {"PB": "L5-QU-06", "DB": "L5D-QU-11"},
                r"\bthế ghép tốt\b"),
    "the_xau": ("thế ghép xấu", "các dấu hiệu trong ô ghép lại, sách xếp là xấu", {"PB": "L5-QU-06", "DB": "L5D-QU-11"},
                r"\bthế ghép xấu\b"),
    "yen": ("nằm yên chỗ cũ", "việc chậm", {"PB": "L3-PP-01", "DB": "L3D-PP-01"}, r"\bnằm yên chỗ cũ\b"),
    "dao": ("sang phía đối diện", "việc dễ đảo lại", {"PB": "L3-PP-02", "DB": "L3D-PP-02"}, r"\bsang phía đối diện\b"),
}
# Việc tiền bạc: «trống» dễ bị hiểu là hết tiền (đọc thử Muse 23/12/2026) → giải nghĩa nói thẳng.
VIEC_TIEN = frozenset(("DB-DK", "DB-FK", "DB-TD", "DB-QT", "DB-TZ", "DB-HH", "DT-JE", "DT-FZ", "DT-TZ", "DT-DF", "DT-QC",
                       "DT-HH", "MP-QC", "MP-TZ"))
GIAI_TRONG_TIEN = "sách gọi vậy khi ô chưa đủ sức; không có nghĩa là hết tiền"
TU_NGUYEN = ("cua_tot", "cua_xau", "the_tot", "the_xau", "manh", "yeu")
DAU = re.compile(r"\{([a-z_]+)\}")
MON = {"休": "Hưu", "生": "Sinh", "伤": "Thương", "杜": "Đỗ", "景": "Cảnh", "死": "Tử", "惊": "Kinh", "开": "Khai"}
MANH_DU = frozenset("旺相")


def tu_va_giai(khoa: str, muc: str) -> tuple:
    tu, giai, _, _ = TU_DIEN[khoa]
    return tu, GIAI_TRONG_TIEN if khoa == "trong" and muc in VIEC_TIEN else giai


def giai_nghia(ds_loi: list, he: str, muc: str) -> tuple:
    """Thay {khóa} trong các lời (theo thứ tự hiện); lần đầu kèm giải nghĩa trong ngoặc. → (lời, [mã nguồn từ điển từng lời])."""
    da, ra, ma = set(), [], []
    for s in ds_loi:
        for k in TU_NGUYEN:   # từ đứng sẵn trong nghĩa câu sách: cũng phải giải nghĩa ở lần đầu
            s = re.sub(TU_DIEN[k][3], "{" + k + "}", s)
        cua_loi = []

        def thay(m):
            k = m.group(1)
            tu, giai = tu_va_giai(k, muc)
            nguon = TU_DIEN[k][2][he]
            if k in da:
                return tu
            da.add(k)
            cua_loi.append(nguon)
            return f"{tu} ({giai})"
        ra.append(DAU.sub(thay, s))
        ma.append(list(dict.fromkeys(cua_loi)))
    return ra, ma


def kiem_giai_nghia(ds_loi: list, muc: str) -> list:
    """Từ trong từ điển có mặt ở khối mà lần đầu không kèm giải nghĩa."""
    loi = []
    for k, (tu, _, _, mau) in TU_DIEN.items():
        dau = next((s for s in ds_loi if re.search(mau, s)), None)
        if dau is None:
            continue
        tu, giai = tu_va_giai(k, muc)
        tim = re.search(mau, dau)
        vi_tri = tim.end() - len(tu) if k == "ngang" else tim.start()
        if not dau[vi_tri:].startswith((f"{tu} ({giai})", f"{tu.split(' ')[-1]} ({giai})")):
            loi.append(f"từ «{tu}» chưa giải nghĩa ở lần đầu: {dau[:80]}")
    return loi


# ---------------------------------------------------------------- tên một bên

def _la_chuoi(x) -> bool:
    return isinstance(x, str)


class TenBen:
    """Tên lời thường của vai / yếu tố trong điều kiện. ten_vai: hàm của hệ (mục, lựa chọn đã gắn). Không nói được → None."""

    def __init__(self, ten_vai, vai):
        self.ten_vai, self.vai, self.da_goi = ten_vai, vai, set()

    def __call__(self, x):
        if not _la_chuoi(x):
            return None
        if x in self.vai:
            ten = self.ten_vai(x).replace("can ngày lúc hỏi", "ngày hỏi")
            ten = re.sub(r" \((?:theo|tháng|năm) [^()]*\)", "", ten)
            if ten.startswith("cửa (xét"):
                ten = "một cửa trên bàn"
            self.da_goi.add(ten)
            return None if HAN.search(ten) else ten
        if x.startswith("mon:") and x[4:] in MON:
            return f"cửa {MON[x[4:]]}"
        return None


def _o(ten):
    return f"ô của {ten}"


# ---------------------------------------------------------------- lời theo loại điều kiện (hai hệ có bảng điều kiện)

def _hai(mau):
    def f(c, dk, A, B):
        a, b = c.ten(A), c.ten(B)
        return None if not a or not b or a == b else mau.format(a=_o(a), b=_o(b))
    return f


def _mot(mau):
    def f(c, dk, A, *_):
        a = c.ten(A)
        return mau.format(a=_o(a)) if a else None
    return f


SINH = _hai("{a} {{sinh}} {b}")
KHAC = _hai("{a} {{khac}} {b}")
NGANG = _hai("{a} và {b} {{ngang}}")
CHUNG = _hai("{a} và {b} là một")
XUNG = _hai("{a} {{xung}} với {b}")
MANH = _mot("{a} {{manh}}")
YEU = _mot("{a} {{yeu}}")
TRONG = _mot("{a} {{trong}}")
VUI = _mot("{a} {{vui}}")
HINH = _mot("{a} {{hinh}}")


def _mon(c, dk, A, tap, *_):
    """Cửa ở ô của A thuộc tập: nói đúng cửa đang có trên bàn."""
    a, m = c.ten(A), c.mon(A, tap)
    return f"{_o(a)} có cửa {MON[m]}" if a and m else None


def _la(c, dk, A, tap):
    a, mon = c.ten(A), [x[4:] for x in tap if x.startswith("mon:")]
    if not a or len(mon) != len(tap):
        return None
    dung = [m for m in mon if c.la(A, "mon:" + m)]
    return f"{a} đứng ở cửa {MON[dung[0]]}" if dung and dung[0] in MON else None


def _tuong_sinh(c, dk, A, B):
    return SINH(c, dk, A, B) if c.dung(("sinh", A, B)) else SINH(c, dk, B, A)


def _suy_pb(c, dk, A, tap=None):
    return YEU(c, dk, A)


def _ngam(khoa, cum):
    def f(c, dk, A=None):
        if A is None:
            return "cả bàn " + cum
        a = c.ten(A)
        return f"{a} {cum}" if a else None
    return f


def _ton_tai(c, dk, ten, con):
    return c.va(con)


def _xep(mon):
    def f(c, dk, A, xep):
        a = c.ten(A)
        return f"{_o(a)} có một {mon} sách xếp là {'tốt' if xep == 'cat' else 'xấu'}" if a else None
    return f


HUONG_BAN = {1: "Bắc", 2: "Tây Nam", 3: "Đông", 4: "Đông Nam", 5: None, 6: "Tây Bắc", 7: "Tây", 8: "Đông Bắc", 9: "Nam"}


def _cung(c, dk, A, tap, *_):
    """A đứng ở một trong các ô sách nêu: nói đúng ô trên bàn."""
    a, p = c.ten(A), c.o_so(A, tap)
    if not a or p is None:
        return None
    return f"{a} đứng ở ô chính giữa bàn" if p == 5 else f"{a} đứng ở ô phía {HUONG_BAN[p]} của bàn"


def _dau(khoa):
    """Quan hệ của chính hai dấu hiệu (không phải của hai ô)."""
    def f(c, dk, A, B):
        a, b = c.ten(A), c.ten(B)
        if not a or not b or a == b:
            return None
        return (f"dấu hiệu của {a} và dấu hiệu của {b} {{ngang}}" if khoa == "ngang" else
                f"dấu hiệu của {a} {{{khoa}}} dấu hiệu của {b}")
    return f


def _o_khac_dau(c, dk, A):
    a = c.ten(A)
    return f"{_o(a)} {{khac}} dấu hiệu của chính {a}" if a else None


def _dau_khac_o(c, dk, A):
    a = c.ten(A)
    return f"dấu hiệu của {a} {{khac}} ô nó đứng" if a else None


LOI_PB = {
    "cung": _cung, "hanh_sinh": _dau("sinh"), "hanh_khac": _dau("khac"), "hanh_bi_hoa": _dau("ngang"), "cung_khac": _o_khac_dau,
    "khac_cung": _dau_khac_o,
    "sinh": SINH, "khac": KHAC, "bi_hoa": NGANG, "tuong_sinh": _tuong_sinh, "bi_khac": lambda c, d, A, B: KHAC(c, d, B, A),
    "xung": XUNG, "dong_cung": CHUNG, "khong": TRONG, "mo": VUI, "kich_hinh": HINH,
    "vuong": MANH, "cung_vuong": MANH, "suy": _suy_pb, "cung_suy": _suy_pb,
    "dac_ky": _mot("{a} có một {{ky}}"), "cat_mon": _mot("{a} có {{cua_tot}}"), "hung_mon": _mot("{a} có {{cua_xau}}"),
    "cat_cach": _mot("{a} có {{the_tot}}"), "hung_cach": _mot("{a} có {{the_xau}}"),
    "ky_mon_cat_cach": _mot("{a} có đủ {{ky}}, {{cua_tot}} và {{the_tot}}"),
    "than_xep": _xep("vị thần"), "sao_xep": _xep("ngôi sao"),
    "mon": _mon, "la": _la, "ton_tai": _ton_tai,
    "phuc_ngam": _ngam("yen", "{yen}"), "phan_ngam": _ngam("dao", "{dao}"),
    "noi": _mot("{a} ở phía trong bàn"), "ngoai": _mot("{a} ở phía ngoài bàn"),
}


def _cung_db(c, dk, qh, A, B):
    f = {"生": SINH, "克": KHAC}.get(qh)
    if f:
        return f(c, dk, A, B)
    if qh in ("比和", "同宫"):
        return CHUNG(c, dk, A, B) if c.dung(("cung", "同宫", A, B)) else NGANG(c, dk, A, B)
    return None


def _bac_db(vi_tri_tap):
    def f(c, dk, A, *ar):
        tap = set(ar[vi_tri_tap])
        return MANH(c, dk, A) if tap <= MANH_DU else YEU(c, dk, A) if tap <= VO_KHI else None
    return f


def _tt_db(c, dk, A, tap, ma, ten):
    tap = set(tap)
    if tap <= {"入墓", "入库"}:
        return VUI(c, dk, A)
    if tap == {"反吟"}:
        return _ngam("dao", "{dao}")(c, dk, A)
    if tap == {"伏吟"}:
        return _ngam("yen", "{yen}")(c, dk, A)
    return _bac_db(0)(c, dk, A, tap)


def _mon_dd(c, dk, A, bac, *_):
    return MANH(c, dk, A) if set(bac) <= MANH_DU else YEU(c, dk, A) if set(bac) <= VO_KHI else None


def _hanh_db(c, dk, qh, A, B):
    k = {"生": "sinh", "克": "khac", "比和": "ngang"}.get(qh)
    return _dau(k)(c, dk, A, B) if k else None


def _sao_db(c, dk, A, tap, *_):
    """Chỉ khi tập đúng là cả nhóm sao tốt / sao xấu của sách; sao đích danh thì chưa có lời."""
    from .l5_duong_ban_dung_than import CAT_TINH, HUNG_TINH
    a = c.ten(A)
    loai = "tốt" if set(tap) == CAT_TINH else "xấu" if set(tap) == HUNG_TINH else None
    return f"{_o(a)} có một ngôi sao sách xếp là {loai}" if a and loai else None


def _noi_db(c, dk, A, ban):
    a = c.ten(A)
    return f"{_o(a)} ở phía {'trong' if ban == '内盘' else 'ngoài'} bàn" if a else None


def _ngam_db(khoa):
    """Điều kiện chỉ cần sao HOẶC cửa: nói đúng phần đang có trên bàn (như cảnh báo cả bàn); vắng thì nói «sao hoặc cửa»."""
    def f(c, dk, phan):
        co = [ten for k, ten in (("sao", "sao"), ("mon", "cửa")) if k in phan and c.dung((dk[0], (k,)))]
        if len(co) == 2:
            return f"sao và cửa của cả bàn {{{khoa}}}"
        ten = co[0] if co else " hoặc ".join(t for k, t in (("sao", "sao"), ("mon", "cửa")) if k in phan)
        return f"{ten} của {'một phần ' if co else ''}bàn {{{khoa}}}"
    return f


LOI_DB = {
    "cung": _cung_db, "cung_tt": _bac_db(0), "tt": _tt_db, "sao_vs": _bac_db(0), "mon_dd": _mon_dd,
    "xung": XUNG, "dong_cung": CHUNG, "hanh": _hanh_db, "sao_o": _sao_db, "cung_la": _cung,
    "xung_khac": lambda c, d, A, B: XUNG(c, d, A, B) if c.dung(("xung", A, B)) else KHAC(c, d, A, B),
    "khong": TRONG, "khong_gio": TRONG, "khong_tru": TRONG,
    "dac_ky": LOI_PB["dac_ky"], "cat_mon": LOI_PB["cat_mon"], "hung_mon": LOI_PB["hung_mon"],
    "cat_cach": LOI_PB["cat_cach"], "hung_cach": LOI_PB["hung_cach"],
    "cat_than": _mot("{a} có một vị thần sách xếp là tốt"),
    "mon_o": _mon, "noi": _noi_db,
    "viec": lambda c, d, x, loi: "bạn cho biết mình đang giữ chức" if x == "tai_chuc" else None,
    "phuc_ngam": _ngam_db("yen"), "phan_ngam": _ngam_db("dao"),
}
NOI_DIEU_KIEN = {"PB": LOI_PB, "DB": LOI_DB}


# Điều kiện nói được cả khi vắng: lời chỉ gồm tên các bên, không nêu cửa / ô đang thấy trên bàn.
VANG_DUOC = frozenset(("sinh", "khac", "bi_hoa", "xung", "dong_cung", "khong", "mo", "kich_hinh", "vuong", "cung_vuong", "suy", "cung_suy",
                       "dac_ky", "cat_mon", "hung_mon", "cat_cach", "hung_cach", "ky_mon_cat_cach", "than_xep", "sao_xep", "phuc_ngam",
                       "phan_ngam", "noi", "ngoai", "hanh_sinh", "hanh_khac", "cung_tt", "khong_gio", "khong_tru", "cat_than"))


class NguCanhVi:
    """Đổi điều kiện của một câu đã áp ra lời. danh_gia: hàm (điều kiện) → True / False / None trên đúng bàn; vi_tri: (vai) →
    các vị trí; o_mon: (cung) → cửa ở cung."""

    def __init__(self, he, ten: TenBen, danh_gia, vi_tri, o_mon):
        self.he, self.ten, self._dg, self._vt, self._o_mon = he, ten, danh_gia, vi_tri, o_mon

    def dung(self, dk) -> bool:
        try:
            return self._dg(dk) is True
        except (ChuaCoNguon, KeyError, ValueError):
            return False

    def mon(self, A, tap):
        return next((m for v in self._vt(A) if (m := self._o_mon(v.cung)) in tap and m in MON), None)

    def o_so(self, A, tap):
        return next((v.cung for v in self._vt(A) if v.cung in tap), None)

    def la(self, A, doi_tuong) -> bool:
        return any(v.doi_tuong == doi_tuong for v in self._vt(A))

    def mot(self, dk):
        """Lời của một điều kiện đúng trên bàn; None = loại chưa có lời."""
        loai = dk[0]
        if loai == "hoac":
            return next((s for d in dk[1] if self.dung(d) and (s := self.mot(d))), None)
        if loai == "va":
            return self.va(dk[1])
        f = NOI_DIEU_KIEN[self.he].get(loai)
        return f(self, dk, *dk[1:]) if f else None

    def va(self, ds):
        """Mọi điều kiện con, kể cả điều kiện loại trừ (`khong_co`): có câu áp chính vì thiếu một dấu hiệu (vd DT-ZR «không được thăng»),
        bỏ nó đi thì lý do thành sai. Một điều kiện chưa có lời → cả câu chưa phủ."""
        co = [self.mot(d) for d in ds if d[0] != "khong_co"]
        vang = [self.vang(d[1]) for d in ds if d[0] == "khong_co"]
        if not all(co) or not all(vang):
            return None
        s = self.gop_chu(list(dict.fromkeys(co)))
        kn = list(dict.fromkeys(self.gop_chu(list(dict.fromkeys(x))) for v in vang for x in v))   # mọi khả năng, mỗi khả năng là một chuỗi vế
        nhieu_ve = any(len(set(x)) > 1 for v in vang for x in v)
        thieu = ("" if not kn else "không thấy " + " hay ".join(kn) if not nhieu_ve else f"không thấy cùng lúc {kn[0]}" if len(kn) == 1 else
                 "không gặp trường hợp nào sau đây: " + "; ".join(f"({i}) {x}" for i, x in enumerate(kn, 1)))
        return f"{s}, mà {thieu}" if s and thieu else s or thieu or None

    def vang(self, dk):
        """Các khả năng của một điều kiện KHÔNG có trên bàn: [[vế, …], …] (mỗi khả năng đủ mọi vế mới tính là gặp). Chỉ loại có lời không
        tùy ô đang đứng; None = chưa có lời."""
        if dk[0] == "hoac":
            ra = [self.vang(d) for d in dk[1]]
            return [x for v in ra for x in v] if ra and all(ra) else None
        if dk[0] in ("va", "ton_tai"):
            ra = [self.vang(d) for d in dk[-1]]
            return [[v for ve in x for v in ve] for x in product(*ra)] if ra and all(ra) else None
        s = self.mot(dk) if dk[0] in VANG_DUOC else None
        return [[s]] if s else None

    def gop_chu(self, ds):
        """«ô của A có x và ô của A có y» → «ô của A có x và có y»."""
        ra, chu = [], None
        for s in ds:
            moi = next((t for t in sorted(self.ten.da_goi, key=len, reverse=True) if s.startswith(_o(t) + " ")), None)
            ra.append(s[len(_o(chu)) + 1:] if moi and moi == chu and " và ô của " not in s else s)
            chu = moi
        return " và ".join(ra)


# ---------------------------------------------------------------- Minh Pháp: quan hệ nằm ở nhãn câu «mã:[vai:]quan hệ»

QH_MENH = {"生命": ("X", "sinh", "M"), "命生": ("M", "sinh", "X"), "克命": ("X", "khac", "M"), "命克": ("M", "khac", "X"),
           "泄命": ("M", "sinh", "X"), "受制命": ("M", "khac", "X"), "比和": ("X", "ngang", "M"), "比合": ("X", "ngang", "M")}


def vi_minh_phap(nhan: str, chinh: str, ten, co_menh: bool):
    """Lời «vì» của câu Minh Pháp xét cung của vai với cung năm sinh; nhãn khác → None (chưa phủ)."""
    vai, _, qh = nhan.rpartition(":")
    a = ten(vai or chinh)
    if not a or HAN.search(a):
        return None
    if qh in ("旺相", "休囚"):
        return _o(a) + (" {manh}" if qh == "旺相" else " {yeu}")
    if qh not in QH_MENH or not co_menh:
        return None
    x, k, y = QH_MENH[qh]
    b = {"X": _o(a), "M": "ô năm sinh của bạn"}
    return f"{b[x]} và {b[y]} {{ngang}}" if k == "ngang" else f"{b[x]} {{{k}}} {b[y]}"


# Từ (chữ thường) mà khối tra_loi luôn giải nghĩa ở lần đầu — công cụ đo dùng để trừ ra khỏi từ chuyên môn chưa giải nghĩa.
TU_DIEN_MAU = frozenset(w for tu, *_ in TU_DIEN.values() for w in (tu, tu.split(" ")[-1]))

# -*- coding: utf-8 -*-
"""Khối `loi_luan.tra_loi` — lời luận theo khuôn «trả lời, vì sao, trái chiều, nên làm» (thiết kế 23/12/2026; anh Dũng duyệt khuôn, mẫu
LL-MC-01, LL-KN-01 và việc bỏ câu «hỏi lại vào giờ khác» ngày 23/12/2026). Chỉ đổi LỜI: không đổi `nghieng`, `tam_thoi`, câu áp,
xếp hướng. Khóa cũ (`ket_qua`, `vi_sao`…) giữ nguyên cho web cũ.

`tra_loi` = [{phan, loi, can_cu: [mã], trang: [«sách tr. N»]}], theo thứ tự hiện. `phan`:
  tra_loi (luôn có, đứng đầu) · muc_chac · vi_sao · cau_thuan / cau_nghich (khi sách nói hai chiều) · trai_chieu · nen_lam ·
  doi_ket_luan (kèm khóa `khoa`: ô nhập máy đã thử thấy đổi được kết luận) · chi_tiet (web thu gọn dưới «Vì sao»).
Khối này là phần bấm mở «Vì sao, theo sách nào». Phần nhìn thấy ngay là khối thứ hai `nhin_ngay` (Thủy Còi quyết 23/12/2026 sau ba lượt đọc
thử): [{phan: ket_qua | nen_lam | trai_chieu | doi_ket_luan, loi, can_cu, trang}], mỗi dòng rút từ đúng một vế ở trên, cùng mã, bằng lời
thường: không chữ chuyên môn (`CHUYEN_MON`), không trang sách, tối đa `TOI_DA_CHU` chữ. Không thêm ý ngoài vế gốc.
`can_cu` là mã đọc được (DT-XB-阴杜 → DT-XB-Âm Đỗ), vì web hiện danh sách này ở chế độ Chuyên sâu; đổi về mã bảng quy tắc bằng `ma_goc`.
Vế có hướng kèm khóa `huong` = {nen, do, tranh: [cung]} để đối chiếu bảng hướng.

Mọi lời ghép bằng hàm từ mã câu, điều kiện của câu (`vi_dieu_kien`) và bảng hướng. Trang trong lời lấy từ khối nguồn của mã.
"""
import re
from functools import lru_cache

from .nhan_cau_bang import CHUA_CHAC
from .ten_viet import HAN, co_han, viet
from .vi_dieu_kien import TU_DIEN_MAU, giai_nghia, kiem_giai_nghia  # noqa: F401

PHAN = ("tra_loi", "muc_chac", "vi_sao", "cau_thuan", "cau_nghich", "trai_chieu", "nen_lam", "doi_ket_luan", "chi_tiet")
HUONG_NGAN = {1: "Bắc", 2: "Tây Nam", 3: "Đông", 4: "Đông Nam", 6: "Tây Bắc", 7: "Tây", 8: "Đông Bắc", 9: "Nam"}
MAU_HUONG = re.compile(r"(?<![\w])(Tây Nam|Tây Bắc|Đông Nam|Đông Bắc|Bắc|Nam|Đông|Tây)(?![\w])")
SO_CHU = {1: "Một", 2: "Hai", 3: "Ba", 4: "Bốn", 5: "Năm", 6: "Sáu", 7: "Bảy", 8: "Tám"}
TOI_DA_VI_SAO = 2
CAU_GOC_HUONG = "tính từ chỗ bạn xuất phát"

# LL-KN-01 «chưa nên … lúc này»: việc người hỏi tự quyết làm hay hoãn. Mục không có ở đây (bệnh, thời tiết, tìm người…) thì không có câu này.
HANH_DONG = {
    "DB-DK": "đi hỏi", "DT-JE": "đi hỏi", "DT-DF": "đi nhờ vả", "DT-GY": "đi gặp", "DT-YG": "đi gặp",
    "DT-FR": "đi thăm", "DT-FY": "đi thăm", "DB-CX": "lên đường", "DT-CH": "lên đường", "DT-DU": "lên đường", "DT-SL": "lên đường",
    "MP-LT": "lên đường", "MP-SS": "qua sông, đi thuyền", "DT-QY": "dời chỗ ở", "DB-TD": "đi đòi nợ", "DT-TZ": "đi đòi nợ",
    "MP-TZ": "đi đòi nợ", "DB-FK": "cho vay", "DT-FZ": "cho vay", "DB-MH": "mua hàng", "DT-MH": "mua hàng", "DB-MM": "bán hàng",
    "DT-TH": "bán tống hàng", "DT-TQ": "bán tống hàng", "DB-JY": "chốt giao dịch", "DT-JY": "chốt giao dịch",
    "MP-JY": "chốt giao dịch", "DB-TZ": "bỏ tiền đầu tư", "DB-HH": "góp vốn", "DT-HH": "góp vốn", "DB-KD": "mở cửa hàng",
    "DT-KD": "mở cửa hàng", "DB-FC": "chốt mua bán nhà đất", "DT-MF": "chốt mua nhà đất", "DB-TY": "đổi việc", "DT-TY": "xin thôi việc",
}
# Ý còn treo khi đi lúc này không lợi mà sách trái nhau; mục khác: «việc có thành».
CON_TREO = {"DT-GY": "người ta có giúp", "DT-DF": "người ta có giúp"}
# Câu trả lời gọn theo MÃ câu sách (không theo ca), khi nghĩa ở bảng nhãn đọc rời thì cụt; mã khác dùng công thức chung.
LOI_GON = {"L5D-GZ-03": "Có khả năng được việc, nếu bạn cố gắng", "L5D-DK-03": "Vay lúc này nghiêng về không thành"}
# Câu «cả bàn» → (lời khuyên khi việc không bị khuyên hoãn, lời nói nhanh / chậm)
TOAN_BAN = {
    "L4D-HC-24": ("chủ động làm trước, đừng ngồi chờ, vì lúc này lợi cho bên chủ động; việc nhanh nhưng dễ trắc trở, phải làm đi "
                  "làm lại", "nhanh nhưng dễ trắc trở, lợi bên chủ động",
                  "Chủ động làm trước, đừng ngồi chờ; việc có thể nhanh nhưng dễ trắc trở, phải làm lại"),
    "L4D-HC-23": ("đừng vội, vì lúc này lợi cho bên ở yên; việc tiến triển chậm", "chậm, lợi bên ở yên",
                  "Đừng vội; việc tiến triển chậm"),
}
# Phần nhìn thấy ngay
PHAN_NGAY = ("ket_qua", "nen_lam", "trai_chieu", "doi_ket_luan")
NHAN_NGAY = {"ket_qua": "Kết quả", "nen_lam": "Nên làm", "trai_chieu": "Điều trái chiều"}
TOI_DA_CHU = 110
CHUYEN_MON = re.compile(
    r"\bô\b(?! uế)|(?<!nghiêm )\bkhắc\b|\bsinh (?=ô\b|\(|dấu|cung|bạn\b)|“trống”|(?<!tiếng )\btrống\b|\btam kỳ\b|gọi là kỳ|\bkỳ tốt\b|"
    r"(?<!sấm )\b(?:trái|hợp) mùa(?! mưa)|\b(?:kém|có) sức\b|\bxung (?:với|khắc|\()|\bcửa (?:tốt|xấu)|thế ghép|cách (?:tốt|xấu)\b|bị vùi|tổn hại|nằm yên chỗ cũ|"
    r"phía đối diện|\bcung\b|\bcan (?:ngày|giờ|năm|tháng)|\bđịa chi\b|nguyệt kiến|(?:trên|theo) bàn|toại ý|không vong|phục ngâm|phản ngâm|"
    r"dụng thần|vượng tướng|tương sinh|(?:cùng|tính) hành\b|trực (?:phù|sử)|\btr\. ?\d", re.I)
# Nghĩa câu sách đọc rời còn chữ chuyên môn: lời thường cùng ý, theo mã câu; rồi tới các cụm dùng chung.
NGHIA_THUONG = {
    "DT-ZR-05": "Không được thăng chức", "DT-HH-05": "Nguồn lợi hướng về bạn, thuận", "DT-HH-06": "Nguồn lợi chưa hướng về bạn",
    "L5D-HN-09": "Theo năm sinh, bên nam nâng đỡ bên nữ", "L5D-HN-10": "Theo năm sinh, bên nữ nâng đỡ bên nam",
    "L5D-HN-11": "Theo năm sinh, bên nam lấn át bên nữ", "L5D-HN-12": "Theo năm sinh, bên nữ lấn át bên nam",
    "L5D-HN-13": "Theo năm sinh, hai bên hòa nhau", "L5M-DT-21:比和": "Bạn và người phân xử hòa nhau",
    "DT-VC-美格克": "Thế đẹp mà bị lấn át thì giảm giá trị", "DT-VC-美格克-两": "Bị lấn át hai lần thì cái xấu càng nặng",
    "DT-DF-04": "Đi sẽ bị thiệt hại", "L5M-DT-17:景门:旺相": "Việc giấy tờ thuận, dễ thành",
    "DT-VC-丁壬-伤杜": "Tuy hợp nhưng vướng bế tắc, thiệt hại, không dùng được",
    "DT-VC-庚符": "Phải tránh những thế lấn át mình, nếu không sẽ bất lợi",
    "DT-VS-乙符使-惊开": "Gặp thế lấn át thì sức giảm nửa, nhưng quân chủ vẫn không họa",
}
CUM_THUONG = ((" (ba cửa tốt)", ""), ("Vì bàn đảo ngược hoặc chỗ người đi lạc đang trống, hướng", "Hướng"), (" (phía đối diện)", ""),
              ("vì bàn đảo ngược hoặc chỗ người đi lạc đang trống, hướng", "hướng"), ("được khí vượng tướng hoặc gặp cách tốt", "đang thuận"), ("xung khắc", "không hợp nhau"), ("khắc chế", "lấn át"),
              ("khắc nhau", "kỵ nhau"), ("khắc chồng", "lấn át chồng"), ("khắc vợ", "lấn át vợ"), ("toại ý", "như ý"),
              ("yếu tố tốt đang vượng", "yếu tố tốt đang mạnh"), ("theo phương sách chỉ trên bàn", "theo hướng sách chỉ"),
              ("từ phương sách chỉ trên bàn", "từ hướng sách chỉ"), ("con vật đi lạc trên bàn", "con vật đi lạc"),
              ("quan hệ tương sinh", "quan hệ hợp nhau"), ("tra theo địa chi ứng với từng nước cổ", "tra theo bảng của sách"),
              ("tính hành ", "tính "), ("Sách cho hai dấu hiệu trái chiều", "có hai lời trái nhau"), ("sách cho hai dấu hiệu trái chiều", "có hai lời trái nhau"))
MUC_NGAY = {"cao": "cao", "vua": "vừa, còn điểm cần lưu ý", "vua_hai_ve": "vừa, vì sách nói cả hai mặt",
            "thap": "thấp, vì hai lời trái nhau", "thap_phu": "thấp, vì chỉ có lời phụ"}
MUC_CHAC = {"cao": "cao, vì lời sách chỉ một chiều", "vua": "vừa, vì lời sách nghiêng một chiều nhưng còn điểm trái hoặc cảnh báo",
            "vua_hai_ve": "vừa, vì chính câu sách nói cả hai mặt", "thap": "thấp, vì lời sách trái nhau",
            "thap_phu": "thấp, vì chỉ có câu sách phụ"}


def _thuong(s):
    return s[:1].lower() + s[1:] if s else s


def _hoa(s):
    return s[:1].upper() + s[1:] if s else s


def _cham(s):
    s = s.rstrip().rstrip(";,")
    return s if s.endswith((".", "!", "?")) else s + "."


def _noi(ds, cuoi=" và "):
    ds = list(dict.fromkeys(ds))
    return "" if not ds else ds[0] if len(ds) == 1 else ", ".join(ds[:-1]) + cuoi + ds[-1]


def _nhe(s):
    """Lời sách «chắc chắn» đứng cạnh «mức chắc» làm người đọc hiểu hai nghĩa (đọc thử 23/12/2026): bỏ chữ nhấn, giữ ý. Từ chuyên môn
    có sẵn trong nghĩa câu đổi về từ của từ điển."""
    s = re.sub(r"(?i)(?<!không )(?<!chưa )\bchắc chắn\s+", "", s)
    for cu, moi in (("được khí vượng tướng", "đang có sức"), ("cách tốt", "thế ghép tốt"), ("cách xấu", "thế ghép xấu")):
        s = s.replace(cu, moi)
    return s


# ---------------------------------------------------------------- trang

@lru_cache(maxsize=1)
def _bang_ma_goc() -> dict:
    from .nguon_quy_tac import NGUON_QUY_TAC
    return {viet(m): m for m in NGUON_QUY_TAC if co_han(m)}


def ma_goc(ma: str) -> str:
    """Mã đọc được trong `can_cu` → mã của bảng quy tắc (bảng một-một, test_ghi_chu_bien_tap khóa)."""
    return _bang_ma_goc().get(ma, ma)


def trang_cua(ma: str) -> str | None:
    """«Tên sách tr. N» của một mã quy tắc; mẫu LL-… và mã không có trang → None."""
    from .loi_luan import MAU, _nguon, _trang_sach
    ma = ma_goc(ma)
    if ma in MAU:
        return None
    return _trang_sach(_nguon(ma)).removeprefix(" — theo ") or None


def trang_ds(ds_ma) -> list:
    return list(dict.fromkeys(t for m in ds_ma if (t := trang_cua(m))))


def _dan(ds_ma) -> str:
    """Phần dẫn trang trong ngoặc, gộp các trang cùng sách."""
    theo = {}
    for t in trang_ds(ds_ma):
        sach, tr, so = t.partition(" tr. ")
        theo.setdefault(sach + tr, []).append(so)
    return f" ({'; '.join(k + ', '.join(so) for k, so in theo.items())})" if theo else ""


def _thg(s: str) -> str:
    """Lời thường cho phần nhìn thấy ngay: bỏ trang, tên quẻ sau hướng, chữ nhấn; đổi cụm chuyên môn có sẵn trong nghĩa câu."""
    s = re.sub(r"(?i)(?<!không )(?<!chưa )\bchắc chắn\s+", "", s)
    s = re.sub(r" \((?:Khảm|Khôn|Chấn|Tốn|Càn|Đoài|Cấn|Ly)\)", "", s)
    for cu, moi in CUM_THUONG:
        s = s.replace(cu, moi).replace(_hoa(cu), _hoa(moi))
    return s


def ngay(phan: str, loi: str, bot: int = 0) -> tuple:
    """Dòng nhìn thấy ngay của một vế. bot > 0: bỏ trước (số lớn trước) khi cả khối quá TOI_DA_CHU; vế gốc vẫn ở phần bấm mở."""
    return phan, loi, bot


def ve(phan: str, loi: str, can_cu, **them) -> dict:
    can_cu = list(dict.fromkeys(can_cu))
    return {"phan": phan, "loi": _cham(loi), "can_cu": can_cu, "trang": trang_ds(can_cu), **them}


# ---------------------------------------------------------------- nghiêng (tính lại độc lập với lõi lời luận, để thử giá trị nhập)

def chia_nhom(ap, ta) -> tuple:
    """({chiều: {bậc: [câu]}}, bậc quyết, mã nghiêng, [câu lợi một phía chưa biết phía]) như lõi loi_luan_chung."""
    from .loi_luan import CAU_PHU_NHE, _kh, _nh, _quy_doi
    nhom, can_phia = {t: {"chinh": [], "phu": []} for t in ("cat", "hung", "hon_hop")}, []
    for c in ap:
        tc0, _, md, _ = _nh(c)
        if _kh(c) in CHUA_CHAC or (_kh(c) in CAU_PHU_NHE and md == "phu") or tc0 in ("trung", "ung_ky"):
            continue
        tc = _quy_doi(_kh(c), ta, _nh(c))
        if tc is None:
            can_phia.append(c)
        else:
            nhom[tc][md].append(c)
    bac = "chinh" if any(n["chinh"] for n in nhom.values()) else "phu"
    t, x, h = (nhom[k][bac] for k in ("cat", "hung", "hon_hop"))
    return nhom, bac, "lan" if (t and x) or h else "tot" if t else "xau" if x else "chua_ro", can_phia


def o_nhap_doi_ket_luan(v, ta, vai_ta, nghieng, huong_chon, bang_huong=False) -> list:
    """Các ô nhập mà ít nhất một giá trị làm đổi kết luận (LL-KA-02b): thử hết giá trị từng ô, mỗi lần một ô."""
    ra = []
    for khoa, sinh in (v.thu or {}).items():
        if khoa == "huong" and (huong_chon is not None or bang_huong and nghieng != "chua_ro"):
            continue   # đã chọn, hoặc bảng hướng đã xét đủ tám hướng theo câu của chính việc và lời đã nói (thiết kế mục 3.7)
        if any(chia_nhom(ap, ta)[2] != nghieng for ap in sinh()):
            ra.append(khoa)
    if vai_ta is None and ta is None and chia_nhom(v.ap, None)[3] and any(
            chia_nhom(v.ap, p)[2] != nghieng for p in ("主", "客")):
        ra.append("vai_ta")
    return ra


XIN = {"huong": "hướng bạn định đi (hoặc hướng của người, việc cần tìm)", "vai_ta": "bạn là bên chủ động tìm tới hay bên ở yên chờ"}


# ---------------------------------------------------------------- mức chắc (LL-MC-01)

def muc_chac(nghieng, bac, nhom, co_canh_bao, con_cho, trai_huong) -> str | None:
    """Độ rõ của lời sách, không phải xác suất. Cao: mọi câu một chiều, không cảnh báo, không câu nào chờ xét. Vừa: một chiều nhưng có
    dấu hiệu trái, cảnh báo hoặc câu chờ xét (kể cả câu sách tự nói hai vế). Thấp: câu chính trái nhau, hoặc chỉ có câu phụ."""
    if nghieng == "chua_ro":
        return None
    if bac == "phu" or nhom["cat"]["chinh"] and nhom["hung"]["chinh"]:
        return "thap"
    chieu = [k for k in nhom if nhom[k]["chinh"] or nhom[k]["phu"]]
    if len(chieu) > 1 or chieu == ["hon_hop"] or co_canh_bao or con_cho or trai_huong:
        return "vua"
    return "cao"


# ---------------------------------------------------------------- hướng

class Huong:
    """Tóm bảng hướng cho lời: nen / do (đỡ hơn cả, chỉ khi không có nen) / tranh, kèm mã câu đã xếp."""

    def __init__(self, gy, muc):
        self.gy = gy if gy and gy["che_do"] in ("sach", "xuat_hanh") else None
        self.hs = self.gy["huong"] if self.gy else []
        self.nen = self.gy["hang_dau"]["nen"] if self.gy else []
        self.trung = [h["cung"] for h in self.hs if h["xep"] == "trung"]
        self.tranh = [h["cung"] for h in self.hs if h["xep"] == "tranh"]
        self.do = [] if self.nen else self.trung
        self.muc = muc

    def ma(self, ds, rieng=None):
        """Mã câu sách đứng trong lý do của các hướng; rieng=True chỉ câu của chính việc, False chỉ phép xem hướng."""
        ra = []
        for h in self.hs:
            if h["cung"] in ds:
                sach = [y["ma"] for y in h["ly_do"] if y["loai"] == "sach"]
                ra += [m for m in sach if rieng is None or (not la_phep_huong(m)) == rieng]
        return list(dict.fromkeys(ra))


def la_phep_huong(ma: str) -> bool:
    return ma.startswith(("L5D-CX-", "DT-CH-", "L5M-ZS-50"))


def _ten_huong(ds):
    return _noi([HUONG_NGAN[p] for p in ds])


def _nghia_ma(ma):
    from .nhan_cau_bang import NHAN_CAU
    return NHAN_CAU[ma] if ma in NHAN_CAU else None


def loi_huong(h: Huong, nghieng: str, hd: str | None) -> dict | None:
    """Vế «nên làm» về hướng: nói hướng dùng được trước; còn đúng một hướng thì nói rõ là duy nhất."""
    if not h.gy or not h.hs or all(x["xep"] == "chua_ro" for x in h.hs):
        return None
    tranh, can_cu, phan, gon = h.tranh, [], [], []
    dau = f"nếu vẫn phải {hd or 'đi'}" if nghieng == "xau" else "nếu phải đi"
    bt = h.gy.get("ban_than")
    if h.nen:
        phan.append(f"{dau}: nơi đến ở hướng {_ten_huong(h.nen)} ({CAU_GOC_HUONG}) thì nên đi")
        gon.append(phan[0])
        can_cu += h.ma(h.nen)
        if tranh:
            phan.append(f"ở {_ten_huong(tranh)} thì nên tránh")
            gon.append(phan[1] if len(tranh) <= 3 else f"{SO_CHU[len(tranh)].lower()} hướng khác nên tránh, xem bảng hướng")
            can_cu += h.ma(tranh)
    elif h.do and len(h.do) <= 2:
        mot = len(h.do) == 1 and len(tranh) == 7
        loi = f"{dau}, nơi đến nên ở hướng {_ten_huong(h.do)} ({CAU_GOC_HUONG})" + ("" if mot else ", đỡ hơn các hướng khác")
        ma = [m for m in h.ma(h.do, False) if _nghia_ma(m)]
        if len(h.do) == 1 and ma:   # câu tốt mà hướng bị hạ bậc (LL-HG-03): nói cả hai mặt, không chỉ trích lời tốt
            loi += ("; sách có lời thuận cho hướng này nhưng ô ấy cũng có dấu hiệu xấu" if _nghia_ma(ma[0])[0] == "cat" else
                    f"; sách ghi: {_thuong(_nhe(_nghia_ma(ma[0])[3]))}")
            can_cu += ma[:1]
        else:
            can_cu += h.ma(h.do)
        phan.append(loi)
        gon.append(loi.replace("; sách có lời thuận cho hướng này nhưng ô ấy cũng có dấu hiệu xấu", ", dù sách có cả lời thuận lẫn điều xấu")
                   .replace("; sách ghi: ", "; "))
        if tranh:
            phan.append((f"{SO_CHU[len(tranh)].lower()} hướng còn lại đều nên tránh" if mot else f"tránh {_ten_huong(tranh)}"))
            can_cu += h.ma(tranh, True) or h.ma(tranh)
            gon.append(phan[-1] if mot or len(tranh) <= 3 else f"{SO_CHU[len(tranh)].lower()} hướng khác nên tránh, xem bảng hướng")
    elif bt:
        return None   # đã nói ở câu «chính bạn» (nen_lam_ban_than)
    elif tranh:
        phan.append(f"chưa có hướng nào sách nói rõ là thuận; {dau} thì tránh nơi đến ở hướng {_ten_huong(tranh)} ({CAU_GOC_HUONG})")
        gon.append(phan[0])
        can_cu += h.ma(tranh)
    else:
        return None
    ds_ma = list(dict.fromkeys(can_cu)) or ["LL-HG-04"]
    return ve("nen_lam", _hoa("; ".join(phan)) + _dan(ds_ma), ds_ma, ngay=ngay("nen_lam", _hoa(_thg("; ".join(gon)))),
              huong={"nen": h.nen, "do": h.do if not h.nen and len(h.do) <= 2 else [], "tranh": tranh})


# ---------------------------------------------------------------- ghép

class DauVao:
    """Mọi thứ lõi lời luận đã tính, đủ để ghép `tra_loi`."""

    def __init__(self, **k):
        self.__dict__.update(k)


def _cap_nguoc(d) -> list:
    """Cặp câu trái nhau cùng áp mà sách không phân xử (`cap_nguoc` của mục): gộp các cặp nói về cùng một người, việc."""
    from .loi_luan import _kh, _nh
    ap = {_kh(c): _nh(c)[3] for c in d.v.ap}
    nhom = {}
    for a, b in d.v.cap_nguoc:
        if a not in ap or b not in ap:
            continue
        ta, tb = ap[a].split(), ap[b].split()
        n = next((i for i, (x, y) in enumerate(zip(ta, tb)) if x != y), min(len(ta), len(tb)))
        if n < 2 or not ta[n:] or not tb[n:]:   # không có phần chung ở đầu: đọc nguyên hai câu
            nhom.setdefault((a, b), []).append((a, b, None, ap[a], ap[b]))
        else:
            nhom.setdefault(tuple(ta[:3]), []).append((a, b, " ".join(ta[:n]), " ".join(ta[n:]), " ".join(tb[n:])))
    ra = []
    da_ke = {_kh(c) for k in ("cat", "hung") for c in d.nhom[k][d.bac]} if d.nghieng == "lan" else set()
    for ds in nhom.values():
        if all({a, b} <= da_ke for a, b, *_ in ds):   # đã kể ở câu thuận, câu nghịch
            continue
        *_, chung, x, y = min(ds, key=lambda e: len(e[2] or ""))
        ma = [m for e in ds for m in e[:2]]
        nguoi = " (lời sách theo bàn, không phải nhận xét về người thật)" if (chung or "").startswith("Người") else ""
        ve_dau = f"về {_thuong(chung)} có hai dấu hiệu ngược nhau{nguoi}: " if chung else "có hai dấu hiệu ngược nhau: "
        # người thật: chỉ nói có hai lời ngược nhau, hai lời để ở phần bấm mở (chữ như «độc ác» người đọc nhớ nhất, đọc thử 23/12/2026)
        gon = (f"về {_thuong(chung)}, sách có hai lời ngược nhau, không nói lời nào đúng hơn; đó là lời sách, không phải nhận xét về người thật"
               if nguoi else (f"về {_thuong(chung)}, " if chung else "") + f"sách có hai lời ngược nhau ({_thuong(x)}; {_thuong(y)}), "
               "không nói lời nào đúng hơn")
        ra.append(ve("trai_chieu", f"{_hoa(ve_dau)}{_thuong(x)}; và {_thuong(y)}{_dan(ma)}. Sách không nói bên nào đúng hơn", ma,
                     ngay=ngay("trai_chieu", _hoa(_thg(gon)), len(ra))))
    return ra


def _vi(d, c, nghia) -> tuple:
    """(lời, đã phủ): «lý do; sách nói gặp vậy thì …». Chưa phủ: giữ lời cũ của câu."""
    ly = d.v.vi(c) if d.v.vi else None
    if ly is None:
        return f"sách ghi: {_thuong(nghia)}", False
    return f"{ly}. Sách nói gặp vậy: {_thuong(nghia)}", True


def _nghia(c, dao, tho=None):
    """tho: nghĩa thô thay cho nghĩa ở bảng nhãn, trả về không qua _nhe (phần nhìn thấy ngay có cách đổi chữ riêng)."""
    from .loi_luan import _kh, _nh
    s, tc = tho or _nh(c)[3], _nh(c)[0]
    if _kh(c) in dao:
        s += "; bạn ở bên kia nên điều này " + ("bất lợi" if tc == "cat" else "có lợi") + " cho bạn"
    return s if tho else _nhe(s)


def _nghia_ngay(ds, dao, n=2) -> str:
    """Nghĩa câu cho phần nhìn thấy ngay (như _ds_nghia, lời thường)."""
    from .loi_luan import _kh, _nh

    def mot(c):
        if _kh(c) not in NGHIA_THUONG:
            return _thuong(_nghia(c, dao, _nh(c)[3]))
        return _thuong(_nghia(c, dao, NGHIA_THUONG[_kh(c)]))
    return _thg("; ".join(list(dict.fromkeys(mot(c) for c in ds))[:n]))


def _ds_nghia(ds, dao, n=2):
    return "; ".join(list(dict.fromkeys(_thuong(_nghia(c, dao)) for c in ds))[:n])


def _ve_chua_ro(d, doi) -> list:
    """Sách không kết luận: nói rõ thuộc lý do nào — sách chỉ mô tả / nói hai chiều / không có câu / máy còn thiếu một điều."""
    from .loi_luan import _nh
    khong = "Sách không trả lời được việc này lúc này"
    if d.trai:
        ds = [c for c in d.trung if c not in d.trung_ghi]
        s = f"{khong}: {_thuong(d.trai[0].split(' (hai câu')[0])}"
        return [ve("tra_loi", s + _dan(c.ma for c in ds), [c.ma for c in ds] + ["LL-KA-04"], ngay=ngay("ket_qua", _thg(s)))]
    if d.trung_ghi:
        ra = [ve("tra_loi", f"Sách chỉ mô tả, không nói tốt hay xấu: {_ds_nghia(d.trung_ghi, ())}{_dan(c.ma for c in d.trung_ghi[:2])}",
                 [c.ma for c in d.trung_ghi[:2]] + ["LL-KA-00"],
                 ngay=ngay("ket_qua", f"Sách chỉ mô tả, không nói tốt hay xấu: {_nghia_ngay(d.trung_ghi, ())}"))]
        for c in d.trung_ghi[:TOI_DA_VI_SAO]:
            loi, phu = _vi(d, c, _nghia(c, ()))
            if phu:
                ra.append(ve("vi_sao", _hoa(loi) + _dan([c.ma]), [c.ma]))
        return ra
    if d.ung_ky:
        return [ve("tra_loi", f"Sách chỉ nói nơi, lúc hoặc số, không nói tốt hay xấu: "
                              f"{_thuong(_nhe(d.loi_ung_ky))}{_dan(c.ma for c in d.ung_ky)}", [c.ma for c in d.ung_ky],
                   ngay=ngay("ket_qua", f"Sách chỉ nói nơi, lúc hoặc số, không nói tốt hay xấu: {_thg(_thuong(d.loi_ung_ky))}"))]
    if d.da_phuong and d.gy and d.gy["phuong_sach"]:
        return [ve("tra_loi", "Sách chỉ hướng, không nói tốt hay xấu; hướng ghi ở dưới", [e["ma"] for e in d.gy["phuong_sach"]],
                   ngay=ngay("ket_qua", "Sách chỉ hướng, không nói tốt hay xấu"))]
    if doi:
        return [ve("tra_loi", f"{khong}: còn thiếu một điều bạn cho biết được, xem ở dưới", ["LL-KA-02b"],
                   ngay=ngay("ket_qua", f"{khong}, vì còn thiếu một điều bạn cho biết được"))]
    if d.cap:
        a, b, _ = d.cap
        return [ve("tra_loi", f"{khong}: sách không có câu cho trường hợp {d.v.ten_vai(a)} và {d.v.ten_vai(b)} ở cùng một ô",
                   ["LL-KA-01"], ngay=ngay("ket_qua", f"{khong}, vì sách không có câu nào cho trường hợp này"))]
    if d.may_chua:
        ten = _ds_nghia(d.may_chua, (), 1)
        them = f" và {len(d.may_chua) - 1} câu nữa" if len(d.may_chua) > 1 else ""
        return [ve("tra_loi", f"{khong}: máy chưa xét được điều kiện của câu «{ten}»{them}{_dan(c.ma for c in d.may_chua[:1])}",
                   [d.may_chua[0].ma, "LL-KA-02c"],
                   ngay=ngay("ket_qua", f"{khong}, vì máy chưa xét được hết điều kiện sách nêu"))]
    cc = [c for c in d.chua_chac if _nh(c)[0] in ("cat", "hung", "hon_hop")]
    if cc:
        return [ve("tra_loi", f"{khong}: có câu ứng với bàn nhưng cách hiểu câu ấy còn chưa chắc{_dan(c.ma for c in cc)}",
                   [c.ma for c in cc] + ["LL-KA-02d"],
                   ngay=ngay("ket_qua", f"{khong}, vì cách hiểu câu sách ứng với lúc này còn chưa chắc"))]
    return [ve("tra_loi", f"{khong}: sách không có câu nào cho trường hợp này", ["LL-KA-02"],
               ngay=ngay("ket_qua", f"{khong}, vì sách không có câu nào cho trường hợp này"))]


def _tra_loi_co_huong(d, hd) -> tuple:
    """Phần «đi lúc này không lợi» ở câu đầu: chỉ khi chính người hỏi đang ở thế xấu và việc là việc tự quyết hoãn được (HANH_DONG;
    kỳ thi, đi công cán… thì không). → (lời | '', mã)."""
    if not hd or not d.gy or not d.gy.get("ban_than"):
        return "", []
    return f"{hd} lúc này không lợi", ["DT-CH-06"]


def _ve_phuong(d) -> list:
    """Phương bàn tự chỉ (tìm người, tìm vật, lánh nạn…). Câu suy luận LL-HG-02 mang mã sách ở `nguon.dan`."""
    from .goi_y_huong import tom_tat_phuong
    from .nguon_quy_tac import NGUON_QUY_TAC
    ds = d.gy["phuong_sach"] if d.gy and d.gy["che_do"] == "phuong_sach" else []
    if not ds:
        return []
    ma = [m for e in ds for m in (e["ma"], e["nguon"].get("dan")) if m == e["ma"] or m in NGUON_QUY_TAC]
    phuong = '; '.join(tom_tat_phuong(ds))
    return [ve("nen_lam", f"Theo sách, {phuong}{_dan(ma)}. Hướng tính từ chỗ bạn đứng", ma,
               ngay=ngay("nen_lam", f"{_hoa(_thg(phuong))}, tính từ chỗ bạn đứng"),
               huong={"chi": sorted({e["cung"] for e in ds})})]


def ghep(d: DauVao) -> tuple:
    """(tra_loi, nhin_ngay) từ kết quả của lõi. d: v (VaoLoiLuan), ta, vai_ta, gy, huong_chon, nghieng, bac, nhom, dao, trung, trung_ghi, trai,
    ung_ky, loi_ung_ky, da_phuong, chua_chac, may_chua, con_cho, cb, gc, cap."""
    from .loi_luan import _kh
    v, muc, ng = d.v, d.v.muc, d.nghieng
    t, x, hh = (d.nhom[k][d.bac] for k in ("cat", "hung", "hon_hop"))
    hd, h = HANH_DONG.get(muc), Huong(d.gy, muc)
    doi = o_nhap_doi_ket_luan(v, d.ta, d.vai_ta, ng, d.huong_chon, bool(d.gy and d.gy["che_do"] == "sach"))
    di, ma_di = _tra_loi_co_huong(d, hd)
    phu = " (chỉ theo câu sách phụ)" if d.bac == "phu" else ""
    ra, tom, cap, da_noi_hoan = [], "", _cap_nguoc(d), False

    # a. trả lời thẳng
    if ng == "chua_ro":
        ra += _ve_chua_ro(d, doi)
        if di:
            ra.append(ve("nen_lam", f"{_hoa(di)} nếu hoãn được, vì ô của chính bạn {_the_ban_than(d.gy['ban_than'])}{_dan(ma_di)}", ma_di,
                         ngay=ngay("nen_lam", f"{_hoa(di)}; hoãn được thì hoãn")))
    elif ng == "lan" and t and x:
        dem = f"sách có {SO_CHU.get(len(t), str(len(t))).lower()} câu thuận, {SO_CHU.get(len(x), str(len(x))).lower()} câu nghịch{phu}"
        # hai ý nối rõ trong câu đầu (đọc thử 23/12/2026: người đọc tưởng chưa kết luận được thì vẫn đi được)
        dau = (f"{_hoa(di)}, nên hoãn nếu được. Còn {CON_TREO.get(muc, 'việc có thành')} hay không thì sách chưa kết luận được" if di else
               "Việc bạn hỏi thì lúc này chưa kết luận được")
        da_noi_hoan = bool(di)
        ra.append(ve("tra_loi", f"{dau}: {dem.removeprefix('sách ') if di else dem}", ma_di + (["LL-KN-01"] if di else []) + ["LL-NG-01"],
                     ngay=ngay("ket_qua", dau)))
        tom = f"chưa nên {hd or 'đi'} lúc này" if di else ""
    else:
        ds = t if ng == "tot" else x if ng == "xau" else hh
        gon = LOI_GON.get(_kh(ds[0])) if len({_nghia(c, d.dao) for c in ds}) == 1 else None
        dau = {"tot": "Nghiêng về thuận", "xau": "Nghiêng về không thuận", "lan": "Có cả mặt được lẫn mặt chưa được"}[ng]
        loi = gon or f"{dau}: {_ds_nghia(ds, d.dao)}"
        thay, thuong = loi, _thg(gon) if gon else f"{dau}: {_nghia_ngay(ds, d.dao)}"
        can = [c.ma for c in ds[:2]] + ["LL-NG-01"]
        tom = dau.lower()
        if hd and (ng == "xau" or di):
            loi += f"{phu}; {'nhưng ' if ng == 'tot' else ''}chưa nên {hd}{'' if 'lúc này' in loi else ' lúc này'}"
            tom, can = f"chưa nên {hd} lúc này", can + ["LL-KN-01"] + (ma_di if ng != "xau" else [])
        else:
            loi += phu
            if di:
                loi, can = f"{loi}; nhưng {di}", can + ma_di
        ra.append(ve("tra_loi", loi, can, ngay=ngay("ket_qua", loi.replace(thay, thuong, 1).replace("câu sách phụ", "lời phụ của sách"))))

    chinh = "Lời khuyên chính" if tom.startswith("chưa nên") else "Kết quả chính"

    # trái chiều theo hướng: kết luận xấu mà cách xét theo hướng của chính việc có hướng không xấu
    trai_huong = [p for p in (h.nen or h.do) if h.ma([p], True)] if ng == "xau" and h.gy and h.gy["che_do"] == "sach" else []
    mc = muc_chac(ng, d.bac, d.nhom, any(e for *_, e in d.cb), d.con_cho, trai_huong)
    if mc:
        ly = "thap_phu" if mc == "thap" and not (t and x) else "vua_hai_ve" if mc == "vua" and ng == "lan" else mc
        ra.append(ve("muc_chac", f"Lời sách rõ ở mức {MUC_CHAC[ly]}", ["LL-MC-01"],
                     ngay=ngay("ket_qua", f"Lời sách rõ ở mức {MUC_NGAY[ly]}; đây không phải khả năng việc xảy ra")))

    # b, c. vì sao / hai câu ngược nhau
    if ng == "lan" and t and x:
        for phan, ds in (("cau_thuan", t), ("cau_nghich", x)):
            for c in ds[:TOI_DA_VI_SAO]:
                ra.append(ve(phan, _hoa(_vi(d, c, _nghia(c, d.dao))[0]) + _dan([c.ma]), [c.ma]))
        ra.append(ve("trai_chieu", "Hai loại dấu hiệu này ngược nhau; sách không nói bên nào đúng hơn" +
                     (f", nên lời khuyên chính vẫn là câu đầu: {tom}" if tom else ""), [t[0].ma, x[0].ma],
                     ngay=ngay("trai_chieu", "Sách có cả lời thuận lẫn lời nghịch cho việc này, không nói lời nào đúng hơn")))
    elif ng != "chua_ro":
        da = set()
        for c in (t if ng == "tot" else x if ng == "xau" else hh):
            loi, _ = _vi(d, c, _nghia(c, d.dao))
            if loi not in da and len(da) < TOI_DA_VI_SAO:
                da.add(loi)
                ra.append(ve("vi_sao", _hoa(loi) + _dan([c.ma]), [c.ma]))
        nguoc = [c for k in ("cat", "hung", "hon_hop") for md in ("chinh", "phu") for c in d.nhom[k][md]
                 if (k, md) != ({"tot": "cat", "xau": "hung", "lan": "hon_hop"}[ng], d.bac) and k != {"tot": "cat", "xau": "hung"}.get(ng)]
        trong_cap = {m for e in cap for m in e["can_cu"]}
        nguoc = [c for c in nguoc if c.ma not in trong_cap]
        if nguoc:
            ma = [c.ma for c in nguoc[:2]]
            ra.append(ve("trai_chieu", f"Cũng có dấu hiệu khác chiều: {_ds_nghia(nguoc, d.dao)}{_dan(ma)}. Câu đầu vẫn là lời "
                                       f"khuyên chính: {tom}", ma,
                         ngay=ngay("trai_chieu", f"Sách cũng có lời khác chiều: {_nghia_ngay(nguoc, d.dao)}. {chinh} vẫn là: {tom}")))
    ra += cap
    if trai_huong:
        ma = h.ma(trai_huong, True)
        # mỗi hướng có câu riêng: gom theo hướng, không trộn câu của hướng này sang hướng kia
        theo = {}
        for p in trai_huong:
            theo.setdefault("; ".join(_thuong(_nghia_ma(m)[3]) for m in h.ma([p], True) if _nghia_ma(m)), []).append(p)
        nghia = next(iter(theo))
        mot_chieu = len(theo) == 1 and all(_nghia_ma(m)[0] != "hung" for m in ma if _nghia_ma(m))
        duy = " là hướng duy nhất không phải tránh" if len(trai_huong) == 1 and len(h.tranh) == 7 else ""
        ra.append(ve("trai_chieu", "Sách còn cách xét theo hướng đi: " + (f"{_ten_huong(trai_huong)}{duy}, {nghia}" if duy else "; ".join(
                                       f"{_ten_huong(ps)}: {s}" for s, ps in theo.items())) +
                                   f"{_dan(ma)}. Sách không nói cách nào hơn; câu đầu vẫn là lời khuyên chính: {tom}", ma,
                     ngay=ngay("trai_chieu", "Một cách xét khác trong sách: " + (
                                   f"nơi đến ở hướng {_ten_huong(trai_huong)} thì {_thg(nghia)}" if mot_chieu else
                                   f"nơi đến ở hướng {_ten_huong(trai_huong)} có lời thuận kèm điều kém" if len(trai_huong) == 1 else
                                   "xét theo nơi đến thì mỗi hướng một lời, xem bảng hướng") +
                               f"; sách không nói cách nào hơn. {chinh} vẫn là: {tom}"),
                     huong={"nen": [p for p in trai_huong if p in h.nen], "do": [p for p in trai_huong if p in h.do], "tranh": []}))

    # d. nên làm: hướng dùng được, thời điểm, điều cần tránh
    ra += _ve_phuong(d)
    if d.gy and d.gy.get("ban_than") and not (di and ng == "chua_ro"):
        ma_bt = ["DT-CH-06"]
        tr = (f"; xấu nhất là nơi đến ở hướng {_ten_huong(h.tranh)} ({CAU_GOC_HUONG}), nhưng đổi hướng cũng không thành thuận"
              if h.tranh and not h.nen else "")
        ma = ma_bt + (h.ma(h.tranh) if tr else [])
        mo_bt = "Ô" if da_noi_hoan else f"{'Hoãn được thì hoãn' if di else 'Nếu phải đi xa thì nên cẩn thận'}, vì ô"   # câu đầu đã khuyên hoãn thì không lặp
        ra.append(ve("nen_lam", f"{mo_bt} của chính bạn "
                                f"{_the_ban_than(d.gy['ban_than'])}: sách nói gặp vậy thì đi hướng nào cũng kém lợi{tr}{_dan(ma)}", ma,
                     ngay=ngay("nen_lam", ("Đi" if da_noi_hoan else "Hoãn được thì hoãn. Đi" if di else "Nếu phải đi xa thì nên cẩn thận: đi") +
                               " hướng nào cũng kém lợi" + (tr.replace("xấu nhất là", "kém nhất là") if len(h.tranh) <= 2 else
                                                            ", đổi hướng cũng không thành thuận")),
                     **({"huong": {"nen": [], "do": [], "tranh": h.tranh}} if tr else {})))
    ch = loi_huong(h, ng, hd) if not (d.gy and d.gy.get("ban_than") and not h.nen) else None
    co = [y["ma"] for _, y, _ in d.cb if y["ma"] in TOAN_BAN]
    if len(co) == 1 and ng != "xau" and not di and (hd or h.gy):   # lời khuyên chỉ cho việc người hỏi tự ra tay
        ra.append(ve("nen_lam", _hoa(TOAN_BAN[co[0]][0]) + _dan(co), co, ngay=ngay("nen_lam", TOAN_BAN[co[0]][2])))
    if ch:
        ra.append(ch)
    if d.gc:
        ma = [m for m, _, _ in d.gc]
        ra.append(ve("nen_lam", "Sách có nói cách hóa giải: " + "; ".join(dict.fromkeys(s for _, s, _ in d.gc)) + _dan(ma), ma,
                     ngay=ngay("nen_lam", _thg("Sách có nói cách hóa giải: " + "; ".join(dict.fromkeys(s for _, s, _ in d.gc))), 8)))
    mo, luu = v.luu_y
    if luu:
        ma = [c.ma for c in luu]
        ra.append(ve("nen_lam", f"{mo}: {_ds_nghia(luu, ())}{_dan(ma)}", ma, ngay=ngay("nen_lam", f"{mo}: {_nghia_ngay(luu, ())}", 7)))
    if muc == "DT-GY":
        ra.append(ve("nen_lam", f"Nếu người ấy đang giữ chức: xem thêm mục «Ra mắt người quyền quý», sách xét riêng{_dan(['DT-YG-01'])}",
                     ["DT-YG-01"], ngay=ngay("nen_lam", "Nếu người ấy đang giữ chức, sách xét riêng ở mục «Ra mắt người quyền quý»", 9)))

    # e. ô nhập đổi được kết luận
    for k in doi:
        s = f"Cho biết thêm {XIN.get(k) or v.nien_ten} thì kết luận có thể đổi"
        ra.append(ve("doi_ket_luan", s, ["LL-KA-02b"], khoa=k, ngay=ngay("doi_ket_luan", s)))

    # chi tiết: nhanh / chậm trái nhau gộp một câu; các dấu hiệu cả bàn còn lại
    if len(co) > 1:
        ra.append(ve("chi_tiet", "Nhanh hay chậm thì chưa rõ: " + "; ".join(f"một dấu hiệu nói {TOAN_BAN[m][1]}" for m in co) + _dan(co), co))
    elif co and not any(e["phan"] == "nen_lam" and co[0] in e["can_cu"] for e in ra):
        ra.append(ve("chi_tiet", f"Về nhanh, chậm: {TOAN_BAN[co[0]][1]}{_dan(co)}", co))
    if d.ung_ky and ng != "chua_ro":
        ma = [c.ma for c in d.ung_ky]
        ra.append(ve("chi_tiet", f"Sách chỉ thêm: {_nhe(d.loi_ung_ky)}{_dan(ma)}", ma))
    for loi, y, _ in d.cb:
        if y["ma"] not in TOAN_BAN:
            sach = re.sub(r"\s*\(tên sách: (?:[^()]|\([^()]*\))*\)", "", loi).rstrip(".")
            ra.append(ve("chi_tiet", sach + _dan([y["ma"]]), [y["ma"]]))

    loi, ma = giai_nghia([e["loi"] for e in ra], v.he, muc)
    for e, s, m in zip(ra, loi, ma):
        e["loi"] = s
        e["can_cu"] += [x for x in m if x not in e["can_cu"]]
        e["trang"] = trang_ds(e["can_cu"])
    for e in ra:
        e["can_cu"] = [viet(m) for m in e["can_cu"]]
    return ra, _nhin_ngay(ra)


def _nhin_ngay(tl: list) -> list:
    """Gom các dòng nhìn thấy ngay theo thứ tự Kết quả, Nên làm, Điều trái chiều; quá TOI_DA_CHU thì bỏ bớt dòng phụ (còn ở phần bấm mở)."""
    ds = [(e, n) for e in tl if (n := e.pop("ngay", None))]

    def lap(ds):
        return [ve(p, s, e["can_cu"], **{k: e[k] for k in ("huong", "khoa") if k in e and (k == "khoa" or MAU_HUONG.search(s))}) for ph in PHAN_NGAY for e, (p, s, _) in ds if p == ph]
    while so_chu(lap(ds)) > TOI_DA_CHU and (bot := max(n[2] for _, n in ds)):
        ds.remove(next(x for x in reversed(ds) if x[1][2] == bot))
    if so_chu(lap(ds)) > TOI_DA_CHU:   # vẫn dài: bỏ phần nhắc lại câu đầu (câu ấy đứng ngay trên)
        ds = [(e, (p, re.sub(r"\. (?:Lời khuyên|Kết quả) chính vẫn là: .*$", "", s), b)) for e, (p, s, b) in ds]
    return lap(ds)


def so_chu(nn: list) -> int:
    """Số chữ (tiếng) người đọc thấy ngay, kể cả nhãn Kết quả, Nên làm, Điều trái chiều."""
    return sum(len(s.split()) for s in [e["loi"] for e in nn] + [NHAN_NGAY[p] for p in {e["phan"] for e in nn} if p in NHAN_NGAY])


def _the_ban_than(bt: str) -> str:
    """goi_y_huong.ban_than («trống, chưa có lực», «bị giam (vào mộ)», «bị tổn hại (bị hình)») → từ của từ điển."""
    return _noi([w for k, w in (("trống", "{trong}"), ("bị giam", "{vui}"), ("bị tổn hại", "{hinh}")) if k in bt])


# ---------------------------------------------------------------- kiểm (test và quét dùng chung)

TRANG_TRONG_LOI = re.compile(r"(?:tr\. |trang )(\d+(?:–\d+)?(?:, \d+(?:–\d+)?)*)")
CAM = re.compile(r"giờ khác|chắc chắn|\{[a-z_]+\}|" + HAN.pattern)


def _so_trang(s: str) -> list:
    return [n for nhom in TRANG_TRONG_LOI.findall(s) for n in nhom.split(", ")]


def kiem_tra_loi(ll: dict, gy: dict | None, muc: str, goc: list | None = None) -> list:
    """Mọi lỗi của khối tra_loi (thiết kế mục 5). goc: khối sinh lại từ cùng đầu vào (so đúng chữ). Rỗng = đạt."""
    from .loi_luan import MAU
    from .nguon_quy_tac import NGUON_QUY_TAC
    tl, loi = ll.get("tra_loi"), []
    if not isinstance(tl, list) or not tl or tl[0].get("phan") != "tra_loi":
        return ["tra_loi rỗng hoặc không mở đầu bằng câu trả lời"]
    if goc is not None and tl != goc:
        khac = next((a.get("loi", "") for a, b in zip(tl, goc) if a != b), f"số vế {len(tl)} ≠ {len(goc)}")
        loi.append(f"lời không trùng lời sinh lại từ mã: {khac[:80]}")
    phan = [e.get("phan") for e in tl]
    for e in tl:
        s, cc = e.get("loi", ""), e.get("can_cu")
        if e.get("phan") not in PHAN:
            loi.append(f"phan lạ: {e.get('phan')!r}")
        if not cc:
            loi.append(f"vế không có mã căn cứ: {s[:70]}")
            continue
        if la := [m for m in cc if m not in MAU and ma_goc(m) not in NGUON_QUY_TAC or co_han(m)]:
            loi.append(f"mã không có trong bảng quy tắc, hoặc còn chữ Hán: {la}")
        if e.get("trang") != trang_ds(cc):
            loi.append(f"trang không khớp mã {cc}: {e.get('trang')}")
        co = {n for t in trang_ds(cc) for n in _so_trang(t)}
        if sai := [n for n in _so_trang(s) if n not in co]:
            loi.append(f"trang {sai} trong lời không phải trang của mã {cc}: {s[:70]}")
        if m := CAM.search(s):
            loi.append(f"cụm cấm {m.group(0)!r}: {s[:70]}")
        if "huong" in e or (e["phan"] in ("nen_lam", "trai_chieu") and MAU_HUONG.search(s)):
            loi += _kiem_huong(e, gy)
    ng = ll.get("nghieng")
    hai = "cau_thuan" in phan and "cau_nghich" in phan
    if ng in ("tot", "xau") and "vi_sao" not in phan or ng == "lan" and not (hai or "vi_sao" in phan):
        loi.append("có kết luận mà không có «Vì sao»")
    if ("cau_thuan" in phan) != ("cau_nghich" in phan) or hai and "trai_chieu" not in phan:
        loi.append("hai câu trái nhau mà không có lời gộp")
    if (ng != "chua_ro") != ("muc_chac" in phan):
        loi.append("mức chắc phải có đúng khi có kết luận")
    return loi + kiem_giai_nghia([e.get("loi", "") for e in tl], muc) + kiem_nhin_ngay(ll, gy)


THEM_Y = re.compile(r"làm lý do đi|không cho mốc|giờ khác|chắc chắn|\{[a-z_]+\}|" + HAN.pattern, re.I)   # hai câu đầu: Thủy Còi bác vì là ý thêm


def kiem_nhin_ngay(ll: dict, gy: dict | None, goc: list | None = None) -> list:
    """Mọi lỗi của phần nhìn thấy ngay so với khối tra_loi. Rỗng = đạt."""
    nn, tl, loi = ll.get("nhin_ngay"), ll.get("tra_loi") or [], []
    if not isinstance(nn, list) or not nn or nn[0].get("phan") != "ket_qua":
        return ["nhin_ngay rỗng hoặc không mở đầu bằng kết quả"]
    if goc is not None and nn != goc:
        loi.append("phần nhìn thấy ngay không trùng lời sinh lại từ mã")
    ve_goc = [set(e["can_cu"]) for e in tl]
    for e in nn:
        s, cc = e.get("loi", ""), e.get("can_cu")
        if e.get("phan") not in PHAN_NGAY:
            loi.append(f"nhìn ngay: phần lạ {e.get('phan')!r}")
        if not cc or set(cc) not in ve_goc:
            loi.append(f"nhìn ngay: dòng không có mã, hoặc mã không của vế nào ở phần bấm mở: {s[:70]}")
        elif e.get("trang") != trang_ds(cc):
            loi.append(f"nhìn ngay: trang không khớp mã: {s[:70]}")
        if m := CHUYEN_MON.search(s):
            loi.append(f"nhìn ngay: chữ chuyên môn {m.group(0)!r}: {s[:90]}")
        if m := THEM_Y.search(s):
            loi.append(f"nhìn ngay: cụm cấm {m.group(0)!r}: {s[:70]}")
        if "huong" in e or e["phan"] == "nen_lam" and MAU_HUONG.search(s):
            loi += ["nhìn ngay: " + x for x in _kiem_huong(e, gy)]
    if ll.get("nghieng") != "chua_ro" and not any("Lời sách rõ ở mức" in e["loi"] for e in nn if e["phan"] == "ket_qua"):
        loi.append("nhìn ngay: có kết luận mà không nói lời sách rõ ở mức nào")
    if any(e["phan"] == "trai_chieu" for e in tl) and not any(e["phan"] == "trai_chieu" for e in nn):
        loi.append("nhìn ngay: giấu điều trái chiều")
    if (n := so_chu(nn)) > TOI_DA_CHU:
        loi.append(f"nhìn ngay: {n} chữ, quá {TOI_DA_CHU}")
    return loi


def _kiem_huong(e: dict, gy: dict | None) -> list:
    h = e.get("huong")
    if not h or not gy:
        return [f"vế nêu hướng mà không có bảng hướng: {e['loi'][:70]}"]
    if "chi" in h:   # phương bàn tự chỉ
        co = {x["cung"] for x in gy["phuong_sach"]}
        dung = set(h["chi"]) == co and {HUONG_NGAN[p] for p in co if p != 5} <= set(MAU_HUONG.findall(e["loi"]))
        return [] if dung else [f"phương trong lời khác bảng phương: {e['loi'][:70]}"]
    xep = {x["cung"]: x["xep"] for x in gy["huong"]}
    ten = {HUONG_NGAN[p] for ds in h.values() for p in ds}
    dung = all(xep.get(p) == "nen" for p in h["nen"]) and all(xep.get(p) == "tranh" for p in h["tranh"]) and all(
        xep.get(p) == "trung" for p in h["do"])
    co = set(MAU_HUONG.findall(e["loi"]))
    ra = [] if dung else [f"hướng không khớp bảng hướng: {h}"]
    if not co <= ten or not {HUONG_NGAN[p] for p in h["nen"] + h["do"]} <= co:
        ra.append(f"hướng trong lời {sorted(co)} khác bảng hướng {sorted(ten)}: {e['loi'][:70]}")
    return ra

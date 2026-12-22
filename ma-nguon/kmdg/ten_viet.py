# -*- coding: utf-8 -*-
"""Việt hóa đầu ra JSON (anh Dũng chọn 07/12/2026: trường anh em `<khóa>_viet`, giữ nguyên trường cũ).

Hai lớp, một nguồn:
- Lớp 1 — ký hiệu cố định (bảng dưới, viết tay): 9 sao, 9 môn, thần hai hệ, can, chi, 60 can chi, cung quái, ngũ hành,
  24 tiết khí (lấy từ `co_so.TIET_KHI`), độn, tam nguyên. Tên Hán Việt quen dùng (cách gọi trong bản dịch máy các sách
  của dự án, vd CQ.dich.md: Thiên Bồng, Hưu môn, Trực Phù, Câu Trần, Huyền Vũ…).
- Lớp 2 — khúc chữ Hán khác (câu sách, tên cách cục, vai, thuật ngữ): bảng `viet_bang.BANG` sinh bằng
  `cong_cu/viet_hoa.py` từ lô dịch (dịch máy, chưa hiệu đính).

`viet(chuoi)` thay mọi khúc Hán trong chuỗi; khúc không có trong bảng thì GIỮ NGUYÊN chữ Hán (không đoán) — test quét
ma trận ca bắt chỗ đó. `them_viet(obj)` thêm `<khóa>_viet` cạnh mỗi trường chuỗi (hoặc danh sách chuỗi) có chữ Hán.
Chỉ dùng cho hiển thị; không ảnh hưởng tính toán.
"""
import re
from functools import lru_cache

from .co_so import CAN, CHI, TIET_KHI

NHAN_DICH = "dịch máy, chưa hiệu đính"
# Cách viết sai đã gặp → cách viết của dự án (kiểm độc lập 07/12/2026: 比和 dự án viết "tỷ hòa", 177 chỗ). Bước nhập bảng
# (cong_cu/viet_hoa.py nhap) thay; test_viet_hoa chặn bảng còn cách viết sai.
CHINH_TA = {"tỵ hòa": "tỷ hòa", "Tỵ hòa": "Tỷ hòa", "tị hòa": "tỷ hòa", "Tị hòa": "Tỷ hòa"}

CAN_VIET = dict(zip(CAN, ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")))
CHI_VIET = dict(zip(CHI, ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")))
SAO_VIET = {"蓬": "Thiên Bồng", "芮": "Thiên Nhuế", "冲": "Thiên Xung", "辅": "Thiên Phụ", "禽": "Thiên Cầm",
            "心": "Thiên Tâm", "柱": "Thiên Trụ", "任": "Thiên Nhậm", "英": "Thiên Anh"}
MON_VIET = {"休": "Hưu môn", "死": "Tử môn", "伤": "Thương môn", "杜": "Đỗ môn", "中": "Trung môn", "开": "Khai môn",
            "惊": "Kinh môn", "生": "Sinh môn", "景": "Cảnh môn"}
# Thần: Phi Bàn cửu thần (dương 勾 朱, âm 白 元) và Dương Bàn bát thần (白 玄); 元 = 玄 (co_so.CUU_THAN).
THAN_VIET = {"符": "Trực Phù", "蛇": "Đằng Xà", "阴": "Thái Âm", "合": "Lục Hợp", "勾": "Câu Trần", "白": "Bạch Hổ",
             "常": "Thái Thường", "朱": "Chu Tước", "元": "Huyền Vũ", "玄": "Huyền Vũ", "地": "Cửu Địa", "天": "Cửu Thiên"}
CUNG_VIET = {"坎": "Khảm", "坤": "Khôn", "震": "Chấn", "巽": "Tốn", "五": "Trung cung", "中": "Trung cung", "乾": "Càn",
             "兑": "Đoài", "艮": "Cấn", "离": "Ly"}
HANH_VIET = {"木": "Mộc", "火": "Hỏa", "土": "Thổ", "金": "Kim", "水": "Thủy"}
TIET_VIET = {h: " ".join(w.capitalize() for w in v.split()) for h, v in TIET_KHI}  # 立冬 → Lập Đông
DON_VIET = {"阳": "Dương độn", "阴": "Âm độn"}
NGUYEN_VIET = {"上": "Thượng nguyên", "中": "Trung nguyên", "下": "Hạ nguyên"}
CAN_CHI_VIET = {c + z: CAN_VIET[c] + " " + CHI_VIET[z] for i in range(60) for c, z in [(CAN[i % 10], CHI[i % 12])]}

# Từ cố định hay gặp trong chuỗi máy ghép (lớp 1, ưu tiên hơn bảng lô khi trùng khóa).
TU_CO_DINH = {
    **{"天" + h: v for h, v in SAO_VIET.items()},  # 天蓬 → Thiên Bồng
    **{h + "门": v for h, v in MON_VIET.items()},  # 休门 → Hưu môn
    "值符": "Trực Phù", "值使": "Trực Sử", "螣蛇": "Đằng Xà", "腾蛇": "Đằng Xà", "太阴": "Thái Âm", "六合": "Lục Hợp",
    "勾陈": "Câu Trần", "白虎": "Bạch Hổ", "太常": "Thái Thường", "朱雀": "Chu Tước", "玄武": "Huyền Vũ", "元武": "Huyền Vũ",
    "九地": "Cửu Địa", "九天": "Cửu Thiên",
    "日干": "can ngày", "时干": "can giờ", "月干": "can tháng", "年干": "can năm", "年命": "năm mệnh",
    "日支": "chi ngày", "时支": "chi giờ", "天乙": "Thiên Ất", "太乙": "Thái Ất", "地乙": "Địa Ất",
    "天盘": "thiên bàn", "地盘": "địa bàn", "比和": "tỷ hòa", "空亡": "Không vong", "入墓": "nhập mộ",
    "伏吟": "Phục ngâm", "反吟": "Phản ngâm", "返吟": "Phản ngâm",
}

HAN = re.compile(r"[㐀-鿿]")
# Khúc Hán: chữ Hán và dấu câu Trung liền nhau (bắt đầu và kết thúc bằng chữ Hán hoặc dấu đóng câu).
KHUC = re.compile(r"[㐀-鿿][㐀-鿿，。；：、！？“”…·（）]*[㐀-鿿。！？”]|[㐀-鿿]")
TRICH = re.compile(r"「([^」]*)」")
# Ký hiệu có tiền tố trong chuỗi máy ghép: sao:冲, mon:休, than:白, can:庚, dia_can:辛, chi:子, cung:坎
TIEN_TO = re.compile(r"\b(dia_can|can|sao|mon|than|chi):([㐀-鿿]{1,2})")
VI_TRI = re.compile(r"@(\d+)(?:\(([^()]+)\))?")
_TIEN_TO_BANG = {"sao": ("sao ", SAO_VIET), "mon": ("", MON_VIET), "than": ("thần ", THAN_VIET),
                 "can": ("can ", CAN_VIET), "dia_can": ("can địa bàn ", CAN_VIET), "chi": ("chi ", CHI_VIET)}

# Khóa có giá trị là MỘT ký hiệu theo loại (ô bàn): dịch theo bảng loại, không theo bảng chung (vì 生 / 天 / 阴 / 中 nhiều nghĩa).
KHOA_LOAI = {
    **dict.fromkeys(("sao", "thien_sao", "sao_goc", "truc_phu", "thien_sao_ky", "dia_sao"), SAO_VIET),
    **dict.fromkeys(("mon", "mon_goc", "truc_su", "thien_mon", "dia_mon"), MON_VIET),
    **dict.fromkeys(("thien_than", "dia_than", "than"), THAN_VIET),
    **dict.fromkeys(("ten_cung",), CUNG_VIET),
    **dict.fromkeys(("don",), DON_VIET),
    **dict.fromkeys(("nguyen",), NGUYEN_VIET),
}
# Tên trạng thái L3 (trường `ten` của mục trạng thái): một chữ trùng ký hiệu môn (休, 死) hoặc trùng khúc câu sách (生宫
# = "cung Sinh môn" trong câu) nên dịch theo bảng này, không theo bảng chung (anh Dũng phát hiện 08/12/2026: web hiện
# "can Đinh: Hưu môn" thay cho "can Đinh: hưu"). them_viet nhận ra mục trạng thái qua mã quy tắc L3…; test_viet_hoa chặn.
TEN_TRANG_THAI_VIET = {"旺": "vượng", "相": "tướng", "休": "hưu", "囚": "tù", "死": "tử", "废": "phế",
                       "生宫": "sinh cung"}


def _la_trang_thai_l3(x: dict) -> bool:
    n = x.get("nguon")
    return (x.get("ten") in TEN_TRANG_THAI_VIET and isinstance(n, dict)
            and str(n.get("ma_quy_tac", "")).startswith("L3"))


# Khóa là mã (không dịch): mã quy tắc, khóa câu "L5M-…:nhãn".
KHOA_MA = frozenset(("ma", "ma_quy_tac", "can_cu", "cau", "id", "ghi_chu_ky_thuat",
                     "han", "khoa_tra"))  # hai trường sau: nhãn chữ gốc của khối hướng dẫn (kmdg/huong_dan.py), không dịch


def _bang_lo() -> dict:
    try:
        from .viet_bang import BANG
    except ImportError:  # chưa sinh bảng lô
        BANG = {}
    return BANG


_BANG = None


def bang() -> dict:
    """Bảng khúc Hán → tiếng Việt: bảng lô, rồi lớp 1 đè lên (lớp 1 viết tay là chuẩn tên gọi)."""
    global _BANG
    if _BANG is None:
        b = dict(_bang_lo())
        b.update(TIET_VIET)
        b.update(CAN_CHI_VIET)
        b.update(TU_CO_DINH)
        for x in (CAN_VIET, CHI_VIET, HANH_VIET):
            b.update(x)
        _BANG = b
    return _BANG


def dat_lai_bang(b: dict | None = None) -> None:
    """Cho test: đặt bảng khác (vd bỏ một mục để ca cố ý thiếu phải trượt). None = nạp lại bảng thật."""
    global _BANG
    _BANG = b
    _viet.cache_clear()
    if b is None:
        bang()


def co_han(s) -> bool:
    return isinstance(s, str) and HAN.search(s) is not None


def _khop_dai_nhat(run: str, b: dict) -> str:
    """Chuỗi Hán không dấu câu → ghép theo khớp dài nhất; chữ không có trong bảng giữ nguyên."""
    ra, i, n = [], 0, len(run)
    while i < n:
        for j in range(min(n, i + 16), i, -1):
            if run[i:j] in b:
                ra.append(b[run[i:j]])
                i = j
                break
        else:
            ra.append(run[i])
            i += 1
    return " ".join(ra)


THIEU: set = set()  # khúc chưa có trong bảng mà bản ghép theo vế còn chữ Hán (công cụ viet_hoa.py quet đọc để dịch bù)


def _khuc(k: str, b: dict) -> str:
    if k in b:
        return b[k]
    ra = _khuc_ghep(k, b)
    if HAN.search(ra):
        THIEU.add(k)
    return ra


def _khuc_ghep(k: str, b: dict) -> str:
    # khúc dài chưa có: thử từng vế theo dấu câu, rồi khớp dài nhất trong mỗi vế
    phan = re.split(r"([，。；：、！？“”…·（）])", k)
    ra = []
    for p in phan:
        if not p:
            continue
        if HAN.search(p):
            ra.append(b[p] if p in b else _khop_dai_nhat(p, b))
        else:
            ra.append({"，": ", ", "。": ". ", "；": "; ", "：": ": ", "、": ", ", "！": "! ", "？": "? ",
                       "“": "“", "”": "”", "…": "…", "·": "·", "（": " (", "）": ") "}.get(p, p))
    return "".join(ra).strip()


@lru_cache(maxsize=200_000)
def _viet(s: str) -> str:
    b = bang()
    s = TRICH.sub(lambda m: "“" + _viet(m.group(1)) + "”", s)
    s = TIEN_TO.sub(lambda m: (lambda tien, t: tien + t.get(m.group(2), m.group(2)))(*_TIEN_TO_BANG[m.group(1)])
                    if len(m.group(2)) == 1 else m.group(0), s)
    return KHUC.sub(lambda m: _khuc(m.group(0), b), s)


_NGOAC = re.compile(r" ?\(([^()]*[^\W\d_][^()]*)\)")


def bo_ngoac_lap(s: str) -> str:
    """«Sinh môn (生门)» dịch ra «Sinh môn (Sinh môn)», «Can Mậu (戊)» ra «Can Mậu (Mậu)»: phần trong ngoặc trùng chữ ngay
    trước thì bỏ cả ngoặc (không phân biệt hoa thường, phải trùng trọn từ)."""
    def thay(m):
        truoc, trong = s[:m.start()].casefold(), m.group(1).strip().casefold()
        if truoc.endswith(trong) and not truoc[:-len(trong)][-1:].isalnum():
            return ""
        return m.group(0)
    return _NGOAC.sub(thay, s)


def viet(s: str) -> str:
    """Bản hiển thị, kể cả vị trí máy ghép sau tên đã dịch."""
    s = bo_ngoac_lap(_viet(s)) if co_han(s) else s
    if isinstance(s, str) and "@" in s:
        return VI_TRI.sub(lambda m: f" (cung {m[1]}, {m[2]})" if m[2] else f" (cung {m[1]})", s)
    return s


def viet_truong(khoa: str, s: str) -> str:
    """Như viet() nhưng khóa ô bàn một ký hiệu (sao, mon, thien_than…) dịch theo bảng loại."""
    loai = KHOA_LOAI.get(khoa)
    if loai is not None and s in loai:
        return loai[s]
    return viet(s)


_TEN_TRUONG = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")  # tên trường JSON (khác khóa dữ liệu: số cung, tên vai chữ Hán)


def _thuan_chuoi(v) -> bool:
    """v là chuỗi, hoặc danh sách (lồng) chỉ gồm chuỗi."""
    return isinstance(v, str) or (isinstance(v, list) and all(_thuan_chuoi(e) for e in v))


def _can_dich(v) -> bool:
    if isinstance(v, list):
        return any(_can_dich(e) for e in v)
    return isinstance(v, str) and (co_han(v) or VI_TRI.search(v) is not None)


def _vg(k: str, v):
    return viet_truong(k, v) if isinstance(v, str) else [_vg(k, e) for e in v]


def them_viet(x):
    """Trả bản sao của x có thêm, không đổi trường cũ:
    - `<khóa>_viet` cạnh mỗi trường là chuỗi / danh sách (lồng) chuỗi có chữ Hán hoặc vị trí dạng @4(thiên bàn);
    - `<khóa>_khoa_viet` = {khóa Hán: bản Việt} cạnh mỗi trường là bảng có khóa chữ Hán (vd `vai_chon` {"考生": …}).
    Trường mã (KHOA_MA) không dịch. Gọi lại trên kết quả đã Việt hóa thì không thêm nữa."""
    if isinstance(x, list):
        return [them_viet(v) for v in x]
    if not isinstance(x, dict):
        return x
    ra = {k: v if isinstance(k, str) and k.endswith("_viet") else them_viet(v) for k, v in x.items()}
    for k, v in x.items():
        if not isinstance(k, str) or k.endswith("_viet") or k in KHOA_MA or not _TEN_TRUONG.match(k):
            continue  # khóa dữ liệu (số cung "1"…"9", tên vai chữ Hán…): dịch ở tầng cha, không chèn "1_viet" / "考生_viet"
        if k == "ghi_chu" and isinstance(v, str) and v.startswith("OCR in"):
            # Giữ nguyên bản gốc. Chuỗi rỗng chặn giao diện đọc ngược về ghi_chu khi thiếu bản Việt.
            ra["ghi_chu_ky_thuat"] = v
            ra["ghi_chu_viet"] = ""
        elif (k + "_viet") not in x and _thuan_chuoi(v) and _can_dich(v):
            ra[k + "_viet"] = _vg(k, v)
        elif ((k + "_viet") not in x and isinstance(v, dict) and v and not any(_TEN_TRUONG.match(str(h)) for h in v)
              and all(_thuan_chuoi(e) for e in v.values()) and any(_can_dich(e) for e in v.values())):
            ra[k + "_viet"] = {h: _vg(k, e) for h, e in v.items()}  # bảng theo cung / theo vai → bảng Việt cùng khóa
        if (k + "_khoa_viet") not in x and isinstance(v, dict) and any(co_han(h) for h in v):
            ra[k + "_khoa_viet"] = {h: viet(h) for h in v if co_han(h)}
    if "ten_viet" not in x and _la_trang_thai_l3(x):
        ra["ten_viet"] = TEN_TRANG_THAI_VIET[x["ten"]]  # đè bản dịch theo bảng chung (休 → "Hưu môn")
    return ra


def tu_dien_viet() -> dict:
    """Bảng tên ký hiệu lớp 1 cho giao diện (chú giải, ô chọn): sao, môn, thần, cung, can, chi, ngũ hành, tiết khí, độn,
    nguyên; `nhan` là nhãn phải hiện cạnh bản dịch câu sách."""
    return {"nhan": NHAN_DICH, "sao": SAO_VIET, "mon": MON_VIET, "than": THAN_VIET, "cung": CUNG_VIET,
            "can": CAN_VIET, "chi": CHI_VIET, "hanh": HANH_VIET, "tiet_khi": TIET_VIET, "don": DON_VIET,
            "nguyen": NGUYEN_VIET}

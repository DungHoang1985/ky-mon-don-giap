# -*- coding: utf-8 -*-
"""Quét bất biến độc lập cho hệ Minh Pháp (Phi Bàn, hai phép 鸣法 và 括囊) trên 1.080 bàn (độn 阳/阴 × cục 1–9 × 60 giờ).

Viết riêng, không gọi lại test hay script đo có sẵn. Định nghĩa (địa bàn, sao / môn gốc, nghi tuần thủ, hướng bay, 三乙四宫, ám can
chi, tuần không) được khai lại bằng chữ ở đầu tệp theo MP-LD tr.pdf 5–7 (三乙四宫), 5–6 (ám can, 九星八门飞) và MP-TXL tr.pdf 14–17
(括囊); không lấy từ kmdg để một lỗi bảng bên kmdg không tự che lấp chính nó. Từ dự án chỉ lấy: hàm lập bàn / L3 / L4 / L5, hằng số
tên (CAU, MUC, NGUON_QUY_TAC), TEN_TIET, ThamSo, lớp lỗi ToHopCam.

Các nhóm bất biến (mỗi nhóm là hàm thuần nhận bàn / dữ liệu, trả danh sách lỗi → test có ca cố ý sai):
  1. Bàn: hoán vị 9 can địa / thiên, 9 sao, 9 môn, 9 thần thiên / địa; địa bàn theo cục; sao, môn, can, thần bay đúng hướng;
     三乙四宫 (地乙 天乙 太乙 时干 年命) đúng định nghĩa; ám can chi (L3, và ba lớp ám của 括囊); tuần không.
  2. L5 khung: cung của 时干 / 天乙 / 太乙 / 地乙 / 年命 trong ViTriMP khớp L3.
  3. Bảng quy tắc L3M-, L4M-, L5M-: mã, sách, trang; khóa tra nằm trên đúng trang (hoặc khoảng trang) ghi.
  4. Mọi mã câu máy in ra (và mọi mã câu khai trong CAU) có dòng trong bảng quy tắc.
  5. Câu chết / luôn áp trên toàn bộ bàn: đối chiếu danh sách đã biết (tests/cau_chet_da_biet.py).
  6. Chặn tổ hợp cấm ghép C1–C7 (và cấu hình hợp lệ không bị chặn nhầm).

Chạy: trong ma-nguon, `..\\.venv312\\Scripts\\python.exe cong_cu\\quet_bat_bien_minh_phap.py [--nhanh] [--bao-cao tệp.md]`.
Mã thoát 0 nếu mọi nhóm Đạt, 1 nếu có nhóm Không đạt.
"""
import argparse
import csv
import importlib.util
import re
import sys
import time
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from kmdg.bien_the import ThamSo  # noqa: E402
from kmdg.l2_minh_phap import PHEP, lap_ban_minh_phap  # noqa: E402
from kmdg.l3_minh_phap import trang_thai  # noqa: E402
from kmdg.l4_minh_phap import cach_cuc  # noqa: E402
from kmdg.l5_minh_phap import CAU as CAU_KHUNG  # noqa: E402
from kmdg.l5_minh_phap import luan_doan  # noqa: E402
from kmdg.l5_minh_phap_dung_than import CAU as CAU_MUC  # noqa: E402
from kmdg.l5_minh_phap_dung_than import MUC, luan_doan_muc  # noqa: E402
from kmdg.loi import LoiKmdg, ToHopCam  # noqa: E402

GOC = Path(__file__).resolve().parents[2]
VAN_BAN = GOC / "van-ban-sach"
QUY_TAC = GOC / "quy-tac"
BAO_CAO_MAC_DINH = GOC / "bao-cao" / "luot-5-kiem-lai-minh-phap" / "quet_bat_bien.md"

# ---------------------------------------------------------------------------------------------------------------
# Định nghĩa khai riêng (không lấy từ kmdg)
# ---------------------------------------------------------------------------------------------------------------
CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
LUC_THAP = [CAN[i % 10] + CHI[i % 12] for i in range(60)]
DIA_THU_TU = "戊己庚辛壬癸丁丙乙"          # 六仪 戊己庚辛壬癸 rồi 三奇 丁丙乙 (MP-LD tr.pdf 5–6)
NGHI_TUAN = "戊己庚辛壬癸"                 # nghi ẩn Giáp của tuần Giáp Tý, Tuất, Thân, Ngọ, Thìn, Dần (MP-LD tr.pdf 6 「六甲隐藏六戊下」)
SAO_GOC = {1: "蓬", 2: "芮", 3: "冲", 4: "辅", 5: "禽", 6: "心", 7: "柱", 8: "任", 9: "英"}
MON_GOC = {1: "休", 2: "死", 3: "伤", 4: "杜", 5: "中", 6: "开", 7: "惊", 8: "生", 9: "景"}
CHI_CUNG = {"子": 1, "丑": 8, "寅": 8, "卯": 3, "辰": 4, "巳": 4, "午": 9, "未": 2, "申": 2, "酉": 7, "戌": 6, "亥": 6}
THAN_DAU = "符蛇阴合"                      # bốn thần đầu theo độn, MP-LD tr.pdf 6 「值符螣蛇太阴六合」
THAN_CUOI = {"阳": "勾常朱地天", "阴": "白常元地天"}   # MP-LD tr.pdf 6 (午前 / 午后) và chú: 午月前 = 阳遁
TEN_KHONG = {"地乙": "主空", "天乙": "没首", "太乙": "失中", "时干": "无绪", "年命": "年命空"}   # L3M-TK-04
CAC_VAI = ("地乙", "天乙", "太乙", "时干", "年命")
SACH_CHO_PHEP = {"MP-LD", "MP-TXL", "XY-T", "XY-H", "DT-T", "DT-H", "MP-CB"}
NGUONG_KHOA = 0.85
TAT_CA_BAN = [(d, c, g) for d in "阳阴" for c in range(1, 10) for g in LUC_THAP]
TONG_BAN = len(TAT_CA_BAN)
CHUAN_OCR = str.maketrans({"王": "壬", "已": "巳", "于": "干"})


def buoc(p: int, k: int) -> int:
    """Cung p đi k bước trên vòng 1…9 (Lạc Thư, 9 → 1)."""
    return (p - 1 + k) % 9 + 1


def huong(don: str) -> int:
    return 1 if don == "阳" else -1


def nghi_cua(can_chi: str, lech: int = 0) -> str:
    return NGHI_TUAN[(LUC_THAP.index(can_chi) // 10 + lech) % 6]


def khong_chi(gio: str) -> str:
    x = LUC_THAP.index(gio) // 10 * 10
    return CHI[(x + 10) % 12] + CHI[(x + 11) % 12]


def can_thien_chuan(can_chi: str, v13: str) -> str:
    """Can trên thiên bàn của một can chi giờ / năm sinh: Giáp ẩn dưới nghi tuần thủ (V13 a) hoặc 戊 (V13 b)."""
    if can_chi[0] != "甲":
        return can_chi[0]
    return nghi_cua(can_chi) if v13 == "a" else "戊"


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 1 — bàn
# ---------------------------------------------------------------------------------------------------------------
def dung_ban(don: str, cuc: int, gio: str, phep: str):
    return lap_ban_minh_phap(don, cuc, gio, ThamSo(**PHEP[phep]))


def ke_dinh_nghia(don: str, cuc: int, gio: str, phep: str, v13: str = "a") -> dict:
    """Mọi thứ của bàn suy từ định nghĩa: địa bàn, cung tuần thủ (地乙), cung Trực Sử (太乙), cung can giờ địa bàn (天乙), và các
    ô sao, môn, can, thần mong đợi."""
    c, xun, k = huong(don), LUC_THAP.index(gio) // 10, LUC_THAP.index(gio) % 10
    dia = {buoc(cuc, c * j): DIA_THU_TU[j] for j in range(9)}                 # 戊 ở cung = cục, rồi theo độn
    cung_cua = {v: p for p, v in dia.items()}
    nghi = NGHI_TUAN[xun]
    s = cung_cua[nghi]                                                          # 地乙: cung nghi tuần thủ trên địa bàn
    can_gio = nghi if gio[0] == "甲" else gio[0]
    h = cung_cua[can_gio]                                                       # 天乙: Trực Phù thiên bàn bay tới cung can giờ
    su = buoc(s, c * k)                                                         # 太乙: Trực Sử đi k bước theo độn từ cung tuần thủ
    dh = c if phep == "括囊" else 1                                              # 鸣法: sao, môn luôn thuận; 括囊: 阳顺阴逆
    sao, mon, can_t, than_t, than_d = {}, {}, {}, {}, {}
    for j in range(9):
        sao[buoc(h, dh * j)] = SAO_GOC[buoc(s, j)]
        mon[buoc(su, dh * j)] = MON_GOC[buoc(s, j)]
        can_t[buoc(h, dh * j)] = dia[buoc(s, dh * j)]   # can đi cùng chiều sao: 鸣法 thuận, 括囊 theo độn
        than_t[buoc(h, c * j)] = (THAN_DAU + THAN_CUOI[don])[j]
        than_d[buoc(s, c * j)] = (THAN_DAU + THAN_CUOI[don])[j]
    return {"dia": dia, "s": s, "h": h, "su": su, "sao": sao, "mon": mon, "can_thien": can_t, "than_thien": than_t,
            "than_dia": than_d, "nghi": nghi, "can_gio": can_gio, "k": k, "xun": xun}


def kiem_hoan_vi(ban) -> list:
    """Mỗi can địa / thiên, sao, môn, thần thiên / địa xuất hiện đúng một lần trong 9 cung; đúng một Trực Sử."""
    loi = []
    o = [ban[p] for p in range(1, 10)]
    yeu_to = (("dia_can", sorted(DIA_THU_TU)), ("thien_can", sorted(DIA_THU_TU)),
              ("thien_sao", sorted(SAO_GOC.values())), ("mon", sorted(MON_GOC.values())))
    for ten, mong in yeu_to:
        co = sorted(getattr(x, ten) for x in o)
        if co != mong:
            dem = Counter(co)
            loi.append(f"{ten}: lặp {sorted(x for x, n in dem.items() if n > 1)}, thiếu {sorted(set(mong) - set(co))}")
    for ten in ("thien_than", "dia_than"):
        co = [getattr(x, ten) for x in o]
        if len(set(co)) != 9:
            loi.append(f"{ten}: {len(set(co))} giá trị khác nhau trong 9 cung, mong 9")
    n_su = sum(1 for x in o if x.truc_su)
    if n_su != 1:
        loi.append(f"truc_su: {n_su} cung, mong đúng 1")
    return loi


def kiem_bay(ban, khoa: tuple, phep: str, v13: str = "a") -> list:
    """Địa bàn theo cục; sao, môn, can thiên, thần thiên / địa nằm đúng ô theo hướng bay (鸣法 thuận cả hai độn; 括囊 阳顺阴逆)."""
    don, cuc, gio = khoa
    d = ke_dinh_nghia(don, cuc, gio, phep, v13)
    loi = []
    for ten, bang, truong in (("địa bàn", d["dia"], "dia_can"), ("sao thiên", d["sao"], "thien_sao"),
                              ("môn", d["mon"], "mon"), ("can thiên", d["can_thien"], "thien_can"),
                              ("thần thiên", d["than_thien"], "thien_than"), ("thần địa", d["than_dia"], "dia_than")):
        sai = [(p, getattr(ban[p], truong), bang[p]) for p in range(1, 10) if getattr(ban[p], truong) != bang[p]]
        if sai:
            loi.append(f"{ten}: cung {sai[0][0]} máy {sai[0][1]!r}, định nghĩa {sai[0][2]!r} ({len(sai)} cung lệch)")
    su = [p for p in range(1, 10) if ban[p].truc_su]
    if su != [d["su"]]:
        loi.append(f"Trực Sử ở cung {su}, định nghĩa cung {d['su']}")
    return loi


def kiem_tam_at(tt, ban, khoa: tuple, nien_menh: str | None, v13: str = "a") -> list:
    """三乙四宫 (MP-LD tr.pdf 7): 地乙 = cung Trực Phù địa bàn, 天乙 = cung Trực Phù thiên bàn, 太乙 = cung Trực Sử (môn tuần thủ),
    时干 = cung thiên bàn có can giờ, 年命 = cung thiên bàn có can năm sinh. Đo trực tiếp trên ô của bàn (tìm ngược), không
    dùng bảng kê định nghĩa."""
    don, cuc, gio = khoa
    loi = []
    cg = can_thien_chuan(gio, v13)
    tim = {
        "地乙": [p for p in range(1, 10) if ban[p].dia_than == "符"],
        "天乙": [p for p in range(1, 10) if ban[p].thien_than == "符"],
        "太乙": [p for p in range(1, 10) if ban[p].truc_su],
        "时干": [p for p in range(1, 10) if ban[p].thien_can == cg],
    }
    if nien_menh:
        tim["年命"] = [p for p in range(1, 10) if ban[p].thien_can == can_thien_chuan(nien_menh, v13)]
    for ten, ds in tim.items():
        if len(ds) != 1:
            loi.append(f"{ten}: tìm ngược được {ds}, mong đúng một cung")
            continue
        if tt.cung_ten.get(ten) != ds[0]:
            loi.append(f"{ten}: L3 ghi cung {tt.cung_ten.get(ten)}, tìm ngược trên bàn cung {ds[0]}")
    if not nien_menh and "年命" in tt.cung_ten:
        loi.append("年命: không nhập năm mệnh mà L3 vẫn có cung 年命")
    # liên hệ giữa các ô (từ định nghĩa sách): 地乙 mang nghi tuần thủ; 太乙 mang môn gốc cung 地乙; 天乙 mang sao gốc cung 地乙
    p_dia = tim["地乙"][0] if len(tim["地乙"]) == 1 else None
    if p_dia is not None:
        if ban[p_dia].dia_can != nghi_cua(gio):
            loi.append(f"地乙 cung {p_dia} mang địa can {ban[p_dia].dia_can}, nghi tuần thủ {nghi_cua(gio)}")
        if len(tim["太乙"]) == 1 and ban[tim["太乙"][0]].mon != MON_GOC[p_dia]:
            loi.append(f"太乙 mang môn {ban[tim['太乙'][0]].mon}, môn gốc cung 地乙 ({p_dia}) là {MON_GOC[p_dia]}")
        if len(tim["天乙"]) == 1 and ban[tim["天乙"][0]].thien_sao != SAO_GOC[p_dia]:
            loi.append(f"天乙 mang sao {ban[tim['天乙'][0]].thien_sao}, sao gốc cung 地乙 ({p_dia}) là {SAO_GOC[p_dia]}")
        if len(tim["天乙"]) == 1 and ban[tim["天乙"][0]].thien_can != nghi_cua(gio):
            loi.append(f"天乙 mang thiên can {ban[tim['天乙'][0]].thien_can}, nghi tuần thủ {nghi_cua(gio)}")
    return loi


def kiem_am(tt, khoa: tuple, bmp=None) -> list:
    """Ám can chi (L3: MP-LD tr.pdf 5–6: 10 can chi của tuần giờ từ cung tuần thủ theo độn, 癸 quay về cung tuần thủ) và, với 括囊,
    ba lớp ám 9 can chi 甲…壬 (MP-TXL tr.pdf 14–16) bắt đầu từ cung 地乙 / 天乙 / 太乙."""
    don, cuc, gio = khoa
    c = huong(don)
    d = ke_dinh_nghia(don, cuc, gio, "鸣法")
    x = LUC_THAP.index(gio) // 10 * 10
    mong = defaultdict(list)
    for j in range(10):
        mong[buoc(d["s"], c * j)].append(LUC_THAP[x + j])
    loi = []
    for p in range(1, 10):
        if tuple(mong.get(p, ())) != tuple(tt.am.get(p, ())):
            loi.append(f"ám can chi cung {p}: máy {tt.am.get(p)}, định nghĩa {tuple(mong.get(p, ()))}")
            break
    tong = sum(len(v) for v in tt.am.values())
    if tong != 10:
        loi.append(f"ám can chi: tổng {tong} can chi trên bàn, mong 10")
    if bmp is not None and bmp.quat_nang is not None:
        q = bmp.quat_nang
        d2 = ke_dinh_nghia(don, cuc, gio, "括囊")
        for ten, lop, goc in (("ám địa", q.am_dia, d2["s"]), ("ám thiên", q.am_thien, d2["h"]), ("ám nhân", q.am_nhan, d2["su"])):
            mong_l = {buoc(goc, c * j): LUC_THAP[x + j] for j in range(9)}
            if lop != mong_l:
                loi.append(f"{ten} (括囊): máy {dict(sorted(lop.items()))}, định nghĩa {dict(sorted(mong_l.items()))}")
        # 暗值使: môn gốc cung đối xung cung tuần thủ (tuần thủ ở 5 thì 5), đi k bước 阳逆阴顺, rồi 9 môn theo thứ tự cung gốc 阳逆阴顺
        s2 = 10 - d2["s"] if d2["s"] != 5 else 5
        am_su_cung = buoc(s2, -c * d2["k"])
        mong_su = {buoc(am_su_cung, -c * j): MON_GOC[buoc(s2, j)] for j in range(9)}
        if q.am_su != mong_su or q.am_truc_su != MON_GOC[s2] or q.cung_am_truc_su != am_su_cung:
            loi.append(f"暗值使 (括囊): máy {q.am_truc_su} ở cung {q.cung_am_truc_su}, định nghĩa {MON_GOC[s2]} ở cung {am_su_cung}")
    elif bmp is not None and bmp.quat_nang is None and bmp.phep == "括囊":
        loi.append("括囊 mà không có lớp ám")
    return loi


def kiem_khong(tt, khoa: tuple, nien_menh: str | None) -> list:
    """Tuần không: hai chi sau 癸 của tuần; nghi 'không' là nghi tuần kế; trạng thái 主空 / 没首 / 失中 / 无绪 / 年命空 gắn đúng cung."""
    don, cuc, gio = khoa
    loi = []
    if set(tt.khong_gio) != set(khong_chi(gio)) or len(tt.khong_gio) != 2:
        loi.append(f"tuần không: máy {tt.khong_gio!r}, định nghĩa {khong_chi(gio)!r}")
    if tt.can_khong != nghi_cua(gio, 1):
        loi.append(f"nghi không: máy {tt.can_khong!r}, định nghĩa {nghi_cua(gio, 1)!r} (nghi tuần kế)")
    cung_k = {CHI_CUNG[x] for x in khong_chi(gio)}
    mong = set()
    for ten, p in tt.cung_ten.items():
        if p in cung_k:
            mong.add((TEN_KHONG[ten], f"cung:{p}"))
    co = {(t.ten, t.doi_tuong) for t in tt.toan_ban if t.ten in TEN_KHONG.values()}
    if co != mong:
        loi.append(f"trạng thái không của 三乙四宫: máy {sorted(co)}, định nghĩa {sorted(mong)}")
    return loi


def kiem_vi_tri_khung(ld, tt) -> list:
    """L5 khung: cung của vai 时干 / 天乙 / 太乙 / 地乙 / 年命 trong ViTriMP bằng cung_ten của L3; vai 用神 bằng cung dụng."""
    loi = []
    vai = {v.vai: v.cung for v in ld.vi_tri}
    for ten in ("时干", "天乙", "太乙", "地乙"):
        if ten not in vai:
            loi.append(f"khung L5 thiếu vai {ten}")
        elif vai[ten] != tt.cung_ten[ten]:
            loi.append(f"vai {ten}: L5 cung {vai[ten]}, L3 cung {tt.cung_ten[ten]}")
    if "年命" in tt.cung_ten:
        if vai.get("年命") != tt.cung_ten["年命"]:
            loi.append(f"vai 年命: L5 cung {vai.get('年命')}, L3 cung {tt.cung_ten['年命']}")
    elif "年命" in vai:
        loi.append("khung L5 có vai 年命 khi không nhập năm mệnh")
    if ld.cung_dung is not None and vai.get("用神") != ld.cung_dung:
        loi.append(f"vai 用神: L5 cung {vai.get('用神')}, cung dụng {ld.cung_dung}")
    return loi


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 3 — bảng quy tắc
# ---------------------------------------------------------------------------------------------------------------
def nap_bang(tep: Path, tien_to: str) -> list:
    with open(tep, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["ma"].startswith(tien_to)]


def nap_trang_md(sach: str) -> dict:
    """{trang-pdf: chữ} đọc từ van-ban-sach/<sách>/<sách>.md, đoạn giữa hai dấu `<!-- <sách> | trang-pdf N | … -->`."""
    van = (VAN_BAN / sach / f"{sach}.md").read_text(encoding="utf-8")
    phan = re.split(r"<!-- [^|>]+\| trang-pdf (\d+) [^>]*-->", van)
    return {int(phan[i]): phan[i + 1] for i in range(1, len(phan) - 1, 2)}


def _han(s: str) -> str:
    return "".join(re.findall(r"[㐀-鿿]", s)).translate(CHUAN_OCR)


def ty_le_khoa(khoa: str, chu: str) -> float:
    from difflib import SequenceMatcher
    k, c = _han(khoa), _han(chu)
    if not k:
        return 0.0
    if k in c:
        return 1.0
    return sum(b.size for b in SequenceMatcher(None, k, c, autojunk=False).get_matching_blocks()) / len(k)


def kiem_bang(dong: list, trang_theo_sach: dict, nguong: float = NGUONG_KHOA, ghi_mo: list | None = None) -> list:
    """Trả [(mã, lý do)] cho dòng không đạt. Mỗi dòng: mã không trùng, sách thuộc tập sách Minh Pháp, vi_tri dạng 'tr.pdf N' hoặc
    'tr.pdf N–M', khóa tra không rỗng và nằm trên các trang N…M của bản chữ (không ±1). Khóa chỉ khớp mờ ≥ ngưỡng (OCR) được ghi vào
    `ghi_mo` (nếu có) thay vì báo lỗi."""
    loi, thay = [], Counter(r["ma"] for r in dong)
    for ma, n in thay.items():
        if n > 1:
            loi.append((ma, f"mã trùng {n} dòng"))
    for r in dong:
        ma, s = r["ma"], r["sach"]
        if s not in SACH_CHO_PHEP:
            loi.append((ma, f"sách {s!r} không thuộc {sorted(SACH_CHO_PHEP)}"))
            continue
        m = re.fullmatch(r"tr\.pdf (\d+)(?:\s*[–-]\s*(\d+))?", r["vi_tri"].strip())
        if not m:
            loi.append((ma, f"vi_tri không dạng 'tr.pdf N' / 'tr.pdf N–M': {r['vi_tri']!r}"))
            continue
        n1 = int(m.group(1))
        n2 = int(m.group(2)) if m.group(2) else n1
        if n2 < n1:
            loi.append((ma, f"khoảng trang ngược: {r['vi_tri']!r}"))
            continue
        khoa = r["khoa_tra"].strip()
        if not khoa:
            loi.append((ma, "khoa_tra rỗng"))
            continue
        trang = trang_theo_sach.get(s, {})
        thieu = [x for x in range(n1, n2 + 1) if x not in trang]
        if thieu:
            loi.append((ma, f"bản chữ {s} không có trang {thieu}"))
            continue
        chu = "\n".join(trang[x] for x in range(n1, n2 + 1))
        t = ty_le_khoa(khoa, chu)
        if t < nguong:
            loi.append((ma, f"khoa_tra {khoa!r} chỉ khớp {t:.0%} trên {s} {r['vi_tri']}"))
        elif t < 1.0 and ghi_mo is not None:
            ghi_mo.append((ma, f"{t:.0%}", khoa))
    return loi


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 4 — mã câu in ra có dòng trong bảng
# ---------------------------------------------------------------------------------------------------------------
def ma_cua_khoa(khoa: str) -> str:
    return khoa.split(":", 1)[0]


def kiem_ma_cau(khoa_cau, ma_bang: set) -> list:
    """Trả [(khóa câu, mã)] của câu có mã không nằm trong bảng quy tắc."""
    return sorted((k, ma_cua_khoa(k)) for k in set(khoa_cau) if ma_cua_khoa(k) not in ma_bang)


def khai_trong_ma() -> set:
    """Mọi khóa câu 'mã:nhãn' mà mã khai có thể in (CAU của khung và của mục theo việc, kể cả 雜事)."""
    return {f"{ma}:{n}" for cau in (CAU_KHUNG, CAU_MUC) for ma, ds in cau.items() for n in ds}


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 5 — câu chết / luôn áp
# ---------------------------------------------------------------------------------------------------------------
def nap_da_biet() -> dict:
    tep = Path(__file__).resolve().parents[1] / "tests" / "cau_chet_da_biet.py"
    spec = importlib.util.spec_from_file_location("cau_chet_da_biet_ngoai", tep)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {"chet": set(mod.CHET_MP) | set(mod.CHET_MP_DT), "luon": set(mod.LUON_AP_MP) | set(mod.LUON_AP_MP_DT)}


def phan_loai_cau(dem: dict, tong: int, da_biet: dict) -> dict:
    """dem: {khóa câu: số bàn áp}. Trả {chet, luon, chet_la, luon_la, chet_cu, luon_cu}: '_la' = không có trong danh sách đã biết
    (= Không đạt), '_cu' = có trong danh sách đã biết mà không còn chết / luôn áp trong lượt quét này (chỉ ghi chú)."""
    chet = {k for k, n in dem.items() if n == 0}
    luon = {k for k, n in dem.items() if n == tong}
    return {"chet": chet, "luon": luon, "chet_la": sorted(chet - da_biet["chet"]), "luon_la": sorted(luon - da_biet["luon"]),
            "chet_cu": sorted(k for k in da_biet["chet"] - chet if k in dem), "luon_cu": sorted(k for k in da_biet["luon"] - luon if k in dem)}


# ---------------------------------------------------------------------------------------------------------------
# Nhóm 6 — chặn C1–C7
# ---------------------------------------------------------------------------------------------------------------
def kiem_chan_to_hop() -> list:
    """Danh sách lỗi: mỗi cấu hình cấm phải bị chặn đúng mã; cấu hình hợp lệ (MINH_PHAP_U1) không bị chặn."""
    from datetime import datetime, timedelta, timezone
    from kmdg.minh_phap import lap_ban_tu_thoi_diem
    from kmdg.to_hop import (MINH_PHAP_U1, CauHinh, CoChe, HeLuanGiai, PhepDinhCuc, TangThoiGian, ghep_ket_luan, kiem_cau_hinh,
                             kiem_to_hop)
    loi = []
    TB, TH = PhepDinhCuc.THAO_BO, TangThoiGian.THOI

    def phai_chan(ten: str, mong: str, ham) -> None:
        try:
            ham()
        except ToHopCam as e:
            if e.ma != mong:
                loi.append(f"{ten}: bị chặn với mã {e.ma}, mong {mong}")
            return
        except Exception as e:  # noqa: BLE001
            loi.append(f"{ten}: lỗi khác ToHopCam ({type(e).__name__}: {e})")
            return
        loi.append(f"{ten}: KHÔNG bị chặn, mong {mong}")

    t = datetime(2026, 12, 6, 10, 0, tzinfo=timezone(timedelta(hours=8)))
    phai_chan("C1 phép Thời gia cho Nhật gia", "C1",
              lambda: kiem_to_hop(CauHinh(CoChe.PHI_BAN, TangThoiGian.NHAT, (TB,), HeLuanGiai.MINH_PHAP)))
    phai_chan("C2 Minh Pháp trên Chuyển Bàn (kiểm cấu hình)", "C2",
              lambda: kiem_to_hop(CauHinh(CoChe.CHUYEN_BAN, TH, (TB,), HeLuanGiai.MINH_PHAP)))
    phai_chan("C2 Minh Pháp trên Chuyển Bàn (lối vào lập bàn)", "C2",
              lambda: lap_ban_tu_thoi_diem(t, cau_hinh=CauHinh(CoChe.CHUYEN_BAN, TH, (TB,), HeLuanGiai.MINH_PHAP)))
    phai_chan("C4 Phi Bàn 8 thần", "C4", lambda: kiem_to_hop(CauHinh(CoChe.PHI_BAN, TH, (TB,), HeLuanGiai.MINH_PHAP, so_than=8)))
    phai_chan("C5 hai phép định cục", "C5",
              lambda: kiem_to_hop(CauHinh(CoChe.PHI_BAN, TH, (TB, PhepDinhCuc.TRI_NHUAN), HeLuanGiai.MINH_PHAP)))
    phai_chan("C6 bộ cách cục Dương Bàn trên bàn Minh Pháp", "C6",
              lambda: kiem_cau_hinh(CauHinh(CoChe.PHI_BAN, TH, (TB,), HeLuanGiai.MINH_PHAP, bo_cach_cuc=HeLuanGiai.DUONG_BAN)))
    phai_chan("C6 hệ Dương Bàn trên Phi Bàn", "C6",
              lambda: lap_ban_tu_thoi_diem(t, cau_hinh=CauHinh(CoChe.PHI_BAN, TH, (TB,), HeLuanGiai.DUONG_BAN)))
    phai_chan("C6 bảng trạng thái Minh Pháp với cấu hình Phi Bàn cổ", "C6",
              lambda: trang_thai(dung_ban("阳", 1, "甲子", "鸣法").ban, cau_hinh=CauHinh(CoChe.PHI_BAN, TH, (TB,), HeLuanGiai.PHI_BAN_CO)))
    phai_chan("C7 ghép kết luận hai phái", "C7",
              lambda: ghep_ket_luan([(HeLuanGiai.MINH_PHAP, "a"), (HeLuanGiai.PHI_BAN_CO, "b")]))
    for ten, ham in (("luan_doan khung", lambda x: luan_doan(x)), ("luan_doan_muc", lambda x: luan_doan_muc(x, "MP-QC"))):
        try:
            ham(object())
        except ToHopCam as e:
            if e.ma not in ("C6", "C7"):
                loi.append(f"{ten} nhận cách cục lạ: mã {e.ma}, mong C6 hoặc C7")
        except Exception as e:  # noqa: BLE001
            loi.append(f"{ten} nhận cách cục lạ: lỗi khác ToHopCam ({type(e).__name__})")
        else:
            loi.append(f"{ten} nhận cách cục lạ mà không bị chặn")
    try:
        kiem_cau_hinh(MINH_PHAP_U1)
        lap_ban_tu_thoi_diem(t)
    except LoiKmdg as e:
        loi.append(f"cấu hình hợp lệ MINH_PHAP_U1 bị chặn nhầm: {e}")
    return loi


# ---------------------------------------------------------------------------------------------------------------
# Trụ và đầu vào phủ đủ cho bàn thứ i (hệ số riêng, khác bộ quét của dự án)
# ---------------------------------------------------------------------------------------------------------------
def dau_vao(i: int) -> dict:
    from kmdg.co_so import TEN_TIET
    return {"nam": LUC_THAP[(i * 19 + 3) % 60], "thang": LUC_THAP[(i * 23 + 11) % 60], "ngay": LUC_THAP[(i * 29 + 7) % 60],
            "menh": LUC_THAP[(i * 31 + 17) % 60], "cung_dung": (i * 7 + 4) % 9 + 1, "cung_phuong": (i * 4 + 1) % 9 + 1,
            "tiet": TEN_TIET[(i * 5 + 7) % 24]}


class Ghi:
    """Gom lỗi theo nhóm: số bàn lỗi và ví dụ đầu."""

    def __init__(self):
        self.ban = defaultdict(set)
        self.vi_du = {}

    def them(self, nhom: str, ban_id, thong_diep: str) -> None:
        self.ban[nhom].add(ban_id)
        self.vi_du.setdefault(nhom, f"{ban_id}: {thong_diep}")


def quet_ban(i_cac_ban, ghi: Ghi, dem: Counter, ma_in: dict, bo_qua_muc: bool = False) -> int:
    """Quét các bàn (chỉ số trong TAT_CA_BAN) × 2 phép: nhóm 1, 2 và gom câu cho nhóm 4, 5. Trả số bàn đã quét (đơn vị bàn × phép)."""
    so = 0
    for i in i_cac_ban:
        khoa = TAT_CA_BAN[i]
        dv = dau_vao(i)
        thay = set()
        for phep in ("鸣法", "括囊"):
            so += 1
            ten = f"{khoa[0]}{khoa[1]}·{khoa[2]}·{phep}"
            try:
                bmp = dung_ban(*khoa, phep)
                ban, ts = bmp.ban, bmp.ban.tham_so
                tt = trang_thai(ban, dv["ngay"], dv["thang"], dv["menh"], ts)
                tt0 = trang_thai(ban, dv["ngay"], dv["thang"], None, ts)
            except Exception as e:  # noqa: BLE001
                ghi.them("1.0 lập bàn không lỗi", ten, f"{type(e).__name__}: {e}")
                continue
            for nhom, ds in (("1.1 hoán vị 9 can / sao / môn / thần, đúng 1 Trực Sử", kiem_hoan_vi(ban)),
                             ("1.2 địa bàn theo cục; sao môn can thần bay đúng hướng", kiem_bay(ban, khoa, phep, ts.V13)),
                             ("1.3 三乙四宫 (地乙 天乙 太乙 时干 年命) đúng định nghĩa", kiem_tam_at(tt, ban, khoa, dv["menh"], ts.V13)
                              + kiem_tam_at(tt0, ban, khoa, None, ts.V13)),
                             ("1.4 ám can chi (L3) và ba lớp ám 括囊", kiem_am(tt, khoa, bmp)),
                             ("1.5 tuần không và trạng thái không của 三乙四宫", kiem_khong(tt, khoa, dv["menh"]))):
                if ds:
                    ghi.them(nhom, ten, ds[0])
            if phep == "括囊" and khoa[2][0] == "甲" and not bmp.canh_bao:
                ghi.them("1.6 giờ Giáp 括囊 có cảnh báo ngoại suy", ten, "thiếu cảnh báo")
            if phep == "鸣法" and bmp.quat_nang is not None:
                ghi.them("1.6 giờ Giáp 括囊 có cảnh báo ngoại suy", ten, "鸣法 mà có lớp ám 括囊")
            cc, cc0 = cach_cuc(tt), cach_cuc(tt0)
            ld = luan_doan(cc, dv["nam"], dv["cung_dung"], "x")
            ld2 = luan_doan(cc, dv["nam"])
            ld0 = luan_doan(cc0, dv["nam"])
            ds = kiem_vi_tri_khung(ld, tt) + kiem_vi_tri_khung(ld2, tt) + kiem_vi_tri_khung(ld0, tt0)
            if ds:
                ghi.them("2.1 L5 khung: cung các vai khớp L3", ten, ds[0])
            for x in (ld, ld2, ld0):
                for c in x.cau:
                    thay.add(c.cau)
                    ma_in.setdefault(c.cau, ten)
                for ma, _ in x.chua_ho_tro + x.chua_xet:
                    ma_in.setdefault(ma + ":#chua", ten)
            if bo_qua_muc:
                continue
            for muc in MUC:
                for cx, tin, kh in ((cc, dv["tiet"], True), (cc0, None, False)):
                    try:
                        m = luan_doan_muc(cx, muc, dv["nam"], dv["cung_phuong"] if kh else None, tin)
                    except Exception as e:  # noqa: BLE001
                        ghi.them("4.0 luan_doan_muc không lỗi", ten, f"{muc}: {type(e).__name__}: {e}")
                        continue
                    for c in m.cau:
                        thay.add(c.cau)
                        ma_in.setdefault(c.cau, ten)
                    for c in m.khung.cau:   # khung kèm theo mục: kiểm mã (nhóm 4) nhưng không đếm (mỗi mục đổi cung dụng, làm câu khung dễ luôn áp)
                        ma_in.setdefault(c.cau, ten)
                    for ma, _ in m.chua_ho_tro + m.chua_xet:
                        ma_in.setdefault(ma + ":#chua", ten)
        for k in thay:
            dem[k] += 1
    return so


def kiem_dem_tat_ca_cau(dem: Counter, ma_in: dict, tong: int) -> tuple:
    """Gộp các khóa khai trong mã vào bộ đếm (câu không bao giờ in vẫn có số 0)."""
    day_du = {k: dem.get(k, 0) for k in khai_trong_ma()}
    for k, n in dem.items():
        day_du.setdefault(k, n)
    return day_du, sorted(k for k in dem if k not in khai_trong_ma())


def in_nhom(ten: str, loi_ban: set, vi_du: str | None, dong_phu: str = "") -> bool:
    if not loi_ban:
        print(f"  Đạt        {ten}{dong_phu}")
        return True
    print(f"  Không đạt  {ten}: {len(loi_ban)} bàn / mục lỗi, ví dụ đầu: {vi_du}")
    return False


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--nhanh", action="store_true", help="chỉ quét 1 bàn trong 6 (180 bàn) để thử nhanh")
    p.add_argument("--bao-cao", help="ghi bản tóm tắt ra tệp .md")
    a = p.parse_args()
    t0 = time.time()
    ds_ban = range(0, TONG_BAN, 6) if a.nhanh else range(TONG_BAN)
    ghi, dem, ma_in = Ghi(), Counter(), {}
    so = quet_ban(ds_ban, ghi, dem, ma_in)
    tong_ban = len(ds_ban)
    print(f"Quét {tong_ban} bàn × 2 phép (鸣法, 括囊) = {so} lượt; {time.time() - t0:.0f} giây")
    ket = []
    print("\nNhóm 1–2: bàn và L5 khung")
    for nhom in ("1.0 lập bàn không lỗi", "1.1 hoán vị 9 can / sao / môn / thần, đúng 1 Trực Sử",
                 "1.2 địa bàn theo cục; sao môn can thần bay đúng hướng", "1.3 三乙四宫 (地乙 天乙 太乙 时干 年命) đúng định nghĩa",
                 "1.4 ám can chi (L3) và ba lớp ám 括囊", "1.5 tuần không và trạng thái không của 三乙四宫",
                 "1.6 giờ Giáp 括囊 có cảnh báo ngoại suy", "2.1 L5 khung: cung các vai khớp L3", "4.0 luan_doan_muc không lỗi"):
        ket.append(in_nhom(nhom, ghi.ban.get(nhom, set()), ghi.vi_du.get(nhom)))

    print("\nNhóm 3: bảng quy tắc (sách, trang, khóa tra trên đúng trang)")
    ma_bang = set()
    for tep, tien in (("quy_tac_L3.csv", "L3M-"), ("quy_tac_L4.csv", "L4M-"), ("quy_tac_L5.csv", "L5M-")):
        dong = nap_bang(QUY_TAC / tep, tien)
        ma_bang |= {r["ma"] for r in dong}
        trang = {s: nap_trang_md(s) for s in {r["sach"] for r in dong} & SACH_CHO_PHEP}
        mo = []
        loi = kiem_bang(dong, trang, ghi_mo=mo)
        ket.append(in_nhom(f"3 {tep}: {len(dong)} dòng {tien}", {m for m, _ in loi}, f"{loi[0][0]}: {loi[0][1]}" if loi else None,
                           f" (khóa khớp mờ do OCR ≥ {NGUONG_KHOA:.0%}: {len(mo)} dòng)"))
        if mo:
            print("             khớp mờ: " + "; ".join(f"{m} {t}" for m, t, _ in mo[:6]) + (" …" if len(mo) > 6 else ""))

    print("\nNhóm 4: mã câu in ra có dòng trong bảng quy tắc")
    in_ra = [k for k in ma_in if not k.endswith(":#chua")]
    chua = [k[:-len(":#chua")] for k in ma_in if k.endswith(":#chua")]
    khai = sorted(khai_trong_ma())
    for ten, ds in (("4.1 câu máy in ra", in_ra), ("4.2 câu khai trong CAU", khai), ("4.3 mã 'chưa hỗ trợ / chưa xét'", [c + ":-" for c in chua])):
        thieu = kiem_ma_cau(ds, ma_bang)
        ket.append(in_nhom(f"{ten}: {len(ds)} khóa", {m for _, m in thieu}, f"{thieu[0][0]} (mã {thieu[0][1]} không có trong bảng)" if thieu else None))
    la = sorted(k for k in in_ra if k not in set(khai))
    ket.append(in_nhom("4.4 câu in ra đều có khai trong CAU", set(la), la[0] if la else None))
    dung = {ma_cua_khoa(k) for k in khai} | set(chua)
    mo_coi = sorted(m for m in ma_bang if m.startswith("L5M-") and m not in dung)
    print(f"  (ghi chú) dòng L5M- của bảng không có câu nào trong mã: {len(mo_coi)}" + (f", ví dụ {mo_coi[:5]}" if mo_coi else ""))

    print("\nNhóm 5: câu chết / luôn áp (đối chiếu tests/cau_chet_da_biet.py)")
    day_du, _ = kiem_dem_tat_ca_cau(dem, ma_in, tong_ban)
    pl = phan_loai_cau(day_du, tong_ban, nap_da_biet())
    print(f"  Tổng {len(day_du)} câu; không bao giờ áp {len(pl['chet'])}; luôn áp (mọi bàn) {len(pl['luon'])}")
    if a.nhanh:
        print("  (chế độ --nhanh: danh sách chết / luôn áp chỉ để xem, không tính Đạt / Không đạt)")
        pl["chet_la"], pl["luon_la"] = [], []
    ket.append(in_nhom("5.1 câu chết đều có trong danh sách đã biết", set(pl["chet_la"]), pl["chet_la"][0] if pl["chet_la"] else None))
    ket.append(in_nhom("5.2 câu luôn áp đều có trong danh sách đã biết", set(pl["luon_la"]), pl["luon_la"][0] if pl["luon_la"] else None))
    if pl["chet_cu"] or pl["luon_cu"]:
        print(f"  (ghi chú) có trong danh sách đã biết mà lượt quét này vẫn thấy áp: chết {len(pl['chet_cu'])} {pl['chet_cu'][:4]}; "
              f"luôn áp {len(pl['luon_cu'])} {pl['luon_cu'][:4]} (khác bộ trụ / đầu vào quét, không phải lỗi)")

    print("\nNhóm 6: chặn tổ hợp cấm ghép C1–C7")
    loi = kiem_chan_to_hop()
    ket.append(in_nhom("6.1 C1–C7 bị chặn đúng mã, cấu hình hợp lệ không bị chặn", set(loi), loi[0] if loi else None))

    dat = all(ket)
    print(f"\nKết luận: {'ĐẠT' if dat else 'KHÔNG ĐẠT'} ({sum(ket)}/{len(ket)} nhóm Đạt, {time.time() - t0:.0f} giây)")
    if a.bao_cao:
        Path(a.bao_cao).write_text(f"Kết luận: {'ĐẠT' if dat else 'KHÔNG ĐẠT'}\n", encoding="utf-8")
    return 0 if dat else 1


if __name__ == "__main__":
    sys.exit(main())

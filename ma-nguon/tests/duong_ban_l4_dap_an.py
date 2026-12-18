# -*- coding: utf-8 -*-
"""So lời tác giả (du-lieu-kiem-thu/DB_L3L4_dap_an.csv, tầng L4) với máy L4 Dương Bàn (kmdg.l4_duong_ban).

Cùng cách với duong_ban_dap_an.py (tầng L3): tệp đáp án giữ nguyên chữ sách, việc đọc cặp can, tên cách nằm ở đây. Mỗi dòng cho:
  KHOP      máy có ô / cách tương ứng ở đúng cung (ghi chú nói khớp theo cách nào);
  LECH      máy không có → phải có tên và lý do trong LECH_CO_TEN (test_l4_duong_ban.py kiểm);
  KHONG_SO  không so bằng máy được, kèm lý do.
Bộ so chỉ ĐỌC kết quả của máy (CachCucBanDB), không tự tính lại cặp can hay điều kiện cách.
"""
import re
from functools import lru_cache

from conftest import doc_csv

from duong_ban_dap_an import BAN_CSV, KHONG_SO, KHOP, LECH, MA_LECH_BO, ban_va_trang_thai, doc_cung
from kmdg import l4_duong_ban as M

C9 = "戊己庚辛壬癸乙丙丁"
MON = "休生伤杜景死惊开"
DAP_AN_L4 = [r for r in doc_csv("DB_L3L4_dap_an.csv") if r["tang"] == "L4"]

RE_GIAP = re.compile("甲[子戌申午辰寅]([戊己庚辛壬癸])")
RE_CAP = re.compile(f"([{C9}])奇?[＋加十+]([{C9}])")
RE_DUOI = re.compile(f"([{C9}])奇?[^{C9}，。；]{{0,6}}?下[^{C9}，。；上]{{0,8}}?([{C9}])(?:、([{C9}]))?")
RE_TREN = re.compile(f"([{C9}])[^{C9}，。；]{{0,6}}?上[^{C9}，。；下]{{0,6}}?([{C9}])")
RE_THIEN_DIA = re.compile(f"天盘[^{C9}]*([{C9}])[^{C9}]*地盘[^{C9}]*([{C9}])")
RE_MON = re.compile(f"([{MON}])门?[＋加临]+(?:天盘|日干|时干|地盘)?门?([{MON}{C9}])")
# Tên trong lời tác giả không phải cách cục L4
NGOAI_L4 = {"五阳时": "giờ dương / giờ âm thuộc phần chủ–khách (L5)", "月破": "nguyệt phá không phải cách cục L4",
            "火入水乡": "trạng thái L3 (tam kỳ thụ chế), đã so ở tầng L3", "入墓": "trạng thái L3 (nhập mộ), đã so ở tầng L3"}
CACH_THEO_TRU = ("岁格", "月格", "日格", "时格")


def doc_cap(r) -> list:
    """[(trên, dưới)] đọc từ trang_thai rồi doi_tuong; [] nếu không đọc được."""
    for s in (r["trang_thai"], r["doi_tuong"]):
        s = RE_GIAP.sub(r"\1", s)
        m = RE_CAP.findall(s)
        if m:
            return m
        m = RE_THIEN_DIA.findall(s)
        if m:
            return m
        m = RE_DUOI.findall(s)
        if m:
            return [(a, x) for a, b, c in m for x in (b, c) if x]
        m = RE_TREN.findall(s)
        if m:
            return [(b, a) for a, b in m]
    return []


def chuan_ten(s: str) -> str:
    """Tên cách để so: bỏ ngoặc, chữ 格 / 吉格 / 凶格 cuối, gộp chữ dị thể (螣 = 腾, 天矫 = 夭矫, 孛 = 悖)."""
    s = re.sub("[“”\"「」 ]", "", s)
    for a, b in (("螣", "腾"), ("天矫", "夭矫"), ("孛", "悖"), ("正殿", "升殿")):
        s = s.replace(a, b)
    return re.sub("(吉格|凶格|之格|格局|格)$", "", s) or s


@lru_cache(maxsize=None)
def cach_cua_ban(ma: str):
    b = BAN_CSV[ma]
    bn, tt = ban_va_trang_thai(ma)
    return bn, M.cach_cuc(bn, tt, b["nam"] or None, b["thang"] or None, b["ngay"] or None)


def _pham_vi(kq, cg) -> list:
    """Các CachDB cần xét: của các cung sách ghi (không ghi cung thì mọi cung) và của cả bàn."""
    return [c for p in (cg or M.VONG_8) for c in kq[p]] + list(kq.toan_ban)


def so_mon(r, bn, kq, cg):
    m = RE_MON.search(r["trang_thai"]) or RE_MON.search(r["doi_tuong"] + r["trang_thai"])
    if not m:
        return KHONG_SO, "không đọc được môn và thứ môn gặp"
    mon, y = m.groups()
    co = [c for p in M.VONG_8 for c in kq[p] if c.loai == "mon_ung" and c.ten == f"{mon}加{y}"]
    if not co:
        return LECH, f"máy: không có ô {mon}加{y} (môn {mon} không gặp {y} ở cung nó đứng)"
    if cg and not any(c.cung in cg for c in co):
        return LECH, f"máy: {mon}门 ở cung {co[0].cung}, sách ghi cung {cg}"
    return KHOP, " + ".join(sorted({c.lop for c in co}))


def so_khac_ung(r, bn, kq, cg):
    if r["lop"] == "mon" or (RE_MON.search(r["trang_thai"]) and not RE_CAP.search(RE_GIAP.sub(r"\1", r["trang_thai"]))):
        return so_mon(r, bn, kq, cg)
    if "暗" in r["doi_tuong"] + r["trang_thai"]:
        return KHONG_SO, "ám can của môn: bàn Chuyển Bàn theo TKCM không lập lớp ám can"
    caps = doc_cap(r)
    if not caps:
        return KHONG_SO, "không đọc được cặp can trên / can dưới"
    ghi = []
    for x, y in caps:
        co = [c for p in M.VONG_8 for c in kq[p] if c.loai == "khac_ung" and c.doi_tuong == f"{x}加{y}"]
        if not co:
            return LECH, f"máy: bàn không có cặp {x}加{y}"
        if cg and not any(c.cung in cg for c in co):
            return LECH, f"máy: cặp {x}加{y} ở cung {sorted({c.cung for c in co})}, sách ghi cung {cg}"
        ghi += [c.vai or "cặp duy nhất" for c in co if not cg or c.cung in cg]
    return KHOP, " + ".join(sorted(set(ghi)))


def so_cach(r, bn, kq, cg):
    goc = r["trang_thai"]
    ten = chuan_ten(goc)
    if any(x in goc for x in ("没有", "不逢", "不为", "非")):
        return KHONG_SO, "câu phủ định"
    if goc in NGOAI_L4:
        return KHONG_SO, NGOAI_L4[goc]
    ds = _pham_vi(kq, cg)
    # 1. tên cách / tên ô
    co = [c for c in ds if ten in {chuan_ten(t) for t in c.cac_ten}]
    if co:
        return KHOP, f"tên {co[0].quy_tac}" + (f" ({co[0].vai})" if co[0].vai else "")
    # 2. các tên gọi chung
    if ten in ("庚", "逢") or goc in ("庚格", "逢格"):
        co = [c for c in ds if c.ten in CACH_THEO_TRU]
        return (KHOP, "庚格: " + "、".join(sorted({c.ten for c in co}))) if co else (LECH, "máy: không có 年 / 月 / 日 / 时格 ở cung sách ghi")
    if "升殿" in ten or "正殿" in goc:
        co = [c for c in ds if c.quy_tac == "L4D-CC-06"]
        return (KHOP, "L4D-CC-06") if co else (LECH, "máy: không có 三奇贵人升殿 ở cung sách ghi")
    if ten == "年干":
        ten = "岁"
    co = [c for c in ds if c.ten in CACH_THEO_TRU and chuan_ten(c.ten) == ten.replace("年", "岁").replace("时干", "时")]
    if co:
        return KHOP, f"tên {co[0].quy_tac}"
    m = re.fullmatch(f"([{C9}])和?([{C9}])相?合", ten)
    if m:
        co = [c for c in ds if c.quy_tac == "L4D-CC-13" and set(m.groups()) <= set(c.doi_tuong + c.ghi_chu)]
        return (KHOP, "L4D-CC-13") if co else (KHONG_SO, "hai can hợp nhau không phải cặp thiên trên địa của 奇仪相合 (TKCM tr.pdf 170)")
    # 3. tên là một cụm trong lời nguyên văn của ô
    co = [c for c in ds if c.loai in ("khac_ung", "mon_ung") and any(ten in loi or goc in loi for _, loi in c.loi)]
    if co:
        return KHOP, f"cụm chữ trong lời ô {co[0].doi_tuong} ({co[0].quy_tac})"
    return LECH, "máy: không có cách / ô nào mang tên này ở cung sách ghi" if cg else "máy: cả bàn không có cách / ô nào mang tên này"


def so_dong(r: dict) -> tuple:
    """(kết quả, ghi chú) của một dòng đáp án tầng L4."""
    if r["ma_lech"] in MA_LECH_BO:
        return KHONG_SO, f"dòng có mã lệch `{r['ma_lech']}`"
    if BAN_CSV[r["ban"]]["khong_dung"].startswith("tat_ca"):
        return KHONG_SO, "bàn đánh dấu tat_ca"
    bn, kq = cach_cua_ban(r["ban"])
    return (so_khac_ung if r["loai"] == "khac_ung" else so_cach)(r, bn, kq, doc_cung(r["cung"]))

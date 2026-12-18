# -*- coding: utf-8 -*-
"""So lời tác giả (du-lieu-kiem-thu/DB_L3L4_dap_an.csv, tầng L3) với máy L3 Dương Bàn (kmdg.l3_duong_ban).

Tệp đáp án giữ nguyên chữ sách nên tên trạng thái, đối tượng khác nhau giữa các lô chép; việc chuẩn hóa nằm ở đây
(không sửa tệp đáp án). Mỗi dòng cho một trong ba kết quả:
  KHOP      máy có trạng thái tương ứng ở đúng cung (ghi chú nói khớp theo cách nào);
  LECH      máy không có → phải có tên và lý do trong LECH_CO_TEN (test_l3_duong_ban.py kiểm);
  KHONG_SO  không so bằng máy được, kèm loại lý do (câu không nêu cung, câu phủ định, đối tượng ngoài quy tắc L3…).
Bàn lập bằng l2_chuyen_ban.lap_ban từ độn, cục, giờ sách ghi (như test L2), tứ trụ lấy ở bảng bàn ví dụ.
"""
import re
from functools import lru_cache

from conftest import doc_csv

from kmdg import l3_duong_ban as L
from kmdg.co_so import CHI_CUNG
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l3_trang_thai import cung_khong

KHOP, LECH, KHONG_SO = "khop", "lech", "khong_so"
CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
SAO = "蓬芮冲辅禽心柱任英"
MON = "休生伤杜景死惊开"
THAN = {"值符": "符", "螣蛇": "蛇", "腾蛇": "蛇", "太阴": "阴", "六合": "合", "白虎": "白", "玄武": "玄", "九地": "地",
        "九天": "天"}
NGHI_TUAN = dict(zip("子戌申午辰寅", "戊己庚辛壬癸"))  # 甲子戊 … 甲寅癸
VAI = (("年命", "nam_menh"), ("年干", "nam"), ("太岁", "nam"), ("月干", "thang"), ("日干", "ngay"), ("日主", "ngay"),
       ("时干", "gio"))
RE_GIAP = re.compile(f"甲([{CHI}])([戊己庚辛壬癸])?")
# Dòng có mã lệch này không phải lời khẳng định của tác giả về bàn → không so
MA_LECH_BO = ("khong_phai_tac_gia", "gia_dinh", "tac_gia_tu_sua", "in_nghi_sai")

BAN_CSV = {b["ma"]: b for s in ("TKCM", "KNCM") for b in doc_csv(f"{s}_ban_vi_du.csv")}
DAP_AN_L3 = [r for r in doc_csv("DB_L3L4_dap_an.csv") if r["tang"] == "L3"]


# ---------- đọc cột đối tượng, cung ----------
def can_tru(tru: str) -> str:
    """Can của một trụ; trụ Giáp lấy nghi tuần thủ của chính trụ đó (V13 a)."""
    return NGHI_TUAN[tru[1]] if tru[0] == "甲" else tru[0]


def doc_cung(s: str) -> list:
    return [int(x) for x in re.findall(r"[1-9]", s)]


def doc(dt: str, lop: str, ban_csv: dict) -> dict:
    """{'vai': […], 'can': […], 'sao': […], 'mon': […], 'than': […]} đọc được từ chữ đối tượng. `ban_csv`: dòng của
    <SÁCH>_ban_vi_du.csv, để đổi 「日干」, 「时干」… không kèm chữ can thành can của trụ."""
    ra = {"vai": [v for chu, v in VAI if chu in dt], "can": [], "sao": [], "mon": [], "than": []}
    for m in RE_GIAP.finditer(dt):                     # 甲午辛 → 辛; 甲午 → nghi của tuần
        ra["can"].append(m.group(2) or NGHI_TUAN.get(m.group(1), ""))
    s2 = re.sub(f"[{CAN}][{CHI}]", "", RE_GIAP.sub("", dt))   # can chi của trụ (丁丑日…) không phải can trên bàn
    ra["can"] += [c for c in s2 if c in CAN and c != "甲"]
    if not ra["can"]:
        ra["can"] = [can_tru(ban_csv[v]) for v in ra["vai"] if ban_csv.get(v)]
    for m in re.finditer(f"天?([{SAO}])星?", dt):
        if m.group(0)[0] == "天" or m.group(0)[-1] == "星":
            ra["sao"].append(m.group(1))
    ra["mon"] = re.findall(f"([{MON}])门", dt)
    ra["than"] = [k for ten, k in THAN.items()
                  if ten in dt and not (ten == "值符" and lop in ("sao", "mon", "thien_can?", "thien_can", "dia_can"))]
    ra["can"] = [c for c in dict.fromkeys(ra["can"]) if c]
    return ra


@lru_cache(maxsize=None)
def ban_va_trang_thai(ma: str):
    b = BAN_CSV[ma]
    bn = lap_ban(b["don"], int(b["cuc"]), b["gio"])
    return bn, L.trang_thai(bn, b["ngay"] or None, b["thang"] or None)


def cung_cua_can(bn, can: str, lop: str) -> list:
    ra = []
    for p in L.VONG_8:
        o = bn[p]
        co = (o.thien_can, o.thien_can_ky) if lop == "can" else (o.dia_can, o.dia_can_ky)
        if can in co:
            ra.append(p)
    return ra


def _co(tt, p: int, ten, lop=None, x=None, ma=None):
    """Các TrangThaiDB ở cung p có tên trong `ten`, lớp trong `lop`, đối tượng `x`, mã bắt đầu bằng `ma`."""
    return [t for t in tt[p] if t.ten in ten and (lop is None or t.lop in lop)
            and (x is None or t.doi_tuong.endswith(":" + x)) and (ma is None or t.quy_tac.startswith(ma))]


def _lop_can(lop: str) -> tuple:
    """Lớp máy cần xét cho một dòng can: sách không nói lớp (`thien_can?`) → thiên bàn trước, rồi địa bàn."""
    return {"thien_can": ("can",), "dia_can": ("dia_can",)}.get(lop, ("can", "dia_can"))


def _tim_can(r, d, bn, cg) -> list:
    """[(lớp, can, cung)] của can trong dòng r: cung theo dòng; dòng không có cung thì tìm can trên bàn."""
    ra = []
    for can in d["can"]:
        for lop in _lop_can(r["lop"]):
            ps = [p for p in (cg or cung_cua_can(bn, can, lop)) if p in cung_cua_can(bn, can, lop)]
            ra += [(lop, can, p) for p in ps]   # thiên bàn đứng trước; cùng can ở cả hai lớp thì xét cả hai
    return ra


def _ghi_lop(ds) -> str:
    return "khớp ở địa bàn" if ds and all(lop == "dia_can" for lop, _, _ in ds) else ""


# ---------- chuẩn hóa tên trạng thái ----------
def chuan_truong_sinh(s: str) -> list:
    s = s.replace("败", "沐浴").replace("禄", "")
    return [t for t in L.TRUONG_SINH_12 if t in s] + (["帝旺"] if "旺" in s and "帝旺" not in s else [])


def chuan_vuong_suy(s: str) -> set:
    for a, b in (("最旺", "旺"), ("次旺", "相"), ("当令", "旺"), ("被囚", "囚"), ("无气", "休囚")):
        s = s.replace(a, b)
    if "旺相" in s:
        return {"旺", "相"}
    if "休囚" in s:
        return {"休", "囚", "死", "废"}
    return {x for x in "旺相休囚死废" if x in s}


def chuan_mon_cung(s: str) -> set:
    if "比和" in s:
        return {"比和"}
    if "相生" in s:
        return {"门生宫", "宫生门"}
    if any(x in s for x in ("受", "被", "能克", "火入水乡", "入水乡")) or s.startswith("宫"):
        return {"宫生门"} if "生" in s else {"宫克门"}
    if "生宫" in s:
        return {"门生宫"}
    if "克" in s or "迫" in s:
        return {"门克宫"}
    return set()


# ---------- so từng loại ----------
def _mon_cua_dong(r, d, bn) -> list:
    mon = list(d["mon"])
    if not mon and "值使" in r["doi_tuong"]:
        mon = [bn[bn.cung_truc_su].mon]
    return mon


def _cung_mon(bn, mon: str) -> int:
    return next(p for p in L.VONG_8 if bn[p].mon == mon)


def _cung_sao(bn, sao: str) -> int:
    return next(p for p in L.VONG_8 if sao in (bn[p].thien_sao, bn[p].thien_sao_ky))


def so_tuan_khong(r, d, b, bn, tt, cg):
    if any(x in r["trang_thai"] + r["cau_sach"] for x in ("不空", "填实", "出空", "冲空", "冲实")):
        return KHONG_SO, "câu phủ định hoặc nói điền thực / xuất không"
    if not cg:
        chi = [c for c in r["trang_thai"] + r["doi_tuong"] if c in CHI]
        if len(chi) == 2:
            for ten, tru in (("giờ", b["gio"]), ("ngày", b["ngay"]), ("năm", b["nam"]), ("tháng", b["thang"])):
                if tru and set(chi) == set(L.tuan_khong(tru)):
                    return KHOP, f"hai chi tuần không của trụ {ten}"
            return LECH, f"sách nêu {''.join(chi)} không phải tuần không của trụ nào"
        return KHONG_SO, "câu không nêu cung"
    for tru in ("theo trụ giờ", "theo trụ ngày"):   # đọc từ trạng thái máy, trụ giờ trước
        if all(any(t.ten == "空" and t.ghi_chu == tru for t in tt[p]) for p in cg):
            return KHOP, tru
    for ten in ("nam", "thang"):
        if b.get(ten) and set(cg) <= set(cung_khong(b[ten])):
            return KHONG_SO, "tuần không theo trụ năm / tháng (L3 chỉ tính trụ giờ, trụ ngày)"
    return LECH, "cung không trống theo trụ giờ lẫn trụ ngày"


def so_ma_tinh(r, d, b, bn, tt, cg):
    if any(x in r["doi_tuong"] + r["trang_thai"] + r["cau_sach"] for x in ("日之马", "年柱", "日柱", "日主")):
        return KHONG_SO, "mã tinh theo trụ ngày / năm mệnh (L3 tính theo chi giờ)"
    chi = [c for c in r["trang_thai"] + r["doi_tuong"] if c in CHI]
    if cg:
        ok = all(_co(tt, p, ("马",)) for p in cg)
    elif chi:
        ok = tt.ma_gio in chi
    else:
        return KHONG_SO, "câu không nêu cung, không nêu chi"
    return (KHOP, "theo chi giờ") if ok else (LECH, f"mã theo chi giờ ở {tt.ma_gio} (cung {CHI_CUNG[tt.ma_gio]})")


def so_noi_ngoai(r, d, b, bn, tt, cg):
    s = r["trang_thai"]
    if not cg or ("内" in s) == ("外" in s):
        return KHONG_SO, "câu không nêu cung hoặc nói 一内一外"
    ten = "内盘" if "内" in s else "外盘"
    return (KHOP, "") if all(_co(tt, p, (ten,)) for p in cg) else (LECH, f"máy: cung {cg} không phải {ten}")


def so_mon(r, d, b, bn, tt, cg):
    mon = _mon_cua_dong(r, d, bn)
    if len(mon) != 1:
        return KHONG_SO, "không đọc được một môn từ cột đối tượng"
    p = _cung_mon(bn, mon[0])
    if cg and p not in cg:
        return LECH, f"máy: {mon[0]}门 ở cung {p}, sách ghi cung {cg}"
    qh = L.mon_cung(mon[0], p)
    if r["loai"] == "mon_buc":
        phu = "不克" in r["trang_thai"]
        return (KHOP, "") if (qh == "门克宫") != phu else (LECH, f"máy: {mon[0]}门 ở cung {p} là {qh}")
    mong = chuan_mon_cung(r["trang_thai"])
    if not mong:
        return KHONG_SO, "tên trạng thái không thuộc quan hệ môn–cung"
    return (KHOP, "") if qh in mong else (LECH, f"máy: {mon[0]}门 ở cung {p} là {qh}")


def so_nhap_mo(r, d, b, bn, tt, cg):
    s = r["trang_thai"]
    if r["lop"] == "mon" or (d["mon"] and not d["can"]):
        mon = _mon_cua_dong(r, d, bn)
        if len(mon) != 1:
            return KHONG_SO, "không đọc được một môn từ cột đối tượng"
        p = _cung_mon(bn, mon[0])
        co = _co(tt, p, ("入墓", "入库"), ("mon",), mon[0], "L3D-NM-04")
        if not co or (cg and p not in cg):
            return LECH, f"máy: {mon[0]}门 ở cung {p}, mộ của môn ở cung {L.MON_MO[mon[0]]}"
        if "库" in s and co[0].ten != "入库":
            return LECH, "sách ghi 入库, máy ra 入墓 (" + co[0].ghi_chu.split(" (")[0] + ")"
        return KHOP, ""
    if r["lop"] in ("sao", "than"):   # L3D-NM-07: đọc trạng thái máy ở cung sao / thần đứng
        xs = d["sao"] if r["lop"] == "sao" else d["than"]
        if len(xs) != 1:
            return KHONG_SO, "không đọc được một sao / thần"
        p = _cung_sao(bn, xs[0]) if r["lop"] == "sao" else next(q for q in L.VONG_8 if bn[q].thien_than == xs[0])
        if cg and p not in cg:
            return LECH, f"máy: {xs[0]} ở cung {p}, sách ghi cung {cg}"
        if _co(tt, p, ("入墓",), (r["lop"],), xs[0], "L3D-NM-07"):
            return KHOP, "L3D-NM-07"
        return LECH, f"máy: {xs[0]} ở cung {p} không phải cung mộ của hành"
    ds = _tim_can(r, d, bn, cg)
    if not ds:
        return (LECH, "can không ở cung sách ghi") if d["can"] and cg else (KHONG_SO, "không đọc được can")
    co = [t for lop, can, p in ds for t in _co(tt, p, ("入墓", "入库"), (lop,), can)]
    if any(x in s for x in ("不为墓", "不为入墓", "不入墓")):
        return (KHOP, "câu phủ định: máy không ra 入墓") if not any(t.ten == "入墓" for t in co) else \
            (LECH, "sách nói không phải nhập mộ, máy ra 入墓")
    if not co and not cg:
        return KHONG_SO, "câu không nêu cung và can trên bàn không ở cung mộ (sách nói nhập mộ theo năm / tháng)"
    if not co:
        return LECH, "máy: can không ở cung mộ của nó"
    if "库" in s and "不为库" not in s and not any(t.ten == "入库" for t in co):
        return LECH, "sách ghi 入库, máy ra 入墓 (" + co[0].ghi_chu.split(" (")[0] + ")"
    return KHOP, _ghi_lop(ds)


def so_kich_hinh(r, d, b, bn, tt, cg):
    ds = _tim_can(r, d, bn, cg)
    if not ds:
        return (LECH, "can không ở cung sách ghi") if d["can"] and cg else (KHONG_SO, "không đọc được can")
    co = [t for lop, can, p in ds for t in _co(tt, p, ("击刑",), (lop,), can)]
    return (KHOP, co[0].quy_tac + " " + co[0].ghi_chu.split(";")[0]) if co else (LECH, "máy: không có kích hình cho can ở cung đó")


def so_tam_ky_thu_che(r, d, b, bn, tt, cg):
    ds = [x for x in _tim_can(r, d, bn, cg) if x[0] == "can" and x[1] in "乙丙丁"]
    if not ds:
        return KHONG_SO, "không đọc được tam kỳ thiên bàn ở cung sách ghi"
    co = [t for lop, can, p in ds for t in _co(tt, p, ("受制", "受刑"), ("can",), can)]
    return (KHOP, co[0].quy_tac) if co else (LECH, "máy: tam kỳ không thụ chế ở cung đó")


def so_truong_sinh(r, d, b, bn, tt, cg):
    ten = chuan_truong_sinh(r["trang_thai"])
    if not ten or len(d["can"]) != 1:
        return KHONG_SO, "không đọc được một can hoặc tên trạng thái"
    can = d["can"][0]
    if not cg:                                  # câu nói về địa chi (「日干乙长生在午」), không nói cung
        chi = [c for c in RE_GIAP.sub("", re.sub(f"[{CAN}][{CHI}]", "", r["cau_sach"])) if c in CHI]
        if any(L.truong_sinh(can, c) in ten for c in chi):
            return KHOP, "theo địa chi nêu trong câu"
    ds = _tim_can(r, d, bn, cg)
    co = {t.ten for lop, c, p in ds for t in _co(tt, p, ten, (lop,), c, "L3D-TS-02")}
    if co:
        return KHOP, _ghi_lop(ds)
    if cg and any(set(ten) & set(L.truong_sinh_cung(can, p)) for p in cg):
        return KHOP, "trạng thái của can tại cung sách nêu (can không đứng ở cung đó)"
    if not cg:
        return KHONG_SO, "câu không nêu cung"
    return LECH, "máy: " + "; ".join(f"{can} ở cung {p} là {'/'.join(L.truong_sinh_cung(can, p))}" for p in cg)


RE_KHAC_THANG = re.compile(f"[{CHI}]时|[{CHI}]年|[{CAN}]{{2}}日|头九天|立春以后|人元|[{CHI}]日")


def so_vuong_suy(r, d, b, bn, tt, cg):
    ten, lop, cau = chuan_vuong_suy(r["trang_thai"]), r["lop"], r["cau_sach"]
    if not ten or not b.get("thang"):
        return KHONG_SO, "tên trạng thái không thuộc 5 bậc vượng suy, hoặc bàn không có trụ tháng"
    if len(cg) > 1:
        return KHONG_SO, "câu nêu nhiều cung"
    if RE_KHAC_THANG.search(re.sub(f"[{CAN}][{CHI}][年月日时]", "", cau)):
        return KHONG_SO, "câu xét vượng suy theo giờ / ngày / năm / nhân nguyên, không theo tháng lập bàn"
    th = b["thang"][1]
    vuong = bool(ten & {"旺", "相"})

    def cung_ok(p):
        """Cung p ở bậc sách ghi: theo 5 khí của tháng, hoặc cung có chi tháng (当令)."""
        return L.vuong_suy_thang(L.HANH_CUNG[p], th) in ten or (vuong and th in L.CUNG_CHI[p])

    if lop == "sao":
        if len(d["sao"]) != 1:
            return KHONG_SO, "không đọc được một sao"
        p = _cung_sao(bn, d["sao"][0])
        if cg and p not in cg:
            return LECH, f"máy: sao {d['sao'][0]} ở cung {p}"
        co = _co(tt, p, ten, ("sao",), d["sao"][0])
        if co:
            return KHOP, " + ".join(sorted({t.ghi_chu for t in co}))
        return LECH, f"máy: sao {d['sao'][0]} ở cung {p}: " + ", ".join(
            f"{t.ten} {t.ghi_chu}" for t in tt[p] if t.doi_tuong == "sao:" + d["sao"][0] and t.quy_tac.startswith("L3D-VS"))
    if lop == "mon":
        mon = _mon_cua_dong(r, d, bn)
        if len(mon) != 1:
            return KHONG_SO, "không đọc được một môn"
        p = _cung_mon(bn, mon[0])
        if _co(tt, p, ten, ("mon",), mon[0], "L3D-VS"):
            return KHOP, "theo tháng"
        if vuong and L.mon_cung(mon[0], p) in ("宫生门", "比和"):
            return KHOP, "đắc địa: môn được cung sinh hoặc tỷ hòa"
        return LECH, (f"máy: {mon[0]}门 ở cung {p} ({L.mon_cung(mon[0], p)}), tháng {b['thang']} là "
                      + L.vuong_suy_thang(L.HANH_MON_8[mon[0]], th))
    if lop == "cung":
        if len(cg) != 1:
            return KHONG_SO, "câu không nêu cung"
        if cung_ok(cg[0]):
            return KHOP, "theo tháng (5 khí hoặc cung có chi tháng)"
        return LECH, f"máy: cung {cg[0]} tháng {b['thang']} là " + L.vuong_suy_thang(L.HANH_CUNG[cg[0]], th)
    if lop == "than":
        if len(d["than"]) != 1:
            return KHONG_SO, "không đọc được một thần"
        p = next(q for q in L.VONG_8 if bn[q].thien_than == d["than"][0])
        if _co(tt, p, ten, ("than",), d["than"][0]):
            return KHOP, "theo tháng"
        if cung_ok(p):
            return KHOP, "theo vượng suy của cung thần đứng"
        return LECH, "máy: thần " + d["than"][0] + " tháng " + b["thang"] + " là " + next(t.ten for t in tt[p] if t.lop == "than")
    if lop in ("thien_can?", "thien_can", "dia_can"):
        ds = _tim_can(r, d, bn, cg)
        if len(d["can"]) != 1 or not ds:
            return KHONG_SO, "không đọc được một can ở cung sách ghi"
        nhom = {"旺相"} if vuong else {"休囚"}
        cach = []
        for lp, can, p in ds:
            if _co(tt, p, ten, (lp,), can, "L3D-VS"):
                cach.append("theo tháng")
            if _co(tt, p, nhom, (lp,), can, "L3D-TS-03"):
                cach.append("theo trường sinh ở cung")
            if _co(tt, p, [x for x in L.TRUONG_SINH_12 if x in r["trang_thai"]], (lp,), can, "L3D-TS-02"):
                cach.append("tên trạng thái trường sinh")
            if cung_ok(p):
                cach.append("theo vượng suy của cung can đứng")
        if cach:
            return KHOP, " + ".join(dict.fromkeys(cach))
        return LECH, "máy: can và cung can đứng đều không ở bậc sách ghi"
    return KHONG_SO, "đối tượng là ngũ hành, địa chi hoặc nhiều thứ gộp (lớp `khac`)"


def so_ngam(r, d, b, bn, tt, cg):
    ten = "伏吟" if r["loai"] == "phuc_ngam" else "反吟"
    ca_ban = tt.phuc_ngam if ten == "伏吟" else tt.phan_ngam
    lop, dt = r["lop"], r["doi_tuong"]
    if lop in ("ca_ban", "sao", "mon") and not cg:
        can = set()
        if lop == "sao" or "星" in dt:
            can.add("sao")
        if lop == "mon" or "门" in dt:
            can.add("mon")
        if not can:                       # 全局, 大局…: sách không nói phần nào → ít nhất một phần
            return (KHOP, "phần " + ", ".join(sorted(ca_ban))) if ca_ban else (LECH, f"máy: bàn không {ten} phần nào")
        return (KHOP, "") if can <= ca_ban else (LECH, f"máy: phần {ten} cả bàn là {sorted(ca_ban) or 'không có'}")
    if lop in ("sao", "mon"):
        xs = d["sao"] if lop == "sao" else _mon_cua_dong(r, d, bn)
        if not xs:
            ok = all(_co(tt, p, (ten,), (lop,), None, "L3D-PP") for p in cg)
        else:                              # mỗi sao / môn xét ở cung nó đứng; cung đó phải thuộc các cung sách ghi
            vt = [(_cung_sao if lop == "sao" else _cung_mon)(bn, x) for x in xs]
            ok = all(p in cg and _co(tt, p, (ten,), (lop,), x, "L3D-PP") for x, p in zip(xs, vt))
        return (KHOP, "") if ok else (LECH, f"máy: {lop} {'、'.join(xs)} không {ten} ở cung {cg}")
    if lop in ("thien_can?", "thien_can"):
        ds = [x for x in _tim_can(r, d, bn, cg) if x[0] == "can"]
        if not ds:
            return (KHOP, "sao " + ten + " cả bàn") if not d["can"] and "sao" in ca_ban else \
                (KHONG_SO, "không đọc được can ở cung sách ghi")
        co = [t for _, can, p in ds for t in _co(tt, p, (ten,), ("can",), can)]
        return (KHOP, "") if co else (LECH, f"máy: can không {ten} ở cung đó")
    return KHONG_SO, "đối tượng ngoài sao, môn, can (thần không xét phục / phản ngâm)"


SO = {"tuan_khong": so_tuan_khong, "ma_tinh": so_ma_tinh, "noi_ngoai": so_noi_ngoai, "mon_buc": so_mon, "mon_che": so_mon,
      "nhap_mo": so_nhap_mo, "kich_hinh": so_kich_hinh, "tam_ky_thu_che": so_tam_ky_thu_che, "truong_sinh": so_truong_sinh,
      "vuong_suy": so_vuong_suy, "phuc_ngam": so_ngam, "phan_ngam": so_ngam}


def so_dong(r: dict) -> tuple:
    """(kết quả, ghi chú) của một dòng đáp án tầng L3."""
    if r["ma_lech"] in MA_LECH_BO:
        return KHONG_SO, f"dòng có mã lệch `{r['ma_lech']}`"
    b = BAN_CSV[r["ban"]]
    if b["khong_dung"].startswith("tat_ca"):
        return KHONG_SO, "bàn đánh dấu tat_ca"
    bn, tt = ban_va_trang_thai(r["ban"])
    return SO[r["loai"]](r, doc(r["doi_tuong"], r["lop"], b), b, bn, tt, doc_cung(r["cung"]))

# -*- coding: utf-8 -*-
"""Bảng nguyên lý 3 trục cho mọi vai ba hệ — BẢN THỬ (ke-hoach/KE_HOACH_NGUYEN_LY_3_TRUC.md, bước 0; phiên 34, 11/12/2026).

Chưa đổi cách luận: chỉ ĐỌC quy_tac_L5.csv, cuc_tinh_vai.csv, van-ban-sach/; ghi quy-tac/nguyen_ly_vai.csv.
Bản 2 (cùng phiên) sửa theo kiểm toán Gemini + phản biện Sonnet (bao-cao/kiem-toan-ai/2026-12-11-nguyen-ly-3-truc/QUYET_DINH.md).

Ba trục (định nghĩa + nguồn ở kế hoạch mục 1):
  1. là ai / cái gì (t1)
  2. chủ / khách (t2) theo QUY ƯỚC DỰ ÁN (anh Dũng chốt 11/12/2026): bên phải di chuyển đến chỗ bên kia = khách. Sách liệt kê nhiều cách
     song song (CQ tr.pdf 26–27 「或以…或以…」; TKCM tr.pdf 171 ①–④; MP-LD tr.pdf 8 định theo bàn) — quy ước chọn một cách làm trục chính.
     Trục phụ tiên – hậu (th); cột đối chiếu (dc): chủ / khách theo tầng bàn của ký hiệu (lệ thiên bàn khách / địa bàn chủ, hoặc lệ cung –
     môn sao CQ tr.pdf 220).
  3. bên được xét lợi hại (t3), phía người hỏi; chữ 体 / 用 chỉ dùng ở mục DT-QM (CQ tr.pdf 55). Thuộc tính t3_loai_phan (NL-2 A, anh
     Dũng duyệt 11/12/2026): câu phán của mục nói LỢI – HẠI (thắng thua, được mất) hay THÀNH SỰ (bên kia có đến / việc có thành không).
     Ở loại thành sự, "ta sinh bên kia" là kéo bên kia đến, không coi là hao (CQ 占请客 「天乙所乘之宫来生值符之宫者，必来」).
     Bước 3–4 C4 (anh Dũng chốt A 18/12/2026): nhãn thành sự KHÔNG cho suy chung «ta sinh bên kia = thành» — chiều sinh khắc theo câu
     sách từng mục (占入山访道 chỉ thầy sinh ta mới thành; 占退役 quan sinh ta là không cho thôi).

Mỗi trục: giá trị · can_cu (loại căn cứ) · nguon (sách + tr.pdf + câu 「」). trang_thai: may_dien (máy điền từ bảng sẵn có) / soat_tay
(đã đọc câu sách từng giá trị; dữ liệu ở quy-tac/nguyen_ly_soat_tay.json).

    python ma-nguon/cong_cu/lap_nguyen_ly_vai.py          # ghi bảng (chạy từ gốc dự án)
    python ma-nguon/cong_cu/lap_nguyen_ly_vai.py --kiem   # chỉ in thống kê
"""
import csv
import io
import itertools
import functools
import json
import re
import sys
from collections import Counter
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
TEP = GOC / "quy-tac" / "nguyen_ly_vai.csv"
COT = ["he", "ma_muc", "phia", "vai", "truong_phai",
       "t1_la_ai", "t1_can_cu", "t1_nguon",
       "t2_chu_khach", "t2_can_cu", "t2_nguon",
       "th_tien_hau", "th_nguon",
       "dc_theo_ky_hieu", "dc_nguon",
       "t3_ben_xet", "t3_can_cu", "t3_nguon", "t3_loai_phan",
       "ngoai_le", "trang_thai", "ghi_chu"]

T2 = ("chu", "khach", "khong_ap", "sach_khong_dinh", "chua_xet")
# dong: câu sách tả ai đến chỗ ai (vd 「如有人来求我」, 「往借」, 「讨欠之人」); dong_suy: Claude suy, sách không tả;
# ten_vai_sach: sách gọi thẳng 主 / 客; quyet_dinh_du_an: anh Dũng chốt (ngày ghi ở nguồn)
T2_CC = ("ten_vai_sach", "dong", "dong_suy", "quyet_dinh_du_an", "khong_ap_vat", "sach_khong_dinh", "chua_xet")
T2_HOP = {"chu": ("ten_vai_sach", "dong", "dong_suy", "quyet_dinh_du_an"), "khach": ("ten_vai_sach", "dong", "dong_suy", "quyet_dinh_du_an"),
          "khong_ap": ("khong_ap_vat",), "sach_khong_dinh": ("sach_khong_dinh",), "chua_xet": ("chua_xet",)}
TH = ("tien", "hau", "khong_ro")
DC = ("chu", "khach", "khong_ap")
T3 = ("ta", "phe_ta", "ben_kia", "doi_tuong_cau", "trung_gian", "khong_xet")
# cau_khoa_muc: câu khóa của dòng định vai cả mục (máy điền; có khi không nhắc vai này)
T1_CC = ("cau_dinh_vai", "cau_khoa_muc", "chu_giai", "quyet_dinh_du_an", "suy", "ten_muc")
# chi_cau_dinh_vai: sách có câu định vai nhưng chưa trích câu phán riêng cho vai này
T3_CC = ("cau_phan", "cau_phan_nguoi_giang", "chi_cau_dinh_vai", "sach_khong_phan", "gan_sd1")
CUC_T3 = {"ta": "ta", "phe_ta": "phe_ta", "thuoc": "phe_ta", "mong_hop": "ben_kia", "doi": "ben_kia", "muc_tieu": "ben_kia",
          "mong_dat": "doi_tuong_cau", "trong_tai": "trung_gian", "trung": "khong_xet"}
# Loại câu phán (NL-2 A): loi_hai · thanh_su · chua_xet (máy chưa xét; mục khác xét ở bước 2 khi soát lô).
LOAI_PHAN = ("loi_hai", "thanh_su", "chua_xet")
# Mục đã định loại (theo mục: mọi vai của mục cùng một câu phán): khóa loai_phan + loai_phan_nguon từng mục trong
# quy-tac/nguyen_ly_soat_tay.json; LOAI_PHAN_DUYET sinh từ tệp đó (dưới, cùng SOAT). Đã duyệt NL-2 A: 请客 DT-QK, Minh Pháp 来人 MP-LR.
SACH_PHAI = {"PB": ("CQ", "BTDT"), "DB": ("TKCM", "KNCM"), "MP": ("MP-LD", "MP-TXL", "MP-CB", "XY-T", "XY-H")}

QU = "quy ước dự án: anh Dũng chốt 11/12/2026 'động' = bên phải di chuyển đến chỗ bên kia = khách"
# Câu định nghĩa từng trường phái (nguồn cho giá trị máy điền của trục 2 / phụ / đối chiếu) — trích đủ các cách sách liệt kê
DN = {
    "PB": {"t2": f"{QU}. Sách: CQ tr.pdf 26 [in 11] 「或以先动为客，后动为主，或以动者为客，静者为主。或以先声为客，后声为主；或以天盘为客，地盘为主」",
           "th": "CQ tr.pdf 26 [in 11] 「或以先动为客，后动为主，或以动者为客，静者为主。或以先声为客，后声为主；或以天盘为客，地盘为主」",
           "dc": "CQ tr.pdf 26 [in 11] 「或以天盘为客，地盘为主」"},
    "DB": {"t2": f"{QU}. Sách: TKCM tr.pdf 171 [in 151] 「①从动静来说，动者为客，静者为主」 (cùng ② tiên – hậu, ③ 「积极主动为客，消极被动者为主」, ④ thiên – địa bàn)",
           "th": "TKCM tr.pdf 171 [in 151] 「②从行动先后来说，先动者为客，后动者为主」",
           "dc": "TKCM tr.pdf 171 [in 151] 「天盘九星随时辰运转，所以天盘为客；地盘在某局六十个时辰中不动，所以地盘为主」"},
    "MP": {"t2": f"{QU}. Sách: MP-LD tr.pdf 8 [in 8] 「用主用客非似此，地盘地乙是主司」 (MP-LD định chủ khách theo bàn, chưa thấy câu động / tĩnh)",
           "th": f"{QU} (MP-LD chưa thấy câu tiên – hậu)",
           "dc": "MP-LD tr.pdf 8 [in 8] 「地盘地乙是主司。天盘值符天乙名，九宫以斯为客基」"},
    "XY": {"t2": f"{QU} (XY-H chưa thấy câu định chủ khách)",
           "th": f"{QU} (XY-H chưa thấy câu tiên – hậu)",
           "dc": "XY-H chưa thấy câu định chủ khách theo bàn: không mượn MP-LD tr.pdf 8 「天盘值符天乙名」"},
}


def _ky_hieu_vai(noi_dung: str) -> dict:
    """「Vai: a = x; b = y. …」 → {a: x}. Dừng ở dấu chấm + cách đầu tiên (giá trị ký hiệu không có ". ")."""
    m = re.search(r"Vai: (.*?)(?:\. |\.$|$)", noi_dung)
    if not m:
        return {}
    ra = {}
    for p in m.group(1).split("; "):
        if " = " in p:
            a, b = p.split(" = ", 1)
            ra[a.strip()] = b.strip()
    return ra


def _dong_vai(he: str, ma_muc: str, nguon: str, l5: dict):
    if he == "PB":
        r = l5.get(ma_muc)
    elif he == "DB":
        r = l5.get("L5D-" + ma_muc[3:] + "-00")
    else:
        m = re.search(r"\((L5M-[A-Z]+-\d+)\)", nguon)
        r = l5.get(m.group(1)) if m else None
    return r


def _nguon_dong(r: dict) -> str:
    return f"{r['sach']} {r['vi_tri']} [in {r['trang_in']}] 「{r['khoa_tra']}」"


def _phai_dn(he: str, nguon: str) -> str:
    return "XY" if he == "MP" and nguon.startswith("XY") else he


def _dc(phai: str, ky: str) -> str:
    """Đối chiếu: lệ thiên bàn khách / địa bàn chủ áp lên TẦNG BÀN của ký hiệu (không xét việc). Không rõ tầng → khong_ap."""
    if not ky:
        return "khong_ap"
    if phai == "XY":
        return "khong_ap"
    if phai == "MP":
        if "地乙" in ky:
            return "chu"
        if "天乙" in ky or "值符" in ky:
            return "khach"          # MP-LD tr.pdf 8 「天盘值符天乙名…为客基」
        return "khong_ap"
    if phai == "DB" and ky.startswith("天乙"):
        return "chu"               # TKCM: 天乙 = 「值符下临地盘之星」
    sao_thien = ky.startswith("sao:") or (ky.startswith("@") and ky.endswith("星"))   # sao:X hoặc sao tra theo vị trí (@生门星, @庚星…)
    if phai == "DB" and sao_thien and "/" not in ky and "地" not in ky and "@địa" not in ky:   # tầng ghi rõ địa bàn xét ở dưới (chủ)
        # bước 4 (4): sao không ghi tầng của Dương Bàn là sao thiên bàn (chuyển theo giờ) → khách — TKCM tr.pdf 171 [in 151]
        # 「④从奇门活盘来分，天盘九星随时辰运转，所以天盘为客；地盘在某局六十个时辰中不动，所以地盘为主」 (kể cả Thiên Cầm: mục giữ thành
        # 「天禽落宫得休、生、杜、景四门」 — theo thiên bàn); sao ghi rõ địa bàn (「地盘…」) đã là chủ ở dưới. Anh Dũng duyệt gộp (đổi thước đo).
        return "khach"
    # PB: 天乙 theo V29 là Trực Sử (không thuộc thiên / địa bàn) → khong_ap; mục có chú riêng ghi đè ở SOAT
    if ky.startswith(("sao_dia", "dia_can", "can_dia_tai", "地盘")) or "@địa" in ky:
        return "chu"
    if ky.startswith(("值符", "sao_tai", "can_tai")) or "@thiên" in ky:
        return "khach"
    return "khong_ap"


# ----------------------------------------------------------------------------------------------------------------------------------
# SOÁT TAY: dữ liệu ở quy-tac/nguyen_ly_soat_tay.json (bước 2 tách khỏi mã; trước 11/12/2026 phiên 37 là bảng SOAT viết trong tệp này).
# Mỗi vai: t1, t1cc, t1n · t2, t2cc, t2n · th, thn · t3, t3n, t3cc · nl · gc · dc. t3 = "phia": ta nếu vai là phía người dùng chọn
# (cuc_tinh = ta), còn lại theo cuc_tinh — nguồn vẫn là câu phán ghi tay. t3 = "phia_chu": vai thuộc phía chủ (ta khi người hỏi chọn
# phía 主, ben_kia khi chọn phía 客) — dùng khi sách gắn vai với phía chủ mà cực tính SD-1 không tách phía (lô 11 占胜败 日干). t3cc cau_phan tự đổi sang chi_cau_dinh_vai khi nguồn trục 3
# chỉ là câu định vai (trùng nguồn trục 1). dc = [giá trị, nguồn] ghi đè cột đối chiếu khi mục có chú riêng về tầng bàn.
# Chữ trích theo bản chữ đã soát ảnh; chỗ ảnh khác OCR ghi theo ảnh, có trong SUA_OCR để máy đối được với bản chữ.
TEP_SOAT = GOC / "quy-tac" / "nguyen_ly_soat_tay.json"
KHOA_VAI = ("t1", "t1cc", "t1n", "t2", "t2cc", "t2n", "th", "thn", "t3", "t3n", "t3cc", "nl", "gc", "dc")


def doc_soat(tep: Path = TEP_SOAT):
    """→ (SOAT {(he, ma_muc): {vai: dict}}, LOAI_PHAN_DUYET {(he, ma_muc): loại}). Thiếu / thừa khóa vai thì báo lỗi ngay."""
    with open(tep, encoding="utf-8") as f:
        du = json.load(f)
    soat, loai = {}, {}
    for k, m in du["muc"].items():
        he, mm = k.split(" ", 1)
        vs = {}
        for v, s in m["vai"].items():
            if set(s) != set(KHOA_VAI):
                raise ValueError(f"{k} {v}: khóa vai sai {sorted(set(s) ^ set(KHOA_VAI))}")
            vs[v] = dict(s, dc=tuple(s["dc"]) if s["dc"] else None)
        soat[(he, mm)] = vs
        if m["loai_phan"] != "chua_xet":
            loai[(he, mm)] = m["loai_phan"]
    return soat, loai


@functools.cache
def _soat() -> tuple:
    """Đọc dữ liệu soát tay ở lần dùng đầu, không phải lúc import: bản xuất công khai không có tệp này mà vẫn nạp được mô-đun."""
    return doc_soat()


def __getattr__(ten):   # NL.SOAT, NL.LOAI_PHAN_DUYET (PEP 562)
    if ten in ("SOAT", "LOAI_PHAN_DUYET"):
        return _soat()[ten == "LOAI_PHAN_DUYET"]
    raise AttributeError(f"module {__name__!r} has no attribute {ten!r}")


# Chỗ ảnh trang khác bản chữ OCR: chữ trích theo ảnh → chữ trong bản chữ (để máy đối câu trích với van-ban-sach)
SUA_OCR = {"若时干在外": "若时在外", "休囚": "休因", "入地盘墓": "人地盘墓", "吝涩": "各涩",
           "盘诘": "盘语", "壬": "王", "预测": "预測", "宜详察焉": "宜详察為",
           "以值符为吏部": "以值符为更部",   # CQ tr.pdf 49 ảnh 吏部 (OCR 更部), lô 2 bước 2
           "杜门受克": "柱门受克", "降罢，仍招罪戾": "降黑，仍招罪庆",   # CQ tr.pdf 49 ảnh 杜 / 罢 / 戾 (đối ảnh 220 dpi phiên 38)
           # CQ tr.pdf 53–55 (lô 3 bước 2, đối ảnh 220 dpi phiên 40): ảnh 干 / 旱 / 猖 / 入 / 凶 / 干 / 干. Bản chữ OCR mất chữ 凶
           # cuối câu 「…主大凶」 (in 「主大。」) nên cặp đó bỏ 凶 ở vế OCR
           "出行谋干之人": "出行谋千之人", "来冲克日干，主大凶": "来冲克日于，主大",
           "凶门凶格来冲克日干": "凶门凶格来冲克日于","水旱二路": "水早二路",
           "旱路吉": "早路吉", "白虎猖狂": "白虎猬狂", "忌太白入荧": "忌太白人荧", "荧入太白": "荧人太白",
           "凶则俱凶": "凶则俱区", "年命日干落于休": "年命日千落于休", "庚上乘之干定之": "庚上乘之千定之",
           "乘凶神凶格，来克日干宫": "乘神凶格，来克日干宫", "螣蛇夭矫，主凶": "騰蛇天矫，主凶", "震、巽四宫": "震、翼四宫",
           # CQ tr.pdf 56–59 (lô 4 bước 2, đối ảnh 220 dpi phiên 41): ảnh 干 / 宫 / 人墓 (in sai, OCR 入墓) / 凶 / 讹 / 戾 / 矢 / 申 / 艮 / 巽
           "以日干落宫为我，时干落宫为他": "以日于落宫为我，时干落宫为他", "若日干落宫生时干": "若日干落官生时干",
           "若开门人墓": "若开门入墓", "丁奇、年命日干不得": "丁奇、年命日千不得", "休门乘凶神凶格冲克": "休门乘神凶格冲克",
           "空亡、人墓，必犯": "空亡、入墓，必犯", "必讹字迹": "必字迹", "人墓者，亦不中": "入墓者，亦不中",
           "返吟、人墓者，不中": "返吟、入墓者，不中", "且遭罪戾": "且遭罪房", "甲申庚为矢": "甲申庚为",
           "甲戊己、甲申庚": "甲戊己、甲电庚", "庚落艮": "庚落良", "巽、震、坤、兑，矢落两旁": "翼震、坤、兑，失落两旁",
           "计中几矢": "计中几失",
           # CQ tr.pdf 50–52 (bổ sung vế theo kiểm toán Gemini lô 1, đối ảnh 220 dpi phiên 41): ảnh 干 / 人墓 (OCR 入墓) / 谒 / 羞
           "之年干日干": "之年千日干", "若天辅人墓，宾凶；开门人墓": "若天辅入墓，宾凶；开门入墓", "来生日干，必得": "来生日，必得",
           "若日干不得旺相": "若日千不得旺相", "谒武官": "渴武官", "枉惹羞辱": "枉惹差辱",
           # CQ tr.pdf 59–63 (lô 5 bước 2, đối ảnh 220 dpi phiên 41): ảnh 凶 / 巽 / 干 / 人墓 (OCR 入墓, 2 chỗ) / 良 / 骡 / 庚 / 赂
           "得凶星凶格者": "得区星凶格者", "落震、巽二宫": "落震、翼二宫", "又看日干带死囚": "又看日于带死囚",
           "人墓者亦死": "入墓者亦死", "不论庸医、良医": "不论庸医、艮医", "骡、驴": "骤、驴", "总以庚格主之": "总以康格主之",
           "必受其赂": "必受其略", "时干人墓者，必死": "时干入墓者，必死",
           # CQ tr.pdf 63–65 (lô 6 bước 2, đối ảnh 220 dpi phiên 41): ảnh 悖 / 壬 / 螣蛇 / 人墓 (OCR 入墓) / 恕 / 二门 / 恳 / 甲 / 癸 / 囚 / 竟 / 怜悯 / 宥
           "或狂悖架捏之词": "或狂架捏之词", "以甲辰壬、螣蛇推之": "以甲辰王、騰蛇推之", "值符落宫下临甲辰壬、螣蛇": "值符落宫下临甲辰王、蛇",
           "下临甲辰壬、螣蛇，主被告": "下临甲辰王、腾蛇，主被告", "下临甲辰壬、螣蛇，主问官": "下临甲辰王、腾蛇，主问官",
           "甲辰壬、螣蛇落空亡": "甲辰王、騰蛇落空亡", "开门人墓，问官糊涂": "开门入墓，问官糊涂",
           "若庚金人墓及落空亡之宫，官恕不责": "若庚金入墓及落空亡之宫官不责", "如景、惊二门乘旺相气": "如景、惊一门乘旺相气",
           "主情词恳切": "主情词切", "开门人墓及落空亡者": "开门入墓及落空亡者",
           "以甲午辛为罪人，辛为天狱，壬为地牢，癸为地网": "以电午辛为罪人，辛为天狱，王为地牢，突为地网", "甲午辛者，主囚禁": "甲午辛者主因禁",
           "下临地盘壬、癸者": "下临地盘王一癸者", "竟作狱底": "竞作狱底", "问官怜悯": "问官岭恼", "有罪赦宥": "有罪赦有",
           # CQ tr.pdf 66–68 (lô 7 bước 2, đối ảnh 220 dpi phiên 42): ảnh 凶 (OCR rớt / 区) / 巽 / 螣蛇 (OCR rớt 螣 / 腾蛇) / 入 / 庚
           "方免凶灾": "方免灾", "若同震、巽二宫": "若同震、翼二宫", "在艮、离二宫，网高": "在良、离二宫，网高", "凶格则有凶信": "凶格则有区信", "凶格者凶，各以八门": "凶格者区，各以八门",
           "其法专看螣蛇，及所乘": "其法专看蛇，及所乘", "其法专看螣蛇所乘天盘": "其法专看腾蛇所乘天盘",
           "天地二盘乘凶门凶格，子母俱凶": "天地二盘乘区门凶格，子母俱区", "丁入空陷": "丁人空陷", "如庚之落宫生丁奇": "如康之落宫生丁奇",
           # CQ tr.pdf 68–70 (lô 8 bước 2, đối ảnh 220 dpi phiên 43): ảnh 螣蛇夭矫 / 弑 / 淫 (OCR rớt) / 入 / 惰 / 庸 (OCR rớt) / 干 / 壬 /
           # 壅 / 孽 / 庚 / 虽 / 荳 (OCR rớt) / 荞 / 三 / 入 (OCR rớt) / 歉 / 癸 / 旱 / 冰雹 (OCR rớt 雹) / 凶 (OCR 区)
           "螣蛇夭矫者，病亡": "騰蛇天矫者，病亡", "定然弑主": "定然斌主",
           "淫乱污主；荧入太白者，主懒惰昏庸": "乱污主：荧人太白者，主懒情昏", "以岁干所乘之宫": "以岁千所乘之宫",
           "倘值太白凶格及甲辰壬": "倘值太白凶格及甲辰主", "主河水壅泛涨": "主河水雍泛涨",
           "再有甲辰壬带螣蛇，主孽龙舞水为害": "再有甲辰王带騰蛇，主荤龙舞水为害",
           "休门不乘庚格与甲辰壬者，水虽旺不出岸": "休门不乘康格与甲辰王者水量旺不出岸",
           "天蓬为荳田。死门、天芮为荞麦": "天蓬为田。死门、天芮为养麦", "带三奇，大收": "带二奇，大收",
           "或值凶亡、入墓而得凶格，歉收": "或值凶亡，墓而得凶格，款收", "天辅为风伯，螣蛇为电光": "天辅为风伯，腾蛇为电光",
           "带甲寅癸，下临": "带甲寅突，下临", "下临地盘螣蛇，主闪电。乘伤门，临地盘螣蛇": "下临地盘腾蛇，主闪电。乘伤门，临地盘腾蛇",
           "而见螣蛇者，主现虹霓": "而见腾蛇者，主现虹霓", "下临地盘螣蛇，主闪电": "下临地盘腾蛇，主闪电", "主久旱不雨": "主久早不雨", "白入荧，主冰雹": "白人荧，主冰",
           "荧入白，主晴": "荧人白，主晴", "各以落宫所得之干以定其期": "各以落宫所得之千以定其期", "乘壬癸二干到兑": "乘王癸二千到兑", "天柱星乘壬、癸二干到乾": "天柱星乘王，癸二千到乾",
           "若带凶神凶格克年命日干者，凶。乘雀投江、蛇夭矫者，大凶": "若带区神凶格克年命日干者区乘雀投江蛇天矫者大区",
           # CQ tr.pdf 71–73 (lô 9 bước 2, đối ảnh 220 dpi phiên 45): ảnh 旱 / 冰雹 (OCR rớt 雹) / 壬 (OCR 王) / 螣 / 巽 / 入 / 猖 / 夭 /
           # 强祈祷…灾殃 (OCR rớt 祷 / 殃) / 癸 (OCR 突 / 奖 / 笑) / 二局 / 蓬 (chú ①) / 干 (OCR 千) / 入四墓 + 藏匿 / 骡 / 圃 (OCR rớt) /
           # 人墓 (in sai, OCR 入墓)
           "见火则亢旱": "见火则亢早", "见金冰雹兵戈": "见金冰兵戈", "甲辰壬为龙神": "甲辰王为龙神", "甲辰壬临离宫": "甲辰王临离宫",
           "乘甲辰壬于中宫": "乘甲辰王于中宫", "又甲辰壬加震宫下临地盘螣蛇": "又甲辰王加震宫下临地盘腾蛇",
           "若甲辰壬落乾、坤、艮、巽宫": "若甲辰王落乾、坤、艮、翼宫", "再看太白入荧，主冰雹；白虎猖狂": "再看太白人荧，主冰苞：白虎猬狂",
           "蛇夭矫虹霓见": "蛇天矫虹霓见", "强祈祷，必有灾殃": "强祈，必有灾",
           "金星及壬、癸、休门飞临阴宫，二局": "金星及王、突、休门飞临阴宫，三局", "若壬癸及申子辰日时": "若王癸及申子辰日时",
           "蓬任冲辅为阳星": "莲任冲辅为阳星", "此时六癸加于": "此时六奖加于", "或上干克下干": "或上干克下千",
           "须从天上六癸所加": "须从天上六突所加", "若六癸与时宫比和": "若六笑与时宫比和", "之干入四墓者，有人藏匿": "之干人四墓者，有人藏暨",
           "以天冲星为骡马驴车": "以天冲星为骤马驴车", "景门所乘之干，为得信": "景门所乘之千，为得信",
           "临震、巽，往茂草、园圃处寻。人墓": "临震、翼，往茂草、园处寻。入墓",
           # CQ tr.pdf 73–75 (lô 10 bước 2, đối ảnh 220 dpi phiên 46): ảnh 艮 / 巽 (OCR 良 / 翼) / 灰烬 / 囿圃 / 落宫 (OCR 落官) /
           # đầu trang chen 「奇门旨归卷十三」 / 二盘 (OCR 一盘) / 日干落宫 (OCR thừa 千) / 克时干…遇三奇 (OCR 时千, rớt 三) / 克日干 /
           # 无奇则凶 (OCR rớt 凶)
           "在艮，赤足白衣": "在良，赤足白衣", "在巽，花衣身长": "在翼，花衣身长", "或灰烬石压土埋": "或灰爆石压土埋",
           "藏于花园囿圃": "藏于花园面圃", "若蓬、元落宫生勾陈": "若蓬、元落官生勾陈",
           "宫捕人受贿，不敢捕": "宫捕人奇门旨归卷十三受贿，不敢捕", "若二盘勾陈与蓬、元同宫": "若一盘勾陈与蓬、元同宫",
           "以伤门落宫并日干落宫": "以伤门落宫并日干千落宫", "如恶星克时干而时干遇三奇并": "如恶星克时千而时干遇奇并",
           "比和亦得。克日干不得": "比和亦得。克日千不得", "无奇则凶。再参以吉凶": "无奇则。再参以吉凶",
           "土亦长生坤申": "土亦长生坤电",   # chú ② CQ tr.pdf 74: ảnh 申 (OCR 电)
           # CQ tr.pdf 46–47, 184–215 (lô 11 bước 2, đối ảnh 220 dpi phiên 47): ảnh 武士 (OCR rớt 士) / 值符宫 (OCR 值符官) / 一去 (OCR
           # rớt 一) / đầu trang chen 「奇门旨归卷六」 / 又…六丙 (OCR 文…六内) / 六庚 (OCR 六康) / 入荧, 入境 (ảnh khó phân 入 / 人, OCR 人) /
           # chú ①–④ cuối tr.pdf 46 chen giữa 「虽主贼」 và 「来」 / 螣蛇 (OCR 腾蛇) / 丁加癸凶格 (OCR rớt 凶) / 险兀 (OCR 险元) / đầu trang
           # chen 「奇门旨归卷三十一」 / 遇凶重凶 (OCR 遇区) / 干上 (OCR 于上) / 其凶败不可救矣 (OCR rớt 凶, 矣) / 益凶…减凶 (OCR rớt 凶, 减区)
           "以天冲为武士": "以天冲为武", "及天冲宫生值符宫": "及天冲宫生值符官", "天冲即作值符，一去即为部长": "天冲即作值符，去即为部长",
           "城必破。又看地盘": "城必破奇门旨归卷六又看地盘", "又旺相，有六丙，其城不破": "文旺相，有六内，其城不破",
           "六庚落宫被克者": "六康落宫被克者", "如贼已入境": "如贼已人境",
           "如太白入荧，虽主贼来，若在外界": "如太白人荧，虽主贼原注云，康者兵众，离者中心众攻之，故受攻。可见中五亦有门行到，此不寄之验。"
                                           "即符使之宫。如庚加年千年内方去，月日时仿此。来，若在外界",
           "上临螣蛇，是螣蛇会伤门": "上临腾蛇，是腾蛇会伤门", "系丁加癸凶格": "系丁加癸格", "地势险兀": "地势险元",
           "伏西北方老妇人家": "伏西北方奇门旨归卷三十一老妇人家", "遇凶重凶，为主为客": "遇区重凶，为主为客",
           "若干上之将凶，得支上": "若于上之将凶，得支上", "则其凶败不可救矣": "则其败不可救",
           "凶门有气益凶，无气减凶": "凶门有气益，无气减区",
           # sau kiểm toán Gemini lô 11 (trích đủ vế): ảnh 艮 (OCR rớt) / 年干 (OCR 年千) / 出入 (OCR 出人) / 时干 (OCR 时千) / 丙…壬 (OCR 内…王)
           "以坎、艮、震": "以坎、、震", "如庚加年干年内方去": "如庚加年千年内方去", "则兵马出入切莫": "则兵马出人切莫",
           "又逢时干克日干": "又逢时千克日干", "丙日逢壬时": "内日逢王时",
           # TKCM tr.pdf 186–234 (lô DB-1 bước 2 Dương Bàn, đối ảnh 220 dpi phiên 48): ảnh 日干…时干 (OCR rớt 干 / 时于 / rớt 干) / 日干 (OCR 日于) /
           # 如果 (OCR 如巢) / 己 (OCR 已) / 太岁 (OCR 太罗) / 上司 (OCR 上可) / 戾 (OCR 庆) / 士兵 (OCR 土兵) / 猖 (OCR 猬) / 夭 (OCR 天)
           "又可以日干为母，以时干为子，以时干阴阳": "又可以日为母，以时于为子，以时阴阳", "则以日干为考生；如果是父母": "则以日于为考生；如巢是父母",
           "以甲戌己为弓": "以甲戌已为弓", "太岁来克，上级领导不喜": "太罗来克，上级领导不喜", "值符来克，顶头上司不爱": "值符来克，顶头上可不爱",
           "军队干部和士兵": "军队干部和土兵", "虎猖狂者，则不可退": "虎猬狂者，则不可退", "日干临蛇夭矫": "日干临蛇天矫",
           "还会招来罪戾": "还会招来罪庆",   # TKCM tr.pdf 233 ảnh 戾 (OCR 庆), sau kiểm toán Gemini lô DB-1 (trích trọn vế)
           # TKCM tr.pdf 251–254 (lô DB-2 bước 2 Dương Bàn, đối ảnh 220 dpi phiên 48): ảnh 又 (OCR 文, 3 chỗ) / 甲子戊 (OCR 审子戊) /
           # 孬 (OCR rớt) / 工厂 (OCR 工广) / 日干 (OCR 日千)
           "生门落旺宫、又得奇": "生门落旺宫、文得奇", "又以地盘时干宫的地支": "文以地盘时干宫的地支", "如甲子戊与开门同宫": "如审子戊与开门同宫",
           "生门宫克甲子戊宫，又得凶神": "生门宫克甲子戊宫，文得凶神", "好货孬货终有利": "好货货终有利",
           "工厂、酒店等的代表符号": "工广、酒店等的代表符号", "来生日干宫者，对我方有利": "来生日千宫者，对我方有利",
           "虽然肯借贷": "虽然背借贷", "则物主吝啬，不肯借": "则物主，不背借",   # TKCM tr.pdf 254 ảnh 肯 (OCR 背), 吝啬 (OCR rớt) — sau kiểm toán Gemini lô DB-2
           # TKCM tr.pdf 291–342 (lô DB-3, đối ảnh 220 dpi phiên 49): ảnh 蓬 (OCR 莲) / 猖 (OCR 猬) / 阴日 (OCR rớt 日) / 千 (OCR 干) /
           # 休囚 (OCR rớt 囚) / 奸 (OCR 好) / 藏匿 (OCR rớt) / 尸 (OCR 户) / 壬 (OCR 王) / câu 「另外，古籍中…自首」 (OCR rớt cả dòng)
           "临天蓬、玄武可能被盗": "临天莲、玄武可能被盗", "白虎猖狂凶格": "白虎猬狂凶格", "阴日以庚上之干为归期": "阴以庚上之干为归期",
           "千里之外以天蓬星": "干里之外以天蓬星", "用神休囚无力": "用神休无力", "抢劫杀人、奸情杀人": "抢劫杀人、好情杀人",
           "以杜门落宫为藏匿方向": "以杜门落宫为方向", "发现无名尸首": "发现无名户首", "杜门逢庚、辛、壬、癸": "杜门逢庚、辛、王、癸",
           "另外，古籍中还有“死门加壬，主讼人自讼”和壬临坤宫凶犯自首的经验": "首的经验", "可以找到或自己回来": "可以找到或自已回来",   # tr.pdf 307 ảnh 己
           "阳日看庚下之干为应期": "阳看庚下之干为应期",   # tr.pdf 307 ảnh 阳日 (OCR rớt 日) — sau kiểm toán Gemini lô DB-3
           # TKCM tr.pdf 370–400 (lô DB-4, đối ảnh 220 dpi phiên 50): ảnh 巽 (OCR 翼) / 蓬 (OCR 莲) / 癸 (OCR 葵) / 壅 (OCR 雍) /
           # 干 (OCR 千, 于) / 凶 (OCR rớt) / 一 (OCR rớt)
           "天盘辛落巽": "天盘辛落翼", "再乘玄武、天蓬或白虎": "再乘玄武、天莲或白虎", "以天蓬星为水神": "以天莲星为水神",
           "天柱星乘壬、癸二干": "天柱星乘王、葵二干", "二星乘壬癸到乾": "二星乘王葵到乾", "主河水壅塞": "主河水雍塞",
           "时干临三奇吉门": "时千临三奇吉门", "来生日干宫，也为较好": "来生日于宫，也为较好",
           "如果时干所临有吉有凶": "如果时于所临有吉有", "落一、三、四宫不吉": "落、三、四宫不吉",
           "旺相者为胜，休囚者为负": "旺相者为胜，休因者为负",   # tr.pdf 381: câu trước OCR đúng 「休囚」, câu sau OCR 「休因」
           "天蓬、天柱如果不乘": "天蓮、天柱如果不乘"}   # tr.pdf 392 ảnh 蓬 (OCR 蓮) — sau kiểm toán Gemini lô DB-4
TEP_SACH = {"CQ": "CQ/CQ.md", "BTDT": "BTDT/BTDT.md", "TKCM": "TKCM/TKCM.md", "MP-LD": "MP-LD/MP-LD.md", "MP-TXL": "MP-TXL/MP-TXL.md",
            "XY-H": "XY-H/XY-H.md"}   # lô MP-2: câu Xu Yếu hạ (đối ảnh 220 dpi tr.pdf 19–20, 35–38 khớp bản chữ)


def la_lech(d: dict) -> bool:
    """Trục 2 có chữ sách (không kể dong_suy, quyết định dự án) mà khác cột theo ký hiệu."""
    return (d["t2_chu_khach"] in ("chu", "khach") and d["dc_theo_ky_hieu"] in ("chu", "khach")
            and d["t2_can_cu"] in ("ten_vai_sach", "dong") and d["t2_chu_khach"] != d["dc_theo_ky_hieu"])


# ----------------------------------------------------------------------------------------------------------------------------------
# Máy kiểm (tests/test_nguyen_ly_vai.py gọi; mỗi hàm trả danh sách lỗi)
BAT_BUOC = [c for c in COT if c not in ("ngoai_le", "ghi_chu")]
CHO_PHEP = {"t1_can_cu": T1_CC, "t2_chu_khach": T2, "t2_can_cu": T2_CC, "th_tien_hau": TH, "dc_theo_ky_hieu": DC,
            "t3_ben_xet": T3, "t3_can_cu": T3_CC, "t3_loai_phan": LOAI_PHAN, "trang_thai": ("may_dien", "soat_tay")}
NGUON_COT = ("t1_nguon", "t2_nguon", "th_nguon", "dc_nguon", "t3_nguon")
# 体 / 用 của thể dụng; không tính từ ghép thường (身体, 不用, 用兵, 用神 = dụng thần, 取用)
THE_DUNG = re.compile(r"(?<!身)体|(?<![不取])用(?![神兵])")
MA_NL = re.compile(r"NL-\d+")


def kiem_trong(rows) -> list:
    loi = []
    for i, r in enumerate(rows):
        tag = f"dòng {i + 2} {r.get('ma_muc')} {r.get('vai')}"
        for c in BAT_BUOC:
            if not (r.get(c) or "").strip():
                loi.append(f"{tag}: trống {c}")
        for c, ds in CHO_PHEP.items():
            if r.get(c) and r[c] not in ds:
                loi.append(f"{tag}: {c} = {r[c]} không thuộc danh mục")
        if r.get("t2_chu_khach") in T2_HOP and r.get("t2_can_cu") not in T2_HOP[r["t2_chu_khach"]]:
            loi.append(f"{tag}: t2 = {r['t2_chu_khach']} không đi với căn cứ {r.get('t2_can_cu')}")
        if (r.get("t2_can_cu") or "").startswith("dong") or r.get("t2_can_cu") == "quyet_dinh_du_an":
            if "anh Dũng chốt" not in r.get("t2_nguon", ""):
                loi.append(f"{tag}: t2 theo quy ước di chuyển mà nguồn không ghi quy ước / quyết định của anh Dũng")
    return loi


def _chuan(s: str) -> str:
    return "".join(ch for ch in s if "一" <= ch <= "鿿")


def _van_ban() -> dict:
    ra = {}
    for k, p in TEP_SACH.items():
        f = GOC / "van-ban-sach" / p
        if f.exists():
            with open(f, encoding="utf-8") as fh:
                ra[k] = _chuan(fh.read())
    return ra


def _khop_sua_ocr(d: str, ban: str) -> bool:
    """Câu trích (đã chuẩn hóa) có trong bản chữ sau khi đổi một TỔ HỢP cặp SUA_OCR áp được vào câu không. Thử mọi tổ hợp (không áp
    tất cả một lượt): cặp ngắn của câu khác (vd 「休囚」→「休因」, 「凶格来冲克日干」) không được làm hỏng câu mà OCR đã đúng chỗ đó —
    lỗi va chạm gặp hai lần ở phiên 41 (lô 4, lô 5)."""
    cap = sorted(((_chuan(a), _chuan(b)) for a, b in SUA_OCR.items() if _chuan(a) in d), key=lambda c: -len(c[0]))   # cặp dài áp trước
    if len(cap) > 12:
        raise ValueError(f"quá nhiều cặp SUA_OCR áp vào một câu ({len(cap)}): tách câu trích bằng …")
    for n in range(len(cap) + 1):
        for to_hop in itertools.combinations(cap, n):
            d2 = d
            for a, b in to_hop:
                d2 = d2.replace(a, b)
            if d2 in ban:
                return True
    return False


def kiem_cau_trich(rows, vb: dict) -> list:
    """Mỗi câu 「」 trong nguồn dòng soát tay phải có trong bản chữ của sách được ghi ngay trước nó (đoạn cắt bởi …)."""
    loi = []
    for r in rows:
        if r["trang_thai"] != "soat_tay":
            continue
        for c in NGUON_COT:
            sach = None
            for m in re.finditer(r"(CQ|BTDT|TKCM|KNCM|MP-LD|MP-TXL|XY-[TH])(?![\w-])|「([^」]+)」", r[c]):
                if m.group(1):
                    sach = m.group(1)
                    continue
                cau = m.group(2)
                if sach not in vb:
                    continue
                for doan in cau.split("…"):
                    d = _chuan(doan)
                    if not d or d in vb[sach]:
                        continue
                    if not _khop_sua_ocr(d, vb[sach]):
                        loi.append(f"{r['ma_muc']} {r['vai']}: {c} câu 「{doan}」 không có trong bản chữ {sach}")
    return loi


def kiem_cau_chu_khach_tron(rows) -> list:
    """Câu định chủ – khách CQ tr.pdf 26 (论主客) trích trọn, không lược bằng … (Codex vòng 2 lô 9: 334 dòng lô 1–9 lược vế động – tĩnh).

    Mọi dòng (soát tay và máy điền), mọi cột nguồn: câu 「」 đứng sau 'CQ tr.pdf 26' (kể cả cách ghi 'tr. pdf', 'trang') không được
    có …; câu có một trong ba vế 「先动为客」「动者为客」「先声为客」 phải đúng nguyên câu chuẩn CAU_CHU_KHACH (bốn cách, đến hết câu —
    Codex vòng 2 việc nhỏ trục phụ, Thủy Còi chọn A 16/12/2026): chặn mọi kiểu cắt vế, có hay không để dấu …"""
    loi = []
    for r in rows:
        for c in NGUON_COT:
            for m in re.finditer(r"CQ\s*tr(?:\.\s*pdf|ang)\s*26(?!\d)[^「」]{0,20}「([^」]+)」", r[c]):
                cau = m.group(1)
                if "…" in cau:
                    loi.append(f"{r['ma_muc']} {r['vai']}: {c} câu chủ – khách CQ tr.pdf 26 lược bằng … 「{cau}」")
                elif any(v in cau for v in ("先动为客", "动者为客", "先声为客")) and cau != CAU_CHU_KHACH:
                    loi.append(f"{r['ma_muc']} {r['vai']}: {c} câu chủ – khách CQ tr.pdf 26 không đúng nguyên câu chuẩn 「{cau}」")
    return loi


CAU_CHU_KHACH = "或以先动为客，后动为主，或以动者为客，静者为主。或以先声为客，后声为主；或以天盘为客，地盘为主"   # CQ tr.pdf 26 [in 11] trọn câu


def kiem_cau_chung_tr8(rows) -> list:
    """Theo phiếu bước 4 điểm (5) và bài học phiên 51, chỉ dẫn câu chung
    MP-LD tr.pdf 8 khi câu riêng của sách gốc chưa nêu chiều sinh khắc.
    """
    mau_trich = re.compile(
        r"(?<![\w-])(MP-LD|XY-T|XY-H) tr\.pdf (\d+)(?!\d)(?: \[[^\]]*\])? 「([^」]*)」"
    )
    mau_chieu = re.compile(r"生我|克我|我克|我生|克命|命宫克|生扶|克脱|生命|生年命|克年命|与命相生")
    bang_chu = str.maketrans("尅剋宮與盜", "克克宫与盗")
    loi = []
    for r in rows:
        if r["he"] != "MP":
            continue
        trich = mau_trich.findall(r["t3_nguon"])
        if not any((sach, trang) == ("MP-LD", "8") for sach, trang, _ in trich):
            continue
        for sach, trang, cau in trich:
            if (sach, trang) == ("MP-LD", "8"):
                continue
            cau = cau.translate(bang_chu).replace("生克盗泄", "").replace("生克", "")
            chu_chieu = ", ".join(dict.fromkeys(mau_chieu.findall(cau)))
            if chu_chieu:
                loi.append(
                    f"{r['ma_muc']} {r['vai']}: dẫn câu chung MP-LD tr.pdf 8 mà câu riêng "
                    f"{sach} tr.pdf {trang} đã nêu chiều ({chu_chieu})"
                )
    return loi


def kiem_soat(rows) -> list:
    loi = []
    for r in rows:
        if r["trang_thai"] != "soat_tay":
            continue
        tag = f"{r['ma_muc']} {r['vai']}"
        if r["t2_chu_khach"] == "chua_xet" or r["t2_can_cu"] == "chua_xet":
            loi.append(f"{tag}: soát tay còn chua_xet")
        if r["t3_can_cu"] == "gan_sd1":
            loi.append(f"{tag}: soát tay mà trục 3 còn gan_sd1")
        if r["t3_can_cu"] in ("cau_phan", "cau_phan_nguoi_giang") and r["t3_nguon"] == r["t1_nguon"]:
            loi.append(f"{tag}: trục 3 ghi câu phán mà nguồn trùng câu định vai")
        if r["t3_can_cu"] == "cau_phan_nguoi_giang" and "MP-TXL" not in r["t3_nguon"]:
            loi.append(f"{tag}: cau_phan_nguoi_giang mà nguồn không phải lớp người giảng")
        if r["t3_can_cu"] == "cau_phan" and "MP-TXL" in r["t3_nguon"]:
            loi.append(f"{tag}: lời người giảng MP-TXL ghi như câu sách gốc")
        for c in NGUON_COT:
            v = r[c]
            if c == "th_nguon" and "anh Dũng chốt" in v:      # phái không có câu tiên – hậu: chỉ quy ước dự án
                continue
            if not (re.search(r"「[^」]+」", v) and ("tr.pdf" in v or "§" in v)):
                loi.append(f"{tag}: {c} thiếu sách + tr.pdf / § + câu 「」")
        phai = SACH_PHAI[r["he"]]
        for c in ("t1_nguon", "t3_nguon"):
            if not any(s in r[c] for s in phai):
                loi.append(f"{tag}: {c} không dẫn sách của phái {r['he']}")
    muc = {(r["he"], r["ma_muc"]) for r in rows if r["trang_thai"] == "soat_tay"}
    for r in rows:
        if (r["he"], r["ma_muc"]) in muc and r["trang_thai"] != "soat_tay":
            loi.append(f"{r['ma_muc']} {r['vai']}: mục soát tay nhưng vai này chưa soát")
    co = {(r["he"], r["ma_muc"], r["vai"]) for r in rows}
    for (he, mm), vs in _soat()[0].items():
        for v in vs:
            if (he, mm, v) not in co:
                loi.append(f"SOAT {mm} {v}: không có vai này trong cuc_tinh_vai.csv")
    # Máy tự hạ cau_phan → chi_cau_dinh_vai khi nguồn trục 3 bắt đầu bằng nguồn trục 1: câu phán dài hơn câu định vai mà bị hạ thầm
    # (Gemini bắt 5 dòng lô DB-3, 2 dòng lô DB-4) — bắt buộc tách vế định vai ra nguồn trục 1 hoặc ghi t3cc rõ
    for (he, mm), vs in _soat()[0].items():
        for v, s in vs.items():
            if s["t3cc"] == "cau_phan" and s["t3n"] != s["t1n"] and s["t3n"].startswith(s["t1n"]):
                loi.append(f"SOAT {mm} {v}: nguồn trục 3 bắt đầu bằng câu định vai mà dài hơn — máy sẽ hạ thầm cau_phan; tách vế hoặc ghi t3cc rõ")
    loi += kiem_cau_chu_khach_tron(rows)   # câu chủ – khách CQ tr.pdf 26 trọn câu, mọi dòng (Codex vòng 1 việc nhỏ trục phụ)
    loi += kiem_cau_chung_tr8(rows)
    return loi


def kiem_the_dung(rows) -> list:
    loi = []
    for r in rows:
        if r["ma_muc"] == "DT-QM":
            continue
        for c in ("t1_la_ai", "ghi_chu"):
            ngoai = re.sub(r"「[^」]*」", "", r[c])          # bỏ phần trích sách
            if THE_DUNG.search(ngoai):
                loi.append(f"{r['ma_muc']} {r['vai']}: chữ 体 / 用 trong {c} ngoài mục DT-QM (CQ tr.pdf 55)")
    return loi


def kiem_khoa(rows, ctv) -> list:
    a = Counter((r["he"], r["ma_muc"], r["phia"], r["vai"]) for r in rows)
    b = Counter((r["he"], r["ma_muc"], r["phia"], r["vai"]) for r in ctv)
    loi = [f"thiếu {k}" for k in b - a] + [f"thừa {k}" for k in a - b]
    loi += [f"khóa trùng {k}" for k, n in a.items() if n > 1]
    return loi


def kiem_ngoai_le(rows, van_ban: str) -> list:
    loi = []
    dung = set()
    for r in rows:
        ma = [m for m in r["ngoai_le"].split(";") if m]
        if len(ma) != len(set(ma)) or any(not MA_NL.fullmatch(m) for m in ma):
            loi.append(f"{r['ma_muc']} {r['vai']}: ô ngoai_le sai dạng / trùng: {r['ngoai_le']}")
        dung |= set(ma)
        if ("NL-4" in ma) != la_lech(r):
            loi.append(f"{r['ma_muc']} {r['vai']}: NL-4 phải có khi và chỉ khi trục 2 lệch cột ký hiệu")
    co = set(re.findall(r"^## (NL-\d+)\b", van_ban, re.M))
    loi += [f"{m} không có mục '## {m}' trong 03-ngoai-le.md" for m in sorted(dung - co)]
    loi += [f"{m} có trong 03-ngoai-le.md mà không dòng nào dùng" for m in sorted(co - dung)]
    return loi


def kiem_loai_phan(rows) -> list:
    """NL-2: mục trong LOAI_PHAN_DUYET mang đúng loại; dòng gắn NL-2 phải là thanh_su; máy điền không tự gán loại (chỉ chua_xet)."""
    loi = []
    for r in rows:
        tag = f"{r['ma_muc']} {r['vai']}"
        mong = _soat()[1].get((r["he"], r["ma_muc"]))
        if mong and r["t3_loai_phan"] != mong:
            loi.append(f"{tag}: t3_loai_phan = {r['t3_loai_phan']}, mục đã duyệt là {mong}")
        for ma in ("NL-2", "NL-8"):     # NL-8 A (anh Dũng duyệt 11/12/2026): mục lẫn hai loại xếp theo điều hỏi = thành sự
            if ma in r["ngoai_le"].split(";") and r["t3_loai_phan"] != "thanh_su":
                loi.append(f"{tag}: gắn {ma} mà loại câu phán không phải thanh_su")
        if not mong and r["t3_loai_phan"] != "chua_xet":
            loi.append(f"{tag}: loại câu phán {r['t3_loai_phan']} không có trong LOAI_PHAN_DUYET")
    return loi


def _truong_phai(he: str, nguon: str) -> str:
    if he == "PB":
        return "Phi Bàn · CQ"
    sach = nguon.split(" ")[0]
    return ("Dương Bàn · " if he == "DB" else "Minh Pháp · ") + sach


def dong():
    with open(GOC / "quy-tac" / "cuc_tinh_vai.csv", encoding="utf-8") as f:
        ctv = list(csv.DictReader(f))
    with open(GOC / "quy-tac" / "quy_tac_L5.csv", encoding="utf-8") as f:
        l5 = {r["ma"]: r for r in csv.DictReader(f)}
    ra = []
    for c in ctv:
        he, mm, vai = c["he"], c["ma_muc"], c["vai"]
        phai = _phai_dn(he, c["nguon"])
        dv = _dong_vai(he, mm, c["nguon"], l5)
        kh = _ky_hieu_vai(dv["noi_dung"]) if dv else {}
        ky = kh.get(vai, "")
        d = {"he": he, "ma_muc": mm, "phia": c["phia"], "vai": vai, "truong_phai": _truong_phai(he, c["nguon"])}
        # --- máy điền
        if dv:
            d.update(t1_la_ai=f"{c['ten_vai']} ({ky})" if ky else c["ten_vai"], t1_can_cu="cau_khoa_muc", t1_nguon=_nguon_dong(dv))
        else:
            d.update(t1_la_ai=c["ten_vai"], t1_can_cu="ten_muc", t1_nguon=c["nguon"])
        if not c["ten_vai"]:                      # mục không có vai (vai "-")
            d["t1_la_ai"] = f"(không có vai riêng: {c['ghi_chu'].replace('mục không có vai: ', '')})"
        if vai in ("主", "主队", "原告 (主)", "地乙"):
            d.update(t2_chu_khach="chu", t2_can_cu="ten_vai_sach", t2_nguon=f"{QU}. Sách gọi thẳng 主: {d['t1_nguon']}")
        elif vai in ("客", "客队", "被告 (客)"):
            d.update(t2_chu_khach="khach", t2_can_cu="ten_vai_sach", t2_nguon=f"{QU}. Sách gọi thẳng 客: {d['t1_nguon']}")
        elif c["cuc_tinh"] in ("trung", "mong_dat"):
            d.update(t2_chu_khach="khong_ap", t2_can_cu="khong_ap_vat", t2_nguon=DN[phai]["t2"])
        else:
            d.update(t2_chu_khach="chua_xet", t2_can_cu="chua_xet", t2_nguon=DN[phai]["t2"])
        d.update(th_tien_hau="khong_ro", th_nguon=DN[phai]["th"])
        d.update(dc_theo_ky_hieu=_dc(phai, ky or vai), dc_nguon=DN[phai]["dc"])
        d.update(t3_ben_xet=CUC_T3[c["cuc_tinh"]], t3_can_cu="gan_sd1", t3_nguon=c["nguon"])
        d.update(t3_loai_phan=_soat()[1].get((he, mm), "chua_xet"))
        d.update(ngoai_le="", trang_thai="may_dien", ghi_chu="")
        # --- soát tay
        s = _soat()[0].get((he, mm), {}).get(vai)
        if s:
            if s["t3"] == "phia":
                t3 = CUC_T3[c["cuc_tinh"]]
            elif s["t3"] == "phia_chu":       # vai đứng phía chủ trong mục có hai phía (lô 11 占胜败 日干): theo phía người hỏi chọn
                t3 = "ta" if c["phia"] == "主" else "ben_kia"
            else:
                t3 = s["t3"]
            t3cc = s["t3cc"]
            if t3cc == "cau_phan" and (s["t3n"] == s["t1n"] or s["t3n"].startswith(s["t1n"])):
                t3cc = "chi_cau_dinh_vai"
            d.update(t1_la_ai=s["t1"], t1_can_cu=s["t1cc"], t1_nguon=s["t1n"], t2_chu_khach=s["t2"], t2_can_cu=s["t2cc"],
                     t2_nguon=s["t2n"], th_tien_hau=s["th"], th_nguon=s["thn"], t3_ben_xet=t3, t3_can_cu=t3cc,
                     t3_nguon=s["t3n"], ngoai_le=s["nl"], trang_thai="soat_tay", ghi_chu=s["gc"])
            if s["dc"]:
                d.update(dc_theo_ky_hieu=s["dc"][0], dc_nguon=s["dc"][1])
        if la_lech(d):                             # trục 2 có chữ sách ≠ theo ký hiệu: máy tự gắn NL-4 (SOAT không ghi tay NL-4)
            d["ngoai_le"] = ";".join(x for x in (d["ngoai_le"], "NL-4") if x)
        ra.append(d)
    return ra


def noi_dung(rows=None) -> bytes:
    f = io.StringIO(newline="")
    w = csv.DictWriter(f, COT, lineterminator="\n")
    w.writeheader()
    w.writerows(rows if rows is not None else dong())
    return f.getvalue().encode("utf-8")


def thong_ke(rows) -> str:
    st = Counter(r["trang_thai"] for r in rows)
    ra = [f"Dòng: {len(rows)} · máy điền {st['may_dien']} · soát tay {st['soat_tay']} "
          f"({len({(r['he'], r['ma_muc']) for r in rows if r['trang_thai'] == 'soat_tay'})} mục)"]
    for k in ("t1_can_cu", "t2_chu_khach", "t2_can_cu", "dc_theo_ky_hieu", "th_tien_hau", "t3_ben_xet", "t3_can_cu", "t3_loai_phan",
              "ngoai_le"):
        ra.append(f"{k}: " + ", ".join(f"{a or '-'} {b}" for a, b in Counter(r[k] for r in rows).most_common()))
    lech = sorted({(r["ma_muc"], r["vai"], r["t2_chu_khach"], r["dc_theo_ky_hieu"]) for r in rows if la_lech(r)})
    ra.append(f"Trục 2 (có chữ sách) lệch cột ký hiệu: {len(lech)} vai (đếm một lần mỗi (mục, vai)) — "
              + "; ".join(f"{m} {v} ({a} / ký hiệu {b})" for m, v, a, b in lech))
    nguoc = sorted({(r["ma_muc"], r["vai"]) for r in rows if (r["t2_chu_khach"], r["th_tien_hau"]) in (("chu", "tien"), ("khach", "hau"))})
    ra.append(f"Trục phụ tiên – hậu ngược trục chính: {len(nguoc)} vai — " + "; ".join(f"{m} {v}" for m, v in nguoc))
    with open(GOC / "quy-tac" / "cuc_tinh_vai.csv", encoding="utf-8") as f:
        cuc = {(r["he"], r["ma_muc"], r["phia"], r["vai"]): r["cuc_tinh"] for r in csv.DictReader(f)}
    sd = sorted({(r["ma_muc"], r["vai"], CUC_T3[cuc[(r["he"], r["ma_muc"], r["phia"], r["vai"])]], r["t3_ben_xet"]) for r in rows
                 if r["trang_thai"] == "soat_tay" and CUC_T3[cuc[(r["he"], r["ma_muc"], r["phia"], r["vai"])]] != r["t3_ben_xet"]})
    ra.append(f"Trục 3 soát tay khác cực tính SD-1: {len(sd)} vai — " + "; ".join(f"{m} {v} ({a} → {b})" for m, v, a, b in sd))
    return "\n".join(ra)


if __name__ == "__main__":
    rows = dong()
    if "--kiem" not in sys.argv:
        TEP.write_bytes(noi_dung(rows))
    print(thong_ke(rows))

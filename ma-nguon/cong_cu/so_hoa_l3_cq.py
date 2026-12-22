# -*- coding: utf-8 -*-
"""Số hóa đáp án kiểm thử L3 (trạng thái) Phi Bàn từ Kỳ Môn Chỉ Quy → du-lieu-kiem-thu/CQ_L3_dap_an.csv.

Bốn lớp nguồn (cột lop), theo bài học 04/11 "một sách có nhiều lớp tác giả":
- quy-tac:   bảng, câu quy tắc của sách (trang đã xem ảnh 05/11/2026; bảng quyển 37 đọc thẳng từ văn bản)
- tac-gia:   lời luận của Chu Hạo Văn ở 25 ví dụ quyển 38 (chép tay, nguyên văn)
- hieu-dinh: chú của người hiệu đính
- phan-mem:  dòng đầu và dấu trên bàn do phần mềm Lưu Kim Lượng in (dấu 空/马 chỉ dùng ví dụ 1–5: từ ví dụ 6 bản in
             đánh 空 ở cả 9 cung, 马 ở 4 góc — ảnh tr.pdf 251)

Cột loai cho biết test đọc dòng thế nào (tests/test_l3_trang_thai.py). Cung theo số Lạc Thư.
Script tự kiểm: mỗi nguyên văn phải có trong CQ.md ở đúng trang ("lien" = liền nhau, "roi" = đủ chữ trên trang, khi
OCR rớt chữ), so sau khi bỏ dấu câu và gộp các chữ OCR hay nhầm; mỗi bảng phải đủ số ô. Mã thoát 1 nếu sai.

    python ma-nguon/cong_cu/so_hoa_l3_cq.py
"""
import csv
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
NGUON = GOC / "van-ban-sach" / "CQ" / "CQ.md"
RA = GOC / "du-lieu-kiem-thu" / "CQ_L3_dap_an.csv"
COT = ["ma", "lop", "loai", "vi_du", "cung", "doi_tuong", "vao", "dap_an", "bien_the", "trang_pdf", "trang_in",
       "nguyen_van", "khop", "ghi_chu"]

CHI = "子丑寅卯辰巳午未申酉戌亥"
CUNG = {"坎": 1, "坤": 2, "震": 3, "巽": 4, "中": 5, "乾": 6, "兑": 7, "艮": 8, "离": 9}
LUOI = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]  # vị trí cung trên bàn in (L2-DB-02)
# Chữ OCR hay nhầm ở CQ (so ảnh 05/11): gộp về một chữ ở cả nguyên văn lẫn văn bản trước khi so
NHAM = str.maketrans({"成": "戌", "良": "艮", "翼": "巽", "已": "己", "王": "壬", "突": "癸", "内": "丙", "人": "入",
                      "莲": "蓬", "干": "乾", "官": "宫"})
BO = re.compile(r"<br>|[\s，。、；：！？“”‘’「」『』（）()《》〈〉【】\[\]·…—\-,.;:!?\"'*|<>/#]")


def chuan(s):
    return BO.sub("", s).translate(NHAM)


def doc_trang():
    txt = NGUON.read_text(encoding="utf-8")
    p = re.split(r"<!-- CQ \| trang-pdf (\d+) \| [^>]*-->", txt)
    return {int(p[i]): p[i + 1] for i in range(1, len(p), 2)}


TRANG = doc_trang()
RA_DONG = []


def them(lop, loai, trang_pdf, nguyen_van, dap_an, vi_du="", cung="", doi_tuong="", vao="", bien_the="", ghi_chu=""):
    RA_DONG.append({"lop": lop, "loai": loai, "vi_du": vi_du, "cung": cung, "doi_tuong": doi_tuong, "vao": vao,
                    "dap_an": dap_an, "bien_the": bien_the, "trang_pdf": trang_pdf, "trang_in": trang_pdf - 15,
                    "nguyen_van": nguyen_van, "ghi_chu": ghi_chu})


# ---- lớp quy-tac: bảng, câu quy tắc (nguyên văn theo ảnh) ----
def quy_tac():
    for tuan, khong in [("甲子", "戌亥"), ("甲戌", "申酉"), ("甲申", "午未"), ("甲午", "辰巳"), ("甲辰", "寅卯"), ("甲寅", "子丑")]:
        them("quy-tac", "tuan_khong", 20, f"{tuan}旬中空{khong}", khong, doi_tuong=tuan)
    # Lục nghi kích hình: tr.pdf 39 [in 24] (ảnh) và bài phú tr.pdf 199 [in 184]
    for tuan, nghi, ten, so in [("甲子", "戊", "震", 3), ("甲戌", "己", "坤", 2), ("甲申", "庚", "艮", 8),
                                ("甲午", "辛", "离", 9), ("甲辰", "壬", "巽", 4), ("甲寅", "癸", "巽", 4)]:
        them("quy-tac", "kich_hinh", 39, f"{tuan}临{ten}", so, doi_tuong=nghi)
        them("quy-tac", "kich_hinh", 199, f"{tuan}到{'三二八九四四'['子戌申午辰寅'.index(tuan[1])]}", so, doi_tuong=nghi)
    # Tam kỳ nhập mộ (V26)
    for can, ten, so in [("乙", "坤", 2), ("丙", "乾", 6), ("丁", "艮", 8)]:
        them("quy-tac", "tam_ky_nhap_mo", 39, f"{can}奇临{ten}", so, doi_tuong=can, bien_the="V26=a")
    them("quy-tac", "tam_ky_nhap_mo", 200, "乙奇到坤，丙奇到乾，丁奇到艮", "2", doi_tuong="乙", bien_the="V26=a")
    them("quy-tac", "tam_ky_nhap_mo", 22, "更兼乙奇来临六", "2;6", doi_tuong="乙", bien_the="V26=b",
         ghi_chu="câu ca: 乙 nhập mộ ở cả Khôn (未) lẫn Càn 6")
    them("quy-tac", "tam_ky_nhap_mo", 199, "故乙丙到乾为墓", "6", doi_tuong="乙", bien_the="V26=c",
         ghi_chu="lời chú bài phú: 乙阴木长生在午、墓于戌")
    for gio in ["戊戌", "壬辰", "丙戌", "癸未", "丁丑"]:
        them("quy-tac", "thoi_can_nhap_mo", 40, "戊戌，壬辰，丙戌，癸未，丁丑", "co", doi_tuong=gio)
    them("quy-tac", "thoi_can_nhap_mo", 40, "戊戌，壬辰，丙戌，癸未，丁丑", "khong", doi_tuong="己丑",
         ghi_chu="giờ 己丑 không có trong danh sách")
    for nhom, chi, so in [("休蓬", "辰", 4), ("惊开心柱", "丑", 8), ("伤杜冲辅", "未", 2), ("景英", "戌", 6),
                          ("生死任芮禽", "辰", 4)]:
        for x in nhom:
            them("quy-tac", "tinh_mon_nhap_mo", 40, f"{nhom}入{chi}", so, doi_tuong=x)
    # Bảng vượng tướng hưu tù 4 mùa: tr.pdf 222 [in 207] (ảnh)
    for mua, hang in [("春", "木相火旺水废金囚土休"), ("夏", "火相土旺木废水囚金休"), ("秋", "金相水旺土废火囚木休"),
                      ("冬", "水相木旺金废土囚火休")]:
        for i in range(0, 10, 2):
            them("quy-tac", "vuong_suy_bang", 222, mua + hang, hang[i + 1], doi_tuong=hang[i], vao=mua)
    # Câu ca: ví dụ Thiên Bồng (V27 a): tr.pdf 23 [in 8] (ảnh)
    for thang, dap in [(10, "相"), (11, "相"), (1, "旺"), (2, "旺"), (4, "休"), (5, "休")]:
        them("quy-tac", "vuong_suy_sao_ca", 23, "相在初冬与仲冬。旺于正二休四五", dap, doi_tuong="蓬", vao=thang,
             bien_the="V27=a")
    # Môn bức: tr.pdf 40 [in 25] (ảnh)
    for nhom, ten in [("休", "离"), ("开惊", "震巽"), ("生死", "坎"), ("伤杜", "坤艮"), ("景", "兑乾")]:
        for m in nhom:
            for c in ten:
                them("quy-tac", "mon_cung", 40, f"{nhom}临{ten}", "迫", cung=CUNG[c], doi_tuong=m)
    quyen_37()


def quyen_37():
    """Bảng môn–cung và phục/phản ngâm cách, quyển 37 tr.pdf 235–244: đọc thẳng từ văn bản."""
    n_qh = n_phuc = n_phan = 0
    for k in range(235, 245):
        s = TRANG[k].replace("\n", "")
        doan = re.split(r"([休死伤杜开惊生景]加[坎坤震巽翼离兑乾干良艮中])", s)
        for i in range(1, len(doan), 2):
            mon, ten = doan[i][0], doan[i][2].translate(NHAM)
            than = doan[i + 1]
            m = re.match(r"，?乃(门宫比和|门生宫|宫生门|门克宫|宫克门|门被宫克)", than)
            if not m:
                continue
            qh = {"门被宫克": "宫克门"}.get(m.group(1), m.group(1))
            them("quy-tac", "mon_cung", k, f"{doan[i]}，乃{m.group(1)}", {"门宫比和": "比和"}.get(qh, qh),
                 cung=CUNG[ten], doi_tuong=mon)
            n_qh += 1
            for c in re.finditer(r"天?(蓬|芮|冲|辅|心|柱|任|英)星?(?:亦在|同在|同于|同临)?([坎坤震巽翼离兑乾干良艮]?)[官宫]?，?"
                                 r"(?:谓之|为)(伏吟|返吟|反吟)", than):
                sao, ten2, loai = c.groups()
                dap = "伏吟格" if loai == "伏吟" else "返吟格"
                n_phuc += dap == "伏吟格"
                n_phan += dap == "返吟格"
                cung = CUNG[(ten2 or ten).translate(NHAM)]
                them("quy-tac", "ngam_cach", k, c.group(0), dap, cung=cung, doi_tuong=mon + sao,
                     ghi_chu=f"trong đoạn {doan[i]}")
    return n_qh, n_phuc, n_phan


# ---- lớp tac-gia, hieu-dinh: lời luận 25 ví dụ quyển 38 (nguyên văn, đã đọc ảnh tr.pdf 256, 259) ----
def loi_luan():
    T, H = "tac-gia", "hieu-dinh"
    them(T, "phuc_phan", 246, "符使同泊坤宫，天庚加地庚", "sao,than,mon", vi_du=1, ghi_chu="giờ 甲申: phục ngâm cả bàn")
    them(T, "phuc_phan", 258, "此课初看伏吟", "sao,than,mon", vi_du=13, ghi_chu="giờ 甲午")
    them(T, "phuc_phan", 264, "甲辰遁壬，符使同伏坤宫", "sao,than,mon", vi_du=19)
    them(T, "phuc_phan", 265, "又得戊加戊助之", "sao,than", vi_du=20,
         ghi_chu="giờ 戊辰 trùng nghi 戊: 戊加戊, 壬加壬, 太阴加太阴, 庚加庚; Trực Sử ở cung 3 nên môn không phục")
    them(T, "phuc_phan", 268, "庚格在兑，天地同临", "sao,than", vi_du=23, ghi_chu="giờ 戊辰 trùng nghi 戊")
    them(T, "vuong_suy", 268, "与宫比和，最为旺相", "相", vi_du=23, cung=7, doi_tuong="can:庚", vao="酉")
    them(T, "sinh_khac_cung", 268, "与宫比和", "比和", vi_du=23, cung=7, doi_tuong="can:庚")
    them(T, "mon_cung", 256, "值使同景门、天辅星坎泊，门受克宫", "制", vi_du=11, cung=1, doi_tuong="景")
    them(T, "vuong_suy", 256, "天辅文星受宫生，秉令持权", "相", vi_du=11, cung=1, doi_tuong="sao:辅", vao="卯",
         ghi_chu="cùng hành với tháng: 相 ở cả V27 (a) và (b)")
    them(T, "sinh_khac_cung", 256, "天辅文星受宫生", "宫生", vi_du=11, cung=1, doi_tuong="sao:辅")
    them(T, "mon_cung", 259, "值使同惊门泊震宫为门迫", "迫", vi_du=14, cung=3, doi_tuong="惊")
    them(H, "mon_cung", 259, "应为“值符同伤门泊艮，宫受门克”", "迫", vi_du=14, cung=8, doi_tuong="伤",
         ghi_chu="chú ② của người hiệu đính; bàn có 伤门 ở Cấn 8")
    them(T, "mon_cung", 259, "值符同伤门泊兑，门受宫克", "制", cung=7, doi_tuong="伤",
         ghi_chu="tác giả ghi nhầm cung (bàn có 伤门 ở 8), nhưng 伤 ở Đoài 7 thì đúng là cung khắc môn")
    them(T, "mon_cung", 257, "开门官星同天心星、辛仪泊坎生宫", "门生宫", vi_du=12, cung=1, doi_tuong="开")
    them(T, "vuong_suy", 257, "六合旺神、乙木旺奇同临", "相", vi_du=12, cung=1, doi_tuong="can:乙", vao="卯")
    them(T, "vuong_suy", 257, "六合旺神、乙木旺奇同临", "相", vi_du=12, cung=1, doi_tuong="than:合", vao="卯")
    them(T, "sinh_khac_cung", 257, "乙木旺奇同临，受宫生", "宫生", vi_du=12, cung=1, doi_tuong="can:乙")
    them(T, "sinh_khac_cung", 257, "六合旺神、乙木旺奇同临，受宫生", "宫生", vi_du=12, cung=1, doi_tuong="than:合")
    them(T, "mon_cung", 261, "杜门属四，又受坎生", "宫生门", vi_du=16, cung=1, doi_tuong="杜")
    them(T, "sinh_khac_cung", 260, "天芮病神泊巽，病神受宫克", "宫克", vi_du=15, cung=4, doi_tuong="sao:芮")
    them(T, "mon_cung", 260, "庚同死门飞入离宫，庚被火克，门受火生", "宫生门", vi_du=15, cung=9, doi_tuong="死")
    them(T, "sinh_khac_cung", 260, "庚被火克", "宫克", vi_du=15, cung=9, doi_tuong="can:庚")
    them(T, "vuong_suy", 266, "天辛正秉令", "相", vi_du=21, cung=7, doi_tuong="can:辛", vao="申")
    them(T, "sinh_khac_cung", 255, "惜惊门同临克星，星又克宫", "克宫", vi_du=10, cung=8, doi_tuong="sao:冲")


# ---- lớp phan-mem: dòng đầu 25 ví dụ, dấu 空/马 ví dụ 1–5 ----
def phan_mem():
    stt = 0
    for k in range(246, 271):
        m = re.search(rf"局(甲[{CHI}])([戊己庚辛壬癸])([{CHI}]{{2}})空", TRANG[k])
        if not m:
            continue
        stt += 1
        them("phan-mem", "tuan_khong_gio", k, m.group(0)[1:], m.group(3), vi_du=stt, doi_tuong=m.group(1))
        if k <= 250:
            khong, ma = [], []
            hang = [h for h in TRANG[k].split("\n") if h.startswith("|") and "<br>" in h][:3]
            for r, h in enumerate(hang):
                for c, o in enumerate(h.strip().strip("|").split("|")[:3]):
                    khong += [LUOI[r][c]] * ("空" in o)
                    ma += [LUOI[r][c]] * ("马" in o)
            them("phan-mem", "cung_khong_gio", k, m.group(0)[1:], ";".join(map(str, sorted(khong))), vi_du=stt)
            them("phan-mem", "dich_ma_cung", k, "马", ";".join(map(str, ma)), vi_du=stt,
                 ghi_chu="Dịch Mã theo chi giờ (L3-DM-01, KNCM)")
    return stt


def kiem(d):
    t, k = chuan(TRANG.get(d["trang_pdf"], "")), chuan(d["nguyen_van"])
    if k and k in t:
        return "lien"
    if k and all(c in t for c in k):
        return "roi"
    return ""


def main():
    quy_tac()
    loi_luan()
    so_vd = phan_mem()
    loi = []
    for i, d in enumerate(RA_DONG, start=1):
        d["ma"] = f"L3DA-{i:03d}"
        d["khop"] = kiem(d)
        if not d["khop"]:
            loi.append(f"{d['ma']} tr.pdf {d['trang_pdf']}: không thấy 「{d['nguyen_van']}」")
    dem = {}
    for d in RA_DONG:
        dem[d["loai"]] = dem.get(d["loai"], 0) + 1
    can = {"tuan_khong": 6, "kich_hinh": 12, "tam_ky_nhap_mo": 6, "thoi_can_nhap_mo": 6, "tinh_mon_nhap_mo": 17,
           "vuong_suy_bang": 20, "vuong_suy_sao_ca": 6, "mon_cung": 13 + 71 + 7, "ngam_cach": 14,
           "tuan_khong_gio": 25, "cung_khong_gio": 5, "dich_ma_cung": 5}
    for loai, n in can.items():
        if dem.get(loai) != n:
            loi.append(f"{loai}: có {dem.get(loai, 0)} dòng, cần {n}")
    if so_vd != 25:
        loi.append(f"dòng đầu phần mềm: đọc được {so_vd}/25 ví dụ")
    with RA.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT)
        w.writeheader()
        w.writerows(RA_DONG)
    roi = sum(d["khop"] == "roi" for d in RA_DONG)
    print(f"{RA.name}: {len(RA_DONG)} dòng ({roi} khớp rời do OCR rớt chữ) · " + ", ".join(f"{k} {v}" for k, v in dem.items()))
    for l in loi:
        print("  LỖI", l)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

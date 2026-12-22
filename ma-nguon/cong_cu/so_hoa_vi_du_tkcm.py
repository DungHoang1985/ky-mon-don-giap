# -*- coding: utf-8 -*-
"""Số hóa bàn ví dụ Chuyển Bàn của TKCM (神奇之门) và KNCM (开悟之门) từ tệp chép tay.

Vào: du-lieu-kiem-thu/_chep/{SACH}_ban_vi_du_chep.md (chép từ ảnh trang, không nhìn kết quả máy;
quy ước ghi ở đầu tệp chép). Ra:
  du-lieu-kiem-thu/{SACH}_ban_vi_du.csv   — mỗi bàn một dòng (trang, người lập, thời điểm, tứ trụ, độn, cục,
                                             tuần, Trực Phù, Trực Sử, chữ in tiêu đề, ghi chú, lệch đã biết)
  du-lieu-kiem-thu/{SACH}_ban_vi_du_o.csv — mỗi bàn × 9 cung một dòng (thần, môn, thiên can, sao, địa can, chữ in)

Tự kiểm mỗi bàn (KE_HOACH_L2_CHUYEN_BAN mục 4, tiêu chí T10). Chỉ kiểm cho khớp giữa các phần sách in, không
lập bàn bằng máy:
  o_du      đủ 9 ô cung 1–9;
  than      8 ô ngoài có đủ 8 thần 符蛇阴合白玄地天, mỗi thần một lần (TKCM tr.pdf 113, 141);
  mon       8 ô ngoài có đủ 8 môn, mỗi môn một lần;
  sao       8 ô ngoài có 蓬任冲辅英柱心 mỗi sao một lần và đúng một ô mang 芮 / 禽 (TKCM tr.pdf 115 [in 95]);
  dia_can   địa can 9 cung đúng chuỗi 戊己庚辛壬癸丁丙乙 từ cung số cục, dương tăng âm giảm (TKCM tr.pdf 75–76);
            can in trước sao ở ô 2 (can Trung 5 ký Khôn 2) phải là can cung 5;
  thien_can thiên can 8 ô ngoài đủ 9 can, mỗi can một lần (8 can + can Trung 5 đi cùng 芮);
  tieu_de   sao Trực Phù và thần 符 cùng ô ở cung tiêu đề ghi; môn Trực Sử ở cung tiêu đề ghi (5 → ô 2);
  tu_tru    4 trụ là can chi hợp lệ.
Bàn sách in thiếu chữ (đã xem ảnh lần hai) khai `bo_qua_tu_kiem: <mã> — <lý do>` trong tệp chép; khai bỏ qua
mà phép kiểm vẫn đạt cũng báo lỗi (khai thừa).

Chạy: python ma-nguon/cong_cu/so_hoa_vi_du_tkcm.py --sach TKCM     (mã thoát 0 = đạt, 1 = tự kiểm sai)
"""
import argparse
import csv
import io
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
DU_LIEU = GOC / "du-lieu-kiem-thu"
LECH_TRANG_IN = {"TKCM": 20, "KNCM": 28}  # trang in = tr.pdf − lệch

CAN, CHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
CHUOI_DIA = "戊己庚辛壬癸丁丙乙"
VONG_LAC_THU = range(1, 10)
MON = "休生伤杜景死惊开"
SAO_NGOAI = "蓬任冲辅英柱心"
SAO = SAO_NGOAI + "芮禽"
BAT_THAN = "符蛇阴合白玄地天"
TEN_THAN = {"值符": "符", "小值符": "符", "腾蛇": "蛇", "太阴": "阴", "六合": "合", "白虎": "白", "玄武": "玄",
            "九地": "地", "九天": "天", "符": "符", "蛇": "蛇", "阴": "阴", "合": "合", "虎": "白", "白": "白",
            "武": "玄", "玄": "玄", "元": "玄", "地": "地", "天": "天"}
TEN_CUNG = "坎坤震巽中乾兑艮离"
SO_HAN = "一二三四五六七八九"
CAC_PHEP_KIEM = ("o_du", "than", "mon", "sao", "dia_can", "thien_can", "tieu_de", "tu_tru")

COT_BAN = ["ma", "sach", "tr_pdf", "tr_pdf_tieu_de", "tr_in", "nguoi_lap", "cong_lich", "nam", "thang", "ngay", "gio",
           "tiet", "nguyen", "phep_dinh_cuc", "don", "cuc", "tuan", "truc_phu", "cung_truc_phu", "truc_su",
           "cung_truc_su", "cung_truc_su_ky", "tieu_de", "bo_qua_tu_kiem", "lech_da_biet", "khong_dung", "ghi_chu"]
COT_O = ["ma", "cung", "than", "mon", "thien_can", "sao", "dia_can", "can_ky_5", "chu_in"]


def doc_tep_chep(txt: str, sach: str) -> list[dict]:
    """Tách các khối `## {sach}-NNN`; mỗi khối thành dict trường + `luoi` {cung: chữ in}."""
    ds = []
    for khoi in re.split(rf"^## (?={sach}-\d{{3}}\s*$)", txt, flags=re.M)[1:]:
        dong = khoi.splitlines()
        b = {"ma": dong[0].strip(), "luoi": {}}
        trong_luoi = False
        for d in dong[1:]:
            m = re.match(r"^- (\w+):\s*(.*)$", d)
            if m:
                trong_luoi = m.group(1) == "luoi"
                if not trong_luoi:
                    b[m.group(1)] = m.group(2).strip()
                continue
            m = re.match(r"^\s+([1-9]):\s*(.*)$", d)
            if trong_luoi and m:
                b["luoi"][int(m.group(1))] = m.group(2).strip()
        ds.append(b)
    return ds


def tach_o(chu: str) -> dict:
    """Đọc một ô. Dạng ngắn (thần / môn+can / sao+can) hoặc dạng tên đầy đủ (TKCM tr.pdf 114: 天蓬星(丙), 巽四、己;
    KNCM tr.pdf 107: 天辅己 / 4己; tr.pdf 108: 禽戊 芮丁 / 戊 丁). Chữ in sai giữ nguyên để phép tự kiểm báo lệch."""
    o = {"than": "", "mon": "", "thien_can": "", "sao": "", "dia_can": "", "can_ky_5": ""}
    cac_phan = [p.strip() for p in chu.split("/") if p.strip()]
    sao_can, dia_rieng = [], []  # can in sau tên sao; can in ở dòng địa bàn riêng (dạng đầy đủ của KNCM)
    for i, dong in enumerate(cac_phan):
        if dong in TEN_THAN:
            o["than"] = TEN_THAN[dong]
            continue
        if i == 0 and len(cac_phan) > 1 and len(dong) == 2 and dong[0] in "值腾太六白玄九":
            o["than"] = dong  # tên thần đầy đủ in sai một chữ (TKCM tr.pdf 114 「太阳」): giữ chữ in, phép kiểm than báo lệch
            continue
        for phan in (dong.split() if " " in dong and not re.search(rf"[{TEN_CUNG}][{SO_HAN}]", dong) else [dong]):
            m = re.fullmatch(r"天(.)星(?:\((.)\))?", phan)
            if m:  # dạng đầy đủ: sao + thiên can trong ngoặc
                o["sao"] += m.group(1)
                o["thien_can"] += m.group(2) or ""
                continue
            m = re.fullmatch(rf"[{TEN_CUNG}][{SO_HAN}][、\s]*([{CAN}])", phan)
            if m:  # dạng đầy đủ: tên cung + địa can
                o["dia_can"] = m.group(1)
                continue
            m = re.fullmatch(rf"([{CAN}]*)([{MON}])门?([{CAN}]*)", phan)
            if m:  # can trước môn = thiên can thứ hai (can Trung 5 đi cùng 芮); can sau môn = thiên can chính
                o["mon"] = m.group(2)
                o["thien_can"] += m.group(3) + m.group(1)
                continue
            m = re.fullmatch(rf"([{CAN}]*)天?([{SAO}]{{1,2}})([{CAN}{CHI}]*)", phan)
            if m:  # can trước sao = can Trung 5 ký Khôn 2; can sau sao = địa can cung. Sách có chỗ in cả hai tên
                # 「芮禽乙」 (TKCM tr.pdf 303), chỗ in sai chữ chi thay địa can 「冲午」 (tr.pdf 323) — giữ chữ in để
                # phép kiểm dia_can báo lệch — và chỗ in can Trung 5 sau địa can 「心戊丁」 (KNCM tr.pdf 264).
                o["sao"] += m.group(2)
                o["can_ky_5"] = m.group(1) or o["can_ky_5"]
                sau = m.group(3)
                if len(sau) == 2 and all(x in CAN for x in sau) and not m.group(1):
                    o["dia_can"], o["can_ky_5"] = sau[0], sau[1]
                else:
                    o["dia_can"] = sau
                sao_can.append(sau)
                continue
            m = re.fullmatch(rf"([1-9]?)([{CAN}])", phan)
            if m:
                if i == 0 and len(cac_phan) > 1 and not m.group(1):  # chữ can in nhầm chỗ tên thần (KNCM tr.pdf 225)
                    o["than"] = phan
                else:  # ô giữa chỉ ghi can; hoặc dòng địa bàn riêng 「4己」, 「5戊 2辛」, 「戊 丁」
                    dia_rieng.append(m.group(2))
                continue
            m = re.fullmatch(rf"([{CAN}]*)([^{CAN}])([{CAN}]*)", phan)
            if m and i == 1 and not o["mon"]:  # chữ lạ in ở dòng môn (KNCM tr.pdf 246 「升乙」)
                o["mon"] = m.group(2)
                o["thien_can"] += m.group(3) + m.group(1)
                continue
            m = re.fullmatch(rf"(.)([{CAN}])", phan)
            if m and i >= 2:  # chữ lạ in ở dòng sao (KNCM tr.pdf 192 「丙丙」, tr.pdf 238 「逢戊」)
                o["sao"] += m.group(1)
                o["dia_can"] = m.group(2)
                continue
            m = re.fullmatch(rf"([^{CAN}])([{MON}])([{CAN}]*)", phan)
            if m and i == 1 and not o["mon"]:  # chữ lạ in ở chỗ can trước môn (KNCM tr.pdf 345 「任死丙」)
                o["mon"] = m.group(2)
                o["thien_can"] += m.group(3) + m.group(1)
                continue
            m = re.fullmatch(rf"([{CAN}])([{CAN}])([{CAN}])", phan)
            if m and i == 1 and not o["mon"]:  # chữ can in ở chỗ tên môn, giữa hai thiên can (KNCM tr.pdf 436 「乙壬癸」)
                o["mon"] = m.group(2)
                o["thien_can"] += m.group(3) + m.group(1)
                continue
            raise ValueError(f"không đọc được phần ô {phan!r} trong {chu!r}")
    if dia_rieng:  # có dòng địa bàn riêng → can in sau tên sao là thiên can; 2 can = can Trung 5 rồi can cung
        if sao_can:
            o["thien_can"] += "".join(sao_can)
        o["dia_can"] = dia_rieng[-1]
        o["can_ky_5"] = dia_rieng[0] if len(dia_rieng) == 2 else ""
    return o


def tach_o_sao_tren(chu: str) -> dict:
    """Ô vẽ theo thứ tự thần / sao + thiên can / môn + địa can (học viên 周品基, KNCM tr.pdf 330, 340; khối khai
    `bo_cuc: sao_tren`). Ô có hai sao in 「芮丙 禽壬」; can Trung 5 ký cung 2 in trong ngoặc 「伤丙(壬)」."""
    o = {"than": "", "mon": "", "thien_can": "", "sao": "", "dia_can": "", "can_ky_5": ""}
    cac_phan = [p.strip() for p in chu.split("/") if p.strip()]
    if len(cac_phan) == 1 and re.fullmatch(rf"[{CAN}]", cac_phan[0]):  # ô giữa
        o["dia_can"] = cac_phan[0]
        return o
    m_sao = re.fullmatch(rf"(?:[{SAO}][{CAN}]\s*){{1,2}}", cac_phan[1]) if len(cac_phan) == 3 else None
    m_mon = re.fullmatch(rf"([{MON}])([{CAN}])(?:\(([{CAN}])\))?", cac_phan[2]) if len(cac_phan) == 3 else None
    if len(cac_phan) != 3 or cac_phan[0] not in TEN_THAN or not m_sao or not m_mon:
        raise ValueError(f"không đọc được ô bố cục sao_tren {chu!r}")
    o["than"] = TEN_THAN[cac_phan[0]]
    for sao, can in re.findall(rf"([{SAO}])([{CAN}])", cac_phan[1]):
        o["sao"] += sao
        o["thien_can"] += can
    o["mon"], o["dia_can"], o["can_ky_5"] = m_mon.group(1), m_mon.group(2), m_mon.group(3) or ""
    return o


def dia_ban(don: str, cuc: int) -> dict[int, str]:
    buoc = 1 if don == "阳" else -1
    return {(cuc - 1 + buoc * i) % 9 + 1: CHUOI_DIA[i] for i in range(9)}


def tach_cung(gia_tri: str) -> tuple[str, str, str]:
    """'禽 9' → (禽, 9, ''); '死 5 ký 2' → (死, 5, 2); '冲' → (冲, '', '')."""
    m = re.fullmatch(r"(\S)(?:\s+(\d))?(?:\s+ký\s+(\d))?", gia_tri.strip())
    if not m:
        raise ValueError(f"không đọc được {gia_tri!r}")
    return m.group(1), m.group(2) or "", m.group(3) or ""


def tu_kiem(b: dict, o: dict[int, dict]) -> dict[str, str]:
    """Trả về {mã phép kiểm: mô tả lỗi} cho các phép không đạt."""
    loi = {}
    if sorted(o) != list(VONG_LAC_THU):
        loi["o_du"] = f"có ô {sorted(o)}"
        return loi
    ngoai = [c for c in VONG_LAC_THU if c != 5]
    than = [o[c]["than"] for c in ngoai]
    if sorted(than) != sorted(BAT_THAN):
        loi["than"] = "".join(than)
    mon = [o[c]["mon"] for c in ngoai]
    if sorted(mon) != sorted(MON):
        loi["mon"] = "".join(mon)
    sao = "".join(o[c]["sao"] for c in ngoai)
    o_ruou = [c for c in ngoai if set(o[c]["sao"]) & set("芮禽")]
    if sorted(sao.replace("芮", "").replace("禽", "")) != sorted(SAO_NGOAI) or len(o_ruou) != 1:
        loi["sao"] = sao
    try:
        db = dia_ban(b["don"], int(b["cuc"]))
        sai = [c for c in VONG_LAC_THU if o[c]["dia_can"] != db[c]]
        sai += [f"{c}(ký {o[c]['can_ky_5']})" for c in VONG_LAC_THU if o[c]["can_ky_5"] not in ("", db[5])]
        if sai:
            loi["dia_can"] = f"cung lệch {sai}"
    except (KeyError, ValueError):
        loi["dia_can"] = "thiếu độn / cục"
    tc = "".join(o[c]["thien_can"] for c in ngoai)
    if sorted(tc) != sorted(CHUOI_DIA):
        loi["thien_can"] = tc
    ve = []
    if b.get("truc_phu"):
        s, cung, ky = tach_cung(b["truc_phu"])
        c = int(ky or (2 if cung == "5" else cung) or 0)  # sách ghi 「落5宫」 không kèm 「寄2宫」 (KNCM tr.pdf 294): xem ô 2
        if c:
            co_sao = s in o[c]["sao"] or (s in "芮禽" and set(o[c]["sao"]) & set("芮禽"))
            if not co_sao or o[c]["than"] != "符":
                ve.append(f"Trực Phù {s} ở {c}: ô ghi {b['luoi'][c]!r}")
    if b.get("truc_su"):
        m, cung, ky = tach_cung(b["truc_su"])
        c = int(ky or (2 if cung == "5" else cung) or 0)
        if c and o[c]["mon"] != m:
            ve.append(f"Trực Sử {m} ở {c}: ô ghi {b['luoi'][c]!r}")
    if ve:
        loi["tieu_de"] = "; ".join(ve)
    tt = b.get("tu_tru", "").split()  # 「□□」 = sách không ghi trụ đó (bàn giả định ở phần dạy lập bàn)
    if len(tt) != 4 or tt[3] == "□□" or any(x != "□□" and (len(x) != 2 or x[0] not in CAN or x[1] not in CHI or CAN.index(x[0]) % 2 != CHI.index(x[1]) % 2)
                           for x in tt):
        loi["tu_tru"] = b.get("tu_tru", "")
    return loi


def so_hoa(sach: str, txt: str) -> tuple[list[dict], list[dict], list[str]]:
    ban, o_ra, loi_ra = [], [], []
    for b in doc_tep_chep(txt, sach):
        try:
            if b.get("bo_cuc", "") not in ("", "sao_tren"):
                raise ValueError(f"bố cục lạ {b['bo_cuc']!r}")
            doc_o = tach_o_sao_tren if b.get("bo_cuc") == "sao_tren" else tach_o
            o = {c: doc_o(chu) for c, chu in b["luoi"].items()}
        except ValueError as e:
            loi_ra.append(f"{b['ma']}: {e}")
            continue
        loi = tu_kiem(b, o)
        bo_qua = {}
        if b.get("bo_qua_tu_kiem"):
            ma_bq, _, ly_do = b["bo_qua_tu_kiem"].partition("—")
            for x in ma_bq.replace(",", " ").split():
                if x not in CAC_PHEP_KIEM:
                    loi_ra.append(f"{b['ma']}: mã bỏ qua lạ {x!r}")
                bo_qua[x] = ly_do.strip()
            if not ly_do.strip():
                loi_ra.append(f"{b['ma']}: bỏ qua tự kiểm mà không ghi lý do")
        for ma, mo_ta in loi.items():
            if ma not in bo_qua:
                loi_ra.append(f"{b['ma']} tr.pdf {b.get('tr_pdf')}: {ma} — {mo_ta}")
        for ma in bo_qua:
            if ma in CAC_PHEP_KIEM and ma not in loi:
                loi_ra.append(f"{b['ma']}: khai bỏ qua {ma} nhưng phép kiểm đạt (khai thừa)")
        if b.get("khong_dung"):  # bàn không dùng làm đáp án: `L1 — lý do` hoặc `tat_ca — lý do` (anh Dũng chốt 10/11/2026)
            pham_vi, _, ly_do = b["khong_dung"].partition("—")
            if pham_vi.strip() not in ("L1", "tat_ca") or not ly_do.strip():
                loi_ra.append(f"{b['ma']}: khong_dung phải là 'L1 — lý do' hoặc 'tat_ca — lý do'")
        tt = [("" if x == "□□" else x) for x in (b.get("tu_tru", "").split() + ["", "", "", ""])[:4]]
        tp, ctp, ktp = tach_cung(b["truc_phu"]) if b.get("truc_phu") else ("", "", "")
        ts, cts, kts = tach_cung(b["truc_su"]) if b.get("truc_su") else ("", "", "")
        tr = int(b["tr_pdf"])
        ban.append({
            "ma": b["ma"], "sach": sach, "tr_pdf": tr, "tr_pdf_tieu_de": b.get("tr_pdf_tieu_de") or tr,
            "tr_in": tr - LECH_TRANG_IN[sach], "nguoi_lap": b.get("nguoi_lap", ""), "cong_lich": b.get("cong_lich", ""),
            "nam": tt[0], "thang": tt[1], "ngay": tt[2], "gio": tt[3], "tiet": b.get("tiet", ""),
            "nguyen": b.get("nguyen", ""), "phep_dinh_cuc": b.get("phep_dinh_cuc", ""), "don": b.get("don", ""),
            "cuc": b.get("cuc", ""), "tuan": b.get("tuan", ""), "truc_phu": tp, "cung_truc_phu": ktp or ctp,
            "truc_su": ts, "cung_truc_su": cts, "cung_truc_su_ky": kts or ("2" if cts == "5" else cts),
            "tieu_de": b.get("tieu_de", ""), "bo_qua_tu_kiem": b.get("bo_qua_tu_kiem", ""),
            "lech_da_biet": b.get("lech_da_biet", ""), "khong_dung": b.get("khong_dung", ""),
            "ghi_chu": b.get("ghi_chu", ""),
        })
        for c in VONG_LAC_THU:
            if c in o:
                o_ra.append({"ma": b["ma"], "cung": c, **o[c], "chu_in": b["luoi"][c]})
    return ban, o_ra, loi_ra


def csv_chu(hang: list[dict], cot: list[str]) -> str:
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=cot, lineterminator="\n")
    w.writeheader()
    w.writerows(hang)
    return f.getvalue()


def duong_dan(sach: str) -> tuple[Path, Path, Path]:
    return (DU_LIEU / "_chep" / f"{sach}_ban_vi_du_chep.md", DU_LIEU / f"{sach}_ban_vi_du.csv",
            DU_LIEU / f"{sach}_ban_vi_du_o.csv")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sach", choices=sorted(LECH_TRANG_IN), default="TKCM")
    a = ap.parse_args(argv)
    vao, ra_ban, ra_o = duong_dan(a.sach)
    if not vao.exists():
        print(f"Chưa có tệp chép {vao.relative_to(GOC)}")
        return 1
    ban, o, loi = so_hoa(a.sach, vao.read_text(encoding="utf-8"))
    for x in loi:
        print("LỖI", x)
    if loi:
        print(f"Tự kiểm sai {len(loi)} chỗ; không ghi tệp.")
        return 1
    ra_ban.write_text(csv_chu(ban, COT_BAN), encoding="utf-8")
    ra_o.write_text(csv_chu(o, COT_O), encoding="utf-8")
    n_bq = sum(1 for b in ban if b["bo_qua_tu_kiem"])
    print(f"Ghi {ra_ban.relative_to(GOC)}: {len(ban)} bàn ({n_bq} bàn có khai bỏ qua tự kiểm); "
          f"{ra_o.relative_to(GOC)}: {len(o)} ô.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

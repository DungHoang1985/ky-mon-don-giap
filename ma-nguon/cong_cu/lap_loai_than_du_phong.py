# -*- coding: utf-8 -*-
"""SD-1 bước 4 (SD0_KIEM_KE.md mục 6e, 8): bảng loại thần cho câu trả lời mô tả dự phòng — khi việc chỉ có câu mô tả mà không câu nào
áp, SD-3 sẽ mô tả cung dụng thần bằng bảng tượng chung của chính sách hệ đó. Lượt này CHỈ lập bảng + nguồn, chưa ghép lời luận.

- Phi Bàn: CQ quyển 35 tr.pdf 214–219 [in 199–204] — đã có trong mã (kmdg/l5_loai_than_35.BANG_35, dòng L5-CS-…, L5-LT-…, chữ theo
  ảnh 09/11/2026); ở đây chỉ chép chỉ mục (mã dòng, yếu tố, trang), không chép lời.
- Dương Bàn: TKCM chương 4 tr.pdf 118–141 [in 98–121] — 八卦 (tr.in 100–105), 十天干所主 (105–107), 十二地支所主 (109–110), 八门
  (111–115), 九星 (116–117), 八神 (120–121). Trích đoạn đầu mỗi yếu tố từ lớp chữ OCR (van-ban-sach/TKCM/TKCM.md), chưa đối chiếu ảnh
  hết (cột trang_thai); được chép nguyên văn (CLAUDE.md quy tắc 6, anh Dũng báo đã xin phép 03/11/2026).
- Minh Pháp: MP-LD tr.pdf 9–10 (chính văn ca quyết, bỏ lời 宋奇鸿 và 【按】): 九星值时之应 (「以主天时之事」), 九神用运歌 (việc binh),
  八门主人事克应 (「八门主人事克应，乘之时干」). Sách không có bảng tượng quẻ / can / chi riêng → không lập.

    python cong_cu/lap_loai_than_du_phong.py      → quy-tac/loai_than_du_phong.csv
"""
import csv
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

GOC = Path(__file__).resolve().parents[2]
TEP = GOC / "quy-tac" / "loai_than_du_phong.csv"
COT = ["he", "loai", "yeu_to", "sach", "trang_pdf", "trang_in", "ma_nguon", "doan_sach", "trang_thai"]
LOAI_35 = {"门主事": "mon_chu_su", "星主事": "sao_chu_su", "卦": "quai", "星": "sao", "神": "than", "干": "can", "支": "chi"}
DAI = 160   # số chữ tối đa của đoạn trích

# Dương Bàn: (loại, trang pdf đầu, trang pdf cuối, mẫu đầu đoạn của từng yếu tố, mẫu hết mục)
OCR = {"己": "[己已巳]", "巳": "[巳已己]", "壬": "[壬王]", "戌": "[戌戍成]", "卯": "[卯卵]", "戊": "[戊戌]"}  # lớp chữ OCR hay đổi
QUAI_8 = "乾坤震巽坎离艮兑"   # thứ tự TKCM tr.in 100–105 (「(四)巽卦」 lớp chữ rớt 巽 → dò theo số thứ tự)
MUC_DB = (
    ("quai", 120, 125, [(q, rf"^[（(]{s}[)）].{{0,1}}卦") for q, s in zip(QUAI_8, "一二三四五六七八")], r"天千地支的信息含义|天干地支的信息含义"),
    ("can", 125, 128, [(c, rf"^{OCR.get(c, c)}[：:]") for c in "甲乙丙丁戊己庚辛壬癸"], r"十天干阴阳旺衰"),
    ("chi", 129, 131, [(c, rf"^{OCR.get(c, c)}[：:]") for c in "子丑寅卯辰巳午未申酉戌亥"], r"十二地支的刑冲"),
    ("mon", 132, 135, [(m, rf"^[①②③④⑤⑥⑦⑧]?{m}门[：:]") for m in "开休生伤杜景死惊"], r"九星的信息特征"),
    ("sao", 136, 137, [(s, rf"^[（(][一二三四五六七八九][)）]天{s}星") for s in "蓬芮冲辅禽心柱任英"], r"^天英星临宫|^\(五\)"),
    ("than", 140, 141, [(t, rf"^{t}[（(：:]") for t in ("值符", "腾蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天")], r"第五章"),
)
THAN_DB = dict(zip(("值符", "腾蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"), "符蛇阴合白玄地天"))  # chữ như co_so.BAT_THAN
ANH_DB = {135, 136, 105, 106}   # tr.pdf TKCM đã xem ảnh 10/12/2026 (SD-1 bước 1)


def _trang_tkcm():
    """[(tr.pdf, dòng)] của TKCM tr.pdf 118–141 (bỏ dòng số trang)."""
    ra, p = [], None
    for d in (GOC / "van-ban-sach" / "TKCM" / "TKCM.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"<!-- TKCM \| trang-pdf (\d+) ", d)
        if m:
            p = int(m.group(1))
            continue
        if p and 118 <= p <= 141 and d.strip() and not re.fullmatch(r"[\s.:·•\-\d]+", d.strip()):
            ra.append((p, d.strip()))
    return ra


def dong_db():
    dong_ = _trang_tkcm()
    ra = []
    for loai, a, b, mau, het in MUC_DB:
        vung = [(p, d) for p, d in dong_ if a <= p <= b]
        dau = []
        for yt, m in mau:
            i = next((i for i, (_, d) in enumerate(vung) if re.search(m, d)), None)
            if i is None:
                raise ValueError(f"TKCM: không thấy đầu đoạn {loai} {yt} ({m})")
            dau.append((i, yt))
        dau.sort()
        for k, (i, yt) in enumerate(dau):
            j = dau[k + 1][0] if k + 1 < len(dau) else next(
                (j for j in range(i + 1, len(vung)) if re.search(het, vung[j][1])), len(vung))
            doan = "".join(d for _, d in vung[i:j])
            p = vung[i][0]
            ra.append({"he": "DB", "loai": loai, "yeu_to": THAN_DB.get(yt, yt), "sach": "TKCM", "trang_pdf": str(p), "trang_in": str(p - 20),
                       "ma_nguon": "", "doan_sach": doan[:DAI],
                       "trang_thai": "lớp chữ OCR; " + ("đã đối chiếu ảnh 10/12/2026" if p in ANH_DB else "chưa đối chiếu ảnh")})
    return ra


def dong_pb():
    from kmdg.l5_loai_than_35 import BANG_35
    return [{"he": "PB", "loai": LOAI_35[d.phep], "yeu_to": d.yeu_to, "sach": "CQ", "trang_pdf": str(d.trang),
             "trang_in": str(d.trang - 15), "ma_nguon": d.ma, "doan_sach": "(lời ở dòng quy tắc " + d.ma + ")",
             "trang_thai": "chữ theo ảnh 09/11/2026 (L5c lượt 4)"} for d in BANG_35]


# Minh Pháp MP-LD (chính văn ca quyết, chữ lớp chữ PDF — bản in chữ, khớp ảnh tr.pdf 9–10 xem 10/12/2026)
MP = (
    ("sao", "蓬", 9, "时值天蓬毋问情，盗贼蜂起喜筑城"), ("sao", "芮", 9, "天芮多主奸臣起，雾漫天昏乐埋兵"),
    ("sao", "冲", 9, "雷霆震动天冲位，投武雪冤有权衡"), ("sao", "辅", 9, "访道兴师与修造，辅星所主巽风鸣"),
    ("sao", "禽", 9, "祭祀天皇与埋葬，天禽战胜任纵横"), ("sao", "心", 9, "书符合药求神圣，雪霰飘来心有声"),
    ("sao", "柱", 9, "如或天阴小雨泽，阴谋固守柱边营"), ("sao", "任", 9, "云生气施逢天任，谒鬼禳神此处精"),
    ("sao", "英", 10, "举火问晴兼献计，亢旱推之在天英"),
    ("than", "天", 10, "九天时值好扬兵"), ("than", "地", 10, "九地潜藏可立营"), ("than", "阴", 10, "伏兵且审太阴地"),
    ("than", "合", 10, "六合交来利埋名"), ("than", "朱", 10, "朱雀之时要调说"), ("than", "蛇", 10, "火攻螣蛇喜怪魔"),
    ("than", "勾", 10, "勾陈决定遣人捕"), ("than", "白", 10, "白虎交锋死斗戈"), ("than", "元", 10, "玄武逢之劫寨去"),
    ("than", "常", 10, "太常以酒迷娄罗"), ("than", "符", 10, "值符最贵招安好"),
    ("mon", "开", 10, "时干值开辨宫合，求名应试定甲科"), ("mon", "休", 10, "休为喜乐和美事"), ("mon", "生", 10, "生生耘耘并医瘥"),
    ("mon", "伤", 10, "伤宜捕猎兼讨债"), ("mon", "杜", 10, "杜好藏形与邀遮"), ("mon", "景", 10, "破军投书须验景"),
    ("mon", "死", 10, "行刑吊死孝堂过"), ("mon", "惊", 10, "惊能擒讼行欺诈"), ("mon", "中", 10, "中五无门宜守窝"),
)


def dong_mp():
    return [{"he": "MP", "loai": l, "yeu_to": y, "sach": "MP-LD", "trang_pdf": str(p), "trang_in": str(p), "ma_nguon": "",
             "doan_sach": c, "trang_thai": "lớp chữ bản in chữ; đã đối chiếu ảnh 10/12/2026"} for l, y, p, c in MP]


def dong():
    return dong_pb() + dong_db() + dong_mp()


def noi_dung() -> bytes:
    f = io.StringIO(newline="")
    w = csv.DictWriter(f, COT, lineterminator="\n")
    w.writeheader()
    w.writerows(dong())
    return f.getvalue().encode("utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ds = dong()
    TEP.write_bytes(noi_dung())
    from collections import Counter
    print(f"{TEP.name}: {len(ds)} dòng", Counter((d["he"], d["loai"]) for d in ds))
    return 0


if __name__ == "__main__":
    sys.exit(main())

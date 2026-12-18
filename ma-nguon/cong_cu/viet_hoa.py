# -*- coding: utf-8 -*-
"""Việt hóa đầu ra JSON (kế hoạch ke-hoach/KE_HOACH_VIET_HOA_JSON.md, anh Dũng duyệt 07/12/2026).

Lệnh (chạy trong ma-nguon, PYTHONIOENCODING=utf-8):
    python cong_cu/viet_hoa.py kiem-ke            → ../bao-cao/viet-hoa/kiem_ke.json (mọi khúc Hán cần dịch + trang sách)
    python cong_cu/viet_hoa.py lap-lo             → ../lo/viet-hoa/ (đề bài lô cho kỹ năng gui-lo-batch)
    python cong_cu/viet_hoa.py nhap               ← ../lo/viet-hoa/ket-qua.jsonl → kmdg/viet_bang.py
    python cong_cu/viet_hoa.py quet [--day]       → khúc Hán còn sót trong trường _viet của ma trận ca (0 = đạt)

Khúc Hán = chữ Hán và dấu câu Trung liền nhau (ten_viet.KHUC); câu trích 「…」 tách riêng. Nguồn khúc:
(1) mọi hằng chuỗi trong kmdg (ast, kể cả mảnh f-string; bỏ docstring) — để câu hiếm không bị sót;
(2) đầu ra JSON của ma trận ca (ca()) — để bắt khúc do mã ghép lúc chạy (vd 「休加庚」).
Khúc dài có trang sách (từ khối `nguon` cạnh nó trong JSON, hoặc mã quy tắc cùng lời gọi trong mã) được gửi kèm đoạn
bản dịch máy của trang đó (van-ban-sach/<sách>/<sách>.dich.md) để tên gọi, nghĩa khớp bản dịch sách.
"""
import argparse
import ast
import collections
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
DU_AN = GOC.parent
sys.path.insert(0, str(GOC))
sys.path.insert(0, str(GOC / "cong_cu"))

from kmdg import ten_viet as TV  # noqa: E402

KIEM_KE = DU_AN / "bao-cao" / "viet-hoa" / "kiem_ke.json"
THU_MUC_LO = DU_AN / "lo" / "viet-hoa"
BANG_PY = GOC / "kmdg" / "viet_bang.py"
MA_QT = re.compile(r"^(L[0-9][A-Z0-9]*-[A-Z0-9-]+|DT-[A-Z]{2}-\d+[A-Za-z0-9-]*|DB-[A-Z]{2}[A-Z0-9-]*|MP-[A-Z]{2}[A-Z0-9-]*)$")
NGAN = 4  # khúc ≤ 4 chữ Hán, không dấu câu → nhóm thuật ngữ (không cần trang sách)

THOI_DIEM_THEM = (
    "2026-01-05T03:20:00+07:00", "2026-02-18T07:40:00+07:00", "2026-04-04T11:00:00+07:00", "2026-05-21T13:30:00+07:00",
    "2026-06-21T15:50:00+07:00", "2026-07-23T17:10:00+07:00", "2026-08-07T19:30:00+07:00", "2026-09-23T21:00:00+07:00",
    "2026-10-08T01:10:00+07:00", "2026-12-22T09:00:00+07:00", "2027-03-06T05:00:00+07:00", "2025-08-15T11:45:00+07:00",
)


def ca(rong: bool = True):
    """[(nhóm, nhãn, hàm)]: bộ chup_json + Minh Pháp (bàn, mọi mục) + mọi mục Dương Bàn + danh mục, nhiều thời điểm."""
    import chup_json
    from kmdg import xuat_json as X
    ra = list(chup_json.ca())
    tds = list(chup_json.THOI_DIEM_MUC) + (list(THOI_DIEM_THEM) if rong else [])
    mp = [m["ma"] for m in X.muc_minh_phap_json()]
    cb = [m["ma"] for m in X.muc_chuyen_ban_json()]
    pb = [m["ma"] for m in X.muc_json()]
    for t in tds:
        ra.append(("mp", t, lambda t=t: X.lap_ban_minh_phap_json(t, None, None, "甲辰", 3, "用")))
        ra.append(("mp_qn", t, lambda t=t: X.lap_ban_minh_phap_json(t, {"V19": "b", "V24": "b", "V47": "b"}, None, "丙午")))
        for m in mp:
            ra.append(("mp_muc", f"{t}|{m}", lambda t=t, m=m: X.lap_luan_doan_muc_minh_phap_json(t, m, None, None, "甲辰", 2)))
        for m in cb:
            ra.append(("cb_muc", f"{t}|{m}", lambda t=t, m=m: X.lap_luan_doan_muc_chuyen_ban_json(t, m, "甲辰")))
        # bước 4 (3a): phần năm sinh hai bên + phía người hỏi chỉ hiện khi nhập — thêm ca để quét thấy chữ Hán của phần đó
        ra.append(("hon_nhan", f"{t}|DB-HN", lambda t=t: X.lap_luan_doan_muc_chuyen_ban_json(
            t, "DB-HN", "甲辰", vai_ta="男家", nam_sinh_nam="辛卯", nam_sinh_nu="壬辰")))
        ra.append(("hon_nhan", f"{t}|MP-HY", lambda t=t: X.lap_luan_doan_muc_minh_phap_json(
            t, "MP-HY", None, None, "甲辰", vai_ta="女家", nam_sinh_nam="辛卯", nam_sinh_nu="壬辰")))
        if t not in chup_json.THOI_DIEM_MUC:
            for m in pb:
                ra.append(("pb_muc", f"{t}|{m}", lambda t=t, m=m: X.lap_luan_doan_json(t, m, nien_menh="乙巳")))
    ra.append(("dm", "", lambda: X.danh_muc_json(False)))
    ra.append(("bang", "khac_ung", X.bang_khac_ung_json))
    ra.append(("bang", "loai_than", X.bang_loai_than_json))
    return ra


def _khuc_cua(s: str):
    """Các khúc Hán của một chuỗi (câu trích tách riêng, ký hiệu có tiền tố bỏ qua vì đã có bảng lớp 1)."""
    for q in TV.TRICH.findall(s):
        yield from (k.strip() for k in TV.KHUC.findall(TV.TIEN_TO.sub(" ", q)))
    yield from (k.strip() for k in TV.KHUC.findall(TV.TIEN_TO.sub(" ", TV.TRICH.sub(" ", s))))


def kiem_ke(rong: bool = True) -> dict:
    khuc = {}  # khúc -> {"n": số lần, "mau": chuỗi chứa, "trang": [sách, tr_pdf] | None}

    def ghi(s: str, trang=None):
        for k in _khuc_cua(s):
            if not k:
                continue
            e = khuc.setdefault(k, {"n": 0, "mau": s[:240], "trang": None})
            e["n"] += 1
            if trang and not e["trang"]:
                e["trang"] = trang

    # (1) hằng chuỗi trong mã
    from kmdg.nguon_quy_tac import NGUON_QUY_TAC

    def trang_ma(ma):
        if ma in NGUON_QUY_TAC:
            sach, vi_tri, _, _ = NGUON_QUY_TAC[ma]
            if sach and vi_tri.startswith("tr.pdf "):
                return [sach, vi_tri[len("tr.pdf "):].split("–")[0].split(",")[0].strip()]
        return None

    for p in sorted((GOC / "kmdg").rglob("*.py")):
        if p.name in ("viet_bang.py", "ten_viet.py"):  # bảng dịch, bảng lớp 1 + biểu thức tìm chữ Hán (㐀…) — không phải câu
            continue
        cay = ast.parse(p.read_text(encoding="utf-8"))
        doc = set()
        for n in ast.walk(cay):
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body \
                    and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant):
                doc.add(id(n.body[0].value))
        # trang theo lời gọi chứa mã quy tắc
        trang_nut = {}
        for n in ast.walk(cay):
            if isinstance(n, (ast.Call, ast.Tuple)):
                hs = [c for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
                tr = next((trang_ma(c.value) for c in hs if MA_QT.match(c.value) and trang_ma(c.value)), None)
                if tr:
                    for c in hs:
                        trang_nut.setdefault(id(c), tr)
        for n in ast.walk(cay):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc and TV.co_han(n.value):
                ghi(n.value, trang_nut.get(id(n)))

    # (2) đầu ra JSON của ma trận ca
    def di(x, trang=None):
        if isinstance(x, dict):
            ng = x.get("nguon")
            if isinstance(ng, dict) and ng.get("sach") and ng.get("tr_pdf"):
                trang = [ng["sach"], str(ng["tr_pdf"]).split("–")[0].split(",")[0].strip()]
            for k, v in x.items():
                if isinstance(k, str) and TV.co_han(k):
                    ghi(k)
                if k in TV.KHOA_MA:
                    continue
                di(v, trang)
        elif isinstance(x, list):
            for v in x:
                di(v, trang)
        elif TV.co_han(x):
            ghi(x, trang)

    loi = 0
    for _, _, f in ca(rong):
        try:
            di(f())
        except Exception:  # noqa: BLE001 — ca bị chặn (ToHopCam…) không có khúc
            loi += 1
    # ký hiệu lớp 1 đã có bảng tay: không gửi dịch
    lop1 = set(TV.bang().keys()) - set(TV._bang_lo().keys())
    ra = {k: v for k, v in sorted(khuc.items()) if k not in lop1}
    KIEM_KE.parent.mkdir(parents=True, exist_ok=True)
    KIEM_KE.write_text(json.dumps({"so_khuc": len(ra), "ca_loi": loi, "khuc": ra}, ensure_ascii=False, indent=0),
                       encoding="utf-8")
    ngan = sum(1 for k in ra if _la_ngan(k))
    print(f"khúc cần dịch: {len(ra)} (ngắn {ngan}, dài {len(ra) - ngan}); có trang: "
          f"{sum(1 for v in ra.values() if v['trang'])}; chữ Hán: {sum(len(TV.HAN.findall(k)) for k in ra)}; ca lỗi {loi}")
    return ra


def _la_ngan(k: str) -> bool:
    return len(k) <= NGAN and all(TV.HAN.match(c) for c in k)


# ------------------------------------------------------------------ lô

_TRANG_MD: dict = {}


def doan_dich(sach: str, tr: str, toi_da: int = 5000) -> str:
    """Đoạn bản dịch máy của trang tr.pdf `tr` (từ dấu <!-- SACH | trang-pdf N … --> tới dấu kế)."""
    if sach not in _TRANG_MD:
        p = DU_AN / "van-ban-sach" / sach / f"{sach}.dich.md"
        trang = {}
        if p.exists():
            cur, buf = None, []
            for dong in p.read_text(encoding="utf-8").splitlines():
                m = re.match(r"<!--\s*\S+\s*\|\s*trang-pdf\s+(\d+)", dong)
                if m:
                    if cur is not None:
                        trang[cur] = "\n".join(buf).strip()
                    cur, buf = m.group(1), []
                elif cur is not None:
                    buf.append(dong)
            if cur is not None:
                trang[cur] = "\n".join(buf).strip()
        _TRANG_MD[sach] = trang
    return _TRANG_MD[sach].get(str(tr), "")[:toi_da]


HE_THONG = """Bạn dịch chữ Hán (giản thể, thuật ngữ Kỳ Môn Độn Giáp) sang tiếng Việt cho giao diện web của một hệ thống lập bàn Kỳ Môn.
Người đọc là người Việt không đọc được chữ Hán, biết sơ qua Kỳ Môn. Bản dịch hiện ngay trên màn hình, thay cho chữ Hán.

Mỗi yêu cầu gửi một danh sách "khúc" (mỗi dòng: mã khúc, dấu tab, khúc chữ Hán). Khúc có thể là:
- ký hiệu hoặc thuật ngữ ngắn (vd 休加庚, 乙到坎, 占求财, 主帅, 日干宫, 子午冲, 青龙返首);
- câu kết luận, câu sách, câu chú giải (vd 「定不收录」, 「从动静来说，动者为客，静者为主」);
- mảnh câu bị cắt ra từ chuỗi máy ghép (đứng giữa chữ Việt, số, dấu), vd 与, 被克, 生 → dịch đúng mảnh đó, ngắn gọn.
Một số yêu cầu kèm "Đoạn bản dịch máy của trang sách" chứa các câu này: dùng nó để hiểu ngữ cảnh và giữ tên gọi thống nhất,
nhưng viết lại cho dễ hiểu; bản dịch máy có thể sai, chữ Hán là căn cứ.

Quy tắc dịch:
1. Tiếng Việt tự nhiên, dễ hiểu, ngắn gọn; câu sách dịch đủ ý, không thêm ý ngoài câu, không bình luận, không chú thích dài.
2. Tên ký hiệu dùng đúng bảng sau (Hán Việt, viết hoa như bảng):
   - Chín sao: 天蓬 Thiên Bồng, 天芮 Thiên Nhuế, 天冲 Thiên Xung, 天辅 Thiên Phụ, 天禽 Thiên Cầm, 天心 Thiên Tâm, 天柱 Thiên Trụ, 天任 Thiên Nhậm, 天英 Thiên Anh (khi đứng một chữ như 蓬, 芮… là sao thì cũng dịch tên sao đầy đủ).
   - Môn: 休 Hưu môn, 死 Tử môn, 伤 Thương môn, 杜 Đỗ môn, 中 Trung môn, 开 Khai môn, 惊 Kinh môn, 生 Sinh môn, 景 Cảnh môn; 三吉门 ba cát môn.
   - Thần: 值符 Trực Phù, 螣蛇/腾蛇 Đằng Xà, 太阴 Thái Âm, 六合 Lục Hợp, 勾陈 Câu Trần, 白虎 Bạch Hổ, 太常 Thái Thường, 朱雀 Chu Tước, 玄武/元武 Huyền Vũ, 九地 Cửu Địa, 九天 Cửu Thiên; 值使 Trực Sử.
   - Can: Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý; chi: Tý Sửu Dần Mão Thìn Tỵ Ngọ Mùi Thân Dậu Tuất Hợi; can chi viết "Giáp Tý".
   - Cung: 坎 Khảm, 坤 Khôn, 震 Chấn, 巽 Tốn, 中五 Trung cung, 乾 Càn, 兑 Đoài, 艮 Cấn, 离 Ly; 一宫 cung 1 … 九宫 cung 9.
   - Ngũ hành: Mộc Hỏa Thổ Kim Thủy; 生 sinh, 克 khắc, 比和 tỷ hòa, 冲 xung, 刑 hình, 害 hại, 合 hợp, 破 phá, 墓 mộ, 空亡 Không vong, 旺相休囚死 vượng tướng hưu tù tử.
   - 天盘 thiên bàn, 地盘 địa bàn, 日干/时干/月干/年干 can ngày/giờ/tháng/năm, 年命 năm mệnh, 用神 dụng thần, 主 chủ, 客 khách,
     天乙 Thiên Ất, 太乙 Thái Ất, 地乙 Địa Ất, 阳遁/阴遁 Dương độn/Âm độn, 伏吟 Phục ngâm, 反吟/返吟 Phản ngâm, 击刑 kích hình, 入墓 nhập mộ, 门迫 môn bức.
   - 甲 ẩn: 六仪 lục nghi, 三奇 tam kỳ (乙 Ất kỳ, 丙 Bính kỳ, 丁 Đinh kỳ); X加Y = X gia (đè lên) Y; X到Y = X đến Y.
3. Tên cách cục (格): đọc Hán Việt, viết hoa chữ đầu, thêm chữ "cách" khi tên có 格, vd 青龙返首 Thanh Long phản thủ, 伏宫格 cách Phục cung.
   Khi tên quá khó hiểu có thể thêm nghĩa ngắn trong ngoặc (tối đa 6 chữ).
4. Vai, đồ vật, người (主帅, 武士, 失主, 钱物, 原告…): dịch nghĩa tiếng Việt thường dùng (chủ soái, võ sĩ, người mất đồ, tiền của, nguyên đơn).
5. 占X ở đầu = "Xem X" (vd 占求财 Xem cầu tài). 吉 cát/tốt, 凶 hung/xấu: trong câu kết luận dùng từ dễ hiểu (tốt, xấu, lợi, bất lợi).
6. Không để lại bất kỳ chữ Hán nào trong bản dịch (kể cả trong ngoặc). Không dùng pinyin. Giữ số, dấu như nguyên văn khi có.
7. Mảnh không thành nghĩa riêng (hư từ 之, 者, 与…) dịch theo nghĩa thông thường ngắn nhất (của, người/cái, với…).
8. Trả đúng mỗi mã khúc một bản dịch, không bỏ, không gộp, không thêm mã.

Trả về JSON theo lược đồ: {"dich": [{"k": "<mã khúc>", "v": "<bản dịch>"}]}.
"""

LUOC_DO = {
    "type": "object",
    "properties": {"dich": {"type": "array", "items": {
        "type": "object", "properties": {"k": {"type": "string"}, "v": {"type": "string"}},
        "required": ["k", "v"], "additionalProperties": False}}},
    "required": ["dich"], "additionalProperties": False,
}

KIEM_PY = '''# -*- coding: utf-8 -*-
import re
HAN = re.compile(r"[\\u3400-\\u9fff]")


def kiem(du_lieu, viec):
    ma = [d.split("\\t", 1)[0] for d in viec["noi_dung"].split("\\n") if re.match(r"^k\\d+\\t", d)]
    ds = du_lieu.get("dich")
    if not isinstance(ds, list):
        raise ValueError("thiếu dich")
    co = {}
    for x in ds:
        if not isinstance(x, dict) or not isinstance(x.get("k"), str) or not isinstance(x.get("v"), str):
            raise ValueError("phần tử sai dạng")
        co[x["k"]] = x["v"]
    thieu = [m for m in ma if m not in co]
    thua = [k for k in co if k not in ma]
    if thieu or thua:
        raise ValueError(f"thiếu {thieu[:5]} thừa {thua[:5]}")
    rong = [m for m in ma if not co[m].strip()]
    if rong:
        raise ValueError(f"rỗng {rong[:5]}")
    con_han = [m for m in ma if HAN.search(co[m])]
    if con_han:
        raise ValueError(f"còn chữ Hán {con_han[:5]}")
    return du_lieu
'''


def lap_lo(model: str = "claude-opus-5-5", co_ngan: int = 120, co_dai: int = 25) -> None:
    kk = json.loads(KIEM_KE.read_text(encoding="utf-8"))["khuc"]
    THU_MUC_LO.mkdir(parents=True, exist_ok=True)
    (THU_MUC_LO / "he-thong.md").write_text(HE_THONG, encoding="utf-8")
    (THU_MUC_LO / "luoc-do.json").write_text(json.dumps(LUOC_DO, ensure_ascii=False, indent=1), encoding="utf-8")
    (THU_MUC_LO / "kiem.py").write_text(KIEM_PY, encoding="utf-8")
    (THU_MUC_LO / "de-bai.json").write_text(json.dumps({
        "model": model, "effort": "low", "max_tokens": 16000, "he_thong": "he-thong.md", "luoc_do": "luoc-do.json",
        "ra_du_kien": 3000, "cache": "1h", "du_an": "ky-mon-don-giap"}, ensure_ascii=False, indent=1), encoding="utf-8")
    ma_khuc = {k: f"k{i}" for i, k in enumerate(sorted(kk))}
    (THU_MUC_LO / "ma_khuc.json").write_text(json.dumps({v: k for k, v in ma_khuc.items()}, ensure_ascii=False),
                                             encoding="utf-8")
    viec = []

    def them(id_, ks, dau=""):
        dong = "\n".join(f"{ma_khuc[k]}\t{k}" for k in ks)
        viec.append({"id": id_, "noi_dung": (dau + "\n\n" if dau else "") + "Các khúc cần dịch:\n" + dong})

    ngan = [k for k in kk if _la_ngan(k)]
    for i in range(0, len(ngan), co_ngan):
        them(f"ngan-{i // co_ngan:03d}", ngan[i:i + co_ngan])
    dai = [k for k in kk if not _la_ngan(k)]
    theo_trang = collections.defaultdict(list)
    khong_trang = []
    for k in dai:
        tr = kk[k]["trang"]
        if tr and doan_dich(tr[0], tr[1]):
            theo_trang[(tr[0], tr[1])].append(k)
        else:
            khong_trang.append(k)
    for (sach, tr), ks in sorted(theo_trang.items()):
        for j in range(0, len(ks), co_dai):
            dau = f"Đoạn bản dịch máy của trang sách {sach} tr.pdf {tr} (tham khảo):\n<<<\n{doan_dich(sach, tr)}\n>>>"
            them(f"trang-{re.sub(r'[^A-Za-z0-9]', '', sach)}-{re.sub(r'[^0-9]', '', tr)}-{j // co_dai}", ks[j:j + co_dai], dau)
    for i in range(0, len(khong_trang), co_dai + 15):
        them(f"dai-{i // (co_dai + 15):04d}", khong_trang[i:i + co_dai + 15])
    (THU_MUC_LO / "viec.jsonl").write_text("".join(json.dumps(v, ensure_ascii=False) + "\n" for v in viec),
                                           encoding="utf-8")
    print(f"việc: {len(viec)} (ngắn {len(ngan)} khúc, dài có trang {sum(map(len, theo_trang.values()))} khúc / "
          f"{len(theo_trang)} trang, dài không trang {len(khong_trang)})")


def chuan_chinh_ta(v: str) -> str:
    """Thay cách viết sai đã gặp (TV.CHINH_TA) — chặn tại bước nhập; test_viet_hoa kiểm bảng không còn cách viết sai."""
    for sai, dung in TV.CHINH_TA.items():
        v = v.replace(sai, dung)
    return v


def nhap() -> None:
    ma = json.loads((THU_MUC_LO / "ma_khuc.json").read_text(encoding="utf-8"))
    bang = {}
    for dong in (THU_MUC_LO / "ket-qua.jsonl").read_text(encoding="utf-8").splitlines():
        if not dong.strip():
            continue
        x = json.loads(dong)
        for d in x["ket_qua"]["dich"]:
            if d["k"] in ma:
                bang[ma[d["k"]]] = d["v"].strip()
    thieu = sorted(set(ma.values()) - set(bang))
    dong = ["# -*- coding: utf-8 -*-",
            '"""Bảng khúc chữ Hán → tiếng Việt (dịch máy, chưa hiệu đính). SINH BẰNG cong_cu/viet_hoa.py nhap — không sửa tay;',
            'sửa một bản dịch: sửa trong lo/viet-hoa/sua_tay.json rồi chạy lại `nhap`."""',
            "", "BANG = {"]
    sua = THU_MUC_LO / "sua_tay.json"
    if sua.exists():
        bang.update(json.loads(sua.read_text(encoding="utf-8")))
    for k in bang:
        bang[k] = chuan_chinh_ta(bang[k])
    for k in sorted(bang):
        dong.append(f"    {k!r}: {bang[k]!r},")
    dong.append("}")
    BANG_PY.write_text("\n".join(dong) + "\n", encoding="utf-8", newline="\n")
    print(f"đã ghi {len(bang)} mục vào {BANG_PY.relative_to(DU_AN)}; thiếu {len(thieu)}: {thieu[:10]}")


def _gia_tri(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for e in v.values():
            yield from _gia_tri(e)
    elif isinstance(v, list):
        for e in v:
            yield from _gia_tri(e)


def quet(rong: bool = False, ghi: bool = False) -> int:
    """Đếm khúc Hán còn sót trong trường _viet của ma trận ca. Trả số khúc sót khác nhau.
    ghi=True (chỉ lệnh `quet`): ghi khúc chưa dịch ra bao-cao/viet-hoa/khuc_thieu.json. Test không ghi: TV.THIEU gom cả khúc của
    các test khác trong cùng lượt pytest, ghi vào tệp đang commit làm bẩn cây (08/12/2026)."""
    sot = collections.Counter()

    def di(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and k.endswith("_viet"):
                    for s in _gia_tri(v):  # chỉ giá trị; khóa (chữ Hán gốc của bảng _khoa_viet, tu_dien_viet) được phép
                        for c in TV.KHUC.findall(s):
                            sot[c] += 1
                else:
                    di(v)
        elif isinstance(x, list):
            for v in x:
                di(v)

    for _, _, f in ca(rong):
        try:
            di(TV.them_viet(f()))
        except Exception:  # noqa: BLE001
            pass
    print(f"khúc Hán còn sót trong _viet: {len(sot)}; ví dụ: {[k for k, _ in sot.most_common(20)]}")
    if ghi:
        p = KIEM_KE.with_name("khuc_thieu.json")
        p.write_text(json.dumps(sorted(TV.THIEU), ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"khúc gốc chưa có bản dịch: {len(TV.THIEU)} → {p.relative_to(DU_AN)}")
    return len(sot)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=("kiem-ke", "lap-lo", "nhap", "quet"))
    ap.add_argument("--hep", action="store_true", help="kiem-ke / quet chỉ trên bộ ca chup_json + 3 thời điểm")
    ap.add_argument("--day", action="store_true", help="quet trên ma trận rộng")
    ap.add_argument("--model", default="claude-opus-5-5")
    a = ap.parse_args()
    if a.lenh == "kiem-ke":
        kiem_ke(not a.hep)
    elif a.lenh == "lap-lo":
        lap_lo(a.model)
    elif a.lenh == "nhap":
        nhap()
    else:
        sys.exit(1 if quet(a.day, ghi=True) else 0)


if __name__ == "__main__":
    main()

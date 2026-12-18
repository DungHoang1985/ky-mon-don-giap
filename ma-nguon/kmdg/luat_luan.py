# -*- coding: utf-8 -*-
"""SD-3 bản 3 (ke-hoach/KE_HOACH_LOI_LUAN_SUY_DIEN.md bản 3): MẪU THỬ bộ chạy "luật luận theo việc" — luật dựng LÚC XÂY DỰNG
(Claude + Gemini carbon luận độc lập, phản biện chéo, Claude chọn theo quy tắc sách), lưu thành tệp cố định
`quy-tac/luat-luan/<HE>/<ma_muc>.json`; lúc người dùng lập bàn máy chỉ đọc tệp, KHÔNG gọi AI.

CHƯA ghép vào lời luận, chưa chép web (anh Dũng duyệt kế hoạch bản 3 trước khi chạy hàng loạt). Không tệp engine nào gọi mô-đun này.

Đặc tả luật (khóa, nguyên tử điều kiện, luật quyết định): `bao-cao/luot-sd3/DAC_TA_LUAT.md` — mô-đun này là bản máy của đặc tả đó.

Luật quyết định (cố định, không do AI đặt — DAC_TA_LUAT mục 4):
- Luật bị loại khi điều kiện lặp đúng điều kiện một câu sách của việc (câu sách đã chạy trước, luật chỉ lấp chỗ trống) — `trung_cau`.
- Chặn: cung vai `ta` / `mong_*` Không vong theo giờ → không kết luận "tốt" (LL-SD-05).
- Kết luận khi: có luật áp, MỌI luật áp cùng một chiều, và (≥ 1 luật "manh" hoặc ≥ 2 luật "vua"). Còn lại → "chua_du": nói thẳng
  "chưa đủ căn cứ để nói tốt hay xấu" kèm yếu tố tốt / xấu đang thấy ở phía người hỏi.
"""
import json
from dataclasses import dataclass, field
from pathlib import Path

from . import bang_tot_xau as B
from .suy_dien import CUC_TINH, Cung, VUONG, cung_db, cung_mp, cung_pb, quan_he

GOC = Path(__file__).resolve().parents[2]
THU_MUC_LUAT = GOC / "quy-tac" / "luat-luan"

XET_VAI = {"vuong", "cua", "sao", "than", "cua_ten", "sao_ten", "than_ten", "cach", "buc_che", "mo_hinh", "khong"}
QUAN_HE = {"a_sinh_b", "b_sinh_a", "a_khac_b", "b_khac_a", "hoa", "cung"}
VAI_CHUNG = {"PB": ("值符", "值使", "日干", "时干"),
             "DB": ("值符", "值使", "日干", "时干", "年干", "月干", "年命"),
             "MP": ("时干", "天乙", "地乙", "太乙", "年命")}
CHI_PB_DB = {"cach", "mo_hinh"}          # Minh Pháp: MP-LD không xếp cách tốt / xấu, không nói mộ / hình (suy_dien.cung_mp)
KET = {"tot", "xau"}
SUC = {"manh", "vua"}


class LuatSai(ValueError):
    """Tệp luật không đúng đặc tả."""


# ---------------------------------------------------------------- đọc và kiểm tệp luật
def _kiem_nguyen_tu(he: str, a: dict, vai_hop_le: set, noi: str) -> None:
    if not isinstance(a, dict):
        raise LuatSai(f"{noi}: nguyên tử phải là đối tượng")
    if "khong_phai" in a:
        if set(a) != {"khong_phai"}:
            raise LuatSai(f"{noi}: 'khong_phai' đứng riêng")
        return _kiem_nguyen_tu(he, a["khong_phai"], vai_hop_le, noi + ".khong_phai")
    x = a.get("xet")
    if x == "quan_he":
        if a.get("a") not in vai_hop_le or a.get("b") not in vai_hop_le or a["a"] == a["b"]:
            raise LuatSai(f"{noi}: vai quan hệ lạ {a.get('a')!r}, {a.get('b')!r}")
        la = a.get("la")
        if not la or not isinstance(la, list) or not set(la) <= QUAN_HE:
            raise LuatSai(f"{noi}: 'la' của quan_he phải là danh sách con của {sorted(QUAN_HE)}")
        return
    if x not in XET_VAI:
        raise LuatSai(f"{noi}: 'xet' lạ {x!r}")
    if he == "MP" and x in CHI_PB_DB:
        raise LuatSai(f"{noi}: Minh Pháp không có '{x}' (MP-LD không xếp)")
    if a.get("vai") not in vai_hop_le:
        raise LuatSai(f"{noi}: vai lạ {a.get('vai')!r}")
    la = a.get("la")
    if x == "vuong" and la not in ("vuong_tuong", "huu_tu"):
        raise LuatSai(f"{noi}: vuong.la phải là vuong_tuong / huu_tu")
    if x in ("cua", "sao", "than", "cach") and la not in ("tot", "xau"):
        raise LuatSai(f"{noi}: {x}.la phải là tot / xau")
    if x in ("cua_ten", "sao_ten", "than_ten") and not (isinstance(la, list) and la and all(isinstance(c, str) and len(c) == 1
                                                                                             for c in la)):
        raise LuatSai(f"{noi}: {x}.la phải là danh sách chữ đơn")
    if x == "buc_che" and la not in ("buc", "che"):
        raise LuatSai(f"{noi}: buc_che.la phải là buc / che")


def kiem_tep(he: str, muc: str, d: dict) -> None:
    """Kiểm một tệp luật theo đặc tả (vai, nguyên tử, ket, suc, căn cứ, lời không chữ Hán). Lỗi → LuatSai."""
    e = CUC_TINH.get((he, muc))
    if e is None:
        raise LuatSai(f"{he} {muc}: không có trong cuc_tinh_vai.csv")
    vai_viec = {v for ph in e["phia"].values() for v in ph}
    vai_hop_le = vai_viec | set(VAI_CHUNG[he])
    if d.get("he") != he or d.get("muc") != muc:
        raise LuatSai("he / muc trong tệp không khớp")
    ma_da = set()
    for i, l in enumerate(d.get("luat", [])):
        noi = f"luat[{i}]"
        if l.get("ma") in ma_da or not l.get("ma"):
            raise LuatSai(f"{noi}: mã trùng / rỗng")
        ma_da.add(l["ma"])
        if l.get("ket") not in KET or l.get("suc") not in SUC:
            raise LuatSai(f"{noi}: ket / suc sai")
        if not l.get("khi"):
            raise LuatSai(f"{noi}: thiếu điều kiện")
        for j, a in enumerate(l["khi"]):
            _kiem_nguyen_tu(he, a, vai_hop_le, f"{noi}.khi[{j}]")
        cc = l.get("can_cu") or []
        if not cc or not all(c.get("sach") and isinstance(c.get("trang_pdf"), int) and len(c.get("cau", "")) >= 4 for c in cc):
            raise LuatSai(f"{noi}: mỗi luật cần ≥ 1 căn cứ có sách, trang_pdf (số), câu nguyên văn ≥ 4 chữ")
        loi = l.get("loi", "")
        if not loi or any("一" <= ch <= "鿿" for ch in loi):
            raise LuatSai(f"{noi}: 'loi' rỗng hoặc có chữ Hán")


def doc_luat(he: str, muc: str, thu_muc: Path | None = None) -> dict | None:
    p = (thu_muc or THU_MUC_LUAT) / he / f"{muc}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    kiem_tep(he, muc, d)
    return d


# ---------------------------------------------------------------- ngữ cảnh một bàn
@dataclass
class NguCanhLuat:
    he: str
    vai_cung: dict                      # vai → tập cung (rỗng = chưa định vị được: thiếu đầu vào)
    lay_cung: object                    # p → Cung
    cuc_tinh: dict                      # vai → cực tính (một phía)
    _cache: dict = field(default_factory=dict)

    def cung(self, p: int) -> Cung:
        if p not in self._cache:
            self._cache[p] = self.lay_cung(p)
        return self._cache[p]


def nc_pb(kq, ld, muc: str) -> NguCanhLuat:
    from .l5_yeu_to import NguCanh
    tt = kq.tu_tru
    nc = NguCanh(kq.ban, tt.nam, tt.thang, tt.ngay, None, kq.ban.tham_so, kq.trang_thai, kq.cach_cuc)
    vc = {v: {x.cung for x in xs} for v, xs in ld.vai.items()}
    for v, spec in (("值符", "值符"), ("值使", "值使"), ("日干", f"can:{tt.ngay[0]}" if tt.ngay else None),
                    ("时干", f"can:{kq.ban.cuc.gio[0]}")):
        try:
            vc.setdefault(v, {x.cung for x in nc.vi_tri(spec)} if spec else set())
        except Exception:  # noqa: BLE001 — vai chung không định vị được: để rỗng (luật dùng nó không áp)
            vc.setdefault(v, set())
    return NguCanhLuat("PB", vc, lambda p: cung_pb(kq, p), CUC_TINH[("PB", muc)]["phia"].get("-", {}))


def nc_db(nc, ldm, muc: str) -> NguCanhLuat:
    from .l5_duong_ban_yeu_to import vi_tri
    vc = {v: {x.cung for x in xs} for v, xs in ldm.vi_tri.items()}
    for v in VAI_CHUNG["DB"]:
        try:
            vc.setdefault(v, {x.cung for x in vi_tri(nc, v)})
        except Exception:  # noqa: BLE001
            vc.setdefault(v, set())
    return NguCanhLuat("DB", vc, lambda p: cung_db(nc, p), CUC_TINH[("DB", muc)]["phia"].get("-", {}))


def nc_mp(kq, ldm, muc: str) -> NguCanhLuat:
    vc = {}
    for d in ldm.dung:
        if d.cung is not None:
            vc.setdefault(d.vai, set()).add(d.cung)
    ten = kq.trang_thai.cung_ten
    for v in VAI_CHUNG["MP"]:
        vc.setdefault(v, {ten[v]} if ten.get(v) is not None else set())
    return NguCanhLuat("MP", vc, lambda p: cung_mp(kq, p), CUC_TINH[("MP", muc)]["phia"].get("-", {}))


# ---------------------------------------------------------------- xét nguyên tử
def _xep(he: str, loai: str, chu: str | None) -> str | None:
    return B.xep(he, loai, chu) if chu else None


def _mot_cung(he: str, c: Cung, x: str, la) -> bool:
    if x == "vuong":
        v = VUONG.get(c.vuong, 0) if c.vuong else 0
        return v > 0 if la == "vuong_tuong" else v < 0
    if x in ("cua", "sao", "than"):
        chu = {"cua": c.mon, "sao": c.sao, "than": c.than}[x]
        loai = {"cua": "mon", "sao": "sao", "than": "than"}[x]
        xl = _xep(he, loai, chu)
        if he == "MP" and x == "than" and xl == B.THEO_VUONG:
            xl = B.CAT if VUONG.get(c.than_vuong, 0) > 0 else B.HUNG
        return xl == (B.CAT if la == "tot" else B.HUNG)
    if x in ("cua_ten", "sao_ten", "than_ten"):
        return {"cua_ten": c.mon, "sao_ten": c.sao, "than_ten": c.than}[x] in la
    if x == "cach":
        return any(l == ("cat" if la == "tot" else "hung") for l, _, _ in c.cach)
    if x == "buc_che":
        return c.buc_che == ("迫" if la == "buc" else "制")
    if x == "mo_hinh":
        return bool(c.mo_hinh)
    if x == "khong":
        return c.khong_gio
    raise LuatSai(x)


def xet(n: NguCanhLuat, a: dict) -> bool | None:
    """True / False; None = không xét được (vai chưa định vị — thiếu đầu vào)."""
    if "khong_phai" in a:
        r = xet(n, a["khong_phai"])
        return None if r is None else not r
    if a["xet"] == "quan_he":
        pa, pb = n.vai_cung.get(a["a"]) or set(), n.vai_cung.get(a["b"]) or set()
        if not pa or not pb:
            return None
        return all(quan_he(x, y) in a["la"] for x in pa for y in pb)
    ps = n.vai_cung.get(a["vai"]) or set()
    if not ps:
        return None
    return all(_mot_cung(n.he, n.cung(p), a["xet"], a.get("la")) for p in ps)


# ---------------------------------------------------------------- chạy luật một bàn
def nhom_doc_lap(ap: list) -> set:
    """Nhóm căn cứ của các luật áp: hai luật "vừa" chỉ đủ kết luận khi dựa trên HAI câu sách khác nhau (căn cứ đầu tiên khác nhau).
    Chặn đếm đôi một câu sách áp lên nhiều vai / nhiều cung (phản biện chéo DT-JE, DB-HN 10/12/2026)."""
    return {(l["can_cu"][0]["sach"], l["can_cu"][0]["trang_pdf"], l["can_cu"][0]["cau"]) for l in ap}


def chay(n: NguCanhLuat, d: dict) -> dict:
    """{ket_luan: 'tot' | 'xau' | 'chua_du', luat_ap: [luật], chua_xet: [mã], chan: [ý], yeu_to: {tot: [lời], xau: [lời]}}."""
    ap, chua = [], []
    for l in d["luat"]:
        if l.get("trung_cau"):
            continue
        rs = [xet(n, a) for a in l["khi"]]
        if any(r is False for r in rs):
            continue
        if any(r is None for r in rs):
            chua.append(l["ma"])
            continue
        ap.append(l)
    chan = []
    for v, ct in n.cuc_tinh.items():
        if ct in ("ta", "mong_dat", "mong_hop", "muc_tieu"):
            for p in sorted(n.vai_cung.get(v) or ()):
                if n.cung(p).khong_gio:
                    chan.append({"vai": v, "cung": p, "ma": "LL-SD-05", "loi": "cung Không vong theo giờ: chưa có lực"})
    chieu = {l["ket"] for l in ap}
    ket = "chua_du"
    if len(chieu) == 1:
        k = next(iter(chieu))
        manh = sum(l["suc"] == "manh" for l in ap)
        if (manh >= 1 or len(nhom_doc_lap(ap)) >= 2) and not (k == "tot" and chan):
            ket = k
    yt = {"tot": [l["loi"] for l in ap if l["ket"] == "tot"], "xau": [l["loi"] for l in ap if l["ket"] == "xau"]}
    return {"ket_luan": ket, "luat_ap": [l["ma"] for l in ap], "chua_xet": chua, "chan": chan, "yeu_to": yt}

# -*- coding: utf-8 -*-
"""Bốn điều BẤT BIẾN của phần nhìn thấy ngay (`loi_luan.nhin_ngay`), đối chiếu với DỮ LIỆU GỐC của máy (Thủy Còi quyết 23/12/2026 sau khi
Gemini soát 4b38bce). Chữ mong đợi viết riêng ở đây, không mượn hàm ghép ở kmdg/tra_loi.py: mã ghép sai thì phải trượt.

(a) đủ cảnh báo, điều kiện tạm: mọi dòng `canh_bao_toan_ban`, câu máy chưa xét được, «chỉ theo câu sách phụ», lưu ý đi xe / thuyền, điều trái
    chiều của lời đầy đủ đều có ở phần nhìn thấy ngay, và đứng trước Nên làm;
(b) hướng được khuyên đi không có câu xấu của chính việc (chiều tính theo phía người hỏi như bảng hướng ghi);
(c) mỗi lời xin nhập: thử thật từng giá trị của ĐÚNG ô ấy qua lối vào công khai thì kết luận đổi; xin cả hai ô thì từng ô riêng không đổi mà đủ
    hai ô thì đổi; ngược lại, hướng đổi được kết luận thì lời phải xin hướng hoặc nêu điều trái chiều theo hướng;
(d) câu đầu, độ rõ và Nên làm không trái nhau.

    python cong_cu/bat_bien_nhin_ngay.py --phan 0/3              # bộ quét 2.928 lượt
    python cong_cu/bat_bien_nhin_ngay.py --phan 0/3 --ngau 1500  # lượt ngẫu nhiên có nhập hướng, năm sinh, ngày sinh, phía
"""
import argparse
import random
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))
from kmdg import xuat_json as X  # noqa: E402
from kmdg.l0_lich import can_chi_ngay  # noqa: E402
from kmdg.co_so import LUC_THAP  # noqa: E402
from kmdg.nhan_cau_bang import NHAN_CAU  # noqa: E402

HUONG = (1, 2, 3, 4, 6, 7, 8, 9)
# 60 ngày liền nhau phủ đủ 60 can chi ngày (đầu vào thật là ngày dương lịch)
NGAY = [(date(1985, 1, 1) + timedelta(days=i)).isoformat() for i in range(60)]
XUAT_HANH = ("L5D-CX-", "DT-CH-", "L5M-ZS-50")
# cảnh báo gốc → chữ phải có ở phần nhìn ngay (một trong các chữ). «lần lượt mọi dòng phải thuộc ít nhất một loại».
CANH_BAO = ((re.compile(r"nằm yên"), ("chậm", "chưa rõ nhanh hay chậm")),
            (re.compile(r"phía đối diện"), ("đảo lại", "phải làm lại", "chưa rõ nhanh hay chậm")),
            (re.compile(r"không nên chọn giờ này"), ("không nên chọn giờ này",)),
            (re.compile(r"dấu hiệu xấu(?!.*không nên chọn)"), ("dấu hiệu xấu chung",)))


def goi(muc, t, **k):
    if muc.startswith("DT-"):
        return X.lap_luan_doan_json(t, muc, **k)["luan_doan"]
    if muc.startswith("DB-"):
        k = {{"nien_menh": "nam_menh"}.get(a, a): b for a, b in k.items()}
        if "huong" in k:
            from kmdg.l5_duong_ban_dung_than import MUC
            from kmdg.loi_luan_duong_ban import vai_huong
            p = k.pop("huong")
            k["vai_chon"] = {t_: [f"cung:{p}"] for t_ in vai_huong(MUC[muc])}
        return X.lap_luan_doan_muc_chuyen_ban_json(t, muc, **k)["luan_doan"]
    if "huong" in k:
        k["cung_phuong"] = k.pop("huong")
    return X.lap_luan_doan_muc_minh_phap_json(t, muc, **k)["luan_doan"]


def _chu(nn, *phan):
    return " ".join(e["loi"] for e in nn if not phan or e["phan"] in phan)


def du_canh_bao(ld) -> list:
    ll, loi = ld["loi_luan"], []
    nn = ll["nhin_ngay"]
    truoc, het = _chu(nn, "ket_qua", "nen_lam"), _chu(nn)
    vi_tri = [e["phan"] for e in nn]
    if "nen_lam" in vi_tri and "ket_qua" in vi_tri[vi_tri.index("nen_lam"):]:
        loi.append("(a) kết quả, cảnh báo đứng sau Nên làm")
    for s in ll["canh_bao_toan_ban"]:
        loai = [chu for mau, chu in CANH_BAO if mau.search(s)]
        if not loai:
            loi.append(f"(a) cảnh báo lạ, chưa có chữ mong đợi: {s}")
        loi += [f"(a) mất cảnh báo {chu[0]!r}: {s[:80]}" for chu in loai if not any(c in truoc for c in chu)]
    if any("máy chưa xét được điều kiện này" in y["loi"] for y in ll["vi_sao"]) and "máy chưa xét được" not in het:
        loi.append("(a) mất điều kiện: còn điều máy chưa xét được")
    if "câu sách phụ" in ll["nghieng_loi"] and "chỉ có lời phụ" not in het:
        loi.append("(a) mất điều kiện: chỉ theo lời phụ")
    if any("lưu ý khi đi xe" in y["loi"].lower() for y in ll["vi_sao"]) and "Lưu ý khi đi xe" not in het:
        loi.append("(a) mất lưu ý khi đi xe, đi thuyền")
    if any(e["phan"] == "trai_chieu" for e in ll["tra_loi"]) and "trai_chieu" not in vi_tri:
        loi.append("(a) mất điều trái chiều")
    if any("câu đầu vẫn là lời khuyên chính" in e["loi"] or "Câu đầu vẫn là" in e["loi"] for e in ll["tra_loi"]) and "chính vẫn là:" not in het:
        loi.append("(a) mất câu nhắc lời khuyên chính")
    return loi


def cau_xau_cua_viec(h: dict) -> list:
    """Mã câu xấu của chính việc ở một hướng, theo lý do ghi ở bảng hướng."""
    ra = []
    for y in h["ly_do"]:
        if y["loai"] != "sach" or y["ma"].startswith(XUAT_HANH) or y["ma"] not in NHAN_CAU:
            continue
        tc = NHAN_CAU[y["ma"]][0]
        if "nên có lợi cho bạn" in y["loi"]:
            tc = "cat"
        elif "nên bất lợi cho bạn" in y["loi"]:
            tc = "hung"
        if tc == "hung":
            ra.append(y["ma"])
    return ra


TEN = {1: "Bắc", 2: "Tây Nam", 3: "Đông", 4: "Đông Nam", 6: "Tây Bắc", 7: "Tây", 8: "Đông Bắc", 9: "Nam"}
MAU_TEN = re.compile(r"(?<!\w)(Tây Nam|Tây Bắc|Đông Nam|Đông Bắc|Bắc|Nam|Đông|Tây)(?!\w)")
KHUYEN = re.compile(r"thì nên đi|nơi đến nên ở hướng|là hướng sách xếp thuận")


def huong_khuyen_sach(ld) -> list:
    gy, loi = ld["goi_y_huong"], []
    if not gy or not gy["huong"]:
        return []
    xau = {TEN[h["cung"]]: cau_xau_cua_viec(h) for h in gy["huong"]}
    for k in ("nhin_ngay", "tra_loi"):
        for e in ld["loi_luan"][k]:
            for v in re.split(r"[;.]", e["loi"]):
                if KHUYEN.search(v):
                    loi += [f"(b) khuyên hướng {t} có câu xấu của chính việc {xau[t]}: {v.strip()[:90]}" for t in MAU_TEN.findall(v) if xau[t]]
    return loi


def xin_nhap_dung(muc, t, k, ld) -> list:
    ll, loi = ld["loi_luan"], []
    ng, xin = ll["nghieng"], [e for e in ll["nhin_ngay"] if e["phan"] == "doi_ket_luan"]
    gia_tri = {"nien_menh": LUC_THAP, "ngay_sinh": NGAY, "huong": HUONG, "vai_ta": "主客"}

    def doi(**them):
        return goi(muc, t, **{**k, **them})["loi_luan"]["nghieng"] != ng
    ca_hai = [e["khoa"] for e in xin if e.get("ca_hai")]
    for e in xin:
        o = e["khoa"]
        ten = {"nien_menh": "năm sinh", "ngay_sinh": "ngày sinh", "huong": "hướng", "vai_ta": "bên"}[o]
        if ten not in _chu(ll["nhin_ngay"], "doi_ket_luan", "ket_qua"):
            loi.append(f"(c) nút {o} mà lời không nhắc {ten!r}")
        mot = any(doi(**{o: x}) for x in gia_tri[o])
        if o in ca_hai and mot:
            loi.append(f"(c) xin cả hai mà riêng {o} đã đổi được kết luận")
        elif o not in ca_hai and not mot:
            loi.append(f"(c) xin {o} nhưng thử hết giá trị ô ấy kết luận không đổi")
    if ca_hai and (sorted(ca_hai) != ["ngay_sinh", "nien_menh"] or not any(
            doi(nien_menh=x, ngay_sinh=y) for x in LUC_THAP[::7] + LUC_THAP[:10] for y in NGAY[:10])):
        loi.append("(c) xin cả hai ô nhưng đủ cả hai kết luận vẫn không đổi")
    co_cau_huong = any(cau_xau_cua_viec(h) for h in (ld["goi_y_huong"] or {}).get("huong", ()))
    if ng == "tot" and co_cau_huong and "huong" not in k and not any(e["khoa"] == "huong" for e in xin) and not any(
            e["phan"] == "trai_chieu" and "ơi đến" in e["loi"] for e in ll["nhin_ngay"]) and any(doi(huong=p) for p in HUONG):
        loi.append("(c) hướng đổi được kết luận mà không xin hướng, không nêu điều trái chiều theo hướng")
    return loi


# «lời xấu» của riêng một hướng đi không trái kết luận về việc; «lời xấu cho chính việc này» thì trái
NGUOC_THUAN = re.compile(r"hoãn|kém lợi|nên cẩn thận|xấu chung|lời xấu cho chính việc|khác chiều|ngược nhau|trái nhau|máy chưa xét|mới là tạm|trắc trở|dễ chậm")


def khong_trai_nhau(ld) -> list:
    ll, gy, loi = ld["loi_luan"], ld["goi_y_huong"], []
    ng, nn = ll["nghieng"], ll["nhin_ngay"]
    dau, het, lam = nn[0]["loi"], _chu(nn), _chu(nn, "nen_lam")
    mo = {"tot": r"^(?:Nghiêng về thuận|Sách nói việc này nghiêng về thuận|Có khả năng được việc)",
          "xau": r"^(?:Nghiêng về không thuận|Vay lúc này nghiêng về không thành)"}.get(ng)
    if mo and not re.search(mo, dau) or not mo and re.search(r"^(?:Sách nói việc này n|N)ghiêng về", dau):
        loi.append(f"(d) câu đầu ngược kết luận {ng}: {dau[:80]}")
    if "chưa nên" in dau and ng != "xau":
        loi.append(f"(d) «chưa nên» ở kết luận {ng}: {dau[:90]}")
    if ng == "tot" and re.search(r"Sách nói rõ|một chiều", het) and (m := NGUOC_THUAN.search(het)):
        loi.append(f"(d) nói rõ một chiều mà có ý ngược {m.group(0)!r}")
    if "hoãn" in lam and not re.search(r"hoãn|chưa nên", _chu(nn, "ket_qua")) and "không lợi" not in lam:
        loi.append("(d) Nên làm khuyên hoãn mà câu đầu không nói")
    if ng != "tot" and (m := re.search(r"Chủ động làm trước|đừng ngồi chờ|Đừng vội|thì nên đi\b", lam)):
        loi.append(f"(d) ra lệnh {m.group(0)!r} khi kết luận là {ng}")
    if re.search(r"hoãn|chưa nên", dau) and re.search(r"thì nên đi\b|Chủ động làm trước|bên chủ động lợi hơn", het):
        loi.append("(d) câu đầu khuyên chưa đi mà phần dưới giục đi")
    if "không thành thuận" in het and gy and gy["hang_dau"]["nen"]:
        loi.append("(d) nói đổi hướng cũng không thuận mà bảng có hướng thuận")
    return loi


def bat_bien(muc, t, k=None, ld=None, thu_nhap=True) -> list:
    """Mọi vi phạm của một lượt hỏi; [] = đạt."""
    k = k or {}
    ld = ld or goi(muc, t, **k)
    return du_canh_bao(ld) + huong_khuyen_sach(ld) + (xin_nhap_dung(muc, t, k, ld) if thu_nhap else []) + khong_trai_nhau(ld)


def ca_ngau_nhien(so: int, hat: int = 2312) -> list:
    """[(mục, thời điểm, đầu vào)]: chia đều ba hệ, có nhập hướng, năm sinh, ngày sinh, phía."""
    rd, ra = random.Random(hat), []
    ds = [[m["ma"] for m in f()] for f in (X.muc_json, X.muc_chuyen_ban_json, X.muc_minh_phap_json)]
    while len(ra) < so:
        muc = rd.choice(ds[len(ra) % 3])
        t = f"{rd.choice((2026, 2027))}-{rd.randint(1, 12):02d}-{rd.randint(1, 28):02d}T{rd.randint(0, 23):02d}:{rd.randint(0, 59):02d}:00+07:00"
        k = {o: rd.choice(gt) for o, gt, tl in (("nien_menh", LUC_THAP, .3), ("vai_ta", "主客", .3), ("huong", HUONG, .25 * muc.startswith("DT-")),
                                               ("ngay_sinh", NGAY, .25 * muc.startswith("DT-"))) if rd.random() < tl}
        ra.append((muc, t, k))
    return ra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phan", default="0/1")
    ap.add_argument("--ngau", type=int)
    a = ap.parse_args()
    from kmdg.tra_loi import TOI_DA_CHU, kiem_tra_loi, so_chu
    X.them_viet = lambda x: x   # không đụng loi_luan, chiếm phần lớn thời gian
    if a.ngau:
        ca = ca_ngau_nhien(a.ngau)
    else:
        import quet_tra_loi
        ca = [(m, t, {}) for _, m, t in quet_tra_loi.cac_ca(X)]
    i, n = map(int, a.phan.split("/"))
    dem, vd, dai = Counter(), {}, []
    for muc, t, k in ca[i::n]:
        try:
            ld = goi(muc, t, **k)
        except ValueError:
            dem["đầu vào bị từ chối"] += 1
            continue
        dem["lượt"] += 1
        dem["lời xin nhập đã thử"] += sum(e["phan"] == "doi_ket_luan" for e in ld["loi_luan"]["nhin_ngay"])
        if (c := so_chu(ld["loi_luan"]["nhin_ngay"])) > TOI_DA_CHU:
            dai.append((c, muc, t[:16], k))
        for e in bat_bien(muc, t, k, ld) + [x for x in kiem_tra_loi(ld["loi_luan"], ld["goi_y_huong"], muc) if "quá " not in x]:
            dem["LỖI " + e[:45]] += 1
            vd.setdefault(e[:45], []).append(f"{muc} {t[:16]} {k}: {e}")
    print(dict(dem))
    print("vượt trần chữ:", len(dai), dict(Counter(m for _, m, _, _ in dai).most_common()), "dài nhất:", sorted(dai, key=lambda x: -x[0])[:4])
    for ds in vd.values():
        print(*ds[:3], sep="\n   ")
    return bool(vd)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())

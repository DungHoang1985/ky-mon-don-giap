# -*- coding: utf-8 -*-
"""SD-4 tiêu chí T5: dựng 20 mẫu lời luận mỗi hệ (hạt cố định) cho người đọc thử, hiện như web (nhãn KM_LOAI_Y của
web/moi/module/ky-mon.js: Sách / Thế cung / Suy luận / Cần nhập).

    python cong_cu/sd4_mau_doc_thu.py --ra ../bao-cao/luot-sd4/mau_truoc     # trên mã chưa sửa
    python cong_cu/sd4_mau_doc_thu.py --ra ../bao-cao/luot-sd4/mau_sau       # sau khi sửa (cùng hạt → cùng ca)
    python cong_cu/sd4_mau_doc_thu.py --ra ../bao-cao/luot-sd4/mau_dt --chi-ket-luan   # thêm bộ T5a (chỉ mẫu có kết luận)
Ghi <ra>_pb.md, <ra>_db.md, <ra>_mp.md.
"""
import argparse
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

NHAN = {"sach": "Sách", "bo_tro": "Hoàn cảnh", "suy_luan": "Suy luận", "thieu": "Cần nhập"}   # «Hoàn cảnh»: anh chốt SD-4 câu 4 (17/12)
HAT = 1712
SO_MAU = 20
KET_LUAN = ("tot", "xau")   # T5 tách (D, 17/12/2026): T5a chấm trên mẫu có kết luận; T5b = tỉ lệ có kết luận
NAM = ("甲子", "丙寅", "庚午", "癸酉", "乙巳", "丁卯")
NAM_VIET = {"甲子": "Giáp Tý", "丙寅": "Bính Dần", "庚午": "Canh Ngọ", "癸酉": "Quý Dậu", "乙巳": "Ất Tỵ", "丁卯": "Đinh Mão"}


def _ve(tieu_de: str, ld: dict) -> str:
    ll, gy = ld["loi_luan"], ld.get("goi_y_huong")
    ra = [f"## {tieu_de}", "**Kết quả (tầng 1):**"] + [f"- {s}" for s in ll["ket_qua"]]
    dong = lambda y: f"- [{NHAN.get(y['loai'], y['loai'])}] {y['loi']}"   # noqa: E731
    ra += ["", "**Vì sao (tầng 2):**"] + [dong(y) for y in ll["vi_sao"] if y.get("lop_hien", "chinh") == "chinh"]
    # SD-4 sau đọc thử (B): web thu ý lớp chuyen_sau và tên cách cổ vào «Chuyên sâu» (đóng sẵn)
    sau = [dong(y) for y in ll["vi_sao"] if y.get("lop_hien") == "chuyen_sau"] + [
        f"- Tên sách của ý «{y['loi'][:60]}»: {y['ten_cach']}" for y in ll["vi_sao"] if y.get("ten_cach")]
    if sau:
        ra += ["", "**Chuyên sâu (web đóng sẵn, bấm mới mở):**"] + sau
    if ll.get("can_nhap_them"):
        ra += ["", "**Cần nhập thêm:**"] + [f"- {c['loi']}" for c in ll["can_nhap_them"]]
    if gy and gy.get("huong"):
        from kmdg.goi_y_huong import XEP_LOI
        ra += ["", "**Hướng:** " + "; ".join(f"{h['phuong']}: {XEP_LOI[h['xep']]}" for h in gy["huong"])]
    return "\n".join(ra) + "\n"


def dung(ra: Path, chi_ket_luan: bool = False) -> None:
    from kmdg import xuat_json as X
    from kmdg.l5_dung_than import MUC as MUC_PB
    from kmdg import l5_duong_ban_dung_than as DB
    from kmdg import l5_minh_phap_dung_than as MP
    TEN = {m["ma"]: m["ten_viet"] for f in (X.muc_json, X.muc_chuyen_ban_json, X.muc_minh_phap_json) for m in f()}
    # Hai luồng ngẫu nhiên cùng hạt (Codex vòng 1 điểm 1, 18/12/2026): `rd` chỉ rút bộ chuẩn → bộ chuẩn (T5b) giống hệt khi bật / tắt
    # --chi-ket-luan; `rd_kl` phát lại đúng chuỗi rút cũ (chuẩn rồi T5a, từng hệ) → bộ T5a giữ nguyên bộ đã chấm ở 85edafe.
    rd, rd_kl = random.Random(HAT), random.Random(HAT)
    goc = datetime(2023, 1, 1, tzinfo=timezone(timedelta(hours=7)))

    def tg(r):
        return (goc + timedelta(minutes=r.randrange(0, 4 * 365 * 24 * 60))).replace(second=0).isoformat()

    def rut_chuan(r, muc):
        ds = r.sample(sorted(muc), SO_MAU)
        return [(ma, tg(r), (r.choice(NAM) if r.random() < 0.7 else None)) for ma in ds]

    he = {
        "pb": (MUC_PB, lambda t, ma, nm: X.lap_luan_doan_json(t, ma, nien_menh=nm)["luan_doan"],
               lambda ma: TEN[ma]),
        "db": (DB.MUC, lambda t, ma, nm: X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc=ma, nam_menh=nm)["luan_doan"],
               lambda ma: TEN[ma]),
        "mp": (MP.MUC, lambda t, ma, nm: X.lap_luan_doan_muc_minh_phap_json(
            thoi_diem=t, muc=ma, nien_menh=nm, **({"cung_phuong": 7} if ma == "MP-LR" else {}))["luan_doan"],
               lambda ma: TEN[ma]),
    }
    for k, (muc, ham, ten) in he.items():
        phan = [f"# Mẫu lời luận ({k}, hạt {HAT}, {SO_MAU} mẫu, máy sinh)\n"]
        co_kl = 0
        for i, (ma, t, nm) in enumerate(rut_chuan(rd, muc), 1):
            ld = ham(t, ma, nm)
            co_kl += ld["loi_luan"]["nghieng"] in KET_LUAN
            ngay = datetime.fromisoformat(t).strftime("%d/%m/%Y %H:%M")
            phan.append(_ve(f"Mẫu {i}: {ten(ma)} — {ngay}; " + (f"năm sinh {NAM_VIET[nm]}" if nm else "chưa nhập năm sinh"), ld))
        Path(f"{ra}_{k}.md").write_text("\n".join(phan), encoding="utf-8", newline="\n")
        print(f"ghi {ra}_{k}.md — T5b tỉ lệ có kết luận tốt / xấu: {co_kl} / {SO_MAU}")
        if chi_ket_luan:   # T5a: 20 mẫu CÓ kết luận (luồng riêng rd_kl, không chạm bộ chuẩn)
            rut_chuan(rd_kl, muc)   # phát lại phần rút chuẩn trên luồng T5a, giữ thứ tự rút như bản đã chấm
            phan, n, thu = [f"# Mẫu lời luận có kết luận ({k}, hạt {HAT}, {SO_MAU} mẫu, máy sinh — T5a)\n"], 0, 0
            while n < SO_MAU:
                ma, t, nm = rd_kl.choice(sorted(muc)), tg(rd_kl), (rd_kl.choice(NAM) if rd_kl.random() < 0.7 else None)
                ld, thu = ham(t, ma, nm), thu + 1
                if ld["loi_luan"]["nghieng"] not in KET_LUAN:
                    continue
                n += 1
                ngay = datetime.fromisoformat(t).strftime("%d/%m/%Y %H:%M")
                phan.append(_ve(f"Mẫu {n}: {ten(ma)} — {ngay}; " + (f"năm sinh {NAM_VIET[nm]}" if nm else "chưa nhập năm sinh"),
                                ld))
            Path(f"{ra}_{k}_kl.md").write_text("\n".join(phan), encoding="utf-8", newline="\n")
            print(f"ghi {ra}_{k}_kl.md ({SO_MAU} mẫu có kết luận / {thu} lần rút)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ra", required=True)
    ap.add_argument("--chi-ket-luan", action="store_true", help="ghi thêm <ra>_<hệ>_kl.md: 20 mẫu có kết luận (T5a)")
    a = ap.parse_args()
    dung(Path(a.ra), a.chi_ket_luan)

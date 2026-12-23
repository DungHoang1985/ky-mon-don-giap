# -*- coding: utf-8 -*-
"""SD-4 (lượt «lời dễ hiểu», ke-hoach/KE_HOACH_SD4_LOI_DE_HIEU.md tiêu chí T1): khung ngoài lời của đầu ra luận đoán.

Lượt SD-4 chỉ được đổi LỜI người dùng đọc. Công cụ này bỏ mọi chuỗi lời (khóa trong `KHOA_LOI`) khỏi khối `luan_doan`
(gồm `loi_luan`, `goi_y_huong` và phần luận của từng hệ), giữ phần còn lại (nghiêng, tạm thời, mã câu, nguồn, xếp hướng,
điểm…) rồi băm md5 từng ca. Bản chụp: `du-lieu-kiem-thu/sd4_khung_truoc.json` — chụp từ main 770481f (SD-4 chỉ đổi lời), chụp
lại 17/12/2026 tối sau quyết định anh Dũng E-e / SD-4: đúng 7 ca Dương Bàn đổi có chủ đích (5 DB-GZ, 1 DB-QT, 1 DB-HN — danh sách
`bao-cao/luot-sd4/khung_lech_quyet_dinh_17_12.txt`). Chụp lại 18/12/2026 (điều phối Claude, hậu kiểm B1 / B2(i), nhánh
`ky-mon-tac-vu`): 2.206 ca đổi, ĐÃ SO ĐỘC LẬP main ↔ nhánh — chỉ đổi khóa `*_viet` (B1), thêm `ghi_chu_ky_thuat` (B1) và bỏ dòng
L5M-DT-46 ở ca Minh Pháp chưa có kết luận (B2(i)); 0 ca lệch khác, 0 ca đổi nghiêng; hai ca cố ý sai đều bị bắt
(`bao-cao/luot-sd4/kiem_khung_18_12/`). Thước đo (`bo_loi`, `KHOA_LOI`) KHÔNG đổi.
Chụp lại 22/12/2026 (nhánh Dung/nt-ghi-chu-ky-thuat): 1.878 ca Phi Bàn đổi vì ghi chú biên tập của câu chuyển từ `ghi_chu` sang
`ghi_chu_ky_thuat`; trả lại `ghi_chu` như cũ thì 0 / 2.316 ca lệch so bản chụp trước.
Chụp lại 22/12/2026 (bỏ ngoặc lặp «Sinh môn (Sinh môn)»): 228 ca đổi; tắt bước bỏ ngoặc thì 0 / 2.316 ca lệch.

    python cong_cu/sd4_khung.py --ghi    # chụp lại (chỉ dùng trên mã chưa sửa lời)
    python cong_cu/sd4_khung.py          # so với bản chụp; mã thoát 0 = khớp
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

TEP = GOC.parent / "du-lieu-kiem-thu" / "sd4_khung_truoc.json"
# khóa mang lời người dùng đọc (đổi được ở SD-4). Chỉ che khi giá trị là chuỗi / danh sách chuỗi (giữ kiểu); khóa trùng tên mà
# là bảng (vd `quyet_sach.phuong` theo cung, có nguồn) vẫn so đủ. Nguồn (`nguon`, kể cả `trang_thai`) không che (Codex vòng 1 điểm 1).
KHOA_LOI = frozenset(("loi", "ket_qua", "nghieng_loi", "canh_bao_toan_ban", "phuong", "noi", "ban_than"))
# khóa trình bày (SD-4 sau đọc thử, 17/12/2026 tối): `vi_sao[].lop_hien` (lớp chính / Chuyên sâu) và `vi_sao[].ten_cach` (tên cách cổ
# tách khỏi lời) chỉ quyết định chỗ hiện, không phải luận — bỏ khỏi khung (đúng / sai lớp do test_sd4_sau_doc_thu.py kiểm).
# `loi_luan.tra_loi` (23/12/2026): khối lời mới theo khuôn anh duyệt, chỉ là lời ghép từ các phần đã so; đúng / sai do test_tra_loi.py kiểm.
KHOA_TRINH_BAY = frozenset(("lop_hien", "ten_cach", "tra_loi", "nhin_ngay"))
THOI_DIEM = ("2026-12-08T17:45:00+07:00", "2026-03-21T09:05:00+07:00", "2026-07-02T23:35:00+07:00",
             "2025-02-03T23:45:00+07:00", "2024-10-15T13:20:00+07:00", "2023-05-06T05:50:00+07:00")
NIEN = ("乙巳", None, "甲子", "丁卯", None, "庚午")
# Phi Bàn: thêm 3 mục × 360 giờ liên tiếp (mỗi giờ Tý / Sửu… trong 30 ngày) để phủ nhiều bàn
MUC_DAI = ("DT-TJ", "DT-BJ", "DT-BN")
SO_GIO_DAI = 360


def _che(v):
    """Lời → dấu giữ kiểu: chuỗi → '<loi>', danh sách chuỗi → '<ds_loi>'; kiểu khác (bảng, None, số) → so như thường."""
    if isinstance(v, str):
        return "<loi>"
    if isinstance(v, list) and all(isinstance(e, str) for e in v):
        return "<ds_loi>"
    return bo_loi(v)


def bo_loi(x):
    """Che lời dưới khóa lời (giữ khóa và kiểu, để thêm / bớt khóa, đổi kiểu vẫn bị bắt)."""
    if isinstance(x, dict):
        return {k: (_che(v) if k in KHOA_LOI else bo_loi(v)) for k, v in x.items() if k not in KHOA_TRINH_BAY}
    if isinstance(x, list):
        return [bo_loi(v) for v in x]
    return x


def md5(x) -> str:
    return hashlib.md5(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def cac_ca():
    """[(khóa ca, hàm sinh khối luan_doan)] đủ ba hệ."""
    from datetime import datetime, timedelta
    from kmdg import xuat_json as X
    from kmdg.l5_dung_than import MUC as MUC_PB
    from kmdg import l5_duong_ban_dung_than as DB
    from kmdg import l5_minh_phap_dung_than as MP
    ca = []
    for i, t in enumerate(THOI_DIEM):
        for j, (ma, m) in enumerate(MUC_PB.items()):
            vt = m.ta_sach[0] if m.ta_sach else ("主", "客", None)[(i + j) % 3]
            ca.append((f"pb|{ma}|{t}|{vt}", lambda t=t, ma=ma, vt=vt, nm=NIEN[i]:
                       X.lap_luan_doan_json(t, ma, vai_ta=vt, nien_menh=nm)["luan_doan"]))
        for ma, m in DB.MUC.items():
            vc = {"方": ["cung:7"]} if "方" in m.vai and i % 2 else None
            ca.append((f"db|{ma}|{t}|{bool(vc)}", lambda t=t, ma=ma, vc=vc, nm=NIEN[i]:
                       X.lap_luan_doan_muc_chuyen_ban_json(thoi_diem=t, muc=ma, vai_chon=vc, nam_menh=nm)["luan_doan"]))
        for ma in MP.MUC:
            kw = {"nien_menh": NIEN[i]}
            if ma == "MP-LR":
                kw["cung_phuong"] = 7
            ca.append((f"mp|{ma}|{t}", lambda t=t, ma=ma, kw=kw:
                       X.lap_luan_doan_muc_minh_phap_json(thoi_diem=t, muc=ma, **kw)["luan_doan"]))
    goc = datetime.fromisoformat("2026-01-05T00:30:00+07:00")
    for ma in MUC_DAI:
        for h in range(SO_GIO_DAI):
            t = (goc + timedelta(hours=2 * h)).isoformat()
            ca.append((f"pb1080|{ma}|{t}", lambda t=t, ma=ma: X.lap_luan_doan_json(t, ma, nien_menh="甲子")["luan_doan"]))
    return ca


def chup() -> dict:
    return {k: md5(bo_loi(f())) for k, f in cac_ca()}


def so(truoc: dict, sau: dict) -> list:
    return sorted(k for k in truoc.keys() | sau.keys() if truoc.get(k) != sau.get(k))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ghi", action="store_true")
    a = ap.parse_args()
    sau = chup()
    if a.ghi:
        TEP.write_text(json.dumps(sau, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8", newline="\r\n")
        print(f"đã ghi {len(sau)} ca → {TEP}")
        return 0
    lech = so(json.loads(TEP.read_text(encoding="utf-8")), sau)
    print(f"{len(sau)} ca; lệch {len(lech)}" + ("".join(f"\n- {k}" for k in lech[:30])))
    return 1 if lech else 0


if __name__ == "__main__":
    sys.exit(main())

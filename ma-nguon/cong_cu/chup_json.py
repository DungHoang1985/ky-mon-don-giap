# -*- coding: utf-8 -*-
"""Chụp JSON đầu ra công khai (Phi Bàn / Chuyển Bàn) của một bộ ca cố định để so trước–sau khi sửa mã (audit
13/11/2026 mục 6: "md5 JSON trước = sau với hạt băm cố định, trừ chỗ cố ý đổi có ghi lý do").

Ca chụp (thời điểm có múi giờ +07:00, gồm ca biên giờ Tý 23:00–24:00):
- phi_ban/ban:       xuat_json.lap_ban_json(t, "phi_ban")
- phi_ban/luan_doan: luan_doan_tu_thoi_diem_json(l5_dung_than.luan_doan_tu_thoi_diem(t, mục)) cho MỌI mục
- chuyen_ban/ban:    xuat_json.lap_ban_json(t, "chuyen_ban")
- chuyen_ban/luan_doan: lap_luan_doan_chuyen_ban_json(t, …) với dụng thần mặc định và một bộ dụng thần rộng, V6

Dùng (chạy trong ma-nguon; cố định hạt băm để phép so có nghĩa):
    set PYTHONHASHSEED=0
    python cong_cu/chup_json.py --ra <thư mục ngoài dự án>
    python cong_cu/chup_json.py --so <thư mục trước> <thư mục sau>
--ra ghi mỗi ca một tệp JSON (sort_keys, ensure_ascii=False) và MD5.txt (md5 từng ca + md5 từng nhóm).
--so in nhóm nào khác, ca nào khác và tối đa 12 đường dẫn trường khác của mỗi ca.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

THOI_DIEM = (
    "2026-11-13T09:30:00+07:00",
    "2026-11-12T22:59:00+07:00",
    "2026-11-12T23:00:00+07:00",
    "2026-11-12T23:30:00+07:00",
    "2026-11-12T23:59:00+07:00",
    "2026-11-13T00:30:00+07:00",
    "2026-03-15T23:10:00+07:00",
    "2025-02-03T23:45:00+07:00",
    "2000-01-01T12:00:00+07:00",
    "1990-06-21T05:10:00+07:00",
)
THOI_DIEM_MUC = THOI_DIEM[:1] + THOI_DIEM[3:4] + THOI_DIEM[8:9]  # luận đoán Phi Bàn: 3 thời điểm × mọi mục
DT_RONG = ["日干", "时干", "年干", "月干", "mon:开", "mon:生", "天乙"]
# V5 (b) đã khóa 15/11/2026 (LICH-a): bỏ 40 ca V5 b (519 → 479 ca); 479 ca còn lại phải giống từng ca như trước
BIEN = (({}, None), ({"V6": "b"}, 105.8))


def ca():
    """[(nhóm, tên ca, hàm trả dict)]"""
    from kmdg.l5_dung_than import MUC, luan_doan_tu_thoi_diem
    from kmdg.xuat_json import lap_ban_json, lap_luan_doan_chuyen_ban_json, luan_doan_tu_thoi_diem_json
    ra = []
    for t in THOI_DIEM:
        for ts, kd in BIEN:
            nhan = f"{t}|{json.dumps(ts, sort_keys=True)}|{kd}"
            ra.append(("phi_ban/ban", nhan, lambda t=t, ts=ts, kd=kd: lap_ban_json(t, "phi_ban", ts, kd)))
            ra.append(("chuyen_ban/ban", nhan, lambda t=t, ts=ts, kd=kd: lap_ban_json(t, "chuyen_ban", ts, kd)))
            ra.append(("chuyen_ban/luan_doan", nhan + "|mac_dinh",
                       lambda t=t, ts=ts, kd=kd: lap_luan_doan_chuyen_ban_json(t, None, None, ts, kd)))
            ra.append(("chuyen_ban/luan_doan", nhan + "|rong",
                       lambda t=t, ts=ts, kd=kd: lap_luan_doan_chuyen_ban_json(t, DT_RONG, "甲辰", ts, kd)))
    for t in THOI_DIEM_MUC:
        for m in MUC:
            ra.append(("phi_ban/luan_doan", f"{t}|{m}",
                       lambda t=t, m=m: luan_doan_tu_thoi_diem_json(luan_doan_tu_thoi_diem(datetime.fromisoformat(t), m))))
    return ra


def ten_tep(nhom: str, nhan: str) -> str:
    return nhom.replace("/", "__") + "__" + hashlib.md5(nhan.encode("utf-8")).hexdigest()[:12] + ".json"


def chup(ra: Path) -> int:
    ra.mkdir(parents=True, exist_ok=True)
    dong, theo_nhom = [], {}
    for nhom, nhan, f in ca():
        try:
            s = json.dumps(f(), ensure_ascii=False, sort_keys=True, indent=1)
        except Exception as e:  # ghi lại loại lỗi để so trước–sau (vd ca bị chặn)
            s = json.dumps({"LOI": type(e).__name__, "noi_dung": str(e)}, ensure_ascii=False, sort_keys=True)
        (ra / ten_tep(nhom, nhan)).write_text(s, encoding="utf-8")
        h = hashlib.md5(s.encode("utf-8")).hexdigest()
        dong.append(f"{h}  {nhom}  {nhan}")
        theo_nhom.setdefault(nhom, hashlib.md5()).update(h.encode())
    tong = [f"NHOM {k} {v.hexdigest()} ({sum(1 for d in dong if d.split('  ')[1] == k)} ca)"
            for k, v in sorted(theo_nhom.items())]
    (ra / "MD5.txt").write_text("\n".join(tong + dong) + "\n", encoding="utf-8")
    print(f"PYTHONHASHSEED={os.environ.get('PYTHONHASHSEED', '(không đặt)')}  {len(dong)} ca → {ra}")
    print("\n".join(tong))
    # Ca ra lỗi vẫn được chụp (để so trước–sau ca bị chặn), nhưng phải hiện rõ: lỗi do chính lần sửa gây ra sẽ bị che
    # nếu chỉ nhìn md5 (13/11/2026: hàm mới trùng tên biến cục bộ, 57 ca rơi vào nhánh lỗi mà md5 vẫn "ổn định").
    loi = sum(1 for p in ra.glob("*.json") if p.read_text(encoding="utf-8").startswith('{"LOI"'))
    print(f"Ca ra lỗi: {loi}" + ("  ← XEM LẠI" if loi else ""))
    return 0


def _khac(a, b, duong="", ra=None):
    ra = [] if ra is None else ra
    if type(a) is not type(b):
        ra.append(f"{duong}: {str(a)[:80]!s} ≠ {str(b)[:80]!s}")
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                ra.append(f"{duong}/{k}: {'thiếu ở trước' if k not in a else 'thiếu ở sau'}")
            else:
                _khac(a[k], b[k], f"{duong}/{k}", ra)
    elif isinstance(a, list):
        if len(a) != len(b):
            ra.append(f"{duong}: dài {len(a)} ≠ {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            _khac(x, y, f"{duong}[{i}]", ra)
    elif a != b:
        ra.append(f"{duong}: {str(a)[:80]} ≠ {str(b)[:80]}")
    return ra


def so(truoc: Path, sau: Path) -> int:
    def doc(p):
        nhom, ca_ = {}, {}
        for d in (p / "MD5.txt").read_text(encoding="utf-8").splitlines():
            if d.startswith("NHOM "):
                _, k, h, *_ = d.split(" ")
                nhom[k] = h
            else:
                h, k, nhan = d.split("  ", 2)
                ca_[(k, nhan)] = h
        return nhom, ca_
    (n1, c1), (n2, c2) = doc(truoc), doc(sau)
    for k in sorted(set(n1) | set(n2)):
        print(f"{'GIỐNG' if n1.get(k) == n2.get(k) else 'KHÁC '}  {k}  {n1.get(k)} → {n2.get(k)}")
    khac = sorted(k for k in set(c1) | set(c2) if c1.get(k) != c2.get(k))
    print(f"\n{len(khac)} / {len(c1)} ca khác")
    loai = {}
    for nhom, nhan in khac:
        f = ten_tep(nhom, nhan)
        a = json.loads((truoc / f).read_text(encoding="utf-8")) if (truoc / f).exists() else None
        b = json.loads((sau / f).read_text(encoding="utf-8")) if (sau / f).exists() else None
        d = _khac(a, b)
        for x in d:
            k = re.sub(r"\[\d+\]", "[]", x.split(": ", 1)[0])
            loai[(nhom, k)] = loai.get((nhom, k), 0) + 1
        print(f"- {nhom} {nhan}: {len(d)} chỗ")
        for x in d[:12]:
            print(f"    {x}")
    print("\nTrường khác (đếm đủ, không cắt):")
    for (nhom, k), n in sorted(loai.items()):
        print(f"  {n:6}  {nhom}  {k}")
    return 0


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--ra", help="thư mục ghi bản chụp (ngoài dự án)")
    a.add_argument("--so", nargs=2, metavar=("TRUOC", "SAU"), help="so hai bản chụp")
    a = a.parse_args(argv)
    if a.so:
        return so(Path(a.so[0]), Path(a.so[1]))
    if not a.ra:
        raise SystemExit("cần --ra hoặc --so")
    goc = Path(__file__).resolve().parents[2]
    ra = Path(a.ra).resolve()
    if ra == goc or goc in ra.parents:
        raise SystemExit(f"{ra} nằm trong dự án: dừng")
    return chup(ra)


if __name__ == "__main__":
    sys.exit(main())

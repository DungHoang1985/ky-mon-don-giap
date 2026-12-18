# -*- coding: utf-8 -*-
"""Gộp bao-cao/luot-ll1/nhan/nhan_1..5.csv → quy-tac/nhan_cau_l5.csv (đúng thứ tự phiếu), báo thống kê và lỗi sơ bộ."""
import collections
import csv
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parents[2]
LL = GOC / "bao-cao" / "luot-ll1"
COT = ["ma", "tinh_chat", "phia", "muc_do", "nghia_viet", "can_cu"]


def main():
    hang = []
    for i in range(1, 6):
        phieu = [json.loads(x)["ma"] for x in open(LL / "phieu" / f"cau_{i}.jsonl", encoding="utf-8")]
        with open(LL / "nhan" / f"nhan_{i}.csv", encoding="utf-8-sig", newline="") as f:
            r = list(csv.DictReader(f))
        ma = [x["ma"] for x in r]
        if ma != phieu:
            print(f"phần {i}: lệch phiếu ({len(ma)} / {len(phieu)})", set(phieu) ^ set(ma))
        hang += [{k: (x.get(k) or "").strip() for k in COT} for x in r]
    with open(GOC / "quy-tac" / "nhan_cau_l5.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT, quoting=csv.QUOTE_ALL, lineterminator="\n")
        w.writeheader()
        w.writerows(hang)
    print("tổng", len(hang))
    for k in ("tinh_chat", "phia", "muc_do"):
        print(k, dict(collections.Counter(x[k] for x in hang)))
    print("chua_chac", sum(x["can_cu"].startswith("chua_chac") for x in hang))


if __name__ == "__main__":
    main()

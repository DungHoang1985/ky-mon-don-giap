# -*- coding: utf-8 -*-
"""So hai thư mục chụp của chup_json sau khi bỏ khóa Việt hóa (`…_viet`, `…_khoa_viet`): tiêu chí T1 kế hoạch Việt hóa
(ke-hoach/KE_HOACH_VIET_HOA_JSON.md) — kết quả tính không đổi, chỉ thêm khóa mới.

    python cong_cu/so_chup_bo_viet.py <thư mục trước> <thư mục sau>
In số ca giống / khác sau khi bỏ khóa mới và số ca có khóa mới; thoát 1 nếu có ca khác.
"""
import json
import sys
from pathlib import Path


def bo_viet(x):
    if isinstance(x, dict):
        return {k: bo_viet(v) for k, v in x.items() if not k.endswith("_viet")}
    if isinstance(x, list):
        return [bo_viet(v) for v in x]
    return x


def co_viet(x) -> bool:
    if isinstance(x, dict):
        return any(k.endswith("_viet") for k in x) or any(co_viet(v) for v in x.values())
    if isinstance(x, list):
        return any(co_viet(v) for v in x)
    return False


def main():
    a, b = Path(sys.argv[1]), Path(sys.argv[2])
    tep = sorted(p.name for p in a.glob("*.json"))
    assert tep and tep == sorted(p.name for p in b.glob("*.json")), "hai thư mục khác bộ ca"
    khac, moi = [], 0
    for t in tep:
        x = json.loads((a / t).read_text(encoding="utf-8"))
        y = json.loads((b / t).read_text(encoding="utf-8"))
        if bo_viet(y) != x:
            khac.append(t)
        moi += co_viet(y)
    print(f"{len(tep)} ca: {len(tep) - len(khac)} giống sau khi bỏ khóa _viet, {len(khac)} khác; {moi} ca có khóa _viet mới")
    for t in khac[:10]:
        print("  khác:", t)
    sys.exit(1 if khac else 0)


if __name__ == "__main__":
    main()

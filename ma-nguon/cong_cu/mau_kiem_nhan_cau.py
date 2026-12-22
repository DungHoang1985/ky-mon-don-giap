# -*- coding: utf-8 -*-
"""Lập bộ mẫu kiểm nhãn câu LL-1 (KE_HOACH_LOI_LUAN mục 3.1): 100% nhóm rủi ro cao + 15% phân tầng (theo tinh_chat)
phần còn lại, hạt giống cố định. Ghi bao-cao/luot-ll1/kiem/mau_A.jsonl, mau_B.jsonl (chia đôi cho hai người kiểm);
mỗi dòng có câu + nhãn, KHÔNG có can_cu của người gán (người kiểm không thấy lập luận)."""
import csv
import json
import random
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
GOC = Path(__file__).resolve().parents[2]
LL = GOC / "bao-cao" / "luot-ll1"


def main():
    phieu = {}
    for i in range(1, 6):
        for x in open(LL / "phieu" / f"cau_{i}.jsonl", encoding="utf-8"):
            d = json.loads(x)
            d["phan"] = i
            phieu[d["ma"]] = d
    with open(GOC / "quy-tac" / "nhan_cau_l5.csv", encoding="utf-8", newline="") as f:
        nhan = {r["ma"]: r for r in csv.DictReader(f)}
    rui_ro, con_lai = [], []
    for ma, p in phieu.items():
        n = nhan[ma]
        ly = list(p["rui_ro"])
        if n["can_cu"].startswith("chua_chac"):
            ly.append("chua_chac")
        if n["phia"] != "chung":
            ly.append("phia")
        if p["phan"] == 4 and n["tinh_chat"] == "hon_hop":
            ly.append("hon_hop_phan4")
        (rui_ro if ly else con_lai).append((ma, ly))
    rd = random.Random(20261208)
    tang = {}
    for ma, _ in con_lai:
        tang.setdefault(nhan[ma]["tinh_chat"], []).append(ma)
    mau = [(ma, ly) for ma, ly in rui_ro]
    for tc, ds in sorted(tang.items()):
        k = max(1, round(len(ds) * 0.15))
        mau += [(ma, ["mau_15"]) for ma in rd.sample(ds, k)]
    (LL / "kiem").mkdir(exist_ok=True)
    nua = (len(mau) + 1) // 2
    for ten, phan in (("A", mau[:nua]), ("B", mau[nua:])):
        with open(LL / "kiem" / f"mau_{ten}.jsonl", "w", encoding="utf-8") as f:
            for ma, ly in phan:
                p, n = phieu[ma], nhan[ma]
                f.write(json.dumps({"ma": ma, "muc": p["muc"], "ten_viec": p["ten_viec"], "loi": p["loi"],
                                    "loi_viet": p["loi_viet"], "khoa": p["khoa"], "ghi_chu": p["ghi_chu"], "dk": p["dk"],
                                    "trang": p["trang"], "nhom": ly,
                                    "nhan": {k: n[k] for k in ("tinh_chat", "phia", "muc_do", "nghia_viet")}},
                                   ensure_ascii=False) + "\n")
    print("rủi ro", len(rui_ro), "còn lại", len(con_lai), "mẫu", len(mau), "A", nua, "B", len(mau) - nua)


if __name__ == "__main__":
    main()

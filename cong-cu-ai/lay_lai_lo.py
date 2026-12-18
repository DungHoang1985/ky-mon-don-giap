"""Lấy lại kết quả một lô Batch đã chạy (kết quả còn trên API 29 ngày) cho các việc đã bị bỏ qua, chấm lại bằng kiem().

Dùng khi hàm kiem() đã sửa lỗi sau khi lô chạy xong: không gửi lại, không tốn tiền thêm.
Tiền của các việc đó đã tính ở bo-qua.jsonl, nên dòng ghi vào xong.jsonl để usd = 0 (tránh tính hai lần).

    python cong-cu-ai/lay_lai_lo.py dich msgbatch_...
"""
import json
import sys

import doc_sach_api as d


def main(ten, ma_lo):
    thu = d.KQ / ten
    ds = {v["id"]: v for v in d.doc_jsonl(thu / "viec.jsonl")}
    xong = {x["id"] for x in d.doc_jsonl(thu / "xong.jsonl")}
    mk = d.may_khach()
    nhan, van_sai = 0, []
    for m in mk.messages.batches.results(ma_lo):
        i = m.custom_id
        if i in xong or i not in ds or m.result.type != "succeeded":
            continue
        th = m.result.message
        chu = next((b.text for b in th.content if b.type == "text"), "")
        if th.stop_reason != "end_turn" or not chu:
            van_sai.append((i, f"stop_reason={th.stop_reason}"))
            continue
        try:
            kq = d.kiem(ten, json.loads(chu), ds[i])
        except (ValueError, KeyError, TypeError) as loi:
            van_sai.append((i, str(loi)))
            continue
        d.ghi(thu / "xong.jsonl", {"id": i, "nguon": "api", "model": d.MODEL, "usd": 0.0, "ket_qua": kq,
                                   "ghi_chu": f"lấy lại từ lô {ma_lo}; tiền đã tính ở bo-qua.jsonl"})
        nhan += 1
    print(f"Nhận lại {nhan} việc; vẫn sai {len(van_sai)}: {van_sai[:5]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1], sys.argv[2])

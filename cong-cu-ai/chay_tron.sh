#!/usr/bin/env bash
# Chạy nối tiếp sau khi OCR xong: hậu xử lý → soát ảnh (API) → hậu xử lý lại → trích + dịch (API).
# Trần chia theo duyệt 03/11/2026 (tổng 70 USD): soat-anh 25, trich 17, dich 28.
# Dùng:  bash cong-cu-ai/chay_tron.sh   (chạy lại được; việc đã xong không gửi lại)
set -u
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
CC=ma-nguon/cong_cu
AI=cong-cu-ai/doc_sach_api.py

echo "== $(date '+%F %T') hậu xử lý lần 1"
python $CC/hau_xu_ly.py

echo "== $(date '+%F %T') soát ảnh"
python $AI tao-viec soat-anh
python $AI chay soat-anh --tran 25; echo "soat-anh thoát $?"
python $AI ghep soat-anh

echo "== $(date '+%F %T') hậu xử lý lần 2 (dùng chữ đã soát)"
python $CC/hau_xu_ly.py

echo "== $(date '+%F %T') trích + dịch"
python $AI tao-viec trich
python $AI tao-viec dich
python $AI uoc-tinh trich
python $AI uoc-tinh dich
python $AI chay trich --tran 17 & P1=$!
python $AI chay dich --tran 28 & P2=$!
wait $P1; echo "trich thoát $?"
wait $P2; echo "dich thoát $?"
python $AI ghep trich
python $AI ghep dich
for v in soat-anh trich dich; do python $AI tinh-trang $v; done
echo "== $(date '+%F %T') XONG"

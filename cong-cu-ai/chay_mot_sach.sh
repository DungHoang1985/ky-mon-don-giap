#!/usr/bin/env bash
# Chạy trọn một (vài) sách đã OCR xong: hậu xử lý → soát ảnh → hậu xử lý lại → trích (+ dịch nếu sách thuộc danh sách dịch).
# Dùng: bash cong-cu-ai/chay_mot_sach.sh CQ [MA ...]
# Trần theo việc (tổng 70 USD anh Dũng duyệt 03/11/2026): soat-anh 25, trich 17, dich 28.
set -u
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
CC=ma-nguon/cong_cu
AI=cong-cu-ai/doc_sach_api.py
DICH="TKCM CQ MP-LD MP-TXL KNCM"

python $CC/hau_xu_ly.py --sach "$@"
python $AI tao-viec soat-anh --sach "$@"
python $AI chay soat-anh --tran 25; echo "soat-anh thoát $?"
python $AI ghep soat-anh
python $CC/hau_xu_ly.py --sach "$@"
python $AI tao-viec trich --sach "$@"
can_dich=()
for m in "$@"; do [[ " $DICH " == *" $m "* ]] && can_dich+=("$m"); done
[ ${#can_dich[@]} -gt 0 ] && python $AI tao-viec dich --sach "${can_dich[@]}"
python $AI chay trich --tran 17 & P1=$!
if [ ${#can_dich[@]} -gt 0 ]; then python $AI chay dich --tran 28 & P2=$!; wait $P2; echo "dich thoát $?"; fi
wait $P1; echo "trich thoát $?"
python $AI ghep trich
python $AI ghep dich
python $CC/kiem_quy_tac.py --nhap | head -3
for v in soat-anh trich dich; do python $AI tinh-trang $v; done
echo "== $(date '+%F %T') XONG $*"

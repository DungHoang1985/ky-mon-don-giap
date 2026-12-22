# -*- coding: utf-8 -*-
"""Hệ thống Kỳ Môn Độn Giáp — bản 1, tầng L0–L5: Phi Bàn (Kỳ Môn Chỉ Quy) L0–L5, Chuyển Bàn / Dương Bàn (Thần Kỳ
Chi Môn, Khai Ngộ Chi Môn) L0–L5 khung. Cập nhật lời mô tả 13/11/2026.

Căn cứ: KHUNG_CHUAN_HOA_v1.md và bảng quy tắc quy-tac/quy_tac_L0_L2.csv, quy_tac_L3.csv, quy_tac_L4.csv, quy_tac_L5.csv
(mã quy tắc ghi ở từng hàm).
Các module:
- loi, co_so: các loại lỗi (lời Việt); ký hiệu, bảng hằng dùng chung (can, chi, sao, môn, thần, hành; xep_tap).
- bien_the: biến thể V… là tham số có tên, mỗi giá trị có nguồn (sách · trang).
- to_hop:   cấu hình 4 trục, chặn tổ hợp cấm ghép C1–C7 và phần ngoài phạm vi bản 1.
- l0_lich:  thời khắc giao tiết (Skyfield + lịch JPL de421), tứ trụ.
- l1_cuc:   định cục Thời gia (Tháo Bổ), độn, nguyên, phù đầu, tuần thủ, Trực Phù, Trực Sử.
- l2_phi_ban: bàn Phi Bàn theo Kỳ Môn Chỉ Quy.
- l3_trang_thai: trạng thái của bàn Phi Bàn (tuần không, dịch mã, vượng suy, bức/chế, kích hình, nhập mộ,
  phục/phản ngâm) theo Kỳ Môn Chỉ Quy.
- l4_cach_cuc: cách cục của bàn Phi Bàn (cát cách, hung cách, thập can khắc ứng) theo Kỳ Môn Chỉ Quy.
- l5_yeu_to, l5_quan_he, l5_chu_khach, l5_ung_ky, l5_dung_than: dụng thần theo việc (133 mục: L5a, L5b quyển 6–13,
  L5c quyển 32, 33, 35), chủ–khách, ứng kỳ, giải cứu theo Kỳ Môn Chỉ Quy; l5_dung_than.luan_doan, luan_doan_tu_thoi_diem.
- l5_vu_hau_32, l5_khac_ung_34, l5_loai_than_35: phú quyển 32 (mục quyển 33 khai trong gói l5_dung_than), bảng tra
  推占克应 quyển 34, 主事 / 类神 quyển 35 (CQ).
- danh_muc, nguon_quy_tac: tên Việt, nhóm việc của mục; bản chụp nguồn (sách · trang) của mã quy tắc (sinh từ quy-tac/).
- phi_ban:  lập bàn Phi Bàn từ một thời điểm (L0 → L1 → L2 → L3 → L4); L5 gọi riêng vì cần câu hỏi và vai.
- l2_chuyen_ban, chuyen_ban: bàn Chuyển Bàn (Dương Bàn) theo Thần Kỳ Chi Môn, L0 → L1 → L2 (kmdg.chuyen_ban.lap_ban_tu_thoi_diem).
- l3_duong_ban, l4_duong_ban (+ bảng l4_duong_ban_bang): trạng thái L3, cách cục L4 của bàn Chuyển Bàn theo TKCM, KNCM
  (mã L3D-…, L4D-…); chặn C6 bàn Phi Bàn.
- l5_duong_ban_yeu_to, l5_duong_ban_chu_khach, l5_duong_ban_ung_ky, duong_ban: L5 khung Dương Bàn (yếu tố, quan hệ,
  chủ–khách, quyết sách, ứng kỳ; mã L5D-…); duong_ban.luan_doan_tu_thoi_diem. Chưa có mục dụng thần theo việc (lượt 4).
- Chặn C6 hai chiều: bộ Chỉ Quy (l3_trang_thai.trang_thai, l4_cach_cuc.kiem_c6, l5_yeu_to.NguCanh) không nhận bàn
  Chuyển Bàn (còn lọt canh_cach, ck04_cung, ck04b_cung nhận bàn trực tiếp); bộ Dương Bàn (l3_duong_ban.trang_thai,
  l4_duong_ban.kiem_c6, l5_duong_ban_yeu_to.kiem_c6) không nhận bàn Phi Bàn.
- xuat_json: đổi kết quả sang JSON thuần; lap_ban_json nhận đầu vào JSON và co_che ("phi_ban" / "chuyen_ban", cả hai
  L0–L4); lap_luan_doan_chuyen_ban_json cho L5 khung Dương Bàn.
"""
from .bien_the import ThamSo
from .phi_ban import lap_ban_tu_thoi_diem

__all__ = ["ThamSo", "lap_ban_tu_thoi_diem"]

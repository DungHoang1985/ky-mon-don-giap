# -*- coding: utf-8 -*-
"""Thử làm hỏng tự động (KE_HOACH_L5_PHI_BAN.md mục 9b, 9c bước 5; tiêu chí B9, B10).

Cách làm, cho từng chỗ hỏng khai trong bảng BANG:
1. Chép ma-nguon (bỏ __pycache__, .pytest_cache), du-lieu-kiem-thu, quy-tac ra một thư mục tạm của hệ thống
   (ngoài thư mục dự án), giữ đúng cấu trúc để test tìm thấy dữ liệu.
2. Trong bản chép, thay đúng một đoạn mã (đoạn cũ phải có đúng 1 lần, không thì báo lỗi: bảng đã cũ so với mã).
3. Chạy pytest trong bản chép, đọc số test hỏng từ báo cáo JUnit XML.
Chạy thêm một lượt "gốc" không làm hỏng: phải 0 test hỏng thì số đếm mới có nghĩa.
Không ghi gì vào thư mục dự án: script chụp mã băm mọi tệp của ma-nguon, du-lieu-kiem-thu, quy-tac trước và sau,
so lại và báo.

Dùng:
    python ma-nguon/cong_cu/thu_lam_hong.py --bo luot0 --nguong 10
    python ma-nguon/cong_cu/thu_lam_hong.py --bo luot0 --chi c6-luan_doan,c7-ghep_ket_luan
    python ma-nguon/cong_cu/thu_lam_hong.py --liet-ke
Mã thoát 0 khi: lượt gốc 0 test hỏng, mọi chỗ hỏng áp được và có ≥ nguong test hỏng, thư mục dự án không đổi.

Mỗi lượt quyển L5b thêm một bộ vào BANG (≥ 3 chỗ hỏng của quyển, tiêu chí B10).
Bộ dot1 (13/11/2026): mỗi lỗi của Đợt 1 audit một chỗ; chạy:
    python ma-nguon/cong_cu/thu_lam_hong.py --bo dot1 -- tests/test_sua_loi_dot1.py
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
# cong-cu-ai, van-ban-sach, bao-cao: test_cum_dich, test_xuat_json đọc tệp ở đó (thiếu cong-cu-ai thì pytest dừng ở
# bước nạp test, mã thoát 2; thiếu bao-cao thì test_moi_muc_co_tieu_de_trong_ban_dich hỏng ở lượt gốc). Phát hiện
# 13/11/2026 khi chạy lại bộ luot0 — lần chạy trước đó ghi trong BAN_GIAO là trước khi có các test này.
CHEP = ("ma-nguon", "du-lieu-kiem-thu", "quy-tac", "cong-cu-ai", "van-ban-sach", "bao-cao")
BO_QUA = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc", "*.tam")  # *.tam: tệp tạm dở của .luu-quet
# Không đếm test kiểm bảng BANG (test_thu_lam_hong.py): trong bản chép đã làm hỏng, đoạn mã cũ không còn nên test đó
# luôn hỏng — một test hỏng giả cho mọi chỗ, làm ngưỡng "≥ 1" luôn đạt (phát hiện ở L5b quyển 7, 06/11/2026).
BO_TEST = ("--ignore=tests/test_thu_lam_hong.py",)


@dataclass(frozen=True)
class ChoHong:
    ma: str
    mo_ta: str
    tep: str      # đường dẫn trong ma-nguon
    cu: str       # đoạn mã gốc (phải có đúng 1 lần)
    moi: str      # đoạn thay
    bat_buoc: bool = False  # thuộc danh sách bắt buộc của tiêu chí (B9: 5 chỗ chặn)


BANG = {
    "luot0": [
        # --- 5 chỗ chặn bắt buộc của B9 ---
        ChoHong("c6-luan_doan", "Bỏ kiem_c6 trong luan_doan", "kmdg/l5_dung_than/__init__.py",
                "    kiem_c6(ban, cau_hinh)\n    m = MUC[muc]\n", "    m = MUC[muc]\n", True),
        ChoHong("c6-cach_cuc", "Bỏ kiem_c6 trong cach_cuc (L4)", "kmdg/l4_cach_cuc.py",
                "trụ đó).\"\"\"\n    kiem_c6(ban, cau_hinh)\n", "trụ đó).\"\"\"\n", True),
        ChoHong("c6-loai-ban", "Bỏ kiểm loại bàn (isinstance BanPhiBan) trong kiem_c6", "kmdg/l4_cach_cuc.py",
                "    if not isinstance(ban, BanPhiBan):\n", "    if False:\n", True),
        ChoHong("c6-bo-cach-cuc", "Bỏ kiểm bộ cách cục trong kiem_c6", "kmdg/l4_cach_cuc.py",
                "if cau_hinh.he_luan_giai != HeLuanGiai.PHI_BAN_CO or bo != HeLuanGiai.PHI_BAN_CO:",
                "if cau_hinh.he_luan_giai != HeLuanGiai.PHI_BAN_CO:", True),
        ChoHong("c7-ghep_ket_luan", "Bỏ kiểm C7 trong ghep_ket_luan", "kmdg/to_hop.py",
                "    if len(he) > 1:\n        raise ToHopCam(\"C7\"", "    if False:\n        raise ToHopCam(\"C7\"", True),
        # --- thêm (không bắt buộc) ---
        ChoHong("c6-co-che", "Bỏ kiểm cơ chế lập bàn trong kiem_c6", "kmdg/l4_cach_cuc.py",
                "    if cau_hinh.co_che != CoChe.PHI_BAN:\n", "    if False:\n"),
        ChoHong("c6-he-luan-giai", "Bỏ kiểm hệ luận giải trong kiem_c6 (chỉ còn bộ cách cục)", "kmdg/l4_cach_cuc.py",
                "if cau_hinh.he_luan_giai != HeLuanGiai.PHI_BAN_CO or bo != HeLuanGiai.PHI_BAN_CO:",
                "if bo != HeLuanGiai.PHI_BAN_CO:"),
        ChoHong("c6-chan-som", "Bỏ chặn sớm trong luan_doan_tu_thoi_diem (lập bàn rồi mới chặn)",
                "kmdg/l5_dung_than/__init__.py", "    kiem_c6_cau_hinh(cau_hinh)\n    kq = lap_ban_tu_thoi_diem",
                "    kq = lap_ban_tu_thoi_diem"),
        ChoHong("c7-bo-phai-khac", "ghep_voi_phai_khac lặng lẽ bỏ câu phái khác thay vì chặn", "kmdg/l5_dung_than/__init__.py",
                "return ghep_ket_luan(kq.ket_luan_theo_he() + list(khac))",
                "return ghep_ket_luan(kq.ket_luan_theo_he() + [k for k in khac if k[0] == kq.he])"),
        ChoHong("c7-nhan-sai", "ket_luan_theo_he gắn nhãn Minh Pháp", "kmdg/l5_dung_than/__init__.py",
                "return [(self.he, f\"{c.ma}: {c.loi}\") for c in self.ap]",
                "return [(HeLuanGiai.MINH_PHAP, f\"{c.ma}: {c.loi}\") for c in self.ap]"),
        ChoHong("c7-song-song-gop", "hien_thi_song_song gộp mọi phái vào một", "kmdg/to_hop.py",
                "kq.setdefault(h, []).append(k)", "kq.setdefault(HeLuanGiai.PHI_BAN_CO, []).append(k)"),
    ],
    # L5b quyển 6 (CQ tr.pdf 46–51, 06/11/2026): điều kiện nguyên tử mới, hướng, giải cứu GC-06, dữ liệu MUC
    "quyen6": [
        ChoHong("q6-huong-lech", "Hướng lệch một cung (cung_huong trả cung kế tiếp)", "kmdg/l5_yeu_to.py",
                "        raise ValueError(f\"hướng phải là cung 1–9, không phải {nc.huong}\")\n    return nc.huong\n",
                "        raise ValueError(f\"hướng phải là cung 1–9, không phải {nc.huong}\")\n    return nc.huong % 9 + 1\n"),
        ChoHong("q6-bi-hoa", "hanh_bi_hoa đọc thành 生", "kmdg/l5_quan_he.py",
                "\"hanh_bi_hoa\": {\"比\"}}[loai]", "\"hanh_bi_hoa\": {\"生\"}}[loai]"),
        ChoHong("q6-can-hop", "can_hop so thiên can = địa can thay vì 干合", "kmdg/l5_quan_he.py",
                "ok = HOP.get(o.thien_can) == o.dia_can", "ok = o.thien_can == o.dia_can"),
        ChoHong("q6-ngay-dao", "Đảo ngày dương / âm", "kmdg/l5_quan_he.py",
                "duong = \"甲丙戊庚壬\".find(nc.ngay[0]) >= 0", "duong = \"甲丙戊庚壬\".find(nc.ngay[0]) < 0"),
        ChoHong("q6-cung-suy", "cung_suy mặc định lấy 旺相 thay 休囚", "kmdg/l5_quan_he.py",
                "tap = set(ar[1]) if len(ar) > 1 else {\"休\", \"囚\"}", "tap = set(ar[1]) if len(ar) > 1 else {\"旺\", \"相\"}"),
        ChoHong("q6-tuong-sinh", "cung_tuong_sinh chỉ một chiều (cung sinh yếu tố)", "kmdg/l5_quan_he.py",
                "return r in (\"生\", \"被生\"), f\"cung {v.cung}", "return r in (\"生\",), f\"cung {v.cung}"),
        ChoHong("q6-gc06-bat-ke", "GC-06 gắn ghi chú cả khi câu 参 không áp", "kmdg/l5_dung_than/__init__.py",
                "ra.extend(GiaiCuu(ma, cung, c, loi) for c in cau_giai if c in ma_ap)",
                "ra.extend(GiaiCuu(ma, cung, c, loi) for c in cau_giai)"),
        ChoHong("q6-vo-quan", "占降调 bỏ đổi vai võ quan (杜门)", "kmdg/l5_dung_than/muc_q06.py",
                "dot=Q6, vai_theo_viec=((\"武官\", \"门\", \"mon:杜\"),)", "dot=Q6, vai_theo_viec=()"),
        ChoHong("q6-mat-muc", "Bỏ mục 占请客 khỏi quyển 6", "kmdg/l5_dung_than/muc_q06.py",
                "    ), \"以值符为客天乙为主\", dot=Q6,", "    ), \"以值符为客天乙为主\", dot=\"L5a\","),
    ],
    # L5b quyển 7 (CQ tr.pdf 52–54, 06/11/2026): ton_tai, mua, chua_co_nguon, tu_duy (QU-14), UK-08 四维长生, dữ liệu MUC
    "quyen7": [
        ChoHong("q7-ton-tai-any", "ton_tai nhận cung chỉ thỏa một điều kiện con (any thay all)", "kmdg/l5_quan_he.py",
                "            if all(c.dung is True for c in cs):\n                return DieuKien(mo_ta, True,",
                "            if any(c.dung is True for c in cs):\n                return DieuKien(mo_ta, True,"),
        ChoHong("q7-mua-dao", "Đảo mùa 春夏 / 秋冬", "kmdg/l5_quan_he.py",
                "tap = {\"春夏\": {\"木\", \"火\"}, \"秋冬\": {\"金\", \"水\"}, \"冬\": {\"水\"}}[ar[0]]",
                "tap = {\"春夏\": {\"金\", \"水\"}, \"秋冬\": {\"木\", \"火\"}, \"冬\": {\"水\"}}[ar[0]]"),
        ChoHong("q7-ccn-dung", "chua_co_nguon trả True (câu cần bảng chưa có lại thành áp được)", "kmdg/l5_quan_he.py",
                "return DieuKien(ar[0], None, \"ChuaCoNguon: \" + ar[0], \"L5-QU-07\")",
                "return DieuKien(ar[0], True, \"ChuaCoNguon: \" + ar[0], \"L5-QU-07\")"),
        ChoHong("q7-tu-duy-doi", "四维长生: đổi chỗ Mộc (乾6) và Hỏa (艮8)", "kmdg/l5_yeu_to.py",
                "TU_DUY = {\"木\": 6, \"火\": 8,", "TU_DUY = {\"木\": 8, \"火\": 6,"),
        ChoHong("q7-uk08-thien-can", "UK-08 ngày về lấy thiên can thay địa can của cung tứ duy", "kmdg/l5_ung_ky.py",
                "        can = ban[p].dia_can\n        cc, k = ke_tiep(nc.ngay, can)",
                "        can = ban[p].thien_can\n        cc, k = ke_tiep(nc.ngay, can)"),
        ChoHong("q7-thuyen-cung", "占船主善恶 lấy cung 4 thay cung 3 (震)", "kmdg/l5_dung_than/muc_q07.py",
                "{\"船主\": \"sao_tai:3\"}", "{\"船主\": \"sao_tai:4\"}"),
        ChoHong("q7-sao-thien-at", "sao_天乙 lấy sao địa bàn (gốc) thay sao thiên bàn ở cung Trực Sử", "kmdg/l5_yeu_to.py",
                "f\"sao:{ban[v.cung].thien_sao}\", yeu_to,\n", "f\"sao:{ban[v.cung].sao_goc}\", yeu_to,\n"),
        ChoHong("q7-ty07-va", "DT-TY-07 đọc 「与」 là 'và' (cần cả 大格 và 朱雀投江)", "kmdg/l5_dung_than/muc_q07.py",
                "[(H, [(\"co_cach\", \"日干\", \"L4-HC-11\"), (\"co_cach\", \"日干\", \"L4-HC-04\")])], \"必革退\"",
                "[(\"co_cach\", \"日干\", \"L4-HC-11\"), (\"co_cach\", \"日干\", \"L4-HC-04\")], \"必革退\""),
        ChoHong("q7-mat-muc", "Bỏ mục 占书馆 khỏi quyển 7", "kmdg/l5_dung_than/muc_q07.py",
                "    ), \"以天辅为师长天芮为弟子\", dot=Q7,", "    ), \"以天辅为师长天芮为弟子\", dot=\"L5a\","),
    ],
    # L5b quyển 8 (CQ tr.pdf 55–57, 06/11/2026): yếu tố mới (cung_tai, can_dia_tai, 'X_tai:' theo yếu tố), 天乙 riêng
    # của 占放债, chú ③ 干仪, 体用, 得门 ở cung 甲子戊, ton_tai, 时干入墓, 勾陈, dữ liệu MUC
    "quyen8": [
        ChoHong("q8-fz-v29", "占放债: 天乙 theo V29 chung thay 「值符下临之星」", "kmdg/l5_dung_than/muc_q08.py",
                "{\"放债\": \"值符\", \"天乙\": \"sao_dia_tai:值符\"", "{\"放债\": \"值符\", \"天乙\": \"sao_天乙\""),
        ChoHong("q8-fz-vuong-sao", "DT-FZ-01: 旺相 lấy của sao 地盘 thay 干仪 (bỏ chú ③)", "kmdg/l5_dung_than/muc_q08.py",
                "[(\"vuong\", \"干仪\"), (\"hanh_sinh\", \"天乙\", \"放债\")]", "[(\"vuong\", \"天乙\"), (\"hanh_sinh\", \"天乙\", \"放债\")]"),
        ChoHong("q8-can-dia-la-thien", "can_dia_tai trả thiên can thay địa can", "kmdg/l5_yeu_to.py",
                "f\"can:{ban[p].dia_can}\", yeu_to, f\"địa can", "f\"can:{ban[p].thien_can}\", yeu_to, f\"địa can"),
        ChoHong("q8-cung-nhieu", "'X_tai:' nhận yếu tố nhiều cung (lấy đại một cung, không báo lỗi)", "kmdg/l5_yeu_to.py",
                "        if len(cs) > 1:\n            raise ValueError(f\"{n} có nhiều cung",
                "        if False:\n            raise ValueError(f\"{n} có nhiều cung"),
        ChoHong("q8-qm-khac-dao", "DT-QM-03: đảo chiều 「体克用」 thành 用克体", "kmdg/l5_dung_than/muc_q08.py",
                "(\"hanh_khac\", \"体\", k)], \"不为大吉\"", "(\"hanh_khac\", k, \"体\")], \"不为大吉\""),
        ChoHong("q8-qc-dac-mon-hai-cung", "DT-QC-03: 得门 xét cả hai cung (cung 生门 luôn có 吉门)", "kmdg/l5_dung_than/muc_q08.py",
                "(\"va\", [(\"cat_mon\", \"财神\"), (K, (\"dac_ky\", \"财神\"))])",
                "(\"va\", [(\"cat_mon\", \"二宫\"), (K, (\"dac_ky\", \"财神\"))])"),
        ChoHong("q8-hh-ton-tai", "DT-HH-01: bỏ ton_tai (mỗi điều kiện một cung khác của 时干)", "kmdg/l5_dung_than/muc_q08.py",
                "[(\"ton_tai\", \"伙\", [(\"ky_mon_cat_cach\", \"伙\"), (\"sinh\", \"伙\", \"我\")])], \"则伙有益于我\"",
                "[(\"ky_mon_cat_cach\", \"伙\"), (\"sinh\", \"伙\", \"我\")], \"则伙有益于我\""),
        ChoHong("q8-mh-bo-thoi-can-mo", "DT-MH-04: bỏ 时干入墓 (L3-NM-02)", "kmdg/l5_dung_than/muc_q08.py",
                "(\"thoi_can_mo\",), JUE, (\"khong\", \"货\")", "JUE, (\"khong\", \"货\")"),
        ChoHong("q8-tz-luc-hop", "占讨债: 讨欠之人 lấy 六合 thay 勾陈", "kmdg/l5_dung_than/muc_q08.py",
                "{\"欠债\": \"天乙\", \"讨\": \"than:勾\"", "{\"欠债\": \"天乙\", \"讨\": \"than:合\""),
        ChoHong("q8-mat-muc", "Bỏ mục 占交易 khỏi quyển 8", "kmdg/l5_dung_than/muc_q08.py",
                "    ), \"时干落宫为他六合为经纪\", dot=Q8,", "    ), \"时干落宫为他六合为经纪\", dot=\"L5a\","),
    ],
    # L5b quyển 9 (CQ tr.pdf 58–60, 06/11/2026): UK-08 占病愈 / 占病 废之日, ton_tai 占殿试, 庚加辛, bảng tượng 8 cung,
    # dữ liệu MUC
    "quyen9": [
        ChoHong("q9-by-chi-thien", "UK-08 占病愈: chỉ lấy thiên can ở cung 天芮 (bỏ địa can)", "kmdg/l5_ung_ky.py",
                "for lop, can in ((\"thiên\", ban[p].thien_can), (\"địa\", ban[p].dia_can)):\n            h = next(",
                "for lop, can in ((\"thiên\", ban[p].thien_can),):\n            h = next("),
        ChoHong("q9-by-ti-hoa", "UK-08 占病愈: lấy can cùng hành (tỉ hòa) thay hành khắc", "kmdg/l5_ung_ky.py",
                "h = next(x for x, y in KHAC.items() if y == HANH_CAN[can])",
                "h = next(x for x, y in KHAC.items() if x == HANH_CAN[can])"),
        ChoHong("q9-be-vuong", "UK-08 占病: 废之日 đọc thành 旺之日", "kmdg/l5_ung_ky.py",
                "vuong_suy(\"sao:芮\", z, ts)[0] == \"废\"]", "vuong_suy(\"sao:芮\", z, ts)[0] == \"旺\"]"),
        ChoHong("q9-ds-bo-ton-tai", "DT-DS-01: bỏ ton_tai (sinh và 奇门吉格 ở hai cung khác nhau)", "kmdg/l5_dung_than/muc_q09.py",
                "C(\"DT-DS-01\", [(\"ton_tai\", \"文章\", [(\"sinh\", \"岁干\", \"文章\"), (\"ky_mon_cat_cach\", \"文章\")])]",
                "C(\"DT-DS-01\", [(\"sinh\", \"岁干\", \"文章\"), (\"ky_mon_cat_cach\", \"文章\")]"),
        ChoHong("q9-wk-gia-dao", "DT-WK-06: 庚加辛 đảo thành 辛加庚", "kmdg/l5_dung_than/muc_q09.py",
                "[(\"gia\", \"矢\", \"红心\")]", "[(\"gia\", \"红心\", \"矢\")]"),
        ChoHong("q9-hb-ly-sai-cung", "占何病症: câu 离宫 gắn vào cung 5", "kmdg/l5_dung_than/muc_q09.py",
                "(9, \"离宫为头", "(5, \"离宫为头"),
        ChoHong("q9-mat-muc", "Bỏ mục 占请医 khỏi quyển 9", "kmdg/l5_dung_than/muc_q09.py",
                "    ), \"以天心星为医者\", dot=Q9,", "    ), \"以天心星为医者\", dot=\"L5a\","),
    ],
    # L5b quyển 11 (CQ tr.pdf 66–67, 06/11/2026): yếu tố mon_tai, ky_tai, GC-05, GC-08, 天网, 朱雀 ở âm độn, dữ liệu MUC
    "quyen11": [
        ChoHong("q11-mon-tai-lech", "mon_tai lấy môn ở cung đối (10 − N)", "kmdg/l5_yeu_to.py",
                "(ViTri(p, \"môn\", f\"mon:{ban[p].mon}\", yeu_to, f\"môn ở cung {p}\"),)",
                "(ViTri(p, \"môn\", f\"mon:{ban[10 - p].mon}\", yeu_to, f\"môn ở cung {p}\"),)"),
        ChoHong("q11-ky-tai-thien", "ky_tai chỉ xét thiên can (bỏ ám, địa)", "kmdg/l5_yeu_to.py",
                "vi_tri_can(ban, c, None, ts, yeu_to, f\"tam kỳ ở cung {p}\")",
                "vi_tri_can(ban, c, (\"thiên\",), ts, yeu_to, f\"tam kỳ ở cung {p}\")"),
        # q11-gc05-cung-dau (GC-05 ghi cung đầu của 日干) bỏ 05/12/2026: tương đương từ sửa L-2 (08/11, QU-01 thiên bàn):
        # 日干 chỉ một cung nên "cung đầu" luôn là cung thỏa; test_gc05_kha_cuu_cung_thoa_dieu_kien canh tiền đề
        # (len(vts) == 1, khac_dau == 0). Đo: 0 / 7.748 test hỏng cả khi chạy test chậm.
        ChoHong("q11-bn10-bo-quy", "DT-BN-10: bỏ điều kiện địa 癸 (天网)", "kmdg/l5_dung_than/muc_q11.py",
                "C(\"DT-BN-10\", [(\"dia_can\", \"杜\", {\"癸\"}), (\"cung\", \"杜\", {3, 4})]",
                "C(\"DT-BN-10\", [(\"cung\", \"杜\", {3, 4})]"),
        ChoHong("q11-qz-bo-co", "DT-QZ-04: bỏ điều kiện có 朱雀 (âm độn thành 「无所关系」)", "kmdg/l5_dung_than/muc_q11.py",
                "C(\"DT-QZ-04\", [(\"co\", \"朱\"), (H,", "C(\"DT-QZ-04\", [(H,"),
        ChoHong("q11-gc08-khong", "GC-08: 「入墓」 của môn đọc thành 空亡", "kmdg/l5_dung_than/muc_q11.py",
                "((H, [(\"mo\", \"蛇门\"), (\"mo\", \"蛇仪\")]),)", "((H, [(\"khong\", \"蛇门\"), (\"mo\", \"蛇仪\")]),)"),
        ChoHong("q11-mat-muc", "Bỏ mục 占何怪 khỏi quyển 11", "kmdg/l5_dung_than/muc_q11.py",
                "    ), \"及所乘星门以决之\", dot=Q11,", "    ), \"及所乘星门以决之\", dot=\"L5a\","),
    ],
    # L5b quyển 10 (CQ tr.pdf 61–65, 06/11/2026): yếu tố than_don, điều kiện mo_cung, UK-08 冲破 / 六丁, 乙 thiên của 占官司,
    # chú ① 占走失, 占何人盗 từng thần, 占词讼 so hành sao, V29 chú gần, 阴日, dữ liệu MUC
    "quyen10": [
        ChoHong("q10-than-don-thien", "than_don luôn lấy thiên bàn (bỏ địa bàn ở âm độn)", "kmdg/l5_yeu_to.py",
                "        dia = ban.cuc.don == \"阴\"\n", "        dia = False\n"),
        ChoHong("q10-mo-cung-dao", "mo_cung xét B nhập mộ ở cung của chính B (thay cung của A)", "kmdg/l5_quan_he.py",
                "ok = nhap_mo(b.doi_tuong, a.cung, nc.tham_so)", "ok = nhap_mo(b.doi_tuong, b.cung, nc.tham_so)"),
        ChoHong("q10-xung-pha-cung-giam", "UK-08 冲破: lấy chi của chính cung giam (bỏ cung đối xung)", "kmdg/l5_ung_ky.py",
                "            q = doi_xung(p)\n", "            q = p\n"),
        # q10-luc-dinh-thien cũ (chỉ thiên can 丁) tương đương từ sửa L-2 (08/11): 「六丁」 nay vốn chỉ thiên bàn. Thay bằng
        # cách đọc trước L-2 (cả ba lớp), test_uk08_phe_van_luc_dinh phải bắt (05/12/2026).
        ChoHong("q10-luc-dinh-ba-lop", "UK-08 六丁: lấy cả ba lớp thiên, ám, địa (cách đọc trước sửa L-2)", "kmdg/l5_ung_ky.py",
                "for v in nc.vi_tri(\"can:丁\"):", "for v in nc.vi_tri(\"can:丁@thiên,ám,địa\"):"),
        ChoHong("q10-gs-hoac", "占官司: 壬 / 螣蛇 đọc 'hoặc' thay 'cả hai cùng cung'", "kmdg/l5_dung_than/muc_q10.py",
                "*[C(f\"DT-GS-0{i}\", [(\"ton_tai\", v, [(\"dia_can\", v, {\"壬\"}), (\"dong_cung\", v, \"蛇\")])], loi",
                "*[C(f\"DT-GS-0{i}\", [(H, [(\"dia_can\", v, {\"壬\"}), (\"dong_cung\", v, \"蛇\")])], loi"),
        ChoHong("q10-gs-ghep-lan", "占官司: bỏ ton_tai (壬 và 螣蛇 ở hai cung khác nhau của 乙)", "kmdg/l5_dung_than/muc_q10.py",
                "*[C(f\"DT-GS-0{i}\", [(\"ton_tai\", v, [(\"dia_can\", v, {\"壬\"}), (\"dong_cung\", v, \"蛇\")])], loi",
                "*[C(f\"DT-GS-0{i}\", [(\"dia_can\", v, {\"壬\"}), (\"dong_cung\", v, \"蛇\")], loi"),
        ChoHong("q10-nb-tuong-sinh", "DT-NB-04: 相益 đọc tương sinh thay cùng cung", "kmdg/l5_dung_than/muc_q10.py",
                "C(\"DT-NB-04\", [(\"dong_cung\", \"奴\", \"合\")]", "C(\"DT-NB-04\", [(\"tuong_sinh\", \"奴\", \"合\")]"),
        ChoHong("q10-zs-thien-ban", "占走失 chú ①: 九天 lấy thiên bàn thay địa bàn", "kmdg/l5_dung_than/muc_q10.py",
                "\"九天\": \"than_dia:天\"", "\"九天\": \"than:天\""),
        ChoHong("q10-hd-ghep-lan", "DT-HD-01: ghép vượng của thần này với 奇门吉格 của thần kia", "kmdg/l5_dung_than/muc_q10.py",
                "C(\"DT-HD-01\", [(H, [(\"va\", [(\"vuong\", \"sao:蓬\"), (\"ky_mon_cat_cach\", \"sao:蓬\")]),\n"
                "                            (\"va\", [(\"vuong\", \"than:元\"), (\"ky_mon_cat_cach\", \"than:元\")])])]",
                "C(\"DT-HD-01\", [(\"vuong\", \"盗\"), (\"ky_mon_cat_cach\", \"盗\")]"),
        ChoHong("q10-cs-so-cung", "DT-CS-01: so hành cung thay hành hai sao", "kmdg/l5_dung_than/muc_q10.py",
                "[(\"hanh_khac\", \"原告\", \"被告\")]", "[(\"khac\", \"原告\", \"被告\")]"),
        ChoHong("q10-ct-bo-v29", "占官事催提缓急: bỏ chú gần V29 = b (天乙 theo V29 chung)", "kmdg/l5_dung_than/muc_q10.py",
                "dot=Q10, chu_v29=\"b\", dung_than", "dot=Q10, dung_than"),
        ChoHong("q10-nb-bo-ngay-am", "DT-NB-02: bỏ điều kiện ngày âm (阴日)", "kmdg/l5_dung_than/muc_q10.py",
                "[(\"ngay\", \"阴\"), (\"canh_cach_thanh\",)], \"逢格必获\"", "[(\"canh_cach_thanh\",)], \"逢格必获\""),
        ChoHong("q10-mat-muc", "Bỏ mục 占状词 khỏi quyển 10", "kmdg/l5_dung_than/muc_q10.py",
                "    ), \"以景门朱雀为状词开门为官长\", dot=Q10,", "    ), \"以景门朱雀为状词开门为官长\", dot=\"L5a\","),
    ],
    # L5b quyển 12 (CQ tr.pdf 68–70, 06/11/2026): mua 「冬」, 凶格 không tính mã L4, UK-08 占雪, 天任 (không phải 天柱), 庚格 ở cung
    # 休门, so hành 死门 với sao địa bàn, 天蓬 địa bàn, 干合, 「并」 = cả hai, dữ liệu MUC
    "quyen12": [
        ChoHong("q12-mua-dong-ca-thu", "mua 「冬」 lấy cả mùa thu (金, 水)", "kmdg/l5_quan_he.py",
                "\"冬\": {\"水\"}}[ar[0]]", "\"冬\": {\"金\", \"水\"}}[ar[0]]"),
        ChoHong("q12-hung-cach-bo-tru", "凶格: bỏ danh sách mã L4 không tính", "kmdg/l5_quan_he.py",
                "c.loai == lc and c.quy_tac not in tru_ma\n", "c.loai == lc\n"),
        ChoHong("q12-tuyet-thien-can", "UK-08 占雪: mốc lấy thiên can thay địa can (chú ① 「地盘宫中干」)", "kmdg/l5_ung_ky.py",
                "→ địa can {o.dia_can}\", o.dia_can,", "→ địa can {o.dia_can}\", o.thien_can,"),
        ChoHong("q12-yu-thien-tru", "DT-YU-07: đọc 天柱 theo ảnh thay 天任 (anh Dũng duyệt 天任)", "kmdg/l5_dung_than/muc_q12.py",
                "\"任\": \"sao:任\",", "\"任\": \"sao:柱\","),
        ChoHong("q12-hs-uk01", "DT-HS-05: 庚格 lấy UK-01 cả bàn thay 年月日时格 ở cung 休门", "kmdg/l5_dung_than/muc_q12.py",
                "[(K, (\"co_cach\", \"休\", \"L4-HC-15\")), (K, (\"thien_can\", \"休\", {\"壬\"}))]",
                "[(K, (\"canh_cach_thanh\",)), (K, (\"thien_can\", \"休\", {\"壬\"}))]"),
        ChoHong("q12-fm-so-cung", "DT-FM-03: so hành cung 死门 với cung sao địa bàn (cùng cung) thay hành môn với hành sao",
                "kmdg/l5_dung_than/muc_q12.py",
                "C(\"DT-FM-03\", [(H, [(\"hanh_khac\", \"死门\", \"死者\"), (\"hanh_khac\", \"死者\", \"死门\")])]",
                "C(\"DT-FM-03\", [(H, [(\"khac\", \"死门\", \"死者\"), (\"khac\", \"死者\", \"死门\")])]"),
        ChoHong("q12-mn-bong-thien", "DT-MN-04: 天蓬 thiên bàn thay địa bàn", "kmdg/l5_dung_than/muc_q12.py",
                "\"蓬地\": \"sao_dia:蓬\"", "\"蓬地\": \"sao:蓬\""),
        ChoHong("q12-hn-bo-hop", "DT-HN-01: bỏ vế 干合 (chỉ tương sinh)", "kmdg/l5_dung_than/muc_q12.py",
                "[(H, [(\"tuong_sinh\", \"女\", \"男\"), (\"gia\", \"女\", \"男\"), (\"gia\", \"男\", \"女\")])]",
                "[(\"tuong_sinh\", \"女\", \"男\")]"),
        ChoHong("q12-xq-hoac", "DT-XQ-01: 「并」 đọc 'một trong hai'", "kmdg/l5_dung_than/muc_q12.py",
                "C(\"DT-XQ-01\", [(\"sinh\", \"岁\", \"命\"), (\"sinh\", \"岁\", \"室女\")]",
                "C(\"DT-XQ-01\", [(H, [(\"sinh\", \"岁\", \"命\"), (\"sinh\", \"岁\", \"室女\")])]"),
        ChoHong("q12-mat-muc", "Bỏ mục 占雨 khỏi quyển 12", "kmdg/l5_dung_than/muc_q12.py",
                "    ), \"以天禽为司命之主天柱为雨师\", dot=Q12,", "    ), \"以天禽为司命之主天柱为雨师\", dot=\"L5a\","),
    ],
    # L5b quyển 13 (CQ tr.pdf 71–75, 06/11/2026): yếu tố 'X_tai:Y@lớp', UK-08 tin 景门 / 朱雀, 「时宫地盘」 / 「时宫」, 「四墓」 = cung,
    # GC-07 (占宿店吉凶), 庚格 nội / ngoại theo cung UK-01, việc 立春时刻, dữ liệu MUC
    "quyen13": [
        ChoHong("q13-tai-lop", "Yếu tố 'X_tai:Y@lớp': bỏ phần giữ lớp cho Y (lớp bị tách khỏi Y)", "kmdg/l5_yeu_to.py",
                "    if \"_tai:\" in yeu_to.split(\":\", 1)[0] + \":\":", "    if False:"),
        ChoHong("q13-uk08-tin-dia-can", "UK-08 tin 景门 / 朱雀: mốc lấy địa can thay thiên can (「所乘 / 所带之干」)",
                "kmdg/l5_ung_ky.py", "→ ngày có tin\", o.thien_can,", "→ ngày có tin\", o.dia_can,"),
        ChoHong("q13-bt-thoi-thien", "占捕逃: 「此时宫地盘」 đọc cung thiên can giờ (như 「时宫」)", "kmdg/l5_dung_than/muc_q13.py",
                "\"时地\": \"tru:时@địa\"", "\"时地\": \"tru:时@thiên\""),
        ChoHong("q13-tu-mo", "「四墓」: chỉ lấy 坤2, 艮8 (thiếu 巽4, 乾6)", "kmdg/l5_dung_than/kieu.py",
                "TU_MO = {2, 4, 6, 8}", "TU_MO = {2, 8}"),
        ChoHong("q13-gc07-cau", "GC-07: ghi chú vào DT-SU-02 thay DT-SU-01 (câu 恶人)", "kmdg/l5_dung_than/muc_q13.py",
                "(\"DT-SU-01\",), \"虽有恶意，亦不敢害\"", "(\"DT-SU-02\",), \"虽有恶意，亦不敢害\""),
        ChoHong("q13-bh-canh-thien", "占补盗获否 「庚格在内 / 外」: ngày âm vẫn lấy thiên 庚 (không theo cung UK-01)",
                "kmdg/l5_dung_than/kieu.py", "(loai, \"can:庚@địa\")", "(loai, \"can:庚@thiên\")"),
        ChoHong("q13-fq-bo-lap-xuan", "占何方丰歉: bỏ điều kiện bàn lập ở thời khắc 立春 (thay bằng điều kiện luôn đúng)",
                "kmdg/l5_dung_than/kieu.py", "LAP_XUAN = (\"boi_canh\", \"立春时刻\")", "LAP_XUAN = (\"co\", \"sao:蓬\")"),
        ChoHong("q13-mat-muc", "Bỏ mục 占捕逃 khỏi quyển 13", "kmdg/l5_dung_than/muc_q13.py",
                "\"天上六癸为贼为逃人\", dot=Q13,", "\"天上六癸为贼为逃人\", dot=\"L5a\","),
    ],
    "cap_nguoc": [  # đếm cặp câu ngược nghĩa cùng áp (phiên L-2, 08/11/2026)
        ChoHong("cn-l2-thanh-nguoc", "Cặp DT-HN-01/02 (ket_hop sau L-2b) đổi trạng thái thành 'nguoc' mà vẫn cùng áp",
                "kmdg/l5_dung_than/muc_q12.py", "cap_nguoc=((\"DT-HN-01\", \"DT-HN-02\", \"ket_hop\",",
                "cap_nguoc=((\"DT-HN-01\", \"DT-HN-02\", \"nguoc\","),
        ChoHong("cn-cy02-bo-khong", "DT-CY-02 「不冲者不得」 bỏ 「không」: cặp mới DT-CY-01 / 02 cùng áp, chưa ghi tên",
                "kmdg/l5_dung_than/muc_q07.py", "C(\"DT-CY-02\", [(K, (\"xung\", \"官\", \"人\"))]",
                "C(\"DT-CY-02\", [(\"xung\", \"官\", \"人\")]"),
        ChoHong("cn-dem-khong", "Script đếm không bao giờ ghi cùng áp (cặp đã ghi tên thành thừa)",
                "cong_cu/dem_cap_nguoc.py", "                if a in t and b in t:", "                if False:"),
    ],
    "l2b": [  # ưu tiên / lời kết hợp / 吉格 theo QU-06 mới (phiên L-2b, 08/11/2026)
        ChoHong("l2b-bo-uu-tien", "luan_doan không áp ưu tiên L5-QU-15: câu thua vẫn ở 'áp' cùng câu thắng",
                "kmdg/l5_dung_than/__init__.py", "    ap_dung_uu_tien(m, kq)\n", "    pass\n"),
        ChoHong("l2b-dao-thang", "Đảo câu thắng của 占捕盗贼: 「捕之必获」 thắng 「不格不获」",
                "kmdg/l5_dung_than/muc_q10.py", "uu_tien=((\"DT-BD-08\", \"DT-BD-02\",", "uu_tien=((\"DT-BD-02\", \"DT-BD-08\","),
        ChoHong("l2b-bo-ket-hop", "luan_doan không thêm lời kết hợp L5-QU-16",
                "kmdg/l5_dung_than/__init__.py", "    kq.canh_bao = list(nc.canh_bao) + loi_ket_hop(m, kq)\n",
                "    kq.canh_bao = list(nc.canh_bao)\n"),
        ChoHong("l2b-cat-cu", "吉格 bỏ phần 门宫迫制 / 三奇入墓 làm mất cách cát (QU-06 mới)",
                "kmdg/l5_quan_he.py", "    pha = [PHA_CAT[c.quy_tac] for c in cach_cung if c.quy_tac in PHA_CAT]\n",
                "    pha = []\n"),
    ],
    "l5c0": [  # L5c lượt 0: đo câu chết, yếu tố 阳将 / V31 (08/11/2026)
        ChoHong("cc-bo-ap", "do_cau_chet không ghi bàn áp (mọi câu thành câu chết)", "cong_cu/do_cau_chet.py",
                "for ma in co:\n                    ap[ma].add(i)",
                "for ma in ():\n                    ap[ma].add(i)"),
        ChoHong("cc-chua-co-nguon", "do_cau_chet tính câu ChuaCoNguon là câu chết", "cong_cu/do_cau_chet.py",
                "return any(d[0] in (\"chua_ho_tro\", \"chua_co_nguon\") for d in c.dk)",
                "return any(d[0] == \"chua_ho_tro\" for d in c.dk)"),
        ChoHong("cc-ma-thoat", "do_cau_chet luôn trả mã thoát 0", "cong_cu/do_cau_chet.py",
                "    return 1 if hong else 0\n", "    return 0\n"),
        ChoHong("dt-am-thuan", "阳将 V31 (a): âm độn cũng đi thuận", "kmdg/l5_yeu_to.py",
                "    c = 1 if ban.cuc.don == \"阳\" else -1\n    gc.append", "    c = 1\n    gc.append"),
        ChoHong("dt-goc-cung-5", "阳将 V31 (a): bỏ gửi cung 5 sang 2 (đặt 值符 ở cung 1)", "kmdg/l5_yeu_to.py",
                "    if h == 5:\n        h = 2\n", "    if h == 5:\n        h = 1\n"),
        ChoHong("v31-b-khong-loc", "V31 (b): lấy cả 勾陈, 太常, 朱雀 làm tướng", "kmdg/l5_yeu_to.py",
                "                if ban[p].thien_than in TUONG_8}", "                if ban[p].thien_than}"),
    ],
    "quyen32a": [  # L5c lượt 1a: quyển 32 「八将会门」 32 đoạn 值符, 腾蛇, 太阴, 六合 (09/11/2026)
        ChoHong("q32-bo-mon", "câu chính chỉ xét tướng, bỏ điều kiện môn Trực Sử", "kmdg/l5_dung_than/muc_q32.py",
                'goc = (("la", "将", (f"than:{tuong}",)), ("la", "使", (f"mon:{mon}",)))',
                'goc = (("la", "将", (f"than:{tuong}",)),)'),
        ChoHong("q32-tuong-truc-phu", "lấy tướng ở cung Trực Phù thay cung Trực Sử", "kmdg/l5_dung_than/muc_q32.py",
                'VAI_32 = {"将": "duong_tuong_tai:值使", "使": "值使"}', 'VAI_32 = {"将": "duong_tuong_tai:值符", "使": "值使"}'),
        ChoHong("q32-ky-ba-lop", "can kỳ nêu tên (丙奇…) xét cả ba lớp thay thiên bàn (QU-01)", "kmdg/l5_dung_than/muc_q32.py",
                '**{c: (("thien_can", "使", frozenset(c)),) for c in "乙丙丁"},', '**{c: (("dac_ky", "使"),) for c in "乙丙丁"},'),
        ChoHong("q32-sao-dia", "câu phụ sao xét sao địa bàn ở cung (sao gốc) thay thiên bàn", "kmdg/l5_quan_he.py",
                '"sao_o": o.thien_sao, "dia_can"', '"sao_o": o.sao_goc, "dia_can"'),
    ],
    "quyen32b": [  # L5c lượt 1b: quyển 32 32 đoạn 白虎, 玄武, 九地, 九天 (09/11/2026); chạy với tests/test_l5c_quyen32b.py
        ChoHong("q32b-ngay-anh", "ngày xem ảnh của 白虎 lệch bảng quy tắc", "kmdg/l5_vu_hau_32.py",
                'NGAY_ANH_TUONG = {t: "09/11/2026" for t in "符蛇阴合白元地天"}',
                'NGAY_ANH_TUONG = {t: "09/11/2026" for t in "符蛇阴合元地天"} | {"白": "10/11/2026"}'),
        ChoHong("q32b-dinh-khan-bo-cung", "「丁奇加坎」 bỏ điều kiện cung 坎 1", "kmdg/l5_dung_than/muc_q32.py",
                '"丁坎": (("thien_can", "使", frozenset("丁")), ("cung", "使", frozenset({1}))),',
                '"丁坎": (("thien_can", "使", frozenset("丁")),),'),
        ChoHong("q32b-sao-nham", "九天会生门: câu phụ 天任 đổi thành 天辅", "kmdg/l5_vu_hau_32.py",
                '("TT", "任", "得天任星', '("TT", "辅", "得天任星'),
        ChoHong("q32b-am-thuan", "阳将 V31 (a): âm độn cũng đi thuận", "kmdg/l5_yeu_to.py",
                "    c = 1 if ban.cuc.don == \"阳\" else -1\n    gc.append", "    c = 1\n    gc.append"),
        ChoHong("q32b-ky-bo-hung", "câu phụ 「有奇」 bỏ điều kiện không có 凶格 do kỳ (tr.pdf 194)", "kmdg/l5_dung_than/muc_q32.py",
                '"奇": (("dac_ky", "使"), (K, ("hung_cach", "使", (), HUNG_KY))),', '"奇": (("dac_ky", "使"),),'),
        ChoHong("q32b-hung-ky-thieu-chu-tuoc", "HUNG_KY thiếu 朱雀投江 L4-HC-04 (cách của ví dụ tr.pdf 194)",
                "kmdg/l5_dung_than/muc_q32.py", '"L4-HC-03", "L4-HC-04", "L4-HC-05"', '"L4-HC-03", "L4-HC-05"'),
    ],
    "quyen33": [  # L5c lượt 2: quyển 33 武侯玄机赋中篇 (09/11/2026); chạy với tests/test_l5c_quyen33.py
        ChoHong("q33-am-than-khoi-phu", "阴神 khởi ở cung Trực Phù thay vì cung Trực Sử (L5-QU-17)", "kmdg/l5_yeu_to.py",
                '    h = ban.cuc.cung_truc_su\n    gc = ["L5-QU-17', '    h = ban.cung_can_gio\n    gc = ["L5-QU-17'),
        ChoHong("q33-du-khi-tuong-phe", "余气: đổi chiều 相 (môn sinh mùa → mùa sinh môn), lẫn với bảng L3", "kmdg/l5_quan_he.py",
                '    if SINH[h] == m:\n        return "相"', '    if SINH[m] == h:\n        return "相"'),
        ChoHong("q33-cat-thieu-cuu-thien", "tướng cát cho 翻变 thiếu 九天 (L5-QU-19)", "kmdg/l5_quan_he.py",
                'TUONG_CAT = frozenset("符阴合天")', 'TUONG_CAT = frozenset("符阴合")'),
        ChoHong("q33-cach-ban-chi-cung", "câu cách cả bàn bỏ cách không có cung (五不遇时 L4-HC-18)", "kmdg/l5_quan_he.py",
                'cs = [c for c in nc.l4.tat_ca() if c.quy_tac == ar[0]]',
                'cs = [c for c in nc.l4.tat_ca() if c.quy_tac == ar[0] and c.cung is not None]'),
    ],
    "quyen34": [  # L5c lượt 3: quyển 34 bảng tra 推占克应 (09/11/2026); chạy với tests/test_l5c_quyen34.py
        ChoHong("q34-can-thieu-canh", "dòng 三奇六仪 庚辛 bỏ can 庚 (tra 庚 → ChuaCoNguon)", "kmdg/l5_khac_ung_34.py",
                'D("L5-KV-QN-庚辛", "奇仪", "庚辛",', 'D("L5-KV-QN-庚辛", "奇仪", "辛",'),
        ChoHong("q34-mau-nham", "màu 天任 theo lời giải đổi 白 → 黄 (lẫn với phú)", "kmdg/l5_khac_ung_34.py",
                '"任星白兮亦兼黄", "天任土星，其色为白"', '"任星白兮亦兼黄", "天任土星，其色为黄"'),
        ChoHong("q34-cach-lech", "白入荧 gắn mã 荧入太白 L4-HC-06 thay vì 太白火荧 L4-HC-05", "kmdg/l5_khac_ung_34.py",
                'D("L5-KV-CC-白入荧", "格", ("L4-HC-05",)', 'D("L5-KV-CC-白入荧", "格", ("L4-HC-06",)'),
        ChoHong("q34-cap-co-thu-tu", "cặp tướng 「相合」 phải đúng thứ tự viết", "kmdg/l5_khac_ung_34.py",
                "len(y) == 2 and sorted(y) == sorted(yt)", "len(y) == 2 and y == yt"),
    ],
    "quyen35": [  # L5c lượt 4: quyển 35 主事 / 类神 (09/11/2026); chạy với tests/test_l5c_quyen35.py
        ChoHong("q35-thang-va-ngay", "「X月日」 đọc thành cả tháng và ngày (anh Dũng duyệt: tháng hoặc ngày)",
                "kmdg/l5_dung_than/muc_q35.py", '    return (H, [("tru_la", "月", chi), ("tru_la", "日", chi)])',
                '    return ("va", [("tru_la", "月", chi), ("tru_la", "日", chi)])'),
        ChoHong("q35-tru-anh-ngo", "天柱 lợi chủ theo ảnh bản in 2013 「寅卯巳未」 thay vì bản khắc 1893 「寅卯巳午」 (anh Dũng duyệt 午)",
                "kmdg/l5_dung_than/muc_q35.py", '"柱": (("寅卯巳午", {9})', '"柱": (("寅卯巳未", {9})'),
        ChoHong("q35-hop-chi-ky", "「合奇门」 chỉ còn tam kỳ (bỏ môn cát)", "kmdg/l5_dung_than/muc_q35.py",
                'HOP_KM = ("va", [("dac_ky", "本宫"), ("cat_mon", "本宫")])', 'HOP_KM = ("va", [("dac_ky", "本宫")])'),
        ChoHong("q35-quai-lech", "quái theo cung: 艮 ↔ 乾 đổi chỗ (cung 6 / 8)", "kmdg/l5_loai_than_35.py",
                '6: "乾", 7: "兑", 8: "艮"', '6: "艮", 7: "兑", 8: "乾"'),
    ],
    # L1–L2 Chuyển Bàn lượt 3 (10/11/2026; KE_HOACH_L2_CHUYEN_BAN tiêu chí T9); chạy với tests/test_l2_chuyen_ban.py
    # tests/test_to_hop.py tests/test_l1_cuc.py. 4 chỗ đầu là 4 chỗ kế hoạch nêu tên.
    "chuyen_ban": [
        ChoHong("cb-than-am-thuan", "8 thần âm độn cũng đi thuận", "kmdg/l2_chuyen_ban.py",
                "    d, e, c = i_phu - i_goc, i_su - i_goc, chieu(don)\n", "    d, e, c = i_phu - i_goc, i_su - i_goc, 1\n", True),
        ChoHong("cb-cam-o-lai-khon", "禽 và can Trung 5 ở lại Khôn 2, không đi cùng 芮", "kmdg/l2_chuyen_ban.py",
                "        co_cam = n == KY ", "        co_cam = p == KY ", True),
        ChoHong("cb-su-5-ky-can", "Trực Sử tới 5 ký Cấn 8 thay Khôn 2", "kmdg/l2_chuyen_ban.py",
                "vi_tri[ky(l1.cung_truc_su)]", "vi_tri[8 if l1.cung_truc_su == 5 else l1.cung_truc_su]", True),
        ChoHong("cb-v32-b-bo", "Đổi tiết: V32 (b) bị bỏ qua, luôn đổi đúng giờ:phút", "kmdg/l1_cuc.py",
                "    if tham_so.V32 == \"a\":\n        return tiet_khi_tai(t)\n", "    if True:\n        return tiet_khi_tai(t)\n", True),
        ChoHong("cb-tuan-thu-5-sinh-mon", "Tuần thủ ở 5: Trực Sử lấy 生 (Cấn 8) thay 死 (Khôn 2)", "kmdg/l1_cuc.py",
                "mon = MON_GOC_8[2 if s == 5 else s]", "mon = MON_GOC_8[8 if s == 5 else s]"),
        ChoHong("cb-can-cung-dich", "Sao mang can địa bàn cung đích thay cung gốc", "kmdg/l2_chuyen_ban.py",
                "SAO[n - 1], dia[n], than[p],", "SAO[n - 1], dia[p], than[p],"),
        ChoHong("cb-c6-l3", "Bỏ chặn C6 ở L3 (trang_thai nhận bàn Chuyển Bàn)", "kmdg/l3_trang_thai.py",
                "    if not isinstance(ban, BanPhiBan):  # C6 (KHUNG mục 5)", "    if False:  # C6 (KHUNG mục 5)"),
        ChoHong("cb-bo-kiem-cau-hinh", "lap_ban_tu_thoi_diem Chuyển Bàn không kiểm cấu hình (C1–C6)", "kmdg/chuyen_ban.py",
                "    kiem_cau_hinh_chuyen_ban(cau_hinh)  # chặn trước khi tính gì\n", "    pass\n"),
    ],
    # L3 Dương Bàn lượt 1 (12/11/2026; KE_HOACH_L3_L5_DUONG_BAN tiêu chí T11); chạy với tests/test_l3_duong_ban.py
    "duong_ban": [
        ChoHong("db-c6-l3", "Bỏ chặn C6 ở L3 Dương Bàn (nhận cả bàn Phi Bàn)", "kmdg/l3_duong_ban.py",
                "    if not isinstance(ban, BanChuyenBan):  # C6 (KHUNG mục 5)", "    if False:  # C6 (KHUNG mục 5)", True),
        ChoHong("db-vuong-suy-4-mua", "Tháng Sửu không còn là tháng Thổ (tính Thủy như bảng 4 mùa)", "kmdg/co_so.py",
                'HANH_CHI = dict(zip(CHI, "水土木木土火火土金金土水"))', 'HANH_CHI = dict(zip(CHI, "水水木木土火火土金金土水"))'),
        ChoHong("db-truong-sinh-am-thuan", "Can âm cũng đi thuận 12 trường sinh", "kmdg/l3_duong_ban.py",
                "    chieu = 1 if CAN.index(can) % 2 == 0 else -1\n", "    chieu = 1\n"),
        ChoHong("db-kho-chi-vuong", "Chỉ can 旺 mới là 入库 (bỏ 相)", "kmdg/l3_duong_ban.py",
                'if vuong_suy_thang(HANH_CAN[can], chi_thang) in "旺相" else "入墓"',
                'if vuong_suy_thang(HANH_CAN[can], chi_thang) == "旺" else "入墓"'),
        ChoHong("db-kich-hinh-bo-cap", "Bỏ kích hình cặp thiên trên địa ở mặc định", "kmdg/l3_duong_ban.py",
                'KICH_HINH_PHAM_VI = {"a": ("thien", "cap", "dia"),', 'KICH_HINH_PHAM_VI = {"a": ("thien", "dia"),'),
        ChoHong("db-at-chi-can-6", "Mặc định V37: Ất chỉ nhập mộ ở Càn 6", "kmdg/l3_duong_ban.py",
                'TAM_KY_MO = {"a": {"乙": (6, 2),', 'TAM_KY_MO = {"a": {"乙": (6,),'),
        ChoHong("db-hoa-nghia-nguoc", "Đảo 和 / 义", "kmdg/co_so.py",
                '"门生宫": "和", "宫生门": "义"}', '"门生宫": "义", "宫生门": "和"}'),
        ChoHong("db-trung-5-bo-dia-can", "Bỏ can địa bàn Trung 5 ghi ở Khôn 2", "kmdg/l3_duong_ban.py",
                "    if o.dia_can_ky:\n", "    if False:\n"),
        ChoHong("db-khong-chi-gio", "Bỏ tuần không theo trụ ngày", "kmdg/l3_duong_ban.py",
                "    if ngay and p in cung_khong(ngay):\n", "    if False:\n"),
        ChoHong("db-phan-ngam-mon", "Môn phản ngâm tính theo cung gốc (thành phục ngâm)", "kmdg/l3_duong_ban.py",
                "    if o.mon == MON_GOC_8[dx]:\n", "    if o.mon == MON_GOC_8[p]:\n"),
    ],
    # L4 Dương Bàn lượt 2 (12/11/2026; KE_HOACH_L3_L5_DUONG_BAN tiêu chí T11); chạy với tests/test_l4_duong_ban.py
    # tests/test_l3_duong_ban.py. Mỗi chỗ ứng một cách đọc anh Dũng duyệt 12/11/2026.
    "duong_ban_l4": [
        ChoHong("db4-c6", "Bỏ chặn C6 ở L4 Dương Bàn (nhận cả bàn Phi Bàn)", "kmdg/l4_duong_ban.py",
                "    if not isinstance(ban, BanChuyenBan):\n        raise ToHopCam(\"C6\", f\"Bộ cách cục L4",
                "    if False:\n        raise ToHopCam(\"C6\", f\"Bộ cách cục L4", True),
        ChoHong("db4-phuc-cung", "伏宫格 lấy 庚加己 thay đúng chữ 庚加戊", "kmdg/l4_duong_ban.py",
                '("L4D-HC-11", "伏宫格", (), "hung", {("庚", "戊")}),', '("L4D-HC-11", "伏宫格", (), "hung", {("庚", "己")}),'),
        ChoHong("db4-mon-bo-thien", "门加干 bỏ lớp can thiên bàn (chỉ còn địa bàn)", "kmdg/l4_duong_ban.py",
                '        ds += [("môn/thiên", c,', '        ds += [] and [("môn/thiên", c,'),
        ChoHong("db4-thien-vong-quy-hoi", "天网四张 chỉ tính ở giờ 癸亥", "kmdg/l4_duong_ban.py",
                '            if t == d == "癸":\n', '            if t == d == "癸" and gio == "癸亥":\n'),
        ChoHong("db4-bo-dia-can-ky", "Khôn 2 bỏ cặp với địa can Trung 5 gửi", "kmdg/l4_duong_ban.py",
                '    duoi = [(o.dia_can, "")] + ([(o.dia_can_ky,', '    duoi = [(o.dia_can, "")] + ([] and [(o.dia_can_ky,'),
        ChoHong("db4-dao-chinh", "Đảo nhãn cặp chính / tham khảo", "kmdg/l4_duong_ban.py",
                'vai = ("chính" if sao == phu else "tham khảo")', 'vai = ("tham khảo" if sao == phu else "chính")'),
        ChoHong("db4-ngu-bat-ngo", "五不遇时 bỏ điều kiện cùng âm dương (như Chỉ Quy)", "kmdg/l4_duong_ban.py",
                " and CAN.index(g) % 2 == CAN.index(n) % 2:", ":"),
        ChoHong("db4-dac-su-bo-truc-su", "三奇得使 (V38 a) bỏ điều kiện cùng cung môn Trực Sử", "kmdg/l4_duong_ban.py",
                'if ts.V38 == "a" and t in TAM_KY and p == ban.cung_truc_su:', 'if ts.V38 == "a" and t in TAM_KY:'),
        ChoHong("db4-mo-hanh-moc", "Sao / thần hành Mộc nhập mộ ở Cấn 8 thay Khôn 2 (L3D-NM-07)", "kmdg/l3_duong_ban.py",
                'MO_HANH = {"木": 2, "火": 6,', 'MO_HANH = {"木": 8, "火": 6,'),
    ],
    # L5 khung Dương Bàn (lượt 3 KE_HOACH_L3_L5_DUONG_BAN, 12/11/2026): chạy với -- tests/test_l5_duong_ban.py
    "duong_ban_l5": [
        ChoHong("db5-c6", "Bỏ chặn C6 ở L5 Dương Bàn (nhận cả bàn Phi Bàn)", "kmdg/l5_duong_ban_yeu_to.py",
                "    if not isinstance(ban, BanChuyenBan):\n        raise ToHopCam(\"C6\", f\"Bộ luận đoán L5",
                "    if False:\n        raise ToHopCam(\"C6\", f\"Bộ luận đoán L5", True),
        ChoHong("db5-thien-at", "天乙 lấy chính sao Trực Phù thay sao gốc của cung Trực Phù đến (R16)", "kmdg/l5_duong_ban_yeu_to.py",
                "    return ban[ban.cung_truc_phu].sao_goc\n", "    return ban.cuc.truc_phu\n"),
        ChoHong("db5-mac-dinh-dia", "Dụng thần không nói lớp lấy địa bàn thay thiên bàn (L5D-QU-07)", "kmdg/l5_duong_ban_yeu_to.py",
                '    dia = yeu_to.startswith("地盘")\n', '    dia = not yeu_to.startswith("天盘")\n'),
        ChoHong("db5-cap-dao", "Cặp chính theo dụng thần đảo chính / tham khảo", "kmdg/l5_duong_ban_yeu_to.py",
                'vai = "chính" if t in mang else "tham khảo"', 'vai = "tham khảo" if t in mang else "chính"'),
        ChoHong("db5-khach-chu", "Lời 客生主 gán cho quan hệ khách khắc chủ", "kmdg/l5_duong_ban_chu_khach.py",
                '    "生": ("客生主",', '    "生": ("客克主",'),
        ChoHong("db5-canh-tren-bo", "庚格 chỉ trả can dưới 庚, bỏ can trên (R11)", "kmdg/l5_duong_ban_ung_ky.py",
                '                them("L5D-UK-07", f"庚上之干:', '                False and them("L5D-UK-07", f"庚上之干:'),
        ChoHong("db5-so-cung", "Số cung bỏ bảng số KNCM tr.pdf 37–38 (chỉ số cung, ×10) (R12)", "kmdg/l5_duong_ban_ung_ky.py",
                "    return tuple(sorted(set(SO_CUNG[p]) | {x * 10 for x in SO_CUNG[p]}))", "    return (p, p * 10)"),
        ChoHong("db5-phuc-ngam", "Bàn phục ngâm không thêm mốc xung cung dụng thần (R13)", "kmdg/l5_duong_ban_ung_ky.py",
                "        if phuc:\n            for zc in CUNG_CHI[v.cung]:", "        if False:\n            for zc in CUNG_CHI[v.cung]:"),
        ChoHong("db5-dien-thuc", "Tuần không: mốc 填实 lấy chi xung thay chi không", "kmdg/l5_duong_ban_ung_ky.py",
                '→ 填实 {zk}", zk, yt, co)', '→ 填实 {zk}", XUNG[zk], yt, co)'),
        ChoHong("db5-can-lam", "Bỏ phép can dụng thần lâm (L5D-UK-21)", "kmdg/l5_duong_ban_ung_ky.py",
                '            them("L5D-UK-21", f"{yt} ở cung {v.cung}: can {lop} {c}", c, yt)',
                '            False and them("L5D-UK-21", f"{yt} ở cung {v.cung}: can {lop} {c}", c, yt)'),
    ],
    # Đợt 1 sửa lỗi theo audit 13/11/2026: mỗi lỗi ít nhất một chỗ, đảo ngược phần sửa (riêng c1-v5-bien-23 làm hỏng
    # luật V5 dùng chung ngay_cua_tru); chạy với
    # -- tests/test_sua_loi_dot1.py
    "dot1": [
        ChoHong("c1-ung-ky-ngay-dong-ho", "Mốc ứng kỳ tầng ngày cộng vào ngày đồng hồ thay ngày của trụ (C1)",
                "kmdg/l5_duong_ban_ung_ky.py",
                "    goc = ngay_cua_tru(nc.thoi_diem, nc.tham_so) if nc.thoi_diem else None\n",
                "    goc = nc.thoi_diem.date() if nc.thoi_diem else None\n"),
        ChoHong("c1-v5-bien-23", "Luật V5 (a) đổi ngày từ 24:00 thay 23:00 (C1)", "kmdg/l0_lich.py",
                '    if tham_so.V5 == "a" and g.hour >= 23:\n', '    if tham_so.V5 == "a" and g.hour > 23:\n'),
        ChoHong("v1-khong-xep", "xep_tap trả tập hợp theo thứ tự băm (V1)", "kmdg/co_so.py",
                "        return sorted(tap, key=lambda x: (_THU_TU.get(x, len(_THU_TU)), type(x).__name__, chuoi_on_dinh(x)))\n",
                "        return list(tap)\n"),
        ChoHong("v13-v33-im-lang", "V33 (b) chạy như mặc định, không báo (V13)", "kmdg/bien_the.py",
                "    for ten, ly_do in CHUA_NOI.items():\n", "    for ten, ly_do in {}.items():\n"),
        ChoHong("t1-ngu-canh-nhan-moi-ban", "NguCanh nhận cả bàn Chuyển Bàn (T1)", "kmdg/l5_yeu_to.py",
                "        if not isinstance(self.ban, BanPhiBan):\n", "        if False:\n"),
        ChoHong("t2-luan-doan-bo-kiem-cau-hinh", "luan_doan bỏ kiem_cau_hinh, chỉ còn C6 (T2)", "kmdg/l5_dung_than/__init__.py",
                "    kiem_cau_hinh(cau_hinh)\n", "    pass\n"),
        ChoHong("t2-tri-nhuan-value-error", "Trí Nhuận báo ValueError thường thay ChuaHoTro (T2)", "kmdg/to_hop.py",
                '        raise ChuaHoTro(f"Bản 1 {ten_co_che} chỉ dùng Tháo Bổ',
                '        raise ValueError(f"Bản 1 {ten_co_che} chỉ dùng Tháo Bổ'),
        ChoHong("t3-roi-co-xung", "时干入墓 / 入库 rơi cờ 「冲则不为入墓」 (T3)", "kmdg/l3_duong_ban.py",
                'CO_XUNG if xung else "")))', '"" if xung else "")))'),
    ],
    # -- Đợt 2 (13/11/2026): NGOAI-1, C6 mọi mục, bộ lưu kết quả quét; chạy:
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo dot2 -- tests/test_l5_duong_ban.py tests/test_l5_chan_c6_c7.py tests/test_quet_1080.py
    "dot2": [
        ChoHong("d2-ngoai1-dia-ban", "ViTriDB.hanh không bỏ tiền tố 地盘 (NGOAI-1)", "kmdg/l5_duong_ban_yeu_to.py",
                '        loai = loai.removeprefix("地盘").removeprefix("天盘")\n',
                '        loai = loai.removeprefix("天盘")\n'),
        ChoHong("d2-thien-ban", "vi_tri ghi doi_tuong 天盘sao:X giữ tiền tố (cao_thap, UK-09 rỗng lặng lẽ; rà soát Đợt 2)",
                "kmdg/l5_duong_ban_yeu_to.py", 'ViTriDB(_cung_sao(ban, x), "thiên bàn", ten, yeu_to,',
                'ViTriDB(_cung_sao(ban, x), "thiên bàn", yeu_to, yeu_to,'),
        ChoHong("d2-c6-mot-so-muc", "luan_doan bỏ chặn C6 với 2 mục quyển 35 (lỗi theo mục, rà soát Đợt 2)",
                "kmdg/l5_dung_than/__init__.py", "    kiem_c6(ban, cau_hinh)\n    m = MUC[muc]\n",
                '    if muc not in ("DT-YQ", "DT-ZK"):\n        kiem_c6(ban, cau_hinh)\n    m = MUC[muc]\n'),
        ChoHong("d2-bam-bo-kmdg", "Mã băm bản lưu quét không gồm kmdg (sửa kmdg mà vẫn đọc bản cũ)", "cong_cu/quet_1080.py",
                'tep = sorted((MA_NGUON / "kmdg").rglob("*.py")) + [Path(__file__)',
                'tep = [Path(__file__)'),
    ],
    # -- Bốn quyết định trước lượt 4a (anh Dũng chốt 15/11/2026): GC-03-a, T3-a, DB-CT-a/b/c, LICH-a; chạy:
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo truoc4a -- tests/test_l5_chu_khach.py tests/test_truoc_4a.py
    "truoc4a": [
        ChoHong("t4a-gc03-khach-de", "GC-03: khách ghi đè chủ ở cung chung, không xét phía ta (GC-03-a)", "kmdg/l5_dung_than/__init__.py",
                '            vai_ck = {v.cung: "主" for v in nc.vi_tri(chu)} if vai_ta == "主" else {}\n',
                '            vai_ck = {v.cung: "主" for v in nc.vi_tri(chu)} | {v.cung: "客" for v in nc.vi_tri(khach)}\n'),
        ChoHong("t4a-t3a-gia-roi-co", "五假 không chép lời cờ 「冲则不为入墓」 (T3-a)", "kmdg/l4_duong_ban.py",
                '        return "; ".join(x for x in (gc, f"{can}: {co}" if co else "") if x)\n', "        return gc\n"),
        ChoHong("t4a-t3a-uk09-roi-co", "Mốc 冲墓 / 冲库 (UK-09) không kèm cờ xung (T3-a)", "kmdg/l5_duong_ban_ung_ky.py",
                "XUNG[zm], yt, tuple(x for x in (co_xung(t.ghi_chu),) if x))", "XUNG[zm], yt)"),
        ChoHong("t4a-t3a-ck09-roi-co", "Lời tránh phương 时干入墓 (CK-09) không kèm cờ xung (T3-a)", "kmdg/l5_duong_ban_chu_khach.py",
                '"; ".join(x for x in (f"phương cung {p}", co) if x)))', 'f"phương cung {p}"))'),
        ChoHong("t4a-dbcta-bo-canh-bao", "Bỏ lời cảnh báo cao_thap rỗng của sao / môn địa bàn (DB-CT-a)", "kmdg/duong_ban.py",
                "tuple(nc.canh_bao) + tuple(canh_bao_cao_thap(nc, dung_than)))", "tuple(nc.canh_bao))"),
        ChoHong("t4a-dbctb-so-khit", "cao_thap so tên khít: dụng thần dạng cung lại rỗng (DB-CT-b)", "kmdg/l5_duong_ban_yeu_to.py",
                '            dt = "cung" if v.lop == "cung" else v.doi_tuong\n', "            dt = v.doi_tuong\n"),
        ChoHong("t4a-dbctc-than-dia-ban", "地盘than:X lại được nhận lặng lẽ (DB-CT-c)", "kmdg/l5_duong_ban_yeu_to.py",
                "    if loai == \"than\" and dia:\n", "    if False:\n"),
        ChoHong("t4a-licha-mo-khoa-v5b", "V5 (b) (đổi ngày 00:00) chạy lại như trước, không báo (LICH-a)", "kmdg/bien_the.py",
                "    for (ten, gt), ly_do in DA_KHOA.items():\n", "    for (ten, gt), ly_do in {}.items():\n"),
        ChoHong("t4a-gc03-mo-khoa-phia-ta", "DT-FY / DT-RL lại cho chọn phía ta ngược sách (kiểm chéo GC-03-a)",
                "kmdg/l5_dung_than/__init__.py", "    kiem_phia_ta(m, vai_ta)\n", ""),
        # GC-03-b + DT-LQ (anh Dũng chốt 16/11/2026)
        ChoHong("gc03b-bo-vai", "127 mục: bỏ vai_ta khi xếp cặp Phù–Sử (ta luôn là chủ, GC-03-b)", "kmdg/l5_dung_than/__init__.py",
                '        chu, khach = (ta_ky, doi) if vai_ta == "主" else (doi, ta_ky)\n',
                "        chu, khach = (ta_ky, doi)\n"),
        ChoHong("gc03b-ta-luon-chu", "127 mục: ghi ta = 主 dù chọn 客 (GC-03-b)", "kmdg/l5_dung_than/__init__.py",
                '(doi, ta_ky)\n        kq.chu_khach = chu_khach(nc, chu, khach, vai_ta)\n',
                '(doi, ta_ky)\n        kq.chu_khach = chu_khach(nc, chu, khach, "主")\n'),
        ChoHong("gc03b-bo-kiem-vai-ta", "Nhận lặng lẽ vai_ta = 值符 / ky_hieu_ta sai (GC-03-b)", "kmdg/l5_dung_than/__init__.py",
                "    kiem_vai_ta(m, vai_ta, ky_hieu_ta)\n", ""),
        ChoHong("dtlq-dao-lai", "DT-LQ lại lấy 值符 làm chủ (DT-LQ)", "kmdg/l5_dung_than/muc_q13.py",
                'chu_khach=("天乙", "值符")', 'chu_khach=("值符", "天乙")'),
    ],
    # -- L3 Minh Pháp (05/12/2026); chạy:
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo l3mp -- tests/test_l3_minh_phap.py
    "l3mp": [
        ChoHong("mp-c6-he", "L3 Minh Pháp nhận cấu hình hệ khác (Phi Bàn cổ, Dương Bàn…) — bỏ chặn C6 theo hệ",
                "kmdg/l3_minh_phap.py",
                "    if cau_hinh.he_luan_giai != HeLuanGiai.MINH_PHAP or bo != HeLuanGiai.MINH_PHAP:\n", "    if False:\n",
                True),
        ChoHong("mp-c6-ban", "L3 Minh Pháp nhận bàn không phải Phi Bàn — bỏ chặn C6 theo bàn", "kmdg/l3_minh_phap.py",
                "    if cau_hinh.co_che != CoChe.PHI_BAN or not isinstance(ban, BanPhiBan):\n", "    if False:\n", True),
        ChoHong("mp-thao-bo", "L3 Minh Pháp nhận Trí Nhuận / Mao Sơn", "kmdg/l3_minh_phap.py",
                '    kiem_thao_bo(cau_hinh, "Phi Bàn")', "    pass"),
        ChoHong("mp-am-can-9", "Ám can chi chỉ 9 can (Quý không quay về cung tuần thủ)", "kmdg/l3_minh_phap.py",
                "    for j in range(10):\n", "    for j in range(9):\n"),
        ChoHong("mp-canh-cung-3", "旺動: Cảnh môn vượng cả ở cung 3 (phép chung, không theo câu ca)", "kmdg/l3_minh_phap.py",
                '"景": {4}', '"景": {3, 4}'),
        ChoHong("mp-chu-khong-thien-at", "主空 lấy Thiên Ất thay Địa Ất", "kmdg/l3_minh_phap.py",
                '("地乙", "主空",', '("天乙", "主空",'),
        ChoHong("mp-v44a-them-ky-8", "V44 (a) thêm Kỷ ở Cấn 8 (lẫn giá trị b vào mặc định)", "kmdg/l3_minh_phap.py",
                '"a": {c: {p} for c, p in KICH_HINH.items()},', '"a": {**{c: {p} for c, p in KICH_HINH.items()}, "己": {2, 8}},'),
    ],
    # -- Đợt 3 gọn lõi (05/12/2026): bảng hằng gom về co_so, except hẹp ở chủ–khách; chạy:
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo dot3 -- tests/test_co_so_bang.py tests/test_l5_chu_khach.py
    #    tests/test_l3_minh_phap.py
    "duong_ban_4a": [   # lượt 4a Dương Bàn: mục dụng thần theo việc (kmdg/l5_duong_ban_dung_than.py), 05/12/2026
        ChoHong("db4a-c6", "Bỏ chặn C6 ở luan_doan_muc (nhận ngữ cảnh không phải NguCanhDB)", "kmdg/l5_duong_ban_dung_than.py",
                "    if not isinstance(nc, NguCanhDB):   # C6", "    if False:   # C6", True),
        ChoHong("db4a-ngoai-le-theo-cung", "Ngoại lệ 5422 (HT-12) xét sao thai nhi theo cung thay theo tháng (QUYET_DINH 怀孕 Q3)",
                "kmdg/l5_duong_ban_dung_than.py", '("tt", "胎儿", frozenset("旺相"), ("L3D-VS-02",)',
                '("tt", "胎儿", frozenset("旺相"), ("L3D-VS-03",)'),
        ChoHong("db4a-cat-chu-cat", "吉格 KNCM nhận mọi nhãn có chữ 吉 (cả 「门吉…」) thay 5 nhãn (QUYET_DINH 怀孕 Q5)",
                "kmdg/l5_duong_ban_dung_than.py", "(c.loai == \"khac_ung\" and _knc(c) in NHAN_CAT_KNCM)",
                "(c.loai == \"khac_ung\" and \"吉\" in _knc(c))"),
        ChoHong("db4a-cung-thay-hanh", "产室克门 so cung Khôn với cung của môn (cùng cung → 比和, câu chết) thay hành môn",
                "kmdg/l5_duong_ban_dung_than.py", 'C("L5D-HT-15", [("hanh", "克", "产室", "胎门")]',
                'C("L5D-HT-15", [("cung", "克", "产室", "胎门")]'),
        ChoHong("db4a-vai-chon", "Bỏ kiểm phương án vai chọn (nhận yếu tố sách không nêu)", "kmdg/l5_duong_ban_dung_than.py",
                "        if yt not in muc.vai_chon[ten]:", "        if False:"),
        ChoHong("db4a-hoac-thanh-va", "Điều kiện 「hoặc」 đòi mọi vế đủ", "kmdg/l5_duong_ban_dung_than.py",
                "            dung = True if any(c.dung for c in con) else", "            dung = True if all(c.dung for c in con) else"),
        ChoHong("db4a-mo-thieu-thang", "「休囚入墓」 (L3D-NM-04) không cần trụ tháng (phản biện A1)", "kmdg/l5_duong_ban_dung_than.py",
                '{"L3D-VS-01", "L3D-VS-02", "L3D-NM-04"} and not nc.thang', '{"L3D-VS-01", "L3D-VS-02"} and not nc.thang'),
        ChoHong("db4a-v46-bo-qua", "Bỏ qua biến thể V46: cửa dương luôn theo cung gốc", "kmdg/l5_duong_ban_dung_than.py",
                'tap = MON_DUONG_DON if nc.tham_so.V46 == "a" else MON_DUONG_QUAI', "tap = MON_DUONG_DON"),
    ],
    "duong_ban_4b": [   # lượt 4b Dương Bàn: 求财, 出行 (kmdg/l5_duong_ban_muc_4b.py), 06/12/2026
        ChoHong("db4b-xung-2-8", "「冲克」: cặp cung 2–8 luôn tính đối xung (bỏ điều kiện phản ngâm, TKCM tr.pdf 253)",
                "kmdg/l5_duong_ban_muc_4b.py", "        pn = _phan_ngam_ban(nc)\n", "        pn = True\n", True),
        ChoHong("db4b-cung-thay-hanh", "HH-10 (地盘日干 với can trên nó, cùng cung) so cung–cung (luôn 比和) thay so hành hai can",
                "kmdg/l5_duong_ban_muc_4b.py", 'C("L5D-HH-10", [("hanh", "比和", "地日", "天干")]',
                'C("L5D-HH-10", [("cung", "比和", "地日", "天干")]', True),
        ChoHong("db4b-at-ho-hop", "庚格 loại cách khi 乙庚合 (đọc trước lượt 5; nay chỉ gắn cờ, kiểm toán AI luot5-at-canh-hop (d))",
                "kmdg/l5_duong_ban_muc_4b.py", "            co = co_at_canh_hop(nc.ban[x.cung])\n",
                "            co = co_at_canh_hop(nc.ban[x.cung])\n            bo += ['乙庚合'] if co else []\n", True),
        ChoHong("db4b-khong-moi-tru", "「时干空亡之地」 tính cả không vong theo trụ ngày", "kmdg/l5_duong_ban_muc_4b.py",
                "            return any(tru in g for g in co), ", "            return bool(co), ", True),
        ChoHong("db4b-vt-them", "Khung bỏ qua vị trí riêng của mô-đun 4b (vai 方, 财星, 地日上干)", "kmdg/l5_duong_ban_dung_than.py",
                "    for f in VT_THEM:", "    for f in ():"),
        ChoHong("db4b-sao-theo-cung", "天乙 vượng suy theo cung thay theo tháng (QUYET_DINH 4b R4)", "kmdg/l5_duong_ban_muc_4b.py",
                '        ma = "L3D-VS-02"\n', '        ma = "L3D-VS-03"\n'),
        ChoHong("db4b-canh-mo", "庚格 bỏ ngoại lệ 庚入墓", "kmdg/l5_duong_ban_muc_4b.py",
                'if any(t.doi_tuong == "can:庚" and t.ten == "入墓"', 'if False and any(t.doi_tuong == "can:庚" and t.ten == "入墓"'),
    ],
    "duong_ban_4c": [   # lượt 4c Dương Bàn: 行人, 失物, 刑事, 官司 (kmdg/l5_duong_ban_muc_4c.py), 06/12/2026
        ChoHong("db4c-can-tren-lop", "can_tren nhận cả can thiên bàn (bỏ kiểm lớp địa bàn)", "kmdg/l5_duong_ban_muc_4c.py",
                '            if not x.can or x.lop != "địa":', '            if not x.can:', True),
        ChoHong("db4c-nghi-chieu", "「地盘六仪生天盘六仪」 đảo chiều (天 sinh 地 cũng tính)", "kmdg/l5_duong_ban_muc_4c.py",
                '(qh == "地生天" and r == "被生")', '(qh == "地生天" and r == "生")', True),
        ChoHong("db4c-canh-dem", "「两个庚格」 chỉ cần một 庚格", "kmdg/l5_duong_ban_muc_4c.py",
                'len(co) >= n, f"{len(co)} cách', 'len(co) >= 1, f"{len(co)} cách', True),
        ChoHong("db4c-sao-duoi", "「下临」 của dụng thần là sao: bỏ nhánh can địa bàn của cung (TKCM-090)", "kmdg/l5_duong_ban_muc_4c.py",
                "            if not x.can:   # sao / thần / môn", "            if False:   # sao / thần / môn", True),
        ChoHong("db4c-khong-ngay", "「空亡」 tính cả tuần ngày (QUYET_DINH 4c H3)", "kmdg/l5_duong_ban_muc_4c.py",
                'r = D.danh_gia(nc, ("khong_tru", A, "giờ"), vai)', 'r = D.danh_gia(nc, ("khong", A), vai)', True),
        ChoHong("db4c-xs06-mot-trong-bay", "XS-06: một trong bảy thứ xấu là đủ (QUYET_DINH 4c H2)", "kmdg/l5_duong_ban_muc_4c.py",
                '(H, [(V, [("sao_o", "用神", HUNG_TINH, "凶星")', '(H, [(H, [("sao_o", "用神", HUNG_TINH, "凶星")', True),
        ChoHong("db4c-tan-mot-lop", "「甲午辛临…」 chỉ xét thiên 辛 (QUYET_DINH 4c H8)", "kmdg/l5_duong_ban_muc_4c.py",
                '                    ("can_tren", "地盘辛", frozenset(tap), "地盘辛上逢" + "、".join(tap))], ten)', "                    ], ten)", True),
        ChoHong("db4c-vai-gs", "官司 bỏ lựa chọn 用神 = 值符 / 天乙", "kmdg/l5_duong_ban_muc_4c.py",
                'vai_chon={"用神": DUNG_THAN_GS}', 'vai_chon={"用神": DUNG_THAN_CHON}', True),
        ChoHong("db4c-cap-cung-tang", "Ghép can thiên / địa chỉ cùng tầng (can gửi mất cặp khi lớp kia không có can gửi)",
                "kmdg/l5_duong_ban_muc_4c.py",
                "    return [(t, d) for t in (o.thien_can, o.thien_can_ky) if t for d in (o.dia_can, o.dia_can_ky) if d]",
                "    return [(t, d) for t, d in ((o.thien_can, o.dia_can), (o.thien_can_ky, o.dia_can_ky)) if t and d]", True),
        ChoHong("db4c-sao-ad-dao", "玄武乘阳星 / 阴星 đảo (phản biện 4c V5)", "kmdg/l5_duong_ban_muc_4c.py",
                '(s in D.SAO_DUONG) == (ad == "阳")', '(s in D.SAO_DUONG) != (ad == "阳")', True),
        ChoHong("db4c-thien-khac-dia", "「天盘六仪克地盘六仪」 đọc thành 地生天 (phản biện 4c V5)", "kmdg/l5_duong_ban_muc_4c.py",
                '(qh == "天克地" and r == "克")', '(qh == "天克地" and r == "被生")', True),
        ChoHong("db4c-bong-huyen-ca-hai", "「蓬、玄临…」 xét cả cung 天蓬 lẫn 玄武 (phản biện 4c V1)", "kmdg/l5_duong_ban_muc_4c.py",
                '{"罪犯": ("than:玄",), "罪人": ("can:辛",), "伤门"', '{"罪犯": ("than:玄", "sao:蓬"), "罪人": ("can:辛",), "伤门"', True),
    ],
    "duong_ban_luot5": [   # lượt 5 Dương Bàn: sửa theo phát hiện của người kiểm độc lập (tests/test_luot5_duong_ban.py), 06/12/2026
        ChoHong('luot5-gs09-nhap-kho', 'bằng chứng 「入墓」 không nói 入库 (kiểm 4c GS-09)', 'kmdg/l5_duong_ban_dung_than.py',
                'bc += f"; có 入库 [', 'bc += f"; có [', True),
        ChoHong('luot5-hh-gui-khon2', '地盘日干 là can địa gửi ở Khôn 2: không lấy can thiên duy nhất (kiểm 4b HH-11)', 'kmdg/l5_duong_ban_muc_4b.py',
                'if not cap and o.dia_can_ky == v.can', 'if False and not cap and o.dia_can_ky == v.can', True),
        ChoHong('luot5-uk06-cung-lop', 'ứng kỳ 庚格: cờ 乙庚合 chỉ khi 乙, 庚 cùng lớp (như trước lượt 5)', 'kmdg/l5_duong_ban_ung_ky.py',
                '        at = co_at_canh_hop(o)', '        at = co_at_canh_hop(o) if "cùng lớp" in co_at_canh_hop(o) else ""', True),
    ],
    "duong_ban_4d": [   # lượt 4d Dương Bàn: 体育, 军事, 天时, 地理 (kmdg/l5_duong_ban_muc_4d.py), 06/12/2026
        ChoHong('db4d-ts08-a', 'TS-08 đọc (a): cả hai sao không mang 壬 / 癸 ở mọi cung (QUYET_DINH 4d D6)', 'kmdg/l5_duong_ban_muc_4d.py',
                'C("L5D-TS-08", [ko(mua_dk("蓬柱", {1, 3, 7}), ', 'C("L5D-TS-08", [ko(mua_dk("蓬柱", {1, 2, 3, 4, 6, 7, 8, 9}), ', True),
        ChoHong('db4d-dl02-va', 'DL-02 「不临三奇吉门」 = không 三奇 và không 吉门 (QUYET_DINH 4d D9)', 'kmdg/l5_duong_ban_muc_4d.py',
                'ko((V, [("dac_ky", "住宅"), ("cat_mon", "住宅")], ""), "不临三奇吉门")', 'ko((H, [("dac_ky", "住宅"), ("cat_mon", "住宅")], ""), "不临三奇吉门")', True),
        ChoHong('db4d-qb03-va', 'QB-03 「空亡休囚」 đòi cả hai (QUYET_DINH 4d D12)', 'kmdg/l5_duong_ban_muc_4d.py',
                '(H, [khong("情报"), SUY("情报")], "空亡或休囚")', '(V, [khong("情报"), SUY("情报")], "空亡或休囚")', True),
        ChoHong('db4d-gc03-phan-bu', 'GC-03 「反之」 đọc phần bù (QUYET_DINH 4d D18)', 'kmdg/l5_duong_ban_muc_4d.py',
                'C("L5D-GC-03", [SUY("守营"), ko(("cat_mon", "守营"), "无吉门")]', 'C("L5D-GC-03", [ko((V, [VUONG("守营"), ("cat_mon", "守营")], ""), "反之")]', True),
        ChoHong('db4d-hs03-nham-thien', 'HS-03 「乘甲辰壬」 đọc 壬 thiên bàn (QUYET_DINH 4d D17)', 'kmdg/l5_duong_ban_muc_4d.py',
                '("cach_o", A, ("L4D-HC-08",), "乘甲辰壬 (庚加壬 上格)")', '("can_o", A, frozenset("壬"), "乘甲辰壬")', True),
        ChoHong('db4d-canh-o-bo-bat-cach', '「值庚格」 bỏ qua 不格 (chỉ xét mã L4 như bản trước kiểm toán)', 'kmdg/l5_duong_ban_muc_4d.py',
                'return any(k.dung for k in kq), ', 'return True, ', True),
        ChoHong('db4d-tj29-ca-mon', 'TJ-29 「九星反吟利客」 đòi cả môn phản ngâm (QUYET_DINH 4d D20)', 'kmdg/l5_duong_ban_muc_4d.py',
                '[("phan_ngam", ("sao",))], "九星反吟利客"', '[("phan_ngam", ("sao",)), ("phan_ngam", ("mon",))], "九星反吟利客"', True),
        ChoHong('db4d-tj18-hoac', 'TJ-18 「八门、九星都反吟」 đọc sao hoặc môn (phản biện 4d mục 1)', 'kmdg/l5_duong_ban_muc_4d.py',
                '[("phan_ngam", ("sao",)), ("phan_ngam", ("mon",))], "主比赛速度快', '[("phan_ngam", ("sao", "mon"))], "主比赛速度快', True),
        ChoHong('db4d-e1-tuan-ngay', '庚格 空亡 tính cả tuần ngày (QUYET_DINH 4d E1)', 'kmdg/l5_duong_ban_muc_4b.py',
                'KHONG_CANH = ("giờ",)', 'KHONG_CANH = ("giờ", "ngày")', True),
    ],
    "mp_luot0c": [   # lượt 0c Minh Pháp: phép 括囊 (kmdg/l2_minh_phap.py, V19 b + V24 b + V47 b), 06/12/2026
        ChoHong("mp0c-am-su-cung-chieu", "暗值使 tìm chi giờ cùng chiều 明值使 (sách: 阳逆阴顺, MP-TXL tr.pdf 16)",
                "kmdg/l2_minh_phap.py", "am = buoc(s2, -c * k)", "am = buoc(s2, c * k)", True),
        ChoHong("mp0c-tuan-thu-5-ky-2", "Tuần thủ ở Trung 5: 暗值使 lấy Khôn 2 (sách: vẫn 黄门, tr.pdf 17 câu 3)",
                "kmdg/l2_minh_phap.py", "s2 = 10 - s if s != 5 else 5", "s2 = 10 - s if s != 5 else 2", True),
        ChoHong("mp0c-am-nhan-luon-thuan", "Ám can chi nhân bàn luôn thuận (sách: theo 明值使, theo độn)",
                "kmdg/l2_minh_phap.py", "am_nhan[buoc(l1.cung_truc_su, c * j)]", "am_nhan[buoc(l1.cung_truc_su, j)]", True),
        ChoHong("mp0c-am-thien-tu-tuan-thu", "Ám can chi thiên bàn bắt đầu ở cung tuần thủ (sách: cung Trực Phù thiên bàn)",
                "kmdg/l2_minh_phap.py", "am_thien[buoc(ban.cung_can_gio, c * j)]", "am_thien[buoc(l1.cung_tuan_thu, c * j)]", True),
        ChoHong("mp0c-v24-bo-qua", "V24 b bị bỏ qua: can luôn đi cùng sao", "kmdg/l2_phi_ban.py",
                "can_t = dia[buoc(p, s - h)] if tham_so.V24 == \"b\" else dia[n]", "can_t = dia[n]", True),
        ChoHong("mp0c-mon-luon-thuan", "V19 b chỉ đảo sao, môn vẫn thuận", "kmdg/l2_phi_ban.py",
                "c_mon = -1 if (don == \"阴\" and tham_so.V19 == \"b\") else 1", "c_mon = 1", True),
        ChoHong("mp0c-v47-khong-chan", "Lớp ám 括囊 chạy trên bàn không phải 括囊 (không chặn tổ hợp)", "kmdg/l2_minh_phap.py",
                "if tham_so.V47 == \"b\" and (tham_so.V19, tham_so.V24) != (\"b\", \"b\"):", "if False:", True),
        ChoHong("mp0c-v17-moi-he", "V17 (Chỉ Quy) lại áp cho mọi hệ (Minh Pháp nhận V17 b)", "kmdg/bien_the.py",
                "for _ma in (\"V17\", \"V25\",", "for _ma in (\"V25\",", True),
        ChoHong("mp0c-v19-khong-can-v24", "Không chặn V19 b + V24 a (QUYET_DINH lượt 0c D2)", "kmdg/l2_phi_ban.py",
                "if tham_so.V19 == \"b\" and tham_so.V24 != \"b\":", "if False:", True),
        ChoHong("mp0c-am-dia-tu-can-gio", "Ám can chi địa bàn 括囊 bắt đầu ở cung can giờ (sách: cung tuần thủ)",
                "kmdg/l2_minh_phap.py", "am_dia[buoc(s, c * j)]", "am_dia[buoc(ban.cung_can_gio, c * j)]", True),
    ],
    # lượt L4a Minh Pháp: 正格 + 輔格 (kmdg/l4_minh_phap.py), 06/12/2026
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo mp_l4a -- tests/test_l4_minh_phap.py tests/test_l2_minh_phap.py
    "mp_l4a": [
        ChoHong("l4a-nhu-dao", "Đảo 进茹 / 退茹 (sách: thiên đứng trước địa là 进茹, 戊加己)", "kmdg/l4_minh_phap.py",
                "(\"进茹\" if k == 1 else \"退茹\"", "(\"退茹\" if k == 1 else \"进茹\"", True),
        ChoHong("l4a-thuong-hop-dia", "上合 xét can địa thay vì can thiên", "kmdg/l4_minh_phap.py",
                "(\"上合\" if t in THUONG", "(\"上合\" if d in THUONG", True),
        ChoHong("l4a-chinh-xung-dao", "正冲 thành thiên khắc địa (sách 【按】: 下克上)", "kmdg/l4_minh_phap.py",
                "KHAC[HANH_CAN[d]] == HANH_CAN[t]", "KHAC[HANH_CAN[t]] == HANH_CAN[d]", True),
        ChoHong("l4a-noi-xam-hai", "Đảo 内侵 / 内害 (sách: âm bị dương khắc là 侵)", "kmdg/l4_minh_phap.py",
                "(\"被克\", \"阴\", \"阳\"): \"内侵\", (\"被克\", \"阳\", \"阴\"): \"内害\"",
                "(\"被克\", \"阴\", \"阳\"): \"内害\", (\"被克\", \"阳\", \"阴\"): \"内侵\"", True),
        ChoHong("l4a-duong-uy-25", "扬威 chỉ cung 2, 5 (chú) thay vì 2, 5, 8 (câu ca, QUYET_DINH E3)", "kmdg/l4_minh_phap.py",
                "DUONG_UY_CUNG_8 = True", "DUONG_UY_CUNG_8 = False", True),
        ChoHong("l4a-luc-than-tuong-doi", "六親 chọn tên theo âm dương so với can giờ (sách: tuyệt đối, QUYET_DINH E4)",
                "kmdg/l4_minh_phap.py", "duong if _am_duong(can) == \"阳\" else am",
                "duong if _am_duong(can) != _am_duong(can_gio) else am", True),
        ChoHong("l4a-luc-than-cung-gio", "六親 xét cả cung can giờ", "kmdg/l4_minh_phap.py",
                "(\"\" if p == cg else luc_than", "(\"\" if False else luc_than", True),
        ChoHong("l4a-giap-dia-tat", "Bỏ Giáp ẩn trên địa bàn (QUYET_DINH E2)", "kmdg/l4_minh_phap.py",
                "        if giap_dia:\n", "        if False:\n", True),
        ChoHong("l4a-mon-cung-dao", "Đảo 交和 / 结义 (MP-LD: môn sinh cung là 交和)", "kmdg/l4_minh_phap.py",
                "\"和\": (\"交和\", \"L4M-MC-01\")", "\"和\": (\"结义\", \"L4M-MC-01\")", True),
        ChoHong("l4a-v21-dao", "V21 đảo nghĩa: (b) thành sau giờ Ngọ (QUYET_DINH E1)", "kmdg/l2_phi_ban.py",
                "if tham_so.V21 == \"a\" else don", "if tham_so.V21 == \"b\" else don", True),
        ChoHong("l4a-than-vuong-dong", "旺動 bỏ thần", "kmdg/l4_minh_phap.py",
                "elif s.ten == \"旺动\":", "elif s.ten == \"旺动\" and not s.doi_tuong.startswith(\"than:\"):", True),
    ],
    # lượt L4b Minh Pháp: 奇格, 遁 / 道 / 诈 / 假, 遍干, 周游, JSON (kmdg/l4_minh_phap.py, xuat_json.py), 06/12/2026
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo mp_l4b -- tests/test_l4b_minh_phap.py tests/test_xuat_json_minh_phap.py
    "mp_l4b": [
        ChoHong("l4b-dac-su-dao", "得使 đảo 丙: 戊庚 → 戊辛 (câu ca 「丙戊庚」)", "kmdg/l4_minh_phap.py",
                'DAC_SU = {"乙": "己辛", "丙": "戊庚", "丁": "壬癸"}', 'DAC_SU = {"乙": "己辛", "丙": "戊辛", "丁": "壬癸"}', True),
        ChoHong("l4b-du-nghi-cung-gio", "三奇游六仪 lấy cung can giờ thay cung địa bàn nghi tuần thủ (P5 i)", "kmdg/l4_minh_phap.py",
                "    s_tt = ban.cuc.cung_tuan_thu\n", "    s_tt = ban.cung_can_gio\n", True),
        ChoHong("l4b-thu-mon-thien", "守门 tra can thiên bàn thay can địa bàn ở cung Trực Sử", "kmdg/l4_minh_phap.py",
                "            if o.dia_can in THU_MON:\n                ten, loi = THU_MON[o.dia_can]",
                "            if o.thien_can in THU_MON:\n                ten, loi = THU_MON[o.thien_can]", True),
        ChoHong("l4b-than-dia", "三隐宫 theo thần địa bàn (F1: thiên bàn)", "kmdg/l4_minh_phap.py",
                'THAN_AN = "thien"', 'THAN_AN = "dia"', True),
        ChoHong("l4b-tam-ky-dia", "三诈 nhận 三奇 cả ở địa bàn (F2: thiên bàn)", "kmdg/l4_minh_phap.py",
                'TAM_KY_TRA = "thien"', 'TAM_KY_TRA = "thien_dia"', True),
        ChoHong("l4b-chu-du-dia", "周游 tra can địa bàn (R6: thiên bàn)", "kmdg/l4_minh_phap.py",
                "CHU_DU[(o.thien_can, p)]", "CHU_DU[(o.dia_can, p)]", True),
        ChoHong("l4b-y-nghia-dao", "Lời 遍干 đảo 和义 / 迫制 (F9)", "kmdg/l4_minh_phap.py",
                'yn = (hoa_nghia if mc in ("和", "义") else bach_che if mc in ("迫", "制")',
                'yn = (bach_che if mc in ("和", "义") else hoa_nghia if mc in ("迫", "制")', True),
        ChoHong("l4b-bien-can-giap", "遍干 tra cả cặp Giáp ẩn (đổi 甲 thành 戊) (F5)", "kmdg/l4_minh_phap.py",
                '            if t != "甲" and d != "甲":', '            if True:\n                t, d = t.replace("甲", "戊"), d.replace("甲", "戊")', True),
        ChoHong("l4b-json-lop-dao", "JSON gắn lớp người giảng cho mọi cách", "kmdg/xuat_json.py",
                '"lop": LOP_CACH_MP.get(n["sach"], n["sach"])', '"lop": LOP_CACH_MP["MP-TXL"]', True),
        ChoHong("l4b-json-am-qn", "JSON lớp ám 括囊 lấy ám thiên làm ám địa", "kmdg/xuat_json.py",
                '"am_dia": thuan(qn.am_dia)', '"am_dia": thuan(qn.am_thien)', True),
    ],
    # Lượt L5a Minh Pháp (06/12/2026): khung L5 (三乙四宫, chủ – khách, Xu Yếu, ứng kỳ), chặn C2 / C6 / C7, JSON luan_doan
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo mp_l5a -- tests/test_l5_minh_phap.py tests/test_xuat_json_minh_phap.py
    "mp_l5a": [
        ChoHong("l5a-hanh-cung-dao", "Sinh khắc hai cung đảo chiều (b → a)", "kmdg/l5_minh_phap.py",
                'else quan_he_hanh(HANH_CUNG[a], HANH_CUNG[b])', 'else quan_he_hanh(HANH_CUNG[b], HANH_CUNG[a])', True),
        ChoHong("l5a-bo-dao", "克客盗客 bỏ 盗 (chỉ 克; G3)", "kmdg/l5_minh_phap.py",
                '        if q in ("克", "被生"):', '        if q == "克":', True),
        ChoHong("l5a-gian-khoang", "間 lấy số nằm giữa (không vòng) thay cung ngắn (G4)", "kmdg/l5_minh_phap.py",
                'GIAN = "ngan"', 'GIAN = "khoang"', True),
        ChoHong("l5a-am-quat-nang", "Bàn 括囊 dùng ám MP-LD (có 癸) thay ám địa 括囊 (G7)", "kmdg/l5_minh_phap.py",
                'if ts.V47 == "b":   # G7', 'if False:   # G7', True),
        ChoHong("l5a-v48-tru-nam", "Trụ năm Giáp (năm mệnh KD-02) lấy theo V13 thay V48 (G10, chốt 07/12/2026)", "kmdg/l5_minh_phap.py",
                'can = can_nam_thien(x, ts) if k == "nam"', 'can = can_tru_thien(x, ts) if k == "nam"', True),
        ChoHong("l5a-hu-nhat-nhan", "虛一待用 đảo nhãn bán hợp / củng (G8)", "kmdg/l5_minh_phap.py",
                'if k in "子午卯酉" else', 'if k not in "子午卯酉" else', True),
        ChoHong("l5a-m5-long", "明成暗敗 lỏng: phía minh không cần thuần (G6)", "kmdg/l5_minh_phap.py",
                'if tot_m and not xau_m and xung_a:', 'if tot_m and xung_a:', True),
        ChoHong("l5a-ung-gan-thien", "Ứng gần lấy can thiên bàn thay can địa bàn (「近期都在地儀奇」)", "kmdg/l5_minh_phap.py",
                'f"cung {p} địa bàn {o.dia_can}", (o.dia_can,)))', 'f"cung {p} địa bàn {o.dia_can}", (o.thien_can,)))', True),
        ChoHong("l5a-r9-gop", "R9: bỏ ghi chú trùng cung (G1)", "kmdg/l5_minh_phap.py",
                'trung = [w for w, q in vai.items() if q == p and w != v]', 'trung = []', True),
        ChoHong("l5a-c6-bo", "Bỏ chặn đầu vào không phải L4 Minh Pháp (C6)", "kmdg/l5_minh_phap.py",
                'if not isinstance(cc, CachCucMP):', 'if False:', True),
        ChoHong("l5a-c7-thanh-c6", "Cách cục phái khác báo C6 thay C7", "kmdg/l5_minh_phap.py",
                'raise ToHopCam("C7" if loai in', 'raise ToHopCam("C6" if loai in', True),
        ChoHong("l5a-c2-bo", "Lối vào thời điểm bỏ kiểm cấu hình (C2)", "kmdg/minh_phap.py",
                '    kiem_cau_hinh(cau_hinh)', '    pass', True),
        ChoHong("l5a-json-ky", "JSON cắt bớt mốc ứng kỳ", "kmdg/xuat_json.py",
                '"ky": list(c.ky)', '"ky": list(c.ky)[:1]', True),
    ],
    # Lượt L5b Minh Pháp (06/12/2026): dụng thần theo việc (kmdg/l5_minh_phap_dung_than.py), D1–D8, JSON mục
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo mp_l5b -- tests/test_l5_minh_phap_dung_than.py
    "mp_l5b": [
        ChoHong("l5b-so-an-cu", "数目 theo thứ tự câu ca (丙2 丁7 庚4 辛9), bảng cũ trước kiểm toán (D6)", "kmdg/l5_minh_phap_dung_than.py",
                '(1, 6, 3, 8, 7, 2, 5, 10, 9, 4)', '(1, 6, 3, 8, 2, 7, 5, 10, 4, 9)', True),
        ChoHong("l5b-rel5-dao", "Bảng 伤门 tr.56: đảo 克制 ↔ 脱泄", "kmdg/l5_minh_phap_dung_than.py",
                '"克": "克制", "被生": "脱泄"}[q]', '"克": "脱泄", "被生": "克制"}[q]', True),
        ChoHong("l5b-than-vang", "Thần vắng: báo không có thay vì lấy ô cùng vị trí (D2)", "kmdg/l5_minh_phap_dung_than.py",
                'THAN_VANG = "o"', 'THAN_VANG = "vang"', True),
        ChoHong("l5b-tu-tung-dao", "词讼: nguyên cáo lấy 天乙 như người giảng (D1)", "kmdg/l5_minh_phap_dung_than.py",
                '("原告 (主)", "vai:地乙"), ("被告 (客)", "vai:天乙")', '("原告 (主)", "vai:天乙"), ("被告 (客)", "vai:地乙")', True),
        ChoHong("l5b-dao-hai-nhanh", "盗匪: xét cả nhánh khác cung khi đã có cặp cùng cung (D5)", "kmdg/l5_minh_phap_dung_than.py",
                '        if not cung_cap:\n', '        if True:\n', True),
        ChoHong("l5b-ruy-noi-dao", "Bệnh nội / ngoại: không đảo theo độn", "kmdg/l5_minh_phap_dung_than.py",
                'noi = (1, 8, 3, 4) if ban.cuc.don == "阳" else (9, 2, 7, 6)', 'noi = (1, 8, 3, 4)', True),
        ChoHong("l5b-ung-ky-thien", "Ứng kỳ lấy can thiên bàn dưới dụng thần", "kmdg/l5_minh_phap_dung_than.py",
                'f"cung {p} địa bàn {d}", ky=(d,))]', 'f"cung {p} địa bàn {d}", ky=(t,))]', True),
        ChoHong("l5b-co-linh-im", "来人: bỏ báo chưa xét 机铃格 (D7)", "kmdg/l5_minh_phap_dung_than.py",
                'if q == "生" and mc in ("和", "义") and not tien:', 'if False:', True),
        ChoHong("l5b-menh-im", "Không có năm mệnh: không báo chưa xét", "kmdg/l5_minh_phap_dung_than.py",
                'chua_xet += [(x, "cần năm sinh người hỏi (nien_menh)") for x in m.cau if x in CAN_MENH]', 'pass', True),
        ChoHong("l5b-c6-bo", "Bỏ chặn đầu vào không phải L4 Minh Pháp (C6 / C7)", "kmdg/l5_minh_phap_dung_than.py",
                'if not isinstance(cc, CachCucMP):', 'if False:', True),
        ChoHong("l5b-json-nguon", "JSON mục lấy nguồn của câu khác", "kmdg/xuat_json.py",
                '"nguon": nguon(c.ma, c.nguon)}\n\n\ndef luan_doan_muc_minh_phap_json',
                '"nguon": nguon("L5M-DT-01", c.nguon)}\n\n\ndef luan_doan_muc_minh_phap_json', True),
    ],
    "mp_l5c": [
        ChoHong("l5c-bac8-nguoc", "Tám bậc đếm ngược chiều vòng 帝出乎震 (E5)", "kmdg/l5_minh_phap_tap_su.py",
                '(VONG_8.index(_cung_vong(p, don)) - VONG_8.index(nha)) % 8', '(VONG_8.index(nha) - VONG_8.index(_cung_vong(p, don))) % 8', True),
        ChoHong("l5c-cung5-dao", "Cung 5: dương như 2, âm như 8 (đảo 「五則陽八陰二」)", "kmdg/l5_minh_phap_tap_su.py",
                'return p if p != 5 else (8 if don == "阳" else 2)', 'return p if p != 5 else (2 if don == "阳" else 8)', True),
        ChoHong("l5c-menh-truoc-so", "命前 theo vòng số 1…9 (phương án E4 không chọn)", "kmdg/l5_minh_phap_tap_su.py",
                'return VONG_8[(VONG_8.index(_cung_vong(m, don)) + 1) % 8]', 'return m % 9 + 1', True),
        ChoHong("l5c-tiet-lech", "24 tiết → 八節 lệch một tiết", "kmdg/l5_minh_phap_tap_su.py",
                'return VONG_8[TEN_TIET.index(tiet_khi) // 3]', 'return VONG_8[(TEN_TIET.index(tiet_khi) + 1) // 3 % 8]', True),
        ChoHong("l5c-quan-tai-dao", "官星 lấy hành bị 时干 khắc (đảo 官 / 財, E2)", "kmdg/l5_minh_phap_tap_su.py",
                'if HANH_CAN[ban[p].thien_can] == KHAC_RA[h])', 'if HANH_CAN[ban[p].thien_can] == KHAC[h])', True),
        ChoHong("l5c-thoi-can-goc", "时干 lấy can giờ gốc (giờ Giáp: 甲 Mộc) thay vì can thiên bàn cung 时干 (E2)", "kmdg/l5_minh_phap_tap_su.py",
                'return tt.ban[tt.cung_ten["时干"]].thien_can', 'return tt.ban.cuc.gio[0]', True),
        ChoHong("l5c-tai-suy-thai", "財衰 gồm cả 胎 (E6)", "kmdg/l5_minh_phap_tap_su.py",
                'TAI_SUY = ("沒", "死", "四", "休", "廢")', 'TAI_SUY = ("沒", "死", "四", "休", "廢", "胎")', True),
        ChoHong("l5c-xung-menh-truoc-bo-khac", "冲在命前: bỏ điều kiện 死门 khắc mệnh", "kmdg/l5_minh_phap_tap_su.py",
                'if t == pc and _rel(pd, menh) == "克命":', 'if t == pc:', True),
        ChoHong("l5c-nhat-gia-im", "风 輔星不動: không báo chưa hỗ trợ ở mục 风 (E1)", "kmdg/l5_minh_phap_tap_su.py",
                '"L5M-ZS-06": ("「輔星不動棲林鳥」: chú 「日局天盤天輔居於死四之地」 — cần bàn Nhật gia (E1)", ("MP-PF",)),',
                '"L5M-ZS-06": ("「輔星不動棲林鳥」: chú 「日局天盤天輔居於死四之地」 — cần bàn Nhật gia (E1)", ()),', True),
        ChoHong("l5c-tiet-im", "Thiếu tiết khí: không báo chưa xét 行市 tám bậc", "kmdg/l5_minh_phap_tap_su.py",
                'cx.append(("L5M-ZS-18", "cần tiết khí (tám bậc 旺相胎沒死四休廢 theo 八節)"))', 'pass', True),
        ChoHong("l5c-canh-bao-im", "Bỏ cảnh báo hai cung 財星 trái nhau (E2)", "kmdg/l5_minh_phap_tap_su.py",
                '    if ma != "MP-HS":\n        return []', '    if True:\n        return []', True),
        ChoHong("l5c-dong-moi-yeu-to", "動爻 = cung có bất kỳ yếu tố 旺動 (phương án E3 không chọn)", "kmdg/l5_minh_phap_tap_su.py",
                'return any(s.ten == "旺动" and s.doi_tuong == f"can:{c}" for s in tt[p])', 'return any(s.ten == "旺动" for s in tt[p])', True),
    ],
    "mp_luot5": [   # lượt 5 kiểm lại độc lập L3–L5 Minh Pháp: sửa trực tiếp và H1–H9, 06/12/2026
        ChoHong("luot5-h1-khac-cheo", "生中帶尅: tính cả khắc chéo (phương án Gemini không chọn, H1)", "kmdg/l5_minh_phap.py",
                "khac_m = [q for q in minh if q.ten == \"克\" and q.lop in (\"thien-thien\", \"dia-dia\")]", "khac_m = [q for q in minh if q.ten == \"克\"]", True),
        ChoHong("luot5-h1-bo-hk", "生中帶尅: bỏ nhánh 協生 + 互克 (H1)", "kmdg/l5_minh_phap.py",
                "if co_hs and (khac_m or co_hk):", "if co_hs and khac_m:", True),
        ChoHong("luot5-h1-bo-tdp", "L3 bỏ 天地並尅 / 並生 (H1)", "kmdg/l3_minh_phap.py",
                "if all(any(q.ten == tu_den and q.tu == x and q.lop == lop for q in minh) for lop in (\"thien-thien\", \"dia-dia\")):", "if False:", True),
        ChoHong("luot5-h2-truc-dia", "沖中帶合 / 合中夾沖: trục địa – địa thay thiên – thiên (H2)", "kmdg/l5_minh_phap.py",
                "tt_xung = any(q.lop == \"thien-thien\" for q in xung_m)", "tt_xung = any(q.lop == \"dia-dia\" for q in xung_m)", True),
        ChoHong("luot5-h2-hai-cau-don", "Vừa hợp vừa xung: in câu đơn 結合 như trước lượt 5 (H2)", "kmdg/l5_minh_phap.py",
                "    if hop_m and xung_m:\n        # H2", "    if False:\n        # H2", True),
        ChoHong("luot5-h3-bo-ngay", "VS-01 chỉ xét tháng, bỏ ngày (H3)", "kmdg/l5_minh_phap.py",
                "bn = vuong_suy_thang(HANH_CUNG[p], tt.ngay[1]) if tt.ngay else None", "bn = None", True),
        ChoHong("luot5-h5-bo-xung-mo", "UK-05 bỏ 冲開 ứng ngày hợp (H5)", "kmdg/l5_minh_phap.py",
                "        if frozenset((t, d)) in XUNG_CAN:\n            gc =", "        if False:\n            gc =", True),
        ChoHong("luot5-h6-am-hop-minh-xung", "暗合 không xét can minh xung (H6)", "kmdg/l5_minh_phap.py",
                "if hop_a and not xung_a and not xung_m:", "if hop_a and not xung_a:", True),
        ChoHong("luot5-h6-tha-cap-am", "他駮 tính cả cặp ám thứ hai (định nghĩa cũ, 暗冲未驳 thành chết; H6)", "kmdg/l5_minh_phap.py",
                "tha = xung_m + [q for q in qh if q.lop == \"tang\" and q.ten == \"破\"]", "tha = xung_m + xung_a[1:]", True),
        ChoHong("luot5-h7-bo-doi-cung", "QH-12 bỏ tầng đối cung (H7)", "kmdg/l5_minh_phap.py",
                "        if frozenset((a, b)) in DOI_CUNG:", "        if False:", True),
        ChoHong("luot5-uk02-bo-can-xung", "UK-02 墓 bỏ ngày can xung can nhập mộ (「應辰日壬日」)", "kmdg/l5_minh_phap.py",
                "xc = _xung_can(x) if loai in (\"can\", \"dia_can\") else None", "xc = None", True),
        ChoHong("luot5-dt22-bo-o-thay", "DT-22 không lấy ô thay D2 (勾 thay 白, 元 thay 朱)", "kmdg/l5_minh_phap_dung_than.py",
                "x = t if t in (\"朱\", \"白\") else thay", "x = t if t in (\"朱\", \"白\") else None", True),
        ChoHong("luot5-dt27-lay-o-thay", "DT-27 lấy ô thay trùng thần kia cùng mục", "kmdg/l5_minh_phap_dung_than.py",
                "if q is not None and gcv.get(ten, \"\").startswith(\"bàn không có\") and q == vt[kia]:", "if False:", True),
        ChoHong("luot5-dt41-trung", "DT-41 in hai câu 空亡 khi 庚 và cung cùng không", "kmdg/l5_minh_phap_dung_than.py",
                " and not any(c.cau == \"L5M-DT-41:空亡\" for c in ra):", ":", True),
        ChoHong("luot5-dt48-at-den", "DT-48 命生方 nói 「ắt đến」, bỏ 他来脱我 (H4)", "kmdg/l5_minh_phap_dung_than.py",
                "\"mệnh sinh phương người kia (tương sinh): người đến nhưng hao ta — 「他来脱我终非喜」 (thiên 2)\"", "\"mệnh sinh phương người kia (tương sinh): người ắt đến\"", True),
        ChoHong("luot5-zs19-mot-tang", "ZS-19 chỉ xét thiên bàn, bỏ nhãn 两层相反 (H8)", "kmdg/l5_minh_phap_tap_su.py",
                "    if ad[0] == ad[1]:\n        ra.append(_z(\"L5M-ZS-19\", ad[0]", "    if True:\n        ra.append(_z(\"L5M-ZS-19\", ad[0]", True),
        ChoHong("luot5-h9-ca-ba", "諸象 đòi cả ba tượng (phương án không chọn, H9)", "kmdg/l5_minh_phap_tap_su.py",
                "chu_khac = so_khac >= 2 and so_sinh == 0", "chu_khac = so_khac >= 3", True),
        ChoHong("luot5-h9-35-mot", "ZS-35 / 36: một tượng khắc cung động là đủ (H9)", "kmdg/l5_minh_phap_tap_su.py",
                "kh = kh if len(kh) >= 2 and not sinh_d else []", "kh = kh if len(kh) >= 1 else []", True),
    ],
    "dot3": [
        ChoHong("d3-ban-chep-chuoi", "Cát môn của Dương Bàn chép lại thành chuỗi như trước Đợt 3 (khác kiểu với co_so)",
                "kmdg/l4_duong_ban.py", "from .co_so import", "CAT_MON_CU = \"开休生\"\nfrom .co_so import"),
        ChoHong("d3-tam-hop-thu-tu", "三合 Minh Pháp liệt kê theo thứ tự bảng chung (đổi thứ tự so với trước khi gom)",
                "kmdg/l3_minh_phap.py", "    for bo in (TAM_HOP[0], TAM_HOP[2], TAM_HOP[3], TAM_HOP[1]):",
                "    for bo in TAM_HOP:"),
        ChoHong("d3-ban-chep", "Bảng 5 khí của Dương Bàn thành bản chép riêng của HANH_CHI (không mượn co_so)",
                "kmdg/l3_duong_ban.py", "THANG_HANH = HANH_CHI  #", "THANG_HANH = dict(HANH_CHI)  #"),
        ChoHong("d3-ban-chep-tap", "Cát môn của Dương Bàn chép thành tập riêng", "kmdg/l4_duong_ban.py",
                "from .co_so import", "CAT_MON_RIENG = frozenset(\"开休生\")\nfrom .co_so import"),
        ChoHong("d3-except-rong", "Chủ–khách nuốt mọi lỗi của vuong_suy (except Exception như trước Đợt 3)",
                "kmdg/l5_chu_khach.py", "        except ChuaCoNguon:  #", "        except Exception:  #"),
    ],
    # V48 (07/12/2026): năm Giáp của Minh Pháp tách khỏi V13 — năm mệnh + trụ năm lấy 戊 (MP-LD tr.pdf 7; anh Dũng chốt)
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo mp_v48 -- tests/test_l3_minh_phap.py tests/test_l4_minh_phap.py tests/test_l4b_minh_phap.py tests/test_l5_minh_phap.py tests/test_l5_minh_phap_dung_than.py tests/test_l5_minh_phap_tap_su.py
    "mp_v48": [
        ChoHong("v48-bo-qua", "Năm Giáp bỏ qua V48, đọc V13 (như trước 07/12)", "kmdg/l3_minh_phap.py",
                'if tham_so.V48 == "a" else "戊"', 'if tham_so.V13 == "a" else "戊"', True),
        ChoHong("v48-tru-thang-ngay", "Trụ tháng / ngày Giáp đọc V48 thay V13", "kmdg/l3_minh_phap.py",
                'LUC_THAP.index(can_chi) // 10] if tham_so.V13 == "a"', 'LUC_THAP.index(can_chi) // 10] if tham_so.V48 == "a"', True),
        ChoHong("v48-kd02-thang-ngay", "KD-02: tháng / ngày Giáp lấy theo năm (V48)", "kmdg/l5_minh_phap.py",
                'if k == "nam" else can_tru_thien(x, ts)', 'if k == "nam" else can_nam_thien(x, ts)', True),
        ChoHong("v48-l4-nghi-gio", "L4 遍干: Giáp năm sinh ẩn dưới nghi của giờ thay can thiên bàn cung 年命", "kmdg/l4_minh_phap.py",
                'giap.append(("năm sinh Giáp", ban[tt.cung_ten["年命"]].thien_can))', 'giap.append(("năm sinh Giáp", ban.cuc.nghi))', True),
        ChoHong("v48-tap-su-thang", "雜事: tháng Giáp lấy chữ 甲 (không tìm được cung)", "kmdg/l5_minh_phap_tap_su.py",
                'cung_can_thien(ban, can_tru_thien(thang, tt.tham_so))', 'cung_can_thien(ban, thang[0])', True),
        ChoHong("v48-thai-tue", "Thái tuế năm Giáp lấy nghi tuần thủ (bỏ V48)", "kmdg/l5_minh_phap_dung_than.py",
                'c = can_nam_thien(nam, ts)', 'c = can_nam_thien(nam, type(ts)(V48="a"))', True),
    ],
    # Kế hoạch ghép web G0 / G1 (07/12/2026, G0.9): bảng giao tiết, lối vào JSON Phi Bàn mới, kiểm đầu vào, sat_giao_tiet,
    # tham_so Minh Pháp, kha_dung, công cụ chép.
    #    python ma-nguon/cong_cu/thu_lam_hong.py --bo ghep_web -- tests/test_lien_thong_web.py tests/test_gio_chan_thai_duong.py tests/test_bang_giao_tiet.py tests/test_l0_lich.py tests/test_xuat_json.py tests/test_chep_sang_trach_nhat.py
    "ghep_web": [
        ChoHong("gw-bang-lech-giay", "Đọc bảng giao tiết lệch 1 giây", "kmdg/l0_lich.py",
                "(_EPOCH + timedelta(seconds=s), i)", "(_EPOCH + timedelta(seconds=s + 1), i)", True),
        ChoHong("gw-pb-bo-su-viec", "Lối vào luận Phi Bàn bỏ qua su_viec người dùng chọn", "kmdg/xuat_json.py",
                "tuple(su_viec or ())", "()", True),
        ChoHong("gw-kinh-do-bool", "Kiểm kinh_do bằng isinstance (lọt True / False)", "kmdg/xuat_json.py",
                "if type(kinh_do) not in (int, float) or", "if not isinstance(kinh_do, (int, float)) or", True),
        ChoHong("gw-nguong-giao-tiet", "Ngưỡng sát giao tiết hạ còn 60 giây", "kmdg/l0_lich.py",
                "nguong_giay: int = 120", "nguong_giay: int = 60", True),
        ChoHong("gw-tham-so-mp", "Khối tham_so Minh Pháp lấy bộ biến thể Phi Bàn cổ (lỗi cũ)", "kmdg/xuat_json.py",
                '"tham_so": tham_so_json(ban.tham_so, PHI_BAN, HE_MINH_PHAP),', '"tham_so": tham_so_json(ban.tham_so),', True),
        # giờ chân thái dương bằng công thức (23/12/2026): chạy kèm tests/test_gio_chan_thai_duong.py
        ChoHong("gw-v6c-dao-dau", "Đảo dấu phương trình thời gian", "kmdg/l0_lich.py",
                "timedelta(seconds=phuong_trinh_thoi_gian(u))", "timedelta(seconds=-phuong_trinh_thoi_gian(u))", True),
        ChoHong("gw-v6c-quen-kinh-do", "Quên kinh độ nơi xem (lấy kinh tuyến 105°)", "kmdg/l0_lich.py",
                "timedelta(hours=kinh_do / 15.0)", "timedelta(hours=7)", True),
        ChoHong("gw-sat-gio-lech-canh", "Mốc đổi canh lấy giờ chẵn", "kmdg/l0_lich.py",
                "timedelta(hours=moc.hour % 2 + 1)", "timedelta(hours=moc.hour % 2)", True),
        ChoHong("gw-kieu-vai-chon", "Bỏ chặn kiểu vai_chon (lọt AttributeError → 500)", "kmdg/xuat_json.py",
                '    _kieu("vai_chon", vai_chon, bang_ds=True)\n', ""),
        ChoHong("gw-chep-md5-crlf", "md5 bản chép không chuẩn hóa xuống dòng", "cong_cu/chep_sang_trach_nhat.py",
                'hashlib.md5(b.replace(b"\\r\\n", b"\\n")).hexdigest()', "hashlib.md5(b).hexdigest()"),
        # phản biện 07/12/2026 (tác tử code-reviewer): 4 chỗ hở tìm thêm, đã vá
        ChoHong("gw-dung-than-mot-chu", "Bỏ chặn yếu tố can / sao / chi không đúng một chữ (KeyError / StopIteration → 500)",
                "kmdg/l5_duong_ban_yeu_to.py", 'if loai in ("can", "dia_can", "sao", "chi") and len(x) != 1:', "if False:"),
        ChoHong("gw-overflow-utc", "Không bắt OverflowError khi đổi thời điểm biên sang UTC", "kmdg/xuat_json.py",
                "    except OverflowError:  # vd", "    except ZeroDivisionError:  # vd"),
        ChoHong("gw-lien-ket", "Không chặn junction / symlink trong kmdg đích", "cong_cu/chep_sang_trach_nhat.py",
                '    lk = lien_ket_trong(dich / "kmdg")', "    lk = []"),
        ChoHong("gw-ghi-roi-xoa", "Ghi tệp nguồn rồi mới xóa tệp thừa (mất tệp khi tên chỉ khác hoa / thường)",
                "cong_cu/chep_sang_trach_nhat.py",
                "        (kmdg_dich / k).unlink()\n    for k, b in nguon.items():\n        p = kmdg_dich / k\n"
                "        p.parent.mkdir(parents=True, exist_ok=True)\n        if not p.exists() or p.read_bytes() != b:\n"
                "            p.write_bytes(b)\n",
                "        pass\n    for k, b in nguon.items():\n        p = kmdg_dich / k\n"
                "        p.parent.mkdir(parents=True, exist_ok=True)\n        if not p.exists() or p.read_bytes() != b:\n"
                "            p.write_bytes(b)\n    for k in thua:\n        (kmdg_dich / k).unlink()\n"),
    ],
    # LL-3 (09/12/2026): gợi ý hướng Phi Bàn; chạy: --bo ll3 -- tests/test_goi_y_huong.py tests/test_loi_luan.py
    "ll3": [
        ChoHong("ll3-bo-chan", "Bỏ chặn hạ bậc (nen mà Không vong / Môn bức / cách xấu vẫn nen)", "kmdg/goi_y_huong.py",
                '            if xep == "nen" and chan:', '            if False and chan:'),
        ChoHong("ll3-bac2-bo-mo", "Bậc 2 bỏ vế 「入墓之方」 (chỉ còn Không vong)", "kmdg/goi_y_huong.py",
                "    if kv or mo:", "    if kv:"),
        ChoHong("ll3-bac1-bo-uu-tien", "Bậc 1 không áp uu_tien (L5-QU-15)", "kmdg/goi_y_huong.py",
                "        ra[p] = [c for c in ap if c.ma not in thua]", "        ra[p] = ap"),
        ChoHong("ll3-khong-dien-phuong", "Câu chỉ phương không điền phương (giữ cờ noi)", "kmdg/loi_luan.py",
                '        con.remove("noi")', "        pass"),
        ChoHong("ll3-tranh-dao", "hang_dau.tranh lấy điểm cao nhất thay vì thấp nhất", "kmdg/goi_y_huong.py",
                '    tranh = sorted((h for h in huong if h["xep"] == "tranh"), key=lambda h: (h["diem"], h["cung"]))',
                '    tranh = sorted((h for h in huong if h["xep"] == "tranh"), key=lambda h: (-h["diem"], h["cung"]))'),
    ],
    # LL-5 Dương Bàn (09/12/2026): lời luận + gợi ý hướng; chạy: --bo ll5db -- tests/test_loi_luan_duong_ban.py tests/test_loi_luan.py
    # (không kèm test_hop_dong_ll4.py: test đọc GHEP_WEB_TRACH_NHAT.md ở gốc kho, bản chép tạm không có)
    "ll5db": [
        ChoHong("ll5db-bo-chan", "Bỏ chặn hạ bậc (nen mà Không vong giờ / Môn bức / cách xấu vẫn nen)",
                "kmdg/loi_luan_duong_ban.py", "            if chan:\n", "            if False:\n"),
        ChoHong("ll5db-xe-thuyen", "Câu xe / thuyền tính vào nghiêng như câu thường", "kmdg/loi_luan_duong_ban.py",
                '        if kq.trang_thai == "ap" and kq.ma in CAU_PHUONG_TIEN:', "        if False:"),
        ChoHong("ll5db-ten-vai-chon", "Bỏ tên vai theo phương án chọn (người khác đi vẫn gọi là bạn)",
                "kmdg/loi_luan_duong_ban.py",
                "    return TEN_VAI_CHON.get((m.ma, v, tuple(vai.get(v, ()))), TEN_VAI.get((m.ma, v), v))",
                "    return TEN_VAI.get((m.ma, v), v)"),
        ChoHong("ll5db-nien-menh", "Câu thiếu năm sinh coi như máy chưa tự kiểm (không xin năm sinh)",
                "kmdg/loi_luan_duong_ban.py", '        ra.add("nien_menh")', "        pass"),
        ChoHong("ll5db-dai-hung", "Câu đại hung (CX-05) không buộc nên tránh", "kmdg/loi_luan_duong_ban.py",
                "    if dai:\n", "    if False:\n"),
        ChoHong("ll5db-dem-trung-cach", "Đếm trùng ô khắc ứng KNCM cùng cặp can với cách TKCM", "kmdg/loi_luan_duong_ban.py",
                '        if c.loai == "khac_ung" and {m.group(0) for m in CAP_CAN.finditer(c.doi_tuong or "")} & cap_l4:',
                "        if False:"),
        ChoHong("ll5db-nguoi-di-thang", "Phép xuất hành lấy người đi là 月干 thay vì 日干", "kmdg/loi_luan_duong_ban.py",
                "    vai_cx = D.vai_cua(m_cx)", '    vai_cx = dict(D.vai_cua(m_cx), 本人=("月干",))'),
        ChoHong("ll5db-canh-bao-chung", "Cảnh báo cả bàn dùng câu chung 'thế xấu cho mọi việc'", "kmdg/loi_luan_duong_ban.py",
                "            luu_y = NGHIA_TOAN_BAN[han][1]", "            luu_y = True"),
        ChoHong("ll5db-khong-cau-thanh-khong-thuan", "Hướng không câu nào áp xếp không thuận thay vì chưa rõ",
                "kmdg/loi_luan_duong_ban.py", '            xep, theo, co_xau = "chua_ro",',
                '            xep, theo, co_xau = "khong_thuan",'),
    ],
    # LL-5 Minh Pháp (10/12/2026): chạy: --bo ll5mp -- tests/test_loi_luan_minh_phap.py tests/test_loi_luan.py
    "ll5mp": [
        ChoHong("ll5mp-bo-chan", "Bỏ chặn hạ bậc (nen mà Không vong / cửa bị cung khắc vẫn nen)", "kmdg/loi_luan_minh_phap.py",
                "            if chan:\n", "            if False:\n"),
        ChoHong("ll5mp-tiet-la-tot", "Phép xuất hành coi mệnh sinh hướng (rút khí) là tốt", "kmdg/loi_luan_minh_phap.py",
                '"被生": ("khong_thuan", ', '"被生": ("nen", '),
        ChoHong("ll5mp-khong-xin-nam-sinh", "Câu cần năm sinh coi như máy chưa tự kiểm", "kmdg/loi_luan_minh_phap.py",
                '        return "nien_menh"', "        return None"),
        ChoHong("ll5mp-bo-ung-ky", "Bỏ ý ứng kỳ (can dưới dụng thần) ở tầng 2", "kmdg/loi_luan_minh_phap.py",
                '        if c.cau == "L5M-DT-46:应期" and c.ky:', "        if False:"),
        ChoHong("ll5mp-luc-hop-thanh-thai-am", "Phương tìm người bỏ đi lấy 太阴 thay 六合", "kmdg/loi_luan_minh_phap.py",
                '    "MP-TW": (("六合", "L5M-DT-11", "Hướng tìm người bỏ đi"),',
                '    "MP-TW": (("太阴 (nữ)", "L5M-DT-11", "Hướng tìm người bỏ đi"),'),
        ChoHong("ll5mp-menh-khong-la-ta", "Thế cung năm mệnh không coi là thế của bạn", "kmdg/loi_luan_minh_phap.py",
                '"la_ta": v == "年命"', '"la_ta": False'),
    ],
    # SD-4 lời dễ hiểu (17/12/2026): chạy: --bo sd4 -- tests/test_sd4_loi_de_hieu.py tests/test_loi_luan.py
    # (sau 17/12 tối thêm các chỗ hỏng của quyết định E-e / SD-4: thêm tests/test_l5_duong_ban_dung_than.py
    #  tests/test_loi_luan_duong_ban.py tests/test_loi_luan_minh_phap.py)
    "sd4": [
        ChoHong("sd4-tat-cam", "Tắt máy chặn cụm khó hiểu (T2)", "kmdg/loi_luan.py",
                "        m = CAM_SD4.search(s) or (CAM_SD4_TANG_1.search(s) if i < len(tang_1) else None)", "        m = None"),
        ChoHong("sd4-ten-sach-tang-1", "Cho tên cách cổ (tên sách: …) lên tầng 1", "kmdg/loi_luan.py",
                "CAM_SD4.search(s) or (CAM_SD4_TANG_1.search(s) if i < len(tang_1) else None)", "CAM_SD4.search(s)"),
        ChoHong("sd4-ke-huong", "Kể hướng như cũ: chỉ 2 hướng đầu, không nói số còn lại (T3)", "kmdg/goi_y_huong.py",
                ' + (f" (còn {so - len(ds)} hướng cùng loại, xem mục Hướng)" if so > len(ds) else "")', ""),
        ChoHong("sd4-nguoc-im", "Hoàn cảnh ngược kết luận vẫn lên tầng 1 (SD-4 câu 2 A, 17/12/2026)", "kmdg/loi_luan.py",
                '    return ma_ng in ("chua_ro", "lan") or (ma_ng == "tot" and diem > 0) or (ma_ng == "xau" and diem < 0)',
                "    return True"),
        ChoHong("sd4-cau-nguoc-nhau", "Câu thuận và câu nghịch cùng áp: kể như cũ, không nói chưa đủ căn cứ (SD-4 câu 1 A)",
                "kmdg/loi_luan.py", "    if t and x:   #", "    if False:   #"),
        ChoHong("sd4dt-ung-ky", "Câu ứng kỳ Minh Pháp kể ngày, ở lớp chính cả khi chưa kết luận (SD-4 sau đọc thử A)",
                "kmdg/loi_luan_minh_phap.py", '    co_kl = ll["nghieng"] in ("tot", "xau")', "    co_kl = True"),
        ChoHong("sd4dt-lop", "Mọi ý hoàn cảnh (mọi vai) lên lớp chính (SD-4 sau đọc thử B)", "kmdg/loi_luan.py",
                '        elif id(tc) in chinh and so < SO_Y_HOAN_CANH_CHINH and y["loi"].split(" — theo ")[0] not in da:', "        elif True:"),
        ChoHong("sd4dt-ten-cach", "Tên cách cổ để lại trong lời Vì sao (SD-4 sau đọc thử B)", "kmdg/loi_luan.py",
                '    ten = MAU_TEN_SACH.findall(y["loi"])', "    ten = []"),
        # khuôn tra_loi (23/12/2026; thay sd4dt-huong-dan vì câu «hỏi lại giờ khác» đã bỏ)
        ChoHong("tl-bo-dieu-kien-vang", "Lời «vì» bỏ điều kiện «không có…» (DT-ZR: toàn dấu hiệu tốt mà kết «không được thăng»)",
                "kmdg/vi_dieu_kien.py", '        vang = [self.vang(d[1]) for d in ds if d[0] == "khong_co"]', "        vang = []"),
        ChoHong("tl-khong-gop-trai-chieu", "Hai câu trái nhau mà không có lời gộp", "kmdg/tra_loi.py",
                '        ra.append(ve("trai_chieu", "Hai loại dấu hiệu này', '        ra.append(ve("chi_tiet", "Hai loại dấu hiệu này'),
        ChoHong("tl-xin-nhap-bua", "Xin nhập cả khi không giá trị nào đổi được kết luận", "kmdg/tra_loi.py",
                "        if any(chia_nhom(ap, ta)[2] != nghieng for ap in sinh()):", "        if True:"),
        ChoHong("tl-giai-nghia-lan-dau", "Từ chuyên môn không giải nghĩa ở lần đầu", "kmdg/vi_dieu_kien.py",
                "            if k in da:", "            if True:"),
        ChoHong("e-cau-phu-nhe", "Câu phụ mức nhẹ lại quyết nghiêng (E-e câu 6 A)", "kmdg/loi_luan.py",
                '        if _kh(c) in CAU_PHU_NHE and md == "phu":', "        if False:"),
        ChoHong("e-tai-chuc", "Câu thăng chức / giáng chức áp cả khi không cho biết đang giữ chức (E-e câu 4 A)",
                "kmdg/l5_duong_ban_dung_than.py", '        co = x in (getattr(nc, "su_viec", None) or ())', "        co = True"),
        ChoHong("e-gz10-ngay", "GZ-10 xét Không vong theo cả ngày (E-e câu 5 A)", "kmdg/l5_duong_ban_dung_than.py",
                '("khong_tru", "本人", "giờ")', '("khong", "本人")'),
        ChoHong("sd4-phan-biet-hoa", "Máy chặn cụm cũ phân biệt hoa / thường (Codex vòng 1 điểm 3)", "kmdg/loi_luan.py",
                "                     re.I)   # Codex vòng 1 điểm 3", "                     0)   # Codex vòng 1 điểm 3"),
        ChoHong("sd4-khung-che-ca-bang", "Khung che cả bảng dưới khóa lời (bỏ mất quyet_sach.phuong, đổi kiểu)",
                "cong_cu/sd4_khung.py", '    if isinstance(v, str):\n        return "<loi>"', '    if True:\n        return "<loi>"'),
    ],
}


def bam_du_an() -> dict:
    """Mã băm mọi tệp của các thư mục chép (trừ bộ đệm Python, pytest): để chứng minh không đụng thư mục dự án."""
    ra = {}
    for ten in CHEP:
        for p in sorted((GOC / ten).rglob("*")):
            if p.is_file() and not ({"__pycache__", ".pytest_cache", ".luu-quet"} & set(p.parts)):
                ra[str(p.relative_to(GOC))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return ra


def chep(dich: Path) -> None:
    dich = dich.resolve()
    if GOC in dich.parents or dich == GOC:
        raise SystemExit(f"Thư mục tạm {dich} nằm trong thư mục dự án: dừng")
    for ten in CHEP:
        shutil.copytree(GOC / ten, dich / ten, ignore=BO_QUA)
    # Tệp .md ở gốc dự án (GHEP_WEB_TRACH_NHAT.md, BAN_GIAO.md, CLAUDE.md…): test đọc qua parents[2]. Thiếu GHEP_WEB thì
    # test_hop_dong_ll4 hỏng ở lượt gốc (lần thứ hai thiếu tệp khi chép, 17/12/2026) — chép cả loạt thay vì liệt kê từng tệp.
    for p in GOC.glob("*.md"):
        shutil.copy2(p, dich / p.name)


def ap(dich: Path, ch: ChoHong) -> None:
    p = dich / "ma-nguon" / ch.tep
    s = p.read_text(encoding="utf-8")
    n = s.count(ch.cu)
    if n != 1:
        raise ValueError(f"{ch.ma}: đoạn mã cũ có {n} lần trong {ch.tep} (cần đúng 1): bảng đã cũ so với mã")
    p.write_text(s.replace(ch.cu, ch.moi), encoding="utf-8")


def chay(ma: str, ch: ChoHong | None, goc_tam: Path, them: list, dung: threading.Event | None = None) -> dict:
    kq = {"ma": ma, "mo_ta": ch.mo_ta if ch else "Bản gốc, không làm hỏng", "bat_buoc": bool(ch and ch.bat_buoc)}
    if dung is not None and dung.is_set():
        return kq | {"bo_qua": True}
    dich = goc_tam / ma
    chep(dich)
    try:
        if ch:
            ap(dich, ch)
    except ValueError as e:
        return kq | {"loi": str(e)}
    mn = dich / "ma-nguon"
    xml = dich / "ket_qua.xml"
    env = os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(mn), "PYTHONIOENCODING": "utf-8"}
    # Kiểm test nạp kmdg của bản chép, không phải của dự án
    nap = subprocess.run([sys.executable, "-c", "import kmdg; print(kmdg.__file__)"], cwd=mn, env=env,
                         capture_output=True, text=True, encoding="utf-8")
    if not Path(nap.stdout.strip()).resolve().is_relative_to(mn.resolve()):
        return kq | {"loi": f"kmdg nạp từ {nap.stdout.strip() or nap.stderr.strip()}, không phải bản chép"}
    t0 = time.time()
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}", *BO_TEST,
                        *them],
                       cwd=mn, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    kq["giay"] = round(time.time() - t0, 1)
    if r.returncode not in (0, 1) or not xml.exists():
        return kq | {"loi": f"pytest mã thoát {r.returncode}: " + (r.stdout + r.stderr)[-1500:]}
    tong = hong = 0
    ten_hong = []
    for tc in ET.parse(xml).getroot().iter("testcase"):
        tong += 1
        if tc.find("failure") is not None or tc.find("error") is not None:
            hong += 1
            ten_hong.append(f"{tc.get('classname', '').rsplit('.', 1)[-1]}::{tc.get('name')}")
    return kq | {"tong": tong, "hong": hong, "vi_du": ten_hong[:8]}


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap_ = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap_.add_argument("--bo", default="luot0", help="bộ chỗ hỏng trong BANG (mặc định luot0)")
    ap_.add_argument("--chi", default="", help="chỉ chạy các mã này, cách nhau dấu phẩy")
    ap_.add_argument("--nguong", type=int, default=1, help="số test hỏng tối thiểu mỗi chỗ (B9: 10)")
    ap_.add_argument("--song-song", type=int, default=min(4, os.cpu_count() or 1), help="số lượt chạy cùng lúc")
    ap_.add_argument("--giu", action="store_true", help="giữ thư mục tạm để xem lại")
    ap_.add_argument("--liet-ke", action="store_true", help="in bảng chỗ hỏng rồi thôi")
    ap_.add_argument("pytest", nargs="*", help="tham số thêm cho pytest (đặt sau --)")
    a = ap_.parse_args(argv)

    bo = BANG[a.bo]
    if a.chi:
        chon = set(a.chi.split(","))
        thieu = chon - {c.ma for c in bo}
        if thieu:
            raise SystemExit(f"Không có trong bộ {a.bo}: {', '.join(sorted(thieu))}")
        bo = [c for c in bo if c.ma in chon]
    if a.liet_ke:
        for c in bo:
            print(f"{c.ma:22} {'[bắt buộc] ' if c.bat_buoc else ''}{c.mo_ta}  ({c.tep})")
        return 0

    truoc = bam_du_an()
    goc_tam = Path(tempfile.mkdtemp(prefix="kmdg_thu_hong_"))
    print(f"Thư mục tạm: {goc_tam}")
    t0 = time.time()
    viec = [("goc", None)] + [(c.ma, c) for c in bo]
    # Lượt gốc hỏng thì các lượt chưa bắt đầu bỏ qua (lỗi lặp: chạy thu_lam_hong khi bộ test đủ còn hỏng, mất ~45 phút
    # mới biết; BAN_GIAO phiên 05/12/2026 (3)). Lượt gốc nộp trước nên luôn chạy ở đợt đầu.
    dung = threading.Event()

    def chay_mot(v):
        k = chay(v[0], v[1], goc_tam, a.pytest, dung)
        if v[0] == "goc" and ("loi" in k or k.get("hong")):
            dung.set()
        return k
    try:
        with ThreadPoolExecutor(max_workers=max(1, a.song_song)) as ex:
            kq = list(ex.map(chay_mot, viec))
    finally:
        if not a.giu:
            shutil.rmtree(goc_tam, ignore_errors=True)
    sau = bam_du_an()

    dat = True
    print(f"\n| Chỗ làm hỏng | Mã | Số test hỏng / tổng | Kết quả |\n|---|---|---|---|")
    for k in kq:
        if k.get("bo_qua"):
            dat = False
            print(f"| {k['mo_ta']} | {k['ma']} | BỎ QUA | lượt gốc hỏng: sửa lượt gốc rồi chạy lại |")
            continue
        if "loi" in k:
            dat = False
            print(f"| {k['mo_ta']} | {k['ma']} | LỖI | {k['loi'].splitlines()[0][:200]} |")
            continue
        if k["ma"] == "goc":
            ok = k["hong"] == 0
        else:
            ok = k["hong"] >= a.nguong
        dat &= ok
        nhan = ("Đạt" if ok else "Không đạt") + (" (bắt buộc)" if k["bat_buoc"] else "")
        print(f"| {k['mo_ta']} | {k['ma']} | {k['hong']} / {k['tong']} | {nhan} |")
    for k in kq:
        if k.get("vi_du"):
            print(f"  {k['ma']}: ví dụ test hỏng: {'; '.join(k['vi_du'])}")
    if truoc != sau:
        dat = False
        doi = sorted(set(truoc.items()) ^ set(sau.items()))
        print(f"\nTHƯ MỤC DỰ ÁN ĐÃ ĐỔI ({len(doi)} tệp): " + ", ".join(sorted({p for p, _ in doi}))[:500])
    else:
        print(f"\nThư mục dự án không đổi: {len(sau)} tệp, mã băm trước = sau.")
    print(f"Ngưỡng mỗi chỗ: ≥ {a.nguong} test hỏng. Thời gian: {time.time() - t0:.0f} giây. "
          f"Kết luận: {'ĐẠT' if dat else 'KHÔNG ĐẠT'}")
    return 0 if dat else 1


if __name__ == "__main__":
    sys.exit(main())

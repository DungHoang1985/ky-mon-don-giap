# -*- coding: utf-8 -*-
"""SD-1 bước 3 (KE_HOACH_LOI_LUAN_SUY_DIEN.md bản 2 mục 3; SD0_KIEM_KE.md mục 6c, 8): lập quy-tac/cuc_tinh_vai.csv — kiểu việc, phía,
cực tính của từng vai chính, cờ việc nhạy cảm, cho mọi việc của ba hệ. Chưa dùng ở lời luận (SD-2 làm mẫu thử, SD-3 ghép).

Claude gán 10/12/2026 bằng cách đọc tên vai, tên lời thường (quy-tac/ten_vai_loi_thuong.csv) và câu sách của mục; không dùng API.
Một tác tử phụ không thấy lập luận soát 100 % (bao-cao/luot-sd/SOAT_CUC_TINH_VAI.md). Bảng sinh lại được từ GAN (test so).

Cột: he (PB / DB / MP) · ma_muc · ten_viec · kieu_viec · phia · vai · ten_vai · cuc_tinh · nhay_cam (1/0) · nguon · ghi_chu.
- kieu_viec: thanh_bai (có thành / không) · doi_khang (hai phía đối lập, kết luận đảo theo phía người dùng) · benh (người bệnh – bệnh
  – thuốc / thầy; cả thai sản) · mo_ta_2_chieu (mô tả có hai đầu: mưa / tạnh, sớm / muộn, điềm lành / dữ) · mo_ta (trả lời mô tả:
  trai / gái, ai, phương nào, bao giờ — không chạy suy diễn).
- phia: "-" khi việc không đổi theo phía (kể cả việc đối kháng mà sách định sẵn phía người hỏi: đánh thành, giữ thành, chủ tướng…);
  việc đối kháng người dùng chọn phía thì mỗi phía một bộ dòng, phia = tên vai người dùng đứng vào (vd 原告 / 被告, 主 / 客).
- cuc_tinh: ta (phía người hỏi hoặc người mình bênh: người bệnh, mẹ con…) · mong_dat (thứ cần đạt: tiền, chức, bài thi — ta khắc
  được là được, trừ Minh Pháp, xem ghi chú MP-tr8) · mong_hop (người / việc cần hòa hợp: quý nhân, đối tác, người thân — sinh / hòa là
  tốt, ta khắc là xấu) · doi (đối phương, bệnh, kẻ trộm, điềm xấu — mạnh là xấu) · muc_tieu (con nợ, kẻ trốn: cần có lực nhưng bị
  ta chế; Không vong = khó tìm / không trả) · trong_tai (quan tòa, người môi giới, người làm chứng: xét nó sinh / khắc bên nào) ·
  thuoc (thuốc, thầy thuốc: mạnh và khắc bệnh là tốt) · phe_ta (người cùng phía nhưng không phải chính người hỏi: người
  thừa hành, lực lượng phá án, tướng phe mình, nhà / tổ tiên, cấp trên cùng chiến tuyến — mạnh và khắc được đối phương là tốt, suy
  diễn xét như thuoc; bước 3–4 B4, anh Dũng chốt 18/12/2026) · trung (chỉ nơi, lúc, dấu hiệu không tốt không xấu).
- nhay_cam: bệnh, thai sản, kiện tụng, tai họa (giặc cướp, chiến sự, mất tích, lánh nạn), tù tội.
- ghi chú MP-tr8: MP-LD tr.pdf 8 nguyên chú 「求人财物文艺之类，虽他克我，我得之速；他人来求我之财物，我克之，须当与人」 — Minh Pháp
  coi "nó khắc ta" ở việc mình cầu của người là được nhanh (ngược Phi Bàn, Dương Bàn); dòng có ghi chú này SD-2 phải xét theo đó.

    python cong_cu/lap_cuc_tinh_vai.py
"""
import csv
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

GOC = Path(__file__).resolve().parents[2]
TEP = GOC / "quy-tac" / "cuc_tinh_vai.csv"
COT = ["he", "ma_muc", "ten_viec", "kieu_viec", "phia", "vai", "ten_vai", "cuc_tinh", "nhay_cam", "nguon", "ghi_chu"]
KIEU = ("thanh_bai", "doi_khang", "benh", "mo_ta_2_chieu", "mo_ta")
CUC = ("ta", "phe_ta", "mong_dat", "mong_hop", "doi", "muc_tieu", "trong_tai", "thuoc", "trung")
MP8 = ("MP-tr8: việc mình cầu của người — nó khắc ta vẫn được, được nhanh (MP-LD tr.pdf 8 「求人财物…虽他克我，我得之速」)")
MP8B = ("MP-tr8: người đến cầu của ta — ta khắc nó thì phải đưa cho người (MP-LD tr.pdf 8 「他人来求我之财物，我克之，须当与人」)")
TRUOC = "việc đối kháng sách định sẵn phía người hỏi (theo tên mục): không chọn phía"

# (kiểu việc, nhạy cảm, gán) — gán: "vai=cực;vai=cực" hoặc {phía: "vai=cực;…"} (việc đối kháng chọn phía); phần tử thứ 4: ghi chú
GAN = {
    "PB": {
        "DT-TJ": ("thanh_bai", 0, "武士=ta;主帅=mong_hop"),
        "DT-ZL": ("mo_ta_2_chieu", 1, "庚=doi;白入荧=trung;荧入白=trung"),
        "DT-SB": ("doi_khang", 1, {"主": "主=ta;客=doi;景惊=trung;日干=ta", "客": "主=doi;客=ta;景惊=trung;日干=doi"}),
        "DT-WV": ("thanh_bai", 0, "门=mong_dat;年命=ta;太岁=mong_hop;值符=mong_hop;月建=mong_hop"),
        "DT-ZR": ("thanh_bai", 0, "开=ta;岁干=mong_hop;月建=mong_hop"),
        "DT-QG": ("thanh_bai", 0, "开=mong_dat;年命=ta"),
        "DT-CR": ("mo_ta", 0, "开=trung"),
        "DT-YG": ("thanh_bai", 0, "贵=mong_hop;日干=ta"),
        "DT-BE": ("benh", 1, "病人=ta;病神=doi", "người bệnh có thể không phải người hỏi: vẫn là phía mình bênh (ta)"),
        "DT-BJ": ("benh", 1, "病神=doi;日干=ta", "日干 = người bệnh"),
        "DT-KC": ("thanh_bai", 0, "主考=mong_hop;副=mong_hop;帘官=mong_hop;朱雀=mong_hop;文章=mong_dat;士子=ta"),
        "DT-XH": ("thanh_bai", 0, "士子=ta;总裁=mong_hop;房师=mong_hop;文章=mong_dat"),
        "DT-YS": ("benh", 1, "产室=trung;产母=ta;小儿=ta;地星=ta", "thai sản: mẹ và con đều là phía mình bênh"),
        "DT-TX": ("mo_ta", 1, "母=ta;胎=ta;产室=trung"),
        "DT-YX": ("thanh_bai", 0, "信=mong_dat"),
        "DT-XS": ("mo_ta_2_chieu", 0, "景=trung;朱=trung"),
        "DT-GK": ("mo_ta", 0, "行人=mong_hop"),
        "DT-SW": ("thanh_bai", 0, "失主=ta;失物=mong_dat"),
        "DT-GO": ("doi_khang", 1, "攻=ta;守=doi;地禽=doi", TRUOC + " (đánh thành: ta là bên tấn công)"),
        "DT-SC": ("doi_khang", 1, "守=ta;攻=doi", TRUOC + " (giữ thành: ta là bên giữ)"),
        "DT-LJ": ("doi_khang", 1, "客=doi;主=ta", TRUOC + " (ta_sach 主)"),
        "DT-ZF": ("mo_ta_2_chieu", 1, "-=trung;天上=doi;地上=ta", "mục không có vai: giặc đến / không đến"),
        "DT-CJ": ("thanh_bai", 0, "休=trong_tai;天子=mong_hop;引见人=ta"),
        "DT-JD": ("thanh_bai", 0, "门=ta;太岁=mong_hop;值符=mong_hop;月干=mong_hop",
                  "NL-9 A (anh Dũng duyệt 12/12/2026): 门 = chức vụ của chính người hỏi, đứng thay ta (CQ tr.pdf 49 「开门受克，文官降调」)"),
        "DT-DJ": ("thanh_bai", 0, "吏部=mong_hop;官星=ta", "官星 = chức quan của chính người được xét"),
        "DT-XR": ("mo_ta", 0, "官星=mong_hop"),
        "DT-GY": ("thanh_bai", 0, "所见=mong_hop;往见=ta;方=trung"),
        "DT-FR": ("thanh_bai", 0, "我=ta;他=mong_hop;方=trung;临干=trung"),
        "DT-RL": ("thanh_bai", 0, "客=mong_hop;主=ta", "ta_sach 主"),
        "DT-QK": ("thanh_bai", 0, "客=mong_hop;主=ta;时干=mong_hop;日干=ta", "ta_sach 主"),
        "DT-RS": ("thanh_bai", 0, "访=ta;传=mong_hop"),
        "DT-FY": ("thanh_bai", 0, "主=mong_hop;客=ta;方=trung", "ta_sach 客"),
        "DT-TC": ("thanh_bai", 0, "求荐=ta;推荐=mong_hop;值符=phe_ta"),
        "DT-MG": ("thanh_bai", 0, "宾=ta;开=mong_hop;官长=mong_hop"),
        "DT-SG": ("thanh_bai", 0, "师=ta;弟=mong_hop"),
        "DT-YY": ("thanh_bai", 0, "官=mong_hop;日干=ta"),
        "DT-CY": ("thanh_bai", 0, "官=mong_dat;人=ta"),
        "DT-TY": ("thanh_bai", 0, "官=mong_hop;日干=ta", "việc muốn rời: 官 sinh ta là 「官有眷恋之情，不准退」 (xấu), khắc ta 准退 — đảo chiều thường; SD-2 xét theo câu sách; soát độc lập SD-1 #6; B5 A (anh Dũng chốt 18/12/2026): 官 = bên kia (mong_hop), giữ ngoại lệ câu riêng — quan sinh ta là không cho thôi"),
        "DT-QY": ("thanh_bai", 0, "方=trung;天乙=trung"),
        "DT-CH": ("thanh_bai", 0, "日干=ta;吉门=trung;人=ta;年命=ta;八门=trung"),
        "DT-SL": ("thanh_bai", 0, "休=ta;景=ta;伤=ta;惊=trung"),
        "DT-CZ": ("thanh_bai", 0, "船主=mong_hop"),
        "DT-YD": ("mo_ta", 0, "四维=trung"),
        "DT-JA": ("thanh_bai", 0, "四维=phe_ta"),
        "DT-WA": ("thanh_bai", 0, "方=mong_hop", "方 = chỗ người đi xa đang ở (người thân)"),
        "DT-XW": ("thanh_bai", 0, "行人=mong_hop"),
        "DT-QM": ("thanh_bai", 0, "体=ta;门=mong_dat;星=mong_dat;用=mong_dat", "sách tự phân: 「用生体吉，体生用则不吉」, 体克用 「不为大吉」 — không có câu ta khắc nó là được; soát độc lập SD-1 #4"),
        "DT-QC": ("thanh_bai", 0, "财神=mong_dat;财方=mong_dat;二宫=mong_dat"),
        "DT-MY": ("thanh_bai", 0, "资本=ta;利息=mong_dat", "资本 = vốn của chính người hỏi; 利息 sinh vốn 「倍利」, khắc vốn 「折本」 (soát độc lập SD-1 #5); B1 A (anh Dũng chốt 18/12/2026): 利息 = thứ cần được (mong_dat), giữ ngoại lệ câu riêng — tiền lãi sinh vốn mới được, không suy «ta khắc nó là được»"),
        "DT-HH": ("thanh_bai", 0, "我=ta;伙=mong_hop;生门=mong_dat"),
        "DT-KD": ("thanh_bai", 0, "开=mong_dat;日干=ta"),
        "DT-JY": ("doi_khang", 0, {"我": "我=ta;他=mong_hop;经纪=trong_tai", "他": "我=mong_hop;他=ta;经纪=trong_tai"}, "我 = bên bán, 他 = bên mua (JY-05 「经纪人向卖主」 khi 经纪 sinh 我); người hỏi có thể là bên mua: chọn phía; soát độc lập SD-1 #3"),
        "DT-MH": ("thanh_bai", 0, "人=ta;货=mong_dat"),
        "DT-TH": ("thanh_bai", 0, "我=ta;值符=ta;甲子戊=ta;脱货=mong_hop;经纪=trong_tai"),
        "DT-TQ": ("thanh_bai", 0, "货主=ta;货物=mong_dat;资本=ta;利息=mong_dat"),
        "DT-JE": ("thanh_bai", 0, "求借=ta;借家=mong_hop;方=trung;临干=trung;物主=mong_hop;往借=ta"),
        "DT-FZ": ("thanh_bai", 0, "放债=ta;天乙=muc_tieu;干仪=muc_tieu"),
        "DT-TZ": ("thanh_bai", 0, "欠债=muc_tieu;讨=phe_ta;值符=ta"),
        "DT-DF": ("thanh_bai", 0, "人=ta;处=mong_hop"),
        "DT-TS": ("thanh_bai", 0, "试官=mong_hop;文章=mong_dat;童生=ta;休=trung", "休 = cửa Hưu chỉ là chỗ xét điềm (DT-TS-07)"),
        "DT-SK": ("thanh_bai", 0, "试官=mong_hop;试子=ta;文章=mong_dat"),
        "DT-DS": ("thanh_bai", 0, "文章=ta;岁干=mong_hop"),
        "DT-WK": ("thanh_bai", 0, "主考=mong_hop;举子=ta;箭=mong_dat;红心=mong_dat;策论=mong_dat;监试=mong_hop;弓=mong_dat;"
                                  "矢=mong_dat;马=mong_dat"),
        "DT-BY": ("mo_ta", 1, "病症=doi"),
        "DT-QI": ("benh", 1, "医=thuoc;病神=doi"),
        "DT-HB": ("mo_ta", 1, "病神=doi"),
        "DT-BN": ("thanh_bai", 1, "杜=ta;日干=ta"),
        "DT-QZ": ("mo_ta_2_chieu", 0, "朱=trung;景=trung;雀门=trung;雀奇=trung"),
        "DT-QN": ("mo_ta_2_chieu", 0, "禽=trung"),
        "DT-HG": ("mo_ta_2_chieu", 1, "蛇=trung"),
        "DT-MM": ("mo_ta_2_chieu", 0, "蛇=trung;蛇门=trung;蛇仪=trung"),
        "DT-CM": ("thanh_bai", 1, "生时=ta", "đứa trẻ là phía mình bênh"),
        "DT-LX": ("thanh_bai", 0, "畜=mong_dat"),
        "DT-ZS": ("thanh_bai", 1, "失主=ta;日干=trung;逃=mong_dat;合星=trung;九地=trung;太阴=trung;九天=trung;元武=trung;螣蛇=trung;朱雀=trung;"
                                  "勾陈=trung"),
        "DT-HD": ("mo_ta", 0, "盗=doi"),
        "DT-BD": ("thanh_bai", 0, "贼=doi;捕=phe_ta;方=trung"),
        "DT-BW": ("thanh_bai", 1, "逃=muc_tieu;捕=phe_ta;网=trung"),
        "DT-NB": ("thanh_bai", 1, "奴=mong_dat;合=doi"),
        "DT-HF": ("mo_ta", 1, "人=mong_dat;日干=ta", "người thân đi lạc (「失去小儿…若失女婢」), như DT-ZB; soát độc lập SD-1 #2"),
        "DT-CS": ("doi_khang", 1, {"原告": "原告=ta;被告=doi", "被告": "原告=doi;被告=ta"}),
        "DT-GS": ("doi_khang", 1, {"原告": "原告=ta;被告=doi;问官=trong_tai;壬=trung;蛇=trung;大格=trung",
                                   "被告": "原告=doi;被告=ta;问官=trong_tai;壬=trung;蛇=trung;大格=trung"},
                  "壬, 蛇, 大格 là điềm xấu chung (giam, rắc rối, đại hung): doi cả hai phía"),
        "DT-DL": ("doi_khang", 1, {"原告": "问官=trong_tai;原告=ta;被告=doi;干证=trong_tai",
                                   "被告": "问官=trong_tai;原告=doi;被告=ta;干证=trong_tai"}),
        "DT-ZT": ("doi_khang", 1, {"原告": "官=trong_tai;原告=ta;被告=doi", "被告": "官=trong_tai;原告=doi;被告=ta"}),
        "DT-BZ": ("doi_khang", 1, {"原告": "庚=trung;原告=ta;被告=doi;干证=trong_tai",
                                   "被告": "庚=trung;原告=doi;被告=ta;干证=trong_tai"}),
        "DT-ZC": ("thanh_bai", 1, "状词=ta;官=mong_hop"),
        "DT-CX": ("thanh_bai", 1, "二门=trung"),
        "DT-QJ": ("thanh_bai", 1, "罪人=ta;日干=ta;天狱=trung;壬=trung;癸=trung", "người bị giam có thể là người thân: phía mình bênh"),
        "DT-WZ": ("mo_ta_2_chieu", 1, "罪人=ta;官=mong_hop"),
        "DT-CT": ("mo_ta_2_chieu", 1, "我=ta;官长=doi;公文=trung;公差=doi;值符=doi;天乙=ta;庚=trung",
                  "NL-1 (anh Dũng duyệt 11/12/2026): 天乙 = can giờ = ta theo chú ① CQ tr.pdf 65; quan là bên đòi ta; "
                  "NL-7 A (anh Dũng duyệt 11/12/2026): 值符 = quan xét hỏi (BTDT §1193 「值符，问官」), ở mục này là bên đòi ta → doi"),
        "DT-PW": ("mo_ta_2_chieu", 0, "公文=mong_dat;值符=mong_hop"),
        "DT-HN": ("thanh_bai", 0, "女=mong_hop;男=mong_hop;媒=trong_tai", "người hỏi có thể là nhà trai hoặc nhà gái: hai bên đều cần hòa hợp"),
        "DT-NC": ("thanh_bai", 0, "妻=mong_hop;妾=mong_hop;夫=ta"),
        "DT-MN": ("thanh_bai", 0, "买主=ta;奴=mong_hop;蓬地=trung"),
        "DT-XP": ("thanh_bai", 0, "差官=mong_hop;天子=mong_hop;室女=ta;命=ta"),
        "DT-XQ": ("thanh_bai", 0, "岁=mong_hop;命=ta;室女=ta;戊=mong_dat"),
        "DT-MF": ("thanh_bai", 0, "买主=ta;宅=mong_dat;地=mong_dat"),
        "DT-FM": ("thanh_bai", 0, "死门=trung;死者=phe_ta;生人=ta"),
        "DT-KW": ("thanh_bai", 0, "开=ta"),
        "DT-HS": ("mo_ta_2_chieu", 1, "休=trung;蓬=trung;壬=trung;蛇=trung", "壬, 蛇 = giao long (hiểm họa)"),
        "DT-WG": ("thanh_bai", 0, "门=ta;星=ta"),
        "DT-YU": ("mo_ta_2_chieu", 0, "禽=trung;柱=trung;壬=trung;心=trung;任=trung;蛇地=trung;朱地=trung;虎狂=trung;龙逃=trung;"
                                      "白入荧=trung;荧入白=trung;冲=trung;辅=trung;蓬=trung"),
        "DT-XE": ("mo_ta_2_chieu", 0, "心=trung;柱=trung"),
        "DT-LY": ("thanh_bai", 0, "景=mong_dat;命=ta"),
        "DT-FQ": ("mo_ta", 0, "-=trung", "mục không có vai: phương được / mất mùa"),
        "DT-YW": ("mo_ta_2_chieu", 0, "壬=trung;蓬=trung;蛇地=trung;朱地=trung;虎狂=trung;龙逃=trung;白入荧=trung;蛇矫=trung;"
                                      "禽=trung;柱=trung;辅=trung;冲=trung;英=trung;芮=trung;任=trung"),
        "DT-JQ": ("mo_ta_2_chieu", 0, "景=trung;朱=trung;英=trung"),
        "DT-GQ": ("mo_ta_2_chieu", 0, "景=trung"),
        "DT-BT": ("thanh_bai", 1, "癸=muc_tieu;时地=ta;时=ta;门=trung"),
        "DT-ZB": ("thanh_bai", 1, "人=mong_dat;勾=doi;勾地=doi;日干=mong_dat", "người đi lạc là người thân (mong_hop), khác kẻ trốn"),
        "DT-ZN": ("thanh_bai", 1, "奴=mong_dat;勾=doi"),
        "DT-ZQ": ("thanh_bai", 1, "人=mong_dat;勾=doi;元=doi;勾地=doi;元地=doi"),
        "DT-ZM": ("thanh_bai", 0, "畜=mong_dat;船=mong_dat;景=trung", "景 = ngày có tin, phương tìm (CQ tr.pdf 73 「看景门所乘之干，为得信之日」; soát độc lập SD-1 #1)"),
        "DT-NY": ("thanh_bai", 0, "死=mong_dat;朱=trung;元地=doi"),
        "DT-SF": ("thanh_bai", 0, "主=ta;物=mong_dat;开门=trong_tai"),
        "DT-HW": ("mo_ta", 0, "盗=doi"),
        "DT-CF": ("mo_ta", 0, "盗=doi"),
        "DT-BH": ("thanh_bai", 0, "贼=doi;贼二=doi;捕=phe_ta;捕二=phe_ta;方=trung;庚格=trung"),
        "DT-YB": ("thanh_bai", 0, "伤=mong_dat;杜=mong_dat;日干=ta"),
        "DT-DM": ("thanh_bai", 0, "冲=mong_dat;日干=ta"),
        "DT-DU": ("thanh_bai", 0, "时=ta;蓬=doi"),
        "DT-SU": ("thanh_bai", 0, "时=ta;蓬英柱=doi"),
        "DT-LQ": ("thanh_bai", 0, "来门=trung;来星=mong_hop;日干=ta;值符=mong_hop;天乙=ta", "ta_sach 主"),
        "DT-QD": ("thanh_bai", 0, "死=mong_dat;日干=ta"),
        "DT-TT": ("mo_ta_2_chieu", 0, "将=trung;使=trung"),
        "DT-XB": ("thanh_bai", 1, "将=ta;使=ta", "将, 使 = diễn biến chiến sự (câu sách tự nói tốt / xấu); B3 A (anh Dũng chốt 18/12/2026): phần của bạn (ta); phép Tám tướng hội môn — tướng + cửa là khóa tra bảng, không suy sinh khắc"),
        "DT-ZJ": ("doi_khang", 1, "将=phe_ta;使=phe_ta", TRUOC + " (chủ tướng: ta là bên chủ)"),
        "DT-KJ": ("doi_khang", 1, "将=doi;使=doi", TRUOC + " (khách tướng); B5 A (anh Dũng chốt 18/12/2026): sách đứng từ góc nhìn chủ tướng xem vận tướng khách nên 将, 使 = bên kia (doi); phép Tám tướng hội môn — tướng + cửa là khóa tra bảng, không suy sinh khắc"),
        "DT-BU": ("thanh_bai", 0, "将=ta;使=ta", "B3 A (anh Dũng chốt 18/12/2026): phần của bạn (ta); phép Tám tướng hội môn — tướng + cửa là khóa tra bảng, không suy sinh khắc"),
        "DT-VB": ("thanh_bai", 1, "本宫=trung;阳将=trung;阴神=trung"),
        "DT-VC": ("doi_khang", 1, {"主": "符=ta;美格=trung", "客": "符=ta;美格=trung"},
                  "vai không đổi theo phía; nhãn câu chủ / khách đổi theo phía người dùng"),
        "DT-VS": ("thanh_bai", 1, "值符=trung;九天=trung;生门=trung"),
        "DT-YQ": ("thanh_bai", 0, "本宫=trung;门=trung;星=trung"),
        "DT-ZK": ("doi_khang", 1, {"主": "-=trung", "客": "-=trung"}, "mục không có vai: sao lợi chủ hay khách"),
    },
    "DB": {
        "DB-JB": ("benh", 1, "病=doi;医=thuoc;本人=ta"),
        "DB-HN": ("thanh_bai", 0, "女=mong_hop;男=mong_hop;媒=trong_tai;第三者女=doi;第三者男=doi;年命=ta"),
        "DB-HT": ("benh", 1, "产室=trung;产母=ta;胎儿=ta;胎门=ta;母=ta;子=ta;时星=ta", "thai sản: mẹ và con đều là phía mình bênh"),
        "DB-KS": ("thanh_bai", 0, "考生=ta;院=mong_hop;主考=mong_hop;副考=mong_hop;文章=mong_dat;试卷=mong_dat;学校=mong_hop"),
        "DB-WS": ("thanh_bai", 0, "考生=ta;主考=mong_hop;监考=mong_hop;弓=mong_dat;箭=mong_dat;马=mong_dat;靶=mong_dat;"
                                  "策论=mong_dat;年命=ta"),
        "DB-FD": ("thanh_bai", 0, "访道=ta;传道=mong_hop"),
        "DB-TW": ("thanh_bai", 0, "武士=ta;武师=mong_hop"),
        "DB-GZ": ("thanh_bai", 0, "本人=ta;职门=mong_dat;文职=mong_dat;武职=mong_dat;上级=mong_hop;上司=mong_hop;同事=mong_hop;"
                                  "下级=mong_hop"),
        "DB-TY": ("thanh_bai", 0, "官长=mong_hop;退役=ta", "việc muốn rời: 官长 sinh ta = 「领导有意留你，不准」, khắc ta = 「则准退」 — đảo chiều thường; soát độc lập SD-1 #7; B5 A (anh Dũng chốt 18/12/2026): 官长 = bên kia (mong_hop), giữ ngoại lệ câu riêng — cấp trên sinh ta là không cho xuất ngũ"),
        "DB-QT": ("thanh_bai", 0, "本人=ta;财=mong_dat;资本=ta;利息=mong_dat;货主=mong_hop;购货=mong_hop;经纪=trong_tai;"
                                  "同行=doi;财星=trung;行情=trung;项目=mong_dat;财方=trung;地盘时干=trung;开门=mong_dat"),
        "DB-JY": ("doi_khang", 0, {"买主": "买主=ta;卖主=mong_hop;经纪=trong_tai", "卖主": "买主=mong_hop;卖主=ta;经纪=trong_tai"},
                  "người hỏi có thể là bên mua hoặc bên bán; bên kia là đối tác (cần thuận), kết luận lợi bên nào đảo theo phía"),
        "DB-TZ": ("thanh_bai", 0, "资本=ta;利息=mong_dat"),
        "DB-MH": ("thanh_bai", 0, "买主=ta;货物=mong_dat"),
        "DB-MM": ("thanh_bai", 0, "卖方=ta;买方=mong_hop;卖主=ta;货物=mong_dat;资本=ta;利息=mong_dat"),
        "DB-FC": ("doi_khang", 0, {"买主": "房屋=mong_dat;地皮=mong_dat;买卖人=ta;本人=ta;时干=mong_dat", "卖主": "房屋=mong_dat;地皮=mong_dat;买卖人=ta;本人=ta;时干=mong_dat"}, "FC-01 「对买主有利」 / FC-02 「对卖主有利」: lợi bên nào theo phía người hỏi (mua / bán); vai không đổi theo phía; soát độc lập SD-1 #10"),
        "DB-KD": ("thanh_bai", 0, "本人=ta;店=mong_dat;店铺=mong_dat;顾客=mong_dat"),
        "DB-HH": ("thanh_bai", 0, "我=ta;伙=mong_hop;利息=mong_dat;地日=ta;天干=mong_hop", "chia lời: HH-05 「我克伙 → 对他不利」 nhãn cát, HH-02 「我生伙 → 对他方有利」 hung — không phải mong_hop; soát độc lập SD-1 #9"),
        "DB-DK": ("thanh_bai", 0, "银行=mong_hop;借贷=ta;方=trung;天盘星 (借贷)=ta;地盘星 (银行)=mong_hop", "DK-01: ta khắc 银行 vẫn 「可以借到」 (soát độc lập SD-1 #8); B5 A (anh Dũng chốt 18/12/2026): 银行 = bên kia (mong_hop), giữ ngoại lệ câu riêng — người vay khắc ngân hàng vẫn vay được"),
        "DB-FK": ("thanh_bai", 0, "放贷=ta;借贷=muc_tieu;利息=mong_dat"),
        "DB-TD": ("thanh_bai", 0, "债主=ta;欠债=muc_tieu;讨债=phe_ta;资本=mong_dat;开门=mong_dat"),
        "DB-CX": ("thanh_bai", 0, "本人=ta;方=trung;时干=trung;年命=ta;道路=mong_dat;车=mong_dat;水路=mong_dat;船=mong_dat;"
                                  "航线=mong_dat;飞机=mong_dat;开门=trung"),
        "DB-XR": ("mo_ta_2_chieu", 0, "时干=trung;庚=trung;行人=mong_hop;行人星=mong_hop"),
        "DB-XS": ("thanh_bai", 1, "用神=mong_dat;年命=mong_dat;日干=mong_dat;时干=mong_dat;年干=mong_dat;月干=mong_dat;六合=trung;"
                                  "值符=trung;值使=trung;杜门=trung;庚=trung", "người đi lạc là người thân (mong_hop)"),
        "DB-SW": ("thanh_bai", 0, "失主=ta;钱物=mong_dat;玄武=doi;天蓬=doi"),
        "DB-XA": ("thanh_bai", 1, "罪犯=muc_tieu;罪人=muc_tieu;伤门=phe_ta;景门=trung;庚辛=trung;逃犯=muc_tieu;杜门=trung;尸=trung;"
                                  "白虎=phe_ta;庚=phe_ta;值使=phe_ta;壬=trung",
                  "góc nhìn bên bị hại / bên phá án (sách lập vai theo hướng phá án; XA-14 「伤门落宫旺相冲克罪犯」 cát → lực lượng phá án = ta, soát độc lập SD-1 #11); người hỏi là nghi phạm thì không dùng suy diễn"),
        "DB-GS": ("doi_khang", 1, {"原告": "原告=ta;被告=doi;法官=trong_tai;证人=trong_tai;诉状=trung;传票=trung;律师=trong_tai;"
                                          "罪人=doi;地盘辛=doi;用神=ta;壬癸=trung",
                                   "被告": "原告=doi;被告=ta;法官=trong_tai;证人=trong_tai;诉状=trung;传票=trung;律师=trong_tai;"
                                          "罪人=ta;地盘辛=ta;用神=ta;壬癸=trung"},
                  "罪人 / 地盘辛 (người phạm tội) đứng cùng phía bị đơn; 壬癸 (lưới giam) là điềm xấu chung"),
        "DB-TJ": ("doi_khang", 0, {"主队": "主队=ta;客队=doi;裁判=trong_tai;器械=trung;金牌天=doi;金牌地=mong_dat;指导=trung",
                                   "客队": "主队=doi;客队=ta;裁判=trong_tai;器械=trung;金牌天=mong_dat;金牌地=doi;指导=trung"}),
        "DB-JS": ("doi_khang", 1, {"主": "主=ta;客=doi;景门=trung;惊门=trung;我方=ta;敌方=doi;日干=ta",
                                   "客": "主=doi;客=ta;景门=trung;惊门=trung;我方=ta;敌方=doi;日干=doi"}),
        "DB-QB": ("mo_ta_2_chieu", 1, "情报=trung"),
        "DB-ZB": ("thanh_bai", 1, "上级=phe_ta;官长=ta;敌人=doi", "官长 = người chỉ huy phía mình (ZB-01 敌人克官长 hung); soát độc lập SD-1 #12"),
        "DB-PQ": ("mo_ta", 1, "官长=trung;年命=phe_ta", "bước 4 (3h): câu chọn người 派遣何人 tách khỏi DB-ZB — trả lời «ai», không lợi hại"),
        "DB-DR": ("mo_ta_2_chieu", 1, "敌=doi"),
        "DB-GC": ("doi_khang", 1, "攻=ta;庚星=mong_dat;守营=doi", TRUOC + " (đánh thành: ta là bên tấn công)"),
        "DB-SC": ("doi_khang", 1, "守=ta;蓬=doi;庚=doi", TRUOC + " (giữ thành: ta là bên giữ)"),
        "DB-TS": ("mo_ta_2_chieu", 0, "英=trung;辅=trung;蓬=trung;柱=trung;心=trung;日干=trung;时干=trung;值符=trung"),
        "DB-HS": ("mo_ta_2_chieu", 1, "天蓬=trung;休门=trung"),
        "DB-DL": ("thanh_bai", 0, "人=ta;住宅=mong_dat;房屋=mong_dat;地皮=mong_dat;新宅=mong_dat;旧宅=mong_dat"),
        "DB-YZ": ("thanh_bai", 0, "墓=trung;死者=phe_ta;生人=ta"),
    },
    "MP": {
        "MP-QC": ("thanh_bai", 0, "生门=mong_dat", MP8 + "; MP-LD tr.pdf 11 「若命宫克生门，生财反是」 → ta khắc 生门 không được (soát độc lập SD-1 #14); B1 A (anh Dũng chốt 18/12/2026): mong_dat, giữ ngoại lệ đảo chiều sinh khắc theo câu sách"),
        "MP-HS": ("mo_ta_2_chieu", 0, "生门=trung"),
        "MP-GM": ("thanh_bai", 0, "开门=mong_dat"),
        "MP-TT": ("doi_khang", 1, {"原告 (主)": "开门=trong_tai;原告 (主)=ta;被告 (客)=doi",
                                   "被告 (客)": "开门=trong_tai;原告 (主)=doi;被告 (客)=ta"}),
        "MP-BN": ("thanh_bai", 0, "伤门=ta;六合=muc_tieu"),
        "MP-TZ": ("thanh_bai", 0, "伤门=ta;天乙 (người nợ)=muc_tieu", MP8),
        "MP-XW": ("thanh_bai", 0, "伤门=mong_hop"),
        "MP-JZ": ("thanh_bai", 0, "值使 (太乙)=mong_dat"),
        "MP-TW": ("thanh_bai", 1, "六合=mong_dat;太阴 (nữ)=mong_dat", "người bỏ đi / đi lạc: cần tìm được (muc_tieu)"),
        "MP-SS": ("thanh_bai", 0, "休门=mong_dat"),
        "MP-HY": ("thanh_bai", 0, "休门=mong_dat;男家 (值符)=mong_hop;女家 (地乙)=mong_hop;媒 (六合)=trong_tai"),
        "MP-BL": ("thanh_bai", 1, "杜门=mong_dat", "MP-LD tr.pdf 11 「以生我为吉，我生为凶，克我为忧，我克为虞」; soát độc lập SD-1 #13; B1 A (anh Dũng chốt 18/12/2026): mong_dat, giữ ngoại lệ đảo chiều sinh khắc theo câu sách"),
        "MP-WS": ("thanh_bai", 0, "景门=mong_dat;朱雀=mong_dat"),
        "MP-BB": ("benh", 1, "天芮=doi;生门=trung;死门=trung", "生门 = sức sống, đường khỏi (như thuốc)"),
        "MP-KS": ("thanh_bai", 1, "惊门=trong_tai", "MP-LD tr.pdf 12 「惊门生我定占先」; soát độc lập SD-1 #17"),
        "MP-AJ": ("thanh_bai", 0, "中五宫=mong_dat"),
        "MP-QZ": ("mo_ta_2_chieu", 0, "朱雀=trung"),
        "MP-QM": ("mo_ta_2_chieu", 0, "天禽=trung"),
        "MP-LT": ("thanh_bai", 0, "白虎=mong_dat;玄武=doi;朱雀=doi"),
        "MP-PF": ("mo_ta", 0, "白虎=trung;天辅=trung"),
        "MP-JY": ("doi_khang", 0, {"卖家 (主, 地乙)": "卖家 (主, 地乙)=ta;买家 (客, 天乙)=mong_hop;中人 (太乙)=trong_tai",
                                   "买家 (客, 天乙)": "卖家 (主, 地乙)=mong_hop;买家 (客, 天乙)=ta;中人 (太乙)=trong_tai"},
                  {"卖家 (主, 地乙)": MP8B, "买家 (客, 天乙)": MP8}),
        "MP-MS": ("thanh_bai", 0, "时干=mong_dat;天乙=mong_dat;太乙=mong_dat;地乙=mong_dat", "MP-LD tr.pdf 9 「我制时干谓之人逆天…安可乎」; soát độc lập SD-1 #15; B1 A (anh Dũng chốt 18/12/2026): mong_dat, giữ ngoại lệ đảo chiều sinh khắc theo câu sách"),
        "MP-BY": ("mo_ta_2_chieu", 0, "天蓬=trung;壬=trung;癸=trung"),
        "MP-WQ": ("mo_ta_2_chieu", 0, "天英=trung;丙=trung;丁=trung"),
        "MP-TH": ("thanh_bai", 0, "天任=mong_dat;太岁=trung"),
        "MP-QT": ("thanh_bai", 0, "玄武=doi"),
        "MP-DF": ("mo_ta_2_chieu", 1, "天盘庚=doi;天盘丙=phe_ta", "MP-LD tr.pdf 13 「丙奇天禽皆为主将，以克制敌宫为宜」; soát độc lập SD-1 #16"),
        "MP-GC": ("thanh_bai", 1, "开门=ta"),
        "MP-ZZ": ("doi_khang", 1, "天禽 (主帅 ta)=ta;丙 (大将 ta)=phe_ta;天蓬 (主帅 địch)=doi;庚 (大将 địch)=doi",
                  "vai đã ghi rõ phía ta / địch"),
        "MP-GY": ("thanh_bai", 0, "太岁=mong_dat;时干=trung;天乙=trung;太乙=trung;地乙=trung"),
        "MP-LR": ("thanh_bai", 0, "phương người kia=mong_hop"),
        "XY-LY": ("mo_ta", 0, "时干=trung"),
        "XY-GS": ("benh", 1, "螣蛇=trung;螣蛇 (thầy cúng)=thuoc;天芮=thuoc;生门=thuoc",
                  "anh Dũng chọn A tách Đằng Xà 16/12/2026 (phiếu bước 4): ma quỷ = câu mô tả (旺動螣蛇破祟魔), thầy cúng như thầy thuốc"),
        "XY-HN": ("mo_ta", 0, "天乙 (đi gần)=mong_hop;六合 (đi xa)=mong_hop;年命 (người đi)=mong_hop"),
        "XY-ZT": ("thanh_bai", 0, "六合=mong_dat;门 (loài vật)=mong_dat"),
    },
}


def _tach(s: str) -> list:
    return [tuple(p.split("=", 1)) for p in s.split(";")]


def viec_cua_he():
    """{he: {ma_muc: (tên việc, [vai…], nguồn)}} đọc từ mã (nguồn duy nhất của vai)."""
    from kmdg.danh_muc import TEN_VIET
    from kmdg.l5_dung_than import MUC as PB
    from kmdg import l5_duong_ban_dung_than as DDB
    from kmdg import l5_minh_phap_dung_than as DMP
    l5 = {r["ma"]: r for r in csv.DictReader(open(GOC / "quy-tac" / "quy_tac_L5.csv", encoding="utf-8"))}
    ra = {"PB": {}, "DB": {}, "MP": {}}
    for k, m in PB.items():
        ra["PB"][k] = (TEN_VIET.get(k, m.ten), list(m.vai) or ["-"], f"CQ tr.pdf {m.trang} [in {m.trang - 15}] 「{m.ten}」")
    for k, m in DDB.MUC.items():
        ra["DB"][k] = (m.ten_viet, list(m.vai) or ["-"], f"TKCM tr.pdf {m.trang} [in {m.trang - 20}] 「{m.ten}」")
    for k, m in DMP.MUC.items():
        r = l5.get(m.nguon, {})
        vai = [v for v, _ in m.dung] + (["年命"] if m.can_menh else [])
        ra["MP"][k] = (m.ten_viet, vai or ["-"], f"{r.get('sach', '?')} {r.get('vi_tri', '?')} ({m.nguon}) 「{m.ten}」")
    return ra


# Tên năm sinh Minh Pháp khác «bạn (năm sinh)» (năm sinh MP không là vai riêng trong lời web nên không ở ten_vai_loi_thuong.csv):
# MP-BB 占病 「占病以病人年命宫」 (MP-LD tr.pdf 11) — Thủy Còi quyết A theo quyền anh Dũng giao 16/12/2026 (lô MP-1)
TEN_MENH_MP = {"MP-BB": "người bệnh (năm sinh)"}


# Vai CHỈ Ở BẢNG VAI (bước 4, phiếu bao-cao/buoc-4; Thủy Còi quyết theo quyền anh Dũng giao 16/12/2026): {(hệ, mục): ((vai, tên lời thường), …)}.
# Nối sau vai của mục khi lập bảng; KHÔNG vào vai của mục ở mã luận, KHÔNG vào ten_vai_loi_thuong.csv; không đổi lời web hiện nay (suy_dien, luat_luan
# có đọc cuc_tinh_vai.csv: tệp luật sau này dùng được các vai này). Cực tính khai trong GAN như vai thường; Tam ất MP-MS là `mong_dat` (đoạn của việc
# cần thuận; gặp Không vong là cách xấu, MP-LD tr.pdf 16–17).
VAI_BANG_VAI = {
    ("DB", "DB-JS"): (("日干", "bên chủ (can ngày)"),),
    ("DB", "DB-YZ"): (("死者", "người đã mất (địa bàn cung cửa Tử)"), ("生人", "người còn sống — con cháu (thiên bàn cung cửa Tử)")),
    ("MP", "MP-MS"): (("天乙", "lúc đầu của việc (Thiên ất)"), ("太乙", "giữa chừng việc (Thái ất)"), ("地乙", "lúc cuối của việc (Địa ất)")),
    ("MP", "MP-GY"): (("时干", "thời cuộc, xem kèm (can giờ)"), ("天乙", "thời cuộc, xem kèm (Thiên ất)"),
                      ("太乙", "thời cuộc, xem kèm (Thái ất)"), ("地乙", "thời cuộc, xem kèm (Địa ất)")),
    ("MP", "XY-HN"): (("年命 (người đi)", "năm sinh người đi"),),
    ("MP", "XY-ZT"): (("门 (loài vật)", "cửa ứng loài vật bị lạc"),),
    # bước 3–4 nhóm A (anh Dũng chốt A1–A7 theo phương án A, 18/12/2026 qua Thủy Còi): chỉ thêm dòng bảng vai, không đổi lời web; vai A2 / A3
    # (月建, 岁干, 生门) lập luật ở nhánh nl-buoc34-loi — đã gộp 19/12/2026: 4 vai đó nay là vai của mục ở mã (xem CHUYEN_SANG_MA).
    ("PB", "DT-ZF"): (("天上", "quân giặc (thiên bàn)"), ("地上", "phe bạn (địa bàn)")),
    ("PB", "DT-QJ"): (("天狱", "ngục trời (Tân địa bàn)"), ("壬", "lao đất (Nhâm)"), ("癸", "lưới đất (Quý)")),
    ("PB", "DT-YU"): (("冲", "thần sấm (sao Thiên Xung)"), ("辅", "thần gió (sao Thiên Phụ)"), ("蓬", "thần nước (sao Thiên Bồng)")),
    ("PB", "DT-YW"): (("禽", "chủ việc mưa (sao Thiên Cầm)"), ("柱", "thần mưa (sao Thiên Trụ)"), ("辅", "thần gió (sao Thiên Phụ)"),
                      ("冲", "thần sấm (sao Thiên Xung)"), ("英", "tia chớp (sao Thiên Anh)"),
                      ("芮", "mưa rào (sao Thiên Nhuế cưỡi long thần)"), ("任", "mưa vùng núi (sao Thiên Nhậm cưỡi long thần)")),
    ("PB", "DT-SF"): (("开门", "cửa quan (cửa Khai)"),),
    ("PB", "DT-BH"): (("庚格", "kỳ hạn bắt trộm (Canh cách)"),),
    ("PB", "DT-DU"): (("蓬", "giặc cướp (sao Thiên Bồng ở cung trước)"),),
    ("PB", "DT-SU"): (("蓬英柱", "kẻ xấu ở quán (sao Bồng, Anh, Trụ)"),),
    ("DB", "DB-DK"): (("天盘星 (借贷)", "người đi vay (sao thiên bàn ở hướng đến)"), ("地盘星 (银行)", "bên cho vay (sao địa bàn ở hướng đến)")),
}
GC_BANG_VAI = "chỉ ở bảng vai (bước 4), máy luận đã có câu / chưa lập luật"
# Vai A2 / A3 bước 3–4 mà nhánh mã nl-buoc34-loi đưa vào vai của mục (luật + tên lời thường). Khi mã đã có vai thì dong() bỏ dòng bảng vai
# (không trùng); người gộp hai nhánh xóa các vai này khỏi VAI_BANG_VAI. Claude chọn A 18/12/2026 (điều phối không trả lời câu hỏi).
# Đã gộp 19/12/2026: 4 vai đã xóa khỏi VAI_BANG_VAI; tập này giữ làm sổ ghi vai đã sang mã (test_nguyen_ly_buoc34, test_nguyen_ly_vai đọc).
CHUYEN_SANG_MA = {("PB", "DT-WV", "月建"), ("PB", "DT-ZR", "岁干"), ("PB", "DT-ZR", "月建"), ("PB", "DT-HH", "生门")}


def dong():
    """Các dòng CSV (thứ tự: hệ, mục theo mã, phía, vai theo thứ tự trong mã)."""
    ten_vai = {}
    for r in csv.DictReader(open(GOC / "quy-tac" / "ten_vai_loi_thuong.csv", encoding="utf-8")):
        ten_vai[(r["ma_muc"], r["vai"])] = r["ten"]
    viec = viec_cua_he()
    ra = []
    for he in ("PB", "DB", "MP"):
        for ma, (ten, vai, nguon) in viec[he].items():
            g = GAN[he][ma]
            kieu, nc, gan = g[0], g[1], g[2]
            gc0 = g[3] if len(g) > 3 else ""
            bo = gan.items() if isinstance(gan, dict) else [("-", gan)]
            for phia, s in bo:
                gc = gc0.get(phia, "") if isinstance(gc0, dict) else gc0
                cuc = dict(_tach(s))
                them = {v: t for v, t in VAI_BANG_VAI.get((he, ma), ()) if v not in vai}   # vai đã sang mã: lấy theo mã
                for v in list(vai) + list(them):
                    if v in them:
                        tv, gcv = them[v], GC_BANG_VAI
                    else:
                        tv = ten_vai.get((ma, v), TEN_MENH_MP.get(ma, "bạn (năm sinh)") if v == "年命" and he == "MP" else ("" if v == "-" else "?"))
                        gcv = gc
                    ra.append({"he": he, "ma_muc": ma, "ten_viec": ten, "kieu_viec": kieu, "phia": phia, "vai": v,
                               "ten_vai": tv, "cuc_tinh": cuc.get(v, "ta" if (he, v) == ("MP", "年命") else "?"), "nhay_cam": str(nc), "nguon": nguon,
                               "ghi_chu": gcv})
    return ra


def noi_dung() -> bytes:
    f = io.StringIO(newline="")
    w = csv.DictWriter(f, COT, lineterminator="\n")
    w.writeheader()
    w.writerows(dong())
    return f.getvalue().encode("utf-8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ds = dong()
    thieu = [(d["he"], d["ma_muc"], d["phia"], d["vai"]) for d in ds if d["cuc_tinh"] not in CUC or d["ten_vai"] == "?"]
    if thieu:
        print("THIẾU / SAI:", thieu)
        return 1
    TEP.write_bytes(noi_dung())
    print(f"{TEP.name}: {len(ds)} dòng")
    return 0


if __name__ == "__main__":
    sys.exit(main())

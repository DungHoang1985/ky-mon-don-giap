# -*- coding: utf-8 -*-
"""L5c quyển 34 (武侯玄机赋下篇) — bảng tra 「推占克应」 (đoán vật: hình, màu, loại vật) theo yếu tố; dòng ngoài phạm vi
年命 (U5), dòng loại chọn ngày, dòng lời bạt. Kỳ Môn Chỉ Quy (CQ) tr.pdf 202–210 [in 187–195], chữ theo ảnh 09/11/2026.

Anh Dũng duyệt 09/11/2026 (ô tích, cả hai theo khuyến nghị):
1. 7 phép 克应 chỉ là **bảng tra theo yếu tố** (can, sao, tướng, can giờ, môn, 阳将阴神, cách → tượng vật), không gắn vào
   cung nào của bàn — như ba bài ca 克应 L4-KU-11…13. Lý do: sách chỉ nói 「恍惚之中用使时」 (tr.pdf 202), lời giải hiểu 时 là
   giờ lập bàn (「或用当正时，或随便撮取一时，布局推占」), không nói xem cung nào. Đo 1.080 bàn: gắn cung Trực Sử thì 阴神 ở đó
   luôn là 值符 (3 dòng cặp tướng không bao giờ áp, 玉女守门 0 bàn); gắn cung can giờ thì 阳将 luôn là 值符.
2. Bài 「择日须知兼所忌…」 tr.pdf 208–209: "Ngoài phạm vi bản 1 (U5)" (lõi là 本命行年 của người).
Phân loại còn lại theo KE_HOACH_L5C_PHI_BAN.md mục 2, 8 (anh Dũng duyệt 08/11/2026).

Nguồn duy nhất cho mã và bảng quy tắc: cong_cu/lap_bang_quy_tac_l5.py đọc BANG_34, DONG_LC_34 để lập dòng L5-KV-…, L5-LC-…
(khóa OCR có liền ở trang, kiem_quy_tac.py kiểm). Không đọc tệp lúc chạy (GHEP_WEB_TRACH_NHAT.md mục 3).

Bản chép ichingtrilogy.com/post/qi-men-zhi-gui-34 (đối chiếu 09/11/2026, hỏi từng chỗ) giữ chữ bản đáy: không có đoạn
「坏兼有锋芒。玄武是水中鱼蛇蛹蛋…多」, ghi 「花青赤瘦」 → khớp hai chú hiệu đính ①② tr.pdf 203 (bổ / sửa theo 《御定奇门宝鉴》,
lớp người hiệu đính).
"""
from dataclasses import dataclass

from .loi import ChuaCoNguon

NGAY_ANH_34 = "09/11/2026"


@dataclass(frozen=True)
class DongTra:
    ma: str          # mã quy tắc L5-KV-…
    phep: str        # khóa phép trong PHEP
    yeu_to: tuple    # yếu tố tra (chữ): can, sao, tướng (chữ đầu, 元 = 玄武), môn, mã L4 của cách; cặp tướng = 1 phần tử 2 chữ
    phu: str         # câu phú (chữ theo ảnh)
    chu: str         # lời giải (chữ theo ảnh)
    khoa: str        # khóa OCR liền ở trang (kiem_quy_tac.py)
    trang: int       # tr.pdf
    ghi_chu: str = ""


# Phép → (tên sách, câu mở lời giải tr.pdf). Thứ tự theo sách.
PHEP = {
    "奇仪": ("三奇六仪推占克应", 202),
    "星": ("九星推占克应", 203),
    "将": ("八将推占克应", 203),
    "时干": ("时干推占克应", 203),
    "门": ("八门推占克应", 203),
    "将神": ("阳将阴神推占克应", 204),
    "格": ("诸格推占克应", 204),
}
TEN_TUONG = {"符": "值符", "蛇": "螣蛇", "阴": "太阴", "合": "六合", "白": "白虎", "元": "玄武", "地": "九地", "天": "九天"}
NHOM_CAN = {"甲乙": "木", "丙丁": "火", "戊己": "土", "庚辛": "金", "壬癸": "水"}
GC_THAY_THE = "bảng tra theo yếu tố, không gắn vào cung nào của bàn (anh Dũng duyệt 09/11/2026)"


def D(ma, phep, yeu_to, phu, chu, khoa, trang, ghi_chu=""):
    return DongTra(ma, phep, tuple(yeu_to), phu, chu, khoa, trang, ghi_chu)


BANG_34 = (
    # ---- Dòng chung: cách lấy giờ (tr.pdf 202) ----
    D("L5-KV-00", "", (), "法在天兮用在人，占物之应莫搜奇。壬先射覆奇克应，恍惚之中用使时",
      "凡有所遇，恍惚之中，或用当正时，或随便撮取一时，布局推占", "或用当正时或随便", 202,
      "ảnh 壬先射覆 (OCR rớt 壬), 恍惚 (OCR 恍您), 轩辕, 云翳雨蒙 (OCR 轩转, 云雨蒙); sách không nói xét cung nào → "
      + GC_THAY_THE),

    # ---- (1) 三奇六仪 tr.pdf 202–203: theo hành của can ----
    D("L5-KV-QN-甲乙", "奇仪", "甲乙", "木直…木蓝…长胜他兮即木体", "甲乙属木，体长色青蓝", "甲乙属木体长色青蓝", 202),
    D("L5-KV-QN-丙丁", "奇仪", "丙丁", "火形尖…火为紫赤…偏斜尖削火形占", "丙丁属火，体偏斜尖削色紫赤",
      "丙丁属火体偏斜尖削色紫赤", 202),
    D("L5-KV-QN-戊己", "奇仪", "戊己", "土方…土黄…形兼方正土为主", "戊己属土，体方正色黄", "戊己属土体方正色黄", 202),
    D("L5-KV-QN-庚辛", "奇仪", "庚辛", "金主圆…金色白…金末砂尘也是圆", "庚辛属金，体圆砂碎色白", "庚辛属金体圆砂碎色白", 202,
      "bản chép ichingtrilogy 「體圓、砂碎色」 (không có 白)"),
    D("L5-KV-QN-壬癸", "奇仪", "壬癸", "水形弯曲…水为玄…多纹多曲皆为水", "壬癸属水，体多纹湾曲色苍黑", "属水体多纹湾曲色", 202,
      "ảnh 壬癸 (OCR 王癸); 「苍黑」 sang tr.pdf 203"),

    # ---- (2) 九星 tr.pdf 203: màu ----
    D("L5-KV-CT-蓬", "星", "蓬", "蓬星为白", "天蓬水星，其色为白", "天蓬水星其色为白", 203),
    D("L5-KV-CT-芮", "星", "芮", "芮星黑", "天芮土星，其色为黑", "天芮土星其色为黑", 203),
    D("L5-KV-CT-冲", "星", "冲", "冲是碧兮", "天冲木星，其色为碧", "天冲木星其色为碧", 203),
    D("L5-KV-CT-辅", "星", "辅", "辅是绿", "天辅木星，其色为绿", "天辅木星其色为绿", 203),
    D("L5-KV-CT-禽", "星", "禽", "中央禽将色为黄", "天禽土星，其色为黄", "天禽土星其色为黄", 203),
    D("L5-KV-CT-心", "星", "心", "心星色白", "天心金星，其色为白", "天心金星其色为白", 203),
    D("L5-KV-CT-柱", "星", "柱", "柱星赤", "天柱金星，其色为赤", "天柱金星其色为赤", 203),
    D("L5-KV-CT-任", "星", "任", "任星白兮亦兼黄", "天任土星，其色为白", "天任土星其色为白", 203,
      "phú 「白兮亦兼黄」, lời giải chỉ 「白」 (bản chép ichingtrilogy cũng vậy): ghi cả hai"),
    D("L5-KV-CT-英", "星", "英", "英星紫兮尤兼赤", "天英火星，其色为紫", "天英火星其色为紫", 203,
      "phú 「紫兮尤兼赤」, lời giải chỉ 「紫」: ghi cả hai"),
    D("L5-KV-CT-00", "星", ("*",), "追体之时有生克，总然消长搜其实",
      "而其物之方圆曲直，亦如奇门之法推之。其物之多少、新旧、全缺、生死，皆以生克衰旺推之", "皆以生克衰旺推之", 203,
      "dòng chung của phép 九星: hình vật theo phép 三奇六仪; nhiều ít, mới cũ, lành sứt, sống chết theo sinh khắc vượng suy "
      "(sách không cho bảng → chỉ ghi lời)"),

    # ---- (3) 八将 tr.pdf 203 ----
    D("L5-KV-BT-符", "将", "符", "值符贵物及钱财，体是青龙木属排", "值符属六甲，为青龙，是贵神，主尊贵之物及银钱财帛",
      "主尊贵之物及银钱财帛", 203),
    D("L5-KV-BT-蛇", "将", "蛇", "螣蛇非丑多形怪，假作空虚异处裁", "螣蛇主丑陋、怪异、空虚、花假之物", "主丑陋怪异空虚花假之物",
      203, "ảnh 螣蛇非丑 (OCR rớt 螣)"),
    D("L5-KV-BT-阴", "将", "阴", "太阴雕作文书事，又兼飞物并羽毛", "太阴主雕琢、刻镂及文书字迹，或羽毛飞动之物",
      "太阴主雕琢刻镂及文书字迹", 203),
    D("L5-KV-BT-合", "将", "合", "六合原来是布帛，果实相连上下交", "六合是布帛、果实、二体交连之物", "六合是布帛果实二体交连之物",
      203),
    D("L5-KV-BT-白", "将", "白", "白虎物烈多伤损，铁石相兼破及危", "白虎是燥烈、损伤之物或铁石之类，其体必有破坏兼有锋芒",
      "白虎是燥烈损伤之物或铁石之类", 203,
      "「坏兼有锋芒」: chú ① tr.pdf 203 bản đáy thiếu, bổ theo 《御定奇门宝鉴》 (lớp người hiệu đính); bản chép ichingtrilogy "
      "thiếu đúng đoạn này"),
    D("L5-KV-BT-元", "将", "元", "玄武通灵不测物，水族胎形字迹随", "玄武是水中鱼蛇蛹蛋、字迹、屈曲、多纹之物", "玄武通灵不测物", 203,
      "lời giải 「玄武是水中鱼蛇蛹蛋、字迹、屈曲、多」: chú ① tr.pdf 203 bản đáy thiếu, bổ theo 《御定奇门宝鉴》; ảnh 蛹 (OCR rớt)"),
    D("L5-KV-BT-地", "将", "地", "九地之司光不佳，深藏旧物及神祇", "九地是故旧神像、糊涂暗昧不明之物", "九地是故旧神像", 203,
      "ảnh 神祇 (OCR rớt 祇); ảnh in 暗味 (nghĩa 暗昧)"),
    D("L5-KV-BT-天", "将", "天", "九天利器及盘旋，更得有声与有足", "九天是刀□、活动、有声、有足、光亮、玲珑之物",
      "活动有声有足光亮玲珑之物", 203,
      "chữ sau 刀 in mờ (bộ 虫 bên trái; OCR 蛎; bản chép ichingtrilogy 「刀衂」): không chốt được, ghi □, không đoán"),

    # ---- (4) 时干 tr.pdf 203: theo hành can giờ ----
    D("L5-KV-TC-甲乙", "时干", "甲乙", "甲乙之气是青龙，木体苍然直瘦同。更有丝麻兼布帛，总然花果属相从",
      "甲乙属木，故其物花卉、直瘦，或丝麻、布帛、花果之类", "甲乙之气是青龙", 203,
      "「卉、直」: chú ② tr.pdf 203 bản đáy 「青赤」, sửa theo 《御定奇门宝鉴》 (bản chép ichingtrilogy 「花青赤瘦」 = bản đáy); "
      "can giờ 甲 tra theo chữ 甲 (Mộc), không đổi thành nghi (tôi tự chọn, như QU-14)"),
    D("L5-KV-TC-丙丁", "时干", "丙丁", "丙丁之物朱雀是，彩体华形状若尖。更有文书兼字迹，羽毛飞舞属相连",
      "丙丁属火，故其物华彩、偏斜、尖角，文字、飞动、羽毛之类", "丙丁之物朱雀是", 203),
    D("L5-KV-TC-戊己", "时干", "戊己", "戊己之属是螣蛇，形若盘旋有口斜。物属土形方且厚，沙与磁器真不谬",
      "戊己属土，故其物盘旋、有口、方厚，瓷器、砖瓦之类", "形若盘旋有口斜", 203, "ảnh 是螣蛇 (OCR rớt 螣)"),
    D("L5-KV-TC-庚辛", "时干", "庚辛", "庚辛白虎属是金，体洁身坚若有声。阳气在时真铁石，阴强必定是金银",
      "庚辛属金，故其物坚实、洁净、有声，在阳宫是铁石，在阴宫是金银", "庚辛白虎属是金", 203,
      "「阳宫 / 阴宫」: sách không định nghĩa (bảng tra không gắn cung) → ghi cả hai vế"),
    D("L5-KV-TC-壬癸", "时干", "壬癸", "壬癸之属玄武是，两体相成形假如。鳞甲水中一切物，更兼水曲及珍珠",
      "壬癸属水，故其物多纹、弯曲，鳞甲、珍珠、水族之物，或其形状皆两体合成一物", "两体相成形假如", 203,
      "ảnh 壬癸 (OCR 王癸)"),

    # ---- (5) 八门 tr.pdf 203–204 ----
    D("L5-KV-BM-休", "门", "休", "休为坎坑象，包裹亦相同", "休门属水，故其物有坑坎缺陷，外有包裹", "休门属水故其物有坑坎缺陷", 203),
    D("L5-KV-BM-生", "门", "生", "生是初成物，身如山体隆", "生门属土，是新成之物，其身高大，如山之有峰峦", "是新成之物其身高大", 203),
    D("L5-KV-BM-伤", "门", "伤", "伤为转动者，其气附青龙", "伤门属木，故其物能震动，有响声", "伤门属木故其物能震动", 203),
    D("L5-KV-BM-杜", "门", "杜", "杜有难通利，乍成无有终", "杜门属木，故其物闭塞不通、尚未成就者", "故其物闭塞不通尚未成就者", 204,
      "lời giải vắt tr.pdf 203–204; bản chép ichingtrilogy phú 「杜有茌通利戶成」 (khác ảnh): theo ảnh"),
    D("L5-KV-BM-景", "门", "景", "景气必奢华，光芒体似霞", "景门属火，其物华彩有光芒，皎洁可爱", "其物华彩有光芒", 204),
    D("L5-KV-BM-死", "门", "死", "死中无活动，体废定无差", "死门属土，其物死而不活，且废缺不全", "其物死而不活", 204),
    D("L5-KV-BM-惊", "门", "惊", "惊气多损伤，有口及歪斜", "惊门属金，其物伤损缺口，歪斜不正", "其物伤损缺口", 204),
    D("L5-KV-BM-开", "门", "开", "开门通利物，刚健动相加", "开门属金，其物圆转通利，刚健能动，是官贵家所存者", "其物圆转通利", 204),

    # ---- (6) 阳将阴神 tr.pdf 204: tướng đơn và cặp 「相合」 ----
    D("L5-KV-AD-合", "将神", "合", "上衣下裳成六合", "六合为上衣下裳相和而成物", "六合为上衣下裳相和而成物", 204),
    D("L5-KV-AD-符", "将神", "符", "丝麻布帛是青龙…值符常为首领物", "青龙即值符，为丝麻、布帛之物…值符是首上之物",
      "青龙即值符为丝麻布帛之物", 204),
    D("L5-KV-AD-白", "将神", "白", "石为白虎金同主…伤是虎", "白虎为金石之物…白虎是伤残之物", "白虎为金石之物", 204),
    D("L5-KV-AD-天", "将神", "天", "九天金主石难同…有声飞舞入九天", "九天为金铁之物…九天是飞扬有声之物", "九天为金铁之物", 204),
    D("L5-KV-AD-元", "将神", "元", "玄武多来下物看…玄武乘之有秽污", "玄武是下体之物…玄武是秽污不洁之物", "玄武是下体之物", 204,
      "ảnh 秽污 (OCR 移污)"),
    D("L5-KV-AD-蛇", "将神", "蛇", "歪异螣蛇", "螣蛇是歪斜怪异之物", "是歪斜怪异之物", 204),
    D("L5-KV-AD-元蛇", "将神", ("元蛇",), "玄武螣蛇俱转变", "玄武螣蛇相合，其物能转移变动者", "相合其物能转移变动者", 204,
      "「相合」: sách không nói là 阳将 với 阴神 cùng cung hay hai tướng nào; bảng tra theo cặp tên (không thứ tự)"),
    D("L5-KV-AD-白天", "将神", ("白天",), "再观利器九天重", "白虎九天相合，为利器刀枪", "白虎九天相合为利器刀枪", 204,
      "「相合」 như dòng L5-KV-AD-元蛇"),
    D("L5-KV-AD-阴合", "将神", ("阴合",), "太阴六合交合物", "太阴、六合是两体相合文彩之物", "六合是两体相合文彩之物", 204,
      "「相合」 như dòng L5-KV-AD-元蛇; 太阴 đơn, 九地: sách không có lời ở phép này"),

    # ---- (7) 诸格 tr.pdf 204: theo cách L4 ----
    D("L5-KV-CC-击刑", "格", ("L4-HC-19",), "击刑之物必无余，定有身伤体不坚", "击刑、刑格主刑破伤损，故其物必主残伤破缺",
      "击刑之物必无余", 204, "OCR xáo dòng (câu 击刑 sau câu 入墓, chen chân trang); ảnh: 击刑 trước"),
    D("L5-KV-CC-刑格", "格", ("L4-HC-13",), "更为刑格占同类，不缺身躯少半边", "击刑、刑格主刑破伤损，故其物必主残伤破缺",
      "不缺身躯少半边", 204),
    D("L5-KV-CC-入墓", "格", ("L4-HC-20", "L4-HC-21"), "入墓之物不遇时，更兼美物不扬之", "奇仪入墓，必非应时之物，暗昧无光彩",
      "必非应时之物", 204,
      "「奇仪入墓」 = 三奇入墓 (L4-HC-20) hoặc 时干入墓 (L4-HC-21; L4 không có bảng mộ của nghi khác) — tôi tự chọn; "
      "ảnh in 暗味 (nghĩa 暗昧)"),
    D("L5-KV-CC-飞宫", "格", ("L4-HC-07",), "天乙飞宫将欲损，动之破败真有准", "天乙飞宫，将损未损，动之方破败", "将损未损动之方破败", 204),
    D("L5-KV-CC-伏宫", "格", ("L4-HC-08",), "伏宫之格埋藏物，此物当藏不当露", "太乙伏宫，其物隐藏不露，无人见者", "伏宫之格埋藏物", 204),
    D("L5-KV-CC-玉女", "格", ("L4-CC-21",), "玉女守门物喜食，隐私和合喜盈溢", "玉女守门，其物从饮宴中来，阴私和合之物", "其物从饮宴中来",
      204),
    D("L5-KV-CC-龙逃", "格", ("L4-HC-01",), "青龙逃走受损伤，本物身形将有失", "龙逃走，其物受伤，身形破缺", "本物身形将有失", 204),
    D("L5-KV-CC-虎狂", "格", ("L4-HC-02",), "白虎猖狂口大开，一般美物忽然衰", "虎猖狂，其物有口而张开，美物忽变为丑恶", "其物有口而张开",
      204, "ảnh 猖狂 (OCR 猬狂)"),
    D("L5-KV-CC-白入荧", "格", ("L4-HC-05",), "白入荧兮因火成", "白入荧，是火中锻炼而成者", "是火中锻炼", 204,
      "白入荧 = 太白火荧 庚加丙 (L4-HC-05), như DT-ZL-08; ảnh 入 (OCR 人)"),
    D("L5-KV-CC-荧入白", "格", ("L4-HC-06",), "荧入白兮因火败", "荧入白，是为火烧毁而败者", "是为火烧毁而败者", 204,
      "荧入白 = 荧入太白 丙加庚 (L4-HC-06); ảnh 入 (OCR 人)"),
    D("L5-KV-CC-丙丁", "格", ("丙丁相合",), "丁合重重何所主，兼之饮食妇人依", "上下丙丁相合，玉女重重，当有酒食欢迎、妇人归依者",
      "上下丙丁相合", 204, "「上下丙丁相合」 = 丙加丁 hoặc 丁加丙 (L4-QU-01); không phải mã cách L4 → khóa tra 「丙丁相合」"),
    D("L5-KV-CC-龙首", "格", ("L4-CC-18",), "青龙回首钱财进", "龙回首，钱财进益", "钱财进益", 204,
      "青龙回首 theo L4-CC-18 (戊加丙); quyển 33 lấy theo 值符 (DT-VC-龙首) — bảng tra theo tên cách"),
    D("L5-KV-CC-鸟穴", "格", ("L4-CC-19",), "飞鸟跌穴文书至", "鸟跌穴，文书到家", "文书到家", 204,
      "飞鸟跌穴 theo L4-CC-19 (丙加戊)"),
    D("L5-KV-CC-00", "格", ("*",), "取其配合各相当，多生多喜多光辉。多死多伤多破败，阴阳变化依此推",
      "总以八门阴神余气休囚旺相推断之。天地两盘，推排无差，自无不验。其奇仪星门多生则多喜有光辉，多死则多伤有破败",
      "多生则多喜有光辉", 204, "dòng chung của phép 诸格; ảnh 一一挨排 (OCR 一排)"),
)

# ---- Dòng ngoài phạm vi / loại / căn cứ (tr.pdf 204–210) ----
U5 = "Ngoài phạm vi bản 1 (U5: vận trình cá nhân, CLAUDE.md quy tắc 7); không lập mã"
LOAI_NGAY = "Loại — phép chọn ngày theo cửu tinh / thần sát năm, không dựa trên bàn Kỳ Môn; không lập mã"
CAN_CU = "Căn cứ lớp tác giả — không phải quy tắc; không lập mã"


@dataclass(frozen=True)
class DongLC:
    ma: str
    ten: str
    noi_dung: str
    trang: str       # "204" hoặc "205–206"
    khoa: str
    trang_thai: str
    ghi_chu: str = ""
    nguon_phu: str = ""


DONG_LC_34 = (
    # (b) 推占年命 tr.pdf 204–209: 12 phép, đều cần năm / giờ sinh của người
    DongLC("L5-LC-01", "年命: lấy can năm sinh làm mệnh", "「人取年干为命，主时之局为定」: lập bàn theo giờ sinh, tìm can chi năm "
           "sinh trong bàn làm 本命, đoán cả đời (穷通寿夭、妻财子禄)", "204", "人取年干为命", U5),
    DongLC("L5-LC-02", "年命: không biết bản mệnh, dùng giờ hiện tại", "「正时推占重时位，符为我兮使为配」: cung Trực Phù thiên bàn = "
           "bản thân, địa bàn dưới = nhà, con cháu; Trực Sử = sự nghiệp, vợ, quan chức, khách lữ…", "204–205",
           "此不知本命而以正时推占其命运也", U5),
    DongLC("L5-LC-03", "年命: lục thân theo can", "「生我之干为父母，我生之干为子孙…」: kỳ nghi sinh / khắc / tỉ hòa can mệnh → "
           "cha mẹ, con, anh em, quan tật, thê tài", "205", "推人年命以局内年干为主", U5),
    DongLC("L5-LC-04", "年命: lục thân gặp 8 môn", "「父母逢休…财帛逢开」: 8 môn × 8 lục thân (cha mẹ, anh em, con, quan lộc, tật "
           "ách, thê thiếp, tài bạch)", "205–206", "休门主休养安和", U5),
    DongLC("L5-LC-05", "年命: 8 tướng gia bản mệnh", "「值符天乙为多吉…九天无情面是假」: tướng ở cung bản mệnh → tính người",
           "206", "值符为贵神加本命非贵即富", U5),
    DongLC("L5-LC-06", "年命: cách cục cung mệnh", "「探取格局命宫占…」: cung bản mệnh có kỳ nghi không khắc, sao không nhập mộ, "
           "阳将阴神 cát, ở 子午卯酉… → cách cao", "206–207", "此以格局推占年命之法", U5),
    DongLC("L5-LC-07", "年命: 8 tướng → tính tình", "「坐命青龙，满面仁风…」: tướng tọa mệnh → tính tình", "207",
           "此又以八将推占人性情之法", U5),
    DongLC("L5-LC-08", "年命: 十干迫制", "「十干克制不堪当…」: can mệnh gia cung khắc (甲乙 ở 乾兑…) → tai họa theo vượng suy",
           "207", "此以十干迫制推占年命之法", U5,
           ghi_chu="câu cuối 「凡门宫奇仪同宫相克犯，皆如此法占之」 vẫn trong phép 年命"),
    DongLC("L5-LC-09", "年命: 8 tướng ở các cung lục thân", "「九宫最喜是天乙…」: tướng ở cung mệnh, cha mẹ, tật ách, tài bạch…",
           "207–208", "八将之中最喜是值符贵神", U5),
    DongLC("L5-LC-10", "年命: cách hợp ở cung lục thân", "「宫中合格有忌宜…」: cách cát / hung ở cung mệnh, tật ách", "208",
           "此以所合格局推占年命之法", U5),
    DongLC("L5-LC-11", "年命: phù sứ phối quẻ", "「值符九星透羲易…」: sao Trực Phù / môn Trực Sử làm quẻ trên, cung làm quẻ dưới, "
           "nạp giáp, 世 = mệnh, 应 = thân, đại hạn, tiểu hạn", "208", "以推占人年命之法",
           U5 + "; cũng là phép dựng quẻ Dịch (như 演卦 quyển 35, kế hoạch L5c mục 2)"),
    DongLC("L5-LC-12", "Chọn ngày theo bản mệnh (《通玄经》)", "「择日须知兼所忌，本命行年宜畏避…」, lời giải 「此系选择吉日法也」: "
           "bản mệnh, hành niên không gặp hình xung phá hại; 符使 được sao cát; 天网 / 地网; 太阳对照", "208–209",
           "此系选择吉日法也", U5, ghi_chu="anh Dũng duyệt 09/11/2026 (ô tích): ngoài phạm vi U5 vì lõi là 本命行年; chữ 「甲辰壬、"
           "申寅癸」 in rối (bản chép ichingtrilogy cũng rối)"),
    # (c) chọn ngày tr.pdf 209
    DongLC("L5-LC-13", "Chọn ngày: tam nguyên cửu tinh", "「阴阳二遁分三元…」: năm, tháng, ngày, giờ chia tam nguyên; đưa sao năm / "
           "tháng vào Trung cung bay 9 cung; 五黄 hung nhất", "209", "年月日时俱分三元", LOAI_NGAY,
           ghi_chu="KHUNG mục Nhật gia: CQ tr.pdf 209 là phép cửu tinh tử bạch chọn ngày, không phải khởi cục (đối chiếu ảnh "
                   "04/11; anh Dũng duyệt 04/11/2026)"),
    DongLC("L5-LC-14", "Chọn ngày: 12 thần theo 太岁", "「随日既能神妙用…」: từ chi năm xếp 太岁, 太阳, 丧门, 太阴, 官符, 死符, "
           "岁破, 龙德, 白虎, 福德, 吊客, 病符 theo 12 cung", "209", "此论择日以十二支方取太岁定吉凶也", LOAI_NGAY),
    # (d) kết phú và lời bạt tr.pdf 209–210
    DongLC("L5-LC-15", "Kết phú và lời bạt 星源氏", "Kết phú 「此赋发尽奇门玄奥…先观符使两宫，是何格局，有无生克，是否刑墓」; lời bạt "
           "「按：此赋上中下三篇…近得抄传古本，较核厘正…星源氏识」: tác giả (星源氏, tức Chu Hạo Văn) hiệu đính bài phú theo bản "
           "chép cổ → lời giải quyển 32–34 thuộc lớp tác giả; các chú ①② 「据《御定奇门宝鉴》补 / 改正」 cuối trang thuộc lớp "
           "người hiệu đính bản in", "209–210", "近得抄传古本较核厘正", CAN_CU,
           ghi_chu="bản chép ichingtrilogy ký 「星源氐識」 (氐); ảnh 「星源氏识」",
           nguon_phu="CQ tr.pdf 209 [in 194] 「先观符使两宫」"),
)


def _khoa_phep(phep: str, yt: str) -> str:
    """Yếu tố → khóa tra trong bảng của phép."""
    if phep in ("奇仪", "时干"):
        if len(yt) == 1 and any(yt in nhom for nhom in NHOM_CAN):
            return yt  # yeu_to của dòng là tuple 2 can, vd ("甲", "乙")
        raise ChuaCoNguon(f"{yt}: phép {PHEP[phep][0]} chỉ có 10 can (CQ tr.pdf {PHEP[phep][1]})")
    if phep == "将神" and len(yt) == 2:  # cặp 「相合」 không thứ tự: đưa về cách viết của bảng
        for d in BANG_34:
            for y in d.yeu_to:
                if d.phep == phep and len(y) == 2 and sorted(y) == sorted(yt):
                    return y
    return yt


def tra_khac_ung(phep: str, yeu_to: str) -> DongTra:
    """Tra một dòng 推占克应 quyển 34. phep: khóa của PHEP; yeu_to: can (奇仪, 时干), chữ sao, chữ tướng (将; 将神 nhận cả
    cặp hai chữ, không thứ tự), chữ môn, mã cách L4 hoặc 「丙丁相合」 (格). Không có trong bảng của sách → ChuaCoNguon."""
    if phep not in PHEP:
        raise ChuaCoNguon(f"phép {phep}: quyển 34 chỉ có 7 phép 推占克应 ({', '.join(PHEP)})")
    if yeu_to == "*":
        raise ChuaCoNguon("dòng chung của phép không tra theo yếu tố: dùng dong_chung()")
    k = _khoa_phep(phep, yeu_to)
    for d in BANG_34:
        if d.phep == phep and k in d.yeu_to:
            return d
    raise ChuaCoNguon(f"{yeu_to}: phép {PHEP[phep][0]} (CQ tr.pdf {PHEP[phep][1]}) không có lời cho yếu tố này")


def dong_chung(phep: str) -> DongTra | None:
    """Dòng chung của phép (九星, 诸格) nếu có."""
    return next((d for d in BANG_34 if d.phep == phep and d.yeu_to == ("*",)), None)

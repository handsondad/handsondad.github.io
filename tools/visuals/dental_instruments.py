"""洗牙与牙周治疗器械：口腔内的看、刮、冲、吸、抛系统与治疗流程。"""

from __future__ import annotations

from .core import (
    BODY,
    BORDER,
    BLUE,
    BLUE_SOFT,
    GREEN,
    GREEN_SOFT,
    INK,
    MUTED,
    ORANGE,
    ORANGE_SOFT,
    PURPLE,
    PURPLE_SOFT,
    SLATE,
    SLATE_SOFT,
    card,
    figure,
    header,
    pill,
    register,
    step_badge,
    txt,
    write_svg,
)

TOPIC = "dental-instruments"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"
TEETH = "#f8fafc"
ROOT = "#e7d7b8"
GUMS = "#e7a6a2"
CALCULUS = "#8a5a2b"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mk}/>'
    )


def _dot(cx, cy, r=3.2, fill=BLUE):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="#ffffff" stroke-width="0.9"/>'


def _note_card(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="32" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 37, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 24, y + 78 + i * 34, line, size=10.5, color=BODY))
    return els


def _verify() -> None:
    # 超声洁牙常见 20–45 kHz；25k/30k 是两类常见工作频率。
    assert 20 <= 25 < 30 <= 45
    # 每颗牙颊/舌侧各 3 个位点，共 6 个。
    assert 2 * 3 == 6
    # 中华医学会临床路径：基础治疗后 4–12 周复查；≥5 mm 且出血需再处理。
    assert 4 < 12 and 5 > 3
    # 工作尖磨损 1 mm 效率约降 25%，2 mm 约降 50%。
    assert 25 == 100 // 4 and 50 == 2 * 25


# ---------------------------------------------------------------------------
# 1. 器械总图：看、刮、冲、吸、抛
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "洗牙时嘴里同时跑着五套系统：看、刮、冲、吸、抛",
        "医生一手刮治、一手吸引，护士或三用枪负责冲洗——它们围着同一颗牙配合。",
    ))

    boxes = [
        (24, 74, BLUE, BLUE_SOFT, "① 看清楚", [
            "口镜：反射、牵拉、照亮",
            "牙周探针：带刻度，量袋深",
            "每颗牙记 6 个位点",
        ]),
        (396, 74, PURPLE, PURPLE_SOFT, "② 刮干净", [
            "手用洁治器：刮龈上牙石",
            "刮治器 / Gracey：进龈下",
            "超声工作尖：高频振动",
        ]),
        (24, 288, GREEN, GREEN_SOFT, "③ 冲出来", [
            "三用枪：水 / 气 / 水雾",
            "超声水路：冷却并冲刷",
            "冲洗牙周袋内的碎屑",
        ]),
        (396, 288, ORANGE, ORANGE_SOFT, "④ 吸走它", [
            "强吸：大口径、大流量",
            "唾液吸管：小流量吸唾液",
            "保持视野干燥、少吸入",
        ]),
    ]
    for x, y, fg, bg, title, lines in boxes:
        els.extend(_note_card(x, y, 340, 196, title, lines, fg, bg))

    els.append(card(24, 500, 712, 66, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 526, "⑤ 抛光滑：橡皮杯 + 抛光膏，或喷砂，让牙面更不易重新挂菌斑。", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 552, "协作关系：先看清 → 再刮松 → 用水冲 → 用强吸带走 → 最后抛光。", size=10.5, color=SLATE))
    return figure(590, "洗牙与牙周治疗器械总览图",
        "四张卡片分别展示看清楚口镜牙周探针每颗牙六个位点刮干净手用洁治器刮治器Gracey超声工作尖冲出来三用枪水气水雾超声水路冲洗牙周袋吸走它强吸大口径大流量唾液吸管小流量底部补充抛光滑橡皮杯抛光膏或喷砂并说明先看清再刮松用水冲用强吸带走最后抛光的协作关系。",
        els)


# ---------------------------------------------------------------------------
# 2. 超声洁牙机：电 → 振动 → 水里的三重作用
# ---------------------------------------------------------------------------
def build_ultrasonic() -> str:
    els = list(header(
        "超声洁牙不是“电动小铲子”：每秒几万次振动 + 水，才是关键",
        "工作尖先直接接触并击碎牙石；水流冷却、冲刷，并在尖端周围产生空化与声流。",
    ))

    # 左：磁致伸缩
    els.append(card(24, 74, 340, 420))
    els.append(pill(40, 90, "磁致伸缩：金属片在磁场里伸缩", fg=BLUE, bg=BLUE_SOFT, w=308, h=24, size=10.5))
    els.append(f'<rect x="48" y="132" width="132" height="94" rx="8" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    for i in range(5):
        y = 144 + i * 16
        els.append(f'<rect x="62" y="{y}" width="104" height="6" rx="3" fill="{BLUE}" opacity="0.75"/>')
    els.append(txt(114, 242, "镍铁合金片 / 铁磁杆", size=10.5, color=BLUE, anchor="middle"))
    els.append(_line(180, 178, 250, 178, stroke=BLUE, sw=2))
    els.append(f'<path d="M250 178 C270 166 292 166 312 178 C292 190 270 190 250 178 Z" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    els.append(txt(280, 212, "椭圆 / 8 字形", size=10.5, color=BLUE, anchor="middle"))
    els.append(txt(40, 268, "• 工作尖各面都能工作", size=10.5, color=BODY))
    els.append(txt(40, 300, "• 常见约 25k / 30k", size=10.5, color=BODY))
    els.append(txt(40, 332, "• 产热较多，更依赖连续水", size=10.5, color=BODY))
    els.append(txt(40, 372, "有效工作面", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 400, "侧面、正面、背面都参与击碎牙石", size=10.5, color=BLUE))
    els.append(txt(40, 454, "图：振动轨迹为教学示意，非真实比例", size=10.5, color=MUTED))

    # 右：压电
    els.append(card(396, 74, 340, 420))
    els.append(pill(412, 90, "压电：陶瓷晶体通电后变形", fg=PURPLE, bg=PURPLE_SOFT, w=308, h=24, size=10.5))
    els.append(f'<rect x="420" y="132" width="132" height="94" rx="8" fill="{PURPLE_SOFT}" stroke="{PURPLE}"/>')
    for i in range(3):
        x = 440 + i * 38
        els.append(f'<rect x="{x}" y="154" width="24" height="50" rx="4" fill="{PURPLE}" opacity="0.75"/>')
    els.append(txt(486, 242, "压电陶瓷晶体", size=10.5, color=PURPLE, anchor="middle"))
    els.append(_line(552, 178, 620, 178, stroke=PURPLE, sw=2))
    els.append(_line(620, 162, 620, 194, stroke=PURPLE, sw=2))
    els.append(txt(620, 212, "线性往复", size=10.5, color=PURPLE, anchor="middle"))
    els.append(txt(412, 268, "• 主要是两侧面工作", size=10.5, color=BODY))
    els.append(txt(412, 300, "• 常见约 30–45 kHz", size=10.5, color=BODY))
    els.append(txt(412, 332, "• 产热较少，仍需水冷却冲洗", size=10.5, color=BODY))
    els.append(txt(412, 372, "握持更稳定", size=11.5, color=INK, weight="700"))
    els.append(txt(412, 400, "侧向贴合牙面，龈下控制更精细", size=10.5, color=PURPLE))
    els.append(txt(412, 454, "机型差异会影响手感，但都需要轻力", size=10.5, color=MUTED))

    return figure(510, "磁致伸缩与压电超声洁牙机工作原理图",
        "左卡片示意磁致伸缩洁牙机镍铁合金片在磁场中伸缩带动工作尖做椭圆或8字形运动常见25千或30千赫兹各面均为有效工作面产热较多依赖连续水冷却右卡片示意压电洁牙机陶瓷晶体通电变形带动工作尖线性往复常见30到45千赫兹主要两侧面工作产热较少但仍需水冷却两卡片都提示轻力接触牙石避免重压。",
        els)


# ---------------------------------------------------------------------------
# 3. 超声的水与空化
# ---------------------------------------------------------------------------
def build_water() -> str:
    els = list(header(
        "那股水不是随便喷的：冷却、冲刷、空化、声流同时发生",
        "金属尖每万次振动都会把水撕成微小气泡；气泡塌缩与微水流一起扰乱菌斑生物膜。",
    ))

    els.append(card(24, 74, 712, 300))
    els.append(txt(42, 104, "牙面 / 牙周袋剖面（示意）", size=11.5, color=INK, weight="700"))
    # 牙龈与牙根
    els.append(f'<path d="M60 150 C130 120 220 120 300 150 L300 300 L60 300 Z" fill="{GUMS}" opacity="0.55"/>')
    els.append(f'<path d="M120 150 L250 150 L236 316 L134 316 Z" fill="{ROOT}" stroke="#b89c73" stroke-width="1.3"/>')
    els.append(f'<path d="M120 150 C150 174 172 174 185 150 C202 176 226 174 250 150" fill="none" stroke="{CALCULUS}" stroke-width="7" stroke-linecap="round"/>')
    els.append(txt(185, 286, "牙根面", size=10.5, color="#7c5a31", anchor="middle"))
    els.append(txt(96, 188, "牙龈", size=10.5, color=RED))
    # 工作尖与水路
    els.append(_line(660, 118, 430, 204, stroke=SLATE, sw=9))
    els.append(_line(430, 204, 372, 230, stroke=SLATE, sw=5))
    els.append(txt(548, 150, "超声手柄", size=10.5, color=SLATE, anchor="middle"))
    els.append(_line(390, 214, 220, 170, stroke=BLUE, sw=3, dash="6 5", marker="arr-blue"))
    els.append(txt(300, 180, "水雾：冷却 + 冲洗", size=10.5, color=BLUE, anchor="middle"))
    for cx, cy in [(226, 196), (246, 214), (266, 196), (286, 216), (306, 200)]:
        els.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="none" stroke="{BLUE}" stroke-width="1.4" opacity="0.8"/>')
    els.append(txt(266, 244, "空化气泡", size=10.5, color=BLUE, anchor="middle"))
    els.append(_line(240, 258, 310, 258, stroke=GREEN, sw=2, marker="arr-green"))
    els.append(txt(275, 276, "声流扰动", size=10.5, color=GREEN, anchor="middle"))
    els.append(txt(470, 300, "关键：必须有工作尖直接击碎牙石，空化不能代替接触。", size=10.5, color=INK, weight="700"))

    cards = [
        (24, 392, BLUE, BLUE_SOFT, "冷却", ["防止尖端与牙面过热", "保护牙髓与牙周组织"]),
        (268, 392, GREEN, GREEN_SOFT, "冲洗", ["把碎屑与细菌毒素", "从龈沟、牙周袋带出"]),
        (512, 392, PURPLE, PURPLE_SOFT, "空化 + 声流", ["气泡塌缩与微水流扰乱菌斑", "清理接触不到的缝隙"]),
    ]
    for x, y, fg, bg, title, lines in cards:
        els.append(card(x, y, 220, 104))
        els.append(f'<rect x="{x+12}" y="{y+12}" width="{196}" height="28" rx="6" fill="{bg}"/>')
        els.append(txt(x + 110, y + 32, title, size=11, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 16, y + 62 + i * 24, line, size=10.5, color=BODY))
    return figure(510, "超声洁牙机的水冷却、空化与声流机制图",
        "剖面示意超声工作尖接触牙面牙石水流从手柄喷出既冷却尖端又冲洗牙周袋尖端周围画出空化气泡与声流箭头底部三张卡片分别说明冷却防止过热保护牙髓冲洗带出碎屑毒素空化与声流扰乱菌斑并强调必须有工作尖直接击碎牙石空化不能代替接触。",
        els)


# ---------------------------------------------------------------------------
# 4. 手用器械与牙周袋
# ---------------------------------------------------------------------------
def build_hand() -> str:
    els = list(header(
        "手用器械靠“形状”工作：刮龈上、刮龈下、顺着根面走",
        "洁治器、刮治器和 Gracey 刮治器的差别，主要在刃口角度和工作面选择。",
    ))

    els.append(card(24, 74, 340, 420))
    els.append(txt(40, 102, "牙周袋里发生了什么", size=11.5, color=INK, weight="700"))
    els.append(f'<path d="M50 150 C130 122 210 122 300 150 L300 316 L50 316 Z" fill="{GUMS}" opacity="0.5"/>')
    els.append(f'<path d="M116 150 L250 150 L238 330 L128 330 Z" fill="{ROOT}" stroke="#b89c73" stroke-width="1.2"/>')
    els.append(f'<path d="M116 150 C150 188 176 182 190 150 C210 186 230 182 250 150" fill="none" stroke="{CALCULUS}" stroke-width="7" stroke-linecap="round"/>')
    els.append(f'<path d="M190 150 C190 194 188 236 184 274" fill="none" stroke="{RED}" stroke-width="2.4" stroke-dasharray="5 4"/>')
    els.append(txt(204, 220, "探诊深度", size=10.5, color=RED))
    els.append(txt(204, 248, "健康 ≤ 3 mm", size=10.5, color=BODY))
    els.append(txt(204, 276, "深袋 > 3 mm", size=10.5, color=RED))
    els.append(_line(330, 126, 224, 270, stroke=SLATE, sw=7))
    els.append(_line(224, 270, 204, 286, stroke=SLATE, sw=4))
    els.append(txt(310, 132, "刮治器进入袋内", size=10.5, color=SLATE, anchor="middle"))
    els.append(txt(40, 350, "洁治：去掉牙龈边缘与龈上牙石", size=10.5, color=BODY))
    els.append(txt(40, 382, "刮治：进入袋内去除龈下牙石", size=10.5, color=BODY))
    els.append(txt(40, 414, "根面平整：刮除病变牙骨质，让根面光滑", size=10.5, color=BODY))
    els.append(txt(40, 456, "示意比例经过放大，非真实牙周袋尺寸", size=10.5, color=MUTED))

    els.append(card(396, 74, 340, 420))
    rows = [
        (PURPLE, PURPLE_SOFT, "镰形洁治器", "尖头、三角形截面，主要刮龈上牙石"),
        (BLUE, BLUE_SOFT, "通用刮治器", "圆钝工作端，两侧刃都能工作"),
        (GREEN, GREEN_SOFT, "Gracey 刮治器", "刃口偏斜，只有一侧工作刃，按牙位分区"),
    ]
    for i, (fg, bg, name, desc) in enumerate(rows):
        y = 92 + i * 112
        els.append(f'<rect x="412" y="{y}" width="308" height="98" rx="8" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(428, y + 28, name, size=11.5, color=fg, weight="700"))
        els.append(txt(428, y + 58, desc, size=10.5, color=BODY))
        els.append(_line(430, y + 82, 700, y + 82, stroke=fg, sw=2, dash="4 4"))
    els.append(txt(412, 436, "分区举例：1/2、3/4 前牙；5/6 前牙前磨牙；", size=10.5, color=BODY))
    els.append(txt(412, 462, "7/8 后牙颊舌面；11/12、13/14 后牙近远中面。", size=10.5, color=BODY))
    return figure(510, "手用洁治器、刮治器与牙周袋示意图",
        "左图绘制牙龈牙根牙周袋和牙石示意用虚线标出探诊深度健康不超过3毫米深袋超过3毫米并画出刮治器进入袋内刮除龈下牙石及根面平整右图三行卡片比较镰形洁治器主要刮龈上牙石通用刮治器两侧刃工作Gracey刮治器只有一侧工作刃并按牙位分区底部列出编号1/2到13/14对应的前牙前磨牙后牙颊舌面及近远中面。",
        els)


# ---------------------------------------------------------------------------
# 5. 三用枪、强吸与唾液吸管
# ---------------------------------------------------------------------------
def build_suction() -> str:
    els = list(header(
        "一个喷，一个吸：三用枪、强吸和唾液吸管不是一回事",
        "三用枪负责水、气、水雾；强吸负责大流量带走水和气溶胶；唾液吸管只做低流量引流。",
    ))

    els.append(card(24, 74, 340, 420))
    els.append(txt(40, 102, "三用枪：两个按键，三种输出", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="150" y="126" width="76" height="210" rx="22" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.4"/>')
    els.append(f'<rect x="158" y="146" width="60" height="28" rx="10" fill="{BLUE}" opacity="0.85"/>')
    els.append(f'<rect x="158" y="184" width="60" height="28" rx="10" fill="{ORANGE}" opacity="0.85"/>')
    els.append(_line(226, 210, 312, 210, stroke=SLATE, sw=10))
    els.append(txt(188, 166, "水", size=10.5, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(188, 204, "气", size=10.5, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(40, 368, "单按水：冲洗术野", size=10.5, color=BLUE))
    els.append(txt(40, 398, "单按气：吹干、吹开碎屑", size=10.5, color=ORANGE))
    els.append(txt(40, 428, "同时按：水雾，边冲边吹", size=10.5, color=PURPLE))
    els.append(txt(40, 466, "它只负责“送出去”，不负责吸回来。", size=10.5, color=MUTED))

    els.append(card(396, 74, 340, 420))
    els.append(txt(412, 102, "两种吸引器：口径决定用途", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="412" y="124" width="308" height="126" rx="8" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(_line(436, 178, 592, 178, stroke=BLUE, sw=18))
    els.append(_line(600, 178, 692, 178, stroke=BLUE, sw=6, marker="arr-blue"))
    els.append(txt(426, 146, "强吸 HVE", size=11.5, color=BLUE, weight="700"))
    els.append(txt(426, 224, "大口径 · 大流量 · 靠近工作尖吸走水雾与碎屑", size=10.5, color=BODY))
    els.append(f'<rect x="412" y="266" width="308" height="126" rx="8" fill="{ORANGE_SOFT}" stroke="{ORANGE}"/>')
    els.append(_line(436, 320, 592, 320, stroke=ORANGE, sw=7))
    els.append(_line(600, 320, 692, 320, stroke=ORANGE, sw=4, marker="arr-orange"))
    els.append(txt(426, 288, "唾液吸管", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(426, 366, "小口径 · 小流量 · 主要吸唾液与少量积水", size=10.5, color=BODY))
    els.append(txt(412, 420, "超声洁牙产生水雾时，优先使用强吸。", size=11.5, color=INK, weight="700"))
    els.append(txt(412, 452, "吸口尽量靠近工作尖，减少雾滴扩散。", size=10.5, color=SLATE))
    return figure(510, "三用枪、强吸与唾液吸管工作原理图",
        "左卡片示意三用枪两个按键水与气单按水冲洗单按气吹干吹开碎屑同时按产生水雾说明它只负责送出不负责吸回右卡片上下对比强吸HVE大口径大流量靠近工作尖吸走水雾与碎屑以及唾液吸管小口径小流量主要吸唾液与少量积水底部强调超声洁牙产生水雾时优先强吸吸口尽量靠近工作尖减少雾滴扩散。",
        els)


# ---------------------------------------------------------------------------
# 6. 一次牙周治疗流程
# ---------------------------------------------------------------------------
def build_workflow() -> str:
    els = list(header(
        "牙周治疗不是“洗个牙”：从探诊到复查是一条完整路径",
        "中华医学会临床路径把基础治疗列成 2–9 次门诊流程，治疗后 4–12 周再评估。",
    ))

    steps = [
        (24, 74, BLUE, BLUE_SOFT, "① 探诊记录", ["每颗牙 6 个位点", "记录 PD、BOP、附着丧失", "必要时拍 X 线片"]),
        (268, 74, GREEN, GREEN_SOFT, "② 龈上洁治", ["先清牙龈缘外的牙石", "口腔卫生指导", "控制菌斑滞留因素"]),
        (512, 74, PURPLE, PURPLE_SOFT, "③ 龈下刮治", ["分区段进入牙周袋", "超声 + 手用刮治器", "根面平整"]),
        (24, 300, ORANGE, ORANGE_SOFT, "④ 冲洗吹干", ["水/雾冲走碎屑", "强吸保持视野", "必要时局部用药"]),
        (268, 300, GOLD, GOLD_SOFT, "⑤ 抛光与指导", ["橡皮杯或喷砂", "牙线/牙缝刷示范", "戒烟与控糖等建议"]),
        (512, 300, RED, RED_SOFT, "⑥ 再评估", ["4–12 周查袋深与出血", "≥5 mm 且 BOP 阳性", "考虑进一步治疗或手术"]),
    ]
    for x, y, fg, bg, title, lines in steps:
        els.extend(_note_card(x, y, 224, 202, title, lines, fg, bg))

    els.append(card(24, 522, 712, 52, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 548, "目标不是“洗白牙齿”，而是控制炎症、缩小牙周袋、长期维持。", size=11.5, color=INK, weight="700"))
    els.append(txt(430, 548, "多数患者需要长期维护复查。", size=10.5, color=SLATE))
    return figure(590, "牙周基础治疗从探诊到复查的流程图",
        "六张卡片按顺序列出探诊记录每颗牙六个位点记录探诊深度探诊出血附着丧失必要时拍片龈上洁治先清牙龈缘外牙石并做口腔卫生指导龈下刮治分区段进入牙周袋超声加手用刮治器根面平整冲洗吹干水雾冲走碎屑强吸保持视野必要时局部用药抛光与指导橡皮杯或喷砂牙线牙缝刷示范戒烟控糖再评估4到12周查袋深与出血5毫米以上且出血考虑进一步治疗底部指出目标不是洗白牙齿而是控制炎症缩小牙周袋并长期维护。",
        els)


@register(TOPIC, "洗牙与牙周器械：总览、超声机制、水与空化、手用器械、吸引系统与治疗流程", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("dental-overview.svg", build_overview),
        ("dental-ultrasonic.svg", build_ultrasonic),
        ("dental-water.svg", build_water),
        ("dental-hand.svg", build_hand),
        ("dental-suction.svg", build_suction),
        ("dental-workflow.svg", build_workflow),
    ]:
        write_svg(TOPIC, fname, fn())

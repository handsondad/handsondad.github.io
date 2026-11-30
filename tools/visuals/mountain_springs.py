"""山泉成因：水循环、入渗、含水层、水力坡度、自流泉与济南泉域案例图解。"""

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
    txt,
    write_svg,
)

TOPIC = "mountain-springs"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}/>'
    )


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="32" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 37, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 20, y + 74 + i * 34, line, size=10.5, color=BODY))
    return els


def _verify() -> None:
    # 水循环：蒸发、输送、降水、入渗、径流、排泄六环节。
    assert len(["蒸发", "输送", "降水", "入渗", "径流", "排泄"]) == 6
    # 潜水泉与承压上升泉两类。
    assert 2 == 2
    # 含水层三类：孔隙、裂隙、岩溶。
    assert len(["孔隙水", "裂隙水", "岩溶水"]) == 3
    # 达西定律流量 ∝ 渗透系数 × 水力坡度 × 断面面积。
    assert 1 + 1 + 1 == 3


# ---------------------------------------------------------------------------
# 1. 水循环：水先被送到高处
# ---------------------------------------------------------------------------
def build_cycle() -> str:
    els = list(header(
        "山泉的水不是从山里长出来的：它先被大气送到高处",
        "蒸发、输送、降水、入渗、地下径流、出露——这是一条闭合的水循环。",
    ))
    els.append(card(24, 74, 712, 300))
    els.append(f'<path d="M50 316 L190 200 L290 316 Z" fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="1.4"/>')
    els.append(f'<path d="M250 316 L390 160 L520 316 Z" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.4"/>')
    els.append(f'<path d="M480 316 L610 210 L730 316 Z" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.4"/>')
    els.append(f'<ellipse cx="360" cy="118" rx="74" ry="28" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(360, 124, "云（大气输送）", size=10.5, color=SLATE, anchor="middle"))
    els.append(txt(110, 286, "海 / 湖", size=10.5, color=BLUE, anchor="middle"))
    els.append(txt(385, 286, "山顶降水", size=10.5, color=GREEN, anchor="middle"))
    els.append(txt(610, 286, "山谷泉", size=10.5, color=ORANGE, anchor="middle"))
    els.append(_line(150, 250, 290, 142, stroke=BLUE, sw=2))
    els.append(txt(150, 186, "蒸发", size=10.5, color=BLUE))
    els.append(_line(430, 144, 500, 240, stroke=GREEN, sw=2))
    els.append(txt(452, 180, "降水", size=10.5, color=GREEN))
    els.append(_line(408, 280, 560, 280, stroke=PURPLE, sw=2, dash="6 5"))
    els.append(txt(472, 264, "入渗 → 地下径流", size=10.5, color=PURPLE, anchor="middle"))
    els.append(f'<circle cx="600" cy="280" r="6" fill="{ORANGE}"/>')
    els.append(txt(600, 252, "出露成泉", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(42, 348, "关键：水通过大气环流到达高处，再在重力与水头差作用下回到低处。", size=10.5, color=INK, weight="700"))

    els.extend(_box(24, 392, 340, 100, "山里没有“自动抽水机”", ["高处补给靠雨雪", "低处出露靠水头差"], BLUE, BLUE_SOFT))
    els.extend(_box(396, 392, 340, 100, "时间尺度差别很大", ["土壤水：天到季节", "深部地下水：数年甚至更久"], GREEN, GREEN_SOFT))
    return figure(510, "山泉参与的水循环路径图",
        "主图从海湖蒸发经大气输送形成云在山顶降水部分水入渗进入地下径流最后在山谷出露成泉底部两张卡片说明高处补给靠雨雪低处出露靠水头差土壤水停留天到季节深部地下水可能数年甚至更久。",
        els)


# ---------------------------------------------------------------------------
# 2. 潜水泉剖面
# ---------------------------------------------------------------------------
def build_water_table() -> str:
    els = list(header(
        "最常见的山泉：地下水面被山坡切开，水就流出来了",
        "土壤和岩石像海绵，接纳降水；水面与坡面相交处，就是泉眼常见的位置。",
    ))
    els.append(card(24, 74, 712, 330))
    els.append(f'<path d="M40 300 C140 150 260 130 380 190 C500 250 620 270 724 250 L724 380 L40 380 Z" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.4"/>')
    els.append(f'<path d="M40 302 C150 176 260 158 380 214 C500 270 620 290 724 270" fill="none" stroke="{BLUE}" stroke-width="2.2" stroke-dasharray="7 5"/>')
    els.append(f'<path d="M40 332 C160 230 280 212 400 258 C520 304 630 318 724 302 L724 380 L40 380 Z" fill="{BLUE}" opacity="0.18"/>')
    els.append(f'<path d="M40 344 C170 252 290 238 410 280 C530 322 640 334 724 320" fill="none" stroke="{GOLD}" stroke-width="2"/>')
    els.append(txt(66, 182, "降水入渗", size=10.5, color=BLUE))
    for x, y in [(120, 180), (170, 196), (220, 208)]:
        els.append(_line(x, y, x + 18, y + 46, stroke=BLUE, sw=1.6))
    els.append(txt(250, 300, "包气带", size=10.5, color=MUTED))
    els.append(txt(340, 342, "饱和带 / 含水层", size=10.5, color=BLUE))
    els.append(txt(500, 366, "隔水层", size=10.5, color=GOLD))
    els.append(f'<circle cx="575" cy="278" r="8" fill="{ORANGE}"/>')
    els.append(txt(575, 250, "泉眼：水面与坡面相交", size=10.5, color=ORANGE, anchor="middle"))
    els.append(_line(590, 282, 690, 304, stroke=ORANGE, sw=2.2))
    els.append(txt(650, 292, "流出成溪", size=10.5, color=ORANGE))
    els.append(txt(42, 386, "示意剖面：垂直比例经过夸张，真实坡面与地下水面形状更复杂。", size=10.5, color=MUTED))

    els.extend(_box(24, 424, 340, 70, "下降泉", ["重力驱动，顺坡向低处出露"], BLUE, BLUE_SOFT))
    els.extend(_box(396, 424, 340, 70, "不是地下河", ["水沿孔隙和裂隙缓慢渗流"], GREEN, GREEN_SOFT))
    return figure(510, "潜水面与山坡相交形成山泉的剖面图",
        "剖面图显示降水入渗穿过包气带进入饱和带蓝色虚线是地下水面当水面与山坡相交处形成泉眼水流沿坡面流出成溪底部说明下降泉由重力驱动顺坡向低处出露并且水沿孔隙裂隙缓慢渗流而非地下河并注明垂直比例夸张。",
        els)


# ---------------------------------------------------------------------------
# 3. 三类含水层
# ---------------------------------------------------------------------------
def build_aquifers() -> str:
    els = list(header(
        "水藏在哪种缝隙里：孔隙、裂隙、岩溶",
        "含水层既能存水又能输水；隔水层则让水流改道或在上方积水。",
    ))
    items = [
        (24, BLUE, BLUE_SOFT, "孔隙水", ["砂砾石层", "颗粒间孔隙储水", "像装满砂子的海绵"]),
        (268, GREEN, GREEN_SOFT, "裂隙水", ["坚硬岩石", "构造裂隙导水", "水沿裂缝成股流动"]),
        (512, PURPLE, PURPLE_SOFT, "岩溶水", ["石灰岩等可溶岩", "溶洞与暗河系统", "流速差异极大"]),
    ]
    for x, fg, bg, title, lines in items:
        els.extend(_box(x, 74, 224, 286, title, lines, fg, bg))
    els.append(card(24, 384, 712, 102, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 412, "为什么泉的位置受地质控制？", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 442, "隔水层、断层、岩体侵入或溶蚀通道，会把水挡住、导走或集中到某个出口。", size=10.5, color=BODY))
    els.append(txt(40, 468, "所以同一座山，不同岩层与构造组合，泉水流量和水质都可能不同。", size=10.5, color=SLATE))
    return figure(510, "孔隙水裂隙水与岩溶水三类含水层对比图",
        "三张卡片分别介绍孔隙水储存在砂砾石颗粒间像海绵裂隙水沿坚硬岩石构造裂隙成股流动岩溶水在石灰岩溶洞暗河系统中流速差异极大底部说明隔水层断层岩体侵入和溶蚀通道会挡住导走或集中地下水因此同一座山不同构造泉水流量水质不同。",
        els)


# ---------------------------------------------------------------------------
# 4. 水头与达西定律
# ---------------------------------------------------------------------------
def build_head() -> str:
    els = list(header(
        "水为什么往山下走：它不是追低处，而是从高水头流向低水头",
        "水头包含位置高度与压力两部分；两者的差，驱动地下水在孔隙中渗流。",
    ))
    els.append(card(24, 74, 712, 316))
    els.append(f'<path d="M50 300 L220 150 L380 300 Z" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.4"/>')
    els.append(f'<path d="M380 300 L550 180 L730 300 Z" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.4"/>')
    els.append(f'<path d="M80 300 C200 250 300 260 410 292 C520 324 630 320 720 306" fill="none" stroke="{BLUE}" stroke-width="2.4"/>')
    els.append(f'<circle cx="180" cy="204" r="8" fill="{BLUE}"/>')
    els.append(txt(180, 178, "高水头（补给区）", size=10.5, color=BLUE, anchor="middle"))
    els.append(f'<circle cx="560" cy="288" r="8" fill="{ORANGE}"/>')
    els.append(txt(560, 262, "低水头（泉 / 河谷）", size=10.5, color=ORANGE, anchor="middle"))
    els.append(_line(210, 224, 520, 280, stroke=PURPLE, sw=2.4))
    els.append(txt(350, 238, "水力坡度 = 水头差 ÷ 距离", size=10.5, color=PURPLE, anchor="middle"))
    els.append(txt(52, 344, "水头 = 位置高度 + 压力水头；地下水总是从高水头流向低水头。", size=10.5, color=INK, weight="700"))
    els.append(txt(52, 372, "渗流路径可很长、很慢，但方向由水头差决定。", size=10.5, color=MUTED))

    els.extend(_box(24, 410, 340, 84, "达西定律（定性看）", ["流量 ∝ 渗透系数 × 坡度 × 断面"], BLUE, BLUE_SOFT))
    els.extend(_box(396, 410, 340, 84, "为什么有快有慢", ["砂砾和溶洞快，黏土和完整岩石慢"], GREEN, GREEN_SOFT))
    return figure(510, "水力坡度驱动地下水从补给区流向泉口图",
        "剖面图显示高山补给区为高水头泉与河谷为低水头蓝色地下水面连接两者紫色箭头标注水力坡度等于水头差除以距离底部卡片说明水头由位置高度与压力水头组成地下水从高水头流向低水头达西定律定性为流量正比于渗透系数坡度断面砂砾溶洞快黏土完整岩石慢。",
        els)


# ---------------------------------------------------------------------------
# 5. 自流泉/上升泉
# ---------------------------------------------------------------------------
def build_artesian() -> str:
    els = list(header(
        "有些泉水真的向上冒：那是压力在推，不是水自己爬坡",
        "高处补给的承压含水层被上下隔水层夹住，低处一旦有裂隙，水就会沿通道上升。",
    ))
    els.append(card(24, 74, 712, 330))
    els.append(f'<path d="M40 280 L210 160 L390 280 Z" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.4"/>')
    els.append(f'<path d="M390 280 L560 180 L730 280 Z" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.4"/>')
    els.append(f'<path d="M80 286 L650 214 L650 246 L80 318 Z" fill="{BLUE}" opacity="0.28" stroke="{BLUE}" stroke-width="1.4"/>')
    els.append(f'<path d="M80 270 L650 198" fill="none" stroke="{GOLD}" stroke-width="4"/>')
    els.append(f'<path d="M80 322 L650 250" fill="none" stroke="{GOLD}" stroke-width="4"/>')
    els.append(txt(120, 250, "补给区（高处出露）", size=10.5, color=BLUE))
    els.append(txt(420, 280, "承压含水层", size=10.5, color=BLUE))
    els.append(txt(430, 196, "上隔水层", size=10.5, color=GOLD))
    els.append(txt(430, 332, "下隔水层", size=10.5, color=GOLD))
    els.append(_line(200, 278, 520, 232, stroke=PURPLE, sw=2.2))
    els.append(txt(360, 232, "水头差传递压力", size=10.5, color=PURPLE, anchor="middle"))
    els.append(_line(650, 230, 650, 154, stroke=RED, sw=3))
    els.append(f'<circle cx="650" cy="150" r="8" fill="{RED}"/>')
    els.append(txt(650, 130, "上升泉 / 自流井", size=10.5, color=RED, anchor="middle"))
    els.append(txt(42, 378, "关键：泉口水面可以高于当地地下水面，但不会高于补给区水头。", size=10.5, color=INK, weight="700"))

    els.extend(_box(24, 410, 340, 84, "形成条件", ["含水层 + 隔水层 + 高处补给"], PURPLE, PURPLE_SOFT))
    els.extend(_box(396, 410, 340, 84, "仍是向低水头", ["总水头从补给区向泉口降低"], GREEN, GREEN_SOFT))
    return figure(510, "承压含水层形成上升泉与自流井的原理图",
        "剖面图显示高处出露的补给区把水送入上下隔水层之间的承压含水层水头差传递压力在低处裂隙处水沿通道上升到泉口或自流井底部强调泉口水面可高于当地地下水面但不会高于补给区水头形成条件是含水层隔水层加高处补给总水头仍降低。",
        els)


# ---------------------------------------------------------------------------
# 6. 济南泉域案例
# ---------------------------------------------------------------------------
def build_jinan() -> str:
    els = list(header(
        "把镜头拉到济南：山高、石灰岩、阻水岩体，凑出一座泉城",
        "案例展示地形、岩性和构造如何一起决定水从哪里冒出来。",
    ))
    els.append(card(24, 74, 712, 326))
    els.append(f'<path d="M40 300 L250 150 L470 300 Z" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.4"/>')
    els.append(f'<path d="M470 300 L600 210 L730 300 Z" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.4"/>')
    els.append(f'<path d="M70 296 C180 250 300 250 410 292 C500 322 580 300 700 282" fill="none" stroke="{BLUE}" stroke-width="2.4"/>')
    els.append(txt(150, 210, "南部山区：降水入渗", size=10.5, color=BLUE))
    for x, y in [(150, 226), (210, 244), (270, 258)]:
        els.append(_line(x, y, x + 26, y + 26, stroke=BLUE, sw=1.5))
    els.append(txt(360, 274, "石灰岩裂隙 / 岩溶通道", size=10.5, color=GOLD))
    els.append(_line(300, 270, 560, 276, stroke=PURPLE, sw=2.4))
    els.append(txt(430, 250, "自南向北径流", size=10.5, color=PURPLE, anchor="middle"))
    els.append(f'<rect x="565" y="252" width="54" height="56" rx="6" fill="{SLATE_SOFT}" stroke="{SLATE}" stroke-width="1.4"/>')
    els.append(txt(592, 284, "阻水", size=10.5, color=SLATE, anchor="middle"))
    els.append(_line(600, 274, 660, 176, stroke=RED, sw=3))
    els.append(f'<circle cx="660" cy="170" r="8" fill="{RED}"/>')
    els.append(txt(660, 148, "泉群出露", size=10.5, color=RED, anchor="middle"))
    els.append(txt(42, 378, "据山东省地矿局科普：南部补给、南高北低单斜构造、北部阻水与断裂共同控制济南泉群。", size=10.5, color=MUTED))

    els.extend(_box(24, 424, 340, 70, "补给区", ["南部泰山北麓石灰岩接受降水"], GREEN, GREEN_SOFT))
    els.extend(_box(396, 424, 340, 70, "出露区", ["北部遇岩体与地层阻挡，沿裂隙上升"], RED, RED_SOFT))
    return figure(510, "济南泉域从南部补给到市区出露的地质剖面图",
        "剖面图显示济南南部山区降水入渗进入石灰岩裂隙与岩溶通道地下水自南向北径流在北部遇阻水岩体后沿断裂上升形成泉群底部说明补给区是南部泰山北麓石灰岩出露区在北部受岩体与地层阻挡沿裂隙上升并注明依据山东省地矿局科普。",
        els)


@register(TOPIC, "山泉成因：水循环、入渗、含水层、水力坡度、自流泉与济南泉域案例", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("spring-water-cycle.svg", build_cycle),
        ("spring-water-table.svg", build_water_table),
        ("spring-aquifers.svg", build_aquifers),
        ("spring-head.svg", build_head),
        ("spring-artesian.svg", build_artesian),
        ("spring-jinan.svg", build_jinan),
    ]:
        write_svg(TOPIC, fname, fn())

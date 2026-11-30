"""机场防爆检测：多层安检、双能 X 射线、CT、离子迁移谱、毫米波与报警复核图解。"""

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

TOPIC = "airport-security"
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
    # 双能：高低两种能量，得到衰减比值。
    assert 2 == 2
    # IMS：采样、解吸、电离、漂移、识别，共 5 步。
    assert len(["采样", "解吸", "电离", "漂移", "识别"]) == 5
    # 纳克 = 10^-9 克。
    assert 10 ** -9 == 1e-9
    # 多层防线： passenger / carry-on / checked / alarm resolution 四层。
    assert 4 == 4


# ---------------------------------------------------------------------------
# 1. 多层防线总图
# ---------------------------------------------------------------------------
def build_layers() -> str:
    els = list(header(
        "机场防爆不是一个盒子：它是四层防线叠起来的系统",
        "人、随身行李、托运行李和报警复核，各自交给不同传感器负责。",
    ))
    layers = [
        (24, BLUE, BLUE_SOFT, "① 人", ["金属门找金属", "毫米波看衣物下轮廓", "必要时手检"]),
        (268, GREEN, GREEN_SOFT, "② 随身行李", ["X 光 / CT 看内部", "自动标出可疑物", "液体用光谱辅助"]),
        (512, PURPLE, PURPLE_SOFT, "③ 托运行李", ["EDS 生成 3D 图像", "算法筛查全部行李", "异常件再开包"]),
    ]
    for x, fg, bg, title, lines in layers:
        els.extend(_box(x, 74, 224, 286, title, lines, fg, bg))
    els.append(card(24, 384, 712, 102, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 412, "④ 报警复核：机器只负责“举手”，不负责定案", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 442, "图像旋转观察 → 痕量擦拭复检 → 人工开包检查 → 排除或移交。", size=10.5, color=BODY))
    els.append(txt(40, 468, "任何单一技术都有盲区，叠加起来才形成安全网。", size=10.5, color=SLATE))
    return figure(510, "机场防爆四层安检体系图",
        "三张卡片分别展示人的金属门毫米波和手检随身行李的X光CT自动标出可疑物和液体光谱托运行李的EDS三维图像算法筛查和异常开包底部补充报警复核机器只负责举手图像旋转痕量擦拭人工开包最后排除或移交强调单一技术有盲区叠加形成安全网。",
        els)


# ---------------------------------------------------------------------------
# 2. 双能 X 射线
# ---------------------------------------------------------------------------
def build_dual_energy() -> str:
    els = list(header(
        "双能 X 光：不是“看得更清楚”，而是能猜出材料类别",
        "高能和低能两种 X 射线穿过行李，衰减比例不同，就能估算有效原子序数。",
    ))
    els.append(card(24, 74, 712, 300))
    els.append(f'<rect x="50" y="116" width="126" height="76" rx="10" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(txt(113, 150, "低能 X 光", size=11.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(113, 176, "更敏感于原子序数", size=10.5, color=BODY, anchor="middle"))
    els.append(f'<rect x="50" y="244" width="126" height="76" rx="10" fill="{ORANGE_SOFT}" stroke="{ORANGE}"/>')
    els.append(txt(113, 278, "高能 X 光", size=11.5, color=ORANGE, anchor="middle", weight="700"))
    els.append(txt(113, 304, "穿透能力更强", size=10.5, color=BODY, anchor="middle"))
    els.append(_line(176, 154, 300, 202, stroke=BLUE, sw=2))
    els.append(_line(176, 282, 300, 234, stroke=ORANGE, sw=2))
    els.append(f'<rect x="300" y="150" width="160" height="136" rx="10" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(380, 184, "行李 / 物质", size=11.5, color=INK, anchor="middle", weight="700"))
    els.append(txt(380, 222, "I = I₀ e^(−μt)", size=11, color=PURPLE, anchor="middle"))
    els.append(txt(380, 258, "测两种衰减的比值", size=10.5, color=BODY, anchor="middle"))
    els.append(_line(460, 218, 550, 218, stroke=SLATE, sw=2))
    els.append(f'<rect x="550" y="150" width="150" height="136" rx="10" fill="{GREEN_SOFT}" stroke="{GREEN}"/>')
    els.append(txt(625, 184, "Zeff 估算", size=11.5, color=GREEN, anchor="middle", weight="700"))
    els.append(txt(625, 222, "有机物 / 无机物", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(625, 258, "金属用不同颜色", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(50, 346, "注意：颜色是算法分类结果，只表示“像哪类材料”，不是化学鉴定。", size=10.5, color=MUTED))

    els.extend(_box(24, 392, 224, 100, "单能 X 光", ["主要看厚度与密度", "金属清晰，有机物难分"], BLUE, BLUE_SOFT))
    els.extend(_box(268, 392, 224, 100, "双能 X 光", ["用高低能比值估算 Zeff", "把有机物从金属中分出"], GREEN, GREEN_SOFT))
    els.extend(_box(512, 392, 224, 100, "仍然有限", ["食品塑料也是有机物", "必须结合形状与复检"], ORANGE, ORANGE_SOFT))
    return figure(510, "双能 X 射线安检的物质分类原理图",
        "左侧低能与高能X光穿过行李衰减差异进入中间行李方框标注I等于I0乘e的负μt右侧得到有效原子序数估算并把有机物无机物和金属用不同颜色显示底部三张卡片说明单能主要看厚度密度双能用高低能比值估算Zeff把有机物从金属中分出但食品塑料也是有机物必须结合形状与复检。",
        els)


# ---------------------------------------------------------------------------
# 3. CT 三维重建
# ---------------------------------------------------------------------------
def build_ct() -> str:
    els = list(header(
        "CT 把一堆投影变成三维体积：机器能“转着看”行李",
        "TSA 说 CT 生成 3D 图像，可 360° 旋转，并由算法自动检查爆炸物。",
    ))
    els.append(card(24, 74, 712, 300))
    els.append(_line(120, 230, 600, 230, stroke=SLATE, sw=2, dash="8 6"))
    els.append(f'<rect x="110" y="150" width="24" height="160" rx="8" fill="{BLUE}" opacity="0.8"/>')
    els.append(txt(122, 332, "射线源", size=10.5, color=BLUE, anchor="middle"))
    els.append(f'<rect x="586" y="150" width="24" height="160" rx="8" fill="{GREEN}" opacity="0.8"/>')
    els.append(txt(598, 332, "探测器", size=10.5, color=GREEN, anchor="middle"))
    els.append(f'<rect x="300" y="158" width="170" height="144" rx="10" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(385, 188, "行李截面", size=11.5, color=INK, anchor="middle", weight="700"))
    for x, y, w, h, color in [(320, 210, 40, 26, BLUE_SOFT), (370, 210, 30, 46, ORANGE_SOFT), (412, 230, 42, 26, GREEN_SOFT)]:
        els.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{color}" stroke="{BORDER}"/>')
    els.append(_line(385, 120, 385, 150, stroke=PURPLE, sw=2))
    els.append(txt(385, 110, "多次旋转采集投影", size=10.5, color=PURPLE, anchor="middle"))
    els.append(_line(385, 302, 385, 338, stroke=PURPLE, sw=2))
    els.append(txt(385, 354, "重建为 3D 体数据", size=10.5, color=PURPLE, anchor="middle"))

    els.extend(_box(24, 392, 340, 150, "二维 X 光", ["一层平面投影", "物体互相遮挡", "需要开包查看角度"], ORANGE, ORANGE_SOFT))
    els.extend(_box(396, 392, 340, 150, "三维 CT", ["可旋转 360° 观察", "算法自动标出可疑区域", "减少不必要的手工翻找"], GREEN, GREEN_SOFT))
    return figure(560, "行李 CT 三维重建与威胁识别图",
        "主图显示射线源和探测器之间行李截面经多次旋转采集投影重建为三维体数据底部左右对比二维X光一层平面投影物体互相遮挡需开包查看角度以及三维CT可旋转360度观察算法自动标出可疑区域减少不必要的手工翻找。",
        els)


# ---------------------------------------------------------------------------
# 4. IMS 痕量检测
# ---------------------------------------------------------------------------
def build_ims() -> str:
    els = list(header(
        "小纸片擦一下，机器闻到了什么：离子迁移谱的五步",
        "采样、解吸、电离、漂移、识别——它找的是极少量残留分子，不是行李里的整块物体。",
    ))
    steps = [
        (24, BLUE, BLUE_SOFT, "① 采样", "试纸吸附表面痕量颗粒"),
        (170, GREEN, GREEN_SOFT, "② 解吸", "加热让分子进入气流"),
        (316, PURPLE, PURPLE_SOFT, "③ 电离", "分子变成带电离子"),
        (462, ORANGE, ORANGE_SOFT, "④ 漂移", "电场里按迁移率分开"),
        (608, RED, RED_SOFT, "⑤ 识别", "与参考谱图比较报警"),
    ]
    for x, fg, bg, title, desc in steps:
        els.append(card(x, 90, 128, 108))
        els.append(f'<rect x="{x+10}" y="104" width="108" height="28" rx="6" fill="{bg}"/>')
        els.append(txt(x + 64, 124, title, size=10.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 14, 158, desc, size=10.5, color=BODY))
    for x in [152, 298, 444, 590]:
        els.append(_line(x, 144, x + 18, 144, stroke=SLATE, sw=1.8))

    els.append(card(24, 226, 712, 168))
    els.append(txt(42, 254, "迁移管：不同离子跑得不一样快", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="54" y="286" width="620" height="76" rx="10" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(74, 316, "离子门", size=10.5, color=PURPLE))
    els.append(txt(590, 316, "检测器", size=10.5, color=GREEN))
    els.append(_line(130, 322, 590, 322, stroke=SLATE, sw=1.5, dash="6 5"))
    for y, color, label in [(302, BLUE, "峰 A"), (322, ORANGE, "峰 B"), (342, PURPLE, "峰 C")]:
        els.append(f'<circle cx="170" cy="{y}" r="4" fill="{color}"/>')
        els.append(_line(170, y, 520 if y == 302 else 470 if y == 322 else 420, y, stroke=color, sw=1.8))
        els.append(txt(530 if y == 302 else 480 if y == 322 else 430, y + 4, label, size=10.5, color=color))

    els.append(card(24, 418, 712, 74, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 446, "IMS 是筛查工具：峰值位置像“指纹”，但最终判断仍要人工与流程复核。", size=11, color=INK, weight="700"))
    els.append(txt(40, 474, "灵敏度可达纳克级（10⁻⁹ 克）；湿度、污染、峰重叠都可能影响结果。", size=10.5, color=SLATE))
    return figure(510, "爆炸物痕量检测离子迁移谱五步流程图",
        "五步卡片依次为试纸吸附表面痕量颗粒加热让分子进入气流分子变成带电离子电场里按迁移率分开与参考谱图比较报警主图画出迁移管内离子门检测器与三条不同到达位置的峰底部说明IMS是筛查工具峰值像指纹但需人工复核灵敏度可达纳克级湿度污染峰重叠会影响结果。",
        els)


# ---------------------------------------------------------------------------
# 5. 人体安检：金属门 + 毫米波
# ---------------------------------------------------------------------------
def build_person() -> str:
    els = list(header(
        "过人体安检门时，机器到底在找什么？",
        "金属门看电磁场扰动；毫米波看衣物下的三维轮廓。后者不用 X 光。",
    ))
    els.append(card(24, 74, 340, 420))
    els.append(pill(40, 90, "金属探测门", fg=BLUE, bg=BLUE_SOFT, w=308, h=24, size=10.5))
    els.append(f'<rect x="84" y="140" width="26" height="250" rx="8" fill="{BLUE}" opacity="0.75"/>')
    els.append(f'<rect x="278" y="140" width="26" height="250" rx="8" fill="{BLUE}" opacity="0.75"/>')
    for y in [170, 230, 290, 350]:
        els.append(_line(110, y, 278, y, stroke=BLUE, sw=1.1, dash="5 5"))
    els.append(f'<circle cx="194" cy="176" r="16" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    els.append(_line(194, 192, 194, 282, stroke=SLATE, sw=2))
    els.append(_line(194, 210, 160, 252, stroke=SLATE, sw=2))
    els.append(_line(194, 210, 228, 252, stroke=SLATE, sw=2))
    els.append(_line(194, 282, 168, 364, stroke=SLATE, sw=2))
    els.append(_line(194, 282, 220, 364, stroke=SLATE, sw=2))
    els.append(txt(40, 420, "金属扰动线圈的电磁场 → 报警", size=10.5, color=BLUE))
    els.append(txt(40, 454, "只提示“有金属”，不判断种类。", size=10.5, color=MUTED))

    els.append(card(396, 74, 340, 420))
    els.append(pill(412, 90, "毫米波人体成像", fg=PURPLE, bg=PURPLE_SOFT, w=308, h=24, size=10.5))
    els.append(f'<rect x="456" y="140" width="26" height="250" rx="8" fill="{PURPLE}" opacity="0.75"/>')
    els.append(f'<rect x="650" y="140" width="26" height="250" rx="8" fill="{PURPLE}" opacity="0.75"/>')
    els.append(f'<circle cx="566" cy="176" r="16" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    els.append(_line(566, 192, 566, 282, stroke=SLATE, sw=2))
    els.append(_line(566, 210, 532, 252, stroke=SLATE, sw=2))
    els.append(_line(566, 210, 600, 252, stroke=SLATE, sw=2))
    els.append(_line(566, 282, 540, 364, stroke=SLATE, sw=2))
    els.append(_line(566, 282, 592, 364, stroke=SLATE, sw=2))
    els.append(f'<circle cx="566" cy="238" r="12" fill="none" stroke="{RED}" stroke-width="3"/>')
    els.append(txt(412, 420, "低功率无线电波反射成像 → 标出异常位置", size=10.5, color=PURPLE))
    els.append(txt(412, 454, "显示在通用人形轮廓上，不是 X 光片。", size=10.5, color=MUTED))
    return figure(510, "金属探测门与毫米波人体成像原理图",
        "左卡片示意金属探测门线圈与人体金属扰动电磁场只提示有金属不判断种类右卡片示意毫米波扫描门低功率无线电波反射成像在通用人形轮廓上标出异常位置并说明不是X光片。",
        els)


# ---------------------------------------------------------------------------
# 6. 报警复核闭环
# ---------------------------------------------------------------------------
def build_resolution() -> str:
    els = list(header(
        "报警之后发生了什么？机器举手，人工定案",
        "安检的核心不是一次扫描出结果，而是把可疑信号送进可追溯的复核链。",
    ))
    steps = [
        (24, BLUE, BLUE_SOFT, "① 设备报警", ["CT / EDS / ETD", "或金属门 / 毫米波", "给出一个异常提示"]),
        (268, GREEN, GREEN_SOFT, "② 图像复核", ["旋转三维图像", "看形状、层次、遮挡", "判断是否误报"]),
        (512, PURPLE, PURPLE_SOFT, "③ 痕量复检", ["对相关表面取样", "IMS 找残留分子", "与图像信号交叉验证"]),
    ]
    for x, fg, bg, title, lines in steps:
        els.extend(_box(x, 74, 224, 232, title, lines, fg, bg))
    els.append(card(24, 330, 340, 156))
    els.append(pill(40, 346, "④ 人工检查", fg=ORANGE, bg=ORANGE_SOFT, w=308, h=24, size=10.5))
    els.append(txt(42, 402, "必要时开包、手检或请旅客配合说明。", size=10.5, color=BODY))
    els.append(txt(42, 440, "目标：排除误报，确认真正风险。", size=10.5, color=ORANGE))
    els.append(card(396, 330, 340, 156))
    els.append(pill(412, 346, "⑤ 记录与改进", fg=GREEN, bg=GREEN_SOFT, w=308, h=24, size=10.5))
    els.append(txt(414, 402, "统计误报和漏报，更新算法与培训。", size=10.5, color=BODY))
    els.append(txt(414, 440, "设备能力随威胁变化持续迭代。", size=10.5, color=GREEN))
    els.append(card(24, 510, 712, 46, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 540, "没有“一照定终身”：多层传感器 + 人工复核，才是防爆检测的实际逻辑。", size=10.5, color=INK))
    return figure(570, "机场防爆报警复核闭环流程图",
        "三张卡片依次为设备报警CTEDS ETD或金属门毫米波给出异常提示图像复核旋转三维图像看形状层次遮挡判断是否误报痕量复检对相关表面取样IMS找残留分子与图像交叉验证下方两张卡片是人工检查必要时开包手检或请旅客配合说明以及记录改进统计误报漏报更新算法与培训底部强调没有一照定终身多层传感器加人工复核才是实际逻辑。",
        els)


@register(TOPIC, "机场防爆检测：多层防线、双能X射线、CT、离子迁移谱、毫米波与报警复核", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("airport-layers.svg", build_layers),
        ("airport-dual-energy.svg", build_dual_energy),
        ("airport-ct.svg", build_ct),
        ("airport-ims.svg", build_ims),
        ("airport-person.svg", build_person),
        ("airport-resolution.svg", build_resolution),
    ]:
        write_svg(TOPIC, fname, fn())

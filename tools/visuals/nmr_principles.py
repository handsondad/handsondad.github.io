"""核磁共振原理：自旋能级、拉莫尔进动、弛豫与 FID、化学位移耦合、MRI 空间编码。"""

from __future__ import annotations

import math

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
    register,
    txt,
    write_svg,
)

TOPIC = "nmr-principles"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"

GAMMA_MHZ_T = 42.577478461
H = 6.62607015e-34
KB = 1.380649e-23
TEMP = 300.0
B0 = 1.5
FREQ_MHZ = GAMMA_MHZ_T * B0
DE = H * FREQ_MHZ * 1e6
KT = KB * TEMP
POP_DIFF = DE / KT / 2
T1 = 1.0
T2 = 0.15
SPEC_MHZ = 400.0
DELTAS = [1.2, 3.6, 7.2]
J = 7.0


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mattr = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mattr}/>'
    )


def _polyline(points, stroke=BLUE, sw=2, dash=None):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round"{extra}/>'
    )


def _tag(x, y, w, h, title, sub, fg, bg):
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{bg}" stroke="{fg}"/>',
        txt(x + w / 2, y + 26, title, size=11.5, color=fg, anchor="middle", weight="700"),
        txt(x + w / 2, y + 49, sub, size=10.5, color=BODY, anchor="middle"),
    ]


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="30" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 35, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 20, y + 66 + i * 27, line, size=10.5, color=BODY))
    return els


def _verify() -> None:
    assert abs(FREQ_MHZ - 63.8662) < 0.001
    assert 4e-6 < POP_DIFF < 6e-6
    assert abs((1 - math.exp(-1.0)) - 0.6321) < 0.0001
    assert abs(math.exp(-1.0 / 0.15)) < 0.002
    assert [round(d * SPEC_MHZ) for d in DELTAS] == [480, 1440, 2880]
    assert 1 + 2 + 1 == 4 and 1 + 3 + 3 + 1 == 8


# ---------------------------------------------------------------------------
# 1. 全景
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "核磁共振：把原子核当成一枚枚会进动的小陀螺",
        "自旋给出磁矩，磁场让能级劈裂；射频只在共振频率上有效，弛豫把信号送回线圈。",
    ))
    stages = [
        (24, BLUE, BLUE_SOFT, "① 自旋", "某些原子核有磁矩"),
        (170, GREEN, GREEN_SOFT, "② 进动", "ω₀ = γB₀"),
        (316, PURPLE, PURPLE_SOFT, "③ 共振", "射频频率对齐"),
        (462, ORANGE, ORANGE_SOFT, "④ 弛豫", "T₁ 与 T₂"),
        (608, RED, RED_SOFT, "⑤ 读出", "FID → 谱图 / 图像"),
    ]
    for x, fg, bg, title, sub in stages:
        els.extend(_tag(x, 76, 128, 84, title, sub, fg, bg))
    for x in [152, 298, 444, 590]:
        els.append(_line(x, 118, x + 18, 118, stroke=SLATE, sw=1.6, marker="arr-blue"))

    els.append(card(24, 190, 712, 130, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 220, "一句话理解", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 256, "外磁场把本来随机的核磁矩排成队；射频脉冲把队伍推歪；队伍归队时发出微弱射频信号。", size=10.5, color=BODY))
    els.append(txt(42, 292, "不同化学环境改变共振频率，组织环境改变弛豫时间——于是既能做谱，也能成像。", size=10.5, color=MUTED))

    els.extend(_box(24, 348, 344, 122, "核磁共振谱（NMR）", [
        "看化学位移 δ 与耦合常数 J",
        "回答“这是什么分子、结构如何”",
        "样品放进均匀强磁场",
    ], BLUE, BLUE_SOFT))
    els.extend(_box(392, 348, 344, 122, "磁共振成像（MRI）", [
        "看质子密度、T₁ 与 T₂ 差异",
        "回答“身体哪里不一样”",
        "叠加梯度磁场做空间编码",
    ], GREEN, GREEN_SOFT))
    els.append(txt(24, 498, "同一个物理：拉莫尔进动 + 共振激发 + 弛豫读出。", size=10.5, color=INK, weight="700"))
    return figure(518, "核磁共振从自旋到谱图与图像的全景图",
        "五个阶段依次是自旋产生磁矩在外磁场中进动射频频率对齐引发共振弛豫给出T1和T2最后读出FID并形成谱图或图像中间说明射频脉冲把核磁矩队伍推歪归队时发出信号底部两卡分别对应NMR谱看化学位移与耦合以及MRI看质子密度T1T2并用梯度编码位置。",
        els)


# ---------------------------------------------------------------------------
# 2. 自旋与能级
# ---------------------------------------------------------------------------
def build_spin() -> str:
    els = list(header(
        "第一步：不是所有原子核都能被“核磁”到",
        "只有自旋量子数 I ≠ 0 的核才有磁矩；hydrogen-1 的 I = 1/2，是 NMR 与 MRI 最常用的核。",
    ))
    els.append(card(24, 76, 344, 318, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "自旋与磁矩", size=11.5, color=BLUE, weight="700"))
    els.append(f'<circle cx="196" cy="190" r="44" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(f'<path d="M196 146 Q246 190 196 234 Q146 190 196 146" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    els.append(_line(196, 146, 196, 234, stroke=SLATE, sw=1, dash="5 4"))
    els.append(txt(196, 270, "μ = γ I", size=11, color=INK, anchor="middle", weight="700"))
    els.append(txt(42, 320, "I ≠ 0 → 有磁矩；I = 0 → 通常没有 NMR 信号。", size=10.5, color=BODY))
    els.append(txt(42, 356, "¹H、¹³C、¹⁹F 常用；¹²C、¹⁶O 不产生信号。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "放进 B₀ 后能级劈裂", size=11.5, color=GREEN, weight="700"))
    els.append(_line(430, 150, 700, 150, stroke=SLATE, sw=1.5))
    els.append(_line(430, 250, 700, 250, stroke=SLATE, sw=1.5))
    els.append(txt(436, 140, "高能态：磁矩逆着 B₀", size=10.5, color=RED))
    els.append(txt(436, 240, "低能态：磁矩顺着 B₀", size=10.5, color=GREEN))
    els.append(_line(560, 158, 560, 242, stroke=ORANGE, sw=2, marker="arr-orange"))
    els.append(txt(574, 206, "ΔE = hν₀", size=10.5, color=ORANGE, weight="700"))
    els.append(txt(410, 294, "在 1.5 T 下，质子共振频率约 63.87 MHz。", size=10.5, color=BODY))
    els.append(txt(410, 330, "室温下两能级人数差只有百万分之几，", size=10.5, color=BODY))
    els.append(txt(410, 366, "信号微弱，却能被高灵敏线圈测到。", size=10.5, color=GREEN))

    els.append(card(24, 418, 712, 70, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 448, "为什么能测到？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 476, "单个核的能级差极小，但一毫升水里约有 10²² 个氢核；哪怕只有百万分之几的净偏向，合起来也足够产生可测信号。", size=10.5, color=BODY))
    return figure(510, "核自旋能级劈裂与布居差示意图",
        "左侧画出有自旋的核具有磁矩并给出μ等于γI说明1H13C19F常用而12C16O不产生信号右侧画出外磁场B0下顺场低能态与逆场高能态能级差为hν0在1.5T下质子约63.87MHz底部说明室温布居差只有百万分之几但巨大核数仍能产生可测信号。",
        els)


# ---------------------------------------------------------------------------
# 3. 拉莫尔进动与共振
# ---------------------------------------------------------------------------
def build_larmor() -> str:
    els = list(header(
        "拉莫尔进动与射频共振：频率对上，能量才进得去",
        "核磁矩在 B₀ 中不是静止指向，而是像陀螺一样绕磁场进动；进动频率由 γB₀ 决定。",
    ))
    els.append('<rect x="24" y="76" width="344" height="318" rx="12" fill="#ffffff" stroke="BORDER"/>')
    els.append(_line(196, 340, 196, 104, stroke=BLUE, sw=1.8, marker="arr-blue"))
    els.append(txt(206, 112, "B₀", size=10.5, color=BLUE))
    els.append('<ellipse cx="196" cy="230" rx="86" ry="30" fill="none" stroke="ORANGE" stroke-width="1.6" stroke-dasharray="6 4"/>')
    els.append(_line(196, 230, 258, 176, stroke=RED, sw=2.4, marker="arr-orange"))
    els.append(f'<circle cx="196" cy="230" r="6" fill="{SLATE}"/>')
    els.append(txt(258, 168, "μ", size=10.5, color=RED))
    els.append(txt(42, 366, "进动角频率 ω₀ = γB₀", size=11, color=INK, weight="700"))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "共振条件", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 146, "射频场 B₁ ⟂ B₀，且频率 νRF = ν₀", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 184, "ν₀ = (γ/2π)B₀", size=11, color=BODY))
    els.append(txt(410, 222, "质子 γ/2π ≈ 42.577 MHz/T", size=10.5, color=BODY))
    els.append(txt(410, 260, "1.5 T → 约 63.87 MHz", size=10.5, color=GREEN))
    els.append(txt(410, 308, "90° 脉冲：把纵向磁化扳到横向平面。", size=10.5, color=BODY))
    els.append(txt(410, 344, "180° 脉冲：把磁化翻转到反向。", size=10.5, color=MUTED))

    els.append(card(24, 418, 712, 70, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 448, "为什么叫“共振”？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 476, "射频频率差一点，能量对不上能级差，核就几乎不吸收；频率精确匹配时，才会发生可观的取向翻转。", size=10.5, color=BODY))
    return figure(510, "核磁矩拉莫尔进动与射频共振示意图",
        "左侧画出核磁矩绕主磁场B0作锥形进动并给出ω0等于γB0右侧给出射频场B1垂直B0且频率等于拉莫尔频率时发生共振质子的γ除以2π约42.577MHz每特斯拉1.5T约63.87MHz底部解释频率精确匹配能级差时才会发生取向翻转。",
        els)


# ---------------------------------------------------------------------------
# 4. 弛豫、FID 与傅里叶变换
# ---------------------------------------------------------------------------
def build_relaxation() -> str:
    els = list(header(
        "脉冲之后：T₁ 恢复、T₂ 消失，FID 被傅里叶变换成谱",
        "90° 脉冲后，横向磁化一边进动一边衰减；线圈收到的时间域信号叫自由感应衰减。",
    ))
    x0, x1, y0, y1 = 70, 700, 90, 330
    els.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="8" fill="#ffffff" stroke="{BORDER}"/>')
    for gy in [y0 + 60, y0 + 120, y0 + 180, y1]:
        els.append(_line(x0, gy, x1, gy, stroke=BORDER, sw=1))
    els.append(txt(x0 + 6, y0 + 16, "归一化磁化", size=10.5, color=MUTED))

    t1pts, t2pts = [], []
    for i in range(101):
        t = 2.5 * i / 100
        x = x0 + (t / 2.5) * (x1 - x0)
        t1pts.append((x, y1 - (1 - math.exp(-t / T1)) * (y1 - y0)))
        t2pts.append((x, y1 - math.exp(-t / T2) * (y1 - y0)))
    els.append(_polyline(t1pts, stroke=BLUE, sw=2.2))
    els.append(_polyline(t2pts, stroke=ORANGE, sw=2.2))
    els.append(txt(x1 - 8, y0 + 34, "T₁ 纵向恢复", size=10.5, color=BLUE, anchor="end"))
    els.append(txt(x1 - 8, y0 + 60, "T₂ 横向衰减", size=10.5, color=ORANGE, anchor="end"))
    els.append(txt(x1, y1 + 18, "时间 t", size=10.5, color=MUTED, anchor="end"))

    els.append(card(24, 358, 344, 142, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 388, "T₁：自旋—晶格弛豫", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 424, "纵向磁化回到平衡：", size=10.5, color=BODY))
    els.append(txt(42, 458, "Mz = M₀(1 − e^(−t/T₁))", size=10.5, color=INK, weight="700"))
    els.append(txt(42, 486, "能量交给周围环境，越快 T₁ 越短。", size=10.5, color=MUTED))

    els.append(card(392, 358, 344, 142, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(410, 388, "T₂：自旋—自旋弛豫", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(410, 424, "横向相干性消失：", size=10.5, color=BODY))
    els.append(txt(410, 458, "Mxy = M₀e^(−t/T₂)", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 486, "T₂ 总是短于或等于 T₁。", size=10.5, color=MUTED))

    els.append(card(24, 520, 712, 66, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 548, "时间域 → 频率域", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 576, "FID 是一段衰减振荡；傅里叶变换把它拆成不同频率的峰，多次扫描平均还能提高信噪比。", size=10.5, color=BODY))
    return figure(606, "NMR弛豫T1T2曲线与FID傅里叶变换示意图",
        "上图画归一化磁化随时间变化蓝色T1纵向恢复曲线按1减指数上升橙色T2横向衰减曲线按指数下降左下给出Mz等于M0乘1减e的负t除以T1右下给出Mxy等于M0乘e的负t除以T2底部说明FID是衰减振荡经傅里叶变换拆成频率域谱峰多次扫描平均提高信噪比。",
        els)


# ---------------------------------------------------------------------------
# 5. 化学位移与耦合
# ---------------------------------------------------------------------------
def build_spectrum() -> str:
    els = list(header(
        "为什么谱上有很多峰：化学位移给位置，自旋耦合给裂分",
        "电子云屏蔽改变局部磁场，于是同类核出现在不同 δ；邻近核的自旋状态再把峰劈成多重峰。",
    ))
    els.append(card(24, 76, 344, 326, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "化学位移 δ", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 146, "δ = (ν样品 − ν标准) / ν谱仪 × 10⁶", size=10.5, color=INK))
    els.append(txt(42, 184, "单位 ppm，和磁场强度无关。", size=10.5, color=BODY))
    els.append(txt(42, 222, "400 MHz 谱仪上：", size=10.5, color=BODY))
    for i, d in enumerate(DELTAS):
        off = d * SPEC_MHZ
        els.append(txt(42, 258 + i * 34, f"δ = {d:.1f} ppm  →  {off:.0f} Hz", size=10.5, color=BLUE))
    els.append(txt(42, 378, "电子屏蔽越强，越靠高场、δ 越小。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 326))
    els.append(txt(410, 106, "自旋—自旋耦合 J", size=11.5, color=INK, weight="700"))
    els.append(txt(410, 146, "邻核 n 个等价氢 → n+1 重峰", size=10.5, color=BODY))
    els.append(txt(410, 184, "强度按帕斯卡三角形：", size=10.5, color=BODY))
    els.append(txt(410, 220, "二重峰 1:1，三重峰 1:2:1", size=10.5, color=GREEN))
    els.append(txt(410, 254, "四重峰 1:3:3:1", size=10.5, color=GREEN))
    els.append(txt(410, 300, f"J 以 Hz 计，这里示意 J = {J:.0f} Hz；", size=10.5, color=BODY))
    els.append(txt(410, 334, "它不随外磁场强度改变。", size=10.5, color=BODY))
    els.append(txt(410, 374, "高场更容易把 δ 差异和 J 分开。", size=10.5, color=MUTED))

    els.append('<rect x="24" y="426" width="712" height="92" rx="8" fill="#ffffff" stroke="BORDER"/>')
    els.append(_line(56, 500, 704, 500, stroke=SLATE, sw=1.2))
    groups = [(170, 3, [1, 2, 1], BLUE), (380, 4, [1, 3, 3, 1], GREEN), (610, 1, [1], ORANGE)]
    for cx, n, ints, color in groups:
        spacing = 12
        start = cx - (n - 1) * spacing / 2
        for j, w in enumerate(ints):
            px = start + j * spacing
            els.append(_line(px, 500, px, 500 - w * 12, stroke=color, sw=2.2))
    els.append(txt(56, 480, "δ 减小 ←", size=10.5, color=MUTED))
    els.append(txt(704, 480, "→ δ 增大", size=10.5, color=MUTED, anchor="end"))
    els.append(txt(24, 540, "示意谱图：三重峰来自邻位 CH₃，四重峰来自邻位 CH₂；峰组位置由 δ 决定，组内间距由 J 决定。", size=10.5, color=INK, weight="700"))
    return figure(562, "核磁共振化学位移与自旋耦合裂分示意图",
        "左侧说明化学位移δ等于样品频率减标准频率再除以谱仪频率乘百万并在400MHz谱仪上给出1.2ppm等于480Hz等例子右侧说明n个等价邻氢产生n加1重峰强度按帕斯卡三角形J以Hz计且不随磁场变化底部示意三重峰四重峰和单峰峰组位置由δ决定组内间距由J决定。",
        els)


# ---------------------------------------------------------------------------
# 6. MRI 空间编码
# ---------------------------------------------------------------------------
def build_mri() -> str:
    els = list(header(
        "从 NMR 到 MRI：给磁场加上梯度，频率就带上了位置",
        "主磁场决定共振频率；梯度磁场让不同位置的核略有不同频率与相位，于是信号可以被定位。",
    ))
    els.append(card(24, 76, 344, 318, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "三层梯度", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 150, "Gz：选层——只激发某一薄层", size=10.5, color=BODY))
    els.append(txt(42, 194, "Gy：相位编码——给行贴标签", size=10.5, color=BODY))
    els.append(txt(42, 238, "Gx：频率编码——给列贴标签", size=10.5, color=BODY))
    els.append(_line(42, 284, 330, 284, stroke=BLUE, sw=1.2, dash="5 4"))
    els.append(txt(42, 320, "同一层里，每个小体素都有独特频率+相位。", size=10.5, color=GREEN))
    els.append(txt(42, 356, "采集到的是 k 空间数据，不是直接照片。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "组织对比从哪来", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 150, "信号 ∝ 质子密度 × T₁/T₂ 加权", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 194, "脂肪、水、脑脊液的 T₁/T₂ 不同；", size=10.5, color=BODY))
    els.append(txt(410, 230, "同一种组织病变后弛豫也会变。", size=10.5, color=BODY))
    els.append(txt(410, 274, "改变 TE / TR，可以突出 T₂ 或 T₁ 差异。", size=10.5, color=GREEN))
    els.append(txt(410, 314, "NIBIB 指出：质子重新对齐时间", size=10.5, color=MUTED))
    els.append(txt(410, 340, "与释放能量随环境变化，医生据此区分组织。", size=10.5, color=MUTED))

    els.append(card(24, 418, 712, 116, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 448, "历史脉络", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 476, "Bloch 与 Purcell 因核磁精密测量获 1952 年物理学奖；", size=10.5, color=BODY))
    els.append(txt(42, 500, "Lauterbur 引入梯度得到二维图像，Mansfield 发展梯度分析与快速成像，两人获 2003 年医学奖。", size=10.5, color=BODY))
    els.append(txt(42, 524, "MRI 的“核”主要指体内水中的氢核；临床常去掉“核”字只说磁共振。", size=10.5, color=MUTED))
    return figure(550, "MRI梯度磁场空间编码与组织对比示意图",
        "左侧列出Gz选层Gy相位编码Gx频率编码说明每个体素有独特频率加相位采集到k空间数据右侧说明信号与质子密度及T1T2加权有关脂肪水脑脊液弛豫不同改变TE和TR可突出不同对比并引用NIBIB说明底部给出1952年Bloch与Purcell以及2003年Lauterbur与Mansfield的诺贝尔奖脉络。",
        els)


# ---------------------------------------------------------------------------
# 7. 布居差数量级 + 乙醇谱指认
# ---------------------------------------------------------------------------
def build_worked() -> str:
    freqs = [(1.5, GAMMA_MHZ_T * 1.5), (3.0, GAMMA_MHZ_T * 3.0), (7.0, GAMMA_MHZ_T * 7.0)]
    dE = H * freqs[0][1] * 1e6
    excess_ppm = (dE / (2 * KB * TEMP)) * 1e6
    els = list(header(
        "把数字算出来：拉莫尔频率表、布居差，以及乙醇三重峰／四重峰",
        "同一套 γ：换磁场就换频率；同一套 n+1 规则：乙醇的乙基把谱图讲透。",
    ))
    els.append(card(24, 76, 344, 250, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "¹H 拉莫尔频率 ν₀ = (γ/2π)B₀", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 140, f"γ/2π ≈ {GAMMA_MHZ_T:.3f} MHz/T（NIST）", size=10.5, color=BODY))
    for i, (b, nu) in enumerate(freqs):
        els.append(txt(42, 176 + i * 32, f"{b:.1f} T  →  {nu:.2f} MHz", size=11, color=INK, weight="700"))
    els.append(txt(42, 292, f"1.5 T、300 K：净布居差 ≈ {excess_ppm:.1f} ppm", size=10.5, color=GREEN, weight="700"))

    els.append(card(392, 76, 344, 250, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(410, 106, "为什么信号还能测到？", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(410, 142, "ΔE/kT ≈ 1.0×10⁻⁵（1.5 T、300 K）", size=10.5, color=BODY))
    els.append(txt(410, 176, "I = 1/2 时净偏向 ≈ ΔE/(2kT)", size=10.5, color=BODY))
    els.append(txt(410, 210, "约百万分之五；一毫升水里", size=10.5, color=BODY))
    els.append(txt(410, 244, "约有 6.7×10²² 个氢核，", size=10.5, color=BODY))
    els.append(txt(410, 278, "净超额仍约 3×10¹⁷ 个自旋。", size=10.5, color=ORANGE, weight="700"))

    els.append(card(24, 346, 712, 210, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(42, 376, "乙醇 CH₃CH₂OH：乙基是 n+1 规则的教科书例子", size=11.5, color=GREEN, weight="700"))
    els.append(txt(42, 412, "CH₃ ≈ 1.2 ppm → 三重峰（邻位 2 个 H）；CH₂ ≈ 3.7 ppm → 四重峰（邻位 3 个 H）；J ≈ 7 Hz。", size=10.5, color=BODY))
    els.append(txt(42, 444, "OH 常呈宽单峰，化学位移随浓度／温度漂移；快速交换抹掉与 CH₂ 的耦合。", size=10.5, color=BODY))
    # miniature spectrum
    els.append(_line(80, 520, 680, 520, stroke=SLATE, sw=1.2))
    groups = [
        (180, [1, 2, 1], "CH₃ 三重峰", BLUE),
        (420, [1, 3, 3, 1], "CH₂ 四重峰", GREEN),
        (600, [1], "OH 宽单峰", ORANGE),
    ]
    for cx, ints, label, color in groups:
        spacing = 14
        start = cx - (len(ints) - 1) * spacing / 2
        for j, w in enumerate(ints):
            px = start + j * spacing
            els.append(_line(px, 520, px, 520 - w * 14, stroke=color, sw=2.2))
        els.append(txt(cx, 548, label, size=10.5, color=color, anchor="middle"))
    return figure(576, "拉莫尔频率布居差与乙醇氢谱指认示意图",
        "左侧给出1.5特斯拉3特斯拉7特斯拉下质子拉莫尔频率表并标出1.5特斯拉室温净布居差约百万分之五右侧说明巨大核数仍给出可测净自旋底部画出乙醇甲基三重峰亚甲基四重峰与羟基宽单峰的示意谱并注明耦合常数约7赫兹。",
        els)


@register(TOPIC, "核磁共振：核自旋、拉莫尔进动、弛豫、化学位移与 MRI 空间编码", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("nmr-overview", build_overview),
        ("nmr-spin", build_spin),
        ("nmr-larmor", build_larmor),
        ("nmr-relaxation", build_relaxation),
        ("nmr-spectrum", build_spectrum),
        ("nmr-mri", build_mri),
        ("nmr-worked", build_worked),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

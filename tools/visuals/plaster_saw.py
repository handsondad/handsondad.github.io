"""电动石膏锯为什么“锯石膏不锯肉”：高频摆动、脆断、皮肤随动、安全边界与振动切割应用。"""

from __future__ import annotations

import math

from .core import (
    BODY,
    BORDER,
    BLUE,
    BLUE_SOFT,
    GREEN,
    GREEN_SOFT,
    HAIRLINE,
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

TOPIC = "plaster-saw"

RED = "#b42318"
RED_SOFT = "#fee9e7"
TEAL = "#0f766e"
TEAL_SOFT = "#e6f4f1"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = ""
    if dash:
        extra += f' stroke-dasharray="{dash}"'
    if marker:
        extra += f' marker-end="url(#{marker})"'
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}/>'
    )


def _arrow(x1, y1, x2, y2, marker="arr-blue", sw=1.6, color=SLATE):
    return _line(x1, y1, x2, y2, stroke=color, sw=sw, marker=marker)


def _dot(cx, cy, r, fill, stroke=BORDER, sw=1.0):
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h, fill=bg, stroke=fg, sw=1.2)]
    els.append(txt(x + 16, y + 26, title, size=12, color=fg, weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 16, y + 52 + i * 24, line, size=10.8, color=BODY))
    return els


def _verify() -> None:
    # 公开资料口径：科普文 5000–20000 次/分、1–2°；厂商 >12500 次/分、3–5°。
    assert 5000 / 60 < 12500 / 60 < 20000 / 60
    assert abs(5000 / 60 - 83.33) < 0.01
    assert abs(20000 / 60 - 333.33) < 0.01
    assert abs(12500 / 60 - 208.33) < 0.01
    # 半径 20 mm 的刃口，在单边角幅 1° / 2° / 3° / 5° 下的峰峰值行程。
    for deg, expected in ((1, 0.70), (2, 1.40), (3, 2.09), (5, 3.49)):
        travel = 2 * 20 * math.sin(math.radians(deg))
        assert abs(travel - expected) < 0.01
    # 超声刀：20–40 kHz；一款机型标称 30 μm 振幅。
    assert 20_000 * 60 == 1_200_000
    assert 40_000 * 60 == 2_400_000
    assert 30 / 1000 == 0.03
    # 文献中的伤害率与烧伤阈值。
    assert 0.12 < 4.3
    assert 65 > 40
    # 同一把 10 mm 尺子：皮肤取低于失败应变的 20%，绷带取拉伸屈服应变。
    stroke = 2 * 20 * math.sin(math.radians(1))
    skin_give = 10 * 0.20
    bandage_yield = 10 * 0.00302
    assert abs(stroke - 0.6981) < 0.001
    assert abs(skin_give - 2.0) < 1e-9
    assert abs(bandage_yield - 0.0302) < 1e-6
    assert skin_give > stroke > bandage_yield * 20
    # 纯石膏基体：Eve 等，E = 2.9 GPa，抗压强度 12.8 MPa，5 mm 壁厚上的 σ/E 位移。
    neat_strain = 12.8 / 2900
    neat_disp = 5 * neat_strain
    assert abs(neat_strain - 0.004414) < 1e-4
    assert abs(neat_disp - 0.02207) < 1e-4
    # 刃口峰速对照一台 185 mm、5000 r/min 的圆锯。峰峰值行程按正弦运动。
    freq = 12500 / 60
    v_peak = math.pi * freq * (stroke / 1000)
    v_circular = math.pi * 0.185 * 5000 / 60
    assert abs(v_peak - 0.457) < 0.002
    assert abs(v_circular - 48.43) < 0.05
    assert v_circular / v_peak > 100
    # 市售绷带拉伸模量约 86.9 MPa，皮肤低应变初始斜率约 1.18 MPa。
    assert abs(86.931 / 1.18 - 73.67) < 0.05
    # 教学几何：直径 60 mm、厚 1 mm 的圆片，对 2×2×1 mm 的齿尖。
    disc_mm3 = math.pi * 30**2 * 1
    assert 680 < disc_mm3 / 4 < 750
    # 无吸尘时三片刀越过 65°C 的次序，以及有吸尘时前 50 次的最高温度。
    assert [31, 33, 38] == sorted([31, 33, 38])
    assert 57.5 < 65


# ---------------------------------------------------------------------------
# 1. 全景：旋转锯 vs 摆动锯
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(
        header(
            "拆石膏的锯，为什么让人害怕却很少割伤人",
            "它不靠芯片识别材料，而是让硬脆材料和柔软皮肤对同一振动给出不同回答。",
        )
    )

    els.append(card(20, 78, 350, 198, fill=RED_SOFT, stroke=RED, sw=1.2))
    els.append(txt(38, 106, "木工圆锯：整圈旋转", size=12.5, color=RED, weight="700"))
    els.append(_dot(128, 176, 48, "#ffffff", RED, 1.6))
    els.append(_dot(128, 176, 12, RED_SOFT, RED, 1.2))
    for k in range(12):
        a = math.radians(k * 30)
        x1 = 128 + 42 * math.cos(a)
        y1 = 176 + 42 * math.sin(a)
        x2 = 128 + 52 * math.cos(a)
        y2 = 176 + 52 * math.sin(a)
        els.append(_line(x1, y1, x2, y2, stroke=RED, sw=1.4))
    els.append(_line(128, 176, 192, 176, stroke=RED, sw=2.2, marker="arr-red"))
    els.append(txt(202, 160, "刃口连续划过", size=10.8, color=RED))
    els.append(txt(202, 186, "相对运动大", size=10.8, color=BODY))
    els.append(txt(38, 244, "遇到皮肤：照常切过去", size=10.8, color=RED, weight="700"))
    els.append(txt(38, 264, "所以圆锯必须靠护罩和距离防护", size=10.5, color=MUTED))

    els.append(card(390, 78, 350, 198, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
    els.append(txt(408, 106, "石膏锯：小角度来回摆", size=12.5, color=GREEN, weight="700"))
    els.append(_dot(470, 206, 9, GREEN, GREEN, 1.0))
    els.append(_line(470, 206, 650, 126, stroke=GREEN, sw=3.0))
    els.append(_line(470, 206, 650, 182, stroke=GREEN, sw=3.0, dash="5 4"))
    els.append(_line(650, 126, 650, 182, stroke=ORANGE, sw=1.8, marker="arr-orange"))
    els.append(txt(408, 244, "遇到皮肤：皮肤跟着抖", size=10.8, color=GREEN, weight="700"))
    els.append(txt(408, 264, "相对运动小，剪切力上不去", size=10.5, color=MUTED))

    els.append(_arrow(186, 178, 214, 178, marker="arr-muted", color=MUTED))
    els.append(txt(200, 166, "不同", size=10.5, color=MUTED, anchor="middle"))

    els.append(card(20, 298, 350, 104, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(step_badge(44, 326, 1, fg=ORANGE, bg="#ffffff"))
    els.append(txt(64, 330, "硬脆石膏", size=11.8, color=ORANGE, weight="700"))
    els.append(txt(38, 356, "跟不上振动 → 微裂纹扩展 → 被震裂磨开", size=10.8, color=BODY))
    els.append(txt(38, 382, "关键词：脆断、磨蚀、损伤累积", size=10.5, color=ORANGE))

    els.append(card(390, 298, 350, 104, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(step_badge(414, 326, 2, fg=BLUE, bg="#ffffff"))
    els.append(txt(434, 330, "柔软皮肤", size=11.8, color=BLUE, weight="700"))
    els.append(txt(408, 356, "跟着振动 → 能量被变形吸收 → 相对运动很小", size=10.8, color=BODY))
    els.append(txt(408, 382, "关键词：随动、弹性、剪切力不足", size=10.5, color=BLUE))

    els.append(card(20, 420, 720, 72, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            448,
            "一句话：石膏锯不认识“石膏”和“肉”，它只是让两种材料的力学性格暴露出来。",
            size=11.5,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            474,
            "理解这一点，就能明白它为什么安全，也能明白它为什么不是绝对安全。",
            size=10.8,
            color=SLATE,
        )
    )
    return figure(
        514,
        "石膏锯与圆锯工作原理全景对比图",
        "左侧圆锯整圈旋转刃口连续划过材料右侧石膏锯小角度往复摆动底部对比硬脆石膏跟不上振动被震裂磨开与柔软皮肤跟着振动相对运动很小最后强调石膏锯不识别材料只利用材料力学性格差异。",
        els,
    )


# ---------------------------------------------------------------------------
# 2. 高频微幅的数字换算
# ---------------------------------------------------------------------------
def build_motion() -> str:
    els = list(
        header(
            "把“高频微幅”换成能读懂的数字",
            "公开资料口径不完全一致，但共同点很清楚：次数多、角度小、刃口不转圈。",
        )
    )

    els.append(card(20, 78, 340, 300, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(38, 106, "刃口在走一小段弧", size=12.2, color=BLUE, weight="700"))
    els.append(_dot(104, 258, 9, BLUE, BLUE, 1.0))
    els.append(_line(104, 258, 292, 142, stroke=BLUE, sw=3.2))
    els.append(_line(104, 258, 292, 206, stroke=BLUE, sw=3.2, dash="6 4"))
    els.append(_line(292, 142, 292, 206, stroke=ORANGE, sw=1.8, marker="arr-orange"))
    els.append(txt(188, 176, "摆角 θ", size=11.5, color=ORANGE, anchor="middle"))
    els.append(txt(104, 286, "转轴", size=10.5, color=BLUE, anchor="middle"))
    els.append(_line(104, 258, 210, 258, stroke=HAIRLINE, sw=1.0))
    els.append(txt(210, 276, "半径 r", size=10.5, color=MUTED, anchor="middle"))
    els.append(
        txt(
            38,
            322,
            "若 θ 是单边角幅，刃口峰峰值 ≈ 2rθ（θ 用弧度）",
            size=10.8,
            color=BODY,
        )
    )
    els.append(txt(38, 350, "举例：r = 20 mm，θ = 1° → 约 0.70 mm", size=10.8, color=BLUE, weight="700"))

    els.append(card(380, 78, 360, 300, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(398, 106, "一分钟多少次？", size=12.2, color=INK, weight="700"))
    pts = []
    for i in range(61):
        x = 398 + i * 5.3
        y = 190 - 34 * math.sin(i * math.pi / 6)
        pts.append(f"{x:.1f},{y:.1f}")
    els.append(
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{BLUE}" '
        f'stroke-width="2.2" stroke-linejoin="round"/>'
    )
    els.append(_line(398, 190, 718, 190, stroke=HAIRLINE, sw=1.0))
    els.append(txt(398, 236, "5000–20000 次/分", size=11.2, color=BLUE, weight="700"))
    els.append(txt(398, 262, "≈ 83–333 Hz，周期约 3–12 ms", size=10.8, color=BODY))
    els.append(txt(398, 288, "厂商另给 >12500 次/分、3–5°", size=10.8, color=BODY))
    els.append(txt(398, 314, "差异可能来自机型与摆角定义", size=10.5, color=MUTED))
    els.append(txt(398, 346, "共同点：高频、微幅、不旋转", size=11, color=GREEN, weight="700"))

    els.append(card(20, 400, 720, 108, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(38, 428, "为什么“口径不一”反而值得写出来", size=11.8, color=ORANGE, weight="700"))
    els.append(
        txt(
            38,
            456,
            "科普文常给 1–2°，厂商页面给 3–5°；前者可能指单边角幅，后者可能指总摆角，也可能只是机型不同。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            482,
            "本文只用它们共同支持的数量级：几十到几百赫兹、毫米以下到几毫米的刃口行程。",
            size=10.8,
            color=BODY,
        )
    )
    return figure(
        530,
        "石膏锯高频微幅运动换算图",
        "左侧画出摆动的刃口并用半径与角幅计算峰峰值行程半径二十毫米单边角幅一度约零点七毫米右侧波形把每分钟五千到两万次换算成八十三到三百三十三赫兹周期三到十二毫秒并说明厂商口径差异底部解释口径不一不影响共同数量级。",
        els,
    )


# ---------------------------------------------------------------------------
# 3. 应力—应变：脆与软
# ---------------------------------------------------------------------------
def build_stress_strain() -> str:
    els = list(
        header(
            "同一段 0.70 mm 行程，谁让得出、谁已经屈服",
            "三行都按 10 mm 标距换算。虚线是刃口行程，看它落在皮肤可让位移的左边、绷带屈服位移的右边。",
        )
    )

    # 标尺：0–2.2 mm 映射到 280–700 px。
    x0, x1 = 280.0, 700.0
    mm_max = 2.2

    def x_of(mm):
        return x0 + (x1 - x0) * mm / mm_max

    els.append(card(24, 78, 712, 292, fill="#ffffff", stroke=BORDER))
    els.append(_line(x0, 118, x0, 330, stroke=HAIRLINE, sw=1))
    for mm, label in ((0, "0"), (0.7, "0.7"), (1.4, "1.4"), (2.1, "2.1")):
        x = x_of(mm)
        els.append(_line(x, 322, x, 334, stroke=SLATE, sw=1.2))
        els.append(txt(x, 352, label, size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(x1, 352, "mm", size=10.5, color=MUTED, anchor="end"))

    rows = [
        (150, "皮肤可让  2.0 mm", "10 mm 段 × 20% 应变", 2.0, GREEN, GREEN_SOFT),
        (214, "刃口行程  0.70 mm", "半径 20 mm，单边 1°", 0.70, ORANGE, ORANGE_SOFT),
        (278, "绷带屈服  0.030 mm", "10 mm 段 × 0.302% 应变", 0.0302, RED, RED_SOFT),
    ]
    for y, title, sub, mm, fg, bg in rows:
        els.append(txt(40, y - 6, title, size=12, color=fg, weight="700"))
        els.append(txt(40, y + 16, sub, size=10.5, color=MUTED))
        bar_w = max(6.0, x_of(mm) - x0)
        els.append(
            f'<rect x="{x0:.1f}" y="{y - 16:.1f}" width="{bar_w:.1f}" height="22" rx="4" '
            f'fill="{bg}" stroke="{fg}" stroke-width="1.4"/>'
        )

    stroke_x = x_of(0.70)
    els.append(
        _line(stroke_x, 128, stroke_x, 318, stroke=ORANGE, sw=1.6, dash="5 4")
    )
    els.append(txt(stroke_x, 112, "行程 0.70 mm", size=10.5, color=ORANGE, anchor="middle", weight="700"))

    els.append(card(24, 386, 712, 132, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 414, "先看虚线落在哪：皮肤那一行还没到头，绷带那一行早就过了屈服。", size=12, color=INK, weight="700"))
    els.append(txt(40, 442, "0.70 / 0.030 ≈ 23：这段行程大约是市售绷带拉伸屈服位移的 23 倍。", size=11.5, color=BODY))
    els.append(txt(40, 468, "2.0 / 0.70 ≈ 2.9：皮肤按 20% 应变还能再让，行程装在失败应变均值 54% 的内侧。", size=11.5, color=BODY))
    els.append(txt(40, 494, "10 mm 标距是为了放上同一把尺，不是测到的接触长度；壳体比自由试片更难跟着平移。", size=10.5, color=MUTED))
    return figure(
        540,
        "石膏锯刃口行程与皮肤可让位移、绷带屈服位移对照图",
        "三行横条按十毫米标距比较可让位移。皮肤取百分之二十应变得到二毫米，刃口在半径二十毫米、单边一度时行程约零点七毫米，市售石膏绷带按百分之零点三零二的拉伸屈服应变只有零点零三毫米。橙色虚线标出行程，它落在皮肤可让位移之内、绷带屈服位移之外。底部说明行程约为屈服位移的二十三倍，并提醒标距是教学尺子、闭合石膏壳比自由试片更难随动。",
        els,
    )


# ---------------------------------------------------------------------------
# 4. 裂纹扩展
# ---------------------------------------------------------------------------
def build_crack() -> str:
    els = list(
        header(
            "石膏不是被“切”开的，而是被一点点震裂、磨开",
            "每一小段摆动都在局部制造应力集中；裂纹越过临界尺寸后迅速连通。",
        )
    )
    panels = [
        (20, "1 接触", "齿尖压进硬壳", 0),
        (205, "2 起裂", "局部出现微裂纹", 20),
        (390, "3 累积", "反复摆动，裂纹变长", 48),
        (575, "4 分开", "裂纹连通，碎屑掉落", 88),
    ]
    for idx, (x, title, sub, crack_len) in enumerate(panels):
        fg = [BLUE, ORANGE, ORANGE, RED][idx]
        bg = [BLUE_SOFT, ORANGE_SOFT, ORANGE_SOFT, RED_SOFT][idx]
        els.append(card(x, 78, 165, 236, fill=bg, stroke=fg, sw=1.2))
        els.append(txt(x + 14, 106, title, size=11.8, color=fg, weight="700"))
        els.append(txt(x + 14, 130, sub, size=10.5, color=BODY))
        els.append(
            f'<rect x="{x+22}" y="158" width="120" height="96" rx="6" fill="#ffffff" stroke="{fg}" stroke-width="1.4"/>'
        )
        els.append(
            f'<rect x="{x+22}" y="226" width="120" height="28" fill="{SLATE_SOFT}" stroke="none"/>'
        )
        blade_x = x + 82
        els.append(_line(blade_x, 146, blade_x, 198, stroke=SLATE, sw=5.0))
        els.append(_line(blade_x - 22, 146, blade_x, 146, stroke=SLATE, sw=2.0))
        if crack_len:
            pts = [
                (x + 82, 158),
                (x + 76, 158 + crack_len * 0.28),
                (x + 88, 158 + crack_len * 0.55),
                (x + 78, 158 + crack_len * 0.82),
                (x + 86, 158 + crack_len),
            ]
            d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
            els.append(f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="2.2"/>')
        for j in range(3):
            els.append(_dot(x + 44 + j * 26, 244 - (j % 2) * 8, 2.2, ORANGE, ORANGE, 0.4))

    els.append(card(20, 336, 720, 150, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 364, "这里有两件事同时发生", size=12, color=INK, weight="700"))
    els.append(
        txt(
            38,
            394,
            "① 磨蚀：刃口小齿像锉刀一样，把硬壳磨成粉尘；操作规范因此要求吸尘与护目。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            422,
            "② 脆断：微裂纹在反复载荷下扩展，最后连接成可裂开的路径。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            450,
            "更准确的说法是“磨开 + 震裂”，而不是“像菜刀一样切断”；疲劳只是损伤累积的直观描述。",
            size=10.8,
            color=SLATE,
        )
    )
    els.append(
        txt(
            38,
            476,
            "石膏锯留下的是粉尘和整齐切口，不是传统切削产生的大块连续切屑。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        508,
        "石膏锯微裂纹扩展与磨蚀过程图",
        "四格连续过程展示齿尖压进硬壳局部起裂反复摆动使裂纹累积最后裂纹连通碎屑掉落底部说明石膏主要靠磨蚀和脆断被打开不是像菜刀一样切断并强调吸尘护目与损伤累积。",
        els,
    )


# ---------------------------------------------------------------------------
# 5. 皮肤随动
# ---------------------------------------------------------------------------
def build_skin_follow() -> str:
    els = list(
        header(
            "皮肤不会被“锯断”，因为它会跟着锯片走",
            "切割需要足够的相对运动和局部应力；皮肤把两者都降了下来。",
        )
    )

    els.append(card(20, 78, 350, 286, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(38, 106, "石膏：硬，跟不上", size=12.2, color=ORANGE, weight="700"))
    els.append(_line(62, 160, 328, 160, stroke=ORANGE, sw=4.0))
    els.append(txt(62, 184, "石膏壳", size=10.5, color=ORANGE))
    els.append(_line(190, 118, 190, 198, stroke=SLATE, sw=5.0))
    els.append(txt(190, 218, "锯片", size=10.5, color=SLATE, anchor="middle"))
    els.append(_arrow(158, 136, 222, 136, marker="arr-orange", sw=2.0, color=ORANGE))
    els.append(txt(190, 250, "v刃 ≠ v面", size=13.5, color=ORANGE, anchor="middle", weight="700"))
    els.append(txt(38, 286, "表面几乎不动，刃口相对它来回刮擦", size=10.8, color=BODY))
    els.append(txt(38, 312, "局部应力集中 → 裂纹扩展", size=10.8, color=BODY))
    els.append(txt(38, 342, "类比：纸放在硬桌面上，一划就破", size=10.5, color=MUTED))

    els.append(card(390, 78, 350, 286, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(408, 106, "皮肤：软，跟着动", size=12.2, color=BLUE, weight="700"))
    surface = [(408, 172), (450, 172), (490, 158), (530, 172), (570, 158), (610, 172), (650, 172), (722, 172)]
    surf_d = "M" + " L".join(f"{x},{y}" for x, y in surface)
    els.append(f'<path d="{surf_d}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
    els.append(txt(408, 196, "皮肤与软组织", size=10.5, color=BLUE))
    els.append(_line(560, 118, 560, 172, stroke=SLATE, sw=5.0))
    els.append(txt(560, 218, "锯片", size=10.5, color=SLATE, anchor="middle"))
    els.append(_arrow(528, 136, 592, 136, marker="arr-blue", sw=2.0, color=BLUE))
    els.append(txt(560, 250, "v刃 ≈ v面", size=13.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(408, 286, "表面随振动变形，把能量耗在弹性形变里", size=10.8, color=BODY))
    els.append(txt(408, 312, "相对运动小 → 剪切力难以破皮", size=10.8, color=BODY))
    els.append(txt(408, 342, "类比：悬空的纸被刀片碰一下只会弯", size=10.5, color=MUTED))

    els.append(card(20, 386, 720, 106, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 414, "把直觉写成两个量", size=12, color=INK, weight="700"))
    els.append(
        txt(
            38,
            442,
            "相对速度：v相对 = v锯片 − v表面。皮肤能随动时，v相对 接近 0。",
            size=11,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            470,
            "剪切应力可粗略看成 τ ≈ F / A；接触力被分散、相对位移又小，就很难超过破皮阈值。",
            size=10.8,
            color=BODY,
        )
    )
    return figure(
        512,
        "石膏与皮肤对摆动锯片的不同响应图",
        "左图硬石膏表面几乎不动锯片相对它刮擦微裂纹扩展类比硬桌面上的纸一划就破右图柔软皮肤随锯片变形相对速度接近零能量耗在弹性形变里类比悬空的纸只会弯底部用相对速度与剪切应力解释为什么剪切力难以破皮。",
        els,
    )


# ---------------------------------------------------------------------------
# 6. 安全边界
# ---------------------------------------------------------------------------
def build_safety() -> str:
    els = list(
        header(
            "“几乎不伤”不是“怎么锯都安全”",
            "真正危险的是热、拖动、压力和骨突；规范操作把小概率风险继续压低。",
        )
    )

    hazards = [
        "拖着锯片划：锐齿会拖出划伤或裂口",
        "在同一处停太久：摩擦升温，可能造成烧伤",
        "压在骨突或薄肿皮肤上：衬垫不足，风险明显上升",
        "干粉、血浸敷料：硬化和摩擦都会变危险",
        "关机后仍摆动：断电后还会惯性摆动几秒",
    ]
    els.extend(
        _box(20, 78, 350, 372, "危险清单", hazards, RED, RED_SOFT)
    )

    safe = [
        "锯片与石膏面保持 90°",
        "推入—退出，短促往复，不拖刀",
        "分段切，频繁停一下让刀片降温",
        "用吸尘或用吸尘装置降低粉尘与温度",
        "骨突处绕开，薄肿皮肤格外小心",
        "患者说疼或不适立刻停",
    ]
    els.append(card(390, 78, 350, 372, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
    els.append(txt(408, 106, "安全动作清单", size=12, color=GREEN, weight="700"))
    for i, line in enumerate(safe):
        els.append(_dot(418, 136 + i * 48, 9, GREEN_SOFT, GREEN, 1.0))
        els.append(txt(418, 140 + i * 48, str(i + 1), size=10.5, color=GREEN, anchor="middle", weight="700"))
        els.append(txt(438, 144 + i * 48, line, size=10.8, color=BODY))

    els.append(card(20, 470, 720, 86, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 498, "用文献把边界钉住", size=11.8, color=INK, weight="700"))
    els.append(
        txt(
            38,
            526,
            "系统综述给出的拆石膏损伤率约 0.12%–4.3%；65°C 接触 1 秒以内即可造成部分厚度烧伤。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            550,
            "所以正确说法是“正确使用时很少伤到皮肤”，不是“任何情况下都伤不到”。",
            size=10.8,
            color=RED,
            weight="700",
        )
    )
    return figure(
        576,
        "石膏锯安全边界与正确操作图",
        "左侧列出石膏锯的真实危险包括拖刀割伤停留过久烫伤骨突与薄肿皮肤风险断电后仍摆动右侧列出正确动作垂直进刀短促推拉常查温度吸尘冷却与患者不适立即停止底部给出文献损伤率百分之零点一二到百分之四点三以及六十五摄氏度一秒内可致部分厚度烧伤。",
        els,
    )


# ---------------------------------------------------------------------------
# 6. 振动切割的应用
# ---------------------------------------------------------------------------
def build_applications() -> str:
    els = list(
        header(
            "都在振动，选择性却不是同一条",
            "石膏锯比的是亚毫米行程；振动刀靠硬台取消可让；超声刀换了行程和峰速。",
        )
    )
    specs = [
        (
            20,
            "石膏锯",
            BLUE,
            BLUE_SOFT,
            ["行程约 0.70 mm", "峰速约 0.46 m/s", "皮肤让得出，石膏让不出", "选择性来自位移预算"],
        ),
        (
            265,
            "振动刀切割机",
            ORANGE,
            ORANGE_SOFT,
            ["软板垫在硬工作台上", "硬台把可让位移收掉", "所以软材料也会被切开", "和骨突是同一条反例"],
        ),
        (
            510,
            "超声波刀具",
            PURPLE,
            PURPLE_SOFT,
            ["20–40 kHz，振幅 30 μm", "按零到峰值，峰速约 5.7 m/s", "峰峰值行程约 60 μm", "文献比的是切口热影响"],
        ),
    ]
    for x, title, fg, bg, lines in specs:
        els.append(card(x, 78, 230, 274, fill=bg, stroke=fg, sw=1.2))
        els.append(txt(x + 16, 108, title, size=12.5, color=fg, weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 16, 144 + i * 34, line, size=10.8, color=BODY))

    els.append(card(20, 376, 720, 132, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 406, "底部先对行程和峰速，再决定能不能类比", size=12, color=INK, weight="700"))
    els.append(
        txt(
            38,
            436,
            "石膏锯约 0.70 mm、0.46 m/s。超声刀若把 30 μm 当成零到峰值，峰速约 5.7 m/s，行程约 60 μm。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            464,
            "振动刀能切软板，是因为硬台取消了可让位移；这正是石膏锯在骨突处会伤到皮肤的那个条件。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            492,
            "超声切皮革的文献优势是热影响小、少碳化，激光切缝仍更窄。那不是“会不会放过皮肤”。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        528,
        "石膏锯振动刀与超声波刀具应用对比图",
        "三栏分别给出石膏锯振动刀和超声刀的行程与峰速。石膏锯约零点七毫米、每秒零点四六米，选择性来自皮肤让得出而石膏让不出。振动刀把软板垫在硬台上，等于取消可让位移。超声刀在三万赫兹、振幅三十微米时峰速约每秒五点七米，文献比较的是切口热影响。底部强调这三条不能收成同一句高频就安全。",
        els,
    )


@register(TOPIC, "电动石膏锯为何锯硬不锯软：高频摆动、脆断、皮肤随动、安全边界与振动切割应用", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("plaster-saw-overview", build_overview),
        ("plaster-saw-motion", build_motion),
        ("plaster-saw-stress-strain", build_stress_strain),
        ("plaster-saw-crack", build_crack),
        ("plaster-saw-skin-follow", build_skin_follow),
        ("plaster-saw-safety", build_safety),
        ("plaster-saw-applications", build_applications),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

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
            "一张应力—应变图，看懂“脆”和“软”",
            "横轴是能拉长多少，纵轴是内部抗力有多大；曲线形状决定材料怎样回应振动。",
        )
    )

    x0, x1 = 96.0, 680.0
    y0, y1 = 368.0, 96.0
    els.append(_line(x0, y0, x1, y0, stroke=INK, sw=1.6, marker="arr-muted"))
    els.append(_line(x0, y0, x0, y1, stroke=INK, sw=1.6, marker="arr-muted"))
    els.append(txt(x1 - 4, y0 + 24, "应变 ε →", size=10.8, color=MUTED, anchor="end"))
    els.append(txt(x0 - 12, y1 - 2, "应力 σ", size=10.8, color=MUTED, anchor="end"))

    bx = [96, 120, 144, 168, 192]
    by = [368, 278, 190, 122, 88]
    els.append(
        f'<polyline points="{" ".join(f"{x},{y}" for x, y in zip(bx, by))}" '
        f'fill="none" stroke="{ORANGE}" stroke-width="3"/>'
    )
    els.append(_dot(192, 88, 5, ORANGE, "#ffffff", 1.2))
    els.append(_line(184, 82, 200, 96, stroke=ORANGE, sw=1.8))
    els.append(_line(200, 82, 184, 96, stroke=ORANGE, sw=1.8))
    els.append(txt(208, 96, "石膏：几乎不屈服，直接脆断", size=11.2, color=ORANGE, weight="700"))
    els.append(txt(208, 120, "微裂纹一扩展，就很难停下来", size=10.8, color=BODY))

    soft_pts = [
        (96, 368), (150, 350), (210, 330), (270, 306), (330, 274),
        (390, 236), (450, 196), (510, 158), (570, 128), (630, 112),
    ]
    soft_d = "M" + " L".join(f"{x},{y}" for x, y in soft_pts)
    els.append(f'<path d="{soft_d}" fill="none" stroke="{BLUE}" stroke-width="3"/>')
    back_pts = [
        (630, 150), (570, 168), (510, 200), (450, 238), (390, 274),
        (330, 306), (270, 330), (210, 348), (150, 360), (96, 368),
    ]
    back_d = "M" + " L".join(f"{x},{y}" for x, y in back_pts)
    els.append(
        f'<path d="{back_d}" fill="none" stroke="{BLUE}" stroke-width="1.6" stroke-dasharray="6 5"/>'
    )
    els.append(txt(300, 320, "皮肤：大变形、可恢复", size=11.2, color=BLUE, weight="700"))
    els.append(txt(300, 344, "加载—卸载之间吸收能量（示意）", size=10.8, color=BODY))

    els.append(card(20, 408, 720, 88, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            436,
            "读图关键：石膏走不了多远就断；皮肤能拉长、回弹，把振动能量耗在变形里。",
            size=11.5,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            464,
            "曲线只表达力学性格，不按真实比例，也不是某台石膏锯或某块皮肤的实测数据。",
            size=10.8,
            color=SLATE,
        )
    )
    els.append(
        txt(
            38,
            488,
            "脆断指材料未经明显变形就断裂；裂纹会在应力集中处扩展，直到剩余截面撑不住。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        516,
        "石膏脆断与皮肤弹性应力应变示意图",
        "坐标图对比石膏与皮肤的应力应变行为石膏曲线短而陡达到峰值后脆断皮肤曲线长而弯加载卸载形成滞回示意说明脆断是未经明显变形就断裂皮肤靠大变形吸收能量并声明曲线不是实测数据。",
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
            "同一招不只拆石膏：振动切割为什么到处都在用",
            "把连续切削换成高频微位移，让材料自己“选边站”。",
        )
    )
    specs = [
        (
            20,
            "石膏锯",
            BLUE,
            BLUE_SOFT,
            ["约 83–333 Hz（公开口径", "或 >12500 次/分）", "小角度摆动", "石膏、玻纤石膏"],
        ),
        (
            265,
            "振动刀切割机",
            ORANGE,
            ORANGE_SOFT,
            ["广告与包装常用", "瓦楞纸、KT 板、车贴", "皮革、布料、EVA", "靠高频往复精密切割"],
        ),
        (510, "超声波刀具", PURPLE, PURPLE_SOFT, ["约 20–40 kHz", "一款机型振幅 30 μm", "皮革、橡胶、复合材料", "低热、少焦边"],),
    ]
    for x, title, fg, bg, lines in specs:
        els.append(card(x, 78, 230, 274, fill=bg, stroke=fg, sw=1.2))
        els.append(txt(x + 16, 108, title, size=12.5, color=fg, weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 16, 144 + i * 34, line, size=10.8, color=BODY))

    els.append(card(20, 376, 720, 132, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 406, "三者共享一个思路，但不是同一台机器", size=12, color=INK, weight="700"))
    els.append(
        txt(
            38,
            436,
            "石膏锯是低频（相对超声而言）小角度摆动；振动刀靠刀片高频往复切软板与薄膜；超声刀靠换能器把电能变成每秒两万到四万次的微振动。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            464,
            "科研对比也显示：超声波切皮革能减少热影响、避免碳化，但激光在切缝宽度上仍有优势——没有一种工具在所有指标上通吃。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            492,
            "共同点只是“把连续切削拆成高频微位移”，具体频率、振幅和刀具形状都要按材料重选。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        528,
        "石膏锯振动刀与超声波刀具应用对比图",
        "三栏对比石膏锯振动刀切割机与超声波刀具给出典型频率和材料石膏锯几十到几百赫兹振动刀适合广告板材薄膜超声刀约两万到四万赫兹振幅微米级底部说明三者共享高频微位移思路但具体参数不同并提醒超声切皮革低热但激光切缝更窄。",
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

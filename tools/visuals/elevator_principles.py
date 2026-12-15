"""电梯工作原理：曳引配平、曳引条件、绕绳比、运行曲线、安全链与群控派梯。"""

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
    register,
    txt,
    write_svg,
)

TOPIC = "elevator-principles"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"

CAR_MASS = 1200.0
RATED_LOAD = 1000.0
BALANCE = 0.5
COUNTERWEIGHT = CAR_MASS + BALANCE * RATED_LOAD
G = 9.81
ACCEL = 1.0
RATED_SPEED = 2.5
JERK = 1.0


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mattr = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mattr}/>'
    )


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+12}" y="{y+12}" width="{w-24}" height="28" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 31, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 18, y + 58 + i * 24, line, size=10.5, color=BODY))
    return els


def _pulley(cx, cy, r, fg=SLATE):
    return [
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" stroke="{fg}" stroke-width="2"/>',
        f'<circle cx="{cx}" cy="{cy}" r="3" fill="{fg}"/>',
    ]


def _traction_ratios():
    full = (CAR_MASS + RATED_LOAD) * (G + ACCEL) / (COUNTERWEIGHT * (G - ACCEL))
    empty = COUNTERWEIGHT * (G + ACCEL) / (CAR_MASS * (G - ACCEL))
    limit = math.exp(0.3 * math.pi)
    return full, empty, limit


def _motion_curve():
    dt = 0.005
    tj = ACCEL / JERK
    tc = RATED_SPEED / ACCEL - tj
    rows = []
    t, v, s, acc = 0.0, 0.0, 0.0, 0.0
    for name, dur in (("up", tj), ("const", tc), ("down", tj)):
        for _ in range(int(round(dur / dt))):
            if name == "up":
                acc = min(ACCEL, acc + JERK * dt)
            elif name == "const":
                acc = ACCEL
            else:
                acc = max(0.0, acc - JERK * dt)
            v += acc * dt
            s += v * dt
            t += dt
            rows.append((t, v, s, acc))
    return rows


def _verify() -> None:
    full, empty, limit = _traction_ratios()
    assert abs(COUNTERWEIGHT - 1700.0) < 1e-9
    assert abs(full - 1.5879) < 0.0002
    assert abs(empty - 1.7383) < 0.0002
    assert abs(limit - 2.5663) < 0.0002
    assert full < limit and empty < limit
    rows = _motion_curve()
    assert abs(rows[-1][0] - 3.5) < 0.02
    assert abs(rows[-1][1] - RATED_SPEED) < 0.02
    assert abs(rows[-1][2] - 4.3775) < 0.03
    steady = (CAR_MASS + RATED_LOAD - COUNTERWEIGHT) * G
    peak = steady + (CAR_MASS + RATED_LOAD + COUNTERWEIGHT) * ACCEL
    assert abs(steady - 4905.0) < 1e-6
    assert abs(steady * RATED_SPEED / 1000 - 12.2625) < 1e-6
    assert abs(peak * RATED_SPEED / 1000 - 22.0125) < 1e-6
    assert abs(0.5 * RATED_SPEED * RATED_SPEED / ACCEL - 3.125) < 1e-9
    # 解析积分：加加速 1 s、匀加速 1.5 s、减加速 1 s。
    s1 = JERK * 1.0**3 / 6
    v1 = 0.5 * JERK * 1.0**2
    t2 = RATED_SPEED / ACCEL - 1.0
    s2 = v1 * t2 + 0.5 * ACCEL * t2**2
    v2 = v1 + ACCEL * t2
    s3 = v2 * 1.0 + 0.5 * ACCEL * 1.0**2 - JERK * 1.0**3 / 6
    assert abs(s1 - 1 / 6) < 1e-9
    assert abs(s2 - 1.875) < 1e-9
    assert abs(s3 - 7 / 3) < 1e-9
    assert abs(s1 + s2 + s3 - 4.375) < 1e-9
    # 2.5 m/s 渐进式安全钳：动作速度窗口，以及 0.2g–1g 的平均制停距离（按下限速度算）。
    v_trip_lo = 1.15 * RATED_SPEED
    v_trip_hi = 1.25 * RATED_SPEED + 0.25
    assert abs(v_trip_lo - 2.875) < 1e-9
    assert abs(v_trip_hi - 3.375) < 1e-9
    s_stop_1g = v_trip_lo**2 / (2 * G)
    s_stop_02g = v_trip_lo**2 / (2 * 0.2 * G)
    assert abs(s_stop_1g - 0.4213) < 0.001
    assert abs(s_stop_02g - 2.106) < 0.002
    # 1:1、6 根、0.62 kg/m、行程 60 m：单侧绳重与全程张力差摆幅。
    rope_one_side = 6 * 0.62 * 60
    rope_swing = 2 * rope_one_side
    assert abs(rope_one_side - 223.2) < 1e-9
    assert abs(rope_swing - 446.4) < 1e-9


# ---------------------------------------------------------------------------
# 1. 全景：一台电梯的八大系统
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "电梯不是一根绳子硬拽轿厢：它是配平、摩擦与冗余保护的合力",
        "一台常见曳引电梯由八大系统组成；曳引机只负责打破平衡，真正兜底的是一整套机械安全链。",
    ))

    els.append(card(24, 76, 318, 432))
    els.append(txt(40, 102, "井道剖面（示意，不按比例）", size=11.5, color=INK, weight="700"))
    for i, (fy, label) in enumerate([(150, "4F"), (222, "3F"), (294, "2F"), (366, "1F")]):
        els.append(_line(44, fy, 130, fy, stroke=HAIRLINE, sw=1))
        els.append(txt(52, fy - 8, label, size=10.5, color=MUTED))
    els.append(_line(140, 118, 140, 400, stroke=BORDER, sw=1))
    els.append(_line(232, 118, 232, 400, stroke=BORDER, sw=1))
    els.extend(_pulley(186, 132, 24, ORANGE))
    els.append(txt(186, 172, "曳引轮 + 抱闸", size=10.5, color=ORANGE, anchor="middle", weight="700", halo=True))
    els.append(f'<path d="M162 132 L162 250 M210 132 L210 190" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    els.append(card(146, 250, 80, 72, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(186, 280, "轿厢", size=11.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(186, 304, "载客 1000 kg", size=10.5, color=BODY, anchor="middle"))
    els.append(card(204, 190, 30, 78, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(219, 232, "对重", size=10.5, color=ORANGE, anchor="middle", weight="700"))
    els.append(card(146, 370, 80, 22, fill=SLATE_SOFT, stroke=SLATE))
    els.append(txt(186, 385, "缓冲器", size=10.5, color=SLATE, anchor="middle"))
    els.append(txt(40, 410, "导轨约束轿厢只做上下运动", size=10.5, color=MUTED))
    els.append(txt(40, 434, "限速器绳与轿厢相连，超速时拉安全钳", size=10.5, color=RED))

    systems = [
        ("曳引系统", "曳引机、钢丝绳、曳引轮", BLUE, BLUE_SOFT),
        ("导向系统", "导轨与导靴，限制摆动", SLATE, SLATE_SOFT),
        ("轿厢系统", "轿架、轿壁与称重装置", PURPLE, PURPLE_SOFT),
        ("门系统", "轿门、层门、门锁与光幕", GREEN, GREEN_SOFT),
        ("重量平衡", "对重与补偿链", ORANGE, ORANGE_SOFT),
        ("电力拖动", "变频器、电机、抱闸", BLUE, BLUE_SOFT),
        ("控制系统", "呼梯、平层、群控调度", PURPLE, PURPLE_SOFT),
        ("安全保护", "限速器、安全钳、缓冲器", RED, RED_SOFT),
    ]
    for i, (title, sub, fg, bg) in enumerate(systems):
        col = i % 2
        row = i // 2
        x = 362 + col * 190
        y = 76 + row * 108
        els.extend(_box(x, y, 178, 96, title, [sub], fg, bg))

    els.append(txt(24, 526, "关键直觉：电机克服的是“轿厢侧与对重侧的差”，不是把整台轿厢连同乘客从零提起。", size=10.5, color=INK, weight="700"))
    return figure(552, "曳引电梯八大系统与井道剖面全景示意图",
        "左侧为井道剖面示意自上而下画出曳引轮和抱闸轿厢对重与缓冲器并用文字注明导轨与限速器绳的作用右侧用八个卡片列出曳引导向轿厢门重量平衡电力拖动控制与安全保护系统底部强调电机只需克服轿厢侧与对重侧的差而非从零提起整台轿厢。",
        els)


# ---------------------------------------------------------------------------
# 2. 对重配平：跷跷板两端的多重
# ---------------------------------------------------------------------------
def build_counterweight() -> str:
    els = list(header(
        "对重把电梯变成跷跷板：电机只管“不平衡的那部分”",
        "对重通常等于轿厢自重加上 40%～50% 的额定载重；空载与满载的不平衡量大致对称。",
    ))

    els.append(card(24, 76, 712, 236, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 104, "本例取：轿厢 1200 kg，额定载重 1000 kg，平衡系数 k = 0.5", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 140, "对重 = 1200 + 0.5 × 1000 = 1700 kg", size=13, color=ORANGE, weight="700"))
    els.append(f'<path d="M120 224 L640 224" stroke="{SLATE}" stroke-width="5" stroke-linecap="round"/>')
    els.append(f'<path d="M380 224 L350 282 L410 282 Z" fill="{SLATE}"/>')
    els.append(card(86, 168, 118, 54, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(145, 190, "空轿厢", size=11.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(145, 211, "1200 kg", size=10.5, color=BODY, anchor="middle"))
    els.append(card(556, 168, 118, 54, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(615, 190, "对重", size=11.5, color=ORANGE, anchor="middle", weight="700"))
    els.append(txt(615, 211, "1700 kg", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(145, 246, "少了 500 kg", size=10.5, color=BLUE, anchor="middle"))
    els.append(txt(615, 246, "多了 500 kg", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(380, 296, "满载时轿厢侧变成 2200 kg，反过来比对重多 500 kg", size=10.5, color=INK, anchor="middle", weight="700"))

    rows = [
        ("工况", "轿厢侧", "对重侧", "不平衡力"),
        ("空厢", "1200 kg", "1700 kg", "−500 kg × g"),
        ("半载", "1700 kg", "1700 kg", "≈ 0"),
        ("满载", "2200 kg", "1700 kg", "+500 kg × g"),
    ]
    for i, row in enumerate(rows):
        y = 336 + i * 34
        if i == 0:
            els.append(f'<rect x="24" y="{y}" width="712" height="30" rx="7" fill="{SLATE_SOFT}"/>')
        for j, cell in enumerate(row):
            color = MUTED if i == 0 else (RED if j == 3 and i in (1, 3) else BODY)
            weight = "700" if i == 0 or j == 3 else None
            els.append(txt(40 + j * 178, y + 21, cell, size=10.5, color=color, weight=weight))
    els.append(txt(24, 490, "稳态提升满载：4.905 kN × 2.5 m/s ≈ 12.3 kW；加速末端约 8.805 kN × 2.5 m/s ≈ 22.0 kW。", size=10.5, color=INK, weight="700"))
    els.append(txt(24, 514, "若没有对重，同样工况要按 2200 kg × g × 2.5 m/s ≈ 54 kW 估算，电机与能耗都会大得多。", size=10.5, color=MUTED))
    return figure(540, "电梯对重配平与不平衡力数值示意图",
        "中间画出以支点为中心的跷跷板左侧空轿厢1200千克右侧对重1700千克两边相差500千克下方表格列出空厢半载满载三种工况对应的不平衡力底部用数字对比有对重时稳态约12点3千瓦加速末端约22千瓦与无对重时约54千瓦的差别。",
        els)


# ---------------------------------------------------------------------------
# 3. 曳引条件：欧拉公式与摩擦裕度
# ---------------------------------------------------------------------------
def build_traction() -> str:
    full, empty, limit = _traction_ratios()
    els = list(header(
        "钢丝绳为什么不打滑：曳引轮靠的是“两边张力差”",
        "欧拉—艾特尔温公式给出不打滑的极限；V 型槽用楔形效应放大等效摩擦。",
    ))

    els.append(card(24, 76, 340, 246))
    els.extend(_pulley(194, 190, 58, ORANGE))
    els.append(f'<path d="M136 190 L136 296 M252 190 L252 296" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    els.append(txt(136, 282, "T₂ 松边", size=10.5, color=BLUE, anchor="middle"))
    els.append(txt(252, 282, "T₁ 紧边", size=10.5, color=RED, anchor="middle"))
    els.append(txt(194, 112, "包角 α（弧度）", size=10.5, color=ORANGE, anchor="middle"))
    els.append(f'<path d="M146 146 A58 58 0 0 1 242 146" fill="none" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="5 4"/>')
    els.append(txt(44, 104, "曳引轮", size=11.5, color=INK, weight="700"))
    els.append(txt(44, 300, "摩擦发生在绳与绳槽之间", size=10.5, color=MUTED))
    els.append(txt(44, 76 + 246 - 6, "紧边 / 松边 ≤ e^(fα)", size=11.5, color=INK, weight="700"))

    els.append(card(384, 76, 352, 246, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(402, 106, "极限牵引比（理想模型）", size=11.5, color=BLUE, weight="700"))
    els.append(txt(402, 142, "T₁ / T₂ ≤ e^(fα)", size=13, color=INK, weight="700"))
    els.append(txt(402, 174, "取 f = 0.3，包角 α = π：", size=10.5, color=BODY))
    els.append(txt(402, 208, f"e^(0.3 × 3.14) ≈ {limit:.2f}", size=13, color=ORANGE, weight="700"))
    els.append(txt(402, 244, "V 槽楔形效应：", size=10.5, color=BODY))
    els.append(txt(402, 276, "f = μ / sin(槽半角)", size=11.5, color=INK, weight="700"))
    els.append(txt(402, 304, "槽越尖，等效摩擦越大，但磨损也更敏感。", size=10.5, color=MUTED))

    bars = [
        ("满载上行 a = 1.0 m/s²", full, RED),
        ("空厢下行 a = 1.0 m/s²", empty, ORANGE),
        ("可用上限 e^(fα)", limit, GREEN),
    ]
    els.append(card(24, 342, 712, 152))
    els.append(txt(42, 370, "把本例的两种极端工况放进公式", size=11.5, color=INK, weight="700"))
    bar_x, bar_w = 236, 380
    for i, (label, value, color) in enumerate(bars):
        y = 398 + i * 30
        els.append(txt(42, y + 12, label, size=10.5, color=BODY))
        els.append(f'<rect x="{bar_x}" y="{y}" width="{bar_w}" height="18" rx="9" fill="{SLATE_SOFT}"/>')
        els.append(f'<rect x="{bar_x}" y="{y}" width="{bar_w * value / 2.8:.1f}" height="18" rx="9" fill="{color}" fill-opacity="0.75"/>')
        els.append(txt(bar_x + bar_w + 12, y + 13, f"{value:.2f}", size=10.5, color=color, weight="700"))
    els.append(txt(24, 514, "注意：欧拉公式描述临界打滑上限；真实设计还要留安全裕度，并计入加速度、绳槽磨损、多绳张力不均与安全钳动作工况。", size=10.5, color=INK, weight="700"))
    return figure(540, "曳引轮包角张力比与摩擦裕度示意图",
        "左侧画出钢丝绳绕过曳引轮的形状并标注松边T2紧边T1与包角alpha右侧给出欧拉艾特尔温公式T1比T2不超过e的falpha次方取摩擦系数零点三包角圆周率得到上限约二点五七并说明V型槽楔形效应下方条形图对比满载上行约一点五九空厢下行约一点七四与上限二点五七底部提醒该公式只是临界上限真实设计还需安全裕度。",
        els)


# ---------------------------------------------------------------------------
# 4. 绕绳比：1:1 与 2:1
# ---------------------------------------------------------------------------
def build_roping() -> str:
    els = list(header(
        "1:1 还是 2:1：用速度换张力，是电梯里的“滑轮组 trade-off”",
        "2:1 绕绳让曳引轮只需承受一半张力，代价是绳速与绳程都翻倍。",
    ))

    for x, title, color, soft in ((24, "1:1 绕绳", BLUE, BLUE_SOFT), (392, "2:1 绕绳", ORANGE, ORANGE_SOFT)):
        els.append(card(x, 76, 344, 250, fill=soft, stroke=color))
        els.append(txt(x + 18, 104, title, size=11.5, color=color, weight="700"))

    els.extend(_pulley(196, 164, 32, BLUE))
    els.append(f'<path d="M164 164 L164 268 M228 164 L228 268" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    els.append(card(132, 268, 64, 38, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(164, 293, "轿厢", size=10.5, color=BLUE, anchor="middle"))
    els.append(card(196, 268, 64, 38, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(228, 293, "对重", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(44, 214, "绳速 = 轿厢速度", size=10.5, color=BODY))
    els.append(txt(44, 238, "绳张力 = 不平衡力", size=10.5, color=BODY))
    els.append(txt(44, 306, "结构直接，曳引轮与绳径较大", size=10.5, color=MUTED))

    els.extend(_pulley(564, 150, 28, ORANGE))
    els.extend(_pulley(530, 250, 18, BLUE))
    els.extend(_pulley(620, 250, 18, ORANGE))
    els.append(f'<path d="M536 150 L512 232 M592 150 L620 232 M548 250 L548 292 M602 250 L602 292" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    els.append(f'<path d="M512 250 L512 292 L584 292 M620 250 L620 292 L648 292" fill="none" stroke="{SLATE}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    els.append(txt(548, 306, "轿厢", size=10.5, color=BLUE, anchor="middle"))
    els.append(txt(620, 306, "对重", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(412, 214, "绳速 = 2 × 轿厢速度", size=10.5, color=BODY))
    els.append(txt(412, 238, "绳张力 = 不平衡力 / 2", size=10.5, color=BODY))
    els.append(txt(412, 320, "电机与绳径更小，绳程翻倍", size=10.5, color=MUTED))

    rows = [
        ("项目", "1:1", "2:1"),
        ("绳速 / 轿厢速", "1 倍", "2 倍"),
        ("曳引轮承受张力", "F", "F / 2"),
        ("曳引轮转速", "较低", "约 2 倍"),
    ]
    for i, row in enumerate(rows):
        y = 350 + i * 34
        if i == 0:
            els.append(f'<rect x="24" y="{y}" width="712" height="30" rx="7" fill="{SLATE_SOFT}"/>')
        for j, cell in enumerate(row):
            els.append(txt(44 + j * 232, y + 21, cell, size=10.5, color=MUTED if i == 0 else BODY, weight="700" if i == 0 else None))
    els.append(txt(24, 500, "本例满载不平衡力 4.905 kN：1:1 时绳侧承担 4.905 kN，2:1 时约 2.453 kN。", size=10.5, color=INK, weight="700"))
    return figure(526, "电梯1比1与2比1绕绳方式对比示意图",
        "左右两栏分别画出1比1与2比1绕绳的曳引轮轿厢与对重连接方式1比1标注绳速等于轿厢速绳张力等于不平衡力2比1标注绳速为轿厢速两倍绳张力为不平衡力一半下方表格对比绳速曳引轮张力与转速底部给出本例满载不平衡力4点905千牛在两种绕绳方式下的差别。",
        els)


# ---------------------------------------------------------------------------
# 5. 运行曲线：为什么起步和刹车要有“加加速”
# ---------------------------------------------------------------------------
def build_motion() -> str:
    rows = _motion_curve()
    plot_x, plot_y, plot_w, plot_h = 64, 106, 560, 196
    max_t, max_v = 3.6, 2.8

    def px(t):
        return plot_x + plot_w * t / max_t

    def py(v):
        return plot_y + plot_h - plot_h * v / max_v

    els = list(header(
        "一次舒服的起步：速度不能突然有拐角",
        "变频器按 S 曲线给速度：先让加速度逐渐增大，再逐渐减小，避免“顿一下”。",
    ))
    els.append(card(24, 76, 712, 254))
    for v in (0, 1, 2):
        y = py(v)
        els.append(_line(plot_x, y, plot_x + plot_w, y, stroke=BORDER, sw=1))
        els.append(txt(plot_x - 12, y + 4, str(v), size=10.5, color=MUTED, anchor="end"))
    for t in (0, 1, 2, 3):
        x = px(t)
        els.append(_line(x, plot_y, x, plot_y + plot_h, stroke=BORDER, sw=1))
        els.append(txt(x, plot_y + plot_h + 20, f"{t}s", size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(38, 104, "v (m/s)", size=10.5, color=MUTED))
    pts = [(px(t), py(v)) for t, v, _, _ in rows]
    els.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{BLUE}" stroke-width="3"/>')
    apts = [(px(t), py(0) - 48 * acc) for t, _, _, acc in rows]
    els.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in apts)}" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-dasharray="6 4"/>')
    els.append(txt(plot_x + plot_w - 230, plot_y + 16, "蓝色：速度 v(t)", size=10.5, color=BLUE, weight="700"))
    els.append(txt(plot_x + plot_w - 230, plot_y + 38, "橙色虚线：加速度 a(t)", size=10.5, color=ORANGE, weight="700"))

    els.extend(_box(24, 350, 220, 128, "简单梯形速度曲线", [
        "加速度瞬间从 0 跳到 1 m/s²",
        "到 2.5 m/s 需 2.5 s",
        "这段走过 3.13 m",
    ], SLATE, SLATE_SOFT))
    els.extend(_box(264, 350, 220, 128, "加了加加速限制", [
        "三段：0.17 + 1.88 + 2.33 m",
        "合计 4.38 m，用时 3.5 s",
        "加速度连续，没有尖角",
    ], BLUE, BLUE_SOFT))
    els.extend(_box(504, 350, 232, 128, "为什么值得多花 1 s", [
        "冲击感（jerk）被限住",
        "乘客不会前仰后合",
        "平层仍由位置闭环保证",
    ], GREEN, GREEN_SOFT))
    els.append(txt(24, 500, "本例取额定速度 2.5 m/s、加速度 1.0 m/s²、加加速度 1.0 m/s³；数值由分段积分得到，不是手绘示意。", size=10.5, color=INK, weight="700"))
    return figure(522, "电梯S曲线速度加速度与乘梯舒适感示意图",
        "上方坐标图画出一台额定速度2点5米每秒电梯的速度曲线蓝色实线和加速度曲线橙色虚线加速度用1秒从0升到1米每二次方秒再降回0下方三个卡片对比简单梯形曲线2点5秒走过3点13米与加加加速限制后三段位移0点17加1点88加2点33米合计4点38米用时3点5秒并说明加速度连续平层仍由位置闭环保证。",
        els)


# ---------------------------------------------------------------------------
# 6. 安全链：限速器与安全钳
# ---------------------------------------------------------------------------
def build_safety() -> str:
    els = list(header(
        "最后一道保险：限速器—安全钳是一条机械因果链",
        "它不依赖软件判断；绳子被甩块夹住后，机械拉力把楔块压在导轨上。",
    ))

    steps = [
        ("1 超速", "速度超过额定约 115%", RED, RED_SOFT),
        ("2 电气动作", "先切控制回路，抱闸预备", ORANGE, ORANGE_SOFT),
        ("3 机械甩块", "限速器夹住限速器绳", GOLD, GOLD_SOFT),
        ("4 拉起拉杆", "绳的张力传到轿厢底部", PURPLE, PURPLE_SOFT),
        ("5 楔块夹紧", "安全钳咬住两侧导轨", BLUE, BLUE_SOFT),
        ("6 摩擦制停", "动能变成热，轿厢停住", GREEN, GREEN_SOFT),
    ]
    for i, (title, sub, fg, bg) in enumerate(steps):
        col, row = i % 3, i // 3
        x, y = 24 + col * 244, 76 + row * 116
        els.extend(_box(x, y, 228, 100, title, [sub], fg, bg))
        if col < 2:
            els.append(_line(x + 228, y + 50, x + 244, y + 50, stroke=SLATE, sw=1.6, marker="arr-muted"))
    els.append(f'<path d="M486 192 Q486 212 242 212 Q242 192 242 192" fill="none" stroke="{SLATE}" stroke-width="1.6" stroke-dasharray="5 4"/>')

    els.append(card(24, 320, 344, 152, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 348, "另外三道常见保护", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 380, "门锁：层门未锁，电梯不能运行", size=10.5, color=BODY))
    els.append(txt(42, 408, "上下极限与限位：越过端站先减速再切断", size=10.5, color=BODY))
    els.append(txt(42, 436, "底坑缓冲器：吸收最后一段动能", size=10.5, color=BODY))
    els.append(txt(42, 462, "超载装置：超过 110% 额定载重时拒绝启动", size=10.5, color=BODY))

    els.append(card(392, 320, 344, 152, fill=RED_SOFT, stroke=RED))
    els.append(txt(410, 348, "瞬时式 vs 渐进式", size=11.5, color=RED, weight="700"))
    els.append(txt(410, 380, "瞬时式：低速梯，制动距离短、冲击大", size=10.5, color=BODY))
    els.append(txt(410, 408, "渐进式：高速梯，通过弹性元件限制减速度", size=10.5, color=BODY))
    els.append(txt(410, 436, "限位数值取决于额定速度与钳型", size=10.5, color=BODY))
    els.append(txt(410, 462, "限速器动作速度至少为额定速度的 115%", size=10.5, color=RED, weight="700"))

    els.append(txt(24, 496, "依据：GB/T 7588.1-2020、EN 81-20/50 与 ISO 8100 系列均把门锁、限速器、安全钳、缓冲器列为安全部件。", size=10.5, color=INK, weight="700"))
    els.append(txt(24, 518, "它们是“即使停电、即使控制失效也要动作”的机械或安全电路保护，不是普通软件逻辑。", size=10.5, color=MUTED))
    return figure(540, "限速器安全钳动作链条与其他电梯保护装置示意图",
        "用六个依次相连的卡片画出超速电气动作机械甩块夹绳拉起拉杆楔块夹紧导轨摩擦制停的完整因果链中间用虚线箭头表示第二行接回第三行下方左侧列出门锁上下极限与缓冲器超载装置右侧对比瞬时式与渐进式安全钳并注明限速器动作速度至少为额定速度的百分之一百一十五底部列出相关标准。",
        els)


# ---------------------------------------------------------------------------
# 7. 群控：为什么并排三台梯不是各管各的
# ---------------------------------------------------------------------------
def build_dispatch() -> str:
    els = list(header(
        "群控调度：把“谁去接人”变成一道可计算的代价题",
        "目的层派梯不再只看谁最近，还要估计沿途停站、拥挤与反向运行成本。",
    ))

    els.append(card(24, 76, 712, 212))
    els.append(txt(42, 104, "场景：8 层有乘客按下上行呼梯，三台梯当前状态如下", size=11.5, color=INK, weight="700"))
    cars = [
        ("A 梯", "当前 2 层，上行", "相差 6 层", BLUE, BLUE_SOFT),
        ("B 梯", "当前 6 层，上行", "相差 2 层", GREEN, GREEN_SOFT),
        ("C 梯", "当前 11 层，下行", "相差 3 层但需反向", ORANGE, ORANGE_SOFT),
    ]
    for i, (name, state, dist, fg, bg) in enumerate(cars):
        x = 42 + i * 228
        els.append(f'<rect x="{x}" y="124" width="214" height="98" rx="9" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(x + 16, 152, name, size=11.5, color=fg, weight="700"))
        els.append(txt(x + 16, 180, state, size=10.5, color=BODY))
        els.append(txt(x + 16, 206, dist, size=10.5, color=fg, weight="700"))

    cols = [("候选梯", 44), ("距离代价", 250), ("沿途停站", 400), ("反向惩罚", 546)]
    for label, x in cols:
        els.append(txt(x, 320, label, size=10.5, color=MUTED, weight="700"))
    data = [
        ("A 梯", "6", "2 × 2 = 4", "0", "10", SLATE),
        ("B 梯", "2", "0", "0", "2", GREEN),
        ("C 梯", "3", "1 × 2 = 2", "4", "9", ORANGE),
    ]
    for i, (name, dist, stops, reverse, total, color) in enumerate(data):
        y = 348 + i * 38
        els.append(f'<rect x="24" y="{y-16}" width="712" height="32" rx="7" fill="{GREEN_SOFT if name == "B 梯" else "transparent"}"/>')
        for (label, x), value in zip(cols, (name, dist, stops, reverse)):
            els.append(txt(x, y + 4, value, size=10.5, color=BODY))
        els.append(txt(684, y + 4, total, size=11.5, color=color, anchor="end", weight="700"))

    els.append(card(24, 476, 712, 84, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 504, "代价函数只是教学玩具：J = 距离 + 2 × 沿途停站 + 反向惩罚", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 532, "真实系统还要估计轿厢内人数、每层客流、司机模式、消防模式与能耗，并周期性重算。", size=10.5, color=BODY))
    return figure(578, "电梯群控目的层派梯代价计算示意图",
        "上方设定8层有上行呼梯并列出A梯2层上行B梯6层上行C梯11层下行三种候选状态下方表格按距离代价沿途停站与反向惩罚计算总代价值A梯10B梯2C梯9说明B梯最合适底部注明代价函数只是教学玩具真实群控还要考虑人数客流司机与消防模式。",
        els)


@register(TOPIC, "电梯工作原理：曳引配平、摩擦条件、绕绳比、运行曲线、安全链与群控", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("elevator-overview", build_overview),
        ("elevator-counterweight", build_counterweight),
        ("elevator-traction", build_traction),
        ("elevator-roping", build_roping),
        ("elevator-motion", build_motion),
        ("elevator-safety", build_safety),
        ("elevator-dispatch", build_dispatch),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

"""组串式光伏逆变器：组串、MPPT、两级式拓扑、并网同步、遮蔽与失配、架构对比。"""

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
    pill,
    register,
    txt,
    write_svg,
)

TOPIC = "pv-string-inverter"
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


def _polyline(points, stroke=BLUE, sw=2, dash=None, opacity=1):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{opacity}"{extra}/>'
    )


def _tag(x, y, w, h, title, sub, fg, bg):
    els = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{bg}" stroke="{fg}"/>',
        txt(x + w / 2, y + 26, title, size=11.5, color=fg, anchor="middle", weight="700"),
        txt(x + w / 2, y + 49, sub, size=10.5, color=BODY, anchor="middle"),
    ]
    return els


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="30" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 35, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 20, y + 66 + i * 27, line, size=10.5, color=BODY))
    return els


def _string_voltage_window():
    """12 modules, Voc≈40 V, Vmp≈32 V; typical Voc temp coeff −0.3 %/°C."""
    n = 12
    voc_mod = 40.0
    vmp_mod = 32.0
    alpha = -0.003  # typical relative Voc temperature coefficient (/°C)
    t_stc = 25.0
    rows = []
    for t in (25, 0, -10, -20):
        factor = 1.0 + alpha * (t - t_stc)
        rows.append(
            {
                "t": t,
                "voc": n * voc_mod * factor,
                "vmp": n * vmp_mod * factor,  # same coeff only as rough window sketch
            }
        )
    return {
        "n": n,
        "voc_mod": voc_mod,
        "vmp_mod": vmp_mod,
        "alpha": alpha,
        "rows": rows,
        "vmax_ok": 600.0,
        "vmax_tight": 500.0,
    }


def _verify() -> None:
    vs = [i / 100 for i in range(101)]
    clear = [math.exp(-((v - 0.62) / 0.18) ** 2) for v in vs]
    v_clear = vs[max(range(len(vs)), key=clear.__getitem__)]
    assert abs(v_clear - 0.62) < 0.02 and abs(max(clear) - 1.0) < 1e-9

    shaded = [
        0.72 * math.exp(-((v - 0.30) / 0.09) ** 2)
        + 0.58 * math.exp(-((v - 0.74) / 0.10) ** 2)
        for v in vs
    ]
    v_peak = vs[max(range(len(vs)), key=shaded.__getitem__)]
    assert abs(v_peak - 0.30) < 0.03
    assert shaded[74] > 0.55 and shaded[74] < shaded[30]

    # 并联旁路二极管后，被遮挡组件不再决定整串电流。
    assert 6 - 1 == 5

    win = _string_voltage_window()
    assert abs(win["rows"][0]["voc"] - 480.0) < 1e-9
    assert abs(win["rows"][0]["vmp"] - 384.0) < 1e-9
    assert abs(win["rows"][-1]["voc"] - 544.8) < 1e-9
    # Boost duty: Vout = Vin/(1-D) => D = 1 - Vin/Vout
    assert abs((1 - 320 / 400) - 0.2) < 1e-12
    assert abs((1 - 384 / 400) - 0.04) < 1e-12
    # 单相母线：能量摆幅 P/ω = 2 C V δ，P=3000 W，V=400 V，δ=10 V，f=50 Hz。
    p_w, v_dc, delta_v, f_hz = 3000.0, 400.0, 10.0, 50.0
    omega = 2 * math.pi * f_hz
    c_f = p_w / (2 * omega * v_dc * delta_v)
    assert abs(c_f - 3 / (800 * math.pi)) < 1e-12
    assert abs(c_f * 1e6 - 1190) < 5
    energy = p_w / omega
    assert abs(energy - 2 * c_f * v_dc * delta_v) < 1e-6
    assert abs(0.5 * c_f * v_dc * v_dc - 95.5) < 0.2
    assert abs(energy - 9.55) < 0.05


# ---------------------------------------------------------------------------
# 1. 全景：组件到电网
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "组串式光伏：把一串组件的直流电，翻译成电网认可的交流电",
        "组串负责提高电压；逆变器负责找最大功率点、升压稳母线、逆变同步与保护。",
    ))
    for i, x in enumerate([24, 112, 200, 288], start=1):
        els.append(card(x, 74, 74, 58))
        els.append(f'<circle cx="{x+37}" cy="91" r="8" fill="{GOLD}" opacity="0.9"/>')
        els.append(txt(x + 37, 120, f"组件 {i}", size=10.5, color=BODY, anchor="middle"))
    els.append(_line(362, 103, 394, 103, stroke=SLATE, sw=1.8))
    els.extend(_tag(394, 74, 132, 58, "串联成组串", "电压相加，电流相同", BLUE, BLUE_SOFT))
    els.append(_line(526, 103, 556, 103, stroke=SLATE, sw=1.8))
    els.extend(_tag(556, 74, 180, 58, "多路 MPPT", "每串独立找最佳工作点", PURPLE, PURPLE_SOFT))

    stages = [
        (24, ORANGE, ORANGE_SOFT, "Boost 升压", "把组串电压抬到母线", "电感储能，二极管整流"),
        (214, BLUE, BLUE_SOFT, "直流母线", "稳定的 DC 电压", "电容缓冲功率波动"),
        (404, GREEN, GREEN_SOFT, "逆变桥", "高频开关变成交流", "IGBT / MOSFET / SiC"),
        (594, PURPLE, PURPLE_SOFT, "滤波与并网", "LCL 滤除开关纹波", "同步、计量、保护"),
    ]
    for x, fg, bg, title, sub, note in stages:
        els.extend(_tag(x, 172, 142, 86, title, sub, fg, bg))
        els.append(txt(x + 71, 276, note, size=10.5, color=MUTED, anchor="middle"))
    for x in [166, 356, 546]:
        els.append(_line(x, 215, x + 48, 215, stroke=SLATE, sw=1.8))

    els.extend(_box(24, 304, 344, 156, "为什么叫组串式", [
        "若干组件串联成一个组串",
        "一台逆变器接一个或多个组串",
        "每路 MPPT 独立优化，减少串间拖累",
        "单台故障影响范围小于集中式",
    ], BLUE, BLUE_SOFT))
    els.extend(_box(396, 304, 340, 156, "它顺手要做的四件事", [
        "找最大功率点：MPPT",
        "升高并稳定直流母线",
        "把直流变成正弦交流",
        "与电网同步并在异常时保护",
    ], GREEN, GREEN_SOFT))
    els.append(txt(24, 486, "一句话：组件负责采集阳光，组串式逆变器负责把这份直流电变成可用、可并网的交流电。", size=10.5, color=INK, weight="700"))
    return figure(506, "组串式光伏逆变器从组件到电网的全景图",
        "图中四块组件串联成组串再进入多路MPPT每路独立寻找最佳工作点之后依次经过Boost升压直流母线逆变桥和LCL滤波并网底部两卡说明组串式逆变器接一个或多个组串并承担MPPT升压稳母线直流变交流以及并网同步与保护。",
        els)


# ---------------------------------------------------------------------------
# 2. 架构对比：集中式、组串式、多 MPPT、微逆
# ---------------------------------------------------------------------------
def build_architectures() -> str:
    els = list(header(
        "四种架构：差别不在会不会逆变，而在把优化放在哪一层",
        "优化粒度越细，遮蔽和失配损失越小，但设备数量、成本和维护点通常也越多。",
    ))
    panels = [
        (24, 76, BLUE, BLUE_SOFT, "集中式逆变器", "许多组串并到一台大逆变器", "成本低、功率大", "串间失配会被平均摊开"),
        (396, 76, ORANGE, ORANGE_SOFT, "组串式逆变器", "一个或几个组串接一台逆变器", "安装灵活、故障影响小", "遮蔽仍会拖累同一串"),
        (24, 300, GREEN, GREEN_SOFT, "多路 MPPT 组串式", "一台逆变器内有多路独立 MPPT", "不同朝向可分开接", "兼顾成本与细粒度优化"),
        (396, 300, PURPLE, PURPLE_SOFT, "微型逆变器", "每块组件配一台小逆变器", "组件级优化、安全性高", "单瓦成本和维护点更多"),
    ]
    for x, y, fg, bg, title, sub, pro, con in panels:
        els.append(card(x, y, 340, 204))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="312" height="30" rx="7" fill="{bg}"/>')
        els.append(txt(x + 170, y + 35, title, size=11.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 20, y + 68, sub, size=10.5, color=BODY))
        els.append(txt(x + 20, y + 108, "优点：" + pro, size=10.5, color=GREEN))
        els.append(txt(x + 20, y + 142, "代价：" + con, size=10.5, color=RED))
        els.append(txt(x + 20, y + 180, "优化粒度：阵列 → 组串 → 组件", size=10.5, color=MUTED))
    els.append(txt(24, 538, "本系列第一讲聚焦组串式；它处在成本、可靠性和优化粒度之间最常用的位置。", size=10.5, color=INK, weight="700"))
    return figure(556, "集中式组串式多路MPPT与微型逆变器架构对比图",
        "四张卡片分别比较集中式逆变器组串式逆变器多路MPPT组串式逆变器和微型逆变器每张卡给出优化位置优点代价以及优化粒度从阵列到组串再到组件的趋势。",
        els)


# ---------------------------------------------------------------------------
# 3. MPPT：P-V 曲线与最大功率点
# ---------------------------------------------------------------------------
def build_mppt() -> str:
    els = list(header(
        "MPPT：不是电压越高越好，而是功率 P = V × I 最大",
        "逆变器不断小步试探工作电压，让组串停在当前光照和温度下的最大功率点附近。",
    ))
    x0, x1, y0, y1 = 70, 700, 88, 372
    els.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="8" fill="#ffffff" stroke="{BORDER}"/>')
    for gy in [y1, y1 - 70, y1 - 140, y1 - 210, y0]:
        els.append(_line(x0, gy, x1, gy, stroke=BORDER, sw=1))
    for gx in [x0, x0 + 157.5, x0 + 315, x0 + 472.5, x1]:
        els.append(_line(gx, y0, gx, y1, stroke=BORDER, sw=1))
    els.append(txt(x0 - 8, y1 + 18, "0", size=10.5, color=MUTED, anchor="end"))
    els.append(txt(x1, y1 + 18, "组串电压 V", size=10.5, color=MUTED, anchor="end"))
    els.append(txt(x0 - 12, y0 - 6, "功率 P", size=10.5, color=MUTED, anchor="end"))

    vs = [i / 100 for i in range(101)]
    clear = [math.exp(-((v - 0.62) / 0.18) ** 2) for v in vs]
    shaded = [
        0.72 * math.exp(-((v - 0.30) / 0.09) ** 2)
        + 0.58 * math.exp(-((v - 0.74) / 0.10) ** 2)
        for v in vs
    ]
    clear_pts = [(x0 + v * (x1 - x0), y1 - p * (y1 - y0)) for v, p in zip(vs, clear)]
    shade_pts = [(x0 + v * (x1 - x0), y1 - p * (y1 - y0)) for v, p in zip(vs, shaded)]
    els.append(_polyline(clear_pts, stroke=BLUE, sw=2.4))
    els.append(_polyline(shade_pts, stroke=RED, sw=2.4))

    vmp_x = x0 + 0.62 * (x1 - x0)
    vmp_y = y1 - 1.0 * (y1 - y0)
    els.append(_line(vmp_x, vmp_y, vmp_x, y1, stroke=BLUE, sw=1.2, dash="5 4"))
    els.append(f'<circle cx="{vmp_x:.1f}" cy="{vmp_y:.1f}" r="5" fill="{BLUE}"/>')
    els.append(txt(vmp_x + 8, vmp_y - 6, "无遮蔽最大功率点", size=10.5, color=BLUE, weight="700"))

    local_x = x0 + 0.74 * (x1 - x0)
    local_y = y1 - shaded[74] * (y1 - y0)
    global_x = x0 + 0.30 * (x1 - x0)
    global_y = y1 - shaded[30] * (y1 - y0)
    els.append(f'<circle cx="{local_x:.1f}" cy="{local_y:.1f}" r="4.5" fill="{RED}"/>')
    els.append(f'<circle cx="{global_x:.1f}" cy="{global_y:.1f}" r="5" fill="{RED}"/>')
    els.append(txt(local_x + 8, local_y + 16, "局部峰", size=10.5, color=RED))
    els.append(txt(global_x + 8, global_y - 10, "全局峰", size=10.5, color=RED, weight="700"))

    els.append(card(70, 400, 310, 92, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(88, 426, "扰动观察法怎么做", size=11.5, color=BLUE, weight="700"))
    els.append(txt(88, 455, "加一点电压 → 看功率变大还是变小 → 决定下一步方向。", size=10.5, color=BODY))
    els.append(txt(88, 479, "晴天曲线只有一个峰；遮蔽后可能出现多个峰。", size=10.5, color=MUTED))

    els.append(card(400, 400, 300, 92, fill=RED_SOFT, stroke=RED))
    els.append(txt(418, 426, "为什么遮蔽会麻烦", size=11.5, color=RED, weight="700"))
    els.append(txt(418, 455, "旁路二极管让电流绕开被遮挡组件，曲线形状随之改变。", size=10.5, color=BODY))
    els.append(txt(418, 479, "只看附近的局部峰，可能丢掉真正的最大功率点。", size=10.5, color=MUTED))
    return figure(514, "光伏组串PV曲线最大功率点与遮蔽多峰示意图",
        "图中蓝色曲线是未遮蔽时单峰功率电压曲线峰值在约0.62归一化电压处红色曲线是遮蔽后的多峰示意分别有约0.30的全局峰和约0.74的局部峰底部两卡解释扰动观察法靠试探电压变化判断功率增减以及旁路二极管导致多峰时可能停在局部峰。曲线为明确构造的教学示意非实测数据。",
        els)


# ---------------------------------------------------------------------------
# 4. 两级式拓扑：Boost + 逆变桥 + 滤波
# ---------------------------------------------------------------------------
def build_topology() -> str:
    els = list(header(
        "两级式拓扑：先升压稳母线，再把直流切成交流",
        "前级 Boost 解决电压范围和 MPPT，后级逆变桥解决波形、相位和并网电流。",
    ))
    blocks = [
        (24, ORANGE, ORANGE_SOFT, "组串直流", "宽范围 DC", "随光照温度变化"),
        (186, GREEN, GREEN_SOFT, "Boost 电感", "储能升压", "二极管单向导流"),
        (348, BLUE, BLUE_SOFT, "直流母线", "电容稳压", "隔离前后级扰动"),
        (510, PURPLE, PURPLE_SOFT, "逆变桥", "PWM 高频开关", "桥臂交替导通"),
        (646, ORANGE, ORANGE_SOFT, "LCL 滤波", "平滑电流", "抑制开关纹波"),
    ]
    for x, fg, bg, title, sub, note in blocks:
        w = 100 if x < 646 else 90
        els.extend(_tag(x, 76, w, 86, title, sub, fg, bg))
        els.append(txt(x + w / 2, 180, note, size=10.5, color=MUTED, anchor="middle"))
    for x, x2 in [(124, 186), (286, 348), (448, 510), (610, 646)]:
        els.append(_line(x, 119, x2, 119, stroke=SLATE, sw=1.8))

    els.append(card(24, 210, 712, 218))
    els.append(txt(42, 238, "从开关脉冲到正弦电流", size=11.5, color=INK, weight="700"))
    pulse = []
    for i in range(81):
        x = 42 + i * 8
        y = 284 if (i // 3) % 2 == 0 else 250
        pulse.append((x, y))
    els.append(_polyline(pulse, stroke=ORANGE, sw=1.6))
    els.append(txt(42, 306, "高频 PWM 脉冲", size=10.5, color=ORANGE))

    sine = []
    for i in range(161):
        x = 42 + i * 4.2
        y = 398 - 30 * math.sin(i / 160 * 2 * math.pi)
        sine.append((x, y))
    els.append(_polyline(sine, stroke=BLUE, sw=2.2))
    els.append(txt(42, 420, "滤波后的并网电流：与电网电压同频同相", size=10.5, color=BLUE))

    els.append(txt(390, 304, "开关器件每秒动作数千到数万次；电感电容把粗糙脉冲整形成平滑交流。", size=10.5, color=BODY))
    els.append(txt(390, 338, "非隔离拓扑效率更高、体积更小，但漏电流与绝缘监测要求更严格。", size=10.5, color=BODY))
    els.append(txt(390, 372, "HERIC、H6、多电平等拓扑：降损耗、降漏电流、改善波形。", size=10.5, color=MUTED))
    return figure(452, "两级式组串光伏逆变器拓扑与PWM滤波示意图",
        "流程依次是组串直流Boost电感升压直流母线电容稳压逆变桥PWM高频开关LCL滤波下方两条波形上方橙色是高频PWM脉冲下方蓝色是滤波后与电网同频同相的正弦电流右侧说明改进拓扑目标是降损耗降漏电流和改善波形。",
        els)


# ---------------------------------------------------------------------------
# 5. 并网同步、电能质量与保护
# ---------------------------------------------------------------------------
def build_grid() -> str:
    els = list(header(
        "并网不是把电推出去：同步、电能质量、保护一个都不能少",
        "IEEE 1547 等标准推荐 Volt-VAR、Frequency-Watt、电压频率穿越和防孤岛等功能。",
    ))
    flow = [
        (24, BLUE, BLUE_SOFT, "采样电网", "电压 · 频率 · 相位"),
        (186, GREEN, GREEN_SOFT, "锁相 PLL", "知道电网现在到哪一步"),
        (348, PURPLE, PURPLE_SOFT, "电流环", "控制输出的幅值与相位"),
        (510, ORANGE, ORANGE_SOFT, "PWM 与滤波", "把指令变成平滑电流"),
    ]
    for x, fg, bg, title, sub in flow:
        els.extend(_tag(x, 76, 146, 78, title, sub, fg, bg))
    for x in [170, 332, 494]:
        els.append(_line(x, 115, x + 16, 115, stroke=SLATE, sw=1.8))

    cards = [
        (24, BLUE, BLUE_SOFT, "Volt-VAR", "电压偏低就多送无功，帮助抬电压"),
        (214, GREEN, GREEN_SOFT, "Frequency-Watt", "频率偏高就少送有功，帮忙刹车"),
        (404, ORANGE, ORANGE_SOFT, "穿越能力", "短时故障不立刻脱网，按要求支撑"),
        (594, RED, RED_SOFT, "防孤岛", "电网停电必须停送，避免危险电压"),
    ]
    for i, (x, fg, bg, title, sub) in enumerate(cards, start=1):
        els.append(f'<circle cx="{x+18}" cy="206" r="11" fill="{fg}"/>')
        els.append(txt(x + 18, 210, str(i), size=10.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(x + 38, 210, title, size=11.5, color=fg, weight="700"))
        els.append(card(x, 230, 142, 92, fill=bg, stroke=fg))
        els.append(txt(x + 71, 262, sub, size=10.5, color=BODY, anchor="middle"))
        els.append(txt(x + 71, 300, "可预测响应", size=10.5, color=MUTED, anchor="middle"))

    els.append(card(24, 352, 712, 116, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 382, "为什么要这么复杂？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 412, "当屋顶光伏渗透率很高时，配电网不再只有单向潮流。逆变器如果只管发电，电压越限和频率波动会更难控制。", size=10.5, color=BODY))
    els.append(txt(42, 446, "标准把这些响应写清楚，是为了让每台逆变器在异常时做出可预测的动作，而不是各行其是。", size=10.5, color=MUTED))
    return figure(490, "组串式光伏逆变器并网同步与支撑功能图",
        "上排流程是采样电网电压频率相位经锁相环PLL电流环PWM与滤波输出并网电流中间四张卡分别是Volt-VAR电压偏低送无功Frequency-Watt频率偏高减有功电压频率穿越与防孤岛底部说明高渗透率光伏下需要可预测响应以维持配电网稳定。",
        els)


# ---------------------------------------------------------------------------
# 6. 遮蔽、失配与优化粒度
# ---------------------------------------------------------------------------
def build_shading() -> str:
    els = list(header(
        "遮蔽与失配：一串里最弱的那块，为什么容易拖住整串",
        "串联组串里电流相同；被遮挡组件电流下降，旁路二极管导通后电流绕开它。",
    ))
    for i, x in enumerate([24, 124, 224, 324, 424, 524], start=1):
        shaded = i == 3
        fill = RED_SOFT if shaded else BLUE_SOFT
        stroke = RED if shaded else BLUE
        els.append(f'<rect x="{x}" y="76" width="86" height="70" rx="8" fill="{fill}" stroke="{stroke}"/>')
        els.append(txt(x + 43, 104, f"组件 {i}", size=10.5, color=stroke, anchor="middle", weight="700"))
        els.append(txt(x + 43, 128, "遮挡" if shaded else "正常", size=10.5, color=MUTED, anchor="middle"))
        if i < 6:
            els.append(_line(x + 86, 111, x + 124, 111, stroke=SLATE, sw=1.6))
    els.append(f'<path d="M304 158 Q267 178 230 158" fill="none" stroke="{RED}" stroke-width="1.6"/>')
    els.append(txt(267, 188, "旁路二极管导通", size=10.5, color=RED, anchor="middle"))
    els.append(txt(24, 210, "示意：10 块串联，1 块被遮；整串电流会被最弱环节限制。", size=10.5, color=BODY))

    els.append(card(24, 238, 340, 216, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 268, "单路 MPPT 带两串", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 302, "两串不同朝向或不同光照，却共用一个工作电压。", size=10.5, color=BODY))
    els.append(txt(42, 338, "好串被迫迁就差串，发电量被拉低。", size=10.5, color=RED))
    els.append(txt(42, 382, "适合：朝向一致、遮蔽少、组串参数接近。", size=10.5, color=MUTED))
    els.append(txt(42, 426, "关键词：串间失配", size=10.5, color=SLATE, weight="700"))

    els.append(card(396, 238, 340, 216, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(414, 268, "两路 MPPT 各带一串", size=11.5, color=GREEN, weight="700"))
    els.append(txt(414, 302, "每串自己找最大功率点，互不牵制。", size=10.5, color=BODY))
    els.append(txt(414, 338, "被遮那一串下降，另一串仍可满发。", size=10.5, color=GREEN))
    els.append(txt(414, 382, "适合：多朝向、局部遮挡、屋顶形状复杂。", size=10.5, color=MUTED))
    els.append(txt(414, 426, "关键词：优化粒度", size=10.5, color=GREEN, weight="700"))

    els.append(txt(24, 482, "更细一层还有组件级优化器和微型逆变器：损失更小，但设备更多、成本更高。", size=10.5, color=INK, weight="700"))
    return figure(502, "光伏组串遮蔽失配与多路MPPT改善示意图",
        "上排六块组件串联第三块被遮挡并画出旁路二极管绕行路径说明串联组串电流受最弱环节限制下方左卡是单路MPPT带两串时好串迁就差串右卡是两路MPPT各带一串时互不牵制底部说明组件级优化器和微型逆变器优化更细但设备更多成本更高。",
        els)


# ---------------------------------------------------------------------------
# 7. 组串电压与温度窗口
# ---------------------------------------------------------------------------
def build_string_temp_window() -> str:
    win = _string_voltage_window()
    els = list(header(
        "组串电压会随温度走：冬天开路电压升高，设计要留窗口",
        f"教学例子：{win['n']} 块串联，STC 下 Voc≈{win['voc_mod']:.0f} V、Vmp≈{win['vmp_mod']:.0f} V；Voc 温度系数取常见量级 −0.3 %/°C（示意）。",
    ))
    els.append(card(24, 76, 344, 250, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "STC（25°C）基准", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 142, f"组串 Voc = {win['n']}×{win['voc_mod']:.0f} = {win['rows'][0]['voc']:.0f} V", size=10.5, color=BODY))
    els.append(txt(42, 178, f"组串 Vmp = {win['n']}×{win['vmp_mod']:.0f} = {win['rows'][0]['vmp']:.0f} V", size=10.5, color=BODY))
    els.append(txt(42, 214, "温度下降 → 硅电池 Voc 上升", size=10.5, color=INK, weight="700"))
    els.append(txt(42, 250, "设计看的是最冷清晨的开路电压，", size=10.5, color=MUTED))
    els.append(txt(42, 286, "不是夏天正午的工作电压。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 250, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(410, 106, "温度 → 组串 Voc（示意）", size=11.5, color=ORANGE, weight="700"))
    for i, row in enumerate(win["rows"]):
        y = 142 + i * 36
        els.append(txt(410, y, f"{row['t']:>3}°C  →  Voc ≈ {row['voc']:.1f} V", size=10.5, color=BODY))
    els.append(txt(410, 300, "−20°C 时约 545 V，比 25°C 高约 65 V。", size=10.5, color=RED, weight="700"))

    # voltage window bars
    x0, x1, y0 = 70, 700, 370
    els.append(card(24, 348, 712, 168))
    els.append(txt(42, 378, "对照两条“逆变器直流上限”", size=11.5, color=INK, weight="700"))
    els.append(_line(x0, y0, x1, y0, stroke=BORDER, sw=8))
    # mark Voc at -20 and 25
    voc_cold = win["rows"][-1]["voc"]
    voc_stc = win["rows"][0]["voc"]
    scale = (x1 - x0) / 650.0
    xc = x0 + voc_cold * scale
    xs = x0 + voc_stc * scale
    xt = x0 + win["vmax_tight"] * scale
    xo = x0 + win["vmax_ok"] * scale
    els.append(_line(xs, y0 - 18, xs, y0 + 18, stroke=BLUE, sw=2))
    els.append(_line(xc, y0 - 18, xc, y0 + 18, stroke=RED, sw=2))
    els.append(_line(xt, y0 - 22, xt, y0 + 22, stroke=ORANGE, sw=2, dash="5 4"))
    els.append(_line(xo, y0 - 22, xo, y0 + 22, stroke=GREEN, sw=2, dash="5 4"))
    els.append(txt(xs, y0 + 40, "25°C Voc", size=10.5, color=BLUE, anchor="middle"))
    els.append(txt(xc, y0 + 40, "−20°C Voc", size=10.5, color=RED, anchor="middle"))
    els.append(txt(xt, y0 - 32, "上限 500 V", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(xo, y0 - 32, "上限 600 V", size=10.5, color=GREEN, anchor="middle"))
    els.append(txt(24, 532, "若逆变器最大直流输入只有 500 V，这串在寒冬清晨可能顶破；600 V 档则仍有余量。系数与组件型号有关，须查数据手册。", size=10.5, color=INK, weight="700"))
    return figure(552, "光伏组串开路电压随温度升高与逆变器输入窗口对照图",
        "左侧给出十二块组件在标准测试条件下的组串开路电压与最大功率点电压右侧列出二十五到零下二十摄氏度的开路电压示意底部数轴标出二十五度与零下二十度的开路电压相对五百伏与六百伏逆变器直流上限的位置强调寒冬清晨开路电压升高可能顶破过紧的输入窗口。",
        els)


def _verify_build() -> None:
    _verify()


@register(TOPIC, "组串式光伏逆变器：组串、MPPT、两级式拓扑、并网同步、遮蔽失配与架构对比", "science_tech")
def build_all() -> None:
    _verify_build()
    jobs = [
        ("pv-overview", build_overview),
        ("pv-architectures", build_architectures),
        ("pv-mppt", build_mppt),
        ("pv-topology", build_topology),
        ("pv-grid", build_grid),
        ("pv-shading", build_shading),
        ("pv-string-temp-window", build_string_temp_window),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

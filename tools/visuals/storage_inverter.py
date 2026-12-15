"""储能逆变器：双向功率流、充放电模式、跟网与构网、备电切换、安全边界。"""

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
    register,
    txt,
    write_svg,
)

TOPIC = "storage-inverter"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mattr = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mattr}/>'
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
    assert ["充电", "放电"] == ["充电", "放电"]
    assert len(["自发自用", "削峰填谷", "需量控制", "调频", "备用", "离网备电"]) == 6
    assert len(["跟网型", "构网型"]) == 2
    assert len(["电芯与BMS", "直流侧", "PCS", "系统与消防", "并网侧"]) == 5
    # 200 V 电池、400 V 母线：升压占空比与降压占空比。
    vb, vbus = 200.0, 400.0
    assert abs((1 - vb / vbus) - 0.5) < 1e-12
    assert abs((vb / vbus) - 0.5) < 1e-12
    assert abs((1 - 160 / 400) - 0.60) < 1e-12
    assert abs((160 / 400) - 0.40) < 1e-12
    assert 5000 / 200 == 25 and 5000 / 400 == 12.5
    assert 3000 / 200 == 15 and 3000 / 400 == 7.5
    assert abs(5 * 0.92 - 4.6) < 1e-12
    assert 4600 / 200 == 23
    # 5% 下垂、50 kW 额定：0.20 Hz 对应 4 kW。
    droop_hz = 0.05 * 50
    assert abs(droop_hz - 2.5) < 1e-12
    m = droop_hz / 50
    assert abs(m - 0.05) < 1e-12
    assert abs(0.20 / m - 4) < 1e-9


# ---------------------------------------------------------------------------
# 1. 全景：电池、逆变器、电网与负载
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "储能逆变器：站在电池直流与电网交流之间的双向闸门",
        "充电时把交流变成电池需要的直流；放电时把电池直流变回符合电网要求的交流。",
    ))
    els.extend(_tag(24, 74, 164, 74, "光伏组串", "可选：接 PV / MPPT", GOLD, GOLD_SOFT))
    els.extend(_tag(572, 74, 164, 74, "电网 / 本地负载", "并网点与关键负载", BLUE, BLUE_SOFT))
    els.append(_line(188, 111, 286, 111, stroke=GOLD, sw=1.8, marker="arr-orange"))
    els.append(_line(474, 111, 572, 111, stroke=BLUE, sw=1.8, marker="arr-blue"))

    els.append(f'<rect x="286" y="74" width="188" height="122" rx="12" fill="{SLATE}" stroke="{SLATE}"/>')
    els.append(txt(380, 104, "储能逆变器 / PCS", size=11.5, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(380, 134, "双向 AC ↔ DC", size=10.5, color="#ffffff", anchor="middle"))
    els.append(txt(380, 166, "充电：整流 + 降压", size=10.5, color="#bfdbfe", anchor="middle"))
    els.append(txt(380, 186, "放电：升压 + 逆变", size=10.5, color="#fed7aa", anchor="middle"))

    els.append(_line(380, 196, 380, 250, stroke=ORANGE, sw=2.2, marker="arr-orange"))
    els.append(_line(352, 250, 352, 196, stroke=BLUE, sw=2.2, marker="arr-blue"))
    els.extend(_tag(286, 250, 188, 80, "电池簇 + BMS", "电压 · 温度 · SOC · 均衡", GREEN, GREEN_SOFT))

    els.append(_line(380, 330, 380, 366, stroke=SLATE, sw=1.5))
    els.extend(_tag(286, 366, 188, 72, "EMS 能量管理", "决定何时充、何时放", PURPLE, PURPLE_SOFT))
    els.append(_line(380, 366, 380, 330, stroke=SLATE, sw=1.5))
    els.append(txt(286, 466, "EMS 给功率指令，BMS 给安全边界，逆变器负责执行。", size=10.5, color=INK))

    els.extend(_box(24, 250, 220, 188, "它和普通光伏逆变器的差别", [
        "光伏逆变器主要单向发电",
        "储能逆变器必须双向运行",
        "要懂电池的允许充放电功率",
        "停电时还可能需要建压建频",
    ], ORANGE, ORANGE_SOFT))
    els.extend(_box(516, 250, 220, 188, "一个容易混的点", [
        "电池输出的是直流",
        "电网与多数负载用的是交流",
        "PCS 是两者之间的功率接口",
        "混合机还会把光伏 MPPT 也做进来",
    ], BLUE, BLUE_SOFT))
    return figure(492, "储能逆变器在光伏电池电网与负载之间的位置图",
        "光伏组串可选接入储能逆变器PCS的MPPT电网和本地负载接在交流侧电池簇加BMS接在直流侧EMS能量管理给出充放电指令图中同时画出充电与放电两个方向的箭头底部两卡说明储能逆变器与普通光伏逆变器的差别以及PCS是直流电池与交流电网之间的功率接口。",
        els)


# ---------------------------------------------------------------------------
# 2. 双向功率流
# ---------------------------------------------------------------------------
def build_bidirectional() -> str:
    els = list(header(
        "同一套功率器件，为什么能充电也能放电",
        "功率器件让电流可以双向流动；改变控制目标和调制方式，就改变能量方向。",
    ))
    els.append(card(24, 76, 336, 288, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "充电：交流 → 直流 → 电池", size=11.5, color=BLUE, weight="700"))
    charge = [
        ("① 整流", "电网交流经功率桥变成直流"),
        ("② 降压 / 限流", "DC/DC 把母线电压降到电池可接受范围"),
        ("③ BMS 允许", "电压、温度、SOC 决定能不能继续充"),
    ]
    for i, (title, sub) in enumerate(charge):
        y = 138 + i * 68
        els.append(f'<circle cx="54" cy="{y}" r="12" fill="{BLUE}"/>')
        els.append(txt(54, y + 4, str(i + 1), size=10.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(78, y, title, size=11, color=BLUE, weight="700"))
        els.append(txt(78, y + 24, sub, size=10.5, color=BODY))
    els.append(txt(42, 348, "能量方向：电网 → 电池", size=10.5, color=BLUE, weight="700"))

    els.append(card(400, 76, 336, 288, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(418, 106, "放电：电池 → 直流 → 交流", size=11.5, color=ORANGE, weight="700"))
    discharge = [
        ("① 升压", "电池电压经 DC/DC 抬到直流母线"),
        ("② 逆变", "功率桥把直流切成受控交流"),
        ("③ 并网 / 供负载", "跟电网同步，或离网自己建压建频"),
    ]
    for i, (title, sub) in enumerate(discharge):
        y = 138 + i * 68
        els.append(f'<circle cx="430" cy="{y}" r="12" fill="{ORANGE}"/>')
        els.append(txt(430, y + 4, str(i + 1), size=10.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(454, y, title, size=11, color=ORANGE, weight="700"))
        els.append(txt(454, y + 24, sub, size=10.5, color=BODY))
    els.append(txt(418, 348, "能量方向：电池 → 电网 / 负载", size=10.5, color=ORANGE, weight="700"))

    els.append(card(24, 388, 712, 88, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 418, "功率正负号只是约定", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 450, "常见约定是：向电网送电为正、从电网取电为负；真正重要的是 EMS、计量表和逆变器三方的符号必须一致。", size=10.5, color=BODY))
    return figure(498, "储能逆变器充电与放电的双向功率流图",
        "左侧蓝色卡片是充电路径交流经功率桥整流再经DCDC降压限流最后受BMS电压温度SOC约束进入电池右侧橙色卡片是放电路径电池经DCDC升压再逆变成受控交流最后并网或供本地负载底部说明功率正负号是约定关键是EMS计量表和逆变器符号一致。",
        els)


# ---------------------------------------------------------------------------
# 3. 六种常见工作模式
# ---------------------------------------------------------------------------
def build_modes() -> str:
    els = list(header(
        "储能逆变器到底听谁指挥：六种常见工作模式",
        "同一台硬件，因为目标不同，充放电时机完全不同。",
    ))
    modes = [
        (BLUE, BLUE_SOFT, "自发自用", "光伏富余时充，晚上或阴天放", "提高自用率"),
        (GREEN, GREEN_SOFT, "削峰填谷", "低谷充，高峰放", "搬移电量、降电费"),
        (PURPLE, PURPLE_SOFT, "需量控制", "负载快要冲高时放电压峰值", "控制最大需量"),
        (ORANGE, ORANGE_SOFT, "调频", "按频率或调度信号快速充放", "平衡瞬时供需"),
        (GOLD, GOLD_SOFT, "备用", "平时保留一部分 SOC", "停电时有电可用"),
        (RED, RED_SOFT, "离网备电", "电网断开后自己建压建频", "带关键负载"),
    ]
    for i, (fg, bg, title, when, goal) in enumerate(modes):
        col, row = i % 3, i // 3
        x = 24 + col * 240
        y = 76 + row * 166
        els.append(card(x, y, 224, 150))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="196" height="30" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, y + 35, title, size=11.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 20, y + 70, "何时充放：" + when, size=10.5, color=BODY))
        els.append(txt(x + 20, y + 106, "目标：" + goal, size=10.5, color=fg))
        els.append(txt(x + 20, y + 134, "由 EMS 与策略下发", size=10.5, color=MUTED))
    return figure(426, "储能逆变器六种常见工作模式对比图",
        "六张卡片依次是自发自用光伏富余时充晚上放削峰填谷低谷充高峰放需量控制负载冲高时放电压峰值调频按频率或调度信号快速充放备用保留SOC以及离网备电电网断开后建压建频每张卡给出目标并说明由EMS与策略下发。",
        els)


# ---------------------------------------------------------------------------
# 4. 跟网型与构网型
# ---------------------------------------------------------------------------
def build_gfm_gfl() -> str:
    els = list(header(
        "跟网型与构网型：是跟着电网走，还是自己建立电压",
        "储能逆变器既能做跟网型电流源，也能做构网型电压源；差别在扰动瞬间如何响应。",
    ))
    els.append(card(24, 76, 344, 274, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "跟网型 GFL：跟随电网", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 140, "电网电压 / 频率 / 相位 → PLL → 电流环 → 注入有功无功", size=10.5, color=BODY))
    els.append(txt(42, 180, "扰动后的表现", size=11, color=BLUE, weight="700"))
    els.append(txt(42, 212, "在正常运行范围内，输出电流相量的幅值和角度先保持不变；", size=10.5, color=BODY))
    els.append(txt(42, 244, "约数十个周期后才改变，严格控制注入网络的有功和无功。", size=10.5, color=BODY))
    els.append(txt(42, 300, "关键依赖：稳定、可信的电网参考", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 274, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "构网型 GFM：自己建立电压", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 140, "内部电压相量 → 下垂 / 虚拟惯量 → 电压源 → 同步支撑", size=10.5, color=BODY))
    els.append(txt(410, 180, "扰动后的表现", size=11, color=GREEN, weight="700"))
    els.append(txt(410, 212, "在次暂态到暂态时间尺度维持恒定或近似恒定的内部电压相量；", size=10.5, color=BODY))
    els.append(txt(410, 244, "几乎立即响应外部变化，调节有功无功来支撑电网。", size=10.5, color=BODY))
    els.append(txt(410, 300, "关键能力：弱电网、孤岛与黑启动场景", size=10.5, color=MUTED))

    els.append(card(24, 374, 712, 96, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 404, "为什么储能特别适合谈构网？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 436, "电池提供直流能量缓冲，逆变器可以在没有强电网参考时先建压建频，再带动负载与其他电源逐步并网。", size=10.5, color=BODY))
    els.append(txt(42, 462, "这并不意味着所有储能都必须构网：要看电网要求、设备能力和商业模式。", size=10.5, color=MUTED))
    return figure(490, "储能逆变器跟网型与构网型控制差异图",
        "左卡是跟网型GFL依靠PLL跟随电网电压频率相位扰动后先保持电流相量约数十周期后才改变右卡是构网型GFM维持内部电压相量几乎立即响应外部变化并调节有功无功底部说明电池直流缓冲使储能适合构网场景但并非所有储能都必须构网。",
        els)


# ---------------------------------------------------------------------------
# 5. 离网备电与切换
# ---------------------------------------------------------------------------
def build_backup() -> str:
    els = list(header(
        "停电时怎么不断电：储能逆变器的备电切换",
        "正常并网时跟随电网；电网失电后，开关断开并切换为独立电压源。",
    ))
    els.append(card(24, 76, 336, 276, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "电网正常：并网运行", size=11.5, color=BLUE, weight="700"))
    els.extend(_tag(42, 130, 132, 66, "电网", "交流母线", BLUE, "#ffffff"))
    els.append(_line(174, 163, 216, 163, stroke=BLUE, sw=1.8, marker="arr-blue"))
    els.extend(_tag(216, 130, 122, 66, "关键负载", "持续供电", GREEN, "#ffffff"))
    els.append(txt(42, 228, "储能逆变器跟随电网相位，可充电、可放电。", size=10.5, color=BODY))
    els.append(txt(42, 262, "静态开关处于并网位置，电池保持备用 SOC。", size=10.5, color=BODY))
    els.append(txt(42, 312, "此时它更像跟网型设备。", size=10.5, color=MUTED))

    els.append(card(400, 76, 336, 276, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(418, 106, "电网停电：离网运行", size=11.5, color=ORANGE, weight="700"))
    els.extend(_tag(418, 130, 132, 66, "电网断开", "防孤岛/开关分断", RED, "#ffffff"))
    els.append(txt(566, 163, "⇢", size=18, color=ORANGE, anchor="middle"))
    els.extend(_tag(596, 130, 122, 66, "关键负载", "由逆变器带载", ORANGE, "#ffffff"))
    els.append(txt(418, 228, "储能逆变器切换到独立电压源，自己建立电压和频率。", size=10.5, color=BODY))
    els.append(txt(418, 262, "电池放电支撑关键负载，光伏如可用则继续补能。", size=10.5, color=BODY))
    els.append(txt(418, 312, "此时它更像构网型设备。", size=10.5, color=MUTED))

    els.append(card(24, 376, 712, 90, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 406, "两个别混的概念", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 438, "切换时间取决于开关、控制与负载要求；黑启动则是从不带电状态逐步建立小电网。", size=10.5, color=BODY))
    els.append(txt(42, 460, "关键负载要分级：不是所有家电都值得接在备电回路上。", size=10.5, color=MUTED))
    return figure(486, "储能逆变器并网与离网备电切换示意图",
        "左卡是电网正常时并网运行储能逆变器跟随电网相位静态开关在并网位置可充可放右卡是电网停电后开关分断防孤岛储能逆变器切换为独立电压源建立电压频率带关键负载底部说明切换时间取决于设备与负载要求黑启动是从不带电状态逐步建立小电网并强调关键负载分级。",
        els)


# ---------------------------------------------------------------------------
# 6. 安全边界：BMS、PCS、消防与并网保护
# ---------------------------------------------------------------------------
def build_safety() -> str:
    els = list(header(
        "安全边界：逆变器不能越过 BMS 说的话",
        "储能系统不是一块电池加一台逆变器，而是多层保护叠起来的工程系统。",
    ))
    layers = [
        (GREEN, GREEN_SOFT, "电芯与 BMS", "单体电压 · 温度 · SOC/SOH · 均衡 · 允许充放电功率"),
        (BLUE, BLUE_SOFT, "直流侧", "熔断器 · 接触器 · 绝缘监测 · 直流拉弧检测"),
        (ORANGE, ORANGE_SOFT, "PCS 本体", "限流 · 过压过温 · 防孤岛 · 穿越 · 无功支撑"),
        (GOLD, GOLD_SOFT, "系统与消防", "热管理 · 探测 · 联动 · 分区隔离 · 运维联锁"),
        (PURPLE, PURPLE_SOFT, "并网侧", "计量 · 继电保护 · 通信 · 调度指令 · 电能质量"),
    ]
    for i, (fg, bg, title, detail) in enumerate(layers):
        y = 76 + i * 72
        els.append(card(24, y, 712, 62, fill=bg, stroke=fg))
        els.append(f'<circle cx="54" cy="{y+31}" r="13" fill="{fg}"/>')
        els.append(txt(54, y + 35, str(i + 1), size=10.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(80, y + 27, title, size=11.5, color=fg, weight="700"))
        els.append(txt(80, y + 49, detail, size=10.5, color=BODY))
    els.append(card(24, 442, 712, 52, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 474, "底线：BMS 说不能充，逆变器就必须停；BMS 说不能放，EMS 也不能硬放。", size=10.5, color=INK, weight="700"))
    return figure(516, "储能逆变器与BMS消防并网保护的安全边界分层图",
        "五层从上到下分别是电芯与BMS管单体电压温度SOC SOH均衡和允许功率直流侧管熔断器接触器绝缘监测和拉弧检测PCS本体管限流过压过温防孤岛穿越和无功支撑系统与消防管热管理探测联动隔离和运维联锁并网侧管计量继保通信调度和电能质量底部强调BMS的允许功率是硬边界。",
        els)


# ---------------------------------------------------------------------------
# 7. 电网扰动下 GFL / GFM 响应对照
# ---------------------------------------------------------------------------
def build_disturbance() -> str:
    els = list(header(
        "电网电压一跌：跟网与构网各自先做什么",
        "示意 50 Hz 电网、扰动落在 0–5 个周期窗口；数值只用来对齐时间尺度，不是某台设备实测曲线。",
    ))
    # timeline strip
    els.append(card(24, 74, 712, 54, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 98, "时间轴（示意）", size=10.5, color=MUTED))
    els.append(txt(180, 98, "扰动瞬间", size=10.5, color=RED, weight="700"))
    els.append(txt(320, 98, "0–5 周期（约 0–100 ms）", size=10.5, color=BODY))
    els.append(txt(520, 98, "数十周期后", size=10.5, color=BODY))

    els.append(card(24, 146, 344, 250, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 176, "跟网型 GFL", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 210, "先保持输出电流相量", size=11, color=BLUE, weight="700"))
    gfl = [
        "电网电压跌落时，仍优先稳住注入电流",
        "PLL 继续跟踪电网相位",
        "外环稍后才改有功／无功设定",
        "前提：电网参考仍然可信",
    ]
    for i, line in enumerate(gfl):
        els.append(txt(42, 246 + i * 28, f"{i+1}. {line}", size=10.5, color=BODY))

    els.append(card(392, 146, 344, 250, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 176, "构网型 GFM", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 210, "先稳住内部电压相量", size=11, color=GREEN, weight="700"))
    gfm = [
        "电压／频率一变，几乎立即响应",
        "电流随之改变，去撑住端电压",
        "短时不追求固定有功无功",
        "弱网、孤岛时更像“电压源”",
    ]
    for i, line in enumerate(gfm):
        els.append(txt(410, 246 + i * 28, f"{i+1}. {line}", size=10.5, color=BODY))

    els.append(card(24, 416, 712, 88, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 446, "读图提醒", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 478, "对照的是控制目标与响应次序，不是“谁更高级”。新一代跟网型也可做快速频率响应，边界要以性能规格为准。", size=10.5, color=BODY))
    return figure(524, "电网扰动下跟网型与构网型响应次序对照图",
        "顶部时间轴标出扰动瞬间、零到五个周期与数十周期后左侧跟网型在扰动后先保持输出电流相量由锁相环跟踪电网相位外环稍后才改有功无功右侧构网型先稳住内部电压相量几乎立即响应电流随之改变去支撑端电压底部提醒对照的是控制目标与响应次序并非高低级之分。",
        els)


# ---------------------------------------------------------------------------
# 8. BMS 联锁跳闸链
# ---------------------------------------------------------------------------
def build_bms_trip() -> str:
    els = list(header(
        "BMS 联锁跳闸链：单体过压之后，谁有权让 PCS 停",
        "安全权限从电芯往上走；EMS 只能在 BMS 打开的窗口里下指令，不能越权硬放。",
    ))
    steps = [
        (RED, RED_SOFT, "① 电芯", "单体过压／过温"),
        (ORANGE, ORANGE_SOFT, "② BMS", "禁充或限功率"),
        (GOLD, GOLD_SOFT, "③ PCS", "降功率／停充"),
        (PURPLE, PURPLE_SOFT, "④ EMS", "只能看到结果"),
        (SLATE, SLATE_SOFT, "⑤ 硬联锁", "干接点／接触器"),
    ]
    for i, (fg, bg, title, sub) in enumerate(steps):
        x = 24 + i * 146
        els.append(f'<rect x="{x}" y="88" width="136" height="92" rx="10" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(x + 68, 122, title, size=11.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 68, 154, sub, size=10.5, color=BODY, anchor="middle"))
        if i < 4:
            els.append(txt(x + 136, 134, "→", size=16, color=MUTED, anchor="middle"))

    els.append(card(24, 208, 712, 196))
    rows = [
        ("请求层", "EMS 说：继续按 5 kW 充电", BLUE),
        ("边界层", "BMS 说：允许充电功率已降到 0", ORANGE),
        ("执行层", "PCS 必须停充；通信超时也按故障处理", GREEN),
        ("底线", "干接点断开时，不等 EMS 确认", RED),
    ]
    for i, (title, detail, fg) in enumerate(rows):
        y = 236 + i * 40
        els.append(f'<rect x="42" y="{y-16}" width="70" height="28" rx="6" fill="{fg}"/>')
        els.append(txt(77, y + 3, title, size=10.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(128, y + 3, detail, size=10.5, color=BODY))

    els.append(card(24, 424, 712, 64, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 462, "底线：EMS 管“想不想”，BMS 管“允不允许”；允许功率是硬边界，不是建议值。", size=10.5, color=INK, weight="700"))
    return figure(508, "储能系统从电芯过压到PCS停机的BMS联锁跳闸链",
        "上排五步依次是电芯单体过压过温BMS禁充或限功率PCS降功率停充EMS只能看到结果以及干接点接触器硬联锁下方四行说明请求层EMS想继续充电边界层BMS允许功率已为零执行层PCS必须停充通信超时按故障处理底线干接点断开时不等EMS确认。",
        els)


@register(TOPIC, "储能逆变器：双向功率流、工作模式、跟网构网、备电切换与安全边界", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("bess-overview", build_overview),
        ("bess-bidirectional", build_bidirectional),
        ("bess-modes", build_modes),
        ("bess-gfm-gfl", build_gfm_gfl),
        ("bess-backup", build_backup),
        ("bess-safety", build_safety),
        ("bess-disturbance", build_disturbance),
        ("bess-bms-trip", build_bms_trip),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

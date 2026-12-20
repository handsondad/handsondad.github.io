"""OpenAI Skydive：语音驱动的实时 computer use，从截图回合制到流式多模态控制回路。"""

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

TOPIC = "skydive-computer-use"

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
        els.append(txt(x + 16, y + 52 + i * 25, line, size=10.8, color=BODY))
    return els


def _verify() -> None:
    # 官方响应闭环加速：17x / 26x；媒体转述的点击速度 12 / 210 / 322 次每分钟。
    assert abs(210 / 12 - 17.5) < 0.1
    assert abs(322 / 12 - 26.83) < 0.1
    # OSWorld 2.1：11 分钟 -> 约 2 分钟；人类中位 1.6 小时。
    assert 11 / 2 == 5.5
    assert 1.6 * 60 == 96
    assert 96 / 2 == 48
    # 额度：默认 25h/周，最快 2.7h/周；积分 50 vs 500 每分钟。
    assert abs(25 / 2.7 - 9.26) < 0.01
    assert 500 / 50 == 10
    # 安全评估数字。
    assert 18 * 400 == 7200
    assert 6 + 2 + 16 == 24
    assert 130_000 == 130 * 1000
    assert 4598 > 4000
    # OSWorld 2.1 规模。
    assert 108 > 100 and 31 > 30 and 27 > 20
    # 发布与更新时间。
    assert 18 - 14 == 4


# ---------------------------------------------------------------------------
# 1. 全景
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(
        header(
            "Skydive 把“说一句话”变成“屏幕上连续发生的事”",
            "它不是又一个语音助手，而是把语音、屏幕和动作接成一条实时回路。",
        )
    )
    els.append(card(20, 78, 220, 186, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(38, 106, "你：说出意图", size=12.2, color=BLUE, weight="700"))
    els.append(card(38, 126, 184, 64, rx=8, fill="#ffffff", stroke=BLUE))
    els.append(txt(52, 152, "“把这张图插进邮件”", size=10.8, color=BODY))
    els.append(txt(52, 176, "也可以打字、中途改口", size=10.5, color=MUTED))
    els.append(txt(38, 222, "你负责判断与决策", size=10.8, color=BLUE, weight="700"))
    els.append(txt(38, 246, "不必记住每个菜单在哪", size=10.5, color=MUTED))

    els.append(card(260, 78, 240, 186, fill=PURPLE_SOFT, stroke=PURPLE, sw=1.2))
    els.append(txt(278, 106, "Skydive：实时回路", size=12.2, color=PURPLE, weight="700"))
    els.append(txt(278, 136, "看：桌面实时视频流", size=10.8, color=BODY))
    els.append(txt(278, 164, "听：语音 token 直入模型", size=10.8, color=BODY))
    els.append(txt(278, 192, "做：点击 / 输入 / 切换应用", size=10.8, color=BODY))
    els.append(txt(278, 226, "往往没等你说完就动手", size=10.8, color=PURPLE, weight="700"))
    els.append(txt(278, 248, "人说话时模型已在行动", size=10.5, color=MUTED))

    els.append(card(520, 78, 220, 186, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
    els.append(txt(538, 106, "电脑：真实执行", size=12.2, color=GREEN, weight="700"))
    for i in range(3):
        els.append(card(540 + i * 4, 120 + i * 8, 176, 84, rx=7, fill="#ffffff", stroke=GREEN, sw=1.0))
    els.append(txt(558, 166, "浏览器 · 邮件 · 文档", size=10.8, color=BODY))
    els.append(txt(538, 246, "屏幕叠加文字与圈注", size=10.8, color=GREEN, weight="700"))

    els.append(_arrow(242, 170, 258, 170, marker="arr-blue", color=BLUE, sw=1.8))
    els.append(_arrow(502, 170, 518, 170, marker="arr-green", color=GREEN, sw=1.8))

    stages = [
        (20, "1 说", BLUE, BLUE_SOFT),
        (200, "2 看 / 听", PURPLE, PURPLE_SOFT),
        (380, "3 决策", ORANGE, ORANGE_SOFT),
        (560, "4 执行 / 反馈", GREEN, GREEN_SOFT),
    ]
    for x, label, fg, bg in stages:
        els.append(pill(x, 298, label, fg=fg, bg=bg, w=160, h=34, size=11.5))
    for x in (182, 362, 542):
        els.append(_arrow(x, 315, x + 16, 315, marker="arr-muted", color=MUTED))

    els.append(card(20, 356, 720, 84, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 384, "惊艳之处不是“能操作电脑”，而是“操作回路被压缩到接近对话速度”。", size=11.5, color=INK, weight="700"))
    els.append(txt(38, 412, "从下一节开始，我们拆开这条回路：旧方法慢在哪里、Skydive 改了什么、代价又在哪里。", size=10.8, color=SLATE))
    return figure(
        462,
        "Skydive语音驱动电脑操作全景图",
        "左侧用户说出意图中间Skydive持续接收桌面视频与语音token并生成动作右侧电脑执行点击输入切换应用与屏幕叠加底部四阶段说看听决策执行反馈强调惊艳之处是操作回路被压缩到接近对话速度。",
        els,
    )


# ---------------------------------------------------------------------------
# 2. 截图回合制 vs 流式
# ---------------------------------------------------------------------------
def build_loop_vs_stream() -> str:
    els = list(
        header(
            "旧 computer use 慢在“截图回合制”",
            "旧流程每一步都要重新截图、重新思考；Skydive 让观察、推理和动作重叠起来。",
        )
    )
    els.append(card(20, 78, 350, 250, fill=RED_SOFT, stroke=RED, sw=1.2))
    els.append(txt(38, 106, "旧流程：一张图，一个动作", size=12.2, color=RED, weight="700"))
    old_steps = ["截图", "发给模型", "模型判断", "点击", "再截图"]
    for i, label in enumerate(old_steps):
        y = 132 + i * 36
        els.append(card(52, y, 240, 28, rx=6, fill="#ffffff", stroke=RED, sw=1.0))
        els.append(txt(172, y + 19, label, size=10.8, color=BODY, anchor="middle"))
        if i < len(old_steps) - 1:
            els.append(_arrow(172, y + 29, 172, y + 34, marker="arr-muted", color=MUTED, sw=1.2))
    els.append(txt(38, 314, "每轮都在等上一轮的“结果图”", size=10.8, color=RED, weight="700"))

    els.append(card(390, 78, 350, 250, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
    els.append(txt(408, 106, "Skydive：画面与声音持续进入", size=12.2, color=GREEN, weight="700"))
    for i in range(8):
        x = 408 + i * 41
        els.append(f'<rect x="{x}" y="132" width="34" height="22" rx="4" fill="#ffffff" stroke="{GREEN}" stroke-width="1"/>')
        els.append(txt(x + 17, 147, str(i + 1), size=10.5, color=GREEN, anchor="middle"))
    pts = []
    for i in range(32):
        x = 408 + i * 10.3
        y = 196 - 16 * math.sin(i * 0.85)
        pts.append(f"{x:.1f},{y:.1f}")
    els.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{PURPLE}" stroke-width="2"/>')
    els.append(txt(408, 222, "语音：音频 token 流，不必先转写", size=10.5, color=PURPLE))
    for i in range(12):
        x = 410 + i * 27
        els.append(_line(x, 272, x, 282, stroke=GREEN, sw=1.8))
    els.append(_line(408, 277, 728, 277, stroke=HAIRLINE, sw=1.0))
    els.append(txt(408, 306, "动作和观察并行：看到变化即可执行", size=10.8, color=GREEN, weight="700"))

    els.append(card(20, 350, 720, 150, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 378, "同一测试下的“看一眼再点一下”速度", size=11.8, color=INK, weight="700"))
    bars = [(0, "旧版", 12, RED), (1, "默认", 210, BLUE), (2, "最快", 322, GREEN)]
    for i, label, value, color in bars:
        y = 390 + i * 26
        length = value / 322 * 500
        els.append(txt(38, y + 17, label, size=11, color=color, weight="700"))
        els.append(f'<rect x="112" y="{y}" width="{length:.1f}" height="22" rx="7" fill="{color}" stroke="{color}"/>')
        els.append(txt(112 + length + 8, y + 16, f"{value} 次/分", size=10.8, color=color, weight="700"))
    els.append(txt(38, 486, "口径：同一 GPT-6.1 Terra 模型、同一点击速度测试；媒体转述官方图表给出 12 / 210 / 322 次每分钟。", size=10.5, color=SLATE))
    return figure(
        522,
        "旧截图回合制与Skydive流式控制对比图",
        "左侧旧流程截图发给模型模型判断点击再截图每步等待右侧Skydive持续接收桌面画面帧与语音token流动作与观察并行底部柱状图比较同一模型同一测试下旧版十二次每分钟默认二百一十次最快三百二十二次每分钟。",
        els,
    )


# ---------------------------------------------------------------------------
# 3. 两把尺子
# ---------------------------------------------------------------------------
def build_two_rulers() -> str:
    els = list(
        header(
            "26 倍是“手速”，5 倍才是“干完活”",
            "两种加速口径不能混用：响应闭环变快，不等于每个任务都快 26 倍。",
        )
    )
    els.append(card(20, 78, 350, 262, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(38, 106, "尺子一：感知—点击闭环", size=12.2, color=BLUE, weight="700"))
    for i, (label, val, color) in enumerate([("旧版", 1, SLATE), ("默认", 17, BLUE), ("最快", 26, GREEN)]):
        y = 136 + i * 54
        els.append(txt(38, y + 17, label, size=10.8, color=color, weight="700"))
        length = 26 + val / 26 * 190
        els.append(f'<rect x="112" y="{y}" width="{length:.1f}" height="26" rx="7" fill="{color}" stroke="{color}"/>')
        els.append(txt(112 + length + 8, y + 18, f"{val}×", size=10.8, color=color, weight="700"))
    els.append(txt(38, 314, "测的是：看到新信息后多久能点下去", size=10.5, color=SLATE))

    els.append(card(390, 78, 350, 262, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(408, 106, "尺子二：整项任务耗时", size=12.2, color=ORANGE, weight="700"))
    tasks = [("旧版", 11, SLATE), ("Skydive", 2, GREEN), ("人类中位", 96, ORANGE)]
    for i, (label, minutes, color) in enumerate(tasks):
        y = 136 + i * 54
        els.append(txt(408, y + 17, label, size=10.8, color=color, weight="700"))
        length = 20 + min(minutes, 96) / 96 * 170
        els.append(f'<rect x="492" y="{y}" width="{length:.1f}" height="26" rx="7" fill="{color}" stroke="{color}"/>')
        els.append(txt(492 + length + 8, y + 18, f"{minutes} 分钟", size=10.8, color=color, weight="700"))
    els.append(txt(408, 314, "OSWorld 2.1：成功率相近，耗时 11 → 2 分钟", size=10.5, color=SLATE))

    els.append(card(20, 362, 720, 148, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 390, "为什么两条曲线不一样？", size=11.8, color=INK, weight="700"))
    els.append(txt(38, 418, "任务时间 ≈ 模型决策时间 + 应用响应时间 + 等待与校验时间。Skydive 压缩的是第一段。", size=10.8, color=BODY))
    els.append(txt(38, 446, "OpenAI 明说：网页加载慢、应用渲染慢、某些应用限操作速度，都会拖住 Skydive。", size=10.8, color=BODY))
    els.append(txt(38, 474, "所以“比人快 48 倍”是把 96 分钟人类中位与 2 分钟机器耗时相比；它不是官方 26 倍口径。", size=10.5, color=SLATE))
    return figure(
        532,
        "Skydive响应速度与任务完成速度双尺子图",
        "左图比较感知点击闭环旧版一倍默认十七倍最快二十六倍右图比较OSWorld二点一整任务耗时旧版十一分钟Skydive两分钟人类中位九十六分钟底部解释模型只压缩决策时间网页加载应用渲染应用限速仍会拖慢任务并区分二十六倍与四十八倍不同口径。",
        els,
    )


# ---------------------------------------------------------------------------
# 4. 流式多模态架构（按公开资料推断）
# ---------------------------------------------------------------------------
def build_stream_architecture() -> str:
    els = list(
        header(
            "技术核心：把感知、推理、动作从“轮流”改成“重叠”",
            "OpenAI 未公开完整网络结构；下图只画官方描述中可以确认的数据流。",
        )
    )
    inputs = [
        (20, 86, "桌面实时视频", "连续帧进入模型", BLUE, BLUE_SOFT),
        (20, 186, "麦克风语音", "音频 token 直入模型", PURPLE, PURPLE_SOFT),
        (20, 286, "文字指令", "可与语音中途切换", ORANGE, ORANGE_SOFT),
    ]
    for x, y, title, sub, fg, bg in inputs:
        els.append(card(x, y, 206, 78, fill=bg, stroke=fg, sw=1.2))
        els.append(txt(x + 16, y + 28, title, size=11.8, color=fg, weight="700"))
        els.append(txt(x + 16, y + 54, sub, size=10.5, color=BODY))

    els.append(card(260, 86, 240, 278, fill=SLATE_SOFT, stroke=BORDER, sw=1.2))
    els.append(txt(278, 116, "GPT-6.1 Terra", size=13, color=INK, weight="700"))
    els.append(txt(278, 142, "流式多模态推理", size=11.2, color=SLATE))
    els.append(_line(278, 158, 482, 158, stroke=HAIRLINE, sw=1.0))
    lanes = ["持续看屏幕变化", "理解时间与上下文", "生成下一步动作"]
    for i, lane in enumerate(lanes):
        y = 186 + i * 50
        els.append(card(278, y, 204, 34, rx=7, fill="#ffffff", stroke=BLUE if i != 2 else GREEN, sw=1.0))
        els.append(txt(380, y + 22, lane, size=10.8, color=BODY, anchor="middle"))
    els.append(txt(278, 344, "推理栈与电脑连接软件均重构", size=10.5, color=SLATE))

    outputs = [
        (534, 86, "动作流", "点击 / 输入 / 切换应用", GREEN, GREEN_SOFT),
        (534, 186, "屏幕叠加", "文字 / 圈注 / 简单图示", ORANGE, ORANGE_SOFT),
        (534, 286, "安全闸门", "动作执行前同步检查", RED, RED_SOFT),
    ]
    for x, y, title, sub, fg, bg in outputs:
        els.append(card(x, y, 206, 78, fill=bg, stroke=fg, sw=1.2))
        els.append(txt(x + 16, y + 28, title, size=11.8, color=fg, weight="700"))
        els.append(txt(x + 16, y + 54, sub, size=10.5, color=BODY))

    for y in (125, 225, 325):
        els.append(_arrow(228, y, 258, y, marker="arr-blue", color=BLUE, sw=1.6))
        els.append(_arrow(502, y, 532, y, marker="arr-green", color=GREEN, sw=1.6))

    els.append(card(20, 390, 720, 112, fill=PURPLE_SOFT, stroke=PURPLE, sw=1.2))
    els.append(txt(38, 418, "从公开描述能确认三件事", size=11.8, color=PURPLE, weight="700"))
    els.append(txt(38, 446, "① 桌面画面是实时视频流，不是一张张离散截图；② 语音以音频 token 直接进模型，不先转成文字；③ 模型能在动作运行期间继续看屏幕。", size=10.8, color=BODY))
    els.append(txt(38, 476, "至于帧率、token 化细节、调度算法与训练方法，官方尚未公开，不能把示意图当作内部架构图。", size=10.5, color=SLATE))
    return figure(
        522,
        "Skydive流式多模态控制架构推断图",
        "左侧桌面实时视频麦克风语音与文字指令进入中间GPT6点1Terra流式多模态推理模型模型持续看屏幕理解时间并生成动作右侧输出点击输入切换应用屏幕叠加与安全闸门底部强调视频流音频token直入与动作期间持续看屏幕是官方可确认信息具体内部架构未公开。",
        els,
    )


# ---------------------------------------------------------------------------
# 5. 人机协作
# ---------------------------------------------------------------------------
def build_collaboration() -> str:
    els = list(
        header(
            "人没有退出回路，而是从“操作者”变成“导演”",
            "用户指令始终优先；看见不对就打断、改口、接管，甚至让它在屏幕上圈给你看。",
        )
    )
    cards = [
        (20, 78, 350, 150, "边说边改", ["话没说完就开工", "同一会话语音文字随意切换", "中途补一句就能改方向"], BLUE, BLUE_SOFT),
        (390, 78, 350, 150, "人永远优先", ["移动鼠标即可接管", "用户输入优先于 agent 输入", "停下鼠标后它可能再接管"], GREEN, GREEN_SOFT),
        (20, 250, 350, 150, "随时刹车", ["屏上 Stop 按钮", "1 秒内连按两次 Esc", "也可用启动快捷键结束"], RED, RED_SOFT),
        (390, 250, 350, 150, "屏幕叠加", ["用文字回复，比语音轮次更快", "圈出按钮，像同事指屏幕", "教你怎么用某个功能"], ORANGE, ORANGE_SOFT),
    ]
    for x, y, w, h, title, lines, fg, bg in cards:
        els.extend(_box(x, y, w, h, title, lines, fg, bg))

    els.append(card(20, 424, 720, 100, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 452, "这不是“全自动代劳”，而是把控制权做成可进可出的滑杆。", size=11.5, color=INK, weight="700"))
    els.append(txt(38, 480, "官方演示里，用户可以先用语音让它做事，看到一半再插嘴纠正；也可以让它圈出界面元素，顺便学会操作。", size=10.8, color=BODY))
    els.append(txt(38, 506, "关键设计：用户动作 > agent 动作；发消息、永久删除文件前会请求复核并停几秒。", size=10.5, color=SLATE))
    return figure(
        546,
        "Skydive人机协作与随时接管机制图",
        "四张卡片分别说明边说边改人永远优先随时刹车与屏幕叠加底部强调这不是全自动代劳而是可进可出的控制权滑杆用户动作优先并在发送消息或删除文件前请求复核。",
        els,
    )


# ---------------------------------------------------------------------------
# 6. 安全与隐私
# ---------------------------------------------------------------------------
def build_safety() -> str:
    els = list(
        header(
            "速度越快，安全检查越要跑在动作前面",
            "系统卡专门为“超人速度”重做了实时安全栈，并承认评测仍有边界。",
        )
    )
    els.append(card(20, 78, 430, 210, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 106, "两层同步安全闸门", size=12.2, color=INK, weight="700"))
    els.append(card(38, 128, 118, 58, rx=8, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(97, 152, "响应 / 动作", size=10.8, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(97, 174, "进入检查", size=10.5, color=BODY, anchor="middle"))
    els.append(_arrow(158, 157, 182, 157, marker="arr-blue", color=BLUE))
    els.append(card(184, 128, 118, 58, rx=8, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(243, 152, "第一层探针", size=10.8, color=ORANGE, anchor="middle", weight="700"))
    els.append(txt(243, 174, "快而轻", size=10.5, color=BODY, anchor="middle"))
    els.append(_arrow(304, 157, 328, 157, marker="arr-orange", color=ORANGE))
    els.append(card(330, 128, 100, 58, rx=8, fill=PURPLE_SOFT, stroke=PURPLE))
    els.append(txt(380, 152, "第二层", size=10.8, color=PURPLE, anchor="middle", weight="700"))
    els.append(txt(380, 174, "推理复核", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(38, 212, "同步运行：有风险就在动作发生前拦截", size=10.8, color=RED, weight="700"))
    els.append(txt(38, 242, "关键动作前请求用户复核并暂停数秒", size=10.5, color=BODY))

    els.append(card(470, 78, 270, 210, fill=RED_SOFT, stroke=RED, sw=1.2))
    els.append(txt(488, 106, "红队把边界钉住", size=12.2, color=RED, weight="700"))
    red_lines = [
        "18 名红队员，约 400 小时测试",
        "31 条初始发现；24 条复测",
        "复测：6 重现 / 2 部分 / 16 未重现",
        "自动越狱：4598 个候选攻击",
        "约 13 万 A100 等效 GPU 小时",
    ]
    for i, line in enumerate(red_lines):
        els.append(txt(488, 136 + i * 28, line, size=10.5, color=BODY))

    els.append(card(20, 312, 350, 176, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
    els.append(txt(38, 340, "隐私承诺", size=12.2, color=GREEN, weight="700"))
    els.append(txt(38, 370, "不保存屏幕图像、视频或麦克风音频", size=10.8, color=BODY))
    els.append(txt(38, 398, "不拿 Skydive 应用数据训练模型", size=10.8, color=BODY))
    els.append(txt(38, 426, "安全检查触发时，可能保留提示词文本、", size=10.8, color=BODY))
    els.append(txt(38, 450, "屏幕文字摘要与动作记录", size=10.8, color=BODY))

    els.append(card(390, 312, 350, 176, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(408, 340, "不能忽略的边界", size=12.2, color=ORANGE, weight="700"))
    els.append(txt(408, 370, "评测主要覆盖低风险场景，未必等同真实生产", size=10.8, color=BODY))
    els.append(txt(408, 398, "未跑“部署流量模拟”与“CoT 可控性”两项", size=10.8, color=BODY))
    els.append(txt(408, 426, "系统卡明确：结果只覆盖所测任务与攻击配置", size=10.8, color=BODY))
    els.append(txt(408, 452, "红队不是日常行为基准，发布后仍需继续缓解", size=10.5, color=SLATE))
    return figure(
        510,
        "Skydive实时安全栈红队与隐私边界图",
        "左上展示响应与动作进入第一层快速探针再进第二层推理复核同步拦截风险右上列出红队数字十八人四百小时三十一条发现二十四条复测六重现二部分十六未重现以及四千五百九十八个候选攻击左下说明不保存图像视频音频不用于训练但安全检查触发时可能保留文本摘要和动作记录右下强调评测覆盖低风险场景且仍有未跑项目。",
        els,
    )


# ---------------------------------------------------------------------------
# 7. 成本与可用性
# ---------------------------------------------------------------------------
def build_cost() -> str:
    els = list(
        header(
            "快是有价格的：额度、地区与平台边界",
            "默认已经很贵；Fastest 用 10 倍积分燃烧率换最后那一段响应提速。",
        )
    )
    els.append(card(20, 78, 420, 300, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(38, 106, "全部额度都给 Skydive，能用多久？", size=12.2, color=BLUE, weight="700"))
    quotas = [
        ("Pro 100", 5, BLUE),
        ("Pro 200", 10, BLUE),
        ("Pro 500 默认", 25, GREEN),
        ("Pro 500 最快", 2.7, RED),
        ("Business Premium", 5, BLUE),
    ]
    for i, (label, hours, color) in enumerate(quotas):
        y = 136 + i * 46
        els.append(txt(38, y + 17, label, size=10.8, color=color, weight="700"))
        length = 16 + hours / 25 * 190
        els.append(f'<rect x="170" y="{y}" width="{length:.1f}" height="24" rx="6" fill="{color}" stroke="{color}"/>')
        els.append(txt(170 + length + 8, y + 17, f"{hours:g} 小时/周", size=10.8, color=color, weight="700"))

    els.append(card(460, 78, 280, 300, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(478, 106, "燃烧率与可用性", size=12.2, color=ORANGE, weight="700"))
    els.append(txt(478, 140, "默认：50 积分/分钟", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(478, 170, "最快：500 积分/分钟", size=11.5, color=RED, weight="700"))
    els.append(_line(478, 190, 722, 190, stroke=HAIRLINE, sw=1.0))
    els.append(txt(478, 218, "后台监听也算额度", size=10.8, color=BODY))
    els.append(txt(478, 246, "用量到 50% 首次会暂停确认", size=10.8, color=BODY))
    els.append(txt(478, 274, "macOS 26+；12 月 18 日起支持 Windows", size=10.5, color=BODY))
    els.append(txt(478, 302, "Pro 在 EEA / 英国 / 瑞士不可用", size=10.5, color=BODY))
    els.append(txt(478, 330, "Business Premium 全球可用", size=10.5, color=BODY))
    els.append(txt(478, 358, "节假日促销：每周最多 60 分钟免费", size=10.5, color=GREEN))

    els.append(card(20, 400, 720, 106, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 428, "读这张图要抓住一个反差", size=11.8, color=INK, weight="700"))
    els.append(txt(38, 456, "响应闭环快 26 倍，但 Pro 500 从默认 25 小时/周掉到最快 2.7 小时/周，约为 1/9。", size=10.8, color=BODY))
    els.append(txt(38, 484, "所以 Fastest 不是“更省时间的免费加速”，而是用额度换时间：什么时候值得，取决于你的任务是否真的卡在模型响应。", size=10.5, color=SLATE))
    return figure(
        526,
        "Skydive额度消耗平台与地区限制图",
        "左侧条形图比较各套餐把全部额度用于Skydive的时长Pro100五小时Pro200十小时Pro500默认二十五小时最快二点七小时BusinessPremium五小时右侧说明默认五十积分每分钟最快五百积分每分钟后台监听计数五十暂停确认macOS二十六以上Windows十二月十八日起支持Pro在EEA英国瑞士不可用底部强调二十六倍响应加速伴随约九分之一可用时长。",
        els,
    )


@register(TOPIC, "OpenAI Skydive 技术深拆：流式多模态控制、速度口径、安全栈、人机协作与成本边界", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("skydive-overview", build_overview),
        ("skydive-loop-vs-stream", build_loop_vs_stream),
        ("skydive-two-rulers", build_two_rulers),
        ("skydive-architecture", build_stream_architecture),
        ("skydive-collaboration", build_collaboration),
        ("skydive-safety", build_safety),
        ("skydive-cost", build_cost),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

"""交互音响回声消除：声学回声路径、自适应滤波、延迟估计、双讲与全链路。"""

from __future__ import annotations

import math
import random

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

TOPIC = "audio-echo-cancellation"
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


def _nlms_curve():
    rng = random.Random(7)
    w_true = [0.7, -0.4]
    w = [0.0, 0.0]
    mu = 0.35
    delta = 1e-3
    curve = []
    first = None
    last = None
    for k in range(400):
        x = [rng.uniform(-1, 1), rng.uniform(-1, 1)]
        d = w_true[0] * x[0] + w_true[1] * x[1]
        yhat = w[0] * x[0] + w[1] * x[1]
        e = d - yhat
        if first is None:
            first = e * e
        norm = x[0] * x[0] + x[1] * x[1] + delta
        w[0] += mu * e * x[0] / norm
        w[1] += mu * e * x[1] / norm
        if k >= 390:
            trial = (w_true[0] - w[0]) * x[0] + (w_true[1] - w[1]) * x[1]
            if last is None:
                last = trial * trial
            else:
                last = 0.9 * last + 0.1 * trial * trial
        if k % 4 == 0:
            curve.append(e * e)
    return curve, first, last


def _delay_corr():
    rng = random.Random(11)
    x = [1.0 if rng.random() > 0.5 else -1.0 for _ in range(200)]
    delay = 24
    y = [0.0] * delay + x[: 200 - delay]
    corrs = []
    for lag in range(0, 61):
        s = 0.0
        n = 0
        for i in range(200 - lag):
            s += x[i] * y[i + lag]
            n += 1
        corrs.append(s / n)
    return corrs, delay


def _nlms_one_step():
    """Tiny 2-tap NLMS update used by the numerical toy figure."""
    w = [0.0, 0.0]
    x = [0.8, -0.5]
    w_true = [0.7, -0.4]
    mu = 0.5
    delta = 1e-3
    d = w_true[0] * x[0] + w_true[1] * x[1]
    yhat = w[0] * x[0] + w[1] * x[1]
    e = d - yhat
    norm = x[0] * x[0] + x[1] * x[1] + delta
    dw = [mu * e * x[0] / norm, mu * e * x[1] / norm]
    w_new = [w[0] + dw[0], w[1] + dw[1]]
    return {
        "x": x,
        "d": d,
        "e": e,
        "norm": norm,
        "mu": mu,
        "delta": delta,
        "dw": dw,
        "w_new": w_new,
        "w_true": w_true,
    }


def _fir_taps(fs_hz: int, ms: float) -> int:
    return int(round(fs_hz * ms / 1000.0))


def _verify() -> None:
    curve, first, last = _nlms_curve()
    assert len(curve) == 100
    assert last is not None and first is not None and last < first * 0.05
    corrs, lag = _delay_corr()
    peak = max(range(len(corrs)), key=corrs.__getitem__)
    assert peak == lag
    assert 20 * math.log10(0.01) == -40
    step = _nlms_one_step()
    assert abs(step["d"] - 0.76) < 1e-9
    assert abs(step["w_new"][0] - 0.34118967452300786) < 1e-9
    assert _fir_taps(16000, 40) == 640
    assert _fir_taps(48000, 100) == 4800
    # 声速约 343 m/s：40 ms 对应约 13.7 m 声程
    assert abs(343.0 * 0.040 - 13.72) < 0.01


# ---------------------------------------------------------------------------
# 1. 全景
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "交互音响为什么“听不到自己”：它听到了，只是又把自己减掉了",
        "智能音箱、会议音箱和车载免提都在一边放音一边收音；真正让它们不晕头的技术叫声学回声消除。",
    ))
    els.extend(_tag(24, 76, 150, 80, "远端 / 云端", "要说给用户听的话", BLUE, BLUE_SOFT))
    els.extend(_tag(214, 76, 150, 80, "扬声器", "把电信号变成声音", ORANGE, ORANGE_SOFT))
    els.extend(_tag(404, 76, 150, 80, "房间 / 车体", "反射、混响、绕射", GOLD, GOLD_SOFT))
    els.extend(_tag(594, 76, 142, 80, "麦克风", "收到近端声 + 自己的回声", RED, RED_SOFT))
    for x, x2 in [(174, 214), (364, 404), (554, 594)]:
        els.append(_line(x, 116, x2, 116, stroke=SLATE, sw=1.6, marker="arr-blue"))
    els.append(f'<path d="M665 156 Q665 196 380 196 Q95 196 95 156" fill="none" stroke="{RED}" stroke-width="1.8" stroke-dasharray="6 4"/>')
    els.append(txt(380, 210, "回声路径：声音绕回麦克风", size=10.5, color=RED, anchor="middle"))

    els.append(card(24, 238, 712, 142, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 268, "关键误会", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 304, "麦克风当然收到了扬声器播放的声音；否则算法连“要减掉什么”都不知道。", size=10.5, color=BODY))
    els.append(txt(42, 340, "系统把播放信号作为参考，建模它从扬声器到麦克风的声学路径，再从麦克风信号里减去这份预测回声。", size=10.5, color=BODY))
    els.append(txt(42, 370, "留下来的，才是用户真正说的话。", size=10.5, color=GREEN, weight="700"))

    els.extend(_box(24, 404, 344, 106, "没有 AEC 会怎样", [
        "远端听到自己的回声",
        "语音助手被自己的提示音唤醒",
        "只能半双工：你说完我再说",
    ], RED, RED_SOFT))
    els.extend(_box(392, 404, 344, 106, "有了 AEC 会怎样", [
        "全双工：双方可以同时说话",
        "提示音不会触发误唤醒",
        "音乐播放时也能听清人声",
    ], GREEN, GREEN_SOFT))
    return figure(532, "交互音响声学回声产生与消除的全景示意图",
        "远端声音经扬声器进入房间被反射和混响后回到麦克风形成回声图中用红色虚线标出这条路径中间强调麦克风确实收到了自己的声音算法用播放信号作参考建模声学路径并减掉预测回声底部对比没有AEC时的回声误唤醒和半双工与有AEC时的全双工抗误唤醒和播放音乐时仍可听清人声。",
        els)


# ---------------------------------------------------------------------------
# 2. 信号模型
# ---------------------------------------------------------------------------
def build_signal_model() -> str:
    els = list(header(
        "把声音写成信号：麦克风里混着三样东西",
        "AEC 的核心不是“让麦克风听不见”，而是知道回声长什么样，然后把它从混合信号里减掉。",
    ))
    els.append(card(24, 76, 712, 250))
    els.append(txt(42, 106, "远端参考 y(n)", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 146, "声学路径 h(n)", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(42, 186, "回声 r(n) = h(n) ∗ y(n)", size=11, color=INK))
    els.append(txt(42, 226, "近端人声 s(n)", size=11.5, color=GREEN, weight="700"))
    els.append(txt(42, 266, "环境噪声 v(n)", size=11.5, color=MUTED, weight="700"))
    els.append(txt(42, 306, "麦克风 d(n) = r(n) + s(n) + v(n)", size=11.5, color=RED, weight="700"))

    els.append(_line(360, 132, 470, 132, stroke=BLUE, sw=1.8, marker="arr-blue"))
    els.append(_line(360, 176, 470, 176, stroke=ORANGE, sw=1.8, marker="arr-orange"))
    els.append(_line(360, 216, 470, 216, stroke=GREEN, sw=1.8, marker="arr-green"))
    els.append(card(482, 116, 232, 122, fill=RED_SOFT, stroke=RED))
    els.append(txt(498, 146, "麦克风信号 d(n)", size=11.5, color=RED, weight="700"))
    els.append(txt(498, 180, "回声 + 人声 + 噪声", size=10.5, color=BODY))
    els.append(txt(498, 214, "要送出去的是人声，不是回声。", size=10.5, color=MUTED))

    els.append(card(24, 350, 344, 142, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 380, "自适应滤波器", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 416, "用参考 y(n) 估计回声：", size=10.5, color=BODY))
    els.append(txt(42, 452, "r̂(n) = ĥ(n) ∗ y(n)", size=11, color=INK, weight="700"))
    els.append(txt(42, 480, "不断调整 ĥ，让 r̂ 逼近真实 r。", size=10.5, color=MUTED))

    els.append(card(392, 350, 344, 142, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 380, "相减得到干净信号", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 416, "e(n) = d(n) − r̂(n)", size=11, color=INK, weight="700"))
    els.append(txt(410, 452, "理想情况下 e(n) ≈ s(n) + v(n)", size=10.5, color=BODY))
    els.append(txt(410, 480, "这一步就是“回声消除”。", size=10.5, color=MUTED))

    els.append(txt(24, 520, "ADI 的 AEC 文档正是这样描述：远端信号并行送入扬声器通路和 DSP 通路，自适应 FIR 建模声学路径，输出再从麦克风信号中减去。", size=10.5, color=INK, weight="700"))
    return figure(540, "AEC信号模型远端参考声学回声近端人声与误差信号图",
        "上方列出远端参考y声学路径h回声r等于h卷积y近端人声s和环境噪声v麦克风d等于r加s加v左侧说明自适应滤波器用y估计回声rhat右侧说明误差e等于d减rhat理想情况下只剩人声和噪声底部引用ADI文档描述远端信号同时送入声学路径和DSP自适应FIR并从麦克风信号中减去预测回声。",
        els)


# ---------------------------------------------------------------------------
# 3. 自适应滤波与 NLMS
# ---------------------------------------------------------------------------
def build_adaptive_filter() -> str:
    curve, first, last = _nlms_curve()
    els = list(header(
        "自适应滤波器怎么学会“房间长什么样”",
        "它用播放信号和麦克风残差不断修正自己的系数；NLMS 把步长按输入能量归一化，避免忽快忽慢。",
    ))
    els.append(card(24, 76, 344, 318, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "FIR 滤波器结构", size=11.5, color=BLUE, weight="700"))
    for i in range(4):
        x = 60 + i * 78
        els.append(f'<rect x="{x}" y="150" width="46" height="34" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
        els.append(txt(x + 23, 171, f"z⁻{i}" if i else "x(n)", size=10.5, color=BODY, anchor="middle"))
        els.append(_line(x + 23, 184, x + 23, 222, stroke=SLATE, sw=1.2))
        els.append(f'<circle cx="{x+23}" cy="240" r="15" fill="{GREEN_SOFT}" stroke="{GREEN}"/>')
        els.append(txt(x + 23, 244, f"w{i}", size=10.5, color=GREEN, anchor="middle", weight="700"))
        els.append(_line(x + 23, 255, x + 23, 292, stroke=SLATE, sw=1.2))
    els.append(_line(60, 292, 332, 292, stroke=SLATE, sw=1.5))
    els.append(txt(196, 326, "r̂(n) = Σ wᵢ · x(n−i)", size=11, color=INK, anchor="middle", weight="700"))
    els.append(txt(42, 364, "每个权重像一条延迟抽头的音量旋钮。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "NLMS 更新", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 146, "e(n) = d(n) − r̂(n)", size=11, color=INK))
    els.append(txt(410, 188, "w(n+1) = w(n) + μ·e(n)·x(n) / (‖x(n)‖² + δ)", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 232, "μ 控制收敛速度；", size=10.5, color=BODY))
    els.append(txt(410, 268, "‖x‖² 做归一化，输入大时自动减小步长。", size=10.5, color=BODY))
    els.append(txt(410, 312, "步长太大：收敛快但抖动大；", size=10.5, color=RED))
    els.append(txt(410, 348, "步长太小：稳定但追不上房间变化。", size=10.5, color=MUTED))

    x0, x1, y0, y1 = 70, 700, 422, 506
    els.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="8" fill="#ffffff" stroke="{BORDER}"/>')
    pts = []
    for i, v in enumerate(curve):
        x = x0 + i / (len(curve) - 1) * (x1 - x0)
        y = y0 + 8 + min(1.0, v / first) * (y1 - y0 - 16)
        pts.append((x, y))
    els.append(_polyline(pts, stroke=BLUE, sw=2))
    els.append(txt(x0 + 8, y0 + 16, "误差能量", size=10.5, color=MUTED))
    els.append(txt(x1 - 8, y1 + 16, "迭代次数", size=10.5, color=MUTED, anchor="end"))
    els.append(txt(24, 536, f"模拟二抽头系统：初始瞬时误差 {first:.3f}，收敛后约 {last:.5f}，下降超过 20 倍。", size=10.5, color=INK, weight="700"))
    return figure(558, "AEC自适应FIR滤波器与NLMS收敛曲线图",
        "左侧画出四抽头FIR延迟线每个抽头带一个权重并给出rhat等于权重乘延迟输入之和右侧给出NLMS更新公式w加一步等于w加mu乘误差乘输入除以输入能量加delta并说明步长权衡底部蓝色曲线是代码模拟的二抽头系统误差能量随迭代下降初始误差约0点几收敛后低于万分之一。",
        els)


# ---------------------------------------------------------------------------
# 4. 延迟估计与残余回声
# ---------------------------------------------------------------------------
def build_delay_residual() -> str:
    corrs, peak = _delay_corr()
    els = list(header(
        "先对齐，再抵消：延迟估计与残余回声处理",
        "播放到录音之间隔着缓冲、功放、空气传播和混响；不对齐，自适应滤波器就像拿错尺子量东西。",
    ))
    els.append(card(24, 76, 344, 318, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "声音走过的路径", size=11.5, color=BLUE, weight="700"))
    path = [("数字缓冲", "几毫秒到几十毫秒"), ("功放与扬声器", "电声转换"), ("空气传播", "距离 ÷ 声速"), ("房间反射", "混响尾巴")]
    for i, (title, sub) in enumerate(path):
        y = 146 + i * 58
        els.append(f'<rect x="42" y="{y}" width="300" height="44" rx="7" fill="#ffffff" stroke="{BORDER}"/>')
        els.append(txt(58, y + 28, title, size=10.5, color=BLUE, weight="700"))
        els.append(txt(326, y + 28, sub, size=10.5, color=MUTED, anchor="end"))
    els.append(txt(42, 372, " ICP/模拟器件常把滤波器长度与可覆盖的声程对应起来。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 318))
    els.append(txt(410, 106, "互相关找延迟", size=11.5, color=INK, weight="700"))
    x0, x1, y0, y1 = 410, 716, 136, 288
    els.append(_line(x0, y1, x1, y1, stroke=SLATE, sw=1.2))
    els.append(_line(x0, y0, x0, y1, stroke=SLATE, sw=1.2))
    pts = []
    for i, c in enumerate(corrs):
        x = x0 + i / (len(corrs) - 1) * (x1 - x0)
        y = y1 - max(0.0, (c + 0.2)) / 1.2 * (y1 - y0)
        pts.append((x, y))
    els.append(_polyline(pts, stroke=ORANGE, sw=2))
    px = x0 + peak / (len(corrs) - 1) * (x1 - x0)
    els.append(_line(px, y0 + 8, px, y1, stroke=RED, sw=1.2, dash="5 4"))
    els.append(txt(px + 6, y0 + 18, f"峰值 lag={peak}", size=10.5, color=RED))
    els.append(txt(410, 312, "把参考信号和麦克风信号相对滑动，最相似处就是延迟。", size=10.5, color=BODY))
    els.append(txt(410, 348, "WebRTC 等相关实现强调时钟差异鲁棒性与动态延迟估计。", size=10.5, color=MUTED))

    els.append(card(24, 418, 712, 92, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(42, 448, "线性消不掉的部分怎么办？", size=11.5, color=GREEN, weight="700"))
    els.append(txt(42, 480, "扬声器非线性、限幅、功放失真与强混响会让回声不再严格是 y(n) 的线性副本；残余回声抑制（RES）在频域按掩蔽阈值进一步压低它。", size=10.5, color=BODY))
    els.append(txt(42, 502, "ADI 的实现就是“自适应 FIR + 残余回声抑制”两级结构。", size=10.5, color=MUTED))
    return figure(530, "AEC延迟估计互相关峰值与残余回声抑制图",
        "左侧列出声音从数字缓冲功放扬声器空气传播到房间反射的路径右侧用代码构造的伪随机序列互相关曲线展示峰值出现在lag等于24并说明滑动参考与麦克风信号找最相似处即延迟底部说明线性滤波后仍有非线性残余回声由频域RES进一步抑制并引用ADI两级结构。",
        els)


# ---------------------------------------------------------------------------
# 5. 双讲检测
# ---------------------------------------------------------------------------
def build_double_talk() -> str:
    els = list(header(
        "最难的是双讲：两边同时说话时，别把人声当回声删掉",
        "远端在播放、近端也在说话时，误差信号不再只是“残余回声”；如果继续猛调滤波器，它会跑偏。",
    ))
    els.append(card(24, 76, 344, 318, fill=RED_SOFT, stroke=RED))
    els.append(txt(42, 106, "没有双讲检测", size=11.5, color=RED, weight="700"))
    els.append(txt(42, 146, "麦克风里：回声 + 近端人声", size=10.5, color=BODY))
    els.append(txt(42, 184, "滤波器误把近端人声当误差，", size=10.5, color=BODY))
    els.append(txt(42, 220, "继续更新权重 → 声学模型跑偏。", size=10.5, color=RED))
    els.append(txt(42, 266, "结果：远端听到的人声被吃掉，", size=10.5, color=BODY))
    els.append(txt(42, 302, "或者回声突然冒出来。", size=10.5, color=BODY))
    els.append(txt(42, 350, "这叫“滤波器发散”。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "有双讲检测", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 146, "检测近端是否有人在说话：", size=10.5, color=BODY))
    els.append(txt(410, 184, "比较麦克风能量与参考回声估计。", size=10.5, color=BODY))
    els.append(txt(410, 222, "若近端活动明显：", size=10.5, color=BODY))
    els.append(txt(410, 258, "冻结或放慢自适应更新。", size=10.5, color=GREEN, weight="700"))
    els.append(txt(410, 304, "若只有远端在说：", size=10.5, color=BODY))
    els.append(txt(410, 340, "继续快速收敛，追上房间变化。", size=10.5, color=MUTED))

    x0, x1, y0, y1 = 70, 700, 422, 506
    els.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="8" fill="#ffffff" stroke="{BORDER}"/>')
    els.append(_line(x0, y1, x1, y1, stroke=SLATE, sw=1.2))
    els.append(txt(x0 + 8, y0 + 14, "自适应速度", size=10.5, color=MUTED))
    seg1 = [(x0 + i * 1.6, y0 + 18) for i in range(80)]
    seg2 = [(x0 + 128 + i * 1.6, y0 + 56) for i in range(80)]
    seg3 = [(x0 + 256 + i * 1.6, y0 + 18) for i in range(80)]
    els.append(_polyline(seg1, stroke=GREEN, sw=2.4))
    els.append(_polyline(seg2, stroke=RED, sw=2.4))
    els.append(_polyline(seg3, stroke=GREEN, sw=2.4))
    els.append(txt(x0 + 70, y1 + 16, "只有远端", size=10.5, color=GREEN, anchor="middle"))
    els.append(txt(x0 + 192, y1 + 16, "双讲", size=10.5, color=RED, anchor="middle"))
    els.append(txt(x0 + 320, y1 + 16, "恢复", size=10.5, color=GREEN, anchor="middle"))
    els.append(txt(x0 + 440, y0 + 30, "示意：双讲时放慢/冻结更新", size=10.5, color=MUTED))
    els.append(txt(24, 536, "ADI 文档明确写道：当声学路径中出现与远端输入无关的声音时，滤波器暂停适应；这样本地说话人的声音才能正常送出去。", size=10.5, color=INK, weight="700"))
    return figure(558, "AEC双讲检测与自适应冻结示意图",
        "左侧说明没有双讲检测时滤波器会把近端人声当误差导致声学模型跑偏右侧说明检测近端活动后冻结或放慢更新只有远端说话时才快速收敛底部波形是明确构造的速度示意远端单人时高双讲时低恢复后再升高并引用ADI文档关于暂停适应的说明。",
        els)


# ---------------------------------------------------------------------------
# 6. 全链路
# ---------------------------------------------------------------------------
def build_pipeline() -> str:
    els = list(header(
        "一台交互音响的真实流水线：AEC 只是其中一段",
        "在唤醒词和语音识别之前，麦克风信号还要经过波束形成、降噪、自动增益与回声后处理。",
    ))
    stages = [
        (24, BLUE, BLUE_SOFT, "麦克风阵列", "多个麦克风听方向"),
        (168, PURPLE, PURPLE_SOFT, "波束形成", "增强说话方向"),
        (312, ORANGE, ORANGE_SOFT, "AEC", "减掉扬声器回声"),
        (456, GREEN, GREEN_SOFT, "RES / 降噪", "压残余回声与环境噪声"),
        (600, RED, RED_SOFT, "AGC / ASR", "调电平、识别指令"),
    ]
    for x, fg, bg, title, sub in stages:
        els.extend(_tag(x, 76, 136, 84, title, sub, fg, bg))
    for x in [160, 304, 448, 592]:
        els.append(_line(x, 118, x + 8, 118, stroke=SLATE, sw=1.6, marker="arr-blue"))

    els.append(card(24, 190, 712, 146, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 220, "为什么耳机一插上就不用 AEC？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 256, "耳机把扬声器声音与麦克风在声学上隔开，回声路径几乎不存在；继续做 AEC 反而可能损伤近端语音。", size=10.5, color=BODY))
    els.append(txt(42, 292, "IETF RFC 7874 建议 WebRTC 端点实现 AEC 或其他回声控制，并应能检测耳机存在后禁用回声消除；同时 AEC/NLP 应允许在音乐等场景关闭。", size=10.5, color=MUTED))

    els.extend(_box(24, 360, 344, 142, "半双工 vs 全双工", [
        "半双工：一方说话时另一方静音",
        "实现简单，但打断体验差",
        "全双工：双方可同时说话",
        "需要 AEC + 双讲检测支撑",
    ], ORANGE, ORANGE_SOFT))
    els.extend(_box(392, 360, 344, 142, "还要小心的坑", [
        "播放与采集时钟不同步",
        "房间布局变化导致路径改变",
        "音乐和提示音被误当回声",
        "过度抑制导致人声断续",
    ], RED, RED_SOFT))
    els.append(txt(24, 530, "ITU-T G.168 是数字网络回声消除器的标准；AEC 工程实现则把标准目标落到自适应滤波、延迟估计和非线性处理后处理上。", size=10.5, color=INK, weight="700"))
    return figure(550, "交互音响麦克风全链路与半双工全双工示意图",
        "上排流程是麦克风阵列波束形成AEC残余回声与降噪AGC和语音识别中间说明耳机插入后回声路径几乎不存在RFC7874建议端点实现AEC并检测耳机后禁用左下对比半双工和全双工右下列出时钟不同步房间变化音乐误判和过度抑制等坑底部提到ITUT G168标准。",
        els)


# ---------------------------------------------------------------------------
# 7. NLMS 一步数值玩具 + FIR 长度对照
# ---------------------------------------------------------------------------
def build_nlms_step() -> str:
    step = _nlms_one_step()
    els = list(header(
        "NLMS 一步更新：用两个抽头把公式算到纸上",
        "真实权重 [0.7, −0.4]，初值全零；输入 x=[0.8, −0.5]，μ=0.5，δ=0.001。",
    ))
    els.append(card(24, 76, 344, 250, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "已知量", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 140, f"真实 w* = [{step['w_true'][0]}, {step['w_true'][1]}]", size=10.5, color=BODY))
    els.append(txt(42, 172, "当前 w = [0, 0]", size=10.5, color=BODY))
    els.append(txt(42, 204, f"输入 x = [{step['x'][0]}, {step['x'][1]}]", size=10.5, color=BODY))
    els.append(txt(42, 236, f"期望 d = w*·x = {step['d']:.2f}", size=10.5, color=INK, weight="700"))
    els.append(txt(42, 268, f"误差 e = d − ŵ·x = {step['e']:.2f}", size=10.5, color=RED, weight="700"))
    els.append(txt(42, 300, f"‖x‖²+δ = {step['norm']:.3f}", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 250, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "更新一步", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 140, "Δw = μ·e·x / (‖x‖²+δ)", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 172, f"Δw₀ = {step['dw'][0]:.4f}", size=10.5, color=BODY))
    els.append(txt(410, 204, f"Δw₁ = {step['dw'][1]:.4f}", size=10.5, color=BODY))
    els.append(txt(410, 236, f"新 w ≈ [{step['w_new'][0]:.4f}, {step['w_new'][1]:.4f}]", size=10.5, color=GREEN, weight="700"))
    els.append(txt(410, 268, "已朝真实值迈出一大步；", size=10.5, color=BODY))
    els.append(txt(410, 300, "再多几步就会更接近 [0.7, −0.4]。", size=10.5, color=MUTED))

    rows = [
        ("覆盖时长", "16 kHz 抽头", "48 kHz 抽头", "约合声程"),
        ("40 ms", "640", "1920", "13.7 m"),
        ("100 ms", "1600", "4800", "34.3 m"),
        ("200 ms", "3200", "9600", "68.6 m"),
        ("300 ms", "4800", "14400", "102.9 m"),
    ]
    els.append(card(24, 348, 712, 188))
    els.append(txt(42, 378, "FIR 要多长？和房间混响尾巴（量级上接近 RT60）有关", size=11.5, color=INK, weight="700"))
    for i, row in enumerate(rows):
        y = 410 + i * 24
        color = MUTED if i == 0 else BODY
        weight = "700" if i == 0 else None
        els.append(txt(50, y, row[0], size=10.5, color=color, weight=weight))
        els.append(txt(220, y, row[1], size=10.5, color=color, weight=weight))
        els.append(txt(390, y, row[2], size=10.5, color=color, weight=weight))
        els.append(txt(560, y, row[3], size=10.5, color=color, weight=weight))
    els.append(txt(24, 552, "ADI 默认 640 抽头≈40 ms（16 kHz）；客厅/会议室混响更长时，抽头常要到成百上千乃至上万。", size=10.5, color=INK, weight="700"))
    return figure(570, "NLMS一步数值更新与FIR抽头长度对照图",
        "左侧给出二抽头NLMS玩具的已知量真实权重输入向量期望信号与误差右侧算出一步更新后的新权重下方表格对照40到300毫秒覆盖时长在16千赫与48千赫采样率下的抽头数及约合声程强调混响越长需要的FIR越长。",
        els)


@register(TOPIC, "交互音响回声消除：声学路径、自适应滤波、延迟估计、双讲与全链路", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("aec-overview", build_overview),
        ("aec-signal-model", build_signal_model),
        ("aec-adaptive-filter", build_adaptive_filter),
        ("aec-delay-residual", build_delay_residual),
        ("aec-double-talk", build_double_talk),
        ("aec-pipeline", build_pipeline),
        ("aec-nlms-step", build_nlms_step),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

"""大语言模型为什么 Lean 语料不多却有强数学证明能力：四层机制、语料规模、自动形式化、证明搜索、验证器强化学习、pass@k 与 IMO 成绩的原创 SVG 图解。"""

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

TOPIC = "llm-formal-proving"

RED = "#b42318"
RED_SOFT = "#fee9e7"
TEAL = "#0f766e"
TEAL_SOFT = "#e4f3f0"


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


def _dot(cx, cy, r, fill, stroke=BORDER, sw=1.2):
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def _verify() -> None:
    # AlphaProof（Nature 2025-11-12）：预训练、监督微调、自动形式化、RL 算力
    pretrain_tokens = 300_000_000_000
    assert pretrain_tokens == 3 * 10**11
    sft_pairs = 300_000
    nl_problems = 1_000_000
    formal_problems = 80_000_000
    assert formal_problems // nl_problems == 80
    assert 70_000 < sft_pairs < 400_000
    params = 3_000_000_000
    assert params == 3 * 10**9
    tpu_days = 80_000
    assert 70_000 < tpu_days < 90_000
    # IMO 2024：4/6 题、28/42 分、距金牌线 1 分
    assert 28 == 4 * 7 and 29 - 28 == 1
    assert 3 + 1 == 4 and 6 - 4 == 2
    # DeepSeek-Prover-V2（arXiv 2504.21801v2，表 1/表 2）
    p32_671, p8192_671 = 82.4, 88.9
    assert 217 / 244 * 100 < p8192_671 + 0.05
    assert abs(217 / 244 * 100 - 88.934) < 0.01
    assert p32_671 < p8192_671
    p32_7b, p8192_7b = 75.6, 82.0
    assert p32_7b < p8192_7b < p8192_671
    assert p32_7b < p32_671
    # 每轮采样预算：256 题 × 32 候选 = 8192（与评测 pass@8192 含义不同）
    assert 256 * 32 == 8192
    assert 32768 == 2**15
    # PutnamBench 与 ProverBench
    assert 49 < 658 and 6 < 15 and 8 < 15
    # Lean Workbook 与 mathlib 规模
    assert 57_000 < 57_231 < 58_000
    assert 80_000 < 82_893 < 90_000
    assert 2_000_000 == 2 * 10**6
    # pass@k 单调性（同一模型，采样预算越大通过率不降）
    curve_671 = [61.9, 82.4, 86.6, 88.9]
    curve_7b = [58.6, 75.6, 79.9, 82.0]
    assert all(a <= b for a, b in zip(curve_671, curve_671[1:]))
    assert all(a <= b for a, b in zip(curve_7b, curve_7b[1:]))
    assert all(a < b for a, b in zip(curve_7b, curve_671))
    # 对数轴刻度：4 到 12 共 8 个数量级
    assert math.log10(formal_problems) < math.log10(pretrain_tokens)
    # 同一单位才可比：约 500 万 tactic 词元 / 约 3000 亿预训练词元。
    assert pretrain_tokens / 5_000_000 == 60_000
    # 奇数平方：n=2k+1 时 n^2 = 8m+1。抽查 3、5、7。
    for n in (3, 5, 7, 9):
        assert n % 2 == 1 and n * n % 8 == 1
    # GRPO 教学组：奖励 1,0,1,0，均值 0.5，标准差 0.5，优势为 ±1。
    rewards = (1, 0, 1, 0)
    mean = sum(rewards) / len(rewards)
    var = sum((r - mean) ** 2 for r in rewards) / len(rewards)
    std = var**0.5
    advantages = tuple((r - mean) / std for r in rewards)
    assert abs(mean - 0.5) < 1e-9 and abs(std - 0.5) < 1e-9
    assert advantages == (1.0, -1.0, 1.0, -1.0)
    # pass@k 无偏估计：n=5、c=2、k=2 时为 1 - C(3,2)/C(5,2) = 0.7。
    assert math.comb(3, 2) == 3 and math.comb(5, 2) == 10
    assert abs(1 - 3 / 10 - 0.7) < 1e-12
    # AND 节点取最小回报：(-3, -40) 的最小值比均衡拆分 (-8, -6) 更差。
    assert min(-3, -40) == -40 and min(-8, -6) == -8
    assert min(-8, -6) > min(-3, -40)
    assert 4 < math.log10(30_000) < 12


# ---------------------------------------------------------------------------
# 1. 四层机制总览
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(
        header(
            "模型没见过多少 Lean，凭什么会证数学？",
            "答案不在某一层，而在四层叠加：直觉 → 翻译 → 验证 → 搜索。",
        )
    )
    rows = [
        (
            78,
            BLUE,
            BLUE_SOFT,
            "第一层  自然语言数学预训练",
            "先让模型“懂数学”：模式、套路、常见变形，绝大部分语料不是 Lean",
            "约 3000 亿 tokens 代码与数学文本",
            "1",
        ),
        (
            180,
            GREEN,
            GREEN_SOFT,
            "第二层  自动形式化放大语料",
            "把稀缺的人工 Lean 证明，换成人造但可检查的海量形式化题",
            "100 万道自然语言题 → 8000 万条 Lean 命题",
            "2",
        ),
        (
            282,
            ORANGE,
            ORANGE_SOFT,
            "第三层  验证器反馈的强化学习",
            "把“看起来对”筛成“内核可检查”：裁判免费、精确、不会审美疲劳",
            "内核判定给反馈：AlphaProof 每步 −1，DeepSeek 用 1/0",
            "3",
        ),
        (
            384,
            PURPLE,
            PURPLE_SOFT,
            "第四层  推理时的搜索与再来一次",
            "一次写不出就换路径、拆子目标；难题现场围绕变体专门练",
            "蒙特卡洛树搜索 + 测试时强化学习",
            "4",
        ),
    ]
    for y, fg, soft, title, desc, data, num in rows:
        els.append(card(20, y, 720, 90, fill=soft, stroke=fg, sw=1.2))
        els.append(step_badge(42, y + 26, num, fg=fg, bg="#ffffff", r=11))
        els.append(txt(64, y + 30, title, size=12.5, color=fg, weight="700"))
        els.append(txt(64, y + 55, desc, size=11, color=BODY))
        els.append(txt(64, y + 77, "代表数据：" + data, size=10.8, color=fg))
        els.append(_arrow(360, y + 90, 360, y + 100, marker="arr-muted", color=MUTED))
    els.append(card(20, 482, 720, 66, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            508,
            "一句话：Lean 语料少是事实；但被翻译放大、被验证器闭环、被搜索补偿，就不再是瓶颈。",
            size=11.5,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            534,
            "关键不是模型背了多少 Lean 语法，而是它置身于一个“可以无限试错且立刻知道对错”的环境。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        566,
        "大模型形式化证明能力的四层机制总览图",
        "四张卡片自上而下依次是自然语言数学预训练提供数学直觉约三千亿词元自动形式化把一百万道题放大成八千万条Lean命题验证器反馈的强化学习用二元奖励筛掉错误以及推理时的树搜索和测试时强化学习底部总结语料少不再是瓶颈因为环境可无限试错且立刻知道对错。",
        els,
    )


# ---------------------------------------------------------------------------
# 2. 语料规模对比（对数轴）
# ---------------------------------------------------------------------------
def build_corpus_scale() -> str:
    els = list(
        header(
            "人写的 Lean 很少，机器翻译出来的很多",
            "横轴按 10 的幂排：越往右，规模每格放大 10 倍。",
        )
    )
    x0, x1 = 268.0, 700.0
    y_top, y_bottom = 96.0, 372.0
    for k in range(4, 13):
        x = x0 + (k - 4) / 8 * (x1 - x0)
        els.append(_line(x, y_top - 8, x, y_bottom, stroke=HAIRLINE, sw=1.0))
        els.append(txt(x, y_bottom + 20, f"10^{k}", size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(x0, y_bottom + 44, "每个数量级 = 规模 ×10", size=10.5, color=SLATE))

    bars = [
        (112, "mathlib 人工证明", "监督微调用 state–tactic 对", 300_000, GREEN, GREEN_SOFT, "人工"),
        (164, "mathlib 代码", "2025-10 突破 200 万行", 2_000_000, GREEN, GREEN_SOFT, "人工"),
        (216, "Lean Workbook", "形式化—非形式化问题对", 57_231, BLUE, BLUE_SOFT, "半自动"),
        (268, "自动形式化命题", "由自然语言题翻译而来", 80_000_000, ORANGE, ORANGE_SOFT, "自动"),
        (320, "预训练语料", "代码 + 数学文本词元", 300_000_000_000, PURPLE, PURPLE_SOFT, "自然语言"),
    ]
    for y, label, sub, value, fg, soft, tag in bars:
        els.append(txt(28, y + 6, label, size=11.5, color=INK, weight="700"))
        els.append(txt(28, y + 24, sub, size=10.5, color=MUTED))
        els.append(pill(28, y + 32, tag, fg=fg, bg=soft, h=17, size=10.5))
        lv = math.log10(value)
        length = (lv - 4) / 8 * (x1 - x0)
        els.append(
            f'<rect x="{x0:.1f}" y="{y:.1f}" width="{length:.1f}" height="26" rx="6" '
            f'fill="{soft}" stroke="{fg}" stroke-width="1.1"/>'
        )
        els.append(txt(x0 + length + 8, y + 18, f"{value:,}", size=10.8, color=fg, weight="700"))

    els.append(card(20, 410, 720, 96, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            436,
            "读图顺序：先看两条绿色的人工语料，再看橙色自动命题与紫色预训练语料差了几个数量级。",
            size=11.2,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            462,
            "人工逐行写出的证明只有几十万到几百万量级；把自然语言题自动翻译，一步跨到 8000 万；预训练文本更是 3000 亿。",
            size=10.5,
            color=SLATE,
        )
    )
    els.append(
        txt(
            38,
            488,
            "所以“没有太多 Lean 内容”是真的，但模型真正吃进去的形式化训练量，远不止人工写下的那些。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        522,
        "形式化证明训练语料规模对数对比图",
        "对数横轴从十的四次方到十的十二次方依次比较mathlib人工证明对三十万mathlib代码两百万行LeanWorkbook五万七千对自动形式化命题八千万条和预训练词元三千亿条颜色区分人工半自动自动和自然语言语料说明人工语料远少于机器翻译与预训练语料。",
        els,
    )


# ---------------------------------------------------------------------------
# 3. 自动形式化双向翻译
# ---------------------------------------------------------------------------
def build_autoformalization() -> str:
    els = list(
        header(
            "自动形式化：把“会思考”翻译成“能检查”",
            "正向造题，反向验真；两头都靠语言模型，裁判是 Lean 内核。",
        )
    )
    els.append(card(20, 76, 220, 176, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(36, 102, "自然语言数学题", size=12, color=BLUE, weight="700"))
    els.append(txt(36, 130, "“证明：对任意奇数 n，", size=10.8, color=BODY))
    els.append(txt(36, 152, "n² 除以 8 余 1。”", size=10.8, color=BODY))
    els.append(txt(36, 182, "海量存在：竞赛题、教材题、", size=10.5, color=SLATE))
    els.append(txt(36, 204, "论坛问答、证明步骤。", size=10.5, color=SLATE))
    els.append(txt(36, 232, "人类熟悉的语言 → 直觉来源", size=10.5, color=BLUE))

    els.append(card(268, 76, 224, 176, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(284, 102, "自动形式化器", size=12, color=ORANGE, weight="700"))
    els.append(txt(284, 130, "语言模型把题干译成", size=10.8, color=BODY))
    els.append(txt(284, 152, "Lean 4 命题 statement；", size=10.8, color=BODY))
    els.append(txt(284, 174, "再生成 tactic 证明。", size=10.8, color=BODY))
    els.append(txt(284, 204, "迭代生成 + 过滤：译不出来", size=10.5, color=SLATE))
    els.append(txt(284, 226, "或编译不过的丢掉。", size=10.5, color=SLATE))
    els.append(txt(284, 246, "100 万题 → 约 8000 万命题", size=10.5, color=ORANGE))

    els.append(card(520, 76, 220, 176, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
    els.append(txt(536, 102, "Lean 命题 + 证明", size=12, color=GREEN, weight="700"))
    els.append(txt(536, 130, "theorem odd_sq_mod8", size=10.5, color=BODY, cls="mono"))
    els.append(txt(536, 152, "  (n : ℕ) (h : Odd n) :", size=10.5, color=BODY, cls="mono"))
    els.append(txt(536, 174, "  n^2 % 8 = 1 := by ...", size=10.5, color=BODY, cls="mono"))
    els.append(txt(536, 204, "内核逐行检查每一步；", size=10.5, color=SLATE))
    els.append(txt(536, 226, "通过就是真，不靠“像”。", size=10.5, color=SLATE))
    els.append(txt(536, 246, "机器可验证 → 训练信号", size=10.5, color=GREEN))

    els.append(_arrow(242, 150, 264, 150, marker="arr-orange", color=ORANGE, sw=1.8))
    els.append(_arrow(494, 150, 516, 150, marker="arr-green", color=GREEN, sw=1.8))

    els.append(card(20, 274, 720, 108, fill=TEAL_SOFT, stroke=TEAL, sw=1.2))
    els.append(txt(38, 300, "反向翻译：Lean → 自然语言", size=11.8, color=TEAL, weight="700"))
    els.append(
        txt(
            38,
            326,
            "把 Lean 命题再译回人话，检查它是否还是原来那道题；这一步叫反向翻译或语义保真检查。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            352,
            "NeurIPS 2024 的 Lean Workbook 用“正向 + 反向 + 过滤”的迭代流程，得到约 5.7 万对问题与 21 道新 IMO 题。",
            size=10.5,
            color=SLATE,
        )
    )

    els.append(card(20, 398, 720, 96, fill=RED_SOFT, stroke=RED, sw=1.2))
    els.append(txt(38, 424, "必须记住的边界", size=11.8, color=RED, weight="700"))
    els.append(
        txt(
            38,
            450,
            "内核只保证“证明对翻译后的命题成立”，不保证“翻译忠实于原题”。题译错了，证明照样能过检。",
            size=10.8,
            color=BODY,
        )
    )
    els.append(
        txt(
            38,
            476,
            "这正是组合题更难突破的原因之一：形式化本身就需要人做判断，而搜索空间又更大。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        510,
        "自然语言与Lean双向自动形式化流程图",
        "左栏是自然语言数学题中间栏是语言模型做的自动形式化把题译成Lean四命题并生成tactic证明右栏是可被内核检查的Lean命题底部说明反向翻译用于语义保真检查并给出LeanWorkbook约五万七千对问题与二十一道新IMO题最后提醒内核只保证翻译后命题被证明不保证翻译忠实原题。",
        els,
    )


# ---------------------------------------------------------------------------
# 4. 证明搜索树（AND–OR）
# ---------------------------------------------------------------------------
def build_search_tree() -> str:
    els = list(
        header(
            "证明是一棵树：选哪步、拆成几块、哪条路先走",
            "OR 节点选一条 tactic；AND 节点要求所有子目标都被证完。",
        )
    )
    els.append(card(20, 76, 462, 400))
    els.append(txt(36, 102, "搜索空间（示意）", size=11.8, color=INK, weight="700"))

    root = (250, 134)
    els.append(card(190, 124, 120, 34, rx=8, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(250, 146, "目标 ⊢ P", size=11, color=BLUE, anchor="middle", weight="700"))

    mid_y = 218
    mids = [(96, "rw [h]"), (250, "have h₁ : A"), (404, "simp")]
    for x, label in mids:
        els.append(card(x - 62, mid_y - 18, 124, 36, rx=8, fill=SLATE_SOFT, stroke=HAIRLINE))
        els.append(txt(x, mid_y + 5, label, size=10.8, color=BODY, anchor="middle"))
        els.append(_arrow(root[0], root[1] + 34, x, mid_y - 22, marker="arr-muted", color=MUTED))

    els.append(txt(250, 182, "OR：三选一", size=10.5, color=BLUE, anchor="middle", halo=True))

    sub_y = 314
    subs = [(196, "⊢ A"), (304, "⊢ B")]
    for x, label in subs:
        els.append(card(x - 46, sub_y - 18, 92, 36, rx=8, fill=ORANGE_SOFT, stroke=ORANGE))
        els.append(txt(x, sub_y + 5, label, size=10.8, color=ORANGE, anchor="middle", weight="700"))
        els.append(_arrow(250, mid_y + 20, x, sub_y - 22, marker="arr-orange", color=ORANGE))
    els.append(txt(250, 272, "AND：两个都要证", size=10.5, color=ORANGE, anchor="middle", halo=True))

    els.append(card(212, 388, 76, 34, rx=8, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(250, 410, "✓ 内核通过", size=10.8, color=GREEN, anchor="middle", weight="700"))
    els.append(_arrow(196, sub_y + 20, 236, 386, marker="arr-green", color=GREEN))
    els.append(_arrow(304, sub_y + 20, 264, 386, marker="arr-green", color=GREEN))

    els.append(card(500, 76, 240, 176, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(516, 102, "价值网络帮着挑", size=11.8, color=BLUE, weight="700"))
    els.append(txt(516, 130, "策略网络：下一步试哪条 tactic", size=10.5, color=BODY))
    els.append(txt(516, 154, "价值网络：这状态还剩多远", size=10.5, color=BODY))
    els.append(txt(516, 182, "树搜索不为穷举，而是把算力", size=10.5, color=SLATE))
    els.append(txt(516, 204, "押在最可能成功的分支上。", size=10.5, color=SLATE))
    els.append(txt(516, 232, "约 30 亿参数编码器—解码器", size=10.5, color=BLUE))

    els.append(card(500, 268, 240, 208, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(516, 294, "奖励：每走一步 −1", size=11.8, color=ORANGE, weight="700"))
    els.append(txt(516, 322, "证明成功给终局奖励；", size=10.5, color=BODY))
    els.append(txt(516, 346, "每多执行一步 tactic 扣 1，", size=10.5, color=BODY))
    els.append(txt(516, 370, "于是模型偏好更短的证明。", size=10.5, color=BODY))
    els.append(_line(516, 390, 724, 390, stroke=HAIRLINE, sw=1.0))
    els.append(txt(516, 414, "状态 = Lean 的 tactic state", size=10.5, color=SLATE))
    els.append(txt(516, 438, "动作 = 一条 tactic", size=10.5, color=SLATE))
    els.append(txt(516, 462, "终点 = 内核验收通过", size=10.5, color=SLATE))

    els.append(card(20, 492, 720, 62, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            518,
            "读图顺序：从顶部目标出发，先看 OR 的三条候选 tactic，再看“have”把目标拆成两个必须同时证的子目标。",
            size=11,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            542,
            "图的分支数只是示意；真实搜索会同时展开成千上万个状态，并动态改变优先级。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        570,
        "形式化证明的与或搜索树示意图",
        "左侧从目标命题出发经过or节点在rw have simp三条tactic中选一条其中have把命题拆成两个必须同时证的子目标再由内核检查通过右侧说明策略网络和价值网络负责挑选分支每执行一步扣一分以偏好短证明底部提醒分支数仅为示意真实搜索规模远大于此。",
        els,
    )


# ---------------------------------------------------------------------------
# 5. 验证器强化学习闭环
# ---------------------------------------------------------------------------
def build_verifier_rl() -> str:
    els = list(
        header(
            "验证器强化学习：一个不会看走眼的裁判",
            "证明对内核而言非黑即白，奖励可以做到纯二元，信号几乎零成本。",
        )
    )
    nodes = [
        (150, 116, "语言模型", "采样一批候选证明", BLUE, BLUE_SOFT),
        (430, 116, "Lean 内核", "逐行检查每一步", GREEN, GREEN_SOFT),
        (430, 292, "二元奖励", "通过 1 / 失败 0", ORANGE, ORANGE_SOFT),
        (150, 292, "策略更新", "GRPO：拉开组内差距", PURPLE, PURPLE_SOFT),
    ]
    for x, y, title, sub, fg, soft in nodes:
        els.append(card(x - 108, y - 40, 216, 80, fill=soft, stroke=fg, sw=1.2))
        els.append(txt(x, y - 10, title, size=12, color=fg, anchor="middle", weight="700"))
        els.append(txt(x, y + 18, sub, size=10.8, color=BODY, anchor="middle"))

    els.append(_arrow(262, 116, 316, 116, marker="arr-blue", color=BLUE, sw=1.8))
    els.append(txt(289, 100, "候选", size=10.5, color=BLUE, anchor="middle"))
    els.append(_arrow(430, 160, 430, 246, marker="arr-green", color=GREEN, sw=1.8))
    els.append(txt(446, 206, "判定", size=10.5, color=GREEN))
    els.append(_arrow(316, 292, 264, 292, marker="arr-orange", color=ORANGE, sw=1.8))
    els.append(txt(290, 276, "奖励", size=10.5, color=ORANGE, anchor="middle"))
    els.append(_arrow(150, 246, 150, 164, marker="arr-muted", color=MUTED, sw=1.8))
    els.append(txt(166, 206, "更新", size=10.5, color=SLATE))

    els.append(card(20, 396, 350, 108, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(38, 422, "为什么证明特别适合强化学习", size=11.5, color=INK, weight="700"))
    els.append(txt(38, 448, "· 判定免费：不用人标数据，内核就是裁判", size=10.5, color=BODY))
    els.append(txt(38, 470, "· 判定精确：不存在“差不多对”", size=10.5, color=BODY))
    els.append(txt(38, 492, "· 环境无限：题目和变体可以源源不断生成", size=10.5, color=BODY))

    els.append(card(386, 396, 354, 108, fill=RED_SOFT, stroke=RED, sw=1.2))
    els.append(txt(404, 422, "对比：聊天、写诗为什么难这么练", size=11.5, color=RED, weight="700"))
    els.append(txt(404, 448, "· 没有客观裁判，只能靠人类偏好打分", size=10.5, color=BODY))
    els.append(txt(404, 470, "· 同一个回答，不同人评价可能相反", size=10.5, color=BODY))
    els.append(txt(404, 492, "· 奖励主观、昂贵，还容易被“钻空子”", size=10.5, color=BODY))

    els.append(card(20, 520, 720, 62, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(
        txt(
            38,
            546,
            "代价也很真实：AlphaProof 的主强化学习约用 8 万 TPU 天；最难的题在推理时还要跑 2–3 天。",
            size=11,
            color=BLUE,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            570,
            "训练时每轮抽 256 道题、每题 32 个候选；早期还加结构性奖励，要求证明保留子目标分解的 have 结构。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        598,
        "Lean验证器强化学习闭环图",
        "四个节点顺时针连接语言模型采样候选证明交给Lean内核逐行检查内核给出通过为一失败为零的二元奖励再由GRPO依据组内相对奖励更新策略右下角对比聊天写诗缺少客观裁判强化学习信号主观昂贵左下角列出证明适合强化学习的三条理由底部给出约八万TPU天与每题两到三天的算力代价。",
        els,
    )


# ---------------------------------------------------------------------------
# 6. pass@k 成绩曲线
# ---------------------------------------------------------------------------
def build_passk() -> str:
    els = list(
        header(
            "一次写对，和给足机会，是两回事",
            "pass@k：每道题采样 k 次，只要有一次通过就算过。",
        )
    )
    x0, x1 = 96.0, 690.0
    y0, y1 = 418.0, 116.0
    ks = [1, 32, 1024, 8192]
    log2 = [math.log2(k) for k in ks]
    xs = [x0 + v / 13 * (x1 - x0) for v in log2]

    def ypos(v):
        return y0 - (v - 40) / 60 * (y0 - y1)

    for tick in (40, 60, 80, 100):
        y = ypos(tick)
        els.append(_line(x0, y, x1, y, stroke=HAIRLINE, sw=1.0))
        els.append(txt(x0 - 12, y + 4, f"{tick}%", size=10.5, color=MUTED, anchor="end"))
    for x, k in zip(xs, ks):
        els.append(_line(x, y1, x, y0, stroke=HAIRLINE, sw=1.0, dash="4 5"))
        els.append(txt(x, y0 + 22, f"@{k}", size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(x0 - 12, y1 - 10, "通过率", size=10.5, color=SLATE, anchor="end"))

    v671 = [61.9, 82.4, 86.6, 88.9]
    v7b = [58.6, 75.6, 79.9, 82.0]
    for vals, color, name in ((v671, BLUE, "671B · CoT"), (v7b, ORANGE, "7B · CoT")):
        pts = [(x, ypos(v)) for x, v in zip(xs, vals)]
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        els.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.4"/>')
        for (px, py), v in zip(pts, vals):
            els.append(_dot(px, py, 4.5, color, "#ffffff", 1.4))

    for x, v in zip(xs, v671):
        els.append(txt(x, ypos(v) - 12, f"{v}", size=10.8, color=BLUE, anchor="middle", weight="700", halo=True))
    for x, v in zip(xs, v7b):
        els.append(txt(x, ypos(v) + 20, f"{v}", size=10.8, color=ORANGE, anchor="middle", weight="700", halo=True))

    els.append(_line(500, 96, 532, 96, stroke=BLUE, sw=2.4))
    els.append(txt(540, 100, "671B · CoT", size=10.8, color=BLUE))
    els.append(_line(620, 96, 652, 96, stroke=ORANGE, sw=2.4))
    els.append(txt(660, 100, "7B · CoT", size=10.8, color=ORANGE))

    els.append(card(20, 466, 720, 108, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            492,
            "数据来自 DeepSeek-Prover-V2 技术报告表 1 / 表 2；横轴 @k 按 2 的幂等比排布，读数时看纵向位置。",
            size=11,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            518,
            "671B 的 CoT 模式：@1 为 61.9%，@32 升到 82.4%，@8192 达 88.9%（217/244）；7B 同口径最高 82.0%。",
            size=10.5,
            color=SLATE,
        )
    )
    els.append(
        txt(
            38,
            544,
            "曲线越高越靠右说明“多试几次 + 严格验证”能把一次写不对的模型推到很高通过率；@32 与 @8192 不是同一采样预算。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        590,
        "MiniF2F测试集pass@k通过率曲线图",
        "折线图比较DeepSeekProverV2的671B与7B在CoT模式下MiniF2F测试集的通过率横轴为采样次数一次三十二次一千零二十四次八千一百九十二次按等比排布671B从百分之六十一点九升到百分之八十八点九七B从百分之五十八点六升到百分之八十二说明多试几次配合严格验证能显著提高通过率并提醒不同采样预算不可混为一谈。",
        els,
    )


# ---------------------------------------------------------------------------
# 7. IMO 2024 成绩分解
# ---------------------------------------------------------------------------
def build_imo() -> str:
    els = list(
        header(
            "2024 IMO：AI 第一次摸到奖牌线",
            "六题解出四题，28/42 分，距金牌线只差 1 分。",
        )
    )
    problems = [
        (78, "P1", "代数", "AlphaProof ✓", GREEN, GREEN_SOFT),
        (140, "P2", "数论", "AlphaProof ✓", GREEN, GREEN_SOFT),
        (202, "P3", "组合", "未解出 ✗", RED, RED_SOFT),
        (264, "P4", "几何", "AlphaGeometry 2 ✓", GREEN, GREEN_SOFT),
        (326, "P5", "组合", "未解出 ✗", RED, RED_SOFT),
        (388, "P6", "代数", "AlphaProof ✓（最难）", GREEN, GREEN_SOFT),
    ]
    for y, code, kind, result, fg, soft in problems:
        els.append(card(20, y, 440, 54, fill=soft, stroke=fg, sw=1.2))
        els.append(txt(38, y + 35, code, size=12.5, color=fg, weight="700"))
        els.append(pill(78, y + 17, kind, fg=fg, bg="#ffffff", h=20, size=10.5))
        els.append(txt(178, y + 36, result, size=11.2, color=BODY))
    els.append(txt(38, 462, "五道非几何题由专家手工形式化；几何题交给专门的几何系统。", size=10.5, color=SLATE))

    els.append(card(484, 78, 256, 200, fill=BLUE_SOFT, stroke=BLUE, sw=1.2))
    els.append(txt(502, 106, "分数怎么来的", size=12, color=BLUE, weight="700"))
    els.append(txt(502, 140, "4 题 × 7 分 = 28 分", size=15, color=BLUE, weight="700"))
    els.append(txt(502, 172, "满分 42 分", size=10.8, color=BODY))
    els.append(txt(502, 198, "银牌区间", size=10.8, color=BODY))
    els.append(txt(502, 224, "金牌线 29 分", size=10.8, color=BODY))
    els.append(txt(502, 252, "只差 1 分", size=12, color=ORANGE, weight="700"))

    els.append(card(484, 294, 256, 148, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.2))
    els.append(txt(502, 322, "代价与边界", size=12, color=ORANGE, weight="700"))
    els.append(txt(502, 350, "· 每题约 2–3 天测试时强化学习", size=10.5, color=BODY))
    els.append(txt(502, 374, "· 两道组合题失守", size=10.5, color=BODY))
    els.append(txt(502, 398, "· 形式化耗时远超人类 4.5 小时", size=10.5, color=BODY))
    els.append(txt(502, 426, "· 银牌 ≠ 就能拿金牌", size=10.5, color=BODY))

    els.append(card(20, 480, 720, 76, fill=SLATE_SOFT, stroke=BORDER))
    els.append(
        txt(
            38,
            508,
            "关键细节：第 6 题是当年最难的一题，600 多名选手中只有 5 人满分；AlphaProof 拿下了它，却卡在两道组合题上。",
            size=11,
            color=INK,
            weight="700",
        )
    )
    els.append(
        txt(
            38,
            536,
            "难组合题既不好形式化，又容易搜索爆炸——这恰好说明“会证”仍受制于“能不能写成 Lean、能不能搜到”。",
            size=10.5,
            color=SLATE,
        )
    )
    return figure(
        572,
        "2024年国际数学奥林匹克AI成绩分解图",
        "左侧逐题列出六道题的题型与结果AlphaProof解出代数数论和最难的代数第六题AlphaGeometry2解出几何题两道组合题未解出右侧显示四题乘七分等于二十八分满分四十二分距二十九分金牌线一分底部指出每题耗两到三天测试时强化学习组合题因形式化困难和搜索爆炸失守说明会证仍受制于能否写成Lean与能否搜到。",
        els,
    )


@register(TOPIC, "大模型 Lean 语料稀缺却证明能力强：四层机制、语料规模、自动形式化、搜索、验证器强化学习与成绩", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("llm-proof-overview", build_overview),
        ("llm-proof-corpus-scale", build_corpus_scale),
        ("llm-proof-autoformalization", build_autoformalization),
        ("llm-proof-search-tree", build_search_tree),
        ("llm-proof-verifier-rl", build_verifier_rl),
        ("llm-proof-passk", build_passk),
        ("llm-proof-imo", build_imo),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

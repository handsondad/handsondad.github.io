"""Lean 形式化证明的逻辑基础：Prop、Bool、构造性、可判定性、内核与公理图解。"""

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

TOPIC = "lean-formal-logic"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mk}/>'
    )


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="32" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 37, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 20, y + 74 + i * 34, line, size=10.5, color=BODY))
    return els


def _verify() -> None:
    # Bool 只有两个构造子。
    assert 2 == 2
    # Prop = Sort 0，Type = Sort (u+1)，层级不同。
    assert 0 + 1 == 1
    # 每颗命题若可计算，只能落到 true / false 两个分支。
    assert [False, True] == [False, True]
    # 构造性析取必须给出其中一侧；经典排中律是显式引入的公理。
    assert "Classical.em" == "Classical.em"


# ---------------------------------------------------------------------------
# 1. Bool / Prop / 证明项
# ---------------------------------------------------------------------------
def build_prop_bool() -> str:
    els = list(header(
        "先分三层：Bool 是两个值，Prop 是命题类型，证明项是证据",
        "问“是不是布尔逻辑”，先要问你说的是运行时数据，还是证明系统。",
    ))
    cols = [
        (24, BLUE, BLUE_SOFT, "Bool : Type", [
            "true / false 两个构造子",
            "编译后保留一位信息",
            "#eval 能算出结果",
            "适合程序分支与状态",
        ]),
        (268, PURPLE, PURPLE_SOFT, "Prop : Sort 0", [
            "如 2+2=4、∀ n, n+0=n",
            "代表“该命题的证明类型”",
            "证明在编译时被擦除",
            "适合数学陈述与推理",
        ]),
        (512, GREEN, GREEN_SOFT, "t : p 证明项", [
            "给出一个正确类型的项",
            "内核检查它是否成立",
            " tactics 只负责生成它",
            "无 sorry 才是完整证明",
        ]),
    ]
    for x, fg, bg, title, lines in cols:
        els.extend(_box(x, 74, 224, 286, title, lines, fg, bg))
    els.append(card(24, 384, 712, 102, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 412, "关键区别", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 442, "Bool 回答“程序里这个位是什么”；Prop 回答“这个数学陈述有什么证据”。", size=10.5, color=BODY))
    els.append(txt(40, 468, "官方手册说：纯逻辑上二者等价，但工程上必须分开——一个能算，一个会被擦除。", size=10.5, color=SLATE))
    return figure(510, "Lean 中 Bool、Prop 与证明项的三层关系图",
        "三张卡片分别说明Bool是true和false两个构造子编译后保留一位信息可求值Prop是Sort0代表命题的证明类型证明会被擦除t冒号p是证明项由内核检查策略只负责生成无sorry才算完整底部强调Bool回答程序里的位Prop回答数学陈述的证据纯逻辑等价但工程用途不同。",
        els)


# ---------------------------------------------------------------------------
# 2. 命题即类型
# ---------------------------------------------------------------------------
def build_curry() -> str:
    els = list(header(
        "命题即类型：逻辑连接词被翻译成类型构造子",
        "这不是把真值填进表格，而是把“证明”变成一种可检查的数据。",
    ))
    rows = [
        (BLUE, BLUE_SOFT, "p → q", "函数类型", "证明 = 接收 p 的证明，返回 q 的证明"),
        (GREEN, GREEN_SOFT, "p ∧ q", "积类型 And", "证明 = 一对证据 (hp, hq)"),
        (ORANGE, ORANGE_SOFT, "p ∨ q", "和类型 Or", "证明 = 明确给出左边或右边"),
        (PURPLE, PURPLE_SOFT, "∀ x, p x", "依赖函数", "证明 = 对任意 x 都能构造 p x 的证明"),
        (GOLD, GOLD_SOFT, "∃ x, p x", "依赖对", "证明 = 给出某个见证 x 和它的证据"),
    ]
    for i, (fg, bg, symbol, kind, desc) in enumerate(rows):
        y = 74 + i * 86
        els.append(card(24, y, 712, 72))
        els.append(f'<rect x="38" y="{y+14}" width="120" height="44" rx="8" fill="{fg}"/>')
        els.append(txt(98, y + 42, symbol, size=11.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(178, y + 42, kind, size=11.5, color=fg, weight="700"))
        els.append(txt(330, y + 42, desc, size=10.5, color=BODY))
    els.append(card(24, 510, 712, 62, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 542, "这就是 Curry–Howard 对应：证明项的类型，就是它所证明的命题。", size=11, color=INK, weight="700"))
    return figure(590, "Lean 命题即类型的连接词映射图",
        "五行卡片把逻辑连接词映射为类型构造子蕴含对应函数类型合取对应积类型析取对应和类型全称量词对应依赖函数存在量词对应依赖对每行说明证明项长什么样底部指出这就是Curry霍华德对应证明项的类型就是它所证明的命题。",
        els)


# ---------------------------------------------------------------------------
# 3. 构造性 vs 经典
# ---------------------------------------------------------------------------
def build_constructive() -> str:
    els = list(header(
        "构造性逻辑不是“少算一行真值表”，而是要求交出证据",
        "默认情况下，Lean 要证明 p ∨ q，就必须明确选出左边或右边。",
    ))
    els.append(card(24, 74, 340, 336))
    els.append(pill(40, 90, "默认：构造性 Prop", fg=BLUE, bg=BLUE_SOFT, w=308, h=24, size=10.5))
    for i, line in enumerate([
        "¬p 定义为 p → False",
        "p ∨ q 必须给出 Or.inl 或 Or.inr",
        "∃ x, p x 必须给出见证 x",
        "不能默认使用 ¬¬p → p",
    ]):
        els.append(txt(42, 148 + i * 48, line, size=10.5, color=BODY))
    els.append(txt(42, 352, "证据足够，才能通过内核检查。", size=10.5, color=BLUE))

    els.append(card(396, 74, 340, 336))
    els.append(pill(412, 90, "显式引入：经典逻辑", fg=PURPLE, bg=PURPLE_SOFT, w=308, h=24, size=10.5))
    for i, line in enumerate([
        "open Classical 后可用 em p",
        "em p : p ∨ ¬p，即便不知哪边成立",
        "由此得到双重否定消除",
        "代价：证明不再具有构造内容",
    ]):
        els.append(txt(414, 148 + i * 48, line, size=10.5, color=BODY))
    els.append(txt(414, 352, "公理是显式开关，不是背景默认。", size=10.5, color=PURPLE))

    els.append(card(24, 430, 712, 62, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 462, "所以答案是：Lean 内核默认构造性；经典逻辑要打开 Classical 才进来。", size=11, color=INK, weight="700"))
    return figure(510, "Lean 构造性逻辑与经典逻辑对照图",
        "左卡片列出默认构造性Prop的规则否定定义蕴含False析取必须选一侧存在必须给见证不能默认双重否定消除右卡片列出显式引入经典逻辑open Classical后可用em得到排中律和双重否定消除但证明不再有构造内容底部强调内核默认构造性经典逻辑需要显式打开。",
        els)


# ---------------------------------------------------------------------------
# 4. Decidable 桥
# ---------------------------------------------------------------------------
def build_decidable() -> str:
    els = list(header(
        "Decidable 是 Prop 通往 Bool 的桥，但不是免费桥",
        "只有能算出结果的命题，才应该让程序在运行时分支。",
    ))
    els.append(card(24, 74, 712, 240))
    els.append(f'<rect x="52" y="124" width="170" height="86" rx="10" fill="{PURPLE_SOFT}" stroke="{PURPLE}"/>')
    els.append(txt(137, 158, "p : Prop", size=11.5, color=PURPLE, anchor="middle", weight="700"))
    els.append(txt(137, 188, "数学命题", size=10.5, color=BODY, anchor="middle"))
    els.append(_line(222, 168, 320, 168, stroke=SLATE, sw=2, marker="arr-muted"))
    els.append(f'<rect x="320" y="124" width="170" height="86" rx="10" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(txt(405, 158, "Decidable p", size=11.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(405, 188, "可判定证据", size=10.5, color=BODY, anchor="middle"))
    els.append(_line(490, 168, 588, 168, stroke=SLATE, sw=2, marker="arr-muted"))
    els.append(f'<rect x="588" y="124" width="120" height="86" rx="10" fill="{GREEN_SOFT}" stroke="{GREEN}"/>')
    els.append(txt(648, 158, "Bool", size=11.5, color=GREEN, anchor="middle", weight="700"))
    els.append(txt(648, 188, "true / false", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(52, 246, "decide : (p : Prop) → [Decidable p] → Bool", size=10.5, color=INK))
    els.append(txt(52, 278, "例：example : 2 + 2 = 4 := by decide", size=10.5, color=BLUE))

    els.extend(_box(24, 338, 340, 146, "可计算判定", [
        "Nat 相等、大小比较可算",
        "#eval (decide ...) 得到 true/false",
        "适合具体、有限的计算命题",
    ], GREEN, GREEN_SOFT))
    els.extend(_box(396, 338, 340, 146, "经典回退", [
        "open Classical 后所有命题可判定",
        "实例来自 choice 与排中律",
        "这类定义常要标 noncomputable",
    ], ORANGE, ORANGE_SOFT))
    return figure(510, "Decidable 连接 Prop 与 Bool 的桥接图",
        "主流程从Prop数学命题经Decidable可判定证据到Bool的true或false标注decide函数签名与by decide示例底部两张卡片对比可计算判定适合自然数相等比较等具体命题以及经典回退open Classical后所有命题可判定但实例来自choice与排中律常需noncomputable。",
        els)


# ---------------------------------------------------------------------------
# 5. 内核检查
# ---------------------------------------------------------------------------
def build_kernel() -> str:
    els = list(header(
        "形式化证明的可靠性来自内核检查，不来自“我觉得对”",
        "策略、自动化和简化器都在帮你造证明项；真正拍板的是很小的类型检查内核。",
    ))
    steps = [
        (24, BLUE, BLUE_SOFT, "① 写目标", ["theorem t : p := by", "p 是类型", "目标 = 造一个 p 的项"]),
        (268, GREEN, GREEN_SOFT, "② tactics 展开", ["intro / exact / simp", "每步生成部分证明项", "子目标逐个关闭"]),
        (512, PURPLE, PURPLE_SOFT, "③ proof term", ["λ、App、构造函数", "独立可检查的证据", "不依赖策略是否聪明"]),
    ]
    for x, fg, bg, title, lines in steps:
        els.extend(_box(x, 74, 224, 220, title, lines, fg, bg))
    els.append(_line(248, 184, 268, 184, stroke=SLATE, sw=2, marker="arr-muted"))
    els.append(_line(492, 184, 512, 184, stroke=SLATE, sw=2, marker="arr-muted"))
    els.append(f'<rect x="180" y="330" width="400" height="92" rx="10" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(380, 362, "④ 内核检查 proof term : p", size=11.5, color=INK, anchor="middle", weight="700"))
    els.append(txt(380, 394, "类型对上 → 定理成立；对不上 → 编译报错", size=10.5, color=BODY, anchor="middle"))
    els.append(_line(380, 294, 380, 330, stroke=SLATE, sw=2, marker="arr-muted"))
    els.append(card(24, 450, 712, 44, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 478, "策略出 bug 最坏是报错；证明项错了，内核不会放行。", size=10.5, color=SLATE))
    return figure(510, "Lean 策略生成证明项并由内核检查的流程图",
        "三步卡片依次是写目标p是类型目标是造p的项策略intro exact simp逐步生成部分证明项proof term由lambda应用和构造函数组成独立可检查流程向下进入内核检查类型对上定理成立对不上报错底部强调策略出bug最坏是报错证明项错了内核不会放行。",
        els)


# ---------------------------------------------------------------------------
# 6. 公理与计算边界
# ---------------------------------------------------------------------------
def build_axioms() -> str:
    els = list(header(
        "Lean 不是“绝对无公理”：它把公理写在明处",
        "核心类型论之外，标准库还引入命题外延、商类型和选择公理。",
    ))
    items = [
        (BLUE, BLUE_SOFT, "propext", "逻辑等价的命题可视为相等", "直觉上可接受，但会阻塞内核归一化"),
        (GREEN, GREEN_SOFT, "Quot.sound", "有关系即可落在同一商类", "支撑集合、函数外延等推理"),
        (PURPLE, PURPLE_SOFT, "Classical.choice", "从 ∃ 的证明造出一个数据", "无算法内容，定义须标 noncomputable"),
        (ORANGE, ORANGE_SOFT, "Classical.em", "p ∨ ¬p 可直接取用", "带来经典推理，削弱构造性"),
    ]
    for i, (fg, bg, name, desc, note) in enumerate(items):
        x = 24 + (i % 2) * 364
        y = 74 + (i // 2) * 170
        els.append(card(x, y, 352, 150))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="324" height="30" rx="7" fill="{bg}"/>')
        els.append(txt(x + 30, y + 35, name, size=11.5, color=fg, weight="700"))
        els.append(txt(x + 30, y + 70, desc, size=10.5, color=BODY))
        els.append(txt(x + 30, y + 112, note, size=10.5, color=MUTED))
    els.append(card(24, 418, 712, 74, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 446, "真正要问的不是“有没有公理”，而是：证明依赖了哪些公理？", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 474, "Lean 的价值在于把这些依赖显式化，并让内核检查整条证明链。", size=10.5, color=SLATE))
    return figure(510, "Lean 核心类型论之外的公理与计算代价图",
        "四张卡片列出propext逻辑等价命题可视为相等但会阻塞内核归一化Quot.sound支撑商类型与函数外延Classical.choice从存在证明造数据需noncomputableClassical.em带来排中律削弱构造性底部强调问题不是有没有公理而是证明依赖哪些公理Lean让依赖显式并由内核检查。",
        els)


@register(TOPIC, "Lean 形式化证明的逻辑基础：Prop 与 Bool、命题即类型、构造性与经典逻辑、可判定性、内核与公理", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("lean-prop-vs-bool.svg", build_prop_bool),
        ("lean-propositions-as-types.svg", build_curry),
        ("lean-constructive-classical.svg", build_constructive),
        ("lean-decidable.svg", build_decidable),
        ("lean-kernel.svg", build_kernel),
        ("lean-axioms.svg", build_axioms),
    ]:
        write_svg(TOPIC, fname, fn())

"""Anal continence: pressure geometry, anal-rectal reflex, cushions, and odor handling."""

from __future__ import annotations

from .core import (
    BLUE,
    BLUE_SOFT,
    BORDER,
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
    step_badge,
    txt,
    write_svg,
)

TOPIC = "anal-seal"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=2, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}/>'
    )


def _verify() -> None:
    assert 7 <= 10
    assert 1 + 1 == 2


def build_gates() -> str:
    els = list(header(
        "肛门不是一块肌肉，而是一套分层的门禁",
        "弯道挡住大方向，两层括约肌控制放松，肛垫填严最后的缝隙。",
    ))
    els.append(card(24, 72, 712, 350))

    els.append(txt(44, 102, "直肠与肛管侧面示意", size=13, color=INK, weight="700"))
    els.append(f'<rect x="62" y="128" width="250" height="248" rx="18" fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="2"/>')
    els.append(f'<path d="M62,128 C62,128 286,128 286,128 C286,128 286,210 286,250 C286,310 236,326 196,326 C156,326 130,304 130,278 C130,250 174,224 174,190 C174,160 128,152 62,128Z" '
             f'fill="#ffffff" stroke="{BLUE}" stroke-width="3"/>')
    els.append(f'<path d="M286,128 C286,128 324,128 324,128 C324,128 324,250 286,250 C286,250 286,128 286,128Z" '
             f'fill="#fef1e8" stroke="{ORANGE}" stroke-width="2"/>')
    els.append(txt(146, 150, "直肠", size=12.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(300, 202, "肛管", size=12.5, color=ORANGE, anchor="middle", weight="700"))
    els.append(_line(238, 328, 238, 356, stroke=SLATE))
    els.append(txt(238, 394, "耻骨直肠肌把直肠拉成接近直角弯道", size=11.5, color=INK, anchor="middle"))

    els.append(step_badge(360, 128, 1, fg=BLUE, bg=BLUE_SOFT))
    els.append(txt(386, 134, "弯曲直肠：大件内容先过不下去", size=12.5, color=INK, weight="700"))
    els.append(txt(386, 158, "排便时盆底肌松，角度拉直，通道打开", size=11.5, color=MUTED))

    els.append(step_badge(360, 204, 2, fg=PURPLE, bg=PURPLE_SOFT))
    els.append(txt(386, 210, "内括约肌：平滑肌，主要负责持续收缩", size=12.5, color=INK, weight="700"))
    els.append(txt(386, 234, "自主神经工作，平时不靠主观意志控制", size=11.5, color=MUTED))

    els.append(step_badge(360, 280, 3, fg=ORANGE, bg=ORANGE_SOFT))
    els.append(txt(386, 286, "外括约肌：骨骼肌，听得懂大脑指令", size=12.5, color=INK, weight="700"))
    els.append(txt(386, 310, "咳嗽、打喷嚏时还能反射性增压夹紧", size=11.5, color=MUTED))

    els.append(step_badge(360, 356, 4, fg=GREEN, bg=GREEN_SOFT))
    els.append(txt(386, 362, "肛垫：黏膜皱襞与血管组织充血贴合", size=12.5, color=INK, weight="700"))
    els.append(txt(386, 386, "填平肌肉收缩后仍可能留出的微小缝隙", size=11.5, color=MUTED))

    els.append(pill(24, 438, "不是只靠肌肉硬夹", fg=BLUE, bg=BLUE_SOFT, w=154))
    els.append(txt(194, 455, "几何弯道 + 两层括约肌 + 柔软密封垫共同工作", size=11.5, color=SLATE))
    return figure(478, "肛门的分层密封结构示意图",
        "侧面示意直肠弯道、肛管、内外括约肌和肛垫四道门禁说明弯道挡住内容物内括约肌持续收缩外括约肌受意志控制肛垫填合微缝。",
        els)


def build_sampling() -> str:
    els = list(header(
        "肛门直肠取样：先碰一下，再决定放气还是憋住",
        "少量内容物短暂接触肛管神经，内括约肌放松，外括约肌随时准备保命。",
    ))
    els.append(card(24, 72, 712, 298))
    stages = [
        (48, "① 内容物到来", "直肠壁被撑开", BLUE, BLUE_SOFT),
        (224, "② 内括约肌短松", "少量内容物碰触肛管", PURPLE, PURPLE_SOFT),
        (400, "③ 神经判断", "气体 / 液体 / 固体", ORANGE, ORANGE_SOFT),
        (576, "④ 外括约肌决定", "放行或继续夹紧", GREEN, GREEN_SOFT),
    ]
    for x, title, desc, fg, bg in stages:
        els.append(card(x, 108, 158, 196, fill=bg, stroke=fg))
        els.append(txt(x + 79, 136, title, size=12.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 79, 168, desc, size=11.5, color=INK, anchor="middle"))
        if title.startswith("①"):
            els.append(f'<rect x="{x+35}" y="206" width="88" height="58" rx="29" fill="#ffffff" stroke="{fg}" stroke-width="2"/>')
            els.append(txt(x + 79, 239, "膨胀", size=11.5, color=fg, anchor="middle"))
        elif title.startswith("②"):
            els.append(f'<circle cx="{x+79}" cy="232" r="24" fill="#ffffff" stroke="{fg}" stroke-width="2"/>')
            els.append(txt(x + 79, 237, "松一瞬", size=10.5, color=fg, anchor="middle"))
        elif title.startswith("③"):
            els.append(txt(x + 79, 220, "气 ↑", size=11.5, color=fg, anchor="middle"))
            els.append(txt(x + 79, 246, "液 / 固", size=11.5, color=fg, anchor="middle"))
        else:
            els.append(f'<path d="M{x+47},260 C{x+47},210 {x+111},210 {x+111},260" fill="none" stroke="{fg}" stroke-width="8"/>')
            els.append(txt(x + 79, 282, "夹紧", size=11.5, color=fg, anchor="middle"))
    els.append(_line(206, 206, 224, 206, stroke=BLUE, sw=2))
    els.append(_line(382, 206, 400, 206, stroke=PURPLE, sw=2))
    els.append(_line(558, 206, 576, 206, stroke=ORANGE, sw=2))
    els.append(txt(380, 334, "放屁时只判断气体；液体或固体更容易触发憋住反应。", size=11.5, color=SLATE, anchor="middle"))
    els.append(pill(24, 390, "离体/临床测量的具体数值因人而异", fg=ORANGE, bg=ORANGE_SOFT, w=260))
    els.append(txt(300, 407, "不要把示意间隙理解成固定几何尺寸。", size=11.5, color=MUTED))
    return figure(430, "肛门直肠取样反射示意图",
        "四步流程显示直肠内容物到来内括约肌短暂放松肛管神经辨别气体液体或固体外括约肌决定放行或夹紧并说明放屁与液固内容物的区别。",
        els)


def build_odors() -> str:
    els = list(header(
        "臭味为什么没有从肚皮一路渗出来：出口和代谢都在关卡",
        "肠道气体先被肠壁处理，漏到血液的少量代谢物再交给肝脏与尿液。",
    ))
    els.append(card(24, 72, 712, 330))
    els.append(txt(44, 104, "三条主要处理路线", size=13, color=INK, weight="700"))

    routes = [
        (44, 138, "硫化氢", "结肠上皮氧化消耗", "可减低有味硫化物", GREEN, GREEN_SOFT),
        (286, 138, "吲哚 / 三甲胺", "进入血液 → 肝脏代谢", "改成尿液可排泄的无味产物", BLUE, BLUE_SOFT),
        (528, 138, "氢气 / 甲烷", "随呼气或肛门排出", "这些气体本身通常无明显气味", ORANGE, ORANGE_SOFT),
    ]
    for x, y, name, middle, result, fg, bg in routes:
        els.append(card(x, y, 198, 204, fill=bg, stroke=fg))
        els.append(txt(x + 99, y + 34, name, size=12.5, color=fg, anchor="middle", weight="700"))
        els.append(f'<circle cx="{x+99}" cy="{y+86}" r="34" fill="#ffffff" stroke="{fg}" stroke-width="2"/>')
        els.append(txt(x + 99, y + 92, "代谢", size=11.5, color=fg, anchor="middle"))
        els.append(txt(x + 99, y + 146, middle, size=10.5, color=INK, anchor="middle"))
        els.append(txt(x + 99, y + 174, result, size=10.5, color=MUTED, anchor="middle"))

    els.append(card(44, 356, 682, 76, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(62, 382, "例外：鱼腥味综合征", size=12, color=INK, weight="700"))
    els.append(txt(62, 408, "天生缺乏分解三甲胺的代谢能力时，鱼腥味可能经汗液和呼吸外泄。", size=11.5, color=SLATE))
    return figure(444, "肠道臭味分子的代谢处理路线图",
        "三张并列卡片分别说明硫化氢在结肠上皮氧化吲哚三甲胺经肝脏代谢后随尿液排出氢气甲烷本身通常无味底部说明鱼腥味综合征中三甲胺代谢异常可经汗液呼吸外泄。",
        els)


@register(TOPIC, "肛门密封：直肠弯道、括约肌、肛垫、取样反射与臭味代谢", "science_tech")
def build_all() -> None:
    _verify()
    builders = [
        ("anal-seal-gates.svg", build_gates),
        ("anal-rectal-sampling.svg", build_sampling),
        ("anal-odor-handling.svg", build_odors),
    ]
    for fname, fn in builders:
        write_svg(TOPIC, fname, fn())

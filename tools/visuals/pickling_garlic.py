"""腌蒜变绿与腌制化学：反应链、低温数据、蓝黄混色、亚硝峰与腌制现象图谱的原创 SVG 图解。"""

from __future__ import annotations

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

TOPIC = "pickling-garlic"

RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.5, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}/>'
    )


def _dot(cx, cy, r=3.5, fill=BLUE):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="#ffffff" stroke-width="1"/>'


def _verify() -> None:
    # 2023 Food Chemistry 五个温度下 25 天后 1-PeCSO(mAU)
    pecso = {4: 753.60, 8: 921.85, 16: 756.75, 24: 394.35, 30: 290.70}
    assert pecso[8] > pecso[16] > pecso[4] > pecso[24] > pecso[30]
    low = sum(pecso[t] for t in (4, 8, 16)) / 3
    high = sum(pecso[t] for t in (24, 30)) / 2
    assert low > high and 2.3 < low / high < 2.4
    # 2009 Food Chemistry 三种黄色素分子式的分子量（C=12,H=1,N=14,O=16）
    def mw(c, h, n, o):
        return 12 * c + h + 14 * n + 16 * o
    assert mw(16, 16, 2, 4) == 300
    assert mw(22, 28, 2, 4) == 384
    assert mw(24, 32, 2, 4) == 412
    # 蓝+黄混色示意：蓝 60% + 黄 40% 落在绿色区间（RGB 示意）
    b, y = (30, 90, 180), (235, 190, 40)
    mix = tuple(0.6 * b[i] + 0.4 * y[i] for i in range(3))
    assert mix[1] > mix[0] and mix[1] > mix[2]
    # 亚硝酸盐限量 20 mg/kg，峰值 >100 mg/kg 约为 5 倍
    assert 100 / 20 == 5


# ---------------------------------------------------------------------------
# 1. 反应链：从蒜氨酸到蓝+黄
# ---------------------------------------------------------------------------
def build_pathway() -> str:
    els = list(header(
        "一颗白蒜怎么变绿：四步反应链而不是一步染色",
        "低温唤醒前体，醋让酶与底物相遇；先是蓝色素，再慢慢转出黄色素。",
    ))
    steps = [
        (24, BLUE, BLUE_SOFT, "① 低温唤醒", ["4–15℃ 贮藏数周", "γ-谷氨酰转肽酶活跃", "生成 1-PeCSO 前体"]),
        (212, PURPLE, PURPLE_SOFT, "② 醋破膜", ["醋酸提高膜通透性", "液泡里的蒜氨酸酶", "遇上细胞质含硫底物"]),
        (400, ORANGE, ORANGE_SOFT, "③ 酶促裂解", ["蒜氨酸酶切 1-PeCSO", "生成硫代亚磺酸酯", "与氨基酸缩合成吡咯前体"]),
        (588, GREEN, GREEN_SOFT, "④ 蓝 + 黄", ["先出蒜蓝素（蓝）", "丙酮酸参与出黄色素", "蓝黄叠加 = 翠绿"]),
    ]
    for x, fg, bg, title, lines in steps:
        els.append(card(x, 74, 148, 330))
        els.append(f'<rect x="{x+12}" y="88" width="124" height="30" rx="7" fill="{bg}"/>')
        els.append(txt(x + 74, 109, title, size=11.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 18, 156 + i * 52, line, size=10.5, color=BODY))
        if x < 588:
            els.append(_line(x + 148, 234, x + 210, 234, stroke=SLATE, sw=1.6))
            els.append(f'<path d="M{x+205},229 L{x+212},234 L{x+205},239" fill="none" stroke="{SLATE}" stroke-width="1.6"/>')
    els.append(card(24, 424, 712, 142, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 450, "三个常见误会", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 478, "① 绿色不是叶绿素：腌制避光，也没有叶绿体在工作。", size=10.5, color=BODY))
    els.append(txt(40, 504, "② 绿色不是单一色素：蓝色素与黄色素同时存在，才有翠绿观感。", size=10.5, color=BODY))
    els.append(txt(40, 530, "③ 不是农药或铜锅染色：反应不需要金属离子，纯含硫化学就够。", size=10.5, color=BODY))
    els.append(txt(40, 556, "继续放久蓝色素转成黄色素，腊八蒜会从绿转黄——这是正常轨迹。", size=10.5, color=MUTED))
    return figure(590, "腌蒜变绿的四步反应链图",
        "四张卡片从左到右依次为低温唤醒生成1-PeCSO前体醋使蒜氨酸酶与含硫底物相遇酶促裂解生成硫代亚磺酸酯并与氨基酸缩合最后蓝色素与黄色素叠加呈现翠绿底部列出三个常见误会绿色不是叶绿素不是单一色素也不是农药或金属染色并说明久放转黄属正常。",
        els)


# ---------------------------------------------------------------------------
# 2. 低温数据：2023 Food Chemistry 五温度点
# ---------------------------------------------------------------------------
def build_temperature() -> str:
    els = list(header(
        "低温到底做了什么：五个温度下的色素前体账",
        "2023 年《Food Chemistry》把蒜在 4/8/16/24/30℃ 存 25 天，测关键前体 1-PeCSO。",
    ))
    data = [(4, 753.60), (8, 921.85), (16, 756.75), (24, 394.35), (30, 290.70)]
    x0, y0, w, h = 80, 96, 600, 300
    els.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
    for v in (0, 250, 500, 750, 1000):
        yy = y0 + h - v / 1000 * h
        els.append(_line(x0, yy, x0 + w, yy, stroke=HAIRLINE, sw=1))
        els.append(txt(x0 - 10, yy + 4, str(v), size=10.5, color=MUTED, anchor="end"))
    els.append(txt(40, y0 - 12, "1-PeCSO (mAU)", size=10.5, color=MUTED))
    bw = 58
    for i, (t, v) in enumerate(data):
        cx = x0 + 62 + i * 116
        bh = v / 1000 * h
        color = BLUE if t <= 16 else GOLD
        els.append(f'<rect x="{cx-bw/2}" y="{y0+h-bh}" width="{bw}" height="{bh}" rx="5" fill="{color}" fill-opacity="0.85"/>')
        els.append(txt(cx, y0 + h - bh - 8, f"{v:.0f}", size=10.5, color=color, anchor="middle", weight="700"))
        els.append(txt(cx, y0 + h + 20, f"{t}℃", size=11.5, color=INK, anchor="middle", weight="700"))
    els.append(pill(430, 70, "低温组 4/8/16℃", fg=BLUE, bg=BLUE_SOFT, w=130, h=22, size=10.5))
    els.append(pill(570, 70, "常温组 24/30℃", fg=GOLD, bg=GOLD_SOFT, w=126, h=22, size=10.5))
    els.append(card(24, 418, 712, 148, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 444, "读图要点", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 470, "低温三组前体都在 750–922 mAU，高温两组只有 291–394 mAU；组均约 811 对 343，差 2.4 倍。", size=10.5, color=BODY))
    els.append(txt(40, 496, "8℃ 反而最高：并非越冷越好，低温通过谷胱甘肽与 NADPH 代谢给前体合成供能。", size=10.5, color=BODY))
    els.append(txt(40, 522, "转录组研究另发现：4℃ 存 0/10/15/40 天，绿变逐渐加深，7 个蒜氨酸酶基因与 5 个 GGT 基因上调。", size=10.5, color=BODY))
    els.append(txt(40, 548, "所以腊八前后腌制不是玄学：那段时间的温度刚好把前体储备推到高位。", size=10.5, color=MUTED))
    return figure(590, "低温贮藏提升蒜绿变前体1-PeCSO的柱状图",
        "柱状图展示2023年Food Chemistry论文中大蒜在4摄氏度8摄氏度16摄氏度24摄氏度30摄氏度贮藏25天后1-PeCSO含量分别为753.60 921.85 756.75 394.35和290.70 mAU低温三组均值约811高于高温两组均值约343约2.4倍其中8摄氏度最高说明并非越冷越好底部说明低温通过谷胱甘肽与NADPH代谢供能以及转录组发现的基因上调。",
        els)


# ---------------------------------------------------------------------------
# 3. 蓝 + 黄 = 绿：混色与色素分子
# ---------------------------------------------------------------------------
def build_pigments() -> str:
    els = list(header(
        "翠绿是两笔颜色：蓝色素尚未退场，黄色素已经登场",
        "先生成的蓝色素不稳定，会继续转化；黄色素由丙酮酸与吡咯类前体二聚而成。",
    ))
    els.append(card(24, 74, 340, 250))
    els.append(txt(40, 100, "① 蓝色素（蒜蓝素）", size=11.5, color=BLUE, weight="700"))
    els.append(f'<rect x="40" y="116" width="308" height="86" rx="8" fill="{BLUE}"/>')
    els.append(txt(194, 168, "先出现 · 不稳定", size=12, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(40, 228, "含硫前体 + 氨基酸 → 吡咯类色素前体", size=10.5, color=BODY))
    els.append(txt(40, 256, "存放中蓝色素比例逐渐下降", size=10.5, color=MUTED))
    els.append(txt(40, 288, "≈ 590 nm 一侧的吸收贡献", size=10.5, color=MUTED))
    els.append(card(396, 74, 340, 250))
    els.append(txt(412, 100, "② 黄色素（Y1/Y2/Y3）", size=11.5, color=GOLD, weight="700"))
    els.append(f'<rect x="412" y="116" width="308" height="86" rx="8" fill="{GOLD}"/>')
    els.append(txt(566, 168, "后出现 · 更稳定", size=12, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(412, 228, "丙酮酸 + 2-(1H-吡咯基)羧酸 → 二聚", size=10.5, color=BODY))
    els.append(txt(412, 256, "Y1 C₁₆H₁₆N₂O₄  Y2 C₂₂H₂₈N₂O₄", size=10.5, color=BODY))
    els.append(txt(412, 288, "Y3 C₂₄H₃₂N₂O₄ · 吸收 400–434 nm", size=10.5, color=MUTED))
    els.append(f'<path d="M194,324 L366,364" fill="none" stroke="{BLUE}" stroke-width="2.2"/>')
    els.append(f'<path d="M566,324 L394,364" fill="none" stroke="{GOLD}" stroke-width="2.2"/>')
    els.append(f'<rect x="270" y="360" width="220" height="76" rx="10" fill="{GREEN}"/>')
    els.append(txt(380, 394, "蓝 + 黄 = 翠绿", size=13, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(380, 420, "蓝黄并存，才是腊八蒜的绿", size=10.5, color="#ffffff", anchor="middle"))
    els.append(card(24, 456, 712, 110, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 482, "颜色时间线", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 510, "白瓣 → 蓝绿 → 翠绿（约 15 天较充分） → 黄绿 → 偏黄（约 40 天）", size=10.5, color=BODY))
    els.append(txt(40, 538, "温度越高、放得越久，蓝色素退得越快；若有异味或质地明显改变，那是变质，不是正常变色。", size=10.5, color=MUTED))
    return figure(590, "蓝色素与黄色素叠加形成腊八蒜翠绿的图",
        "左卡片介绍先生成且不稳定的蓝色素由含硫前体与氨基酸生成并贡献590纳米一侧吸收右卡片介绍丙酮酸与吡咯类前体二聚形成的三种黄色素Y1分子式C16H16N2O4 Y2 C22H28N2O4 Y3 C24H32N2O4吸收400到434纳米两股箭头汇入中间的蓝加黄等于翠绿底部给出白瓣到蓝绿到翠绿约15天到黄绿约40天偏黄的时间线。",
        els)


# ---------------------------------------------------------------------------
# 4. 亚硝峰：先升后降的安全曲线
# ---------------------------------------------------------------------------
def build_nitrite() -> str:
    els = list(header(
        "腌菜安全的关键曲线：亚硝酸盐先升后降，别踩在峰上",
        "杂菌先把硝酸盐还原成亚硝酸盐；乳酸菌产酸掌权后，再把亚硝酸盐分解掉。",
    ))
    x0, y0, w, h = 70, 96, 620, 280
    els.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
    # 示意曲线：1-2天低，3-8天升到峰，20天后降到安全线以下
    pts = [(0, 8), (2, 14), (4, 45), (6, 90), (7, 105), (9, 80), (12, 45), (16, 25), (20, 15), (24, 11), (28, 9)]
    def xy(day, val):
        return x0 + day / 28 * w, y0 + h - min(val, 120) / 120 * h
    d = "M" + " L".join(f"{xy(a,b)[0]:.1f},{xy(a,b)[1]:.1f}" for a, b in pts)
    els.append(f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="2.6" stroke-linejoin="round"/>')
    # 安全线 20 mg/kg
    ly = xy(0, 20)[1]
    els.append(_line(x0, ly, x0 + w, ly, stroke=GREEN, sw=1.4, dash="6 4"))
    els.append(txt(x0 + w - 4, ly - 7, "国标 20 mg/kg", size=10.5, color=GREEN, anchor="end"))
    for day in (0, 7, 14, 21, 28):
        xx = xy(day, 0)[0]
        els.append(_line(xx, y0 + h, xx, y0 + h + 6, stroke=HAIRLINE, sw=1))
        els.append(txt(xx, y0 + h + 20, f"第{day}天", size=10.5, color=MUTED, anchor="middle"))
    px, py = xy(7, 105)
    els.append(_dot(px, py, r=4.5, fill=RED))
    els.append(txt(px + 8, py - 6, "峰值可超 100 mg/kg", size=10.5, color=RED, weight="700"))
    els.append(txt(x0 - 10, y0 - 12, "亚硝酸盐 mg/kg（示意）", size=10.5, color=MUTED))
    els.append(card(24, 408, 712, 158, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 434, "四段读法", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 460, "第 1–2 天：含量低，“洗澡泡菜”泡一晚就捞，靠的是这个空档。", size=10.5, color=BODY))
    els.append(txt(40, 486, "第 3–8 天：杂菌活跃，亚硝酸盐猛涨，第 5–7 天常到峰顶——别动筷子。", size=10.5, color=RED))
    els.append(txt(40, 512, "第 10–20 天：乳酸菌成为优势菌，pH 下降，亚硝酸盐被逐步分解。", size=10.5, color=BODY))
    els.append(txt(40, 538, "20 天后：普遍降到国标限量以内。峰值约为限量的 5 倍，吃对时间比“完全不吃”更现实。", size=10.5, color=MUTED))
    return figure(590, "腌菜亚硝酸盐先升后降的亚硝峰曲线图",
        "曲线图展示腌菜亚硝酸盐浓度随天数先升后降第1到2天较低第3到8天猛涨第5到7天峰值可超过100毫克每千克约为国标20毫克每千克的5倍第10到20天乳酸菌产酸后逐步分解20天后降至限量以内底部给出四段读法并说明洗澡泡菜靠的是前两天空档。",
        els)


# ---------------------------------------------------------------------------
# 5. 腌制现象图谱：不同体系不同色素化学
# ---------------------------------------------------------------------------
def build_spectrum() -> str:
    els = list(header(
        "一张腌制变色图谱：同样是“腌”，走的是完全不同的化学路",
        "蒜走含硫×氨基酸，皮蛋走碱×硫×金属，腌菜走叶绿素脱镁，腌肉走亚硝基肌红蛋白。",
    ))
    items = [
        (24, 74, BLUE, BLUE_SOFT, "腊八蒜 · 变绿", ["含硫前体 + 氨基酸", "蓝 + 黄 = 绿", "低温与醋共同触发"]),
        (372, 74, PURPLE, PURPLE_SOFT, "洋葱 · 变粉", ["同一个 PeCSO 前体", "这次遇的是槲皮素", "红粉色素而非绿"]),
        (24, 278, GOLD, GOLD_SOFT, "腌黄瓜 / 橄榄 · 褪绿变黄褐", ["酸把叶绿素中的 Mg²⁺", "换成 H⁺ 成脱镁叶绿素", "pH 5.1 时几乎全失绿"]),
        (372, 278, SLATE, SLATE_SOFT, "皮蛋 · 茶褐蛋黄墨绿", ["强碱水解蛋白 + 美拉德", "H₂S 与铁锌生成硫化物", "松花是氢氧化镁晶体"]),
        (24, 482, GREEN, GREEN_SOFT, "酸菜 / 泡菜 · 乳酸发酵", ["乳酸菌产酸抑制杂菌", "亚硝峰先升后降", "20 天后更稳妥"]),
        (372, 482, RED, RED_SOFT, "火腿 / 培根 · 持久粉红", ["亚硝酸盐 → NO", "NO 结合肌红蛋白", "加热后仍保持粉红"]),
    ]
    for x, y, fg, bg, title, lines in items:
        els.append(card(x, y, 336, 182))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="308" height="32" rx="7" fill="{bg}"/>')
        els.append(txt(x + 28, y + 36, title, size=11.5, color=fg, weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 28, y + 76 + i * 34, line, size=10.5, color=BODY))
    return figure(628, "六类腌制食品变色机制对照图谱",
        "六张卡片对照不同腌制变色机制腊八蒜变绿来自含硫前体与氨基酸形成蓝黄混合色素洋葱变粉来自同一PeCSO前体遇槲皮素腌黄瓜和橄榄因酸使叶绿素脱镁变为黄褐皮蛋因强碱水解蛋白美拉德反应和硫化氢与铁锌生成硫化物蛋黄墨绿松花为氢氧化镁晶体酸菜泡菜靠乳酸发酵并经历亚硝峰火腿培根因亚硝酸盐产生一氧化氮结合肌红蛋白形成加热后仍稳定的粉红。",
        els)


@register(TOPIC, "腌蒜变绿与腌制化学：反应链、低温数据、蓝黄混色、亚硝峰与腌制现象图谱", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("pickling-garlic-pathway.svg", build_pathway),
        ("pickling-garlic-temperature.svg", build_temperature),
        ("pickling-garlic-pigments.svg", build_pigments),
        ("pickling-garlic-nitrite.svg", build_nitrite),
        ("pickling-garlic-spectrum.svg", build_spectrum),
    ]:
        write_svg(TOPIC, fname, fn())

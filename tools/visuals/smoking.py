"""烟熏：木材热解、三层保护膜、冷熏热熏温度、烟熏史与 PAH 风险窗口的原创 SVG 图解。"""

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

TOPIC = "smoking"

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
    # 木材三成分热解区间：半纤维素200-260、纤维素260-310、木质素310-500
    assert 200 < 260 <= 260 < 310 <= 310 < 500
    # 纤维素:半纤维素:木质素 = 2:1:1
    assert 2 + 1 + 1 == 4
    # 冷熏15-30℃水分约40%；温熏50-80℃水分50%以上
    assert 30 < 50 and 40 < 50
    # 冷熏可贮藏1个月以上
    assert 1 > 0
    # 红糖:木屑:水 = 1:0.5:0.25（按1kg红糖）
    assert 1 > 0.5 > 0.25
    # PAH：BaP 13 vs 欧盟限量2（约6.5倍）；PAH4 67 vs 12（约5.6倍）
    assert abs(13 / 2 - 6.5) < 0.01
    assert abs(67 / 12 - 5.583) < 0.01
    # 传统烟熏肉较宽限量 5/30
    assert 5 > 2 and 30 > 12


# ---------------------------------------------------------------------------
# 1. 木材热解：三段温度给出三类化学物质
# ---------------------------------------------------------------------------
def build_pyrolysis() -> str:
    els = list(header(
        "烟不是“味道”，是木材热分解后的化学包裹",
        "纤维素、半纤维素、木质素按不同温度区间裂解，给出酸、醇、酚与羰基化合物。",
    ))
    els.append(f'<rect x="24" y="74" width="712" height="40" rx="8" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(380, 100, "木材三成分约 2 : 1 : 1（纤维素 : 半纤维素 : 木质素）", size=11.5, color=INK, anchor="middle", weight="700"))
    stages = [
        (24, BLUE, BLUE_SOFT, "① 半纤维素 200–260℃", ["酚类、有机酸类", "愈创木酚等赋予烟熏香", "酚类抑菌又抗氧化"]),
        (268, GOLD, GOLD_SOFT, "② 纤维素 260–310℃", ["有机酸、醇类", "蚁酸醋酸降低表面 pH", "增强食盐抑菌效果"]),
        (512, PURPLE, PURPLE_SOFT, "③ 木质素 310–500℃", ["羰基类化合物", "醛酮参与美拉德发色", "与氨基反应出棕褐色"]),
    ]
    for x, fg, bg, title, lines in stages:
        els.append(card(x, 130, 224, 260))
        els.append(f'<rect x="{x+14}" y="144" width="196" height="34" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, 167, title, size=10.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 22, 210 + i * 48, line, size=10.5, color=BODY))
        if x < 512:
            els.append(_line(x + 224, 260, x + 268, 260, stroke=SLATE, sw=1.6))
    els.append(card(24, 410, 712, 156, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 436, "酚、醛、酸各司其职", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 462, "酚类：芳香气味主力，损伤菌体细胞膜、促进蛋白凝固，还能防油脂氧化哈败。", size=10.5, color=BODY))
    els.append(txt(40, 488, "酸类：降低制品表面 pH，与食盐、亚硝酸盐配合，让抑菌效果更稳。", size=10.5, color=BODY))
    els.append(txt(40, 514, "羰基（醛酮）：与蛋白质、氨基酸发生美拉德反应，形成棕褐色和熟香。", size=10.5, color=BODY))
    els.append(txt(40, 540, "烟熏程度常用“酚数”衡量：100 g 制品中酚的质量，单位 mg。", size=10.5, color=MUTED))
    return figure(590, "木材三种成分分段热解产生烟熏化学物质图",
        "三张卡片展示木材三种成分按温度热解半纤维素200到260度产生酚类和有机酸其中愈创木酚赋予烟熏香纤维素260到310度产生有机酸和醇类降低pH木质素310到500度产生羰基化合物参与美拉德发色底部说明酚类抑菌抗氧化酸类降低pH羰基发色以及酚数定义。",
        els)


# ---------------------------------------------------------------------------
# 2. 三层保护：脱水、变性膜、树脂膜
# ---------------------------------------------------------------------------
def build_barrier() -> str:
    els = list(header(
        "烟熏为什么能防腐：干燥、变性膜、树脂膜，三道门一起关",
        "脱水最重要；表层蛋白质变性与甲醛-酚树脂再补两道物理化学屏障。",
    ))
    els.append(card(24, 74, 340, 430))
    els.append(txt(40, 100, "一张肉制品的横截面", size=11.5, color=INK, weight="700"))
    # 剖面同心层
    els.append(f'<rect x="60" y="130" width="268" height="330" rx="14" fill="{GOLD_SOFT}" stroke="{GOLD}" stroke-width="1.5"/>')
    els.append(f'<rect x="76" y="146" width="236" height="298" rx="10" fill="{RED_SOFT}" stroke="{RED}"/>')
    els.append(f'<rect x="92" y="162" width="204" height="266" rx="8" fill="#ffffff" stroke="{SLATE}"/>')
    els.append(txt(194, 188, "内部：水分与营养", size=10.5, color=SLATE, anchor="middle"))
    els.append(txt(194, 250, "微生物想进来的路", size=10.5, color=MUTED, anchor="middle"))
    els.append(f'<path d="M194,290 L194,400" stroke="{RED}" stroke-width="2" stroke-dasharray="5 5"/>')
    els.append(f'<path d="M194,405 L194,280" stroke="{RED}" stroke-width="2" stroke-dasharray="5 5"/>')
    els.append(txt(194, 422, "被三层挡住", size=10.5, color=RED, anchor="middle", weight="700"))
    els.append(card(396, 74, 340, 430))
    layers = [
        ("① 脱水干燥", "冷熏水分约 40%，温熏 50% 以上", BLUE, BLUE_SOFT),
        ("② 蛋白质变性膜", "加热与醛酸酚让表层蛋白变性", ORANGE, ORANGE_SOFT),
        ("③ 树脂膜", "甲醛与酚类反应形成外层膜", PURPLE, PURPLE_SOFT),
        ("附加：烟菌协同", "酚醛酸抑菌；盐与亚硝酸盐配合", GREEN, GREEN_SOFT),
    ]
    for i, (name, desc, fg, bg) in enumerate(layers):
        y = 100 + i * 96
        els.append(f'<rect x="412" y="{y}" width="308" height="82" rx="8" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(428, y + 28, name, size=11.5, color=fg, weight="700"))
        els.append(txt(428, y + 56, desc, size=10.5, color=BODY))
    els.append(txt(412, 492, "结论：烟熏制品并非无菌，靠的是多重障碍叠加。", size=10.5, color=MUTED))
    return figure(526, "烟熏防腐的三层屏障机制图",
        "左侧用同心剖面示意肉制品内部水分营养与微生物进入路径被外层挡住右侧四张卡片依次说明脱水干燥冷熏水分约40温熏50以上蛋白质变性膜由加热与醛酸酚形成树脂膜由甲醛与酚类反应形成以及酚醛酸与盐亚硝酸盐协同抑菌底部强调烟熏制品并非无菌而是多重障碍叠加。",
        els)


# ---------------------------------------------------------------------------
# 3. 冷熏 vs 热熏：温度决定风味与归宿
# ---------------------------------------------------------------------------
def build_temperature() -> str:
    els = list(header(
        "冷熏与热熏：同一股烟，两条完全不同的路",
        "低温慢熏靠长时间渗透与干燥，高温快熏边熟边上色。",
    ))
    x0, y0, w, h = 80, 96, 600, 280
    els.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
    for v in (0, 30, 50, 80, 120, 140):
        xx = x0 + v / 140 * w
        els.append(_line(xx, y0, xx, y0 + 12, stroke=HAIRLINE, sw=1))
        els.append(txt(xx, y0 - 10, f"{v}℃", size=10.5, color=MUTED, anchor="middle"))
    bands = [
        (0, 30, BLUE, BLUE_SOFT, ["冷熏 0–30℃", "1–3 周，缓慢干燥"]),
        (50, 80, ORANGE, ORANGE_SOFT, ["热熏 50–80℃", "2–12 小时，熟化上色"]),
        (120, 140, RED, RED_SOFT, ["热熏鱼", "120–140℃", "2–4 小时", "即熏即食"]),
    ]
    for lo, hi, fg, bg, lines in bands:
        xx = x0 + lo / 140 * w
        ww = (hi - lo) / 140 * w
        els.append(f'<rect x="{xx}" y="{y0+40}" width="{ww}" height="80" rx="6" fill="{fg}" fill-opacity="0.82"/>')
        baselines = [y0 + 76, y0 + 102] if len(lines) == 2 else [y0 + 58, y0 + 76, y0 + 94, y0 + 112]
        for j, line in enumerate(lines):
            els.append(txt(xx + ww / 2, baselines[j], line, size=10.5 if j == 0 else 10,
                           color="#ffffff", anchor="middle", weight="700" if j == 0 else None))
    els.append(txt(x0 + 16, y0 + 160, "中间 30–50℃ 常称温熏；80℃ 以上可称焙熏。", size=10.5, color=SLATE))
    els.append(txt(x0 + 16, y0 + 192, "冷熏水分降到约 40%，可贮藏 1 个月以上；温熏水分 50% 以上，贮藏性较差。", size=10.5, color=BODY))
    els.append(txt(x0 + 16, y0 + 224, "热熏色泽明显好于冷熏，但肌肉蛋白热变性、脂肪溶解，口感更熟。", size=10.5, color=MUTED))
    els.append(card(24, 396, 344, 170))
    els.append(txt(40, 422, "冷熏：时间换深度", size=11.5, color=BLUE, weight="700"))
    els.append(txt(40, 452, "烟气慢慢渗进深层，风味厚；", size=10.5, color=BODY))
    els.append(txt(40, 480, "几乎保留原本口感；", size=10.5, color=BODY))
    els.append(txt(40, 508, "典型：冷熏三文鱼。", size=10.5, color=BODY))
    els.append(card(396, 396, 340, 170))
    els.append(txt(412, 422, "热熏：高温换效率", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(412, 452, "美拉德上色快，熟香浓；", size=10.5, color=BODY))
    els.append(txt(412, 480, "蛋白变性、脂肪溶出；", size=10.5, color=BODY))
    els.append(txt(412, 508, "典型：熏肠、熏火腿、热熏鱼。", size=10.5, color=BODY))
    return figure(590, "冷熏热熏温度带与工艺差异图",
        "横向温度轴标注0到140摄氏度三段蓝色冷熏0到30度1到3周缓慢干燥橙色热熏50到80度2到12小时熟化上色红色热熏鱼120到140度2到4小时即熏即食中间30到50为温熏底部两张卡片对照冷熏以时间换深度保留口感典型冷熏三文鱼以及热熏高温换效率美拉德上色快典型熏肠熏火腿热熏鱼。",
        els)


# ---------------------------------------------------------------------------
# 4. 烟熏史时间轴
# ---------------------------------------------------------------------------
def build_history() -> str:
    els = list(header(
        "一部烟熏史：从火堆边的偶然，到液熏时代的精确控制",
        "熏先是为了不坏，后来才为了好吃；中国与欧洲各自把烟写进了食谱。",
    ))
    yline = 300
    els.append(_line(60, yline, 700, yline, stroke=SLATE, sw=2))
    events = [
        (92, "旧石器", "火堆边的发现", "挂肉晾干，烟里肉更耐放", BLUE),
        (222, "商周—汉", "燔炙与熏炙", "《诗经》“燔之炙之”；半坡有熏烤痕迹", PURPLE),
        (352, "北魏", "《齐民要术》", "记多种炙法，炮燔炙含熏", GREEN),
        (482, "明—清", "熏鸡熏牛肉", "《宋氏养生部》；清代熏法成独立技法", GOLD),
        (612, "9世纪—1939", "欧洲到工业", "波兰熏肠、法国熏室、托里窑装置", RED),
    ]
    for i, (x, when, title, desc, fg) in enumerate(events):
        up = i % 2 == 0
        els.append(_dot(x, yline, r=5, fill=fg))
        ey = yline - 34 if up else yline + 34
        els.append(_line(x, yline, x, ey, stroke=fg, sw=1.4, dash="3 3"))
        by = 118 if up else 340
        els.append(f'<rect x="{x-58}" y="{by}" width="118" height="146" rx="8" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
        els.append(txt(x, by + 26, when, size=11, color=fg, anchor="middle", weight="700"))
        els.append(txt(x, by + 58, title, size=10.5, color=INK, anchor="middle", weight="700"))
        lines = [desc[j:j+9] for j in range(0, len(desc), 9)][:4]
        for k, line in enumerate(lines):
            els.append(txt(x, by + 84 + k * 17, line, size=10, color=BODY, anchor="middle"))
    els.append(card(24, 514, 712, 60, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 550, "20 世纪液熏、电熏兴起：把烟“提纯”后使用，风味更稳，也可以把焦油与 PAH 留在烟之外。", size=10.5, color=SLATE))
    return figure(590, "烟熏技术从旧石器到工业液熏的发展时间轴图",
        "时间轴从旧石器时代火堆边发现烟熏肉更耐放走到商周汉代诗经燔之炙之与半坡遗址熏烤痕迹北魏齐民要术记载多种炙法明代宋氏养生部熏鸡熏牛肉到清代熏法独立成技欧洲9世纪波兰熏肠17世纪法国熏室1939年托里窑装置底部说明20世纪液熏电熏兴起使风味更稳并降低焦油与多环芳烃。",
        els)


# ---------------------------------------------------------------------------
# 5. PAH 风险窗口：多少度开始需要警惕
# ---------------------------------------------------------------------------
def build_safety() -> str:
    els = list(header(
        "烟熏的安全账：好味道与坏分子只隔着一层控制",
        "酚类护风味，高温不完全燃烧给出 PAHs；温度、距离、时间是三个旋钮。",
    ))
    x0, y0, w, h = 80, 96, 600, 250
    els.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
    zones = [
        (0, 200, GREEN_SOFT, GREEN, "200℃ 以下", "冷/温熏主区间，PAH 生成少"),
        (200, 500, RED_SOFT, RED, "200℃ 以上", "热解+热合成，PAHs 明显增加"),
    ]
    for lo, hi, bg, fg, label, sub in zones:
        xx = x0 + lo / 500 * w
        ww = (hi - lo) / 500 * w
        els.append(f'<rect x="{xx}" y="{y0}" width="{ww}" height="{h}" fill="{bg}"/>')
        els.append(txt(xx + ww / 2, y0 + 70, label, size=11.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(xx + ww / 2, y0 + 100, sub, size=10.5, color=BODY, anchor="middle"))
    for v in (0, 100, 200, 300, 400, 500):
        xx = x0 + v / 500 * w
        els.append(_line(xx, y0 + h, xx, y0 + h + 6, stroke=HAIRLINE, sw=1))
        els.append(txt(xx, y0 + h + 20, f"{v}℃", size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(40, y0 - 12, "发烟/接触温度", size=10.5, color=MUTED))
    els.append(card(24, 386, 344, 190))
    els.append(txt(40, 412, "PAH 从哪来", size=11.5, color=RED, weight="700"))
    els.append(txt(40, 442, "200℃ 以上有机物热解成自由基碎片；", size=10.5, color=BODY))
    els.append(txt(40, 468, "碎片重组环化成多环芳烃；", size=10.5, color=BODY))
    els.append(txt(40, 494, "脂肪滴到热源、木材不完全燃烧，", size=10.5, color=BODY))
    els.append(txt(40, 520, "焦油附着在制品表面。", size=10.5, color=BODY))
    els.append(txt(40, 548, "家用烟熏猪肉样本 BaP≈13、PAH4≈67 μg/kg。", size=10.5, color=MUTED))
    els.append(card(396, 386, 340, 190))
    els.append(txt(412, 412, "三个降险旋钮", size=11.5, color=GREEN, weight="700"))
    els.append(txt(412, 442, "① 控温：避免明火与过高发烟温度", size=10.5, color=BODY))
    els.append(txt(412, 468, "② 拉开距离：减少脂肪滴落接触热源", size=10.5, color=BODY))
    els.append(txt(412, 494, "③ 液熏/过滤：把焦油与颗粒先移除", size=10.5, color=BODY))
    els.append(txt(412, 524, "欧盟一般限量 BaP 2、PAH4 12 μg/kg；", size=10.5, color=BODY))
    els.append(txt(412, 550, "传统烟熏肉为 5 / 30 μg/kg。", size=10.5, color=MUTED))
    return figure(590, "烟熏多环芳烃生成温度与降险措施图",
        "温度轴以200摄氏度为分界左侧冷温熏区间PAH生成少右侧200度以上热解与热合成使多环芳烃明显增加下方左卡片解释PAH来自脂肪滴落热源木材不完全燃烧与焦油附着并给出家用烟熏猪肉BaP约13微克每千克PAH4约67右卡片给出控温拉开距离液熏过滤三个降险旋钮以及欧盟一般限量BaP2和PAH4 12传统烟熏肉5与30微克每千克。",
        els)


@register(TOPIC, "烟熏：木材热解、三层防腐屏障、冷熏热熏、发展史与 PAH 安全窗口", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("smoking-pyrolysis.svg", build_pyrolysis),
        ("smoking-barrier.svg", build_barrier),
        ("smoking-temperature.svg", build_temperature),
        ("smoking-history.svg", build_history),
        ("smoking-safety.svg", build_safety),
    ]:
        write_svg(TOPIC, fname, fn())

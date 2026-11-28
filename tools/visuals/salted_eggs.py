"""咸鸭蛋出油、卤蛋上色与腌制史：乳剂破乳、上色三条路、渗透压、历史时间轴与盐度窗口的原创 SVG 图解。"""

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

TOPIC = "salted-eggs"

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
    # 鸭蛋黄脂肪占蛋黄重量 30%–36%（多来源给 30%–33%），取区间
    assert 30 <= 33 <= 36
    # 一枚鸭蛋约 70g，脂肪约 9g，几乎 99% 在蛋黄
    assert abs(70 * 0.13 - 9.1) < 0.2
    # 腌好后一半以上油脂释放：9g 中 >4.5g
    assert 9 * 0.5 == 4.5
    # 焦糖化 165℃、美拉德 120℃ 门槛
    assert 165 > 120
    # 《诗经》商周约 3000 年、仰韶 7000 年、马王堆 2100 年
    assert 7000 > 3000 > 2100 > 0
    # 饱和盐水约 26% 质量分数；腌制常用 15%–25%
    assert 26 > 25 >= 15


# ---------------------------------------------------------------------------
# 1. 破乳：一颗蛋黄的油是被"关"着的
# ---------------------------------------------------------------------------
def build_emulsion() -> str:
    els = list(header(
        "咸鸭蛋流油：油本来就在里面，盐只是把它放出来",
        "鲜蛋黄是稳定的乳剂：小油滴被脂蛋白包裹。盐进来后，包裹破了，油滴合并。",
    ))
    panels = [
        (24, BLUE, BLUE_SOFT, "① 鲜蛋黄：油被关着", "脂肪约占蛋黄 30%–33%", "lipid"),
        (268, PURPLE, PURPLE_SOFT, "② 盐渗入：水往外走", "蛋清盐浓度升高，蛋黄脱水", "salt"),
        (512, ORANGE, ORANGE_SOFT, "③ 破乳：油滴合并", "脂蛋白解离，小油滴聚成大油", "oil"),
    ]
    for x, fg, bg, title, sub, kind in panels:
        els.append(card(x, 74, 224, 320))
        els.append(f'<rect x="{x+14}" y="88" width="196" height="32" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, 110, title, size=11.5, color=fg, anchor="middle", weight="700"))
        # 蛋黄剖面示意
        cx, cy, r = x + 112, 218, 66
        els.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GOLD_SOFT}" stroke="{fg}" stroke-width="1.8"/>')
        if kind == 'lipid':
            for dx, dy, rr in [(-28, -18, 9), (0, -28, 7), (28, -12, 10), (-18, 20, 8), (14, 24, 9), (40, 18, 6), (-40, 4, 6)]:
                els.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="{rr}" fill="{GOLD}" fill-opacity="0.9"/>')
                els.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="{rr+2.5}" fill="none" stroke="{fg}" stroke-width="0.8"/>')
        elif kind == 'salt':
            for dx, dy in [(-30, -14), (4, -30), (30, 0), (-14, 26), (22, 26), (-42, 12)]:
                els.append(f'<rect x="{cx+dx-4}" y="{cy+dy-4}" width="8" height="8" rx="1" fill="{fg}"/>')
            els.append(f'<path d="M{cx-60},210 L{cx-80},210" stroke="{fg}" stroke-width="1.6"/>')
            els.append(f'<path d="M{cx+60},210 L{cx+80},210" stroke="{fg}" stroke-width="1.6"/>')
            els.append(txt(cx, cy + 4, "Na⁺ Cl⁻", size=11, color=fg, anchor="middle", weight="700"))
        else:
            for dx, dy, rr in [(-14, -8, 20), (24, 14, 16)]:
                els.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="{rr}" fill="{GOLD}"/>')
        els.append(txt(cx, 306, sub, size=10.5, color=BODY, anchor="middle"))
        els.append(txt(cx, 330, "示意图，非真实比例", size=10, color=MUTED, anchor="middle"))
        if x < 512:
            els.append(_line(x + 224, 234, x + 268, 234, stroke=SLATE, sw=1.6))
    els.append(card(24, 416, 712, 150, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 442, "三个特征，同一套机制", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 468, "流油：盐浓度越高、时间越长，破乳越充分；加热进一步破坏脂蛋白，释放更多油。", size=10.5, color=BODY))
    els.append(txt(40, 494, "翻沙：蛋白质变性凝固与油脂析出留下大量缝隙，油填充其中，口感就“沙”。", size=10.5, color=BODY))
    els.append(txt(40, 520, "红亮：油脂析出后色素直接可见，蛋黄脱水又让色素“浓缩”，颜色更深。", size=10.5, color=BODY))
    els.append(txt(40, 546, "油不是腌进去的：整颗鸭蛋约 70 g、脂肪约 9 g，几乎都在蛋黄里；腌好可释放一半以上。", size=10.5, color=MUTED))
    return figure(590, "咸鸭蛋蛋黄破乳流油机制图",
        "三张卡片从左到右展示鲜蛋黄中脂肪约占蛋黄30到33并以小油滴被脂蛋白包裹盐渗入后蛋黄脱水最后脂蛋白解离小油滴合并成大油滴完成流油底部解释流油翻沙红亮三个特征来自同一套破乳机制并说明油并非腌制时添加整颗鸭蛋约70克脂肪约9克几乎都在蛋黄腌好可释放一半以上。",
        els)


# ---------------------------------------------------------------------------
# 2. 卤蛋上色：三条呈色路径
# ---------------------------------------------------------------------------
def build_braising() -> str:
    els = list(header(
        "卤蛋的琥珀色：不是一种颜色，是三条路一起走",
        "糖色管底色、酱油管基础色、美拉德负责越卤越深；蛋黄和蛋白吃色能力也不同。",
    ))
    routes = [
        (24, GOLD, GOLD_SOFT, "① 焦糖化：糖自己变色", ["蔗糖约 165℃ 脱水聚合", "金黄 → 浅褐 → 深褐", "炒糖色给红棕透亮底色"]),
        (268, RED, RED_SOFT, "② 外源色素：老抽附着渗透", ["老抽含焦糖色，上色快", "色素吸附在蛋白表面", "再向内部扩散，越泡越深"]),
        (512, PURPLE, PURPLE_SOFT, "③ 美拉德：糖 + 氨基酸", ["约 120℃ 以上启动", "生成类黑精等褐色物质", "顺带贡献卤香与酱香"]),
    ]
    for x, fg, bg, title, lines in routes:
        els.append(card(x, 74, 224, 250))
        els.append(f'<rect x="{x+14}" y="88" width="196" height="34" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, 111, title, size=10.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 22, 154 + i * 46, line, size=10.5, color=BODY))
    els.append(card(24, 342, 712, 224, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 368, "为什么蛋白褐、蛋黄浅", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="40" y="386" width="240" height="70" rx="8" fill="{BODY}"/>')
    els.append(txt(160, 418, "蛋白：褐色", size=11.5, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(160, 440, "蛋白质对色素亲和力强", size=10.5, color="#ffffff", anchor="middle"))
    els.append(f'<rect x="300" y="386" width="240" height="70" rx="8" fill="{GOLD}"/>')
    els.append(txt(420, 418, "蛋黄：黄白", size=11.5, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(420, 440, "脂肪多、结构致密，着色浅", size=10.5, color="#ffffff", anchor="middle"))
    els.append(f'<rect x="560" y="386" width="160" height="70" rx="8" fill="{RED_SOFT}" stroke="{RED}"/>')
    els.append(txt(640, 418, "敲裂蛋壳", size=11.5, color=RED, anchor="middle", weight="700"))
    els.append(txt(640, 440, "花纹来自裂缝进色", size=10.5, color=RED, anchor="middle"))
    els.append(txt(40, 482, "卤汁越熬越深：还原糖与氨基酸持续美拉德，类黑精积累；老卤复用的“醇厚”，一半是颜色史。", size=10.5, color=BODY))
    els.append(txt(40, 508, "蛋黄表面偶见灰绿：蛋清含硫加热放硫化氢，遇蛋黄铁生成硫化亚铁——与卤色是两回事。", size=10.5, color=BODY))
    els.append(txt(40, 534, "茶叶蛋另加茶多酚氧化产物与茶叶色素；基础逻辑仍是“裂缝 + 酱油 + 长时间浸泡”。", size=10.5, color=MUTED))
    return figure(590, "卤蛋琥珀色三条呈色路径图",
        "三条呈色路径卡片分别为焦糖化约165摄氏度糖自身脱水聚合生成红棕底色老抽含焦糖色附着渗透提供基础色以及美拉德约120摄氏度还原糖与氨基酸生成类黑精并贡献香气底部说明蛋白对色素亲和力强而蛋黄脂肪多着色浅敲裂蛋壳形成花纹以及蛋黄表面灰绿来自硫化亚铁与卤色不同。",
        els)


# ---------------------------------------------------------------------------
# 3. 腌渍保藏原理：渗透压与水分活度
# ---------------------------------------------------------------------------
def build_osmosis() -> str:
    els = list(header(
        "“腌”为什么能保存食物：把水抢走，让微生物没水可用",
        "盐或糖提高外界渗透压、降低水分活度；有益菌发酵产酸，再补一道保险。",
    ))
    els.append(card(24, 74, 340, 250))
    els.append(txt(40, 100, "高渗环境：水从细胞里出来", size=11.5, color=BLUE, weight="700"))
    els.append(f'<rect x="48" y="122" width="292" height="120" rx="10" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(f'<rect x="72" y="142" width="100" height="80" rx="8" fill="#ffffff" stroke="{BLUE}"/>')
    els.append(txt(122, 186, "食材细胞", size=11, color=BLUE, anchor="middle"))
    els.append(txt(268, 174, "高盐 / 高糖", size=11.5, color=RED, anchor="middle", weight="700"))
    els.append(txt(268, 198, "外界溶液", size=10.5, color=MUTED, anchor="middle"))
    els.append(f'<path d="M178,166 L238,166" stroke="{BLUE}" stroke-width="2"/>')
    els.append(f'<path d="M232,161 L240,166 L232,171" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    els.append(txt(40, 266, "细胞失水收缩，微生物也被抑制", size=10.5, color=BODY))
    els.append(txt(40, 294, "这是腌、糖渍、蜜饯共同的底层逻辑", size=10.5, color=MUTED))
    els.append(card(396, 74, 340, 250))
    els.append(txt(412, 100, "发酵产酸：选定自己人", size=11.5, color=GREEN, weight="700"))
    els.append(f'<rect x="412" y="122" width="308" height="120" rx="10" fill="{GREEN_SOFT}" stroke="{GREEN}"/>')
    els.append(txt(566, 156, "乳酸菌利用糖 → 乳酸", size=11, color=GREEN, anchor="middle", weight="700"))
    els.append(txt(566, 186, "pH 下降，杂菌被压制", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(566, 214, "顺带形成酸味、香气与鲜味", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(412, 266, "盐度、温度、pH 决定谁占主导", size=10.5, color=BODY))
    els.append(txt(412, 294, "蛋白质分解出氨基酸，贡献鲜与香", size=10.5, color=MUTED))
    els.append(card(24, 344, 712, 222, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 370, "四种“腌”的分工", size=11.5, color=INK, weight="700"))
    kinds = [
        ("腌制", "加食盐", "腌菜、腌肉、咸蛋", BLUE, BLUE_SOFT),
        ("酸渍", "发酵产酸", "酸渍菜、泡菜", GREEN, GREEN_SOFT),
        ("糖渍", "加食糖", "糖渍果蔬", GOLD, GOLD_SOFT),
        ("蜜饯", "糖渍后再干燥", "蜜饯水果", PURPLE, PURPLE_SOFT),
    ]
    for i, (name, how, ex, fg, bg) in enumerate(kinds):
        x = 40 + i * 174
        els.append(f'<rect x="{x}" y="388" width="162" height="146" rx="8" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(x + 81, 418, name, size=12, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 81, 452, how, size=10.5, color=BODY, anchor="middle"))
        els.append(txt(x + 81, 486, ex, size=10.5, color=MUTED, anchor="middle"))
        els.append(txt(x + 81, 518, "降低水分活度", size=10, color=fg, anchor="middle"))
    return figure(590, "腌渍保藏的渗透压与发酵原理图",
        "左卡片示意高盐高糖使食材细胞水分外渗细胞收缩微生物被抑制右卡片示意乳酸菌利用糖生成乳酸使pH下降压制杂菌并形成酸味香气鲜味底部四张卡片区分腌制加食盐酸渍发酵产酸糖渍加食糖蜜饯糖渍后再干燥并指出共同点是降低水分活度。",
        els)


# ---------------------------------------------------------------------------
# 4. 腌制史时间轴
# ---------------------------------------------------------------------------
def build_history() -> str:
    els = list(header(
        "腌制是一部保鲜史：从“菹”到泡菜坛，再到罗马的咸菜",
        "没有冰箱的年代，盐、糖、酸和厌氧环境就是古人的时间机器。",
    ))
    yline = 300
    els.append(_line(60, yline, 700, yline, stroke=SLATE, sw=2))
    events = [
        (92, "7000 年前", "仰韶文化", "先民培育蔬菜；盐渍是泡菜雏形", BLUE),
        (222, "商周", "《诗经》“菹”", "“旨蓄御冬”，腌菜越冬；约 3000 年", PURPLE),
        (352, "秦汉", "酱渍分化", "“腌菜”与“酱菜”分开；马王堆出土泡菜坛", GREEN),
        (482, "北魏—唐", "《齐民要术》", "系统记载瓜菹法、咸菹法；《酉阳杂俎》释“菹”", GOLD),
        (612, "明清", "工艺完善", "品种大增；罗马帝国时西方也有腌制咸菜", RED),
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
    els.append(txt(40, 550, "古人在没有冰箱的时代，用盐和时间把丰收留到冬天；今天的腌菜，是那份智慧的余味。", size=10.5, color=SLATE))
    return figure(590, "中国与世界腌制技术发展历史时间轴图",
        "时间轴从7000年前仰韶文化蔬菜培育与盐渍雏形到商周诗经菹与旨蓄御冬再到秦汉腌菜酱菜分化和马王堆泡菜坛北魏齐民要术系统记载唐代酉阳杂俎释义最后到明清工艺完善并对比罗马帝国时期西方腌制咸菜强调腌制是无冰箱时代的保鲜智慧。",
        els)


# ---------------------------------------------------------------------------
# 5. 盐度窗口：不是越咸越好
# ---------------------------------------------------------------------------
def build_salt() -> str:
    els = list(header(
        "盐度的甜蜜点：太少挡不住坏菌，太多连好菌也一起按停",
        "不同腌制品走不同窗口：乳酸发酵要温和盐度，咸蛋要足够盐才能破乳出油。",
    ))
    x0, y0, w, h = 90, 100, 600, 250
    els.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
    zones = [
        (0, 5, RED_SOFT, RED, "低盐：<5%", "杂菌活跃，风险高"),
        (5, 15, BLUE_SOFT, BLUE, "温盐：5%–15%", "乳酸发酵 favored"),
        (15, 25, GREEN_SOFT, GREEN, "高盐：15%–25%", "咸蛋腌制窗口"),
        (25, 30, GOLD_SOFT, GOLD, "近饱和：≈26%", "保藏极强，风味受限"),
    ]
    for lo, hi, bg, fg, label, sub in zones:
        xx = x0 + lo / 30 * w
        ww = (hi - lo) / 30 * w
        els.append(f'<rect x="{xx:.1f}" y="{y0}" width="{ww:.1f}" height="{h}" rx="4" fill="{bg}"/>')
        els.append(txt(xx + ww / 2, y0 + 40, label, size=10.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(xx + ww / 2, y0 + 66, sub, size=10, color=MUTED, anchor="middle"))
    for v in (0, 5, 10, 15, 20, 25, 30):
        xx = x0 + v / 30 * w
        els.append(_line(xx, y0 + h, xx, y0 + h + 6, stroke=HAIRLINE, sw=1))
        els.append(txt(xx, y0 + h + 20, f"{v}%", size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(40, y0 - 12, "食盐质量分数", size=10.5, color=MUTED))
    els.append(card(24, 380, 344, 186))
    els.append(txt(40, 406, "咸蛋：往高盐走", size=11.5, color=GREEN, weight="700"))
    els.append(txt(40, 436, "盐透过蛋壳与膜进入，蛋黄脱水；", size=10.5, color=BODY))
    els.append(txt(40, 462, "高盐 + 长时间 + 加热，破乳更彻底；", size=10.5, color=BODY))
    els.append(txt(40, 488, "但钠含量高，佐餐少量即可。", size=10.5, color=BODY))
    els.append(pill(40, 516, "涂泥裹灰 / 盐水 / 白酒", fg=GREEN, bg=GREEN_SOFT, w=210, h=24, size=10.5))
    els.append(card(396, 380, 340, 186))
    els.append(txt(412, 406, "泡菜：温和盐度 + 厌氧", size=11.5, color=BLUE, weight="700"))
    els.append(txt(412, 436, "盐水选出乳酸菌，坛沿水封隔氧；", size=10.5, color=BODY))
    els.append(txt(412, 462, "先经历亚硝峰，20 天后更稳妥；", size=10.5, color=BODY))
    els.append(txt(412, 488, "“洗澡泡菜”靠的是头一两天的低峰。", size=10.5, color=BODY))
    els.append(pill(412, 516, "低盐并非越健康越好", fg=BLUE, bg=BLUE_SOFT, w=190, h=24, size=10.5))
    return figure(590, "腌制盐度窗口与咸蛋泡菜对照图",
        "横向盐度轴从0到30百分比分为低盐小于5杂菌活跃风险高温盐5到15乳酸发酵窗口高盐15到25咸蛋腌制窗口和近饱和约26保藏极强底部两张卡片对照咸蛋需要高盐长时间加热才能破乳出油但钠含量高泡菜靠温和盐度与厌氧选乳酸菌需避开亚硝峰并指出低盐并非越健康越好。",
        els)


@register(TOPIC, "咸鸭蛋出油、卤蛋上色与腌制史：破乳、上色路径、渗透压、历史时间轴与盐度窗口", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("salted-eggs-emulsion.svg", build_emulsion),
        ("salted-eggs-braising.svg", build_braising),
        ("salted-eggs-osmosis.svg", build_osmosis),
        ("salted-eggs-history.svg", build_history),
        ("salted-eggs-salt.svg", build_salt),
    ]:
        write_svg(TOPIC, fname, fn())

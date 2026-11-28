"""点读笔：OID四向偏移编码、CMY碳黑光路、笔内硬件链路、三代容量与兼容性的原创 SVG 图解。"""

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

TOPIC = "reading-pen"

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
    # 四向偏移 = 每点 2 bit；8 点 = 16 bit
    assert 4 == 2 ** 2
    assert 8 * 2 == 16
    assert 2 ** 16 == 65536
    # OID2 可扩展到 262144 = 2^18
    assert 2 ** 18 == 262144
    # OID3 2.6 亿组
    assert 260_000_000 > 65536
    # 码块约 1.3mm 见方；点仅 175 线网点 5%
    assert 175 * 0.05 == 8.75
    # 专利像素矩阵 176x176，实际有效 170x168，像素 7.25um
    assert 176 > 170 and 176 > 168
    assert 7.25 * 176 < 1300  # 约 1.276mm 与 1.3mm 码块同量级
    # 贝灵 B60 64G、B20P 32G
    assert 64 > 32


# ---------------------------------------------------------------------------
# 1. 四向偏移：点的方向就是信息
# ---------------------------------------------------------------------------
def build_encoding() -> str:
    els = list(header(
        "点读笔读的不是字，是“点往哪边偏了一点”",
        "OID 码铺在看不见的虚拟网格上；每个墨点向上/下/左/右微偏，携带 2 bit。",
    ))
    els.append(card(24, 74, 340, 414))
    els.append(txt(40, 100, "虚拟网格：点的偏移方向 = 2 bit", size=11.5, color=INK, weight="700"))
    gx, gy, step = 60, 150, 48
    for i in range(5):
        els.append(_line(gx, gy + i * step, gx + 4 * step, gy + i * step, stroke=HAIRLINE, sw=1, dash="3 3"))
        els.append(_line(gx + i * step, gy, gx + i * step, gy + 4 * step, stroke=HAIRLINE, sw=1, dash="3 3"))
    dirs = [(0, -9, "上", BLUE), (9, 0, "右", GREEN), (0, 9, "下", ORANGE), (-9, 0, "左", PURPLE)]
    for i, (dx, dy, label, fg) in enumerate(dirs):
        cx = gx + (i % 2) * 2 * step + step
        cy = gy + (i // 2) * 2 * step + step
        els.append(_dot(cx + dx, cy + dy, r=5, fill=fg))
        els.append(txt(cx + dx, cy + dy - 12, label, size=10.5, color=fg, anchor="middle", weight="700"))
    els.append(txt(40, 384, "四个方向 = 四种取值（00 / 01 / 10 / 11）", size=10.5, color=BODY))
    els.append(txt(40, 412, "网格本身不印，只供解码算法对齐", size=10.5, color=MUTED))
    els.append(txt(40, 450, "示意：方向—比特映射按资料所示；不同方案约定可有差异", size=10, color=MUTED))
    els.append(card(396, 74, 340, 414))
    els.append(txt(412, 100, "从点到码值", size=11.5, color=INK, weight="700"))
    chain = [
        ("1 个偏移点", "2 bit", BLUE),
        ("8 个点组成一个码块", "16 bit", GREEN),
        ("16 bit 可表示", "2¹⁶ = 65,536 种", ORANGE),
        ("一个码块约", "1.3 × 1.3 mm", PURPLE),
    ]
    for i, (name, val, fg) in enumerate(chain):
        y = 128 + i * 76
        els.append(f'<rect x="412" y="{y}" width="308" height="62" rx="8" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
        els.append(txt(428, y + 25, name, size=10.5, color=BODY))
        els.append(txt(428, y + 49, val, size=12, color=fg, weight="700"))
        if i < 3:
            els.append(f'<path d="M566,{y+62} L566,{y+74}" fill="none" stroke="{SLATE}" stroke-width="1.5"/>')
    els.append(pill(412, 442, "点相当于 175 线网点 5% 大小", fg=SLATE, bg=SLATE_SOFT, w=220, h=24, size=10.5))
    return figure(510, "OID四向偏移编码把方向变成比特的图",
        "左卡片画虚拟网格上四个墨点分别向上右下左偏移并标注对应00 01 10 11四种取值说明网格不印刷只供算法对齐右卡片用链条展示一个点2比特八个点16比特共65536种组合码块约1.3毫米见方并标注点仅相当于175线网点5%大小。",
        els)


# ---------------------------------------------------------------------------
# 2. CMY 与碳黑：同一张图，两种眼睛
# ---------------------------------------------------------------------------
def build_ink() -> str:
    els = list(header(
        "为什么肉眼看不见：同一页纸，可见光与红外光下是两幅画",
        "彩图用不含碳的 CMY 油墨，底码用含碳黑墨；碳吸红外，CMY 在红外下近乎透明。",
    ))
    els.append(card(24, 74, 340, 372))
    els.append(txt(40, 100, "人眼（可见光）", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="40" y="116" width="308" height="210" rx="10" fill="#ffffff" stroke="{BORDER}"/>')
    for i, (x, c) in enumerate([(64, BLUE), (148, GOLD), (232, GREEN)]):
        els.append(f'<circle cx="{x+30}" cy="178" r="26" fill="{c}" fill-opacity="0.5"/>')
        els.append(txt(x + 30, 230, ["青", "黄", "品红"][i], size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(194, 276, "鲜艳的彩色图画", size=11, color=BODY, anchor="middle"))
    els.append(txt(194, 302, "碳黑点稀疏叠加，视觉干扰约 1.5%", size=10.5, color=MUTED, anchor="middle"))
    els.append(card(396, 74, 340, 372))
    els.append(txt(412, 100, "点读笔（红外光）", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="412" y="116" width="308" height="210" rx="10" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    for i in range(6):
        for j in range(9):
            cx = 440 + j * 30
            cy = 146 + i * 28
            dx = [0, -7, 7, 0][i % 4]
            dy = [-7, 0, 0, 7][i % 4]
            els.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="4" fill="#111827"/>')
    els.append(txt(566, 302, "只剩高反差的黑白点阵", size=10.5, color=MUTED, anchor="middle"))
    els.append(card(24, 466, 712, 100, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 492, "关键点：CMY 不含碳，在红外波段近乎透明；碳黑点强烈吸收红外。", size=11, color=BODY))
    els.append(txt(40, 520, "所以彩图“消失”、暗码“浮现”——印刷与识读互不干扰，这是隐形码能藏在图画下的光学基础。", size=10.5, color=SLATE))
    els.append(txt(40, 548, "配套书通常把 K 黑版留空，专用于铺 OID 底码；普通书没有这层底码，点读笔自然读不出来。", size=10.5, color=MUTED))
    return figure(590, "CMY油墨与碳黑底码在可见光和红外光下的对比图",
        "左卡片示意人眼可见光下看到青黄品红彩图碳黑点稀疏视觉干扰约1.5右卡片示意点读笔红外光下彩图透明只剩高反差黑白点阵底部说明CMY不含碳红外透明碳黑强吸红外以及配套书把K黑版留空铺底码普通书无此层所以读不出。",
        els)


# ---------------------------------------------------------------------------
# 3. 笔内链路：从红外照射到喇叭发声
# ---------------------------------------------------------------------------
def build_chain() -> str:
    els = list(header(
        "一支笔里发生了什么：200 毫秒内的五步接力",
        "红外 LED 照亮 → CMOS 拍照 → DSP 解码 → MCU 查音频 → DAC 放大出声。",
    ))
    steps = [
        (24, BLUE, BLUE_SOFT, "① IR LED", ["850nm 红外", "照向书页码点"]),
        (170, PURPLE, PURPLE_SOFT, "② CMOS", ["176×176 像素", "7.25μm 像素点"]),
        (316, ORANGE, ORANGE_SOFT, "③ DSP", ["16 位图像解码", "二值化 + 校验"]),
        (462, GREEN, GREEN_SOFT, "④ MCU", ["码值 → 音频 ID", "查 Flash/SD 卡"]),
        (608, RED, RED_SOFT, "⑤ 喇叭", ["DAC + 功放", "播放对应声音"]),
    ]
    for x, fg, bg, title, lines in steps:
        els.append(card(x, 74, 128, 230))
        els.append(f'<rect x="{x+10}" y="88" width="108" height="32" rx="7" fill="{bg}"/>')
        els.append(txt(x + 64, 110, title, size=10.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 64, 154 + i * 40, line, size=10, color=BODY, anchor="middle"))
        if x < 608:
            els.append(_line(x + 128, 190, x + 170, 190, stroke=SLATE, sw=1.6))
    els.append(card(24, 324, 712, 242, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 350, "三层映射，才是“点哪读哪”的真相", size=11.5, color=INK, weight="700"))
    maps = [
        ("物理位置", "纸面某一小块的点阵", BLUE),
        ("数字码值", "16 bit / 65,536 组", PURPLE),
        ("音频文件", "点读包里的录音编号", GREEN),
    ]
    for i, (name, desc, fg) in enumerate(maps):
        x = 40 + i * 228
        els.append(f'<rect x="{x}" y="372" width="212" height="76" rx="8" fill="{SLATE_SOFT}" stroke="{fg}"/>')
        els.append(txt(x + 106, 401, name, size=11.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 106, 428, desc, size=10.5, color=BODY, anchor="middle"))
        if i < 2:
            els.append(_line(x + 212, 410, x + 228, 410, stroke=SLATE, sw=1.5))
    els.append(txt(40, 478, "所以点读笔并不“识字”——它只认码值，再按表放音；OCR 扫读笔是另一类技术。", size=10.5, color=BODY))
    els.append(txt(40, 506, "专利笔头采用 176×176 像素矩阵（有效 170×168）、8-bit ADC、12MHz 像素时钟，支持全局/滚动快门。", size=10.5, color=MUTED))
    els.append(txt(40, 534, "组创方案的 PCBA 则集成主控 MCU、Nandflash、TF 卡、Sonix 三代笔头与 USB 2.0。", size=10.5, color=MUTED))
    return figure(590, "点读笔从照光到发声的五步硬件链路图",
        "五张卡片依次为红外LED照亮书页CMOS以176乘176像素拍照16位DSP解码校验MCU把码值映射为音频ID并查Flash或SD卡最后DAC加功放经喇叭播放底部三层映射物理位置到数字码值再到音频文件并说明点读笔不识字只认码值以及专利笔头与PCBA参数。",
        els)


# ---------------------------------------------------------------------------
# 4. 三代 OID 容量与集成度
# ---------------------------------------------------------------------------
def build_generations() -> str:
    els = list(header(
        "二十年码制没怎么变，变的是容量和集成度",
        "从一代数千组到三代 2.6 亿组；所谓“四代”更多是整机形态的说法。",
    ))
    x0, y0, w, h = 90, 116, 600, 250
    els.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{BORDER}"/>')
    for v in (0, 100_000_000, 200_000_000, 260_000_000):
        yy = y0 + h - v / 260_000_000 * h
        els.append(_line(x0, yy, x0 + w, yy, stroke=HAIRLINE, sw=1))
        els.append(txt(x0 - 10, yy + 4, f"{v//100_000_000}亿" if v else "0", size=10.5, color=MUTED, anchor="end"))
    gens = [
        (170, 3000, "一代 2002", "约 2,098–4,096 组", BLUE, 42),
        (350, 65536, "二代 2006", "65,536 组（可扩至 262,144）", GREEN, 48),
        (530, 260_000_000, "三代 2014", "2.6 亿组，新增手写", PURPLE, 60),
    ]
    for cx, val, label, sub, fg, minh in gens:
        bh = max(minh, val / 260_000_000 * h)
        bx = cx - 52
        els.append(f'<rect x="{bx}" y="{y0+h-bh}" width="104" height="{bh}" rx="5" fill="{fg}" fill-opacity="0.85"/>')
        els.append(txt(cx, y0 + h + 22, label, size=11, color=fg, anchor="middle", weight="700"))
        els.append(txt(cx, y0 + h + 46, sub, size=10, color=MUTED, anchor="middle"))
    els.append(txt(40, y0 - 14, "可用码值组数（示意，非等比例细分）", size=10.5, color=MUTED))
    els.append(card(24, 400, 712, 166, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 426, "集成路线", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 452, "分立模组 → 解码 IC → 语音整合芯片组 → SoC 一体化读取头（约 2019 年，模组直径减半）。", size=10.5, color=BODY))
    els.append(txt(40, 478, "码制本身：网格偏移点阵 + 碳墨红外吸收，二十余年基本未变。", size=10.5, color=BODY))
    els.append(txt(40, 504, "“OID4”并非松翰官方发布的码制：业内或指 SoC 读取头，或指融合 WiFi/AI 的智能点读笔。", size=10.5, color=MUTED))
    els.append(pill(40, 526, "容量扩大 ≠ 换了编码原理", fg=SLATE, bg=SLATE_SOFT, w=210, h=22, size=10.5))
    return figure(590, "OID三代码值容量与集成度演进图",
        "柱状图对比一代2002约数千组二代2006的65536组可扩至262144组三代2014的2.6亿组并新增手写底部说明集成路线从分立模组到解码IC语音整合芯片组再到2019年SoC一体化读取头模组直径减半强调码制二十年基本未变OID4并非官方码制。",
        els)


# ---------------------------------------------------------------------------
# 5. 为什么不能通用：三层绑定
# ---------------------------------------------------------------------------
def build_lockin() -> str:
    els = list(header(
        "为什么 A 品牌的笔点不了 B 品牌的书",
        "不是技术做不到，是码值、点读包、固件三样被故意咬合在一起。",
    ))
    blocks = [
        (24, 74, BLUE, BLUE_SOFT, "① 码值规划", ["铺码软件按码值把点阵", "铺满整页，任意小块唯一", "不同厂家分配不同号段"]),
        (268, 74, PURPLE, PURPLE_SOFT, "② 点读包", ["把书对应音频打包成文件", "按页码/段落/句子编号索引", "编码解码后据此找录音"]),
        (512, 74, GREEN, GREEN_SOFT, "③ 固件解码规则", ["解码算法与加密约定", "写在笔的固件里", "三者对不上就无声或乱读"]),
    ]
    for x, y, fg, bg, title, lines in blocks:
        els.append(card(x, y, 224, 250))
        els.append(f'<rect x="{x+14}" y="88" width="196" height="34" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, 111, title, size=11, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 20, 154 + i * 46, line, size=10.5, color=BODY))
    els.append(card(24, 344, 712, 222, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 370, "以贝灵为例：一台“开放式”点读笔的实际形态", size=11.5, color=INK, weight="700"))
    facts = [
        ("B60", "64G 存储，套装附多册绘本"),
        ("B20P", "开放式 WiFi，32G，支持分级读物"),
        ("录音贴", "把自建码贴到普通物品上，点读自制内容"),
    ]
    for i, (name, desc) in enumerate(facts):
        x = 40 + i * 230
        els.append(f'<rect x="{x}" y="390" width="214" height="76" rx="8" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
        els.append(txt(x + 107, 419, name, size=11.5, color=BLUE, anchor="middle", weight="700"))
        els.append(txt(x + 107, 446, desc, size=10.5, color=BODY, anchor="middle"))
    els.append(txt(40, 494, "“开放式”通常指可自行下载点读包或配录音贴扩展，底层仍依赖同一套 OID 码—音频 ID 映射。", size=10.5, color=BODY))
    els.append(txt(40, 522, "选购时先看码值/点读包来源，再看容量：内存大不等于内容多。", size=10.5, color=MUTED))
    return figure(590, "点读笔品牌封闭生态的三层绑定与贝灵开放式形态图",
        "三张卡片说明码值规划点读包与固件解码规则三层绑定导致跨品牌不能通用底部以贝灵B60 64G套装B20P开放式WiFi 32G支持分级读物以及录音贴自制内容为例说明开放式点读笔仍依赖OID码到音频ID的映射并提醒选购先看点读包来源。",
        els)


@register(TOPIC, "点读笔：OID四向偏移编码、CMY碳黑光路、硬件链路、三代容量与品牌绑定", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("reading-pen-encoding.svg", build_encoding),
        ("reading-pen-ink.svg", build_ink),
        ("reading-pen-chain.svg", build_chain),
        ("reading-pen-generations.svg", build_generations),
        ("reading-pen-lockin.svg", build_lockin),
    ]:
        write_svg(TOPIC, fname, fn())

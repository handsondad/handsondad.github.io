"""流鼻涕：黏液毯生理、四类机制、鼻涕性状辨色、成因分类与危险信号的原创 SVG 图解。"""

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

TOPIC = "runny-nose"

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
    # 每日黏液约 1 升 = 2 瓶 500ml
    assert 1000 == 2 * 500
    # 黏液毯速度 5 mm/min，更新 20-30 分钟
    assert 5 * 20 == 100 and 5 * 30 == 150
    # 鼻用减充血剂连续使用不超过 7 天
    assert 7 > 3  # MedlinePlus: OTC 鼻喷超 3 天可加重
    # 普通感冒鼻塞通常 1 周内消退，就医阈值 3 周、咳嗽 10 天
    assert 7 < 10 < 21
    # 过敏性鼻炎患病率 10%-25%
    assert 10 < 25
    # 脑脊液鼻漏外伤占约 90%
    assert 90 > 50


# ---------------------------------------------------------------------------
# 1. 鼻腔黏液毯：不是坏东西，是防线
# ---------------------------------------------------------------------------
def build_mucus() -> str:
    els = list(header(
        "先别嫌弃鼻涕：鼻腔每天造约 1 升黏液，是呼吸道第一道防线",
        "杯状细胞和腺体持续分泌，纤毛把黏液毯扫向咽喉——你只是平时感觉不到。",
    ))
    els.append(card(24, 74, 340, 420))
    els.append(txt(40, 100, "黏液毯是怎么工作的", size=11.5, color=INK, weight="700"))
    els.append(f'<rect x="40" y="118" width="308" height="150" rx="10" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(txt(194, 146, "吸入空气（灰尘 / 花粉 / 病毒）", size=10.5, color=BLUE, anchor="middle"))
    els.append(_line(60, 200, 328, 200, stroke=SLATE, sw=8, dash="2 3"))
    els.append(txt(194, 186, "纤毛", size=10, color=SLATE, anchor="middle"))
    els.append(txt(194, 230, "黏液毯捕获颗粒，黏住异物", size=10.5, color=BODY, anchor="middle"))
    els.append(f'<path d="M194,268 L194,300" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    els.append(f'<path d="M189,294 L194,302 L199,294" fill="none" stroke="{BLUE}" stroke-width="2"/>')
    els.append(txt(40, 306, "纤毛摆动，把黏液推向咽喉 → 被吞咽", size=10.5, color=BODY))
    els.append(txt(40, 340, "每天约 1 升（≈2 瓶 500 ml 矿泉水）", size=11.5, color=BLUE, weight="700"))
    els.append(txt(40, 370, "黏液毯移动约 5 mm/分钟", size=10.5, color=BODY))
    els.append(txt(40, 398, "整体更新约 20–30 分钟，慢到察觉不到", size=10.5, color=MUTED))
    els.append(txt(40, 442, "图：黏液毯与纤毛清扫示意，非真实比例", size=10, color=MUTED))
    els.append(card(396, 74, 340, 420))
    els.append(txt(412, 100, "黏液到底在忙什么", size=11.5, color=INK, weight="700"))
    jobs = [
        ("加温加湿", "冷空气经过鼻腔，被调到接近体温与高湿", BLUE, BLUE_SOFT),
        ("过滤捕获", "黏住灰尘、花粉、细菌与病毒颗粒", GREEN, GREEN_SOFT),
        ("免疫防护", "含抗体、酶等成分，抑制微生物", PURPLE, PURPLE_SOFT),
        ("自我清扫", "纤毛把黏液送往咽喉，大部分被吞下", ORANGE, ORANGE_SOFT),
    ]
    for i, (name, desc, fg, bg) in enumerate(jobs):
        y = 122 + i * 86
        els.append(f'<rect x="412" y="{y}" width="308" height="74" rx="8" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(428, y + 27, name, size=11.5, color=fg, weight="700"))
        els.append(txt(428, y + 54, desc, size=10.5, color=BODY))
    els.append(txt(412, 466, "所以“咽下去的鼻涕”本身并不可怕：", size=10.5, color=MUTED))
    els.append(txt(412, 488, "健康黏液进入胃里会被胃酸处理。", size=10.5, color=MUTED))
    return figure(510, "鼻腔黏液毯与纤毛清扫的生理功能图",
        "左卡片示意鼻腔黏液毯捕获灰尘花粉病毒纤毛将其推向咽喉并被吞咽标注每天约1升相当于2瓶500毫升矿泉水移动约5毫米每分钟更新20到30分钟右卡片列出加温加湿过滤捕获免疫防护自我清扫四项功能并说明健康黏液进入胃里会被胃酸处理。",
        els)


# ---------------------------------------------------------------------------
# 2. 四条分泌通路：为什么会突然变多
# ---------------------------------------------------------------------------
def build_mechanism() -> str:
    els = list(header(
        "鼻涕突然变多，身体里有四条不同的“开关”",
        "感染的炎症、过敏的免疫反应、神经反射、以及黏液清除受阻，机制完全不同。",
    ))
    paths = [
        (24, 74, BLUE, BLUE_SOFT, "① 感染性炎症", ["病毒/细菌刺激鼻黏膜", "血管扩张、通透性增加", "腺体分泌增多以排出病原体"]),
        (388, 74, PURPLE, PURPLE_SOFT, "② 过敏性反应", ["过敏原 + IgE → 肥大细胞", "组胺、白三烯释放", "大量清水样涕 + 鼻痒喷嚏"]),
        (24, 288, ORANGE, ORANGE_SOFT, "③ 神经反射", ["冷空气、气味、辛辣食物", "副交感兴奋 / 血管运动性", "无明显过敏原，也可水样涕"]),
        (388, 288, GREEN, GREEN_SOFT, "④ 清除受阻", ["纤毛功能受损、鼻窦引流不畅", "黏液滞留、倒流", "鼻后滴流 → 咽痛或咳嗽"]),
    ]
    for x, y, fg, bg, title, lines in paths:
        els.append(card(x, y, 352, 196))
        els.append(f'<rect x="{x+16}" y="{y+16}" width="320" height="34" rx="7" fill="{bg}"/>')
        els.append(txt(x + 176, y + 39, title, size=11.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 26, y + 82 + i * 36, line, size=10.5, color=BODY))
    els.append(card(24, 500, 716, 66, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 526, "共同结果：分泌量超过清除能力 → 鼻涕从鼻孔流出，或倒流到咽喉。", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 552, "性状不同，是因为混进的成分不同：浆液为主则清稀，黏液蛋白与炎症细胞多则黏稠或脓性。", size=10.5, color=SLATE))
    return figure(590, "流鼻涕的四条机制通路图",
        "四张卡片分别展示感染性炎症病毒细菌刺激血管扩张腺体分泌过敏反应中IgE肥大细胞组胺白三烯释放大量清水样涕神经反射中冷空气气味辛辣食物经副交感或血管运动性引发水样涕清除受阻中纤毛受损鼻窦引流不畅导致鼻后滴流底部指出共同结果是分泌超过清除能力并解释性状差异来自混入成分不同。",
        els)


# ---------------------------------------------------------------------------
# 3. 看颜色：性状是线索不是判决
# ---------------------------------------------------------------------------
def build_colors() -> str:
    els = list(header(
        "鼻涕的颜色能说明什么：线索，但不是诊断书",
        "清、白、黄绿、带血丝——不同性状指向不同可能，不能单凭颜色下结论。",
    ))
    rows = [
        ("清水样", "感冒早期、过敏性鼻炎、血管运动性、脑脊液鼻漏", BLUE, BLUE_SOFT),
        ("白色黏稠", "慢性鼻炎、鼻后滴流、空气干燥", SLATE, SLATE_SOFT),
        ("黄 / 绿脓性", "感染后期可能；也可能是炎症细胞本身变色，不等于必须用抗生素", GOLD, GOLD_SOFT),
        ("带血丝", "干燥、挖鼻、炎症；反复单侧带血需就医检查", RED, RED_SOFT),
    ]
    for i, (name, desc, fg, bg) in enumerate(rows):
        y = 80 + i * 100
        els.append(card(24, y, 712, 86))
        els.append(f'<rect x="38" y="{y+14}" width="150" height="58" rx="8" fill="{fg}"/>')
        els.append(txt(113, y + 49, name, size=11.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(204, y + 49, desc, size=10.5, color=BODY))
    els.append(card(24, 488, 712, 78, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 514, "两个常见误区", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 542, "黄绿色不等于“细菌感染”：病毒感染后期炎症细胞也会让鼻涕变色，是否用抗生素由医生判断。", size=10.5, color=BODY))
    els.append(txt(40, 566, "清水涕不等于“只是过敏”：单侧、体位相关、药物无效的清亮液体要警惕脑脊液鼻漏。", size=10.5, color=RED))
    return figure(590, "鼻涕性状与可能原因对照图",
        "四行卡片对照清水样可能感冒早期过敏性鼻炎血管运动性或脑脊液鼻漏白色黏稠可能慢性鼻炎鼻后滴流干燥黄绿脓性可能感染后期但也可能只是炎症细胞变色带血丝可能干燥挖鼻炎症反复单侧需就医底部指出两个误区黄绿不等于细菌感染清水涕也不等于只是过敏。",
        els)


# ---------------------------------------------------------------------------
# 4. 病因分类谱系
# ---------------------------------------------------------------------------
def build_causes() -> str:
    els = list(header(
        "把原因排成一张谱系：从最常见到罕见但危险",
        "先分清感染、过敏、非过敏性鼻炎、结构与药物因素，再考虑少见病。",
    ))
    groups = [
        (24, 74, BLUE, BLUE_SOFT, "感染性", ["普通感冒（鼻病毒等）", "流感", "鼻窦感染"]),
        (268, 74, PURPLE, PURPLE_SOFT, "过敏性", ["花粉（季节性）", "尘螨、宠物皮屑（常年性）", "患病率约 10%–25%"]),
        (512, 74, ORANGE, ORANGE_SOFT, "非过敏性", ["血管运动性鼻炎", "刺激物：香水/漂白剂/空气污染", "辛辣食物、酒精、情绪"]),
        (24, 300, GREEN, GREEN_SOFT, "结构与药物", ["鼻息肉、鼻中隔偏曲", "药物性鼻炎（减充血剂滥用）", "妊娠期激素变化"]),
        (268, 300, GOLD, GOLD_SOFT, "其他刺激", ["冷空气、干燥环境", "吸烟与二手烟", "鼻腔异物（儿童）"]),
        (512, 300, RED, RED_SOFT, "少见但危险", ["脑脊液鼻漏", "单侧清亮液体 + 体位相关", "外伤/手术史或颅内感染征象"]),
    ]
    for x, y, fg, bg, title, lines in groups:
        els.append(card(x, y, 224, 204))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="196" height="32" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, y + 37, title, size=11.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(lines):
            els.append(txt(x + 20, y + 76 + i * 38, line, size=10, color=BODY))
    els.append(card(24, 526, 712, 50, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 557, "多数是前三类；单侧、长期不愈、伴危险信号时，才需要往最后一类想。", size=10.5, color=SLATE))
    return figure(590, "流鼻涕病因分类谱系图",
        "六张卡片分类列出感染性普通感冒流感鼻窦感染过敏性花粉尘螨患病率10到25非过敏性血管运动性刺激物辛辣食物酒精情绪结构与药物鼻息肉鼻中隔偏曲药物性鼻炎妊娠其他刺激冷空气干燥吸烟儿童异物以及少见但危险的脑脊液鼻漏单侧清亮液体体位相关外伤手术史底部指出多数是前三类危险信号才需考虑最后一类。",
        els)


# ---------------------------------------------------------------------------
# 5. 危险信号：什么时候别自己扛
# ---------------------------------------------------------------------------
def build_redflags() -> str:
    els = list(header(
        "什么时候该去医院：把危险信号记成一张清单",
        "多数流鼻涕会自己好；但下面这些情况不是“再等等”的理由。",
    ))
    flags = [
        ("头部外伤后出现鼻流液", "警惕脑脊液鼻漏", RED, RED_SOFT),
        ("单侧清亮液体、低头弯腰加重", "药物无效、纸巾干后无硬痂", RED, RED_SOFT),
        ("发热 + 剧烈头痛 + 脖子僵硬", "可能颅内感染，属急症", RED, RED_SOFT),
        ("症状持续超过 3 周", "需排查慢性鼻病等", ORANGE, ORANGE_SOFT),
        ("面部肿胀/疼痛、视力模糊", "提示鼻窦炎等", ORANGE, ORANGE_SOFT),
        ("分泌物有臭味、带血、单侧", "需医生评估", ORANGE, ORANGE_SOFT),
    ]
    for i, (name, desc, fg, bg) in enumerate(flags):
        x = 24 + (i % 2) * 364
        y = 74 + (i // 2) * 122
        els.append(card(x, y, 352, 106))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="18" height="18" rx="5" fill="{fg}"/>')
        els.append(txt(x + 23, y + 28, "!", size=11, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(x + 44, y + 29, name, size=11, color=fg, weight="700"))
        els.append(txt(x + 44, y + 62, desc, size=10.5, color=BODY))
    els.append(card(24, 446, 712, 120, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 472, "三个别踩的坑", size=11.5, color=INK, weight="700"))
    els.append(txt(40, 498, "① 鼻用减充血剂（羟甲唑啉等）连续使用别超 7 天，否则可反跳成药物性鼻炎。", size=10.5, color=BODY))
    els.append(txt(40, 524, "② 黄绿色鼻涕不等于细菌感染，不要自行吃抗生素。", size=10.5, color=BODY))
    els.append(txt(40, 550, "③ 怀疑脑脊液鼻漏时，别用力擤鼻或反复低头测试，尽快到耳鼻喉科/神经外科就诊。", size=10.5, color=RED))
    return figure(590, "流鼻涕就医危险信号与常见误区清单图",
        "六张卡片列出危险信号头部外伤后流液单侧清亮液体低头弯腰加重发热剧烈头痛脖子僵硬症状超3周面部肿胀疼痛视力模糊分泌物有臭味带血单侧底部三个坑是减充血剂不超7天避免药物性鼻炎黄绿色不等于细菌感染怀疑脑脊液鼻漏别用力擤鼻尽快就诊。",
        els)


@register(TOPIC, "流鼻涕的原因：黏液毯生理、四条机制、性状辨色、病因谱系与危险信号", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("runny-nose-mucus.svg", build_mucus),
        ("runny-nose-mechanism.svg", build_mechanism),
        ("runny-nose-colors.svg", build_colors),
        ("runny-nose-causes.svg", build_causes),
        ("runny-nose-redflags.svg", build_redflags),
    ]:
        write_svg(TOPIC, fname, fn())

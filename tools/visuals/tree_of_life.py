"""How to read the classic three-domain rRNA tree, and where later work revised it.

Original schematics for the blog post about the phone photo of the universal tree.
Branch lengths are topological, not rRNA distances and not years.
"""

from .core import (
    BLUE,
    BLUE_SOFT,
    BODY,
    BORDER,
    CARD_BG,
    GREEN,
    GREEN_SOFT,
    INK,
    MUTED,
    ORANGE,
    ORANGE_SOFT,
    SLATE,
    SLATE_SOFT,
    WIDTH,
    card,
    figure,
    header,
    register,
    txt,
    write_svg,
)

TOPIC = "tree-of-life"
SUBDIR = "tree-of-life"

RED = "#b42318"
RED_SOFT = "#fdeceb"
BROWN = "#8a4b16"
BROWN_SOFT = "#f8efe4"
PURPLE = "#6d28d9"
PURPLE_SOFT = "#f3e8ff"

# USGS Age of the Earth: 4.54 Ga, uncertainty < 1%.
EARTH_GA = 4.54
# Plot window is slightly wider than 4.54 so the formation tick is not on the frame.
AXIS_MAX = 4.60
AXIS_X0 = 78.0
AXIS_X1 = 700.0


def _hours_from_start(age_ga: float) -> float:
    """Map 'billion years ago' onto a 24 h clock whose midnight is Earth formation."""
    assert 0 <= age_ga <= EARTH_GA
    return 24.0 * (1.0 - age_ga / EARTH_GA)


def _clock(age_ga: float) -> str:
    hours = _hours_from_start(age_ga)
    h = int(hours)
    m = int(round((hours - h) * 60))
    if m == 60:
        h += 1
        m = 0
    return f"{h:02d}:{m:02d}"


def _x_age(age_ga: float) -> float:
    assert 0 <= age_ga <= AXIS_MAX
    return AXIS_X0 + (AXIS_MAX - age_ga) / AXIS_MAX * (AXIS_X1 - AXIS_X0)


def _verify_numbers() -> None:
    # Worked clock: GOE onset 2.4 Ga → 11:19; end of the 2.1 Ga window → 12:54.
    assert _clock(4.54) == "00:00"
    assert _clock(3.9) == "03:23"
    assert _clock(3.4) == "06:02"
    assert _clock(2.4) == "11:19"
    assert _clock(2.1) == "12:54"
    assert _clock(2.053) == "13:09"
    assert _clock(1.84) == "14:16"
    assert _clock(1.21) == "17:36"
    assert _clock(0) == "24:00"
    # Older events sit to the left.
    assert _x_age(4.54) < _x_age(3.9) < _x_age(3.4) < _x_age(2.4)
    assert _x_age(2.4) < _x_age(2.1) < _x_age(1.84) < _x_age(1.21) < _x_age(0)
    # The 1.84 Ga eukaryote bound falls inside the wide 2.053–1.21 mitochondrial window.
    assert 2.053 > 1.84 > 1.21
    # Iwabe et al. 1989 bootstrap probabilities cited in the article, all high but not identical.
    boots = (0.96, 0.79, 1.0, 1.0)
    assert min(boots) == 0.79 and max(boots) == 1.0
    # Williams et al. 2020: one Heimdall placement PP 0.79, a bin inside that clade PP 0.95.
    assert 0.79 < 0.95 < 1.0


def build_how_to_read() -> str:
    """Fig 1. Topology of the photo: two nested splits, plus the arch that is not a branch."""
    # Screen y increases downward. The later split must sit higher (smaller y).
    y_root = 392
    y_split1 = 300  # bacteria | (archaea + eukaryotes)
    y_split2 = 214  # archaea | eukaryotes
    assert y_split2 < y_split1 < y_root

    els = []
    els.extend(
        header(
            "先看两个分叉，再看那道拱门",
            "示意相册里那张三色生命树的拓扑。枝长没有按序列差异，也没有按年份。",
        )
    )
    els.append(card(16, 72, 728, 368))

    # Trunk and two nested splits.
    els.append(f'<line x1="250" y1="{y_root}" x2="250" y2="{y_split1}" stroke="{INK}" stroke-width="3"/>')
    els.append(f'<circle cx="250" cy="{y_split1}" r="5" fill="{INK}"/>')
    # Bacteria to the left.
    els.append(
        f'<path d="M250,{y_split1} C190,{y_split1} 150,250 118,168" fill="none" '
        f'stroke="{BLUE}" stroke-width="3"/>'
    )
    # Stem shared by archaea and eukaryotes.
    els.append(
        f'<path d="M250,{y_split1} C330,{y_split1} 390,260 430,{y_split2}" fill="none" '
        f'stroke="{SLATE}" stroke-width="3"/>'
    )
    els.append(f'<circle cx="430" cy="{y_split2}" r="5" fill="{INK}"/>')
    els.append(
        f'<path d="M430,{y_split2} C400,{y_split2 - 10} 360,160 318,132" fill="none" '
        f'stroke="{RED}" stroke-width="3"/>'
    )
    els.append(
        f'<path d="M430,{y_split2} C490,{y_split2 - 10} 560,160 620,132" fill="none" '
        f'stroke="{BROWN}" stroke-width="3"/>'
    )

    # Short tip ticks so each name is a branch, not a floating label.
    tips = [
        (118, 168, 96, 132, "产水菌·热袍菌", BLUE),
        (150, 188, 168, 168, "蓝细菌", BLUE),
        (168, 210, 196, 196, "变形菌", BLUE),
        (318, 132, 300, 108, "甲烷菌·嗜盐菌", RED),
        (360, 150, 392, 128, "热网菌·热变形菌", RED),
        (620, 132, 648, 108, "动物·植物·真菌", BROWN),
        (590, 148, 620, 148, "双滴虫等", BROWN),
    ]
    for x1, y1, x2, y2, _lab, col in tips:
        els.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.6"/>'
        )
    els.append(txt(96, 124, "产水菌·热袍菌", size=11.5, color=BLUE, anchor="start", weight="600"))
    els.append(txt(168, 160, "蓝细菌", size=11.5, color=BLUE, anchor="start", weight="600"))
    els.append(txt(204, 196, "变形菌", size=11.5, color=BLUE, anchor="start", weight="600"))
    els.append(txt(292, 124, "甲烷菌·嗜盐菌", size=11.5, color=RED, anchor="end", weight="600"))
    els.append(txt(400, 156, "热网菌·热变形菌", size=11.5, color=RED, anchor="start", weight="600"))
    els.append(txt(648, 100, "动物·植物·真菌", size=11.5, color=BROWN, anchor="start", weight="600"))
    els.append(txt(628, 152, "双滴虫等", size=11.5, color=BROWN, anchor="start", weight="600"))

    # Phenotype arch stays inside the card, over bacteria and archaea only.
    els.append(
        '<path d="M78,150 C150,96 340,96 455,132" fill="none" stroke="#6d28d9" '
        'stroke-width="2" stroke-dasharray="6 4"/>'
    )
    els.append(txt(500, 96, "拱门只盖住细菌和古菌", size=12, color=PURPLE, weight="700"))
    els.append(txt(500, 114, "虚线，不是亲缘分支", size=11.5, color=PURPLE))

    # Numbered nodes.
    els.append(txt(262, y_split1 + 4, "①", size=12, color=INK, weight="700"))
    els.append(txt(442, y_split2 + 4, "②", size=12, color=INK, weight="700"))
    els.append(txt(214, y_root + 20, "生命起源", size=13, color=INK, anchor="middle", weight="700"))
    els.append(txt(214, y_root + 38, "早于图上每一个现生名字", size=11.5, color=MUTED, anchor="middle"))

    els.append(card(500, 168, 228, 118, fill=SLATE_SOFT))
    els.append(txt(514, 190, "怎么比亲缘", size=13, color=INK, weight="700"))
    els.append(txt(514, 212, "① 比 ② 更低、更早", size=12, color=BODY))
    els.append(txt(514, 232, "② 只属于右边那一支", size=12, color=BODY))
    els.append(txt(514, 252, "古菌因此更靠近真核", size=12, color=BODY))
    els.append(txt(514, 272, "而不是更靠近细菌", size=12, color=BODY))

    # Four reading steps. Full-width rows, short text.
    steps = [
        ("1", BLUE, "黑线底端写着生命起源", "它不是第一个细胞，也不是图上所有名字的共祖时刻"),
        ("2", INK, "① 细菌单独分出", "剩下的一支后来才分成古菌和真核"),
        ("3", RED, "② 更高，所以共祖更晚", "古菌和真核的共祖，晚于它们和细菌的共祖"),
        ("4", PURPLE, "拱门按“没有细胞核”捆回去", "捆的是细菌加古菌，和树枝的亲缘相反"),
    ]
    y0 = 456
    for i, (num, col, title, note) in enumerate(steps):
        y = y0 + i * 52
        els.append(card(16, y, 728, 46))
        els.append(
            f'<circle cx="40" cy="{y + 23}" r="12" fill="{col}"/>'
        )
        els.append(txt(40, y + 27, num, size=12, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(64, y + 20, title, size=13, color=INK, weight="700"))
        els.append(txt(64, y + 38, note, size=12, color=SLATE))

    return figure(
        668,
        "三色生命树怎么读：两个分叉和一道不是分支的拱门",
        "示意图按相册中生命树的拓扑重画：黑线底端是生命起源，第一个分叉把细菌和其余生物分开，第二个更高的分叉再把古菌和真核生物分开。顶端虚线拱门把细菌和古菌按没有细胞核捆在一起，它不是亲缘分支。枝长不表示序列差异或年份。",
        els,
    )


def build_timeline() -> str:
    """Fig 2. Linear geological axis plus the 24-hour clock used in the sister article."""
    _verify_numbers()
    els = []
    els.extend(
        header(
            "枝长不是年份：分叉要放回地球时间",
            "横轴左老右新，按距今十亿年线性刻度。钟点把 4.54 十亿年收成 24 小时。",
        )
    )
    els.append(card(16, 72, 728, 196))
    axis_y = 168
    els.append(
        f'<line x1="{AXIS_X0}" y1="{axis_y}" x2="{AXIS_X1}" y2="{axis_y}" '
        f'stroke="{INK}" stroke-width="2"/>'
    )
    # GOE bar and mitochondrial window sit on opposite sides of the axis so they can overlap in time.
    x_goe0, x_goe1 = _x_age(2.4), _x_age(2.1)
    x_mit0, x_mit1 = _x_age(2.053), _x_age(1.21)
    els.append(
        f'<rect x="{x_goe0:.1f}" y="{axis_y - 28}" width="{x_goe1 - x_goe0:.1f}" height="10" '
        f'rx="3" fill="{ORANGE}"/>'
    )
    els.append(
        f'<rect x="{x_mit0:.1f}" y="{axis_y + 18}" width="{x_mit1 - x_mit0:.1f}" height="10" '
        f'rx="3" fill="{BLUE}"/>'
    )
    ticks = [
        (4.54, "4.54", "地球"),
        (3.9, ">3.9", "LUCA 下界"),
        (3.4, "3.4", "细胞化石"),
        (1.84, "<1.84", "真核上界"),
        (0.0, "0", "今天"),
    ]
    for age, lab, name in ticks:
        x = _x_age(age)
        els.append(
            f'<line x1="{x:.1f}" y1="{axis_y - 8}" x2="{x:.1f}" y2="{axis_y + 8}" '
            f'stroke="{INK}" stroke-width="1.6"/>'
        )
        anchor = "start" if age > 4 else ("end" if age == 0 else "middle")
        dx = 4 if age > 4 else (-4 if age == 0 else 0)
        els.append(txt(x + dx, axis_y - 36, lab, size=11.5, color=INK, anchor=anchor, weight="700"))
        els.append(txt(x + dx, axis_y - 52, name, size=11.5, color=SLATE, anchor=anchor))

    els.append(txt(AXIS_X0, 248, "橙条：大氧化 2.4–2.1", size=12, color=ORANGE, weight="600"))
    els.append(txt(280, 248, "蓝条：线粒体共生 2.053–1.21", size=12, color=BLUE, weight="600"))
    els.append(txt(560, 248, "单位：十亿年前", size=12, color=MUTED))

    rows = [
        (ORANGE, "4.54", "00:00", "地球与陨石同一套铅同位素年龄"),
        (INK, "早于 3.9", "早于 03:23", "细胞生命的最后共祖 LUCA，只给了下界"),
        (GREEN, "约 3.4", "约 06:02", "斯特雷利池，目前较有把握的细胞化石"),
        (ORANGE, "2.4–2.1", "11:19–12:54", "大氧化：硫同位素异常在此后消失"),
        (BLUE, "2.053–1.21", "13:09–17:36", "线粒体共生的分子钟区间，很宽"),
        (BROWN, "上界 1.84", "晚于 14:16", "现生真核冠群比 18.4 亿年前更接近今天"),
    ]
    for i, (col, age, clock, meaning) in enumerate(rows):
        y = 284 + i * 52
        els.append(card(16, y, 728, 46))
        els.append(f'<rect x="28" y="{y + 14}" width="14" height="18" rx="3" fill="{col}"/>')
        els.append(txt(56, y + 29, age, size=13, color=INK, weight="700"))
        els.append(txt(230, y + 29, clock, size=13, color=BODY, weight="600"))
        els.append(txt(390, y + 29, meaning, size=13, color=BODY))

    return figure(
        610,
        "生命树主要节点的地质时间与 24 小时钟",
        "横轴从 46 亿年前的刻度线性排到今天，地球形成标在 45.4 亿年。橙色区间是 24 到 21 亿年前的大氧化事件，蓝色区间是 20.53 到 12.1 亿年前的线粒体共生分子钟范围。表中钟点把 45.4 亿年收成 24 小时，形成时刻为 00:00。",
        els,
    )


def build_mergers() -> str:
    """Fig 3. Two grafts the splitting tree cannot draw, with a one-shot engulfment."""
    css = """
@keyframes engulf {
  0% { transform: translate(0px, 0px); }
  100% { transform: translate(78px, 8px); }
}
.guest { animation: engulf 3.2s ease-in-out 1 forwards; }
@media (prefers-reduced-motion: reduce) {
  .guest { animation: none !important; transform: translate(78px, 8px); }
}
"""
    els = []
    els.extend(
        header(
            "分叉之后还有两次搬家",
            "动画只播放一次，停在细菌进入宿主的终态。它表示次序，不表示这花了多少时间。",
        )
    )

    # Three contributions.
    cols = [
        (16, BLUE, BLUE_SOFT, "蓝 · 细菌", "变形菌里的一支", "α-变形菌，后来的线粒体"),
        (258, RED, RED_SOFT, "红 · 古菌", "信息处理更像真核", "膜却是醚脂，和细菌、真核不同"),
        (500, BROWN, BROWN_SOFT, "棕 · 真核", "核基因偏古菌", "能量细胞器偏细菌"),
    ]
    for x, fg, bg, title, line2, line3 in cols:
        els.append(card(x, 72, 230, 96, fill=bg, stroke=fg))
        els.append(txt(x + 16, 100, title, size=14, color=fg, weight="700"))
        els.append(txt(x + 16, 124, line2, size=13, color=BODY))
        els.append(txt(x + 16, 146, line3, size=13, color=BODY))

    # Merger 1, animated.
    els.append(card(16, 184, 360, 250))
    els.append(txt(32, 210, "第一次：线粒体", size=14, color=BLUE, weight="700"))
    els.append(txt(32, 232, "起点在宿主外面，终态停在里面", size=12, color=SLATE))
    # Host
    els.append(
        f'<ellipse cx="230" cy="320" rx="78" ry="58" fill="{RED_SOFT}" stroke="{RED}" stroke-width="2"/>'
    )
    els.append(txt(230, 300, "古菌一侧的宿主", size=12, color=RED, anchor="middle", weight="600"))
    els.append(txt(230, 340, "终态", size=12, color=MUTED, anchor="middle"))
    # Guest starts to the left of the host and translates in.
    els.append('<g class="guest">')
    els.append(
        f'<circle cx="112" cy="312" r="16" fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="2"/>'
    )
    els.append(txt(112, 316, "菌", size=12, color=BLUE, anchor="middle", weight="700"))
    els.append("</g>")
    els.append(txt(112, 352, "起点", size=12, color=BLUE, anchor="middle"))
    els.append(
        f'<line x1="132" y1="330" x2="168" y2="336" stroke="{BLUE}" stroke-width="1.4" '
        f'stroke-dasharray="4 3" marker-end="url(#arr-blue)"/>'
    )

    # Merger 2, static end state. Plants only.
    els.append(card(390, 184, 354, 250))
    els.append(txt(406, 210, "第二次：叶绿体", size=14, color=GREEN, weight="700"))
    els.append(txt(406, 232, "只发生在后来的植物这一支", size=12, color=SLATE))
    els.append(
        f'<ellipse cx="560" cy="320" rx="78" ry="58" fill="{BROWN_SOFT}" stroke="{BROWN}" stroke-width="2"/>'
    )
    els.append(
        f'<ellipse cx="536" cy="328" rx="18" ry="12" fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="1.6"/>'
    )
    els.append(
        f'<ellipse cx="586" cy="314" rx="16" ry="11" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.6"/>'
    )
    els.append(txt(536, 332, "线", size=11.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(586, 318, "叶", size=11.5, color=GREEN, anchor="middle", weight="700"))
    els.append(txt(560, 392, "已经有线粒体的真核 + 蓝细菌", size=12, color=BODY, anchor="middle"))
    els.append(txt(560, 412, "动物和真菌没有走这第二步", size=12, color=MUTED, anchor="middle"))

    els.append(card(16, 450, 728, 78, fill=SLATE_SOFT))
    els.append(txt(32, 478, "关掉动态效果时，左边直接停在终态：蓝圈在红色宿主里面。", size=13, color=BODY))
    els.append(txt(32, 502, "右边本来就是终态。两次搬家都是细胞并到一起，不是树又分出一根枝。", size=13, color=BODY))

    return figure(
        548,
        "线粒体与叶绿体两次内共生的次序",
        "第一次是古菌一侧的宿主接纳一个细菌，动画中的蓝圈从宿主外移到宿主内并停住，只表示次序。第二次是已经拥有线粒体的真核生物再接纳蓝细菌，成为叶绿体，动物和真菌没有这一步。减少动态效果时左边直接显示终态。",
        els,
        extra_css=css,
    )


def build_revision() -> str:
    """Fig 4. The photo's three primary branches beside eukaryotes nested in archaea."""
    els = []
    els.extend(
        header(
            "同一份亲缘，两种画法",
            "左边是照片的三域并列。右边把真核生物画进古菌内部，这是 2020 年基因组分析的骨架。",
        )
    )
    els.append(card(16, 72, 356, 300))
    els.append(txt(32, 98, "照片：三域并列", size=14, color=INK, weight="700"))
    els.append(txt(32, 118, "谁也没有从谁里面长出来", size=12, color=MUTED))
    els.append(f'<line x1="80" y1="340" x2="80" y2="250" stroke="{INK}" stroke-width="2.4"/>')
    els.append(f'<line x1="80" y1="250" x2="40" y2="160" stroke="{BLUE}" stroke-width="2.4"/>')
    els.append(f'<line x1="80" y1="250" x2="200" y2="200" stroke="{SLATE}" stroke-width="2.4"/>')
    els.append(f'<line x1="200" y1="200" x2="160" y2="150" stroke="{RED}" stroke-width="2.4"/>')
    els.append(f'<line x1="200" y1="200" x2="280" y2="150" stroke="{BROWN}" stroke-width="2.4"/>')
    els.append(txt(40, 150, "细菌", size=13, color=BLUE, anchor="end", weight="700"))
    els.append(txt(150, 140, "古菌", size=13, color=RED, anchor="end", weight="700"))
    els.append(txt(292, 146, "真核", size=13, color=BROWN, anchor="start", weight="700"))
    els.append(txt(40, 332, "①", size=12, color=INK, weight="700"))
    els.append(txt(210, 196, "②", size=12, color=INK, weight="700"))

    els.append(card(388, 72, 356, 300))
    els.append(txt(404, 98, "修订：真核嵌在古菌里", size=14, color=INK, weight="700"))
    els.append(txt(404, 118, "两域，再加上一次内共生", size=12, color=MUTED))
    # Bacteria outside; archaea bracket contains Asgard and eukaryotes.
    els.append(f'<line x1="450" y1="340" x2="450" y2="230" stroke="{INK}" stroke-width="2.4"/>')
    els.append(f'<line x1="450" y1="230" x2="420" y2="160" stroke="{BLUE}" stroke-width="2.4"/>')
    els.append(f'<line x1="450" y1="230" x2="620" y2="200" stroke="{RED}" stroke-width="2.4"/>')
    els.append(f'<line x1="620" y1="200" x2="560" y2="150" stroke="{RED}" stroke-width="2.2"/>')
    els.append(
        f'<line x1="620" y1="200" x2="690" y2="168" stroke="{BROWN}" stroke-width="2.4"/>'
    )
    els.append(txt(420, 150, "细菌", size=13, color=BLUE, anchor="end", weight="700"))
    els.append(txt(548, 140, "其他古菌", size=13, color=RED, anchor="end", weight="700"))
    els.append(txt(668, 158, "真核", size=13, color=BROWN, anchor="start", weight="700"))
    # Bracket marking Archaea including the eukaryotic branch.
    els.append(
        f'<path d="M530,128 H710 V210 H700" fill="none" stroke="{RED}" stroke-width="1.4" '
        f'stroke-dasharray="5 3"/>'
    )
    els.append(txt(620, 122, "古菌（含真核）", size=12, color=RED, anchor="middle", weight="700"))
    els.append(txt(560, 188, "阿斯加德", size=11.5, color=RED, anchor="end"))

    els.append(card(16, 388, 728, 92, fill=SLATE_SOFT))
    els.append(txt(32, 416, "右边多出来的那截棕色短枝，核基因组接在古菌上，线粒体基因组接在细菌上。", size=13, color=BODY))
    els.append(txt(32, 440, "照片把这两段历史收成一次分叉，所以真核看起来像第三支并立的原始谱系。", size=13, color=BODY))
    els.append(txt(32, 464, "海姆达尔古菌是 2020 年数据里最接近的候选，具体姐妹群还会随新基因组移动。", size=13, color=SLATE))

    return figure(
        500,
        "三域并列与真核生物嵌在古菌内部的对照",
        "左图按照片把细菌、古菌、真核画成三个初级分支。右图细菌仍在第一个分叉之外，真核生物从古菌内部的阿斯加德一支长出，外面的虚线框把真核算进古菌。核基因组与线粒体基因组来自不同分支。",
        els,
    )


@register(TOPIC, "生命树照片：三域拓扑、地质时间、两次内共生与两域修订", "science_tech")
def build_all() -> None:
    _verify_numbers()
    write_svg(SUBDIR, "how-to-read", build_how_to_read())
    write_svg(SUBDIR, "timeline", build_timeline())
    write_svg(SUBDIR, "mergers", build_mergers())
    write_svg(SUBDIR, "two-domain", build_revision())

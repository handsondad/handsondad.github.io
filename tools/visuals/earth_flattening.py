"""地球扁率：等位面推导、克莱罗关系、J2 摄动、太阳同步与临界倾角。"""

from __future__ import annotations

import math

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

TOPIC = "earth-flattening"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"

A = 6378.137
B = 6356.752
OMEGA = 7.2921159e-5
GM = 398600.4418
J2 = 1.08263e-3
M_PARAM = OMEGA**2 * A**3 / GM
F_CLAIRAUT = 1.5 * J2 + 0.5 * M_PARAM
F_OBS = (A - B) / A
DAY = 86400.0


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mattr = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mattr}/>'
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


def _nodal_rate(a, i_deg, e=0.0):
    n = math.sqrt(GM / a**3)
    p = a * (1 - e * e)
    return -1.5 * J2 * n * (A / p) ** 2 * math.cos(math.radians(i_deg))


def _apsidal_rate(a, i_deg, e=0.0):
    n = math.sqrt(GM / a**3)
    p = a * (1 - e * e)
    return 0.75 * J2 * n * (A / p) ** 2 * (5 * math.cos(math.radians(i_deg)) ** 2 - 1)


def _verify() -> None:
    assert 0.0033 < M_PARAM < 0.0036
    assert abs(F_CLAIRAUT - 0.0033546) < 1e-6
    assert abs(F_OBS - 0.0033529) < 1e-6
    assert abs((1 / F_OBS) - 298.25) < 0.1
    assert abs(math.degrees(math.acos(math.sqrt(0.2))) - 63.4349) < 0.001
    iss = _nodal_rate(A + 420, 51.6)
    assert abs(math.degrees(iss) * DAY + 4.95) < 0.05
    sso = A + 700
    target = math.radians(0.9856) / DAY
    cosi = -target / (1.5 * J2 * math.sqrt(GM / sso**3) * (A / sso) ** 2)
    assert abs(math.degrees(math.acos(cosi)) - 98.19) < 0.02


# ---------------------------------------------------------------------------
# 1. 全景
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "地球为什么是扁的：旋转把“水平面”改成了一个椭球",
        "赤道半径比极半径大约多 21.4 km；扁率只有约 1/298，图里为了看清把形状夸张了。",
    ))
    els.append('<ellipse cx="300" cy="190" rx="190" ry="128" fill="#e8f2ff" stroke="3"/>')
    els.append(_line(110, 190, 490, 190, stroke=BLUE, sw=1.2, dash="6 4"))
    els.append(_line(300, 62, 300, 318, stroke=RED, sw=1.2, dash="6 4"))
    els.append(txt(300, 182, "赤道 a = 6378.137 km", size=10.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(312, 100, "极半径 b = 6356.752 km", size=10.5, color=RED))
    els.append(txt(300, 340, "f = (a − b)/a ≈ 1/298.26", size=11.5, color=INK, anchor="middle", weight="700"))
    els.append(txt(300, 366, "赤道比两极鼓出约 21.4 km（形状夸张示意，非真实比例）", size=10.5, color=MUTED, anchor="middle"))
    els.append(f'<path d="M118 116 Q300 34 482 116" fill="none" stroke="{ORANGE}" stroke-width="1.8" stroke-dasharray="6 5"/>')
    els.append(txt(300, 86, "自转 ω", size=10.5, color=ORANGE, anchor="middle"))

    els.extend(_box(516, 96, 220, 156, "地球扁了以后", [
        "质量分布不再是球对称",
        "引力场出现 J2 项",
        "卫星轨道面会缓慢转动",
        "近地点也会进动",
    ], PURPLE, PURPLE_SOFT))
    els.extend(_box(516, 268, 220, 120, "这不是小事", [
        "太阳同步轨道靠它实现",
        "临界倾角能冻结近地点",
        "GPS 星历必须建模 J2",
    ], GREEN, GREEN_SOFT))
    els.append(txt(24, 410, "一句话：自转改变等位面形状；形状改变引力场；引力场改写卫星轨道。", size=10.5, color=INK, weight="700"))
    return figure(436, "地球扁率与卫星J2影响的全景示意图",
        "图中用夸张比例画出扁球地球赤道半径6378.137公里极半径6356.752公里扁率约1除以298.26并标出自转方向右侧两卡说明扁球质量分布带来J2项使卫星轨道面和近地点进动并支撑太阳同步轨道与临界倾角设计。",
        els)


# ---------------------------------------------------------------------------
# 2. 等位面
# ---------------------------------------------------------------------------
def build_equipotential() -> str:
    els = list(header(
        "液体表面为什么必须鼓起来：等势面的条件",
        "在随地球一起转动的坐标系里，表面感受到的是引力加离心势；静止海面必须处处与有效重力垂直。",
    ))
    els.append('<ellipse cx="230" cy="220" rx="150" ry="98" fill="#e8f2ff" stroke="3"/>')
    els.append(_line(230, 122, 230, 318, stroke=RED, sw=1, dash="5 4"))
    els.append(_line(80, 220, 380, 220, stroke=BLUE, sw=1, dash="5 4"))
    els.append(f'<circle cx="230" cy="220" r="5" fill="{SLATE}"/>')
    els.append(txt(230, 236, "地心", size=10.5, color=MUTED, anchor="middle"))

    els.append(_line(230, 122, 230, 82, stroke=RED, sw=2, marker="arr-blue"))
    els.append(txt(242, 100, "极地：离心势≈0", size=10.5, color=RED))
    els.append(_line(380, 220, 430, 220, stroke=ORANGE, sw=2, marker="arr-orange"))
    els.append(txt(330, 206, "赤道：离心力最大", size=10.5, color=ORANGE))
    els.append(_line(380, 220, 340, 220, stroke=BLUE, sw=2, marker="arr-blue"))
    els.append(txt(320, 244, "引力", size=10.5, color=BLUE))
    els.append(txt(230, 344, "合成后的有效重力仍要垂直于表面", size=10.5, color=INK, anchor="middle", weight="700"))

    els.append(card(434, 76, 302, 152, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(452, 106, "有效势：两件事相加", size=11.5, color=BLUE, weight="700"))
    els.append(txt(452, 142, "引力势：−GM / r", size=11, color=INK))
    els.append(txt(452, 178, "离心势：−½ ω² r² sin²θ", size=11, color=INK))
    els.append(txt(452, 212, "θ 从自转轴量起，赤道 θ = 90°", size=10.5, color=MUTED))

    els.append(card(434, 250, 302, 150, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(452, 280, "平衡条件", size=11.5, color=GREEN, weight="700"))
    els.append(txt(452, 316, "海面是等位面：沿面走一圈势不变。", size=10.5, color=BODY))
    els.append(txt(452, 348, "赤道被离心势抬高，极区相对更低，", size=10.5, color=BODY))
    els.append(txt(452, 376, "于是地球成为两极稍扁的旋转椭球。", size=10.5, color=GREEN))

    els.append(txt(24, 404, "注意：这里说的是几何形状，不是大气或云的形状；固体地球长期受力也会蠕变接近流体静力平衡。", size=10.5, color=MUTED))
    return figure(434, "地球自转离心势与等位面形成扁球示意图",
        "左侧画出扁球地球赤道处离心力向外最大极地离心力近似为零引力指向地心两者合成的有效重力仍需垂直于海面右侧两卡给出有效势等于引力势加离心势以及海面为等位面的平衡条件说明赤道抬升极区相对更低形成旋转椭球。",
        els)


# ---------------------------------------------------------------------------
# 3. 克莱罗关系推导
# ---------------------------------------------------------------------------
def build_derivation() -> str:
    els = list(header(
        "把扁率算出来：从势能展开到 f = 3/2 J2 + 1/2 m",
        "只保留一阶小量：扁率 f、动力形状因子 J2、自转参数 m 都很小，展开后厚度项必须互相抵消。",
    ))
    steps = [
        (24, 76, BLUE, BLUE_SOFT, "① 表面形状", "r(θ) = a[1 − f cos²θ]", "θ = 0 是极，θ = 90° 是赤道"),
        (392, 76, GREEN, GREEN_SOFT, "② 外部势能", "U = −GM/r[1 − J₂(a/r)²P₂] − ½ω²r²sin²θ", "P₂ = (3cos²θ − 1)/2"),
        (24, 254, PURPLE, PURPLE_SOFT, "③ 代入表面并展开", "U ≈ GM/a[1 + (f − 3J₂/2 − m/2)cos²θ] + 常数", "m = ω²a³ / GM"),
        (392, 254, ORANGE, ORANGE_SOFT, "④ 等位面要求", "cos²θ 的系数必须为 0", "所以 f = 3J₂/2 + m/2"),
    ]
    for x, y, fg, bg, title, formula, note in steps:
        els.append(card(x, y, 344, 154, fill=bg, stroke=fg))
        els.append(txt(x + 20, y + 28, title, size=11.5, color=fg, weight="700"))
        els.append(txt(x + 20, y + 70, formula, size=10.5, color=INK))
        els.append(txt(x + 20, y + 116, note, size=10.5, color=MUTED))

    els.append(card(24, 438, 712, 84, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 468, "代进地球数值", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 500, "m = 0.003461，J₂ = 0.00108263  →  f = 0.0033546，1/f ≈ 298.09；观测 f = 0.0033529，1/f ≈ 298.25。", size=10.5, color=BODY))
    els.append(txt(42, 520, "相差不到万分之一——这就是克莱罗定理把形状、质量和自转绑在一起的威力。", size=10.5, color=GREEN))
    return figure(542, "地球扁率克莱罗关系推导与数值验算图",
        "四张卡片依次给出表面形状r等于a乘1减f乘cos平方theta外部势能含J2项和离心势代入表面展开后cos平方theta系数为f减二分之三J2减二分之一m以及等位面要求系数为零得到f等于二分之三J2加二分之一m底部代入地球数值得到f约0.0033546与观测0.0033529高度一致。",
        els)


# ---------------------------------------------------------------------------
# 4. J2 场与轨道面力矩
# ---------------------------------------------------------------------------
def build_j2field() -> str:
    els = list(header(
        "J2 是什么：赤道鼓包给引力场加了一个“四极项”",
        "球对称引力只指向地心；扁球多出来的赤道质量会把卫星轻轻拉向赤道面。",
    ))
    els.append('<ellipse cx="235" cy="220" rx="150" ry="96" fill="#e8f2ff" stroke="3"/>')
    els.append(f'<ellipse cx="235" cy="220" rx="182" ry="34" fill="none" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="7 5"/>')
    els.append(txt(235, 156, "赤道鼓出的质量环", size=10.5, color=ORANGE, anchor="middle"))
    els.append(f'<circle cx="235" cy="220" r="5" fill="{SLATE}"/>')
    els.append(f'<circle cx="390" cy="126" r="7" fill="{PURPLE}"/>')
    els.append(txt(404, 122, "卫星", size=10.5, color=PURPLE))
    els.append(_line(390, 126, 235, 220, stroke=BLUE, sw=2, marker="arr-blue"))
    els.append(txt(300, 158, "球对称引力", size=10.5, color=BLUE))
    els.append(_line(390, 126, 320, 176, stroke=RED, sw=2, marker="arr-orange"))
    els.append(txt(360, 172, "J2 附加牵引", size=10.5, color=RED))
    els.append(_line(390, 126, 390, 240, stroke=PURPLE, sw=1.2, dash="4 4"))
    els.append(txt(400, 240, "轨道平面", size=10.5, color=PURPLE))

    els.append(card(444, 76, 292, 190, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(462, 106, "势能里的 J2 项", size=11.5, color=BLUE, weight="700"))
    els.append(txt(462, 144, "−GM/r · J₂(a/r)² P₂(cosθ)", size=11, color=INK))
    els.append(txt(462, 182, "P₂ = (3cos²θ − 1)/2", size=10.5, color=BODY))
    els.append(txt(462, 220, "J₂ > 0 表示赤道鼓包占主导；", size=10.5, color=BODY))
    els.append(txt(462, 246, "月球、木星的 J2 由各自形状决定。", size=10.5, color=MUTED))

    els.append(card(444, 288, 292, 140, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(462, 318, "结果不是“掉下来”", size=11.5, color=GREEN, weight="700"))
    els.append(txt(462, 354, "附加力太弱，主要改变轨道方向，", size=10.5, color=BODY))
    els.append(txt(462, 382, "而不是一眼可见的高度突变。", size=10.5, color=BODY))
    els.append(txt(462, 410, "长期累积后，节点和近地点慢慢漂移。", size=10.5, color=GREEN))

    els.append(txt(24, 454, "注意：图里橙色环只是强调多出来的赤道质量，不是地球外面真有一圈物质。", size=10.5, color=INK, weight="700"))
    return figure(476, "地球J2赤道鼓包对卫星产生附加引力示意图",
        "中间画出扁球地球和夸张的赤道质量环卫星受到指向地心的主要引力和偏向赤道面的J2附加牵引右侧说明J2势能项形式以及J2大于0代表赤道鼓包主导底部强调附加力很弱主要改变轨道方向而非高度并注明橙环只是示意。",
        els)


# ---------------------------------------------------------------------------
# 5. 节点与近地点进动
# ---------------------------------------------------------------------------
def build_precession() -> str:
    els = list(header(
        "卫星被 J2 慢慢拧动：升交点退，近地点进",
        "一阶长期项告诉我们两件事：轨道平面绕地轴转，椭圆长轴在轨道面内转。",
    ))
    els.append(card(24, 76, 344, 330, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "升交点进动 Ω̇", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 148, "Ω̇ = −(3/2)nJ₂(Rₑ/p)² cos i", size=11, color=INK, weight="700"))
    els.append(txt(42, 188, "p = a(1 − e²)，n = √(GM/a³)", size=10.5, color=BODY))
    els.append(txt(42, 230, "i < 90°：Ω̇ < 0，节点向西退", size=10.5, color=RED))
    els.append(txt(42, 266, "i > 90°：Ω̇ > 0，节点向东进", size=10.5, color=GREEN))
    els.append(txt(42, 302, "i = 90°：cos i = 0，一阶为零", size=10.5, color=MUTED))
    els.append(txt(42, 350, "ISS 高度约 420 km、i = 51.6°：", size=10.5, color=BODY))
    els.append(txt(42, 380, "节点约 −4.95° / 天。", size=10.5, color=BLUE, weight="700"))

    els.append(card(392, 76, 344, 330, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(410, 106, "近地点进动 ω̇", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(410, 148, "ω̇ = (3/4)nJ₂(Rₑ/p)²(5cos²i − 1)", size=11, color=INK, weight="700"))
    els.append(txt(410, 188, "括号里的 5cos²i − 1 决定方向", size=10.5, color=BODY))
    els.append(txt(410, 230, "i < 63.4°：ω̇ > 0，近地点前进", size=10.5, color=GREEN))
    els.append(txt(410, 266, "63.4° < i < 116.6°：ω̇ < 0", size=10.5, color=RED))
    els.append(txt(410, 302, "i > 116.6°：ω̇ > 0", size=10.5, color=GREEN))
    els.append(txt(410, 350, "临界倾角：cos²i = 1/5", size=10.5, color=BODY))
    els.append(txt(410, 380, "i ≈ 63.435° 或 116.565° 时冻结。", size=10.5, color=ORANGE, weight="700"))

    els.append(card(24, 430, 712, 68, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 460, "为什么节点会退？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 488, "赤道鼓包让轨道面受到一个绕地轴的力矩；轨道角动量方向被慢慢拖着走，这就是节点进动。", size=10.5, color=BODY))
    return figure(518, "J2引起的升交点进动与近地点进动公式图",
        "左侧卡片给出升交点进动公式并说明顺行轨道节点西退逆行轨道节点东进极轨一阶为零以ISS为例约每天负4.95度右侧卡片给出近地点进动公式并说明临界倾角63.435度和116.565度处近地点冻结底部解释赤道鼓包产生绕地轴力矩拖着轨道角动量缓慢转动。",
        els)


# ---------------------------------------------------------------------------
# 6. 应用：太阳同步与临界倾角
# ---------------------------------------------------------------------------
def build_applications() -> str:
    els = list(header(
        "把缺点变成功能：太阳同步轨道与冻结近地点",
        "同一个 J2 进动，既能让遥感卫星每天固定地方时过境，也能让高椭圆轨道的近地点不再乱转。",
    ))
    els.append(card(24, 76, 344, 330, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(42, 106, "太阳同步轨道", size=11.5, color=GREEN, weight="700"))
    els.append(txt(42, 146, "目标：Ω̇ ≈ +0.9856° / 天", size=10.5, color=INK, weight="700"))
    els.append(txt(42, 180, "这是地球绕太阳的平均角速度：", size=10.5, color=BODY))
    els.append(txt(42, 214, "360° / 365.2422 天。", size=10.5, color=BODY))
    els.append(txt(42, 254, "因为目标是正的 Ω̇，需要 cos i < 0，", size=10.5, color=BODY))
    els.append(txt(42, 288, "所以轨道倾角略大于 90°，属于逆行轨道。", size=10.5, color=GREEN))
    els.append(txt(42, 330, "700 km 高度算得 i ≈ 98.19°。", size=10.5, color=INK, weight="700"))
    els.append(txt(42, 374, "Envisat：800 km、98°、太阳同步。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 330, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(410, 106, "临界倾角轨道", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(410, 146, "目标：ω̇ = 0", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 180, "令 5cos²i − 1 = 0，得到 63.4°。", size=10.5, color=BODY))
    els.append(txt(410, 222, "高椭圆轨道把远地点放在北半球上空，", size=10.5, color=BODY))
    els.append(txt(410, 256, "近地点方向被冻结，长期停留在高纬区。", size=10.5, color=BODY))
    els.append(txt(410, 300, "这就是 Molniya 类轨道常用的巧劲。", size=10.5, color=ORANGE, weight="700"))
    els.append(txt(410, 344, "不是抵抗 J2，而是把 J2 调到零。", size=10.5, color=MUTED))
    els.append(txt(410, 380, "代价：轨道设计高度依赖摄动模型。", size=10.5, color=MUTED))

    els.append(card(24, 430, 712, 68, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 460, "同一个物理，两种用法", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 488, "太阳同步“借力”让节点跟太阳走；临界倾角“消力”让近地点停住。卫星轨道设计，很多时候就是在和扁地球共舞。", size=10.5, color=BODY))
    return figure(518, "太阳同步轨道与临界倾角轨道应用示意图",
        "左侧说明太阳同步轨道让节点进动等于地球绕太阳平均角速度0.9856度每天因此倾角略大于90度700公里约98.19度并举Envisat800公里98度为例右侧说明临界倾角令近地点进动为零63.4度让高椭圆轨道远地点长期停留高纬区即Molniya类轨道底部总结太阳同步是借力临界倾角是消力。",
        els)


# ---------------------------------------------------------------------------
# 7. 数值验算：ISS 节点退行与 SSO 倾角
# ---------------------------------------------------------------------------
def build_numerical() -> str:
    a_iss = A + 420.0
    n_iss = math.sqrt(GM / a_iss**3)
    iss_deg = math.degrees(_nodal_rate(a_iss, 51.6)) * DAY
    a_sso = A + 700.0
    n_sso = math.sqrt(GM / a_sso**3)
    target = 360.0 / 365.2422
    cosi = -(math.radians(target) / DAY) / (1.5 * J2 * n_sso * (A / a_sso) ** 2)
    i_sso = math.degrees(math.acos(cosi))
    a_geo = (GM * (23.9345 * 3600.0 / (2 * math.pi)) ** 2) ** (1 / 3)
    geo_deg = math.degrees(_nodal_rate(a_geo, 0.0)) * DAY

    els = list(header(
        "把公式算穿：ISS 节点退行、GEO 慢漂移、SSO 倾角",
        "同一套 Ω̇ = −(3/2)n J₂ (Rₑ/p)² cos i；换高度与倾角，数字会差两个数量级。",
    ))
    els.append(card(24, 76, 344, 360, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "ISS 类圆轨：420 km、i = 51.6°", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 142, f"a = Rₑ + 420 = {a_iss:.3f} km", size=10.5, color=BODY))
    els.append(txt(42, 174, f"n = √(GM/a³) ≈ {n_iss:.6f} rad/s", size=10.5, color=BODY))
    els.append(txt(42, 206, f"p = a（e = 0），(Rₑ/p)² ≈ {(A/a_iss)**2:.4f}", size=10.5, color=BODY))
    els.append(txt(42, 238, f"cos 51.6° ≈ {math.cos(math.radians(51.6)):.4f}", size=10.5, color=BODY))
    els.append(txt(42, 278, f"Ω̇ ≈ {iss_deg:.2f}° / 天", size=12, color=BLUE, weight="700"))
    els.append(txt(42, 314, "中间量：1.5 n J₂ (Rₑ/p)² ≈ 7.97°/天，", size=10.5, color=MUTED))
    els.append(txt(42, 342, "再乘 cos i 并取负号，得到西退。", size=10.5, color=MUTED))
    els.append(txt(42, 378, f"GEO（a ≈ {a_geo:.0f} km、i = 0°）：", size=10.5, color=BODY))
    els.append(txt(42, 406, f"Ω̇ ≈ {geo_deg:.3f}° / 天 ≈ {geo_deg*365.2422:.1f}° / 年。", size=10.5, color=GREEN, weight="700"))

    els.append(card(392, 76, 344, 360, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "太阳同步：700 km 求 i", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 142, f"目标 Ω̇ = 360°/365.2422 ≈ {target:.4f}°/天", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 174, f"a = {a_sso:.3f} km，n ≈ {n_sso:.6f} rad/s", size=10.5, color=BODY))
    els.append(txt(410, 206, f"(Rₑ/a)² ≈ {(A/a_sso)**2:.4f}", size=10.5, color=BODY))
    els.append(txt(410, 238, "令 Ω̇ 公式 = 目标，解 cos i", size=10.5, color=BODY))
    els.append(txt(410, 270, f"cos i ≈ {cosi:.4f}  →  i ≈ {i_sso:.2f}°", size=11.5, color=GREEN, weight="700"))
    els.append(txt(410, 310, "因为目标 Ω̇ > 0，必须 cos i < 0，", size=10.5, color=BODY))
    els.append(txt(410, 338, "所以是略大于 90° 的逆行轨道。", size=10.5, color=BODY))
    els.append(txt(410, 374, "NASA Orbit Primer：700 km 圆轨", size=10.5, color=MUTED))
    els.append(txt(410, 402, "太阳同步倾角约 98.2°。", size=10.5, color=MUTED))

    els.append(card(24, 456, 712, 70, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 486, "读数提示", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 512, "低轨顺行每天能退好几度；同步高度只剩百分之一度量级。太阳同步不是“追太阳飞”，是把节点进动调到跟太阳年平均角速度一样。", size=10.5, color=BODY))
    return figure(546, "ISS与太阳同步轨道J2节点进动数值验算图",
        "左侧给出ISS类圆轨半长轴均值运动参数与节点退行约负4.95度每天以及地球同步轨道约负0.013度每天右侧从目标进动0.9856度每天反解700公里太阳同步倾角约98.19度底部强调同一公式在不同高度数量级差异巨大。",
        els)


@register(TOPIC, "地球扁率：等位面推导、克莱罗关系、J2 摄动与卫星轨道应用", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("earth-overview", build_overview),
        ("earth-equipotential", build_equipotential),
        ("earth-derivation", build_derivation),
        ("earth-j2field", build_j2field),
        ("earth-precession", build_precession),
        ("earth-applications", build_applications),
        ("earth-numerical", build_numerical),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

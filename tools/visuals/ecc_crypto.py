"""椭圆曲线加密：有限域点集、群运算、标量乘、ECDH、ECDSA 与单向陷门。"""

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
    pill,
    register,
    txt,
    write_svg,
)

TOPIC = "ecc-crypto"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"

P = 17
A = 2
B = 2
G = (3, 1)


def inv(x: int) -> int:
    return pow(x % P, -1, P)


def ecc_add(P1, P2):
    if P1 is None:
        return P2
    if P2 is None:
        return P1
    if P1[0] == P2[0] and (P1[1] + P2[1]) % P == 0:
        return None
    if P1 == P2:
        m = ((3 * P1[0] * P1[0] + A) * inv(2 * P1[1])) % P
    else:
        m = ((P2[1] - P1[1]) * inv(P2[0] - P1[0])) % P
    x3 = (m * m - P1[0] - P2[0]) % P
    y3 = (m * (P1[0] - x3) - P1[1]) % P
    return (x3, y3)


def ecc_mul(k: int, Q=G):
    R = None
    addend = Q
    while k:
        if k & 1:
            R = ecc_add(R, addend)
        addend = ecc_add(addend, addend)
        k >>= 1
    return R


def curve_points():
    return [(x, y) for x in range(P) for y in range(P) if (y * y - x * x * x - A * x - B) % P == 0]


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None, marker=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    mattr = f' marker-end="url(#{marker})"' if marker else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}{mattr}/>'
    )


def _polyline(points, stroke=BLUE, sw=2, dash=None):
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round"{extra}/>'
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


def _verify() -> None:
    pts = curve_points()
    assert len(pts) == 18
    assert all((y * y - x * x * x - A * x - B) % P == 0 for x, y in pts)
    assert ecc_add(G, G) == (13, 7)
    assert ecc_add((3, 1), (5, 1)) == (9, 16)
    assert ecc_mul(13, G) == (9, 1)
    assert ecc_mul(19, G) is None
    assert ecc_mul(40, G) == ecc_mul(40 % 19, G) == (13, 7)
    assert math.isclose(256 / 2, 128)

    def slope(p1, p2):
        if p1 == p2:
            return ((3 * p1[0] * p1[0] + A) * inv(2 * p1[1])) % P
        return ((p2[1] - p1[1]) * inv(p2[0] - p1[0])) % P

    g2 = ecc_add(G, G)
    g4 = ecc_add(g2, g2)
    g8 = ecc_add(g4, g4)
    g12 = ecc_add(g8, g4)
    assert g2 == (13, 7) and slope(G, G) == 6
    assert g4 == (10, 11) and slope(g2, g2) == 6
    assert g8 == (16, 4) and slope(g4, g4) == 6
    assert g12 == (7, 11) and slope(g8, g4) == 13
    assert ecc_add(g12, G) == (9, 1) and slope(g12, G) == 11
    assert (143 - 8 * 17) == 7 and (113 - 6 * 17) == 11


# ---------------------------------------------------------------------------
# 1. 全景：从曲线到密码锁
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "椭圆曲线加密：把一条曲线变成一把公钥锁",
        "真正管用的不是曲线长什么样，而是有限域上的点能构成群，并且标量乘正着算快、反着猜难。",
    ))
    stages = [
        (24, BLUE, BLUE_SOFT, "实数曲线", "几何直觉：连线与翻折"),
        (194, GREEN, GREEN_SOFT, "有限域点集", "把连续曲线离散成有限个点"),
        (364, PURPLE, PURPLE_SOFT, "点构成群", "点加可结合，有零元与逆元"),
        (534, ORANGE, ORANGE_SOFT, "标量乘 kG", "私钥 k，公钥 Q = kG"),
    ]
    for x, fg, bg, title, sub in stages:
        els.extend(_tag(x, 76, 146, 84, title, sub, fg, bg))
    for x in [170, 340, 510]:
        els.append(_line(x, 118, x + 24, 118, stroke=SLATE, sw=1.8, marker="arr-blue"))

    els.append(card(24, 194, 712, 106, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 224, "单向陷门", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 256, "给定 k 和 G，算 Q = kG 很快；给定 G 和 Q，反推 k 在经典计算下不可行。", size=10.5, color=BODY))
    els.append(txt(42, 284, "这就是椭圆曲线离散对数问题（ECDLP）。", size=10.5, color=MUTED))

    apps = [
        (24, BLUE, BLUE_SOFT, "ECDH 密钥交换", "双方各出一把私钥，得到同一会话密钥"),
        (268, GREEN, GREEN_SOFT, "ECDSA 数字签名", "私钥签名，公钥验签，证明身份与完整性"),
        (512, PURPLE, PURPLE_SOFT, "TLS 与证书", "ECDHE 前向安全，ECDSA/EdDSA 做认证"),
    ]
    for x, fg, bg, title, sub in apps:
        els.extend(_box(x, 326, 224, 120, title, [sub, "底层都是 kG 与点加"], fg, bg))
    els.append(txt(24, 476, "和上一篇相连：这里不再追椭圆积分的历史，只看这块“群结构”怎样变成今天的密码锁。", size=10.5, color=INK, weight="700"))
    return figure(500, "椭圆曲线加密从曲线到公钥锁的全景图",
        "流程从实数曲线的连线翻折直觉到有限域点集再到点构成群最后形成标量乘kG并得到公钥Q等于kG中间强调单向陷门给定k和G算Q很快反过来给定G和Q反推k在经典计算下不可行底部列出ECDH密钥交换ECDSA数字签名以及TLS与证书三类应用。",
        els)


# ---------------------------------------------------------------------------
# 2. 有限域点集
# ---------------------------------------------------------------------------
def build_finite_field() -> str:
    els = list(header(
        "有限域上的椭圆曲线：连续曲线被打散成一张点阵",
        "玩具曲线 y² ≡ x³ + 2x + 2 (mod 17)，共有 18 个仿射点，再加无穷远点 O，一共 19 个元素。",
    ))
    x0, y0, cell = 88, 76, 27
    els.append(f'<rect x="{x0-18}" y="{y0-18}" width="{16*cell+44}" height="{16*cell+44}" rx="8" fill="#ffffff" stroke="{BORDER}"/>')
    for i in range(17):
        gx = x0 + i * cell
        gy = y0 + (16 - i) * cell
        els.append(_line(gx, y0 - 8, gx, y0 + 16 * cell + 8, stroke=BORDER, sw=0.7))
        els.append(_line(x0 - 8, gy, x0 + 16 * cell + 8, gy, stroke=BORDER, sw=0.7))
        if i % 4 == 0:
            els.append(txt(gx, y0 + 16 * cell + 22, str(i), size=10.5, color=MUTED, anchor="middle"))
            els.append(txt(x0 - 14, gy + 4, str(i), size=10.5, color=MUTED, anchor="end"))
    els.append(txt(x0 + 16 * cell, y0 + 16 * cell + 40, "x", size=10.5, color=MUTED, anchor="end"))
    els.append(txt(x0 - 30, y0 - 8, "y", size=10.5, color=MUTED))

    for x, y in curve_points():
        cx = x0 + x * cell
        cy = y0 + (16 - y) * cell
        color, r = SLATE, 3.5
        if (x, y) == G:
            color, r = BLUE, 6
        elif (x, y) == (3, 16):
            color, r = RED, 6
        elif (x, y) in [(5, 1), (16, 4), (13, 7)]:
            color, r = GREEN, 5
        els.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{color}"/>')

    els.append(card(570, 76, 166, 214, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(586, 106, "图例与规则", size=11.5, color=BLUE, weight="700"))
    els.append(f'<circle cx="594" cy="136" r="5" fill="{BLUE}"/>')
    els.append(txt(606, 140, "G = (3, 1)", size=10.5, color=BODY))
    els.append(f'<circle cx="594" cy="168" r="5" fill="{RED}"/>')
    els.append(txt(606, 172, "-G = (3, 16)", size=10.5, color=BODY))
    els.append(f'<circle cx="594" cy="200" r="5" fill="{GREEN}"/>')
    els.append(txt(606, 204, "5G / 8G / 13G", size=10.5, color=BODY))
    els.append(txt(586, 240, "每个点都满足", size=10.5, color=MUTED))
    els.append(txt(586, 264, "y² ≡ x³+2x+2", size=10.5, color=INK, weight="700"))
    els.append(txt(586, 284, "mod 17", size=10.5, color=MUTED))

    els.append(card(570, 310, 166, 200, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(586, 340, "为什么是 19 个？", size=11.5, color=INK, weight="700"))
    els.append(txt(586, 372, "18 个仿射点", size=10.5, color=BODY))
    els.append(txt(586, 400, "+ 1 个无穷远点 O", size=10.5, color=BODY))
    els.append(txt(586, 432, "= 19 个群元素", size=10.5, color=GREEN, weight="700"))
    els.append(txt(586, 470, "19 是素数，G 的阶就是 19。", size=10.5, color=MUTED))

    els.append(txt(24, 552, "真实曲线上点以万亿计；这里只把 mod 17 的点画出来，便于看清结构。", size=10.5, color=INK, weight="700"))
    return figure(572, "玩具椭圆曲线在有限域mod17上的点集散点图",
        "散点图展示曲线y平方同余x三次方加2x加2模17的18个仿射点蓝色是基点G等于3逗号1红色是它的逆元3逗号16绿色标出5G逗号8G和13G右侧说明每个点都满足方程并解释加上无穷远点O后共有19个群元素且19是素数。",
        els)


# ---------------------------------------------------------------------------
# 3. 群运算
# ---------------------------------------------------------------------------
def build_group_law() -> str:
    els = list(header(
        "点加法则：连线、找第三点、再翻折",
        "实数曲线上这是几何规则；到了有限域，除号变成模逆元，几何直觉仍指导着公式。",
    ))
    els.append(card(24, 76, 320, 350, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 106, "实数曲线上的直觉（示意）", size=11.5, color=INK, weight="700"))
    xs = [-1.4 + i * 0.025 for i in range(121)]
    upper, lower = [], []
    for x in xs:
        rhs = x * x * x - 3 * x + 5
        if rhs >= 0:
            sx = 52 + (x + 1.4) * 92
            sy = math.sqrt(rhs) * 42
            upper.append((sx, 300 - sy))
            lower.append((sx, 300 + sy))
    els.append(_polyline(upper, stroke=BLUE, sw=2))
    els.append(_polyline(lower, stroke=BLUE, sw=2))
    pxy, qxy = (125.6, 192.2), (254.4, 225.9)
    third, reflected = (192.6, 209.7), (192.6, 390.3)
    els.append(_line(pxy[0], pxy[1], qxy[0], qxy[1], stroke=ORANGE, sw=1.8, dash="6 4"))
    els.append(_line(third[0], third[1], reflected[0], reflected[1], stroke=GREEN, sw=1.4, dash="4 4", marker="arr-green"))
    for cx, cy in [pxy, qxy, third]:
        els.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{ORANGE}"/>')
    els.append(f'<circle cx="{reflected[0]:.1f}" cy="{reflected[1]:.1f}" r="5" fill="{GREEN}"/>')
    els.append(txt(pxy[0], pxy[1] - 14, "P", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(qxy[0], qxy[1] - 14, "Q", size=10.5, color=ORANGE, anchor="middle"))
    els.append(txt(third[0] + 10, third[1] - 6, "第三交点", size=10.5, color=ORANGE))
    els.append(txt(reflected[0] + 10, reflected[1] + 4, "R = P+Q", size=10.5, color=GREEN))
    els.append(txt(42, 340, "连线交曲线于第三点，再关于 x 轴翻折，得到 P+Q。", size=10.5, color=BODY))
    els.append(txt(42, 376, "这条曲线只用于展示规则，不对应右侧玩具曲线。", size=10.5, color=MUTED))

    els.append(card(368, 76, 368, 380))
    els.append(txt(386, 106, "在 mod 17 点阵里真正算一遍", size=11.5, color=INK, weight="700"))
    x0, y0, cell = 398, 140, 17
    for i in range(17):
        els.append(_line(x0 + i * cell, y0 - 6, x0 + i * cell, y0 + 16 * cell + 6, stroke=BORDER, sw=0.6))
        els.append(_line(x0 - 6, y0 + i * cell, x0 + 16 * cell + 6, y0 + i * cell, stroke=BORDER, sw=0.6))
    for x, y in curve_points():
        cx = x0 + x * cell
        cy = y0 + (16 - y) * cell
        els.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.6" fill="{SLATE}"/>')
    px, py = x0 + 3 * cell, y0 + (16 - 1) * cell
    qx, qy = x0 + 5 * cell, y0 + (16 - 1) * cell
    rpx, rpy = x0 + 9 * cell, y0 + (16 - 1) * cell
    rx, ry = x0 + 9 * cell, y0 + (16 - 16) * cell
    els.append(_line(px, py, rpx, rpy, stroke=ORANGE, sw=2))
    els.append(_line(rpx, rpy, rx, ry, stroke=GREEN, sw=1.8, dash="5 4", marker="arr-green"))
    for cx, cy, color in [(px, py, ORANGE), (qx, qy, ORANGE), (rpx, rpy, ORANGE), (rx, ry, GREEN)]:
        els.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{color}"/>')
    els.append(txt(px - 8, py - 8, "P=(3,1)", size=10.5, color=ORANGE, anchor="end"))
    els.append(txt(qx + 8, qy - 8, "Q=(5,1)", size=10.5, color=ORANGE))
    els.append(txt(rpx + 8, rpy + 4, "(9,1)", size=10.5, color=ORANGE))
    els.append(txt(rx + 8, ry + 4, "R=(9,16)", size=10.5, color=GREEN))
    els.append(txt(386, 428, "斜率 m = (1−1)/(5−3) = 0；翻折后 R = (9, 16)。", size=10.5, color=BODY))
    els.append(txt(386, 448, "P + Q = R；除号用模 17 的逆元计算。", size=10.5, color=MUTED))

    els.append(txt(24, 486, "点加满足封闭性与结合律，并配零元 O 与逆元 −P；这正是密码学需要的群。", size=10.5, color=INK, weight="700"))
    return figure(520, "椭圆曲线点加法几何直觉与有限域实例图",
        "左侧是实数曲线上的几何直觉示意连线P和Q交曲线于第三点再关于x轴翻折得到P加Q右侧在mod17点阵中真实计算P等于3逗号1Q等于5逗号1水平线第三交点为9逗号1翻折后R等于9逗号16说明斜率m为0且除号用模逆元计算底部强调点加满足群性质。",
        els)


# ---------------------------------------------------------------------------
# 4. 标量乘与单向陷门
# ---------------------------------------------------------------------------
def build_scalar() -> str:
    els = list(header(
        "标量乘 kG：正向最多几百步，反向却像大海捞针",
        "把 k 写成二进制，用倍点和点加组合；真实 256 位标量只需约 256 次倍点与少量点加。",
    ))
    els.append(card(24, 76, 428, 306, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "玩具例子：k = 13 = 8 + 4 + 1", size=11.5, color=BLUE, weight="700"))
    seq = [(1, G), (2, ecc_mul(2)), (4, ecc_mul(4)), (8, ecc_mul(8)), (13, ecc_mul(13))]
    xs = [52, 146, 240, 334, 428 - 40]
    for (k, pt), x in zip(seq, xs):
        els.extend(_tag(x - 38, 146, 76, 72, f"{k}G", f"({pt[0]}, {pt[1]})", BLUE, "#ffffff"))
    for x in [114, 208, 302]:
        els.append(_line(x, 182, x + 30, 182, stroke=SLATE, sw=1.5, marker="arr-blue"))
    els.append(txt(42, 260, "先一路倍点：G → 2G → 4G → 8G", size=10.5, color=BODY))
    els.append(txt(42, 292, "再按二进制位挑出：13G = 8G + 4G + G", size=10.5, color=BLUE, weight="700"))
    els.append(txt(42, 334, "结果：13G = (9, 1)。", size=10.5, color=MUTED))

    els.append(card(476, 76, 260, 306, fill=ORANGE_SOFT, stroke=ORANGE))
    els.append(txt(494, 106, "真实规模：256 位标量", size=11.5, color=ORANGE, weight="700"))
    els.append(txt(494, 142, "朴素相加：最多 2²⁵⁶ 次", size=10.5, color=BODY))
    els.append(txt(494, 180, "倍点—相加：约 256 次倍点", size=10.5, color=GREEN, weight="700"))
    els.append(txt(494, 218, "反向求解：Pollard rho 约 2¹²⁸ 次", size=10.5, color=BODY))
    els.append(txt(494, 258, "经典算法下没有可行捷径；", size=10.5, color=MUTED))
    els.append(txt(494, 286, "不是绝对不可逆，而是成本不可承受。", size=10.5, color=MUTED))
    els.append(txt(494, 330, "量子计算机另说：Shor 算法可破。", size=10.5, color=RED))

    els.append(card(24, 406, 712, 72, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 436, "单向陷门", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 466, "正着把整数 k 变成点 kG 很容易；反着从点 kG 猜回整数 k 很难。公钥密码就建在这个落差上。", size=10.5, color=BODY))
    return figure(500, "椭圆曲线标量乘与离散对数单向陷门图",
        "左侧用玩具曲线展示k等于13的二进制分解先一路倍点得到G2G4G8G再挑出8G加4G加G得到13G等于9逗号1右侧对比真实256位标量的朴素相加与倍点相加成本并说明反向Pollard rho约2的128次方经典不可行底部强调公钥密码建立在标量乘正向容易反向困难的落差上。",
        els)


# ---------------------------------------------------------------------------
# 5. ECDH
# ---------------------------------------------------------------------------
def build_ecdh() -> str:
    els = list(header(
        "ECDH：公开信道上交换公钥，私下得到同一个秘密",
        "双方各自选一个私钥，把公钥发给对方；标量乘的可交换性让两边算出同一个点。",
    ))
    els.extend(_tag(24, 82, 194, 96, "Alice", "私钥 a = 5（玩具）", BLUE, BLUE_SOFT))
    els.append(txt(121, 208, "公钥 A = 5G = (5, 1)", size=10.5, color=BLUE, anchor="middle", weight="700"))
    els.extend(_tag(542, 82, 194, 96, "Bob", "私钥 b = 8（玩具）", ORANGE, ORANGE_SOFT))
    els.append(txt(639, 208, "公钥 B = 8G = (16, 4)", size=10.5, color=ORANGE, anchor="middle", weight="700"))

    els.append(_line(218, 130, 542, 130, stroke=BLUE, sw=1.8, marker="arr-blue"))
    els.append(txt(380, 120, "公开发送 A", size=10.5, color=BLUE, anchor="middle"))
    els.append(_line(542, 162, 218, 162, stroke=ORANGE, sw=1.8, marker="arr-orange"))
    els.append(txt(380, 184, "公开发送 B", size=10.5, color=ORANGE, anchor="middle"))

    els.append(card(218, 236, 324, 126, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(380, 266, "双方各自算共享点", size=11.5, color=GREEN, anchor="middle", weight="700"))
    els.append(txt(380, 300, "Alice: aB = 5 × (8G) = 40G", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(380, 330, "Bob:  bA = 8 × (5G) = 40G", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(380, 354, "40 mod 19 = 2，所以 S = 2G = (13, 7)", size=10.5, color=GREEN, anchor="middle", weight="700"))

    els.append(card(24, 388, 712, 76, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 418, "窃听者看到什么？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 450, "只看到 G、A、B；要得到 S，必须知道 a 或 b，也就是解 ECDLP。真实协议还会把共享点送进 KDF，并结合双方公钥与身份信息。", size=10.5, color=BODY))

    els.append(txt(24, 494, "玩具曲线只有 19 个元素，绝不能用于真实安全；这里只演示“为什么两边算得一样”。", size=10.5, color=RED, weight="700"))
    return figure(514, "ECDH椭圆曲线密钥交换流程示意图",
        "Alice私钥a等于5公钥A等于5G发给BobBob私钥b等于8公钥B等于8G发给Alice双方分别用aB和bA算出同一个共享点40G玩具曲线阶19所以等于2G横坐标13纵坐标7底部说明窃听者只看到G和双方公钥要得到共享点需解椭圆曲线离散对数并强调玩具曲线不可用于真实安全。",
        els)


# ---------------------------------------------------------------------------
# 6. ECDSA
# ---------------------------------------------------------------------------
def build_ecdsa() -> str:
    els = list(header(
        "ECDSA：私钥签名，公钥验签",
        "签名把“消息摘要”和“私钥”绑成一个二元组；验证只用公钥就能检查它是否对得上。",
    ))
    els.append(card(24, 76, 344, 318, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "签名：用私钥 d", size=11.5, color=BLUE, weight="700"))
    lines1 = [
        "① 算消息摘要 z = H(M)",
        "② 选一次性随机整数 k",
        "③ kG = (x₁, y₁)",
        "④ r = x₁ mod n",
        "⑤ s = k⁻¹(z + r·d) mod n",
        "⑥ 输出签名 (r, s)",
    ]
    for i, line in enumerate(lines1):
        els.append(txt(42, 144 + i * 38, line, size=10.5, color=BODY))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "验签：用公钥 Q = dG", size=11.5, color=GREEN, weight="700"))
    lines2 = [
        "① 检查 r、s 是否在 [1, n−1]",
        "② 算消息摘要 z = H(M)",
        "③ w = s⁻¹ mod n",
        "④ u₁ = z·w，u₂ = r·w",
        "⑤ X = u₁G + u₂Q",
        "⑥ v = x(X) mod n，若 v = r 则通过",
    ]
    for i, line in enumerate(lines2):
        els.append(txt(410, 144 + i * 38, line, size=10.5, color=BODY))

    els.append(card(24, 418, 712, 88, fill=RED_SOFT, stroke=RED))
    els.append(txt(42, 448, "最容易翻车的地方：随机数 k", size=11.5, color=RED, weight="700"))
    els.append(txt(42, 480, "同一私钥两次复用 k，攻击者可由两条签名直接解出私钥；实现必须使用密码学安全随机或确定性 k，并做常量时间执行。", size=10.5, color=BODY))
    els.append(txt(42, 500, "Ed25519 走另一条路线：扭曲 Edwards 曲线 + 确定性 nonce，签名更快也更不易误用。", size=10.5, color=MUTED))
    return figure(528, "ECDSA数字签名与验签流程及随机数风险图",
        "左侧六步是签名先算消息摘要z选一次性随机数k计算kG取横坐标得到r再用k的模逆元与私钥d算出s输出签名r逗号s右侧六步是验签检查范围算z和w再算u1和u2与点X等于u1G加u2Q最后比较横坐标是否等于r底部红色警告同一私钥复用k会泄露私钥并说明Ed25519采用确定性nonce降低误用风险。",
        els)


# ---------------------------------------------------------------------------
# 7. ECDSA nonce 复用风险（高层次）
# ---------------------------------------------------------------------------
def build_nonce_reuse() -> str:
    els = list(header(
        "ECDSA 复用同一个 k：两条签名就能解出私钥",
        "这不是“算力够就能撞出来”，而是两条线性方程减一下，k 和 d 都会掉出来。",
    ))
    els.append(card(24, 76, 344, 250, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "同一私钥 d，同一个 k", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 142, "签名 1：s₁ = k⁻¹(z₁ + r·d)", size=10.5, color=BODY))
    els.append(txt(42, 176, "签名 2：s₂ = k⁻¹(z₂ + r·d)", size=10.5, color=BODY))
    els.append(txt(42, 214, "因为 k 相同，r 也相同。", size=10.5, color=INK, weight="700"))
    els.append(txt(42, 248, "两式相减消去 d：", size=10.5, color=BODY))
    els.append(txt(42, 282, "k = (z₁ − z₂)·(s₁ − s₂)⁻¹", size=11, color=BLUE, weight="700"))

    els.append(card(392, 76, 344, 250, fill=RED_SOFT, stroke=RED))
    els.append(txt(410, 106, "再代回求私钥", size=11.5, color=RED, weight="700"))
    els.append(txt(410, 142, "已知 k、r、s₁、z₁ 后：", size=10.5, color=BODY))
    els.append(txt(410, 176, "d = (s₁·k − z₁)·r⁻¹  (mod n)", size=11, color=RED, weight="700"))
    els.append(txt(410, 220, "历史教训（已公开案例）：", size=10.5, color=INK, weight="700"))
    els.append(txt(410, 254, "· 2010 PS3：常量 k 签固件", size=10.5, color=BODY))
    els.append(txt(410, 286, "· 区块链钱包：弱随机撞出同 k", size=10.5, color=BODY))

    els.append(card(24, 348, 712, 110, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(42, 378, "工程上怎么防", size=11.5, color=GREEN, weight="700"))
    els.append(txt(42, 410, "用密码学安全随机源，保证每个签名的 k 唯一且不可预测；或按 RFC 6979 从私钥与消息确定性派生 k，避免“随机源坏了就复用”。", size=10.5, color=BODY))
    els.append(txt(42, 438, "Ed25519 把确定性 nonce 写进方案本身，误用面更小。", size=10.5, color=MUTED))

    els.append(txt(24, 490, "一句话：k 不是配角。它和私钥同等机密；复用一次，私钥就暴露。", size=10.5, color=INK, weight="700"))
    return figure(514, "ECDSA复用随机数k泄露私钥的代数风险图",
        "左侧给出两次签名共用同一个k时的两个方程并说明相减消去私钥后可解出k右侧给出代回求私钥d的公式并列出PS3常量k与区块链弱随机等已公开历史教训底部说明用安全随机或RFC6979确定性派生以及Ed25519降低误用风险。",
        els)


@register(TOPIC, "椭圆曲线加密：有限域点集、群运算、标量乘、ECDH、ECDSA 与单向陷门", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("ecc-overview", build_overview),
        ("ecc-finite-field", build_finite_field),
        ("ecc-group-law", build_group_law),
        ("ecc-scalar", build_scalar),
        ("ecc-ecdh", build_ecdh),
        ("ecc-ecdsa", build_ecdsa),
        ("ecc-nonce-reuse", build_nonce_reuse),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

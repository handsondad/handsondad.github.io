"""Geometry, Projective Geometry, Calculus & Fourier Analysis visual builders."""

import math
from pathlib import Path
from fractions import Fraction
import cmath
from html import escape
import xml.etree.ElementTree as ET

from .core import (
    BG,
    BLUE,
    BLUE_LINE,
    BLUE_SOFT,
    BODY,
    BORDER,
    CARD_BG,
    DISP_SCALE,
    GREEN,
    GREEN_SOFT,
    HAIRLINE,
    IMAGES_ROOT,
    INK,
    K_BLUE,
    K_GOLD,
    K_INK,
    K_MUTED,
    K_ORANGE,
    K_RED,
    LABEL_SIZE,
    MUTED,
    NOTE_SIZE,
    ORANGE,
    ORANGE_SOFT,
    PANEL_TITLE,
    PURPLE,
    PURPLE_SOFT,
    REPO_ROOT,
    SLATE,
    SLATE_SOFT,
    SUB_SIZE,
    TITLE_SIZE,
    WIDTH,
    b_document,
    card,
    figure,
    header,
    k_dot,
    k_line,
    k_panel,
    k_path,
    k_save,
    k_text,
    pill,
    register,
    step_badge,
    txt,
    write_svg,
)


@register("compass-geometry", "尺规作图：基本作图、正五边形与三角形圆心", "geometry_analysis")
def build_compass_geometry():
    INK, BLUE, RED, GOLD = K_INK, K_BLUE, K_RED, K_GOLD

    dot, line, panel, path, text = k_dot, k_line, k_panel, k_path, k_text

    save = k_save

    OUT = REPO_ROOT / "assets" / "images" / "compass-geometry"

    GRAY = "#9cabba"

    def point(center, radius, angle):
        return center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle)

    def distance(a, b):
        return math.dist(a, b)

    def frame(title, captions, drawing, notes):
        body = text(36, 50, title, 29)
        body += text(36, 91, "虚线：辅助圆弧或辅助线　实线：本步重点", 22)
        for step, caption in enumerate(captions):
            top = 120 + step * 520
            body += panel(top, 495)
            body += text(48, top + 42, f"{step + 1}  {caption}", 24)
            body += drawing(step, top)
        bottom = 120 + len(captions) * 520
        for i, note in enumerate(notes):
            body += text(36, bottom + 22 + i * 37, note, 22)
        return bottom + len(notes) * 37 + 35, body

    def transform(top, scale=145, cx=360, cy=275):
        return lambda p: (cx + p[0] * scale, top + cy - p[1] * scale)

    def segment(project, a, b, color=INK, dash=False):
        return line(*project(a), *project(b), color, dash)

    def arc(project, center, radius, start=0, end=2 * math.pi, color=GRAY, dash=True):
        return path([
            project(point(center, radius, start + (end - start) * i / 180))
            for i in range(181)
        ], color, 2 if dash else 3, dash)

    def label(project, p, name, dx=12, dy=-10, color=INK):
        x, y = project(p)
        return dot(x, y, 5, color) + text(x + dx, y + dy, name, 23, color)

    def write(name, title, captions, drawing, notes):
        height, body = frame(title, captions, drawing, notes)
        save(name, height, title, "；".join(captions + notes), body, output_directory=OUT)

    def equilateral():
        a, b = (-.6, 0), (.6, 0)
        c = (0, .6 * math.sqrt(3))

        def draw(step, top):
            p = transform(top)
            body = segment(p, a, b, BLUE)
            body += arc(p, a, 1.2, color=BLUE)
            if step >= 1:
                body += arc(p, b, 1.2, color=GOLD)
                body += label(p, c, "C", color=RED)
            if step == 2:
                body += segment(p, a, c, RED) + segment(p, b, c, RED)
            return body + label(p, a, "A", -30, 24) + label(p, b, "B", 12, 24)

        write("equilateral-steps.svg", "① 两个圆，生出一个等边三角形",
              ["圆心 A，开口 AB，画第一个圆", "圆心 B，同样开口，取上方交点 C", "连接 AC、BC，保留底边 AB"],
              draw, ["C 在两圆上：AC = AB，BC = AB。", "所以三边相等；下方交点也能给出另一个解。"])

    def perpendicular():
        a, b = (-.6, 0), (.6, 0)
        c, d = (0, math.sqrt(1 - .6**2)), (0, -math.sqrt(1 - .6**2))

        def draw(step, top):
            p = transform(top)
            body = segment(p, a, b, BLUE)
            if step >= 1:
                body += arc(p, a, 1, color=BLUE) + arc(p, b, 1, color=GOLD)
                body += label(p, c, "C", color=RED) + label(p, d, "D", 12, 24, RED)
            if step == 2:
                body += segment(p, (0, -1.15), (0, 1.15), RED)
                body += label(p, (0, 0), "M", 12, 26, RED)
                body += path([p((0, .1)), p((.1, .1)), p((.1, 0))], RED)
            body += label(p, a, "A", -30, 23) + label(p, b, "B", 12, 23)
            body += text(48, top + 465, ["先有线段 AB；还不知道中点在哪里。",
                                       "两圆同半径，且半径大于 AB 的一半。",
                                       "CD 同时完成两个任务：垂直、平分。"][step], 22)
            return body

        write("perpendicular-bisector.svg", "② 不量长度，也能找到正中间",
              ["给定线段 AB", "分别以 A、B 为圆心，等半径交于 C、D", "连接 C、D，与 AB 相交于 M"],
              draw, ["CA = CB，DA = DB：C、D 都到两端等距。", "CD 是垂直平分线，AM = MB，夹角为直角。"])

    def angle_bisector():
        o = (0, 0)
        a, b = point(o, 1, math.radians(15)), point(o, 1, math.radians(95))
        c = point(o, 2 * math.cos(math.radians(40)), math.radians(55))

        def draw(step, top):
            p = transform(top, 145, 225, 357)
            body = segment(p, o, point(o, 1.8, math.radians(15)), INK)
            body += segment(p, o, point(o, 1.8, math.radians(95)), INK)
            body += arc(p, o, 1, 0, math.radians(115), BLUE)
            body += label(p, o, "O", -28, 22)
            body += label(p, a, "A", 12, 24) + label(p, b, "B", -32, -8)
            if step >= 1:
                body += arc(p, a, 1, math.radians(45), math.radians(130), BLUE)
                body += arc(p, b, 1, math.radians(-45), math.radians(35), GOLD)
                body += label(p, c, "C", color=RED)
            if step == 2:
                body += segment(p, o, c, RED)
                body += segment(p, a, c, GRAY, True) + segment(p, b, c, GRAY, True)
                body += text(440, top + 377, "两侧都是 40°", 23, RED)
            return body

        write("angle-bisector.svg", "③ 让一个角，沿正中间打开",
              ["圆心 O 的圆弧，截两边于 A、B", "圆心 A、B，同样开口，取内部交点 C", "连接 OC，得到角平分线"],
              draw, ["OA = OB，AC = BC，OC 是共同边。", "两三角形全等，两个小角相等。", "示例原角为 80°；不需要拿量角器测它。"])

    def polygons():
        o = (0, 0)
        hexagon = [point(o, 1, math.pi / 2 - i * math.pi / 3) for i in range(6)]
        square = [point(o, 1, math.pi / 2 - i * math.pi / 2) for i in range(4)]

        def draw(step, top):
            p = transform(top, 140)
            body = arc(p, o, 1)
            body += label(p, o, "O", 10, 25)
            if step == 0:
                body += segment(p, (-1.2, 0), (1.2, 0), BLUE)
                body += segment(p, (0, -1.2), (0, 1.2), BLUE)
                body += path([p(v) for v in square + square[:1]], RED, 4)
                for i, v in enumerate(square):
                    body += label(p, v, chr(65 + i), 12, -10)
                body += text(48, top + 465, "两条垂直直径 → 四个等长弦 → 正方形", 22)
            else:
                for i, v in enumerate(hexagon):
                    body += label(p, v, str(i + 1), 12, -10)
                if step == 1:
                    body += arc(p, hexagon[0], 1, math.radians(-165), math.radians(-15), GOLD)
                    body += segment(p, o, hexagon[0], BLUE)
                    body += segment(p, hexagon[0], hexagon[1], RED)
                    body += path([p(v) for v in hexagon + hexagon[:1]], RED, 4)
                    body += text(48, top + 465, "每步取新的圆上交点；六条边都等于半径。", 22)
                else:
                    for v in hexagon:
                        start = math.atan2(-v[1], -v[0]) - math.pi / 3
                        body += arc(p, v, 1, start, start + 2 * math.pi / 3, BLUE, False)
                    body += text(48, top + 465, "圆心是六个顶点；每瓣由两段圆弧围成。", 22)
            return body

        write("square-hexagon-flower.svg", "④ 一个圆，变出方形、六边形与花瓣",
              ["作垂直直径，连接相邻端点", "圆规开口取半径，沿圆周连续取六点", "用六个顶点作圆心，画圆内的弧"],
              draw, ["六边形的秘诀：圆心与相邻顶点构成等边三角形。", "花瓣是相交圆弧的纹样，不是植物结构的模型。"])

    def pentagon():
        o, a, t, m = (0, 0), (1, 0), (0, 1), (.5, 0)
        q = (.5 - math.sqrt(5) / 2, 0)
        vertices = [point(o, 1, math.pi / 2 - i * 2 * math.pi / 5) for i in range(5)]
        side = distance(t, q)

        def draw(step, top):
            p = transform(top, 135)
            body = arc(p, o, 1)
            if step < 3:
                body += segment(p, (-1.25, 0), (1.25, 0), GRAY, True)
                body += segment(p, o, t, BLUE)
            labels = [(o, "O", 10, 24), (a, "A", 12, 24), (t, "T", 12, -10)] if step < 3 else [(t, "1", 12, -10)]
            for v, name, dx, dy in labels:
                body += label(p, v, name, dx, dy)
            if step < 2:
                body += label(p, m, "M", 6, 24)
                body += segment(p, m, t, GOLD)
            if step in [1, 2]:
                body += arc(p, m, distance(m, t), math.atan2(1, -.5), math.pi, GOLD)
                body += label(p, q, "Q", -26, 24, RED)
                body += segment(p, t, q, RED)
            if step == 2:
                body += arc(p, t, side, math.radians(-115), math.radians(-35), GOLD)
                body += path([p(v) for v in vertices + vertices[:1]], RED, 4)
                for i, v in enumerate(vertices[1:], 2):
                    body += label(p, v, str(i), 12, -10)
            if step == 3:
                body += path([p(v) for v in vertices + vertices[:1]], GRAY, 2, True)
                body += path([p(vertices[i]) for i in [0, 2, 4, 1, 3, 0]], RED, 4)
                for i, v in enumerate(vertices[1:], 2):
                    body += label(p, v, str(i), 12, -10)
            body += text(48, top + 465, ["先作垂直半径 OT、OA，再平分 OA。",
                                       "Q 在 O 左侧；TQ 不是半径，是下一步的边长。",
                                       "开口取 TQ，从 T 起逐次取新的圆上交点。",
                                       "连接顺序：1 → 3 → 5 → 2 → 4 → 1。"][step], 22)
            return body

        write("pentagon-steps.svg", "⑤ 五边形：关键是先找到那条弦",
              ["已知圆心 O，取顶点 T，作 OA 的中点 M", "圆心 M、开口 MT，圆弧交左侧直径于 Q", "开口改为 TQ，沿原圆周截出五个顶点",
               "每次跳过一个顶点，连接成规则五角星"],
              draw, ["这是便于操作的现代构造，不逐字照搬《原本》IV.11。", "TQ² = (5 − √5)/2 × 半径²，对应正五边形的边。"])

    def square_root():
        a, c, b = (-1, 0), (-.5, 0), (1, 0)
        d = (-.5, math.sqrt(.75))

        def draw(step, top):
            p = transform(top, 175)
            body = segment(p, a, b, BLUE)
            for v, name, dx in [(a, "A", -25), (c, "C", -12), (b, "B", 12)]:
                body += label(p, v, name, dx, 26)
            body += text(228, top + 350, "a = 1", 23, BLUE)
            body += text(403, top + 350, "b = 3", 23, BLUE)
            if step >= 1:
                body += arc(p, (0, 0), 1, 0, math.pi, BLUE)
                body += segment(p, c, (-.5, 1.1), RED)
                body += label(p, d, "D", color=RED)
                body += path([p((-.5, .1)), p((-.4, .1)), p((-.4, 0))], RED)
            if step == 2:
                body += segment(p, a, d, GRAY, True) + segment(p, b, d, GRAY, True)
                body += text(434, top + 189, "CD = √3", 26, RED)
                body += text(48, top + 450, "CD² = AC × CB = 1 × 3；取 CD 为正方形边。", 22)
            return body

        write("geometric-mean.svg", "⑦ 用一个半圆，把长方形变成等面积方形",
              ["把 a、b 首尾接成 AB，接点记为 C", "以 AB 为直径作半圆，在 C 作垂线交于 D", "CD² = a × b，CD 就是所求方形的边长"],
              draw, ["示例 a = 1、b = 3，所以 CD = √3。", "几何按统一比例绘制；单位可以任意指定。", "长方形能这样化方，不代表圆也能精确化方。"])

    def thirds():
        a, b = (-1.3, -.7), (1.3, -.7)
        u = [(-1.3 + .45 * i, -.7 + .55 * i) for i in range(1, 4)]
        divisions = [(-1.3 + 2.6 * i / 3, -.7) for i in [1, 2]]

        def draw(step, top):
            p = transform(top, 150, 360, 285)
            body = segment(p, a, b, BLUE) + segment(p, a, u[-1], INK)
            body += label(p, a, "A", -28, 26) + label(p, b, "B", 12, 26)
            for i, v in enumerate(u, 1):
                body += label(p, v, f"P{i}", -35, -8)
            if step >= 1:
                body += segment(p, u[-1], b, GOLD)
            if step == 2:
                for v, endpoint in zip(u[:2], divisions):
                    body += segment(p, v, endpoint, RED)
                    body += label(p, endpoint, "X" if v == u[0] else "Y", -7, 27, RED)
            body += text(48, top + 448, ["AP1 = P1P2 = P2P3，用圆规保持开口逐次截取。",
                                       "P3B 是两条平行线的方向参照。",
                                       "过 P1、P2 作平行线，可用连续两次作垂线。"][step], 22)
            return body

        write("segment-thirds.svg", "⑧ 三等分一条线：不用读尺上的数字",
              ["从 A 作一条斜射线，连续截取三段等长", "连接第三个点 P3 与端点 B", "过 P1、P2 作 P3B 的平行线，截 AB"],
              draw, ["相似三角形给出 AX : AB = 1 : 3。", "同样可以分成 5 份、7 份；这不是任意角的三等分。"])

    def triangle_centers():
        a, b, c = (-1, -.6), (1, -.6), (-.35, 1.15)
        ab, bc, ca = distance(a, b), distance(b, c), distance(c, a)
        perimeter = ab + bc + ca
        inc = tuple((bc * a[i] + ca * b[i] + ab * c[i]) / perimeter for i in [0, 1])
        rin = inc[1] + .6
        circum = (0, (c[0]**2 + c[1]**2 - 1.36) / (2 * (c[1] + .6)))
        rout = distance(circum, a)

        def draw(step, top):
            p = transform(top, 135)
            body = path([p(v) for v in [a, b, c, a]], INK, 3)
            for v, name, dx, dy in [(a, "A", -25, 25), (b, "B", 12, 25), (c, "C", 10, -10)]:
                body += label(p, v, name, dx, dy)
            if step == 0:
                body += segment(p, (-1.3, -.6), (1.3, -.6), BLUE)
                body += segment(p, (0, -1), (0, 1.5), BLUE, True)
                midpoint = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
                direction = (-(c[1] - a[1]), c[0] - a[0])
                endpoints = [tuple(midpoint[i] + t * direction[i] for i in [0, 1]) for t in [-.6, .6]]
                body += segment(p, *endpoints, GOLD, True)
                body += arc(p, circum, rout, color=RED, dash=False)
                body += label(p, circum, "O", 12, 24, RED)
                body += text(48, top + 457, "先取两边的垂直平分线；O 到三顶点等距。", 22)
            else:
                for v in [a, b]:
                    delta = (inc[0] - v[0], inc[1] - v[1])
                    endpoint = (v[0] + 1.7 * delta[0], v[1] + 1.7 * delta[1])
                    body += segment(p, v, endpoint, BLUE, True)
                body += arc(p, inc, rin, color=RED, dash=False)
                body += label(p, inc, "I", 12, -10, RED)
                foot = (inc[0], -.6)
                body += segment(p, inc, foot, GOLD)
                body += text(48, top + 457, "圆规开口取 I 到一边的垂距，不是到顶点的距离。", 22)
            return body

        write("triangle-circles.svg", "⑥ 给三角形配两种完全不同的圆",
              ["垂直平分线相交 → 外接圆", "角平分线相交 → 内切圆"],
              draw, ["外接圆穿过顶点；内切圆与三条边相切。", "两种圆心通常不重合；等边三角形是特殊情况。"])
        return a, b, c, inc, rin, circum, rout

    def validate():
        a, b, c = (-.6, 0), (.6, 0), (0, .6 * math.sqrt(3))
        assert all(math.isclose(distance(x, y), 1.2, abs_tol=1e-12) for x, y in [(a, b), (b, c), (c, a)])
        for p in [(0, .8), (0, -.8)]:
            assert math.isclose(distance(p, a), distance(p, b), abs_tol=1e-12)
            assert math.isclose(distance(p, a), 1, abs_tol=1e-12)
        o = (0, 0)
        aa, bb = point(o, 1, math.radians(15)), point(o, 1, math.radians(95))
        cc = point(o, 2 * math.cos(math.radians(40)), math.radians(55))
        assert math.isclose(distance(aa, cc), 1, abs_tol=1e-12)
        assert math.isclose(distance(bb, cc), 1, abs_tol=1e-12)
        for count in [4, 5, 6]:
            vertices = [point(o, 1, math.pi / 2 - 2 * math.pi * i / count) for i in range(count)]
            expected = 2 * math.sin(math.pi / count)
            for i in range(count):
                assert math.isclose(distance(vertices[i], vertices[(i + 1) % count]), expected, abs_tol=1e-12)
            if count == 6:
                assert math.isclose(expected, 1, abs_tol=1e-12)
            if count == 5:
                assert math.isclose(distance(vertices[0], vertices[2]) / expected, (1 + math.sqrt(5)) / 2, abs_tol=1e-12)
        q = (.5 - math.sqrt(5) / 2, 0)
        side = distance((0, 1), q)
        assert math.isclose(side, 2 * math.sin(math.pi / 5), abs_tol=1e-12)
        assert math.isclose(side**2, (5 - math.sqrt(5)) / 2, abs_tol=1e-12)
        assert math.isclose(distance(q, (.5, 0)), distance((0, 1), (.5, 0)), abs_tol=1e-12)
        a, c, b, d = (-1, 0), (-.5, 0), (1, 0), (-.5, math.sqrt(.75))
        assert math.isclose(distance(c, d)**2, distance(a, c) * distance(c, b), abs_tol=1e-12)
        assert math.isclose(distance((0, 0), d), 1, abs_tol=1e-12)
        assert math.isclose((d[0] - a[0]) * (d[0] - b[0]) + d[1]**2, 0, abs_tol=1e-12)
        a, b = (-1.3, -.7), (1.3, -.7)
        for i in [1, 2]:
            start = (-1.3 + .45 * i, -.7 + .55 * i)
            end = (-1.3 + 2.6 * i / 3, -.7)
            last = (-1.3 + .45 * 3, -.7 + .55 * 3)
            u, v = (end[0] - start[0], end[1] - start[1]), (b[0] - last[0], b[1] - last[1])
            assert abs(u[0] * v[1] - u[1] * v[0]) < 1e-12
            assert math.isclose(distance(a, end) / distance(a, b), i / 3, abs_tol=1e-12)

    OUT.mkdir(parents=True, exist_ok=True)
    validate()
    for drawing in [equilateral, perpendicular, angle_bisector, polygons, pentagon, square_root, thirds]:
        drawing()
    a, b, c, inc, rin, circum, rout = triangle_centers()
    for p in [a, b, c]:
        assert math.isclose(distance(p, circum), rout, abs_tol=1e-12)
    for p, q in [(a, b), (b, c), (c, a)]:
        cross = abs((q[0] - p[0]) * (inc[1] - p[1]) - (q[1] - p[1]) * (inc[0] - p[0]))
        assert math.isclose(cross / distance(p, q), rin, abs_tol=1e-12)
    print("Generated eight SVGs; equal lengths, angles, polygon closure, parallelism, roots and tangencies verified.")


@register("monge", "蒙日画法几何：三视图对齐、实长与剖视", "geometry_analysis")
def build_monge():
    INK, BLUE, RED, GOLD = K_INK, K_BLUE, K_RED, K_GOLD

    dot, line, panel, path, text = k_dot, k_line, k_panel, k_path, k_text

    save = k_save

    OUT = REPO_ROOT / "assets" / "images" / "monge"

    GRAY = "#8b9cab"

    def heading(number, title):
        return text(36, 49, f"{number} {title}", 29)

    def rows(x, y, values, size=23, step=39, color=INK):
        return "".join(text(x, y + i * step, value, size, color) for i, value in enumerate(values))

    def write(name, height, title, description, body):
        save(name, height, title, description, body, output_directory=OUT)

    def rect(x, y, width, height, fill="none", stroke=INK, weight=3):
        return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}"/>'

    def polygon(points, fill="#e1edf4", stroke=INK):
        return f'<polygon points="{" ".join(f"{x:.4f},{y:.4f}" for x,y in points)}" fill="{fill}" stroke="{stroke}" stroke-width="2.5" stroke-linejoin="round"/>'

    def profile(depth=20):
        assert 10 <= depth <= 30
        return [(0, 0), (40, 0), (40, 36), (40-depth, 36), (40-depth, 12), (0, 12)]

    def vertices(depth=20):
        return [(x, y, z) for x in (0, 60) for y, z in profile(depth)]

    def camera(yaw=-55, elevation=30):
        a, e = math.radians(yaw), math.radians(elevation)
        return ((-math.sin(a), math.cos(a), 0),
                (-math.cos(a)*math.sin(e), -math.sin(a)*math.sin(e), math.cos(e)),
                (math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)))

    def dot3(a, b):
        return sum(x*y for x, y in zip(a, b))

    def project(point, yaw=-55, elevation=30):
        right, up, _ = camera(yaw, elevation)
        p = tuple(v-c for v, c in zip(point, (30, 20, 18)))
        return dot3(p, right), -dot3(p, up)

    def scene(depth=20, cx=360, cy=280, scale=5):
        points = vertices(depth)
        _, _, normal = camera()
        faces = [([0, 1, 2, 3, 4, 5], (-1, 0, 0), "#d8e6ef"),
                 ([6, 7, 8, 9, 10, 11], (1, 0, 0), "#b7cfdf")]
        yz = profile(depth)
        for i, (y, z) in enumerate(yz):
            j = (i+1) % 6
            yn, zn = yz[j]
            faces.append(([i, i+6, j+6, j], (0, zn-z, y-yn),
                          "#e4eff5" if zn == z else "#c9dde9"))
        visible = [f for f in faces if dot3(f[1], normal) > 1e-8]
        visible.sort(key=lambda f: sum(dot3(points[i], normal) for i in f[0])/len(f[0]))
        body = ""
        for ids, _, fill in visible:
            body += polygon([(cx+scale*project(points[i])[0], cy+scale*project(points[i])[1]) for i in ids], fill)
        return body

    def front(ox, oy, scale=4, color=INK):
        return rect(ox, oy-36*scale, 60*scale, 36*scale, stroke=color) + line(ox, oy-12*scale, ox+60*scale, oy-12*scale, color)

    def top(ox, oy, scale=4, depth=20):
        return rect(ox, oy, 60*scale, 40*scale) + line(ox, oy+depth*scale, ox+60*scale, oy+depth*scale)

    def left(ox, oy, scale=4, depth=20):
        return polygon([(ox+(40-y)*scale, oy-z*scale) for y, z in profile(depth)], "none")

    def dim_horizontal(x1, x2, y, label, extension_y):
        mid = (x1+x2)/2
        body = line(x1, extension_y, x1, y+7, GRAY) + line(x2, extension_y, x2, y+7, GRAY)
        body += line(x1, y, x2, y, BLUE)
        body += path([(x1+8, y-4), (x1, y), (x1+8, y+4)], BLUE, 2)
        body += path([(x2-8, y-4), (x2, y), (x2-8, y+4)], BLUE, 2)
        body += rect(mid-23, y-14, 46, 28, "#f3f7fa", "none", 0) + text(mid, y+8, label, 23, BLUE, "middle")
        return body

    def dim_vertical(x, y1, y2, label, extension_x):
        body = line(extension_x, y1, x+7, y1, GRAY) + line(extension_x, y2, x+7, y2, GRAY)
        body += line(x, y1, x, y2, BLUE)
        body += path([(x-4, y1+8), (x, y1), (x+4, y1+8)], BLUE, 2)
        body += path([(x-4, y2-8), (x, y2), (x+4, y2-8)], BLUE, 2)
        body += text(x-10, (y1+y2)/2+8, label, 23, BLUE, "end")
        return body

    def history():
        body = heading("①", "蒙日把空间问题变成可教的办法")
        for i, (year, title, detail) in enumerate([
            ("蒙日以前", "工匠、建筑与工程传统", "投影和空间作图已有长期积累。"),
            ("1765 起", "梅济耶尔工程学校", "蒙日从绘图工作走向空间几何方法。"),
            ("1794—1795", "工程教育与师范讲课", "把画法几何组织成可系统传授的课程。"),
            ("1799", "《画法几何》出版", "根据师范学校讲课内容整理。"),
            ("此后", "工程制图与数字模型", "投影之外，再加入尺寸、公差与制造信息。"),
        ]):
            y = 84+i*126
            body += panel(y, 110) + text(48, y+35, year, 23, BLUE)
            body += text(249, y+35, title, 24) + text(48, y+83, detail, 23)
        body += rows(36, 771, ["不是“蒙日一个人发明了所有机械制图规则”。", "他的重要贡献，是把表示与空间求解连成系统。"], 23)
        write("history.svg", 860, "蒙日与画法几何的历史路标", "从早期工程传统、1765年绘图工作，到1794至1795年教育实践、1799年著作出版及后续工程表达的发展。", body)

    def ambiguity():
        body = heading("②", "正面看一样，零件却可以不同")
        body += text(36, 94, "两个台阶块：总长 60、总深 40、总高 36，底厚 12。", 23)
        body += panel(124, 314) + text(48, 166, "同一个主视图", 25, BLUE)
        body += front(180, 395, 4.5)
        body += text(491, 306, "总高 36", 23) + text(491, 357, "底厚 12", 23)
        body += scene(20, 205, 640, 3.8) + scene(10, 525, 640, 3.8)
        body += text(205, 477, "A：高台深 20", 24, BLUE, "middle")
        body += text(525, 477, "B：高台深 10", 24, RED, "middle")
        body += rows(36, 827, ["观察方向沿深度：位置不同的台阶前沿重叠了。", "这里只说明主视图有歧义；不是透视图或正式零件图。"], 23)
        assert vertices(20) != vertices(10)
        assert set((x, z) for x, _, z in vertices(20)) == set((x, z) for x, _, z in vertices(10))
        write("one-view-two-parts.svg", 922, "相同主视图不能唯一确定台阶深度", "两个尺寸相同而高台深度为20和10毫米的块，在主视图中都有相同外框和底厚分界线；轴测辅助图显示不同三维形状。", body)

    def point_views():
        body = heading("③", "每张正投影，暂时放下一项坐标")
        body += rows(36, 92, ["约定：x 向右，y 向后，z 向上。单位：mm。", "空间中的 P = (30, 20, 25)，三个坐标都要保存。"], 23)
        for i, (title, values, labels) in enumerate([
            ("主视：保留 x、z", (30, 25), ("x", "z")),
            ("俯视：保留 x、y", (30, 20), ("x", "y")),
            ("左视：保留 y、z", (20, 25), ("y", "z")),
        ]):
            yy = 175+i*254
            body += panel(yy, 233) + text(48, yy+37, title, 25, BLUE)
            ox, oy, scale = (360 if i == 2 else 134), yy+199, 4
            direction = -1 if i == 2 else 1
            body += line(ox, oy, ox+direction*234, oy, INK, arrow=True) + line(ox, oy, ox, yy+62, INK, arrow=True)
            px, py = ox+direction*values[0]*scale, oy-values[1]*scale
            body += line(px, oy, px, py, GRAY, True) + line(ox, py, px, py, GRAY, True) + dot(px, py, 7, RED)
            body += text(px+12, py-9, "P", 23, RED)
            body += text(ox+direction*243, oy+8, labels[0], 22) + text(ox-10, yy+67, labels[1], 22, INK, "end")
            body += rows(433, yy+106, [f"{labels[0]} = {values[0]}", f"{labels[1]} = {values[1]}"], 24, 48)
        body += rows(36, 984, ["这里分开展示坐标，不是三视图的纸面布置。", "对应关系正确时，不同投影能把丢掉的信息补回来。"], 23)
        write("point-projections.svg", 1075, "点的三个正投影分别保存两项坐标", "空间点30、20、25的主投影保留x和z，水平投影保留x和y，侧投影保留y和z；此图单独展示坐标，不表示工程视图排布。", body)

    def three_views():
        body = heading("④", "一套三视图，不是三张随便摆的画")
        body += rows(36, 93, ["本图用第一角画法：俯视在下，左视在右。", "仍是 A 块；各视图使用同一比例，单位 mm。"], 23)
        body += text(90, 185, "主视图：长 × 高", 24, BLUE)
        body += text(444, 185, "左视图：深 × 高", 24, BLUE)
        body += front(90, 380) + left(450, 380)
        body += text(90, 446, "俯视图：长 × 深", 24, BLUE) + top(90, 480)
        for x in (90, 330):
            body += line(x, 387, x, 410, GRAY, True) + line(x, 457, x, 473, GRAY, True)
        for z in (0, 12, 36):
            body += line(337, 380-z*4, 443, 380-z*4, GRAY, True)
        body += dot(330, 236, 7, RED) + text(343, 229, "P", 22, RED)
        body += dot(530, 236, 7, RED) + text(541, 229, "P", 22, RED)
        body += dot(330, 560, 7, RED) + text(343, 554, "P", 22, RED)
        body += rows(408, 524, ["P = (60, 20, 36)", "三个 P 是同一角点。", "高台在俯视上半部；", "左视中，高台在左。"], 21, 37)
        body += panel(692, 172)
        body += rows(48, 734, ["长对正：主视、俯视的 x 位置对应。", "高平齐：主视、左视的 z 高度对应。", "宽相等：俯视、左视保存同一段深度。"], 24, 48)
        body += text(36, 909, "虚线是本图的投影辅助线，不是零件的不可见棱边。", 22)
        write("aligned-three-views.svg", 952, "第一角画法下台阶块的三视图与同一角点", "前视长高图、下方俯视长深图、右方左视深高图按同一比例对齐。高台位于物体后半部；所选点60、20、36在三图一一对应。", body)

    def conventions():
        body = heading("⑤", "左视图，到底放左边还是右边？")
        for y, title, order, positions in [
            (90, "第一角画法", "观察者 → 物体 → 投影面",
             [("主视", 205, 200), ("左视", 435, 200), ("俯视", 205, 300)]),
            (510, "第三角画法", "观察者 → 投影面 → 物体",
             [("主视", 330, 770), ("左视", 100, 770), ("俯视", 330, 670)]),
        ]:
            body += panel(y, 393) + text(48, y+42, title, 26, BLUE)
            body += text(48, y+88, order, 24)
            for value, x, top_y in positions:
                body += rect(x, top_y, 170, 72, "#edf4f8", "#9aafbe", 2)
                body += text(x+85, top_y+45, value, 25, INK, "middle")
            body += text(48, y+363, "视图名称由观察方向决定，不由纸面左右决定。", 22)
        body += rows(36, 956, ["两套都可以正确表达；不要在同一套图中混用。", "这是排布示意，不是标准投影法符号。"], 23)
        write("first-third-angle.svg", 1050, "第一角与第三角画法的主俯左视图排布", "第一角俯视位于主视下方、左视在右；第三角俯视在上、左视在左。视图方向名称不因纸面位置变化；此图不绘标准投影符号。", body)

    def true_length():
        body = heading("⑥", "看着短了，不等于零件真的短了")
        body += rows(36, 93, ["一条空间线段：Δx = 30，Δy = 40，Δz = 20。", "正投影只留下两个分量；以下坐标长度单位 mm。"], 23)
        for y, title, a, b, label in [
            (180, "① 主视投影", 30, 20, f"√(30²+20²) ≈ {math.hypot(30,20):.2f}"),
            (456, "② 俯视投影", 30, 40, "√(30²+40²) = 50"),
            (824, "③ 以水平投影为底，再加入高度差", 50, 20, f"真长 = √(50²+20²) ≈ {math.sqrt(2900):.2f}"),
        ]:
            height = 326 if y == 456 else 255
            body += panel(y, height) + text(48, y+39, title, 24, BLUE)
            scale = 4 if y != 456 else 4.5
            ox, oy = 100, y+height-42
            body += path([(ox, oy), (ox+a*scale, oy), (ox+a*scale, oy-b*scale)], GRAY, 2, True)
            body += line(ox, oy, ox+a*scale, oy-b*scale, RED)
            body += text(ox+a*scale/2, oy+30, a, 21, INK, "middle")
            body += text(ox+a*scale+12, oy-b*scale/2+6, b, 21)
            body += text(352, y+height/2+13, label, 21)
        body += rows(36, 1126, ["换到与线段平行的投影面，才能直接看到真长。", "这个直角三角形是求真长的构造，不是零件又多了一条边。"], 23)
        assert math.hypot(50,20) == math.sqrt(30**2+40**2+20**2)
        write("true-length.svg", 1220, "用投影分量构造空间线段的真长", "空间线段三个分量为30、40、20毫米，前视长度约36.06、水平投影50；以50和20构造直角三角形得到真长约53.85毫米。", body)

    def section():
        body = heading("⑦", "剖开不是破坏零件，是把孔说清楚")
        body += text(36, 93, "换一个零件：轴套长 40，外径 30，贯通孔直径 16。", 23)
        body += panel(126, 303) + text(48, 166, "① 外部主视：孔藏在里面", 25, BLUE)
        ox, oy, s = 110, 285, 6
        body += rect(ox, oy-15*s, 40*s, 30*s)
        for z in (-8, 8):
            body += line(ox, oy-z*s, ox+40*s, oy-z*s, GRAY, True)
        body += f'<path d="M88,{oy} H374" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="14 4 2 4"/>'
        body += rows(405, 233, ["粗实线：可见轮廓", "短虚线：孔的暗线", "细点画线：轴线"], 21, 48)
        body += panel(459, 319) + text(48, 499, "② 看端面：A—A 剖切平面通过轴线", 25, BLUE)
        cx, cy = 232, 646
        for r in (90, 48):
            body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="3"/>'
        body += f'<path d="M{cx},{cy-113} V{cy+113}" stroke="{RED}" stroke-width="3" stroke-dasharray="19 5 3 5"/>'
        for yy in (cy-111, cy+111):
            body += line(cx, yy, cx+52, yy, RED, arrow=True)
            body += text(cx-19, yy+7, "A", 22, RED, "end")
        body += rows(405, 604, ["想象沿红线所指", "平面剖开，移去", "朝观察者的半边。"], 22, 42)
        body += panel(808, 324) + text(48, 850, "③ A—A 轴向全剖视：材料画细剖面线，孔留白", 23, BLUE)
        ox, oy = 110, 993
        body += '<defs><pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M-3,3L3,-3M0,12L12,0M9,15L15,9" stroke="#718a9f" stroke-width="1"/></pattern></defs>'
        for lo, hi in ((8,15),(-15,-8)):
            body += rect(ox, oy-hi*s, 40*s, (hi-lo)*s, "url(#hatch)")
        for xx in (ox, ox+40*s):
            body += line(xx, oy-8*s, xx, oy+8*s, INK)
        body += f'<path d="M88,{oy} H374" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="14 4 2 4"/>'
        body += rows(410, 937, ["上下两带是材料。", "中间空白是贯通孔。", "剖面线不是阴影。"], 22, 45)
        body += rows(36, 1181, ["本例剖切通过轴线；剖视不改变原来零件。", "断面只画切到的形状；剖视还表达剖切面后方可见结构。"], 22)
        assert 40*(30-16) == 560
        write("section-and-hole.svg", 1273, "轴套的隐藏线、剖切位置与轴向全剖视", "40毫米长、外径30、孔径16的轴套，外部看孔用短虚线；端面A-A切过轴线，轴向剖视只有上下材料带画剖面线，孔中留白。", body)

    def dimensions():
        body = heading("⑧", "画出形状，还不等于能制造")
        body += text(36, 92, "A 块的名义几何：单位 mm；本图不指定打印比例。", 23)
        body += front(130, 320, 4)
        body += dim_horizontal(130, 370, 366, "60", 328)
        body += dim_vertical(89, 176, 320, "36", 122)
        body += text(138, 139, "主视", 24, BLUE)
        body += left(420, 320, 4)
        body += dim_horizontal(420, 580, 366, "40", 328)
        body += dim_horizontal(420, 500, 140, "20", 169)
        body += dim_vertical(642, 272, 320, "12", 588)
        body += text(430, 416, "左视（深度方向）", 23, BLUE)
        body += panel(462, 345) + text(48, 505, "配合的另一道题：允许做成多大？", 25)
        body += rows(48, 556, ["孔直径：10.000 ～ 10.020 mm", "轴直径： 9.970 ～  9.990 mm"], 25, 50)
        body += rows(48, 684, ["最小直径间隙：10.000 − 9.990 = 0.010 mm", "最大直径间隙：10.020 − 9.970 = 0.050 mm"], 23, 49, BLUE)
        body += rows(36, 859, ["这是尺寸区间的算术例子，不指定某个标准配合代号。", "材料、表面与几何公差等尚未给全，不能直接投产。", "比例与缩放改变纸上长度，不改变标注所规定的数值。"], 22)
        assert math.isclose(10-9.990,.010,abs_tol=1e-12)
        assert math.isclose(10.020-9.970,.050,abs_tol=1e-12)
        write("dimensions-and-fit.svg", 1003, "台阶块的五个独立名义尺寸和尺寸区间的间隙计算", "台阶块总长60、总深40、总高36、高台深20、底厚12毫米；另以孔轴区间说明直径间隙0.010至0.050毫米，不是完整制造图。", body)

    def check_geometry():
        for depth in (10,20,30):
            yz = profile(depth)
            area = sum(yz[i][0]*yz[(i+1)%6][1]-yz[(i+1)%6][0]*yz[i][1] for i in range(6))/2
            assert area == 40*12+depth*24
            for p in vertices(depth):
                for yaw in range(-180,181,30):
                    for el in (0,30,90):
                        right, up, normal = camera(yaw,el)
                        assert math.isclose(dot3(right,right),1,abs_tol=1e-12)
                        assert math.isclose(dot3(up,normal),0,abs_tol=1e-12)
                        for q in vertices(depth):
                            assert math.dist(project(p,yaw,el),project(q,yaw,el)) <= math.dist(p,q)+1e-10
        print("Projection bases, length bounds, stepped profiles, hole section and fit intervals verified.")

    def main():
        OUT.mkdir(parents=True, exist_ok=True)
        check_geometry()
        for draw in (history, ambiguity, point_views, three_views, conventions, true_length, section, dimensions):
            draw()
        print("Eight original Monge/engineering-drawing SVGs generated.")

    main()


@register("poncelet", "彭赛列射影几何：无穷远点、交比、对偶与闭合定理", "geometry_analysis")
def build_poncelet():
    OUT = REPO_ROOT / "assets" / "images" / "poncelet"

    def ray_hit(origin, pt, q0, direction):
        vx, vy = pt[0] - origin[0], pt[1] - origin[1]
        det = vx * (-direction[1]) - vy * (-direction[0])
        rx, ry = q0[0] - origin[0], q0[1] - origin[1]
        t = (rx * (-direction[1]) - ry * (-direction[0])) / det
        s = (vx * ry - vy * rx) / det
        return (origin[0] + t * vx, origin[1] + t * vy), s

    def shadow_vanishing():
        # Left panel: exact midpoint M of AB fails to stay midpoint after central projection!
        origin = (142.0, 96.0)
        a_top, m_top, b_top = (108.0, 154.0), (153.0, 154.0), (198.0, 154.0)
        assert abs(math.dist(a_top, m_top) - math.dist(m_top, b_top)) < 1e-9  # AM = MB = 45
        q0, dvec = (48.0, 214.0), (288.0, 62.0)
        ap, sa = ray_hit(origin, a_top, q0, dvec)
        mp, sm = ray_hit(origin, m_top, q0, dvec)
        bp, sb = ray_hit(origin, b_top, q0, dvec)
        assert all(48 <= pt[0] <= 346 and pt[1] <= 284 for pt in (ap, mp, bp))
        am_shadow = math.dist(ap, mp)
        mb_shadow = math.dist(mp, bp)
        ratio_shadow = mb_shadow / am_shadow
        assert ratio_shadow > 1.32  # M' is decidedly NOT the midpoint of A'B'!

        els = header(
            "手电筒照下去，欧氏几何坏了哪两条？中点不再居中，平行线交于一点",
            "中心投影下，不仅线段长度改变，连“两段之比 1:1”都保不住；而地面平行线会在画布地平线上交于“无穷远点”。",
        )

        # Left panel: Midpoint fails
        els.append(card(20, 62, 348, 262))
        els.append(txt(36, 84, "① 尺子正中点 M，投成影子后偏心了！", 13, INK, weight="600"))
        els.append(f'<line x1="82" y1="154" x2="226" y2="154" stroke="{BLUE}" stroke-width="2.0"/>')
        els.append(
            f'<line x1="{q0[0]:.1f}" y1="{q0[1]:.1f}" x2="{q0[0] + dvec[0]:.1f}" y2="{q0[1] + dvec[1]:.1f}" '
            f'stroke="{INK}" stroke-width="2.0"/>'
        )
        for pt_t, pt_b, lbl_t, lbl_b in ((a_top, ap, "A", "A'"), (m_top, mp, "M", "M'"), (b_top, bp, "B", "B'")):
            col = ORANGE if lbl_t == "M" else BLUE
            els.append(
                f'<line x1="{origin[0]}" y1="{origin[1]}" x2="{pt_b[0]:.1f}" y2="{pt_b[1]:.1f}" '
                f'stroke="{col}" stroke-width="1.3" stroke-dasharray="4 3"/>'
            )
            els.append(f'<circle cx="{pt_t[0]:.1f}" cy="{pt_t[1]:.1f}" r="4" fill="{col}"/>')
            els.append(f'<circle cx="{pt_b[0]:.1f}" cy="{pt_b[1]:.1f}" r="4" fill="{col}"/>')
            els.append(txt(pt_t[0] + 3, pt_t[1] - 8, lbl_t, 12, col, weight="700", halo=True))
            els.append(txt(pt_b[0] - 2, pt_b[1] + 16, lbl_b, 12, col, "middle", weight="700", halo=True))

        els.append(f'<circle cx="{origin[0]}" cy="{origin[1]}" r="5" fill="{ORANGE}"/>')
        els.append(txt(origin[0] + 10, origin[1] + 4, "光源 O", 12, ORANGE, weight="600"))
        els.append(txt(130, 148, "45", 11, BLUE, "middle", halo=True))
        els.append(txt(175, 148, "45", 11, BLUE, "middle", halo=True))
        els.append(
            txt(
                36,
                310,
                f"原尺 AM : MB = 1 : 1；斜影 A'M' : M'B' ≈ 1 : {ratio_shadow:.2f}（不再等分）",
                11.3,
                MUTED,
            )
        )

        # Right panel: Parallel rails -> Vanishing point (point at infinity)
        els.append(card(382, 62, 358, 262))
        els.append(txt(398, 84, "② 平行铁轨的归宿：添上“无穷远点” P∞", 13, INK, weight="600"))
        vx, vy = 562, 134  # Horizon vanishing point
        els.append(f'<line x1="404" y1="{vy}" x2="720" y2="{vy}" stroke="{BLUE}" stroke-width="1.4" stroke-dasharray="5 3"/>')
        els.append(txt(718, vy + 16, "地平线（无穷远直线）", 10.8, BLUE, "end"))

        rail_l = (434, 274)
        rail_r = (690, 274)
        els.append(f'<line x1="{rail_l[0]}" y1="{rail_l[1]}" x2="{vx}" y2="{vy}" stroke="{INK}" stroke-width="2.2"/>')
        els.append(f'<line x1="{rail_r[0]}" y1="{rail_r[1]}" x2="{vx}" y2="{vy}" stroke="{INK}" stroke-width="2.2"/>')
        # Perspective sleepers (ties): spacing shrinks harmonically as 1/(k+1)!
        for k in range(1, 7):
            u = 1.0 - 1.0 / (0.65 * k + 0.35)
            y_tie = rail_l[1] + u * (vy - rail_l[1])
            xl = rail_l[0] + u * (vx - rail_l[0])
            xr = rail_r[0] + u * (vx - rail_r[0])
            els.append(f'<line x1="{xl:.1f}" y1="{y_tie:.1f}" x2="{xr:.1f}" y2="{y_tie:.1f}" stroke="{MUTED}" stroke-width="1.4"/>')

        els.append(f'<circle cx="{vx}" cy="{vy}" r="5.5" fill="{ORANGE}"/>')
        els.append(txt(vx, vy - 11, "P∞（无穷远交点）", 12, ORANGE, "middle", weight="700", halo=True))
        els.append(txt(398, 294, "• 欧氏几何里得加备注：“两直线相交，平行除外”", 11.3, BODY))
        els.append(txt(398, 312, "• 射影平面补上 P∞ 后：任何两条不同直线都必交于唯一一点！", 11.3, GREEN, weight="600"))

        return figure(
            340,
            "投影打破中点等分与平行铁轨交于无穷远点",
            "左图演示光源O将水平尺上的等分点AM=MB投影到斜面上后A'M'与M'B'不再相等；右图演示平行铁轨与等距枕木在透视投影下汇聚于地平线上的无穷远点P∞。",
            els,
        )

    def cross_ratio(a, b, c, d):
        return ((c - a) * (d - b)) / ((c - b) * (d - a))

    def projection():
        origin = (196.0, 96.0)
        xs = [138.0, 173.0, 213.0, 273.0]  # gaps: 35, 40, 60 (7:8:12) -> CR = 25/18
        top_y = 172.0
        q0, direction = (52.0, 268.0), (298.0, -34.0)
        top = [(x, top_y) for x in xs]
        bottom_s, bottom = [], []
        for pt in top:
            hit, s = ray_hit(origin, pt, q0, direction)
            assert 55 <= hit[0] <= 346 and hit[1] <= 268
            bottom.append(hit)
            bottom_s.append(s)

        cr_top = cross_ratio(*xs)
        cr_bottom = cross_ratio(*bottom_s)
        assert abs(cr_top - 25 / 18) < 1e-12
        assert abs(cr_top - cr_bottom) < 1e-12
        # Also verify via ray angles! sin(AOC)*sin(BOD) / (sin(BOC)*sin(AOD))
        ang = [math.atan2(pt[1] - origin[1], pt[0] - origin[0]) for pt in top]
        cr_angles = (math.sin(ang[2] - ang[0]) * math.sin(ang[3] - ang[1])) / (
            math.sin(ang[2] - ang[1]) * math.sin(ang[3] - ang[0])
        )
        assert abs(abs(cr_angles) - cr_top) < 1e-12

        gaps_top = [xs[i + 1] - xs[i] for i in range(3)]
        length = math.hypot(*direction)
        gaps_bottom = [(bottom_s[i + 1] - bottom_s[i]) * length for i in range(3)]

        els = header(
            "长度和单比都变了，为什么四个点的“交比”却稳如泰山？",
            "秘密不在尺子上，而在光源 O 发出的四束光线夹角里——三角形面积一除，所有到 O 的距离全约掉了。",
        )

        # Left card: Geometry
        els.append(card(20, 62, 356, 276))
        els.append(txt(36, 84, "① 上下两截线的间距全变了，交比却分毫不差", 12.8, INK, weight="600"))
        # Soft shaded triangle OAC to hint the area proof
        els.append(
            f'<polygon points="{origin[0]},{origin[1]} {top[0][0]},{top[0][1]} {top[2][0]},{top[2][1]}" '
            f'fill="{BLUE_SOFT}" fill-opacity="0.55"/>'
        )
        els.append(f'<line x1="56" y1="{top_y}" x2="336" y2="{top_y}" stroke="{BLUE}" stroke-width="1.8"/>')
        els.append(
            f'<line x1="{q0[0]}" y1="{q0[1]}" x2="{q0[0] + direction[0]}" y2="{q0[1] + direction[1]}" '
            f'stroke="{INK}" stroke-width="1.8"/>'
        )
        for (px, py), (qx, qy), name in zip(top, bottom, "ABCD"):
            els.append(
                f'<line x1="{origin[0]}" y1="{origin[1]}" x2="{qx:.1f}" y2="{qy:.1f}" '
                f'stroke="{ORANGE}" stroke-width="1.3" stroke-dasharray="4 3"/>'
            )
            els.append(f'<circle cx="{px}" cy="{py}" r="3.8" fill="{BLUE}"/>')
            els.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="3.8" fill="{INK}"/>')
            els.append(txt(px - 2, py - 9, name, 12, BLUE, "middle", weight="700", halo=True))
            els.append(txt(qx + 2, qy + 17, name + "'", 12, INK, "middle", weight="700", halo=True))

        els.append(f'<circle cx="{origin[0]}" cy="{origin[1]}" r="4.8" fill="{ORANGE}"/>')
        els.append(txt(origin[0] + 9, origin[1] + 4, "O", 12.5, ORANGE, weight="700"))
        els.append(
            txt(
                36,
                306,
                f"上间距 {gaps_top[0]:.0f}:{gaps_top[1]:.0f}:{gaps_top[2]:.0f}  →  下间距 {gaps_bottom[0]:.0f}:{gaps_bottom[1]:.0f}:{gaps_bottom[2]:.0f}",
                11.3,
                MUTED,
            )
        )
        els.append(txt(36, 324, f"交比均为 25/18 ≈ {cr_top:.4f}", 11.8, GREEN, weight="700"))

        # Right card: 4-step area cancellation visual walkthrough
        els.append(card(390, 62, 350, 276))
        els.append(txt(406, 84, "② 五行初等几何看懂：为什么它必然不变？", 12.8, INK, weight="600"))
        steps = [
            ("第 1 步：同高三角形面积比 = 底边比", "AC / BC  =  S(△OAC) / S(△OBC)", BLUE_SOFT, BLUE),
            ("第 2 步：换用两边夹角面积公式 ½·a·b·sinθ", "S(△OAC) = ½ · OA · OC · sin∠AOC", SLATE_SOFT, BODY),
            ("第 3 步：把 (AC·BD)/(BC·AD) 四个面积相除", "分子分母里的 ½ 与 OA, OB, OC, OD 全部上下约光！", ORANGE_SOFT, ORANGE),
            ("第 4 步：化简结果只剩四束光线的夹角正弦", "(sin∠AOC · sin∠BOD) / (sin∠BOC · sin∠AOD)", GREEN_SOFT, GREEN),
        ]
        for i, (st_head, st_eq, bg_c, fg_c) in enumerate(steps):
            sy = 98 + i * 51
            els.append(card(406, sy, 318, 43, rx=7, fill=bg_c, stroke=fg_c if i in (0, 2, 3) else BORDER))
            els.append(txt(418, sy + 16, st_head, 11.3, INK, weight="600"))
            els.append(txt(418, sy + 34, st_eq, 11.3, fg_c, weight="600" if i >= 2 else None))

        els.append(txt(406, 322, "⇒ 既然只取决于光线夹角，底下斜线怎么摆都改不了交比！", 11.3, GREEN, weight="600"))

        return figure(
            354,
            "交比投影不变性与三角形面积约分原理",
            "左侧展示四点A、B、C、D经点O投影到斜线后相邻间距比改变但交比同为25/18；右侧分四步展示利用同高三角形面积与正弦面积公式约去OA、OB、OC、OD的过程。",
            els,
        )

    def line_circle(p, angle, radius):
        ux, uy = math.cos(angle), math.sin(angle)
        b = p[0] * ux + p[1] * uy
        c = p[0] ** 2 + p[1] ** 2 - radius**2
        disc = b * b - c
        assert disc > 0
        root = math.sqrt(disc)
        return [(p[0] + t * ux, p[1] + t * uy) for t in (-b - root, -b + root)]

    def chord_panel(x0, title, scale, p, angles, power_expected, note):
        cx, cy, radius = x0 + 174, 198, 5
        els = [
            card(x0, 62, 352, 266),
            txt(x0 + 16, 84, title, 13, INK, weight="600"),
            f'<circle cx="{cx}" cy="{cy}" r="{radius * scale}" fill="{BLUE_SOFT}" fill-opacity="0.55" stroke="{BLUE}" stroke-width="1.8"/>',
            f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{MUTED}"/>',
            txt(cx - 6, cy + 14, "O", 11, MUTED, "end"),
        ]
        pair_names = (("A", "B"), ("C", "D"))
        for idx, (angle, color, (n1, n2)) in enumerate(zip(angles, (ORANGE, GREEN), pair_names)):
            a, b = line_circle(p, angle, radius)
            pa, pb = math.dist(p, a), math.dist(p, b)
            assert abs(pa * pb - power_expected) < 1e-9
            inside = math.dist(a, b) > max(pa, pb) - 1e-9
            ends = (a, b) if inside else (p, a if pa > pb else b)
            dash = ' stroke-dasharray="5 3"' if idx == 1 else ""
            els.append(
                f'<line x1="{cx + ends[0][0] * scale:.1f}" y1="{cy - ends[0][1] * scale:.1f}" '
                f'x2="{cx + ends[1][0] * scale:.1f}" y2="{cy - ends[1][1] * scale:.1f}" '
                f'stroke="{color}" stroke-width="1.8"{dash}/>'
            )
            for q, lbl in ((a, n1), (b, n2)):
                qx, qy = cx + q[0] * scale, cy - q[1] * scale
                ox = (qx - cx) / (radius * scale) * 14
                oy = (qy - cy) / (radius * scale) * 14
                els.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="3.6" fill="{color}"/>')
                els.append(txt(qx + ox, qy + oy + 4, lbl, 11.5, color, "middle", weight="700", halo=True))

        px, py = cx + p[0] * scale, cy - p[1] * scale
        els.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.8" fill="{INK}"/>')
        els.append(txt(px + 8, py + 16, "P", 12.5, INK, weight="700", halo=True))
        els.append(pill(x0 + 16, 294, note, fg=BLUE if power_expected == 21 else ORANGE, bg=BLUE_SOFT if power_expected == 21 else ORANGE_SOFT, w=320, h=22, size=11.5))
        return els

    def continuity():
        els = header(
            "彭赛列的“连续性原理”：当点 P 从圆内一路走出圆外，定律并没有断掉",
            "圆半径 R = 5。无论过 P 画哪条线，两交点到 P 的距离乘积始终等于 |R² − OP²|（相交弦定理 ↔ 割线定理）。",
        )
        els += chord_panel(
            20,
            "① P 在圆内（OP = 2）：相交弦定理",
            16.5,
            (2.0, 0.0),
            (math.radians(52), math.radians(132)),
            21,
            "PA × PB = PC × PD = 5² − 2² = 21",
        )
        away = math.pi
        els += chord_panel(
            388,
            "② P 移到圆外（OP = 7）：自动变成割线定理",
            16.5,
            (7.0, 0.0),
            (away - math.radians(13), away + math.radians(22)),
            24,
            "PA × PB = PC × PD = 7² − 5² = 24",
        )
        return figure(
            344,
            "相交弦定理与割线定理的连续过渡",
            "左图点P在半径5的圆内距圆心2，两条弦满足PA·PB=PC·PD=21；右图点P移至圆外距圆心7，两条割线仍满足PA·PB=PC·PD=24。",
            els,
        )

    def pole_polar():
        # Circle r = 68 centered at (0,0). Pole P = (128, 0) -> Polar line x = r^2 / 128 = 36.125.
        # Choose Q = (36.125, 76) on P's polar -> Q's polar is 36.125*x + 76*y = r^2, which passes through P=(128,0)!
        r = 62.0
        px_m = 122.0
        x_polar = r * r / px_m
        t_y = math.sqrt(r * r - x_polar * x_polar)
        q_pt = (x_polar, 82.0)
        # Verify La Hire reciprocity: P=(px_m, 0) satisfies q_pt[0]*x + q_pt[1]*y = r^2!
        assert abs(q_pt[0] * px_m + q_pt[1] * 0.0 - r * r) < 1e-9

        els = header(
            "极点与极线：把“点”翻译成“线”，一条定理瞬间买一送一（对偶原理）",
            "给定一个基准圆，平面上每个圆外点 P 都唯一对应一条切点弦 p（极线）；反过来每条线也唯一对应一个极点。",
        )

        # Left panel: Geometric construction of Pole P <-> Polar line p & La Hire reciprocity
        els.append(card(20, 62, 376, 274))
        els.append(txt(36, 84, "① 怎么找极线？过 P 作两条切线，连起两个切点", 12.8, INK, weight="600"))
        cx, cy = 154.0, 210.0
        els.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLUE_SOFT}" fill-opacity="0.5" stroke="{BLUE}" stroke-width="1.8"/>')
        # Tangents from P to T1, T2
        P_svg = (cx + px_m, cy)
        T1_svg = (cx + x_polar, cy - t_y)
        T2_svg = (cx + x_polar, cy + t_y)
        Q_svg = (cx + q_pt[0], cy - q_pt[1])
        els.append(f'<line x1="{P_svg[0]:.1f}" y1="{P_svg[1]:.1f}" x2="{T1_svg[0]:.1f}" y2="{T1_svg[1]:.1f}" stroke="{ORANGE}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        els.append(f'<line x1="{P_svg[0]:.1f}" y1="{P_svg[1]:.1f}" x2="{T2_svg[0]:.1f}" y2="{T2_svg[1]:.1f}" stroke="{ORANGE}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        # Polar line p (vertical x = cx + x_polar)
        els.append(f'<line x1="{cx + x_polar:.1f}" y1="112" x2="{cx + x_polar:.1f}" y2="298" stroke="{ORANGE}" stroke-width="2.2"/>')
        # Q's polar line q: q_pt[0]*x + q_pt[1]*y = r^2 -> passes through P=(px_m, 0)
        x_left = -68.0
        y_left = (r * r - q_pt[0] * x_left) / q_pt[1]
        els.append(
            f'<line x1="{cx + x_left:.1f}" y1="{cy - y_left:.1f}" x2="{cx + px_m + 22:.1f}" '
            f'y2="{cy - (r * r - q_pt[0] * (px_m + 22)) / q_pt[1]:.1f}" stroke="{GREEN}" stroke-width="1.8" stroke-dasharray="5 3"/>'
        )

        for sx, sy, lbl, col, dx, dy in (
            (P_svg[0], P_svg[1], "极点 P", ORANGE, 6, 17),
            (T1_svg[0], T1_svg[1], "T₁", BLUE, -18, -4),
            (T2_svg[0], T2_svg[1], "T₂", BLUE, -18, 13),
            (Q_svg[0], Q_svg[1], "Q（在p上）", GREEN, 8, -2),
        ):
            els.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4" fill="{col}"/>')
            els.append(txt(sx + dx, sy + dy, lbl, 11.5, col, weight="700", halo=True))
        els.append(txt(cx + x_polar + 8, 294, "P 的极线 p", 11.5, ORANGE, weight="700", halo=True))
        els.append(txt(42, cy - y_left - 6, "Q 的极线 q（必过 P）", 11, GREEN, weight="600", halo=True))
        els.append(txt(36, 320, "奇妙互换：只要点 Q 落在 p 上，Q 的极线 q 就一定反过来穿过 P", 11.2, MUTED))

        # Right panel: The Duality Dictionary
        els.append(card(410, 62, 330, 274))
        els.append(txt(426, 84, "② 射影几何“翻译词典”：点 ↔ 线互换", 12.8, INK, weight="600"))
        rows = [
            ("左半本词典（原命题）", "右半本词典（对偶命题）", SLATE_SOFT, INK),
            ("一个点 P", "一条直线 p", "#ffffff", BODY),
            ("两点连成一条线", "两线交于一个点", "#ffffff", BODY),
            ("三点共线", "三线共点", BLUE_SOFT, BLUE),
            ("圆内接六边形（帕斯卡）", "圆外切六边形（布里昂雄）", GREEN_SOFT, GREEN),
        ]
        for idx, (l_txt, r_txt, bg_c, fg_c) in enumerate(rows):
            ry = 100 + idx * 36
            els.append(card(426, ry, 298, 30, rx=6, fill=bg_c, stroke=BORDER))
            els.append(txt(436, ry + 19, l_txt, 11.2, fg_c, weight="600" if idx in (0, 3, 4) else None))
            els.append(txt(578, ry + 19, "⇄  " + r_txt, 11.2, fg_c, weight="600" if idx in (0, 3, 4) else None))

        els.append(txt(426, 298, "证出左边一条定理，按词典逐词替换，右边定理自动成立——", 11.3, BODY))
        els.append(txt(426, 317, "这就是彭赛列与热尔岗争论并共同奠定的“对偶原理”。", 11.3, ORANGE, weight="600"))

        return figure(
            352,
            "极点极线构造与射影几何点线对偶词典",
            "左图过圆外点P作切线得切点弦p（极线），并在p上取点Q展示Q的极线q必穿过P；右图列出点与线、连线与交点、帕斯卡内接六边形与布里昂雄外切六边形的对偶翻译表。",
            els,
        )

    def step_vertex(v, r_out, r_in, d_shift, sign=1):
        wx, wy = d_shift - v[0], 0.0 - v[1]
        alpha = math.asin(r_in / math.hypot(wx, wy))
        angle = math.atan2(wy, wx) + sign * alpha
        ux, uy = math.cos(angle), math.sin(angle)
        t = -2 * (v[0] * ux + v[1] * uy)
        return (v[0] + t * ux, v[1] + t * uy)

    def bounce_chain(start_angle, r_out, r_in, d_shift, steps=3):
        pts_b = [(r_out * math.cos(start_angle), r_out * math.sin(start_angle))]
        # Pick sign so first step goes clockwise/nicely
        for sign in (-1, 1):
            cand = [pts_b[0]]
            for _ in range(steps):
                cand.append(step_vertex(cand[-1], r_out, r_in, d_shift, sign=sign))
            if abs( d_shift - r_out ) > 0:
                if math.dist(cand[0], cand[-1]) < 1e-7:
                    return cand
        # For non-closing case just use sign = -1
        cand = [pts_b[0]]
        for _ in range(steps):
            cand.append(step_vertex(cand[-1], r_out, r_in, d_shift, sign=-1))
        return cand

    def porism():
        r_out, r_in = 98.0, 39.2  # R = 98, r = 39.2 -> d_euler = sqrt(98^2 - 2*98*39.2) = sqrt(1920.8) ≈ 43.8269
        d_euler = math.sqrt(r_out**2 - 2 * r_out * r_in)
        d_wrong = 20.0  # Does NOT satisfy Euler's formula!

        bad_chain = bounce_chain(math.radians(108), r_out, r_in, d_wrong, 3)
        assert math.dist(bad_chain[0], bad_chain[3]) > 25.0  # Misses closure by a huge gap!

        good_a = bounce_chain(math.radians(106), r_out, r_in, d_euler, 3)
        good_b = bounce_chain(math.radians(212), r_out, r_in, d_euler, 3)
        assert math.dist(good_a[0], good_a[3]) < 1e-8
        assert math.dist(good_b[0], good_b[3]) < 1e-8
        # Verify tangency to inner circle
        for p, q in zip(good_a[:3], good_a[1:]):
            dist_center = abs((q[0] - p[0]) * (0 - p[1]) - (d_euler - p[0]) * (q[1] - p[1])) / math.dist(p, q)
            assert abs(dist_center - r_in) < 1e-8

        anim_css = """
      .trace-a {
        stroke-dasharray: 560;
        stroke-dashoffset: 560;
        animation: drawTri 2.2s ease-out 0.1s 1 forwards;
      }
      @keyframes drawTri {
        to { stroke-dashoffset: 0; }
      }
      @media (prefers-reduced-motion: reduce) {
        .trace-a { animation: none; stroke-dashoffset: 0; }
      }"""

        els = header(
            "彭赛列闭合定理：随便画两圆合不上；一旦合上一次，换任何起点都能合上！",
            "规则：从外圆起点出发作内圆切线，撞到外圆再折返作下一条切线。连走 3 步，能不能回到起点？",
        )

        # Left panel: Wrong circle pair -> FAILS to close
        els.append(card(20, 62, 352, 298))
        els.append(txt(36, 84, "① 随便摆两圆（d = 20）：走三步留出大缺口", 12.8, INK, weight="600"))
        cx1, cy1 = 196.0, 204.0
        els.append(f'<circle cx="{cx1}" cy="{cy1}" r="92" fill="none" stroke="{HAIRLINE}" stroke-width="1.6"/>')
        sc = 92.0 / r_out
        els.append(f'<circle cx="{cx1 + d_wrong * sc:.1f}" cy="{cy1}" r="{r_in * sc:.1f}" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.5"/>')
        b_pts = " ".join(f"{cx1 + x * sc:.1f},{cy1 - y * sc:.1f}" for x, y in bad_chain)
        els.append(f'<polyline points="{b_pts}" fill="none" stroke="{ORANGE}" stroke-width="1.9"/>')
        for idx, (x, y) in enumerate(bad_chain):
            px, py = cx1 + x * sc, cy1 - y * sc
            lbl = f"A{idx}" if idx < 3 else "A₃≠A₀"
            ox = (x / r_out) * 14
            oy = -(y / r_out) * 13
            els.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="{ORANGE if idx in (0, 3) else BODY}"/>')
            els.append(txt(px + ox, py + oy + 4, lbl, 11, ORANGE if idx == 3 else INK, "middle", weight="700", halo=True))
        els.append(pill(36, 324, "d² ≠ R² − 2Rr：终点 A₃ 错开起点，无法闭合", fg=ORANGE, bg=ORANGE_SOFT, w=320, h=22, size=11.3))

        # Right panel: Euler pair -> CLOSES from EVERY starting point!
        els.append(card(388, 62, 352, 298))
        els.append(txt(404, 84, "② 满足 d² = R² − 2Rr：换任何起点都精准咬合！", 12.8, INK, weight="600"))
        cx2, cy2 = 564.0, 204.0
        els.append(f'<circle cx="{cx2}" cy="{cy2}" r="92" fill="none" stroke="{HAIRLINE}" stroke-width="1.6"/>')
        els.append(f'<circle cx="{cx2 + d_euler * sc:.1f}" cy="{cy2}" r="{r_in * sc:.1f}" fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="1.6"/>')

        # Second starting point B1..B3 (dashed green, always static reference)
        pts_b2 = " ".join(f"{cx2 + x * sc:.1f},{cy2 - y * sc:.1f}" for x, y in good_b[:3])
        els.append(f'<polygon points="{pts_b2}" fill="none" stroke="{GREEN}" stroke-width="1.6" stroke-dasharray="5 3"/>')
        for idx, (x, y) in enumerate(good_b[:3]):
            px, py = cx2 + x * sc, cy2 - y * sc
            els.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{GREEN}"/>')
            els.append(txt(px + (x / r_out) * 14, py - (y / r_out) * 13 + 4, f"B{idx + 1}", 10.5, GREEN, "middle", weight="600", halo=True))

        # Primary starting point A1..A3 (solid blue, animated trace once + clear underlay)
        pts_a = " ".join(f"{cx2 + x * sc:.1f},{cy2 - y * sc:.1f}" for x, y in good_a)
        els.append(f'<polyline points="{pts_a}" fill="none" stroke="{BLUE}" stroke-opacity="0.55" stroke-width="1.8"/>')
        els.append(f'<polyline class="trace-a" points="{pts_a}" fill="none" stroke="{BLUE}" stroke-width="2.2"/>')
        for idx, (x, y) in enumerate(good_a[:3]):
            px, py = cx2 + x * sc, cy2 - y * sc
            lbl = "A₁(闭合)" if idx == 0 else f"A{idx + 1}"
            els.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.0" fill="{BLUE}"/>')
            els.append(txt(px + (x / r_out) * 15, py - (y / r_out) * 13 + 4, lbl, 11, BLUE, "middle", weight="700", halo=True))

        els.append(pill(404, 324, "蓝实线 A₁A₂A₃ 与绿虚线 B₁B₂B₃ 全部三步合拢", fg=BLUE, bg=BLUE_SOFT, w=320, h=22, size=11.3))

        return figure(
            376,
            "彭赛列闭合定理：不闭合反例与任意起点闭合对比",
            "左图圆心距d=20不满足欧拉条件，从A0出发作三次切线后A3与A0明显错开；右图满足d²=R²−2Rr，实线A1A2A3与虚线B1B2B3从不同起点出发均精确三步闭合。",
            els,
            extra_css=anim_css,
        )

    def main():
        OUT.mkdir(parents=True, exist_ok=True)
        for name, content in (
            ("shadow-vanishing", shadow_vanishing()),
            ("cross-ratio", projection()),
            ("chord-secant", continuity()),
            ("pole-polar", pole_polar()),
            ("poncelet-porism", porism()),
        ):
            (OUT / f"{name}.svg").write_text(content, encoding="utf-8")
            print(f"Wrote {name}.svg")

    main()


@register("calculus-foundations", "微积分基础：割线极限、矩形和、基本定理与偏导", "geometry_analysis")
def build_calculus_foundations():
    INK, BLUE, RED, GOLD = K_INK, K_BLUE, K_RED, K_GOLD

    dot, line, panel, path, text = k_dot, k_line, k_panel, k_path, k_text

    save = k_save

    OUT = REPO_ROOT / "assets" / "images" / "calculus-foundations"

    G = 9.8

    R = 8.314

    def write(name, height, title, description, body, css=""):
        save(name, height, title, description, body, css, output_directory=OUT)

    def polygon(points, color, opacity=.16):
        coordinates = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        return f'<polygon points="{coordinates}" fill="{color}" fill-opacity="{opacity}"/>'

    def axes(px, py, xs, ys, xlabel, ylabel):
        body = line(px(xs[0]), py(0), px(xs[1]), py(0), arrow=True)
        body += line(px(0), py(ys[0]), px(0), py(ys[1]), arrow=True)
        body += text(px(xs[1]) - 15, py(0) + 40, xlabel, 22, anchor="end")
        body += text(px(0) + 14, py(ys[1]) + 5, ylabel, 22)
        return body

    def secant_limit():
        px = lambda x: 100 + 245 * x
        py = lambda y: 560 - 90 * y
        body = text(36, 52, "一段的平均变化，怎样变成一点的变化？", 28)
        body += text(36, 94, "固定 P = (1, 1)；另一个点 Q 沿 y = x² 接近 P", 23)
        body += '<defs><clipPath id="plot"><rect x="100" y="145" width="520" height="415"/></clipPath></defs>'
        body += axes(px, py, (0, 2.28), (0, 4.6), "x", "y")
        body += text(px(1), 600, "1", 22, anchor="middle")
        body += text(px(2), 600, "2", 22, anchor="middle")
        body += text(71, py(1) + 8, "1", 22)
        body += text(71, py(4) + 8, "4", 22)
        body += path([(px(2.05 * i / 300), py((2.05 * i / 300) ** 2))
                      for i in range(301)], BLUE, 4)
        body += text(407, 169, "蓝色曲线：y = x²", 23, BLUE)
        states = [(1., "h = 1；割线斜率 3"),
                  (.5, "h = 0.5；割线斜率 2.5"),
                  (.1, "h = 0.1；割线斜率 2.1"),
                  (0., "极限切线：斜率 2")]
        for i, (h, label) in enumerate(states):
            body += f'<g class="step step-{i}" data-step="{i}" data-h="{h:g}">'
            slope = 2 + h
            body += '<g clip-path="url(#plot)">'
            body += path([(px(x), py(1 + slope * (x - 1))) for x in [0, 2.1]], GOLD, 3)
            body += '</g>'
            if h:
                q = (1 + h, (1 + h) ** 2)
                assert math.isclose((q[1] - 1) / h, slope, abs_tol=1e-12)
                body += line(px(1), py(1), px(q[0]), py(1), INK, True)
                body += line(px(q[0]), py(1), px(q[0]), py(q[1]), INK, True)
                body += f'<circle data-role="q" cx="{px(q[0]):.3f}" cy="{py(q[1]):.3f}" r="8" fill="{RED}"/>'
            body += text(36, 660, label, 27, GOLD)
            body += '</g>'
        body += dot(px(1), py(1), 8, BLUE)
        body += text(px(1) - 39, py(1) - 15, "P", 24, BLUE)
        body += panel(697, 179)
        body += text(46, 740, "静态路线：h 越小，割线斜率 2 + h 越接近 2", 24)
        body += text(46, 788, "h = 1 → 0.5 → 0.1：斜率 3 → 2.5 → 2.1", 23)
        body += text(46, 835, "过程只用非零 h；切线是极限，不是把 0 除以 0。", 22)
        body += text(36, 923, "8 秒分步演示，播放一次；减少动态效果时直接显示切线。", 22)
        css = ".step{opacity:0}.step-3{opacity:1}"
        css += (
            "@keyframes show0{0%,24.999%{opacity:1}25%,100%{opacity:0}}"
            "@keyframes show1{0%,24.999%{opacity:0}25%,49.999%{opacity:1}50%,100%{opacity:0}}"
            "@keyframes show2{0%,49.999%{opacity:0}50%,74.999%{opacity:1}75%,100%{opacity:0}}"
            "@keyframes show3{0%,74.999%{opacity:0}75%,100%{opacity:1}}"
        )
        css += "@media(prefers-reduced-motion:no-preference){"
        for i in range(4):
            css += f".step-{i}{{animation:show{i} 8s steps(1,end) 1s 1 both}}"
        css += "}"
        css += "@media(prefers-reduced-motion:reduce){.step{animation:none;opacity:0}.step-3{opacity:1}}"
        write("secant-limit.svg", 968, "割线斜率的极限给出切线斜率",
              "平方函数在1处的差商为2加h。分步显示h为1、0.5、0.1的精确割线，最后停在斜率2的切线；静态保留全部数值。", body, css)

    def corner_counterexample():
        body = text(36, 52, "连续，只是没有断开；不保证能求导", 29)
        body += text(36, 94, "反例 y = |x|：在 x = 0 接得上，却有一个尖角", 23)
        px = lambda x: 360 + 150 * x
        py = lambda y: 445 - 140 * y
        body += axes(px, py, (-1.65, 1.65), (0, 2), "x", "y")
        body += path([(px(-1.6), py(1.6)), (px(0), py(0)), (px(1.6), py(1.6))], BLUE, 4)
        body += dot(px(0), py(0), 7, RED)
        body += text(112, 398, "左边斜率 -1", 24)
        body += text(445, 398, "右边斜率 +1", 24)
        body += panel(521, 186)
        body += text(46, 563, "h < 0：|h| / h = -1", 25)
        body += text(46, 610, "h > 0：|h| / h = +1", 25)
        body += text(46, 661, "两边不趋向同一个数，所以 0 处的导数不存在。", 23, RED)
        body += text(36, 759, "另一个提醒：y = x² 在 0 处的导数存在，且等于 0。", 22)
        body += text(36, 805, "“导数必须非零”与“连续就可导”，都不是规则。", 23)
        for h in [-1, -.1, -.001, .001, .1, 1]:
            assert abs(h) / h == (1 if h > 0 else -1)
        write("corner-counterexample.svg", 850, "绝对值函数的尖角与不可导",
              "绝对值函数在0连续，但左侧差商恒为负1、右侧恒为正1，导数不存在。平方函数在0的导数则存在且等于0。", body)

    def motion_graphs():
        body = text(36, 52, "同一场下落，三张图回答三个问题", 29)
        body += text(36, 94, "向下为正；从静止开始；g = 9.8 米/秒²；忽略阻力", 22)
        cases = [
            ("① 位置 s", lambda t: .5 * G * t * t, "s = 4.9 t²", "第 2 秒：19.6 米"),
            ("② 速度 v", lambda t: G * t, "v = 9.8 t", "第 2 秒：19.6 米/秒"),
            ("③ 加速度 a", lambda t: G, "a = 9.8", "每秒改变 9.8 米/秒"),
        ]
        for i, (title, f, formula, value) in enumerate(cases):
            y = 132 + 308 * i
            body += panel(y, 282)
            body += text(46, y + 39, title, 26)
            px = lambda t: 79 + 157 * t
            py = lambda v: y + 232 - 8 * v
            body += line(px(0), py(0), px(2.15), py(0), arrow=True)
            body += line(px(0), py(0), px(0), py(22), arrow=True)
            body += path([(px(2 * j / 200), py(f(2 * j / 200))) for j in range(201)], BLUE, 4)
            body += text(px(0), y + 265, "0", 21, anchor="middle")
            body += text(px(1), y + 265, "1", 21, anchor="middle")
            body += text(px(2), y + 265, "2 秒", 21, anchor="middle")
            body += dot(px(2), py(f(2)), 6, GOLD)
            body += text(453, y + 107, formula, 27, BLUE)
            body += text(453, y + 158, value, 21)
            if i < 2:
                body += text(453, y + 210, "对时间求导 ↓", 23, GOLD)
        body += text(36, 1113, "纵轴依次为米、米/秒、米/秒²，不能当成同一种量。", 22)
        body += text(36, 1158, "s 是向下位移，不是离地高度；如果高度为 H，剩下 H-s。", 22)
        assert math.isclose(.5 * G * 2 ** 2, 19.6)
        for t in [.1, .5, 1, 2]:
            h = 1e-4
            derivative = (.5 * G * (t + h) ** 2 - .5 * G * (t - h) ** 2) / (2 * h)
            assert math.isclose(derivative, G * t, rel_tol=1e-10)
        write("motion-three-graphs.svg", 1201, "自由落体的位置、速度和加速度图",
              "取向下为正，重力加速度9.8米每二次方秒，从静止下落。位置4.9t平方、速度9.8t、加速度9.8，横轴均为0到2秒。", body)

    def rectangle_sums():
        body = text(36, 52, "曲线下的面积：用两本账夹住答案", 28)
        body += text(36, 94, "y = x²，区间 0 到 1；同宽矩形，左端低估、右端高估", 22)
        for row, n in enumerate([4, 8, 16]):
            y = 132 + 265 * row
            body += panel(y, 238)
            body += text(46, y + 35, f"①②③"[row] + f" N = {n}", 25)
            sums = []
            for side, color in [("left", BLUE), ("right", GOLD)]:
                x0 = 62 if side == "left" else 397
                px = lambda x: x0 + 235 * x
                py = lambda v: y + 165 - 101 * v
                total = Fraction(0)
                for i in range(n):
                    x = Fraction(i if side == "left" else i + 1, n)
                    height = x * x
                    total += height / n
                    body += (
                        f'<rect x="{px(i/n):.3f}" y="{py(float(height)):.3f}" '
                        f'width="{235/n:.6f}" height="{101*float(height):.6f}" '
                        f'fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="1"/>'
                    )
                body += line(px(0), py(0), px(1.08), py(0))
                body += line(px(0), py(0), px(0), py(1.05))
                body += path([(px(j / 200), py((j / 200) ** 2)) for j in range(201)], INK)
                body += text(x0, y + 211, f"{'左端' if side == 'left' else '右端'}和 {float(total):.6f}", 23, color)
                sums.append(total)
            low, high = sums
            assert low < Fraction(1, 3) < high
            assert high - low == Fraction(1, n)
            assert low == Fraction(1, 3) - Fraction(1, 2*n) + Fraction(1, 6*n*n)
            assert high == Fraction(1, 3) + Fraction(1, 2*n) + Fraction(1, 6*n*n)
        body += text(36, 985, "两本账之差 = 1 / N；N 增大时，夹缝可以任意小。", 23)
        body += text(36, 1032, "共同极限是 1/3；不是把矩形顶端的空隙直接当作 0。", 22)
        body += text(36, 1077, "每幅小图都用同一坐标尺度；蓝、金同时配“左、右”标记。", 21)
        write("rectangle-sums.svg", 1120, "平方曲线面积的左右端点黎曼和",
              "0到1的平方函数，使用4、8、16个等宽矩形。左右端点和分别低估和高估面积，差为1除N，极限同为三分之一。", body)

    def fundamental_bridge():
        body = text(36, 52, "为什么“累积”的导数，正好是原来的高度？", 28)
        body += text(36, 94, "A(x) = 从 0 累积到 x 的曲线下方面积；这里 f(u) = u²", 22)
        px = lambda u: 104 + 470 * u
        py = lambda f: 489 - 275 * f
        x, h = .6, .2
        for lo, hi, color in [(0, x, BLUE), (x, x+h, GOLD)]:
            points = [(px(lo), py(0))]
            points += [(px(lo + (hi-lo) * i/150), py((lo + (hi-lo) * i/150) ** 2))
                       for i in range(151)]
            points += [(px(hi), py(0))]
            body += polygon(points, color)
        body += axes(px, py, (0, 1.1), (0, 1.15), "u", "f(u)")
        body += path([(px(i/200), py((i/200) ** 2)) for i in range(201)], INK, 4)
        body += line(px(x), py(0), px(x), py(x*x), BLUE, True)
        body += line(px(x+h), py(0), px(x+h), py((x+h)**2), GOLD, True)
        body += text(px(x), 534, "x", 24, BLUE, "middle")
        body += text(px(x+h), 534, "x+h", 24, GOLD, "middle")
        body += text(137, 388, "原有面积", 24, BLUE)
        body += text(409, 187, "新添的窄条", 24, GOLD)
        body += line(480, 208, 437, 447, GOLD, True, True)
        body += panel(577, 231)
        body += text(46, 620, "① 只多走 h，面积只多出这条窄条 ΔA", 25)
        body += text(46, 670, "② ΔA / h 是窄条的平均高度，不是总面积", 23)
        body += text(46, 719, "③ h → 0 且 f 连续：平均高度 → f(x)", 24)
        body += text(46, 769, "所以 A′(x) = f(x)：这是连接微分与积分的桥。", 23, BLUE)
        body += text(36, 862, "图中 x = 0.6；h = 0.2，故窄条还明显有弯曲。", 23)
        values = []
        for increment in [.2, .05, .01]:
            quotient = ((x+increment)**3-x**3)/(3*increment)
            assert math.isclose(quotient, x*x+x*increment+increment**2/3, rel_tol=1e-12)
            values.append(quotient)
        body += text(36, 909, "平均高度：0.49333 → 0.39083 → 0.36603 → 0.36", 22)
        body += text(36, 957, "前三项对应 h = 0.2、0.05、0.01；0.36 是极限。", 22)
        assert all(values[i] > values[i+1] > x*x for i in range(2))
        write("fundamental-bridge.svg", 1000, "微积分基本定理的窄条解释",
              "累积面积A增加一条宽h的窄条。面积增量除以h是平均高度，连续性使其趋于曲线在x的高度。平方函数在x为0.6时极限高度为0.36。", body)

    def binomial_coefficient(exponent, k):
        value = Fraction(1)
        for i in range(k):
            value *= (exponent-i)/(i+1)
        return value

    def binomial_series():
        body = text(36, 52, "二项式：从有限多项式，走到无穷级数", 29)
        body += text(36, 94, "同一串系数规则，不同的指数，却有不同的使用范围", 23)
        body += panel(133, 222)
        body += text(46, 176, "① 指数 3：会结束", 27)
        body += text(46, 230, "(1+u)³ = 1 + 3u + 3u² + u³", 27, BLUE)
        body += text(46, 281, "再下一项含有 3-3 = 0，后面的系数都变成 0。", 23)
        body += text(46, 325, "这是有限展开，对任意实数 u 都成立。", 23)
        body += panel(390, 250)
        body += text(46, 433, "② 指数 1/2：不会这样结束", 26)
        body += text(46, 486, "√(1+u) = 1 + u/2 - u²/8 + u³/16", 25, GOLD)
        body += text(219, 529, "- 5u⁴/128 + …", 25, GOLD)
        body += text(46, 575, "这里采用 |u| < 1；不能把无穷多项当成有限公式。", 22)
        body += text(46, 617, "写出一串项，还要证明收敛，并且和等于原函数。", 22)
        body += panel(678, 271)
        u = Fraction(1, 5)
        target = math.sqrt(1+float(u))
        for i, degree in enumerate([1, 2, 4]):
            estimate = sum((binomial_coefficient(Fraction(1, 2), k)*u**k
                            for k in range(degree+1)), Fraction(0))
            body += text(46, 721+57*i, f"保留到 u{'¹²⁴'[i]}：{float(estimate):.7f}", 25)
            assert abs(float(estimate)-target) < [.005, .00045, .000008][i]
        body += text(46, 904, f"本例 u = 0.2；√1.2 ≈ {target:.7f}", 24, BLUE)
        body += text(36, 1005, "这些是计算出的近似，不是把省略号当作“随便省略”。", 22)
        assert binomial_coefficient(Fraction(3), 4) == 0
        assert [binomial_coefficient(Fraction(1, 2), k) for k in range(5)] == [
            Fraction(1), Fraction(1, 2), Fraction(-1, 8), Fraction(1, 16), Fraction(-5, 128)
        ]
        write("binomial-series.svg", 1050, "有限二项式展开与平方根的二项式级数",
              "指数3的展开在u三次项结束。指数二分之一的展开不会结束，在绝对值u小于1时可用，取u为0.2比较一次、二次、四次近似与平方根1.2。", body)

    def gas_partials():
        body = text(36, 52, "偏导数：只动一个旋钮，锁住另一个", 29)
        body += text(36, 94, "1 摩尔理想气体；V = nRT/P；T 用开尔文，P 用绝对压强", 22)
        cases = [
            (200, 400, lambda t: R*t/100, "① 固定 P = 100 千帕", "温度 T / K", [200, 300, 400]),
            (50, 150, lambda p: R*300/p, "② 固定 T = 300 K", "压强 P / 千帕", [50, 100, 150]),
        ]
        for row, (lo, hi, f, label, xlabel, ticks) in enumerate(cases):
            y = 133 + row * 362
            body += panel(y, 333)
            body += text(46, y+40, label, 26)
            px = lambda x: 111+(x-lo)*2.4 if row == 0 else 111+(x-lo)*4.8
            py = lambda v: y+257-3.6*v
            body += line(px(lo), py(0), px(hi)+25, py(0), arrow=True)
            body += line(px(lo), py(0), px(lo), py(52), arrow=True)
            body += text(124, py(52)+4, "体积 V / 升", 22)
            body += path([(px(lo+(hi-lo)*i/250), py(f(lo+(hi-lo)*i/250))) for i in range(251)], BLUE, 4)
            for x in ticks:
                body += dot(px(x), py(f(x)), 6, GOLD)
                body += text(px(x), y+288, str(x), 22, anchor="middle")
            body += text(620, y+322, xlabel, 22, anchor="end")
        volume = R*300/100
        d_temperature = R/100
        d_pressure = -R*300/100**2
        body += panel(891, 190)
        body += text(46, 932, f"共同状态：300 K、100 千帕 → 约 {volume:.2f} 升", 24)
        body += text(46, 982, f"只升温：局部每增 1 K，体积约增 {d_temperature:.5f} 升", 23)
        body += text(46, 1033, f"只增压：局部每增 1 千帕，体积约减 {-d_pressure:.5f} 升", 23)
        body += text(36, 1131, "“局部每增”是导数的线性近似；不是任意大变化的精确账。", 22)
        for h in [.1, .01]:
            finite = (R*300/(100+h)-R*300/(100-h))/(2*h)
            assert math.isclose(finite, d_pressure, rel_tol=2e-6)
        assert math.isclose(volume, 24.942)
        write("partial-gas.svg", 1176, "理想气体的两个偏导数切片",
              "固定1摩尔气体，分别锁定100千帕压强改变温度，以及锁定300开尔文温度改变压强。共同状态体积24.942升，两种局部变化率不同。", body)

    def heat_temperature(x, tau):
        return 20+60*x+20*math.exp(-math.pi**2*tau)*math.sin(math.pi*x)

    def heat_boundaries():
        body = text(36, 52, "方程管怎么变，条件管“具体是哪一次”", 29)
        body += text(36, 94, "均匀细杆，侧面绝热，无内部热源；左端 20°C，右端 80°C", 22)
        body += panel(130, 162)
        body += text(46, 173, "边界条件：两端的温度一直保持不变", 25)
        body += '<rect x="100" y="204" width="500" height="28" rx="8" fill="#d1e2e9"/>'
        body += dot(100, 218, 12, BLUE)
        body += dot(600, 218, 12, RED)
        body += text(100, 271, "20°C", 23, BLUE, "middle")
        body += text(600, 271, "80°C", 23, RED, "middle")
        px = lambda x: 109+494*x
        py = lambda temperature: 732-4.05*temperature
        body += line(px(0), py(0), px(1.09), py(0), arrow=True)
        body += line(px(0), py(0), px(0), py(91), arrow=True)
        body += text(124, py(91)+5, "温度 / °C", 23)
        body += text(px(0), 773, "0", 22, anchor="middle")
        body += text(px(.5), 773, "L/2", 22, anchor="middle")
        body += text(px(1), 773, "L", 22, anchor="middle")
        body += text(690, 773, "位置", 22, anchor="end")
        for temperature in [20, 50, 80]:
            body += text(87, py(temperature)+7, str(temperature), 21, anchor="end")
        for tau, color, dash, label, baseline in [
            (0, RED, False, "初始：中间比稳态多一个鼓包", 826),
            (.05, GOLD, True, "稍后：τ = 0.05", 870),
            (.2, BLUE, False, "更后：τ = 0.2", 914),
            (math.inf, INK, True, "最终稳态：20 + 60x/L", 958),
        ]:
            points = [(px(i/300), py(heat_temperature(i/300, tau))) for i in range(301)]
            body += path(points, color, 3, dash)
            body += line(46, baseline-8, 84, baseline-8, color, dash)
            body += text(105, baseline, label, 23, color)
            assert math.isclose(heat_temperature(0, tau), 20, abs_tol=1e-12)
            assert math.isclose(heat_temperature(1, tau), 80, abs_tol=1e-12)
        body += panel(997, 177)
        body += text(46, 1038, "τ = αt/L²：时间已缩放，不是直接标成秒的实测录像", 22)
        body += text(46, 1086, "初始条件：整根杆在 t = 0 的温度分布", 24)
        body += text(46, 1135, "稳态不再随时间变，但仍有热量从右端流向左端。", 23)
        for x in [.1, .3, .5, .8]:
            for tau in [0, .05, .2]:
                common = -20*math.pi**2*math.exp(-math.pi**2*tau)*math.sin(math.pi*x)
                step = 1e-4
                u_tau = (heat_temperature(x, tau+step)-heat_temperature(x, tau-step))/(2*step)
                u_xx = (heat_temperature(x+step, tau)-2*heat_temperature(x, tau)+
                        heat_temperature(x-step, tau))/step**2
                assert math.isclose(u_tau, common, rel_tol=2e-7)
                assert math.isclose(u_xx, common, rel_tol=2e-7)
        assert math.isclose(heat_temperature(.5, 0), 70)
        assert math.isclose(heat_temperature(.5, math.inf), 50)
        write("heat-boundaries.svg", 1220, "热传导的初始条件、边界条件与稳态",
              "侧面绝热的均匀杆两端固定20与80摄氏度，初态在线性稳态上增加20摄氏度正弦鼓包。按热方程解析解画缩放时间0、0.05、0.2及最终稳态，并核对方程与端点。", body)

    def main():
        OUT.mkdir(parents=True, exist_ok=True)
        secant_limit()
        corner_counterexample()
        motion_graphs()
        rectangle_sums()
        fundamental_bridge()
        binomial_series()
        gas_partials()
        heat_boundaries()
        print("Generated eight checked calculus diagrams.")

    main()


@register("cauchy", "柯西与分析严格化：误差窄带、柯西列与复变留数", "geometry_analysis")
def build_cauchy():
    OUT = REPO_ROOT / "assets" / "images" / "cauchy"

    def calculus_crisis():
        # Verify damped sequence a_n = 2 + (-0.68)^n enters band |a_n - 2| < 0.22 permanently for n >= 4
        eps = 0.22
        seq = [2.0 + (-0.68) ** k for k in range(1, 10)]
        assert abs(seq[2] - 2.0) > eps and all(abs(v - 2.0) < eps for v in seq[3:])

        els = header(
            "微积分当年闯了什么祸？从“零的鬼魂”到柯西的“任意窄带挑战”",
            "早期微积分一会儿拿 Δx 当非零分母，一会儿又令 Δx=0 抹掉；柯西改用“无限逼近到比任何给定误差都小”立下规矩。",
        )

        # Left panel: Berkeley's critique & Grandi's paradox
        els.append(card(20, 62, 356, 266))
        els.append(txt(36, 84, "① 18 世纪的尴尬：它到底是不是 0？", 13, INK, weight="600"))

        els.append(card(36, 98, 324, 114, rx=7, fill=ORANGE_SOFT, stroke=ORANGE))
        els.append(txt(48, 118, "求 y = x² 切线斜率时的“双重标准”：", 11.8, INK, weight="600"))
        els.append(txt(48, 140, "第1步：((x+Δx)² − x²) / Δx = 2x + Δx", 11.5, BODY))
        els.append(txt(62, 158, "↳ 能放进分母约分，前提是 Δx ≠ 0！", 11.2, ORANGE, weight="600"))
        els.append(txt(48, 179, "第2步：直接擦掉尾巴，宣布斜率 = 2x", 11.5, BODY))
        els.append(txt(62, 197, "↳ 转头又当 Δx = 0！（贝克莱嘲讽：已死量的鬼魂）", 11.2, ORANGE, weight="600"))

        els.append(card(36, 222, 324, 90, rx=7, fill=SLATE_SOFT, stroke=BORDER))
        els.append(txt(48, 242, "无穷级数乱加括号的车祸：1 − 1 + 1 − 1 + … = ？", 11.8, INK, weight="600"))
        els.append(txt(48, 263, "• (1−1) + (1−1) + … = 0", 11.3, BODY))
        els.append(txt(48, 282, "• 1 − (1−1) − (1−1) − … = 1    （同一个式子三个答案！）", 11.3, BODY))
        els.append(txt(48, 301, "⇒ 不先定义什么叫“收敛”，无穷求和根本没法算。", 11.2, MUTED))

        # Right panel: Cauchy's Limit Band (epsilon strip)
        els.append(card(390, 62, 350, 266))
        els.append(txt(406, 84, "② 柯西的极限法则：永不除以 0，只看能否锁进窄带", 13, INK, weight="600"))

        ox, oy_mid = 434.0, 196.0
        w_plot = 282.0
        y_scale = 82.0  # 1 unit = 82px around L=2.0
        band_half = eps * y_scale

        # Target epsilon band
        els.append(
            f'<rect x="{ox}" y="{oy_mid - band_half:.1f}" width="{w_plot}" height="{2 * band_half:.1f}" '
            f'fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1" stroke-dasharray="4 3"/>'
        )
        els.append(f'<line x1="{ox}" y1="{oy_mid}" x2="{ox + w_plot}" y2="{oy_mid}" stroke="{GREEN}" stroke-width="1.6"/>')
        els.append(txt(ox - 6, oy_mid + 4, "L", 12, GREEN, "end", weight="700"))
        els.append(txt(ox + w_plot - 4, oy_mid - band_half - 5, "你任意指定窄带 L ± ε", 10.8, GREEN, "end", weight="600"))

        # Cutoff N=4 vertical line
        x_n4 = ox + 3 * (w_plot / 9.2) + 18
        els.append(f'<line x1="{x_n4:.1f}" y1="112" x2="{x_n4:.1f}" y2="268" stroke="{BLUE}" stroke-width="1.3" stroke-dasharray="3 3"/>')
        els.append(txt(x_n4 + 5, 124, "从这一步往后，全关进窄带里！", 10.8, BLUE, weight="600"))

        pts_seq = []
        for idx, val in enumerate(seq):
            px = ox + idx * (w_plot / 9.2) + 14
            py = oy_mid - (val - 2.0) * y_scale
            pts_seq.append((px, py))
        poly_s = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts_seq)
        els.append(f'<polyline points="{poly_s}" fill="none" stroke="{HAIRLINE}" stroke-width="1.4"/>')
        for idx, (px, py) in enumerate(pts_seq):
            in_band = idx >= 3
            els.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.0" '
                f'fill="{GREEN if in_band else ORANGE}"/>'
            )

        els.append(txt(406, 290, "柯西的改造：Δx 只是一个不断变小、以 0 为极限的变量，", 11.3, BODY))
        els.append(txt(406, 309, "全程保持 Δx ≠ 0；只要差值能小于任意给定的正数，极限就是 2x！", 11.3, GREEN, weight="600"))

        return figure(
            344,
            "微积分基础危机与柯西极限窄带思想",
            "左图展示早期求导中Δx先作非零除数后又置零的矛盾及1−1+1−1级数歧义；右图展示序列从某步起永远落入任意窄误差带L±ε的柯西极限思想。",
            els,
        )

    def newton_terms(count):
        xs = [Fraction(1)]
        for _ in range(count - 1):
            xs.append((xs[-1] + 2 / xs[-1]) / 2)
        return xs

    def sequence():
        xs = newton_terms(6)
        assert xs[1] == Fraction(3, 2) and xs[2] == Fraction(17, 12) and xs[3] == Fraction(577, 408)
        gaps = [abs(xs[i + 1] - xs[i]) for i in range(5)]
        assert all(gaps[i + 1] < gaps[i] for i in range(4))
        assert all(x * x != 2 for x in xs)
        assert abs(float(xs[-1]) - math.sqrt(2)) < 1e-11

        els = header(
            "柯西列的巧思：面积为 2 的长方形越压越方，在数轴上挤向一个“分数空洞”",
            "左边解释迭代公式怎么来的；右边展示：哪怕有理数世界里没有 √2 这个终点，单看项与项越挤越近也能判定收敛趋势。",
        )

        # Left panel: Area-2 rectangles averaging into a sqrt(2) x sqrt(2) square!
        els.append(card(20, 62, 344, 278))
        els.append(txt(36, 84, "① 公式哪来的？把面积=2 的长方形两边取平均", 12.6, INK, weight="600"))

        # Step 1: 1 x 2 rectangle (scale 44px per unit)
        sc = 42.0
        els.append(f'<rect x="48" y="114" width="{1.0 * sc:.1f}" height="{2.0 * sc:.1f}" rx="3" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.5"/>')
        els.append(txt(48 + 0.5 * sc, 114 + 2.0 * sc + 16, "宽 x₁ = 1", 11, ORANGE, "middle", weight="600"))
        els.append(txt(48 + 1.0 * sc + 6, 114 + 1.0 * sc + 4, "高 2/1=2", 11, ORANGE))

        els.append(f'<line x1="142" y1="156" x2="174" y2="156" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#arr-muted)"/>')
        els.append(txt(158, 148, "取平均", 10.5, MUTED, "middle"))

        # Step 2: 1.5 x 1.333 rectangle vs dashed sqrt(2) square
        rx2, ry2 = 188.0, 128.0
        els.append(
            f'<rect x="{rx2}" y="{ry2}" width="{1.5 * sc:.1f}" height="{(4/3) * sc:.1f}" rx="3" '
            f'fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="1.6"/>'
        )
        sq_s = math.sqrt(2) * sc
        els.append(
            f'<rect x="{rx2}" y="{ry2 + (4/3)*sc - sq_s:.1f}" width="{sq_s:.1f}" height="{sq_s:.1f}" '
            f'fill="none" stroke="{GREEN}" stroke-width="1.4" stroke-dasharray="4 3"/>'
        )
        els.append(txt(rx2 + 0.75 * sc, ry2 + (4 / 3) * sc + 16, "宽 x₂ = 3/2 = 1.5", 11, BLUE, "middle", weight="600"))
        els.append(txt(rx2 + 1.5 * sc + 6, ry2 + 0.67 * sc + 4, "高 4/3", 11, BLUE))
        els.append(txt(rx2 + 30, ry2 - 8, "绿虚线：理想正方形 √2", 10.5, GREEN, "middle"))

        els.append(card(36, 224, 312, 102, rx=7, fill=SLATE_SOFT, stroke=BORDER))
        els.append(txt(48, 244, "再取一次平均，每一项都仍是纯粹的分数：", 11.3, INK, weight="600"))
        els.append(txt(48, 264, "• x₁ = 1/1 = 1.000000", 11.2, BODY, cls="mono"))
        els.append(txt(48, 282, "• x₂ = 3/2 = 1.500000      （与 x₁ 差 0.5）", 11.2, BODY, cls="mono"))
        els.append(txt(48, 300, "• x₃ = 17/12 ≈ 1.416667    （与 x₂ 差 0.083）", 11.2, BODY, cls="mono"))
        els.append(txt(48, 318, "• x₄ = 577/408 ≈ 1.414216  （与 x₃ 差 0.0025）", 11.2, BLUE, weight="600", cls="mono"))

        # Right panel: Number line + Magnifying zoom showing the rational "hole" at sqrt(2)!
        els.append(card(378, 62, 362, 278))
        els.append(txt(394, 84, "② 数轴放大看：所有分数都在往同一个位置聚拢", 12.6, INK, weight="600"))

        # Top macro number line [1.0, 1.6]
        nl_x0, nl_w, nl_y = 406.0, 306.0, 134.0
        def NX(val):
            return nl_x0 + (val - 1.0) / 0.6 * nl_w

        els.append(f'<line x1="{nl_x0}" y1="{nl_y}" x2="{nl_x0 + nl_w}" y2="{nl_y}" stroke="{INK}" stroke-width="1.6"/>')
        for tv in (1.0, 1.2, 1.4, 1.6):
            els.append(f'<line x1="{NX(tv):.1f}" y1="{nl_y - 4}" x2="{NX(tv):.1f}" y2="{nl_y + 4}" stroke="{MUTED}" stroke-width="1.2"/>')
            els.append(txt(NX(tv), nl_y + 17, f"{tv:.1f}", 10.5, MUTED, "middle"))

        for lbl, val, col, dy in (("x₁=1", 1.0, BODY, -10), ("x₃", 17 / 12, BLUE, -10), ("x₂=1.5", 1.5, BODY, -10)):
            els.append(f'<circle cx="{NX(val):.1f}" cy="{nl_y}" r="4" fill="{col}"/>')
            els.append(txt(NX(val), nl_y + dy, lbl, 11, col, "middle", weight="700"))
        # Hollow circle at sqrt(2)
        s2 = math.sqrt(2)
        els.append(f'<circle cx="{NX(s2):.1f}" cy="{nl_y}" r="4.8" fill="#ffffff" stroke="{ORANGE}" stroke-width="2"/>')

        # Zoom trapezoid from [1.4135, 1.4172] into bottom zoom box
        zx0, zw, zy = 398.0, 322.0, 198.0
        els.append(
            f'<polygon points="{NX(1.411):.1f},{nl_y + 6} {NX(1.422):.1f},{nl_y + 6} {zx0 + zw},{zy} {zx0},{zy}" '
            f'fill="{ORANGE_SOFT}" fill-opacity="0.45" stroke="{ORANGE}" stroke-width="1" stroke-dasharray="3 3"/>'
        )
        els.append(card(zx0, zy, zw, 82, rx=8, fill="#ffffff", stroke=ORANGE, sw=1.3))
        els.append(txt(zx0 + 12, zy + 18, "放大 150 倍看区间 [1.4138, 1.4170]：", 11.2, ORANGE, weight="600"))

        zy_line = zy + 48.0
        def ZX(val):
            return zx0 + 20 + (val - 1.4138) / (1.4170 - 1.4138) * (zw - 40)

        els.append(f'<line x1="{zx0 + 16}" y1="{zy_line}" x2="{zx0 + zw - 16}" y2="{zy_line}" stroke="{INK}" stroke-width="1.6"/>')
        # x3, x4, x5 and hollow hole at sqrt(2)
        els.append(f'<circle cx="{ZX(17/12):.1f}" cy="{zy_line}" r="4" fill="{BLUE}"/>')
        els.append(txt(ZX(17 / 12) - 4, zy_line - 9, "x₃≈1.4167", 10.8, BLUE, "end", weight="600"))

        els.append(f'<circle cx="{ZX(577/408):.1f}" cy="{zy_line}" r="4" fill="{BLUE}"/>')
        els.append(txt(ZX(577 / 408) + 8, zy_line + 18, "x₄≈1.414216", 10.8, BLUE, "start", weight="600"))

        # Hollow hole at sqrt(2)
        els.append(f'<circle cx="{ZX(s2):.1f}" cy="{zy_line}" r="5.5" fill="#ffffff" stroke="{ORANGE}" stroke-width="2.2"/>')
        els.append(txt(ZX(s2) - 2, zy_line - 10, "√2（无理数空洞）", 10.8, ORANGE, "middle", weight="700"))

        els.append(txt(394, 303, "哪怕先不知道 √2 是谁，只要项与项彼此无限贴近，就叫【柯西列】；", 11.2, BODY))
        els.append(txt(394, 322, "把所有这类“分数空洞”全部填实，有理数就升级成了完备的【实数】！", 11.2, GREEN, weight="600"))

        return figure(
            356,
            "求根号 2 的长方形取平均法与柯西列数轴放大图",
            "左图展示面积为2的长方形两边取平均一步步逼近正方形，给出x1到x4的精确分数；右图在数轴上放大150倍展示分数项挤向根号2处的有理数空洞。",
            els,
        )

    def contour_integral(a, radius=1.0, n=4000):
        total = 0
        for k in range(n):
            t = 2 * math.pi * k / n
            z = radius * cmath.exp(1j * t)
            dz = 1j * z * (2 * math.pi / n)
            total += dz / (z - a)
        return total

    def residue():
        inside, outside = 0.25 + 0.15j, 1.55 + 0j
        v_in, v_out = contour_integral(inside), contour_integral(outside)
        assert abs(v_in - 2j * math.pi) < 1e-9
        assert abs(v_out) < 1e-9
        # Verify max swing angle for outside = 1.55: asin(1 / 1.55) ≈ 40.18 deg, returns to 0!
        max_swing = math.degrees(math.asin(1.0 / outside.real))
        assert 39.0 < max_swing < 41.5

        els = header(
            "围线积分 ∮ dz/(z − a) 为什么只看“圈里还是圈外”？用视线转角一眼看懂！",
            "把奇点 a 当作观察者，z 是沿蓝圈逆时针跑的人。dz/(z−a) 累加的虚部，恰好是“观察者转头盯住人”扫过的净角度！",
        )

        # Left panel: a inside -> full 360 deg = 2pi rad turn!
        els.append(card(20, 62, 352, 286))
        els.append(txt(36, 84, "① 奇点 a 在圈内：脖子跟着转满整整一圈（+360°）", 12.6, INK, weight="600"))
        cx1, cy1, r = 196.0, 198.0, 78.0
        ax1, ay1 = cx1 + inside.real * r, cy1 - inside.imag * r
        els.append(f'<circle cx="{cx1}" cy="{cy1}" r="{r}" fill="{BLUE_SOFT}" fill-opacity="0.48" stroke="{BLUE}" stroke-width="1.9"/>')
        # CCW arrow on top of circle
        els.append(f'<path d="M{cx1 + 8},{cy1 - r} L{cx1 - 2},{cy1 - r}" fill="none" stroke="{BLUE}" stroke-width="2" marker-end="url(#arr-blue)"/>')
        # 4 sight-lines from a to walkers on circle
        for deg_w in (15, 105, 195, 285):
            rad_w = math.radians(deg_w)
            wx, wy = cx1 + r * math.cos(rad_w), cy1 - r * math.sin(rad_w)
            els.append(f'<line x1="{ax1:.1f}" y1="{ay1:.1f}" x2="{wx:.1f}" y2="{wy:.1f}" stroke="{ORANGE}" stroke-width="1.2" stroke-dasharray="3 3"/>')
            els.append(f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="3.2" fill="{BLUE}"/>')
        # Small full-turn arc around a
        els.append(
            f'<path d="M{ax1 + 20:.1f},{ay1:.1f} A20,20 0 1,0 {ax1 + 19.2:.1f},{ay1 + 5.5:.1f}" '
            f'fill="none" stroke="{ORANGE}" stroke-width="1.6" marker-end="url(#arr-orange)"/>'
        )
        els.append(f'<circle cx="{ax1:.1f}" cy="{ay1:.1f}" r="4.8" fill="{ORANGE}"/>')
        els.append(txt(ax1 - 6, ay1 + 16, "a", 12.5, ORANGE, "end", weight="700", halo=True))
        els.append(txt(ax1 + 25, ay1 - 8, "净转 +2π", 11, ORANGE, weight="700", halo=True))
        els.append(txt(36, 300, "跑完一圈回到起点：距离 ln r 抵消为 0，角度净增 2π 弧度", 11.2, BODY))
        els.append(pill(36, 314, "∮ dz/(z − a) = 0 + i · (2π) = 2πi（与圈的形状无关！）", fg=ORANGE, bg=ORANGE_SOFT, w=320, h=22, size=11.2))

        # Right panel: a outside -> swings left +40 deg then right -40 deg = 0 net turn!
        els.append(card(388, 62, 352, 286))
        els.append(txt(404, 84, "② 奇点 a 在圈外：歪头过去又摆回来，净转角 = 0°", 12.6, INK, weight="600"))
        cx2, cy2, r2 = 508.0, 198.0, 70.0
        ax2, ay2 = cx2 + outside.real * r2, cy2
        els.append(f'<circle cx="{cx2}" cy="{cy2}" r="{r2}" fill="{BLUE_SOFT}" fill-opacity="0.48" stroke="{BLUE}" stroke-width="1.9"/>')
        els.append(f'<path d="M{cx2 + 8},{cy2 - r2} L{cx2 - 2},{cy2 - r2}" fill="none" stroke="{BLUE}" stroke-width="2" marker-end="url(#arr-blue)"/>')

        # Upper and lower tangent sightlines from outside point a!
        sin_a = r2 / (ax2 - cx2)
        cos_a = math.sqrt(1 - sin_a * sin_a)
        # Tangent points on circle: cx2 + r2*sin_a, cy2 +- r2*cos_a
        tx = cx2 + r2 * sin_a
        ty_top = cy2 - r2 * cos_a
        ty_bot = cy2 + r2 * cos_a
        els.append(f'<line x1="{ax2:.1f}" y1="{ay2:.1f}" x2="{tx:.1f}" y2="{ty_top:.1f}" stroke="{GREEN}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        els.append(f'<line x1="{ax2:.1f}" y1="{ay2:.1f}" x2="{tx:.1f}" y2="{ty_bot:.1f}" stroke="{GREEN}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        els.append(f'<line x1="{ax2:.1f}" y1="{ay2:.1f}" x2="{cx2 - r2:.1f}" y2="{cy2:.1f}" stroke="{HAIRLINE}" stroke-width="1.1"/>')
        # Wedge arc near ax2 showing +40 deg / -40 deg cancel
        arc_r = 38.0
        els.append(
            f'<path d="M{ax2 - arc_r * cos_a:.1f},{ay2 - arc_r * sin_a:.1f} '
            f'A{arc_r},{arc_r} 0 0,0 {ax2 - arc_r * cos_a:.1f},{ay2 + arc_r * sin_a:.1f}" '
            f'fill="none" stroke="{GREEN}" stroke-width="1.6"/>'
        )
        els.append(txt(ax2 - 46, ay2 - 18, f"+{max_swing:.0f}°", 10.8, GREEN, "end", weight="600", halo=True))
        els.append(txt(ax2 - 46, ay2 + 26, f"−{max_swing:.0f}°", 10.8, GREEN, "end", weight="600", halo=True))
        els.append(f'<circle cx="{ax2:.1f}" cy="{ay2:.1f}" r="4.8" fill="{ORANGE}"/>')
        els.append(txt(ax2 + 9, ay2 + 5, "a（圈外）", 12, ORANGE, weight="700", halo=True))

        els.append(txt(404, 300, f"视线最多偏转 ±{max_swing:.0f}° 就折返，走满一圈净转角严格为 0", 11.2, BODY))
        els.append(pill(404, 314, "∮ dz/(z − a) = 0（圈外奇点对围线积分零贡献！）", fg=GREEN, bg=GREEN_SOFT, w=320, h=22, size=11.2))

        return figure(
            364,
            "柯西围线积分与留数的视线转角直觉",
            "左图奇点a在圆内，观察视线随逆时针路径转满一圈净增2π弧度，积分为2πi；右图奇点a在圆外，视线上下摆动约40度后回到原方向，净转角为0，积分为0。",
            els,
        )

    def main():
        OUT.mkdir(parents=True, exist_ok=True)
        for name, content in (
            ("calculus-crisis", calculus_crisis()),
            ("cauchy-sequence", sequence()),
            ("residue-circle", residue()),
        ):
            (OUT / f"{name}.svg").write_text(content, encoding="utf-8")
            print(f"Wrote {name}.svg")
        _build_cauchy_extensions()

    main()


@register("variations", "变分法：泛函扰动、折射驻值、悬链约束与作用量", "geometry_analysis")
def build_variations():
    INK, BLUE, RED, GOLD = K_INK, K_BLUE, K_RED, K_GOLD

    dot, line, panel, path, text = k_dot, k_line, k_panel, k_path, k_text

    save = k_save

    OUT = REPO_ROOT / "assets" / "images" / "variations"

    C = 299792458.0

    def write(name, height, title, description, body, css=""):
        save(name, height, title, description, body, css, output_directory=OUT)

    def heading(number, value):
        return text(36, 48, f"{number} {value}", 29)

    def rows(x, y, values, size=23, step=43, color=INK):
        return "".join(text(x, y+i*step, value, size, color) for i, value in enumerate(values))

    def integrate(f, a=0.0, b=1.0, count=8192):
        assert count % 2 == 0
        h = (b-a)/count
        return h/3 * (f(a)+f(b)+4*sum(f(a+i*h) for i in range(1, count, 2)) +
                      2*sum(f(a+i*h) for i in range(2, count, 2)))

    def slope_score(amplitude):
        return 1+math.pi**2*amplitude**2/2

    def curve_length(amplitude):
        return integrate(lambda x: math.sqrt(1+(1+amplitude*math.pi*math.cos(math.pi*x))**2))

    def route(amplitude, ox=160, oy=855, scale=300):
        return [(ox+scale*x, oy-scale*(x+amplitude*math.sin(math.pi*x)))
                for x in [i/160 for i in range(161)]]

    def functions():
        body = heading("①", "函数看一个值，泛函评整条曲线")
        body += panel(76, 365) + text(48, 116, "函数：给 x = 0.5，算 f(x) = x² = 0.25", 24)
        body += line(100, 345, 650, 345, INK, arrow=True)
        body += line(100, 345, 100, 145, INK, arrow=True)
        body += text(651, 379, "x", 23) + text(73, 154, "y", 23)
        body += path([(100+520*x, 345-200*x*x) for x in [i/160 for i in range(161)]])
        body += line(360, 345, 360, 295, GOLD, True)
        body += line(100, 295, 360, 295, GOLD, True) + dot(360, 295, 8, BLUE)
        body += text(360, 378, "0.5", 22, INK, "middle") + text(48, 301, "0.25", 21)
        body += text(48, 416, "你得到的是曲线上的一个数值，不是整条线的评分。", 22)
        body += panel(461, 482) + text(48, 503, "泛函：给整条 y(x)，算全程长度 ℓ[y]", 24)
        for amplitude, color, dashed in [(0.2, GOLD, True), (-0.2, RED, True), (0, BLUE, False)]:
            body += path(route(amplitude), color, 3, dashed)
        body += dot(160, 855, 8, INK) + dot(460, 555, 8, INK)
        body += text(124, 885, "A", 24) + text(471, 555, "B", 24)
        body += rows(478, 613, ["直线", "ℓ ≈ 1.414"], 22, 34, BLUE)
        body += rows(478, 720, ["弯曲候选", "ℓ ≈ 1.451"], 22, 34, GOLD)
        body += text(48, 921, "两条弯曲候选等长；此处横纵等比例，数值无量纲。", 22)
        write("function-and-functional.svg", 975, "函数的单点值与泛函的整条曲线评分",
              "上图函数x平方在x零点五的值为零点二五。下图固定端点的直线与正负正弦扰动，弧长分别为根号二和约一点四五一；曲线等比例绘制。", body)

    def perturbation_coordinates(amplitude):
        return route(amplitude, oy=745)

    def perturbation_d(amplitude):
        return "M"+" L".join(f"{x:.6f},{y:.6f}" for x, y in perturbation_coordinates(amplitude))

    def perturbation_amplitude(time_ms):
        if time_ms <= 1500:
            return 0.2*time_ms/1500
        if time_ms <= 3500:
            return 0.2-0.4*(time_ms-1500)/2000
        return -0.2+0.2*(time_ms-3500)/1500

    def perturbation():
        body = heading("②", "ε 控制幅度，η 决定改动的形状")
        body += panel(76, 280) + rows(48, 115, ["先选 η(x) = sin(πx)：中间鼓起、两端为零。", "再用一个小数 ε，把这份改动加到整条基线上。"], 23, 38)
        body += line(100, 275, 650, 275, INK, arrow=True)
        body += path([(100+520*x, 275-100*math.sin(math.pi*x))
                      for x in [i/160 for i in range(161)]], GOLD)
        body += dot(100, 275, 6, INK) + dot(620, 275, 6, INK)
        body += text(100, 306, "0", 21, INK, "middle") + text(620, 306, "1", 21, INK, "middle")
        body += text(48, 343, "η(0) = η(1) = 0 → 无论怎样改变 ε，端点都不动。", 22)
        body += panel(376, 470) + text(48, 415, "基线 y(x) = x；候选 yε(x) = x + ε sin(πx)", 23)
        for a, color in [(0.2, GOLD), (-0.2, RED), (0, "#a2b4c2")]:
            body += path(perturbation_coordinates(a), color, 2, True)
        body += f'<path class="perturb-curve" d="{perturbation_d(0)}" stroke="{BLUE}" stroke-width="4" fill="none"/>'
        body += f'<circle class="perturb-point" data-perturb-point="midpoint" cx="310" cy="595" r="8" fill="{BLUE}"/>'
        body += dot(160, 745, 8, INK) + dot(460, 445, 8, INK)
        body += text(130, 782, "A", 24) + text(481, 452, "B", 24)
        body += text(492, 532, "ε = +0.2", 23, GOLD)
        body += text(492, 589, "Δy = εη", 23)
        body += text(492, 644, "ε = 0", 23, BLUE)
        body += text(492, 710, "ε = −0.2", 23, RED)
        body += text(48, 819, "只在演示函数家族的变化，不是物体沿线运动。", 23)
        keyframes = [(0, 0), (30, 0.2), (70, -0.2), (100, 0)]
        css = '.perturb-curve{d:path("'+perturbation_d(0)+'");animation:curve-family 5s linear 1 both}'
        css += "@keyframes curve-family{"+''.join(
            f'{p}%{{d:path("{perturbation_d(a)}")}}' for p, a in keyframes)+"}"
        css += ".perturb-point{transform:translateY(0px);animation:curve-point 5s linear 1 both}"
        css += "@keyframes curve-point{"+''.join(f"{p}%{{transform:translateY({-300*a:.6f}px)}}" for p, a in keyframes)+"}"
        css += "@media(prefers-reduced-motion:reduce){.perturb-curve,.perturb-point{animation:none}}"
        for a in [0, 0.2, -0.2]:
            points = perturbation_coordinates(a)
            assert math.dist(points[0], (160, 745)) < 1e-12
            assert math.dist(points[-1], (460, 445)) < 1e-12
        write("perturb-a-curve.svg", 877, "固定端点的正弦小扰动家族",
              "先展示扰动形状sinπx，再将幅度从零变为正零点二、负零点二、最后回零，按统一线性参数改变整条曲线。两端始终固定，静态候选始终完整，减少动态效果保留最终基线和比较曲线。", body, css)

    def score():
        body = heading("③", "把整条线的评分，暂时变成 ε 的函数")
        body += panel(76, 359) + rows(48, 115, ["基线 y = x，评分 J[y] = ∫₀¹(y′)² dx", "φ(ε) = 1 + π²ε²/2；φ′(0) = 0"], 23, 38)
        body += line(120, 355, 635, 355, INK, arrow=True) + line(120, 355, 120, 195, INK, arrow=True)
        body += text(48, 214, "J − 1", 22) + text(643, 363, "ε", 24)
        body += path([(360+700*e, 355-200*(slope_score(e)-1))
                      for e in [-0.3+0.6*i/200 for i in range(201)]], BLUE)
        body += dot(360, 355, 8, BLUE) + text(360, 389, "0", 22, INK, "middle")
        body += text(402, 235, "这里斜率为 0", 23, BLUE)
        body += text(48, 425, "一阶变化为零；J 本身却等于 1，不是 0。", 22)
        body += panel(455, 386) + rows(48, 494, ["换成弯曲基线：y = x + 0.2 sin(πx)", "φ(ε) = 1 + π²(0.2 + ε)²/2"], 23, 38)
        body += line(140, 720, 641, 720, INK, arrow=True) + line(140, 720, 140, 568, INK, arrow=True)
        body += text(48, 593, "J − 1", 22) + text(649, 728, "ε", 24)
        body += path([(495+1100*e, 720-200*(slope_score(0.2+e)-1))
                      for e in [-0.3+0.4*i/200 for i in range(201)]], RED)
        body += dot(495, 720-200*(slope_score(0.2)-1), 8, RED)
        body += dot(275, 720, 7, GOLD)
        body += text(495, 753, "0", 22, INK, "middle") + text(275, 753, "−0.2", 22, INK, "middle")
        body += text(386, 597, "φ′(0) ≈ 1.974 > 0", 23, RED)
        body += text(48, 809, "稍取 ε < 0 就能降分：弯曲基线还没有驻定。", 22)
        write("score-and-first-variation.svg", 872, "直线与弯曲基线的第一变分比较",
              "无量纲坡度平方积分评分。直线沿正弦方向的评分为1加π平方ε平方除2，导数在零处为零；弯曲基线的导数为约一点九七四。两个图各标J减1，横轴为扰动幅度。", body)

    def local_bump(x):
        z = (x-0.5)/0.2
        return 0.1*(1-z*z)**3 if abs(z) < 1 else 0.0

    def residual(x):
        return 0.4*math.pi**2*math.sin(math.pi*x)

    LOCAL_VARIATION = integrate(lambda x: residual(x)*local_bump(x))

    def local():
        body = heading("④", "为什么“所有扰动”会逼出局部方程？")
        charts = [
            (76, "① 弯曲基线的残差 R(x) = −2y″(x)", residual, residual(0.5), RED),
            (366, "② 挑一个只在中间起作用的扰动 η(x)", local_bump, 0.1, BLUE),
            (656, "③ 相乘后积分：正面积，不可能等于零", lambda x: residual(x)*local_bump(x), residual(0.5)*0.1, GOLD),
        ]
        for y, title, f, peak, color in charts:
            body += panel(y, 270) + text(48, y+40, title, 23)
            baseline = y+224
            points = [(100+520*x, baseline-110*f(x)/peak)
                      for x in [i/400 for i in range(401)]]
            if y == 656:
                body += '<path d="M100,'+str(baseline)+" L"+" L".join(f"{x:.6f},{v:.6f}" for x, v in points)+f' L620,{baseline} Z" fill="{GOLD}" fill-opacity=".18"/>'
            body += line(100, baseline, 650, baseline, INK, arrow=True) + path(points, color)
            body += text(100, baseline+27, "0", 21, INK, "middle")
            body += text(620, baseline+27, "1", 21, INK, "middle")
            body += text(486, y+102, f"最大 {peak:.3f}", 22, color)
        body += rows(36, 972, [f"本例 δJ = ∫Rη dx ≈ {LOCAL_VARIATION:.6f} > 0。", "三幅纵轴分别缩放；面积数值按实际公式积分。"], 22, 37)
        assert abs(LOCAL_VARIATION-integrate(lambda x: residual(x)*local_bump(x), count=16384)) < 1e-12
        assert LOCAL_VARIATION > 0
        write("local-bump.svg", 1033, "局部扰动与变分基本引理的直观解释",
              "残差对应y为x加零点二sinπx。选择支撑在零点三到零点七间、峰值零点一的二次连续可导紧支撑扰动，相乘积分约零点零七零六二。三图纵轴独立归一到同样高度，只比较符号，实际积分由原值计算。", body)

    def boundaries():
        body = heading("⑤", "同一个内部方程，边界可以改掉答案")
        body += panel(76, 375) + rows(48, 115, ["最短曲线问题：A = (0,0)，B = (1,1) 都固定。", "允许改中间，不允许把 B 挪走。"], 23, 39)
        body += line(220, 380, 420, 180, BLUE) + dot(220, 380, 8, INK) + dot(420, 180, 8, INK)
        body += text(182, 410, "A", 25) + text(447, 183, "B", 25)
        body += text(468, 290, "最佳：y = x", 23, BLUE)
        body += panel(471, 390) + rows(48, 510, ["现在只固定终点横坐标 x = 1，纵坐标可以滑动。", "A 仍固定；同样是在找最短曲线。"], 23, 39)
        body += line(220, 755, 420, 555, "#aab9c6", True)
        body += line(220, 755, 420, 655, "#aab9c6", True)
        body += line(420, 555, 420, 755, "#aab9c6", True)
        body += line(220, 755, 420, 755, BLUE)
        body += dot(220, 755, 8, INK) + dot(420, 755, 8, BLUE)
        body += line(450, 622, 450, 709, RED, arrow=True)
        body += text(478, 650, "末端可以滑", 23, RED)
        body += text(186, 795, "A", 25) + text(428, 795, "C", 25)
        body += text(48, 838, "最佳到 C：y = 0，末端与竖直边界垂直。", 23, BLUE)
        body += panel(881, 155)
        body += rows(48, 925, ["欧拉—拉格朗日方程管内部。", "边界项与端点条件，决定你到底在解哪道题。"], 23, 50)
        assert math.dist((0, 0), (1, 1)) == math.sqrt(2)
        assert math.dist((0, 0), (1, 0)) == 1
        write("fixed-and-free-endpoints.svg", 1067, "固定终点与竖直边界上自由终点的最短路径",
              "上图固定两点最短线为斜率一的直线，下图末端只固定横坐标一，纵坐标可变，最短线为水平线并垂直于竖直边界。两图均等比例。", body)

    def optical_time(u):
        return (math.sqrt(1+u*u)+1.5*math.sqrt(1+(1-u)**2))/C

    def refraction_crossing():
        lo, hi = 0, 1
        for _ in range(80):
            u = (lo+hi)/2
            derivative = u/math.sqrt(1+u*u)-1.5*(1-u)/math.sqrt(1+(1-u)**2)
            if derivative > 0:
                hi = u
            else:
                lo = u
        return (lo+hi)/2

    def optics():
        u = refraction_crossing()
        t1, t2 = math.atan(u), math.atan(1-u)
        assert abs(math.sin(t1)-1.5*math.sin(t2)) < 1e-14
        assert optical_time(u) < min(optical_time(0), optical_time(0.5), optical_time(1))
        assert math.sqrt(1+u*u)+math.sqrt(1+(1-u)**2) > math.sqrt(5)
        body = heading("⑥", "光为什么在界面处拐弯？")
        body += panel(76, 760) + text(48, 116, "A = (0,1) 米，B = (1,−1) 米；界面在 y = 0", 23)
        body += text(48, 155, "理想均匀、无色散介质；图中横纵等比例。", 23)
        body += '<rect x="26" y="175" width="668" height="295" fill="#edf5f9"/>'
        body += '<rect x="26" y="470" width="668" height="290" fill="#fff6e6"/>'
        a, b, p = (180, 230), (420, 710), (180+240*u, 470)
        body += path([a, (180, 470), b], "#a4b5c3", 2, True)
        body += path([a, b], GOLD, 2, True)
        body += line(48, 470, 672, 470, INK)
        body += line(p[0], 262, p[0], 690, "#869aaa", True)
        body += path([a, p, b], BLUE, 4)
        for point in [a, b, p]:
            body += dot(*point, 8, BLUE)
        body += text(142, 225, "A", 25) + text(445, 719, "B", 25)
        body += text(478, 334, "介质 1：n₁ = 1", 23)
        body += text(478, 592, "介质 2：n₂ = 1.5", 23)
        body += text(48, 393, "几何直线", 23, GOLD)
        body += text(381, 445, f"交点 u = {u:.3f}", 22)
        body += path([(p[0]-60*math.sin(t1*i/60), p[1]-60*math.cos(t1*i/60)) for i in range(61)], GOLD)
        body += path([(p[0]+60*math.sin(t2*i/60), p[1]+60*math.cos(t2*i/60)) for i in range(61)], RED)
        body += text(289, 377, "θ₁", 25, GOLD) + text(370, 552, "θ₂", 25, RED)
        body += text(48, 805, f"入射 {math.degrees(t1):.3f}°，折射 {math.degrees(t2):.3f}°；都对法线量。", 23)
        body += panel(856, 240) + text(48, 897, "各候选的两段时间相加：距离 ÷ 各段速度", 23)
        body += text(48, 941, f"交点 u = 0：{optical_time(0)*1e9:.3f} 纳秒", 23)
        body += text(48, 982, f"几何直线 u = 0.5：{optical_time(0.5)*1e9:.3f} 纳秒", 23, GOLD)
        body += text(48, 1023, f"交点 u = {u:.3f}：{optical_time(u)*1e9:.3f} 纳秒", 23, BLUE)
        body += text(48, 1066, "本例时间函数严格凸，驻定点确实是唯一最小。", 22)
        write("refraction-time.svg", 1127, "变动折射交点得到斯涅尔定律",
              "均匀非色散介质折射率一和一点五，固定两端距界面一米。最短时间交点约零点六二三二；金虚线为交点零点五的几何最短直线，用时却更多。蓝线角度验证斯涅尔定律，灰线为零交点候选；三线不是同时存在的折射光线。", body)

    def chain():
        height = math.cosh(1)-1
        length = 2*math.sinh(1)
        deeper_length = math.sqrt(5)+math.asinh(2)/2
        body = heading("⑦", "链子不能一边比较，一边偷偷变长")
        body += panel(76, 530) + rows(48, 116, ["固定两端 x = ±1 米，支点等高；均匀柔链。", f"固定总长 {length:.6f} 米，只受自身重力。"], 23, 38)
        for f, color, dashed in [
            (lambda x: height, "#92a7b7", True),
            (lambda x: math.cosh(x)-1, BLUE, False),
            (lambda x: height-(1-x*x), RED, True),
        ]:
            points = [(360+260*x, 365-250*f(x)) for x in [-1+2*i/240 for i in range(241)]]
            body += path(points, color, 3, dashed)
            assert abs(f(-1)-height) < 1e-14 and abs(f(1)-height) < 1e-14
        for x in [100, 620]:
            body += dot(x, 365-250*height, 8, INK)
        body += text(240, 209, "支点高度固定", 23)
        body += dot(360, 365, 7, BLUE) + text(280, 410, "悬链线最低点", 22, BLUE)
        body += text(449, 509, "更深的候选", 22, RED)
        body += text(48, 575, "图为受力形状比较，不是链条下落动画；纵向略缩放。", 22)
        body += panel(626, 245)
        body += rows(48, 667, ["直线：长 2.000 米，不满足给定链长。"], 23, color=INK)
        body += text(48, 716, "悬链线：长 2.350 米，满足约束。", 23, BLUE)
        body += text(48, 765, f"更深抛物线：长 {deeper_length:.3f} 米，链不够长。", 23, RED)
        body += text(48, 835, "要找的是：在同样链长的允许形状中，势能最低。", 22)
        assert abs(integrate(lambda x: math.cosh(x), -1, 1)-length) < 1e-12
        assert abs(integrate(lambda x: math.sqrt(1+4*x*x), -1, 1)-deeper_length) < 1e-12
        write("chain-length-constraint.svg", 903, "悬链线势能比较必须保持链长不变",
              "支点横距两米、总长二点三五零四零二米。直线长两米，构造的更深抛物线长二点九五七八八六米，都不满足固定链长。蓝线为a等于一米的悬链线；纵横缩放比为250比260。", body)

    def motion():
        g, m, epsilon = 9.81, 1, 0.4
        def lagrangian(t, amplitude):
            q = g*t*t/2+amplitude*math.sin(math.pi*t)
            v = g*t+amplitude*math.pi*math.cos(math.pi*t)
            return m*v*v/2+m*g*q

        for e in [-epsilon, epsilon]:
            assert abs(integrate(lambda t: lagrangian(t, e)-lagrangian(t, 0))-m*e*e*math.pi**2/4) < 1e-11
        body = heading("⑧", "同一套变分运算，换成时间就管运动")
        body += panel(76, 245) + rows(48, 117, [
            "形状问题：输入 y(x)，比较 J[y] = ∫F dx。",
            "动力学：输入 q(t)，比较 S[q] = ∫L dt。",
            "变的是整段函数；换的是变量和实际的评分规则。",
            "L = K − U，不是只比较势能 U。"], 23, 47)
        body += panel(341, 415) + rows(48, 380, ["例：向下为正的自由落体，从静止释放。", "一秒后到 q = 4.905 米；比较固定两端的候选。"], 23, 38)
        body += line(100, 670, 638, 670, INK, arrow=True) + line(100, 670, 100, 437, INK, arrow=True)
        body += text(648, 678, "t", 24) + text(65, 459, "q", 24)
        for e, color, dashed in [(epsilon, GOLD, True), (0, BLUE, False)]:
            points = [(100+520*t, 670-45*(g*t*t/2+e*math.sin(math.pi*t))) for t in [i/240 for i in range(241)]]
            body += path(points, color, 3, dashed)
        body += dot(100, 670, 7, INK) + dot(620, 670-45*g/2, 7, INK)
        body += text(100, 702, "0", 21, INK, "middle") + text(620, 702, "1 秒", 21, INK, "middle")
        body += text(48, 737, "这是时间—位移图，不是球在空间里向上爬的路线。", 22)
        body += panel(776, 244)
        body += rows(48, 816, [
            "真实曲线：q(t) = gt²/2；金虚线只是候选。",
            "候选不必满足牛顿定律，否则根本无从比较。",
            "运算得到 d(∂L/∂q̇)/dt − ∂L/∂q = 0。",
            "重力模型给出 q̈ = g，正是同一条运动规律。"], 23, 49)
        write("variation-to-mechanics.svg", 1051, "空间函数变分与时间运动函数变分的同一结构",
              "区分形状的空间积分与动力学作用量时间积分。自由落体以向下位移为正，g九点八一，固定零与一秒端点；真实曲线为二分之一gt平方，候选加零点四sinπt。图是位移时间坐标，不是空间轨迹。", body)

    def main():
        OUT.mkdir(parents=True, exist_ok=True)
        for amplitude in [-0.2, 0, 0.2]:
            numerical = integrate(lambda x: (1+amplitude*math.pi*math.cos(math.pi*x))**2)
            assert abs(numerical-slope_score(amplitude)) < 1e-12
        assert abs(curve_length(0)-math.sqrt(2)) < 1e-12
        assert abs(curve_length(0.2)-curve_length(-0.2)) < 1e-12
        assert abs(math.pi**2*0.2-1.973920880217872) < 1e-14
        for generate in [functions, perturbation, score, local, boundaries, optics, chain, motion]:
            generate()
        print("Generated 8 original diagrams and one one-shot illustration; variational assertions passed.")

    main()


@register("fourier", "傅里叶分析：热收支、模态叠加、衰减与采样边界", "geometry_analysis")
def build_fourier():
    INK, BLUE, RED, GOLD = K_INK, K_BLUE, K_RED, K_GOLD

    dot, line, panel, path, text = k_dot, k_line, k_panel, k_path, k_text

    save = k_save

    OUT = REPO_ROOT / "assets" / "images" / "fourier"

    TAU = 2*math.pi

    GRAY = "#7b8fa0"

    def rows(x, y, values, size=23, step=38, color=INK):
        return "".join(text(x, y+i*step, value, size, color) for i,value in enumerate(values))

    def heading(number, title):
        return text(36, 49, f"{number} {title}", 28)

    def write(name, height, title, description, body):
        save(name,height,title,description,body,output_directory=OUT)

    def graph(y, fn, scale=55, offset=0, color=BLUE, dash=False, count=1024):
        return path([(92+536*j/count, y-scale*(fn(j/count)-offset)) for j in range(count+1)], color, 3, dash)

    def axes(y, label="位置 x：0 → 1 m"):
        return line(88,y,634,y,GRAY,True)+text(92,y+97,label,21)

    def heat(x,t):
        return 50+20*math.exp(-.01*TAU**2*t)*math.cos(TAU*x)+10*math.exp(-.01*(3*TAU)**2*t)*math.cos(3*TAU*x)

    def amplitude(samples):
        n=len(samples)
        return [abs(sum(v*complex(math.cos(-TAU*k*j/n),math.sin(-TAU*k*j/n)) for j,v in enumerate(samples)))/n*(1 if k in (0,n//2) else 2) for k in range(n//2+1)]

    def history():
        body=heading("①","从研究热，到研究各种变化")
        for i,(year,title,detail) in enumerate([
            ("1768","出生于欧塞尔","后来经历教学、远征与行政工作。"),
            ("1795","在巴黎师范学校学习","听过拉格朗日、拉普拉斯与蒙日的课。"),
            ("1807","报告固体中的热传播研究","三角级数与推导的严密性引发争论。"),
            ("1811","扩充论文参加热传播竞赛","获奖肯定与对论证的保留意见并存。"),
            ("1822","《热的解析理论》出版","系统讨论热传播及三角级数方法。"),
        ]):
            y=86+i*125
            body+=panel(y,109)+text(48,y+35,year,25,BLUE)+text(220,y+35,title,24)+text(48,y+82,detail,23)
        body+=rows(36,768,["现代傅里叶分析经过许多人的后续完善。","不是“一个人一次写出了今天所有频谱算法”。"])
        write("history.svg",860,"傅里叶的学习经历与热理论发展路标","1795年学习、1807年报告、1811年参赛与1822年专著出版是不同阶段；现代傅里叶分析由后人持续发展。",body)

    def heat_balance():
        body=heading("②","一小段升温，还是降温？看收支")
        body+=rows(36,96,["等间距、同材料、同截面；三处温度：80、60、20 ℃。","只看中间小段：左边流入，右边流出。"])
        body+=panel(179,284)
        for x,value in [(90,80),(290,60),(490,20)]:
            body+=f'<rect x="{x}" y="245" width="140" height="102" fill="#e1edf4" stroke="{INK}" stroke-width="2"/>'
            body+=text(x+70,307,f"{value} ℃",28,INK,"middle")
        body+=line(230,296,282,296,RED,arrow=True)+line(430,296,482,296,RED,arrow=True)
        body+=text(250,220,"流入",24,RED,"middle")+text(450,220,"流出",24,RED,"middle")
        body+=text(48,414,"左温差 20；右温差 40 → 流出更多，中间降温。",23)
        body+=panel(498,266)
        body+=rows(48,545,["① 温度向右下降，热流朝右。","② 傅里叶定律：热流密度 = −导热率 × 温度梯度。","③ 能量守恒：积累 = 流入 − 流出。","合起来：温度随时间的变化，由空间弯曲程度决定。"],23,52)
        body+=rows(36,817,["箭头只标方向，不按长度表示热流大小。","这是一维局部收支示意；热传导定律不是波分解公式。"],22)
        assert 80-2*60+20<0
        write("heat-balance.svg",919,"由傅里叶导热定律和能量守恒理解温度变化","等间距的80、60、20摄氏度三处，右侧温度差大于左侧，流出更多，中段降温。箭头仅示意方向。",body)

    def modes():
        body=heading("③","复杂形状，先试着拆成简单波")
        body+=rows(36,95,["把周长 1 m 的细环展开；两端其实是同一点。","这里只选两种空间波，温度单位 ℃。"])
        for y,title,fn,offset,color in [
            (180,"① 一圈一次起伏：20 cos(2πx)",lambda x:20*math.cos(TAU*x),0,BLUE),
            (471,"② 一圈三次起伏：10 cos(6πx)",lambda x:10*math.cos(3*TAU*x),0,RED),
            (762,"③ 50 + ① + ②：初始温度",lambda x:heat(x,0),50,INK),
        ]:
            body+=panel(y,260)+text(48,y+40,title,24,color)
            body+=graph(y+147,fn,2.1,offset,color)+axes(y+147)
            body+=text(650,y+155,str(offset),22,GRAY)
        body+=rows(36,1075,["①②表示相对平均温度的有正有负的分量。","③才是实际温度；相加不表示热在做机械振动。"],23)
        write("mode-sum.svg",1170,"两种空间余弦温差加上平均温度得到初始温度形状","一阶20摄氏度与三阶10摄氏度的余弦温差相加，再加50摄氏度平均值，得到20到80摄氏度的环上温度。三图使用同一温度比例。",body)

    def decay():
        body=heading("④","细碎起伏先淡去，平均温度留下")
        body+=rows(36,94,["同一个绝热细环：α = 0.01 m²/s，周长 1 m。","这是人为选定参数的模型，不是某种金属的实测。"],23)
        for i,t in enumerate([0,.5,2,10]):
            y=181+i*228
            a=20*math.exp(-.01*TAU**2*t); b=10*math.exp(-.01*(3*TAU)**2*t)
            body+=panel(y,207)+text(48,y+34,f"t = {t:g} s",24,BLUE)
            body+=text(255,y+34,f"振幅：一阶 {a:.3f}；三阶 {b:.3f} ℃",22)
            body+=graph(y+117,lambda x:heat(x,t),2,50)+line(89,y+117,637,y+117,GRAY,True)
            body+=text(645,y+125,"50",21,GRAY)
            body+=text(92,y+188,"x = 0",20)+text(628,y+188,"1 m（接回起点）",20,INK,"end")
        body+=rows(36,1140,["三阶的指数衰减率是一阶的 9 倍。","各图同一比例；均温保持 50 ℃，不是所有温度降到 0。"],23)
        for t in (0,.5,2,10):
            assert abs(sum(heat(j/2048,t) for j in range(2048))/2048-50)<1e-11
        write("heat-decay.svg",1230,"绝热环上温度随时间变平的四个精确快照","温度由一阶与三阶余弦精确解析解计算，时刻0、0.5、2、10秒；三阶衰减率九倍，平均温度保持50摄氏度。",body)

    def orthogonality():
        f=lambda t:math.cos(TAU*8*t)+.5*math.cos(TAU*20*t)
        body=heading("⑤","怎样知道一条波，藏了多少？")
        body+=rows(36,94,["用整整 1 秒观察：g(t) = cos(2π·8t) + ½ cos(2π·20t)。","乘上参考波，再求平均；此处两种频率都走完整周期。"],22)
        for y,title,fn,result,color in [
            (180,"① 原信号：8 Hz 与 20 Hz 相加",f,"",BLUE),
            (463,"② 乘 8 Hz 的余弦",lambda t:f(t)*math.cos(TAU*8*t),"平均 0.500 → 振幅 1.000",RED),
            (746,"③ 乘 20 Hz 的余弦",lambda t:f(t)*math.cos(TAU*20*t),"平均 0.250 → 振幅 0.500",GOLD),
        ]:
            body+=panel(y,254)+text(48,y+37,title,24,color)
            body+=graph(y+125,fn,47,color=color)+line(89,y+125,636,y+125,GRAY,True)
            body+=text(92,y+221,result or "横轴：0 → 1 s；纵轴：信号值（无量纲）。",22)
        body+=rows(36,1060,["不同频率乘积的正负部分，在这段整周期里抵消。","相同余弦平方的平均为 ½，所以这里还要乘 2。"],23)
        for frequency,expected in [(8,.5),(20,.25)]:
            mean=sum(f(j/4096)*math.cos(TAU*frequency*j/4096) for j in range(4096))/4096
            assert math.isclose(mean,expected,abs_tol=1e-12)
        write("frequency-probe.svg",1158,"乘参考余弦并平均提取两个整周期频率的分量","同一信号与8赫兹参考相乘均值0.5，与20赫兹参考相乘均值0.25；还原余弦振幅分别为1与0.5。未知相位时还需要正弦参考。",body)

    def continuous():
        body=heading("⑦","周期变长，频率格点怎样变密？")
        body+=rows(36,94,["用高斯 g(t)=exp(−πt²) 的周期化作例子。","时间、频率分别以 1 s、1 Hz 归一化后写数值。","格点 f=n/P；每项权重=exp(−πf²)/P。"],21,33)
        for i,p in enumerate([1,2,4]):
            y=180+i*264; baseline=y+211
            body+=panel(y,243)+text(48,y+37,f"周期 P = {p} s；频率间距 Δf = {1/p:g} Hz",24,BLUE)
            body+=line(92,baseline,628,baseline,GRAY)
            for n in range(-2*p,2*p+1):
                f=n/p; value=math.exp(-math.pi*f*f)/p; x=360+120*f
                body+=line(x,baseline,x,baseline-155*value,BLUE)+dot(x,baseline-155*value,3,BLUE)
            body+=text(105,baseline+25,"−2",19)+text(355,baseline+25,"0",19)+text(600,baseline+25,"2 Hz",19)
        y=989
        body+=panel(y,266)+text(48,y+38,"连续频率用积分，不再只在离散格点相加。",23)
        body+=path([(120+480*j/800,y+217-155*math.exp(-math.pi*(-2+4*j/800)**2)) for j in range(801)])
        body+=line(115,y+217,610,y+217,GRAY)
        body+=text(110,y+244,"−2",19)+text(355,y+244,"0",19)+text(575,y+244,"2 Hz",19)
        body+=rows(36,1309,["上三图纵轴是单项权重；下图纵轴是频谱密度。","权重里含 Δf；不能把不同纵轴当成同一根柱子的高度。"],22)
        for frequency in (0,.25,.5,1,2):
            steps=8192
            h=16/steps
            integral=sum((1 if j in (0,steps) else 4 if j%2 else 2)*
                         math.exp(-math.pi*(-8+j*h)**2)*math.cos(TAU*frequency*(-8+j*h))
                         for j in range(steps+1))*h/3
            assert math.isclose(integral,math.exp(-math.pi*frequency**2),abs_tol=1e-12)
        write("series-to-transform.svg",1405,"由周期化高斯的离散频率权重理解连续傅里叶积分","周期1、2、4秒的频率间距为1、0.5、0.25赫兹，系数为高斯频谱密度乘频率间距；下方曲线显示频谱密度，不把离散权重与连续密度混为一谈。",body)

    def phase():
        body=heading("⑥","频率和强弱相同，波形仍会不同")
        body+=rows(36,95,["同样的 8 Hz、20 Hz；只改第二项的相位。","记录 1 s，采样率 128 Hz，共 128 点。"],23)
        for y,phi,label,color in [(180,0,"① 第二项相位 0°",BLUE),(461,math.pi/2,"② 第二项相位 90°",RED)]:
            body+=panel(y,253)+text(48,y+37,label,25,color)
            body+=graph(y+136,lambda t:math.cos(TAU*8*t)+.5*math.cos(TAU*20*t+phi),48,color=color)
            body+=line(90,y+136,635,y+136,GRAY,True)+text(92,y+225,"横轴：0 → 1 s",22)
        body+=panel(742,310)+text(48,783,"③ 两组单边振幅相同：8 Hz → 1；20 Hz → 0.5",23)
        body+=line(110,995,626,995,GRAY)
        for f,a in [(8,1),(20,.5)]:
            x=110+20*f
            body+=line(x,995,x,995-155*a,BLUE)+dot(x,995-155*a,5,BLUE)
            body+=text(x,1029,f"{f} Hz",22,INK,"middle")+text(x+14,990-155*a,f"{a:g}",22)
        body+=rows(36,1106,["这是这两组整周期记录的 DFT 单边振幅，不是完整频谱。","要还原原波形，还得保存相位；复数保存两类信息。"],22)
        for phi in (0,math.pi/2):
            a=amplitude([math.cos(TAU*8*j/128)+.5*math.cos(TAU*20*j/128+phi) for j in range(128)])
            assert abs(a[8]-1)<1e-12 and abs(a[20]-.5)<1e-12
        write("phase-matters.svg",1200,"不同相位的信号可以拥有相同的单边振幅","8赫兹与20赫兹两个余弦信号仅改变20赫兹相位，时域波形不同；一秒128点DFT单边振幅仍为1和0.5，说明幅度图不能替代完整复频谱。",body)

    def sampling():
        body=heading("⑧","采样不够快，快波会冒充慢波")
        body+=rows(36,95,["每秒只取 64 个样本：8 Hz 与 56 Hz 余弦可完全混淆。","下图只放大 0 → 0.125 s；圆点是共同样本。"],23)
        body+=panel(181,330)
        for f,color,dash in [(56,RED,True),(8,BLUE,False)]:
            body+=graph(337,lambda u:math.cos(TAU*f*.125*u),85,color=color,dash=dash,count=1600)
        for j in range(9):
            x=92+536*j/8;y=337-85*math.cos(TAU*8*j/64)
            body+=dot(x,y,6,INK)
            assert abs(math.cos(TAU*8*j/64)-math.cos(TAU*56*j/64))<1e-12
        body+=text(92,480,"实线 8 Hz；虚线 56 Hz；圆点无法区分它们。",23)
        body+=panel(550,250)+rows(48,594,["① 快波可以落在同一串样本上：这是混叠。","② 还原带限信号，需要足够采样率及相应条件。","③ 有限记录还有限制：1 s 的 DFT 格点间距为 1 Hz。","多补几个零，不会凭空延长真实观察时间。"],22,49)
        body+=rows(36,856,["这里没有把 56 Hz 降成 8 Hz；是采样信息分不出。","傅里叶分析不是凭空补回未测到的信息。"],23)
        write("sampling-limits.svg",954,"64赫兹采样下8赫兹和56赫兹余弦的混叠","两条连续余弦在每1/64秒的采样点上相等；图放大首0.125秒，共九个采样点。采样率、观察时长和DFT格点都限制分析。",body)

    def main():
        OUT.mkdir(parents=True,exist_ok=True)
        for draw in (history,heat_balance,modes,decay,orthogonality,continuous,phase,sampling):
            draw()
        print("Generated eight original Fourier figures; verified means, coefficients, phase amplitudes and alias samples.")

    main()


@register("bernoulli", "伯努利家族：家谱、等角螺线、大数定律与流体能量", "geometry_analysis")
def build_bernoulli():
    INK, MUTED, BLUE, ORANGE = K_INK, K_MUTED, K_BLUE, K_ORANGE

    text, document = k_text, b_document

    OUT = REPO_ROOT / "assets" / "images" / "bernoulli"

    def node(x, y, name, dates, number=None):
        width = 684 - x
        color = BLUE if number else "#8798a6"
        heading = f"{number} {name}" if number else name
        return [
            f'<rect x="{x}" y="{y}" width="{width}" height="82" rx="14" '
            f'fill="{"#fff" if number else "#e8eef2"}" stroke="{color}" stroke-width="2"/>',
            text(x + 18, y + 31, heading, 28, BLUE if number else MUTED),
            text(x + 18, y + 68, dates, 23, MUTED),
        ]

    def connector(path):
        return f'<path d="{path}" fill="none" stroke="#738a9c" stroke-width="3"/>'

    def family_tree():
        elements = [
            text(36, 48, "八位数学家，三代亲缘", 32),
            text(36, 84, "沿线往下读；向右缩进一级，是下一代。", 24, MUTED),
            connector("M54 202V691M54 311H88M54 421H88M54 691H88"),
            connector("M122 462V531H156"),
            connector("M122 732V1021M122 801H156M122 911H156M122 1021H156"),
            connector("M190 1062V1241M190 1131H224M190 1241H224"),
        ]
        elements += node(36, 120, "尼古拉斯：经营香料生意的父亲", "1623—1708；灰框不计入八位数学家")
        people = [
            (88, 270, "雅各布一世", "1655—1705；约翰的哥哥", "①"),
            (88, 380, "尼古拉斯：两位数学家之间的兄弟", "1662—1716；尼古拉斯一世之父", None),
            (156, 490, "尼古拉斯一世", "1687—1759；丹尼尔的堂兄", "③"),
            (88, 650, "约翰一世", "1667—1748；以下三人为他的儿子", "②"),
            (156, 760, "尼古拉斯二世", "1695—1726；丹尼尔的哥哥", "④"),
            (156, 870, "丹尼尔", "1700—1782；研究流体与风险", "⑤"),
            (156, 980, "约翰二世", "1710—1790；以下两人为他的儿子", "⑥"),
            (224, 1090, "约翰三世", "1744—1807；丹尼尔的侄子", "⑦"),
            (224, 1200, "雅各布二世", "1759—1789；约翰三世的弟弟", "⑧"),
        ]
        assert {p[4] for p in people if p[4]} == set("①②③④⑤⑥⑦⑧")
        for person in people:
            elements += node(*person)
        elements += [
            text(36, 1330, "只列连接这八位所需的关系，并非全部子女名单。", 24, MUTED),
            text(36, 1365, "同名人物用“一世、二世、三世”区分。", 24, MUTED),
        ]
        return document(
            1400,
            "伯努利家族八位数学家的亲缘图",
            "灰框父亲有雅各布、尼古拉斯、约翰三个儿子。中间一支有尼古拉斯一世；"
            "约翰一世的三个数学家儿子是尼古拉斯二世、丹尼尔、约翰二世。"
            "约翰二世的两个儿子是约翰三世与雅各布二世。",
            elements,
        )

    def spiral_path(radius, scale, cy):
        points = []
        for i in range(1001):
            theta = 4 * math.pi * i / 1000
            r = scale * radius(theta)
            x, y = 310 + r * math.cos(theta), cy - r * math.sin(theta)
            points.append(f"{'M' if i == 0 else 'L'}{x:.3f},{y:.3f}")
        return " ".join(points)

    def spiral_comparison():
        arch = lambda theta: 1 + 2 * theta / math.pi
        logarithmic = lambda theta: 2 ** (theta / (2 * math.pi))
        for turn, expected in enumerate((1, 5, 9)):
            assert math.isclose(arch(turn * 2 * math.pi), expected)
        for turn, expected in enumerate((1, 2, 4)):
            assert math.isclose(logarithmic(turn * 2 * math.pi), expected)
        for theta in (0, 0.3, 1, 4):
            assert math.isclose(logarithmic(theta + 2 * math.pi), 2 * logarithmic(theta))
        elements = [
            text(36, 48, "墓碑上，差的是哪一条螺线？", 32),
            text(36, 86, "沿同一条向右的射线，比较每绕一圈的半径。", 24, MUTED),
        ]
        panels = [
            (125, 365, "① 阿基米德螺线：每圈加相同长度", arch, 20, (1, 5, 9),
             "半径 1 → 5 → 9：每圈都加 4。", "构造：r = 1 + 2θ/π"),
            (635, 875, "② 对数螺线：每圈乘相同倍数", logarithmic, 45, (1, 2, 4),
             "半径 1 → 2 → 4：每圈都乘 2。", "构造：r = 2 的 θ/(2π) 次方"),
        ]
        for top, cy, title, radius, scale, values, conclusion, formula in panels:
            elements += [
                f'<rect x="24" y="{top}" width="672" height="480" rx="18" '
                'fill="#fff" stroke="#c9d6df" stroke-width="2"/>',
                text(44, top + 39, title, 26),
                text(44, top + 72, formula, 22, MUTED),
                f'<path d="{spiral_path(radius, scale, cy)}" fill="none" '
                f'stroke="{BLUE}" stroke-width="3.5"/>',
                f'<path d="M310 {cy}H520" fill="none" stroke="#687f90" '
                'stroke-width="2" stroke-dasharray="6 5"/>',
                f'<circle cx="310" cy="{cy}" r="4" fill="{INK}"/>',
                text(280, cy + 33, "中心", 20, MUTED, "middle"),
            ]
            for value in values:
                x = 310 + value * scale
                elements += [
                    f'<circle cx="{x}" cy="{cy}" r="5.5" fill="#ad4f16" '
                    'stroke="#fff" stroke-width="2"/>',
                    text(x, cy + 33, str(value), 24, "#ad4f16", "middle"),
                ]
            elements += [text(44, top + 443, conclusion, 26)]
        elements += [
            text(36, 1152, "两图分别缩放；半径无单位，只画有限两圈。", 24, MUTED),
            text(36, 1186, "原创数学示意，不是墓碑曲线的描摹。", 24, MUTED),
        ]
        return document(
            1220,
            "阿基米德螺线与对数螺线的两圈比较",
            "上图半径每圈加四，沿向右射线三次交点半径为一、五、九；"
            "下图半径每圈乘二，对应一、二、四。曲线按方程计算，两图分别缩放。",
            elements,
        )

    def large_numbers():
        elements = [
            text(36, 48, "次数增多，比例怎样变得可靠？", 32),
            text(36, 86, "独立、公平硬币：统计所有可能结果，不抽样模拟。", 24, MUTED),
        ]
        expected = (0.75390625, 0.05688793364098079, 2.7284641560660184e-10)
        labels = ("75.390625%", "约 5.689%", "约 2.73 × 10⁻¹⁰（概率值）")
        for index, n in enumerate((10, 100, 1000)):
            top = 120 + 300 * index
            probabilities = [math.comb(n, k) / 2**n for k in range(n + 1)]
            tail = [k for k in range(n + 1) if abs(10 * k - 5 * n) >= n]
            probability = sum(math.comb(n, k) for k in tail) / 2**n
            assert math.isclose(sum(probabilities), 1, abs_tol=1e-14)
            assert math.isclose(probability, expected[index], rel_tol=1e-13)
            elements += [
                f'<rect x="24" y="{top}" width="672" height="282" rx="16" '
                'fill="#fff" stroke="#c9d6df"/>',
                text(44, top + 36, f"抛 {n} 次", 28),
                text(44, top + 76, f"至少偏离 10 个百分点：{labels[index]}", 24, ORANGE),
                text(150, top + 121, "计入左端", 21, MUTED, "middle"),
                text(570, top + 121, "计入右端", 21, MUTED, "middle"),
            ]
            peak = max(probabilities)
            for k, p in enumerate(probabilities):
                x = 90 + 540 * k / n
                height = 100 * p / peak
                width = min(26, 540 / n * 0.85)
                elements.append(
                    f'<rect x="{x-width/2:.4f}" y="{top+230-height:.4f}" '
                    f'width="{width:.4f}" height="{height:.6g}" '
                    f'fill="{ORANGE if k in tail else BLUE}"/>'
                )
            for fraction in (0, 0.4, 0.5, 0.6, 1):
                x = 90 + 540 * fraction
                elements.append(text(x, top + 264, f"{fraction:.0%}", 22, MUTED, "middle"))
            for fraction in (0.4, 0.6):
                x = 90 + 540 * fraction
                elements.append(
                    f'<path d="M{x} {top+130}V{top+235}" stroke="{ORANGE}" '
                    'stroke-width="1.5" stroke-dasharray="4 4"/>'
                )
            elements.append(f'<path d="M75 {top+230}H645" stroke="{MUTED}"/>')
        elements += [
            text(36, 1054, "横轴：正面比例；每根柱：该比例的概率。", 24, MUTED),
            text(36, 1092, "三图纵轴分别缩放；虚线边界及外侧均计入。", 24, MUTED),
        ]
        return document(
            1120, "公平硬币正面比例的精确二项分布",
            "分别计算十、一百、一千次独立公平抛掷的全部二项概率。"
            "正面比例不高于百分之四十或不低于百分之六十的合计概率随次数增加大幅下降。"
            "三图横轴同尺度，柱高分别归一化到各自峰值，不能跨图比较高度。",
            elements,
        )

    def orthogonal_trajectories():
        px, py = 1, 1
        tangent = (1, -1)
        assert px * tangent[0] + py * tangent[1] == 0
        assert math.isclose(px**2 + py**2, 2)
        elements = [
            text(36, 48, "正交轨线：每次相交，都成直角", 32),
            text(36, 86, "教学例子：同心圆，与过圆心的直线。", 24, MUTED),
            '<rect x="24" y="115" width="672" height="520" rx="18" fill="#fff" stroke="#c9d6df"/>',
            f'<path d="M120 405H550M330 600V195" stroke="#c5d0d9" stroke-width="2"/>',
            text(564, 413, "x", 24, MUTED),
            text(330, 177, "y", 24, MUTED, "middle"),
            text(310, 438, "O", 23, MUTED, "middle"),
        ]
        for angle in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4):
            dx, dy = 190 * math.cos(angle), 190 * math.sin(angle)
            elements.append(
                f'<path d="M{330-dx:.4f} {405+dy:.4f}L{330+dx:.4f} {405-dy:.4f}" '
                f'stroke="{ORANGE}" stroke-width="2" stroke-dasharray="7 6"/>'
            )
        for radius in (60, 100, 100 * math.sqrt(2), 180):
            elements.append(
                f'<circle cx="330" cy="405" r="{radius:.4f}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'
            )
        elements += [
            f'<path d="M390 265L470 345" stroke="{INK}" stroke-width="3"/>',
            f'<path d="M418 317L430 329L442 317" fill="none" stroke="{INK}" stroke-width="2.5"/>',
            f'<circle cx="430" cy="305" r="6" fill="{INK}"/>',
            text(500, 298, "P(1,1)", 25),
            text(500, 336, "切线 ⟂ 半径", 23),
            text(44, 680, "① 先选一条圆：x² + y² = C。", 26),
            text(44, 724, "② 再选过圆心的直线；在交点看切线方向。", 26),
            text(44, 768, "③ P 点：圆的斜率 −1，直线斜率 +1。", 26),
            text(36, 830, "横纵轴同尺度、坐标无量纲；不是历史论文复刻。", 24, MUTED),
        ]
        return document(
            865, "同心圆与过圆心直线的正交轨线示例",
            "蓝色实线为同心圆，棕色虚线为过圆心直线。"
            "点一逗号一处的半径方向与圆切线方向点积为零；直角用折线标记。"
            "此图解释轨线问题，不复刻尼古拉斯二世的双曲线论文。",
            elements,
        )

    def fluid_energy():
        density, area1, area2, speed1 = 1000, 2e-4, 1e-4, 1
        flow = area1 * speed1
        speed2 = flow / area2
        pressure1 = 100000
        kinetic1 = density * speed1**2 / 2
        kinetic2 = density * speed2**2 / 2
        pressure2 = pressure1 + kinetic1 - kinetic2
        assert math.isclose(flow * 1000, 0.2)
        assert speed2 == 2 and pressure1 - pressure2 == 1500
        assert pressure1 + kinetic1 == pressure2 + kinetic2 == 100500
        elements = [
            text(36, 48, "水变快了，能量从哪里来？", 32),
            text(36, 86, "水密度 1000 kg/m³；以下数值为教学构造。", 24, MUTED),
            '<rect x="24" y="115" width="672" height="162" rx="16" fill="#fff" stroke="#c9d6df"/>',
            text(44, 156, "① 先核对：每秒进出的水一样多", 28),
            text(44, 201, "2 cm² × 1 m/s = 1 cm² × 2 m/s", 26),
            text(44, 244, "两边流量都是 0.2 L/s。", 26, BLUE),
            text(36, 318, "② 截面变小，水流加快（管形示意）", 28),
            f'<path d="M70 355H290L460 380H650V480H460L290 505H70" '
            f'fill="#e1f0f5" stroke="{BLUE}" stroke-width="4"/>',
            f'<path d="M110 430H260M495 430H615" stroke="{ORANGE}" stroke-width="5"/>',
            f'<path d="M260 430L244 421V439ZM615 430L599 421V439Z" fill="{ORANGE}"/>',
            text(200, 547, "截面①：2 cm²", 26, INK, "middle"),
            text(525, 547, "截面②：1 cm²", 26, INK, "middle"),
            text(200, 589, "速度：1 m/s", 26, BLUE, "middle"),
            text(525, 589, "速度：2 m/s", 26, BLUE, "middle"),
            text(200, 631, "压力：100 kPa", 26, ORANGE, "middle"),
            text(525, 631, "压力：98.5 kPa", 26, ORANGE, "middle"),
            '<rect x="24" y="662" width="672" height="206" rx="16" fill="#fff" stroke="#c9d6df"/>',
            text(44, 704, "③ 核对：压力 + 动能密度", 28),
            text(44, 748, "①侧：100000 + 500 = 100500 Pa", 26),
            text(44, 792, "②侧：98500 + 2000 = 100500 Pa", 26),
            text(44, 836, "动能项多 1500 Pa，压力项少 1500 Pa。", 26, BLUE),
            text(36, 910, "水平、稳态、不可压缩、无损耗；同一流线、无外加功。", 23, MUTED),
        ]
        return document(
            945, "水平水管的流量守恒与伯努利能量核对",
            "截面积二平方厘米、速度每秒一米，与截面积一平方厘米、速度每秒二米的流量相同。"
            "在图注所述理想条件下，压力从一百千帕降到九十八点五千帕，"
            "两侧压力加动能密度均为十万零五百帕。管形不按实际截面比例绘制。",
            elements,
        )

    def string_modes():
        length, wave_speed = 1, 100
        frequency1 = wave_speed / (2 * length)
        frequency3 = 3 * frequency1
        assert frequency1 == 50 and frequency3 == 150

        def first(x):
            return math.sin(math.pi * x)

        def third(x):
            return 0.35 * math.sin(3 * math.pi * x)

        for x in (0, 1):
            assert abs(first(x)) < 1e-14 and abs(third(x)) < 1e-14
        for x in (1 / 3, 2 / 3):
            assert abs(third(x)) < 1e-14
        assert math.isclose(third(0.5), -0.35)
        elements = [
            text(36, 48, "一根琴弦，叠加几种简单运动", 32),
            text(36, 86, "同一时刻、同一位置相加；三图采用相同位移比例。", 24, MUTED),
        ]
        panels = [
            (f"① 第一振型：f₁ = {frequency1:g} Hz", "振幅 1 mm；两端不动，中间一个波腹。", first),
            (f"② 第三振型：f₃ = {frequency3:g} Hz", "振幅 0.35 mm；还有两个内部节点。", third),
            ("③ 两者叠加：不是单一的正弦形状", "逐点相加，而不是把两根弦接起来。", lambda x: first(x) + third(x)),
        ]
        for index, (heading, caption, shape) in enumerate(panels):
            top = 120 + 290 * index
            baseline = top + 174
            elements += [
                f'<rect x="24" y="{top}" width="672" height="268" rx="16" fill="#fff" stroke="#c9d6df"/>',
                text(44, top + 38, heading, 27),
                text(44, top + 78, caption, 24, MUTED),
                f'<path d="M90 {baseline}H630" stroke="#8798a6" stroke-dasharray="6 5"/>',
            ]
            points = [
                (90 + 540 * i / 600, baseline - 55 * shape(i / 600))
                for i in range(601)
            ]
            path = " ".join(
                f"{'M' if i == 0 else 'L'}{x:.4f},{y:.4f}"
                for i, (x, y) in enumerate(points)
            )
            elements.append(f'<path d="{path}" fill="none" stroke="{BLUE}" stroke-width="3.5"/>')
            for x in (90, 630):
                elements.append(f'<circle cx="{x}" cy="{baseline}" r="5" fill="{INK}"/>')
            for x, label in ((90, "0 m"), (360, "沿弦位置"), (630, "1 m")):
                elements.append(text(x, baseline + 55, label, 22, MUTED, "middle"))
            if index == 1:
                for x in (270, 450):
                    elements += [
                        f'<circle cx="{x}" cy="{baseline}" r="5" fill="{ORANGE}"/>',
                        text(x, baseline + 55, "节点", 22, ORANGE, "middle"),
                    ]
        elements += [
            text(36, 1037, "理想均匀张紧弦、两端固定、小振幅；f₃ = 3f₁。", 24, MUTED),
            text(36, 1076, "位移单位为 mm；横纵单位不同，外形非实物比例。", 24, MUTED),
        ]
        return document(
            1110, "第一与第三弦振型在同一时刻的叠加",
            "一米长的理想弦，第一振型振幅一毫米、频率五十赫兹；"
            "第三振型振幅零点三五毫米、频率一百五十赫兹，有两个内部节点。"
            "下图逐点相加，展示复杂形状如何由简单振型组成；不表现时间演变。",
            elements,
        )

    def recurring_decimal():
        remainder = 1
        steps = []
        for index in range(6):
            digit, new_remainder = divmod(remainder * 10, 7)
            steps.append((index + 1, remainder, digit, new_remainder))
            remainder = new_remainder
        assert remainder == 1
        assert "".join(str(step[2]) for step in steps) == "142857"
        assert all(1 <= step[3] <= 6 for step in steps)
        assert 142857 * 7 == 999999
        elements = [
            text(36, 48, "循环小数：为什么会回到起点？", 32),
            text(36, 86, "每一步：原余数乘 10，再除以 7。", 24, MUTED),
            text(36, 130, "从 1 ÷ 7 的余数 1 开始往下读。", 26),
            '<rect x="24" y="155" width="672" height="520" rx="16" fill="#fff" stroke="#c9d6df"/>',
        ]
        for x, heading in ((80, "步骤"), (235, "原余数 × 10"), (435, "商的这一位"), (605, "新余数")):
            elements.append(text(x, 191, heading, 23, MUTED, "middle"))
        for index, old, digit, new in steps:
            y = 240 + 78 * (index - 1)
            if index == 6:
                elements.append(f'<rect x="38" y="{y-36}" width="644" height="60" rx="10" fill="#e1f0f5"/>')
            for x, label in ((80, str(index)), (235, f"{old} × 10"), (435, str(digit)), (605, str(new))):
                elements.append(text(x, y, label, 28, BLUE if x == 435 else INK, "middle"))
        elements += [
            text(36, 719, "余数回到 1 → 后面的步骤与数字原样重复。", 26),
            text(36, 765, "得到：0.142857142857…，周期为 6。", 28, BLUE),
            text(36, 816, "教学例子，不声称该小数由约翰三世发现。", 24, MUTED),
        ]
        return document(
            850, "一除以七的六步余数循环",
            "每步从旧余数乘十后除以七，依次得到数字一四二八五七；"
            "新余数依次为三、二、六、四、五、一，回到起点，所以循环重现。",
            elements,
        )

    def main():
        OUT.mkdir(parents=True, exist_ok=True)
        for name, content in (
            ("bernoulli-family-tree.svg", family_tree()),
            ("spiral-comparison.svg", spiral_comparison()),
            ("large-numbers.svg", large_numbers()),
            ("orthogonal-trajectories.svg", orthogonal_trajectories()),
            ("fluid-energy.svg", fluid_energy()),
            ("string-modes.svg", string_modes()),
            ("recurring-decimal.svg", recurring_decimal()),
        ):
            ET.fromstring(content)
            (OUT / name).write_text(content, encoding="utf-8")
            print(f"Wrote {name}")

    main()


# ---------------------------------------------------------------------------
# Cauchy Residue Integral & Uniform Convergence Extensions + Pascal & Eudoxus
# ---------------------------------------------------------------------------
def _build_cauchy_extensions():
    def build_semicircle_residue_eval():
        # Numerical verification of contour integral for f(z) = 1 / (1 + z^2)
        R = 6.0
        n_steps = 4000
        # Real segment [-R, R]
        dx = (2.0 * R) / n_steps
        real_integral = sum(1.0 / (1.0 + (-R + (i + 0.5) * dx) ** 2) for i in range(n_steps)) * dx
        # Upper semicircle z = R * exp(i * theta), theta in [0, pi]
        dtheta = math.pi / n_steps
        arc_integral = 0j
        for i in range(n_steps):
            th = (i + 0.5) * dtheta
            z = R * complex(math.cos(th), math.sin(th))
            dz = 1j * z * dtheta
            arc_integral += dz / (1.0 + z * z)
        total_contour = real_integral + arc_integral
        assert abs(total_contour - math.pi) < 1e-6, f"Contour mismatch: {total_contour}"
        arc_bound = math.pi * R / (R * R - 1.0)
        assert abs(arc_integral) <= arc_bound + 1e-9

        el = []
        el += header(
            "用柯西留数定理秒杀实数反常积分：∫₋∞^∞ dx/(1+x²) = π",
            "不求反正切原函数，借上半复平面 D 形闭合围线包住唯一奇点 z = i，三步直接读出答案",
        )

        # Left panel: Complex plane D-contour
        el.append(card(20, 66, 356, 314))
        el.append(txt(36, 90, "上半复平面闭合围线 C_R", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(236, 74, "只包住 z = +i", fg=ORANGE, bg=ORANGE_SOFT, w=126, h=22, size=11.5))

        cx, cy = 192.0, 248.0
        rad = 108.0

        # Shaded D-contour interior
        el.append(
            f'<path d="M {cx - rad:.1f},{cy:.1f} L {cx + rad:.1f},{cy:.1f} '
            f'A {rad:.1f},{rad:.1f} 0 0 0 {cx - rad:.1f},{cy:.1f} Z" '
            f'fill="{BLUE_SOFT}" fill-opacity="0.58" stroke="none"/>'
        )

        # Axes: Re z and Im z
        el.append(
            f'<line x1="40" y1="{cy:.1f}" x2="356" y2="{cy:.1f}" '
            f'stroke="{SLATE}" stroke-width="1.3" marker-end="url(#arr-muted)"/>'
        )
        el.append(
            f'<line x1="{cx:.1f}" y1="336" x2="{cx:.1f}" y2="112" '
            f'stroke="{SLATE}" stroke-width="1.3" marker-end="url(#arr-muted)"/>'
        )
        el.append(txt(354, cy - 8, "实轴 Re", size=11.5, color=MUTED, anchor="end"))
        el.append(txt(cx + 8, 120, "虚轴 Im", size=11.5, color=MUTED))

        # Real segment [-R, R] highlighted in BLUE with forward arrows
        el.append(
            f'<line x1="{cx - rad:.1f}" y1="{cy:.1f}" x2="{cx - 18:.1f}" y2="{cy:.1f}" '
            f'stroke="{BLUE}" stroke-width="3.0" marker-end="url(#arr-blue)"/>'
        )
        el.append(
            f'<line x1="{cx - 22:.1f}" y1="{cy:.1f}" x2="{cx + rad:.1f}" y2="{cy:.1f}" '
            f'stroke="{BLUE}" stroke-width="3.0"/>'
        )
        el.append(
            f'<line x1="{cx + 20:.1f}" y1="{cy:.1f}" x2="{cx + 56:.1f}" y2="{cy:.1f}" '
            f'stroke="{BLUE}" stroke-width="3.0" marker-end="url(#arr-blue)"/>'
        )

        # Semicircle arc Gamma_R in PURPLE (counterclockwise from +R to -R)
        th_mid = math.radians(60)
        mx = cx + rad * math.cos(th_mid)
        my = cy - rad * math.sin(th_mid)
        el.append(
            f'<path d="M {cx + rad:.1f},{cy:.1f} A {rad:.1f},{rad:.1f} 0 0 0 {mx:.1f},{my:.1f}" '
            f'fill="none" stroke="{PURPLE}" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#arr-purple)"/>'
        )
        el.append(
            f'<path d="M {mx:.1f},{my:.1f} A {rad:.1f},{rad:.1f} 0 0 0 {cx - rad:.1f},{cy:.1f}" '
            f'fill="none" stroke="{PURPLE}" stroke-width="2.5" stroke-dasharray="6 4"/>'
        )

        # Radial arrow showing R -> inf
        th_r = math.radians(132)
        rx_end = cx + rad * math.cos(th_r)
        ry_end = cy - rad * math.sin(th_r)
        el.append(
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{rx_end:.1f}" y2="{ry_end:.1f}" '
            f'stroke="{PURPLE}" stroke-width="1.4" stroke-dasharray="3 3"/>'
        )
        el.append(txt(cx - 54, cy - 40, "半径 R → ∞", size=11.5, color=PURPLE, anchor="middle", weight="600", halo=True))
        el.append(txt(cx + 84, cy - 88, "上半圆弧 Γ_R", size=12, color=PURPLE, anchor="middle", weight="600", halo=True))

        # Ticks -R, 0, +R
        for tx, lbl in [(cx - rad, "-R"), (cx, "0"), (cx + rad, "+R")]:
            el.append(f'<circle cx="{tx:.1f}" cy="{cy:.1f}" r="3.2" fill="{INK}"/>')
            offset_x = -8 if lbl == "0" else 0
            el.append(txt(tx + offset_x, cy + 19, lbl, size=12, color=INK, anchor="middle", weight="600"))

        # Enclosed pole z = +i
        py_pos = cy - 50.0
        el.append(
            f'<path d="M {cx + 16:.1f},{py_pos:.1f} A 16,16 0 1 0 {cx + 11.3:.1f},{py_pos + 11.3:.1f}" '
            f'fill="none" stroke="{ORANGE}" stroke-width="1.6" marker-end="url(#arr-orange)"/>'
        )
        el.append(f'<circle cx="{cx:.1f}" cy="{py_pos:.1f}" r="5.5" fill="{ORANGE}" stroke="#ffffff" stroke-width="1.5"/>')
        el.append(txt(cx + 22, py_pos - 3, "圈内奇点 z = +i", size=12, color=ORANGE, weight="700", halo=True))
        el.append(txt(cx + 22, py_pos + 14, "留数 Res = 1/(2i)", size=11.5, color=BODY, halo=True))

        # Excluded pole z = -i below real axis
        py_neg = cy + 50.0
        el.append(
            f'<circle cx="{cx:.1f}" cy="{py_neg:.1f}" r="5.2" fill="#ffffff" '
            f'stroke="{MUTED}" stroke-width="1.8" stroke-dasharray="2.5 2"/>'
        )
        el.append(txt(cx + 13, py_neg + 4, "圈外奇点 z = -i（不计入）", size=11.5, color=MUTED))

        el.append(
            txt(
                198,
                364,
                "实轴段 [-R, R]（蓝）与半圆弧 Γ_R（紫）围成 D 形圈",
                size=11.5,
                color=MUTED,
                anchor="middle",
            )
        )

        # Right panel: 3-step residue ledger
        el.append(card(390, 66, 350, 314))
        el.append(txt(408, 90, "三步算清整圈账本（无需原函数）", size=PANEL_TITLE, color=INK, weight="700"))

        # Step 1 card
        el.append(card(404, 104, 322, 70, rx=8, fill=BLUE_SOFT, stroke=BLUE_LINE, sw=1))
        el.append(step_badge(422, 122, 1, fg=BLUE, bg="#ffffff"))
        el.append(txt(440, 126, "把实轴积分嵌入闭合围线", size=12.5, color=BLUE, weight="700"))
        el.append(txt(418, 147, "∮_C f(z)dz = ∫₋R^R dx/(1+x²) + ∫_Γ f(z)dz", size=11.5, color=INK, cls="mono"))
        el.append(txt(418, 165, "1+z² = (z-i)(z+i)，上半平面仅包住 z = i", size=11.5, color=BODY))

        # Step 2 card
        el.append(card(404, 184, 322, 76, rx=8, fill=PURPLE_SOFT, stroke=PURPLE, sw=1))
        el.append(step_badge(422, 202, 2, fg=PURPLE, bg="#ffffff"))
        el.append(txt(440, 206, "估界证明：半圆弧贡献随 R → ∞ 归零", size=12.5, color=PURPLE, weight="700"))
        el.append(txt(418, 227, "|z| = R 时 |1+z²| ≥ R²-1，半圆弧长 = πR", size=11.5, color=BODY))
        el.append(txt(418, 247, "|∫_Γ| ≤ πR/(R²-1) → 0（分母 R² 压倒分子 R）", size=11.5, color=INK, weight="600"))

        # Step 3 card
        el.append(card(404, 270, 322, 96, rx=8, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
        el.append(step_badge(422, 288, 3, fg=GREEN, bg="#ffffff"))
        el.append(txt(440, 292, "留数定理一锤定音", size=12.5, color=GREEN, weight="700"))
        el.append(txt(418, 313, "Res(i) = 1/(z+i)|_{z=i} = 1/(2i)", size=11.5, color=INK, cls="mono"))
        el.append(txt(418, 333, "整圈积分 = 2πi × 1/(2i) = π（与 R 无关）", size=11.5, color=BODY))
        el.append(txt(418, 354, "令 R → ∞：∫₋∞^∞ dx/(1+x²) = π - 0 = π", size=12, color=GREEN, weight="700"))

        extra_defs = f"""
        <marker id="arr-purple" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
          <path d="M0,0.6 L6.5,3.5 L0,6.4 Z" fill="{PURPLE}"/>
        </marker>
        """

        svg = figure(
            396,
            "用柯西留数定理计算实数反常积分 dx/(1+x²) 等于 π",
            "左图展示上半复平面半径为 R 的 D 形闭合围线包住奇点 z=i 并排除 z=-i；右图分三步展示围线拆分、半圆弧积分按 πR/(R²-1) 趋于零，以及留数 2πi 乘 1/(2i) 得到 π。",
            el,
            extra_defs=extra_defs,
        )
        write_svg("cauchy", "semicircle-residue-eval.svg", svg)


    def partial_sawtooth(x, n_terms):
        return sum(((-1) ** (k + 1)) * math.sin(k * x) / k for k in range(1, n_terms + 1))


    def build_pointwise_vs_uniform_sum():
        # Numerical checks on S_N(x) = sum_{k=1}^N (-1)^{k+1} sin(k x) / k
        for n_chk in (1, 3, 15, 80):
            assert abs(partial_sawtooth(math.pi, n_chk)) < 1e-12
        assert abs(partial_sawtooth(1.2, 400) - 0.6) < 5e-3
        assert abs(partial_sawtooth(4.5, 400) - (4.5 - 2 * math.pi) / 2) < 5e-3

        el = []
        el += header(
            "柯西 1821 年的疏忽与阿贝尔反例：光滑正弦波怎样叠出垂直断崖？",
            "S_N(x) = Σ (-1)^(k+1) sin(kx)/k 的每一项都处处连续，但无穷和在 x = π 处从 +π/2 骤降到 -π/2",
        )

        # Left panel: Fourier sawtooth partial sums plot on [0, 2*pi]
        el.append(card(20, 66, 430, 322))
        el.append(txt(38, 90, "部分和 S₁, S₃, S₁₅ 逼近锯齿断崖（x ∈ [0, 2π]）", size=PANEL_TITLE, color=INK, weight="700"))

        px0, px1 = 66.0, 426.0
        py_mid = 232.0
        y_scale = 58.0  # 1 unit in y = 58px; pi/2 (~1.571) = 91.1px

        def sx(xv):
            return px0 + (xv / (2.0 * math.pi)) * (px1 - px0)

        def sy(yv):
            return py_mid - yv * y_scale

        # Horizontal gridlines at +pi/2, 0, -pi/2
        y_top = sy(math.pi / 2)
        y_bot = sy(-math.pi / 2)
        x_pi = sx(math.pi)

        el.append(f'<line x1="{px0:.1f}" y1="{y_top:.1f}" x2="{px1:.1f}" y2="{y_top:.1f}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 4"/>')
        el.append(f'<line x1="{px0:.1f}" y1="{y_bot:.1f}" x2="{px1:.1f}" y2="{y_bot:.1f}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="4 4"/>')
        el.append(f'<line x1="{px0:.1f}" y1="{py_mid:.1f}" x2="{px1 + 8:.1f}" y2="{py_mid:.1f}" stroke="{SLATE}" stroke-width="1.2" marker-end="url(#arr-muted)"/>')
        el.append(f'<line x1="{px0:.1f}" y1="344" x2="{px0:.1f}" y2="118" stroke="{SLATE}" stroke-width="1.2" marker-end="url(#arr-muted)"/>')

        # Y ticks
        el.append(txt(px0 - 7, y_top + 4, "+π/2", size=11.5, color=GREEN, anchor="end", weight="600"))
        el.append(txt(px0 - 7, py_mid + 4, "0", size=11.5, color=MUTED, anchor="end"))
        el.append(txt(px0 - 7, y_bot + 4, "-π/2", size=11.5, color=GREEN, anchor="end", weight="600"))

        # X ticks
        for xv, xlbl in [(0.0, "0"), (math.pi / 2, "π/2"), (math.pi, "π"), (1.5 * math.pi, "3π/2"), (2.0 * math.pi, "2π")]:
            tx = sx(xv)
            el.append(f'<line x1="{tx:.1f}" y1="{py_mid - 3:.1f}" x2="{tx:.1f}" y2="{py_mid + 3:.1f}" stroke="{SLATE}" stroke-width="1.2"/>')
            ly = py_mid + 18 if xv != math.pi else py_mid + 21
            col = ORANGE if xv == math.pi else MUTED
            wt = "700" if xv == math.pi else None
            if xv == math.pi:
                el.append(txt(tx - 12, ly, "π", size=12, color=col, anchor="middle", weight=wt, halo=True))
            else:
                el.append(txt(tx, ly, xlbl, size=11.5, color=col, anchor="middle", weight=wt))

        # Vertical cliff highlight band around x = pi
        el.append(
            f'<rect x="{x_pi - 10:.1f}" y="{y_top - 8:.1f}" width="20" height="{y_bot - y_top + 16:.1f}" '
            f'rx="6" fill="{ORANGE_SOFT}" fill-opacity="0.65" stroke="none"/>'
        )
        el.append(
            f'<line x1="{x_pi:.1f}" y1="{y_top:.1f}" x2="{x_pi:.1f}" y2="{y_bot:.1f}" '
            f'stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4 3"/>'
        )

        # Exact limiting sawtooth segments: y = x/2 on [0, pi), and y = (x - 2*pi)/2 on (pi, 2*pi]
        el.append(
            f'<line x1="{sx(0):.1f}" y1="{sy(0):.1f}" x2="{sx(math.pi - 0.02):.1f}" y2="{sy((math.pi - 0.02)/2):.1f}" '
            f'stroke="{GREEN}" stroke-width="2.0" stroke-dasharray="6 4"/>'
        )
        el.append(
            f'<line x1="{sx(math.pi + 0.02):.1f}" y1="{sy((math.pi + 0.02 - 2*math.pi)/2):.1f}" x2="{sx(2*math.pi):.1f}" y2="{sy(0):.1f}" '
            f'stroke="{GREEN}" stroke-width="2.0" stroke-dasharray="6 4"/>'
        )

        # Partial sum polylines: S_1, S_3, S_15
        n_pts = 360
        for n_terms, stroke_col, sw, op in [
            (1, "#94a3b8", "1.6", "0.95"),
            (3, BLUE, "2.0", "0.95"),
            (15, ORANGE, "2.5", "1.0"),
        ]:
            pts = []
            for i in range(n_pts + 1):
                xv = (2.0 * math.pi * i) / n_pts
                yv = partial_sawtooth(xv, n_terms)
                pts.append(f"{sx(xv):.2f},{sy(yv):.2f}")
            el.append(
                f'<polyline points="{" ".join(pts)}" fill="none" stroke="{stroke_col}" '
                f'stroke-width="{sw}" stroke-opacity="{op}" stroke-linejoin="round"/>'
            )

        # Open circles at jump endpoints (pi, +pi/2) and (pi, -pi/2), solid dot at (pi, 0)
        el.append(f'<circle cx="{x_pi:.1f}" cy="{y_top:.1f}" r="4.5" fill="#ffffff" stroke="{GREEN}" stroke-width="2"/>')
        el.append(f'<circle cx="{x_pi:.1f}" cy="{y_bot:.1f}" r="4.5" fill="#ffffff" stroke="{GREEN}" stroke-width="2"/>')
        el.append(f'<circle cx="{x_pi:.1f}" cy="{py_mid:.1f}" r="4.8" fill="{INK}" stroke="#ffffff" stroke-width="1.5"/>')

        # Clean non-overlapping curve & jump callouts
        el.append(txt(sx(1.15), sy(0.58) - 12, "极限斜线 x/2", size=11.5, color=GREEN, anchor="middle", weight="600", halo=True))
        el.append(txt(x_pi + 14, y_top + 4, "左极限 +π/2", size=11.5, color=GREEN, weight="600", halo=True))
        el.append(txt(x_pi - 14, y_bot + 4, "右极限 -π/2", size=11.5, color=GREEN, anchor="end", weight="600", halo=True))
        el.append(txt(x_pi + 13, py_mid - 7, "S_N(π) = 0 恒成立", size=11.5, color=INK, weight="700", halo=True))

        # Legend row at bottom of left panel
        ly_leg = 368
        el.append(f'<line x1="42" y1="{ly_leg - 4}" x2="64" y2="{ly_leg - 4}" stroke="#94a3b8" stroke-width="2"/>')
        el.append(txt(69, ly_leg, "S₁ (1项)", size=11.5, color=MUTED))
        el.append(f'<line x1="132" y1="{ly_leg - 4}" x2="154" y2="{ly_leg - 4}" stroke="{BLUE}" stroke-width="2.2"/>')
        el.append(txt(159, ly_leg, "S₃ (3项)", size=11.5, color=BLUE, weight="600"))
        el.append(f'<line x1="222" y1="{ly_leg - 4}" x2="244" y2="{ly_leg - 4}" stroke="{ORANGE}" stroke-width="2.6"/>')
        el.append(txt(249, ly_leg, "S₁₅ (15项陡崖)", size=11.5, color=ORANGE, weight="700"))
        el.append(f'<line x1="350" y1="{ly_leg - 4}" x2="372" y2="{ly_leg - 4}" stroke="{GREEN}" stroke-width="2" stroke-dasharray="5 3"/>')
        el.append(txt(377, ly_leg, "无穷极限", size=11.5, color=GREEN, weight="600"))

        # Right panel: 3 historical & mathematical stages
        el.append(card(464, 66, 276, 322))
        el.append(txt(482, 90, "为什么光滑波会叠出断崖？", size=PANEL_TITLE, color=INK, weight="700"))

        # Box 1
        el.append(card(478, 104, 248, 82, rx=8, fill=ORANGE_SOFT, stroke=ORANGE, sw=1))
        el.append(step_badge(496, 124, 1, fg=ORANGE, bg="#ffffff"))
        el.append(txt(514, 128, "1821 柯西的隐蔽滑步", size=12.5, color=ORANGE, weight="700"))
        el.append(txt(490, 149, "柯西证明“连续函数之和仍连续”时，", size=11.5, color=BODY))
        el.append(txt(490, 168, "默认同一个项数 N 能同时按住所有 x。", size=11.5, color=INK, weight="600"))

        # Box 2
        el.append(card(478, 196, 248, 86, rx=8, fill=BLUE_SOFT, stroke=BLUE_LINE, sw=1))
        el.append(step_badge(496, 216, 2, fg=BLUE, bg="#ffffff"))
        el.append(txt(514, 220, "1826 阿贝尔的锯齿波反例", size=12.5, color=BLUE, weight="700"))
        el.append(txt(490, 241, "x 越靠近 π，每项 sin(kx) 越微弱；", size=11.5, color=BODY))
        el.append(txt(490, 260, "想追近 +π/2，所需项数 N(x) → ∞，", size=11.5, color=BODY))
        el.append(txt(490, 276, "断崖旁总有“还没收敛到位”的滞后点！", size=11.5, color=INK, weight="600"))

        # Box 3
        el.append(card(478, 292, 248, 84, rx=8, fill=GREEN_SOFT, stroke=GREEN, sw=1.2))
        el.append(step_badge(496, 312, 3, fg=GREEN, bg="#ffffff"))
        el.append(txt(514, 316, "魏尔斯特拉斯补齐：一致收敛", size=12.5, color=GREEN, weight="700"))
        el.append(txt(490, 337, "• 逐点收敛：先定 x，再找 N(ε, x)", size=11.5, color=BODY))
        el.append(txt(490, 356, "• 一致收敛：同一个 N(ε) 通吃全体 x", size=11.5, color=GREEN, weight="700"))
        el.append(txt(490, 371, "唯有“齐步进窄带”才保住极限连续！", size=11, color=INK))

        svg = figure(
            404,
            "柯西 1821 年连续性定理疏忽与阿贝尔 1826 年傅里叶锯齿波反例（逐点收敛与一致收敛对比）",
            "左图精确绘制交错正弦级数前 1、3、15 项部分和在 [0, 2π] 上逼近锯齿线并在 x=π 处形成 ±π/2 跳跃间断；右图分三步解释柯西 1821 年漏掉项数 N 对 x 的依赖、阿贝尔反例机制及魏尔斯特拉斯一致收敛判据。",
            el,
        )
        write_svg("cauchy", "pointwise-vs-uniform-sum.svg", svg)

    build_semicircle_residue_eval()
    build_pointwise_vs_uniform_sum()


def _projective_and_eudoxus_suite():
    RED = "#c81e3a"
    RED_SOFT = "#fde8ec"
    TEAL = "#0f766e"
    TEAL_SOFT = "#e6f7f5"
    AMBER = "#b45309"
    AMBER_SOFT = "#fef3c7"


    # ---------------------------------------------------------------------------
    # Exact 2D & 3D Projective Geometry Helpers
    # ---------------------------------------------------------------------------
    def line_inter(p1, p2, p3, p4):
        """Exact intersection of line p1-p2 and line p3-p4."""
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3
        x4, y4 = p4
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        assert abs(den) > 1e-11, f"Near-parallel lines: {p1}-{p2} and {p3}-{p4}"
        c1 = x1 * y2 - y1 * x2
        c2 = x3 * y4 - y3 * x4
        px = (c1 * (x3 - x4) - (x1 - x2) * c2) / den
        py = (c1 * (y3 - y4) - (y1 - y2) * c2) / den
        return (px, py)


    def collinear_det(p1, p2, p3):
        """Signed 2x area determinant of (p1, p2, p3)."""
        return (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0])


    def signed_ratio(a, b, c):
        """Signed directed ratio (a -> b) / (b -> c) for collinear points a, b, c."""
        assert abs(collinear_det(a, b, c)) < 1e-8
        dx, dy = c[0] - b[0], c[1] - b[1]
        if abs(dx) >= abs(dy):
            return (b[0] - a[0]) / dx
        return (b[1] - a[1]) / dy


    def span_line(pts, pad=14.0, box=None):
        """Return endpoints covering all given collinear points plus padding, optionally clipped to box."""
        p0 = pts[0]
        p1 = max(pts[1:], key=lambda q: math.dist(p0, q))
        ux = (p1[0] - p0[0]) / math.dist(p0, p1)
        uy = (p1[1] - p0[1]) / math.dist(p0, p1)
        ts = [(q[0] - p0[0]) * ux + (q[1] - p0[1]) * uy for q in pts]
        tmin, tmax = min(ts) - pad, max(ts) + pad
        if box is not None:
            bx0, by0, bx1, by1 = box
            lo, hi = -1e9, 1e9
            for coord, u, bmin, bmax in ((p0[0], ux, bx0, bx1), (p0[1], uy, by0, by1)):
                if abs(u) > 1e-9:
                    t1, t2 = (bmin - coord) / u, (bmax - coord) / u
                    lo = max(lo, min(t1, t2))
                    hi = min(hi, max(t1, t2))
            tmin = max(tmin, lo)
            tmax = min(tmax, hi)
        return (p0[0] + tmin * ux, p0[1] + tmin * uy), (p0[0] + tmax * ux, p0[1] + tmax * uy)


    def seg_svg(p1, p2, color=SLATE, sw=1.8, dash=None, opacity=None, marker_end=None):
        attrs = [
            f'x1="{p1[0]:.2f}"',
            f'y1="{p1[1]:.2f}"',
            f'x2="{p2[0]:.2f}"',
            f'y2="{p2[1]:.2f}"',
            f'stroke="{color}"',
            f'stroke-width="{sw}"',
            'stroke-linecap="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if opacity is not None:
            attrs.append(f'stroke-opacity="{opacity}"')
        if marker_end:
            attrs.append(f'marker-end="url(#{marker_end})"')
        return f'<line {" ".join(attrs)}/>'


    def dot_svg(p, r=4.2, fill=CARD_BG, stroke=INK, sw=1.8):
        return (
            f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )


    def poly_svg(pts, fill="none", stroke=SLATE, sw=1.5, fill_opacity=None, dash=None, closed=True):
        coords = " ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in pts)
        cmd = f"M {coords} Z" if closed else "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in pts)
        attrs = [f'd="{cmd}"', f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{sw}"', 'stroke-linejoin="round"']
        if fill_opacity is not None:
            attrs.append(f'fill-opacity="{fill_opacity}"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        return f'<path {" ".join(attrs)}/>'


    # ---------------------------------------------------------------------------
    # 1. Pascal Menelaus + Power-of-a-Point + 3D Conic Projection SVG
    # ---------------------------------------------------------------------------
    def build_pascal_menelaus_proof():
        # Exact unit-circle star hexagon configuration with wide separation among all 12 points
        degs = [101.3, 279.7, 232.1, 350.2, 137.1, 189.7]
        rads = [math.radians(d) for d in degs]
        pts_u = [(math.cos(a), math.sin(a)) for a in rads]
        A, B, C, D, E, F = pts_u
        for p in pts_u:
            assert abs(math.hypot(p[0], p[1]) - 1.0) < 1e-12

        # Reference triangle UVW formed by alternating edges AB (1), CD (3), EF (5)
        U = line_inter(A, B, C, D)  # AB cap CD
        V = line_inter(C, D, E, F)  # CD cap EF
        W = line_inter(E, F, A, B)  # EF cap AB

        # Pascal intersections of opposite edges
        P = line_inter(A, B, D, E)  # AB cap DE (on side WU)
        Q = line_inter(B, C, E, F)  # BC cap EF (on side VW)
        R = line_inter(C, D, F, A)  # CD cap FA (on side UV)

        # Verify Menelaus on Delta UVW for the 3 remaining edges DE, BC, FA
        m_pde = signed_ratio(W, P, U) * signed_ratio(U, D, V) * signed_ratio(V, E, W)
        m_bcq = signed_ratio(W, B, U) * signed_ratio(U, C, V) * signed_ratio(V, Q, W)
        m_arf = signed_ratio(W, A, U) * signed_ratio(U, R, V) * signed_ratio(V, F, W)
        assert abs(m_pde + 1.0) < 1e-9, f"Menelaus PDE failed: {m_pde}"
        assert abs(m_bcq + 1.0) < 1e-9, f"Menelaus BCQ failed: {m_bcq}"
        assert abs(m_arf + 1.0) < 1e-9, f"Menelaus ARF failed: {m_arf}"

        # Verify Power of a Point at U, V, W (signed directed products)
        def dprod(o, p1, p2):
            # signed scalar product along line through o
            dx1, dy1 = p1[0] - o[0], p1[1] - o[1]
            dx2, dy2 = p2[0] - o[0], p2[1] - o[1]
            return dx1 * dx2 + dy1 * dy2

        pow_U1, pow_U2 = dprod(U, A, B), dprod(U, C, D)
        pow_V1, pow_V2 = dprod(V, C, D), dprod(V, E, F)
        pow_W1, pow_W2 = dprod(W, E, F), dprod(W, A, B)
        assert abs(pow_U1 / pow_U2 - 1.0) < 1e-9
        assert abs(pow_V1 / pow_V2 - 1.0) < 1e-9
        assert abs(pow_W1 / pow_W2 - 1.0) < 1e-9

        # Verify Converse of Menelaus & collinearity of P, Q, R
        m_pqr = signed_ratio(W, P, U) * signed_ratio(U, R, V) * signed_ratio(V, Q, W)
        assert abs(m_pqr + 1.0) < 1e-9
        assert abs(collinear_det(P, Q, R)) < 1e-9

        # Map Left Panel coordinates cleanly into card (20, 66, 392, 356)
        # World span: x in [-1.72, +1.00], y in [-1.22, +1.91] -> flip y for SVG!
        scale_l = 86.0
        cx_l, cy_l = 248.0, 266.0

        def map_l(pt):
            return (cx_l + pt[0] * scale_l, cy_l - pt[1] * scale_l)

        Al, Bl, Cl, Dl, El_p, Fl = [map_l(p) for p in (A, B, C, D, E, F)]
        Ul, Vl, Wl = [map_l(p) for p in (U, V, W)]
        Pl, Ql, Rl = [map_l(p) for p in (P, Q, R)]
        assert abs(collinear_det(Pl, Ql, Rl)) < 1e-6

        el = []
        el += header(
            "初等几何四步证完帕斯卡定理：基准三角形 + 圆幂约分 + 中心投影",
            "先在圆上借 ΔUVW 连用三次梅涅劳斯定理并用圆幂成对消去 12 段弦长，再用一束中心投影推广到任意圆锥曲线",
        )

        # ---- Left Card: Circle Proof ----
        el.append(card(20, 66, 392, 358))
        el.append(txt(34, 89, "①–③ 圆上证明：ΔUVW 与圆幂相消", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(284, 73, "12 段弦长全约掉", fg=BLUE, bg=BLUE_SOFT, w=116, h=22, size=11.5))

        # Shaded reference triangle UVW
        el.append(poly_svg([Ul, Vl, Wl], fill=BLUE_SOFT, stroke=BLUE, sw=2.1, fill_opacity=0.42))

        # Circle O
        el.append(
            f'<circle cx="{cx_l:.2f}" cy="{cy_l:.2f}" r="{scale_l:.2f}" '
            f'fill="none" stroke="{SLATE}" stroke-width="1.8"/>'
        )

        lbox = (30.0, 102.0, 402.0, 412.0)
        # Alternating carrier lines (sides of UVW): AB -> WU, CD -> UV, EF -> VW
        for pts_col in ([Wl, Al, Pl, Ul, Bl], [Vl, Rl, Cl, Ul, Dl], [Wl, El_p, Fl, Ql, Vl]):
            s0, s1 = span_line(pts_col, pad=8.0, box=lbox)
            el.append(seg_svg(s0, s1, color=BLUE, sw=1.7, opacity=0.85))

        # Three transversal edges: DE (orange -> P), BC (green -> Q), FA (purple -> R)
        for pts_tr, col in (
            ([Dl, Pl, El_p], ORANGE),
            ([Bl, Cl, Ql], GREEN),
            ([Fl, Al, Rl], PURPLE),
        ):
            s0, s1 = span_line(pts_tr, pad=9.0, box=lbox)
            el.append(seg_svg(s0, s1, color=col, sw=1.9, dash="5 3"))

        # Red Pascal line through P, Q, R
        p0, p1 = span_line([Pl, Ql, Rl], pad=18.0, box=lbox)
        el.append(seg_svg(p0, p1, color=RED, sw=2.7))

        # Draw vertices A..F (circle points)
        for pt in (Al, Bl, Cl, Dl, El_p, Fl):
            el.append(dot_svg(pt, r=4.0, fill=CARD_BG, stroke=INK, sw=1.8))

        # Draw vertices U, V, W (reference triangle)
        for pt in (Ul, Vl, Wl):
            el.append(dot_svg(pt, r=4.6, fill=BLUE, stroke=CARD_BG, sw=1.6))

        # Draw Pascal points P, Q, R
        for pt, col in ((Pl, ORANGE), (Ql, GREEN), (Rl, PURPLE)):
            el.append(dot_svg(pt, r=5.0, fill=col, stroke=CARD_BG, sw=1.8))

        # Carefully placed non-overlapping labels in Left Panel
        lbl_l = [
            (Al[0] + 10, Al[1] - 4, "A", INK, "start", "700"),
            (Bl[0] + 9, Bl[1] + 12, "B", INK, "start", "700"),
            (Cl[0] - 4, Cl[1] + 17, "C", INK, "middle", "700"),
            (Dl[0] + 9, Dl[1] + 5, "D", INK, "start", "700"),
            (El_p[0] - 11, El_p[1] - 5, "E", INK, "end", "700"),
            (Fl[0] - 11, Fl[1] - 4, "F", INK, "end", "700"),
            (Ul[0] + 10, Ul[1] + 3, "U", BLUE, "start", "700"),
            (Vl[0] + 4, Vl[1] + 18, "V", BLUE, "start", "700"),
            (Wl[0] + 10, Wl[1] + 5, "W", BLUE, "start", "700"),
            (Pl[0] + 10, Pl[1] + 4, "P", ORANGE, "start", "700"),
            (Ql[0] - 10, Ql[1] - 7, "Q", GREEN, "end", "700"),
            (Rl[0] - 9, Rl[1] - 7, "R", PURPLE, "end", "700"),
        ]
        for lx, ly, s, col, anc, wt in lbl_l:
            el.append(txt(lx, ly, s, size=12, color=col, anchor=anc, weight=wt, halo=True))

        el.append(txt(56, 398, "红线：帕斯卡线 P–Q–R", size=11.5, color=RED, weight="700", halo=True))
        el.append(txt(244, 413, "蓝框：基准三角形 ΔUVW", size=11.5, color=BLUE, weight="600"))

        # ---- Right Card: 3D Central Projection (Step 4) ----
        el.append(card(424, 66, 316, 358))
        el.append(txt(438, 89, "④ 中心投影：圆一键变圆锥曲线", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(634, 73, "射影保共线", fg=PURPLE, bg=PURPLE_SOFT, w=94, h=22, size=11.5))

        # Exact 3D central projection from apex S = (0, 0, 3.4)
        # Upper horizontal plane z = 1.85 carries a circle of radius r0 = 0.56
        # Lower tilted plane z = 0.22 * x + 0.14 * y + 0.35 cuts the cone in a genuine non-circular ellipse!
        S3 = (0.0, 0.0, 3.40)
        z_top = 1.85
        r_top = 0.58

        def proj_to_tilted(x, y, z):
            # Ray S + t * (P - S) meets z_plane = 0.22*X + 0.14*Y + 0.35
            dx, dy, dz = x - S3[0], y - S3[1], z - S3[2]
            # S_z + t*dz = 0.22*(S_x + t*dx) + 0.14*(S_y + t*dy) + 0.35
            num = 0.22 * S3[0] + 0.14 * S3[1] + 0.35 - S3[2]
            den = dz - 0.22 * dx - 0.14 * dy
            t = num / den
            return (S3[0] + t * dx, S3[1] + t * dy, S3[2] + t * dz)

        def cam2d(pt3):
            # Clean axonometric projection to Right Panel SVG coordinates
            x, y, z = pt3
            sx = 582.0 + (x * 100.0 - y * 42.0)
            sy = 338.0 - (z * 66.0 + y * 22.0 + x * 6.0)
            return (sx, sy)

        S2 = cam2d(S3)

        # Plane polygons: pi_1 (upper plane z = z_top) and pi_2 (lower tilted plane)
        pi1_corners_3d = [(-0.92, -0.82, z_top), (0.92, -0.82, z_top), (0.92, 0.82, z_top), (-0.92, 0.82, z_top)]
        pi2_corners_3d = [
            (x, y, 0.22 * x + 0.14 * y + 0.35)
            for (x, y) in [(-1.18, -1.02), (1.18, -1.02), (1.18, 1.02), (-1.18, 1.02)]
        ]
        el.append(poly_svg([cam2d(q) for q in pi2_corners_3d], fill=PURPLE_SOFT, stroke=PURPLE, sw=1.2, fill_opacity=0.36))
        el.append(poly_svg([cam2d(q) for q in pi1_corners_3d], fill=BLUE_SOFT, stroke=BLUE, sw=1.2, fill_opacity=0.45))

        # Sample circle on pi_1 and exact projected conic on pi_2
        circ_3d = [
            (r_top * math.cos(2 * math.pi * i / 72), r_top * math.sin(2 * math.pi * i / 72), z_top)
            for i in range(73)
        ]
        conic_3d = [proj_to_tilted(*q) for q in circ_3d]
        el.append(poly_svg([cam2d(q) for q in conic_3d], fill="none", stroke=PURPLE, sw=2.1, closed=False))
        el.append(poly_svg([cam2d(q) for q in circ_3d], fill="none", stroke=BLUE, sw=1.9, closed=False))

        # Cone silhouette generators from S to left/right tangents
        for idx in (0, 36):
            el.append(seg_svg(S2, cam2d(conic_3d[idx]), color=HAIRLINE, sw=1.2, dash="4 3"))

        # Pick 3 collinear points P0, Q0, R0 on pi_1 and project them to P', Q', R' on pi_2
        P0_3 = (-0.52, -0.22, z_top)
        R0_3 = (0.56, 0.18, z_top)
        Q0_3 = (0.5 * (P0_3[0] + R0_3[0]), 0.5 * (P0_3[1] + R0_3[1]), z_top)
        Pp_3 = proj_to_tilted(*P0_3)
        Qp_3 = proj_to_tilted(*Q0_3)
        Rp_3 = proj_to_tilted(*R0_3)

        P0_2, Q0_2, R0_2 = cam2d(P0_3), cam2d(Q0_3), cam2d(R0_3)
        Pp_2, Qp_2, Rp_2 = cam2d(Pp_3), cam2d(Qp_3), cam2d(Rp_3)
        assert abs(collinear_det(P0_2, Q0_2, R0_2)) < 1e-9
        assert abs(collinear_det(Pp_2, Qp_2, Rp_2)) < 1e-9

        # Shaded light-fan plane S - P' - R' showing straight line maps to straight line!
        el.append(poly_svg([S2, Pp_2, Rp_2], fill=RED_SOFT, stroke="none", sw=0, fill_opacity=0.35))
        for src, dst in ((P0_2, Pp_2), (Q0_2, Qp_2), (R0_2, Rp_2)):
            el.append(seg_svg(S2, dst, color=ORANGE, sw=1.25, dash="3 3"))
        el.append(seg_svg(P0_2, R0_2, color=RED, sw=2.1))
        el.append(seg_svg(Pp_2, Rp_2, color=RED, sw=2.5))

        for pt in (P0_2, Q0_2, R0_2):
            el.append(dot_svg(pt, r=3.3, fill=RED, stroke=CARD_BG, sw=1.2))
        for pt in (Pp_2, Qp_2, Rp_2):
            el.append(dot_svg(pt, r=3.8, fill=RED, stroke=CARD_BG, sw=1.4))
        el.append(dot_svg(S2, r=5.0, fill=ORANGE, stroke=CARD_BG, sw=1.8))

        el.append(txt(S2[0] + 10, S2[1] + 4, "投影中心 S（光源）", size=11.5, color=ORANGE, weight="700", halo=True))
        el.append(txt(442, 184, "平面 π₁：圆与 P,Q,R", size=11.5, color=BLUE, weight="700", halo=True))
        el.append(txt(442, 304, "截面 π₂：一般圆锥曲线", size=11.5, color=PURPLE, weight="700", halo=True))
        el.append(txt(Pp_2[0] - 8, Pp_2[1] + 15, "P'", size=11.5, color=RED, anchor="end", weight="700", halo=True))
        el.append(txt(Qp_2[0], Qp_2[1] + 16, "Q'", size=11.5, color=RED, anchor="middle", weight="700", halo=True))
        el.append(txt(Rp_2[0] + 8, Rp_2[1] + 14, "R'", size=11.5, color=RED, anchor="start", weight="700", halo=True))
        el.append(txt(438, 396, "三束视线张成同一平面 SPQR", size=11.5, color=BODY, weight="600"))
        el.append(txt(438, 413, "与斜面 π₂ 的交线必是直线 P'Q'R'！", size=11.5, color=RED, weight="700"))

        # ---- Bottom Card: 4-Step Proof Ledger ----
        el.append(card(20, 436, 720, 108, fill=CARD_BG))
        steps = [
            (36, "1", BLUE, BLUE_SOFT, "搭基准 ΔUVW", "隔开取边 AB、CD、EF", "两两相交围出 ΔUVW"),
            (212, "2", ORANGE, ORANGE_SOFT, "三次梅涅劳斯", "拿截线 DE、BC、FA", "各切 ΔUVW 三边写连乘"),
            (388, "3", GREEN, GREEN_SOFT, "圆幂成对约分", "UA·UB=UC·UD 等三组", "12 段弦全消，剩乘积=-1"),
            (564, "4", PURPLE, PURPLE_SOFT, "投影保结合性", "点在线上、线线相交不变", "圆的结论通杀一切圆锥曲线"),
        ]
        for sx, num, fg, bg, stitle, l1, l2 in steps:
            if sx > 36:
                el.append(seg_svg((sx - 10, 452), (sx - 10, 530), color=BORDER, sw=1.0))
            el.append(step_badge(sx + 11, 461, num, fg=fg, bg=bg, r=10))
            el.append(txt(sx + 27, 465, stitle, size=12.5, color=INK, weight="700"))
            el.append(txt(sx + 4, 492, l1, size=11.2, color=BODY))
            el.append(txt(sx + 4, 512, l2, size=11.2, color=MUTED))

        svg = figure(
            558,
            "帕斯卡定理的初等证明与中心投影推广",
            "左图在圆上取隔开的三条边AB、CD、EF构造基准三角形UVW，对截线DE、BC、FA使用三次梅涅劳斯定理并由圆幂定理消去十二段割线长，证得P、Q、R共线；右图由光源S作三维中心投影，把圆与帕斯卡线映射到任意倾斜平面上的圆锥曲线与直线P'Q'R'。",
            el,
        )
        write_svg("pascal", "pascal-menelaus-proof.svg", svg)
        return svg


    # ---------------------------------------------------------------------------
    # 2. Pappus's Hexagon Theorem (Degenerate Two-Line Conic) SVG
    # ---------------------------------------------------------------------------
    def build_pappus_two_lines():
        # Line l1: top gently tilted line; Line l2: bottom gently tilted line
        O_meet = (-40.0, 224.0)
        ang1 = math.radians(-10.5)
        ang2 = math.radians(11.5)

        def pt_on(ang, t):
            return (O_meet[0] + t * math.cos(ang), O_meet[1] + t * math.sin(ang))

        A = pt_on(ang1, 125.0)
        B = pt_on(ang1, 255.0)
        C = pt_on(ang1, 405.0)

        a = pt_on(ang2, 115.0)
        b = pt_on(ang2, 268.0)
        c = pt_on(ang2, 422.0)

        assert abs(collinear_det(A, B, C)) < 1e-9
        assert abs(collinear_det(a, b, c)) < 1e-9

        # Hexagon A -> b -> C -> a -> B -> c -> A
        P = line_inter(A, b, a, B)
        Q = line_inter(B, c, b, C)
        R = line_inter(C, a, c, A)
        assert abs(collinear_det(P, Q, R)) < 1e-8, f"Pappus collinearity failed: {collinear_det(P, Q, R)}"

        el = []
        el += header(
            "帕普斯六边形定理（公元 4 世纪）：当圆锥曲线退化成两条直线",
            "上直线取 A, B, C，下直线取 a, b, c；三组十字交叉连线的交点 P, Q, R 照样排成一条直线！",
        )

        # Left Card: Main Pappus configuration
        el.append(card(20, 66, 444, 372))
        el.append(txt(36, 90, "两条直线 ℓ₁ ∪ ℓ₂ 上的交替六边形 A–b–C–a–B–c", size=PANEL_TITLE, color=INK, weight="700"))

        l1_s, l1_e = pt_on(ang1, 78.0), pt_on(ang1, 458.0)
        l2_s, l2_e = pt_on(ang2, 74.0), pt_on(ang2, 462.0)
        el.append(seg_svg(l1_s, l1_e, color=SLATE, sw=2.4))
        el.append(seg_svg(l2_s, l2_e, color=SLATE, sw=2.4))
        el.append(txt(l1_e[0] + 6, l1_e[1] + 4, "ℓ₁", size=12.5, color=SLATE, weight="700"))
        el.append(txt(l2_e[0] + 6, l2_e[1] + 5, "ℓ₂", size=12.5, color=SLATE, weight="700"))

        # Cross-join pairs
        # Pair 1 (ORANGE): Ab and aB -> P
        el.append(seg_svg(A, b, color=ORANGE, sw=2.1))
        el.append(seg_svg(a, B, color=ORANGE, sw=2.1))
        # Pair 2 (BLUE): Bc and bC -> Q
        el.append(seg_svg(B, c, color=BLUE, sw=2.1))
        el.append(seg_svg(b, C, color=BLUE, sw=2.1))
        # Pair 3 (PURPLE): Ca and cA -> R
        el.append(seg_svg(C, a, color=PURPLE, sw=1.9, dash="6 3"))
        el.append(seg_svg(c, A, color=PURPLE, sw=1.9, dash="6 3"))

        # Red Pappus line through P, Q, R
        p_s, p_e = span_line([P, Q, R], pad=44.0, box=(34.0, 110.0, 448.0, 390.0))
        el.append(seg_svg(p_s, p_e, color=RED, sw=2.8))
        el.append(txt(p_e[0] - 2, p_e[1] + 22, "帕普斯线", size=12, color=RED, anchor="end", weight="700", halo=True))

        # Points on l1 and l2
        for pt, nm in ((A, "A"), (B, "B"), (C, "C")):
            el.append(dot_svg(pt, r=4.6, fill=CARD_BG, stroke=INK, sw=2.0))
            el.append(txt(pt[0], pt[1] - 11, nm, size=12.5, color=INK, anchor="middle", weight="700", halo=True))
        for pt, nm in ((a, "a"), (b, "b"), (c, "c")):
            el.append(dot_svg(pt, r=4.6, fill=CARD_BG, stroke=INK, sw=2.0))
            el.append(txt(pt[0], pt[1] + 20, nm, size=12.5, color=INK, anchor="middle", weight="700", halo=True))

        # Intersection points P, Q, R
        el.append(dot_svg(P, r=5.2, fill=ORANGE, stroke=CARD_BG, sw=1.8))
        el.append(dot_svg(Q, r=5.2, fill=BLUE, stroke=CARD_BG, sw=1.8))
        el.append(dot_svg(R, r=5.2, fill=PURPLE, stroke=CARD_BG, sw=1.8))
        el.append(txt(P[0] - 11, P[1] - 8, "P", size=12.5, color=ORANGE, anchor="end", weight="700", halo=True))
        el.append(txt(Q[0] + 12, Q[1] - 8, "Q", size=12.5, color=BLUE, anchor="start", weight="700", halo=True))
        el.append(txt(R[0] + 2, R[1] - 12, "R", size=12.5, color=PURPLE, anchor="middle", weight="700", halo=True))

        # Bottom caption strip inside Left Card
        el.append(card(34, 392, 416, 34, rx=7, fill=SLATE_SOFT, stroke=BORDER))
        el.append(
            txt(
                242,
                413,
                "注意禁令：连线必须在 ℓ₁ 与 ℓ₂ 之间来回跳，不能沿同一直线连 AB 或 ab",
                size=11.3,
                color=BODY,
                anchor="middle",
                weight="600",
            )
        )

        # Right Top Card: Why two lines = degenerate conic?
        el.append(card(478, 66, 262, 178))
        el.append(txt(494, 89, "为什么两条直线算圆锥曲线？", size=PANEL_TITLE, color=INK, weight="700"))

        # Mini double-cone cut right through apex
        cx_c, cy_c = 542.0, 156.0
        el.append(poly_svg([(cx_c - 34, cy_c - 44), (cx_c + 34, cy_c - 44), (cx_c, cy_c)], fill=BLUE_SOFT, stroke=SLATE, sw=1.2, fill_opacity=0.55))
        el.append(poly_svg([(cx_c - 34, cy_c + 44), (cx_c + 34, cy_c + 44), (cx_c, cy_c)], fill=BLUE_SOFT, stroke=SLATE, sw=1.2, fill_opacity=0.55))
        el.append(f'<ellipse cx="{cx_c:.1f}" cy="{cy_c - 44:.1f}" rx="34" ry="7.5" fill="{CARD_BG}" stroke="{SLATE}" stroke-width="1.2"/>')
        el.append(f'<ellipse cx="{cx_c:.1f}" cy="{cy_c + 44:.1f}" rx="34" ry="7.5" fill="none" stroke="{SLATE}" stroke-width="1.2"/>')
        # Cutting plane passing through apex -> two red/purple generator lines!
        el.append(seg_svg((cx_c - 26, cy_c - 44), (cx_c + 26, cy_c + 44), color=RED, sw=2.3))
        el.append(seg_svg((cx_c + 26, cy_c - 44), (cx_c - 26, cy_c + 44), color=RED, sw=2.3))
        el.append(dot_svg((cx_c, cy_c), r=3.6, fill=RED, stroke=CARD_BG, sw=1.2))

        el.append(txt(592, 118, "截面恰好穿过锥顶：", size=11.5, color=INK, weight="700"))
        el.append(txt(592, 138, "双曲线 xy = ε 在 ε → 0", size=11.3, color=BODY))
        el.append(txt(592, 157, "时退化为 xy = 0，即两", size=11.3, color=BODY))
        el.append(txt(592, 176, "条相交直线 L₁·L₂ = 0！", size=11.3, color=RED, weight="600"))
        el.append(txt(494, 226, "二次方程总家族天然包含“直线对”", size=11.2, color=MUTED))

        # Right Bottom Card: Cross-join recipe & Hilbert's insight
        el.append(card(478, 256, 262, 182))
        el.append(txt(494, 279, "三组十字交叉对边账单", size=PANEL_TITLE, color=INK, weight="700"))

        rows = [
            (304, ORANGE, ORANGE_SOFT, "① 橙组", "Ab ∩ aB = P"),
            (334, BLUE, BLUE_SOFT, "② 蓝组", "Bc ∩ bC = Q"),
            (364, PURPLE, PURPLE_SOFT, "③ 紫组", "Ca ∩ cA = R"),
        ]
        for ry, fg, bg, tag, expr in rows:
            el.append(pill(494, ry - 15, tag, fg=fg, bg=bg, w=68, h=21, size=11.3))
            el.append(txt(574, ry, expr, size=12, color=INK, weight="700", cls="mono"))

        el.append(seg_svg((494, 384), (724, 384), color=BORDER, sw=1.0))
        el.append(txt(494, 404, "希尔伯特《几何基础》揭示：", size=11.3, color=INK, weight="700"))
        el.append(txt(494, 423, "帕普斯定理 ⇔ 坐标域乘法交换律 ab=ba", size=11.1, color=PURPLE, weight="600"))

        svg = figure(
            452,
            "帕普斯六边形定理：退化圆锥曲线（两条直线）上的共线定理",
            "左图在直线l1上取A、B、C，在直线l2上取a、b、c，按A-b-C-a-B-c-A连接后，三组十字交叉对边Ab与aB、Bc与bC、Ca与cA分别交于P、Q、R，三点严格共线于红色帕普斯线；右图展示平面切过双圆锥顶点得到两条相交直线的退化二次曲线机制。",
            el,
        )
        write_svg("pascal", "pappus-two-lines.svg", svg)
        return svg


    # ---------------------------------------------------------------------------
    # 3. Brianchon's Dual Theorem & Straightedge-Only Conic Construction SVG
    # ---------------------------------------------------------------------------
    def build_brianchon_dual():
        el = []
        el += header(
            "射影对偶与无圆规作图：布利安桑外切六边形 + 单靠直尺画圆锥曲线",
            "左：点线互换后“三点共线”对偶成“三线共点”；右：已知 5 个点，不用圆规也不用方程，纯靠直尺描出整条椭圆！",
        )

        # ---- Left Panel: Brianchon's Circumscribed Hexagon ----
        el.append(card(20, 66, 354, 388))
        el.append(txt(36, 89, "布利安桑定理（1806）：外切六边形", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(264, 73, "三对角线共点", fg=ORANGE, bg=ORANGE_SOFT, w=96, h=22, size=11.3))

        # Ellipse centered at (196, 240) with rx=104, ry=74
        cx_b, cy_b = 196.0, 242.0
        rx_b, ry_b = 102.0, 72.0

        # Deliberately asymmetric tangent parameters so Brianchon point B != ellipse center O!
        t_degs = [14.0, 66.0, 148.0, 212.0, 256.0, 326.0]
        ts = [math.radians(d) for d in t_degs]

        def tan_pt(t):
            return (cx_b + rx_b * math.cos(t), cy_b - ry_b * math.sin(t))

        def tan_inter(t1, t2):
            # In local coords (x/rx) cos t + (y/ry) sin t = 1, with y_svg = cy - y
            a1, b1 = math.cos(t1) / rx_b, math.sin(t1) / ry_b
            a2, b2 = math.cos(t2) / rx_b, math.sin(t2) / ry_b
            det = a1 * b2 - a2 * b1
            lx = (b2 - b1) / det
            ly = (a1 - a2) / det
            return (cx_b + lx, cy_b - ly)

        T_pts = [tan_pt(t) for t in ts]
        V_pts = [tan_inter(ts[i], ts[(i + 1) % 6]) for i in range(6)]
        # Verify tangency: each T_pts[i] lies on segment V_{i-1} -- V_i!
        for i in range(6):
            assert abs(collinear_det(V_pts[(i - 1) % 6], T_pts[i], V_pts[i])) < 1e-6

        # Three opposite-vertex diagonals: V1-V4, V2-V5, V3-V6
        B12 = line_inter(V_pts[0], V_pts[3], V_pts[1], V_pts[4])
        B23 = line_inter(V_pts[1], V_pts[4], V_pts[2], V_pts[5])
        B31 = line_inter(V_pts[2], V_pts[5], V_pts[0], V_pts[3])
        assert math.dist(B12, B23) < 1e-8 and math.dist(B23, B31) < 1e-8
        B_pt = B12
        assert math.dist(B_pt, (cx_b, cy_b)) > 8.0  # Distinct from center O!

        # Draw ellipse
        el.append(
            f'<ellipse cx="{cx_b:.1f}" cy="{cy_b:.1f}" rx="{rx_b:.1f}" ry="{ry_b:.1f}" '
            f'fill="{BLUE_SOFT}" fill-opacity="0.38" stroke="{BLUE}" stroke-width="2.1"/>'
        )

        # Circumscribed hexagon edges (tangent segments extended slightly)
        el.append(poly_svg(V_pts, fill="none", stroke=SLATE, sw=2.1))
        for tp in T_pts:
            el.append(dot_svg(tp, r=3.1, fill=BLUE, stroke=CARD_BG, sw=1.2))

        # Three main diagonals meeting at Brianchon point B
        diag_cols = [(0, 3, ORANGE), (1, 4, GREEN), (2, 5, PURPLE)]
        for i, j, col in diag_cols:
            el.append(seg_svg(V_pts[i], V_pts[j], color=col, sw=2.2))

        # Mark ellipse center O faintly vs Brianchon point B prominently
        el.append(dot_svg((cx_b, cy_b), r=2.8, fill=MUTED, stroke=CARD_BG, sw=1.0))
        el.append(txt(cx_b - 7, cy_b + 15, "中心O", size=11, color=MUTED, anchor="end", halo=True))

        el.append(dot_svg(B_pt, r=5.6, fill=RED, stroke=CARD_BG, sw=1.8))
        el.append(txt(B_pt[0] + 10, B_pt[1] + 5, "B（布利安桑点）", size=12, color=RED, weight="700", halo=True))

        v_offsets = [
            (8, -6, "start"),
            (-6, -8, "end"),
            (-8, 4, "end"),
            (-6, 15, "end"),
            (6, 16, "start"),
            (8, 5, "start"),
        ]
        for idx, (vp, (dx, dy, anc)) in enumerate(zip(V_pts, v_offsets), 1):
            el.append(dot_svg(vp, r=4.2, fill=CARD_BG, stroke=INK, sw=1.8))
            el.append(txt(vp[0] + dx, vp[1] + dy, f"V{idx}", size=11.8, color=INK, anchor=anc, weight="700", halo=True))

        # Duality footer inside Left Panel
        el.append(card(34, 376, 326, 64, rx=7, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 396, "射影对偶字典：曲线上的点 ↔ 曲线的切线", size=11.4, color=INK, weight="700"))
        el.append(txt(46, 415, "内接六边形对边交点共线 ↔ 外切六边形对顶点连线共点", size=11.1, color=BODY))
        el.append(txt(46, 432, "注意：共点 B 一般不与椭圆中心 O 重合！", size=11.0, color=RED, weight="600"))

        # ---- Right Panel: Pure Straightedge 5-Points -> 6th-Point Construction ----
        el.append(card(386, 66, 354, 388))
        el.append(txt(402, 89, "五点定圆锥曲线：只用直尺找第 6 点", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(640, 73, "零圆规作图", fg=GREEN, bg=GREEN_SOFT, w=86, h=22, size=11.3))

        cx_r, cy_r = 564.0, 228.0
        rx_r, ry_r = 110.0, 76.0
        base_degs = [28.5, 90.9, 136.1, 170.1, 201.9, 321.0]
        perm = (0, 2, 5, 1, 4, 3)

        def ell_r(deg):
            th = math.radians(deg)
            return (cx_r + rx_r * math.cos(th), cy_r - ry_r * math.sin(th))

        # Known 5 points A1..A5; A6 will be constructed purely via line intersections!
        A1, A2, A3, A4, A5, A6_true = [ell_r(base_degs[i]) for i in perm]

        # Straightedge construction along chosen ray r passing through A1 (in direction of A6_true):
        # Step 1: P = A1A2 cap A4A5 (both lines connect known points!)
        P_c = line_inter(A1, A2, A4, A5)
        # Step 2: R = A3A4 cap r (since ray r IS the future side A6A1!)
        R_c = line_inter(A3, A4, A1, A6_true)
        # Step 3: Draw Pascal line p = PR, intersect with known line A2A3 to get Q!
        Q_c = line_inter(P_c, R_c, A2, A3)
        # Step 4: Draw QA5 to meet ray r at the exact 6th conic point A6!
        A6_constructed = line_inter(Q_c, A5, A1, A6_true)

        assert math.dist(A6_constructed, A6_true) < 1e-8
        norm_eq = ((A6_constructed[0] - cx_r) / rx_r) ** 2 + ((A6_constructed[1] - cy_r) / ry_r) ** 2
        assert abs(norm_eq - 1.0) < 1e-9

        # Also verify degenerate limit A6 -> A1 constructs exact tangent at A1!
        t1_rad = math.radians(base_degs[perm[0]])
        # Tangent vector at A1 in SVG coords: (-rx sin t, -ry cos t)
        A1_tan_dir = (A1[0] - rx_r * math.sin(t1_rad), A1[1] - ry_r * math.cos(t1_rad))
        Q_tan = line_inter(A2, A3, A5, A1)
        R_tan = line_inter(P_c, Q_tan, A3, A4)
        assert abs(collinear_det(A1, A1_tan_dir, R_tan)) < 1e-6

        rbox = (396.0, 104.0, 730.0, 344.0)
        # Faint target ellipse (dashed) showing the curve traced out as ray r sweeps!
        el.append(
            f'<ellipse cx="{cx_r:.1f}" cy="{cy_r:.1f}" rx="{rx_r:.1f}" ry="{ry_r:.1f}" '
            f'fill="none" stroke="{HAIRLINE}" stroke-width="1.6" stroke-dasharray="5 4"/>'
        )

        # Known segments: A1A2, A2A3, A3A4, A4A5
        for u, v in ((A1, A2), (A2, A3), (A3, A4), (A4, A5)):
            el.append(seg_svg(u, v, color=SLATE, sw=1.7))
        # Extensions to P, Q, R
        el.append(seg_svg(A4, P_c, color=ORANGE, sw=1.4, dash="4 3"))
        el.append(seg_svg(A1, P_c, color=ORANGE, sw=1.4, dash="4 3"))
        el.append(seg_svg(A3, R_c, color=PURPLE, sw=1.4, dash="4 3"))
        el.append(seg_svg(A2, Q_c, color=BLUE, sw=1.4, dash="4 3"))

        # Chosen ray r through A1 (green)
        r_s, r_e = span_line([A1, R_c, A6_constructed], pad=16.0, box=rbox)
        el.append(seg_svg(r_s, r_e, color=GREEN, sw=2.1))

        # Pascal line PRQ (red)
        p_s, p_e = span_line([P_c, Q_c, R_c], pad=16.0, box=rbox)
        el.append(seg_svg(p_s, p_e, color=RED, sw=2.3))

        # Final closing line QA5 -> A6 (blue-green highlight)
        q_s, q_e = span_line([Q_c, A5, A6_constructed], pad=10.0, box=rbox)
        el.append(seg_svg(q_s, q_e, color=BLUE, sw=2.0, dash="5 3"))

        # Draw 5 given points A1..A5 (blue solid) and newly found A6 (green star/bullseye)
        a_lbls = [
            (A1, "A₁", 9, -6, "start"),
            (A2, "A₂", -9, -5, "end"),
            (A3, "A₃", 9, 12, "start"),
            (A4, "A₄", 0, -10, "middle"),
            (A5, "A₅", -9, 12, "end"),
        ]
        for pt, nm, dx, dy, anc in a_lbls:
            el.append(dot_svg(pt, r=4.3, fill=BLUE, stroke=CARD_BG, sw=1.6))
            el.append(txt(pt[0] + dx, pt[1] + dy, nm, size=11.8, color=BLUE, anchor=anc, weight="700", halo=True))

        # Constructed intersections P, R, Q
        el.append(dot_svg(P_c, r=4.2, fill=ORANGE, stroke=CARD_BG, sw=1.5))
        el.append(txt(P_c[0] + 8, P_c[1] - 5, "P", size=11.8, color=ORANGE, weight="700", halo=True))
        el.append(dot_svg(R_c, r=4.2, fill=PURPLE, stroke=CARD_BG, sw=1.5))
        el.append(txt(R_c[0] + 8, R_c[1] + 4, "R", size=11.8, color=PURPLE, weight="700", halo=True))
        el.append(dot_svg(Q_c, r=4.2, fill=RED, stroke=CARD_BG, sw=1.5))
        el.append(txt(Q_c[0] - 8, Q_c[1] - 6, "Q", size=11.8, color=RED, anchor="end", weight="700", halo=True))

        # Target 6th point A6!
        el.append(f'<circle cx="{A6_constructed[0]:.2f}" cy="{A6_constructed[1]:.2f}" r="7.5" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.6"/>')
        el.append(dot_svg(A6_constructed, r=4.4, fill=GREEN, stroke=CARD_BG, sw=1.5))
        el.append(txt(A6_constructed[0] - 10, A6_constructed[1] - 8, "新点 A₆！", size=12, color=GREEN, anchor="end", weight="700", halo=True))

        # Step-by-step straightedge recipe box
        el.append(card(400, 344, 326, 96, rx=7, fill=GREEN_SOFT, stroke=GREEN, sw=1))
        el.append(txt(412, 363, "纯直尺四步口诀（已知 A₁…A₅，过 A₁ 任画绿线 r）：", size=11.4, color=INK, weight="700"))
        el.append(txt(412, 382, "1. 求 P = A₁A₂ ∩ A₄A₅，求 R = A₃A₄ ∩ r", size=11.2, color=BODY))
        el.append(txt(412, 400, "2. 连红线 PR（帕斯卡线），交 A₂A₃ 得 Q", size=11.2, color=BODY))
        el.append(txt(412, 418, "3. 连 QA₅ 交绿线 r ⇒ 精准命中曲线上第 6 点 A₆！", size=11.2, color=GREEN, weight="700"))
        el.append(txt(412, 434, "（若令 A₆→A₁ 合并，同法直接画出 A₁ 处的精确切线！）", size=11.0, color=MUTED))

        svg = figure(
            468,
            "布利安桑对偶定理与五点纯直尺作圆锥曲线",
            "左图展示椭圆外切六边形V1V2V3V4V5V6的三条主对角线V1V4、V2V5、V3V6精确共点于布利安桑点B（不同于椭圆中心O）；右图展示已知圆锥曲线上五点A1至A5，过A1任作直线r，仅用直尺依次求P、R、帕斯卡线PR、交点Q及QA5与r的交点，即可精确作出曲线上第六点A6。",
            el,
        )
        write_svg("pascal", "brianchon-dual.svg", svg)
        return svg


    # ---------------------------------------------------------------------------
    # 4. Square Incommensurability: Geometric Folding vs Parity Contradiction SVG
    # ---------------------------------------------------------------------------
    def build_square_incommensurable():
        # Exact geometric folding coordinates on isosceles right triangle ABC
        # Right angle at B = (0, 0), A = (0, 1), C = (1, 0) in math coords
        # Hypotenuse AC has length sqrt(2). Fold AB onto AC along angle bisector AD:
        # E on AC at distance 1 from A => E = (1/sqrt(2), 1 - 1/sqrt(2))
        # D on BC => BD = tan(22.5 deg) = sqrt(2) - 1, so D = (sqrt(2) - 1, 0)
        s0 = 1.0
        d0 = math.sqrt(2.0)
        s1 = d0 - s0  # sqrt(2) - 1
        d1 = 2 * s0 - d0  # 2 - sqrt(2)
        s2 = d1 - s1  # 3 - 2*sqrt(2)
        d2 = 2 * s1 - d1  # 3*sqrt(2) - 4
        assert abs(d1 / s1 - d0 / s0) < 1e-12
        assert abs(d2 / s2 - d0 / s0) < 1e-12

        # Euclidean anthyphairesis quotients of (d0, s0) -> [1; 2, 2, 2, 2]
        x_val, y_val = d0, s0
        quotients = []
        for _ in range(5):
            q_int = int(math.floor(x_val / y_val + 1e-12))
            quotients.append(q_int)
            x_val, y_val = y_val, x_val - q_int * y_val
        assert quotients == [1, 2, 2, 2, 2]

        # Map math (0..1, 0..1) to Left Panel SVG
        ox, oy = 56.0, 326.0
        L = 216.0

        def m_tri(mx, my):
            return (ox + mx * L, oy - my * L)

        A_pt = m_tri(0.0, 1.0)
        B_pt = m_tri(0.0, 0.0)
        C_pt = m_tri(1.0, 0.0)
        D_pt = m_tri(s1, 0.0)
        E_pt = m_tri(1.0 / d0, 1.0 - 1.0 / d0)
        # Check perpendicularity DE perp AC and lengths!
        assert abs(math.dist(A_pt, E_pt) - L) < 1e-9
        assert abs(math.dist(B_pt, D_pt) - math.dist(D_pt, E_pt)) < 1e-9
        assert abs(math.dist(D_pt, E_pt) - math.dist(E_pt, C_pt)) < 1e-9

        # Second fold inside Delta DEC (right angle at E, legs ED and EC of length s1, hyp DC of length d1):
        # Fold ED onto DC from vertex D: E2 on DC at distance s1 from D => C - E2 has length d1 - s1 = s2!
        # Wait: E2 on BC: D is at x = s1, so E2 is at x = s1 + s1 = 2*s1 = 2*sqrt(2) - 2!
        # And D2 on EC at distance s2 from E2: since angle C = 45 deg, D2 E2 perp BC!
        E2_pt = m_tri(s1 + s1, 0.0)
        D2_math_x = 1.0 - s2
        D2_math_y = s2
        D2_pt = m_tri(D2_math_x, D2_math_y)
        assert abs(math.dist(E2_pt, C_pt) / L - s2) < 1e-9
        assert abs(math.dist(D2_pt, E2_pt) / L - s2) < 1e-9
        assert abs(math.dist(D2_pt, C_pt) / L - d2) < 1e-9

        el = []
        el += header(
            "为什么正方形的对角线与边长“不可公度”？几何无限折叠 vs 奇偶反证法",
            "不是尺子刻度不够细，而是根本不存在能把边长 s 与对角线 d 同时量成整数份的共同长度单位 u",
        )

        # ---- Left Card: Geometric Folding (Anthyphairesis) ----
        el.append(card(20, 66, 376, 396))
        el.append(txt(36, 89, "方法一：把边折向对角线（几何辗转相减）", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(296, 73, "永远折不完", fg=BLUE, bg=BLUE_SOFT, w=86, h=22, size=11.3))

        # Ghost upper-right half of the square so reader sees ABC is half of the unit square!
        TopR_pt = m_tri(1.0, 1.0)
        el.append(poly_svg([A_pt, TopR_pt, C_pt], fill="none", stroke=HAIRLINE, sw=1.2, dash="5 4", closed=False))
        el.append(txt(TopR_pt[0] - 6, TopR_pt[1] + 16, "正方形另一半", size=11, color=MUTED, anchor="end"))

        # Main triangle ABC
        el.append(poly_svg([A_pt, B_pt, C_pt], fill=BLUE_SOFT, stroke=BLUE, sw=2.1, fill_opacity=0.35))
        # First smaller isosceles right triangle DEC (orange highlight)
        el.append(poly_svg([D_pt, E_pt, C_pt], fill=ORANGE_SOFT, stroke=ORANGE, sw=2.1, fill_opacity=0.72))
        # Second even smaller isosceles right triangle D2 E2 C (purple highlight)
        el.append(poly_svg([D_pt, D2_pt, C_pt], fill="none", stroke="none", sw=0))
        el.append(poly_svg([D2_pt, E2_pt, C_pt], fill=PURPLE_SOFT, stroke=PURPLE, sw=1.8, fill_opacity=0.85))

        # Right-angle markers at B and E
        el.append(poly_svg([(ox, oy - 12), (ox + 12, oy - 12), (ox + 12, oy)], fill="none", stroke=BLUE, sw=1.3, closed=False))
        # Right angle at E (between EA and ED)
        ux_ea = (A_pt[0] - E_pt[0]) / math.dist(A_pt, E_pt)
        uy_ea = (A_pt[1] - E_pt[1]) / math.dist(A_pt, E_pt)
        ux_ed = (D_pt[0] - E_pt[0]) / math.dist(D_pt, E_pt)
        uy_ed = (D_pt[1] - E_pt[1]) / math.dist(D_pt, E_pt)
        ra = 9.5
        el.append(
            poly_svg(
                [
                    (E_pt[0] + ra * ux_ea, E_pt[1] + ra * uy_ea),
                    (E_pt[0] + ra * (ux_ea + ux_ed), E_pt[1] + ra * (uy_ea + uy_ed)),
                    (E_pt[0] + ra * ux_ed, E_pt[1] + ra * uy_ed),
                ],
                fill="none",
                stroke=ORANGE,
                sw=1.3,
                closed=False,
            )
        )

        # Fold line AD and circular swing arc from B to E centered at A (radius = L)!
        el.append(seg_svg(A_pt, D_pt, color=BLUE, sw=1.6, dash="5 3"))
        el.append(
            f'<path d="M {B_pt[0]:.2f},{B_pt[1]:.2f} A {L:.2f},{L:.2f} 0 0 0 {E_pt[0]:.2f},{E_pt[1]:.2f}" '
            f'fill="none" stroke="{GREEN}" stroke-width="1.8" stroke-dasharray="4 3" marker-end="url(#arr-green)"/>'
        )

        # Vertices & clear labels
        for pt in (A_pt, B_pt, C_pt):
            el.append(dot_svg(pt, r=4.0, fill=CARD_BG, stroke=BLUE, sw=1.8))
        el.append(dot_svg(D_pt, r=4.0, fill=ORANGE, stroke=CARD_BG, sw=1.5))
        el.append(dot_svg(E_pt, r=4.0, fill=ORANGE, stroke=CARD_BG, sw=1.5))
        el.append(dot_svg(D2_pt, r=3.2, fill=PURPLE, stroke=CARD_BG, sw=1.2))
        el.append(dot_svg(E2_pt, r=3.2, fill=PURPLE, stroke=CARD_BG, sw=1.2))

        el.append(txt(A_pt[0] - 10, A_pt[1] + 5, "A", size=12.5, color=INK, anchor="end", weight="700"))
        el.append(txt(B_pt[0] - 10, B_pt[1] + 5, "B", size=12.5, color=INK, anchor="end", weight="700"))
        el.append(txt(C_pt[0] + 9, C_pt[1] + 5, "C", size=12.5, color=INK, weight="700"))
        el.append(txt(D_pt[0] - 4, D_pt[1] + 18, "D", size=12, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(E_pt[0] + 10, E_pt[1] - 5, "E", size=12, color=ORANGE, weight="700", halo=True))
        el.append(txt(E2_pt[0] + 4, E2_pt[1] + 18, "E₂", size=11.5, color=PURPLE, anchor="middle", weight="700"))

        # Segment length annotations
        el.append(txt(ox - 12, (A_pt[1] + B_pt[1]) / 2 + 4, "s", size=12.5, color=BLUE, anchor="end", weight="700"))
        el.append(txt(ox + 72, oy - 134, "AE = s", size=11.8, color=GREEN, weight="700", halo=True))
        el.append(txt(E_pt[0] + 44, E_pt[1] + 34, "余边 EC = d − s", size=11.5, color=ORANGE, weight="700", halo=True))
        el.append(txt((D_pt[0] + C_pt[0]) / 2 - 12, oy + 34, "新斜边 DC = 2s − d", size=11.5, color=ORANGE, anchor="middle", weight="700"))

        # Bottom recurrence summary inside Left Card
        el.append(card(34, 370, 348, 80, rx=7, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 389, "折叠递推：小等腰直角 ΔDEC 满足 s₁ = d−s，d₁ = 2s−d", size=11.3, color=INK, weight="700"))
        el.append(txt(46, 408, "若有共同单位 u 使 s,d 为整数份，余量将产出无穷递降正整数！", size=11.1, color=BODY))
        el.append(txt(46, 427, "辗转相减商序列：[1; 2, 2, 2, …] ⇒ √2 = 1 + 1/(2 + 1/(2 + …))", size=11.1, color=PURPLE, weight="600"))

        # ---- Right Card: Parity Contradiction p^2 = 2q^2 ----
        el.append(card(408, 66, 332, 396))
        el.append(txt(424, 89, "方法二：奇偶性反证法（p² = 2q²）", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(642, 73, "互质却全偶", fg=ORANGE, bg=ORANGE_SOFT, w=86, h=22, size=11.3))

        # Visual area equation: p x p square (divided into 4 k x k quadrants) = two q x q squares
        # Left square: p = 2k, size 76x76 at (432, 114)
        el.append(card(432, 114, 76, 76, rx=3, fill=BLUE_SOFT, stroke=BLUE, sw=2.0))
        el.append(seg_svg((470, 114), (470, 190), color=BLUE, sw=1.3, dash="4 3"))
        el.append(seg_svg((432, 152), (508, 152), color=BLUE, sw=1.3, dash="4 3"))
        el.append(txt(451, 137, "k²", size=11.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(489, 137, "k²", size=11.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(451, 175, "k²", size=11.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(489, 175, "k²", size=11.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(470, 207, "p² = (2k)² = 4k²", size=11.5, color=BLUE, anchor="middle", weight="700"))

        el.append(txt(530, 158, "=", size=15, color=INK, anchor="middle", weight="700"))

        # Two q x q squares of side 54 (~76/sqrt(2)) at (554, 125) and (622, 125)
        el.append(card(554, 125, 54, 54, rx=3, fill=ORANGE_SOFT, stroke=ORANGE, sw=2.0))
        el.append(txt(581, 156, "q²", size=12, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(619, 157, "+", size=13, color=INK, anchor="middle", weight="700"))
        el.append(card(630, 125, 54, 54, rx=3, fill=ORANGE_SOFT, stroke=ORANGE, sw=2.0))
        el.append(txt(657, 156, "q²", size=12, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(619, 207, "2q²（两块 q×q）", size=11.5, color=ORANGE, anchor="middle", weight="700"))

        # Four logical domino cards stacked cleanly without overlap
        chain = [
            (224, "1", BLUE, BLUE_SOFT, "先约到最简分数：设 d/s = p/q，gcd(p, q) = 1"),
            (272, "2", ORANGE, ORANGE_SOFT, "平方得 p² = 2q² ⇒ p² 是偶数 ⇒ p = 2k 必为偶数"),
            (320, "3", GREEN, GREEN_SOFT, "代入 4k² = 2q² ⇒ q² = 2k² ⇒ q = 2m 也必为偶数！"),
            (368, "4", PURPLE, PURPLE_SOFT, "矛盾爆破：p, q 都能被 2 整除，与“互质无公因子”冲突！"),
        ]
        for cy_box, bnum, fg, bg, line_txt in chain:
            el.append(card(424, cy_box, 300, 38, rx=7, fill=CARD_BG, stroke=BORDER))
            el.append(step_badge(442, cy_box + 19, bnum, fg=fg, bg=bg, r=9.5))
            el.append(txt(458, cy_box + 23, line_txt, size=11.2, color=INK, weight="600"))

        el.append(card(424, 416, 300, 34, rx=7, fill=RED_SOFT, stroke=RED, sw=1))
        el.append(txt(574, 437, "结论：不存在任何有理数 p/q 满足 (p/q)² = 2", size=11.5, color=RED, anchor="middle", weight="700"))

        svg = figure(
            476,
            "正方形对角线与边长不可公度的两种严格证明",
            "左图把边长AB=s折到对角线AC=d上得到AE=s与余段EC=d-s，构造出更小的等腰直角三角形DEC（直角边d-s、斜边2s-d），无限自相似折叠对应连分数[1;2,2,2,...]；右图用面积4k²=2q²展示p²=2q²导致p与q同为偶数，与最简分数互质假设矛盾。",
            el,
        )
        write_svg("eudoxus", "square-incommensurable.svg", svg)
        return svg


    # ---------------------------------------------------------------------------
    # 5. Eudoxus Rational Sieve (Definition V.5 & Nested Pell Intervals) SVG
    # ---------------------------------------------------------------------------
    def build_eudoxus_rational_sieve():
        # Probe fractions r = p/q from continued fraction convergents of sqrt(2):
        # (p, q) in [(1, 1), (3, 2), (7, 5), (17, 12), (41, 29)]
        # In Eudoxus's test m*A ? n*B: to compare A/B against p/q, take m = q, n = p!
        # Because q*A ? p*B <=> A/B ? p/q <=> 2*q^2 ? p^2!
        probes = [
            (1, 1, "[1/1, +∞)"),
            (3, 2, "[1/1, 3/2]"),
            (7, 5, "[7/5, 3/2]"),
            (17, 12, "[7/5, 17/12]"),
            (41, 29, "[41/29, 17/12]"),
        ]
        rt2 = math.sqrt(2.0)
        for p, q, _ in probes:
            m, n = q, p
            lhs_sq = 2 * m * m
            rhs_sq = n * n
            assert abs(lhs_sq - rhs_sq) == 1  # Exact Pell convergent!
            assert (lhs_sq > rhs_sq) == (rt2 > Fraction(p, q))

        el = []
        el += header(
            "欧多克斯“有理数筛子”（《几何原本》定义 V.5）：整数倍同步拷问",
            "不用写出 √2，只拿正整数倍 mA 与 nB、mC 与 nD 逐轮比大小；所有有理数筛孔回答一致 ⇔ A:B = C:D",
        )

        # ---- Top Card: Step-by-step Comparison Table ----
        el.append(card(20, 66, 720, 232))
        el.append(txt(36, 90, "两组正方形同步过筛：小正方形 (A=d₁, B=s₁) vs 大正方形 (C=d₂, D=s₂)", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(572, 73, "mA ≷ nB ⇔ mC ≷ nD", fg=BLUE, bg=BLUE_SOFT, w=154, h=22, size=11.3))

        # Table header row
        el.append(card(34, 102, 692, 28, rx=5, fill=SLATE_SOFT, stroke=BORDER))
        cols_x = [46, 152, 282, 424, 574]
        headers_t = ["有理探针 n/m", "取倍数 (m, n)", "整数平方核验 2m² vs n²", "两组比赛同步判决", "夹出的有理区间"]
        for cx_h, ht in zip(cols_x, headers_t):
            el.append(txt(cx_h, 120, ht, size=11.5, color=INK, weight="700"))

        for idx, (p, q, bracket_s) in enumerate(probes):
            m, n = q, p
            ry = 148 + idx * 29
            if idx % 2 == 1:
                el.append(f'<rect x="34" y="{ry - 17}" width="692" height="27" fill="{BG}"/>')
            lhs = 2 * m * m
            rhs = n * n
            gt = lhs > rhs
            sym = ">" if gt else "<"
            col = BLUE if gt else ORANGE
            tag = f"{p}/{q} ≈ {p / q:.4f}" if q > 1 else "1/1 = 1.0000"
            el.append(txt(cols_x[0], ry, tag, size=11.5, color=INK, weight="600", cls="mono"))
            el.append(txt(cols_x[1], ry, f"m={m}, n={n}", size=11.5, color=BODY, cls="mono"))
            el.append(txt(cols_x[2], ry, f"{lhs} {sym} {rhs}（差 {lhs - rhs:+d}）", size=11.5, color=col, weight="700", cls="mono"))
            el.append(txt(cols_x[3], ry, f"{m}A {sym} {n}B  且  {m}C {sym} {n}D", size=11.5, color=col, weight="700", cls="mono"))
            el.append(txt(cols_x[4], ry, bracket_s, size=11.5, color=GREEN if idx >= 2 else SLATE, weight="700", cls="mono"))

        # ---- Bottom Card: Nested Interval Funnel on Number Line ----
        el.append(card(20, 310, 720, 214))
        el.append(txt(36, 334, "有理区间层层收口：[1, 3/2] ⊃ [7/5, 3/2] ⊃ [7/5, 17/12] ⊃ [41/29, 17/12]", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(592, 317, "永无平局却唯一锁定", fg=GREEN, bg=GREEN_SOFT, w=134, h=22, size=11.3))

        # Left sub-axis: [0.96, 1.54] mapped to x in [52, 412]
        ax0, ax1 = 52.0, 412.0
        vmin, vmax = 0.96, 1.54

        def map_main(v):
            return ax0 + (v - vmin) / (vmax - vmin) * (ax1 - ax0)

        y_axis = 468.0
        el.append(seg_svg((ax0, y_axis), (ax1, y_axis), color=SLATE, sw=1.8))

        # Exact target vertical line at sqrt(2)
        x_rt2 = map_main(rt2)
        el.append(seg_svg((x_rt2, 354), (x_rt2, y_axis + 8), color=RED, sw=2.0, dash="4 3"))
        el.append(txt(x_rt2, 351, "A:B = √2", size=11.5, color=RED, anchor="middle", weight="700"))

        # Nested horizontal bars above the main axis
        bars = [
            (366, 1.0, 1.5, "第 1–2 筛：[1, 3/2]，宽 0.500", BLUE_SOFT, BLUE),
            (396, 1.4, 1.5, "第 3 筛：[7/5, 3/2]，宽 0.100", GREEN_SOFT, GREEN),
            (426, 1.4, 17.0 / 12.0, "第 4 筛：[7/5, 17/12]，宽 0.0167", PURPLE_SOFT, PURPLE),
        ]
        for by, lo, hi, blabel, bfill, bstroke in bars:
            xlo, xhi = map_main(lo), map_main(hi)
            assert xlo < x_rt2 < xhi
            el.append(card(round(xlo, 2), by, round(xhi - xlo, 2), 18, rx=4, fill=bfill, stroke=bstroke, sw=1.5))
            if hi - lo < 0.15:
                el.append(txt(xlo - 8, by + 13, blabel, size=11.2, color=bstroke, anchor="end", weight="600"))
            else:
                el.append(txt((xlo + xhi) / 2, by + 13, blabel, size=11.2, color=INK, anchor="middle", weight="600"))

        # Ticks on main axis: 1/1, 7/5, 3/2
        for val, lbl, col, dy in ((1.0, "1/1", BLUE, 20), (1.4, "7/5 (1.4)", BLUE, 20), (1.5, "3/2 (1.5)", ORANGE, 20)):
            xv = map_main(val)
            el.append(seg_svg((xv, y_axis - 5), (xv, y_axis + 5), color=col, sw=1.8))
            el.append(txt(xv, y_axis + dy, lbl, size=11.3, color=col, anchor="middle", weight="700"))

        el.append(txt(232, 510, "宏观数轴窗口 [0.96, 1.54]", size=11.2, color=MUTED, anchor="middle"))

        # Right subcard: Magnified zoom [1.4125, 1.4175] showing [41/29, 17/12]!
        el.append(card(436, 352, 290, 158, rx=8, fill=BG, stroke=BORDER, dash="4 3"))
        el.append(txt(581, 372, "局部放大镜 [1.4125, 1.4175]", size=12, color=INK, anchor="middle", weight="700"))

        zx0, zx1 = 456.0, 706.0
        zmin, zmax = 1.4125, 1.4175

        def map_zoom(v):
            return zx0 + (v - zmin) / (zmax - zmin) * (zx1 - zx0)

        zy = 446.0
        x_41_29 = map_zoom(41.0 / 29.0)
        x_17_12 = map_zoom(17.0 / 12.0)
        z_rt2 = map_zoom(rt2)
        assert zx0 < x_41_29 < z_rt2 < x_17_12 < zx1

        el.append(card(round(x_41_29, 2), 404, round(x_17_12 - x_41_29, 2), 22, rx=4, fill=GREEN_SOFT, stroke=GREEN, sw=1.6))
        el.append(txt((x_41_29 + x_17_12) / 2, 419, "宽仅 1/348 ≈ 0.0029", size=11.1, color=GREEN, anchor="middle", weight="700"))

        el.append(seg_svg((zx0, zy), (zx1, zy), color=SLATE, sw=1.8))
        el.append(seg_svg((z_rt2, 384), (z_rt2, zy + 8), color=RED, sw=2.1, dash="4 3"))
        el.append(dot_svg((z_rt2, zy), r=4.2, fill=CARD_BG, stroke=RED, sw=2.0))
        el.append(txt(z_rt2, 396, "√2 ≈ 1.41421", size=11.2, color=RED, anchor="middle", weight="700", halo=True))

        el.append(dot_svg((x_41_29, zy), r=4.2, fill=BLUE, stroke=CARD_BG, sw=1.5))
        el.append(txt(x_41_29, zy + 20, "41/29", size=11.3, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(x_41_29, zy + 35, "1.4138", size=11, color=MUTED, anchor="middle", cls="mono"))

        el.append(dot_svg((x_17_12, zy), r=4.2, fill=ORANGE, stroke=CARD_BG, sw=1.5))
        el.append(txt(x_17_12, zy + 20, "17/12", size=11.3, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(x_17_12, zy + 35, "1.4167", size=11, color=MUTED, anchor="middle", cls="mono"))

        svg = figure(
            538,
            "欧多克斯比例定义V.5的有理数筛子与渐进分数区间套",
            "上图按佩尔渐进分数1/1、3/2、7/5、17/12、41/29依次检验整数倍mA与nB、mC与nD的大小关系，2m²与n²仅相差±1且两组正方形判决完全同步；下图在数轴与局部放大镜上展示有理区间[1,3/2]⊃[7/5,3/2]⊃[7/5,17/12]⊃[41/29,17/12]层层收口锁定√2。",
            el,
        )
        write_svg("eudoxus", "eudoxus-rational-sieve.svg", svg)
        return svg


    # ---------------------------------------------------------------------------
    # 6. Dedekind Cut Line, Archimedean Axiom & Cauchy Sequence Bridge SVG
    # ---------------------------------------------------------------------------
    def build_dedekind_cut_line():
        rt2 = math.sqrt(2.0)
        # Verify Dedekind cut class memberships and Cauchy width shrinkage
        left_rats = [Fraction(1, 1), Fraction(7, 5), Fraction(41, 29), Fraction(239, 169)]
        right_rats = [Fraction(2, 1), Fraction(3, 2), Fraction(17, 12), Fraction(99, 70)]
        for q in left_rats:
            assert q * q < 2
        for q in right_rats:
            assert q * q > 2
        widths = [float(b - a) for a, b in zip(left_rats, right_rats)]
        assert widths[-1] < 0.0003 and all(widths[i + 1] < widths[i] for i in range(len(widths) - 1))

        el = []
        el += header(
            "戴德金分割（1872）：从“比较有理数”到“把切口本身定义为实数”",
            "对比有理切口 3/2 与无理针眼缺口 √2，并看清阿基米德公理与柯西基本列如何共同织出完备实数轴 ℝ",
        )

        x_left, x_right = 56.0, 704.0

        def map_cut(v, vmin=0.60, vmax=2.15):
            return x_left + (v - vmin) / (vmax - vmin) * (x_right - x_left)

        # ---- Panel 1: Rational Cut at 3/2 ----
        el.append(card(20, 66, 720, 128))
        el.append(txt(36, 89, "对照一：有理数切口（以 3/2 为例）——右集合自带最小有理数端点", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(562, 73, "已有现成有理数 3/2", fg=SLATE, bg=SLATE_SOFT, w=162, h=22, size=11.3))

        y1 = 142.0
        xc_rat = map_cut(1.5)
        # Left ray L_{3/2} in BLUE, Right ray U_{3/2} in ORANGE
        el.append(seg_svg((x_left, y1), (xc_rat - 5, y1), color=BLUE, sw=3.2))
        el.append(seg_svg((xc_rat, y1), (x_right, y1), color=ORANGE, sw=3.2))
        el.append(seg_svg((xc_rat, 106), (xc_rat, 178), color=SLATE, sw=1.5, dash="4 3"))

        # Open circle on Left (no max in L), Solid dot on Right (min U = 3/2!)
        el.append(dot_svg((xc_rat - 8, y1), r=4.5, fill=CARD_BG, stroke=BLUE, sw=2.0))
        el.append(dot_svg((xc_rat, y1), r=5.2, fill=ORANGE, stroke=CARD_BG, sw=1.6))

        el.append(txt(206, 124, "左集 L = { q ∈ ℚ : q < 3/2 }（无最大数）", size=11.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(548, 124, "右集 U = { q ∈ ℚ : q ≥ 3/2 }（有最小数 min U = 3/2！）", size=11.5, color=ORANGE, anchor="middle", weight="700"))

        for v, s in ((1.0, "1"), (1.25, "5/4"), (1.5, "3/2（实心归 U）"), (1.75, "7/4"), (2.0, "2")):
            xv = map_cut(v)
            el.append(seg_svg((xv, y1 - 4), (xv, y1 + 4), color=SLATE, sw=1.4))
            el.append(txt(xv, y1 + 22, s, size=11.2, color=ORANGE if v == 1.5 else MUTED, anchor="middle", weight="700" if v == 1.5 else None))

        # ---- Panel 2: Irrational Cut at sqrt(2) Pinhole Gap ----
        el.append(card(20, 206, 720, 166))
        el.append(txt(36, 229, "对照二：无理数切口（q² < 2 与 q² > 2）——有理数轴 ℚ 在此露出“针眼缺口”！", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(pill(550, 213, "令切口 (L, U) ≡ √2 ∈ ℝ", fg=RED, bg=RED_SOFT, w=174, h=22, size=11.3))

        y2 = 294.0
        xc_irr = map_cut(rt2)
        el.append(seg_svg((x_left, y2), (xc_irr - 7, y2), color=BLUE, sw=3.4))
        el.append(seg_svg((xc_irr + 7, y2), (x_right, y2), color=ORANGE, sw=3.4))

        # Scissors / cut line through the pinhole gap
        el.append(seg_svg((xc_irr, 246), (xc_irr, 344), color=RED, sw=2.0, dash="4 3"))
        # Pinhole gap ring in Q
        el.append(dot_svg((xc_irr, y2), r=5.6, fill=CARD_BG, stroke=RED, sw=2.2))

        el.append(txt(196, 266, "L = { q<0 或 q²<2 }：无最大有理数！", size=11.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(556, 266, "U = { q>0 且 q²>2 }：也无最小有理数！", size=11.5, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(xc_irr, 252, "ℚ 中空缺针眼，ℝ 补上 sup L = √2", size=11.3, color=RED, anchor="middle", weight="700", halo=True))

        # Sample rational points crowding toward the pinhole from left and right
        crowd_pts = [
            (0.8, "4/5", BLUE, 20),
            (1.0, "1", BLUE, 20),
            (1.25, "5/4", BLUE, 20),
            (1.4, "7/5", BLUE, -12),
            (17.0 / 12.0, "17/12", ORANGE, 36),
            (1.5, "3/2", ORANGE, -12),
            (1.75, "7/4", ORANGE, 20),
            (2.0, "2", ORANGE, 20),
        ]
        for v, s, col, dy in crowd_pts:
            xv = map_cut(v)
            el.append(dot_svg((xv, y2), r=3.2, fill=col, stroke=CARD_BG, sw=1.1))
            el.append(txt(xv, y2 + dy, s, size=11.1, color=col, anchor="middle", weight="600"))

        el.append(
            txt(
                380,
                356,
                "完备性本质：有理数虽然稠密却遍布“无端点切口”；实数轴 ℝ 让每一个戴德金分割都拥有最小上界 sup L",
                size=11.3,
                color=BODY,
                anchor="middle",
                weight="600",
            )
        )

        # ---- Panel 3: Two Bridges — Archimedean Axiom + Cauchy Sequences ----
        el.append(card(20, 384, 352, 138))
        el.append(txt(36, 407, "地基防线：阿基米德公理排除非零无穷小", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(txt(36, 431, "若存在正无穷小 ε > 0（满足对一切正整数 m 都有", size=11.3, color=BODY))
        el.append(txt(36, 450, "m·ε < 1），则 1 与 1+ε 之间插不进任何有理数 n/m，", size=11.3, color=BODY))
        el.append(txt(36, 469, "两数会共用同一个有理数分割！", size=11.3, color=ORANGE, weight="700"))
        el.append(card(36, 480, 320, 30, rx=6, fill=BLUE_SOFT, stroke=BLUE, sw=1))
        el.append(txt(196, 499, "阿基米德性质：∃m 使 m(y−x) > 1 ⇒ 必有 n/m 隔开 x, y", size=11.1, color=BLUE, anchor="middle", weight="700"))

        el.append(card(388, 384, 352, 138))
        el.append(txt(404, 407, "殊途同归：从两侧夹逼走向柯西基本列", size=PANEL_TITLE, color=INK, weight="700"))
        el.append(txt(404, 431, "从左集 L 挑递增有理数 aₖ = 1, 7/5, 41/29, 239/169, …", size=11.3, color=BODY))
        el.append(txt(404, 450, "项间距离 |aⱼ − aₖ| → 0，构成有理“柯西序列”，", size=11.3, color=BODY))
        el.append(txt(404, 469, "在 ℚ 内无家可归，在 ℝ 内收敛向同一极限 √2！", size=11.3, color=GREEN, weight="700"))
        el.append(card(404, 480, 320, 30, rx=6, fill=GREEN_SOFT, stroke=GREEN, sw=1))
        el.append(txt(564, 499, "戴德金分割完备化 ⇔ 康托尔—柯西序列完备化（同构）", size=11.1, color=GREEN, anchor="middle", weight="700"))

        svg = figure(
            536,
            "戴德金分割、阿基米德公理与柯西基本列的实数完备化图解",
            "上图展示有理切口3/2的右集U自带最小数3/2；中图展示无理切口q²<2与q²>2在有理数轴Q上留出针眼缺口，戴德金将切口本身定义为√2从而实现最小上界完备性；下图左栏说明阿基米德公理排除非零无穷小以保证有理数能隔开不同实数，右栏连接康托尔-柯西序列构造。",
            el,
        )
        write_svg("eudoxus", "dedekind-cut-line.svg", svg)
        return svg


    # ---------------------------------------------------------------------------
    # Strict Automated Text-Overlap & UX Auditor
    # ---------------------------------------------------------------------------
    def estimate_text_width(s, font_size):
        w = 0.0
        for ch in s:
            if ord(ch) > 127:
                w += 0.96 * font_size
            elif ch in "il.,:;!|' ":
                w += 0.34 * font_size
            else:
                w += 0.58 * font_size
        return w


    def assert_no_text_overlaps(svg_str, name):
        root = ET.fromstring(svg_str)
        ns = "{http://www.w3.org/2000/svg}"
        boxes = []
        for t in root.iter(f"{ns}text"):
            content = "".join(t.itertext()).strip()
            if not content:
                continue
            x = float(t.attrib["x"])
            y = float(t.attrib["y"])
            sz = float(t.attrib.get("font-size", "12"))
            anc = t.attrib.get("text-anchor", "start")
            tw = estimate_text_width(content, sz)
            if anc == "middle":
                x0, x1 = x - tw / 2.0, x + tw / 2.0
            elif anc == "end":
                x0, x1 = x - tw, x
            else:
                x0, x1 = x, x + tw
            y0, y1 = y - 0.80 * sz, y + 0.18 * sz
            assert 2.0 <= x0 and x1 <= WIDTH - 2.0, f"[{name}] Text out of horizontal bounds: '{content}' ({x0:.1f}..{x1:.1f})"
            boxes.append((x0, y0, x1, y1, content))

        for i in range(len(boxes)):
            ax0, ay0, ax1, ay1, sa = boxes[i]
            for j in range(i + 1, len(boxes)):
                bx0, by0, bx1, by1, sb = boxes[j]
                ix = min(ax1, bx1) - max(ax0, bx0)
                iy = min(ay1, by1) - max(ay0, by0)
                if ix > 2.5 and iy > 2.0:
                    raise AssertionError(
                        f"[{name}] Text overlap ({ix:.1f}x{iy:.1f}px) between '{sa}' and '{sb}'"
                    )

    return {
        "pascal": (
            ("pascal-menelaus-proof.svg", build_pascal_menelaus_proof),
            ("pappus-two-lines.svg", build_pappus_two_lines),
            ("brianchon-dual.svg", build_brianchon_dual),
        ),
        "eudoxus": (
            ("square-incommensurable.svg", build_square_incommensurable),
            ("eudoxus-rational-sieve.svg", build_eudoxus_rational_sieve),
            ("dedekind-cut-line.svg", build_dedekind_cut_line),
        ),
        "audit_overlap": assert_no_text_overlaps,
    }


@register("honeycomb", "蜂巢六边形猜想：等面积网格周长、Lloyd松弛与公式核验", "geometry_analysis")
def build_honeycomb():
    def polygon(cx, cy, radius, sides, rotation=-math.pi / 2, fill=BLUE_SOFT, stroke=BLUE):
        pts = []
        for i in range(sides):
            angle = rotation + i * 2 * math.pi / sides
            pts.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
        return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'

    # Equal-area comparison: A = 1.
    els = header(
        "同面积铺满平面：边界越短，保存蜂蜜所用的蜂蜡越少",
        "面积统一为 1；正三角形、正方形、正六边形只比较周长。",
    )
    cards = [
        (20, "正三角形", ORANGE, ORANGE_SOFT, "边长 1.519", "周长 4.559", 3),
        (264, "正方形", SLATE, SLATE_SOFT, "边长 1.000", "周长 4.000", 4),
        (508, "正六边形", GREEN, GREEN_SOFT, "边长 0.620", "周长 3.722", 6),
    ]
    for x, title, fg, bg, size_text, per_text, sides in cards:
        els.append(card(x, 62, 232, 270))
        els.append(txt(x + 116, 88, title, 13.5, INK, "middle", "700"))
        cy = 174
        radius = 74 if sides == 3 else (78 if sides == 4 else 82)
        els.append(polygon(x + 116, cy, radius, sides, fill=bg, stroke=fg))
        els.append(txt(x + 116, 282, size_text, 12, MUTED, "middle"))
        els.append(pill(x + 116 - 58, 300, per_text, fg=fg, bg=bg, w=116, h=23, size=11.5))
    els.append(txt(380, 350, "三者面积均为 1：同面积下，正六边形周长最短。", 12, BODY, "middle", "700"))
    comparison = figure(
        370,
        "正三角形、正方形与正六边形的等面积周长比较",
        "面积均为1时，正三角形周长约4.559、正方形周长4、正六边形周长约3.722。",
        els,
    )
    write_svg("honeycomb", "equal-area-tile-perimeter.svg", comparison)

    # Lloyd relaxation stages: deliberately schematic cells and a regular hexagonal terminal state.
    els = header(
        "劳埃德松弛：随机点集先变成沃罗诺伊区域，再向质心移动",
        "上方是区域边界，下方的点是下一轮的几何质心；重复两步直到点、区域质心趋于一致。",
    )
    stages = [
        (20, "① 随机种子", "不规则区域", "random"),
        (220, "② 画沃罗诺伊边界", "边界变直", "voronoi"),
        (420, "③ 移到各自质心", "大小趋于均匀", "centroid"),
        (620, "④ 质心终态", "近似正六边形", "hex"),
    ]
    random_points = [(64, 140), (88, 118), (112, 154), (52, 174), (100, 190), (72, 215)]
    for x, title, detail, stage in stages:
        w = 120
        els.append(card(x, 62, w, 250))
        els.append(txt(x + w / 2, 84, title, 11.8, INK, "middle", "700"))
        cx = x + w / 2
        cy = 174
        if stage == "random":
            for px, py in random_points:
                px -= 20
                els.append(f'<polygon points="{cx-45},{cy-38} {cx+35},{cy-50} {cx+48},{cy+30} {cx-32},{cy+48}" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1"/>')
                els.append(f'<circle cx="{px}" cy="{py}" r="3" fill="{ORANGE}"/>')
        elif stage == "voronoi":
            for dx, dy, radius in [(-25,-25,32),(25,-25,32),(-25,25,32),(25,25,32),(0,0,28)]:
                els.append(polygon(cx + dx, cy + dy, radius, 6, fill=BLUE_SOFT, stroke=BLUE))
        elif stage == "centroid":
            for dx, dy in [(-30,-28),(30,-28),(-30,28),(30,28),(0,0)]:
                els.append(polygon(cx + dx, cy + dy, 27, 6, fill=GREEN_SOFT, stroke=GREEN))
        else:
            radius = 23
            for row, dxs in enumerate(((-30,), (-15,15), (-30,30), (-15,15))):
                dy = (row - 1.5) * 38
                for dx in dxs:
                    els.append(polygon(cx + dx, cy + dy, radius, 6, fill=GREEN_SOFT, stroke=GREEN))
            els.append(txt(cx, cy + 112, "约 12 °", 10.5, MUTED, "middle"))
        els.append(txt(x + w / 2, 292, detail, 11.2, MUTED, "middle"))
    els.append(txt(380, 328, "沃罗诺伊划分 → 质心；质心移动 → 重新划分。", 12, BODY, "middle", "700"))
    lloyd = figure(
        348,
        "劳埃德算法从随机点集松弛为规则蜂窝状区域",
        "四个示意阶段展示随机点、沃罗诺伊边界、质心移动和近似正六边形终态；仅示意演化，不代表严格收敛证明。",
        els,
    )
    write_svg("honeycomb", "lloyd-relaxation.svg", lloyd)

    els = header(
        "内切圆半径 r 与正六边形的两组度量",
        "边长记为 a；从六个中心角为 60° 的等腰三角形即可核对。",
    )
    els.append(card(20, 62, 720, 230))
    cx, cy = 160, 184
    els.append(polygon(cx, cy, 82, 6, fill=GREEN_SOFT, stroke=GREEN))
    els.append(f'<circle cx="{cx}" cy="{cy}" r="71" fill="none" stroke="{ORANGE}" stroke-width="2" stroke-dasharray="5 4"/>')
    els.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-71}" stroke="{BLUE}" stroke-width="2" marker-end="url(#arr-blue)"/>')
    els.append(txt(cx + 8, cy - 38, "r", 13, BLUE, weight="700"))
    els.append(txt(cx, cy + 112, "内切圆半径 r", 12, MUTED, "middle"))
    els.append(txt(320, 105, "边长与内切圆半径", 13.5, INK, weight="700"))
    els.append(txt(320, 132, "r = (√3 / 2)a；所以 a = 2r / √3", 13, BODY))
    els.append(txt(320, 168, "面积：A = 6 × (1/2)ar = 2√3 r²", 13, GREEN, weight="700"))
    els.append(txt(320, 202, "周长：P = 6a = 4√3 r", 13, GREEN, weight="700"))
    els.append(txt(320, 236, "代回 a：A = 3√3a²/2，P = 6a", 12, MUTED))
    formulas = figure(
        312,
        "正六边形内切圆半径与面积周长公式",
        "正六边形由六个等边三角形组成；内切圆半径 r 等于边长乘根号三除以二。",
        els,
    )
    write_svg("honeycomb", "hexagon-r-formulas.svg", formulas)

@register("pascal-hexagon", "帕斯卡神秘六边形：梅涅劳斯与圆幂证明、帕普斯退化与布利安桑对偶", "geometry_analysis")
def build_pascal_hexagon():
    suite = _projective_and_eudoxus_suite()
    for fname, fn in suite["pascal"]:
        svg = fn()
        suite["audit_overlap"](svg, fname)


@register("eudoxus-cuts", "欧多克斯比例论与戴德金分割：正方形不可公度、有理筛子与实数完备化", "geometry_analysis")
def build_eudoxus_cuts():
    suite = _projective_and_eudoxus_suite()
    for fname, fn in suite["eudoxus"]:
        svg = fn()
        suite["audit_overlap"](svg, fname)


@register("geodesics-great-circle", "测地线与大圆航线：胶带零侧偏、北极航线动画、克莱罗缠绕、WGS84椭球与四大应用", "geometry_analysis")
def build_geodesics_great_circle():
    TOPIC = "geodesics-great-circle"
    RED = "#b91c1c"
    RED_SOFT = "#fef2f2"
    TEAL = "#0f766e"
    TEAL_SOFT = "#f0fdfa"

    extra_markers = f"""
    <marker id="arr-green" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
      <path d="M0,0.6 L6.5,3.5 L0,6.4 Z" fill="{GREEN}"/>
    </marker>
    <marker id="arr-purple" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
      <path d="M0,0.6 L6.5,3.5 L0,6.4 Z" fill="{PURPLE}"/>
    </marker>
    <marker id="arr-red" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
      <path d="M0,0.6 L6.5,3.5 L0,6.4 Z" fill="{RED}"/>
    </marker>
    """

    # Exact spherical / WGS-84 constants asserted across all figures
    R_EARTH = 6371.0
    LAT1, LON1 = math.radians(40.080), math.radians(116.585)   # Beijing PEK
    LAT2, LON2 = math.radians(40.641), math.radians(-73.778)   # New York JFK
    DLON_EAST = (LON2 - LON1) % (2.0 * math.pi)
    HAV = math.sin((LAT2 - LAT1) / 2.0) ** 2 + math.cos(LAT1) * math.cos(LAT2) * math.sin(DLON_EAST / 2.0) ** 2
    SIGMA_12 = 2.0 * math.asin(math.sqrt(HAV))
    D_GC = R_EARTH * SIGMA_12
    ALPHA1 = math.degrees(
        math.atan2(
            math.sin(DLON_EAST) * math.cos(LAT2),
            math.cos(LAT1) * math.sin(LAT2) - math.sin(LAT1) * math.cos(LAT2) * math.cos(DLON_EAST),
        )
    ) % 360.0
    LAT_VERTEX = math.degrees(math.acos(abs(math.cos(LAT1) * math.sin(math.radians(ALPHA1)))))
    DPSI = math.log(math.tan(math.pi / 4.0 + LAT2 / 2.0) / math.tan(math.pi / 4.0 + LAT1 / 2.0))
    Q_RHUMB = (LAT2 - LAT1) / DPSI
    D_RHUMB = R_EARTH * math.hypot(LAT2 - LAT1, Q_RHUMB * DLON_EAST)

    assert 10970.0 < D_GC < 10985.0
    assert 7.8 < ALPHA1 < 8.1
    assert 83.8 < LAT_VERTEX < 84.1
    assert 14365.0 < D_RHUMB < 14380.0

    # ------------------------------------------------------------------
    # 1. ant-ribbon-geodesic-curvature.svg
    # ------------------------------------------------------------------
    def build_fig1_ant_ribbon():
        # Verify geodesic curvature on parallel phi: kappa_g = tan(phi)/R
        kg_60 = math.tan(math.radians(60.0))  # sqrt(3) in unit-R
        assert abs(kg_60 - math.sqrt(3.0)) < 1e-9

        el = []
        el += header(
            "曲面上什么叫“走直线”？二维蚂蚁的零侧偏法则（κ_g = 0）与三大反直觉真相",
            "把空间加速度拆成“压脚底板的法曲率 κ_n”和“左右打方向盘的测地曲率 κ_g”：只禁掉左右打轮就是测地线",
        )

        # Left Panel: Sphere ribbon & acceleration decomposition
        el.append(card(20, 66, 360, 326))
        el.append(txt(36, 90, "地球仪贴胶带实验：大圆 vs 60°N 纬线圈", size=12.4, color=INK, weight="700"))

        cx, cy, rad = 186.0, 214.0, 88.0
        el.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="#f1f5f9" stroke="#475569" stroke-width="1.4"/>')
        # Equator Great Circle (kappa_g = 0, flat tape!)
        el.append(
            f'<path d="M {cx-rad},{cy} A {rad},26 0 0,0 {cx+rad},{cy}" fill="none" stroke="{BLUE}" stroke-width="3.2"/>'
        )
        el.append(
            f'<path d="M {cx-rad},{cy} A {rad},26 0 0,1 {cx+rad},{cy}" fill="none" stroke="{BLUE}" stroke-width="1.3" stroke-dasharray="4 4"/>'
        )

        # 60N Small Circle parallel (y shifted up by rad*sin60 = 76.2? Use 3D tilt so 60N is clearly visible at cy-48, rx=52)
        py60 = cy - 48.0
        rx60 = math.sqrt(rad * rad - 48.0 * 48.0)  # exact chord half-width = 73.76!
        el.append(
            f'<path d="M {cx-rx60:.1f},{py60} A {rx60:.1f},16 0 0,0 {cx+rx60:.1f},{py60}" fill="none" stroke="{ORANGE}" stroke-width="2.6" stroke-dasharray="5 3"/>'
        )
        # Center of Earth O
        el.append(f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="{INK}"/>')
        el.append(txt(cx + 8, cy - 4, "球心 O", size=9.8, color=SLATE, weight="600"))

        # Vectors at 60N point P
        px, py = cx - 14.0, py60 + 15.2
        el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="{ORANGE}" stroke="#fff" stroke-width="1.2"/>')
        # Normal vector inward (-N) toward O, and sideways kappa_g vector along surface!
        el.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px+34:.1f}" y2="{py+2:.1f}" stroke="{INK}" stroke-width="1.8" marker-end="url(#arr-muted)"/>')
        el.append(txt(px + 38, py + 5, "前进 T", size=9.6, color=INK, weight="700"))
        el.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px-6:.1f}" y2="{py-28:.1f}" stroke="{RED}" stroke-width="2.0" marker-end="url(#arr-red)"/>')
        el.append(txt(px - 10, py - 33, "必须向北猛打轮 κ_g≠0!", size=9.6, color=RED, anchor="middle", weight="700", halo=True))

        # Labels for Equator vs 60N
        el.append(txt(cx, cy + 40, "过球心大圆：κ_g = 0（胶带平贴不起皱）", size=10.2, color=BLUE, anchor="middle", weight="700"))

        # Vector split formula box at bottom of left panel
        el.append(card(34, 308, 332, 72, rx=8, fill=BLUE_SOFT, stroke=BLUE, sw=1.0))
        el.append(txt(46, 327, "三维加速度分解：γ''(s) = κ_n·N  +  κ_g·(N × T)", size=10.2, color=BLUE, weight="700", cls="mono"))
        el.append(txt(46, 347, "• κ_n（法曲率）：曲面托住脚底上下弯，二维蚂蚁浑然不觉；", size=9.6, color=BODY))
        el.append(txt(46, 366, "• κ_g = 0（测地曲率为零）：左右零打轮 = 曲面上的“真直线”！", size=9.6, color=INK, weight="700"))

        # Right Panel: Three counter-examples proving Geodesic != Globally Unique Shortest Path
        el.append(card(396, 66, 344, 326))
        el.append(txt(412, 90, "三大反直觉：测地线 ≠ 唯一全局最短路！", size=12.4, color=INK, weight="700"))

        cases = [
            (
                1,
                "球面大圆的“短弧 vs 绕地球背面长弧”",
                BLUE,
                BLUE_SOFT,
                "北京→纽约沿大圆短弧 10,978 km 最短；反方向绕南极",
                f"走同一大圆长弧 {2*math.pi*R_EARTH - D_GC:,.0f} km 处处 κ_g=0，也是测地线却非最短！",
            ),
            (
                2,
                "共轭点奇观：北极到南极有无穷多条最短线",
                PURPLE,
                PURPLE_SOFT,
                "从北极出发沿任意一条经线直走 20,004 km 都能到南极，",
                "每一条经线都是等长最短测地线（最短路未必唯一）！",
            ),
            (
                3,
                "平纸卷圆柱：无穷多条螺旋测地线同连 A、B",
                GREEN,
                GREEN_SOFT,
                "把圆柱剪开展平（高斯曲率 K=0 内蕴不变）：直母线、",
                "绕 1 圈螺旋、绕 N 圈螺旋展开全是直线，皆为测地线！",
            ),
        ]

        cy_box = 104
        for num, title_s, fg, bg, l1, l2 in cases:
            el.append(card(410, cy_box, 316, 86, rx=8, fill=bg, stroke=fg, sw=1.1))
            el.append(step_badge(428, cy_box + 20, num, fg=fg, bg="#ffffff", r=9.5))
            el.append(txt(444, cy_box + 24, title_s, size=10.8, color=fg, weight="700"))
            el.append(txt(420, cy_box + 48, l1, size=9.8, color=BODY))
            el.append(txt(420, cy_box + 68, l2, size=9.8, color=INK, weight="600"))
            cy_box += 96

        svg = figure(
            406,
            "曲面测地曲率归零原理与测地线不等于全局唯一最短路的三大反例",
            "左图对比地球仪上过球心的大圆（κ_g=0，胶带平贴）与北纬60度纬线圈（κ_g≠0，必须向北打方向盘）；右图列出球面优弧、南北极无穷经线与圆柱面螺旋线三个反例。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "ant-ribbon-geodesic-curvature.svg", svg)

    # ------------------------------------------------------------------
    # 2. beijing-newyork-great-circle-anim.svg (Time-calibrated CSS anim!)
    # ------------------------------------------------------------------
    def build_fig2_beijing_ny_anim():
        # Sample exact points along Great Circle & Eastward Rhumb Line from PEK to JFK
        # Unit 3D vectors on sphere:
        def ll_to_vec(lat, lon):
            return (
                math.cos(lat) * math.cos(lon),
                math.cos(lat) * math.sin(lon),
                math.sin(lat),
            )

        v1 = ll_to_vec(LAT1, LON1)
        v2 = ll_to_vec(LAT2, LON2)

        gc_ll = []
        n_pts = 60
        for i in range(n_pts + 1):
            f = i / n_pts
            a_w = math.sin((1.0 - f) * SIGMA_12) / math.sin(SIGMA_12)
            b_w = math.sin(f * SIGMA_12) / math.sin(SIGMA_12)
            vx = a_w * v1[0] + b_w * v2[0]
            vy = a_w * v1[1] + b_w * v2[1]
            vz = a_w * v1[2] + b_w * v2[2]
            lat = math.atan2(vz, math.hypot(vx, vy))
            lon = math.atan2(vy, vx)  # in [-pi, pi]
            # Continuous unwrapped east longitude from LON1 (~2.035 rad) to LON1 + DLON_EAST (~4.996 rad)
            lon_u = lon if lon >= 0 else lon + 2.0 * math.pi
            gc_ll.append((lat, lon_u))

        rhumb_ll = []
        for i in range(n_pts + 1):
            f = i / n_pts
            lat = LAT1 + f * (LAT2 - LAT1)
            lon_u = LON1 + f * DLON_EAST
            rhumb_ll.append((lat, lon_u))

        # Orthographic North-Polar tilted globe projection centered at lat0=68N, lon0=200E (-160W, Bering Strait!)
        lat0, lon0 = math.radians(68.0), math.radians(201.0)
        gx0, gy0, grad = 186.0, 214.0, 108.0

        def ortho_proj(lat, lon):
            dl = lon - lon0
            x = grad * math.cos(lat) * math.sin(dl)
            y = -grad * (math.cos(lat0) * math.sin(lat) - math.sin(lat0) * math.cos(lat) * math.cos(dl))
            cos_c = math.sin(lat0) * math.sin(lat) + math.cos(lat0) * math.cos(lat) * math.cos(dl)
            return gx0 + x, gy0 + y, cos_c

        # Verify all GC and Rhumb points are on visible front hemisphere (cos_c > 0)!
        for la, lo in gc_ll + rhumb_ll:
            _, _, cc = ortho_proj(la, lo)
            assert cc > 0.02, f"Point behind orthographic horizon: cos_c={cc}"

        # Right panel flat map: Pacific-centered equirectangular lon in [90E, 305E (-55W)], lat in [10N, 90N]
        mx0, my0, mw, mh = 414.0, 114.0, 308.0, 196.0

        def map_proj(lat, lon_u):
            deg_lon = math.degrees(lon_u)
            deg_lat = math.degrees(lat)
            xx = mx0 + ((deg_lon - 95.0) / 205.0) * mw
            yy = my0 + ((90.0 - deg_lat) / 75.0) * mh
            return xx, yy

        def poly_d(pts):
            return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

        gc_globe_pts = [(ortho_proj(la, lo)[0], ortho_proj(la, lo)[1]) for la, lo in gc_ll]
        rh_globe_pts = [(ortho_proj(la, lo)[0], ortho_proj(la, lo)[1]) for la, lo in rhumb_ll]
        gc_map_pts = [map_proj(la, lo) for la, lo in gc_ll]
        rh_map_pts = [map_proj(la, lo) for la, lo in rhumb_ll]

        # Exact time ratio at 900 km/h: T_gc = 3.20 s, T_rhumb = 3.20 * (D_RHUMB / D_GC) = 4.19 s!
        t_gc = 3.20
        t_rh = t_gc * (D_RHUMB / D_GC)
        assert abs(t_rh / t_gc - D_RHUMB / D_GC) < 1e-6

        anim_css = f"""
        <style>
          .anim-gc {{
            stroke-dasharray: 600;
            stroke-dashoffset: 600;
            animation: draw-route {t_gc:.2f}s linear 0.35s 1 forwards;
          }}
          .anim-rh {{
            stroke-dasharray: 600;
            stroke-dashoffset: 600;
            animation: draw-route {t_rh:.2f}s linear 0.35s 1 forwards;
          }}
          @keyframes draw-route {{
            from {{ stroke-dashoffset: 600; }}
            to {{ stroke-dashoffset: 0; }}
          }}
          @media (prefers-reduced-motion: reduce) {{
            .anim-gc, .anim-rh {{
              animation: none !important;
              stroke-dashoffset: 0 !important;
            }}
          }}
        </style>
        """

        el = []
        el += header(
            "北京飞纽约同在北纬 40°，为什么走北冰洋比跨太平洋近了 3,395 公里？",
            f"同以 900 km/h 起飞（时间严格按距离比例）：蓝线大圆 10,978 km (12.2h) 先到，橙线恒向线 14,373 km (16.0h) 慢 3.8 小时",
        )

        # Left Panel: 3D North-Polar Globe
        el.append(card(20, 66, 352, 286))
        el.append(txt(36, 90, "三维北极俯视地球仪：谁才是真直线？", size=12.2, color=INK, weight="700"))

        el.append(f'<circle cx="{gx0}" cy="{gy0}" r="{grad}" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>')
        # Graticule parallels (30N, 60N, 80N) and meridians every 30 deg
        for lat_g in (30, 40, 60, 80):
            p_ring = []
            for d_lon in range(0, 362, 6):
                px, py, cc = ortho_proj(math.radians(lat_g), math.radians(d_lon))
                if cc > 0:
                    p_ring.append((px, py))
            if len(p_ring) > 2:
                col_g = "#cbd5e1" if lat_g != 40 else "#fde68a"
                el.append(f'<path d="{poly_d(p_ring)}" fill="none" stroke="{col_g}" stroke-width="1.0"/>')
        for lon_g in range(0, 360, 30):
            m_line = []
            for d_lat in range(10, 91, 4):
                px, py, cc = ortho_proj(math.radians(d_lat), math.radians(lon_g))
                if cc > 0:
                    m_line.append((px, py))
            if len(m_line) > 2:
                el.append(f'<path d="{poly_d(m_line)}" fill="none" stroke="#e2e8f0" stroke-width="0.9"/>')

        # North Pole marker
        npx, npy, _ = ortho_proj(math.pi / 2.0, 0.0)
        el.append(f'<circle cx="{npx:.1f}" cy="{npy:.1f}" r="3.2" fill="{PURPLE}"/>')
        el.append(txt(npx + 7, npy + 4, "北极 90°N", size=9.6, color=PURPLE, weight="700", halo=True))

        # Static faint guide tracks (always visible even mid-animation per AGENTS.md!)
        el.append(f'<path d="{poly_d(rh_globe_pts)}" fill="none" stroke="{ORANGE}" stroke-opacity="0.26" stroke-width="2.2" stroke-dasharray="4 3"/>')
        el.append(f'<path d="{poly_d(gc_globe_pts)}" fill="none" stroke="{BLUE}" stroke-opacity="0.24" stroke-width="2.6"/>')
        # Animated tracks
        el.append(f'<path class="anim-rh" d="{poly_d(rh_globe_pts)}" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-dasharray="6 4"/>')
        el.append(f'<path class="anim-gc" d="{poly_d(gc_globe_pts)}" fill="none" stroke="{BLUE}" stroke-width="3.0"/>')

        # Endpoints PEK & JFK on globe
        pek_gx, pek_gy = gc_globe_pts[0]
        jfk_gx, jfk_gy = gc_globe_pts[-1]
        el.append(f'<circle cx="{pek_gx:.1f}" cy="{pek_gy:.1f}" r="4.5" fill="{GREEN}" stroke="#fff" stroke-width="1.3"/>')
        el.append(f'<circle cx="{jfk_gx:.1f}" cy="{jfk_gy:.1f}" r="4.5" fill="{RED}" stroke="#fff" stroke-width="1.3"/>')
        el.append(txt(pek_gx - 8, pek_gy - 8, "北京 PEK", size=10.0, color=GREEN, anchor="end", weight="700", halo=True))
        el.append(txt(jfk_gx + 8, jfk_gy - 6, "纽约 JFK", size=10.0, color=RED, anchor="start", weight="700", halo=True))

        # Labels on globe
        gc_mid_gx, gc_mid_gy = gc_globe_pts[28]
        rh_mid_gx, rh_mid_gy = rh_globe_pts[30]
        el.append(txt(gc_mid_gx + 10, gc_mid_gy + 15, "大圆直穿北极 (83.9°N)", size=9.8, color=BLUE, weight="700", halo=True))
        el.append(txt(rh_mid_gx, rh_mid_gy + 17, "沿 40°N 绕太平洋大弯!", size=9.8, color=ORANGE, anchor="middle", weight="700", halo=True))
        el.append(txt(196, 338, "在真球面上看：蓝线近乎笔直，橙线才是绕远的大圆弧！", size=9.8, color=MUTED, anchor="middle"))

        # Right Panel: Flat Rectangular World Chart
        el.append(card(388, 66, 352, 286))
        el.append(txt(404, 90, "摊平到平面地图：真捷径被扭成“拱桥”！", size=12.2, color=INK, weight="700"))
        el.append(f'<rect x="{mx0}" y="{my0}" width="{mw}" height="{mh}" rx="4" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.1"/>')

        # Flat grid lines
        for lat_g in (20, 40, 60, 80):
            _, yy = map_proj(math.radians(lat_g), math.radians(100))
            el.append(f'<line x1="{mx0}" y1="{yy:.1f}" x2="{mx0+mw}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
            el.append(txt(mx0 - 4, yy + 3.5, f"{lat_g}°N", size=9.2, color=MUTED, anchor="end"))
        for lon_g, lbl in [(120, "120°E"), (180, "180°"), (240, "120°W"), (286.2, "74°W")]:
            xx, _ = map_proj(math.radians(40), math.radians(lon_g))
            el.append(f'<line x1="{xx:.1f}" y1="{my0}" x2="{xx:.1f}" y2="{my0+mh}" stroke="#e2e8f0" stroke-width="1"/>')
            el.append(txt(xx, my0 + mh + 13, lbl, size=9.2, color=MUTED, anchor="middle"))

        # Static faint + animated routes on flat map
        el.append(f'<path d="{poly_d(rh_map_pts)}" fill="none" stroke="{ORANGE}" stroke-opacity="0.26" stroke-width="2.2" stroke-dasharray="4 3"/>')
        el.append(f'<path d="{poly_d(gc_map_pts)}" fill="none" stroke="{BLUE}" stroke-opacity="0.24" stroke-width="2.6"/>')
        el.append(f'<path class="anim-rh" d="{poly_d(rh_map_pts)}" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-dasharray="6 4"/>')
        el.append(f'<path class="anim-gc" d="{poly_d(gc_map_pts)}" fill="none" stroke="{BLUE}" stroke-width="3.0"/>')

        # Vertex marker at 83.93N
        vx_idx = max(range(len(gc_ll)), key=lambda idx: gc_ll[idx][0])
        vx_mx, vx_my = gc_map_pts[vx_idx]
        el.append(f'<circle cx="{vx_mx:.1f}" cy="{vx_my:.1f}" r="3.6" fill="{BLUE}"/>')
        el.append(txt(vx_mx, vx_my + 16, f"最高点 {LAT_VERTEX:.1f}°N (北冰洋)", size=9.6, color=BLUE, anchor="middle", weight="700", halo=True))

        pek_mx, pek_my = gc_map_pts[0]
        jfk_mx, jfk_my = gc_map_pts[-1]
        el.append(f'<circle cx="{pek_mx:.1f}" cy="{pek_my:.1f}" r="4.3" fill="{GREEN}" stroke="#fff" stroke-width="1.2"/>')
        el.append(f'<circle cx="{jfk_mx:.1f}" cy="{jfk_my:.1f}" r="4.3" fill="{RED}" stroke="#fff" stroke-width="1.2"/>')
        el.append(txt(pek_mx + 6, pek_my + 15, "北京", size=9.8, color=GREEN, weight="700", halo=True))
        el.append(txt(jfk_mx - 6, jfk_my + 15, "纽约", size=9.8, color=RED, anchor="end", weight="700", halo=True))
        el.append(txt((pek_mx + jfk_mx) / 2, pek_my - 8, "图上水平直尺线（恒向线）：实长 14,373 km!", size=9.6, color=ORANGE, anchor="middle", weight="700", halo=True))

        # Bottom quantitative comparison bar
        el.append(card(20, 364, 720, 56, rx=9, fill=SLATE_SOFT, stroke=BORDER))
        el.append(pill(32, 374, "定量航程账", fg=BLUE, bg=BLUE_SOFT, w=86, h=22, size=10.5))
        el.append(
            txt(
                128,
                388,
                f"• 大圆极地航线：起飞航向北偏东 {ALPHA1:.1f}°（几乎朝正北飞！），全程 {D_GC:,.0f} km，抵达纽约航向 172.0°（朝正南降落）",
                size=10.2,
                color=INK,
                weight="600",
            )
        )
        el.append(
            txt(
                128,
                408,
                f"• 沿 40°N 往正东横跨太平洋恒向线：全程 {D_RHUMB:,.0f} km —— 被平面地图骗着多飞了 {D_RHUMB - D_GC:,.0f} km（+30.9%）！",
                size=10.0,
                color=ORANGE,
                weight="600",
            )
        )

        svg = figure(
            432,
            "北京至纽约北冰洋大圆航线与跨太平洋40度纬线航程对比动画",
            "左图为北极俯视三维地球仪，蓝色大圆航线几乎笔直穿过北纬83.9度北冰洋（10,978公里），橙色40度纬线绕出大弯（14,373公里）；右图为平面经纬图，展示大圆捷径在平面图上呈拱形的投影错觉。",
            el,
            extra_defs=extra_markers + anim_css,
        )
        write_svg(TOPIC, "beijing-newyork-great-circle-anim.svg", svg)

    # ------------------------------------------------------------------
    # 3. clairaut-filament-winding-cone.svg
    # ------------------------------------------------------------------
    def build_fig3_clairaut_cone():
        # Cone with sin(theta) = 1/3 -> unrolled planar sector angle Phi = 2*pi*(1/3) = 120 deg!
        # Any straight chord across a 120 deg sector enters at r0, hits r_min = r0*sin(alpha0), and crosses itself!
        sin_th = 1.0 / 3.0
        sector_deg = 360.0 * sin_th  # 120.0 deg exact
        assert abs(sector_deg - 120.0) < 1e-9

        el = []
        el += header(
            "克莱罗定律（r·sin α = C）：火箭碳纤维气瓶为什么不滑丝？圆锥测地线为何自己掉头？",
            "1733 年克莱罗发现回转曲面测地线的“几何角动量守恒”：半径 r 越窄，航向角 α 越横，到 r = C 处自动水平折返",
        )

        # Left Panel: Composite Pressure Vessel Geodesic Winding (NASA TN D-1692)
        el.append(card(20, 66, 356, 336))
        el.append(txt(36, 90, "碳纤维高压气瓶：不打滑的测地缠绕", size=12.2, color=INK, weight="700"))
        el.append(pill(264, 74, "r · sin α = r_极孔", fg=BLUE, bg=BLUE_SOFT, w=100, h=22, size=10.0))

        # Draw horizontal axisymmetric COPV cylinder + two domes centered at (198, 192)
        vx0, vy0 = 198.0, 192.0
        cyl_hw, cyl_r, dome_w, boss_r = 66.0, 56.0, 52.0, 19.0
        # Axis of rotation
        el.append(f'<line x1="56" y1="{vy0}" x2="340" y2="{vy0}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="5 3"/>')
        el.append(txt(342, vy0 + 4, "回转轴", size=9.5, color=MUTED))

        # Vessel outline: cylinder + left/right elliptical domes truncated at boss_r
        # Parametric dome x = cyl_hw + dome_w * cos(t), r = cyl_r * sin(t) where sin(t_boss) = boss_r / cyl_r
        t_boss = math.asin(boss_r / cyl_r)
        dome_r_pts_top = []
        dome_r_pts_bot = []
        dome_l_pts_top = []
        dome_l_pts_bot = []
        for k in range(25):
            tt = t_boss + (math.pi / 2.0 - t_boss) * (k / 24.0)
            dx = cyl_hw + dome_w * math.cos(tt)
            dr = cyl_r * math.sin(tt)
            dome_r_pts_top.append((vx0 + dx, vy0 - dr))
            dome_r_pts_bot.append((vx0 + dx, vy0 + dr))
            dome_l_pts_top.append((vx0 - dx, vy0 - dr))
            dome_l_pts_bot.append((vx0 - dx, vy0 + dr))

        outline_pts = (
            dome_l_pts_top
            + list(reversed(dome_r_pts_top))
            + dome_r_pts_bot
            + list(reversed(dome_l_pts_bot))
        )
        d_vessel = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in outline_pts) + " Z"
        el.append(f'<path d="{d_vessel}" fill="#f1f5f9" stroke="#334155" stroke-width="1.6"/>')

        # Polar bosses (metallic nozzles at r = boss_r)
        bx_r = vx0 + cyl_hw + dome_w * math.cos(t_boss)
        bx_l = vx0 - cyl_hw - dome_w * math.cos(t_boss)
        el.append(f'<rect x="{bx_r:.1f}" y="{vy0-boss_r:.1f}" width="10" height="{2*boss_r:.1f}" rx="2" fill="#94a3b8" stroke="#334155" stroke-width="1.2"/>')
        el.append(f'<rect x="{bx_l-10:.1f}" y="{vy0-boss_r:.1f}" width="10" height="{2*boss_r:.1f}" rx="2" fill="#94a3b8" stroke="#334155" stroke-width="1.2"/>')

        # Compute exact Clairaut helical-dome geodesic fibers: sin(alpha_cyl) = boss_r / cyl_r!
        alpha_cyl = math.degrees(math.asin(boss_r / cyl_r))  # 19.83 deg!
        for phase in (-0.9, -0.3, 0.3, 0.9):
            f_pts = []
            for s_idx in range(61):
                u = -1.0 + 2.0 * (s_idx / 60.0)  # u along vessel length
                x_pos = u * (cyl_hw + dome_w * math.cos(t_boss))
                if abs(x_pos) <= cyl_hw:
                    loc_r = cyl_r
                else:
                    cos_t = (abs(x_pos) - cyl_hw) / dome_w
                    loc_r = cyl_r * math.sqrt(max(0.0, 1.0 - cos_t * cos_t))
                phi_wrap = phase + 1.45 * u
                f_pts.append((vx0 + x_pos, vy0 + loc_r * math.sin(phi_wrap)))
            el.append(
                f'<path d="M {" L ".join(f"{px:.1f},{py:.1f}" for px, py in f_pts)}" '
                f'fill="none" stroke="{BLUE}" stroke-width="1.9"/>'
            )

        # Dimension labels on vessel
        el.append(txt(vx0, vy0 - cyl_r - 10, f"筒身半径 R → 缠绕角 α₀ = arcsin(r_孔/R) = {alpha_cyl:.1f}°", size=9.8, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(bx_r - 4, vy0 + boss_r + 18, "极孔 r_孔：α 自动变 90° 相切掉头!", size=9.6, color=ORANGE, anchor="end", weight="700"))

        # Explanation box in left panel
        el.append(card(34, 286, 328, 102, rx=8, fill=BLUE_SOFT, stroke=BLUE, sw=1.0))
        el.append(txt(46, 306, "为什么绷紧的湿碳纤维非走测地线不可？", size=10.4, color=BLUE, weight="700"))
        el.append(txt(46, 326, "• 张力 T 乘侧向曲率 κ_g 就是横向滑脱力 F_侧 = T·κ_g；", size=9.6, color=BODY))
        el.append(txt(46, 345, "• 刚浸环氧树脂的碳丝极滑，若 κ_g ≠ 0 丝束当场滑落封头！", size=9.6, color=BODY))
        el.append(txt(46, 364, "• 唯有守住 r·sin α = r_极孔（κ_g = 0），丝束死死咬住曲面，", size=9.6, color=INK, weight="600"))
        el.append(txt(46, 381, "  造出承受数百大气压的火箭燃料贮箱与氢能气瓶。", size=9.6, color=INK, weight="600"))

        # Right Panel: Cone Geodesic U-Turn & Planar Sector Unrolling!
        el.append(card(392, 66, 348, 336))
        el.append(txt(408, 90, "圆锥测地线“半坡掉头 + 自交”一眼破案", size=12.2, color=INK, weight="700"))

        # Left sub-diagram inside right panel: 3D cone (sin theta = 1/3)
        cx_c, cy_apex = 472.0, 122.0
        cone_h, cone_br = 132.0, 46.0
        el.append(f'<path d="M {cx_c},{cy_apex} L {cx_c-cone_br},{cy_apex+cone_h} A {cone_br},13 0 0,0 {cx_c+cone_br},{cy_apex+cone_h} Z" fill="#f8fafc" stroke="#475569" stroke-width="1.4"/>')
        # Compute 3D projection of exact straight line on 120-deg unrolled sector!
        # Sector angle phi_s in [-60 deg, +60 deg] maps to cone azimuth psi = phi_s / (1/3) = 3 * phi_s in [-180, +180] deg!
        # Straight line in sector: y_s = d_min = 48 (in slant units up to R_slant=140), x_s from -95 to +95
        r_slant_max = math.hypot(cone_h, cone_br)
        d_min = 0.42 * r_slant_max
        front_seg1, back_seg, front_seg2 = [], [], []
        for k in range(81):
            ang_s = math.radians(-56.0 + 112.0 * (k / 80.0))  # within [-60, +60] deg sector!
            rho_s = d_min / math.cos(ang_s)  # exact polar equation of a straight line!
            if rho_s <= r_slant_max:
                psi_cone = 3.0 * ang_s  # wraps [-168 deg, +168 deg] around cone!
                frac = rho_s / r_slant_max
                px3 = cx_c + (cone_br * frac) * math.sin(psi_cone)
                py3 = cy_apex + (cone_h * frac) + (13.0 * frac) * math.cos(psi_cone)
                if math.cos(psi_cone) >= 0:
                    if ang_s < 0:
                        front_seg1.append((px3, py3))
                    else:
                        front_seg2.append((px3, py3))
                else:
                    back_seg.append((px3, py3))

        for seg in (front_seg1, front_seg2):
            if len(seg) > 1:
                el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in seg)}" fill="none" stroke="{PURPLE}" stroke-width="2.4"/>')
        if len(back_seg) > 1:
            el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in back_seg)}" fill="none" stroke="{PURPLE}" stroke-width="2.0" stroke-dasharray="4 3"/>')
        # Turnaround highest point at ang_s = 0 -> psi_cone = 0 (front center!)
        turn_y = cy_apex + cone_h * 0.42 + 13.0 * 0.42
        el.append(f'<circle cx="{cx_c}" cy="{turn_y:.1f}" r="3.8" fill="{ORANGE}"/>')
        el.append(txt(cx_c, turn_y - 9, "r_min 处掉头!", size=9.4, color=ORANGE, anchor="middle", weight="700", halo=True))
        el.append(txt(cx_c, cy_apex + cone_h + 28, "三维圆锥 (sin θ=1/3)", size=9.6, color=SLATE, anchor="middle", weight="600"))

        # Arrow to unrolled 120-deg planar sector!
        el.append(f'<line x1="528" y1="196" x2="554" y2="196" stroke="{GREEN}" stroke-width="1.8" marker-end="url(#arr-green)"/>')
        el.append(txt(541, 187, "剪开展平", size=9.2, color=GREEN, anchor="middle", weight="700"))

        # Right sub-diagram: Unrolled 120-deg flat sector centered at apex (644, 134), radius Rs=116 pointing down!
        sx_a, sy_a, rs = 644.0, 126.0, 122.0
        a_left = math.radians(90.0 + 60.0)   # 150 deg
        a_right = math.radians(90.0 - 60.0)  # 30 deg
        lx, ly = sx_a + rs * math.cos(a_left), sy_a + rs * math.sin(a_left)
        rx_p, ry_p = sx_a + rs * math.cos(a_right), sy_a + rs * math.sin(a_right)
        el.append(
            f'<path d="M {sx_a},{sy_a} L {lx:.1f},{ly:.1f} A {rs},{rs} 0 0,0 {rx_p:.1f},{ry_p:.1f} Z" '
            f'fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.4"/>'
        )
        # Straight geodesic chord at distance d = 0.42 * rs below apex!
        d_px = 0.42 * rs
        half_ch = d_px * math.tan(math.radians(56.0))
        el.append(f'<line x1="{sx_a - half_ch:.1f}" y1="{sy_a + d_px:.1f}" x2="{sx_a + half_ch:.1f}" y2="{sy_a + d_px:.1f}" stroke="{PURPLE}" stroke-width="2.6"/>')
        el.append(f'<line x1="{sx_a}" y1="{sy_a}" x2="{sx_a}" y2="{sy_a + d_px:.1f}" stroke="{ORANGE}" stroke-width="1.3" stroke-dasharray="3 2"/>')
        el.append(f'<circle cx="{sx_a}" cy="{sy_a + d_px:.1f}" r="3.6" fill="{ORANGE}"/>')
        el.append(txt(sx_a, sy_a - 7, "锥顶 O (展角 120°)", size=9.5, color=GREEN, anchor="middle", weight="700"))
        el.append(txt(sx_a, sy_a + d_px + 16, "展开竟是一条直尺线段!", size=9.5, color=PURPLE, anchor="middle", weight="700", halo=True))
        el.append(txt(sx_a, cy_apex + cone_h + 28, "垂足即最高掉头点 d_⊥", size=9.6, color=ORANGE, anchor="middle", weight="600"))

        # Bottom summary card in right panel
        el.append(card(406, 298, 320, 90, rx=8, fill=PURPLE_SOFT, stroke=PURPLE, sw=1.0))
        el.append(txt(418, 318, "高斯内蕴几何的魔力：", size=10.4, color=PURPLE, weight="700"))
        el.append(txt(418, 338, "• 圆锥不拉伸剪开就是平面扇形，测地线展开必为直线；", size=9.6, color=BODY))
        el.append(txt(418, 357, "• 直线离锥顶最近处垂足（α=90°）正是三维爬坡最高折返点；", size=9.6, color=BODY))
        el.append(txt(418, 376, "• 当锥角较尖（sin θ < 1/2，展角 < 180°），测地线还会在背面自交！", size=9.6, color=INK, weight="600"))

        svg = figure(
            416,
            "克莱罗定律与碳纤维气瓶测地缠绕及圆锥测地线展开图解",
            "左图展示碳纤维高压气瓶遵循 r sin α 等于极孔半径的测地缠绕路径，使湿纤维零侧滑并在极孔相切折返；右图展示半顶角正弦为1/3的圆锥测地线爬升折返并在背面自交，剪开展成120度扇形后实为一条笔直线段。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "clairaut-filament-winding-cone.svg", svg)

    # ------------------------------------------------------------------
    # 4. wgs84-ellipsoid-geodesic-secrets.svg
    # ------------------------------------------------------------------
    def build_fig4_wgs84_ellipsoid():
        a_wgs = 6378.137
        f_wgs = 1.0 / 298.257223563
        b_wgs = a_wgs * (1.0 - f_wgs)
        n_wgs = (a_wgs - b_wgs) / (a_wgs + b_wgs)
        q_mer = (math.pi * a_wgs / (2.0 * (1.0 + n_wgs))) * (1.0 + n_wgs**2 / 4.0 + n_wgs**4 / 64.0)
        half_eq = math.pi * a_wgs
        half_mer = 2.0 * q_mer
        dlon_crit = (1.0 - f_wgs) * 180.0
        assert abs((half_eq - half_mer) - 33.577) < 0.02

        el = []
        el += header(
            "真实地球扁了 1/298.26：测地线不再闭合，连赤道对跖点都改翻北极！",
            "从贝塞尔辅助球（1825）、文森特迭代（1975）到卡尼纳米级算法（2013）：现代 GPS 与 GIS 背后的椭球大地测量",
        )

        # Left Panel: Non-closing precessing geodesic on an oblate spheroid (exaggerated f=0.18 labeled per AGENTS.md!)
        el.append(card(20, 66, 344, 336))
        el.append(txt(36, 90, "扁球奇观 1：绕地球一圈回不到原起点！", size=12.2, color=INK, weight="700"))
        el.append(txt(36, 109, "（示意夸大扁率 f=0.18；真实地球每圈西移约 0.6°）", size=9.6, color=MUTED))

        ecx, ecy, rx_e, ry_e = 192.0, 214.0, 118.0, 88.0
        el.append(f'<ellipse cx="{ecx}" cy="{ecy}" rx="{rx_e}" ry="{ry_e}" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>')
        # Equator & envelope parallels +-beta_max
        bmax = math.radians(52.0)
        y_env = ry_e * math.sin(bmax)
        rx_env = rx_e * math.cos(bmax)
        el.append(f'<line x1="{ecx-rx_e}" y1="{ecy}" x2="{ecx+rx_e}" y2="{ecy}" stroke="#cbd5e1" stroke-width="1.1" stroke-dasharray="4 3"/>')
        el.append(f'<line x1="{ecx-rx_env:.1f}" y1="{ecy-y_env:.1f}" x2="{ecx+rx_env:.1f}" y2="{ecy-y_env:.1f}" stroke="{ORANGE}" stroke-width="1.1" stroke-dasharray="3 3"/>')
        el.append(f'<line x1="{ecx-rx_env:.1f}" y1="{ecy+y_env:.1f}" x2="{ecx+rx_env:.1f}" y2="{ecy+y_env:.1f}" stroke="{ORANGE}" stroke-width="1.1" stroke-dasharray="3 3"/>')
        el.append(txt(ecx, ecy - y_env - 6, "最高纬包络线 +φ_max", size=9.4, color=ORANGE, anchor="middle", weight="600"))

        # Plot 2.2 orbits of a precessing geodesic: lon = sigma * (1 - f_vis*cos(alpha0))
        seg_front = []
        segs_front = []
        segs_back = []
        cur_f, cur_b = [], []
        for k in range(221):
            sig = 2.2 * 2.0 * math.pi * (k / 220.0)
            sin_b = math.sin(bmax) * math.sin(sig)
            cos_b = math.sqrt(1.0 - sin_b * sin_b)
            # Auxiliary longitude minus precession drift
            lon = math.atan2(math.cos(bmax) * math.sin(sig), math.cos(sig)) + (sig // (2 * math.pi)) * 0.0 - 0.14 * sig
            px = ecx + rx_e * cos_b * math.sin(lon)
            py = ecy - ry_e * sin_b
            if math.cos(lon) >= 0:
                if cur_b:
                    segs_back.append(cur_b)
                    cur_b = []
                cur_f.append((px, py))
            else:
                if cur_f:
                    segs_front.append(cur_f)
                    cur_f = []
                cur_b.append((px, py))
        if cur_f:
            segs_front.append(cur_f)
        if cur_b:
            segs_back.append(cur_b)

        for sb in segs_back:
            if len(sb) > 1:
                el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in sb)}" fill="none" stroke="{BLUE}" stroke-opacity="0.30" stroke-width="1.5" stroke-dasharray="3 3"/>')
        for sf_pts in segs_front:
            if len(sf_pts) > 1:
                el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in sf_pts)}" fill="none" stroke="{BLUE}" stroke-width="2.1"/>')

        el.append(card(34, 314, 316, 76, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 334, "• 完美圆球：任何大圆飞满 360° 必精准咬尾闭合；", size=9.6, color=BODY))
        el.append(txt(46, 353, "• WGS-84 扁椭球：赤道鼓出 21.385 km，倾斜测地线每绕一圈", size=9.6, color=BODY))
        el.append(txt(46, 372, "  经度向西进动 Δλ ≈ -2πf·sin α₀，织成密集网篮！", size=9.6, color=INK, weight="600"))

        # Right Panel: Equatorial Antipode Pole-Jump + Algorithm Table (Haversine -> Vincenty -> Karney)
        el.append(card(380, 66, 360, 336))
        el.append(txt(396, 90, "扁球奇观 2：赤道两端竟是“翻北极更近”！", size=12.2, color=INK, weight="700"))

        el.append(card(394, 104, 332, 108, rx=8, fill=ORANGE_SOFT, stroke=ORANGE, sw=1.1))
        el.append(txt(408, 124, f"同在赤道的两点（φ₁ = φ₂ = 0°，经度差 Δλ > {dlon_crit:.2f}°）：", size=10.2, color=ORANGE, weight="700"))
        el.append(txt(408, 145, f"• 傻傻沿赤道走半圈：πa = {half_eq:,.1f} km（鼓肚子绕远了！）", size=9.8, color=BODY))
        el.append(txt(408, 165, f"• 直接向正北翻越极点：2Q = {half_mer:,.1f} km（压扁捷径！）", size=9.8, color=GREEN, weight="700"))
        el.append(txt(408, 185, f"→ 距对跖点 67.2 km 内，最短路突然弃赤道改翻两极，省 33.6 km！", size=9.6, color=INK, weight="600"))
        el.append(txt(408, 203, "（这正是 1975 年 Vincenty 算法在对跖点附近死循环不收敛的病根）", size=9.4, color=MUTED))

        # Three-generation algorithm evolution cards
        el.append(txt(396, 232, "手机导航与 GIS 测距算法的三代进化：", size=11.0, color=INK, weight="700"))
        algos = [
            ("第1代 · 半正矢 Haversine", "把地球当圆球，算共享单车够用，洲际最大偏 ~0.5% (数十公里)", SLATE, SLATE_SOFT),
            ("第2代 · 文森特 Vincenty (1975)", "椭球迭代达 ~0.5 mm 精度，但遇近对跖点（如上海—布宜诺斯艾利斯）发散", BLUE, BLUE_SOFT),
            ("第3代 · 卡尼算法 Karney (2013)", "6阶级数 + 牛顿保证收敛，全球任意两点误差 < 15 纳米（GPS/PROJ标准）", GREEN, GREEN_SOFT),
        ]
        ay = 244
        for title_a, desc_a, fg, bg in algos:
            el.append(card(394, ay, 332, 46, rx=7, fill=bg, stroke=fg, sw=1.0))
            el.append(txt(406, ay + 18, title_a, size=10.0, color=fg, weight="700"))
            el.append(txt(406, ay + 36, desc_a, size=9.3, color=BODY))
            ay += 51

        svg = figure(
            416,
            "WGS84扁椭球测地线不闭合进动、赤道对跖点翻越极点捷径与三代测距算法对比",
            "左图展示扁椭球上倾斜测地线因赤道隆起而向西进动、不再闭合；右图对比赤道半圈20037.5公里与经线圈翻越北极20003.9公里的33.6公里差距，以及Haversine、Vincenty与Karney三代算法精度。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "wgs84-ellipsoid-geodesic-secrets.svg", svg)

    # ------------------------------------------------------------------
    # 5. geodesics-four-applications.svg
    # ------------------------------------------------------------------
    def build_fig5_four_apps():
        el = []
        el += header(
            "不止画航线：测地线在航空气象、大跨建筑、三维图形学与广义相对论中的四大实战",
            "从躲避高空逆风的“最短时间航迹”，到不掰弯木板的网壳穹顶、毫秒级热扩散测距与弯曲时空自由落体",
        )

        quads = [
            (
                20,
                66,
                "1. 洲际航空：大圆捷径 vs 高空急流（最短时间）",
                BLUE,
                BLUE_SOFT,
                [
                    "• 几何最短 ≠ 飞得最快（泽梅洛导航变分问题）！",
                    "• 东京→洛杉矶（东行）：故意往南偏离北太平洋大圆，",
                    "  骑上 250 km/h 副热带西风急流“顺水推舟”省油省时；",
                    "• 洛杉矶→东京（西行）：死贴阿留申北侧大圆弧躲逆风；",
                    "• 另受双发延程 ETOPS 备降圆（如 180/330 分钟）约束。",
                ],
            ),
            (
                388,
                66,
                "2. 建筑与结构：富勒测地穹顶与零侧弯木网壳",
                GREEN,
                GREEN_SOFT,
                [
                    "• 1954 年富勒专利：将正二十面体向球面投影细分，短杆",
                    "  沿大圆网格交织，把风雪荷载化为均匀轴力、自重极轻；",
                    "• 现代自由曲面木网壳：平直薄木条宽面难侧弯、窄面易",
                    "  顺弯，只要沿曲面测地线（κ_g = 0）铺设，直木板就能",
                    "  自然贴合双曲屋顶而毫无侧向扭曲内应力！",
                ],
            ),
            (
                20,
                238,
                "3. 计算机图形学与机器人：热流法（Geodesics in Heat）",
                ORANGE,
                ORANGE_SOFT,
                [
                    "• 在百万三角形拼接的兔子/人体网格上，怎样毫秒级算出",
                    "  一点到全身各处的贴面最短路（用于游戏蒙皮、CAD裁剪）？",
                    "• 2013 年 Crane 等提出物理妙招：在起点戳一下“热针”，",
                    "  解线性热传导方程让热流微扩散 Δt，热波前必沿测地线",
                    "  推进！顺着温度梯度反方向积分，速度暴涨十倍以上。",
                ],
            ),
            (
                388,
                238,
                "4. 广义相对论与 GPS：万物都在走四维时空测地线",
                PURPLE,
                PURPLE_SOFT,
                [
                    "• 爱因斯坦掀翻“超距引力绳索”：质量与能量压弯四维时空，",
                    "  地球绕太阳、星光擦过日全食偏折 1.75 角秒、空间站失重，",
                    "  全都是在弯曲时空里“不打方向盘”走测地线：d²x^μ/dτ² + Γ…= 0；",
                    "• 手机 GPS 每天既用 Karney 椭球测地线算地面距离，又必须",
                    "  修正卫星轨道时空测地线带来的每天 +38 微秒相对论钟差！",
                ],
            ),
        ]

        for qx, qy, qtitle, fg, bg, lines_q in quads:
            el.append(card(qx, qy, 352, 158, rx=10, fill=CARD_BG, stroke=fg, sw=1.3))
            el.append(card(qx + 10, qy + 10, 332, 28, rx=6, fill=bg, stroke=fg, sw=0.8))
            el.append(txt(qx + 20, qy + 29, qtitle, size=11.0, color=fg, weight="700"))
            ly = qy + 58
            for l_str in lines_q:
                el.append(txt(qx + 14, ly, l_str, size=9.8, color=BODY))
                ly += 20

        svg = figure(
            410,
            "测地线在航空急流航路、建筑网壳穹顶、三维图形学热流法与广义相对论中的四大应用",
            "四宫格展示测地线的跨学科应用：1. 东京至洛杉矶往返大圆与西风急流不对称航路；2. 富勒大圆测地穹顶与零测地曲率直木条网壳；3. 三维网格热扩散求测地距离；4. 广义相对论四维时空测地线与GPS修正。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "geodesics-four-applications.svg", svg)

    build_fig1_ant_ribbon()
    build_fig2_beijing_ny_anim()
    build_fig3_clairaut_cone()
    build_fig4_wgs84_ellipsoid()
    build_fig5_four_apps()


@register("non-euclidean-geometry", "曲面平行线与非欧几何：三类曲率平行检验、平行角、庞加莱圆盘动画与高斯-博内", "geometry_analysis")
def build_non_euclidean_geometry():
    TOPIC = "non-euclidean-geometry"
    RED = "#dc2626"
    RED_SOFT = "#fef2f2"

    extra_markers = f"""
    <marker id="neg-arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{BLUE}"/>
    </marker>
    <marker id="neg-arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{GREEN}"/>
    </marker>
    <marker id="neg-arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{RED}"/>
    </marker>
    """

    # ------------------------------------------------------------------
    # 1. three-surfaces-parallel-test.svg
    # ------------------------------------------------------------------
    def build_fig1_three_surfaces():
        el = []
        el += header(
            "同一道考题“过线外一点 P 作直线 l 的平行线”，三种曲面交出三份答卷！",
            "先守住铁律：曲面上的“直线”必须是零侧偏测地线（窄胶带平贴不起皱），绝不能拿打方向盘的纬线圈冒充",
        )

        # Card 1: Flat / Cylinder (K = 0) -> Exactly 1 parallel
        el.append(card(20, 66, 232, 356, rx=10, fill=CARD_BG, stroke=BLUE, sw=1.3))
        el.append(card(30, 76, 212, 28, rx=6, fill=BLUE_SOFT, stroke=BLUE, sw=0.8))
        el.append(txt(136, 95, "① 零曲率面 (K = 0)：恰有 1 条", size=11.0, color=BLUE, anchor="middle", weight="700"))

        # Flat sheet illustration + mini cylinder reminder
        el.append(card(36, 116, 200, 146, rx=6, fill="#f8fafc", stroke=BORDER))
        # Base line l
        el.append(f'<line x1="48" y1="224" x2="224" y2="224" stroke="{INK}" stroke-width="2.3"/>')
        el.append(txt(220, 240, "基准直线 l", size=9.6, color=INK, anchor="end", weight="700"))
        # External point P and unique parallel m
        px1, py1 = 136.0, 156.0
        el.append(f'<line x1="48" y1="{py1}" x2="224" y2="{py1}" stroke="{GREEN}" stroke-width="2.3"/>')
        el.append(txt(220, py1 - 8, "唯一平行线 m ∥ l", size=9.5, color=GREEN, anchor="end", weight="700"))
        # Slightly tilted line intersects l!
        el.append(f'<line x1="56" y1="132" x2="216" y2="246" stroke="{RED}" stroke-width="1.4" stroke-dasharray="4 3"/>')
        el.append(txt(60, 128, "微偏一点必相交", size=9.2, color=RED))
        el.append(f'<circle cx="{px1}" cy="{py1}" r="4.2" fill="{BLUE}" stroke="#fff" stroke-width="1.3"/>')
        el.append(txt(px1, py1 + 16, "线外点 P", size=9.6, color=BLUE, anchor="middle", weight="700"))

        el.append(card(32, 272, 208, 138, rx=7, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(42, 291, "欧几里得几何（平面 & 圆柱面）：", size=10.0, color=BLUE, weight="700"))
        el.append(txt(42, 311, "• 过 P 只有 1 条直线永不与 l 相交；", size=9.6, color=BODY))
        el.append(txt(42, 330, "• 反直觉彩蛋：圆柱面看着弯，但", size=9.6, color=BODY))
        el.append(txt(42, 348, "  沿母线剪开能无拉伸摊成平纸！", size=9.6, color=INK, weight="600"))
        el.append(txt(42, 367, "• 高斯曲率 K = κ₁·κ₂ = (1/R)·0 = 0，", size=9.6, color=INK, weight="600"))
        el.append(txt(42, 386, "  平行公理与 180° 内角和照常成立！", size=9.6, color=GREEN, weight="700"))

        # Card 2: Sphere (K > 0) -> 0 parallels!
        el.append(card(264, 66, 232, 356, rx=10, fill=CARD_BG, stroke=ORANGE, sw=1.3))
        el.append(card(274, 76, 212, 28, rx=6, fill=ORANGE_SOFT, stroke=ORANGE, sw=0.8))
        el.append(txt(380, 95, "② 正曲率球面 (K > 0)：0 条平行", size=11.0, color=ORANGE, anchor="middle", weight="700"))

        scx, scy, sr = 380.0, 189.0, 62.0
        el.append(f'<circle cx="{scx}" cy="{scy}" r="{sr}" fill="#fffdf9" stroke="#475569" stroke-width="1.5"/>')
        # Fake parallel latitude line (crossed out!)
        lat_y = scy - sr * 0.62
        lat_rx = sr * math.sqrt(1.0 - 0.62**2)
        el.append(f'<path d="M {scx-lat_rx:.1f},{lat_y:.1f} A {lat_rx:.1f},{lat_rx*0.22:.1f} 0 0,0 {scx+lat_rx:.1f},{lat_y:.1f}" fill="none" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="3 3"/>')
        el.append(txt(scx, lat_y - 9, "✕ 纬线圈需打轮，不是直线!", size=9.0, color=RED, anchor="middle", weight="700"))

        # Base great circle l (Equator)
        el.append(f'<path d="M {scx-sr},{scy} A {sr},16 0 0,1 {scx+sr},{scy}" fill="none" stroke="{INK}" stroke-opacity="0.25" stroke-width="1.5" stroke-dasharray="4 3"/>')
        el.append(f'<path d="M {scx-sr},{scy} A {sr},16 0 0,0 {scx+sr},{scy}" fill="none" stroke="{INK}" stroke-width="2.4"/>')
        el.append(txt(scx, scy + 27, "基准大圆 l (赤道)", size=9.5, color=INK, anchor="middle", weight="700"))

        # Two great circles passing through P in northern hemisphere, intersecting equator at two antipodal pairs!
        p_sp_x, p_sp_y = scx - 8.0, scy - 24.0
        for rot_deg, col_gc in ((-28.0, ORANGE), (24.0, BLUE)):
            ang = math.radians(rot_deg)
            pts_f = []
            for k in range(37):
                t = math.pi * (k / 36.0)
                # Great circle tilted so it passes near p_sp and meets equator at two opposite endpoints
                gx = sr * math.cos(t + ang * 0.4)
                gy = -24.0 * math.sin(t) + 12.0 * math.cos(t) * math.sin(ang)
                pts_f.append((scx + gx, scy + gy))
            el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_f)}" fill="none" stroke="{col_gc}" stroke-width="1.9"/>')

        # Intersection dots on equator & point P
        el.append(f'<circle cx="{scx-sr+2:.1f}" cy="{scy+3:.1f}" r="3.6" fill="{RED}"/>')
        el.append(f'<circle cx="{scx+sr-2:.1f}" cy="{scy-3:.1f}" r="3.6" fill="{RED}"/>')
        el.append(f'<circle cx="{scx:.1f}" cy="{scy-22:.1f}" r="4.2" fill="{BLUE}" stroke="#fff" stroke-width="1.3"/>')
        el.append(txt(scx + 18, scy - 28, "点 P", size=9.5, color=BLUE, weight="700", halo=True))

        el.append(card(276, 272, 208, 138, rx=7, fill=ORANGE_SOFT, stroke=ORANGE, sw=0.8))
        el.append(txt(286, 291, "黎曼椭圆 / 球面几何（K = +1/R²）：", size=10.0, color=ORANGE, weight="700"))
        el.append(txt(286, 311, "• 球面“直线”只能是过球心的大圆；", size=9.6, color=BODY))
        el.append(txt(286, 330, "• 任意两个不同过球心平面必交于", size=9.6, color=BODY))
        el.append(txt(286, 348, "  一条直径 → 大圆必相交 2 次！", size=9.6, color=RED, weight="700"))
        el.append(txt(286, 367, "• 平行线 = 0 条！空间往里收拢，", size=9.6, color=INK, weight="600"))
        el.append(txt(286, 386, "  连赤道上垂线都会在北极撞车！", size=9.6, color=INK, weight="600"))

        # Card 3: Saddle / Hyperbolic (K < 0) -> Infinitely many parallels!
        el.append(card(508, 66, 232, 356, rx=10, fill=CARD_BG, stroke=GREEN, sw=1.3))
        el.append(card(518, 76, 212, 28, rx=6, fill=GREEN_SOFT, stroke=GREEN, sw=0.8))
        el.append(txt(624, 95, "③ 负曲率马鞍 (K < 0)：无穷多条", size=11.0, color=GREEN, anchor="middle", weight="700"))

        # 3D isometric saddle z = 0.42*(u^2 - v^2)
        def proj_saddle(u, v):
            z = 0.45 * (u * u - v * v)
            sx = 624.0 + 58.0 * u + 32.0 * v
            sy = 192.0 - 38.0 * z + 22.0 * v - 10.0 * u
            return sx, sy

        # Wireframe mesh lines
        for uv in (-1.0, -0.5, 0.0, 0.5, 1.0):
            p_u = [proj_saddle( -1.0 + 2.0 * k / 24.0, uv) for k in range(25)]
            p_v = [proj_saddle(uv, -1.0 + 2.0 * k / 24.0) for k in range(25)]
            el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in p_u)}" fill="none" stroke="#cbd5e1" stroke-width="1.0"/>')
            el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in p_v)}" fill="none" stroke="#cbd5e1" stroke-width="1.0"/>')

        # Base geodesic-like curve l at v = 0.55
        pts_l = [proj_saddle(-1.0 + 2.0 * k / 30.0, 0.58) for k in range(31)]
        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_l)}" fill="none" stroke="{INK}" stroke-width="2.4"/>')
        el.append(txt(624, 248, "基准测地线 l", size=9.5, color=INK, anchor="middle", weight="700"))

        # Fan of 3 non-intersecting curves through P(0, -0.35) flaring outward on the saddle!
        for slope_v, col_h, sw_h in ((-0.26, GREEN, 2.1), (0.0, GREEN, 2.3), (0.26, BLUE, 2.0)):
            pts_m = []
            for k in range(31):
                u = -1.0 + 2.0 * k / 30.0
                v = -0.35 + slope_v * u - 0.18 * u * u
                pts_m.append(proj_saddle(u, v))
            el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_m)}" fill="none" stroke="{col_h}" stroke-width="{sw_h}"/>')

        p_sad_x, p_sad_y = proj_saddle(0.0, -0.35)
        el.append(f'<circle cx="{p_sad_x:.1f}" cy="{p_sad_y:.1f}" r="4.2" fill="{BLUE}" stroke="#fff" stroke-width="1.3"/>')
        el.append(txt(p_sad_x, p_sad_y - 11, "点 P (张开整把平行扇!)", size=9.3, color=GREEN, anchor="middle", weight="700", halo=True))

        el.append(card(520, 272, 208, 138, rx=7, fill=GREEN_SOFT, stroke=GREEN, sw=0.8))
        el.append(txt(530, 291, "罗巴切夫斯基双曲几何（K = -1/R²）：", size=10.0, color=GREEN, weight="700"))
        el.append(txt(530, 311, "• 前后往上翘、左右往下塌（一正", size=9.6, color=BODY))
        el.append(txt(530, 330, "  一负主曲率相乘 K = κ₁·κ₂ < 0）；", size=9.6, color=BODY))
        el.append(txt(530, 348, "• 空间像喇叭口往外疯长，过点 P", size=9.6, color=BODY))
        el.append(txt(530, 367, "  有无穷多条测地线与 l 永不相交！", size=9.6, color=GREEN, weight="700"))
        el.append(txt(530, 386, "• 掀翻两千年“唯一平行”执念！", size=9.6, color=INK, weight="600"))

        svg = figure(
            436,
            "三种曲率曲面上过点P作平行线的对比图解：平面圆柱唯一平行、球面零平行、马鞍面无穷多条平行",
            "三列对比零曲率平面与圆柱面（恰有1条平行测地线）、正曲率球面（大圆必相交两次故0条平行，纬线圈并非测地线）以及负曲率马鞍面（无穷多条不相交测地线）。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "three-surfaces-parallel-test.svg", svg)

    # ------------------------------------------------------------------
    # 2. euclid-fifth-saccheri-lobachevsky.svg
    # ------------------------------------------------------------------
    def build_fig2_saccheri_lobachevsky():
        # Exact Lobachevsky angle of parallelism Pi(x) = 2 * atan(exp(-x)) in degrees where x = d/R
        def pi_deg(x):
            return math.degrees(2.0 * math.atan(math.exp(-x)))

        assert abs(pi_deg(0.0) - 90.0) < 1e-12
        assert abs(pi_deg(1.0) - 40.395063) < 1e-4
        assert abs(pi_deg(2.0) - 15.414627) < 1e-4

        el = []
        el += header(
            "死磕两千年的“第五公设悬案”：萨凯里三假说与罗巴切夫斯基平行角公式",
            "想用反证法保卫欧几里得，却意外推演出零破绽的“锐角新宇宙”：平行角 Π(d) = 2 arctan(e^(-d/R))",
        )

        # Left Panel: Saccheri Quadrilateral (1733) three hypotheses stacked cleanly
        el.append(card(20, 66, 352, 358))
        el.append(txt(36, 90, "① 萨凯里双直角四边形 ABCD（1733）", size=12.0, color=INK, weight="700"))
        el.append(txt(36, 109, "底边 ∠A=∠B=90°，立柱 AD=BC：顶角 ∠C, ∠D 等于几度？", size=9.6, color=MUTED))

        rows = [
            (
                120,
                "直角假说（∠D = ∠C = 90°）→ 欧氏平面 K = 0",
                BLUE,
                BLUE_SOFT,
                0.0,
                "顶边 DC = 底边 AB，平行线处处等距且唯一",
            ),
            (
                216,
                "钝角假说（∠D = ∠C > 90°）→ 球面几何 K > 0",
                ORANGE,
                ORANGE_SOFT,
                +14.0,
                "立柱往内收拢，顶边 DC < AB，继续延伸必相交",
            ),
            (
                312,
                "锐角假说（∠D = ∠C < 90°）→ 双曲几何 K < 0",
                GREEN,
                GREEN_SOFT,
                -15.0,
                "立柱往外敞开，顶边 DC > AB，萨凯里苦找矛盾却扑空!",
            ),
        ]

        for ry, rtitle, fg, bg, dx_in, rnote in rows:
            el.append(card(34, ry, 324, 86, rx=8, fill=bg, stroke=fg, sw=1.0))
            el.append(txt(46, ry + 19, rtitle, size=9.9, color=fg, weight="700"))
            # Mini quadrilateral on left of row (x: 52..136, y: ry+30..ry+74)
            ax, bx, by = 58.0, 128.0, ry + 72.0
            dx_l, cx_r, ty = ax + dx_in, bx - dx_in, ry + 34.0
            # Base AB + pillars AD, BC + curved/straight summit DC
            el.append(f'<line x1="{ax}" y1="{by}" x2="{bx}" y2="{by}" stroke="{INK}" stroke-width="1.8"/>')
            el.append(f'<line x1="{ax}" y1="{by}" x2="{dx_l}" y2="{ty}" stroke="{fg}" stroke-width="1.9"/>')
            el.append(f'<line x1="{bx}" y1="{by}" x2="{cx_r}" y2="{ty}" stroke="{fg}" stroke-width="1.9"/>')
            mid_dip = -5.0 if dx_in > 0 else (6.0 if dx_in < 0 else 0.0)
            el.append(f'<path d="M {dx_l},{ty} Q {(dx_l+cx_r)/2},{ty+mid_dip} {cx_r},{ty}" fill="none" stroke="{fg}" stroke-width="2.0"/>')
            # Right-angle squares at A and B
            el.append(f'<rect x="{ax}" y="{by-6}" width="6" height="6" fill="none" stroke="{INK}" stroke-width="1.0"/>')
            el.append(f'<rect x="{bx-6}" y="{by-6}" width="6" height="6" fill="none" stroke="{INK}" stroke-width="1.0"/>')
            el.append(txt(148, ry + 48, rnote[:17], size=9.5, color=BODY))
            el.append(txt(148, ry + 67, rnote[17:], size=9.5, color=INK, weight="600"))

        # Right Panel: Lobachevsky Angle of Parallelism Pi(d) = 2 arctan(e^(-d/R))
        el.append(card(388, 66, 352, 358))
        el.append(txt(404, 90, "② 罗巴切夫斯基平行角 Π(d) 精确曲线", size=12.0, color=INK, weight="700"))
        el.append(txt(404, 109, "垂距 d 越远，临界平行角 Π(d) 越锐，平行扇区张得越宽！", size=9.6, color=MUTED))

        # Coordinate plot x = d/R in [0, 3.4], y = deg in [0, 100]
        gx0, gy0, gw, gh = 436.0, 292.0, 276.0, 156.0
        def X_g(u):
            return gx0 + (u / 3.4) * gw
        def Y_g(deg):
            return gy0 - (deg / 100.0) * gh

        # Grid & Euclidean 90-deg horizontal reference
        for deg_tick in (0, 30, 60, 90):
            yy = Y_g(deg_tick)
            st_col = BLUE if deg_tick == 90 else "#e2e8f0"
            dash = ' stroke-dasharray="5 3"' if deg_tick == 90 else ""
            el.append(f'<line x1="{gx0}" y1="{yy:.1f}" x2="{gx0+gw}" y2="{yy:.1f}" stroke="{st_col}" stroke-width="1.2"{dash}/>')
            el.append(txt(gx0 - 6, yy + 3.5, f"{deg_tick}°", size=9.2, color=MUTED, anchor="end"))

        el.append(txt(gx0 + gw - 4, Y_g(90) - 6, "欧氏恒为 Π = 90° (唯一平行)", size=9.3, color=BLUE, anchor="end", weight="700"))

        for u_tick in (0, 1, 2, 3):
            xx = X_g(u_tick)
            el.append(f'<line x1="{xx:.1f}" y1="{gy0}" x2="{xx:.1f}" y2="{gy0+4}" stroke="{INK}" stroke-width="1.2"/>')
            el.append(txt(xx, gy0 + 16, f"{u_tick}R", size=9.2, color=MUTED, anchor="middle"))
        el.append(txt(gx0 + gw / 2, gy0 + 31, "无量纲距离 d / R（R 为双曲曲率半径）", size=9.4, color=INK, anchor="middle", weight="600"))

        # Axes
        el.append(f'<line x1="{gx0}" y1="{gy0-gh}" x2="{gx0}" y2="{gy0}" stroke="{INK}" stroke-width="1.4"/>')
        el.append(f'<line x1="{gx0}" y1="{gy0}" x2="{gx0+gw}" y2="{gy0}" stroke="{INK}" stroke-width="1.4"/>')

        # Shaded parallel margin between 90 deg and Pi(d)
        poly_sh = [(X_g(0), Y_g(90))] + [(X_g(3.4 * k / 68.0), Y_g(pi_deg(3.4 * k / 68.0))) for k in range(69)] + [(X_g(3.4), Y_g(90))]
        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in poly_sh)} Z" fill="{GREEN}" fill-opacity="0.11"/>')
        el.append(txt(X_g(2.25), Y_g(56), "超平行安全带 (Π < θ ≤ 90°)", size=9.3, color=GREEN, anchor="middle", weight="700"))

        # Exact curve Pi(d/R)
        pts_pi = [(X_g(3.4 * k / 68.0), Y_g(pi_deg(3.4 * k / 68.0))) for k in range(69)]
        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_pi)}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>')

        # Key sample points (0, 90), (1, 40.4), (2, 15.5)
        for u_pt, lbl_pt, dx_lbl, dy_lbl, anc in (
            (0.0, "d→0: 90.0°", 16, -2, "start"),
            (1.0, f"d=R: {pi_deg(1.0):.1f}°", 8, -5, "start"),
            (2.0, f"d=2R: {pi_deg(2.0):.1f}°", 6, -6, "start"),
        ):
            px_u, py_u = X_g(u_pt), Y_g(pi_deg(u_pt))
            el.append(f'<circle cx="{px_u:.1f}" cy="{py_u:.1f}" r="3.8" fill="{RED}" stroke="#fff" stroke-width="1.2"/>')
            el.append(txt(px_u + dx_lbl, py_u + dy_lbl, lbl_pt, size=9.2, color=RED, anchor=anc, weight="700", halo=True))

        # Bottom takeaway card in right panel
        el.append(card(402, 332, 324, 78, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(414, 351, "为什么日常生活里我们察觉不到双曲平行角？", size=9.9, color=INK, weight="700"))
        el.append(txt(414, 370, "• 若宇宙曲率半径 R 达百亿光年，教室里 d/R ≈ 10⁻²⁶，", size=9.5, color=BODY))
        el.append(txt(414, 389, "  此时 Π(d) ≈ 89.999999999999999999999999° ≈ 90°！", size=9.5, color=GREEN, weight="700"))
        el.append(txt(414, 405, "  局部极小范围内，非欧几何严丝合缝退回欧氏几何！", size=9.4, color=MUTED))

        svg = figure(
            438,
            "萨凯里双直角四边形三假说与罗巴切夫斯基平行角精确函数图解",
            "左栏对比萨凯里四边形在直角、钝角、锐角三种假说下的顶角与顶边变化；右栏按精确公式绘制双曲平行角Π(d)=2arctan(e^(-d/R))随距离d/R从90度指数衰减的曲线。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "euclid-fifth-saccheri-lobachevsky.svg", svg)

    # ------------------------------------------------------------------
    # 3. poincare-disk-parallel-fan-anim.svg
    # ------------------------------------------------------------------
    def build_fig3_poincare_beltrami():
        # Exact Poincaré disk model centered at (dcx, dcy) with radius dr = 114
        dcx, dcy, dr = 198.0, 214.0, 112.0
        y0 = 0.42  # point P = (0, y0) in unit disk
        d_hyp = math.log((1.0 + y0) / (1.0 - y0))
        pi_rad = 2.0 * math.atan((1.0 - y0) / (1.0 + y0))
        pi_deg_val = math.degrees(pi_rad)
        # Verify exact analytic identity tan(Pi(d)) == (1 - y0^2) / (2 * y0)!
        assert abs(math.tan(pi_rad) - (1.0 - y0 * y0) / (2.0 * y0)) < 1e-12

        def disk_xy(ux, uy):
            return dcx + dr * ux, dcy - dr * uy

        def ortho_geodesic_pts(alpha_deg, n_pts=65):
            """Exact Euclidean circular arc orthogonal to unit circle through P(0, y0)
            with tangent vector (sin alpha, -cos alpha) from downward vertical."""
            a = math.radians(alpha_deg)
            s = (1.0 - y0 * y0) / (2.0 * y0 * math.sin(a))
            cx_u = s * math.cos(a)
            cy_u = y0 + s * math.sin(a)
            rho = abs(s)
            # Find intersections of (x - cx_u)^2 + (y - cy_u)^2 = rho^2 with x^2 + y^2 = 1:
            # Since cx_u^2 + cy_u^2 = 1 + rho^2, 2*(cx_u*x + cy_u*y) = 2 -> cx_u*x + cy_u*y = 1!
            c_dist2 = cx_u * cx_u + cy_u * cy_u
            assert abs(c_dist2 - (1.0 + rho * rho)) < 1e-9
            c_dist = math.sqrt(c_dist2)
            base_ang = math.atan2(-cy_u, -cx_u)
            half_span = math.acos(rho / c_dist)  # exact orthogonality triangle!
            pts = []
            for k in range(n_pts):
                th = (base_ang - half_span) + 2.0 * half_span * (k / (n_pts - 1))
                ux = cx_u + rho * math.cos(th)
                uy = cy_u + rho * math.sin(th)
                pts.append(disk_xy(ux, uy))
            return pts

        anim_css = """
        <style>
          .sweep-ray {
            transform-box: fill-box;
            transform-origin: 0% 0%;
            animation: sweepParallel 4.4s cubic-bezier(0.32, 0, 0.24, 1) 0.3s 1 forwards;
          }
          @keyframes sweepParallel {
            0%   { opacity: 0.25; }
            100% { opacity: 1.0; }
          }
          .pulse-arc {
            stroke-dasharray: 280;
            stroke-dashoffset: 280;
            animation: drawHyperArc 2.8s ease-out 0.3s 1 forwards;
          }
          @media (prefers-reduced-motion: reduce) {
            .sweep-ray { animation: none; opacity: 1.0; }
            .pulse-arc { animation: none; stroke-dashoffset: 0; }
          }
          @keyframes drawHyperArc {
            to { stroke-dashoffset: 0; }
          }
        </style>
        """

        el = []
        el += header(
            "把无穷大双曲平面装进圆盘：庞加莱圆盘上的“双渐近平行 + 超平行扇束”",
            "边界圆周代表无穷远，凡与边界垂直相交的圆弧都是货真价实的双曲“直线”（测地线）",
        )

        # Left Panel: Poincaré Conformal Disk
        el.append(card(20, 66, 360, 382))
        el.append(txt(36, 90, f"① 庞加莱保角圆盘（P 处平行角 Π ≈ {pi_deg_val:.1f}°）", size=11.8, color=INK, weight="700"))

        # Unit disk background
        el.append(f'<circle cx="{dcx}" cy="{dcy}" r="{dr}" fill="#f8fafc" stroke="{INK}" stroke-width="1.8"/>')

        # Shaded ultraparallel band between upper ultraparallels and limiting parallels
        lim_r_pts = ortho_geodesic_pts(+pi_deg_val)
        lim_l_pts = ortho_geodesic_pts(-pi_deg_val)
        # Draw 4 ultraparallel arcs (|alpha| > 44.42 deg: e.g. +-62 deg, +-78 deg, and 90 deg symmetric!)
        for a_ultra in (-64.0, +64.0, +90.0):
            u_pts = ortho_geodesic_pts(a_ultra)
            cls_u = ' class="pulse-arc"' if a_ultra == 90.0 else ""
            sw_u = "2.5" if a_ultra == 90.0 else "1.7"
            el.append(f'<path{cls_u} d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in u_pts)}" fill="none" stroke="{BLUE}" stroke-width="{sw_u}"/>')

        # Draw 2 intersecting red arcs (|alpha| < 44.42 deg: +-22 deg) + perpendicular vertical diameter!
        px_d, py_d = disk_xy(0.0, y0)
        el.append(f'<line x1="{dcx}" y1="{dcy-dr}" x2="{dcx}" y2="{dcy+dr}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="4 3"/>')
        for a_cut in (-23.0, +23.0):
            c_pts = ortho_geodesic_pts(a_cut)
            el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in c_pts)}" fill="none" stroke="{RED}" stroke-width="1.4" stroke-dasharray="4 3"/>')

        # Draw 2 exact GREEN Limiting (Asymptotic) Parallels meeting l at A_inf=(-1,0) and B_inf=(+1,0)!
        el.append(f'<path class="pulse-arc" d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in lim_r_pts)}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>')
        el.append(f'<path class="pulse-arc" d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in lim_l_pts)}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>')

        # Base geodesic l (horizontal diameter)
        el.append(f'<line x1="{dcx-dr}" y1="{dcy}" x2="{dcx+dr}" y2="{dcy}" stroke="{INK}" stroke-width="2.6"/>')
        el.append(txt(dcx, dcy + 16, "基准双曲直线 l", size=9.6, color=INK, anchor="middle", weight="700"))

        # Ideal points A_inf, B_inf & point P
        el.append(f'<circle cx="{dcx-dr}" cy="{dcy}" r="4.0" fill="{GREEN}" stroke="#fff" stroke-width="1.2"/>')
        el.append(f'<circle cx="{dcx+dr}" cy="{dcy}" r="4.0" fill="{GREEN}" stroke="#fff" stroke-width="1.2"/>')
        el.append(txt(dcx - dr - 5, dcy + 4, "A∞", size=9.2, color=GREEN, anchor="end", weight="700"))
        el.append(txt(dcx + dr + 5, dcy + 4, "B∞", size=9.2, color=GREEN, anchor="start", weight="700"))

        el.append(f'<circle cx="{px_d:.1f}" cy="{py_d:.1f}" r="4.6" fill="{BLUE}" stroke="#fff" stroke-width="1.4"/>')
        el.append(txt(px_d, py_d - 34, "蓝弧：无穷多条超平行线", size=9.3, color=BLUE, anchor="middle", weight="700", halo=True))
        el.append(txt(px_d + 10, py_d + 20, f"绿弧：2条渐近平行 (Π≈{pi_deg_val:.1f}°)", size=9.1, color=GREEN, anchor="start", weight="700", halo=True))
        el.append(txt(dcx, dcy + 62, "红虚弧：相交线 (<Π)", size=9.1, color=RED, anchor="middle", weight="600", halo=True))
        el.append(txt(dcx, dcy + dr + 16, "无穷远地平线边界 |z| = 1（走到边界需无穷远路程）", size=9.2, color=MUTED, anchor="middle"))

        # Bottom legend inside Left Panel
        el.append(card(34, 352, 332, 84, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 371, "• 绿实弧（恰 2 条渐近平行）：在无穷远边界 A∞、B∞ 刚好追上 l；", size=9.4, color=GREEN, weight="700"))
        el.append(txt(46, 390, "• 蓝实弧（无穷多条超平行）：连在无穷远边界都与 l 隔开一段弧，", size=9.4, color=BLUE, weight="700"))
        el.append(txt(46, 409, "  两线拥有唯一公垂线，往两侧越走分得越开！", size=9.4, color=BODY))
        el.append(txt(46, 427, "• 红虚弧（相交簇）：夹角小于 Π(d)，在有限远处刺穿 l。", size=9.4, color=RED))

        # Right Panel: Beltrami Pseudosphere (1868) & Hilbert's Theorem (1901)
        el.append(card(396, 66, 344, 382))
        el.append(txt(412, 90, "② 贝特拉米伪球面 (1868) 与三维边界墙", size=11.8, color=INK, weight="700"))

        # Draw exact vertical tractrix horn centered at px_b = 568, rim at py_rim = 278, scale R_ps = 64
        px_b, py_rim, R_ps = 568.0, 274.0, 64.0
        # Tractrix: r = R*sin(t), h = R*(ln(cot(t/2)) - cos(t)) for t in [0.16, pi/2]
        tr_left, tr_right = [], []
        for k in range(45):
            t = 0.17 + (math.pi / 2.0 - 0.17) * (k / 44.0)
            rr = R_ps * math.sin(t)
            hh = R_ps * (math.log(1.0 / math.tan(t / 2.0)) - math.cos(t)) * 0.72
            tr_left.append((px_b - rr, py_rim - hh))
            tr_right.append((px_b + rr, py_rim - hh))

        # Shaded horn body
        body_pts = tr_left + list(reversed(tr_right))
        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in body_pts)} Z" fill="#f0fdf4" stroke="{GREEN}" stroke-width="1.8"/>')

        # Latitude cross-section ellipses + sharp singular rim at t = pi/2 (rr = R_ps)
        for t_ring in (0.42, 0.75, 1.12):
            rr = R_ps * math.sin(t_ring)
            hh = R_ps * (math.log(1.0 / math.tan(t_ring / 2.0)) - math.cos(t_ring)) * 0.72
            el.append(f'<ellipse cx="{px_b}" cy="{py_rim-hh:.1f}" rx="{rr:.1f}" ry="{rr*0.20:.1f}" fill="none" stroke="{GREEN}" stroke-opacity="0.45" stroke-width="1.1"/>')

        # Red singular rim at equator r = R!
        el.append(f'<ellipse cx="{px_b}" cy="{py_rim}" rx="{R_ps}" ry="13" fill="none" stroke="{RED}" stroke-width="2.3"/>')
        el.append(txt(px_b, py_rim + 27, "奇异锋利赤道棱 r = R（三维空间再往下就卡死!）", size=9.3, color=RED, anchor="middle", weight="700"))
        el.append(txt(px_b + 12, 128, "曳物线旋转喇叭", size=9.5, color=GREEN, weight="700"))
        el.append(txt(px_b + 12, 145, "处处恒负曲率 K = -1/R²", size=9.4, color=INK, weight="600"))

        el.append(card(410, 314, 316, 122, rx=8, fill=GREEN_SOFT, stroke=GREEN, sw=0.9))
        el.append(txt(422, 334, "为什么非要用圆盘地图？—— 希尔伯特定理 (1901)", size=9.9, color=GREEN, weight="700"))
        el.append(txt(422, 353, "• 1868 年贝特拉米在伪球面上找到双曲几何真身，铁证：", size=9.4, color=BODY))
        el.append(txt(422, 371, "  若非欧几何有矛盾，欧氏几何自己也会当场崩塌！", size=9.4, color=INK, weight="700"))
        el.append(txt(422, 390, "• 但 1901 年希尔伯特证明：完整的恒负曲率平面面积", size=9.4, color=BODY))
        el.append(txt(422, 408, "  暴涨太猛，绝无法无奇点塞进三维欧氏空间 ℝ³；", size=9.4, color=BODY))
        el.append(txt(422, 426, "  庞加莱圆盘用“越靠边步尺越缩”完美装下整个双曲宇宙！", size=9.4, color=BLUE, weight="700"))

        svg = figure(
            462,
            "庞加莱保角圆盘渐近平行与超平行扇束动画及贝特拉米伪球面图解",
            "左栏在庞加莱圆盘上按正交圆精确绘出过点P的2条绿色渐近平行线、无穷多条蓝色超平行线与红色相交线；右栏绘出贝特拉米曳物线伪球面及其r=R奇异棱，解释希尔伯特定理。",
            el,
            extra_defs=extra_markers + anim_css,
        )
        write_svg(TOPIC, "poincare-disk-parallel-fan-anim.svg", svg)

    # ------------------------------------------------------------------
    # 4. triangle-angles-and-circle-growth.svg
    # ------------------------------------------------------------------
    def build_fig4_gauss_bonnet_growth():
        el = []
        el += header(
            "平行线一旦分家，三角形内角和与圆周长全变了！—— 高斯-博内三界对决",
            "内角和不再死守 180°：α + β + γ = 180° + K·A（球面角盈 > 180°，双曲角亏 < 180°，非欧世界无相似三角形！）",
        )

        # Top row: 3 side-by-side triangle cards
        # 1) Spherical 3-right-angle octant triangle (270 deg!)
        el.append(card(20, 66, 232, 168, rx=9, fill=CARD_BG, stroke=ORANGE, sw=1.2))
        el.append(txt(136, 87, "球面大三角形：内角和 = 270°!", size=10.8, color=ORANGE, anchor="middle", weight="700"))
        # Draw octant on mini sphere centered at (102, 162), R=48
        ox, oy, orad = 96.0, 162.0, 48.0
        el.append(f'<circle cx="{ox}" cy="{oy}" r="{orad}" fill="#fffdf9" stroke="#cbd5e1" stroke-width="1.2"/>')
        p_n = (ox, oy - orad)
        p_a = (ox - 34.0, oy + 12.0)
        p_b = (ox + 38.0, oy + 10.0)
        d_oct = (
            f"M {p_n[0]},{p_n[1]} "
            f"Q {ox-36},{oy-22} {p_a[0]},{p_a[1]} "
            f"Q {ox},{oy+22} {p_b[0]},{p_b[1]} "
            f"Q {ox+38},{oy-22} {p_n[0]},{p_n[1]} Z"
        )
        el.append(f'<path d="{d_oct}" fill="{ORANGE}" fill-opacity="0.18" stroke="{ORANGE}" stroke-width="2.2"/>')
        el.append(txt(ox, oy - 6, "90°×3", size=9.6, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(158, 128, "北极+赤道经差90°：", size=9.3, color=BODY))
        el.append(txt(158, 148, "三个角全是 90°！", size=9.5, color=ORANGE, weight="700"))
        el.append(txt(158, 168, "Σ = π + A/R²", size=9.5, color=INK, weight="700"))
        el.append(txt(158, 188, "面积越大越鼓胀", size=9.3, color=MUTED))
        el.append(txt(136, 220, "角盈 = +A/R² > 0", size=9.5, color=ORANGE, anchor="middle", weight="700"))

        # 2) Euclidean flat triangle (180 deg)
        el.append(card(264, 66, 232, 168, rx=9, fill=CARD_BG, stroke=BLUE, sw=1.2))
        el.append(txt(380, 87, "欧氏平面三角形：恒为 180°", size=10.8, color=BLUE, anchor="middle", weight="700"))
        el.append(f'<polygon points="292,192 362,192 322,120" fill="{BLUE}" fill-opacity="0.15" stroke="{BLUE}" stroke-width="2.1"/>')
        el.append(f'<polygon points="376,192 414,192 392,153" fill="{BLUE}" fill-opacity="0.10" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="3 2"/>')
        el.append(txt(380, 128, "大小两个相似形：", size=9.4, color=BODY))
        el.append(txt(380, 147, "角度不变可任意缩放", size=9.4, color=BLUE, weight="700"))
        el.append(txt(380, 178, "（唯独 K=0 才有相似性!）", size=9.2, color=MUTED, anchor="middle"))
        el.append(txt(380, 220, "Σ ≡ 180°（与面积无关）", size=9.5, color=BLUE, anchor="middle", weight="700"))

        # 3) Hyperbolic ideal triangle (0 deg, finite max area pi*R^2!)
        el.append(card(508, 66, 232, 168, rx=9, fill=CARD_BG, stroke=GREEN, sw=1.2))
        el.append(txt(624, 87, "双曲理想三角形：内角和 → 0°!", size=10.8, color=GREEN, anchor="middle", weight="700"))
        hcx, hcy, hr = 564.0, 156.0, 48.0
        el.append(f'<circle cx="{hcx}" cy="{hcy}" r="{hr}" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.3"/>')
        # Exact 3 ideal vertices at 90, 210, 330 deg -> orthogonal circles have centers at sec(60)=2*hr, radius tan(60)=sqrt(3)*hr!
        rho_id = math.sqrt(3.0) * hr
        v_angs = [math.radians(90), math.radians(210), math.radians(330)]
        v_pts = [(hcx + hr * math.cos(a), hcy - hr * math.sin(a)) for a in v_angs]
        d_ideal = (
            f"M {v_pts[0][0]:.1f},{v_pts[0][1]:.1f} "
            f"A {rho_id:.1f},{rho_id:.1f} 0 0,1 {v_pts[1][0]:.1f},{v_pts[1][1]:.1f} "
            f"A {rho_id:.1f},{rho_id:.1f} 0 0,1 {v_pts[2][0]:.1f},{v_pts[2][1]:.1f} "
            f"A {rho_id:.1f},{rho_id:.1f} 0 0,1 {v_pts[0][0]:.1f},{v_pts[0][1]:.1f} Z"
        )
        el.append(f'<path d="{d_ideal}" fill="{GREEN}" fill-opacity="0.18" stroke="{GREEN}" stroke-width="2.1"/>')
        el.append(txt(626, 126, "三顶点全推到无穷远：", size=9.2, color=BODY))
        el.append(txt(626, 145, "0° + 0° + 0° = 0°！", size=9.5, color=GREEN, weight="700"))
        el.append(txt(626, 165, "面积竟封顶 A_max=πR²", size=9.3, color=INK, weight="700"))
        el.append(txt(626, 185, "角度直接锁死绝对大小", size=9.2, color=MUTED))
        el.append(txt(624, 220, "角亏 = π - Σ = A/R²", size=9.5, color=GREEN, anchor="middle", weight="700"))

        # Bottom wide card: Exact Geodesic Circle Circumference Growth C(r) / (2*pi*R)
        el.append(card(20, 246, 720, 194))
        el.append(txt(36, 270, "为什么双曲空间装得下无穷平行线？—— 测地圆周长 C(r) 的指数暴涨真账", size=11.8, color=INK, weight="700"))

        cx0, cy0, cw_p, ch_p = 74.0, 412.0, 326.0, 122.0
        u_max, y_max = 2.4, 5.6
        def X_c(u):
            return cx0 + (u / u_max) * cw_p
        def Y_c(val):
            return cy0 - (val / y_max) * ch_p

        for y_tk in (0, 2, 4):
            yy = Y_c(y_tk)
            el.append(f'<line x1="{cx0}" y1="{yy:.1f}" x2="{cx0+cw_p}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="1.1"/>')
            el.append(txt(cx0 - 6, yy + 3.5, f"{y_tk}·2πR", size=8.9, color=MUTED, anchor="end"))
        for u_tk in (0, 1, 2):
            xx = X_c(u_tk)
            el.append(f'<line x1="{xx:.1f}" y1="{cy0}" x2="{xx:.1f}" y2="{cy0+4}" stroke="{INK}" stroke-width="1.2"/>')
            el.append(txt(xx, cy0 + 16, f"r={u_tk}R", size=9.0, color=MUTED, anchor="middle"))

        el.append(f'<line x1="{cx0}" y1="{cy0-ch_p}" x2="{cx0}" y2="{cy0}" stroke="{INK}" stroke-width="1.4"/>')
        el.append(f'<line x1="{cx0}" y1="{cy0}" x2="{cx0+cw_p}" y2="{cy0}" stroke="{INK}" stroke-width="1.4"/>')

        pts_hyp = [(X_c(u_max * k / 60.0), Y_c(math.sinh(u_max * k / 60.0))) for k in range(61)]
        pts_euc = [(X_c(u_max * k / 60.0), Y_c(u_max * k / 60.0)) for k in range(61)]
        pts_sph = [(X_c(u_max * k / 60.0), Y_c(math.sin(u_max * k / 60.0))) for k in range(61)]

        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_hyp)}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>')
        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_euc)}" fill="none" stroke="{BLUE}" stroke-width="2.1" stroke-dasharray="5 3"/>')
        el.append(f'<path d="M {" L ".join(f"{x:.1f},{y:.1f}" for x,y in pts_sph)}" fill="none" stroke="{ORANGE}" stroke-width="2.2"/>')

        el.append(txt(X_c(1.92), Y_c(4.7), "双曲 C = 2πR·sinh(r/R)", size=9.3, color=GREEN, anchor="end", weight="700"))
        el.append(txt(X_c(2.40), Y_c(1.82), "欧氏 C = 2πr", size=9.2, color=BLUE, anchor="end", weight="700", halo=True))
        el.append(txt(X_c(2.35), Y_c(0.38), "球面 C = 2πR·sin(r/R)", size=9.2, color=ORANGE, anchor="end", weight="700"))

        # Right callout box explaining circumference + non-existence of similar triangles
        el.append(card(422, 282, 302, 144, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(434, 302, "一张图读懂两件颠覆直觉的大事：", size=10.0, color=INK, weight="700"))
        el.append(txt(434, 322, "① 周长账：在 r = 3R 处，双曲圆周长已是欧氏圆的", size=9.4, color=BODY))
        el.append(txt(434, 340, "   sinh(3)/3 ≈ 3.34 倍！到 r = 10R 更暴涨到 1,101 倍！", size=9.4, color=GREEN, weight="700"))
        el.append(txt(434, 359, "   外围地盘多到花不完，平行线当然各走各的撞不上。", size=9.4, color=BODY))
        el.append(txt(434, 380, "② 相似形灭绝：由 A = R²·|180°−Σ|（弧度制 π−Σ），", size=9.4, color=BODY))
        el.append(txt(434, 398, "   在球面和双曲世界，一旦固定三个内角，三角形面积", size=9.4, color=INK, weight="600"))
        el.append(txt(434, 416, "   就被唯一钉死——世上根本没有“放大版同角三角形”！", size=9.4, color=RED, weight="700"))

        svg = figure(
            454,
            "球面、欧氏与双曲三角形内角和对比及测地圆周长指数增长曲线",
            "上排三卡片对比球面三直角三角形（270度）、欧氏相似三角形（180度）与双曲理想三角形（0度且最大面积πR²）；下排按精确函数对比sinh(r/R)、r/R与sin(r/R)的圆周长增长规律。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "triangle-angles-and-circle-growth.svg", svg)

    # ------------------------------------------------------------------
    # 5. non-euclidean-four-frontiers.svg
    # ------------------------------------------------------------------
    def build_fig5_four_frontiers():
        el = []
        el += header(
            "非欧几何就在你身边：从卷边生菜、薯片薄壳到 AI 词向量与 138 亿光年宇宙",
            "只要出现“边缘比中心长得快”“双向反弯抗压”或“指数级分叉树”，负曲率双曲几何就是大自然与工程师的首选",
        )

        quads = [
            (
                20,
                66,
                "1. 生物与手工：卷边生菜、珊瑚礁与钩针双曲面",
                GREEN,
                GREEN_SOFT,
                [
                    "• 为什么生菜叶、木耳、海蛞蝓与珊瑚边缘全都是波浪荷叶边？",
                    "• 因为叶片边缘细胞分裂比中心快，周长按 C ~ sinh(r) 暴涨，",
                    "  平纸塞不下多余周长，只能在三维里自动拱成负曲率褶皱！",
                    "• 1997 年数学家戴娜·泰米娜用毛线钩针“每 N 针加 1 针”，",
                    "  第一次让人们亲手摸到并折纸验证了柔韧的双曲平面。",
                ],
            ),
            (
                388,
                66,
                "2. 工程与美食：品客薯片与百米核电双曲冷却塔",
                ORANGE,
                ORANGE_SOFT,
                [
                    "• 平薯片一捏就碎，品客薯片做成双曲抛物面 z = x²/a² − y²/b²",
                    "  （K < 0）：没有固定折痕线，应力向双向分散，装罐不碎！",
                    "• 发电厂百米冷却塔采用单叶双曲面：整个弯曲塔身竟然完全",
                    "  由笔直钢筋（直母线）交叉编成！一方向拱受压、另一方向",
                    "  索受拉，混凝土壳厚仅十几厘米就能硬扛十二级台风。",
                ],
            ),
            (
                20,
                238,
                "3. 人工智能：庞加莱双曲嵌入（Nickel & Kiela 2017）",
                BLUE,
                BLUE_SOFT,
                [
                    "• 人类词汇表、生物分类树与社交网络每往下走 1 层，节点数",
                    "  按 b^d 指数爆炸——塞进欧氏空间（体积仅 r^n）拥挤不堪；",
                    "• 把知识树放进庞加莱双曲球：圆周长 sinh(r) 同样指数增长！",
                    "• 树根放圆心、叶子铺向无穷远边界，仅用 5 维双曲向量的",
                    "  重构精度就远超 200 维欧氏词向量（WordNet 实测突破）。",
                ],
            ),
            (
                388,
                238,
                "4. 宇宙学与相对论：给可观测宇宙量“大三角形内角和”",
                PURPLE,
                PURPLE_SOFT,
                [
                    "• 1820 年代高斯思考过测量三座山峰光线大三角形检验空间曲率；",
                    "• 今天普朗克卫星拿 138 亿光年外的宇宙微波背景辐射（CMB）",
                    "  声学斑块当底边，实测宇宙大三角形内角和几乎精确等于 180°",
                    "  （|Ω_K| < 0.005，大尺度近乎平坦）；而在太阳与黑洞附近，",
                    "  黎曼非欧弯曲时空每天都在偏折星光、校准你手机里的 GPS！",
                ],
            ),
        ]

        for qx, qy, qtitle, fg, bg, lines_q in quads:
            el.append(card(qx, qy, 352, 158, rx=10, fill=CARD_BG, stroke=fg, sw=1.3))
            el.append(card(qx + 10, qy + 10, 332, 28, rx=6, fill=bg, stroke=fg, sw=0.8))
            el.append(txt(qx + 20, qy + 29, qtitle, size=10.8, color=fg, weight="700"))
            ly = qy + 56
            for l_str in lines_q:
                el.append(txt(qx + 14, ly, l_str, size=9.6, color=BODY))
                ly += 20

        svg = figure(
            410,
            "非欧几何在自然荷叶边生物、双曲薄壳建筑、AI双曲词向量与宇宙学曲率测量中的四大前沿应用",
            "四宫格展示非欧几何的真实世界应用：1. 生菜珊瑚与泰米娜钩针双曲面；2. 双曲抛物面薯片与直母线双曲冷却塔；3. AI庞加莱圆盘层级树嵌入；4. CMB宇宙大三角形测量与广义相对论。",
            el,
            extra_defs=extra_markers,
        )
        write_svg(TOPIC, "non-euclidean-four-frontiers.svg", svg)

    build_fig1_three_surfaces()
    build_fig2_saccheri_lobachevsky()
    build_fig3_poincare_beltrami()
    build_fig4_gauss_bonnet_growth()
    build_fig5_four_frontiers()


@register("bezier-curve", "贝塞尔曲线：德卡斯特里奥算法、凸包、样条拼接、圆弧误差与CSS缓动", "geometry_analysis")
def build_bezier_curve():
    TOPIC = "bezier-curve"

    def lerp2(a, b, t):
        return (a[0] * (1.0 - t) + b[0] * t, a[1] * (1.0 - t) + b[1] * t)

    def de_casteljau_layers(pts, t):
        layers = [list(pts)]
        cur = list(pts)
        while len(cur) > 1:
            cur = [lerp2(cur[i], cur[i + 1], t) for i in range(len(cur) - 1)]
            layers.append(cur)
        return layers

    def bernstein(n, i, t):
        return math.comb(n, i) * ((1.0 - t) ** (n - i)) * (t ** i)

    def eval_bezier_bernstein(pts, t):
        n = len(pts) - 1
        x = sum(bernstein(n, i, t) * pts[i][0] for i in range(n + 1))
        y = sum(bernstein(n, i, t) * pts[i][1] for i in range(n + 1))
        return (x, y)

    def poly_d(pts):
        return "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in pts)

    # ------------------------------------------------------------------
    # Fig 1: de Casteljau recursive lerp (Quadratic string art + Cubic anim)
    # ------------------------------------------------------------------
    def build_fig1_de_casteljau():
        el = []
        el.extend(
            header(
                "没有圆规怎么拿直尺画曲线？德卡斯特里奥（de Casteljau）逐层等比例插值",
                "左：二次贝塞尔“拉线艺术”与 t=0.35 切线；右：三次贝塞尔 3→2→1 递推与单次渐进动画",
            )
        )

        # Left card: Quadratic Bezier
        el.append(card(20, 62, 352, 362, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(34, 74, "二次贝塞尔 (n=2)：3 点 → 2 线 → 1 条抛物线", fg=BLUE, bg=BLUE_SOFT, w=324, h=22, size=10.8))

        qp0, qp1, qp2 = (54.0, 296.0), (190.0, 118.0), (336.0, 296.0)
        # String art envelope for t = 0.1..0.9
        for k in range(1, 10):
            tk = k / 10.0
            a = lerp2(qp0, qp1, tk)
            b = lerp2(qp1, qp2, tk)
            el.append(
                f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" '
                f'stroke="#cbd5e1" stroke-width="0.9"/>'
            )

        # Control polygon
        el.append(
            f'<polyline points="{qp0[0]},{qp0[1]} {qp1[0]},{qp1[1]} {qp2[0]},{qp2[1]}" '
            f'fill="none" stroke="{SLATE}" stroke-width="1.3" stroke-dasharray="4 3"/>'
        )
        # Exact quadratic SVG Q curve + verify midpoint & t=0.35
        tq = 0.35
        qlayers = de_casteljau_layers([qp0, qp1, qp2], tq)
        qq0, qq1 = qlayers[1]
        qb = qlayers[2][0]
        qb_bern = eval_bezier_bernstein([qp0, qp1, qp2], tq)
        assert math.hypot(qb[0] - qb_bern[0], qb[1] - qb_bern[1]) < 1e-11
        # Derivative B'(tq) = 2*(qq1 - qq0) -> tangent strictly collinear with qq0-qq1!
        deriv_q = (2.0 * (qq1[0] - qq0[0]), 2.0 * (qq1[1] - qq0[1]))
        exact_dq = (
            2 * (1 - tq) * (qp1[0] - qp0[0]) + 2 * tq * (qp2[0] - qp1[0]),
            2 * (1 - tq) * (qp1[1] - qp0[1]) + 2 * tq * (qp2[1] - qp1[1]),
        )
        assert math.hypot(deriv_q[0] - exact_dq[0], deriv_q[1] - exact_dq[1]) < 1e-11

        el.append(
            f'<path d="M {qp0[0]},{qp0[1]} Q {qp1[0]},{qp1[1]} {qp2[0]},{qp2[1]}" '
            f'fill="none" stroke="{BLUE}" stroke-width="2.6"/>'
        )
        # Highlight t=0.35 bridge
        el.append(
            f'<line x1="{qq0[0]:.2f}" y1="{qq0[1]:.2f}" x2="{qq1[0]:.2f}" y2="{qq1[1]:.2f}" '
            f'stroke="{GREEN}" stroke-width="2.0"/>'
        )
        for pt, lbl, dx, dy, col in [
            (qp0, "P0", -4, 17, INK),
            (qp1, "P1 (控制点)", 0, -9, INK),
            (qp2, "P2", 4, 17, INK),
            (qq0, "Q0(0.35)", -28, -5, GREEN),
            (qq1, "Q1(0.35)", 28, -5, GREEN),
            (qb, "B(0.35)", 6, 18, ORANGE),
        ]:
            el.append(f'<circle cx="{pt[0]:.2f}" cy="{pt[1]:.2f}" r="4.2" fill="{col}" stroke="#fff" stroke-width="1.2"/>')
            el.append(txt(pt[0] + dx, pt[1] + dy, lbl, size=10.2, color=col, anchor="middle", weight="700", halo=True))

        el.append(card(34, 326, 324, 84, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 345, "• 规则极简：在 P0P1、P1P2 上同取比例 t，连成绿线 Q0Q1；", size=9.8, color=BODY))
        el.append(txt(46, 365, "• 再在 Q0Q1 上取同样比例 t，落点 B(t) 自动描出精确抛物线！", size=9.8, color=BODY))
        el.append(txt(46, 385, "• 绿线 Q0Q1 恰好是曲线在 B(t) 处的严格切线（TrueType 字体核心）。", size=9.8, color=GREEN, weight="600"))

        # Right card: Cubic Bezier with one-shot CSS animation
        el.append(card(388, 62, 352, 362, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(402, 74, "三次贝塞尔 (n=3)：4 点递推 + 自动一分为二", fg=ORANGE, bg=ORANGE_SOFT, w=324, h=22, size=10.8))

        cp0, cp1, cp2, cp3 = (418.0, 294.0), (452.0, 122.0), (654.0, 120.0), (708.0, 294.0)
        tc = 0.40
        clayers = de_casteljau_layers([cp0, cp1, cp2, cp3], tc)
        cq0, cq1, cq2 = clayers[1]
        cr0, cr1 = clayers[2]
        cb = clayers[3][0]

        for k in range(21):
            tk = k / 20.0
            p_dc = de_casteljau_layers([cp0, cp1, cp2, cp3], tk)[3][0]
            p_bn = eval_bezier_bernstein([cp0, cp1, cp2, cp3], tk)
            assert math.hypot(p_dc[0] - p_bn[0], p_dc[1] - p_bn[1]) < 1e-10
        # Verify subdivision left subcurve [cp0, cq0, cr0, cb] matches original at u=0.5 -> t=0.2
        sub_mid = eval_bezier_bernstein([cp0, cq0, cr0, cb], 0.5)
        orig_02 = eval_bezier_bernstein([cp0, cp1, cp2, cp3], 0.5 * tc)
        assert math.hypot(sub_mid[0] - orig_02[0], sub_mid[1] - orig_02[1]) < 1e-10

        # Outer control polygon
        el.append(
            f'<polyline points="{cp0[0]},{cp0[1]} {cp1[0]},{cp1[1]} {cp2[0]},{cp2[1]} {cp3[0]},{cp3[1]}" '
            f'fill="none" stroke="{SLATE}" stroke-width="1.3" stroke-dasharray="4 3"/>'
        )
        # Faint full guide curve so static readers always see full curve even at frame 0
        cubic_d = f"M {cp0[0]},{cp0[1]} C {cp1[0]},{cp1[1]} {cp2[0]},{cp2[1]} {cp3[0]},{cp3[1]}"
        el.append(f'<path d="{cubic_d}" fill="none" stroke="#fed7aa" stroke-width="3.0"/>')

        # Layer 1 (Q0-Q1-Q2, blue)
        el.append(
            f'<polyline class="dc-step1" points="{cq0[0]:.2f},{cq0[1]:.2f} {cq1[0]:.2f},{cq1[1]:.2f} {cq2[0]:.2f},{cq2[1]:.2f}" '
            f'fill="none" stroke="{BLUE}" stroke-width="1.6"/>'
        )
        # Layer 2 (R0-R1, green tangent)
        el.append(
            f'<line class="dc-step2" x1="{cr0[0]:.2f}" y1="{cr0[1]:.2f}" x2="{cr1[0]:.2f}" y2="{cr1[1]:.2f}" '
            f'stroke="{GREEN}" stroke-width="2.1"/>'
        )
        # Animated main cubic curve (pathLength=1000 so dashoffset works cleanly!)
        el.append(
            f'<path class="dc-curve" d="{cubic_d}" pathLength="1000" '
            f'fill="none" stroke="{ORANGE}" stroke-width="2.8"/>'
        )

        for pt, lbl, dx, dy, col, cls_n in [
            (cp0, "P0", -2, 17, INK, None),
            (cp1, "P1", -12, -7, INK, None),
            (cp2, "P2", 12, -7, INK, None),
            (cp3, "P3", 2, 17, INK, None),
            (cq0, "Q0", -15, 3, BLUE, "dc-step1"),
            (cq1, "Q1", 0, -9, BLUE, "dc-step1"),
            (cq2, "Q2", 16, 3, BLUE, "dc-step1"),
            (cr0, "R0", -12, 14, GREEN, "dc-step2"),
            (cr1, "R1", 15, 14, GREEN, "dc-step2"),
            (cb, "B(0.4)", 0, 19, ORANGE, "dc-step3"),
        ]:
            g_cls = f' class="{cls_n}"' if cls_n else ""
            r_dot = "4.8" if col == ORANGE else "3.9"
            el.append(
                f'<g{g_cls}><circle cx="{pt[0]:.2f}" cy="{pt[1]:.2f}" r="{r_dot}" fill="{col}" stroke="#fff" stroke-width="1.2"/>'
                + txt(pt[0] + dx, pt[1] + dy, lbl, size=10.0, color=col, anchor="middle", weight="700", halo=True)
                + "</g>"
            )

        el.append(card(402, 326, 324, 84, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(414, 345, "• 第1轮算蓝点 Q0,Q1,Q2 → 第2轮算绿点 R0,R1 → 第3轮得 B(0.4)；", size=9.8, color=BODY))
        el.append(txt(414, 365, "• 数值绝对稳定：全程只在 [0,1] 做凸组合，绝无高次幂溢出；", size=9.8, color=BODY))
        el.append(txt(414, 385, "• 买一送一：(P0,Q0,R0,B) 与 (B,R1,Q2,P3) 恰好是左右两半控制点！", size=9.8, color=ORANGE, weight="600"))

        extra_css = """
  @keyframes dcFade1 { 0%, 10% { opacity: 0.2; } 28%, 100% { opacity: 1; } }
  @keyframes dcFade2 { 0%, 28% { opacity: 0.2; } 48%, 100% { opacity: 1; } }
  @keyframes dcFade3 { 0%, 46% { opacity: 0.2; } 64%, 100% { opacity: 1; } }
  @keyframes dcDraw { 0%, 15% { stroke-dashoffset: 1000; } 92%, 100% { stroke-dashoffset: 0; } }
  .dc-step1 { animation: dcFade1 5.2s ease-out 1 forwards; }
  .dc-step2 { animation: dcFade2 5.2s ease-out 1 forwards; }
  .dc-step3 { animation: dcFade3 5.2s ease-out 1 forwards; }
  .dc-curve { stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: dcDraw 5.2s ease-in-out 1 forwards; }
  @media (prefers-reduced-motion: reduce) {
    .dc-step1, .dc-step2, .dc-step3, .dc-curve {
      animation: none !important;
      opacity: 1 !important;
      stroke-dashoffset: 0 !important;
    }
  }"""
        svg = figure(
            440,
            "德卡斯特里奥递推几何作图法（二次与三次贝塞尔曲线及单次渐进动画）",
            "左图展示二次贝塞尔曲线在 t=0.1..0.9 的拉线包络与 t=0.35 切线；右图展示三次贝塞尔在 t=0.40 处的三层线性插值（Q0-Q2、R0-R1、B）及左右子曲线细分性质。",
            el,
            extra_css=extra_css,
        )
        write_svg(TOPIC, "de-casteljau-construction-anim.svg", svg)

    # ------------------------------------------------------------------
    # Fig 2: Bernstein Basis Functions + Convex Hull Safety Cage vs Lagrange Oscillation
    # ------------------------------------------------------------------
    def build_fig2_bernstein_convex_hull():
        el = []
        el.extend(
            header(
                "为什么汽车设计师敢放心拖拽控制点？伯恩斯坦权重与“橡皮筋凸包安全笼”",
                "左：四项伯恩斯坦基函数非负且总和恒等于 1；右：普通六次多项式插值剧烈甩飞 vs 贝塞尔稳守凸包",
            )
        )

        # Left card: Cubic Bernstein polynomials b_{i,3}(t)
        el.append(card(20, 62, 352, 370, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(34, 74, "伯恩斯坦基函数 b_{i,3}(t)：抛 3 次硬币的二项分布！", fg=BLUE, bg=BLUE_SOFT, w=324, h=22, size=10.6))

        gx0, gy0, gw, gh = 64.0, 294.0, 272.0, 174.0
        # Axes & grid
        for yv in [0.0, 0.25, 0.5, 0.75, 1.0]:
            yy = gy0 - yv * gh
            el.append(f'<line x1="{gx0}" y1="{yy:.1f}" x2="{gx0 + gw}" y2="{yy:.1f}" stroke="#e2e8f0" stroke-width="0.9"/>')
            el.append(txt(gx0 - 7, yy + 3.5, f"{yv:.2g}", size=9.5, color=MUTED, anchor="end"))
        for xv in [0.0, 1 / 3, 2 / 3, 1.0]:
            xx = gx0 + xv * gw
            lbl_x = "0" if xv == 0 else ("1/3" if abs(xv - 1 / 3) < 0.01 else ("2/3" if abs(xv - 2 / 3) < 0.01 else "1"))
            el.append(f'<line x1="{xx:.1f}" y1="{gy0 - gh}" x2="{xx:.1f}" y2="{gy0}" stroke="#e2e8f0" stroke-width="0.9"/>')
            el.append(txt(xx, gy0 + 15, lbl_x, size=9.5, color=MUTED, anchor="middle"))

        # Sum = 1 top line
        el.append(
            f'<line x1="{gx0}" y1="{gy0 - gh:.1f}" x2="{gx0 + gw}" y2="{gy0 - gh:.1f}" '
            f'stroke="{INK}" stroke-width="1.6" stroke-dasharray="5 3"/>'
        )
        el.append(txt(gx0 + gw / 2, gy0 - gh - 7, "四条曲线之和 ∑ b_{i,3}(t) ≡ 1（单位分解）", size=9.8, color=INK, anchor="middle", weight="700"))

        colors_b = [BLUE, GREEN, ORANGE, PURPLE]
        dashes_b = [None, "6 2", "3 2", None]
        labels_b = [
            ("b0=(1−t)³", 0.11, 0.74, "start"),
            ("b1=3t(1−t)²", 1 / 3, 4 / 9 + 0.055, "middle"),
            ("b2=3t²(1−t)", 2 / 3, 4 / 9 + 0.055, "middle"),
            ("b3=t³", 0.89, 0.74, "end"),
        ]
        # Verify partition of unity & peaks
        assert abs(bernstein(3, 1, 1 / 3) - 4 / 9) < 1e-12
        assert abs(bernstein(3, 2, 2 / 3) - 4 / 9) < 1e-12
        for k in range(51):
            tk = k / 50.0
            vals = [bernstein(3, i, tk) for i in range(4)]
            assert all(v >= -1e-15 for v in vals) and abs(sum(vals) - 1.0) < 1e-12

        for i in range(4):
            pts_i = [(gx0 + (k / 80.0) * gw, gy0 - bernstein(3, i, k / 80.0) * gh) for k in range(81)]
            d_attr = f' stroke-dasharray="{dashes_b[i]}"' if dashes_b[i] else ""
            el.append(f'<path d="{poly_d(pts_i)}" fill="none" stroke="{colors_b[i]}" stroke-width="2.2"{d_attr}/>')
            lb_txt, tx_p, ty_p, anc = labels_b[i]
            el.append(txt(gx0 + tx_p * gw, gy0 - ty_p * gh, lb_txt, size=9.6, color=colors_b[i], anchor=anc, weight="700", halo=True))

        # Peak dots at (1/3, 4/9) and (2/3, 4/9)
        for tx_p, col_p in [(1 / 3, GREEN), (2 / 3, ORANGE)]:
            el.append(f'<circle cx="{gx0 + tx_p * gw:.2f}" cy="{gy0 - (4 / 9) * gh:.2f}" r="3.6" fill="{col_p}" stroke="#fff" stroke-width="1"/>')

        el.append(card(34, 322, 324, 96, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 342, "• 每个权重 b_{i,n}(t) ≥ 0，且总和恒为 1（恰似重心质量配比）；", size=9.7, color=BODY))
        el.append(txt(46, 362, "• 仿射不变性：先旋转控制点再画线 = 先画线再整条旋转；", size=9.7, color=BODY))
        el.append(txt(46, 382, "• t=0 时 b0=1（锁死起点 P0），t=1 时 b3=1（锁死终点 P3），", size=9.7, color=BODY))
        el.append(txt(46, 402, "  中间 P1、P2 像两块磁铁在 t=1/3 与 2/3 处施力最大（峰值 4/9）！", size=9.7, color=BLUE, weight="600"))

        # Right card: Convex Hull vs 6th-degree Lagrange Polynomial Oscillation
        el.append(card(388, 62, 352, 370, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(402, 74, "车身轮廓对比：六次插值狂甩塌陷 vs 贝塞尔凸包安全笼", fg=GREEN, bg=GREEN_SOFT, w=324, h=22, size=10.5))

        wx0, wy_bot, w_span, h_span = 418.0, 294.0, 294.0, 178.0
        y_min_w, y_max_w = -0.60, 1.95

        def w2s(wx, wy):
            sx = wx0 + (wx / 6.0) * w_span
            sy = wy_bot - ((wy - y_min_w) / (y_max_w - y_min_w)) * h_span
            return (sx, sy)

        car_w = [
            (0.0, 0.15),
            (1.0, 0.18),
            (2.0, 0.22),
            (3.0, 1.68),
            (4.0, 0.22),
            (5.0, 0.18),
            (6.0, 0.15),
        ]
        car_s = [w2s(x, y) for x, y in car_w]

        # Convex hull of car_w in world coords: triangle (0,0.15) -> (3,1.68) -> (6,0.15)
        hull_idx = [0, 3, 6]
        hull_pts_s = [car_s[i] for i in hull_idx]
        hull_poly_str = " ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in hull_pts_s)
        el.append(
            f'<polygon points="{hull_poly_str}" fill="#dcfce7" fill-opacity="0.65" '
            f'stroke="{GREEN}" stroke-width="1.3" stroke-dasharray="5 3"/>'
        )
        el.append(
            f'<polyline points="{" ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in car_s)}" '
            f'fill="none" stroke="{SLATE}" stroke-width="1.0" stroke-dasharray="2 2"/>'
        )

        # Evaluate 6th-degree Lagrange polynomial passing through all 7 points
        def eval_lagrange(xw):
            total = 0.0
            for i, (xi, yi) in enumerate(car_w):
                term = yi
                for j, (xj, _) in enumerate(car_w):
                    if i != j:
                        term *= (xw - xj) / (xi - xj)
                total += term
            return total

        lag_world = [(6.0 * k / 120.0, eval_lagrange(6.0 * k / 120.0)) for k in range(121)]
        bez_world = [eval_bezier_bernstein(car_w, k / 120.0) for k in range(121)]

        # Assert Bezier stays strictly inside convex hull [0.15, 1.68] while Lagrange plunges below -0.35!
        bez_ys = [p[1] for p in bez_world]
        lag_ys = [p[1] for p in lag_world]
        assert min(bez_ys) >= 0.15 - 1e-12 and max(bez_ys) <= 1.68 + 1e-12
        assert min(lag_ys) < -0.35

        lag_s = [w2s(x, y) for x, y in lag_world]
        bez_s = [w2s(x, y) for x, y in bez_world]

        el.append(f'<path d="{poly_d(lag_s)}" fill="none" stroke="#dc2626" stroke-width="2.0" stroke-dasharray="5 2.5"/>')
        el.append(f'<path d="{poly_d(bez_s)}" fill="none" stroke="{GREEN}" stroke-width="2.8"/>')

        for idx, pt in enumerate(car_s):
            el.append(f'<circle cx="{pt[0]:.2f}" cy="{pt[1]:.2f}" r="3.6" fill="{INK}" stroke="#fff" stroke-width="1.1"/>')
            dy_l = -9 if idx == 3 else -8
            el.append(txt(pt[0], pt[1] + dy_l, f"P{idx}", size=9.2, color=INK, anchor="middle", weight="700", halo=True))

        # Labels on curves
        min_lag_pt = min(lag_world, key=lambda p: p[1])
        ml_s = w2s(min_lag_pt[0], min_lag_pt[1])
        el.append(txt(565, ml_s[1] + 13, "强迫过每点的六次插值：车头车尾深坑塌陷！", size=9.4, color="#dc2626", anchor="middle", weight="700", halo=True))
        mid_bez_s = w2s(*eval_bezier_bernstein(car_w, 0.5))
        el.append(txt(mid_bez_s[0], mid_bez_s[1] - 9, "贝塞尔曲线：稳守绿色凸包安全笼", size=9.6, color=GREEN, anchor="middle", weight="700", halo=True))

        el.append(card(402, 322, 324, 96, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(414, 342, "• 绿色虚线框 = 拿橡皮筋套住所有控制点绷出的“凸包”；", size=9.7, color=BODY))
        el.append(txt(414, 362, "• 红虚线（六次拉格朗日插值）：死磕过每点，两端龙格震荡深陷；", size=9.7, color="#b91c1c"))
        el.append(txt(414, 382, "• 绿实线（贝塞尔）：放弃穿过中间点，换来绝不出界的流线钢板，", size=9.7, color=BODY))
        el.append(txt(414, 402, "  且保变差缩减（曲线拐弯次数绝不超过控制折线）！", size=9.7, color=GREEN, weight="600"))

        svg = figure(
            448,
            "伯恩斯坦基函数单位分解与贝塞尔曲线凸包安全笼对比拉格朗日插值震荡",
            "左图绘制三次伯恩斯坦基函数 b0..b3 及其非负性与和恒为 1；右图对比 6 个车顶控制点下五次拉格朗日插值两端甩出凸包与贝塞尔曲线平稳锁在绿色凸包内。",
            el,
        )
        write_svg(TOPIC, "bernstein-convex-hull-vs-runge.svg", svg)

    # ------------------------------------------------------------------
    # Fig 3: Why Cubic (n=3) Rules Vector Graphics + Spline Continuity G0/G1/C1
    # ------------------------------------------------------------------
    def build_fig3_cubic_and_splines():
        el = []
        el.extend(
            header(
                "为什么钢笔工具偏爱“三次”再分段拼接？S 形拐点与 G0 / G1 / C1 缝合铁律",
                "上排：二次曲线永远拗不出 S 弯，三次曲线仅靠 4 点包揽单拱、S 拐点与自交环；下排：两段拼接三档平滑度",
            )
        )

        # Top row: 3 cards (w=228 each, x = 20, 266, 512)
        top_specs = [
            (
                20,
                "① 同侧手柄：C 形单拱",
                BLUE,
                BLUE_SOFT,
                [(42, 184), (72, 108), (196, 108), (226, 184)],
                "无拐点，曲率同号（二次也能画）",
            ),
            (
                266,
                "② 异侧手柄：S 形拐点（三次独门！）",
                ORANGE,
                ORANGE_SOFT,
                [(288, 182), (332, 102), (446, 196), (490, 114)],
                "中间曲率过零翻面！二次抛物线绝无可能",
            ),
            (
                512,
                "③ 交叉长手柄：自交环（Loop）",
                PURPLE,
                PURPLE_SOFT,
                [(552, 186), (716, 104), (532, 104), (696, 186)],
                "手柄反叉拉长即可打出丝带结或尖点",
            ),
        ]

        # Verify S-curve inflection point at t=0.5 by symmetry of second card!
        sp0, sp1, sp2, sp3 = top_specs[1][4]
        # B'(t) x B''(t) changes sign between t=0.2 and t=0.8
        def cross_d1_d2(pts, t):
            p0, p1, p2, p3 = pts
            d1x = 3 * ((1 - t) ** 2 * (p1[0] - p0[0]) + 2 * (1 - t) * t * (p2[0] - p1[0]) + t ** 2 * (p3[0] - p2[0]))
            d1y = 3 * ((1 - t) ** 2 * (p1[1] - p0[1]) + 2 * (1 - t) * t * (p2[1] - p1[1]) + t ** 2 * (p3[1] - p2[1]))
            d2x = 6 * ((1 - t) * (p2[0] - 2 * p1[0] + p0[0]) + t * (p3[0] - 2 * p2[0] + p1[0]))
            d2y = 6 * ((1 - t) * (p2[1] - 2 * p1[1] + p0[1]) + t * (p3[1] - 2 * p2[1] + p1[1]))
            return d1x * d2y - d1y * d2x

        assert cross_d1_d2([sp0, sp1, sp2, sp3], 0.15) * cross_d1_d2([sp0, sp1, sp2, sp3], 0.85) < 0

        for cx_card, ctitle, fg, bg, cpts, note_s in top_specs:
            el.append(card(cx_card, 62, 228, 170, rx=10, fill=CARD_BG, stroke=BORDER))
            el.append(pill(cx_card + 10, 72, ctitle, fg=fg, bg=bg, w=208, h=21, size=9.8))
            p0, p1, p2, p3 = cpts
            el.append(f'<line x1="{p0[0]}" y1="{p0[1]}" x2="{p1[0]}" y2="{p1[1]}" stroke="{SLATE}" stroke-width="1.2" stroke-dasharray="3 2"/>')
            el.append(f'<line x1="{p3[0]}" y1="{p3[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="{SLATE}" stroke-width="1.2" stroke-dasharray="3 2"/>')
            el.append(f'<path d="M {p0[0]},{p0[1]} C {p1[0]},{p1[1]} {p2[0]},{p2[1]} {p3[0]},{p3[1]}" fill="none" stroke="{fg}" stroke-width="2.6"/>')
            for pt in (p0, p3):
                el.append(f'<circle cx="{pt[0]}" cy="{pt[1]}" r="3.8" fill="{INK}" stroke="#fff" stroke-width="1"/>')
            for pt in (p1, p2):
                el.append(f'<rect x="{pt[0]-3.2:.1f}" y="{pt[1]-3.2:.1f}" width="6.4" height="6.4" rx="1.2" fill="#fff" stroke="{fg}" stroke-width="1.5"/>')
            if cx_card == 266:
                inf_pt = eval_bezier_bernstein(cpts, 0.5)
                el.append(f'<circle cx="{inf_pt[0]:.1f}" cy="{inf_pt[1]:.1f}" r="4.3" fill="#dc2626" stroke="#fff" stroke-width="1.2"/>')
                el.append(txt(inf_pt[0] + 8, inf_pt[1] - 7, "拐点", size=9.5, color="#dc2626", weight="700", halo=True))
            el.append(txt(cx_card + 114, 219, note_s, size=9.5, color=MUTED, anchor="middle"))

        # Bottom row: 3 cards showing composite Bezier spline continuity at joint J
        # Card 1: G0 corner (broken handles)
        # Card 2: G1 smooth direction (collinear handles, lengths 1 : 2.2)
        # Card 3: C1 velocity continuous (collinear + equal handle lengths 1 : 1, SVG 'S' command)
        bot_specs = [
            (
                20,
                "A. 折断手柄：仅 C0/G0（尖角点）",
                "#dc2626",
                "#fef2f2",
                [(38, 378), (64, 308), (104, 304), (134, 348)],
                [(134, 348), (164, 302), (206, 308), (230, 378)],
                "左右手柄成夹角 → 切线突变出尖折角",
            ),
            (
                266,
                "B. 共线不等长：G1 几何切线连续",
                BLUE,
                BLUE_SOFT,
                [(284, 378), (304, 314), (352, 346), (376, 338)],
                [(376, 338), (430, 320), (468, 334), (492, 378)],
                "三点共线（长短不同）→ 视觉丝滑无折痕",
            ),
            (
                512,
                "C. 共线且等长：C1 导数连续（SVG S）",
                GREEN,
                GREEN_SOFT,
                [(530, 378), (554, 312), (590, 348), (626, 336)],
                [(626, 336), (662, 324), (698, 336), (722, 378)],
                "镜像对称等长 → 方向与运动速度全连续！",
            ),
        ]

        # Assert G1 collinearity on B & C1 vector equality on C
        _, _, _, _, seg1_b, seg2_b, _ = bot_specs[1]
        v1_b = (seg1_b[3][0] - seg1_b[2][0], seg1_b[3][1] - seg1_b[2][1])  # (24, -8)
        v2_b = (seg2_b[1][0] - seg2_b[0][0], seg2_b[1][1] - seg2_b[0][1])  # (54, -18) = 2.25 * (24, -8)
        assert abs(v1_b[0] * v2_b[1] - v1_b[1] * v2_b[0]) < 1e-9

        _, _, _, _, seg1_c, seg2_c, _ = bot_specs[2]
        v1_c = (seg1_c[3][0] - seg1_c[2][0], seg1_c[3][1] - seg1_c[2][1])  # (36, -12)
        v2_c = (seg2_c[1][0] - seg2_c[0][0], seg2_c[1][1] - seg2_c[0][1])  # (36, -12)
        assert v1_c == v2_c

        for cx_card, btitle, fg, bg, s1, s2, bnote in bot_specs:
            el.append(card(cx_card, 248, 228, 190, rx=10, fill=CARD_BG, stroke=BORDER))
            el.append(pill(cx_card + 10, 258, btitle, fg=fg, bg=bg, w=208, h=21, size=9.6))
            # Draw both cubic segments
            el.append(f'<path d="M {s1[0][0]},{s1[0][1]} C {s1[1][0]},{s1[1][1]} {s1[2][0]},{s1[2][1]} {s1[3][0]},{s1[3][1]}" fill="none" stroke="{fg}" stroke-width="2.6"/>')
            el.append(f'<path d="M {s2[0][0]},{s2[0][1]} C {s2[1][0]},{s2[1][1]} {s2[2][0]},{s2[2][1]} {s2[3][0]},{s2[3][1]}" fill="none" stroke="{fg}" stroke-width="2.6" stroke-opacity="0.82"/>')
            # Highlight joint handles s1[2] -- J -- s2[1]
            el.append(f'<line x1="{s1[2][0]}" y1="{s1[2][1]}" x2="{s1[3][0]}" y2="{s1[3][1]}" stroke="{INK}" stroke-width="1.5"/>')
            el.append(f'<line x1="{s2[0][0]}" y1="{s2[0][1]}" x2="{s2[1][0]}" y2="{s2[1][1]}" stroke="{INK}" stroke-width="1.5"/>')
            for hp in (s1[2], s2[1]):
                el.append(f'<circle cx="{hp[0]}" cy="{hp[1]}" r="3.5" fill="#fff" stroke="{INK}" stroke-width="1.4"/>')
            jpt = s1[3]
            el.append(f'<circle cx="{jpt[0]}" cy="{jpt[1]}" r="4.6" fill="{fg}" stroke="#fff" stroke-width="1.3"/>')
            el.append(txt(jpt[0], jpt[1] + 17, "锚点 J", size=9.3, color=fg, anchor="middle", weight="700", halo=True))
            el.append(txt(cx_card + 114, 424, bnote, size=9.4, color=MUTED, anchor="middle"))

        svg = figure(
            452,
            "三次贝塞尔曲线形状表达力（单拱、S拐点、自交环）与复合样条拼接连续性（G0/G1/C1）",
            "上排对比同侧手柄单拱、异侧手柄S形拐点与交叉手柄自交环；下排对比分段拼接处手柄折断（G0尖角）、三点共线不等长（G1切线连续）与共线等长镜像（C1一阶导连续）。",
            el,
        )
        write_svg(TOPIC, "cubic-inflection-and-spline-joins.svg", svg)

    # ------------------------------------------------------------------
    # Fig 4: Can Bezier Draw an Exact Circle? k=0.55228475 Drift vs Rational NURBS Exact Circle
    # ------------------------------------------------------------------
    def build_fig4_circle_and_rational():
        el = []
        el.extend(
            header(
                "惊人反例：三次贝塞尔竟然画不出绝对正圆！k≈0.55228 误差解剖与 NURBS 救场",
                "左：四段三次曲线拟合圆弧的千倍放大径向漂移；右：给控制点加上权重 w1=√2/2 后误差严格归零",
            )
        )

        k_std = 4.0 * (math.sqrt(2.0) - 1.0) / 3.0  # 0.5522847498307936
        # Verify radial drift of standard quarter-circle cubic Bezier
        std_pts = [(1.0, 0.0), (1.0, k_std), (k_std, 1.0), (0.0, 1.0)]
        drifts_std = []
        for i in range(401):
            t = i / 400.0
            x, y = eval_bezier_bernstein(std_pts, t)
            r = math.hypot(x, y)
            drifts_std.append((t, math.degrees(math.atan2(y, x)), r - 1.0))
        max_drift_std = max(d[2] for d in drifts_std)
        min_drift_std = min(d[2] for d in drifts_std)
        assert abs(drifts_std[200][2]) < 1e-15  # exact 0 at t=0.5 (45 deg)
        assert min_drift_std >= -1e-15  # never dips inside unit circle
        assert 2.72e-4 < max_drift_std < 2.73e-4  # ~0.00027253

        # Verify Rational Quadratic Bezier with w0=1, w1=sqrt(2)/2, w2=1 is IDENTICALLY on unit circle!
        w0, w1, w2 = 1.0, math.sqrt(2.0) / 2.0, 1.0
        for i in range(101):
            t = i / 100.0
            b0, b1, b2 = (1 - t) ** 2, 2 * t * (1 - t), t ** 2
            denom = b0 * w0 + b1 * w1 + b2 * w2
            rx = (b0 * 1.0 * w0 + b1 * 1.0 * w1 + b2 * 0.0 * w2) / denom
            ry = (b0 * 0.0 * w0 + b1 * 1.0 * w1 + b2 * 1.0 * w2) / denom
            assert abs(rx * rx + ry * ry - 1.0) < 1e-15

        # Left card: Quarter circle + 1000x radial drift plot
        el.append(card(20, 62, 352, 370, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(34, 74, "三次多项式拟合 90° 圆弧：魔术常数 k = 0.55228475", fg=ORANGE, bg=ORANGE_SOFT, w=324, h=22, size=10.3))

        # Mini quarter-circle geometry on upper-left of left card
        ox, oy, rad = 64.0, 224.0, 108.0
        el.append(f'<line x1="{ox}" y1="{oy}" x2="{ox + rad + 16}" y2="{oy}" stroke="{HAIRLINE}" stroke-width="1"/>')
        el.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy - rad - 16}" stroke="{HAIRLINE}" stroke-width="1"/>')
        # True circle arc
        el.append(
            f'<path d="M {ox + rad},{oy} A {rad},{rad} 0 0 0 {ox},{oy - rad}" '
            f'fill="none" stroke="{BLUE}" stroke-width="2.2"/>'
        )
        # Control handles (1,0)->(1,k)->(k,1)->(0,1)
        s_p0 = (ox + rad, oy)
        s_p1 = (ox + rad, oy - k_std * rad)
        s_p2 = (ox + k_std * rad, oy - rad)
        s_p3 = (ox, oy - rad)
        el.append(
            f'<polyline points="{s_p0[0]:.1f},{s_p0[1]:.1f} {s_p1[0]:.1f},{s_p1[1]:.1f} {s_p2[0]:.1f},{s_p2[1]:.1f} {s_p3[0]:.1f},{s_p3[1]:.1f}" '
            f'fill="none" stroke="{ORANGE}" stroke-width="1.3" stroke-dasharray="4 2"/>'
        )
        mid_45 = (ox + rad * math.sqrt(0.5), oy - rad * math.sqrt(0.5))
        el.append(f'<circle cx="{mid_45[0]:.1f}" cy="{mid_45[1]:.1f}" r="3.8" fill="{GREEN}" stroke="#fff" stroke-width="1"/>')
        el.append(txt(mid_45[0] + 10, mid_45[1] + 4, "t=0.5 强制贴圆", size=9.4, color=GREEN, weight="700", halo=True))
        for sp, slbl, dx, dy in [
            (s_p0, "(1,0)", 2, 14),
            (s_p1, "(1, k)", 22, 3),
            (s_p2, "(k, 1)", 6, -7),
            (s_p3, "(0,1)", 22, -3),
        ]:
            el.append(f'<circle cx="{sp[0]:.1f}" cy="{sp[1]:.1f}" r="3.5" fill="{ORANGE}" stroke="#fff" stroke-width="1"/>')
            el.append(txt(sp[0] + dx, sp[1] + dy, slbl, size=9.4, color=ORANGE, anchor="middle", weight="700", halo=True))

        # Formula box on upper-right of left card
        el.append(card(216, 112, 142, 112, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(226, 132, "手柄长度公式：", size=9.8, color=INK, weight="700"))
        el.append(txt(226, 152, "k = 4(√2 − 1) / 3", size=10.2, color=ORANGE, weight="700", cls="mono"))
        el.append(txt(226, 170, "  ≈ 0.55228475", size=9.8, color=ORANGE, cls="mono"))
        el.append(txt(226, 192, "半径 1000px 大圆", size=9.5, color=BODY))
        el.append(txt(226, 210, "最大鼓包仅 0.27px！", size=9.5, color=GREEN, weight="700"))

        # Bottom sub-chart inside left card: 1000x magnified radial drift r(theta) - 1
        ex0, ey0, ew, eh = 68.0, 368.0, 276.0, 82.0
        el.append(txt(202, 266, "径向误差 Δr = r(θ) − 1 放大 3000 倍实测曲线", size=10.0, color=INK, anchor="middle", weight="700"))
        el.append(f'<line x1="{ex0}" y1="{ey0}" x2="{ex0 + ew}" y2="{ey0}" stroke="{BLUE}" stroke-width="1.4"/>')
        el.append(txt(ex0 - 6, ey0 + 3, "0", size=9.2, color=BLUE, anchor="end", weight="700"))
        top_err_y = ey0 - (max_drift_std / 3.0e-4) * eh
        el.append(f'<line x1="{ex0}" y1="{top_err_y:.1f}" x2="{ex0 + ew}" y2="{top_err_y:.1f}" stroke="#fed7aa" stroke-width="1" stroke-dasharray="3 2"/>')
        el.append(txt(ex0 - 6, top_err_y + 3, "+2.73e-4", size=8.8, color=ORANGE, anchor="end"))

        for deg_m in [0, 45, 90]:
            xx = ex0 + (deg_m / 90.0) * ew
            el.append(f'<circle cx="{xx:.1f}" cy="{ey0}" r="3.2" fill="{BLUE}"/>')
            el.append(txt(xx, ey0 + 15, f"{deg_m}°", size=9.2, color=MUTED, anchor="middle"))

        err_pts = [(ex0 + (ang / 90.0) * ew, ey0 - (dr / 3.0e-4) * eh) for _, ang, dr in drifts_std]
        el.append(f'<path d="{poly_d(err_pts)}" fill="none" stroke="{ORANGE}" stroke-width="2.2"/>')
        el.append(txt(ex0 + ew * 0.23, top_err_y - 6, "鼓出 +0.027%", size=9.2, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(ex0 + ew * 0.77, top_err_y - 6, "鼓出 +0.027%", size=9.2, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(196, 412, "注：若改取极小极大常数 c≈0.551915，误差可再压低 5 倍至 ±5.5e-5", size=9.3, color=MUTED, anchor="middle"))

        # Right card: Rational Bezier / NURBS exact circle
        el.append(card(388, 62, 352, 370, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(402, 74, "有理贝塞尔 / NURBS：引入齐次权重 w 实现 0 误差真圆！", fg=GREEN, bg=GREEN_SOFT, w=324, h=22, size=10.3))

        rox, roy, rrad = 456.0, 238.0, 122.0
        el.append(f'<line x1="{rox}" y1="{roy}" x2="{rox + rrad + 24}" y2="{roy}" stroke="{HAIRLINE}" stroke-width="1"/>')
        el.append(f'<line x1="{rox}" y1="{roy}" x2="{rox}" y2="{roy - rrad - 24}" stroke="{HAIRLINE}" stroke-width="1"/>')
        rp0 = (rox + rrad, roy)
        rp1 = (rox + rrad, roy - rrad)
        rp2 = (rox, roy - rrad)

        # Control polygon P0 - P1 - P2
        el.append(
            f'<polyline points="{rp0[0]},{rp0[1]} {rp1[0]},{rp1[1]} {rp2[0]},{rp2[1]}" '
            f'fill="none" stroke="{SLATE}" stroke-width="1.3" stroke-dasharray="4 3"/>'
        )
        # Compare ordinary quadratic (w1=1 -> parabola dipping inside!) vs rational (w1=sqrt(2)/2 -> exact circle!)
        quad_unweighted = [eval_bezier_bernstein([rp0, rp1, rp2], i / 60.0) for i in range(61)]
        el.append(f'<path d="{poly_d(quad_unweighted)}" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="4 3"/>')
        el.append(
            f'<path d="M {rp0[0]},{rp0[1]} A {rrad},{rrad} 0 0 0 {rp2[0]},{rp2[1]}" '
            f'fill="none" stroke="{GREEN}" stroke-width="2.8"/>'
        )

        # Midpoint comparison at t=0.5: unweighted is (0.75, 0.75) -> r = 0.75*sqrt(2) = 1.06066 OUTSIDE!
        uw_mid = eval_bezier_bernstein([rp0, rp1, rp2], 0.5)
        rt_mid = (rox + rrad * math.sqrt(0.5), roy - rrad * math.sqrt(0.5))
        el.append(f'<line x1="{rp1[0]}" y1="{rp1[1]}" x2="{rox}" y2="{roy}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="2 2"/>')
        el.append(f'<circle cx="{uw_mid[0]:.1f}" cy="{uw_mid[1]:.1f}" r="3.4" fill="#64748b"/>')
        el.append(txt(uw_mid[0] + 10, uw_mid[1] - 4, "w1=1 普通抛物线 (偏外 6.1%)", size=9.3, color=SLATE, halo=True))
        el.append(f'<circle cx="{rt_mid[0]:.1f}" cy="{rt_mid[1]:.1f}" r="4.2" fill="{GREEN}" stroke="#fff" stroke-width="1.2"/>')
        el.append(txt(rt_mid[0] + 22, rt_mid[1] + 16, "w1=√2/2 拉回真圆 (误差 ≡ 0)", size=9.5, color=GREEN, weight="700", halo=True))

        for rpt, rlbl, dx, dy, col in [
            (rp0, "P0(1,0) w0=1", 4, 16, INK),
            (rp1, "P1(1,1) w1=√2/2", 8, -9, GREEN),
            (rp2, "P2(0,1) w2=1", 38, -4, INK),
        ]:
            el.append(f'<circle cx="{rpt[0]}" cy="{rpt[1]}" r="4.0" fill="{col}" stroke="#fff" stroke-width="1.1"/>')
            el.append(txt(rpt[0] + dx, rpt[1] + dy, rlbl, size=9.5, color=col, anchor="middle", weight="700", halo=True))

        el.append(card(402, 278, 324, 138, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(414, 298, "• 为什么多项式画不出正圆？x(t)²+y(t)² 最高次项系数 a_n²+b_n²>0，", size=9.5, color=BODY))
        el.append(txt(414, 317, "  不可能恒等于常数 R²！网页/字体用 k≈0.55228 近似已足够肉眼无感；", size=9.5, color=BODY))
        el.append(txt(414, 338, "• 航空发动机与汽车模具（CAD）不允许哪怕微米级原理误差：", size=9.5, color=BODY))
        el.append(txt(414, 357, "  借射影几何把三维锥面投影回平面，分子分母同乘权重 w_i：", size=9.5, color=BODY))
        el.append(txt(414, 377, "  w1 < 1 精确生成椭圆/正圆，w1 = 1 抛物线，w1 > 1 双曲线！", size=9.5, color=GREEN, weight="700"))
        el.append(txt(414, 397, "  再结合分段局部B样条，就诞生了工业界霸主 NURBS 曲面。", size=9.5, color=INK, weight="600"))

        svg = figure(
            446,
            "三次贝塞尔曲线拟合正圆的径向漂移误差（k≈0.55228）与有理贝塞尔（NURBS）零误差真圆对比",
            "左图展示四段三次贝塞尔用 k=4(√2-1)/3 近似圆弧时最大 +0.027% 的径向漂移；右图展示有理二次贝塞尔赋予角点权重 w1=√2/2 后严格满足 x²+y²≡1。",
            el,
        )
        write_svg(TOPIC, "circle-paradox-and-rational-nurbs.svg", svg)

    # ------------------------------------------------------------------
    # Fig 5: CSS cubic-bezier Time Easing + Spatial Equal-dt vs Equal-Arc-Length Trap
    # ------------------------------------------------------------------
    def build_fig5_css_and_arclength():
        el = []
        el.extend(
            header(
                "从手机滑屏动画到自动驾驶轨迹：CSS 时间缓动与“等 t 不等速”陷阱",
                "左：CSS cubic-bezier 怎样把曲线斜率变成动画快慢与回弹；右：为什么按 Δt=0.1 走车会忽快忽慢？",
            )
        )

        # Left card: CSS cubic-bezier(x1, y1, x2, y2)
        el.append(card(20, 62, 352, 372, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(34, 74, "时间域贝塞尔：CSS cubic-bezier(x1, y1, x2, y2)", fg=PURPLE, bg=PURPLE_SOFT, w=324, h=22, size=10.5))

        cx0, cy0, cw, ch = 68.0, 296.0, 248.0, 124.0

        def c2s_clean(ux, uy):
            return (cx0 + ux * cw, cy0 - uy * ch)

        el.append(f'<rect x="{cx0}" y="{cy0 - ch}" width="{cw}" height="{ch}" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>')
        el.append(txt(cx0 + cw / 2, cy0 + 18, "输入时间比例 x ∈ [0, 1]（禁止越界防时间倒流）", size=9.5, color=MUTED, anchor="middle"))
        el.append(txt(cx0 - 7, cy0 + 3, "0%", size=9.2, color=MUTED, anchor="end"))
        el.append(txt(cx0 - 7, cy0 - ch + 4, "100%", size=9.2, color=MUTED, anchor="end"))

        el.append(f'<line x1="{cx0}" y1="{cy0}" x2="{cx0 + cw}" y2="{cy0 - ch}" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="4 3"/>')
        eio_pts = [c2s_clean(*eval_bezier_bernstein([(0, 0), (0.42, 0.0), (0.58, 1.0), (1, 1)], k / 80.0)) for k in range(81)]
        el.append(f'<path d="{poly_d(eio_pts)}" fill="none" stroke="{BLUE}" stroke-width="2.4"/>')

        ovr_world = [eval_bezier_bernstein([(0, 0), (0.34, 1.45), (0.64, 1.15), (1, 1)], k / 80.0) for k in range(81)]
        assert max(p[1] for p in ovr_world) > 1.10
        ovr_pts = [c2s_clean(*p) for p in ovr_world]
        el.append(f'<path d="{poly_d(ovr_pts)}" fill="none" stroke="{PURPLE}" stroke-width="2.4"/>')
        ph1 = c2s_clean(0.34, 1.45)
        el.append(f'<line x1="{cx0}" y1="{cy0}" x2="{ph1[0]:.1f}" y2="{ph1[1]:.1f}" stroke="{PURPLE}" stroke-width="1.2" stroke-dasharray="3 2"/>')
        el.append(f'<circle cx="{ph1[0]:.1f}" cy="{ph1[1]:.1f}" r="3.6" fill="{PURPLE}" stroke="#fff" stroke-width="1"/>')
        el.append(txt(ph1[0] + 8, ph1[1] + 3, "y1=1.45 冲过 100% 产生Q弹回弹！", size=9.3, color=PURPLE, weight="700", halo=True))
        el.append(txt(cx0 + cw * 0.66, cy0 - ch * 0.42, "ease-in-out：两头平缓=慢起慢停", size=9.3, color=BLUE, weight="700", halo=True))
        el.append(txt(cx0 + cw * 0.36, cy0 - ch * 0.25, "linear 匀速", size=9.0, color=SLATE, halo=True))

        el.append(card(34, 324, 324, 96, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(46, 344, "• 曲线斜率 dy/dx 就是瞬时速度：越陡冲得越快，越平越慢；", size=9.6, color=BODY))
        el.append(txt(46, 364, "• 纵坐标 y1, y2 允许超出 [0,1]，弹窗就会冲过头再弹回来；", size=9.6, color=BODY))
        el.append(txt(46, 384, "• 横坐标 x1, x2 严禁出 [0,1]：否则曲线横着往回折，同一时刻", size=9.6, color=BODY))
        el.append(txt(46, 404, "  对应三个位置（时间倒流），浏览器会直接判为非法丢弃！", size=9.6, color=PURPLE, weight="600"))

        # Right card: Equal dt vs Equal Arc-Length reparameterization
        el.append(card(388, 62, 352, 372, rx=10, fill=CARD_BG, stroke=BORDER))
        el.append(pill(402, 74, "空间轨迹陷阱：等参数 Δt=0.1 ≠ 等距离匀速行驶！", fg=ORANGE, bg=ORANGE_SOFT, w=324, h=22, size=10.5))

        # Curve 1 (upper): Equal dt = 0.1 with short P0P1 handle & very long P2P3 handle
        u_pts = [(418.0, 184.0), (432.0, 124.0), (540.0, 114.0), (712.0, 184.0)]
        el.append(txt(414, 112, "① 直接按 t = 0, 0.1, 0.2, …, 1.0 采样（11 颗橙点）：", size=9.8, color=ORANGE, weight="700"))
        el.append(
            f'<polyline points="{" ".join(f"{p[0]},{p[1]}" for p in u_pts)}" '
            f'fill="none" stroke="#cbd5e1" stroke-width="1.1" stroke-dasharray="3 2"/>'
        )
        el.append(
            f'<path d="M {u_pts[0][0]},{u_pts[0][1]} C {u_pts[1][0]},{u_pts[1][1]} {u_pts[2][0]},{u_pts[2][1]} {u_pts[3][0]},{u_pts[3][1]}" '
            f'fill="none" stroke="{ORANGE}" stroke-width="2.3"/>'
        )
        dt_samples = [eval_bezier_bernstein(u_pts, k / 10.0) for k in range(11)]
        dt_gaps = [math.hypot(dt_samples[k + 1][0] - dt_samples[k][0], dt_samples[k + 1][1] - dt_samples[k][1]) for k in range(10)]
        assert max(dt_gaps) / min(dt_gaps) > 2.6  # dramatic speed variation!

        for pt in dt_samples:
            el.append(f'<circle cx="{pt[0]:.2f}" cy="{pt[1]:.2f}" r="4.0" fill="{ORANGE}" stroke="#fff" stroke-width="1.1"/>')
        el.append(txt(448, 202, "短手柄处挤成一团（慢）", size=9.2, color=ORANGE, anchor="middle", weight="600"))
        el.append(txt(640, 202, "长跨度处大步狂飙（快 2.8 倍！）", size=9.2, color=ORANGE, anchor="middle", weight="600"))

        # Curve 2 (lower, shifted down by +102px): Arc-length parameterized 11 green dots!
        v_pts = [(p[0], p[1] + 102.0) for p in u_pts]
        el.append(txt(414, 224, "② 弧长重参数化 s(t) = ∫|B'(u)|du 等距采样（11 颗绿点）：", size=9.8, color=GREEN, weight="700"))
        el.append(
            f'<path d="M {v_pts[0][0]},{v_pts[0][1]} C {v_pts[1][0]},{v_pts[1][1]} {v_pts[2][0]},{v_pts[2][1]} {v_pts[3][0]},{v_pts[3][1]}" '
            f'fill="none" stroke="{GREEN}" stroke-width="2.3"/>'
        )
        # Compute dense LUT of 2000 steps to place 11 equal-arc-length points
        dense_N = 2000
        dense_pts = [eval_bezier_bernstein(v_pts, i / dense_N) for i in range(dense_N + 1)]
        cum_s = [0.0]
        for i in range(dense_N):
            cum_s.append(cum_s[-1] + math.hypot(dense_pts[i + 1][0] - dense_pts[i][0], dense_pts[i + 1][1] - dense_pts[i][1]))
        total_len = cum_s[-1]

        arc_samples = []
        idx_s = 0
        for k in range(11):
            target = total_len * (k / 10.0)
            while idx_s < dense_N and cum_s[idx_s + 1] < target:
                idx_s += 1
            if idx_s >= dense_N:
                arc_samples.append(dense_pts[-1])
            else:
                seg_l = cum_s[idx_s + 1] - cum_s[idx_s]
                frac = 0.0 if seg_l == 0 else (target - cum_s[idx_s]) / seg_l
                arc_samples.append(lerp2(dense_pts[idx_s], dense_pts[idx_s + 1], frac))

        arc_gaps = [math.hypot(arc_samples[k + 1][0] - arc_samples[k][0], arc_samples[k + 1][1] - arc_samples[k][1]) for k in range(10)]
        assert max(arc_gaps) / min(arc_gaps) < 1.03  # genuinely uniform chord steps!

        for pt in arc_samples:
            el.append(f'<circle cx="{pt[0]:.2f}" cy="{pt[1]:.2f}" r="4.0" fill="{GREEN}" stroke="#fff" stroke-width="1.1"/>')
        el.append(txt(564, 304, "像铁轨枕木一样步步等距！数控机床与自动驾驶必做这一步", size=9.3, color=GREEN, anchor="middle", weight="700"))

        el.append(card(402, 324, 324, 96, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(414, 344, "• 贝塞尔弧长 ∫√(x'²+y'²)dt 一般没有初等公式解（阿贝尔积分）！", size=9.6, color=BODY))
        el.append(txt(414, 364, "• 游戏摄像机、激光切割头与无人车变道规划，都必须先用高斯积", size=9.6, color=BODY))
        el.append(txt(414, 384, "  分或查表把弧长 s 反解回 t(s)，否则过弯就会急刹顿挫；", size=9.6, color=BODY))
        el.append(txt(414, 404, "• 同理：三次曲线的平行等距线（描边）高达 10 次代数曲线！", size=9.6, color=ORANGE, weight="600"))

        svg = figure(
            448,
            "CSS cubic-bezier 动画时间缓动曲线与空间贝塞尔等参数步长 vs 等弧长匀速重参数化对比",
            "左图对比 CSS linear、ease-in-out 与超出 100% 的弹性回弹曲线并解释 x∈[0,1] 防时间倒流约束；右图对比 Δt=0.1 非匀速点列（速度相差 2.8 倍）与数值弧长重参数化后的等距点列。",
            el,
        )
        write_svg(TOPIC, "css-easing-and-arclength-trap.svg", svg)

    build_fig1_de_casteljau()
    build_fig2_bernstein_convex_hull()
    build_fig3_cubic_and_splines()
    build_fig4_circle_and_rational()
    build_fig5_css_and_arclength()


@register(
    "mobius-strip",
    "莫比乌斯环：单侧不可定向拓扑、剪纸二分三分铁律、克莱因瓶与六色地图、√3最短纸带定理及无感电阻应用",
    "geometry_analysis",
)
def build_mobius_strip():
    TOPIC = "mobius-strip"

    def badge(x, y, label, fill=BLUE_SOFT, fg=BLUE, w=None, h=22, size=10.5):
        return pill(x, y, label, fg=fg, bg=fill, w=w, h=h, size=size)

    def proj3d(x, y, z, cx, cy, scale, elev_deg=32.0, azim_deg=-52.0):
        az = math.radians(azim_deg)
        el_ang = math.radians(elev_deg)
        # Rotate around Z by azim, then tilt around X by elev
        x1 = x * math.cos(az) - y * math.sin(az)
        y1 = x * math.sin(az) + y * math.cos(az)
        sx = cx + scale * x1
        sy = cy - scale * (z * math.cos(el_ang) - y1 * math.sin(el_ang))
        depth = y1 * math.cos(el_ang) + z * math.sin(el_ang)
        return sx, sy, depth

    def mobius_pt_and_normal(u, v, R=1.0):
        cu, su = math.cos(u), math.sin(u)
        ch, sh = math.cos(0.5 * u), math.sin(0.5 * u)
        rad = R + v * ch
        x = rad * cu
        y = rad * su
        z = v * sh
        # Partial derivatives r_u and r_v; choose r_v x r_u so N(0, 0) = (0, 0, +1)
        xu = -0.5 * v * sh * cu - rad * su
        yu = -0.5 * v * sh * su + rad * cu
        zu = 0.5 * v * ch
        xv = ch * cu
        yv = ch * su
        zv = sh
        nx = yv * zu - zv * yu
        ny = zv * xu - xv * zu
        nz = xv * yu - yv * xu
        norm = math.sqrt(nx * nx + ny * ny + nz * nz)
        return (x, y, z), (nx / norm, ny / norm, nz / norm)

    # Core orientation-reversal verification: N(2*pi, 0) == -N(0, 0) and N(4*pi, 0) == +N(0, 0)
    _, n0 = mobius_pt_and_normal(0.0, 0.0)
    _, n2pi = mobius_pt_and_normal(2.0 * math.pi, 0.0)
    _, n4pi = mobius_pt_and_normal(4.0 * math.pi, 0.0)
    assert abs((n0[0] * n2pi[0] + n0[1] * n2pi[1] + n0[2] * n2pi[2]) - (-1.0)) < 1e-12
    assert abs((n0[0] * n4pi[0] + n0[1] * n4pi[1] + n0[2] * n4pi[2]) - 1.0) < 1e-12

    # ------------------------------------------------------------------
    # Figure 1: Fundamental Polygon Gluing + 3D Normal Flip (4pi Animation)
    # ------------------------------------------------------------------
    def build_fig1_gluing_and_normal():
        el = []
        el += header(
            "半圈扭转的拓扑魔法：从双面双边圆柱环到单面单边莫比乌斯环",
            "左：基本矩形粘合法则与表盘旋向翻转　|　右：三维正交投影与法向量绕行 4π（720°）双圈归位",
        )

        # Left card: Cylinder vs Mobius fundamental square gluing
        el.append(card(18, 66, 344, 392))
        el.append(txt(34, 90, "基本多边形粘合对比（纸条 [0, L] × [−w, w]）", size=12.6, weight="700", color=INK))

        # Top sub-box: Cylinder
        el.append(card(32, 102, 316, 134, rx=8, fill="#f8fafc", stroke=BORDER))
        el.append(badge(42, 110, "普通圆柱环：(0, y) ~ (L, y) 同向粘合", fill=BLUE_SOFT, fg=BLUE, w=234, h=20, size=10.2))
        rx0, ry0, rw, rh = 52, 142, 174, 58
        el.append(f'<rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="#eff6ff" stroke="none"/>')
        # Top edge #1 (blue), bottom edge #2 (green)
        el.append(f'<line x1="{rx0}" y1="{ry0}" x2="{rx0 + rw}" y2="{ry0}" stroke="{BLUE}" stroke-width="2.6"/>')
        el.append(f'<line x1="{rx0}" y1="{ry0 + rh}" x2="{rx0 + rw}" y2="{ry0 + rh}" stroke="{GREEN}" stroke-width="2.6"/>')
        # Left & right vertical edges pointing UP (same orientation)
        el.append(f'<line x1="{rx0}" y1="{ry0 + rh}" x2="{rx0}" y2="{ry0 + 3}" stroke="{ORANGE}" stroke-width="2.2" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{rx0 + rw}" y1="{ry0 + rh}" x2="{rx0 + rw}" y2="{ry0 + 3}" stroke="{ORANGE}" stroke-width="2.2" marker-end="url(#arr-orange)"/>')
        el.append(txt(rx0 + rw / 2, ry0 - 5, "上边 ①（长 L 独立圆）", size=9.4, color=BLUE, anchor="middle", weight="600"))
        el.append(txt(rx0 + rw / 2, ry0 + rh + 13, "下边 ②（长 L 独立圆）", size=9.4, color=GREEN, anchor="middle", weight="600"))
        # Two small clockwise clocks inside
        for clk_x in (rx0 + 44, rx0 + rw - 44):
            clk_y = ry0 + rh / 2
            el.append(f'<circle cx="{clk_x:.1f}" cy="{clk_y:.1f}" r="14" fill="#fff" stroke="{BLUE}" stroke-width="1.3"/>')
            el.append(txt(clk_x, clk_y + 4, "↻", size=13.5, color=BLUE, anchor="middle", weight="700"))
        el.append(f'<line x1="{rx0 + 64}" y1="{ry0 + rh / 2}" x2="{rx0 + rw - 64}" y2="{ry0 + rh / 2}" stroke="{MUTED}" stroke-width="1.2" stroke-dasharray="3 2.5" marker-end="url(#arr-muted)"/>')
        # Summary right column
        el.append(txt(242, 154, "• 2 个独立面", size=10.0, color=BODY, weight="600"))
        el.append(txt(242, 173, "• 2 条闭合边", size=10.0, color=BODY, weight="600"))
        el.append(txt(242, 192, "• 可定向（↻→↻）", size=10.0, color=BLUE, weight="700"))
        el.append(txt(42, 228, "上蓝接上蓝、下绿接下绿：正反两面永远隔绝", size=9.6, color=MUTED))

        # Bottom sub-box: Mobius strip
        el.append(card(32, 246, 316, 198, rx=8, fill="#fffdf9", stroke="#fed7aa"))
        el.append(badge(42, 254, "莫比乌斯环：(0, y) ~ (L, −y) 拧 180° 粘合", fill=ORANGE_SOFT, fg=ORANGE, w=254, h=20, size=10.2))
        mx0, my0, mw, mh = 52, 290, 174, 62
        el.append(f'<rect x="{mx0}" y="{my0}" width="{mw}" height="{mh}" fill="{ORANGE_SOFT}" stroke="none"/>')
        # Top half-edge P->Q and bottom half-edge Q->P (BOTH form ONE single loop of length 2L!)
        el.append(f'<line x1="{mx0}" y1="{my0}" x2="{mx0 + mw}" y2="{my0}" stroke="{PURPLE}" stroke-width="2.6"/>')
        el.append(f'<line x1="{mx0}" y1="{my0 + mh}" x2="{mx0 + mw}" y2="{my0 + mh}" stroke="{PURPLE}" stroke-width="2.6" stroke-dasharray="5 2.5"/>')
        # Left seam UP, right seam DOWN!
        el.append(f'<line x1="{mx0}" y1="{my0 + mh}" x2="{mx0}" y2="{my0 + 3}" stroke="{ORANGE}" stroke-width="2.3" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{mx0 + mw}" y1="{my0}" x2="{mx0 + mw}" y2="{my0 + mh - 3}" stroke="{ORANGE}" stroke-width="2.3" marker-end="url(#arr-orange)"/>')
        el.append(txt(mx0 - 7, my0 + 5, "P", size=9.8, color=PURPLE, anchor="end", weight="700"))
        el.append(txt(mx0 + mw + 7, my0 + 5, "Q", size=9.8, color=PURPLE, weight="700"))
        el.append(txt(mx0 - 7, my0 + mh + 3, "Q", size=9.8, color=PURPLE, anchor="end", weight="700"))
        el.append(txt(mx0 + mw + 7, my0 + mh + 3, "P", size=9.8, color=PURPLE, weight="700"))
        el.append(txt(mx0 + mw / 2, my0 - 5, "前半段边 P→Q（长 L）", size=9.4, color=PURPLE, anchor="middle", weight="600"))
        el.append(txt(mx0 + mw / 2, my0 + mh + 13, "后半段边 Q→P（拼成唯一长 2L 边！）", size=9.4, color=PURPLE, anchor="middle", weight="600"))
        # Clock reversal inside Mobius rectangle!
        cy_m = my0 + mh / 2
        el.append(f'<circle cx="{mx0 + 44:.1f}" cy="{cy_m:.1f}" r="14.5" fill="#fff" stroke="{BLUE}" stroke-width="1.4"/>')
        el.append(txt(mx0 + 44, cy_m + 4.5, "↻", size=14.0, color=BLUE, anchor="middle", weight="700"))
        el.append(f'<circle cx="{mx0 + mw - 44:.1f}" cy="{cy_m:.1f}" r="14.5" fill="#fff" stroke="{ORANGE}" stroke-width="1.4"/>')
        el.append(txt(mx0 + mw - 44, cy_m + 4.5, "↺", size=14.0, color=ORANGE, anchor="middle", weight="700"))
        el.append(f'<line x1="{mx0 + 64}" y1="{cy_m}" x2="{mx0 + mw - 64}" y2="{cy_m}" stroke="{ORANGE}" stroke-width="1.3" stroke-dasharray="3 2.5" marker-end="url(#arr-orange)"/>')
        el.append(txt(244, 304, "• 唯一 1 个面", size=10.0, color=ORANGE, weight="700"))
        el.append(txt(244, 323, "• 唯一 1 条边", size=10.0, color=PURPLE, weight="700"))
        el.append(txt(244, 342, "• 不可定向！", size=10.0, color=ORANGE, weight="700"))

        el.append(txt(42, 386, "• 追边检验：左上 P → 右上 Q ≡ 左下 Q → 右下 P ≡ 左上 P，总长 2L；", size=9.6, color=BODY))
        el.append(txt(42, 405, "• 不可定向检验：顺时针表盘 ↻ 跨过右端翻转粘合线回来，上下颠倒变", size=9.6, color=BODY))
        el.append(txt(42, 424, "  成逆时针镜像 ↺！欧拉示性数 χ = 0 与圆柱相同，但定向性截然相反。", size=9.6, color=BODY))

        # Right card: 3D Projected Mobius Strip + Normal Flip 4pi Animation
        el.append(card(376, 66, 366, 392))
        el.append(txt(392, 90, "三维莫比乌斯环与法向量 4π 双圈归位", size=12.6, weight="700", color=INK))
        el.append(txt(392, 108, "注：三维参数曲面（R=1, w=0.38）仰角 33° 正交投影示意", size=9.6, color=MUTED))

        cx3, cy3, sc3 = 542.0, 232.0, 96.0
        elev_d, azim_d = 33.0, -48.0
        w_half = 0.38
        nu, nv = 72, 6

        # Camera view direction vector (pointing toward viewer)
        az_r, el_r = math.radians(azim_d), math.radians(elev_d)
        # depth = y1*cos(el) + z*sin(el), where y1 = x*sin(az) + y*cos(az)
        # Toward viewer is -depth direction:
        cam_vec = (-math.sin(az_r) * math.cos(el_r), -math.cos(az_r) * math.cos(el_r), -math.sin(el_r))

        quads = []
        for i in range(nu):
            u0 = 2.0 * math.pi * i / nu
            u1 = 2.0 * math.pi * (i + 1) / nu
            um = 0.5 * (u0 + u1)
            for j in range(nv):
                v0 = -w_half + 2.0 * w_half * j / nv
                v1 = -w_half + 2.0 * w_half * (j + 1) / nv
                vm = 0.5 * (v0 + v1)
                corners_3d = [
                    mobius_pt_and_normal(u0, v0)[0],
                    mobius_pt_and_normal(u1, v0)[0],
                    mobius_pt_and_normal(u1, v1)[0],
                    mobius_pt_and_normal(u0, v1)[0],
                ]
                proj_c = [proj3d(p[0], p[1], p[2], cx3, cy3, sc3, elev_d, azim_d) for p in corners_3d]
                avg_depth = sum(pc[2] for pc in proj_c) / 4.0
                _, nm = mobius_pt_and_normal(um, vm)
                facing = nm[0] * cam_vec[0] + nm[1] * cam_vec[1] + nm[2] * cam_vec[2]
                # Subtle shading by normal orientation so twist is crystal clear!
                if facing >= 0:
                    lum = 0.86 + 0.12 * abs(facing)
                    r_c = int(212 * lum + 24)
                    g_c = int(231 * lum + 18)
                    b_c = int(248 * lum + 6)
                else:
                    lum = 0.84 + 0.13 * abs(facing)
                    r_c = int(246 * lum + 8)
                    g_c = int(224 * lum + 14)
                    b_c = int(204 * lum + 18)
                fill_hex = f"#{min(255,r_c):02x}{min(255,g_c):02x}{min(255,b_c):02x}"
                pts_attr = " ".join(f"{pc[0]:.2f},{pc[1]:.2f}" for pc in proj_c)
                quads.append((avg_depth, pts_attr, fill_hex))

        # Painter's algorithm: farthest depth (largest positive depth) first!
        quads.sort(key=lambda item: item[0], reverse=True)
        for _, pts_attr, fill_hex in quads:
            el.append(f'<polygon points="{pts_attr}" fill="{fill_hex}" stroke="{ fill_hex }" stroke-width="0.45"/>')

        # Single continuous boundary curve: v = +w_half for u in [0, 4*pi]
        b_pts = []
        for k in range(161):
            u_b = 4.0 * math.pi * k / 160.0
            p3, _ = mobius_pt_and_normal(u_b, w_half)
            sx, sy, _ = proj3d(p3[0], p3[1], p3[2], cx3, cy3, sc3, elev_d, azim_d)
            b_pts.append((sx, sy))
        # Assert closed loop at 4*pi (NOT at 2*pi!)
        p_b0, _ = mobius_pt_and_normal(0.0, w_half)
        p_b2pi, _ = mobius_pt_and_normal(2.0 * math.pi, w_half)
        p_b4pi, _ = mobius_pt_and_normal(4.0 * math.pi, w_half)
        assert math.dist(p_b0, p_b2pi) > 0.7  # NOT closed after 1 lap!
        assert math.dist(p_b0, p_b4pi) < 1e-12  # Closes after 2 laps!
        b_d = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in b_pts)
        el.append(f'<path d="{b_d}" fill="none" stroke="{PURPLE}" stroke-width="1.8" opacity="0.88"/>')

        # Centerline curve (v = 0, u in [0, 2*pi])
        c_pts = []
        for k in range(81):
            u_c = 2.0 * math.pi * k / 80.0
            p3, _ = mobius_pt_and_normal(u_c, 0.0)
            sx, sy, _ = proj3d(p3[0], p3[1], p3[2], cx3, cy3, sc3, elev_d, azim_d)
            c_pts.append((sx, sy))
        c_d = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in c_pts)
        el.append(f'<path d="{c_d}" fill="none" stroke="{SLATE}" stroke-width="1.2" stroke-dasharray="4 3"/>')

        # Animated 4*pi normal-tip trajectory: p(u, 0) + 0.24 * N(u, 0) for u in [0, 4*pi]
        tip_pts = []
        tip_len = 0.0
        for k in range(181):
            u_t = 4.0 * math.pi * k / 180.0
            p3, n3 = mobius_pt_and_normal(u_t, 0.0)
            tx = p3[0] + 0.25 * n3[0]
            ty = p3[1] + 0.25 * n3[1]
            tz = p3[2] + 0.25 * n3[2]
            sx, sy, _ = proj3d(tx, ty, tz, cx3, cy3, sc3, elev_d, azim_d)
            if tip_pts:
                tip_len += math.hypot(sx - tip_pts[-1][0], sy - tip_pts[-1][1])
            tip_pts.append((sx, sy))
        tip_d = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in tip_pts)
        # Static faint track + animated one-shot draw path
        el.append(f'<path d="{tip_d}" fill="none" stroke="{GREEN}" stroke-width="1.3" stroke-dasharray="3 3" opacity="0.45"/>')
        el.append(f'<path class="mobius-4pi-track" d="{tip_d}" fill="none" stroke="{GREEN}" stroke-width="2.4" stroke-linecap="round"/>')

        # Key normal vectors along the loop: u = 0 (+n up), u = pi (tilted), u = 2*pi (-n down at SAME point!)
        u_station = -0.32  # front-right clearly visible station!
        stations = [
            (u_station, BLUE, "arr-blue", "① 起点 u=0 (+n 朝上)", (8, -10)),
            (u_station + math.pi, GREEN, "arr-green", "② 半圈 u=π (侧倾)", (-6, -14)),
            (u_station + 2.0 * math.pi, ORANGE, "arr-orange", "③ 满1圈 u=2π (−n 倒立！)", (8, 15)),
        ]
        for u_s, col_s, mk_s, lbl_s, (dx_l, dy_l) in stations:
            p3, n3 = mobius_pt_and_normal(u_s, 0.0)
            sx0, sy0, _ = proj3d(p3[0], p3[1], p3[2], cx3, cy3, sc3, elev_d, azim_d)
            sx1, sy1, _ = proj3d(p3[0] + 0.27 * n3[0], p3[1] + 0.27 * n3[1], p3[2] + 0.27 * n3[2], cx3, cy3, sc3, elev_d, azim_d)
            el.append(f'<circle cx="{sx0:.2f}" cy="{sy0:.2f}" r="3.2" fill="{col_s}" stroke="#fff" stroke-width="1"/>')
            el.append(f'<line x1="{sx0:.2f}" y1="{sy0:.2f}" x2="{sx1:.2f}" y2="{sy1:.2f}" stroke="{col_s}" stroke-width="2.5" marker-end="url(#{mk_s})"/>')
            anc = "end" if u_s > 2.0 and u_s < 4.5 else "start"
            lx = sx1 + dx_l
            ly = sy1 + dy_l
            el.append(txt(lx, ly, lbl_s, size=9.6, color=col_s, anchor=anc, weight="700", cls="halo"))

        # Bottom note box inside right card
        el.append(card(390, 344, 338, 100, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(402, 364, "• 蚂蚁沿虚线中轴爬 1 圈（2π）：不用翻越紫色边界，直接抵达出发点", size=9.6, color=BODY))
        el.append(txt(402, 383, "  正背面的③号橙色位置（法向量 n 翻转成 −n，头脚彻底倒立）！", size=9.6, color=ORANGE, weight="600"))
        el.append(txt(402, 402, "• 必须继续爬满第 2 圈（绿线全长 4π = 720° 双重覆盖），头顶箭头才", size=9.6, color=BODY))
        el.append(txt(402, 421, "  重新指回正上方①；紫色唯一外边界同样要绕 4π 才闭合。", size=9.6, color=PURPLE, weight="600"))
        el.append(txt(402, 438, "（动画单次播放 6s 绘出 4π 双圈法向轨迹；开启减少动态效果时直接显示终态）", size=8.9, color=MUTED))

        extra_css = f"""
  .mobius-4pi-track {{
    stroke-dasharray: {tip_len:.1f};
    stroke-dashoffset: {tip_len:.1f};
    animation: mobiusDraw4pi 6s cubic-bezier(0.35, 0.05, 0.25, 1) 0.25s 1 forwards;
  }}
  @media (prefers-reduced-motion: reduce) {{
    .mobius-4pi-track {{
      animation: none;
      stroke-dashoffset: 0;
    }}
  }}
  @keyframes mobiusDraw4pi {{
    from {{ stroke-dashoffset: {tip_len:.1f}; }}
    to   {{ stroke-dashoffset: 0; }}
  }}"""

        svg = figure(
            474,
            "莫比乌斯环基本矩形粘合法则与三维法向量绕行 4π 双圈归位图解",
            "左图对比普通圆柱环同向粘合产生2面2边与莫比乌斯环180度反向粘合产生唯一长2L边、唯一面及顺时针表盘镜像翻转；右图为三维参数曲面正交投影与法向量绕行2π倒立、4π归位的单次动画。",
            el,
            extra_css=extra_css,
        )
        write_svg(TOPIC, "gluing-and-normal-flip-anim.svg", svg)

    # ------------------------------------------------------------------
    # Figure 2: Scissors Cut Laws (1/2 Centerline, 1/3 Offset, General k)
    # ------------------------------------------------------------------
    def build_fig2_scissors_cuts():
        el = []
        el += header(
            "莫比乌斯环剪纸铁律：为什么中线一刀剪不断，偏三分之一却剪出大小套环？",
            "用“展开带粘合追踪法”严格推导每一刀的拓扑结局，不再靠死记硬背魔术口诀",
        )

        # Column 1: 1/2 centerline cut
        el.append(card(18, 66, 232, 404))
        el.append(badge(30, 78, "① 沿 1/2 正中线剪开", fill=BLUE_SOFT, fg=BLUE, w=156, h=22, size=10.8))
        el.append(txt(30, 116, "刀口只走 1 圈（长 L）即首尾相接：", size=9.8, color=MUTED))

        # Unrolled diagram Col 1
        ux, uy, uw, uh = 34, 128, 198, 68
        el.append(f'<rect x="{ux}" y="{uy}" width="{uw}" height="{uh / 2}" fill="{BLUE_SOFT}" stroke="none"/>')
        el.append(f'<rect x="{ux}" y="{uy + uh / 2}" width="{uw}" height="{uh / 2}" fill="#dbeafe" stroke="none"/>')
        el.append(f'<line x1="{ux}" y1="{uy}" x2="{ux + uw}" y2="{uy}" stroke="{PURPLE}" stroke-width="2.2"/>')
        el.append(f'<line x1="{ux}" y1="{uy + uh}" x2="{ux + uw}" y2="{uy + uh}" stroke="{PURPLE}" stroke-width="2.2"/>')
        # Scissors red dashed cut at y = uh/2
        el.append(f'<line x1="{ux}" y1="{uy + uh / 2}" x2="{ux + uw}" y2="{uy + uh / 2}" stroke="#dc2626" stroke-width="2.0" stroke-dasharray="4 3"/>')
        # Twisted vertical ends
        el.append(f'<line x1="{ux}" y1="{uy + uh}" x2="{ux}" y2="{uy + 3}" stroke="{ORANGE}" stroke-width="2.0" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{ux + uw}" y1="{uy}" x2="{ux + uw}" y2="{uy + uh - 3}" stroke="{ORANGE}" stroke-width="2.0" marker-end="url(#arr-orange)"/>')
        el.append(txt(ux + uw / 2, uy + 19, "上半带 α（长 L）", size=9.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(ux + uw / 2, uy + 53, "下半带 β（右端拧过来接 α！）", size=9.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(ux + 4, uy + uh / 2 - 4, "✂ 红虚线剪 1 圈闭合", size=8.9, color="#dc2626", weight="700", cls="halo"))

        # 3D double-loop single band diagram (center (134, 286))
        cx1, cy1 = 134.0, 286.0
        loop_pts = []
        for k in range(201):
            t = 4.0 * math.pi * k / 200.0
            rad = 1.0 + 0.24 * math.cos(0.5 * t)
            x3 = rad * math.cos(t)
            y3 = rad * math.sin(t)
            z3 = 0.28 * math.sin(0.5 * t)
            sx, sy, _ = proj3d(x3, y3, z3, cx1, cy1, 58.0, 38.0, -42.0)
            loop_pts.append((sx, sy))
        d_single = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in loop_pts)
        el.append(f'<path d="{d_single}" fill="none" stroke="#fff" stroke-width="10.5" stroke-linecap="round"/>')
        el.append(f'<path d="{d_single}" fill="none" stroke="{BLUE}" stroke-width="6.5" stroke-linecap="round" opacity="0.88"/>')
        el.append(f'<path d="{d_single}" fill="none" stroke="#eff6ff" stroke-width="2.2" stroke-linecap="round"/>')
        el.append(txt(134, 356, "α 与 β 首尾串成唯一 1 个大双侧环", size=9.5, color=BLUE, anchor="middle", weight="700"))

        el.append(card(30, 368, 208, 90, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(40, 388, "• 结果：1 个双面双边大纸环！", size=9.8, color=BLUE, weight="700"))
        el.append(txt(40, 407, "• 周长翻倍为 2L，宽度减半为 w；", size=9.5, color=BODY))
        el.append(txt(40, 426, "• 含 4 个半扭转（720°）：2 个来自原", size=9.5, color=BODY))
        el.append(txt(40, 444, "  半圈走两遍 + 2 个来自双圈盘绕。", size=9.5, color=ORANGE, weight="600"))

        # Column 2: 1/3 width cut
        el.append(card(264, 66, 232, 404))
        el.append(badge(276, 78, "② 沿距边 1/3 处剪开", fill=ORANGE_SOFT, fg=ORANGE, w=162, h=22, size=10.8))
        el.append(txt(276, 116, "刀口自动绕 2 圈（长 2L）才回到起点：", size=9.8, color=MUTED))

        ux2, uy2, uw2, uh2 = 280, 128, 198, 68
        h3 = uh2 / 3.0
        el.append(f'<rect x="{ux2}" y="{uy2:.2f}" width="{uw2}" height="{h3:.2f}" fill="{ORANGE_SOFT}" stroke="none"/>')
        el.append(f'<rect x="{ux2}" y="{uy2 + h3:.2f}" width="{uw2}" height="{h3:.2f}" fill="{PURPLE_SOFT}" stroke="none"/>')
        el.append(f'<rect x="{ux2}" y="{uy2 + 2 * h3:.2f}" width="{uw2}" height="{h3:.2f}" fill="{ORANGE_SOFT}" stroke="none"/>')
        el.append(f'<line x1="{ux2}" y1="{uy2}" x2="{ux2 + uw2}" y2="{uy2}" stroke="{ORANGE}" stroke-width="2.0"/>')
        el.append(f'<line x1="{ux2}" y1="{uy2 + uh2}" x2="{ux2 + uw2}" y2="{uy2 + uh2}" stroke="{ORANGE}" stroke-width="2.0"/>')
        el.append(f'<line x1="{ux2}" y1="{uy2 + h3:.2f}" x2="{ux2 + uw2}" y2="{uy2 + h3:.2f}" stroke="#dc2626" stroke-width="1.9" stroke-dasharray="4 3"/>')
        el.append(f'<line x1="{ux2}" y1="{uy2 + 2 * h3:.2f}" x2="{ux2 + uw2}" y2="{uy2 + 2 * h3:.2f}" stroke="#dc2626" stroke-width="1.9" stroke-dasharray="4 3"/>')
        el.append(f'<line x1="{ux2}" y1="{uy2 + uh2}" x2="{ux2}" y2="{uy2 + 3}" stroke="{ORANGE}" stroke-width="2.0" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{ux2 + uw2}" y1="{uy2}" x2="{ux2 + uw2}" y2="{uy2 + uh2 - 3}" stroke="{ORANGE}" stroke-width="2.0" marker-end="url(#arr-orange)"/>')
        el.append(txt(ux2 + uw2 / 2, uy2 + 15, "上外 1/3 带（接下外 1/3）", size=9.0, color=ORANGE, anchor="middle", weight="600"))
        el.append(txt(ux2 + uw2 / 2, uy2 + 38, "正中 1/3 带（自拧成小莫环）", size=9.0, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(ux2 + uw2 / 2, uy2 + 61, "下外 1/3 带（合成长 2L 环）", size=9.0, color=ORANGE, anchor="middle", weight="600"))

        # 3D Hopf-linked pair (purple thin Mobius ring C1 + orange 2L ring C2) with exact linking number = 1!
        c1_3d = []
        c2_3d = []
        n_lk = 120
        for k in range(n_lk):
            t = 2.0 * math.pi * k / n_lk
            # Ring 1 (purple L-ring in XY-tilted plane centered at (-0.34, 0, 0))
            c1_3d.append((-0.34 + 0.72 * math.cos(t), 0.72 * math.sin(t), 0.14 * math.sin(t)))
            # Ring 2 (orange 2L-ring passing cleanly through Ring 1!)
            c2_3d.append((0.34 + 0.86 * math.cos(t), 0.25 * math.sin(t), 0.76 * math.sin(t)))

        # Verify exact Gauss linking number |Lk(C1, C2)| == 1!
        lk_sum = 0.0
        for i in range(n_lk):
            r1 = c1_3d[i]
            r1n = c1_3d[(i + 1) % n_lk]
            dr1 = (r1n[0] - r1[0], r1n[1] - r1[1], r1n[2] - r1[2])
            rm1 = (0.5 * (r1[0] + r1n[0]), 0.5 * (r1[1] + r1n[1]), 0.5 * (r1[2] + r1n[2]))
            for j in range(n_lk):
                r2 = c2_3d[j]
                r2n = c2_3d[(j + 1) % n_lk]
                dr2 = (r2n[0] - r2[0], r2n[1] - r2[1], r2n[2] - r2[2])
                rm2 = (0.5 * (r2[0] + r2n[0]), 0.5 * (r2[1] + r2n[1]), 0.5 * (r2[2] + r2n[2]))
                diff = (rm1[0] - rm2[0], rm1[1] - rm2[1], rm1[2] - rm2[2])
                dist3 = (diff[0] ** 2 + diff[1] ** 2 + diff[2] ** 2) ** 1.5
                cr = (
                    dr1[1] * dr2[2] - dr1[2] * dr2[1],
                    dr1[2] * dr2[0] - dr1[0] * dr2[2],
                    dr1[0] * dr2[1] - dr1[1] * dr2[0],
                )
                lk_sum += (diff[0] * cr[0] + diff[1] * cr[1] + diff[2] * cr[2]) / dist3
        lk_val = abs(lk_sum / (4.0 * math.pi))
        assert abs(lk_val - 1.0) < 0.03

        # Render linked rings cleanly: full closed paths first, then front-crossing bridges so over/under is crystal clear!
        cx2, cy2 = 380.0, 286.0
        p1_2d = [proj3d(*pt, cx2, cy2, 48.0, 26.0, -32.0) for pt in c1_3d]
        p2_2d = [proj3d(*pt, cx2, cy2, 48.0, 26.0, -32.0) for pt in c2_3d]
        d_c1 = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in p1_2d) + " Z"
        d_c2 = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in p2_2d) + " Z"

        # Base paths
        el.append(f'<path d="{d_c1}" fill="none" stroke="{PURPLE}" stroke-width="5.2" stroke-linejoin="round"/>')
        el.append(f'<path d="{d_c2}" fill="none" stroke="{ORANGE}" stroke-width="5.2" stroke-linejoin="round"/>')

        # Over-crossing bridges: find where C1 is in front of C2 (smaller depth = closer to camera!)
        # At t around pi..2pi on C1 vs C2: let's draw the front half of C1 (depth < 0) or exact crossing arcs!
        # Let's check exact 2D segment intersections between p1_2d and p2_2d and overpaint the closer arc!
        def seg_intersect_2d(a1, a2, b1, b2):
            dx1, dy1 = a2[0] - a1[0], a2[1] - a1[1]
            dx2, dy2 = b2[0] - b1[0], b2[1] - b1[1]
            denom = dx1 * dy2 - dy1 * dx2
            if abs(denom) < 1e-9:
                return None
            ua = ((b1[0] - a1[0]) * dy2 - (b1[1] - a1[1]) * dx2) / denom
            ub = ((b1[0] - a1[0]) * dy1 - (b1[1] - a1[1]) * dx1) / denom
            if 0.0 <= ua <= 1.0 and 0.0 <= ub <= 1.0:
                da = a1[2] + ua * (a2[2] - a1[2])
                db = b1[2] + ub * (b2[2] - b1[2])
                return ua, ub, da, db
            return None

        crossings_found = 0
        for i in range(n_lk):
            for j in range(n_lk):
                hit = seg_intersect_2d(p1_2d[i], p1_2d[(i + 1) % n_lk], p2_2d[j], p2_2d[(j + 1) % n_lk])
                if hit is not None:
                    crossings_found += 1
                    _, _, d1_h, d2_h = hit
                    # Smaller depth is closer to camera!
                    if d1_h < d2_h:
                        arc_pts = [p1_2d[(i + off) % n_lk] for off in range(-5, 7)]
                        over_col = PURPLE
                    else:
                        arc_pts = [p2_2d[(j + off) % n_lk] for off in range(-5, 7)]
                        over_col = ORANGE
                    d_arc = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in arc_pts)
                    el.append(f'<path d="{d_arc}" fill="none" stroke="#ffffff" stroke-width="9.5" stroke-linecap="butt" stroke-linejoin="round"/>')
                    el.append(f'<path d="{d_arc}" fill="none" stroke="{over_col}" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>')
        assert crossings_found == 2  # Classic Hopf link projection has 2 exact crossings (1 over, 1 under)!

        el.append(txt(332, 234, "窄莫比乌斯环 (L)", size=9.2, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(432, 344, "双倍长双侧环 (2L)", size=9.2, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(380, 360, "拓扑环绕数 |Lk| = 1，死死相扣", size=9.4, color=INK, anchor="middle", weight="700"))

        el.append(card(276, 368, 208, 90, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(286, 388, "• 结果：一大一小 2 个相扣纸环！", size=9.8, color=ORANGE, weight="700"))
        el.append(txt(286, 407, "• 紫环：正中 1/3 留作长 L 窄莫环；", size=9.5, color=PURPLE, weight="600"))
        el.append(txt(286, 426, "• 橙环：上下两侧拼成长 2L 双侧环；", size=9.5, color=BODY))
        el.append(txt(286, 444, "• 任意距边 1/n 剪同理得 1 小 + 1 大！", size=9.5, color=BODY))

        # Column 3: General k half-twists (Listing's Paradromic Rings)
        el.append(card(510, 66, 232, 404))
        el.append(badge(522, 78, "③ 拧 k 个半圈沿中线剪", fill=GREEN_SOFT, fg=GREEN, w=170, h=22, size=10.8))
        el.append(txt(522, 116, "李斯廷（1858）并走环奇偶通则：", size=9.8, color=MUTED))

        # Odd k box + Trefoil knot illustration for k = 3!
        el.append(card(522, 128, 208, 174, rx=8, fill="#f5f3ff", stroke="#ddd6fe"))
        el.append(txt(532, 148, "奇数 k = 2m+1 个半圈（单侧族）", size=10.2, color=PURPLE, weight="700"))
        el.append(txt(532, 167, "→ 剪出 1 个长 2L、拧 2k+2 半圈环", size=9.5, color=BODY, weight="600"))
        el.append(txt(532, 185, "• k=1：拧 4 个半圈的无结大环；", size=9.3, color=BODY))
        el.append(txt(532, 203, "• k=3（拧 540°）：剪成 1 个拧 8 半", size=9.3, color=BODY))
        el.append(txt(532, 220, "  圈且自身打死结的“三叶结”！", size=9.3, color=PURPLE, weight="700"))

        # Exact 3D Trefoil knot projection with clean over-crossing bridges!
        kx, ky = 618.0, 263.0
        n_tr = 180
        tr_pts = []
        for i in range(n_tr):
            t = 2.0 * math.pi * i / n_tr
            xt = math.sin(t) + 2.0 * math.sin(2.0 * t)
            yt = math.cos(t) - 2.0 * math.cos(2.0 * t)
            zt = -math.sin(3.0 * t)
            tr_pts.append((kx + 11.2 * xt, ky - 9.2 * yt, zt))
        d_tr_full = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in tr_pts) + " Z"
        el.append(f'<path d="{d_tr_full}" fill="none" stroke="{PURPLE}" stroke-width="3.8" stroke-linejoin="round"/>')

        # Find the 3 exact 2D self-crossings of the trefoil knot and paint the zt > 0 (front) over-bridges!
        tr_crossings = 0
        for i in range(n_tr):
            for j in range(i + 8, n_tr):
                if i == 0 and j >= n_tr - 8:
                    continue
                hit = seg_intersect_2d(tr_pts[i], tr_pts[(i + 1) % n_tr], tr_pts[j], tr_pts[(j + 1) % n_tr])
                if hit is not None:
                    tr_crossings += 1
                    _, _, z_i, z_j = hit
                    win_idx = i if z_i > z_j else j
                    b_arc = [tr_pts[(win_idx + off) % n_tr] for off in range(-5, 7)]
                    d_barc = "M " + " L ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in b_arc)
                    el.append(f'<path d="{d_barc}" fill="none" stroke="#f5f3ff" stroke-width="7.8" stroke-linecap="butt" stroke-linejoin="round"/>')
                    el.append(f'<path d="{d_barc}" fill="none" stroke="{PURPLE}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>')
        assert tr_crossings == 3  # Exact trefoil knot has 3 crossings!
        el.append(txt(684, 292, "k=3 三叶结", size=9.0, color=PURPLE, weight="700"))

        # Even k box
        el.append(card(522, 312, 208, 146, rx=8, fill=GREEN_SOFT, stroke="#bbf7d0"))
        el.append(txt(532, 332, "偶数 k = 2m 个半圈（双侧圆柱族）", size=10.2, color=GREEN, weight="700"))
        el.append(txt(532, 352, "→ 剪出 2 个原长 L、各拧 k 半圈环", size=9.5, color=BODY, weight="600"))
        el.append(txt(532, 372, "• 两环互相套绕圈数 Lk = m：", size=9.4, color=GREEN, weight="700"))
        el.append(txt(532, 392, "  - k=0（不拧）：2 个分离圆环 (m=0)", size=9.3, color=BODY))
        el.append(txt(532, 411, "  - k=2（拧 360°）：相扣 1 圈 (m=1)", size=9.3, color=BODY))
        el.append(txt(532, 430, "  - k=4（拧 720°）：套绕 2 圈 (m=2)", size=9.3, color=BODY))
        el.append(txt(532, 448, "靠剪刀结果可反推分子/DNA 扭转数！", size=9.1, color=GREEN, weight="600"))

        svg = figure(
            486,
            "莫比乌斯环剪纸拓扑规律：二分之一中线剪、三分之一偏心剪与一般 k 个半扭转奇偶通则",
            "左列用展开带证明沿中线剪开得到1个长2L含4个半扭转的双侧环；中列证明沿距边1/3剪开得到环绕数为1的1个窄莫比乌斯环与1个长2L双侧环；右列总结拧k个半圈沿中线剪的奇偶通则与k=3三叶结。",
            el,
        )
        write_svg(TOPIC, "scissors-cut-topology.svg", svg)

    # ------------------------------------------------------------------
    # Figure 3: Gluing Two Mobius Strips -> Klein Bottle & 6-Color Tietze Map
    # ------------------------------------------------------------------
    def build_fig3_klein_and_tietze():
        el = []
        el += header(
            "莫比乌斯环的高阶拓扑：缝出无内外的克莱因瓶，打破平面四色定理",
            "左：两条镜像莫比乌斯环沿唯一圆边界缝合成克莱因瓶　|　右：莫比乌斯环上的蒂策六国两两接壤地图",
        )

        # Left card: Two Mobius strips -> Klein Bottle
        el.append(card(18, 66, 348, 392))
        el.append(txt(34, 90, "两条莫比乌斯环面对面拉链缝合 = 克莱因瓶", size=12.4, weight="700", color=INK))

        # Equation pills at top
        el.append(card(32, 102, 114, 46, rx=8, fill=BLUE_SOFT, stroke=BLUE_LINE))
        el.append(txt(89, 121, "左旋莫比乌斯环", size=9.8, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(89, 139, "唯一圆边界 ∂M₁ ≅ S¹", size=8.9, color=MUTED, anchor="middle"))

        el.append(txt(157, 130, "+", size=15, color=INK, anchor="middle", weight="700"))

        el.append(card(168, 102, 114, 46, rx=8, fill=ORANGE_SOFT, stroke="#fdba74"))
        el.append(txt(225, 121, "右旋莫比乌斯环", size=9.8, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(225, 139, "唯一圆边界 ∂M₂ ≅ S¹", size=8.9, color=MUTED, anchor="middle"))

        el.append(txt(296, 121, "缝合", size=9.5, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(296, 137, "══▶", size=11.5, color=PURPLE, anchor="middle", weight="700"))
        el.append(badge(312, 108, "χ=0", fill=PURPLE_SOFT, fg=PURPLE, w=40, h=32, size=10.5))

        # Classical Klein bottle longitudinal cross-section (single unmistakable closed curve with 1 wall self-crossing!)
        el.append(card(32, 158, 320, 206, rx=8, fill="#f8fafc", stroke=BORDER))
        el.append(txt(44, 176, "三维浸入纵截面示意（四维 ℝ⁴ 抬高第四坐标 w 即无自交）", size=9.2, color=MUTED))

        # Left wall + bottom left U-rim + inner left tube rising up, arching over swan handle, piercing right wall, into inner right tube + bottom right U-rim + right outer wall!
        # Let's draw a crystal-clear textbook Klein bottle cross-section with soft shaded interior wall thickness:
        # 1) Main bottle bulb & bottom folded rim leading into central funnel:
        kb_left_wall = (
            "M 152,226 "
            "C 120,248 102,282 108,314 "
            "C 112,334 128,340 140,334 "
            "C 150,328 152,312 150,288 "
            "C 148,256 148,224 164,202 "
            "C 180,180 214,180 226,198 "
            "C 236,214 224,234 202,246 "
            "C 182,258 176,276 176,298 "
            "C 176,318 180,330 190,334 "
            "C 202,340 218,334 222,312 "
            "C 228,280 210,246 182,226 "
            "C 168,216 164,198 180,192 "
            "C 196,186 214,194 214,206 "
            "C 214,218 198,226 178,236 "
            "C 160,246 158,236 152,226 Z"
        )
        # Even cleaner: two crisp parallel wall contours forming the Klein bottle glass wall!
        # Wall strip A (outer left -> bottom left rim -> inner left funnel -> over top handle -> pierces right shoulder -> inner right throat):
        wall_blue = (
            "M 142,334 "
            "C 114,334 100,312 104,280 "
            "C 108,248 130,228 148,210 "
            "C 166,192 178,182 200,182 "
            "C 224,182 238,198 234,216 "
            "C 230,234 210,244 192,256 "
            "C 178,266 174,284 174,310 "
            "C 174,328 182,334 194,334"
        )
        wall_orange = (
            "M 194,334 "
            "C 218,334 230,312 226,282 "
            "C 222,256 204,238 184,222 "
            "C 166,208 164,198 182,196 "
            "C 202,194 216,202 214,212 "
            "C 212,222 194,232 174,244 "
            "C 156,256 152,276 152,308 "
            "C 152,328 148,334 142,334"
        )
        el.append(f'<path d="{wall_blue}" fill="none" stroke="{BLUE}" stroke-width="3.2" stroke-linecap="round"/>')
        el.append(f'<path d="{wall_orange}" fill="none" stroke="{ORANGE}" stroke-width="3.2" stroke-linecap="round"/>')

        # Self-intersection circle highlight around (198, 238) where swan neck passes through right shoulder wall in R^3!
        el.append(f'<circle cx="198" cy="238" r="12" fill="{PURPLE_SOFT}" fill-opacity="0.55" stroke="{PURPLE}" stroke-width="1.6" stroke-dasharray="3 2"/>')
        el.append(txt(42, 195, "三维被迫自交处", size=9.1, color=PURPLE, weight="700"))
        el.append(txt(42, 209, "（ℝ⁴ 令 w≠0 即错开）", size=8.7, color=PURPLE))
        el.append(f'<line x1="132" y1="207" x2="186" y2="233" stroke="{PURPLE}" stroke-width="1.2" stroke-dasharray="3 2"/>')

        # Continuous ant path: bottom opening -> inside central tube -> over swan handle -> onto outer left belly!
        ant_kb = (
            "M 163,332 "
            "C 163,294 163,262 184,244 "
            "C 206,226 226,218 224,204 "
            "C 222,190 196,188 176,198 "
            "C 146,214 116,252 114,296"
        )
        el.append(f'<path d="{ant_kb}" fill="none" stroke="{GREEN}" stroke-width="2.1" stroke-dasharray="4 2.5" marker-end="url(#arr-green)"/>')
        el.append(f'<circle cx="163" cy="332" r="3.5" fill="{GREEN}"/>')
        el.append(txt(244, 268, "绿虚线：从底部喉管", size=9.2, color=GREEN, weight="700"))
        el.append(txt(244, 284, "顺天鹅颈钻出，不跨", size=9.2, color=GREEN, weight="700"))
        el.append(txt(244, 300, "任何边缘直接爬到瓶", size=9.2, color=GREEN, weight="700"))
        el.append(txt(244, 316, "肚子外表面——无内", size=9.2, color=GREEN, weight="700"))
        el.append(txt(244, 332, "无外、无瓶口边界！", size=9.2, color=GREEN, weight="700"))
        el.append(txt(192, 355, "蓝半壁 + 橙半壁 = 两条镜像莫比乌斯环完美闭合成瓶", size=9.2, color=BODY, anchor="middle", weight="600"))

        # Footer comparison box
        el.append(card(32, 372, 320, 74, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(44, 392, "• 克莱因瓶（1882）：无边界、不可定向、欧拉示性数 χ = 0；", size=9.5, color=BODY))
        el.append(txt(44, 411, "• 若改拿 1 条莫比乌斯环 + 1 张普通圆盘 D² 沿唯一圆边界缝合：", size=9.5, color=BODY))
        el.append(txt(44, 430, "  就得到射影几何舞台——实射影平面 ℝP²（无边界，χ = 1）！", size=9.5, color=BLUE, weight="600"))

        # Right card: Exact Verified 6-Color Tietze Map on Mobius Strip!
        el.append(card(380, 66, 362, 392))
        el.append(txt(396, 90, "平面四色定理失效！莫比乌斯环需 6 种颜色", size=12.4, weight="700", color=INK))
        el.append(txt(396, 108, "左右两端拧 180° 粘合 (0, y) ~ (L, H−y)：6 国两两共享边界！", size=9.5, color=MUTED))

        # Exact verified 4x5 rectilinear Mobius map:
        #   Row 0: [2, 2, 2, 2, 5]
        #   Row 1: [4, 4, 3, 1, 5]
        #   Row 2: [5, 5, 3, 1, 4]
        #   Row 3: [5, 5, 6, 6, 6]
        grid = [
            [2, 2, 2, 2, 5],
            [4, 4, 3, 1, 5],
            [5, 5, 3, 1, 4],
            [5, 5, 6, 6, 6],
        ]
        H_g, W_g = 4, 5
        # Assert all 15 pairs of {1..6} share at least 1 grid edge on the Mobius strip!
        adj_pairs = set()
        for r in range(H_g):
            for c in range(W_g):
                a = grid[r][c]
                b_right = grid[r][c + 1] if c + 1 < W_g else grid[H_g - 1 - r][0]
                if a != b_right:
                    adj_pairs.add((min(a, b_right), max(a, b_right)))
                if r + 1 < H_g:
                    b_down = grid[r + 1][c]
                    if a != b_down:
                        adj_pairs.add((min(a, b_down), max(a, b_down)))
        assert len(adj_pairs) == 15  # Every pair among 6 countries shares a border!

        reg_colors = {
            1: ("#dbeafe", "#1d4ed8"),
            2: ("#dcfce7", "#15803d"),
            3: ("#fef3c7", "#b45309"),
            4: ("#fce7f3", "#be185d"),
            5: ("#ede9fe", "#6d28d9"),
            6: ("#ffedd5", "#c2410c"),
        }

        gx0, gy0 = 418.0, 128.0
        cw, ch = 56.0, 42.0
        # Fill cells
        for r in range(H_g):
            for c in range(W_g):
                fill_c, _ = reg_colors[grid[r][c]]
                el.append(f'<rect x="{gx0 + c * cw:.1f}" y="{gy0 + r * ch:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="{fill_c}" stroke="none"/>')

        # Draw interior region borders (only where adjacent cells have different region IDs!)
        for r in range(H_g):
            for c in range(W_g):
                if c + 1 < W_g and grid[r][c] != grid[r][c + 1]:
                    x_b = gx0 + (c + 1) * cw
                    el.append(f'<line x1="{x_b:.1f}" y1="{gy0 + r * ch:.1f}" x2="{x_b:.1f}" y2="{gy0 + (r + 1) * ch:.1f}" stroke="{INK}" stroke-width="2.0"/>')
                if r + 1 < H_g and grid[r][c] != grid[r + 1][c]:
                    y_b = gy0 + (r + 1) * ch
                    el.append(f'<line x1="{gx0 + c * cw:.1f}" y1="{y_b:.1f}" x2="{gx0 + (c + 1) * cw:.1f}" y2="{y_b:.1f}" stroke="{INK}" stroke-width="2.0"/>')

        # Top & bottom free boundary edges
        el.append(f'<line x1="{gx0}" y1="{gy0}" x2="{gx0 + W_g * cw}" y2="{gy0}" stroke="{INK}" stroke-width="2.2"/>')
        el.append(f'<line x1="{gx0}" y1="{gy0 + H_g * ch}" x2="{gx0 + W_g * cw}" y2="{gy0 + H_g * ch}" stroke="{INK}" stroke-width="2.2"/>')
        # Left & right Mobius twisted glue edges (dashed orange with opposite arrows!)
        el.append(f'<line x1="{gx0}" y1="{gy0 + H_g * ch}" x2="{gx0}" y2="{gy0 + 4}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{gx0 + W_g * cw}" y1="{gy0}" x2="{gx0 + W_g * cw}" y2="{gy0 + H_g * ch - 4}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')

        # Seam row matching ticks (α, β, γ, δ flipped top-to-bottom!)
        seam_tags = ["a", "b", "c", "d"]
        for r in range(H_g):
            el.append(txt(gx0 - 9, gy0 + (r + 0.58) * ch, seam_tags[r], size=9.8, color=ORANGE, anchor="end", weight="700", cls="mono"))
            el.append(txt(gx0 + W_g * cw + 9, gy0 + (H_g - 1 - r + 0.58) * ch, seam_tags[r], size=9.8, color=ORANGE, weight="700", cls="mono"))

        # Region labels placed cleanly at region centers
        reg_labels = [
            (1, gx0 + 3.5 * cw, gy0 + 2.0 * ch, "① 国"),
            (2, gx0 + 2.0 * cw, gy0 + 0.52 * ch, "② 国"),
            (3, gx0 + 2.5 * cw, gy0 + 2.0 * ch, "③ 国"),
            (4, gx0 + 1.0 * cw, gy0 + 1.52 * ch, "④ 国"),
            (4, gx0 + 4.5 * cw, gy0 + 2.52 * ch, "④(跨缝)"),
            (5, gx0 + 1.0 * cw, gy0 + 3.0 * ch, "⑤ 国"),
            (5, gx0 + 4.5 * cw, gy0 + 1.0 * ch, "⑤(跨缝)"),
            (6, gx0 + 3.5 * cw, gy0 + 3.52 * ch, "⑥ 国"),
        ]
        for rid, lx, ly, ltxt in reg_labels:
            _, fg_c = reg_colors[rid]
            sz = 9.4 if "跨缝" in ltxt else 11.2
            el.append(txt(lx, ly + 3.5, ltxt, size=sz, color=fg_c, anchor="middle", weight="700", cls="halo"))

        # Verification walkthrough box
        el.append(card(394, 310, 334, 136, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(406, 330, "手指逐国验算（共 C(6,2) = 15 条公共国界，无一遗漏！）：", size=9.8, color=INK, weight="700"))
        el.append(txt(406, 350, "• ①国与③国居中：上下左右直接挨遍其余全部 5 国；", size=9.5, color=BODY))
        el.append(txt(406, 369, "• ②国上横条挨④③①⑤，左端 a 格拧 180° 跨缝直通右下角⑥国！", size=9.5, color=ORANGE, weight="600"))
        el.append(txt(406, 388, "• ④国由左 b 格与右 b 格跨缝连成一片；⑤国由左 c,d 接右 c,d；", size=9.5, color=BODY))
        el.append(txt(406, 408, "• 结论：6 国两两接壤（完全图 K₆ 对偶），最少必须用 6 种颜色！", size=9.5, color=PURPLE, weight="700"))
        el.append(txt(406, 427, "  同理，“三座房子通水电气（K₃,₃）”在平面必交叉，在莫环零交叉可解。", size=9.3, color=BLUE, weight="600"))

        svg = figure(
            474,
            "克莱因瓶双莫比乌斯环缝合原理与莫比乌斯环六国两两接壤六色地图",
            "左图展示左旋与右旋莫比乌斯环沿唯一圆边界S1缝合成无边界无内外的克莱因瓶，并标注三维浸入自交处与四维无自交解释；右图用严格可验算的4x5矩形翻转粘合网格构造6个两两相邻区域，证明莫比乌斯环色数为6。",
            el,
        )
        write_svg(TOPIC, "klein-bottle-and-map-coloring.svg", svg)

    # ------------------------------------------------------------------
    # Figure 4: Schwartz 2023 Optimal Paper Mobius Band (L/w > sqrt(3))
    # ------------------------------------------------------------------
    def build_fig4_schwartz_sqrt3():
        el = []
        el += header(
            "悬置 46 年的几何难题告破：多短的纸条折不出莫比乌斯环？",
            "施瓦茨（Richard Schwartz, 2023/2024《数学年刊》）严格证明：光滑无自交纸带必满足 L / w > √3 ≈ 1.7321",
        )

        # Left card: Exact sqrt(3) x 1 strip -> 3 equilateral triangles flat limit!
        el.append(card(18, 66, 378, 384))
        el.append(txt(34, 90, "为什么极限常数偏偏是 √3？三块正三角形完美拼出极限带", size=12.2, weight="700", color=INK))

        # Top diagram inside left card: Exact [0, sqrt(3)] x [0, 1] strip!
        s3 = math.sqrt(3.0)
        sc_p = 136.0  # 1 unit of width = 136 px -> length sqrt(3)*136 = 235.56 px!
        px0, py0 = 42.0, 126.0
        pw = s3 * sc_p
        ph = 1.0 * sc_p

        # Vertices on [0, sqrt(3)] x [0, 1] (SVG y goes down: y=0 top, y=ph bottom):
        # Top: T0=(0,0), T2=(2/sqrt(3), 0), T3=(sqrt(3), 0)
        # Bottom: B0=(0,1), B1=(1/sqrt(3), 1), B3=(sqrt(3), 1)
        T0 = (px0, py0)
        T2 = (px0 + (2.0 / s3) * sc_p, py0)
        T3 = (px0 + pw, py0)
        B0 = (px0, py0 + ph)
        B1 = (px0 + (1.0 / s3) * sc_p, py0 + ph)
        B3 = (px0 + pw, py0 + ph)

        # Mathematical assertion: Triangles (T0, B1, T2) and (B1, T2, B3) are EXACT equilateral triangles of side 2/sqrt(3)!
        side_eq = (2.0 / s3) * sc_p
        for tri in [(T0, B1, T2), (B1, T2, B3)]:
            for idx in range(3):
                d_e = math.dist(tri[idx], tri[(idx + 1) % 3])
                assert abs(d_e - side_eq) < 1e-9

        # Polygons:
        # Left half-triangle (T0, B0, B1) + Right half-triangle (T2, T3, B3) glue across twisted ends into Equilateral Triangle #3!
        def poly_str(pts):
            return " ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in pts)

        el.append(f'<polygon points="{poly_str([T0, B0, B1])}" fill="{ORANGE_SOFT}" stroke="{INK}" stroke-width="1.5"/>')
        el.append(f'<polygon points="{poly_str([T0, B1, T2])}" fill="{BLUE_SOFT}" stroke="{INK}" stroke-width="1.5"/>')
        el.append(f'<polygon points="{poly_str([B1, T2, B3])}" fill="{GREEN_SOFT}" stroke="{INK}" stroke-width="1.5"/>')
        el.append(f'<polygon points="{poly_str([T2, T3, B3])}" fill="{ORANGE_SOFT}" stroke="{INK}" stroke-width="1.5"/>')

        # Highlight 60-degree crease lines
        for p_a, p_b in [(T0, B1), (B1, T2), (T2, B3)]:
            el.append(f'<line x1="{p_a[0]:.2f}" y1="{p_a[1]:.2f}" x2="{p_b[0]:.2f}" y2="{p_b[1]:.2f}" stroke="{PURPLE}" stroke-width="2.2" stroke-dasharray="5 3"/>')

        # Twisted glue arrows on left (T0<-B0) and right (T3->B3)
        el.append(f'<line x1="{B0[0]:.2f}" y1="{B0[1]:.2f}" x2="{T0[0]:.2f}" y2="{T0[1] + 4:.2f}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{T3[0]:.2f}" y1="{T3[1]:.2f}" x2="{B3[0]:.2f}" y2="{B3[1] - 4:.2f}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')

        # Labels on strip
        el.append(txt(px0 + pw / 2, py0 - 8, "精确长宽比：长 L = √3 ≈ 1.7321，宽 w = 1", size=10.2, color=INK, anchor="middle", weight="700"))
        el.append(txt(px0 - 10, py0 + ph / 2 + 4, "w=1", size=9.8, color=INK, anchor="end", weight="700", cls="mono"))
        el.append(txt(px0 + 0.96 * sc_p / s3, py0 + 0.42 * ph, "正△ ①", size=10.5, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(px0 + 1.98 * sc_p / s3, py0 + 0.66 * ph, "正△ ②", size=10.5, color=GREEN, anchor="middle", weight="700"))
        el.append(txt(px0 + 0.27 * sc_p / s3, py0 + 0.78 * ph, "半③", size=9.4, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(px0 + 2.73 * sc_p / s3, py0 + 0.28 * ph, "半③", size=9.4, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(B1[0] + 18, B1[1] - 6, "60°", size=9.2, color=PURPLE, weight="700", cls="mono"))

        # Folded equilateral triangle icon on the right side of Left Card!
        tri_cx, tri_cy = 348.0, 198.0
        r_tri = 36.0
        ft_pts = [
            (tri_cx + r_tri * math.cos(math.radians(-90 + 120 * k)), tri_cy + r_tri * math.sin(math.radians(-90 + 120 * k)))
            for k in range(3)
        ]
        el.append(txt(296, 186, "平折", size=9.0, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(296, 202, "═▶", size=11.5, color=PURPLE, anchor="middle", weight="700"))
        el.append(f'<polygon points="{poly_str(ft_pts)}" fill="{PURPLE_SOFT}" stroke="{PURPLE}" stroke-width="2.2"/>')
        el.append(txt(tri_cx, tri_cy + 8, "3层叠合", size=9.0, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(tri_cx, tri_cy + 46, "正三角形环", size=9.4, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(tri_cx, tri_cy + 61, "边长 2/√3", size=8.8, color=MUTED, anchor="middle", cls="mono"))

        # Step-by-step arithmetic proof box
        el.append(card(32, 288, 350, 148, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(44, 308, "三步读懂为什么 √3 是不可逾越的硬门槛：", size=10.0, color=INK, weight="700"))
        el.append(txt(44, 328, "1. 真实纸张不可拉伸（高斯曲率 K=0 可展曲面），表面布满直母线；", size=9.5, color=BODY))
        el.append(txt(44, 348, "2. 施瓦茨发现“T 字正交截面引理”：任何无自交光滑纸莫比乌斯环必", size=9.5, color=BODY))
        el.append(txt(44, 367, "   含一对互相垂直的直母线组成 T 形骨架，将展开面积卡死下限；", size=9.5, color=BLUE, weight="600"))
        el.append(txt(44, 387, "3. 当高 w=1 时，60° 折痕水平跨度恰为 cot 60° = 1/√3；三段正△拼", size=9.5, color=BODY))
        el.append(txt(44, 406, "   合（左右两块橙色半直角△拧 180° 合成正△③），总长 3×(1/√3)=√3！", size=9.5, color=ORANGE, weight="700"))
        el.append(txt(44, 425, "   只要 L ≤ √3w，纸面要么撕裂起皱，要么被迫自己穿过自己。", size=9.4, color=PURPLE, weight="600"))

        # Right card: Aspect Ratio Number Line (0 to 3.2) & Milestones
        el.append(card(410, 66, 332, 384))
        el.append(txt(426, 90, "纸条长宽比 L / w 全景禁区地图", size=12.2, weight="700", color=INK))
        el.append(txt(426, 108, "横轴按真实数值比例绘制（范围 1.0 ～ 2.6）", size=9.5, color=MUTED))

        # Horizontal scale bar for L/w in [1.0, 2.6]
        ax0, ax1, ay = 432.0, 720.0, 156.0
        def map_lw(val):
            return ax0 + (val - 1.0) / (2.6 - 1.0) * (ax1 - ax0)

        x_pi2 = map_lw(math.pi / 2.0)
        x_s3 = map_lw(s3)

        # Three colored zones along the bar
        el.append(f'<rect x="{ax0:.1f}" y="{ay - 12:.1f}" width="{x_pi2 - ax0:.1f}" height="24" rx="4" fill="#fee2e2" stroke="#ef4444" stroke-width="1.2"/>')
        el.append(f'<rect x="{x_pi2:.1f}" y="{ay - 12:.1f}" width="{x_s3 - x_pi2:.1f}" height="24" fill="#fef3c7" stroke="{ORANGE}" stroke-width="1.2"/>')
        el.append(f'<rect x="{x_s3:.1f}" y="{ay - 12:.1f}" width="{ax1 - x_s3:.1f}" height="24" rx="4" fill="{GREEN_SOFT}" stroke="{GREEN}" stroke-width="1.2"/>')

        # Milestone ticks
        ticks = [
            (1.0, "1.0", MUTED, 28),
            (math.pi / 2.0, "π/2≈1.571", "#dc2626", -20),
            (s3, "√3≈1.732", PURPLE, 28),
            (2.2, "2.2", GREEN, -20),
            (2.6, "2.6+", GREEN, 28),
        ]
        for val, lbl, col_t, dy_t in ticks:
            xt = map_lw(val)
            el.append(f'<line x1="{xt:.1f}" y1="{ay - 16:.1f}" x2="{xt:.1f}" y2="{ay + 16:.1f}" stroke="{col_t}" stroke-width="2.0"/>')
            el.append(txt(xt, ay + dy_t, lbl, size=9.3, color=col_t, anchor="middle", weight="700", cls="mono"))

        # Three milestone explanation cards stacked cleanly below the scale
        el.append(card(426, 200, 300, 70, rx=8, fill="#fef2f2", stroke="#fecaca"))
        el.append(txt(438, 220, "① L / w ≤ π/2 ≈ 1.5708（绝对禁区）", size=10.0, color="#b91c1c", weight="700"))
        el.append(txt(438, 239, "Halpern & Weaver (1977) 证明：即便允许纸带像幽灵一样", size=9.3, color=BODY))
        el.append(txt(438, 256, "穿透自身，也不存在光滑等距浸入解。", size=9.3, color=BODY))

        el.append(card(426, 280, 300, 76, rx=8, fill="#fffbeb", stroke="#fde68a"))
        el.append(txt(438, 300, "② π/2 < L / w ≤ √3 ≈ 1.7321（自交陷阱区）", size=10.0, color=ORANGE, weight="700"))
        el.append(txt(438, 319, "1977 年提出猜想，卡住数学界 46 年！布朗大学施瓦茨于", size=9.3, color=BODY))
        el.append(txt(438, 336, "2023 年彻底证毕：此区间纸面必定自交，现实纸条做不出！", size=9.3, color=ORANGE, weight="600"))

        el.append(card(426, 366, 300, 70, rx=8, fill=GREEN_SOFT, stroke="#bbf7d0"))
        el.append(txt(438, 386, "③ L / w > √3（真实纸条可行区）", size=10.0, color=GREEN, weight="700"))
        el.append(txt(438, 405, "越逼近 √3 纸带越紧绷趋向左图三折正三角形；日常手工", size=9.3, color=BODY))
        el.append(txt(438, 422, "用 A4 纸裁长宽比 L/w ≥ 5～8，胶带一粘最舒展好看。", size=9.3, color=BODY))

        svg = figure(
            468,
            "施瓦茨2023最优纸莫比乌斯环定理：长宽比√3正三角形折叠极限与全景区间图",
            "左图精确构造宽1长√3矩形沿三条60度折痕分成3个边长2/√3的正三角形并叠合为平折正三角形莫比乌斯环；右图按真实比例标出L/w≤π/2绝对禁区、π/2到√3自交区与大于√3光滑无自交可行区。",
            el,
        )
        write_svg(TOPIC, "paper-aspect-ratio-sqrt3.svg", svg)

    # ------------------------------------------------------------------
    # Figure 5: Engineering & Chemistry Applications (Belt, Resistor, Aromaticity)
    # ------------------------------------------------------------------
    def build_fig5_applications():
        el = []
        el += header(
            "不只是纸上游戏：莫比乌斯拓扑在机械、高频电子与量子化学里的三大硬核工程",
            "把“单面双圈倍增”与“180° 相位反转”直接转化为双倍耐磨寿命、零寄生电感与反休克尔芳香分子",
        )

        # Panel 1: Double-life Conveyor Belt & Printer Ribbon
        el.append(card(18, 66, 232, 376))
        el.append(badge(30, 78, "① 机械工程：双倍寿命传送带", fill=BLUE_SOFT, fg=BLUE, w=186, h=22, size=10.5))
        el.append(txt(30, 114, "B. F. Goodrich 1957 专利 / 针式色带：", size=9.4, color=MUTED))

        # Top mini-diagram: Ordinary belt (inner side red worn out, outer side untouched!)
        el.append(card(30, 126, 208, 86, rx=8, fill="#f8fafc", stroke=BORDER))
        el.append(txt(40, 143, "普通皮带：内圈受压磨穿，外圈白白浪费", size=9.2, color="#b91c1c", weight="700"))
        el.append(f'<circle cx="72" cy="178" r="18" fill="#e2e8f0" stroke="{SLATE}" stroke-width="1.8"/>')
        el.append(f'<circle cx="196" cy="178" r="18" fill="#e2e8f0" stroke="{SLATE}" stroke-width="1.8"/>')
        # Outer green untouched, inner red worn
        el.append(f'<rect x="50" y="156" width="168" height="44" rx="22" fill="none" stroke="{GREEN}" stroke-width="2.4"/>')
        el.append(f'<rect x="55" y="161" width="158" height="34" rx="17" fill="none" stroke="#dc2626" stroke-width="2.6" stroke-dasharray="4 2"/>')
        el.append(txt(134, 182, "内红100%磨损", size=8.9, color="#dc2626", anchor="middle", weight="700"))

        # Bottom mini-diagram: Mobius belt (180 twist in mid-span -> uniform wear on entire 2L single surface!)
        el.append(card(30, 222, 208, 102, rx=8, fill=BLUE_SOFT, stroke=BLUE_LINE))
        el.append(txt(40, 240, "莫比乌斯皮带：每转一圈自动换面轮休！", size=9.2, color=BLUE, weight="700"))
        el.append(f'<circle cx="68" cy="282" r="18" fill="#dbeafe" stroke="{BLUE}" stroke-width="1.8"/>')
        el.append(f'<circle cx="200" cy="282" r="18" fill="#dbeafe" stroke="{BLUE}" stroke-width="1.8"/>')
        # Figure-8 half-twist crossover on top span, straight return on bottom span
        el.append(f'<path d="M 68,264 C 118,264 150,278 200,264" fill="none" stroke="{BLUE}" stroke-width="3.0"/>')
        el.append(f'<path d="M 68,268 C 118,280 150,256 200,268" fill="none" stroke="{ORANGE}" stroke-width="2.2" stroke-dasharray="4 2"/>')
        el.append(f'<line x1="68" y1="300" x2="200" y2="300" stroke="{BLUE}" stroke-width="3.0"/>')
        el.append(txt(134, 316, "单面总长 2L 均匀受热受磨 → 寿命 ×2", size=9.0, color=BLUE, anchor="middle", weight="700"))

        el.append(txt(32, 346, "• 工业高温传送带不会单侧烤裂卷边；", size=9.4, color=BODY))
        el.append(txt(32, 366, "• 老式打字机/票据打印机循环色带盒、", size=9.4, color=BODY))
        el.append(txt(32, 386, "  无尽磁带录音机利用半圈扭转吃满双面", size=9.4, color=BODY))
        el.append(txt(32, 406, "  油墨与磁粉；国际回收标志 ♻ 同源！", size=9.4, color=GREEN, weight="600"))

        # Panel 2: Davis 1964 Non-inductive Mobius Resistor
        el.append(card(264, 66, 232, 376))
        el.append(badge(276, 78, "② 高频电子：零电感莫比乌斯电阻", fill=ORANGE_SOFT, fg=ORANGE, w=198, h=22, size=10.5))
        el.append(txt(276, 114, "Davis 1964 专利（US 3,267,406）：", size=9.4, color=MUTED))

        # Schematic of two counter-propagating current loops on dielectric Mobius strip
        el.append(card(276, 126, 208, 198, rx=8, fill="#fffdf9", stroke="#fed7aa"))
        # Outer loop clockwise +I1 (blue), paired opposite foil counter-clockwise -I2 (orange)
        rcx, rcy = 380.0, 222.0
        el.append(f'<ellipse cx="{rcx}" cy="{rcy}" rx="74" ry="48" fill="none" stroke="#cbd5e1" stroke-width="9"/>')
        # +I clockwise arc
        el.append(f'<path d="M {rcx - 70},{rcy - 12} A 74,48 0 0,1 {rcx + 68},{rcy - 16}" fill="none" stroke="{BLUE}" stroke-width="2.6" marker-end="url(#arr-blue)"/>')
        # -I counter-clockwise arc right across dielectric!
        el.append(f'<path d="M {rcx - 62},{rcy + 18} A 68,42 0 0,0 {rcx + 64},{rcy + 16}" fill="none" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')
        # Twist symbol on right (rcx+74, rcy) & solder terminal on left (rcx-74, rcy)
        el.append(f'<circle cx="{rcx - 74}" cy="{rcy}" r="7" fill="{INK}"/>')
        el.append(txt(rcx - 74, rcy - 13, "同点馈电端", size=9.0, color=INK, anchor="middle", weight="700", cls="halo"))
        el.append(f'<circle cx="{rcx + 74}" cy="{rcy}" r="9" fill="{PURPLE_SOFT}" stroke="{PURPLE}" stroke-width="1.8"/>')
        el.append(txt(rcx + 74, rcy + 3.5, "180°", size=8.4, color=PURPLE, anchor="middle", weight="700", cls="mono"))
        # Self-canceling magnetic flux in center: (+B dot) + (-B cross) = 0!
        el.append(txt(rcx, rcy - 7, "⊙ +B  ⊕  ⊗ −B", size=10.6, color=INK, anchor="middle", weight="700", cls="mono"))
        el.append(txt(rcx, rcy + 13, "净磁通 Φ ≡ 0（无自感！）", size=9.6, color=GREEN, anchor="middle", weight="700"))
        el.append(txt(rcx, 294, "上顺时针电流 I₁ 与背面逆时针 I₂", size=9.1, color=BODY, anchor="middle"))
        el.append(txt(rcx, 311, "紧贴绝缘膜处处反向对称抵消磁场", size=9.1, color=ORANGE, anchor="middle", weight="600"))

        el.append(txt(278, 346, "• 普通绕线电阻一通高频脉冲就变电感线圈", size=9.4, color=BODY))
        el.append(txt(278, 366, "  （V = L·dI/dt 产生剧烈振铃失真）；", size=9.4, color=BODY))
        el.append(txt(278, 386, "• 莫比乌斯双面金属箔拧半圈短接后，正反", size=9.4, color=BODY))
        el.append(txt(278, 406, "  电流严丝合缝相消，寄生电感趋近于零！", size=9.4, color=ORANGE, weight="600"))

        # Panel 3: Heilbronner-Herges Mobius Aromaticity (4n vs 4n+2)
        el.append(card(510, 66, 232, 376))
        el.append(badge(522, 78, "③ 量子化学：莫比乌斯芳香烃", fill=PURPLE_SOFT, fg=PURPLE, w=186, h=22, size=10.5))
        el.append(txt(522, 114, "Heilbronner 1964 预言 / Herges 2003 合成：", size=9.2, color=MUTED))

        # Top sub-box: Planar Huckel ring (6 p-orbitals all + on top, - on bottom -> 4n+2)
        el.append(card(522, 126, 208, 92, rx=8, fill="#f8fafc", stroke=BORDER))
        el.append(txt(532, 144, "平面休克尔环（如苯 6e⁻）：0 次相位翻转", size=9.1, color=BLUE, weight="700"))
        el.append(f'<ellipse cx="626" cy="180" rx="56" ry="18" fill="none" stroke="{BLUE}" stroke-width="1.8"/>')
        for ang_d in (0, 60, 120, 180, 240, 300):
            ang_r = math.radians(ang_d)
            ox = 626.0 + 56.0 * math.cos(ang_r)
            oy = 180.0 + 18.0 * math.sin(ang_r)
            el.append(f'<ellipse cx="{ox:.1f}" cy="{oy - 7:.1f}" rx="3.8" ry="6.5" fill="{BLUE}"/>')
            el.append(f'<ellipse cx="{ox:.1f}" cy="{oy + 7:.1f}" rx="3.8" ry="6.5" fill="#fff" stroke="{BLUE}" stroke-width="1.2"/>')
        el.append(txt(626, 211, "上瓣全同相(+) → 稳定判据：4n + 2 个 π 电子", size=8.9, color=BLUE, anchor="middle", weight="600"))

        # Bottom sub-box: Twisted Mobius conjugated ring (p-orbitals rotate half-turn -> 1 node inversion -> 4n aromatic!)
        el.append(card(522, 226, 208, 98, rx=8, fill="#f5f3ff", stroke="#ddd6fe"))
        el.append(txt(532, 244, "莫比乌斯扭转环：p 轨道绕一圈拧 180°！", size=9.1, color=PURPLE, weight="700"))
        el.append(f'<ellipse cx="626" cy="280" rx="56" ry="18" fill="none" stroke="{PURPLE}" stroke-width="1.8"/>')
        for idx_o, ang_d in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
            ang_r = math.radians(ang_d)
            ox = 626.0 + 56.0 * math.cos(ang_r)
            oy = 280.0 + 18.0 * math.sin(ang_r)
            tilt_r = 0.5 * ang_r  # Half-twist rotation of p-orbital!
            dx_o = 6.8 * math.sin(tilt_r)
            dy_o = -6.8 * math.cos(tilt_r)
            el.append(f'<circle cx="{ox + dx_o:.1f}" cy="{oy + dy_o:.1f}" r="4.2" fill="{PURPLE}"/>')
            el.append(f'<circle cx="{ox - dx_o:.1f}" cy="{oy - dy_o:.1f}" r="4.2" fill="#fff" stroke="{PURPLE}" stroke-width="1.2"/>')
        el.append(txt(686, 266, "±反相结", size=8.8, color="#dc2626", weight="700"))
        el.append(txt(626, 316, "规则彻底颠倒 → 4n 个 π 电子（8/16e⁻）变芳香稳定！", size=8.8, color=PURPLE, anchor="middle", weight="700"))

        el.append(txt(524, 346, "• 中学化学教“4n+2 芳香稳定、4n 反芳香", size=9.4, color=BODY))
        el.append(txt(524, 366, "  极不稳定”，前提是分子环处于平面；", size=9.4, color=BODY))
        el.append(txt(524, 386, "• 把共轭大环电子云拧成莫比乌斯态后，波", size=9.4, color=BODY))
        el.append(txt(524, 406, "  函数边界条件反号，4n 与 4n+2 角色互换！", size=9.4, color=PURPLE, weight="600"))

        svg = figure(
            458,
            "莫比乌斯拓扑三大跨界应用：双倍寿命传送带、零寄生电感无感电阻与4n莫比乌斯芳香烃",
            "三栏对比展示莫比乌斯皮带每圈换面实现双倍耐磨寿命、Davis莫比乌斯无感电阻靠正反电流对消磁通实现零寄生电感、以及共轭分子p轨道半圈扭转使休克尔4n+2规则反转为4n芳香稳定。",
            el,
        )
        write_svg(TOPIC, "engineering-and-chemistry-mobius.svg", svg)

    build_fig1_gluing_and_normal()
    build_fig2_scissors_cuts()
    build_fig3_klein_and_tietze()
    build_fig4_schwartz_sqrt3()
    build_fig5_applications()


@register("elliptic-curves", "椭圆函数与椭圆曲线：椭圆周长反演、阿贝尔与雅可比竞速、双周期复环面、弦切群律动画及ECC与费马大定理", "geometry_analysis")
def build_elliptic_curves():
    TOPIC = "elliptic-curves"

    EXTRA_ARR = f"""<marker id="arr-ink" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
    <path d="M0,0.6 L6.5,3.5 L0,6.4 Z" fill="{INK}"/>
  </marker>
  <marker id="arr-purple" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
    <path d="M0,0.6 L6.5,3.5 L0,6.4 Z" fill="{PURPLE}"/>
  </marker>"""

    def badge(x, y, label, fill=BLUE_SOFT, fg=BLUE, w=180, h=22, size=10.5):
        return pill(x, y, label, fg=fg, bg=fill, w=w, h=h, size=size)

    def poly_str(pts):
        return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)

    def path_from_pts(pts, close=False):
        if not pts:
            return ""
        segs = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
        for x, y in pts[1:]:
            segs.append(f"L {x:.2f} {y:.2f}")
        if close:
            segs.append("Z")
        return " ".join(segs)

    def agm_K(k):
        """Exact complete elliptic integral K(k) via Gauss's Arithmetic-Geometric Mean."""
        assert 0.0 <= k < 1.0
        a = 1.0
        b = math.sqrt(1.0 - k * k)
        for _ in range(12):
            a, b = 0.5 * (a + b), math.sqrt(a * b)
        return math.pi / (2.0 * a)

    def jacobi_sncndn_rk4(u_max, k, steps=900):
        """Solve s'=cd, c'=-sd, d'=-k^2 sc on [0, u_max] via 4th-order Runge-Kutta."""
        du = u_max / steps
        m = k * k
        u = 0.0
        s, c, d = 0.0, 1.0, 1.0
        out = [(u, s, c, d)]

        def rhs(sv, cv, dv):
            return (cv * dv, -sv * dv, -m * sv * cv)

        for _ in range(steps):
            k1s, k1c, k1d = rhs(s, c, d)
            k2s, k2c, k2d = rhs(s + 0.5 * du * k1s, c + 0.5 * du * k1c, d + 0.5 * du * k1d)
            k3s, k3c, k3d = rhs(s + 0.5 * du * k2s, c + 0.5 * du * k2c, d + 0.5 * du * k2d)
            k4s, k4c, k4d = rhs(s + du * k3s, c + du * k3c, d + du * k3d)
            s += (du / 6.0) * (k1s + 2 * k2s + 2 * k3s + k4s)
            c += (du / 6.0) * (k1c + 2 * k2c + 2 * k3c + k4c)
            d += (du / 6.0) * (k1d + 2 * k2d + 2 * k3d + k4d)
            u += du
            out.append((u, s, c, d))
        return out

    # Verify Gauss's Lemniscate Constant identity pi / varpi = AGM(1, sqrt(2))
    a_g, b_g = 1.0, math.sqrt(2.0)
    for _ in range(12):
        a_g, b_g = 0.5 * (a_g + b_g), math.sqrt(a_g * b_g)
    varpi_calc = math.pi / a_g
    assert abs(varpi_calc - 2.622057554292119) < 1e-12

    # ------------------------------------------------------------------
    # Figure 1: From Ellipse Arc-Length Dead-End to Abel-Jacobi Inversion
    # ------------------------------------------------------------------
    def build_fig1_inversion():
        el = []
        el += header(
            "从“算不出椭圆周长”到 1827 惊天反演：把卡死四十年的积分掉个头",
            "正着算积分 u(x) 被困在 [-1, 1] 死胡同；阿贝尔与雅可比把自变量和因变量对调，瞬间涌出平滑周期波",
        )

        # Left card: Geometric origin & inversion contrast
        el.append(card(18, 66, 350, 384))
        el.append(badge(32, 78, "① 为什么椭圆周长与单摆卡住了微积分？", fill=ORANGE_SOFT, fg=ORANGE, w=254, h=22, size=10.5))

        # Mini geometric trio: Circle (k=0), Ellipse (k=e), Bernoulli Lemniscate
        # 1) Circle
        ccx, ccy, cr = 74.0, 148.0, 28.0
        el.append(f'<circle cx="{ccx}" cy="{ccy}" r="{cr}" fill="{BLUE_SOFT}" stroke="{BLUE}" stroke-width="2.0"/>')
        arc_c = [(ccx + cr * math.cos(t), ccy - cr * math.sin(t)) for t in [i * 1.15 / 24 for i in range(25)]]
        el.append(f'<path d="{path_from_pts(arc_c)}" fill="none" stroke="{ORANGE}" stroke-width="3.0"/>')
        el.append(txt(ccx, 192, "正圆 (k=0)", size=9.6, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(ccx, 206, "周长 2πr 秒算", size=8.8, color=MUTED, anchor="middle"))

        # 2) Ellipse
        ecx, ecy, ea, eb = 192.0, 148.0, 44.0, 23.0
        el.append(f'<ellipse cx="{ecx}" cy="{ecy}" rx="{ea}" ry="{eb}" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="2.0"/>')
        arc_e = [(ecx + ea * math.sin(t), ecy - eb * math.cos(t)) for t in [i * 1.25 / 28 for i in range(29)]]
        el.append(f'<path d="{path_from_pts(arc_e)}" fill="none" stroke="#b91c1c" stroke-width="3.0"/>')
        el.append(txt(ecx, 192, "椭圆 (离心率 k=e)", size=9.6, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(ecx, 206, "无初等周长公式!", size=8.8, color="#b91c1c", anchor="middle", weight="600"))

        # 3) Bernoulli Lemniscate: r^2 = cos(2t) -> x = a cos t / (1+sin^2 t), y = a sin t cos t / (1+sin^2 t)
        lcx, lcy, la = 310.0, 148.0, 40.0
        lem_pts = []
        for i in range(121):
            t = 2.0 * math.pi * i / 120.0
            den = 1.0 + math.sin(t) ** 2
            lem_pts.append((lcx + la * math.cos(t) / den, lcy - la * math.sin(t) * math.cos(t) / den))
        el.append(f'<path d="{path_from_pts(lem_pts, close=True)}" fill="{PURPLE_SOFT}" stroke="{PURPLE}" stroke-width="2.0"/>')
        el.append(txt(lcx, 192, "双纽线 (1-t⁴)", size=9.6, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(lcx, 206, "常数 ϖ≈2.622", size=8.8, color=MUTED, anchor="middle", cls="mono"))

        # Comparison Box A: Circle lesson
        el.append(card(32, 220, 322, 92, rx=8, fill=BLUE_SOFT, stroke="#bfdbfe"))
        el.append(txt(44, 240, "热身启发：如果当年没人学过 sin，硬算圆弧积分会怎样？", size=9.8, color=BLUE, weight="700"))
        el.append(txt(44, 260, "• 正着盯积分：u(x) = ∫₀ˣ dt/√(1−t²) = arcsin x（困在 [-1,1]）", size=9.3, color=BODY))
        el.append(txt(44, 279, "• 掉头取反演：x(u) = sin u ── 瞬间冲出区间，变成周期 2π 波！", size=9.3, color=BLUE, weight="700"))
        el.append(txt(44, 298, "• 微分方程自动简化：(x')² = 1 − x²，连加法定理都一目了然。", size=9.2, color=MUTED))

        # Comparison Box B: Elliptic integral inversion
        el.append(card(32, 322, 322, 114, rx=8, fill=GREEN_SOFT, stroke="#bbf7d0"))
        el.append(txt(44, 342, "1827 破壁一跃：把勒让德盯了 40 年的第一类椭圆积分翻过来！", size=9.8, color=GREEN, weight="700"))
        el.append(txt(44, 362, "• 正向死胡同：u = ∫₀ˣ dt / √[(1−t²)(1−k²t²)]（初等函数表不出）", size=9.3, color=BODY))
        el.append(txt(44, 381, "• 逆向造新函数：记 x = sn(u, k)（雅可比正弦幅函数，阿贝尔记 φ）", size=9.3, color=GREEN, weight="700"))
        el.append(txt(44, 400, "• 配套双生搭档：cn(u)=√(1−sn²u)，dn(u)=√(1−k²sn²u)", size=9.3, color=INK, cls="mono"))
        el.append(txt(44, 419, "• 实最小正周期：4K(k)，其中 K(k) = π / [2·AGM(1, √(1−k²))]！", size=9.2, color=PURPLE, weight="700"))

        # Right card: Two exact RK4-computed plots!
        el.append(card(384, 66, 358, 384))
        el.append(badge(398, 78, "② 数值真算：从正弦波到平顶波与孤立波的连续变形", fill=BLUE_SOFT, fg=BLUE, w=300, h=22, size=10.5))

        # Top sub-plot: sn(u, k) for k = 0, 0.80, 0.98, 1.0 on u in [0, 9.6]
        px0, px1 = 424.0, 724.0
        py_mid, py_amp = 168.0, 44.0
        u_end = 9.6

        def map_top(uv, yv):
            return (px0 + (uv / u_end) * (px1 - px0), py_mid - yv * py_amp)

        # Grid & axes for top sub-plot
        for y_val, lbl_y in [(1.0, "+1"), (0.0, "0"), (-1.0, "-1")]:
            _, yy = map_top(0, y_val)
            st_col = HAIRLINE if y_val != 0 else "#94a3b8"
            el.append(f'<line x1="{px0}" y1="{yy:.1f}" x2="{px1}" y2="{yy:.1f}" stroke="{st_col}" stroke-width="1.0" stroke-dasharray="{"3 3" if y_val != 0 else "none"}"/>')
            el.append(txt(px0 - 7, yy + 3.5, lbl_y, size=8.8, color=MUTED, anchor="end", cls="mono"))
        el.append(f'<line x1="{px0}" y1="{py_mid - py_amp - 8:.1f}" x2="{px0}" y2="{py_mid + py_amp + 8:.1f}" stroke="#94a3b8" stroke-width="1.2"/>')

        for u_tick in [0, 2, 4, 6, 8]:
            xx, _ = map_top(u_tick, 0)
            el.append(f'<line x1="{xx:.1f}" y1="{py_mid + py_amp}" x2="{xx:.1f}" y2="{py_mid + py_amp + 4}" stroke="#94a3b8" stroke-width="1.0"/>')
            el.append(txt(xx, py_mid + py_amp + 15, str(u_tick), size=8.5, color=MUTED, anchor="middle", cls="mono"))
        el.append(txt(px1, py_mid + py_amp + 15, "u", size=9.0, color=INK, anchor="end", weight="700", cls="mono"))

        # Compute & verify k=0 (sin u), k=0.80, k=0.98, k=1 (tanh u)
        pts_sin = [map_top(u_end * i / 240, math.sin(u_end * i / 240)) for i in range(241)]
        pts_tanh = [map_top(u_end * i / 240, math.tanh(u_end * i / 240)) for i in range(241)]

        sol_80 = jacobi_sncndn_rk4(u_end, 0.80, steps=1200)
        K_80 = agm_K(0.80)
        # Verify sn(K_80, 0.80) == 1 and invariants s^2 + c^2 == 1
        sol_check80 = jacobi_sncndn_rk4(K_80, 0.80, steps=600)
        assert abs(sol_check80[-1][1] - 1.0) < 1e-9
        assert abs(sol_80[-1][1] ** 2 + sol_80[-1][2] ** 2 - 1.0) < 1e-8
        pts_80 = [map_top(u, s) for u, s, _, _ in sol_80[::6]]

        sol_98 = jacobi_sncndn_rk4(u_end, 0.98, steps=1200)
        K_98 = agm_K(0.98)
        sol_check98 = jacobi_sncndn_rk4(K_98, 0.98, steps=600)
        assert abs(sol_check98[-1][1] - 1.0) < 1e-9
        pts_98 = [map_top(u, s) for u, s, _, _ in sol_98[::6]]

        el.append(f'<path d="{path_from_pts(pts_sin)}" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4 3"/>')
        el.append(f'<path d="{path_from_pts(pts_80)}" fill="none" stroke="{BLUE}" stroke-width="2.2"/>')
        el.append(f'<path d="{path_from_pts(pts_98)}" fill="none" stroke="{ORANGE}" stroke-width="2.3"/>')
        el.append(f'<path d="{path_from_pts(pts_tanh)}" fill="none" stroke="{PURPLE}" stroke-width="1.9" stroke-dasharray="6 3"/>')

        # Top sub-plot legend row (cleanly spaced, zero overlap)
        el.append(txt(398, 113, "sn(u,k)：", size=9.0, color=INK, weight="700", cls="mono"))
        el.append(txt(452, 113, "灰虚 k=0(sin)", size=8.6, color=MUTED, weight="600"))
        el.append(txt(536, 113, "蓝 k=0.8", size=8.6, color=BLUE, weight="700"))
        el.append(txt(594, 113, "橙 k=0.98", size=8.6, color=ORANGE, weight="700"))
        el.append(txt(658, 113, "紫虚 k=1(tanh)", size=8.6, color=PURPLE, weight="700"))

        # Bottom sub-plot: Trio sn(u), cn(u), dn(u) at k = 0.85 over [0, 4K]
        k_trio = 0.85
        K_trio = agm_K(k_trio)
        u_4K = 4.0 * K_trio
        sol_trio = jacobi_sncndn_rk4(u_4K, k_trio, steps=720)
        # Verify exact periodicity at 4K and dn minimum sqrt(1 - k^2) at K
        assert abs(sol_trio[-1][1]) < 1e-8 and abs(sol_trio[-1][2] - 1.0) < 1e-8
        dn_min_exact = math.sqrt(1.0 - k_trio ** 2)
        assert abs(sol_trio[180][3] - dn_min_exact) < 1e-8

        el.append(txt(400, 256, f"固定模数 k = 0.85 时三兄弟同台（整周期 4K ≈ {u_4K:.2f}）：", size=9.5, color=INK, weight="700"))
        by_mid, by_amp = 338.0, 50.0

        def map_bot(uv, yv):
            return (px0 + (uv / u_4K) * (px1 - px0), by_mid - yv * by_amp)

        for y_val, lbl_y in [(1.0, "+1"), (0.0, "0"), (-1.0, "-1")]:
            _, yy = map_bot(0, y_val)
            st_col = HAIRLINE if y_val != 0 else "#94a3b8"
            el.append(f'<line x1="{px0}" y1="{yy:.1f}" x2="{px1}" y2="{yy:.1f}" stroke="{st_col}" stroke-width="1.0" stroke-dasharray="{"3 3" if y_val != 0 else "none"}"/>')
            el.append(txt(px0 - 7, yy + 3.5, lbl_y, size=8.8, color=MUTED, anchor="end", cls="mono"))
        el.append(f'<line x1="{px0}" y1="{by_mid - by_amp - 8:.1f}" x2="{px0}" y2="{by_mid + by_amp + 8:.1f}" stroke="#94a3b8" stroke-width="1.2"/>')

        for idx_q, q_lbl in [(0, "0"), (1, "K"), (2, "2K"), (3, "3K"), (4, "4K")]:
            xx, _ = map_bot(idx_q * K_trio, 0)
            el.append(f'<line x1="{xx:.1f}" y1="{by_mid - by_amp}" x2="{xx:.1f}" y2="{by_mid + by_amp}" stroke="{HAIRLINE}" stroke-width="0.9" stroke-dasharray="2 3"/>')
            el.append(txt(xx, by_mid + by_amp + 15, q_lbl, size=8.8, color=INK, anchor="middle", weight="600", cls="mono"))

        pts_sn_t = [map_bot(u, s) for u, s, _, _ in sol_trio[::4]]
        pts_cn_t = [map_bot(u, c) for u, _, c, _ in sol_trio[::4]]
        pts_dn_t = [map_bot(u, d) for u, _, _, d in sol_trio[::4]]

        el.append(f'<path d="{path_from_pts(pts_sn_t)}" fill="none" stroke="{BLUE}" stroke-width="2.3"/>')
        el.append(f'<path d="{path_from_pts(pts_cn_t)}" fill="none" stroke="{ORANGE}" stroke-width="2.1" stroke-dasharray="6 3"/>')
        el.append(f'<path d="{path_from_pts(pts_dn_t)}" fill="none" stroke="{GREEN}" stroke-width="2.3"/>')

        # Legend & invariant footer inside Right Card
        el.append(txt(400, 422, "蓝实线 sn(u) (周期4K)   橙虚线 cn(u) (周期4K)   绿实线 dn(u)>0 (周期2K)", size=8.9, color=INK, weight="600"))
        el.append(txt(400, 431, "恒等式处处成立：sn²u + cn²u = 1，", size=8.8, color=MUTED))
        el.append(txt(400, 449, "dn²u + k²·sn²u = 1（dn 谷底 √(1−k²)≈0.53）", size=8.8, color=MUTED))

        svg = figure(
            468,
            "椭圆积分反演为雅可比椭圆函数：正圆与椭圆弧长对比及sn、cn、dn数值曲线",
            "左图对比正圆弧长反演得sin u与椭圆、双纽线弧长引出的第一类椭圆积分反演；右图用四阶龙格库塔精确绘制模数k从0到1时sn(u,k)由正弦波向双曲正切孤立波的演化，以及k=0.85时sn、cn、dn在4K周期内的同台波形。",
            el,
            extra_defs=EXTRA_ARR,
        )
        write_svg(TOPIC, "ellipse-arc-to-jacobi-inversion.svg", svg)

    # ------------------------------------------------------------------
    # Figure 2: The 1827 Abel & Jacobi Sprint Timeline
    # ------------------------------------------------------------------
    def build_fig2_race_timeline():
        el = []
        el += header(
            "数学史最悲壮也最璀璨的双星竞速：高斯秘藏、阿贝尔遗稿与雅可比破局",
            "按史实严格区分“未发表手稿”“呈交遗失”与“正式刊印”：两个二十出头的年轻人在两年内掀翻四十年困局",
        )

        # Six structured milestone cards in a 3 x 2 connected grid
        cards_meta = [
            (
                18, 72, PURPLE, PURPLE_SOFT, "#ddd6fe",
                "① 1797–1799 哥廷根秘档",
                "20 岁高斯私下破局却不发表",
                [
                    "• 算出双纽线 ∫dt/√(1−t⁴) 反函数",
                    "  具有实虚双周期（正方形晶格）；",
                    "• 1799.05.30 日记发现 π/ϖ = M(1,√2)",
                    "  称“将开辟分析学全新天地”；",
                    "• 恪守“少而精”，秘藏抽屉近三十年。",
                ],
            ),
            (
                262, 72, MUTED, SLATE_SOFT, BORDER,
                "② 1786–1825 巴黎孤守",
                "勒让德独自苦算椭圆积分 40 年",
                [
                    "• 将千奇百怪的椭圆积分化归为第一、",
                    "  第二、第三类三大标准型；",
                    "• 耗尽心血编印三大卷精密函数表；",
                    "• 始终顺着积分硬啃而未想到掉头反",
                    "  演，巨著出版后学界一度无人问津。",
                ],
            ),
            (
                506, 72, "#b91c1c", "#fef2f2", "#fecaca",
                "③ 1826.10 巴黎冷遇与遗失",
                "24 岁阿贝尔呈交不朽巨著被搁置",
                [
                    "• 游学巴黎每天只吃一顿饭，10 月向",
                    "  法国科学院呈交《超越函数通论》；",
                    "• 内含统摄任意代数曲线积分和的“阿",
                    "  贝尔定理”及亏格 p 雏形；",
                    "• 审稿人柯西随手塞进文件堆遗失！",
                ],
            ),
            (
                18, 258, BLUE, BLUE_SOFT, "#bfdbfe",
                "④ 1827.09 双星同月破晓",
                "《克列尔》与《天文通讯》同时炸响",
                [
                    "• 9 月 20 日《克列尔》第 2 卷刊出阿",
                    "  贝尔《椭圆函数研究》，系统给出反",
                    "  演、加法定理与复平面双周期性！",
                    "• 同月 22 岁雅可比在《天文通讯》宣",
                    "  布高次变换公式，巅峰竞速正式打响！",
                ],
            ),
            (
                262, 258, ORANGE, ORANGE_SOFT, "#fed7aa",
                "⑤ 1828–1829 冰雪绝唱",
                "隔空过招、《新基础》与迟到聘书",
                [
                    "• 两人轮番发文推高理论，76 岁勒让",
                    "  德盛赞：“你们跻身当代头号分析家！”",
                    "• 1829 雅可比出版《椭圆函数理论新",
                    "  基础》，引入四个极快收敛 θ 函数；",
                    "• 1829.04.06 阿贝尔 26 岁病逝，克列",
                    "  尔寄出的柏林教授聘书迟到了两天。",
                ],
            ),
            (
                506, 258, GREEN, GREEN_SOFT, "#bbf7d0",
                "⑥ 1830–1862 薪火大一统",
                "追授巴黎大奖、遗稿重现与复环面",
                [
                    "• 1830 巴黎科学院将数学大奖共同授",
                    "  予已故阿贝尔与雅可比；同年找回遗",
                    "  稿（竟拖到 1841 年才正式印出）；",
                    "• 1834 雅可比证双周期比值必非实数；",
                    "• 1854–1862 魏尔斯特拉斯与黎曼用",
                    "  ℘(z) 与复环面完成几何代数大统一！",
                ],
            ),
        ]

        for x0, y0, col_fg, col_bg, col_bd, tag_s, sub_s, lines in cards_meta:
            ch_card = 182 if y0 > 200 else 168
            el.append(card(x0, y0, 236, ch_card, rx=10, fill=CARD_BG, stroke=col_bd))
            el.append(badge(x0 + 12, y0 + 10, tag_s, fill=col_bg, fg=col_fg, w=186, h=22, size=10.0))
            el.append(txt(x0 + 12, y0 + 48, sub_s, size=10.2, color=INK, weight="700"))
            yy = y0 + 68
            for ln in lines:
                el.append(txt(x0 + 12, yy, ln, size=9.0, color=BODY))
                yy += 17.5

        # Connecting arrows between timeline cards
        el.append(f'<line x1="254" y1="156" x2="261" y2="156" stroke="{INK}" stroke-width="1.8" marker-end="url(#arr-ink)"/>')
        el.append(f'<line x1="498" y1="156" x2="505" y2="156" stroke="{INK}" stroke-width="1.8" marker-end="url(#arr-ink)"/>')
        el.append(f'<path d="M 624 240 L 624 249 L 136 249 L 136 256" fill="none" stroke="{BLUE}" stroke-width="1.8" marker-end="url(#arr-blue)"/>')
        el.append(f'<line x1="254" y1="349" x2="261" y2="349" stroke="{ORANGE}" stroke-width="1.8" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="498" y1="349" x2="505" y2="349" stroke="{GREEN}" stroke-width="1.8" marker-end="url(#arr-green)"/>')

        svg = figure(
            458,
            "椭圆函数与阿贝尔雅可比双星竞速六幕历史时间轴（1797-1862）",
            "六张分步卡片依次展示1797-1799高斯未发表双纽线日记、1786-1825勒让德四十年积分分类、1826阿贝尔巴黎遗失手稿、1827年9月阿贝尔与雅可比同月破局、1829新基础专著与阿贝尔26岁早逝及迟到两天的柏林聘书、1830巴黎大奖与魏尔斯特拉斯复环面统一。",
            el,
            extra_defs=EXTRA_ARR,
        )
        write_svg(TOPIC, "abel-jacobi-1827-race-timeline.svg", svg)

    # ------------------------------------------------------------------
    # Figure 3: Doubly Periodic Complex Lattice -> Complex Torus -> Cubic Curve
    # ------------------------------------------------------------------
    def build_fig3_lattice_to_torus():
        el = []
        el += header(
            "为什么明明不是椭圆，却叫“椭圆曲线”？从双周期晶格到甜甜圈变形记",
            "闯进复平面 C 后涌现两个独立周期 ω₁, ω₂；把基本平行四边形对边黏成复环面，经 ℘(z) 投射恰为三次曲线！",
        )

        # Left card: Doubly periodic lattice Lambda = Z*w1 + Z*w2 in C
        el.append(card(18, 66, 352, 392))
        el.append(badge(32, 78, "① 复平面双周期晶格 Λ = Zω₁ + Zω₂", fill=BLUE_SOFT, fg=BLUE, w=242, h=22, size=10.5))
        el.append(txt(32, 114, "sin z 只有实轴 1 个周期 2π；椭圆函数沿实、虚两向平铺：", size=9.3, color=MUTED))

        # Skewed lattice origin & basis vectors (SVG y downwards, so w2 has negative dy -> Im(w2/w1) > 0)
        ox, oy = 68.0, 272.0
        w1x, w1y = 78.0, 0.0
        w2x, w2y = 26.0, -56.0
        # Check Jacobi's 1834 condition Im(w2 / w1) != 0 (in math coords w2 = (26, +56))
        im_tau = 56.0 / 78.0
        assert im_tau > 0.5

        # Draw 3 x 2 tiled parallelograms
        for m_i in range(0, 3):
            for n_j in range(-1, 2):
                p00 = (ox + m_i * w1x + n_j * w2x, oy + m_i * w1y + n_j * w2y)
                p10 = (p00[0] + w1x, p00[1] + w1y)
                p11 = (p00[0] + w1x + w2x, p00[1] + w1y + w2y)
                p01 = (p00[0] + w2x, p00[1] + w2y)
                is_fund = (m_i == 1 and n_j == 0)
                fill_c = "#dbeafe" if is_fund else "#f8fafc"
                st_c = BLUE if is_fund else "#cbd5e1"
                sw = "2.2" if is_fund else "1.0"
                el.append(f'<polygon points="{poly_str([p00, p10, p11, p01])}" fill="{fill_c}" stroke="{st_c}" stroke-width="{sw}"/>')

        # Highlight Fundamental Parallelogram P0 (at m_i=1, n_j=0) gluing arrows!
        f00 = (ox + w1x, oy)
        f10 = (ox + 2 * w1x, oy)
        f01 = (ox + w1x + w2x, oy + w2y)
        f11 = (ox + 2 * w1x + w2x, oy + w2y)
        # Bottom & top orange arrows (gluing side a along w1)
        el.append(f'<line x1="{f00[0]:.1f}" y1="{f00[1]:.1f}" x2="{f10[0] - 4:.1f}" y2="{f10[1]:.1f}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')
        el.append(f'<line x1="{f01[0]:.1f}" y1="{f01[1]:.1f}" x2="{f11[0] - 4:.1f}" y2="{f11[1]:.1f}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')
        # Left & right blue arrows (gluing side b along w2)
        el.append(f'<line x1="{f00[0]:.1f}" y1="{f00[1]:.1f}" x2="{f01[0] - 1:.1f}" y2="{f01[1] + 3:.1f}" stroke="{BLUE}" stroke-width="2.6" marker-end="url(#arr-blue)"/>')
        el.append(f'<line x1="{f10[0]:.1f}" y1="{f10[1]:.1f}" x2="{f11[0] - 1:.1f}" y2="{f11[1] + 3:.1f}" stroke="{BLUE}" stroke-width="2.6" marker-end="url(#arr-blue)"/>')

        # Mark lattice poles (red crosses at vertices) & shifted congruent points z, z+w1, z+w2
        for m_i in range(0, 4):
            for n_j in range(-1, 3):
                vx = ox + m_i * w1x + n_j * w2x
                vy = oy + m_i * w1y + n_j * w2y
                if 38 <= vx <= 346 and 136 <= vy <= 340:
                    el.append(f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="3.4" fill="#dc2626" stroke="#ffffff" stroke-width="1.0"/>')
                # Repeating interior sample point z + m*w1 + n*w2
                zx, zy = vx + 0.42 * w1x + 0.45 * w2x, vy + 0.42 * w1y + 0.45 * w2y
                if 48 <= zx <= 336 and 146 <= zy <= 330 and m_i < 3 and n_j < 2:
                    el.append(f'<circle cx="{zx:.1f}" cy="{zy:.1f}" r="2.8" fill="{GREEN}"/>')

        el.append(txt(f00[0] + 46, f00[1] - 24, "基本胞腔 P₀", size=9.6, color=BLUE, anchor="middle", weight="700"))
        el.append(txt(f00[0] + 39, f00[1] + 15, "+ω₁ (橙边黏合)", size=8.8, color=ORANGE, anchor="middle", weight="700"))
        el.append(txt(f00[0] - 6, f00[1] - 30, "+ω₂", size=9.0, color=BLUE, anchor="end", weight="700"))
        el.append(txt(42, 145, "Im(z)", size=9.0, color=MUTED, weight="700", cls="mono"))
        el.append(txt(334, 342, "Re(z)", size=9.0, color=MUTED, anchor="end", weight="700", cls="mono"))

        # Liouville's 3 laws summary box
        el.append(card(32, 352, 324, 94, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(44, 371, "刘维尔椭圆函数铁律（为什么全纯双周期必为常数？）：", size=9.6, color=INK, weight="700"))
        el.append(txt(44, 390, "• 若处处无极点，闭合有界胞腔 P₀ 锁死最大值 ⇒ 全平面有界必常数！", size=9.0, color=BODY))
        el.append(txt(44, 408, "• 留数和为 0 ⇒ 不可能有单极点！最简选择：魏尔斯特拉斯 ℘(z) 在格", size=9.0, color=BODY))
        el.append(txt(44, 426, "  点放 1 个二阶极点（红点 ●），绿点 z 与 z+ω₁, z+ω₂ 函数值全相等。", size=9.0, color=GREEN, weight="600"))

        # Right card: Complex Torus C/Lambda -> Weierstrass Cubic y^2 = 4x^3 - g2 x - g3
        el.append(card(386, 66, 356, 392))
        el.append(badge(400, 78, "② 对边黏成复环面 C/Λ ──▶ 投射成三次代数曲线", fill=PURPLE_SOFT, fg=PURPLE, w=306, h=22, size=10.5))

        # Top-right: Projected 3D Torus (R=56, r=22, tilt=54 deg) centered at (516, 168)
        tcx, tcy = 496.0, 168.0
        R_tor, r_tor = 54.0, 21.0
        tilt = math.radians(56.0)
        ct, st = math.cos(tilt), math.sin(tilt)

        def torus_pt(u_ang, v_ang):
            x3 = (R_tor + r_tor * math.cos(v_ang)) * math.cos(u_ang)
            y3 = (R_tor + r_tor * math.cos(v_ang)) * math.sin(u_ang)
            z3 = r_tor * math.sin(v_ang)
            sx = tcx + x3
            sy = tcy - (y3 * ct + z3 * st)
            return sx, sy

        # Outer & inner silhouettes + subtle wireframe rings
        outer_ring = [torus_pt(2 * math.pi * i / 90, 0.0) for i in range(91)]
        el.append(f'<path d="{path_from_pts(outer_ring, close=True)}" fill="{PURPLE_SOFT}" stroke="{PURPLE}" stroke-width="1.8"/>')
        # Inner hole ellipse approximation
        hole_pts = [torus_pt(2 * math.pi * i / 72, math.pi) for i in range(73)]
        el.append(f'<ellipse cx="{tcx}" cy="{tcy}" rx="{R_tor - r_tor:.1f}" ry="{(R_tor - r_tor) * ct:.1f}" fill="#ffffff" stroke="{PURPLE}" stroke-width="1.5"/>')
        # Smile arc around hole to give crisp 3D donut look
        smile_pts = [(tcx + (R_tor - r_tor + 7) * math.cos(t), tcy + (R_tor - r_tor) * ct * math.sin(t) - 2) for t in [math.pi * (0.12 + 0.76 * i / 36) for i in range(37)]]
        el.append(f'<path d="{path_from_pts(smile_pts)}" fill="none" stroke="{PURPLE}" stroke-width="1.5"/>')

        # Orange longitudinal cycle (omega_1) and Blue meridian cycle (omega_2)
        loop_w1 = [torus_pt(2 * math.pi * i / 80, -0.55) for i in range(81)]
        el.append(f'<path d="{path_from_pts(loop_w1, close=True)}" fill="none" stroke="{ORANGE}" stroke-width="2.3"/>')
        loop_w2_front = [torus_pt(-1.15, -math.pi * 0.55 + math.pi * 1.15 * i / 36) for i in range(37)]
        loop_w2_back = [torus_pt(-1.15, math.pi * 0.60 + math.pi * 0.85 * i / 28) for i in range(29)]
        el.append(f'<path d="{path_from_pts(loop_w2_back)}" fill="none" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="3 3"/>')
        el.append(f'<path d="{path_from_pts(loop_w2_front)}" fill="none" stroke="{BLUE}" stroke-width="2.4"/>')

        # Origin point z=0 on torus (mapped to point at infinity O)
        z0_x, z0_y = torus_pt(-1.15, -0.55)
        el.append(f'<circle cx="{z0_x:.1f}" cy="{z0_y:.1f}" r="4.5" fill="#dc2626" stroke="#ffffff" stroke-width="1.3"/>')
        el.append(txt(tcx, 224, "复环面 C/Λ（亏格 g=1 甜甜圈）", size=9.4, color=PURPLE, anchor="middle", weight="700"))
        el.append(txt(590, 142, "橙圈：ω₁ 周期", size=9.0, color=ORANGE, weight="700"))
        el.append(txt(590, 162, "蓝圈：ω₂ 周期", size=9.0, color=BLUE, weight="700"))
        el.append(txt(590, 182, "红点 0 ↦ 无穷远点 O", size=9.0, color="#dc2626", weight="700"))

        # Mapping arrow downwards from Torus to Cubic Curve
        el.append(f'<line x1="496" y1="232" x2="496" y2="258" stroke="{PURPLE}" stroke-width="2.2" marker-end="url(#arr-purple)"/>')
        el.append(txt(508, 249, "Φ(z) = ( x=℘(z), y=℘'(z) ) 同构投射", size=9.2, color=PURPLE, weight="700"))

        # Bottom-right: Smooth cubic curve y^2 = x^3 - 2x + 1.5 + explanation
        cx0, cy0 = 458.0, 346.0
        scx, scy = 24.5, 16.0
        # Plot y^2 = x^3 - 2x + 1.5 (root near x0 = -1.69562)
        # Find exact root via bisection
        lo, hi = -2.0, -1.5
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            if mid ** 3 - 2 * mid + 1.5 > 0:
                hi = mid
            else:
                lo = mid
        x_root = 0.5 * (lo + hi)
        upper_c, lower_c = [], []
        for i in range(91):
            xv = x_root + (2.35 - x_root) * (i / 90.0) ** 1.5
            yv = math.sqrt(max(0.0, xv ** 3 - 2.0 * xv + 1.5))
            upper_c.append((cx0 + xv * scx, cy0 - yv * scy))
            lower_c.append((cx0 + xv * scx, cy0 + yv * scy))
        cubic_pts = list(reversed(lower_c)) + upper_c[1:]
        el.append(f'<line x1="400" y1="{cy0}" x2="526" y2="{cy0}" stroke="#94a3b8" stroke-width="1.1"/>')
        el.append(f'<line x1="{cx0}" y1="274" x2="{cx0}" y2="418" stroke="#94a3b8" stroke-width="1.1"/>')
        el.append(f'<path d="{path_from_pts(cubic_pts)}" fill="none" stroke="{GREEN}" stroke-width="2.6"/>')
        el.append(txt(464, 434, "光滑三次曲线 y² = x³+ax+b", size=9.0, color=GREEN, anchor="middle", weight="700"))

        # Explanation card beside the cubic curve
        el.append(card(536, 268, 194, 178, rx=8, fill=GREEN_SOFT, stroke="#bbf7d0"))
        el.append(txt(547, 288, "命名冤案彻底破案：", size=9.8, color=GREEN, weight="700"))
        el.append(txt(547, 308, "1. ℘ 含 z⁻²，导数 ℘' 含 −2z⁻³；", size=8.9, color=BODY))
        el.append(txt(547, 326, "   配成 (℘')² − 4℘³ 刚好抵消", size=8.9, color=BODY))
        el.append(txt(547, 344, "   6 阶主极点！", size=8.9, color=GREEN, weight="700"))
        el.append(txt(547, 364, "2. 化简即得三次代数曲线方程：", size=8.9, color=BODY))
        el.append(txt(547, 382, "   y² = 4x³ − g₂x − g₃；", size=9.1, color=INK, weight="700", cls="mono"))
        el.append(txt(547, 402, "3. 它是椭圆函数复环面的真身，", size=8.9, color=BODY))
        el.append(txt(547, 420, "   绝不是压扁的椭圆！", size=8.9, color=PURPLE, weight="700"))

        svg = figure(
            474,
            "椭圆函数双周期晶格黏合为复环面并经魏尔斯特拉斯函数同构映射为三次椭圆曲线",
            "左图展示复平面双周期平行四边形晶格Λ=Zω₁+Zω₂、基本胞腔对边黏合箭头与二阶极点分布；右图展示黏合后的亏格1复环面（甜甜圈）经Φ(z)=(℘(z),℘'(z))映射为光滑三次曲线y²=4x³-g₂x-g₃的过程，解释椭圆曲线得名的真正原因。",
            el,
            extra_defs=EXTRA_ARR,
        )
        write_svg(TOPIC, "double-period-lattice-to-torus.svg", svg)

    # ------------------------------------------------------------------
    # Figure 4: Chord-and-Tangent Group Law Animation on E: y^2 = x^3 - 7x + 10
    # ------------------------------------------------------------------
    def build_fig4_group_law_anim():
        # Exact integer curve E: y^2 = x^3 - 7x + 10
        # Verify discriminant Delta = -16*(4*(-7)^3 + 27*10^2) = -16*(-1372 + 2700) = -21248 != 0
        a_c, b_c = -7, 10
        disc = -16 * (4 * (a_c ** 3) + 27 * (b_c ** 2))
        assert disc == -21248

        # Exact integer Chord Addition: P = (-3, -2), Q = (1, 2) -> s = 1 -> R' = (3, 4) -> P+Q = (3, -4)
        P = (-3.0, -2.0)
        Q = (1.0, 2.0)
        assert P[1] ** 2 == P[0] ** 3 + a_c * P[0] + b_c
        assert Q[1] ** 2 == Q[0] ** 3 + a_c * Q[0] + b_c
        s_pq = (Q[1] - P[1]) / (Q[0] - P[0])
        assert s_pq == 1.0
        x_Rp = s_pq ** 2 - P[0] - Q[0]
        y_Rp = P[1] + s_pq * (x_Rp - P[0])
        Rp = (x_Rp, y_Rp)
        R_sum = (x_Rp, -y_Rp)
        assert Rp == (3.0, 4.0) and R_sum == (3.0, -4.0)
        assert R_sum[1] ** 2 == R_sum[0] ** 3 + a_c * R_sum[0] + b_c

        # Exact integer Tangent Doubling at Q = (1, 2): s_tan = (3*1^2 - 7)/(2*2) = -1 -> D' = (-1, 4) -> 2Q = (-1, -4)
        s_tan = (3.0 * Q[0] ** 2 + a_c) / (2.0 * Q[1])
        assert s_tan == -1.0
        x_Dp = s_tan ** 2 - 2.0 * Q[0]
        y_Dp = Q[1] + s_tan * (x_Dp - Q[0])
        Dp = (x_Dp, y_Dp)
        Q2 = (x_Dp, -y_Dp)
        assert Dp == (-1.0, 4.0) and Q2 == (-1.0, -4.0)
        assert Q2[1] ** 2 == Q2[0] ** 3 + a_c * Q2[0] + b_c

        # Find exact real root of x^3 - 7x + 10 = 0 near -3.4920
        lo, hi = -3.6, -3.4
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if mid ** 3 - 7.0 * mid + 10.0 > 0:
                hi = mid
            else:
                lo = mid
        x_r0 = 0.5 * (lo + hi)

        ox, oy = 228.0, 266.0
        sx_u, sy_u = 46.0, 31.0

        def mp(xv, yv):
            return (ox + xv * sx_u, oy - yv * sy_u)

        # Sample smooth curve E on [x_r0, 3.42]
        up_pts, lo_pts = [], []
        for i in range(131):
            xv = x_r0 + (3.42 - x_r0) * (i / 130.0) ** 1.4
            yv = math.sqrt(max(0.0, xv ** 3 - 7.0 * xv + 10.0))
            up_pts.append(mp(xv, yv))
            lo_pts.append(mp(xv, -yv))
        curve_full = list(reversed(lo_pts)) + up_pts[1:]

        p_svg = mp(*P)
        q_svg = mp(*Q)
        rp_svg = mp(*Rp)
        rsum_svg = mp(*R_sum)
        dp_svg = mp(*Dp)
        q2_svg = mp(*Q2)

        # Extended chord line from x=-3.65 to x=3.45
        ch_start = mp(-3.65, -3.65 + 1.0)
        ch_end = mp(3.45, 3.45 + 1.0)
        chord_len = math.hypot(rp_svg[0] - p_svg[0], rp_svg[1] - p_svg[1])
        flip_len = abs(rsum_svg[1] - rp_svg[1])

        # Extended tangent line at Q(1,2): y = -x + 3 from x=-1.55 to x=2.55
        tan_start = mp(-1.55, 1.55 + 3.0)
        tan_end = mp(2.55, -2.55 + 3.0)

        anim_css = f"""
    .ec-ray {{
      stroke-dasharray: {chord_len:.1f};
      stroke-dashoffset: {chord_len:.1f};
      animation: ecDrawChord 2.6s ease-out 0.3s 1 forwards;
    }}
    .ec-flip {{
      stroke-dasharray: {flip_len:.1f};
      stroke-dashoffset: {flip_len:.1f};
      animation: ecDrawFlip 1.6s ease-out 2.9s 1 forwards;
    }}
    .ec-pulse {{
      opacity: 0.25;
      animation: ecShowSum 0.9s ease-out 4.4s 1 forwards;
    }}
    @keyframes ecDrawChord {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes ecDrawFlip {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes ecShowSum {{
      to {{ opacity: 1; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .ec-ray, .ec-flip {{ animation: none !important; stroke-dashoffset: 0 !important; }}
      .ec-pulse {{ animation: none !important; opacity: 1 !important; }}
    }}"""

        el = []
        el += header(
            "椭圆曲线上的“弦切加法”：连线找第三交点再翻折，凭什么构成完美阿贝尔群？",
            "实算整数模型 E : y² = x³ − 7x + 10（Δ = −21248 ≠ 0）：全部坐标与斜率均为小整数，可口算核对每一步",
        )

        # Left card: Main geometric chord & tangent diagram
        el.append(card(18, 66, 418, 404))
        el.append(badge(30, 78, "① 割线相加 P+Q 与切线倍点 2Q（单次动画 + 静态全貌）", fill=BLUE_SOFT, fg=BLUE, w=342, h=22, size=10.2))

        # Grid & coordinate axes
        for gx in range(-3, 4):
            xx, _ = mp(gx, 0)
            el.append(f'<line x1="{xx:.1f}" y1="112" x2="{xx:.1f}" y2="424" stroke="{HAIRLINE}" stroke-width="0.8" stroke-dasharray="2 3"/>')
            if gx != 0:
                el.append(txt(xx, oy + 14, str(gx), size=8.4, color=MUTED, anchor="middle", cls="mono"))
        for gy in [-4, -2, 2, 4]:
            _, yy = mp(0, gy)
            el.append(f'<line x1="44" y1="{yy:.1f}" x2="404" y2="{yy:.1f}" stroke="{HAIRLINE}" stroke-width="0.8" stroke-dasharray="2 3"/>')
            el.append(txt(ox - 6, yy + 3, str(gy), size=8.4, color=MUTED, anchor="end", cls="mono"))

        el.append(f'<line x1="40" y1="{oy:.1f}" x2="412" y2="{oy:.1f}" stroke="#64748b" stroke-width="1.3" marker-end="url(#arr-ink)"/>')
        el.append(f'<line x1="{ox:.1f}" y1="428" x2="{ox:.1f}" y2="108" stroke="#64748b" stroke-width="1.3" marker-end="url(#arr-ink)"/>')
        el.append(txt(412, oy - 6, "x", size=9.2, color=INK, anchor="end", weight="700", cls="mono"))
        el.append(txt(ox + 8, 115, "y", size=9.2, color=INK, weight="700", cls="mono"))

        # Smooth curve E
        el.append(f'<path d="{path_from_pts(curve_full)}" fill="none" stroke="{GREEN}" stroke-width="2.7"/>')

        # Secondary static guide: Tangent doubling at Q(1,2) -> D'(-1,4) -> 2Q(-1,-4)
        el.append(f'<line x1="{tan_start[0]:.1f}" y1="{tan_start[1]:.1f}" x2="{tan_end[0]:.1f}" y2="{tan_end[1]:.1f}" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="5 3"/>')
        el.append(f'<line x1="{dp_svg[0]:.1f}" y1="{dp_svg[1]:.1f}" x2="{q2_svg[0]:.1f}" y2="{q2_svg[1]:.1f}" stroke="{PURPLE}" stroke-width="1.4" stroke-dasharray="3 3"/>')

        # Primary static base + animated highlight for Chord Addition P(-3,-2) + Q(1,2) -> R'(3,4) -> P+Q(3,-4)
        el.append(f'<line x1="{ch_start[0]:.1f}" y1="{ch_start[1]:.1f}" x2="{ch_end[0]:.1f}" y2="{ch_end[1]:.1f}" stroke="#93c5fd" stroke-width="1.6"/>')
        el.append(f'<line class="ec-ray" x1="{p_svg[0]:.1f}" y1="{p_svg[1]:.1f}" x2="{rp_svg[0]:.1f}" y2="{rp_svg[1]:.1f}" stroke="{BLUE}" stroke-width="2.9"/>')
        el.append(f'<line x1="{rp_svg[0]:.1f}" y1="{rp_svg[1]:.1f}" x2="{rsum_svg[0]:.1f}" y2="{rsum_svg[1]:.1f}" stroke="#fed7aa" stroke-width="1.6" stroke-dasharray="4 3"/>')
        el.append(f'<line class="ec-flip" x1="{rp_svg[0]:.1f}" y1="{rp_svg[1]:.1f}" x2="{rsum_svg[0]:.1f}" y2="{rsum_svg[1] - 5:.1f}" stroke="{ORANGE}" stroke-width="2.6" marker-end="url(#arr-orange)"/>')

        # Plot key integer points and crisp haloed non-overlapping labels
        pts_annot = [
            (p_svg, BLUE, "P(-3, -2)", 10, 16, "start"),
            (q_svg, BLUE, "Q(1, 2)", 10, 14, "start"),
            (rp_svg, "#475569", "R'(3, 4)", -9, -8, "end"),
            (dp_svg, PURPLE, "D'(-1, 4)", -9, -8, "end"),
            (q2_svg, PURPLE, "2Q(-1, -4)", -9, 15, "end"),
        ]
        for (px, py), col_p, lbl_p, dx_l, dy_l, anc_l in pts_annot:
            el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.3" fill="{col_p}" stroke="#ffffff" stroke-width="1.3"/>')
            el.append(txt(px + dx_l, py + dy_l, lbl_p, size=9.1, color=col_p, anchor=anc_l, weight="700", halo=True, cls="mono"))

        # Result point P+Q(3,-4) with gentle final pulse highlight
        el.append(f'<circle class="ec-pulse" cx="{rsum_svg[0]:.1f}" cy="{rsum_svg[1]:.1f}" r="8.5" fill="{ORANGE_SOFT}" stroke="{ORANGE}" stroke-width="1.5"/>')
        el.append(f'<circle cx="{rsum_svg[0]:.1f}" cy="{rsum_svg[1]:.1f}" r="4.8" fill="{ORANGE}" stroke="#ffffff" stroke-width="1.3"/>')
        el.append(txt(rsum_svg[0] - 11, rsum_svg[1] + 4, "P+Q = (3, -4)", size=9.5, color=ORANGE, anchor="end", weight="700", halo=True, cls="mono"))

        # Bottom two-line note inside Left Card (fits cleanly inside w=418)
        el.append(txt(30, 443, "• 蓝实线（割线相加）：过 P, Q 连 y=x+1 交 R'(3,4)，沿 x 轴翻折得 P+Q=(3,-4)", size=8.5, color=BODY))
        el.append(txt(30, 459, "• 紫虚线（切线倍点）：过 Q 作切线 y=−x+3 交 D'(-1,4)，翻折得 2Q=(-1,-4)", size=8.5, color=MUTED))

        # Right card: Torus secret of Associativity + Singular Delta=0 counterexamples
        el.append(card(450, 66, 292, 404))
        el.append(badge(464, 78, "② 两大灵魂追问：为什么要翻折？结合律怎证？", fill=ORANGE_SOFT, fg=ORANGE, w=264, h=22, size=10.0))

        el.append(card(464, 108, 264, 182, rx=8, fill=SLATE_SOFT, stroke=BORDER))
        el.append(txt(476, 127, "复环面视角一秒看穿（免去 50 行死算！）：", size=9.6, color=INK, weight="700"))
        el.append(txt(476, 146, "1. 直线 y = sx + d 代入 (℘(z), ℘'(z))，在格点", size=8.9, color=BODY))
        el.append(txt(476, 163, "   0 处有 3 阶极点，故三交点参数必满足：", size=8.9, color=BODY))
        el.append(txt(596, 183, "z_P + z_Q + z_R' ≡ 0 (mod Λ)", size=9.3, color=BLUE, anchor="middle", weight="700", cls="mono"))
        el.append(txt(476, 203, "2. 所以第三交点 R' 对应的是 −(z_P + z_Q)！", size=8.9, color=ORANGE, weight="700"))
        el.append(txt(476, 221, "   因 ℘(-z)=℘(z) 偶、℘'(-z)=-℘'(z) 奇，", size=8.9, color=BODY))
        el.append(txt(476, 239, "   沿 x 轴上下翻折变号，恰好还原 z_P + z_Q！", size=8.9, color=ORANGE, weight="700"))
        el.append(txt(476, 259, "3. 环面上普通复数加法天然满足结合律，故", size=8.9, color=BODY))
        el.append(txt(476, 276, "   (P+Q)+S = P+(Q+S) 不证自明（零元为 O）！", size=8.9, color=GREEN, weight="700"))

        # Bottom sub-box: Forbidden Delta = 0 singular curves (Cusp & Node)
        el.append(card(464, 298, 264, 158, rx=8, fill="#fef2f2", stroke="#fecaca"))
        el.append(txt(476, 318, "红线禁区：为什么必须要求判别式 Δ ≠ 0？", size=9.6, color="#b91c1c", weight="700"))
        el.append(txt(476, 336, "一旦 4a³ + 27b² = 0，曲线出现奇点，群律崩塌：", size=8.9, color=BODY))

        # Mini plot 1: Cusp y^2 = x^3 around (528, 392)
        c1x, c1y = 514.0, 390.0
        cusp_up = [(c1x + (t ** 2) * 24.0, c1y - (t ** 3) * 20.0) for t in [i / 20.0 for i in range(26)]]
        cusp_lo = [(c1x + (t ** 2) * 24.0, c1y + (t ** 3) * 20.0) for t in [i / 20.0 for i in range(26)]]
        el.append(f'<line x1="484" y1="{c1y}" x2="568" y2="{c1y}" stroke="#cbd5e1" stroke-width="1.0"/>')
        el.append(f'<path d="{path_from_pts(list(reversed(cusp_lo)) + cusp_up[1:])}" fill="none" stroke="#dc2626" stroke-width="2.1"/>')
        el.append(f'<circle cx="{c1x}" cy="{c1y}" r="3.5" fill="#dc2626"/>')
        el.append(txt(526, 434, "尖点 y² = x³", size=8.8, color="#b91c1c", anchor="middle", weight="700", cls="mono"))
        el.append(txt(526, 448, "(0,0) 切线退化", size=8.3, color=MUTED, anchor="middle"))

        # Mini plot 2: Self-intersecting node y^2 = (x-1)^2 (x+2) -> x(t)=t^2-2, y(t)=t(t^2-3) around (654, 390)
        c2x, c2y = 656.0, 390.0
        node_pts = []
        for i in range(-28, 29):
            tv = i * 2.05 / 28.0
            xv = tv * tv - 2.0
            yv = tv * (tv * tv - 3.0)
            node_pts.append((c2x + xv * 14.0, c2y - yv * 9.5))
        el.append(f'<line x1="612" y1="{c2y}" x2="712" y2="{c2y}" stroke="#cbd5e1" stroke-width="1.0"/>')
        el.append(f'<path d="{path_from_pts(node_pts)}" fill="none" stroke="#dc2626" stroke-width="2.1"/>')
        nx_s = c2x + 1.0 * 14.0
        el.append(f'<circle cx="{nx_s:.1f}" cy="{c2y}" r="3.5" fill="#dc2626"/>')
        el.append(txt(662, 434, "自交结点 Δ=0", size=8.8, color="#b91c1c", anchor="middle", weight="700"))
        el.append(txt(662, 448, "两条切线打架", size=8.3, color=MUTED, anchor="middle"))

        svg = figure(
            484,
            "椭圆曲线y²=x³-7x+10上的弦切加法动画、复环面结合律证明与奇异三次曲线反例",
            "左图在精确光滑曲线y²=x³-7x+10上演绎P(-3,-2)与Q(1,2)连线交R'(3,4)后沿x轴翻折得P+Q=(3,-4)及切线倍点2Q=(-1,-4)的单次动画；右图用复环面z_P+z_Q+z_R'≡0解释翻折与结合律，并给出Δ=0尖点与自交结点两个退化反例。",
            el,
            extra_css=anim_css,
            extra_defs=EXTRA_ARR,
        )
        write_svg(TOPIC, "chord-and-tangent-group-law-anim.svg", svg)

    # ------------------------------------------------------------------
    # Figure 5: Modern Twin Titans — Finite-Field ECC & Fermat's Last Theorem
    # ------------------------------------------------------------------
    def build_fig5_ecc_and_fermat():
        # Exact calculation on E(F_17): y^2 = x^3 + 2x + 2 (mod 17)
        p_mod = 17
        a_f, b_f = 2, 2
        assert (4 * (a_f ** 3) + 27 * (b_f ** 2)) % p_mod != 0

        f17_pts = []
        for x in range(p_mod):
            rhs = (x ** 3 + a_f * x + b_f) % p_mod
            for y in range(p_mod):
                if (y * y) % p_mod == rhs:
                    f17_pts.append((x, y))
        # Plus point at infinity O -> total 19 points (prime cyclic group!)
        assert len(f17_pts) == 18

        def ec_add_mod(P1, P2):
            if P1 is None:
                return P2
            if P2 is None:
                return P1
            x1, y1 = P1
            x2, y2 = P2
            if x1 == x2 and (y1 + y2) % p_mod == 0:
                return None
            if P1 == P2:
                lam = ((3 * x1 * x1 + a_f) * pow(2 * y1, -1, p_mod)) % p_mod
            else:
                lam = ((y2 - y1) * pow(x2 - x1, -1, p_mod)) % p_mod
            x3 = (lam * lam - x1 - x2) % p_mod
            y3 = (lam * (x1 - x3) - y1) % p_mod
            return (x3, y3)

        G = (5, 1)
        assert G in f17_pts
        multiples = {}
        cur = None
        for k in range(1, 20):
            cur = ec_add_mod(cur, G)
            multiples[k] = cur
        assert multiples[1] == (5, 1)
        assert multiples[2] == (6, 3)
        assert multiples[3] == (10, 6)
        assert multiples[7] == (0, 6)
        assert multiples[19] is None  # Exact prime order n = 19!

        el = []
        el += header(
            "从终结 358 年费马大定理到守护每一次手机支付：椭圆曲线的两大现代王炸",
            "把连续实数换成模素数有限域 F_p 造出密码学单向陷门；把不定方程塞进椭圆曲线一举攻克数论珠峰",
        )

        # Left card: Finite-Field Elliptic Curve E(F_17) & ECC Trapdoor
        el.append(card(18, 66, 376, 392))
        el.append(badge(32, 78, "① 现代密码学基石：有限域离散点云 E(F₁₇)", fill=BLUE_SOFT, fg=BLUE, w=274, h=22, size=10.3))
        el.append(txt(32, 113, "y² ≡ x³ + 2x + 2 (mod 17)：共 18 个有限格点 + O = 19 阶素循环群", size=9.0, color=MUTED))

        gx0, gy0 = 56.0, 326.0
        step_g = 12.2

        def mf(xv, yv):
            return (gx0 + xv * step_g, gy0 - yv * step_g)

        # Grid frame [0..16] x [0..16]
        el.append(f'<rect x="{gx0 - 6:.1f}" y="{gy0 - 16 * step_g - 6:.1f}" width="{16 * step_g + 12:.1f}" height="{16 * step_g + 12:.1f}" rx="4" fill="#f8fafc" stroke="{BORDER}"/>')
        for t_v in range(0, 17, 4):
            xx, _ = mf(t_v, 0)
            _, yy = mf(0, t_v)
            el.append(f'<line x1="{xx:.1f}" y1="{gy0 - 16 * step_g}" x2="{xx:.1f}" y2="{gy0}" stroke="{HAIRLINE}" stroke-width="0.7"/>')
            el.append(f'<line x1="{gx0}" y1="{yy:.1f}" x2="{gx0 + 16 * step_g}" y2="{yy:.1f}" stroke="{HAIRLINE}" stroke-width="0.7"/>')
            el.append(txt(xx, gy0 + 14, str(t_v), size=8.0, color=MUTED, anchor="middle", cls="mono"))
            el.append(txt(gx0 - 8, yy + 3, str(t_v), size=8.0, color=MUTED, anchor="end", cls="mono"))

        # Symmetry axis y = 8.5 (since (-y)^2 = (17-y)^2 mod 17!)
        _, y_sym = mf(0, 8.5)
        el.append(f'<line x1="{gx0}" y1="{y_sym:.1f}" x2="{gx0 + 16 * step_g}" y2="{y_sym:.1f}" stroke="{PURPLE}" stroke-width="1.0" stroke-dasharray="4 3"/>')

        # Hop arrows G(5,1) -> 2G(6,3) -> 3G(10,6) -> ... -> 7G(0,6)
        hop_chain = [multiples[1], multiples[2], multiples[3], multiples[4]]
        for i in range(len(hop_chain) - 1):
            p1s = mf(*hop_chain[i])
            p2s = mf(*hop_chain[i + 1])
            el.append(f'<line x1="{p1s[0]:.1f}" y1="{p1s[1]:.1f}" x2="{p2s[0]:.1f}" y2="{p2s[1]:.1f}" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="3 2" marker-end="url(#arr-orange)"/>')

        # Plot all 18 points of E(F_17)
        special_k = {multiples[1]: ("G", BLUE), multiples[2]: ("2G", ORANGE), multiples[3]: ("3G", ORANGE), multiples[7]: ("7G", GREEN)}
        for pt in f17_pts:
            px, py = mf(*pt)
            if pt in special_k:
                lbl_k, col_k = special_k[pt]
                el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.3" fill="{col_k}" stroke="#ffffff" stroke-width="1.2"/>')
                dx_k = 7 if pt[0] < 13 else -7
                anc_k = "start" if pt[0] < 13 else "end"
                el.append(txt(px + dx_k, py - 4, lbl_k, size=8.8, color=col_k, anchor=anc_k, weight="700", cls="mono"))
            else:
                el.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.1" fill="#475569"/>')

        # Right side mini-column inside Left Card (x=266..382)
        el.append(txt(268, 140, "对称轴 y = 8.5", size=8.8, color=PURPLE, weight="700"))
        el.append(txt(268, 156, "(y 与 17−y 配对)", size=8.4, color=MUTED))
        el.append(txt(268, 184, "倍点跳蛙链：", size=9.0, color=INK, weight="700"))
        el.append(txt(268, 202, "1G = (5, 1)", size=8.6, color=BLUE, weight="700", cls="mono"))
        el.append(txt(268, 219, "2G = (6, 3)", size=8.6, color=ORANGE, cls="mono"))
        el.append(txt(268, 236, "3G = (10, 6)", size=8.6, color=ORANGE, cls="mono"))
        el.append(txt(268, 253, "4G = (3, 1)", size=8.6, color=BODY, cls="mono"))
        el.append(txt(268, 270, "7G = (0, 6)", size=8.6, color=GREEN, weight="700", cls="mono"))
        el.append(txt(268, 287, "19G = O (回零!)", size=8.6, color="#b91c1c", weight="700", cls="mono"))

        # ECC Trapdoor summary box at bottom of Left Card
        el.append(card(32, 350, 348, 96, rx=8, fill=BLUE_SOFT, stroke="#bfdbfe"))
        el.append(txt(44, 370, "椭圆曲线离散对数单向陷门（HTTPS / TLS / 比特币基石）：", size=9.4, color=BLUE, weight="700"))
        el.append(txt(44, 389, "• 正算极快：已知私钥 k 算公钥 Q=kG，靠“倍点+相加”256 位仅需毫秒；", size=8.9, color=BODY))
        el.append(txt(44, 408, "• 反推绝望：已知 G 和散乱落点 Q 反猜跳了几步 k，经典计算机束手无策；", size=8.9, color=BODY))
        el.append(txt(44, 427, "• 钥匙瘦身 12 倍：256 位 ECC 安全强度 ≈ 3072 位 RSA（NIST 标准）！", size=8.9, color=ORANGE, weight="700"))

        # Right card: Proof chain of Fermat's Last Theorem (Frey -> Ribet -> Wiles)
        el.append(card(404, 66, 338, 392))
        el.append(badge(416, 78, "② 攻克数论珠峰：椭圆曲线智破费马大定理", fill=PURPLE_SOFT, fg=PURPLE, w=278, h=22, size=10.3))

        steps_flt = [
            (
                114, "#fef2f2", "#fecaca", "#b91c1c",
                "第 1 步｜弗雷构造“怪物曲线”（Frey, 1984–1985）",
                "假设费马大定理有反例 Aᵖ + Bᵖ = Cᵖ (素数 p ≥ 5)，",
                "造弗雷曲线 y² = x(x−Aᵖ)(x+Bᵖ)，判别式竟是 2p 次幂！",
            ),
            (
                200, ORANGE_SOFT, "#fed7aa", ORANGE,
                "第 2 步｜里贝特定理断后路（Ribet, 1986）",
                "严格证出塞尔 ε 猜想：这头“弗雷曲线”扭曲到极点，",
                "绝不可能是模形式化身（必然违反谷山—志村猜想）！",
            ),
            (
                286, BLUE_SOFT, "#bfdbfe", BLUE,
                "第 3 步｜怀尔斯七年铸剑（Wiles & Taylor, 1994–1995）",
                "安德鲁·怀尔斯面壁七年并携泰勒补齐最后一环，",
                "证出半稳定有理椭圆曲线 100% 模块化（谷山—志村成立）！",
            ),
            (
                372, GREEN_SOFT, "#bbf7d0", GREEN,
                "第 4 步｜绝杀归谬（悬置 358 年难题终结！）",
                "既必须模块化、又绝不可能模块化 ⇒ 弗雷曲线不存在",
                "⇒ Aⁿ + Bⁿ = Cⁿ (n ≥ 3) 无正整数解！椭圆曲线一锤定音。",
            ),
        ]

        for y_s, bg_s, bd_s, fg_s, t_head, ln1, ln2 in steps_flt:
            el.append(card(416, y_s, 314, 72, rx=8, fill=bg_s, stroke=bd_s))
            el.append(txt(427, y_s + 20, t_head, size=9.4, color=fg_s, weight="700"))
            el.append(txt(427, y_s + 40, ln1, size=8.8, color=BODY))
            el.append(txt(427, y_s + 58, ln2, size=8.8, color=INK, weight="600"))

        for y_arr in [186, 272, 358]:
            el.append(f'<line x1="573" y1="{y_arr}" x2="573" y2="{y_arr + 12}" stroke="{INK}" stroke-width="1.8" marker-end="url(#arr-ink)"/>')

        svg = figure(
            472,
            "有限域椭圆曲线密码学E(F17)离散点云与费马大定理弗雷-里贝特-怀尔斯四步绝杀链",
            "左图精确计算模17有限域上椭圆曲线y²≡x³+2x+2的全部18个离散格点及生成元G=(5,1)倍点跳变，解释ECC离散对数单向陷门为何以256位密钥匹敌3072位RSA；右图展示弗雷曲线、里贝特定理与怀尔斯模性定理终结费马大定理的四步逻辑链。",
            el,
            extra_defs=EXTRA_ARR,
        )
        write_svg(TOPIC, "ecc-finite-field-and-fermat.svg", svg)

    build_fig1_inversion()
    build_fig2_race_timeline()
    build_fig3_lattice_to_torus()
    build_fig4_group_law_anim()
    build_fig5_ecc_and_fermat()






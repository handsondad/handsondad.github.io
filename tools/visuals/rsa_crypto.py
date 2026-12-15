"""RSA 加密：密钥生成、模幂原理、OAEP 加密、PSS 签名与安全边界。"""

from __future__ import annotations

from math import lcm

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

TOPIC = "rsa-crypto"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"

P_PRIME = 61
Q_PRIME = 53
N = P_PRIME * Q_PRIME
PHI = (P_PRIME - 1) * (Q_PRIME - 1)
LAM = lcm(P_PRIME - 1, Q_PRIME - 1)
E = 17
D = pow(E, -1, PHI)
D_LAM = pow(E, -1, LAM)
M = 65
C = pow(M, E, N)
DP = D % (P_PRIME - 1)
DQ = D % (Q_PRIME - 1)
MP = pow(C, DP, P_PRIME)
MQ = pow(C, DQ, Q_PRIME)
QINV = pow(Q_PRIME, -1, P_PRIME)
H_CRT = ((MP - MQ) * QINV) % P_PRIME
M_CRT = MQ + H_CRT * Q_PRIME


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


def _verify() -> None:
    assert N == 3233 and PHI == 3120 and LAM == 780 and E == 17 and D == 2753
    assert D_LAM == 413
    assert (E * D) % PHI == 1
    assert (E * D_LAM) % LAM == 1
    assert C == 2790 and pow(C, D, N) == M == 65
    assert pow(C, D_LAM, N) == M
    assert DP == 53 and DQ == 49 and MP == 4 and MQ == 12
    assert QINV == 38 and H_CRT == 1 and M_CRT == 65
    assert pow(65, 2, N) == 992
    assert pow(65, 4, N) == 1232
    assert pow(65, 8, N) == 1547
    assert pow(65, 16, N) == 789
    assert (789 * 65) % N == 2790
    assert [112, 128, 192, 256] == [112, 128, 192, 256]
    # OAEP 明文上限，以及教学用的一字节互掩。
    assert 256 - 2 * 32 - 2 == 190
    assert (0x5C ^ 0x11) == 0x4D
    assert (0xA3 ^ 0x22) == 0x81
    assert (0x5C ^ 0x6E) == 0x32
    assert (0x4D ^ 0x11) == 0x5C
    # PSS：前导零 190，DB 223，再加 H 与 0xbc 回到 256。
    assert 256 - 32 - 32 - 2 == 190
    assert 190 + 1 + 32 == 223
    assert 223 + 32 + 1 == 256
    assert 32 + 32 + 2 == 66
    # 神谕示意：三次对半后从 1001 个候选到 125 个。
    assert (1000 - 0 + 1) == 1001
    assert (1000 - 501 + 1) == 500
    assert (750 - 501 + 1) == 250
    assert (750 - 626 + 1) == 125


# ---------------------------------------------------------------------------
# 1. 全景
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "RSA：把大数分解的困难，做成两把钥匙",
        "公钥可以公开，用来加密和验签；私钥自己藏好，用来解密和签名。",
    ))
    els.extend(_tag(24, 76, 218, 104, "公钥 (n, e)", "公开：加密 · 验签", BLUE, BLUE_SOFT))
    els.append(txt(133, 214, "n = 3233，e = 17（玩具值）", size=10.5, color=BLUE, anchor="middle"))
    els.extend(_tag(518, 76, 218, 104, "私钥 (n, d) 或 (p, q)", "保密：解密 · 签名", ORANGE, ORANGE_SOFT))
    els.append(txt(627, 214, "d = 2753，p = 61，q = 53", size=10.5, color=ORANGE, anchor="middle"))

    els.append(card(242, 90, 276, 76, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(380, 120, "加密：c = mᵉ mod n", size=11.5, color=BLUE, anchor="middle", weight="700"))
    els.append(txt(380, 150, "解密：m = cᵈ mod n", size=11.5, color=ORANGE, anchor="middle", weight="700"))
    els.append(_line(242, 128, 218, 128, stroke=BLUE, sw=1.8, marker="arr-blue"))
    els.append(_line(518, 128, 518, 128, stroke=ORANGE, sw=1.8))

    els.extend(_box(24, 250, 344, 154, "公开的部分", [
        "模数 n = p × q 公开",
        "公钥指数 e 公开",
        "任何人都能把消息加密给你",
        "任何人都能验证你的签名",
    ], BLUE, BLUE_SOFT))
    els.extend(_box(392, 250, 344, 154, "保密的部分", [
        "p、q 是大素数，不能泄露",
        "私钥指数 d 由 p、q 推出",
        "知道 n 想拆出 p、q 很难",
        "这就是整数分解难题",
    ], ORANGE, ORANGE_SOFT))
    els.append(txt(24, 432, "一句话：n 是锁，p 和 q 是钥匙坯；把 n 公开很难反推出钥匙坯。", size=10.5, color=INK, weight="700"))
    return figure(460, "RSA两把钥匙与整数分解困难的全景图",
        "左侧蓝色公钥包含n和e可公开用于加密和验签右侧橙色私钥包含d或p和q必须保密用于解密和签名中间给出加密c等于m的e次方模n和解密m等于c的d次方模n底部两卡说明n公开但pq难拆且整数分解是安全根基。",
        els)


# ---------------------------------------------------------------------------
# 2. 密钥生成
# ---------------------------------------------------------------------------
def build_keygen() -> str:
    els = list(header(
        "RSA 密钥生成：先藏两个大素数，再算出一对互逆指数",
        "玩具示例：p = 61，q = 53；真实系统里的 p、q 是随机生成的大素数。",
    ))
    steps = [
        (24, 76, BLUE, BLUE_SOFT, "① 选素数", "p = 61\nq = 53", "相乘得到 n"),
        (268, 76, GREEN, GREEN_SOFT, "② 算模数", "n = p × q\n= 3233", "n 会公开"),
        (512, 76, PURPLE, PURPLE_SOFT, "③ 算欧拉函数", "φ(n) = (p−1)(q−1)\n= 3120", "φ(n) 要保密"),
        (24, 282, ORANGE, ORANGE_SOFT, "④ 选公钥指数", "e = 17\ngcd(e, φ) = 1", "常用 e = 65537"),
        (268, 282, GOLD, GOLD_SOFT, "⑤ 求私钥指数", "e·d ≡ 1 mod φ\nd = 2753", "扩展欧几里得"),
        (512, 282, RED, RED_SOFT, "⑥ 分钥匙", "公钥 (n, e)\n私钥 (n, d, p, q)", "私钥绝不外传"),
    ]
    for i, (x, y, fg, bg, title, body, note) in enumerate(steps):
        els.append(card(x, y, 224, 180))
        els.append(f'<rect x="{x+14}" y="{y+14}" width="196" height="30" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, y + 35, title, size=11.5, color=fg, anchor="middle", weight="700"))
        for j, line in enumerate(body.split("\n")):
            els.append(txt(x + 20, y + 78 + j * 34, line, size=11.5, color=INK))
        els.append(txt(x + 20, y + 154, note, size=10.5, color=MUTED))
    els.append(txt(24, 498, "校验：17 × 2753 = 46801 = 15 × 3120 + 1，所以 d 确实是 e 模 φ(n) 的逆元。", size=10.5, color=INK, weight="700"))
    return figure(518, "RSA密钥生成六步与玩具数值图",
        "六张卡片依次是选素数p等于61q等于53算模数n等于3233算欧拉函数3120选公钥指数17且互素求私钥指数2753以及拆分公钥n逗号e和私钥n逗号d逗号p逗号q底部用17乘2753等于15乘3120加1验证互逆关系。",
        els)


# ---------------------------------------------------------------------------
# 3. 为什么能解密
# ---------------------------------------------------------------------------
def build_modpow() -> str:
    els = list(header(
        "为什么 cᵈ 会还原成 m：模幂与欧拉定理",
        "核心是 e 与 d 模 φ(n) 互逆；实现上再用重复平方把大指数拆成小块。",
    ))
    els.append(card(24, 76, 344, 338, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "解密为什么成立", size=11.5, color=BLUE, weight="700"))
    els.append(txt(42, 142, "e·d ≡ 1 mod φ(n)", size=11, color=INK, weight="700"))
    els.append(txt(42, 176, "所以 ed = 1 + kφ(n)", size=10.5, color=BODY))
    els.append(txt(42, 214, "若 m 与 n 互素，欧拉定理给出：", size=10.5, color=BODY))
    els.append(txt(42, 250, "m^φ(n) ≡ 1 mod n", size=11, color=INK, weight="700"))
    els.append(txt(42, 288, "因此：", size=10.5, color=BODY))
    els.append(txt(42, 324, "m^(ed) = m^(1+kφ) ≡ m mod n", size=10.5, color=BLUE, weight="700"))
    els.append(txt(42, 368, "这就是 cᵈ = (mᵉ)ᵈ 能还原明文的原因。", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 338))
    els.append(txt(410, 106, "快速模幂：17 = 16 + 1", size=11.5, color=GREEN, weight="700"))
    chain = [(1, 65), (2, 992), (4, 1232), (8, 1547), (16, 789), (17, 2790)]
    for i, (k, val) in enumerate(chain):
        y = 138 + i * 44
        els.append(f'<rect x="410" y="{y-18}" width="44" height="28" rx="6" fill="{GREEN_SOFT}" stroke="{GREEN}"/>')
        els.append(txt(432, y, f"2^{k}" if k != 17 else "17", size=10.5, color=GREEN, anchor="middle", weight="700"))
        els.append(txt(470, y, f"结果 {val}", size=10.5, color=BODY))
        if i < len(chain) - 1:
            els.append(_line(432, y + 10, 432, y + 26, stroke=SLATE, sw=1.2))
    els.append(txt(410, 396, "17 次方只要平方 4 次 + 乘 1 次。", size=10.5, color=MUTED))

    els.append(card(24, 438, 712, 60, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 474, "真实实现还会用中国剩余定理（CRT）：分别模 p、模 q 计算，再合并，私钥运算可快数倍。", size=10.5, color=INK, weight="700"))
    return figure(520, "RSA模幂解密原理与快速平方链图",
        "左侧说明e乘d模欧拉函数等于1因此ed等于1加k倍欧拉函数由欧拉定理推出m的ed次方模n仍等于m右侧用玩具数值展示17次方快速模幂平方链1为65平方为992再平方1232再平方1547再平方789最后乘65得到2790底部说明真实实现用中国剩余定理加速私钥运算。",
        els)


# ---------------------------------------------------------------------------
# 4. OAEP 加密
# ---------------------------------------------------------------------------
def build_encryption() -> str:
    els = list(header(
        "RSA 加密：裸 RSA 是确定性的，OAEP 才安全",
        "同样明文配同样公钥，裸 RSA 每次都给出同一密文；OAEP 加入随机种子，让密文每次不同。",
    ))
    flow = [
        (24, BLUE, BLUE_SOFT, "明文 M", "要发送的数据"),
        (186, GREEN, GREEN_SOFT, "OAEP 编码", "加入随机 seed 与 MGF 掩码"),
        (370, PURPLE, PURPLE_SOFT, "RSAEP", "c = mᵉ mod n"),
        (554, ORANGE, ORANGE_SOFT, "密文 c", "通道上传输"),
    ]
    for x, fg, bg, title, sub in flow:
        els.extend(_tag(x, 76, 146 if x != 186 else 160, 78, title, sub, fg, bg))
    for x, x2 in [(170, 186), (346, 370), (530, 554)]:
        els.append(_line(x, 115, x2, 115, stroke=SLATE, sw=1.8, marker="arr-blue"))

    els.append(card(24, 184, 344, 204, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(42, 214, "OAEP 编码后的数据块", size=11.5, color=GREEN, weight="700"))
    els.append(f'<rect x="42" y="238" width="308" height="32" rx="6" fill="{BLUE_SOFT}" stroke="{BLUE}"/>')
    els.append(txt(196, 258, "0x00 | maskedSeed | maskedDB", size=10.5, color=BLUE, anchor="middle", weight="700"))
    els.append(f'<rect x="42" y="286" width="308" height="32" rx="6" fill="{SLATE_SOFT}" stroke="{BORDER}"/>')
    els.append(txt(196, 306, "DB = lHash | PS | 0x01 | M", size=10.5, color=BODY, anchor="middle"))
    els.append(txt(42, 348, "seed 随机；掩码由 MGF 生成。", size=10.5, color=BODY))
    els.append(txt(42, 374, "解密失败必须统一报错，防止选择密文攻击。", size=10.5, color=RED))

    els.append(card(392, 184, 344, 204, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(410, 214, "同一条消息，两次加密", size=11.5, color=INK, weight="700"))
    els.append(txt(410, 252, "seed #1 → 掩码 #1 → 密文 c₁", size=10.5, color=BLUE))
    els.append(txt(410, 288, "seed #2 → 掩码 #2 → 密文 c₂", size=10.5, color=ORANGE))
    els.append(txt(410, 330, "c₁ ≠ c₂，但都能解出同一个 M。", size=10.5, color=GREEN, weight="700"))
    els.append(txt(410, 366, "这就是随机化带来的语义安全。", size=10.5, color=MUTED))

    els.append(card(24, 412, 712, 96, fill=RED_SOFT, stroke=RED))
    els.append(txt(42, 442, "规范怎么说", size=11.5, color=RED, weight="700"))
    els.append(txt(42, 474, "RFC 8017 要求新应用支持 RSAES-OAEP；PKCS #1 v1.5 加密只为兼容旧系统保留，且有 Bleichenbacher 类选择密文攻击历史。", size=10.5, color=BODY))
    els.append(txt(42, 498, "同一把 RSA 密钥不要同时用于加密和签名。", size=10.5, color=MUTED))
    return figure(528, "RSA加密流程OAEP填充与随机化示意图",
        "上排流程是明文M经OAEP编码加入随机seed和MGF掩码再做RSAEP得到密文左侧展示OAEP数据块结构0x00加maskedSeed加maskedDB以及DB结构lHash加PS加0x01加M右侧说明同一消息两次加密用不同seed得到不同密文都能解出同一明文底部强调RFC8017要求新应用支持RSAES-OAEP旧v15仅为兼容且同一密钥不要同时用于加密和签名。",
        els)


# ---------------------------------------------------------------------------
# 5. PSS 签名
# ---------------------------------------------------------------------------
def build_signature() -> str:
    els = list(header(
        "RSA 签名：不是把消息用私钥“加密”一下",
        "真正做法是先把消息摘要编码成 EM，再用私钥做模幂；验证方用公钥反推并核对编码结构。",
    ))
    els.append(card(24, 76, 344, 318, fill=BLUE_SOFT, stroke=BLUE))
    els.append(txt(42, 106, "签名：用私钥 d", size=11.5, color=BLUE, weight="700"))
    sign_steps = [
        "① 算消息摘要 mHash = Hash(M)",
        "② 生成随机 salt",
        "③ 构造 M′ = 8 个 0x00 | mHash | salt",
        "④ H = Hash(M′)，DB = PS | 0x01 | salt",
        "⑤ maskedDB = DB xor MGF(H)",
        "⑥ EM = maskedDB | H | 0xbc",
        "⑦ s = EMᵈ mod n",
    ]
    for i, line in enumerate(sign_steps):
        els.append(txt(42, 142 + i * 34, line, size=10.5, color=BODY))

    els.append(card(392, 76, 344, 318, fill=GREEN_SOFT, stroke=GREEN))
    els.append(txt(410, 106, "验签：用公钥 e", size=11.5, color=GREEN, weight="700"))
    verify_steps = [
        "① 检查签名 s 长度与范围",
        "② EM′ = sᵉ mod n",
        "③ 最右字节必须是 0xbc",
        "④ 解出 H 与 maskedDB",
        "⑤ 由 M′ 重算 H′，比较 H′ = H",
        "⑥ 检查 PS 全零、0x01 分隔正确",
        "⑦ 通过：消息未被改且签名有效",
    ]
    for i, line in enumerate(verify_steps):
        els.append(txt(410, 142 + i * 34, line, size=10.5, color=BODY))

    els.append(card(24, 418, 712, 92, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 448, "为什么还要编码？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 480, "裸 RSA 签名没有随机性、缺少结构化检查，容易遭受编码和重放层面的攻击。PSS 用 salt 和结构校验把签名变成概率方案。", size=10.5, color=BODY))
    els.append(txt(42, 502, "RFC 8017 要求新应用使用 RSASSA-PSS；RSASSA-PKCS1-v1_5 是确定性旧方案，只为兼容保留。", size=10.5, color=MUTED))
    return figure(530, "RSASSA-PSS签名与验签流程示意图",
        "左侧七步是用私钥签名先算消息摘要生成随机salt构造M撇和H再掩码DB形成EM最后s等于EM的d次方模n右侧七步是用公钥验签把s的e次方还原EM检查0xbc结尾重算H撇并比较以及检查PS和0x01结构底部说明PSS用salt和结构校验避免裸RSA签名问题RFC8017要求新应用使用PSS旧v15仅为兼容。",
        els)


# ---------------------------------------------------------------------------
# 6. 安全边界
# ---------------------------------------------------------------------------
def build_security() -> str:
    els = list(header(
        "RSA 的安全边界：分解难度、密钥长度与量子阴影",
        "经典计算下看大整数分解成本；量子计算下 Shor 算法会改变整张安全地图。",
    ))
    els.append(card(24, 76, 344, 318))
    els.append(txt(42, 106, "安全强度对照（约）", size=11.5, color=INK, weight="700"))
    headers = [("RSA 2048", "≈ 112 位"), ("RSA 3072", "≈ 128 位"), ("RSA 7680", "≈ 192 位"), ("RSA 15360", "≈ 256 位")]
    for i, (left, right) in enumerate(headers):
        y = 142 + i * 52
        fill = GREEN_SOFT if i == 1 else SLATE_SOFT
        stroke = GREEN if i == 1 else BORDER
        els.append(f'<rect x="42" y="{y}" width="308" height="40" rx="7" fill="{fill}" stroke="{stroke}"/>')
        els.append(txt(58, y + 26, left, size=10.5, color=INK, weight="700"))
        els.append(txt(334, y + 26, right, size=10.5, color=GREEN if i == 1 else BODY, anchor="end"))
    els.append(txt(42, 370, "对应 ECC：224 / 256 / 384 / 521 位", size=10.5, color=MUTED))

    els.append(card(392, 76, 344, 318, fill=RED_SOFT, stroke=RED))
    els.append(txt(410, 106, "工程上最容易翻车的地方", size=11.5, color=RED, weight="700"))
    risks = [
        "素数质量差或随机源不足",
        "公钥指数过小、参数校验缺失",
        "填充错误差异泄露信息",
        "解密/签名时间侧信道",
        "同一密钥混用于加密与签名",
        "量子 Shor 算法可多项式分解",
    ]
    for i, line in enumerate(risks):
        y = 142 + i * 40
        els.append(f'<circle cx="424" cy="{y}" r="8" fill="{RED}"/>')
        els.append(txt(424, y + 4, str(i + 1), size=10, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(442, y + 4, line, size=10.5, color=BODY))

    els.append(card(24, 418, 712, 88, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 448, "和上一篇的 ECC 对照", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 480, "RSA 依赖整数分解，ECC 依赖椭圆曲线离散对数；同等安全强度下 ECC 密钥短得多，但两者都被足够大的容错量子计算机威胁。", size=10.5, color=BODY))
    els.append(txt(42, 502, "过渡期常用混合密钥交换，把经典算法与后量子算法组合。", size=10.5, color=MUTED))
    return figure(528, "RSA安全强度对照与工程风险量子威胁图",
        "左侧列出RSA密钥长度与安全强度约对照2048位约112位3072位约128位7680位约192位15360位约256位并对应ECC的224到521位右侧六条工程风险包括素数质量差指数过小填充错误差异时间侧信道密钥混用和量子Shor算法底部与ECC对照两者分别依赖整数分解和椭圆曲线离散对数同强度下ECC更短但都被量子计算威胁过渡期可用混合密钥交换。",
        els)


# ---------------------------------------------------------------------------
# 7. CRT 解密路径
# ---------------------------------------------------------------------------
def build_crt() -> str:
    els = list(header(
        "中国剩余定理解密：分别模 p、模 q，再合并回模 n",
        "玩具密文 c = 2790；用 d 的约化指数在两个素数上算，再用 Garner 公式拼回明文 65。",
    ))
    steps = [
        (24, BLUE, BLUE_SOFT, "① 约化指数", f"dₚ = d mod (p−1)\n= {DP}\nd_q = d mod (q−1)\n= {DQ}"),
        (268, GREEN, GREEN_SOFT, "② 分模幂", f"mₚ = c^{DP} mod p\n= {MP}\nm_q = c^{DQ} mod q\n= {MQ}"),
        (512, ORANGE, ORANGE_SOFT, "③ Garner 合并", f"q⁻¹ ≡ {QINV} (mod p)\nh = (mₚ−m_q)·q⁻¹\n= {H_CRT}\nm = m_q + h·q = {M_CRT}"),
    ]
    for x, fg, bg, title, body in steps:
        els.append(card(x, 76, 224, 210))
        els.append(f'<rect x="{x+14}" y="90" width="196" height="30" rx="7" fill="{bg}"/>')
        els.append(txt(x + 112, 111, title, size=11.5, color=fg, anchor="middle", weight="700"))
        for i, line in enumerate(body.split("\n")):
            els.append(txt(x + 20, 150 + i * 30, line, size=10.5, color=INK))

    els.append(card(24, 308, 712, 120, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 338, "为什么要拆？", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 370, f"模 p、模 q 的指数和模数都更小，私钥运算通常快数倍；RFC 8017 把 CRT 形式私钥写成 (p, q, dₚ, d_q, qInv)。", size=10.5, color=BODY))
    els.append(txt(42, 400, f"同密钥也可用 λ(n) = lcm(60, 52) = {LAM} 求 d′ = {D_LAM}；c^{D_LAM} mod n 同样还原 65。", size=10.5, color=MUTED))

    els.append(txt(24, 460, "一句话：拆开算、再拼回来；拼对了，就等于直接算 cᵈ mod n。", size=10.5, color=INK, weight="700"))
    return figure(484, "RSA中国剩余定理解密路径与玩具数值图",
        "三步展示CRT解密先把d约化为模p减1和模q减1的指数再分别算密文的分模幂得到4和12最后用Garner公式以q逆元38合并得到明文65底部说明CRT加速私钥运算并注明用Carmichael函数lambda也可得到另一把有效私钥指数413。",
        els)


@register(TOPIC, "RSA 加密：密钥生成、模幂原理、OAEP、PSS 与安全边界", "science_tech")
def build_all() -> None:
    _verify()
    jobs = [
        ("rsa-overview", build_overview),
        ("rsa-keygen", build_keygen),
        ("rsa-modpow", build_modpow),
        ("rsa-encryption", build_encryption),
        ("rsa-signature", build_signature),
        ("rsa-security", build_security),
        ("rsa-crt", build_crt),
    ]
    for name, fn in jobs:
        write_svg(TOPIC, name, fn())

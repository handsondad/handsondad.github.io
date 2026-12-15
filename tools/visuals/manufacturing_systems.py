"""制造业七大系统：ERP 中枢、PLM/CRM/SRM 上游协同、MES/WMS/QMS 下游执行、业务链与项目状态。"""

from __future__ import annotations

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

TOPIC = "manufacturing-systems"
RED = "#b42318"
RED_SOFT = "#fee9e7"
GOLD = "#b7791f"
GOLD_SOFT = "#fdf3dc"


def _line(x1, y1, x2, y2, stroke=SLATE, sw=1.6, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}/>'
    )


def _box(x, y, w, h, title, lines, fg, bg):
    els = [card(x, y, w, h)]
    els.append(f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="32" rx="7" fill="{bg}"/>')
    els.append(txt(x + w / 2, y + 37, title, size=11.5, color=fg, anchor="middle", weight="700"))
    for i, line in enumerate(lines):
        els.append(txt(x + 20, y + 74 + i * 30, line, size=10.5, color=BODY))
    return els


def _tag(x, y, w, h, label, sub, fg, bg):
    els = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{bg}" stroke="{fg}"/>']
    els.append(txt(x + w / 2, y + 26, label, size=11.5, color=fg, anchor="middle", weight="700"))
    els.append(txt(x + w / 2, y + 51, sub, size=10.5, color=BODY, anchor="middle"))
    return els


def _verify() -> None:
    # 七大系统 = 1 中枢 + 3 上游 + 3 下游。
    assert 1 + 3 + 3 == 7
    # ISA-95 五层 L0-L4。
    assert len(["L0", "L1", "L2", "L3", "L4"]) == 5
    # 每颗牙六位点这类无关断言不能出现；这里只校验链路环节数。
    chain = ["PLM", "CRM", "ERP", "SRM", "MES", "WMS", "QMS"]
    assert len(chain) == 7 and len(set(chain)) == 7
    # SO-2026-8841：200 台里 50 台在制用旧料，新料需求 150；隔离库存不能抵扣。
    order, wip, isolated, reel = 200, 50, 30, 5000
    new_boards = order - wip
    assert new_boards == 150
    assert new_boards - isolated == 120
    assert new_boards * reel == 750_000


# ---------------------------------------------------------------------------
# 1. 全景图：ERP 中枢
# ---------------------------------------------------------------------------
def build_overview() -> str:
    els = list(header(
        "制造业七大系统全景：ERP 是中枢，不是万能",
        "上游三类协同：研发 PLM、客户 CRM、供应商 SRM；下游三类执行：生产 MES、仓储 WMS、质量 QMS。",
    ))
    upstream = [
        (24, BLUE, BLUE_SOFT, "PLM 产品生命周期", "研发设计的数据之家", "E-BOM · ECN · 替代认证"),
        (268, PURPLE, PURPLE_SOFT, "CRM 客户关系", "客户与销售前端", "商机 · 合同 · 客户主数据"),
        (512, GREEN, GREEN_SOFT, "SRM 供应商关系", "对供应商的协同窗口", "询价 · 供货计划 · 承诺日"),
    ]
    for x, fg, bg, name, role, data in upstream:
        els.extend(_tag(x, 74, 224, 86, name, role, fg, bg))
        els.append(txt(x + 112, 178, data, size=10.5, color=MUTED, anchor="middle"))
        els.append(_line(x + 112, 160, 380, 262, stroke=fg, sw=1.5))

    els.append(f'<rect x="268" y="262" width="224" height="80" rx="10" fill="{BLUE}" stroke="{BLUE}"/>')
    els.append(txt(380, 292, "ERP 企业资源计划", size=11.5, color="#ffffff", anchor="middle", weight="700"))
    els.append(txt(380, 322, "核心账本与计划枢纽（SAP）", size=10.5, color="#ffffff", anchor="middle"))

    downstream = [
        (24, ORANGE, ORANGE_SOFT, "MES 制造执行", "车间执行现场", "工单 · 报工 · 在制工单"),
        (268, GOLD, GOLD_SOFT, "WMS 仓库管理", "仓储作业与库位", "收发存 · 盘点 · 批次"),
        (512, RED, RED_SOFT, "QMS 质量管理", "质量检验与追溯", "来料 · 制程 · 成品检验"),
    ]
    for x, fg, bg, name, role, data in downstream:
        els.append(_line(380, 342, x + 112, 418, stroke=fg, sw=1.5))
        els.extend(_tag(x, 418, 224, 86, name, role, fg, bg))
        els.append(txt(x + 112, 522, data, size=10.5, color=MUTED, anchor="middle"))
    return figure(550, "制造业七大系统以 ERP 为核心枢纽的全景图",
        "上方三张卡片是PLM产品生命周期CRM客户关系和SRM供应商关系分别代表研发设计客户销售和供应商协同中间蓝色框是ERP企业资源计划作为核心账本与计划枢纽下方三张卡片是MES制造执行WMS仓库管理和QMS质量管理分别管车间执行仓储作业和质量检验箭头说明上游三类协同汇入ERP再由ERP向下游三类执行发出计划与数据。",
        els)


# ---------------------------------------------------------------------------
# 2. 七系统速查卡
# ---------------------------------------------------------------------------
def build_cards() -> str:
    els = list(header(
        "七个缩写，一句话定位：先记住谁管什么",
        "系统不是按高级低级排，而是按业务对象分工；数据放在哪里，先看它管的对象是什么。",
    ))
    rows = [
        (BLUE, BLUE_SOFT, "PLM", "产品生命周期管理", "研发数据的家：E-BOM、ECN、替代认证"),
        (PURPLE, PURPLE_SOFT, "ERP", "企业资源计划", "企业核心账本与计划枢纽"),
        (GREEN, GREEN_SOFT, "CRM", "客户关系管理", "客户、商机、销售线索、合同"),
        (ORANGE, ORANGE_SOFT, "SRM", "供应商关系管理", "对供应商的协同窗口"),
        (GOLD, GOLD_SOFT, "MES", "制造执行系统", "车间执行：工单、报工、在制工单"),
        (BLUE, BLUE_SOFT, "WMS", "仓库管理系统", "仓储作业：收发存、库位、批次"),
        (RED, RED_SOFT, "QMS", "质量管理系统", "质量检验与追溯：来料/制程/成品"),
    ]
    for i, (fg, bg, abbr, full, role) in enumerate(rows):
        y = 74 + i * 64
        els.append(card(24, y, 712, 54))
        els.append(f'<rect x="38" y="{y+11}" width="74" height="32" rx="7" fill="{fg}"/>')
        els.append(txt(75, y + 33, abbr, size=11.5, color="#ffffff", anchor="middle", weight="700"))
        els.append(txt(130, y + 34, full, size=11, color=fg, weight="700"))
        els.append(txt(320, y + 34, role, size=10.5, color=BODY))
    return figure(526, "制造业七大系统一句话定位速查图",
        "七行卡片依次列出PLM产品生命周期管理管研发数据E-BOM ECN替代认证ERP企业资源计划管核心账本与计划CRM客户关系管理管客户商机线索合同SRM供应商关系管理管供应商协同MES制造执行系统管工单报工在制WMS仓库管理系统管收发存库位批次QMS质量管理系统管来料制程成品检验与追溯。",
        els)


# ---------------------------------------------------------------------------
# 3. 业务链路
# ---------------------------------------------------------------------------
def build_chain() -> str:
    els = list(header(
        "把七套系统串成一条链：从客户到产品，再到钱和质量",
        "ERP 不替代任何专业系统；它从链上取数、算计划，再把结果送回执行端。",
    ))
    nodes = [
        (24, BLUE, BLUE_SOFT, "① 研发 PLM", ["定义产品结构", "E-BOM / ECN"]),
        (170, GREEN, GREEN_SOFT, "② 销售 CRM", ["客户与商机", "合同转订单"]),
        (316, PURPLE, PURPLE_SOFT, "③ 计划 ERP/MRP", ["查库存算缺口", "出采购与生产建议"]),
        (462, ORANGE, ORANGE_SOFT, "④ 采购 SRM", ["询价与交期", "供应商协同"]),
    ]
    for x, fg, bg, title, lines in nodes:
        els.extend(_tag(x, 90, 128, 86, title, lines[0], fg, bg))
        els.append(txt(x + 64, 196, lines[1], size=10.5, color=MUTED, anchor="middle"))
    for x in [152, 298, 444]:
        els.append(_line(x, 133, x + 18, 133, stroke=SLATE, sw=1.8))

    nodes2 = [
        (24, GOLD, GOLD_SOFT, "⑤ 生产 MES", ["工单与报工", "在制工单跟踪"]),
        (268, BLUE, BLUE_SOFT, "⑥ 仓储 WMS", ["收发存与库位", "批次上架拣货"]),
        (512, RED, RED_SOFT, "⑦ 质量 QMS", ["来料制程成品", "追溯与整改"]),
    ]
    for x, fg, bg, title, lines in nodes2:
        els.extend(_tag(x, 250, 224, 86, title, lines[0], fg, bg))
        els.append(txt(x + 112, 356, lines[1], size=10.5, color=MUTED, anchor="middle"))
    els.append(_line(526, 196, 136, 250, stroke=SLATE, sw=1.8))
    els.append(_line(136, 336, 268, 300, stroke=SLATE, sw=1.8))
    els.append(_line(492, 300, 624, 300, stroke=SLATE, sw=1.8))

    els.append(card(24, 388, 712, 148, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 418, "ERP 的闭环：订单与成本回到中枢", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 454, "WMS 回写出入库 → ERP 更新库存账 → 核算成本、收入与毛利 → 生成财务凭证。", size=10.5, color=BODY))
    els.append(txt(42, 490, "QMS 把检验与不合格处理留痕；CRM 在交付后继续做售后与客户经营。", size=10.5, color=BODY))
    els.append(txt(42, 518, "新的 MRP 引擎就挂在 ERP 外围：从链上取数，算完给出采购与生产建议。", size=10.5, color=PURPLE))
    return figure(550, "制造业七系统从研发到财务闭环的业务链图",
        "上排四节点依次是PLM定义产品结构与E-BOM ECNCRM客户商机与合同ERP/MRP查库存算缺口出采购生产建议SRM询价交期与供应商协同下排三节点依次是MES工单报工在制WMS收发存库位批次上架拣货QMS来料制程成品追溯整改底部说明WMS回写ERP库存账ERP核算成本收入毛利与财务凭证QMS留痕CRM售后MRP引擎挂在ERP外围从链上取数输出建议。",
        els)


# ---------------------------------------------------------------------------
# 4. BOM 与 ECN
# ---------------------------------------------------------------------------
def build_bom() -> str:
    els = list(header(
        "BOM 与 ECN：为什么产品数据必须先在 PLM 里说清楚",
        "设计 BOM 回答产品应该怎样设计；制造 BOM 回答产品怎样被采购、生产和核算。",
    ))
    els.append(card(24, 74, 712, 280))
    els.extend(_tag(50, 112, 180, 92, "PLM", "设计数据与变更", PURPLE, PURPLE_SOFT))
    els.append(txt(140, 220, "E-BOM · 图纸 · ECN", size=10.5, color=MUTED, anchor="middle"))
    els.append(_line(230, 158, 320, 158, stroke=SLATE, sw=2))
    els.extend(_tag(320, 112, 180, 92, "ERP", "制造 BOM 与计划", BLUE, BLUE_SOFT))
    els.append(txt(410, 220, "M-BOM · MRP · 成本", size=10.5, color=MUTED, anchor="middle"))
    els.append(_line(500, 158, 590, 158, stroke=SLATE, sw=2))
    els.extend(_tag(590, 112, 120, 92, "MRP", "算缺口", GREEN, GREEN_SOFT))
    els.append(txt(650, 220, "采购/生产建议", size=10.5, color=MUTED, anchor="middle"))
    els.append(txt(50, 258, "同一个料号、版本、替代关系必须在链路中一致，否则采购和生产会用错版本。", size=10.5, color=INK, weight="700"))
    els.append(txt(50, 300, "示意：E-BOM 经工程变更受控后，转成 ERP 的制造 BOM，再由 MRP 展开需求。", size=10.5, color=MUTED))

    els.extend(_box(24, 374, 340, 156, "PLM 管什么", ["图纸与 3D 模型", "E-BOM 与版本", "ECN 工程变更", "替代料认证"], PURPLE, PURPLE_SOFT))
    els.extend(_box(396, 374, 340, 156, "ERP/MRP 管什么", ["制造 BOM 与工艺路线", "库存、在途与安全库存", "按提前期倒排需求", "生成采购与生产建议"], BLUE, BLUE_SOFT))
    return figure(550, "PLM 的 E-BOM 与 ECN 如何进入 ERP 和 MRP 的流程图",
        "流程从PLM的设计数据与变更E-BOM图纸ECN经箭头进入ERP的制造BOM与计划M-BOM MRP成本再到MRP算缺口输出采购生产建议底部两卡说明PLM管图纸3D模型E-BOM版本ECN工程变更与替代料认证ERP/MRP管制造BOM工艺路线库存与在途安全库存按提前期倒排需求并生成采购生产建议。",
        els)


# ---------------------------------------------------------------------------
# 5. ISA-95 层级
# ---------------------------------------------------------------------------
def build_layers() -> str:
    els = list(header(
        "用 ISA-95 定位：ERP 在 L4，MES/WMS/QMS 在 L3",
        "层级不是高低贵贱，而是时间尺度和责任边界：从月/周计划，到分钟级执行。",
    ))
    layers = [
        (24, 74, BLUE, BLUE_SOFT, "L4 业务计划与物流", "ERP · CRM · SRM · PLM", "月 / 周 / 天：订单、采购、财务、主计划"),
        (24, 164, GREEN, GREEN_SOFT, "L3 制造运行管理", "MES · WMS · QMS · EAM", "天 / 小时 / 分钟：工单、仓储、质量、维护"),
        (24, 254, ORANGE, ORANGE_SOFT, "L2 监控与本地控制", "SCADA · HMI · 质量站", "分钟 / 秒：设备状态与局部控制"),
        (24, 344, GOLD, GOLD_SOFT, "L1 基本控制", "PLC · DCS · CNC", "秒 / 毫秒：设备动作与传感"),
        (24, 434, RED, RED_SOFT, "L0 物理过程", "传感器 · 执行器 · 产线", "实时：真实的生产动作"),
    ]
    for x, y, fg, bg, title, systems, detail in layers:
        els.append(card(x, y, 712, 76))
        els.append(f'<rect x="{x+14}" y="{y+12}" width="170" height="52" rx="8" fill="{bg}"/>')
        els.append(txt(x + 99, y + 44, title, size=11, color=fg, anchor="middle", weight="700"))
        els.append(txt(x + 206, y + 34, systems, size=11, color=INK, weight="700"))
        els.append(txt(x + 206, y + 58, detail, size=10.5, color=MUTED))
    return figure(530, "ISA-95 五层模型中七大系统的位置图",
        "五条横向层级从上到下是L4业务计划与物流对应ERP CRM SRM PLM时间尺度月周天L3制造运行管理对应MES WMS QMS EAM时间尺度天小时分钟L2监控与本地控制SCADA HMI质量站L1基本控制PLC DCS CNC以及L0物理过程传感器执行器产线说明层级代表时间尺度与责任边界。",
        els)


# ---------------------------------------------------------------------------
# 6. 项目状态盘点
# ---------------------------------------------------------------------------
def build_project() -> str:
    els = list(header(
        "项目对话里的核对表：七套系统各自到哪儿了？",
        "按你提供的材料口径整理；蓝色代表材料涉及，灰色代表未提及或未确认。",
    ))
    rows = [
        (BLUE, BLUE_SOFT, "PLM", "研发数据的家", "材料未提及，疑似缺席或很薄"),
        (BLUE, BLUE_SOFT, "ERP", "核心账本与计划枢纽", "SAP 就是它，本期不改造"),
        (SLATE, SLATE_SOFT, "CRM", "客户与销售前端", "材料没提销售系统名"),
        (BLUE, BLUE_SOFT, "SRM", "供应商协同窗口", "数据源已确认，改造不在 SOW"),
        (BLUE, BLUE_SOFT, "MES", "车间执行系统", "数据源已确认"),
        (SLATE, SLATE_SOFT, "WMS", "仓储作业系统", "仓储部有访谈 S07，系统名未确认"),
        (SLATE, SLATE_SOFT, "QMS", "质量检验与追溯", "材料未提，替代认证环节可能相关"),
    ]
    for i, (fg, bg, abbr, role, status) in enumerate(rows):
        y = 74 + i * 64
        els.append(card(24, y, 712, 54))
        els.append(f'<rect x="38" y="{y+11}" width="70" height="32" rx="7" fill="{bg}" stroke="{fg}"/>')
        els.append(txt(73, y + 33, abbr, size=11.5, color=fg, anchor="middle", weight="700"))
        els.append(txt(122, y + 34, role, size=10.5, color=INK, weight="700"))
        els.append(txt(330, y + 34, status, size=10.5, color=MUTED))
    els.append(card(24, 534, 712, 42, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(40, 562, "结论：新 MRP 是 ERP 外围的计算引擎，取数边界必须先确认。", size=10.5, color=INK, weight="700"))
    return figure(592, "锦浪项目七大系统状态核对表",
        "七行核对表按PLM ERP CRM SRM MES WMS QMS列出定位与项目材料状态PLM材料未提及疑似缺席或很薄ERP是SAP本期不改造CRM材料没提销售系统名SRM数据源已确认改造不在SOW MES数据源已确认WMS仓储部有访谈S07系统名未确认QMS材料未提替代认证环节可能相关底部结论新MRP是ERP外围计算引擎取数边界必须先确认。",
        els)


# ---------------------------------------------------------------------------
# 7. 一笔订单的泳道生命周期
# ---------------------------------------------------------------------------
def build_order_swimlane() -> str:
    els = list(header(
        "一笔订单怎么穿过七套系统：从商机到入账",
        "示意链路，不是某厂真实流程；同一订单号要在各系统里对得上。",
    ))
    lanes = [
        (BLUE, "CRM", "商机 → 报价 → 合同"),
        (PURPLE, "ERP", "销售订单 → 计划 → 库存账"),
        (GREEN, "PLM", "BOM 版本 → ECN"),
        (ORANGE, "SRM", "询价 → PO → 交期"),
        (GOLD, "WMS", "收货 → 上架 → 发运"),
        (SLATE, "MES", "下达 → 报工 → 完工"),
        (RED, "QMS", "来料／制程／成品检验"),
    ]
    for i, (fg, name, steps) in enumerate(lanes):
        y = 78 + i * 52
        els.append(f'<rect x="24" y="{y}" width="86" height="40" rx="8" fill="{fg}"/>')
        els.append(txt(67, y + 26, name, size=11, color="#ffffff", anchor="middle", weight="700"))
        els.append(f'<rect x="118" y="{y}" width="618" height="40" rx="8" fill="#ffffff" stroke="{BORDER}"/>')
        els.append(txt(140, y + 26, steps, size=10.5, color=BODY))
        if i < len(lanes) - 1:
            els.append(_line(67, y + 40, 67, y + 52, stroke=MUTED, sw=1.2, dash="3 3"))

    els.append(card(24, 450, 712, 78, fill=SLATE_SOFT, stroke=BORDER))
    els.append(txt(42, 480, "读图顺序", size=11.5, color=INK, weight="700"))
    els.append(txt(42, 510, "先看 CRM 把商机变成合同，再看 ERP 立销售订单；PLM 给出版本，SRM／WMS／MES／QMS 依次执行，最后库存与财务回到 ERP。", size=10.5, color=BODY))
    return figure(548, "一笔制造订单穿过CRM到QMS的系统泳道图",
        "七条泳道从上到下是CRM商机报价合同ERP销售订单计划库存账PLM BOM版本与ECNSRM询价采购订单交期WMS收货上架发运MES下达报工完工QMS来料制程成品检验底部说明先由CRM转合同ERP立订单再经PLM版本与下游执行最后库存财务回写ERP。",
        els)


@register(TOPIC, "制造业七大系统：ERP中枢、PLM/CRM/SRM上游协同、MES/WMS/QMS下游执行、业务链与项目状态", "science_tech")
def build_all() -> None:
    _verify()
    for fname, fn in [
        ("manufacturing-overview.svg", build_overview),
        ("manufacturing-seven-cards.svg", build_cards),
        ("manufacturing-chain.svg", build_chain),
        ("manufacturing-bom.svg", build_bom),
        ("manufacturing-isa95.svg", build_layers),
        ("manufacturing-project.svg", build_project),
        ("manufacturing-order-swimlane.svg", build_order_swimlane),
    ]:
        write_svg(TOPIC, fname, fn())

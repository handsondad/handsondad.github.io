---
title: "Lean 语言的形式化证明，是布尔逻辑吗？从 Prop 与 Bool 的分工，到构造性、排中律与内核检查，一次讲透"
author: 奶爸-Liang+AI
date: 2026-11-30 23:00:00 +0800
categories: [科学, 计算机]
tags: [Lean, 形式化证明, 依赖类型论, 布尔逻辑, 构造性逻辑, Curry Howard]
toc: true
description: "短答案是：不是。Lean 内核默认用的是依赖类型论里的构造性逻辑；Bool 只是能参与计算的二值数据类型；排中律和选择公理要显式打开 Classical 才会进来。本文把这三层关系、命题即类型、Decidable、内核检查和公理代价一次讲清。"
---

先给一个不绕弯的回答：

**Lean 的形式化证明不是布尔逻辑。** 更准确地说，Lean 的内核建立在依赖类型论上，默认采用**构造性逻辑**：命题放在 `Prop` 里，证明就是该命题类型中的一个项；`Bool` 只是另一个放在 `Type` 里的二值数据类型。只有在你显式打开 `Classical` 时，排中律、选择公理这类经典逻辑工具才进入证明。

但这句话还有个容易被忽略的补充：从纯逻辑角度看，`Bool` 和 `Prop` 都能表达真假；官方手册甚至说，在命题外延公理下二者"逻辑上等价"。真正把它们分开的是**工程含义**：`Bool` 在编译后保留一位运行时信息，`Prop` 和证明则在代码生成时被擦除 [[1]](#ref-1)。

所以，问"是不是布尔逻辑"，得先问你问的是**程序里的二值数据**，还是**数学证明的逻辑系统**。

---

## 一、三层东西别混：Bool、Prop、证明项

![Lean 中 Bool、Prop 与证明项的三层关系图](/assets/images/lean-formal-logic/lean-prop-vs-bool.svg)
_图 1 怎么看：三张卡片分别对应 Bool 的两个值、Prop 的命题类型和 t : p 的证明项；底部说明 Bool 回答程序里的位是什么，Prop 回答数学陈述有什么证据。_

先看三个最基本的检查命令：

```lean
#check Bool          -- Bool : Type
#check true          -- true : Bool
#check 2 + 2 = 4     -- 2 + 2 = 4 : Prop
```

这三行已经把边界画出来了：

- `Bool : Type`。它有 `true` 和 `false` 两个构造子，编译后保留一位信息，能被程序拿来分支；
- `2 + 2 = 4 : Prop`。它是一条数学陈述，属于命题类型；
- 要证明这条命题，需要给出一个类型恰好是 `2 + 2 = 4` 的项。

官方教程说得很清楚：如果 `p : Prop`，就把 `p` 理解为"p 的证明类型"；写 `t : p`，意思就是 `t` 是命题 `p` 的一个证明 [[2]](#ref-2)。

从这个角度看，`theorem` 和 `def` 没有本质区别：**证明一个定理，就是定义一个具有该命题类型的项**。

那 `Bool` 就没用了吗？当然有用，而且非常有用：

```lean
#eval decide (2 + 2 = 4)   -- true
```

`decide` 把可判定命题算成 `Bool`。它的存在恰恰说明：`Prop` 自己不会自动变成 `true` 或 `false`，需要一座桥。

---

## 二、命题即类型：逻辑连接词其实是类型构造子

![Lean 命题即类型的连接词映射图](/assets/images/lean-formal-logic/lean-propositions-as-types.svg)
_图 2 怎么看：五行分别把蕴含、合取、析取、全称量词、存在量词映射为函数类型、积类型、和类型、依赖函数与依赖对，并说明每种证明项长什么样。_

Lean 用的是 Curry–Howard 对应，也叫"命题即类型"范式 [[2]](#ref-2)。简单说：

| 逻辑写法 | 类型论含义 | 证明项长什么样 |
| --- | --- | --- |
| `p → q` | 函数类型 | 输入 `p` 的证明，输出 `q` 的证明 |
| `p ∧ q` | 积类型 `And` | 一对证据 `(hp, hq)` |
| `p ∨ q` | 和类型 `Or` | 明确给出左边或右边 |
| `∀ x, p x` | 依赖函数 | 对任意 `x` 都能造出 `p x` 的证明 |
| `∃ x, p x` | 依赖对 | 给出见证 `x` 和它的证据 |

几条 Lean 代码就能看出这种对应：

```lean
variable (p q : Prop)

example (h : p → q) (hp : p) : q := h hp
example (hp : p) (hq : q) : p ∧ q := ⟨hp, hq⟩
example (h : p ∧ q) : p := h.1
example (hp : p) : p ∨ q := Or.inl hp
```

第一句里，`h : p → q` 就是一个函数；把它作用在 `hp : p` 上，得到 `q` 的证明。第二句里，`⟨hp, hq⟩` 就是把两个证据装进一个积类型。第三句取 `.1`，第四句用 `Or.inl` 明确说"我走左边"。

这跟真值表不是一回事。真值表问"这行是真是假"；Lean 问"你能不能造出一个正确类型的项"。

---

## 三、默认构造性：证明 `p ∨ q`，你得说清选哪边

![Lean 构造性逻辑与经典逻辑对照图](/assets/images/lean-formal-logic/lean-constructive-classical.svg)
_图 3 怎么看：左卡片列出构造性 Prop 的规则，右卡片列出显式打开 Classical 后的经典规则；底部强调内核默认构造性，经典逻辑要显式打开。_

Lean 默认遵循构造性逻辑。官方教程指出，构造性逻辑中的析取是"强"的：断言 `p ∨ q`，等于你知道左边成立还是右边成立 [[2]](#ref-2)。

这也解释了为什么下面这条命题**不能凭空证明**：

```lean
example (p : Prop) : p ∨ ¬p := by
  -- 构造性地做不出来
  sorry
```

`p ∨ ¬p` 是排中律。经典数学里它像呼吸一样自然，但在构造性逻辑里，它没有现成证据：你既不知道 `p` 的证明，也不知道 `¬p` 的证明，凭什么给出一个 `Or`？

Lean 的做法是：把经典逻辑做成显式可用的工具。

```lean
open Classical

example (p : Prop) : p ∨ ¬p := em p
```

`em p` 就是 `Classical.em p`，类型正是 `p ∨ ¬p` [[2]](#ref-2)。一旦打开它，你还可以得到双重否定消除：从 `¬¬p` 推出 `p`。官方教程甚至用黎曼猜想举例：经典数学家可以说"RH 或 非 RH"成立，即使两边都不知道 [[2]](#ref-2)。

这里的关键不是"经典逻辑错"，而是**它是一扇门，不是默认空气**。

另一个容易混淆的点是否定：

```lean
¬p    -- 等价于 p → False
```

Lean 里 `¬p` 的定义就是 `p → False`。"证明 `p` 不成立"，意思是"假设 `p` 成立会推出矛盾"。这仍然是构造性的：你交出的是一个从 `p` 到 `False` 的函数。

---

## 四、Decidable：Prop 通往 Bool 的桥，但不是免费桥

![Decidable 连接 Prop 与 Bool 的桥接图](/assets/images/lean-formal-logic/lean-decidable.svg)
_图 4 怎么看：主流程从 Prop 经 Decidable 到 Bool，标注 decide 函数签名与 by decide 示例；底部对比可计算判定与经典回退。_

官方教程给出的 `Decidable` 类，本质上只有两种可能：

```lean
class inductive Decidable (p : Prop) where
  | isFalse (h : ¬p) : Decidable p
  | isTrue  (h : p)  : Decidable p
```

也就是说，要么你给我 `p` 的证明，要么你给我 `¬p` 的证明 [[4]](#ref-4)。

`decide` 函数把这些证据压成 `Bool`：

```lean
#check decide
-- decide : (p : Prop) → [Decidable p] → Bool

example : 10 < 5 ∨ 1 > 0 := by
  decide

example : 2 + 2 = 4 := by
  decide
```

第二个例子能成立，是因为自然数加法与比较可以计算；`decide` 算出 `true`，再由 `of_decide_eq_true` 把计算结果转回命题证明 [[4]](#ref-4)。

但官方手册提醒：**不是所有命题都应该让程序在运行时决定真假**。否则程序就能对"考拉兹猜想是否成立"这样的未解问题分支，这显然不靠谱 [[1]](#ref-1)。

`open Classical` 会提供一个低优先级的通用可判定实例：先让 Lean 尝试构造性判定，失败时才回退到经典版的 `propDecidable` [[4]](#ref-4)。这条回退路依赖选择公理和排中律，因此用它定义的计算内容往往是 `noncomputable`。

一句话总结这座桥：

- 有算法：`decide` 是真·计算；
- 没算法但开了 `Classical`：`decide` 也有结果，但那是经典公理给的"许可"，不是可执行算法。

---

## 五、形式化证明为什么可靠：内核只认证明项

![Lean 策略生成证明项并由内核检查的流程图](/assets/images/lean-formal-logic/lean-kernel.svg)
_图 5 怎么看：写目标、tactics 展开、proof term 三步向下进入内核检查；类型对上定理成立，对不上报错；底部强调策略出 bug 最坏是报错，证明项错了内核不放行。_

很多人第一次写 Lean，会以为 `simp`、`omega`、`grind` 这些策略是"聪明到可以相信"。其实不是。

Lean 官方手册说：策略语言是一种专门用于构造证明的语言；`by` 块里的每个目标，对应证明项里尚未完成的一部分；策略在幕后构造证明项，而**每个证明都由内核检查**，甚至可由独立实现的外部检查器验证 [[6]](#ref-6)。

所以信任链是这样的：

1. 你写下命题 `p : Prop`；
2. tactics 帮你造出一个项 `t`；
3. 内核检查 `t : p` 是否成立；
4. 成立，定理通过；不成立，编译报错。

这意味着策略实现有 bug 时，最坏结果通常是"报了个奇怪的错"或" tactic 造不出项"，而不是把错误证明混进去——因为最后那道门是类型检查内核。

但有两件事仍要小心：

- `sorry` 会留下未完成的洞，它不是证明；
- 新公理可以让你证明更多东西，但前提变了。

所以严格地说："Lean 验证了定理"应理解为"在给定定义、公理和内核规则下，证明项通过检查"。命题是不是你真正想表达的那句话，仍然需要人来判断。

---

## 六、Lean 并非"绝对无公理"：它把公理写在明处

![Lean 核心类型论之外的公理与计算代价图](/assets/images/lean-formal-logic/lean-axioms.svg)
_图 6 怎么看：四张卡片列出 propext、Quot.sound、Classical.choice 与 Classical.em 的作用和计算代价；底部强调真正的问题是证明依赖了哪些公理。_

Lean 的底层是带**非谓的（impredicative）、证明无关（proof irrelevant）**的 `Prop` 的类型论：命题可以量化任意层级的类型，同一个命题的证明细节则不参与计算 [[3]](#ref-3)[[5]](#ref-5)。

证明无关性是说：同一个命题的任意两个证明，在内核看来完全可以互换 [[3]](#ref-3)。这也是为什么证明可以在编译时被擦除：既然证明细节不影响计算，就不必保留。

在这个核心之外，标准库还引入了几个重要公理：

- **命题外延 `propext`**：若 `a ↔ b`，则 `a = b` [[3]](#ref-3)；
- **商类型 `Quot.sound`**：有关系即可落在同一商类，支撑集合与函数外延等推理 [[5]](#ref-5)；
- **选择公理 `Classical.choice`**：从 `Nonempty α` 或 `∃ x, p x` 的证明里造出一个数据 [[5]](#ref-5)；
- **排中律 `Classical.em`**：`p ∨ ¬p`，带来经典推理，但削弱构造性 [[2]](#ref-2)。

它们不是"偷偷塞进去的魔法"，而是写清楚的前提。官方《Axioms and Computation》一章专门讲它们对计算的影响：`propext` 和商类型会阻塞内核归一化但兼容代码生成；`Classical.choice` 从证明里造数据，没有算法内容，因此相关定义必须标 `noncomputable` [[5]](#ref-5)。

这也是 Lean 做大型形式化工程的价值所在：你可以问一条定理到底依赖了哪些公理，而不是只听作者说"我证出来了"。

---

## 七、直接回答几个常见误解

**问：Lean 里的证明是不是就是把命题翻译成 `true` / `false`？**  
不是。`Bool` 是二值数据；`Prop` 是命题类型；证明是 `t : p` 的项。只有带 `Decidable p` 实例时，`decide` 才能把命题算成 `Bool` [[1]](#ref-1)[[4]](#ref-4)。

**问：那 Lean 是直觉主义逻辑吗？**  
默认是构造性的，和直觉主义传统非常接近：`∨` 要给一侧，`∃` 要给见证，`¬¬p → p` 不自动成立 [[2]](#ref-2)。但 Lean 也提供经典逻辑开关，不是只能构造性推理。

**问：既然 `Bool` 和 `Prop` 逻辑上等价，为什么说不是布尔逻辑？**  
因为"逻辑上等价"说的是真值结构；"形式化证明"说的是证据结构和检查机制。官方手册也强调二者的工程差异：`Prop` 会被擦除，`Bool` 保留一位运行时信息 [[1]](#ref-1)。

**问：打开 `Classical` 后，是不是就变成布尔逻辑了？**  
更接近经典命题逻辑，但仍不是真值表解释器。你得到的是 `em`、选择公理和可判定实例；证明依然要由内核检查类型是否对上 [[2]](#ref-2)[[5]](#ref-5)。

**问：用 Lean 验证过的数学证明，绝对可靠吗？**  
在"定义正确表达问题、没有 `sorry`、公理前提可接受"的条件下，证明项经过内核检查，可靠性极高。但它不会替你判断定义是否贴合现实，也不会替你审查新加的公理。

---

## 最后一句话

**Lean 的形式化证明，不是把数学句子翻译成布尔真值，而是把数学证明编译成可被内核检查的证明项。**

`Bool` 负责让程序算出 true 或 false；`Prop` 负责承载数学陈述；构造性规则负责约束证据；`Classical` 负责在你需要时打开经典逻辑；内核负责最后拍板。把这五件事分开，你就能看懂 Lean 里绝大多数"为什么这样写"的困惑。

---

## 参考资料

1. <span id="ref-1"></span>**The Lean Language Reference**《Booleans》（[lean-lang.org](https://lean-lang.org/doc/reference/4.33.0-rc2/Basic-Types/Booleans/)）。`Bool` 与 `Prop` 的逻辑等价性、运行时信息差异、命题与证明被擦除、`Decidable.decide` 与 Collatz 猜想例子。
2. <span id="ref-2"></span>**Theorem Proving in Lean 4**《Propositions and Proofs》（[lean-lang.org](https://lean-lang.org/theorem_proving_in_lean4/Propositions-and-Proofs/)）。命题即类型、证明无关性、构造性析取、`open Classical`、`em p`、双重否定消除与黎曼猜想例子。
3. <span id="ref-3"></span>**The Lean Language Reference**《Propositions》（[lean-lang.org](https://lean-lang.org/doc/reference/4.30.0-rc1/The-Type-System/Propositions/)）。`Prop` 的不可预测性、证明无关性、命题擦除、`propext` 公理。
4. <span id="ref-4"></span>**Theorem Proving in Lean 4**《Type Classes》（[lean-lang.org](https://lean-lang.org/theorem_proving_in_lean4/Type-Classes/)）。`Decidable` 类定义、`decide` 函数与策略、`open Classical` 的经典可判定实例。
5. <span id="ref-5"></span>**Theorem Proving in Lean 4**《Axioms and Computation》（[lean-lang.org](https://lean-lang.org/theorem_proving_in_lean4/Axioms-and-Computation/)）。证明无关性、`propext`、`Quot.sound`、`Classical.choice`、排中律与可计算性代价。
6. <span id="ref-6"></span>**The Lean Language Reference**《Tactic Proofs》（[lean-lang.org](https://lean-lang.org/doc/reference/4.20.0//Tactic-Proofs/)）。策略构造证明项、目标对应未完成的证明项、内核检查与外部检查器。

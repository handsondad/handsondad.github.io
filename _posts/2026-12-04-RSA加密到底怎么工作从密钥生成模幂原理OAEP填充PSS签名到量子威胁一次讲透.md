---
title: "RSA 加密到底怎么工作？从密钥生成、模幂原理，到 OAEP 填充、PSS 签名与量子威胁，一次讲透"
author: 奶爸-Liang+AI
date: 2026-12-04 21:00:00 +0800
categories: [技术, 密码学]
tags: [RSA, 公钥密码, 非对称加密, OAEP, PSS, 密码学]
toc: true
math: true
description: "RSA 把大整数分解的困难变成两把钥匙：公钥可以公开用来加密和验签，私钥自己藏好用来解密和签名。本文用六张原创图解，从密钥生成、欧拉定理、快速模幂，讲到 OAEP、PSS、TLS 中的位置、密钥长度对照与量子计算边界。"
---

上一篇讲了椭圆曲线怎样把离散对数问题变成公钥锁。这次我们回到更早、也更广为人知的一把锁：**RSA**。

先记住一句话：

> **RSA 的安全性来自一个不对称：把两个大素数乘起来很容易，把一个大合数拆回两个素数很难。**

这个不对称让“公开的加密钥匙”和“自己藏好的解钥匙”可以同时存在。

---

## 一、全景：公开一把锁，藏好一把钥匙

![RSA两把钥匙与整数分解困难的全景图](/assets/images/rsa-crypto/rsa-overview.svg)
_图 1 怎么看：公钥 $$(n,e)$$ 可以公开，用来加密和验签；私钥 $$(n,d)$$ 或 $$(p,q)$$ 必须保密，用来解密和签名。中间的模幂运算把两者连接起来。_

RSA 的名字来自三位作者 Rivest、Shamir、Adleman。1977 年的原始论文摘要就写明了它的新颖之处：**公开披露加密密钥，并不会由此泄露相应的解密密钥**，因此不需要信使去传密钥；同时，消息也可以用私密持有的解密密钥“签名”，任何人都能用对应公钥验证 [[1]](#ref-1)。

RSA 有两把钥匙：

- **公钥**：$$(n,e)$$，可以印在证书里、放到网站上；
- **私钥**：$$(n,d)$$，工程上通常还保存 $$p,q$$ 及 CRT 参数，必须保密。

加密和解密是同一个模幂世界的两个方向：

$$
c = m^e \bmod n
$$

$$
m = c^d \bmod n
$$

这里 $$m$$ 是明文对应的整数，$$c$$ 是密文整数，$$n=pq$$ 是两个大素数的乘积。

---

## 二、密钥生成：先藏两个素数，再算出互逆指数

![RSA密钥生成六步与玩具数值图](/assets/images/rsa-crypto/rsa-keygen.svg)
_图 2 怎么看：六步依次是选素数、算模数、算欧拉函数、选公钥指数、求私钥指数、拆出公钥与私钥；玩具数值为 $$p=61,q=53,n=3233,e=17,d=2753$$。_

RSA 密钥生成可以拆成六步：

1. 随机选两个大素数 $$p,q$$；
2. 算模数 $$n=p\times q$$；
3. 算欧拉函数 $$\varphi(n)=(p-1)(q-1)$$；
4. 选一个与 $$\varphi(n)$$ 互素的公钥指数 $$e$$；
5. 求 $$d$$，使得 $$e\cdot d\equiv 1 \pmod{\varphi(n)}$$；
6. 公开 $$(n,e)$$，保密 $$(n,d,p,q)$$。

图 2 用经典玩具数值：

- $$p=61,\ q=53$$
- $$n=3233$$
- $$\varphi(n)=60\times 52=3120$$
- $$e=17$$
- $$d=2753$$

校验一下：

$$
17\times 2753=46801=15\times 3120+1
$$

所以 $$d$$ 确实是 $$e$$ 模 $$\varphi(n)$$ 的逆元。

严谨一点补充：教科书常用 $$\varphi(n)$$，而 RFC 8017 用 Carmichael 函数 $$\lambda(n)=\operatorname{lcm}(p-1,q-1)$$ [[2]](#ref-2)。对两个素数的乘积来说，$$\lambda(n)$$ 是 $$\varphi(n)$$ 的约数，条件更宽；只要满足 $$e\cdot d\equiv 1 \pmod{\lambda(n)}$$ 就能解密。工程实现通常按标准来。

真实 RSA 的 $$p,q$$ 是随机生成的巨大素数，一般 1024 位以上；现在推荐 2048 位或更长的模数。靠“心算”挑素数是绝对不行的。

---

## 三、为什么 $$c^d$$ 能还原 $$m$$

![RSA模幂解密原理与快速平方链图](/assets/images/rsa-crypto/rsa-modpow.svg)
_图 3 怎么看：左边说明 $$e\cdot d$$ 与欧拉函数互逆，因此解密能还原明文；右边展示 $$65^{17}$$ 的快速模幂平方链，最终得到 $$2790$$。_

加密是 $$c=m^e\bmod n$$，解密是 $$m=c^d\bmod n$$。为什么后一步能还原前一步？

核心是：

$$
e\cdot d\equiv 1 \pmod{\varphi(n)}
$$

所以可以写成：

$$
ed=1+k\varphi(n)
$$

如果 $$m$$ 与 $$n$$ 互素，欧拉定理告诉我们：

$$
m^{\varphi(n)}\equiv 1 \pmod n
$$

于是：

$$
m^{ed}=m^{1+k\varphi(n)}
      =m\cdot (m^{\varphi(n)})^k
      \equiv m \pmod n
$$

这就是为什么 $$(m^e)^d=m^{ed}$$ 会绕回 $$m$$。严格处理与 $$n$$ 不互素的 $$m$$ 时，需要用中国剩余定理分模 $$p$$、模 $$q$$ 证明；日常理解抓住“指数互逆”就够了。

图 3 右侧用玩具数值演示快速模幂。要算 $$65^{17}\bmod 3233$$，不必真的连乘 17 次：

- $$65^1\equiv 65$$
- $$65^2\equiv 992$$
- $$65^4\equiv 1232$$
- $$65^8\equiv 1547$$
- $$65^{16}\equiv 789$$

因为 $$17=16+1$$，所以：

$$
65^{17}\equiv 789\times 65\equiv 2790 \pmod{3233}
$$

同理，$$2790^{2753}\bmod 3233=65$$。

真实实现的私钥指数很大，直接模幂会慢得多。工程上会用**中国剩余定理**（CRT）：分别模 $$p$$、模 $$q$$ 计算，再合并结果，私钥运算可以快数倍。RFC 8017 也定义了 CRT 形式的私钥和相应计算流程 [[2]](#ref-2)。

---

## 四、加密不能裸奔：OAEP 为什么必不可少

![RSA加密流程OAEP填充与随机化示意图](/assets/images/rsa-crypto/rsa-encryption.svg)
_图 4 怎么看：明文先经 OAEP 编码，加入随机 seed 与 MGF 掩码，再做 RSAEP；同一条消息用不同 seed 会得到不同密文，但都能解出同一个明文。_

到这里容易出现一个危险的想法：既然 $$m^e\bmod n$$ 就能加密，那直接把消息转成一个整数丢进去不就行了？

不行。**裸 RSA 是确定性的**：同样的 $$m$$、同样的公钥，永远得到同样的 $$c$$。它也不处理消息长度、结构与编码检查，容易遭受选择明文和选择密文层面的攻击。

RFC 8017 定义了 RSA 原语与方案。它把 $$c=m^e\bmod n$$ 叫 **RSAEP** 原语，并明确说原语本身“不旨在提供独立于方案的安全性” [[2]](#ref-2)。真正用于加密的是 **RSAES-OAEP**。

OAEP 的大意是：

1. 先构造数据块：

   $$
   DB = lHash \parallel PS \parallel 0x01 \parallel M
   $$

2. 生成随机种子 $$seed$$；
3. 用掩码生成函数 MGF 把 $$DB$$ 和 $$seed$$ 互相遮蔽：

   $$
   EM = 0x00 \parallel maskedSeed \parallel maskedDB
   $$

4. 再把 $$EM$$ 当作整数送进 RSAEP。

随机 seed 带来一个关键性质：**同一条消息加密两次，密文不同**。这叫随机化加密，是语义安全的重要基础。

RFC 8017 明确要求新应用支持 RSAES-OAEP；PKCS #1 v1.5 加密只为了兼容旧系统保留，并且有 Bleichenbacher 类选择密文攻击的历史 [[2]](#ref-2)。解密失败时还必须统一报错、统一时序，不能让攻击者分辨“填充错了”和“长度错了”。

NIST SP 800-56B Rev. 2 也把 RSA 用于成对实体间的密钥建立，覆盖密钥传输、密钥协商与密钥确认，并要求验证对方公钥的有效性 [[3]](#ref-3)。所以 RSA 在现代协议里更多是**把对称密钥安全送过去**，而不是直接加密大文件。

---

## 五、签名不是“用私钥加密”

![RSASSA-PSS签名与验签流程示意图](/assets/images/rsa-crypto/rsa-signature.svg)
_图 5 怎么看：签名先用哈希和 salt 构造编码块 $$EM$$，再用私钥做模幂；验签用公钥还原并核对编码结构与重算的哈希。_

另一个常见误解是：“签名不就是用私钥把消息加密一遍吗？”

数学上，RSA 签名原语 RSASP1 和解密原语 RSADP 都是私钥模幂；RSA 验签原语 RSAVP1 和加密原语 RSAEP 都是公钥模幂 [[2]](#ref-2)。但**方案语义完全不同**：一个处理待签名消息的编码块，一个处理密文代表元。直接拿裸 RSA 做签名，会缺少结构化检查，也容易产生编码层面的攻击。

NIST FIPS 186-5 是数字签名标准，规定数字签名用于检测未授权修改、认证签名者身份，并向第三方提供签名证据 [[4]](#ref-4)。

现代 RSA 签名推荐 **RSASSA-PSS**：

1. 算消息摘要 $$mHash=Hash(M)$$；
2. 生成随机 salt；
3. 构造 $$M'=0^8\parallel mHash\parallel salt$$；
4. 算 $$H=Hash(M')$$；
5. 用 MGF 生成 $$maskedDB$$；
6. 拼成 $$EM=maskedDB\parallel H\parallel 0xbc$$；
7. 签名 $$s=EM^d\bmod n$$。

验签方用公钥算 $$EM'=s^e\bmod n$$，检查末尾 $$0xbc$$、检查填充结构，再由消息和 salt 重算 $$H'$$ 并比较 [[2]](#ref-2)。

PSS 是概率签名：同一消息、同一私钥，每次签名也不同，因为 salt 不同。PKCS #1 v1.5 签名是确定性的旧方案，目前仍广泛存在；RFC 8017 建议新应用使用 PSS，旧方案只为兼容保留 [[2]](#ref-2)。

还有一条工程红线：**不要用同一把 RSA 密钥同时做加密和签名**。密钥用途应分开，证书里的 Key Usage 也应明确。

---

## 六、RSA 在今天的协议里站在哪

很多人以为 RSA 还在“加密网页流量”。TLS 1.3 之后，这个说法已经不准确。

TLS 1.3 删除了静态 RSA 密钥传输密码套件，主流密钥交换是 ECDHE 或 DHE；RSA 更多出现在**证书签名**和**握手身份认证**里 [[5]](#ref-5)。也就是说：

- 对称密钥通常由 ECDHE 这类算法协商出来；
- 服务器证书用 RSA 或 ECDSA 签名，证明“这个公钥属于这个网站”；
- `CertificateVerify` 用证书私钥签名握手 transcript，证明对方真的持有私钥；
- 真正的大流量数据由 AES-GCM 或 ChaCha20-Poly1305 加密。

RSA 仍然重要，但它的角色从“加密主力”变成了“身份认证与密钥封装工具”。NIST SP 800-56B 仍然为 RSA 密钥建立提供标准框架，包括 RSAES-OAEP 密钥传输与 RSA-KEM 等方向 [[3]](#ref-3)。

一句话：**RSA 很少直接加密你的聊天内容，但经常参与证明“你连的是谁”和“会话密钥怎么安全送达”。**

---

## 七、安全边界：长度、攻击面与量子阴影

![RSA安全强度对照与工程风险量子威胁图](/assets/images/rsa-crypto/rsa-security.svg)
_图 6 怎么看：左侧是 RSA 与 ECC 的安全强度粗略对照；右侧列出素数质量、指数选择、填充、侧信道、密钥复用和量子算法等风险。_

RSA 的安全根基是整数分解困难。典型攻击面包括：

- **素数质量差**：随机源不足、素数太近、素数为“强素数”特征明显，都可能让分解变容易；
- **公钥指数过小或参数不校验**：低指数 RSA 若填充不当，可能遭受 Coppersmith 类攻击；
- **填充错误泄露**：Bleichenbacher 攻击就是利用服务器对 PKCS #1 v1.5 填充错误的差异化响应；
- **时间侧信道**：私钥模幂若执行时间依赖密钥位，可能被远程测出私钥；
- **密钥混用**：同一密钥同时用于加密和签名，会把两套安全假设搅在一起；
- **量子计算**：Shor 算法可以在多项式时间内分解大整数。

NIST SP 800-57 给出安全强度对照：RSA 2048 约 112 位，RSA 3072 约 128 位，RSA 7680 约 192 位，RSA 15360 约 256 位；对应的 ECC 大约是 224、256、384、521 位 [[6]](#ref-6)。这也是为什么同样安全强度下，ECC 密钥短得多，特别适合手机、智能卡和物联网设备。

量子计算对 RSA 和 ECC 都是根本性威胁。不是“把 RSA 密钥加长一点就没事”，而是需要迁移到后量子密码。过渡期常用混合密钥交换：经典算法与后量子算法同时跑，只要其中一个安全，会话密钥就不至于全盘失守。

---

## 八、几个常见误解

**“RSA 是加密算法，所以可以直接加密视频文件？”**  
不适合。RSA 有长度限制且慢。真实系统用 RSA 传对称密钥，用 AES 或 ChaCha20 加密大文件。

**“知道公钥就能推出私钥，只是算得慢？”**  
理论上 $$n=pq$$ 唯一确定 $$p,q$$（忽略顺序），但经典计算下分解足够大的 $$n$$ 不可行。这就是 RSA 的安全假设。

**“签名就是把消息用私钥加密一下？”**  
数学原语相似，但方案完全不同。签名需要哈希、编码、salt 和结构校验；裸 RSA 签名不安全。

**“2048 位 RSA 已经够用了，永远不用换？”**  
够用是相对当前经典算力和合规要求而言。长期安全还要考虑算法进展、量子计算和协议层面的攻击。

**“ECC 密钥这么短，肯定不如 RSA 安全？”**  
不是。安全强度看最佳已知攻击成本。256 位 ECC 与 3072 位 RSA 大致同为 128 位安全强度 [[6]](#ref-6)。

---

## 最后一句话

RSA 可以浓缩成四步：

**乘积容易拆开难，指数互逆造双钥；OAEP 管加密，PSS 管签名。**

它是一台建立在整数乘法与分解落差上的密码机器：公开的是锁，藏好的是钥匙坯；真正保护通信的，是数论、随机性和工程实现共同守住的边界。

如果想看另一条路线怎样用更短的钥匙达到同等强度，可以读：[椭圆曲线加密到底怎么工作？从有限域点群、标量乘、单向陷门，到 ECDH、ECDSA 与 TLS，一次讲透]({% post_url 2026-12-04-椭圆曲线加密到底怎么工作从有限域点群标量乘单向陷门到ECDHECDSA与TLS一次讲透 %})。

---

## 参考资料

1. <span id="ref-1"></span>**Ronald L. Rivest, Adi Shamir, Len Adleman**《A Method for Obtaining Digital Signatures and Public-key Cryptosystems》，MIT-LCS-TM-082，1977（[MIT DSpace](https://dspace.mit.edu/entities/publication/a2e09fea-6f05-48a5-9ce9-5073dfcde567)）。支持 RSA 原始出处、公开加密密钥不泄露解密密钥，以及签名/验签的最初主张。
2. <span id="ref-2"></span>**IETF**《RFC 8017: PKCS #1: RSA Cryptography Specifications Version 2.2》（[rfc-editor.org](https://www.rfc-editor.org/rfc/rfc8017)）。支持 RSAEP/RSADP/RSASP1/RSAVP1 原语、RSAES-OAEP、RSASSA-PSS、CRT 私钥、PKCS #1 v1.5 兼容定位与填充错误注意事项。
3. <span id="ref-3"></span>**NIST**《SP 800-56B Rev. 2, Recommendation for Pair-Wise Key-Establishment Using Integer Factorization Cryptography》（[csrc.nist.gov](https://csrc.nist.gov/pubs/sp/800/56/b/r2/final)）。支持 RSA 用于两方密钥建立、公钥有效性检查、密钥传输/协商与密钥确认。
4. <span id="ref-4"></span>**NIST**《FIPS 186-5, Digital Signature Standard (DSS)》（[csrc.nist.gov](https://csrc.nist.gov/pubs/fips/186-5/final)）。支持数字签名用于完整性检测、身份认证与签名证据，以及 RSA 签名的标准定位。
5. <span id="ref-5"></span>**IETF**《RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3》（[rfc-editor.org](https://www.rfc-editor.org/rfc/rfc8446)）。支持 TLS 1.3 删除静态 RSA 密钥传输、证书认证与握手密钥绑定等表述。
6. <span id="ref-6"></span>**NIST**《SP 800-57 Part 1 Rev. 5, Recommendation for Key Management: Part 1 – General》（[csrc.nist.gov](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final)）。支持 RSA/ECC 安全强度对照，以及量子计算下 Shor 算法对两类公钥密码的威胁。

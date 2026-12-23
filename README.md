# 编译器设计

**Engineering a Compiler, Third Edition**

中文译注 · Keith D. Cooper、Linda Torczon · Morgan Kaufmann, 2023 · 第三版

[书库首页](https://juanniaoxx.github.io/CS-Books-Chinese/) · [开始阅读](https://juanniaoxx-books.github.io/Engineering-a-Compiler-Chinese/) · [完整目录](https://juanniaoxx-books.github.io/Engineering-a-Compiler-Chinese/contents/) · [术语表](https://juanniaoxx-books.github.io/Engineering-a-Compiler-Chinese/glossary/) · [GitHub 源码](https://github.com/juanniaoxx-books/Engineering-a-Compiler-Chinese)

> 从扫描器到运行时优化：把一条源程序送过编译器前、中、后端的完整工程课。

## 导读

《Engineering a Compiler》第三版把编译器写成一项可亲手构造的工程：从扫描器与语法分析器起步，经过中间表示、语法制导翻译、数据流分析与优化，再落到指令选择、指令调度、寄存器分配与运行时优化。原书在算法、数据结构与工程取舍之间保持平衡，插图与页边旁注也常把抽象机制落到一张小图或一段 ILOC 上。

本译本译出第 1–14 章正文与章末注记，保留章首摘要与关键词；216 幅编号插图及 167 幅无编号示意图均按原书位置保留，原书页边旁注改为随文注释块，并附 912 条中英术语对照。原书习题（Exercises 与 REVIEW QUESTIONS）、附录 A/B、参考文献和索引未译。

**适合读者**：计算机专业本科生与研究生；学习编译原理、程序分析或编译器构造课程的读者；想理解编译器各阶段算法与工程取舍的工程师。

**阅读建议**

- 第 1 章总览编译流程；第 2–3 章是扫描器与语法分析器，讲清词法与语法分析。
- 第 4–7 章连接中间表示、语法制导翻译、过程实现与代码形状。
- 第 8–10 章进入优化导论、数据流分析与标量优化；第 11–14 章处理指令选择、调度、寄存器分配与运行时优化。

## 内容概览

第 1–14 章正文与章末注记，章首摘要与关键词；原书习题（Exercises、REVIEW QUESTIONS）、附录 A/B、参考文献与索引未译。

| 卷 | 主题 | 范围 | 篇数 |
| --- | --- | --- | --- |
| 第 1 卷 | 编译基础与前端 | 第 1–4 章 | 4 |
| 第 2 卷 | 中端与优化 | 第 5–10 章 | 6 |
| 第 3 卷 | 后端与运行时 | 第 11–14 章 | 4 |

<details>
<summary>展开完整章目（14 篇）</summary>

**第一卷　编译基础与前端**

- 第 1 章　编译概述
- 第 2 章　扫描器
- 第 3 章　语法分析器
- 第 4 章　中间表示

**第二卷　中端与优化**

- 第 5 章　语法制导翻译
- 第 6 章　过程的实现
- 第 7 章　代码形状
- 第 8 章　优化导论
- 第 9 章　数据流分析
- 第 10 章　标量优化

**第三卷　后端与运行时**

- 第 11 章　指令选择
- 第 12 章　指令调度
- 第 13 章　寄存器分配
- 第 14 章　运行时优化

</details>

## 译本特色

- 14 章 96 节，38.8 万字；章首摘要与关键词照录，不另写导读。
- 216 幅编号插图与 167 幅无编号示意图（共 383 幅）按原书位置保留；页边旁注改为随文注释块。
- 44 张表格、公式与代码块保留原貌；术语表 912 条，支持中英文反查。
- 原书习题（Exercises、REVIEW QUESTIONS）不译；13 幅仅出现在习题中的编号插图与少量无编号文字碎片亦未纳入正文。
- 术语首次出现写作「中文（English）」，书末[术语表](https://juanniaoxx-books.github.io/Engineering-a-Compiler-Chinese/glossary/)收录 912 条。
- 全文可检索，支持浅色/深色模式、字号调节与阅读进度；插图可点击放大；代码块可一键复制。

## 书库导航

同一书架上的全部书目：

| 分类 | 书目 |
| --- | --- |
| 系统与底层 | [操作系统：三个简单部分](https://juanniaoxx-books.github.io/OSTEP_Chinese/) · [UNIX 环境高级编程](https://juanniaoxx-books.github.io/APUN-Chinese/) · [Linux/UNIX 系统编程接口](https://juanniaoxx-books.github.io/Linux-UNIX-/) · [深入理解计算机系统](https://juanniaoxx-books.github.io/CSAPP-Chinese/) · [计算机程序的构造和解释](https://juanniaoxx-books.github.io/SICP-Chinese/) |
| C++ 语言与工程 | [C++ Primer 第 5 版](https://juanniaoxx-books.github.io/C-Primer_Chinese/) · [Effective C++ 双卷中文译注](https://juanniaoxx-books.github.io/Effective-morden-C-Chinese-Version/) · [C++ 模板：完整指南](https://juanniaoxx-books.github.io/Cpp_Templates-Chinese-Version/) · [C++ 并发编程实战](https://juanniaoxx-books.github.io/C-Concurrency-in-Action-Chinese-Version/) · [STL源码剖析](https://juanniaoxx-books.github.io/STL-/) |
| 数据、网络与算法 | [数据库系统概念](https://juanniaoxx-books.github.io/CMU15445_Book/) · [数据密集型应用系统设计](https://juanniaoxx-books.github.io/DDIA-Chinese/) · [算法导论](https://juanniaoxx-books.github.io/CLRS-Chinese/) · [深入浅出 SQL](https://juanniaoxx-books.github.io/Head-First-SQL-Chinese/) · [计算机网络：自顶向下方法](https://juanniaoxx-books.github.io/ComputerNetwork_Top_to_Down_Chinese/) · [破解编程面试：189 道编程题与解答](https://juanniaoxx-books.github.io/CTCI-Chinese-Version/) |
| 数学基础 | [具体数学](https://juanniaoxx-books.github.io/Concrete-Mathematics-Chinese/) |
| 编译与语言 | **编译器设计** |

## 版权说明

本书译文仅供学习交流。原书版权归 Keith D. Cooper、Linda Torczon 与 Morgan Kaufmann, 2023 所有，请勿用于商业用途。

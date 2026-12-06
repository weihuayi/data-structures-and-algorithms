# D023｜T3.4 收口与 T4 制作候选记录

## T3.4：实施基线

- PR #79 已合并：20cd84dae9eb9c9b00516bdfb144643a5b87f4a2。教师确认 Storyboard v0.3、实施规格 v0.1 和 T3.2 十页原型。
- CP1、四部分、G1–G4、A01–A09 及 40 个稳定 ID 保持。第 33 页保留为一页，分组对照，详细 O3–O6 代价按需查看；正式共享样式下仍需复验。
- 使用 CourseDeck、Section、task_workspace 和标准生成器。无需自定义正式 lesson.js；D023 局部 CSS 不修改公共文件。代码只实现本讲 C11 排序与查找验证，不建设通用索引容器。
- A 类教材题号及同周作业负担为发布阻断项，不阻止其余页面制作；90 分钟是设计估计，尚无试讲证据。

## T4：制作与检查证据

| 质量域 | 已执行结果 | 边界 |
|---|---|---|
| 目标、接续与组织 | 40 页按照已确认四部分实现；共享大纲和起始页从同一 Section 声明生成；README 页表由主源生成 | 学生学习效果尚未评估 |
| 专业与数据 | 独立参照验证插入排序、查找轨迹、AVL 四个状态、Hash 探查及墓碑、Heap、范围边界；比较复杂度按索引键区分 | 不是任意输入算法正确性的形式化证明 |
| 机器验证 | 12 项 Python unittest 通过；GCC C11 严格编译、实际运行和自检通过；主源与 index.html 字节一致；共享结构和页头检查通过 | 完整课程回归尚未执行 |
| 表达与交互 | 便携审阅版由同一 slides.py 和真实 CourseDeck 页面生成；本地 Chromium 两尺寸共 80 个默认态、38 个展开态，未检测到横向溢出、默认纵向溢出或必要任务输入/提问丢失；检查菜单、前后页与连续阅读 | 便携版使用原型视觉壳、MathJax SVG；不是正式 deck.css/deck.js/KaTeX 浏览器测试 |
| 视觉复查 | 全部 40 页默认态概览及关键页截图人工检查；第 33 页初次溢出 14px，调整容器间距后复测通过 | 未经课堂投影及教师正式课件审阅 |
| 作业 | B 程序和任务可执行，A 明确未发布 | A 题号和累计负担仍阻断正式发布 |

共享文件按 GitHub main 读取并核对 Git blob SHA：

- components.py：80c299376021717d9cc787997b87b6de5dd6da76
- headers.py：a438d52b4dac00316558e018d421d12cad6aab7a
- build.py：80cdcd823f56c4654f3cef20355e2e5a7184b9c8

这些文件用于本地构建，不是本轮对共享代码的修改。C11 实测：比较 11、已有记录右移 7、数组写入 12；顺序查找逐项 1/2/3/4/5/6，合计 21；闭区间折半查找 1/3/2/3/3/2，合计 14。

## 待完整仓库验收

**T4 本地制作完成时的状态（历史记录）**：本地执行容器无法解析 GitHub 主机，尚未取得完整仓库及公共浏览器资源。`index.html` 由已核验的真实生成器产生，但未在本地以正式课程公共资源完成全部实际操作。未运行完整 `verify.py`、`check_homework.py`、`review.py`；未形成有效的 `ready-for-teacher-review` 记录。当时尚未提交远程分支或 PR。该描述只对应 T4 本地制作完成时的状态，后续交付见下节。

建议在完整仓库应用补丁，检查 `git diff`，执行：

```bash
python3 tools/deck/build.py D023
python3 -m unittest discover -s course/decks/d023-campus-activity-directory-and-computing-scheme-selection/tests -v
python3 tools/deck/verify.py --base origin/main --screenshots all --output /tmp/d023-t5-review
python3 tools/deck/check_homework.py
```

依据实际报告修订问题，再运行 `review.py init/check`；作业阻断项未关闭前不得将课件作为正式发布成果。T5 完成后进入教师正式审阅、试讲和真实教学。


## T4 后续交付状态（2026-12-06）

- PR #80（`feat/d023-t4-deck`）已合并至 `main`；合并提交：`f253bee020cd2ea21f3c1cd15452cfc53b0c6283`。临时分支随后删除。
- 合并后的 Course AI harness checks 通过；Course deck checks（Actions run #354，run ID `47706117938`）失败。
- 原始验证报告确认：Storyboard 稳定 ID 格式未被识别，导致页面 ID/顺序检查连带失败；D023 第40页未被识别为作业页，`check_homework.py` 报告 `expected one homework page, got 0`。
- 全课程语义测试中，两项作业测试因同一作业页识别问题失败；R7 视觉比例审计覆盖 34 页、3 个视口，共 102 组检查通过。
- 以上是 T4 合并后的历史验证结果，不代表 T5 已完成。后续修订与未决事项记录在 [T5.1 修订记录](t5.1-review.md)。

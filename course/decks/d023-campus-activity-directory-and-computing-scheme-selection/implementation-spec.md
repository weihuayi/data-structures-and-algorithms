# D023｜页面设计规格与工程准备 v0.2

- **阶段**：T3 页面设计规格与工程准备
- **状态**：v0.1 实施规格及代表性原型已由教师确认；v0.2 补充 T5.4 综合审阅发现的专业表达与任务条件，不改变 CP1 或页面结构
- **设计基线**：[Storyboard v0.3](storyboard.md)；教师审阅已完成
- **课程基线**：CP1、四部分结构、G1–G4、A01–A09 均保持
- **范围**：页面身份、页面表达、交互方式、C11 实验接口、验证方案与实施顺序
- **不包含**：正式 HTML 课件、正式 C11 源码、浏览器验证结果或课堂效果结论

---

## 1. T3 的目标与设计决策

T3 将 Storyboard 中的教学职责转换为可实现、可检查的页面规格。目标不是预先决定每页的装饰形式，而是使页面主信息、表示方式、学生操作和质量证据相互对应。

### 1.1 已确定的设计决策

1. **页面身份稳定化**：Storyboard 中 40 个候选 ID 全部沿用为正式实现 ID。除发现实质性页面职责变化外，不因标题润色或视觉调整更名。
2. **四个 Section 单一声明**：使用 <code>CourseDeck</code> 与 <code>Section</code> 声明 M1–M4；大纲和部分起始页由同一声明生成。
3. **页面主源唯一**：<code>slides.py</code> 维护页面顺序、ID、标题、内容、角色、部分归属、目标和活动；<code>index.html</code> 只由构建器生成；README 派生页表由 <code>COURSE.page_plan_markdown()</code> 同步。
4. **优先复用已有公共能力**：使用课程已有 <code>CourseDeck</code>、<code>Section</code>、<code>task_workspace</code>、导航、KaTeX、基础图示和验证工具。不为本讲复制公共框架。
5. **本讲样式局部化**：如需专门表达样式，放在本讲 <code>lesson.css</code>，统一使用 <code>.d23-lesson</code> 命名空间；不修改全局 CSS。
6. **交互从简**：预测—核对任务优先使用原生 <code>task_workspace</code>；解释性补充优先使用原生 <code>details</code>。本阶段不预设新增 JavaScript 播放器，不把静态状态图强行动画化。
7. **C11 范围受控**：程序只验证完整记录的按 ID 直接插入排序、记录身份保持、三项计数，以及六次成功查找的顺序/折半查找轨迹；不实现完整 AVL、Hash 或 Heap。
8. **证据分层**：独立数学推演、程序测试、HTML 构建、浏览器操作、AI 自审、教师审阅和课堂反馈分别记录，不互相替代。

### 1.2 设计依据

- [课程课件共性约定 v4](../../../docs/design/deck-contract.md)：六方面质量、公共模式、必要输入、页面表达与证据边界。
- [Deck 课件修订方法](../../../docs/design/deck-revision-guide.md)：页面认知职责、独立 Storyboard、输入与答案分离、分步演示和交付记录。
- [HTML 课件制作与修订约定](../AGENTS.md)：页面主源、公共组件、C11 编译要求及完成验收。
- [共享课件工具说明](../../../tools/deck/README.md)：当前组件 API、构建、验证、截图和审阅记录命令。
- [D016](../d016-search-order-and-asl/README.md)：查找轨迹与闭区间实现接口。
- [D017](../d017-bst-avl/README.md)、[D018](../d018-hashing/README.md)、[D019](../d019-insertion-and-exchange/README.md)、[D020](../d020-selection-merge-and-synthesis/README.md)、[D021](../d021-campus-computing-practice/README.md)、[D022](../d022-verifiable-computing/README.md)：相关先修、表达和验证实践。引用它们不表示假设学生已经掌握全部内容。

---

## 2. 页面身份与课程结构

### 2.1 正式页面 ID

以下 40 个 ID 直接继承 Storyboard v0.3，不再保留“候选 ID／正式 ID”双套映射。

| 页 | 正式页面 ID | 角色 | Section |
|---:|---|---|---|
| 1 | cover | cover | — |
| 2 | outline | outline | — |
| 3 | part-organization | section | organization |
| 4 | activity-records | content | organization |
| 5 | operation-contract | content | organization |
| 6 | record-key-position | content | organization |
| 7 | task-information | content | organization |
| 8 | hash-mapping | content | organization |
| 9 | heap-priority | content | organization |
| 10 | part-ordering | section | ordering |
| 11 | lookup-organizations | content | ordering |
| 12 | sequential-search-trace | exercise | ordering |
| 13 | binary-search-trace | exercise | ordering |
| 14 | time-range-query | content | ordering |
| 15 | sorting-contract | content | ordering |
| 16 | insertion-sort | exercise | ordering |
| 17 | sorting-cost-counts | content | ordering |
| 18 | c11-insertion-validation | content | ordering |
| 19 | repeated-lookup-cost | content | ordering |
| 20 | asl-and-break-even | content | ordering |
| 21 | ordering-summary | content | ordering |
| 22 | part-dynamic-maintenance | section | dynamic |
| 23 | ordered-array-update | exercise | dynamic |
| 24 | bst-avl-recall | content | dynamic |
| 25 | avl-time-index | content | dynamic |
| 26 | avl-insert-e07 | exercise | dynamic |
| 27 | hash-delete-tombstone | exercise | dynamic |
| 28 | min-heap-boundary | content | dynamic |
| 29 | dual-index-architecture | content | dynamic |
| 30 | dual-index-update | exercise | dynamic |
| 31 | part-cost-and-choice | section | choice |
| 32 | workload-cost-model | content | choice |
| 33 | operation-comparison | content | choice |
| 34 | complexity-conditions | content | choice |
| 35 | static-dynamic-workloads | content | choice |
| 36 | choice-exact-lookup | content | choice |
| 37 | choice-time-range | content | choice |
| 38 | choice-next-activity | content | choice |
| 39 | transfer-literature-catalog | exercise | choice |
| 40 | summary-and-homework | closing | — |

页面角色由 <code>CourseDeck</code> 元数据声明。表中角色是 T3 的实现约定；若实现时发现某页的主要教学职责并非独立练习，应先修订本规格及 Storyboard 映射，再改角色，不能为了适配检查器而误标。

### 2.2 Section 声明规格

| Section ID | 主题 | 核心问题 | 展开范围 |
|---|---|---|---|
| organization | 数据组织与查找 | 同一批记录如何组织，才能支持不同查询任务？ | 活动记录、操作契约、身份/关键字/位置、Hash 与 Heap 的信息边界 |
| ordering | 排序与信息利用 | 建立有序信息需要付出什么代价，又能带来什么收益？ | 组织方式对照、顺序/折半查找、时间范围查询、插入排序、计数与重复查询 |
| dynamic | 动态维护与计算机制 | 数据持续变化时，怎样维护已有的信息组织能力？ | 有序数组、BST/AVL、Hash 墓碑、Heap 与双索引更新 |
| choice | 整体成本与方案选择 | 面对不同工作负载，怎样选择合理的计算方案？ | 成本模型、复杂度条件、工作负载、方案比较与迁移 |

实现时使用 <code>CourseDeck([...])</code>；第 2 页由 <code>COURSE.outline(page_id="outline", title=...)</code> 生成；第 3、10、22、31 页分别调用 <code>COURSE.start_section(section_id, page_id=...)</code>。四个部分起始页不再手写重复的“第几部分”小标题。

---

## 3. 页面表达规格（40 页）

表中“主表示”决定页面的视觉承重对象；“交互”只在能改善学生的预测、理解或核对时使用。除明确标注外，不新增自定义 JavaScript。

### M1｜数据组织与查找

| 页 / ID | 主表示与布局 | 学生活动及交互 | 实现关注点 |
|---|---|---|---|
| 1 cover | 课程封面：完整主题、核心问题、从数据组织到方案选择的主线 | 教师导入，不安排操作控件 | 参照 D018–D020 已形成的封面语法；主题和核心问题不能互相重复 |
| 2 outline | 公共有序大纲：四个主题、四个核心问题、实际页码 | 导航 | 完全由 Section 声明生成；不手写第二份目录 |
| 3 part-organization | 公共部分起始页：完整部分标题、引导问题、必要展开范围 | 阶段转换 | 不输出重复的小号分节标签；正文只保留必要的导入信息 |
| 4 activity-records | 六条完整 Activity 记录表；输入顺序明确 | 识别记录、字段、身份与属性 | 每行是一条完整记录；不得将记录简化成脱离身份的时间或编号 |
| 5 operation-contract | O1–O6 操作契约表，输入与输出分列 | 区分精确查找、范围查询、有序输出、插入、删除、修改 | 范围固定为左闭右开；操作输入不能在后续页面悄然改变 |
| 6 record-key-position | 三层关系图：记录身份、查找关键字、存储位置 | 判断修改 start_time 后身份是否变化 | 明确 E05 是身份标识示例，id 与 (time,id) 是不同关键字，数组下标/槽位/树位置不是身份 |
| 7 task-information | 编号有序视图与时间有序视图并列；映射到 O1/O2 | 指出时间范围查询需要额外维护什么信息 | 两种排序是独立排列；相同时间按 ID 次关键字 |
| 8 hash-mapping | h(k)=k mod 7 的地址计算和线性探查槽位图 | 计算 E08、E15 的候选地址 | 冲突处理是查找过程的一部分；地址不等于查找结果 |
| 9 heap-priority | (time,id) 最小堆结构图，旁列支持/不支持的操作 | 判断堆顶与任意编号查找的区别 | 父子堆序不画成全局有序；堆顶最小不等于支持范围报告 |

### M2｜排序与信息利用

| 页 / ID | 主表示与布局 | 学生活动及交互 | 实现关注点 |
|---|---|---|---|
| 10 part-ordering | 公共部分起始页 | 阶段转换 | 不复制 M2 目录 |
| 11 lookup-organizations | 无序数组、按 ID 有序数组、Hash(id) 三种组织方式对照 | 比较按 ID 精确查找 | 仅比较相同 O1 契约；不能暗示 Hash 保留顺序 |
| 12 sequential-search-trace | 原始输入序列及 E05 顺序查找访问路径 | 先预测比较次数，再展开核对 | 精确为 5 次关键字比较；图示序号与数组位置分离 |
| 13 binary-search-trace | 按 ID 排序的六项数组，逐行显示 low/high/mid/比较结果 | 先预测查找路径，再展开完整轨迹 | 严格使用 D016 闭区间实现；E05 路径 E08→E03→E05，共 3 次 |
| 14 time-range-query | 时间有序视图、[10:00,14:00) 边界及输出区间 | 判断首条命中、连续输出和停止条件 | E03、E12、E15 属于结果；E05 恰在右端点，不纳入 |
| 15 sorting-contract | 稳定排序与按 (time,id) 复合关键字排序对照 | 解释两种排序结果为何不同 | 稳定性不能与复合关键字排序混为一谈；记录身份始终保留 |
| 16 insertion-sort | 输入 [8,15,3,9,5,12] 的直接插入排序状态序列 | 独立完成一轮插入，随后核对 | 同一输入和同一记录身份贯穿状态；不要只展示最终 ID 序列 |
| 17 sorting-cost-counts | 比较、已有记录右移、数组元素写入三列计数 | 核对每项计数口径 | 11、7、12 分别对应不同事件；临时变量赋值不计入数组写入 |
| 18 c11-insertion-validation | Activity 结构体、明确的 ID 升序条件、程序字段映射、编译/运行命令与预期输出 | 先预测，再本地运行，再核对 | 完整记录随数组元素移动；不做小样本耗时排名；不要求仓库 push |
| 19 repeated-lookup-cost | 六个目标的顺序/折半查找比较次数表，逐项加总 | 检查总数是否由逐项轨迹支持 | 顺序合计 21，折半合计 14；折半结果与 D016 闭区间实现一致 |
| 20 asl-and-break-even | 成功 ASL 与两种盈亏模型公式分层呈现 | 先判断假设，再展开推导 | 等概率假设必须可见；只统计比较与“比较+数组写入”是不同模型 |
| 21 ordering-summary | 建立有序信息—重复利用—动态维护成本的关系链 | 口头归纳 M2 | 不新增复杂度表；为 M3 的动态维护建立问题入口 |

### M3｜动态维护与计算机制

| 页 / ID | 主表示与布局 | 学生活动及交互 | 实现关注点 |
|---|---|---|---|
| 22 part-dynamic-maintenance | 公共部分起始页 | 阶段转换 | 明确由静态信息组织转向动态更新 |
| 23 ordered-array-update | 初始时间有序数组及 O4/O5/O6 三组前后状态 | 先预测插入、删除、修改后的序列 | 只按 (time,id) 解释有序数组；不虚构未推导的移动次数 |
| 24 bst-avl-recall | BST 顺序性质与 AVL 高度约束并列，辅以小型树图 | 判断两种约束分别保证什么 | BST 不保证高度平衡；AVL 仍保持 BST 顺序 |
| 25 avl-time-index | 时间 AVL 初始树、复合关键字和中序序列 | 核对中序是否等于时间有序视图 | 树必须与 K_t=(start_time,id) 一致；构造顺序作为补充，不作为唯一 AVL 形态的普遍主张 |
| 26 avl-insert-e07 | 插入前树、插入路径、失衡点、左旋前后树 | 先预测失衡位置和修复，再核对 | E07 插入导致 E08 的 RR 失衡；对 E08 左旋；橙色结点有文字说明，旋转图与中序序列一致 |
| 27 hash-delete-tombstone | Hash 槽位图、DELETED 标记、E09 探查路径 | 预测删除后查找是否提前终止，再核对 | 路径为 2→3→4；DELETED 不等于 EMPTY；E07 插入到槽位 0 |
| 28 min-heap-boundary | (time,id) 最小堆图与操作能力矩阵 | 判断获取下一条记录与范围查询的区别 | 只承诺查看最小、插入、删除堆顶；任意 ID 定位需扫描 |
| 29 dual-index-architecture | 单一权威记录集合连接 Hash(id) 与 AVL(time,id) 两个索引的结构图 | 说明两种索引各自维护的信息 | 图中显式区分权威记录、索引映射和排序关系；不能画成两份互不关联的数据副本 |
| 30 dual-index-update | O4/O5/O6 三组更新时序与关键状态；删除/修改后的 AVL 结果按需展开 | 预测每一步索引如何变化，核对一致性 | 先 Hash 定位，再维护 AVL 旧键/新键；每一步说明成功后两个索引仍指向同一权威记录 |

### M4｜整体成本与方案选择

| 页 / ID | 主表示与布局 | 学生活动及交互 | 实现关注点 |
|---|---|---|---|
| 31 part-cost-and-choice | 公共部分起始页 | 阶段转换 | 从单次操作代价转入工作负载下的整体成本 |
| 32 workload-cost-model | 状态依赖成本向量与工作负载近似模型；明确 W、操作类型集合、次数和平均代价的角色 | 解释状态 S、操作 o、操作次数 N 和平均成本的角色 | 各可累加计量分量分别计算；空间单独记录峰值，不与操作次数未经定义直接相加 |
| 33 operation-comparison | O1/O2 主比较表；O3/O4/O5/O6 按需补充；动态输入契约说明 | 对照查询能力，并按 ID 分析动态更新 | 关键高风险页面；必须标注索引关键字、扫描成本、期望/最坏条件；最小堆任意 ID 删除须计入定位和堆序恢复成本 |
| 34 complexity-conditions | O、Ω、Θ 定义和最坏/期望/摊还/输出敏感等条件对照 | 给复杂度结论补充成立条件 | 渐近符号与分析情形分开解释；符号说明可按需展开但不隐藏核心定义 |
| 35 static-dynamic-workloads | 静态目录与持续更新目录两种工作负载矩阵 | 判断工作负载变化是否改变方案 | 明确查询频率、更新频率、范围输出和空间约束 |
| 36 choice-exact-lookup | 无序数组、ID 有序数组、Hash(id) 条件比较 | 针对精确查找给出选择与理由 | 期望与最坏保证、建立/更新成本必须同步呈现 |
| 37 choice-time-range | 静态时间有序数组与动态 AVL(time,id) 对照 | 选择范围查询方案 | 结果规模 k 必须出现；建立、更新与范围输出成本分开 |
| 38 choice-next-activity | 最小堆结构和操作边界 | 判断“持续获取下一条最早记录” | 与范围查询、全量有序输出明确区分 |
| 39 transfer-literature-catalog | 静态/动态文献目录两个情境、字段表和任务区 | 独立定义记录、查询、工作负载和方案 | 明确 DOI 外部标识与内部 record_id；说明缺失 DOI、重复收录映射及作者/关键词索引边界 |
| 40 summary-and-homework | 四条核心认识总结；A/B 作业、运行命令和提交要求 | 复述、明确课后任务 | A 类教材题号和 D022/D023 同周负担均为发布阻断项；不得用占位题号伪装正式作业 |

---

## 4. 关键页面的统一表达模式

### 4.1 封面、大纲和部分起始页

- 封面保留课程系列的稳定视觉语法：主题、一个主问题、必要的课程信息。
- 大纲使用公共有序导航，不自行拼装第二套导航。
- 部分起始页只承担阶段转换和主问题引入，不复制后续内容页的全部解释。
- 封面、起始页与结束页的视觉语法应与 D018–D020 保持可识别的课程连续性，但不要求机械复刻局部布局。

### 4.2 表示和结构图

本讲需要的局部表达原语：

- activity_table：完整活动记录及操作契约；
- sequence_view：原始顺序、ID 顺序、时间顺序；
- array_view：数组下标、记录身份、当前比较/移动/固定状态；
- hash_slots：槽位、EMPTY/DELETED/OCCUPIED、探查序列；
- tree_view：BST/AVL/Heap 的结点、父子边、关键字和当前状态；
- index_architecture：权威记录与两个索引之间的引用关系；
- cost_table：操作、索引关键字、查询保证、更新成本及条件。

这些首先是本讲 slides.py 中的表达函数，不自动成为共享组件。只有后续多讲反复出现且有稳定语义、测试和维护收益时，才评估上移到 tools/deck/。

图示的状态含义不能只靠颜色。必须有标签、图例或相邻文字说明。数组下标、记录 ID、Hash 槽位和树位置使用不同的视觉字段，不得复用同一数字标签造成歧义。

### 4.3 预测—核对工作区

需要学生先独立推断的页面使用公共 task_workspace：

- 输入区：完整题目、初始状态、操作规则、必要图/表/代码；
- 提问区：一个明确可作答的问题；
- 答案区：完成产物、逐步理由、适用条件和边界。

答案展开后，原题、条件、初始状态和待对照代码继续可见。不得把必要输入放入答案折叠区。页面 12、13、16、23、26、27、30、39 优先按这一模式设计；其他页按真实活动需要选择，不机械套用。

### 4.4 解释性支持

- 页面 20：ASL 假设、计数模型与盈亏推导可按需展开。
- 页面 30：AVL 删除和关键字修改的完整树形过程按需核对。
- 页面 34：O、Ω、Θ 的严格定义和分析情形可通过原生 details 提供补充说明；核心区别仍须在默认页面可见。
- 不默认引入 D022 专用弹出层脚本。若后续发现某条说明确实需要短弹出示例，应单独验证键盘、焦点、打印和翻页行为后再决定。

---

## 5. C11 程序工程规格

### 5.1 文件与职责

建议正式源文件：

<code>code/activity_directory_demo.c</code>

程序只承担 Storyboard 6.1 规定的验证范围，不扩展成通用数据管理系统。

### 5.2 数据结构与输入映射

<code>Activity</code> 结构包含两个字段：<code>id</code> 和 <code>start_time</code>（分钟数）。六条输入记录按 Storyboard 的原始顺序：

| 输入顺序 | id | start_time（分钟） | 图示标签 |
|---:|---:|---:|---|
| 1 | 8 | 540 | E08 |
| 2 | 15 | 780 | E15 |
| 3 | 3 | 630 | E03 |
| 4 | 9 | 960 | E09 |
| 5 | 5 | 840 | E05 |
| 6 | 12 | 780 | E12 |

程序排序关键字是 id，完整 Activity 记录随元素移动；时间字段用于验证记录身份保持，不作为本次插入排序的主排序关键字。

### 5.3 最小功能

1. 对完整 Activity 数组执行直接插入排序，按 id 升序。
2. 统计关键字比较次数、已有记录右移次数、数组元素写入次数。
3. 对六个目标 ID 分别执行顺序查找与折半查找，输出逐项比较轨迹。
4. 折半查找必须使用 D016 同一闭区间实现：low <= high，mid = low + (high - low) / 2。
5. 输出可读的输入、排序结果、字段映射和计数；--self-test 执行确定性断言。
6. 不测量或比较六条记录的真实运行时间；不把程序赋值次数混入数组元素写入计数。

### 5.4 确定性验收值

| 项目 | 预期结果 |
|---|---|
| 输入 ID | 8, 15, 3, 9, 5, 12 |
| 排序 ID | 3, 5, 8, 9, 12, 15 |
| 对应 start_time | 630, 840, 540, 960, 780, 780 |
| 关键字比较 | 11 |
| 已有记录右移 | 7 |
| 数组元素写入 | 12 |
| 六次顺序查找 | 1, 2, 3, 4, 5, 6；合计 21 |
| 六次折半查找 | 1, 3, 2, 3, 3, 2；合计 14 |

测试必须核对逐项结果，而不只核对总和。排序后每个 ID 的 start_time 必须与原记录映射一致，防止只移动 ID 而破坏完整记录。

### 5.5 编译和运行接口

编译命令固定为 <code>gcc -std=c11 -Wall -Wextra -Werror -pedantic code/activity_directory_demo.c -o d023_demo</code>；运行入口为 <code>./d023_demo</code> 和 <code>./d023_demo --self-test</code>。

运行路径以仓库根目录作为示例当前目录；学生可以在个人本地目录使用等效命令，不要求 GitHub 推送或在仓库中完成作业。

### 5.6 测试分工

- C 程序内置自检：指定输入、输出、计数和记录字段映射。
- Python 独立参照测试：独立复算插入排序和两种查找的逐项结果；避免只用同一 C 函数生成预期答案。
- 结构状态测试：独立核对 AVL 初始树、E07 插入、E03 删除、E12 关键字修改后的中序序列与平衡条件；核对 Hash 探查和墓碑语义；核对 Min-Heap 的父子堆序。
- 页面测试：检查稳定 ID、顺序、Section 归属、题目/输入/答案关系、关键表格和公式是否与规格一致。

AVL、Hash、Heap 的测试是教学状态和图示数据的独立参照，不要求生产级完整容器实现。

---

## 6. 本讲局部视觉规格

### 6.1 样式边界

- 本讲局部样式统一置于 lesson.css，根命名空间为 .d23-lesson。
- 页面结构尽量复用课程基础排版和已有组件；不覆盖全局 h1/h2/table/pre/button 等选择器。
- 同一行并列的同层级信息块使用 Grid/Flex 等稳定布局；高度由内容自然决定，避免固定高度裁切。
- 窄屏降级为单列；宽表优先调整列宽和信息层次，不以横向溢出或极小字号解决。
- 数学公式使用课程 KaTeX；C11 代码保留代码语义，不包装成数学表达式。

### 6.2 投影与阅读检查

至少检查 1280×720、1440×900 两种尺寸。默认态重点检查投影布局、标题与主信息层级、后排可读性。答案展开态可以纵向滚动，但必须保持必要输入可见/可达，无横向溢出、裁切、遮挡及无关区域异常增高。

打印态保留题目和必要输入，隐藏答案正文及不适合打印的交互控件。键盘可访问性、焦点可见和原生控件语义必须保留。

### 6.3 高风险页面原型门槛

正式实现前先制作并审阅下列代表性页面原型：

| 原型 | 页面 | 要验证的问题 |
|---|---|---|
| P1 | 1、2、3 | 封面、大纲、部分起始页的课程视觉连续性和信息职责 |
| P2 | 13 | 查找轨迹表、数组状态与必要公式能否清楚共存 |
| P3 | 18 | C11 代码、命令、字段映射与结果核对的版面密度 |
| P4 | 26 | AVL 插入前后树图、失衡路径和旋转说明是否清晰 |
| P5 | 30 | 双索引操作次序、树形核对内容和权威记录关系能否表达完整 |
| P6 | 33 | 双复杂度表、动态输入契约说明在投影尺寸下是否可读 |
| P7 | 39、40 | 独立迁移任务和正式 A/B 作业能否保留完整输入与提交边界 |

页面 33 是最高密度风险页。原型若不能在不缩小关键字号、不隐藏必要条件的情况下清楚呈现，应提出拆分或调整信息层级的方案，先经教师确认，再改变 Storyboard 页数或职责。不得在实现中静默删减复杂度边界。

原型用于验证表达，不成为第二套正式课件主源；原型确认后将有效实现迁移到正式 slides.py，原型不长期并列维护。

---

## 7. 工程目录与源文件组织

正式 D023 目录目标结构：

- README.md
- storyboard.md
- implementation-spec.md
- slides.py
- index.html（由 build.py 生成）
- lesson.css（本讲局部样式；确有需要时建立）
- code/activity_directory_demo.c
- tests/test_d023_models.py
- tests/test_d023_slides.py
- tests/test_d023_c_program.py

目录不要求为凑结构提前建立空文件。只有实际需要时才创建 lesson.css、code/ 和 tests/。

### 7.1 slides.py 组织

建议保持清晰的局部层次：

1. 导入课程公共组件，声明 DECK_ID="D023"、TITLE、MATH=True。
2. 声明四个 Section。
3. 定义本讲可复用的 HTML 表达函数：段落、数学式、信息卡、并列块、记录表、数组、树图、任务区。
4. 定义统一案例常量和各页面状态数据，避免同一页面内手工重复写出互相冲突的状态。
5. 按 Storyboard 顺序注册 40 页，显式提供稳定 ID、role、section、goal、activity。
6. 调用 COURSE.finalize()，生成 SLIDES 和页面 ID 清单。
7. 由 COURSE.page_plan_markdown() 同步 README 派生页表。

页面表达函数留在 D023，除非未来多个 Deck 出现相同稳定需求，不提前抽象进共享工具。

### 7.2 本讲是否需要 lesson.js

当前设计不要求自定义播放器。数组、Hash、AVL、Heap 的主要任务是理解状态和关系，静态前后状态、任务区和可展开说明已能承载。

只有当原型证明手动步骤控制能显著支持某个不可替代的学习任务时，才新增本讲 lesson.js；届时必须定义状态模型、非法操作、前后/重置、翻页清理、键盘和浏览器测试。不能仅为增加交互感而引入 JavaScript。

### 7.3 README 与 Storyboard 的维护边界

- README：教学问题、四部分、G1–G4、先修接口、状态、证据边界、实现入口和派生页表。
- Storyboard：认知路径、统一案例、数据契约、专业结果、逐页职责和教学预算。
- implementation-spec：正式页面身份、页面表达/交互规格、工程接口、验证计划和未决阻断。
- slides.py：实际页面顺序、内容、元数据和页面实现。
- index.html：生成物，不手工编辑。

---

## 8. T3 执行顺序与验收门槛

| 子任务 | 工作内容 | 交付与验收 |
|---|---|---|
| T3.1 | 固定 40 个页面 ID、四个 Section、逐页表达与交互规格 | 本文件；ID 唯一、连续、映射完整，未改变 CP1 |
| T3.2 | 制作 P1–P7 代表性页面原型 | 关键页面在 1280×720、1440×900 可读；必要输入、公式、表和树图无裁切 |
| T3.3 | 固定 C11 程序接口、数据映射和独立预期结果 | C11 契约、逐项结果表、测试设计；不扩张程序范围 |
| T3.4 | 工程方案审查与 T3 Checkpoint | 页面规格、原型、程序契约、未决事项和 T4 任务边界清楚 |

T3 完成的最低条件：

- 40 个正式页面 ID 与 Storyboard 一一对应；
- 四个 Section 与大纲/起始页职责确定；
- 页面主表示、学习活动、交互方式和关键正确性约束明确；
- 高风险页面原型经过教师审阅；
- C11 输入、输出、计数、命令和独立测试预期明确；
- 没有为了页面效果擅自修改专业结论、课程目标或教学边界；
- 未决阻断项被显式记录，不伪装成已解决。

---

## 9. 未决阻断与风险

### 9.1 A 类教材作业

当前未取得教师实际使用的教材原件和版本。不得猜测章节、题号或题面。正式发布前必须核对原件、题目内容、答案范围及与 D016–D020 的重复情况。

### 9.2 D022/D023 同周作业负担

已核验 D022 当前正式课件的作业接口：A 为第 7 章选择题（2）及第 8 章选择题（1）（12）（13）；B 要求在容量 4、观察区间 [0,30) 内自构造不超过 6 条有效记录，使峰值为 2、恰有两个不相连的峰值时段，且至少一个座位有两条不重叠记录；学生需修改 C11 程序的 custom 数组，在本地编译运行并核对。

D023 的 B 任务需要完成插入排序与六次查找预测—运行—核对；D023 A 仍待教材核验。因此当前不能断言两讲合计满足每周 1–2 小时目标。正式发布前应按学生实际操作步骤估计时间，并结合助教收取周期复核。

### 9.3 高密度与专业风险

- 第 20 页：ASL 假设、两种成本模型和盈亏阈值需区分。
- 第 25–30 页：AVL 构造、旋转、删除、关键字修改和双索引一致性必须用独立状态参照核对。
- 第 33 页：复杂度表及动态操作说明存在投影密度风险。
- 第 39 页：迁移题必须保持输入和问题完整，不能把提示写成答案。
- 第 40 页：作业页面不能在 A 题号未核验时发布为完整正式任务。

### 9.4 证据边界

本规格完成只说明工程设计准备达到可审阅状态，不代表原型已经验证、HTML 已完成、C11 程序正确、教师已确认原型或课堂效果已成立。

---

## 10. T4 的进入条件

T3 Checkpoint 通过后进入正式课件制作：

1. 在正式 slides.py 中实现页面和稳定元数据；
2. 按需建立本讲局部样式和 C11 源码；
3. 生成 index.html，同步 README 派生页表；
4. 执行数学/算法独立核对、C11 编译与测试、结构检查、浏览器完整操作、投影和视觉自审；
5. 修订后更新绑定当前内容指纹的交付审阅记录；
6. 提交可供教师审阅的 HTML 课件成果。

T4 不自动解决教材题号和同周作业负担；这两项仍是正式发布阻断项。

---

**T3 的核心判断：** Storyboard 负责说明“为什么这样教、每页形成什么认识”；页面设计规格负责说明“用什么表示和交互承载这些认识”；slides.py 才负责把规格变成可运行的正式课件。三者相互约束，但不互相替代。

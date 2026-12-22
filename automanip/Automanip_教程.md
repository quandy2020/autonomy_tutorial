# Automanip 教程

> 机械臂规划执行栈 · bolza 最优控制 · 示例与可视化 · 执行约定

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/src/automanip |
| 参考文档 | docs/source/09_Control/05_manipulation.md、automanip/README.md、automanip/automanip/README.md、examples/README.md |
| 前置知识 | 机器人运动学、最优控制基础（bolza 章） |
| 建议学时 | 2 小时 |

## 导读

按使用顺序组织：先发一条规划请求看轨迹出来（第 1–2 章），再选规划器、理解适配器链为什么不能换序，然后才是自己写一个最优控制问题交给 bolza 求解（第 3 章），最后在 autoviz 里看到模型与轨迹，以及参数与排障。每一章都尽量给「你在终端或代码里敲什么、期望什么」。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

## 如何使用本教材

先问这一页回答什么，再找图里的因果，最后用验证命令确认。

| 步骤 | 做什么 | 落在哪里 |
|---|---|---|
| 01 问题 | 这一章要回答什么 | 章扉页「本章问题」 |
| 02 直觉 | 先建立可复述的心智模型 | 章首导读图 |
| 03 形式化 | 定义、接口、协议与公式 | 机制图与接口表 |
| 04 例子 | 代码、终端与真实案例 | 代码页与终端记录 |
| 05 边界 | 何时不适用、失败与代价 | 边界图与常见误解 |
| 06 验证 | 用命令与判据确认结果 | 验证判据与追溯表 |
| 07 小结 | 带走结论与遗留问题 | 章末复盘 |

**每一页怎么读**

- 标题定位：先读页标题，确认这一页回答哪个问题。
- 图为主证：先看页眉读图结论，再回图里找因果。
- 表为契约：接口、决策与追溯，以表格字段为准。
- 验证收口：每章末用「约束 → 设计 → 验证」自检。
- 七步动线：章扉页页底七枚色块，实色 = 本章正文讲到该阶段，灰框 = 未覆盖，由章末复盘兜底。

**符号与证据口径**

- 图 X-Y：章号-序号，图注说明机制或证据来源。
- 读图结论：蓝色标签，一句话给出图的判断。
- 黄色结论条：边界或结论，取自文档、源码或实测。
- 待确认：仓库内未核实，不得当作最终结论。
- 等宽字（如 `命令`）：可直接复制执行。

> 一句话：每章从「本章问题」出发，到「章末复盘」收口；先图后字，先结论后证据。

## 目录

1. [第 1 章 机械臂规划栈的边界与默认行为是什么？](#第-1-章-机械臂规划栈的边界与默认行为是什么)
   - 两个子包、与 MoveIt2 对照、目标边界、进程与二进制
2. [第 2 章 一条规划请求怎样变成带时间律的轨迹？](#第-2-章-一条规划请求怎样变成带时间律的轨迹)
   - 规划流水线、六个适配器、四类规划器、时间参数化
3. [第 3 章 bolza 来自哪里，支持哪些 OCP 求解器？](#第-3-章-bolza-来自哪里支持哪些-ocp-求解器)
   - 求解器族、十个模块、Problem 用法、MPC 与 MRT、与 OCS2 差异
4. [第 4 章 六个 OCP 示例如何把模型、轨迹与目标送到 autoviz？](#第-4-章-六个-ocp-示例如何把模型轨迹与目标送到-autoviz)
   - 六个示例、编译与运行、autoviz 配置、话题表、资源解析
5. [第 5 章 软件联调默认值离真机还差哪几步？](#第-5-章-软件联调默认值离真机还差哪几步)
   - 规划约定、执行约定、取消协议与 Servo、回归验证
6. [第 6 章 编译之后，autoviz 与 demo 谁先起？看不到模型先查哪里？](#第-6-章-编译之后autoviz-与-demo-谁先起看不到模型先查哪里)
   - 规划栈参数、失败模式、启动顺序（编译先行）

### 导读 · 图 0-1 六个问题，一张图：Automanip 是什么、为什么、怎么用

![从使用者视角出发：每个问题一句话答案，右侧标出对应章节](images/diag_amp_sixq.png)

**读图结论**：从使用者视角出发：每个问题一句话答案，右侧标出对应章节

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

导读图。左列：是什么——机械臂规划执行栈 + OCP 子库 bolza：动作请求进，关节轨迹出；解决什么问题——机械臂要规划、要时间参数化、要最优控制求解器；有什么好处——四类规划器 + 六个适配器 + bolza 五族求解器 + 六个示例。右列：给谁用——机械臂算法、OCP / MPC 开发、仿真联调、可视化调试；怎么用——发 /automanip/move → 看轨迹；示例编译运行；autoviz 看模型；和谁配合——automsgs 定类型、autolink 传动作与轨迹、autoviz 看、autonomy 下任务。右侧标出展开章节；先看总图，再按章深入。

### 导读 · 图 0-2 是什么：机械臂规划执行栈 + OCP 子库 bolza

![一条流水线：动作请求 → 场景与模型 → 规划器 → 适配器链 → 时间参数化 → 执行](images/diag_amp_what.png)

**读图结论**：一条流水线：动作请求 → 场景与模型 → 规划器 → 适配器链 → 时间参数化 → 执行

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

链路：动作请求（/automanip/move MotionPlanRequest） → 规划器（pilz / ompl chomp / stomp） → 适配器链（六个适配器 顺序固定） → 时间参数化（解出 $s(t)$ 速度加速度在限内） → 执行（/arm_controller/ joint_trajectory）。五条特征：四类规划器——pilz / ompl / chomp / stomp 按场景选；六个适配器——起点补齐 → 加密采样 → 时间参数化 → 校验；bolza 求解器——DDP / SQP / IPM / SLP / MPC，源自 OCS2；六个示例——每个示例一个 OCP，改目标方式明确；可视化——URDF、关节、轨迹、目标经 autolink 发给 autoviz。关键数字：4 类规划器——pilz · ompl · chomp · stomp；6 个适配器——顺序不能随意换，跳过即失效；5 族求解器——DDP · SQP · IPM · SLP · MPC。边界：automanip 管机械臂的规划与执行；通用最优控制问题交给 bolza 求解。

### 导读 · 图 0-3 解决什么问题：机械臂规划的六个现场，每个坑对应一条机制

![左边每一个坑，都对应 automanip 的一条机制和一个确定的结果](images/diag_amp_pain.png)

**读图结论**：左边每一个坑，都对应 automanip 的一条机制和一个确定的结果

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

六组对应：机械臂没有统一规划入口 —— /automanip/move 动作 + MotionPlanRequest，得到「一条请求走完整条流水线」；几何路径有了但没有时间律 —— 适配器链 + time_parameterization，得到「轨迹带时间戳，控制器可执行」；适配器换序 / 跳过就失效 —— 默认六步顺序固定，得到「跳过 time_parameterization 控制器无法执行」；自己写 OCP 门槛高 —— bolza::Problem + 十个模块，得到「五个求解器族可选」；看不到模型与轨迹 —— URDF、关节、轨迹经 autolink 发给 autoviz，得到「在 autoviz 里看模型与轨迹」；执行中要取消 / 接管 —— 取消协议与 Servo，得到「状态机明确，可中断可接管」。共同机制：几何路径与时间律分开解，适配器链保证顺序，bolza 负责最优控制。

### 导读 · 图 0-4 有什么好处：四类规划器、六个适配器、bolza 求解器

![收益落在使用者手里：选得动、算得出、看得见、停得下](images/diag_amp_benefit.png)

**读图结论**：收益落在使用者手里：选得动、算得出、看得见、停得下

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

六条收益：四类规划器——pilz / ompl / chomp / stomp 按场景选；六个适配器——起点补齐 → 加密采样 → 时间参数化 → 校验；bolza 求解器——DDP / SQP / IPM / SLP / MPC，源自 OCS2；六个示例——每个示例一个 OCP，改目标方式明确；可视化——URDF、关节、轨迹、目标经 autolink 发给 autoviz；执行约定——起点、执行检查、话题控制器、Servo、取消协议。代价：适配器顺序不能随意换；跳过 time_parameterization 轨迹只有几何没有时间戳。

### 导读 · 图 0-5 给谁用：六类角色，各看各的一张图

![同一套规划栈，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章](images/diag_amp_who.png)

**读图结论**：同一套规划栈，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

六类角色与第一站：机械臂算法（规划器选型与适配器链，第 2 章）；OCP / MPC 开发（bolza::Problem 与求解器族，第 3 章）；示例上手（六个示例编译运行，第 4 章）；可视化调试（autoviz 配置与话题表，第 4 章）；执行联调（规划与执行约定、取消协议，第 5 章）；排障（参数表与失败模式，第 6 章）。判断自己属于哪类：看你现在手头是「选规划器」「写 OCP」「跑示例」还是「排障」。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过](images/diag_amp_how.png)

**读图结论**：从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

四条路径（入口 → 通过判据）：1 发一条规划请求——动作请求进，轨迹出，入口 /automanip/move (MotionPlanRequest)，通过判据「轨迹发到 /arm_controller/joint_trajectory」；2 选规划器——四类规划器按场景选，入口 pilz / ompl / chomp / stomp，通过判据「几何路径 $q(s)$ 生成」；3 写一个 OCP——bolza::Problem 交给求解器，入口 bolza::Problem / DDP / SQP / IPM / SLP / MPC，通过判据「求解收敛，轨迹可用」；4 看模型与轨迹——autoviz 订阅话题，入口 autoviz 配置 + 话题表，通过判据「模型、关节、轨迹、目标可见」。所有路径的前提：先确认 autolink 在跑，动作与话题通道名对得上。

### 导读 · 图 0-7 和谁配合：Automanip 在通道上接任务、发轨迹

![对上游接规划请求，对下游发关节轨迹；求解器 bolza 在库内，可视化走 autoviz](images/diag_amp_integ.png)

**读图结论**：对上游接规划请求，对下游发关节轨迹；求解器 bolza 在库内，可视化走 autoviz

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

配合关系：automsgs 给它「消息类型（MotionPlanRequest / JointTrajectory）」，收它「按类型收发」；autolink 给它「动作与通道、launch」，收它「动作请求 / 轨迹发布」；bolza 给它「OCP 求解（DDP / SQP / IPM / SLP / MPC）」，收它「问题定义与解」；autoviz 给它「模型、关节、轨迹、目标」，收它「话题数据」；autonomy 给它「上层任务（去 B 点 / 抓取）」，收它「规划请求」。要点：消息类型由 automsgs 定义，动作与通道由 autolink 承载，模型与轨迹在 autoviz 看。

### 导读 · 图 0-8 使用者导航：按你要做的事找章节

![四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过](images/diag_amp_nav.png)

**读图结论**：四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。发一条规划请求看轨迹 → 第 2 章 → /automanip/move (MotionPlanRequest) → 轨迹发到 /arm_controller/joint_trajectory；选规划器 → 第 2 章 → pilz / ompl / chomp / stomp → 几何路径 $q(s)$ 生成；写一个 OCP 交给 bolza → 第 3 章 → bolza::Problem + 五族求解器 → 求解收敛；跑示例 / 看可视化 → 第 4 章 → 编译示例 + autoviz 话题表 → 模型与轨迹可见；执行联调 / 取消 → 第 5 章 → 执行约定 + 取消协议 + Servo → 可中断可接管；参数与排障 → 第 6 章 → 参数表 + 失败模式 → 定位到某一项。第一次用按从上往下走（第 2 章发一条规划请求）；已经在用，直接按任务跳章。

---

## 第 1 章 机械臂规划栈的边界与默认行为是什么？

*机械臂规划 / 执行栈加 OCP 子库 bolza；MoveIt 同构但依赖与接口不同*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 机械臂规划栈的边界与默认行为是什么？ |
| 学习目标 | 01. 说清 automanip 两个子包的职责<br>02. 对照 MoveIt2 指出同构与差异<br>03. 说出默认规划组、规划器与动作入口 |
| 前置知识 | CMake、C++17；机器人运动学与 URDF 基础 |
| 核心概念 | 两个子包 · MoveIt2 对照 · 目标边界 · 进程与二进制 · bolza 子库 |
| 机制 | automanip 起一个 MoveIt 同构的规划与执行服务，默认加载 test_arm 的 URDF / SRDF、规划组 arm、pilz_ptp 与 kdl，轨迹发到 /arm_controller/joint_trajectory。 |
| 案例 | 图 1-2 说明与 MoveIt2 的关系，图 1-4 列出进程与二进制，图 1-5 用 MoveIt2 官方动图作对照。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

默认行为：automanip 起一个 MoveIt 同构的规划与执行服务，默认加载 test_arm 的 URDF / SRDF、规划组 arm、pilz_ptp 规划器与 kdl 运动学；轨迹发到 /arm_controller/joint_trajectory，动作入口是 /automanip/move。

### 问题 · 图 1-1 两个子包

![规划栈借鉴 MoveIt 的分层：model/ 管 URDF/SRDF 与正运动学，motion/ 分碰撞、动力学、执行、运动学、场景与伺服，dispatch/ 提供动作服务与 MoveGroup 风格接口。](images/diag_amp_1_1.png)

**读图结论**：规划栈借鉴 MoveIt 的分层：model/ 管 URDF/SRDF 与正运动学，motion/ 分碰撞、动力学、执行、运动学、场景与伺服，dispatch/ 提供动作服务与 MoveGroup 风格接口。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 子包 | 路径 | 职责 |
|---|---|---|
| 规划执行栈 | automanip/ | 模型、规划、流水线、执行、动作服务 |
| OCP 求解器 | bolza/（libbolza） | DDP、IPM、Frank-Wolfe、MPC 等最优控制 |

### 形式化 · 图 1-2 与 MoveIt2 的关系

![相对 MoveIt2：算法与接口高度同构，但不是全量产品等价。](images/diag_amp_1_2.png)

**读图结论**：相对 MoveIt2：算法与接口高度同构，但不是全量产品等价。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 维度 | 说明 |
|---|---|
| 算法与接口 | 高度同构：规划组、规划器、适配器链、MoveGroup 风格接口 |
| 产品等价 | 非全量等价；Setup GUI / Bullet / warehouse / RViz 明确不做 |
| 布局 | 对齐 autonomy/planning：根目录 Server/main，common/ 接口，planner/<algo>/ 仅算法分桶 |
| 类型 | 直接使用 automsgs::msgs::* 与 automanip/proto，不以平行 POD 定义 |
| 插件 | 文件尾 AUTOLINK_PLUGIN_MANAGER_REGISTER_PLUGIN，别名在 plugin_ids.hpp / plugin_registry.cpp |

### 形式化 · 图 1-3 目标边界

![固定工位 runtime 已实现规划与反馈监控，真机验收待完成；Setup GUI、Bullet、warehouse、RViz 明确不做，驱动力矩施加在模块外。](images/diag_amp_1_3.png)

**读图结论**：固定工位 runtime 已实现规划与反馈监控，真机验收待完成；Setup GUI、Bullet、warehouse、RViz 明确不做，驱动力矩施加在模块外。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 目标 | 状态 |
|---|---|
| 固定工位 runtime | 已实现规划和反馈监控，真机验收待完成 |
| Setup GUI / Bullet / warehouse / RViz | 明确不做 |
| 驱动固件力矩施加 | 模块外（订阅 effort_command） |
| VHACD / TRAC-IK / Octomap | FEATURE 可选 |
| fcl / ompl / ruckig / kdl / urdfdom / pinocchio | FEATURE 可选 |

### 例子 · 图 1-4 进程与二进制

![launch/automanip.launch 以 binary 方式启动 automanip，exception_handler=respawn，respawn_limit=3。](images/diag_amp_1_4.png)

**读图结论**：launch/automanip.launch 以 binary 方式启动 automanip，exception_handler=respawn，respawn_limit=3。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 二进制 | 说明 |
|---|---|
| automanip | ManipulationServer（/automanip/move） |
| automanip.manipulation | 同上（兼容别名入口） |
| automanip.manipulation.setup | Setup CLI lite |
| *_demo | bolza OCP 示例：cartpole、ballbot、quadrotor、legged_robot、mobile_manipulator 等 |

### 边界 · 图 1-5 MoveIt2 官方动图（对照参考）

![automanip 与 MoveIt 同构（MoveGroup 接口、适配器链、规划器接口），消息与通信走 automsgs / autolink](images/automanip_moveit.gif)

**读图结论**：automanip 与 MoveIt 同构（MoveGroup 接口、适配器链、规划器接口），消息与通信走 automsgs / autolink

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*图源：MoveIt2 官方仓库（非本仓库运行截图）。*

MoveIt2 官方动图，仅作对照。automanip 的接口形态与 MoveIt 同构：MoveGroup 兼容入口、规划器（pilz / ompl / chomp / stomp）、固定顺序的六步适配器链、动作三段式执行；但数据与通信换了底座——消息走 automsgs/protobuf，通信走 autolink，规划栈与 bolza 求解器可独立构建，不依赖 ROS 或 RViz。看这张动图时，把它当成「MoveIt 长什么样」的参照，差异清单见图 1-2「与 MoveIt2 的关系」与第 1 章关系表。

---

### 小结 · 第 1 章复盘：认识 Automanip

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 接口与 MoveIt2 同构 | 规划执行服务 + 规划组与适配器 | 图 1-2 / 1-4 核对 |
| 求解器可独立复用 | bolza 独立 CMake 库 | 检查 bolza 不依赖 autonomy / autolink |

**常见误解**

- × 把 automanip 当成 MoveIt2 的完整替代
- × 忽略 bolza 是不依赖 autonomy 的独立子库

**验证判据**

- ✓ 说出两个子包与两个默认入口
- ✓ 对照图 1-3 说清哪些做、哪些明确不做
- ✓ 用图 1-4 找到服务与示例二进制

**本章总结**

automanip 的定位是同构复刻加边界收窄：保留规划执行概念，用 automsgs / autolink 自己的接口落地。

**遗留问题与待确认**

- MoveIt2 官方动图仅作对照，非 automanip 运行截图

**下一章**：[第 2 章 一条规划请求怎样变成带时间律的轨迹？](#第-2-章-一条规划请求怎样变成带时间律的轨迹)

---

## 第 2 章 一条规划请求怎样变成带时间律的轨迹？

*模型、规划、流水线、约束、运动、调度六层；规划器给几何路径，时间参数化解出 s(t)*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 一条规划请求怎样变成带时间律的轨迹？ |
| 学习目标 | 01. 画出规划栈六层与请求流水线<br>02. 说清六个适配器的顺序与跳过后果<br>03. 写出时间参数化的目标与约束 |
| 前置知识 | 第 1 章定位；路径规划与轨迹时间参数化基础 |
| 核心概念 | 六层结构 · 四类规划器 · 六个适配器 · 时间参数化 · 类型约定 |
| 机制 | 目标经场景与规划器变成几何路径 q(s)，六个适配器依次补齐约束，时间参数化解出 s(t) 使速度与加速度在限值内。 |
| 案例 | 动图 2-4 跟一条规划请求穿过流水线，动图 2-7 展示六个适配器六步，图 2-10 给出时间参数化公式与约束界。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

规划器给出一条几何路径 $q(s)$，时间参数化要解出 $s(t)$，使速度与加速度都在限值内。

### 问题 · automanip/automanip 目录结构

~~~text
automanip/automanip/
├── main.cpp / manipulation_main.cpp
├── manipulation_server.* / manipulation_options.*
├── plugin_ids.hpp / plugin_registry.cpp
├── common/          # 仅 *_interface.hpp
├── proto/           # automanip.proto
├── model/           # 模型域 + 正运动学 / 关节状态工具
├── planner/         # 仅算法：pilz / ompl / chomp / stomp
├── utils/           # trajopt 轨迹优化核
├── pipeline/        # PlanningPipeline / adapters / 时间参数化
├── constraints/     # 路径约束检查与采样
├── motion/          # 场景·碰撞·运动学·动力学·执行·伺服
├── dispatch/        # move_group_interface + action_server
├── setup/           # Setup CLI lite
└── conf/ launch/ dag/
~~~

**要点**

- 根目录 Server/main，与 autonomy/planning 布局一致
- planner/ 只放算法，pipeline/ 与 constraints/ 是非算法规划基础设施
- MotionPlanRequest 在 pipeline/motion_plan_request.*（pb + 运行时 shared_ptr）
- 复用 autonomy/common 与 autolink/common/file.hpp

common/ 仅 *_interface.hpp，命名空间 automanip::common，对齐 control/common。

### 问题 · 图 2-1 Automanip 架构：上层规划执行栈 + 下层 bolza 求解器

![automanip 负责场景、约束、规划器与执行；bolza 负责最优控制求解——两者通过轨迹与模型解耦](images/diag_automanip_arch.png)

**读图结论**：automanip 负责场景、约束、规划器与执行；bolza 负责最优控制求解——两者通过轨迹与模型解耦

*自制图：依据 automanip/README.md、automanip/automanip/README.md 与 bolza 源码整理*

Automanip 由上下两层组成。上层是 automanip/automanip 规划执行栈，三列职责清晰：左列入口与接口——/automanip/move 动作服务、MoveGroup 兼容接口、CLI 与 setup，类型上直接复用 automsgs（JointState、JointTrajectory、Pose 等）与 automanip/proto（MotionPlanRequest/Response）；中列规划栈——model 模型域与正运动学（URDF/SRDF、KDL）、planner 只放算法（pilz、ompl、chomp、stomp）、适配器链六步、motion 场景 / 碰撞 / 运动学 / 动力学 / 执行 / 伺服、dispatch 的 move_group_interface 与 action_server，以及 utils 里的 trajopt 轨迹优化核；下层是 bolza 求解器，源码分层为 mpc/ → ddp | sqp | ipm | slp | qp → oc/ → core/，上层接口是 bolza::Problem，扩展模块包括 switched_model、bilevel、frank_wolfe、perceptive、mpcnet、pinocchio、python 与 tools。planning 与 bolza 之间通过轨迹与模型解耦：规划器给出几何路径 $q(s)$，适配器链补齐起点、加密采样并做时间参数化，最终轨迹发到 /arm_controller/joint_trajectory，执行反馈经 /joint_states 回写。默认 planner_id 是 pilz_ptp，规划组 arm，goal_joint_tolerance 0.01 rad，max_velocity 1.0 rad/s、max_acceleration $2.0$ $\mathrm{rad/s^2}$。

### 形式化 · 图 2-2 类型约定：直接使用 automsgs 与 automanip/proto

![类型不另造 POD：状态、轨迹、位姿、场景物体、路径约束直接复用 automsgs 与 automanip/proto。](images/diag_amp_2_2.png)

**读图结论**：类型不另造 POD：状态、轨迹、位姿、场景物体、路径约束直接复用 automsgs 与 automanip/proto。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 辅助工具：model/joint_state_utilities.hpp、motion/scene/collision_object_helpers.hpp、motion/kinematics/pose_interpolation.hpp。

| 概念 | 类型 |
|---|---|
| 关节状态 | automsgs::msgs::sensor_msgs::JointState |
| 关节轨迹 | automsgs::msgs::trajectory_msgs::JointTrajectory |
| 位姿 / 伺服 | geometry_msgs::Pose（PoseStamped）、Twist / TwistStamped、JointJog |
| 场景物体 | moveit_msgs::CollisionObject / AttachedCollisionObject |
| 允许碰撞矩阵 | moveit_msgs::AllowedCollisionMatrix（场景内另有 O(1) lookup 缓存） |
| 路径约束 | moveit_msgs::{Joint,Position,Orientation}Constraint |
| 规划请求 / 响应 | proto::MotionPlanRequest / MotionPlanResponse |
| IK / 碰撞 / 距离结果 | proto::{InverseKinematicsOptions,CollisionResult,DistanceResult} |

### 形式化 · 图 2-3 规划流水线

![跳过 time_parameterization 适配器，轨迹只有几何没有时间戳，控制器无法执行。](images/diag_amp_2_3.png)

**读图结论**：跳过 time_parameterization 适配器，轨迹只有几何没有时间戳，控制器无法执行。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中步骤**：

1. **动作请求** — 经 /automanip/move 进入，构造 MotionPlanRequest。
2. **场景与模型** — URDF/SRDF、当前关节状态、碰撞场景与约束。
3. **规划器** — pilz / ompl / chomp / stomp 生成几何路径 $q(s)$。
4. **适配器链** — 默认六个适配器依次处理起点、采样、时间参数化与校验。
5. **时间参数化** — 解出 $s(t)$，使速度与加速度都在限值内。
6. **执行** — 轨迹发到 /arm_controller/joint_trajectory，监控反馈。
7. **状态回写** — 关节状态经 /joint_states 回读，供下一段规划使用。

### 形式化 · 动图 2-4 动图：一条规划请求的流水线

![从动作目标到关节轨迹：适配器链顺序固定，先补齐起点，再加密采样与时间参数化，最后校验](images/gif_manip_plan.gif)

**读图结论**：从动作目标到关节轨迹：适配器链顺序固定，先补齐起点，再加密采样与时间参数化，最后校验

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 automanip/automanip 源码与 docs/source/09_Control/05_manipulation.md 整理*

动图把一条规划请求从左列五段流水线走一遍：① 动作请求——/automanip/move 进入，构造 MotionPlanRequest，MoveGroup 接口同源；② 场景与模型——加载 URDF/SRDF、规划组 arm、当前 /joint_states 作为起点，加上碰撞场景与路径约束；③ 规划器——pilz_ptp（默认）/ ompl / chomp / stomp 生成几何路径 $q(s)$；④ 适配器链——默认六步依次：fix_start_state_bounds（补齐起点边界）→ fix_start_state_path_constraints（补齐起点路径约束）→ dense_sample（对几何路径加密采样）→ time_parameterization（解出时间律 $s(t)$，满足 $\lvert \dot q \rvert \le v_{\max}$、$\lvert \ddot q \rvert \le a_{\max}$）→ validate_path（校验路径合法性）→ check_constraints（检查约束是否满足）；⑤ 执行与回写——轨迹发到 /arm_controller/joint_trajectory，监控执行反馈，/joint_states 回读供下一段规划使用。适配器顺序不能随意换：先补齐起点状态，再加密采样，最后才做时间参数化与校验；跳过 time_parameterization，轨迹只有几何没有时间戳，控制器无法执行；任何一步失败，整条规划失败并返回错误码。规划器决定成功率与确定性，六个适配器决定轨迹能不能被执行器接受。

### 形式化 · 图 2-5 目标经场景与规划器变成几何路径，六个适配器补时间律

![规划器只给几何路径，六个适配器补时间律并校验；下方两栏是适配器六步与 bolza OCP 求解器的分工。](images/fig_manip_pipeline.png)

**读图结论**：规划器只给几何路径，六个适配器补时间律并校验；下方两栏是适配器六步与 bolza OCP 求解器的分工。

*图源：docs/source/09_Control/images/fig_manip_pipeline.png*

上半条是 automanip 的主链路：动作请求经场景与模型进入四类规划器之一（pilz_ptp / lin / circ 求确定性，ompl 采样、chomp 与 stomp 优化），输出只是几何路径 $q(s)$；再经六个适配器补齐起点、加密采样、做时间参数化与双重校验，才变成带时间戳、可执行的关节轨迹。下方两栏是分工说明：左栏列出适配器六步，右栏是 bolza OCP 求解器——它不产几何路径，而是在给定动力学 $x_{k+1}=f(x_k,u_k)$ 与代价 $l(x,u)$ 下求最优控制序列 $u_{0:N-1}$，典型用法是在线滚动 MPC。两条链路共用一个仓库但边界清晰：automanip 面向「已知几何、要可执行」，bolza 面向「已知动力学、要最优」。

### 例子 · 图 2-6 四类规划器

![规划器的选择决定成功率与确定性，六个适配器决定轨迹能不能被执行器接受，两者都不可省。](images/diag_amp_2_6.png)

**读图结论**：规划器的选择决定成功率与确定性，六个适配器决定轨迹能不能被执行器接受，两者都不可省。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 规划器 | 适合 | 说明 |
|---|---|---|
| pilz_ptp / lin / circ | 工业节拍 | 点到点、直线、圆弧，结果确定 |
| ompl | 复杂障碍 | 采样式规划，时间换成功率 |
| chomp | 平滑轨迹 | 以优化为主，依赖初值 |
| stomp | 噪声鲁棒 | 随机优化，适合带约束的路径 |

### 例子 · 动图 2-7 动图：适配器链六步，顺序固定

![先补齐起点，再加密采样与时间参数化，最后校验——换序会改变可行性判定](images/gif_manip_chain.gif)

**读图结论**：先补齐起点，再加密采样与时间参数化，最后校验——换序会改变可行性判定

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

动图逐条点亮适配器链的六步，每个适配器只做一件事：① fix_start_state_bounds——补齐起点状态的边界，起点超出关节限位时路径第一点就在界外；② fix_start_state_path_constraints——补齐起点的路径约束，避免起点就违规；③ dense_sample——对几何路径加密采样，后继求解需要 $\frac{\mathrm{d}q}{\mathrm{d}s}$ 与 $\frac{\mathrm{d}^2q}{\mathrm{d}s^2}$，稀疏航点会让速度、加速度估计失真；④ time_parameterization——生成时间律 $s(t)$，满足速度与加速度限值；跳过它，轨迹只有几何没有时间戳，/arm_controller/joint_trajectory 无法执行；⑤ validate_path——校验路径合法性；⑥ check_constraints——检查约束是否满足，是最后一道闸。顺序由数据依赖决定：先补齐起点，再加密采样与时间参数化，最后校验；任何一步失败，整条规划失败并返回错误码。

### 边界 · 图 2-8 深入：六个适配器的输入输出与跳过后果

![每个适配器只做一件事；顺序由数据依赖决定，跳过的代价总是推迟到更晚才暴露](images/diag_amp_2_8.png)

**读图结论**：每个适配器只做一件事；顺序由数据依赖决定，跳过的代价总是推迟到更晚才暴露

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：适配器链的每一步都是单向变换，输出类型决定下一步能否进行。起点边界与起点路径约束排在最前，因为规划器输出的 $q(s)$ 以当前关节状态为起点，起点不可行时后面所有计算都无意义；dense_sample 必须早于 time_parameterization，因为链式法则需要 q 对 s 的一阶与二阶导数，稀疏航点只能给出线性插值，曲率估计会失真；time_parameterization 之后才是 validate_path 与 check_constraints，前者查轨迹的合法性，后者查约束是否满足，二者失败信息不同：前者说明轨迹本身有问题，后者说明约束或容差配置过紧。

**图中要点**：

| 序 | 适配器 | 输入 → 输出 | 跳过 / 换序的后果 |
|---|---|---|---|
| 1 | fix_start_state_bounds | 关节状态 + 关节边界 → 起点钉在边界内 | 起点超出关节限位时，路径第一点就在界外，validate_path 或控制器才拒绝 |
| 2 | fix_start_state_path_constraints | 路径约束集合 + 起点 → 起点满足约束 | 起点本身在碰撞或允许区域外，直到校验才失败，前面的规划算力白花 |
| 3 | dense_sample | 稀疏航点路径 → 等间距密采样 $q(s)$ | 后继需要 $\frac{\mathrm{d}q}{\mathrm{d}s}$ 与 $\frac{\mathrm{d}^2q}{\mathrm{d}s^2}$，稀疏段插值误差大，速度、加速度估计失真 |
| 4 | time_parameterization | 几何路径 $q(s)$ → 带时间戳轨迹 $q(t)$ | 跳过它轨迹只有几何没有时间戳，/arm_controller/joint_trajectory 无法执行 |
| 5 | validate_path | 时间参数化结果 → 合法性结论 | 不做则把非法轨迹交给 check_constraints 或执行端，报错更晚更难定位 |
| 6 | check_constraints | 全部约束 → 通过 / 失败 | 最后一道闸；跳过则不可行轨迹直接下发，表现为执行抖动或驱动器报警 |

### 边界 · 图 2-9 时间参数化的数学原理

![规划器给出几何路径 $q(s)$，时间参数化求最快可行的 $s(t)$：链式法则把关节限位化成速度与加速度界。](images/diag_amp_2_9.png)

**读图结论**：规划器给出几何路径 $q(s)$，时间参数化求最快可行的 $s(t)$：链式法则把关节限位化成速度与加速度界。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 规划器给出一条几何路径 $q(s)$，时间参数化要解出 $s(t)$。
- 链式法则：$\dot q = \frac{\mathrm{d}q}{\mathrm{d}s}\,\dot s$；$\ddot q = \frac{\mathrm{d}^2q}{\mathrm{d}s^2}\,\dot s^2 + \frac{\mathrm{d}q}{\mathrm{d}s}\,\ddot s$。
- 约束：$\lvert \dot q \rvert \le v_{\max}$，$\lvert \ddot q \rvert \le a_{\max}$，求最快可行的时间律。
- time_parameterization 适配器做的就是这件事；跳过它，轨迹只有几何没有时间戳，控制器无法执行。
- 末端空间还有 max_translational_velocity（$0.5$ m/s）与旋转限值，与关节限值共同决定轨迹快慢。

### 验证 · 图 2-10 深入：时间参数化的公式、约束界与参数归属

![路径 $q(s)$ 已知，求最快的可行 $s(t)$：所有约束最终都化成对 $\dot s$ 与 $\ddot s$ 的不等式](images/diag_amp_2_10.png)

**读图结论**：路径 $q(s)$ 已知，求最快的可行 $s(t)$：所有约束最终都化成对 $\dot s$ 与 $\ddot s$ 的不等式

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：时间参数化的输入是几何路径 $q(s)$，输出是单调递增的 $s(t)$。链式法则把关节侧约束转成对 $\dot s$ 与 $\ddot s$ 的约束：速度约束 $\lvert \frac{\mathrm{d}q}{\mathrm{d}s}\,\dot s \rvert \le v_{\max}$ 给出 $\dot s$ 的上界；加速度约束 $\lvert \frac{\mathrm{d}^2q}{\mathrm{d}s^2}\,\dot s^2 + \frac{\mathrm{d}q}{\mathrm{d}s}\,\ddot s \rvert \le a_{\max}$ 给出 $\ddot s$ 的可行区间，其中曲率项 $\frac{\mathrm{d}^2q}{\mathrm{d}s^2}\,\dot s^2$ 与速度平方成正比，这是拐角处加速度尖峰的物理来源。时间最优参数化先沿路径前向积分取最大可行 $\dot s$，再 backward 回代保证末段可减速停在 $q(1)$。除关节界外，末端还要满足 max_translational_velocity = $0.5$ m/s 与旋转限值；末端容差 goal_position_tolerance = $0.001$ m 对应位置，goal_joint_tolerance = $0.01$ rad 对应关节，二者决定轨迹最后一段的减速长度。「跳过时间参数化」之所以致命，是因为控制器收到的是带 from-to 时间戳的轨迹点，只有几何而没有时间戳的路径无法被采样执行。

**图中要点**：

| 项 | 公式 / 取值 | 含义与越界信号 |
|---|---|---|
| 路径 | $q = q(s)$，$s \in [0, 1]$ 归一化弧长 | 规划器给出的纯几何，无时间信息 |
| 一阶链式 | $\dot q = \frac{\mathrm{d}q}{\mathrm{d}s}\,\dot s$ | 关节速度由 $\dot s$ 线性缩放；尖峰来自 $\dot s$ |
| 二阶链式 | $\ddot q = \frac{\mathrm{d}^2q}{\mathrm{d}s^2}\,\dot s^2 + \frac{\mathrm{d}q}{\mathrm{d}s}\,\ddot s$ | 第一项含 $\dot s^2$，是拐角处加速度尖峰的来源 |
| 关节速度界 | $\lvert \dot q \rvert \le v_{\max}$，max_velocity = $1.0$ rad/s | 超限说明 $\dot s$ 峰值过高，需放宽限值或延长轨迹 |
| 关节加速度界 | $\lvert \ddot q \rvert \le a_{\max}$，max_acceleration = $2.0$ $\mathrm{rad/s^2}$ | 超限多由曲率项引起，与换规划器和加密采样有关 |
| 末端线速度 | max_translational_velocity = $0.5$ m/s（另有旋转限值） | 末端空间约束，与关节限值共同决定轨迹快慢 |
| 到达容差 | goal_joint_tolerance $0.01$ rad；goal_position_tolerance $0.001$ m | 末段减速进容差才判到达；过松会姿态偏移 |

---

### 小结 · 第 2 章复盘：规划栈结构

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 轨迹满足速度与加速度限值 | 适配器链 + 时间参数化 s(t) | 图 2-10 约束界核对 |
| 规划器可替换 | 四类规划器 + 统一流水线 | 动图 2-4 / 图 2-6 对照 |

**常见误解**

- × 把路径规划当成轨迹，忽略时间参数化
- × 随意调整适配器顺序或跳过约束

**验证判据**

- ✓ 按图 2-3 画出请求流水线
- ✓ 按图 2-8 说出六个适配器的输入输出
- ✓ 用图 2-10 核对一次时间参数化约束

**本章总结**

规划栈把几何与时间分开：规划器产出路径，适配器与时间参数化保证它在动力学与限值内可执行。

**遗留问题与待确认**

- 各规划器与适配器的参数默认值以仓库配置为准，待确认

**下一章**：[第 3 章 bolza 来自哪里，支持哪些 OCP 求解器？](#第-3-章-bolza-来自哪里支持哪些-ocp-求解器)

---

## 第 3 章 bolza 来自哪里，支持哪些 OCP 求解器？

*libbolza 纯 CMake 库：DDP / SQP / IPM / SLP / MPC，源自 OCS2*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | bolza 来自哪里，支持哪些 OCP 求解器？ |
| 学习目标 | 01. 说清 bolza 的依赖边界与十个模块<br>02. 按问题维度选择求解器<br>03. 写出一个 bolza::Problem 最小用法 |
| 前置知识 | 第 2 章规划栈；最优控制与 OCP 基础（可先只看直觉图） |
| 核心概念 | 求解器族 · 十个模块 · Problem 用法 · MPC 与 MRT · 与 OCS2 差异 |
| 机制 | bolza 把 OCP 定义、求解器、MPC 与 MRT 拆成十个模块；求解器按状态与输入维度、约束类型选择。 |
| 案例 | 图 3-2 给出四个基准系统的状态输入维度，图 3-3 给出十个模块，代码页给出最小用法；图 3-8 用 OCS2 官方动图作算法同源对照。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

bolza 是纯 CMake 库，不依赖 autonomy / autocmake / autolink；命名空间 bolza，头文件 #include <bolza/...>。

### 问题 · 图 3-1 求解器族与选型

![DDP 族包括 SLQ、iLQR；SQP/IPM 的二次子问题用 HPIPM（bolza/ipm/hpipm_interface.*）；路径约束用增广拉格朗日或松弛障碍。](images/diag_amp_3_1.png)

**读图结论**：DDP 族包括 SLQ、iLQR；SQP/IPM 的二次子问题用 HPIPM（bolza/ipm/hpipm_interface.*）；路径约束用增广拉格朗日或松弛障碍。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 族 | 类 | 适用 | 示例 |
|---|---|---|---|
| DDP | GaussNewtonDDPMPC 等 | 默认；软约束 / AL | 全部 demo |
| SQP | SqpMpc | 多重射击、路径约束较硬 | legged_robot_demo … sqp |
| IPM | IpmMpc | 内点不等式 | legged_robot_demo … ipm |
| SLP | SlpMpc | 低维或对照 | ballbot_demo … slp |

### 问题 · 图 3-2 bolza 内置的四个基准系统：状态维数 $n_x$、输入维数 $n_u$ 与可选求解器

![double_integrator $(2,1)$ · cartpole $(4,1)$ · ballbot $(10,3)$ · quadrotor $(12,4)$；均由 bolza::Problem 装动力学与二次代价](images/bolza_systems.png)

**读图结论**：double_integrator $(2,1)$ · cartpole $(4,1)$ · ballbot $(10,3)$ · quadrotor $(12,4)$；均由 bolza::Problem 装动力学与二次代价

*自制图：维度与约束取自 bolza/docs/04_robotic_examples.md*

四个示例按状态维度递增排列：Double Integrator $(n_x, n_u) = (2, 1)$，线性无路径约束，是教程与 facade 的验证用例；Cartpole $(4, 1)$ 带输入约束 $\lvert F \rvert \le F_{\max}$（默认 $m_c=1, m_p=1, L=1, g=9.8, F_{\max}=6$），用 DDP 软约束或 AL 处理；Ballbot $(10, 3)$ 无路径约束，是唯一支持 slp 对照的示例；Quadrotor $(12, 4)$ 固定 DDP，悬停高度 1 m。规模更大的 Legged Robot $(24, 24)$ 约束与模式相关，是唯一能跑 sqp 与 ipm 的示例。维度决定选型：DDP 用 Riccati 回传近似二次代价，对低维、软约束最稳；约束变硬再上 SQP / IPM，后者用 HPIPM 解二次子问题；SLP 只在低维或对照场景使用。命令行把求解器名作为第二个参数传入，非法名字直接以退出码 2 结束。

### 形式化 · 图 3-3 bolza 的十个模块

![bolza 分六排十个模块：core/oc 定问题描述与接口，ddp/ipm/frank_wolfe 与 sqp/slp 提供求解器，mpc、感知、Pinocchio 与切换模型各自独立。](images/diag_amp_3_3.png)

**读图结论**：bolza 分六排十个模块：core/oc 定问题描述与接口，ddp/ipm/frank_wolfe 与 sqp/slp 提供求解器，mpc、感知、Pinocchio 与切换模型各自独立。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 自动微分用 CppAD / Cg；URDF → 运动学 / 动力学 / 自碰撞用 Pinocchio、HPP-FCL（可选）。

| 模块 | 作用 |
|---|---|
| core、oc | 问题描述、变量与求解接口 |
| ddp、ipm、frank_wolfe | 三类求解器 |
| mpc、mpcnet | 滚动时域与学习型近似 |
| perceptive | 带感知约束的变体 |
| pinocchio、bilevel | 动力学后端与双层问题 |
| switched_model、sqp、slp | 切换模型与多重射击求解器 |

### 形式化 · 最小用法：bolza::Problem

~~~cpp
#include <bolza/problem.hpp>

bolza::Problem problem;
problem.SetLinearDynamics(A, B);          // 或 SetDynamics(...)
problem.AddQuadraticCost(Q, R);
problem.AddQuadraticFinalCost(Qf);
problem.SetInitialState(x0);
problem.SetTarget(x_star);

// Autolink demo：GaussNewtonDDPMPC(..., problem.GetOptimalControlProblem(), ...)
// 无可视化：bolza::Solve(options, &problem, &summary)  →  tutorial/solve_double_integrator.cpp
~~~

**要点**

- 纯库教程目标：bolza_tutorial_di
- legged_robot / mobile_manipulator 仍用底层 OptimalControlProblem（切换参考 / 软约束较多）
- 默认求解器是 Gauss-Newton DDP
- ballbot_demo 第二个参数可换成已移植的 SLP

double_integrator / cartpole / quadrotor / ballbot 各用 {name}.hpp / {name}.cpp，经 bolza::Problem 装动力学与二次代价。

### 形式化 · 图 3-4 Cartpole 的状态与输入定义

![$x = [\theta, p, \dot\theta, \dot p]^\top$，$u = F$，$\lvert F \rvert \le F_{\max}$；$m_c$、$m_p$、$\ell$、$g$ 是模型参数](images/cartpole.png)

**读图结论**：$x = [\theta, p, \dot\theta, \dot p]^\top$，$u = F$，$\lvert F \rvert \le F_{\max}$；$m_c$、$m_p$、$\ell$、$g$ 是模型参数

*图源：bolza/docs/images/cartpole.svg（TikZ 原图）*

这张图给出 bolza 最少需要的建模要素：广义坐标 $p$（小车位移）与 $\theta$（摆角），组成状态 $x = [\theta, p, \dot\theta, \dot p]^\top$，共 4 维；输入只有水平推力 $F$，且带硬界 $\lvert F \rvert \le F_{\max}$。图上的 $m_c$（小车质量）、$m_p$（摆球质量）、$\ell$（摆长，默认 $L/2$）、$g$（$9.8$）与 $F_{\max}$（默认 $6$）就是 task.info 里 `cartpole_parameters` 块的参数。写 OCP 时，这一张图对应三件事：动力学 f 由拉格朗日方程导出、代价 Q/R/Q_f 选在对角权重上、约束写成 $e + D \cdot F \ge 0$（$e = [F_{\max}; F_{\max}]$，$D = [1; -1]$）。对照 Double Integrator 的 (2,1) 维度，就能理解为什么 cartpole 必须用软约束 DDP 或增广拉格朗日来对待这个输入界。

### 例子 · 图 3-5 求解器命令行与实时排查

![任务里的 MRT 频率是 400 Hz，所以 400 步大约是 1 秒仿真。](images/diag_amp_3_5.png)

**读图结论**：任务里的 MRT 频率是 400 Hz，所以 400 步大约是 1 秒仿真。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 项 | 说明 |
|---|---|
| ballbot_demo | 第二个参数只接受 ddp 或 slp |
| legged_robot_demo | 第二个参数只接受 ddp、sqp 或 ipm |
| 其余 demo | 固定 DDP |
| 非法参数 | 退出码 2 |
| 实时排查 | timeHorizon、MRT/MPC 频率、CppAD 是否反复编译、nThreads |

### 例子 · 图 3-6 bolza 与 OCS2 的差异

![许可：包元数据与封装 Apache-2.0；bolza 算法源码 BSD-3-Clause（OCS2），HPIPM / BLASFEO 为 BSD-2-Clause。](images/diag_amp_3_6.png)

**读图结论**：许可：包元数据与封装 Apache-2.0；bolza 算法源码 BSD-3-Clause（OCS2），HPIPM / BLASFEO 为 BSD-2-Clause。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 构建：OCS2 用 catkin，bolza 用纯 CMake；库本身无中间件，示例由 automanip/examples 自行接线。
- 通信 / 显示：OCS2 用 ROS / RViz，bolza 不依赖 autonomy / ROS / autolink。
- SQP·IPM 二次子问题：同为 HPIPM（BLASFEO 用 FetchContent，HPIPM 在 thirdparty/hpipm）。
- 双层 / FW：OCS2 用 ocs2_frank_wolfe + ocs2_ocs2，bolza 用 frank_wolfe + bilevel（需 GLPK）。
- Python：OCS2 有 ocs2_python_interface / mpcnet py，bolza 已移除 pybind 与训练脚本。

### 边界 · 图 3-7 七条优化路径：六条在用，一条无人调用

![七条优化路径各从不同上游移植：六条在用，autonomy/common/optimization 无人调用；automanip 对应 Bolza（HPIPM+CppAD）。](images/fig_solver_landscape.png)

**读图结论**：七条优化路径各从不同上游移植：六条在用，autonomy/common/optimization 无人调用；automanip 对应 Bolza（HPIPM+CppAD）。

*图源：docs/source/05_Framework/images/fig_solver_landscape.png*

这一页解释 bolza 为什么必须自成一套：仓库里同时存在七条优化路径，各从不同上游移植而来——六条在用，一条（autonomy/common/optimization）无人调用；automanip 对应 Bolza（HPIPM+CppAD）。bolza 与 OCS2 的关系是「同源不同构」——算法同源（DDP、SQP、IPM 的二次子问题同样走 HPIPM/BLASFEO），但构建改为纯 CMake、通信与显示去掉 ROS/RViz、Python 绑定移除。看图时先确定「要改的这段属于哪条路径」，再找对应的库与头文件；把 bolza 的求解器和 automanip 的规划器混为一谈，是改错库的常见起点。

### 验证 · 图 3-8 OCS2 官方动图（bolza 算法同源）

![DDP / SQP / IPM / SLP 二次子问题走 HPIPM / BLASFEO；bolza 纯 CMake，去掉 ROS / RViz 与 Python 绑定](images/automanip_ocs2.gif)

**读图结论**：DDP / SQP / IPM / SLP 二次子问题走 HPIPM / BLASFEO；bolza 纯 CMake，去掉 ROS / RViz 与 Python 绑定

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*图源：OCS2 官方仓库（非本仓库运行截图）。*

OCS2 官方动图，仅作对照。bolza 的算法与 OCS2 同源：DDP / SQP / IPM / SLP 求解同一类最优控制问题，二次子问题交给 HPIPM / BLASFEO。差异在构建与边界：bolza 用纯 CMake 构建，去掉 ROS / RViz 与 Python 绑定，接口收敛成 bolza::Problem；图 3-6 逐项列出两者的差异，图 3-1 给出五族求解器的选型。看动图理解「在线滚动 MPC 长什么样」，不要当作本仓库的运行截图。

---

### 小结 · 第 3 章复盘：bolza 求解器

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 求解器可独立使用 | 纯 CMake 库 + 命名空间 bolza | 检查 bolza 不依赖 autonomy / autolink |
| 求解器选择有依据 | 问题维度 + 约束类型对照求解器族 | 图 3-1 / 3-2 核对 |

**常见误解**

- × 把 bolza 当成 automanip 内部模块
- × 不看状态维度与约束类型就选求解器

**验证判据**

- ✓ 说出 bolza 的三条依赖边界
- ✓ 按图 3-1 为三类问题选求解器
- ✓ 编译并运行最小 bolza::Problem 用法

**本章总结**

bolza 是可独立复用的最优控制子库；先看问题维度与约束，再选求解器，不要反过来。

**遗留问题与待确认**

- OCS2 官方动图仅作算法同源说明；具体数值性能未在本册测量，待确认

**下一章**：[第 4 章 六个 OCP 示例如何把模型、轨迹与目标送到 autoviz？](#第-4-章-六个-ocp-示例如何把模型轨迹与目标送到-autoviz)

---

## 第 4 章 六个 OCP 示例如何把模型、轨迹与目标送到 autoviz？

*示例通过 Autolink 把 URDF、关节、轨迹与目标发给 autoviz，在三维视图中闭环演示 MPC*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 六个 OCP 示例如何把模型、轨迹与目标送到 autoviz？ |
| 学习目标 | 01. 编译并运行一个示例<br>02. 说出模型、状态、目标与交互四类话题<br>03. 按图 4-6 排查资源解析 |
| 前置知识 | 第 2–3 章规划栈与 bolza；Autolink 通道与 autoviz 基础 |
| 核心概念 | 六个示例 · 命令行契约 · launch 启动 · autoviz 话题表 · 资源解析 |
| 机制 | 示例把 OCP 状态、轨迹与目标通过 Autolink 通道发布，autoviz 按话题表订阅并渲染；资源路径由解析规则定位。 |
| 案例 | 图 4-2 给出五个 OCP demo 的命令行契约与求解器白名单，图 4-4 / 4-5 给出两组话题表，图 4-6 给出资源解析。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化○ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

示例通过 Autolink 把 URDF、关节、轨迹与目标发给 autoviz，在 3D 视图中闭环演示 MPC。

### 问题 · 图 4-1 六个示例

![六个示例各对应一个 OCP；legged_robot 需要 pinocchio，mobile_manipulator 还需 hpp-fcl；perceptive_anymal 依赖 RaiSim 与地形，不在当前示例里。](images/diag_amp_4_1.png)

**读图结论**：六个示例各对应一个 OCP；legged_robot 需要 pinocchio，mobile_manipulator 还需 hpp-fcl；perceptive_anymal 依赖 RaiSim 与地形，不在当前示例里。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 示例 | 模型 | 改目标方式 |
|---|---|---|
| cartpole_demo | 小车倒立摆，导轨 slideBar，关节 slider_to_cart、cart_to_pole | PoseStamped.x 是小车位置 |
| double_integrator_demo | 导轨上的灰球 cart 与红球 target | PoseStamped.x 是位置 |
| quadrotor_demo | 四旋翼，单连杆 base，悬停高度 1 m | autoviz 的 Nav Goal；xy 与偏航跟随，高度 0.5–3.0 m 随机 |
| ballbot_demo | 球上平衡，蓝球 ball + 机体 base | Nav Goal，或 PoseStamped 的 xy 与偏航 |
| legged_robot_demo | ANYmal C，根连杆 base，十二条腿关节 | PoseStamped 的 xy 与偏航改躯干目标，高度不变 |
| mobile_manipulator_demo | Franka / PR2 / Ridgeback+UR5 / Kinova / Mabi | Interact 拖动标记后右键 Send target pose 才发给 MPC |

### 问题 · 图 4-2 深入：五个 OCP demo 的命令行契约与求解器白名单

![参数 1 是 MRT 步数（MRT 400 Hz，400 步 ≈ 1 秒仿真；0 = 持续运行），参数 2 是求解器名（仅 ballbot 与 legged 可传）。](images/diag_amp_4_2.png)

**读图结论**：参数 1 是 MRT 步数（MRT 400 Hz，400 步 ≈ 1 秒仿真；0 = 持续运行），参数 2 是求解器名（仅 ballbot 与 legged 可传）。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：每个 demo 的可执行文件 = 机器人 OCP 模型 + 求解器 + Autolink 可视化（demo_loop）。命令行契约统一：第一个参数是 MRT 步数，0 表示持续运行；第二个参数可选求解器名。白名单是硬编码的：ballbot_demo 接受 ddp 或 slp，legged_robot_demo 接受 ddp、sqp 或 ipm，其余三个固定走 GaussNewtonDDPMPC；传了白名单之外的名字不会静默回退，而是以退出码 2 失败。这体现了 bolza 的选型建议：默认 DDP，约束变硬（如四足的模式相关约束）才上 SQP 或 IPM，低维或需要对照时才用 SLP。运行前先确认已编译对应 target，并导出 PATH 与 LD_LIBRARY_PATH 指向 build/autonomy 的 bin 与 lib。

**图中要点**：

| demo | $(n_x, n_u)$ | 约束 / 特点 | 合法求解器 |
|---|---|---|---|
| double_integrator_demo | $(2, 1)$ | 线性双积分器，跟踪位置 $p^*$，速度趋零；无路径约束 | DDP |
| cartpole_demo | $(4, 1)$ | 小车倒立摆，输入约束 $\lvert F \rvert \le F_{\max} = 6$；小车沿导轨 slideBar | DDP |
| ballbot_demo | $(10, 3)$ | 球上平衡，无路径约束；唯一可传 slp 的示例 | ddp / slp |
| quadrotor_demo | $(12, 4)$ | 四旋翼，悬停 1 m；Nav Goal 改 xy 与偏航，高度 0.5–3.0 m 随机 | DDP |
| legged_robot_demo | $(24, 24)$ | ANYmal C，约束与步态模式相关；唯一可传 sqp / ipm 的示例 | ddp / sqp / ipm |

### 直觉 · 编译示例

~~~bash
B=$PWD/build/autonomy
cmake --build $B -j"$(nproc)" --target \
  cartpole_demo double_integrator_demo \
  quadrotor_demo ballbot_demo \
  legged_robot_demo mobile_manipulator_demo

export PATH=$B/bin:$PATH
export LD_LIBRARY_PATH=$B/lib:$LD_LIBRARY_PATH
~~~

**要点**

- CppAD、OpenMP、Pinocchio、GLPK 齐备时编入 libbolza
- 示例依赖 bolza；四足还需 pinocchio，机械臂还需 hpp-fcl / coal
- 库本身不依赖 Boost（INFO / 日志 / 积分均为自研或 C++17）
- CppAD 路径不对时加：-DAUTOMANIP_CPPAD_INCLUDE=<含 cppad/cg.hpp 的目录>

除移动机械臂外，任务文件和 URDF 在编译时写进二进制，运行时不用再传配置路径。

### 例子 · 运行示例

~~~bash
cartpole_demo                 # 一直跑，Ctrl+C 停止
cartpole_demo 400             # 滚 400 步后退出
double_integrator_demo 400
quadrotor_demo 400
ballbot_demo 400              # DDP，默认
ballbot_demo 0 slp            # SLP，一直跑
legged_robot_demo 400         # DDP，ANYmal C
legged_robot_demo 400 sqp
legged_robot_demo 400 ipm
mobile_manipulator_demo              # Franka Panda，一直跑
mobile_manipulator_demo pr2          # Willow Garage PR2
mobile_manipulator_demo ridgeback    # Clearpath Ridgeback + UR5
mobile_manipulator_demo kinova       # Kinova Jaco2，j2n6s300
~~~

**要点**

- 第一个参数是 MRT 步数；0 或省略表示一直跑
- MRT 频率 400 Hz，400 步约 1 秒仿真
- mobile_manipulator_demo 的机型与步数顺序不限，省略机型时为 Franka
- 机型别名：panda, ridgeback_ur5, j2n6, j2n6s300, j2n7s300, mabi_mobile

Cartpole、Quadrotor、Ballbot、四足和机械臂第一次求解会把动力学库生成到 /tmp/automanip/<name>；机械臂按机型分到 /tmp/automanip/mobile_manipulator/<robot>。

### 例子 · 用 launch 启动（一直跑，DDP）

~~~bash
R=$PWD/src/autonomy/automanip
L=$R/examples/launch
autolink launch start $L/cartpole.launch
autolink launch start $L/double_integrator.launch
autolink launch start $L/quadrotor.launch
autolink launch start $L/ballbot.launch
autolink launch start $L/legged_robot.launch
autolink launch start $L/mobile_manipulator.launch

# 规划栈进程
export AUTOMANIP_PATH=$R
B=$PWD/build/autonomy
export LD_LIBRARY_PATH=$B/lib:$LD_LIBRARY_PATH
export PATH=$B/bin:$PATH
automanip -n
automanip
~~~

**要点**

- 安装后的 launch 在 share/automanip/launch/
- launch 不带步数，进程一直跑，求解器用 DDP
- 线程优先级设不成功时会打出 warning，求解仍继续
- 规划配置在 share/automanip/conf/（可用 --conf 指定其他文件）

automanip.launch 的前提：AUTOMANIP_PATH、AUTOLINK_LAUNCH_PATH、AUTOLINK_DAG_PATH、AUTOLINK_LIB_PATH、LD_LIBRARY_PATH、PATH。

### 例子 · 图 4-3 在 autoviz 里看

![先开 autoviz 或先开示例都可以，描述会周期性重发。机体几何只走 RobotModel；MarkerArray 画目标/足端等叠加物。](images/diag_amp_4_3.png)

**读图结论**：先开 autoviz 或先开示例都可以，描述会周期性重发。机体几何只走 RobotModel；MarkerArray 画目标/足端等叠加物。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 属性 | 值 |
|---|---|
| Description Source | Topic |
| Description Topic | /robot_description |
| 固定坐标系 | map（默认） |
| 显示项 | RobotModel（机体几何）+ MarkerArray（目标/足端等叠加物）+ Path（预测轨迹） |

### 边界 · 图 4-4 话题表（一）：模型与状态

![移动机械臂只发 map→基座、仍可动的连杆和末端，另有 map→command；相机、外壳和 removeJoints 锁住的关节不发坐标轴。](images/diag_amp_4_4.png)

**读图结论**：移动机械臂只发 map→基座、仍可动的连杆和末端，另有 map→command；相机、外壳和 removeJoints 锁住的关节不发坐标轴。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 通道 | 消息 | 作用 |
|---|---|---|
| /robot_description | std_msgs/String | URDF，RobotModel 的 Description Topic |
| /joint_states | sensor_msgs/JointState | 与 URDF 关节同名 |
| /tf | tf2_msgs/TFMessage | map 到根连杆及活动 link；Ballbot 另有 world / command |
| /<name>/path | nav_msgs/Path | MPC 预测轨迹；移动机械臂是基座轨迹 |
| /<name>/markers | visualization_msgs/MarkerArray | 目标；移动机械臂还有基座与末端折线 |

### 边界 · 图 4-5 话题表（二）：目标与交互

![移动机械臂的末端参考从当前位姿按约 0.8 m/s、2.0 rad/s 走到目标，不会在一个规划窗口里甩到位；开环初始目标是 (1, 0, 1)，在发出标记前不会执行。](images/diag_amp_4_5.png)

**读图结论**：移动机械臂的末端参考从当前位姿按约 0.8 m/s、2.0 rad/s 走到目标，不会在一个规划窗口里甩到位；开环初始目标是 (1, 0, 1)，在发出标记前不会执行。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 通道 | 消息 | 作用 |
|---|---|---|
| /simple_marker/update | InteractiveMarkerUpdate | 移动机械臂发布，标记名 Goal；拖动后的位姿写回 |
| /simple_marker/feedback | InteractiveMarkerFeedback | 移动机械臂订阅；菜单项 id 1 Send target pose 才执行 |
| /<name>/target_pose | geometry_msgs/PoseStamped | 订阅；新消息改目标，未写到的分量保持上次值 |
| /goal_pose | geometry_msgs/PoseStamped | 订阅；autoviz 工具栏 Nav Goal 的默认话题 |
| /cmd_vel | geometry_msgs/TwistStamped | Ballbot 发布，航向坐标系 dummy_base1 下的平面速度与偏航角速度 |

### 验证 · 图 4-6 模型与资源解析

![移动机械臂按机型直接取 assets 里的那份 URDF，再做同样的网格改写。](images/diag_amp_4_6.png)

**读图结论**：移动机械臂按机型直接取 assets 里的那份 URDF，再做同样的网格改写。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- URDF 与网格在 bolza/examples/assets：cartpole、double_integrator、quadrotor、ballbot、anymal_c、mobile_manipulator（franka、pr2、ridgeback_ur5、kinova、mabi_mobile）。
- LoadExampleRobotDescription 解析 URDF：优先编译期路径，失败回退 `AUTOMANIP_ROBOTIC_ASSETS` / `BOLZA_ROBOTIC_ASSETS`。
- 把 `file://$(find …)` 规范成 package://，并在 sibling meshes/ 存在时把 package://ocs2_robotic_assets/... 改写为绝对路径。
- 未改写的 package URI 仍可由 Autoviz 的 MeshResourceResolver 解析；Mabi-Mobile 的 URDF 只有长方体，没有网格文件。

---

### 小结 · 第 4 章复盘：示例与可视化

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 示例可编译可运行 | 编译命令 + 参数校验 + 求解器白名单 | 代码页与图 4-2 核对 |
| 模型与轨迹可见 | Autolink 话题表 + autoviz 资源解析 | 图 4-4 / 4-5 / 4-6 核对 |

**常见误解**

- × 模型看不到就先查渲染
- × 忽略求解器白名单，传入不支持的求解器名

**验证判据**

- ✓ 按代码页编译并运行一个示例
- ✓ 用 launch 启动 DDP 示例
- ✓ 按图 4-4 / 4-5 核对话题与消息类型

**本章总结**

示例是规划栈的最小可视闭环：编译先行，autoviz 与 demo 谁先起都可以；看不到模型先查 URDF 路径。

**遗留问题与待确认**

- 各示例的求解耗时未在本册量化，待确认

**下一章**：[第 5 章 软件联调默认值离真机还差哪几步？](#第-5-章-软件联调默认值离真机还差哪几步)

---

## 第 5 章 软件联调默认值离真机还差哪几步？

*规划约定、执行检查、话题控制器、Servo、取消协议与回归验证*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 软件联调默认值离真机还差哪几步？ |
| 学习目标 | 01. 逐条复述规划与执行约定<br>02. 说清取消协议与 Servo 边界<br>03. 设计一次真机前回归验证 |
| 前置知识 | 第 2–4 章规划、求解与示例；机械臂真机安全常识 |
| 核心概念 | 规划约定 · 执行检查 · Servo · 取消协议 · 回归验证 |
| 机制 | 默认值只用于软件联调；真机前必须验证驱动侧看门狗、取消响应和独立急停，并跑回归验证。 |
| 案例 | 图 5-1 汇总规划约定，图 5-2 汇总执行约定，图 5-3 给出取消协议与 Servo 的边界，代码页给出回归验证。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界○ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

这些默认值用于软件联调。真机使用前须验证驱动侧看门狗、取消响应和独立急停。

### 问题 · 图 5-1 规划约定

![规划成功不会更新场景中的实测关节状态——这是串联多段规划时最容易忽略的一条。](images/diag_amp_5_1.png)

**读图结论**：规划成功不会更新场景中的实测关节状态——这是串联多段规划时最容易忽略的一条。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 规划成功不会更新场景中的实测关节状态；串联多段离线规划时，调用方应显式提供下一段的 start_state。
- 启用 use_joint_trajectory_controller 时，省略起点的规划要求最近 250 ms 内收到完整的规划组关节位置；缺失、重复或非有限的位置会导致请求失败。
- 离线模式可提供显式起点或设置场景状态。
- 指定的规划器或碰撞检测器无法创建、初始化时返回失败。
- 配置中的 simple 控制器仍只记录日志，不能用于真机到位判定。

### 形式化 · 图 5-2 执行约定

![话题控制器要求驱动持续发布 joint_states_topic，否则不会报告成功。](images/diag_amp_5_2.png)

**读图结论**：话题控制器要求驱动持续发布 joint_states_topic，否则不会报告成功。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 执行前检查整条轨迹的关节名、点维度、数值和相对时间。
- 首点时间为零时，实测起点必须落在 goal_joint_tolerance 内，默认 0.01 rad 或 m。
- 启用逐点检查时，单点指令的时间为剩余段时长。
- 话题控制器要求驱动持续发布 joint_states_topic；最后一条指令发出且达到计划终点时间后，必须再收到满足目标容差的反馈才会报告成功。
- 超过 execution_timeout_seconds 返回超时；反馈时效按进程单调时钟接收时间计算，无法识别上游重复发送的旧样本。

### 例子 · 图 5-3 取消协议与 Servo

![取消协议只发 Bool 且无停止确认，不能据此判定物理停机；Servo 在命令间隔 100 ms、反馈超过 250 ms 或轨迹执行时停止发布运动指令。](images/diag_amp_5_3.png)

**读图结论**：取消协议只发 Bool 且无停止确认，不能据此判定物理停机；Servo 在命令间隔 100 ms、反馈超过 250 ms 或轨迹执行时停止发布运动指令。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

- 取消或执行中断时，话题控制器向 <trajectory_topic>/cancel 发送 automsgs.msgs.std_msgs.Bool（data=true），默认 /arm_controller/joint_trajectory/cancel。
- 驱动需订阅该话题、停止当前运动并清除待执行指令；此协议尚无停止确认，不能据此判定物理停机。
- Servo 使用空间旋转误差和 SVD 阻尼最小二乘；奇异阈值作用于最小奇异值，旧的可操作度阈值需要重新标定。
- 命令间隔达到 100 ms、反馈超过 250 ms 或轨迹正在执行时，Servo 停止发布运动指令。
- 活动流中断时会向 /servo_server/delta_joint_cmds/cancel 请求停止；恢复后需发送新命令。

### 验证 · 回归验证

~~~bash
A=trajectory_execution_manager
B=damped_least_squares
S='servo_watchdog|servo'
PAT="automanip[.]($A|$B|$S)_test"
ctest --test-dir <build-dir> -R "$PAT" \
  --output-on-failure
~~~

**要点**

- 启用 AUTOMANIP_BUILD_TEST 和 BUILD_TESTING，以及规划依赖后运行
- 覆盖执行反馈、SVD 求解、Servo 指令断流和基本运动行为
- 与 MoveIt 2 的规划质量差异尚需在相同模型、场景、限制和时限下测量
- 当前没有可复现的整体对齐百分比

回归测试是软件层面的验证，不替代真机验收。

---

### 小结 · 第 5 章复盘：规划与执行约定

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 真机前风险可控 | 规划 / 执行约定 + 取消协议 + 独立急停检查 | 图 5-1 / 5-2 与回归验证 |
| 取消请求有响应 | 取消协议与 Servo 边界 | 图 5-3 与回归验证代码 |

**常见误解**

- × 把软件联调默认值直接带上真机
- × 没有独立急停，只依赖软件取消

**验证判据**

- ✓ 逐条对照图 5-1 / 5-2 检查一次联调
- ✓ 复现取消协议并记录响应
- ✓ 按代码页完成一次回归验证

**本章总结**

规划栈的默认值是联调起点，不是安全认证；真机前的看门狗、取消响应与独立急停必须逐条验证。

**遗留问题与待确认**

- 真机驱动侧看门狗与急停响应时间需按具体硬件实测，待确认

**下一章**：[第 6 章 编译之后，autoviz 与 demo 谁先起？看不到模型先查哪里？](#第-6-章-编译之后autoviz-与-demo-谁先起看不到模型先查哪里)

---

## 第 6 章 编译之后，autoviz 与 demo 谁先起？看不到模型先查哪里？

*规划栈参数表、失败模式与启动顺序：编译先行，显示与示例可互换*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 编译之后，autoviz 与 demo 谁先起？看不到模型先查哪里？ |
| 学习目标 | 01. 按编译先行、显示与示例可互换启动<br>02. 查参数表定位规划栈配置<br>03. 按失败模式表处理常见问题 |
| 前置知识 | 第 4–5 章示例与约定；能运行 CMake 与 autoviz |
| 核心概念 | 规划栈参数 · 失败模式 · 启动顺序 · URDF 路径 · 求解器白名单 |
| 机制 | 编译必须先完成；autoviz 与 demo 谁先起都可以，描述会周期性重发。仍看不到模型时，先查 URDF 路径而不是渲染。 |
| 案例 | 图 6-1 列出规划栈参数，图 6-2 把失败模式映射到原因与处理动作。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 2/6：问题✓ 直觉○ 形式化○ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

编译必须先完成；autoviz 与 demo 谁先起都可以，描述会周期性重发。仍看不到模型时，先查 URDF 路径而不是查渲染。

### 问题 · 图 6-1 规划栈参数

![默认值决定规划与执行边界：planner_id=pilz_ptp、collision_detector=fcl、execution_timeout_seconds=30。](images/diag_amp_6_1.png)

**读图结论**：默认值决定规划与执行边界：planner_id=pilz_ptp、collision_detector=fcl、execution_timeout_seconds=30。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 参数 | 默认 | 作用 | 调错的后果 |
|---|---|---|---|
| planner_id | pilz_ptp | 选规划器 | 写了未注册的名字时规划直接失败 |
| planning_time_milliseconds | 2000 | 单次规划时间上限 | 过短时复杂场景频繁超时 |
| goal_joint_tolerance | 0.01 rad | 关节目标容差 | 过松时到位姿态偏 |
| goal_position_tolerance | 0.001 m | 末端位置容差 | 过松时抓取点偏移 |
| max_velocity / max_acceleration | 1.0 / 2.0 | 关节速度与加速度上限 | 超过驱动器能力时轨迹不可执行 |
| collision_detector | fcl | 碰撞检测后端 | 未编译时回退 aabb |
| execution_timeout_seconds | 30 | 执行超时 | 过短时长轨迹被判失败 |

### 边界 · 图 6-2 失败模式

![编译必须先完成，autoviz 与 demo 谁先起都可以；看不到模型先查 URDF 路径而不是渲染。](images/diag_amp_6_2.png)

**读图结论**：编译必须先完成，autoviz 与 demo 谁先起都可以；看不到模型先查 URDF 路径而不是渲染。

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 启动即报 URDF 读取失败 | robot_description 路径不对 | 用安装后的 share/ 路径 |
| 规划总是失败 | 目标不可达或初始状态在碰撞里 | 先查场景与起始位姿 |
| 轨迹发出但不动 | 控制器 id 或话题不匹配 | 核对 controller_id 与 trajectory_topic |
| 执行到一半超时 | 轨迹时长超过 execution_timeout_seconds | 放宽超时或降速 |
| 关节状态缺失 | /joint_states 没人发 | 先起驱动或仿真 |
| 末端姿态总是差一点 | 容差与规划器不匹配 | 调 goal_orientation_tolerance，或换规划器 |

---

### 小结 · 第 6 章复盘：参数与排障

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 示例可启动可显示 | 编译先行 + autoviz 与 demo 可互换 | 按图 4-3 与代码页复现 |
| 故障可定位 | 参数表 + 失败模式表 | 图 6-1 / 6-2 逐项检查 |

**常见误解**

- × 把参数表当成可随意覆盖的默认值
- × 看不到模型就重装 autoviz

**验证判据**

- ✓ 复现编译先行、显示与示例互换的启动
- ✓ 按图 6-1 核对一个参数
- ✓ 按图 6-2 处理一个失败模式

**本章总结**

排障顺序由依赖决定：编译必须先完成，autoviz 与 demo 互不依赖；资源问题先查路径。

**遗留问题与待确认**

- 各参数在生产机械臂上的安全范围需按硬件确认，待确认

---

## 全册复盘：下一步做什么？

- automanip 分两半：automanip 负责几何路径 + 时间律 + 执行，bolza 负责带动力学的滚动优化
- 规划流水线：动作请求 → 场景模型 → 四类规划器 → 六个适配器 → 时间参数化 → 执行 → 状态回写
- bolza 求解器：DDP 默认，约束变硬试 SQP/IPM，低维可试 SLP；示例覆盖倒立摆、球上平衡、四旋翼、四足、移动机械臂
- 示例通过 autolink 发布 /robot_description、/joint_states、/tf、/<name>/path、/<name>/markers 给 autoviz
- 规划与执行约定是软件联调默认值，真机前须验证驱动看门狗、取消响应与独立急停

学完本册后，按各章末的遗留问题与验证清单回到仓库复跑一遍。

---

## 附录

### A. 参考文档

- `docs/source/09_Control/05_manipulation.md`
- `automanip/README.md`、`automanip/automanip/README.md`、`automanip/examples/README.md`
- `automanip/bolza/docs/README.md`（01_overview ~ 13_faq）
- `automanip/launch/automanip.launch`、`automanip/config/automanip.yaml`

### B. 命令速查

~~~bash
cmake --build build/autonomy -j"$(nproc)" --target cartpole_demo ballbot_demo quadrotor_demo legged_robot_demo mobile_manipulator_demo
export PATH=$PWD/build/autonomy/bin:$PATH
export LD_LIBRARY_PATH=$PWD/build/autonomy/lib:$LD_LIBRARY_PATH
cartpole_demo 400
ballbot_demo 0 slp
legged_robot_demo 400 sqp
mobile_manipulator_demo pr2
autolink launch start src/autonomy/automanip/examples/launch/cartpole.launch
automanip -n
automanip
~~~

---

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

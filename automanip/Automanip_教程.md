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

## 目录

1. [第 1 章 认识 Automanip](#第-1-章-认识-automanip)
2. [第 2 章 规划栈结构](#第-2-章-规划栈结构)
3. [第 3 章 bolza 求解器](#第-3-章-bolza-求解器)
4. [第 4 章 示例与可视化](#第-4-章-示例与可视化)
5. [第 5 章 规划与执行约定](#第-5-章-规划与执行约定)
6. [第 6 章 参数与排障](#第-6-章-参数与排障)

### 图 0-1 · 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合](images/diag_amp_sixq.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

导读图。左列：是什么——机械臂规划执行栈 + OCP 子库 bolza：动作请求进，关节轨迹出；解决什么问题——机械臂要规划、要时间参数化、要最优控制求解器；有什么好处——四类规划器 + 六个适配器 + bolza 五族求解器 + 六个示例。右列：给谁用——机械臂算法、OCP / MPC 开发、仿真联调、可视化调试；怎么用——发 /automanip/move → 看轨迹；示例编译运行；autoviz 看模型；和谁配合——automsgs 定类型、autolink 传动作与轨迹、autoviz 看、autonomy 下任务。右侧标出展开章节；先看总图，再按章深入。

### 图 0-2 · 是什么：机械臂规划执行栈 + OCP 子库 bolza

![是什么：机械臂规划执行栈 + OCP 子库 bolza](images/diag_amp_what.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

链路：动作请求（/automanip/move MotionPlanRequest） → 规划器（pilz / ompl chomp / stomp） → 适配器链（六个适配器 顺序固定） → 时间参数化（解出 s(t) 速度加速度在限内） → 执行（/arm_controller/ joint_trajectory）。五条特征：四类规划器——pilz / ompl / chomp / stomp 按场景选；六个适配器——起点补齐 → 加密采样 → 时间参数化 → 校验；bolza 求解器——DDP / SQP / IPM / SLP / MPC，源自 OCS2；六个示例——每个示例一个 OCP，改目标方式明确；可视化——URDF、关节、轨迹、目标经 autolink 发给 autoviz。关键数字：4 类规划器——pilz · ompl · chomp · stomp；6 个适配器——顺序不能随意换，跳过即失效；5 族求解器——DDP · SQP · IPM · SLP · MPC。边界：automanip 管机械臂的规划与执行；通用最优控制问题交给 bolza 求解。

### 图 0-3 · 解决什么问题：六个现场，每个坑对应一条机制

![解决什么问题：六个现场，每个坑对应一条机制](images/diag_amp_pain.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

六组对应：机械臂没有统一规划入口 —— /automanip/move 动作 + MotionPlanRequest，得到「一条请求走完整条流水线」；几何路径有了但没有时间律 —— 适配器链 + time_parameterization，得到「轨迹带时间戳，控制器可执行」；适配器换序 / 跳过就失效 —— 默认六步顺序固定，得到「跳过 time_parameterization 控制器无法执行」；自己写 OCP 门槛高 —— bolza::Problem + 十个模块，得到「五个求解器族可选」；看不到模型与轨迹 —— URDF、关节、轨迹经 autolink 发给 autoviz，得到「在 autoviz 里看模型与轨迹」；执行中要取消 / 接管 —— 取消协议与 Servo，得到「状态机明确，可中断可接管」。共同机制：几何路径与时间律分开解，适配器链保证顺序，bolza 负责最优控制。

### 图 0-4 · 有什么好处：六条收益与代价

![有什么好处：六条收益与代价](images/diag_amp_benefit.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

六条收益：四类规划器——pilz / ompl / chomp / stomp 按场景选；六个适配器——起点补齐 → 加密采样 → 时间参数化 → 校验；bolza 求解器——DDP / SQP / IPM / SLP / MPC，源自 OCS2；六个示例——每个示例一个 OCP，改目标方式明确；可视化——URDF、关节、轨迹、目标经 autolink 发给 autoviz；执行约定——起点、执行检查、话题控制器、Servo、取消协议。代价：适配器顺序不能随意换；跳过 time_parameterization 轨迹只有几何没有时间戳。

### 图 0-5 · 给谁用：六类角色，各看各的一张图

![给谁用：六类角色，各看各的一张图](images/diag_amp_who.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

六类角色与第一站：机械臂算法（规划器选型与适配器链，第 2 章）；OCP / MPC 开发（bolza::Problem 与求解器族，第 3 章）；示例上手（六个示例编译运行，第 4 章）；可视化调试（autoviz 配置与话题表，第 4 章）；执行联调（规划与执行约定、取消协议，第 5 章）；排障（参数表与失败模式，第 6 章）。判断自己属于哪类：看你现在手头是「选规划器」「写 OCP」「跑示例」还是「排障」。

### 图 0-6 · 怎么用：四件事，四条路径

![怎么用：四件事，四条路径](images/diag_amp_how.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

四条路径（入口 → 通过判据）：1 发一条规划请求——动作请求进，轨迹出，入口 /automanip/move (MotionPlanRequest)，通过判据「轨迹发到 /arm_controller/joint_trajectory」；2 选规划器——四类规划器按场景选，入口 pilz / ompl / chomp / stomp，通过判据「几何路径 q(s) 生成」；3 写一个 OCP——bolza::Problem 交给求解器，入口 bolza::Problem / DDP / SQP / IPM / SLP / MPC，通过判据「求解收敛，轨迹可用」；4 看模型与轨迹——autoviz 订阅话题，入口 autoviz 配置 + 话题表，通过判据「模型、关节、轨迹、目标可见」。所有路径的前提：先确认 autolink 在跑，动作与话题通道名对得上。

### 图 0-7 · 和谁配合：上下游都是标准接口

![和谁配合：上下游都是标准接口](images/diag_amp_integ.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

配合关系：automsgs 给它「消息类型（MotionPlanRequest / JointTrajectory）」，收它「按类型收发」；autolink 给它「动作与通道、launch」，收它「动作请求 / 轨迹发布」；bolza 给它「OCP 求解（DDP / SQP / IPM / SLP / MPC）」，收它「问题定义与解」；autoviz 给它「模型、关节、轨迹、目标」，收它「话题数据」；autonomy 给它「上层任务（去 B 点 / 抓取）」，收它「规划请求」。要点：消息类型由 automsgs 定义，动作与通道由 autolink 承载，模型与轨迹在 autoviz 看。

### 图 0-8 · 使用者导航：按你要做的事找章节

![使用者导航：按你要做的事找章节](images/diag_amp_nav.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。发一条规划请求看轨迹 → 第 2 章 → /automanip/move (MotionPlanRequest) → 轨迹发到 /arm_controller/joint_trajectory；选规划器 → 第 2 章 → pilz / ompl / chomp / stomp → 几何路径 q(s) 生成；写一个 OCP 交给 bolza → 第 3 章 → bolza::Problem + 五族求解器 → 求解收敛；跑示例 / 看可视化 → 第 4 章 → 编译示例 + autoviz 话题表 → 模型与轨迹可见；执行联调 / 取消 → 第 5 章 → 执行约定 + 取消协议 + Servo → 可中断可接管；参数与排障 → 第 6 章 → 参数表 + 失败模式 → 定位到某一项。第一次用按从上往下走（第 2 章发一条规划请求）；已经在用，直接按任务跳章。

---

## 第 1 章 认识 Automanip

*机械臂规划 / 执行栈 + OCP 子库 bolza*

默认行为：automanip 起一个 MoveIt 同构的规划与执行服务，默认加载 test_arm 的 URDF / SRDF、规划组 arm、pilz_ptp 规划器与 kdl 运动学；轨迹发到 /arm_controller/joint_trajectory，动作入口是 /automanip/move。

### 图 1-1 · 两个子包

![两个子包](images/diag_amp_1_1.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：规划栈借鉴 MoveIt 的分层：model/ 管 URDF/SRDF 与正运动学，motion/ 分碰撞、动力学、执行、运动学、场景与伺服，dispatch/ 提供动作服务与 MoveGroup 风格接口。

**图中要点**：

| 子包 | 路径 | 职责 |
|---|---|---|
| 规划执行栈 | automanip/ | 模型、规划、流水线、执行、动作服务 |
| OCP 求解器 | bolza/（libbolza） | DDP、IPM、Frank-Wolfe、MPC 等最优控制 |

### 图 1-2 · 与 MoveIt2 的关系

![与 MoveIt2 的关系](images/diag_amp_1_2.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：相对 MoveIt2：算法与接口高度同构，但不是全量产品等价。

**图中要点**：

| 维度 | 说明 |
|---|---|
| 算法与接口 | 高度同构：规划组、规划器、适配器链、MoveGroup 风格接口 |
| 产品等价 | 非全量等价；Setup GUI / Bullet / warehouse / RViz 明确不做 |
| 布局 | 对齐 autonomy/planning：根目录 Server/main，common/ 接口，planner/<algo>/ 仅算法分桶 |
| 类型 | 直接使用 automsgs::msgs::* 与 automanip/proto，不以平行 POD 定义 |
| 插件 | 文件尾 AUTOLINK_PLUGIN_MANAGER_REGISTER_PLUGIN，别名在 plugin_ids.hpp / plugin_registry.cpp |

### 图 1-3 · 目标边界

![目标边界](images/diag_amp_1_3.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：这些默认值用于软件联调。真机使用前须验证驱动侧看门狗、取消响应和独立急停。

**图中要点**：

| 目标 | 状态 |
|---|---|
| 固定工位 runtime | 已实现规划和反馈监控，真机验收待完成 |
| Setup GUI / Bullet / warehouse / RViz | 明确不做 |
| 驱动固件力矩施加 | 模块外（订阅 effort_command） |
| VHACD / TRAC-IK / Octomap | FEATURE 可选 |
| fcl / ompl / ruckig / kdl / urdfdom / pinocchio | FEATURE 可选 |

### 图 1-4 · 进程与二进制

![进程与二进制](images/diag_amp_1_4.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：launch/automanip.launch 以 binary 方式启动 automanip，exception_handler=respawn，respawn_limit=3。

**图中要点**：

| 二进制 | 说明 |
|---|---|
| automanip | ManipulationServer（/automanip/move） |
| automanip.manipulation | 同上（兼容别名入口） |
| automanip.manipulation.setup | Setup CLI lite |
| *_demo | bolza OCP 示例：cartpole、ballbot、quadrotor、legged_robot、mobile_manipulator 等 |

---

## 第 2 章 规划栈结构

*模型、规划、流水线、约束、运动、调度六层*

规划器给出一条几何路径 q(s)，时间参数化要解出 s(t)，使速度与加速度都在限值内。

### automanip/automanip 目录结构

```text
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
```

**要点**

- 根目录 Server/main，与 autonomy/planning 布局一致
- planner/ 只放算法，pipeline/ 与 constraints/ 是非算法规划基础设施
- MotionPlanRequest 在 pipeline/motion_plan_request.*（pb + 运行时 shared_ptr）
- 复用 autonomy/common 与 autolink/common/file.hpp

common/ 仅 *_interface.hpp，命名空间 automanip::common，对齐 control/common。

### 图 2-1 · Automanip 规划执行栈与 bolza 求解器分层

![Automanip 规划执行栈与 bolza 求解器分层](images/diag_automanip_arch.png)

*自制图：依据 automanip/README.md、automanip/automanip/README.md 与 bolza 源码整理*

Automanip 由上下两层组成。上层是 automanip/automanip 规划执行栈，三列职责清晰：左列入口与接口——/automanip/move 动作服务、MoveGroup 兼容接口、CLI 与 setup，类型上直接复用 automsgs（JointState、JointTrajectory、Pose 等）与 automanip/proto（MotionPlanRequest/Response）；中列规划栈——model 模型域与正运动学（URDF/SRDF、KDL）、planner 只放算法（pilz、ompl、chomp、stomp）、适配器链六步、motion 场景 / 碰撞 / 运动学 / 动力学 / 执行 / 伺服、dispatch 的 move_group_interface 与 action_server，以及 utils 里的 trajopt 轨迹优化核；下层是 bolza 求解器，源码分层为 mpc/ → ddp | sqp | ipm | slp | qp → oc/ → core/，上层接口是 bolza::Problem，扩展模块包括 switched_model、bilevel、frank_wolfe、perceptive、mpcnet、pinocchio、python 与 tools。planning 与 bolza 之间通过轨迹与模型解耦：规划器给出几何路径 q(s)，适配器链补齐起点、加密采样并做时间参数化，最终轨迹发到 /arm_controller/joint_trajectory，执行反馈经 /joint_states 回写。默认 planner_id 是 pilz_ptp，规划组 arm，goal_joint_tolerance 0.01 rad，max_velocity 1.0 rad/s、max_acceleration 2.0 rad/s^2。

### 图 2-2 · 类型约定：直接使用 automsgs 与 automanip/proto

![类型约定：直接使用 automsgs 与 automanip/proto](images/diag_amp_2_2.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：辅助工具：model/joint_state_utilities.hpp、motion/scene/collision_object_helpers.hpp、motion/kinematics/pose_interpolation.hpp。

**图中要点**：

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

### 图 2-3 · 规划流水线

![规划流水线](images/diag_amp_2_3.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：跳过 time_parameterization 适配器，轨迹只有几何没有时间戳，控制器无法执行。

**图中步骤**：

1. **动作请求** — 经 /automanip/move 进入，构造 MotionPlanRequest。
2. **场景与模型** — URDF/SRDF、当前关节状态、碰撞场景与约束。
3. **规划器** — pilz / ompl / chomp / stomp 生成几何路径 q(s)。
4. **适配器链** — 默认六个适配器依次处理起点、采样、时间参数化与校验。
5. **时间参数化** — 解出 s(t)，使速度与加速度都在限值内。
6. **执行** — 轨迹发到 /arm_controller/joint_trajectory，监控反馈。
7. **状态回写** — 关节状态经 /joint_states 回读，供下一段规划使用。

### 图 2-4 · 规划请求的五段流水线与适配器链六步

![规划请求的五段流水线与适配器链六步](images/diag_automanip_flow.png)

*自制图：依据 automanip/automanip 源码与 docs/source/09_Control/05_manipulation.md 整理*

一条规划请求从左列五段流水线经过。① 动作请求：经 /automanip/move 进入，构造 MotionPlanRequest，MoveGroup 接口同源；② 场景与模型：加载 URDF/SRDF、规划组 arm、当前 /joint_states 作为起点，加上碰撞场景与路径约束；③ 规划器：pilz_ptp（默认）/ ompl / chomp / stomp 生成几何路径 q(s)；④ 适配器链：默认六步依次处理——fix_start_state_bounds（补齐起点边界）、fix_start_state_path_constraints（补齐起点路径约束）、dense_sample（对几何路径加密采样）、time_parameterization（解出时间律 s(t)，满足 |q_dot| ≤ v_max、|q_ddot| ≤ a_max）、validate_path（校验路径合法性）、check_constraints（检查约束是否满足）；⑤ 执行与回写：轨迹发到 /arm_controller/joint_trajectory，监控执行反馈，/joint_states 回读供下一段规划使用。适配器顺序不能随意换：先补齐起点状态，再加密采样，最后才做时间参数化与校验；跳过 time_parameterization，轨迹只有几何没有时间戳，控制器无法执行；任何一步失败，整条规划失败并返回错误码。规划器决定成功率与确定性，六个适配器决定轨迹能不能被执行器接受，两者都不可省。

### 图 2-5 · 目标经场景与规划器变成几何路径，六个适配器补时间律；下方两栏是规划器族与 bolza 的分工

![目标经场景与规划器变成几何路径，六个适配器补时间律；下方两栏是规划器族与 bolza 的分工](images/fig_manip_pipeline.png)

*图源：docs/source/09_Control/images/fig_manip_pipeline.png*

上半条是 automanip 的主链路：动作请求经场景与模型进入四类规划器之一（pilz_ptp / lin / circ 求确定性，ompl 采样、chomp 与 stomp 优化），输出只是几何路径 q(s)；再经六个适配器补齐起点、加密采样、做时间参数化与双重校验，才变成带时间戳、可执行的关节轨迹。下半条是 bolza 的分工：它不产几何路径，而是在给定动力学 x_{k+1}=f(x_k,u_k) 与代价 l(x,u) 下求最优控制序列 u_{0:N-1}，典型用法是在线滚动 MPC。两条链路共用一个仓库但边界清晰：automanip 面向「已知几何、要可执行」，bolza 面向「已知动力学、要最优」。

### 图 2-6 · 四类规划器

![四类规划器](images/diag_amp_2_6.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：规划器的选择决定成功率与确定性，六个适配器决定轨迹能不能被执行器接受，两者都不可省。

**图中要点**：

| 规划器 | 适合 | 说明 |
|---|---|---|
| pilz_ptp / lin / circ | 工业节拍 | 点到点、直线、圆弧，结果确定 |
| ompl | 复杂障碍 | 采样式规划，时间换成功率 |
| chomp | 平滑轨迹 | 以优化为主，依赖初值 |
| stomp | 噪声鲁棒 | 随机优化，适合带约束的路径 |

### 图 2-7 · 适配器链默认六步（顺序不能随意换）

![适配器链默认六步（顺序不能随意换）](images/diag_amp_2_7.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：顺序逻辑：先补齐起点状态，再加密采样，最后才做时间参数化与校验。

**图中要点**：

- fix_start_state_bounds：补齐起点状态的边界。
- fix_start_state_path_constraints：补齐起点的路径约束。
- dense_sample：对几何路径加密采样。
- time_parameterization：为路径生成时间律 s(t)。
- validate_path：校验路径合法性。
- check_constraints：检查约束是否满足。

### 图 2-8 · 深入：六个适配器的输入输出与跳过后果

![深入：六个适配器的输入输出与跳过后果](images/diag_amp_2_8.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

每个适配器只做一件事；顺序由数据依赖决定，跳过的代价总是推迟到更晚才暴露

**图解读**：适配器链的每一步都是单向变换，输出类型决定下一步能否进行。起点边界与起点路径约束排在最前，因为规划器输出的 q(s) 以当前关节状态为起点，起点不可行时后面所有计算都无意义；dense_sample 必须早于 time_parameterization，因为链式法则需要 q 对 s 的一阶与二阶导数，稀疏航点只能给出线性插值，曲率估计会失真；time_parameterization 之后才是 validate_path 与 check_constraints，前者查轨迹的合法性，后者查约束是否满足，二者失败信息不同：前者说明轨迹本身有问题，后者说明约束或容差配置过紧。

**图中要点**：

| 序 | 适配器 | 输入 → 输出 | 跳过 / 换序的后果 |
|---|---|---|---|
| 1 | fix_start_state_bounds | 关节状态 + 关节边界 → 起点钉在边界内 | 起点超出关节限位时，路径第一点就在界外，validate_path 或控制器才拒绝 |
| 2 | fix_start_state_path_constraints | 路径约束集合 + 起点 → 起点满足约束 | 起点本身在碰撞或允许区域外，直到校验才失败，前面的规划算力白花 |
| 3 | dense_sample | 稀疏航点路径 → 等间距密采样 q(s) | 后继需要 dq/ds 与 d^2q/ds^2，稀疏段差值误差大，速度、加速度估计失真 |
| 4 | time_parameterization | 几何路径 q(s) → 带时间戳轨迹 q(t) | 跳过它轨迹只有几何没有时间戳，/arm_controller/joint_trajectory 无法执行 |
| 5 | validate_path | 时间参数化结果 → 合法性结论 | 不做则把非法轨迹交给 check_constraints 或执行端，报错更晚更难定位 |
| 6 | check_constraints | 全部约束 → 通过 / 失败 | 最后一道闸；跳过则不可行轨迹直接下发，表现为执行抖动或驱动器报警 |

### 图 2-9 · 时间参数化的数学原理

![时间参数化的数学原理](images/diag_amp_2_9.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：bolza 处理另一类问题——带动力学的最优控制：min Σ l(x_k,u_k) + l_f(x_N)，s.t. x_{k+1}=f(x_k,u_k)，c(x_k,u_k)≤0。

**图中要点**：

- 规划器给出一条几何路径 q(s)，时间参数化要解出 s(t)。
- 链式法则：q_dot = (dq/ds) · s_dot；q_ddot = (d^2q/ds^2) · s_dot^2 + (dq/ds) · s_ddot。
- 约束：|q_dot| ≤ v_max，|q_ddot| ≤ a_max，求最快可行的时间律。
- time_parameterization 适配器做的就是这件事；跳过它，轨迹只有几何没有时间戳，控制器无法执行。
- 末端空间还有 max_translational_velocity（0.5 m/s）与旋转限值，与关节限值共同决定轨迹快慢。

### 图 2-10 · 深入：时间参数化的公式、约束界与参数归属

![深入：时间参数化的公式、约束界与参数归属](images/diag_amp_2_10.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

路径 q(s) 已知，求最快的可行 s(t)：所有约束最终都化成对 s_dot 与 s_ddot 的不等式

**图解读**：时间参数化的输入是几何路径 q(s)，输出是单调递增的 s(t)。链式法则把关节侧约束转成对 s_dot 与 s_ddot 的约束：速度约束 |dq/ds · s_dot| ≤ v_max 给出 s_dot 的上界；加速度约束 |d^2q/ds^2 · s_dot^2 + dq/ds · s_ddot| ≤ a_max 给出 s_ddot 的可行区间，其中曲率项 d^2q/ds^2 · s_dot^2 与速度平方成正比，这是拐角处加速度尖峰的物理来源。时间最优参数化先沿路径前向积分取最大可行 s_dot，再 backward 回代保证末段可减速停在 q(1)。除关节界外，末端还要满足 max_translational_velocity = 0.5 m/s 与旋转限值；末端容差 goal_position_tolerance = 0.001 m 对应位置，goal_joint_tolerance = 0.01 rad 对应关节，二者决定轨迹最后一段的减速长度。「跳过时间参数化」之所以致命，是因为控制器收到的是带 from-to 时间戳的轨迹点，只有几何而没有时间戳的路径无法被采样执行。

**图中要点**：

| 项 | 公式 / 取值 | 含义与越界信号 |
|---|---|---|
| 路径 | q = q(s)，s ∈ [0, 1] 归一化弧长 | 规划器给出的纯几何，无时间信息 |
| 一阶链式 | q_dot = (dq/ds) · s_dot | 关节速度由 s_dot 线性缩放；尖峰来自 s_dot |
| 二阶链式 | q_ddot = (d^2q/ds^2) · s_dot^2 + (dq/ds) · s_ddot | 第一项含 s_dot^2，是拐角处加速度尖峰的来源 |
| 关节速度界 | /q_dot/ ≤ v_max，max_velocity = 1.0 rad/s | 超限说明 s_dot 峰值过高，需放宽限值或延长轨迹 |
| 关节加速度界 | /q_ddot/ ≤ a_max，max_acceleration = 2.0 rad/s^2 | 超限多由曲率项引起，与换规划器和加密采样有关 |
| 末端线速度 | max_translational_velocity = 0.5 m/s（另有旋转限值） | 末端空间约束，与关节限值共同决定轨迹快慢 |
| 到达容差 | goal_joint_tolerance 0.01 rad；goal_position_tolerance 0.001 m | 末段减速进容差才判到达；过松会姿态偏移 |

---

## 第 3 章 bolza 求解器

*libbolza：DDP / SQP / IPM / SLP / MPC，源自 OCS2*

bolza 是纯 CMake 库，不依赖 autonomy / autocmake / autolink；命名空间 bolza，头文件 #include <bolza/...>。

### 图 3-1 · 求解器族与选型

![求解器族与选型](images/diag_amp_3_1.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：DDP 族包括 SLQ、iLQR；SQP/IPM 的二次子问题用 HPIPM（bolza/ipm/hpipm_interface.*）；路径约束用增广拉格朗日或松弛障碍。

**图中要点**：

| 族 | 类 | 适用 | 示例 |
|---|---|---|---|
| DDP | GaussNewtonDDPMPC 等 | 默认；软约束 / AL | 全部 demo |
| SQP | SqpMpc | 多重射击、路径约束较硬 | legged_robot_demo … sqp |
| IPM | IpmMpc | 内点不等式 | legged_robot_demo … ipm |
| SLP | SlpMpc | 低维或对照 | ballbot_demo … slp |

### 图 3-2 · 四个 bolza 示例的状态 / 输入维度：double_integrator (2,1)、cartpole (4,1)、ballbot (10,3)、quadrotor (12,4)

![四个 bolza 示例的状态 / 输入维度：double_integrator (2,1)、cartpole (4,1)、ballbot (10,3)、quadrotor (12,4)](images/bolza_systems.png)

*自制图：维度与约束取自 bolza/docs/04_robotic_examples.md*

四个示例按状态维度递增排列：Double Integrator (n_x, n_u) = (2, 1)，线性无路径约束，是教程与 facade 的验证用例；Cartpole (4, 1) 带输入约束 |F| ≤ F_max（默认 m_c=1, m_p=1, L=1, g=9.8, F_max=6），用 DDP 软约束或 AL 处理；Ballbot (10, 3) 无路径约束，是唯一支持 slp 对照的示例；Quadrotor (12, 4) 固定 DDP，悬停高度 1 m。规模更大的 Legged Robot (24, 24) 约束与模式相关，是唯一能跑 sqp 与 ipm 的示例。维度决定选型：DDP 用 Riccati 回传近似二次代价，对低维、软约束最稳；约束变硬再上 SQP / IPM，后者用 HPIPM 解二次子问题；SLP 只在低维或对照场景使用。命令行把求解器名作为第二个参数传入，非法名字直接以退出码 2 结束。

### 图 3-3 · bolza 的十个模块

![bolza 的十个模块](images/diag_amp_3_3.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：自动微分用 CppAD / Cg；URDF → 运动学 / 动力学 / 自碰撞用 Pinocchio、HPP-FCL（可选）。

**图中要点**：

| 模块 | 作用 |
|---|---|
| core、oc | 问题描述、变量与求解接口 |
| ddp、ipm、frank_wolfe | 三类求解器 |
| mpc、mpcnet | 滚动时域与学习型近似 |
| perceptive | 带感知约束的变体 |
| pinocchio、bilevel | 动力学后端与双层问题 |
| switched_model、sqp、slp | 切换模型与多重射击求解器 |

### 最小用法：bolza::Problem

```cpp
#include <bolza/problem.hpp>

bolza::Problem problem;
problem.SetLinearDynamics(A, B);          // 或 SetDynamics(...)
problem.AddQuadraticCost(Q, R);
problem.AddQuadraticFinalCost(Qf);
problem.SetInitialState(x0);
problem.SetTarget(x_star);

// Autolink demo：GaussNewtonDDPMPC(..., problem.GetOptimalControlProblem(), ...)
// 无可视化：bolza::Solve(options, &problem, &summary)  →  tutorial/solve_double_integrator.cpp
```

**要点**

- 纯库教程目标：bolza_tutorial_di
- legged_robot / mobile_manipulator 仍用底层 OptimalControlProblem（切换参考 / 软约束较多）
- 默认求解器是 Gauss-Newton DDP
- ballbot_demo 第二个参数可换成已移植的 SLP

double_integrator / cartpole / quadrotor / ballbot 各用 {name}.hpp / {name}.cpp，经 bolza::Problem 装动力学与二次代价。

### 图 3-4 · Cartpole 的状态与输入定义：x = [θ, p, θ_dot, p_dot]^T，u = F，|F| ≤ F_max；m_c、m_p、ℓ、g 是模型参数

![Cartpole 的状态与输入定义：x = [θ, p, θ_dot, p_dot]^T，u = F，|F| ≤ F_max；m_c、m_p、ℓ、g 是模型参数](images/cartpole.png)

*图源：bolza/docs/images/cartpole.svg（TikZ 原图）*

这张图给出 bolza 最少需要的建模要素：广义坐标 p（小车位移）与 θ（摆角），组成状态 x = [θ, p, θ_dot, p_dot]^T，共 4 维；输入只有水平推力 F，且带硬界 |F| ≤ F_max。图上的 m_c（小车质量）、m_p（摆球质量）、ℓ（摆长，默认 L/2）、g（9.8）与 F_max（默认 6）就是 task.info 里 `cartpole_parameters` 块的参数。写 OCP 时，这一张图对应三件事：动力学 f 由拉格朗日方程导出、代价 Q/R/Q_f 选在对角权重上、约束写成 e + D·F ≥ 0（e = [F_max; F_max]，D = [1; -1]）。对照 Double Integrator 的 (2,1) 维度，就能理解为什么 cartpole 必须用软约束 DDP 或增广拉格朗日来对待这个输入界。

### 图 3-5 · 求解器命令行与实时排查

![求解器命令行与实时排查](images/diag_amp_3_5.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：任务里的 MRT 频率是 400 Hz，所以 400 步大约是 1 秒仿真。

**图中要点**：

| 项 | 说明 |
|---|---|
| ballbot_demo | 第二个参数只接受 ddp 或 slp |
| legged_robot_demo | 第二个参数只接受 ddp、sqp 或 ipm |
| 其余 demo | 固定 DDP |
| 非法参数 | 退出码 2 |
| 实时排查 | timeHorizon、MRT/MPC 频率、CppAD 是否反复编译、nThreads |

### 图 3-6 · bolza 与 OCS2 的差异

![bolza 与 OCS2 的差异](images/diag_amp_3_6.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：许可：包元数据与封装 Apache-2.0；bolza 算法源码 BSD-3-Clause（OCS2），HPIPM / BLASFEO 为 BSD-2-Clause。

**图中要点**：

- 构建：OCS2 用 catkin，bolza 用纯 CMake；库本身无中间件，示例由 automanip/examples 自行接线。
- 通信 / 显示：OCS2 用 ROS / RViz，bolza 不依赖 autonomy / ROS / autolink。
- SQP·IPM 二次子问题：同为 HPIPM（BLASFEO 用 FetchContent，HPIPM 在 thirdparty/hpipm）。
- 双层 / FW：OCS2 用 ocs2_frank_wolfe + ocs2_ocs2，bolza 用 frank_wolfe + bilevel（需 GLPK）。
- Python：OCS2 有 ocs2_python_interface / mpcnet py，bolza 已移除 pybind 与训练脚本。

### 图 3-7 · 七条优化路径：六条在用，一条无人调用；左表是路径与求解器的对应，右上是分散状态的成因

![七条优化路径：六条在用，一条无人调用；左表是路径与求解器的对应，右上是分散状态的成因](images/fig_solver_landscape.png)

*图源：docs/source/05_Framework/images/fig_solver_landscape.png*

这一页解释 bolza 为什么必须自成一套：仓库里同时存在七套优化路径，它们是七份各自独立的实现，因为每个后端都从不同上游移植而来。bolza 属于其中一体，与 OCS2 的关系是「同源不同构」——算法同源（DDP、SQP、IPM 的二次子问题同样走 HPIPM/BLASFEO），但构建改为纯 CMake、通信与显示去掉 ROS/RViz、Python 绑定移除。看图时先确定「要改的这段属于哪条路径」，再找对应的库与头文件；把 bolza 的求解器和 automanip 的规划器混为一谈，是改错库的常见起点。

---

## 第 4 章 示例与可视化

*六个 OCP 示例通过 autolink 把 URDF、关节、轨迹与目标发给 autoviz*

示例通过 Autolink 把 URDF、关节、轨迹与目标发给 autoviz，在 3D 视图中闭环演示 MPC。

### 图 4-1 · 六个示例

![六个示例](images/diag_amp_4_1.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：legged_robot 在找到 pinocchio 时编译，mobile_manipulator 还需要 hpp-fcl；perceptive_anymal 依赖 RaiSim 与地形，不在当前示例里。

**图中要点**：

| 示例 | 模型 | 改目标方式 |
|---|---|---|
| cartpole_demo | 小车倒立摆，导轨 slideBar，关节 slider_to_cart、cart_to_pole | PoseStamped.x 是小车位置 |
| double_integrator_demo | 导轨上的灰球 cart 与红球 target | PoseStamped.x 是位置 |
| quadrotor_demo | 四旋翼，单连杆 base，悬停高度 1 m | autoviz 的 Nav Goal；xy 与偏航跟随，高度 0.5–3.0 m 随机 |
| ballbot_demo | 球上平衡，蓝球 ball + 机体 base | Nav Goal，或 PoseStamped 的 xy 与偏航 |
| legged_robot_demo | ANYmal C，根连杆 base，十二条腿关节 | PoseStamped 的 xy 与偏航改躯干目标，高度不变 |
| mobile_manipulator_demo | Franka / PR2 / Ridgeback+UR5 / Kinova / Mabi | Interact 拖动标记后右键 Send target pose 才发给 MPC |

### 图 4-2 · 深入：五个 demo 的命令行契约与求解器白名单

![深入：五个 demo 的命令行契约与求解器白名单](images/diag_amp_4_2.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

参数 1 是 MRT 步数（400 步 ≈ 6.7 s @ 60 Hz，0 = 持续运行），参数 2 是求解器名（仅 ballbot 与 legged 可传）

**图解读**：每个 demo 的可执行文件 = 机器人 OCP 模型 + 求解器 + Autolink 可视化（demo_loop）。命令行契约统一：第一个参数是 MRT 步数，0 表示持续运行；第二个参数可选求解器名。白名单是硬编码的：ballbot_demo 接受 ddp 或 slp，legged_robot_demo 接受 ddp、sqp 或 ipm，其余三个固定走 GaussNewtonDDPMPC；传了白名单之外的名字不会静默回退，而是以退出码 2 失败。这体现了 bolza 的选型建议：默认 DDP，约束变硬（如四足的模式相关约束）才上 SQP 或 IPM，低维或需要对照时才用 SLP。运行前先确认已编译对应 target，并导出 PATH 与 LD_LIBRARY_PATH 指向 build/autonomy 的 bin 与 lib。

**图中要点**：

| demo | (n_x, n_u) | 约束 / 特点 | 合法求解器 |
|---|---|---|---|
| double_integrator_demo | (2, 1) | 线性双积分器，跟踪位置 p*，速度趋零；无路径约束 | DDP |
| cartpole_demo | (4, 1) | 小车倒立摆，输入约束 /F/ ≤ F_max = 6；小车沿导轨 slideBar | DDP |
| ballbot_demo | (10, 3) | 球上平衡，无路径约束；唯一可传 slp 的示例 | ddp / slp |
| quadrotor_demo | (12, 4) | 四旋翼，悬停 1 m；Nav Goal 改 xy 与偏航，高度 0.5–3.0 m 随机 | DDP |
| legged_robot_demo | (24, 24) | ANYmal C，约束与步态模式相关；唯一可传 sqp / ipm 的示例 | ddp / sqp / ipm |

### 编译示例

```bash
cmake --build build/autonomy -j"$(nproc)" --target \
  cartpole_demo double_integrator_demo quadrotor_demo ballbot_demo \
  legged_robot_demo mobile_manipulator_demo

export PATH=$PWD/build/autonomy/bin:$PATH
export LD_LIBRARY_PATH=$PWD/build/autonomy/lib:$LD_LIBRARY_PATH
```

**要点**

- libbolza 在 CppAD、OpenMP、Pinocchio、GLPK 等依赖齐备时编入
- 示例依赖 bolza 目标；legged_robot_demo 还要 pinocchio，mobile_manipulator_demo 还要 hpp-fcl / coal
- 库本身不依赖 Boost（INFO / 日志 / 积分均为自研或 C++17）
- CppAD 路径不对时加 -DAUTOMANIP_CPPAD_INCLUDE=<含 cppad/cg.hpp 的目录>

除移动机械臂外，任务文件和 URDF 在编译时写进二进制，运行时不用再传配置路径。

### 运行示例

```bash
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
```

**要点**

- 第一个参数是 MRT 步数；0 或省略表示一直跑
- MRT 频率 400 Hz，400 步约 1 秒仿真
- mobile_manipulator_demo 机型名与步数先后不限，省略机型时为 Franka
- 机型别名：panda、ridgeback_ur5、j2n6、j2n6s300、j2n7s300、mabi_mobile

Cartpole、Quadrotor、Ballbot、四足和机械臂第一次求解会把动力学库生成到 /tmp/automanip/<name>；机械臂按机型分到 /tmp/automanip/mobile_manipulator/<robot>。

### 用 launch 启动（一直跑，DDP）

```bash
autolink launch start src/autonomy/automanip/examples/launch/cartpole.launch
autolink launch start src/autonomy/automanip/examples/launch/double_integrator.launch
autolink launch start src/autonomy/automanip/examples/launch/quadrotor.launch
autolink launch start src/autonomy/automanip/examples/launch/ballbot.launch
autolink launch start src/autonomy/automanip/examples/launch/legged_robot.launch
autolink launch start src/autonomy/automanip/examples/launch/mobile_manipulator.launch

# 规划栈进程
export AUTOMANIP_PATH=$PWD/src/autonomy/automanip
export LD_LIBRARY_PATH=$PWD/build/autonomy/lib:$LD_LIBRARY_PATH
export PATH=$PWD/build/autonomy/bin:$PATH
automanip -n
automanip
```

**要点**

- 安装后的 launch 在 share/automanip/launch/
- launch 不带步数，进程一直跑，求解器用 DDP
- 线程优先级设不成功时会打出 warning，求解仍继续
- 规划配置：share/automanip/conf/manipulation.pb.txt（或 --conf）

automanip.launch 的前提：AUTOMANIP_PATH、AUTOLINK_LAUNCH_PATH、AUTOLINK_DAG_PATH、AUTOLINK_LIB_PATH、LD_LIBRARY_PATH、PATH。

### 图 4-3 · 在 autoviz 里看

![在 autoviz 里看](images/diag_amp_4_3.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：先开 autoviz 或先开示例都可以，描述会周期性重发。机体几何只走 RobotModel；MarkerArray 画目标/足端等叠加物。

**图中要点**：

| 属性 | 值 |
|---|---|
| Description Source | Topic |
| Description Topic | /robot_description |
| 固定坐标系 | map（默认） |
| 显示项 | RobotModel（机体几何）+ MarkerArray（目标/足端等叠加物）+ Path（预测轨迹） |

### 图 4-4 · 话题表（一）：模型与状态

![话题表（一）：模型与状态](images/diag_amp_4_4.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：移动机械臂只发 map→基座、仍可动的连杆和末端，另有 map→command；相机、外壳和 removeJoints 锁住的关节不发坐标轴。

**图中要点**：

| 通道 | 消息 | 作用 |
|---|---|---|
| /robot_description | std_msgs/String | URDF，RobotModel 的 Description Topic |
| /joint_states | sensor_msgs/JointState | 与 URDF 关节同名 |
| /tf | tf2_msgs/TFMessage | map 到根连杆及活动 link；Ballbot 另有 world / command |
| /<name>/path | nav_msgs/Path | MPC 预测轨迹；移动机械臂是基座轨迹 |
| /<name>/markers | visualization_msgs/MarkerArray | 目标；移动机械臂还有基座与末端折线 |

### 图 4-5 · 话题表（二）：目标与交互

![话题表（二）：目标与交互](images/diag_amp_4_5.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：移动机械臂的末端参考从当前位姿按约 0.8 m/s、2.0 rad/s 走到目标，不会在一个规划窗口里甩到位；开环初始目标是 (1, 0, 1)，在发出标记前不会执行。

**图中要点**：

| 通道 | 消息 | 作用 |
|---|---|---|
| /simple_marker/update | InteractiveMarkerUpdate | 移动机械臂发布，标记名 Goal；拖动后的位姿写回 |
| /simple_marker/feedback | InteractiveMarkerFeedback | 移动机械臂订阅；菜单项 id 1 Send target pose 才执行 |
| /<name>/target_pose | geometry_msgs/PoseStamped | 订阅；新消息改目标，未写到的分量保持上次值 |
| /goal_pose | geometry_msgs/PoseStamped | 订阅；autoviz 工具栏 Nav Goal 的默认话题 |
| /cmd_vel | geometry_msgs/TwistStamped | Ballbot 发布，航向坐标系 dummy_base1 下的平面速度与偏航角速度 |

### 图 4-6 · 模型与资源解析

![模型与资源解析](images/diag_amp_4_6.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：移动机械臂按机型直接取 assets 里的那份 URDF，再做同样的网格改写。

**图中要点**：

- URDF 与网格在 bolza/examples/assets：cartpole、double_integrator、quadrotor、ballbot、anymal_c、mobile_manipulator（franka、pr2、ridgeback_ur5、kinova、mabi_mobile）。
- LoadExampleRobotDescription 解析 URDF：优先编译期路径，失败回退 AUTOMANIP_ROBOTIC_ASSETS / BOLZA_ROBOTIC_ASSETS。
- 把 file://$(find …) 规范成 package://，并在 sibling meshes/ 存在时把 package://ocs2_robotic_assets/... 改写为绝对路径。
- 未改写的 package URI 仍可由 Autoviz 的 MeshResourceResolver 解析；Mabi-Mobile 的 URDF 只有长方体，没有网格文件。

---

## 第 5 章 规划与执行约定

*软件联调的默认值，真机前必须逐条验证*

这些默认值用于软件联调。真机使用前须验证驱动侧看门狗、取消响应和独立急停。

### 图 5-1 · 规划约定

![规划约定](images/diag_amp_5_1.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：规划成功不会更新场景中的实测关节状态——这是串联多段规划时最容易忽略的一条。

**图中要点**：

- 规划成功不会更新场景中的实测关节状态；串联多段离线规划时，调用方应显式提供下一段的 start_state。
- 启用 use_joint_trajectory_controller 时，省略起点的规划要求最近 250 ms 内收到完整的规划组关节位置；缺失、重复或非有限的位置会导致请求失败。
- 离线模式可提供显式起点或设置场景状态。
- 指定的规划器或碰撞检测器无法创建、初始化时返回失败。
- 配置中的 simple 控制器仍只记录日志，不能用于真机到位判定。

### 图 5-2 · 执行约定

![执行约定](images/diag_amp_5_2.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：话题控制器要求驱动持续发布 joint_states_topic，否则不会报告成功。

**图中要点**：

- 执行前检查整条轨迹的关节名、点维度、数值和相对时间。
- 首点时间为零时，实测起点必须落在 goal_joint_tolerance 内，默认 0.01 rad 或 m。
- 启用逐点检查时，单点指令的时间为剩余段时长。
- 话题控制器要求驱动持续发布 joint_states_topic；最后一条指令发出且达到计划终点时间后，必须再收到满足目标容差的反馈才会报告成功。
- 超过 execution_timeout_seconds 返回超时；反馈时效按进程单调时钟接收时间计算，无法识别上游重复发送的旧样本。

### 图 5-3 · 取消协议与 Servo

![取消协议与 Servo](images/diag_amp_5_3.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：真机使用前须验证驱动侧看门狗、取消响应和独立急停。

**图中要点**：

- 取消或执行中断时，话题控制器向 <trajectory_topic>/cancel 发送 automsgs.msgs.std_msgs.Bool（data=true），默认 /arm_controller/joint_trajectory/cancel。
- 驱动需订阅该话题、停止当前运动并清除待执行指令；此协议尚无停止确认，不能据此判定物理停机。
- Servo 使用空间旋转误差和 SVD 阻尼最小二乘；奇异阈值作用于最小奇异值，旧的可操作度阈值需要重新标定。
- 命令间隔达到 100 ms、反馈超过 250 ms 或轨迹正在执行时，Servo 停止发布运动指令。
- 活动流中断时会向 /servo_server/delta_joint_cmds/cancel 请求停止；恢复后需发送新命令。

### 回归验证

```bash
ctest --test-dir <build-dir> --output-on-failure \
  -R 'automanip[.](trajectory_execution_manager|damped_least_squares|servo_watchdog|servo)_test'
```

**要点**

- 启用 AUTOMANIP_BUILD_TEST、BUILD_TESTING 和规划依赖后运行
- 覆盖执行反馈、SVD 求解、Servo 指令断流和基本运动行为
- 与 MoveIt 2 的规划质量差异尚需在相同模型、场景、限制和时限下测量
- 当前没有可复现的整体对齐百分比

回归测试是软件层面的验证，不替代真机验收。

---

## 第 6 章 参数与排障

*把现象映射到原因与处理动作*

先编译示例，再起 autoviz，最后跑对应 demo；三步齐了还看不到模型，先查 URDF 路径而不是查渲染。

### 图 6-1 · 规划栈参数

![规划栈参数](images/diag_amp_6_1.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：goal_orientation_tolerance 与规划器不匹配时，末端姿态总是差一点。

**图中要点**：

| 参数 | 默认 | 作用 | 调错的后果 |
|---|---|---|---|
| planner_id | pilz_ptp | 选规划器 | 写了未注册的名字时规划直接失败 |
| planning_time_milliseconds | 2000 | 单次规划时间上限 | 过短时复杂场景频繁超时 |
| goal_joint_tolerance | 0.01 rad | 关节目标容差 | 过松时到位姿态偏 |
| goal_position_tolerance | 0.001 m | 末端位置容差 | 过松时抓取点偏移 |
| max_velocity / max_acceleration | 1.0 / 2.0 | 关节速度与加速度上限 | 超过驱动器能力时轨迹不可执行 |
| collision_detector | aabb | 碰撞检测后端 | 换后端未编译时启动报错 |
| execution_timeout_seconds | 30 | 执行超时 | 过短时长轨迹被判失败 |

### 图 6-2 · 失败模式

![失败模式](images/diag_amp_6_2.png)

*自制图：依据 docs/source/09_Control 与 automanip 源码整理*

**图解读**：三步齐了还看不到模型，先查 URDF 路径而不是查渲染。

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

## 总结与下一步

- automanip 分两半：automanip 负责几何路径 + 时间律 + 执行，bolza 负责带动力学的滚动优化
- 规划流水线：动作请求 → 场景模型 → 四类规划器 → 六个适配器 → 时间参数化 → 执行 → 状态回写
- bolza 求解器：DDP 默认，约束变硬试 SQP/IPM，低维可试 SLP；示例覆盖倒立摆、球上平衡、四旋翼、四足、移动机械臂
- 示例通过 autolink 发布 /robot_description、/joint_states、/tf、/<name>/path、/<name>/markers 给 autoviz
- 规划与执行约定是软件联调默认值，真机前须验证驱动看门狗、取消响应与独立急停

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

*本教程由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件。*

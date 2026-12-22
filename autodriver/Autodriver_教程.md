# Autodriver 教程

> 统一硬件 HAL · 传感与底盘 · YAML 配置 · 数据流 · 安全门控

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/src/autodriver |
| 参考文档 | docs/source/04_Running/10_chassis_hal.md、autodriver/README.md、autodriver/docs/source/guide/{architecture,backends,dataflow,lifecycle,configuration,quickstart,chassis,usage,testing}.md |
| 前置知识 | C++17、CMake、Autolink Component / DAG 基础 |
| 建议学时 | 2 小时 |

## 导读

你关心的是四件事：没有硬件能不能先联调、接了真底盘要改哪几行配置、加一个传感器动哪里、指令为什么被拒。教程按这四件事展开：先看三个域的分工与分层表，再走一遍传感热路径与安全门控的五道裁决，然后看三种 backend 与启动顺序，最后是构建与失败模式总表。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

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
- `命令`：等宽字，可直接复制执行。

> 一句话：每章从「本章问题」出发，到「章末复盘」收口；先图后字，先结论后证据。

## 目录

1. [第 1 章 统一硬件 HAL 的边界是什么？](#第-1-章-统一硬件-hal-的边界是什么)
   - 三个域、双域边界、非目标、产物与组件
2. [第 2 章 九层链路怎样把配置变成发布？](#第-2-章-九层链路怎样把配置变成发布)
   - 分层表、传感与本体路径、Registry、Component/DAG、启动顺序
3. [第 3 章 autodriver_hardware.yaml 的字段如何合并？](#第-3-章-autodriver_hardwareyaml-的字段如何合并)
   - 路径解析、顶层结构、进程级字段、params_file、chassis/joy
4. [第 4 章 传感器样本怎样从采集走到两条发布车道？](#第-4-章-传感器样本怎样从采集走到两条发布车道)
   - 热路径、对齐旁路、样本类型、双通道发布、分模态路径、运动补偿
5. [第 5 章 为什么安全门控必须在厂商驱动之前？](#第-5-章-为什么安全门控必须在厂商驱动之前)
   - 六概念、八通道、运动学、五道安全门控、三种 backend、接厂商四步
6. [第 6 章 构建开关、SDK 脚本与 launch / DAG 怎么配合？](#第-6-章-构建开关sdk-脚本与-launch--dag-怎么配合)
   - 环境变量、CMake 开关、SDK 脚本、Bazel、launch / DAG
7. [第 7 章 enable 语义与热插拔怎样决定启停？](#第-7-章-enable-语义与热插拔怎样决定启停)
   - enable 语义、Attach/Detach、udev 热插拔、测试、失败模式

### 导读 · 图 0-1 六个问题，一张图：Autodriver 是什么、为什么、怎么用

![从使用者视角出发：每个问题一句话答案，右侧标出对应章节](images/diag_adr_sixq.png)

**读图结论**：从使用者视角出发：每个问题一句话答案，右侧标出对应章节

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

导读图。左列：是什么——统一硬件 HAL：传感域 + 本体域 + 手柄域，厂商 SDK 抽象成 Autolink 通道；解决什么问题——换硬件上层逻辑不变；核心库不依赖厂商 SDK；安全门控在驱动之前；有什么好处——三种 backend、八个底盘通道、五道门控、双通道发布。右列：给谁用——接新传感器、接真底盘、调安全门控、无硬件联调、值班排障；怎么用——配置 backend: stub 先联调 → launch → channel list → 调门控；和谁配合——autolink 通道与 Component、automsgs 消息、autonomy 控制、autoviz 看。右侧标出展开章节；先看总图，再按章深入。

### 导读 · 图 0-2 是什么：统一硬件 HAL，把厂商 SDK 抽象成 Autolink 通道

![一条热路径：配置 → 插件加载 → 编排 → Component → 模态 → Registry → 驱动 → 传输 → 发布](images/diag_adr_what.png)

**读图结论**：一条热路径：配置 → 插件加载 → 编排 → Component → 模态 → Registry → 驱动 → 传输 → 发布

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

链路：配置 YAML（路径解析 顶层三条硬规则） → 编排（SensorManager 按 enable Attach） → Registry（backend 名 → Creator dlopen 插件） → Driver（采集线程解析 构造样本） → SampleSink（双通道有界队列 独立发布线程）。五条特征：三个域——传感域 / 本体域 / 手柄域，边界清晰；三种 backend——stub / jetauto / l1w，配置切换；八个底盘通道——方向、类型、默认名、说明一目了然；五道安全门控——时间戳校验、解锁检查、运动学可行性、速度限幅、看门狗，两类判决：拒绝与裁剪；双通道发布——kLowLatencyLane / kHighBandwidthLane 两条车道。关键数字：3 个域——传感域 · 本体域 · 手柄域；8 个底盘通道——方向、类型、默认名、说明；5 道门控——挡在厂商 SDK 之前，拒绝或裁剪。边界：不做 ROS 节点包装；底盘不链 autonomy/vehicle；核心库零重型 SDK 依赖。

### 导读 · 图 0-3 解决什么问题：硬件接入的六个现场，每个坑对应一条机制

![左边每一个坑，都对应 autodriver 的一条机制和一个确定的结果](images/diag_adr_pain.png)

**读图结论**：左边每一个坑，都对应 autodriver 的一条机制和一个确定的结果

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

六组对应：换底盘要改上层代码 —— 底盘 HAL + 三种 backend，得到「上层只认通道与消息」；厂商 SDK 重，编译不过 —— 核心库零重型 SDK 依赖，dlopen 插件，得到「缺 SDK 也能编译」；传感器各自为政 —— 传感域 + Registry + 统一 SampleSink，得到「加传感器只改 Driver 层」；指令超限 / 断流还在动 —— 安全门控五道裁决在驱动之前，得到「超限裁剪或零速」；没有硬件没法联调 —— stub backend 差分积分，得到「无硬件也能出位姿」；进程崩了全挂 —— Component 按故障域拆进程，得到「故障隔离」。共同机制：换硬件只改配置与 Driver 层，上层逻辑不变；安全门控在驱动之前。

### 导读 · 图 0-4 有什么好处：三个域、三种 backend、五道门控

![收益落在使用者手里：换得动、编得过、刹得住、拆得开](images/diag_adr_benefit.png)

**读图结论**：收益落在使用者手里：换得动、编得过、刹得住、拆得开

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

六条收益：三个域——传感域 / 本体域 / 手柄域，边界清晰；三种 backend——stub / jetauto / l1w，配置切换；八个底盘通道——方向、类型、默认名、说明一目了然；五道安全门控——时间戳校验、解锁检查、运动学可行性、速度限幅、看门狗，两类判决：拒绝与裁剪；双通道发布——kLowLatencyLane / kHighBandwidthLane 两条车道；可扩展——Registry 宏注册，支持别名与覆盖。代价：厂商 SDK 缺失时对应 Create 返回 nullptr；RangeModule 仅 Attach 占位。

### 导读 · 图 0-5 给谁用：六类角色，各看各的一张图

![同一套硬件 HAL，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章](images/diag_adr_who.png)

**读图结论**：同一套硬件 HAL，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

六类角色与第一站：无硬件联调（backend: stub，差分积分出位姿，第 5 章）；接真底盘（jetauto / l1w + 对应 launch，第 5 章）；加一个传感器（配置启用条目 + 对应 Driver，第 2、4 章）；调安全门控（线 / 角速度上限、watchdog_ms，第 5 章）；构建与 SDK（环境变量、CMake 开关、SDK 脚本，第 6 章）；启动报未知 backend（查配置里的 backend 名与插件，第 2、7 章）。判断自己属于哪类：看你现在手头是「无硬件联调」「接真底盘」「加传感器」还是「调门控」。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过](images/diag_adr_how.png)

**读图结论**：从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

四条路径（入口 → 通过判据）：1 无硬件先联调——backend: stub 差分积分，入口 config: backend: stub / launch stub，通过判据「差分积分出位姿」；2 接真底盘——jetauto / l1w + launch，入口 backend: jetauto / 对应 launch，通过判据「状态回写到 /odom」；3 加一个传感器——配置启用条目 + Driver，入口 YAML enable 条目 / Registry 注册 Driver，通过判据「channel list 有新通道」；4 调安全门控——五道裁决：时间戳校验、解锁检查、运动学可行性、速度限幅、看门狗，入口 max_linear / max_angular / watchdog_ms，通过判据「超限被裁剪或零速」。所有路径的前提：先确认配置里的 backend 名与插件存在，再启动。

### 导读 · 图 0-7 和谁配合：Autodriver 是硬件与通道之间的那一层

![对上游只做两件事：把传感写成通道、把控制指令落到硬件；安全门控在驱动之前](images/diag_adr_integ.png)

**读图结论**：对上游只做两件事：把传感写成通道、把控制指令落到硬件；安全门控在驱动之前

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

配合关系：autolink 给它「通道、Component 运行时、launch」，收它「通道写出（Publisher）」；automsgs 给它「消息类型（sensor_msgs / vehicle_msgs）」，收它「按类型发布」；autonomy 给它「控制指令（/cmd_vel）」，收它「传感与底盘状态」；autoviz 给它「通道数据可视化」，收它「——（只读）」；autosim 给它「同一份通道契约对照」，收它「仿真替身」。要点：消息类型由 automsgs 定义，通道由 autolink 承载，autosim 用同一份通道契约做仿真替身。

### 导读 · 图 0-8 使用者导航：按你要做的事找章节

![四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过](images/diag_adr_nav.png)

**读图结论**：四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。没有硬件先联调 → 第 5 章 → 配置里 backend: stub → 差分积分出位姿；接真底盘 → 第 5 章 → jetauto / l1w + 对应 launch → 状态回写到 /odom；加一个传感器 → 第 2、4 章 → 配置启用条目 + 对应 Driver → channel list 有新通道；调安全门控 → 第 5 章 → 线 / 角速度上限、watchdog_ms → 超限被裁剪或零速；启动报未知 backend → 第 2、7 章 → 查配置里的 backend 名与插件 → 定位到配置项。第一次用按从上往下走（第 5 章 stub 联调）；已经在用，直接按任务跳章。

---

## 第 1 章 统一硬件 HAL 的边界是什么？

*传感、本体、手柄三个域；YAML 配置 → 采集 / 执行 → Autolink*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 统一硬件 HAL 的边界是什么？ |
| 学习目标 | 01. 说出三个域与双域边界<br>02. 复述模块与驱动的固定 / 可变分工<br>03. 指出 autodriver 的非目标 |
| 前置知识 | Linux、C++17；传感器与底盘基本概念、Autolink 通道 |
| 核心概念 | 三个域 · 双域边界 · Module 与 Driver · Registry · 非目标 |
| 机制 | Module 按模态固定，Driver 按厂商 Registry 插拔；配置经 YAML 进入，采集与执行结果都走 Autolink。 |
| 案例 | 图 1-1 给出三个域，图 1-2 画出双域边界，图 1-5 汇总核心概念。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

autodriver 的定位一句话：YAML 配置 → 采集/执行 → Autolink。Module 按模态固定，Driver 按厂商 Registry 插拔。

### 问题 · 图 1-1 一览：三个域

![传感、本体、手柄同属 autodriver 包，但各自有独立的编排与组件边界。](images/diag_adr_1_1.png)

**读图结论**：传感、本体、手柄同属 autodriver 包，但各自有独立的编排与组件边界。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 域 | 路径 | 做什么 |
|---|---|---|
| 传感 | autodriver/{camera,lidar,…}/ | SensorDriver → SensorComponent / 按模态 Component → Autolink |
| 本体 | chassis/ | /cmd_vel + mode/tool → ChassisComponent → RobotState / odom / event |
| 手柄 | autodriver/joy/ | DualSense → JoyComponent → /joy + /cmd_vel（左摇杆前后，右摇杆转向） |
| 启动 | launch/ · dag/ | 按整机启动 l1w.launch / jetauto.launch（多进程 DAG 故障隔离）或单进程 autodriver |

### 形式化 · 图 1-2 双域边界

![板载 IMU 可写在折叠配置 camera.imu（随相机 backend），或独立 imu + backend: realsense（ImuBackendRegistry）。](images/diag_adr_1_2.png)

**读图结论**：板载 IMU 可写在折叠配置 camera.imu（随相机 backend），或独立 imu + backend: realsense（ImuBackendRegistry）。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 域 | 编排 | 驱动接口 | 数据方向 |
|---|---|---|---|
| 传感 | SensorManager + *Module | SensorDriver | 硬件 → SensorSample → Autolink Writer |
| 本体 | ChassisManager | ChassisDriver | /cmd_vel → SDK；状态 → /robot_state /odom |

### 形式化 · 图 1-3 非目标与边界

![这些边界保证换硬件时上层逻辑不变，也让核心库可以脱离厂商 SDK 独立构建。](images/diag_adr_1_3.png)

**读图结论**：这些边界保证换硬件时上层逻辑不变，也让核心库可以脱离厂商 SDK 独立构建。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- 不做 ROS 节点包装：发布面是 Autolink + automsgs。
- 底盘不链 autonomy/vehicle：运动学与任务层留在 autonomy。
- RangeModule 仅 Attach 占位：无 Registry、无真实采集。
- 核心库零重型 SDK 依赖：libautodriver.so 通过 dlopen 按需加载厂商插件 .so。
- 厂商 SDK 缺失不阻碍编译：未找到时对应 Create 返回 nullptr。

### 例子 · 图 1-4 产物与组件

![所有运行时节点均基于无 Reader 的 autolink::Component<>（零无用定时轮询）。](images/diag_adr_1_4.png)

**读图结论**：所有运行时节点均基于无 Reader 的 autolink::Component<>（零无用定时轮询）。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 产物 / 组件 | 库 | 职责 |
|---|---|---|
| libautodriver.so | 核心库 | 传感 HAL + stub 底盘 + Module + 插件加载器 |
| libautodriver_{orbbec,realsense,rplidar,livox,hesai}.so | 传感插件 | 按需 dlopen 的厂商驱动 |
| libautodriver_jetauto.so | 底盘插件 | JetAutoComponent（幻尔 RRC 串口） |
| libautodriver_l1w.so | 底盘插件 | L1wComponent（钢镚 ZSL-1W 轮腿） |
| bin/autodriver | 进程 | 单进程 CLI，读 config/autodriver_hardware.yaml |
| bin/autodriver_demo | 示例 | 代码构造 Config 的演示 |

### 边界 · 图 1-5 核心概念

![记住这六个名字，autodriver 的代码结构基本就清楚了。](images/diag_adr_1_5.png)

**读图结论**：记住这六个名字，autodriver 的代码结构基本就清楚了。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- **Module**：按 SensorType 固定，调对应 Registry，通常不改。
- **Driver**：实现 SensorDriver / ChassisDriver，加厂商只改这一层。
- **Registry**：backend 名 → Creator，宏注册，支持别名与覆盖。
- **Component**：autolink::Component<> 运行时，按故障域拆进程。
- **SampleSink**：默认 bridge::Publisher，双通道有界队列发布。
- **SafetyGate**：五道裁决（时间戳校验、解锁检查、运动学可行性、速度限幅、看门狗），位于厂商 SDK 之前。

---

### 小结 · 第 1 章复盘：认识 Autodriver

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 换厂商不改上层 | Module / Driver 分离 + Registry | 图 1-2 / 2-5 核对 |
| 边界清晰 | 三个域 + 非目标清单 | 图 1-3 核对 |

**常见误解**

- × 把 autodriver 当成底盘控制算法
- × 把厂商 SDK 调用写进上层业务

**验证判据**

- ✓ 说出三个域各自负责什么
- ✓ 对照图 1-3 说出非目标与边界
- ✓ 在图 1-4 找到产物与组件

**本章总结**

autodriver 是硬件 HAL：把厂商 SDK 封进可插拔 Driver，对上只暴露 Autolink 通道。

**遗留问题与待确认**

- 真实厂商 SDK 的覆盖率未在本册逐项列出，待确认

**下一章**：[第 2 章 九层链路怎样把配置变成发布？](#第-2-章-九层链路怎样把配置变成发布)

---

## 第 2 章 九层链路怎样把配置变成发布？

*配置 → 插件加载 → 编排 → Component → 模态 → Registry → 驱动 → 传输 → 发布*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 九层链路怎样把配置变成发布？ |
| 学习目标 | 01. 画出九层链路与三个域数据流<br>02. 说清 Component 与 DAG 的进程隔离<br>03. 复述启动顺序与逆序停止 |
| 前置知识 | 第 1 章定位；插件、进程与 DAG 基础 |
| 核心概念 | 九层链路 · 传感与本体路径 · Registry · Component / DAG · 启动与停止顺序 |
| 机制 | 越靠上越稳定、越靠下越易变；加厂商只动驱动层与 Registry；启动按依赖顺序，停止严格逆序。 |
| 案例 | 动图 2-8 展示 CLI 启动六步，动图 2-10 展示停止逆序，图 2-5 给出 Registry 机制。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

分层原则：越靠上越稳定、越靠下越易变；加厂商只动驱动层与 Registry 注册。

### 问题 · 图 2-1 分层表

![新增字段改配置层，新增厂商改驱动层，编排层一般不动。](images/diag_adr_2_1.png)

**读图结论**：新增字段改配置层，新增厂商改驱动层，编排层一般不动。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 层 | 代码 | 职责 |
|---|---|---|
| 配置 | config_loader*.cpp | YAML → Config；params_file；camera 折叠；无全局状态 |
| 插件加载 | backend_plugin_loader | 按 YAML backend 按需 dlopen 厂商插件 .so |
| 编排 | SensorManager / SensorHub / udev | 并行 Attach、无阻塞锁热插拔、设备节点注入、对齐旁路 |
| Component | bridge/*_component.*、joy、chassis | 基于 autolink::Component<> 的 mainboard 运行时 |
| 模态 | modules.cpp 中 *Module | 按 SensorType 调对应 Registry（通常不改） |
| 工厂 | BackendRegistry + Policy | backend 名 → Creator，加宏注册即可 |
| 驱动 | <vendor>/、chassis/<vendor>/ | 实现 SensorDriver / ChassisDriver（加厂商在此） |
| 传输 | Stream / Serial / CanSocket / SDK | 字节 / 帧 / 自动重连（重连后回调 AfterConnect） |
| 发布 | SampleSink / bridge::Publisher | 双通道 + 有界队列 + 丢帧统计（上报 /diagnostics） |

### 问题 · 图 2-2 Autodriver 架构：传感域、本体域、手柄域

![三个域各自独立启动；传感域走双车道发布，本体域所有指令先过安全门控，手柄域先于传感启动](images/diag_autodriver_arch.png)

**读图结论**：三个域各自独立启动；传感域走双车道发布，本体域所有指令先过安全门控，手柄域先于传感启动

*自制图：依据 autodriver/docs/source/guide/architecture.md 与源码整理*

Autodriver 按三个域组织。传感域负责采集到发布：SensorManager 按 enable 条目并发 AttachSensor；SensorModule 按模态选择 Registry 并构造 unique_ptr<SensorSample>，提供 Attach / Sample / Detach / Diagnostic 四个钩子；BackendRegistry 把 backend 名映射到 Creator，必要时 dlopen 厂商插件；SensorDriver 在采集线程解析字节或帧（串口 / CAN / SDK，重连后回调 AfterConnect）；bridge::Publisher 做双车道发布——kLowLatencyLane 走 IMU、GPS、雷达、Odom 等小消息，kHighBandwidthLane 走相机图像与 3D 点云，双车道各有有界队列，丢帧统计上报 /diagnostics。本体域负责指令到状态：/cmd_vel、/chassis/mode、/chassis/tool 进来先过 SafetyGate（时间戳校验、解锁检查、运动学可行性、速度限幅、看门狗五道裁决），再交给 ChassisDriver（stub 差分积分 / jetauto 麦轮或差速 / l1w 轮腿，均自注册），状态回写 /robot_state、/odom、/robot_event、/chassis/mode_state、/chassis/capability。手柄域负责遥控：DualSense 经 JoyComponent 发布 /joy，JoyTeleop 生成 /cmd_vel 并先于传感启动，保证雷达 SDK 阻塞时仍能遥控。顶层配置由 autodriver_hardware.yaml 与 params_file 经 loaders 合并成 Config，各组件只读、不互相写。安全门控默认线速度 1.0 m/s（示例 0.6）、角速度 1.5 rad/s（示例 1.2）、watchdog_ms 200、command_max_age_ms 0（关闭）、require_arm false。

### 形式化 · 图 2-3 传感路径

![热路径 Driver → Module → DispatchSensorSample → SampleSink → Autolink，默认不经 SensorHub。](images/diag_adr_2_3.png)

**读图结论**：热路径 Driver → Module → DispatchSensorSample → SampleSink → Autolink，默认不经 SensorHub。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中步骤**：

1. **YAML** — config_loader 解析主配置与 params_file。
2. **SensorManager** — 按 enable 条目 AttachSensor，并发启动多传感器。
3. **SensorModule** — 按模态选择对应 Registry。
4. **BackendRegistry** — backend 名 → Creator，必要时 dlopen 厂商插件。
5. **SensorDriver** — 采集线程解析字节/帧，构造 unique_ptr<SensorSample>。
6. **SampleSink** — Publisher 入队，独立发布线程异步 Write。
7. **Autolink** — 按 channel 写出 sensor_msgs 消息。

### 形式化 · 图 2-4 本体路径（消息体 = vehicle_msgs）

![五道安全门控、cmd_vel 看门狗、周期发布都在 ChassisManager 内完成，不经过 SampleSink。](images/diag_adr_2_4.png)

**读图结论**：五道安全门控、cmd_vel 看门狗、周期发布都在 ChassisManager 内完成，不经过 SampleSink。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中步骤**：

1. **YAML** — 根级 chassis: 块，与传感列表分离。
2. **ChassisManager** — 订阅 /cmd_vel、/chassis/mode、/chassis/tool。
3. **SafetyGate** — 时间戳校验、解锁检查、运动学可行性、速度限幅、看门狗五道裁决，位于驱动之前。
4. **ChassisDriver** — ApplyVelocityCommand / ApplyLocomotionIntent / ApplyToolCommand。
5. **ReadChassisState** — 驱动读回硬件状态，只填硬件字段。
6. **状态发布** — Manager 补全模式名与里程计，写 /robot_state、/odom、/robot_event。

### 形式化 · 图 2-5 Registry 机制

![封装头：common/named_factory.hpp。Registry 让 YAML 只写一个名字就能换厂商。](images/diag_adr_2_5.png)

**读图结论**：封装头：common/named_factory.hpp。Registry 让 YAML 只写一个名字就能换厂商。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- 宏注册：REGISTER_*_BACKEND(tag, "name", CreateFn, "alias"...) 在 static init 写入 Registry。
- Creator 约定：Product*(const Id&, const DriverParams&)，返回 owning raw；stub 可返回 nullptr。
- CreateDriver：对外返回 SharedPtr（NamedProductFactory::CreateShared）。
- 默认值：YAML 省略 backend 时按模态填默认：imu/gps→serial、camera/point_cloud→realsense、lidar3d→velodyne、lidar2d→rplidar、radar→conti、mic→respeaker、chassis→stub。
- 别名与覆盖：RegisterBackendAlias 或宏可变参（如 udp→velodyne）；同名再注册先 Unregister 并打 WARN。
- GPS 双 Registry：GnssParserRegistry 管语句解析，GpsBackendRegistry 管传输后端，二者正交。

### 形式化 · 注册一个后端

~~~cpp
// chassis/<vendor>/mybot_driver.cpp
class MyBotDriver final : public ChassisDriver {
 public:
  MyBotDriver(const Id& id, const DriverParams& params);
  bool Start() override;
  void Stop() override;
  bool ApplyVelocityCommand(const ChassisCommand& cmd) override;
  bool ReadChassisState(RobotState* state) override;
};

REGISTER_CHASSIS_BACKEND(mybot, "mybot", CreateMyBotDriver, "mybot-v1");
~~~

**要点**

- Creator 返回 new MyBotDriver(...)，由 Registry 收成 SharedPtr
- 宏放在文件末尾，静态初始化期完成注册
- YAML 写 backend: mybot 即可选中
- 别名让旧配置平滑迁移

传感侧同理：REGISTER_CAMERA_BACKEND / REGISTER_LIDAR2D_BACKEND / REGISTER_LIDAR3D_BACKEND 等。

### 例子 · 图 2-6 Component 与 DAG 进程隔离

![按机型直接启动整机：autolink launch start l1w.launch 或 jetauto.launch。](images/diag_adr_2_6.png)

**读图结论**：按机型直接启动整机：autolink launch start l1w.launch 或 jetauto.launch。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| Component | DAG | 进程隔离要点 |
|---|---|---|
| ChassisComponent / JetAuto / L1w | chassis_*.dag | 最高优先级控制面；传感或相机 SDK 异常不影响 /cmd_vel 与看门狗 |
| JoyComponent | joy.dag | 独立遥操进程；雷达初始化阻塞时仍可立即发 /cmd_vel |
| LidarComponent | lidar.dag | 仅挂载 2D/3D 激光与 PoseFeeder |
| CameraComponent | camera.dag | 相机、点云及相机板载 IMU，同进程共享 DeviceHub |
| PeripheralsComponent | peripherals.dag | 独立串口/CAN IMU、GPS、Radar、Mic、Range |
| SensorComponent | sensors.dag | 单进程汇总全部已启用传感（小机型/调试） |

### 例子 · 图 2-7 单进程 CLI 启动顺序（main.cpp）

![CLI 一次性手柄配对 --pair-joy 在 Run() 之前分支，不经过上述启动序列。](images/diag_adr_2_7.png)

**读图结论**：CLI 一次性手柄配对 --pair-joy 在 Run() 之前分支，不经过上述启动序列。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中步骤**：

1. **LoadConfig** — 解析 YAML 与 params_file，生成 Config。
2. **Publisher::Initialize** — 创建 Autolink Node 与 Writer 基础设施。
3. **ChassisManager::Start** — chassis.enable=false 时为 no-op。
4. **JoyTeleop::Start** — 先于传感启动，避免雷达 SDK 阻塞时没有 /cmd_vel。
5. **SensorManager** — SetSampleSink → Initialize → Start（多传感并发 Attach）。
6. **PoseFeeder::Start** — compensator.pose_channel 为空时为 no-op。
7. **等待信号 → Stop** — 逆序停止：PoseFeeder → SensorManager → JoyTeleop → Chassis。

### 边界 · 动图 2-8 动图：单进程启动，从底到顶六步

![启动按依赖从底到顶：先建发布通道，再起执行器与遥控，最后才是传感器](images/gif_ad_boot.gif)

**读图结论**：启动按依赖从底到顶：先建发布通道，再起执行器与遥控，最后才是传感器

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 autodriver/docs/source/guide/lifecycle.md 与 main.cpp 整理*

动图按依赖从底到顶点亮单进程 CLI（main.cpp）的六步启动：① LoadConfig——解析 YAML 与 params_file 生成 Config，参数错在入口就暴露，YAML 解析失败直接退出、不进入任何线程；② Publisher::Initialize——先建 Autolink Node 与 Writer，后续组件才有处注册，通道名冲突或拓扑未就绪在这里报错；③ ChassisManager::Start——chassis.enable=false 时为 no-op，不阻塞传感启动，backend 名拼错或厂商库缺失时在这里报未知 backend；④ JoyTeleop::Start——先于传感启动，雷达 SDK 初始化可能阻塞数秒时仍能遥控，操作员随时可用 /cmd_vel 接管；⑤ SensorManager——SetSampleSink → Initialize → Start，多传感器并发 Attach，任一传感 Create 返回 nullptr 即该路缺失，全部 disable 报 no enabled sensors；⑥ PoseFeeder::Start——只在配置了 compensator.pose_channel 时才工作，为空即 no-op。六步起完等待 SIGINT / SIGTERM；停止按严格逆序（见动图 2-10）。--pair-joy 在 Run() 之前分支，不经过这条启动序列。

### 边界 · 图 2-9 深入：CLI 启动与停止的次序依据

![启动顺序由依赖决定；停止严格逆序，先断数据入口，再停控制出口](images/diag_adr_2_9.png)

**读图结论**：启动顺序由依赖决定；停止严格逆序，先断数据入口，再停控制出口

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：main.cpp 的启动序列有严格的依赖依据：LoadConfig 在最前，因为所有组件都从 Config 读参数；Publisher::Initialize 排在所有发布者之前，先建 Autolink Node 与 Writer 基础设施；ChassisManager::Start 在 chassis.enable=false 时是 no-op，所以不会阻塞后续步骤；JoyTeleop::Start 特意排在传感之前——雷达 SDK 初始化可能阻塞数秒，先把遥控链路拉起来，操作员随时能用 /cmd_vel 接管；SensorManager 内部按 SetSampleSink → Initialize → Start 执行，多传感器并发 Attach；PoseFeeder::Start 只在配置了 compensator.pose_channel 时才真正工作。停止时严格逆序：PoseFeeder → SensorManager → JoyTeleop → Chassis，先断开高位数据源，再停控制输出，最后停底盘，防止停机过程中仍有新样本或指令写入。

**图中要点**：

| 步 | 动作 | 为什么排在这里 | 失败 / 降级表现 |
|---|---|---|---|
| 1 | LoadConfig | 后面的每个组件都要读 Config；参数错在入口就暴露 | YAML 解析失败直接退出，不进入任何线程 |
| 2 | Publisher::Initialize | 先建 Node 与 Writer，后续组件才有地方注册发布 | 通道名冲突或拓扑未就绪时在此报错 |
| 3 | ChassisManager::Start | chassis.enable=false 时为 no-op，不阻塞传感启动 | backend 名拼错或厂商库缺失时启动报未知 backend |
| 4 | JoyTeleop::Start | 先于传感启动：雷达 SDK 阻塞初始化时仍能遥控产生 /cmd_vel | 手柄未配对只影响遥操，不影响底盘与传感 |
| 5 | SensorManager | SetSampleSink → Initialize → Start，多传感器并发 Attach | 任一传感 Create 返回 nullptr 即该路缺失；全 disable 报 no enabled sensors |
| 6 | PoseFeeder::Start | 补偿器需要位姿时才启用；pose_channel 为空即 no-op | 通道名写错时位姿不进补偿器，点云运动补偿失真 |

### 验证 · 动图 2-10 动图：停止严格逆序，最后才停执行器

![启动 ①→⑥ 从上到下；停止 停1→停4 反向收：先停高位数据源，最后才停底盘](images/gif_ad_stop.gif)

**读图结论**：启动 ①→⑥ 从上到下；停止 停1→停4 反向收：先停高位数据源，最后才停底盘

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

动图按四步演示停止的严格逆序：停 1 PoseFeeder——先断高位数据源，不再喂补偿位姿；停 2 SensorManager——Stop 后 DetachSensor，不再产生新样本；停 3 JoyTeleop——Stop 后不再产生 /cmd_vel，遥操输入退出；停 4 ChassisManager——最后停执行器，避免半停状态仍有新样本或新指令写入。与启动 ①→⑥ 相反：先断数据入口，再停控制出口，最后才停底盘。读法：先停 PoseFeeder 与 SensorManager，再停 JoyTeleop，最后停 ChassisManager。

### 验证 · 源码树（概要）

~~~text
autodriver/
├── autodriver/    # 传感 HAL + joy + bridge + 插件加载器
│   ├── config_loader{,_sensor,_chassis,_joy}.cpp
│   ├── backend_plugin_loader.{hpp,cpp}
│   ├── sensor_manager.*  modules.cpp
│   ├── bridge/      # Publisher · PoseFeeder · SensorComponent
│   ├── joy/         # DualSense · JoyComponent
│   └── camera/ lidar/ imu/ gps/ radar/ microphone/ …
├── chassis/         # stub · jetauto · l1w + ChassisManager
├── dag/             # sensors · lidar · camera · peripherals · joy · chassis_*
├── launch/          # l1w.launch · jetauto.launch · autodriver.launch
├── config/  docs/  test/  scripts/  thirdparty/
~~~

**要点**

- 核心库零重型 SDK 依赖
- 厂商插件按需 dlopen，缺 SDK 时 Create 返回 nullptr
- chassis/ 与 autonomy/vehicle 解耦，消息体用 vehicle_msgs
- docs/ 下 guide 与 sensor 手册随代码维护

源码树对应分层表：autodriver/ 是传感域，chassis/ 是本体域，dag/ 与 launch/ 是部署入口。

---

### 小结 · 第 2 章复盘：架构与分层

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 厂商可插拔 | Registry 注册 + 驱动层下沉 | 图 2-5 与代码页注册核对 |
| 启停不泄漏 | 启动顺序与严格逆序停止 | 动图 2-8 / 2-10 对照 |

**常见误解**

- × 启动时先起执行器后起传感
- × 停止时按启动顺序释放，留下悬挂线程

**验证判据**

- ✓ 画出九层链路
- ✓ 复述启动六步与停止逆序
- ✓ 按代码页注册一个后端

**本章总结**

分层决定改动半径，启停顺序决定资源安全；两者都固定后，厂商差异被收在 Registry 与驱动层。

**遗留问题与待确认**

- DAG 进程隔离的调度开销未在本册量化，待确认

**下一章**：[第 3 章 autodriver_hardware.yaml 的字段如何合并？](#第-3-章-autodriver_hardwareyaml-的字段如何合并)

---

## 第 3 章 autodriver_hardware.yaml 的字段如何合并？

*路径解析、顶层结构、进程级字段、params_file 合并顺序与 chassis/joy 配置*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | autodriver_hardware.yaml 的字段如何合并？ |
| 学习目标 | 01. 按路径解析找到主配置<br>02. 解释顶层三条硬规则与合并顺序<br>03. 写出 chassis 与 joy 的关键字段 |
| 前置知识 | 第 2 章架构；YAML 语法与路径解析基础 |
| 核心概念 | 路径解析 · 顶层结构 · params_file 合并 · chassis 字段 · joy 字段 |
| 机制 | 默认文件是 config/autodriver_hardware.yaml，加载实现是内嵌 fkYAML 的 config_loader；params_file 按顺序合并覆盖。 |
| 案例 | 图 3-1 给出路径解析与目录约定，图 3-2 给出顶层结构与三条硬规则，图 3-4 给出 params_file 合并顺序。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

默认文件：config/autodriver_hardware.yaml，加载实现 config_loader（内嵌 fkYAML）。

### 问题 · 图 3-1 路径解析与目录约定

![LoadConfig(configuration_directory, config_basename) 是 C++ 入口；autodriver -n 只加载配置后退出，可先验证路径。](images/diag_adr_3_1.png)

**读图结论**：LoadConfig(configuration_directory, config_basename) 是 C++ 入口；autodriver -n 只加载配置后退出，可先验证路径。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 项 | 规则 |
|---|---|
| 解析顺序 | 1) basename 以 / 开头 → 绝对路径；2) {WorkRoot}/config/{basename}；3) {AUTODRIVER_DISTRIBUTION_HOME}/share/autodriver/config/{basename} |
| 空文件名 | 默认 autodriver_hardware.yaml |
| WorkRoot | 优先环境变量 AUTODRIVER_PATH（须为含 config/ 的包根） |
| 目录约定 | config/autodriver_hardware.yaml 主列表；config/camera/<vendor>/*.yaml、config/lidar/<vendor>/*.yaml 放厂商 params_file |
| 命令行 | autodriver [config-dir] [config-file]；-c 指定配置根，--config-file 指定 basename |

### 问题 · 图 3-2 顶层结构与三条硬规则

![折叠子项（streams 等）：子节点可单独 enable；未写时继承父级已启用语义。](images/diag_adr_3_2.png)

**读图结论**：折叠子项（streams 等）：子节点可单独 enable；未写时继承父级已启用语义。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- 进程级键写在 YAML 根：node_name、plugin_dir、hotplug、alignment、compensator，由 SensorManager / Hub / PoseFeeder 消费。
- chassis: 写在 YAML 根（不在 sensors 内），由 ChassisManager 消费。
- 传感列表推荐根下 sensors:；也可把 imu: 等直接写在根上。
- 规则 1：仅 enable: true（或旧别名 attach_on_start: true）的传感条目进入 Config.sensors，并 autostart=true。
- 规则 2：enable: false 或省略 → 不进入 Config，之后无法 AttachSensor，udev 也不作用。
- 规则 3：本体只写在根级 chassis:，与传感列表分离。

### 形式化 · 图 3-3 进程级字段

![对齐语义见数据流章；运动补偿见 PoseFeeder 小节。](images/diag_adr_3_3.png)

**读图结论**：对齐语义见数据流章；运动补偿见 PoseFeeder 小节。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| YAML 键 | 默认 | 说明 |
|---|---|---|
| node_name | autodriver | Autolink 节点名 |
| plugin_dir | 空 | 外置 .so 目录；为空用 AUTODRIVER_PLUGIN_DIR / 编译宏 |
| hotplug.enable_udev | true | 是否启动 udev 热插拔线程 |
| alignment.enable | false | 样本 tap 进 SensorHub |
| alignment.publish_raw | true | enable 时是否仍把原始样本推 Sink |
| alignment.publish_aligned | false | enable 时是否把对齐快照内样本推 Sink |
| alignment_window_ms / publish_period_ms / buffer_capacity | 50 / 20 / 32 | 对齐窗口(ms)、发布周期(ms)、每路缓冲容量 |
| compensator.pose_channel | 空 | nav_msgs/Odometry 话题；为空则 PoseFeeder no-op |

### 例子 · 主配置示例（autodriver_hardware.yaml）

~~~yaml
node_name: autodriver
hotplug:
  enable_udev: false
alignment:
  enable: false
  publish_raw: true
  publish_aligned: false

sensors:
  - id: imu0
    type: imu
    enable: true
    backend: serial
    channel: /imu/data
    params_file: imu/wit.yaml

chassis:
  enable: false        # 实机走 DAG/launch，主配置保持 false
  backend: stub
  locomotion: differential
  max_linear_speed: 1.0
  max_angular_speed: 1.5
  watchdog_ms: 200
~~~

**要点**

- enable: true 才会进入 Config.sensors 并自动 Attach
- chassis 写在根级，与 sensors 列表分离
- 实机底盘推荐由 DAG/launch 启动，避免双实例抢控制权
- stub 后端无需硬件即可联调

示例为结构示意，字段名以 config_loader 为准；主列表只写 params_file，细项放厂商 YAML。

### 例子 · 图 3-4 params_file 合并顺序

![params_file 相对 config/ 目录；厂商 YAML 放在 config/<模态>/<vendor>/ 下便于复用。](images/diag_adr_3_4.png)

**读图结论**：params_file 相对 config/ 目录；厂商 YAML 放在 config/<模态>/<vendor>/ 下便于复用。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 顺序 | 规则 |
|---|---|
| 1 | 加载 config/{params_file} 写入 params |
| 2 | 条目内扁平 shorthand（port / baudrate / …）写入 params |
| 3 | 条目内 params: 覆盖同名键 |
| 4 | 折叠子项（stream 等）可再覆盖 frame_id / channel 等 |

### 例子 · 传感条目与相机折叠示例

~~~yaml
sensors:
  - id: cam0
    type: camera
    enable: true
    backend: realsense
    params_file: camera/realsense/d455.yaml
    streams:
      - id: color
        enable: true
        channel: /camera/color/image_raw
        frame_id: camera_color
      - id: depth
        enable: true
        channel: /camera/depth/image_rect
    point_clouds:
      - id: cloud
        enable: true
        channel: /camera/depth/points
    imu:
      enable: true
      channel: /camera/imu
~~~

**要点**

- 折叠 streams / point_clouds / imu 展开成多条 Config::Sensor
- 子节点可单独 enable，未写时继承父级
- 也可用扁平单流写法，兼容旧配置
- 板载 IMU 也可写成独立 imu + backend: realsense

相机推荐折叠写法：同一 DeviceHub 共享多流，避免重复打开设备。

### 边界 · 图 3-5 chassis 配置字段

![参数拼错时启动报未知 backend；locomotion 选错不会报错，而是横向指令被清零。](images/diag_adr_3_5.png)

**读图结论**：参数拼错时启动报未知 backend；locomotion 选错不会报错，而是横向指令被清零。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 字段 | 默认 | 作用 |
|---|---|---|
| enable | false | 进程内是否启动 ChassisManager |
| backend | stub | stub / jetauto / l1w（别名 sim / hiwonder / genisom） |
| locomotion | differential | differential / omni / ackermann / legged / wheel_legged / humanoid |
| max_linear_speed / max_angular_speed | 1.0 / 1.5 | 安全门控限幅 |
| watchdog_ms | 200 | 无新指令后零速时限 |
| command_max_age_ms | 0 | 指令有效期，0 关闭 |
| require_arm | false | 是否必须先 arm 才接受 Twist |
| odom_period_ms | 20 | 里程计发布周期 |

### 验证 · 图 3-6 joy 配置（DualSense 手柄）

![摇杆回中也继续发零速；断连发零速并重试。容器需要挂载 /run/dbus 并安装 bluez。](images/diag_adr_3_6.png)

**读图结论**：摇杆回中也继续发零速；断连发零速并重试。容器需要挂载 /run/dbus 并安装 bluez。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 字段 / 操作 | 说明 |
|---|---|
| joy.enable / profile | enable: true 且 profile: dualsense，读 /dev/input/js* |
| publish_hz | 默认 50 Hz，发布 sensor_msgs/Joy 与差速 TwistStamped |
| 左摇杆 axis 1 | 前后 → linear.x，满杆 1.5 m/s |
| 右摇杆 axis 3 | 左右 → angular.z，满杆 1.5 rad/s |
| require_enable | 默认 false，不必按住 L1；enable_button 为 L1 |
| bluetooth_connect | 默认 true；device 打不开时用 bluetoothctl 自动扫描配对连接 |
| --pair-joy | 一次性配对后退出；--pair-mode bluetooth/usb，--pair-timeout 默认 45 |

---

### 小结 · 第 3 章复盘：配置 YAML

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 配置来源可定位 | 路径解析 + 目录约定 | 图 3-1 复现查找 |
| 覆盖顺序可解释 | params_file 合并顺序 | 图 3-4 核对最终值 |

**常见误解**

- × 把相对路径按当前目录解析
- × 以为 params_file 会整份替换而不合并

**验证判据**

- ✓ 按图 3-1 找到实际加载文件
- ✓ 按图 3-4 验证一次合并覆盖
- ✓ 按图 3-5 / 3-6 写出 chassis 与 joy 最小配置

**本章总结**

配置的第一问题是文件从哪里来，第二问题是合并后谁生效；路径与顺序不说清，调参就会变成猜。

**遗留问题与待确认**

- 设备相关默认值随硬件版本变化，以仓库配置为准，待确认

**下一章**：[第 4 章 传感器样本怎样从采集走到两条发布车道？](#第-4-章-传感器样本怎样从采集走到两条发布车道)

---

## 第 4 章 传感器样本怎样从采集走到两条发布车道？

*热路径、对齐旁路、样本类型、双通道发布、分模态路径与运动补偿*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 传感器样本怎样从采集走到两条发布车道？ |
| 学习目标 | 01. 画出默认热路径与双车道发布<br>02. 说清对齐旁路何时启用<br>03. 解释运动补偿的输入与代价 |
| 前置知识 | 第 2–3 章架构与配置；Autolink 通道、shared_ptr 基础 |
| 核心概念 | 热路径 · 对齐旁路 · 双通道发布 · 样本类型 · 运动补偿 |
| 机制 | Driver 交出 unique_ptr<SensorSample>，Module 升 shared_ptr 经 Manager 交给 SampleSink；HandleSensorSample 只入队，两个发布线程按车道消费。 |
| 案例 | 图 4-1 画默认热路径，图 4-2 画对齐旁路，图 4-5 / 4-6 给出双车道账本与发布分工。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

路径与样本类型以源码为准：types/sensor_sample.hpp、SensorManager::DispatchSensorSample、bridge::Publisher。

### 问题 · 图 4-1 传感热路径（默认）

![所有权：Driver 交出 unique_ptr → Module 升 shared_ptr → Manager → Sink。默认不经 SensorHub。](images/diag_adr_4_1.png)

**读图结论**：所有权：Driver 交出 unique_ptr → Module 升 shared_ptr → Manager → Sink。默认不经 SensorHub。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中步骤**：

1. **硬件 / SDK** — 驱动采集线程读取字节或帧。
2. **SensorDriver** — 解析并构造 unique_ptr<SensorSample>，经 SampleCallback 上交。
3. **SensorModule** — 升为 shared_ptr，调用 Manager::DispatchSensorSample。
4. **SampleSink** — HandleSensorSample 只入队，不阻塞采集线程。
5. **Publisher 发布线程** — 独立线程 Write；队列满丢最旧并计 dropped_samples。
6. **Autolink** — 按 channel 写出对应 sensor_msgs 消息。

### 问题 · 图 4-2 对齐旁路（alignment.enable: true 时）

![对齐旁路是可选 tap，不影响默认热路径的线程模型。](images/diag_adr_4_2.png)

**读图结论**：对齐旁路是可选 tap，不影响默认热路径的线程模型。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| publish_raw | publish_aligned | 行为 |
|---|---|---|
| true（默认） | false（默认） | 样本进 Hub 且进 Sink（原始流照常发布） |
| false | false | 仅 tap Hub；不进 Sink（无原始发布） |
| true / false | true | Hub 周期快照内各样本再推 Sink；可与 SetAlignedCallback 并存（先 Sink，再用户回调） |

### 形式化 · 图 4-3 样本类型 → 典型 Autolink 消息

![camera_info 走旁路：每个 image channel 单独开一路，帧上 has_camera_info 为真才写入，话题名由 CameraInfoChannelForImage 推导。](images/diag_adr_4_3.png)

**读图结论**：camera_info 走旁路：每个 image channel 单独开一路，帧上 has_camera_info 为真才写入，话题名由 CameraInfoChannelForImage 推导。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：camera_info 旁路：每个 image channel 另开一路，仅当帧上 has_camera_info 时写入，话题名由 CameraInfoChannelForImage 推导。

**图中要点**：

| SensorType | 样本类型 | Publisher 典型写出 |
|---|---|---|
| kImu | ImuSample | sensor_msgs/Imu |
| kGps | GpsSample | sensor_msgs/NavSatFix |
| kCamera | CameraFrame | sensor_msgs/Image（+ 可选 camera_info） |
| kLidar2d | LidarScan | sensor_msgs/LaserScan |
| kLidar3d | LidarCloud / LidarPacketScan | PointCloud2 / 原始 Scan |
| kRadar | RadarSample | PointCloud2（占位） |
| kMicrophone | MicrophoneSample | Image 承载 PCM（占位） |
| kRangeFinder | — | 仅 Attach，无采集 |

### 形式化 · 图 4-4 双通道发布（bridge::Publisher）

![异步发布把采集线程与 Autolink 写入解耦；丢帧统计是判断带宽瓶颈的第一手证据。](images/diag_adr_4_4.png)

**读图结论**：异步发布把采集线程与 Autolink 写入解耦；丢帧统计是判断带宽瓶颈的第一手证据。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- kLowLatencyLane：IMU、GPS、2D 雷达、Radar、Range、Odom、Mic。
- kHighBandwidthLane：相机图像、3D 激光点云。
- 两个独立发布线程：每传感器独立有界 FIFO 轮询消费，避免大点云/RGB 图像阻塞高频 IMU。
- 满队策略：丢最旧样本，计入 dropped_samples 并上报 /diagnostics。
- 四个钩子：HandleSensorAttach 开 Writer；HandleSensorSample 入队；HandleSensorDetach 擦除 Writer；HandleDiagnostic 写 /diagnostics。

### 例子 · 图 4-5 默认热路径：采集线程只入队，两个独立发布线程按车道消费

![Driver 交出 unique_ptr<SensorSample>，Module 升 shared_ptr 经 Manager 交给 SampleSink；HandleSensorSample 只入队，不阻塞采集线程。](images/autodriver_dual_lane.png)

**读图结论**：Driver 交出 unique_ptr<SensorSample>，Module 升 shared_ptr 经 Manager 交给 SampleSink；HandleSensorSample 只入队，不阻塞采集线程。

*自制图：依据 autodriver/bridge Publisher 的双通道设计与 docs/source/04_Running 的数据流章节*

默认传感热路径是一条「所有权单向转移 + 异步发布」的流水线：Driver 采集线程解析字节或帧，构造 unique_ptr<SensorSample> 经 SampleCallback 上交；SensorModule 把它升为 shared_ptr，调用 Manager::DispatchSensorSample；SampleSink::HandleSensorSample 只做入队，不阻塞采集线程；随后 bridge::Publisher 的两条独立发布线程分别消费各自车道，Write 到 Autolink channel。所有权变化的含义是：采集线程从不等待网络或序列化，队列满时宁丢最旧样本（计入 dropped_samples 并经 /diagnostics 上报），也不反压采集。左下角绿色虚线是可选的对齐旁路：只有 alignment.enable=true 时样本才同时 tap 进 SensorHub，默认热路径完全不经 Hub。

### 例子 · 图 4-6 深入：双通道发布的车道账本

![同一条热路径，按载荷大小分成两条车道；分道的唯一目的是让大块数据不拖住高频小消息](images/diag_adr_4_6.png)

**读图结论**：同一条热路径，按载荷大小分成两条车道；分道的唯一目的是让大块数据不拖住高频小消息

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：bridge::Publisher 把发布拆成两条车道，不是按传感器重要程度，而是按单条消息的字节规模：低延迟车道承载 IMU、GPS、2D 雷达、Radar、Range、Odom、Mic 这些高频小消息，高带宽车道承载相机图像与 3D 激光点云这些大块载荷。两条车道各有独立发布线程，每个传感器各自一条有界 FIFO，因此大点云或 RGB 图像的写阻塞不会传导到 IMU。队列满时统一丢最旧样本并把 dropped_samples 加一，经 HandleDiagnostic 写到 /diagnostics——这是判断带宽瓶颈的第一手证据：如果 dropped_samples 在涨，先降分辨率或帧率，而不是盲目加深队列（加深队列只会把延迟做大）。四个生命周期钩子对应四件事：HandleSensorAttach 打开 Writer，HandleSensorSample 入队，HandleSensorDetach 擦除 Writer，HandleDiagnostic 写诊断。注意默认热路径不经 SensorHub：对齐是 enable=true 才挂上的可选 tap。

**图中要点**：

| 维度 | kLowLatencyLane（低延迟） | kHighBandwidthLane（高带宽） |
|---|---|---|
| 承载模态 | IMU、GPS、2D 雷达、Radar、Range、Odom、Mic | 相机图像、3D 激光点云 |
| 发布线程 | 一条独立发布线程，轮询各传感器 FIFO | 另一条独立发布线程，与低延迟车道互不阻塞 |
| 队列形态 | 每传感器一条有界 FIFO（不是全局队列） | 每传感器一条有界 FIFO，容量面对大帧压力 |
| 满队策略 | 丢最旧样本，不阻塞采集线程 | 同样丢最旧；dropped_samples 计入统计 |
| 可观测性 | HandleDiagnostic 写 /diagnostics | 同一诊断出口，丢帧统计是带宽瓶颈的第一手证据 |
| 误配 / 故障后果 | 把图像塞进低延迟车道 → IMU、Odom 出现抖动与延迟 | 队列过浅 → 点云、图像丢帧；加分辨率或帧率时先看 dropped_samples |

### 边界 · 图 4-7 分模态路径要点

![各模态的详细参数见 docs/source/sensor/ 下对应手册。](images/diag_adr_4_7.png)

**读图结论**：各模态的详细参数见 docs/source/sensor/ 下对应手册。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 模态 | 路径与要点 |
|---|---|
| 相机 / 点云 | USB → DeviceHub（同机多流共享）→ CameraDriver / PointCloudDriver / 板载 ImuDriver → Publisher |
| RPLidar（2D） | 串口 → LidarScan → LaserScan；可选 udev 规则 /dev/rplidar |
| 3D 激光 | UDP / SDK → LidarCloud 或 LidarPacketScan → PointCloud2；point_step=24 |
| IMU / GPS | SerialByteDriverBase / CanSensorDriverBase；NMEA 经 GnssParserRegistry（GGA/RMC） |
| Radar | icl1122（EVB1122 串口）已实现；conti 为 stub |
| Mic / Range | stub 占位；Range 仅 Attach 无 Registry |

### 验证 · 图 4-8 运动补偿（3D 激光可选）

![运动补偿让运动中的点云按位姿去畸变；不配置时点云按原始时间戳发布。](images/diag_adr_4_8.png)

**读图结论**：运动补偿让运动中的点云按位姿去畸变；不配置时点云按原始时间戳发布。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- PoseFeeder：订阅 Odometry → SensorManager::PushLidarPose → 驱动侧 MotionPoseSink::PushPose。
- 配置入口：compensator.pose_channel，为空时 PoseFeeder no-op。
- 3D 激光驱动：可继承 LidarComponentBase（InitPacket / WritePointCloud / InjectScan）与 MotionPoseSink。
- 停止顺序：PoseFeeder 先于 SensorManager 停止，先断补偿输入，再停采集。

---

### 小结 · 第 4 章复盘：数据流与发布

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 采集线程不被发布阻塞 | unique_ptr → shared_ptr → 有界队列 → 双发布线程 | 图 4-1 / 4-5 核对 |
| 多传感器时间对齐 | 对齐旁路按 alignment.enable 启用 | 图 4-2 开关与输出核对 |

**常见误解**

- × 在采集回调里直接发布，阻塞采集线程
- × 忽略对齐旁路，把时间戳错位当成传感器故障

**验证判据**

- ✓ 按图 4-1 复述热路径
- ✓ 按图 4-5 说出两条车道
- ✓ 对照图 4-2 判断何时开对齐旁路

**本章总结**

数据流的关键是线程与所有权：采集只入队，发布在独立车道完成；对齐旁路用额外延迟换时间一致性。

**遗留问题与待确认**

- 对齐旁路的缓冲上限与延迟代价需按配置确认，待确认

**下一章**：[第 5 章 为什么安全门控必须在厂商驱动之前？](#第-5-章-为什么安全门控必须在厂商驱动之前)

---

## 第 5 章 为什么安全门控必须在厂商驱动之前？

*六概念、八通道、五道门控、三种 backend 与接厂商四步*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 为什么安全门控必须在厂商驱动之前？ |
| 学习目标 | 01. 说出底盘六概念与八个通道<br>02. 按顺序执行五道安全门控<br>03. 对照三种 backend 走完接厂商四步 |
| 前置知识 | 第 2–4 章架构、配置与数据流；差速运动学与看门狗概念 |
| 核心概念 | 底盘六概念 · 八通道 · 五道门控 · 三种 backend · 厂商接入 |
| 机制 | /cmd_vel 先过时间戳、解锁、运动学可行性、速度限幅、看门狗五道裁决，再交给厂商驱动；/odom 由 RobotState 派生。 |
| 案例 | 图 5-7 给出五道门控的裁决顺序与两类判决，图 5-9 对照三种 backend，图 5-11 给出接厂商四步。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

默认行为：/cmd_vel 先过安全门控五道裁决（时间戳、解锁、运动学、限幅、看门狗），再交给厂商驱动；/odom 由 RobotState 派生，不是驱动直接发。

### 问题 · 图 5-1 底盘六概念

![这些类在兄弟包 autodriver/chassis/，不在 autonomy/ 下；在 autonomy/ 里搜类名会一无所获。](images/diag_adr_5_1.png)

**读图结论**：这些类在兄弟包 autodriver/chassis/，不在 autonomy/ 下；在 autonomy/ 里搜类名会一无所获。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 概念 | 代码 | 作用 |
|---|---|---|
| LocomotionModel | chassis/locomotion_model.hpp | 差速、全向、阿克曼、足式、轮腿、人形六种运动学 |
| MotionCommand | chassis/motion_command.hpp | Twist 加可选运动意图（stand / walk / wheel） |
| BodyState | vehicle_msgs.RobotState | 位姿、速度、电量、标志位；active_cmd_id 存模式名 |
| SafetyGate | chassis/safety_gate.hpp | 时间戳、解锁、运动学可行性、速度限幅、看门狗五道裁决，位于厂商 SDK 之前 |
| Capability | chassis/capability.hpp | 启动画像 JSON，下游按 flags 编程 |
| OperationalMode | chassis/operational_mode.hpp | Idle → Armed → Moving → Docking / Fault / EStop |

### 问题 · 图 5-2 门控挡在驱动之前，状态沿回程线读回

![三条边界是模式名、时间戳、stub 位姿](images/fig_chassis_flow.png)

**读图结论**：三条边界是模式名、时间戳、stub 位姿

*图源：docs/source/04_Running/images/fig_chassis_flow.png*

底盘数据流是一条「指令进、状态回」的闭环：/cmd_vel（TwistStamped）与 /chassis/mode 进入后先过 SafetyGate，再交给厂商 ChassisDriver（stub/jetauto/l1w），驱动经 ApplyVelocityCommand 执行；回程由 RobotState 承载，按 odom_period_ms（默认 20 ms）派生 /odom，并发布 /robot_state、/chassis/mode_state、/chassis/capability、/robot_event。图里强调的三条边界要记住：模式名走 active_cmd_id 与 /chassis/mode_state，时间戳决定了指令是否过期（command_max_age_ms），stub 位姿是差分积分出来的——stub 的 /odom 不是真实定位，只用于联调。门控在驱动之前是硬性架构约束：任何安全策略都先于厂商 SDK 生效，换厂商不需要重写限幅与看门狗。

### 问题 · 图 5-3 八个通道

![ChassisCommand 是 TwistStamped 的别名（chassis/types.hpp 的 using），不是新消息。](images/diag_adr_5_3.png)

**读图结论**：ChassisCommand 是 TwistStamped 的别名（chassis/types.hpp 的 using），不是新消息。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：ApplyVelocityCommand 的形参 ChassisCommand 就是 TwistStamped 的别名（chassis/types.hpp 的 using），不是新消息。

**图中要点**：

| 方向 | 类型 | 默认名 | 说明 |
|---|---|---|---|
| 进 | geometry_msgs.TwistStamped | /cmd_vel | 运动指令，可带时间戳 |
| 进 | std_msgs.String | /chassis/mode | arm / disarm / estop / clear_estop / dock 等 |
| 进 | std_msgs.String | /chassis/tool | 可选，如 brush=1 |
| 出 | vehicle_msgs.RobotState | /robot_state | 状态全量，active_cmd_id 写模式 |
| 出 | std_msgs.String | /chassis/mode_state | 如 armed,walk |
| 出 | std_msgs.String | /chassis/capability | 能力 JSON |
| 出 | vehicle_msgs.RobotEvent | /robot_event | FAULT、E-STOP 等事件 |
| 出 | nav_msgs.Odometry | /odom | 由 RobotState 派生 |

### 形式化 · 图 5-4 数据流与接口要点

![状态由驱动读、由 ChassisManager 补全：模式名写进 active_cmd_id，里程计由位姿与速度派生。](images/diag_adr_5_4.png)

**读图结论**：状态由驱动读、由 ChassisManager 补全：模式名写进 active_cmd_id，里程计由位姿与速度派生。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- ChassisManager（chassis_manager.cpp）：读写八个通道，补全模式名与里程计。
- SafetyGate（safety_gate.cpp）：五道裁决与看门狗兜底，挡在驱动之前。
- ChassisDriver（chassis/<vendor>/）：厂商适配，只填 RobotState 的硬件字段。
- 模式指令进 ModeFSM，工具指令进 ApplyToolCommand，都不经过运动学逆解。
- 里程计由位姿与速度派生，频率由 odom_period_ms 决定，与驱动上报节奏无关。
- 锁外执行：驱动调用与写盘均在锁外，避免慢驱动阻塞状态读取。

### 形式化 · 图 5-5 差速运动学与 stub 积分

![运动学选错不会报错：差速底盘收到横向速度时，门控会先把 vy 清零。](images/diag_adr_5_5.png)

**读图结论**：运动学选错不会报错：差速底盘收到横向速度时，门控会先把 vy 清零。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：运动学选错不会报错：差速底盘收到横向速度时，门控会先把 $v_y$ 清零。

**图中要点**：

- 逆解（下发）：$\omega_L = (v - \omega b/2)/r$，$\omega_R = (v + \omega b/2)/r$；$b$ 为轮距，$r$ 为轮半径。
- 正解（回读）：$v = r(\omega_R + \omega_L)/2$，$\omega = r(\omega_R - \omega_L)/b$。
- 误差放大：$\omega$ 是两个大数相减再除以轮距，轮速量化误差 $\delta$ 在角速度上放大为 $2r\delta/b$；轮距越小航向噪声越大。
- 全向 / 麦轮：多两个自由度，逆解按厂商轮序排列；JetAuto 对齐官方 mecanum.py，并对 3、4 号电机取反。
- stub 后端：欧拉积分 $x \leftarrow x + v_x\cos\theta\,\Delta t$，$y \leftarrow y + v_x\sin\theta\,\Delta t$，$\theta \leftarrow \theta + \omega_z\,\Delta t$；$\Delta t \in (0,1]$ 秒内生效，超过 1 秒丢弃。

### 例子 · 图 5-6 安全门控规则

![源租期与接收看门狗中较早到期的一方触发零速。](images/diag_adr_5_6.png)

**读图结论**：源租期与接收看门狗中较早到期的一方触发零速。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 规则 | 默认 | 行为 |
|---|---|---|
| 线速度上限 | YAML 1.0 m/s（示例 0.6） | 超出即裁剪到上限 |
| 角速度上限 | YAML 1.5 rad/s（示例 1.2） | 同上 |
| 横向速度 | 按 locomotion 推导 | 不支持横向时 $v_y$ 置 0 |
| 原地转 | 按 supports_inplace_turn 推导 | 阿克曼底盘在 $v_x \approx 0$ 时把 $\omega_z$ 置 0 |
| 看门狗 | watchdog_ms: 200 | 200 ms 无新指令即零速 |
| 时间戳校验 | command_max_age_ms: 0（关闭） | 打开后要求 Unix 时间戳递增；缺失、未来、过期、重复都拒 |
| 解锁 | require_arm: false | 打开后必须先发 /chassis/mode 的 arm 才接受 Twist |

### 例子 · 图 5-7 安全门控在驱动之前：每一条都先于厂商 SDK 生效

![输入 /cmd_vel 与 /chassis/mode；门控把不合规指令裁剪或拒绝，看门狗在断流时兜底到零速。](images/autodriver_gate.png)

**读图结论**：输入 /cmd_vel 与 /chassis/mode；门控把不合规指令裁剪或拒绝，看门狗在断流时兜底到零速。

*自制图：依据 docs/source/04_Running/10_chassis_hal.md 的安全门控表与源码 safety_gate*

/cmd_vel 与 /chassis/mode 进入后依次过五道检查：① 时间戳校验（command_max_age_ms > 0 时要求 Unix 时间戳递增，缺失、未来、过期、重复都拒）；② 解锁检查（require_arm=true 时必须先发 /chassis/mode arm）；③ 运动学可行性（differential 把 $v_y$ 置 0，ackermann 在 $v_x \approx 0$ 时把 $\omega_z$ 置 0）；④ 速度限幅（裁剪到 $\pm$max_linear_speed 与 $\pm$max_angular_speed）；⑤ 看门狗（watchdog_ms=200 无新指令即零速）。判决有两种：拒绝是整条指令不生效（时间戳异常、过期、未 arm），裁剪是改写分量后仍下发（超限、不支持横向）。看门狗是接收侧兜底，与源侧租期（时间戳 + max_age）共同生效，两者取较早到期的一方触发零速。

### 例子 · 图 5-8 深入：安全门控的五道裁决顺序与两类判决

![顺序不可交换：先判指令是否可信，再判是否允许动，再判能不能这样动，最后才限幅并兜底](images/diag_adr_5_8.png)

**读图结论**：顺序不可交换：先判指令是否可信，再判是否允许动，再判能不能这样动，最后才限幅并兜底

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：五道检查的顺序体现了安全逻辑的层次：第一道时间戳校验在 command_max_age_ms > 0 时生效，要求指令带递增的 Unix 时间戳，缺失、未来、过期、重复四种情况都判拒绝，并且截止时间是按单调时钟换算的，这样系统对时不会让所有指令瞬间过期；第二道解锁检查在 require_arm=true 时生效，arm 之前所有 Twist 都被拒绝，模式名会写进 RobotState 的 active_cmd_id 并发布到 /chassis/mode_state；第三道运动学可行性按 locomotion 推导，differential 不支持横向就把 $v_y$ 置 0，ackermann 不支持原地转就在 $v_x \approx 0$ 时把 $\omega_z$ 置 0，注意这一步不报错，选错 locomotion 只会表现为行为异常；第四道速度限幅把超限分量压到 $\pm$max_linear_speed（默认 1.0 m/s，示例配置 0.6）与 $\pm$max_angular_speed（默认 1.5 rad/s，示例配置 1.2）；第五道看门狗在 watchdog_ms=200 内没有新指令时输出零速。两个到期源——源租期（时间戳 + max_age）与接收看门狗——取较早到期的那个触发零速，这就是断流后不应该继续走的原因。

**图中要点**：

| 序 | 检查 | 触发条件 | 判决与效果 |
|---|---|---|---|
| 1 | 时间戳校验 | command_max_age_ms > 0；Unix 时间戳缺失 / 未来 / 过期 / 重复 | 拒绝：指令不生效。截止时间按单调时钟换算，系统对时不会让指令瞬间全部过期 |
| 2 | 解锁检查 | require_arm = true 且尚未收到 /chassis/mode 的 arm | 拒绝：arm 之前所有 Twist 都被拒；模式名经 active_cmd_id 回写 |
| 3 | 运动学可行性 | locomotion = differential 收到 $v_y$；ackermann 在 $v_x \approx 0$ 时收到 $\omega_z$ | 裁剪：$v_y$ 置 0；$\omega_z$ 置 0。不报错，只看行为，选错 locomotion 表现为异常 |
| 4 | 速度限幅 | $\lvert v_x \rvert$ 超 max_linear_speed（默认 $1.0$，示例 $0.6$ m/s）；$\lvert \omega_z \rvert$ 超 max_angular_speed（默认 $1.5$，示例 $1.2$ rad/s） | 裁剪：压到 $\pm$ 上限后继续下发；指令总比预期小先查这里 |
| 5 | 看门狗 | watchdog_ms = 200 内没有新指令；或源租期（时间戳 + command_max_age_ms）先到期 | 兜底：输出零速。两个到期源取较早者，断流后继续走一段就是它配大了 |

### 例子 · 图 5-9 三种 backend

![stub 用差分积分产出位姿，上层代码不用改，适合无硬件联调与 CI。](images/diag_adr_5_9.png)

**读图结论**：stub 用差分积分产出位姿，上层代码不用改，适合无硬件联调与 CI。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| backend | 库与组件 | 运动学 | 配置与 DAG |
|---|---|---|---|
| stub（别名 sim） | 链入 libautodriver.so | 差分积分 | YAML 写 backend: stub，无需 DAG |
| jetauto（hiwonder） | libautodriver_jetauto.so · JetAutoComponent | 麦轮或差速 | config/chassis/jetauto.yaml · dag/chassis_jetauto.dag |
| l1w（genisom 等别名） | libautodriver_l1w.so · L1wComponent | 轮腿 | config/chassis/l1w.yaml · dag/chassis_l1w.dag |

### 例子 · 图 5-10 JetAuto 与 L1-W 要点

![JetAuto 走 USB 串口直连 STM32 控制板；L1-W 是全 HighLevel 接口。](images/diag_adr_5_10.png)

**读图结论**：JetAuto 走 USB 串口直连 STM32 控制板；L1-W 是全 HighLevel 接口。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 项 | JetAuto | L1-W（钢镚 ZSL-1W） |
|---|---|---|
| 连接 | 幻尔 RRC USB 串口（/dev/ttyACM0，1 Mbaud） | 有线默认 host=192.168.168.168（Wi-Fi 热点多为 192.168.234.1） |
| 运动学 | omni（mecanum）或 differential | 轮腿：stand / wheel / walk 等模式 |
| 模式映射 | 按官方 RRC 协议 | stand→standUp；wheel+cmd_vel→move；walk+cmd_vel→crawl；estop→passive |
| 工具 | 按协议 | lie / cancel_crawl / cancel_climb / climb / attitude / shake_hand / rear_squat |
| 无硬件 | params.simulate: true 可跳过串口 | 默认 simulate；缺 SDK 时组件加载失败 |
| SDK | 内置协议 | thirdparty/zsl1w 或 -DGenisomL1w_ROOT=... |

### 边界 · 图 5-11 接一个厂商：四步

![厂商只填 RobotState 的硬件字段，模式名由 Manager 写入。这条边界保证换底盘时上层逻辑不变。](images/diag_adr_5_11.png)

**读图结论**：厂商只填 RobotState 的硬件字段，模式名由 Manager 写入。这条边界保证换底盘时上层逻辑不变。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中步骤**：

1. **实现驱动** — 在 chassis/<vendor>/ 实现 ApplyVelocityCommand 与 ReadChassisState。
2. **可选覆盖** — 需要意图或工具时再覆盖 ApplyLocomotionIntent / ApplyToolCommand。
3. **注册后端** — REGISTER_CHASSIS_BACKEND 宏注册 CreateMyBotDriver。
4. **YAML 启用** — 写 backend: mybot，选对 locomotion 与 tools，必要时配 DAG/launch。

### 边界 · 图 5-12 底盘失败模式

![排障顺序：先确认通道有数据，再查门控，最后查驱动与 SDK。](images/diag_adr_5_12.png)

**读图结论**：排障顺序：先确认通道有数据，再查门控，最后查驱动与 SDK。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| /odom 不动 | 没收到 /cmd_vel，或看门狗已触发零速 | 先 echo /cmd_vel 再查驱动 |
| 速度总比指令小 | 门控按 max_*_speed 裁剪 | 调大上限或降低指令 |
| 横向指令无效 | locomotion 不支持横向 | 换全向底盘或改由差速绕行 |
| 指令全部被拒 | command_max_age_ms > 0 但无时间戳 | 客户端补 Unix 时间戳 |
| arm 之前不动 | require_arm: true | 先发 /chassis/mode 的 arm |
| 组件加载失败 | 缺厂商库或 SDK 路径不对 | 查 AUTOLINK_LIB_PATH 与 SDK |

### 验证 · 图 5-13 ros2_control 官方架构（对照：autodriver 不走 ros2_control）

![controller_manager → resource manager / hardware interface；autodriver 直接 HAL + Autolink 通道 + 五道门控](images/autodriver_ros2control.png)

**读图结论**：controller_manager → resource manager / hardware interface；autodriver 直接 HAL + Autolink 通道 + 五道门控

*图源：ros2_control 官方文档（非本仓库运行截图）。*

ros2_control 官方架构图，仅作对照：controller_manager 管控制器生命周期，resource manager / hardware interface 管硬件抽象，二者通过接口解耦。autodriver 不走 ros2_control：它用 chassis/<vendor> 直接做 HAL，经 Autolink 通道收发，再在驱动前放五道安全门控（图 5-8）。这样做的原因是底盘驱动需要确定的时序与最小依赖，用法与分层的得失见图 5-12 的失败模式与本章开头。这张图只用于理解「控制器 / 硬件接口」两层的职责划分。

### 验证 · 图 5-14 ros2_control transmission（对照参考）

![官方图展示传动模型与硬件接口的映射；autodriver 把运动学与限幅写在底盘插件与门控里](images/autodriver_transmission.png)

**读图结论**：官方图展示传动模型与硬件接口的映射；autodriver 把运动学与限幅写在底盘插件与门控里

*图源：ros2_control 官方文档（非本仓库运行截图）。*

ros2_control 的 transmission 官方图，仅作对照：它描述传动模型、执行器与硬件接口之间的映射与状态转换。autodriver 不把传动抽象交给框架，而是写在底盘插件与门控里：差速 / 阿克曼 / 全向的运动学逆解、速度限幅与运动学可行性检查都在本仓库内完成（图 5-5 与图 5-6）。对照这张图可以看清「框架替你抽象什么」与「自己写死换来什么」：前者通用，后者路径更短、行为更可预测。

---

### 小结 · 第 5 章复盘：底盘 HAL 与安全门控

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 不合规指令不进驱动 | 五道安全门控在厂商驱动之前 | 图 5-7 / 5-8 逐道核对 |
| 新厂商可接入 | 三种 backend + 接厂商四步 | 图 5-9 / 5-11 与 stub 验证 |

**常见误解**

- × 把限幅写在厂商 SDK 里，绕过了门控
- × 以为 /odom 由驱动直接发布

**验证判据**

- ✓ 按图 5-7 复述五道门控顺序
- ✓ 按图 5-3 核对八个通道
- ✓ 按第 6 章 stub 联调验证代码页跑一次联调

**本章总结**

安全门控在驱动之前：指令先被裁决与限幅，再进入厂商 SDK；任何绕过门控的捷径都把风险带回整机。

**遗留问题与待确认**

- 真机上的急停链路与门控响应的联合测试未在本册覆盖，待确认

**下一章**：[第 6 章 构建开关、SDK 脚本与 launch / DAG 怎么配合？](#第-6-章-构建开关sdk-脚本与-launch--dag-怎么配合)

---

## 第 6 章 构建开关、SDK 脚本与 launch / DAG 怎么配合？

*环境变量、CMake 开关、SDK 脚本、Bazel、launch / DAG 与 JT128 / DualSense 验证*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 构建开关、SDK 脚本与 launch / DAG 怎么配合？ |
| 学习目标 | 01. 配置关键环境变量<br>02. 选择 CMake 开关与构建方式<br>03. 用 launch / DAG 拉起传感或底盘并验证 |
| 前置知识 | 第 2–5 章架构与底盘；CMake、Bazel 基础 |
| 核心概念 | 环境变量 · CMake 开关 · SDK 脚本 · Bazel · launch / DAG |
| 机制 | 环境变量决定包根、库路径与插件目录可见性；CMake 开关裁剪驱动，launch / DAG 按模态拉起进程。 |
| 案例 | 图 6-2 把环境变量按用途分组，图 6-5 给出 launch 与 DAG 两种启动方式，代码页给出 stub 联调验证。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界○ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

目标：在 autonomy 仓库根构建并运行传感进程；可选经 launch / DAG 拉起 JetAuto 或 L1-W 底盘（二选一）。

### 问题 · 图 6-1 环境变量

![AUTODRIVER_PATH 解析在 common/environment.hpp → WorkRoot()；配置文件相对该根下的 config/。](images/diag_adr_6_1.png)

**读图结论**：AUTODRIVER_PATH 解析在 common/environment.hpp → WorkRoot()；配置文件相对该根下的 config/。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 变量 | 是否必须 | 含义 |
|---|---|---|
| AUTODRIVER_PATH | 推荐 | 包根（含 config/）；未设则回退编译默认 |
| LD_LIBRARY_PATH | 是 | libautodriver + Autolink / automsgs |
| PATH | 是 | autodriver / mainboard |
| AUTOLINK_LAUNCH_PATH | launch | `$AUTODRIVER_PATH/launch` |
| AUTOLINK_DAG_PATH | 底盘 DAG | `$AUTODRIVER_PATH/dag` |
| AUTOLINK_LIB_PATH | 底盘 Component | 含 libautodriver_*.so 的 lib 目录 |
| AUTODRIVER_PLUGIN_DIR | 可选 | 外置插件 .so 目录；YAML plugin_dir 优先 |
| GLOG_logtostderr | 建议 | 设为 1 日志输出到终端 |

### 问题 · 图 6-2 环境变量按用途分组，每组决定一类可见性

![环境变量按用途分四组：可见性、定位、数据与日志、运行时旋钮。](images/fig_env_groups.png)

**读图结论**：环境变量按用途分四组：可见性、定位、数据与日志、运行时旋钮。

*图源：docs/source/04_Running/images/fig_env_groups.png*

autodriver 自己的变量集合是这套分组的一个实例：AUTODRIVER_PATH 是包根（含 config/），未设时回退编译期默认，配置里的相对路径都相对它解析；LD_LIBRARY_PATH 与 PATH 决定 libautodriver.so 与可执行文件是否可见；AUTOLINK_LAUNCH_PATH、AUTOLINK_DAG_PATH、AUTOLINK_LIB_PATH 分别让 launch、底盘 Component 的 DAG 与 libautodriver_*.so 可见；AUTODRIVER_PLUGIN_DIR 是可选的外置插件目录，YAML 里的 plugin_dir 优先于它。排障时按组核查比逐个 export 更快：一类「找不到文件」对应一组变量。

### 形式化 · 图 6-3 CMake 开关

![关闭未用 SDK 可加快配置：-DAUTODRIVER_WITH_*=OFF 关掉未启用的驱动。](images/diag_adr_6_3.png)

**读图结论**：关闭未用 SDK 可加快配置：-DAUTODRIVER_WITH_*=OFF 关掉未启用的驱动。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：关闭未用 SDK 可加快配置：未启用的驱动用 -DAUTODRIVER_WITH_*=OFF 关掉，减少 CMake 探测耗时。

**图中要点**：

| 开关 | 默认 | 作用 |
|---|---|---|
| BUILD_AUTODRIVER | ON | 顶层是否 add_subdirectory(autodriver) |
| AUTODRIVER_BUILD_TEST | ON | 单元测试目标 |
| AUTODRIVER_BUILD_EXAMPLES | ON | autodriver_demo |
| AUTODRIVER_BUILD_DOCS | ON | MkDocs docs 目标 |
| AUTODRIVER_WITH_REALSENSE | ON | librealsense2 → AUTODRIVER_HAVE_REALSENSE |
| AUTODRIVER_WITH_ORBBEC | ON | OrbbecSDK；未找到时为 stub |
| AUTODRIVER_WITH_RPLIDAR | ON | rplidar_sdk |
| AUTODRIVER_WITH_LIVOX | ON | Livox SDK1/2；未找到时为 stub |
| AUTODRIVER_WITH_HESAI_SDK | OFF | HesaiLidar_SDK_2.0（JT128 / OT128） |
| GenisomL1w_ROOT | — | 可选；智身 ZSL-1W HighLevel SDK，未设时 l1w 仍可编（simulate） |

### 形式化 · 构建与 SDK 安装

~~~bash
cd /path/to/autonomy
cmake -S . -B build -DBUILD_AUTODRIVER=ON
cmake --build build -j"$(nproc)" \
  --target autodriver autodriver_main autodriver_demo

# 厂商 SDK（按需，装完重新 cmake / build）
cd "$AUTODRIVER_PATH"
./scripts/install_rplidar_sdk.sh
./scripts/install_livox_sdk2.sh
./scripts/install_hesai_lidar_sdk.sh   # 再 -DAUTODRIVER_WITH_HESAI_SDK=ON
./scripts/install_realsense_sdk.sh
./scripts/install_orbbec_sdk.sh
./scripts/create_udev_rules.sh        # 可选：/dev/rplidar
~~~

**要点**

- 确认配置日志出现对应 … enabled
- SDK 未找到时对应 Create 返回 nullptr，不阻碍编译
- 产物：libautodriver.so 与 libautodriver_*.so
- 产物：bin/autodriver 与 bin/autodriver_demo
- autodriver -n 可先验证配置加载

仓库根布局不同时替换 AUTODRIVER_PATH：`$PWD/autodriver` 或 `$PWD/src/autonomy/autodriver`。

### 例子 · 图 6-4 Bazel 构建（可选）

![可选传感 SDK 在 Bazel 下默认关闭，与 CMake 未找到 SDK 时行为一致。](images/diag_adr_6_4.png)

**读图结论**：可选传感 SDK 在 Bazel 下默认关闭，与 CMake 未找到 SDK 时行为一致。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 项 | 说明 |
|---|---|
| 前置 | 先用 CMake 产出 autolink / automsgs，并设 AUTONOMY_PREFIX（可省略，脚本自动探测） |
| 命令 | ./autodriver.sh build / test / install --prefix ./install |
| 裸 bazel | bazel build //:autodriver //:autodriver_bin //:autodriver_jetauto //:autodriver_l1w |
| //:autodriver | libautodriver（传感 + chassis 核心） |
| //:autodriver_bin | 进程二进制（安装名 autodriver） |
| //:autodriver_jetauto / _l1w | 底盘插件 .so |
| //:test_* | 单测 |

### 例子 · 图 6-5 launch 与 DAG 启动方式

![实机底盘推荐 DAG / launch，主 YAML 保持 chassis.enable: false。](images/diag_adr_6_5.png)

**读图结论**：实机底盘推荐 DAG / launch，主 YAML 保持 chassis.enable: false。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 方式 | 命令 | 说明 |
|---|---|---|
| 整机 Launch（L1-W） | autolink launch start l1w.launch | chassis_l1w + lidar + camera + peripherals + joy 独立进程 |
| 整机 Launch（JetAuto） | autolink launch start jetauto.launch | chassis_jetauto + lidar + camera + peripherals + joy 独立进程 |
| 通用 Launch | autolink launch start autodriver.launch | 传感 DAG + 底盘 DAG（默认 L1-W，按注释切 JetAuto） |
| 单模态 / 单底盘 | mainboard -d `$AUTOLINK_DAG_PATH/lidar.dag` | 可任选 sensors/lidar/camera/peripherals/joy/chassis_*.dag |
| 单进程 CLI | autodriver | 读 config/autodriver_hardware.yaml（默认 chassis.enable: false） |

### 验证 · 图 6-6 Hesai JT128 验证要点

![详细步骤见 docs/source/sensor/lidar/hesai.md。](images/diag_adr_6_6.png)

**读图结论**：详细步骤见 docs/source/sensor/lidar/hesai.md。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- 网络：宿主机网口与雷达同网段，雷达默认 192.168.1.201，本机配 192.168.1.100；确认网口 LOWER_UP 且能 ping 通。
- SDK：./scripts/install_hesai_lidar_sdk.sh，再 cmake -DAUTODRIVER_WITH_HESAI_SDK=ON 重新构建。
- 角度校正：JT128 必须配置角度校正参数，否则点云方位错误。
- 验证命令：`autodriver --config-dir "$AUTODRIVER_PATH" --config-file examples/jt128_verify.yaml`。
- autoviz：订阅 /lidar/jt128/points，Fixed Frame 设为 hesai_jt128。

### 验证 · 图 6-7 DualSense 手柄遥操要点

![摇杆回中继续发零速；断连发零速并重试。容器重建后需重新 apt 安装 bluez。](images/diag_adr_6_7.png)

**读图结论**：摇杆回中继续发零速；断连发零速并重试。容器重建后需重新 apt 安装 bluez。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- 日常连接：joy.enable: true 且 profile: dualsense；bluetooth_connect: true 时进程自己用 bluetoothctl 扫描、配对、信任、连接。
- 一次性配对：autodriver --pair-joy（默认蓝牙，--pair-timeout 45）；USB 用 --pair-joy --pair-mode usb。
- 蓝牙步骤：宿主机 modprobe hid_playstation；容器挂载 /run/dbus 并安装 bluez；按住 Create + PS 至灯条快闪再启动。
- 成功标志：日志出现 DualSense joystick ready 与 LinuxJoystick opened。
- 常见坑：配对成功后灯条熄灭、报 Host is down 时短按 PS 唤醒，不要再按 Create + PS。

### 验证 · stub 联调验证

~~~bash
export AUTODRIVER_PATH=$PWD/src/autonomy/autodriver
export AUTOLINK_LAUNCH_PATH=$AUTODRIVER_PATH/launch
export AUTOLINK_DAG_PATH=$AUTODRIVER_PATH/dag
export AUTOLINK_LIB_PATH=$PWD/build/autonomy/lib
export PATH=$PWD/build/autonomy/bin:$PATH

# 1) 只加载配置
autodriver -n
# 2) 启动（YAML 中 chassis.enable: true, backend: stub）
autodriver
# 3) 另开终端确认通道
autolink channel echo /robot_state
autolink channel echo /odom
~~~

**要点**

- /robot_state 应出现递增时间戳与模式名
- 发 /cmd_vel 后 /odom 位姿应连续变化
- 无硬件时 stub 后端用差分积分产出位姿
- 全部 enable 为 false 时日志出现 no enabled sensors

先启用一路串口 IMU 或 stub，确认进程正常后再加激光/相机/实机底盘。

---

### 小结 · 第 6 章复盘：构建与运行

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 驱动按需编译 | CMake 开关 + SDK 脚本 | 图 6-3 与构建命令核对 |
| 进程按模态启动 | launch / DAG + 环境变量分组 | 图 6-2 / 6-5 与 stub 验证 |

**常见误解**

- × 把环境变量写进业务代码
- × 只开 CMake 开关却不装 SDK 脚本

**验证判据**

- ✓ 按图 6-2 配齐一组环境变量
- ✓ 按代码页跑通一次构建与 SDK 安装
- ✓ 用图 6-5 拉起一次 launch / DAG

**本章总结**

构建与运行是可见性工程：环境变量给路径，CMake 给裁剪，launch / DAG 给进程编排，三者缺一不可。

**遗留问题与待确认**

- Bazel 与 CMake 产物的长期一致性策略未在本册展开，待确认

**下一章**：[第 7 章 enable 语义与热插拔怎样决定启停？](#第-7-章-enable-语义与热插拔怎样决定启停)

---

## 第 7 章 enable 语义与热插拔怎样决定启停？

*enable / autostart、Attach/Detach、udev 热插拔、GTest 与失败模式总表*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | enable 语义与热插拔怎样决定启停？ |
| 学习目标 | 01. 说清 enable / autostart 的区别<br>02. 复述 AttachSensor / Detach 顺序<br>03. 按失败模式表定位常见问题 |
| 前置知识 | 第 5–6 章底盘与构建；Linux udev 与单元测试基础 |
| 核心概念 | enable 语义 · Attach / Detach · udev 热插拔 · GTest · 失败模式 |
| 机制 | SensorManager 按配置决定是否自动上线，Attach/Detach 按顺序管理设备；udev 事件驱动热插拔，底盘由 ChassisManager 独立启停。 |
| 案例 | 图 7-1 对照 enable 与 autostart，图 7-2 / 7-3 给出 Attach/Detach 与 udev，代码页给出 GTest 用例。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

SensorManager 管理传感：配置 → Attach/Detach → 可选 udev 热插拔；底盘由 ChassisManager 独立启停。

### 问题 · 图 7-1 enable / autostart 语义

![若需平时 Detach、插入后再 Attach，仍须 enable: true 并配 match；拔出触发 Detach，再插入触发 Attach。](images/diag_adr_7_1.png)

**读图结论**：若需平时 Detach、插入后再 Attach，仍须 enable: true 并配 match；拔出触发 Detach，再插入触发 Attach。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| enable | 行为 |
|---|---|
| true（或 attach_on_start: true） | 条目进入 Config.sensors，且 autostart=true，Start() 时自动 Attach |
| false / 省略 | 不进入 Config，之后无法 AttachSensor / udev 命中 |
| 折叠子项 | streams 等子节点可单独 enable；未写时继承父级已启用语义 |

### 直觉 · 图 7-2 AttachSensor(id) 顺序

![Attach 幂等：已 Attach 再 Attach 返回成功；Manager 用读写锁，Attach/Detach 持写锁。](images/diag_adr_7_2.png)

**读图结论**：Attach 幂等：已 Attach 再 Attach 返回成功；Manager 用读写锁，Attach/Detach 持写锁。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中步骤**：

1. **查 Config** — 在 Config.sensors 中按 id 查找；未知 id 返回 false。
2. **创建 Module** — 内置：library 空 → ClassLoaderManager 按 module 名创建；外置：library 非空 → 按 plugin_dir 加载 .so。
3. **Init(Context)** — 注入 sensor 与 hook → DispatchSensorSample。
4. **Sink Attach** — sink->HandleSensorAttach 打开 Writer；失败则回滚 module。
5. **module->Start()** — 启动硬件 / 采集线程；失败则 HandleSensorDetach 并卸载。
6. **登记与诊断** — 记入 modules_；诊断 kOk / attached。

### 形式化 · 图 7-3 Detach 与 udev 热插拔

![udev 热插拔把动态 /dev/... 节点注入 params["device"]，解决设备号漂移问题。](images/diag_adr_7_3.png)

**读图结论**：udev 热插拔把动态 /dev/... 节点注入 params["device"]，解决设备号漂移问题。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

- DetachSensor 顺序：module->Stop() 并移除 → sink->HandleSensorDetach 关 Writer → hub.DropSampleBuffer(id) → 外置库无引用则 unload → 诊断 kDisconnected / detached。
- udev 前提：hotplug.enable_udev: true、编译定义 AUTODRIVER_HAVE_UDEV（Linux 找到 libudev）、传感器 enable 且 match 非空。
- 流程：udev ADD/REMOVE → 填 DeviceMatch（subsystem / DEVNAME / idVendor / idProduct / serial）→ Config::FindId 首个 MatchDevice 命中 → ADD 调 AttachSensor，REMOVE 调 DetachSensor。
- MatchDevice 规则：rule 全空永不匹配；非空字段须全部满足（AND）。
- 无 udev 环境：macOS / 无 libudev 时监控线程不启动，可用测试 API HandleDeviceEvent(added, match) 注入。

### 例子 · 测试：GTest 用例

~~~bash
cmake -S . -B build -DBUILD_AUTODRIVER=ON -DAUTODRIVER_BUILD_TEST=ON
cmake --build build -j"$(nproc)" --target autodriver
ctest --test-dir build --output-on-failure \
  -R 'config|manager|hub|lidar|camera|realsense'

# 单二进制
./build/bin/test_config_loader
~~~

**要点**

- 配置与编排：test_config / test_config_loader / test_manager
- 对齐补偿：test_hub / test_time_sync / test_pose_feeder / test_compensator_calibration
- 解析：test_nmea0183 / test_wit_motion / test_realsense / test_stream_lidar_base
- Registry：test_lidar / camera / chassis_backend_registry
- 底盘：test_chassis_abstractions / test_jetauto_kinematics / test_l1w_driver

编写约定：Loader 用临时目录写 YAML 并 setenv(AUTODRIVER_PATH)；UDP 驱动用 raw_packet + PushRawPacket，不绑真实网卡；CI 不依赖 USB 相机或真实雷达。

### 边界 · 图 7-4 失败模式总表

![排障证据优先级：/diagnostics 丢帧统计 > 进程日志 > 通道 echo > 配置文件。](images/diag_adr_7_4.png)

**读图结论**：排障证据优先级：/diagnostics 丢帧统计 > 进程日志 > 通道 echo > 配置文件。

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| no enabled sensors | 所有传感 enable 为 false | 按需把实际设备设为 enable: true |
| 配置加载失败 | AUTODRIVER_PATH 不是含 config/ 的包根 | export AUTODRIVER_PATH 指向包根，或 -c 指定 |
| Create 返回 nullptr | 厂商 SDK 未找到或 AUTODRIVER_HAVE_* 未定义 | 装 SDK 后重新 cmake，确认日志 … enabled |
| 外置插件加载失败 | plugin_dir / AUTODRIVER_PLUGIN_DIR 不对 | 核对 .so 路径与依赖库 |
| 点云/图像丢帧 | 高带宽通道队列满 | 看 /diagnostics 的 dropped_samples，降分辨率或帧率 |
| 设备号漂移 | 重启后 /dev 节点变化 | 配 match 启用 udev 热插拔 |
| 底盘双实例抢控制 | autodriver 与 launch 同时跑 | 主 YAML 保持 chassis.enable: false |

---

### 小结 · 第 7 章复盘：生命周期与排障

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 设备启停可控 | enable / autostart + Attach/Detach 顺序 | 图 7-1 / 7-2 核对 |
| 异常路径可验证 | udev 热插拔 + GTest + 失败模式 | 图 7-3 / 7-4 与测试用例 |

**常见误解**

- × 把 enable 当成 autostart
- × 热插拔时直接重建整个 Manager

**验证判据**

- ✓ 按图 7-1 区分两个开关
- ✓ 按图 7-2 走完一次 AttachSensor
- ✓ 运行代码页 GTest 并对照图 7-4 失败模式

**本章总结**

生命周期管理的目标是可预期：配置开关决定初始状态，Attach/Detach 决定设备边界，热插拔与测试保证异常路径。

**遗留问题与待确认**

- 不同 udev 规则在目标机上的匹配条件需按设备确认，待确认

---

## 全册复盘：下一步做什么？

- autodriver = 传感 HAL + 底盘 HAL + 手柄遥操，统一 YAML 配置 → 采集/执行 → Autolink
- 双域边界：SensorManager/SensorDriver 与 ChassisManager/ChassisDriver 同进程互不 include SDK
- 分层与 Registry：Module 固定、Driver 按厂商插拔，宏注册 + 别名，缺 SDK 返回 nullptr 不阻碍编译
- 数据流：热路径经 SampleSink/Publisher 双通道发布，对齐旁路可选，丢帧统计上报 /diagnostics
- 底盘：六概念、八通道、SafetyGate 在驱动之前五道裁决（时间戳、解锁、运动学、限幅、看门狗）；stub/jetauto/l1w 三种 backend 只换驱动不改通道
- 实机走 launch/DAG 多进程隔离，主 YAML 保持 chassis.enable: false；先 stub 联调再上硬件

学完本册后，按各章末的遗留问题与验证清单回到仓库复跑一遍。

---

## 附录

### A. 参考文档

- `docs/source/04_Running/10_chassis_hal.md`
- `autodriver/README.md`、`autodriver/chassis/README.md`
- `autodriver/docs/source/guide/architecture.md`、`backends.md`、`dataflow.md`、`lifecycle.md`、`configuration.md`、`quickstart.md`、`chassis.md`、`usage.md`、`testing.md`
- `autodriver/config/autodriver_hardware.yaml`、`autodriver/launch/`、`autodriver/dag/`

### B. 命令速查

~~~bash
export AUTODRIVER_PATH=$PWD/src/autonomy/autodriver
export AUTOLINK_LAUNCH_PATH=$AUTODRIVER_PATH/launch
export AUTOLINK_DAG_PATH=$AUTODRIVER_PATH/dag
export AUTOLINK_LIB_PATH=$PWD/build/autonomy/lib
export PATH=$PWD/build/autonomy/bin:$PATH
cmake --build build/autonomy -j"$(nproc)" --target autodriver autodriver_main autodriver_demo
autodriver -n
autodriver
autodriver --pair-joy
autolink launch start l1w.launch
autolink launch start jetauto.launch
mainboard -d $AUTOLINK_DAG_PATH/chassis_l1w.dag
autolink channel echo /robot_state
autolink channel echo /odom
~~~

---

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

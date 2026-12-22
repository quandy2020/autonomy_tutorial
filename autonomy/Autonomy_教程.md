# Autonomy 系统教程

> 系统概览 · 安装构建 · 框架设计 · 运行部署 · 故障排查

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/src/autonomy |
| 参考文档 | docs/source/01_Instructions、02_Installation、04_Running、05_Framework |
| 前置知识 | CMake、Linux 命令行、C++ 基础 |
| 建议学时 | 3 小时 |

## 导读

这是给「第一次在这台机器上把 Autonomy 跑起来」的人写的：先选最小预设验证工具链，再交付构建、注入环境、起最小栈、四层验证；装不上、起不来、行为不对三类问题各有固定归位路径。读到任何一步卡住，都能在第 7 章找到对应的命令与判据，而不是靠猜。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

## 目录

1. [第 1 章 认识 Autonomy](#第-1-章-认识-autonomy)
2. [第 2 章 安装与依赖](#第-2-章-安装与依赖)
3. [第 3 章 构建与仓库](#第-3-章-构建与仓库)
4. [第 4 章 框架设计](#第-4-章-框架设计)
5. [第 5 章 运行部署](#第-5-章-运行部署)
6. [第 6 章 环境与验证](#第-6-章-环境与验证)
7. [第 7 章 排障与 ROS 2](#第-7-章-排障与-ros-2)

### 图 0-1 · 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合](images/diag_au_sixq.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

导读图。左列：是什么——移动机器人整机栈：15 个业务域 + 7 个卫星包，五层 + 一条实时底座；解决什么问题——装不上、起不来、行为不对，各有固定归位路径，不靠猜；有什么好处——按域裁剪、单一前缀两次注入、3 个预设、四层验证。右列：给谁用——第一次跑通、交付构建、起整栈、接 ROS 2、值班排障；怎么用——cmake --preset autonomy-minimal → 构建 → source → autolink launch start；和谁配合——autolink 通道与 launch、automsgs 消息、autoviz 看、autodriver / autosim。右侧标出展开章节；先看总图，再按章深入。

### 图 0-2 · 是什么：移动机器人整机栈，五层 + 一条实时底座

![是什么：移动机器人整机栈，五层 + 一条实时底座](images/diag_au_what.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

链路：应用层（task / navigator 把业务目标拆成导航请求） → 核心层（localization · map · planning control · perception） → 框架层（Server · 插件 · 配置五道闸 模块六步装配） → 驱动 / 仿真（autodriver 硬件 autosim 仿真同构） → 实时底座（Autolink 通道 + automsgs 全部数据流唯一入口）。五条特征：按域裁剪——15 个业务域，AUTONOMY_BUILD_MODULES 只编要用的；单一前缀——依赖全装一个前缀，两次注入，可整体打包 / 替换 / 删除；三个预设——autonomy-minimal / release / debug，开关矩阵清晰；配置五道闸——显式路径 → 环境变量 → 安装树 → 默认值，逐级回退；四层验证——进程 → 通道 → 频率 → 行为，答否即停。关键数字：15 个业务域——底座与状态 7 个 · 业务与对外 8 个；9 个进程——系统级启动文件的九个模块，按顺序起；3 个 CMake 预设——autonomy-minimal · release · debug。边界：autonomy 管算法与编排；通道、消息、可视化、硬件、仿真分别由卫星包承担。

### 图 0-3 · 解决什么问题：六个现场，每个坑对应一条机制

![解决什么问题：六个现场，每个坑对应一条机制](images/diag_au_pain.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

六组对应：装不上：依赖版本冲突、apt 与源码混装 —— 单一前缀 + 四层安装 + 两次注入，得到「find_package 可预测，可整体回滚」；构建慢，不知道编了什么 —— 3 个 CMake 预设 + 两层开关 + 按域裁剪，得到「最小预设先验证工具链」；起不来：9 个进程谁先谁后 —— 系统级启动文件 + 三条主链在规划处汇合，得到「按阶段定位失败特征」；行为不对：不知道看哪里 —— 四个观测点：进程 → 通道 → 频率 → 行为，得到「答否即停，四步归位」；新 shell 环境不对 —— setup_environment.bash 按自身路径定位仓库，得到「which autonomy.planning 指向产物」；要接 ROS 2 —— 三条路径：离线转换 / 跨主机 RTPS / 运行期桥接，得到「按场景对号，代价明确」。共同机制：装不上、起不来、行为不对，都能按阶段归位到某一层，而不是靠猜。

### 图 0-4 · 有什么好处：六条收益与代价

![有什么好处：六条收益与代价](images/diag_au_benefit.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

六条收益：按域裁剪——15 个业务域，AUTONOMY_BUILD_MODULES 只编要用的；单一前缀——依赖全装一个前缀，两次注入，可整体打包 / 替换 / 删除；三个预设——autonomy-minimal / release / debug，开关矩阵清晰；配置五道闸——显式路径 → 环境变量 → 安装树 → 默认值，逐级回退；四层验证——进程 → 通道 → 频率 → 行为，答否即停；ROS 2 三条路——离线转换 / 跨主机 RTPS / 运行期桥接。代价：单一前缀要求所有依赖装在同一处；跨层直连会制造不可回滚的混合状态。

### 图 0-5 · 给谁用：六类角色，各看各的一张图

![给谁用：六类角色，各看各的一张图](images/diag_au_who.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

六类角色与第一站：第一次跑通（cmake --preset autonomy-minimal，先验证工具链，第 2、3、5 章）；交付构建（cmake --preset release && cmake --build --preset release，第 3 章）；起整栈（autolink launch start autonomy.launch，第 5 章）；新 shell 环境（source scripts/setup_environment.bash，第 3、6 章）；接 ROS 2（三条路径选一条，第 7 章）；值班排障（五条命令定位安装阶段，四步定位运行，第 7 章）。判断自己属于哪类：看你现在手头是「第一次跑通」「交付构建」「起整栈」还是「排障」。

### 图 0-6 · 怎么用：四件事，四条路径

![怎么用：四件事，四条路径](images/diag_au_how.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

四条路径（入口 → 通过判据）：1 第一次跑通——最小预设验证工具链，入口 cmake --preset autonomy-minimal / cmake --build --preset autonomy-minimal，通过判据「autonomy.planning 起得来」；2 交付构建——release 预设全量构建，入口 cmake --preset release / cmake --build --preset release，通过判据「产物在 build/release」；3 起整栈——加载环境，启动系统级 launch，入口 source scripts/setup_environment.bash / autolink launch start autonomy.launch，通过判据「autolink node list 有节点」；4 验证与排障——四层验证 + 五条命令定位，入口 autolink channel hz <通道> / 五条命令定位安装阶段，通过判据「归位到某一层」。所有路径的前提：先 source scripts/setup_environment.bash，再敲命令。

### 图 0-7 · 和谁配合：上下游都是标准接口

![和谁配合：上下游都是标准接口](images/diag_au_integ.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

配合关系：autolink 给它「通道、launch、节点管理」，收它「通道注册与数据流」；automsgs 给它「消息类型（通道上传输的 IDL）」，收它「按类型收发」；autoviz 给它「通道数据可视化」，收它「显示项订阅」；autodriver 给它「传感与底盘 HAL」，收它「控制指令下行」；autosim 给它「仿真世界与传感器」，收它「/cmd_vel 与配置」。要点：15 个业务域在核心，通道与消息在底座，可视化 / 硬件 / 仿真在卫星包。

### 图 0-8 · 使用者导航：按你要做的事找章节

![使用者导航：按你要做的事找章节](images/diag_au_nav.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。第一次把仓库跑起来 → 第 2、3、5 章 → cmake --preset autonomy-minimal → autonomy.planning 起得来；交付构建 → 第 3 章 → cmake --preset release && cmake --build --preset release → 产物在 build/release；新开 shell 环境不对 → 第 3、6 章 → source scripts/setup_environment.bash → which autonomy.planning 指向产物；启动整栈 → 第 5 章 → autolink launch start autonomy.launch → autolink node list 有节点；装不上 / 起不来 / 行为不对 → 第 7 章 → 五条命令定位安装阶段 → 归位到某一层；接 ROS 2 → 第 7 章 → 三条路径选一条 → 按场景对号。第一次用按从上往下走（第 2 章最小预设）；已经在用，直接按任务跳章。

---

## 第 1 章 认识 Autonomy

*这套系统用什么结构换取量产能力*

一句话概括 autonomy 的设计取向：把 ROS 2 生态里「能用的东西」按量产需要重新实现一遍，保留概念，去掉运行时依赖。

### 图 1-1 · 移动机器人整机的四类问题

![移动机器人整机的四类问题](images/diag_au_1_1.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：任何一类缺失都会导致「演示能跑、量产不能上」。

**图中要点**：

| 问题 | 典型故障 | 本栈的解法 |
|---|---|---|
| 实时性 | 感知与控制在同一进程抢 CPU，控制周期抖动 | 域拆进程，通道可跨进程，周期任务独立调度 |
| 可裁剪 | 上车镜像 4 GB，一半是没用到的模块 | 域级编译开关，默认只编核心域 |
| 可诊断 | 出问题只能看一个大日志 | 每域独立日志与指标，通道有录制回放 |
| 可移植 | x86 调通，ARM 板端编不过 | 纯 C++20 + 少量可选第三方，x86/ARM 同一套构建 |

### 图 1-2 · Autonomy 全景架构：Ecosystem / Application / Autonomy Core / Platform / Hardware

![Autonomy 全景架构：Ecosystem / Application / Autonomy Core / Platform / Hardware](images/autonomy_architecture.png)

*图源：docs/index.rst 首页架构图（docs/assets/autonomy_architecture.png）*

五层自上而下：Ecosystem（AutoSim、Data、Training、Docker、Ansible Deployment）负责开发与运维；Application（Task API、Bridge gRPC :5005、Visualization、Tools）承接任务意图；Autonomy Core 分两段——Task Orchestration · Behavior Tree（Navigation、Tracking、Mapping、Teleop、Charging、Scheduling）与 Robot Capabilities（Perception、Localization、Map、Planning、Control、Prediction、Audio）；Platform 是 Autolink RT 底座（Node · Channel · Service · Action，进程内 / 共享内存 / RTPS，配 AutoMsgs 与 Linux x86_64 / ARM64）；Hardware 层是 AutoDriver（Camera、LiDAR、Radar、GPS、CAN Bus）与 Hardware Interface、Robot Hardware。图中 Prediction 用虚线框——接口已定义、流水线尚未实现，是「接口不等于能力」的具体例子；层间不直接调用，只经通道交互。

### 图 1-3 · 业务域（一）：底座与状态

![业务域（一）：底座与状态](images/diag_au_1_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：业务域位于 autonomy/<domain>，共十五个。每个域至少产出一个库 autonomy_<domain>。

**图中要点**：

| 域 | 职责 | 关键接口 |
|---|---|---|
| common | 数学、日志、配置、时间，全仓库基础库 | 全仓库基础库 |
| transform | TF 树与坐标查询 | transform::Buffer |
| vehicle | 底盘抽象与运动学模型 | 差速/阿克曼接口 |
| map | 栅格、代价地图、ESDF、语义层 | Costmap2D、GridMap |
| localization | 激光/视觉 SLAM，位姿输出 | map → odom 变换、Odometry |
| sensor | IMU、激光、里程计、点云的数据契约与拼装 | ImuData、CollatorInterface |
| prediction | 动态障碍物轨迹预测 | PredictionInterface、motion_model |

### 图 1-4 · 业务域（二）：业务与对外

![业务域（二）：业务与对外](images/diag_au_1_4.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：需要独立运行的域再加一个可执行文件 autonomy.<domain>。

**图中要点**：

| 域 | 职责 | 关键接口 |
|---|---|---|
| planning | 全局规划、局部规划、路径优化 | Plan、Trajectory |
| control | 路径跟随、速度指令 | cmd_vel、控制器插件 |
| perception | 检测、分割、点云处理 | Detection、Segmentation |
| task | 导航、回充、巡检、探索等业务目标 | 任务状态机 |
| system | 进程编排、日志、健康检查、OTA | 启动文件、监控 |
| bridge | gRPC 对外接口 | *_service.proto |
| audio | 语音唤醒与播报 | 音频事件 |
| tools | 数据集、评估、回放（Python 包） | 不进 CMake 构建图 |

### 图 1-5 · 七个卫星包

![七个卫星包](images/diag_au_1_5.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：automsgs 与 autolink 恒定嵌入；autodriver、automanip 默认嵌入；autoviz 受 BUILD_AUTOVIZ 控制。

**图中要点**：

| 包 | 作用 | 与核心的关系 |
|---|---|---|
| automsgs | protobuf 消息与 RPC 定义 | 被所有域依赖 |
| autolink | IPC 运行时与命令行 | 被所有域依赖 |
| autoviz | 可视化，替代 RViz | 订阅通道，不参与控制回路 |
| autosim | Habitat / Isaac 仿真 | 生产与真机同构的数据 |
| automanip | 机械臂、四足、人形参考实现 | 复用消息与通信 |
| autodriver | 底盘、雷达、相机驱动 | 生产传感器数据 |
| autoloop | 数据闭环与录制 | 消费通道，产出数据集 |

### 图 1-6 · 十五个目录与三种产物形态

![十五个目录与三种产物形态](images/fig_domains.png)

*图源：docs/source/01_Instructions/images/fig_domains.png*

十五个业务域按三段底色分组（底座与坐标、行走与理解、业务与对外），每张卡片第三行写产物形态：只有标「库 + 进程」的域才会在 build/<preset>/bin 里出现可执行文件；map、sensor、prediction 只出库，由别的进程加载。tools 是唯一没有 CMakeLists.txt 的目录，所以没有 AUTONOMY_BUILD_TOOLS 开关——14 个域各有一个 AUTONOMY_BUILD_<DOMAIN>，全部缺省 ON。看图时先判断产物形态，再去查对应的编译开关与产物路径，比按目录名猜更可靠。

### 图 1-7 · 四个关键概念

![四个关键概念](images/diag_au_1_7.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：任何一段坐标系缺失，规划都会失败。通道名字决定身份，类型只是声明，写错不会阻止绑定，只会让读端解析失败。

**图中要点**：

- 域（domain）是编译与部署的最小单位：一个域对外只暴露一组头文件与一个可执行文件，裁剪时按域开关，不按文件。
- 通道（channel）是数据流的唯一入口：写端与读端按同一个名字接入；同进程走 INTRA（传句柄不拷贝），跨进程走共享内存（一次拷贝），跨主机才启用 RTPS。
- 任务（task）是业务语义，不是算法：「去 B 点」「回充电桩」「巡检一圈」最终都变成一次或多次规划请求，由导航编排层拆解。
- 坐标系是跨域契约：map → odom → base_link → <sensor> 链条上，定位负责前两段，载具负责第三段，传感器驱动负责最后一段。

### 图 1-8 · 部署视角的四层

![部署视角的四层](images/diag_au_1_8.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：层与层之间只有两种接口：channel 传数据，gRPC 传命令。不存在共享内存裸指针、全局单例、直接函数调用跨域这第三种隐式耦合。

**图中步骤**：

1. **云服务** — 任务下发、地图管理、数据回流；经 gRPC 对接。
2. **应用进程** — task / navigator，把业务目标拆成导航请求。
3. **核心进程** — localization · map · planning · control · perception。
4. **硬件层** — autodriver（底盘、雷达、相机）· autosim（仿真同构）。

### 图 1-9 · 五步最小闭环与每步的验收物

![五步最小闭环与每步的验收物](images/fig_quickstart_steps.png)

*图源：docs/source/01_Instructions/images/fig_quickstart_steps.png*

五步最小闭环：选编译范围 → 构建 → 加载环境 → 启动 → 验证，前一步的验收物没出现就不要进入下一步。首次接触仓库先用 autonomy-minimal 预设（只含 common、transform、vehicle、map 等基础域，约 3–6 分钟），它验证编译器、protobuf 与链接是否正常，又不会因视觉依赖失败卡住；期望末尾出现 Built target autonomy_transform 这类库目标名且没有 error:。release 约 10–20 分钟，jdr-board 依板卡而定。右侧列出五种常见卡点的第一现场，比逐个翻日志快。

### 图 1-10 · 与 Nav2 的对照

![与 Nav2 的对照](images/diag_au_1_10.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：概念对齐，实现不同。对齐是为了让熟悉 Nav2 的人能迁移，不同是为了量产。

**图中要点**：

| 维度 | Nav2 | autonomy | 差异原因 |
|---|---|---|---|
| 进程模型 | 每节点一进程，可组合 | 每域一进程，域内多线程 | 减少进程数，降低调度开销 |
| 通信 | DDS（Fast DDS / Cyclone） | autolink（INTRA / SHM / RTPS） | 跨机发现默认关闭，小消息延迟低一个量级 |
| 消息 | ROS IDL，.msg | protobuf，.proto | 跨语言、向前兼容、gRPC 复用 |
| 行为树 | BehaviorTree.CPP | Navigator 行为树 + 插件 | 行为树可配置，节点可插拔 |
| 可视化 | RViz2 | autoviz | 纯 C++，无 Qt/ROS 依赖冲突 |
| 仿真 | Gazebo | Habitat / Isaac | 大规模场景与照片级渲染 |
| 配置 | 参数 YAML，运行时可变 | 分层 YAML + proto 默认值 | 量产配置需可版本化、可审计 |

### 图 1-11 · 版本与兼容

![版本与兼容](images/diag_au_1_11.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：概览页只回答一个问题：这套系统用什么结构换取量产能力——域级裁剪控制体积、自研通道控制延迟、protobuf 控制接口演化成本。

**图中要点**：

| 项 | 值 | 说明 |
|---|---|---|
| 版本 | 0.4.0 | 见仓库根 version.json |
| 语言标准 | C++20 | 使用 concept、std::span、<format> |
| 许可 | Apache-2.0 | 商用可用，需保留声明 |
| 平台 | Linux x86_64 / ARM64 | 同一套 CMake，无平台宏分支 |
| 最低 CMake | 3.22 | 使用 preset 与 FILE_SET |

---

## 第 2 章 安装与依赖

*四层 + 单前缀 + 两次注入*

安装报错最麻烦的地方是报错位置不等于出错位置。按「层」而不是按「报错文字」归类，才能一次改对地方。

### 图 2-1 · 安装的四层结构

![安装的四层结构](images/diag_au_2_1.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：记住四层 + 单前缀 + 两次注入，任何安装报错都能归到某一层，而不是靠猜。

**图中要点**：

| 层 | 内容 | 被谁查找 | 出错症状 |
|---|---|---|---|
| 系统层 | apt：编译器、CMake 3.22.1、Ninja、基础库 | 编译期与运行期，走系统默认路径 | 编译器缺失、ninja 不在 PATH |
| 前缀层 | /usr/local：protobuf、gRPC、glog、gflags、Ceres、BehaviorTree.CPP | CMake，走 CMAKE_PREFIX_PATH 与 *Config.cmake | Could NOT find … |
| 工程层 | build/<preset>/lib 与 bin：本仓库的库、可执行文件、生成的 proto 代码 | 运行期，走 PATH 与 LD_LIBRARY_PATH | loading shared libraries |
| 会话层 | 当前 shell 的 PATH、LD_LIBRARY_PATH、AUTONOMY_* | 上述所有 | 新开终端失效、指向旧构建 |

### 图 2-2 · 安装的四层与两次注入

![安装的四层与两次注入](images/fig_install_layers.png)

*图源：docs/source/02_Installation/images/fig_install_layers.png*

安装模型：四层 + 单前缀 + 两次注入。系统层是 apt（编译器、CMake 3.22.1、Ninja、基础库）；前缀层是 /usr/local 下的 protobuf、gRPC、glog、gflags、Ceres、BehaviorTree.CPP，被 CMake 通过 CMAKE_PREFIX_PATH 与 *Config.cmake 查找；工程层是 build/<preset>/lib 与 bin；会话层是当前 shell 的 PATH、LD_LIBRARY_PATH、AUTONOMY_*。层间只通过标准查找路径发现下层，不直接引用绝对路径。两次注入：依赖装完后用 preset 的 CMAKE_PREFIX_PATH 做前缀注入，构建完成后用 setup_environment.bash 或安装树 setup.bash 做产物注入（幂等，已存在的目录不会重复前置）。

### 图 2-3 · 为什么必须单一前缀

![为什么必须单一前缀](images/diag_au_2_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：本仓库要求 protobuf、gRPC、glog、gflags、Ceres、BehaviorTree.CPP 全部装在同一个前缀（默认 /usr/local）。

**三条理由**：

- ABI 一致：apt 版与源码版符号布局可能不同（如 glog 0.4 与 0.6）
- 查找顺序可预测：find_package 先看 CMAKE_PREFIX_PATH，再看系统路径
- 可回滚：单一前缀能整体打包、替换、删除

**违反后的表现**：

- 桌面链接成功、目标机或运行期失败
- 选中哪个版本取决于调用方，而不取决于意图
- 分散在 ~/.local 与 /usr/local 时只能重装
- 依赖脚本因此强制清理 apt 冲突包，再从前缀编译

### 图 2-4 · 两次注入

![两次注入](images/diag_au_2_4.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：跨层直连（例如把某个源码目录塞进 LD_LIBRARY_PATH）会制造不可回滚的混合状态。

> 整个安装过程只有两次注入：前缀注入与产物注入。

前缀注入在依赖装完之后，载体是 preset 的 CMAKE_PREFIX_PATH；产物注入在构建完成之后，载体是 scripts/setup_environment.bash 或安装树的 setup.bash。

- 第二次注入是幂等的：已存在的目录不会被重复前置，重复 source 不会让 PATH 越写越长
- 产物布局：库在 build/<preset>/lib，可执行文件在 build/<preset>/bin，配置在 <prefix>/share/autonomy/<域>/conf

### 图 2-5 · 三条安装路径与四个阶段

![三条安装路径与四个阶段](images/fig_install_paths.png)

*图源：docs/source/02_Installation/images/fig_install_paths.png*

三条安装路径共用四个阶段：准备系统与工具链、安装依赖到单一前缀、构建工程、注入会话环境；差别只在谁来执行这几步（源码安装、板端交叉、容器 / Ansible 发布）。四个决策点：装在哪（单一前缀 /usr/local）、从哪来（源码还是制品包）、怎么编（原生还是交叉）、怎么验（依赖自检 → 构建验收 → 环境注入 → 运行期 ldd）。跨层直连——例如把某个源码目录塞进 LD_LIBRARY_PATH——会制造不可回滚的混合状态，是后续「换台机器就坏」的根因。

### 图 2-6 · 依赖安装脚本的参数

![依赖安装脚本的参数](images/diag_au_2_6.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：先看清单，再执行；中途失败后从中断处继续。

**图中要点**：

| 参数 | 默认 | 作用 | 调错的后果 |
|---|---|---|---|
| --profile {full,board} | 按主机推断 | 选依赖集合 | 板端选 full 会白装 ogre/assimp |
| --prefix | /usr/local | 源码装前缀 | 换 ~/.local 会形成两套依赖 |
| --skip-installed | 关 | 跳过已有产物 | 仍会强制重跑 5 个 ABI 关键库 |
| --force-thirdparty | 关 | 全部重建，忽略 skip | 构建时间显著拉长 |
| --apt-only / --thirdparty-only | 关 | 只做其中一段 | 缺另一段时编不过 |
| --no-purge-conflicts | 关 | 不清理 apt 冲突包 | 极易出现双 glog |
| --resume-from <script> | 无 | 从某脚本继续 | 脚本名写错直接失败 |
| --list / --dry-run | 关 | 只打印清单 / 只打印命令 | — |

### 图 2-7 · 六步安装与每步的产物

![六步安装与每步的产物](images/fig_install_steps.png)

*图源：docs/source/02_Installation/images/fig_install_steps.png*

六步安装，每一步都有可观测产物：工具链与系统包 → install_dependencies.py（先 purge 冲突 apt 包，再从 /usr/local 源码装五个 ABI 关键库）→ 构建（autonomy-minimal / release / jdr-board）→ 安装到前缀 → source 环境脚本 → 按四层验证。判据：/usr/local/lib/cmake 非空、build/<preset>/lib 有 autonomy_*、which autonomy.planning 指向当前构建、ldd 里 not found 计数为 0。任何一步产物缺失都不要往下走，否则错误会被推迟到运行期才暴露。

### 依赖安装与自检

```bash
python3 scripts/install_dependencies.py --profile board --list
python3 scripts/install_dependencies.py --profile board --dry-run
python3 scripts/install_dependencies.py --profile board

# 桌面上要可视化时
python3 scripts/install_dependencies.py --profile full --skip-installed

# 中途失败后从中断处继续
python3 scripts/install_dependencies.py --profile full --thirdparty-only \
  --resume-from install_ceres_solver.sh

# 确认 /usr/local 里只有一份 glog
ls /usr/local/lib/cmake/glog 2>/dev/null && dpkg -l | grep -c 'libgoogle-glog' || true
```

**要点**

- board 与 full 两档 profile 的差别只在 assimp / ogre
- 五个 ABI 关键库始终强制重跑：gtest、glog、gflags、protobuf、grpc
- 第二条命令输出 0 才是干净状态
- apt 阶段会 purge 14 个冲突包：glog、gflags、ceres、protobuf、gRPC 等

purge 的理由：这些 apt 包把同名头文件放进 /usr/include，与 /usr/local 下源码装的版本形成两个实例。

### 图 2-8 · 依赖的三层与强制重跑

![依赖的三层与强制重跑](images/diag_au_2_8.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：顺序 L1→L2，L2 之前必须 purge 14 个 apt 包，否则同一库两个实例。

**图中要点**：

| 类别 | 脚本 | 原因 |
|---|---|---|
| 总是重跑 | gtest、glog、gflags、protobuf、grpc | 这五个决定 ABI，必须确认是源码装的那一份 |
| 可跳过 | opencv、gperftools、ipopt | 体积大或可用发行版包替代 |
| vendored | 随源码提供 | 不经过安装脚本 |

### 图 2-9 · 依赖分三层：apt 系统包、源码第三方库、随仓库构建的组件

![依赖分三层：apt 系统包、源码第三方库、随仓库构建的组件](images/fig_dep_layers.png)

*图源：docs/source/02_Installation/images/fig_dep_layers.png*

依赖分三层：L1 是 apt 系统包（编译器、CMake、Ninja、基础库）；L2 是源码第三方库（protobuf、gRPC、glog、gflags、Ceres、BehaviorTree.CPP、OpenCV 等装到 /usr/local）；L3 是随仓库提供的 vendored 组件，不经过安装脚本。L2 之前必须 purge 14 个与源码装冲突的 apt 包（glog、gflags、ceres、protobuf、gRPC 等的开发包），否则 /usr/include 与 /usr/local 下同名头文件形成两个实例，表现为桌面链接成功、目标机或运行期失败。可跳过的重装项：opencv、gperftools、ipopt；强制重跑的五个 ABI 库：gtest、glog、gflags、protobuf、grpc。

---

## 第 3 章 构建与仓库

*东西在哪、开关叫什么、产物长什么样、怎么加东西*

名字这一项尤其容易错——库名、别名、可执行名是三套不同的写法。

### 图 3-1 · 顶层八个平级目录

![顶层八个平级目录](images/diag_au_3_1.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：读代码的顺序建议 autonomy/common → automsgs/proto → autolink → 你负责的域。

**图中要点**：

| 包 | 内容 | 何时参与构建 |
|---|---|---|
| automsgs | protobuf 消息与 RPC | 恒定嵌入 |
| autolink | IPC 运行时与 CLI | 恒定嵌入 |
| autodriver | 底盘与传感器 HAL | 恒定嵌入 |
| automanip | 机械臂 / 足式参考实现 | 默认嵌入 |
| autoviz | Qt6 + Ogre 可视化 | BUILD_AUTOVIZ 控制 |
| autosim | Habitat / Isaac 仿真（Python） | 独立运行，不在 CMake 域图内 |
| autoloop | 数据闭环与录制 | 随启动文件使用 |
| ansible | 部署编排与交叉发布 | 独立工具链 |

### 图 3-2 · 仓库顶层八个目录，以及由根 CMakeLists 纳入构建的五个

![仓库顶层八个目录，以及由根 CMakeLists 纳入构建的五个](images/fig_repo_map.png)

*图源：docs/source/01_Instructions/images/fig_repo_map.png*

顶层八个平级目录中，五个由根 CMakeLists.txt 纳入构建：automsgs / autolink 由 autonomy_embed_siblings() 恒定嵌入；autodriver / automanip 随 autonomy_add_companions() 默认加入；autoviz 受 BUILD_AUTOVIZ 控制。autosim（Python）、autoloop、ansible 独立运行，不在 CMake 域图内。支撑目录另有 autonomy/（15 个域）、cmake/、docker/、scripts/、docs/、benchmark/。读代码顺序建议 autonomy/common → automsgs/proto → autolink → 你负责的域：前三个定义了公共工具、数据结构与传输方式。

### 图 3-3 · 三个 CMake 预设

![三个 CMake 预设](images/diag_au_3_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：预设不是便捷脚本，而是团队对「一套完整构建」的定义。

**图中要点**：

| 预设 | 构建目录 | 类型 | 关键差异 |
|---|---|---|---|
| autonomy-minimal | build/autonomy-minimal | Debug | 只开 COMMON/TRANSFORM/VEHICLE，其余 11 个域 OFF；BUILD_TEST=ON |
| release | build/release | Release | 域开关继承默认（全开），BUILD_AUTOVIZ=OFF |
| jdr-board | build/jdr-board | Release | CMAKE_TOOLCHAIN_FILE=/opt/cross/toolchain.cmake |

### 图 3-4 · Autonomy 从源码到运行的五阶段总流程

![Autonomy 从源码到运行的五阶段总流程](images/diag_autonomy_flow.png)

*自制图：依据 docs/source/01_Instructions、02_Installation、04_Running 整理*

把 Autonomy 从源码跑到可用，可以按五个阶段推进，每阶段都有可验证的判据。① 选编译范围：第一次接触仓库先用 autonomy-minimal 验证工具链（只开 COMMON/TRANSFORM/VEHICLE，基础域约 3–6 分钟），交付用 release（约 10–20 分钟），也可以用 AUTONOMY_BUILD_MODULES 只编指定域。② 配置与构建：cmake --preset release，然后 cmake --build --preset release -j$(nproc)，产物在 build/release/bin 与 lib；预设里没有 CMAKE_INSTALL_PREFIX，安装路径由 cmake --install --prefix 决定。③ 注入环境：预设构建的产物在 build/release，而 setup_environment.bash 默认找 build，所以要显式 export AUTONOMY_BUILD_DIR=$PWD/build/release，再 source scripts/setup_environment.bash，并 export AUTOLINK_LAUNCH_PATH=$PWD/autonomy/system/launch。④ 启动最小栈：仓库根作为工作目录，先 mkdir -p data/maps，再 autolink launch start autonomy/system/launch/autonomy.launch。⑤ 四层验证：进程看 autolink doctor 与 node list，通道看 channel info /cmd_vel，频率看 channel hz /cmd_vel（落在配置的 80%–120%），闭环发 /goal_pose 看 /plan 与 /cmd_vel。最小闭环判据是 autonomy.planning 进程存活、/cmd_vel 有写者有读者、频率在区间内、doctor 无异常；故障按层归位：装不上查安装四层，起不来用五条命令，行为不对分进程 / 数据 / 行为 / 资源四类，大包失败先查 df -h /dev/shm。

### 图 3-5 · 3 个预设的开关矩阵

![3 个预设的开关矩阵](images/fig_build_presets.png)

*图源：docs/source/02_Installation/images/fig_build_presets.png*

三个预设的开关矩阵：autonomy-minimal 是 Debug，只开 COMMON / TRANSFORM / VEHICLE，其余 11 个域 OFF，BUILD_TEST=ON，用来验证工具链与契约；release 是 Release，域开关继承默认（全开），BUILD_AUTOVIZ=OFF，用来做上车镜像；jdr-board 是 Release，指定 CMAKE_TOOLCHAIN_FILE=/opt/cross/toolchain.cmake，用于板端交叉。三者都用 Ninja，且预设里没有 CMAKE_INSTALL_PREFIX——安装路径由 cmake --install --prefix 决定。预设不是便捷脚本，而是团队对「一套完整构建」的定义。

### 构建与加载环境

```bash
# 第一次接触仓库：先用最小预设验证工具链
cmake --preset autonomy-minimal
cmake --build --preset autonomy-minimal -j"$(nproc)"

# 交付构建
cmake --preset release
cmake --build --preset release -j"$(nproc)"

# 只编指定域
./autonomy.sh build --cmake -m planning,control,localization

# 源码树内编译：每次新开 shell 都要 source（幂等）
export AUTONOMY_BUILD_DIR="$PWD/build/release"
source scripts/setup_environment.bash

# 安装到前缀后
./autonomy.sh install --cmake --prefix "$PWD/install"
source install/share/autonomy/setup.bash
```

**要点**

- 构建日志打印的是库目标名（下划线），不是二进制名
- 期望末尾出现 Built target autonomy_transform 等且没有 error:
- 验证：which autonomy.planning 应指向产物目录
- 启动文件要求仓库根作为工作目录，并要求 data/maps 存在

第一次接触仓库先跑 autonomy-minimal：验证编译器、protobuf 与链接是否正常，又不至于因视觉依赖失败而卡住。

### 图 3-6 · 两层编译开关

![两层编译开关](images/diag_au_3_6.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：两层正交：关可视化不影响规划，关规划则依赖它的任务域无法配置。

**图中要点**：

| 层 | 前缀 | 例子 | 谁声明 |
|---|---|---|---|
| 业务域 | AUTONOMY_BUILD_<MOD> | AUTONOMY_BUILD_PLANNING | autonomy_modules() 按目录 GLOB 生成 |
| 产品与能力 | BUILD_* | BUILD_GRPC、BUILD_AUTOVIZ | 根 CMakeLists.txt 里 option() 显式声明 |

### 图 3-7 · 六个周边开关

![六个周边开关](images/diag_au_3_7.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：写错前缀（例如 BUILD_PLANNING）不会报错，只会被 CMake 列进未使用的变量。

**图中要点**：

| 开关 | 作用 | 默认 |
|---|---|---|
| BUILD_GRPC | gRPC 与桥接进程 | ON |
| BUILD_AUTOVIZ | 可视化 | ON |
| BUILD_TOOLS | 工具目标 | ON |
| BUILD_TEST | 单元测试 | OFF |
| BUILD_DOCS | Sphinx 文档 | OFF |
| BUILD_PROMETHEUS | 指标上报 | OFF |

### 图 3-8 · 根 CMakeLists 的八步配置

![根 CMakeLists 的八步配置](images/diag_au_3_8.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：第 4 步是 QUIT：第一个缺依赖就停，而不是继续配置到 80% 再报一堆错。这也是「配环境失败时日志只有一行」的正常原因。

**图中步骤**：

1. **find_package** — find_package(autocmake CONFIG QUIET)，找不到就用仓库内 ./autocmake。
2. **autonomy_modules()** — GLOB autonomy/*/CMakeLists.txt，生成 AUTONOMY_BUILD_<MOD>。
3. **embed_siblings()** — add_subdirectory(automsgs/autolink) 并写 stub *Config.cmake。
4. **autocmake_build(QUIT)** — 逐个 find_package 硬依赖，任一 REQUIRED 缺失即中止。
5. **add_proto()** — 域内 .proto 汇总成 autonomy_proto。
6. **add_domains()** — 逐域 add_subdirectory，产出 autonomy::autonomy。
7. **add_companions()** — 兄弟包（autoviz/automanip 等）在域之后编。
8. **install_headers()** — autocmake_package() 装头文件、写 Config。

### 图 3-9 · 三套命名不要混

![三套命名不要混](images/diag_au_3_9.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：三者对不上时先去 autonomy/<domain>/CMakeLists.txt 看 autocmake_library 的第一个参数。

**图中要点**：

| 形态 | 写法 | 示例 |
|---|---|---|
| CMake 目标 | autonomy_<domain> | autonomy_planning |
| CMake 别名 | autonomy::<domain> | autonomy::planning |
| 可执行文件 | autonomy.<domain> | autonomy.planning |

### 图 3-10 · 域依赖链：单向、显式、不可顺手 include

![域依赖链：单向、显式、不可顺手 include](images/diag_au_3_10.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：改一个域要重编多少，取决于谁链接了它：改 common 几乎全网重编；改 control 只影响 task 与最终二进制。

**图中步骤**：

1. **common** — 数学、日志、配置、时间，依赖面最大。
2. **transform** — 依赖 common，提供 TF 树与坐标查询。
3. **vehicle** — 依赖 transform，提供底盘抽象与运动学模型。
4. **map → localization** — map 依赖 transform；localization 依赖 map。
5. **planning → control → task** — 规划、控制、任务依次单向依赖。
6. **sensor → perception → prediction** — 感知链独立于导航链，在规划处汇合。

### 图 3-11 · 只编一部分：AUTONOMY_BUILD_MODULES

![只编一部分：AUTONOMY_BUILD_MODULES](images/diag_au_3_11.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：AUTONOMY_BUILD_MODULES 是 CMake 缓存变量，与 package.xml 的 build_depend 不是同一层。

**图中要点**：

- 给出项目或域列表，配置阶段直接裁剪：cmake -S . -B build/partial -GNinja -DAUTONOMY_BUILD_MODULES="autonomy/map;autonomy/planning"
- 或走脚本（autocmake 包级选择）：scripts/build_autonomy_autocmake.sh select automsgs autolink autonomy
- 裁剪时走 cmake/SelectModules.cmake 的 autonomy_resolve_modules()，打印 Selected projects 与 autonomy domains
- 如果列表为空，autonomy_add_companions() 直接返回——构建成功但产物为空

### 图 3-12 · 构建失败模式

![构建失败模式](images/diag_au_3_12.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：map 是库不是进程，prediction 只有接口，autosim 是 Python 包不进 CMake 域图——这三点是与目录直觉最容易冲突的地方。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| -DBUILD_PLANNING=OFF 无效 | 域开关前缀是 AUTONOMY_BUILD_ | 改用 AUTONOMY_BUILD_PLANNING |
| 找不到 autonomy::planning | 该域未编或用错别名 | 查 ALIAS 行与开关 |
| 改 common 后编译很久 | 依赖面最大 | 属预期；用 ccache 或只编目标 |
| 新加目录没进构建 | 未在 autonomy/ 下且有 CMakeLists.txt | autonomy_modules() 按 GLOB 收集 |
| autosim 不在 CMake 目标里 | 它是 Python 包 | 用 autosim/scripts/run.py 启动 |
| 链接报 undefined reference to google::protobuf | 系统 protobuf 版本与仓库不一致 | 用 scripts/install_dependencies.py 装指定版本 |

### 图 3-13 · 两条要求链：左链断了 configure 失败，右链断了要到收发点云才报错

![两条要求链：左链断了 configure 失败，右链断了要到收发点云才报错](images/fig_req_chain.png)

*图源：docs/source/02_Installation/images/fig_req_chain.png*

两条要求链：左链（编译器、CMake、Ninja、系统库）断了在 configure 阶段就失败，报 Could NOT find …；右链（运行期依赖库、glog / gflags / protobuf / gRPC 的 ABI 一致）断了 configure 与链接都通过，要等到启动加载或收发点云才报错（error while loading shared libraries、undefined reference、段错误）。因此排障要按层：configure 报错查工具链与前缀层，运行期报错查 LD_LIBRARY_PATH 与库版本，并用 ldd 比对而不是猜。

---

## 第 4 章 框架设计

*让每个域进程用同一套骨架装配起来，算法只作为插件填进去*

依赖只向下：插件不知道 Server 存在，Server 不认识任何具体算法。这条约束是「换算法不改服务器」能成立的前提。

### 图 4-1 · 框架的五层划分

![框架的五层划分](images/diag_au_4_1.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：框架目标只有一个：让每个域进程用同一套骨架装配起来，算法只作为插件填进去。

**图中要点**：

| 层 | 关键内容 | 谁依赖它 |
|---|---|---|
| 公共工具 | cli_options、conf_loader、logging、time、endian | 所有层 |
| 基础设施 | autolink::Init、class_loader、plugin_manager | Server 层 |
| 适配层 | transform::Buffer、AutolinkTfListener、通道读写 | Server 与插件 |
| Server 层 | 各域 <Domain>Server | 进程 main |
| 插件层 | planner、controller、costmap layer、行为树节点 | 由 Server 装配 |

### 图 4-2 · 框架分层与关键文件

![框架分层与关键文件](images/fig_framework_layers.png)

*图源：docs/source/05_Framework/images/fig_framework_layers.png*

框架五层自下而上：公共工具（cli_options、conf_loader、logging、time、endian）→ 基础设施（autolink::Init、class_loader、plugin_manager）→ 适配层（transform::Buffer、AutolinkTfListener、通道读写）→ Server 层（各域 <Domain>Server）→ 插件层（planner、controller、costmap layer、行为树节点）。依赖只向下：插件不知道 Server 存在，Server 不认识具体算法——这是「换算法不改服务器」的前提。每个可执行模块都是「一个 Server + 它的插件」，main 几乎是同一份代码。

### 图 4-3 · 公共工具里的四件东西

![公共工具里的四件东西](images/diag_au_4_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：common/ 子目录（math、observation、navigation 等）另有十六个，其中八个真在链路里。

**图中要点**：

| 文件 | 提供 | 一处易错点 |
|---|---|---|
| common/cli_options.hpp | 五个进程级 flag 与 ParseOrExit | 解析失败走 std::_Exit，无收尾输出 |
| common/conf_loader.hpp | LoadModuleConf、ResolveModuleConfPath | 五道闸，先命中者生效 |
| common/logging.hpp | glog 封装（AINFO/AWARN/AERROR） | 首次初始化在 autolink::Init |
| common/time.hpp | common::Time（100 ns tick，UTS 纪元） | 与 proto 的 Unix 纪元差 719162 天 |

### 图 4-4 · 时间基的三次换算

![时间基的三次换算](images/fig_time_bases.png)

*图源：docs/source/05_Framework/images/fig_time_bases.png*

时间基的三次换算：传感器层与内部时钟用 common::Time（100 ns 一个 tick，UTS 纪元 0001-01-01）；消息层常用 sec + nanosec 的 proto 时间戳（Unix 纪元）；ROS 2 侧为 int32 sec + uint32 nanosec（与 ROS builtin_interfaces/Time 一致）。UTS 与 Unix 纪元相差 719162 天，内部 → 消息时必须减去偏移，用 TimeToNanoseconds 而不是手算——消息年龄出现 10^12 秒量级基本可以断定少减了 UTS 偏移或把纳秒当成了微秒。换算放在边界层，域内只用公共时间类型；二进制文件一律小端。

### 图 4-5 · 两个核心抽象：Server 与插件

![两个核心抽象：Server 与插件](images/diag_au_4_5.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：Server 与插件之间只有两件事：注册表（谁可用）与实例（用哪个）。

**Server 负责**：

- 读 Options、加载插件
- 建通道、暴露 action/service
- 持有代价地图等共享状态
- 注册表在构造后不可变
- GetPlanner(id) 返回共享实例

**插件负责**：

- 实现算法接口，接收输入返回输出
- 从 proto 选项读自己的参数
- 不负责配置解析与通道创建
- Initialize() 失败则模块拒绝启动
- 改名等于破坏配置兼容性

### 图 4-6 · 模块进程的六步装配

![模块进程的六步装配](images/diag_au_4_6.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：真实代码是先 autolink::Init 再读配置：因为 LoadModuleConf 的成功日志要经 glog 输出。顺序错了会看不到 load conf: 那行。

**图中步骤**：

1. **解析参数** — CLI::App + BindCommonOptions + ParseOrExit，参数错误直接退出。
2. **autolink::Init** — 节点基础设施 + glog 初始化；返回 false 即 EXIT_FAILURE。
3. **LoadModuleConf** — 五道闸找到并解析 pb.txt；未命中打印 conf not found 后退出。
4. **初始化 TF** — 静态外参注入 Buffer，AutolinkTfListener::Start 失败只告警。
5. **构造 Server** — std::make_shared<PlannerServer>(options)，插件、代价地图、action 全在构造期建好。
6. **等待退出** — autolink::WaitForShutdown() 后逆序释放。

### 图 4-7 · 模块装配顺序与接口面

![模块装配顺序与接口面](images/fig_module_assembly.png)

*图源：docs/source/05_Framework/images/fig_module_assembly.png*

模块装配六步与接口面：CLI 解析（CLI::App + BindCommonOptions + ParseOrExit）→ autolink::Init → LoadModuleConf → 静态 TF 注入 + AutolinkTfListener::Start（只告警）→ std::make_shared<Server>(options) → autolink::WaitForShutdown() 后逆序释放。第 4 步的容错是刻意的：TF 上游晚起时只打 map←base_link may be unavailable，进程仍能加载插件、暴露 service，便于单独排查；代价是「进程健康但算不出路径」，排查时要主动看这条 warning。第 5 步把插件注册表、代价地图、action server 全在构造期建好——配置错误在启动时暴露，构造成功后注册表不再变化。

### 图 4-8 · 深入：六步装配的失败行为与排查入口

![深入：六步装配的失败行为与排查入口](images/diag_au_4_8.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

骨架固定，每一步的失败形态不同；按步骤定位比看日志尾部更快

**图解读**：六步骨架固定：参数错误在步 1 退出；通信没起来在步 2；配置找不到在步 3（看 load conf 日志确认实际读到的文件）；TF 是只告警的步 4，所以「进程在、service 在、算不出路径」要主动看那条 warning；步 5 把所有风险集中在构造期，构造成功之后注册表不可变；步 6 逆序释放保证退出时先停输入再停输出。配置名兼容回退解释了另一个常见困惑：用 --conf=autonomy.pb.txt 启动 planning，日志里 load conf 打的却是 planning/conf/planner.pb.txt。

**图中要点**：

| 步 | 代码 | 失败行为 / 排查入口 |
|---|---|---|
| 1 | CLI::App + BindCommonOptions + ParseOrExit | 参数错误直接退出（std::_Exit，无收尾输出） |
| 2 | autolink::Init(argv[0]) | 返回 false 即 EXIT_FAILURE；查 AUTOLINK_IP / AUTOLINK_DOMAIN_ID 与运行环境 |
| 3 | LoadModuleConf(module, conf_file, &options) | 打印 conf not found 后退出；日志 load conf: <path> 才是最终读到的文件 |
| 4 | 静态 TF 注入 + AutolinkTfListener::Start | 只告警（map←base_link may be unavailable），进程继续——进程健康但算不出路径时先找它 |
| 5 | std::make_shared<Server>(options) | 构造失败即异常终止；registry is immutable after construction |
| 6 | autolink::WaitForShutdown() 后逆序释放 | —（优雅退出；OrderedShutdown 先停输入再停输出） |

### 图 4-9 · 配置查找的五道闸

![配置查找的五道闸](images/diag_au_4_9.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：传相对路径时当前工作目录会参与解析——这也是「本地能跑、服务里不行」的常见原因。

**图中要点**：

| 闸 | 条件 | 候选路径 |
|---|---|---|
| 1 | --conf 参数带 / | 按路径直接解析（CWD 参与解析） |
| 2 | AUTONOMY_CONFIG_DIR 非空 | <CONFIG_DIR>/<module>/<file> |
| 3 | — | <AUTONOMY_CONF_PATH 的每个根>/<module>/conf/<file> |
| 4 | 第 2 道未生效 | $HOME/.autonomy/config/<module>/<file> |
| 5 | — | 3 个根 × 2 种布局，共 6 个候选 |

### 图 4-10 · 配置查找顺序：从显式路径到默认值，逐级回退

![配置查找顺序：从显式路径到默认值，逐级回退](images/fig_conf_funnel.png)

*图源：docs/source/05_Framework/images/fig_conf_funnel.png*

配置查找是一道五级瀑布，任何一级命中即停：1) conf_file 是绝对路径或含 / → 以 AUTONOMY_CONF_PATH 解析（不再拼模块前缀，相对路径依赖 CWD）；2) AUTONOMY_CONFIG_DIR 非空 → <CONFIG_DIR>/<module>/<file>；3) <AUTONOMY_CONF_PATH 每个根>/<module>/conf/<file>；4) 第 2 道未生效时 → $HOME/.autonomy/config/<module>/<file>（与第 2 道互斥，防止用户目录旧配置覆盖现场配置）；5) 三个根 × 两种布局共 6 个候选（share/ 优先于源码目录）。三个根的 WorkRoot 还有三级退化：AUTONOMY_PATH → InstalledPrefix() → kLibraryInstallDir。确认实际读了哪份文件，只看日志 load conf: <path>；未命中日志会直接提示 set AUTONOMY_PATH or AUTONOMY_CONF_PATH。

### 图 4-11 · 深入：五道闸的命中条件与回退语义

![深入：五道闸的命中条件与回退语义](images/diag_au_4_11.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

「改了配置不生效」的答案永远是同一句：有另一份文件更靠前命中了

**图解读**：五道闸是显式的顺序，不靠一堆 if (exists) 的隐式约定：第 1 道只要参数带 / 就当路径解析，因此相对路径会被当前工作目录影响；第 2 道与第 4 道互斥，避免用户目录里的旧配置覆盖现场配置；第 5 道是 3 个根 × 2 种布局的 6 个候选，share/ 排在源码目录之前以保证安装产物优先。三个根的 WorkRoot 自己还有三级退化：环境变量 AUTONOMY_PATH → InstalledPrefix()（可执行文件所在的安装树）→ 编译期写入的 kLibraryInstallDir。确认实际命中哪份文件只看日志 load conf: <path>；未命中时日志为 conf not found: module=... file=... (set AUTONOMY_PATH or AUTONOMY_CONF_PATH)。接口有三个：LoadModuleConf 读 protobuf、ResolveModuleConfPath 只解析路径、ResolveModuleAsset 解析非 proto 资产。

**图中要点**：

| 顺序 | 命中条件 | 候选路径 | 回退 / 互斥语义 |
|---|---|---|---|
| 1 | conf_file 绝对路径或含 / | 以 AUTONOMY_CONF_PATH 解析该路径 | 带 / 就不再拼模块前缀；./a.pb.txt 依赖当前工作目录，服务 CWD 不是仓库根时「本地能跑、服务里不行」 |
| 2 | AUTONOMY_CONFIG_DIR 非空 | <CONFIG_DIR>/<module>/<file> | 现场覆盖优先级最高；命中即停 |
| 3 | — | <AUTONOMY_CONF_PATH 每个根>/<module>/conf/<file> | 多版本共存时显式设 AUTONOMY_PATH，避免命中编译期写入的旧路径 |
| 4 | 第 2 道未生效 | $HOME/.autonomy/config/<module>/<file> | 与第 2 道互斥：设了 CONFIG_DIR 就不读用户目录，防止旧配置悄悄覆盖现场配置 |
| 5 | — | 三个根 × 两种布局 = 6 个候选（share/autonomy 先于源码目录） | 根顺序：AutonomyWorkRoot() → kSourceDirectory → kLibraryInstallDir；WorkRoot 三级退化：AUTONOMY_PATH → InstalledPrefix() → kLibraryInstallDir |

### 图 4-12 · 三个根与两种布局

![三个根与两种布局](images/diag_au_4_12.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：ResolveModuleAsset 只是 ResolveModuleConfPath 的转发，行为树 XML、地图文件都按同一套顺序查找。

**图中要点**：

- 三个根：AutonomyWorkRoot()、kSourceDirectory、kLibraryInstallDir；AutonomyWorkRoot() 自己还有三级退化：AUTONOMY_PATH → InstalledPrefix() → 编译期目录。
- 两种布局：<root>/share/autonomy/<module>/<file> 与 <root>/autonomy/<module>/conf/<file>；share/ 排在源码目录之前，保证安装产物优先。
- AUTONOMY_CONFIG_DIR 与 AUTONOMY_CONF_PATH 的区别在层级：前者期望 <dir>/<module>/<file>，后者期望 <root>/<module>/conf/<file>。
- 要「绝对确定」的实验，直接用绝对路径 --conf=/tmp/myconf/control/controller.pb.txt，五道闸全部跳过。

### 图 4-13 · 插件系统的三条注册路径

![插件系统的三条注册路径](images/diag_au_4_13.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：宏只带两个参数：派生类与基类，没有名字参数。类名即插件名。

**图中要点**：

| 路径 | 机制 | 类名来源 |
|---|---|---|
| 进程内链接 | CLASS_LOADER_REGISTER_CLASS(Derived, Base) 静态注册 | 编译期写死 |
| 外部 .so + XML | PluginManager::LoadPlugin(xml) 读描述文件 | XML 里的 type 属性 |
| 索引文件 | FindPluginIndexAndLoad(dir) 按索引批量加载 | 索引里登记的库 |

### 图 4-14 · 三条注册路径与各自的类名来源，决定插件能否被找到

![三条注册路径与各自的类名来源，决定插件能否被找到](images/fig_plugin_paths.png)

*图源：docs/source/05_Framework/images/fig_plugin_paths.png*

插件能否被找到取决于三条注册路径与类名来源：宏注册（CLASS_LOADER_REGISTER_CLASS，文件尾静态初始化，宏没有名字参数）、PluginManager 显式注册、以及配置文件里的 plugin 条目（别名在 plugin_ids.hpp / plugin_registry.cpp）。三条路径最终都把「名字 → 类」写进同一张注册表，所以同一个插件用别名或类名都能查到，但错一处就表现为「进程起来了、功能永远返回失败」。四个阶段：注册（静态初始化，类名查不到）→ 加载（.so 路径错或 ABI 不匹配）→ 创建（构造抛异常，实例为空）→ 配置（Initialize() 失败，模块拒绝启动）。插件与主程序必须用同一套编译器与标准库构建。

### 插件注册与描述文件

```cpp
// 进程内注册（控制器示例）
CLASS_LOADER_REGISTER_CLASS(
    autonomy::control::controller::GracefulController,
    autonomy::control::controller::Controller);

<!-- 外部插件 XML：planning/conf/plugins/example_planner_plugin.xml -->
<library path="lib/libmy_planner_plugin.so">
  <class type="MyCustomPlanner"
         base_class="autonomy::planning::common::GlobalPlanner"/>
</library>

# 服务器配置里的写法：id:ClassName
controller_plugins: "graceful_controller:GracefulController"
controller_plugins: "mppi_controller:MppiController"
```

**要点**

- id 是配置与请求里引用它的名字，ClassName 传给 CreateInstance
- 同一份实现可以有多个实例名（不同参数）
- planner_plugins、controller_plugins、地图层 plugins 都遵循这套写法
- smoother_plugins 不参与加载

CreateInstance(name) 是三级瀑布：已加载则工厂创建；否则 CheckAndLoadPluginLibrary 成功再创建；两者都失败返回 nullptr。

### 图 4-15 · 插件四阶段与失败后果

![插件四阶段与失败后果](images/diag_au_4_15.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：返回 nullptr 时服务器不会崩，但依赖该实例的模块会初始化失败——节点起来了，但那个功能永远返回失败。

**图中要点**：

| 阶段 | 负责方 | 失败后果 |
|---|---|---|
| 注册 | 插件编译单元（静态初始化） | 类名查不到 |
| 加载 | PluginManager | .so 路径错、ABI 不匹配 |
| 创建 | 工厂 | 构造抛异常，实例为空 |
| 配置 | 实例自己 | Initialize() 失败，模块拒绝启动 |

### 图 4-16 · 传感器合流的三条规则

![传感器合流的三条规则](images/diag_au_4_16.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：阻塞的队列被记进 blocker_，通过 GetBlocker() 读出，是排查「数据停滞」的唯一有效线索。

**图中要点**：

- 里程计直通：AddSensorData 里 kOdometry 直接 Dispatch，不进队列——它是控制回路的输入，排队会引入一拍延迟。
- 其余按传感器分队列：每个 sensor_id 一条 BlockingQueue，先进先出。
- 每拍取各队列头部最早的一条：t* = min(head_time(q_k))，每取走一条重新比较，直到某一队列为空。
- 单队列内数据必须按时间递增，违反则 CHECK_LE 直接 abort（Non-sorted data on queue）；只有一条队列时直通，零开销。

### 图 4-17 · 多路传感器合流的派发规则，以及三条限幅约束

![多路传感器合流的派发规则，以及三条限幅约束](images/fig_sensor_merge.png)

*图源：docs/source/05_Framework/images/fig_sensor_merge.png*

多路传感器合流的三条规则与三条限幅约束：里程计直通——AddSensorData 里 kOdometry 直接 Dispatch，不进队列（它是控制回路的输入，排队会引入一拍延迟）；其余按 sensor_id 分一条 BlockingQueue 先进先出；每拍取各队列头部最早的一条 t* = min(head_time(q_k))，取走一条后重新比较，直到某一队列为空。单队列内时间必须递增，违反即 CHECK_LE abort（Non-sorted data on queue）；只有一条队列时直通零开销。阻塞的队列被记进 blocker_，通过 GetBlocker() 读出，是排查「数据停滞」的唯一有效线索。

### 图 4-18 · 载具限幅的三处细节

![载具限幅的三处细节](images/diag_au_4_18.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：VehicleInterface 只是模型侧抽象，硬件 HAL 在 autodriver/chassis，经 /cmd_vel 与 /odom 解耦。

**图中要点**：

- 前进与后退用两个不同上限：max_speed 与 max_reverse_speed，倒车通常更保守，用一个绝对值会放宽倒车。
- 每个上限 > 0 才生效：填 0 表示「不限」，不是「限制为 0」；要禁止倒车得在更上层拦。
- 角速度对称：clamp(ω_z, -ω_max, ω_max)，左右转向没有语义差别。
- 加速度同理：max_linear_acceleration 与 max_angular_acceleration 在 > 0 时才裁剪，且用对称界 ±a_max。

---

## 第 5 章 运行部署

*九个进程、三条数据链、四个观测点*

排障时最常见的失误是「不知道自己在看哪条链」。看到一个空通道，先要能说出它属于位姿链、障碍链还是任务链。

### 图 5-1 · 系统级启动文件的九个模块

![系统级启动文件的九个模块](images/diag_au_5_1.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：控制先起时只是没有轨迹可跟，会一直输出零速。map 没有独立进程，prediction 只有接口。

**图中要点**：

| 顺序 | 进程 | 职责 | 关键输出 |
|---|---|---|---|
| 1 | autonomy.monitor | 健康检查与看门狗 | 健康快照、HazardLevel |
| 2 | autoloop.recorder | 证据录制 | .record 文件 |
| 3 | autonomy.localization | SLAM 与位姿 | map → odom、地图、轨迹 |
| 4 | audio | 语音唤醒与播报 | 音频事件 |
| 5 | autonomy.perception | 检测、分割、障碍 | 检测结果、障碍点云 |
| 6 | autonomy.control | 轨迹跟随 | /cmd_vel |
| 7 | autonomy.planning | 全局与局部规划 | /plan、/global_costmap |
| 8 | autonomy.task | 任务编排与行为树 | 任务状态、目标 |
| 9 | autonomy.bridge | 对外接口 | gRPC :5005 |

### 图 5-2 · 启动文件的四种粒度

![启动文件的四种粒度](images/fig_launch_layers.png)

*图源：docs/source/04_Running/images/fig_launch_layers.png*

启动文件有四种粒度：完整栈 autonomy.launch（九个模块）、task.launch（planning + control + task 三进程）、examples/ 下的场景栈、以及 {recorder, replay, safety, monitor} 专项启动文件。图模式的 <dag_conf> 把多个小节点放进一个进程，省去跨进程开销；binary 模式让单个域可以独立重启。每个 module 有四个属性：装载方式（type=binary 或 dag_conf）、process_name、exception_handler（respawn 或 exit）、respawn_limit（系统栈统一为 3）。唯一用 exit 的是 sim_fullstack.launch 里的 autosim——它是 L0 数据源，重启后状态与上层不同步。

### 图 5-3 · 三条主链在规划处汇合

![三条主链在规划处汇合](images/diag_au_5_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：位姿链断、障碍链断、任务链断，最终都表现为「/plan 没有输出」或「/plan 不对」。

**图中要点**：

| 链 | 路径 | 断了会怎样 |
|---|---|---|
| 位姿链 | localization → 位姿/地图 → planning → control | 有目标但无轨迹 |
| 障碍链 | perception → 代价地图 → planning | 路径穿过障碍（膨胀层缺数据） |
| 任务链 | task → 目标 → planning → 状态回写 | 目标到不了规划，或状态不回写 |

### 图 5-4 · 三条主链在规划处汇合

![三条主链在规划处汇合](images/fig_three_chains.png)

*图源：docs/source/04_Running/images/fig_three_chains.png*

三条主链在规划处汇合：位姿链 localization → map→odom / 位姿 → planning → control（断了「有目标但无轨迹」）；障碍链 perception → 代价地图膨胀层 → planning（断了「路径穿过障碍」）；任务链 task 行为树 → 目标 → planning → 状态回写（断了「目标到不了规划或状态不回写」）。三条链断掉最终都表现为 /plan 没有输出或 /plan 不对，所以排障总要先看 /plan，并记住自己在看哪条链——看到一个空通道，先能说出它属于位姿链、障碍链还是任务链。

### 图 5-5 · 深入：三条主链的断裂症状与第一现场

![深入：三条主链的断裂症状与第一现场](images/diag_au_5_5.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

三条链在规划处汇合，所以 /plan 是所有问题的交点

**图解读**：位姿链断在定位或 TF：/plan 没有输出，先看 map→odom 是否在更新；障碍链断在 perception 或代价地图：/plan 有但穿障碍，检查 /global_costmap 的写者与膨胀层；任务链断在 task 或 /goal_pose：目标根本没到 planning。三条链各自独立，却在 planning 汇合——任何一条断掉都会表现为「规划不对或没有规划」，所以先用 channel info / plan 与 node list 定位是哪条链的上游没有数据，再深入对应域。

**图中要点**：

| 链 | 生产 → 消费 | 断了的表现 | 第一现场（命令 / 通道） |
|---|---|---|---|
| 位姿链 | localization → map→odom 与位姿 → planning → control | 有目标但无轨迹 | autolink channel hz /plan；TF 查 map→base_link；channel info /plan 看写者 |
| 障碍链 | perception（DAG）→ /global_costmap 膨胀层 → planning | 路径穿过障碍 | channel info /global_costmap；核对 perception.dag 是否被加载 |
| 任务链 | task 行为树 → 目标 → planning → 状态回写 | 目标到不了规划，或状态不回写 | autolink node list 看 autonomy.task；channel info /goal_pose 看写者 |

### 图 5-6 · 一次导航的七步

![一次导航的七步](images/diag_au_5_6.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：第 6 步与频率强绑定：controller_frequency: 20（50 ms 一拍）必须与 MPPI 的 model_dt: 0.05 一致，否则预测轨迹与真实执行错位。

**图中步骤**：

1. **下发** — gRPC 或任务通道写入目标 → /goal_pose（PoseStamped）。
2. **拆解** — task 把目标转成一次导航请求，交给行为树编排。
3. **补全** — planning 读当前位姿与全局代价地图，校验可达性。
4. **全局规划** — 按请求或默认规划器生成路径（任务层默认 far_planner）→ /plan。
5. **局部规划** — 控制器按控制周期生成候选或求解，得到带时戳的轨迹。
6. **跟随** — control 以 controller_frequency: 20 输出 /cmd_vel。
7. **执行** — autodriver 或 autosim 消费速度并回写轮速与里程计。

### 图 5-7 · 一次导航的七个步骤：目标从 gRPC 进，速度从 control 出，第 6 步锁在 20 Hz

![一次导航的七个步骤：目标从 gRPC 进，速度从 control 出，第 6 步锁在 20 Hz](images/fig_nav_datapath.png)

*图源：docs/source/01_Instructions/images/fig_nav_datapath.png*

一次导航的七步：1) gRPC 或任务通道写入目标 → /goal_pose（PoseStamped）；2) task 把目标转成一次导航请求交给行为树；3) planning 读当前位姿与全局代价地图校验可达性；4) 全局规划生成路径 → /plan（nav_msgs/Path），任务层默认 far_planner、PlannerServer 缺省 navfn_planner；5) 控制器按控制周期生成候选或求解出带时戳轨迹；6) control 以 controller_frequency: 20 输出 /cmd_vel；7) autodriver 或 autosim 消费速度并回写轮速与里程计。第 6 步与频率强绑定：20 Hz 即 50 ms 一拍，必须与 MPPI 的 model_dt: 0.05 一致，否则预测轨迹与真实执行错位，表现为系统性超调或滞后。

### 图 5-8 · 深入：七步导航的接口账本（通道 / 常量 / 频率）

![深入：七步导航的接口账本（通道 / 常量 / 频率）](images/diag_au_5_8.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

七步对应的名字都是代码里的常量，排障时直接拿去 grep

**图解读**：七步的每一步都能用一个常量名定位：/goal_pose、/compute_path_to_pose（action）、/plan、/follow_path（action）、/cmd_vel。第 4 步的默认规划器要分两层看：探索与任务层用 task/conf/navigator.pb.txt 的 far_planner，任务层发起导航时覆盖编译期默认；规划服务本身用 planning/conf/planner.pb.txt 与 system/conf/autonomy.pb.txt 的 navfn_planner，请求里没写规划器 id 时生效，覆盖发生在 navigation.cpp：navigator.default_planner_id() 非空才覆盖。第 5、6 步的频率必须一致：controller_frequency: 20 即 50 ms 一拍，与 MPPI 的 model_dt: 0.05 对齐，否则预测轨迹与真实执行错位。

**图中要点**：

| 步 | 关键接口 / 常量 | 消息 / 频率 | 走偏时的第一现场 |
|---|---|---|---|
| 1 下发 | gRPC :5005 → /goal_pose | geometry_msgs/PoseStamped | 目标没反应：查 bridge 与 /goal_pose 的写者 |
| 2 拆解 | task 行为树；action /compute_path_to_pose | 一次导航请求 | 有目标无动作：看 autonomy.task 是否在 node list |
| 3 补全 | planning 读 map→odom 与 /global_costmap | Costmap2D / 位姿 | 不可达：查位姿与代价地图膨胀层 |
| 4 全局 | PlannerServer：far_planner 或 navfn_planner | /plan（nav_msgs/Path） | 谁选的规划器：任务层 navigator.default_planner_id 非空时覆盖编译期默认 navfn_planner |
| 5 局部 | controller_frequency = 20（50 ms 一拍） | MPPI model_dt = 0.05 | model_dt ≠ 1/controller_frequency → 系统性超调或滞后 |
| 6 跟随 | action /follow_path → control | /cmd_vel | 无速度：先看 /plan 有没有输出 |
| 7 执行 | autodriver 或 autosim 消费速度 | /odom 与轮速回写 | 有速度车不动：查底盘看门狗与安全门控 |

### 图 5-9 · 四个观测点

![四个观测点](images/diag_au_5_9.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：doctor 输出三段：Environment（AUTOLINK_DOMAIN_ID、AUTOLINK_IP）、Topology（channels= / nodes=）、Summary。

**图中要点**：

| 观测点 | 命令 | 看什么 |
|---|---|---|
| 进程 | autolink node list | 哪些进程已加入拓扑 |
| 通道 | autolink channel list -v / channel info <ch> | 有哪些流、谁在发谁在收 |
| 频率 | autolink channel hz <ch> | 是否按时到达 |
| 自检 | autolink doctor | 环境变量、通道数、节点数 |

### 图 5-10 · launch 文件里每个 module 的四个属性

![launch 文件里每个 module 的四个属性](images/diag_au_5_10.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：图模式把多个小节点放进一个进程，省去跨进程开销；二进制作业让单个域可以独立重启。

**图中要点**：

| 属性 | 取值 | 作用 |
|---|---|---|
| 装载方式 | type=binary 或 <dag_conf> | 可执行进程，或进程内的节点图 |
| process_name | 命令行字符串 | 可执行名加参数 |
| exception_handler | respawn 或 exit | 崩溃后是否重启 |
| respawn_limit | 整数（系统栈统一为 3） | 连续重启次数上限 |

### 启动最小栈与前提

```bash
# 前提：仓库根为工作目录
export PATH="$PWD/build/bin:$PATH"
export AUTOLINK_LAUNCH_PATH=$PWD/autonomy/system/launch
mkdir -p data/maps

# 启动系统级 launch（9 个模块）
autolink launch start autonomy/system/launch/autonomy.launch

# 只跑导航链（planning + control + task）
export AUTOLINK_LAUNCH_PATH=$PWD/autonomy/task/launch
autolink launch start task.launch

# 确认起的是哪几个进程
autolink node list
autolink launch list
```

**要点**

- data/maps 存放 *.pbstream 地图；读不到时启动阶段 CHECK 失败直接中止
- AUTOLINK_LAUNCH_PATH 是 launch 搜索根，缺包路径时报找不到文件
- 默认 launch 不启动底盘驱动与仿真，二者需另起
- perception 主链路以 perception.dag 交给 mainboard 加载

两条 CHECK 原文：State file must be a .pbstream file. 与 Failed to open proto stream '<path>'. 看到就去查路径，不要查 SLAM 算法。

### 图 5-11 · 启动的三个阶段与每段的失败特征

![启动的三个阶段与每段的失败特征](images/fig_run_phases.png)

*图源：docs/source/04_Running/images/fig_run_phases.png*

启动分三个阶段，每段有不同失败特征：进程拉起（二进制不存在、动态库缺失、配置找不到 → 立即退出或 respawn 达上限）；拓扑建立（autolink::Init 失败、通道名冲突、AUTOLINK_LAUNCH_PATH 路径错 → node list 缺进程）；数据流动（进程在、通道在，但频率不对或根本没有数据 → 查上游与配置）。源码树内运行时注意仓库根必须是工作目录，且 data/maps 必须存在——读不到 .pbstream 时启动阶段 CHECK 失败直接中止，原文 State file must be a .pbstream file. 或 Failed to open proto stream，看到就去查路径，不要查 SLAM 算法。

### 图 5-12 · respawn 与数据依赖

![respawn 与数据依赖](images/diag_au_5_12.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：达到重启上限时进程停住，反而便于看首条错误，不要提高上限。

**图中要点**：

- 系统栈九个模块统一 exception_handler=respawn、respawn_limit=3；某域被重启 3 次后不再出现在 node list，说明它在启动阶段就失败（配置或插件）。
- 依赖是数据依赖，不是启动依赖：control 可以先起，但没有 /plan 时它只是不输出。
- 这种「沉默降级」让顺序错误的代价从崩溃变成不工作，所以必须主动验证。
- 四类启动文件：完整栈 autonomy.launch、task.launch 三进程、examples/ 场景、{recorder,replay,safety,monitor} 专项。

### 图 5-13 · respawn 与 exit

![respawn 与 exit](images/fig_respawn_policy.png)

*图源：docs/source/04_Running/images/fig_respawn_policy.png*

respawn 策略：系统栈九个模块统一 exception_handler=respawn、respawn_limit=3。某域被重启 3 次后不再出现在 node list，说明它在启动阶段就失败（配置或插件）——达到上限时进程停住反而便于看首条错误，不要提高上限。依赖是数据依赖，不是启动依赖：control 可以先起，但没有 /plan 时只是不输出速度；这种「沉默降级」让顺序错误的代价从崩溃变成不工作，所以必须主动验证。唯一用 exit 的是 sim_fullstack.launch 里的 autosim：它是 L0 数据源，重启后状态与上层不同步。

### 图 5-14 · 环境变量四组

![环境变量四组](images/diag_au_5_14.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：AUTONOMY_SETUP_ROS 与 AUTONOMY_SETUP_QUIET 只在 source 脚本那一刻被读一次，不是运行期开关。

**图中要点**：

| 组 | 变量 | 缺了会怎样 |
|---|---|---|
| 可见性 | PATH、AUTOLINK_LAUNCH_PATH、AUTOLINK_LIB_PATH | 命令不存在、launch 找不到 XML、插件加载失败 |
| 定位 | AUTONOMY_PATH、AUTONOMY_CONF_PATH、AUTONOMY_CONFIG_DIR | 配置读不到或读到旧版本 |
| 数据与日志 | AUTONOMY_DATASETS、AUTONOMY_LOG_ROOT、GLOG_log_dir | 数据集与日志落到默认位置 |
| 运行时旋钮 | AUTOLINK_SHM_MAX_MSG_SIZE、AUTONOMY_PERCEPTION_ONNX_EP、AUTONOMY_HEALTH_SNAPSHOT_PATH | 按默认值运行 |

### 图 5-15 · 环境变量按用途分组，每组决定一类可见性

![环境变量按用途分组，每组决定一类可见性](images/fig_env_groups.png)

*图源：docs/source/04_Running/images/fig_env_groups.png*

环境变量按用途分四组：可见性（PATH、AUTOLINK_LAUNCH_PATH、AUTOLINK_LIB_PATH——缺了命令不存在、launch 找不到 XML、插件加载失败）；定位（AUTONOMY_PATH、AUTONOMY_CONF_PATH、AUTONOMY_CONFIG_DIR——缺了配置读不到或读到旧版本）；数据与日志（AUTONOMY_DATASETS、AUTONOMY_LOG_ROOT、GLOG_log_dir）；运行时旋钮（AUTOLINK_SHM_MAX_MSG_SIZE、AUTONOMY_PERCEPTION_ONNX_EP、AUTONOMY_HEALTH_SNAPSHOT_PATH）。AUTONOMY_PERCEPTION_ONNX_EP 只接受 cpu 或 cuda，传 cuda0 直接失败不回退；AUTONOMY_SETUP_ROS 与 AUTONOMY_SETUP_QUIET 只在 source 脚本那一刻读一次，不是运行期开关。

---

## 第 6 章 环境与验证

*四层验证、健康快照与可脚本化自检*

验证按层推进，每层不过就停下，不要跳着看。

### 图 6-1 · setup_environment.bash 做了什么

![setup_environment.bash 做了什么](images/diag_au_6_1.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：用预设构建时产物在 build/release，而脚本默认找 build，两者不同；应显式 export AUTONOMY_BUILD_DIR="$PWD/build/release"。

**图中要点**：

- 按脚本自身位置判断布局：路径含 share/autonomy 是 install 布局，否则是源码布局。
- 导出四个变量：AUTONOMY_ROOT、AUTONOMY_PATH、AUTONOMY_BUILD_DIR、AUTONOMY_PREFIX；AUTONOMY_PATH 是配置五道闸最后一段的起点。
- 路径前置而非追加：已存在则跳过，否则前置——保证当前构建优先于系统旧版本，重复 source 不会让 PATH 越写越长。
- 副作用：mkdir -p 创建 AUTONOMY_CONFIG_DIR 与 ~/.autonomy/{maps,models,records,artifacts,cache,runtime}。
- install 布局会从 PATH 里剔除所有 */build/bin 与 */build/autonomy/bin 条目，根治「装了新版却仍在跑旧二进制」。

### 图 6-2 · 脚本按自身路径定位仓库，不依赖任何环境变量

![脚本按自身路径定位仓库，不依赖任何环境变量](images/fig_env_resolve.png)

*图源：docs/source/02_Installation/images/fig_env_resolve.png*

环境脚本按自身路径定位仓库，不依赖任何已设置的环境变量：路径含 share/autonomy 判定为 install 布局，否则源码布局；导出 AUTONOMY_ROOT、AUTONOMY_PATH、AUTONOMY_BUILD_DIR、AUTONOMY_PREFIX（其中 AUTONOMY_PATH 是配置五道闸最后一道的起点）。路径前置而非追加：已存在则跳过，保证当前构建优先于系统旧版本，重复 source 不会让 PATH 越写越长。install 布局还会从 PATH 剔除所有 */build/bin 与 */build/autonomy/bin，根治「装了新版却仍在跑旧二进制」。副作用是 mkdir -p 创建 AUTONOMY_CONFIG_DIR 与 ~/.autonomy/{maps,models,records,artifacts,cache,runtime}。

### 图 6-3 · 四层验证

![四层验证](images/diag_au_6_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：前三层可脚本化，第四层需要业务动作。第 3 步之后仍无速度，直接看 /plan。

**图中步骤**：

1. **进程** — autolink doctor → node list：环境与运行时是否就绪，进程是否齐。
2. **通道** — channel info /cmd_vel：有没有写者、有没有读者。
3. **频率** — channel hz /cmd_vel：是否落在配置的 80%–120%。
4. **闭环** — 发 /goal_pose → 看 /plan → 看 /cmd_vel → 看健康快照。

### 图 6-4 · 验证判据

![验证判据](images/diag_au_6_4.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：位姿质量三看：静止抖动、跳变、漂移。出现跳变即重定位或坐标系错位。

**图中要点**：

| 判据 | 阈值 | 依据 |
|---|---|---|
| 频率下限 | 配置的 80% | 低于说明回调耗时过长或线程被饿死 |
| 频率上限 | 配置的 120% | 超出即疑重复发布 |
| /cmd_vel 通道超时 | 1.0 s | monitor.pb.txt |
| /cmd_vel 年龄上限 | 0.5 s | latency_watches |
| 静止位置抖动 | 厘米级、零点几度 | 经验值；超过十厘米先查时间戳与外参 |

### 图 6-5 · 频率判据是区间：低于下限没在跑，高于上限是重复发布

![频率判据是区间：低于下限没在跑，高于上限是重复发布](images/fig_freq_threshold.png)

*图源：docs/source/04_Running/images/fig_freq_threshold.png*

频率判据是一个区间：配置频率的 80%–120%。低于下限说明回调耗时过长或线程被饿死；高于上限（超过 120%）即疑重复发布。阈值来自配置而不是经验常数——排障时先说清通道的配置频率是多少，再看 hz 实测。其它判据：/cmd_vel 通道超时 1.0 s（monitor.pb.txt）、/cmd_vel 年龄上限 0.5 s（latency_watches）、静止位置抖动厘米级与零点几度（超过十厘米先查时间戳与外参）。控制频率低于 2 Hz 时，健康检查会先于主观感受报出问题。

### 可脚本化的自检

```bash
set -e
autolink doctor || { echo 'runtime not ready'; exit 1; }
autolink node list | grep -q autonomy || { echo 'no nodes'; exit 1; }
autolink channel info /cmd_vel | grep -q 'Publishers' || { echo 'no cmd_vel publisher'; exit 1; }
autolink channel hz /cmd_vel >/dev/null || { echo 'no data'; exit 1; }
echo 'runtime ok'

# 闭环验证：提交目标并观察链路
autolink channel pub /goal_pose ...
autolink channel hz /plan
autolink channel echo /cmd_vel
```

**要点**

- 健康快照路径：$XDG_RUNTIME_DIR/autonomy/health_snapshot.pb，无则 ~/.autonomy/runtime/
- 覆盖变量 AUTONOMY_HEALTH_SNAPSHOT_PATH
- 判据：hazard_level 为 OK(1)，无 ERROR(3)
- Prometheus 需 BUILD_PROMETHEUS=ON，否则 9090 端口不会出现

仓库另有三个专项校验脚本：validate_native_applications.py、validate_autosim_environment.py、validate_native_exploration.py，各自覆盖面写在文档里。

---

## 第 7 章 排障与 ROS 2

*按阶段定位、按现象归类，以及三条与 ROS 2 对接的路径*

安装与构建故障的共同特点：报错位置不等于出错位置。运行期故障的共同点：进程在，但系统不工作。

### 五条命令定位安装阶段

```bash
cmake --version | head -1                     # 工具链
ls /usr/local/lib/cmake | head -3             # 前缀层
ls build/*/lib | head -3                      # 工程层
echo "$AUTONOMY_BUILD_DIR"; which -a autonomy.planning   # 会话层
ldd "$(which autonomy.planning)" | grep -c "not found"  # 运行期依赖
```

**要点**

- CMake 低于 3.20：工具链阶段，项目脚本装 3.22.1
- 前缀目录为空：依赖未装，回依赖安装
- 工程层无产物：构建未成功，看构建日志
- which 为空或路径不符：会话层未注入
- not found 计数大于零：运行期缺库

ldd 的对象要用一个真实存在的可执行文件：autonomy.planning、autonomy.control 这类域进程。

### 图 7-1 · 五条命令定位阶段

![五条命令定位阶段](images/fig_install_triage.png)

*图源：docs/source/02_Installation/images/fig_install_triage.png*

五条命令按层定位安装阶段：cmake --version | head -1（工具链，低于 3.20 属工具链阶段）；ls /usr/local/lib/cmake | head -3（前缀层，为空说明依赖未装）；ls build/*/lib | head -3（工程层，无产物说明构建未成功）；echo $AUTONOMY_BUILD_DIR; which -a autonomy.planning（会话层，为空或路径不符说明未注入）；ldd $(which autonomy.planning) | grep -c 'not found'（运行期依赖，计数大于零说明缺库）。报错位置不等于出错位置——按层而不是按报错文字归类，才能一次改对地方。

### 图 7-2 · 深入：安装五层的检查命令与通过判据

![深入：安装五层的检查命令与通过判据](images/diag_au_7_2.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

安装报错先归层：报错位置不等于出错位置

**图解读**：把安装报错按层归类：系统层看编译器与 CMake 版本（项目脚本固定 3.22.1，低于 3.20 会在工具链阶段失败）；前缀层看 /usr/local/lib/cmake 是否有 protobuf/gRPC/glog/gflags/Ceres/BehaviorTree.CPP 的 Config 文件，为空说明依赖未装，configure 的 Could NOT find 是它而不是编译器的问题；工程层看 build/<preset>/lib 是否有产物，没有就回看首条 error；会话层看 AUTONOMY_BUILD_DIR 与 which 是否指向当前构建，预设构建在 build/release 而脚本默认找 build 是常见不一致；运行期用 ldd 统计 not found，计数非零说明 LD_LIBRARY_PATH 或依赖前缀缺库。另有一个前置保证：安装依赖前必须 purge 14 个 apt 冲突包并源码装到单一前缀 /usr/local，否则 /usr/include 与 /usr/local 会出现同名库的两个实例。

**图中要点**：

| 层 | 检查命令 | 通过判据 | 失败归属 |
|---|---|---|---|
| 系统层 | cmake --version / head -1 | ≥ 3.20（项目脚本装 3.22.1） | 工具链未装或版本过旧 |
| 前缀层 | ls /usr/local/lib/cmake / head -3 | 非空：protobuf、gRPC、glog、gflags、Ceres、BehaviorTree.CPP | 依赖未装或装到了别的前缀：configure 报 Could NOT find … |
| 工程层 | ls build/*/lib / head -3 | 有 autonomy_* 库与 build/<preset>/bin/autonomy.<domain> | 构建未成功：看首条 error:，不要被尾部日志带走 |
| 会话层 | echo $AUTONOMY_BUILD_DIR; which -a autonomy.planning | 指向当前构建而不是旧版本 | 未 source setup_environment.bash，或预设构建目录与脚本默认 build 不一致 |
| 运行期 | ldd $(which autonomy.planning) / grep -c 'not found' | 计数为 0 | LD_LIBRARY_PATH 缺构建 lib 或依赖前缀；error while loading shared libraries |

### 图 7-3 · 安装与构建故障速查

![安装与构建故障速查](images/diag_au_7_3.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：绝大多数故障属于五类之一：前缀混用、开关不成立、环境未注入、ABI 冲突、资源不足。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| Could NOT find Protobuf | 前缀无 protobuf 或无 *Config.cmake | 查前缀 lib/cmake，重装依赖 |
| Could NOT find Ceres | 缺依赖或安装顺序错 | Ceres 依赖 gflags 与 glog，先装它们 |
| 提示域依赖 FATAL | 开了下游域却关了上游域 | 按提示补开 AUTONOMY_BUILD_* |
| 改开关不生效 | CMake 缓存保存了旧值 | 删该预设构建目录后重新 configure |
| cc1plus 被 kill | 并行度超过内存 | 降到 -j2 ~ -j4 |
| 链接期 glog 符号冲突 | apt 与源码装混用 | 重跑脚本触发 purge |
| loading shared libraries | 会话层未注入或前缀混用 | 重新 source；查 ldd |

### 图 7-4 · 运行故障四类

![运行故障四类](images/diag_au_7_4.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：先做三件事：autolink node list、autolink doctor、autolink channel list -v | head。

**图中要点**：

| 类别 | 典型现象 | 判断与处理 |
|---|---|---|
| 进程类 | 反复重启、达到上限后停止、节点不在拓扑 | 看该进程首条错误；nodes=0 查 AUTOLINK_DOMAIN_ID 与 AUTOLINK_IP |
| 数据类 | 通道空、无写者、抖动、频率偏低 | channel info 看 Publishers；两个写者就去掉重复启动 |
| 行为类 | 有目标无轨迹、有轨迹不动、自行移动 | 看 /plan 与 /global_costmap；/cmd_vel 多写者即多源 |
| 资源类 | 启动慢、内存涨、CPU 满、线程多 | 查队列积压、回调忙等、定时器未停止 |

### 图 7-5 · 四步定位的顺序：进程、通道、频率、行为，答否即停

![四步定位的顺序：进程、通道、频率、行为，答否即停](images/fig_triage_tree.png)

*图源：docs/source/04_Running/images/fig_triage_tree.png*

运行排障按四步顺序问，答否即停：进程（autolink node list——哪些进程已加入拓扑）→ 通道（autolink channel list -v / channel info <ch>——有没有写者与读者）→ 频率（autolink channel hz <ch>——是否落在配置的 80%–120%）→ 行为（autolink doctor 与业务闭环——环境变量、通道数、节点数是否一致）。看一个空通道先定位它在哪条链，再按顺序问；跳步会把时间浪费在无关层上。

### 图 7-6 · ROS 2 集成的三条路径

![ROS 2 集成的三条路径](images/diag_au_7_6.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：本栈不依赖 ROS 2 运行，但需要时能与它对接；同机部署不要为了统一而全员走 RTPS。

**图中要点**：

| 需求 | 选哪条路 | 代价 |
|---|---|---|
| 用公开数据集验证 SLAM | A 离线转换 | 无运行期代价 |
| 多台机器协同 | B 跨主机 RTPS | 编译开启 FastDDS |
| 对接现成 ROS 节点 | C 运行期桥接 | 两套运行时 |
| 只想用 RViz 看数据 | 用 autoviz | 零额外 |
| 追求最低控制延迟 | 都不选 | 桥接会加一层拷贝 |

### 图 7-7 · 三种集成方式的分岔：离线转换、桥接进程、直接链接

![三种集成方式的分岔：离线转换、桥接进程、直接链接](images/fig_ros_paths.png)

*图源：docs/source/04_Running/images/fig_ros_paths.png*

三条路径各有代价：A 离线转换（rosbag 转 .record 后回放，零运行期组件、不影响实时性，最常用，适合用公开数据集验证 SLAM）；B 跨主机 RTPS（编译开 -DAUTOLINK_ENABLE_FASTDDS=ON，由 AUTOLINK_DOMAIN_ID=80、AUTOLINK_IP、AUTOLINK_TOPOLOGY_BACKEND=rtps 控制，默认不开；同机跨进程走共享内存，不开 RTPS；选了 rtps 但未编译 FastDDS 时工厂直接报错不回退）；C 运行期桥接（两侧各有一套运行时，开销是两者之和，只应放在系统边界、作为独立进程单独重启限流，不能放进控制回路，否则延迟上升一个量级）。

### 离线转换：ROS bag → .record

```bash
cd /workspace/autonomy/src/autonomy
python3 -m autonomy.tools.rosbag convert scene.bag --preset backpack_2d
python3 -m autonomy.tools.rosbag info scene.record

# 跨主机 RTPS（默认不开）
cmake -DAUTOLINK_ENABLE_FASTDDS=ON ...
# 环境变量：AUTOLINK_DOMAIN_ID=80、AUTOLINK_IP、AUTOLINK_TOPOLOGY_BACKEND=rtps
```

**要点**

- rosbag 工具八个子命令：convert、info、dump、sample、stats、tf-stats、extract-trajectory、list-types
- 三个现成预设：backpack_2d、vbr、hilti
- 预设只是「话题白名单 + 重映射」的 JSON
- 选 rtps 但没开 FastDDS 时直接报错，不会静默回退

离线转换零运行期代价，转换一次之后完全是本栈的数据流。

### 图 7-8 · rosbag 工具的八个子命令：转换与检查各占一半

![rosbag 工具的八个子命令：转换与检查各占一半](images/fig_bag_convert.png)

*图源：docs/source/04_Running/images/fig_bag_convert.png*

autonomy.tools.rosbag 的八个子命令覆盖「转换 + 检查」各一半：convert 把 .bag 转成 .record（--preset backpack_2d 等预设决定话题映射与时间处理），info 检查 .record 的话题、条数与时长。转换的三处差异：时间戳要按 UTS / Unix 时基换算（相差 719162 天，用 TimeToNanoseconds 而不是手算）、消息类型要映射到 automsgs（找不到对应类型时按预设丢弃或报错）、QoS 与时钟语义不同（无 DDS 发现，回放是文件驱动）。转换一次，之后完全是本栈的数据流。

### 图 7-9 · bag 转换的三处差异

![bag 转换的三处差异](images/diag_au_7_9.png)

*自制图：依据 docs/source/01_Instructions / 02_Installation / 04_Running / 05_Framework 与 autonomy 源码整理*

**图解读**：同一个 .record，转换工具写 lz4、C++ 录制写 none，两者都能回放，只是头字段不同。

**图中要点**：

| 项 | 默认行为 | 为什么 |
|---|---|---|
| 通道名前导斜杠 | 去掉 | autolink 通道名不带 /；要保留加 --leading-slash |
| 压缩方式 | lz4 | 与 C++ recorder 的 none 不同，但 record 头里写明压缩方式，回放不受影响 |
| 未知类型 | 报错 | 该 ROS 类型没有对应 proto；确认可丢时加 --skip-unsupported |

---

## 总结与下一步

- autonomy 0.4.0：C++20、十五个业务域、七个卫星包，按域裁剪、自研通道、protobuf 接口
- 安装模型：四层 + 单前缀 + 两次注入；依赖脚本两档 profile，五个 ABI 库强制重跑
- 构建：三个预设、两层开关（AUTONOMY_BUILD_* 与 BUILD_*）、三套命名不要混
- 框架：Server 管装配与接口，插件管算法；配置五道闸先命中者生效
- 运行：九进程、三条主链在规划处汇合；四层验证按进程→通道→频率→闭环推进
- 排障：安装按阶段五条命令定位；运行按进程/数据/行为/资源四类查表

---

## 附录

### A. 参考文档

- `docs/source/01_Instructions/01_overview.md`、`03_system_architecture.md`、`04_repository.md`
- `docs/source/02_Installation/01_overview.md` ~ `08_troubleshooting.md`
- `docs/source/04_Running/01_overview.md` ~ `08_troubleshooting.md`
- `docs/source/05_Framework/01_overview.md` ~ `16_survey.md`

### B. 命令速查

~~~bash
cmake --preset autonomy-minimal && cmake --build --preset autonomy-minimal -j"$(nproc)"
cmake --preset release && cmake --build --preset release -j"$(nproc)"
export AUTONOMY_BUILD_DIR="$PWD/build/release"
source scripts/setup_environment.bash
mkdir -p data/maps
export AUTOLINK_LAUNCH_PATH=$PWD/autonomy/system/launch
autolink launch start autonomy/system/launch/autonomy.launch
autolink doctor
autolink node list
autolink channel list -v
autolink channel info /cmd_vel
autolink channel hz /cmd_vel
autolink channel echo /cmd_vel
~~~

---

*本教程由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件。*

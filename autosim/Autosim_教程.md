# Autosim 仿真教程

> 传感器–执行器桥 · 五后端 · 底盘运动学 · 场景与机器人接入 · 七章图解

| 项目 | 说明 |
|---|---|
| 一句话定位 | 多后端的传感器–执行器桥：传感出、/cmd_vel 进（关节模型另有 /joint_commands），同步 TF 与时钟；不做定位、导航与地图 RPC |
| 适用仓库 | autonomy/src/autosim（Python 仿真包，不参与 C++ 构建） |
| 参考文档 | autosim/docs/00_guide.md ~ 16_usage.md |
| 阅读方式 | PPT 一页一张图；每张图的详细解读与自检命令在 Markdown 正文与讲稿备注里 |
| 前置知识 | Python、Autolink 通道概念、差速运动学基础 |
| 建议学时 | 2 小时（含 fake / mujoco 动手实验） |

## 导读

把 autosim 当成一个「你说 /cmd_vel，它给你 /scan、/points、/tf」的盒子：它只做传感器–执行器桥，定位、导航与地图 RPC 归 autonomy；七个机器人档案都认这条指令，其中五个关节模型另外接 /joint_commands 与轨迹入口。这份教程按「能画图就不写字」组织：目录后的九张图先回答六个问题——是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合，另附一张按任务跳章的使用者导航与一张功能全景；七章正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有四页命令与代码保留文字页；第九张图给出功能全景，把默认打开的六路核心通道与按需开启的扩展分清楚。五个后端（habitat / fake / isaac / mujoco / gzsim）都走同一套 WorldBackend 协议与同一条桥接通道，各有对应图页：官方演示或本仓库实截的视频、机制图与对照表。学习路径与真机前的自检一致：先用 fake 后端在无渲染环境跑通回路，再换 habitat / mujoco / gzsim 看感知与轻量物理、换 isaac 做刚体与接触验证，最后拆开配置、底盘模型、RobotProfile 与看门狗。

## 如何使用本教材

先问这一页回答什么，再找图里的因果，最后用验证命令确认。

> 命令默认在容器内 `/workspace/autonomy` 执行；`src/autonomy/autosim/scripts/run.py` 会自动准备 PYTHONPATH、LD_LIBRARY_PATH 与 autolink，后文简称 `run.py`。若已 `cd src/autonomy/autosim`，写成 `scripts/run.py` 即可。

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
- 媒体规格：图 2480×1134 PNG（4K 封面 3840×1756）；视频 2480×1134、30 fps、H.264，另附 4K 封面与 GIF 兼容版。

> 一句话：每章从「本章问题」出发，到「章末复盘」收口；先图后字，先结论后证据。

## 目录

1. [第 1 章 多后端仿真桥解决什么问题？](#第-1-章-多后端仿真桥解决什么问题)
   - 五个后端、能力位、两种模式、适用边界
2. [第 2 章 怎样用最短路径看到第一条仿真链路？](#第-2-章-怎样用最短路径看到第一条仿真链路)
   - 前置条件、三步启动、两个入口、四项检查
3. [第 3 章 后端、桥接、运行时各负责什么？](#第-3-章-后端桥接运行时各负责什么)
   - 三层结构、后端注册与能力、通道分层、主循环与时间账
4. [第 4 章 同名环境变量和 YAML 谁覆盖谁？](#第-4-章-同名环境变量和-yaml-谁覆盖谁)
   - 九个参数、六处配置、频率时序、噪声缺省、坐标链
5. [第 5 章 一条速度指令怎样变成位姿？](#第-5-章-一条速度指令怎样变成位姿)
   - 六个方法协议、四步积分、一条看门狗
6. [第 6 章 舞台由什么决定：RobotProfile 还是后端配置？](#第-6-章-舞台由什么决定robotprofile-还是后端配置)
   - RobotProfile 十一字段、七个机器人、控制入口、root_height、USD 校验闸门
7. [第 7 章 怎样接入新场景、新机器人并复用真机配置？](#第-7-章-怎样接入新场景新机器人并复用真机配置)
   - 新场景四步、新机器人四步、调试自检、五条路线

### 导读 · 图 0-1 六个问题，一张图：Autosim 是什么、为什么、怎么用

![从使用者视角出发：每个问题一句话答案，右侧标出对应章节](images/diag_as_sixq.png)

**读图结论**：从使用者视角出发：每个问题一句话答案，右侧标出对应章节

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 六个问题：是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合
- 每个答案一句结论，右侧标出展开章节
- 五个后端：habitat / fake / isaac / mujoco / gzsim

导读图。左列六问：是什么——多后端的传感器–执行器桥，传感出、/cmd_vel 进，并同步 TF 与时钟；解决什么问题——没有机器人也能让同一份代码跑起来，无渲染可跑、换场景只换后端；有什么好处——habitat / fake / isaac / mujoco / gzsim 五个后端共享同一套通道契约，上层代码不改；给谁用——算法联调、导航与 SLAM 回归、感知验证、车辆建模、接新场景与新机器人、值班排障六类角色；怎么用——先 --list，再用 fake 跑通，换 habitat / mujoco / gzsim 看感知，最后 --check-config 校验；和谁配合——autolink 收发通道、automsgs 定义消息类型、autonomy 跑算法、autoviz 看画面、autodriver 与真机对照同一份通道契约。右侧标出展开章节；先看总图，再按章深入。

### 导读 · 图 0-2 是什么：Autosim 是多后端的传感器–执行器桥

![对外只承诺一条回路：传感器出、/cmd_vel 进，并同步 TF 与时钟——仅此而已，其余归 autonomy](images/diag_as_what.png)

**读图结论**：对外只承诺一条回路：传感器出、/cmd_vel 进，并同步 TF 与时钟——仅此而已，其余归 autonomy

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 一条回路：传感出、/cmd_vel 进，同步 TF 与时钟
- 五条特征：只做桥 / 五后端可换 / 固定节拍 / 两模式 / 单实例
- 边界：不做定位、导航与地图 RPC

回路：仿真世界 → 传感器帧（激光、图像、深度、IMU、里程计）→ Autolink 通道（通道名与真机一致，下游不区分来源）→ 下游模块（定位 / 感知 / 规划，控制输出 /cmd_vel）→ 回到仿真世界；/cmd_vel 是七个档案共同的底盘入口，五个 articulated 模型另有 /joint_commands 等关节入口（第 6 章）。五条特征：只做桥（不做定位、导航与地图 RPC，这些归 autonomy）；五后端可换（habitat 默认、fake、isaac、mujoco、gzsim，调用方只依赖 WorldBackend 协议与能力位）；固定节拍（默认 $\mathrm{control\_hz}=50$，即 20 ms 一拍，真实 $\mathrm{dt}_{\mathrm{eff}}$ 上限 0.25 s 防瞬移）；两模式（slam 由定位持有 map→odom，nav 由仿真直给真值）；单实例（锁文件 /tmp/autosim.lock，第二个实例直接失败，不悄悄抢通道）。右侧是五个后端的能力由后端自己声明。

### 导读 · 图 0-3 解决什么问题：仿真里的六个现场，每个坑对应一条机制

![左边每一个坑，都对应 autosim 的一条机制和一个确定的结果](images/diag_as_pain.png)

**读图结论**：左边每一个坑，都对应 autosim 的一条机制和一个确定的结果

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 六个坑：没机器人 / 碰撞贵 / 上车失效 / 频率噪声不可复现 / 接场景要改代码 / 断流还在动
- 每个坑对应 autosim 的一条机制
- 共同点：同一份代码与真机同构

六组对应：没有机器人、算法调不了——fake 后端无渲染、程序化世界，秒级起停，无 GPU 也能跑通回路。实车碰撞贵、改参要重新部署——五后端可换，只改 -b 或 YAML，同一份配置在五个后端间切换。仿真里通了、上车就失效——三条一致性（通道名、坐标系、控制频率），仿真里调好的配置能直接上车。传感器频率与噪声无法复现——预设频率与噪声缺省值都写在 YAML 里，回归结果可复现、可对比。接入新场景或新机器人要改代码——RobotProfile 加后端配置，加场景四步、加机器人四步。断流后机器人还在动、不知在哪——看门狗按减速度刹停，单实例锁不抢通道。共同点：仿真让同一份代码在没有机器人的情况下跑起来，并且与真机同构。

### 导读 · 图 0-4 有什么好处：一份配置，五个后端，同一条通道契约

![收益落在使用者手里：起得快、换得动、证得清、查得到](images/diag_as_benefit.png)

**读图结论**：收益落在使用者手里：起得快、换得动、证得清、查得到

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 换后端只改 -b 或 YAML，上层模块不改一行
- 六条收益：起得快 / 换得动 / 证得清 / 看得到 / 刹得住 / 装得下
- 代价：噪声鲁棒性与真实延迟要在真机验证

上半是「同一份上层代码 → autosim -b 后端名 → habitat / fake / isaac / mujoco / gzsim」：定位、感知、规划、控制只认通道名与类型，换后端只改 -b 或 YAML。中间绿色横条是同一个通道契约：/cmd_vel 进，/scan /points /odom /tf 出，下游模块不改一行。下半六条收益：起得快（fake 无渲染、秒级起停，流水线回归不等场景）；换得动（换后端只改 -b，场景、机器人、模式都是参数）；证得清（三条一致性：通道名、坐标系、控制频率）；看得到（--check-config 校验资源、--print-config 看合成结果）；刹得住（看门狗按减速度刹停，断流不是急停）；装得下（七个 RobotProfile：差速轮式 / 移动操作 / 四足 / 人形 / 机械臂）。代价：仿真不能证明噪声下的鲁棒性与真实延迟，画面再真也不等于能上车。

### 导读 · 图 0-5 给谁用：六类角色，各看各的一张图

![同一个仿真器，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章](images/diag_as_who.png)

**读图结论**：同一个仿真器，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 算法联调 → 第 2 章；导航 / SLAM 回归 → 第 1、4 章
- 感知验证 → 第 4 章；车辆建模 → 第 6 章
- 接场景 / 排障 → 第 4、7 章

六类角色，各自只关心自己那一站。算法联调（规划 / 控制）：autosim -b fake 跑通闭环，只验证规划与控制，先读第 2 章。导航 / SLAM 回归：-m nav 用真值位姿、-m slam 验证定位，场景用 -s 场景名，先读第 1、4 章。感知验证：habitat / isaac 的真实场景与 mujoco / gzsim 的墙盒，频率在 config/{backend}.yaml，先读第 4 章。底盘 / 车辆建模：RobotProfile 七个机器人、控制入口与 root_height，先读第 6 章。新场景 / 新机器人接入：接入新场景四步、新机器人四步，先 --check-config 再启动，先读第 7 章。值班排障：--check-config / --print-config、日志、单实例锁、看门狗，先读第 4、7 章。判断自己属于哪类：看你现在手头是「联调算法」「跑回归」「接场景」还是「查仿真起不来」。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过](images/diag_as_how.png)

**读图结论**：从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 先跑通 → 换后端看感知 → 调配置与频率 → 接入新场景 / 机器人
- 每列给第一步命令与通过判据
- 启动后停止用 python3 scripts/stop.py，避免留下实例锁

四条路径（入口 → 通过判据）：1 先跑通：autosim --list → autosim -b fake，无 GPU、无渲染也能确认通道与坐标系；判据是进程在跑、通道有频率、位姿随指令变化。2 换后端看感知：autosim -b habitat -m nav -s empty -r turtlebot3_burger，或 -b isaac（需 ISAACLAB_PATH）、-b mujoco / gzsim -m nav；判据是 /scan /camera 有数据、频率与配置一致。3 调配置与频率：传感器不在命令行配，在 config/{backend}.yaml 的 habitat.sensors.* 里；用 --check-config / --print-config 验证，判据是 channel hz 与配置一致、校验无缺资源。4 接入新场景 / 机器人：config/robots/<profile>.yaml 与 RobotProfile，-r robot -s scene；判据是闭环跑通——下发 /cmd_vel，位姿按指令变化。所有路径的前提：先 --list 看可选项；启动后停止用 python3 scripts/stop.py，避免留下实例锁。

### 导读 · 图 0-7 和谁配合：Autosim 站在通道上，上下游都是标准通道

![对上游只说两件事：我发传感与 TF 时钟、我收 /cmd_vel；其余模块按真机同款通道接入](images/diag_as_integ.png)

**读图结论**：对上游只说两件事：我发传感与 TF 时钟、我收 /cmd_vel；其余模块按真机同款通道接入

*自制图：依据 autosim/docs 与 autosim 源码整理*

- autolink 管通道、automsgs 管类型、autonomy 管算法、autoviz 管显示
- autosim 发传感 / TF / 时钟，收 /cmd_vel
- 不实现 MapService / NavigationService / LocalizationService

五组接口：autolink 提供通道——autosim 写传感器帧、TF、时钟、位姿，读 /cmd_vel；automsgs 定义消息类型——Twist、LaserScan、Image 等，autosim 按类型编解码；autonomy 跑算法——拿 /scan /odom /tf 做定位、感知、规划，输出 /cmd_vel 回到 autosim；autoviz 只读订阅通道做显示；autodriver 与真机按同一份通道契约对照。记忆点：通道名与真机一致，所以同一套上层代码在仿真与实车之间只换配置；消息类型由 automsgs 定义。数据流上，autosim 不调用 autonomy 的任何服务，也不实现 MapService / NavigationService / LocalizationService。

### 导读 · 图 0-8 使用者导航：按你要做的事找章节

![四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过](images/diag_as_nav.png)

**读图结论**：四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 第一列是任务，第二列是章节，第三列是第一条命令，第四列是通过判据
- 第一次用从上往下走；已在用直接按任务跳章

按任务跳章：先跑通一条闭环 → 第 2 章，autosim --list → autosim -b fake，进程在跑、通道有频率；换真实场景做感知 → 第 1、2 章，autosim -b habitat -s empty -r turtlebot3_burger，/scan /points 有数据；MuJoCo / Gazebo 轻量物理 → 第 1、2 章，autosim -b mujoco / gzsim -m nav，/scan /camera 有数据；导航 / SLAM 回归 → 第 1、4 章，autosim -b habitat -m nav -s 场景名，位姿随 /cmd_vel 变化；调传感器频率与噪声 → 第 4 章，config/habitat.yaml 的 habitat.sensors.*，channel hz 与配置一致；接入新场景 / 新机器人 → 第 7 章，RobotProfile YAML 与接入四步，--check-config 通过且闭环可跑；仿真起不来 / 没数据 → 第 4、7 章，--check-config → 日志 → 单实例锁 /tmp/autosim.lock。

### 导读 · 图 0-9 功能全景：一条主干加三圈扩展，每层都在 YAML 里开关

![默认只开主干；感知、操作与数据、场景扩展各自一组 YAML 开关，按需打开](images/diag_as_scope.png)

**读图结论**：默认只开主干；感知、操作与数据、场景扩展各自一组 YAML 开关，按需打开

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 主干：七个档案都收 `/cmd_vel`；`/odom`、`/tf`、`/clock` 人人有，`/scan`、RGB-D、IMU、`/joint_states` 按档案开
- 后端：habitat / fake / mujoco / gzsim 全支持；Isaac 只收带 USD 的 turtlebot3_burger 与 husky
- 感知扩展：lidar_3d、imu、stereo、range（8 路 ToF + 2 路 cliff）、semantic、topdown、chase、六相机环视、1920×960 全景
- 操作与数据：`/joint_commands`、`/arm_controller/joint_trajectory`、`/gripper_controller/joint_trajectory`、`/autosim/object_pose`、LeRobot v2.1 采集、浏览器查看器、`/autosim/status`
- 场景扩展：`config/scenes/*.yaml`、`config/scenarios/`、TrackVLA SMPL-X 动态人体、Isaac HuNav 人群

四层放在一张图上，是为了回答「写完六路核心通道，还剩什么」。主干是任何一次启动都成立的部分：七个档案都收 /cmd_vel，出 /odom、/tf 与 /tf_static、/clock；/scan、RGB-D、IMU 与 /joint_states 按档案开（google_robot 没有 2D 激光，panda 没有 2D 激光与 IMU，test_arm 只出 odom、TF、clock 与关节状态），后端在 habitat / fake / isaac / mujoco / gzsim 之间换，Isaac 只收带 USD 的 turtlebot3_burger 与 husky。第一圈感知扩展按机器人档案默认打开或留空：google_robot 在 Habitat 下带双目、8 路 ToF 与 2 路 cliff；六相机环视与 1920×960 全景默认关闭，因为 CPU 版 Habitat 每帧 640×360 RGB 约 2 秒。第二圈操作与数据只对关节模型有意义：/joint_commands 管姿态，两条 JointTrajectory 走 MoveIt 风格的机械臂与夹爪，/autosim/object_pose 放搬运目标；LeRobot v2.1 采集把每一步写成 parquet 与视频，浏览器查看器与 /autosim/status 负责看和查。第三圈场景扩展改的是世界：新场景一份 YAML，程序化墙盒一份 scenario，动态人体在 Habitat 走 TrackVLA SMPL-X、在 Isaac 走 HuNav 并发 /hunav/agents。判断方法很简单：默认跑得起来的是主干，其余都要显式打开一块 YAML；不懂哪层属于哪圈，先看图 6-2 的控制入口与第 4 章的 sensors 键表。

---

## 第 1 章 多后端仿真桥解决什么问题？

*传感出、指令进，同步 TF 与时钟；五个后端共享同一套通道契约*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 多后端仿真桥解决什么问题？ |
| 学习目标 | 01. 说清 Autosim 只做传感器–执行器桥<br>02. 按能力位比较五个后端的代价<br>03. 按任务选择 fake / habitat / isaac / mujoco / gzsim |
| 前置知识 | ROS 2 话题与 TF 基础、机器人传感器常识 |
| 核心概念 | 传感器–执行器桥 · 五个后端 · 能力位 · slam / nav 两种模式 · 适用边界 |
| 机制 | 后端负责世界，桥接负责通道，运行时负责循环；调用方先问能力位再调协议，不依赖具体引擎。 |
| 案例 | 图 1-6 到 1-10 分别给出官方 Habitat-Sim、Isaac Sim、MuJoCo、Gazebo Sim 与伪后端 Fake 的图鉴。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 6/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章回答「它是什么、有哪五个后端、每个后端能做什么、该用哪个」。图 1-1 把五个后端的场景来源、步进与传感、真值地图、依赖与启动代价并排对照；图 1-2 是 capabilities.py 的五个能力位；图 1-3 对照 slam 与 nav 两种模式；图 1-4 给出六类任务的选型结论；图 1-5 把验证流程排成成本递增的五步；图 1-6 到图 1-10 是五个后端的图鉴：Habitat-Sim 官方视频、Fake 机制图、Isaac Sim 本仓库实截视频、MuJoCo 官方视频与 Gazebo Sim 官方缩略图。结论：autosim 只做传感器–执行器桥，选后端看「要不要渲染、要不要物理、要不要外部引擎」，不看「哪个更真」。

### 问题 · 图 1-1 五个后端：同一套通道契约，不同的世界与代价

![选后端看「要不要渲染、要不要物理、要不要外部引擎」，不看「哪个更真」](images/diag_as_backends.png)

**读图结论**：选后端看「要不要渲染、要不要物理、要不要外部引擎」，不看「哪个更真」

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 五后端都实现 WorldBackend 并调用 register()
- habitat 默认；fake 无引擎；isaac 刚体；mujoco / gzsim 轻量物理
- 选后端看要不要渲染、要不要物理、要不要外部引擎

五个后端实现同一个 WorldBackend 协议，差别只在世界与代价。habitat 是默认后端：场景来自 GLB / HM3D / empty，高渲染、导航网格约束、没有刚体，十秒级启动，依赖 Habitat-Sim。fake 是程序化世界（posts / maze / random_forest / random_room 等，靠 scenario.type 与 seed 复现），无渲染，秒级启动，不依赖任何引擎。isaac 吃 USD 资产，Kit + 可选 PhysX，完整刚体与接触，分钟级启动，需要 ISAACLAB_PATH。mujoco 把 scenario 占据栅格合并成 MJCF 墙盒（或直接用 .xml），mj_step 推进、mocap 写位姿、mj_ray 打激光，秒级启动，依赖 mujoco >= 3.1。gzsim 把 scenario 合并成 SDF 墙盒（或直接用 .sdf / .world），无头 ign gazebo -s -r，经 /world/<name>/set_pose 写位姿，墙盒射线出传感，依赖 ignition-fortress，秒级启动。选后端的标准是「要不要渲染、要不要物理、要不要外部引擎」，不是「哪个更真」。

### 问题 · 图 1-2 五个能力位：后端自己声明，调用方先问再调

![capabilities.py 的五个布尔开关，默认值随后端而不同](images/diag_as_caps.png)

**读图结论**：capabilities.py 的五个布尔开关，默认值随后端而不同

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 五个开关：surround / panorama / navmesh_map_sample / fallback_camera_tf / serialize_sensors
- habitat 与 isaac 开前三项；fake / mujoco / gzsim 只开 fallback_camera_tf
- 查询顺序：capabilities → supports_* → CAPABILITY_DEFAULTS

五个能力位是 backends/capabilities.py 里的布尔开关，默认值随后端不同：habitat 开 surround / panorama / navmesh_map_sample / serialize_sensors，关 fallback_camera_tf；isaac 开前三项，关 fallback_camera_tf 与 serialize_sensors；fake、mujoco、gzsim 只开 fallback_camera_tf，其余全关。查询顺序：backend.capabilities[name] → supports_<name> → CAPABILITY_DEFAULTS，调用方先问能力再调用，Runner 不按后端名字分支。实际作用：serialize_sensors 为真时每拍只采一个重传感器（Habitat 的 GL 采样是串行的，不这样做会拖慢整拍；Isaac 的 /scan 走 CPU 投射，关掉它 RGB 才不会饿着）；navmesh_map_sample 为假时真值地图走 FakeMap；fallback_camera_tf 为真时用回退 TF 补齐相机外参。

### 直觉 · 图 1-3 两种运行模式：谁持有 map→odom，决定你在验证什么

![slam 保留完整链路验证定位；nav 把定位摘掉，只验证规划与控制](images/diag_as_modes.png)

**读图结论**：slam 保留完整链路验证定位；nav 把定位摘掉，只验证规划与控制

*自制图：依据 autosim/docs 与 autosim 源码整理*

- slam（默认）：定位持有 map→odom，仿真只给带噪里程计
- nav：仿真直接给真值 /map 与 map→odom，验证规划与控制
- publish_map_odom 由 mode 强制，两个都发会位姿跳变

模式只有两个值，决定谁持有 map→odom。slam 模式（默认）：定位模块持有 map→odom，autosim 只提供带噪里程计与传感器数据，用来验证定位与建图；nav 模式：autosim 直接发真值 /map 与 map→odom，验证规划与控制，排查导航问题时最省时间。tf.publish_map_odom 由 mode 强制决定（nav 为真、slam 为假），两个都发会位姿跳变，表现为地图里机器人乱跳。选错模式的典型症状：slam 模式下又开了一个定位节点，两个发布者抢同一段 TF。

### 直觉 · 图 1-4 适用与不适用：六类任务，各自该用哪个后端

![左列是你的任务，中列是结论，右列是理由](images/diag_as_fit.png)

**读图结论**：左列是你的任务，中列是结论，右列是理由

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 导航 / SLAM 回归 → habitat + HM3D；纯算法联调 → fake
- 操作 / 刚体 → isaac；轻量物理 / MJCF → mujoco；SDF / 无头 → gzsim
- 不适用：需要精确轮胎打滑

六类任务逐列对照：导航与 SLAM 回归首选 habitat + MP3D/HM3D——有真实户型与渲染，激光由深度生成；纯算法联调、无 GPU 用 fake——只有平面栅格与运动学，启动秒级；机械臂与操作用 isaac——需要刚体动力学与接触；轻量物理或自定义 MJCF 用 mujoco——mj_step + mj_ray，秒级起停；SDF 世界或无头仿真用 gzsim——ign server，墙盒射线，不依赖 GPU；需要精确轮胎打滑的场景不适用——底盘是无侧滑单轨模型，轮胎力与侧滑都不建模。

### 形式化 · 图 1-5 验证阶段：五步递进，成本从低到高

![每一阶段只回答一个问题；上一阶段的判据不通过，不进下一阶段](images/diag_as_survey.png)

**读图结论**：每一阶段只回答一个问题；上一阶段的判据不通过，不进下一阶段

*自制图：依据 autosim/docs 与 autosim 源码整理*

- ① fake → ② habitat → ③ mujoco / gzsim → ④ isaac → ⑤ 真机
- 每一阶段只回答一个问题；上一阶段判据不通过不进下一阶段
- 仿真里通过不等于真机通过

验证按成本从低到高递进，每一阶段只回答一个问题：① 契约自检 · fake——无渲染，先验证通道名、坐标系、控制频率，判据是 /scan 有频率、位姿随 /cmd_vel 变化；② 场景与定位 · habitat——HM3D / GLB 真实户型，十秒级，判据是 /scan、/points 有数据且与真值地图对齐；③ 轻量物理对照 · mujoco / gzsim——MJCF + mj_step 或 SDF + ign server，秒级，判据是 /scan、/camera 有数据；④ 刚体与操作 · isaac——USD + PhysX，接触与操作，分钟级，只有带 USD 的 profile 可跑；⑤ 真机——同一套通道名、同一份 RobotProfile 描述落到实车，配置不改。上一阶段的判据不通过，不进下一阶段；仿真里通过不等于真机通过。

### 形式化 · 图 1-6 Habitat-Sim：默认后端，吃真实户型与导航网格

<video controls loop muted playsinline preload="metadata" poster="images/poster_fig_as_habitat.png" aria-label="Habitat-Sim 官方演示" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/fig_as_habitat.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接。
</video>

[播放 2K 视频](videos/fig_as_habitat.mp4) · [查看 4K 封面](images/poster_fig_as_habitat_4k.png) · [GIF 兼容版](images/fig_as_habitat.gif)

**读图结论**：官方演示（Replica 场景第一人称）：autosim 默认后端用 Habitat-Sim 吃真实户型与导航网格，高渲染、无刚体、十秒级

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*图源：Habitat-Sim 官方 docs/images/habitat_compressed.gif（MIT，截取中段场景）*

- 默认后端：config/habitat.yaml，backend: habitat，默认 mode: slam
- 场景：HM3D / GLB / empty；高渲染，导航网格约束，无刚体，十秒级
- 真值点云优先 map.ply.source，否则环视 ray-cast；动态行人由 CPU Traffic 推进
- 启动：src/autonomy/autosim/scripts/run.py -b habitat -m nav -s empty -r turtlebot3_burger

图源说明：左侧为 Habitat-Sim 官方文档的演示素材（docs/images/habitat_compressed.gif，MIT，重制为 2K H.264 视频），展示真实扫描场景的第一人称 RGB-D 视角；它不是 autosim 的运行截图，用来说明 autosim 默认后端所依赖的画面与场景质量。autosim 的 habitat 后端在 backends/habitat/simulator.py：配置 config/habitat.yaml 默认 backend: habitat、mode: slam，场景来自 HM3D 场景名、empty 或 .glb 路径，启动十秒级。它高渲染、有导航网格约束、没有刚体：URDF 默认只解析外参、TF 与 /robot_description（给 Autoviz RobotModel 用）；robot.instance: true 或 sensors.chase.enabled 时挂 kinematic AO，追尾相机只在第三人称渲染时显示 mesh，自车 RGB-D 不被挡。真值点云优先读 map.ply.source（MP3D 的 *_semantic.ply），否则环视 ray-cast；动态行人由 CPU Traffic 推进。运行示例：src/autonomy/autosim/scripts/run.py -b habitat -m nav -s empty -r turtlebot3_burger。

### 例子 · 图 1-7 假后端为什么先跑：四个理由，一条边界

![fake 不依赖 GPU 与图形栈，秒级起停，场景固定便于回归对比](images/diag_as_fake.png)

**读图结论**：fake 不依赖 GPU 与图形栈，秒级起停，场景固定便于回归对比

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 无外部引擎：程序化 world + 运动学 + 栅格 / 针孔 raycast
- config/fake.yaml 要求 scenario.enabled: true；基座默认只开 odom 与 map（叠加机器人档案后由 robots/*.yaml 打开 lidar_2d / camera / imu / chase）
- 验证的是通道与坐标系，不是视觉效果；启动：src/autonomy/autosim/scripts/run.py -b fake -m nav -s empty -r turtlebot3_burger

fake 是 autosim 自带的无引擎后端，代码全在 backends/fake/（FakeWorld、FakeMap、FakeSensor）。四个理由：无渲染——不需要 GPU 与图形栈，任何机器都能起；启动快——秒级起停，适合流水线回归；场景固定——程序化生成（posts / maze / random_forest / random_room 等），靠 scenario.type 与 seed 复现；验证的是通道与坐标系，不是视觉效果。config/fake.yaml 的默认值：mode: nav、scenario.enabled: true、obstacle_number: 100、obstacle.count: 20、spawn: [-4.0, 0.18, 0.0]；config/fake.yaml 基座本身默认只开 odom 与 map（1 Hz），lidar_2d / lidar_3d / camera / imu 为关；叠加 config/robots/_base.yaml 或具体档案后，档案会打开 lidar_2d / camera / imu / chase，最终以 --check-config 的 sensors 摘要为准。它要求 scenario.enabled: true，否则校验报 habitat.backend=fake requires habitat.scenario.enabled。边界：fake 验证契约不验证画面；换后端只改 -b，上层启动命令不变。

### 边界 · 图 1-8 Isaac Sim：USD 世界 + PhysX + Replicator

<video controls loop muted playsinline preload="metadata" poster="images/poster_fig_as_isaac.png" aria-label="Isaac Sim 本仓库实截" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/fig_as_isaac.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接。
</video>

[播放 2K 视频](videos/fig_as_isaac.mp4) · [查看 4K 封面](images/poster_fig_as_isaac_4k.png) · [GIF 兼容版](images/fig_as_isaac.gif)

**读图结论**：本仓库实截（autosim/images/isaac.gif）：Isaac Sim 渲染室内 RGB-D 经 autosim 发布到 Autoviz，右侧是 Teleop 面板

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*图源：autonomy/src/autonomy/autosim/images/isaac.gif（本仓库实截，重制为 2K H.264 视频）*

- USD 舞台：usd/worlds/InteriorAgent/kujiale_0021/kujiale_0021.usda
- Kit + 可选 PhysX；Replicator Camera 出 RGB-D（camera 30 Hz）
- 只有带 USD 的 profile 能跑：turtlebot3_burger / husky
- 启动：ISAACLAB_PATH=/workspace/isaaclab src/autonomy/autosim/scripts/run.py -b isaac -m nav

图源说明：autosim/images/isaac.gif（本仓库自带，抽帧压缩），画面是 autosim 的 isaac 后端运行时的 Autoviz 界面：Isaac Sim 渲染室内场景并出 RGB-D，Autoviz 左侧显示深度与位姿、右侧是 Teleop 面板。isaac 后端在 backends/isaac/，一文件一职责：app/、transforms.py、stage.py（SceneStage）、sensors.py（SensorSuite：RGB-D / RTX Lidar / surround）、physics.py（PhysicsContext）、articulation.py、robots/wheeled.py（WheeledDrive）、randomization.py、people.py、animation.py、world.py（IsaacWorld）。配置 config/isaac.yaml 默认 mode: nav、physics.mode: wheeled、block_motion: true、control_hz: 50、相机 30 Hz（backend: rtx）；场景路径 usd/worlds/InteriorAgent/kujiale_0021/kujiale_0021.usda。启动必须用 Kit / Isaac Lab 的 Python（run.py 自动切换），并设置 ISAACLAB_PATH；校验要求 robot.usd_robot 非空，所以只有 turtlebot3_burger 与 husky 能在 Isaac 上跑。启动：ISAACLAB_PATH=/workspace/isaaclab src/autonomy/autosim/scripts/run.py -b isaac -m nav。

### 验证 · 图 1-9 MuJoCo：mj_step + mj_ray 的轻量物理后端

<video controls loop muted playsinline preload="metadata" poster="images/poster_fig_as_mujoco.png" aria-label="MuJoCo 官方演示" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/fig_as_mujoco.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接。
</video>

[播放 2K 视频](videos/fig_as_mujoco.mp4) · [查看 4K 封面](images/poster_fig_as_mujoco_4k.png) · [GIF 兼容版](images/fig_as_mujoco.gif)

**读图结论**：官方演示（humanoid 模型）对照其物理与渲染能力；autosim 的 mujoco 后端把 scenario 变成 MJCF 墙盒，mocap 写位姿

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*图源：google-deepmind/mujoco 官方 doc/images/models/humanoid.gif（Apache-2.0，重制为 2K H.264 视频）*

- 依赖：pip install -e ".[mujoco]"（mujoco >= 3.1）
- 场景：scenario 占据栅格合并成 MJCF 墙盒，或 -s 直接给 .xml（config/mujoco/room.xml）
- 步进：mj_step + mocap 写位姿；激光 mj_ray；RGB-D 优先 Renderer(EGL)，失败回退针孔 mj_ray
- 默认：config/mujoco.yaml，timestep 0.002、block_motion false；启动：src/autonomy/autosim/scripts/run.py -b mujoco -m nav

图源说明：google-deepmind/mujoco 官方仓库 doc/images/models/humanoid.gif（Apache-2.0，抽帧压缩），用它对照 MuJoCo 的刚体物理与渲染能力，不是 autosim 的运行截图。autosim 的 mujoco 后端（backends/mujoco/，测试 tests/test_mujoco.py）把 autosim 的 scenario 占据栅格合并成 MJCF 墙盒——同行连续占据格合为一个盒，减少几何数；habitat.path 指向 .xml 时直接加载手写 MJCF（示例 config/mujoco/room.xml）。步进用 mj_step，机器人是 mocap body，位姿由 Runner 的差速植物写入（与 fake 同一契约）；2D / 3D 激光走 mj_ray；RGB-D 优先 mujoco.Renderer（需 MUJOCO_GL=egl），失败回退针孔 mj_ray。配置 config/mujoco.yaml 默认 mode: nav、timestep: 0.002、block_motion: false、默认开 lidar_2d（15 Hz）/ camera（15 Hz）/ imu（200 Hz）；YAML 里的 spawn 若落在占据格，ensure_lidar_spawn 会挪到最近空闲格。安装 pip install -e ".[mujoco]"（mujoco >= 3.1），启动 src/autonomy/autosim/scripts/run.py -b mujoco -m nav，可加 -s .../config/mujoco/room.xml。边界：它是轻量物理与场景对照，机器人仍是 kinematic 底盘，不做关节动力学，不替代 Isaac 的刚体与接触。

### 验证 · 图 1-10 Gazebo Sim：SDF 世界 + 无头 ign server

![官方示例缩略图（Tugbot in Warehouse）：autosim 的 gzsim 后端无头运行 ignition-fortress，SDF 墙盒出传感，set_pose 写位姿](images/fig_as_gzsim.png)

**读图结论**：官方示例缩略图（Tugbot in Warehouse）：autosim 的 gzsim 后端无头运行 ignition-fortress，SDF 墙盒出传感，set_pose 写位姿

*图源：gazebosim/gz-sim 官方 examples 缩略图（Apache-2.0）*

- 依赖系统包 ignition-fortress（ign gazebo）
- 场景：scenario 占据栅格 → SDF 墙盒，或 -s 直接给 .sdf / .world（config/gzsim/room.sdf）
- 无头 ign gazebo -s -r；位姿经 /world/<name>/set_pose 写入模型 robot
- 传感：2D/3D 激光与 RGB-D 对同一套 SDF 墙盒做射线；默认 timestep 0.004、block_motion false

图源说明：gazebosim/gz-sim 官方示例缩略图 examples/worlds/thumbnails/OpenRobotics.Tugbot in Warehouse.png（Apache-2.0），用来说明 Gazebo Sim 的 SDF 世界与可视化能力，不是 autosim 的运行截图。autosim 的 gzsim 后端（backends/gzsim/，测试 tests/test_gzsim.py）把 scenario 占据栅格合并成 SDF 墙盒；habitat.path 指向 .sdf / .world 时直接加载（示例 config/gzsim/room.sdf）。它以无头 server 方式启动 ign gazebo -s -r，位姿经 /world/<name>/set_pose 服务写入名为 robot 的模型；2D/3D 激光与 RGB-D 对同一套 SDF 墙盒做平面 / 针孔射线（本环境 Fortress GPU 传感器不稳定，所以不走 GPU 传感器）。配置 config/gzsim.yaml 默认 mode: nav、timestep: 0.004、block_motion: false，默认开 lidar_2d / camera / imu；spawn 落在占据格同样由 ensure_lidar_spawn 挪到空闲格。依赖系统包 ignition-fortress（确认 ign gazebo 可用）；启动 src/autonomy/autosim/scripts/run.py -b gzsim -m nav，可加 -s .../config/gzsim/room.sdf。排障：若报 did not advertise .../set_pose，用 ign service -l 确认服务发现（约 2 s），并检查没有残留 ign gazebo 占用分区。边界：与 MuJoCo 一样是 kinematic 底盘，只做世界与传感。

---

### 小结 · 第 1 章复盘：认识 Autosim

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 同一套调用适配多个后端 | 能力位 + WorldBackend 协议 | 图 1-1 / 1-2 逐项核对 |
| 先低成本跑通再换引擎 | fake 先行、成本递增的五步验证 | 图 1-5 与图 1-7 核对 |

**常见误解**

- × 把仿真器当成算法验证的充分条件
- × 只看「哪个更真」，不看渲染、物理与启动代价

**验证判据**

- ✓ 说出五个后端各自的能力与依赖
- ✓ 按能力位为三类任务各选一个后端
- ✓ 用图 1-5 排出验证成本递增的五步

**本章总结**

Autosim 的边界是桥不是世界：换后端只换世界与代价，通道契约与调用方式保持不变。

**遗留问题与待确认**

- 外部引擎官方图仅作对照，非 autosim 运行截图
- 真实硬件在环的时延与同步误差未在教材中量化，待确认

**下一章**：[第 2 章 怎样用最短路径看到第一条仿真链路？](#第-2-章-怎样用最短路径看到第一条仿真链路)

---

## 第 2 章 怎样用最短路径看到第一条仿真链路？

*先用 fake 把一条感知到控制的链路跑通，再决定是否换后端*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 怎样用最短路径看到第一条仿真链路？ |
| 学习目标 | 01. 完成三条前置检查<br>02. 按三步启动并识别两个入口<br>03. 用四项检查判断从「在跑」到「能控」 |
| 前置知识 | Linux 命令行与 Python 环境；Autolink 通道基本观察命令 |
| 核心概念 | fake 先行 · 三步启动 · 两个入口 · 四项检查 · 启动失败四模式 |
| 机制 | 按「先仿真、再整栈、最后验证」启动；整栈初始化需要立刻拿到传感器数据，所以顺序不能反。 |
| 案例 | 图 2-3 给出四项检查与通过判据，图 2-4 汇总启动阶段四个失败模式。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章以使用者视角走一遍最短路径：fake 先行。图 2-1 列出三条前置条件；代码页给出三步启动（先起仿真、再起整栈、最后验证）；图 2-2 是两个入口与各自参数；图 2-3 是四项检查与通过判据；图 2-4 是启动阶段四个失败模式。顺序不能反：整栈启动时定位需要立刻拿到传感器数据，否则初始化阶段就失败。

### 问题 · 图 2-1 前置条件：三件事先确认，再谈启动

![缺 Python 依赖先报导入错误；缺引擎依赖在启动时报错；先跑 fake 把「配置错」与「引擎错」分开](images/diag_as_pre.png)

**读图结论**：缺 Python 依赖先报导入错误；缺引擎依赖在启动时报错；先跑 fake 把「配置错」与「引擎错」分开

*自制图：依据 autosim/docs 与 autosim 源码整理*

- Python 依赖：pip install -e ".[dev]"
- 引擎依赖：habitat / mujoco / isaac 各自 extras；gzsim 装 ignition-fortress
- 先跑 fake 确认链路：把配置错与引擎错分开

三条前置条件各有原因。① Python 依赖可用：autosim 是 Python 包并依赖 autolink / automsgs 的 Python 模块，装 pip install -e ".[dev]"；缺依赖时先报导入错误，轮不到看仿真。② 所选后端的引擎依赖就绪：habitat 装 pip install -e ".[habitat]"，mujoco 装 pip install -e ".[mujoco]"（mujoco >= 3.1），gzsim 装系统包 ignition-fortress，isaac 要 Isaac Lab 与 ISAACLAB_PATH=/workspace/isaaclab。③ 先跑 fake 后端确认链路：fake 要求 scenario.enabled: true，无渲染，能把「配置错」与「引擎错」分开。前两条是环境，第三条是方法：先假后真，fake 验证的是通道与坐标系，不是视觉效果。

### 直觉 · 三步启动

```bash
# 1. 启动仿真（先用 fake：无渲染、秒级；也可换 -b habitat / mujoco / gzsim / isaac）
src/autonomy/autosim/scripts/run.py -b fake -m nav -s empty -r turtlebot3_burger

# 2. 启动整栈
autolink launch start autonomy/system/launch/sim_fullstack.launch

# 3. 验证（带 turtlebot3 档案时 /scan /odom /clock 都有数据）
autolink channel echo /odom --once
autolink channel hz /clock
```

**要点**

- 先起仿真、再起整栈：整栈启动时定位需要立刻拿到传感器数据
- `scripts/run.py` 是容器内的日常入口，自动准备环境、别名与默认值；`python3 -m autosim` 参数最全，但要求已装 automsgs / autolink
- 带 `-r turtlebot3_burger`（或 run.py 默认 `turtlebot3`）时，`_base` 档案打开 camera / lidar_2d / imu / chase；只给 `-b fake` 且不叠加档案（如直接 `python3 -m autosim -b fake`）时，基座预设只开 odom
- fake 的 camera / chase 是 CPU 射线，本机实测约 100 ms/帧，会把 /scan 拖到几 Hz；要验 15 Hz 激光换 habitat，或先关 camera / chase
- `--check-config` 与 `--print-config` 不起仿真就能验证配置

三步的顺序不能反：先起仿真、再起整栈，因为整栈启动时定位需要立刻拿到传感器数据，否则会在初始化阶段失败。步骤 1 先用 fake（无渲染、秒级）；要真实场景换 src/autonomy/autosim/scripts/run.py -b habitat -m nav -s empty -r turtlebot3_burger，要轻量物理换 -b mujoco 或 -b gzsim，要刚体换 -b isaac（需 ISAACLAB_PATH）。容器内优先用 run.py：它会准备 PYTHONPATH、LD_LIBRARY_PATH 与 autolink，再拼成 --config 传给 Runner；裸 python3 -m autosim 参数最全，但要求当前 Python 已装 automsgs / autolink。第三步的验证：带 turtlebot3 档案时 /scan /odom /clock 都有；只给 `-b fake` 且不叠加档案时只开 odom，先看 /odom 与 /clock。只有看到通道有频率、位姿随指令变化，才算闭环跑通。

### 形式化 · 图 2-2 两个入口：python3 -m autosim 与 scripts/run.py

![直接进 Runner 参数最全；包装脚本多了别名、默认值与同名环境变量](images/diag_as_entry.png)

**读图结论**：直接进 Runner 参数最全；包装脚本多了别名、默认值与同名环境变量

*自制图：依据 autosim/docs 与 autosim 源码整理*

- `python3 -m autosim`：参数最全，含 --list / --check-config / --print-config；不读环境变量，要求当前 Python 已装 automsgs / autolink
- `scripts/run.py`：自动准备 PYTHONPATH / LD_LIBRARY_PATH / autolink；别名 tb3 / go2 / g1，默认 -s kEZ7cmS4wCh -r turtlebot3，读同名环境变量
- `scripts/run.sh` 是 run.py 的薄包装：优先 /opt/venv/bin/python3，否则 /usr/bin/python3

两个入口通向同一个 Runner。python3 -m autosim 参数最全：-b / -m / -s / -r / -p / -c、--list、--check-config、--print-config，适合定位配置与后端问题，且不读取环境变量；容器内直接用会缺 automsgs / autolink，需走 /opt/venv 并设置 PYTHONPATH，或改用 scripts/run.py。scripts/run.py 是日常启动用的包装脚本：多了别名 tb3 → turtlebot3_burger、go2 → unitree_go2、g1 → unitree_g1，默认 -b habitat -m slam -s kEZ7cmS4wCh -r turtlebot3，读取 BACKEND / MODE / SCENE / ROBOT / PEOPLE / CONFIG 环境变量，并把参数拼成 --config 传给 Runner。scripts/run.sh 只是 run.py 的薄包装：优先用 /opt/venv/bin/python3，否则 /usr/bin/python3。直接用 python3 -m autosim 时机器人名要写完整 profile 名（turtlebot3_burger，而不是 turtlebot3）。

### 例子 · 图 2-3 期望输出：四项检查，从「在跑」到「能控」

![前三条证明数据在流，第四条是闭环验证：只有「指令到动作」通了，链路才算完整](images/diag_as_check.png)

**读图结论**：前三条证明数据在流，第四条是闭环验证：只有「指令到动作」通了，链路才算完整

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 在跑：进程存在
- 有数据：`autolink channel hz <扫描通道>` 频率与配置一致
- 有位姿：`autolink channel echo <位姿通道>` 数值随移动变化
- 能控制：下发速度，位姿按指令变化

四项检查按顺序：① 仿真在跑——进程列表里能看到 autosim 进程（或 scripts/run.py 拉起的引擎进程）；② 有数据——autolink channel hz /scan（或 /camera、/clock）频率与 config 里的 rate_hz 一致；③ 有位姿——autolink channel echo /odom --once 数值合理，移动时变化；④ 能控制——用 Teleop 或 autolink channel echo /cmd_vel 检查控制端类型与 autosim 的 cmd_vel_type 一致（默认 twist_stamped），下发速度后位姿按指令变化。前三条证明数据在流，第四条是闭环验证：只有「指令到动作」通了，链路才算完整。

### 边界 · 图 2-4 快速开始失败模式：四个现象，四条处理

![启动阶段的问题大多不是算法，而是资源、能力声明、通道消费与看门狗](images/diag_as_failfast.png)

**读图结论**：启动阶段的问题大多不是算法，而是资源、能力声明、通道消费与看门狗

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 启动报缺资源 → 场景文件路径错，核对配置里的资源根
- 无传感器数据 → sensors.*.enabled 为 false，在 config/{backend}.yaml 打开
- 位姿不动 → cmd_vel_type 写错，改为 twist_stamped 并确认类型一致
- 间歇停车 → 看门狗超时，提高控制频率或放宽 watchdog_sec

启动阶段的四个常见现象：启动报缺资源——场景文件路径错，核对配置里的资源根（-s 的路径或 scene YAML 里的文件路径）；无传感器数据——先看 --check-config 的 sensors 摘要；基座 fake 默认只开 odom，叠加机器人档案后会打开 camera / lidar_2d / imu / chase，缺哪个再改对应 sensors.*.enabled；位姿不动——cmd_vel_type 与发布端类型不一致（写成裸 Twist 时字节布局不同，解出 NaN，且不报错），改为 twist_stamped；间歇停车——看门狗超时，提高控制频率或放宽 watchdog_sec（默认 0.5 s）。先 --check-config 再启动，能把资源与配置问题挡在引擎启动之前。

---

### 小结 · 第 2 章复盘：快速开始

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 整栈启动不超时 | 顺序约束：仿真先于整栈 | 图 2-4 失败模式核对 |
| 链路真的能控 | 四项检查从在跑到能控 | 图 2-3 逐项验收 |

**常见误解**

- × 先起整栈再起仿真，定位初始化失败
- × 看到进程在跑就以为感知到控制已经通

**验证判据**

- ✓ 复现三步启动
- ✓ 对照图 2-3 四项检查逐项通过
- ✓ 按图 2-4 排查一次启动失败

**本章总结**

最短路径的目标不是看到画面，而是跑通从传感器数据到控制指令的完整链路。

**遗留问题与待确认**

- 四项检查的具体阈值随配置变化，以 --print-config 输出为准，待确认

**下一章**：[第 3 章 后端、桥接、运行时各负责什么？](#第-3-章-后端桥接运行时各负责什么)

---

## 第 3 章 后端、桥接、运行时各负责什么？

*后端负责世界，桥接负责通道，运行时负责循环与生命周期*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 后端、桥接、运行时各负责什么？ |
| 学习目标 | 01. 画出三层结构和一个协议五个后端<br>02. 解释后端注册与能力声明<br>03. 说清主循环五步与 dt_eff 时间账 |
| 前置知识 | 第 1–2 章后端与启动；Python 模块与固定步长概念 |
| 核心概念 | 三层结构 · 后端注册 · 通道分层 · 主循环五步 · dt_eff 步长裁剪 |
| 机制 | 运行时每步读指令、推进、采样、发布；后端之间互不可见，桥接统一通道，dt_eff 由时间账裁剪到 0.25 s 上限。 |
| 案例 | 视频 3-6 演示一圈主循环五步，视频 3-9 演示有效步长上限如何裁掉多余时间。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章拆开 autosim 的三层：后端、桥接、运行时。图 3-1 是三层结构；图 3-2 是架构总图（一个协议、五个后端、同一条桥）；图 3-3 是后端注册机制（注册表、能力声明、协议三个文件）；图 3-4 是桥接通道约定；图 3-5 是三个决定能不能动起来的细节；视频 3-6 与图 3-7 是主循环五步与看门狗分支；图 3-8 深入一步推进的时间账，视频 3-9 演示有效步长的上限怎么裁；图 3-10 说明 MuJoCo 与 Gazebo Sim 这两个后端是怎么接进来的。贯穿全章的一句话：后端之间互不可见，桥接统一通道，运行时决定节奏。

### 问题 · 图 3-1 三层结构：后端负责世界，桥接负责通道，运行时负责节奏

![后端之间不可见彼此的差异；桥接把它们统一成同一套通道；运行时决定节奏与安全](images/diag_as_layers.png)

**读图结论**：后端之间不可见彼此的差异；桥接把它们统一成同一套通道；运行时决定节奏与安全

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 运行时：固定周期、看门狗、生命周期
- 桥接：传感器写通道，/cmd_vel 读通道，可开关可改名
- 后端：habitat / fake / isaac / mujoco / gzsim，各自 register()

三层从上到下：运行时（runtime）决定「什么时候做」——推进循环按固定控制周期步进、超时后用真实经过时间且上限 0.25 s、看门狗断流按减速度刹停、生命周期与单实例锁；桥接（bridge）决定「数据走哪条通道」——把传感器读成通道消息（/scan、/points、/tf、/clock 等），把 /cmd_vel 读成指令，每路可单独开关与改名；后端（backends）决定「世界长什么样」——habitat（HM3D / empty / .glb）、fake（程序化世界，无渲染）、isaac（USD + PhysX）、mujoco（MJCF + mj_step）、gzsim（SDF + ign server）。后端之间不可见彼此的差异，共享逻辑放在 scene/ 与 bridge/；runner 只依赖 WorldBackend 协议。

### 问题 · 图 3-2 Autosim 架构：一个协议、五个后端、同一条桥

![后端自我注册并实现 WorldBackend 协议；桥接把传感器写成通道、把 /cmd_vel 读成指令；运行时统一推进](images/diag_autosim_arch.png)

**读图结论**：后端自我注册并实现 WorldBackend 协议；桥接把传感器写成通道、把 /cmd_vel 读成指令；运行时统一推进

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 一个协议：WorldBackend 六个方法，可选能力用 supports_* 声明
- 五个后端：habitat / fake / isaac / mujoco / gzsim，均 register()
- 同一条桥：传感器写通道、/cmd_vel 读通道，运行时统一推进

架构总图：右侧五个后端盒子是 habitat（默认）、fake、isaac、mujoco、gzsim，都实现 WorldBackend 并调用 register()，差异只在世界与代价；中间是桥接层，把传感器写成通道、把 /cmd_vel 读成指令；左侧是运行时，负责固定周期推进、看门狗与生命周期。WorldBackend 六个方法：reset(x, y, yaw)、set_pose(x, y, yaw)、pose()、step()（允许空实现）、eye_height()、linspace_angles(...)；可选能力用 supports_* 声明，调用方先问能力再调用。这条约定让 Runner 不按后端名字分支，也让 fake 可以只实现必需方法，不必伪造不支持的传感器。

### 形式化 · 图 3-3 后端注册机制：一张表、一组能力位、一份协议

![能力声明让 Runner 不按后端名分支：调用方先问能力，再调用](images/diag_as_registry.png)

**读图结论**：能力声明让 Runner 不按后端名分支：调用方先问能力，再调用

*自制图：依据 autosim/docs 与 autosim 源码整理*

- registry.py：名字 → 工厂函数；五个后端包导入时自我注册
- capabilities.py：五个布尔开关，默认值随后端不同
- protocol.py：WorldBackend 协议，Runner 只依赖协议
- 加新后端：实现协议 + register()，不修改 Runner

三个文件各管一件事。注册表 backends/registry.py：名字到工厂函数的映射，五个后端包在导入时自我注册（backends/<name>/__init__.py 调用 register(name, create)），查不到名字就报未知后端。能力声明 backends/capabilities.py：五个布尔开关（surround / panorama / navmesh_map_sample / fallback_camera_tf / serialize_sensors），默认值随后端不同；能力声明让 Runner 不按后端名分支，调用方只查能力、不判断后端名字。协议 backends/protocol.py：WorldBackend，引擎无关的感知与位姿生命周期，runner 只依赖协议。记住依赖方向：runner → 协议 ← 后端；加一个新后端，只需要实现协议、声明能力并在导入时 register()，不需要在 Runner 里加分支。

### 形式化 · 图 3-4 桥接通道约定：六个核心通道打底，扩展层按需叠加

![核心六路默认打开，扩展按机器人档案与实验目标逐项打开；每路可单独开关与改名](images/diag_as_channels.png)

**读图结论**：核心六路默认打开，扩展按机器人档案与实验目标逐项打开；每路可单独开关与改名

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 核心六路（默认开）：读 cmd_vel → /cmd_vel；写 odom → /odom、lidar_2d → /scan、camera → /camera/rgb|depth/image_raw + /camera/camera_info、tf → /tf 与 /tf_static、clock → /clock
- 感知扩展（按档案开）：lidar_3d → /points、imu → /imu、stereo → /camera/left|right、range → /tof/* 与 /cliff/*、semantic、topdown、chase、surround、panorama
- 控制扩展（按档案开）：joint_command → /joint_commands、arm/gripper trajectory、object_pose；诊断：joint_states、/autosim/status；真值：/gt/pose（默认关）

缺省值取自 config/habitat.yaml，方向只有两条：传感器写通道，/cmd_vel 读通道；配置里每个通道可以单独开关与改名。最小可跑集合是六个核心通道：cmd_vel 读 /cmd_vel（开，twist_stamped）；odom 写 /odom；lidar_2d 写 /scan（开，15 Hz、360 束、$\pm\pi$、0.1–30 米、噪声 0）；camera 写 RGB、深度与 camera_info；tf 写 /tf 与 /tf_static（publish_map_odom 由 mode 强制决定）；clock 写 /clock。其余都归扩展层：lidar_3d 写 /points，默认关，需要 URDF 有 laser_link；imu 写 /imu；stereo 只有 google_robot 默认开，range 按 sensors.range.sensors 的顺序建 range_0…range_n、只有 google_robot 默认开 8 路 ToF 与 2 路 cliff；两者都只在 Habitat 生效，换后端自动关；semantic、topdown、chase 与六相机环视各自一块开关；关节模型再叠 joint_command 与两条 JointTrajectory。通道名与真机一致，下游不区分来源；两个都发 map→odom 会位姿跳变。要加一路相机，改配置并确认下游订阅的名字一致即可。

### 形式化 · 图 3-5 三个决定能不能动起来的细节，加一条物理约束

![调错不会报错，只会表现为「不动」「间歇停」或「贴墙被整条丢弃」](images/diag_as_details.png)

**读图结论**：调错不会报错，只会表现为「不动」「间歇停」或「贴墙被整条丢弃」

*自制图：依据 autosim/docs 与 autosim 源码整理*

- cmd_vel_type：twist_stamped；写成裸 Twist 解出 NaN，机器人不动且不报错
- watchdog_sec：0.5 s；0 表示立即停，调太大失联后继续滑行
- control_hz：50；与控制器 20 Hz 不冲突，但改变指令生效颗粒度
- block_motion：habitat / isaac 默认 true；mujoco / gzsim 默认 false，仍是 kinematic 底盘

调错不会报错，只会表现为「不动」「间歇停」或「贴墙被整条丢弃」。cmd_vel_type：写 twist_stamped；写成裸 Twist 时读到另一套字节布局，解出 NaN，机器人一格都不动，而且不报错——改协议时要同步改这里。watchdog_sec：0.5 秒；大于该值没收到指令就停，调太大会在失联后继续滑行，0 表示立即停。control_hz：50（20 ms 一拍，允许范围 [15, 1000]，越界启动即报错）；与控制器 20 Hz 不冲突，但会改变指令生效的颗粒度。block_motion：habitat / isaac 默认 true，mujoco / gzsim 默认 false——Habitat 没有物理引擎，越出导航网格或地图的指令整条拒绝；代价是贴墙动作可能被整条丢弃，而不是擦着墙过去。MuJoCo / Gazebo 默认不拦，但仍是运动学底盘。

### 边界 · 图 3-6 视频：一步推进的主循环，五步一圈

<video controls loop muted playsinline preload="metadata" poster="images/poster_gif_as_loop.png" aria-label="主循环五步动画" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/gif_as_loop.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接。
</video>

[播放 2K 视频](videos/gif_as_loop.mp4) · [查看 4K 封面](images/poster_gif_as_loop_4k.png) · [GIF 兼容版](images/gif_as_loop.gif)

**读图结论**：顺序固定：把「发布」放到「推进」之前，上层就会拿到上一帧，表现为控制滞后一拍

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制图：依据 autosim/docs 与 autosim 源码整理*

- ① 读指令 → ② 推进 → ③ 渲染与采样 → ④ 发布 → ⑤ 等待下一步
- 顺序固定：发布放到推进之前，上层拿到上一帧，表现为控制滞后一拍
- 看门狗是独立分支：断流时清零命令，速度按减速度降到零

一步推进按固定顺序走五步：① 读指令——/cmd_vel 到达后先限幅并做速率限制；② 推进——Robot.step 更新位姿，后端 set_pose / step 同步世界；③ 渲染与采样——按各传感器 rate_hz 采样，重传感器串行化；④ 发布通道——写 /scan、/points、/tf、/clock 等；⑤ 等待下一步——按 $\mathrm{dt}_{\mathrm{eff}}$ 补偿真实经过时间，由墙钟决定，上限 0.25 s。顺序不能换：把「发布」放到「推进」之前，上层拿到的是上一帧，表现为控制滞后一拍。看门狗是独立分支：/cmd_vel 断流时不立刻停，而是不再读新指令，把命令清零后按减速度把速度降到零——清零的是命令，不是速度。

### 边界 · 图 3-7 一步推进的主循环：读指令 → 推进 → 采样 → 发布

![顺序固定：把「发布」放在「推进」之前，上层就会拿到上一帧，表现为控制滞后一拍](images/diag_autosim_flow.png)

**读图结论**：顺序固定：把「发布」放在「推进」之前，上层就会拿到上一帧，表现为控制滞后一拍

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 上方五步是固定顺序；左下是看门狗分支；右下是时间账
- `dt_eff` 只在超时后启用真实经过时间，上限 0.25 s
- 发布放推进之后，当拍数据才是本拍结果

框图把主循环与两条支路画在一页：上方五步是固定顺序，读指令 → 推进 → 采样 → 发布 → 等待下一步；左下是看门狗分支，/cmd_vel 断流时不再读新指令、按减速度把速度降到零，保证断流也能平稳刹停；右下是一步的时间账：固定控制周期步进，$\mathrm{dt}_{\mathrm{eff}}=\min(t_{\mathrm{now}}-t_{\mathrm{last}},\,0.25\,\mathrm{s})$，超上限按 0.25 s 处理，发布放推进之后，当拍数据才是本拍结果。

### 边界 · 图 3-8 深入：一步推进的时间账（dt_eff 与步长误差）

![仿真按固定控制周期推进，但超时后积分用的是真实经过时间；实时性要看实际统计](images/diag_as_time.png)

**读图结论**：仿真按固定控制周期推进，但超时后积分用的是真实经过时间；实时性要看实际统计

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 名义周期 $T=1/\mathrm{control\_hz}$，缺省 50 Hz → 20 ms
- 有效步长 $\mathrm{dt}_{\mathrm{eff}}=\min(t_{\mathrm{now}}-t_{\mathrm{last}},\,0.25\,\mathrm{s})$
- 里程计噪声 $\sigma_{\mathrm{odo}}=\eta\sqrt{s}$，路径 $s=|v|\,\Delta t+0.5\,b|\omega|\,\Delta t$
- 激光点 $p_i=(x+r_i\cos(\theta+\phi_i),\,y+r_i\sin(\theta+\phi_i))$；反投影 $X=(u-c_x)Z/f_x$，$Y=(v-c_y)Z/f_y$

这张图是排障与设计用的时间账。名义周期 $T=1/\mathrm{control\_hz}$，缺省 50 Hz 即 20 ms；有效步长 $\mathrm{dt}_{\mathrm{eff}}=\min(t_{\mathrm{now}}-t_{\mathrm{last}},\,0.25\,\mathrm{s})$，上限 0.25 s 防止一次长卡顿后机器人瞬移，代价是卡顿期间仿真慢于真实时间——所以仿真的实时性要看实际统计，而不是假定 $\Delta t=T$。同一段 $\Delta t$ 同时用于积分、TF 与里程计，三者不会各走一套时钟。节拍观测：每拍记录 cycle 耗时与周期（health.record_cycle），超时说明渲染或传感拖慢了节拍。里程计噪声 $\sigma_{\mathrm{odo}}=\eta\sqrt{s}$，路径长度 $s=|v|\,\Delta t+0.5\,b|\omega|\,\Delta t$，$\eta$ 是 odometry_noise，置 0 关闭；用平方根而不是线性累加，是因为独立误差随样本数按 $\sqrt{n}$ 增长。激光点 $p_i=(x+r_i\cos(\theta+\phi_i),\,y+r_i\sin(\theta+\phi_i))$，角度分辨率越粗，匹配约束越少；深度反投影 $X=(u-c_x)Z/f_x$，$Y=(v-c_y)Z/f_y$，内参与真机不一致，点云到真机会整体伸缩。

### 边界 · 图 3-9 视频：$\mathrm{dt}_{\mathrm{eff}}=\min(t_{\mathrm{now}}-t_{\mathrm{last}},\,0.25\,\mathrm{s})$，多出来的裁掉

<video controls loop muted playsinline preload="metadata" poster="images/poster_gif_as_time.png" aria-label="dt_eff 裁剪动画" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/gif_as_time.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接。
</video>

[播放 2K 视频](videos/gif_as_time.mp4) · [查看 4K 封面](images/poster_gif_as_time_4k.png) · [GIF 兼容版](images/gif_as_time.gif)

**读图结论**：一步的时间账：固定控制周期步进；卡顿 0.40 s 之后，机器人只走 0.25 s 的路

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制视频：依据 autosim/runtime/runner.py 与 autosim/docs 整理*

- 真实经过 60 → 400 ms：250 ms 是上限
- 超过上限的部分不推进仿真，只把这一拍截在 0.25 s
- 卡顿期间仿真慢于真实时间，但不会瞬移

视频把一步的时间账画成时间轴：真实经过从 60 ms 一路涨到 400 ms；250 ms 是上限，超过的部分直接裁掉，$\mathrm{dt}_{\mathrm{eff}}=\min(t_{\mathrm{now}}-t_{\mathrm{last}},\,0.25\,\mathrm{s})$。所以卡顿 0.40 s 之后，机器人只走 0.25 s 的路——不会一步瞬移；代价是卡顿期间仿真慢于真实时间。$T=1/\mathrm{control\_hz}$ 是名义周期，缺省 50 Hz 即 20 ms；同一段 $\mathrm{dt}_{\mathrm{eff}}$ 同时用于积分、TF 与里程计，三者不会各走一套时钟。

### 验证 · 图 3-10 新增的两个后端：MuJoCo 与 Gazebo Sim 怎么接进来

![同一份 scenario 占据栅格 → 两种物理/世界格式；启动、传感、默认值各有边界](images/diag_as_newbackend.png)

**读图结论**：同一份 scenario 占据栅格 → 两种物理/世界格式；启动、传感、默认值各有边界

*自制图：依据 autosim/docs 与 autosim 源码整理*

- MuJoCo：scenario → MJCF 墙盒或 .xml；mj_step + mocap；mj_ray 激光；Renderer(EGL) 失败回退
- Gazebo Sim：scenario → SDF 墙盒或 .sdf / .world；无头 ign gazebo -s -r；/world/<name>/set_pose
- 两者都是 kinematic 底盘：位姿由 Runner 的差速植物写入，只做世界与传感
- 都不在 Runner 里加分支：实现 WorldBackend + register() + 能力位

MuJoCo 与 Gazebo Sim 是后加入的两个后端，接法完全按既有约定。MuJoCo（backends/mujoco/，config/mujoco.yaml）：依赖 mujoco >= 3.1（pip install -e ".[mujoco]"）；把 habitat.scenario 的占据栅格合并成 MJCF 墙盒，habitat.path 指向 .xml 时直接加载（示例 config/mujoco/room.xml）；mj_step 推进、mocap body 写位姿；2D/3D 激光走 mj_ray；RGB-D 优先 mujoco.Renderer（MUJOCO_GL=egl），失败回退针孔 mj_ray；timestep: 0.002、block_motion: false，默认开 lidar_2d / camera / imu。Gazebo Sim（backends/gzsim/，config/gzsim.yaml）：依赖系统包 ignition-fortress；scenario → SDF 墙盒，或 .sdf / .world 直接加载（示例 config/gzsim/room.sdf）；无头 ign gazebo -s -r，位姿经 /world/<name>/set_pose 写入名为 robot 的模型；2D/3D 激光与 RGB-D 对同一套 SDF 墙盒做射线（Fortress GPU 传感器不稳定，走 CPU）；timestep: 0.004、block_motion: false。两者的共同边界：机器人是 mocap / kinematic 底盘，不做关节动力学；spawn 落在占据格由 ensure_lidar_spawn 挪到最近空闲格；测试分别在 tests/test_mujoco.py 与 tests/test_gzsim.py。

---

### 小结 · 第 3 章复盘：仿真架构

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 五个后端可替换 | 一个协议 + 注册表 + 能力位 | 图 3-2 / 3-3 核对 |
| 主循环时间可解释 | 主循环五步 + dt_eff 裁剪 | 图 3-8 / 视频 3-9 核算 |

**常见误解**

- × 把步长当成固定 dt，忽略挂起造成的跳变
- × 让后端直接操作通道，绕过桥接层

**验证判据**

- ✓ 画出三层与一个协议五个后端
- ✓ 解释后端注册表的三个文件
- ✓ 按图 3-8 核算一次 dt_eff

**本章总结**

三层分离让五个后端可以互换；时间账让主循环在挂起与慢帧时仍可解释。

**遗留问题与待确认**

- dt_eff 上限 0.25 s 为代码常量，实机调参是否调整待确认

**下一章**：[第 4 章 同名环境变量和 YAML 谁覆盖谁？](#第-4-章-同名环境变量和-yaml-谁覆盖谁)

---

## 第 4 章 同名环境变量和 YAML 谁覆盖谁？

*九个运行参数、六处配置、五份预设；YAML 层层覆盖，先看最终生效值*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 同名环境变量和 YAML 谁覆盖谁？ |
| 学习目标 | 01. 说清九个运行参数与调错后果<br>02. 沿六个位置找到配置来源<br>03. 用 --print-config 检查频率、噪声与坐标链 |
| 前置知识 | 第 2–3 章启动与运行时；YAML 基础 |
| 核心概念 | 九个运行参数 · 六处配置 · YAML 覆盖 · 噪声缺省 · 坐标链与单实例 |
| 机制 | 配置按命令行、环境变量、预设 YAML、robot YAML 层层合并；最终值以 --print-config 为准。 |
| 案例 | 图 4-3 对照五个预设与频率时序，图 4-4 给出噪声缺省值，图 4-5 标出坐标链与单实例约束。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章所有数字取自 autosim/config/*.yaml 与 config/robots/*.yaml，不是示意值。图 4-1 逐项列出 python -m autosim 的九个参数与调错后果；图 4-2 说明配置放在哪六个位置；图 4-3 用六张指标卡给出频率时序与五份预设的差异；图 4-4 给出噪声缺省值；图 4-5 是坐标链与单实例约束。一句话：先 --print-config 看最终生效值，再谈调参。

### 问题 · 图 4-1 运行参数：python -m autosim 的九个参数

![环境变量 BACKEND / MODE / SCENE / ROBOT / PEOPLE 仅 scripts/run.py 读取](images/diag_as_cli.png)

**读图结论**：环境变量 BACKEND / MODE / SCENE / ROBOT / PEOPLE 仅 scripts/run.py 读取

*自制图：依据 autosim/docs 与 autosim 源码整理*

- -b 五选一：habitat（默认）/ fake / isaac / mujoco / gzsim；给了 -c 则忽略 -b
- -m 默认 slam；nav 发真值地图，slam 由定位持有 map→odom
- -s 场景名 / YAML / .glb / .usd / .xml / .sdf / .world / empty
- -r 不设命令行默认，取配置里的 robot.profile（habitat 默认 turtlebot3_burger）；-p 是 0/1 开关不是人数
- --list / --check-config / --print-config 三个无副作用开关；环境变量只在 scripts/run.py 生效

九个参数逐项记忆。-b / --backend 五选一：habitat（默认）/ fake / isaac / mujoco / gzsim，选基座配置 config/{backend}.yaml；给了 -c 则忽略 -b。-c / --config 默认 config/{backend}.yaml，直接指定基座 YAML，文件里的 extends 仍会叠加场景与机器人片段。-m / --mode 默认 slam；nav 发真值地图，slam 由定位持有 map→odom，选错会与定位抢 TF、位姿跳变。-s / --scene 可以是场景名、场景 YAML、.glb / .usd、mujoco 的 .xml、gzsim 的 .sdf / .world，或 empty。-r / --robot 不设命令行默认，取配置里的 robot.profile（habitat 默认 turtlebot3_burger），也可以是机器人名或机器人 YAML 路径，与场景尺度不符时陷地或悬空。-p / --people 是 0/1 开关，不是人数，当成人数填 5 会被解析拒绝。-l / --list 列出可用后端、模式、场景与机器人后退出；--check-config 校验合成后的配置与每个引用资源，不启引擎；--print-config 打印合成后的配置 YAML 后退出。环境变量 BACKEND / MODE / SCENE / ROBOT / PEOPLE 只有 scripts/run.py 会读，python -m autosim 不读。

### 形式化 · 图 4-2 配置怎么组织：六个位置，各放各的东西

![habitat.yaml 用 extends: scenes/kEZ7cmS4wCh.yaml 把场景拼进来：预设管后端与传感器，场景文件管几何](images/diag_as_cfg.png)

**读图结论**：habitat.yaml 用 extends: scenes/kEZ7cmS4wCh.yaml 把场景拼进来：预设管后端与传感器，场景文件管几何

*自制图：依据 autosim/docs 与 autosim 源码整理*

- config/{backend}.yaml：五份预设，管后端、模式、传感器清单与平台私有块
- config/robots/*.yaml：机器人描述（公共块 _base.yaml）
- config/scenes/*.yaml：场景清单；config/scenarios/：场景与任务组合（extends fake）
- config/mujoco/room.xml · config/gzsim/room.sdf：手写场景示例
- usd/（仓库根，不在 config 下）：Isaac 资产

配置放在六个位置。config/{backend}.yaml 是五份后端预设：habitat / fake / isaac / mujoco / gzsim，管后端、模式、传感器清单与平台私有块（如 mujoco / gzsim 的 timestep 与 block_motion）。config/robots/*.yaml 是机器人描述，与 robot/profiles.py 的 profile 配合，公共块在 robots/_base.yaml。config/scenes/*.yaml 是场景清单，一个场景一个文件（可用 AUTOSIM_SCENE_ROOT 覆盖根目录）。config/scenarios/ 是场景与任务的组合（coverage 等，用 extends fake）。config/mujoco/room.xml 与 config/gzsim/room.sdf 是手写场景示例。usd/ 在仓库根、不在 config 下，放 Isaac 场景与机器人 USD 资产。habitat.yaml 用 extends: scenes/kEZ7cmS4wCh.yaml 把场景拼进来：预设负责后端与传感器，场景文件负责几何。配置层层覆盖：-c 指定基础 YAML，文件里的 extends 再指向场景或机器人片段，后面的覆盖前面的。

### 形式化 · 图 4-3 五个预设与频率时序：同一套 YAML 结构，不同的引擎与代价

![IMU 200 Hz、推进 50 Hz、视觉与激光 15 Hz、地图重发 1 Hz](images/diag_as_presets.png)

**读图结论**：IMU 200 Hz、推进 50 Hz、视觉与激光 15 Hz、地图重发 1 Hz

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 50 Hz 推进 · 0.5 s 看门狗 · 200 Hz IMU · 15 Hz 激光 · 15 Hz 相机（isaac 30 Hz）· 1 Hz 地图重发
- 五份预设：fake 秒级 · habitat 十秒级 · isaac 分钟级 · mujoco / gzsim 秒级
- 传感器默认开关：基座 fake 只开 odom / map；其余四份默认开 lidar_2d + camera + imu；叠加 robots/_base.yaml 后七个档案都会打开 camera / lidar_2d / imu / chase
- fake / mujoco / gzsim 需要 scenario 或场景文件

同一份 YAML 结构里的几个频率差两个数量级：推进 control_hz 50 Hz（20 ms 一拍）、看门狗 watchdog_sec 0.5 s、IMU 200 Hz、二维激光 15 Hz、相机（图像与深度）15 Hz（isaac 预设 30 Hz）、GT 占据栅格重发 1 Hz。视觉为什么不是 30 Hz：habitat.yaml 注释写明 Habitat 渲染单帧 20–40 ms，30 Hz 会压垮传感 worker，症状是画面卡顿而 /scan 仍稳定在 15 Hz。五份预设的差别在引擎与代价：fake 一阶差速、无引擎（秒级）；habitat 导航网格、无刚体（十秒级）；isaac 刚体物理（分钟级）；mujoco / gzsim 轻量物理（秒级，timestep 0.002 / 0.004）。传感器默认开关随预设不同：habitat / isaac / mujoco / gzsim 基座默认开 lidar_2d + camera + imu，fake 基座只开 odom 与 map；但叠加 config/robots/_base.yaml 后，七个档案都会再打开 camera / lidar_2d / imu / chase，最终以 --check-config 的 sensors 摘要为准。fake 要求 scenario.enabled: true，否则校验报 habitat.backend=fake requires habitat.scenario.enabled；控制频率与看门狗必须匹配，控制频率掉到 2 Hz 以下会被判超时停车。

### 例子 · 图 4-4 噪声的缺省值：默认仿真「太干净」

![所有缺省值取自 config/habitat.yaml；加噪是主动选项，不是默认行为](images/diag_as_noise.png)

**读图结论**：所有缺省值取自 config/habitat.yaml；加噪是主动选项，不是默认行为

*自制图：依据 autosim/docs 与 autosim 源码整理*

- lidar_2d.noise 0.0 · camera.noise.depth 0.0 · odom.noise 0.0
- imu.noise.gyro / accel = 0.01 / 0.05：唯一带噪声的传感器
- imu.noise.gyro_bias / accel_bias = 0.001 / 0.01：启动时抽一次常值偏置
- 加噪是主动选项；默认仿真太干净，通过不代表真机通过

缺省值全部取自 config/habitat.yaml：lidar_2d.noise 0.0（测距无高斯噪声）、camera.noise.depth 0.0（深度无噪声）、odom.noise 0.0（slam 模式下里程计与真值对齐）、imu.noise.gyro / accel 0.01 / 0.05（唯一带噪声的传感器）、imu.noise.gyro_bias / accel_bias 0.001 / 0.01（启动时抽一次常值偏置）。加噪是主动选项，默认的仿真会「太干净」——直线能走成直线，激光没有抖动。另外 Habitat 没有物理 IMU，IMU 是按 REP-145 的重力分量合成的：水平姿态下 $f_z=a_z+g$，gravity: 0 退化成纯运动学 IMU；用它验证估计器没问题，用它验证 IMU 噪声模型则不合适。在仿真里通过不代表在真机上通过：噪声下的鲁棒性必须在真机验证。

### 边界 · 图 4-5 坐标链与单实例约束：两件启动前必须对的事

![坐标链少一层，RViz 里 base_link 以下的传感器全都会找不到父帧](images/diag_as_coord.png)

**读图结论**：坐标链少一层，RViz 里 base_link 以下的传感器全都会找不到父帧

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 坐标链：map → odom → base_footprint → base_link
- odom.child_frame 是 base_footprint，不是 base_link
- 少一层：base_link 以下的传感器找不到父帧
- 单实例锁 /tmp/autosim.lock，可用 AUTOSIM_INSTANCE_LOCK_PATH 改写

坐标链必须从第一段就对：map → odom → base_footprint → base_link。odom.child_frame 是 base_footprint，不是 base_link；链上少一层，RViz 里 base_link 以下的传感器全都会找不到父帧，表现为点云堆在原点。单实例：锁文件 /tmp/autosim.lock，可用 AUTOSIM_INSTANCE_LOCK_PATH 改写；第二个实例启动会直接失败，而不是悄悄抢通道。并行跑多用例时，每个实例要给不同的锁路径与通道命名空间（通道名要带命名空间，否则两台机器人互相收到对方的速度指令）。

---

### 小结 · 第 4 章复盘：配置与参数

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 配置来源可追溯 | 六处位置 + 层层覆盖 + print-config | 图 4-2 / 4-3 与命令输出核对 |
| 坐标链不冲突 | 单实例约束与 TF 约定 | 图 4-5 两项检查 |

**常见误解**

- × 只看命令行而忽略同名环境变量覆盖
- × 默认噪声太干净却以为算法很稳

**验证判据**

- ✓ 用 --print-config 打印一次最终配置
- ✓ 按图 4-1 核对九个参数
- ✓ 按图 4-5 检查坐标链与单实例

**本章总结**

调参的第一步不是改值，而是确认最终生效值；频率、噪声与坐标链是三类高风险配置。

**遗留问题与待确认**

- 各后端预设的硬件性能指标未在教材中实测，待确认

**下一章**：[第 5 章 一条速度指令怎样变成位姿？](#第-5-章-一条速度指令怎样变成位姿)

---

## 第 5 章 一条速度指令怎样变成位姿？

*WorldBackend 六个方法、底盘模型四步、看门狗与运行时抽象*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 一条速度指令怎样变成位姿？ |
| 学习目标 | 01. 说清 WorldBackend 协议六个方法与可选能力<br>02. 按四步积分算出一段差速运动<br>03. 解释看门狗在断流时的刹停行为 |
| 前置知识 | 第 3 章主循环；差速运动学与数值积分基础 |
| 核心概念 | WorldBackend 协议 · 四步积分 · 限幅与速率限制 · 看门狗 · 运行时抽象 |
| 机制 | 速度指令先限幅、再限加速度、按梯形平均求圆弧位移，最后用 ICR 闭式解更新位姿；断流时看门狗按减速度刹停。 |
| 案例 | 代码页给出四步积分与看门狗实现，图 5-2 把四步与里程计噪声画在同一页。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章讲清楚 autosim 如何把一个速度指令变成位姿。图 5-1 是 WorldBackend 协议的六个方法与可选能力；代码页给出底盘模型的四步（限幅、速率限制、梯形平均、ICR 闭式解），图 5-2 把四步与里程计噪声画在一页；代码页给出看门狗，图 5-3 是运行时与机器人抽象的四件事。

### 问题 · 图 5-1 WorldBackend 协议：六个方法，一份引擎无关的契约

![runner 只依赖协议，不按后端名字分支；fake 可以只实现必需方法，不必伪造不支持的传感器](images/diag_as_protocol.png)

**读图结论**：runner 只依赖协议，不按后端名字分支；fake 可以只实现必需方法，不必伪造不支持的传感器

*自制图：依据 autosim/docs 与 autosim 源码整理*

- reset(x, y, yaw) · set_pose(x, y, yaw) · pose() · step() · eye_height() · linspace_angles(...)
- step() 允许空实现；fake 可只实现必需方法，不必伪造不支持的传感器
- 可选能力用 supports_* 声明，调用方先问能力再调用

所有后端实现同一个 WorldBackend 协议，runner 只依赖协议，不按后端名字分支。六个方法：reset(x, y, yaw) 传送到指定位姿并清空瞬态传感器状态；set_pose(x, y, yaw) 设置平面位姿，地图坐标系 z 轴朝上；pose() 返回 (x, y, yaw)；step() 推进一个控制 tick，允许为空实现；eye_height() 返回传感器高度（米）；linspace_angles(...) 按后端的角度约定生成波束角。可选能力（环绕相机、导航网格采样、回退 TF 等）通过 supports_* 声明，调用方先问能力再调用——这条约定让 fake 后端可以只实现必需方法，而不必伪造不支持的传感器。

### 直觉 · 底盘模型：限幅 → 速率限制 → 圆弧积分

```text
# 1. 限幅
v_cmd = clip(v_cmd, -max_linear, +max_linear)
w_cmd = clip(w_cmd, -max_angular, +max_angular)

# 2. 一阶速率限制（加速 a，减速 d）
v_{k+1} = v_k + clip(v_cmd - v_k, -d*dt, +a*dt)

# 3. 梯形平均速度
v_bar = 0.5 * (v_k + v_{k+1})
w_bar = 0.5 * (w_k + w_{k+1})

# 4. ICR 闭式解（w_bar 趋近 0 退化为直线）
theta' = theta + w_bar * dt
R = v_bar / w_bar
x' = x + R * (sin(theta') - sin(theta))
y' = y - R * (cos(theta') - cos(theta))
```

**要点**

- 加速上限与减速上限都 $\le 0$ 时退化为瞬时响应
- 用闭式解而不是小步欧拉，高角速度下轨迹仍闭合
- 一圈下来回到原点，而不是螺旋外扩
- 里程计噪声按路径长度累加：$\sigma_{\mathrm{odo}}=\eta\sqrt{s}$

四步按顺序执行：限幅 $\to$ 一阶速率限制（加速 a、减速 d，默认 max_linear_accel 0.8、max_linear_decel 1.2）$\to$ 首末梯形平均 $\to$ ICR 闭式解。限幅：$|v|\leq v_{\max}$、$|\omega|\leq\omega_{\max}$，缺省 0.5 m/s、1.0 rad/s（isaac 预设 0.22 / 2.84）；速率限制：$|\Delta v|\leq a\,\Delta t$，减速时用 d。用梯形平均速度而不是直接用 $v_{k+1}$，再按瞬时转动中心推进：$\bar v=\frac{v_0+v_1}{2}$，$\bar\omega=\frac{\omega_0+\omega_1}{2}$，$\theta'=\theta+\bar\omega\,\Delta t$，$R=\bar v/\bar\omega$；$|\bar\omega|<10^{-9}$ 时退化为直线 $x'=x+\bar v\cos\theta\,\Delta t$，$y'=y+\bar v\sin\theta\,\Delta t$。用闭式解而不是小步欧拉，是为了高角速度下轨迹仍然闭合——转一圈回到原点，而不是螺旋外扩。里程计噪声按路径长度累加：$\sigma_{\mathrm{odo}}=\eta\sqrt{s}$，$s=|v|\,\Delta t+0.5\,b|\omega|\,\Delta t$，$\eta$ 是 odometry_noise（单位 m/$\sqrt{\mathrm{m}}$），置 0 即关闭。

### 形式化 · 图 5-2 底盘模型：限幅 → 速率限制 → 圆弧积分 → 里程计

![差速底盘（articulated=False）全部走 robot/plant.py；每一步都无速度阶跃](images/diag_as_plant.png)

**读图结论**：差速底盘（articulated=False）全部走 robot/plant.py；每一步都无速度阶跃

*自制图：依据 autosim/docs 与 autosim 源码整理*

- ① 限幅 → ② 速率限制 → ③ 梯形平均 → ④ 圆弧精确解 → ⑤ 直线退化 → ⑥ 里程计
- 差速底盘（articulated=False）全走 robot/plant.py；每一步无速度阶跃
- articulated=True 走关节指令路径，不经过它

差速底盘（articulated=False）全部走 robot/plant.py。① 限幅 $|v|\leq v_{\max}$、$|\omega|\leq\omega_{\max}$，缺省 0.5 m/s、1.0 rad/s（isaac 预设 0.22 / 2.84）；② 速率限制 加速 $a_{\max}=0.8\,\mathrm{m/s^2}$、减速 $1.2\,\mathrm{m/s^2}$、角加速度 $2.0\,\mathrm{rad/s^2}$，$|\Delta v|\leq a\,\Delta t$；③ 梯形平均 $\bar v=\frac{v_0+v_1}{2}$，$\bar\omega=\frac{\omega_0+\omega_1}{2}$，速率上限 $\leq 0$ 时该轴直接取指令；④ 圆弧精确解 $R=\bar v/\bar\omega$，$\theta'=\theta+\bar\omega\,\Delta t$，$x'=x+R(\sin\theta'-\sin\theta)$，$y'=y-R(\cos\theta'-\cos\theta)$；⑤ 直线退化 $|\bar\omega|<10^{-9}$ 时 $x'=x+\bar v\cos\theta\,\Delta t$，$y'=y+\bar v\sin\theta\,\Delta t$，$\theta'=\theta+\bar\omega\,\Delta t$；⑥ 里程计同一套圆弧积分叠加路径长度噪声 $\sigma=\eta\sqrt{s}$，纯旋转只加角度噪声，不加平移噪声。差速积分与里程计用同一段 $\Delta t$，积分、TF、里程计不会各走一套时钟。

### 例子 · 看门狗：断流时按减速度刹停

```text
if t - t_cmd > watchdog_sec:
    v_cmd = 0
    v 按减速度 d 下降

# 例：从 0.5 m/s 刹到 0 需要 0.5 / 1.2 ≈ 0.42 秒
```

**要点**

- 超过 watchdog_sec 没收到新指令，指令被清零
- 速度不会立刻归零，而是按减速度刹停
- 与真机急停的物理过程一致
- 把指令直接置零会让仿真里的急停看起来比实车更干脆

看门狗模拟真实的安全行为：指令中断时机器人应停车，而不是保持最后指令。超过 watchdog_sec（默认 0.5 秒）没收到新指令，命令被清零；速度不会立刻归零，而是按减速度 $d$ 下降——从 0.5 m/s 刹到 0 约需 $0.5/1.2\approx 0.42$ 秒。把指令直接置零会让仿真里的急停看起来比实车更干脆，与真机急停的物理过程不一致。

### 边界 · 图 5-3 运行时与机器人抽象：四件事，运行时全包

![推进、看门狗、生命周期、机器人抽象——描述、控制、传感器三层与真机共用描述文件](images/diag_as_runtime.png)

**读图结论**：推进、看门狗、生命周期、机器人抽象——描述、控制、传感器三层与真机共用描述文件

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 推进：按控制频率步进，超时后用真实经过时间，上限 0.25 s
- 看门狗：指令超时，按减速度刹停而非瞬时归零
- 生命周期：启动 / 暂停 / 退出；单实例锁在 /tmp/autosim.lock
- 机器人抽象：描述、控制、传感器三层与真机共用描述文件

运行时负责四件事：推进——按控制频率步进，超时后用真实经过时间 $\mathrm{dt}_{\mathrm{eff}}$，上限 0.25 秒；看门狗——检测指令超时，按减速度刹停而非瞬时归零；生命周期——启动、暂停、退出，单实例锁在 /tmp/autosim.lock；机器人抽象——描述（底盘尺寸、传感器挂载）、控制（速度到轮速或关节目标）、传感器（相机、激光、IMU 参数）三层，与真机共用描述文件。这三层与真机共用描述文件，是「同一份配置跑仿真与真机」的实现方式：描述、控制、传感器都来自同一份 RobotProfile。

---

### 小结 · 第 5 章复盘：底盘模型与后端协议

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 位姿积分可复现 | 限幅 → 速率限制 → 梯形平均 → ICR 闭式解 | 代码页与图 5-2 对照 |
| 断流不失控 | 看门狗按减速度刹停 | 代码页看门狗与断流测试 |

**常见误解**

- × 只做欧拉积分，忽略圆弧与限幅
- × 把看门狗当成可选功能，断流后仍保留旧速度

**验证判据**

- ✓ 按代码页复现四步积分
- ✓ 手算一段恒定速度的圆弧位姿
- ✓ 模拟断流，检查看门狗减速度

**本章总结**

底盘模型是仿真可信度的地基：限幅、速率、圆弧与看门狗任何一项缺失，位姿都会失真。

**遗留问题与待确认**

- 不同后端的轮距与最大速度参数需以 robot YAML 为准，待确认

**下一章**：[第 6 章 舞台由什么决定：RobotProfile 还是后端配置？](#第-6-章-舞台由什么决定robotprofile-还是后端配置)

---

## 第 6 章 舞台由什么决定：RobotProfile 还是后端配置？

*一份 frozen dataclass 的 RobotProfile 加一份后端配置，决定机器人在哪、朝向、怎么动与传感器挂载*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 舞台由什么决定：RobotProfile 还是后端配置？ |
| 学习目标 | 01. 解释 RobotProfile 十一个字段的代价<br>02. 对照七个机器人的 USD / URDF、控制入口与可跑后端<br>03. 按 URDF 最低点计算 root_height |
| 前置知识 | 第 4–5 章配置与底盘模型；URDF 基础 |
| 核心概念 | RobotProfile · 七个机器人 · root_height · USD 校验闸门 · 底盘与关节两类入口 |
| 机制 | 舞台由 RobotProfile 与后端配置共同决定；Isaac 要求 USD 的校验闸门在启动前拦截不完整模型；关节入口只在有 articulated plant 的后端生效。 |
| 案例 | 图 6-2 对照七个机器人的关节数、USD、articulated、控制入口与可跑后端，图 6-3 给出 root_height 的计算来源。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章说的是「舞台」：机器人在哪、朝向如何、怎么动、传感器挂在哪。图 6-1 逐字段说明 RobotProfile（frozen dataclass）；图 6-2 对照七个机器人的关节数、USD、articulated、控制入口与可跑后端；图 6-3 用指标卡给出 root_height 的真实取值与最低点来源；代码页是一道校验闸门（Isaac 要求 USD）；图 6-4 对照底盘与关节两类入口与舞台职责。

### 问题 · 图 6-1 RobotProfile 字段：frozen dataclass，十一个字段各有代价

![字段固定，缺一个就有一类确定的表现；右栏是「缺了会怎样」](images/diag_as_profile.png)

**读图结论**：字段固定，缺一个就有一类确定的表现；右栏是「缺了会怎样」

*自制图：依据 autosim/docs 与 autosim 源码整理*

- name · urdf · usd_robot · wheel_separation · base_link_height · sensor_frames
- usd_prim · articulated · root_height · max_linear · max_angular
- 缺一个就有一类确定的表现：缺 name → 档案查不到；缺 usd_robot → Isaac 拒绝；缺 wheel_separation → 角速度错

RobotProfile 是 frozen dataclass，十一个字段，缺一个就有一类确定的表现。name：档案名，apply_profile 按它查表，写错直接 KeyError；urdf：几何与关节定义，缺了 Habitat 加载失败；usd_robot：Isaac 资产路径，为空时 Isaac 后端拒绝该 profile；wheel_separation：轮距（米），缺了差速积分算出的角速度错，五个 articulated 档案填 0.5 只是占位；base_link_height：基座相对地面的高度，缺了车体陷地或悬空；sensor_frames：laser / imu / camera 的帧名，缺了点云找不到父帧；usd_prim：USD 里的 prim 路径，缺了 Isaac 里找不到对象；articulated：是否关节机器人，决定有没有关节入口；root_height：静止姿态下最低点离地高度，缺了起步瞬间位姿跳一下；max_linear / max_angular：速度缺省上限（0.5 / 1.0），缺了用实现缺省值。

### 直觉 · 图 6-2 七个机器人：两个带 USD，五个只有 URDF

![「可跑后端」一列由 USD 有没有决定；「底盘入口 / 关节入口」两列由 articulated 决定](images/diag_as_robots.png)

**读图结论**：「可跑后端」一列由 USD 有没有决定；「底盘入口 / 关节入口」两列由 articulated 决定

*自制图：依据 autosim/docs 与 autosim 源码整理*

- turtlebot3_burger（2 个 continuous 轮）与 husky（4 个 continuous 轮）：有 USD、articulated=False，只吃 /cmd_vel
- google_robot（15）· unitree_go2（12）· unitree_g1（29）· test_arm（2）· panda（9）：无 USD、articulated=True，另有 /joint_commands
- 七个档案在 habitat / fake / mujoco / gzsim 上 7 × 4 = 28 组 --check-config 全部通过；isaac 只认带 USD 的两个

七个 profile 逐列对照。turtlebot3_burger（轮距 0.160、有 USD、articulated=False、2 个 continuous 轮）与 husky（轮距 0.512、有 USD、False、4 个 continuous 轮）走差速积分，只吃 /cmd_vel；google_robot（15 关节：4 轮 + 11 关节，root_height 0.1975）、unitree_go2（12 revolute，0.3848）、unitree_g1（29 revolute，0.7162）、test_arm（2 revolute，0.0）、panda（9：7 revolute + 2 prismatic，0.0）五个只有 URDF、articulated=True，除 /cmd_vel 外还接 /joint_commands，test_arm 与 panda 再各接一条轨迹入口。四个支持全部七个档案的后端都验证过：habitat / fake / mujoco / gzsim 上 28 组 --check-config 全部通过；isaac 校验要求 usd_robot 非空，只有 turtlebot3_burger 与 husky 能上。fake 与 gzsim 没有关节 plant，启动时自动关闭关节输入与 /joint_states，底盘仍由 /cmd_vel 驱动；mujoco 保留关节运动学，但仍是运动学，不做完整刚体动力学。包装脚本把 turtlebot3 映射到 turtlebot3_burger；直接用 python3 -m autosim 时要写完整 profile 名。

### 形式化 · 图 6-3 root_height 不是随手填的：按 URDF 静止姿态最低点

![五个关节模型只有 URDF，没有 USD；root_height 来自「把静止姿态的最低点放到地面上」](images/diag_as_root.png)

**读图结论**：五个关节模型只有 URDF，没有 USD；root_height 来自「把静止姿态的最低点放到地面上」

*自制图：依据 autosim/docs 与 autosim 源码整理*

- google_robot 0.1975（轮半径）· unitree_go2 0.3848（足底）· unitree_g1 0.7162（踝底）
- test_arm 0.0 与 panda 0.0：根坐标系本身就在最低点
- 填小陷地、填大悬空，都不报错，只表现为起步瞬间位姿跳一下

五个关节模型只有 URDF，没有 USD。root_height 的取值来自「把 URDF 静止姿态的最低点放到地面上」：google_robot 的最低点是轮半径，值 0.1975；unitree_go2 是足底，值 0.3848；unitree_g1 是踝底，值 0.7162；test_arm 与 panda 的根坐标系就在最低点，取 0.0。填小了机器人陷进地面，碰撞体与地形互相穿插；填大了悬空，落体后才稳定，而传感器已经开始出数据。两种都不会报错，只表现为「起步瞬间位姿跳一下」。root_height 与「USD 有没有」两栏，决定这个机器人能在哪个后端上跑起来。

### 例子 · 一道校验闸门：Isaac 要求 USD

```text
profile google_robot provides Habitat URDF assets;
Isaac requires robot.usd_robot
```

**要点**

- `isaac` 后端要求 `usd_robot` 非空
- 五个只有 URDF 的关节模型在 Isaac 上起不来，能跑的是 habitat / fake / mujoco / gzsim
- 先跑 `--check-config` 能看到这条
- 配置层约束：`joint_command` 与 `joint_states` 都要求 `articulated` 为真
- fake / mujoco / gzsim 也各有校验闸门：scenario 或对应场景文件

isaac 后端要求 usd_robot 非空，启动校验直接拦住组合不成立的情况，报错文本是 profile google_robot provides Habitat URDF assets; Isaac requires robot.usd_robot。也就是说五个只有 URDF 的关节模型在 Isaac 后端上起不来，habitat / fake / mujoco / gzsim 都能跑；先跑 --check-config 能看到这条，比启动到一半再看见要快。配置层还有一条约束：habitat.robot.joint_command 与 habitat.sensors.joint_states 都要求 articulated 为真，否则校验期报错——差速底盘上填关节指令不会被忽略，而是直接失败。后端能力也会改写配置：fake 与 gzsim 启动时自动关闭关节输入与 /joint_states，非 Habitat 后端自动关闭 stereo 与 range，所以 fake / mujoco / gzsim 的 28 组组合都能通过。另外 fake / mujoco / gzsim 的校验也各有闸门：fake 要求 scenario.enabled；mujoco 要求 scenario.enabled 或 path 以 .xml 结尾；gzsim 要求 scenario.enabled 或 path 以 .sdf / .world 结尾。

### 边界 · 图 6-4 底盘与关节两类入口：差速走圆弧，关节走目标

![articulated 决定有没有关节入口；七个档案都认 /cmd_vel；舞台负责出生位姿、场景绑定、传感器挂载与生命周期](images/diag_as_paths.png)

**读图结论**：articulated 决定有没有关节入口；七个档案都认 /cmd_vel；舞台负责出生位姿、场景绑定、传感器挂载与生命周期

*自制图：依据 autosim/docs 与 autosim 源码整理*

- articulated=False：Plant.integrate_unicycle 走精确圆弧解，只吃 /cmd_vel
- articulated=True：/cmd_vel 管整机运动，/joint_commands 管姿态；test_arm / panda 另有轨迹入口，panda 还接 /autosim/object_pose
- 后端边界：关节入口只在 habitat 与 mujoco 生效，fake / gzsim 自动关闭
- 舞台四职责：出生位姿 · 场景绑定 · 传感器挂载 · 生命周期

articulated 决定有没有关节入口。差速积分（articulated=False）：Plant.integrate_unicycle 走精确圆弧解，原地转向与小半径转弯差别明显。关节入口（articulated=True）：/cmd_vel 继续管整机运动，/joint_commands 管姿态；/arm_controller/joint_trajectory 与 /gripper_controller/joint_trajectory 按时间插值，panda 还接 /autosim/object_pose 把目标物放到指定位姿。后端边界：关节入口只在 habitat 与 mujoco 生效，fake / gzsim 启动时自动关闭，底盘不受影响。配置层约束：joint_command 与 joint_states 都要求 articulated 为真；差速底盘上填关节指令直接失败。里程计噪声按路径长度累加，odometry_noise=0 时关闭。舞台的职责与出错表现：出生位姿——出生在障碍里会一起步就碰撞；场景绑定——机器人站在场景外，四周一片空；传感器挂载——相对基座的安装，点云偏一个安装位移；生命周期——启动、暂停、退出与单实例锁。接入新场景最关键的一步：核对原点与出生位姿——机器人在空地上，不在墙里。

---

### 小结 · 第 6 章复盘：车辆抽象与场景

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 模型与后端匹配 | RobotProfile + USD 校验闸门 | 图 6-2 对照与代码页校验 |
| 初始姿态正确 | root_height 按 URDF 静止姿态最低点 | 图 6-3 计算核对 |

**常见误解**

- × 把 root_height 随手填 0
- × 拿只有 URDF 的机器人直接启动 Isaac
- × 以为只有 /cmd_vel 一条控制入口，忽略 /joint_commands 与两条轨迹

**验证判据**

- ✓ 复述 RobotProfile 的十一个字段与七个档案的入口差别
- ✓ 按图 6-3 计算一个 root_height
- ✓ 触发一次 USD 校验失败并修正

**本章总结**

机器人抽象把「长什么样」与「怎么能动」分开；模型不完整时应在启动前被闸门拦住。

**遗留问题与待确认**

- 新增机器人时 URDF 最低点测量方法需按实际模型确认，待确认

**下一章**：[第 7 章 怎样接入新场景、新机器人并复用真机配置？](#第-7-章-怎样接入新场景新机器人并复用真机配置)

---

## 第 7 章 怎样接入新场景、新机器人并复用真机配置？

*新场景四步、新机器人四步、调试自检与五条可行路线*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 怎样接入新场景、新机器人并复用真机配置？ |
| 学习目标 | 01. 按四步接入新场景与新机器人<br>02. 跑通调试与自检命令<br>03. 按现象表排查六类常见问题 |
| 前置知识 | 第 3–6 章架构、配置、协议与车辆抽象 |
| 核心概念 | 新场景四步 · 新机器人四步 · 调试自检 · 常见问题 · 五条路线 |
| 机制 | 新增场景或机器人时先补配置与模型，再自检通道与能力位；五条路线各有一组通过判据。 |
| 案例 | 图 7-1 到 7-4 给出接入步骤、六个常见问题与 fake / habitat / isaac / mujoco / gzsim 五条路线。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子○ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

这一章把配置层与模型层的知识落到操作步骤上。图 7-1 是接入新场景四步，图 7-2 是接入新机器人四步；代码页是调试与自检命令；图 7-3 是六个常见问题的现象、原因与处理；图 7-4 是五条可行路线（fake、habitat、isaac、mujoco、gzsim）与通过判据。

### 问题 · 图 7-1 接入新场景：四步，最后一步最关键

![准备资产 → 新建场景 YAML → 预设引用 → 核对原点与出生位姿](images/diag_as_newscene.png)

**读图结论**：准备资产 → 新建场景 YAML → 预设引用 → 核对原点与出生位姿

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 准备资产 → 新建场景 YAML → 预设引用 → 核对原点与出生位姿
- GLB / USD / MJCF / SDF：文件能被对应后端打开
- spawn 落格会挪到最近空闲格；原点偏 1 m 会生在墙里

接入新场景四步。① 准备资产：GLB / USD / MJCF / SDF 文件，判据是文件能被对应后端打开。② 新建场景 YAML：在 config/scenes/ 新建一个 yaml，名字与场景 id 一致。③ 预设引用：在预设里用 extends 引用它，或直接 -s 传路径，启动时不再报缺场景。④ 核对原点与出生位姿：机器人在空地上，不在墙里；spawn 落在占据格时由 ensure_lidar_spawn 挪到最近空闲格（MuJoCo / Gazebo Sim）。第四步最关键：原点偏 1 m，机器人生成在墙里，表现是「一起步就碰撞」。先跑 --check-config 能提前发现配置缺项；-s empty 与带场景的两份配置出生点不一样。

### 直觉 · 图 7-2 接入新机器人：四步，第二步最容易被 Isaac 拒绝

![写 robot YAML → 登记资产 → 指定帧名 → 验证频率与坐标系](images/diag_as_newrobot.png)

**读图结论**：写 robot YAML → 登记资产 → 指定帧名 → 验证频率与坐标系

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 写 robot YAML → 登记资产 → 指定帧名 → 验证频率与坐标系
- 关节机器人若只有 URDF，Isaac 会拒绝
- sensor_frames 三个帧名必须与 URDF 一致

接入新机器人四步。① 写 robot YAML：在 config/robots/name.yaml 写描述，与 robot/profiles.py 的 profile 对应。② 登记资产：在 profile 里登记 URDF / USD；关节机器人若只有 URDF，Isaac 会拒绝。③ 指定帧名：sensor_frames 的 laser / imu / camera 三个帧名必须与 URDF 一致。④ 验证：autolink channel hz /scan 与 TF 树检查频率与坐标系。第二步的坑：articulated=True 但 usd_robot 为空，Isaac 后端会在校验期直接失败；先跑 --check-config 比启动到一半再看见要快。判据照抄现有七个档案：轮式底盘只要 /cmd_vel，关节模型再加 /joint_commands 与 /joint_states，机械臂按需加两条 JointTrajectory——入口少一条，多半是 YAML 里那块没开。

### 形式化 · 调试与自检命令

```bash
# 列出可用后端、模式、场景与机器人
src/autonomy/autosim/scripts/run.py --list

# 校验合成后的配置与引用资源（不启引擎）
src/autonomy/autosim/scripts/run.py --check-config

# 打印最终生效的配置
src/autonomy/autosim/scripts/run.py --print-config

# 环境变量由 run.py 读取（python -m autosim 不读）
MODE=nav SCENE=empty src/autonomy/autosim/scripts/run.py -b fake

# 验证通道
autolink channel hz /clock
autolink channel echo /odom --once
autolink channel echo /cmd_vel --once

# 关节与机器人：先列关节清单，再开浏览器查看器
src/autonomy/autosim/scripts/run_robot_viewer.sh --profile unitree_g1 --list
src/autonomy/autosim/scripts/run_robot_viewer.sh \
    --profile google_robot --host 0.0.0.0 --port 8765

# 逐流诊断（频率、丢帧、编码延迟、控制循环超时）
autolink channel echo /autosim/status --once
```

**要点**

- 先 `--check-config` 再启动
- `--print-config` 看最终生效值
- `--list` 确认可用后端、场景与机器人
- 环境变量由 `run.py` 读取：`BACKEND` / `MODE` / `SCENE` / `ROBOT` / `PEOPLE`
- 关节模型先看 `/joint_states` 与 `/autosim/status`：关节数对上、频率稳定，再谈闭环

验证顺序：配置校验 → 启动仿真 → 检查通道频率 → 下发速度确认闭环。--check-config 只做配置与资产校验，不启动任何引擎（包括 MuJoCo / Gazebo），适合在 CI 与换机时先跑一遍；--print-config 打印最终生效的配置 YAML，怀疑 extends 覆盖顺序时先看它；--list 列出五个后端、两种模式、可用场景与机器人。跑起来之后确认三件事：/clock 有频率（基座 fake 预设只开 odom，叠加 turtlebot3 档案后 /scan 也有，所以先看 /odom 与 /clock；fake 的相机射线会拖慢 /scan，要 15 Hz 换 habitat）、/cmd_vel 的类型与控制端一致（twist_stamped）、/odom 静止时不动、给速度后连续变化。关节机器人再多两步：/joint_states 的关节数与 URDF 对得上，/autosim/status 报的频率不抖；要看姿态就开浏览器查看器，按住按钮能底盘动、滑块能关节动。

### 边界 · 图 7-3 常见问题速查：六个现象，先看原因再看处理

![左列是你在终端看到的现象，中列是原因，右列是处理](images/diag_as_faq.png)

**读图结论**：左列是你在终端看到的现象，中列是原因，右列是处理

*自制图：依据 autosim/docs 与 autosim 源码整理*

- 启动报未知后端 → 用 --list 看五个后端
- MuJoCo 导入失败 → pip install -e ".[mujoco]"；RGB-D 全黑 → MUJOCO_GL=egl 或 mj_ray 回退
- gzsim 找不到 ign → 安装 ignition-fortress
- 机器人一格不动 → cmd_vel_type 改为 twist_stamped；第二实例失败 → 改 AUTOSIM_INSTANCE_LOCK_PATH 或停旧实例

六个常见现象与处理：启动报未知后端——写了注册表以外的名字，用 --list 看五个后端（habitat / fake / isaac / mujoco / gzsim）；MuJoCo 导入失败——没装 mujoco 包，pip install -e ".[mujoco]"（>= 3.1）；MuJoCo RGB-D 全黑——Renderer 无法用 EGL，设 MUJOCO_GL=egl 或走 mj_ray 回退；gzsim 找不到 ign——缺 ignition-fortress 系统包，安装后确认 ign gazebo 可用；机器人一格不动——cmd_vel_type 写成裸 Twist，改为 twist_stamped；第二实例启动失败——单实例锁被占用，改 AUTOSIM_INSTANCE_LOCK_PATH 或停掉旧实例。排查顺序：先 --check-config，再看日志与单实例锁 /tmp/autosim.lock，最后看通道频率。

### 验证 · 图 7-4 五条可行路线：fake、habitat、isaac、mujoco、gzsim

![每条给第一步命令与通过判据；先 --check-config 再启动](images/diag_as_route.png)

**读图结论**：每条给第一步命令与通过判据；先 --check-config 再启动

*自制图：依据 autosim/docs 与 autosim 源码整理*

- fake · 流水线联调：run.py -b fake
- habitat · 场景与定位：run.py -b habitat -m nav -s empty -r turtlebot3
- isaac · 刚体与操作：run.py -b isaac -m nav（需 ISAACLAB_PATH）
- mujoco · 轻量物理 / MJCF：run.py -b mujoco -m nav；gzsim · SDF / 无头：run.py -b gzsim -m nav

五条路，各给第一步命令与通过判据。fake · 流水线联调：run.py -b fake，进程在跑、/scan 有频率（需打开 lidar_2d）、位姿随 /cmd_vel 变化。habitat · 场景与定位：run.py -b habitat -m nav -s empty -r turtlebot3，/scan、/points 有数据、频率与配置一致。isaac · 刚体与操作：run.py -b isaac -m nav（需 ISAACLAB_PATH），只有带 USD 的 profile 可跑——turtlebot3_burger 与 husky。mujoco · 轻量物理 / MJCF：run.py -b mujoco -m nav（-s room.xml 可选），/scan、/camera 有数据，位姿随 /cmd_vel 变化。gzsim · SDF 世界 / 无头：run.py -b gzsim -m nav（-s room.sdf 可选），/scan、/camera 有数据，无头 server 在跑。先 --check-config 再启动，是五条路共同的入口；先 fake 跑通契约，再按需要选后端；MuJoCo / Gazebo 是轻量物理与场景对照，不替代 Isaac 的刚体与接触。

---

### 小结 · 第 7 章复盘：实战与扩展

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 新场景可启动 | 场景四步 + 配置校验 | 图 7-1 与自检命令 |
| 新机器人可控制 | RobotProfile + 模型闸门 + 控制路径 | 图 7-2 与图 7-4 路线判据 |

**常见误解**

- × 跳过自检直接接真实算法
- × 只改后端名称，不改能力位与模型资产

**验证判据**

- ✓ 按图 7-1 / 7-2 完成一次接入
- ✓ 用代码页自检命令验证
- ✓ 按图 7-3 处理一个常见问题

**本章总结**

扩展的难点不在写新后端，而在把模型、配置、通道与判据一起补齐。

**遗留问题与待确认**

- 新后端接入的长期维护成本与性能基准未量化，待确认

---

## 全册复盘：下一步做什么？

- autosim 是传感器–执行器桥：传感出、/cmd_vel 进、同步 TF 与时钟；不做定位、导航与地图 RPC
- 五个后端：habitat（默认，十秒级）、fake（无渲染，秒级）、isaac（USD 刚体，分钟级）、mujoco / gzsim（轻量物理，秒级）
- 七个机器人档案：两个带 USD 的差速底盘（turtlebot3_burger / husky），五个只有 URDF 的关节模型（google_robot / go2 / g1 / test_arm / panda）
- 先用 fake 跑通回路，再换 habitat / mujoco / gzsim 看感知与物理、换 isaac 看刚体；动配置前先 --check-config，再 --print-config
- 底盘入口 /cmd_vel 对七个档案通用；关节入口由 articulated 与后端共同决定，fake / gzsim 自动关闭；看门狗清零命令不清零速度，按减速度刹停
- 新增场景与机器人按四步走，重点核对原点、sensor_frames 与 root_height
- 六个核心通道打底，其余扩展（双目、ToF、环视、全景、语义、关节、采集、人群）各一块 YAML 开关

五后端版本总结：先 fake 跑通契约，再按验证目标选 habitat（真实户型与定位）、isaac（USD 刚体与操作）、mujoco（MJCF / 轻量物理）、gzsim（SDF / 无头）。下一步：按第 7 章图 7-4 选一条路线，先 --check-config 再启动。 学完本册后，按各章末的遗留问题与验证清单回到仓库复跑一遍。

---

## 附录

### A. 参考文档

- `autosim/docs/00_guide.md` ~ `16_usage.md`
- 源码：`autosim/backends/`（habitat / fake / isaac / mujoco / gzsim）、`autosim/bridge/`、`autosim/robot/`、`autosim/config/`
- 脚本：`autosim/scripts/run.py`、`autosim/scripts/stop.py`、`autosim/scripts/teleop.py`、`autosim/scripts/run_robot_viewer.sh`、`autosim/scripts/run_manip_demo.py`
- 配置：`config/{backend}.yaml`、`config/robots/*.yaml`、`config/scenes/*.yaml`、`config/mujoco/room.xml`、`config/gzsim/room.sdf`、`usd/`

### B. 命令速查

```bash
# 环境与配置
cd src/autonomy/autosim
scripts/run.py --list
scripts/run.py --check-config
scripts/run.py --print-config

# 按后端启动
scripts/run.py -b fake -m nav -s empty -r turtlebot3_burger
scripts/run.py -b habitat -m nav -s empty -r turtlebot3_burger
scripts/run.py -b mujoco -m nav
scripts/run.py -b gzsim -m nav
ISAACLAB_PATH=/workspace/isaaclab scripts/run.py -b isaac -m nav

# 交互与查看
python3 scripts/teleop.py
python3 scripts/stop.py
scripts/run_robot_viewer.sh --profile panda --list
scripts/run.py --check-config -b fake -m nav -s empty -r unitree_g1

# 通道验证
autolink channel hz /clock
autolink channel echo /odom --once
autolink channel echo /cmd_vel --once
```

### C. 关键配置键速查

- 推进：`control_hz`（50）、`watchdog_sec`（0.5）、`max_linear` / `max_angular`（0.5 / 1.0）、`max_linear_accel` / `max_linear_decel`（0.8 / 1.2）
- 命令：`cmd_vel_type: twist_stamped`、`block_motion`（habitat / isaac true，mujoco / gzsim false）、`map_frame: map`、`base_link_height`
- 传感：`sensors.imu.rate_hz`（200）、`sensors.lidar_2d.rate_hz`（15）、`sensors.camera.rate_hz`（15；isaac 30）、`map.rate_hz`（1）
- 物理：`habitat.mujoco.timestep`（0.002）、`habitat.gzsim.timestep`（0.004）
- 资产与场景：`config/scenes/*.yaml`、`config/scenarios/`、`config/mujoco/room.xml`、`config/gzsim/room.sdf`、`usd/`
- 关节：`robot.joint_command`（`/joint_commands`）、`robot.joint_trajectory`（`/arm_controller/joint_trajectory`）、`robot.gripper_trajectory`（`/gripper_controller/joint_trajectory`）、`sensors.joint_states`；三者都要求 `articulated: true`
- 扩展传感：`sensors.stereo`（仅 Habitat）、`sensors.range.sensors`（仅 Habitat）、`sensors.cameras` / `surround`（六相机，默认关）、`sensors.panorama`（1920×960，默认关）、`sensors.semantic_enabled`、`sensors.topdown`、`sensors.chase`
- 采集与诊断：`habitat.dataset.enabled` / `root` / `repo_id` / `fps`（LeRobot v2.1）、`sensors.status.channel`（`/autosim/status`）
- 实例锁：`/tmp/autosim.lock`，可用 `AUTOSIM_INSTANCE_LOCK_PATH` 改写

---

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

# Autosim 仿真教程

> 传感器–执行器桥 · 三后端 · 底盘运动学 · 场景与机器人接入 · 七章图解

| 项目 | 说明 |
|---|---|
| 一句话定位 | 多后端的传感器–执行器桥：传感出、/cmd_vel 进，同步 TF 与时钟；不做定位、导航与地图 RPC |
| 适用仓库 | autonomy/src/autosim（Python 仿真包，不参与 C++ 构建） |
| 参考文档 | docs/source/12_Simulation/00_guide.md ~ 09_survey.md |
| 阅读方式 | PPT 一页一张图；每张图的详细解读与自检命令在 Markdown 正文与讲稿备注里 |
| 前置知识 | Python、Autolink 通道概念、差速运动学基础 |
| 建议学时 | 2 小时（含 fake 后端动手实验） |

## 导读

把 autosim 当成一个「你说 /cmd_vel，它给你 /scan、/points、/tf」的盒子：它只做传感器–执行器桥，定位、导航与地图 RPC 归 autonomy。这份教程按「能画图就不写字」组织：目录后的八张图先回答六个问题——是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合，另附一张按任务跳章的使用者导航；七章正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有五页命令与代码保留文字页。学习路径与真机前的自检一致：先用 fake 后端在无渲染环境跑通回路，再换 habitat / isaac 做真实感知与物理验证，最后拆开配置、底盘模型、RobotProfile 与看门狗。

## 目录

1. [第 1 章 认识 Autosim](#第-1-章-认识-autosim)
2. [第 2 章 快速开始](#第-2-章-快速开始)
3. [第 3 章 仿真架构](#第-3-章-仿真架构)
4. [第 4 章 配置与参数](#第-4-章-配置与参数)
5. [第 5 章 底盘模型与后端协议](#第-5-章-底盘模型与后端协议)
6. [第 6 章 车辆抽象与场景](#第-6-章-车辆抽象与场景)
7. [第 7 章 实战与扩展](#第-7-章-实战与扩展)

### 图 0-1 · 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合](images/diag_as_sixq.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

导读图。左列：是什么——多后端的传感器–执行器桥，传感器出、/cmd_vel 进，并同步 TF 与时钟；解决什么问题——没有机器人也能让同一份代码跑起来，无渲染可跑、换场景只改配置；有什么好处——fake、Habitat、Isaac 三个后端共享同一套通道契约，上层代码不改，坐标链与控制频率和真机一致。右列：给谁用——算法联调、导航与 SLAM 回归、感知验证、车辆建模、接新场景与新机器人、值班排障六类角色；怎么用——先 --list，再用 fake 跑通，换 habitat 看感知，最后 --check-config 校验；和谁配合——autolink 收发通道、automsgs 定义消息类型、autonomy 跑算法、autoviz 看画面、autodriver 与真机对照同一份通道契约。右侧标出展开章节；先看总图，再按章深入。

### 图 0-2 · 唯一回路、五条特征与三个后端，构成 autosim 的全部职责

![唯一回路、五条特征与三个后端，构成 autosim 的全部职责](images/diag_as_what.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

回路：仿真世界渲染与物理 → 传感器帧（激光、图像、深度、IMU、里程计）→ Autolink 通道（通道名与真机一致，下游不区分来源）→ 下游模块（定位 / 感知 / 规划，控制输出 /cmd_vel）→ 回到仿真世界；/cmd_vel 是唯一执行入口。五条特征：只做桥（不做定位、导航与地图 RPC，这些归 autonomy）；三后端可换（habitat 默认、fake、isaac，调用方只依赖 WorldBackend 协议与能力位）；固定节拍（control_hz 默认 50，即 20 ms 一拍，dt_eff 上限 0.25 s 防瞬移）；两模式（slam 由定位持有 map→odom，nav 由仿真直给真值）；单实例（锁文件 /tmp/autosim.lock，第二个实例直接失败，不悄悄抢通道）。第三，三个后端的能力由后端自己声明：habitat 十秒级高渲染、fake 秒级无渲染、isaac 分钟级完整刚体。

### 图 0-3 · 没有 autosim 的六个现场、对应机制与使用者得到的结果

![没有 autosim 的六个现场、对应机制与使用者得到的结果](images/diag_as_pain.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

六组对应：没有机器人、算法调不了 —— fake 后端无渲染、程序化世界，秒级起停，无 GPU 也能跑通回路。实车碰撞贵、改参要重新部署 —— 三后端可换，只改 -b 或 YAML，同一份配置在三个后端间切换。仿真里通了、上车就失效 —— 三条一致性（通道名、坐标系、控制频率），仿真里调好的配置能直接上车。传感器频率与噪声无法复现 —— 预设频率与噪声缺省值都写在 YAML 里，回归结果可复现、可对比。接入新场景或新机器人要改代码 —— RobotProfile 加后端配置，加场景四步、加机器人四步。断流后机器人还在动、不知在哪 —— 看门狗按减速度刹停，单实例锁不抢通道。共同点写在页脚：仿真让同一份代码在没有机器人的情况下跑起来，并且与真机同构。

### 图 0-4 · 同一份上层代码经一个后端参数落到 fake / habitat / isaac，带来六条收益

![同一份上层代码经一个后端参数落到 fake / habitat / isaac，带来六条收益](images/diag_as_benefit.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

图的上半部分是「同一份上层代码 → autosim -b <名> → fake / habitat / isaac」：定位、感知、规划、控制只认通道名与类型，换后端只改 -b 或 YAML；中间绿色横条是同一个通道契约——/cmd_vel 进，/scan /points /odom /tf 出，下游模块不改一行。下半部分是六条收益，每条都落在使用者手里：起得快（fake 无渲染、秒级起停，流水线回归不等场景）；换得动（换后端只改 -b，场景、机器人、模式都是参数）；证得清（三条一致性：通道名、坐标系、控制频率）；看得到（--check-config 校验资源、--print-config 看合成结果）；刹得住（看门狗按减速度刹停，断流不是急停）；装得下（五个 RobotProfile：差速 / 移动操作 / 四足 / 人形）。代价：仿真不能证明噪声下的鲁棒性与真实延迟，画面再真也不等于能上车。

### 图 0-5 · 六类角色每天敲的命令与先读的章节

![六类角色每天敲的命令与先读的章节](images/diag_as_who.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

六类角色，各自只关心自己那一站。算法联调（规划 / 控制）：autosim -b fake 跑通闭环，只验证规划与控制，先读第 2 章。导航 / SLAM 回归：-m nav 用真值位姿、-m slam 验证定位，场景用 -s <场景名>，先读第 1、4 章。感知验证：Habitat / Isaac 的场景与传感器，频率在 config/{backend}.yaml，先读第 4 章。底盘 / 车辆建模：RobotProfile 五个机器人，root_height 与坐标链，先读第 6 章。新场景 / 新机器人接入：接入新场景四步、新机器人四步，先 --check-config 再启动，先读第 7 章。值班排障：--check-config / --print-config、日志、单实例锁、看门狗，先读第 4、7 章。判断自己属于哪类：看你现在手头是「联调算法」「跑回归」「接场景」还是「查仿真起不来」。

### 图 0-6 · 先跑通、换后端看感知、调配置与频率、接入新场景与新机器人四条路径与通过判据

![先跑通、换后端看感知、调配置与频率、接入新场景与新机器人四条路径与通过判据](images/diag_as_how.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

四条路径（入口 → 通过判据）：1 先跑通：autosim --list → autosim -b fake，无 GPU、无渲染也能确认通道与坐标系；通过判据是进程在跑、通道有频率、位姿随指令变化。2 换后端看感知：autosim -b habitat -m nav -s empty -r turtlebot3，或 -b isaac（需 ISAACLAB_PATH）；通过判据是 /scan /points 有数据、频率与配置一致。3 调配置与频率：传感器不在命令行配，在 config/{backend}.yaml 的 habitat.sensors.* 里；用 --check-config / --print-config 验证，判据是 channel hz 与配置一致、校验无缺资源。4 接入新场景 / 机器人：config/robots/<profile>.yaml 与 RobotProfile，-r <robot> -s <scene>；判据是闭环跑通——下发 /cmd_vel，位姿按指令变化。所有路径的前提：先 --list 看可选项；启动后停止用 python3 scripts/stop.py，避免留下实例锁。

### 图 0-7 · autosim 与 autolink、automsgs、autonomy、autoviz、autodriver / 真机五个伙伴的给与收

![autosim 与 autolink、automsgs、autonomy、autoviz、autodriver / 真机五个伙伴的给与收](images/diag_as_integ.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

对上游只说两件事：我发传感与 TF 时钟、我收 /cmd_vel；其余模块按真机同款通道接入。autolink：autosim 发布传感器帧、TF、时钟、位姿，并接收 /cmd_vel 与各控制通道。automsgs：提供消息类型定义（Twist、LaserScan、Image 等），autosim 按类型解码通道数据。autonomy：autosim 把控制指令与算法反馈交给它，由它输出定位、感知、规划与控制；autosim 不做定位、导航与地图 RPC。autoviz：只读订阅实时通道数据供显示。autodriver / 真机：同一份通道契约的对照——真机把同一接口落到硬件。要点：通道名与真机一致，所以同一套上层代码在仿真与实车之间只换配置；消息类型由 automsgs 定义。

### 图 0-8 · 四列：你的任务 → 看哪一章 → 第一条命令或入口 → 看到什么算通过

![四列：你的任务 → 看哪一章 → 第一条命令或入口 → 看到什么算通过](images/diag_as_nav.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

按任务跳章：先跑通一条闭环 → 第 2 章 → autosim --list → autosim -b fake → 进程在跑、通道有频率；换真实场景做感知 → 第 2–3 章 → autosim -b habitat -s empty -r turtlebot3 → /scan /points 有数据；导航 / SLAM 回归 → 第 1、4 章 → autosim -b habitat -m nav -s <场景> → 位姿随 /cmd_vel 变化；调传感器频率与噪声 → 第 4 章 → config/habitat.yaml · habitat.sensors.* → channel hz 与配置一致；接入新场景 / 新机器人 → 第 7 章 → RobotProfile YAML 加接入四步 → --check-config 通过、闭环可跑；仿真起不来 / 没数据 → 第 4、7 章 → --check-config → 日志 → 单实例锁 /tmp/autosim.lock → 定位到配置、资源或锁。首次使用按序执行（第 2 章 fake 跑通）；已上手按任务跳章。

---

## 第 1 章 认识 Autosim

*多后端的传感器–执行器桥：传感出、指令进，同步 TF 与时钟*

本章先回答「它是什么、解决什么问题、该用哪个后端」。图 1-1 给出唯一回路与三个后端的真实能力位；图 1-2 把三个后端的场景来源、物理与启动代价并排对照；图 1-3 对照 slam 与 nav 两种模式；图 1-4 给出五类场景的选型结论；图 1-5 把四段研发流程对应到后端与真机。结论：autosim 只做传感器–执行器桥，选后端看「要不要渲染与物理」，不看「哪个更真」。

### 图 1-1 · 三个后端与同一条桥：上半是唯一回路，下半是各后端的能力位

![三个后端与同一条桥：上半是唯一回路，下半是各后端的能力位](images/fig_autosim_bridge.png)

*图源：docs/source/12_Simulation/images/fig_autosim_bridge.png*

上半部分是唯一回路：传感出（激光、图像、深度、IMU、里程计加 TF 与时钟）、指令进（/cmd_vel 是唯一执行入口）。下半三张卡片是三个后端真实的能力位，取自 autosim/backends/capabilities.py：后端只声明能力，调用方不按后端名字分支。桥只做传感器与执行器，不实现定位、导航或地图 RPC——这些仍由 autonomy 负责。backends/gzsim/ 与 backends/holoocean/ 只有 README、没有调用 register()，传进 --backend 会报 must be one of: fake, habitat, isaac。

### 图 1-2 · 三个后端在场景来源、渲染与物理、启动代价、启动依赖四个维度上的对照

![三个后端在场景来源、渲染与物理、启动代价、启动依赖四个维度上的对照](images/diag_as_backends.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

三个后端实现同一个 WorldBackend 协议，差别只在世界与代价。habitat 是默认后端：场景来源是 HM3D 场景名、empty 或 .glb 路径，高渲染、导航网格约束、没有刚体，启动十秒级，依赖 Habitat-Sim。fake 是程序化世界（posts、maze、random_forest、random_room、perlin 等，靠 scenario.type 与 seed 复现），无渲染、一阶差速，秒级启动，不需要任何渲染依赖。isaac 吃 IsaacLab 的 USD 资产，高渲染、完整刚体物理与接触，启动分钟级，需要设置 ISAACLAB_PATH。backends/ 下的 gzsim 与 holoocean 只有 README、不调用 register()，查不到注册表：--backend 传进去会在参数解析阶段被拒，提示 must be one of: fake, habitat, isaac。选后端的标准是「要不要渲染与物理」，不是「哪个更真」。

### 图 1-3 · slam 与 nav 两种模式：谁管 map→odom、额外输出、用途与选错的代价

![slam 与 nav 两种模式：谁管 map→odom、额外输出、用途与选错的代价](images/diag_as_modes.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

两种模式只差一件事：map→odom 这一段的 TF 谁发布。slam 是默认模式：由定位模块持有 map→odom，仿真只提供带噪里程计，不额外发真值地图，用来验证定位与建图。nav 模式把定位从链路上摘掉：仿真直接给真值位姿，并额外发一份真值 /map，规划器的失败一定来自规划或控制，不是定位漂移——这是排查导航问题最省时间的跑法。选错模式会与定位抢 map→odom，两套 TF 同时存在，表现为位姿来回跳变；tf.publish_map_odom 由 mode 强制决定，不要手工两边都开。排查导航问题时先切 nav，把定位变量移除，再回头看 slam。

### 图 1-4 · 五类任务对应的后端结论与理由

![五类任务对应的后端结论与理由](images/diag_as_fit.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

五类场景五条结论。导航与 SLAM 回归首选 Habitat + MP3D：有真实户型与渲染，激光由深度生成。纯算法联调、没有 GPU 用 fake 后端：只有平面栅格与运动学，启动秒级。机械臂与操作要用 Isaac：需要刚体动力学与接触。数据采集与回放用 LeRobot 导出：可把帧序列直接落盘。需要精确轮胎打滑的场景不适用：底盘是无侧滑单轨模型，轮胎打滑本身不在模型里。用法：先看你的任务属于哪一行，再决定后端与配置；拿不准时回到 00_guide.md 的决策链——只验证流水线通不通选 fake，要真实室内场景选 Habitat，要物理精度与 USD 资产选 Isaac。

### 图 1-5 · 四段流程各用哪个后端，以及各自的启动代价

![四段流程各用哪个后端，以及各自的启动代价](images/fig_sim_survey.png)

*图源：docs/source/12_Simulation/images/fig_sim_survey.png*

四段流程对应四个阶段：编码用假仿真（秒级反馈）、集成用 Habitat（场景多样性）、物理验证用 Isaac（接触、摩擦与行人交互）、上车前用真机（噪声与延迟）。能力对照：假仿真无渲染、一阶差速、秒级启动；Habitat 高渲染、导航网格约束、十秒级启动；Isaac 高渲染、完整刚体、分钟级启动。仿真能证明通道与坐标系正确，不能证明传感器噪声下的鲁棒性、真实延迟与接触摩擦行为——只做仿真会在真机暴露噪声问题，只做真机则回归成本过高。四列里「大规模场景」与「启动」共同决定回归效率：能跑一千个场景但每次启动一分钟，回归仍然很慢。

---

## 第 2 章 快速开始

*用最快的后端把一条感知到控制的链路跑通，再决定是否升级到照片级场景*

本章以使用者视角走一遍最短路径：fake 先行。图 2-1 列出三条前置条件；代码页给出三步启动（先起仿真、再起整栈、最后验证）；图 2-2 是直接入口的两个入口与九个参数；图 2-3 解释为什么先跑 fake；图 2-4 给出四项检查与通过判据；图 2-5 列出启动阶段最常见的失败模式。顺序不能反：整栈启动时定位需要立刻拿到传感器数据，否则初始化阶段就失败。

### 图 2-1 · 三条前置条件与各自的原因

![三条前置条件与各自的原因](images/diag_as_pre.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

三条前置条件各有原因。autosim 的 Python 依赖可用：它既有 C++ 也有 Python 组件，缺依赖时先报导入错误，轮不到看仿真。场景资源路径可访问：缺场景时 Habitat 起不来，错误多半只说资源找不到，先核对资源根。先跑 fake 后端确认链路：它不依赖渲染，能把「配置错」与「引擎错」分开——用 fake 跑通后换 habitat 只改配置（python3 -m autosim --config autosim/config/habitat.yaml），上层启动命令不变。前两条是环境，第三条是方法：先假后真，fake 验证的是通道与坐标系，不是视觉效果。

### 三步启动

```bash
export PATH="$PWD/build/release/bin:$PATH"

# 1. 启动仿真（假后端）
python3 -m autosim --config autosim/config/fake.yaml

# 2. 启动整栈
autolink launch start autonomy/system/launch/sim_fullstack.launch

# 3. 验证
autolink channel hz /scan
autolink channel echo /odom --once
```

**要点**

- 顺序不能反：整栈启动时定位需要立刻拿到传感器数据
- `python3 -m autosim` 直接进 Runner，参数最全
- `autosim/scripts/run.py` 是包装脚本，额外提供别名
- `--check-config` 与 `--print-config` 不起仿真就能验证配置

三步的顺序不能反：先起仿真、再起整栈，因为整栈启动时定位需要立刻拿到传感器数据，否则会在初始化阶段失败。`python3 -m autosim` 直接进 `Runner`，参数最全；`autosim/scripts/run.py` 是包装脚本，额外提供 `--profile` 与 `tb3/go2/g1` 这类别名，再拼成 `--config` 传下去。第三步的验证只有看到通道有频率、位姿随指令变化，才算闭环跑通。

### 图 2-2 · 两个入口与九个参数

![两个入口与九个参数](images/fig_autosim_cli.png)

*图源：docs/source/12_Simulation/images/fig_autosim_cli.png*

两个入口：python3 -m autosim 直接进 Runner，参数最全；autosim/scripts/run.py 是包装脚本，额外提供 --profile 与 tb3/go2/g1 这类别名，再拼成 --config 传下去。九个直接参数中 --people 是 0/1 开关而不是人数；--check-config 与 --print-config 是不起仿真就能验证配置的两个开关。启动顺序不能反：先起仿真、再起整栈（autolink launch start autonomy/system/launch/sim_fullstack.launch），因为整栈启动时定位需要立刻拿到传感器数据，否则初始化阶段就失败。

### 图 2-3 · fake 后端的四个理由与一条边界：验证契约，不验证画面

![fake 后端的四个理由与一条边界：验证契约，不验证画面](images/diag_as_fake.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

fake 后端先跑有四个理由：无渲染——不需要 GPU 与图形栈，任何机器都能起；启动快——秒级起停，适合流水线回归；场景固定——程序化生成，靠 scenario.type 与 seed 复现，便于回归对比；验证的是契约——通道名与坐标系，不是视觉效果。一条边界：切 Habitat 只改配置，python3 -m autosim --config autosim/config/habitat.yaml，上层启动命令不变。fake 还要求 scenario.enabled: true，否则校验期报 habitat.backend=fake requires habitat.scenario.enabled。看不见画面不是缺点，是它把「配置错」与「引擎错」分开的方式。

### 图 2-4 · 四项检查：仿真在跑、有数据、有位姿、能控制，以及各自的命令与判据

![四项检查：仿真在跑、有数据、有位姿、能控制，以及各自的命令与判据](images/diag_as_check.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

四项检查逐级深入：仿真在跑——看进程列表，判据是进程存在；有数据——autolink channel hz <扫描通道>，判据是频率与配置一致；有位姿——autolink channel echo <位姿通道>，判据是数值随移动变化；能控制——下发速度，判据是位姿按指令变化。第四条是闭环验证：只有「指令到动作」通了，链路才算完整。排查时不要跳级：先看进程，再看频率，再看位姿，最后下发速度；哪一步断了，问题就锁定在那一层。

### 图 2-5 · 启动阶段的四个失败现象、原因与处理

![启动阶段的四个失败现象、原因与处理](images/diag_as_failfast.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

启动阶段的四个失败现象：启动报缺资源——场景文件路径错，核对配置里的资源根；无传感器数据——后端能力未声明，检查能力配置；位姿不动——速度通道无人消费，确认仿真订阅了指令；间歇停车——看门狗超时，提高控制频率或放宽看门狗。这些问题大多不是算法，而是资源、能力声明、通道消费与看门狗。先 --check-config 再启动，能把资源与配置问题挡在引擎启动之前；再按四项检查逐级定位，不猜。

---

## 第 3 章 仿真架构

*后端负责世界，桥接负责通道，运行时负责循环与生命周期*

本章拆开 autosim 的三层：后端、桥接、运行时。图 3-1 是三层结构；图 3-2 是架构总图（桥接、运行时与后端）；图 3-3 给出一个协议、三个后端、五个能力开关；图 3-4 是后端注册机制；图 3-5 是桥接通道约定；图 3-6 是三个决定能不能动起来的细节；图 3-7 是主循环五步，图 3-8 是带看门狗分支的主循环图；图 3-9 深入一步推进的时间账。贯穿全章的一句话：后端之间互不可见，桥接统一通道，运行时决定节奏。

### 图 3-1 · 运行时、桥接、后端三层各自的职责与组成

![运行时、桥接、后端三层各自的职责与组成](images/diag_as_layers.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

读图从上往下：运行时（runtime）决定「什么时候做」——推进循环按固定控制周期步进、用 dt_eff 补偿真实经过时间；看门狗在断流时按减速度刹停；生命周期管启动、暂停与退出。桥接（bridge）决定「数据走哪条通道」——传感器写通道 /scan /points /tf /clock，指令读通道 /cmd_vel 是唯一执行入口，每路通道可单独开关与改名。后端（backends）决定「世界长什么样」——habitat 吃 HM3D / empty / .glb，fake 是程序化世界，isaac 吃 IsaacLab USD 资产。后端之间互不可见，桥接把它们统一成同一套通道，运行时决定节奏。

### 图 3-2 · Autosim 架构：桥接、运行时与后端

![Autosim 架构：桥接、运行时与后端](images/diag_autosim_arch.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

Autosim 的架构由一条通道总线、三个组件与一个后端协议组成。顶部是 Autolink 通道：/cmd_vel 进，/scan、/points、/tf、/clock 以及 /camera 等传感器通道出。桥接 bridge 负责把 /cmd_vel 限幅并做速率限制后交给底盘模型；把各传感器按各自频率采样并写通道；通道名可以单独开关或改名。运行时 runtime 负责推进循环（固定控制周期、dt_eff 补偿）、看门狗（断流时按减速度刹停）以及 RobotProfile（五个配置，描述坐标链与 root_height）和 reset / set_pose / pose 生命周期接口。后端 backends 实现 WorldBackend 协议：六个方法 reset(x,y,yaw)、set_pose、pose、step()（允许空实现）、eye_height、linspace_angles，可选能力用 supports_* 声明，调用方先问能力再调用。后端通过自注册把名字映射到构造器写入 BackendRegistry：habitat 承担主渲染与物理，isaac 需要 USD 资产，fake 是不带渲染的假后端、用来先跑通回路。要特别注意：gzsim 与 holoocean 目录存在但不调用 register()，配置里写它们等于未知后端；后端名写错或能力不满足时，问题会以「未知后端」或能力查询失败暴露，而不是静默降级。

### 图 3-3 · 一个协议、三个后端、五个能力开关

![一个协议、三个后端、五个能力开关](images/fig_autosim_backends.png)

*图源：docs/source/12_Simulation/images/fig_autosim_backends.png*

仿真由「后端、桥接、运行时」三层组成：后端（habitat / isaac / fake，三者自我注册）负责世界，桥接（bridge）负责通道与消息转换，运行时（runtime）负责推进循环、看门狗与状态。后端之间互不可见，桥接把它们统一成同一套通道，运行时决定节奏。五个能力开关对应 capabilities.py 的声明位，调用方只查能力、不判断后端名字。能力声明的实际作用：serialize_sensors 为真时每拍只采一个重传感器（Habitat 的 GL 采样是串行的，不这样做会拖慢整拍；Isaac 的 /scan 走 CPU 投射，关掉它 RGB 才不会饿着）。backends/ 下的 gzsim 与 holoocean 不调用 register()，查不到注册表，写进配置会直接报未知后端。

### 图 3-4 · 注册表、能力声明、协议三个文件各管一件事

![注册表、能力声明、协议三个文件各管一件事](images/diag_as_registry.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

三个文件各管一件事。注册表 backends/registry.py：名字到工厂函数的映射，后端包在导入时自我注册；查不到名字就报未知后端——这是 gzsim 与 holoocean 目录存在却不可用的原因。能力声明 backends/capabilities.py：五个布尔开关，默认值随后端不同；能力声明让 Runner 不按后端名分支，调用方只查能力、不判断后端名字。协议 backends/protocol.py：WorldBackend，引擎无关的感知与位姿生命周期，runner 只依赖协议。记住依赖方向：runner → 协议 ← 后端；加一个新后端，只需要实现协议并在导入时 register()。

### 图 3-5 · habitat.yaml 缺省下的六路桥接通道：键、通道名、方向与缺省值

![habitat.yaml 缺省下的六路桥接通道：键、通道名、方向与缺省值](images/diag_as_channels.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

缺省值取自 config/habitat.yaml：方向上只有两条——传感器写通道，/cmd_vel 读通道；配置里每个通道可以单独开关与改名。cmd_vel 读 /cmd_vel，开，类型 twist_stamped；lidar_2d 写 /scan，开，15 Hz、360 束、±π、0.1–30 米；lidar_3d 写 /points，默认关，需要 URDF 有 laser_link；tf 写 /tf 与 /tf_static，开，publish_map_odom 由 mode 决定；clock 写 /clock，开；truth 写 /gt/pose，默认关。通道名与真机一致，下游不区分来源；tf.publish_map_odom 由 mode 强制决定，两个都发会位姿跳变。要加一路相机，改配置并确认下游订阅的名字一致即可。

### 图 3-6 · cmd_vel_type、watchdog_sec、control_hz、block_motion 四条细节与调错后果

![cmd_vel_type、watchdog_sec、control_hz、block_motion 四条细节与调错后果](images/diag_as_details.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

调错不会报错，只会表现为「不动」「间歇停」或「贴墙被整条丢弃」。cmd_vel_type：写 twist_stamped；写成裸 Twist 时读到的是另一套字节布局，解出 NaN，机器人一格都不动，而且不报错——仓库默认配置写的是 twist_stamped，改协议时要同步改这里。watchdog_sec：0.5 秒；大于该值没收到指令就停，调太大会在失联后继续滑行，为 0 表示立即停。control_hz：50；与控制器 20 Hz 不同不冲突，但会改变指令生效的颗粒度，允许范围是 [15, 1000]，越界启动即报错。block_motion: true：Habitat 没有物理引擎，越出导航网格或地图的指令直接拒绝，代价是贴墙动作可能被整条丢弃，而不是擦着墙过去。

### 图 3-7 · 主循环五步与一条看门狗分支

![主循环五步与一条看门狗分支](images/diag_as_loop.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

一步推进按固定顺序走五步：① 读指令——/cmd_vel 到达后先限幅并做速率限制；② 推进物理——按控制周期步进，底盘按圆弧积分；③ 渲染与采样——按各传感器频率采样，重传感器串行化；④ 发布通道——写 /scan、/points、/tf、/clock 等；⑤ 等待下一步——由真实经过时间计算 dt_eff。顺序不能换：如果把「发布」放到「推进」之前，上层拿到的是上一帧，表现为控制滞后一拍。看门狗是独立分支：/cmd_vel 断流时不立刻停，而是不再读新指令，把命令清零后按减速度把速度降到零——清零的是命令，不是速度。

### 图 3-8 · Autosim 主循环五步与看门狗分支

![Autosim 主循环五步与看门狗分支](images/diag_autosim_flow.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

一步推进按固定顺序走五步：① 读指令——/cmd_vel 到达后先限幅并做速率限制；② 推进物理——按控制周期步进，底盘按圆弧积分；③ 渲染与采样——按各传感器频率采样，重传感器串行化；④ 发布通道——写 /scan、/points、/tf、/clock 等；⑤ 等待下一步——由真实经过时间计算 dt_eff，公式是 min(t_now - t_last, 0.25 s)，上限 0.25 s 用来避免长卡顿后机器人瞬移。顺序不能换：如果把「发布」放到「推进」之前，上层拿到的是上一帧，表现为控制滞后一拍。看门狗是独立分支：/cmd_vel 断流时不立刻停，而是不再读新指令，按减速度把速度降到零；看门狗与底盘模型同处运行时，保证断流也能平稳刹停。

### 图 3-9 · 名义周期、有效步长、步长误差判据、噪声随机游走与两条几何公式

![名义周期、有效步长、步长误差判据、噪声随机游走与两条几何公式](images/diag_as_time.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

这张图是排障与设计用的时间账。名义周期 T = 1 / control_hz，缺省 50 Hz 即 20 ms，定时醒来时用名义周期；有效步长 dt_eff = min(t_now - t_last, 0.25 s)，上限 0.25 s 防止一次长卡顿后机器人瞬移，代价是卡顿期间仿真慢于真实时间——所以仿真的实时性要看实际统计，而不是假定 dt = T。同一段 dt 同时用于积分、TF 与里程计，三者不会各走一套时钟。步长误差判据：|v1 - v0| / a_max 接近或超过 step 时，「一个 step 内速度恒定」的假设失效，首末平均近似失效，仿真会「走得更直」。噪声随机游走 sigma_odo = eta * sqrt(s)，s = 积分 |v|dt，是平方根而不是线性累加；激光点 p_i 与深度反投影 X、Y 的公式给出了几何一致的来源——内参与真机不一致，仿真里正常的点云到真机会整体伸缩。

---

## 第 4 章 配置与参数

*同名环境变量可替代命令行，配置用 YAML 层层覆盖*

本章所有数字取自 autosim/config/*.yaml 与 config/robots/*.yaml，不是示意值。图 4-1 逐项列出 python -m autosim 的九个参数与调错后果；图 4-2 说明配置放在哪五个位置；图 4-3 用六张指标卡给出 habitat 预设的频率时序，图 4-4 是同一份数据的原图；图 4-5 给出噪声缺省值；图 4-6 是坐标链与单实例约束。一句话：先 --print-config 看最终生效值，再谈调参。

### 图 4-1 · 九个命令行参数：默认值、作用与调错的后果

![九个命令行参数：默认值、作用与调错的后果](images/diag_as_cli.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

九个参数逐项记忆。-b / --backend 默认 habitat，选基座配置 config/{backend}.yaml，写 isaac 但没装 Isaac 时启动即失败。-c / --config 默认 config/{backend}.yaml，直接指定基座 YAML，给了它之后 -b 被忽略，别误以为换了后端。-m / --mode 默认 slam，nav 发真值地图，slam 由定位持有 map→odom，选错会与定位抢 TF、位姿跳变。-s / --scene 默认 kEZ7cmS4wCh，可以是场景名、场景 YAML 或 .glb 路径，名字不存在时启动报找不到资源。-r / --robot 默认 turtlebot3，可以是机器人名或机器人 YAML 路径，与场景尺度不符时陷地或悬空。-p / --people 是 0/1 开关，不是人数，当成人数填 5 会被解析拒绝。-l / --list 列出可用后端、模式、场景与机器人后退出，无副作用。--check-config 校验合成后的配置与每个引用资源，不启引擎，资源缺失只有到这里才会暴露。--print-config 打印合成后的配置 YAML 后退出，想知道最终生效值就先跑它。同名环境变量 BACKEND / MODE / SCENE / ROBOT / PEOPLE 可以替代命令行。

### 图 4-2 · 配置的五个位置：预设、机器人、场景、场景任务组合、USD 资产

![配置的五个位置：预设、机器人、场景、场景任务组合、USD 资产](images/diag_as_cfg.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

配置放在五个位置。config/fake.yaml、habitat.yaml、isaac.yaml 是三个后端预设，管后端、模式与传感器清单。config/robots/*.yaml 是机器人描述，与 robot/profiles.py 的 profile 配合。config/scenes/*.yaml 是场景清单，一个场景一个文件（当前 10 个）。config/scenarios/ 是场景与任务的组合：行人、覆盖、hunav。usd/ 在仓库根、不在 config 下，放 Isaac 资产。habitat.yaml 用 extends: scenes/kEZ7cmS4wCh.yaml 把场景拼进来：预设负责后端与传感器，场景文件负责几何。配置是层层覆盖的：-c 指定基础 YAML，文件里的 extends 再指向场景或机器人片段，后面的覆盖前面的；换机器人只改 -r，不必复制整份配置。

### 图 4-3 · 六个关键频率与超时：50 Hz 推进、0.5 s 看门狗、200 / 15 / 15 / 1 Hz 传感器

![六个关键频率与超时：50 Hz 推进、0.5 s 看门狗、200 / 15 / 15 / 1 Hz 传感器](images/diag_as_presets.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

同一份 YAML 里几个频率差两个数量级：推进 control_hz 50 Hz（20 ms 一拍）、看门狗 watchdog_sec 0.5 s、IMU 200 Hz、二维激光 15 Hz、相机（图像与深度）15 Hz、GT 占据栅格重发 1 Hz。三个预设的差别在物理与渲染：fake 一阶差速（流水线联调，秒级起停）、habitat 导航网格约束无刚体（室内场景与定位）、isaac 刚体物理（接触与操作）。视觉为什么不是 30 Hz：habitat.yaml 的注释写明 Habitat 渲染单帧 20–40 ms，30 Hz 会压垮传感 worker，症状是画面卡顿而 /scan 仍稳定在 15 Hz。fake 还要求 scenario.enabled: true，否则校验期报 habitat.backend=fake requires habitat.scenario.enabled；控制频率与看门狗必须匹配，控制频率掉到 2 Hz 以下会被判超时停车。

### 图 4-4 · habitat 预设里各传感器的发布频率

![habitat 预设里各传感器的发布频率](images/fig_autosim_rates.png)

*图源：docs/source/12_Simulation/images/fig_autosim_rates.png*

同一份 YAML 里几个 rate_hz 差两个数量级：IMU 200 Hz、推进 control_hz 50 Hz、二维激光与相机 15 Hz、GT 占据栅格重发 1 Hz。视觉为什么不是 30 Hz：habitat.yaml 的注释写明 Habitat 渲染单帧 20–40 ms，30 Hz 会压垮传感 worker，症状是画面卡顿而 /scan 仍稳定在 15 Hz。右侧四个易忽略设定：噪声缺省全为 0（只有 IMU 的 gyro/accel 有噪声）；watchdog_sec: 0.5 决定断流多久后减速停车；fake 要求 scenario.enabled: true 否则校验报 habitat.backend=fake requires habitat.scenario.enabled；控制频率与看门狗必须匹配——控制频率掉到 2 Hz 以下会被判超时停车。

### 图 4-5 · 五类噪声源与缺省值：只有 IMU 默认带噪声

![五类噪声源与缺省值：只有 IMU 默认带噪声](images/diag_as_noise.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

缺省值全部取自 config/habitat.yaml：lidar_2d.noise 0.0（测距无高斯噪声）、camera.noise.depth 0.0（深度无噪声）、odom.noise 0.0（slam 模式下里程计与真值对齐）、imu.noise.gyro / accel 0.01 / 0.05（唯一带噪声的传感器）、imu.noise.gyro_bias / accel_bias 0.001 / 0.01（启动时抽一次常值偏置）。加噪是主动选项，默认的仿真会「太干净」——直线能走成直线，激光没有抖动，算法在仿真里通过不代表在真机上通过。另外 Habitat 没有物理 IMU，IMU 是按 REP-145 的重力分量合成的：水平姿态下 f_z = a_z + g，gravity: 0 退化成纯运动学 IMU；用它验证估计器没问题，用它验证 IMU 噪声模型则不合适。

### 图 4-6 · 坐标链四级、odom.child_frame、少一层的后果与单实例锁

![坐标链四级、odom.child_frame、少一层的后果与单实例锁](images/diag_as_coord.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

坐标链必须从第一段就对：map → odom → base_footprint → base_link。odom.child_frame 是 base_footprint，不是 base_link；链上少一层，RViz 里 base_link 以下的传感器全都会找不到父帧，表现为点云堆在原点。单实例：锁文件 /tmp/autosim.lock，可用 AUTOSIM_INSTANCE_LOCK_PATH 改写；第二个实例启动会直接失败，而不是悄悄抢通道。并行跑多用例时，每个实例要给不同的锁路径与通道命名空间（通道名要带命名空间，否则两台机器人互相收到对方的速度指令）。

---

## 第 5 章 底盘模型与后端协议

*六个方法的协议、四步积分与一条看门狗*

本章讲清楚 autosim 如何把一个速度指令变成位姿。图 5-1 是 WorldBackend 协议的六个方法与可选能力；代码页给出底盘模型的四步（限幅、速率限制、梯形平均、ICR 闭式解），图 5-2 是速率限制与圆弧积分的原图；代码页给出看门狗，图 5-3 是指令到位姿的四个真实环节；图 5-4 是运行时与机器人抽象的四件事。

### 图 5-1 · WorldBackend 的六个方法与 supports_* 可选能力约定

![WorldBackend 的六个方法与 supports_* 可选能力约定](images/diag_as_protocol.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

所有后端实现同一个 WorldBackend 协议，runner 只依赖协议，不按后端名字分支。六个方法：reset(x, y, yaw) 传送到指定位姿并清空瞬态传感器状态；set_pose(x, y, yaw) 设置平面位姿，地图坐标系 z 轴朝上；pose() 返回 (x, y, yaw)；step() 推进一个控制 tick，允许为空实现；eye_height() 返回传感器高度（米）；linspace_angles(...) 按后端的角度约定生成波束角。可选能力（环绕相机、导航网格采样、回退 TF 等）通过 supports_* 声明，调用方先问能力再调用——这条约定让 fake 后端可以只实现必需方法，而不必伪造不支持的传感器。

### 底盘模型：限幅 → 速率限制 → 圆弧积分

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

- 加速上限与减速上限都 ≤ 0 时退化为瞬时响应
- 用闭式解而不是小步欧拉，高角速度下轨迹仍闭合
- 一圈下来回到原点，而不是螺旋外扩
- 里程计噪声按路径长度累加：σ_odo = η·√s

四步按顺序执行：限幅 → 一阶速率限制（加速 a、减速 d，默认 max_linear_accel 0.8、max_linear_decel 1.2）→ 首末梯形平均 → ICR 闭式解。用梯形平均速度而不是直接用 v_{k+1}，再按瞬时转动中心推进：theta' = theta + w_bar * dt，R = v_bar / w_bar；w_bar 趋近 0 时退化为直线。用闭式解而不是小步欧拉，是为了高角速度下轨迹仍然闭合——转一圈回到原点，而不是螺旋外扩。里程计噪声按路径长度累加，sigma_odo = eta * sqrt(s)，eta 是 odometry_noise（单位 m/√m），置 0 即关闭；用平方根而不是线性累加，是因为独立误差随样本数按 √n 增长。

### 图 5-2 · 速率限制与圆弧积分

![速率限制与圆弧积分](images/fig_autosim_plant.png)

*图源：docs/source/12_Simulation/images/fig_autosim_plant.png*

一步推进的顺序固定：限幅 → 按加速度上限爬坡 → 首末平均 → 精确圆弧积分。位置积分用梯形平均速度而不是直接用 v_{k+1}：v̄ = 0.5·(v_k + v_{k+1})，ω̄ = 0.5·(ω_k + ω_{k+1})；再按瞬时转动中心闭式解推进：θ' = θ + ω̄·Δt，R = v̄ / ω̄，x' = x + R(sinθ' - sinθ)，y' = y - R(cosθ' - cosθ)；ω̄→0 时退化为直线积分。用闭式解而不是小步欧拉，是为了高角速度下轨迹仍然闭合——转一圈回到原点，而不是螺旋外扩。

### 看门狗：断流时按减速度刹停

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

看门狗的存在是为了模拟真实的安全行为：指令中断时机器人应停车，而不是保持最后指令。超过 watchdog_sec（默认 0.5 秒）没收到新指令，命令被清零；速度不会立刻归零，而是按减速度 d 下降——从 0.5 m/s 刹到 0 约需 0.5 / 1.2 = 0.42 秒。把指令直接置零会让仿真里的急停看起来比实车更干脆，与真机急停的物理过程不一致。

### 图 5-3 · 指令到位姿的四个真实环节

![指令到位姿的四个真实环节](images/fig_sim_integration.png)

*图源：docs/source/12_Simulation/images/fig_sim_integration.png*

四个真实环节按顺序执行：看门狗清零命令 → 按加速度上限爬坡 → 首末平均 → 精确圆弧推进。左下是里程计噪声的随机游走公式 σ_odo = η√s（s = ∫|v|dt，η 为 odometry_noise，单位 m/√m，置 0 关闭）——用平方根而不是线性累加，是因为独立误差随样本数按 √n 增长。右下是两处容易写错的语义：步长真正影响的是「一个 step 内速度恒定」这个假设（代码用首末平均代替斜线，等效于速度在中点阶跃，|v1-v0|/a_max 接近或超过 step 时误差不能忽略）；看门狗清零的是命令而不是速度，速度按减速度 d 下降至零。

### 图 5-4 · 推进、看门狗、生命周期与机器人抽象三层

![推进、看门狗、生命周期与机器人抽象三层](images/diag_as_runtime.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

运行时负责四件事：推进——按控制频率步进，真实经过时间补偿 dt_eff，上限 0.25 秒；看门狗——检测指令超时，按减速度刹停而非瞬时归零；生命周期——启动、暂停、退出，单实例锁在 /tmp/autosim.lock；机器人抽象——描述（底盘尺寸、传感器挂载）、控制（速度到轮速或关节目标）、传感器（相机、激光、IMU 参数）三层，与真机共用描述文件。这三层与真机共用描述文件，是「同一份配置跑仿真与真机」的实现方式：描述、控制、传感器都来自同一份 RobotProfile。

---

## 第 6 章 车辆抽象与场景

*舞台由一份 RobotProfile 和一份后端配置决定*

本章说的是「舞台」：机器人在哪、朝向如何、传感器挂在哪。图 6-1 逐字段说明 RobotProfile（frozen dataclass）；图 6-2 对照五个机器人的轮距、USD、articulated、root_height 与可跑后端；图 6-3 是五个 profile 与坐标链的原图；图 6-4 用三张指标卡给出 root_height 的真实取值；代码页是一道校验闸门（Isaac 要求 USD）；图 6-5 对照两条控制路径与舞台职责。

### 图 6-1 · RobotProfile 九个字段的含义与缺失代价

![RobotProfile 九个字段的含义与缺失代价](images/diag_as_profile.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

RobotProfile 是 frozen dataclass，字段固定，缺一个就有一类确定的表现。urdf：几何与关节定义，缺了 Habitat 加载失败。usd_robot：Isaac 资产路径，为空时 Isaac 后端拒绝该 profile。wheel_separation：轮距（米），缺了差速积分算出的角速度错。base_link_height：基座相对地面的高度，缺了车体陷地或悬空。sensor_frames：laser / imu / camera 的帧名，缺了点云找不到父帧。usd_prim：USD 里的 prim 路径，缺了 Isaac 里找不到对象。articulated：是否关节机器人，缺了控制路径选错。root_height：静止姿态下最低点离地高度，缺了起步瞬间位姿跳一下。max_linear / max_angular：速度缺省上限（0.5 / 1.0），缺了用实现缺省值。

### 图 6-2 · 五个 profile 的轮距、USD、articulated、root_height 与可跑后端

![五个 profile 的轮距、USD、articulated、root_height 与可跑后端](images/diag_as_robots.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

五个 profile 逐列对照：turtlebot3_burger（轮距 0.160、有 USD、articulated=False、可跑 habitat / fake / isaac）；husky（轮距 0.512、有 USD、False、三个后端都可跑）；google_robot（轮距 0.500、无 USD、True、root_height 0.1975、只能 habitat / fake）；unitree_go2（0.500、无 USD、True、0.3848、habitat / fake）；unitree_g1（0.500、无 USD、True、0.7162、habitat / fake）。最右一列与「USD 有没有」决定这个机器人能在哪个后端上跑起来。后三个的 wheel_separation 都是 0.5——它们不走差速积分，这个字段对它们没有意义。包装脚本把 turtlebot3 映射到 turtlebot3_burger；直接用 python -m autosim 时要写完整 profile 名。

### 图 6-3 · 5 个 profile 与坐标链

![5 个 profile 与坐标链](images/fig_vehicle_profiles.png)

*图源：docs/source/12_Simulation/images/fig_vehicle_profiles.png*

左表是 autosim/robot/profiles.py 里真实注册的 5 个机器人（RobotProfile 是 frozen dataclass，字段固定），右图是必须从第一段就对的坐标链。最右一列 root_height 与「USD 有没有」两栏决定这个机器人能在哪个后端上跑起来：缺 USD 资产就过不了 Isaac 的校验闸门；root_height 填错会让机器人悬空或陷地，接地配置会重新测量渲染包围盒后修正。

### 图 6-4 · 三个关节机器人的 root_height 取值与最低点来源

![三个关节机器人的 root_height 取值与最低点来源](images/diag_as_root.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

三个关节机器人只有 URDF，没有 USD。root_height 的取值来自「把 URDF 静止姿态的最低点放到地面上」：google_robot 的最低温点是轮半径，值 0.1975；unitree_go2 是足底，值 0.3848；unitree_g1 是踝底，值 0.7162。填小了机器人陷进地面，碰撞体与地形互相穿插；填大了悬空，落体后才稳定，而传感器已经开始出数据。两种都不会报错，只表现为「起步瞬间位姿跳一下」。

### 一道校验闸门：Isaac 要求 USD

```text
profile google_robot provides Habitat URDF assets;
Isaac requires robot.usd_robot
```

**要点**

- `isaac` 后端要求 `usd_robot` 非空
- 三个关节机器人在 Isaac 上起不来，只能跑 habitat 与 fake
- 先跑 `--check-config` 能看到这条
- 配置层约束：`joint_command` 与 `joint_states` 都要求 `articulated` 为真
- 差速底盘上填关节指令不会被忽略，而是直接失败

isaac 后端要求 usd_robot 非空，启动校验直接拦住组合不成立的情况，报错文本是 profile google_robot provides Habitat URDF assets; Isaac requires robot.usd_robot。也就是说三个关节机器人在 Isaac 后端上起不来，能跑的是 habitat 与 fake；先跑 --check-config 能看到这条，比启动到一半再看见要快。配置层还有一条约束：habitat.robot.joint_command 与 habitat.sensors.joint_states 都要求 articulated 为真，否则校验期报错——差速底盘上填关节指令不会被忽略，而是直接失败。

### 图 6-5 · 差速积分与关节指令两条控制路径，以及舞台的四项职责与出错表现

![差速积分与关节指令两条控制路径，以及舞台的四项职责与出错表现](images/diag_as_paths.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

articulated 决定走哪条路径。差速积分（articulated=False）：Plant.integrate_unicycle 走精确圆弧解，原地转向与小半径转弯差别明显。关节指令（articulated=True）：关节目标 / 策略驱动，joint_command 只对关节机器人有效。配置层约束：joint_command 与 joint_states 都要求 articulated 为真；差速底盘上填关节指令直接失败。里程计噪声按路径长度累加，odometry_noise=0 时关闭。舞台的职责与出错表现：出生位姿——出生在障碍里会一起步就碰撞；场景绑定——机器人站在场景外，四周一片空；传感器挂载——相对基座的安装，点云偏一个安装位移。接入新场景最关键的一步：核对原点与出生位姿——机器人在空地上，不在墙里。多机时还要注意命名空间与单实例锁各用各的。

---

## 第 7 章 实战与扩展

*接入新场景、新机器人，以及与真机共用配置*

这一章把配置层与模型层的知识落到操作步骤上。图 7-1 是接入新场景四步，图 7-2 是接入新机器人四步；代码页是调试与自检命令；图 7-3 是六个常见问题的现象、原因与处理；图 7-4 是 Gazebo 现状的原图；图 7-5 是今天能走的三条路（fake、habitat、isaac）与通过判据。

### 图 7-1 · 接入新场景四步：准备资产、新建场景 YAML、预设引用、核对原点

![接入新场景四步：准备资产、新建场景 YAML、预设引用、核对原点](images/diag_as_newscene.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

接入新场景四步。1 准备资产：GLB 或 USD 文件，判据是文件能被后端打开。2 新建场景 YAML：在 config/scenes/ 新建一个 yaml，名字与场景 id 一致。3 预设引用：在预设里用 extends 引用它，启动时不再报缺场景。4 核对原点：核对原点与出生位姿，机器人在空地上，不在墙里。第四步最关键：原点偏 1 m，机器人生成在墙里，表现是「一起步就碰撞」；先跑 --check-config 能提前发现配置缺项。另外注意 -s empty 与带场景的两份配置出生点不一样。

### 图 7-2 · 接入新机器人四步：写 robot YAML、登记资产、指定帧名、验证

![接入新机器人四步：写 robot YAML、登记资产、指定帧名、验证](images/diag_as_newrobot.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

接入新机器人四步。1 写 robot YAML：在 config/robots/<name>.yaml 写描述，与 robot/profiles.py 的 profile 对应。2 登记资产：在 profile 里登记 URDF / USD；关节机器人若只有 URDF，Isaac 会拒绝。3 指定帧名：sensor_frames 三个帧名必须与 URDF 一致。4 验证：autolink channel hz /scan 与 TF 树检查频率与坐标系。第二步的坑：articulated=True 但 usd_robot 为空，Isaac 后端会在校验期直接失败；先跑 --check-config 比启动到一半再看见要快。

### 调试与自检命令

```bash
# 列出可用后端、模式、场景与机器人
python3 -m autosim --list

# 校验合成后的配置与引用资源（不启引擎）
python3 -m autosim --check-config

# 打印最终生效的配置
python3 -m autosim --print-config

# 用环境变量替代命令行
MODE=nav SCENE=empty python3 -m autosim -b fake

# 验证通道
autolink channel hz /scan
autolink channel echo /odom --once
autolink channel echo /cmd_vel --once
```

**要点**

- 先 `--check-config` 再启动
- `--print-config` 看最终生效值
- `--list` 确认可用场景与机器人
- 环境变量：`BACKEND` / `MODE` / `SCENE` / `ROBOT` / `PEOPLE`

验证顺序：配置校验 → 启动仿真 → 检查通道频率 → 下发速度确认闭环。--check-config 只做配置与资产校验，不启动 Habitat，适合在 CI 与换机时先跑一遍；--print-config 打印最终生效的配置 YAML，怀疑 extends 覆盖顺序时先看它；--list 列出可用后端、模式、场景与机器人。跑起来之后确认三件事：/scan 与 /clock 有频率、/cmd_vel 的类型与控制端一致、/odom 静止时不动、给速度后连续变化。

### 图 7-3 · 六个常见现象、原因与处理

![六个常见现象、原因与处理](images/diag_as_faq.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

六个常见现象与处理：启动报未知后端——写了未注册的 gzsim / holoocean，只用 fake / habitat / isaac；机器人一格不动——cmd_vel_type 写成裸 Twist，改为 twist_stamped；间歇停车——看门狗超时，提高控制频率或放宽 watchdog_sec；起步瞬间位姿跳一下——root_height 偏小或偏大，按 URDF 静止姿态最低点重填；RViz 找不到父帧——坐标链少了 base_footprint，odom.child_frame 设为 base_footprint；第二个实例启动失败——单实例锁被占用，改 AUTOSIM_INSTANCE_LOCK_PATH 或停掉旧实例。排查顺序：先 --check-config，再看日志与单实例锁 /tmp/autosim.lock，最后看通道频率。

### 图 7-4 · Gazebo 这条路现在不存在

![Gazebo 这条路现在不存在](images/fig_gazebo_status.png)

*图源：docs/source/12_Simulation/images/fig_gazebo_status.png*

本仓库没有 Gazebo 后端：autosim/autosim/backends/gzsim/ 下只有一个 0 字节 README，没有 __init__.py，也没有调用 register()；在 autosim 的 .py/.yaml 里检索 gazebo、gzsim、holoocean 全部无命中，注册表只有 habitat、isaac、fake 三个后端。左图四块是接通 Gazebo 缺的全部内容（后端实现、注册、时间戳/坐标系转换、指令回写），右图是今天能走的三条路与自检命令。评估工作量可以，不要当成可用能力写进方案。

### 图 7-5 · 三条可行路线、第一步命令与通过判据

![三条可行路线、第一步命令与通过判据](images/diag_as_route.png)

*自制图：依据 docs/source/12_Simulation 与 autosim 源码整理*

今天能走的三条路，各给第一步命令与通过判据。fake · 流水线联调：autosim -b fake，进程在跑、/scan 有频率、位姿随 /cmd_vel 变化。habitat · 场景与定位：autosim -b habitat -m nav -s empty -r turtlebot3，/scan、/points 有数据、频率与配置一致。isaac · 刚体与操作：autosim -b isaac（需 ISAACLAB_PATH），只有带 USD 的 profile 可跑——turtlebot3_burger 与 husky。Gazebo 与 HoloOcean 只在 backends/ 下留了空目录，没有实现；评估工作量可以，不要把 Gazebo 当成可用能力写进方案。先 --check-config 再启动，是这三条路共同的入口。

---

## 总结与下一步

- autosim 是传感器–执行器桥：传感出、/cmd_vel 进、同步 TF 与时钟；不做定位、导航与地图 RPC
- 三个后端：habitat（默认，十秒级）、fake（无渲染，秒级）、isaac（USD 完整刚体，分钟级）；gzsim / holoocean 不可用
- 先用 fake 跑通回路，再换 habitat 看感知；动配置前先 --check-config，再 --print-config 看最终生效值
- 两条控制路径由 articulated 决定；看门狗清零命令不清零速度，按减速度刹停
- 新增场景与机器人按四步走，重点核对原点、sensor_frames 与 root_height

---

## 附录

### A. 参考文档

- `docs/source/12_Simulation/00_guide.md` ~ `09_survey.md`
- 源码：`autosim/backends/`、`autosim/bridge/`、`autosim/robot/`、`autosim/config/`
- 脚本：`autosim/scripts/run.py`、`autosim/scripts/stop.py`、`autosim/scripts/teleop.py`

### B. 命令速查

~~~bash
python3 -m autosim --list
python3 -m autosim --config autosim/config/fake.yaml
python3 -m autosim -b habitat -m nav -s empty -r turtlebot3
python3 -m autosim -b isaac -m nav -r husky
python3 -m autosim --check-config
python3 -m autosim --print-config
MODE=nav SCENE=empty python3 -m autosim -b fake
python3 scripts/stop.py
autolink launch start autonomy/system/launch/sim_fullstack.launch
autolink channel hz /scan
autolink channel hz /clock
autolink channel echo /odom --once
autolink channel echo /cmd_vel --once
~~~

### C. 关键配置键速查

- 推进：`control_hz`（50）、`watchdog_sec`（0.5）、`max_linear` / `max_angular`（0.5 / 1.0）、`max_linear_accel` / `max_linear_decel`（0.8 / 1.2）
- 命令：`cmd_vel_type: twist_stamped`、`block_motion: true`、`map_frame: map`、`base_link_height`
- 传感：`sensors.imu.rate_hz`（200）、`sensors.lidar_2d.rate_hz`（15）、`sensors.camera.rate_hz`（15）、`map.rate_hz`（1）
- 机器人与场景：`config/robots/*.yaml`、`config/scenes/*.yaml`、`config/scenarios/`、`usd/`
- 实例锁：`/tmp/autosim.lock`，可用 `AUTOSIM_INSTANCE_LOCK_PATH` 改写

---

*本教程由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件。*

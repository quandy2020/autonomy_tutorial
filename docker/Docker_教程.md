# Autonomy Docker 教程

> 三平台 × 四 profile · 镜像构建 · 容器运行 · 挂载与端口 · 排障

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/docker |
| 参考文档 | docs/source/02_Installation/05_docker.md、04_Running/05_docker_runtime.md、18_Tools/07_docker_scripts.md、19_FAQs/05_docker.md |
| 前置知识 | Docker 基础命令、Linux 权限与共享内存概念 |
| 建议学时 | 1.5 小时 |

## 导读

把 Docker 方案当成两个必须分清的边界：镜像决定工具链与依赖，挂载与网络决定容器看得见什么、连得上什么。教程先给出平台 × profile 矩阵帮你选组合，再走构建 → 启动 → 容器内自检 → 端口验证；路径对照与端口监听是「改了没生效」「连不上」的固定答案。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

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

**符号与证据口径**

- 图 X-Y：章号-序号，图注说明机制或证据来源。
- 读图结论：蓝色标签，一句话给出图的判断。
- 黄色结论条：边界或结论，取自文档、源码或实测。
- 待确认：仓库内未核实，不得当作最终结论。
- `命令`：等宽字，可直接复制执行。

> 一句话：每章从「本章问题」出发，到「章末复盘」收口；先图后字，先结论后证据。

## 目录

1. [第 1 章 容器解决什么问题，边界在哪？](#第-1-章-容器解决什么问题边界在哪)
   - 解决什么问题、平台 × profile、六条边界、目录结构、适用场景
2. [第 2 章 平台和 profile 如何在 platforms.yaml 中组合？](#第-2-章-平台和-profile-如何在-platformsyaml-中组合)
   - 三个平台、四个 profile、use 继承、platforms.yaml 示例、参数覆盖
3. [第 3 章 三个镜像变体如何构建并固定标签？](#第-3-章-三个镜像变体如何构建并固定标签)
   - 三个镜像变体、aarch64 构建参数、标签规则、两个构建脚本
4. [第 4 章 docker run 的哪些参数最容易漏？](#第-4-章-docker-run-的哪些参数最容易漏)
   - run_autonomy.py 参数、易漏语义、七条挂载、网络与端口
5. [第 5 章 为什么改了代码却没生效？](#第-5-章-为什么改了代码却没生效)
   - 路径对照、容器内启动、四步自检、端口与监听地址、数据流
6. [第 6 章 路径、IPC、库版本，容器问题先查哪一段？](#第-6-章-路径ipc库版本容器问题先查哪一段)
   - 路径、IPC 与共享内存、库与版本、用户与属主、失败模式总表

### 导读 · 图 0-1 六个问题，一张图：Docker 方案是什么、为什么、怎么用

![六个问题一张图：是什么、解决什么、有什么好处、给谁用、怎么用、和谁配合。](images/diag_dkr_sixq.png)

**读图结论**：六个问题一张图：是什么、解决什么、有什么好处、给谁用、怎么用、和谁配合。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

导读图。左列：是什么——Autonomy 的容器运行环境：platforms.yaml 选镜像，run_autonomy.py 起容器；解决什么问题——环境一致：镜像装依赖，宿主只给源码与运行时参数；有什么好处——3 平台 × 4 profile、3 个镜像变体、7 条挂载、端口两条件。右列：给谁用——起开发容器、换平台 / profile、改代码没生效、端口连不上；怎么用——run_autonomy.py 起容器 → 四步自检 → grpcurl 验端口；和谁配合——autolink 通道与 launch、autonomy 产物、autoviz 显示、设备与数据集挂载。右侧标出展开章节；先看总图，再按章深入。

### 导读 · 图 0-2 是什么：Autonomy 的容器运行环境

![一条流程：platforms.yaml 选镜像 → 构建镜像 → run_autonomy.py 起容器 → 容器内构建与运行。](images/diag_dkr_what.png)

**读图结论**：一条流程：platforms.yaml 选镜像 → 构建镜像 → run_autonomy.py 起容器 → 容器内构建与运行。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

链路：platforms.yaml（platforms 选镜像 profiles 选场景） → 镜像构建（三个变体 固定标签） → run_autonomy.py（七条挂载 IPC 与端口） → 容器内（构建产物 /workspace/autonomy） → 运行（autolink launch gRPC 5005）。五条特征：3 平台——x86_64 / nvidia / aarch64；4 profile——webrtc / navrl / isaac-kit / cross；3 个镜像变体——x86_64 / .nvidia / aarch64，固定标签；7 条挂载——读写语义与越界后果明确；端口可达——两个条件：--publish（bridge）且 grpc.host 非回环。关键数字：3 个平台——x86_64 · nvidia · aarch64；4 个 profile——webrtc / navrl / isaac-kit / cross；7 条挂载——run_autonomy.py 实际拼入。边界：镜像决定工具链与依赖；挂载与网络决定容器看得见什么、连得上什么。

### 导读 · 图 0-3 解决什么问题：容器使用的六个现场，每个坑对应一条机制

![六个现场各对应一条机制；镜像管依赖、挂载管可见性、端口管可达性。](images/diag_dkr_pain.png)

**读图结论**：六个现场各对应一条机制；镜像管依赖、挂载管可见性、端口管可达性。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

六组对应：每台机器环境不一致 —— 镜像里装好依赖，宿主只提供源码，得到「环境一致，换机不改流程」；改了代码容器里没生效 —— 7 条挂载：宿主仓库挂到 /workspace/autonomy，得到「对照宿主 → 容器路径」；大点云通道崩 —— 缺省 /dev/shm 仅 64 MB，手写 --shm-size=8g 才够，得到「共享内存够用」；信号量互相污染 —— 不传 --ipc 即私有命名空间（Docker 缺省），得到「与其它容器隔离」；端口连不上 —— --publish 映射 + grpc.host 非 127.0.0.1，得到「grpcurl 验证」；产物归 root 无法编辑 —— --as-host-user 以宿主 uid:gid 进入，得到「产物属主正确」。共同机制：镜像管依赖、挂载管可见性、端口管可达性；三者分清，问题就有固定答案。

### 导读 · 图 0-4 有什么好处：三平台、四 profile、七条挂载

![三平台、四 profile、七条挂载；改源码不重建镜像，改依赖或 CMake 才重建。](images/diag_dkr_benefit.png)

**读图结论**：三平台、四 profile、七条挂载；改源码不重建镜像，改依赖或 CMake 才重建。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

六条收益：3 平台——x86_64 / nvidia / aarch64：镜像与架构固定；4 profile——webrtc / navrl / isaac-kit / cross：只写差异项；3 个镜像变体——x86_64 / .nvidia / aarch64，固定标签；7 条挂载——读写语义与越界后果明确；端口可达——两个条件：--publish（bridge）且 grpc.host 非回环；四步自检——进容器即可验证环境：shm、产物、launch、进程。代价：镜像标签固定，同名会被覆盖；改依赖或 CMake 才需要重建镜像；脚本不传 --shm-size，大共享内存需手写 --ipc=host --shm-size=8g。

### 导读 · 图 0-5 给谁用：六类角色，各看各的一张图

![六类角色各取所需；按手头任务跳到对应章节。](images/diag_dkr_who.png)

**读图结论**：六类角色各取所需；按手头任务跳到对应章节。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

六类角色与第一站：起一个能开发的容器（run_autonomy.py --platform x86_64 --as-host-user，第 4、5 章）；换平台或 profile（platforms.yaml 选 platform + profile，第 2 章）；改代码没生效（对照宿主 → 容器路径，第 5 章）；端口连不上（--publish（bridge）且 grpc.host 非回环，第 4、5 章）；重建镜像（改依赖或 CMake 才重建，第 3 章）；排障（路径 → IPC → 库 三段查，第 6 章）。判断自己属于哪类：看你现在手头是「起容器」「换平台」「改代码没生效」还是「端口连不上」。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![四件事四条路径：起容器、换组合、查路径、验端口。](images/diag_dkr_how.png)

**读图结论**：四件事四条路径：起容器、换组合、查路径、验端口。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

四条路径（入口 → 通过判据）：1 起容器——run_autonomy.py 选 platform + profile，入口 python3 docker/run_autonomy.py --platform x86_64 --as-host-user，通过判据「进容器四步自检通过」；2 换平台 / profile——platforms.yaml 选组合，入口 platforms.yaml: platform + profile，通过判据「镜像与端口都对」；3 改代码没生效——对照宿主 → 容器路径，入口 对照宿主路径与 /workspace/autonomy，通过判据「用容器内路径」；4 端口连不上——两个条件都满足（bridge 模式），入口 --publish 5005:5005 / grpc.host 非 127.0.0.1，通过判据「grpcurl localhost:5005 list」。所有路径的前提：先在宿主仓库根目录，确认 docker 可用。

### 导读 · 图 0-7 和谁配合：镜像管依赖，挂载与端口管可见性

![容器里跑同一套 Autonomy：源码挂进去、产物编出来、端口映射出来。](images/diag_dkr_integ.png)

**读图结论**：容器里跑同一套 Autonomy：源码挂进去、产物编出来、端口映射出来。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

配合关系：autolink 给它「容器内 launch 与通道」，收它「宿主端口映射」；autonomy 给它「源码挂载与构建产物」，收它「构建与运行」；autoviz 给它「X11 套接字与 /dev 挂载」，收它「3D 视口出图」；autodriver 给它「设备与 udev 挂载」，收它「硬件访问」；datasets 给它「只读 /data 数据集」，收它「数据读取」。要点：改了没生效先查挂载路径，连不上先查 --publish 与 grpc.host。

### 导读 · 图 0-8 使用者导航：按你要做的事找章节

![按任务查章节：第一列是任务，第三列是入口，第四列是通过判据。](images/diag_dkr_nav.png)

**读图结论**：按任务查章节：第一列是任务，第三列是入口，第四列是通过判据。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。起一个能开发的容器 → 第 4、5 章 → python3 docker/run_autonomy.py --platform x86_64 --as-host-user → 进容器四步自检通过；换平台或 profile → 第 2 章 → platforms.yaml 选 platform + profile → 镜像与端口都对；容器里改代码没生效 → 第 5 章 → 对照宿主 → 容器路径 → 用容器内路径；端口连不上 → 第 4、5 章 → --publish（bridge）且 grpc.host 非回环 → grpcurl localhost:5005 list；什么时候要重建镜像 → 第 3 章 → 改依赖或 CMake 才重建 → 标签固定不变。第一次用按从上往下走（第 4、5 章起一个能开发的容器）；已经在用，直接按任务跳章。

---

## 第 1 章 容器解决什么问题，边界在哪？

*镜像里装好依赖，宿主机只提供源码与运行时参数；平台 × profile 是唯一配置来源*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 容器解决什么问题，边界在哪？ |
| 学习目标 | 01. 说清容器方案的六条边界<br>02. 解释 platforms 与 profiles 两张表<br>03. 判断用脚本还是手写 docker run |
| 前置知识 | Docker 基础命令；Linux 挂载、IPC 与网络概念 |
| 核心概念 | 环境一致 · 平台 × profile · 六条边界 · 目录结构 · 脚本与手写 |
| 机制 | docker/config/platforms.yaml 是唯一配置来源：platform 选镜像，profile 选场景；容器只解决环境一致，不替代源码与参数。 |
| 案例 | 动图 1-7 从 platforms.yaml 走到容器内运行，动图 1-8 区分改什么要重建镜像、改什么不用。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界○ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

docker/ 下有一套构建脚本和一份 docker/config/platforms.yaml——后者是唯一的配置来源，平台决定用哪个镜像，profile 决定跑什么场景。

### 问题 · 图 1-1 解决什么问题

![三种环境差异集中在 base 镜像、GPU 直通与端口暴露，收进 platforms.yaml 两个维度。](images/diag_dkr_1_1.png)

**读图结论**：三种环境差异集中在 base 镜像、GPU 直通与端口暴露，收进 platforms.yaml 两个维度。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：同一套代码要在三种环境里跑，差别集中在 base 镜像、GPU 直通与端口暴露上。

**图中要点**：

| 环境 | 特点 | 差异点 |
|---|---|---|
| amd64 开发机 | 日常开发、CI | 桌面依赖、交叉工具链 |
| GPU 仿真机 | Isaac Sim 仿真 | GPU 直通、WebRTC 串流端口 |
| aarch64 板卡 | 板端部署 | base 镜像、国内软件源、无桌面 |

### 问题 · 图 1-2 平台 × profile 组合矩阵

![平台决定镜像与架构，profile 决定端口、环境变量、入口点与容器名。](images/diag_dkr_1_2.png)

**读图结论**：平台决定镜像与架构，profile 决定端口、环境变量、入口点与容器名。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图中要点**：

| 场景 | 平台 | profile |
|---|---|---|
| 日常开发、CI | x86_64 | 无（默认） |
| Isaac Sim 仿真 + WebRTC 串流 | nvidia | webrtc 或 navrl |
| 保留 Isaac 自带入口点 | nvidia | isaac-kit |
| 在 x86 镜像里交叉编 aarch64 | nvidia | cross |
| 板卡同架构原生调试 | aarch64 | 无 |

### 形式化 · 图 1-3 平台与 profile

![platforms 与 profiles 是两张表，profile 只写差异项，可用 use 继承再覆盖。](images/diag_dkr_1_3.png)

**读图结论**：platforms 与 profiles 是两张表，profile 只写差异项，可用 use 继承再覆盖。

*自制图：依据 docs/source/02_Installation 与 docker/config/platforms.yaml 整理*

`docker/config/platforms.yaml` 把「平台」与「profile」拆成两张表：平台决定镜像名、架构与基础镜像，profile 只写与默认不同的项——端口、环境变量、入口点与容器名。左侧 platforms 表三行：x86_64 对应 autonomy.platform.x86_64（amd64 开发与 CI）；nvidia 对应 autonomy.platform.x86_64.nvidia（gpu + isaac，Isaac Sim 场景）；aarch64 对应 autonomy.platform.aarch64（arch=arm64 原生构建）。右侧 profiles 表四行：webrtc 写端口 49100/udp 与 49100/tcp，LIVESTREAM=2、LIVESTREAM_PORT=49100、OMNI_KIT_ACCEPT_EULA=YES；navrl 用 use: webrtc 继承全部内容再改容器名 SpaceHero-navrl；isaac-kit 写 keep_entrypoint: true，保留 Isaac 自带入口点；cross 容器名 SpaceHero-cross，写 CMAKE_TOOLCHAIN_FILE=/opt/cross/toolchain.cmake、SYSROOT_DIR=/sysroot 与 AUTONOMY_CROSS=1，其中 SYSROOT_DIR 要指向目标 rootfs。新增场景优先用 use 复用，这就是这份配置的复用机制。矩阵的读法是先选平台（x86_64 / nvidia / aarch64），再在需要串流、交叉编译或保留 Isaac 入口点时叠加 profile；不叠加就是默认容器。

### 形式化 · 图 1-4 容器的六条边界

![六条边界任一不对，容器表现为能起来但没数据或改了没生效。](images/diag_dkr_1_4.png)

**读图结论**：六条边界任一不对，容器表现为能起来但没数据或改了没生效。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：这六条任一不对，容器里的程序都表现为「能起来但没数据」或「改了没生效」。run_autonomy.py 缺省 --net=host、--privileged 并挂满七条路径，不传 --ipc 与 --shm-size。

**图中要点**：

- **挂载 -v**：文件从哪来：宿主仓库挂到 /workspace/autonomy；不挂载，编的是镜像内旧代码。
- **共享内存**：内核资源给多少：/dev/shm 缺省只有 64 MB；脚本不传 --shm-size，大点云需手写 --shm-size=8g。
- **IPC 命名空间**：不传 --ipc 即私有命名空间（Docker 缺省），与其它容器的信号量天然隔离。
- **端口与监听**：外面能不能连进来：--publish 映射端口（bridge 模式），容器内 grpc.host 不能是 127.0.0.1。
- **工作目录 -w**：相对路径相对谁：固定 /workspace/autonomy，设错找不到 conf 与 data。
- **用户与属主**：--as-host-user 以宿主 uid:gid 进入，否则产物归 root 无法直接编辑。

### 形式化 · 图 1-5 容器的四条边界与对应参数，越界时的症状写在右侧

![容器四条边界对应四组 docker 参数，每条边界都有固定越界症状。](images/diag_dkr_1_5.png)

**读图结论**：容器四条边界对应四组 docker 参数，每条边界都有固定越界症状。

*自制图：依据 docs/source/04_Running 与 docker/run_autonomy.py 整理*

这张图按自检顺序列出四条边界，每条对应一组 docker 参数、一条核对命令与固定症状：共享内存对应 `--shm-size=8g` 与 `--ipc=private`，/dev/shm 默认只有 64 MB，大点云通道分配失败时小消息却正常，核对用 `df -h /dev/shm`；产物路径对应 build/release/bin，路径不对表现为 autolink.* 命令不存在，核对用 `ls build/release/bin`；launch 路径对应 /workspace/autonomy/autonomy/system/launch（AUTOLINK_LAUNCH_PATH），未设置时表现为 launch file not found，核对用 `echo $AUTOLINK_LAUNCH_PATH`；端口与监听对应 `--publish 5005:5005` 与容器内 grpc.host，只做端口映射不改监听地址依然连不上，核对用 `grpcurl localhost:5005 list`。症状一列即排障入口：先定位落在哪条边界，再改对应参数。

### 形式化 · docker/ 目录结构

~~~text
docker/
├── build_docker_x86_64.py     # x86_64 / nvidia 变体构建
├── build_docker_aarch64.py    # aarch64 变体构建（-f 必填）
├── run_autonomy.py            # 运行容器（平台/profile/挂载/端口）
├── config/
│   └── platforms.yaml         # 唯一配置来源：platforms + profiles
├── dockerfile/
│   ├── autonomy.x86_64.dockerfile
│   ├── autonomy.x86_64.nvidia.dockerfile
│   └── autonomy.aarch64.dockerfile
├── cross/  install/  scripts/
~~~

**要点**

- platforms.yaml 是唯一配置来源
- 两个构建脚本分别固定标签，不读命令行
- run_autonomy.py 把选平台/建容器/挂目录收在一处
- 容器内不需要宿主机依赖，宿主只需 Docker（与 NVIDIA 驱动）

第一次使用先跑 python3 docker/run_autonomy.py --list-configs 确认平台与 profile 名。

### 验证 · 图 1-6 用脚本还是手写 docker run

![日常开发用脚本（七条挂载、--net=host）；大共享内存或排查再手写 docker run。](images/diag_dkr_1_6.png)

**读图结论**：日常开发用脚本（七条挂载、--net=host）；大共享内存或排查再手写 docker run。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：日常开发优先用脚本：平台、profile、七条挂载与 --net=host 都已固化；大点云通道需要 8 GB 共享内存，而 run_autonomy.py 不暴露 --shm-size，只能手写 docker run 加 `--ipc=host --shm-size=8g`；一次性排查或逐项验证参数时再手写。

**图中要点**：

| 场景 | 方式 | 理由 |
|---|---|---|
| 日常开发 | docker/run_autonomy.py | 平台与 profile 已固化，七条挂载与 --net=host 开箱即用 |
| 大共享内存 | 手写 docker run | 脚本不暴露 --shm-size，需 --ipc=host --shm-size=8g |
| 一次性排查 | 手写 docker run | 参数可控，便于逐项验证 |
| CI | 脚本 + --as-host-user | 产物属主可控 |

### 验证 · 动图 1-7 从 platforms.yaml 到容器内运行

<video controls loop muted playsinline preload="metadata" poster="images/poster_dk_flow.png" aria-label="五步走完：选平台 → 构建镜像 → 启动容器 → 四步自检 → 启动全栈；端口可达 = 端口映射 且 监听地址不是回环。" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/dk_flow.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接或 GIF 兼容版。
</video>

[播放 2K 视频](videos/dk_flow.mp4) · [查看 4K 封面](images/poster_dk_flow_4k.png) · [GIF 兼容版](images/gif_dk_flow.gif)

**读图结论**：五步走完：选平台 → 构建镜像 → 启动容器 → 四步自检 → 启动全栈；端口可达 = 端口映射 且 监听地址不是回环。

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制动图与视频：依据 docs/source/02_Installation/05_docker.md 与 docker/ 脚本整理*

五步走完：① 在 platforms.yaml 选平台与 profile（platforms 决定镜像，profiles 写与默认不同的端口、环境变量、入口点、容器名，navrl 用 use 继承 webrtc）；② 构建镜像，三个变体、两个脚本固定标签；③ 启动容器：run_autonomy.py 或手写 docker run，缺省 --net=host、--privileged 与七条挂载，不传 --ipc 与 --shm-size（私有 IPC、64 MB /dev/shm）；④ 容器内四步自检：`df -h /dev/shm`、`ls build/release/bin`、`echo $AUTOLINK_LAUNCH_PATH`、`autolink node list`；⑤ 启动全栈并验证端口：host 模式直接占 8765/8766/5173，WebRTC profile 用 49100/udp 与 49100/tcp，5005 需要 --publish 且 grpc.host 非回环。

### 验证 · 动图 1-8 改什么要重建镜像，改什么不用

<video controls loop muted playsinline preload="metadata" poster="images/poster_dk_rebuild.png" aria-label="改源码不重建，改依赖或 CMake 配置才重建；/dev/shm 与端口属启动参数。" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/dk_rebuild.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接或 GIF 兼容版。
</video>

[播放 2K 视频](videos/dk_rebuild.mp4) · [查看 4K 封面](images/poster_dk_rebuild_4k.png) · [GIF 兼容版](images/gif_dk_rebuild.gif)

**读图结论**：改源码不重建，改依赖或 CMake 配置才重建；/dev/shm 与端口属启动参数。

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制动图与视频：依据 docs/source/02_Installation/05_docker.md 与 docker/ 脚本整理*

改什么要重建镜像：源码、conf、地图都在挂载的仓库根里，容器内改完即生效，不用重建镜像；依赖（apt/pip）或 CMakeLists、编译开关写进了镜像层，改完要加 -c 重建。端口映射、/dev/shm 大小、--ipc 属于 docker run 启动参数，既不用重建镜像，也不能靠改代码解决：/dev/shm 需手写 docker run `--ipc=host --shm-size=8g`，端口映射需 `--network bridge`。

---

### 小结 · 第 1 章复盘：认识 Docker 方案

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 环境可复现 | 镜像内置依赖 + platforms.yaml 单一配置源 | 图 1-3 与 --list-configs 核对 |
| 改源码不重建镜像 | 源码挂载与运行时参数分离 | 动图 1-8 改什么检查 |

**常见误解**

- × 改了源码就以为要重建镜像
- × 以为容器能屏蔽所有宿主机差异

**验证判据**

- ✓ 按图 1-3 说出平台与 profile 的继承关系
- ✓ 对照图 1-4 / 1-5 列出越界症状
- ✓ 按图 1-6 选择脚本或手写方式

**本章总结**

容器方案的收益是环境一致，代价是挂载、IPC、端口与工作目录四个边界要自己划清。

**遗留问题与待确认**

- 不同宿主机 Docker 版本的默认行为差异需按环境确认，待确认

**下一章**：[第 2 章 平台和 profile 如何在 platforms.yaml 中组合？](#第-2-章-平台和-profile-如何在-platformsyaml-中组合)

---

## 第 2 章 平台和 profile 如何在 platforms.yaml 中组合？

*platforms 选镜像，profiles 选场景；profile 可 use 继承再覆盖*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 平台和 profile 如何在 platforms.yaml 中组合？ |
| 学习目标 | 01. 读出三个平台与四个 profile 的差异<br>02. 用 use 继承写一个 profile<br>03. 按场景组合平台与 profile 启动 |
| 前置知识 | 第 1 章 platforms / profiles 概念；YAML 语法 |
| 核心概念 | 三个平台 · 四个 profile · use 继承 · platforms.yaml · 参数覆盖 |
| 机制 | platforms 表定义镜像与设备参数，profiles 表定义场景与参数覆盖；profile 可通过 use 继承再覆盖字段。 |
| 案例 | 图 2-1 / 2-2 分别列出三个平台与四个 profile，代码页给出两张 YAML 表与常用组合命令。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界○ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

用法：python3 run_autonomy.py --list-configs；python3 run_autonomy.py --platform nvidia --profile webrtc。

### 问题 · 图 2-1 三个平台

![三个平台一一对应三个固定镜像标签；nvidia 带 gpu、isaac，aarch64 指定 arm64。](images/diag_dkr_2_1.png)

**读图结论**：三个平台一一对应三个固定镜像标签；nvidia 带 gpu、isaac，aarch64 指定 arm64。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：平台决定用哪个镜像；与宿主架构不符时镜像无法运行。

**图中要点**：

| 平台 | image | 附加项 |
|---|---|---|
| x86_64 | autonomy.platform.x86_64 | 无 |
| nvidia | autonomy.platform.x86_64.nvidia | gpu: true、isaac: true |
| aarch64 | autonomy.platform.aarch64 | arch: arm64 |

### 直觉 · 图 2-2 四个 profile

![四个 profile：webrtc、navrl（继承 webrtc）、isaac-kit、cross。](images/diag_dkr_2_2.png)

**读图结论**：四个 profile：webrtc、navrl（继承 webrtc）、isaac-kit、cross。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：新增场景时优先用 use，避免复制端口与环境变量。

**图中要点**：

| profile | 内容 |
|---|---|
| webrtc | 端口 49100/udp 与 49100/tcp；LIVESTREAM=2、LIVESTREAM_PORT=49100、OMNI_KIT_ACCEPT_EULA=YES |
| navrl | use: webrtc，容器名 SpaceHero-navrl |
| isaac-kit | keep_entrypoint: true，保留 Isaac 镜像自带入口点 |
| cross | 容器名 SpaceHero-cross；CMAKE_TOOLCHAIN_FILE=/opt/cross/toolchain.cmake、SYSROOT_DIR=/sysroot、AUTONOMY_CROSS=1 |

### 形式化 · platforms.yaml：platforms 表

~~~yaml
platforms:
  x86_64:
    image: autonomy.platform.x86_64
  nvidia:
    image: autonomy.platform.x86_64.nvidia
    gpu: true
    isaac: true
  aarch64:
    image: autonomy.platform.aarch64
    arch: arm64
~~~

**要点**

- platforms 表决定镜像与架构
- x86_64：开发与 CI 默认镜像
- nvidia：gpu: true、isaac: true
- aarch64：arch: arm64
- 拉取不到镜像时设 AUTONOMY_DOCKER_BASE

platforms 表与 profiles 表是两份配置；平台名与镜像标签一一对应，标签由构建脚本写死。

### 例子 · platforms.yaml：profiles 表

~~~yaml
profiles:
  webrtc:
    ports: [49100:49100/udp, 49100:49100/tcp]
    env:
      LIVESTREAM: "2"
      LIVESTREAM_PORT: "49100"
      OMNI_KIT_ACCEPT_EULA: "YES"
  navrl:
    use: webrtc
    name: SpaceHero-navrl
  isaac-kit:
    keep_entrypoint: true
  cross:
    name: SpaceHero-cross
    env: {CMAKE_TOOLCHAIN_FILE: /opt/cross/toolchain.cmake,
          SYSROOT_DIR: /sysroot, AUTONOMY_CROSS: "1"}
~~~

**要点**

- profile 只写与默认不同的项：ports / env / name / use / keep_entrypoint
- navrl 用 use: webrtc 继承全部内容再改名
- cross 给 nvidia 镜像加 aarch64-linux-gnu 工具链与 sysroot
- --list-configs 只读列出平台与 profile 后退出

新增场景时优先用 use 继承，避免复制端口与环境变量。

### 例子 · 常用组合命令

~~~bash
# 列出平台与 profile
python3 docker/run_autonomy.py --list-configs

# 日常开发（x86_64，默认 profile）
python3 docker/run_autonomy.py --platform x86_64 --as-host-user

# Isaac Sim + WebRTC 串流
python3 docker/run_autonomy.py --platform nvidia --profile webrtc

# navrl（继承 webrtc，容器名 SpaceHero-navrl）
python3 docker/run_autonomy.py -p x86_64 -n yes --profile navrl

# nvidia 镜像 + host sysroot 交叉编 aarch64
SYSROOT_DIR=<rootfs> python3 docker/run_autonomy.py --platform nvidia --profile cross --build
~~~

**要点**

- -p 覆盖平台，-n auto|yes|no 控制 GPU 直通
- --build 进容器后跑 cmake --preset jdr-board 并编译（docker run --rm 一次性）
- cross 需要 SYSROOT_DIR 指向 rootfs
- 写错 profile 名字时找不到对应配置

不传 -p 时按本机架构与已有镜像自动检测平台；--nvidia 默认 auto。写错 profile 名会报 Unknown profile。

---

### 小结 · 第 2 章复盘：平台与 profile

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 配置组合可枚举 | platforms 与 profiles 两张表 | 代码页与 --list-configs 核对 |
| 配置可复用 | profile use 继承再覆盖 | 图 2-2 与 YAML 片段核对 |

**常见误解**

- × 把 profile 当成镜像标签
- × 继承后忘记覆盖字段，沿用父 profile 的参数

**验证判据**

- ✓ 运行 --list-configs 核对配置
- ✓ 按代码页读出一张 platforms 表
- ✓ 组合一次平台与 profile 启动

**本章总结**

平台决定跑在哪种机器与镜像上，profile 决定跑什么场景；两者分离让组合可枚举、可复用。

**遗留问题与待确认**

- 新增平台的驱动与硬件依赖验证未在本册展开，待确认

**下一章**：[第 3 章 三个镜像变体如何构建并固定标签？](#第-3-章-三个镜像变体如何构建并固定标签)

---

## 第 3 章 三个镜像变体如何构建并固定标签？

*三个变体、两个构建脚本、固定标签与构建失败模式*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 三个镜像变体如何构建并固定标签？ |
| 学习目标 | 01. 按用途选择三个镜像变体<br>02. 解释标签如何拼出<br>03. 按两个脚本参数完成一次构建 |
| 前置知识 | 第 1–2 章平台与 profile；Dockerfile 与 build-arg 基础 |
| 核心概念 | 三个变体 · aarch64 参数 · 标签规则 · 构建脚本 · 构建失败模式 |
| 机制 | 三个变体覆盖 x86 开发、带 GPU 的 Isaac 与 ARM 板端；两个构建脚本按平台与参数拼出固定标签。 |
| 案例 | 图 3-1 对照三个变体，图 3-2 给出 aarch64 参数，图 3-3 给出标签拼接规则，代码页给出构建命令。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

docker/ 目录提供三个镜像变体与两个构建脚本，覆盖 x86 开发机、带 GPU 的 Isaac 场景、以及 ARM 板端。

### 问题 · 图 3-1 三个镜像变体

![三个变体覆盖 x86 开发、Isaac GPU 与 ARM 板端；x86 镜像附带交叉编译器。](images/diag_dkr_3_1.png)

**读图结论**：三个变体覆盖 x86 开发、Isaac GPU 与 ARM 板端；x86 镜像附带交叉编译器。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：x86 镜像同时充当交叉编译环境；aarch64 变体用 ros:humble-ros-base，默认清华源，可用 BASE_IMAGE / UBUNTU_PORTS_MIRROR / ROS2_MIRROR 覆盖。

**图中要点**：

| 变体 | base 镜像 | 关键点 | 标签 |
|---|---|---|---|
| x86_64 | osrf/ros:humble-desktop | 仅 amd64；附带 aarch64 与 armhf 交叉编译器 | autonomy.platform.x86_64 |
| x86_64.nvidia | nvcr.io/nvidia/isaac-lab:2.2.0 | Isaac Sim 运行环境 | autonomy.platform.x86_64.nvidia |
| aarch64 | ros:humble-ros-base（BASE_IMAGE 可覆盖） | 默认清华 ubuntu-ports 与 ros2 源 | autonomy.platform.aarch64 |

### 形式化 · 图 3-2 aarch64 构建参数

![aarch64 默认用清华源，BASE_IMAGE / UBUNTU_PORTS_MIRROR / ROS2_MIRROR 均可覆盖。](images/diag_dkr_3_2.png)

**读图结论**：aarch64 默认用清华源，BASE_IMAGE / UBUNTU_PORTS_MIRROR / ROS2_MIRROR 均可覆盖。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：aarch64 默认用清华源（ubuntu-ports 与 ros2），BASE_IMAGE / UBUNTU_PORTS_MIRROR / ROS2_MIRROR 均可覆盖；构建脚本通过 build-arg 把它们传进 Dockerfile，换源只改参数。

**图中要点**：

| 参数 | 默认 | 作用 | 调错的后果 |
|---|---|---|---|
| BASE_IMAGE | ros:humble-ros-base | 换 base 不用改 Dockerfile | 私有仓库未登录时拉取失败；AUTONOMY_DOCKER_BASE 可覆盖 |
| UBUNTU_PORTS_MIRROR | 清华 ubuntu-ports | arm 端软件源 | 换到不可达源时 apt 卡住 |
| ROS2_MIRROR | 清华 ros2/ubuntu | ROS 2 软件源 | 同上 |

### 例子 · 图 3-3 标签如何拼出

![标签由脚本写死：autonomy.platform.x86_64 / .x86_64.nvidia / .aarch64；同名覆盖，保留多版本自行 docker tag。](images/diag_dkr_3_3.png)

**读图结论**：标签由脚本写死：autonomy.platform.x86_64 / .x86_64.nvidia / .aarch64；同名覆盖，保留多版本自行 docker tag。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：两个构建脚本各自固定一个标签，不接受命令行改名；要保留多版本，请在构建后用 docker tag 自己加后缀。

**图中要点**：

- x86 不带 -n：autonomy.platform.x86_64。
- x86 带 -n：autonomy.platform.x86_64.nvidia。
- aarch64 脚本：autonomy.platform.aarch64。
- 固定标签：两个构建脚本各自固定标签，不读命令行；同名镜像会被覆盖。
- 保留多版本：构建后用 docker tag 自己加版本后缀，脚本不管这件事。

### 例子 · 图 3-4 两个构建脚本的参数

![两个脚本的差别只有 -f：aarch64 必填，x86 可省略。](images/diag_dkr_3_4.png)

**读图结论**：两个脚本的差别只有 -f：aarch64 必填，x86 可省略。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：两个脚本的参数差别只有 -f 是否必填这一处，容易踩坑。

**图中要点**：

| 脚本 | 参数 | 说明 |
|---|---|---|
| build_docker_x86_64.py | -c / --clean | 加 --no-cache 从零重建 |
| build_docker_x86_64.py | -f / --dockerfile | 指定 Dockerfile，可选 |
| build_docker_x86_64.py | -n / --nvidia | 用 NVIDIA 变体与对应标签 |
| build_docker_aarch64.py | -c / --clean | 同上 |
| build_docker_aarch64.py | -f / --dockerfile | 必填，与 x86 脚本不同 |

### 例子 · 构建镜像

~~~bash
python3 docker/build_docker_x86_64.py            # 默认 amd64 开发镜像
python3 docker/build_docker_x86_64.py -n         # 切到 Isaac 变体
python3 docker/build_docker_x86_64.py -c         # 不用缓存，从零重建
python3 docker/build_docker_aarch64.py \
  -f docker/dockerfile/autonomy.aarch64.dockerfile

# 判断镜像是否可用（不进容器）
docker images | grep autonomy.platform
docker run --rm autonomy.platform.x86_64 ls /opt 2>/dev/null | head
~~~

**要点**

- 构建卡在 apt：aarch64 用 UBUNTU_PORTS_MIRROR 换源
- -n 构建失败：缺 NVIDIA 驱动或 token，先装驱动并确认 nvcr.io 可访问
- 只构建镜像不等于编译产物，--build 才在容器内编译
- 改了依赖或 CMake 配置要加 -c 重建；它们不在挂载范围内

容器里改源码不需要重建镜像（挂载生效）；改依赖或 CMake 配置要加 -c 重建，否则缓存会让镜像与脚本不一致。

### 边界 · 图 3-5 构建失败模式

![构建失败排查：源不可达、缺驱动/token、入口点被覆盖、-f 必填。](images/diag_dkr_3_5.png)

**读图结论**：构建失败排查：源不可达、缺驱动/token、入口点被覆盖、-f 必填。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：GPU 要在构建与运行两处都开，只开一端等于没有 GPU。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 构建卡在 apt | 软件源不可达 | aarch64 用 UBUNTU_PORTS_MIRROR 换源 |
| -n 构建失败 | 缺 NVIDIA 驱动或 token | 先装驱动，再确认 nvcr.io 可访问 |
| 容器内无 GPU | 运行时没加 --nvidia | 构建与运行两处都要开 |
| 产物属主是 root | 没加 --as-host-user | 加上并重建容器 |
| Isaac 起不来 | 入口点被覆盖 | 加 --keep-isaac-entrypoint 或用 isaac-kit |
| aarch64 脚本报缺参数 | -f 是必填 | 显式给 Dockerfile 路径 |

---

### 小结 · 第 3 章复盘：镜像变体与构建

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 镜像可复现 | 三个变体 + 固定标签规则 | 图 3-1 / 3-3 与 docker images 核对 |
| ARM 构建参数正确 | aarch64 build-arg 与构建脚本 | 图 3-2 与构建日志核对 |

**常见误解**

- × 用 latest 代替固定标签
- × 忽略 build-arg 与目标架构，构建出不可用镜像

**验证判据**

- ✓ 按图 3-1 为三种任务选变体
- ✓ 按图 3-3 手算出一次标签
- ✓ 按代码页完成一次构建并检查标签

**本章总结**

镜像构建的关键是可追溯：变体、参数与标签三者对应，才能在下一次构建复现同一环境。

**遗留问题与待确认**

- 各变体的镜像体积与构建耗时随基础镜像变化，待确认

**下一章**：[第 4 章 docker run 的哪些参数最容易漏？](#第-4-章-docker-run-的哪些参数最容易漏)

---

## 第 4 章 docker run 的哪些参数最容易漏？

*run_autonomy.py 参数、易漏语义、手写 docker run、七条挂载、网络与端口*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | docker run 的哪些参数最容易漏？ |
| 学习目标 | 01. 说清运行参数里最容易漏的五条容器语义<br>02. 逐条解释七条挂载的读写语义<br>03. 解释 Docker bridge 网络与端口映射 |
| 前置知识 | 第 1–3 章平台、profile 与镜像；Docker 运行参数基础 |
| 核心概念 | run_autonomy.py · 易漏语义 · 七条挂载 · 网络与端口 · bridge 网络 |
| 机制 | run_autonomy.py 把选平台、建容器、挂目录收在一处；缺省 --net=host、--privileged 与七条挂载，不传 --ipc 与 --shm-size（私有 IPC、64 MB /dev/shm）；大共享内存需手写 --ipc=host --shm-size=8g。 |
| 案例 | 图 4-2 列出五条易漏语义，图 4-4 / 4-5 给出七条挂载与越界后果，图 4-7 解释 bridge 网络。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 6/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

`docker/run_autonomy.py` 把「选平台 / 建容器 / 挂目录」三类参数收在一处；缺省 `--net=host`、`--privileged` 与七条挂载，不传 `--ipc` 与 `--shm-size`。

### 问题 · 图 4-1 run_autonomy.py 参数

![run_autonomy.py 收拢平台、profile、GPU、挂载、端口与网络；--build 是一次性 docker run --rm。](images/diag_dkr_4_1.png)

**读图结论**：run_autonomy.py 收拢平台、profile、GPU、挂载、端口与网络；--build 是一次性 docker run --rm。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：不传 -p 时自动检测平台（按本机架构与已有镜像）；-P 缺省含 8765/8766/5173，但 `--network=host` 时 Docker 忽略端口映射。对应环境变量：AUTONOMY_RUN_AS_HOST_USER=1、AUTONOMY_FORCE_RECREATE=1、AUTONOMY_KEEP_ISAAC_ENTRYPOINT=1、AUTONOMY_DATA_VOLUMES、AUTONOMY_DATASETS、AUTONOMY_PORTS、AUTONOMY_NETWORK。注意：帮助文本列出 rockship，但 platforms.yaml 只定义 x86_64 / nvidia / aarch64。实测 `-p rockship` 与单独 `--build`（脚本默认 rockship）都会在加载配置时报 `Unknown platform "rockship". Known: aarch64, nvidia, x86_64`，退出码 1；要用 `--build` 需显式指定已定义平台（如 `-p x86_64`）。

**图中要点**：

| 参数 | 默认 | 作用 | 调错的后果 |
|---|---|---|---|
| --profile | default | 场景：webrtc / navrl / isaac-kit / cross | 写错名字时找不到对应配置 |
| --list-configs | flag | 列出 platforms.yaml 的平台与 profile 后退出 | 无副作用 |
| -p / --platform | 自动检测 | 覆盖平台（x86_64 / nvidia / aarch64） | 与宿主架构不符时无法运行；rockship 未定义，加载即报错 |
| --build | flag | 进容器后跑 cmake --preset jdr-board 并编译 | 单独用默认 rockship，当前配置下加载即报错 |
| -n / --nvidia | auto | 是否直通 GPU（auto / yes / no） | 强制 yes 但没装驱动时启动失败 |
| --force-recreate | flag | 强制重建容器（cgroup 卡住时退到 -2 后缀） | 会丢掉容器内的临时改动 |
| --as-host-user | flag | 以宿主 uid:gid 进入 | 构建步骤可能需要额外权限处理 |
| --keep-isaac-entrypoint | flag | 保留 Isaac 镜像入口点 | 只对 NVIDIA 衍生镜像有效 |
| --datasets / --data-volume | 空 | 只读挂载到 /data / 额外数据卷 | 路径不存在时容器里是空目录 |
| -P / --publish | 含 8765/8766/5173 | 端口映射（bridge 模式生效） | --network=host 时被 Docker 忽略 |
| --network | host | 网络模式 | 要端口映射必须改成 bridge |

### 问题 · 图 4-2 运行参数里最容易漏的语义

![属主、GPU、Isaac 入口点、网络与默认端口五条语义；host 模式下 -p 被忽略。](images/diag_dkr_4_2.png)

**读图结论**：属主、GPU、Isaac 入口点、网络与默认端口五条语义；host 模式下 -p 被忽略。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：「-p 我写了但没生效」几乎总是因为在 host 模式下——Docker 忽略端口映射，不是命令写错。

**图中要点**：

- 属主：不加 --as-host-user 时容器内是 root，编译产物与录制文件都归 root，回到宿主无法直接编辑。
- GPU：--nvidia 要在构建与运行两处都开，只开一端等于没有 GPU。
- Isaac 入口点：--keep-isaac-entrypoint 只对 NVIDIA 变体有意义，常规覆盖会破坏它准备渲染环境的入口点。
- 网络：缺省 --net=host，服务直接占用宿主端口；host 模式下 -P/--publish 被 Docker 忽略。
- 默认端口：缺省已含 8765 / 8766 / 5173，Foxglove、OrbisView、Vite 可直接访问。

### 直觉 · 手写 docker run（逐项验证参数）

~~~bash
docker run -it --name SpaceHero-shm \
  --ipc=host --shm-size=8g \
  --net=host --privileged \
  -v "$PWD":/workspace/autonomy -v /dev:/dev \
  -v /etc/localtime:/etc/localtime:ro -v /run/dbus:/run/dbus \
  -v /lib/modules:/lib/modules:ro \
  --workdir /workspace/autonomy \
  autonomy.platform.x86_64 bash

# 进容器第一件事：核对共享内存
df -h /dev/shm | tail -1     # 手写 8g 应显示 8.0G
~~~

**要点**

- --ipc=host --shm-size=8g：大点云共享内存，脚本不传
- --shm-size 缺省 64 MB；只改 --ipc 不改大小仍会失败
- -v：不挂载时编的是镜像里的旧代码
- -w：工作目录决定相对路径如何解析

这段命令来自 FAQ，用于大共享内存场景：`--ipc=host --shm-size=8g` 把 /dev/shm 提到 8 GB，8 GB 来自基准与仿真实测的需求；run_autonomy.py 不传 --ipc 与 --shm-size，缺省得到私有 IPC 命名空间与 64 MB /dev/shm，因此需要手写，只改 --ipc 不改大小仍会在大包上失败。--net=host 与 --privileged 与脚本缺省一致；-v 不挂载时编的是镜像里旧代码，-w 决定相对路径。进容器先 `df -h /dev/shm | tail -1` 核对：脚本启动为 64M，手写 8g 应显示 8.0G。

### 形式化 · 图 4-3 docker run 的关键参数

![六组关键参数与后果：--ipc 管命名空间隔离，--shm-size 管 /dev/shm 上限；脚本不传这两项（私有 IPC、64 MB），大共享内存需手写 --ipc=host --shm-size=8g。](images/diag_dkr_4_3.png)

**读图结论**：六组关键参数与后果：--ipc 管命名空间隔离，--shm-size 管 /dev/shm 上限；脚本不传这两项（私有 IPC、64 MB），大共享内存需手写 --ipc=host --shm-size=8g。

*自制图：依据 docs/source/02_Installation/05_docker.md 与 docker/run_autonomy.py 整理*

这张图汇总 docker run 的六组关键参数与后果：`--ipc=private` 给容器独立 IPC 命名空间（不隔离时多个容器共享信号量会互相污染），`--shm-size=8g` 把 /dev/shm 从默认 64 MB 提到 8 GB（共享内存上限须容纳「块大小 × 块数」之和，8 GB 来自基准与仿真实测，大包块分配失败多因容量不足），`--as-host-user` 以宿主 UID 运行（不加则产物归 root，宿主不能直接改），`--nvidia` 做 GPU 直通（构建与运行两处都要开），`--datasets` / `--data-volume` 挂载数据（不挂时容器内看不到数据集），`--publish 5005:5005` 做桥接端口（还需把 grpc.host 从回环改掉）。注意两处与脚本的关系：`--as-host-user` 是 run_autonomy.py 的参数，其余是 docker run 参数；run_autonomy.py 不传 `--ipc` 与 `--shm-size`，缺省得到私有 IPC 命名空间与 64 MB /dev/shm；大点云需要 8 GB 时按 FAQ 手写 docker run 加 `--ipc=host --shm-size=8g`（只改 `--ipc` 不改大小仍会在大包上失败），进容器先 `df -h /dev/shm | tail -1` 核对：脚本启动为 64M，手写 8g 为 8.0G。

### 例子 · 图 4-4 七条挂载（run_autonomy.py 实际拼入）

![七条挂载：仓库、/dev、D-Bus、X11 读写；localtime、/lib/modules 与 /data 只读。](images/diag_dkr_4_4.png)

**读图结论**：七条挂载：仓库、/dev、D-Bus、X11 读写；localtime、/lib/modules 与 /data 只读。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：run_autonomy.py 实际挂入七条路径：读写的是仓库（<repo>:/workspace/autonomy，源码与构建产物，-w 固定在此）、/dev（串口、相机、输入设备）、/run/dbus（bluetoothctl 等系统调用）与 X11 套接字（autoviz 等 GUI）；只读的是 /etc/localtime（时区对齐）、/lib/modules（内核模块目录）与 --datasets 给的 /data（数据集，往里写会报 Read-only file system，不是 bug）。脚本缺省 --net=host 与 --privileged，不传 --ipc 与 --shm-size，得到私有 IPC 命名空间与 64 MB /dev/shm。

**图中要点**：

| 挂载 | 说明 |
|---|---|
| -v <repo>:/workspace/autonomy | 源码与构建产物，容器内工作目录固定在此 |
| -v /dev:/dev | 设备节点（串口、相机、输入设备） |
| -v /run/dbus:/run/dbus | D-Bus，bluetoothctl 等需要 |
| -v /etc/localtime:/etc/localtime:ro | 时区只读 |
| -v /lib/modules:/lib/modules:ro | 内核模块只读 |
| X11 套接字 | GUI 可视化 |
| --datasets 给的 /data（只读） | 数据集只读挂载，往里写会失败，不是 bug |

### 边界 · 图 4-5 深入：七条挂载的读写语义与越界后果

![挂载决定容器能看见什么、能不能写；只读挂载往里写会失败不是 bug。](images/diag_dkr_4_5.png)

**读图结论**：挂载决定容器能看见什么、能不能写；只读挂载往里写会失败不是 bug。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：run_autonomy.py 实际拼入的七条挂载按读写语义分三类。读写的是仓库（<repo>:/workspace/autonomy，源码与构建产物，容器内工作目录 -w 固定在此）、设备节点（/dev:/dev，串口、相机、输入设备）、D-Bus（/run/dbus，bluetoothctl 等系统调用）以及 X11 套接字（GUI 可视化）。只读的有三处：/etc/localtime:ro 让容器时区与宿主一致，否则日志按 UTC 记会差 8 小时；/lib/modules:ro 给内核模块目录；--datasets 指定的 /data 是只读数据集挂载，往里写会报 Read-only file system，这不是 bug，输出应写到 /workspace/autonomy 下的可写路径。另有两条容易忽略的事实：脚本缺省就带 --net=host 与 --privileged，且没有传 --ipc（即私有 IPC 命名空间）；改源码靠挂载生效不用重建镜像，但改依赖或 CMake 配置必须重建镜像，因为它们不在挂载范围。

**图中要点**：

| 挂载 | 读写 | 作用 | 漏挂 / 越界后果 |
|---|---|---|---|
| <repo>:/workspace/autonomy | 读写 | 源码与构建产物；-w 固定在此 | 不挂载 → 编的是镜像内旧代码，改了没生效；依赖或 CMake 配置仍须重建镜像 |
| /dev:/dev | 读写 | 设备节点：串口、相机、输入设备 | 设备打不开；设备号在重启后漂移时还要配 udev 规则 |
| /run/dbus | 读写 | D-Bus：bluetoothctl 等系统调用 | 报 unable to connect to system bus，蓝牙与系统服务不可用 |
| /etc/localtime:ro | 只读 | 时区与宿主一致 | 容器按 UTC 记日志，与宿主日志差 8 小时，按时间戳对照会错位 |
| /lib/modules:ro | 只读 | 内核模块目录 | 缺挂时内核模块相关工具报错；容器内本就不该加载模块 |
| X11 套接字 | 读写 | GUI 可视化（autoviz 等窗口） | 窗口打不开；无 X 转发时只能靠 Foxglove / Web 端看 |
| --datasets → /data | 只读 | 数据集只读挂载 | 往里写报 Read-only file system，这不是 bug；输出写到 /workspace/autonomy 下 |

### 边界 · 图 4-6 网络与端口

![缺省 --net=host，服务直接占宿主端口；端口映射与 grpc.host 要一起改。](images/diag_dkr_4_6.png)

**读图结论**：缺省 --net=host，服务直接占宿主端口；端口映射与 grpc.host 要一起改。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：容器内 bridge.pb.txt 的 grpc.host 若仍是 127.0.0.1，映射出去依然连不上。

**图中要点**：

| 事实 | 后果 |
|---|---|
| 缺省 --net=host | 服务直接占用宿主端口 |
| host 模式下 -P/--publish 被 Docker 忽略 | 映射不生效，别指望改端口 |
| 缺省已含 8765 / 8766 / 5173 | Foxglove、OrbisView、Vite 可直接访问 |
| 需要端口映射时改用 --network bridge | 非 host 模式才能 -p |
| --publish 5005:5005 | 只解决容器外能连到容器内 5005；grpc.host 仍须改 |

### 验证 · 图 4-7 Docker bridge 网络：veth pair / docker0 / iptables NAT

![切到 --network bridge 后才有 veth 与 docker0；-p 映射靠 iptables DNAT，容器内 grpc.host 不能是 127.0.0.1。](images/diag_dkr_bridge.png)

**读图结论**：切到 --network bridge 后才有 veth 与 docker0；-p 映射靠 iptables DNAT，容器内 grpc.host 不能是 127.0.0.1。

*自制图：依据 Docker 官方 bridge 网络文档与 docker/run_autonomy.py 整理*

左边是宿主命名空间，右边是容器命名空间：切到 `--network bridge` 后，容器 eth0（172.17.0.2）经 veth pair 接到宿主 docker0 网桥（172.17.0.1），端口发布靠 iptables PREROUTING 的 DNAT 把宿主:5005 转到容器 172.17.0.2:5005，出网再经 POSTROUTING MASQUERADE；容器内服务必须监听 0.0.0.0 或 172.17.0.2，不能是 127.0.0.1。对照本仓库的默认值：run_autonomy.py 缺省 `--net=host`，共享宿主网络命名空间，没有 veth 与 docker0，-P / --publish 被 Docker 忽略，端口直接占用宿主；只有显式 `--network bridge` 才有这条链路，且要配合 `-p 5005:5005` 做映射。图 4-6 与图 5-5 给出端口可达的两项判据：端口映射正确、监听地址非回环。

---

### 小结 · 第 4 章复盘：运行容器

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 容器内 Autolink 可通信 | 缺省私有 IPC + 64 MB /dev/shm + 七条挂载；大共享内存手写 --ipc=host --shm-size=8g | 图 4-2 / 4-4 / 4-5 核对 |
| 服务端口可达 | 端口映射与监听地址 | 图 4-6 / 4-7 核对 |

**常见误解**

- × 以为脚本已经开了 --ipc 与 8 GB 共享内存（缺省是私有 IPC 与 64 MB /dev/shm）
- × 以为容器内路径与宿主机路径相同

**验证判据**

- ✓ 用 run_autonomy.py 启动一次容器
- ✓ 按图 4-4 / 4-5 核对七条挂载
- ✓ 按图 4-6 检查端口与监听地址

**本章总结**

运行容器的难点是边界：共享内存、挂载与网络每一项漏配，都表现为「容器在跑但数据不通」。

**遗留问题与待确认**

- 宿主机与远端 Docker daemon 的挂载路径差异需按部署确认，待确认

**下一章**：[第 5 章 为什么改了代码却没生效？](#第-5-章-为什么改了代码却没生效)

---

## 第 5 章 为什么改了代码却没生效？

*宿主与容器路径对照、容器内启动、四步自检、数据流与端口监听*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 为什么改了代码却没生效？ |
| 学习目标 | 01. 对照宿主与容器路径<br>02. 在容器内启动并完成四步自检<br>03. 解释容器数据流与端口可达条件 |
| 前置知识 | 第 4 章运行容器与挂载；Linux 路径与端口基础 |
| 核心概念 | 路径对照 · 容器内启动 · 四步自检 · 数据流 · 端口监听 |
| 机制 | 容器把依赖与代码分开：宿主机提供源码挂载，容器内按固定路径构建与运行；混用两侧路径就会出现「改了没生效」。 |
| 案例 | 图 5-2 给出宿主与容器路径一一对照，图 5-3 画出容器数据流，图 5-5 给出端口可达的两个条件。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 6/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

容器把「依赖」与「代码」分开，代价是挂载、共享内存、端口、工作目录四个边界要自己划。

### 问题 · 图 5-1 路径对照（混用是「改了没生效」的常见原因）

![五组对照：源码、产物、配置、地图、数据集；宿主用 `$PWD`，容器内一律 /workspace/autonomy。](images/diag_dkr_5_1.png)

**读图结论**：五组对照：源码、产物、配置、地图、数据集；宿主用 `$PWD`，容器内一律 /workspace/autonomy。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：记住一条原则：在宿主机执行 docker run / run_autonomy.py 时用 `$PWD`（仓库根），在容器内一律用 /workspace/autonomy。五组对照：`$PWD` 读写挂载到 /workspace/autonomy；`$PWD/build/release` 对应 /workspace/autonomy/build/release（预设产物目录，不是 build/bin）；`$PWD/autonomy/<域>/conf` 对应同路径，改 conf 不需重建镜像；`$PWD/data/maps` 对应同路径，启动前 `mkdir -p data/maps`；`--datasets` 指定的目录只读挂载到 /data，往里写失败不是 bug。

**图中要点**：

| 用途 | 宿主路径 | 容器内路径 |
|---|---|---|
| 源码 | $PWD | /workspace/autonomy |
| 构建产物 | $PWD/build/release | /workspace/autonomy/build/release |
| 配置 | $PWD/autonomy/<域>/conf | /workspace/autonomy/autonomy/<域>/conf |
| 地图 | $PWD/data/maps | /workspace/autonomy/data/maps |
| 数据集 | --datasets 指定 | /data（只读） |

### 直觉 · 图 5-2 路径映射：宿主改的文件，容器里看见的是哪一份

![混用宿主与容器路径是「改了没生效」第一原因；容器内启动命令统一换 /workspace/autonomy 前缀。](images/diag_docker_paths.png)

**读图结论**：混用宿主与容器路径是「改了没生效」第一原因；容器内启动命令统一换 /workspace/autonomy 前缀。

*自制图：依据 docs/source/04_Running/05_docker_runtime.md 与 run_autonomy.py 整理*

路径混用是「改了没生效」最常见的原因。原则只有一条：在容器里，所有路径都以 /workspace/autonomy 开头；在宿主机上执行 docker run / run_autonomy.py 时用 `$PWD`。五组对照：宿主 `$PWD`（仓库根）对应容器 /workspace/autonomy，通过 -v <repo>:/workspace/autonomy 读写挂载；`$PWD/build/release` 对应 /workspace/autonomy/build/release，产物落在预设目录而不是 build/bin；`$PWD/autonomy/<域>/conf` 对应 /workspace/autonomy/autonomy/<域>/conf，改 conf 不需要重建镜像；`$PWD/data/maps` 对应 /workspace/autonomy/data/maps，启动前要 mkdir -p data/maps；--datasets 指定的目录映射为只读的 /data，往里写会失败，这不是 bug。容器内启动命令同样只把路径换成容器内路径：`export PATH=/workspace/autonomy/build/release/bin:$PATH`；`export AUTOLINK_LAUNCH_PATH=/workspace/autonomy/autonomy/system/launch`；cd /workspace/autonomy && mkdir -p data/maps；autolink launch start autonomy.launch。判断方法：先问「这条命令现在跑在宿主还是容器里」。

### 形式化 · 容器内启动

~~~bash
export PATH=\
  "/workspace/autonomy/build/release/bin:$PATH"
export AUTOLINK_LAUNCH_PATH=\
  "/workspace/autonomy/autonomy/system/launch"
cd /workspace/autonomy && mkdir -p data/maps
autolink launch start autonomy.launch
~~~

**要点**

- build/release/bin 而不是 build/bin（预设构建产物在预设目录）
- AUTOLINK_LAUNCH_PATH 必须指向容器内路径
- data/maps 要给定位写状态文件用
- 与宿主一致，只把路径换成容器内路径

三处容易漏：产物目录、launch 路径、data/maps 目录。

### 形式化 · 进容器四步自检

~~~bash
df -h /dev/shm | tail -1          # 1 共享内存：脚本 64M / 手写 --shm-size=8g 为 8.0G
ls build/release/bin | head        # 2 产物在预设目录
echo $AUTOLINK_LAUNCH_PATH         # 3 launch 路径
autolink node list                 # 4 进程是否都在
~~~

**要点**

- 第 1 项按启动方式预期：脚本 64M，手写 --shm-size=8g 为 8.0G
- 第 1、2 项错了，后面所有排错都会走弯路
- 四项都过再启动全栈
- autolink.* 命令不存在：PATH 未含 build/release/bin

四步自检是容器排障的第一道闸门：共享内存按启动方式应为 64M（脚本缺省）或 8.0G（手写 --shm-size=8g），产物在 build/release/bin，launch 路径指向容器内，node list 确认进程。

### 例子 · 图 5-3 容器数据流

![grpcurl -plaintext localhost:5005 list 可验证端口与监听地址两处都改对。](images/diag_dkr_5_3.png)

**读图结论**：grpcurl -plaintext localhost:5005 list 可验证端口与监听地址两处都改对。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图中步骤**：

1. **宿主源码 $PWD** — 经 -v 挂载到 /workspace/autonomy。
2. **容器内构建** — 产物落在 build/release。
3. **autolink launch** — 启动 autonomy.launch，用容器内路径。
4. **bridge 监听 5005** — grpc.host 不能是 127.0.0.1。
5. **--publish 映射** — 宿主 5005 可连；--network bridge 时生效。
6. **--datasets 挂载** — 只读 /data 提供数据集。

### 边界 · 图 5-4 端口与监听地址

![端口与监听地址是两件事，只做一件等于没做。](images/diag_dkr_5_4.png)

**读图结论**：端口与监听地址是两件事，只做一件等于没做。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：容器内 bridge.pb.txt 的 grpc.host 若仍是 127.0.0.1，服务端只监听回环，端口映射出去也连不上；而 host 网络模式下 -p 被 Docker 忽略，要映射必须先切 --network bridge。

**图中要点**：

| 项 | 说明 |
|---|---|
| --publish 5005:5005 | 把桥接端口暴露出去的最小配置，对应 bridge.pb.txt 的 port: 5005 |
| grpc.host | 容器内若仍是 127.0.0.1，服务端只监听回环，映射出去也连不上 |
| 两处一起改 | 可达 = 端口映射  且  监听地址 ≠ 回环 |
| 验证 | grpcurl -plaintext localhost:5005 list |
| 注意 | host 网络模式下 -p 被忽略，改端口需先切 --network bridge |

### 验证 · 图 5-5 深入：端口可达的两个条件与常见误配

![可达 = 端口映射 且 监听地址 ≠ 回环；host 模式忽略 -p，脚本缺省 64 MB /dev/shm。](images/diag_dkr_5_5.png)

**读图结论**：可达 = 端口映射 且 监听地址 ≠ 回环；host 模式忽略 -p，脚本缺省 64 MB /dev/shm。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

可达 = 端口映射  且  监听地址 ≠ 回环；只做一件等于没做

**图解读**：端口连不上通常是两个独立条件里少做了一个。条件一是端口映射：--publish 5005:5005 只解决「容器外能连到容器内 5005」，而且脚本缺省的 --net=host 模式下 Docker 会忽略所有 -p/-P，服务直接占用宿主端口，要改端口必须先切到 --network bridge。条件二是监听地址：容器内 bridge.pb.txt 的 grpc.host 若仍是 127.0.0.1，服务端只监听回环，端口映射出去也连不上，两处必须一起改。脚本缺省已含 8765、8766、5173 三个端口（Foxglove、OrbisView、Vite），在 host 网络模式下若宿主已有进程占用会直接绑定失败；选 webrtc profile 时额外需要 49100/udp 与 49100/tcp 同时放行，只选默认 profile 时 49100 不暴露。验证顺序：docker inspect 看 NetworkMode → 改 grpc.host → grpcurl -plaintext localhost:5005 list。 另：脚本不传 `--ipc` 与 `--shm-size`，缺省是私有 IPC 与 64 MB /dev/shm；大共享内存需手写 docker run 加 `--ipc=host --shm-size=8g`。

**图中要点**：

| 条件 / 参数 | 正确配置 | 不满足时的症状 | 验证方法 |
|---|---|---|---|
| 条件一：端口映射 | --publish 5005:5005（仅在非 host 网络生效） | 宿主或平台连不上 5005 | ss -lntp / grep 5005 |
| 缺省网络模式 | --net=host：服务直接占用宿主端口 | host 模式下 -p/-P 被 Docker 忽略，改端口不生效 | docker inspect 看 NetworkMode |
| 条件二：监听地址 | 容器内 bridge.pb.txt 的 grpc.host 改为非回环地址 | 只监听 127.0.0.1，端口映射出去依然连不上 | grpcurl -plaintext localhost:5005 list |
| 缺省已含端口 | 8765 / 8766 / 5173（Foxglove、OrbisView、Vite） | host 模式下与宿主进程抢端口直接绑定失败 | ss -lntp / grep -E '8765/8766/5173' |
| webrtc profile 端口 | 49100/udp 与 49100/tcp 同时放行 | 只选默认 profile 时 49100 不暴露，串流建不起来 | 换 profile 或手工 --publish 49100:49100 |
| 大共享内存（脚本缺省） | 手写 docker run 加 --ipc=host --shm-size=8g（脚本缺省 64 MB） | 点云/图像大包失败、小消息正常 | df -h /dev/shm / tail -1（64M / 8.0G） |

---

### 小结 · 第 5 章复盘：容器内运行与路径

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 改源码能生效 | 宿主—容器路径一一对照与挂载 | 图 5-2 与四步自检核对 |
| 端口可达 | 容器监听地址 + 宿主机映射两个条件 | 图 5-5 两项检查 |

**常见误解**

- × 在宿主机改源码后忘了挂载路径
- × 端口只检查容器内监听，不检查宿主机映射

**验证判据**

- ✓ 按图 5-2 对照一次路径
- ✓ 按代码页完成四步自检
- ✓ 按图 5-5 检查一次端口可达

**本章总结**

容器内运行的前提是路径与端口都说清楚；四步自检把「改没生效」变成可验证的路径问题。

**遗留问题与待确认**

- 非默认挂载布局的路径映射需按运行脚本确认，待确认

**下一章**：[第 6 章 路径、IPC、库版本，容器问题先查哪一段？](#第-6-章-路径ipc库版本容器问题先查哪一段)

---

## 第 6 章 路径、IPC、库版本，容器问题先查哪一段？

*路径 → IPC → 库 三段查；用户与属主、失败模式总表*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 路径、IPC、库版本，容器问题先查哪一段？ |
| 学习目标 | 01. 按路径 → IPC → 库顺序排查<br>02. 检查用户与属主导致的权限问题<br>03. 用失败模式总表定位现象 |
| 前置知识 | 第 4–5 章运行容器与容器内运行 |
| 核心概念 | 三段查 · IPC 与共享内存 · 库与版本 · 用户与属主 · 失败模式总表 |
| 机制 | 容器问题集中在路径、IPC、库版本三处接缝；run_autonomy.py 缺省用 --net=host 与 --privileged，并显式挂载七条路径、不传 --ipc 与 --shm-size（私有 IPC、64 MB /dev/shm）。 |
| 案例 | 图 6-1 到 6-4 分别给出路径、IPC、库与属主的检查项，图 6-5 汇总失败模式。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉✓ 形式化○ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

容器里的问题集中在三处接缝：路径、IPC、库版本。先说清一个前提——run_autonomy.py 缺省用 --net=host 与 --privileged，并显式挂了七条路径，不传 --ipc 与 --shm-size（私有 IPC、64 MB /dev/shm）。

### 问题 · 图 6-1 路径问题

![先问「这条命令现在跑在宿主还是容器里」；路径混用是改了没生效第一原因。](images/diag_dkr_6_1.png)

**读图结论**：先问「这条命令现在跑在宿主还是容器里」；路径混用是改了没生效第一原因。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：路径判断方法：先问「这条命令现在跑在宿主还是容器里」。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 看不到源码改动 | 挂载点不是仓库根 | 确认 autonomy_dev_dir 指向该 checkout |
| 报某个路径不存在 | 用了宿主绝对路径 | 换成 /workspace/autonomy/... |
| 写文件失败 | 挂载为 :ro | /data 与 /lib/modules 是只读的，不是 bug |
| 配置改了不生效 | 改的是宿主另一份拷贝 | 对照路径表确认是同一个文件 |
| autolink launch 找不到文件 | 容器内路径写成宿主路径 | 用 /workspace/autonomy/... |

### 直觉 · 图 6-2 IPC 与共享内存

![脚本不传 --ipc 与 --shm-size：得到私有 IPC 与 64 MB /dev/shm；大共享内存要手写 --ipc=host --shm-size=8g。](images/diag_dkr_6_2.png)

**读图结论**：脚本不传 --ipc 与 --shm-size：得到私有 IPC 与 64 MB /dev/shm；大共享内存要手写 --ipc=host --shm-size=8g。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：run_autonomy.py 不传 --ipc 与 --shm-size：得到私有 IPC 与 64 MB /dev/shm；同容器内跨进程不受影响，大点云按 FAQ 手写 docker run `--ipc=host --shm-size=8g`。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 同容器内多进程正常，跨容器收不到 | 两个容器 IPC 命名空间不同 | 让 --ipc 指向同一命名空间 container:<name> 或都用 host |
| 小消息正常，点云/图像失败 | /dev/shm 超过 64 MB（脚本缺省 64 MB） | 手写 docker run 加 --shm-size=8g 并核对 df -h /dev/shm |
| 报 Bus error 或段错误 | 共享内存段分配失败 | 提高 shm 上限并检查 --ipc |
| 大点云通道失败、小消息正常 | 脚本不传 --shm-size，/dev/shm 只有 64 MB | 脚本不暴露该开关，需手写 --shm-size=8g |

### 例子 · 图 6-3 库与版本

![宿主构建、容器运行最易库版本不一致：链接期通过、运行期崩，先比对 ldd。](images/diag_dkr_6_3.png)

**读图结论**：宿主构建、容器运行最易库版本不一致：链接期通过、运行期崩，先比对 ldd。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：「宿主构建、容器运行」模式下库版本不一致最常见：链接期通过、运行期崩，日志里只有信号。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 缺库 | 运行期依赖未带入 | 补齐依赖 |
| 启动即崩 | 库版本不一致 | 统一版本；比对两侧 ldd 输出 |
| 命令找不到 | 环境未加载 | 容器内重新 source |
| 宿主构建、容器运行崩溃 | 宿主 glog/protobuf/ceres 与镜像不同 | 比对 ldd，不要猜 |

### 例子 · 图 6-4 用户与属主

![不加 --as-host-user 产物归 root；长期开发应始终带上 --as-host-user。](images/diag_dkr_6_4.png)

**读图结论**：不加 --as-host-user 产物归 root；长期开发应始终带上 --as-host-user。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：不加时编译产物与录制文件都归 root，回到宿主无法直接编辑。

**图中要点**：

| 方式 | 行为 |
|---|---|
| 缺省 | 以 root 进入容器 |
| --as-host-user | 以宿主 uid:gid 进入，容器内新建文件在宿主上属主是你自己 |
| AUTONOMY_RUN_AS_HOST_USER=1 | 等价于 --as-host-user |
| 代价 | install_*.sh 与部分构建步骤可能需要额外权限处理 |
| 常见症状 | 二进制产物属主混乱通常就出在这一项 |

### 边界 · 图 6-5 失败模式总表

![按路径 → IPC → 库三段查；脚本缺省 64 MB，大包失败需手写 --shm-size=8g。](images/diag_dkr_6_5.png)

**读图结论**：按路径 → IPC → 库三段查；脚本缺省 64 MB，大包失败需手写 --shm-size=8g。

*自制图：依据 docs/source/02_Installation / 04_Running 与 docker 源码整理*

**图解读**：路径看 /workspace/autonomy，IPC 看 `--ipc` 与 shm 上限（脚本缺省 64 MB），库看两侧版本是否一致。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 点云通道失败、小消息正常 | /dev/shm 只有 64 MB（脚本缺省 64 MB） | 手写 docker run 加 --shm-size=8g |
| GPU 不可用 | 只在构建或只在运行时开 nvidia | 两处都开 |
| Isaac 起不来 | 入口点被覆盖 | 用 isaac-kit profile 或 --keep-isaac-entrypoint |
| autolink.* 命令不存在 | PATH 未含 build/release/bin | 显式 export |
| 平台连不上 5005 | 只做了端口映射 | 同时改 grpc.host |
| 产物归 root | 未加 --as-host-user | 加上并重建容器 |
| -p 写了没生效 | --net=host 模式下被忽略 | 改 --network bridge |
| 宿主编译产物在容器里崩 | 库版本不一致 | 比对 ldd，统一版本或容器内重建 |

---

### 小结 · 第 6 章复盘：排障与 FAQ

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 共享内存可用 | IPC 检查 + 共享内存大小核对 | 图 6-2 与 df -h /dev/shm 检查 |
| 库版本匹配 | 库与版本、用户属主检查 | 图 6-3 / 6-4 核对 |

**常见误解**

- × 一上来就重建镜像
- × 忽略用户与属主，只查权限位

**验证判据**

- ✓ 按图 6-1 检查路径与挂载
- ✓ 按图 6-2 检查共享内存与 IPC
- ✓ 按图 6-5 匹配一次失败现象

**本章总结**

排障顺序比技巧重要：先路径、再 IPC、最后库与版本；每段都有可执行的检查项。

**遗留问题与待确认**

- 不同内核的共享内存限制配置差异需按宿主机确认，待确认

---

## 全册复盘：下一步做什么？

- platforms.yaml 是唯一配置来源：三个平台（x86_64 / nvidia / aarch64）决定镜像，四个 profile（webrtc / navrl / isaac-kit / cross）决定场景
- 三个镜像变体：x86_64 带交叉工具链、nvidia 基于 Isaac Lab 2.2.0、aarch64 基于 ros:humble-ros-base 并用国内源
- 两个构建脚本固定标签：x86 脚本 -c/-f/-n，aarch64 脚本 -f 必填；同名镜像会被覆盖，需自行 docker tag
- run_autonomy.py 收拢平台/profile/挂载/端口；手写 docker run 用 --ipc=host --shm-size=8g 才有 8 GB 共享内存（脚本缺省 64 MB）
- 容器内路径固定 /workspace/autonomy，产物在 build/release；四步自检：shm、产物、launch 路径、node list
- 排障按路径 → IPC → 库三段查；--net=host 下 -p 无效，端口映射与 grpc.host 要一起改

学完本册后，按各章末的遗留问题与验证清单回到仓库复跑一遍。

---

## 附录

### A. 参考文档

- `docs/source/02_Installation/05_docker.md`
- `docs/source/04_Running/05_docker_runtime.md`
- `docs/source/18_Tools/07_docker_scripts.md`
- `docs/source/19_FAQs/05_docker.md`
- `docker/config/platforms.yaml`、`docker/run_autonomy.py`、`docker/build_docker_x86_64.py`、`docker/build_docker_aarch64.py`

### B. 命令速查

~~~bash
python3 docker/build_docker_x86_64.py
python3 docker/build_docker_x86_64.py -n
python3 docker/build_docker_x86_64.py -c
python3 docker/build_docker_aarch64.py -f docker/dockerfile/autonomy.aarch64.dockerfile
python3 docker/run_autonomy.py --list-configs
python3 docker/run_autonomy.py --platform x86_64 --as-host-user
python3 docker/run_autonomy.py --platform nvidia --profile webrtc
python3 docker/run_autonomy.py -p x86_64 -n yes --profile navrl
SYSROOT_DIR=<rootfs> python3 docker/run_autonomy.py --platform nvidia --profile cross --build
docker run -it --name SpaceHero-shm \\
  --ipc=host --shm-size=8g \\
  --net=host --privileged \\
  -v "$PWD":/workspace/autonomy -v /dev:/dev \\
  -v /etc/localtime:/etc/localtime:ro -v /run/dbus:/run/dbus \\
  -v /lib/modules:/lib/modules:ro \\
  --workdir /workspace/autonomy \\
  autonomy.platform.x86_64 bash
df -h /dev/shm | tail -1
~~~

---

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

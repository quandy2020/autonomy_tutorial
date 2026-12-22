# Autolink 通信框架教程

> 通信底座 · 六个问题六张图 · 八章图解 · 真实终端实录

| 项目 | 说明 |
|---|---|
| 一句话定位 | Autonomy 的通信底座：节点、通道、服务、动作、参数、定时器、调度器，一套 API 覆盖同进程 / 同机 / 跨机 |
| 适用仓库 | autonomy/src/autolink（核心库 511 个源文件、约 8.1 万行） |
| 参考文档 | docs/source/03_Communication/00_guide.md ~ 14_survey.md、18_Tools/06_autolink_tools.md、19_FAQs/06_autolink.md |
| 阅读方式 | PPT 一页一张图；每张图的详细解读、源码落点与实测证据在 Markdown 正文与讲稿备注里 |
| 前置知识 | C++17、Protobuf、Linux 进程与共享内存基础 |
| 建议学时 | 2.5 小时（含动手实验） |

## 导读

Autolink 是 Autonomy 的通信底座：定位、感知、规划、控制、任务等所有模块都通过它交换数据。它把「怎么传、怎么发现、怎么起停」从业务代码里拿出去，交给三层架构与部署形态决定——同一份代码，同进程走 INTRA 传对象句柄，同机跨进程走 SHM 写一次读持引用，跨主机才走 RTPS 序列化。

这份教程按「能画图就不写字」组织：目录后的六张图先回答六个问题——是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合，另附一张按任务跳章的使用者导航；八章正文每一节都是「一张图 + 一句结论」，详细解读、源码落点与实测数字写在图下的正文与讲稿备注里，只有代码与真实终端记录保留文字页。第 8 章是 2026-12-21 在容器 SpaceHero 内的真实终端记录（protoc 描述符集 → channel pub --descriptor-set → list / info / echo / hz）；第 2 章回答最容易选错的问题：消费模式与传输模式各自怎么定。

## 目录

1. [第 1 章 认识 Autolink](#第-1-章-认识-autolink)
2. [第 2 章 整体架构](#第-2-章-整体架构)
3. [第 3 章 节点与生命周期](#第-3-章-节点与生命周期)
4. [第 4 章 通道](#第-4-章-通道)
5. [第 5 章 服务与动作](#第-5-章-服务与动作)
6. [第 6 章 参数、定时器与调度](#第-6-章-参数定时器与调度)
7. [第 7 章 启动与工具链](#第-7-章-启动与工具链)
8. [第 8 章 实战与排查](#第-8-章-实战与排查)

### 图 0-1 · 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合](images/diag_al_sixq.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

导读图。左列：是什么——机器人域内通信的轻量级 C++ 框架，六种原语、三层结构、一套工具链；解决什么问题——跨进程慢、大包拷贝、发现流量、换部署改代码、问题难查；有什么好处——同一份代码由部署决定传输，同进程 INTRA 约 3 微秒、同机跨进程 SHM 约 8 微秒。右列：给谁用——业务开发、算法、驱动、工具 / CLI、平台 / 运维、值班排障六类角色；怎么用——看通道、写一条发布、录一段数据、起停与跨机四条路径；和谁配合——2026-12-21 对 src/autonomy 的 grep 实测 896 个源文件 include autolink 头文件（跨模块 448 + 自身 448），automsgs 定义类型、autoviz 负责显示。右侧标出展开章节：第 1 章回答前三个问题，第 2 章讲三层与传输，第 7–8 章给用法与排查，第 8 章讲配合。结论：Autolink 是 Autonomy 的通信底座——它只负责「怎么传」，消息长什么样归 automsgs，算法归各业务域。

### 图 0-2 · 五条特征、三层结构与核心库规模

![五条特征、三层结构与核心库规模](images/diag_al_what.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

五条特征：统一原语（节点、通道、服务、动作、参数、定时器、调度器）；零拷贝优先（同进程传对象句柄，同机跨进程走共享内存，跨主机才序列化）；无中心发现（节点启动即加入拓扑 JoinTheTopology，退出即离开，没有周期广播）；部署决定传输（同一份代码，INTRA / SHM / RTPS 由部署形态自动选择）；自带工具链（一个 autolink 二进制、12 组子命令，分观测、触发、改变状态三类）。三层：节点层管「谁发布、谁订阅、谁提供服务」，通道层管「借出缓冲、更新序号、唤醒等待的读者」，传输层管「INTRA 句柄 / SHM 共享内存 / RTPS 序列化」。底部是 2026-12-21 对 autolink/autolink 的实测规模：511 个源文件、约 8.1 万行，其中 transport 92 个、tools 79 个、scheduler 25 个。边界：Autolink 只负责通信；消息类型归 automsgs，算法归各业务域；同机不依赖 DDS，跨机才开 RTPS。

### 图 0-3 · 没有 Autolink 的六个现场、对应机制与使用者得到的结果

![没有 Autolink 的六个现场、对应机制与使用者得到的结果](images/diag_al_pain.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

六行：现场 → 机制 → 结果。① 跨进程传 16 B 要几十微秒还得序列化 → INTRA / SHM 按部署自动选 → 同进程约 3 微秒、同机跨进程约 8 微秒。② 调用点自己选传输、换部署就改代码 → 三层分离、传输对上层透明 → 同一份代码，部署决定走哪条路。③ DDS 周期宣告与匹配，节点一多就成负担 → JoinTheTopology 一次加入、一次查询 → 无中心、无周期广播。④ 1 MiB 大包每帧拷贝一次、延迟线性涨 → 借出 Loan + 发布 Publish → 1 MiB 单向约 17 / 200 微秒。⑤ 起一组模块要写 after 依赖与就绪等待 → XML launch 顺序即书写顺序 → 模块容忍上游未就绪就能起。⑥ 出问题只能加打印、靠猜 → 单二进制 12 组子命令 → list -> info -> hz -> echo 逐层收敛。共同机制：把「传输怎么走、怎么发现、怎么起停」从业务代码里拿出去，交给部署与工具。

### 图 0-4 · 一份业务代码经部署形态落到三种路径，给使用者带来六条收益

![一份业务代码经部署形态落到三种路径，给使用者带来六条收益](images/diag_al_benefit.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

左边是链路：一份业务代码写 CreateWriter<T>("/ch") 与 CreateReader<T>("/ch")，部署形态决定走 INTRA、SHM 还是 RTPS 三条路径之一。右边六条收益都落在使用者手里：写得少（同进程 / 跨进程 / 跨机，业务代码不改）；跑得快（16 B 约 3 / 8 微秒，1 MiB 约 17 / 200 微秒）；拆得开（进程合并或拆分不改任何业务逻辑）；查得到（12 组子命令：list / info / echo / hz / doctor）；起得稳（XML launch 顺序拉起，respawn / exit 四选一）；带得走（单二进制工具，自带观测，不依赖 DDS 生态）。代价：跨机要编 FastDDS 并配 IP 与 Domain；通道绑定只认名字、不校验类型；调度器是协作式，任务必须主动让出。

### 图 0-5 · 六类角色每天敲的命令与先读的章节

![六类角色每天敲的命令与先读的章节](images/diag_al_who.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

六类角色：业务开发（规划 / 控制 / 任务）每天用 CreateWriter / CreateReader / CreateClient，通道名与类型契约来自 automsgs，先读第 2、4、5 章；算法 / 感知 / 定位用回调读者只留最新、队列读者配 read_fifo，1 MiB 大包走 Loan / Publish，先读第 4 章；驱动 / 底盘跨进程走 SHM，用 launch + DAG（mainboard），AUTOLINK_IP 用真实网卡地址，先读第 7 章；工具 / CLI / 可视化每天敲 channel list / info / echo / hz / bw，自定义类型要带 --descriptor-set，先读第 7 章；平台 / 运维管 launch 分层编排、调度器优先级与 doctor / performance 巡检，先读第 6–7 章；值班排障按 doctor -> node list -> channel info -> channel hz -> channel echo 顺序收敛，先读第 8 章。判定角色：看每天 include 的头文件或每天敲的子命令。

### 图 0-6 · 先看一眼、代码发一条、录一段数据、起停与跨机四条路径与通过判据

![先看一眼、代码发一条、录一段数据、起停与跨机四条路径与通过判据](images/diag_al_how.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

四条路径（入口 → 通过判据）：① 先看一眼：确认通道在不在、谁在听，第一条命令 autolink channel list -v，判据是通道出现、写者读者都在；后续用 info / echo / hz 逐层确认。② 代码发一条：Writer 借出 -> 填充 -> 提交，入口 CreateWriter<T>() -> Write(ptr)，判据是 channel echo /ch --once 有输出。③ 录一段数据：逐条保存、离线复盘，命令 autolink recorder record -c /ch，判据是 recorder info 有通道与条数；配套 record / info / split / play 四个子命令。④ 起停与跨机：一组模块或跨主机链路，命令 autolink launch start x.launch，判据是 node list 出现节点、doctor 正常；跨机还要开 RTPS。所有路径的前提是进程入口固定顺序：Init -> CreateNode -> 建原语 -> Observe() -> Clear()；改完配置要重启进程才生效。完整终端实录见第 8 章。

### 图 0-7 · 六类任务、对应章节、第一条命令或入口与通过判据

![六类任务、对应章节、第一条命令或入口与通过判据](images/diag_al_nav.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

四列：任务 → 章节 → 第一条命令或入口 → 通过判据。① 先看到一条活的通道：第 3–4 章，autolink channel list -v / channel info <ch>，判据是通道出现、写者读者都在。② 在业务代码里发一条数据：第 2、4 章，CreateWriter<T>("/ch")，判据是 channel echo /ch --once 有输出。③ 录一段数据离线复盘：第 4、7 章，autolink recorder record -c /ch -o run.record，判据是 recorder info 显示通道与条数。④ 跨主机通信：第 7 章跨机 RTPS，编译 -DAUTOLINK_ENABLE_FASTDDS=ON 并设 AUTOLINK_TOPOLOGY_BACKEND=rtps，判据是 autolink doctor 三段无异常。⑤ 起停一组模块：第 7 章 launch，autolink launch start x.launch，判据是 autolink node list 出现节点。⑥ 线上排障：第 8 章，doctor -> node list -> channel info -> channel hz，判据是逐层收敛到第一现场。首次使用按序执行；已上手按任务跳章。

---

## 第 1 章 认识 Autolink

*先回答「它是什么、解决什么问题、什么时候不该用」*

Autolink 是 Autonomy 的通信底座。定位、感知、规划、控制、任务等所有模块都通过它交换数据。本章用三张图回答「它是什么、由什么组成、什么时候不该用」：通信篇的三组主题（图 1-1）、六种原语与各自语义（图 1-2）、与 ROS 2 / DDS 的取舍（图 1-3）。理解它的定位与边界，是读懂后续所有章节的前提。

### 图 1-1 · 十四页分成会用、会配、会跑三组

![十四页分成会用、会配、会跑三组](images/fig_comm_map.png)

*图源：docs/source/03_Communication/images/fig_comm_map.png*

这张导航图把通信篇拆成三组问题：「会用」是五个通信原语（节点、通道、服务、动作，以及贯穿它们的通道语义）；「会配」是四类配置面（参数、插件、日志、启动）；「会跑」是三个执行面（组件、定时器、调度器）。第 13、14 页分别是总览与可选的 Fast DDS。对应到本教程：会用对应第 3–5 章，会配与会跑对应第 6–7 章；建议读法：先跑通节点与通道，再按需补服务、动作与启动编排。

### 图 1-2 · 六种原语、各自语义、代码入口与适用场景

![六种原语、各自语义、代码入口与适用场景](images/diag_al_prims.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

六张卡片按「先认语义、再选原语、最后写代码」排列。节点 Node：通信容器，持有读者、写者、服务、客户端并把回调分发到执行器，入口 autolink::CreateNode("planner")，每个进程一个主节点。通道 Channel：单向数据流，写者发布一次、任意多个读者接收，回调或队列两种消费，入口 CreateWriter<T> / CreateReader<T>，用于控制、感知、状态流。服务 Service：同步问答，客户端发请求并等待响应或超时，入口 CreateService<Req, Res> / CreateClient，用于查询、命令、切模式。动作 Action：长任务协议，目标、反馈、取消、结果四件套，状态对齐 ROS 2，入口 SimpleActionServer<ActionT>，用于长耗时、可取消、带反馈的任务。参数 Parameter：节点内可远程读写的值，三层覆盖、运行期可改、不落盘，入口 ParameterClient 与 param get / set，用于调试期阈值与限速。定时器 Timer：按周期触发回调，所有定时器共用两级时间轮与一个 Tick 线程，入口 autolink::Timer(20, fn)，用于固定频率控制与心跳。选型顺序：数据流 -> 通道；一问一答 -> 服务；长任务可取消 -> 动作；运行期调参 -> 参数；固定节拍 -> 定时器。

### 图 1-3 · Autolink 的选择与代价边界逐项对照

![Autolink 的选择与代价边界逐项对照](images/diag_al_vs_ros.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

API 风格接近 ROS 2（节点、发布者、订阅者、服务、动作），实现完全自研，同机不依赖 DDS。左列「得到」：同机默认 INTRA + SHM，16 B 约 3 / 8 微秒；拓扑一次加入、一次查询，无周期发现流量；消息由 Protobuf 定义，编译期生成头文件；启动编排用 XML launch，没有 after 依赖；工具链内置于 autolink 单二进制，12 组子命令。右列「付出」：跨主机需编译 -DAUTOLINK_ENABLE_FASTDDS=ON；不能像 DDS 自动发现，需配 IP 与 Domain；生态工具少于 ROS 2，需用自带 CLI 与 autoviz；通道绑定只认名字、不校验类型，需自行保证契约；调度器为协作式，任务必须主动让出。选型判断：同机部署优先 Autolink；需要与 ROS 2 生态互通时走桥接；跨主机先评估是否真的需要，再开 RTPS。延迟数字来自仓库基准（单机、三次重复取中位）。

---

## 第 2 章 整体架构

*两个进程之间，一条消息要走三层*

本章从整体看 Autolink 的运行方式：三层职责如何划分（图 2-1），一次发布经历哪四步（图 2-2），三种传输模式如何由部署形态决定（图 2-3、图 2-5），消费模式与传输模式怎么选（图 2-4），拓扑发现（图 2-6）与线程模型（图 2-7），初始化与关闭的固定顺序（代码页），源码地图（图 2-8）与一次 Write() 在源码里的七步（图 2-9）。

### 图 2-1 · Autolink 三层架构与各层职责

![Autolink 三层架构与各层职责](images/diag_autolink_arch.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

这张图把 Autolink 拆成三层，每层只回答一个问题。节点层回答「谁在发、谁在收」：Writer / Reader 是通道端点，Service / Client 是一问一答，Action 是带反馈与取消的长任务，Timer 与 Parameter 提供周期任务和运行期参数，HasReader() / GetReaders() 在节点层就能拿到订阅关系。通道层回答「怎么排队、怎么通知」：话题通道区分回调读者与队列读者，ObserveQueue 只保留最新；服务通道管请求 / 响应与超时；动作通道管目标、结果、反馈与抢占；JoinTheTopology 做发现，无中心、不周期广播，只通知当前订阅者。传输层回答「字节落在哪」：同进程 INTRA 传对象句柄，不拷贝（16 B 约 3 us、1 MiB 约 17 us）；同机跨进程 SHM 写一次、读者持引用（16 B 约 8 us、1 MiB 约 200 us）；跨主机 RTPS 做线上序列化，依赖 Fast DDS 3.x，默认 OFF。理解分层的收益很直接：打开 RTPS 不改任何上层代码，HasReader() 为假时提交几乎零成本，写入即提交、无序列化，大包不会线性变慢。

### 图 2-2 · 一次写入的四步与三层职责

![一次写入的四步与三层职责](images/fig_pub_steps.png)

*图源：docs/source/03_Communication/images/fig_pub_steps.png*

写端只有一个入口 `Writer<T>`。节点层只做声明（Node 持有 Writer / Reader / Service / Timer）；通道层管一块内存、一个序号、一次通知；传输层按部署形态选路：INTRA 传对象句柄、SHM 传块偏移、RTPS 序列化成字节。四步固定顺序：`AcquireMessage()` 借出 → 填字段 → `Write(ptr)` 提交（更新序号并通知等待者）→ `Observe()` 取走。真零拷贝路径为 `Loan()` + `Publish()`，Publish 只接受 Loan() 借出的消息。

### 图 2-3 · INTRA / SHM / RTPS 的触发条件、内存语义与基准延迟

![INTRA / SHM / RTPS 的触发条件、内存语义与基准延迟](images/diag_al_transport.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

三张卡片对应三条路。INTRA：触发条件是同一进程，语义是传对象句柄、不拷贝，16 B 单向约 3 微秒、1 MiB 约 17 微秒。SHM：触发条件是同机不同进程，语义是写一次、读者持引用，16 B 约 8 微秒、1 MiB 约 200 微秒，两进程共享内存配置须一致。RTPS：触发条件是跨主机且需编译开启，语义是线上序列化，延迟高于前两者，需要 Fast DDS 3.x。下半部分把三种部署位置画成图：进程 A 内 Writer 与 Reader 直连；进程 A 的 Writer 与进程 B 的 Reader 经共享内存块；主机 A 与主机 B 经网络 RTPS。数据来自仓库基准：单机、三次重复取中位。选型含义：把进程边界当作部署边界，把模式选择交给部署，而不是在每个调用点做判断。

### 图 2-4 · 消费模式与传输模式的两步选型

![消费模式与传输模式的两步选型](images/diag_autolink_flow.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

选型拆成两个彼此独立的问题。问题 1 是消费模式：需要逐条处理每条消息（录制、离线复盘）就用队列读者，读者自己持有缓冲区、先进先出，read_fifo 默认 false（优先最新），录制必须显式设 true；只要最新值（控制、感知、状态）就用回调读者，CreateReader<T>(name, callback) 只保留最新一帧，pending_queue_size 默认 1，超出即丢。调大队列深度只增加内存与延迟，不会降低端到端延迟，控制回路用默认值即可；出现丢帧先看发布端回调耗时，而不是先加队列。问题 2 是传输模式，由写者与读者的部署位置决定：同进程走 INTRA，传对象句柄不拷贝；同机跨进程走 SHM，写一次、读者持引用；跨主机才走 RTPS，需要编译 -DAUTOLINK_ENABLE_FASTDDS=ON（默认 OFF）、设 AUTOLINK_TOPOLOGY_BACKEND=rtps、把 AUTOLINK_IP 设为真实网卡地址（不能是回环）、两端 AUTOLINK_DOMAIN_ID 相同（默认 80）。选 rtps 但没编 FastDDS 会直接报错，不会静默回退。误配的典型症状：回调读者做录制导致中间帧缺失；控制回路用大队列消费到旧帧；AUTOLINK_IP 打成回环，SHM 与 RTPS 都走不通。

### 图 2-5 · 三问判定链、失败信号与回退

![三问判定链、失败信号与回退](images/diag_al_decision.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

三问从近到远，答完即定模式。Q1 同一进程？是 -> INTRA，传对象句柄不拷贝，16 B 约 3 微秒、1 MiB 约 17 微秒（仓库基准 RTT/2）。Q2 同一主机？是 -> SHM，写一次读者持引用，16 B 约 8 微秒、1 MiB 约 200 微秒，两进程共享内存配置须一致。Q3 跨主机？是 -> RTPS，需开 -DAUTOLINK_ENABLE_FASTDDS=ON（默认 OFF），后端 rtps，AUTOLINK_IP 用对端可达网卡，域号两端相同（默认 80）。三问都答「否」：没有第四种模式。失败信号与回退：选了 rtps 但没编 FastDDS，工厂直接报 rtps requires ...，不静默回退；BACKEND=rtps 且 Start 失败会回退 local，只保同机可用，跨机仍须修好；AUTOLINK_IP 打成回环地址，共享内存与 RTPS 都走不通；只想确认三段是否正常，跑 autolink doctor 看 Environment / Topology / Summary。选型顺序：能同进程就同进程，需要故障隔离就跨进程，两条都不满足才用网络。

### 图 2-6 · Autolink 拓扑发现与 DDS 周期宣告的对比

![Autolink 拓扑发现与 DDS 周期宣告的对比](images/diag_al_topo.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

没有中心服务器，也没有周期广播。节点 A 启动后 JoinTheTopology 记录自身角色（写者、读者、服务）；节点 B 启动后订阅拓扑变化并做一次查询，得知 A 的存在；A 发布时只通知当前订阅者，无人订阅则不做任何写操作；节点退出即离开拓扑，因此拓扑视图始终反映当前存活进程。右侧对照 DDS：DDS 需要周期性宣告与匹配，节点一多，发现流量本身成为负担，PID 与时延随规模上升。代价是跨主机必须显式开启 RTPS，不能像 DDS 那样自动发现。一句话：本实现把「谁知道谁」压到一次加入与一次查询。

### 图 2-7 · 执行器线程、定时器线程与通道通知路径的职责与注意事项

![执行器线程、定时器线程与通道通知路径的职责与注意事项](images/diag_al_threads.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

三条路径各管一段。执行器线程负责分发通道回调：回调阻塞会推迟同节点其它回调，图中通道 A 的回调 A 慢，通道 B 的回调 B 只能等 A 让出。定时器线程负责触发周期任务：Tick 每 2 ms 一次，所有定时器共用单例时间轮与这一条线程，到期一起触发，周期任务不应等待通道。通道通知路径负责唤醒等待者：Write() 只唤醒已订阅且正在等待的读者，HasReader() 为假时提交几乎零成本、不做写操作。红线：回调里做重活是性能问题的主要来源。诊断信号是 hz 低于期望或控制周期抖动：先查回调耗时，再把重活投递到处理队列或线程池，不要在回调里等另一条通道。

### 初始化与关闭顺序

```cpp
autolink::Init("autonomy.planning");   // 日志 + 运行时
auto node = autolink::CreateNode("planner");
// ... 建通道、注册回调 ...
node->Observe();                        // 进入分发（阻塞）
autolink::Clear();                      // 退出前清理
```

**要点**

- `Init` 幂等，可重复调用
- `Observe()` 阻塞，返回即表示节点已停止
- `Clear()` 释放在途消息与线程
- 跳过 `Clear()` 可能遗留共享内存引用

进程入口的固定顺序不能换：`Init` → `CreateNode` → 建原语 → `Observe` → `Clear`。跳过 `Clear()` 的进程在退出时可能遗留共享内存引用，后续进程启动会看到「块被占用」。

### 图 2-8 · 六个源码目录的文件数与职责

![六个源码目录的文件数与职责](images/diag_al_sourcemap.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

六个目录按「读源码从 node/ 入手」排列，文件数为 2026-12-21 对 autolink/autolink 的统计（.h / .hpp / .cpp），整个核心库 511 个文件、约 8.1 万行。node/ 14 个：生命周期、Writer / Reader、回调分发；data/ 13 个：channel_buffer、观测队列、溢出丢帧；transport/ 92 个：INTRA / SHM / RTPS 三条路径；service_discovery/ 36 个：JoinTheTopology 与服务发现；timer/ 7 个与 scheduler/ 25 个：两级时间轮、组与处理器；logger/ 与 conf/ 14 个：glog 同步、AsyncLogger 异步。读源码建议从 node/ 入手，对照本教程的 API 示例，再看 data/ 与 transport/ 理解零拷贝路径。

### 图 2-9 · 从 Write(msg) 到读者取走 shared_ptr 的七个环节与源码落点

![从 Write(msg) 到读者取走 shared_ptr 的七个环节与源码落点](images/diag_al_writepath.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

从业务代码的 Write(msg) 到读者拿到 shared_ptr，中间只有四层，每层都能在源码里指出来。① 写消息：node/writer.hpp 的 Write 把消息用 make_shared 包成 shared_ptr，转调 Write(ptr)；小消息用 Write(msg)，大消息走借出路径。② 零拷贝：node/writer.hpp 的 Loan / Publish，Loan(payload) 借出缓冲、Publish 提交；点云、图像走 Loan 路径，免大内存拷贝。③ 交给传输：node/writer.hpp 的 Transmit 调 transmitter_->Transmit(msg_ptr)；同一份代码，拓扑决定 INTRA / SHM / RTPS。④ 加入拓扑：node/writer.hpp 的 Init 调 CreateTransmitter<T>(role_attr_) 与 JoinTheTopology()；构造 Writer 时就注册，不是首次 Write。⑤ 读者取帧：data/channel_buffer.hpp 的 Fetch，read_fifo=false 取 Tail 最新，true 取 Head 最旧；默认只拿最新帧，录制必须 read_fifo=true。⑥ 取走释放：data/channel_buffer.hpp 的 Take 取走 shared_ptr 并清空被跳过的槽；跳过的帧立即释放，深度不是越大越好。⑦ 溢出丢帧：data/channel_buffer.hpp 打 ADEBUG << read buffer overflow, drop_message；日志出现 drop_message 就是读者慢于写者。read_fifo 默认 false（reader.hpp）、pending_queue_size 默认 1（ReaderOption）——「回调慢就丢中间帧」在源码里有明确出处。

---

## 第 3 章 节点与生命周期

*一处声明、统一分发*

节点是通信层的容器：它持有读者、写者、服务、客户端与定时器，并负责把回调分发到执行器。本章按「建节点 -> 起名字 -> 看它持有什么 -> 回调怎么写 -> 进程怎么拆」展开：四阶段生命周期（图 3-1）、最小可运行节点（代码页）、命名规范（图 3-2）、节点持有什么（图 3-3）、回调三条纪律（图 3-4）、多节点与多进程（图 3-5），最后给出两条调试命令（代码页）。

### 图 3-1 · 节点生命周期与它持有的对象

![节点生命周期与它持有的对象](images/fig_node_life.png)

*图源：docs/source/03_Communication/images/fig_node_life.png*

四步固定顺序：`Init` 初始化日志、调度器与拓扑（幂等）→ `CreateNode` 成为拓扑一员，可带命名空间 → 声明对象（CreateWriter / CreateReader / CreateService）→ `Observe()` 阻塞式分发入口，返回即节点停止 → `Clear()` 释放通道与线程、回收共享块。右侧是节点持有的五类对象及构造签名；Timer 独立构造、绑定调度器。一个进程通常只有一个主节点，要隔离回调应再开进程。

### 最小可运行节点

```cpp
#include "autolink/autolink.hpp"
#include "automsgs/proto/msgs/geometry_msgs/twist_stamped.pb.h"

int main(int argc, char** argv) {
  autolink::Init("demo");
  auto node = autolink::CreateNode("demo_node");
  auto writer = node->CreateWriter<automsgs::msgs::geometry_msgs::TwistStamped>("/cmd_vel");
  auto reader = node->CreateReader<automsgs::msgs::geometry_msgs::TwistStamped>(
      "/cmd_vel",
      [](const std::shared_ptr<automsgs::msgs::geometry_msgs::TwistStamped>& msg) {
        // 回调在分发线程上运行，保持短小
      });
  node->Observe();
  autolink::Clear();
  return 0;
}
```

**要点**

- 链接 `autolink` 与 `automsgs`
- 生成的头文件目录加入包含路径
- `/cmd_vel` 契约是 `TwistStamped`
- 控制域与底盘按同一类型收发

编译时需要链接 `autolink` 与 `automsgs`，并让生成的头文件目录在包含路径中。`/cmd_vel` 的契约是 `TwistStamped`，带采集时间戳与坐标系。

### 图 3-2 · 节点名、命名空间、通道名的规则、示例与改名后果

![节点名、命名空间、通道名的规则、示例与改名后果](images/diag_al_naming.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

三样东西各有规则。节点名：小写、可含下划线，进程内唯一，例 planner / controller，进程内重名时第二个节点创建失败。命名空间：小写，用于分组，例 /autonomy，分组名与节点名一起构成拓扑身份。通道名：以斜杠分层的名词短语，例 /localization/odom，改名会让既有订阅者全部断链。仓库里的真实通道名：/localization/odom、/plan、/cmd_vel、/map/query、/autolink/rosout。写进代码前先想清楚它会不会被录制、被订阅、被面板引用：命名是契约的一部分，通道名属于破坏性变更，需要保留旧名一段时间或同步更新所有订阅方。

### 图 3-3 · 节点持有的对象、创建方式、删除方式与 Timer 的独立生命周期

![节点持有的对象、创建方式、删除方式与 Timer 的独立生命周期](images/diag_al_node_owns.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

节点 Node 由 autolink::CreateNode(name, ns) 创建，一个进程一个主节点。它持有四类通信成员：写者 Writer 用 CreateWriter<T>(name) 创建、随节点销毁；读者 Reader 用 CreateReader<T>(name[, callback]) 创建、可用 DeleteReader 显式删除；服务 Service 用 CreateService<Req, Res>(name, handler) 创建、随节点销毁；客户端 Client 用 CreateClient<Req, Res>(name) 创建、随节点销毁。读者可以显式删除，因为高频创建与销毁读者是常见模式（例如按需订阅某路传感器），高频订阅与退订的场景要显式调用 DeleteReader，避免通道与缓冲长期占用。Timer 不在节点里：autolink::Timer(period_ms, fn, once) 是独立对象，Start() 启动、Stop() 停止，绑定到调度器，不随节点的读者一起被清理；失效场景是 period = 0 或 >= 65536 时返回 false，节点销毁时 Timer 不会跟着停，需要定时器的进程要自己 Start / Stop。

### 图 3-4 · 三条回调约束、对应典型故障与重活的三个去处

![三条回调约束、对应典型故障与重活的三个去处](images/diag_al_callback3.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

三条约束对应三类典型故障。01 不做重活：不在回调里做磁盘写入、网络请求或大块内存分配，否则表现为控制周期抖动。02 不等待通道：不在回调里等待另一个通道，会形成隐式依赖与死锁风险，表现为启动顺序依赖。03 不抛异常：不在回调里抛出异常，异常会终止分发线程，表现为进程无日志退出。回调在分发线程上运行，保持短小；回调阻塞会推迟同节点其它回调。回调里该做的三件事：校验 -> 拷贝必要字段 -> 投递到处理队列或线程池。重活三去处：线程池、独立线程、另一条通道（让下游用自己的节拍消费）。把重活投递到处理队列或线程池，是唯一正确的做法。

### 图 3-5 · 三种部署形态的代价与适用场景

![三种部署形态的代价与适用场景](images/diag_al_deploy.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

默认部署：每个域一个进程、进程内一个主节点——重启控制不影响定位。代价是跨进程走共享内存，内存语义从「传句柄」变成「写一次、读持引用」。三种形态对照：同进程多职责（一个节点 + 多个原语）代价是回调互相影响，适用于原型、小工具；故障隔离（每个域一个进程）代价是跨进程走共享内存，是默认选择，重启控制不影响定位；高频小数据（同进程 INTRA）代价是无法独立重启，适用于延迟最敏感的链路。一句话：别把回调堆在一起；默认选一域一进程；只给延迟让路时用同进程 INTRA。

### 调试命令

```bash
autolink node list              # 当前拓扑里的节点
autolink node info planner -a   # 该节点的通道、服务、定时器
```

**要点**

- 节点列表为空：进程未启动、`Init` 失败、或运行时配置不一致
- 先看进程是否在，再看 `Init` 的返回值

节点列表为空通常意味着：进程未启动、`Init` 失败、或两个进程使用了不同的运行时配置。

---

## 第 4 章 通道

*数据流动的唯一形式：写者发布一次，任意多个读者接收*

理解通道要抓住三件事：两种消费模式、内存如何借出与归还、以及跨进程时模式如何变化。本章依次给出两种消费模式与三种内存路径（图 4-1）、回调读者与队列读者的六个维度对照（图 4-2）、借出与发布代码（代码页）、两个队列参数 pending_queue_size 与 read_fifo（图 4-3）、订阅关系四问（图 4-4）、命令行观察通道（代码页）与五条失败模式（图 4-5）。

### 图 4-1 · 两种消费模式与三种内存路径

![两种消费模式与三种内存路径](images/fig_channel_modes.png)

*图源：docs/source/03_Communication/images/fig_channel_modes.png*

回调模式 `CreateReader<T>(name, callback)` 只保留最新一帧：写端连续发布 f1..f5，慢读者拿到的永远是最后一帧，代价是丢中间帧。队列模式 `CreateReader<T>(ChannelName, pending_queue_size, read_fifo)` 按深度排队、先进先出，代价是内存与延迟随积压增长；`read_fifo=true` 严格按写入顺序读，适合录制与离线回放，`false` 优先最新。下半部分是同一段代码的三种内存路径：INTRA 同进程传对象句柄不拷贝；SHM 同机跨进程写一次、读者持引用；RTPS 跨主机线上序列化、需显式开启。

### 图 4-2 · 回调读者与队列读者在缓冲语义、默认参数、适用场景、代价、误用症状与排查线索上的对照

![回调读者与队列读者在缓冲语义、默认参数、适用场景、代价、误用症状与排查线索上的对照](images/diag_al_chan_cmp.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

回调读者 CreateReader<T>(name, callback) 与队列读者 CreateReader<T>(ChannelName, pending_queue_size, read_fifo) 在六个维度上对照。缓冲语义：回调只保留最新一帧，回调慢就丢中间帧；队列先进先出、按深度排队、逐条取。默认参数：回调的 pending_queue_size 默认 1（ReaderOption），超出即丢；队列的 read_fifo 默认 false（优先最新），true 才按写入顺序。适用场景：回调用于控制、感知、状态（只需要最新值）；队列用于录制、离线处理（每条都要，缺一帧结果就变了）。调大深度的代价：两者都只增加内存与延迟，不会降低端到端延迟，深度越大消费到的是越旧的数据。误用症状：拿回调读者做录制，复盘时发现中间帧缺失；控制回路用大队列，消费到旧帧，表现为控制滞后。排查线索：channel hz 低于期望，说明发布端被拖慢或读者太慢；订阅端偶发丢帧是深度不足，录制跳帧是 read_fifo 未设 true。消费模式决定「丢的是哪一帧」：控制回路用默认值即可；录制、离线分析需要逐条处理时，显式提高深度并选择先进先出。

### 借出与发布

```cpp
auto msg = writer->AcquireMessage();   // 借出：同进程是对象，共享内存是块
msg->set_linear(...);                  // 填充：无锁、无拷贝
writer->Write(msg);                    // 提交：更新序号并通知等待者

// 真零拷贝路径
auto loan = writer->Loan();            // 借出 LoanedMessage
loan->set_linear(...);
writer->Publish(std::move(loan));      // 只接受 Loan() 借出的消息
```

**要点**

- `AcquireMessage()` 拿到的 `shared_ptr` 走 `Write()`
- `Loan()` 借出的消息只能走 `Publish()`
- 大负载不线性变慢
- 无订阅者时几乎零成本

若改成「构造消息再发布」，性能特征会退化为拷贝语义。这条路径解释了三个性能特征：大负载不线性变慢、无订阅者时几乎零成本、同进程几乎不产生复制。

### 图 4-3 · pending_queue_size 管回调读者缓存上限，read_fifo 管队列读者读序

![pending_queue_size 管回调读者缓存上限，read_fifo 管队列读者读序](images/diag_al_queue_params.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

pending_queue_size 是 uint32，属于 ReaderOption，默认 1：它是回调读者的缓存上限，只保留最新一帧，超出即丢。写者连续发布 f1..f5、回调只来得及处理一次时，f1..f4 被覆盖丢弃，回调最终只拿到 f5（最新帧）。调大它只增加内存与延迟，不降低端到端延迟；阻塞的回调让队列堆积，读到更旧的数据。read_fifo 是 bool，默认 false：它是队列读者的读序开关，true 按写入顺序逐条读，false 优先最新一帧。同一次写入 f1..f5，true 按 f1 -> f5 逐条读，false 只拿最新。录制与离线分析必须设 true，否则中间帧被跳过、回放缺帧；false 只看最新，无法复盘。一句话：调大深度只增加内存与延迟，不降低端到端延迟；丢帧先查发布端回调耗时，而不是先加队列。

### 图 4-4 · 四个订阅关系查询的返回、作用、典型用途与判断式

![四个订阅关系查询的返回、作用、典型用途与判断式](images/diag_al_sub_query.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

写者问「有人听吗」，读者问「数据源在吗」，四个查询都很轻，可以在主循环里周期性调用。HasReader() 返回 bool，判断是否有订阅者，用于无订阅者时跳过昂贵计算，写法 if (!writer->HasReader()) return;。GetReaders() 返回订阅者列表，用于诊断与按订阅者定制输出，写法 for (auto& r : writer->GetReaders())。HasReceived() 返回 bool，判断读者是否收到过数据，用于启动自检「数据源是否开始发送」，写法 if (!reader->HasReceived()) warn();。GetWriters() 返回写者列表，用于判断数据源是否在线，reader->GetWriters().empty() 即离线。「无订阅者时不做昂贵计算」是量产常用优化：可视化未连接时，感知可跳过渲染相关后处理。

### 命令行观察通道

```bash
autolink channel list                 # 所有通道与类型
autolink channel info /localization/odom   # 读者、写者、队列状态
autolink channel echo /localization/odom   # 打印消息
autolink channel hz /localization/odom     # 发布频率
autolink channel bw /localization/odom     # 带宽
```

**要点**

- 四条命令覆盖四类问题：有没有、谁在听、多快、多大
- 排查顺序：先 `info` 后 `hz`，频率正常再 `echo` 看内容

`hz` 与 `bw` 要一起看：频率正常但带宽异常，说明消息尺寸不对；带宽正常但频率低，说明上游在丢帧。

### 图 4-5 · 五条通道失败模式的现象、原因与处理

![五条通道失败模式的现象、原因与处理](images/diag_al_ch_fail.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

五条失败模式按「先看现象定位原因，再按处理列动手」排列，每条都能用 CLI 复现或验证。① channel list 有通道但无数据：写者存在但未发布，查写者分支与 HasReader()。② hz 明显低于期望：发布端被计算拖慢，看回调耗时，必要时移到独立线程。③ 订阅端偶发丢帧：队列深度不足，提高 pending_queue_size；回调读者另查回调耗时。④ 跨进程收不到：共享内存配置不一致，统一运行时配置、检查共享内存容量。⑤ 改名后订阅断链：通道名变更，保留旧名一段时间或同步更新订阅方。hz 与 bw 要一起看：频率正常但带宽异常说明消息尺寸不对；带宽正常但频率低说明上游丢帧。通道问题最终都落在两个选择上：消费模式选回调还是队列，传输模式交给部署。

---

## 第 5 章 服务与动作

*需要「回答」用服务，需要「过程」用动作*

服务适合「有明确答案、耗时可控」的操作；动作面向「有过程的任务」——可以持续反馈、可以被取消、结果与目标分离。本章先比较服务与通道（图 5-1），再给出服务端与客户端、延迟应答两段代码，服务往返时序（图 5-2）与超时失败（图 5-3），命令行调用服务（代码页），动作客户端与服务端代码（代码页），动作目标状态机（图 5-4）与四件套语义、仓库基准（图 5-5）。

### 图 5-1 · 服务与通道在方向、调用方、阻塞与适用场景上的对照

![服务与通道在方向、调用方、阻塞与适用场景上的对照](images/diag_al_srv_vs_ch.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

服务是同步问答，通道是单向广播；选错原语，代价会落在调用线程或轮询上。四个维度对照：方向——服务一问一答，请求进去响应回来；通道单向广播，发布一次任意多个读者接收。调用方——服务是明确的服务名，由客户端指定；通道是任意订阅者，写者不知道谁在听。阻塞——服务阻塞且带超时，调用线程等待结果；通道不阻塞，写者立即返回，读者按回调或队列消费。适合——服务用于查询、命令、配置切换；通道用于数据流、状态、高频传感器。两条红线：别用服务搬大数据（占用调用线程，处理慢直接变成客户端等待）；别用通道模拟问答（退化成轮询，还要自己配请求 / 响应两条通道）。服务名用名词短语（/map/query、/mode/switch），不复用；请求与响应成对演进：加字段不改名，删字段保留编号。

### 服务端与客户端

```cpp
// 服务端：处理函数必须短小，运行在分发线程上
auto service = node->CreateService<QueryRequest, QueryResponse>(
    "/map/query",
    [](const std::shared_ptr<QueryRequest>& req,
       std::shared_ptr<QueryResponse>& res) {
      res->set_ok(true);
      res->set_cells(lookup(req->cell_id()));
    });

// 客户端：同步调用，超时由运行时配置决定
auto client = node->CreateClient<QueryRequest, QueryResponse>("/map/query");
auto resp = client->SendRequest(req);
```

**要点**

- 处理函数耗时直接体现为客户端等待时间
- 超时只结束客户端等待，服务端计算不会被打断
- 需要长耗时改用延迟应答
- 超时时间不写在调用点

处理函数签名固定为两参数：第一个是请求，第二个是待填充的响应。需要等待外部事件时使用 `CreateDeferredService` 与 `SendDeferredResponse`。

### 延迟应答

```cpp
std::shared_ptr<Service<QueryRequest, QueryResponse>> service;
service = node->CreateDeferredService<QueryRequest, QueryResponse>(
    "/get_plan",
    [&](const std::shared_ptr<QueryRequest>& req,
        const transport::MessageInfo& header) {
      queue_.push([service, req, header] {
        auto out = std::make_shared<QueryResponse>();
        out->set_accepted(true);
        service->SendDeferredResponse(header, out);   // 任意线程都可调用
      });
    });
```

**要点**

- `SendDeferredResponse` 线程安全
- 返回 false 只说明服务已销毁或发送失败
- 超时之后的那次应答，客户端已经放弃
- 注意请求生命周期管理

延迟应答把响应推迟到稍后填充，代价是生命周期管理：请求可能已经超时。超时之后的那次应答，客户端已经放弃。

### 图 5-2 · 一次服务往返与超时分支

![一次服务往返与超时分支](images/fig_service_seq.png)

*图源：docs/source/03_Communication/images/fig_service_seq.png*

客户端 `SendRequest(req, timeout_ms)` 发出请求后阻塞，直到收到响应或超时。服务端两种应答方式：`CreateService` 在回调里直接写 Response，返回即发出；`CreateDeferredService` 拿响应句柄、交给异步任务稍后再回。超时只结束客户端等待，不取消服务端已开始的计算，之后返回的响应对客户端已无意义。选哪种只看一件事：处理时间是否会超过调用方给的超时。

### 图 5-3 · 四种服务失败情况与一次超时的时序

![四种服务失败情况与一次超时的时序](images/diag_al_srv_timeout.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

超时只结束客户端等待，不打断服务端计算；服务端继续算完，响应被丢弃。四种情况：服务未就绪——客户端立即失败或超时，服务端无请求送达；处理超过超时——客户端返回超时、放弃等待，服务端继续执行、响应被丢弃；服务端退出——调用失败，服务端无；响应字段缺失——客户端成功但内容为空，服务端按默认值序列化。下方时序图：Client 发 SendRequest，timeout_ms 到后返回超时（已放弃）；Server 的 handler 继续执行（不被打断），响应生成后被丢弃。proto3 默认值不区分「未设置」与「设为零」：需要区分时用显式状态字段（如 ok），不要依赖数值判断。

### 命令行调用服务

```bash
autolink service list                       # 列出服务与类型
autolink service info /map/query -a         # 提供者与请求/响应类型
autolink service call /map/query '{"cell_id": 3}' --type QueryRequest
```

**要点**

- 命令行调用需显式给出类型或描述集
- 返回值直接打印为文本格式，便于脚本断言
- 命名用名词短语：`/map/query`、`/mode/switch`
- 请求与响应成对演进：加字段不改名，删字段保留编号

服务名不复用：语义变化时换新名字。请求与响应都是 protobuf 消息，字段只增不删；删除字段时必须保留编号，否则旧客户端解析新消息会错位。

### 动作客户端与服务端

```cpp
// 客户端
auto client = node->CreateClient<NavigateAction>("/navigate");
auto goal = client->SendGoal(goal_msg);
goal->OnFeedback([](const Feedback& fb) { /* 更新进度 */ });
goal->OnResult([](const Result& r) { /* 判定终结状态 */ });
if (goal->IsSucceeded()) { /* 完成 */ }
if (goal->IsCanceled())  { /* 已取消 */ }
if (goal->IsAborted())   { /* 失败 */ }

// 服务端
server_ = std::make_shared<SimpleActionServer<NavigateAction>>(
    node, "/navigate", [this](GoalHandlePtr handle) { Execute(handle); });
void Execute(GoalHandlePtr handle) {
  while (!autolink::IsShutdown() && !server_->IsCancelRequested()) {
    // 推进一个控制周期，发布反馈
  }
}
```

**要点**

- `execute_callback` 每个目标执行一次
- `IsCancelRequested()` 轮询取消
- `server_timeout` 默认 500 ms
- 取消是协作式的：服务端决定何时生效

判断终结状态用句柄提供的方法，而不是自己比对数值。取消不需要额外注册回调：服务端发现句柄进入 `CANCELING` 后会调用 `handle->Canceled(result)`，执行回调要做的只是尽快返回。

### 图 5-4 · 动作目标状态机：从 ACCEPTED 走到终态，CANCELING 是唯一中间态

![动作目标状态机：从 ACCEPTED 走到终态，CANCELING 是唯一中间态](images/fig_action_states.png)

*图源：docs/source/03_Communication/images/fig_action_states.png*

状态取值与 ROS 2 `action_msgs/GoalStatus` 一致：ACCEPTED(1) 被接受后进入 EXECUTING(2)，再分三路：succeed() → SUCCEEDED(4)、abort() → ABORTED(6)、取消请求 → CANCELING(3) → canceled() → CANCELED(5)。未接受的目标直接 REJECT，不进入状态机；已收尾的目标再收到 cancel 仍以原结果结束；新目标到达时可用 `ACCEPT_AND_DEFER` 抢占。

### 图 5-5 · 动作四件套语义、反馈与取消三条语义与仓库基准

![动作四件套语义、反馈与取消三条语义与仓库基准](images/diag_al_action_flow.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

四件套：goal（client -> server）发送目标，服务端返回 GoalResponse：REJECT(1) / ACCEPT_AND_EXECUTE(2) / ACCEPT_AND_DEFER(3)，未接受的目标直接拒绝、不进入状态机；feedback（server -> client）过程中可多次发布，只保留最新一帧、慢消费者丢中间帧，反馈不是日志、不能用于计数，统计放结果里的累计字段；cancel（client -> server）请求取消，服务端返回 CancelResponse：REJECT(1) / ACCEPT(2)，取消是协作式的，服务端决定何时生效并返回确认；result（server -> client）终止时返回一次，终态三选一：SUCCEEDED(4) / CANCELED(5) / ABORTED(6)，调用方在拿到终态前不应假设成功。反馈与取消三条语义：反馈是最新状态，只保留最后一帧；取消是协作式的，确认延迟约 18 / 28 微秒；取消后结果是 CANCELED 而非 ABORTED，避免上层误判故障、触发重试。仓库基准量级：20 ms 作业目标到结果约 28 / 41 微秒，四客户端吞吐约 46k / 40k 目标每秒，反馈延迟约 2 / 375 微秒（同进程 / 跨进程）。反馈频率应低于控制频率，高频反馈改独立通道。

---

## 第 6 章 参数、定时器与调度

*运行期可调、按周期执行、按优先级调度*

本章覆盖三个运行时设施：参数解决「运行期调什么」，定时器解决「按周期做什么」，调度器解决「谁先做」。依次给出参数三层覆盖与远程读写路径（图 6-1）、参数命令行与三条边界（图 6-2）、参数 C++ 用法（代码页）、定时器用法（代码页）、两级时间轮（图 6-3）、定时器四条纪律（图 6-4）、两套调度策略（图 6-5）与调度器协作规则（图 6-6）。

### 图 6-1 · 参数三层来源与远程读写路径

![参数三层来源与远程读写路径](images/fig_parameter_layers.png)

*图源：docs/source/03_Communication/images/fig_parameter_layers.png*

参数三层来源，优先级从低到高：代码默认值（注册时给初值）→ 配置文件 `conf/*.pb.txt`（随镜像发布、可版本化）→ 运行期写入（远程调用或命令行，进程退出即失效）。参数在节点内存、可远程读写、运行期立即生效、不落盘；配置在进程启动时加载、重启才生效、适合结构性设置。远程读写走服务：`ParameterClient` → `ParameterServer` → 节点内存，客户端不需要知道节点在哪个进程里。惯用路径：运行期调参看效果，满意后把同一个值写进配置文件再重启确认。

### 图 6-2 · param list / get / set 三条命令、远程读写路径与三条边界

![param list / get / set 三条命令、远程读写路径与三条边界](images/diag_al_param_cmd.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

运行期可改、进程退出即失效、不落盘；要持久化就改配置文件。命令行三条：autolink param list planner 列出 planner 节点的全部参数；autolink param get planner control.max_vel 读一个参数的值；autolink param set planner control.max_vel 0.8 运行期改一个参数、立即生效。读写走目标节点的 get_parameter / set_parameter / list_parameters 服务，远程读写路径是 ParameterClient -> ParameterServer -> 节点内存，客户端不需要知道节点在哪个进程里。三条边界：覆盖是单向的，代码默认值 < 配置文件 conf/*.pb.txt < 运行期写入，运行期写入不回写配置文件、进程退出即失，要持久化就改配置文件并重启确认；写入不做范围校验，改完的值是否在合法区间由使用方代码自己兜底，框架只负责存与取；参数按名字检索，点分层、前缀表示归属域，节点本身不持有参数表，没有 Node::SetParameter。惯用路径：运行期调参看效果 -> 满意后把同一个值写进配置文件 -> 重启确认。

### 参数读写与命令行

```cpp
// C++：参数是一个带名字的值，构造时确定类型
autolink::Parameter p("control.max_vel", 1.0);
// 客户端要绑定到提供服务的目标节点名
autolink::ParameterClient client(node, "controller");
client.SetParameter(p);
autolink::Parameter got;
client.GetParameter("control.max_vel", &got);
double v = got.AsDouble();
```

**要点**

- 读写走目标节点的 `get_parameter` / `set_parameter` / `list_parameters` 服务
- 命令行：`autolink param list planner`
- `autolink param get planner control.max_vel`
- `autolink param set planner control.max_vel 0.8`

参数有三层来源，后者覆盖前者：代码默认 → 配置文件 → 运行期写入。覆盖关系是单向的：运行期写入不会回写配置文件，改完重启会丢；需要持久化时改配置文件。写入不做范围校验，范围检查由使用方完成。

### 定时器用法

```cpp
autolink::Timer timer(20, []() { /* 每 20 毫秒执行 */ }, false);
timer.Start();
```

**要点**

- 周期单位毫秒，`20` 对应 50 Hz
- 第三个参数标记是否单次触发
- 可注册周期：1 ~ 65535 ms
- `period = 0` 或 ≥ 65536 时返回 false 并打错误日志

定时器不是每个实例一个线程。所有 `Timer` 共用单例 `TimingWheel`：一个 512 槽的 work wheel（每槽 2 ms，一圈 1024 ms）加一个 64 槽的 assistant wheel，由一个 Tick 线程推动。

### 图 6-3 · 两级时间轮与偏差补偿

![两级时间轮与偏差补偿](images/fig_timer_wheel.png)

*图源：docs/source/03_Communication/images/fig_timer_wheel.png*

两级时间轮：work wheel 512 槽、每槽 2 ms，覆盖 1024 ms；assistant 64 槽、每槽 1024 ms，一圈约 65.5 s；可注册周期 1 ~ 65535 ms，`period=0` 或 >= 65536 时 InitTimerTask 直接返回 false。所有定时器共用一个 Tick 线程（每 2 ms 一次，跨圈时 assistant 槽逐级下沉），因此回调阻塞会推迟同一时刻到期的所有定时器。偏差补偿公式：下一拍按「周期 - 本次执行时间 - 累计误差」重排；执行时间 >= 周期时不再补偿，直接把下一拍压到 2 ms——过载时表现为丢拍而不是漂移。

### 图 6-4 · 周期到频率换算、定时器与通道回调的分工、四条回调纪律

![周期到频率换算、定时器与通道回调的分工、四条回调纪律](images/diag_al_timer_rules.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

所有定时器共用一个 Tick 线程：一个回调阻塞，会推迟同一时刻到期的所有定时器。周期到频率换算：10 ms 对应 100 Hz、20 ms 对应 50 Hz、50 ms 对应 20 Hz；控制回路默认 20 Hz，对应控制器参数 model_dt = 0.05 s，两者不一致时控制输出会与预测模型脱节。定时器是时间驱动，用于固定频率控制、健康检查、状态上报；通道回调是数据驱动，用于对数据到达做出反应、感知与状态更新。四条回调纪律：01 不阻塞等待通道，会推迟下一拍，因为所有定时器共用一个 Tick 线程；02 不做大块内存分配，分配延迟进入抖动，复用缓冲区比优化算法更有效；03 不做磁盘与网络 I/O，毫秒级抖动不可接受；04 超时要有降级路径，单拍失败不应停止定时器，记录并等下一拍。过载行为：执行时间 >= 周期时不再补偿，下一拍直接压到 2 ms，表现为连续丢拍而不是周期慢慢漂移。

### 图 6-5 · 两套调度策略与各自的配置字段

![两套调度策略与各自的配置字段](images/fig_scheduler_policies.png)

*图源：docs/source/03_Communication/images/fig_scheduler_policies.png*

`conf/<ProcessGroup>.conf` 的 `scheduler_conf.policy` 二选一：`classic` 按「组」切 CPU（groups[].name / processor_num / affinity / cpuset / processor_policy / tasks[].prio）；`choreography` 把任务直接钉到处理器（processor_num / pool_processor_num / pool_cpuset / tasks[].name / processor / prio）。文件缺失走 ADEBUG 直接回落 classic；policy 取值非法打 WARN 后回落；改完要重启进程（调度器是单例）。共同前提是协程不阻塞：出现同步 I/O、等锁或死循环时 prio 与 cpuset 都救不回来，这类工作要么拆成异步，要么移到独立线程。

### 图 6-6 · process_level_cpuset 与 threads[] 两层配置、线程策略、优先级排序与四条协作规则

![process_level_cpuset 与 threads[] 两层配置、线程策略、优先级排序与四条协作规则](images/diag_al_sched_rules.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

调度是协作式的：任务必须主动返回，框架才能切换到下一个。两层 CPU 配置：process_level_cpuset 是整进程默认核集、兜底；threads[] 单独定核与策略、优先，覆盖 process_level_cpuset。线程策略三选一：SCHED_OTHER、SCHED_RR、SCHED_FIFO。优先级按「错过一拍的代价」排序：控制输出高、局部规划中、日志落盘低。任务命名一般为 角色名_通道名，如 control_/autolink/planning。协作规则四条，违反后都会表现为高优先级停顿：不无限循环，任务必须主动返回，否则低优先级任务占住 CPU、高优先级任务排不上；单次执行时间可控，一次回调的耗时要可预期、不要有长尾，否则偶尔的超长任务造成周期性抖动；不跨任务持锁，任务之间不共享需要等待的锁，否则低优先级持锁、高优先级等待造成周期停顿；长任务拆分或移到线程，拆成多拍或交给独立线程 / 线程池，否则一个长任务拖住整个调度组。诊断命令：autolink monitor、autolink doctor。

---

## 第 7 章 启动与工具链

*launch 编排、12 组 CLI 子命令、跨机 RTPS*

启动编排只有三条规则：顺序等于书写顺序、模块必须容忍上游未就绪、配置用文件不用内联。守住这三条，「起不来」与「起来了但没数据」就能分开排查。本章依次给出 launch 模块写法（图 7-1）、launch 分层（图 7-2）、启动与停止命令（代码页）、子进程退出四选一（图 7-3）、组件生命周期（图 7-4）、插件四阶段（图 7-5）、两路日志（图 7-6）、12 组子命令（图 7-7）、四步排查（图 7-8）与 Fast DDS 开关（图 7-9）。

### 图 7-1 · 模块的两种写法与可写字段

![模块的两种写法与可写字段](images/fig_launch_anatomy.png)

*图源：docs/source/03_Communication/images/fig_launch_anatomy.png*

XML 根节点是 `autolink`，子节点 `module` 按出现顺序逐个拉起，没有 after，也没有就绪等待。module 可写的键：name、type、process_name、dag_conf、plugin、sched_name、exception_handler、respawn_limit、nice / cpuprofile。`type=binary` 把 process_name 按空白切成 argv、每个模块是独立进程；`type=library`（缺省）由 mainboard 加载 .so，dag_conf 必填（可重复，每项一个 -d）、plugin 追加 --plugin（可多个）、sched_name 指定调度配置文件。两个易踩的缺省值：漏写 type 按 library 处理而 dag_conf 为空，启动器直接报 library dag conf is null 并跳过该模块；漏写 process_name 用 mainboard_default_<pid>，日志里认不出是哪一个。

### 图 7-2 · 三层 launch 文件、包含关系与三条规则

![三层 launch 文件、包含关系与三条规则](images/diag_al_launch.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

启动顺序 = module 出现顺序；没有 after、没有就绪等待，模块必须容忍上游未就绪。三层 launch：系统级 system/launch/autonomy.launch 起监控、定位、感知、控制、规划、任务、桥接；单域 planning/launch/planning.launch 只起规划进程；场景 examples/*.launch 用于导航、跟随、遥操、建图。系统级已包含单域进程，再单独起单域会重复。三条规则：① 查找顺序——先按文件名找，找不到依次查 AUTOLINK_LAUNCH_PATH（冒号分隔），短名 autonomy.launch 与带路径的写法都能用；② <environment> 节点——每个子节点是一个环境变量，在拉起任何模块之前写入本进程环境；③ 同一份 XML 可混用两种写法——binary 适合独立域进程，process_name 按空白切成 argv；library（缺省）由 mainboard 加载 .so，dag_conf 必填，底盘驱动就用 DAG 把传感器与底盘组件装进同一个 mainboard。启动文件只指定文件路径（--conf=<文件>），不内联参数值；文件相对运行时工作目录解析，启动前要在仓库根或给绝对路径。

### 启动与停止

```bash
autolink launch start autonomy/system/launch/autonomy.launch
autolink launch start autonomy/system/launch/task.launch
autolink launch stop  autonomy/system/launch/task.launch
autolink launch list
autolink node list
```

**要点**

- `start` 前台起、`list` 看当前在跑哪几个、`stop` 按序退出
- 调试时前台看输出，交付时交给 systemd 或容器 entrypoint
- 子进程先收 SIGTERM，3 秒内没退出再 SIGKILL
- 提示 already running 且退出码 75：同一启动文件已有一份在跑

启动顺序就是 XML 里 `module` 的出现顺序。启动器逐个 `fork/exec`，不等前一个就绪，也没有 `after` 依赖声明。因此模块启动时不能假设上游已经在跑。

### 图 7-3 · 子进程退出后的四种分支

![子进程退出后的四种分支](images/fig_launch_guard.png)

*图源：docs/source/03_Communication/images/fig_launch_guard.png*

判断顺序固定：先看退出码，再看 handler 与已重启次数，最后一支只记账不重启。退出码 75（EX_TEMPFAIL，另一实例已持锁）跳过重启、只记一次；`handler=respawn` 且已重启次数 < limit（缺省 3）时重新 StartProcess 并计数 +1；`handler=exit` 在任意子进程退出时触发，置 shutdown、停掉整组进程；其它情况只记账，全组都死后退出。一个启动文件只允许一份：锁文件 `/tmp/autolink.launch.<name>.lock`，flock 独占非阻塞，拿不到就打印持锁 PID 并以 75 退出。stop 是两段式：先 SIGTERM 让进程自己收尾，3 秒未退出再 SIGKILL。

### 图 7-4 · 组件的四个阶段与配置字段

![组件的四个阶段与配置字段](images/fig_component_life.png)

*图源：docs/source/03_Communication/images/fig_component_life.png*

框架只调用三件事：`Initialize` 传配置、`Process` 送消息、`Shutdown` 收尾；业务只实现 `Proc()`，订阅由框架按序号接好。ComponentConfig 只有四个字段：name、config_file_path、flag_file_path、readers（repeated，channel + qos + pending_queue_size）。模板参数就是读者个数：`Component<M0>` 一个读者、`Component<>` 零个、最多四个，每个消息类型对应一条通道，顺序由 readers 决定。只想按周期跑用 `TimerComponent`（多一个 interval 毫秒字段，没有读者，时间到就调一次 Proc，控制回路与状态上报都用它，而不是自己起线程）。注意区分 `Initialize`（框架调用）与 `Init()/Shutdown()`（业务实现，前者做额外初始化，后者按逆序释放自己申请的资源），三者返回值都是 bool，false 即让框架停掉该组件。

### 图 7-5 · 插件四阶段与两条硬约束

![插件四阶段与两条硬约束](images/fig_plugin_life.png)

*图源：docs/source/03_Communication/images/fig_plugin_life.png*

插件生命周期四阶段：01 注册（实现类声明插件宏、导出符号，启动时写入注册表）→ 02 选择（配置里写实现名，按名字查表，找不到即失败）→ 03 初始化（传入配置与依赖，读参数、分配资源）→ 04 运行（每次调用执行一次，不修改全局状态），运行之后还有一步进程退出或卸载时统一销毁。主程序只认接口名，实现由配置选；换实现不改编译，换接口才重新编译。四条 ABI 约束违反后的现象都在运行期：同一编译器版本、同一 C++ 标准库、同一第三方库版本、同一构建类型（Debug 与 Release 混用断言与内联行为不同）。接口约定四条：不持有框架对象、无全局可变状态、输入只读、输出显式返回。

### 图 7-6 · 两路日志的分工与打印纪律

![两路日志的分工与打印纪律](images/fig_log_paths.png)

*图源：docs/source/03_Communication/images/fig_log_paths.png*

两路日志分工：同步路径 `glog` 负责启动、致命错误与断言，立即写 stderr 与文件；异步路径 `AsyncLogger` 负责高频运行期信息，入队 → 后台线程 → 落盘，保证高频率信息不拖慢控制回路。级别与生产策略：INFO 状态与关键事件（保留，控制频率）、WARNING 可恢复异常（保留）、ERROR 功能失败（保留并上报）、FATAL 不可继续（触发退出）。四条打印纪律：不在控制周期内逐帧打印（每帧一行会把 20 Hz 回路拖成个位数）；不在回调里同步写文件（阻塞分发线程，尾部延迟先坏）；打印状态变化而非状态本身；错误日志带上下文（通道名、目标点、耗时缺一难复现）。默认目录 `$HOME/.autonomy/log`，可用 `GLOG_log_dir` 覆盖。

### 图 7-7 · 12 组 CLI 子命令按观测、触发、改变三类分组

![12 组 CLI 子命令按观测、触发、改变三类分组](images/diag_al_cli12.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

观测可重复、触发有副作用、改变会留状态——先观测，再触发，最后才改变。观测类（可重复、不改状态）：channel 的 list / type / info / echo / hz / bw / pub；node、service、action 的 list / info 查看拓扑与可调用对象；doctor 与 performance 做运行时自检与 CPU、内存、GPU、磁盘、网络采样。触发类（有副作用、立即生效）：param 的 list / get / set 读写运行期参数；service call 调用服务（请求 -> 响应）；action send_goal 下发动作目标。改变类（留状态、影响进程与数据）：launch 的 start / list / stop 起停模块；recorder 的 record / info / split / play 录制回放；bridge 提供 WebSocket 桥，把 automsgs 类型转成 Foxglove schema；monitor 交互监视；completion 生成 bash / zsh 补全脚本。autolink performance 只读 /proc 与 /sys，不创建节点：机器人没启动也能采；常用 -i 周期 / -n 次数 / -p 进程过滤 / --json / -o / --png。

### 图 7-8 · 四步排查、类型契约与两条常用命令

![四步排查、类型契约与两条常用命令](images/diag_al_debug_order.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

四步排查，每一步只回答一个问题：① 有没有这条通道？autolink channel list，看通道在不在、类型是什么；② 谁在听？autolink channel info <名>，看 Publishers / Subscribers 与两端 msgtype；③ 在写吗？autolink channel hz <名>，看频率是否与期望一致；④ 内容对？autolink channel echo <名> --once，看字段值是否符合预期。跳步会把「没有订阅者」误判成「没有数据」。一条类型契约：通道绑定只认名字，不校验类型——名字绑定成功不等于类型一致，绑定用的是 channel_id，message_type 只是声明值；类型写错时绑定成功，但反序列化失败或字段错位；唯一硬校验在录制器，类型不符返回 false。所以跨模块先约定类型（automsgs），再用 channel info 看两端 msgtype。两条常用命令与一个习惯：性能采样 autolink performance -i 2 -n 12 -p autonomy --json -o /tmp/perf.jsonl；补全脚本 eval "$(autolink completion bash)"；习惯是 hz 与 bw 一起看（频率对、带宽异常说明消息尺寸不对）。

### 图 7-9 · 一条判断决定要不要编 Fast DDS

![一条判断决定要不要编 Fast DDS](images/fig_fastdds_gate.png)

*图源：docs/source/03_Communication/images/fig_fastdds_gate.png*

一条判断：通道两端是否在同一台机器上（看部署拓扑，不看代码）。是：不编 Fast DDS，同进程走 INTRA 传对象句柄、同机跨进程走 SHM 写一次读者持引用，两者都靠拓扑发现，没有 DDS 的周期宣告，`AUTOLINK_TOPOLOGY_BACKEND` 保持 local。否：编 + 配两件事——`cmake -DAUTOLINK_ENABLE_FASTDDS=ON`，`export AUTOLINK_TOPOLOGY_BACKEND=rtps`；Fast DDS 3.x（pin v3.6.2），不支持 2.x，链接 fastdds + fastcdr，FetchContent 需 OpenSSL。七个环境变量：AUTOLINK_TOPOLOGY_BACKEND（local / rtps）、AUTOLINK_IP、AUTOLINK_DOMAIN_ID（缺省 80）、AUTOLINK_DISCOVERY_SERVER（空为 SIMPLE，ip:port 走 CLIENT 发现）、AUTOLINK_RTPS_MAX_PAYLOAD_BYTES（缺省 4 MiB，0 不检查）、AUTOLINK_RTPS_SECURITY 与 AUTOLINK_RTPS_SECURITY_DIR。上车前三步：编（`ctest -R rtps_transceiver`）、连（两端 domain 与 IP 对齐，先跑 ping）、量（1 MiB 单向与 p99，别只看均值）。

---

## 第 8 章 实战与排查

*从最小闭环到问题定位*

这一章把前面所有知识串成一个可执行的流程：先跑通最小闭环（图 8-1），再看 2026-12-21 在容器 SpaceHero 内的两页真实终端记录（代码页），然后按现象查 FAQ（图 8-2），最后给出团队评审用的六条最佳实践（图 8-3）与六个决策的边界（图 8-4）。

### 图 8-1 · 五步闭环、四问验收命令与通过判据

![五步闭环、四问验收命令与通过判据](images/diag_al_quick.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

从 Init 到 Clear 的固定顺序，每个进程入口都长这样：01 初始化 demo，初始化日志、调度器、拓扑；02 建节点 demo_node，进程内唯一命名；03 建原语，按需 CreateWriter / CreateReader / CreateService / CreateClient 并注册回调；04 进入分发 node->Observe()，阻塞运行、回调开始触发；05 验证与清理，跑 autolink channel hz /cmd_vel 后用 autolink::Clear() 在退出前释放通道与线程。四问验收：autolink node list 出现 demo_node；autolink channel list 出现 /cmd_vel；autolink channel hz /cmd_vel 打印频率；autolink channel echo /cmd_vel --once 有输出。通过判据：node list 出现 demo_node、channel list 出现 /cmd_vel、hz 打印频率。

### 真实终端记录（一）：编描述符集并发布自定义类型

```bash
# 容器 SpaceHero 内实测（2026-12-21）
B=/workspace/autonomy/build/autonomy
export PATH=$B/bin:$PATH
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
export AUTOLINK_DOMAIN_ID=77

# 1) 自定义类型先编描述符集，CLI 才能动态注册
INC=$B/automsgs/proto/proto_include
protoc -I $INC --include_imports \
  --descriptor_set_out=/tmp/pose.desc \
  automsgs/msgs/geometry_msgs/pose_stamped.proto

# 2) 20 Hz 发 100 帧，5 秒后自动退出
JSON='{"header":{"frame_id":"map"},
  "pose":{"position":{"x":1.5,"y":2.5,"z":0},
  "orientation":{"w":1}}}'
autolink channel pub /tutorial/demo "$JSON" \
  --type automsgs.msgs.geometry_msgs.PoseStamped \
  --descriptor-set /tmp/pose.desc --rate 20 --times 100
```

**要点**

- 为什么先 `protoc`：CLI 是独立进程，没有编译期类型；`--descriptor-set` 把 .proto 编成描述符交给它动态注册
- 不传描述符集实测报：`failed to register type: ... (try --descriptor-set from protoc)`
- `--rate 20 --times 100`：20 Hz × 100 帧，5 秒后自动退出，适合脚本化验证
- 域号 `AUTOLINK_DOMAIN_ID` 两端一致；这里用 77 避开默认域 80
- 宿主直接跑会缺 `libprotobuf.so.3.19.4.0`，在容器 `SpaceHero` 内执行

这一页是 2026-12-21 在容器 SpaceHero 里真实敲过的命令。先设三个环境变量：PATH 指向构建产物 build/autonomy/bin，LD_LIBRARY_PATH 指向 /usr/local/lib（protobuf 等共享库在这里，宿主直接跑会报 libprotobuf.so.3.19.4.0 找不到），AUTOLINK_DOMAIN_ID=77 让发布端与观察端落在同一个域、同时避开默认域 80 上其他人的通道。第一步用 protoc 把 pose_stamped.proto 连同它 import 的 Header 与 Pose 一起编成二进制描述符集 /tmp/pose.desc；第二步用 autolink channel pub 以 20 Hz 发 100 帧，JSON 里 header.frame_id 为 map，position 为 (1.5, 2.5, 0)，orientation.w 为 1。--times 100 让进程 5 秒后自动退出，所以它既能手动跑，也能直接放进脚本做冒烟验证。

### 真实终端记录（二）：list / info / echo / hz 四步验证

```bash
# 3) 通道出现了吗：-v 带出类型
autolink channel list -v
# The number of channels is: 2
# /autolink/rosout [autolink.proto.Log]
# /tutorial/demo [automsgs.msgs.geometry_msgs.PoseStamped]
# 4) 谁在发：写者身份与声明的类型
autolink channel info /tutorial/demo
#   Publishers (1)
#     nodename autolink_cli_pub
#     msgtype  automsgs.msgs.geometry_msgs.PoseStamped
#   Subscribers (0)
# 5) 内容对不对：解出字段（零值字段不打印）
autolink channel echo /tutorial/demo --times 3
# header { frame_id: "map" }
# pose { position { x: 1.5 y: 2.5 } orientation { w: 1 } }
# 6) 频率对不对：窗口 2 秒的实测值
autolink channel hz /tutorial/demo -w 2
# average rate: 19.928
#   min: 0.050s max: 0.050s std dev: 0.00000s window: 2
```

**要点**

- 判据顺序：`list -v` 看通道在不在 → `info` 看两端类型 → `echo` 看内容 → `hz` 看频率
- `echo` 省略零值字段：`z=0` 与空字段不打印，不是丢字段
- `hz` 实测 19.928 Hz（目标 20 Hz），`min/max 0.050s` 说明节拍稳定
- `node list` 只有 `rosout_bridge`：CLI 直接 pub 不建业务节点，写者 `nodename` 是 `autolink_cli_pub`

发布进程还在跑的 5 秒窗口内，用四条命令逐层确认。channel list -v 实测返回 2 条通道：系统自带的 /autolink/rosout 和刚发的 /tutorial/demo，后者方括号里是完整类型名 automsgs.msgs.geometry_msgs.PoseStamped。channel info 显示 Publishers (1)，写者 nodename 为 autolink_cli_pub、msgtype 与声明一致，Subscribers (0) 说明此刻没有订阅者。channel echo --times 3 把消息按 protobuf 文本格式打出来：header { frame_id: "map" }、position { x: 1.5 y: 2.5 }、orientation { w: 1 }；z=0 这类零值字段被省略，是 protobuf 文本格式的默认行为，不是字段丢失。channel hz -w 2 用 2 秒窗口统计，实测 average rate 19.928 Hz，min 与 max 都是 0.050 s，std dev 0.00000 s，与 --rate 20 吻合。另有一个容易误判的点：此时 autolink node list 只显示 1 个节点 /autolink_40772/rosout_bridge，因为 CLI 直接 pub 不会创建业务节点，写者身份只体现在 channel info 的 nodename 上。

### 图 8-2 · 六个常见现象、先跑的命令与原因处理

![六个常见现象、先跑的命令与原因处理](images/diag_al_faq.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

按现象对号入座：先跑命令确认位置，再按原因处理。① 列表里没有这个通道：先跑 autolink channel list，原因是写端没建 Writer 或进程没起。② 有通道、Subscribers (0)：先跑 autolink channel info <名>，原因是订阅端名字拼错。③ 两端都在、hz 迟迟不打印：先跑 autolink channel hz <名>，原因是写端逻辑分支没走到。④ 两端都在、hz 正常：通了，问题在下游。⑤ 同进程正常、跨进程异常：对齐 AUTOLINK_DOMAIN_ID 与 --ipc。⑥ 大包失败、小包正常：/dev/shm 容量不足，提高 shm 上限。容器里默认就会踩到第二项：docker/run_autonomy.py 不传 --ipc 时，容器拿到的是私有 IPC 与 64 MB /dev/shm。一条规律：两端都在 + hz 正常 -> 通了，问题在下游；两端都在 + hz 不打印 -> 写端逻辑分支没走到；同进程正常、跨进程异常 -> 先对齐域号与 --ipc。诊断顺序永远是：先证明通道存在，再证明两端都在，再证明在写，最后才看内容。

### 图 8-3 · 六条最佳实践与各自对应的真实故障

![六条最佳实践与各自对应的真实故障](images/diag_al_best.png)

*自制图：依据 docs/source/03_Communication 与 autolink 源码整理*

每条对应一类真实故障，写进代码评审清单能拦住绝大多数通信层问题。01 一域一进程：每个域一个进程、进程内一个主节点，重启控制不影响定位；对应故障是故障互相牵连。02 回调要短：回调只做校验、拷贝必要字段、投递到处理路径，重活交给线程池；对应控制周期抖动。03 名字即契约：通道名与节点名一旦被引用就不要改，改名等于破坏性变更；对应订阅断链。04 参数与配置分离：运行期要调的放参数，改完重启才生效的放配置文件；对应同一个值有两份。05 部署决定传输：能同进程就同进程，需要隔离就跨进程，两条都不满足才用网络；对应选型纠结。06 先观测再动手：排查按 list -> info -> hz -> echo 顺序，不跳步、不猜；对应误判第一现场。

### 图 8-4 · 六个决策与它们各自影响的指标

![六个决策与它们各自影响的指标](images/fig_comm_decisions.png)

*图源：docs/source/03_Communication/images/fig_comm_decisions.png*

六个决策及主要影响：发现（加入拓扑按需查询 vs 周期宣告与匹配）影响小包延迟与启动时间；默认传输（同机共享内存 vs UDP 或共享内存可选）影响大包单向延迟；序列化（protobuf 仅跨主机 vs CDR 全路径）影响大包成本；回调模型（固定执行器分发 vs 可配置执行器与回调组）影响抖动；消息所有权（借出、发布、引用 vs 序列化拷贝为主）决定能否走零拷贝；兼容性（自有接口 vs 标准 IDL 与 QoS）决定生态与互操作。同机基准（三次取中位）：16 B 往返 3.1 微秒（Fast DDS 10.7 / Cyclone 8.7）；1 MiB 单向零拷贝 10.5 微秒（序列化路径约 1.5 ms）；1 KiB 吞吐 41 万/s（2.5 万 / 23.6 万）。三条要写清楚的边界：没有自动发现；没有 ROS 生态现成的消息与工具；同进程内存占用不占优（共享内存映射有固定开销）。

---

## 总结与下一步

- Autolink 是 Autonomy 的通信底座：三层架构、六种原语、一套 12 组子命令的工具链
- 同一份代码由部署决定传输：同进程 INTRA 约 3 微秒、同机跨进程 SHM 约 8 微秒、跨机才开 RTPS
- 节点入口固定五步：Init -> CreateNode -> 建原语 -> Observe() -> Clear()；回调三条纪律
- 通道先定消费模式（回调只留最新 / 队列配 read_fifo），排查按 list -> info -> hz -> echo 四步
- 下一步：阅读 docs/source/03_Communication 原文并动手跑通第 8 章的最小闭环

---

## 附录

### A. 参考文档

- `docs/source/03_Communication/00_guide.md` ~ `14_survey.md`
- `docs/source/18_Tools/06_autolink_tools.md`
- `docs/source/19_FAQs/06_autolink.md`
- 源码：`autolink/autolink/node/`、`data/`、`transport/`、`timer/`、`scheduler/`

### B. 命令速查

~~~bash
autolink node list
autolink node info <node> -a
autolink channel list
autolink channel info <channel>
autolink channel echo <channel> --once
autolink channel hz <channel>
autolink channel bw <channel>
autolink service list
autolink service call <name> '<json>' --type <Type>
autolink action send_goal <name> '<json>' --type <Type>
autolink param list <node>
autolink param get <node> <name>
autolink param set <node> <name> <value>
autolink launch start <file.launch>
autolink launch list
autolink launch stop <file.launch>
autolink doctor
autolink performance -i 2 -n 12 -p autonomy --json
~~~

---

*本教程由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件。*

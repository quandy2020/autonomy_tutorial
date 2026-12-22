# Automsgs 消息体系教程

> 公共数据契约层 · 十二张导读与 IDL 对照图 · 九章图解 · 真实终端实录

| 项目 | 说明 |
|---|---|
| 一句话定位 | Autonomy 的公共数据契约层：proto3 定义 → 生成 C++ / Python 类型 → 各模块与工具共用 |
| 适用仓库 | autonomy/src/automsgs |
| 参考文档 | docs/source/14_Commsgs/00_guide.md ~ 09_survey.md |
| 阅读方式 | PPT 一页一张图；每张图的详细解读与证据在 Markdown 正文与讲稿备注里 |
| 前置知识 | Protocol Buffers proto3、C++ 命名空间、Autolink 通道基本用法 |
| 建议学时 | 2 小时（含新增消息实验） |

## 导读

Automsgs 是 Autonomy 的公共数据契约层：域与域之间传什么、服务问什么答什么、动作带哪些字段，全部先在 proto3 里定义，再由 protoc 生成 C++ / Python 类型给各模块共用。它解决的不是通信本身（传输归 autolink），而是「多个模块说同一种话、改不坏、工具都认得」：单位与时间戳有统一出处、字段编号保证兼容、描述符集与运行时工厂让 CLI 与 autoviz 认识新类型。

这份教程按「能画图就不写字」组织：目录后的六张图先回答六个问题——是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合；第 1 章再用六张对照图（图 1-7 ~ 1-12）讲清 ROS 2 的 .msg → ROS IDL → DDS IDL 与 automsgs 一份 proto3 的生成链、表达优势、同机实测、运行时注册与选型边界。九章正文每一节都是「一张图 + 一句结论」，详细解读与源码 / 实测证据写在图下的正文与讲稿备注里，只有代码与速查表保留文字页。第 8 章是 2026-12-21 在容器 SpaceHero 内的真实终端记录（protoc 描述符集 → autolink channel pub --descriptor-set → list -v / info / hz / echo --once）；第 2 章回答最容易踩的问题：改哪些字段会破坏兼容。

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

1. [第 1 章 公共数据契约解决什么问题？](#第-1-章-公共数据契约解决什么问题)
   - 五类目录、338 个文件、ROS 2 / IDL 对照十二图、两层表示
2. [第 2 章 消息怎样演进而不破坏旧链路？](#第-2-章-消息怎样演进而不破坏旧链路)
   - 线上字节账本、字段编号、类型选择、presence、兼容性矩阵
3. [第 3 章 338 个定义怎样组织成一套体系？](#第-3-章-338-个定义怎样组织成一套体系)
   - 五类目录、依赖单向、生成链、三层命名一致
4. [第 4 章 几何、基础、可视化消息为何能复用？](#第-4-章-几何基础可视化消息为何能复用)
   - 几何 / 基础 / 可视化三组与四个常见误用
5. [第 5 章 世界长什么样：传感器与地图消息怎么选？](#第-5-章-世界长什么样传感器与地图消息怎么选)
   - 五个高频传感器类型、OccupancyGrid、-1 编码
6. [第 6 章 一次导航穿过哪些消息？](#第-6-章-一次导航穿过哪些消息)
   - 动作三段式、13 个动作、路径 / 里程计 / 错误码
7. [第 7 章 四类定义各自该用在哪？](#第-7-章-四类定义各自该用在哪)
   - 四类入口与各自的坑、语义对照、出问题先查哪
8. [第 8 章 新增一条消息要做哪几步？](#第-8-章-新增一条消息要做哪几步)
   - 五步闭环、发布 API、真实终端记录、描述符集
9. [第 9 章 谁在引用 automsgs，怎么配合？](#第-9-章-谁在引用-automsgs怎么配合)
   - 5 个 C++ 模块 590 文件分布、跨模块链路、四条铁律

### 导读 · 图 0-1 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![每个问题一句话答案，右侧标出展开章节](images/diag_am_sixq.png)

**读图结论**：每个问题一句话答案，右侧标出展开章节

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

导读图。左列三问：是什么——所有模块共用的数据定义，proto3 写一次，C++ 与 Python 都能生成；解决什么问题——各说各话、改字段就崩、工具不认新类型，用一份契约统一；有什么好处——一处定义、编译期检查、工具零适配、演进可控。右列三问：给谁用——业务开发、算法、驱动、工具与可视化、仿真、平台六类角色；怎么用——查现成、代码收发、命令行验证、新增消息四条路径；和谁配合——5 个 C++ 模块 590 个源文件 include 生成头文件，autolink 负责传输，autoviz 按类型名动态解析。右侧标出展开章节：第 1 章回答是什么、解决什么问题，第 1–3 章展开它的构成，第 1–2 章说明有什么好处，第 2、4–6、8–9 章对应给谁用，第 7–8 章对应怎么用，第 9 章对应和谁配合。结论：Automsgs 是 Autonomy 的公共数据契约层——它不管传输（归 autolink），不管算法（归各业务域），只管「数据长什么样」。

### 导读 · 图 0-2 是什么：Automsgs 是 Autonomy 的公共数据契约层

![它不负责传输、不负责算法，只管「数据长什么样」：一份 proto3 定义，所有模块说同一种话](images/diag_am_what.png)

**读图结论**：它不负责传输、不负责算法，只管「数据长什么样」：一份 proto3 定义，所有模块说同一种话

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

左图是没有契约时的样子：规划、控制、定位、可视化四个模块两两之间各自约定一套私有 struct，$N$ 个模块需要 $\frac{N(N-1)}{2}$ 套对接（4 个模块 6 套），每加一个模块多 $N-1$ 套；字段一改，所有对接方重来。右图是有 automsgs 之后：四个模块都只面向同一份 proto3 定义，由 protoc 生成 C++ .pb.h、Python _pb2 与描述符集，各模块 include 同一份生成类型，对接数量从 $\frac{N(N-1)}{2}$ 降到 $N$（4 个模块 4 条依赖）。三条定位要记清：它是唯一定义源（338 个 .proto = 五类目录：msgs 295、srvs 18、actions 1 文件 13 动作、task 13、rpcs 11；msgs 按 ROS 域分 24 个分组）；它是生成源（每次构建由 protoc 生成 C++ 与 Python 类型，业务代码只引用生成物、不手改）；它还是运行时描述（同一份 .proto 可编成 FileDescriptorSet，给编译期不知道类型的 CLI、录制、可视化动态注册）。三条边界：不是通信库——通道、序列化时机、发现与传输都归 autolink；不是业务代码——只放数据结构与接口形状，不放算法与状态机；两种表示（protobuf 与变换域原生结构体）并存但不是两套标准，两者之间必须显式转换（ToProto / FromProto），禁止隐式互转。

### 导读 · 图 0-3 解决什么问题：没有契约的六个现场，有契约之后

![左边每一个坑，都对应 Automsgs 的一条机制和一个确定的结果](images/diag_am_pain.png)

**读图结论**：左边每一个坑，都对应 Automsgs 的一条机制和一个确定的结果

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

六行：现场 → 机制 → 结果。① 单位、坐标系、时间戳各写各的 → Header + 单位与时间约定（长度米、角度弧度、时间秒加纳秒）→ 同一份字段语义。② 改字段悄悄破坏兼容 → 字段编号 + 兼容矩阵（只增不改，删除 reserved）→ 新旧版本可以并存。③ 工具不认识新类型 → 描述符集 + 运行时工厂（CLI 走 ProtobufFactory，autoviz 走 DynamicFactory）→ 不改工具代码也能看、能录、能回放。④ ROS 迁移要重学一套 → 同名分组 + 同义字段（sensor_msgs::LaserScan 对应 sensor_msgs/LaserScan）→ 只换分隔符与传输。⑤ 内部结构暴露成外部 API → msgs / srvs / actions / rpcs 四类交互目录 + task 业务任务目录分开 → 内外接口隔离。⑥ 联调靠口头约定 → 5 个 C++ 模块 590 个源文件共用生成类型 → 编译期就拦住错误。六个现场里最容易被忽略的是①与②：类型不匹配、单位不统一都不会当场报错，只在联调或线上以「数据不对」的形式出现。共同点是把口头约定变成写进 .proto、由 protoc 检查、工具能读的硬约束。

### 导读 · 图 0-4 有什么好处：写一次 .proto，六样到手

![收益都落在使用者手里的具体东西上：编译期拦住错误，运行期工具直接认识](images/diag_am_benefit.png)

**读图结论**：收益都落在使用者手里的具体东西上：编译期拦住错误，运行期工具直接认识

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

左边是生产链：一份 proto3 定义（338 个文件、24 个分组 = 四类交互 msgs / srvs / actions / rpcs + task 业务任务）经 protoc 生成 C++ .pb.h、Python _pb2 与描述符集 FileDescriptorSet，供各模块与工具使用（5 个 C++ 模块 590 个源文件 include）。右边是落到使用者手里的六条收益：编译期检查（字段名、类型写错编译不过）；跨语言同源（C++ 与 Python 用同一份定义，autosim 的 _pb2 与 autonomy 的 .pb.h 同源）；运行时自描述（CLI 用描述符集注册进 ProtobufFactory，autoviz 用 DynamicFactory，都不改代码即可认新类型）；演进可控（字段编号 + 兼容矩阵，新旧版本并存）；工具零适配（CLI、autoviz、recorder 按类型名解析）；边界清晰（新增消息不动通信层）。代价：改 .proto 后必须重编所有依赖方，否则通道上还是旧结构；破坏性改动（删字段、改类型、改语义）要走版本演进；proto3 标量默认不带 has_，需要区分「没设置」与「设了 0」时要显式用 optional 或 message 包装。

### 导读 · 图 0-5 给谁用：六类角色与各自的第一站

![同一个仓库，不同角色只关心自己那一站：碰哪些类型 + 先读哪章](images/diag_am_who.png)

**读图结论**：同一个仓库，不同角色只关心自己那一站：碰哪些类型 + 先读哪章

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

同一个仓库，不同角色只关心自己那一站——判定角色：看每天 include 的头文件，或每天敲的 autolink / automsgs-msgs 子命令。业务开发（规划 / 控制 / 任务）：每天写 nav_msgs::Path、geometry_msgs::PoseStamped、map_msgs::OccupancyGrid，第一站第 4–6 章。算法 / 感知 / 定位：主要输入是 sensor_msgs::LaserScan、Image、PointCloud2 与 nav_msgs::Odometry，第一站第 5 章。驱动 / 底盘：产出 vehicle_msgs::*、sensor_msgs::Imu、std_msgs::String，第一站第 4–5 章。工具 / 可视化：面对任意类型，靠 DynamicFactory::New(类型名) 在运行时建消息，第一站第 8–9 章。仿真 / 回放：用 autosim 的 Python _pb2 造数据，recorder 按类型名落盘与回放，第一站第 8–9 章。平台 / 架构：负责新增消息、兼容性评审与依赖方向，守住目录 = package = C++ 命名空间三层一致，第一站第 2、8 章。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![从「我要做什么」出发：每一列都有第一步命令或入口，以及怎么算通过](images/diag_am_how.png)

**读图结论**：从「我要做什么」出发：每一列都有第一步命令或入口，以及怎么算通过

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

从「我要做什么」出发，四条路径每一列都给出第一步命令或入口与通过判据。① 查现成消息：`automsgs-msgs -l | grep <关键词>` 列出安装的全部全限定类型名（2026-12-21 实测 338 行），或直接 `ls proto/msgs/<分组>/`；判据是拿到类型名与所属分组。② 代码收发：include 生成头文件，用 `CreateWriter<T>` / `CreateReader<T>` 建读写端；判据是编译通过、`autolink channel info` 能看到写者与 msgtype。③ 命令行验证：`autolink channel list -v` → info → hz → echo --once 四问；判据是类型名、频率、内容都对。④ 新增消息：定归属 → 写 proto3 → 重新构建 → 发布验证，`autolink channel pub --type T` 要带 `--descriptor-set` 注册自定义类型；判据是注册成功、echo 解出字段。所有路径的前提：类型来自 automsgs 生成头文件，改 .proto 后必须重新构建，否则通道上还是旧结构。完整终端实录见第 8 章。

---

## 第 1 章 公共数据契约解决什么问题？

*五类目录、338 个文件、ROS 2 / IDL 对照十二图、两层表示*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 公共数据契约解决什么问题？ |
| 学习目标 | 01. 说清 Automsgs 是什么、为谁服务<br>02. 数清五类目录与 338 个 .proto 的构成<br>03. 对照 ROS 2 两层 IDL 说出生成链、六项表达优势与选型边界 |
| 前置知识 | Protocol Buffers proto3、C++ 命名空间、Autolink 通道基本概念 |
| 核心概念 | 公共数据契约 · 五类目录 · 338 个 .proto · ROS 2 / IDL 对照 · 两层表示 |
| 机制 | 跨进程结构在 proto3 定义一次，protoc 生成 C++ / Python 类型与描述符集；业务用 ToProto / FromProto 在两层表示间转换。 |
| 案例 | 图 1-4 逐项对照 ROS 2 与 automsgs；图 1-5 给出两层表示的分工；图 1-7 ~ 1-12 拆解两层 IDL 与 proto3 的生成链、表达优势、同机实测、运行时注册与选型边界。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

Automsgs 是 Autonomy 的公共数据契约仓库，也是各模块之间的「公共语言」：所有跨进程交换的数据结构都在这里用 proto3 定义，由 protoc 生成 C++ 头文件（以及 Python 绑定）供各模块引用。五类目录 = 四类交互定义（msgs / srvs / actions / rpcs）+ task 业务任务定义。本章用十二张图回答「它长什么样、为什么这样设计」：四类交互定义（图 1-1）、338 个文件的构成与集中度（图 1-2）、五个目录里文件数与实体数的差别（图 1-3）、与 ROS 2 的逐项对照（图 1-4）、两层表示与分组原则（图 1-5）、ROS 2 的 .msg 生成链（图 1-6，对照用）；随后六张图展开 ROS 2 消息 / IDL 与 proto3 的对照——生成链五段与三段（图 1-7）、同一条 LaserScan 的逐行对照（图 1-8）、proto3 IDL 的六项表达优势（图 1-9）、IDL 落到传输的同机实测（图 1-10）、运行时认新类型的两条路（图 1-11）、优势与代价的选型边界（图 1-12），最后用一张表把四套 IDL 的分工收口。版本兼容规则放在第 2 章。

### 问题 · 图 1-1 四类定义：四种交互形态，四条不同的路

![前三类走通道系统，第四类走网络；写法相近，语义和承载方式不同](images/diag_am_four_defs.png)

**读图结论**：前三类走通道系统，第四类走网络；写法相近，语义和承载方式不同

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

四类交互定义在目录上分开：msgs/、srvs/、actions/、rpcs/，另有 task/ 放业务任务定义，五类目录合计 338 个 .proto。msgs 是单向数据，以通道名标识，入口是 `CreateWriter<T>` / `CreateReader<T>`，例：位姿、点云、代价地图（295 个文件、320 个 message、50 个 enum）。srvs 是一问一答，以服务名标识，入口是 `CreateService<Req,Res>` / `CreateClient<Req,Res>`，例：查询、切换（18 个文件只放请求与响应体，本身没有一条 service 语句）。actions 是长任务，以动作名标识，入口是 `CreateClient<NavigateAction>` 与动作服务端，例：导航到点（1 个文件 nav_actions.proto、13 个动作；目标走 <action_name>，反馈走 <action_name>/feedback，结果走 <action_name>/result）。rpcs 是跨进程接口，以 gRPC 服务标识，入口是 rpcs/ 生成的 gRPC 桩，例：云端命令（11 个文件、10 个 service、74 个 rpc）。分开定义避免了把内部结构暴露成外部 API。单一路径选型：跨机 / 云端 → rpcs；域内再判：不要应答 + 单向 → msgs；要应答 → srvs；要过程可见 → actions。

### 问题 · 图 1-2 规模：338 个 proto 文件，24 个消息分组

![文件数不等于实体数：先看五类构成，再看头部分组的集中度](images/diag_am_scale.png)

**读图结论**：文件数不等于实体数：先看五类构成，再看头部分组的集中度

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

左边是五个目录的构成，合计 338 个 .proto：msgs 295 文件（320 message、50 enum，按 ROS 域分 24 个分组，管位姿、点云、代价地图等单向数据）；srvs 18 文件（只有请求 / 响应体，0 个 service 语句）；actions 1 文件（nav_actions.proto，13 个动作、53 个 message）；task 13 文件（48 message、23 enum，业务任务定义）；rpcs 11 文件（10 个 service、74 个 rpc）。右边是 24 个分组的集中度：前六组 moveit_msgs 54、visualization_msgs 34、geometry_msgs 32、std_msgs 30、sensor_msgs 28、control_msgs 27，合计 205 个占 295 的 69.5%；其余 18 组共 90 个文件。文件数不等于实体数：18 个服务文件里没有一条 service，1 个 action 文件装着 13 个动作。这条分布决定了使用者的日常：大部分时间只会碰到前六组，查消息时先在这六组里找，找不到再去其余 18 组。

### 问题 · 图 1-3 五个目录的文件数与实体数

![五个目录五种交互，文件数不等于实体数：18 个服务文件里没有一条 service](images/fig_msgs_five.png)

**读图结论**：五个目录五种交互，文件数不等于实体数：18 个服务文件里没有一条 service

*图源：docs/source/14_Commsgs/images/fig_msgs_five.png*

五个目录描述五种交互形态，文件数与实体数不是一回事：msgs/ 295 个文件里装着 320 个 message 与 50 个 enum（按 ROS 域分 24 个子目录）；srvs/ 18 个文件只放请求与响应体，被 rpcs/ 引用，本身没有一条 `service` 语句；actions/ 只有 nav_actions.proto 一个文件，定义 13 个 action、53 个 message；task/ 13 个文件、48 个 message、23 个 enum；rpcs/ 11 个文件、10 个 service、74 个 rpc。74 个 rpc 的形态分布：一元调用 63、服务端流 10、双向流 1、客户端流 0。「18 个服务文件」若读成「18 个服务」就错了。状态码 StatusCode 是单个枚举，191 个值在同一命名空间，其中 81 个薄码对外按域分段、110 个细码对内按组件分段。口径说明：官方图 fig_msgs_five.png 写的是 319 个 message、79 个薄码，与源码实测差 1 与差 2（docs/source/14_Commsgs/05_architecture.md 自身第 9 行写 320、第 22 行写 319）；本教程统一以源码 grep 实测为准：320 个 message、81 + 110 = 191 个状态码。

### 形式化 · 图 1-4 与 ROS 2：同名分组、同义字段，换的是格式与传输

![迁移者不必重学语义：分组名、字段名、话题名大体沿用](images/diag_am_ros.png)

**读图结论**：迁移者不必重学语义：分组名、字段名、话题名大体沿用

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

五行对照，左边 ROS 2、右边 automsgs：定义格式从 IDL（.msg / .srv / .action）换成 proto3（.proto）；类型从 sensor_msgs/LaserScan 换成 automsgs::msgs::sensor_msgs::LaserScan（分隔符从 / 变成 ::）；字段同名同义（Header + angle_min / angle_max）；话题名照搬（/scan）；传输从 DDS 换成 autolink（INTRA / SHM / RTPS 三种通道）。迁移检查表只有三步：include 路径换成 automsgs::msgs::<group>::<Type>，创建读写端换成 CreateWriter / CreateReader（或 CreateService / CreateClient），话题名可原样保留。迁移者不必重学语义——分组名、字段名、话题名大体沿用；要注意两处差异：protobuf 字段用 snake_case，标量没有「未设置」状态（见 图 2-5）；ROS 的 time 是 sec + nanosec 两个整数，automsgs 沿用 builtin_interfaces::Time。

### 形式化 · 图 1-5 两层表示：传输用 protobuf，变换域用原生结构体

![各用各的长处：跨进程按需序列化，进程内高频计算不用 protobuf 对象](images/diag_am_two_layers.png)

**读图结论**：各用各的长处：跨进程按需序列化，进程内高频计算不用 protobuf 对象

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

上排是 protobuf 线：automsgs::msgs::* 消息类用于跨进程与存储，按需序列化（序列化时机由通信层 autolink 决定），字段演进靠编号、wire type 跟着类型走，消费方是通道、文件与描述符集（autolink、recorder、CLI 的 --descriptor-set）。下排是原生结构体线：autonomy/transform/geometry_msgs 的原生结构体用于进程内高频计算，在控制周期里反复算位姿，栈上对象、零 protobuf 对象开销——protobuf 消息类有对象分配与字段遍历，在控制周期里累积明显。中间两道箭头是唯一的通道：ToProto() 与 FromProto() 显式转换。硬规则：不允许 protobuf 与原生结构体隐式互转——一旦隐式互转，序列化时机不可控，零拷贝路径随之失效。分组三原则也来自这条边界：跟随生态命名（与主流分组同名，便于迁移）、按数据语义分（几何、传感、导航、控制）、单一职责（一个消息只描述一件事，拿不准时先搜同名语义是否已存在）。

### 形式化 · 图 1-6 ROS 2 的 .msg 生成链（官方图，对照用）

![automsgs 只有 .proto → protoc → C++/Python + Descriptor 一条链，没有 ROS ↔ DDS 转换层](images/automsgs_ros2_gen.png)

**读图结论**：automsgs 只有 .proto → protoc → C++/Python + Descriptor 一条链，没有 ROS ↔ DDS 转换层

*图源：ROS 2 官方文档（非本仓库运行截图；底色由黑转白以适配版式）。*

ROS 2 的 .msg 要经过 .msg → IDL → 生成类 → 类型支持 / 转换层才能交给中间件；这是「语言定义」与「传输表示」分开的做法。automsgs 把生成链收成一段：.proto 经 protoc 直接生成 C++ .pb.h、Python _pb2 与描述符集 FileDescriptorSet，没有 ROS ↔ DDS 的转换层，也没有第二套 IDL。遇到编译期不知道的类型时，automsgs 走运行时描述符注册（FileDescriptorSet 注册进 ProtobufFactory / DynamicFactory，见第 8 章），而不是按 ROS 的生成类来认。这张官方图只用于对照两者的分层差异。

### 形式化 · 图 1-7 生成链对照：ROS 2 五段，automsgs 三段

![ROS 2 把「语言定义」与「传输表示」分成两层 IDL、中间夹一层类型转换；automsgs 一份 proto3 直接生成到位](images/diag_am_idl_chain.png)

**读图结论**：ROS 2 把「语言定义」与「传输表示」分成两层 IDL、中间夹一层类型转换；automsgs 一份 proto3 直接生成到位

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

同一份消息定义，两边的生成链长度不同。ROS 2 走五段：`.msg/.srv/.action`（人写，字段按顺序排列）→ rosidl 第一次生成 ROS IDL（.idl）→ 生成 C++/Python 类与 typesupport 类型支持 → 转换层再生成 DDS IDL 与 CDR 序列化 → DDS 中间件（Fast DDS / Cyclone）按类型发现与传输。链条上要同步维护五样：.msg 源文件、ROS IDL、生成类、typesupport、DDS IDL 与转换函数。automsgs 走三段：`.proto`（proto3 唯一定义源，338 个文件、五类目录）→ protoc 一步生成 C++ `.pb.h`、Python `_pb2` 与 `FileDescriptorSet` 描述符集 → 直接交给 autolink 通道（INTRA / SHM / RTPS，跨机才序列化）。差别不在语言好坏，而在「IDL 份数」：ROS 2 维护两套 IDL 加一层转换，任何一层漂移都要排查；automsgs 只维护一份 proto3，编译期类型与运行时描述符同源——新增一个类型只动 .proto，CLI 与 autoviz 按描述符集在运行时认出新类型，不用重编工具。

### 例子 · 图 1-8 同一条 LaserScan：.msg 与 .proto 的逐行对照

![字段同名同义，差别只有三处：全限定名、repeated 关键字、字段编号](images/diag_am_idl_syntax.png)

**读图结论**：字段同名同义，差别只有三处：全限定名、repeated 关键字、字段编号

*自制图：依据 automsgs proto/msgs/sensor_msgs/laser_scan.proto 与 ROS 2 消息定义整理*

左边是 ROS 2 的 `sensor_msgs/msg/LaserScan`：`std_msgs/Header header`、7 个 `float32` 标量（angle_min / angle_max / angle_increment / time_increment / scan_time / range_min / range_max）与 2 个 `float32[]` 数组（ranges / intensities），字段顺序就是布局。右边是 automsgs 的 `msgs/sensor_msgs/laser_scan.proto`，分组名、字段名、字段顺序与语义一一对应，差别只有三处：① 全限定名带 package 前缀，`std_msgs/Header` 写成 `automsgs.msgs.std_msgs.Header`；② `float32[]` 写成 `repeated float`；③ 每个字段多一个字段编号 = 1 … = 10（header=1、angle_min=2、angle_max=3、angle_increment=4、time_increment=5、scan_time=6、range_min=7、range_max=8、ranges=9、intensities=10）。编号不是装饰：线上按编号对齐而不是按顺序，改名、插字段都不破兼容；`repeated float ranges = 9` 在 proto3 默认 packed，整组只带一个 tag。迁移时按行替换即可，语义不用重学。

### 例子 · 图 1-9 proto3 IDL 的六个表达优势：与 ROS 2 .msg 的六项差异

![不是「能不能表示」，而是「表达得准不准、改起来破不破兼容」——六项都写在 .proto 里，由 protoc 校验](images/diag_am_idl_feature.png)

**读图结论**：不是「能不能表示」，而是「表达得准不准、改起来破不破兼容」——六项都写在 .proto 里，由 protoc 校验

*自制图：依据 docs/source/14_Commsgs 与 proto3 语言规范整理*

六个卡片对应 proto3 IDL 相对 ROS 2 .msg 的六项表达差异。① 字段编号：.msg 按顺序对齐，重排即错位；.proto 用 = 1 … = 15 显式编号，改名、插字段不破兼容。② 显式 presence：.msg 的标量分不出 0 与未设置；proto3 用 optional / oneof / message 包装让两者可判别。③ 互斥字段：.msg 只能全填、靠注释约束；`oneof` 同时只保留一个分支，省字节且可判别。④ 编号保留：.msg 删字段后后续字段错位；`reserved 9;` 让编译器拦住复用已删编号。⑤ 键值映射：.msg 没有 map 语法，用数组查表；`map<string, float>` 原生键值，参数表表达直接。⑥ 服务与 RPC：.msg 体系里 .srv / .action 各一套语法；.proto 的 `service` + `rpc` 一套 IDL 收口，可生成 gRPC 桩（对应仓库 rpcs/ 10 个 service、74 个 rpc）。需要说明的是：这不是「ROS 2 做不到」，而是表达是否精确、改起来会不会破兼容——这六项都写在 .proto 里、由 protoc 校验；ROS 2 要逐项模拟，通常要拆额外消息或靠评审约定。

### 边界 · 图 1-10 IDL 落到传输：同机三条路，对比 DDS 实测

![同一份 .proto：同进程 INTRA、同机跨进程 SHM、跨主机 RTPS；实测数字主要赢在传输与零拷贝，不在 IDL 本身](images/diag_am_idl_perf.png)

**读图结论**：同一份 .proto：同进程 INTRA、同机跨进程 SHM、跨主机 RTPS；实测数字主要赢在传输与零拷贝，不在 IDL 本身

*自制图：数据取自 autolink 同机基准（docs/autolink_vs_ros/data，单机 · 三次取中位）；依据 docs/source/14_Commsgs 整理*

这张图把 IDL 落到传输上：同一份 .proto 在 autolink 里有三条路——同进程 INTRA（传对象句柄，不拷贝、不序列化）、同机跨进程 SHM（写一次，读者持引用）、跨主机 RTPS（线上序列化，需编译开启 Fast DDS）。面板里的数字取自 autolink 同机基准（docs/autolink_vs_ros/data，单机、三次取中位）：16 B 同进程单向延迟（RTT/2）autolink 3.1 μs，Fast DDS 10.7 μs、Cyclone DDS 8.7 μs；1 MiB 跨进程单向 autolink 零拷贝 12.5 μs，protobuf SHM 序列化路径 206 μs（约 16 倍）；到 10 MiB 时 10.5 μs 对 1.48 ms（约 141 倍）；1 KiB 同进程吞吐 autolink 41 万/s，Cyclone DDS 23.6 万/s、Fast DDS 2.5 万/s。再补一组序列化微基准（64 B，序列化 + 反序列化）：protobuf 41 ns，Fast DDS CDR 1.3 μs、Cyclone CDR 3.8 μs；到 1 MiB 三者都是 62–67 μs，差距抹平——小消息赢在编码，大消息瓶颈在搬运。必须讲清归因：这些数字主要赢在传输与零拷贝，不在 IDL 本身——跨主机走 RTPS 时同样要序列化，优势收窄。ROS 2 的长处在生态与互操作（RViz2、Nav2、多厂商设备），不在同机延迟。

### 边界 · 图 1-11 运行时遇到新类型：ROS 2 编 typesupport，automsgs 注册描述符集

![编译期已知的类型都直接 include；差别在编译期不知道的 CLI、录制、回放与可视化](images/diag_am_idl_runtime.png)

**读图结论**：编译期已知的类型都直接 include；差别在编译期不知道的 CLI、录制、回放与可视化

*自制图：依据 docs/source/14_Commsgs 与第 8 章终端实录整理*

编译期已经知道类型时，两边都直接 include 生成类；差别出现在编译期不知道类型的 CLI、录制、回放与可视化。ROS 2 是编译期绑定：新类型 .msg 先由 colcon 生成 ROS IDL 与 C++/Python 类，再为每个包、每种类型编译 typesupport 并链接进节点与工具——工具要跟着重编才认识新类型，最后再经转换层与 DDS IDL 上通道。automsgs 是运行时注册：新类型 .proto 生成 .pb.h 与 _pb2 后，用 `protoc --descriptor_set_out --include_imports` 把定义与依赖打成一个 FileDescriptorSet，运行时注册进 `ProtobufFactory`（CLI 的 --descriptor-set）或 `DynamicFactory`（autoviz），再按类型名直接建消息——不改工具代码，echo 就能解出字段。改动的范围因此不同：ROS 2 每个使用该类型的工具都要重编，automsgs 只改业务代码的 include，工具读描述符集即可。第 8 章的真实终端记录演示了这条路径：CLI 原先报 failed to register type，带 --descriptor-set 后 list / info / hz / echo 全部通过。

### 边界 · 图 1-12 优势与代价：IDL 不是单向碾压，选型看边界

![本栈内用 automsgs：单一定义、演进可控、运行时自描述；要接 ROS 2 生态与现成工具，走桥接层](images/diag_am_idl_tradeoff.png)

**读图结论**：本栈内用 automsgs：单一定义、演进可控、运行时自描述；要接 ROS 2 生态与现成工具，走桥接层

*自制图：依据 docs/source/14_Commsgs 与 autolink 教程整理*

IDL 不是单向碾压，选型看边界。左边四项收益：① 单一定义源——C++、Python、CLI、工具共用一份 .proto；② 演进可控——字段编号 + reserved，新旧版本可并存；③ 运行时自描述——FileDescriptorSet 让 CLI / autoviz 不改代码认新类型；④ 同机零拷贝——INTRA / SHM 传对象或共享内存，不序列化。右边四项代价：① 生态工具少——没有现成 RViz2 / rqt，需自带 CLI 与 autoviz；② 没有自动发现——要配拓扑与 Domain，跨主机要编 Fast DDS；③ 契约靠自觉——通道绑定只认名字，不校验 msgtype；④ 改 .proto 要重编依赖方——否则通道上还是旧结构、字段错位。底部三张决策卡：只在本栈内 → 直接写 .proto；要接 ROS 2 生态（RViz2、Nav2、厂商设备）→ 保留桥接层，业务代码里不混两套类型；从 ROS 2 迁移 → 三步：include 路径换成 `automsgs::msgs::<group>::<Type>`、读写端换成 `CreateWriter / CreateReader`、话题名照搬。

### 验证 · 四套 IDL 一页对照

| IDL / 定义 | 谁写、谁生成 | 在链路里的角色 |
|---|---|---|
| `.msg` / `.srv` / `.action` | 人写；字段按顺序排列，无编号 | ROS 2 的语言级定义，决定字段名与类型 |
| ROS IDL（`.idl`） | rosidl 从 .msg 第一次生成 | 生成 C++ / Python 类与 typesupport |
| DDS IDL + CDR | typesupport 转成 DDS IDL 与 CDR | 决定线上字节、类型发现与 DDS 传输 |
| proto3（`.proto`） | 人写；automsgs 唯一定义源 | protoc 一步生成类与描述符集，autolink 直接用 |

> 记忆法：ROS 2 是「一份定义、两套 IDL、一层转换」；automsgs 是「一份 .proto、一套生成物、编译期与运行时同源」。

把前面六张图收成一张表：ROS 2 的 .msg/.srv/.action 是人写的语言级定义，rosidl 生成 ROS IDL 与类型支持，RMW typesupport 再把它转成 DDS IDL 与 CDR 序列化，才交给 DDS 中间件；automsgs 的 .proto 既是唯一定义源，又由 protoc 一步生成 C++ .pb.h、Python _pb2 与 FileDescriptorSet，autolink 通道直接使用。选型结论沿用图 1-12：只在本栈内用 proto3；要接 ROS 2 生态与现成工具走桥接层，不在业务代码里混两套类型。

---

### 小结 · 第 1 章复盘：认识 Automsgs

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 跨模块字段语义一致 | proto3 单一定义 + 生成类型 | 对照图 1-4 与清单命令 |
| 传输与算法解耦 | 传输用 protobuf，变换域用原生结构体 | 图 1-5 的 ToProto / FromProto 检查 |
| IDL 选型有依据 | 两套 IDL 对照 + 表达差异 | 图 1-9 / 1-12 判定 |

**常见误解**

- × 把 automsgs 当成通信框架，忽略传输归 autolink
- × 把生成类型直接塞进算法层，跳过变换域结构

**验证判据**

- ✓ 说出 338 个 .proto 的五类构成
- ✓ 用清单命令查到任意全限定类型名
- ✓ 指出哪些类型属于内部消息、哪些属于对外 rpcs
- ✓ 对照图 1-7 ~ 1-12 说清两层 IDL 与 proto3 的分工

**本章总结**

Automsgs 只管「数据长什么样」：一份 proto3 契约，生成多语言类型，供各模块与工具共用。

**遗留问题与待确认**

- 字段注释里的单位约定需靠评审维护，工具不会自动校验

**下一章**：[第 2 章 消息怎样演进而不破坏旧链路？](#第-2-章-消息怎样演进而不破坏旧链路)

---

## 第 2 章 消息怎样演进而不破坏旧链路？

*同一个接口如何同时承载 11 字节时间戳和 1.6 MB 点云：编码、字段编号、类型与兼容矩阵*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 消息怎样演进而不破坏旧链路？ |
| 学习目标 | 01. 算出常见消息的线上字节开销<br>02. 按兼容矩阵判断字段改动的后果<br>03. 区分 proto3 默认值与显式 presence |
| 前置知识 | 第 1 章两层表示；二进制编码与整数表示基础 |
| 核心概念 | tag 与 wire type · 字段编号 · varint / zigzag · presence · 兼容性矩阵 |
| 机制 | 每个字段由字段编号与 wire type 标识；只增不改、编号不复用，才能让新旧版本在同一条链路上共存。 |
| 案例 | 动图 2-2 对照 int32 与 sint32 编码 -1 的字节数，动图 2-6 演示改字段的五种结局。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界○ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

协议设计要同时满足三个约束：旧版本能读新数据、单条消息的编码开销可控、单位与坐标系不产生歧义。三者冲突时以兼容性优先，因为跨版本的设备在现场是常态。本章七张图（含两段动图）+ 一张表：线上字节账本（图 2-1）、tag 与 wire type（图 2-2 与动图 2-2）、字段编号（图 2-3）、类型选择（图 2-4）、presence 与默认值（图 2-5）、兼容性矩阵（动图 2-6），以及单位约定表。

### 问题 · 图 2-1 四类消息的线上字节数

![Time 11 B 到 PointCloud2 1.6 MB](images/fig_wire_format.png)

**读图结论**：Time 11 B 到 PointCloud2 1.6 MB

*图源：docs/source/14_Commsgs/images/fig_wire_format.png*

同一套接口承载四类消息，线上字节数跨五个数量级：`Time` 11 B、`Twist` 52 B、360 束的 `LaserScan` 1.4 KB、10 万点的 `PointCloud2` 1.6 MB。数字背后是三条编码规则：$\mathrm{tag} = (\mathrm{field\_number} \ll 3) \vert \mathrm{wire\_type}$，1–15 号字段的 tag 只占 1 字节；varint 每个字节 7 位有效位；`repeated float ranges = 9` 在 proto3 下默认 packed，整个数组只有一个 tag 和一个长度前缀，360 束时 $\mathrm{size} = 1 + \mathrm{varint}(1440) + 1440 = 1 + 2 + 1440 = 1443$ 字节。分布式结论：小消息的瓶颈是唤醒（所以有 INTRA 对象直传），大消息的瓶颈是搬运（所以有 SHM 写入即发布、读者持引用）。

### 问题 · 图 2-2 线上长什么样：tag 一个字节，varint 每字节 7 位

![字段编号 1–15 的 tag 只占 1 字节；packed 数组整组只带一个 tag](images/diag_am_wire.png)

**读图结论**：字段编号 1–15 的 tag 只占 1 字节；packed 数组整组只带一个 tag

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

每个字段由 tag、长度（仅长度前缀类型）与负载组成。顶行是 tag 的计算：`$\mathrm{tag} = (\mathrm{field\_number} \ll 3) \vert \mathrm{wire\_type}$`，例如 $\mathrm{field\_number} = 9$、$\mathrm{wire\_type} = 2$（length-delimited），$9 \ll 3 = 72$，$72 \vert 2 = 74 = \mathrm{0x4A}$，一个字节装下编号与类型。中行是四种 wire type：0 varint 承载 int32 / int64 / uint32 / uint64 / sint32 / sint64 / bool / enum；1 是 64-bit（fixed64 / sfixed64 / double）；2 是 length-delimited（string / bytes / 子消息 / packed repeated）；5 是 32-bit（fixed32 / sfixed32 / float）。字段编号 1–15 的 tag 小于 128 只占 1 字节，16–2047 占 2 字节——高频字段应排在 1–15。底行是 varint 账本：每字节 7 位有效位；sint32 先做 zigzag 映射（$-1 \to 1$），所以未知格 -1 只占 1 字节（0x01）；0 也占 1 字节（0x00）；100 zigzag 成 200，占 2 字节（0xC8 0x01）。反面教材是 int32 的 $-1$：按 64 位补码编码要占 $10$ 个字节。`repeated float ranges = 9` 默认 packed，整个数组只有一个 tag 和一个长度前缀：360 束 LaserScan 的 $\mathrm{ranges} = 1 + 2 + 1440 = 1443$ 字节。结论：栅格 data 用 repeated sint32（packed），未知格 -1 只占 1 字节，与 ROS 的 int8[] 同宽。

### 形式化 · 动图 2-2 动图：同一个 -1，int32 要 10 字节，sint32 只要 1 字节

![tag 之后跟的是 varint：每字节 7 位有效位；负数选错类型，线上字节数差 10 倍](images/gif_am_varint.gif)

**读图结论**：tag 之后跟的是 varint：每字节 7 位有效位；负数选错类型，线上字节数差 10 倍

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

动图只对比同一个数 -1 的两种字段声明。选 int32：-1 按 64 位补码展开成 9 个 0xFF 加 0x01，共 10 个字节；选 sint32：先做 zigzag 映射 -1 → 1，再做 varint 编码 1 → 0x01，只要 1 个字节。选型判据：可能为负的字段用 sint32；栅格 data 用 repeated sint32（packed），未知格 -1 只占 1 字节，与 ROS 的 int8[] 同宽；正数为主、从不取负才用 int32 / uint32。这也解释了为什么把 int32 改成 sint32 属于破坏兼容的改动——字段编号没变，线上编码却变了。

### 形式化 · 图 2-3 字段编号：1–15 号最省字节，编号一旦发布就不能复用

![编号是线上契约的一部分，不是源码里的行号](images/diag_am_numbering.png)

**读图结论**：编号是线上契约的一部分，不是源码里的行号

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

编号是线上契约的一部分，不是源码里的行号——线上只认编号与 wire type，字段名只是给人看的。上排三段编号区间：1–15 号 tag 占 1 字节、最省，优先用满 15 个；16–2047 号 tag 占 2 字节，常用字段先占 1–15；19000–19999 是 protobuf 内部保留，不可用。下排三条规则，每条给出「对 / 错」对照：① 只用新编号——新增字段必须用从未出现过的编号（对：新增字段用 17；错：复用已删除的 5）。② 删除要 reserved——删除字段时同时 reserved 编号和名字（对：reserved 5, 'old'；错：删掉后编号空着）。③ 不改编号语义——同一编号的类型、单位、含义永远不变（对：新语义用新编号；错：改单位还沿用旧号）。为什么这么严：复用已删除的编号不会导致解析失败，只会把 A 字段的值当成 B——这是最难定位的一类错误。

### 形式化 · 图 2-4 类型选择：按取值范围、是否负数、是否定长来选

![选错不会编译报错，但线上字节数与后续兼容性都会变](images/diag_am_types.png)

**读图结论**：选错不会编译报错，但线上字节数与后续兼容性都会变

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

选错类型不会编译报错，但线上字节数与后续兼容性都会变。四列选型：① 整数——有负数用 sint32 / sint64（zigzag，-1 只占 1 字节）；无负数用 uint32 / uint64；一般范围用 int32，别动辄 int64。② 定长数值——32 位用 fixed32 / sfixed32 / float，64 位用 fixed64 / sfixed64 / double；长度固定、解析快。③ 文本与字节——文本用 string（UTF-8），任意字节用 bytes（图像、点云 buffer）；用 bytes 描述布局时 encoding 与 step 要一致（见 图 5-1）。④ 枚举与列表——enum 的 0 值留给 UNKNOWN / UNSPECIFIED；repeated<T> 数值字段默认 packed，不要关掉。配套约定：时间戳用 `int32 sec` + `uint32 nanosec` 两段整数（与 builtin_interfaces::Time 一致），不用浮点——单精度浮点在 $10^9$ 量级分辨率约 64 秒，双精度也只有百纳秒级；坐标系用 string，与变换树一致、不以 / 开头；位姿复用 geometry_msgs，不重复定义；大块点数据用 `bytes data` 配合 `point_step` / `row_step` 自描述（PointCloud2 的几何数据不逐点建字段，代价是消费方要按 fields[] 自己解析，收益是编码开销只剩 header）；开关用 bool，默认 false 要与「未填写」区分（见 图 2-5）。

### 形式化 · 图 2-5 可选性与默认值：proto3 没有「字段一定存在」

![没有 optional 的标量：读不到就返回默认值；想区分「没设置」和「设了 0」要显式表达](images/diag_am_optional.png)

**读图结论**：没有 optional 的标量：读不到就返回默认值；想区分「没设置」和「设了 0」要显式表达

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

proto3 的标量没有「未设置」状态：int32 / int64 默认 0，string 默认空串，bool 默认 false，enum 默认 0（第一个值）。图中间的例子：写入端没有设置 count，读取端读到 count = 0——分不清「没设置」和「设了 0」。三种显式表达 presence 的方式：message 字段（判空指针，nullptr 即未设置）、optional 关键字（proto3 optional，生成 has_xxx()）、oneof（多选一，自带 case 判别）。repeated 没有 presence：空列表就是默认值，不能区分「没传」和「传了空」。仓库做法：配置类消息用 optional 前缀，例如 `optional bool supports_navigation`——未设置时按「启用」处理，显式 false 才表示关闭；运行时消息不用 optional，避免每个字段多一个存在位。选 optional 还是普通标量，判断依据是「默认值是否有语义」：业务上 0 有意义的字段（速度 0、坐标 0）必须用 optional 或 message 包装；配置类消息对默认值敏感，运行时消息追求紧凑。

### 例子 · 单位约定

| 量 | 单位 | 示例 |
|---|---|---|
| 长度 | 米 | 位姿平移 |
| 角度 | 弧度 | 朝向、俯仰 |
| 时间 | 秒 + 纳秒 | 时间戳 |
| 速度 | 米每秒、弧度每秒 | `Twist` |

> 单位写进字段注释：单位不一致是最难定位的错误之一——数值看起来合理，量级却差一千倍。

跨模块协作时，毫米与米的混用是经典事故。约定是：所有接口字段一律使用国际单位制。

### 验证 · 动图 2-6 动图：改字段的五种结局，只增不改才兼容

![线上兼容看的是字段编号与 wire type，不是源码里改没改；判断标准只有两条：编号不动、wire type 不动](images/gif_am_compat.gif)

**读图结论**：线上兼容看的是字段编号与 wire type，不是源码里改没改；判断标准只有两条：编号不动、wire type 不动

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

动图逐行点亮五种改动，每行给出两个判定：旧端读新数据、新端读旧数据。判断标准只有两条：字段编号不动、wire type 不动；单位与语义写进注释，要改就发新字段。更准确的一条：旧版本读到新数据时，能否在不改代码的前提下得到与写入方一致的语义。第一行：新增字段（用新编号）——旧端读新忽略、新端读旧取默认值，双向兼容、新旧可并存。第二行：删除字段并 reserved 编号——兼容，但必须 reserved 防止编号被复用。第三行：复用或删除编号——新旧字段互相误读，A 字段的值被读成 B，是唯一不报错但结果错的变更。第四行：改类型（wire type 变化，如 int32 → sint32、string → bytes 的语义差异）——解析失败或错读，等于重定义。第五行：改单位或语义——能解析（两个 √），但数值错，最隐蔽（数值合法、物理含义已变）。五种典型破坏改动要背下来：复用已删除的编号、int32 改 sint32（zigzag 编码不同）、改单位或坐标系、枚举值删改或复用（旧端把未知值当默认分支）、string 与 bytes 互换（线类型相同但 UTF-8 校验与工具 JSON 行为不同）。正确做法：新增字段、保留编号、旧字段标 deprecated，注释写明单位与坐标系；旧端遇到未知枚举值会得到默认值，若默认值语义危险，要在代码里显式处理未知分支。

---

### 小结 · 第 2 章复盘：消息模型与版本演进

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 旧版本能读新数据 | 只增不改 + 字段编号不复用 | 按兼容性矩阵逐项判定 |
| 单条消息开销可控 | 按量级选择整数 / 定长 / 文本类型 | 图 2-1 / 动图 2-2 字节账本核算 |

**常见误解**

- × 以为改字段名不影响兼容
- × 把 proto3 默认 0 当成「未设置」

**验证判据**

- ✓ 用图 2-1 估算一条消息的字节数
- ✓ 按图 2-3 检查字段编号区间
- ✓ 用动图 2-6 判断一次改动是否兼容

**本章总结**

版本演进的第一原则是兼容：字段编号是契约，类型与 presence 决定语义边界。

**遗留问题与待确认**

- 线上字节数随 payload 规模变化，图 2-1 是典型值而非固定值

**下一章**：[第 3 章 338 个定义怎样组织成一套体系？](#第-3-章-338-个定义怎样组织成一套体系)

---

## 第 3 章 338 个定义怎样组织成一套体系？

*五类目录、依赖单向、一次生成、三层命名一致*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 338 个定义怎样组织成一套体系？ |
| 学习目标 | 01. 说明五个目录的职责与依赖方向<br>02. 沿生成链追踪一份定义到 C++ / Python<br>03. 按分组成熟度安排联调顺序 |
| 前置知识 | 第 1–2 章目录与编码；protoc 与 NAMESPACE 基础 |
| 核心概念 | 五类目录 · 单向依赖 · 生成链 · 三层命名 · 演进治理 |
| 机制 | 目录按交互形态分五类，依赖只向下；一份 .proto 经 protoc 一次生成，C++ 包名、路径与命名空间保持一致。 |
| 案例 | 图 3-2 画出架构与依赖方向，表「演进治理」给出 rpcs 对外接口的更高变更成本。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉✓ 形式化○ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

消息包按域组织，生成流程与两层类型的分工固定。这决定了新增一个消息时应该动哪些文件、不该动哪些文件。本章三张图：五个目录与依赖方向（图 3-1）、一份定义的生成链与两层表示（图 3-2）、分组成熟度与联调顺序（图 3-3），再用一张表给出演进治理规则。

### 问题 · 图 3-1 五个目录，五种交互；依赖只朝一个方向

![目录名 = package = C++ 命名空间，三层必须一致](images/diag_am_dirs.png)

**读图结论**：目录名 = package = C++ 命名空间，三层必须一致

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

左列五个目录各有分工：msgs/ 295 文件（单向数据：320 message、50 enum）；srvs/ 18 文件（请求 / 响应体，0 个 service 语句）；actions/ 1 文件（13 个动作：目标 / 反馈 / 结果）；task/ 13 文件（业务任务定义：48 message、23 enum）；rpcs/ 11 文件（对外 gRPC：10 service、74 rpc）。右上命名三层必须一致：目录 msgs/nav_msgs/ = package automsgs.msgs.nav_msgs = C++ 类型 automsgs::msgs::nav_msgs；不一致的典型表现是编译通过但链接失败，或运行时找不到类型注册。右下依赖只朝一个方向：业务域、驱动、机械臂与桥接 bridge 依赖 automsgs 定义，automsgs 定义只依赖 protobuf 运行时；消息定义不依赖任何业务域，也不依赖 autolink——这是它能成为公共契约的前提。工程含义：新增消息不改通信层，通信层只认通道；桥接（如 Foxglove）依赖消息定义与外部协议；把业务结构放进 automsgs 会破坏这条单向依赖。

### 直觉 · 图 3-2 Automsgs 架构：五类目录、两层表示、一条生成链

![消息定义不依赖任何业务域，这是它成为公共契约的前提；类型定义归消息体系，通道与传输归通信层](images/diag_automsgs_arch.png)

**读图结论**：消息定义不依赖任何业务域，这是它成为公共契约的前提；类型定义归消息体系，通道与传输归通信层

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

Automsgs 的架构可以按三层理解。定义层是五类目录：四类交互定义 msgs/（单向数据：位姿、点云、代价地图）、srvs/（一问一答：查询、切换）、actions/（长任务：导航到点）、rpcs/（跨进程接口：云端命令），加 task/（业务任务定义）；前三类是域内交互，rpcs 对外，分开定义避免把内部结构直接暴露成外部 API。生成层是 C++ / Python 类型与描述符集：每次构建由 protoc 生成并覆盖，绝不手改；生成头文件是业务代码唯一的引用入口，目录名、protobuf package 与 C++ 命名空间三层必须一致——目录 msgs/nav_msgs/ 对应 package automsgs.msgs.nav_msgs 与 C++ 类型 automsgs::msgs::nav_msgs。同时存在两层类型：跨进程传输用 protobuf 消息类，变换域（autonomy/transform/geometry_msgs）用原生结构体，因为位姿运算在控制周期内反复调用，原生结构体可以避免 protobuf 对象开销累积。使用层的依赖是单向的：业务域依赖消息定义，桥接依赖消息定义与外部协议，通信层 Autolink 负责通道与传输——消息定义只依赖 protobuf 运行时，新增消息不需要改通信层。

### 例子 · 图 3-3 四层分组的成熟度与联调顺序

![几何与基础先行，可视化最后](images/fig_msgs_survey.png)

**读图结论**：几何与基础先行，可视化最后

*图源：docs/source/14_Commsgs/images/fig_msgs_survey.png*

分组按成熟度分四层：高——几何、基础、传感（主体完整，日常使用无碍）；中——导航、规划、视觉（常用字段完整，边缘字段待补）；低——可视化标记（部分转换未实现）；低——车辆、点云适配（仅有定义，尚未接入）。联调顺序沿着成熟度走：几何与基础 → 传感 → 导航与规划 → 视觉 → 可视化。工程含义：涉及低成熟度分组时，先确认对应转换是否存在，再排联调计划；不要把一个还没接入的视觉消息当作阻塞项。

### 边界 · 演进治理

| 规则 | 执行方式 |
|---|---|
| 编号不复用 | 删除字段写 `reserved` |
| 语义变更靠新字段 | 评审时检查（无法自动检查） |
| 对外接口与内部分离 | 目录与头文件边界 |

> 对外接口指 rpcs/：变更成本高于内部消息，因为外部系统升级不由本仓库控制。

对外契约的纪律：加字段兼容，改语义不兼容。内部消息不要放进对外头文件，否则内部改动会变成对外破坏性变更。

---

### 小结 · 第 3 章复盘：消息体系架构

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 定义可一次生成 | 单向依赖 + 统一生成链 | 检查生成头文件与 Python 绑定 |
| 对外接口变更可控 | rpcs 独立目录与演进治理 | 按治理表评审变更影响 |

**常见误解**

- × 把业务 task 混进 msgs 交互目录
- × 让下游消息反向引用上游目录，破坏单向依赖

**验证判据**

- ✓ 任选一个类型，沿目录 → package → 命名空间核对一致
- ✓ 按图 3-3 排出本项目的联调顺序
- ✓ 对照治理表检查一次接口变更

**本章总结**

架构的价值在边界：目录决定归属，依赖单向决定可生成，三层命名一致决定可定位。

**遗留问题与待确认**

- 新增分组的审批流程由团队自定，待确认

**下一章**：[第 4 章 几何、基础、可视化消息为何能复用？](#第-4-章-几何基础可视化消息为何能复用)

---

## 第 4 章 几何、基础、可视化消息为何能复用？

*三组共 96 个 proto 文件：底层类型描述数，Header 带上时间与坐标系，repeated 变成数组*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 几何、基础、可视化消息为何能复用？ |
| 学习目标 | 01. 说出三组核心消息的职责与组合方式<br>02. 拼出 Pose / Transform / Twist 的嵌套<br>03. 识别四个编译能过但数值不对的误用 |
| 前置知识 | 第 2 章消息模型；三维位姿与四元数基础 |
| 核心概念 | geometry_msgs · std_msgs · visualization_msgs · 四元数 · Header |
| 机制 | 底层类型只描述数，组合 Header 才带时间与坐标系，组合 repeated 才成为数组；三组是几乎所有其他消息的积木。 |
| 案例 | 图 4-2 展示 Point / Quaternion / Vector3 如何长成 Pose / Transform / Twist，图 4-3 列出四个高频误用。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

三组共 96 个 proto 文件。理解它们的组合方式，比背字段表更重要：底层类型只描述数，加一层 Header 才带上时间与坐标系，再加 repeated 才变成数组。本章三张图：三组核心消息与组合方式（图 4-1）、三套最常用的嵌套（图 4-2）、四个编译能过但数值不对的误用（图 4-3）。

### 问题 · 图 4-1 核心三组：几何、基础、可视化

![geometry 32 · std 30 · visualization 34，共 96 个文件；几乎所有其他消息都由它们拼出来](images/diag_am_core_groups.png)

**读图结论**：geometry 32 · std 30 · visualization 34，共 96 个文件；几乎所有其他消息都由它们拼出来

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

三组共 96 个 .proto 文件：geometry_msgs 32、std_msgs 30、visualization_msgs 34，是几乎所有其他消息的构成单元。顶条是 Header 的定义：Header = builtin_interfaces::Time（int32 sec + uint32 nanosec）+ string frame_id，是几何与传感消息的第一字段。geometry_msgs 是位姿与速度的基本块：Point、Vector3、Quaternion、Pose（Point + Quaternion）、PoseStamped（Header + Pose）、Transform（Vector3 + Quaternion）、TransformStamped（Header + child_frame_id + Transform）、Twist（linear + angular 两个 Vector3）、Twist2D（x、y、theta）。std_msgs 是通用容器与头部：Header、Bool、Int32、String、ColorRGBA，另有 builtin_interfaces 提供 Time（sec + nanosec）与 Duration。visualization_msgs 是 RViz 风格的可视化标记：Marker（形状、颜色、位姿 → 自定义绘制）、MarkerArray（批量）、InteractiveMarker（可拖拽，人工干预）；任何无法用标准消息表达的几何都可以用 Marker 描述，但它只能画、不能表达语义，不要用它替代已有标准消息。组合而非继承：Pose = Point + Quaternion；PoseStamped = Header + Pose；Path = Header + PoseStamped[]——protobuf 没有继承，复用靠字段嵌套，每一层只加一个维度。

### 形式化 · 图 4-2 Point、Quaternion、Vector3 如何长成 Pose、Transform、Twist

![protobuf 没有继承，复用靠字段嵌套，每一层只加一个维度](images/fig_core_msgs.png)

**读图结论**：protobuf 没有继承，复用靠字段嵌套，每一层只加一个维度

*图源：docs/source/14_Commsgs/images/fig_core_msgs.png*

protobuf 没有继承，复用靠字段嵌套，每一层只加一个维度。位姿线：`Point` / `Quaternion` → `Pose` → `PoseStamped`（+ `Header`）→ `PoseStampedArray`（+ repeated）→ `nav_msgs/Path`（+ Header）。坐标变换线：`Vector3` / `Quaternion` → `Transform` → `TransformStamped`（+ Header + `child_frame_id`）→ `TransformStampedArray`；`child_frame_id` 只在这一层出现，它描述「变换到哪个坐标系」，不是位姿的一部分。速度线：两个 `Vector3`（linear / angular）→ `Twist`；二维形态 `Twist2D`（x、y、theta）与 Twist 同文件并列，不是嵌套。差速底盘只用 Twist.angular.z，不要把欧拉角填进 angular。三个分组共 96 个文件：geometry 32、std 30、visualization 34。

### 边界 · 图 4-3 核心消息的四个常见误用：编译能过，数值不对

![geometry / std / visualization 三组共 96 个文件，是几乎所有其他消息的构成单元](images/diag_am_core_pitfalls.png)

**读图结论**：geometry / std / visualization 三组共 96 个文件，是几乎所有其他消息的构成单元

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

四张卡，每张给出「错」与「对」。① 四元数没有归一化：错——直接用未归一化的四元数构造 Pose；对——构造前归一化，否则旋转矩阵不正交、旋转计算出现缩放（二维偏航应写 $(0, 0, \sin(\theta/2), \cos(\theta/2))$，写成 $z = \sin(\theta)$、$w = 1$ 是常见错法，模长不为 1）。② 把欧拉角塞进 Twist.angular：错——angular 是 Vector3，单位 rad/s，不是欧拉角；对——差速底盘只用 angular.z，其余填 0；二维场合用 Twist2D 的 theta。③ Header 用处理时刻：错——stamp = 处理完成时间；对——stamp 用采集时刻，否则运动中的观测错位，数据无法与其它观测对齐。④ TransformStamped 漏 child_frame_id：错——只有 Header 与 Transform；对——child_frame_id 描述「变换到哪个坐标系」，只在这一层出现，不是位姿的一部分。共同机制：protobuf 不校验物理含义，单位、坐标系、归一化都要写端自己负责。另外两条常被忽略：用 Marker 替代标准消息会让下游无法解析语义；时间用浮点秒会丢精度（$10^9$ 量级单精度分辨率约 64 秒）。

---

### 小结 · 第 4 章复盘：核心消息类型

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 位姿数值正确 | 底层类型 + Header + 单位与坐标系约定 | 图 4-3 四项误用逐条检查 |
| 消息可被其他类型复用 | Point / Quaternion / Vector3 组合成高层类型 | 图 4-2 嵌套关系核对 |

**常见误解**

- × 四元数未归一化就发给规划
- × 把欧拉角塞进 Twist.angular，混淆角速度与姿态

**验证判据**

- ✓ 画出 Pose 与 TransformStamped 的字段树
- ✓ 检查一次四元数归一化
- ✓ 对照图 4-3 排除四个误用

**本章总结**

核心消息的复用来自组合：理解嵌套与 Header，比背字段表更能避免数值错误。

**遗留问题与待确认**

- 具体字段默认值与边界以生成代码为准，待确认处需查字段表

**下一章**：[第 5 章 世界长什么样：传感器与地图消息怎么选？](#第-5-章-世界长什么样传感器与地图消息怎么选)

---

## 第 5 章 世界长什么样：传感器与地图消息怎么选？

*四个分组 71 个文件承载定位与规划的主要输入；重点在 OccupancyGrid 的几何与编码*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 世界长什么样：传感器与地图消息怎么选？ |
| 学习目标 | 01. 为五类高频传感器找到对应消息类型<br>02. 完成 OccupancyGrid 栅格几何换算<br>03. 说明未知格 -1 的线上编码 |
| 前置知识 | 第 4 章核心类型；二维栅格与坐标系基础 |
| 核心概念 | sensor_msgs · map_msgs · nav_msgs · OccupancyGrid · zigzag 编码 |
| 机制 | 传感器消息携带时间与坐标系，OccupancyGrid 以行优先索引存储栅格；sint32 的 zigzag 让 -1 仍只占一个字节。 |
| 案例 | 图 5-1 列五个高频类型的关键字段与坑；代码页给出栅格几何换算，表「-1 在线上占几个字节」给出编码账本。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

这一组最容易出错的三个细节：占据栅格在哪一组、栅格的几何怎么换算、-1 在线上占几个字节。本章给出四个分组的定位、五个高频传感器类型的关键字段（图 5-1）、OccupancyGrid 的几何与编码（图 5-2），以及栅格换算代码与两张速查表。

### 问题 · 四个分组

| 分组 | 文件数 | 内容 |
|---|---|---|
| `sensor_msgs` | 28 | 相机、激光、点云、IMU、电源与状态 |
| `map_msgs` | 11 | 占据栅格、栅格地图、八叉树、投影地图 |
| `nav_msgs` | 10 | 代价地图、路径、里程计、航线、限速 |
| `vision_msgs` | 22 | 检测、分割、分类、关键点 |

> 四组合计 71 个文件，占 msgs 295 的 24%（约四分之一）。

全套 msgs 共 24 个分组，这四组是定位、规划、感知的主要输入输出类型。

### 形式化 · 图 5-1 传感器消息：五个高频类型的关键字段

![Header 用采集时刻的 stamp 与 frame_id；字段结构与真实字节必须对齐](images/diag_am_sensor.png)

**读图结论**：Header 用采集时刻的 stamp 与 frame_id；字段结构与真实字节必须对齐

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

顶条是共性：Header 的 stamp 用采集时刻、frame_id 写真实坐标系——传感器消息的第一字段。五个高频类型：LaserScan——`angle_min / angle_max`、`angle_increment`、`ranges[]`，角度分辨率决定定位精度；Image——`width / height`、`encoding`、`step`、`data`，encoding 与真实字节不符会花屏且不报错；PointCloud2——`point_step`、`fields[]`、`data`，必须按 fields[] 里每项的 offset / datatype 解析，不能假定 x、y、z 紧挨着，有序 / 无序还影响遍历方式；CameraInfo——`k[]` / `d[]`、`width / height`，深度反投影必需；Imu——`angular_velocity`、`linear_acceleration`、`covariance`，协方差全零会让滤波器失去权重依据。三个高频坑：encoding 与 step 不符（花屏不报错）；point_cloud2 假定 x/y/z 紧挨着（读到错位数据）；Imu 协方差全零（滤波器不再信任该观测）。

### 形式化 · 图 5-2 栅格几何、线上编码与四个分组的归属

![OccupancyGrid 属于 map_msgs，不在 nav_msgs——按名字找会落空](images/fig_map_grid_wire.png)

**读图结论**：OccupancyGrid 属于 map_msgs，不在 nav_msgs——按名字找会落空

*图源：docs/source/14_Commsgs/images/fig_map_grid_wire.png*

OccupancyGrid 属于 `map_msgs`，不在 `nav_msgs`——按名字找会落空。几何三件套：原点 `origin`、每格边长 `r`（resolution）与宽高 width/height；世界坐标到栅格的换算是 $x_g = \lfloor (x - x_0) / r \rfloor$、$y_g = \lfloor (y - y_0) / r \rfloor$，索引 $\mathrm{idx} = y \cdot \mathrm{width} + x$（行优先，从 origin 起算）。r 与 origin 任一写错，整张图就会平移或缩放——规划看到的「墙」随之移位。数值放在 `repeated sint32 data` 而不是 bytes：未知 = -1 经 zigzag 编成 0x01（1 字节）、自由 = 0 编成 0x00（1 字节）、占用 = 100 编成 0xC8 0x01（2 字节），与 ROS 的 int8[] 同宽。四个分组的分工：sensor_msgs 28 文件管传感、map_msgs 11 文件管栅格与八叉树、nav_msgs 10 文件管 path/odometry/costmap/route、vision_msgs 22 文件管检测语义。合计 71 个文件，占 msgs 295 的 24%（约四分之一），全套共 24 个分组。容易找错的两处：`OccupancyGrid` 与 `OccupancyGridUpdate` 都在 map_msgs；数据字段是 repeated sint32，不是 bytes。定义位置在 `map_msgs/occupancy_grid.proto`：header 带时间与坐标系，info（MapMetaData）带分辨率、宽高、原点、加载时间，data 是 repeated sint32。语义区分：占据栅格是「测出来的世界」，代价地图（costmap）是「规划算出来的通行成本」；nav_msgs 里放的是 costmap、path、odometry、route、speed_limit 与 voxel_grid，两者都用栅格但语义不同，不能混用。

### 形式化 · 栅格几何换算

~~~text
x_g = floor((x - x0) / r)
y_g = floor((y - y0) / r)
idx = y_g * W + x_g

# MapMetaData 五个字段
resolution     每格多少米
width / height 列数 / 行数
origin         左下角（第 0 行第 0 列）在 map 系下的位姿
map_load_time  地图写入时间
~~~

**要点**

- 索引是行优先：先沿 x 走完一行，再换下一行
- origin 是格子的左下角而不是中心；当中心用会偏差半格（0.05 m 分辨率下 2.5 cm）
- 增量更新 OccupancyGridUpdate 的 x/y 是格索引不是米

`OccupancyGridUpdate` 只带一块矩形：`x`/`y` 为左上角格索引，`width`/`height` 为尺寸，`data` 同编码。消费方必须把这块贴回原图，贴错的表现是「地图局部抖动」。

### 边界 · -1 在线上占几个字节

**proto3 没有 int8，data 用 repeated sint32 并 packed**


| 值 | 含义 | 编码 | 字节数 |
|---|---|---|---|
| -1 | 未知 | `0x01` | 1 |
| 0 | 自由 | `0x00` | 1 |
| 100 | 满占用 | `0xC8 0x01` | 2 |

> sint32 先做 zigzag：-1 → 1，所以未知格仍然只占一个字节，与 ROS 的 int8[] 同宽。

换成 int32 后果更糟：负数按 64 位补码编码，一个 -1 要占 10 个字节，整张图体积翻好几倍。

### 边界 · 这一组的失效条件：单位、坐标系、行优先、编码

| 要求或误用 | 后果 |
|---|---|
| `header.frame_id` 一致 | 否则无法与其它观测对齐 |
| `stamp` 用采集时刻 | 用处理时刻会让运动中的观测错位 |
| resolution 单位写成厘米 | 地图放大 100 倍 |
| origin 当格中心用 | 整体偏移半格（0.05 m 分辨率下 2.5 cm） |
| `data` 行列颠倒、按列优先读 | 栅格转置，墙的位置全错 |
| `data` 用 int32 存 -1 | 每格 1 字节变 10 字节，整张图体积翻几倍 |
| 增量更新 x/y 写成米 | 贴到错误的角落 |

这一组错误几乎都源自「单位、坐标系、行优先、编码」四件事。写代码前先确认这四个约定，可以省掉大量联调时间：Header.frame_id 一致、stamp 用采集时刻、resolution 单位是米、origin 是格子的左下角而不是中心、data 行优先（$\mathrm{idx} = y \cdot \mathrm{width} + x$）、data 用 repeated sint32（$-1$ 只占 $1$ 字节，换 int32 要 $10$ 字节）、OccupancyGridUpdate 的 x/y 是格索引不是米（它只带一块矩形，消费方必须把这块贴回原图，贴错的表现是「地图局部抖动」）。

---

### 小结 · 第 5 章复盘：传感器与地图消息

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 规划拿到正确的障碍栅格 | OccupancyGrid + 行优先索引 + zigzag 编码 | 代码页换算与表内字节账本核对 |
| 传感器数据单位与坐标系一致 | sensor_msgs 字段约定与失效条件表 | 表「这一组的失效条件」逐项检查 |

**常见误解**

- × 把 OccupancyGrid 归到 nav_msgs
- × 忽略行优先索引，按列主序读栅格

**验证判据**

- ✓ 写出 LaserScan / Image / PointCloud2 的关键字段
- ✓ 用代码页换算一次栅格坐标
- ✓ 核对 -1 的字节数与 ROS int8[] 宽度

**本章总结**

感知输入不是「一张图」：类型、时间、坐标系与编码四者对齐，栅格才对得上世界。

**遗留问题与待确认**

- 四个分组的完整字段清单需查 fields/ 文档，待确认项以源码为准

**下一章**：[第 6 章 一次导航穿过哪些消息？](#第-6-章-一次导航穿过哪些消息)

---

## 第 6 章 一次导航穿过哪些消息？

*从目标到路径、里程计、动作与错误码：按一次导航的生命周期组织*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 一次导航穿过哪些消息？ |
| 学习目标 | 01. 看懂动作的三段式 goal / feedback / result / cancel<br>02. 画出一次导航的四个消息节点<br>03. 正确使用 Id 字段与错误码分段 |
| 前置知识 | 第 4–5 章核心与传感器消息；动作概念 |
| 核心概念 | 13 个动作 · 导航链四消息 · Id 字段 · StatusCode · 动作三段式 |
| 机制 | 任务下发目标，规划产出路径，控制消费路径；动作把过程拆成目标、反馈、结果与取消四段。 |
| 案例 | 图 6-2 展示目标、路径、控制与结果四个节点，三张表分别给出分组归属、Id 字段与错误码分段。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

规划产出路径，控制消费路径，任务下发目标。本章按「一次导航穿过哪些消息」组织：动作的三段式与 13 个动作（图 6-1）、一次导航的五个节点与四条消息（图 6-2），再用三张表给出分组归属、Id 字段与错误码。

### 问题 · 分组归属

| 位置 | 文件数 | 内容 |
|---|---|---|
| `nav_msgs` | 10 | path、odometry、costmap、route、speed_limit、voxel_grid 等 |
| `trajectory_msgs` | 4 | 轨迹点与关节轨迹 |
| `control_msgs` | 27 | 控制器状态与接口 |
| `status_msgs` | 1 | 全栈统一的 `StatusCode` |
| `actions/nav_actions.proto` | 1 文件 13 动作 | 导航与运动原语 |

> 早前文档写的 planning_msgs 与 error_code 两个分组并不存在。

`status_msgs` 只有一个文件，却是所有动作 `Result` 的公共依赖。

### 形式化 · 图 6-1 动作：一次目标，多次反馈，一个结果

![Goal 只发一次，Feedback 持续推送，Result 只带错误码与文字；插件 id 在 FollowPath / ComputePath 的 Goal](images/diag_am_action.png)

**读图结论**：Goal 只发一次，Feedback 持续推送，Result 只带错误码与文字；插件 id 在 FollowPath / ComputePath 的 Goal

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

动作是长任务的三段式：Goal 只发一次（以 NavigateToPoseAction 为例：pose、behavior_tree），Feedback 由服务端持续推多次（current_pose、navigation_time、estimated_time_remaining、number_of_recoveries、distance_remaining；多点版本 NavigateThroughPosesAction 多一个 number_of_poses_remaining——剩余段数只在 Feedback 里，Result 里没有，想记录「走到第几个点」必须订阅 Feedback）；Result 在结束时只写一次，内容只有 error_code 与 error_msg；客户端可随时发 cancel 取消。插件 id 不在 NavigateToPose 的 Goal 里：planner_id 在 ComputePathToPoseAction.Goal，controller_id / goal_checker_id / progress_checker_id 在 FollowPathAction.Goal——名字里含 id 的字段交给插件工厂，同一进程里可换实现做对比实验。13 个动作（nav_actions.proto）分四类：规划与控制 5（ComputePathToPose、ComputePathThroughPoses、SmoothPath、FollowPath、FollowWaypoints）、导航入口 2（NavigateToPose、NavigateThroughPoses）、运动原语 4（Spin、BackUp、DriveOnHeading、Wait）、其它 2（AssistedTeleop、DummyBehavior）。两条入口的差别在于是否走行为树：NavigateToPose 走整棵行为树（含恢复），FollowPath 只跟着一条已有路径跑、没有规划与恢复——调算法用后者更可控，产品运行时用前者。实现上动作走 channel：目标 `<action_name>`、反馈 `<action_name>/feedback>`、结果 `<action_name>/result>`。反馈通道队列有限：高负载下中间帧会被丢弃——显示进度可以，精确计数要在服务端累加或读 Result。

### 形式化 · 图 6-2 目标、路径、控制与结果，及 13 个动作的分类

![一次导航串起五个节点与四条消息；13 个动作按用途分成四类](images/fig_nav_msg_chain.png)

**读图结论**：一次导航串起五个节点与四条消息；13 个动作按用途分成四类

*图源：docs/source/14_Commsgs/images/fig_nav_msg_chain.png*

一次导航串起五个节点与四条消息：Goal（pose、behavior_tree）→ Planning（planner_id、start）→ Path（header、poses[]）→ Control（controller_id、goal_checker_id）→ Result（error_code、error_msg）。Feedback 这条流不在 Result 里：current_pose、navigation_time、estimated_time_remaining、number_of_recoveries、distance_remaining，多点版本多一个 number_of_poses_remaining——结果只有错误码，没有「走到第几个点」。13 个 action 按用途分四类：规划与控制（ComputePathToPose、ComputePathThroughPoses、SmoothPath、FollowPath、FollowWaypoints）、导航入口（NavigateToPose、NavigateThroughPoses）、运动原语（Spin、BackUp、DriveOnHeading、Wait）、其它（AssistedTeleop、DummyBehavior）。动作本身不带 topic 名：名字里含 id 的字段交给插件工厂，同一进程里可换实现做对比实验。

### 形式化 · Id 字段是给工厂的

**FollowPathAction.Goal 四字段**


| 字段 | 作用 | 留空时 |
|---|---|---|
| `path` | 要跟踪的路径 | 直接失败 |
| `controller_id` | 选控制器插件 | 用默认控制器 |
| `goal_checker_id` | 选到达判定 | 用默认检查器 |
| `progress_checker_id` | 选进度判定 | 用默认检查器 |

> 后三个是「同一次运行里换实现做对比实验」的入口；它们只是字符串，选不到插件时的行为由工厂决定。

插件 id 只出现在需要选实现的 Goal 里：FollowPathAction.Goal 有 path、controller_id、goal_checker_id、progress_checker_id 四个字段；ComputePathToPoseAction.Goal 有 planner_id；NavigateToPoseAction.Goal 只有 pose 与 behavior_tree，没有插件 id。工厂不会在 Goal 里校验插件是否存在；插件名错误的表现通常是启动时报错或回退到默认实现。

### 边界 · 路径、里程计与错误码

| 项 | 关键字段 / 取值 | 陷阱 |
|---|---|---|
| `Path` | `header` + `repeated PoseStamped` | 空数组是合法值，不代表有效路径 |
| `Odometry` | `header`、`child_frame_id`、`pose`、`twist` | child_frame_id 缺失会让变换链断裂 |
| `Costmap` | 元数据 + 代价数据 | 与占据栅格语义不同 |
| `StatusCode` | 0 成功；2–9 通用；100–105 导航；6000+ 内部细码 | 6000+ 只进 StatusPb，不进动作 Result |

> 导航错误码例子：NAVIGATION_NO_PATH(104)、NAVIGATION_BUSY(105)。动作 Result 只放 0–2099 这一段。

同步问答类服务适合「快速判断」（如路径有效性），不要用它做长计算——它会阻塞调用方线程。 常见误判对照：从 Result 里找剩余段数永远拿不到（在 Feedback）；空 Path 是合法值但下游会跟着零点的路径原地不动；忽略 child_frame_id 会让位姿与地图错位；用 FollowPath 期待自动恢复会失望（没有恢复逻辑）；把 Costmap 当占据栅格会让通行判断依据错、可能穿墙。

---

### 小结 · 第 6 章复盘：导航与规划消息

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 任务过程可反馈可取消 | 动作 goal / feedback / result / cancel | 图 6-1 时序核对 |
| 失败原因可编码 | StatusCode 分段 + 动作 Result 范围 | 表「路径、里程计与错误码」核对 |

**常见误解**

- × 以为存在 planning_msgs 与 error_code 两个分组
- × 把动作 Result 错误码与全局错误码混用

**验证判据**

- ✓ 画出一次导航的四条消息
- ✓ 从图 6-1 说出 13 个动作的四类
- ✓ 按表核对一个错误码所在区间

**本章总结**

导航消息的核心不是类型数量，而是动作时序与错误码边界；路径、里程计与结果各有其位。

**遗留问题与待确认**

- 字段级的动态参数与扩展动作以仓库最新 proto 为准，待确认

**下一章**：[第 7 章 四类定义各自该用在哪？](#第-7-章-四类定义各自该用在哪)

---

## 第 7 章 四类定义各自该用在哪？

*四类定义的差别不在写法，而在谁承载它、能表达什么语义*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 四类定义各自该用在哪？ |
| 学习目标 | 01. 为 msgs / srvs / actions / rpcs 选择正确入口<br>02. 写出一次通道读写<br>03. 按 list → info → hz → echo 四问排查 |
| 前置知识 | 第 1–6 章的消息类型、第 7 章前需了解 Autolink 通道 |
| 核心概念 | 四类入口 · 语义对照 · 读写通道 · 四问排查 · 常见坑 |
| 机制 | 按交互形态选载体的：单向数据用 msgs，问答用 srvs，长任务用 actions，跨端到端接口用 rpcs。 |
| 案例 | 图 7-1 汇总四类定义的代码入口与常见坑，图 7-3 给出四问排查链。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

本章给出每类定义的真实代码入口与最常见的坑（图 7-1），四类定义与语义的对照（图 7-2），一段读写通道的代码，以及出问题时从外到内的四问排查链（图 7-3）。

### 问题 · 图 7-1 四类入口与各自的坑：先认语义，再写代码

![四类定义的入口都从 Node 创建；坑的共同点是「不报错，但行为不对」](images/diag_am_entries.png)

**读图结论**：四类定义的入口都从 Node 创建；坑的共同点是「不报错，但行为不对」

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

四类定义的入口都从 Node 创建，坑的共同点是「不报错，但行为不对」。msgs（单向、无应答）：入口 `CreateWriter<T>(name)` / `CreateReader<T>(name, cb)`（另有 ReaderConfig / RoleAttributes 重载，控制队列深度或 QoS 时用）；坑——类型不一致不报错，通道照样连上，收到的是解析失败或字段错位，查 `autolink channel info` 的 msgtype。srvs（一问一答、同步）：入口 `CreateService<Req,Res>(name, handler)` / `CreateClient<Req,Res>(name)`；坑——服务名写错 = 永远超时，不立即报错；默认 local 后端不做跨机发现；适合快速判断（如路径有效性），不要用它做长计算，会阻塞调用方线程。actions（目标 + 反馈 + 结果）：入口 `CreateClient<NavigateAction>(name)` 加动作服务端；坑——反馈通道队列有限，高负载会丢中间帧，不能用它精确统计事件次数。rpcs（跨网络、对外契约）：入口是 rpcs/ 生成的 gRPC 桩（gRPC / HTTP2）；坑——外部升级不受本仓库控制：加字段兼容，改语义不兼容，变更成本最高。单一路径选型：跨机 / 云端 → rpcs；域内再判：不要应答 → msgs；要应答 → srvs；要过程可见 → actions。三条引用规则：只引用生成的头文件、不手写重复结构；命名空间与 package 一致（否则链接失败）；不在公共头里暴露内部消息（否则内部字段变化会变成对外破坏性变更）。

### 形式化 · 图 7-2 四类定义、代码入口与语义

![四类定义四种承载：msgs 走通道、srvs 一问一答、actions 带反馈、rpcs 走 gRPC](images/fig_four_definitions.png)

**读图结论**：四类定义四种承载：msgs 走通道、srvs 一问一答、actions 带反馈、rpcs 走 gRPC

*图源：docs/source/14_Commsgs/images/fig_four_definitions.png*

四类定义对应四种承载方式：msgs 以通道名标识，入口 `CreateWriter<T>` / `CreateReader<T>`，单向无应答；srvs 以服务名标识，入口 `CreateService` / `CreateClient`，一问一答且同步；actions 以动作名标识，由 action client + server 承载，目标 + 多次反馈 + 结果；rpcs 以 gRPC 服务标识，使用生成的桩，面向跨网络对外契约。选错类别时的现象：把长任务写成服务 → 调用方被同步阻塞直到超时；把服务写成通道 → 没有应答语义，调用方不知道是否成功。类型不一致时通道照样能连上（绑定只看通道名，message_type 只是声明），表现是解析失败或字段错位，不报错也不抛异常——用 `autolink channel list -v` 看类型名，`autolink channel info <名>` 比对两端 msgtype，再用 `echo --once` 验证能否解出一帧。

### 边界 · 消息：读写通道

~~~cpp
auto reader = node->CreateReader<automsgs::msgs::nav_msgs::Path>(
    "/plan",
    [](const std::shared_ptr<automsgs::msgs::nav_msgs::Path>& msg) {
      // 处理路径
    });
~~~

**要点**

- `CreateReader` 三个重载：通道名 / `ReaderConfig` / `RoleAttributes`
- 按名字最常用；控制队列深度或 QoS 时用 ReaderConfig
- 绑定只看通道名，message_type 只是声明：类型不一致时不会「收不到」

读端模板参数写错，通道照样连上，收到的是解析失败或字段错位——不报错、不抛异常。判断方法：`autolink channel info <名>` 看两端各自声明的 `msgtype` 是否一致，再看 `autolink channel echo <名> --once` 能否解出一帧。

### 验证 · 图 7-3 出问题先查哪：从外到内四问

![按链路排查：通道名 → 类型名 → 频率 → 字段值；编译错误先查命名三层](images/diag_am_fail.png)

**读图结论**：按链路排查：通道名 → 类型名 → 频率 → 字段值；编译错误先查命名三层

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

症状是收不到数据、字段值不对或编译报找不到类型。按链路从外到内四问：① `autolink channel list -v`——有这条通道吗？没有：查通道名拼写、发布端是否启动。② `autolink channel info <ch>`——两端类型名对得上吗？对不上：include 版本不同、改 .proto 没重编。③ `autolink channel hz <ch>`——有数据吗？没有：发布端回调没跑、读者队列丢帧。④ `autolink channel echo <ch> --once`——字段值对吗？不对：查单位、坐标系、行优先、默认值。每问「是」则向右进入下一问，「否」则向下进入修复。判据顺序：通道在不在 → 类型对不对 → 频率有没有 → 字段值对不对；改单位 / 语义编译能过，最隐蔽。其他常见失败模式：通道有数据但解析失败（两端声明的类型不同，用 channel info 比对 msgtype）；服务调用总是超时（服务名写错或服务端未注册——服务名硬编码在多个地方是常见隐患，应集中定义常量）；动作收不到反馈（feedback 通道没接上，看 feedback 有无频率）；远程调用缺方法（定义改了但没重新生成桩，比对 .proto 与生成文件时间）；反馈帧数比预期少（队列丢弃中间帧，同时刻 hz 与事件计数对比）。

---

### 小结 · 第 7 章复盘：使用指南

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 交互形态匹配 | 四类定义语义对照 | 图 7-1 / 7-2 逐场景核对 |
| 联调可定位 | list -v → info → hz → echo 排查链 | 图 7-3 四问逐项执行 |

**常见误解**

- × 把所有交互都塞进 msgs 通道
- × 只凭编译通过就认为对接成功，跳过 hz 与 echo

**验证判据**

- ✓ 按图 7-1 为四个场景各选一种定义
- ✓ 编译并跑通读写通道代码
- ✓ 按图 7-3 四问排查一个空通道

**本章总结**

选对载体比记住 API 更重要；排查从通道类型与频率开始，再看字段内容。

**遗留问题与待确认**

- 四问之外的性能问题需结合 autolink 工具，待确认

**下一章**：[第 8 章 新增一条消息要做哪几步？](#第-8-章-新增一条消息要做哪几步)

---

## 第 8 章 新增一条消息要做哪几步？

*定归属、写定义、生成与引用、发布与验证；描述符集让 CLI 认识新类型*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 新增一条消息要做哪几步？ |
| 学习目标 | 01. 按五步闭环新增一条消息<br>02. 用三条 Writer API 发布消息<br>03. 带 --descriptor-set 完成 CLI 注册与四问验收 |
| 前置知识 | 第 2–3 章消息模型与架构；第 7 章 Autolink 通道 |
| 核心概念 | 五步闭环 · Writer 三条 API · 描述符集 · ProtobufFactory · DynamicFactory |
| 机制 | 先定归属再写 proto，重新构建生成类型；CLI 通过 protoc 描述符集注册自定义类型，autoviz 用 DynamicFactory 运行时解析。 |
| 案例 | 两段真实终端记录来自 2026-12-21 容器 SpaceHero：先遇到 CLI 注册失败，再带描述符集成功发布并四问验收。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界○ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

前两步只动 proto，第三步才是业务代码。本章给出完整流程和验证方法：三步与三条发布 API（图 8-1，只动 proto 的部分）、写定义的完整示例、五步闭环与兼容性判定（动图 8-2，完整闭环）、发布代码、2026-12-21 容器内的两段真实终端记录，以及描述符集背后发生了什么（图 8-3）。验证统一走四问：list -v → info → hz → echo --once。

### 问题 · 图 8-1 三步与三条发布 API

![新增一条消息只有三步；三条发布 API 参数类型不同，混用编译不过](images/fig_new_message.png)

**读图结论**：新增一条消息只有三步；三条发布 API 参数类型不同，混用编译不过

*图源：docs/source/14_Commsgs/images/fig_new_message.png（图内 AcquireMessage 为旧写法，应为 Loan()；验证按四问）*

新增一条消息只有三步：定归属（选分组目录，`package` 决定 C++ 命名空间）→ 写定义（字段编号、单位注释、Header）→ 生成与引用（重新构建生成头文件，业务代码 `CreateWriter<T>`）。三条发布 API 的参数类型各不相同，混用会编译失败：`Write(const MessageT&)` 拷贝一次；`Write(const shared_ptr<MessageT>&)` 不复制对象；`Publish(LoanedMessage<T>&&)` 零拷贝，必须先 `Loan()` 拿到 `LoanedMessage<T>` 填好，再 `Publish(std::move(loan))`。验证四问：通道上有没有（`autolink channel list -v`）、两端类型对不对（`autolink channel info`）、频率对不对（`autolink channel hz`）、内容能否解析（`autolink channel echo --once`）。校正官方图两处旧口径：底部红字写的 AcquireMessage 应为 Loan()（AcquireMessage 返回 shared_ptr，不能传给 Publish）；图内「验证三问」缺 info，本教程统一为四问。

### 问题 · 写定义：一个完整示例

~~~protobuf
syntax = "proto3";
package automsgs.msgs.example_msgs;

import "automsgs/msgs/std_msgs/header.proto";

message ExampleStatus {
  // 时间与坐标系：凡是要对齐的数据都该带
  automsgs.msgs.std_msgs.Header header = 1;
  // 状态码
  uint32 code = 2;
}
~~~

**要点**

- 需要时间/坐标系就用 `Header`
- 编号从 1 开始且不复用，删字段要 `reserved`
- 单位写进注释
- `package` 与目录不一致：编译通过但链接失败

三条约定：自己造 `uint64 stamp_ns` + `string frame_id` 下游不认；`float` 没有单位，读代码的人只能猜。生成 C++ 命名空间来自 `package`：`automsgs::msgs::example_msgs`。

### 直觉 · 动图 8-2 动图：新增一条消息的五步闭环与兼容判定

![只改 .proto 不重编，通道上拿到的还是旧结构；五步走完还要过兼容性判定](images/gif_am_flow.gif)

**读图结论**：只改 .proto 不重编，通道上拿到的还是旧结构；五步走完还要过兼容性判定

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

新增一条消息按五步闭环推进。① 定归属：先搜同名语义是否已存在，再选分组（几何 / 传感 / 导航 / 控制），拿不准时先搜，重复定义代价更高。② 写 proto3：package 与目录一致，字段编号从 1 起，Header 与单位写进注释。③ 重新构建：由 protoc 生成 C++ 头文件，生成物每次构建覆盖，不手改；只改 .proto 不重编，通道上拿到的还是旧结构。④ 引用与发布：业务代码只引用生成头文件，发布走 Writer 的三条发布 API，服务与动作同理。⑤ 线上验证：按四问走一遍——`autolink channel list -v` 看通道与类型名、`autolink channel info` 看两端 msgtype、`autolink channel hz` 看频率、`autolink channel echo --once` 看字段值。流程走到最后有一个兼容性判定：改动只增不改（新增字段用新编号、新增消息 / 服务、旧字段单位与语义不变）就是向后兼容，新旧两端可以并存；复用或删除字段编号、改字段类型（wire type 随之变化）、改单位或语义，就是破坏兼容，必须走版本演进并核对兼容矩阵。

### 形式化 · Writer 的三条发布 API

| API | 参数 | 语义 |
|---|---|---|
| `Write(const MessageT&)` | 消息引用 | 拷贝一次，最省事 |
| `Write(const std::shared_ptr<MessageT>&)` | 共享指针 | 不复制对象 |
| `Publish(LoanedMessage<T>&&)` | 借出的缓冲 | 零拷贝：先 `Loan()` 填好，再 `Publish(std::move(loan))` |

> `AcquireMessage()` 返回 `shared_ptr<MessageT>`，不能传给 Publish；零拷贝只有 Loan() → Publish() 这一条路径。

三条 API 的区别只在缓冲从哪来：`Write(const MessageT&)` 拷贝一次，最常用；`Write(const shared_ptr<MessageT>&)` 直接传共享指针，不复制对象；`Publish(LoanedMessage<T>&&)` 零拷贝，缓冲必须由 `Loan()` 借出——填好 loan 后 `Publish(std::move(loan))`。`AcquireMessage()` 返回的是 `shared_ptr<MessageT>`，与 `LoanedMessage<T>` 是两种类型，不能混用。

### 例子 · 发布一条消息

~~~cpp
auto writer = node->CreateWriter<automsgs::msgs::example_msgs::ExampleStatus>(
    "/example/status");

automsgs::msgs::example_msgs::ExampleStatus msg;
msg.mutable_header()->mutable_stamp()->set_sec(now_sec);
msg.mutable_header()->set_frame_id("map");
msg.set_code(0);
writer->Write(msg);
~~~

**要点**

- 先建 Writer，再填消息，最后 Write
- header 用 mutable_ 链式构造
- frame_id 写真实坐标系名
- 发布后用 `autolink channel hz` 验证

验证按四问走：`autolink channel list -v` 看通道与类型名、`autolink channel info` 看两端 msgtype、`autolink channel hz` 看频率、`autolink channel echo --once` 看一帧内容。

### 例子 · 真实终端记录（一）：CLI 注册不了未内建的类型

~~~bash
# 容器 SpaceHero 内实测（2026-12-21）
B=/workspace/autonomy/build/autonomy
export PATH=$B/bin:$PATH
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
export AUTOLINK_DOMAIN_ID=77

# 1) 直接发自定义类型：CLI 不认识它
autolink channel pub /tutorial/demo '{"pose":{}}' \
  --type automsgs.msgs.geometry_msgs.PoseStamped --times 1
# failed to register type: automsgs.msgs.geometry_msgs.PoseStamped
#   (try --descriptor-set from protoc)

# 2) 把 .proto 编成描述符集（--include_imports 带上 Header/Pose）
INC=$B/automsgs/proto/proto_include
protoc -I $INC --include_imports \
  --descriptor_set_out=/tmp/pose.desc \
  automsgs/msgs/geometry_msgs/pose_stamped.proto
~~~

**要点**

- 报错原文：`failed to register type: automsgs.msgs.geometry_msgs.PoseStamped (try --descriptor-set from protoc)`
- 原因：CLI 是独立进程，编译期没有这个 C++ 类型，只能靠描述符集在运行时注册
- `--include_imports` 不能省：`PoseStamped` 依赖 `Header` 与 `Pose`，漏了注册不全
- 描述符集是二进制 `FileDescriptorSet`，不是 .proto 文本

这一页是 2026-12-21 在容器 SpaceHero 里实测的两步。第一步故意不带 --descriptor-set，直接让 autolink channel pub 发 automsgs.msgs.geometry_msgs.PoseStamped，进程立刻报 failed to register type: automsgs.msgs.geometry_msgs.PoseStamped (try --descriptor-set from protoc) 并退出。原因在源码里很直白：PoseStamped 是标准消息，但 CLI 是独立进程，编译期没有编译进这个 C++ 类型，CmdPub 只能按 --type 字符串去 ProtobufFactory 里找一个可生成的消息对象，找不到就失败。第二步用 protoc 把 pose_stamped.proto 编成二进制 FileDescriptorSet 存到 /tmp/pose.desc，-I 指向构建产物里的 proto_include，--include_imports 把 Header 与 Pose 这些被 import 的文件一并打进去，否则注册时依赖类型会缺。

### 验证 · 真实终端记录（二）：带描述符集发布，再看 list -v / info / hz / echo

~~~bash
# 4) 带描述符集发布：20 Hz × 200 帧（后台）
autolink channel pub /tutorial/demo "$JSON" \
  --type automsgs.msgs.geometry_msgs.PoseStamped \
  --descriptor-set /tmp/pose.desc --rate 20 --times 200 &

# 5) 四问：list -v → info → hz → echo --once
$ autolink channel list -v | grep tutorial
/tutorial/demo [automsgs.msgs.geometry_msgs.PoseStamped]
$ autolink channel info /tutorial/demo
  Publishers (1): nodename autolink_cli_pub
    msgtype automsgs.msgs.geometry_msgs.PoseStamped
  Subscribers (0)
$ autolink channel hz /tutorial/demo -w 2
average rate: 19.940 / 19.991 / 19.918
$ autolink channel echo /tutorial/demo --once
message type: automsgs.msgs.geometry_msgs.PoseStamped
header { frame_id: "map" }
pose { position { x: 1.5 y: 2.5 } orientation { w: 1 } }
~~~

**要点**

- 同一条命令加上 `--descriptor-set` 就通过：类型注册成功，消息按 proto 定义序列化
- `list -v` 方括号里是完整类型名；`info` 两端 msgtype 一致；`echo` 按 proto 字段名解出 `header` / `pose`
- `hz` 实测 19.940 / 19.991 / 19.918 Hz（目标 20 Hz），与 `--rate 20` 吻合
- 零值字段（`z=0`）不打印是 protobuf 文本格式的默认行为，不是字段丢失

带上 --descriptor-set 后同一条命令成功：20 Hz 发 200 帧，10 秒后自动退出。观察端在同一个域 77 下按四问验证：autolink channel list -v 列出 /tutorial/demo [automsgs.msgs.geometry_msgs.PoseStamped]，说明类型名注册正确；autolink channel info /tutorial/demo 显示 Publishers (1) nodename autolink_cli_pub、msgtype automsgs.msgs.geometry_msgs.PoseStamped、Subscribers (0)，两端类型一致；autolink channel hz /tutorial/demo -w 2 实测 average rate 19.940 / 19.991 / 19.918 Hz，与 --rate 20 的目标一致；autolink channel echo /tutorial/demo --once 按 proto 定义解出 header { frame_id: "map" } 与 pose { position { x: 1.5 y: 2.5 } orientation { w: 1 } }，其中 z=0 与未设置的字段被省略。这四条命令就是「新增或改动消息后，线上验证」的最小闭环。

### 验证 · 图 8-3 运行时认识新类型：CLI 走 ProtobufFactory，autoviz 走 DynamicFactory

![业务代码编译期已知类型，直接 include 生成头文件；CLI / 录制 / 回放 / autoviz 在运行期按类型名建消息](images/diag_am_descriptor.png)

**读图结论**：业务代码编译期已知类型，直接 include 生成头文件；CLI / 录制 / 回放 / autoviz 在运行期按类型名建消息

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

业务代码编译期已知类型，直接 include 生成头文件再到 CreateWriter<T>；CLI、录制、回放、可视化在运行期才拿到类型名，需要描述符才能按类型名建消息。描述符集就是 .proto 编译出的「类型说明书」。五步流程：① .proto 源（字段编号与类型）→ ② protoc，带 `--descriptor_set_out` 与 `--include_imports` → ③ 得到二进制 FileDescriptorSet（*.pb 类型说明书）→ ④ CLI 启动时用 `--descriptor-set` 读入并注册到 ProtobufFactory → ⑤ `GenerateMessageByType` 按类型名建消息，echo 按字段名解出字段。autoviz 走另一条路：先查 DescriptorPool::generated_pool()，未命中回退 DynamicFactory（AUTOMSGS_DESCRIPTOR_PATH 或 install/share/automsgs/protos 自加载）。没带 --descriptor-set 的表现：failed to register type: ... (try --descriptor-set from protoc)。带了以后（2026-12-21 容器 SpaceHero 域 77 实测）：list -v 显示 /tutorial/demo [automsgs.msgs.geometry_msgs.PoseStamped]，echo 解出 header / pose，hz 19.918（--rate 20）。源码落点：protobuf_factory.cpp:27（ProtobufFactory 内部 new 了一个 DescriptorPool）、proto_json.cpp:59（RegisterDescriptorSetFile 把文件 ParseFromIstream 成 FileDescriptorSet，再逐文件 RegisterMessage）；业务侧对照 planner_autolink_actions.cpp:192-210 的 CreateWriter<automsgs::msgs::nav_msgs::Path>(kPlanTopicName) 与 planner_server.hpp:41 的 #include <automsgs/msgs/nav_msgs/path.pb.h>，生成头安装在 install/autonomy/include/automsgs/msgs/geometry_msgs/（含 details/ 子目录）。一句话分工：编译期已知类型走生成头文件，运行时才知道类型走描述符集。

---

### 小结 · 第 8 章复盘：新增消息实战

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 自定义类型可在通道运行 | proto3 定义 + 重新构建 + 描述符集注册 | 真实终端记录与四问验收 |
| 零拷贝发布 | Loan() → Publish() 路径 | 对照表「Writer 的三条发布 API」检查 |

**常见误解**

- × 只改 proto 不重编依赖方
- × 把 AcquireMessage() 的 shared_ptr 直接传给 Publish

**验证判据**

- ✓ 复现写定义与发布代码
- ✓ 复现两段真实终端记录
- ✓ 按图 8-1 检查三条发布 API 的选择

**本章总结**

新增消息的闭环是「定义 → 生成 → 发布 → 四问验收」；描述符集是自定义类型进入 CLI 的门票。

**遗留问题与待确认**

- autoviz 通过 DynamicFactory 运行时解析新类型，是否覆盖全部显示项需按类型确认，待确认

**下一章**：[第 9 章 谁在引用 automsgs，怎么配合？](#第-9-章-谁在引用-automsgs怎么配合)

---

## 第 9 章 谁在引用 automsgs，怎么配合？

*5 个 C++ 模块 590 个源文件 include 生成头文件；autosim 走 Python，autolink CLI / bridge 按类型名*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 谁在引用 automsgs，怎么配合？ |
| 学习目标 | 01. 说清五个 C++ 模块与 Python 模块的引用方式<br>02. 沿采集到显示走完一次跨模块链路<br>03. 用四条铁律排查配合问题 |
| 前置知识 | 第 1–8 章；对 autonomy 其余模块有基本认识 |
| 核心概念 | 5 个 C++ 模块 · 590 个源文件 · 类型名契约 · 四条铁律 · 跨模块链路 |
| 机制 | C++ 模块直接 include 生成头文件，Python 用 _pb2 绑定，CLI 与 bridge 按类型名解析；五站之间靠同一类型名对齐。 |
| 案例 | 图 9-2 给出 590 个源文件的分布，图 9-3 与源码节选展示采集、传输、规划、控制、显示五段链路。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

这一章回答最后一个问题：和其他模块怎么配合。automsgs 不单独存在——它定义的类型在 autolink、autonomy 业务域、autoviz、autodriver、automanip、autosim 之间流转。2026-12-21 对 src/autonomy 的 grep 实测：5 个 C++ 模块共 590 个源文件 include <automsgs/...> 生成头文件，其中 autonomy 363、autoviz 147、automanip 42、autodriver 33、automsgs 5；autosim 用 Python 绑定；autolink 的 CLI 与 bridge 按类型名解析（C++ 0 include）。本章五张图（含一段动图）：协作全景（图 9-1）、590 个源文件的真实分布（图 9-2）、一次跨模块链路与源码落点（图 9-3 与动图 9-3）、配合的四条铁律（图 9-4）。

### 问题 · 图 9-1 Automsgs 与周边模块怎么配合：一份定义，到处消费

![5 个 C++ 模块 590 个源文件 include 生成头文件（autonomy 363 · autoviz 147 · automanip 42 · autodriver 33 · automsgs 5）；autosim 用 Python pb2，autolink 的 CLI / bridge 按类型名解析](images/diag_automsgs_integration.png)

**读图结论**：5 个 C++ 模块 590 个源文件 include 生成头文件（autonomy 363 · autoviz 147 · automanip 42 · autodriver 33 · automsgs 5）；autosim 用 Python pb2，autolink 的 CLI / bridge 按类型名解析

*自制图：依据 2026-12-21 对 src/autonomy 的 grep 实测与各模块源码整理*

这张图是配合关系的全景。中间一列自上而下：proto3 定义（唯一定义源）→ protoc 生成（C++ 头文件、Python pb2、描述符集、DynamicFactory）→ 运行时按类型名解析（ProtobufFactory 注册与生成、autoviz 的 DynamicFactory::New）。左列是依赖方：autonomy 业务域 363 个文件（task 82、control 56、map 51、bridge 44、localization 39、planning 29、perception 28、transform 16、其余 18）、autodriver 33 个、automanip 42 个，它们 include 生成头文件。右列是消费方：autolink 的通道 / CLI / bridge、autoviz 147 个文件、autosim 的 Python pb2、以及 recorder / replay。底部那句铁律是全图的前提：通道名只是名字，msgtype 才是契约；目录、package、C++ 命名空间三层必须一致；改 .proto 必须重编依赖方。

### 形式化 · 图 9-2 谁在用它：5 个 C++ 模块、590 个源文件 include 生成头文件

![autonomy 363 · autoviz 147 · automanip 42 · autodriver 33 · automsgs 5](images/diag_am_dist.png)

**读图结论**：autonomy 363 · autoviz 147 · automanip 42 · autodriver 33 · automsgs 5

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

统计口径：对 src/autonomy 执行 `grep -rl '#include <automsgs/' --include=*.cpp --include=*.hpp --include=*.h .`（2026-12-21 实测），5 个 C++ 模块共 590 个源文件 include 生成头文件。按模块：autonomy 363、autoviz 147、automanip 42、autodriver 33、automsgs 自身 5。autonomy 363 的内部构成：task 82、control 56、map 51、bridge 44、localization 39、planning 29、perception 28、transform 16、system 6、sensor 6、common 5、audio 1（其余 18）。Top include 的类型分组：geometry_msgs 836 次、sensor_msgs 268、nav_msgs 137、builtin_interfaces 103、visualization_msgs 70、map_msgs 57、std_msgs 43、status_msgs 25、vehicle_msgs 23、vision_msgs 13、trajectory_msgs 12、moveit_msgs 10、diagnostic_msgs 8、shape_msgs 4、control_msgs 3。不在 C++ grep 口径内的两类使用方：autosim 用 Python 的 _pb2 绑定（laser_scan_pb2、imu_pb2、image_pb2、camera_info_pb2、range_pb2）；autolink 的 CLI 与 bridge 按类型名字符串解析（cmd_channel.cpp 的 --type 与 --descriptor-set，foxglove_adapt.cpp 按类型名映射 Foxglove schema），autolink C++ 源码 0 include、autosim C++ 源码 0 include。这组数字的用法：它告诉你改一个高频分组（geometry_msgs、sensor_msgs、nav_msgs）会波及多少文件，以及为什么改 .proto 必须重编依赖方。

### 形式化 · 图 9-3 一次跨模块配合：类型一路不变，从采集到显示

![autosim / 驱动采集 → autolink 传输 → planning 读地图写路径 → control 写速度与里程计 → autoviz 显示](images/diag_am_chain.png)

**读图结论**：autosim / 驱动采集 → autolink 传输 → planning 读地图写路径 → control 写速度与里程计 → autoviz 显示

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

同一份 .proto 生成的 C++ / Python 类型——类型一路不变，从采集到显示。五段链路，每段给出模块、类型与源码落点：采集——autosim 与驱动（chassis_manager）产出 sensor_msgs::LaserScan、Imu 与 nav_msgs::Odometry，autosim 用 Python pb2；传输——autolink 的 channel pub / echo / hz 与 --descriptor-set，按类型名序列化，--type 决定 msgtype；规划——planning 读 map_msgs::OccupancyGrid，写 nav_msgs::Path 到 /plan，落点 planner_autolink_actions.cpp:192；控制——control 写 geometry_msgs::TwistStamped 到 /cmd_vel、读 nav_msgs::Odometry 等，落点 controller_autolink_actions.cpp:198；显示 / 复盘——autoviz 与 recorder，DynamicFactory::New(类型名) 面板显示、按类型名落盘与回放，新类型不改代码，落点 message_tree.cpp:107。公开的通道契约：/plan : nav_msgs::Path、/global_costmap : map_msgs::OccupancyGrid、/cmd_vel : geometry_msgs::TwistStamped；写端与读端 include 同一份生成头文件。跨模块配合只有一个约定：同一个通道、同一个类型名；谁定义的不重要，谁 include 谁就受同一份 .proto 约束。任何一个环节把类型换掉（哪怕通道名没变），下游就不是报错而是字段错位。

### 形式化 · 动图 9-3 动图：类型名契约，从采集一路验到显示

![五段链路各有通道契约：同一通道的写端与读端必须使用同一个类型名，类型一路对得上](images/gif_am_chain.gif)

**读图结论**：五段链路各有通道契约：同一通道的写端与读端必须使用同一个类型名，类型一路对得上

> ▶ 动图（GIF）：PPT 放映时自动循环播放。

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

动图沿着五站把「类型名契约」验一遍：采集写 sensor_msgs::LaserScan、Imu、Odometry；传输用 autolink 的 channel pub / echo / hz，按类型名序列化，--type 决定 msgtype，--descriptor-set 让 CLI 认识新类型；规划读 OccupancyGrid、写 nav_msgs::Path 到 /plan；控制写 geometry_msgs::TwistStamped 到 /cmd_vel、读 Odometry；显示与复盘用 DynamicFactory::New(类型名) 建面板、按类型名落盘与回放。五站之间传的不是同一个类型，而是每一条通道上「写端与读端共用同一个类型名」的契约；任何一端把类型换掉，即使通道名没变，下游也不是报错，而是字段错位。

### 边界 · 配合的落点：三个模块各看一行关键代码（源码节选）

~~~cpp
// autonomy/planning/planner_autolink_actions.cpp（节选）
plan_writer_ =
    node_->CreateWriter<automsgs::msgs::nav_msgs::Path>(kPlanTopicName);
costmap_writer_ =
    node_->CreateWriter<automsgs::msgs::map_msgs::OccupancyGrid>(
        kCostmapTopicName);

// autoviz/autoviz/ui/raw/message_tree.cpp（节选）
static DynamicFactory factory;
DynamicFactory::MessagePtr message = factory.New(normalized);

// autosim/scripts/smoke_robot_sensors.py（节选）
from automsgs.msgs.sensor_msgs.laser_scan_pb2 import LaserScan
~~~

**要点**

- planner：写 `nav_msgs::Path` 到 `/plan`；写失败打 `AWARN << "PlannerServer: failed to create writer "`
- autoviz：`DynamicFactory::New(类型名)` 运行时建消息——新增类型不改 autoviz 一行代码
- autosim：Python 从同一份 `.proto` 生成 `_pb2.py`，与 C++ 共享同一个类型名
- 同一个类型名在 C++ / Python / CLI 三处一致：`automsgs.msgs.nav_msgs.Path`

这一页给出三个模块的源码落点。planner（autonomy/planning/planner_autolink_actions.cpp）用 CreateWriter<automsgs::msgs::nav_msgs::Path>(kPlanTopicName) 写 /plan，用 CreateWriter<automsgs::msgs::map_msgs::OccupancyGrid>(kCostmapTopicName) 写 /global_costmap，写者创建失败会打 AWARN << "PlannerServer: failed to create writer "。autoviz（autoviz/autoviz/ui/raw/message_tree.cpp）用静态的 DynamicFactory，factory.New(normalized) 按类型名在运行时建消息，这是它能显示任意类型、新增类型不改一行代码的原因。autosim（autosim/scripts/smoke_robot_sensors.py）用 Python 的 _pb2 绑定：from automsgs.msgs.sensor_msgs.laser_scan_pb2 import LaserScan。同一个类型在 C++ 侧是 automsgs::msgs::nav_msgs::Path，在 Python 侧是 automsgs.msgs.nav_msgs.path_pb2，在 CLI 里是 automsgs.msgs.nav_msgs.Path——三处同源。

### 边界 · 图 9-4 配合的四条铁律：名字、类型、版本、运行时

![跨模块出问题，九成落在这四条里：前三条静态，第四条运行期](images/diag_am_ironlaws.png)

**读图结论**：跨模块出问题，九成落在这四条里：前三条静态，第四条运行期

*自制图：依据 docs/source/14_Commsgs 与 automsgs 源码整理*

配合出问题九成落在这四条里：前三条静态，第四条运行期；排查顺序是先看名字与类型（channel list -v → info），再看有没有重编（hz），最后看描述符集注册与字段值（echo --once）。① 通道名只是名字，msgtype 才是契约：同名通道两端类型不同 → 解析失败 / 读不懂；查 `autolink channel list -v` 的 [类型名] 与 `autolink channel info` 的两端 msgtype，再 `channel echo --once` 验证能否解出一帧；两端要用同一个通道名 + 同一个类型名，但绑定只检查通道名。② 目录 = package = C++ 命名空间：三层不一致 → 编译报找不到类型（或编译通过但链接失败）；查 .proto 的 package 与 include 路径拼写。③ 改 .proto 必须重编依赖方、只增不改：只改 proto 不重编 → 通道上还是旧结构，新旧结构混跑、字段编号对不上、数据错乱；重跑构建，核对生成头文件时间戳，再用 `channel hz` 与 `channel echo --once` 核对频率与字段值。④ 自定义类型要带描述符集注册：CLI 报 failed to register type: ... (try --descriptor-set from protoc)；pub / echo 加 --descriptor-set，用 protoc --include_imports 生成描述符集后重试。

---

### 小结 · 第 9 章复盘：和其他模块怎么配合

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 跨语言共用同一契约 | C++ 头文件 + Python _pb2 + CLI 描述符集 | 沿图 9-3 五段链路核对类型名 |
| 配合故障可定位 | 四条铁律与排查顺序 | 图 9-4 逐条执行 |

**常见误解**

- × 通道名相同就以为契约一致，忽略 msgtype
- × 改 .proto 后不重编依赖方，新旧结构混跑

**验证判据**

- ✓ 复述 590 个源文件的模块分布
- ✓ 沿图 9-3 指出三个关键源码落点
- ✓ 用四条铁律逐一检查一次联调

**本章总结**

Automsgs 的价值在配合处兑现：同一类型名贯穿 C++、Python 与 CLI，任何一端换类型都会在字段层错位。

**遗留问题与待确认**

- include 统计来自 2026-12-21 对 src/autonomy 的 grep 实测，后续变更需重测

---

## 全册复盘：下一步做什么？

- 公共数据契约层：338 个 .proto = msgs 295 / srvs 18 / actions 1 / task 13 / rpcs 11
- 只增不改是兼容底线：字段编号不复用，删除字段必须 reserved
- 两层表示：传输用 protobuf，变换域用原生结构体，只走 ToProto / FromProto
- OccupancyGrid 在 map_msgs，索引行优先，-1 只占 1 字节；新增消息五步闭环
- 配合规模：5 个 C++ 模块 590 个源文件 include 生成头文件
- 下一步：按各章末的验证判据与遗留问题，回到仓库逐条复跑

---

## 附录

### A. 参考文档

- `docs/source/14_Commsgs/00_guide.md` ~ `09_survey.md`
- 源码：`automsgs/proto/msgs/`、`srvs/`、`actions/`、`task/`、`rpcs/`
- 字段参考：`docs/source/14_Commsgs/fields/`

### B. 常用命令

~~~bash
# 1) 看通道与类型名
autolink channel list -v | grep /plan
autolink channel type /plan
autolink channel info /plan
# 2) 看频率与一帧内容
autolink channel hz /plan
autolink channel echo /plan --once
# 3) 重新生成 proto（随构建自动进行）
colcon build --packages-select automsgs
~~~

---

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

# Autodriver 教程

> 统一硬件 HAL · 传感与底盘 · YAML 配置 · 数据流 · 安全门控

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/src/autodriver |
| 参考文档 | docs/source/04_Running/10_chassis_hal.md、autodriver/README.md、autodriver/docs/source/guide/{architecture,backends,dataflow,lifecycle,configuration,quickstart,chassis,usage,testing}.md |
| 前置知识 | C++17、CMake、Autolink Component / DAG 基础 |
| 建议学时 | 2 小时 |

## 导读

你关心的是四件事：没有硬件能不能先联调、接了真底盘要改哪几行配置、加一个传感器动哪里、指令为什么被拒。教程按这四件事展开：先看三个域的分工与分层表，再走一遍传感热路径与安全门控的六类裁决，然后看三种 backend 与启动顺序，最后是构建与失败模式总表。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

## 目录

1. [第 1 章 认识 Autodriver](#第-1-章-认识-autodriver)
2. [第 2 章 架构与分层](#第-2-章-架构与分层)
3. [第 3 章 配置 YAML](#第-3-章-配置-yaml)
4. [第 4 章 数据流与发布](#第-4-章-数据流与发布)
5. [第 5 章 底盘 HAL 与安全门控](#第-5-章-底盘-hal-与安全门控)
6. [第 6 章 构建与运行](#第-6-章-构建与运行)
7. [第 7 章 生命周期与排障](#第-7-章-生命周期与排障)

### 图 0-1 · 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合](images/diag_adr_sixq.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

导读图。左列：是什么——统一硬件 HAL：传感域 + 本体域 + 手柄域，厂商 SDK 抽象成 Autolink 通道；解决什么问题——换硬件上层逻辑不变；核心库不依赖厂商 SDK；安全门控在驱动之前；有什么好处——三种 backend、八个底盘通道、五道门控、双通道发布。右列：给谁用——接新传感器、接真底盘、调安全门控、无硬件联调、值班排障；怎么用——配置 backend: stub 先联调 → launch → channel list → 调门控；和谁配合——autolink 通道与 Component、automsgs 消息、autonomy 控制、autoviz 看。右侧标出展开章节；先看总图，再按章深入。

### 图 0-2 · 是什么：统一硬件 HAL，把厂商 SDK 抽象成 Autolink 通道

![是什么：统一硬件 HAL，把厂商 SDK 抽象成 Autolink 通道](images/diag_adr_what.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

链路：配置 YAML（路径解析 顶层三条硬规则） → 编排（SensorManager 按 enable Attach） → Registry（backend 名 → Creator dlopen 插件） → Driver（采集线程解析 构造样本） → SampleSink（双通道有界队列 独立发布线程）。五条特征：三个域——传感域 / 本体域 / 手柄域，边界清晰；三种 backend——stub / jetauto / l1w，配置切换；八个底盘通道——方向、类型、默认名、说明一目了然；五道安全门控——限速、去横向、看门狗，两类判决：拒绝与裁剪；双通道发布——kLowLatencyLane / kHighBandwidthLane 两条车道。关键数字：3 个域——传感域 · 本体域 · 手柄域；8 个底盘通道——方向、类型、默认名、说明；5 道门控——挡在厂商 SDK 之前，拒绝或裁剪。边界：不做 ROS 节点包装；底盘不链 autonomy/vehicle；核心库零重型 SDK 依赖。

### 图 0-3 · 解决什么问题：六个现场，每个坑对应一条机制

![解决什么问题：六个现场，每个坑对应一条机制](images/diag_adr_pain.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

六组对应：换底盘要改上层代码 —— 底盘 HAL + 三种 backend，得到「上层只认通道与消息」；厂商 SDK 重，编译不过 —— 核心库零重型 SDK 依赖，dlopen 插件，得到「缺 SDK 也能编译」；传感器各自为政 —— 传感域 + Registry + 统一 SampleSink，得到「加传感器只改 Driver 层」；指令超限 / 断流还在动 —— 安全门控五道裁决在驱动之前，得到「超限裁剪或零速」；没有硬件没法联调 —— stub backend 差分积分，得到「无硬件也能出位姿」；进程崩了全挂 —— Component 按故障域拆进程，得到「故障隔离」。共同机制：换硬件只改配置与 Driver 层，上层逻辑不变；安全门控在驱动之前。

### 图 0-4 · 有什么好处：六条收益与代价

![有什么好处：六条收益与代价](images/diag_adr_benefit.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

六条收益：三个域——传感域 / 本体域 / 手柄域，边界清晰；三种 backend——stub / jetauto / l1w，配置切换；八个底盘通道——方向、类型、默认名、说明一目了然；五道安全门控——限速、去横向、看门狗，两类判决：拒绝与裁剪；双通道发布——kLowLatencyLane / kHighBandwidthLane 两条车道；可扩展——Registry 宏注册，支持别名与覆盖。代价：厂商 SDK 缺失时对应 Create 返回 nullptr；RangeModule 仅 Attach 占位。

### 图 0-5 · 给谁用：六类角色，各看各的一张图

![给谁用：六类角色，各看各的一张图](images/diag_adr_who.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

六类角色与第一站：无硬件联调（backend: stub，差分积分出位姿，第 5 章）；接真底盘（jetauto / l1w + 对应 launch，第 5 章）；加一个传感器（配置启用条目 + 对应 Driver，第 2、4 章）；调安全门控（线 / 角速度上限、watchdog_ms，第 5 章）；构建与 SDK（环境变量、CMake 开关、SDK 脚本，第 6 章）；启动报未知 backend（查配置里的 backend 名与插件，第 2、7 章）。判断自己属于哪类：看你现在手头是「无硬件联调」「接真底盘」「加传感器」还是「调门控」。

### 图 0-6 · 怎么用：四件事，四条路径

![怎么用：四件事，四条路径](images/diag_adr_how.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

四条路径（入口 → 通过判据）：1 无硬件先联调——backend: stub 差分积分，入口 config: backend: stub / launch stub，通过判据「差分积分出位姿」；2 接真底盘——jetauto / l1w + launch，入口 backend: jetauto / 对应 launch，通过判据「状态回写到 /odom」；3 加一个传感器——配置启用条目 + Driver，入口 YAML enable 条目 / Registry 注册 Driver，通过判据「channel list 有新通道」；4 调安全门控——限速、去横向、看门狗，入口 max_linear / max_angular / watchdog_ms，通过判据「超限被裁剪或零速」。所有路径的前提：先确认配置里的 backend 名与插件存在，再启动。

### 图 0-7 · 和谁配合：上下游都是标准接口

![和谁配合：上下游都是标准接口](images/diag_adr_integ.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

配合关系：autolink 给它「通道、Component 运行时、launch」，收它「通道写出（Publisher）」；automsgs 给它「消息类型（sensor_msgs / vehicle_msgs）」，收它「按类型发布」；autonomy 给它「控制指令（/cmd_vel）」，收它「传感与底盘状态」；autoviz 给它「通道数据可视化」，收它「——（只读）」；autosim 给它「同一份通道契约对照」，收它「仿真替身」。要点：消息类型由 automsgs 定义，通道由 autolink 承载，autosim 用同一份通道契约做仿真替身。

### 图 0-8 · 使用者导航：按你要做的事找章节

![使用者导航：按你要做的事找章节](images/diag_adr_nav.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。没有硬件先联调 → 第 5 章 → 配置里 backend: stub → 差分积分出位姿；接真底盘 → 第 5 章 → jetauto / l1w + 对应 launch → 状态回写到 /odom；加一个传感器 → 第 2、4 章 → 配置启用条目 + 对应 Driver → channel list 有新通道；调安全门控 → 第 5 章 → 线 / 角速度上限、watchdog_ms → 超限被裁剪或零速；启动报未知 backend → 第 2、7 章 → 查配置里的 backend 名与插件 → 定位到配置项。第一次用按从上往下走（第 5 章 stub 联调）；已经在用，直接按任务跳章。

---

## 第 1 章 认识 Autodriver

*统一硬件 HAL：传感 + 本体 + 手柄遥操*

autodriver 的定位一句话：YAML 配置 → 采集/执行 → Autolink。Module 按模态固定，Driver 按厂商 Registry 插拔。

### 图 1-1 · 一览：三个域

![一览：三个域](images/diag_adr_1_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：传感、本体、手柄同属 autodriver 包，但各自有独立的编排与组件边界。

**图中要点**：

| 域 | 路径 | 做什么 |
|---|---|---|
| 传感 | autodriver/{camera,lidar,…}/ | SensorDriver → SensorComponent / 按模态 Component → Autolink |
| 本体 | chassis/ | /cmd_vel + mode/tool → ChassisComponent → RobotState / odom / event |
| 手柄 | autodriver/joy/ | DualSense → JoyComponent → /joy + /cmd_vel（左摇杆前后，右摇杆转向） |
| 启动 | launch/ · dag/ | 按整机启动 l1w.launch / jetauto.launch（多进程 DAG 故障隔离）或单进程 autodriver |

### 图 1-2 · 双域边界

![双域边界](images/diag_adr_1_2.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：板载 IMU 可写在折叠配置 camera.imu（随相机 backend），或独立 imu + backend: realsense（ImuBackendRegistry）。

**图中要点**：

| 域 | 编排 | 驱动接口 | 数据方向 |
|---|---|---|---|
| 传感 | SensorManager + *Module | SensorDriver | 硬件 → SensorSample → Autolink Writer |
| 本体 | ChassisManager | ChassisDriver | /cmd_vel → SDK；状态 → /robot_state /odom |

### 图 1-3 · 非目标与边界

![非目标与边界](images/diag_adr_1_3.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：这些边界保证换硬件时上层逻辑不变，也让核心库可以脱离厂商 SDK 独立构建。

**图中要点**：

- 不做 ROS 节点包装：发布面是 Autolink + automsgs。
- 底盘不链 autonomy/vehicle：运动学与任务层留在 autonomy。
- RangeModule 仅 Attach 占位：无 Registry、无真实采集。
- 核心库零重型 SDK 依赖：libautodriver.so 通过 dlopen 按需加载厂商插件 .so。
- 厂商 SDK 缺失不阻碍编译：未找到时对应 Create 返回 nullptr。

### 图 1-4 · 产物与组件

![产物与组件](images/diag_adr_1_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：所有运行时节点均基于无 Reader 的 autolink::Component<>（零无用定时轮询）。

**图中要点**：

| 产物 / 组件 | 库 | 职责 |
|---|---|---|
| libautodriver.so | 核心库 | 传感 HAL + stub 底盘 + Module + 插件加载器 |
| libautodriver_{orbbec,realsense,rplidar,livox,hesai}.so | 传感插件 | 按需 dlopen 的厂商驱动 |
| libautodriver_jetauto.so | 底盘插件 | JetAutoComponent（幻尔 RRC 串口） |
| libautodriver_l1w.so | 底盘插件 | L1wComponent（钢镚 ZSL-1W 轮腿） |
| bin/autodriver | 进程 | 单进程 CLI，读 config/autodriver_hardware.yaml |
| bin/autodriver_demo | 示例 | 代码构造 Config 的演示 |

### 图 1-5 · 核心概念

![核心概念](images/diag_adr_1_5.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：记住这六个名字，autodriver 的代码结构基本就清楚了。

**图中要点**：

- **Module**：按 SensorType 固定，调对应 Registry，通常不改。
- **Driver**：实现 SensorDriver / ChassisDriver，加厂商只改这一层。
- **Registry**：backend 名 → Creator，宏注册，支持别名与覆盖。
- **Component**：autolink::Component<> 运行时，按故障域拆进程。
- **SampleSink**：默认 bridge::Publisher，双通道有界队列发布。
- **SafetyGate**：限速、去横向、看门狗，位于厂商 SDK 之前。

---

## 第 2 章 架构与分层

*配置 → 插件加载 → 编排 → Component → 模态 → Registry → 驱动 → 传输 → 发布*

分层原则：越靠上越稳定、越靠下越易变；加厂商只动驱动层与 Registry 注册。

### 图 2-1 · 分层表

![分层表](images/diag_adr_2_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：新增字段改配置层，新增厂商改驱动层，编排层一般不动。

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

### 图 2-2 · Autodriver 三个域的职责与数据流

![Autodriver 三个域的职责与数据流](images/diag_autodriver_arch.png)

*自制图：依据 autodriver/docs/source/guide/architecture.md 与源码整理*

Autodriver 按三个域组织。传感域负责采集到发布：SensorManager 按 enable 条目并发 AttachSensor；SensorModule 按模态选择 Registry 并构造 unique_ptr<SensorSample>，提供 Attach / Sample / Detach / Diagnostic 四个钩子；BackendRegistry 把 backend 名映射到 Creator，必要时 dlopen 厂商插件；SensorDriver 在采集线程解析字节或帧（串口 / CAN / SDK，重连后回调 AfterConnect）；bridge::Publisher 做双车道发布——kLowLatencyLane 走 IMU、GPS、雷达、Odom 等小消息，kHighBandwidthLane 走相机图像与 3D 点云，双车道各有有界队列，丢帧统计上报 /diagnostics。本体域负责指令到状态：/cmd_vel、/chassis/mode、/chassis/tool 进来先过 SafetyGate（限幅、横向、原地转、看门狗、时间戳、解锁六类裁决），再交给 ChassisDriver（stub 差分积分 / jetauto 麦轮或差速 / l1w 轮腿，均自注册），状态回写 /robot_state、/odom、/robot_event、/chassis/mode_state、/chassis/capability。手柄域负责遥控：DualSense 经 JoyComponent 发布 /joy，JoyTeleop 生成 /cmd_vel 并先于传感启动，保证雷达 SDK 阻塞时仍能遥控。顶层配置由 autodriver_hardware.yaml 与 params_file 经 loaders 合并成 Config，各组件只读、不互相写。安全门控默认线速度 1.0 m/s（示例 0.6）、角速度 1.5 rad/s（示例 1.2）、watchdog_ms 200、command_max_age_ms 0（关闭）、require_arm false。

### 图 2-3 · 传感路径

![传感路径](images/diag_adr_2_3.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：热路径 Driver → Module → DispatchSensorSample → SampleSink → Autolink，默认不经 SensorHub。

**图中步骤**：

1. **YAML** — config_loader 解析主配置与 params_file。
2. **SensorManager** — 按 enable 条目 AttachSensor，并发启动多传感器。
3. **SensorModule** — 按模态选择对应 Registry。
4. **BackendRegistry** — backend 名 → Creator，必要时 dlopen 厂商插件。
5. **SensorDriver** — 采集线程解析字节/帧，构造 unique_ptr<SensorSample>。
6. **SampleSink** — Publisher 入队，独立发布线程异步 Write。
7. **Autolink** — 按 channel 写出 sensor_msgs 消息。

### 图 2-4 · 本体路径（消息体 = vehicle_msgs）

![本体路径（消息体 = vehicle_msgs）](images/diag_adr_2_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：限速、cmd_vel 看门狗、周期发布都在 ChassisManager 内完成，不经过 SampleSink。

**图中步骤**：

1. **YAML** — 根级 chassis: 块，与传感列表分离。
2. **ChassisManager** — 订阅 /cmd_vel、/chassis/mode、/chassis/tool。
3. **SafetyGate** — 限速、去横向、看门狗、时间戳校验。
4. **ChassisDriver** — ApplyVelocityCommand / ApplyLocomotionIntent / ApplyToolCommand。
5. **ReadChassisState** — 驱动读回硬件状态，只填硬件字段。
6. **状态发布** — Manager 补全模式名与里程计，写 /robot_state、/odom、/robot_event。

### 图 2-5 · Registry 机制

![Registry 机制](images/diag_adr_2_5.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：封装头：common/named_factory.hpp。Registry 让 YAML 只写一个名字就能换厂商。

**图中要点**：

- 宏注册：REGISTER_*_BACKEND(tag, "name", CreateFn, "alias"...) 在 static init 写入 Registry。
- Creator 约定：Product*(const Id&, const DriverParams&)，返回 owning raw；stub 可返回 nullptr。
- CreateDriver：对外返回 SharedPtr（NamedProductFactory::CreateShared）。
- 默认值：YAML 省略 backend 时按模态填默认：imu/gps→serial、camera/point_cloud→realsense、lidar3d→velodyne、lidar2d→rplidar、radar→conti、mic→respeaker、chassis→stub。
- 别名与覆盖：RegisterBackendAlias 或宏可变参（如 udp→velodyne）；同名再注册先 Unregister 并打 WARN。
- GPS 双 Registry：GnssParserRegistry 管语句解析，GpsBackendRegistry 管传输后端，二者正交。

### 注册一个后端

```cpp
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
```

**要点**

- Creator 返回 new MyBotDriver(...)，由 Registry 收成 SharedPtr
- 宏放在文件末尾，静态初始化期完成注册
- YAML 写 backend: mybot 即可选中
- 别名让旧配置平滑迁移

传感侧同理：REGISTER_CAMERA_BACKEND / REGISTER_LIDAR2D_BACKEND / REGISTER_LIDAR3D_BACKEND 等。

### 图 2-6 · Component 与 DAG 进程隔离

![Component 与 DAG 进程隔离](images/diag_adr_2_6.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：按机型直接启动整机：autolink launch start l1w.launch 或 jetauto.launch。

**图中要点**：

| Component | DAG | 进程隔离要点 |
|---|---|---|
| ChassisComponent / JetAuto / L1w | chassis_*.dag | 最高优先级控制面；传感或相机 SDK 异常不影响 /cmd_vel 与看门狗 |
| JoyComponent | joy.dag | 独立遥操进程；雷达初始化阻塞时仍可立即发 /cmd_vel |
| LidarComponent | lidar.dag | 仅挂载 2D/3D 激光与 PoseFeeder |
| CameraComponent | camera.dag | 相机、点云及相机板载 IMU，同进程共享 DeviceHub |
| PeripheralsComponent | peripherals.dag | 独立串口/CAN IMU、GPS、Radar、Mic、Range |
| SensorComponent | sensors.dag | 单进程汇总全部已启用传感（小机型/调试） |

### 图 2-7 · 单进程 CLI 启动顺序（main.cpp）

![单进程 CLI 启动顺序（main.cpp）](images/diag_adr_2_7.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：CLI 一次性手柄配对 --pair-joy 在 Run() 之前分支，不经过上述启动序列。

**图中步骤**：

1. **LoadConfig** — 解析 YAML 与 params_file，生成 Config。
2. **Publisher::Initialize** — 创建 Autolink Node 与 Writer 基础设施。
3. **ChassisManager::Start** — chassis.enable=false 时为 no-op。
4. **JoyTeleop::Start** — 先于传感启动，避免雷达 SDK 阻塞时没有 /cmd_vel。
5. **SensorManager** — SetSampleSink → Initialize → Start（多传感并发 Attach）。
6. **PoseFeeder::Start** — compensator.pose_channel 为空时为 no-op。
7. **等待信号 → Stop** — 逆序停止：PoseFeeder → SensorManager → JoyTeleop → Chassis。

### 图 2-8 · Autodriver CLI 启动六步与逆序停止

![Autodriver CLI 启动六步与逆序停止](images/diag_autodriver_flow.png)

*自制图：依据 autodriver/docs/source/guide/lifecycle.md 与 main.cpp 整理*

单进程 CLI（main.cpp）的启动顺序由依赖决定。① LoadConfig：解析 YAML 与 params_file 生成 Config，参数错在入口就暴露，解析失败直接退出、不进入任何线程。② Publisher::Initialize：先建 Autolink Node 与 Writer，后续组件才有地方注册发布，通道名冲突或拓扑未就绪在这里报错。③ ChassisManager::Start：chassis.enable=false 时为 no-op，不阻塞传感启动；backend 名拼错或厂商库缺失时在这里报未知 backend。④ JoyTeleop::Start：特意排在传感之前——雷达 SDK 初始化可能阻塞数秒，先把遥控链路拉起来，操作员随时能用 /cmd_vel 接管。⑤ SensorManager：SetSampleSink → Initialize → Start，多传感器并发 Attach，任一传感 Create 返回 nullptr 则该路缺失，全部 disable 报 no enabled sensors。⑥ PoseFeeder::Start：只在配置了 compensator.pose_channel 时才工作，为空即 no-op。之后等待 SIGINT / SIGTERM 进入停止流程，停止严格逆序：先停 PoseFeeder 断高位数据源，再停 SensorManager（DetachSensor）断新样本，然后停 JoyTeleop，最后停底盘——先断数据入口、再停控制出口，避免停在半途仍有新样本或新指令写入。--pair-joy 在 Run() 之前分支，不经过这条启动序列。

### 图 2-9 · 深入：CLI 启动与停止的次序依据

![深入：CLI 启动与停止的次序依据](images/diag_adr_2_9.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

启动顺序由依赖决定；停止严格逆序，先断数据入口，再停控制出口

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

### 源码树（概要）

```text
autodriver/
├── autodriver/            # 传感 HAL + joy + bridge + 插件加载器
│   ├── config_loader{,_sensor,_chassis,_joy}.cpp
│   ├── backend_plugin_loader.{hpp,cpp}
│   ├── sensor_manager.*  modules.cpp
│   ├── bridge/            # Publisher · PoseFeeder · SensorComponent
│   ├── joy/               # DualSense · JoyComponent
│   └── camera/ lidar/ imu/ gps/ radar/ microphone/ …
├── chassis/               # stub · jetauto · l1w + ChassisManager
├── dag/                   # sensors · lidar · camera · peripherals · joy · chassis_*
├── launch/                # l1w.launch · jetauto.launch · autodriver.launch
├── config/  docs/  test/  scripts/  thirdparty/
```

**要点**

- 核心库 libautodriver.so 不依赖重型厂商 SDK
- 厂商插件按需 dlopen，缺 SDK 时 Create 返回 nullptr
- chassis/ 与 autonomy/vehicle 解耦，消息体用 vehicle_msgs
- docs/ 下 guide 与 sensor 手册随代码维护

源码树对应分层表：autodriver/ 是传感域，chassis/ 是本体域，dag/ 与 launch/ 是部署入口。

---

## 第 3 章 配置 YAML

*config/autodriver_hardware.yaml：路径解析、顶层结构、字段与合并顺序*

默认文件：config/autodriver_hardware.yaml，加载实现 config_loader（内嵌 fkYAML）。

### 图 3-1 · 路径解析与目录约定

![路径解析与目录约定](images/diag_adr_3_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：LoadConfig(configuration_directory, config_basename) 是 C++ 入口；autodriver -n 只加载配置后退出，可先验证路径。

**图中要点**：

| 项 | 规则 |
|---|---|
| 解析顺序 | 1) basename 以 / 开头 → 绝对路径；2) {WorkRoot}/config/{basename}；3) {AUTODRIVER_DISTRIBUTION_HOME}/share/autodriver/config/{basename} |
| 空文件名 | 默认 autodriver_hardware.yaml |
| WorkRoot | 优先环境变量 AUTODRIVER_PATH（须为含 config/ 的包根） |
| 目录约定 | config/autodriver_hardware.yaml 主列表；config/camera/<vendor>/*.yaml、config/lidar/<vendor>/*.yaml 放厂商 params_file |
| 命令行 | autodriver [config-dir] [config-file]；-c 指定配置根，--config-file 指定 basename |

### 图 3-2 · 顶层结构与三条硬规则

![顶层结构与三条硬规则](images/diag_adr_3_2.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：折叠子项（streams 等）：子节点可单独 enable；未写时继承父级已启用语义。

**图中要点**：

- 进程级键写在 YAML 根：node_name、plugin_dir、hotplug、alignment、compensator，由 SensorManager / Hub / PoseFeeder 消费。
- chassis: 写在 YAML 根（不在 sensors 内），由 ChassisManager 消费。
- 传感列表推荐根下 sensors:；也可把 imu: 等直接写在根上。
- 规则 1：仅 enable: true（或旧别名 attach_on_start: true）的传感条目进入 Config.sensors，并 autostart=true。
- 规则 2：enable: false 或省略 → 不进入 Config，之后无法 AttachSensor，udev 也不作用。
- 规则 3：本体只写在根级 chassis:，与传感列表分离。

### 图 3-3 · 进程级字段

![进程级字段](images/diag_adr_3_3.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：对齐语义见数据流章；运动补偿见 PoseFeeder 小节。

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

### 主配置示例（autodriver_hardware.yaml）

```yaml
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
```

**要点**

- enable: true 才会进入 Config.sensors 并自动 Attach
- chassis 写在根级，与 sensors 列表分离
- 实机底盘推荐由 DAG/launch 启动，避免双实例抢控制权
- stub 后端无需硬件即可联调

示例为结构示意，字段名以 config_loader 为准；主列表只写 params_file，细项放厂商 YAML。

### 图 3-4 · params_file 合并顺序

![params_file 合并顺序](images/diag_adr_3_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：params_file 相对 config/ 目录；厂商 YAML 放在 config/<模态>/<vendor>/ 下便于复用。

**图中要点**：

| 顺序 | 规则 |
|---|---|
| 1 | 加载 config/{params_file} 写入 params |
| 2 | 条目内扁平 shorthand（port / baudrate / …）写入 params |
| 3 | 条目内 params: 覆盖同名键 |
| 4 | 折叠子项（stream 等）可再覆盖 frame_id / channel 等 |

### 传感条目与相机折叠示例

```yaml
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
```

**要点**

- 折叠 streams / point_clouds / imu 展开成多条 Config::Sensor
- 子节点可单独 enable，未写时继承父级
- 也可用扁平单流写法，兼容旧配置
- 板载 IMU 也可写成独立 imu + backend: realsense

相机推荐折叠写法：同一 DeviceHub 共享多流，避免重复打开设备。

### 图 3-5 · chassis 配置字段

![chassis 配置字段](images/diag_adr_3_5.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：参数拼错时启动报未知 backend；locomotion 选错不会报错，而是横向指令被清零。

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

### 图 3-6 · joy 配置（DualSense 手柄）

![joy 配置（DualSense 手柄）](images/diag_adr_3_6.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：摇杆回中也继续发零速；断连发零速并重试。容器需要挂载 /run/dbus 并安装 bluez。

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

## 第 4 章 数据流与发布

*样本从哪来、到哪去；双通道发布与对齐旁路*

路径与样本类型以源码为准：types/sensor_sample.hpp、SensorManager::DispatchSensorSample、bridge::Publisher。

### 图 4-1 · 传感热路径（默认）

![传感热路径（默认）](images/diag_adr_4_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：所有权：Driver 交出 unique_ptr → Module 升 shared_ptr → Manager → Sink。默认不经 SensorHub。

**图中步骤**：

1. **硬件 / SDK** — 驱动采集线程读取字节或帧。
2. **SensorDriver** — 解析并构造 unique_ptr<SensorSample>，经 SampleCallback 上交。
3. **SensorModule** — 升为 shared_ptr，调用 Manager::DispatchSensorSample。
4. **SampleSink** — HandleSensorSample 只入队，不阻塞采集线程。
5. **Publisher 发布线程** — 独立线程 Write；队列满丢最旧并计 dropped_samples。
6. **Autolink** — 按 channel 写出对应 sensor_msgs 消息。

### 图 4-2 · 对齐旁路（alignment.enable: true 时）

![对齐旁路（alignment.enable: true 时）](images/diag_adr_4_2.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：对齐旁路是可选 tap，不影响默认热路径的线程模型。

**图中要点**：

| publish_raw | publish_aligned | 行为 |
|---|---|---|
| true（默认） | false（默认） | 样本进 Hub 且进 Sink（原始流照常发布） |
| false | false | 仅 tap Hub；不进 Sink（无原始发布） |
| true / false | true | Hub 周期快照内各样本再推 Sink；可与 SetAlignedCallback 并存（先 Sink，再用户回调） |

### 图 4-3 · 样本类型 → 典型 Autolink 消息

![样本类型 → 典型 Autolink 消息](images/diag_adr_4_3.png)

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

### 图 4-4 · 双通道发布（bridge::Publisher）

![双通道发布（bridge::Publisher）](images/diag_adr_4_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：异步发布把采集线程与 Autolink 写入解耦；丢帧统计是判断带宽瓶颈的第一手证据。

**图中要点**：

- kLowLatencyLane：IMU、GPS、2D 雷达、Radar、Range、Odom、Mic。
- kHighBandwidthLane：相机图像、3D 激光点云。
- 两个独立发布线程：每传感器独立有界 FIFO 轮询消费，避免大点云/RGB 图像阻塞高频 IMU。
- 满队策略：丢最旧样本，计入 dropped_samples 并上报 /diagnostics。
- 四个钩子：HandleSensorAttach 开 Writer；HandleSensorSample 入队；HandleSensorDetach 擦除 Writer；HandleDiagnostic 写 /diagnostics。

### 图 4-5 · 默认热路径：Driver 交 unique_ptr，Module 升 shared_ptr，SampleSink 只入队；两条车道各自独立发布

![默认热路径：Driver 交 unique_ptr，Module 升 shared_ptr，SampleSink 只入队；两条车道各自独立发布](images/autodriver_dual_lane.png)

*自制图：依据 autodriver/bridge Publisher 的双通道设计与 docs/source/04_Running 的数据流章节*

默认传感热路径是一条「所有权单向转移 + 异步发布」的流水线：Driver 采集线程解析字节或帧，构造 unique_ptr<SensorSample> 经 SampleCallback 上交；SensorModule 把它升为 shared_ptr，调用 Manager::DispatchSensorSample；SampleSink::HandleSensorSample 只做入队，不阻塞采集线程；随后 bridge::Publisher 的两条独立发布线程分别消费各自车道，Write 到 Autolink channel。所有权变化的含义是：采集线程从不等待网络或序列化，队列满时宁丢最旧样本（计入 dropped_samples 并经 /diagnostics 上报），也不反压采集。左下角绿色虚线是可选的对齐旁路：只有 alignment.enable=true 时样本才同时 tap 进 SensorHub，默认热路径完全不经 Hub。

### 图 4-6 · 深入：双通道发布的车道账本

![深入：双通道发布的车道账本](images/diag_adr_4_6.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

同一条热路径，按载荷大小分成两条车道；分道的唯一目的是让大块数据不拖住高频小消息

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

### 图 4-7 · 分模态路径要点

![分模态路径要点](images/diag_adr_4_7.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：各模态的详细参数见 docs/source/sensor/ 下对应手册。

**图中要点**：

| 模态 | 路径与要点 |
|---|---|
| 相机 / 点云 | USB → DeviceHub（同机多流共享）→ CameraDriver / PointCloudDriver / 板载 ImuDriver → Publisher |
| RPLidar（2D） | 串口 → LidarScan → LaserScan；可选 udev 规则 /dev/rplidar |
| 3D 激光 | UDP / SDK → LidarCloud 或 LidarPacketScan → PointCloud2；point_step=24 |
| IMU / GPS | SerialByteDriverBase / CanSensorDriverBase；NMEA 经 GnssParserRegistry（GGA/RMC） |
| Radar | icl1122（EVB1122 串口）已实现；conti 为 stub |
| Mic / Range | stub 占位；Range 仅 Attach 无 Registry |

### 图 4-8 · 运动补偿（3D 激光可选）

![运动补偿（3D 激光可选）](images/diag_adr_4_8.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：运动补偿让运动中的点云按位姿去畸变；不配置时点云按原始时间戳发布。

**图中要点**：

- PoseFeeder：订阅 Odometry → SensorManager::PushLidarPose → 驱动侧 MotionPoseSink::PushPose。
- 配置入口：compensator.pose_channel，为空时 PoseFeeder no-op。
- 3D 激光驱动：可继承 LidarComponentBase（InitPacket / WritePointCloud / InjectScan）与 MotionPoseSink。
- 停止顺序：PoseFeeder 在 SensorManager 之前停止，避免补偿输入先断。

---

## 第 5 章 底盘 HAL 与安全门控

*六概念 · 八通道 · 门控在驱动之前 · 三种 backend*

默认行为：/cmd_vel 先过安全门控限幅与看门狗，再交给厂商驱动；/odom 由 RobotState 派生，不是驱动直接发。

### 图 5-1 · 底盘六概念

![底盘六概念](images/diag_adr_5_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：这些类在兄弟包 autodriver/chassis/，不在 autonomy/ 下；在 autonomy/ 里搜类名会一无所获。

**图中要点**：

| 概念 | 代码 | 作用 |
|---|---|---|
| LocomotionModel | chassis/locomotion_model.hpp | 差速、全向、阿克曼、足式、轮腿、人形六种运动学 |
| MotionCommand | chassis/motion_command.hpp | Twist 加可选运动意图（stand / walk / wheel） |
| BodyState | vehicle_msgs.RobotState | 位姿、速度、电量、标志位；active_cmd_id 存模式名 |
| SafetyGate | chassis/safety_gate.hpp | 限速、去横向、看门狗，位于厂商 SDK 之前 |
| Capability | chassis/capability.hpp | 启动画像 JSON，下游按 flags 编程 |
| OperationalMode | chassis/operational_mode.hpp | Idle → Armed → Moving → Docking / Fault / EStop |

### 图 5-2 · 门控挡在驱动之前，状态沿回程线读回；三条边界是模式名、时间戳、stub 位姿

![门控挡在驱动之前，状态沿回程线读回；三条边界是模式名、时间戳、stub 位姿](images/fig_chassis_flow.png)

*图源：docs/source/04_Running/images/fig_chassis_flow.png*

底盘数据流是一条「指令进、状态回」的闭环：/cmd_vel（TwistStamped）与 /chassis/mode 进入后先过 SafetyGate，再交给厂商 ChassisDriver（stub/jetauto/l1w），驱动经 ApplyVelocityCommand 执行；回程由 RobotState 承载，按 odom_period_ms（默认 20 ms）派生 /odom，并发布 /robot_state、/chassis/mode_state、/chassis/capability、/robot_event。图里强调的三条边界要记住：模式名走 active_cmd_id 与 /chassis/mode_state，时间戳决定了指令是否过期（command_max_age_ms），stub 位姿是差分积分出来的——stub 的 /odom 不是真实定位，只用于联调。门控在驱动之前是硬性架构约束：任何安全策略都先于厂商 SDK 生效，换厂商不需要重写限幅与看门狗。

### 图 5-3 · 八个通道

![八个通道](images/diag_adr_5_3.png)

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

### 图 5-4 · 数据流与接口要点

![数据流与接口要点](images/diag_adr_5_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：状态由驱动读、由 ChassisManager 补全：模式名写进 active_cmd_id，里程计由位姿与速度派生。

**图中要点**：

- ChassisManager（chassis_manager.cpp）：读写八个通道，补全模式名与里程计。
- SafetyGate（safety_gate.cpp）：限幅与看门狗，挡在驱动之前。
- ChassisDriver（chassis/<vendor>/）：厂商适配，只填 RobotState 的硬件字段。
- 模式指令进 ModeFSM，工具指令进 ApplyToolCommand，都不经过运动学逆解。
- 里程计由位姿与速度派生，频率由 odom_period_ms 决定，与驱动上报节奏无关。
- 锁外执行：驱动调用与写盘均在锁外，避免慢驱动阻塞状态读取。

### 图 5-5 · 差速运动学与 stub 积分

![差速运动学与 stub 积分](images/diag_adr_5_5.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：运动学选错不会报错：差速底盘收到横向速度时，门控会先把 vy 清零。

**图中要点**：

- 逆解（下发）：ω_L = (v - ω·b/2) / r，ω_R = (v + ω·b/2) / r；b 为轮距，r 为轮半径。
- 正解（回读）：v = r(ω_R + ω_L)/2，ω = r(ω_R - ω_L)/b。
- 误差放大：ω 是两个大数相减再除以轮距，轮速量化误差 δ 在角速度上放大为 2rδ/b；轮距越小航向噪声越大。
- 全向 / 麦轮：多两个自由度，逆解按厂商轮序排列；JetAuto 对齐官方 mecanum.py，并对 3、4 号电机取反。
- stub 后端：欧拉积分 x += vx·cosθ·Δt，y += vx·sinθ·Δt，θ += ωz·Δt；Δt 仅在 (0,1] 秒内生效，超过 1 秒丢弃。

### 图 5-6 · 安全门控规则

![安全门控规则](images/diag_adr_5_6.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：源租期与接收看门狗中较早到期的一方触发零速。

**图中要点**：

| 规则 | 默认 | 行为 |
|---|---|---|
| 线速度上限 | YAML 1.0 m/s（示例 0.6） | 超出即裁剪到上限 |
| 角速度上限 | YAML 1.5 rad/s（示例 1.2） | 同上 |
| 横向速度 | 按 locomotion 推导 | 不支持横向时 vy 置 0 |
| 原地转 | 按 supports_inplace_turn 推导 | 阿克曼底盘在 vx≈0 时把 wz 置 0 |
| 看门狗 | watchdog_ms: 200 | 200 ms 无新指令即零速 |
| 时间戳校验 | command_max_age_ms: 0（关闭） | 打开后要求 Unix 时间戳递增；缺失、未来、过期、重复都拒 |
| 解锁 | require_arm: false | 打开后必须先发 /chassis/mode 的 arm 才接受 Twist |

### 图 5-7 · 安全门控五道检查：时间戳校验 → 解锁检查 → 运动学可行性 → 速度限幅 → 看门狗；判决分拒绝与裁剪

![安全门控五道检查：时间戳校验 → 解锁检查 → 运动学可行性 → 速度限幅 → 看门狗；判决分拒绝与裁剪](images/autodriver_gate.png)

*自制图：依据 docs/source/04_Running/10_chassis_hal.md 的安全门控表与源码 safety_gate*

/cmd_vel 与 /chassis/mode 进入后依次过五道检查：① 时间戳校验（command_max_age_ms > 0 时要求 Unix 时间戳递增，缺失、未来、过期、重复都拒）；② 解锁检查（require_arm=true 时必须先发 /chassis/mode arm）；③ 运动学可行性（differential 把 vy 置 0，ackermann 在 vx≈0 时把 wz 置 0）；④ 速度限幅（裁剪到 ±max_linear_speed 与 ±max_angular_speed）；⑤ 看门狗（watchdog_ms=200 无新指令即零速）。判决有两种：拒绝是整条指令不生效（时间戳异常、过期、未 arm），裁剪是改写分量后仍下发（超限、不支持横向）。看门狗是接收侧兜底，与源侧租期（时间戳 + max_age）共同生效，两者取较早到期的一方触发零速。

### 图 5-8 · 深入：安全门控的五道裁决顺序与两类判决

![深入：安全门控的五道裁决顺序与两类判决](images/diag_adr_5_8.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

顺序不可交换：先判指令是否可信，再判是否允许动，再判能不能这样动，最后才限幅并兜底

**图解读**：五道检查的顺序体现了安全逻辑的层次：第一道时间戳校验在 command_max_age_ms > 0 时生效，要求指令带递增的 Unix 时间戳，缺失、未来、过期、重复四种情况都判拒绝，并且截止时间是按单调时钟换算的，这样系统对时不会让所有指令瞬间过期；第二道解锁检查在 require_arm=true 时生效，arm 之前所有 Twist 都被拒绝，模式名会写进 RobotState 的 active_cmd_id 并发布到 /chassis/mode_state；第三道运动学可行性按 locomotion 推导，differential 不支持横向就把 vy 置 0，ackermann 不支持原地转就在 vx≈0 时把 wz 置 0，注意这一步不报错，选错 locomotion 只会表现为行为异常；第四道速度限幅把超限分量压到 ±max_linear_speed（默认 1.0 m/s，示例配置 0.6）与 ±max_angular_speed（默认 1.5 rad/s，示例配置 1.2）；第五道看门狗在 watchdog_ms=200 内没有新指令时输出零速。两个到期源——源租期（时间戳 + max_age）与接收看门狗——取较早到期的那个触发零速，这就是断流后不应该继续走的原因。

**图中要点**：

| 序 | 检查 | 触发条件 | 判决与效果 |
|---|---|---|---|
| 1 | 时间戳校验 | command_max_age_ms > 0；Unix 时间戳缺失 / 未来 / 过期 / 重复 | 拒绝：指令不生效。截止时间按单调时钟换算，系统对时不会让指令瞬间全部过期 |
| 2 | 解锁检查 | require_arm = true 且尚未收到 /chassis/mode 的 arm | 拒绝：arm 之前所有 Twist 都被拒；模式名经 active_cmd_id 回写 |
| 3 | 运动学可行性 | locomotion = differential 收到 vy；ackermann 在 vx≈0 时收到 wz | 裁剪：vy 置 0；wz 置 0。不报错，只看行为，选错 locomotion 表现为异常 |
| 4 | 速度限幅 | /vx/ 超 max_linear_speed（默认 1.0，示例 0.6 m/s）；/wz/ 超 max_angular_speed（默认 1.5，示例 1.2 rad/s） | 裁剪：压到 ± 上限后继续下发；指令总比预期小先查这里 |
| 5 | 看门狗 | watchdog_ms = 200 内没有新指令；或源租期（时间戳 + command_max_age_ms）先到期 | 兜底：输出零速。两个到期源取较早者，断流后继续走一段就是它配大了 |

### 图 5-9 · 三种 backend

![三种 backend](images/diag_adr_5_9.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：stub 用差分积分产出位姿，上层代码不用改，适合无硬件联调与 CI。

**图中要点**：

| backend | 库与组件 | 运动学 | 配置与 DAG |
|---|---|---|---|
| stub（别名 sim） | 链入 libautodriver.so | 差分积分 | YAML 写 backend: stub，无需 DAG |
| jetauto（hiwonder） | libautodriver_jetauto.so · JetAutoComponent | 麦轮或差速 | config/chassis/jetauto.yaml · dag/chassis_jetauto.dag |
| l1w（genisom 等别名） | libautodriver_l1w.so · L1wComponent | 轮腿 | config/chassis/l1w.yaml · dag/chassis_l1w.dag |

### 图 5-10 · JetAuto 与 L1-W 要点

![JetAuto 与 L1-W 要点](images/diag_adr_5_10.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：JetAuto 走 USB 串口直连 STM32 控制板；L1-W 是全 HighLevel 接口。

**图中要点**：

| 项 | JetAuto | L1-W（钢镚 ZSL-1W） |
|---|---|---|
| 连接 | 幻尔 RRC USB 串口（/dev/ttyACM0，1 Mbaud） | 有线默认 host=192.168.168.168（Wi-Fi 热点多为 192.168.234.1） |
| 运动学 | omni（mecanum）或 differential | 轮腿：stand / wheel / walk 等模式 |
| 模式映射 | 按官方 RRC 协议 | stand→standUp；wheel+cmd_vel→move；walk+cmd_vel→crawl；estop→passive |
| 工具 | 按协议 | lie / cancel_crawl / cancel_climb / climb / attitude / shake_hand / rear_squat |
| 无硬件 | params.simulate: true 可跳过串口 | 默认 simulate；缺 SDK 时组件加载失败 |
| SDK | 内置协议 | thirdparty/zsl1w 或 -DGenisomL1w_ROOT=... |

### 图 5-11 · 接一个厂商：四步

![接一个厂商：四步](images/diag_adr_5_11.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：厂商只填 RobotState 的硬件字段，模式名由 Manager 写入。这条边界保证换底盘时上层逻辑不变。

**图中步骤**：

1. **实现驱动** — 在 chassis/<vendor>/ 实现 ApplyVelocityCommand 与 ReadChassisState。
2. **可选覆盖** — 需要意图或工具时再覆盖 ApplyLocomotionIntent / ApplyToolCommand。
3. **注册后端** — REGISTER_CHASSIS_BACKEND 宏注册 CreateMyBotDriver。
4. **YAML 启用** — 写 backend: mybot，选对 locomotion 与 tools，必要时配 DAG/launch。

### 图 5-12 · 底盘失败模式

![底盘失败模式](images/diag_adr_5_12.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：排障顺序：先确认通道有数据，再查门控，最后查驱动与 SDK。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| /odom 不动 | 没收到 /cmd_vel，或看门狗已触发零速 | 先 echo /cmd_vel 再查驱动 |
| 速度总比指令小 | 门控按 max_*_speed 裁剪 | 调大上限或降低指令 |
| 横向指令无效 | locomotion 不支持横向 | 换全向底盘或改由差速绕行 |
| 指令全部被拒 | command_max_age_ms > 0 但无时间戳 | 客户端补 Unix 时间戳 |
| arm 之前不动 | require_arm: true | 先发 /chassis/mode 的 arm |
| 组件加载失败 | 缺厂商库或 SDK 路径不对 | 查 AUTOLINK_LIB_PATH 与 SDK |

---

## 第 6 章 构建与运行

*环境变量 · CMake 开关 · SDK 脚本 · Bazel · launch/DAG*

目标：在 autonomy 仓库根构建并运行传感进程；可选经 launch / DAG 拉起 JetAuto 或 L1-W 底盘（二选一）。

### 图 6-1 · 环境变量

![环境变量](images/diag_adr_6_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：AUTODRIVER_PATH 解析在 common/environment.hpp → WorkRoot()；配置文件相对该根下的 config/。

**图中要点**：

| 变量 | 是否必须 | 含义 |
|---|---|---|
| AUTODRIVER_PATH | 推荐 | 包根（含 config/）；未设则回退编译默认 |
| LD_LIBRARY_PATH | 是 | libautodriver + Autolink / automsgs |
| PATH | 是 | autodriver / mainboard |
| AUTOLINK_LAUNCH_PATH | launch | $AUTODRIVER_PATH/launch |
| AUTOLINK_DAG_PATH | 底盘 DAG | $AUTODRIVER_PATH/dag |
| AUTOLINK_LIB_PATH | 底盘 Component | 含 libautodriver_*.so 的 lib 目录 |
| AUTODRIVER_PLUGIN_DIR | 可选 | 外置插件 .so 目录；YAML plugin_dir 优先 |
| GLOG_logtostderr | 建议 | 设为 1 日志输出到终端 |

### 图 6-2 · 环境变量按用途分组，每组决定一类可见性：包根、库路径、launch / DAG / 插件目录

![环境变量按用途分组，每组决定一类可见性：包根、库路径、launch / DAG / 插件目录](images/fig_env_groups.png)

*图源：docs/source/04_Running/images/fig_env_groups.png*

autodriver 自己的变量集合是这套分组的一个实例：AUTODRIVER_PATH 是包根（含 config/），未设时回退编译期默认，配置里的相对路径都相对它解析；LD_LIBRARY_PATH 与 PATH 决定 libautodriver.so 与可执行文件是否可见；AUTOLINK_LAUNCH_PATH、AUTOLINK_DAG_PATH、AUTOLINK_LIB_PATH 分别让 launch、底盘 Component 的 DAG 与 libautodriver_*.so 可见；AUTODRIVER_PLUGIN_DIR 是可选的外置插件目录，YAML 里的 plugin_dir 优先于它。排障时按组核查比逐个 export 更快：一类「找不到文件」对应一组变量。

### 图 6-3 · CMake 开关

![CMake 开关](images/diag_adr_6_3.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：关闭未用 SDK 可加快配置：-DAUTODRIVER_WITH_REALSENSE=OFF -DAUTODRIVER_WITH_ORBBEC=OFF …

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

### 构建与 SDK 安装

```bash
cd /path/to/autonomy
cmake -S . -B build -DBUILD_AUTODRIVER=ON
cmake --build build -j"$(nproc)" --target autodriver autodriver_main autodriver_demo

# 厂商 SDK（按需，装完重新 cmake / build）
cd "$AUTODRIVER_PATH"
./scripts/install_rplidar_sdk.sh
./scripts/install_livox_sdk2.sh
./scripts/install_hesai_lidar_sdk.sh   # 再 -DAUTODRIVER_WITH_HESAI_SDK=ON
./scripts/install_realsense_sdk.sh
./scripts/install_orbbec_sdk.sh
./scripts/create_udev_rules.sh        # 可选：/dev/rplidar
```

**要点**

- 确认配置日志出现对应 … enabled
- SDK 未找到时对应 Create 返回 nullptr，不阻碍编译
- 产物：libautodriver.so、libautodriver_*.so、bin/autodriver、bin/autodriver_demo
- autodriver -n 可先验证配置加载

仓库根布局不同时替换 AUTODRIVER_PATH：$PWD/autodriver 或 $PWD/src/autonomy/autodriver。

### 图 6-4 · Bazel 构建（可选）

![Bazel 构建（可选）](images/diag_adr_6_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：可选传感 SDK 在 Bazel 下默认关闭，与 CMake 未找到 SDK 时行为一致。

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

### 图 6-5 · launch 与 DAG 启动方式

![launch 与 DAG 启动方式](images/diag_adr_6_5.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：实机底盘推荐 DAG / launch，主 YAML 保持 chassis.enable: false。

**图中要点**：

| 方式 | 命令 | 说明 |
|---|---|---|
| 整机 Launch（L1-W） | autolink launch start l1w.launch | chassis_l1w + lidar + camera + peripherals + joy 独立进程 |
| 整机 Launch（JetAuto） | autolink launch start jetauto.launch | chassis_jetauto + lidar + camera + peripherals + joy 独立进程 |
| 通用 Launch | autolink launch start autodriver.launch | 传感 DAG + 底盘 DAG（默认 L1-W，按注释切 JetAuto） |
| 单模态 / 单底盘 | mainboard -d $AUTOLINK_DAG_PATH/lidar.dag | 可任选 sensors/lidar/camera/peripherals/joy/chassis_*.dag |
| 单进程 CLI | autodriver | 读 config/autodriver_hardware.yaml（默认 chassis.enable: false） |

### 图 6-6 · Hesai JT128 验证要点

![Hesai JT128 验证要点](images/diag_adr_6_6.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：详细步骤见 docs/source/sensor/lidar/hesai.md。

**图中要点**：

- 网络：宿主机网口与雷达同网段，雷达默认 192.168.1.201，本机配 192.168.1.100；确认网口 LOWER_UP 且能 ping 通。
- SDK：./scripts/install_hesai_lidar_sdk.sh，再 cmake -DAUTODRIVER_WITH_HESAI_SDK=ON 重新构建。
- 角度校正：JT128 必须配置角度校正参数，否则点云方位错误。
- 验证命令：autodriver --config-dir "$AUTODRIVER_PATH" --config-file examples/jt128_verify.yaml。
- autoviz：订阅 /lidar/jt128/points，Fixed Frame 设为 hesai_jt128。

### 图 6-7 · DualSense 手柄遥操要点

![DualSense 手柄遥操要点](images/diag_adr_6_7.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：摇杆回中继续发零速；断连发零速并重试。容器重建后需重新 apt 安装 bluez。

**图中要点**：

- 日常连接：joy.enable: true 且 profile: dualsense；bluetooth_connect: true 时进程自己用 bluetoothctl 扫描、配对、信任、连接。
- 一次性配对：autodriver --pair-joy（默认蓝牙，--pair-timeout 45）；USB 用 --pair-joy --pair-mode usb。
- 蓝牙步骤：宿主机 modprobe hid_playstation；容器挂载 /run/dbus 并安装 bluez；按住 Create + PS 至灯条快闪再启动。
- 成功标志：日志出现 DualSense joystick ready 与 LinuxJoystick opened。
- 常见坑：配对成功后灯条熄灭、报 Host is down 时短按 PS 唤醒，不要再按 Create + PS。

### stub 联调验证

```bash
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
```

**要点**

- /robot_state 应出现递增时间戳与模式名
- 给一条 /cmd_vel 后 /odom 位姿应连续变化
- 无硬件时 stub 后端用差分积分产出位姿
- 全部 enable 为 false 时日志出现 no enabled sensors

先启用一路串口 IMU 或 stub，确认进程正常后再加激光/相机/实机底盘。

---

## 第 7 章 生命周期与排障

*enable 语义 · Attach/Detach · udev 热插拔 · 测试 · 失败模式*

SensorManager 管理传感：配置 → Attach/Detach → 可选 udev 热插拔；底盘由 ChassisManager 独立启停。

### 图 7-1 · enable / autostart 语义

![enable / autostart 语义](images/diag_adr_7_1.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：若需平时 Detach、插入后再 Attach，仍须 enable: true 并配 match；拔出触发 Detach，再插入触发 Attach。

**图中要点**：

| enable | 行为 |
|---|---|
| true（或 attach_on_start: true） | 条目进入 Config.sensors，且 autostart=true，Start() 时自动 Attach |
| false / 省略 | 不进入 Config，之后无法 AttachSensor / udev 命中 |
| 折叠子项 | streams 等子节点可单独 enable；未写时继承父级已启用语义 |

### 图 7-2 · AttachSensor(id) 顺序

![AttachSensor(id) 顺序](images/diag_adr_7_2.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：Attach 幂等：已 Attach 再 Attach 返回成功；Manager 用读写锁，Attach/Detach 持写锁。

**图中步骤**：

1. **查 Config** — 在 Config.sensors 中按 id 查找；未知 id 返回 false。
2. **创建 Module** — 内置：library 空 → ClassLoaderManager 按 module 名创建；外置：library 非空 → 按 plugin_dir 加载 .so。
3. **Init(Context)** — 注入 sensor 与 hook → DispatchSensorSample。
4. **Sink Attach** — sink->HandleSensorAttach 打开 Writer；失败则回滚 module。
5. **module->Start()** — 启动硬件 / 采集线程；失败则 HandleSensorDetach 并卸载。
6. **登记与诊断** — 记入 modules_；诊断 kOk / attached。

### 图 7-3 · Detach 与 udev 热插拔

![Detach 与 udev 热插拔](images/diag_adr_7_3.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：udev 热插拔把动态 /dev/... 节点注入 params["device"]，解决设备号漂移问题。

**图中要点**：

- DetachSensor 顺序：module->Stop() 并移除 → sink->HandleSensorDetach 关 Writer → hub.DropSampleBuffer(id) → 外置库无引用则 unload → 诊断 kDisconnected / detached。
- udev 前提：hotplug.enable_udev: true、编译定义 AUTODRIVER_HAVE_UDEV（Linux 找到 libudev）、传感器 enable 且 match 非空。
- 流程：udev ADD/REMOVE → 填 DeviceMatch（subsystem / DEVNAME / idVendor / idProduct / serial）→ Config::FindId 首个 MatchDevice 命中 → ADD 调 AttachSensor，REMOVE 调 DetachSensor。
- MatchDevice 规则：rule 全空永不匹配；非空字段须全部满足（AND）。
- 无 udev 环境：macOS / 无 libudev 时监控线程不启动，可用测试 API HandleDeviceEvent(added, match) 注入。

### 测试：GTest 用例

```bash
cmake -S . -B build -DBUILD_AUTODRIVER=ON -DAUTODRIVER_BUILD_TEST=ON
cmake --build build -j"$(nproc)" --target autodriver
ctest --test-dir build --output-on-failure \
  -R 'test_(config|config_loader|manager|hub|lidar|camera|realsense)'

# 单二进制
./build/bin/test_config_loader
```

**要点**

- 配置与编排：test_config / test_config_loader / test_manager
- 对齐补偿：test_hub / test_time_sync / test_pose_feeder / test_compensator_calibration
- 解析：test_nmea0183 / test_wit_motion / test_realsense / test_stream_lidar_base
- Registry 与底盘：test_lidar/camera/chassis_backend_registry、test_chassis_abstractions、test_jetauto_kinematics、test_l1w_driver

编写约定：Loader 用临时目录写 YAML 并 setenv(AUTODRIVER_PATH)；UDP 驱动用 raw_packet + PushRawPacket，不绑真实网卡；CI 不依赖 USB 相机或真实雷达。

### 图 7-4 · 失败模式总表

![失败模式总表](images/diag_adr_7_4.png)

*自制图：依据 docs/source/04_Running 与 autodriver 源码整理*

**图解读**：排障证据优先级：/diagnostics 丢帧统计 > 进程日志 > 通道 echo > 配置文件。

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

## 总结与下一步

- autodriver = 传感 HAL + 底盘 HAL + 手柄遥操，统一 YAML 配置 → 采集/执行 → Autolink
- 双域边界：SensorManager/SensorDriver 与 ChassisManager/ChassisDriver 同进程互不 include SDK
- 分层与 Registry：Module 固定、Driver 按厂商插拔，宏注册 + 别名，缺 SDK 返回 nullptr 不阻碍编译
- 数据流：热路径经 SampleSink/Publisher 双通道发布，对齐旁路可选，丢帧统计上报 /diagnostics
- 底盘：六概念、八通道、SafetyGate 在驱动之前限幅与看门狗；stub/jetauto/l1w 三种 backend 只换驱动不改通道
- 实机走 launch/DAG 多进程隔离，主 YAML 保持 chassis.enable: false；先 stub 联调再上硬件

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

*本教程由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件。*

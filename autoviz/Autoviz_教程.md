# Autoviz 可视化教程

> 直连通道 · 显示项 · 预设配置 · 渲染架构 · 插件机制

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/src/autoviz |
| 参考文档 | docs/source/13_Visualization/00_guide.md ~ 09_survey.md |
| 前置知识 | Autolink 通道概念、Qt / Ogre 基础（架构章） |
| 建议学时 | 1.5 小时 |

## 导读

用法只有一条主线：选对预设 → 看到图 → 没看到图时按五步排查。教程因此把「两分钟看到第一个画面」放在最前，把配置与显示项讲成「你要看的数据该配哪个显示项」，架构与队列深度放在后面解释「为什么画面卡、为什么丢帧」。无图形环境、远程桌面、点云样式调不调得动，都给了判据。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

## 目录

1. [第 1 章 认识 Autoviz](#第-1-章-认识-autoviz)
2. [第 2 章 快速开始](#第-2-章-快速开始)
3. [第 3 章 显示数据类型](#第-3-章-显示数据类型)
4. [第 4 章 配置说明](#第-4-章-配置说明)
5. [第 5 章 架构设计](#第-5-章-架构设计)
6. [第 6 章 autoviz 使用](#第-6-章-autoviz-使用)
7. [第 7 章 实战与排错](#第-7-章-实战与排错)

### 图 0-1 · 六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合

![六个问题一张图：是什么、解决什么问题、有什么好处、给谁用、怎么用、和谁配合](images/diag_av_sixq.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

导读图。左列：是什么——直连 Autolink 通道的三维可视化：预设 → 显示项 → 画面；解决什么问题——通道有数据却看不见几何、语义与坐标变换对不对；有什么好处——直连零转换、8 份预设、68 个显示项、丢帧不排队。右列：给谁用——调车看代价地图与路径、建图观察、SLAM 调试、雷达检查；怎么用——autoviz --config <预设>；无图形环境 AUTOVIZ_SOFTWARE_GL=1；和谁配合——autolink 供通道、automsgs 定类型、autonomy 出算法。右侧标出展开章节；先看总图，再按章深入。

### 图 0-2 · 是什么：直连 Autolink 通道的三维可视化

![是什么：直连 Autolink 通道的三维可视化](images/diag_av_what.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

链路：Autolink 通道（Reader 回调 只入队不解析） → 桥接队列（有界队列 超限丢最旧） → 界面线程（Qt6 onUpdate 每帧取最新） → 显示项 + TF（反序列化 坐标变换） → Ogre 出图（OpenGL 3D 视口）。五条特征：直连通道——只有 autoviz 直接消费 Autolink 通道，无转换层；预设驱动——--config 选 .autoviz：8 份预设，Displays 列表决定画什么；五类数据——位姿 / 几何 / 地图 / 语义 / 状态，各有对应显示项；丢帧不排队——队列深度缺省 1，takeLatest：画面永远对应最新世界；插件化——displays 46 + tools 15 + view_controllers 7 = 68 个目录。关键数字：8 份预设——default 14 项 · navigation 22 项 · atlas 11 项；68 个插件目录——displays 46 · tools 15 · view_controllers 7；3 条线程域——回调线程 · 界面线程 · Ogre 渲染线程。边界：autoviz 只读通道、只画图；不发布控制指令，不做算法。

### 图 0-3 · 解决什么问题：六个现场，每个坑对应一条机制

![解决什么问题：六个现场，每个坑对应一条机制](images/diag_av_pain.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

六组对应：通道有数据，不知道几何对不对 —— 直连通道的显示项：订阅即画，得到「位置、形状、姿态一眼可见」；转 Foxglove / RViz2 要桥接或转换 —— autoviz 直连，无转换层，得到「少一层延迟与额外进程」；画面卡顿，不知是不是发布端慢 —— 有界队列 + 每帧取最新，得到「渲染慢不影响发布端」；退出时 GLX / Ogre 崩溃 —— 六步关闭顺序，得到「退出不崩」；无 GPU 的容器 / 远程起不来 —— AUTOVIZ_SOFTWARE_GL=1 走软件 GL，得到「无图形环境也能出图」；显示项不够用 —— 插件机制：displays / tools / view_controllers，得到「按约定加一个显示项」。共同机制：画面永远对应最新世界，不追历史；渲染慢不等于发布慢。

### 图 0-4 · 有什么好处：六条收益与代价

![有什么好处：六条收益与代价](images/diag_av_benefit.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

六条收益：直连零转换——只有 autoviz 直接消费 Autolink 通道，延迟最低；预设即布局——8 份预设：default 14 项、navigation 22 项，复制一份改通道即可；显示项齐全——68 个插件目录：displays 46、tools 15、view_controllers 7；丢帧不排队——队列深度缺省 1，takeLatest：画面永远对应最新世界；退出不崩——六步关闭顺序：停定时器 → 断信号 → 解绑 → 销毁窗口 → 卸 Ogre → 释放；可自动化——AUTOVIZ_SMOKE_QUIT_MS / SPLIT_MS 走正常 closeEvent，可做 CI 冒烟。代价：需要图形环境（或软件 GL）；插件 ABI 与 RViz 不同，不能直接复用 RViz 插件。

### 图 0-5 · 给谁用：六类角色，各看各的一张图

![给谁用：六类角色，各看各的一张图](images/diag_av_who.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

六类角色与第一站：调车 / 导航调试（navigation 预设：看代价地图、路径、激光，第 2、4 章）；建图观察（cartographer 预设：栅格、扫描、子图同屏，第 2、4 章）；视觉 / 激光 SLAM（atlas / argus 预设：轨迹与点云，第 4 章）；雷达调试（radar 预设：RadarScan / Tracks / Fov，第 3、4 章）；显示项扩展（插件机制：按约定注册显示项，第 6 章）；值班排障（五步排查：channel list → hz → --config → TF → Ogre 日志，第 7 章）。判断自己属于哪类：看你现在手头是「调车」「建图」「看雷达」还是「画面没东西」。

### 图 0-6 · 怎么用：四件事，四条路径

![怎么用：四件事，四条路径](images/diag_av_how.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

四条路径（入口 → 通过判据）：1 看到第一个画面——选预设启动，确认 3D 视口出图，入口 autoviz --config autoviz/config/default.autoviz，通过判据「3D 视口出图，面板有数据」；2 换场景预设——按任务换 .autoviz，Displays 列表生效，入口 --config autoviz/config/navigation.autoviz，通过判据「Displays 列表与通道生效」；3 无图形环境——强制软件 GL，容器 / 远程也能出图，入口 AUTOVIZ_SOFTWARE_GL=1 autoviz --config ...，通过判据「软件 GL 出图」；4 画面没东西——五步排查：通道 → 频率 → 预设 → TF → Ogre，入口 autolink channel list / hz / AUTOVIZ_OGRE_LOG_INFO=1，通过判据「定位到某一层」。所有路径的前提：先确认通道有数据（autolink channel list / hz），再谈界面。

### 图 0-7 · 和谁配合：上下游都是标准接口

![和谁配合：上下游都是标准接口](images/diag_av_integ.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

配合关系：autolink 给它「通道数据（Reader 回调入队）」，收它「订阅（通道名 + 类型）」；automsgs 给它「消息类型定义（反序列化依据）」，收它「按类型解码」；autonomy 给它「定位 / 规划 / 控制输出通道」，收它「——（只读）」；autodriver / autosim 给它「传感器与仿真通道」，收它「——（只读）」；远程客户端 给它「——」，收它「内嵌 WS 服务器（自有帧格式）」。要点：通道名与消息类型由 autolink 与 automsgs 约定；autoviz 只消费，不生产。

### 图 0-8 · 使用者导航：按你要做的事找章节

![使用者导航：按你要做的事找章节](images/diag_av_nav.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。两分钟看到第一个画面 → 第 2 章 → autoviz --config autoviz/config/default.autoviz → 3D 视口出图；换一个场景预设 → 第 2、4 章 → --config 换预设 → Displays 列表生效；无图形环境 / 远程 → 第 2 章 · GL 判定 → AUTOVIZ_SOFTWARE_GL=1 → 软件 GL 出图；画面没东西 → 第 7 章 · 五步排查 → channel list → hz → --config → TF → Ogre 日志 → 定位到某一层；加一个显示项 → 第 6 章 · 插件机制 → 按插件约定注册 → 面板里能选到。第一次用按从上往下走（第 2 章看到第一个画面）；已经在用，直接按任务跳章。

---

## 第 1 章 认识 Autoviz

*三种可视化工具的能力边界、数据来源与分工*

看什么该用哪个工具？答案取决于「是否直连通道」。只有 autoviz 直接消费 autolink 通道，其余两者都需要转换层。

### 图 1-1 · 三种工具能力对照

![三种工具能力对照](images/diag_av_1_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：三条转换路径都会引入延迟与额外进程，因此它们适合「看」，不适合「测」。

**图中要点**：

| 能力 | autoviz | Foxglove | RViz2 |
|---|---|---|---|
| 直连本栈通道 | 支持 | 经桥接 | 需转换 |
| 3D 场景 | 支持 | 支持 | 支持 |
| 自定义面板 | 支持 | 有限 | 插件形式 |
| 远程访问 | 需自建 | 原生支持 | 不支持 |
| 依赖 | Qt 与图形栈 | 浏览器 | ROS 2 |

### 图 1-2 · 同一条通道，四条到达屏幕的路径

![同一条通道，四条到达屏幕的路径](images/fig_viz_paths.png)

*图源：docs/source/13_Visualization/images/fig_viz_paths.png*

四条路径的共同起点都是 autolink 通道，差别全在「通道之后」：autoviz 直连不转换；autoviz 内嵌 WS 服务器（自有帧格式）给远程客户端；桥接转 Foxglove（协议不同，需另写转换）；自写转换器转 ROS IDL 话题给 RViz2。后三条各多一层，都会引入延迟与额外进程，因此适合「看」不适合「测」。RViz2 那条要同时换传输、消息与坐标系，只在已引入 ROS 2 时才值得。注意：RTPS 上的 UnderlayMessage 不是 ROS 消息，转发字节没有用；内嵌 WS 服务器也不是 Foxglove 服务端。

### 图 1-3 · 三条链路里转换器分别站在哪一端

![三条链路里转换器分别站在哪一端](images/fig_foxglove_paths.png)

*图源：docs/source/13_Visualization/images/fig_foxglove_paths.png*

三行是同一条通道接 Foxglove 的三种接法：内嵌服务端（autoviz 起 --ws-port）、反过来做客端（--bridge-url 连远端 bridge）、独立桥接进程。判断只需问一句「WebSocket 服务端在哪台机器上」：在本机就配 --ws-port，在远端就配 --bridge-url。只有中间一行需要令牌文件（--bridge-token-file），且要求 wss:// 或回环地址，明文 ws:// 配令牌会被拒。

### 图 1-4 · 同一条通道，四条到达屏幕的路径

![同一条通道，四条到达屏幕的路径](images/diag_av_1_4.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：第二行的内嵌服务器是 autoviz 自己的通道转发，帧格式与 schema 编码都不同，接 Foxglove 客户端需要一层适配。

**图中步骤**：

1. **autoviz 直连** — 通道 → autoviz，无转换，延迟最低。
2. **内嵌 WS 服务器** — autoviz 自有帧格式 → 远程客户端；不是 Foxglove 服务端。
3. **桥接 → Foxglove** — 协议不同，需要另写转换。
4. **转换器 → RViz2** — 要同时换传输、消息与坐标系；RTPS 上的 UnderlayMessage 不是 ROS 消息，转发字节没有用。

### 图 1-5 · autoviz 的五个模块

![autoviz 的五个模块](images/diag_av_1_5.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：五个模块中，显示项数量最多，也最常被扩展。新增数据类型时通常需要新增对应的显示项。

**图中要点**：

- **插件与显示项**：订阅通道并绘制：plugins/displays 46 个目录、tools 15、view_controllers 7。
- **渲染**：场景图与 OpenGL（Ogre），负责 3D 场景绘制。
- **界面**：面板、菜单、配置，Qt 6 管事件循环。
- **变换**：坐标系查询与 TF 树。
- **桥接**：与 autolink 通道系统对接，含内嵌 WebSocket 服务。
- **显示项规模**：按数据类型组织，覆盖位姿、几何、地图、语义、状态五类，共数十个。

### 图 1-6 · Autoviz 五个模块与数据流

![Autoviz 五个模块与数据流](images/diag_autoviz_arch.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

Autoviz 按五个模块划分职责。桥接层对接 Autolink 通道：Reader 回调只把原始字节 push 进 MessageQueue，不解析、不加锁；队列有上限，超限丢最旧的一条，绝不阻塞发布端；此外还内嵌 WebSocket 服务，用自有帧格式给远程客户端，不是 Foxglove 服务端。界面层是 Qt 6：事件循环驱动 onUpdate 每帧执行，反序列化也在 UI 线程完成，面板、菜单与配置都在这一层。显示项插件层是 plugins/displays（46 个目录）、tools（15 个）与 view_controllers（7 个）：按数据类型订阅通道并声明绘制方式，覆盖位姿、几何、地图、语义、状态五类数据。变换层做 TF 树查询与 fixed_frame 坐标转换，并校验消息类型与坐标系是否匹配；TF 缺失时打印 TF missing 并跳帧。渲染层基于 Ogre：把场景图用 OpenGL 画到 3D 视口，跟随 Ogre 渲染节拍；无图形环境时走软件 GL。五个模块由预设 YAML（--config 选择）驱动：Displays 条目、CurrentView 与全局设置决定有哪些显示项、各订哪条通道。遇到「没有画面」按五步排查：channel list 确认通道存在 → channel hz 确认有数据 → --config 核对预设 → TF 与 fixed_frame 是否覆盖 → Ogre 日志与软件 GL。

### 图 1-7 · 与命令行的分工

![与命令行的分工](images/diag_av_1_7.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：前两行问题用 `autolink channel` 系列命令，后两行才需要打开界面。

**用命令行（autolink）**：

- 有没有数据：channel list
- 频率对不对：channel hz
- 内容是什么：channel echo
- 只读操作，可重复

**用可视化（autoviz）**：

- 几何对不对：位置、形状、姿态
- 语义对不对：检测框、标记、地图
- 坐标变换是否正确
- 需要界面与图形环境

---

## 第 2 章 快速开始

*两分钟内看到第一个画面，并确认它显示的是真实数据*

三步分别是：二进制可见、库路径正确、加载预设布局。没有数据时画面是空的，不要误判成「装错了」。

### 三步启动

```bash
export PATH="$PWD/build/release/bin:$PATH"
source scripts/setup_environment.bash
autoviz --config autoviz/config/default.autoviz
```

**要点**

- 第一条：二进制可见
- 第二条：库路径正确
- 第三条：加载预设布局
- 前置：已编译出 autoviz；有图形环境或走 headless；有数据源或录制文件

不确定用哪个预设时先用 `default`，再手工添加显示项。

### 图 2-1 · 预设的选择

![预设的选择](images/diag_av_2_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：预设是纯文本配置，复制一份改通道即可得到自己的布局；面板布局、相机视角、显示项开关都会随预设保存。

**图中要点**：

| 场景 | 预设 |
|---|---|
| 不知道开哪个 | default |
| 导航调参 | navigation |
| 建图 | cartographer |
| 视觉 SLAM | atlas |
| 激光惯性 | argus |
| 探索 | far_planner |
| 雷达 | radar |

### 图 2-2 · 无图形环境：GL 后端判定

![无图形环境：GL 后端判定](images/diag_av_2_2.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

顺序固定：显式软件请求 > 显式硬件 opt-in > 显式关闭软件 > 按环境给默认值

**图解读**：容器里没设这些变量、又拿不到 GPU 上下文，是最常见的「启动即崩」。软件渲染是这类环境下唯一可行路径，帧率会明显低于宿主。

**图中要点**：

| 变量 | 作用 |
|---|---|
| AUTOVIZ_SOFTWARE_GL | 真 → 强制软件；0 或空 → 明确关掉软件 |
| LIBGL_ALWAYS_SOFTWARE | 同上，Mesa 的标准变量 |
| AUTOVIZ_USE_HARDWARE_GL | 真 → 用系统 glvnd，跳过容器默认 |

### 图 2-3 · autoviz 选哪个 GL 后端

![autoviz 选哪个 GL 后端](images/fig_gl_backend.png)

*图源：docs/source/13_Visualization/images/fig_gl_backend.png*

autoviz 自己决定用软件还是硬件 GL，判断顺序固定：显式软件请求（AUTOVIZ_SOFTWARE_GL 或 LIBGL_ALWAYS_SOFTWARE 为真）> 显式硬件 opt-in（AUTOVIZ_USE_HARDWARE_GL 为真，走系统 glvnd）> 显式关闭软件（变量为 0 或空）> 按环境给默认值：容器内默认 Mesa llvmpipe，宿主默认系统 glvnd。没有 X 或 Wayland 时仍需要显示服务：容器挂载显示套接字或起 Xvfb；这类环境下软件渲染是唯一路径，帧率明显低于宿主。

### 图 2-4 · 期望画面与添加显示项

![期望画面与添加显示项](images/diag_av_2_4.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：通道名拼错时对照 `autolink channel list` 确认名字。这是添加显示项最容易错的一步。

**图中要点**：

| 检查 / 步骤 | 判据 / 操作 |
|---|---|
| 网格 | 出现在世界原点 |
| 机器人模型 | 位姿随实际移动变化 |
| 激光或点云 | 与场景几何吻合 |
| 面板 | 通道列表有数据 |
| 步骤 1–2 | 打开显示项面板，选择类型（位姿、激光、地图等） |
| 步骤 3 | 指定通道名——拼错时不报错，只是空白 |
| 步骤 4 | 设置坐标系与颜色 |

### 图 2-5 · 性能调优

![性能调优](images/diag_av_2_5.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：点云显示项的 `decay_time` 调大后会保留历史帧，代价是每帧要处理最多 64 条点云。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 画面卡顿 | 点云过大 | 降低采样或关闭部分显示项 |
| 启动慢 | 加载大量资源 | 用精简预设 |
| 内存增长 | 历史数据累积 | 缩短保留时长 |

---

## 第 3 章 显示数据类型

*五类数据对应五种视觉编码：位置、形状、面积、标签、文本*

显示项按数据类型划分。理解类型与绘制方式的关系，能快速判断「这个量该用哪个显示项」。

### 图 3-1 · 五类数据

![五类数据](images/diag_av_3_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：plugins/ 下共 68 个插件目录：displays 46、tools 15、view_controllers 7。

**图中要点**：

| 类别 | 典型消息 | 绘制方式 |
|---|---|---|
| 位姿 | 里程计、位姿、位姿数组 | 坐标轴、箭头、轨迹 |
| 几何 | 激光、点云、路径、多边形 | 点、线、面 |
| 地图 | 占据栅格、代价地图、高程 | 纹理或色块 |
| 语义 | 检测框、掩码、标记 | 框、贴图、文字 |
| 状态 | 诊断、任务、音频事件 | 列表、时间线 |

### 图 3-2 · 五类数据与它们常用的显示项

![五类数据与它们常用的显示项](images/fig_display_types.png)

*图源：docs/source/13_Visualization/images/fig_display_types.png*

插件目录合计 68 个：displays/ 46、tools/ 15、view_controllers/ 7。五类数据对应五种视觉编码：位姿（坐标轴、箭头、轨迹）、几何（点、线、面）、地图（纹理或色块）、语义（框、贴图、文字）、状态（列表、时间线）。选型最容易判断错的地方：带协方差的位姿显示项才能画不确定度椭球；点云的采样设置直接决定帧率；三种「地图」含义不同（占据栅格、代价地图、高程）；fixed_frame 选错会让整个画面一起歪。雷达不归五类：RadarScan 画逐帧回波、RadarTracks 画航迹与编号、RadarFov 不订阅通道而是标尺（max_range、half_fov_deg、half_el_deg）。

### 图 3-3 · 位姿类与几何类

![位姿类与几何类](images/diag_av_3_3.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：第二列的关键是「带不带协方差」：带协方差的显示项可以画出不确定度椭球。

**图中要点**：

| 显示项 | 输入 | 用途 / 注意 |
|---|---|---|
| 里程计 | 位姿加协方差 | 检查定位稳定性；带协方差可画不确定度椭球 |
| 位姿 | 单个位姿 | 标注关键点 |
| 位姿数组 | 位姿序列 | 看历史轨迹 |
| 激光 | 扫描 | 需要正确的角度与量程 |
| 点云 | 点集 | 点数决定帧率；采样设置直接决定可用性 |
| 路径 | 位姿序列 | 需要正确的坐标系 |
| 多边形 | 顶点序列 | 用于区域与轮廓 |

### 图 3-4 · 雷达专用显示项

![雷达专用显示项](images/diag_av_3_4.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

雷达数据是「距离—方位」极坐标，画法与激光不同

**图解读**：`radar.autoviz` 把固定帧设成 `radar_link`、相机设成 `TopDownOrtho`，正是为了让俯视图与框对齐。`RadarScan` 的 `color_transform` 有四个取值：Flat、Range、Amplitude、Doppler，默认按距离着色。

**图中要点**：

| 显示项 | 通道与消息 | 画什么 |
|---|---|---|
| RadarScan | /radar/front/scan，sensor_msgs.RadarScan | 逐帧回波点，按距离与强度着色 |
| RadarTracks | /radar/front/tracks，sensor_msgs.RadarTracks | 航迹与编号，可按分类着色 |
| RadarFov | 无通道 | 视场框，由 max_range、half_fov_deg、half_el_deg 决定 |

### 图 3-5 · 地图类、语义类与状态类

![地图类、语义类与状态类](images/diag_av_3_5.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：代价地图颜色深浅表示通行成本，不是障碍本身——这是最容易误读的一项。

**图中要点**：

| 类别 | 显示项 | 输入 / 用途 |
|---|---|---|
| 地图 | 占据栅格 | 二值或概率栅格，检查建图 |
| 地图 | 代价地图 | 分层代价，检查膨胀与障碍；显示的是「代价」不是「障碍」 |
| 地图 | 高程 | 多层网格，检查地形 |
| 语义 | 检测框 | 框与类别，检查感知 |
| 语义 | 掩码 | 二值图，检查分割；错位说明预处理或还原有偏移 |
| 语义 | 标记 | 通用标记，自定义标注 |
| 状态 | 诊断 / 任务 / 音频 | 健康状态、任务状态机、唤醒与播报事件 |

### 图 3-6 · 类型与坐标系的匹配

![类型与坐标系的匹配](images/diag_av_3_6.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：坐标系是可视化正确性的地基：显示项都依赖 TF 树把数据变到固定帧下。

**图中要点**：

- 位姿、激光、点云、路径都需要转到世界系绘制
- fixed_frame 选错会让整个画面一起歪
- TF 缺失时显示项打一条 TF missing 并跳帧
- 掩码需要与图像对齐，错位说明预处理或还原有偏移
- 代价地图显示「通行成本」而非「障碍」，误读会导致穿墙判断错误

---

## 第 4 章 配置说明

*预设文件描述布局：有哪些显示项、各订阅哪条通道、用什么颜色与尺寸*

不带 --config 启动时读 default.autoviz，仓库另有 7 份按场景准备的预设。一份预设由面板、场景与外壳三层组成，别把三层混成一层。

### 图 4-1 · 预设的三层结构

![预设的三层结构](images/diag_av_4_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：八份预设的 3D 显示项数量差别很大，这是选预设时最直观的指标。

**图中要点**：

| 层 | 顶层键 | 作用 |
|---|---|---|
| 面板 | ChannelGraphPanels、ChannelsBrowser、ImagePanels、PlotPanels | 停靠面板的默认状态 |
| 面板 | PublishPanels、RawMessages、TeleopPanels、TfTreePanels | 发布、原始消息、遥控与 TF 树 |
| 场景 | Displays、CurrentView、Views | 3D 显示项列表、相机与命名视图 |
| 外壳 | Global、Window、Toolbar、Tools | 全局设置、窗口布局与工具栏 |

### 图 4-2 · 三层结构：面板段、相机与 Displays 列表；右表是八份预设各自的显示项数量

![三层结构：面板段、相机与 Displays 列表；右表是八份预设各自的显示项数量](images/fig_autoviz_config.png)

*图源：docs/source/13_Visualization/images/fig_autoviz_config.png*

一份 .autoviz 预设分三层，别混成一层：面板段（ChannelGraphPanels、ChannelsBrowser、ImagePanels、PlotPanels、PublishPanels、RawMessages、TeleopPanels、TfTreePanels）描述停靠面板默认状态；场景段（Displays、CurrentView、Views）描述 3D 显示项列表、相机与命名视图；外壳段（Global、Window、Toolbar、Tools）描述全局设置与窗口布局。八份预设的 3D 显示项数量差别很大：default 14、navigation 22、atlas 11、argus 10、cartographer 6、argus_traj 3、far_planner 7、radar 6——这是选预设最直观的指标。Displays 条目字段：Name（可重复）、Type（如 PointCloud2/Path/Map，未知类型不加载）、Channel（空串表示不订阅，只画静态元素）、Enabled、Properties（颜色、线宽、reference_frame 等，缺省用类型默认值）。

### 图 4-3 · 八份预设与显示项数量

![八份预设与显示项数量](images/diag_av_4_3.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：`argus_traj.autoviz` 是估计轨迹与真值轨迹两条 Path 加一层 Grid，用于轨迹评估。

**图中要点**：

| 文件 | 面向 | 3D 显示项 |
|---|---|---|
| default.autoviz | 通用 | 14 |
| navigation.autoviz | 导航调车 | 22 |
| atlas.autoviz | 视觉 SLAM | 11 |
| argus.autoviz | 激光惯性 | 10 |
| cartographer.autoviz | 建图 | 6 |
| argus_traj.autoviz | Argus 轨迹对照 | 3 |
| far_planner.autoviz | 探索 | 7 |
| radar.autoviz | 雷达 | 6 |

### Displays 条目与 CurrentView

```yaml
Displays:
  - Name: RobotModel
    Type: RobotModel
    Channel: /joint_states
    Enabled: true
    Properties:
      description_channel: /robot_description
      description_source: Topic
      alpha: 1.0
CurrentView:
  Type: Orbit
  Distance: 25.8
  Pitch: 1.37
  Yaw: -3.095
```

**要点**

- `Name`：显示项名，可重复
- `Type`：显示类型，如 `PointCloud2`、`Path`、`Map`
- `Channel`：订阅通道，空串表示不订阅（如 Grid）
- `Enabled`：关掉后保留配置但不绘制
- `Properties`：颜色、线宽、`reference_frame` 等

显示项字段缺失或写错：未知类型该条目不加载；Channels 为空只画静态元素；Properties 少写用该类型缺省值。`CurrentView` 存相机：`Type` 选 `Orbit` 或 `FPS`，`Distance`、`Pitch`、`Yaw`、`Target` 决定视角；`FocalShapeSize` 是固定尺寸（如 0.05 m），不随距离缩放。

### 图 4-4 · 启动参数（autoviz/main.cpp）

![启动参数（autoviz/main.cpp）](images/diag_av_4_4.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：默认值直接取自 `autoviz/main.cpp` 的 `QCommandLineOption`，不是文档约定。

**图中要点**：

| 参数 | 默认值 | 作用 | 调错的后果 |
|---|---|---|---|
| -c, --config FILE | 空 | 加载 .autoviz 预设 | 文件不存在时静默跳过，得到空布局 |
| -s, --splash-screen PATH | 内置启动图 | 替换启动画面 | 传空字符串即禁用启动图 |
| --no-ws | 关 | 关闭内嵌 WebSocket 服务 | 远端面板不可用 |
| --bridge-url | 空 | ws:// 或 wss://，路径必须是 / | 带查询串或子路径时退出码 2 |
| --bridge-token-file FILE | 空 | 从文件读 Bearer token | 非 WSS 且非回环地址时退出码 2 |

---

## 第 5 章 架构设计

*两个跨线程边界决定稳定性：回调到界面的队列、退出时 GLX 的销毁顺序*

autoviz 是纯 C++ 桌面程序：Qt 管界面与事件循环，Ogre 管渲染，显示项管「一种消息怎么画」。

### 图 5-1 · 数据流：三个线程域

![数据流：三个线程域](images/diag_av_5_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：四个事实决定行为：回调里不解析；队列有上限；每帧只取最新（缺省深度 1）；显示项不加锁（`processMessage` 只被 `onUpdate` 调用）。往回调线程里加一次调用，就要自己补锁。

**图中步骤**：

1. **Reader 回调** — 只产字节、只入队，不解析；`push(原始字节)` 进 MessageQueue。
2. **MessageQueue** — 有上限；超限丢最旧的一条，不阻塞发布端。
3. **onUpdate（UI 线程）** — 每帧 takeLatest 取最新；反序列化在界面线程。
4. **processMessage → 场景** — TF 查询后写入场景图，绘制在 Ogre 的节拍上。

### 图 5-2 · 数据从 Reader 回调到 Ogre 渲染的五步

![数据从 Reader 回调到 Ogre 渲染的五步](images/diag_autoviz_flow.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

一帧数据跨线程只经过一个 MessageQueue。① Reader 回调在回调线程运行：只产字节、push 进队列，不做反序列化，也不加锁。② MessageQueue 是有界队列：超限丢最旧一条，绝不阻塞发布端。③ onUpdate 在 UI 线程每帧执行一次：takeLatest 取最新一帧，缺省深度 1，反序列化同样在 UI 线程。④ processMessage 做 TF 查询与 fixed_frame 转换，把结果写进场景图；显示项不加锁，因为 processMessage 只被 onUpdate 调用；TF 缺失时跳过本帧。⑤ Ogre 按自己的渲染节拍遍历场景图、用 OpenGL 出帧。队列深度由显示项自己声明：ChannelDisplay 缺省为 1（只留最新），PointCloud2Display 为 1 或 64（decay_time > 0 时升到 64），WS 桥接读端为 50（AUTOLINK_PENDING_QUEUE_SIZE 可改）；深度 1 走 takeLatest()，深度大于 1 才按 FIFO 排空。由此得到一条重要结论：渲染慢不等于发布慢——UI 线程忙只会让 onUpdate 少跑、队列超限丢旧帧，发布端从不等任何人，只受自己回调耗时影响；调大队列只增延迟，不降端到端延迟。

### 图 5-3 · 回调入队、界面取最新，以及六步关闭顺序

![回调入队、界面取最新，以及六步关闭顺序](images/fig_autoviz_runtime.png)

*图源：docs/source/13_Visualization/images/fig_autoviz_runtime.png*

四条设计事实决定 autoviz 的行为：回调里不解析（ChannelDisplay::subscribeChannel 只入队，反序列化在界面线程完成）；队列有上限（MessageQueue::setMaxDepth 超限丢最旧一条，不阻塞发布端）；每帧只取最新（messageQueueDepth() 缺省 1，延迟不随积压增长，但不保证每帧都画）；显示项不加锁（processMessage 只在 onUpdate 里被调用，处理始终留在界面线程）。下半部分六张卡是 FrameSession::closeEvent 的真实次序：停 refresh_timer_ → 断开并 block dock/frame 信号 → detachDisplaysFromScene 置空 redraw_callback_ 并禁用显示项 → destroyRenderWindowInEntry(sync=true) → RenderSystem::destroyInstance()（在 X11 还活着时卸 Ogre）→ 释放剩余资源。颠倒任何一步都会在退出时崩溃。

### 图 5-4 · 队列深度：由显示项自己声明

![队列深度：由显示项自己声明](images/diag_av_5_4.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：点云把 `decay_time` 调大后画面会保留历史帧，代价是每帧要处理最多 64 条点云。`setAcceptIncoming(false)` 能整体拒绝入队，但当前唯一调用点恒传 true——窗口最小化只停渲染，不停接收。

**图中要点**：

| 对象 | 深度 | 触发条件 |
|---|---|---|
| ChannelDisplay 缺省 | 1 | 只保留最新样本 |
| PointCloud2Display | 1 或 64 | decay_time > 0 时升到 64 |
| WS 桥接读端 | 50 | AUTOLINK_PENDING_QUEUE_SIZE 可改 |

### 图 5-5 · 队列深度为 1 时的丢帧时序：s133 被覆盖，s200 才被画出

![队列深度为 1 时的丢帧时序：s133 被覆盖，s200 才被画出](images/fig_autoviz_queue.png)

*图源：docs/source/13_Visualization/images/fig_autoviz_queue.png*

一次 120 ms 的长帧期间到达 s133 与 s200：深度为 1 时 s133 被覆盖，260 ms 处直接画 s200，画面始终对应最新世界；深度为 3 时三帧都会画出，但 s133 晚了 127 ms 才显示，画面在追过去的时刻。深度由显示项自己声明而非全局：ChannelDisplay 缺省 1（takeLatest）；PointCloud2Display 在 decay_time > 0 时升到 64（每帧最多处理 64 条点云，内存与绘制量按停留时间线性增长）；WS 桥接读端 50，可用 AUTOLINK_PENDING_QUEUE_SIZE 修改。深度 1 走 takeLatest()，深度大于 1 才 while(pop()) 排空有界 FIFO。调车看实时性用默认 1；逐帧回放才调大。

### 图 5-6 · 显示项生命周期

![显示项生命周期](images/diag_av_5_6.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：重试节流是 `kSubscribeRetryFrames` 控制的：早期实现每帧都对无效通道调一次 `CreateReader`，界面会卡住。

**图中要点**：

| 阶段 | 关键动作 | 失败表现 |
|---|---|---|
| 创建 | 按配置建显示项、订通道 | 通道名写错时每 30 帧重试一次 |
| 更新 | onUpdate 取队列、processMessage | TF 缺失时打一条 TF missing 并跳帧 |
| 禁用 | setEnabled(false)、退订 | 不禁用就拆场景会读到悬空指针 |
| 销毁 | 释放几何、纹理 | 漏释放时长时间运行内存持续上涨 |

### 图 5-7 · 六步关闭顺序（FrameSession::closeEvent）

![六步关闭顺序（FrameSession::closeEvent）](images/diag_av_5_7.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：第 3 步两个空赋值的作用是「断开同步重绘」：显示项被禁用时若仍触发 `request_redraw`，会在拆场景过程中重入渲染。第 6 步用 `_exit` 而不是 return：干净清理后返回 main 仍会跑 GL 库的静态析构，在部分驱动上 abort 或 SIGSEGV。

**图中要点**：

| 步 | 动作 | 为什么必须在这一位 |
|---|---|---|
| 1 | refresh_timer_.stop() | 停掉定时器，避免拆到一半又有 onUpdate |
| 2 | 断开 dock → frame 信号并 block | dock 析构回调会访问已销毁的 frame 成员 |
| 3 | detachDisplaysFromScene() | 置空 redraw_callback_，禁用所有显示项 |
| 4 | destroyRenderWindowInEntry(sync=true) | 同步销毁；deleteLater 会把 GLX widget 留给 QObject 析构 |
| 5 | RenderSystem::destroyInstance() | 在 X11 还活着时卸 Ogre，避免驱动卸载期残留 GL |
| 6 | manager->shutdown() 后 _exit(code) | 跳过静态析构，绕开 GL 客户端库的 __cxa_finalize |

### 图 5-8 · 深入：三条不可破坏的线程不变量

![深入：三条不可破坏的线程不变量](images/diag_av_5_8.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

稳定性来自线程边界，不来自分层本身

**图解读**：三条线程不变量：回调只入队不解码（反序列化在界面线程）；每帧只取最新（缺省深度 1）；显示项不加锁（processMessage 只由 onUpdate 在界面线程调用，往回调线程加一次调用就必须自己补锁）。关闭必须按 closeEvent 的六步顺序，颠倒任何一步都会在退出时崩：停定时器、断开 dock→frame 信号并 block、detachDisplaysFromScene 置空 redraw_callback_ 并禁用显示项、同步销毁渲染窗口、X11 还活着时卸 Ogre、释放剩余资源。订阅失败按 kSubscribeRetryFrames = 30 帧节流重试（早期实现每帧重试会卡住界面）。setAcceptIncoming(false) 当前无调用点，最小化只停渲染不停接收。

**图中要点**：

| 不变量 | 代码位置 | 违反后果 | 正确做法 |
|---|---|---|---|
| 回调只入队、不解析 | ChannelDisplay::subscribeChannel | 订阅线程被渲染拖慢 | 反序列化与 processMessage 留在界面线程的 onUpdate |
| 每帧只取最新一帧 | messageQueueDepth() 缺省 1 | 延迟随积压增长 | takeLatest()；逐帧回放才调大深度并接受延迟 |
| 显示项不加锁 | laser_scan_display.cpp 无 mutex | 数据竞争 | processMessage 只在 onUpdate 调用，不加锁是设计前提 |
| 关闭必须按六步 | FrameSession::closeEvent | 退出时 GLX/Ogre 崩溃 | 停定时器 → 断信号 → 解绑显示项 → 同步销毁窗口 → 卸 Ogre → 释放资源 |
| 订阅失败节流重试 | kSubscribeRetryFrames = 30 帧 | 每帧重试会卡住界面 | 按帧计数重试，通道名写错时 30 帧试一次 |

### 冒烟退出与自动化

```bash
# 2 秒后调 QWidget::close()，走正常 closeEvent
AUTOVIZ_SMOKE_QUIT_MS=2000 autoviz --config autoviz/config/default.autoviz

# 布局稳定 N 毫秒后自动左右分屏（截图与冒烟测试）
AUTOVIZ_SMOKE_SPLIT_MS=1500 autoviz --config autoviz/config/navigation.autoviz
```

**要点**

- `AUTOVIZ_SMOKE_QUIT_MS`：定时关窗，走正常退出流程
- `AUTOVIZ_SMOKE_SPLIT_MS`：布局稳定后自动分屏
- 用于 CI 冒烟与截图

冒烟测试走的是与人工关闭相同的 `closeEvent` 路径，因此能覆盖六步关闭顺序。

---

## 第 6 章 autoviz 使用

*显示模型、插件机制、环境变量*

可视化工具要在三种情况下都不崩：数据快于渲染、数据时有时无、没有显卡。前者要求丢帧而不是排队，中者要求显示项能优雅降级，后者要求能退到软件渲染。

### 图 6-1 · 适用场景判断

![适用场景判断](images/diag_av_6_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：理解「丢帧而不是排队」是理解 autoviz 行为的前提：画面永远对应最新世界，不追历史。

**图中要点**：

| 场景 | 结论 | 理由 |
|---|---|---|
| 调车、看代价地图与路径 | 首选 | 预设 navigation 直接可用 |
| 建图过程观察 | 用 cartographer | 栅格、扫描、子图同屏 |
| 服务器或无 GPU 环境 | 用 AUTOVIZ_SOFTWARE_GL=1 | 退到软件 OpenGL |
| 自动化冒烟测试 | 用 AUTOVIZ_SMOKE_SPLIT_MS | 布局稳定后自动分屏 |
| 需要 RViz 插件生态 | 不适用 | 插件 ABI 与 RViz 不同 |

### 图 6-2 · 插件机制约定

![插件机制约定](images/diag_av_6_2.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：`plugins/displays/` 下已有 44 个带实现的显示项目录（46 个目录减去 common、util 两个公共件），覆盖激光、点云、代价地图、TF、机器人模型、雷达、音频等。

**图中要点**：

| 项 | 约定 |
|---|---|
| 导出符号 | autoviz_register_displays（宏 AUTOVIZ_DISPLAY_PLUGIN_EXPORT） |
| 注册调用 | RegisterDisplayPlugin(registry, type, creator, default_config) |
| 类型标识 | 字符串 typeId()，与配置里的 type 对应 |
| 通道绑定 | channel() / setChannel() |
| 生命周期 | onEnable 订阅、onDisable 退订 |
| 每帧回调 | onUpdate() 取队列、onDraw(SceneOverlay&) 提交几何 |
| 持久化 | load(config) / save(config)，状态随预设保存 |

### 图 6-3 · 环境变量

![环境变量](images/diag_av_6_3.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：`AUTOVIZ_SOFTWARE_GL` 的判定是双向的：显式置 1 强制软件渲染，显式置 0 强制硬件渲染，不设置时按平台默认。

**图中要点**：

| 变量 | 作用 | 什么时候用 |
|---|---|---|
| AUTOVIZ_SOFTWARE_GL | 强制软件 OpenGL（也接受 LIBGL_ALWAYS_SOFTWARE） | 容器、无 GPU 主机、虚拟机 |
| AUTOVIZ_PLUGIN_PATH | 额外的插件搜索路径，冒号分隔 | 插件不在安装目录时 |
| AUTOVIZ_RESOURCE_PATH | 资源（网格、材质）搜索路径 | 自定义资源目录 |
| AUTOVIZ_OGRE_PLUGIN_DIR | Ogre 渲染插件目录 | 自行编译 Ogre 时 |
| AUTOVIZ_COVERAGE_TAB | 启动时打开覆盖率页签 | 路径覆盖调试 |
| AUTOVIZ_SMOKE_SPLIT_MS | 布局稳定 N 毫秒后自动左右分屏 | 截图与冒烟测试 |
| AUTOVIZ_OGRE_LOG_INFO/_WARNING/_ERROR | 打开对应级别的 Ogre 日志 | 排查渲染初始化失败 |

---

## 第 7 章 实战与排错

*把常见现象映射到原因与处理动作*

这一章汇总日常使用 autoviz 最常遇到的问题与排查路径。

### 图 7-1 · 常见问题速查

![常见问题速查](images/diag_av_7_1.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：退出崩溃是本项目最容易踩的坑：Qt 会销毁 widget、Ogre 持有 GLX surface、驱动在进程结束时要卸载，三者顺序错了就会崩。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 启动即崩 | 容器内无 GPU 上下文且未设软件 GL | 设 AUTOVIZ_SOFTWARE_GL=1 |
| 画面全空 | 未指定 --config 或文件不存在 | 显式传 --config，文件缺失会静默跳过 |
| 某个显示项空白 | 通道名拼错 | 对照 autolink channel list 改名 |
| 模型在地图外或悬空 | 变换链缺一段 | 检查 TF 树与 fixed_frame |
| 画面整体歪斜 | fixed_frame 选错 | 改回正确固定帧 |
| 退出时崩溃 | GLX 资源销毁顺序被打乱 | 不要改动六步关闭顺序 |

### 图 7-2 · 五步排查法

![五步排查法](images/diag_av_7_2.png)

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：前两步在命令行解决；后三步才需要打开界面或看日志。

**图中步骤**：

1. **命令行确认** — autolink channel list 确认通道存在。
2. **频率确认** — autolink channel hz 确认有数据在发。
3. **预设确认** — 确认 --config 路径与预设里 Channel 字段。
4. **坐标系确认** — 检查 TF 树与 fixed_frame 是否覆盖该数据。
5. **渲染确认** — 看 Ogre 日志与是否走了软件 GL。

### 图 7-3 · 三条路径与各自多出来的环节

![三条路径与各自多出来的环节](images/fig_viz_hops.png)

*图源：docs/source/13_Visualization/images/fig_viz_hops.png*

三条路径（直连 / 内嵌 WS / 桥接）各自多出来的环节，就是排障时最可能出问题的地方：直连路径看显示项是否订阅了正确通道、msgtype 是否一致；内嵌 WS 路径先看端口（缺省 8765，0 关闭）与令牌；桥接路径看桥接进程是否在跑、schema 编码是否一致。配上命令行分工原则：有没有数据、频率对不对用 autolink channel 系列命令回答；几何对不对、语义对不对才需要打开界面。

---

## 总结与下一步

- autoviz 直连 autolink 通道，是主力可视化工具
- 五类显示数据：位姿、几何、地图、语义、状态，另有雷达专用显示项
- 预设由面板、场景、外壳三层组成，Displays 列表描述每个显示项
- 回调只入队，UI 线程每帧取最新；队列深度默认 1
- 无图形环境设 AUTOVIZ_SOFTWARE_GL=1；退出顺序不要改

---

## 附录

### A. 参考文档

- `docs/source/13_Visualization/00_guide.md` ~ `09_survey.md`
- 源码：`autoviz/plugins/displays/`、`autoviz/ui/`、`autoviz/config/`
- 预设：`autoviz/config/*.autoviz`

### B. 命令速查

~~~bash
export PATH="$PWD/build/release/bin:$PATH"
source scripts/setup_environment.bash
autoviz --config autoviz/config/default.autoviz
AUTOVIZ_SOFTWARE_GL=1 autoviz --config autoviz/config/cartographer.autoviz
AUTOVIZ_SMOKE_QUIT_MS=2000 autoviz --config autoviz/config/default.autoviz
AUTOVIZ_SMOKE_SPLIT_MS=1500 autoviz --config autoviz/config/navigation.autoviz
autoviz --no-ws --config autoviz/config/radar.autoviz
~~~

---

*本教程由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件。*

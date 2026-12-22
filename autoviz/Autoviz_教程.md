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

1. [第 1 章 三种可视化工具应该怎么选？](#第-1-章-三种可视化工具应该怎么选)
   - 三种工具能力边界、数据来源、五个模块、与命令行分工
2. [第 2 章 怎样在两分钟内确认画面显示的是真实数据？](#第-2-章-怎样在两分钟内确认画面显示的是真实数据)
   - 三步启动、预设选择、无图形环境、添加显示项、性能调优
3. [第 3 章 五类数据如何对应五种视觉编码？](#第-3-章-五类数据如何对应五种视觉编码)
   - 五类数据、五种视觉编码、雷达专用、坐标系匹配
4. [第 4 章 一份预设有哪三层，怎么改才生效？](#第-4-章-一份预设有哪三层怎么改才生效)
   - 三层结构、Displays 条目、CurrentView、十一份预设
5. [第 5 章 两个跨线程边界如何决定稳定性？](#第-5-章-两个跨线程边界如何决定稳定性)
   - 数据流、队列深度、显示项生命周期、六步关闭顺序
6. [第 6 章 什么时候该用 autoviz，插件怎么接？](#第-6-章-什么时候该用-autoviz插件怎么接)
   - 适用场景判断、插件机制约定、环境变量
7. [第 7 章 画面异常时怎样把现象映射到原因？](#第-7-章-画面异常时怎样把现象映射到原因)
   - 常见问题速查、五步排查法、三条路径

### 导读 · 图 0-1 六个问题，一张图：Autoviz 是什么、为什么、怎么用

![从使用者视角出发：每个问题一句话答案，右侧标出对应章节](images/diag_av_sixq.png)

**读图结论**：从使用者视角出发：每个问题一句话答案，右侧标出对应章节

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

导读图。六个问题、六句话：是什么——直连 Autolink 通道的三维可视化（预设 → 显示项 → 画面，第 1 章）；解决什么问题——通道有数据却看不见几何、语义与坐标变换对不对（第 1 章）；有什么好处——直连零转换、11 份预设、68 个插件目录、丢帧不排队（第 2、4 章）；给谁用——导航调车看代价地图与路径、建图、SLAM 调试、雷达检查（第 1、6 章）；怎么用——autoviz --config <预设>，无图形环境 AUTOVIZ_SOFTWARE_GL=1（第 2、4 章）；和谁配合——autolink 供通道、automsgs 定类型、autonomy 出算法（第 1、5 章）。先看这张总图，再按章节深入；每一章都是「一张图 + 一句结论」。

### 导读 · 图 0-2 是什么：直连 Autolink 通道的三维可视化

![一条链路：通道 → 桥接入队 → 界面取最新 → 显示项解码 + TF → Ogre 出图](images/diag_av_what.png)

**读图结论**：一条链路：通道 → 桥接入队 → 界面取最新 → 显示项解码 + TF → Ogre 出图

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

链路：Autolink 通道（Reader 回调 只入队不解析） → 桥接队列（有界队列 超限丢最旧） → 界面线程（Qt6 onUpdate 每帧取最新） → 显示项 + TF（反序列化 坐标变换） → Ogre 出图（OpenGL 3D 视口）。五条特征：直连通道——只有 autoviz 直接消费 Autolink 通道，无转换层；预设驱动——--config 选 .autoviz：11 份预设，Displays 列表决定画什么；五类数据——位姿 / 几何 / 地图 / 语义 / 状态，各有对应显示项；丢帧不排队——队列深度缺省 1，takeLatest：画面永远对应最新世界；插件化——displays 46 + tools 15 + view_controllers 7 = 68 个目录。关键数字：11 份预设——default 14 项 · navigation 22 项 · manip 16 项；68 个插件目录——displays 46 · tools 15 · view_controllers 7；3 条线程域——回调线程 · 界面线程 · Ogre 渲染线程。边界：autoviz 只读通道、只画图；不发布控制指令，不做算法。

### 导读 · 图 0-3 解决什么问题：可视化里的六个现场，每个坑对应一条机制

![左边每一个坑，都对应 autoviz 的一条机制和一个确定的结果](images/diag_av_pain.png)

**读图结论**：左边每一个坑，都对应 autoviz 的一条机制和一个确定的结果

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

六组对应（现场 → 机制 → 结果）：通道有数据，不知道几何对不对 —— 直连通道的显示项：订阅即画，得到「位置、形状、姿态一眼可见」；转 Foxglove / RViz2 要桥接或转换 —— autoviz 直连，无转换层，得到「少一层延迟与额外进程」；画面卡顿，不知是不是发布端慢 —— 有界队列 + 每帧取最新，得到「渲染慢不影响发布端」；退出时 GLX / Ogre 崩溃 —— 六步关闭顺序，得到「退出不崩」；无 GPU 的容器 / 远程起不来 —— AUTOVIZ_SOFTWARE_GL=1 走软件 GL，得到「无图形环境也能出图」；显示项不够用 —— 插件机制：displays 等三类插件目录，得到「按约定注册一个显示项」。共同机制：画面永远对应最新世界，不追历史；渲染慢不等于发布慢。

### 导读 · 图 0-4 有什么好处：直连、预设、插件、丢帧不排队

![收益落在使用者手里：开得快、看得对、查得清、退得稳](images/diag_av_benefit.png)

**读图结论**：收益落在使用者手里：开得快、看得对、查得清、退得稳

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

六条收益：直连零转换——只有 autoviz 直接消费 Autolink 通道，延迟最低；预设即布局——11 份预设：default 14 项、navigation 22 项，复制一份改通道即可；显示项齐全——68 个插件目录：displays 46、tools 15、view_controllers 7；丢帧不排队——队列深度缺省 1，takeLatest：画面永远对应最新世界；退出不崩——六步关闭顺序：停定时器 → 断信号 → 解绑 → 销毁窗口 → 卸 Ogre → 释放；可自动化——AUTOVIZ_SMOKE_QUIT_MS / SPLIT_MS 走正常 closeEvent，可做 CI 冒烟。代价：需要图形环境（或软件 GL）；插件 ABI 与 RViz 不同，不能直接复用 RViz 插件。

### 导读 · 图 0-5 给谁用：六类角色，各看各的一张图

![同一个可视化工具，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章](images/diag_av_who.png)

**读图结论**：同一个可视化工具，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

六类角色与第一站：导航调车（navigation 预设：看代价地图、路径、激光，常用 --config navigation.autoviz，第 2、4 章）；建图观察（cartographer 预设：栅格、扫描、子图同屏，第 2、4 章）；视觉 / 激光 SLAM（atlas / argus 预设：轨迹与点云，第 4 章）；雷达调试（radar 预设：RadarScan / Tracks / Fov，第 3、4 章）；显示项扩展（插件机制：按约定注册显示项，入口 plugins/displays/ 新增目录，第 6 章）；值班排障（五步排查：channel list → hz → --config → TF → Ogre 日志，第 7 章）。判断自己属于哪类：看你现在手头是「导航调车」「建图」「看雷达」还是「画面没东西」。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![从「我要做什么」出发：每一张卡片给入口命令或做法，以及怎么算通过](images/diag_av_how.png)

**读图结论**：从「我要做什么」出发：每一张卡片给入口命令或做法，以及怎么算通过

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

四条路径（入口 → 通过判据）：1 看到第一个画面——入口 `autoviz --config autoviz/config/default.autoviz`，通过判据「3D 视口出图，面板有数据」；2 换场景预设——入口 `--config autoviz/config/navigation.autoviz`，通过判据「Displays 列表与通道生效」；3 无图形环境——入口 `AUTOVIZ_SOFTWARE_GL=1`，通过判据「软件 GL 出图」；4 画面没东西——入口 `autolink channel list / hz`，通过判据「定位到通道、频率、预设、TF 或 Ogre 某一层」。所有路径的前提：先确认通道有数据（autolink channel list / hz），再谈界面。

### 导读 · 图 0-7 和谁配合：Autoviz 只读通道，上游都是标准通道

![对上游只说一件事：我订阅通道、按类型解码、画出来；不写通道、不发指令](images/diag_av_integ.png)

**读图结论**：对上游只说一件事：我订阅通道、按类型解码、画出来；不写通道、不发指令

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

配合关系：autolink 给它「通道数据（Reader 回调入队）」，收它「订阅（通道名 + 类型）」；automsgs 给它「消息类型定义（反序列化依据）」，收它「按类型解码」；autonomy 给它「定位 / 规划 / 控制输出通道」，收它「——（只读）」；autodriver / autosim 给它「传感器与仿真通道」，收它「——（只读）」；远程客户端 给它「——」，收它「内嵌 WS 服务器（自有帧格式）」。要点：通道名与消息类型由 autolink 与 automsgs 约定；autoviz 只消费，不生产。

### 导读 · 图 0-8 使用者导航：按你要做的事找章节

![四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过](images/diag_av_nav.png)

**读图结论**：四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。两分钟看到第一个画面 → 第 2 章 → autoviz --config autoviz/config/default.autoviz → 3D 视口出图；换一个场景预设 → 第 2、4 章 → --config 换预设 → Displays 列表生效；无图形环境 / 远程 → 第 2 章 · GL 判定 → AUTOVIZ_SOFTWARE_GL=1 → 软件 GL 出图；画面没东西 → 第 7 章 · 五步排查 → channel list → hz → --config → TF → Ogre 日志 → 定位到某一层；加一个显示项 → 第 6 章 · 插件机制 → 按插件约定注册 → 面板里能选到。第一次用按从上往下走（第 2 章看到第一个画面）；已经在用，直接按任务跳章。

---

## 第 1 章 三种可视化工具应该怎么选？

*能力边界、数据来源与分工：只有 autoviz 直接消费 Autolink 通道*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 三种可视化工具应该怎么选？ |
| 学习目标 | 01. 按是否直连通道选择工具<br>02. 说出 autoviz 五个模块的职责<br>03. 指出 autoviz 与命令行的分工 |
| 前置知识 | Autolink 通道概念；三维可视化与 Qt 基础 |
| 核心概念 | 直连通道 · 三种工具边界 · 五个模块 · 与命令行分工 · 四条数据路径 |
| 机制 | autoviz 用 Qt 管界面、Ogre 管渲染、显示项管消息绘制；另外两种工具需要通过转换层接数据。 |
| 案例 | 图 1-1 对照三种工具能力，图 1-5 / 1-6 给出 autoviz 五个模块与数据流。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题○ 直觉✓ 形式化✓ 例子○ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

看什么该用哪个工具？答案取决于「是否直连通道」。只有 autoviz 直接消费 autolink 通道，其余两者都需要转换层。

### 直觉 · 图 1-1 三种工具能力对照

![只有 autoviz 直接消费通道，其余两者都需要转换层。](images/diag_av_1_1.png)

**读图结论**：只有 autoviz 直接消费通道，其余两者都需要转换层。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：只有 autoviz 直接消费通道，其余两者都需要转换层。三条转换路径都会引入延迟与额外进程，因此它们适合「看」，不适合「测」。

**图中要点**：

| 能力 | autoviz | Foxglove | RViz2 |
|---|---|---|---|
| 直连本栈通道 | 支持 | 经桥接 | 需转换 |
| 3D 场景 | 支持 | 支持 | 支持 |
| 自定义面板 | 支持 | 有限 | 插件形式 |
| 远程访问 | 需自建 | 原生支持 | 不支持 |
| 依赖 | Qt 与图形栈 | 浏览器 | ROS 2 |

### 直觉 · 图 1-2 同一条通道，四条到达屏幕的路径

![四条显示路径都从 autolink 通道出发，差别全在通道之后是否转换、经谁转发。](images/fig_viz_paths.png)

**读图结论**：四条显示路径都从 autolink 通道出发，差别全在通道之后是否转换、经谁转发。

*图源：docs/source/13_Visualization/images/fig_viz_paths.png*

四条显示路径都从 autolink 通道出发，差别全在通道之后是否转换、经谁转发：autoviz 直连不转换；autoviz 内嵌 WS 服务器（自有帧格式）给远程客户端；桥接转 Foxglove（协议不同，需另写转换）；自写转换器转 ROS IDL 话题给 RViz2。后三条各多一层，都会引入延迟与额外进程，因此适合「看」不适合「测」。RViz2 那条要同时换传输、消息与坐标系，只在已引入 ROS 2 时才值得。注意：RTPS 上的 UnderlayMessage 不是 ROS 消息，转发字节没有用；内嵌 WS 服务器也不是 Foxglove 服务端。

### 直觉 · 图 1-3 三条链路里转换器分别站在哪一端

![接 Foxglove 三种接法：内嵌服务端、反向做客端、独立桥接进程。](images/fig_foxglove_paths.png)

**读图结论**：接 Foxglove 三种接法：内嵌服务端、反向做客端、独立桥接进程。

*图源：docs/source/13_Visualization/images/fig_foxglove_paths.png*

接 Foxglove 三种接法：内嵌服务端、反向做客端、独立桥接进程。三种接法是同一条通道接 Foxglove 的三种接法：内嵌服务端（autoviz 起 --ws-port）、反过来做客端（--bridge-url 连远端 bridge）、独立桥接进程。判断只需问一句「WebSocket 服务端在哪台机器上」：在本机就配 --ws-port，在远端就配 --bridge-url。只有中间一行需要令牌文件（--bridge-token-file），且要求 wss:// 或回环地址，明文 ws:// 配令牌会被拒。

### 形式化 · 图 1-4 四条路径的代价对照

![每多一层转换，就多一个进程与一段延迟；直连路径最短，也最适合作为测量基准。](images/diag_av_1_4.png)

**读图结论**：每多一层转换，就多一个进程与一段延迟；直连路径最短，也最适合作为测量基准。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：每多一层转换，就多一个进程与一段延迟；直连路径最短，也最适合作为测量基准。

**四条路径的代价对照**：

| 路径 | 多出来的环节 / 代价 | 适用场景 |
|---|---|---|
| autoviz 直连 | 无转换层：通道 → 显示项 → Ogre；单进程，延迟最低 | 日常查看与测量基准 |
| 内嵌 WS 服务（autoviz） | 自带 WebSocket 转发，13 字节头 + protobuf 自有帧格式，不是 Foxglove 服务端 | 自带远程客户端看同一份画面 |
| 桥接 → Foxglove | 独立桥接进程，换协议与 schema 编码；多进程 + 一层适配 | 已有 Foxglove 工作流 |
| 转换器 → RViz2 | 换传输、换消息类型、换坐标系；RTPS 上的 UnderlayMessage 不是 ROS 消息 | 已引入 ROS 2 才值得 |

判断只看「通道之后是否转换、经谁转发」：多一层转换就多一个进程与一段延迟。

### 形式化 · 图 1-5 autoviz 的五个模块

![五个模块各管一段：桥接、界面、显示项、TF 与 Ogre 渲染；最常扩展的是显示项插件。](images/diag_av_1_5.png)

**读图结论**：五个模块各管一段：桥接、界面、显示项、TF 与 Ogre 渲染；最常扩展的是显示项插件。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：五个模块各管一段：桥接、界面、显示项、TF 与 Ogre 渲染；最常扩展的是显示项插件。

**图中要点**：

- **桥接**：对接 autolink 通道，Reader 回调只入队，内嵌 WebSocket 服务。
- **界面 Qt 6**：onUpdate 驱动每帧，面板、菜单与配置在这一层；反序列化在 UI 线程。
- **显示项插件**：displays 46 个目录、其中 44 个带实现；tools 15、view_controllers 7。
- **变换 TF**：TF 树查询与 fixed_frame 坐标转换；缺失时打 TF missing 并跳帧。
- **渲染 Ogre**：场景图 → OpenGL，3D 视口与几何 / 纹理；无 GPU 走软件 GL。

扩展点最常落在显示项插件：新增数据类型通常新增一个显示项，而不是改桥接或渲染。

### 边界 · 图 1-6 Autoviz 架构：五个模块，一条从通道到屏幕的链

![桥接只管收字节，界面线程按帧取最新，显示项插件把消息写成场景图，渲染按 Ogre 节拍出图](images/diag_autoviz_arch.png)

**读图结论**：桥接只管收字节，界面线程按帧取最新，显示项插件把消息写成场景图，渲染按 Ogre 节拍出图

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

Autoviz 按五个模块划分职责。桥接层对接 Autolink 通道：Reader 回调只把原始字节 push 进 MessageQueue，不解析、不加锁；队列有上限，超限丢最旧的一条，绝不阻塞发布端；此外还内嵌 WebSocket 服务，用自有帧格式给远程客户端，不是 Foxglove 服务端。界面层是 Qt 6：事件循环驱动 onUpdate 每帧执行，反序列化也在 UI 线程完成，面板、菜单与配置都在这一层。显示项插件层是 plugins/displays（46 个目录）、tools（15 个）与 view_controllers（7 个）：按数据类型订阅通道并声明绘制方式，覆盖位姿、几何、地图、语义、状态五类数据。变换层做 TF 树查询与 fixed_frame 坐标转换，并校验消息类型与坐标系是否匹配；TF 缺失时打印 TF missing 并跳帧。渲染层基于 Ogre：把场景图用 OpenGL 画到 3D 视口，跟随 Ogre 渲染节拍；无图形环境时走软件 GL。五个模块由预设 YAML（--config 选择）驱动：Displays 条目、CurrentView 与全局设置决定有哪些显示项、各订哪条通道。遇到「没有画面」按五步排查：channel list 确认通道存在 → channel hz 确认有数据 → --config 核对预设 → TF 与 fixed_frame 是否覆盖 → Ogre 日志与软件 GL。

### 验证 · 图 1-7 与命令行的分工

![有没有数据、频率对不对交给 autolink channel 命令；几何与语义对不对才需要打开界面。](images/diag_av_1_7.png)

**读图结论**：有没有数据、频率对不对交给 autolink channel 命令；几何与语义对不对才需要打开界面。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：有没有数据、频率对不对交给 autolink channel 命令；几何与语义对不对才需要打开界面。

**用命令行（autolink）**：

- 有没有数据：channel list
- 频率对不对：channel hz
- 内容是什么：channel echo
- 只读、可重复，不需要图形环境

**用可视化（autoviz）**：

- 几何对不对：位置、形状、姿态
- 语义对不对：检测框、标记、地图
- 坐标变换是否正确：TF 与 fixed_frame
- 需要界面与图形环境（或软件 GL）

分工原则：能在命令行确认的事实，不要靠盯画面猜；几何与语义才需要打开界面。

---

### 小结 · 第 1 章复盘：认识 Autoviz

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 数据未经转换直接上屏 | Qt + Ogre + 显示项直连 Autolink Reader | 图 1-6 数据流核对 |
| 工具选择有依据 | 按是否直连通道划分能力边界 | 图 1-1 对照表核对 |

**常见误解**

- × 把 autoviz 当成离线回放工具
- × 忽略转换层，以为所有工具都直连通道

**验证判据**

- ✓ 为三种场景各选一个工具并说明理由
- ✓ 画出 autoviz 五个模块
- ✓ 说出命令行与 autoviz 各自适合的任务

**本章总结**

选工具先看数据从哪里来：直连 autolink 通道的只有 autoviz，其余都要经过转换层。

**遗留问题与待确认**

- 图 1-5 侧重五个模块职责，图 1-6 侧重模块间数据流，后续如整合可合并

**下一章**：[第 2 章 怎样在两分钟内确认画面显示的是真实数据？](#第-2-章-怎样在两分钟内确认画面显示的是真实数据)

---

## 第 2 章 怎样在两分钟内确认画面显示的是真实数据？

*三步启动、预设选择、无图形环境、添加显示项与性能调优*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 怎样在两分钟内确认画面显示的是真实数据？ |
| 学习目标 | 01. 按三步看到第一个画面<br>02. 按场景选择预设<br>03. 用 GL 后端判定处理无图形环境 |
| 前置知识 | 第 1 章工具边界；基础 Linux 图形环境概念 |
| 核心概念 | 三步启动 · 预设选择 · GL 后端判定 · 添加显示项 · 性能调优 |
| 机制 | 先确认二进制可见、库路径正确，再加载预设布局；无显示时按 GL 后端判定退到软件渲染。 |
| 案例 | 代码页给出三步启动，图 2-2 / 2-3 给出无图形环境的 GL 后端判定路径。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

三步分别是：二进制可见、库路径正确、加载预设布局。没有数据时画面是空的，不要误判成「装错了」。

### 问题 · 三步启动

**终端 · 三步启动**

~~~bash
export PATH="$PWD/build/release/bin:$PATH"
source scripts/setup_environment.bash
autoviz --config autoviz/config/default.autoviz
~~~

**要点**

- 第一条：二进制可见
- 第二条：库路径正确
- 第三条：加载预设布局
- 前置：已编译出 autoviz；有图形环境或走 headless；有数据源或录制文件

不确定用哪个预设时先用 `default`，再手工添加显示项。

### 形式化 · 图 2-1 预设的选择

![预设是纯文本配置：复制一份改通道即可得到自己的布局，面板、相机与显示项开关都随预设保存。](images/diag_av_2_1.png)

**读图结论**：预设是纯文本配置：复制一份改通道即可得到自己的布局，面板、相机与显示项开关都随预设保存。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：预设是纯文本配置：复制一份改通道即可得到自己的布局，面板、相机与显示项开关都随预设保存。

**图中要点**：

| 场景 | 预设 | 3D 显示项 |
|---|---|---|
| 不知道开哪个 | default | 14 |
| 导航调车 | navigation | 22 |
| 建图 | cartographer | 6 |
| 视觉 SLAM | atlas | 11 |
| 激光惯性 | argus | 10 |
| Voxel-SLAM（Avia） | argus_avia | 10 |
| Voxel-SLAM（Mid-360） | argus_mid360 | 9 |
| Argus 轨迹对照 | argus_traj | 3 |
| 探索 | far_planner | 7 |
| 机械臂抓取 | manip | 16 |
| 雷达 | radar | 6 |

十一份预设都在 config/ 下；不确定时从 default 起步。

### 形式化 · 图 2-2 无图形环境：GL 后端判定

![顺序固定：显式软件请求 → 显式硬件 opt-in → 显式关闭软件 → 按环境给默认值。](images/diag_av_2_2.png)

**读图结论**：顺序固定：显式软件请求 → 显式硬件 opt-in → 显式关闭软件 → 按环境给默认值。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：顺序固定：显式软件请求 → 显式硬件 opt-in → 显式关闭软件 → 按环境给默认值。容器里没设这些变量、又拿不到 GPU 上下文，是最常见的「启动即崩」。

**图中要点**：

| 变量 | 作用 |
|---|---|
| AUTOVIZ_SOFTWARE_GL | 真 → 强制软件；0 或空 → 明确关掉软件 |
| LIBGL_ALWAYS_SOFTWARE | 同上，Mesa 的标准变量 |
| AUTOVIZ_USE_HARDWARE_GL | 真 → 用系统 glvnd，跳过容器默认 |

都没设时：容器内默认 Mesa llvmpipe，宿主默认系统 glvnd（由 runningInDocker 判定）；无 X / Wayland 仍需显示服务（挂载套接字或 Xvfb），软件渲染帧率明显低于宿主。

### 例子 · 图 2-3 autoviz 选哪个 GL 后端

![GL 后端按顺序判定：显式软件请求 > 显式硬件 opt-in > 显式关闭软件 > 按环境默认。](images/fig_gl_backend.png)

**读图结论**：GL 后端按顺序判定：显式软件请求 > 显式硬件 opt-in > 显式关闭软件 > 按环境默认。

*图源：docs/source/13_Visualization/images/fig_gl_backend.png*

GL 后端按顺序判定：显式软件请求 > 显式硬件 opt-in > 显式关闭软件 > 按环境默认（容器 Mesa、宿主 glvnd）。autoviz 自己决定用软件还是硬件 GL，判断顺序固定：显式软件请求（AUTOVIZ_SOFTWARE_GL 或 LIBGL_ALWAYS_SOFTWARE 为真）> 显式硬件 opt-in（AUTOVIZ_USE_HARDWARE_GL 为真，走系统 glvnd）> 显式关闭软件（变量为 0 或空）> 按环境给默认值：容器内默认 Mesa llvmpipe，宿主默认系统 glvnd（由 runningInDocker 判定）。没有 X 或 Wayland 时仍需要显示服务：容器挂载显示套接字或起 Xvfb；这类环境下软件渲染是唯一路径，帧率明显低于宿主。

### 边界 · 图 2-4 期望画面与添加显示项

![通道名拼错时对照 autolink channel list 确认名字。这是添加显示项最容易错的一步。](images/diag_av_2_4.png)

**读图结论**：通道名拼错时对照 autolink channel list 确认名字。这是添加显示项最容易错的一步。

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

### 验证 · 图 2-5 性能调优

![三类性能症状各有原因与处理动作；点云密度与历史帧保留是首要开销。](images/diag_av_2_5.png)

**读图结论**：三类性能症状各有原因与处理动作；点云密度与历史帧保留是首要开销。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：三类性能症状各有原因与处理动作；点云密度与历史帧保留是首要开销。

第一条最常见：十万一帧的点云叠加多个显示项会迅速吃满渲染资源；`decay_time` 调大后每帧最多处理 64 条点云。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 画面卡顿 | 点云过大 / 叠加显示项过多 | 降低采样或关闭部分显示项 |
| 启动慢 | 预设加载大量资源 | 换精简预设 |
| 内存增长 | 历史数据累积 | 缩短保留时长 |

---

### 小结 · 第 2 章复盘：快速开始

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 两分钟内出画面 | 三步启动 + 预设布局 | 代码页命令与图 2-4 核对 |
| 无图形环境可退化 | GL 后端判定 | 图 2-2 / 2-3 判定链 |

**常见误解**

- × 没有数据时以为装错了
- × 跳过库路径检查直接调渲染

**验证判据**

- ✓ 按三步启动看到画面
- ✓ 加载一个预设并添加一个显示项
- ✓ 按图 2-3 判定 GL 后端

**本章总结**

快速开始要验证的是「真实数据上屏」，不是只看到窗口；空画面先查通道与库路径。

**遗留问题与待确认**

- 不同显卡驱动的渲染性能未量化，待确认

**下一章**：[第 3 章 五类数据如何对应五种视觉编码？](#第-3-章-五类数据如何对应五种视觉编码)

---

## 第 3 章 五类数据如何对应五种视觉编码？

*位置、形状、面积、标签、文本：先认数据类型，再选显示项*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 五类数据如何对应五种视觉编码？ |
| 学习目标 | 01. 把五类数据映射到常用显示项<br>02. 区分位姿类、几何类、雷达专用<br>03. 检查类型与坐标系的匹配 |
| 前置知识 | 第 2 章快速开始；Automsgs 几何与传感器消息 |
| 核心概念 | 五类数据 · 显示项 · 位姿与几何 · 雷达专用 · 类型与坐标系 |
| 机制 | 显示项按数据类型划分，每类数据用固定视觉编码；坐标系不匹配会让位置正确但画在错误位置。 |
| 案例 | 图 3-2 列出五类数据与常用显示项，图 3-6 专门检查类型与坐标系的匹配。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

显示项按数据类型划分。理解类型与绘制方式的关系，能快速判断「这个量该用哪个显示项」。

### 问题 · 图 3-1 五类数据

![五类数据各有典型消息与视觉编码；plugins/ 下共 68 个插件目录：displays 46、tools 15、view_controllers 7。](images/diag_av_3_1.png)

**读图结论**：五类数据各有典型消息与视觉编码；plugins/ 下共 68 个插件目录：displays 46、tools 15、view_controllers 7。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：五类数据各有典型消息与视觉编码；plugins/ 下共 68 个插件目录：displays 46、tools 15、view_controllers 7。

**图中要点**：

| 类别 | 典型消息 | 绘制方式 |
|---|---|---|
| 位姿 | 里程计、位姿、位姿数组 | 坐标轴、箭头、轨迹 |
| 几何 | 激光、点云、路径、多边形 | 点、线、面 |
| 地图 | 占据栅格、代价地图、高程 | 纹理或色块 |
| 语义 | 检测框、掩码、标记 | 框、贴图、文字 |
| 状态 | 诊断、任务、音频事件 | 列表、时间线 |

### 形式化 · 图 3-2 五类数据与它们常用的显示项

![五类数据各配五种视觉编码：位置、形状、面积、标签、文本；选型先看协方差、点云采样、地图类型与 fixed_frame。](images/diag_av_3_2.png)

**读图结论**：五类数据各配五种视觉编码：位置、形状、面积、标签、文本；选型先看协方差、点云采样、地图类型与 fixed_frame。

*自制图：依据 docs/source/13_Visualization/03_data_types.md 与 autoviz 源码整理*

**图解读**：五类数据各配五种视觉编码：位置、形状、面积、标签、文本；选型先看协方差、点云采样、地图类型与 fixed_frame。

**图中要点**：

| 类别 | 常用显示项（plugins/displays） | 视觉编码与选型判断 |
|---|---|---|
| 位姿 | odometry（含协方差）、pose、pose_array、pose_covariance、twist | 位置编码；带协方差才能画不确定度椭球 |
| 几何 | laser_scan、pointcloud、point、polygon、path | 形状编码；pointcloud 的点数决定帧率 |
| 地图 | map、grid_map、grid、grid_cells、submaps | 面积编码；占据栅格、多层网格、规则网格不互换 |
| 语义 | image、marker、marker_array、interactive_markers、robot_model | 标签编码；掩码与图像错位说明预处理有偏移 |
| 状态 | diagnostics、audio、imu、effort、camera_info | 文本编码；不画在三维场景里，以列表或面板呈现 |

插件目录共 68 个：displays 46（44 个带实现）、tools 15、view_controllers 7；显示项名称取自 displays 目录，类别划分见正文。雷达不归五类：RadarScan 画逐帧回波、RadarTracks 画航迹与编号、RadarFov 不订阅通道而是标尺（max_range、half_fov_deg、half_el_deg）。

### 形式化 · 图 3-3 位姿类与几何类

![第二列的关键是「带不带协方差」：带协方差的显示项可以画出不确定度椭球。](images/diag_av_3_3.png)

**读图结论**：第二列的关键是「带不带协方差」：带协方差的显示项可以画出不确定度椭球。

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

### 例子 · 图 3-4 雷达专用显示项

![雷达数据是「距离—方位」极坐标，画法与激光不同；RadarFov 不订阅通道，只是标尺。](images/diag_av_3_4.png)

**读图结论**：雷达数据是「距离—方位」极坐标，画法与激光不同；RadarFov 不订阅通道，只是标尺。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：雷达数据是「距离—方位」极坐标，画法与激光不同；RadarFov 不订阅通道，只是标尺。`radar.autoviz` 把固定帧设成 `radar_link`、相机设成 `TopDownOrtho`，正是为了让俯视图与框对齐。`RadarScan` 的 `color_transform` 有四个取值：Flat、Range、Amplitude、Doppler，默认按距离着色。

**图中要点**：

| 显示项 | 通道与消息 | 画什么 |
|---|---|---|
| RadarScan | /radar/front/scan，sensor_msgs.RadarScan | 逐帧回波点，按距离与强度着色 |
| RadarTracks | /radar/front/tracks，sensor_msgs.RadarTracks | 航迹与编号，可按分类着色 |
| RadarFov | 无通道 | 视场框，由 max_range、half_fov_deg、half_el_deg 决定 |

### 边界 · 图 3-5 地图类、语义类与状态类

![地图、语义、状态三类共 7 个显示项；代价地图最容易被误读，状态类不画在三维场景里。](images/diag_av_3_5.png)

**读图结论**：地图、语义、状态三类共 7 个显示项；代价地图最容易被误读，状态类不画在三维场景里。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：地图、语义、状态三类共 7 个显示项；代价地图最容易被误读，状态类不画在三维场景里。代价地图颜色深浅表示通行成本，不是障碍本身。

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

### 边界 · 图 3-6 类型与坐标系的匹配

![坐标系是可视化正确性的地基：显示项都依赖 TF 树把数据变到固定帧下。](images/diag_av_3_6.png)

**读图结论**：坐标系是可视化正确性的地基：显示项都依赖 TF 树把数据变到固定帧下。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：坐标系是可视化正确性的地基：显示项都依赖 TF 树把数据变到固定帧下。

**图中要点**：

- 位姿、激光、点云、路径都需要转到世界系绘制
- fixed_frame 选错会让整个画面一起歪
- TF 缺失时显示项打一条 TF missing 并跳帧
- 掩码需要与图像对齐，错位说明预处理或还原有偏移
- 代价地图显示「通行成本」而非「障碍」，误读会导致穿墙判断错误

---

### 小结 · 第 3 章复盘：显示数据类型

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 数据以正确视觉编码呈现 | 五类数据 → 五种显示项 | 图 3-2 对照 |
| 坐标位置正确 | 类型与坐标系匹配检查 | 图 3-6 核对 TF 链 |

**常见误解**

- × 拿文本显示项硬塞复杂结构
- × 忽略坐标系，把显示错位当成渲染 bug

**验证判据**

- ✓ 为五类数据各选一个显示项
- ✓ 按图 3-6 检查一次坐标系
- ✓ 按图 3-4 区分雷达专用显示项

**本章总结**

显示项选择是类型问题，显示位置正确性是坐标系问题；两者要分开排查。

**遗留问题与待确认**

- 新增类型的显示项映射需按插件实现确认，待确认

**下一章**：[第 4 章 一份预设有哪三层，怎么改才生效？](#第-4-章-一份预设有哪三层怎么改才生效)

---

## 第 4 章 一份预设有哪三层，怎么改才生效？

*面板、场景与外壳三层结构；十一份预设描述布局、通道、颜色与尺寸*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 一份预设有哪三层，怎么改才生效？ |
| 学习目标 | 01. 拆开一份预设的三层结构<br>02. 写出一个 Displays 条目与 CurrentView<br>03. 说清启动参数如何覆盖预设 |
| 前置知识 | 第 2–3 章启动与显示类型；YAML / JSON 配置基础 |
| 核心概念 | 三层结构 · Displays 条目 · CurrentView · 十一份预设 · 启动参数 |
| 机制 | 预设分面板、场景、外壳三层；Displays 列表决定显示项、通道、颜色与尺寸，CurrentView 决定相机初始视角。 |
| 案例 | 图 4-1 / 4-2 给出三层结构，图 4-3 列十一份预设的显示项数量，代码页给出 Displays 与 CurrentView 写法。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

不带 --config 启动时读 default.autoviz，仓库另有 10 份按场景准备的预设。一份预设由面板、场景与外壳三层组成，别把三层混成一层。

### 问题 · 图 4-1 预设的三层结构

![一份 .autoviz 预设分三层：面板段、场景段、外壳段——改哪一层，决定改动落在哪里。](images/diag_av_4_1.png)

**读图结论**：一份 .autoviz 预设分三层：面板段、场景段、外壳段——改哪一层，决定改动落在哪里。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：一份 .autoviz 预设分三层：面板段、场景段、外壳段——改哪一层，决定改动落在哪里。加一个显示项 = 在 Displays 下追加一个条目，不是加顶层键。

**图中要点**：

| 层 | 顶层键 | 作用 |
|---|---|---|
| 面板 | ChannelGraphPanels、ChannelsBrowser、ImagePanels、PlotPanels | 停靠面板的默认状态 |
| 面板 | PublishPanels、RawMessages、TeleopPanels、TfTreePanels | 发布、原始消息、遥控与 TF 树 |
| 场景 | Displays、CurrentView、Views | 3D 显示项列表、相机与命名视图 |
| 外壳 | Global、Window、Toolbar、Tools | 全局设置、窗口布局与工具栏 |

### 形式化 · 图 4-2 三层结构：面板段、相机与 Displays 列表

![左列是面板、相机与 Displays 的层级；右表是十一份预设各自的显示项数量（3–22 项）。](images/fig_autoviz_config.png)

**读图结论**：左列是面板、相机与 Displays 的层级；右表是十一份预设各自的显示项数量（3–22 项）。

*图源：docs/source/13_Visualization/images/fig_autoviz_config.png*

**图解读**：左列是面板、相机与 Displays 的层级；右表是十一份预设各自的显示项数量（3–22 项）。一份 .autoviz 预设分三层，别混成一层：面板段（ChannelGraphPanels、ChannelsBrowser、ImagePanels、PlotPanels、PublishPanels、RawMessages、TeleopPanels、TfTreePanels）描述停靠面板默认状态；场景段（Displays、CurrentView、Views）描述 3D 显示项列表、相机与命名视图；外壳段（Global、Window、Toolbar、Tools）描述全局设置与窗口布局。十一份预设的 3D 显示项数量差别很大：default 14、navigation 22、manip 16、atlas 11、argus 10、argus_avia 10、argus_mid360 9、far_planner 7、cartographer 6、radar 6、argus_traj 3——这是选预设最直观的指标。Displays 条目字段：Name（可重复）、Type（如 PointCloud2/Path/Map，未知类型不加载）、Channel（空串表示不订阅，只画静态元素）、Enabled、Properties（颜色、线宽、reference_frame 等，缺省用类型默认值）。

### 形式化 · 图 4-3 十一份预设与显示项数量

![十一份预设的 3D 显示项从 3 到 22 项不等；argus_traj 专门做估计轨迹与真值对照。](images/diag_av_4_3.png)

**读图结论**：十一份预设的 3D 显示项从 3 到 22 项不等；argus_traj 专门做估计轨迹与真值对照。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：十一份预设的 3D 显示项从 3 到 22 项不等；argus_traj 专门做估计轨迹与真值对照。`argus_traj.autoviz` 为两条 Path 加一层 Grid，用于轨迹评估；`manip.autoviz` 面向机械臂抓取，含腕部点云与检测框。

**图中要点**：

| 文件 | 面向 | 3D 显示项 |
|---|---|---|
| default.autoviz | 通用起点 | 14 |
| navigation.autoviz | 导航调车 | 22 |
| cartographer.autoviz | 建图 | 6 |
| atlas.autoviz | 视觉 SLAM | 11 |
| argus.autoviz | 激光惯性 | 10 |
| argus_avia.autoviz | Voxel-SLAM（Avia） | 10 |
| argus_mid360.autoviz | Voxel-SLAM（Mid-360） | 9 |
| argus_traj.autoviz | 轨迹对照 | 3 |
| far_planner.autoviz | 探索 | 7 |
| manip.autoviz | 机械臂抓取 | 16 |
| radar.autoviz | 雷达 | 6 |

十一份预设都在 config/ 下，按任务用 --config 选择；不确定时从 default 起步。

### 形式化 · Displays 条目与 CurrentView

**autoviz/config/default.autoviz（节选）**

~~~yaml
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
~~~

**要点**

- `Name`：显示项名，可重复
- `Type`：显示类型，如 `PointCloud2`、`Path`、`Map`
- `Channel`：订阅通道，空串表示不订阅（如 Grid）
- `Enabled`：关掉后保留配置但不绘制
- `Properties`：颜色、线宽、 `reference_frame` 等

显示项字段缺失或写错：未知类型该条目不加载；Channels 为空只画静态元素；Properties 少写用该类型缺省值。`CurrentView` 存相机：`Type` 选 `Orbit` 或 `FPS`，`Distance`、`Pitch`、`Yaw`、`Target` 决定视角；`FocalShapeSize` 是固定尺寸（如 0.05 m），不随距离缩放。

### 边界 · 图 4-4 启动参数（autoviz/main.cpp）

![默认值直接取自 autoviz/main.cpp 的 QCommandLineOption，不是文档约定。](images/diag_av_4_4.png)

**读图结论**：默认值直接取自 autoviz/main.cpp 的 QCommandLineOption，不是文档约定。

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

### 小结 · 第 4 章复盘：配置说明

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 布局可重复加载 | 三层预设 + Displays 列表 + CurrentView | 代码页与图 4-1 核对 |
| 启动参数可覆盖 | main.cpp 启动参数解析 | 图 4-4 参数表核对 |

**常见误解**

- × 把面板、场景、外壳混成一层改
- × 改完预设不检查实际加载的文件与启动参数

**验证判据**

- ✓ 为一份预设标出三层归属
- ✓ 仿照代码页写一个 Displays 条目
- ✓ 用启动参数覆盖一次配置并验证

**本章总结**

配置是可读的界面契约：三层各管一件事，改哪层、何时生效要说得清。

**遗留问题与待确认**

- 十一份预设之外的团队自定义预设不在仓库统计内，待确认

**下一章**：[第 5 章 两个跨线程边界如何决定稳定性？](#第-5-章-两个跨线程边界如何决定稳定性)

---

## 第 5 章 两个跨线程边界如何决定稳定性？

*回调到界面的队列、退出时 GLX 的销毁顺序；三个线程域与五步上屏*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 两个跨线程边界如何决定稳定性？ |
| 学习目标 | 01. 画出三个线程域与五步上屏过程<br>02. 解释队列深度 1 的丢帧时序<br>03. 复述六步关闭顺序与三条线程不变量 |
| 前置知识 | 第 3–4 章显示类型与配置；Qt 事件循环与多线程基础 |
| 核心概念 | 三个线程域 · 回调入队 · 队列深度 · 六步关闭 · 线程不变量 |
| 机制 | Reader 回调只入队，界面线程取最新帧交给 Ogre 渲染；退出时按六步关闭顺序销毁 GLX 资源。 |
| 案例 | 动图 5-2 跟一帧数据跨五个站，动图 5-5 展示深度 1 队列中被覆盖的帧去哪了。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 6/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

autoviz 是纯 C++ 桌面程序：Qt 管界面与事件循环，Ogre 管渲染，显示项管「一种消息怎么画」。

### 问题 · 图 5-1 数据流：三个线程域

![一帧数据跨三个线程域：回调线程只入队、UI 线程每帧取最新、Ogre 按节拍渲染。](images/diag_av_5_1.png)

**读图结论**：一帧数据跨三个线程域：回调线程只入队、UI 线程每帧取最新、Ogre 按节拍渲染。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：一帧数据跨三个线程域：回调线程只入队、UI 线程每帧取最新、Ogre 按节拍渲染。四个事实决定行为：回调里不解析；队列有上限；每帧只取最新（缺省深度 1）；显示项不加锁（`processMessage` 只被 `onUpdate` 调用）。往回调线程里加一次调用，就要自己补锁。

**图中步骤**：

1. **Reader 回调** — 只产字节、只入队，不解析；`push(原始字节)` 进 MessageQueue。
2. **MessageQueue** — 有上限；超限丢最旧的一条，不阻塞发布端。
3. **onUpdate（UI 线程）** — 每帧 takeLatest 取最新；反序列化在界面线程。
4. **processMessage → 场景** — TF 查询后写入场景图，绘制在 Ogre 的节拍上。

### 问题 · 图 5-2 一帧数据的旅程：从回调线程到 Ogre 渲染

![跨线程只经过一个 MessageQueue：回调线程只把字节推进去，UI 线程每帧只取最新一帧](images/diag_autoviz_flow.png)

**读图结论**：跨线程只经过一个 MessageQueue：回调线程只把字节推进去，UI 线程每帧只取最新一帧

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

一帧数据跨线程只经过一个 MessageQueue。① Reader 回调在回调线程运行：只产字节、push 进队列，不做反序列化，也不加锁。② MessageQueue 是有界队列：超限丢最旧一条，绝不阻塞发布端。③ onUpdate 在 UI 线程每帧执行一次：takeLatest 取最新一帧，缺省深度 1，反序列化同样在 UI 线程。④ processMessage 做 TF 查询与 fixed_frame 转换，把结果写进场景图；显示项不加锁，因为 processMessage 只被 onUpdate 调用；TF 缺失时跳过本帧。⑤ Ogre 按自己的渲染节拍遍历场景图、用 OpenGL 出帧。队列深度由显示项自己声明：ChannelDisplay 缺省为 1（只留最新），PointCloud2Display 为 1 或 64（decay_time > 0 时升到 64），WS 桥接读端为 50（AUTOLINK_PENDING_QUEUE_SIZE 可改）；深度 1 走 takeLatest()，深度大于 1 才按 FIFO 排空。由此得到一条重要结论：渲染慢不等于发布慢——UI 线程忙只会让 onUpdate 少跑、队列超限丢旧帧，发布端从不等任何人，只受自己回调耗时影响；调大队列只增延迟，不降端到端延迟。

### 直觉 · 动图 5-2 动图：一帧数据到屏幕，跨了五个站

<video controls loop muted playsinline preload="metadata" poster="images/poster_video_av_frame.png" aria-label="跨线程只经过一个 MessageQueue：回调线程只推字节，UI 线程每帧只取最新一帧" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/video_av_frame.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接或 GIF 兼容版。
</video>

[播放 2K 视频](videos/video_av_frame.mp4) · [查看 4K 封面](images/poster_video_av_frame_4k.png) · [GIF 兼容版](images/gif_av_frame.gif)

**读图结论**：跨线程只经过一个 MessageQueue：回调线程只推字节，UI 线程每帧只取最新一帧

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

动图把一帧数据的五站走一遍：① Reader 回调（回调线程，只产字节、push 进队列，不反序列化、不加锁）→ ② MessageQueue（有界队列，超限丢最旧一条，绝不阻塞发布端）→ ③ onUpdate（UI 线程每帧一次，takeLatest 取最新一帧，缺省深度 1，反序列化也在 UI 线程）→ ④ processMessage（TF 查询与 fixed_frame 转换，写场景图；TF 缺失跳过本帧）→ ⑤ Ogre 渲染（按节拍遍历场景图，OpenGL 出帧）。渲染慢只丢旧帧，不堵发布：队列只留最新，丢掉的槽立即释放。

### 直觉 · 图 5-3 回调入队、界面取最新，以及六步关闭顺序

![回调只入队、界面取最新；队列有上限，显示项不加锁，关闭按固定顺序收尾。](images/fig_autoviz_runtime.png)

**读图结论**：回调只入队、界面取最新；队列有上限，显示项不加锁，关闭按固定顺序收尾。

*图源：docs/source/13_Visualization/images/fig_autoviz_runtime.png*

四条设计事实决定 autoviz 的行为：回调里不解析（ChannelDisplay::subscribeChannel 只入队，反序列化在界面线程完成）；队列有上限（MessageQueue::setMaxDepth 超限丢最旧一条，不阻塞发布端）；每帧只取最新（messageQueueDepth() 缺省 1，延迟不随积压增长，但不保证每帧都画）；显示项不加锁（processMessage 只在 onUpdate 里被调用，处理始终留在界面线程）。下半部分六张卡是 FrameSession::closeEvent 的真实次序：停 refresh_timer_ → 断开并 block dock/frame 信号 → detachDisplaysFromScene 置空 redraw_callback_ 并禁用显示项 → destroyRenderWindowInEntry(sync=true) → RenderSystem::destroyInstance()（在 X11 还活着时卸 Ogre）→ 释放剩余资源。颠倒任何一步都会在退出时崩溃。

### 形式化 · 图 5-4 队列深度：由显示项自己声明

![队列深度不是全局开关：ChannelDisplay 缺省 1，PointCloud2Display 为 1 或 64，WS 桥接读端 50。](images/diag_av_5_4.png)

**读图结论**：队列深度不是全局开关：ChannelDisplay 缺省 1，PointCloud2Display 为 1 或 64，WS 桥接读端 50。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：点云把 `decay_time` 调大后画面会保留历史帧，代价是每帧要处理最多 64 条点云。`setAcceptIncoming(false)` 能整体拒绝入队，但当前唯一调用点恒传 true——窗口最小化只停渲染，不停接收。

**图中要点**：

| 对象 | 深度 | 触发条件 |
|---|---|---|
| ChannelDisplay 缺省 | 1 | 只保留最新样本 |
| PointCloud2Display | 1 或 64 | decay_time > 0 时升到 64 |
| WS 桥接读端 | 50 | AUTOLINK_PENDING_QUEUE_SIZE 可改 |

### 形式化 · 图 5-5 队列深度为 1 时的丢帧时序

![深度 1 时 s133 被覆盖，260 ms 处直接画 s200：画面始终对应最新世界。](images/fig_autoviz_queue.png)

**读图结论**：深度 1 时 s133 被覆盖，260 ms 处直接画 s200：画面始终对应最新世界。

*图源：docs/source/13_Visualization/images/fig_autoviz_queue.png*

**图解读**：深度 1 时 s133 被覆盖，260 ms 处直接画 s200：画面始终对应最新世界。一次 120 ms 的长帧期间到达 s133 与 s200：深度为 3 时三帧都会画出，但 s133 晚了 127 ms 才显示，画面在追过去的时刻。深度由显示项自己声明而非全局：ChannelDisplay 缺省 1（takeLatest）；PointCloud2Display 在 decay_time > 0 时升到 64（每帧最多处理 64 条点云，内存与绘制量按停留时间线性增长）；WS 桥接读端 50，可用 AUTOLINK_PENDING_QUEUE_SIZE 修改。深度 1 走 takeLatest()，深度大于 1 才 while(pop()) 排空有界 FIFO。调车看实时性用默认 1；逐帧回放才调大。

### 例子 · 动图 5-5 动图：深度 1 的队列，被跳过的那几帧去哪了

<video controls loop muted playsinline preload="metadata" poster="images/poster_video_av_drop.png" aria-label="写者从不阻塞，只管写；队列只保留最新一帧，被顶掉的帧立即释放——读者拿到的永远是最新帧" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/video_av_drop.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接或 GIF 兼容版。
</video>

[播放 2K 视频](videos/video_av_drop.mp4) · [查看 4K 封面](images/poster_video_av_drop_4k.png) · [GIF 兼容版](images/gif_av_drop.gif)

**读图结论**：写者从不阻塞，只管写；队列只保留最新一帧，被顶掉的帧立即释放——读者拿到的永远是最新帧

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

动图按帧号演示深度 1 的队列：写者连发 f1 → f4，读者来不及读时，队列只保留最新一帧。f2 还在队列里时 f3 到达，f2 被顶掉；f4 到达时 f3 被顶掉。同时被跳过的槽立即释放，读者这一拍来取时拿到的是最新帧 f4。深度 1 走 takeLatest()：写者从不阻塞，队列只留最新；深度大于 1（点云 decay_time > 0 升到 64）才按 FIFO 排空。调大队列只增延迟，不降端到端延迟。

### 边界 · 图 5-6 显示项生命周期

![显示项从创建到销毁分四段：创建、更新、禁用、销毁；每个阶段都有对应的失败表现。](images/diag_av_5_6.png)

**读图结论**：显示项从创建到销毁分四段：创建、更新、禁用、销毁；每个阶段都有对应的失败表现。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：显示项从创建到销毁分四段：创建、更新、禁用、销毁；每个阶段都有对应的失败表现。订阅重试由 `kSubscribeRetryFrames` = 30 帧节流：早期实现每帧都对无效通道调一次 `CreateReader`，界面会卡住。

**图中要点**：

| 阶段 | 关键动作 | 失败表现 |
|---|---|---|
| 创建 | 按配置建显示项、订通道 | 通道名写错时每 30 帧重试一次 |
| 更新 | onUpdate 取队列、processMessage | TF 缺失时打一条 TF missing 并跳帧 |
| 禁用 | setEnabled(false)、退订 | 不禁用就拆场景会读到悬空指针 |
| 销毁 | 释放几何、纹理 | 漏释放时长时间运行内存持续上涨 |

### 边界 · 图 5-7 六步关闭顺序（FrameSession::closeEvent）

![退出必须按六步拆：停刷新 → 断信号 → 清回调 → 同步毁窗口 → 卸 GL → 硬退出；逆序会 SIGSEGV。](images/diag_av_5_7.png)

**读图结论**：退出必须按六步拆：停刷新 → 断信号 → 清回调 → 同步毁窗口 → 卸 GL → 硬退出；逆序会 SIGSEGV。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：退出必须按六步拆：停刷新 → 断信号 → 清回调 → 同步毁窗口 → 卸 GL → 硬退出；逆序会 SIGSEGV。第 3 步置空 `redraw_callback_` 的作用是「断开同步重绘」：显示项被禁用时若仍触发 `request_redraw`，会在拆场景过程中重入渲染。第 6 步用 `_exit` 而不是 return：干净清理后返回 main 仍会跑 GL 库的静态析构，在部分驱动上 abort 或 SIGSEGV。

**图中要点**：

| 步 | 动作 | 为什么必须在这一位 |
|---|---|---|
| 1 | refresh_timer_.stop() | 停掉定时器，避免拆到一半又有 onUpdate |
| 2 | 断开 dock → frame 信号并 block | dock 析构回调会访问已销毁的 frame 成员 |
| 3 | detachDisplaysFromScene() | 置空 redraw_callback_，禁用所有显示项 |
| 4 | destroyRenderWindowInEntry(sync=true) | 同步销毁；deleteLater 会把 GLX widget 留给 QObject 析构 |
| 5 | RenderSystem::destroyInstance() | 在 X11 还活着时卸 Ogre，避免驱动卸载期残留 GL |
| 6 | manager->shutdown() 后 _exit(code) | 跳过静态析构，绕开 GL 客户端库的 __cxa_finalize |

### 边界 · 图 5-8 深入：线程不变量与关闭纪律

![稳定性来自线程不变量与关闭纪律：三条线程边界、六步关闭、订阅节流。](images/diag_av_5_8.png)

**读图结论**：稳定性来自线程不变量与关闭纪律：三条线程边界、六步关闭、订阅节流。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：稳定性来自线程不变量与关闭纪律：三条线程边界、六步关闭、订阅节流。三条线程不变量：回调只入队不解码（反序列化在界面线程）；每帧只取最新（缺省深度 1）；显示项不加锁（processMessage 只由 onUpdate 在界面线程调用，往回调线程加一次调用就必须自己补锁）。关闭必须按 closeEvent 的六步顺序，颠倒任何一步都会在退出时崩：停定时器、断开 dock→frame 信号并 block、detachDisplaysFromScene 置空 redraw_callback_ 并禁用显示项、同步销毁渲染窗口、X11 还活着时卸 Ogre、释放剩余资源。订阅失败按 kSubscribeRetryFrames = 30 帧节流重试（早期实现每帧重试会卡住界面）。setAcceptIncoming(false) 能整体拒绝入队，但当前唯一调用点恒传 true：窗口最小化只停渲染，不停接收。

**图中要点**：

| 不变量 | 代码位置 | 违反后果 | 正确做法 |
|---|---|---|---|
| 回调只入队、不解析 | ChannelDisplay::subscribeChannel | 订阅线程被渲染拖慢 | 反序列化与 processMessage 留在界面线程的 onUpdate |
| 每帧只取最新一帧 | messageQueueDepth() 缺省 1 | 延迟随积压增长 | takeLatest()；逐帧回放才调大深度并接受延迟 |
| 显示项不加锁 | laser_scan_display.cpp 无 mutex | 数据竞争 | processMessage 只在 onUpdate 调用，不加锁是设计前提 |
| 关闭必须按六步 | FrameSession::closeEvent | 退出时 GLX/Ogre 崩溃 | 停定时器 → 断信号 → 解绑显示项 → 同步销毁窗口 → 卸 Ogre → 释放资源 |
| 订阅失败节流重试 | kSubscribeRetryFrames = 30 帧 | 每帧重试会卡住界面 | 按帧计数重试，通道名写错时 30 帧试一次 |

### 验证 · 图 5-9 OGRE 官方演示画面（3D 渲染引擎来源）

![autoviz 的 3D 渲染底座是 OGRE；此图为引擎官方资料，不是 autoviz 运行截图](images/autoviz_ogre.png)

**读图结论**：autoviz 的 3D 渲染底座是 OGRE；此图为引擎官方资料，不是 autoviz 运行截图

*图源：OGRE 官方资料（非 autoviz 运行截图）。*

autoviz 的 3D 渲染底座是 OGRE：场景、相机、网格与材质最终都交给它画。这张官方演示画面展示的是引擎自身的能力，不是 autoviz 的运行截图。对使用者真正相关的是上层约束：三个线程域各管什么、显示项怎么声明队列深度、关闭时必须按哪六步走（图 5-8 的线程不变量与关闭纪律）。引擎负责「怎么画」，autoviz 负责「画什么、什么时候能画、退出时先放什么」。

### 验证 · 冒烟退出与自动化

**终端 · 冒烟环境变量**

~~~bash
# 2 秒后调 QWidget::close()，走正常 closeEvent
AUTOVIZ_SMOKE_QUIT_MS=2000 autoviz --config autoviz/config/default.autoviz

# 布局稳定 N 毫秒后自动左右分屏（截图与冒烟测试）
AUTOVIZ_SMOKE_SPLIT_MS=1500 autoviz --config autoviz/config/navigation.autoviz
~~~

**要点**

- `AUTOVIZ_SMOKE_QUIT_MS`：定时关窗，走正常退出流程
- `AUTOVIZ_SMOKE_SPLIT_MS`：布局稳定后自动分屏
- 用于 CI 冒烟与截图

冒烟测试走的是与人工关闭相同的 `closeEvent` 路径，因此能覆盖六步关闭顺序。

---

### 小结 · 第 5 章复盘：架构设计

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 渲染不阻塞数据回调 | 回调只入队 + 有界队列 | 图 5-3 / 5-5 时序核对 |
| 退出不崩溃 | 六步关闭顺序 + 三条线程不变量 | 图 5-7 / 5-8 逐条检查 |

**常见误解**

- × 在回调线程直接操作 Ogre 对象
- × 退出顺序随意，导致 GLX 销毁崩溃

**验证判据**

- ✓ 画出三个线程域与五步上屏
- ✓ 按动图 5-5 手算一次丢帧
- ✓ 对照图 5-7 背诵六步关闭顺序

**本章总结**

稳定性的关键不在渲染，而在两个跨线程边界：入队不阻塞回调，退出按序销毁。

**遗留问题与待确认**

- 不同平台 GLX / GL 后端的销毁细节可能不同，待确认

**下一章**：[第 6 章 什么时候该用 autoviz，插件怎么接？](#第-6-章-什么时候该用-autoviz插件怎么接)

---

## 第 6 章 什么时候该用 autoviz，插件怎么接？

*适用场景判断、插件机制约定与环境变量*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 什么时候该用 autoviz，插件怎么接？ |
| 学习目标 | 01. 按场景判断是否适用 autoviz<br>02. 说出插件机制约定<br>03. 配置关键环境变量 |
| 前置知识 | 第 4–5 章配置与架构；动态库插件基础 |
| 核心概念 | 适用场景判断 · 插件机制 · 环境变量 |
| 机制 | 按场景判断是否适用；插件按约定注册导出；环境变量控制渲染与资源路径，无显卡时退到软件 GL。 |
| 案例 | 图 6-1 给出适用场景判断，图 6-2 给出插件机制约定，图 6-3 汇总环境变量。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

先判断适不适用：能直连通道、有图形环境（或软件 GL）才用；需要 RViz 插件生态的不适用。扩展显示项按插件约定注册；无 GPU 时用环境变量控制渲染与资源路径。

### 问题 · 图 6-1 适用场景判断

![五类典型任务怎么判断：能用预设或环境变量解决的就用，需要 RViz 插件生态的不适用。](images/diag_av_6_1.png)

**读图结论**：五类典型任务怎么判断：能用预设或环境变量解决的就用，需要 RViz 插件生态的不适用。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：五类典型任务怎么判断：能用预设或环境变量解决的就用，需要 RViz 插件生态的不适用。判断依据：是否直连 autolink 通道、是否有图形环境（或软件 GL）、是否需要 RViz 插件生态。

**图中要点**：

| 场景 | 结论 | 理由 |
|---|---|---|
| 导航调车、看代价地图与路径 | 首选 | 预设 navigation 直接可用 |
| 建图过程观察 | 用 cartographer | 栅格、扫描、子图同屏 |
| 服务器或无 GPU 环境 | 用 AUTOVIZ_SOFTWARE_GL=1 | 退到软件 OpenGL |
| 自动化冒烟测试 | 用 AUTOVIZ_SMOKE_SPLIT_MS | 布局稳定后自动分屏 |
| 需要 RViz 插件生态 | 不适用 | 插件 ABI 与 RViz 不同 |

### 形式化 · 图 6-2 插件机制约定

![plugins/displays/ 下已有 44 个带实现的显示项目录（46 个目录减去 common、util 两个公共件），按约定注册与生命周期。](images/diag_av_6_2.png)

**读图结论**：plugins/displays/ 下已有 44 个带实现的显示项目录（46 个目录减去 common、util 两个公共件），按约定注册与生命周期。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：`plugins/displays/` 下已有 44 个带实现的显示项目录（46 个目录减去 common、util 两个公共件），覆盖激光、点云、代价地图、TF、机器人模型、雷达、音频等，按约定注册与生命周期。

大多数字段型显示项继承 `ChannelDisplay<ProtoT>`：模板负责订阅、解码、状态提示与取最新帧，子类只实现 `processMessage`。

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

### 边界 · 图 6-3 环境变量

![AUTOVIZ_SOFTWARE_GL 的判定是双向的：显式置 1 强制软件渲染，显式置 0 强制硬件渲染，不设置时按平台默认。](images/diag_av_6_3.png)

**读图结论**：AUTOVIZ_SOFTWARE_GL 的判定是双向的：显式置 1 强制软件渲染，显式置 0 强制硬件渲染，不设置时按平台默认。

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

### 小结 · 第 6 章复盘：autoviz 使用

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 场景适用才用 | 直连通道 + 图形环境（或软件 GL） | 图 6-1 对照 |
| 插件可扩展显示类型 | 插件机制约定 + 注册入口 | 图 6-2 检查约定 |
| 无显卡也能起 | AUTOVIZ_SOFTWARE_GL 等环境变量 | 图 6-3 核对 |

**常见误解**

- × 把插件当成独立进程
- × 忽略环境变量，直接改系统配置

**验证判据**

- ✓ 按图 6-1 为一个任务判断是否适用
- ✓ 对照图 6-2 检查一个插件入口
- ✓ 按图 6-3 配置一次环境变量

**本章总结**

适用才用：直连通道与图形环境（或软件 GL）是前提；插件与环境变量决定它能不能扩展、能不能在无显卡环境下起来。

**遗留问题与待确认**

- 插件 ABI 兼容范围需以仓库构建配置为准，待确认

**下一章**：[第 7 章 画面异常时怎样把现象映射到原因？](#第-7-章-画面异常时怎样把现象映射到原因)

---

## 第 7 章 画面异常时怎样把现象映射到原因？

*启动失败、画面空白、退出崩溃与五步排查法*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 画面异常时怎样把现象映射到原因？ |
| 学习目标 | 01. 按五步排查法定位常见问题<br>02. 区分三条数据路径多出来的环节<br>03. 按速查表处理启动、空白与退出崩溃 |
| 前置知识 | 第 1–6 章工具边界、启动、配置与架构 |
| 核心概念 | 常见问题速查 · 五步排查法 · 三条路径 |
| 机制 | 先确认进程与通道，再查 GL 后端与队列，最后回到显示项配置；三条路径各有不同的中间环节。 |
| 案例 | 图 7-1 把常见现象映射到原因与处理，图 7-2 给出五步排查法，图 7-3 对比三条路径。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

这一章把常见现象映射到原因与处理动作：先确认进程与通道，再查 GL 后端与队列，最后回到显示项配置；三条数据路径各有不同的中间环节。

### 问题 · 图 7-1 常见问题速查

![从现象直接查处理：启动即崩、画面全空、显示项空白、模型悬空、画面歪斜、退出崩溃。](images/diag_av_7_1.png)

**读图结论**：从现象直接查处理：启动即崩、画面全空、显示项空白、模型悬空、画面歪斜、退出崩溃。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：从现象直接查处理：启动即崩、画面全空、显示项空白、模型悬空、画面歪斜、退出崩溃。排查先看数据路径再看渲染：有没有数据、频率对不对用命令行回答；几何与语义问题才进界面。

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 启动即崩 | 容器内无 GPU 上下文且未设软件 GL | 设 AUTOVIZ_SOFTWARE_GL=1 |
| 画面全空 | 未指定 --config 或文件不存在 | 显式传 --config，文件缺失会静默跳过 |
| 某个显示项空白 | 通道名拼错 | 对照 autolink channel list 改名 |
| 模型在地图外或悬空 | 变换链缺一段 | 检查 TF 树与 fixed_frame |
| 画面整体歪斜 | fixed_frame 选错 | 改回正确固定帧 |
| 退出时崩溃 | GLX 资源销毁顺序被打乱 | 不要改动六步关闭顺序 |

退出崩溃是本项目最容易踩的坑：Qt 会销毁 widget、Ogre 持有 GLX surface、驱动在进程结束时要卸载，三者顺序错了就会崩。

### 形式化 · 图 7-2 五步排查法

![五步从数据到像素：命令行 → 频率 → 预设 → TF → 渲染，一步排除一层。](images/diag_av_7_2.png)

**读图结论**：五步从数据到像素：命令行 → 频率 → 预设 → TF → 渲染，一步排除一层。

*自制图：依据 docs/source/13_Visualization 与 autoviz 源码整理*

**图解读**：五步从数据到像素：命令行 → 频率 → 预设 → TF → 渲染，一步排除一层。前两步在命令行确认数据；后三步查预设、TF 与渲染日志。

**图中步骤**：

1. **命令行确认** — autolink channel list 确认通道存在。
2. **频率确认** — autolink channel hz 确认有数据在发。
3. **预设确认** — 确认 --config 路径与预设里 Channel 字段。
4. **坐标系确认** — 检查 TF 树与 fixed_frame 是否覆盖该数据。
5. **渲染确认** — 看 Ogre 日志与是否走了软件 GL。

### 边界 · 图 7-3 三条路径与各自多出来的环节

![每条路径多出来的环节就是排障入口：直连看订阅，WS 看端口，桥接看转换器。](images/fig_viz_hops.png)

**读图结论**：每条路径多出来的环节就是排障入口：直连看订阅，WS 看端口，桥接看转换器。

*图源：docs/source/13_Visualization/images/fig_viz_hops.png*

每条路径多出来的环节就是排障入口：直连看订阅，WS 看端口，桥接看转换器。三条路径（直连 / 内嵌 WS / 桥接）具体看：直连路径看显示项是否订阅了正确通道、msgtype 是否一致；内嵌 WS 路径先看端口（缺省 8765，0 关闭）与令牌；桥接路径看桥接进程是否在跑、schema 编码是否一致。配上命令行分工原则：有没有数据、频率对不对用 autolink channel 系列命令回答；几何对不对、语义对不对才需要打开界面。

---

### 小结 · 第 7 章复盘：实战与排错

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 故障可定位 | 五步排查法 + 常见问题速查 | 图 7-2 逐项执行并记录 |
| 路径差异可识别 | 三条路径的转换器位置对照 | 图 7-3 对照环节 |

**常见误解**

- × 一上来就重装依赖
- × 把空画面都归因于渲染

**验证判据**

- ✓ 按图 7-2 五步排查一次空画面
- ✓ 按图 7-1 对号处理一个启动失败
- ✓ 按图 7-3 指出三条路径的转换环节

**本章总结**

排错从数据路径入手而不是从渲染入手；五步法的每一步都要有可观察的证据。

**遗留问题与待确认**

- 性能优化阈值与硬件相关，未给出统一指标，待确认

---

## 全册复盘：下一步做什么？

- autoviz 直连 autolink 通道，是主力可视化工具
- 五类显示数据：位姿、几何、地图、语义、状态，另有雷达专用显示项
- 预设由面板、场景、外壳三层组成，Displays 列表描述每个显示项
- 回调只入队，UI 线程每帧取最新；队列深度默认 1
- 无图形环境设 AUTOVIZ_SOFTWARE_GL=1；退出顺序不要改

学完本册后，按各章末的遗留问题与验证清单回到仓库复跑一遍。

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

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

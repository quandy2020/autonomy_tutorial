# Autonomy Ansible 部署教程

> deploy.sh 十二种模式 · 五套环境 · 交叉编译发布 · 滚动发布与回滚 · CI/CD

| 项目 | 说明 |
|---|---|
| 适用仓库 | autonomy/ansible |
| 参考文档 | docs/source/02_Installation/10_ansible_ops.md、ansible/README.md、ansible/DESIGN.md、ansible/docs/{cli,deployment,cross-release,getting-started,ci-cd,troubleshooting}.md |
| 前置知识 | Ansible 基础（inventory/playbook/role）、CMake、Linux systemd |
| 建议学时 | 2 小时 |

## 导读

以一次发布为主线的操作手册：先只读预检（plan / check / style），再构建制品、分发激活、配置快照、重启与 verify；发到板卡走 cross-release，出问题走回滚与人工恢复，最后是 CI/CD 的 staging → production 晋级与保留期。每条命令都能单独跑，也标明它会不会改目标机。 本册为图解版：目录后的八张图先回答六个问题（是什么 / 解决什么问题 / 有什么好处 / 给谁用 / 怎么用 / 和谁配合）并给出使用者导航；正文每一节都是「一张图 + 一句结论」，详细解读与源码落点写在图下正文与讲稿备注里，只有命令与代码保留文字页。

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

1. [第 1 章 一个入口怎样覆盖十二种发布模式？](#第-1-章-一个入口怎样覆盖十二种发布模式)
   - 边界与成功标准、十二种模式、目录分工、发布链
2. [第 2 章 五套环境、vars 三份配置怎样划边界？](#第-2-章-五套环境vars-三份配置怎样划边界)
   - 五套环境、目录结构、vars 配置、首次准备、doctor.sh
3. [第 3 章 先查再执行：deploy.sh 怎么用？](#第-3-章-先查再执行deploysh-怎么用)
   - 用法与默认、常用参数、先查再执行、颜色与帮助
4. [第 4 章 style 门禁与本机 / 远程构建如何产出制品？](#第-4-章-style-门禁与本机--远程构建如何产出制品)
   - style 门禁、本机 build、远程 build、模块编译、release 与制品
5. [第 5 章 board 端交付怎样隔离工具链并保持一致？](#第-5-章-board-端交付怎样隔离工具链并保持一致)
   - 五个 Profile、准备一次、一键命令、sysroot 与缓存、模块增量发布
6. [第 6 章 失败时如何先自动恢复再人工介入？](#第-6-章-失败时如何先自动恢复再人工介入)
   - 滚动发布的四个机制、配置快照、版本链接、回滚、增量分发
7. [第 7 章 staging 到 production 的晋级凭什么可信？](#第-7-章-staging-到-production-的晋级凭什么可信)
   - CI 工作流、staging 验收、production 晋级、健康探针、当前边界

### 导读 · 图 0-1 六个问题，一张图：Ansible 方案是什么、为什么、怎么用

![从使用者视角出发：每个问题一句话答案，右侧标出对应章节](images/diag_ans_sixq.png)

**读图结论**：从使用者视角出发：每个问题一句话答案，右侧标出对应章节

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

导读图。左列：是什么——一个入口 deploy.sh、十二种模式、五套环境的发布体系；解决什么问题——发布可追溯、可回滚、可验证；交叉编译与模块增量发布；有什么好处——12 种模式、10 道关口、5 套环境、5 个交叉 Profile、滚动回滚。右列：给谁用——第一次发布、交叉编译到板卡、发布失败回滚、CI/CD 晋级、只读查看；怎么用——./deploy.sh plan → build → deploy → verify；回滚 restore_config.py；和谁配合——autonomy 制品、docker 构建、autolink 服务、GitHub Actions、目标机 systemd。右侧标出展开章节；先看总图，再按章深入。

### 导读 · 图 0-2 是什么：一个入口、十二种模式、五套环境的发布体系

![一条发布链：预检 → 构建 → 制品 → 分发 → 激活 → 配置快照 → 重启 → verify](images/diag_ans_what.png)

**读图结论**：一条发布链：预检 → 构建 → 制品 → 分发 → 激活 → 配置快照 → 重启 → verify

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

链路：预检（plan / check 只读不改目标机） → 构建（build / cross-build 记录提交与 SHA-256） → 制品（tarball + .sha256 架构元数据） → 分发激活（校验摘要 → 临时目录 切换 /opt/autonomy） → verify（只读核对版本 服务与探针）。五条特征：12 种模式——一个入口，按阶段归位；10 道关口——预检 → 构建 → 制品 → 分发 → 激活 → verify；5 套环境——环境与 inventory 分离；5 个交叉 Profile——板端交付六阶段，sysroot 隔离；滚动与回滚——锁、快照、传输校验、探针判据。关键数字：12 种模式——一个入口 deploy.sh，按阶段归位；5 套环境——环境与 inventory 分离；5 个交叉 Profile——工具链隔离，只从 sysroot 取目标产物。边界：机器人业务验收仍由具体平台完成；verify 只读核对版本、服务与健康探针。

### 导读 · 图 0-3 解决什么问题：发布运维的六个现场，每个坑对应一条机制

![左边每一个坑，都对应 Ansible 方案的一条机制和一个确定的结果](images/diag_ans_pain.png)

**读图结论**：左边每一个坑，都对应 Ansible 方案的一条机制和一个确定的结果

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

六组对应：发布靠手工，不可追溯 —— 制品含提交与 SHA-256，verify 只读核对，得到「每次发布可追溯」；发坏了回不去 —— 版本链接 + /opt/autonomy.previous + 配置快照，得到「一条命令回滚」；板卡交叉编译工具链串味 —— 五个交叉 Profile + 四行 CMake 隔离，得到「只从 sysroot 取目标产物」；模块改动要全量发布 —— 增量部署指定模块 + 四种更新方式边界，得到「只发改动模块」；滚动发布中途失败 —— 主机锁 + 传输校验 + 探针判据，得到「失败即停，可恢复」；CI 与生产不一致 —— staging 验收一次，production 用同一份制品，得到「accepted.json 三要素一致」。共同机制：发布可追溯、可回滚、可验证；每条命令都能单独跑，也标明会不会改目标机。

### 导读 · 图 0-4 有什么好处：十二种模式、十道关口、五套环境

![收益落在使用者手里：发得准、回得去、查得清、晋级稳](images/diag_ans_benefit.png)

**读图结论**：收益落在使用者手里：发得准、回得去、查得清、晋级稳

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

六条收益：12 种模式——一个入口，按阶段归位；10 道关口——预检 → 构建 → 制品 → 分发 → 激活 → verify；5 套环境——环境与 inventory 分离；5 个交叉 Profile——板端交付六阶段，sysroot 隔离；滚动与回滚——锁、快照、传输校验、探针判据；CI/CD 晋级——staging → production 同一份制品。代价：真实 ARM 构建、板端 systemd、GitHub Actions 生产发布仍待验收。

### 导读 · 图 0-5 给谁用：六类角色，各看各的一张图

![同一套发布体系，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章](images/diag_ans_who.png)

**读图结论**：同一套发布体系，不同角色只关心自己那一站：你每天敲的命令 + 先读哪章

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

六类角色与第一站：第一次发布（./deploy.sh plan robots -l robot01，第 1、3、4 章）；交叉编译到板卡（./deploy.sh cross-release robots -l <host> -K，第 5 章）；发布失败回滚（restore_config.py → restart → verify，第 6 章）；CI/CD 晋级（staging run ID → production，第 7 章）；只想看不想改（check / style / verify，第 3 章）；排障（失败模式与边界，第 7 章）。判断自己属于哪类：看你现在手头是「第一次发布」「交叉编译」「回滚」还是「CI/CD 晋级」。

### 导读 · 图 0-6 怎么用：四件事，四条路径

![从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过](images/diag_ans_how.png)

**读图结论**：从「我要做什么」出发：每一列给第一步命令或入口，以及怎么算通过

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

四条路径（入口 → 通过判据）：1 只读预检——plan / check / style 不改目标机，入口 ./deploy.sh plan robots -l robot01，通过判据「只读预检通过」；2 构建与制品——build / cross-build 产出 tarball + .sha256，入口 ./deploy.sh build ... / ./deploy.sh cross-release ...，通过判据「制品生成且校验通过」；3 发布与验证——deploy 分发激活，verify 只读核对，入口 ./deploy.sh deploy robots -l <host> / ./deploy.sh verify robots -l <host>，通过判据「verify 通过」；4 回滚与恢复——配置快照 + 版本链接 + 人工恢复，入口 restore_config.py → ./deploy.sh restart → verify，通过判据「恢复旧版并复检」。所有路径的前提：先看清模式会不会改目标机——check / style / verify 只读，其余会改。

### 导读 · 图 0-7 和谁配合：Ansible 把制品送到目标机并验证服务

![对上游取制品，对下游管目标机：分发、激活、重启、verify 一条链](images/diag_ans_integ.png)

**读图结论**：对上游取制品，对下游管目标机：分发、激活、重启、verify 一条链

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

配合关系：autonomy 给它「制品（tarball + .sha256）」，收它「发布与激活」；docker 给它「release 容器构建」，收它「镜像与产物」；autolink 给它「服务与 launch」，收它「重启与探针」；GitHub Actions 给它「staging → production 晋级」，收它「同一份制品」；目标机 systemd 给它「服务状态与健康探针」，收它「verify 核对」。要点：制品来自 autonomy 构建，release 用 docker 容器构建，服务由目标机 systemd 托管。

### 导读 · 图 0-8 使用者导航：按你要做的事找章节

![四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过](images/diag_ans_nav.png)

**读图结论**：四列：你的任务 -> 看哪一章 -> 第一条命令或入口 -> 看到什么算通过

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

按任务跳章：任务 → 章节 → 第一条命令或入口 → 通过判据。第一次发布到机器人 → 第 1、3、4 章 → ./deploy.sh plan robots -l robot01 → 只读预检通过；交叉编译到板卡 → 第 5 章 → ./deploy.sh cross-release robots -l <host> -K → 制品生成且 verify 通过；发布失败怎么回 → 第 6 章 → restore_config.py → ./deploy.sh restart → verify → 恢复旧版并复检；CI/CD 晋级生产 → 第 7 章 → 填 staging run ID → production → accepted.json 三要素一致；只想看不想改 → 第 3 章 → check / style / verify → 只读模式。第一次用按从上往下走（第 1、3、4 章先跑只读预检）；已经在用，直接按任务跳章。

---

## 第 1 章 一个入口怎样覆盖十二种发布模式？

*五套环境、十二种模式、逐台推进与回滚；无 Agent，SSH 下发模块*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 一个入口怎样覆盖十二种发布模式？ |
| 学习目标 | 01. 说出方案边界与成功标准<br>02. 把十二种模式按阶段归位<br>03. 画出一次发布的十道关口 |
| 前置知识 | Linux、SSH、Ansible 基础；Git 与发布流程概念 |
| 核心概念 | 一个入口 · 十二种模式 · 五套环境 · 发布链 · 无 Agent 执行模型 |
| 机制 | ansible/ 把构建、发布、滚动、回滚收敛到 ./deploy.sh 入口；控制节点通过 SSH 下发模块，目标机不需要 Agent。 |
| 案例 | 图 1-7 演示一次发布经过十道关口，图 1-4 把十二种模式按阶段归位，图 1-8 画出 Ansible 执行模型。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 6/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

默认行为：在 ansible/ 目录执行 ./deploy.sh <模式> <环境> -l <主机或组>。省略模式即 full；省略环境时 deploy、release、cross-release 默认 robots，其他 Ansible 模式默认本机。

### 问题 · 图 1-1 边界与成功标准

![开发机允许 build 模式；机器人默认 artifact 模式，不在批量部署时编译或重新安装编译依赖。](images/diag_ans_1_1.png)

**读图结论**：开发机允许 build 模式；机器人默认 artifact 模式，不在批量部署时编译或重新安装编译依赖。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 组件 | 职责 |
|---|---|
| openbot.autonomy_ops Collection | 安装、配置、systemd 和逐机发布 |
| CMake | 增量构建和安装 |
| 打包脚本 | 将已验证的安装树交付为 tarball |
| GitHub Actions | 执行检查、保管构建产物和进入人工批准的发布环境 |

### 问题 · 图 1-2 成功标准

![成功必须同时满足这六条；verify 只读核对版本、服务与已配置的健康探针。](images/diag_ans_1_2.png)

**读图结论**：成功必须同时满足这六条；verify 只读核对版本、服务与已配置的健康探针。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- 可追溯：包含可追溯的提交与 SHA-256。
- 架构匹配：制品架构与目标匹配。
- 二进制完整：所选二进制完整。
- 配置可读：配置可读。
- 服务 active：systemd 服务处于 active。
- 业务验收：机器人业务验收仍由具体平台完成。

### 直觉 · 图 1-3 一个入口，十二种模式

![每一步都能单独执行：plan 验证目标、cross-build 只出制品、deploy 只发归档、verify 只核对。](images/diag_ans_1_3.png)

**读图结论**：每一步都能单独执行：plan 验证目标、cross-build 只出制品、deploy 只发归档、verify 只核对。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 模式 | 做什么 | 改动目标机 |
|---|---|---|
| style | 用 clang-format 检查第一方 C/C++ | 否 |
| check | 查系统、架构、根分区空间 | 否 |
| plan | 只读预检，加 -R 核对构建 ABI 或交叉 Profile | 否 |
| build | 在目标机上编译并安装 | 是 |
| full | 按 inventory 选源码构建或制品部署，再配服务（默认） | 是 |
| release | 用已有构建容器编译、打包、部署 | 是 |
| cross-build | 控制机交叉编译并打包 | 否（只出制品） |
| cross-release | 预检、交叉编译一次，再发布给同 Profile 的目标 | 是 |
| deploy | 分发已有归档并激活 | 是 |
| push | 只同步配置，有变更才重启 | 是 |
| restart | 重启已安装的 systemd 服务 | 是 |
| verify | 只读核对版本、服务与健康探针 | 否 |

### 形式化 · 图 1-4 12 种模式按阶段归位

![底部一行是逐台推进与回滚的三条约束](images/fig_ansible_modes.png)

**读图结论**：底部一行是逐台推进与回滚的三条约束

*图源：docs/source/02_Installation/images/fig_ansible_modes.png*

十二种模式按阶段归位后只分四类：只读检查（style 检查 clang-format、check 查系统与磁盘、plan 做只读预检并可加 -R 核对构建 ABI 或交叉 Profile）、构建（build 在目标机上编译安装、release 用已有构建容器、cross-build 只在控制机出制品）、发布（full 默认、cross-release 一次编译再发给同 Profile 目标、deploy 分发已有归档并激活）、运维（push 只同步配置有变更才重启、restart 重启 systemd 服务、verify 只读核对版本/服务/健康探针）。只读的三个可以放心跑在量产机上；verify 虽然只读，却会真的发起健康检查请求，探针配错时报失败而不改状态。底部一行是逐台推进与回滚的三条约束：按主机逐台激活（默认一批一台）、共享主机锁、健康检查失败即停后续批次。

### 例子 · 图 1-5 目录分工

![playbook 只做编排，具体步骤在角色里。](images/diag_ans_1_5.png)

**读图结论**：playbook 只做编排，具体步骤在角色里。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 目录 | 内容 | 数量 |
|---|---|---|
| inventory/ | 本机 hosts.yml + robots、staging、production、sim、demo 五套环境 | 6 组 |
| vars/ | 三份发布配置 + lock.yml（版本锁定） | — |
| playbooks/ | site、application、production、sim、staging、version_lock 等 | 6 个 |
| roles/ | 预检、构建、制品、配置、服务、运行引导等 | 10 个 |
| scripts/ | 控制机初始化、制品校验、差分分发、审计、Vault | — |
| tests/ molecule/ | 语法、lint 与隔离回归场景 | — |

### 边界 · 图 1-6 一次发布经过什么

![把整条链拆开跑，是排查「发布失败」的第一步——先确认制品本身好，再确认分发与激活。](images/diag_ans_1_6.png)

**读图结论**：把整条链拆开跑，是排查「发布失败」的第一步——先确认制品本身好，再确认分发与激活。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中步骤**：

1. **plan / check** — 只读预检：目标、系统、架构、磁盘、所需命令、ABI/Profile。
2. **build / cross-build** — 编译并生成制品，记录源码提交与 SHA-256。
3. **制品** — tarball + .sha256，含架构元数据与目标 ELF 校验。
4. **deploy 分发** — 可差分传输；校验摘要，解压到临时目录再激活。
5. **激活版本** — 切换 /opt/autonomy 链接，保留 /opt/autonomy.previous。
6. **配置快照** — 推送前保存 .autonomy-config-*，无变更则删除。
7. **重启服务** — 有变更才重启 systemd 服务。
8. **verify** — 只读核对安装版本、服务状态与健康探针。

### 边界 · 图 1-7：一次发布经过的十道关口

<video controls loop muted playsinline preload="metadata" poster="images/poster_gif_an_ten.png" aria-label="一次发布经过的十道关口" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/gif_an_ten.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接或 GIF 兼容版。
</video>

[播放 2K 视频](videos/gif_an_ten.mp4) · [查看 4K 封面](images/poster_gif_an_ten_4k.png) · [GIF 兼容版](images/gif_an_ten.gif)

**读图结论**：只读的检查放最前，改动放在主机锁内；任何一道关口不过，就停在原地而不是带病上线

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制视频：依据 ansible/docs/deployment.md 与 ansible/README.md 整理*

视频按蛇形顺序点亮一次发布的十道关口，前五关在改动之前：① plan / check——只读预检目标、系统、架构、磁盘、所需命令、ABI / Profile，不改动目标机；② style——代码规范检查，只读、不改源码，格式门禁失败可下载 autonomy-style-report；③ build / cross-build——编译并生成制品，记录源码提交与 SHA-256，cross-build 只出制品不部署；④ 取主机锁——.deployment-lock/owner.json 记录操作类型与 UTC 时间，同一台机共享一把锁；⑤ deploy 分发——差分传输、校验摘要，先解压到临时目录再激活。后五关在目标机上：⑥ 激活版本——切换 /opt/autonomy 链接，旧版保留为 /opt/autonomy.previous 与 /opt/autonomy-releases/；⑦ 配置快照——推送前保存 .autonomy-config-*，无变更则删除，有变更才重启服务；⑧ restart——重启 systemd 服务（配置在 /etc/autonomy，数据在 /var/lib/autonomy）；⑨ verify——只读核对安装版本、服务状态与健康探针（autonomy_health_probe_argv，默认超时 15 s）；⑩ 判定与回滚——成功继续后续批次，失败停止后续批次；自动恢复的前提是存在上一版健康记录、且服务集合与 systemd 单元一致，否则人工介入。12 种模式按阶段归位：style / check / plan 只读预检，build / release / cross-build 构建，deploy / full / cross-release 分发激活，verify / push / restart 验证与运维。

### 验证 · 图 1-8 Ansible 执行模型：无 Agent，SSH 下发模块，结果回传

![左侧为 Ansible 官方 Logo；右侧是 Ansible 的通用执行模型，以及本仓库 ansible/ 沿用该模型的落地方式](images/ansible_ecosystem.png)

**读图结论**：左侧为 Ansible 官方 Logo；右侧是 Ansible 的通用执行模型，以及本仓库 ansible/ 沿用该模型的落地方式

*图源：Ansible 官方 Logo（ansible.com）+ 右侧自制图。*

Ansible 的通用执行模型：控制节点只需 SSH 与 Python 运行时，把模块与参数下发到被控节点执行，结果以 JSON 回传；被控节点不常驻 agent，playbook 声明「要达到什么」，重复执行结果一致（幂等）。左侧是 Ansible 官方 Logo，右侧是通用模型整理。本仓库 ansible/ 沿用同一模型并收敛成机器人发布流水线：5 套环境、12 种模式、`deploy.sh <模式> <环境> -l <主机>` 逐台推进、失败即停、可回滚（见图 1-3、图 1-7）。

---

### 小结 · 第 1 章复盘：认识 Ansible 方案

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 发布入口统一 | ./deploy.sh + 十二种模式归位 | 图 1-3 / 1-4 核对 |
| 发布过程可回滚 | 十道关口 + 逐台推进与回滚约束 | 图 1-7 与图 1-4 底部约束核对 |

**常见误解**

- × 以为目标机要装 Agent
- × 把发布模式当成独立脚本集合，忽略统一入口

**验证判据**

- ✓ 按图 1-3 说出十二种模式
- ✓ 按图 1-4 把模式归到阶段
- ✓ 按图 1-6 复述一次发布链

**本章总结**

Ansible 方案的收益是统一入口与可回滚；代价是目标机必须可 SSH，发布必须逐台推进。

**遗留问题与待确认**

- 不同环境的网络隔离策略未在本册逐项列出，待确认

**下一章**：[第 2 章 五套环境、vars 三份配置怎样划边界？](#第-2-章-五套环境vars-三份配置怎样划边界)

---

## 第 2 章 五套环境、vars 三份配置怎样划边界？

*inventory 管理本机、robots、staging、production、sim 与 demo；vars 三份发布配置 + lock.yml*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 五套环境、vars 三份配置怎样划边界？ |
| 学习目标 | 01. 列出五套环境与适用场景<br>02. 找到 vars 三份配置的位置<br>03. 按 inventory 要点完成首次准备 |
| 前置知识 | 第 1 章发布链；Ansible inventory 与 YAML 基础 |
| 核心概念 | 五套环境 · inventory · vars 三份 · 首次准备 · doctor.sh |
| 机制 | inventory 用主机与组定义本机及五套环境（共 6 组），-l 选择目标；vars 三份发布配置（release.yml、release-cross.yml、release-demo.yml）承接构建与 demo 安装，lock.yml 单独负责版本锁定。 |
| 案例 | 图 2-1 列出五套环境，图 2-2 给出 vars 三份发布配置与 lock.yml，代码页给出首次准备命令。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

inventory/ 管理本机、robots、staging、production、sim 和 demo（本机 hosts.yml + 五套环境共 6 组），用 -l 选择主机或组；demo 支持用户目录安装。

### 问题 · 图 2-1 五套环境

![环境名放在模式后，通过 -l 缩小目标。](images/diag_ans_2_1.png)

**读图结论**：环境名放在模式后，通过 -l 缩小目标。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 环境 | 用途 | 说明 |
|---|---|---|
| robots | 实际机器人 | deploy、release、cross-release 默认环境；artifact 模式部署 |
| staging | 预发布验收 | 严格 Ubuntu 22.04；交叉发布验收在此进行 |
| production | 生产环境 | 经审批复用 staging 验收的同一制品 |
| sim | 仿真环境 | sim playbook |
| demo | 演示环境 | 支持用户目录安装，vars/release-demo.yml |

图中五套环境之外，inventory/hosts.yml 是本机默认 inventory，合计 6 组。

### 形式化 · ansible/ 目录结构

~~~text
ansible/
├── deploy.sh                # 唯一入口：12 种模式
├── ansible.cfg              # Ansible 配置
├── inventory/
│   ├── robots/ staging/ production/ sim/ demo/
│   ├── group_vars/  host_vars/  hosts.yml
├── vars/
│   ├── release.yml          # 原生构建（SpaceHero）
│   ├── release-cross.yml    # 交叉构建（Profile/sysroot）
│   ├── release-demo.yml     # demo 用户目录安装
│   └── lock.yml             # 版本锁定（Ubuntu 22.04）
├── playbooks/               # 6 个：site / application 等
├── roles/                   # 10 个角色（autonomy_ops）
├── scripts/                 # doctor / artifact_delta 等
├── tests/  molecule/        # 语法、lint 与隔离回归
~~~

**要点**

- roles：artifact、build、config、dependencies、deployment_defaults、preflight、runtime_bootstrap、services、source、version_lock
- scripts：prepare_release、inspect_artifact、release_evidence、release_retention、smoke_runtime 等
- deploy.sh 缺工具时自动准备 .venv
- 直接调用 Ansible 前先 source .venv/bin/activate 并 ./scripts/install_collection.sh

roles 以 openbot.autonomy_ops Collection 的形式被引用，playbook 只做编排。

### 例子 · 图 2-2 vars 三份发布配置

![vars 下三份发布配置分别对应原生、交叉和 demo，lock.yml 单独负责版本锁定；-R FILE 可切换构建配置。](images/diag_ans_2_2.png)

**读图结论**：vars 下三份发布配置分别对应原生、交叉和 demo，lock.yml 单独负责版本锁定；-R FILE 可切换构建配置。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图解读**：vars/release.yml 给原生构建（container: SpaceHero、workspace、build_dir、build_args、artifact_path、install_prefix: /opt/autonomy）；vars/release-cross.yml 给交叉构建（cross_profile、sysroot（host/user/refresh/extra_dirs）、image、docker_platform、artifact_dir、build_args）；vars/release-demo.yml 给 demo 用户目录安装；vars/lock.yml 给版本锁定（生产基线 Ubuntu 22.04，默认不安装依赖，开启锁定依赖需填写精确 APT 版本）。-R FILE 可指定构建配置：默认原生 vars/release.yml、交叉 vars/release-cross.yml。

**图中要点**：

| 文件 | 用途 | 关键内容 |
|---|---|---|
| vars/release.yml | 原生构建 | container: SpaceHero、workspace、build_dir、build_args、artifact_path、install_prefix: /opt/autonomy |
| vars/release-cross.yml | 交叉构建 | cross_profile、sysroot（host/user/refresh/extra_dirs）、image、docker_platform、artifact_dir、build_args |
| vars/release-demo.yml | demo 安装 | 用户目录安装配置 |
| vars/lock.yml | 版本锁定 | 生产基线 Ubuntu 22.04，默认不安装依赖；开启锁定依赖需精确 APT 版本 |

### 例子 · 首次准备

~~~bash
# 1) 新工作区先初始化子模块
git submodule update --init --recursive

# 2) 检查本机构建工具和子模块（控制机交叉编译用 cross）
bash ansible/scripts/doctor.sh native
bash ansible/scripts/doctor.sh cross

# 3) 进入 ansible/，确认目标范围
cd ansible
./deploy.sh --list-hosts robots

# 4) 只读预检
./deploy.sh check robots -l robot01
./deploy.sh plan robots -l robot01 \
  --release-config vars/release.yml
~~~

**要点**

- deploy.sh 缺工具时自动准备 .venv
- 直接调用 Ansible 前先 source .venv/bin/activate 与 ./scripts/install_collection.sh
- 若 Git 报 not our ref，先确认子模块远端已发布主仓锁定的提交
- plan 通过再发布，是最省时间的一条习惯

首次配置见 ansible/docs/README.md；plan 会把架构、系统版本、磁盘与构建 ABI 一次对齐。

### 边界 · 图 2-3 inventory 配置要点

![生产与 staging 的每台目标都需配置 autonomy_health_probe_argv，否则 verify 输出缺探针结果。](images/diag_ans_2_3.png)

**读图结论**：生产与 staging 的每台目标都需配置 autonomy_health_probe_argv，否则 verify 输出缺探针结果。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 项 | 说明 |
|---|---|
| hosts.yml | 主机清单与组；先用 --list-hosts 确认范围 |
| group_vars / host_vars | 环境级与主机级变量；autonomy_cross_profile、autonomy_health_probe_argv 等 |
| autonomy_cross_profile | 交叉发布必填，同一批目标使用相同 Profile |
| autonomy_health_probe_argv | 目标机只读状态检查命令，默认超时 15 秒 |
| autonomy_artifact_incremental | 设为 true 启用增量传输 |
| autonomy_deploy_mode | artifact 或 source；机器人默认 artifact |

---

### 小结 · 第 2 章复盘：环境与 inventory

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 目标机分组清晰 | 本机 + 五套环境（6 组）+ -l 选择 | 图 2-1 / 2-3 核对 |
| 发布参数集中 | vars 三份发布配置 + lock.yml | 图 2-2 与变量文件核对 |

**常见误解**

- × 把 demo 当成 production 使用
- × 把环境变量写死在 inventory 里

**验证判据**

- ✓ 按图 2-1 说出每套环境的用途
- ✓ 按图 2-2 找到三份发布配置与 lock.yml
- ✓ 按代码页完成首次准备

**本章总结**

环境与 inventory 是发布边界：目标机分组、变量来源与首次准备必须在执行前说清楚。

**遗留问题与待确认**

- doctor.sh 的检查项以仓库最新脚本为准，待确认

**下一章**：[第 3 章 先查再执行：deploy.sh 怎么用？](#第-3-章-先查再执行deploysh-怎么用)

---

## 第 3 章 先查再执行：deploy.sh 怎么用？

*用法与默认、常用参数、check / plan / cross-release 预检、颜色与帮助*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 先查再执行：deploy.sh 怎么用？ |
| 学习目标 | 01. 复述默认模式与环境<br>02. 按任务选择常用参数<br>03. 先用预检再执行发布 |
| 前置知识 | 第 1–2 章模式与环境；shell 命令行基础 |
| 核心概念 | 用法与默认 · 常用参数 · 预检差异 · 先查再执行 · 颜色与帮助 |
| 机制 | 在 ansible/ 执行 ./deploy.sh [模式] [环境] [参数]；省略模式即 full；省略环境时 deploy、release、cross-release 默认 robots，其他 Ansible 模式默认本机；先跑 check / plan 再执行。 |
| 案例 | 图 3-1 给出常用参数，图 3-2 对照 check / plan / cross-release 三种预检，代码页给出先查再执行示例。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 3/6：问题✓ 直觉○ 形式化✓ 例子○ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

在 ansible/ 目录执行：./deploy.sh [模式] [环境] [参数]；./deploy.sh --help 查看按场景列出的示例。

### 问题 · 用法与默认

~~~bash
./deploy.sh [模式] [环境] [参数]
./deploy.sh --help
./deploy.sh --help --color=always

# 省略模式 = full；省略环境时
# deploy、release、cross-release 默认 robots，
# 其他 Ansible 模式默认本机
./deploy.sh release robots -l robot01 -K
./deploy.sh build -m autonomy/control -S
./deploy.sh verify robots -l robot01

# 环境变量 AUTONOMY_DEPLOY_ENV 可设默认环境，位置参数优先
~~~

**要点**

- 环境：robots / staging / production / sim / demo
- robot01 与 rk3588_robots 是示例名，使用前换成 inventory 中的名称
- 归档路径使用控制机上的绝对路径
- 带值的短选项用空格分隔；--release-config、--module、--base-artifact 支持 --名称=值

两种写法可混用：./deploy.sh build -m autonomy/control -S 与 ./deploy.sh build --module=autonomy/control --test。

### 形式化 · 图 3-1 常用参数

![cross-build 在控制机执行，支持构建和颜色参数；style 接收仓库相对路径和报告参数。](images/diag_ans_3_1.png)

**读图结论**：cross-build 在控制机执行，支持构建和颜色参数；style 接收仓库相对路径和报告参数。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 参数 | 可搭配模式 | 用法 |
|---|---|---|
| -l / --limit | 使用 inventory 的模式 | 选主机或组；cross-release 实际发布时必填 |
| -K / --ask-become-pass | 使用 inventory 的模式 | 提示输入目标机 sudo 密码；模块 plan 在系统安装模式下需要 |
| -R / --release-config | release、cross-build、cross-release、plan | 指定控制机构建配置 |
| -I / --incremental | build、cross-build、release、cross-release、deploy | 复用缓存或差分传输，必要时仍发完整制品 |
| -m / --module | build、cross-build、cross-release、plan | 可重复；选一级项目或 autonomy/<领域>，CMake 自动加依赖 |
| -B / --base-artifact | cross-build、cross-release、plan | 与至少一个 --module 同用；模块 cross-release 与模块 plan 必须提供 |
| -S / --test | build | 编译后运行当前 CMake 配置注册的 CTest；失败或未注册则停止 |
| -o / --report | style | 把完整格式检查报告写入指定文件 |
| -L / --color | 所有模式 | auto / always / never，默认 auto |
| -e / --extra-vars | 使用 inventory 的模式 | 临时覆盖变量；标量 KEY=VALUE，列表等用 JSON |
| -C / --check | Ansible 模式 | 预览支持检查模式的任务 |
| -D / --diff | 使用 inventory 的模式 | 显示文件差异，常与 -C 一起预览配置变更 |
| --list-hosts / --list-tasks / --list-tags / --syntax-check | 使用 inventory 的模式 | 列出目标、任务、标签或检查语法 |
| --private-key / -u / -v | 使用 inventory 的模式 | 指定 SSH 私钥、临时用户或提高日志详细度 |

### 形式化 · 图 3-2 预检差异：check / plan / cross-release

![plan 通过再发布，能提前发现架构、系统版本、磁盘与 ABI 不匹配。](images/diag_ans_3_2.png)

**读图结论**：plan 通过再发布，能提前发现架构、系统版本、磁盘与 ABI 不匹配。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 模式 | 检查内容 |
|---|---|
| check | 基础目标机检查：系统、架构、根分区空间 |
| plan | 还检查构建或发布目录所在文件系统的空间；加 -R 核对原生构建 ABI 或交叉 Profile |
| cross-release | 要求所选目标声明同一个交叉 Profile，并与发布配置一致 |
| 模块 plan | 必须提供 --base-artifact；系统安装模式下需要 sudo 读取健康检查点 |

### 形式化 · 先查再执行

~~~bash
# 列出单机或组，确认范围
./deploy.sh deploy robots -l robot01 --list-hosts
./deploy.sh cross-release staging -l rk3588_robots \
  --list-hosts

# 检查 playbook 语法
./deploy.sh deploy staging --syntax-check

# 常规预检、原生 ABI 预检、交叉 Profile 预检
./deploy.sh check robots -l robot01
./deploy.sh plan robots -l robot01 \
  --release-config vars/release.yml
./deploy.sh plan robots -l robot01 \
  --release-config vars/release-cross.yml

# 临时指定连接凭据
./deploy.sh check staging --limit robot01 -u deployer \
  --private-key "$HOME/.ssh/id_ed25519"
~~~

**要点**

- 列表和语法检查会跳过 release 的编译准备
- -l 选主机或组，环境名放在模式后
- -C -D 可预览配置变更差异
- 输出可能包含配置值，分享日志前先脱敏

先查再执行是这套流程最省时间的习惯：范围、语法、预检三步都不改目标机。

### 边界 · 图 3-3 颜色与帮助

![帮助按场景列出示例，终端标题青色、命令绿色，管道或重定向默认纯文本。](images/diag_ans_3_3.png)

**读图结论**：帮助按场景列出示例，终端标题青色、命令绿色，管道或重定向默认纯文本。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- 阶段提示用青色，错误用红色，格式检查警告用黄色、通过用绿色；Ansible 任务沿用自身状态颜色。
- auto 在管道和文件输出中保持纯文本，并遵循 NO_COLOR；显式 always 或 never 优先。
- style 的报告文件保持纯文本。
- 示例：./deploy.sh plan robots -l robot01 -L always；./deploy.sh style autonomy/control --color=never -o /tmp/autonomy-style.log。

---

### 小结 · 第 3 章复盘：deploy.sh 命令行

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 命令行为可预测 | 默认值 + 参数表 + 帮助 | --help 与图 3-1 核对 |
| 变更前可预检 | check / plan / cross-release 差异 | 图 3-2 与预检输出核对 |

**常见误解**

- × 不看默认值直接执行 full
- × 跳过预检，发布后才发现制品版本不对

**验证判据**

- ✓ 运行 --help 并复述默认
- ✓ 按图 3-2 对比三种预检
- ✓ 按代码页完成一次先查再执行

**本章总结**

deploy.sh 的第一原则是先查再执行：默认值、参数与预检差异清楚了，发布才可预测。

**遗留问题与待确认**

- 参数组合的完整合法性矩阵以脚本最新实现为准，待确认

**下一章**：[第 4 章 style 门禁与本机 / 远程构建如何产出制品？](#第-4-章-style-门禁与本机--远程构建如何产出制品)

---

## 第 4 章 style 门禁与本机 / 远程构建如何产出制品？

*style 门禁、本机 / 远程 build、模块编译、release 容器构建与失败模式*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | style 门禁与本机 / 远程构建如何产出制品？ |
| 学习目标 | 01. 按顺序通过 style 门禁与构建<br>02. 限制模块编译范围<br>03. 解读 release 容器构建制品 |
| 前置知识 | 第 3 章 deploy.sh；CMake、colcon 与容器构建基础 |
| 核心概念 | style 门禁 · 本机 build · 远程 build · 模块编译 · release 与制品 |
| 机制 | 构建先过 style 门禁，再按本机或 staging 编译机执行；模块编译可裁剪范围，release 用容器构建制品。 |
| 案例 | 图 4-1 给出 style 门禁，图 4-2 给出只编译指定模块，图 4-3 给出 release 容器构建与制品。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

只想部署到另一台机器用部署步骤；需要编译安装时看本章。

### 问题 · 图 4-1 构建前代码规范：style

![需要统一版本时设置 AUTONOMY_CLANG_FORMAT 与 AUTONOMY_CLANG_FORMAT_VERSION；发布工作流可从同名 GitHub 仓库变量读取预期版本。](images/diag_ans_4_1.png)

**读图结论**：需要统一版本时设置 AUTONOMY_CLANG_FORMAT 与 AUTONOMY_CLANG_FORMAT_VERSION；发布工作流可从同名 GitHub 仓库变量读取预期版本。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- 入口：在 ansible/ 执行 ./deploy.sh style，也可传仓库相对路径，如 ./deploy.sh style autonomy/task。
- 规则：遵循仓库各级 .clang-format 中基于 Google 的规则，检查第一方 Git 源码和新文件。
- 排除：第三方、构建目录和生成的 Protobuf 源文件。
- 门禁：任何警告或错误都会返回非零，源码保持原样；控制台打印首批诊断、总数和完整报告路径。
- 修复：python3 tools/python/clang_format_sources.py path/to/file.cpp，修完重新运行构建入口。
- 缓存：只复用已通过且源码、规则和格式化器均未变化的结果；AUTONOMY_STYLE_CACHE=0 强制重查。

### 直觉 · 本机编译

~~~bash
cd ansible
# 编译、测试并安装，不启动服务
build_dir="$PWD/../build-ansible"
./deploy.sh build -K \
  -e "autonomy_cmake_build_dir=$build_dir" \
  -e autonomy_cmake_jobs=4 \
  -e autonomy_build_test=true

# 默认安装到 /opt/autonomy；若它已是制品链接，
# 改用独立前缀
./deploy.sh build -K \
  -e autonomy_install_prefix=/opt/autonomy-dev
~~~

**要点**

- 缺少部署工具时入口会自动准备 Python 虚拟环境
- 确认结尾 failed=0
- CMake 缓存冲突时改用独立的 autonomy_cmake_build_dir，不要删 colcon 或其他构建目录
- 安装前缀若是 release 链接，改用独立机器或 /opt/autonomy-dev

本机 build 默认复用构建目录；-S/--test 会运行 CTest，失败或没有注册测试时返回非零。

### 形式化 · 远程编译（staging 编译机）

~~~bash
# 1) 修改 inventory/staging/hosts.yml 中编译机的地址
#    和用户，保留实际主机别名
# 2) 先检查，再编译（假设别名 robot01）
./deploy.sh check staging -l robot01
./deploy.sh build staging -l robot01 -K \
  -e autonomy_cmake_jobs=4 \
  -e autonomy_build_test=true

# 跳过依赖安装与 ccache
./deploy.sh build staging -l robot01 -K \
  -e autonomy_install_dependencies=false \
  -e autonomy_use_ccache=false

# 固定源码版本
repo_version=YOUR_APPROVED_40_CHARACTER_COMMIT
./deploy.sh build staging -l robot01 -K \
  -e "autonomy_repo_version=$repo_version"
~~~

**要点**

- 默认源码在目标机 /var/lib/autonomy/src/autonomy，构建目录为其 build/，安装到 /opt/autonomy
- 远程构建拉取仓库，不会同步控制机未提交的修改
- staging 默认要求 Ubuntu 22.04
- 其他构建参数见 roles/deployment_defaults/defaults/main.yml

确认 failed=0；远程编译适合依赖已就绪的 staging 主机。

### 例子 · 图 4-2 只编译指定模块

![原生 build 加 -m 只编译；cross-build 同时提供 -m 和 -B 才打包模块更新。](images/diag_ans_4_2.png)

**读图结论**：原生 build 加 -m 只编译；cross-build 同时提供 -m 和 -B 才打包模块更新。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- 命令：./deploy.sh build --module autodriver --module autonomy/transform。
- 行为：执行预检和格式门禁，自动编译依赖，打印独立的产物目录，不执行应用安装。
- 原生 build 加 --test：运行这次 CMake 配置注册的 CTest；失败或没有注册测试时返回非零。
- 交叉目标：运行验证在 staging 板端执行。
- 直接用 CMake：先 ./ansible/deploy.sh style，再 cmake -S . -B build/selected '-DAUTONOMY_BUILD_MODULES=autolink;autonomy/transform'，再 cmake --build build/selected --parallel。
- 模块范围：automsgs、autolink、autodriver、autoviz、automanip、autonomy 或 autonomy/<domain>。

### 例子 · 图 4-3 release 容器构建与制品

![release、cross-release 和现场 build 在编译前检查所选主机的 SSH、系统、架构、磁盘和所需命令。](images/diag_ans_4_3.png)

**读图结论**：release、cross-release 和现场 build 在编译前检查所选主机的 SSH、系统、架构、磁盘和所需命令。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 项 | 说明 |
|---|---|
| release | 使用已有构建容器编译、打包和部署，支持可选的第三方动态库及 Autoviz 插件打包 |
| vars/release.yml | container: SpaceHero、workspace: /workspace/autonomy、build_dir、build_args、artifact_path、install_prefix |
| 制品 | tarball + .sha256；控制机按制品摘要命名归档，构建失败时部署阶段不会开始 |
| 校验 | 控制机归档校验、目标机传输校验、临时解压、完整版本目录与稳定链接 |
| 默认制品目录 | ~/.autonomy/artifacts/ |
| release 默认不装依赖 | 目标须已有匹配的运行基线 |

### 边界 · 图 4-4 构建失败模式

![只处理出错的那一步，成功后再继续；分享日志前先脱敏。](images/diag_ans_4_4.png)

**读图结论**：只处理出错的那一步，成功后再继续；分享日志前先脱敏。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 工具或 Collection 找不到 | 缺 .venv 或安装源网络问题 | 检查宿主机 Python 3.12、venv 支持和安装源；手动 source .venv/bin/activate 并 install_collection.sh |
| 一键编译或打包失败 | release.yml 容器名/路径/build_args 不对 | 确认容器运行且编译依赖齐全 |
| CMake 缓存冲突 | 复用了别人的构建目录 | 改用独立的 autonomy_cmake_build_dir |
| checksum 或二进制检查失败 | tarball 与 .sha256 不是同一版本 | 重新打包/传输，不要跳过校验 |
| style 门禁失败 | 格式警告或错误 | clang_format_sources.py 修复后重跑 |
| 测试失败或未注册 | CTest 失败或没有注册测试 | 修复测试；-S 要求有注册用例 |

---

### 小结 · 第 4 章复盘：构建与制品

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 构建前代码合规 | style 门禁 | 图 4-1 检查 |
| 制品来源可追溯 | 本机 / 远程 build + release 容器 | 图 4-2 / 4-3 与产物核对 |

**常见误解**

- × 跳过 style 直接编译
- × 漏掉模块依赖只编单个包

**验证判据**

- ✓ 按图 4-1 通过 style 检查
- ✓ 按图 4-2 只编译一个模块
- ✓ 按图 4-3 核对一次 release 制品

**本章总结**

构建章的核心是制品可追溯：门禁、构建位置、模块范围与 release 容器共同决定最终交付物。

**遗留问题与待确认**

- staging 编译机的资源与构建时长未量化，待确认

**下一章**：[第 5 章 board 端交付怎样隔离工具链并保持一致？](#第-5-章-board-端交付怎样隔离工具链并保持一致)

---

## 第 5 章 board 端交付怎样隔离工具链并保持一致？

*cross-build / cross-release、五个 Profile、sysroot、缓存、基线与增量发布*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | board 端交付怎样隔离工具链并保持一致？ |
| 学习目标 | 01. 按五个 Profile 准备交叉编译环境<br>02. 说明 sysroot 与缓存的作用<br>03. 选择四种更新方式之一发布模块 |
| 前置知识 | 第 4 章构建与制品；交叉编译与 sysroot 基础 |
| 核心概念 | 五个 Profile · sysroot · 缓存 · 基线 · 四种更新方式 |
| 机制 | cross-build 在控制机用共享 Docker 镜像编译，工具链隔离只允许从 sysroot 取目标产物；cross-release 复用同一构建再走部署流程。 |
| 案例 | 图 5-1 列出五个交叉 Profile，图 5-2 给出板端交付六阶段，图 5-4 给出四行工具链隔离 CMake，图 5-6 对照四种更新方式。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子○ 边界✓ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

cross-build 在控制机用共享 Docker 镜像编译并生成制品；cross-release 先执行同一构建，再调用现有 Ansible 制品部署流程。

### 问题 · 图 5-1 五个交叉 Profile

![在目标的 inventory 或 group_vars 中填写 autonomy_cross_profile，例如 rockchip-rk3588-ubuntu2204。](images/diag_ans_5_1.png)

**读图结论**：在目标的 inventory 或 group_vars 中填写 autonomy_cross_profile，例如 rockchip-rk3588-ubuntu2204。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| Profile | 目标 |
|---|---|
| rockchip-rk3588-ubuntu2204 | RK3588 系列，Ubuntu 22.04（aarch64） |
| rockchip-rk3506-debian12 | RK3506 系列，Debian 12（armhf）；主机需明确声明 |
| nvidia-orin-nx-jetpack6 | Jetson Orin NX，JetPack 6 |
| nvidia-orin-nano-jetpack6 | Jetson Orin Nano，JetPack 6 |
| nvidia-agx-orin-jetpack6 | Jetson AGX Orin，JetPack 6 |

### 问题 · 图 5-2 板端交付六阶段

![前四段在控制机，后两段打到目标机](images/fig_cross_pipeline.png)

**读图结论**：前四段在控制机，后两段打到目标机

*图源：docs/source/02_Installation/images/fig_cross_pipeline.png*

每个交叉 Profile 固定了目标三元组、sysroot、工具链与构建镜像，因此一条命令只对应一个 Profile，但可同时选择该 Profile 下的多台机器人，同一批目标必须使用相同 Profile。交付链分六段：前四段（预检与目标匹配、采集 sysroot、拉取构建镜像、交叉编译与打包）都在控制机完成，cross-build 到此为止只出制品、不改动目标机；后两段（分发与激活、健康检查）由 cross-release 继续推到目标机。这种切分让「编译失败」和「部署失败」天然分开：cross-build 失败与目标机无关，cross-release 失败先看前两段是否用了同一 Profile。

### 直觉 · 准备一次

**① 构建共享镜像**

~~~bash
python3 docker/build_docker_x86_64.py
~~~

**② 编辑 `ansible/vars/release-cross.yml`，选择目标 Profile 与 sysroot**

~~~yaml
cross_profile: rockchip-rk3588-ubuntu2204
sysroot:
  host: 192.168.1.100
  user: robot
  refresh: false
build_args: ...
~~~

**③ 在目标 `inventory` 或 `group_vars` 填写**

~~~yaml
autonomy_cross_profile: rockchip-rk3588-ubuntu2204
~~~

**要点**

- 填写 sysroot.host 和 sysroot.user 后，首次使用或参考板设置改变时才重新采集
- 板端 SDK 更新时 sysroot.refresh: true 显式刷新，完成后恢复 false
- 直接使用预置 sysroot 时省略整个 sysroot 字段
- 镜像内需有与 sysroot 中目标库匹配的宿主 protoc；启用 gRPC 时还需 grpc_cpp_plugin

目标机预先安装 Autonomy 所需的运行库和 SDK；sysroot 默认缓存于 tools/cross-build/work/sysroots/<profile>。

### 直觉 · 一键命令

~~~bash
# 检查 inventory、SSH、目标 OS、ABI 和磁盘（cross-release 内会自动执行）
./deploy.sh plan robots -l robot01 \
  --release-config vars/release-cross.yml

# 增量交叉编译并打包，输出制品路径和校验值
./deploy.sh cross-build --incremental

# 只交叉编译所选模块，自动带上依赖，输出构建目录
./deploy.sh cross-build --incremental \
  --module automsgs --module autonomy/control

# 增量编译一次，向选中的机器人增量分发
./deploy.sh cross-release robots -l robot01 -K --incremental

# 向一组同 Profile 的机器人分发
./deploy.sh cross-release robots -l rk3588_robots -K --incremental

# 单独复核当前安装和服务，不重启
./deploy.sh verify robots -l robot01
~~~

**要点**

- 首次构建没有缓存时会编译全部内容，后续由 Ninja 只重编受影响目标
- 缓存位于 tools/cross-build/work/incremental/<profile>/，同一源码目录可跨提交复用
- 镜像、sysroot 内容、工具链或 CMake 参数变化时会启用新缓存
- 省略 --incremental 可强制全新交叉构建

cross-release 支持 robots 与 staging，默认逐台验证再继续；RK3506 主机部署时会核对 Debian 12 和 armhf。

### 形式化 · 图 5-3 sysroot 与缓存细节

![交叉制品记录目标 Profile、系统版本、ABI 和源码提交，打包时检查目标 ELF；第三方运行库由目标系统提供。](images/diag_ans_5_3.png)

**读图结论**：交叉制品记录目标 Profile、系统版本、ABI 和源码提交，打包时检查目标 ELF；第三方运行库由目标系统提供。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- sysroot 采集：控制机按 sysroot.host / sysroot.user 采集，extra_dirs 可加额外目录（如 /opt/vendor-sdk）。
- 摘要复用：控制机采集的 sysroot 在文件元数据一致时复用内容摘要；CROSS_BUILD_REHASH_SYSROOT=1 强制重新计算。
- 构建缓存：tools/cross-build/work/incremental/<profile>/，同一源码目录可跨提交复用。
- 缓存失效：镜像、sysroot 内容、工具链或 CMake 参数变化时启用新缓存。
- 每次发布：使用新的安装目录；省略 --incremental 强制全新交叉构建。
- 宿主工具：镜像内有多套 Protobuf 工具时，在 build_args 用 -DAUTONOMY_HOST_PROTOC=... 选定宿主版本。

### 边界 · 图 5-4 工具链隔离的四行 CMake

![只允许从 sysroot 取目标产物](images/fig_toolchain_guards.png)

**读图结论**：只允许从 sysroot 取目标产物

*图源：docs/source/02_Installation/images/fig_toolchain_guards.png*

交叉编译最容易犯的错是「混进了宿主工具链」：编译看似成功，链接却指向控制机的 glibc 或宿主库，制品到板端才报不可执行。隔离靠 CMake 的四行工具链设置完成——指定目标系统名、限制只从 sysroot 查找库与头文件、指定交叉编译器、禁用宿主库搜索。配套三条运维约定：控制机采集的 sysroot 在文件元数据一致时复用内容摘要，CROSS_BUILD_REHASH_SYSROOT=1 可强制重算；构建缓存放在 tools/cross-build/work/incremental/<profile>/，同一源码目录可跨提交复用，但镜像、sysroot 内容、工具链或 CMake 参数变化时启用新缓存；每次发布使用新的安装目录，省略 --incremental 就强制全新交叉构建。镜像内有多套 Protobuf 工具时，用 -DAUTONOMY_HOST_PROTOC=... 选定宿主版本。

### 边界 · 增量部署指定模块

~~~bash
# 前置：先把 cross-build --incremental 生成的完整制品
# 部署并验收，保留归档
# 目标机需配置 autonomy_health_probe_argv

base=/absolute/path/to/current-autonomy.tar.gz

./deploy.sh plan robots -l robot01 -K \
  --base-artifact "$base" --module automsgs \
  --module autonomy/control

./deploy.sh cross-release robots -l robot01 -K \
  --base-artifact "$base" --module automsgs \
  --module autonomy/control
~~~

**要点**

- cross-release 自动执行同一预检，先核对活动版本、原基线、健康检查点和服务集合
- 系统安装需要 sudo 读取受保护的检查点；发布锁内再次核对活动版本
- 自动启用增量编译和增量传输，把模块运行文件合入完整制品
- 保留现场配置和 systemd 单元；验证失败时恢复旧版本并复检

适用 robots 和 staging；基线与模块构建的 Profile、sysroot 和镜像必须一致。

### 边界 · 图 5-5 模块发布的边界

![先生成制品时把 cross-release 换成 cross-build --base-artifact ... --module ...，再按 deploy 用法分发。](images/diag_ans_5_5.png)

**读图结论**：先生成制品时把 cross-release 换成 cross-build --base-artifact ... --module ...，再按 deploy 用法分发。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 项 | 说明 |
|---|---|
| 适用环境 | robots 和 staging |
| 前提 | 活动版本与基线匹配，目标配置了健康探针，Profile/sysroot/镜像一致 |
| 保留 | 现场配置与 systemd 单元 |
| 不适用 | 服务集合变化时必须走完整部署；push 与 restart 都不修改服务集合 |
| 文件归属 | 模块制品记录该模块组写入的运行时文件；相同模块组再发布时移除已记录但不再生成的文件 |
| 首次模块更新 | 完整基线没有模块文件归属记录，不会删除其中的历史文件 |
| 需完整发布 | 清理完整基线历史文件、更新现场配置或引入不兼容 ABI |

### 边界 · 图 5-6 深入：四种更新方式改什么、不改什么

![push 与 restart 永远不动服务集合；只有完整部署能改 systemd 单元与现场配置](images/diag_ans_5_6.png)

**读图结论**：push 与 restart 永远不动服务集合；只有完整部署能改 systemd 单元与现场配置

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图解读**：四种更新方式的差别在于「改动边界」：push 只同步配置且有变更才重启，restart 只重启已安装的 systemd 服务，两者都不修改服务集合，因此服务集合一旦变化就必须走完整部署。cross-release --module 是模块增量发布：只替换该模块组的运行时文件并合入基线，保留现场配置与 systemd 单元，前提是活动版本与基线匹配、目标已配置健康探针、Profile/sysroot/镜像一致，且只适用于 robots 与 staging；文件归属记录确保相同模块组再次发布时会删除上次记录但本次不再生成的文件，但第一次模块更新面对的是完整基线、没有归属记录，所以不会删除其中的历史文件。需要清理完整基线历史文件、更新现场配置或引入不兼容 ABI 时，都必须回到完整部署。build -m 只是编译期缩短时间的手段，CMake 自动纳入依赖。

**图中要点**：

| 操作 | 改动范围 | 明确不改 | 使用判据 / 前提 |
|---|---|---|---|
| push | 只同步配置，有变更才重启服务 | 不换制品、不改服务集合 | 只改配置时用；服务集合变化必须走完整部署 |
| restart | 重启已安装的 systemd 服务 | 不换制品、不同步配置 | 服务卡死或需重读配置时用；失败仍按健康探针判 |
| cross-release --module M --base-artifact B | 只替换该模块组的运行时文件并合入基线 | 保留现场配置与 systemd 单元 | 仅 robots / staging；活动版本与基线匹配、已配健康探针、Profile/sysroot/镜像一致 |
| deploy 完整制品 | 完整分发、激活版本与配置 | — | 服务集合变化、清理完整基线历史文件、更新现场配置或引入不兼容 ABI 时必须走它 |
| build -m autonomy/control | 只编译指定模块（CMake 自动纳入依赖） | 不涉及分发与目标机 | 开发期缩短编译时间；与 -B 搭配不当会拒绝发布 |

### 验证 · 分发已有归档

~~~bash
archive=/absolute/path/to/autonomy-artifact.tar.gz
sha=$(awk '{print $1}' "$archive.sha256")
./deploy.sh deploy robots -l robot01 -K \
  -e "autonomy_artifact_path=$archive" \
  -e "autonomy_artifact_sha256=$sha"

# 制品配置自定义 install_prefix 时
./deploy.sh deploy robots -l robot01 -K \
  -e "autonomy_artifact_path=$archive" \
  -e "autonomy_artifact_sha256=$sha" \
  -e autonomy_install_prefix=/your/prefix
~~~

**要点**

- 默认制品目录 ~/.autonomy/artifacts/
- --release-config FILE 可切换 Profile 配置
- 已有归档的 deploy 也支持 --incremental
- 完整版本及回滚用法见部署指南

cross-build 输出中的 autonomy_artifact_path 可直接用于 deploy。

---

### 小结 · 第 5 章复盘：交叉编译与模块发布

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 目标产物只来自 sysroot | 工具链隔离 CMake + 共享 Docker 镜像 | 图 5-1 / 5-4 核对 |
| 模块发布可回滚 | 四种更新方式 + 基线 | 图 5-6 对照修改范围 |

**常见误解**

- × 让构建系统从宿主环境偷取库
- × 不更新基线就做增量发布

**验证判据**

- ✓ 按代码页完成一次准备与一键命令
- ✓ 按图 5-4 检查一次工具链隔离
- ✓ 按图 5-6 为一种场景选更新方式

**本章总结**

交叉编译的关键是隔离与复用：sysroot 隔离目标产物，缓存与基线保证增量发布不偏离已验证制品。

**遗留问题与待确认**

- 不同目标板的 Profile 参数需按仓库 profile 文件确认，待确认

**下一章**：[第 6 章 失败时如何先自动恢复再人工介入？](#第-6-章-失败时如何先自动恢复再人工介入)

---

## 第 6 章 失败时如何先自动恢复再人工介入？

*主机锁、配置快照、版本链接、增量分发、verify 与回滚*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | 失败时如何先自动恢复再人工介入？ |
| 学习目标 | 01. 复述滚动发布的四道保护<br>02. 按条件触发自动回滚<br>03. 用命令行恢复旧版本或分发增量 |
| 前置知识 | 第 2–5 章环境、命令行、构建与模块发布 |
| 核心概念 | 主机锁 · 配置快照 · 版本链接 · 健康探针 · 回滚条件 |
| 机制 | 发布按主机逐台激活，制品发布、配置推送与服务重启共用 .deployment-lock；失败时按健康探针先自动回滚，不满足条件再人工介入。 |
| 案例 | 图 6-2 画出四道保护与两条出路，图 6-5 演示 verify 失败后怎么回滚，图 6-6 列出回滚未发生的排查点。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 4/6：问题✓ 直觉○ 形式化✓ 例子✓ 边界✓ 验证○ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

发布按主机逐台激活（默认一批一台）；制品发布、正式配置推送与服务重启共用目标机的 .deployment-lock。

### 问题 · 图 6-1 滚动发布的四个机制

![版本目录在 /opt/autonomy-releases/，配置在 /etc/autonomy，运行数据在 /var/lib/autonomy。](images/diag_ans_6_1.png)

**读图结论**：版本目录在 /opt/autonomy-releases/，配置在 /etc/autonomy，运行数据在 /var/lib/autonomy。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 机制 | 位置 | 行为 |
|---|---|---|
| 主机锁 | .deployment-lock/ | 同一台机同时只允许一个变更操作；owner.json 记录操作类型与 UTC 开始时间 |
| 配置快照 | 配置目录同级的 .autonomy-config-* | 推送前保存，无变更则删除 |
| 失败留存 | 快照下的 failed-config/ | 保留导致健康检查失败的配置 |
| 版本链接 | /opt/autonomy 与 /opt/autonomy.previous | 激活时切换，旧版保留供回滚 |

### 问题 · 图 6-2 一次发布的四道保护与两条出路

![主机锁串行化、快照可回退、版本链接可切换、健康探针做判据；失败时先自动恢复，不满足条件再人工介入。](images/ansible_rollback.png)

**读图结论**：主机锁串行化、快照可回退、版本链接可切换、健康探针做判据；失败时先自动恢复，不满足条件再人工介入。

*自制图：依据 docs/source/02_Installation/10_ansible_ops.md 与 ansible/docs/deployment.md*

把一次发布画成流程，保护点有四个：① 取主机锁（.deployment-lock/owner.json 记录操作类型与 UTC 开始时间，同一台机同时只允许一个变更操作）；② 配置快照（.autonomy-config-* 在推送前保存，无变更则删，有变更才重启服务）；③ 传输校验（SHA-256 校验，临时解压到完整版本目录后再激活）；④ 切换链接（/opt/autonomy 切到新版，旧版留在 /opt/autonomy.previous）。之后重启并跑健康探针（autonomy_health_probe_argv，默认超时 15 秒）。探针通过即期成功：删无变更快照、释放锁、写审计记录、failed=0；探针失败进入恢复分支——该机有上一版健康记录且服务集合与 systemd 单元内容能保持一致时，自动恢复旧制品链接与配置快照并复检；条件不足则停住等人工。人工顺序是 restore_config.py <配置目录> <快照路径> → deploy.sh restart → deploy.sh verify，灰色虚线那一格是提醒：只切 /opt/autonomy.previous 不会恢复 /etc/autonomy。

### 形式化 · 图 6-3 滚动发布与回滚判定

![若该机有上一版健康记录，且服务集合与 systemd 单元内容能保持一致，控制机会恢复旧制品链接与配置快照并复检。](images/diag_ans_6_3.png)

**读图结论**：若该机有上一版健康记录，且服务集合与 systemd 单元内容能保持一致，控制机会恢复旧制品链接与配置快照并复检。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中步骤**：

1. **取主机锁** — 写 .deployment-lock/owner.json，记录操作类型与 UTC 时间。
2. **激活新版本** — 切换 /opt/autonomy 链接，旧版移到 /opt/autonomy.previous。
3. **配置快照** — 推送前保存 .autonomy-config-*，有变更才重启服务。
4. **健康检查** — 执行 autonomy_health_probe_argv，默认超时 15 秒。
5. **失败判定** — 停止后续批次；检查是否有上一版健康记录、服务集合与 systemd 单元是否一致。
6. **自动恢复** — 条件满足时恢复旧制品链接与配置快照并复检；否则人工处理。

### 形式化 · 图 6-4 回滚条件与人工恢复

![处理遗留锁前先核对控制机和目标机上是否还有部署任务。](images/diag_ans_6_4.png)

**读图结论**：处理遗留锁前先核对控制机和目标机上是否还有部署任务。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- 自动回滚条件：上版已有健康记录，且服务集合和 systemd 单元内容能保持一致。
- 条件不足：停在那里等人工处理，不会盲目继续。
- 只切版本链接不够：/opt/autonomy.previous 不会恢复 /etc/autonomy。
- 人工恢复顺序：roles/artifact/files/restore_config.py <配置目录> <快照路径> → ./deploy.sh restart → ./deploy.sh verify。
- 失败配置：保存在快照的 failed-config/，供定位问题。
- 重复部署：重复部署当前已验收的完整制品也会先保护现场配置，失败且满足条件时恢复部署前配置并复检。

### 形式化 · 图 6-5：verify 失败之后，回滚怎么走

<video controls loop muted playsinline preload="metadata" poster="images/poster_gif_an_rollback.png" aria-label="verify 失败之后，回滚怎么走" style="width:100%;height:auto;border-radius:14px;">
  <source src="videos/gif_an_rollback.mp4" type="video/mp4">
  当前查看器不支持 HTML5 视频，请打开下方视频链接或 GIF 兼容版。
</video>

[播放 2K 视频](videos/gif_an_rollback.mp4) · [查看 4K 封面](images/poster_gif_an_rollback_4k.png) · [GIF 兼容版](images/gif_an_rollback.gif)

**读图结论**：失败不再继续后续批次：先停，再按 restore_config → restart → verify 把旧版拉回来

> ▶ 视频（2480×1134 · 30 fps）：页面内按需播放；PPT 放映时自动循环。GIF 文件保留为兼容备份。

*自制视频：依据 docs/source/02_Installation 与 ansible 源码整理*

视频按五步走一遍 verify 失败后的回滚：① verify 失败——健康探针超时或版本不符，判定失败，停止后续批次；② 停止后续批次——不再往下发，避免多个节点同时带病运行；③ restore_config.py 恢复快照——roles/artifact/files/restore_config.py <配置目录> <快照路径>，只切版本链接不够，/opt/autonomy.previous 不会恢复 /etc/autonomy；④ deploy.sh restart——按服务单元依次重启；⑤ deploy.sh verify——重新核对版本、服务状态与健康探针。自动恢复的前提：存在上一版健康记录，且服务集合与 systemd 单元一致；条件不足时按这条人工顺序处理。失败配置保留在快照的 failed-config/ 供定位。

### 形式化 · 图 6-6 深入：回滚没有发生或恢复后仍异常的原因与动作

![自动回滚是有条件的；条件不足时停下来等人工，比盲目切回去更安全](images/diag_ans_6_5.png)

**读图结论**：自动回滚是有条件的；条件不足时停下来等人工，比盲目切回去更安全

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图解读**：回滚没有自动发生，原因通常是两个条件之一不满足：该机没有上一版健康记录，或者服务集合与 systemd 单元内容无法与旧版保持一致；此时控制机会停在那里等人工处理，不会盲目继续。人工恢复最容易犯的错是只手工切 /opt/autonomy.previous——它不会恢复 /etc/autonomy，正确顺序是先用 roles/artifact/files/restore_config.py <配置目录> <快照路径> 还原配置，再 ./deploy.sh restart，最后 ./deploy.sh verify。导致健康检查失败的配置保留在快照下的 failed-config/ 供定位；重复部署当前已验收的完整制品也会先保护现场配置，失败且满足条件时恢复部署前配置并复检。处理遗留锁之前，先核对控制机和目标机上是否还有部署任务，确认无任务再清理。

**图中要点**：

| 原因 | 判定依据 | 正确动作 | 常见错误 |
|---|---|---|---|
| 缺上一版健康记录 | 该机没有上一版健康记录可依据 | 人工恢复：restore_config.py → restart → verify；必要时完整部署 | 以为健康检查失败一定会自动回滚 |
| 服务集合或 unit 变化 | 服务集合与 systemd 单元内容无法与旧版保持一致 | 停止后续批次，保持现场人工处理；消除差异后完整部署 | 强行切回旧版链接，unit 不匹配导致服务起不来 |
| 只切了版本链接 | 还原了 /opt/autonomy.previous，但 /etc/autonomy 未恢复 | 先 restore_config.py <配置目录> <快照路径>，再 restart、verify | 只改链接就宣称回滚完成，异常依旧 |
| 遗留 .deployment-lock | owner.json 仍在，部署提示已有任务进行 | 先核对控制机与目标机是否还有部署任务，确认无任务后再清理 | 直接删锁，导致并发发布互相覆盖 |

### 形式化 · 回滚到旧版本

~~~bash
# 1) 在控制机 ~/.autonomy/artifacts/ 放入已验收旧版本的
#    autonomy.tar.gz 与 autonomy.tar.gz.sha256，
#    先保留当前制品原件
artifact_dir="$HOME/.autonomy/artifacts"
artifact="$artifact_dir/autonomy.tar.gz"
(cd "$artifact_dir" && sha256sum --check \
  autonomy.tar.gz.sha256)
artifact_sha=$(cut -d ' ' -f 1 \
  "$artifact_dir/autonomy.tar.gz.sha256")

# 2) 用旧制品直接部署，不要用会重新编译的 release
./deploy.sh deploy robots -l robot01 -K \
  -e "autonomy_artifact_path=$artifact" \
  -e "autonomy_artifact_sha256=$artifact_sha"

# 3) 确认 failed=0 后验收目标服务和平台功能
~~~

**要点**

- 回滚不会删除额外配置，也不恢复地图和运行数据
- 失败后需要人工核对当前状态
- 生产环境回滚走 CI/CD：选择已验收旧版本的 staging run、原始提交和架构
- 不要只手工切换 /opt/autonomy.previous

回滚必须同时恢复版本链接与配置，缺一不可。

### 形式化 · 增量分发

~~~bash
# 已有制品：deploy
./deploy.sh deploy robots -l robot01 -K \
  --incremental

# 增量编译并部署：cross-release
./deploy.sh cross-release robots -l robot01 -K \
  --incremental

# 仅需编译、打包时
./deploy.sh cross-build --incremental

# 在 inventory 启用增量传输
autonomy_artifact_incremental: true
~~~

**要点**

- 目标核对当前版本的文件摘要，复用内容相同的文件，只接收变动文件及归档元数据
- 同一次 --incremental 发布中，基础摘要一致的主机共用控制机生成的差分包
- 首次安装、找不到当前受管版本或差分未节省传输时传完整包
- 目标仍生成完整新版本目录，照常重启检查并保留旧版供回滚

现场 build 和原生 release 已复用各自的构建目录。

### 例子 · 图 6-7 日常运维命令

![verify 的输出应包含安装版本、服务状态与已配置探针的结果；三项缺一，说明 inventory 里对应配置没写。](images/diag_ans_6_6.png)

**读图结论**：verify 的输出应包含安装版本、服务状态与已配置探针的结果；三项缺一，说明 inventory 里对应配置没写。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 操作 | 命令 | 要点 |
|---|---|---|
| 同步配置 | ./deploy.sh push robots -l robot01 -K | 先 --check --diff 预览；有变化才重启，无变化不重启；同名覆盖，额外文件保留 |
| 只重启 | ./deploy.sh restart robots -l robot01 -K | 重启已安装的 systemd 服务 |
| 更新版本 | ./deploy.sh release robots -l robot01 -K | 重新编译、打包并部署；完整部署会重新安装制品中的配置 |
| 核对版本 | ./deploy.sh verify robots -l robot01 -K -e autonomy_artifact_sha256=<摘要> | 只读核对安装版本、服务与健康探针 |
| 查看清理候选 | ./deploy.sh verify robots -l robot01 -K -e autonomy_show_release_retention=true | 只读列出历史版本清理候选；正在发布时不列出 |

### 例子 · 查看目标机状态

~~~bash
# SSH 登录目标机后
readlink -f /opt/autonomy
systemctl status autonomy-task --no-pager
journalctl -u autonomy-task -n 100 --no-pager

# 目标机使用 Autolink 命令
/opt/autonomy/bin/autolink --help
env_dir=/opt/autonomy/share/autonomy/environment
source "$env_dir/library_path.sh"
autolink node list
~~~

**要点**

- 当前版本在 /opt/autonomy-releases/，配置在 /etc/autonomy，运行数据在 /var/lib/autonomy
- 历史版本不会自动清理，不要删除当前或 previous 引用的目录
- 日志默认写入运行账号的 ~/.autonomy/log，目录自动创建
- 临时改日志目录：GLOG_log_dir=/path/to/log /opt/autonomy/bin/autolink node list

默认发布配置启用 BUILD_TOOLS=ON，同时安装 Autolink 运行库和命令行工具；用户目录安装时把 /opt/autonomy 替换为实际目录。

### 边界 · 图 6-8 发布失败模式

![push 无变化时不重启；需要强制加载配置时执行 restart。](images/diag_ans_6_7.png)

**读图结论**：push 无变化时不重启；需要强制加载配置时执行 restart。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 提示已有部署在进行 | 遗留 .deployment-lock | 看 owner.json，确认无任务后清理 |
| 健康检查失败后停住 | 后续批次被主动停止 | 查 failed-config/，修复后重发 |
| 回滚没有发生 | 缺上一版健康记录或服务集合变了 | 人工恢复，必要时完整部署 |
| 只切了版本链接仍异常 | /etc/autonomy 没恢复 | 跑 restore_config.py 再重启 |
| 模块发布被拒 | 活动版本与基线不匹配 | 换匹配的 --base-artifact |
| 差分没有变快 | 文件摘要差异大 | 属正常，工具会回落到完整包 |
| 服务启动失败 | 配置权限、二进制或动态库问题 | systemctl status / journalctl 排查；push 无变化不重启，需要时 restart |

---

### 小结 · 第 6 章复盘：发布、滚动与回滚

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 发布串行且可恢复 | 主机锁 + 快照 + 版本链接 | 图 6-1 / 6-2 核对 |
| 失败先自动回滚 | verify 失败触发回滚 + 人工恢复条件 | 图 6-5、图 6-6 核对 |

**常见误解**

- × 跳过热节点验证直接发下一台
- × 没有快照就改配置，失败后无法恢复

**验证判据**

- ✓ 按图 6-3 判断一次滚动发布是否继续
- ✓ 按代码页执行一次回滚
- ✓ 按图 6-6 排查一次回滚未发生

**本章总结**

发布的安全来自四道保护：锁串行化、快照可回退、版本链接可切换、健康探针做判据。

**遗留问题与待确认**

- 健康探针的阈值与超时需按服务确认，待确认

**下一章**：[第 7 章 staging 到 production 的晋级凭什么可信？](#第-7-章-staging-到-production-的晋级凭什么可信)

---

## 第 7 章 staging 到 production 的晋级凭什么可信？

*GitHub Actions、staging→production、健康探针、审计保留与当前边界*

| 章节要素 | 内容 |
|---|---|
| 本章问题 | staging 到 production 的晋级凭什么可信？ |
| 学习目标 | 01. 说出 CI 阶段的门禁<br>02. 复述 staging 验收与 production 晋级流程<br>03. 按排障速查定位一次发布失败 |
| 前置知识 | 第 4–6 章构建、交叉编译与发布回滚 |
| 核心概念 | CI 工作流 · staging 验收 · production 晋级 · 健康探针 · 当前边界 |
| 机制 | CI 跑 ansible-lint、语法检查与 Molecule；生产晋级复用 staging 验收过的同一制品，按提交、Profile 与 SHA-256 校验并保留审计。 |
| 案例 | 图 7-3 给出 staging 验收与 production 晋级流程，图 7-6 给出晋级校验与保留期，图 7-8 标明当前边界。 |

> 阅读路线：问题 → 直觉 → 形式化 → 例子 → 边界 → 验证 → 小结。本章正文覆盖 5/6：问题✓ 直觉✓ 形式化✓ 例子✓ 边界○ 验证✓ 小结✓（✓ 有正文页，○ 未覆盖；小结由章末复盘收口）。

CI 侧有 ansible-lint、语法检查与 Molecule 场景；生产晋级复用 staging 验收过的同一制品，按提交、Profile 与 SHA-256 校验并保留审计。

### 问题 · 图 7-1 CI/CD 准备

![交叉构建需要标签为 autonomy-cross-<profile> 的受信任 Linux runner，预装 Docker、共享构建镜像、clang-format 和对应 sysroot。](images/diag_ans_7_1.png)

**读图结论**：交叉构建需要标签为 autonomy-cross-<profile> 的受信任 Linux runner，预装 Docker、共享构建镜像、clang-format 和对应 sysroot。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图解读**：交叉构建需要标签为 autonomy-cross-<profile> 的受信任 Linux runner，预装 Docker、共享构建镜像、clang-format 和对应 sysroot。

**图中要点**：

| 步骤 | 内容 |
|---|---|
| 1 | 确认目标机与制品 OS、CPU 架构、运行依赖基线匹配；staging/production 严格 Ubuntu 22.04 |
| 2 | 修改 staging/production inventory，确认 GitHub 托管部署 runner 能访问目标，发布用户具有免交互 sudo 权限 |
| 3 | 创建 GitHub Environments staging、production，设置审批人，限制到同一受保护的发布分支；配置 AUTONOMY_SSH_PRIVATE_KEY、AUTONOMY_SSH_KNOWN_HOSTS secrets |
| 4 | 审核 vars/lock.yml：当前生产基线 Ubuntu 22.04，默认不安装依赖；若开启锁定依赖安装，必须先填写精确 APT 版本 |
| 5 | 在分支保护中启用 Ansible workflow 的必需检查 |

### 问题 · 健康探针配置示例

~~~yaml
# inventory 中配置目标机只读状态检查，默认超时 15 秒
autonomy_health_probe_argv:
  - /usr/local/libexec/autonomy-bridge-probe
  - --bridge
  - /opt/autonomy/bin/autonomy.bridge
  - --target
  - 127.0.0.1:5005
~~~

**要点**

- 启用 Bridge 的主机可安装 scripts/probe_bridge.py 到 /usr/local/libexec/autonomy-bridge-probe，权限 0755
- 探针检查只读心跳的应用状态、序号和时间戳
- staging 和 production 的每台目标都需配置
- 探针配置错时 verify 会报失败而不改状态

系统安装模式下模块 plan 需要 sudo 读取受保护的检查点。

### 直觉 · 图 7-2 发布到 staging

![none 只生成制品，不算 staging 发布；格式门禁失败时可从 workflow 下载 autonomy-style-report。](images/diag_ans_7_2.png)

**读图结论**：none 只生成制品，不算 staging 发布；格式门禁失败时可从 workflow 下载 autonomy-style-report。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中步骤**：

1. **准备 runner** — 选择 cross_profile 时准备 autonomy-cross-<profile> runner，sysroot 放 runner 工具缓存 autonomy-cross/sysroots/<profile>/。
2. **触发工作流** — GitHub Actions → Autonomy release → Run workflow。
3. **填写参数** — revision（完整 40 位小写 SHA）、architecture、limit（先指定一台主机）。
4. **选择环境** — artifact_run_id 留空，deploy_environment 选 staging，触发并完成环境审批。
5. **等待成功** — 等整个 run 成功，再验收目标平台功能；记录该 run 的数字 ID。

### 形式化 · 图 7-3 CI/CD 晋级：staging 验收一次，production 用同一份制品

![制品用 SHA-256 锁定；accepted.json 是晋级凭证，记录提交、架构、交叉 Profile 与摘要](images/diag_ansible_ci.png)

**读图结论**：制品用 SHA-256 锁定；accepted.json 是晋级凭证，记录提交、架构、交叉 Profile 与摘要

*自制图：依据 ansible/docs/ci-cd.md 与 ci-cd 校验规则整理*

CI/CD 分两条泳道。staging 泳道：在 GitHub Actions 选择 Autonomy release → Run workflow，填写完整 40 位小写 SHA 的 revision 与 architecture；artifact_run_id 留空，deploy_environment 选 staging，完成环境审批；等整个 run 成功后再验收目标平台功能，记录该 run 的数字 ID。验收通过生成 accepted.json，记录提交、architecture、cross_profile 与 SHA-256。production 泳道：再次触发工作流，选择与 staging 相同的提交、架构与 cross_profile，填写该 staging run ID；deploy_environment 选 production，limit 填生产目标并提交审批；生产阶段直接下载 staging 验收过的同一制品，核对 run 成功状态与 accepted.json 中的 commit、architecture、cross_profile 与 SHA-256，等整个 run 成功后再做平台验收。晋级校验三要素是同一提交（完整 40 位小写 SHA）、architecture、cross_profile，且在同一发布分支；deploy_environment=none 只生成制品，不算 staging 发布；旧 run 若只有尝试记录 deployment-audit.json 须重新执行 staging 验收；审计记录存在不等于发布成功，不得关闭生产检查绕过失败。保留期默认制品及验收记录 30 天、部署审计 90 天；交叉构建需要标签为 autonomy-cross-<profile> 的受信任 Linux runner，sysroot 放 runner 工具缓存 autonomy-cross/sysroots/<profile>/。回滚时选择已验收旧版本的 staging run、原始提交与架构。

### 形式化 · 图 7-4 推广到生产或回滚

![生产阶段直接下载 staging 验收过的制品，核对 run 成功状态与 accepted.json 中记录的提交、Profile 和 SHA-256。](images/diag_ans_7_4.png)

**读图结论**：生产阶段直接下载 staging 验收过的制品，核对 run 成功状态与 accepted.json 中记录的提交、Profile 和 SHA-256。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中步骤**：

1. **再次触发** — GitHub Actions → Autonomy release → Run workflow。
2. **同一制品** — 在同一发布分支选择与 staging 相同的提交、架构和 cross_profile，并填写该 staging run ID。
3. **选 production** — deploy_environment 选 production，limit 填生产目标，提交审批。
4. **验收** — 等整个 run 成功，再做平台验收。
5. **回滚** — 选择已验收旧版本的 staging run、原始提交和架构。

### 例子 · 图 7-5 CI/CD 审计与保留

![生产晋级复用 staging 验收的同一制品，按提交、Profile 和 SHA-256 校验并保留审计。](images/diag_ans_7_5.png)

**读图结论**：生产晋级复用 staging 验收的同一制品，按提交、Profile 和 SHA-256 校验并保留审计。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

- 本地与 CI 同一入口：都调用 deploy.sh deploy。
- 审计记录：同时记录制品和部署工具的提交；旧 run 若只有尝试记录 deployment-audit.json，须重新执行 staging 验收。
- 保留期：制品及验收记录默认保留 30 天，部署审计保留 90 天。
- 失败处理：停止后续批次，并按部署指南的条件恢复失败主机。
- 生产被拒：按 CI/CD 使用成功 staging run、相同提交和架构；审计存在不等于发布成功。
- 不要绕过：不要关闭生产检查来绕过失败；锁定依赖安装需要精确 APT pins，runner、网络、审批和 secrets 也必须已配置。

### 验证 · 图 7-6 深入：CI/CD 晋级校验与保留期

![生产阶段复用 staging 验收过的同一制品；审计记录存在 ≠ 发布成功](images/diag_ans_7_6.png)

**读图结论**：生产阶段复用 staging 验收过的同一制品；审计记录存在 ≠ 发布成功

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图解读**：生产晋级不是重新构建，而是复用 staging 验收过的同一制品：生产阶段直接下载该制品，核对 staging run 的成功状态，以及 accepted.json 中记录的提交、Profile 与 SHA-256；三要素——提交（完整 40 位小写 SHA）、architecture、cross_profile——必须与 staging 相同且在同一发布分支。旧 run 若只有尝试记录 deployment-audit.json，不能作为验收依据，必须重新执行 staging 验收。部署工具和 inventory 来自当前发布工作流的提交，审计同时记录制品与部署工具的提交；审计记录存在不等于发布成功。保留期默认为制品及验收记录 30 天、部署审计 90 天；deploy_environment=none 只生成制品不算 staging 发布；交叉构建需要标签为 autonomy-cross-<profile> 的受信任 Linux runner。失败时停止后续批次并按部署指南条件恢复失败主机，不要关闭生产检查来绕过失败。

**图中要点**：

| 校验项 | 要求 | 不满足时 |
|---|---|---|
| staging run 状态 | 该 staging run 整个成功，并已完成目标平台功能验收 | 生产被拒；重新执行 staging 验收 |
| 同一制品的三要素 | 相同的提交（完整 40 位小写 SHA）、architecture 与 cross_profile，且在同一发布分支 | 拒绝晋级；重选与 staging 相同的组合 |
| SHA-256 校验 | 制品 SHA-256 与 staging accepted.json 中记录的一致 | 拒绝晋级；不得改用手工拼接的制品 |
| 旧 run 兼容 | 只有尝试记录 deployment-audit.json 的旧 run 不能直接晋级 | 须重新执行 staging 验收 |
| 审计记录内容 | 部署工具与 inventory 来自当前发布工作流提交；审计同时记录制品与部署工具的提交 | 审计链不完整，需重跑发布 |
| 失败与底线 | 失败时停止后续批次，按部署指南条件恢复失败主机 | 不得关闭生产检查来绕过失败 |

### 验证 · 图 7-7 排障速查

![只处理出错的那一步，成功后再继续部署步骤。](images/diag_ans_7_7.png)

**读图结论**：只处理出错的那一步，成功后再继续部署步骤。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

**图中要点**：

| 现象 | 原因 | 处理 |
|---|---|---|
| SSH 或 sudo 失败 | IP、用户、密钥、网络或 sudo 密码 | 先用相同用户普通 SSH 登录，核实 host key；需要 sudo 密码用 -K，CI 配免交互 sudo |
| 系统、架构或依赖不匹配 | 目标与制品 OS/CPU/依赖基线不一致 | 补齐批准的平台依赖，或在匹配基线上重新构建；不要混用其他机器的二进制 |
| 工具或 Collection 找不到 | 缺 .venv 或安装源网络问题 | 检查 Python 3.12、venv 支持；手动 source .venv/bin/activate 并 install_collection.sh |
| checksum 或二进制检查失败 | tarball 与 .sha256 不是同一版本 | 重新打包/传输，不要跳过校验 |
| 服务启动失败 | 配置权限、二进制或动态库 | systemctl status / journalctl / readlink -f /opt/autonomy |
| production 发布被拒绝 | staging run、提交或架构不匹配 | 使用成功 staging run 与相同提交和架构 |

### 验证 · 图 7-8 当前边界

![当前边界决定了文档中哪些结论可以直接引用、哪些需要标注待确认。](images/diag_ans_7_8.png)

**读图结论**：当前边界决定了文档中哪些结论可以直接引用、哪些需要标注待确认。

*自制图：依据 docs/source/02_Installation 与 ansible 源码整理*

> 隔离回归已覆盖模块编译、差分、错误基线拒绝和探针失败恢复；真实 ARM 构建、板端 systemd 和 GitHub Actions 生产发布仍待验收。

涉及这三项的操作按「待确认」处理，不要把隔离环境的结论外推到量产线。

- 已覆盖：模块编译、差分分发、错误基线拒绝、探针失败恢复
- 待验收：真实 ARM 构建、板端 systemd、GitHub Actions 生产发布
- 机器人业务验收仍由具体平台完成

---

### 小结 · 第 7 章复盘：CI/CD 与排障

**约束 → 设计 → 验证**

| 约束 / 问题 | 设计响应 | 验证方式 |
|---|---|---|
| 晋级制品与验收一致 | 复用 staging 制品 + 提交 / Profile / SHA-256 校验 | 图 7-3 / 7-6 核对 |
| 发布过程可审计 | CI 审计与保留 + 健康探针 | 图 7-5 / 7-6 核对 |

**常见误解**

- × 在 production 重新构建制品
- × 跳过 staging 验收直接晋级

**验证判据**

- ✓ 按图 7-3 复述晋级流程
- ✓ 按图 7-6 核对三项校验
- ✓ 按图 7-7 排障速查处理一次失败

**本章总结**

CI/CD 的可信来自复用同一制品与可审计的校验；staging 验收不是形式，而是 production 晋级的前提。

**遗留问题与待确认**

- CI 运行时长、保留期与当前未覆盖项以图 7-6 / 7-8 为准，部分边界待确认

---

## 全册复盘：下一步做什么？

- 一个入口 deploy.sh、十二种模式、五套环境：只读三步 style/check/plan 先跑；省略模式即 full，省略环境时 deploy、release、cross-release 默认 robots，其他 Ansible 模式默认本机
- 目录分工：inventory 本机 + 五套环境共 6 组、vars 三份发布配置 + lock.yml 版本锁定、playbooks 编排、roles 以 openbot.autonomy_ops Collection 复用
- 构建：style 门禁 → build/release/cross-build → 制品含提交与 SHA-256；模块用 -m 自动带依赖，-B 提供基线
- 交叉发布：五个 Profile 覆盖 RK3588/RK3506/Jetson Orin；sysroot 采集与增量缓存，模块增量发布保留现场配置与 systemd 单元
- 滚动发布：逐台激活，.deployment-lock 主机锁、.autonomy-config-* 快照、/opt/autonomy 与 previous 链接；回滚要同时恢复链接与配置
- CI/CD：staging 验收后同一制品晋级 production，按提交、Profile、SHA-256 校验并保留审计；真实 ARM 构建与生产发布仍待验收

学完本册后，按各章末的遗留问题与验证清单回到仓库复跑一遍。

---

## 附录

### A. 参考文档

- `docs/source/02_Installation/10_ansible_ops.md`
- `ansible/README.md`、`ansible/DESIGN.md`
- `ansible/docs/cli.md`、`deployment.md`、`cross-release.md`、`getting-started.md`、`ci-cd.md`、`troubleshooting.md`
- `ansible/vars/release.yml`、`release-cross.yml`、`release-demo.yml`、`lock.yml`、`ansible/deploy.sh`

### B. 命令速查

~~~bash
cd ansible

# 只读：确认范围与预检
./deploy.sh --list-hosts robots
./deploy.sh check robots -l robot01
./deploy.sh plan robots -l robot01 --release-config vars/release.yml
./deploy.sh plan robots -l robot01 --release-config vars/release-cross.yml
./deploy.sh style

# 构建：本机 / 远程 / 交叉
./deploy.sh build -K --test -e autonomy_cmake_jobs=4
./deploy.sh build --module autodriver --module autonomy/transform
./deploy.sh release robots -l robot01 -K
./deploy.sh cross-build --incremental

# 发布与分发
./deploy.sh cross-release robots -l robot01 -K --incremental
./deploy.sh deploy robots -l robot01 -K \
  -e autonomy_artifact_path=/abs/autonomy.tar.gz \
  -e autonomy_artifact_sha256=<sha>

# 运维：配置、重启、核对
./deploy.sh push robots -l robot01 -K --check --diff
./deploy.sh restart robots -l robot01 -K
./deploy.sh verify robots -l robot01
~~~

---

*本教材由 Autonomy 文档与源码整理生成，配套 PPT 见同目录文件；设计系统见 tokens.py（v3.0-textbook）。*

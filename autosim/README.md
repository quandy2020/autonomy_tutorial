# Autosim 仿真教程媒体包

主教程是 `Autosim_教程.md`，讲解版是 `Autosim_教程.pptx`。图片在 `images/`，视频在 `videos/`。Markdown 直接引用相对路径，整个目录一起复制即可。

## 媒体规格

| 类型 | 规格 | 数量 |
|---|---|---|
| 机制图 | PNG，2480×1134 | 44 |
| 视频播放封面 | PNG，2480×1134 | 5 |
| 4K 视频封面 | PNG，3840×1756 | 5 |
| 视频 | H.264，2480×1134，30 fps，无音轨 | 5 |
| GIF 兼容版 | GIF，1240×567，128 色 | 5 |

## 视频清单

| 文件 | 内容 | 时长 | 对应 PPT 页 |
|---|---|---:|---:|
| `videos/fig_as_habitat.mp4` | Habitat-Sim 场景演示 | 26.2 s | 19 |
| `videos/fig_as_isaac.mp4` | Isaac Sim 本仓库实截 | 19.2 s | 21 |
| `videos/fig_as_mujoco.mp4` | MuJoCo humanoid 演示 | 5.6 s | 22 |
| `videos/gif_as_loop.mp4` | 主循环五步 | 6.8 s | 38 |
| `videos/gif_as_time.mp4` | dt_eff 时间账 | 10.2 s | 41 |

Markdown 用 HTML5 `<video>` 播放器，默认显示 2480×1134 卡片封面，并提供 2K 视频、4K 封面和 GIF 兼容版三个链接。PPT 内嵌同内容的 2480×1134 卡片版，进入页面后自动静音循环。

## 来源

- Habitat-Sim 演示来自官方文档 `docs/images/habitat_compressed.gif`，MIT；原 GIF 已逐帧重制为 H.264。
- Isaac Sim 画面是本仓库实截，取自 `autosim/images/isaac.gif`。
- MuJoCo 演示来自 `google-deepmind/mujoco` 的 `doc/images/models/humanoid.gif`，Apache-2.0。
- 主循环与 `dt_eff` 两段动画为自制，依据 `autosim/runtime/runner.py` 和 `autosim/docs` 整理。
- 机制图均为自制；Gazebo Sim 静态缩略图来自 gz-sim 官方示例，Apache-2.0。

## 自检

在本目录执行：

```bash
python3 scripts/check_media.py
```

脚本会检查 Markdown 引用、图片尺寸、视频编码、PPT 页数和内嵌视频数。全部通过时退出码为 0。


# Ansible 运维发布教程媒体包

主教程是 `Ansible_教程.md`，讲解版是 `Ansible_教程.pptx`。图片在 `images/`，视频在 `videos/`。Markdown 直接引用相对路径，整个目录一起复制即可。

## 媒体规格

| 类型 | 规格 | 数量 |
|---|---|---|
| 机制图 | PNG，2480×1134 | 46 |
| 视频播放封面 | PNG，2480×1134 | 2 |
| 4K 视频封面 | PNG，3840×1756 | 2 |
| 视频 | H.264，2480×1134，30 fps，无音轨 | 2 |
| GIF 兼容版 | GIF，1240×567，128 色，10 fps 抽帧 | 2 |

## 视频清单

| 文件 | 内容 | 时长 | 对应 PPT 页 |
|---|---|---:|---:|
| `videos/gif_an_ten.mp4` | 一次发布经过的十道关口 | 9.6 s | 19 |
| `videos/gif_an_rollback.mp4` | verify 失败之后，回滚怎么走 | 5.0 s | 61 |

Markdown 用 HTML5 `<video>` 播放器，默认显示 2480×1134 卡片封面，并提供 2K 视频、4K 封面和 GIF 兼容版三个链接。PPT 内嵌同内容的 2480×1134 卡片视频，进入页面后自动静音循环。

## 来源

- 十道关口与回滚两段动画为自制，依据 `ansible/docs/deployment.md`、`ansible/README.md` 与 `docs/source/02_Installation`、ansible 源码整理；旧版 1240×567 GIF 已按同一设计语言重绘，文案与正文口径一致。
- 46 张机制图沿用 2026-12-22 统一规范（2480×1134 RGB PNG，白底卡片底板）；图源见 Markdown 各图注。

## 自检

在本目录执行：

```bash
python3 scripts/check_media.py
```

脚本会检查 Markdown 引用、图片尺寸、视频编码、PPT 页数和内嵌视频数。全部通过时退出码为 0。

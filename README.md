# 第四声 · The Fourth Note

[![第四声，一艘橙色飞船正靠近一颗有星环的冰星](Fourth-Note/cover.jpg)](Fourth-Note/media/Fourth-Note.mp4)

每次，深空拾音器里都只响三声。飞行七年后，宇航员终于追到了信号的源头。

[下载 1080p 成片](Fourth-Note/media/Fourth-Note.mp4) · [无损原声](Fourth-Note/media/Fourth-Note.wav) · [源码与渲染说明](Fourth-Note/README.md) · [中文字幕](Fourth-Note/zh.srt)

这部三分钟科幻短片以 24 帧每秒渲染，共 4320 帧。音乐与音效由 NumPy 和 SciPy 从波形合成。天体、飞行器、冰下遗迹与人物动作都由程序生成。地球海陆轮廓来自 Natural Earth，字幕使用系统字体。

## 获取短片

在 GitHub 上可打开成片或原声的文件页，点击下载按钮。用 Git 克隆时，请先安装 [Git LFS](https://git-lfs.com/) 来获取原始媒体文件。

```sh
git lfs install
git clone --branch dev_2 --single-branch https://github.com/Yortifanier/Code_Generate_Video.git
cd Code_Generate_Video/Fourth-Note
```

只想从源码渲染时，可在克隆命令前加上 `GIT_LFS_SKIP_SMUDGE=1`，跳过约 328 MB 的媒体下载。渲染程序不依赖这些成品文件。

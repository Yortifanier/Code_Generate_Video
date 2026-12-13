# 萨特罗浴场的建模与渲染

[三分钟成片](media/Sutro-Baths.mp4) · [Blender 场景](Sutro-Baths.blend) · [原声 WAV](media/Sutro-Baths.wav) · [史料与取舍](SOURCES.md) · [建筑图解](plate.png)

项目有三个入口。可以直接看成片、在 Blender 里研究模型与分镜，或通过 OpenGL 在场景中自由移动。下面的命令从当前目录执行。媒体与 Blender 文件由 Git LFS 存储。

## 在 Blender 中打开

用 Blender 4.3.2 打开 `Sutro-Baths.blend`。工程包含米制模型、日光、20 个时间轴标记、4320 帧摄影机关键帧，以及打包进工程的立体声原声。初始画面位于大厅镜头。按 Shift 加左箭头回到第一帧，空格播放。文件里的六组建筑与地形网格可在大纲视图选择。第 3745 帧切到遗址示意。

Blender 场景提供基础材质和静水面。影片中的动态水面、间接光、玻璃明暗、调色、景深、运动模糊和字幕在外部 OpenGL 管线中完成。直接在 Blender 按 F12 会得到不同的光照效果。

## 运行 OpenGL 漫游

已测试 Linux、Python 3.12、ModernGL 5.13 和 Mesa EGL。窗口需要 OpenGL 3.3 Core 与 GLFW。仓库自带从 Blender 导出的 `baths.npz`，无需先启动 Blender。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python live.py --test
python live.py --width 1280 --start 58 --paused --fly
```

第一条 Python 脚本命令通过 EGL 运行三帧无窗口测试，第二条从长池上方进入自由视角。窗口实时绘制三维场景，使用独立的无声播放器。实际帧率取决于硬件。发行视频在软件光栅器上逐帧生成。

| 操作 | 按键 |
| --- | --- |
| 播放、暂停 | 空格 |
| 切镜头 | 左、右箭头 |
| 返回开头 | Home |
| 在自由视角和原片机位间切换 | F 或 Tab |
| 环视、调整视角 | 鼠标、滚轮 |
| 前后左右、下降与上升 | WASD、Q 和 E |
| 慢行、加速 | 左 Ctrl、左 Shift |
| 退回镜头、关闭窗口 | Esc |

## 重新制作

系统需安装 FFmpeg，启用 libx264 与 AAC。字幕和图解使用 Noto Serif CJK、Noto Sans CJK 和 DejaVu。Linux 可安装 `fonts-noto-cjk`、`fonts-dejavu-core`。可将 `--clean` 传给渲染器省略字幕。

```sh
python score.py
blender -b --factory-startup --python-exit-code 1 -P build.py
python plate.py
python render.py --width 768 --start 52 --end 56 --output test.mp4
python render.py --output film.mp4
```

这组命令会重建同名的 Blender 文件和网格缓存，手工修改过的工程请先另存。只改机位或着色器，可直接使用 `python render.py --audio media/Sutro-Baths.wav` 生成新片。需要将新机位写回 Blender 时再执行建模命令。音轨合成和几何建模都使用固定随机种子。

1. [build.py](build.py) 在 Blender 中生成网格、材质与摄影机。它优先打包新合成的 `score.wav`，也能读取发行版 WAV。网格缓存取自 Blender 定稿后的三角形、顶点法线、材质槽和米制 UV 数据。Python 建模脚本是生成源。手动改动 .blend 后，已有缓存不会自动更新。
2. [vaults.py](vaults.py)、[gallery.py](gallery.py)、[plunge.py](plunge.py) 和 [envelope.py](envelope.py) 分别建造屋架、阶梯与看台、泳池设施和外围建筑。[coast.py](coast.py) 生成岬角与克利夫屋，[ruins.py](ruins.py) 以池壁和残墙替换完整建筑。
3. [world.py](world.py) 决定机位、垂直视角、焦点、切点与淡入淡出。第 156 秒的前后两镜在切点共享相同的机位、朝向与视角。
4. [engine.py](engine.py) 把三角面按空间分区，保留视锥内的区域，分别绘制主视角和水面反射。两个年代分别预计算深度阴影和近似一次反弹的漫射光。[surface.frag](surface.frag) 处理窗格、木纹、砖缝、釉面与水面反光。[liquid.frag](liquid.frag) 叠加镜像、波纹和水底光斑。[grade.frag](grade.frag) 根据焦距和相机速度模糊，再做边缘平滑和色调映射。
5. [score.py](score.py) 用 NumPy 和 SciPy 合成钢琴、拨弦与弓弦、单簧管音色、海鸥、潮声、脚步和水花。干声经两个卷积混响通道混合、限幅、重采样，得到 48 kHz 立体声 WAV。音轨没有使用录音或采样音色库。

## 检查文件

```sh
blender -b Sutro-Baths.blend --python-exit-code 1 -P check_scene.py
python verify.py
```

前者检查已保存的摄影机、可见几何与声音片段。后者检查发行版媒体规格并从每个镜头重新渲染一帧。

[返回片目与时间表](../README.md)

# 来信 · Return Signal

[![舰队映在水滴上](cover.jpg)](film.mp4)

**[观看成片](film.mp4)**　·　[舰阵预演](ship/formation.blend)　·　[远航舰模型](ship/ship.blend)　·　[中文字幕](sound/zh.srt)　·　[独立音轨](sound/mix.m4a)

布宜诺斯艾利斯的一位父亲把三个音发往深空。那是他喊女儿回家吃饭的信号。十二座城市接力广播，等一封回信。

5 分 12 秒 · 1280 × 720 · 24 fps · 立体声 · 七种语言的合成通信，原文与中文字幕已嵌入画面。以《三体》的水滴设定为灵感，采用原创舰船、无线电故事与镜头设计。

| 时间 | 画面 |
| --- | --- |
| 00:00–01:00 | 跟着一粒浮尘，越过金属车纹和六角螺钉。 |
| 01:00–02:30 | 从 72 号舱盖退出，远航舰的全貌出现。 |
| 02:30–04:00 | 曲面压弯天际线。水滴的轮廓逐渐收拢，真舰队从左侧驶入。 |
| 04:00–04:13 | 八排舰船亮灯致意。 |
| 04:13–04:56 | 一道光折返七次。八十次撞击与声轨同步。 |
| 04:56–05:12 | 问候信号又一次响起。 |

![画面选帧](frames.jpg)

## 重建

使用 Blender 4.3、Python 3.12、NumPy、Pillow、SciPy、支持 C++17 的 GCC 和带 libass、libx264 的 FFmpeg。字幕使用 Noto Sans CJK SC 和 DejaVu Sans 字体。在本目录运行以下命令。脚本会重写同名输出，编辑后请先备份。

```sh
bash produce.sh
python3 verify.py
```

- 已附 Cycles 舰体透明渲染与混音。需要修改船型时，运行 `blender -b -t 2 --python-exit-code 1 -P ship/ship.py -- full`，随后运行 `blender -b --python-exit-code 1 -P ship/formation.py`。修改纹理或船体后加上 `REFRESH=1 bash produce.sh` 重烘焙缓存。
- [声音制作说明](sound/README.md) 包含电台、配乐与字幕的重建步骤。片中通信和物理读数均为虚构。
- Blender 工程可编辑舰船、舰阵、镜面和机位预演。成片采用混合流程。前段用分层材质、高度场和 Cycles 舰体图衔接连续拉远，镜面由旋转曲面的法线计算反射方向。舰阵复用同一舰体的渲染图。爆闪、碎片、星空和摄影机运动由 `lens.cpp` 合成。直接按 Blender 的渲染键会看到预演效果。
- `python3 check.py 18 151 188 264` 可抽查合成器的无字幕帧，输出到 `cache/sheet.jpg`。发布版压缩至单个常规 Git 文件，重新生成后的较高码率版本保留在 `cache/master.mp4`。

# 第四声  ·  The Fourth Note

一部原创的 180 秒科幻动画。成片的画幅是 1920 × 1080，24 帧每秒，共 4320 帧。中文字幕直接绘制在画面上。声音是 48 kHz 双声道。

## 从源码生成短片

制作环境为 Linux x86-64、Python 3.12 和 Mesa EGL。使用带有 libx264 编码器的 FFmpeg 和支持 C++17 的 g++。支持软件 OpenGL 渲染，无需独立显卡。请先进入仓库的 `Fourth-Note/` 目录，再运行下方命令。

在 Debian 或 Ubuntu 上可先安装系统依赖。

```sh
sudo apt-get update
sudo apt-get install -y python3-venv g++ ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri libfontconfig1 fonts-noto-cjk fonts-dejavu-core
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
```

生成完整动画和原声。

```sh
python3 film.py
```

完成后即可播放 `The_Fourth_Note.mp4`。第一次运行会用本机编译器构建两段 C++ 计算代码，并将程序生成的星云缓存到 `cache/`。各段视频文件留在 `reels_1920_24/`，可以按镜头重算。请预留至少 2 GB 磁盘空间。渲染过程不读取封面、成片或录音样本。安装好依赖后可离线生成。

## 选取镜头和修改节奏

```sh
# 先出几张 960 × 540 静帧，数字是秒数
python3 film.py --width 960 --stills 11.5 19 40.25 47.5 87.6 109.2 159 171.6

# 单独重建配乐与音效，输出 score.wav
python3 score.py

# 只重算三段，片段编号从 0 开始
python3 film.py --parts 3 5 11

# 已经具备全部 24 段时可单独合并
python3 film.py --join
```

`film.py` 中的 `SHOTS` 定义 24 个渲染分段，并非每个分段只有一次剪辑。各镜头的运动、变焦和转场直接由时间函数驱动。调整 `DIARY` 可以更改硬字幕。另附 `zh.srt` 方便查阅，不需要重复加载到成片中。若修改过配乐程序，请先独立运行它，合片时会复用现有的 `score.wav`。

默认字体使用系统安装的 Noto Sans CJK SC、Noto Serif CJK SC 和 DejaVu Sans Mono。其他 Linux 发行版可在 `ink.py` 的 `font` 函数中修改字体文件路径。不同渲染器、字体和编译器可能带来轻微差异。

## 画面与声音

| 模块 | 做法 |
| --- | --- |
| `orbs.py`、`cosmos.py`、`context.py` | 用 EGL 运行 GLSL 着色器，计算球面法线、分形噪声、冰壳裂纹、昼夜交界与大气边缘。烘焙出的天体表面随摄影机运动合成。星云和星空也由程序生成。 |
| `blast.py`、`blast.cpp` | 每帧求出 150 万个三维粒子的独立轨迹和透视投影。六组粒子形成不同速度的壳层、喷流与碎屑，多尺度滤波叠出辉光。 |
| `blackhole.py`、`geodesic.cpp` | 在史瓦西时空中用四阶龙格–库塔法积分光线轨迹，按冲量参数建立查找表。利用球对称性复用轨迹，采样弯折的星空和吸积盘。吸积盘发光、爆炸色彩及故事中的时间回卷采用艺术化处理。 |
| `model.py`、`station.py`、`probe.py` | 在 Python 中构造飞船、环形空间站和接收探测器的三维几何，包括螺钉、天线、太阳能板和旋转部件。飞船近景使用三维模型，部分侧视及远景使用 `craft.py` 中的同款矢量造型。 |
| `radio.py`、`ice.py`、`city.py`、`vault.py`、`diver.py`、`memory.py`、`ink.py` | 矢量线稿、冰川的递归细分、多层景深、关节动作和三段夏天的记忆。 |
| `score.py` | NumPy 与 SciPy 从振荡波形和噪声合成立体声。含拨弦、钢琴、弓弦、玻璃铃、空间混响、引擎、冰裂、雨、海浪、飞行生物的叫声和脚步。 |

前三个音为 D5、A5、E5。开场在第 1、2、3.5 秒出现。第 137 至 140 秒收掉主奏，保留呼吸声。第 140 秒，第四个音回到 D5。终场在第 166、167、168.5、171 秒完整重奏。

## 数据

地球海陆轮廓来自 Natural Earth 的公共领域数据 [1:110m Land](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/)。随包附上 [GeoJSON 原数据](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson) 并命名为 `land.geojson`。地表颜色、云和夜间灯光为艺术化模拟。片中的字形由系统字体提供。

# 潮汐之城的制作与运行

这座虚构城市围绕一条南北海峡建造。海面为零标高，两个城区隔水相望。高架环线把沿岸建筑围在弧线内，双体渡轮在桥下转向。海峡尽端的灯塔为四种高度的镜头提供共同的方位参照。

城市、车辆、材质、镜头、音乐和环境音全部来自代码。无参考图、外部模型、纹理或采样，也没有使用 Blender、Three.js 或游戏引擎。片名与章节使用系统字体。视频由 FFmpeg 编码。

## 重建影片

在当前目录操作。已测试 Linux、Python 3.12、OpenGL 3.3 Core、EGL、FFmpeg 的 libx264 和 AAC 编码器。Linux 字体为 `fonts-noto-cjk` 与 `fonts-dejavu-core`。其他平台可在 [render.py](render.py) 修改字体路径，或加 `--clean` 跳过字幕。

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python score.py
python render.py --start 21 --end 26 --width 768 --output test.mp4
python render.py --output film.mp4
```

音频脚本生成 `score.wav`。可用 `python render.py --audio media/Tidal-City.wav` 直接复用随片提供的混音。默认输出 4320 帧，采用 24 fps、H.264、48 kHz AAC 立体声。重建时可传入 `--width 1920`。位深、抗锯齿与浮点精度可能随驱动而变化。

## 自由漫游

```sh
python live.py --test
python live.py --width 1280 --start 76 --fly
python verify.py
```

第一条命令在 EGL 上测试三帧。第二条使用 GLFW 打开实时窗口，需要桌面和 OpenGL 支持。第三条检查随片发布的 MP4 和 WAV，并逐镜头重新渲染中间帧。窗口版只绘制三维场景，不播放音轨和片名。软件光栅化可离线出片，实时帧率取决于硬件。

| 操作 | 按键 |
| --- | --- |
| 播放、暂停 | 空格 |
| 上一镜、下一镜、回片头 | 左右箭头、Home |
| 进入或退出自由视角 | F 或 Tab |
| 移动与升降 | WASD、Q / E |
| 环视、调节视角 | 鼠标、滚轮 |
| 加速、慢行 | 左 Shift、左 Ctrl |

## 实现

- [geometry.py](geometry.py) 用面片、放样截面、杆件和旋转体生成顶点、法线与米制纹理坐标。[districts.py](districts.py) 负责街区、堤岸、风场和塔楼。[landmarks.py](landmarks.py) 搭建螺旋灯塔与带支撑框架的集光花盘。
- [transit.py](transit.py) 为两条偏移椭圆轨道各建立弧长表。两列四节车厢沿轨道按行程定位，四艘渡轮和四架飞行器分别沿带切向转弯的闭合路线运动。
- [engine.py](engine.py) 通过 ModernGL 驱动自编 GLSL。静态物体投射 3072 方形深度贴图阴影。[light.py](light.py) 在体素网格中汇集三角面面积与入射光，模糊后沿法线回采，近似一次漫反射与环境遮蔽。转子与交通工具使用预设补光，未计入静态投影。
- [surface.frag](surface.frag) 分别计算金属、涂装、窗格和自发光，并用天空近似环境反射。[liquid.frag](liquid.frag) 采样镜像摄影机以半分辨率绘制的场景，叠加波纹、菲涅耳权重和船尾浪。
- [world.py](world.py) 控制 23 段机位、焦距、暮色与渐隐。[grade.frag](grade.frag) 从前后两帧的物体与相机矩阵得到屏幕速度，用距离与焦点差近似景深，并在 HDR 色调映射前加入辉光。切镜时清空前帧变换。
- [score.py](score.py) 由 NumPy 和 SciPy 合成钢琴、玻璃敲击、低音、鼓、风、船浪和列车经过的声音。32 kHz 内部合成经过声像、卷积混响与限幅，输出 48 kHz 立体声 WAV。

[返回影片与时间表](../README.md)

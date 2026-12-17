# 子午线 03 · Day Arc

[![轿厢离开发射场](cover.jpg)](film.mp4)

**[播放或下载](film.mp4)**　·　[Blender 工程](Meridian.blend)　·　[八张剧照](frames.jpg)

30 秒 · 1280 × 720 · 24 fps · 48 kHz 立体声

从地勤人员身后仰望，轿厢两端的喷口同时亮起。塔架从舷窗外落下，云海中只剩下缆绳。镜头抵达轨道站时，地球正跨过晨昏线。

| 时间 | 镜头 |
| --- | --- |
| 0–4.5 秒 | 低机位横移，经过牵引车和地勤人员。 |
| 4.5–10 秒 | 轿厢点火，穿过发射台横梁。 |
| 10–15 秒 | 镜头在云层中追上轿厢。 |
| 15–21 秒 | 跟随舱体转向端部，露出弧形地平线。 |
| 21–30 秒 | 镜头绕过轨道站的环形舱，拉开至地球全景。 |

![子午线 03 剧照](frames.jpg)

## 从代码重建

依据提供的四张参考图，用代码创建几何体、轨道、灯光、天气和声音。成片使用 Blender 4.3.2 导出的三维场景、逐帧摄影机与运动数据。着色器在离屏 OpenGL 环境中绘制地球、云、阴影、喷焰及镜头光效。时间与距离按叙事压缩。近地轨道云层为独立程序化地平线，远景地球的海岸线取自 [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) 公有领域数据。陆地材质与城市夜灯为模拟。

在 Linux 上准备 Blender、FFmpeg、ffprobe、Python 3.12 和支持 EGL 的 OpenGL 3.3 环境。已验证 Mesa llvmpipe 软件渲染。以下步骤在本目录运行，会覆盖同名工程和成片。请先另存手动修改。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
bash render.sh
python3 verify.py
```

- `meridian.py` 将 `cabin.py` 和 `platform_models.py` 的模块组合为场景，建立缆索，烘焙 720 帧相机、灯光和轿厢运动。Blender 文件可以直接查看模型并编辑，成片的环境和后期着色单独执行。
- `atmosphere.py` 根据 `continents.png` 生成 4096 × 2048 地表与城市灯光图、可平铺的天气纹理。`score.py` 合成机械声、配乐、气流和混响。
- `view.py` 读取二进制网格与轨迹。几何通道以 2560 × 1440 绘制，`steel.frag` 处理表面，`light.frag` 计算大气、地球与喷焰并输出 720p。缓存齐全后可用 `bash sample.sh` 生成十二帧预览，再用 `bash render.sh --reuse` 编码。

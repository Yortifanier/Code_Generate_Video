# 萨特罗浴场 · Sutro Baths

[![玻璃拱顶和临海长池](Sutro-Baths/cover.jpg)](Sutro-Baths/media/Sutro-Baths.mp4)

**旧金山，1896 年春。** 镜头越过太平洋的浪，沿大楼梯进入玻璃大厅。七座池子并不都盛着海水。楼梯下那座小小的淡水池，恰好是走进浴场时最先看到的水面。

**3 分钟 · 20 个镜头 · 1280 × 720 · 24 fps · 立体声**

[下载成片](https://media.githubusercontent.com/media/Yortifanier/Code_Generate_Video/dev_3/Sutro-Baths/media/Sutro-Baths.mp4)　·　[Blender 场景](Sutro-Baths/Sutro-Baths.blend)　·　[无损原声](Sutro-Baths/media/Sutro-Baths.wav)　·　[源码与漫游](Sutro-Baths/README.md)　·　[史料与推测](Sutro-Baths/SOURCES.md)

## 走进大厅

| 时间 | 画面与声音 |
| --- | --- |
| 00:00–00:24 | 海风中传来第一段钢琴，远处是崖上的克利夫屋，近处是锅炉房的砖烟囱。 |
| 00:24–00:40 | 木质扶手与棕榈从两旁掠过，脚步声由近及远。 |
| 00:40–01:12 | 圆舞曲展开。贴近长池水面，回看临海一整排玻璃窗。 |
| 01:12–01:44 | 吊环、滑道和空看台交替出现。音乐暂歇，镜头移向北侧的钟。 |
| 01:44–02:24 | 弦乐逐渐铺开，摄影机抬头看三跨屋架，最后回到楼梯前。 |
| 02:24–03:00 | 潮声回来。保持海岸机位，让大厅消失，留下旧池位的轮廓。 |

![从海岸到大厅再到遗址的六张画面](Sutro-Baths/frames.jpg)

## 复原范围

本片以历史建筑为主角，选择了空场的视角。模型参考旧金山公共图书馆藏图纸的公开翻拍、19 世纪末照片和文字资料。影片集中呈现泳池大厅。立面、颜色、附楼与周边地形含艺术推测，片尾是根据旧池位制作的遗址示意。图中标注的是模型尺寸。

![七座泳池与三跨屋顶的模型图解](Sutro-Baths/plate.png)

## 获取工程

```sh
git lfs install
git clone --single-branch --branch dev_3 https://github.com/Yortifanier/Code_Generate_Video.git
cd Code_Generate_Video/Sutro-Baths
```

在 GitHub 上也可打开 [成片文件页](Sutro-Baths/media/Sutro-Baths.mp4) 下载视频。若只需代码和 OpenGL 漫游，可在克隆命令前加 `GIT_LFS_SKIP_SMUDGE=1`。三维网格缓存随源码提供。根目录原有的网页项目独立保留。

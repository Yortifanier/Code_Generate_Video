# 《来信》声音设计

布宜诺斯艾利斯的父亲，用三个叫女儿回家吃饭的音符向深空问候。它们在不同音区反复出现。最后一次，第三个音没有响起。

`mix.m4a` 是 312 秒的双声道 AAC 混音。15 次虚构的民用通信来自 12 座城市，使用西班牙语、德语、英语、法语、意大利语、俄语与葡萄牙语。声音由本地 eSpeak NG 合成，经过无线电滤波、压缩与回声处理。背景音乐、噪声和撞击音均由脚本合成。

`captions.ass` 含中文字幕与发言原文，适配 1280×720。建议安装 Noto Sans CJK SC 和 DejaVu Sans，使用 FFmpeg 的 libass 渲染。另附纯中文软字幕 `zh.srt`。

## 重新生成

需要 Python 3.12 和 FFmpeg。在本目录执行以下命令会重新写入音轨和两份字幕。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy scipy espeakng-loader==0.2.4
.venv/bin/python score.py
```

`signals.py` 定义每次通信的起点、语种、原文和译文。调整台词后，字幕跟随合成语音长度自动重排。进入第 253 秒后，每排十次冲击间隔 0.5 秒，每 5.5 秒换向一次。第 296 秒是最后一次撞击。影片和音轨的时间零点应一致。

# 扒谱大神-小花朵朵

给刚开始练吉他的人做一份能看懂、能跟上的谱。输入一段录屏、音频或可访问的网页，在 Codex 里分析选段、校对节拍和指法，再从同一份小节数据制作三种材料。

| 成品 | 怎么用 |
| --- | --- |
| 原声跟弹 MP4 | 先听「五、四、三、二、一」，第 5 秒随音乐起弹。上方看左手按弦，下方看右手拨弦和六线谱。 |
| 分节跟练 MP4 | 找出不同弹法，先听一小节合成示范，再跟节拍弹一遍。保留有变化的指法和衔接。 |
| A4 曲谱 PDF | 看歌词上方的和弦图，按六线谱练器乐段，末页查各小节的弹法。两条视频片尾也会逐页展示曲谱。 |

## 下载与安装

[下载 Skill ZIP](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/latest/download/guitar-tab-teaching.zip) · [查看使用说明](guitar-tab-teaching/SKILL.md) · [查看两小节练习数据](guitar-tab-teaching/references/example.json)

1. 解压 ZIP，把整个 `guitar-tab-teaching` 文件夹放入 `~/.codex/skills/`。已有同名版本时先备份自己的改动。
2. 重新启动 Codex，新建对话。显示名是「扒谱大神-小花朵朵」，调用名是 `$guitar-tab-teaching`。
3. 附上自己的录屏，可以这样说。

> 请用 $guitar-tab-teaching 帮我做初学者跟弹版。去掉末尾下一首歌的前奏，先给我核对副歌两小节，再做原声完整版、去重跟练版和完整 PDF。开头要有中文语音倒计时。

只想打印曲谱时，可以说「只生成 PDF」。有参考谱时附上公开下载页，并说明调弦和夹品。若链接只能试听，请提供可以使用的完整录音。

## 本地环境与试跑

当前模板面向 **macOS**。需要 Python 3.10 或以上、FFmpeg（含 libx264 和 AAC）、系统普通话声音 Tingting，以及苹方或华文黑体、Avenir Next、Georgia 和 Arial Unicode 等字体。其他系统需要先适配字体和报数音源。

在解压出的 `guitar-tab-teaching` 目录中运行以下命令。示例是两小节开放和弦练习，无需歌曲录音。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/score.py references/example.json practice.pdf
python scripts/render.py drill references/example.json practice
```

打开 `practice.pdf` 和 `practice/drill.mp4` 即可检查。默认使用 Mac 本地语音。若无法使用语音，可设置 `COUNTDOWN_WAV` 指向自己的五秒录音，或设为 `off` 只看倒计时。更多参数见[数据格式与渲染命令](guitar-tab-teaching/references/format.md)。

## 使用范围

- 这是 Codex 的工作流程和本地渲染脚本。每首歌需要听辨、建立小节数据并校对。仅凭录音无法唯一确定演奏手位，教学简编会有取舍。
- 当前模板支持标准调弦、4/4 拍、低把位和常见八分音符分解。复杂指弹、特殊调弦、其他拍号需要调整脚本。
- 右手默认用拇指拨 6、5、4 弦，食指拨 3 弦，中指拨 2 弦，无名指拨 1 弦。左手图与六线谱的第 1 弦在上方，右手正视图的第 6 弦在上方。
- 下载包只包含 Skill、文档、源码和练习数据。请自备可使用的歌曲、歌词和参考谱。脚本本地渲染，不自动发布作品。

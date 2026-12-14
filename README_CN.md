# 扒谱大神-小花朵朵

**Guitar Tab Master · 小花朵朵的吉他教学 Codex Skill**

[English](README.md) · 简体中文 · [下载 Mac 安装包](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/latest/download/guitar-tab-teaching.zip) · [版本记录](CHANGELOG.md)

先看一小节六线谱，再跟着音乐看双手怎么配合。上方看左手按哪里，下方看右手拨哪根弦。听完慢速示范，再跟节拍自己弹一遍。

**v1.2.0 新版右手**　面对琴身，琴颈朝画面右边。看彩圈找到正在拨弦的手指，再看同色亮线确认弦号。手型为动画示意。升级请完整保留安装包中的 WebP 手型素材。

[![双手跟弹、单小节慢练与 PDF 曲谱示例画面](preview/zh.png)](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/download/v1.2.0/demo-zh.mp4)

[18 秒中文演示 · 整页六线谱开场](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/download/v1.2.0/demo-zh.mp4) · [两小节练习谱 · PDF](preview/study-zh.pdf)

试试示例里的 G 转 D。第 3 拍，拇指从 6 弦换到 4 弦，其余三根手指继续弹 3、2、1 弦。短片使用合成吉他音，省略了正式教学的五秒准备时间。

## 在 Mac 上安装

**请 Codex 帮忙安装**　把下面这句话复制到 Codex 新对话里。

> 请从 https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/tree/main/guitar-tab-teaching 安装「扒谱大神-小花朵朵」，检查本机运行环境，用自带的中文两小节练习试跑。请保留我对旧版本的本地修改。

**手动安装**　[下载安装包](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/latest/download/guitar-tab-teaching.zip)，完整解压后双击 `Install.command`。它只复制 Skill 文件，不下载依赖，也不会覆盖同名版本。如果 macOS 阻止打开，可以把解压出的 `guitar-tab-teaching` 文件夹手动放到 `~/.codex/skills/`。升级前请先备份旧版并移出 skills 目录。

重启 Codex，附上录屏、音频或可以播放的网页链接，然后试着这样说。

> 请用 $guitar-tab-teaching 给我做一套中文初学者吉他课。剪掉下一首歌的前奏，先核对副歌两小节，再输出原声跟弹、分节跟练和完整 PDF。

只需要曲谱时直接说「只做 PDF」。想练英文版时可以指定英文提示和英文报数。链接只有试听片段时，请提供要学习的完整录音。

## 能做出什么

| 成品 | 练习方法 |
| --- | --- |
| 原声跟弹 MP4 | 跟着语音和画面倒数「五、四、三、二、一」。第 5 秒进入录音，指板、右手和六线谱同步高亮。 |
| 分节跟练 MP4 | 按首次出现的顺序练不同弹法。先听一小节 60 BPM 合成示范，再跟着节拍弹一遍。 |
| A4 曲谱 PDF | 歌词上方看换和弦的位置，器乐段看六线谱，末页查各小节的弹法。两条视频片尾均按章节轮播全谱。 |

**看懂两只手**　左手图和六线谱最上方是 1 弦。右手从正面看，最粗的 6 弦在上方。P 是拇指，拨 6、5、4 弦。I 是食指，拨 3 弦。M 是中指，拨 2 弦。A 是无名指，拨 1 弦。

## 试跑示例

需要 Python 3.10 或更高版本、支持 H.264 和 AAC 的 FFmpeg，以及下列 Python 依赖。当前模板依赖 macOS 的苹方或华文黑体、Avenir Next、Georgia 和 Arial Unicode 等字体。普通话使用 Tingting，英语使用 Samantha。设置 `COUNTDOWN_WAV=off` 可以只显示数字。其他操作系统需要适配字体与语音。

确保终端可以调用 FFmpeg，进入解压后的 `guitar-tab-teaching` 目录运行以下命令。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/score.py references/example.json study.pdf
python scripts/render.py drill references/example.json practice
```

打开 `study.pdf` 和 `practice/drill.mp4` 检查结果。更多选项见[中文数据格式与渲染命令](guitar-tab-teaching/references/format_CN.md)。

## 适用范围

Codex 协助分析歌曲并建立带时间的小节数据，脚本负责渲染。仅凭录音无法唯一确定手位，分享前请核对换和弦的位置和实际拍点。自带模板适合标准调弦、低把位、4/4 拍的八分音符分解练习，复杂指弹需要调整编配与脚本。请自备可使用的素材。脚本在本地渲染，不会自动公开你的课程。

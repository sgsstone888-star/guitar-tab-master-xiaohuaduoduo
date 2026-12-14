# 教学简编数据与脚本

[English](format.md) · [中文示例](example.json) · [英文示例](example.en.json)

在 JSON 顶层填写 language，中文用 zh，英文用 en。旧版数据默认中文。设置 TAB_LANG 会覆盖内置界面和语音语言。歌名、提示、歌词和段落标题由编配者填写，脚本不会翻译。

脚本路径相对本 Skill，工作数据另存于本次工作区。默认使用 macOS 字体、Python 3.10+、numpy、Pillow、reportlab、pypdfium2 和 FFmpeg。优先用已装的依赖或 Codex Python 运行时。FFmpeg 可由环境变量 FFMPEG 或 PATH 指定；片尾脚本可传 --ffmpeg。只在工作副本调整字体或编排，不覆盖安装目录。

## 输入 JSON

- 顶层 title、artist、credit（印刷版一行）、credits（片尾短行字符串数组）、key（实音调）、shape（指型调）、capo（整数）、bpm、meter、brand、chords、measures、pages。audio_duration 为已处理音轨含 5 秒预备的总秒数。
- chords 以显示用和弦名为键。frets 和 fingers 都按 6 到 1 弦顺序。示例 G 为 {"frets":[3,2,0,0,0,3],"fingers":[3,2,0,0,0,4]}。品位相对夹品，-1 不弹，0 空弦，指法 1 到 4。现有视频指板显示相对第 1 至 3 品，标准调弦，初版演奏模板最多 5 个常用和弦。超出时先扩展版面。
- measures 从第 1 小节依次列出。每条 chords 是前两拍、后两拍的指型名，例如 ["G","D"] 或 ["G","G"]。半小节休止可写“rest”或“休止”。strings 是 8 个八分音位置对应的弦号，例 [6,3,2,1,4,3,2,1]。-1 休止，0 从可弹最低弦扫至 1 弦，-2 延音。此简编模板用 0 后跟延音表示收尾，其他扫弦按实际时值扩展。times 是 8 个相对本歌首音的秒数，不含 5 秒。captions 为一组或八组 [主行,副行]，分别是整小节或逐位置字幕。tip 是 [教学标题,动作要领]。只出 PDF 可省略 times、captions、tip、audio_duration 和 credits。
- pages 为按顺序排版的页列表，每页为段落数组，每段有 name 和 rows。例 [[{"name":"前奏","rows":[{"start":1,"end":2}]}]]。每行小节闭区间，从 1 连续列到底，不能重复或跳号。歌词行加 words 数组与 tr 译文。每个小节一格，前后和弦不同则两格，按实际换和弦的词分组，不唱处填空字符串。首张排调性和和弦图，通常 4 行，后续每页 6 至 7 行，器乐每行 2 至 4 小节。留意长句换行及中文字体。最后自动按首次出现的弹法追加速查页。
- 脚本按已核对的数据渲染。JSON 需根据曲目分析建立。非 4/4、多指同时弹、变速细分、特殊调弦、高把位等需先调整工作副本中的事件格式、指板、去重签名、音高和绘谱逻辑。不要用假数据填补音频缺失。

## 命令

从工作区调用，下列 S 是该 Skill 的 scripts 绝对路径，PY 是 Python 可执行路径。以下命令对应不同交付范围。教学视频输入为剪去无关音频并精确补足 5 秒前导静音的 44100 Hz 单声道 WAV，最后额外预留 4 秒画面给署名。开头校准以解码后音频首个有效声音为准。

```sh
export TAB_LANG=zh
mkdir -p outputs
"$PY" "$S/score.py" work/book.json outputs/完整弹唱谱.pdf
"$PY" "$S/render.py" song work/book.json work/lessons work/lead.wav
"$PY" "$S/render.py" drill work/book.json work/lessons
"$PY" "$S/append_score.py" --lang zh --ffmpeg "${FFMPEG:-ffmpeg}" outputs/完整弹唱谱.pdf outputs work/lessons/song.mp4 work/lessons/drill.mp4
```

已有双手视频若格式一致，直接用最后一条命令追加整份谱。只向未加轮播的原版追加一次。工具从视频章节末尾取得起点，原片章节应覆盖至片尾，否则先校正章节。实测输出首音时间和页数。最终文件改成有歌名的名称，单独给出独立 PDF。

## 五秒语音准备

默认由 macOS 的 say 在本地生成「五、四、三、二、一」，分别对齐第 0、1、2、3、4 秒的数字。教学音轨从第 5 秒开始。输入的 lead.wav 必须已经有 5 秒静音，报数替换这个区间，不会再多加五秒。跟练版内部的两拍预备仍然使用节拍声。

- 可选设置 `COUNTDOWN_VOICE` 指定已安装的普通话声音。普通话默认 Tingting，英语默认 Samantha。
- 用 `python scripts/countdown.py count.wav --lang zh` 单独试听。若语音不可用，可设置 `export COUNTDOWN_WAV="/path/to/count.wav"` 指向已按秒对齐的五秒 WAV，要求 44100 Hz、单声道、16 位 PCM。两个视频可共用这一条录音。
- 只需画面数字时设置 `export COUNTDOWN_WAV=off`。恢复默认报数使用 `unset COUNTDOWN_WAV`。
- 试跑用的 example.json 只包含两小节。原声跟弹模式需要另备与数据匹配的录音。

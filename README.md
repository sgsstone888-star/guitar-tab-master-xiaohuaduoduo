# Guitar Tab Master

**A Codex skill by Xiaohua Duoduo · 扒谱大神-小花朵朵**

English · [简体中文](README_CN.md) · [Download for Mac](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/latest/download/guitar-tab-teaching.zip) · [Release notes](CHANGELOG.md)

Read the TAB for one bar, then watch both hands play it in context. Listen to a slow demonstration and try it yourself with just the click.

**New in v1.2.0**　The neck points right in the front view. Follow the ring on the moving fingertip and the matching string highlight. The hand is an animation. Keep the bundled WebP poses with the scripts when upgrading.

[![Guitar Tab Master showing the fretboard, picking hand, timed TAB and printed score](preview/en.png)](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/download/v1.2.0/demo-en.mp4)

[18-second demo · Full-page TAB opening](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/download/v1.2.0/demo-en.mp4) · [Two-bar study · PDF](preview/study-en.pdf)

In the example, listen for the move from G to D. On beat three your thumb moves from string 6 to string 4. The other fingers keep picking 3, 2, 1. The demo uses a synthesized guitar and skips the count-in.

## Install on macOS

**With Codex** — copy this request into a new conversation.

> Please install Guitar Tab Master from https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/tree/main/guitar-tab-teaching. Check my local dependencies and run the bundled English two-bar study. Keep any existing local edits.

**With Finder** — [download the ZIP](https://github.com/sgsstone888-star/guitar-tab-master-xiaohuaduoduo/releases/latest/download/guitar-tab-teaching.zip), extract it, then double-click `Install.command`. The installer copies the skill to the Codex skills directory. It leaves existing installs alone and downloads no dependencies. If macOS blocks the script, copy the extracted `guitar-tab-teaching` folder to `~/.codex/skills/` manually. To upgrade, back up and move your previous folder outside the skills directory first.

Restart Codex. Attach a recording or provide a link to an accessible performance. Try this prompt.

> Use $guitar-tab-teaching to make a beginner lesson in English. Trim the following song, check two bars of the chorus against my recording, then make the play-along, practice video and printable PDF.

Ask for just the PDF if you prefer. For Chinese lessons, write in Chinese or specify Mandarin instructions. If a link offers only a preview, provide a recording of the version you want to learn.

## What you get

| Output | How to practice |
| --- | --- |
| Play-along MP4 | A spoken five-second countdown leads into your trimmed recording. The fretboard, picking hand and TAB highlight the current action. |
| Practice MP4 | Work through distinct patterns in order. Hear one synthesized bar at 60 BPM, then play it yourself to the click. |
| A4 score | Follow lyric-aligned chord diagrams, instrumental TAB and a picking index. Both full videos end with a chapter for each page. |

**Reading the diagrams.** String 1 sits at the top of TAB and the fretting view. In the front view of the picking hand, the thickest string sits at the top. P is the thumb on strings 6, 5 and 4. I, M and A are the index, middle and ring fingers on strings 3, 2 and 1.

## Run the example locally

Rendering requires Python 3.10+, FFmpeg with H.264 and AAC, and the Python packages below. The templates use macOS fonts including PingFang or STHeiti, Avenir Next, Georgia and Arial Unicode. The local count-in uses Samantha or Tingting. For silent preparation set `COUNTDOWN_WAV=off`. Other operating systems require font and voice changes.

From the extracted `guitar-tab-teaching` directory, with FFmpeg on PATH, run the following.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/score.py references/example.en.json study.pdf
python scripts/render.py drill references/example.en.json practice
```

Open `study.pdf` and `practice/drill.mp4`. [See the data format and all rendering commands](guitar-tab-teaching/references/format.md).

## Scope

Codex helps analyze the recording and prepare a timed arrangement. The scripts render that checked arrangement. Fingering from audio can be ambiguous, so review chord changes and timing before sharing a lesson. The included template covers standard tuning, low positions and eighth-note patterns in 4/4. More complex playing needs adaptation. Supply material you can use. The renderer runs locally and does not publish your lessons.

# Arrangement and rendering guide

[简体中文](format_CN.md) · [English example](example.en.json) · [Chinese example](example.json)

Use a separate project directory for each arrangement. Python 3.10+, the packages in requirements.txt, macOS fonts and FFmpeg with libx264 and AAC are required. Set FFMPEG to an executable path if it is outside PATH. Work on a copy when changing templates.

## Book JSON

| Field | Meaning |
| --- | --- |
| language | `en` or `zh`. Older books without a language retain Chinese labels. TAB_LANG can override the built-in labels and speech. It does not translate user-entered text. |
| title, artist, credit, credits | Title, performer, single-line print credit and an array of short video credit lines. |
| key, shape, capo, bpm, meter, brand | Sounding key, shape key, capo fret (0 for none), tempo, 4/4 and creator mark. |
| chords | Map of display names to frets and fingers, each six numbers in string order 6 through 1. Fret -1 skips, 0 is open, positive frets count from the capo. Finger 1 is index and 4 is pinky. Use standard tuning, up to five shapes and frets 0–3 for video. |
| measures | Ordered bars. Each bar has chords, strings, times, captions and tip as described below. |
| pages | Ordered pages of sections. Every bar must occur exactly once in print order, including repeats. |
| audio_duration | Length in seconds of the trimmed lead WAV including the five-second lead-in. The renderer adds four seconds of credits. |

### Bars

- `chords` has two names, one for beats 1–2 and one for beats 3–4. Repeat the name for a held chord. Use `rest` for a silent half-bar next to a playable chord. The legacy value 休止 also works.
- `strings` gives eight eighth-note actions. For G to D use [6,3,2,1,4,3,2,1]. Use -1 for rest, 0 for a descending strum across playable strings and -2 for sustain after an ending strum. Extend the renderer for other strums.
- `times` holds eight absolute times in seconds relative to the beginning of the trimmed performance, excluding preparation. Allow at least two frames between adjacent events. Record local tempo changes.
- `captions` holds one pair of main and secondary lines for the bar, or eight pairs for individual events. `tip` holds a practice title and a short instruction. For PDF only, omit times, captions, tip, audio_duration and credits.

### Pages

Each page contains sections with a name and rows. Each row uses inclusive, one-based start and end bar numbers. Instrumental rows usually span two to four bars. For vocals, add `words` with one phrase per bar, or two if the chord changes halfway through. Use an empty string for an unsung slot. Optional `tr` is a secondary lyric line. Leave room for diagrams on page one, usually four rows, then six to seven rows per page. The practice index is generated separately.

## Render

Run from the task directory. S points to the installed scripts directory. Use the Python environment containing the dependencies. Create an input WAV with 44.1 kHz mono audio and exactly five seconds of leading silence before the performance. Use separate output folders for English and Chinese.

```sh
S="$HOME/.codex/skills/guitar-tab-teaching/scripts"
export TAB_LANG=en
mkdir -p outputs
python3 "$S/score.py" work/book.json outputs/score.pdf
python3 "$S/render.py" song work/book.json work/lesson work/lead.wav
python3 "$S/render.py" drill work/book.json work/lesson
python3 "$S/append_score.py" --lang "$TAB_LANG" --ffmpeg "${FFMPEG:-ffmpeg}" outputs/score.pdf outputs work/lesson/song.mp4 work/lesson/drill.mp4
```

Use `TAB_LANG=zh` for Chinese. Append the gallery once to each original lesson. Chapters must span the original video. Verify page changes, decoded audio onset and final duration.

### Count-in

The five spoken numbers replace the existing lead-in. Each starts at the corresponding second from 0 through 4. Preview with `python3 "$S/countdown.py" count.wav --lang en`. English uses Samantha and Mandarin uses Tingting. COUNTDOWN_VOICE selects a different installed macOS voice. COUNTDOWN_WAV accepts a pre-timed, five-second, 44100 Hz mono PCM16 WAV. Set it to `off` to keep only the visual countdown. Unset it to restore local speech. Practice transitions keep their two clicks.

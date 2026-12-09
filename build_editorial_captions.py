"""Build Editorial Mixed-Font ASS captions (matching editorial-reel-captions SKILL.md)
and burn them onto a 1080x1920 vertical Reel on D: drive.
"""
import json
import os
import re
import subprocess
import sys
import wave
import numpy as np

os.environ["TEMP"] = r"D:\AI Influncer Page\tmp"
os.environ["TMP"] = r"D:\AI Influncer Page\tmp"
os.makedirs(r"D:\AI Influncer Page\tmp", exist_ok=True)

from faster_whisper import WhisperModel

WORK_DIR = r"D:\AI Influncer Page\output\pineapple_editorial_final"
IN_MP4 = os.path.join(WORK_DIR, "stitched_clean.mp4")
IN_WAV = os.path.join(WORK_DIR, "audio.wav")
OUT_ASS = os.path.join(WORK_DIR, "editorial_captions.ass")
OUT_MP4 = os.path.join(WORK_DIR, "Pineapple_Cinnamon_Viral_Reel_1080p.mp4")

# Power words styled in larger Editorial Serif Italic (Georgia Italic, 86px)
POWER_WORDS = {
    "cinnamon", "watch", "happens", "know", "overnight", "pineapple",
    "teaspoon", "lemon", "water", "blend", "smooth", "golden", "drink",
    "reset", "button", "calming", "inflammation", "gut", "blood",
    "pressure", "recipes", "comment", "link", "ebook", "e-book", "book",
    "follow", "single",
}

BASE_TAG = r"{\fnSegoe UI\b1\i0\fs66}"
EMPH_TAG = r"{\fnGeorgia\b0\i1\fs86}"


def clean_key(word: str) -> str:
    return re.sub(r"[^a-z0-9'-]", "", word.lower())


def is_power(word: str) -> bool:
    return clean_key(word) in POWER_WORDS


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    cs = int(round(sec * 100))
    h = cs // 360000
    cs %= 360000
    m = cs // 6000
    cs %= 6000
    s = cs // 100
    cs %= 100
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def chunk_words(words: list[dict]) -> list[list[dict]]:
    """Group words into crisp 2-line phrase chunks (max ~5 words or ~28 chars, break on punctuation/pauses)."""
    chunks = []
    cur = []
    cur_chars = 0
    for i, w in enumerate(words):
        txt = w["word"].strip()
        if not txt:
            continue
        gap = (w["start"] - cur[-1]["end"]) if cur else 0.0
        if cur and (gap > 0.38 or len(cur) >= 5 or cur_chars + len(txt) + 1 > 29):
            chunks.append(cur)
            cur = []
            cur_chars = 0
        cur.append({"word": txt, "start": w["start"], "end": w["end"]})
        cur_chars += len(txt) + 1
        if txt[-1] in ".?!," and len(cur) >= 2:
            chunks.append(cur)
            cur = []
            cur_chars = 0
    if cur:
        chunks.append(cur)
    return chunks


def split_two_lines(chunk: list[dict]) -> tuple[list[int], list[int]]:
    """Split indices of a chunk into 1 or 2 balanced lines (max ~16 chars on line 1)."""
    if len(chunk) <= 2 or sum(len(w["word"]) + 1 for w in chunk) <= 17:
        return list(range(len(chunk))), []
    total = sum(len(w["word"]) + 1 for w in chunk)
    best_split = 1
    best_diff = 999
    acc = 0
    for idx in range(len(chunk) - 1):
        acc += len(chunk[idx]["word"]) + 1
        diff = abs(acc - total / 2)
        if diff < best_diff:
            best_diff = diff
            best_split = idx + 1
    return list(range(best_split)), list(range(best_split, len(chunk)))


def build_ass(words: list[dict], out_path: str):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Editorial,Segoe UI,66,&H00FFFFFF,&H00FFFFFF,&H78000000,&H55000000,1,0,0,0,100,100,0,0,1,1.0,3.2,4,195,160,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    chunks = chunk_words(words)
    events = []

    for c_idx, chunk in enumerate(chunks):
        line1_idx, line2_idx = split_two_lines(chunk)
        next_chunk_start = chunks[c_idx + 1][0]["start"] if c_idx + 1 < len(chunks) else chunk[-1]["end"] + 0.35

        # Progressive word-by-word reveal: for step k, words 0..k-1 are solid, word k fades in over 90ms
        for k in range(len(chunk)):
            t_start = chunk[k]["start"]
            if k + 1 < len(chunk):
                t_end = max(t_start + 0.08, chunk[k + 1]["start"])
            else:
                t_end = min(next_chunk_start, chunk[-1]["end"] + 0.32)
                if t_end <= t_start:
                    t_end = t_start + 0.25

            def render_line(indices: list[int]) -> str:
                parts = []
                for idx in indices:
                    if idx > k:
                        continue
                    wtxt = chunk[idx]["word"]
                    font_tag = EMPH_TAG if is_power(wtxt) else BASE_TAG
                    if idx == k:
                        anim = r"{\alpha&HFF&\t(0,90,\alpha&H00&)}"
                    else:
                        anim = r"{\alpha&H00&}"
                    parts.append(f"{font_tag}{anim}{wtxt}")
                return " ".join(parts)

            l1 = render_line(line1_idx)
            l2 = render_line(line2_idx)
            body = f"{l1}\\N{l2}" if l2 else l1
            text = r"{\an4\pos(195,1045)\blur2.2}" + body
            events.append(f"Dialogue: 0,{fmt_ass_time(t_start)},{fmt_ass_time(t_end)},Editorial,,0,0,0,,{text}")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")
    print(f"Wrote {len(events)} progressive caption events across {len(chunks)} chunks -> {out_path}")


def main():
    words_path = os.path.join(WORK_DIR, "words.json")
    if "--reburn" in sys.argv and os.path.isfile(words_path):
        with open(words_path, "r", encoding="utf-8") as f:
            raw_words = json.load(f)
    else:
        print("Transcribing audio with faster-whisper (base.en)...", flush=True)
        with wave.open(IN_WAV, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        audio_np = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        model = WhisperModel("base.en", device="cpu", compute_type="int8")
        segments, _ = model.transcribe(audio_np, word_timestamps=True, vad_filter=False)
        raw_words = []
        for seg in segments:
            if seg.words:
                for w in seg.words:
                    raw_words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
        with open(words_path, "w", encoding="utf-8") as f:
            json.dump(raw_words, f, indent=2)

    # Clean known AI-speech slur typos so burned captions are spotless
    words = []
    i = 0
    while i < len(raw_words):
        w = raw_words[i]["word"].strip()
        if w.lower() == "erming":
            words.append({"word": "calming", "start": raw_words[i]["start"], "end": raw_words[i]["end"]})
        elif w.lower() == "e" and i + 1 < len(raw_words) and "boamy" in raw_words[i + 1]["word"].lower():
            t0, t1 = raw_words[i]["start"], raw_words[i + 1]["end"]
            mid = round((t0 + t1) / 2, 3)
            words.append({"word": "e-book,", "start": t0, "end": mid})
            words.append({"word": "follow me", "start": mid, "end": t1})
            i += 1
        else:
            words.append(raw_words[i])
        i += 1
    print("CLEANED TRANSCRIPT:", " ".join(w["word"] for w in words), flush=True)

    build_ass(words, OUT_ASS)

    # Escape path for ffmpeg ass filter on Windows
    ass_escaped = OUT_ASS.replace("\\", "/").replace(":", "\\:")
    cmd = [
        "ffmpeg", "-y", "-i", IN_MP4,
        "-vf", f"ass='{ass_escaped}'",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        OUT_MP4,
    ]
    print("Burning editorial captions with FFmpeg...", flush=True)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stderr[-1500:], file=sys.stderr)
        sys.exit(1)
    size_mb = round(os.path.getsize(OUT_MP4) / (1024 * 1024), 2)
    print(f"DONE -> {OUT_MP4} ({size_mb} MB)", flush=True)


if __name__ == "__main__":
    main()

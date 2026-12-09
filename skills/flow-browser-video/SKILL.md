---
name: flow-browser-video
description: End-to-end automated video generation pipeline using Flow Browser 9.3+ (D:\Flow Browser 8.0.18\flow_bridge.py) on CDP port 9333. Supports AI Influencer avatar videos (Ingredients to Video + Gacrux female voice) and general Text-to-Video clips, saving 100% on D: drive with automatic FFmpeg 1080x1920 Full HD sequence combining and Editorial Mixed-Font captions. Use whenever the user asks to generate videos using Flow Browser.
---

# Flow Browser 9.3+ Automated Video Pipeline Skill

Use this skill whenever the user asks to generate AI Influencer videos or general videos using **Flow Browser 9.3** (or latest).

## 1. Environment & Paths (100% `D:` Drive — Never Write Media to `C:`)
- **Bridge CLI:** `D:\Flow Browser 8.0.18\flow_bridge.py`
- **Clean Auto-Launcher:** `D:\Flow Browser 8.0.18\Open Flow Browser Latest.bat` (kills stale WebView2 locks to prevent `0x800700AA`, launches latest `Flow Browser *.exe` with `--remote-debugging-port=9333`).
- **Downloads (NTFS Junction from `veo-folder-1`):** `D:\AI Influncer Page\downloads`
- **Final Output Folder:** `D:\AI Influncer Page\output\reel_<timestamp>\final_reel_1080p.mp4`
- **Temp Dir:** `D:\AI Influncer Page\tmp` (`TEMP` / `TMP` automatically set by `flow_bridge.py`).
- **Editorial Caption Script:** `D:\AI Influncer Page\build_editorial_captions.py` (see `editorial-reel-captions` skill).

## 2. Live Account Capabilities (`Server 1`)
- **Active Model:** `Veo 3.1 - Lite [Lower Priority]` (`4s / 6s / 8s`, original render `720p`, `1080p Upscaled` available in gallery).
- **Concurrency:** Supports `1–6` parallel prompts in Bulk Mode (`2–3` recommended for fast batching; `1` recommended for `--pipeline` zero-collision auto-download).
- **Voice Lock (`Auto-add voice by speaker`):** Prepend `Speaker: Gacrux.` for mature warm American female AI influencer voice (24 speakers supported).

## 3. Standard Commands

### A. AI Influencer Avatar Video (Native Google Cloud `1080p` Pipeline)
1. Ensure Flow Browser 9.3 is running on CDP port `9333` (launch `D:\Flow Browser 8.0.18\Open Flow Browser Latest.bat` if not already open, and wait until `flow.google.com` tab is loaded).
2. Write 8-second prompts (20–23 words each, `0.0s` inline speech, `Speaker: Gacrux.`, zero dead air, zero laughing) separated by blank lines to a `.txt` file on `D:\`.
3. **Rule (Quality Priority):** Always generate in Google Flow's native `720p` and download using **Google Cloud's native `1080p` Upscaled** option — **NEVER** use FFmpeg to upscale `720p` to `1080p`. FFmpeg is ONLY used to combine the native `1080p` clips in sequence (`fps=30, yuv420p, crf 17`, zero re-scaling) and burn captions.
4. Run:
```powershell
python "D:\Flow Browser 8.0.18\flow_bridge.py" --file "<prompts.txt>" --images "<avatar_image_path>" --mode "Ingredients to Video" --model "Veo 3.1 - Lite [Lower Priority]" --aspect "9:16 (Shorts/Reels)" --duration "8 seconds" --resolution "1080p" --pipeline
```
- **What `--pipeline` does automatically:** Submits each clip in sequence (`concurrency=1`), requests native Google Cloud `1080p` download into `D:\AI Influncer Page\downloads`, and combines all native `1080p` clips in sequence into `D:\AI Influncer Page\output\reel_<timestamp>\final_reel_1080p.mp4` without re-scaling.
- **Note if `veo-auto` misses a delayed `1080p` upscale toast:** The rendered clip is still saved in Flow Browser's `My Projects` gallery (0 extra credits) — click `⋮ -> Download -> 1080p Upscaled` (saves straight to `D:\AI Influncer Page\downloads` via our NTFS junction) and combine with `combine_clips_ffmpeg`.

### B. General Video (No Avatar)
Omit `--images` and use `--mode "Text to Video"` (and `--aspect "16:9 (YouTube)"` or `"9:16 (Shorts/Reels)"`).

### C. Add Viral Editorial Mixed-Font Captions
Follow the `editorial-reel-captions` skill (`Segoe UI Bold 66px` + `Georgia Italic 86px` power words, `faster-whisper` word timestamps, progressive `90ms` fade-in) to burn captions onto `final_reel_1080p.mp4`.

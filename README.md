# Antigravity + Flow Browser 9.3 Connect

Connect **Google Antigravity** directly to **Flow Browser 9.3+** (`veo-auto` / Google Flow) over local WebView2 CDP (`port 9333`) for automated AI Influencer & general video generation, **native Google Cloud `1080p`** downloads on `D:` drive, FFmpeg sequence stitching, and viral **Editorial Mixed-Font** captions.

---

## Included Files
- `flow_bridge.py` — Full CLI bridge to Flow Browser 9.3+ (supports `Text to Video`, `Frame to Video`, `Ingredients to Video` with native CDP reference-image upload, `Gacrux` / 24 speaker voice lock, `Veo 3.1` model/aspect/duration/resolution settings, `Browser.setDownloadBehavior` on `D:`, and `--pipeline` sequential native `1080p` download + FFmpeg combine without re-scaling).
- `Open Flow Browser Latest.bat` — Auto-clean launcher that clears stale WebView2 locks (`0x800700AA` fix) and launches the newest `Flow Browser *.exe` with `--remote-debugging-port=9333`.
- `build_editorial_captions.py` — Word-level `faster-whisper` + ASS burner for viral **Editorial Mixed-Font** captions (`Segoe UI Bold` + larger `Georgia Italic` power words, `90ms` progressive fade-in, soft drop shadow, center-left rail).
- `skills/flow-browser-video/SKILL.md` — Drop-in Antigravity skill so any new chat automatically knows how to drive Flow Browser 9.3.
- `skills/editorial-reel-captions/SKILL.md` — Drop-in Antigravity skill for the viral mixed-font Reels caption & jump-cut standard.

---

## Quick Setup (Windows)

### 1. Prerequisites
- **Python 3.10+** and **FFmpeg** on `PATH`
- **Flow Browser 9.3+** installed (default path `D:\Flow Browser 8.0.18\Flow Browser 9.3.0.exe`, override via `FLOW_EXE` env var)
- Install Python packages:
  ```powershell
  pip install -r requirements.txt
  ```

### 2. Install Antigravity Skills (Works in Every New Chat)
Copy the `skills/` folders into your Antigravity global skills directory (`%USERPROFILE%\.agents\skills\`):
```powershell
Copy-Item -Recurse -Force ".\skills\flow-browser-video" "$env:USERPROFILE\.agents\skills\"
Copy-Item -Recurse -Force ".\skills\editorial-reel-captions" "$env:USERPROFILE\.agents\skills\"
```

### 3. Set Your Flow Browser Credentials (Optional Env Vars)
Never hardcode credentials in shared repos. Set them in your shell or pass `--user` / `--password`:
```powershell
$env:FLOW_USER = "your-email@example.com"
$env:FLOW_PASS = "your-password"
```

### 4. Keep `C:` Drive Clean (Optional `D:` Drive NTFS Junction)
Redirect Flow Browser's `veo-folder-1` downloads straight to `D:` so 0 bytes are written to `C:`:
```powershell
New-Item -ItemType Directory -Force -Path "D:\AI Influncer Page\downloads"
New-Item -ItemType Junction -Path "$env:USERPROFILE\Downloads\veo-folder-1" -Target "D:\AI Influncer Page\downloads"
```

---

## Usage

### Launch Flow Browser 9.3 Cleanly (No `0x800700AA` Lock Error)
Double-click `Open Flow Browser Latest.bat` (auto-detects the latest `Flow Browser *.exe` and exposes CDP on port `9333`).

### Generate & Combine a 9:16 AI Influencer Reel (Native Google Cloud `1080p`)
```powershell
python flow_bridge.py `
  --file "prompts.txt" `
  --images "path\to\avatar.jpg" `
  --mode "Ingredients to Video" `
  --model "Veo 3.1 - Lite [Lower Priority]" `
  --aspect "9:16 (Shorts/Reels)" `
  --duration "8 seconds" `
  --resolution "1080p" `
  --pipeline
```
- **8-Second Prompt Tip:** Include `Speaker: Gacrux.` (mature female voice), `20–23 words` per 8s clip, inline speech starting at `0.0s`, and explicit `NO laughing, NO silent pauses`.

### Prompt to Use in ANY Antigravity Chat
```text
Use my flow-browser-video skill to create a 9:16 AI influencer Reel about [TOPIC / PRODUCT] using native Google Cloud 1080p quality on D: drive, and add captions using my editorial-reel-captions skill.
```

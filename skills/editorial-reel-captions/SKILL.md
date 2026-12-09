---
name: editorial-reel-captions
description: Mixed-font Editorial Reels Caption & Editing Standard (White Sans-Serif + Larger Serif-Italic Power Words, progressive word-by-word fade-in, soft drop shadow, center-left placement, tight jump-cut assembly) modeled on viral luxury-wellness AI influencer Reels. Use whenever editing or captioning AI influencer Facebook Reels / Shorts.
---

# Editorial Mixed-Font Reels Caption & Editing Skill

This skill defines the exact **Editorial Mixed-Font** caption design, animation choreography, and jump-cut editing standard extracted from high-converting viral AI influencer wellness Reels (`9:16`, `1080×1920`, `30fps`).

---

## 1. Typography & Visual Styling (Exact Spec for `1080×1920`)

- **Dual-Font Mixed Contrast (Signature Look):**
  - **Base / Regular Words:** Clean geometric Sans-Serif (`Segoe UI` SemiBold / `Arial` Bold; if installed, `Montserrat SemiBold` or `Inter SemiBold`), **Sentence case** (NEVER all-caps), size **`66–70px`** (`PlayResX: 1080`, `PlayResY: 1920`).
  - **Emphasis / Power Words (1–2 per phrase):** Contrasting Editorial **Serif Italic** (`Georgia` Italic or `Times New Roman` Italic; if installed, `Playfair Display Italic`), **~22–28% larger (`84–90px`)**, inline on the exact same baseline.
  - **Which words get Serif Italic:** Action verbs, ingredients, emotional/secret hooks, health outcomes, and CTA triggers (e.g., *`cinnamon`*, *`watch`*, *`hates`*, *`overnight.`*, *`pineapple,`*, *`teaspoon`*, *`reset button`*, *`Calms`*, *`gut,`*, *`blood`*, *`link`*, *`e-book`*, *`"RECIPE"`*, *`follow`*).
- **Color & Shadow (Clean Luxury Look — NO Cartoon Boxes):**
  - **Fill Color:** Pure crisp White (`#FFFFFF` / ASS `&H00FFFFFF`) for BOTH fonts.
  - **No Yellow Highlight, No Background Pill, No Thick Black Cartoon Stroke.**
  - **Shadow / Readability:** Soft diffused dark drop shadow (`Shadow: 3`, `Outline: 0.8`, `\blur2.5`, `\3a&HB0&`, `\4a&H60&`) so white text floats cleanly over bright kitchen skin/food without harsh edges.

---

## 2. Placement & Line Layout (`1080×1920`)

- **Vertical Position:** Center-middle of the 9:16 frame (**`y ≈ 52%–57%`** from top → `y = 1020–1080` on `1920px` height), sitting directly below the speaker's chin and overlapping the upper chest / held food or glass so viewer eyes stay locked on the action.
- **Horizontal Alignment:** **Left-aligned block (`\an4` / middle-left)** anchored along a clean invisible left rail at **`x ≈ 19%–22%`** (`MarginL = 210`, `MarginR = 180` on `1080px` width) so accumulating words build smoothly left-to-right without center-jittering.
- **Phrase Chunking:**
  - **Max 2 lines** per phrase block (tight line spacing, `~1.05` line height).
  - **2–6 words per chunk** (typically `0.8s–1.8s` per chunk before clearing cleanly to the next phrase).

---

## 3. Word-by-Word Movement & Animation

- **Progressive Phrase Accumulation:**
  - Words appear **one by one (or tight 1–2 word beats)** synchronized to exact `faster-whisper` word-level timestamps within the current 2-line phrase, then clear cleanly on the next phrase.
- **Entrance Motion (Subtle Editorial Glide):**
  - Each newly spoken word enters with a fast, smooth **`90ms` alpha fade-in** (`\alpha&HFF&\t(0,90,\alpha&H00&)`) — NO bouncy cartoon overshoot, NO heavy zoom jitter.
  - Keep earlier words in the same 2-line phrase fully visible (`\alpha&H00&`) while the next word fades in so the sentence reads effortlessly.

### Exact ASS Inline Template (`PlayResX: 1080`, `PlayResY: 1920`)
```ass
[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Editorial,Segoe UI,68,&H00FFFFFF,&H00FFFFFF,&H88000000,&H66000000,1,0,0,0,100,100,0,0,1,1.0,3.0,4,210,180,0,1
```
- **Inline Emphasis Override:** `{\fnGeorgia\b0\i1\fs88}cinnamon{\fnSegoe UI\b1\i0\fs68}`
- **Anchor Position:** `\pos(210,1040)` (centered vertically at `~54%`, left-aligned at `210px`).

---

## 4. Editing & Assembly Rules (2×15s or Multi-Clip Reels)

1. **Zero-Gap Jump Cuts:** Detect silence at the start/end of every raw clip (`silencedetect -n -35dB -d 0.15`) and trim dead air (`>0.12s`) at clip boundaries so Clip 1 → Clip 2 transitions instantaneously with zero pause or awkward trailing smile/laugh.
2. **Exact `1080×1920` Export (`30fps`, `D:\` Temp/Output):**
   - Video: `scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p` + `ass=<captions.ass>`, `libx264 -crf 17 -preset medium`.
   - Audio: `aresample=48000`, `loudnorm=I=-14:TP=-1.5:LRA=7`, `aac -b:a 192k`, `-movflags +faststart`.
3. **Word-Level Timing:** Transcribe the stitched audio with `faster-whisper` (`word_timestamps=True`) to generate the progressive ASS events with `±30ms` precision, then visually verify key frames with `read_file` before delivering.

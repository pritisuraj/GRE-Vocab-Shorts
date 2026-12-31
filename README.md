# HyperFrames-Shorts

## AI Agent / Start Here (Master Index)

> If a user says *"Read README.md"*, follow these mandatory files and locked rules immediately before running any task.

### 1. Mandatory Files to Read First
- **`WORKFLOW.md`** — Locked **v3 Hybrid Standard** end-to-end pipeline: 20-word list → Devanagari scripts + single-block Google Flow prompts → Google Flow (24 items max per turn) → unzip into `bulk_images/` → `python scripts/clean_and_prep_images.py bulk_images --auto-sort` → 7-scene v3 hybrid wiring → audit + dry-runs → GitHub Actions parallel matrix render (`render.yml`) → `watch_downloads.bat`.
- **`style-guide.md`** — Exact visual rules, mobile-first typography, unique word-matched dark worlds/palettes, zero card boxes, zero loupes on Scene 6, zero `"GRE"` mentions/social CTAs, `0 NaN` / `0 undefined`.
- **`BATCH_STATUS.md`** — Live completion tracker across all vocabulary batches.

### 2. Locked Production Rules (v3 Hybrid Standard — `a933874`)
- **Visuals (v3 Hybrid):** **Style 3 Detailed Cel-Shaded PNG** transparent RGBA cutouts for **Scenes 1, 3, 4, 6** (**Scene 7** reuses Scene 1), saved at `src/scenes/<word>/asset/<word>_scene<XX>.png`; **Vocab Kruz flat-vector SVG + continuous GSAP motion** for **Scenes 2 & 5** (plus live glow/spark/annotation overlays on all scenes).
- **Audio Protection:** **Never** overwrite, regenerate, or delete existing `.wav` / `.mp3` or `.sync.json` files during visual-only upgrades (always pass `run_audio_sync: false` on GitHub Actions when sync files already exist). Always read `.duration` (never `.durationSec`).
- **Thumbnail & `0.1s` Tail:** Settled **Scene 1 (`scene-01.html @ t = 3.0s`)** via `scripts/render.mjs` (full Style 3 PNG hero + glowing badge + pill — never an empty glow frame).
- **Git Hygiene:** Respect `.gitignore`; **never** stage `bulk_images/`, `out/`, `.downloaded_artifacts.json`, or deleted `.wav` files from earlier batches.
- **Auto-Downloader:** Double-click `watch_downloads.bat` (`scripts/watch_and_download.py` + `gh` CLI) to automatically download and extract finished `.mp4` and `-thumbnail.png` files flat into `D:\Vocab Word Md file\A\`.

---

Automated YouTube Shorts / Reels explainer video pipeline.

- Output: 1080x1920 (vertical), 30 fps, MP4
- Audio target: -14 LUFS muxed voiceover
- Language: Hindi voiceover (Devanagari script) + Roman Hinglish captions

## Project Structure

```
HyperFrames-Shorts/
├── topics/            # One JSON per topic (script, scenes, palette)
├── vocab/
│   └── <LETTER>/
│       └── sound/     # Voiceover audio per word: <word>.mp3 or <word>.wav, plus <word>.sync.json
├── scripts/           # Automation / helper scripts
├── src/               # Video scene source code
│   ├── templates/v2/  # Global v2 base.css, motion.js, scene-template.html & schema (ALL new videos)
│   └── scenes/        # Per-topic scenes (existing v1 videos kept untouched)
├── out/               # Rendered MP4s, thumbnails, previews
├── README.md
└── style-guide.md     # Permanent workflow rules (READ BEFORE EVERY TASK)
```

## Required Tools (Windows)

Install with winget / pip:

```powershell
winget install OpenJS.NodeJS.LTS
winget install Gyan.FFmpeg
winget install Python.Python.3.12
pip install edge-tts
pip install faster-whisper
```

After installing, close and reopen the terminal, then verify:

```powershell
node --version; npm --version; ffmpeg -version; python --version; edge-tts --version
```

Tools are resolved by the scripts from `PATH` first, then from a PATH refreshed
straight out of the Windows registry (so a stale terminal still works), then from
known install locations (winget FFmpeg, `%LOCALAPPDATA%\Programs\Python`).

## Helper Scripts

| Command | Script | What it does |
| --- | --- | --- |
| `npm run audio -- --topic <topic> [--tts]` | `scripts/audio-sync.mjs` | Finds (or generates via edge-tts) the voiceover, measures it, aligns every scene boundary to the actual speech, writes the frame-aligned scene map `vocab/<LETTER>/sound/<word>.sync.json` |
| `npm run preview -- --topic <topic>` | `scripts/preview-scene1.mjs` | Renders `out/preview_palette_<topic>.png` - the 1080x1920 Scene 1 color preview |
| `npm run render -- --topic <topic> [--dry-run] [--resume]` | `scripts/render.mjs` | Renders the 30 fps MP4, normalizes/muxes audio to -14 LUFS, makes the 1080x1920 thumbnail, appends the 0.1 s thumbnail tail (`--resume` reuses verified frames left in the work dir after an interrupted render) |

## Automatic caption sync

`scripts/audio-sync.mjs` aligns scene boundaries to the real speech - no manual
caption timing:

1. **whisper-text (default):** `scripts/whisper-words.py` runs faster-whisper on CPU
   and returns word-level timestamps. Whisper may transcribe Hindi in Urdu script,
   so the expected `text_devanagari` and the transcribed words are both reduced to
   consonant skeletons (`scripts/align.mjs`) and matched with a Needleman-Wunsch
   alignment. Each scene boundary is read off the first spoken word of that scene.
2. **whisper-pause:** if the phonetic match is too weak, boundaries snap to the
   largest word gaps near their expected position.
3. **silencedetect:** if Whisper is unavailable, ffmpeg `silencedetect` pauses are
   used the same way.
4. **proportional:** last resort only, when no speech cues or pauses exist.

Options: `--align auto|whisper|silence` (default `auto`) and `--model base|small`
(default `base`). The chosen method is recorded under `alignment` in `<word>.sync.json`.

The HyperFrames composition lives in `src/` (portrait 1080x1920). Validate it with `npm run check`; open the preview studio with `npx hyperframes preview`.

## Workflow Overview

Every vocabulary video is **universal & app-ready**:
- **No "GRE" mentions** anywhere in voiceover, captions, or badges (use a neutral top-centered badge like `• VOCAB POWER •`, `• DAILY VOCAB •`, or `• WORD OF THE DAY •` above the ~84px–96px glowing target word).
- **No social CTAs** (no comment/like/follow/subscribe prompts) — end with a clean **Quick Recap / Self-Check** card.
- **Minimum 90 seconds** (~210–250 Devanagari words) across 7 scenes: Hook → Word & Meaning → Mnemonic → Etymology → Synonyms & Antonyms → Example Sentence → Quick Recap / Self-Check.
- **Full-canvas SVG-only & live motion:** No card containers around artwork; rich multi-layer inline SVGs float in the middle zone (`y: 22%`–`78%`) with continuous looping GSAP animation across the full scene duration (Scene 7 reuses Scene 1's hero SVG). `heroMode: "svg"` locked, no manual PNGs or `assets/` folders, zero scene counters.
- **Live Whisper captions & bug-free layout:** `scripts/audio-sync.mjs` writes real per-word Whisper timestamps into `vocab/<LETTER>/sound/<word>.sync.json`, and `scripts/render.mjs` auto-injects them for live word-by-word captions. Full part-of-speech labels only (`(verb)`, `(adjective)`, `(noun)`, `(adverb)`), element-anchored dashed connectors (`window.anchorConnector`), and overflow-safe sizing (`window.fitText`).
- **0.1s thumbnail tail:** `scripts/render.mjs` appends a dedicated 0.1s high-impact title card using Scene 1's hero SVG + glowing word + `• VOCAB POWER •`.

Every word goes through two steps, with a hard stop for human approval in between:

1. **Step A - Draft & Preview:** Draft a 90s+ (7-scene, ~210–250 word) script, save `topics/<word>.json` (with `heroMode: "svg"`), output the full Devanagari voiceover script, generate a Scene 1 SVG color preview PNG, then STOP for approval on: (1) script/VO text, (2) color palette & Scene 1 SVG preview, and (3) audio placement at `vocab/<LETTER>/sound/<word>.mp3` (or `.wav`).
2. **Step B - Build & Render:** After approval and audio placement, sync audio to `vocab/<LETTER>/sound/<word>.sync.json`, build all animated SVG scenes (no scene counters, no social CTAs), render the final 30 fps MP4 with -14 LUFS audio and a 0.1s thumbnail frame appended at the end.

See `style-guide.md` for the full rules.

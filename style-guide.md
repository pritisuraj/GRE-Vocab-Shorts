# Style Guide & Permanent Workflow Rules

These rules apply to every topic, every time. Do not skip or reorder steps.

## Visual Style (v3 Hybrid Standard — Locked for All Future Videos)

> All **new** videos must inherit the global v2 foundation at `src/templates/v2/` (`base.css`, `motion.js`, `scene-template.html`, `scene.schema.json`) and follow the **locked v3 Hybrid Standard** below (proven on `src/scenes/accessible/`). Do **not** modify previously rendered v1 videos.

- **Style 3 PNG + Vocab Kruz SVG Hybrid:**
  - **Style 3 (Detailed Cel-Shaded) transparent PNG hero visuals** for **Scenes 1, 3, 4, and 6** (with **Scene 7** reusing Scene 1's PNG hero), stored at `src/scenes/<word>/asset/<word>_scene<XX>.png`.
  - **Vocab Kruz flat-vector SVG + continuous GSAP motion** for **Scenes 2 & 5** (plus live glow halos, drifting sparks, rotating dashed rings, and annotation overlays across all scenes).
  - **Google Flow Prompt Format (Mandatory):** Always output all prompts for a word/batch in a **single copy-paste block** (`<wordname> scene<XX>` label + blank line gap between each prompt).
  - **Bulk Image Cleanup (Mandatory):** Always run `python scripts/clean_and_prep_images.py src/scenes/*/asset` after unzipping Google Flow downloads to strip trailing suffixes (`<word>_scene<XX>.png`) and erase the bottom-right sparkle watermark without clipping artwork.
- Dark atmospheric background with unique color palette per topic — NEVER reuse the exact palette of the previous topic (override only `:root` palette tokens).
- Rounded vector shapes, glowing accents, crisp readable typography.
- Format: 1080x1920, 30 fps.

### 1. Vibrant Flat-Vector Craft, UNIQUE Word-Matched World (NO Forced Cosmic Theme)
- **Illustration & animation craft (consistent across all videos):** Rich, vibrant, Kurzgesagt-style **flat-vector craft** — layered foreground/midground/background depth, smooth rounded shapes, bold atmospheric lighting, layered shading bands, soft glows, and crisp vector details (no minimal stick-figures or plain boxes).
- **Theme, world & palette (UNIQUE per word):** Never default to space/cosmic/galaxy/planet backgrounds. Match the world, environment, props, and colors directly to the **word's actual meaning** (e.g., modern office/podium/architecture for `abase`; workshop, nature, city, ocean, desert, kitchen, etc. for other words).
- **Kill the card system:** Do NOT wrap artwork in square/rounded card boxes. Let SVG illustrations float directly on the rich atmospheric full-screen background.
- **Safe SVG text margins:** Keep all SVG labels well inside `x: 90..990` with generous padding so text never clips or touches edges.
- **Clean callout line routing:** Route dotted connector lines cleanly around text/objects — never cut straight across Hinglish translation text.
- **Re-centered vertical layout (1080×1920):**
  - Top-centered `• VOCAB POWER •` glowing word badge clean near the top (`top: 68px`).
  - Main animated SVG hero stage centered in the middle zone (**`y: 22%` to `y: 78%`** → `top: 422px`, `height: 1076px`).
  - Live caption bar neatly near the bottom (`bottom: 84px`, full width by default).

### 2. SVG-Only Visual Architecture (Rich Multi-Layer Illustrations, NO PNGs)
- Lock `heroMode: "svg"` across ALL scenes of EVERY vocab video.
- Never ask the user to upload custom PNG/WebP assets, never suggest `heroMode: "image"`, and do NOT create `src/scenes/<word>/assets/` folders.
- **100% rich, detailed multi-layer SVG vector illustrations** (characters/objects/environments with gradients, shadows, highlights, and depth). Plain labeled rectangles or empty boxes are strictly banned.
- Match every scene's visual literally to what is being spoken:
  - **Scene 1 (Hook + Word Intro):** Bespoke, continuously animated illustration depicting the word's core visual hook/action.
  - **Scene 3 (Memory Trick / Sound-alike):** Dedicated animated illustration of the exact mnemonic / sound-alike association.
  - **Scene 4 (Root Word / Etymology):** Dedicated animated illustration depicting the root origin story (branching roots / origin icon / drawing paths).
  - **Scene 6 (Real-world Example Sentence):** Dedicated animated illustration of the exact real-world scenario described in the sentence.
  - **Scene 7 (Quick Recap + Prompt):** **Reuse & animate the exact Scene 1 hero illustration** cleanly for visual recall.

### 3. TRUE Continuous Live Animation (Never Freeze!)
- Nothing may freeze after the initial 1–2s entrance.
- Every scene background includes a **deterministic** seeded drifting star/particle/dust field (zero `Math.random()` / `Date.now()`), breathing radial glow halo, subtle vignette, and continuously rotating concentric orbital rings.
- Use looping GSAP motion across each scene's **full duration** via `window.hfAmbient`: active object movement (`sway`, `slide`, `float`, `rotate`), pulsing glows (`pulse`), animated SVG stroke dashes (`strokeDash`), drifting particles/sparks, and subtle camera drift/scale (`.hero-camera`).

### 4. Reusable v2 Infographic UI Components & Bug-Fix Rules
- **Top-Centered Hero Word Badge (All Scenes):** Clean centered badge near the top with `• VOCAB POWER •` (or `• DAILY VOCAB •` / `• WORD OF THE DAY •`) in small bold uppercase tracking above the huge glowing gradient target word (e.g., `ABASE`, ~84px–96px, bold, uppercase, centered with soft radial glow). Keep identical across ALL scenes.
- **Full Part-of-Speech Labels:** ALWAYS format labels as full words — `(verb)`, `(adjective)`, `(noun)`, `(adverb)` — never truncated forms like `(ver.)`.
- **No "GRE" Mention Anywhere (Universal Vocab):** Do NOT mention "GRE", "GRE exam", or "GRE vocab" anywhere in `text_devanagari`, `text_caption`, or on-screen visuals/badges.
- **Zero Scene Counters:** NEVER display `Scene 1/7`, `SCENE X •`, or any scene number badge anywhere on screen.
- **Accurate Element-Anchored Connectors:** Use `window.anchorConnector(svgEl, fromEl, toEl, tl, opts)` so dashed SVG leader lines anchor directly to actual rendered target coordinates — never hardcoded or misplaced coordinates. Do NOT add a circular `"zoom karke dekho"` loupe callout bubble on Example Sentence scenes; keep the artwork large, centered, and unobstructed.
- **Prevent Text Box Overflow:** Use wrapping (`overflow-wrap: break-word`), generous padding, and `window.fitText(el)` so labels/captions never clip or touch borders.
- **Open Comparison Layout (Synonyms & Antonyms):** Use `.compare-grid` / `.compare-col` (open atmospheric columns with top accent lines — NO heavy square/rounded card boxes).
- **No Dotted Progress Bar:** Do NOT include any dotted progress bar (`.dot-progress`).
- **Live Whisper Captions (Never Freeze):** `.caption-v2` bottom captions update dynamically word-by-word / phrase-by-phrase using the real per-word timestamps saved in `vocab/<LETTER>/sound/<word>.sync.json` (auto-injected by `scripts/render.mjs` as `window.__HF_SCENE_SYNC__`). Never lock a single static caption line for an entire 15–20s scene. **Max 2 short lines on screen at any time.**
- **Ending Quick Recap / Self-Check (App-Ready — Zero Social CTAs):** NEVER include "comment mein likho", "A ya B comment karo", "follow karo", "subscribe karo", or any social media engagement prompt. Wrap the reused Scene 1 hero illustration (`.recap-hero`, scaled large ~`860px–920px` with tight cropped `viewBox`) and `.recap-zone` together inside a centered flex-column `.recap-stage` (`justify-content: center; gap: 44px;`) between the top badge and bottom captions — **no dead vertical gap**.

### 5. Dedicated 0.1s Thumbnail Tail (Settled Scene 1 Frame)
- Append a dedicated **0.1s (3-frame) thumbnail frame** at the very end of every rendered MP4: capture the **settled `scene-01.html` frame** (`t = 3.0s`, full Style 3 PNG hero + glowing badge + animated SVG overlay + pill — never an empty glow frame) as `out/<word>-thumbnail.png` and append it as the `0.1s` tail (handled automatically by `scripts/render.mjs` unless a custom `src/thumbnails/<word>.html` exists).

### 6. Mobile-First Typography Minimums (1080x1920)
All v2 UI text uses generous mobile-first sizing so shorts stay crisp and readable on small phone screens without overflow (keep all SVG text inside safe margins `x: 90..990`):
- **`.caption-v2`:** **64px–72px** (`56px–62px` compact), `line-height: 1.18`, max 2 lines
- **`.topic-pill` / `.hero-badge`:** `• VOCAB POWER •` eyebrow (**24px–26px**, bold uppercase tracking — never "GRE VOCAB") above glowing gradient target word (**84px–96px**, bold uppercase)
- **Example Sentence (English):** **54px–56px**, bold, high contrast
- **Hinglish Translation / Body / Explanatory lines:** **minimum `44px–46px`**, `line-height: 1.35`, bright high-contrast color (never dim grey)
- **Quick Recap lines / Pills / Callouts (Scene 7 & others):** heading **52px**, recap lines **42px–44px**, self-check prompt pill **38px**, callouts **32px–36px** (`.callout-sub`: **28px**)
- **`.compare-col` / `.compare-card`:** title **44px**, body/items **36px–46px**, badge **28px–30px**
- **SVG micro-labels (`BEG`, `OFFICE`, `CONFIDENCE`, etc.):** **minimum `30px–32px`** where space allows (default **32px**, `.svg-label` **36px**, `.svg-sublabel` **30px**)

## Dual Script Format

Every topic JSON contains both scripts:

| Field             | Language / Script                    | Used for                        |
| ----------------- | ------------------------------------ | ------------------------------- |
| `text_devanagari` | Hindi in Devanagari (देवनागरी)        | Google AI Studio TTS voiceover   |
| `text_caption`    | Clean plain-letter Roman Hinglish    | On-screen video captions        |

- `text_devanagari` is what the voiceover is generated from.
- `text_caption` is plain English letters only (no Devanagari) and is what appears
  on screen as captions.

## Step A - Draft & Preview

Triggered when a new vocab word is given. Do ALL of the following:

1. Draft a script of **at least 90 seconds** (~210–250 words in Devanagari Hindi) so every concept breathes naturally and nothing feels rushed. Never mention "GRE" or include social media CTAs (comment/like/follow/subscribe).
2. Follow this exact 7-scene teaching flow:
   1. **Hook** (punchy everyday curiosity hook, under 2 seconds)
   2. **Word & Meaning** (pronunciation, part of speech, English + clear Hindi translation)
   3. **Mnemonic** (memorable split-word / visual story hook)
   4. **Etymology** (root word origin & breakdown)
   5. **Synonyms & Antonyms** (comparison cards with meanings)
   6. **Example Sentence** (natural English sentence + Hindi translation)
   7. **Quick Recap / Self-Check** (smooth wrap-up of word + meaning + memory hook, zero social CTAs)
3. Save the script as `topics/<word>.json` (with `text_devanagari`, `text_caption`,
   scenes, palette, and `heroMode: "svg"` locked on every scene).
4. Output the FULL Devanagari voiceover script in ONE clean copy-paste code block -
   no scene labels, no commentary inside the block.
5. Ensure the letter audio folder `vocab/<LETTER>/sound/` exists (do NOT create `src/scenes/<word>/assets/` or `public/audio/vo/<topic>/`).
6. Generate ONE static Scene 1 SVG color preview PNG (1080x1920) so palette and the top-centered hero word badge can be judged (`out/preview_palette_<word>.png`).
7. **STOP.** Do NOT print a `heroMode` table or ask about manual images. Only ask for approval on:
   1. Script / voiceover text
   2. Color palette & Scene 1 SVG preview
   3. Audio placement at `vocab/<LETTER>/sound/<word>.mp3` (or `.wav`)

## Step B - Build & Render

Only after approval AND the audio file is placed at
`vocab/<LETTER>/sound/<word>.mp3` (or `.wav`):

1. Sync the scenes to the audio with `npm run audio -- --topic <word>`. Scene
   boundaries are aligned automatically to the real speech (faster-whisper word
   timestamps via phonetic cross-script matching; ffmpeg `silencedetect` pauses as
   fallback) and written to `vocab/<LETTER>/sound/<word>.sync.json`. Never time
   captions by hand and never trust plain word counts.
2. Build all scenes with animated inline SVG (`heroMode: "svg"`), the top-centered
   hero word badge, and zero scene counters.
3. Generate a thumbnail PNG (1080x1920).
4. Render the final MP4:
   - 1080x1920, 30 fps
   - Voiceover muxed and normalized to -14 LUFS
   - Append a 0.1s thumbnail frame at the end of the video.

# Style Guide & Permanent Workflow Rules

These rules apply to every topic, every time. Do not skip or reorder steps.

## Visual Style (v2 Standard — All New Videos)

> All **new** videos must inherit the global v2 foundation at `src/templates/v2/` (`base.css`, `motion.js`, `scene-template.html`, `scene.schema.json`). Do **not** modify previously rendered v1 videos (e.g., `pangaea-story`, `himalayas-origin`, `indian-monsoon`, etc.).

- Original flat-vector / layered motion-graphics educational explainer look.
- Dark atmospheric background with unique color palette per topic — NEVER reuse the exact palette of the previous topic (override only `:root` palette tokens).
- Rounded vector shapes, glowing accents, crisp readable typography.
- Format: 1080x1920, 30 fps.

### 1. SVG-Only Visual Architecture (NO Manual Images)
- Lock `heroMode: "svg"` across ALL scenes of EVERY vocab video.
- Never ask the user to upload custom PNG/WebP assets, never suggest `heroMode: "image"`, and do NOT create `src/scenes/<word>/assets/` folders.
- Every single scene must feature custom-coded, animated inline SVG vector graphics, illustrations, or visual metaphors — never plain text on a dark background.

### 2. Continuous Motion & Ambient Layer (No Static Slides)
- Every scene background includes a **deterministic** seeded drifting star/particle field (zero `Math.random()` / `Date.now()`), breathing radial glow halo, subtle vignette, and slowly rotating concentric orbital rings.
- Every hero element must have continuous GSAP micro-animations (rotate, pulse, float, dissolve, or live meter/pressure fills via `window.hfAmbient`).

### 3. Reusable v2 Infographic UI Components
- **Top-Centered Hero Word Badge (All Scenes):** Keep a large, prominent, centered rounded badge at the top of every scene: a neutral label such as `• VOCAB POWER •` (or `• DAILY VOCAB •` / `• WORD OF THE DAY •`) in small bold uppercase tracking above the huge glowing gradient target word (e.g., `ABASE`, ~84px–96px, bold, uppercase, centered with soft radial glow) so learners immediately know which word is being taught. Keep this badge consistent across ALL scenes of a video.
- **No "GRE" Mention Anywhere (Universal Vocab):** Do NOT mention "GRE", "GRE exam", or "GRE vocab" anywhere in `text_devanagari`, `text_caption`, or on-screen visuals/badges. These videos are for all competitive exams and general vocabulary learning.
- **Zero Scene Counters:** NEVER display `Scene 1/7`, `SCENE X •`, or any scene number badge anywhere on screen.
- **Color-Coded Callout Pills + Dashed Leader Lines:** `.callout-pill` (`.cyan`, `.coral`, `.gold`, `.mint`) connected by thin dashed SVG leader lines pointing directly to visual features.
- **Circular Zoom-In Loupe (`zoom karke dekho`):** `.loupe-target` + `.loupe-wrap` with yellow dashed ring and dashed yellow connector line (`renderLoupeConnector`) to highlight micro-details.
- **Side-by-Side Comparison / Analogy Cards:** `.compare-grid` / `.compare-card` for 2-column visual metaphors.
- **No Dotted Progress Bar:** Do NOT include any dotted progress bar (`.dot-progress`) above captions.
- **Roman Hinglish Captions:** `.caption-v2` bottom captions with active-word gold/yellow (`#FACC15`) highlight driven by `renderTimedCaptions`. **Max 2 short lines on screen at any time** (rolling word chunks — never wrap to 3 lines).
- **Ending Quick Recap / Self-Check Card (App-Ready — Zero Social CTAs):** These videos live inside our own learning app, NOT just social media. NEVER include "comment mein likho", "A ya B comment karo", "follow karo", "subscribe karo", or any social media engagement prompt in the voiceover or on-screen UI. Replace any binary comment prompt with a clean **Quick Recap / Self-Check** card (Word + Meaning + Mnemonic + one-line mental check like *"Ab apne dimaag mein iska ek sentence banao"* or a simple visual recap badge).

### 4. Mobile-First Typography Minimums (1080x1920)
All v2 UI text uses generous mobile-first sizing so shorts stay crisp and readable on small screens without overflow:
- `.caption-v2`: **72px** (`62px` compact), `line-height: 1.18`, max 2 lines
- `.topic-pill`: `• VOCAB POWER •` (or `• DAILY VOCAB •` / `• WORD OF THE DAY •`) eyebrow (small bold uppercase tracking — never "GRE VOCAB") above the glowing gradient target word (**84px–96px**, bold uppercase, centered with soft radial glow)
- `.callout-pill`: **36px** (`.callout-sub`: **26px**), `.loupe-label`: **32px**
- `.compare-card`: title **44px**, body **32px**, badge **27px**
- Recap / Self-Check card: heading **48px**, body/items **32px–38px**, mental check prompt **32px**
- SVG timeline / flow-chart labels: default **30px**, `.svg-label` **34px**, `.svg-sublabel` **26px**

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

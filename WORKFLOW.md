# GRE-Vocab-Shorts — v3 Hybrid Standard Workflow

End-to-end production workflow for every **20-word batch** in `D:\GRE-Vocab-Shorts\` (GitHub: `pritisuraj/GRE-Vocab-Shorts`).
Locked reference commits:
- **v2 Foundation / Golden Reference:** `5c0d8f7` (`src/templates/v2/base.css`, `src/scenes/abase/`)
- **v3 Hybrid Standard (Style 3 PNG + Vocab Kruz SVG):** `a933874` (`src/scenes/accessible/`, `style-guide.md`)

---

## Step 1 — 20-Word Batch List → Scripts & Google Flow Prompts
1. User provides a roster of **20 words** for the batch.
2. Antigravity inspects/creates `topics/<word>.json` for every word with:
   - **Unique word-matched dark world & color palette** (`palette.ground`, `groundInner`, `surface`, `accent`, `accent2`, `gold`, `active`, `ink`, `muted`) — NO forced space/cosmic motifs.
   - **Full POS labels** (`(verb)`, `(noun)`, `(adjective)`, `(adverb)` — never abbreviated).
   - **Zero `"GRE"` mentions**, **zero social CTAs**, **zero Scene 6 loupes** (`"zoom karke dekho"`).
   - **Minimum 90s spoken script** (~200–250 Devanagari words) in `text_devanagari` + Roman Hinglish in `text_caption`.
3. Output for the user:
   - **Devanagari voiceover scripts** in clean copy-paste blocks (`### <word>`).
   - **80 Google Flow Style 3 PNG prompts** (`20 words × 4 scenes: scene01, scene03, scene04, scene06`), split into clean single copy-paste blocks:
     - Label line before each prompt: `<wordname> scene<XX>`
     - **One blank line gap** between each prompt
     - Matched to each word's exact hex palette from `theme.css`
     - End every prompt with:
       ```text
       detailed cel-shaded digital illustration, crisp bold dark outlines, rich layered shading, subtle surface texture, glossy highlights, ornate sticker art style, pure transparent PNG cutout
       ```
     - **Scene 4 (`scene04`) Direct Illustration-First Rule (NO Forced Hollow Frames / NO Repetitive Arches):** Depict the **actual root word / etymology story directly** as a rich solid cel-shaded illustration (e.g., for `clandestine` ← Latin *clam*, show a closed glossy clam shell hiding a glowing pearl; for `abate` ← *battuere* "to beat down", show a mallet flattening a storm wave). Do **NOT** force empty white hollow frames or repeat archways/gateways. On the video scene, SVG root text (`root1 + root2 → WORD` or single-root `root → WORD`) sits cleanly above/below the illustration.
     - Strictly: `NO text, NO letters, NO numbers, NO background box, NO watermark`.

---

## Step 2 — Audio Generation & Whisper Sync
1. Generate voiceovers from the Devanagari scripts and save each file at `vocab/<LETTER>/sound/<word>.wav` (or `.mp3`).
2. Run Faster-Whisper word-level alignment for each word:
   ```powershell
   npm run audio -- --topic <word>
   ```
   This writes `vocab/<LETTER>/sound/<word>.sync.json` with exact `.duration` values and per-word timestamps.
3. **Audio Integrity Rule:**
   - **Never** overwrite, regenerate, or delete existing `.wav` / `.mp3` or `.sync.json` files during visual-only upgrades.
   - Always use `.duration` (never `.durationSec`) so `data-duration="NaN"` is always `0`.
   - Final render normalizes audio to **`-14 LUFS`** (`true peak -1.5 dBTP`).

---

## Step 3 — Google Flow Bulk Image Generation
1. Paste prompts into **Google Flow** (**24 items max per turn** using Memory rule + `"next"`).
2. Download the bulk ZIP files and unzip all PNGs into a single folder:
   ```text
   D:\GRE-Vocab-Shorts\bulk_images\
   ```

---

## Step 4 — One-Shot Cleanup, Cutout & Auto-Sort
Run the reusable Python prep script:
```powershell
python scripts/clean_and_prep_images.py bulk_images --auto-sort
```
What it does automatically for every PNG:
1. **Clean filenames:** Strips trailing Google Flow hashes/suffixes (`_<hash>`, `(1)`, etc.) → `<word>_scene<XX>.png`.
2. **Remove solid backgrounds:** Uses a border-connected BFS flood-fill with a 1px feathered edge to turn solid white/dark backgrounds into true **RGBA transparent cutouts** (preserving interior white highlights, shirts, eyes, and reflections; already-transparent cutouts are skipped safely).
3. **Erase sparkle watermark:** Removes Google Flow's semi-transparent neutral bottom-right sparkle watermark without clipping opaque illustration pixels.
4. **Auto-sort:** Moves every cleaned PNG straight into `src/scenes/<word>/asset/<word>_scene<XX>.png`.

*(Optional post-check for enclosed arch holes on `*_scene04.png`: if a closed stone arch traps pure white inside the doorway, clear the center hole and spot-check outer corners before wiring.)*

---

## Step 5 — v3 Hybrid Scene Wiring (7 Scenes per Word)
Every word folder under `src/scenes/<word>/` contains `theme.css`, `scene-01.html`–`scene-07.html`, and `asset/<word>_scene{01,03,04,06}.png`:

| Scene | Mode | Details |
| --- | --- | --- |
| **Scene 1** (Hook) | **Style 3 PNG + SVG** | `<word>_scene01.png` + radial glow, rotating dashed ring, rising sparks, callout pill |
| **Scene 2** (Word & Meaning) | **Vocab Kruz SVG** | 3 flat-vector glowing milestone nodes + curved dashed flow line below labels + full POS badge + IPA / EN / HI |
| **Scene 3** (Mnemonic) | **Style 3 PNG + SVG** | Split tactile sound-alike blocks (`LEFT + RIGHT`) above `<word>_scene03.png` + pill |
| **Scene 4** (Etymology) | **Style 3 PNG + SVG** | Direct root-word illustration `<word>_scene04.png` (NO forced hollow frames / NO repetitive arches; depict the literal root meaning, e.g., clam hiding a pearl for `clandestine`) with crisp SVG root flow text neatly above/below |
| **Scene 5** (Syn / Ant) | **Vocab Kruz SVG** | Open dual-column comparison (**NO card boxes**), rotating dashed rings, staggered `46px` reveals |
| **Scene 6** (Example) | **Style 3 PNG + SVG** | Bold `54px` English sentence + `44px` Hinglish above full-width `<word>_scene06.png` (**NO loupe / NO callout**) |
| **Scene 7** (Quick Recap) | **Reused PNG + SVG** | Reuses `<word>_scene01.png` balanced above `✓ QUICK RECAP`, `43px` lines, `38px` self-check prompt pill |

### Thumbnail & `0.1s` Tail Frame
- `scripts/render.mjs` automatically captures the **settled `scene-01.html` frame (`t = 3.0s`)** (full Style 3 PNG hero + glowing badge + animated SVG overlay + pill — never an empty glow frame) as `out/<word>-thumbnail.png` and appends it as a **`0.1s` (3-frame) tail**.

---

## Step 6 — Verify, Commit & Trigger GitHub Actions Parallel Render
1. **Automated audit across all batch words:**
   - `0` instances of `data-duration="NaN"`
   - `0` `undefined` color tokens
   - `0` loupes/callouts on Scene 6
   - `0` card boxes
   - `0` `"GRE"` mentions / abbreviated POS
   - `0` missing PNG assets or `.wav`/`.sync.json` files
2. **Dry-run every word:**
   ```powershell
   node scripts/render.mjs --topic <word> --dry-run
   ```
3. **Spot-check previews** under `out/check/<word>/scene-{01,04}.png` (keep `out/` and `bulk_images/` gitignored).
4. **Stage & commit ONLY intentional files** (do NOT stage deleted `.wav` files from earlier batches or `out/`), then push to `origin/main`.
5. **Trigger parallel matrix render (`render.yml`, `max-parallel: 20`):**
   ```powershell
   gh workflow run render.yml -f topics="word1,word2,..." -f run_audio_sync=false
   ```

---

## Step 7 — Auto-Download Rendered Videos
Double-click **`D:\GRE-Vocab-Shorts\watch_downloads.bat`** (or run directly):
```powershell
python scripts/watch_and_download.py --interval 30
```
- Polls active `render.yml` runs every 30s via `gh api` (requires `gh auth login`).
- Downloads each finished artifact ZIP **immediately while other matrix jobs are still running**.
- Extracts `.mp4` and `-thumbnail.png` flat into **`D:\Vocab Word Md file\A\`** (no junk subfolders) and deletes temp ZIPs.
- Tracks completed artifact IDs in `.downloaded_artifacts.json` (gitignored) so nothing is ever downloaded twice.
- Press `Ctrl+C` anytime to stop cleanly.

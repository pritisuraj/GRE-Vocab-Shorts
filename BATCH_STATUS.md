# Batch Status

Live tracker for all vocabulary words in `D:\GRE-Vocab-Shorts\`.

| Word | Letter | Topic JSON | Audio File | Sync JSON | SVG Scenes | Pushed to Git |
| --- | --- | --- | --- | --- | --- | --- |
| abase | A | ✅ `topics/abase.json` | ✅ `vocab/A/sound/abase.wav` | ✅ `vocab/A/sound/abase.sync.json` | ✅ 7 scenes (`src/scenes/abase/`) | ✅ `62c2ca4` |
| abash | A | ✅ `topics/abash.json` | ✅ `vocab/A/sound/abash.wav` | ✅ `vocab/A/sound/abash.sync.json` | ✅ 7 scenes (`src/scenes/abash/`) | ✅ `3f6dad3` |
| abate | A | ✅ `topics/abate.json` | ✅ `vocab/A/sound/abate.wav` | ✅ `vocab/A/sound/abate.sync.json` | ✅ 7 scenes (`src/scenes/abate/`) | ✅ `3e71e00` |
| abbreviate | A | ✅ `topics/abbreviate.json` | ✅ `vocab/A/sound/abbreviate.wav` | ✅ `vocab/A/sound/abbreviate.sync.json` | ✅ 7 scenes (`src/scenes/abbreviate/`) | ✅ `922dfa6` |

## Locked Batch Rules
- Keep all rules from `style-guide.md`: zero `"GRE"` mention, zero social CTAs, minimum 90s (~210–250 Devanagari words), SVG-only (`heroMode: "svg"`), top-centered `• VOCAB POWER •` / glowing word badge, zero scene counters, audio in `vocab/<LETTER>/sound/`.
- **Batch Step A** (up to 20 words): create `topics/<word>.json` with distinct dark palettes, update `BATCH_STATUS.md`, and output all Devanagari voiceover scripts in labeled copy-paste blocks (`### <word>`).
- **Process ready audio**: scan `vocab/*/sound/` for unpushed words with `.mp3`/`.wav` ready, then one by one run `npm run audio -- --topic <word>`, build the 7 animated SVG scenes, verify with `--dry-run`, commit & push to `origin/main`, and update `BATCH_STATUS.md`.

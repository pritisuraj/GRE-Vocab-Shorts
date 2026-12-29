# Batch Status

Live tracker for all vocabulary words in `D:\GRE-Vocab-Shorts\`.

| Word | Letter | Topic JSON | Audio File | Sync JSON | SVG Scenes | Pushed to Git |
| --- | --- | --- | --- | --- | --- | --- |
| abase | A | ✅ `topics/abase.json` | ✅ `vocab/A/sound/abase.wav` | ✅ `vocab/A/sound/abase.sync.json` | ✅ 7 scenes (`src/scenes/abase/`) | ✅ `62c2ca4` |
| abash | A | ✅ `topics/abash.json` | ✅ `vocab/A/sound/abash.wav` | ✅ `vocab/A/sound/abash.sync.json` | ✅ 7 scenes (`src/scenes/abash/`) | ✅ `3f6dad3` |
| abate | A | ✅ `topics/abate.json` | ✅ `vocab/A/sound/abate.wav` | ✅ `vocab/A/sound/abate.sync.json` | ✅ 7 scenes (`src/scenes/abate/`) | ✅ `3e71e00` |
| abbreviate | A | ✅ `topics/abbreviate.json` | ✅ `vocab/A/sound/abbreviate.wav` | ✅ `vocab/A/sound/abbreviate.sync.json` | ✅ 7 scenes (`src/scenes/abbreviate/`) | ✅ `922dfa6` |
| abdicate | A | ✅ `topics/abdicate.json` | ✅ `vocab/A/sound/abdicate.wav` | ✅ `vocab/A/sound/abdicate.sync.json` | ✅ 7 scenes (`src/scenes/abdicate/`) | ✅ `d1d596a` |
| abduction | A | ✅ `topics/abduction.json` | ✅ `vocab/A/sound/abduction.wav` | ✅ `vocab/A/sound/abduction.sync.json` | ✅ 7 scenes (`src/scenes/abduction/`) | ✅ `d1d596a` |
| aberrant | A | ✅ `topics/aberrant.json` | ✅ `vocab/A/sound/aberrant.wav` | ✅ `vocab/A/sound/aberrant.sync.json` | ✅ 7 scenes (`src/scenes/aberrant/`) | ✅ `d1d596a` |
| abet | A | ✅ `topics/abet.json` | ✅ `vocab/A/sound/abet.wav` | ✅ `vocab/A/sound/abet.sync.json` | ✅ 7 scenes (`src/scenes/abet/`) | ✅ `d1d596a` |
| abeyance | A | ✅ `topics/abeyance.json` | ✅ `vocab/A/sound/abeyance.wav` | ✅ `vocab/A/sound/abeyance.sync.json` | ✅ 7 scenes (`src/scenes/abeyance/`) | ✅ `425a6f8` |
| abhor | A | ✅ `topics/abhor.json` | ✅ `vocab/A/sound/abhor.wav` | ✅ `vocab/A/sound/abhor.sync.json` | ✅ 7 scenes (`src/scenes/abhor/`) | ✅ `425a6f8` |
| abject | A | ✅ `topics/abject.json` | ✅ `vocab/A/sound/abject.wav` | ✅ `vocab/A/sound/abject.sync.json` | ✅ 7 scenes (`src/scenes/abject/`) | ✅ `425a6f8` |
| abjure | A | ✅ `topics/abjure.json` | ✅ `vocab/A/sound/abjure.wav` | ✅ `vocab/A/sound/abjure.sync.json` | ✅ 7 scenes (`src/scenes/abjure/`) | ✅ `425a6f8` |
| ablution | A | ✅ `topics/ablution.json` | ✅ `vocab/A/sound/ablution.wav` | ✅ `vocab/A/sound/ablution.sync.json` | ✅ 7 scenes (`src/scenes/ablution/`) | ✅ `2906447` |
| abnegation | A | ✅ `topics/abnegation.json` | ✅ `vocab/A/sound/abnegation.wav` | ✅ `vocab/A/sound/abnegation.sync.json` | ✅ 7 scenes (`src/scenes/abnegation/`) | ✅ `2906447` |
| abolish | A | ✅ `topics/abolish.json` | ✅ `vocab/A/sound/abolish.wav` | ✅ `vocab/A/sound/abolish.sync.json` | ✅ 7 scenes (`src/scenes/abolish/`) | ✅ `2906447` |
| abominable | A | ✅ `topics/abominable.json` | ✅ `vocab/A/sound/abominable.wav` | ✅ `vocab/A/sound/abominable.sync.json` | ✅ 7 scenes (`src/scenes/abominable/`) | ✅ `2906447` |
| aboriginal | A | ✅ `topics/aboriginal.json` | ✅ `vocab/A/sound/aboriginal.wav` | ✅ `vocab/A/sound/aboriginal.sync.json` | ✅ 7 scenes (`src/scenes/aboriginal/`) | ✅ `7a8553f` |
| abortive | A | ✅ `topics/abortive.json` | ✅ `vocab/A/sound/abortive.wav` | ✅ `vocab/A/sound/abortive.sync.json` | ✅ 7 scenes (`src/scenes/abortive/`) | ✅ `7a8553f` |
| abrade | A | ✅ `topics/abrade.json` | ✅ `vocab/A/sound/abrade.wav` | ✅ `vocab/A/sound/abrade.sync.json` | ✅ 7 scenes (`src/scenes/abrade/`) | ✅ `7a8553f` |
| abrasive | A | ✅ `topics/abrasive.json` | ✅ `vocab/A/sound/abrasive.wav` | ✅ `vocab/A/sound/abrasive.sync.json` | ✅ 7 scenes (`src/scenes/abrasive/`) | ✅ `7a8553f` |

## Locked Batch Rules
- Keep all rules from `style-guide.md`: zero `"GRE"` mention, zero social CTAs, minimum 90s (~210–250 Devanagari words), SVG-only (`heroMode: "svg"`), top-centered `• VOCAB POWER •` / glowing word badge, zero scene counters, audio in `vocab/<LETTER>/sound/`.
- **Batch Step A** (up to 20 words): create `topics/<word>.json` with distinct dark palettes, update `BATCH_STATUS.md`, and output all Devanagari voiceover scripts in labeled copy-paste blocks (`### <word>`).
- **Process ready audio**: scan `vocab/*/sound/` for unpushed words with `.mp3`/`.wav` ready, then one by one run `npm run audio -- --topic <word>`, build the 7 animated SVG scenes, verify with `--dry-run`, commit & push to `origin/main`, and update `BATCH_STATUS.md`.

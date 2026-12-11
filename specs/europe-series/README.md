# Which European Country Fails First? (3 Shorts)

Animation specs in the same `bold` preset style as the other Shorts (kinetic hook, scene per beat, endcard). Accents use flag colours. The country stays hidden until the reveal beat.

| Part | Spec | Voiceover files to drop in |
|---|---|---|
| 1 France | `europe-1-france.json` | `assets/voice/europe-1-france.mp3` |
| 2 Germany | `europe-2-germany.json` | `assets/voice/europe-2-germany.mp3` |
| 3 UK | `europe-3-uk.json` | `assets/voice/europe-3-uk.mp3` |

Read the narration exactly as written in each spec (hook → promise → beats → cta), so captions line up.

Once the voiceover is recorded, add this to the spec:
```json
"audio": { "blocks": [ { "text": "<full narration>", "file": "assets/voice/europe-1-france.mp3" } ] }
```
Then build:
`TTS_PROVIDER=mock pnpm exec tsx scripts/make-short.ts specs/europe-series/europe-1-france.json`

Before publishing, check the stat cards (debt %, growth) against the latest data. Descriptions and tags are in `content/europe-series/metadata.md`. Thumbnails are in `content/europe-series/`.

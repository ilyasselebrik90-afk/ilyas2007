# Third-party code kept in this repo

So the workflow survives even if the internet copy changes, these are committed here:

| Path | What | Version | License |
|---|---|---|---|
| `.claude/skills/hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use` | HyperFrames agent skills (heygen-com/hyperframes) | CLI 0.10.46 | Apache-2.0 |
| `templates/fonts/Cairo-Variable.ttf` | Cairo font (Google Fonts) | main, 2026-12 | SIL OFL 1.1 (`OFL-Cairo.txt`) |
| `templates/fonts/Tajawal-*.ttf` | Tajawal font (Google Fonts) | main, 2026-12 | SIL OFL 1.1 (`OFL-Tajawal.txt`) |

Update the HyperFrames skills deliberately (then commit): `bash setup.sh --update-skills`

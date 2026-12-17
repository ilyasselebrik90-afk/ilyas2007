---
name: web-research
description: Research a video topic on the web with the repo's free tools (ddgs search, trafilatura page extraction, Pexels/Openverse stock media). Use for stage 2 of make-video, or whenever a video needs facts, trends, sources, images or footage.
---

# Web research

Tools (no API key needed except Pexels, free):
```bash
python tools/search.py "<query>" [--type text|news|images|videos] [--region xa-ar|fr-fr|us-en] [--time d|w|m|y] [--max 10] [--out file.json]
python tools/fetch_page.py <url> [<url>...] --out projects/<p>/research/sources
python tools/stock_media.py "<query>" --kind photos|videos [--source pexels|openverse] [--orientation portrait] --n 5 --out projects/<p>/assets
```
If your own WebSearch/WebFetch tools are available, you may use them too; the scripts are
the fallback that always works locally.

## Method
1. Search 3–5 angles: the topic in Arabic (`--region xa-ar`) and in English/French
   (more sources), plus `--type news --time m` for anything recent.
2. Fetch the 3–6 best pages with `fetch_page.py` and read them. Prefer primary sources
   (official sites, studies, reputable press) over blogs and AI-written pages.
3. Write `research.md`: the hook (one surprising fact), then 5–15 facts, each with its URL
   and date. Numbers exactly as the source says. Note disagreements between sources.
4. Media: search in **English** (better results). Portrait videos → `--orientation portrait`.
   Prefer video clips for B-roll; 3–5 s per clip is plenty. Everything lands in
   `assets/` with `credits.json`.

## Related skills
Trending topics → `find-trends`. How top videos on the topic are made → `analyze-viral`.
Real pages on screen → `screen-capture`. All visual sources → `visuals`.

## Rate limits
`search.py` fails when every engine rate-limits: wait ~1 min, retry with other wording.

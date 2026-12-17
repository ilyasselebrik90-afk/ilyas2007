---
name: find-trends
description: Find video topics that are rising right now in a niche and country (Google Trends, Google News, Reddit, YouTube recent top videos) and rank them as video ideas with evidence. Use when the user asks "chno n9dr ndir video 3lih", "what's trending", "ideas for this week", or before planning a batch of videos.
---

# Find trends

```bash
python tools/trends.py google --geo MA --lang ar                    # trending searches now
python tools/trends.py related "<seed topic>" --geo MA               # rising queries around a topic
python tools/trends.py interest "<a>" "<b>" "<c>" --geo MA --time "today 3-m"
python tools/trends.py news "<topic>" --lang ar --geo MA             # what the press covers
python tools/trends.py reddit <subreddit> --t week                    # what a community upvotes
python tools/viral_fetch.py search "<topic>" --sort views --date week --short   # what's working on YouTube now
```
Countries: MA, DZ, TN, EG, SA, AE, FR, US… (`--geo ""` = world).

## Method
1. Start from the niche's 3–5 seed topics (ask the user once, then keep them in
   `research/niche.md`).
2. Run `google` + `related` (rising) + `news` + one `viral_fetch search --date week`.
3. Score each idea 1–5 on: **rising** (trend/rising queries), **proof** (recent videos with
   outsized views), **fit** (our niche and types), **gap** (few good Arabic videos yet),
   **evergreen** vs news (news must ship within 48 h).
4. Output a table of 5–10 ideas: title/hook, type skill, score, evidence links. Save it to
   `research/ideas-<date>.md` and commit.

---
name: new-video-type
description: Create a new video-type skill (type-<name>) for video-factory, or update an existing one with lessons from a finished video. Use when the user describes a kind of video we don't have a type for yet, says "save this as a type/template/skill", or after every finished video (stage 7 of make-video) to record what worked.
---

# Video types = our reference playbooks

Each kind of video we make (short explainer, news recap, listicle, story, product promo…)
has a skill `.claude/skills/type-<name>/SKILL.md`. It is the reference every future video
of that kind follows, so it must contain decisions, not vague advice.

## Create a type
1. Name: short, kebab-case, in English: `type-news-recap`, `type-top-5`, `type-story-time`.
2. Copy `templates/video-type/SKILL.md` into `.claude/skills/type-<name>/SKILL.md`, fill every
   section. Best source: a video the user liked (theirs or a reference link). Ask for 1–2
   reference videos if you have none.
3. The `description` in the front matter must say when to use it, in the words the user
   uses (Darija/Arabic/French words too), so it gets picked automatically.
4. Optional: `type-<name>/example-script.json` = the script of a video of this type that
   worked well (copy from `projects/`).
5. Commit + push.

## Update a type (after each video)
Add to **Lessons** (dated, one line each): voice settings that sounded best, pacing,
what the user asked to change, check warnings we accepted, effects that rendered badly.
Promote a lesson into the main sections once it has held for 2+ videos.
Then `git add -A && git commit -m "type-<name>: lessons from <slug>" && git push`.

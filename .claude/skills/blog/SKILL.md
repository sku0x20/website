---
name: blog
description: Draft or revise a post for sku20.dev — from a voice memo, notes, or an existing draft. Use when the user says "new blog", "write a post", "transcribe this for the blog", or hands over an audio file for a post.
---

# sku20.dev blog post

Pair-programming style: discuss before drafting, short back-and-forth.

## 1. Get the raw material

- Audio file → transcribe locally:
  ```
  uvx parakeet-mlx <file> --output-format txt --output-dir <scratchpad>/transcript
  ```
  Parakeet handles the user's Indian English fine. "Cloud" in a transcript usually means "Claude" — the user is talking to you, often asking you to fill a word or detail.
- Read 2–3 recent posts in `src/content/blog/` to match voice and frontmatter.

## 2. Ground every claim before drafting

The user speaks from memory; memory drifts. Before writing a technical claim, find the source:

- Gists: `gh gist list`, `gh gist view <id> -f <file> --raw` (many are secret — never link or paste them whole).
- Code: find the repo in `~/workspace/projects/` (work and OSS) or `~/workspace/spikes/` (labs and experiments). Read the actual code path, don't trust the recap.
- Numbers: cross-check earlier posts in `src/content/blog/` and the user's private resume (ask for it). If sources disagree, ask which is right.

Then list for the user: outline, conflicts found, and open questions. Wait for answers.

## 3. Draft

- File: `src/content/blog/YYYY-MM-DD-<slugified-title>.md`. Rename if the title changes.
- Frontmatter: `title`, `description`, `date: "Mon DD, YYYY"`, `tags: [...]`, and optionally `image: "/assets/<name>.png"` (file in `public/assets/`; becomes the og:image).
- Voice: first person singular ("I", not "we"): the user is the only infra person. Plain and direct, battle scars and exact mechanics over tutorial fluff.
- No stock closers: grep `src/content/blog/` before using a punchy aside ("future me", "another day", "problem for") and invent a fresh one if it's been used.
- Privacy: naming eglu is OK, even next to a critical "before" (ask once per post, default to naming it). Always strip internal hostnames, IPs, hub IDs, security findings and people's names. Look-alike schemas (main columns only), no secret gist links.
- Hedge what isn't known ("presumably"), don't invent fleet sizes or scale numbers.

Commit locally after the draft. Never push without asking — pushing publishes.

While iterating, keep the user's own additions (bullets, backticks, phrasing) and fix only typos, until they say "touch everything". That latitude is per request: once they've done their own wording pass, stop polishing.

## 4. Review

Run the `writing-for-developer` skill on the draft (Facts / Focus / Flow, pattern checklist, human-voice check). Also:

- Em dashes: keep them sparse.
- Check every link resolves.
- Report findings as a list with line refs; ask before applying anything that changes meaning.

## 5. After it's published

For the LinkedIn post, use the `linkedin` skill.

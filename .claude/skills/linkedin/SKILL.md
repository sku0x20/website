---
name: linkedin
description: Write a LinkedIn post (usually for a sku20.dev blog post), make its image, hand it over with the posting checklist, then log it in data/linkedin.csv. Use when the user says "linkedin post", "post this on linkedin", "make an infographic", or says they've posted something on LinkedIn.
---

# LinkedIn post

Pair-programming style: show the draft, iterate, and never post for the user.

## 1. Draft

Work in `.tmp/linkedin-<topic>/` (gitignored), with `post.txt` and `first-comment.txt`. Before drafting, look at 2 recent posts from `data/linkedin.csv`. The shape they share:
- The first line is the hook: a number, a contrarian claim or a concrete pain. It has to work without the "…see more".
- Next, one line on what Stopgap/the project is, for people who haven't seen it.
- Then the mechanics as `→` or `•` lines, with real numbers and no tutorial setup.
- Close with "Full write-up in the comments 👇" and 5–7 hashtags on the last line.
- Keep links out of the body. They go in `first-comment.txt`: the blog post, then any release, PR or RFC.

Voice and privacy rules are the same as the blog skill: first person singular, and no stock closers reused from earlier posts.

## 2. Image

Every post gets an image. LinkedIn can't add media to a post after it's published.

- **Default:** a 1080×1350 `infographic.html` that uses `<link rel="stylesheet" href="file://<this skill dir>/style.css">`. Build it from these components:
  - `.kicker` (topic tags), then `h1` (`<s>` for a struck-out word), then `.lede`.
  - `.panel`, with `.old`/`.new` variants, holding a `.label` (`.name` + `.when`).
  - Inside a panel: `.bars` > `.row.old|.new` (`.what`, `.track` > `.bar` with an inline width, `.val`), `.flow` (`.box` → `.arrow` → `.box`), `.tags` > `.tag`, or a `ul` of `→` items.
  - `.split` > `.side.old|.new` (`.who`, `.big`, `.sub`) for before/after.
  - `.stats` > `.stat` (`.n`, `.t`), and a `.stamp` for a rotated verdict.
  - A `footer` holding `.note` and `.links` (`www.sku20.dev`).
  - Old = orange = before, new = teal = after.

  Render it with:
  ```
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --window-size=1080,1350 --virtual-time-budget=5000 --screenshot=infographic.png file://$PWD/infographic.html
  ```
  The CVDisplayLink errors are noise. Look at the PNG before handing it over.
- **Diagram or video:** use PIL with `canvas.py` (palette, `Canvas` with rect/line/circle/text, `ease`/`prog`/`fade`, and `write_mp4(render, total, out)` at 1080×1080 and 30 fps). Put the script in the post's `.tmp` folder, add this skill dir to `sys.path`, and run it with `uv run --with pillow python <script>`, since system Python has no PIL.

## 3. Hand over

Give the user the paths to `post.txt`, `first-comment.txt` and the image. End with this checklist:
- [ ] Attach the image/video before posting.
- [ ] Retype every @mention from LinkedIn's dropdown. Pasted text doesn't tag anyone.
- [ ] Post, then put `first-comment.txt` in the first comment.

## 4. After it's live: update `data/linkedin.csv`

Do this whenever the user puts anything on LinkedIn, whether it goes with a blog post or not (reposts with a comment count too). The columns are `about,date,link`, sorted oldest first, so append the new row. Commit and push.

- The link format is `https://www.linkedin.com/feed/update/urn:li:activity:<id>/`. Use activity URNs only.
- Get the date from the ID: `new Date(Number(BigInt(id) >> 22n))`.
- To find the ID, or for a full refresh, open `https://www.linkedin.com/in/sku20/recent-activity/all/` in the chrome-devtools browser (the user logs in). The `/shares/` tab renders blank. Class names are obfuscated:
  - Cards are `[role=listitem][componentkey^="update-card-focus"]`, and their URNs are in the card's outerHTML.
  - Scroll with `window.scrollBy` until the count stops growing.
  - Old posts expose only a URL-encoded `urn:li:share` in the Boost link. Open `/feed/update/<share>/`, and the page will contain exactly one activity URN.

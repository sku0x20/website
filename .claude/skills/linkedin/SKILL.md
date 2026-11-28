---
name: linkedin
description: Write a LinkedIn post (usually for a sku20.dev blog post), make its image, hand it over with the posting checklist, then log it in data/linkedin.csv. Use when the user says "linkedin post", "post this on linkedin", "make an infographic", or says they've posted something on LinkedIn.
---

# LinkedIn post

Pair-programming style: show the draft, iterate, and never post for the user.

## 1. Draft

Work in `.tmp/linkedin-<topic>/` (gitignored), with `post.txt` and `first-comment.txt`.

Read 2 of the `examples/*/post.txt` files first. The shape they share:
- The first line is the hook: a number, a contrarian claim or a concrete pain. It has to work without the "…see more".
- Next, one line on what Stopgap/the project is, for people who haven't seen it.
- Then the mechanics as `→` or `•` lines, with real numbers and no tutorial setup.
- Close with "Full write-up in the comments 👇" and 5–7 hashtags on the last line.
- Keep links out of the body. They go in `first-comment.txt`: the blog post, then any release, PR or RFC.

Voice and privacy rules are the same as the blog skill: first person singular, and no stock closers reused from earlier posts.

## 2. Image

Every post gets an image. LinkedIn can't add media to a post after it's published.

- **Default:** a 1080×1350 HTML page in the `examples/never-logs/infographic.html` style (JetBrains Mono, dark grid, kicker, h1, measured bars, stat row, sku20.dev footer). Copy the closest example and edit it. Render it with:
  ```
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --window-size=1080,1350 --virtual-time-budget=5000 --screenshot=infographic.png file://$PWD/infographic.html
  ```
  The CVDisplayLink errors are noise. Look at the PNG before handing it over.
- **Diagram or video:** use PIL. `examples/stopgap-4-1-observability/render.py` has the `Canvas` helpers and renders a 1080×1080 MP4 through ffmpeg. `examples/vthread-profiles/infographic.py` imports it for a still image. Run them with `uv run --with pillow python <script> [out]`, since system Python has no PIL.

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

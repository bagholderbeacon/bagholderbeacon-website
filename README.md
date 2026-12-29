# The Bagholder Beacon website

Satirical finance, crypto, tech and AI news. Live at https://bagholderbeacon.com once DNS is set up.

## How it works
- `content/` holds one Markdown file per story (see the header comment in `tools/build.py` for the format).
- `static/` holds the stylesheet, logos and photos (`img/<name>.jpg` for the page, `img/og-<name>.jpg` 1200x630 for share previews).
- `python3 tools/build.py` rebuilds the finished site into `docs/`, which GitHub Pages serves.

To add a story: add a file to `content/`, add its pictures to `static/img/`, run the build, commit and push.

The black banner at the top fills itself from stories: give new stories a `ticker: Label | short joke` line, and the build shows the newest one from up to four sections.

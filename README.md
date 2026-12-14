# Theophilus (Web3Theo) — portfolio

A static multi-page site served by Vercel.

- Pages: `/`, `/writings`, `/writings/<slug>`, `/videos`, `/projects`, `/projects/<slug>`, `/about`
- Words, links and lists live in `_src/content.json`. Edit that file, then rebuild:

```
python3 _src/build.py
```

- Contact form: put your Formspree form ID in `site.formspree_id` in `_src/content.json`, then rebuild.
- Films live in `videos/` (720p copies plus a cover frame each).
- `vercel.json` turns on clean URLs, so `/writings` serves `writings.html`.

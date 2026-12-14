# Theophilus (Web3Theo) — portfolio

A static site served by Vercel: a colour-band portfolio index on the home page, with doors to writing, builds and films.

- Pages: `/` (one-screen index of four bands), `/writing`, `/builds`, `/films`, `/about` (story, numbers and contact)
- Words, links and lists live in `_src/content.json`. Edit that file, then rebuild:

```
python3 _src/build.py
```

- Contact form: put your Formspree form ID in `site.formspree_id` in `_src/content.json`, then rebuild.
- Films live in `videos/` (720p copies plus a cover frame each).
- `vercel.json` turns on clean URLs, so `/writing` serves `writing.html`.

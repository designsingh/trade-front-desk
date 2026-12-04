# Trade Front Desk (working name)

Static site for a 30-day test: landing page, free website audit tool, and unlisted sample concepts.

- All copy for the brand, industry and offer lives in `src/config.json`. Change the industry there and rebuild.
- Build: `python3 src/build.py` writes the site to `docs/` (published by GitHub Pages from `main` /docs).
- Sample concepts: one JSON file per sample in `src/samples/`, published at `/s/<slug>/` with `noindex` and a "sample concept" watermark. They are not linked from the site or listed in the sitemap.
- No prospect data belongs in this repo.
